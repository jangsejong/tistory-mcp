# 참조: 도구 · 안전 기본값 · 환경변수 · 명령줄

[README](../README.md) 에서 뺀 상세 정보입니다. 쓰는 사람이 도구 이름을 직접 부를 일은 없습니다. AI 가 대신 부릅니다.

- [도구 11개](#도구-11개) · [발행 흐름](#발행-흐름) · [안전 기본값](#안전-기본값) · [환경변수](#환경변수) · [명령줄](#명령줄) · [검증 현황](#검증-현황)

## 도구 11개

| 도구 | 종류 | 설명 | 로그인 |
|---|---|---|---|
| `tistory_session_init` | 쓰기 | 브라우저를 열어 카카오 로그인 → 쿠키 저장. `cdp_url` 을 주면 `--remote-debugging-port=9222` 로 떠 있는 브라우저에 붙음(WSL·SSH·컨테이너용) | 이 도구가 로그인 |
| `tistory_session_status` | 읽기 | 저장된 세션 유무·저장 시각·만료 예정, 그리고 지금 유효한지(관리자 API 1회 호출) | 불필요 |
| `tistory_get_categories` | 읽기 | 카테고리 트리(정수 id). 발행·수정의 `category` 는 이름이 아니라 이 id | 필요 |
| `tistory_list_posts` | 읽기 | 관리자 글 목록(비공개·보호 글 포함). 키워드·검색 범위·공개 범위·카테고리·페이지 | 필요 |
| `tistory_get_post` | 읽기 | 글 메타 + 스킨으로 렌더된 본문 HTML. 비공개 글도 읽음 | 필요 |
| `tistory_fetch_public_posts` | 읽기 | 아무 블로그의 공개 글 RSS(최대 50건, 본문 포함 옵션) | **불필요** |
| `tistory_publish_post` | 쓰기 | **새 글** 발행. 마크다운 → 에디터 서식 HTML. 기본 **비공개**. 속도 제한. 오류 뒤 자동 재시도 금지(항상 새 글이 생김) | 필요 |
| `tistory_update_post` | 쓰기 | 본문 **전체** 교체. 제목·카테고리·공개 범위·슬러그·태그는 생략하면 유지. `content_format` 기본 `html`(마크다운이면 명시) | 필요 |
| `tistory_delete_post` | 파괴적 | 영구 삭제. `confirm=true` 필수 | 필요 |
| `tistory_upload_image` | 쓰기 | 이미지(png/jpg/gif/webp, 20MB) 업로드 → `substitution`(본문에 그대로 붙여넣기) + `attachment_ref`(`attachments` 에 전달하지 않으면 약 15일 뒤 이미지가 깨짐) | 필요 |
| `tistory_save_draft` | 쓰기 | 에디터 **자동저장 슬롯(1개)** 에 초안 기록 — 다음에 글쓰기를 열면 "이어서 작성"으로 복원. "임시저장 N개" 목록이 아닙니다. 슬롯에 쓰던 글이 있으면 거부하고, `overwrite=true` 일 때만 덮어씁니다 | 필요 |

도구 설명은 영문과 한국어를 병기해 어느 언어로 대화해도 같은 안내를 받습니다.

## 발행 흐름

AI 가 쓰고 사람이 검토한 뒤 공개하는 기본 흐름입니다.

1. `tistory_get_categories` — 카테고리 **id** 를 얻습니다(이름은 받지 않음).
2. `tistory_upload_image` — 이미지마다 호출해 `substitution` 은 본문에, `attachment_ref` 는 `attachments` 목록에 넣습니다.
3. `tistory_publish_post` — 마크다운 본문으로 **비공개** 발행. 응답의 글 번호를 기억합니다.
4. 티스토리 관리자 화면에서 글을 읽어 봅니다. 고칠 게 있으면 AI 에게 말해 `tistory_update_post` 로 본문을 다시 보냅니다(마크다운이면 `content_format="markdown"`).
5. 마음에 들면 `tistory_update_post` 에 `visibility="public"` — 이때 비로소 공개됩니다.

발행이 오류나 타임아웃으로 끝났다면 바로 다시 호출하지 말고 `tistory_list_posts` 로 글이 생겼는지 먼저 확인하세요. 서버는 호출마다 새 글을 만듭니다.

## 안전 기본값

| 항목 | 기본 동작 | 바꾸려면 |
|---|---|---|
| 발행 공개 범위 | **비공개(private)** | 도구 호출에 `visibility="public"` 명시 |
| 삭제 | `confirm=true` 가 없으면 거부. MCP `destructiveHint` 표시 | — |
| 발행·수정 속도 | 60초 간격, 하루 20회(프로세스 안 스레드 락) | `TISTORY_MCP_MIN_INTERVAL_SEC`, `TISTORY_MCP_DAILY_CAP` (0 = 해제) |
| 발행 재시도 | 자동 재시도 없음 — `publish` 는 호출할 때마다 **새 글**을 만듭니다 | — |
| 대상 호스트 | `*.tistory.com` 만 허용 | `TISTORY_MCP_ALLOW_ANY_HOST=1` |
| 브라우저 CDP 주소 | loopback(`127.0.0.1`/`localhost`)만 허용 | `TISTORY_MCP_ALLOW_REMOTE_CDP=1` |
| 본문 HTML | [nh3](https://github.com/messense/nh3) 로 정화 — `script`·`on*` 제거, 링크 스킴은 `http`/`https`/`mailto`/`tel` 만 | — |
| 이미지 치환자 | `tistory_upload_image` 가 돌려준 형식과 정확히 일치해야 통과 | — |
| 사라지는 본문 | 변환·정화 뒤 내용이 남지 않으면 발행·수정 거부. 닫히지 않은 `<script>`·`<style>`·주석 때문에 뒷부분이 잘리는 본문도 거부 | 태그 이름은 백틱으로 감싸거나 `&lt;script&gt;` 로 쓰기 |
| 초안 덮어쓰기 | 자동저장 슬롯에 글이 있으면 `tistory_save_draft` 거부 | 사용자 확인 뒤 `overwrite=true` |

각 장치를 둔 이유는 [ARCHITECTURE.md 3.4 안전 게이트](ARCHITECTURE.md#34-안전-게이트)에 있습니다.

## 환경변수

| 변수 | 기본값 | 설명 |
|---|---|---|
| `TISTORY_MCP_HOME` | `~/.config/tistory-mcp` | 세션·속도 제한 상태 파일 위치. `XDG_CONFIG_HOME` 을 따름 |
| `TISTORY_MCP_SESSION_STORE` | `file` | `file`(0600 JSON) 또는 `keyring`(OS 자격증명 저장소). keyring 은 `pip install "tistory-mcp[keyring]"` 필요, Linux 는 Secret Service 필요, Windows 는 미지원 |
| `TISTORY_MCP_MIN_INTERVAL_SEC` | `60` | 발행·수정 사이 최소 간격(초). `0` = 해제 |
| `TISTORY_MCP_DAILY_CAP` | `20` | 하루 발행·수정 상한. `0` = 해제 |
| `TISTORY_MCP_ALLOW_ANY_HOST` | (없음) | `1` 이면 `*.tistory.com` 외 호스트(커스텀 도메인) 허용 |
| `TISTORY_MCP_CDP_URL` | (없음) | `cdp_url` 인자를 생략했을 때 쓸 브라우저 CDP 주소 |
| `TISTORY_MCP_ALLOW_REMOTE_CDP` | (없음) | `1` 이면 loopback 이 아닌 CDP 주소 허용 |
| `TISTORY_MCP_LOG_LEVEL` | `INFO` | stderr 로그 레벨 |

클라이언트 설정의 `env` 로 넘긴 값은 클라이언트를 다시 시작해야 반영됩니다.

**세션 파일 위치** (`file` 저장소, 권한 0600):

| OS | 경로 |
|---|---|
| Linux / macOS | `~/.config/tistory-mcp/sessions/myblog.tistory.com.json` (`XDG_CONFIG_HOME` 설정 시 그 아래) |
| Windows | `C:\Users\<you>\.config\tistory-mcp\sessions\myblog.tistory.com.json` |
| keyring | 서비스 `tistory-mcp`, 계정 = 블로그 호스트 |

같은 디렉터리의 `ratelimit.json` 이 속도 제한 상태입니다.

## 명령줄

인자 없이 실행하면 stdio MCP 서버로 동작합니다. `uvx` 로 쓸 때는 앞에 `uvx` 를 붙입니다(예: `uvx tistory-mcp login myblog.tistory.com`).

| 명령 | 하는 일 |
|---|---|
| `tistory-mcp` | MCP 서버 실행(AI 앱이 부르는 형태) |
| `tistory-mcp --version` | 버전 출력 |
| `tistory-mcp install-browser` | 로그인용 Chromium 내려받기(약 300MB). Chrome 이나 Edge 가 있으면 필요 없음 |
| `tistory-mcp login <블로그> [--cdp-url 주소] [--timeout 초]` | 브라우저를 열어 로그인. 기본 5분 대기 |
| `tistory-mcp status <블로그>` | 저장된 로그인 정보와 지금 유효한지 |
| `tistory-mcp logout <블로그>` | 저장된 로그인 정보 삭제 |

화면이 없는 환경(WSL·SSH·컨테이너)에서 로그인하는 방법은 [문제 해결 1.3](TROUBLESHOOTING.md#13-브라우저-창이-안-보임-wslssh컨테이너)에 있습니다.

## 검증 현황

<!-- verification-table -->
| 도구 | 실제 블로그 검증 | 비고 |
|---|---|---|
| `tistory_session_init` | 완료 | |
| `tistory_session_status` | 완료 | |
| `tistory_get_categories` | 완료 | |
| `tistory_list_posts` | 완료 | |
| `tistory_get_post` | 완료 | |
| `tistory_update_post` | 완료 | |
| `tistory_fetch_public_posts` | 완료 | |
| `tistory_publish_post` | 완료 | 비공개 발행 → 공개 페이지에서 에디터 서식 속성 유지 확인 |
| `tistory_delete_post` | 완료 | |
| `tistory_upload_image` | 완료 | 업로드 → 치환자 검증 통과 → 이미지 포함 발행 → 렌더 확인 |
| `tistory_save_draft` | 완료 | 자동저장 슬롯 되읽기로 확인 |

11개 도구 모두 실제 블로그에서 확인했습니다(2026-10-27, 비공개 테스트 글로 검증 뒤 삭제). 티스토리 쪽 변경으로 동작이 달라지면 [이슈](https://github.com/jangsejong/tistory-mcp/issues)로 알려 주세요(쿠키·세션 파일은 첨부하지 마세요).

이후 버전에서 바뀐 부분의 확인 범위는 [README 의 Changelog](../README.md#changelog) 에 버전별로 적습니다.
