# Antigravity Cross-Platform Agent Config (`google_skill` & `google_mcp`)

Standardized project-level Agent setup designed to work consistently across **Mobile Web (Remote)**, **macOS Desktop**, and **Windows Desktop**.

## Directory Structure

- `google_skill/` — 31 project-scoped skills (26 from `addyosmani/agent-skills` + 5 from `google-gemini/gemini-skills`), flattened 1-level-deep (`google_skill/<skill-name>/SKILL.md`) and indexed in `google_skill/SOURCES.md`.
- `google_mcp/` — Portable MCP templates and one-click desktop sync script:
  - `mcp_config.macos.json` / `mcp_config.windows.json` — `chrome-devtools-mcp` templates for macOS/Linux (`npx`) and Windows (`cmd /c npx`).
  - `mcp_config.cloud.template.json` — Streamable HTTP reference template for cloud MCPs.
  - `sync_local_mcp.py` — Non-destructive sync script targeting `~/.gemini/config/mcp_config.json`.
  - `README.md` — Inventory of Cloud-Universal Marketplace MCPs vs. Desktop-Local MCPs.
- `.agent/skills.json` — Registers `google_skill/` so Antigravity automatically discovers all 31 skills when opening this repository in any environment.
- `.agent/rules/cross-env-fallback.md` & `AGENTS.md` — Always-on routing & graceful degradation rules (prioritizes local MCP/Python on Desktop; falls back to cloud-available tools in Remote Sandbox without stalling).
- `requirements.txt` — Reproducible Python dependencies (`langextract`, `google-genai`).

## Quick Start

### 1. Mobile Web (Remote)
Open this repository directly in Antigravity Mobile Web:
- All skills in `google_skill/` and rules in `.agent/rules/cross-env-fallback.md` activate automatically.
- Enable cloud-universal MCPs (e.g., `gemini-api`, `gmail`, Google Workspace, Figma) in **Antigravity Marketplace** for account-level sync.

### 2. macOS / Windows Desktop
After cloning or pulling this repository, sync the desktop-local `chrome-devtools` MCP into `~/.gemini/config/mcp_config.json`:

```bash
# macOS / Linux
python3 google_mcp/sync_local_mcp.py --dry-run
python3 google_mcp/sync_local_mcp.py

# Windows
py -3 google_mcp/sync_local_mcp.py --dry-run
py -3 google_mcp/sync_local_mcp.py
```

Optional Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```
