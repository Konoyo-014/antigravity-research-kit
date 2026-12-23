---
name: independent-review-panel
description: >-
  Run independent technical reviews and strictly isolated blind peer reviews inside a single Antigravity using parallel fresh-context research subagents with mandatory search_web checks, plus optional external OpenAI-compatible multi-model review via scripts/panel_review.py.
---

# Independent Review Panel and Blind Review

For high-stakes research topics, architecture forks, or pre-submission simulated peer review, avoid relying on a single conversation context. Spawn 3–4 isolated, fresh-context `research` subagents inside Antigravity so none of them sees the others' verdicts.

## Default Single-Antigravity Panel

| Seat | Role | Primary Focus |
| :--- | :--- | :--- |
| 1 | Domain Expert Reviewer | Scientific problem, novelty, fair comparisons, claim validity |
| 2 | Math & Engineering Auditor | Derivations, assumptions, edge cases, reproducibility |
| 3 | Cross-Domain Reader | Motivation, storyline, readability, conceptual cost |
| 4 | Academic Editor | Section flow, figure standards, terminology consistency, conciseness |

Launch them in parallel with `invoke_subagent(TypeName="research", Role=..., Prompt=...)`. Each runs in a separate context with zero visibility into the main session or sibling reviewers.

## Three Isolation Rules for Blind Review

`blind_review_guard.py` automatically enforces these rules on blind-review calls:

1. Pass only the path to a clean compiled PDF (comments, internal version tags, and local paths stripped). Never mention revision history (`v2`, `iter_`), `previous draft`, `we fixed`, `work/SPEC.md`, or `work/HANDOFF.md`.
2. Require every reviewer to run `search_web` for contemporaneous literature up to the current date instead of judging novelty from memory.
3. Mark any critique lacking verifiable PDF location or search source as unsubstantiated before acting on it.

## Optional: External Multi-Model Endpoint Runner

To cross-check across multiple external model families, create a JSON config listing OpenAI-compatible endpoints (`name`, `model`, `api_base`, `api_key_env`) and run `scripts/panel_review.py`:

```bash
# Isolated blind review of a clean PDF (rejects --context automatically)
python3 scripts/panel_review.py \
  --mode blind-review \
  --config path/to/panel_models.json \
  --pdf work/clean_submission.pdf \
  --prompt "Review as a top-venue reviewer: score, strengths, P0 flaws, P1 improvements, top 3 fixes." \
  --out-dir work/review/panel_blind

# Independent design review
python3 scripts/panel_review.py \
  --mode council \
  --config path/to/panel_models.json \
  --input work/PROPOSAL.md \
  --out-dir work/review/panel_proposal
```

Collect every reviewer's raw output first, separate consensus issues from minority objections, and evaluate each suggestion independently (`accept`, `partial accept`, `clarify`, `reject`).
