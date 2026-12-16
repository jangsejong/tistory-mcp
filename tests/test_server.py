import json
import logging

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from tistory_mcp import server as srv
from tistory_mcp.session import SessionStore, StoredSession

EXPECTED_TOOLS = {
    "tistory_session_init",
    "tistory_session_status",
    "tistory_get_categories",
    "tistory_list_posts",
    "tistory_get_post",
    "tistory_fetch_public_posts",
    "tistory_publish_post",
    "tistory_update_post",
    "tistory_delete_post",
    "tistory_upload_image",
    "tistory_save_draft",
}


@pytest.mark.anyio
async def test_tools_registered_with_annotations():
    tools = await srv.server.list_tools()
    names = {t.name for t in tools}
    assert names == EXPECTED_TOOLS
    by = {t.name: t.model_dump(by_alias=True) for t in tools}
    assert by["tistory_delete_post"]["annotations"]["destructiveHint"] is True
    assert by["tistory_list_posts"]["annotations"]["readOnlyHint"] is True
    assert by["tistory_publish_post"]["annotations"]["readOnlyHint"] is False
    schema = by["tistory_publish_post"]["inputSchema"]
    assert schema["required"] == ["blog_url", "title", "content"]
    assert schema["properties"]["visibility"]["default"] == "private"


def test_client_requires_session():
    with pytest.raises(ToolError, match="session_init"):
        srv._client("nosession.tistory.com")


def test_client_with_stored_session():
    SessionStore().save(
        StoredSession(
            host="example.tistory.com",
            cookies=[{"name": "TSSESSION", "value": "v", "domain": ".tistory.com", "expires": -1}],
            saved_at=1,
        )
    )
    c = srv._client("https://example.tistory.com/")
    assert c.host == "example.tistory.com"
    c.close()


def test_delete_requires_confirm():
    with pytest.raises(ToolError, match="confirm"):
        srv.tistory_delete_post("example.tistory.com", "1")


def test_update_rejects_empty_content():
    with pytest.raises(ToolError, match="비어"):
        srv.tistory_update_post("example.tistory.com", "1", "   ")


def test_prepare_body_rules():
    with pytest.raises(ToolError, match="password"):
        srv._prepare_body(
            title="t",
            content="x",
            content_format="markdown",
            category=0,
            tags=None,
            visibility="protected",
            password=None,
            slogan="",
            attachments=None,
            post_type="post",
        )
    body = srv._prepare_body(
        title="t",
        content="# h",
        content_format="markdown",
        category=3,
        tags=[" a ", "", "b"],
        visibility="public",
        password=None,
        slogan="",
        attachments=["kage@x"],
        post_type="post",
    )
    assert body["content"] == "<h1>h</h1>\n" and body["tag"] == "a,b" and body["visibility"] == 20
    assert json.dumps(body)  # 직렬화 가능
    styled = srv._prepare_body(
        title="t",
        content="문단",
        content_format="markdown",
        category=0,
        tags=None,
        visibility="private",
        password=None,
        slogan="",
        attachments=None,
        post_type="post",
    )
    assert styled["content"] == '<p data-ke-size="size16">문단</p>\n'  # 발행·수정 경로도 서식 적용


def test_publish_failures_do_not_consume_rate_limit():
    from tistory_mcp.config import settings

    with pytest.raises(ToolError, match="tistory.com"):
        srv.tistory_publish_post("evil.example.com", "t", "x")
    with pytest.raises(ToolError, match="session_init"):
        srv.tistory_publish_post("nosession.tistory.com", "t", "x")
    assert not settings().ratelimit_path.exists()


def test_translate_passes_tool_error_through_unwrapped():
    # _client() 가 낸 ToolError 가 "ToolError: ..." 로 이중 래핑되면 안 된다
    original = ToolError("세션이 없습니다")
    assert srv._translate(original) is original
    with pytest.raises(ToolError) as ei:
        srv.tistory_get_categories("nosession.tistory.com")
    assert not str(ei.value).startswith("ToolError:")


def test_upload_image_keeps_user_supplied_dimension(tmp_path, monkeypatch):
    import struct

    png = tmp_path / "i.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 500, 600))

    class FakeClient:
        host = "example.tistory.com"

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def upload_image(self, file_path):
            return {"url": "https://cdn/x?sig=1", "key": "K", "filename": "i.png", "size": 1}

    monkeypatch.setattr(srv, "_client", lambda blog_url: FakeClient())
    # width 만 지정 → height 만 헤더에서 채우고 width 는 사용자 값 유지
    out = srv.tistory_upload_image("example.tistory.com", str(png), width=300)
    assert (out["width"], out["height"]) == (300, 600)
    # 둘 다 미지정 → 둘 다 헤더값
    out = srv.tistory_upload_image("example.tistory.com", str(png))
    assert (out["width"], out["height"]) == (500, 600)


def test_get_post_degrades_when_admin_scan_misses(monkeypatch):
    class FakeClient:
        host = "example.tistory.com"
        cookie_header = "TSSESSION=v"

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def find_post(self, pid):
            return None  # 최근 20페이지 밖의 오래된 글

    monkeypatch.setattr(srv, "_client", lambda blog_url: FakeClient())
    monkeypatch.setattr(
        srv,
        "fetch_public_post",
        lambda *a, **k: {"title": "T", "content_html": "<p>x</p>", "tags": []},
    )
    out = srv.tistory_get_post("example.tistory.com", "3")
    assert out["meta"] is None and "meta_note" in out
    assert out["content_html"] == "<p>x</p>"  # 본문은 그대로 돌려준다


def test_tools_have_titles_and_bilingual_descriptions(anyio_backend):
    import anyio

    async def go():
        return await srv.server.list_tools()

    tools = anyio.run(go, backend=anyio_backend)
    for t in tools:
        assert t.title and "(" in t.title, t.name  # "English (한국어)" titles
        assert t.description and t.description.strip(), t.name


def test_prepare_body_rejects_malformed_image_substitution():
    with pytest.raises(ToolError, match="치환자"):
        srv._prepare_body(
            title="t",
            content="[##_Image|<script>x</script>_##]",
            content_format="markdown",
            category=0,
            tags=None,
            visibility="private",
            password=None,
            slogan="",
            attachments=None,
            post_type="post",
        )


def test_save_draft_rejects_malformed_image_substitution(monkeypatch):
    monkeypatch.setattr(srv, "_client", lambda blog_url: (_ for _ in ()).throw(AssertionError))
    with pytest.raises(ToolError, match="치환자"):
        srv.tistory_save_draft("example.tistory.com", "t", "[##_Image|<b>x</b>_##]")


def test_cli_version_and_help_do_not_start_server(capsys):
    from tistory_mcp import __version__

    with pytest.raises(SystemExit) as ei:
        srv.main(["--version"])
    assert ei.value.code == 0 and __version__ in capsys.readouterr().out
    with pytest.raises(SystemExit) as ei:
        srv.main(["--help"])
    assert ei.value.code == 0 and "install-browser" in capsys.readouterr().out


def test_cli_status_and_logout_without_session(capsys):
    with pytest.raises(SystemExit) as ei:
        srv.main(["status", "nosession.tistory.com"])
    assert ei.value.code == 0
    assert json.loads(capsys.readouterr().out)["exists"] is False
    with pytest.raises(SystemExit) as ei:
        srv.main(["logout", "nosession.tistory.com"])
    assert ei.value.code == 1
    with pytest.raises(SystemExit) as ei:
        srv.main(["logout", "not-a-tistory.example.com"])
    assert ei.value.code == 1 and "tistory.com" in capsys.readouterr().err


def test_debug_log_level_keeps_httpcore_quiet(monkeypatch):
    """루트가 DEBUG 가 되면 httpcore 가 응답 Set-Cookie 를 그대로 찍는다 — 미리 막아 둔다."""
    loggers = [logging.getLogger(name) for name in (None, "httpx", "httpcore")]
    before = [lg.level for lg in loggers]
    monkeypatch.setenv("TISTORY_MCP_LOG_LEVEL", "DEBUG")
    try:
        srv._setup_logging()
        # MCPServer 생성자가 먼저 basicConfig 를 부르므로 환경변수만으로는 루트가 INFO 로 남는다.
        # 최악의 경우를 보려고 루트 수준을 직접 내린다.
        loggers[0].setLevel(logging.DEBUG)
        assert logging.getLogger("httpx").isEnabledFor(logging.DEBUG)
        assert not logging.getLogger("httpcore.http11").isEnabledFor(logging.DEBUG)
        assert not logging.getLogger("httpcore.connection").isEnabledFor(logging.INFO)
    finally:
        for lg, level in zip(loggers, before, strict=True):
            lg.setLevel(level)


# ── body lost in conversion ──────────────────────────────────────────────────
class _RecordingClient:
    """Stands in for TistoryClient: records calls, never touches the network."""

    host = "example.tistory.com"
    cookie_header = "TSSESSION=v"

    def __init__(self, autosave=None, autosave_error=None):
        self.calls: list[tuple] = []
        self._autosave = autosave
        self._autosave_error = autosave_error

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def find_post(self, pid):
        return {"id": pid, "title": "공개 글", "visibility": "PUBLIC", "categoryId": 0}

    def publish_post(self, body):
        self.calls.append(("publish", body))
        return {"entry_url": "https://example.tistory.com/1", "post_id": "1"}

    def update_post(self, pid, body):
        self.calls.append(("update", body))
        return {"entry_url": "https://example.tistory.com/1", "post_id": pid}

    def get_autosave(self):
        self.calls.append(("get_autosave",))
        if self._autosave_error:
            raise self._autosave_error
        return self._autosave

    def save_autosave(self, **kw):
        self.calls.append(("save_autosave", kw))


@pytest.fixture
def fake_client(monkeypatch):
    def install(**kw):
        client = _RecordingClient(**kw)
        monkeypatch.setattr(srv, "_client", lambda blog_url: client)
        return client

    return install


STRIPPED_TO_NOTHING = [
    ("<script>x()</script>", "html"),
    ("<!-- 본문 -->", "html"),
    ('<svg width="1"><text>a</text></svg>', "html"),
    ("<p>&nbsp;</p>", "html"),
    ("[a]: https://example.com", "markdown"),
]


@pytest.mark.parametrize(("content", "fmt"), STRIPPED_TO_NOTHING)
def test_update_refuses_body_that_sanitizes_to_nothing(fake_client, content, fmt):
    from tistory_mcp.config import settings

    client = fake_client()
    with pytest.raises(ToolError, match="남는 내용이 없어"):
        srv.tistory_update_post("example.tistory.com", "1", content, content_format=fmt, tags=[])
    assert client.calls == []  # a public post is not overwritten with an empty body
    assert not settings().ratelimit_path.exists()


@pytest.mark.parametrize(("content", "fmt"), [*STRIPPED_TO_NOTHING, ("", "markdown")])
def test_publish_refuses_empty_result(fake_client, content, fmt):
    client = fake_client()
    with pytest.raises(ToolError, match="남는 내용이 없어|비어"):
        srv.tistory_publish_post("example.tistory.com", "t", content, content_format=fmt)
    assert client.calls == []


def test_publish_refuses_body_cut_off_by_unclosed_tag(fake_client):
    client = fake_client()
    with pytest.raises(ToolError, match="닫히지 않은 <script>"):
        srv.tistory_publish_post(
            "example.tistory.com", "t", "HTML 의 <script> 태그는 위험하다.\n\n## 다음 절\n\n본문"
        )
    assert client.calls == []


def test_image_only_body_is_not_blank(fake_client):
    sub = (
        "[##_Image|kage@KEY1/abc/KEY2/img.png?credential=c&amp;expires=1&amp;signature=s"
        '|CDM|1.3|{"originWidth":300,"originHeight":366,"style":"alignCenter"}_##]'
    )
    client = fake_client()
    srv.tistory_publish_post("example.tistory.com", "t", sub)
    assert client.calls[0][0] == "publish" and sub in client.calls[0][1]["content"]


# ── autosave slot is shared with the editor ──────────────────────────────────
def test_save_draft_refuses_to_overwrite_existing_autosave(fake_client):
    client = fake_client(autosave={"title": "쓰던 글", "content": "<p>긴 글</p>"})
    with pytest.raises(ToolError, match="overwrite=true") as ei:
        srv.tistory_save_draft("example.tistory.com", "새 초안", "본문")
    assert "쓰던 글" in str(ei.value)
    assert [c[0] for c in client.calls] == ["get_autosave"]


def test_save_draft_overwrites_only_when_asked(fake_client):
    client = fake_client(autosave={"title": "쓰던 글", "content": "<p>긴 글</p>"})
    out = srv.tistory_save_draft("example.tistory.com", "새 초안", "본문", overwrite=True)
    assert out["saved"] is True
    assert [c[0] for c in client.calls] == ["save_autosave"]


@pytest.mark.parametrize(
    "slot", [None, {"title": "", "content": ""}, {"title": " ", "content": "<p>&nbsp;</p>"}]
)
def test_save_draft_writes_into_empty_slot(fake_client, slot):
    client = fake_client(autosave=slot)
    assert srv.tistory_save_draft("example.tistory.com", "새 초안", "본문")["saved"] is True
    assert [c[0] for c in client.calls] == ["get_autosave", "save_autosave"]


def test_save_draft_does_not_save_when_slot_cannot_be_read(fake_client):
    from tistory_mcp.client import TistoryApiError

    client = fake_client(autosave_error=TistoryApiError("HTTP 500"))
    with pytest.raises(ToolError):
        srv.tistory_save_draft("example.tistory.com", "새 초안", "본문")
    assert [c[0] for c in client.calls] == ["get_autosave"]


def test_save_draft_blank_result_refused_but_empty_input_clears_slot(fake_client):
    client = fake_client()
    with pytest.raises(ToolError, match="남는 내용이 없어"):
        srv.tistory_save_draft("example.tistory.com", "t", "<script>x()</script>")
    assert client.calls == []
    srv.tistory_save_draft("example.tistory.com", "", "", overwrite=True)  # 슬롯 비우기
    assert client.calls[-1] == (
        "save_autosave",
        {"title": "", "content": "", "tags": "", "category_id": 0, "attachments": None},
    )
