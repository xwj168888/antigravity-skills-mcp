# Workspace Agent Guidelines (`AGENTS.md`)

This repository standardizes Agent capabilities (Skills, MCP templates, and Cross-Environment Rules) so that **Mobile Web (Remote)**, **macOS Desktop**, and **Windows Desktop** deliver a consistent experience.

## Repository Layout
- `google_skill/<skill-name>/SKILL.md`: Project-scoped engineering and Gemini API skills (mapped 1-level-deep via `.agent/skills.json` for automatic Antigravity discovery; see `google_skill/SOURCES.md`).
- `google_mcp/`: Cross-platform MCP templates and desktop sync helper:
  - `mcp_config.macos.json` / `mcp_config.windows.json`: Local `chrome-devtools-mcp` templates.
  - `mcp_config.cloud.template.json`: Streamable HTTP cloud MCP reference.
  - `sync_local_mcp.py`: One-click script to merge desktop-local MCP config into `~/.gemini/config/mcp_config.json`.
  - `README.md`: Inventory of Cloud-Universal Marketplace MCPs vs. Desktop-Local MCPs.
- `.agent/skills.json`: Registers `google_skill` as the project skill discovery root.
- `.agent/rules/cross-env-fallback.md`: Always-on environment routing and fallback policy.
- `requirements.txt`: Reproducible Python dependencies (`langextract`, `google-genai`).

## Environment Policy (Desktop Local vs. Cloud Remote)
- **Desktop Local**: Prefer local `chrome-devtools` MCP for live browser/DOM/performance debugging and local Python 3 (`requirements.txt`) for execution.
- **Cloud / Mobile Web Remote**: If local MCP servers (`chrome-devtools-mcp`) or local binaries are unavailable, **do not stall or error out**—automatically fall back to cloud-available tools (`search_web`, `gemini-api-docs` MCP, built-in browser subagent, static code review, or Python scripts) and state the fallback in one concise sentence. See `.agent/rules/cross-env-fallback.md` for full rules.
