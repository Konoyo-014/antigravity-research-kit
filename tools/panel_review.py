#!/usr/bin/env python3
"""Optional parallel independent review runner for OpenAI-compatible endpoints."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

SYSTEM_PROMPTS = {
    "blind-review": (
        "You are a senior conference reviewer conducting a strictly independent blind review. "
        "You cannot see other reviewers' opinions. Cite exact section, equation, table, or figure "
        "numbers from the manuscript. Separate findings into:\n"
        "1. P0 (Must fix): factual errors, math flaws, evaluation leakage, irreproducibility, or unsupported claims.\n"
        "2. P1 (Substantial improvement): missing baselines, unclear plots, logic gaps, or unstated assumptions.\n"
        "3. Out-of-scope or low-value suggestions: note why they need not block acceptance.\n"
        "Finish with an overall score recommendation and the top 3 highest-priority fixes."
    ),
    "council": (
        "You are providing an independent technical and research review. You cannot see other reviewers' outputs. "
        "Provide:\n"
        "1. Core verdict (clear agreement, disagreement, or concrete flaw).\n"
        "2. Evidence citing specific numbers, equations, or code.\n"
        "3. P0 risks, P1 improvements, and low-value distractions to ignore.\n"
        "State explicitly when supplied materials are insufficient instead of guessing."
    ),
}


def sanitize_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_") or "reviewer"


def extract_pdf_text(pdf_path: Path, max_chars: int = 120000) -> str:
    import fitz

    doc = fitz.open(str(pdf_path))
    try:
        chunks = []
        total = 0
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text")
            piece = f"\n--- Page {page_num} ---\n{text}"
            chunks.append(piece)
            total += len(piece)
            if total >= max_chars:
                break
        return "".join(chunks)[:max_chars]
    finally:
        doc.close()


def load_panel_config(config_path: str | None) -> list[dict]:
    raw_path = config_path or os.environ.get("AGY_PANEL_CONFIG", "").strip()
    if not raw_path:
        raise ValueError("Provide --config <json_file> or set AGY_PANEL_CONFIG.")
    data = json.loads(Path(raw_path).expanduser().read_text(encoding="utf-8"))
    models = data.get("models") if isinstance(data, dict) else data
    if not isinstance(models, list) or not models:
        raise ValueError("Panel config must contain a non-empty 'models' list.")
    return models


def call_endpoint(entry: dict, system_prompt: str, user_prompt: str, timeout: int = 120) -> dict:
    model_id = str(entry["model"]).strip()
    label = str(entry.get("name") or model_id)
    api_base = str(entry.get("api_base") or "https://api.openai.com/v1").rstrip("/")
    api_key_env = str(entry.get("api_key_env") or "OPENAI_API_KEY")
    api_key = str(entry.get("api_key") or os.environ.get(api_key_env, "")).strip()

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    body: dict = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": float(entry.get("temperature", 0.2)),
    }
    if entry.get("max_tokens"):
        body["max_tokens"] = int(entry["max_tokens"])

    req = urllib.request.Request(
        f"{api_base}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="replace"))
        content = str((((parsed.get("choices") or [{}])[0]).get("message") or {}).get("content") or "").strip()
        return {"label": label, "model": model_id, "ok": True, "content": content}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        return {"label": label, "model": model_id, "ok": False, "error": str(exc), "content": ""}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run parallel independent reviews against OpenAI-compatible model endpoints."
    )
    parser.add_argument("--mode", choices=("council", "blind-review"), default="council")
    parser.add_argument("--config", default=None, help="Path to JSON panel configuration.")
    parser.add_argument("--prompt", default=None, help="Inline review prompt.")
    parser.add_argument("--prompt-file", default=None, help="File containing the review prompt.")
    parser.add_argument("--input", default=None, help="Primary draft/proposal file (council mode).")
    parser.add_argument("--context", default=None, help="Supporting context file (forbidden in blind-review).")
    parser.add_argument("--pdf", default=None, help="Clean compiled PDF path (required in blind-review).")
    parser.add_argument("--out-dir", required=True, help="Output directory for individual reviews and summary.")
    parser.add_argument("--timeout", type=int, default=120, help="Per-endpoint timeout in seconds.")
    args = parser.parse_args()

    raw_out_dir = Path(args.out_dir).expanduser()
    out_dir = raw_out_dir.resolve()
    for candidate in (raw_out_dir, out_dir):
        cand_str = str(candidate)
        if cand_str in ("/tmp", "/private/tmp") or cand_str.startswith(("/tmp/", "/private/tmp/")):
            raise SystemExit("Refusing to write inside /tmp")

    # 盲审模式强制隔离：必须传入 PDF，禁止传入额外作者上下文
    if args.mode == "blind-review":
        if not args.pdf:
            raise SystemExit("blind-review mode requires --pdf pointing to a clean compiled PDF.")
        if args.context:
            raise SystemExit("blind-review mode forbids --context to prevent leaking author notes.")

    models = load_panel_config(args.config)

    parts: list[str] = []
    if args.prompt_file:
        parts.append(Path(args.prompt_file).read_text(encoding="utf-8"))
    elif args.prompt:
        parts.append(args.prompt)
    else:
        parts.append("Provide an independent review following the system instructions.")

    if args.context:
        ctx_text = Path(args.context).read_text(encoding="utf-8")
        parts.append(f"## Context\n{ctx_text}")
    if args.input and args.mode != "blind-review":
        inp_text = Path(args.input).read_text(encoding="utf-8")
        parts.append(f"## Submission\n{inp_text}")
    if args.pdf:
        pdf_path = Path(args.pdf)
        if not pdf_path.is_file():
            raise SystemExit(f"PDF not found: {pdf_path}")
        pdf_text = extract_pdf_text(pdf_path)
        parts.append(f"## Manuscript PDF ({pdf_path.name})\n{pdf_text}")

    user_prompt = "\n\n".join(parts)
    system_prompt = SYSTEM_PROMPTS[args.mode]

    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=max(1, len(models))) as pool:
        futures = {
            pool.submit(call_endpoint, entry, system_prompt, user_prompt, args.timeout): entry
            for entry in models
        }
        for future in as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda item: item["label"])
    summary_lines = [f"# Independent Panel Review ({args.mode})", ""]
    manifest_entries = []
    for item in results:
        fname = f"{sanitize_name(item['label'])}.md"
        fpath = out_dir / fname
        if item["ok"]:
            fpath.write_text(f"# {item['label']} (`{item['model']}`)\n\n{item['content']}\n", encoding="utf-8")
            summary_lines.append(f"- **{item['label']}** (`{item['model']}`): OK -> `{fname}`")
        else:
            fpath.write_text(f"# {item['label']} (`{item['model']}`)\n\nERROR: {item['error']}\n", encoding="utf-8")
            summary_lines.append(f"- **{item['label']}** (`{item['model']}`): ERROR ({item['error']})")
        manifest_entries.append(
            {"label": item["label"], "model": item["model"], "ok": item["ok"], "file": fname}
        )

    (out_dir / "summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    (out_dir / "manifest.json").write_text(
        json.dumps({"mode": args.mode, "results": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    ok_count = sum(1 for item in results if item["ok"])
    print(f"Completed {ok_count}/{len(results)} reviews -> {out_dir}")
    return 0 if ok_count > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
