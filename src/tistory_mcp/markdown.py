"""Markdown → Tistory-safe HTML.

Tistory does not render markdown, so the tool converts it before sending. Sanitizing follows
the attribute whitelist observed on real posts and strips script/on* vectors.
Image substitutions `[##_Image|kage@...|CDM|1.3|{json}_##]` are validated against the exact
shape produced by ``tistory_upload_image``, swapped for a nonce placeholder before rendering
and restored verbatim afterwards (they must stay byte-identical to ``attachments``).
Editor styling attributes (data-ke-*) are added on the markdown path only; the HTML path is
sanitized as written.
"""

from __future__ import annotations

import html as html_lib
import logging
import re
import secrets
import unicodedata
from collections.abc import Callable

import nh3
from markdown_it import MarkdownIt
from markdown_it.common.utils import isMdAsciiPunct, isPunctChar
from markdown_it.rules_inline import StateInline, emphasis, strikethrough

from .client import IMAGE_STYLES

log = logging.getLogger("tistory_mcp.markdown")

CONTENT_FORMATS = ("markdown", "html")

# Anything that looks like a substitution is a candidate; each candidate must then match the
# strict shape exactly, otherwise the whole content is rejected (a lax match would let the
# inner text bypass sanitizing, because placeholders are restored *after* nh3).
_IMAGE_SUB_CANDIDATE_RE = re.compile(r"\[##_Image\|[\s\S]*?_##\]")
_IMAGE_SUB_STRICT_RE = re.compile(
    r"\[##_Image\|kage@[^\r\n\t|<>\"'`{}\[\]\\]+\|CDM\|1\.3\|"
    r'\{"originWidth":\d{1,6},"originHeight":\d{1,6},"style":"(?:'
    + "|".join(re.escape(s) for s in IMAGE_STYLES)
    + r')"\}_##\]'
)

ALLOWED_TAGS: set[str] = {
    "h1", "h2", "h3", "h4", "h5", "h6",
    "p", "div", "span", "br", "hr",
    "strong", "b", "em", "i", "u", "s", "del", "ins", "mark", "sub", "sup", "small",
    "blockquote", "q", "cite",
    "ul", "ol", "li", "dl", "dt", "dd",
    "pre", "code", "kbd", "samp", "var",
    "table", "thead", "tbody", "tfoot", "tr", "th", "td", "caption", "colgroup", "col",
    "a", "img", "figure", "figcaption", "picture", "source", "iframe",
    "abbr", "address", "time", "details", "summary",
}  # fmt: skip
ALLOWED_ATTRIBUTES: dict[str, set[str]] = {
    "h1": {"id"}, "h2": {"id"}, "h3": {"id"}, "h4": {"id"}, "h5": {"id"}, "h6": {"id"},
    "a": {"href", "name", "target", "rel", "title"},
    "img": {"src", "alt", "title", "width", "height", "loading"},
    "source": {"src", "srcset", "type", "media"},
    "span": {"style", "class"},
    "div": {"class", "style"},
    "p": {"class", "style"},
    "figure": {"class"},
    "figcaption": {"class"},
    "blockquote": {"class", "cite"},
    "pre": {"class"},
    "code": {"class"},
    "table": {"class", "style", "border"},
    "th": {"colspan", "rowspan", "scope", "style"},
    "td": {"colspan", "rowspan", "style"},
    "col": {"span", "style"},
    "iframe": {"src", "width", "height", "frameborder", "allow", "allowfullscreen", "title"},
    "time": {"datetime"},
    "abbr": {"title"},
    "ol": {"start", "type"},
}  # fmt: skip
ALLOWED_STYLE_PROPERTIES: set[str] = {
    "color", "background-color", "text-align", "font-weight", "font-size", "font-style",
    "text-decoration", "width", "height", "max-width", "list-style-type", "border",
    "border-collapse", "padding", "margin",
}  # fmt: skip
URL_SCHEMES: set[str] = {"http", "https", "mailto", "tel"}

# Elements whose content the HTML parser reads as raw text (or drops). An unclosed one swallows
# everything after it: nh3 then removes the rest of the post or leaves it as escaped source.
_RAW_TEXT_TAGS = (
    "script", "style", "textarea", "title", "xmp", "iframe", "noembed", "noframes", "noscript",
    "plaintext", "template",
)  # fmt: skip
_RAW_TEXT_OR_COMMENT_RE = re.compile(
    r"<!--|<(" + "|".join(_RAW_TEXT_TAGS) + r")(?=[\s/>])", re.IGNORECASE
)
_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_TAG_RE = re.compile(r"<[^>]*>")
# Content that shows something even without text.
_MEDIA_RE = re.compile(r"<(?:img|iframe|picture|source)\b|\[##_Image\|", re.IGNORECASE)


def _is_cjk(ch: str) -> bool:
    """Hangul, Han, kana (and their full/half-width forms) — letters only, not symbols."""
    if "\u1100" <= ch <= "\u11ff":  # conjoining jamo: partly East Asian Width "N"
        return True
    return unicodedata.east_asian_width(ch) in "WFH" and unicodedata.category(ch)[0] in "LM"


def _is_punct(ch: str) -> bool:
    return isMdAsciiPunct(ord(ch)) or isPunctChar(ch)


def _is_opening_punct(ch: str) -> bool:
    return unicodedata.category(ch) in ("Ps", "Pi")


def _cjk_friendly(
    rule: Callable[[StateInline, bool], bool],
) -> Callable[[StateInline, bool], bool]:
    """Let ``**`` / ``~~`` runs open or close next to CJK text.

    CommonMark decides whether a delimiter run can open or close from the characters around
    it, assuming words are separated by spaces. Korean attaches particles directly, so the
    closing run in ``**"방법"**라는`` (punctuation before, a letter after) cannot close and
    the asterisks stay in the post. Following the idea of the markdown-cjk-friendly spec, a
    CJK letter on the far side of a punctuation character is treated like whitespace —
    deliberately narrower than that spec, so that ordinary prose keeps its literal marks:

    - only runs of two or more markers (a single ``*`` between CJK text and a bracket is
      far more often a multiplication sign);
    - a run may additionally *close* after punctuation that is not an opening bracket;
    - a ``**`` run may additionally *open* only before an opening bracket or a quote.
      ``~~`` never gets that: "감사합니다~~! 또 만나요~~!" is a drawn-out ending, not a
      strikethrough.
    """

    def tokenize(state: StateInline, silent: bool) -> bool:
        start = state.pos
        known = len(state.delimiters)
        if not rule(state, silent):
            return False
        if state.src[start] not in "*~" or state.pos - start < 2:
            return True
        last = state.src[start - 1] if start > 0 else " "
        nxt = state.src[state.pos] if state.pos < state.posMax else " "
        can_open = (
            state.src[start] == "*" and _is_cjk(last) and (_is_opening_punct(nxt) or nxt in "\"'`")
        )
        can_close = _is_punct(last) and _is_cjk(nxt) and not _is_opening_punct(last)
        for delim in state.delimiters[known:]:
            delim.open = delim.open or can_open
            delim.close = delim.close or can_close
        return True

    return tokenize


_md = MarkdownIt("commonmark", {"breaks": True, "html": True}).enable(["table", "strikethrough"])
_md.inline.ruler.at("emphasis", _cjk_friendly(emphasis.tokenize))
_md.inline.ruler.at("strikethrough", _cjk_friendly(strikethrough.tokenize))

# Attributes the Tistory editor puts on its own output. The blog's content.css keys its
# rules for dividers, quotes, lists and headings on these selectors, so markdown-rendered
# posts look different without them. They are added *before* sanitizing so nh3 stays the
# last gate, and only whitelisted values are used — re-sending the result as html is a no-op.
# Only attribute-less tags are touched (ol keeps the `start` that markdown-it adds).
_EDITOR_STYLE = (
    ("<p>", '<p data-ke-size="size16">'),
    ("<h2>", '<h2 data-ke-size="size26">'),
    ("<h3>", '<h3 data-ke-size="size23">'),
    ("<h4>", '<h4 data-ke-size="size20">'),
    ("<blockquote>", '<blockquote data-ke-style="style1">'),
    # The editor writes tables with border="1"; skins colour that border but do not add one.
    (
        "<table>",
        '<table style="border-collapse:collapse;width:100%" border="1" data-ke-align="alignLeft">',
    ),
)
_HR_RE = re.compile(r"<hr\s*/?>")
_LIST_TAG_RE = re.compile(r"<(/?)(ul|ol)\b([^>]*)>")
_OL_START_RE = re.compile(r'\s+start="\d+"')
# content.css sets bullets per ul[data-ke-list-type]; follow the browser defaults by depth
# (disc → circle → square). Depth counts ul and ol together.
_UL_KINDS = ("disc", "circle", "square")


class InvalidImageSubstitutionError(ValueError):
    """An image substitution does not match the shape produced by tistory_upload_image."""


class UnclosedTagError(ValueError):
    """A raw-text element or comment is never closed, so the rest of the body would be lost."""


def check_unclosed_raw_text(html: str) -> None:
    """Reject HTML in which an unclosed raw-text element or comment swallows what follows.

    Typical cause: a markdown post that mentions a tag name without backticks
    ("the <script> tag ..."). Closed elements are left to the sanitizer as before.
    """
    pos = 0
    while m := _RAW_TEXT_OR_COMMENT_RE.search(html, pos):
        name = (m.group(1) or "").lower()
        if not name:  # comment
            if html.startswith((">", "->"), m.end()):  # "<!-->" / "<!--->" close at once
                pos = m.end() + 1
                continue
            end = html.find("-->", m.end())
            if end < 0:
                raise UnclosedTagError(
                    "닫히지 않은 HTML 주석(<!--)이 있어 그 뒤 본문이 모두 사라집니다. "
                    "--> 로 닫거나, 글자로 보이려면 &lt;!-- 로 쓰세요"
                    "(마크다운이면 백틱으로 감싸도 됩니다)."
                )
            pos = end + 3
            continue
        close = None
        if name != "plaintext":  # nothing closes <plaintext>
            close = re.compile(rf"</{name}(?=[\s/>])", re.IGNORECASE).search(html, m.end())
        if close is None:
            raise UnclosedTagError(
                f"닫히지 않은 <{name}> 태그가 있어 그 뒤 본문이 사라지거나 깨집니다. "
                f"태그 이름을 글자로 보이려면 &lt;{name}&gt; 로 쓰고(마크다운이면 "
                f"백틱으로 감싼 `<{name}>` 도 됩니다), 실제 태그라면 </{name}> 로 닫으세요."
            )
        pos = close.end()


def is_blank_html(html: str) -> bool:
    """True when the HTML would show nothing: no text and no image/embed."""
    if _MEDIA_RE.search(html):
        return False
    return not html_lib.unescape(_TAG_RE.sub("", _COMMENT_RE.sub("", html))).strip()


def _placeholder(nonce: str, i: int) -> str:
    return f"TISTORYIMG{nonce}N{i}X"


def _protect(text: str) -> tuple[str, str, list[str]]:
    nonce = secrets.token_hex(8)
    subs: list[str] = []

    def repl(m: re.Match[str]) -> str:
        sub = m.group(0)
        if not _IMAGE_SUB_STRICT_RE.fullmatch(sub):
            raise InvalidImageSubstitutionError(
                "이미지 치환자 형식이 올바르지 않습니다. tistory_upload_image 가 돌려준 "
                f"substitution 을 글자 그대로 넣으세요 (받은 값 앞부분: {sub[:60]!r})"
            )
        subs.append(sub)
        return _placeholder(nonce, len(subs) - 1)

    return _IMAGE_SUB_CANDIDATE_RE.sub(repl, text), nonce, subs


def _restore(html: str, nonce: str, subs: list[str]) -> str:
    for i, sub in enumerate(subs):
        token = _placeholder(nonce, i)
        if token not in html:
            log.warning("이미지 치환자 %d 이(가) 변환 중 사라졌습니다 (script 등 제거 영역 안?)", i)
        html = html.replace(token, sub)
    return html


def sanitize_html(html: str) -> str:
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        generic_attribute_prefixes={"data-"},
        url_schemes=URL_SCHEMES,
        filter_style_properties=ALLOWED_STYLE_PROPERTIES,
        link_rel=None,
    )


def _style_lists(html: str) -> str:
    depth = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal depth
        close, tag, attrs = m.groups()
        if close:
            depth = max(depth - 1, 0)
            return m.group(0)
        depth += 1
        if tag == "ul" and not attrs:
            kind = _UL_KINDS[min(depth, len(_UL_KINDS)) - 1]
            return f'<ul data-ke-list-type="{kind}">'
        if tag == "ol" and (not attrs or _OL_START_RE.fullmatch(attrs)):
            return f'<ol{attrs} data-ke-list-type="decimal">'
        return m.group(0)

    return _LIST_TAG_RE.sub(repl, html)


def apply_editor_style(html: str) -> str:
    for plain, styled in _EDITOR_STYLE:
        html = html.replace(plain, styled)
    return _style_lists(_HR_RE.sub('<hr data-ke-style="style1">', html))


def markdown_to_html(markdown: str) -> str:
    text, nonce, subs = _protect(markdown)
    rendered = apply_editor_style(_md.render(text))
    check_unclosed_raw_text(rendered)
    return _restore(sanitize_html(rendered), nonce, subs)


def sanitize_content_html(html: str) -> str:
    text, nonce, subs = _protect(html)
    check_unclosed_raw_text(text)
    return _restore(sanitize_html(text), nonce, subs)


def render_content(content: str, content_format: str) -> str:
    if content_format == "markdown":
        return markdown_to_html(content)
    if content_format == "html":
        return sanitize_content_html(content)
    raise ValueError(f"content_format 은 {CONTENT_FORMATS} 중 하나여야 합니다: {content_format!r}")
