#!/usr/bin/env python3
"""Cross-platform uninstaller for antigravity-research-kit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil

PLUGIN_NAME = "antigravity-research-kit"
HOOKS_DIR_NAME = f"{PLUGIN_NAME}-hooks"
MANIFEST_NAME = ".ark_manifest.json"
RULE_START = "<!-- antigravity-research-kit:start -->"
RULE_END = "<!-- antigravity-research-kit:end -->"


def strip_managed_rule_block(content: str) -> str:
    if RULE_START not in content or RULE_END not in content:
        return content
    start_idx = content.index(RULE_START)
    end_idx = content.index(RULE_END) + len(RULE_END)
    if end_idx < len(content) and content[end_idx : end_idx + 1] == "\n":
        end_idx += 1
    before = content[:start_idx].rstrip("\n")
    after = content[end_idx:].lstrip("\n")
    if before and after:
        return before + "\n\n" + after
    if before:
        return before + "\n"
    return after


def remove_dir_if_exists(path: Path, dry_run: bool) -> None:
    if not path.exists():
        print(f"[uninstall] absent: {path}")
        return
    if not dry_run:
        shutil.rmtree(path)
    print(f"[uninstall] removed: {path}")


def uninstall_global(config_dir: Path, dry_run: bool) -> None:
    cfg = config_dir / "config"
    manifest_path = cfg / MANIFEST_NAME
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for skill_name in manifest.get("skills") or []:
            remove_dir_if_exists(cfg / "skills" / skill_name, dry_run)
        for rule_name in manifest.get("rules") or []:
            rule_path = cfg / "rules" / rule_name
            if rule_path.exists():
                if not dry_run:
                    rule_path.unlink()
                print(f"[uninstall] removed: {rule_path}")
        if not dry_run:
            manifest_path.unlink()
        print(f"[uninstall] removed: {manifest_path}")
    else:
        print(f"[uninstall] no manifest found at {manifest_path}; skipping skill removal")

    remove_dir_if_exists(cfg / HOOKS_DIR_NAME, dry_run)

    hooks_json_path = cfg / "hooks.json"
    if hooks_json_path.is_file():
        data = json.loads(hooks_json_path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            kept = {k: v for k, v in data.items() if not k.startswith("ark-")}
            removed_count = len(data) - len(kept)
            if removed_count:
                if not dry_run:
                    hooks_json_path.write_text(
                        json.dumps(kept, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8",
                    )
                print(f"[uninstall] removed {removed_count} ark-* entries from {hooks_json_path}")

    gemini_md = config_dir / "GEMINI.md"
    if gemini_md.is_file():
        original = gemini_md.read_text(encoding="utf-8")
        cleaned = strip_managed_rule_block(original)
        if cleaned != original:
            if not dry_run:
                gemini_md.write_text(cleaned, encoding="utf-8")
            print(f"[uninstall] removed managed rule block from {gemini_md}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Uninstall antigravity-research-kit.")
    parser.add_argument(
        "--mode",
        choices=("plugin", "global", "workspace"),
        default="plugin",
        help="Installation mode to remove.",
    )
    parser.add_argument("--target", default=None, help="Workspace directory (required for --mode workspace).")
    parser.add_argument(
        "--config-dir",
        default=str(Path.home() / ".gemini"),
        help="Antigravity config root directory (default: ~/.gemini).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print actions without modifying disk.")
    args = parser.parse_args()

    config_dir = Path(args.config_dir).expanduser().resolve()
    if args.mode == "plugin":
        remove_dir_if_exists(config_dir / "config" / "plugins" / PLUGIN_NAME, args.dry_run)
    elif args.mode == "workspace":
        if not args.target:
            raise SystemExit("--mode workspace requires --target <workspace_dir>.")
        remove_dir_if_exists(
            Path(args.target).expanduser().resolve() / ".agents" / "plugins" / PLUGIN_NAME,
            args.dry_run,
        )
    else:
        uninstall_global(config_dir, args.dry_run)

    print("[uninstall] done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
