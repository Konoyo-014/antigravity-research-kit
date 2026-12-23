#!/usr/bin/env python3
"""PreToolUse hook enforcing strict isolation for blind peer-review calls."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

LEAKY_CONTEXT_RE = re.compile(
    r"(?:work/(?:SPEC|HANDOFF|review)|CHANGELOG|draft_notes|previous_version|previous\s+draft|v\d+_|iter_\d+|阶段总结|我们上一版|we\s+fixed)",
    re.IGNORECASE,
)

BLIND_MARKERS = ("盲审", "blind-review", "blind review", "模拟审稿", "peer review")

MESSAGES = {
    "zh": {
        "missing_pdf": (
            "隔离盲审（--mode blind-review）必须通过 --pdf 传入剥离注释的纯净 PDF，"
            "禁止只传入草稿文本片段。请先编译纯净 PDF 再启动盲审。"
        ),
        "leaky_cmd": (
            "检测到盲审命令附带了内部上下文（--context / SPEC / HANDOFF / 历史版本说明）。"
            "盲审必须隔离作者思路与旧版本，只保留纯净 PDF 与客观审稿提示词。"
        ),
        "leaky_subagent": (
            "向盲审子代理派发任务时禁止在 Prompt 里透露作者思路、旧版版本号（v2/iter_）、"
            "previous draft、we fixed 或 HANDOFF/SPEC 背景。请只传纯净 PDF 路径并要求使用 search_web 核查同期工作。"
        ),
    },
    "en": {
        "missing_pdf": (
            "Isolated blind review (--mode blind-review) requires --pdf pointing to a clean compiled PDF. "
            "Do not pass raw draft fragments alone."
        ),
        "leaky_cmd": (
            "Detected internal context in a blind-review command (--context, SPEC, HANDOFF, or revision history). "
            "Pass only the clean PDF and an objective reviewer prompt."
        ),
        "leaky_subagent": (
            "Do not leak author notes, revision labels (v2/iter_), previous drafts, 'we fixed', or SPEC/HANDOFF paths "
            "into a blind-review subagent prompt. Pass only the clean PDF path and instruct the reviewer to verify related work with search_web."
        ),
    },
}


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def deny(reason: str) -> None:
    print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
    sys.exit(0)


def main() -> None:
    parser = argparse.ArgumentParser(description="PreToolUse guard for blind-review isolation.")
    parser.add_argument("--lang", choices=("zh", "en"), default=None)
    args = parser.parse_args()
    msgs = MESSAGES[resolve_lang(args.lang)]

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
    tool_name = str(tool_call.get("name") or "")
    tool_args = tool_call.get("args") or {}

    if tool_name == "run_command":
        cmd = str(tool_args.get("CommandLine") or tool_args.get("command") or "")
        if "panel_review.py" in cmd and "--mode" in cmd and "blind-review" in cmd:
            if "--pdf" not in cmd:
                deny(msgs["missing_pdf"])
            if "--context" in cmd or LEAKY_CONTEXT_RE.search(cmd):
                deny(msgs["leaky_cmd"])

    elif tool_name == "invoke_subagent":
        role = str(tool_args.get("Role") or "")
        prompt = str(tool_args.get("Prompt") or "")
        combined = f"{role}\n{prompt}".lower()
        if any(marker in combined for marker in BLIND_MARKERS):
            if LEAKY_CONTEXT_RE.search(f"{role}\n{prompt}"):
                deny(msgs["leaky_subagent"])

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
