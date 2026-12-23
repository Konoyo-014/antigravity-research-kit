#!/usr/bin/env python3
"""PreToolUse hook validating schedule tool parameters and standard 5-field cron expressions."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

CRON_FIELD_LIMITS = (
    ("minute", "分钟", 0, 59, {}),
    ("hour", "小时", 0, 23, {}),
    ("day-of-month", "日期", 1, 31, {}),
    (
        "month",
        "月份",
        1,
        12,
        {
            "JAN": 1,
            "FEB": 2,
            "MAR": 3,
            "APR": 4,
            "MAY": 5,
            "JUN": 6,
            "JUL": 7,
            "AUG": 8,
            "SEP": 9,
            "OCT": 10,
            "NOV": 11,
            "DEC": 12,
        },
    ),
    (
        "day-of-week",
        "星期",
        0,
        7,
        {
            "SUN": 0,
            "MON": 1,
            "TUE": 2,
            "WED": 3,
            "THU": 4,
            "FRI": 5,
            "SAT": 6,
        },
    ),
)

SENDER_ID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?:/task-\d+)?$"
)
BARE_TASK_RE = re.compile(r"^task-\d+$")

HINT = {
    "zh": (
        '标准格式：多轮持续巡检使用 schedule(CronExpression="*/15 * * * *", MaxIterations=24, Prompt="...")；'
        '单次短等待使用 schedule(DurationSeconds=600, TimerCondition="never", Prompt="...")。'
    ),
    "en": (
        'Standard usage: recurring check schedule(CronExpression="*/15 * * * *", MaxIterations=24, Prompt="..."); '
        'one-shot timer schedule(DurationSeconds=600, TimerCondition="never", Prompt="...").'
    ),
}


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def parse_positive_int(val: object) -> int | None:
    if isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val if val >= 1 else None
    if isinstance(val, str) and val.strip().isdigit():
        num = int(val.strip())
        return num if num >= 1 else None
    return None


def parse_cron_atom(token: str, lo: int, hi: int, names: dict[str, int]) -> int | None:
    up = token.upper()
    if up in names:
        return names[up]
    if not token.isdigit():
        return None
    num = int(token)
    if lo <= num <= hi:
        return num
    return None


def validate_cron_field(field: str, lo: int, hi: int, names: dict[str, int]) -> bool:
    if not field:
        return False
    for part in field.split(","):
        if not part:
            return False
        if "/" in part:
            pieces = part.split("/")
            if len(pieces) != 2:
                return False
            base, step_str = pieces
            if not step_str.isdigit() or int(step_str) < 1:
                return False
        else:
            base = part
        if base == "*":
            continue
        if "-" in base:
            bounds = base.split("-")
            if len(bounds) != 2:
                return False
            start = parse_cron_atom(bounds[0], lo, hi, names)
            end = parse_cron_atom(bounds[1], lo, hi, names)
            if start is None or end is None or start > end:
                return False
        else:
            if parse_cron_atom(base, lo, hi, names) is None:
                return False
    return True


def validate_cron_expression(expr: str, lang: str) -> str | None:
    text = expr.strip()
    hint = HINT[lang]
    if not text:
        return f"CronExpression 不可为空。{hint}" if lang == "zh" else f"CronExpression cannot be empty. {hint}"
    if re.search(r"(?:^|\s)(?:CRON_TZ|TZ)=", text):
        if lang == "zh":
            return f"schedule 工具的 CronExpression 禁止包含 CRON_TZ= 或 TZ= 前缀，请直接填写标准 5 字段表达式。{hint}"
        return f"CronExpression must not include CRON_TZ= or TZ= prefixes. Provide a standard 5-field expression. {hint}"
    fields = text.split()
    if len(fields) != 5:
        if lang == "zh":
            return f"CronExpression 必须为标准 5 字段表达式（当前为 {len(fields)} 个字段）。{hint}"
        return f"CronExpression must have exactly 5 fields (got {len(fields)}). {hint}"
    for raw_field, (en_label, zh_label, lo, hi, names) in zip(fields, CRON_FIELD_LIMITS):
        if not validate_cron_field(raw_field, lo, hi, names):
            if lang == "zh":
                return f"CronExpression 的{zh_label}字段格式无效：{raw_field}（允许范围 {lo}-{hi}）。{hint}"
            return f"Invalid {en_label} field in CronExpression: {raw_field} (expected {lo}-{hi}). {hint}"
    return None


def check_schedule_args(args: dict, lang: str) -> str | None:
    hint = HINT[lang]
    prompt = str(args.get("Prompt") or "").strip()
    if not prompt:
        return f"schedule 调用缺少非空 Prompt 参数。{hint}" if lang == "zh" else f"schedule requires a non-empty Prompt. {hint}"

    has_duration = args.get("DurationSeconds") is not None and str(args.get("DurationSeconds")).strip() != ""
    has_cron = args.get("CronExpression") is not None and str(args.get("CronExpression")).strip() != ""

    if has_duration and has_cron:
        if lang == "zh":
            return f"DurationSeconds 与 CronExpression 互斥，禁止同时传入。{hint}"
        return f"DurationSeconds and CronExpression are mutually exclusive. {hint}"
    if not has_duration and not has_cron:
        if lang == "zh":
            return f"必须传入 DurationSeconds 或 CronExpression 二者之一。{hint}"
        return f"Provide exactly one of DurationSeconds or CronExpression. {hint}"

    if has_duration:
        dur = parse_positive_int(args.get("DurationSeconds"))
        if dur is None or dur > 86400:
            if lang == "zh":
                return f"DurationSeconds 必须为 1 至 86400 之间的正整数（当前值：{args.get('DurationSeconds')!r}）。{hint}"
            return f"DurationSeconds must be an integer between 1 and 86400 (got {args.get('DurationSeconds')!r}). {hint}"
        cron_only = [k for k in ("IsDaemon", "ExactTiming", "MaxIterations") if args.get(k) is not None]
        if cron_only:
            joined = ", ".join(cron_only)
            if lang == "zh":
                return f"单次定时器 DurationSeconds 不可附带仅限 cron 的参数：{joined}。{hint}"
            return f"One-shot DurationSeconds cannot include cron-only arguments: {joined}. {hint}"
        cond_raw = args.get("TimerCondition")
        if cond_raw is not None:
            cond = str(cond_raw).strip()
            if cond and cond not in ("never", "any"):
                if BARE_TASK_RE.match(cond):
                    if lang == "zh":
                        return (
                            f"TimerCondition 不可只写 {cond}，请填写完整 <conversationId>/{cond}，"
                            f'或者改用 TimerCondition="never"。{hint}'
                        )
                    return (
                        f"TimerCondition cannot be bare {cond}; use <conversationId>/{cond} "
                        f'or TimerCondition="never". {hint}'
                    )
                if not SENDER_ID_RE.match(cond):
                    if lang == "zh":
                        return f'TimerCondition 取值无效：{cond!r}（仅允许 "never"、"any" 或 <uuid> / <uuid>/task-<n>）。{hint}'
                    return f'Invalid TimerCondition {cond!r} (expected "never", "any", <uuid>, or <uuid>/task-<n>). {hint}'
        return None

    cron_err = validate_cron_expression(str(args.get("CronExpression") or ""), lang)
    if cron_err is not None:
        return cron_err
    if args.get("TimerCondition") is not None and str(args.get("TimerCondition")).strip() != "":
        if lang == "zh":
            return f"CronExpression 模式禁止传入 TimerCondition。{hint}"
        return f"CronExpression mode must not include TimerCondition. {hint}"
    if args.get("MaxIterations") is not None and parse_positive_int(args.get("MaxIterations")) is None:
        if lang == "zh":
            return f"MaxIterations 必须为正整数（当前值：{args.get('MaxIterations')!r}）。{hint}"
        return f"MaxIterations must be a positive integer (got {args.get('MaxIterations')!r}). {hint}"
    for bkey in ("IsDaemon", "ExactTiming"):
        bval = args.get(bkey)
        if bval is not None and not isinstance(bval, bool):
            if str(bval).strip().lower() not in ("true", "false"):
                if lang == "zh":
                    return f"{bkey} 必须为布尔值（当前值：{bval!r}）。{hint}"
                return f"{bkey} must be a boolean (got {bval!r}). {hint}"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="PreToolUse validator for the schedule tool.")
    parser.add_argument("--lang", choices=("zh", "en"), default=None)
    args = parser.parse_args()
    lang = resolve_lang(args.lang)

    raw_in = sys.stdin.read()
    if not raw_in.strip():
        print(json.dumps({"decision": "allow"}))
        return
    try:
        payload = json.loads(raw_in)
    except ValueError:
        print(json.dumps({"decision": "allow"}))
        return

    tool_call = payload.get("toolCall") or payload.get("tool_call") or {}
    if str(tool_call.get("name") or "") != "schedule":
        print(json.dumps({"decision": "allow"}))
        return

    tool_args = tool_call.get("args")
    if not isinstance(tool_args, dict):
        msg = (
            f"schedule 参数必须为对象。{HINT['zh']}"
            if lang == "zh"
            else f"schedule arguments must be an object. {HINT['en']}"
        )
        print(json.dumps({"decision": "deny", "reason": msg}, ensure_ascii=False))
        return

    reason = check_schedule_args(tool_args, lang)
    if reason is not None:
        print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
        return
    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
