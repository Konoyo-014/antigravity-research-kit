#!/usr/bin/env python3
"""SessionStart hook guiding empty or home-directory sessions toward the target project workspace."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def main() -> None:
    parser = argparse.ArgumentParser(description="SessionStart workspace routing hint hook.")
    parser.add_argument("--lang", choices=("zh", "en"), default=None)
    args = parser.parse_args()
    lang = resolve_lang(args.lang)

    raw = sys.stdin.read()
    if not raw.strip():
        print("{}")
        return
    try:
        payload = json.loads(raw)
    except ValueError:
        print("{}")
        return

    home_dir = str(Path.home()).rstrip("/")
    root_dirs = {"", "/", home_dir}

    ws_paths = payload.get("workspacePaths") or []
    cwd_raw = str(payload.get("cwd") or "").strip().rstrip("/")
    primary = str(ws_paths[0]).strip().rstrip("/") if ws_paths else cwd_raw

    if primary in root_dirs:
        if lang == "zh":
            msg = (
                "当前会话启动在根目录或空工作区。改动具体项目前先定位到目标项目目录，"
                "优先读取该项目的 AGENTS.md、work/SPEC.md 与 work/HANDOFF.md；"
                "多步任务开工前先在 work/ 下建立规范与交接记录。"
            )
        else:
            msg = (
                "This session started in a home directory or empty workspace. "
                "Before modifying files, locate the target project directory and read its "
                "AGENTS.md, work/SPEC.md, and work/HANDOFF.md if present. "
                "For multi-step tasks, initialize work/SPEC.md and work/HANDOFF.md first."
            )
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}, ensure_ascii=False))
        return

    print("{}")


if __name__ == "__main__":
    main()
