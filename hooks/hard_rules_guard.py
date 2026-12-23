#!/usr/bin/env python3
"""PreToolUse hook blocking destructive Git rollbacks and /tmp directory access."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

SEGMENT_SPLIT_RE = re.compile(r"(?:&&|\|\||;|\||\n)")
ENV_PREFIX_RE = re.compile(
    r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+|env\s+|sudo\s+|timeout\s+\S+\s+|nohup\s+)+"
)

# 仅拦截破坏工作区历史或未提交改动的 Git 命令；git stash/branch/diff/log/checkout -b/reset --soft 正常放行
DESTRUCTIVE_GIT_RE = re.compile(
    r"^git(?:\s+(?:-[A-Za-z](?:\s+\S+)?|--[a-z-]+(?:=\S+)?))*\s+"
    r"(?:reset\s+--hard\b|restore\b|clean\s+-[A-Za-z]*f|clean\s+--force\b"
    r"|checkout\s+(?:--\s|HEAD\b|\.(?:\s|$)|-f\b|--force\b|--ours\b|--theirs\b))"
)

TMP_PATH_RE = re.compile(r"(?<![A-Za-z0-9_.-])/tmp(?:/|(?=[\s\"'`;|&<>)\n]|$))")

MESSAGES = {
    "zh": {
        "tmp": (
            "已拦截涉及 /tmp 目录的命令（规则禁止读写 /tmp）。"
            "请把中间产物放到当前工作区被 .gitignore 忽略的 work/、scratch/，"
            "或者 ~/.gemini/cache/。"
        ),
        "git": (
            "已拦截破坏性 Git 回滚或清理命令（git reset --hard / checkout -- / restore / clean -f）。"
            "恢复代码请使用文件编辑工具手动改回；git stash / branch / diff / log / "
            "checkout -b / reset --soft 正常放行。"
        ),
    },
    "en": {
        "tmp": (
            "Blocked a command touching /tmp (forbidden by workspace rules). "
            "Store intermediate files inside a gitignored work/ or scratch/ directory, "
            "or under ~/.gemini/cache/."
        ),
        "git": (
            "Blocked a destructive Git rollback or cleanup command "
            "(git reset --hard / checkout -- / restore / clean -f). "
            "Restore files manually with edit tools; git stash, branch, diff, log, "
            "checkout -b, and reset --soft are allowed."
        ),
    },
}


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def strip_env_prefixes(segment: str) -> str:
    cur = segment.strip()
    while cur:
        match = ENV_PREFIX_RE.match(cur)
        if not match:
            break
        cur = cur[match.end() :].lstrip()
    return cur


def inspect_command(cmd: str, lang: str) -> str | None:
    msgs = MESSAGES[lang]
    if os.environ.get("AGY_ALLOW_TMP") != "1" and TMP_PATH_RE.search(cmd):
        return msgs["tmp"]
    for raw_seg in SEGMENT_SPLIT_RE.split(cmd):
        seg = strip_env_prefixes(raw_seg)
        if not seg:
            continue
        if DESTRUCTIVE_GIT_RE.match(seg):
            return msgs["git"]
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="PreToolUse guard for hard engineering rules.")
    parser.add_argument("--lang", choices=("zh", "en"), default=None)
    args = parser.parse_args()
    lang = resolve_lang(args.lang)

    raw = sys.stdin.read()
    if not raw.strip():
        print(json.dumps({"decision": "allow"}))
        return
    try:
        payload = json.loads(raw)
    except ValueError:
        print(json.dumps({"decision": "allow"}))
        return

    tool_call = payload.get("toolCall") or payload.get("tool_call") or {}
    if str(tool_call.get("name") or "") != "run_command":
        print(json.dumps({"decision": "allow"}))
        return
    tool_args = tool_call.get("args") or {}
    cmd = str(tool_args.get("CommandLine") or tool_args.get("command") or "")
    reason = inspect_command(cmd, lang)
    if reason:
        print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
        return
    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
