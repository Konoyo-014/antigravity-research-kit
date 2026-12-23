#!/usr/bin/env python3
"""Fetch verified open-access arXiv benchmark PDFs for paper-rating calibration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import urllib.error
import urllib.request

DEFAULT_BENCHMARKS = [
    {
        "id": "convnext_2022",
        "track": "general",
        "title": "A ConvNet for the 2020s",
        "arxiv_id": "2201.03545",
        "url": "https://arxiv.org/pdf/2201.03545.pdf",
        "filename": "01_convnext_2201.03545.pdf",
    },
    {
        "id": "dyt_2025",
        "track": "general",
        "title": "Transformers without Normalization",
        "arxiv_id": "2503.10622",
        "url": "https://arxiv.org/pdf/2503.10622.pdf",
        "filename": "02_dyt_2503.10622.pdf",
    },
    {
        "id": "wanda_2023",
        "track": "general",
        "title": "A Simple and Effective Pruning Approach for Large Language Models",
        "arxiv_id": "2306.11695",
        "url": "https://arxiv.org/pdf/2306.11695.pdf",
        "filename": "03_wanda_2306.11695.pdf",
    },
    {
        "id": "mae_2021",
        "track": "general",
        "title": "Masked Autoencoders Are Scalable Vision Learners",
        "arxiv_id": "2111.06377",
        "url": "https://arxiv.org/pdf/2111.06377.pdf",
        "filename": "04_mae_2111.06377.pdf",
    },
    {
        "id": "dataset_bias_2024",
        "track": "general",
        "title": "A Decade's Battle on Dataset Bias: Are We There Yet?",
        "arxiv_id": "2403.08632",
        "url": "https://arxiv.org/pdf/2403.08632.pdf",
        "filename": "05_dataset_bias_2403.08632.pdf",
    },
    {
        "id": "whisper_2022",
        "track": "domain",
        "title": "Robust Speech Recognition via Large-Scale Weak Supervision",
        "arxiv_id": "2212.04356",
        "url": "https://arxiv.org/pdf/2212.04356.pdf",
        "filename": "06_whisper_2212.04356.pdf",
    },
    {
        "id": "audiolm_2022",
        "track": "domain",
        "title": "AudioLM: a Language Modeling Approach to Audio Generation",
        "arxiv_id": "2209.03143",
        "url": "https://arxiv.org/pdf/2209.03143.pdf",
        "filename": "07_audiolm_2209.03143.pdf",
    },
    {
        "id": "moshi_2024",
        "track": "domain",
        "title": "Moshi: a speech-text foundation model for real-time dialogue",
        "arxiv_id": "2410.00037",
        "url": "https://arxiv.org/pdf/2410.00037.pdf",
        "filename": "08_moshi_2410.00037.pdf",
    },
    {
        "id": "mmau_2024",
        "track": "domain",
        "title": "MMAU: A Massive Multi-Task Audio Understanding and Reasoning Benchmark",
        "arxiv_id": "2410.19168",
        "url": "https://arxiv.org/pdf/2410.19168.pdf",
        "filename": "09_mmau_2410.19168.pdf",
    },
    {
        "id": "osworld_2024",
        "track": "domain",
        "title": "OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments",
        "arxiv_id": "2404.07972",
        "url": "https://arxiv.org/pdf/2404.07972.pdf",
        "filename": "10_osworld_2404.07972.pdf",
    },
]


def default_cache_dir() -> Path:
    return Path.home() / ".gemini" / "cache" / "paper_rating_benchmarks"


def load_benchmarks(custom_path: str | None) -> list[dict]:
    if not custom_path:
        return DEFAULT_BENCHMARKS
    data = json.loads(Path(custom_path).read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("Custom benchmark JSON must be a non-empty list.")
    for item in data:
        if not isinstance(item, dict) or not {"id", "title", "url", "filename"}.issubset(item.keys()):
            raise ValueError("Each custom benchmark entry requires id, title, url, and filename.")
    return data


def download_pdf(url: str, target: Path, timeout: int = 30) -> tuple[bool, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Research Benchmark Fetcher)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
        if not raw.startswith(b"%PDF-"):
            return False, "downloaded content is not a PDF"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return True, f"saved {len(raw)} bytes"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch or list paper-rating benchmark PDFs.")
    parser.add_argument(
        "--out-dir",
        default=str(default_cache_dir()),
        help="Target cache directory (must not be inside /tmp).",
    )
    parser.add_argument("--list-only", action="store_true", help="Only print the manifest JSON.")
    parser.add_argument(
        "--custom",
        default=None,
        help="Optional path to a custom JSON array of benchmark entries.",
    )
    args = parser.parse_args()

    raw_out_dir = Path(args.out_dir).expanduser()
    out_dir = raw_out_dir.resolve()
    for candidate in (raw_out_dir, out_dir):
        cand_str = str(candidate)
        if cand_str in ("/tmp", "/private/tmp") or cand_str.startswith(("/tmp/", "/private/tmp/")):
            raise SystemExit("Refusing to write inside /tmp")

    benchmarks = load_benchmarks(args.custom)
    if not args.list_only:
        out_dir.mkdir(parents=True, exist_ok=True)

    report = []
    for item in benchmarks:
        dest = out_dir / item["filename"]
        entry = {**item, "local_path": str(dest), "exists": dest.is_file()}
        if not args.list_only and not dest.is_file():
            ok, msg = download_pdf(item["url"], dest)
            entry["downloaded"] = ok
            entry["status"] = msg
        else:
            entry["status"] = "cached" if dest.is_file() else "listed"
        report.append(entry)

    print(json.dumps({"out_dir": str(out_dir), "papers": report}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
