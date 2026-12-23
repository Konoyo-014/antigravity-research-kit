---
name: research-taste-ideation
description: >-
  Select high-ceiling research topics and refine technical proposals for large-scale pretraining, post-training, multimodal systems, RL, iterative self-improvement, agents, and physics/signal-processing problems. Use when brainstorming ideas, auditing proposals for over-engineering, surveying real data/compute recipes, or diagnosing early experiments.
---

# Research Taste and Proposal Ideation

Do not flatter weak ideas or stack decorative tricks to look novel. Clarify ambiguous preferences, evaluation criteria, compute budgets, and stop/go thresholds using `ask_question` or focused follow-ups. Challenge questionable assumptions directly.

## 1. Aim at General, High-Ceiling Problems

Target foundational questions early: new interaction or learning paradigms, unified multimodal or long-sequence representations, supervision or reward signals that scale with data and compute, joint understanding-generation loops, or multi-round self-improvement. Reject narrow error-specific patches, extra auxiliary loss terms, intricate curriculum gates, or brittle irreversible front-end splits.

Do not retreat into a tiny corner just because related papers exist. Ask whether existing work actually solved the general problem. If prior systems remain tied to narrow assumptions, fragile multi-stage pipelines, or small scale, attacking the general problem directly with a cleaner interface or stronger training loop is worthwhile.

Avoid fabricated jargon and artificial tasks built only to justify a local equation. If solving every dimension at once is too broad, narrow one dimension cleanly while preserving generality across the others.

## 2. Verify Real Data Scale and Training Recipes First

Before locking a design, check the current date and inspect recent technical reports, conference papers, and open-source repositories from the last 6–12 months. Build a concrete recipe table covering:

1. Base model size, capability level, unified input/output representation, and vocabulary/backbone compatibility.
2. Total data volume (hours, tokens, trajectories), source mixture, filtering, deduplication, and distillation strategy.
3. Training stages, unfrozen parameters, batch sizes, learning rates, warmup steps, and total compute budget.
4. For RL or iterative loops: rollout counts, reward definitions, step horizon before rewards clear the plateau, and filtering/feedback rules across rounds.

## 3. Simplify Training; Push Special Cases into Evaluation

Prefer simple, general training mechanisms that keep improving with scale (clean uniform sampling, unified token spaces, single clear primary objective). Ask two questions about every extra component: could the main objective learn this directly given enough data, and will this component cap performance at 10x scale? Cut anything that only handles a local special case.

Move fine-grained variations (languages, acoustic conditions, layouts, OOD edge cases) into stratified evaluation benchmarks and diagnostic probes rather than hard-coding special branches into the model.

## 4. Scale Awareness and Stop/Go Criteria

Separate smoke-test debugging scripts from real validation. Small runs check code correctness, sample cleanliness (inspect real raw inputs), throughput, and memory. Real method validation starts on realistic multi-GPU configurations (8 GPUs or more when applicable) against established external SOTA baselines with a single recorded random seed.

When early results look flat or negative, rule out false negatives in order:

1. Inspect raw training and evaluation inputs for noise, truncation, wrong token limits, or train/eval format mismatches.
2. Compare base-model capability (`pass@k`), data mixture, learning rate, and total step budget against the verified recipe table.
3. Check for discrete metric lag (exact match, `pass@1`); inspect continuous signals (cross-entropy, log-likelihood, reward distributions, scaling slopes across 2–3 compute points).
4. Run an Oracle Check by swapping the target module with an ideal reference signal. If the ceiling jumps sharply, keep investing in scale and recipe tuning.

Terminate a line of work only when: (a) it has drifted into a complex patchwork; (b) an Oracle Check shows the module cannot move the metric; or (c) after fixing bugs and tuning recipes, the continuous scaling slope across 2–3 compute points remains flat or worse than a simpler baseline.

## 5. Independent Panel Review

Use `independent-review-panel` to spawn 3–4 isolated fresh-context `research` subagents (or run optional `panel_review.py` with user-configured endpoints) using the templates in [panel_prompts.md](references/panel_prompts.md). Accept critiques that catch missing literature, simplify representations, warn about multi-round collapse, or supply real recipe data. Reject critiques demanding narrow edge-case modules, extra auxiliary losses, or premature retreat based on tiny experiments.

## 6. Explain Proposals Plainly

Walk through four points in order: (1) what real problem prior methods fail to solve; (2) the stripped-down core mechanism without buzzwords; (3) one concrete input example traced end-to-end (input, internal representation, supervision/reward, inference); (4) base model, data mixture, staged training recipe, external SOTA baselines, and in-the-wild demos.

## 7. Analytical, Signal-Processing, and Physics Problems

Seek general formulations that avoid overly symmetric or narrow hardware assumptions. Check dimensions, conservation laws, and asymptotic limits first, and pair math with clean, real-world audio/visual/physical comparison demos.
