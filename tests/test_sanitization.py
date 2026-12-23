#!/usr/bin/env python3
"""Scan repository files to ensure zero personal, internal, or codename leaks."""

from __future__ import annotations

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_TERMS = (
    "nemuru",
    "youyuhuan",
    "alibaba",
    "AliLang",
    "r2c",
    "yunke",
    "/mnt/workspace",
    "/cpfs01",
    "dsw-sg",
    "dsw-wl",
    "agy-peer",
    "mac-file-bridge",
    "18500",
    "19200",
    "3092",
    "tf-intern",
    "ModelRouter",
    "mr-call",
    "dsh-web-flash",
    "dsw-transfer",
    "intra-dsw-transfer",
    "tf-pai",
    "tf-ap",
    "ap-cli",
    "ap-job-diagnostics",
    "ap-batch-orchestration",
    "oss-credentials",
    "M6-audio-posttrain",
    "gemini-4-neon",
    "gemini-4-carbon",
    "gemini-4-hydrogen",
    "gemini-nano-banana-3",
    "gpt-6.3-astra",
    "gpt-6.2-sol",
    "claude-opus-5-5",
    "claude-fable-5",
    "kimi-k3.1-pro",
    "six-model-council",
    "multi-harness-dispatch",
    "zlab",
    "三维方向偶极物理信号",
    "单题先验",
    "对称选项网阻断纯文本猜测",
    "防洁净基准",
    "麦克风一路活着",
    "球形麦克风阵列",
    "一阶球谐声场",
)

SKIP_PARTS = {".git", "work", "scratch", "__pycache__"}


class TestSanitization(unittest.TestCase):
    def test_no_forbidden_terms_in_repo(self) -> None:
        hits: list[str] = []
        for path in sorted(REPO_ROOT.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(REPO_ROOT)
            if any(part in SKIP_PARTS for part in rel.parts):
                continue
            # 跳过本测试文件自身的黑名单列表
            if rel.as_posix() == "tests/test_sanitization.py":
                continue
            if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".woff", ".ttf"}:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            low = content.lower()
            for term in FORBIDDEN_TERMS:
                if term.lower() in low:
                    hits.append(f"{rel.as_posix()}: contains '{term}'")
        self.assertEqual(hits, [], "Sanitization leaks detected:\n" + "\n".join(hits))


if __name__ == "__main__":
    unittest.main()
