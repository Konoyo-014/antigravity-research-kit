#!/usr/bin/env python3
"""Cross-platform installer for antigravity-research-kit (plugin, global, or workspace mode)."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_NAME = "antigravity-research-kit"
HOOKS_DIR_NAME = f"{PLUGIN_NAME}-hooks"
MANIFEST_NAME = ".ark_manifest.json"
RULE_START = "<!-- antigravity-research-kit:start -->"
RULE_END = "<!-- antigravity-research-kit:end -->"

TOOL_SKILL_MAP: dict[str, list[str]] = {
    "paper-figure-studio": ["figcheck.py", "sheet.py"],
    "paper-deep-check": ["fetch_rating_benchmarks.py"],
    "independent-review-panel": ["panel_review.py"],
}

HOOK_FILES = (
    "hard_rules_guard.py",
    "schedule_guard.py",
    "blind_review_guard.py",
    "compact_recover.py",
    "session_route_hint.py",
    "quality_gate.py",
)


def default_python_cmd() -> str:
    return "python" if os.name == "nt" else "python3"


def quote_if_needed(path_str: str) -> str:
    if any(ch in path_str for ch in (" ", "\t", "(", ")")):
        return f'"{path_str}"'
    return path_str


def build_hooks_json(python_cmd: str, lang: str, hooks_prefix: str | None) -> dict:
    def cmd_for(script: str) -> str:
        rel = f"hooks/{script}" if hooks_prefix is None else quote_if_needed(f"{hooks_prefix}/{script}")
        return f"{python_cmd} {rel} --lang {lang}"

    return {
        "ark-hard-rules-guard": {
            "PreToolUse": [
                {
                    "matcher": "run_command",
                    "hooks": [{"type": "command", "command": cmd_for("hard_rules_guard.py"), "timeout": 5}],
                }
            ]
        },
        "ark-schedule-guard": {
            "PreToolUse": [
                {
                    "matcher": "schedule",
                    "hooks": [{"type": "command", "command": cmd_for("schedule_guard.py"), "timeout": 5}],
                }
            ]
        },
        "ark-blind-review-guard": {
            "PreToolUse": [
                {
                    "matcher": "invoke_subagent|run_command",
                    "hooks": [{"type": "command", "command": cmd_for("blind_review_guard.py"), "timeout": 5}],
                }
            ]
        },
        "ark-compact-recover": {
            "PreInvocation": [
                {"type": "command", "command": cmd_for("compact_recover.py"), "timeout": 5}
            ]
        },
        "ark-session-route-hint": {
            "SessionStart": [
                {"type": "command", "command": cmd_for("session_route_hint.py"), "timeout": 5}
            ]
        },
        "ark-quality-gate": {
            "Stop": [
                {"type": "command", "command": cmd_for("quality_gate.py"), "timeout": 75}
            ]
        },
    }


def copy_skills_with_tools(preset_dir: Path, dest_skills_dir: Path, dry_run: bool) -> list[str]:
    src_skills = preset_dir / "skills"
    installed: list[str] = []
    for skill_dir in sorted(p for p in src_skills.iterdir() if p.is_dir()):
        dst = dest_skills_dir / skill_dir.name
        installed.append(skill_dir.name)
        if dry_run:
            continue
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(skill_dir, dst)
        tools = TOOL_SKILL_MAP.get(skill_dir.name, [])
        if tools:
            scripts_dst = dst / "scripts"
            scripts_dst.mkdir(parents=True, exist_ok=True)
            for tool_name in tools:
                shutil.copy2(REPO_ROOT / "tools" / tool_name, scripts_dst / tool_name)
    return installed


def install_plugin_bundle(
    *,
    lang: str,
    dest_dir: Path,
    python_cmd: str,
    no_hooks: bool,
    dry_run: bool,
) -> None:
    preset_dir = REPO_ROOT / "presets" / lang
    if not preset_dir.is_dir():
        raise SystemExit(f"Preset directory not found: {preset_dir}")

    print(f"[install] mode=plugin lang={lang} dest={dest_dir}")
    if not dry_run:
        if dest_dir.exists():
            shutil.rmtree(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(preset_dir / "plugin.json", dest_dir / "plugin.json")
        (dest_dir / "assets").mkdir(parents=True, exist_ok=True)
        shutil.copy2(preset_dir / "assets" / "logo.svg", dest_dir / "assets" / "logo.svg")
        (dest_dir / "rules").mkdir(parents=True, exist_ok=True)
        shutil.copy2(preset_dir / "rules" / "AGENTS.md", dest_dir / "rules" / "AGENTS.md")

    skills = copy_skills_with_tools(preset_dir, dest_dir / "skills", dry_run)
    print(f"[install] skills ({len(skills)}): {', '.join(skills)}")

    if not no_hooks:
        hooks_dst = dest_dir / "hooks"
        if not dry_run:
            hooks_dst.mkdir(parents=True, exist_ok=True)
            for fname in HOOK_FILES:
                shutil.copy2(REPO_ROOT / "hooks" / fname, hooks_dst / fname)
            hooks_cfg = build_hooks_json(python_cmd, lang, hooks_prefix=None)
            (dest_dir / "hooks.json").write_text(
                json.dumps(hooks_cfg, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        print(f"[install] hooks ({len(HOOK_FILES)}): written to {dest_dir / 'hooks.json'}")
    else:
        print("[install] hooks skipped (--no-hooks)")


def merge_managed_rule_block(existing: str, rule_body: str) -> str:
    block = f"{RULE_START}\n{rule_body.rstrip()}\n{RULE_END}\n"
    if RULE_START in existing and RULE_END in existing:
        start_idx = existing.index(RULE_START)
        end_idx = existing.index(RULE_END) + len(RULE_END)
        if end_idx < len(existing) and existing[end_idx : end_idx + 1] == "\n":
            end_idx += 1
        return existing[:start_idx] + block + existing[end_idx:]
    if not existing.strip():
        return block
    sep = "\n\n" if not existing.endswith("\n") else "\n"
    return existing + sep + block


def install_global(
    *,
    lang: str,
    config_dir: Path,
    python_cmd: str,
    no_hooks: bool,
    dry_run: bool,
) -> None:
    preset_dir = REPO_ROOT / "presets" / lang
    skills_dir = config_dir / "config" / "skills"
    hooks_dir = config_dir / "config" / HOOKS_DIR_NAME
    hooks_json_path = config_dir / "config" / "hooks.json"
    gemini_md = config_dir / "GEMINI.md"

    print(f"[install] mode=global lang={lang} config_dir={config_dir}")
    if not dry_run:
        skills_dir.mkdir(parents=True, exist_ok=True)
    skills = copy_skills_with_tools(preset_dir, skills_dir, dry_run)
    if not dry_run:
        manifest = {"lang": lang, "skills": skills, "hooks_installed": not no_hooks}
        (config_dir / "config" / MANIFEST_NAME).write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(f"[install] skills ({len(skills)}): {', '.join(skills)}")

    # 写入或更新受标记包裹的 GEMINI.md 规则块，并保留用户已有规则
    rule_body = (preset_dir / "rules" / "AGENTS.md").read_text(encoding="utf-8")
    if gemini_md.is_file():
        existing = gemini_md.read_text(encoding="utf-8")
        if RULE_START not in existing and not dry_run:
            backup = gemini_md.with_suffix(".md.ark-backup")
            if not backup.exists():
                shutil.copy2(gemini_md, backup)
        merged = merge_managed_rule_block(existing, rule_body)
    else:
        merged = merge_managed_rule_block("", rule_body)
    if not dry_run:
        gemini_md.parent.mkdir(parents=True, exist_ok=True)
        gemini_md.write_text(merged, encoding="utf-8")
    print(f"[install] rules merged into {gemini_md}")

    if not no_hooks:
        if not dry_run:
            if hooks_dir.exists():
                shutil.rmtree(hooks_dir)
            hooks_dir.mkdir(parents=True, exist_ok=True)
            for fname in HOOK_FILES:
                shutil.copy2(REPO_ROOT / "hooks" / fname, hooks_dir / fname)
            existing_hooks: dict = {}
            if hooks_json_path.is_file():
                existing_hooks = json.loads(hooks_json_path.read_text(encoding="utf-8"))
                if not isinstance(existing_hooks, dict):
                    raise ValueError(f"Expected JSON object in {hooks_json_path}")
            # 仅替换 ark-* 命名空间下的键，保留用户已有 hooks
            existing_hooks = {k: v for k, v in existing_hooks.items() if not k.startswith("ark-")}
            new_hooks = build_hooks_json(python_cmd, lang, hooks_prefix=hooks_dir.as_posix())
            existing_hooks.update(new_hooks)
            hooks_json_path.write_text(
                json.dumps(existing_hooks, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        print(f"[install] hooks merged into {hooks_json_path}")
    else:
        print("[install] hooks skipped (--no-hooks)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install antigravity-research-kit.")
    parser.add_argument("--lang", choices=("zh", "en"), default="en", help="Rule and skill language preset.")
    parser.add_argument(
        "--mode",
        choices=("plugin", "global", "workspace"),
        default="plugin",
        help="Install as global plugin, loose global config, or workspace plugin.",
    )
    parser.add_argument("--target", default=None, help="Workspace directory (required for --mode workspace).")
    parser.add_argument(
        "--config-dir",
        default=str(Path.home() / ".gemini"),
        help="Antigravity config root directory (default: ~/.gemini).",
    )
    parser.add_argument("--no-hooks", action="store_true", help="Install rules and skills without lifecycle hooks.")
    parser.add_argument("--python-cmd", default=None, help="Python executable name used inside hooks.json.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without modifying disk.")
    args = parser.parse_args()

    config_dir = Path(args.config_dir).expanduser().resolve()
    python_cmd = args.python_cmd or default_python_cmd()

    if args.mode == "plugin":
        dest = config_dir / "config" / "plugins" / PLUGIN_NAME
        install_plugin_bundle(
            lang=args.lang,
            dest_dir=dest,
            python_cmd=python_cmd,
            no_hooks=args.no_hooks,
            dry_run=args.dry_run,
        )
    elif args.mode == "workspace":
        if not args.target:
            raise SystemExit("--mode workspace requires --target <workspace_dir>.")
        dest = Path(args.target).expanduser().resolve() / ".agents" / "plugins" / PLUGIN_NAME
        install_plugin_bundle(
            lang=args.lang,
            dest_dir=dest,
            python_cmd=python_cmd,
            no_hooks=args.no_hooks,
            dry_run=args.dry_run,
        )
    else:
        install_global(
            lang=args.lang,
            config_dir=config_dir,
            python_cmd=python_cmd,
            no_hooks=args.no_hooks,
            dry_run=args.dry_run,
        )

    print("[install] done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
