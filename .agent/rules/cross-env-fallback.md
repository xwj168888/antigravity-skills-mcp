---
trigger: always_on
description: Cross-environment tool routing and graceful fallback rules between local desktop (macOS/Windows) and cloud remote sandbox.
---

# Cross-Environment Tool Routing & Graceful Fallback Rules

This repository is used across **Desktop Local environments (macOS / Windows)** and **Mobile Web / Cloud Remote Sandboxes**. Follow these rules strictly to avoid stalling or failing due to environment differences.

## 1. Environment Detection
- **Desktop Local**: Local stdio MCP servers (such as `chrome-devtools`) are active in your toolset, and a local Python/Node runtime is available.
- **Cloud / Mobile Web Remote Sandbox**: Local stdio MCP servers (such as `chrome-devtools` / `chrome-devtools-mcp`) are absent, disabled, or fail to initialize/connect.

## 2. Desktop Local Priority
When running in a **Desktop Local** environment:
1. Prefer local `chrome-devtools` MCP tools (`list_pages`, `new_page`, `navigate_page`, `take_snapshot`, `get_css_styles`, `evaluate_script`, performance/LCP tools) for live browser debugging, DOM/CSS inspection, network tracing, and Lighthouse/LCP profiling.
2. Prefer the local Python 3 environment (with dependencies from `requirements.txt`, including `langextract` and `google-genai`) when running project scripts or verification suites.
3. Prefer account-synced cloud MCPs (e.g., `gemini-api-docs`) for upstream Gemini API & SDK lookups.

## 3. Cloud Remote Sandbox Graceful Degradation
When running in a **Cloud / Mobile Web Remote Sandbox**—or whenever a local MCP tool is unavailable, disconnected, or returns a missing-tool / transport error:
1. **Never stall, loop-retry, or abort** just because `chrome-devtools-mcp` or another local binary is unavailable.
2. **Automatically switch** to cloud-available alternatives based on task type:
   - **Static web / documentation lookup**: Use `search_web`, `gemini_search_docs` / `gemini_get_doc`, or a Python HTTP fetch script (when network access is permitted).
   - **UI / frontend / browser tasks**: Use the built-in cloud browser subagent (if available for live web UI interaction) or fall back to static source inspection (HTML/CSS/JS review), component/unit/integration tests, and headless verification scripts.
   - **Python tasks (`langextract`, `google-genai`)**: Check whether the package is importable (`python3 -c "import langextract, google.genai"`); if missing, install from `requirements.txt` when allowed, or gracefully fall back to Python standard library / REST API calls / mocked unit tests and report clearly.
3. **Notify concisely**: Whenever fallback mode is triggered, inform the user in **one short sentence** explaining which local capability was unavailable and which cloud/code fallback was used.

## 4. Cross-Device Portability Hygiene
- Keep all project skills strictly **one level deep** at `google_skill/<skill-name>/SKILL.md` (mapped automatically via `.agent/skills.json`) so Antigravity auto-discovers them everywhere.
- Never commit machine-local absolute paths (e.g., `C:\Users\...`, `/Users/...`), local `.bak.*` config backups, or API keys (`GEMINI_API_KEY`) into `.agent/`, `google_skill/`, `google_mcp/`, or git history.
- Keep desktop-only stdio MCP configs isolated in `google_mcp/` templates and synced locally via `google_mcp/sync_local_mcp.py`.
