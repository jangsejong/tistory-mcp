import unicodedata

import pytest

from tistory_mcp.client import IMAGE_STYLES, build_attachment_ref, build_image_substitution
from tistory_mcp.markdown import UnclosedTagError, is_blank_html, render_content

SUB = (
    "[##_Image|kage@KEY1/abc/KEY2/img.png?credential=c&amp;expires=1&amp;signature=s"
    '|CDM|1.3|{"originWidth":300,"originHeight":366,"style":"alignCenter"}_##]'
)


def test_markdown_basic_blocks():
    md = (
        "# 제목\n\n**굵게** ~~취소~~\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n"
        "```python\nprint('x')\n```\n"
    )
    html = render_content(md, "markdown")
    assert "<h1>제목</h1>" in html
    assert "<strong>굵게</strong>" in html and "<s>취소</s>" in html
    assert "<table " in html and "<td>1</td>" in html
    assert '<pre><code class="language-python">' in html


def test_markdown_gets_editor_style_attributes():
    md = "문단\n\n## 소제목\n\n### 하위\n\n> 인용\n\n---\n\n- a\n\n1. b\n\n| a |\n|---|\n| 1 |\n"
    html = render_content(md, "markdown")
    assert '<p data-ke-size="size16">문단</p>' in html
    assert '<h2 data-ke-size="size26">' in html and '<h3 data-ke-size="size23">' in html
    assert '<blockquote data-ke-style="style1">' in html
    assert '<hr data-ke-style="style1">' in html
    assert '<ul data-ke-list-type="disc">' in html and '<ol data-ke-list-type="decimal">' in html
    assert (
        '<table style="border-collapse:collapse;width:100%" border="1" data-ke-align="alignLeft">'
        in html
    )
    assert "<p>" not in html and "<hr>" not in html


def test_editor_style_keeps_image_substitution_and_skips_html_format():
    html = render_content(f"앞\n\n{SUB}\n\n뒤", "markdown")
    assert SUB in html
    assert render_content("<p>x</p><hr>", "html") == "<p>x</p><hr>"


def test_editor_style_output_survives_html_path_unchanged():
    # sanitize 가 마지막이라, 마크다운 결과를 html 형식으로 다시 보내도(update_post 기본값) 그대로다
    md = "문단\n\n> 인용\n\n---\n\n- a\n  - b\n\n3. c\n\n| x |\n|---|\n| 1 |\n"
    html = render_content(md, "markdown")
    assert render_content(html, "html") == html


def test_numbered_list_with_start_gets_style():
    md = "1. 설치\n\n```bash\npip install x\n```\n\n2. 실행\n"
    html = render_content(md, "markdown")
    assert '<ol data-ke-list-type="decimal">' in html
    assert '<ol start="2" data-ke-list-type="decimal">' in html


def test_nested_bullets_follow_depth():
    html = render_content("- a\n  - b\n    - c\n      - d\n", "markdown")
    kinds = [k for k in ("disc", "circle", "square") if f'data-ke-list-type="{k}"' in html]
    assert kinds == ["disc", "circle", "square"]
    assert html.index('"disc"') < html.index('"circle"') < html.index('"square"')
    mixed = render_content("1. a\n   - b\n", "markdown")
    assert '<ul data-ke-list-type="circle">' in mixed  # ol 안의 ul 도 2단계


def test_editor_style_leaves_code_and_attributed_raw_html():
    html = render_content(
        '```html\n<p>x</p>\n<hr>\n```\n\n<ol type="a"><li>y</li></ol>\n', "markdown"
    )
    assert "&lt;p&gt;x&lt;/p&gt;" in html and "&lt;hr&gt;" in html
    assert '<ol type="a"><li>y</li></ol>' in html


def test_dangerous_html_is_stripped():
    md = '텍스트 <script>alert(1)</script> <a href="javascript:x()" onclick="y()">링크</a>'
    html = render_content(md, "markdown")
    assert "<script" not in html and "onclick" not in html and "javascript:" not in html
    assert "링크" in html


def test_image_substitution_preserved_verbatim():
    md = f"앞 문단\n\n{SUB}\n\n뒤 문단"
    html = render_content(md, "markdown")
    assert SUB in html  # &amp; 와 | _ 가 전혀 변형되지 않아야 attachments 와 글자 단위 일치


def test_html_format_only_sanitizes():
    src = f'<p style="color:red;position:absolute">x</p>{SUB}<iframe src="https://youtu.be/x"></iframe>'
    html = render_content(src, "html")
    assert SUB in html
    assert "color" in html and "position" not in html
    assert "<iframe" in html


def test_invalid_format():
    with pytest.raises(ValueError):
        render_content("x", "rst")


# ── image substitution hardening ─────────────────────────────────────────────
BAD_SUBS = [
    "[##_Image|<script>alert(1)</script>_##]",
    '[##_Image|kage@K/a.png|CDM|1.3|{"x":"\\"><img src=x onerror=alert(1)>"}_##]',
    '[##_Image|\n<iframe src="javascript:alert(1)">\n<svg onload=alert(1)>_##]',
    "[##_Image|https://evil.example/x.png|CDM|1.3|"
    '{"originWidth":1,"originHeight":1,"style":"alignCenter"}_##]',
    '[##_Image|kage@K/a.png|CDM|1.3|{"originWidth":1,"originHeight":1,"style":"evil"}_##]',
    "[##_Image|kage@K/a.png|CDM|1.3|"
    '{"originWidth":1,"originHeight":1,"style":"alignCenter","caption":"x"}_##]',
    '[##_Image|kage@K/a".png|CDM|1.3|{"originWidth":1,"originHeight":1,"style":"alignCenter"}_##]',
    "[##_Image|[##_Image|kage@K/a.png|CDM|1.3|"
    '{"originWidth":1,"originHeight":1,"style":"alignCenter"}_##]',
]


@pytest.mark.parametrize("fmt", ["markdown", "html"])
@pytest.mark.parametrize("bad", BAD_SUBS)
def test_malformed_image_substitution_is_rejected(bad, fmt):
    # The inner text of a substitution is restored after sanitizing, so anything that is not
    # exactly what tistory_upload_image produced must be rejected, never passed through.
    with pytest.raises(ValueError, match="치환자"):
        render_content(f"앞\n\n{bad}\n\n뒤", fmt)


@pytest.mark.parametrize("style", IMAGE_STYLES)
@pytest.mark.parametrize("fmt", ["markdown", "html"])
def test_generated_substitution_roundtrips(style, fmt):
    upload = {
        "url": "https://cdn.example/x/한글 이미지.png?credential=a%2Bb&expires=1&signature=s%3D",
        "key": "KEY/abc/DEF",
        "filename": "한글 이미지.png",
    }
    sub = build_image_substitution(build_attachment_ref(upload), 1200, 800, style)
    html = render_content(f"앞 {sub} 뒤\n\n{sub}", fmt)
    assert html.count(sub) == 2


def test_forged_placeholder_is_not_expanded():
    # Placeholders carry a per-call nonce, so a body cannot smuggle one in (e.g. inside an
    # attribute, where the restored quotes would break out of it).
    forged = "TISTORYIMG0123456789abcdefN0X"
    legacy = "TISTORYIMAGEPLACEHOLDER0TISTORYIMAGEPLACEHOLDER"
    html = render_content(f'{SUB}<a href="https://x/{forged}" title="{legacy}">x</a>', "html")
    assert html.count("[##_Image|") == 1
    assert forged in html and legacy in html


def test_code_block_containing_substitution_is_rejected_not_leaked():
    md = f"```\n{BAD_SUBS[0]}\n```\n"
    with pytest.raises(ValueError):
        render_content(md, "markdown")


# ── CJK-friendly emphasis ────────────────────────────────────────────────────
@pytest.mark.parametrize(
    ("md", "expected"),
    [
        ('핵심은 **"방법"**라는 점', '핵심은 <strong>"방법"</strong>라는 점'),
        ("성장률 **50%**가 목표", "성장률 <strong>50%</strong>가 목표"),
        ("이것은**(중요)**합니다", "이것은<strong>(중요)</strong>합니다"),
        ("**[링크](https://example.com)**를 보라", "<strong><a"),
        ("~~(예전 값)~~은 지웠다", "<s>(예전 값)</s>은 지웠다"),
        ("**`code`**를 쓴다", "<strong><code>code</code></strong>를 쓴다"),
        ("漢字**「強調」**です", "漢字<strong>「強調」</strong>です"),
        (  # decomposed Hangul (macOS file names, some editors)
            unicodedata.normalize("NFD", "이것은**(중요)**합니다"),
            unicodedata.normalize("NFD", "이것은<strong>(중요)</strong>합니다"),
        ),
    ],
)
def test_bold_next_to_punctuation_and_cjk(md, expected):
    html = render_content(md, "markdown")
    assert expected in html
    assert "**" not in html and "~~" not in html


def test_bold_fix_reaches_tables_headings_and_lists():
    md = '## **"제목"**이다\n\n- **"항목"**은\n\n| a |\n|---|\n| **"칸"**을 |\n'
    html = render_content(md, "markdown")
    assert html.count("<strong>") == 3 and "**" not in html


@pytest.mark.parametrize(
    "md",
    [
        "단가*(수량+여유)*할인율",  # single * stays a multiplication sign
        "2 ** 3 은 8",
        "a ** b ** c",
        "**열기만 하고 닫지 않음",
        "```python\nf(**kw)\n```",
        "`f(**kw)` 와 `g(**kw2)`",
        "[글](https://example.com/a**b**c)",
        "별표 \\*\\*그대로\\*\\*",
        # drawn-out endings and footnote marks are not markup
        "감사합니다~~! 다음에 또 만나요~~!",
        "수고하셨습니다~~. 감사합니다~~.",
        "좋아요~~^^ 그럼 다음 글에서 봐요~~^^",
        "네~~~. 알겠습니다~~~.",
        "(안녕~~) 하고 (잘가~~) 했다",
        "첫 줄 끝~~!\n둘째 줄 끝~~!\n셋째 줄",
        "3. 확인~~! 끝~~!",
        "안녕~~! 잘가~~",
        "그럼 이만~~(끝) 정말 이만~~(진짜 끝)",
        '"안녕~~" 하고 "잘가~~" 했다',
        "요금은 월 9,900원**입니다. (**부가세 별도)",
        "결과**: 성공, 원인**: 없음",
        "배송비 무료**, 반품 무료** (**일부 지역 제외)",
    ],
)
def test_bold_fix_does_not_invent_emphasis(md):
    html = render_content(md, "markdown")
    assert "<strong>" not in html and "<em>" not in html and "<s>" not in html


def test_latin_emphasis_rules_unchanged():
    # No CJK letter next to the run → plain CommonMark behaviour.
    assert "<strong>" not in render_content('a**"b"**c', "markdown")
    assert "<strong>bold</strong>" in render_content("a **bold** c", "markdown")
    assert "<em>it</em>" in render_content("한글 *it* 한글", "markdown")


# ── content swallowed by unclosed tags ───────────────────────────────────────
@pytest.mark.parametrize("fmt", ["markdown", "html"])
@pytest.mark.parametrize(
    "src",
    [
        "HTML 의 <script> 태그는 위험하다.\n\n다음 절 본문",
        "<style> 태그 설명\n\n본문",
        "앞 문단\n\n<!-- 메모\n\n뒤 본문",
        '<p>앞</p><iframe src="https://youtu.be/x"/><p>뒤</p>',
        "<p>앞</p><TEXTAREA> 뒤",
        "<p>앞</p><title> 뒤",
    ],
)
def test_unclosed_raw_text_is_rejected_instead_of_losing_the_rest(src, fmt):
    with pytest.raises(UnclosedTagError, match="닫히지 않은"):
        render_content(src, fmt)


def test_closed_or_quoted_tags_still_pass():
    md = (
        "`<script>` 는 코드로 쓴다\n\n```html\n<script>\n<!--\n```\n\n"
        "<!-- 닫힌 주석 --> 끝 <script>x()</script> <!--> <scripted>\n\n뒤 본문"
    )
    html = render_content(md, "markdown")
    assert "뒤 본문" in html and "&lt;script&gt;" in html and "x()" not in html
    src = '<p>a</p><iframe src="https://youtu.be/x"></iframe><p>b</p>'
    assert render_content(src, "html") == src


def test_is_blank_html():
    for blank in ("", "  \n", "<p></p>", '<p data-ke-size="size16">&nbsp;</p>', "<!-- x -->"):
        assert is_blank_html(blank)
    for shown in ("<p>글</p>", '<img src="https://example.com/a.png">', SUB, "0"):
        assert not is_blank_html(shown)
