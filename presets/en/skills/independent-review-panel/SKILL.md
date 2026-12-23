---
name: independent-review-panel
description: >-
  Run strictly isolated parallel independent panel reviews and blind peer reviews inside a single Antigravity (3 to 4 fresh-context research subagents with mandatory search_web checks), plus optional external OpenAI-compatible multi-model review via scripts/panel_review.py. Use for topic selection verdicts, design forks, and isolated manuscript/experiment/code blind reviews.
---

# Independent Review Panel and Isolated Blind Review

When facing an important topic choice, technical design fork, or simulated peer review before submission, do not rely solely on one conversation context. Inside a single Antigravity, launch 3 to 4 parallel `invoke_subagent(TypeName="research")` reviewers in completely isolated fresh contexts so none sees the others' verdicts; if you configured external OpenAI-compatible model endpoints, you may also run `scripts/panel_review.py` for concurrent cross-model reviews, saving every raw review file and summary table in the working directory.

## Default Seats and Focus Areas

| Seat | Role | Primary Focus |
| :--- | :--- | :--- |
| 1 | Domain Expert Reviewer | Overall verdict, whether experiments hold up, core value assessment |
| 2 | Math & Engineering Auditor | Algorithmic rigor, derivations, code details, boundary conditions |
| 3 | Cross-Domain Reader Reviewer | Cross-field narrative clarity, motivation, language checks |
| 4 | Academic Editor Reviewer | Argumentative rigor, section transitions, experimental design soundness |

## Blind-Review Isolation Rules

Whenever you launch a blind review, simulated peer review, or `--mode blind-review` evaluation, enforce all three rules below (`blind_review_guard.py` automatically blocks violations):

1. Pass only the clean compiled PDF with comments, internal version tags, and local paths stripped (in script mode, strictly via `--pdf`). Never write "this is our revised draft" or "we fixed issue X earlier", and never leak source code, revision history, changelogs, or author thoughts from the current conversation to subagents or external endpoints.
2. Require every reviewer to enable `search_web`. Reviewers must search contemporaneous literature up to the current real date; never judge novelty from stale training memory or treat newly published papers as nonexistent.
3. After reviews return, if a reviewer gives no verifiable search source or manuscript table/section locator for a claim, mark that item explicitly as lacking evidence instead of inventing support for it.

## Optional: External Multi-Model CLI Usage

To cross-check across multiple model families, prepare a JSON config listing OpenAI-compatible endpoints (`name`, `model`, `api_base`, `api_key_env`), then run:

```bash
# 1. Isolated blind review of a clean compiled PDF (automatically rejects --context)
python3 scripts/panel_review.py \
  --mode blind-review \
  --config path/to/panel_models.json \
  --pdf work/clean_submission.pdf \
  --prompt "Score and review as a top-venue reviewer: strengths, P0 fatal flaws, P1 must-fix gaps, and top 3 priority edits." \
  --out-dir work/review/panel_blind_review

# 2. Independent review of a proposal or code design (without biasing prompts)
python3 scripts/panel_review.py \
  --mode council \
  --config path/to/panel_models.json \
  --input work/PROPOSAL.md \
  --out-dir work/review/panel_proposal
```

After completion, confirm every raw review file in the output directory is fully written without timeout truncation, then list both consensus issues and sharp minority objections. Never smooth over dissenting views to fake unanimity, and never adopt every suggestion blindly; lay them out clearly for me first or evaluate each on research taste to accept or reject.
