#!/usr/bin/env python3
"""Packaging, schema, size-limit, installer round-trip, and agy plugin validate tests."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TEST_WORK = REPO_ROOT / "work" / "test_packaging"
AGY_BIN = shutil.which("agy") or str(Path.home() / ".local" / "bin" / "agy")

ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "description",
    "version",
    "author",
    "homepage",
    "repository",
    "logo",
    "suggestedPrompts",
    "disabled",
}


class TestPackaging(unittest.TestCase):
    def setUp(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)
        TEST_WORK.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)

    def test_rules_size_and_manifest_and_skills(self) -> None:
        skill_sets: dict[str, set[str]] = {}
        for lang in ("zh", "en"):
            preset = REPO_ROOT / "presets" / lang
            rules_dir = preset / "rules"
            rule_files = sorted(p.name for p in rules_dir.glob("*.md"))
            self.assertEqual(rule_files, ["AGENTS.md"], f"{lang} should ship a single rules/AGENTS.md")
            self.assertGreater((rules_dir / "AGENTS.md").stat().st_size, 15000)

            manifest = json.loads((preset / "plugin.json").read_text(encoding="utf-8"))
            self.assertTrue(set(manifest.keys()).issubset(ALLOWED_PLUGIN_KEYS))
            self.assertLessEqual(len(manifest.get("suggestedPrompts") or []), 3)
            self.assertTrue((preset / manifest["logo"]).is_file())

            skills_dir = preset / "skills"
            names = set()
            for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
                names.add(skill_dir.name)
                skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(skill_md.startswith("---\n"), f"Missing frontmatter in {skill_dir}")
                parts = skill_md.split("---\n", 2)
                self.assertEqual(len(parts), 3, f"Unclosed frontmatter in {skill_dir}")
                meta = yaml.safe_load(parts[1])
                self.assertEqual(meta.get("name"), skill_dir.name)
                self.assertTrue(str(meta.get("description") or "").strip())
            skill_sets[lang] = names

        self.assertEqual(skill_sets["zh"], skill_sets["en"])
        self.assertEqual(len(skill_sets["zh"]), 10)

    def test_install_uninstall_plugin_workspace_global(self) -> None:
        # 1. Plugin mode (both zh and en) + strict agy plugin validate
        for lang in ("zh", "en"):
            cfg_dir = TEST_WORK / f"cfg_plugin_{lang}"
            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "install.py"),
                    "--lang",
                    lang,
                    "--mode",
                    "plugin",
                    "--config-dir",
                    str(cfg_dir),
                ],
                check=True,
                capture_output=True,
            )
            plugin_dir = cfg_dir / "config" / "plugins" / "antigravity-research-kit"
            self.assertTrue((plugin_dir / "plugin.json").is_file())
            self.assertTrue((plugin_dir / "rules" / "AGENTS.md").is_file())
            self.assertFalse((plugin_dir / "rules" / "RESEARCH_WORKFLOW.md").exists())
            self.assertTrue((plugin_dir / "hooks.json").is_file())
            self.assertTrue((plugin_dir / "skills" / "paper-figure-studio" / "scripts" / "figcheck.py").is_file())
            self.assertTrue((plugin_dir / "skills" / "paper-deep-check" / "scripts" / "fetch_rating_benchmarks.py").is_file())
            self.assertTrue((plugin_dir / "skills" / "independent-review-panel" / "scripts" / "panel_review.py").is_file())

            if Path(AGY_BIN).is_file():
                val = subprocess.run(
                    [AGY_BIN, "plugin", "validate", str(plugin_dir), "--json"],
                    text=True,
                    capture_output=True,
                )
                self.assertEqual(val.returncode, 0, f"agy validate failed for {lang}:\n{val.stdout}\n{val.stderr}")
                report = json.loads(val.stdout)
                errors = [f for f in report.get("findings") or [] if f.get("severity") == "error"]
                self.assertEqual(errors, [], f"agy validate errors for {lang}: {errors}")

            subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "uninstall.py"),
                    "--mode",
                    "plugin",
                    "--config-dir",
                    str(cfg_dir),
                ],
                check=True,
                capture_output=True,
            )
            self.assertFalse(plugin_dir.exists())

        # 2. Workspace mode
        ws_dir = TEST_WORK / "sample_ws"
        ws_dir.mkdir(parents=True)
        subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "install.py"),
                "--lang",
                "en",
                "--mode",
                "workspace",
                "--target",
                str(ws_dir),
            ],
            check=True,
            capture_output=True,
        )
        ws_plugin = ws_dir / ".agents" / "plugins" / "antigravity-research-kit"
        self.assertTrue(ws_plugin.is_dir())
        subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "uninstall.py"),
                "--mode",
                "workspace",
                "--target",
                str(ws_dir),
            ],
            check=True,
            capture_output=True,
        )
        self.assertFalse(ws_plugin.exists())

        # 3. Global mode preserves pre-existing user hooks and GEMINI.md text
        gcfg = TEST_WORK / "cfg_global"
        (gcfg / "config").mkdir(parents=True)
        (gcfg / "GEMINI.md").write_text("# My Existing Rule\nKeep this line.\n", encoding="utf-8")
        (gcfg / "config" / "hooks.json").write_text(
            json.dumps({"my-custom-hook": {"SessionStart": [{"type": "command", "command": "echo hi"}]}}, indent=2),
            encoding="utf-8",
        )
        subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "install.py"),
                "--lang",
                "zh",
                "--mode",
                "global",
                "--config-dir",
                str(gcfg),
            ],
            check=True,
            capture_output=True,
        )
        merged_hooks = json.loads((gcfg / "config" / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("my-custom-hook", merged_hooks)
        self.assertIn("ark-hard-rules-guard", merged_hooks)
        self.assertIn("Keep this line.", (gcfg / "GEMINI.md").read_text(encoding="utf-8"))
        self.assertTrue((gcfg / "GEMINI.md.ark-backup").is_file())

        subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "uninstall.py"),
                "--mode",
                "global",
                "--config-dir",
                str(gcfg),
            ],
            check=True,
            capture_output=True,
        )
        after_hooks = json.loads((gcfg / "config" / "hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(list(after_hooks.keys()), ["my-custom-hook"])
        after_gemini = (gcfg / "GEMINI.md").read_text(encoding="utf-8")
        self.assertIn("Keep this line.", after_gemini)
        self.assertNotIn("antigravity-research-kit:start", after_gemini)
        self.assertFalse((gcfg / "config" / "antigravity-research-kit-hooks").exists())


if __name__ == "__main__":
    unittest.main()
