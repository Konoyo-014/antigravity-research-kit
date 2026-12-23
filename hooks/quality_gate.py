#!/usr/bin/env python3
"""Stop hook with zero-API engineering checks and an optional OpenAI-compatible prose gate."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request

STATE_DIR = Path(
    os.environ.get("AGY_HOOK_STATE_DIR")
    or (Path.home() / ".gemini" / "cache" / "antigravity-research-kit")
)
STATE_FILE = STATE_DIR / "quality_gate_state.json"
ERROR_LOG = STATE_DIR / "quality_gate_errors.log"
TAIL_BYTES = 262144
HEAD_BYTES = 65536
MAX_BLOCKS_PER_USER_TURN = 2

UNFINISHED_SPEC_RE = re.compile(
    r"(?:^\s*-\s*\[\s\]"
    r"|状态[：:]\s*(?:计划中|进行中|待执行)"
    r"|\|\s*(?:计划中|进行中|待执行)\s*\|"
    r"|(?:\bStatus:\s*(?:Planned|In Progress|Pending|TODO)\b)"
    r"|\|\s*(?:Planned|In Progress|Pending|TODO)\s*\|)",
    re.MULTILINE | re.IGNORECASE,
)
GOAL_CMD_RE = re.compile(r"(?:^|\s)/goal(?:\s|$|[：:，,。.!?！？])", re.IGNORECASE)
SPEC_REF_RE = re.compile(r"\bwork/(SPEC[A-Za-z0-9._-]*\.md|spec[A-Za-z0-9._-]*\.md)\b")
EXECUTOR_PHASE_RE = re.compile(
    r"Plan mode is off:\s*this turn runs on the execution model", re.IGNORECASE
)
EXECUTOR_WORK_TOOLS = {
    "write_file",
    "edit_file",
    "run_command",
    "invoke_subagent",
    "run_workflow",
}

SKIP_DIR_EXACT = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "conda",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist",
    "target",
    ".cache",
    "cache",
    "logs",
    "checkpoints",
    "ckpt",
    "ckpts",
    "weights",
    "outputs",
    "tmp",
    "temp",
    "scratch",
    "runs",
    "artifacts",
}
SKIP_DIR_SUFFIXES = ("_env", "-env", "_venv", "-venv", "_cache", "_logs", "_artifacts", "_checkpoints")
PROSE_DIR_NAMES = {"paper", "docs", "drafts", "sections", "review"}
URL_RE = re.compile(r"https?://\S+")

FENCED_CODE_RE = re.compile(r"```[\s\S]*?```")
BLOCKQUOTE_LINE_RE = re.compile(r"^\s*>.*$", re.MULTILINE)
QUOTED_SPAN_RE = re.compile(r"“[^”\n]{0,240}”|「[^」\n]{0,240}」")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")

PHANTOM_TIMER_CLAIM_RE = re.compile(
    r"(?:(?:(?<!出)现已|已|已经|正在)(?:设|设定|设置|调度|安排|注册|启动|挂好|挂上)[^。！？\n]{0,35}(?:定时|timer|计时器|自动唤醒|定时唤醒|定时巡检|定时检查|定时回调|定时复查|cron|\d+\s*(?:秒|分钟|小时)后))"
    r"|(?:(?:让我先|先)(?:设|设定|设置|挂上)[^。！？\n]{0,20}(?:定时|timer|计时器|唤醒|巡检|提醒))"
    r"|(?:(?:继续由|继续等待(?:已设(?:置|定)的)?)[^。！？\n]{0,25}(?:定时|timer|cron|巡检|唤醒|task-\d+))"
    r"|(?:\bwaiting\s+(?:passively\s+)?on\s+(?:a|an|the)\s+[^.!?\n]{0,35}(?:timer|cron|wakeup))"
    r"|(?:\b(?:i(?:'ve|\s+have)?\s+)?(?:set|scheduled|armed)\s+(?:a|an)\s+[^.!?\n]{0,35}(?:timer|cron|wakeup))",
    re.IGNORECASE,
)
USER_PAUSE_RE = re.compile(
    r"(?:全部工作已暂停|已按要求停止|等待(?:你|您)的?(?:指示|指令|后续指令|确认|审阅|决定|通知)"
    r"|\bpaused\s+as\s+requested\b|\bwaiting\s+for\s+your\s+(?:input|decision|instruction)\b)",
    re.IGNORECASE,
)
USER_STOP_OR_PLAN_ONLY_RE = re.compile(
    r"(?:只给方案|先出方案|仅规划|先不改(?:代码|文件)?|先不要(?:改|执行|动手)|暂停|停下来|先到这里|只做分析|不要执行|别动手|只回答问题"
    r"|stop\s+here|plan\s+only|don'?t\s+edit|do\s+not\s+execute|just\s+answer)",
    re.IGNORECASE,
)
DECISION_CHOICE_RE = re.compile(
    r"(?:请(?:您)?(?:拍板|选择|决定|选定|告知选择)|请选择|请决定|是否(?:认可|接受|同意|改为|采用|需要)|更倾向于"
    r"|路线\s*[AB]\s*还是|方案\s*[12AB]\s*还是|\bwhich\s+(?:option|approach|route)\b|\bplease\s+(?:choose|decide|confirm\s+which)\b)",
    re.IGNORECASE,
)
PREMATURE_CONTINUE_PROMPT_RE = re.compile(
    r"(?:若确认(?:现在|立即|马上)?开始[，,]?我将(?:直接)?推进|确认后(?:我)?(?:将|即|再)(?:开始|推进|执行|进入)"
    r"|如需(?:我)?继续|是否(?:继续|立即开始|现在开始)|请确认是否(?:继续|开始)"
    r"|ready\s+(?:to\s+)?(?:proceed|continue|start)|confirm\s+to\s+(?:proceed|continue|start)|would\s+you\s+like\s+me\s+to\s+(?:proceed|continue))",
    re.IGNORECASE,
)
PARTIAL_COMPLETION_RE = re.compile(
    r"(?:整体(?:工程)?(?:完成度|进度)[^\n]{0,16}?\b([1-9]?\d)(?:\.\d+)?%"
    r"|已完成[^\n]{0,12}\b([1-9]?\d)(?:\.\d+)?%"
    r"|\boverall\s+(?:progress|completion)[^\n]{0,16}?\b([1-9]?\d)(?:\.\d+)?%)",
    re.IGNORECASE,
)
NEXT_STAGE_MARKER_RE = re.compile(
    r"(?:下一步(?:进入|推进|待执行|将)?|后续待推进|计划中|准备(?:开始|进入)[^\n]{0,20}(?:Stage|阶段|Milestone)"
    r"|\bnext\s+(?:step|stage|phase)\b|\bin\s+progress\b|\bplanned\b)",
    re.IGNORECASE,
)
META_PREFIX_RE = re.compile(
    r"(?:声称|宣称|假称|空口|禁止|严禁|不得|不要|不可|避免|防止|拦截|检测到|写出|出现|比如|例如|诸如|关于|或者|或|如|若|是否)\s*$"
    r"|(?:\b(?:not|never|avoid|without|claiming|claimed|claims|forbid|detect|example)\s+(?:to\s+have\s+)?$)",
    re.IGNORECASE,
)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

CHECK_PROMPTS = {
    "zh": (
        "你是一名严谨、讲道理的科研写作检查员。"
        "请对照以下 5 条逐条检查用户提供的文稿片段或回复正文；只在存在实质性违规时判定不通过，"
        "代码块、Markdown 链接路径和逐字引用绝不误判。\n"
        "1. 论文正文、图注或文档（不含状态汇报里的 file 链接）是否混入了内部版本号（如 v2、Stage-2b++、iter_xxxxxx）、本地脚本名或磁盘路径；\n"
        "2. 是否存在习惯性软话（may/might/could/potentially/arguably/it is worth noting）来掩盖缺乏证据的结论；\n"
        "3. 中文正文是否出现单字缩写（把崩溃/终止/判定/推断/抛出/挂起/卡死写成崩/死/判/推/抛/挂）、禁用公文词与空洞比喻（落地/钉死/对齐/技术栈/模型栈/顿悟/关口/锚点/支点/抓手/校准/仪器/归属/接收清单/审计/门禁/烘焙/神谕/漂移）、“不是……而是……”对比套话，或“四字口号 + 冒号”句头；\n"
        "4. 正文或汇报是否写了空洞的总起段/总结段（例如“综上所述”“一句话总结”），或者保留了修改流水账；\n"
        "5. 若属于超过 800 字的多步工程/实验进展汇报，是否给出了整体完成百分比估算、区分了“计划中/已执行/已验证”，并附可核对路径。\n"
        "请严格输出合法 JSON（不要 Markdown 代码围栏）：\n"
        '{"pass": true, "failures": []}\n或\n'
        '{"pass": false, "failures": [{"rule": "规则编号", "quote": "原文引用（40字内）", "fix": "一句改法"}]}'
    ),
    "en": (
        "You are a strict yet fair research-writing reviewer. Check the supplied draft excerpts or reply "
        "against these 5 rules. Ignore code blocks, file links, and verbatim quotes.\n"
        "1. Formal paper prose, captions, or docs must not leak internal dev tags (v2, Stage-2b++, iter_xxxxxx), local script names, or disk paths.\n"
        "2. Remove habitual hedging filler (may/might/could/potentially/arguably/it is worth noting) that blurs unsupported claims.\n"
        "3. Avoid inflated synonyms, decorative metaphors, empty signposting, and formulaic contrast phrasing.\n"
        "4. Remove summary/wrap-up fluff ('In summary', 'To summarize') and revision-history chatter ('changed from A to B').\n"
        "5. Only for multi-step engineering/experiment progress reports longer than 800 characters, require an overall completion estimate, status labels (Planned/Executed/Verified), and verifiable file paths.\n"
        "Output strict valid JSON only (no Markdown fences):\n"
        '{"pass": true, "failures": []}\nOR\n'
        '{"pass": false, "failures": [{"rule": "rule number", "quote": "verbatim quote (<=40 words)", "fix": "one-sentence fix"}]}'
    ),
}


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def log_error(message: str) -> None:
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with ERROR_LOG.open("a", encoding="utf-8") as fh:
            fh.write(f"[{ts}] {message}\n")
    except OSError:
        pass


def load_state() -> dict:
    if not STATE_FILE.is_file():
        return {}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(state: dict) -> None:
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        if len(state) > 300:
            keys = list(state.keys())[-200:]
            state = {k: state[k] for k in keys}
        tmp_path = STATE_DIR / "quality_gate_state.json.new"
        tmp_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp_path.replace(STATE_FILE)
    except OSError:
        pass


def strip_non_claim_spans(text: str) -> str:
    cleaned = FENCED_CODE_RE.sub(" ", text)
    cleaned = BLOCKQUOTE_LINE_RE.sub(" ", cleaned)
    cleaned = QUOTED_SPAN_RE.sub(" ", cleaned)
    cleaned = INLINE_CODE_RE.sub(lambda m: m.group(1) if len(m.group(1)) <= 24 else " ", cleaned)
    return cleaned


def read_recent_steps(transcript_path: Path) -> list[dict]:
    if not transcript_path.is_file():
        return []
    size = transcript_path.stat().st_size
    if size <= 0:
        return []
    with transcript_path.open("rb") as fh:
        if size > TAIL_BYTES:
            fh.seek(size - TAIL_BYTES)
            fh.readline()
        raw = fh.read().decode("utf-8", errors="replace")
    steps: list[dict] = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            steps.append(obj)
    return steps


def read_head_text(transcript_path: Path, max_bytes: int = HEAD_BYTES) -> str:
    if not transcript_path.is_file():
        return ""
    try:
        with transcript_path.open("rb") as fh:
            return fh.read(max_bytes).decode("utf-8", errors="replace")
    except OSError:
        return ""


def is_goal_conversation(payload: dict, last_user_text: str, transcript_raw: str) -> bool:
    current = (str(payload.get("lastUserInput") or "") + "\n" + last_user_text).strip()
    if GOAL_CMD_RE.search(current):
        return True
    if not transcript_raw:
        return False
    head = read_head_text(Path(transcript_raw))
    for line in head.splitlines():
        if '"USER_INPUT"' not in line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("type") == "USER_INPUT" and GOAL_CMD_RE.search(str(obj.get("content") or "")):
            return True
    return False


def should_skip_dir(name: str, path: Path, check_pyvenv: bool = True) -> bool:
    if name.startswith(".") or name in SKIP_DIR_EXACT:
        return True
    low = name.lower()
    if any(low.endswith(sfx) for sfx in SKIP_DIR_SUFFIXES):
        return True
    try:
        if path.is_symlink():
            return True
        if check_pyvenv and (path / "pyvenv.cfg").is_file():
            return True
    except OSError:
        return True
    return False


def inspect_antigravity_turn(
    transcript_raw: str,
) -> tuple[int, str, bool, str, str, bool, bool]:
    """Return (step_num, last_content, has_running_schedule, last_user_text, user_turn_key, is_executor_phase, did_work)."""
    if not transcript_raw:
        return -1, "", False, "", "0", False, False
    steps = read_recent_steps(Path(transcript_raw))
    if not steps:
        return -1, "", False, "", "0", False, False

    last_idx = -1
    last_step_num = -1
    last_content = ""
    for i in range(len(steps) - 1, -1, -1):
        step = steps[i]
        if step.get("type") == "PLANNER_RESPONSE":
            if not (step.get("tool_calls") or []):
                last_idx = i
                step_val = step.get("step_index")
                last_step_num = int(step_val) if isinstance(step_val, int) else -1
                last_content = str(step.get("content") or "")
            break

    turn_has_running_schedule = False
    scanning_schedule = True
    turn_is_executor_phase = False
    turn_did_work = False
    last_user_text = ""
    user_turn_key = "0"
    anchor = last_idx if last_idx >= 0 else len(steps) - 1

    for back in range(anchor - 1, -1, -1):
        bs = steps[back]
        btype = bs.get("type")
        if btype == "PLANNER_RESPONSE":
            for tc in bs.get("tool_calls") or []:
                if isinstance(tc, dict) and str(tc.get("name") or "") in EXECUTOR_WORK_TOOLS:
                    turn_did_work = True
                    break
        elif btype == "SYSTEM_MESSAGE":
            scanning_schedule = False
            if EXECUTOR_PHASE_RE.search(str(bs.get("content") or "")):
                turn_is_executor_phase = True
            continue
        if scanning_schedule and btype == "GENERIC" and str(bs.get("status") or "") == "RUNNING":
            btxt = str(bs.get("content") or "")
            if "Task Description: Timer:" in btxt or "Task Description: Cron:" in btxt:
                turn_has_running_schedule = True
        if btype == "USER_INPUT" and not last_user_text:
            last_user_text = str(bs.get("content") or "")
            user_turn_key = str(bs.get("step_index") or back)
            break

    return (
        last_step_num,
        last_content,
        turn_has_running_schedule,
        last_user_text,
        user_turn_key,
        turn_is_executor_phase,
        turn_did_work,
    )


def detect_phantom_timer(content: str, turn_has_running_schedule: bool) -> str | None:
    if turn_has_running_schedule or not content.strip():
        return None
    cleaned = strip_non_claim_spans(content)
    if USER_PAUSE_RE.search(cleaned):
        return None
    for match in PHANTOM_TIMER_CLAIM_RE.finditer(cleaned):
        prefix = cleaned[max(0, match.start() - 24) : match.start()]
        if META_PREFIX_RE.search(prefix):
            continue
        return match.group(0)
    return None


def has_decision_question(cleaned: str) -> bool:
    if DECISION_CHOICE_RE.search(cleaned):
        return True
    no_url = URL_RE.sub(" ", cleaned)
    tail = no_url[-500:]
    return "?" in tail or "？" in tail


def detect_premature_stop(
    *,
    last_user_text: str,
    last_content: str,
    turn_has_running_schedule: bool,
    turn_is_executor_phase: bool,
    turn_did_work: bool,
    is_goal: bool,
) -> tuple[str, str] | None:
    if turn_has_running_schedule or not last_content.strip():
        return None
    if USER_STOP_OR_PLAN_ONLY_RE.search(last_user_text):
        return None

    cleaned = strip_non_claim_spans(last_content)
    if USER_PAUSE_RE.search(cleaned) or has_decision_question(cleaned):
        return None

    pct_match = PARTIAL_COMPLETION_RE.search(cleaned)
    if "100%" in cleaned and not pct_match:
        return None
    if pct_match:
        raw_pct = next((g for g in pct_match.groups() if g), "0")
        if int(raw_pct) >= 100:
            return None

    premature_ask = PREMATURE_CONTINUE_PROMPT_RE.search(cleaned)
    has_next_stage = bool(NEXT_STAGE_MARKER_RE.search(cleaned) or pct_match)

    if premature_ask and has_next_stage:
        kind = "executor_handoff" if turn_is_executor_phase else "continue_direct"
        return kind, premature_ask.group(0)

    if turn_is_executor_phase and turn_did_work and has_next_stage and (is_goal or pct_match):
        marker_match = NEXT_STAGE_MARKER_RE.search(cleaned)
        marker = pct_match.group(0) if pct_match else (marker_match.group(0) if marker_match else "in progress")
        return "executor_handoff", marker

    return None


def find_recent_unchecked_pdf(ws_root: Path, window_seconds: float = 600.0) -> Path | None:
    now = time.time()
    newest_pdf: Path | None = None
    newest_mtime = 0.0
    for sub in (ws_root, ws_root / "paper", ws_root / "build"):
        if not sub.is_dir():
            continue
        try:
            entries = list(sub.iterdir())
        except OSError:
            continue
        for p in entries:
            try:
                if p.is_file() and p.suffix.lower() == ".pdf":
                    mtime = p.stat().st_mtime
                    if (now - mtime) <= window_seconds and mtime > newest_mtime:
                        newest_pdf = p
                        newest_mtime = mtime
            except OSError:
                continue
    if newest_pdf is None:
        return None

    sibling_png = newest_pdf.with_suffix(".png")
    try:
        if sibling_png.is_file() and sibling_png.stat().st_mtime >= newest_mtime - 5:
            return None
    except OSError:
        pass

    deadline = time.monotonic() + 1.0
    for candidate_dir in (ws_root / "work" / "fig_check", ws_root / "work" / "figures"):
        if not candidate_dir.is_dir():
            continue
        for root, dirs, files in os.walk(candidate_dir):
            if time.monotonic() > deadline:
                break
            rel_depth = len(Path(root).relative_to(candidate_dir).parts)
            dirs[:] = [] if rel_depth >= 4 else [d for d in dirs if not should_skip_dir(d, Path(root) / d)]
            for name in files:
                if not name.lower().endswith(".png"):
                    continue
                try:
                    if (Path(root) / name).stat().st_mtime >= newest_mtime:
                        return None
                except OSError:
                    continue
    return newest_pdf


def resolve_active_spec_candidates(ws_root: Path) -> list[Path]:
    work_dir = ws_root / "work"
    candidates: list[Path] = []
    seen: set[Path] = set()

    def add_path(p: Path) -> None:
        try:
            rp = p.resolve()
        except OSError:
            rp = p
        if p.is_file() and rp not in seen:
            seen.add(rp)
            candidates.append(p)

    handoff = work_dir / "HANDOFF.md"
    if handoff.is_file():
        htext = handoff.read_text(encoding="utf-8", errors="replace")
        for match in SPEC_REF_RE.finditer(htext):
            add_path(work_dir / match.group(1))

    if work_dir.is_dir():
        try:
            spec_files = [
                p
                for p in work_dir.iterdir()
                if p.is_file() and p.suffix.lower() == ".md" and p.name.lower().startswith("spec")
            ]
            spec_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            for p in spec_files:
                add_path(p)
        except OSError:
            pass

    add_path(work_dir / "SPEC.md")
    add_path(work_dir / "spec.md")
    add_path(handoff)
    return candidates


def find_unfinished_spec(ws_root: Path) -> Path | None:
    for candidate in resolve_active_spec_candidates(ws_root):
        try:
            text = candidate.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if UNFINISHED_SPEC_RE.search(text):
            return candidate
    return None


def collect_recent_prose_files(
    ws_root: Path,
    window_seconds: float = 180.0,
    max_depth: int = 4,
    max_scan_seconds: float = 0.8,
    max_dirs: int = 300,
) -> list[tuple[str, str]]:
    if not ws_root.is_dir():
        return []
    now = time.time()
    deadline = time.monotonic() + max_scan_seconds
    hits: list[tuple[float, Path]] = []
    dirs_visited = 0
    queue: list[tuple[Path, int]] = []

    def check_file(entry: os.DirEntry[str], allow_all_md: bool) -> None:
        low_name = entry.name.lower()
        is_tex = low_name.endswith(".tex")
        is_md = low_name.endswith(".md") and (allow_all_md or low_name.startswith("report"))
        if not (is_tex or is_md):
            return
        try:
            if not entry.is_file(follow_symlinks=False):
                return
            mtime = entry.stat(follow_symlinks=False).st_mtime
        except OSError:
            return
        if (now - mtime) <= window_seconds:
            hits.append((mtime, Path(entry.path)))

    top_dirs: list[Path] = []
    try:
        with os.scandir(ws_root) as it:
            for entry in it:
                if time.monotonic() > deadline:
                    break
                if entry.is_file(follow_symlinks=False):
                    check_file(entry, allow_all_md=False)
                elif entry.is_dir(follow_symlinks=False):
                    ep = Path(entry.path)
                    if should_skip_dir(entry.name, ep, check_pyvenv=True):
                        continue
                    if entry.name.lower() in PROSE_DIR_NAMES:
                        queue.append((ep, 1))
                    else:
                        top_dirs.append(ep)
    except OSError:
        return []

    for sub_dir in top_dirs:
        if time.monotonic() > deadline:
            break
        try:
            with os.scandir(sub_dir) as it:
                for entry in it:
                    if time.monotonic() > deadline:
                        break
                    if entry.is_file(follow_symlinks=False):
                        check_file(entry, allow_all_md=False)
                    elif entry.is_dir(follow_symlinks=False) and entry.name.lower() in PROSE_DIR_NAMES:
                        ep = Path(entry.path)
                        if not should_skip_dir(entry.name, ep, check_pyvenv=False):
                            queue.append((ep, 2))
        except OSError:
            continue

    while queue and dirs_visited < max_dirs and time.monotonic() <= deadline:
        cur_dir, depth = queue.pop(0)
        dirs_visited += 1
        try:
            with os.scandir(cur_dir) as it:
                for entry in it:
                    if time.monotonic() > deadline:
                        break
                    if entry.is_file(follow_symlinks=False):
                        check_file(entry, allow_all_md=True)
                    elif depth < max_depth and entry.is_dir(follow_symlinks=False):
                        ep = Path(entry.path)
                        if not should_skip_dir(entry.name, ep, check_pyvenv=False):
                            queue.append((ep, depth + 1))
        except OSError:
            continue

    hits.sort(reverse=True)
    snippets: list[tuple[str, str]] = []
    total_chars = 0
    for _, path in hits[:4]:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        chunk = text[-2500:] if len(text) > 2500 else text
        snippets.append((str(path.relative_to(ws_root)), chunk))
        total_chars += len(chunk)
        if total_chars >= 6000:
            break
    return snippets


def call_optional_prose_gate(
    lang: str,
    user_text: str,
    reply_text: str,
    file_snippets: list[tuple[str, str]],
) -> dict | None:
    model = os.environ.get("AGY_GATE_MODEL", "").strip()
    api_key = os.environ.get("AGY_GATE_API_KEY", "").strip()
    allow_no_key = os.environ.get("AGY_GATE_ALLOW_NO_KEY") == "1"
    if not model or (not api_key and not allow_no_key):
        return None

    api_base = os.environ.get("AGY_GATE_API_BASE", "https://api.openai.com/v1").rstrip("/")
    sections = []
    if user_text:
        sections.append(f"## User Request\n{user_text[:1200]}")
    for rel, body in file_snippets:
        sections.append(f"## Recently Modified File: {rel}\n{body}")
    if reply_text and len(reply_text) > 300:
        sections.append(f"## Assistant Reply\n{reply_text[:4500]}")
    if not sections:
        return None

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": CHECK_PROMPTS[lang]},
            {"role": "user", "content": "\n\n".join(sections)},
        ],
        "temperature": 0.0,
        "max_tokens": 1200,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(
        f"{api_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="replace"))
        content = str((((parsed.get("choices") or [{}])[0]).get("message") or {}).get("content") or "").strip()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        log_error(f"prose gate request failed: {exc}")
        return None

    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.S).strip()
    try:
        verdict = json.loads(content)
    except json.JSONDecodeError as exc:
        log_error(f"prose gate returned invalid JSON: {exc}; preview={content[:200]}")
        return None
    if not isinstance(verdict, dict) or "pass" not in verdict:
        log_error(f"prose gate JSON missing 'pass': {content[:200]}")
        return None
    return verdict


def emit_continue(reason: str) -> None:
    print(json.dumps({"decision": "continue", "reason": reason}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Stop quality gate hook for Antigravity.")
    parser.add_argument("--lang", choices=("zh", "en"), default=None)
    args = parser.parse_args()
    lang = resolve_lang(args.lang)

    raw_in = sys.stdin.read()
    if not raw_in.strip():
        print("{}")
        return
    try:
        payload = json.loads(raw_in)
    except ValueError:
        print("{}")
        return

    if str(payload.get("terminationReason") or "") != "NO_TOOL_CALL":
        print("{}")
        return
    if bool(payload.get("continuationActive")) or not bool(payload.get("fullyIdle", True)):
        print("{}")
        return

    state = load_state()
    conv_id = str(payload.get("conversationId") or "").strip()
    transcript_raw = str(payload.get("transcriptPath") or "").strip()
    (
        last_step_num,
        last_content,
        turn_has_running_schedule,
        last_user_text,
        user_turn_key,
        turn_is_executor_phase,
        turn_did_work,
    ) = inspect_antigravity_turn(transcript_raw)
    dedup_val = last_step_num if last_step_num >= 0 else int(payload.get("executionNum") or 0)
    ws_paths = payload.get("workspacePaths") or []
    ws_str = str(ws_paths[0]) if ws_paths else str(payload.get("cwd") or "").strip()
    home_dir = str(Path.home()).rstrip("/")
    root_dirs = {"", "/", home_dir}
    is_goal = is_goal_conversation(payload, last_user_text, transcript_raw)

    # Layer 1: Phantom timer / cron claim detection
    phantom = detect_phantom_timer(last_content, turn_has_running_schedule)
    if phantom is not None:
        tkey = f"timer:{conv_id}" if conv_id else ""
        if not tkey or state.get(tkey) != dedup_val:
            if tkey:
                state[tkey] = dedup_val
                save_state(state)
            if lang == "zh":
                reason = (
                    f"检测到本回合结束时后台没有任何活跃定时任务，但回复中写出了“{phantom}”。"
                    "请先单独调用 schedule 工具并核对返回的真实 task-<n> 编号，再更新回复结束本回合。"
                )
            else:
                reason = (
                    f"No active timer or cron task exists at the end of this turn, yet the reply claimed '{phantom}'. "
                    "Call the schedule tool first and cite the returned task-<n> ID before finishing."
                )
            emit_continue(reason)
            return

    cb_key = f"gate:{conv_id}:{user_turn_key}" if conv_id else ""
    block_count = int(state.get(cb_key) or 0) if cb_key else 0
    if block_count >= MAX_BLOCKS_PER_USER_TURN:
        print("{}")
        return

    # Layer 2: Premature mid-execution stop detection
    premature = detect_premature_stop(
        last_user_text=last_user_text,
        last_content=last_content,
        turn_has_running_schedule=turn_has_running_schedule,
        turn_is_executor_phase=turn_is_executor_phase,
        turn_did_work=turn_did_work,
        is_goal=is_goal,
    )
    if premature is not None:
        pkind, marker = premature
        if cb_key:
            state[cb_key] = block_count + 1
            save_state(state)
        if pkind == "executor_handoff":
            if lang == "zh":
                reason = (
                    f"检测到当前处于执行阶段子里程碑收尾（触发标记：“{marker}”），整体任务未满 100% 且没有需要用户拍板的分岔。"
                    "请立即调用 enter_plan_mode 附带已验证结果与 work/HANDOFF.md 状态交回规划模型，继续下一阶段。"
                )
            else:
                reason = (
                    f"Execution sub-stage ended with '{marker}' before 100% completion and without a user decision question. "
                    "Call enter_plan_mode with verified results and updated work/HANDOFF.md to plan the next stage."
                )
        else:
            if lang == "zh":
                reason = (
                    f"检测到多阶段任务仍在推进中途（触发标记：“{marker}”），当前没有需要用户拍板的分岔决策。"
                    "请不要询问“是否继续”，直接继续执行后续阶段。"
                )
            else:
                reason = (
                    f"Multi-stage work is still in progress ('{marker}') with no blocking decision required. "
                    "Continue executing the remaining stages instead of asking whether to proceed."
                )
        emit_continue(reason)
        return

    # Layer 3: Workspace structural checks (unchecked PDFs, unfinished /goal SPEC)
    ws_root = Path(ws_str) if ws_str and ws_str.rstrip("/") not in root_dirs else None
    structural_reasons: list[str] = []
    if ws_root and ws_root.is_dir():
        unchecked_pdf = find_recent_unchecked_pdf(ws_root)
        if unchecked_pdf is not None:
            skey = f"pdf:{conv_id}:{user_turn_key}"
            if not conv_id or state.get(skey) != str(unchecked_pdf):
                if conv_id:
                    state[skey] = str(unchecked_pdf)
                if lang == "zh":
                    structural_reasons.append(
                        f"最近 10 分钟内更新了 {unchecked_pdf.name}，但未发现较新的视觉检查 PNG，请先渲染并检查后再收尾。"
                    )
                else:
                    structural_reasons.append(
                        f"{unchecked_pdf.name} was updated within the last 10 minutes with no newer visual-check PNG. Render and inspect it first."
                    )
        if is_goal:
            cleaned_reply = strip_non_claim_spans(last_content)
            legitimate_wait = (
                turn_has_running_schedule
                or bool(USER_STOP_OR_PLAN_ONLY_RE.search(last_user_text))
                or bool(USER_PAUSE_RE.search(cleaned_reply))
                or has_decision_question(cleaned_reply)
            )
            if not legitimate_wait:
                spec_path = find_unfinished_spec(ws_root)
                if spec_path is not None:
                    rel_spec = spec_path.relative_to(ws_root)
                    if lang == "zh":
                        structural_reasons.append(
                            f"当前 /goal 任务 {rel_spec} 仍有未完成条目，请继续执行或先如实更新状态与 work/HANDOFF.md。"
                        )
                    else:
                        structural_reasons.append(
                            f"Active /goal spec {rel_spec} still contains unfinished items. Continue executing or update work/HANDOFF.md accurately."
                        )

    if structural_reasons:
        if cb_key:
            state[cb_key] = block_count + 1
            save_state(state)
        emit_continue(" ".join(structural_reasons))
        return

    # Layer 4: Optional OpenAI-compatible prose quality gate
    file_snippets = collect_recent_prose_files(ws_root) if ws_root else []
    long_report = len(last_content) > 800 and (
        len(CJK_RE.findall(last_content)) >= 150 if lang == "zh" else True
    )
    if not file_snippets and not long_report:
        print("{}")
        return

    verdict = call_optional_prose_gate(
        lang, last_user_text, last_content if long_report else "", file_snippets
    )
    if verdict is None or bool(verdict.get("pass", True)):
        print("{}")
        return

    failures = verdict.get("failures") or []
    if not failures:
        print("{}")
        return

    header = (
        "写作检查未通过，请按以下定位修正："
        if lang == "zh"
        else "Prose quality check failed. Fix the following items:"
    )
    lines = [header]
    for idx, item in enumerate(failures[:5], start=1):
        if isinstance(item, dict):
            rule = str(item.get("rule") or "rule")
            quote = str(item.get("quote") or "").strip()
            fix = str(item.get("fix") or "").strip()
            lines.append(f"{idx}. [{rule}] \"{quote}\" -> {fix}")
        else:
            lines.append(f"{idx}. {item}")

    if cb_key:
        state[cb_key] = block_count + 1
        save_state(state)
    emit_continue("\n".join(lines))


if __name__ == "__main__":
    main()
