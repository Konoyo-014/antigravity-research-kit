#!/usr/bin/env python3
"""Programmatic PDF figure checker for font size, stroke width, clipping, and text overlap."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

import fitz

FORBIDDEN_FONT_PATTERNS = (
    re.compile(r"\barial\b", re.IGNORECASE),
    re.compile(r"\bhelvetica\b", re.IGNORECASE),
    re.compile(r"texgyreheros", re.IGNORECASE),
    re.compile(r"nimbussans", re.IGNORECASE),
    re.compile(r"liberationsans", re.IGNORECASE),
)


def rect_intersection_area(a: fitz.Rect, b: fitz.Rect) -> float:
    inter = a & b
    if inter.is_empty:
        return 0.0
    return float(inter.width * inter.height)


def check_pdf(
    pdf_path: Path,
    min_font_pt: float = 7.0,
    min_stroke_pt: float = 0.4,
    clip_tolerance_pt: float = 0.5,
) -> dict:
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    violations: list[dict] = []
    warnings: list[dict] = []
    stats = {"pages": 0, "spans": 0, "drawings": 0, "fonts": set()}

    doc = fitz.open(str(pdf_path))
    try:
        stats["pages"] = len(doc)
        for page_idx, page in enumerate(doc, start=1):
            page_rect = page.rect
            expanded_rect = fitz.Rect(
                page_rect.x0 - clip_tolerance_pt,
                page_rect.y0 - clip_tolerance_pt,
                page_rect.x1 + clip_tolerance_pt,
                page_rect.y1 + clip_tolerance_pt,
            )

            # 1. Check text spans (font family, size, clipping, overlap)
            text_dict = page.get_text("dict")
            spans_info: list[tuple[fitz.Rect, str, int, int]] = []
            for block_idx, block in enumerate(text_dict.get("blocks") or []):
                if block.get("type") != 0:
                    continue
                for line_idx, line in enumerate(block.get("lines") or []):
                    for span in line.get("spans") or []:
                        text = str(span.get("text") or "").strip()
                        if not text:
                            continue
                        bbox = fitz.Rect(span["bbox"])
                        font = str(span.get("font") or "")
                        size = float(span.get("size") or 0.0)
                        stats["spans"] += 1
                        stats["fonts"].add(font)

                        if any(pat.search(font) for pat in FORBIDDEN_FONT_PATTERNS):
                            violations.append(
                                {
                                    "page": page_idx,
                                    "kind": "forbidden_font",
                                    "detail": f"Forbidden font '{font}' used for '{text[:30]}'",
                                }
                            )
                        if size < min_font_pt:
                            violations.append(
                                {
                                    "page": page_idx,
                                    "kind": "font_too_small",
                                    "detail": f"Font size {size:.2f}pt < {min_font_pt:.2f}pt for '{text[:30]}'",
                                }
                            )
                        if not expanded_rect.contains(bbox):
                            violations.append(
                                {
                                    "page": page_idx,
                                    "kind": "text_clipped",
                                    "detail": f"Text '{text[:30]}' at {tuple(round(v, 1) for v in bbox)} exceeds page {tuple(round(v, 1) for v in page_rect)}",
                                }
                            )
                        spans_info.append((bbox, text, block_idx, line_idx))

            # Pairwise overlap check across distinct text lines
            for i in range(len(spans_info)):
                rect_a, text_a, blk_a, line_a = spans_info[i]
                area_a = float(rect_a.width * rect_a.height)
                if area_a <= 0:
                    continue
                for j in range(i + 1, len(spans_info)):
                    rect_b, text_b, blk_b, line_b = spans_info[j]
                    if blk_a == blk_b and line_a == line_b:
                        continue
                    area_b = float(rect_b.width * rect_b.height)
                    if area_b <= 0:
                        continue
                    inter_area = rect_intersection_area(rect_a, rect_b)
                    if inter_area <= 0:
                        continue
                    smaller = min(area_a, area_b)
                    overlap_ratio = inter_area / smaller
                    # 排除相邻行间距紧凑时的轻微边缘接触，仅拦截实质重叠
                    if overlap_ratio >= 0.25:
                        violations.append(
                            {
                                "page": page_idx,
                                "kind": "text_overlap",
                                "detail": (
                                    f"Text '{text_a[:24]}' overlaps '{text_b[:24]}' "
                                    f"({overlap_ratio * 100:.0f}% of smaller box)"
                                ),
                            }
                        )

            # 2. Check vector drawing stroke widths
            for drawing in page.get_drawings():
                stats["drawings"] += 1
                width = drawing.get("width")
                if width is None:
                    continue
                w = float(width)
                if 0.0 < w < min_stroke_pt:
                    violations.append(
                        {
                            "page": page_idx,
                            "kind": "stroke_too_thin",
                            "detail": f"Stroke width {w:.3f}pt < {min_stroke_pt:.2f}pt",
                        }
                    )
    finally:
        doc.close()

    return {
        "file": str(pdf_path),
        "ok": len(violations) == 0,
        "pages": stats["pages"],
        "spans": stats["spans"],
        "drawings": stats["drawings"],
        "fonts": sorted(stats["fonts"]),
        "violations": violations,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a PDF figure for typography and layout issues.")
    parser.add_argument("pdf", help="Path to the PDF figure to check.")
    parser.add_argument("--min-font-pt", type=float, default=7.0, help="Minimum allowed font size in pt.")
    parser.add_argument("--min-stroke-pt", type=float, default=0.4, help="Minimum allowed stroke width in pt.")
    parser.add_argument("--clip-tolerance-pt", type=float, default=0.5, help="Page clipping tolerance in pt.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    args = parser.parse_args()

    result = check_pdf(
        Path(args.pdf),
        min_font_pt=args.min_font_pt,
        min_stroke_pt=args.min_stroke_pt,
        clip_tolerance_pt=args.clip_tolerance_pt,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"[{status}] {result['file']} "
            f"(pages={result['pages']}, spans={result['spans']}, drawings={result['drawings']})"
        )
        if result["fonts"]:
            print(f"Fonts: {', '.join(result['fonts'])}")
        for item in result["violations"]:
            print(f"  - p.{item['page']} [{item['kind']}] {item['detail']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
