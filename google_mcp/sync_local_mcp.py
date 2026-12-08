#!/usr/bin/env python3
"""Sync project-defined desktop-local MCP servers into Antigravity global config.

Reads the OS-appropriate template in `google_mcp/` (`mcp_config.windows.json` or
`mcp_config.macos.json`) and merges `chrome-devtools` non-destructively into the
local Antigravity `mcp_config.json` (`~/.gemini/config/mcp_config.json` by
default), preserving all existing MCP server entries.
"""

from __future__ import annotations

import argparse
import copy
import datetime
import json
import platform
import shutil
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TARGET = Path.home() / ".gemini" / "config" / "mcp_config.json"
MANAGED_SERVER_KEY = "chrome-devtools"


def detect_os_profile(requested: str) -> str:
    """Resolve target OS profile ('windows' or 'macos')."""
    if requested in ("windows", "macos"):
        return requested
    system = platform.system().lower()
    if system.startswith("win"):
        return "windows"
    # Both macOS (Darwin) and Linux execute `npx` directly without `cmd /c`.
    return "macos"


def load_template(os_profile: str) -> dict[str, Any]:
    """Load the OS-specific MCP config template from `google_mcp/`."""
    filename = f"mcp_config.{os_profile}.json"
    template_path = SCRIPT_DIR / filename
    if not template_path.is_file():
        raise FileNotFoundError(f"MCP template not found: {template_path}")
    with template_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
        raise ValueError(f"Invalid template schema in {template_path}")
    return data


def load_existing_config(target_path: Path) -> tuple[dict[str, Any], bool]:
    """Load existing `mcp_config.json`, safely handling missing or 0-byte files.

    Returns (parsed_config, had_nonempty_file).
    """
    if not target_path.exists():
        return {"mcpServers": {}}, False

    raw = target_path.read_text(encoding="utf-8")
    if not raw.strip():
        # Antigravity often initializes ~/.gemini/config/mcp_config.json as a 0-byte file.
        return {"mcpServers": {}}, False

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Target file '{target_path}' contains invalid JSON ({exc}). "
            "Refusing to overwrite; please fix or back up the file manually."
        ) from exc

    if not isinstance(parsed, dict):
        raise ValueError(
            f"Target file '{target_path}' root must be a JSON object, got {type(parsed).__name__}."
        )

    servers = parsed.get("mcpServers")
    if servers is None:
        parsed["mcpServers"] = {}
    elif not isinstance(servers, dict):
        raise ValueError(
            f"Target file '{target_path}' has non-object 'mcpServers' field."
        )

    return parsed, True


def check_node_runtime() -> list[str]:
    """Return missing runtime executables needed by `chrome-devtools-mcp`."""
    missing = []
    for exe in ("node", "npx"):
        if shutil.which(exe) is None:
            missing.append(exe)
    return missing


def append_unique_args(base_args: list[str], extra_args: list[str]) -> list[str]:
    """Append extra CLI flags without duplicating already-present arguments."""
    result = list(base_args)
    for arg in extra_args:
        if arg not in result:
            result.append(arg)
    return result


def backup_file(target_path: Path) -> Path:
    """Create a timestamped backup alongside `target_path`."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = target_path.with_name(f"{target_path.name}.bak.{timestamp}")
    shutil.copy2(target_path, backup_path)
    return backup_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync desktop-local chrome-devtools MCP config into Antigravity."
    )
    parser.add_argument(
        "--os",
        choices=("auto", "windows", "macos"),
        default="auto",
        help="Override OS template selection (default: auto-detect).",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=DEFAULT_TARGET,
        help=f"Target mcp_config.json path (default: {DEFAULT_TARGET}).",
    )
    parser.add_argument(
        "--extra-args",
        action="append",
        default=[],
        metavar="FLAG",
        help="Extra flag to pass to chrome-devtools-mcp (repeatable, e.g. --extra-args=--isolated).",
    )
    parser.add_argument(
        "--isolated",
        action="store_true",
        help="Convenience flag: append --isolated to chrome-devtools-mcp args.",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Convenience flag: append --headless to chrome-devtools-mcp args.",
    )
    parser.add_argument(
        "--category-extensions",
        action="store_true",
        help="Convenience flag: append --categoryExtensions to chrome-devtools-mcp args.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the resulting JSON without writing to disk.",
    )
    parser.add_argument(
        "--remove",
        action="store_true",
        help=f"Remove '{MANAGED_SERVER_KEY}' from target mcpServers while keeping other servers.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Write config even if node/npx are not currently found on PATH.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    target_path = args.target.expanduser()

    try:
        current_config, had_nonempty_file = load_existing_config(target_path)
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    updated_config = copy.deepcopy(current_config)
    servers: dict[str, Any] = updated_config["mcpServers"]

    if args.remove:
        existed = MANAGED_SERVER_KEY in servers
        if existed:
            del servers[MANAGED_SERVER_KEY]
        action_desc = (
            f"Removed '{MANAGED_SERVER_KEY}'" if existed else f"'{MANAGED_SERVER_KEY}' was not present"
        )
        if args.dry_run:
            print(f"[DRY-RUN] {action_desc} (target: {target_path})")
            print(json.dumps(updated_config, indent=2, ensure_ascii=False))
            return 0
        if not existed:
            print(f"[INFO] {action_desc} in {target_path}; no changes written.")
            return 0
        if had_nonempty_file:
            backup_path = backup_file(target_path)
            print(f"[BACKUP] Saved previous config to: {backup_path}")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(
            json.dumps(updated_config, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] {action_desc} from {target_path}")
        print("[NEXT] Restart Antigravity or reload MCP Servers in UI for changes to take effect.")
        return 0

    # Sync / upsert mode
    os_profile = detect_os_profile(args.os)
    try:
        template = load_template(os_profile)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    missing_tools = check_node_runtime()
    if missing_tools and not args.dry_run and not args.force:
        print(
            f"[ERROR] Missing required runtime(s) on PATH: {', '.join(missing_tools)}.\n"
            "Install Node.js (which provides node and npx) so chrome-devtools-mcp can launch, "
            "or re-run with --force to write the configuration anyway.",
            file=sys.stderr,
        )
        return 1
    if missing_tools:
        print(
            f"[WARN] Missing runtime(s) on PATH: {', '.join(missing_tools)}. "
            "Proceeding because --dry-run or --force was specified.",
            file=sys.stderr,
        )

    extra_flags = list(args.extra_args)
    if args.isolated:
        extra_flags.append("--isolated")
    if args.headless:
        extra_flags.append("--headless")
    if args.category_extensions:
        extra_flags.append("--categoryExtensions")

    for server_name, server_def in template["mcpServers"].items():
        merged_def = copy.deepcopy(server_def)
        if extra_flags and isinstance(merged_def.get("args"), list):
            merged_def["args"] = append_unique_args(merged_def["args"], extra_flags)
        servers[server_name] = merged_def

    rendered_json = json.dumps(updated_config, indent=2, ensure_ascii=False) + "\n"

    if args.dry_run:
        print(f"[DRY-RUN] OS profile: {os_profile} | Target: {target_path}")
        print(rendered_json, end="")
        return 0

    if had_nonempty_file:
        backup_path = backup_file(target_path)
        print(f"[BACKUP] Saved previous config to: {backup_path}")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(rendered_json, encoding="utf-8")

    preserved = [k for k in servers.keys() if k not in template["mcpServers"]]
    print(f"[OK] Synced desktop MCP ({os_profile}) into: {target_path}")
    print(f"     Updated server(s): {', '.join(template['mcpServers'].keys())}")
    if preserved:
        print(f"     Preserved existing server(s): {', '.join(preserved)}")
    print("[NEXT] Restart Antigravity or reload MCP Servers (Additional Options (...) > MCP Servers).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
