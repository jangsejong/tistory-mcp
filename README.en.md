<h1 align="center">tistory-mcp</h1>

<p align="center"><b>Tell your AI what to write, and it writes, publishes and edits posts on your Tistory (티스토리) blog.<br>Posts go up private by default. You read them first, then make them public.</b></p>
<p align="center">Tistory is a Korean blogging service run by Kakao. This is an unofficial MCP server (an add-on program) for AI apps such as Claude Desktop, Claude Code, Cursor and VS Code.</p>
<p align="center"><a href="https://github.com/jangsejong/tistory-mcp/blob/main/README.md">한국어 README</a> (primary, includes the Changelog)</p>

<p align="center">
<a href="https://pypi.org/project/tistory-mcp/"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/pypi.svg" alt="PyPI: tistory-mcp" height="20"></a>
<a href="https://pypi.org/project/tistory-mcp/"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/python.svg" alt="Python 3.11+" height="20"></a>
<a href="https://github.com/jangsejong/tistory-mcp/blob/main/LICENSE"><img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/license-mit.svg" alt="License: MIT" height="20"></a>
<a href="https://github.com/jangsejong/tistory-mcp/actions/workflows/ci.yml"><img src="https://github.com/jangsejong/tistory-mcp/actions/workflows/ci.yml/badge.svg" alt="CI" height="20"></a>
</p>

> **Unofficial. Not made by, or affiliated with, Kakao or Tistory.** It can stop working without notice whenever Tistory changes its internals. It may also conflict with the terms of service, so you use it at your own risk. Please read [Before you use it](#before-you-use-it) first.

## What it is

Type a request in your AI app in everyday language, and the AI carries it out on your Tistory blog.

| You want to | You say |
|---|---|
| Write and publish | Write a post about my Jeju trip and publish it **as private** in the "Daily" category |
| Make it public | I've read it. Make the post you just published public |
| Edit a post | Find the post with "retrospective" in the title and fix typos only. Leave its visibility as it is |
| Add a picture | Upload `C:\Users\me\Pictures\photo.png` and put it after the second paragraph of the post you just wrote |
| See your posts | Show my post list / show my categories |
| Save without publishing | Save this as a draft only. Do not publish |
| Read someone's public posts | Summarize the 5 latest posts on example.tistory.com (no login needed) |

Headings, tables, quotes and lists come out looking like a post written in the Tistory editor. Three things to remember:

- **Pictures**: give the file's location instead of dragging the picture into the chat. On Windows, right-click the file and choose **Copy as path** (if it is missing, hold Shift while right-clicking). PNG, JPG, GIF or WebP, up to 20 MB.
- **Editing a post or making it public**: the AI rewrites and replaces the whole body. For a post it has just published, keep going in the same chat. In a post you designed by hand in the Tistory editor, pictures or formatting may change, so check it afterwards.
- **Drafts**: only one is kept. Open a new post in the Tistory editor and it asks whether to continue the draft. It does not appear in your post list or in the list of saved drafts.

## Can I use it?

You need:

- a Tistory blog and the Kakao account that owns it
- a phone with the KakaoTalk app — you must tap an approval notification when you log in
- a Windows, macOS or Linux computer with Chrome or Edge
- one of these AI apps: **[Claude Desktop](https://claude.ai/download)** (used in the steps below), Claude Code, Cursor, VS Code, the ChatGPT desktop app or Codex CLI, Gemini CLI

It does not work with AI in a web browser (claude.ai, chatgpt.com) or with a phone app alone, because it is a program that runs on your own computer.

If you already have the AI app, the only thing to install is `uv`. Setup takes about 10 minutes.

## Before you use it

- **Unofficial.** Tistory shut down its Open API in February 2024. This tool calls the internal API that Tistory's own dashboard uses. That may conflict with the Tistory/Kakao terms of service. **You use it at your own risk, including possible restrictions on your account.**
- **Your post content goes to your AI service.** Titles and bodies the AI reads or writes, private posts included, are sent to the AI app you use and its model provider, and may stay in the chat history. Check that service's retention and training settings.
- **Logins expire often.** Sometimes after about an hour. Each time you must approve in KakaoTalk again, so scheduled or unattended posting is not possible.
- **Login data stays on your computer.** Nothing is collected by the developer and there is no telemetry. The saved login file (under `.config/tistory-mcp` in your user folder) gives full admin access to your blog, so never share it or attach it to an issue. When you are done with the tool, `uvx tistory-mcp logout myblog.tistory.com` deletes it.
- **Not for** bulk or repeated posting, spam, SEO content farms, or blogs you do not own. It is a writing assistant for your own blog, with a human reading each post before it goes public.
- **Install from the official source.** Use `uvx tistory-mcp` (the official PyPI package) or this repository. `npx tistory-mcp` is a different project that shares the name.

Details and how to report a vulnerability: [SECURITY.md](https://github.com/jangsejong/tistory-mcp/blob/main/SECURITY.md) (Korean, with an English summary at the end).

## Get started

These steps are for Claude Desktop. For other apps only step 2 differs — see [Other apps](#other-apps).

### Step 1 · Install uv

[`uv`](https://docs.astral.sh/uv/getting-started/installation/) is a free program that downloads and runs this tool for you. Install it once.

**Windows** — open `PowerShell` from the Start menu, paste this line and press Enter.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

When the text stops and the prompt comes back, it is installed. Close PowerShell, open a **new** one and check with this line.

```powershell
uvx tistory-mcp --version
```

The first run takes about a minute to download and prints several lines. If the **last line** shows `tistory-mcp` and a version number, you are ready.

<details>
<summary>macOS · Linux</summary>

Open a terminal and run:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal and check with `uvx tistory-mcp --version`.

</details>

### Step 2 · Register it in Claude Desktop

1. Open the app's settings. Windows: the menu (☰) at the top left of the window → **File → Settings…**. macOS: **Claude → Settings…** in the menu bar at the top of the screen.
2. Go to **Desktop app** → **Manage** next to Extensions → **Edit Config** under Local MCP servers. In the older settings screen it is on the **Developer** tab.
3. Open `claude_desktop_config.json` in Notepad (TextEdit on macOS). If a folder opened instead, right-click that file there and pick the editor under **Open with**.
4. Do one of these two, then save.

   **If the file is empty or only has `{}`** — delete everything and paste this:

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

   **If it has anything else in it** — do not delete it. Paste this one line right after the very first `{`, including the comma at the end:

   ```text
   "mcpServers": {"tistory": {"command": "uvx", "args": ["tistory-mcp"]}},
   ```

   If the file already has `"mcpServers"` in it, add only `"tistory": {"command": "uvx", "args": ["tistory-mcp"]},` right after `"mcpServers": {`. If those braces were empty (`{}`), leave out the final comma.
5. **Quit Claude Desktop completely** and open it again. Closing the window leaves the app running. On Windows, right-click the Claude icon at the bottom right of the screen (click `^` if it is hidden) → **Quit**. On macOS, press **Cmd+Q**.
6. Click **+** in the message box → **Connectors**. If `tistory` is listed, it worked.

**If `tistory` is missing on Windows**, Edit Config may have opened a file that the app does not read (a [known problem](https://github.com/anthropics/claude-code/issues/26073) in the app). Paste `%LOCALAPPDATA%\Claude-Data` into the File Explorer address bar, open the folder inside it, and repeat items 4 and 5 with the `claude_desktop_config.json` you find there. If there is no such folder, or the file already has `tistory` in it, see [If you get stuck](#if-you-get-stuck).

### Step 3 · Connect your blog

Start a new chat and say this, with your own blog address:

> Connect my Tistory blog myblog.tistory.com

1. If the app asks whether it may use the tool, allow it.
2. A browser window opens. Log in with **Kakao**. The window may be hidden behind other windows.
3. Tap the **approval notification in KakaoTalk** on your phone. Finish all of this within 4 minutes, or Claude Desktop may stop waiting.
4. The window closes and the AI says the blog is connected.

If no window appears or the app gives up waiting, log in from PowerShell (or a terminal) instead:

```powershell
uvx tistory-mcp login myblog.tistory.com
```

After you log in, a few lines containing `"host": "your blog address"` mean it worked. You do not need to restart Claude Desktop.

### Step 4 · Publish your first post

1. Say: **"Write a post about my Jeju trip and publish it as private."**
2. Read the private post in your Tistory admin post list.
3. Ask for changes in plain words. When you are happy, say in the same chat **"Make the post you just published public."** Only then does it go public.

If publishing ends in an error, do not ask to publish again right away. Say **"Check my post list first."** The post may already exist, and publishing again would create a second copy.

## Safety defaults

- Posts are **private by default**. They go public only when you say so.
- Deleting cannot be undone, so the AI must confirm with you first.
- Publishing and editing are limited to **once a minute and 20 times a day**. A "try again" reply is this limit, not a failure. Try again in a minute, or tomorrow if you have used all 20.
- Nothing is retried automatically after an error, so the same post is not created twice.
- If the editor already holds something you were writing, or an earlier draft, you are asked before it is overwritten.
- Unsafe code is stripped from the body, and a post whose body would be lost in that step is refused with the reason.

The full list, and how to change each default, is in [For developers](#for-developers).

## If you get stuck

The tool's own messages are in Korean. In a chat the AI normally explains them in your language.

- **"Login expired" / "session expired"** — do [Step 3](#step-3--connect-your-blog) again. Expect to log in again after a night.
- **No login window** — check behind other windows, then run `uvx tistory-mcp login myblog.tistory.com` yourself. If you have neither Chrome nor Edge, run `uvx tistory-mcp install-browser` first (about 300 MB).
- **The AI does not know about Tistory** — check items 5 and 6 of [Step 2](#step-2--register-it-in-claude-desktop). If `tistory` is still missing, find the full path of `uvx` (`where.exe uvx` on Windows, `which uvx` on macOS) and put it in `"command"` in place of `"uvx"`. On Windows write every backslash twice: `"C:\\Users\\me\\.local\\bin\\uvx.exe"`.
- **Symbols like `#` or `**` show up after an edit** — tell the AI "edit it again in markdown format."

More cases are in the [troubleshooting guide](https://github.com/jangsejong/tistory-mcp/blob/main/docs/TROUBLESHOOTING.md) (Korean), including logging in on machines without a display (WSL, SSH). If that does not help, open an [issue](https://github.com/jangsejong/tistory-mcp/issues) — never attach your login file.

## Other apps

Any app that takes the common `mcpServers` form (Cursor `~/.cursor/mcp.json`, Gemini CLI `~/.gemini/settings.json`, …) needs one line:

```json
{"mcpServers":{"tistory":{"command":"uvx","args":["tistory-mcp"]}}}
```

- **Claude Code**: `claude mcp add tistory --scope user -- uvx tistory-mcp`
- **VS Code**: `.vscode/mcp.json` uses a `servers` key with `"type": "stdio"`. [<img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/install-vscode.svg" alt="Install in VS Code" height="20">](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522tistory%2522%252C%2522command%2522%253A%2522uvx%2522%252C%2522args%2522%253A%255B%2522tistory-mcp%2522%255D%257D)
- **Cursor**: [<img src="https://raw.githubusercontent.com/jangsejong/tistory-mcp/main/assets/badges/install-cursor.svg" alt="Install in Cursor" height="20">](https://cursor.com/install-mcp?name=tistory&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJ0aXN0b3J5LW1jcCJdfQ%3D%3D)
- **Codex CLI / ChatGPT desktop app**: `codex mcp add tistory -- uvx tistory-mcp`, or `[mcp_servers.tistory]` in `~/.codex/config.toml`. Tool calls time out after 60 seconds by default, so log in from a terminal first. The ChatGPT desktop app shares this configuration according to its official documentation; this project has not tested it.

Per-app details are in [docs/CLIENTS.md](https://github.com/jangsejong/tistory-mcp/blob/main/docs/CLIENTS.md) (Korean).

## For developers

A standard stdio MCP server with 11 tools, run as `uvx tistory-mcp`. All 11 tools were verified on a real blog (2026-10-27, with private test posts that were deleted afterwards). The v0.2.3 changes (vanishing-body check, draft-overwrite check, table borders) were tested against a mock server only.

<details>
<summary>Tools</summary>

| Tool | Kind | What it does | Login |
|---|---|---|---|
| `tistory_session_init` | write | Opens a browser for the Kakao login and saves the cookies. `cdp_url` attaches to an already-running browser | performs it |
| `tistory_session_status` | read | Saved session exists? When does it expire? Is it live right now? | no |
| `tistory_get_categories` | read | Category tree with integer ids (`category` in publish/update takes the id) | yes |
| `tistory_list_posts` | read | Admin list incl. private posts; keyword / visibility / category / page | yes |
| `tistory_get_post` | read | Metadata + rendered body HTML, private posts included | yes |
| `tistory_fetch_public_posts` | read | RSS of any blog | **no** |
| `tistory_publish_post` | write | Creates a **new** post; markdown → editor-styled HTML; **private** by default; rate-limited; never auto-retry | yes |
| `tistory_update_post` | write | Full-body update; keeps title/category/visibility/slug/tags when omitted; `content_format` defaults to `html` | yes |
| `tistory_delete_post` | destructive | Permanent; requires `confirm=true` | yes |
| `tistory_upload_image` | write | Returns `substitution` (paste into the body) + `attachment_ref` (pass in `attachments`, or the image breaks after ~15 days) | yes |
| `tistory_save_draft` | write | Writes the editor's single autosave slot — not a list of drafts. Refused when the slot already holds a draft, unless `overwrite=true` | yes |

Tool titles and descriptions are bilingual (English + Korean).

</details>

<details>
<summary>Safety defaults in full</summary>

| | Default | Override |
|---|---|---|
| Publish visibility | **private** | pass `visibility="public"` explicitly |
| Delete | refused without `confirm=true`; MCP `destructiveHint` set | — |
| Publish/update rate | 60 s apart, 20 per day (thread-locked within the process) | `TISTORY_MCP_MIN_INTERVAL_SEC`, `TISTORY_MCP_DAILY_CAP` (0 disables) |
| Publish retry | never automatic — every `publish` call creates a **new** post | — |
| Target hosts | `*.tistory.com` only | `TISTORY_MCP_ALLOW_ANY_HOST=1` |
| Browser CDP address | loopback only | `TISTORY_MCP_ALLOW_REMOTE_CDP=1` |
| Body HTML | sanitized with [nh3](https://github.com/messense/nh3): `script`/`on*` removed, `http`/`https`/`mailto`/`tel` only | — |
| Image substitutions | must match exactly what `tistory_upload_image` returned | — |
| Vanishing body | publish/update refused when nothing is left after conversion and sanitizing, or when an unclosed `<script>`/`<style>`/comment would swallow the rest | wrap tag names in backticks or write `&lt;script&gt;` |
| Draft overwrite | `tistory_save_draft` refused when the autosave slot already holds a draft | `overwrite=true` after the user agrees |

</details>

<details>
<summary>Environment variables and CLI</summary>

| Variable | Default | Meaning |
|---|---|---|
| `TISTORY_MCP_HOME` | `~/.config/tistory-mcp` | Session and rate-limit state. Honors `XDG_CONFIG_HOME`; on Windows it is `C:\Users\<you>\.config\tistory-mcp` |
| `TISTORY_MCP_SESSION_STORE` | `file` | `file` (0600 JSON) or `keyring` (needs `pip install "tistory-mcp[keyring]"`; Linux needs Secret Service; not supported on Windows) |
| `TISTORY_MCP_MIN_INTERVAL_SEC` | `60` | Minimum seconds between publish/update; `0` disables |
| `TISTORY_MCP_DAILY_CAP` | `20` | Publish/update calls per day; `0` disables |
| `TISTORY_MCP_ALLOW_ANY_HOST` | unset | `1` allows hosts other than `*.tistory.com` (custom domains) |
| `TISTORY_MCP_CDP_URL` | unset | CDP address used when the `cdp_url` argument is omitted |
| `TISTORY_MCP_ALLOW_REMOTE_CDP` | unset | `1` allows non-loopback CDP addresses |
| `TISTORY_MCP_LOG_LEVEL` | `INFO` | stderr log level |

CLI: `tistory-mcp` (no arguments) runs the stdio server; `tistory-mcp --version`, `install-browser`, `login <blog> [--cdp-url URL] [--timeout SEC]`, `status <blog>`, `logout <blog>`.

No display (WSL, SSH, containers): on a desktop computer, start Chrome or Edge with `--remote-debugging-port=9222 --user-data-dir=<a new empty folder>`, then run `tistory-mcp login myblog.tistory.com --cdp-url http://127.0.0.1:9222`. For a remote server, connect from that computer with `ssh -R 9222:127.0.0.1:9222 user@server` first.

</details>

Korean documents: [reference](https://github.com/jangsejong/tistory-mcp/blob/main/docs/REFERENCE.md) · [architecture](https://github.com/jangsejong/tistory-mcp/blob/main/docs/ARCHITECTURE.md) · [contributing](https://github.com/jangsejong/tistory-mcp/blob/main/CONTRIBUTING.md) · [changelog](https://github.com/jangsejong/tistory-mcp/blob/main/README.md#changelog)

## License and credits

[MIT](https://github.com/jangsejong/tistory-mcp/blob/main/LICENSE).

Credits: [kim-se-hee/tistory-mcp](https://github.com/kim-se-hee/tistory-mcp) (MIT) for the endpoint observations in its `docs/api.md` — a separate project; [aiarchitecturedev/aiarchitect-blog-mcp](https://github.com/aiarchitecturedev/aiarchitect-blog-mcp) for the tool-annotation and fail-closed patterns; [tats-u/markdown-cjk-friendly](https://github.com/tats-u/markdown-cjk-friendly) (MIT) for the idea behind emphasis next to CJK text (no code copied).

MCP directory: [Glama](https://glama.ai/mcp/servers/jangsejong/tistory-mcp)
