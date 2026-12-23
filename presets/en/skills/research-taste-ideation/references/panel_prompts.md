# Independent Review Panel Prompts for Ideation

Copy the matching template when launching isolated `research` subagents via `independent-review-panel` (or external `panel_review.py`), attaching the verified literature data and training recipe table.

---

## Template 1: High-Level Direction and Core Mechanism (Early Exploration)

```markdown
We are exploring [research direction]. The attached context summarizes recent papers' actual data scale, base models, and training recipes.

Answer four questions independently in plain, direct prose:

1. What is the single most important unsolved bottleneck? Separate problems that prior work attempted only under narrow or small-scale settings from problems that are genuinely solved.
2. Propose 1 to 2 minimal mechanisms that scale with data/compute or improve across multiple iterative rounds. Specify the input/output representation, supervision or reward signal, and why 10x more data and compute strengthens the mechanism.
3. Grounded in recent recipes, estimate required base-model capability, data volume and mixture, training stages, and step horizon. For iterative loops, explain the simplest way to prevent collapse.
4. Do not propose patchwork auxiliary losses or edge-case branches. Walk through one concrete input-output example.
```

---

## Template 2: Simplification and Scaling Audit (Proposal Draft)

```markdown
Review the attached proposal draft and recent recipe table. Our goal is a minimal, general mechanism that scales cleanly.

Answer four questions directly:

1. Simplification: which modules, loss terms, sampling tricks, or front-end splits are over-engineered? Which sub-cases belong in evaluation and diagnostics instead of model training? What does the bare-bones core look like?
2. Scaling potential: will the representation, sampling (e.g., uniform sampling), and objective stay clean at 10x scale, or do hard-coded priors cap expressiveness?
3. Recipe fit: compare data volume, base model, and training horizon against recent literature. Name the most likely large-scale failure mode and the simplest guard against it.
4. Clarity: flag invented jargon or logical jumps, and rewrite the core idea as one plain paragraph plus one concrete input-output example.
```

---

## Template 3: Early Experiment Diagnosis (Avoiding False Negatives)

```markdown
The attached material includes our hypothesis, recent literature recipes, early experiment config, inspected raw samples, and learning curves.

Answer four questions independently:

1. Scale and recipe mismatch: compare base capability, data purity/size, hyperparameters, and training horizon against working literature recipes.
2. Hidden learning signals: could discrete metrics be lagging? Inspect continuous loss, log-likelihood, reward shifts, or generated samples for early progress versus silent bugs or shortcuts.
3. Highest-information diagnostic: propose the single best next check (e.g., Oracle upper-bound check, longer horizon, LR sweep, or 2–3 increasing compute points for scaling slope).
4. Stop/go criterion: state the exact quantitative outcome that justifies scaling up versus terminating the direction.
```
