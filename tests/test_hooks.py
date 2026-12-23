#!/usr/bin/env python3
"""Subprocess tests for all 6 Antigravity lifecycle hooks in zh and en."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
HOOKS_DIR = REPO_ROOT / "hooks"
TEST_WORK = REPO_ROOT / "work" / "test_hooks"


def run_hook(script: str, payload: dict, lang: str = "en", env_extra: dict | None = None) -> dict:
    env = os.environ.copy()
    env["AGY_HOOK_STATE_DIR"] = str(TEST_WORK / "state")
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        [sys.executable, str(HOOKS_DIR / script), "--lang", lang],
        input=json.dumps(payload, ensure_ascii=False),
        text=True,
        capture_output=True,
        env=env,
        check=True,
    )
    assert proc.stdout.strip(), f"Empty stdout from {script}: stderr={proc.stderr}"
    return json.loads(proc.stdout)


class TestHooks(unittest.TestCase):
    def setUp(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)
        TEST_WORK.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        if TEST_WORK.exists():
            shutil.rmtree(TEST_WORK)

    def test_hard_rules_guard(self) -> None:
        for lang in ("zh", "en"):
            # Dangerous git commands denied
            for cmd in (
                "git reset --hard HEAD~1",
                "ls && git checkout -- README.md",
                "FOO=1 git restore src/a.py",
                "git clean -fd",
            ):
                out = run_hook(
                    "hard_rules_guard.py",
                    {"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}},
                    lang=lang,
                )
                self.assertEqual(out["decision"], "deny", f"{lang} failed to block: {cmd}")
                self.assertTrue(out["reason"])

            # Safe git commands allowed
            for cmd in ("git status", "git diff", "git checkout -b feat/x", "git reset --soft HEAD~1", "git stash"):
                out = run_hook(
                    "hard_rules_guard.py",
                    {"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}},
                    lang=lang,
                )
                self.assertEqual(out["decision"], "allow", f"{lang} wrongly blocked: {cmd}")

            # /tmp blocked by default, allowed with AGY_ALLOW_TMP=1
            out = run_hook(
                "hard_rules_guard.py",
                {"toolCall": {"name": "run_command", "args": {"CommandLine": "ls /tmp/foo"}}},
                lang=lang,
            )
            self.assertEqual(out["decision"], "deny")
            out_override = run_hook(
                "hard_rules_guard.py",
                {"toolCall": {"name": "run_command", "args": {"CommandLine": "ls /tmp/foo"}}},
                lang=lang,
                env_extra={"AGY_ALLOW_TMP": "1"},
            )
            self.assertEqual(out_override["decision"], "allow")

    def test_schedule_guard(self) -> None:
        for lang in ("zh", "en"):
            ok_cron = run_hook(
                "schedule_guard.py",
                {
                    "toolCall": {
                        "name": "schedule",
                        "args": {"CronExpression": "*/15 * * * *", "MaxIterations": 24, "Prompt": "check"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(ok_cron["decision"], "allow")

            bad_tz = run_hook(
                "schedule_guard.py",
                {
                    "toolCall": {
                        "name": "schedule",
                        "args": {"CronExpression": "CRON_TZ=UTC */15 * * * *", "Prompt": "check"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(bad_tz["decision"], "deny")

            bad_both = run_hook(
                "schedule_guard.py",
                {
                    "toolCall": {
                        "name": "schedule",
                        "args": {"CronExpression": "*/5 * * * *", "DurationSeconds": 60, "Prompt": "check"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(bad_both["decision"], "deny")

            bad_bare_task = run_hook(
                "schedule_guard.py",
                {
                    "toolCall": {
                        "name": "schedule",
                        "args": {"DurationSeconds": 60, "TimerCondition": "task-3", "Prompt": "check"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(bad_bare_task["decision"], "deny")

            ok_timer = run_hook(
                "schedule_guard.py",
                {
                    "toolCall": {
                        "name": "schedule",
                        "args": {"DurationSeconds": 600, "TimerCondition": "never", "Prompt": "check"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(ok_timer["decision"], "allow")

    def test_blind_review_guard(self) -> None:
        for lang in ("zh", "en"):
            # Missing --pdf in blind-review command
            out_no_pdf = run_hook(
                "blind_review_guard.py",
                {
                    "toolCall": {
                        "name": "run_command",
                        "args": {"CommandLine": "python3 panel_review.py --mode blind-review --out-dir out"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(out_no_pdf["decision"], "deny")

            # Forbidden --context in blind-review command
            out_ctx = run_hook(
                "blind_review_guard.py",
                {
                    "toolCall": {
                        "name": "run_command",
                        "args": {
                            "CommandLine": "python3 panel_review.py --mode blind-review --pdf a.pdf --context notes.md --out-dir out"
                        },
                    }
                },
                lang=lang,
            )
            self.assertEqual(out_ctx["decision"], "deny")

            # Clean blind-review command allowed
            out_clean = run_hook(
                "blind_review_guard.py",
                {
                    "toolCall": {
                        "name": "run_command",
                        "args": {"CommandLine": "python3 panel_review.py --mode blind-review --pdf a.pdf --out-dir out"},
                    }
                },
                lang=lang,
            )
            self.assertEqual(out_clean["decision"], "allow")

            # Leaky subagent blind-review prompt denied
            out_sub = run_hook(
                "blind_review_guard.py",
                {
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {
                            "Role": "Blind Review Critic",
                            "Prompt": "Review this paper. In our previous draft v2_fix we fixed work/HANDOFF.md items.",
                        },
                    }
                },
                lang=lang,
            )
            self.assertEqual(out_sub["decision"], "deny")

            # Clean subagent blind-review prompt allowed
            out_sub_ok = run_hook(
                "blind_review_guard.py",
                {
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {
                            "Role": "Blind Review Critic",
                            "Prompt": "Review clean_submission.pdf objectively and check recent work via search_web.",
                        },
                    }
                },
                lang=lang,
            )
            self.assertEqual(out_sub_ok["decision"], "allow")

    def test_compact_recover(self) -> None:
        ws = TEST_WORK / "proj"
        (ws / "work").mkdir(parents=True)
        (ws / "AGENTS.md").write_text("# rules\n", encoding="utf-8")
        (ws / "work" / "SPEC.md").write_text("# spec\n", encoding="utf-8")
        (ws / "work" / "HANDOFF.md").write_text("主规范：[SPEC.md](./SPEC.md)\n", encoding="utf-8")
        transcript = TEST_WORK / "transcript.jsonl"
        transcript.write_text(json.dumps({"type": "CHECKPOINT", "step_index": 12}) + "\n", encoding="utf-8")

        for lang in ("zh", "en"):
            payload = {
                "conversationId": f"conv-{lang}",
                "transcriptPath": str(transcript),
                "workspacePaths": [str(ws)],
            }
            first = run_hook("compact_recover.py", payload, lang=lang)
            self.assertIn("injectSteps", first)
            msg = first["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("SPEC.md", msg)
            # Second invocation on the same checkpoint must deduplicate
            second = run_hook("compact_recover.py", payload, lang=lang)
            self.assertEqual(second, {})

    def test_session_route_hint(self) -> None:
        home = str(Path.home())
        for lang in ("zh", "en"):
            root_out = run_hook("session_route_hint.py", {"workspacePaths": [home]}, lang=lang)
            self.assertIn("injectSteps", root_out)
            proj_out = run_hook("session_route_hint.py", {"workspacePaths": [str(TEST_WORK / "proj")]}, lang=lang)
            self.assertEqual(proj_out, {})

    def test_quality_gate_layers(self) -> None:
        # 1. Phantom timer claim
        t_phantom = TEST_WORK / "t_phantom.jsonl"
        t_phantom.write_text(
            "\n".join(
                [
                    json.dumps({"type": "USER_INPUT", "step_index": 1, "content": "start job"}),
                    json.dumps(
                        {
                            "type": "PLANNER_RESPONSE",
                            "step_index": 2,
                            "content": "我已经设置定时巡检，稍后自动回来检查。",
                        }
                    ),
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        out = run_hook(
            "quality_gate.py",
            {
                "conversationId": "c1",
                "transcriptPath": str(t_phantom),
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": True,
                "continuationActive": False,
                "workspacePaths": [str(TEST_WORK)],
            },
            lang="zh",
        )
        self.assertEqual(out.get("decision"), "continue")

        # 2. Executor phase premature stop triggers enter_plan_mode reminder
        t_exec = TEST_WORK / "t_exec.jsonl"
        t_exec.write_text(
            "\n".join(
                [
                    json.dumps({"type": "USER_INPUT", "step_index": 1, "content": "/goal build everything"}),
                    json.dumps(
                        {
                            "type": "SYSTEM_MESSAGE",
                            "step_index": 2,
                            "content": "Plan mode is off: this turn runs on the execution model.",
                        }
                    ),
                    json.dumps(
                        {
                            "type": "PLANNER_RESPONSE",
                            "step_index": 3,
                            "tool_calls": [{"name": "write_file"}],
                        }
                    ),
                    json.dumps(
                        {
                            "type": "PLANNER_RESPONSE",
                            "step_index": 4,
                            "content": "Overall progress is 40%. Next step will run benchmarks.",
                        }
                    ),
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        out_exec = run_hook(
            "quality_gate.py",
            {
                "conversationId": "c2",
                "transcriptPath": str(t_exec),
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": True,
                "continuationActive": False,
                "workspacePaths": [str(TEST_WORK)],
            },
            lang="en",
        )
        self.assertEqual(out_exec.get("decision"), "continue")
        self.assertIn("enter_plan_mode", out_exec.get("reason", ""))

        # 3. Unchecked recent PDF blocks stop
        pdf_ws = TEST_WORK / "pdf_ws"
        pdf_ws.mkdir(parents=True)
        (pdf_ws / "paper.pdf").write_bytes(b"%PDF-1.4\n")
        t_pdf = TEST_WORK / "t_pdf.jsonl"
        t_pdf.write_text(
            "\n".join(
                [
                    json.dumps({"type": "USER_INPUT", "step_index": 1, "content": "compile pdf"}),
                    json.dumps({"type": "PLANNER_RESPONSE", "step_index": 2, "content": "Compiled."}),
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        out_pdf = run_hook(
            "quality_gate.py",
            {
                "conversationId": "c3",
                "transcriptPath": str(t_pdf),
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": True,
                "continuationActive": False,
                "workspacePaths": [str(pdf_ws)],
            },
            lang="en",
        )
        self.assertEqual(out_pdf.get("decision"), "continue")
        self.assertIn("paper.pdf", out_pdf.get("reason", ""))

        # 4. Unfinished /goal SPEC blocks stop, circuit breaker caps at 2
        goal_ws = TEST_WORK / "goal_ws"
        (goal_ws / "work").mkdir(parents=True)
        (goal_ws / "work" / "SPEC.md").write_text("- [ ] Finish step 2\n", encoding="utf-8")
        t_goal = TEST_WORK / "t_goal.jsonl"
        t_goal.write_text(
            "\n".join(
                [
                    json.dumps({"type": "USER_INPUT", "step_index": 1, "content": "/goal ship release"}),
                    json.dumps({"type": "PLANNER_RESPONSE", "step_index": 2, "content": "Done with step 1."}),
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        payload = {
            "conversationId": "c4",
            "transcriptPath": str(t_goal),
            "terminationReason": "NO_TOOL_CALL",
            "fullyIdle": True,
            "continuationActive": False,
            "workspacePaths": [str(goal_ws)],
        }
        self.assertEqual(run_hook("quality_gate.py", payload, lang="en").get("decision"), "continue")
        self.assertEqual(run_hook("quality_gate.py", payload, lang="en").get("decision"), "continue")
        self.assertEqual(run_hook("quality_gate.py", payload, lang="en"), {})


if __name__ == "__main__":
    unittest.main()
