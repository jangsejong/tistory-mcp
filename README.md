<!-- mcp-name: io.github.jangsejong/tistory-mcp -->
<h1 align="center">tistory-mcp</h1>

<p align="center"><b>AI 에게 말로 시켜 티스토리(Tistory) 블로그 글을 쓰고, 올리고, 고칩니다.<br>올린 글은 기본이 비공개입니다. 직접 읽어 본 뒤 공개합니다.</b></p>
<p align="center">Claude 데스크톱 앱 · Claude Code · Cursor · VS Code 같은 AI 앱에 붙여 쓰는 MCP 서버입니다.</p>
<p align="center"><i>An unofficial MCP server for Tistory blogs — an AI writing assistant where a human reviews before anything goes public.</i></p>
<p align="center"><a href="https://github.com/jangsejong/tistory-mcp/blob/main/README.en.md">English README</a></p>

<p align="center">
<a href="https://pypi.org/project/tistory-mcp/"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/pypi.svg" alt="PyPI: tistory-mcp" height="20"></a>
<a href="https://pypi.org/project/tistory-mcp/"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/python.svg" alt="Python 3.11+" height="20"></a>
<a href="https://github.com/jangsejong/tistory-mcp/blob/main/LICENSE"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/license-mit.svg" alt="License: MIT" height="20"></a>
<a href="https://github.com/jangsejong/tistory-mcp/actions/workflows/ci.yml"><img src="https://github.com/jangsejong/tistory-mcp/actions/workflows/ci.yml/badge.svg" alt="CI" height="20"></a>
</p>

> **카카오·티스토리가 만든 도구가 아닙니다(비공식).** 티스토리가 내부 동작을 바꾸면 예고 없이 멈출 수 있고, 약관과 충돌할 수 있어 계정 제한 같은 위험은 쓰는 사람이 집니다. 먼저 [알아 둘 것](#쓰기-전에-알아-두세요)을 읽어 주세요.

## 이런 도구입니다

AI 앱 대화창에 평소 말하듯 쓰면, AI 가 내 티스토리 블로그에서 그 일을 대신 합니다.

| 하고 싶은 일 | 이렇게 말합니다 |
|---|---|
| 글 써서 올리기 | 제주 여행 후기를 써서 '일상' 카테고리에 **비공개로** 올려줘 |
| 공개로 바꾸기 | 읽어 봤어. 방금 올린 글 공개로 바꿔줘 |
| 글 고치기 | 제목에 '회고'가 들어간 글을 찾아서 오타만 고쳐줘. 공개 상태는 그대로 |
| 사진 넣기 | `C:\Users\이름\Pictures\사진.png` 를 올려서 방금 쓴 글 두 번째 문단 뒤에 넣어줘 |
| 내 글 보기 | 내 블로그 글 목록 보여줘 / 카테고리 보여줘 |
| 초안으로만 저장 | 이 내용은 초안으로만 저장해 둬. 올리지는 말고 |
| 남의 공개 글 읽기 | example.tistory.com 최근 글 5개 요약해줘 (로그인 없이 됩니다) |

올라간 글은 티스토리 글쓰기 화면에서 쓴 글처럼 제목·표·인용·목록 모양을 갖춥니다. 세 가지만 기억하세요.

- **사진**은 대화창에 끌어다 놓지 말고 파일 위치를 적습니다. Windows 는 사진 파일을 오른쪽 클릭해 **경로로 복사**를 누르면 됩니다(안 보이면 Shift 를 누른 채 오른쪽 클릭). png·jpg·gif·webp, 20MB 이하만 됩니다.
- **글을 고치거나 공개로 바꿀 때** AI 는 본문 전체를 다시 써서 바꿔 넣습니다. 방금 올린 글은 같은 대화에서 이어서 시키세요. 글쓰기 화면에서 직접 꾸민 글은 사진이나 서식이 달라질 수 있으니 고친 뒤 확인하세요.
- **초안**은 한 편만 보관됩니다. 티스토리 글쓰기 화면을 새로 열면 이어서 쓸지 묻습니다. 글 목록과 임시저장 목록에는 나오지 않습니다.

## 나도 쓸 수 있나요

필요한 것:

- 티스토리 블로그와 카카오 계정
- 카카오톡이 설치된 휴대폰 — 로그인할 때 승인 알림을 눌러야 합니다
- Windows · macOS · Linux PC, 그리고 Chrome 이나 Edge 브라우저
- 아래 AI 앱 가운데 하나 — **[Claude 데스크톱 앱](https://claude.ai/download)**(이 문서의 안내 기준), Claude Code, Cursor, VS Code, ChatGPT 데스크톱 앱 · Codex CLI, Gemini CLI

웹 브라우저에서 쓰는 AI(claude.ai, chatgpt.com)나 휴대폰 앱만으로는 쓸 수 없습니다. 내 PC 에 설치해 실행하는 프로그램이기 때문입니다.

AI 앱이 이미 있다면 새로 설치하는 것은 `uv` 하나이고, 처음 준비에 10분쯤 걸립니다.

## 쓰기 전에 알아 두세요

- **비공식입니다.** 티스토리의 공식 연결 통로(Open API)는 2024년 2월에 종료됐습니다. 이 도구는 티스토리 관리 화면이 쓰는 내부 통로를 대신 호출합니다. 티스토리·카카오 약관과 충돌할 수 있고, 계정 제한을 포함한 **모든 위험은 사용자 본인**이 집니다.
- **글 내용은 사용 중인 AI 서비스로 전달됩니다.** 비공개 글이라도 AI 가 읽거나 써 준 제목·본문은 그 AI 앱과 모델 제공사로 가고 대화 기록에 남을 수 있습니다. 보관 기간과 학습 사용 여부는 해당 서비스 설정에서 확인하세요.
- **로그인이 자주 풀립니다.** 짧으면 한 시간 남짓 만에 풀립니다. 그때마다 카카오톡 승인을 다시 해야 하므로 예약 발행 같은 무인 운영은 할 수 없습니다.
- **로그인 정보는 내 PC 에만 저장됩니다.** 개발자의 서버로 모이는 것이 없고 사용 기록도 수집하지 않습니다. 다만 저장된 파일(내 사용자 폴더 아래 `.config\tistory-mcp`)은 블로그 관리 권한 그 자체이니 남에게 주거나 문의 글에 붙이지 마세요. 그만 쓸 때는 `uvx tistory-mcp logout myblog.tistory.com` 으로 지웁니다.
- **이런 용도로는 쓰지 마세요.** 대량·반복 발행, 스팸, 검색 순위를 노린 글 양산, 내 것이 아닌 블로그에 글 쓰기. 내 블로그 글쓰기를 돕는 도구이고, 공개 전에 사람이 읽는 것을 전제로 만들었습니다.
- **설치는 공식 경로로.** 아래 안내의 `uvx tistory-mcp`(공식 PyPI 패키지)나 이 저장소를 쓰세요. `npx tistory-mcp` 는 이름만 같은 다른 프로젝트입니다.

자세한 내용은 [SECURITY.md](https://github.com/jangsejong/tistory-mcp/blob/main/SECURITY.md).

## 시작하기

Claude 데스크톱 앱 기준입니다. 다른 앱은 2단계만 다릅니다 — [앱별 설정](https://github.com/jangsejong/tistory-mcp/blob/main/docs/CLIENTS.md)을 보세요.

### 1단계 · uv 설치

[`uv`](https://docs.astral.sh/uv/getting-started/installation/) 는 이 도구를 내려받아 실행해 주는 프로그램입니다. 한 번만 설치합니다.

**Windows** — 시작 메뉴에서 `PowerShell` 을 찾아 열고, 아래 한 줄을 붙여 넣은 뒤 Enter 를 누릅니다.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

글자가 멈추고 입력 줄이 다시 나타나면 설치가 끝난 것입니다. PowerShell 창을 닫고 **새로 열어** 아래 한 줄로 확인합니다.

```powershell
uvx tistory-mcp --version
```

처음에는 내려받느라 1분쯤 걸리고 영어 줄이 여러 개 지나갑니다. **마지막 줄**에 `tistory-mcp` 와 버전 번호가 나오면 준비가 끝났습니다.

<details>
<summary>macOS · Linux</summary>

터미널을 열고 아래 한 줄을 실행합니다.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

터미널을 새로 열어 `uvx tistory-mcp --version` 으로 확인합니다.

</details>

### 2단계 · Claude 앱에 등록

1. Claude 데스크톱 앱의 설정을 엽니다. Windows 는 창 왼쪽 위 메뉴(☰) → **파일(File) → 설정(Settings)**, macOS 는 화면 맨 위 메뉴 막대의 **Claude → 설정(Settings)** 입니다.
2. **데스크톱 앱(Desktop app)** → 확장 프로그램(Extensions) 옆 **관리(Manage)** → 로컬 MCP 서버(Local MCP servers)의 **구성 편집(Edit Config)** 을 누릅니다. 예전 화면이면 **개발자(Developer)** 탭에 있습니다.
3. `claude_desktop_config.json` 파일을 메모장(macOS 는 텍스트 편집기)으로 엽니다. 폴더가 열렸다면 그 파일을 오른쪽 클릭 → **연결 프로그램**에서 고릅니다.
4. 파일 내용에 따라 아래 둘 중 하나를 하고 저장합니다.

   **비어 있거나 `{}` 뿐이면** — 모두 지우고 이것을 붙여 넣습니다.

   ```json
   {
     "mcpServers": {
       "tistory": {
         "command": "uvx",
         "args": ["tistory-mcp"]
       }
     }
   }
   ```

   **다른 내용이 있으면** — 지우지 말고, 맨 처음 `{` 바로 뒤에 이 한 줄을 붙여 넣습니다(끝의 쉼표까지).

   ```text
   "mcpServers": {"tistory": {"command": "uvx", "args": ["tistory-mcp"]}},
   ```

   이미 `"mcpServers"` 라는 글자가 있으면 [앱별 설정](https://github.com/jangsejong/tistory-mcp/blob/main/docs/CLIENTS.md#claude-desktop)을 보세요.
5. Claude 앱을 **완전히 종료**했다가 다시 엽니다. 창의 X 만 누르면 앱이 계속 켜져 있습니다. Windows 는 화면 오른쪽 아래 Claude 아이콘(안 보이면 `^` 를 누름)을 오른쪽 클릭 → **종료(Quit)**, macOS 는 **Cmd+Q** 입니다.
6. 대화 입력창의 **+** 버튼 → **커넥터(Connectors)** 에 `tistory` 가 보이면 성공입니다.

**Windows 에서 `tistory` 가 보이지 않으면** **구성 편집**이 앱이 읽지 않는 파일을 열었을 수 있습니다(앱의 알려진 문제). 파일 탐색기 주소창에 `%LOCALAPPDATA%\Claude-Data` 를 붙여 넣고, 그 안의 폴더에 있는 `claude_desktop_config.json` 에 4번과 5번을 다시 합니다. 그런 폴더가 없거나 그 파일에 이미 `tistory` 가 있으면 [문제 해결 2장](https://github.com/jangsejong/tistory-mcp/blob/main/docs/TROUBLESHOOTING.md#2-설치클라이언트-등록)을 보세요.

### 3단계 · 블로그 연결

새 대화를 열고 이렇게 말합니다. 주소는 내 블로그 주소로 바꾸세요.

> 내 티스토리 블로그 myblog.tistory.com 연결해줘

1. 앱이 도구를 써도 되는지 물으면 허용합니다.
2. 브라우저 창이 새로 뜨면 **카카오 로그인**을 합니다. 창이 다른 창 뒤에 숨어 있을 수 있습니다.
3. 휴대폰 **카카오톡에 온 승인 알림**을 누릅니다. 여기까지 4분 안에 마치세요. 더 걸리면 Claude 앱이 먼저 끊을 수 있습니다.
4. 창이 닫히고 AI 가 연결됐다고 답하면 끝입니다.

창이 뜨지 않거나 도중에 끊기면 PowerShell(터미널)에서 직접 로그인해도 됩니다.

```powershell
uvx tistory-mcp login myblog.tistory.com
```

로그인을 마친 뒤 `"host": "내 블로그 주소"` 가 든 몇 줄이 나오면 성공입니다. Claude 앱은 다시 켜지 않아도 됩니다.

### 4단계 · 첫 글 올리기

1. 이렇게 말합니다: **"제주 여행 후기를 써서 비공개로 올려줘"**
2. 티스토리 관리 화면의 글 목록에서 비공개로 올라온 글을 직접 읽어 봅니다.
3. 고칠 곳이 있으면 말로 시키고, 마음에 들면 같은 대화에서 **"방금 올린 글 공개로 바꿔줘"** 라고 합니다. 이때 비로소 공개됩니다.

올리다가 오류가 났다면 곧바로 다시 올리라고 하지 말고 **"글 목록부터 확인해줘"** 라고 하세요. 글이 이미 올라갔을 수 있고, 다시 올리면 같은 글이 두 개가 됩니다.

## 안전장치

- 올리는 글은 **기본이 비공개**입니다. 공개는 내가 그렇게 말했을 때만 됩니다.
- 삭제는 되돌릴 수 없어서, AI 가 한 번 더 확인한 뒤에만 지우게 돼 있습니다.
- 글 올리기와 고치기는 **1분에 한 번, 하루 20번**까지입니다. "다시 시도하세요" 라는 답은 고장이 아니라 이 제한입니다. 1분 뒤, 20번을 다 썼으면 내일 다시 하면 됩니다.
- 오류가 나도 자동으로 다시 올리지 않습니다. 같은 글이 여러 개 생기는 것을 막기 위해서입니다.
- 글쓰기 화면에 쓰던 글이나 먼저 저장한 초안이 있으면 덮어쓰기 전에 먼저 묻습니다.
- 위험한 코드는 글에서 걸러 내고, 그 과정에서 본문이 사라질 글은 올리지 않고 이유를 알려 줍니다.

전체 목록과 바꾸는 방법은 [참조 문서](https://github.com/jangsejong/tistory-mcp/blob/main/docs/REFERENCE.md#안전-기본값)에 있습니다.

## 막힐 때

- **"로그인이 풀렸다 / 세션이 만료됐다"** — [3단계](#3단계--블로그-연결)를 다시 합니다. 하룻밤 지나면 다시 로그인한다고 생각하면 됩니다.
- **로그인 창이 안 뜬다** — 다른 창 뒤에 숨었는지 먼저 보고, 없으면 `uvx tistory-mcp login myblog.tistory.com` 을 직접 실행합니다.
- **AI 가 티스토리를 모른다고 한다** — [2단계](#2단계--claude-앱에-등록)의 5·6번(완전히 종료, 커넥터에 `tistory` 가 보이는지)을 확인합니다. 그래도 없으면 [문제 해결 2장](https://github.com/jangsejong/tistory-mcp/blob/main/docs/TROUBLESHOOTING.md#2-설치클라이언트-등록)을 보세요.
- **수정했더니 글에 `#`, `**` 같은 기호가 그대로 보인다** — AI 에게 "마크다운 형식으로 다시 수정해줘" 라고 하세요.

그 밖의 문제는 [문제 해결 문서](https://github.com/jangsejong/tistory-mcp/blob/main/docs/TROUBLESHOOTING.md)에 증상별로 정리돼 있습니다. 해결되지 않으면 [이슈](https://github.com/jangsejong/tistory-mcp/issues)로 알려 주세요(로그인 정보 파일은 붙이지 마세요).

## 더 자세한 문서

| 문서 | 내용 |
|---|---|
| [앱별 설정](https://github.com/jangsejong/tistory-mcp/blob/main/docs/CLIENTS.md) | Claude Code · Cursor · VS Code · ChatGPT 데스크톱 앱 · Codex CLI · Gemini CLI 등록, 설치 버튼, pipx · pip · 소스 설치 |
| [참조](https://github.com/jangsejong/tistory-mcp/blob/main/docs/REFERENCE.md) | 도구 11개, 발행 흐름, 안전 기본값 전체, 환경변수, 명령줄, 실제 블로그 검증 현황 |
| [문제 해결](https://github.com/jangsejong/tistory-mcp/blob/main/docs/TROUBLESHOOTING.md) | 로그인 · 설치 · 발행 · 이미지 문제, 화면이 없는 환경(WSL · SSH)에서 로그인 |
| [구조](https://github.com/jangsejong/tistory-mcp/blob/main/docs/ARCHITECTURE.md) | 내부 구조와 설계 결정 |
| [보안](https://github.com/jangsejong/tistory-mcp/blob/main/SECURITY.md) · [기여](https://github.com/jangsejong/tistory-mcp/blob/main/CONTRIBUTING.md) | 다루는 데이터, 취약점 신고, 개발 환경과 PR 절차 |

개발자용 한 줄 요약: 표준 stdio MCP 서버이고 `uvx tistory-mcp` 로 실행합니다. 대부분의 앱은 `{"mcpServers":{"tistory":{"command":"uvx","args":["tistory-mcp"]}}}` 한 줄로 등록됩니다. Claude Code 는 `claude mcp add tistory --scope user -- uvx tistory-mcp`. 도구 11개는 실제 블로그에서 확인했습니다(2026-10-27).

## 라이선스와 감사

[MIT](https://github.com/jangsejong/tistory-mcp/blob/main/LICENSE) 라이선스입니다.

- [kim-se-hee/tistory-mcp](https://github.com/kim-se-hee/tistory-mcp) (MIT) — 티스토리 내부 엔드포인트를 실측해 정리한 `docs/api.md`. 이 저장소의 엔드포인트 지식은 그 문서를 따릅니다. npm 에 `tistory-mcp` 로 배포되는 별개의 TypeScript 프로젝트입니다.
- [aiarchitecturedev/aiarchitect-blog-mcp](https://github.com/aiarchitecturedev/aiarchitect-blog-mcp) — 도구 annotation 과 fail-closed 패턴을 참고했습니다.
- [tats-u/markdown-cjk-friendly](https://github.com/tats-u/markdown-cjk-friendly) (MIT) — 한글 옆 굵게 표시 규칙의 아이디어를 따랐습니다. 코드는 가져오지 않았습니다.

MCP 디렉터리: [Glama](https://glama.ai/mcp/servers/jangsejong/tistory-mcp)

## Changelog

### v0.2.4 (2026-12-21)
- 보안: 로그인에 쓰는 Playwright 의 최소 버전을 1.66.1 로 올렸습니다. Playwright 1.65.0~1.66.0 에 들어 있는 Node.js 에 `JSON.parse()` 메모리 손상 취약점([CVE-2026-143945](https://nodejs.org/en/blog/vulnerability/december-2026-json-parse-vulnerability))이 있습니다. 이 서버는 로그인할 때만 Playwright 를 잠깐 띄우며, 이 서버를 통해 취약점이 악용되는 경로는 찾지 못했습니다
- 업데이트 방법: 2026년 11월 10일~12월 19일에 설치했거나 업데이트했다면 꼭 올려 주세요. 터미널에서 `uvx --refresh tistory-mcp --version` 을 실행해 `0.2.4` 가 나오는지 확인한 뒤 AI 앱을 완전히 종료했다가 다시 켭니다. 다른 방법으로 설치했다면 `uv tool upgrade tistory-mcp` · `pipx upgrade tistory-mcp` · `pip install -U tistory-mcp` 중 맞는 것을 쓰세요
- 업데이트 뒤 로그인할 때 "브라우저를 열지 못했습니다" 가 나오면 `uvx tistory-mcp install-browser` 를 한 번 실행하세요(Chrome 이나 Edge 가 있으면 필요 없습니다)
- 도구 변경 없음. 실계정 확인은 하지 않았습니다(가짜 서버로 로그인 흐름만 시험)

<details>
<summary>이전 버전</summary>

### v0.2.3 (2026-12-17)
- 수정: 본문이 말없이 사라지던 문제. 변환·정화 뒤 내용이 남지 않으면 발행·수정을 거부합니다. 닫히지 않은 `<script>`·`<style>`·`<iframe>`·주석 등으로 뒷부분이 잘리는 본문도 거부하고 고치는 방법을 알려 줍니다
- 수정: `tistory_save_draft` 가 에디터에서 쓰던 자동저장 글을 확인 없이 덮어쓰던 문제. 슬롯에 글이 있으면 거부하고 `overwrite=true` 일 때만 덮어씁니다(인자 추가). 슬롯 상태를 읽지 못하면 저장하지 않습니다
- 수정: `**"방법"**라는`, `**50%**가` 처럼 문장부호와 한글 사이에서 굵게·취소선 기호가 그대로 남던 문제. 기호가 2개 이상일 때만 적용합니다(`*` 하나와 말끝 물결표 `~~!` 는 종전대로)
- 수정: 마크다운 표에 테두리가 없던 문제. 에디터와 같은 `border="1"` 과 `border-collapse` 를 붙입니다. 이미 올린 글은 다시 보내야 바뀝니다
- 동작 변경: 빈 본문으로 `tistory_publish_post` 를 부르면 거부합니다
- 문서: README(한/영)를 처음 쓰는 사람 기준으로 다시 썼습니다. Claude 데스크톱 앱 4단계 안내를 앞에 두고, 앱별 설정은 `docs/CLIENTS.md`, 도구·환경변수·검증 표는 `docs/REFERENCE.md` 로 옮겼습니다
- 문서: 배지 그림을 저장소(`assets/badges/`)에 넣었습니다. 외부 그림은 GitHub 의 그림 중계 서버가 막힌 망에서 깨져 보였습니다
- 문서: Windows 용 Claude 앱에서 구성 편집(Edit Config)이 앱이 읽지 않는 파일을 여는 문제의 대처법을 넣었습니다
- 문서: 영문 README 의 원격 로그인 안내가 `ssh -L` 로 잘못 적혀 있던 것을 `ssh -R` 로 바로잡았습니다
- 실계정 확인은 하지 않았습니다(가짜 서버 시험만)

### v0.2.2 (2026-12-16)
- 문서: 글 제목·본문이 사용 중인 AI 서비스로 전달된다는 안내와 설치 출처 안내 추가(README 한/영, SECURITY.md)
- 로그(예방): 하위 라이브러리 `httpcore` 의 로거를 WARNING 으로 고정. 루트 로거가 DEBUG 가 되면 응답 `Set-Cookie` 가 찍힐 수 있어 미리 막았습니다. 0.2.1 이하도 `TISTORY_MCP_LOG_LEVEL=DEBUG` 설정만으로는 찍히지 않는 것을 확인했습니다
- 도구 변경 없음

### v0.2.1 (2026-12-12)
- 문서: 설치 안내의 코드 블록이 닫히지 않아 「Claude Desktop」 이하 항목까지 코드로 보이던 문제 수정
- 문서: README(한/영)에 Glama 디렉터리 배지 추가
- 배포: Gemini CLI 확장 매니페스트 `gemini-extension.json` 추가(`uvx tistory-mcp` 를 등록)
- 메타데이터: MCP Registry 설명(`server.json`)에 한글 표기 '티스토리'와 비공개 기본값 명시
- 코드 변경 없음

### v0.2.0 (2026-10-27)
- 문서: 세션 수명 서술 정정 — "며칠~몇 주"가 아니라 실측 한 시간 남짓 만에 만료될 수 있음(`TSSESSION` 은 만료일 없는 세션 쿠키)
- 문서: 마크다운 변환 설명 정정 — 에디터 서식 속성은 제목·표·인용·목록에만 붙고 코드 블록은 일반 `<pre><code>`
- 문서: 세션 수명 서술 보강 — 한 시간 남짓 만에 만료된 세션도, 90분 무호출을 포함해 다섯 시간 가까이 유지되다 여섯 시간 무호출 사이에 만료된 세션도 있었음(실측 2026-10-27~28, 수명 예측 불가)
- 저장소: `.gitignore` 에 `/_private/`(로컬 전용 내부 자료 폴더) 추가

첫 공개 릴리스.

- 도구 11개 — 세션(`init`/`status`), 카테고리, 글 목록·조회, 공개 RSS, 발행·수정·삭제, 이미지 업로드, 자동저장 초안. 도구 설명·title 영문+한국어 병기.
- 안전 기본값 — 비공개 발행, 삭제 `confirm` + `destructiveHint`, 발행·수정 속도 제한(60초·하루 20회, 스레드 락), `*.tistory.com` 한정, CDP loopback 한정, nh3 본문 정화.
- 이미지 치환자 엄격 검증 — 비공개 0.1.x 에서 발견된 sanitize 우회를 수정.
- 발행 실패 뒤 재시도 시 중복 글 경고.
- 로그인 — 번들 Chromium → Chrome → Edge 순 폴백, `cdp_url` 로 외부 브라우저 접속, keyring 오류 안내.
- 배포 — PyPI `tistory-mcp`(`uvx tistory-mcp`), CLI 서브커맨드 `install-browser` / `login` / `status` / `logout` / `--version`.
- `tistory_list_posts` — 공개 범위 필터를 서버 어휘(`visible`/`hidden`/`protect`)로 매핑(다른 값은 서버가 400). `search_type` 에 `tag` 추가, 서버가 거부하는 `all` 제거.
- 실계정 검증 — 11개 도구 전부 실제 블로그에서 확인(비공개 테스트 글로 검증 뒤 삭제).
- Python ≥3.11.
- 비공개 개발 단계(v0.1.0~v0.1.4, 2026-09~10)의 이력은 이 항목으로 요약.

</details>
