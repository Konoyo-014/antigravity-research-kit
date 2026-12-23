# `research-taste-ideation` Independent Seminar Prompt Templates

When using `independent-review-panel` to spawn parallel isolated `research` subagents (or calling optional `scripts/panel_review.py --mode council`), copy the matching template below into `work/panel_prompts/*.md` and attach the latest verified literature data-scale and training-recipe summary.

---

## Template 1: High-Level Direction Exploration and Entry Point (Early Scoping)

```markdown
We are exploring [fill in the concrete research direction, for example: self-looping joint optimization of audio generation and understanding / unified token-level spatial object modeling / RL post-training for continuous audiovisual agents]. The attached context summarizes actual data scale, base models, and training recipes of the latest frontier works up to today.

From high-level research taste, answer these four questions independently:

1. What is the single core unsolved bottleneck in existing work? Distinguish between "prior works touched a related title but remained overly restricted, awkwardly stitched, or under-scaled" and "problems genuinely solved completely", and point out the single general scientific problem most worth tackling head-on.
2. Propose 1 to 2 minimal core mechanisms suited to scaling or sustainable multi-round iterative improvement. Specify concretely: what the input/output representation is, where the training supervision or incentive signal comes from, and why the mechanism grows stronger when data and compute scale up tenfold.
3. Grounded in real literature recipes, estimate roughly what level of base-model capability, total data volume and mixture, training stages, and step horizons are needed for this mechanism to genuinely pay off. For multi-round self-improvement, how do you prevent degradation or collapse across rounds?
4. Strict self-check and exclusions: never propose stitched patchwork designs like "counterfactual regularization", "mutual-information dissipation", or "complex gated routing"; never stuff special-case modules into the architecture just to accommodate narrow edge scenarios. Write throughout in plain, natural language a cross-domain researcher understands on the first reading, anchored in a concrete sample.
```

---

## Template 2: Proposal Simplification (Anti-Over-Engineering) and Scaling Audit (Drafting Stage)

```markdown
Independently audit the attached research proposal draft and frontier literature recipe table. Our goal is a simple, general scheme that scales with data and compute (or improves steadily across multiple rounds), avoiding petty over-engineering.

Answer these four questions directly:

1. Simplification: which modules, loss terms, sampling controls, or front-end preprocessing steps in the current design are overly fussy over-engineering? Which specific scenario considerations (such as particular attributes, edge conditions, or fine-grained sample categories) actually belong in evaluation benchmarks and mechanistic diagnostics instead of model and training design? If stripped down to the bare minimum, what should the core trunk mechanism look like?
2. Generality and scaling potential: do the current representation interface, sampling method (for example whether clean uniform sampling is better), and objective behave cleanly at huge data scale or across multiple rounds? Do any hand-forced hard splits or strong priors cap the model's ceiling once scaled up?
3. Data and training recipe fit: compared against real data volumes and training recipes of the latest peer works, do the planned data composition, base-model choice, and training horizon have glaring gaps or distribution skew? What single real degradation mode is most likely during large-scale or multi-round training (for example shortcut learning, mode collapse, reward hacking), and what simplest direct measure guards against it without stacking patch modules?
4. Clarity check: does the proposal contain unreadable invented concepts, opaque packaging, or logical jumps? How would you explain this method in one paragraph plus one concrete input-output example so a peer with zero subfield background grasps it immediately?
```

---

## Template 3: Early Experimental Phenomena and Training Recipe Diagnosis (Preventing False Kills)

```markdown
The attached material contains our core research hypothesis, frontier literature data and training-recipe reference table, plus the concrete settings, real inspected raw samples, and metric curves of our early experiments. We want to diagnose flat or negative early results rigorously: neither burning compute blindly on a dead end nor killing a high-ceiling good idea too early because scale or recipe fell short.

Analyze independently and answer these four questions:

1. Scale threshold and recipe mismatch check: compared with working scales of peer frontier works, does the current experiment have a gap holding it below the activation threshold—in base-model initial capability (such as `pass@k` coverage), data size and cleanliness, hyperparameters (learning rate, warmup, temperature), or total training steps?
2. Evaluation metrics and hidden signals: could current evaluation metrics suffer from discrete-jump lag? Judging from continuous loss curves, log-likelihood, reward distributions, or concrete generated samples, is there already positive internal learning signal, or are silent bugs and data shortcuts happening?
3. Single highest-information diagnostic experiment next: to separate "giving it full scale and the right recipe makes it work" from "the core mechanism itself cannot work", which single diagnostic experiment should run first (for example Oracle upper-bound test, longer training horizon, standalone learning-rate sweep, or checking continuous loss-slope across 2 to 3 increasing budgets)?
4. Go/no-go criterion: state explicitly what quantitative result justifies scaling up decisively versus what result proves the core mechanism genuinely has a flaw and requires switching direction. Write in plain direct prose with zero compromise suggestions that bolt on peripheral patch modules.
```
