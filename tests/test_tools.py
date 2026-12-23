#!/usr/bin/env python3
"""End-to-end tests for figcheck.py, sheet.py, fetch_rating_benchmarks.py, and panel_review.py."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import fitz
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
TEST_WORK = REPO_ROOT / "work" / "test_tools"


def make_clean_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page(width=300, height=180)
    page.insert_text((30, 60), "Clean Vector Figure", fontname="tiro", fontsize=12)
    page.insert_text((30, 95), "Second line separated", fontname="tiro", fontsize=9)
    shape = page.new_shape()
    shape.draw_line((30, 120), (260, 120))
    shape.finish(color=(0.1, 0.3, 0.4), width=1.2)
    shape.commit()
    doc.save(str(path))
    doc.close()


def make_bad_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page(width=240, height=120)
    # 故意触发：禁用字体 Helvetica、过小字号 5pt、重叠文字与过细线宽 0.2pt
    page.insert_text((20, 40), "Tiny Forbidden Font", fontname="helv", fontsize=5)
    page.insert_text((20, 40), "Overlapping Text", fontname="helv", fontsize=10)
    shape = page.new_shape()
    shape.draw_line((20, 80), (200, 80))
    shape.finish(color=(0, 0, 0), width=0.2)
    shape.commit()
    doc.save(str(path))
    doc.close()


class TestTools(unittest.TestCase):
    def setUp(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)
        TEST_WORK.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)

    def test_figcheck_pass_and_fail(self) -> None:
        good_pdf = TEST_WORK / "good.pdf"
        bad_pdf = TEST_WORK / "bad.pdf"
        make_clean_pdf(good_pdf)
        make_bad_pdf(bad_pdf)

        ok_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "figcheck.py"), str(good_pdf), "--json"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(ok_proc.returncode, 0, ok_proc.stdout + ok_proc.stderr)
        ok_data = json.loads(ok_proc.stdout)
        self.assertTrue(ok_data["ok"])
        self.assertEqual(ok_data["violations"], [])

        bad_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "figcheck.py"), str(bad_pdf), "--json"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(bad_proc.returncode, 1)
        bad_data = json.loads(bad_proc.stdout)
        kinds = {item["kind"] for item in bad_data["violations"]}
        self.assertIn("forbidden_font", kinds)
        self.assertIn("font_too_small", kinds)
        self.assertIn("stroke_too_thin", kinds)
        self.assertIn("text_overlap", kinds)

    def test_sheet_render_grid_compare(self) -> None:
        pdf_a = TEST_WORK / "a.pdf"
        pdf_b = TEST_WORK / "b.pdf"
        make_clean_pdf(pdf_a)
        make_bad_pdf(pdf_b)

        rendered = TEST_WORK / "a.png"
        subprocess.run(
            [sys.executable, str(TOOLS_DIR / "sheet.py"), "render", str(pdf_a), str(rendered), "--scale", "2.0"],
            check=True,
            capture_output=True,
        )
        with Image.open(rendered) as img:
            self.assertGreater(img.width, 400)
            self.assertGreater(img.height, 250)

        grid_png = TEST_WORK / "grid.png"
        subprocess.run(
            [
                sys.executable,
                str(TOOLS_DIR / "sheet.py"),
                "grid",
                str(grid_png),
                f"A={pdf_a}",
                f"B={pdf_b}",
                "--cols",
                "2",
            ],
            check=True,
            capture_output=True,
        )
        with Image.open(grid_png) as img:
            self.assertGreater(img.width, 900)

        cmp_png = TEST_WORK / "cmp.png"
        subprocess.run(
            [sys.executable, str(TOOLS_DIR / "sheet.py"), "compare", str(cmp_png), str(pdf_a), str(pdf_b)],
            check=True,
            capture_output=True,
        )
        self.assertTrue(cmp_png.is_file())

    def test_fetch_rating_benchmarks(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "fetch_rating_benchmarks.py"), "--list-only"],
            text=True,
            capture_output=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(len(data["papers"]), 10)

        tmp_refusal = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "fetch_rating_benchmarks.py"), "--out-dir", "/tmp/bad_dir", "--list-only"],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(tmp_refusal.returncode, 0)

    def test_panel_review_blind_isolation(self) -> None:
        out_dir = TEST_WORK / "panel_out"
        no_pdf = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "panel_review.py"), "--mode", "blind-review", "--out-dir", str(out_dir)],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(no_pdf.returncode, 0)

        with_ctx = subprocess.run(
            [
                sys.executable,
                str(TOOLS_DIR / "panel_review.py"),
                "--mode",
                "blind-review",
                "--pdf",
                str(TEST_WORK / "dummy.pdf"),
                "--context",
                str(TEST_WORK / "notes.md"),
                "--out-dir",
                str(out_dir),
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(with_ctx.returncode, 0)


if __name__ == "__main__":
    unittest.main()
