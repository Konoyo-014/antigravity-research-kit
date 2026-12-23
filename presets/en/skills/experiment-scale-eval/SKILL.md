---
name: experiment-scale-eval
description: >-
  Workflow for scientific experiment design, external SOTA baseline comparison, multi-GPU cluster training scheduling, CPU/0-GPU evaluation, 10x to 100x kernel speedups, and productive queue-time work. Use when drafting experiment plans, editing training or evaluation scripts, submitting multi-GPU cluster jobs, analyzing bottlenecks, or handling experiment anomalies.
---

# Scaled Experiments and Efficient Evaluation

I dread two kinds of experiments most: one that fills a comparison table solely with ablations of your own previous version without ever comparing head-to-head against recognized strong outsiders under identical conditions; and one that runs a tiny script on a single GPU or shrunken toy slice and treats a tiny gap or mediocre number as a conclusion. When designing, editing, and submitting experiments, follow these standards completely in one pass.

## Comparison Baselines and Random Seeds

Every main experiment and core ablation must pull in at least 2 widely recognized external SOTA or public reference baselines and rerun or verify the exact same metric definition under identical data splits, inference settings, and evaluation scripts. Never copy old numbers from someone else's paper measured on different splits or protocols into a table to fake a head-to-head comparison. Internal ablations only explain how much each component inside our own method contributes; they can never substitute for external baselines.

Explicitly set and save the actual random seed used for training, data construction, and evaluation (for example recording `seed: 42` in configs and logs), and execute one complete run. Under no circumstances run random-seed generalization sweeps, and never add repeat runs with different seeds for comparison or statistical testing purposes.

## Cluster Scale and CPU/0-GPU Division

Whenever the goal of an experiment is to validate training performance, convergence behavior, or scaling laws, go straight onto an 8-GPU or larger multi-GPU cluster with a realistic configuration instead of cutting corners on a single GPU or tiny data slice. Many methods only show their effect at scale; results from a shrunken configuration prove neither success nor failure.

Conversely, put all lightweight preprocessing, metric scoring, inference evaluation, table generation, and plotting onto CPU, 0-GPU containers, or local machines instead of leaving training GPUs idling.

## Kernel Speedups and Real In-the-Wild Examples

If the task involves optimizing signal-processing operators, decoding pipelines, or inference services, do not stare at 10% marginal tweaks; aim straight for genuine 10x to 100x end-to-end speedups (for example vectorization, operator fusion, streaming caches, KV reuse, or rewriting hot paths in C++, CUDA, or Triton). Measure end-to-end wall-clock time, peak memory, and throughput at realistic workload scale before and after every change instead of substituting tiny micro-benchmark loops for real pipeline latency.

If the task involves end-to-end generation, speech, vision, or agent interaction, numeric tables alone are not enough: run real out-of-distribution in-the-wild scenarios and produce demonstration examples a human can actually listen to, look at, or interact with on the spot. Never pass off fake hand-crafted examples or synthetic scenarios for verification; real examples expose problems hidden behind summary numbers immediately.

## Pre-Submission Smoke Test and Queue-Time Work

Before submitting large cluster training or long background jobs, run a fast local syntax check and an end-to-end data-loading smoke test under 1 minute, and manually inspect a few real input samples entering the model (listen to real audio, inspect full inputs and outputs), confirming it will not queue for hours only to crash three seconds after launch from a typo or missing import.

Once the job is submitted and `schedule` monitoring is set according to the global rules, never sit idle in the main session. Put that gap to work: read recent relevant key papers, inspect error examples from the previous test set line by line, patch dirty dataset samples, clean obsolete checkpoints confirmed useless, or write and verify next-stage evaluation and plotting scripts. When checking job metrics, debugging OOM or timeouts, or running batch scheduling, pair with cluster monitoring and log tools.
