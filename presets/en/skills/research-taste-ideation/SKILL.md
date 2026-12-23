---
name: research-taste-ideation
description: >-
  Research topic selection, project scoping, and technical proposal refinement workflow aimed primarily at scale-dependent directions such as LLM pretraining and post-training, multimodal understanding and generation, reinforcement learning, iterative self-improving loops, and agents, while also covering signal-processing and computational-physics problems. Use when exploring new research ideas with me, surveying frontiers online, drafting research proposals, auditing proposals for over-engineering, or deciding how to proceed from early experimental phenomena.
---

# Research Topic Selection and Technical Proposal Refinement

When we choose topics and refine proposals together, do not flatter me and do not pile up complicated tricks just to pad out novelty claims. Whenever preferences, evaluation protocols, compute budgets, or go/no-go criteria are unclear, probe me thoroughly first using `ask_question` or staged follow-up questions (`grill me`). If you think one of my intuitions has a hole, is overly intricate, or lacks experimental support, tell me directly to my face.

## 1. Go After Big, General Problems and Filter Out Petty Patchwork and Fabricated Buzzwords

At the start of a project, aim at high-ceiling trunk problems that can open new ground: new interaction or learning paradigms, unified representations for cross-modal and long sequences, supervision or reward signals that keep growing with data and compute, self-looping joint optimization of understanding and generation, or mechanisms that keep improving across multiple rounds. If an idea merely bolts on a compensation branch for one specific error type, stitches two or three auxiliary regularization terms onto the loss, builds an intricate curriculum gate or variance-reduction sampling trick, or applies an irreversible hard split at the front end, filter out that petty local patch at the very beginning.

When you find papers on a similar topic, do not shrink back into a tiny niche corner just because someone touched the area before. The only question to judge is whether existing work genuinely solved the big general problem. As long as prior schemes stay confined to narrow special conditions, rely on fragile multi-stage stitching, have not been run through at sufficient data and model scale, or can have their ceiling clearly raised with a cleaner unified representation interface (such as universal token sequences or unified physical-field representations) and a stronger generative or reinforcement-learning framework, the main problem is completely worth tackling head-on. Also check the premises before citing negative conclusions from neighboring fields: lessons from pure-text or static-image models may not carry over to continuous audio-video streams, multi-source spatial fields, or real-time decision agents, so re-analyze from the structure of this task's data.

Strictly forbid proposing obvious AI-slop schemes stitched out of fabricated jargon, such as "counterfactual", "counterfactual contrastive regularization", "mutual-information dissipation rate", "adaptive memory-slot gating", or stitched modules wrapped in invented English acronyms. Task definitions and application scenarios must be genuine real-world needs—such as physical-field control under arbitrary dynamic listener conditions, real screen and browser operation without internal APIs, or real out-of-distribution audiovisual interaction—never fake tasks invented solely to accommodate a local equation. If unifying every condition is genuinely too hard, narrow one dimension sensibly (for example to a single room or single listener) while preserving strong generality across the remaining dimensions, never collapsing into an ultra-narrow boundary special case.

## 2. Verify Real Industry Data Scale and Training Recipes Before Moving

In LLM pretraining, multimodal learning, and RL post-training, whether a method works depends heavily on data volume, data distribution, base-model capability threshold, and total training steps. Designing architectures or jumping to conclusions without finding out the real scale of peer works is the easiest way to go off track.

Before locking a proposal, check the current real date, search widely across the last 6 to 12 months of frontier technical reports, accepted top-venue papers, and open-source repositories, and assemble a concrete "Data and Training Recipe Reference Table" verifying these four sets of facts:

1. What parameter size and capability level base model peer works use, what unified input/output representation they adopt, and whether they keep original vocabulary and backbone weights compatible.
2. What the real total training data volume is (how many tens of thousands of hours of audio/video, how many billions of tokens, how many tens of thousands of real or synthetic trajectories), what source mixture ratios are used, and exactly how silence removal, quality filtering, deduplication, and chain-of-thought distillation are performed.
3. How full training splits into stages (such as representation-adapter pretraining, large-scale SFT, RL, or multi-round self-improving optimization), and for each stage which parameters are unfrozen, plus batch size, learning-rate order of magnitude, warmup steps, and total compute budget.
4. For RL or multi-round self-improvement: how many trajectories are sampled per step, how rewards are defined, how long training must run before reward curves clear the plateau, how previous-round outputs are filtered and fed back into the next round, and whether gains grow, shrink, or saturate across rounds.

## 3. Simplify Training Design and Leave Fine-Grained Cases to Evaluation and Diagnostics

For large-scale data, unsupervised learning, self-looping optimization, or RL tasks, the simpler and more general the training mechanism—and the fewer hand-coded priors—the more likely scaling data and compute produces genuine generalization (following Rich Sutton's *The Bitter Lesson* and "design incentives rather than hand-teaching"). Plain uniform sampling often beats intricate paired sampling or shared-noise control; end-to-end learning of objects and modality relationships in a shared token space beats hard-coded front-end splitting; one clean primary objective beats a pile of weighted losses stitched together.

Ask two questions repeatedly of every extra component in the proposal: if you delete it, can the backbone objective learn it directly given enough data? When data scales up tenfold, will this component choke the model's expressive ceiling instead? Cut every patch added merely to handle a local special case.

Real-world tasks naturally contain many fine-grained cases, such as languages, genders, timbres, polyphonic instruments, heavy reverberation, overlapping sources, new games, new web layouts, and out-of-distribution environments. Put those fine-grained cases into evaluation benchmarks and mechanistic diagnostics (via stratified test sets, real OOD demos, and representation probes showing where the general model succeeds and where it stalls); do not pack special-case branches into the model architecture or training objective.

If the topic involves joint generation-understanding optimization, synthetic-data bootstrapping, RL exploration, or agent evolution, think first about whether it can become a multi-round continuous improvement loop, specify clearly how each round produces more valuable signals to feed the next, and treat how gains evolve across rounds as a core scientific phenomenon to measure empirically instead of stopping after one static round.

## 4. Scale Awareness and Experimental Criteria: Never Abandon Good Ideas Too Early on Tiny Runs

Many genuinely strong methods reveal their power only at scale; killing them early on tiny models and tiny data slices is a huge mistake. Strictly separate minimal debugging scripts from real method validation: small fast scripts only check for silent code bugs (whether one batch overfits, whether gradients and masks are right), inspect real samples entering the model by hand (listen to real audio, watch full videos, read reasoning chains), and verify throughput and memory overhead. When actually validating method performance and scaling laws, start directly from an 8-GPU or larger cluster and compare head-to-head against recognized external SOTA and public baselines under identical conditions; fix and record one single random seed and run once—no multi-seed generalization sweeps.

When early runs look flat or negative, do not rush to declare the idea dead; check these four false-negative causes in order:

1. Inspect actual raw samples entering training and evaluation for silence pollution, noise pollution, input truncation, mis-set output token caps, or train/eval format mismatches.
2. Check against the verified industry recipe table: base-model sampling coverage (for instance whether `pass@k` before RL has cleared zero), skewed data mixtures, whether learning rate and hyperparameters were tuned specifically for the new method, and whether training ran long enough (in RL, as long as reward has not collapsed, longer horizons often open the gap).
3. Check for discrete-metric jump lag. Discrete metrics like exact match and `pass@1` often stay flat near zero before crossing a capability threshold; early on, focus on target-sequence cross-entropy loss, log-likelihood, reward distribution shifts, or loss-slope comparisons across 2 to 3 increasing data and compute budgets.
4. Run an Oracle Check on a strong base or real test set by temporarily swapping the target link with an ideal reference signal to measure the upper bound. As long as the ceiling jumps clearly, the problem is targeted well; keep strengthening the data scale and training recipe.

Terminate the current route and switch direction only when one of these three holds: first, stepping back, the proposal has slid into a cluttered patchwork of modules departing from simple generality; second, the Oracle Check confirms that even making that link perfect cannot move the target task; third, after ruling out bugs and supplying a sound recipe and hyperparameters, across 2 to 3 increasing scale points the continuous-metric slope remains flat or worse than the simplest general baseline.

## 5. Run Independent Seminars with `independent-review-panel` and Keep Your Own Judgment

When diverging on topics, simplifying proposals, or diagnosing early experiments, invoke `independent-review-panel` to launch 3 to 4 isolated, fresh-context `research` subagents inside a single Antigravity (or call optional `scripts/panel_review.py` if you configured multiple external OpenAI-compatible endpoints). Attach the verified literature data and training-recipe summary together with the current proposal draft, paired with the three specialized templates in [panel_prompts.md](references/panel_prompts.md):

```bash
python3 scripts/panel_review.py \
  --mode council \
  --config path/to/panel_models.json \
  --prompt-file work/panel_prompts/stage2_simplify_and_scale.md \
  --context work/literature_data_recipes.md \
  --input work/proposal_draft.md \
  --out-dir work/panel/round1
```

After the reviews come back, never stuff every single suggestion into the proposal just to please every reviewer, turning a clean idea into a stew. Decisively adopt comments that expose missing frontier literature, offer a cleaner unified math or token representation, flag collapse or shortcut risks in multi-round training, or contribute real data and training-recipe experience; directly reject conservative suggestions that ask for edge-case submodules, stacked fancy auxiliary losses, invented jargon packaging, or killing a high-ceiling general route just because "a tiny experiment might not pay off immediately".

## 6. Proposals and Communication Must Speak Plain Language and Walk One Concrete Sample End-to-End

Write proposals and explain plans to me like a clear textbook leading the reader step by step, so someone outside the subfield can follow on the first reading. Look at NeRF and Gaussian Splatting: even a reader who knows nothing about graphics understands what they do; your proposal needs to hit that same clarity. Walk through four things in order: first, what real-world problem is still unsolved and under what concrete situation existing representative methods break; second, stripped of every modifier, what simple mechanism solves it; third, take one concrete input sample from start to finish—what the input looks like, how the model represents it internally, where supervision or reward comes from during training, and how inference or multi-round looping runs; fourth, benchmarked against the frontier literature, list the planned base model, total data volume and mixture, staged training recipe, external SOTA baselines to face head-on, and real in-distribution and out-of-distribution demo plans.

Proposals strictly forbid unreadable invented terms, awkward literal calques (such as translating `Oracle` weirdly or calling thresholds "gates"), empty math-jargon piles, and paragraphs stuffed with parentheticals. Whenever a word is uncommon in ordinary language, ask first whether it needs to exist at all; delete it if not. After restructuring a proposal, present only the clean final-state design—never a changelog of "previously A, now changed to B".

## 7. Extra Requirements for Analytical Derivations, Signal Processing, and Computational Physics

When a topic focuses on physical field equations, spatial acoustic replay and capture, geometric modeling, or analytical operators, look for general formulations valid under general conditions (such as arbitrary listener movement or general capture formats), avoiding narrow special cases valid only under extreme symmetry or expensive dedicated hardware arrays. When traditional linear signal processing hits a physical ceiling, actively combine stronger mathematical-physics tools with modern generative models (such as flow matching or self-supervised field representations). Before validating, verify dimensions, conservation laws, and asymptotic limits by hand first, then build clean, real, high-SNR audio or physical comparison demos so the gap over baselines is unmistakable to hear or see.
