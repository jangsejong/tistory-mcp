# AI 앱별 설정

[README](../README.md) 의 「시작하기」는 Claude 데스크톱 앱 기준입니다. 이 문서는 다른 앱에 등록하는 방법과 `uvx` 말고 다른 설치 방법을 모았습니다. 어느 앱이든 먼저 [uv 를 설치](../README.md#1단계--uv-설치)해야 합니다.

- [설치 버튼](#설치-버튼) · [Claude Code](#claude-code) · [Claude Desktop](#claude-desktop) · [Cursor](#cursor) · [VS Code (Copilot)](#vs-code-copilot) · [Codex CLI · ChatGPT 데스크톱 앱](#codex-cli--chatgpt-데스크톱-앱) · [Gemini CLI](#gemini-cli)
- [다른 설치 방법](#다른-설치-방법)

웹 브라우저에서 쓰는 AI(claude.ai, chatgpt.com)와 휴대폰 앱에는 등록할 수 없습니다. 이 서버는 내 PC 에서 실행되는 프로그램(stdio MCP 서버)이기 때문입니다.

## 설치 버튼

[<img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/install-vscode.svg" alt="Install in VS Code" height="20">](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522tistory%2522%252C%2522command%2522%253A%2522uvx%2522%252C%2522args%2522%253A%255B%2522tistory-mcp%2522%255D%257D) [<img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/install-cursor.svg" alt="Install in Cursor" height="20">](https://cursor.com/install-mcp?name=tistory&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJ0aXN0b3J5LW1jcCJdfQ%3D%3D)

VS Code 와 Cursor 는 위 버튼으로 같은 설정을 넣을 수 있습니다.

## 공통 형식

대부분의 앱은 아래 한 줄이면 됩니다. 환경변수는 각 클라이언트의 `env` 항목으로 넘깁니다.

```json
{"mcpServers":{"tistory":{"command":"uvx","args":["tistory-mcp"]}}}
```

## Claude Code

```bash
claude mcp add tistory --scope user -- uvx tistory-mcp
claude mcp list        # 확인
claude mcp remove tistory
```

`--scope user` 는 모든 프로젝트에서, 생략(`local`)하면 현재 프로젝트에서만 보입니다. 프로젝트에 `.mcp.json` 을 두는 `project` 범위도 있습니다(이 저장소의 `.mcp.json.example` 참고).

플러그인으로 설치할 수도 있습니다(같은 `uvx tistory-mcp` 를 등록):

```text
/plugin marketplace add jangsejong/tistory-mcp
/plugin install tistory@tistory-mcp
```

로그인 도구가 도중에 끊기면 서버 항목에 `"timeout"`(밀리초)을 주거나 `MCP_TOOL_TIMEOUT` 환경변수를 늘리고, 그래도 안 되면 터미널에서 `tistory-mcp login` 을 쓰세요.


## Claude Desktop

1. 설정을 엽니다. macOS 는 화면 맨 위 메뉴 막대의 **Claude → 설정(Settings)**, Windows 는 창 왼쪽 위 메뉴(☰) → **파일(File) → 설정(Settings)** 입니다.
2. **데스크톱 앱(Desktop app)** → 확장 프로그램(Extensions) 옆 **관리(Manage)** → 로컬 MCP 서버(Local MCP servers)의 **구성 편집(Edit Config)** 을 누릅니다. 예전 화면이면 **개발자(Developer)** 탭에 있습니다.
3. 열린 `claude_desktop_config.json` 이 비어 있거나 `{}` 뿐이면 모두 지우고 아래 내용을 넣어 저장합니다. 폴더만 열리면 그 안의 파일을 텍스트 편집기로 여세요.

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

   다른 내용이 있으면 지우지 마세요.

   - `"mcpServers"` 가 없으면 맨 처음 `{` 바로 뒤에 `"mcpServers": {"tistory": {"command": "uvx", "args": ["tistory-mcp"]}},` 를 붙여 넣습니다(끝의 쉼표까지).
   - `"mcpServers"` 가 있으면 `"mcpServers": {` 바로 뒤에 `"tistory": {"command": "uvx", "args": ["tistory-mcp"]},` 를 붙여 넣습니다. 다른 서버가 하나도 없는 빈 `{}` 였다면 끝의 쉼표는 뺍니다.
4. Claude Desktop 을 **완전히 종료**했다가 다시 엽니다. 창만 닫으면 안 됩니다. Windows 는 화면 오른쪽 아래 Claude 아이콘을 오른쪽 클릭 → **종료(Quit)**, macOS 는 **Cmd+Q** 입니다.
5. 입력창의 **+** 버튼 → **커넥터(Connectors)** 에 `tistory` 가 보이면 등록된 것입니다.

설정 파일 위치:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows(공식 문서): `%APPDATA%\Claude\claude_desktop_config.json`
- Windows(요즘 설치본): `%LOCALAPPDATA%\Claude-Data\<패키지 이름>\claude_desktop_config.json` — 구성 편집으로 고쳐도 반영되지 않으면 [문제 해결 2.5](TROUBLESHOOTING.md#25-windows-에서-설정을-저장해도-서버가-안-보임)

서버가 뜨지 않으면 앱이 `uvx` 를 찾지 못한 경우가 많습니다. 터미널에서 `which uvx`(macOS) 또는 `where.exe uvx`(Windows)로 얻은 전체 경로를 `command` 에 넣으세요. Windows 경로는 JSON 안에서 역슬래시를 두 번 씁니다(예: `"C:\\Users\\이름\\.local\\bin\\uvx.exe"`). 자세한 내용은 [문제 해결 2.1](TROUBLESHOOTING.md#21-gui-앱이-uvx-를-못-찾음).

## Cursor

2026년 말 기준 공식 문서는 제품을 Grok Build 로 표기합니다. 설정 파일 위치는 그대로입니다.

전역 `~/.cursor/mcp.json` 또는 프로젝트 `.cursor/mcp.json`:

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

[맨 위의 설치 버튼](#설치-버튼)을 눌러도 같은 설정이 들어갑니다.


## VS Code (Copilot)

워크스페이스 `.vscode/mcp.json` (VS Code 는 `mcpServers` 가 아니라 `servers` 키를 씁니다):

```json
{
  "servers": {
    "tistory": {
      "type": "stdio",
      "command": "uvx",
      "args": ["tistory-mcp"]
    }
  }
}
```

사용자 프로필에 두려면 명령 팔레트에서 **MCP: Open User Configuration** 으로 `mcp.json` 을 열어 같은 내용을 넣거나, 터미널에서 `code --add-mcp '{"name":"tistory","type":"stdio","command":"uvx","args":["tistory-mcp"]}'` 를 실행합니다. [맨 위의 설치 버튼](#설치-버튼)도 같은 일을 합니다(바로 설치하지 않고 설정 확인 화면을 엽니다).


## Codex CLI · ChatGPT 데스크톱 앱

```bash
codex mcp add tistory -- uvx tistory-mcp
```

또는 `~/.codex/config.toml`:

```toml
[mcp_servers.tistory]
command = "uvx"
args = ["tistory-mcp"]
```

Codex 의 도구 호출 제한(`tool_timeout_sec`)은 기본 60초라 브라우저 로그인이 그 안에 끝나기 어렵습니다. 같은 테이블에 `tool_timeout_sec = 600` 을 두거나, 터미널에서 `tistory-mcp login myblog.tistory.com` 으로 먼저 로그인해 두세요.


**ChatGPT 데스크톱 앱**은 Codex CLI 와 같은 설정을 함께 씁니다. 앱에서 넣으려면 **Settings → MCP servers → Add server** 에서 이름 `tistory`, 종류 **STDIO**, 명령 `uvx tistory-mcp` 를 입력하고 저장한 뒤 **Restart** 를 누릅니다. 도구 호출 제한이 같으므로 로그인은 터미널에서 먼저 해 두세요. (공식 문서 기준이며 이 프로젝트에서 직접 시험하지는 않았습니다.)

## Gemini CLI

Gemini CLI 문서는 무료·Google One 사용자의 경우 2026년 6월부터 Antigravity CLI 로 대체됐다고 안내합니다. 아래는 Gemini CLI 기준입니다.

```bash
gemini mcp add -s user tistory uvx tistory-mcp
```

또는 `~/.gemini/settings.json` (프로젝트는 `.gemini/settings.json`):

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


그 밖의 클라이언트는 위의 공통 JSON(`mcpServers` 형식)을 해당 클라이언트의 MCP 설정 파일에 넣으면 됩니다.

## 다른 설치 방법

### pipx / pip

```bash
pipx install tistory-mcp          # 또는 가상환경에서 pip install tistory-mcp
tistory-mcp --version
```

이 경우 클라이언트 설정의 `command` 는 `uvx` 대신 `tistory-mcp` 로, `args` 는 빈 배열로 둡니다.

### 소스에서 (개발용)

```bash
git clone https://github.com/jangsejong/tistory-mcp.git
cd tistory-mcp
bash scripts/setup.sh             # venv + 의존성 + Chromium + ruff/pytest  (--no-browser 로 Chromium 생략)
claude mcp add tistory -- "$PWD/.venv/bin/tistory-mcp"
```

개발 보조 스크립트:

```bash
python scripts/mcp_probe.py .venv/bin/tistory-mcp                    # initialize + tools/list 핸드셰이크
python scripts/mcp_call.py  .venv/bin/tistory-mcp -- tistory_fetch_public_posts '{"blog_url":"example.tistory.com","limit":3}'
python scripts/mcp_call.py  .venv/bin/tistory-mcp -- tistory_publish_post @args.json   # 긴 본문은 @파일
```

개발 환경과 검사 명령은 [CONTRIBUTING.md](../CONTRIBUTING.md) 를 보세요.
