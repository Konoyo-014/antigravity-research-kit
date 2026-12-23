#!/usr/bin/env python3
"""PreInvocation hook reminding the agent to reload project specs after context compaction."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys

STATE_DIR = Path(
    os.environ.get("AGY_HOOK_STATE_DIR")
    or (Path.home() / ".gemini" / "cache" / "antigravity-research-kit")
)
STATE_FILE = STATE_DIR / "compact_state.json"
TAIL_BYTES = 524288
SPEC_REF_RE = re.compile(r"\bwork/(SPEC[A-Za-z0-9._-]*\.md|spec[A-Za-z0-9._-]*\.md)\b")


def resolve_lang(cli_lang: str | None) -> str:
    lang = (cli_lang or os.environ.get("AGY_KIT_LANG") or "en").strip().lower()
    return "zh" if lang.startswith("zh") else "en"


def load_state() -> dict[str, int]:
    if not STATE_FILE.is_file():
        return {}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {str(k): int(v) for k, v in data.items() if isinstance(v, (int, float))}
    except (OSError, ValueError):
        return {}
    return {}


def save_state(state: dict[str, int]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    if len(state) > 300:
        keys = list(state.keys())[-200:]
        state = {k: state[k] for k in keys}
    tmp_path = STATE_DIR / "compact_state.json.new"
    tmp_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp_path.replace(STATE_FILE)


def latest_checkpoint_step(transcript_path: Path) -> int:
    if not transcript_path.is_file():
        return -1
    size = transcript_path.stat().st_size
    if size <= 0:
        return -1
    with transcript_path.open("rb") as fh:
        if size > TAIL_BYTES:
            fh.seek(size - TAIL_BYTES)
            fh.readline()
        raw = fh.read().decode("utf-8", errors="replace")
    latest = -1
    for line in raw.splitlines():
        if '"CHECKPOINT"' not in line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if obj.get("type") == "CHECKPOINT":
            step_idx = obj.get("step_index")
            if isinstance(step_idx, int) and step_idx > latest:
                latest = step_idx
    return latest


def detect_recovery_files(workspace_root: Path | None) -> list[str]:
    if workspace_root is None or not workspace_root.is_dir():
        return []
    work_dir = workspace_root / "work"
    candidates: list[Path] = [workspace_root / "AGENTS.md"]

    handoff = work_dir / "HANDOFF.md"
    if handoff.is_file():
        htext = handoff.read_text(encoding="utf-8", errors="replace")
        for match in SPEC_REF_RE.finditer(htext):
            candidates.append(work_dir / match.group(1))

    if work_dir.is_dir():
        try:
            spec_files = [
                p
                for p in work_dir.iterdir()
                if p.is_file() and p.suffix.lower() == ".md" and p.name.lower().startswith("spec")
            ]
            spec_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            candidates.extend(spec_files)
        except OSError:
            pass

    candidates.extend([
        work_dir / "SPEC.md",
        work_dir / "spec.md",
        handoff,
        workspace_root / "docs" / "EXECUTION_SPEC.md",
    ])
    found: list[str] = []
    seen: set[Path] = set()
    for path in candidates:
        resolved = path.resolve()
        if path.is_file() and resolved not in seen:
            seen.add(resolved)
            found.append(str(path))
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description="PreInvocation context-compaction recovery hook.")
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

    conv_id = str(payload.get("conversationId") or "").strip()
    transcript_raw = str(payload.get("transcriptPath") or "").strip()
    if not conv_id or not transcript_raw:
        print("{}")
        return

    latest_step = latest_checkpoint_step(Path(transcript_raw))
    if latest_step < 0:
        print("{}")
        return

    state = load_state()
    if latest_step <= state.get(conv_id, -1):
        print("{}")
        return

    state[conv_id] = latest_step
    save_state(state)

    ws_paths = payload.get("workspacePaths") or []
    cwd_raw = str(payload.get("cwd") or "").strip()
    ws_root = Path(ws_paths[0]) if ws_paths else (Path(cwd_raw) if cwd_raw else None)
    files_to_read = detect_recovery_files(ws_root)

    if lang == "zh":
        if files_to_read:
            files_text = "、".join(files_to_read)
            msg = (
                f"检测到本会话刚刚在步骤 {latest_step} 执行了上下文自动压缩。"
                f"继续执行任务前，先重新读取以下项目关键文件以恢复完整约束与进度：{files_text}。"
                "如果当前正在推进长任务，完成下一阶段后同步更新 work/HANDOFF.md。"
            )
        else:
            msg = (
                f"检测到本会话刚刚在步骤 {latest_step} 执行了上下文自动压缩。"
                "继续执行任务前，先核对目标项目目录中的 AGENTS.md、work/SPEC.md 与 work/HANDOFF.md（如果存在），"
                "确保不遗忘已锁定的用户决定与当前进度。"
            )
    else:
        if files_to_read:
            files_text = ", ".join(files_to_read)
            msg = (
                f"Context compaction just occurred at step {latest_step}. "
                f"Before continuing, re-read these project files to restore full constraints and progress: {files_text}. "
                "Update work/HANDOFF.md after finishing the next milestone."
            )
        else:
            msg = (
                f"Context compaction just occurred at step {latest_step}. "
                "Before continuing, check AGENTS.md, work/SPEC.md, and work/HANDOFF.md in the target project directory "
                "if they exist, so locked decisions and current status are preserved."
            )

    print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
