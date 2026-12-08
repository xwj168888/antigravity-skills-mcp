# Cross-Platform MCP Configuration & Sync Guide

This directory keeps MCP definitions portable across **Mobile Web (Remote)**, **macOS Desktop**, and **Windows Desktop** without hardcoding machine-specific paths or leaking local binaries into cloud sessions.

---

## 1. Cloud-Universal MCPs (Account-Level Sync via Antigravity Marketplace)

Cloud-universal MCPs use **Streamable HTTP (`url`)** or hosted Marketplace plugins. Once enabled in your Antigravity account, they sync automatically across Mobile Web Remote and all Desktop devices without local dependencies.

### Currently Observed in This Workspace Account
- **`gemini-api`** (`gemini-api-docs` remote MCP -> `https://gemini-api-docs-mcp.dev`): Official up-to-date Gemini API & SDK documentation lookup.
- **`gmail`**: Cloud Gmail search, read, draft, and label management.
- **`google-antigravity-sdk`**: Skills/tooling for designing Antigravity agents.

### Recommended Marketplace Plugins for Multi-Device Workflows
Enable these directly in **Antigravity Marketplace** (instead of writing local `stdio` entries):
- **Google Workspace**: `antigravity-plugins-official/plugin/gdocs`, `gsheets`, `gslides`
- **Design & Media**: `antigravity-plugins-partners/plugin/figma`, `canva`
- **Cloud Hosting & DevOps**: `antigravity-plugins-partners/plugin/cloudflare`, `netlify`
- **Project Management**: `antigravity-plugins-partners/plugin/atlassian-twg-cli`

> Reference template for custom Streamable HTTP MCP endpoints: [`mcp_config.cloud.template.json`](./mcp_config.cloud.template.json).
> Note: Antigravity uses Streamable HTTP (`url`) for remote MCPs; legacy HTTP+SSE (`/sse`) endpoints require a local stdio bridge (`mcp-remote`) and therefore only work on Desktop.

---

## 2. Desktop-Local MCPs (Machine-Local Sync via Script)

Some MCP servers require local hardware, a desktop browser, or Node.js/CLI binaries and **cannot** run inside the Mobile Web cloud sandbox.

### `chrome-devtools-mcp`
- **Why local-only**: Launches/attaches to a local Chrome instance via Node.js (`npx chrome-devtools-mcp@latest`).
- **Why OS templates differ**:
  - **macOS / Linux** ([`mcp_config.macos.json`](./mcp_config.macos.json)): executes `"command": "npx"` directly.
  - **Windows** ([`mcp_config.windows.json`](./mcp_config.windows.json)): wraps execution with `"command": "cmd"`, `"args": ["/c", "npx", ...]` because Windows `npx` is a `.cmd` batch script and direct spawn fails with `-32000: Connection closed`.

### One-Click Local Sync (`sync_local_mcp.py`)

After cloning or pulling this repository on a new **macOS** or **Windows** computer:

**Prerequisite**: Node.js (`node` and `npx` on `PATH`) and Python 3.

1. **Preview changes (no files modified)**:
   ```bash
   # macOS / Linux
   python3 google_mcp/sync_local_mcp.py --dry-run

   # Windows (use py -3 or your Python 3 executable if `python` points to Python 2)
   py -3 google_mcp/sync_local_mcp.py --dry-run
   ```

2. **Apply to `~/.gemini/config/mcp_config.json`**:
   ```bash
   # macOS / Linux
   python3 google_mcp/sync_local_mcp.py

   # Windows
   py -3 google_mcp/sync_local_mcp.py
   ```
   The script automatically:
   - Detects Windows vs. macOS/Linux (`--os windows|macos` to override).
   - Handles missing or 0-byte `mcp_config.json` files safely.
   - Creates a timestamped backup (`mcp_config.json.bak.<timestamp>`) before updating a non-empty config.
   - Merges `chrome-devtools` non-destructively while preserving all other servers in `mcpServers`.

3. **Optional flags**:
   - `--isolated`: use an isolated temporary Chrome profile.
   - `--headless`: run Chrome headless without opening a visible browser window.
   - `--category-extensions`: enable Chrome extension debugging tools.
   - `--extra-args=<FLAG>`: pass any custom CLI flag (repeatable).
   - `--target <PATH>`: write to a custom `mcp_config.json` path.
   - `--remove`: cleanly remove only `chrome-devtools` from `mcpServers`.

4. **Activate**: Restart Antigravity or reload MCP servers via **Additional Options (`...`) > MCP Servers**.
