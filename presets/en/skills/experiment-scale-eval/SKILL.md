---
name: experiment-scale-eval
description: >-
  Design rigorous research experiments with external SOTA comparisons, multi-GPU cluster training, CPU/0-GPU evaluation, 10x-100x end-to-end speedups, and productive queue-time work. Use when planning experiments, editing training/eval scripts, launching cluster jobs, or profiling bottlenecks.
---

# Scaled Experiments and Efficient Evaluation

Avoid two common traps: building comparison tables solely out of internal ablations, and drawing conclusions from toy single-GPU slices.

## External Baselines and Random Seeds

Every main experiment and core ablation must compare head-to-head against at least 2 established external SOTA or public reference baselines using the exact same data splits, inference settings, and evaluation scripts. Never paste stale scores from incompatible splits as head-to-head comparisons. Internal ablations explain component choices; they never replace external baselines.

Set and log the exact random seed used (for example `seed: 42`) and execute one complete run. Do not conduct multi-seed generalization sweeps or repeat runs with different seeds for statistical comparison.

## Multi-GPU Training vs CPU/0-GPU Evaluation

When validating training effectiveness, convergence, or scaling laws, run realistic multi-GPU configurations (8 GPUs or more when available) instead of toy single-GPU slices. Many methods only show real behavior at scale.

Put preprocessing, metric scoring, inference evaluation, table generation, and plotting on CPU, 0-GPU containers, or local machines so training GPUs never sit idle.

## 10x–100x Speedups and Real-World Demos

When optimizing kernels, signal processing pipelines, decoding, or inference, aim for genuine 10x–100x end-to-end speedups (vectorization, fusion, streaming caches, KV reuse, C++/CUDA/Triton hot paths) instead of 10% tweaks. Measure wall-clock time, peak memory, and throughput on realistic workloads rather than tiny micro-benchmarks.

For generation, speech, vision, or agent systems, pair numeric tables with real-world, in-the-wild demos that a human can listen to, watch, or interact with directly.

## Pre-Submission Smoke Test and Queue-Time Work

Before submitting expensive jobs, run a fast local syntax check and a <1-minute end-to-end data-loading smoke test. Manually inspect several real input samples so jobs never crash seconds after queueing due to typos or missing imports.

After submitting jobs and configuring `schedule`, use wait time productively: read recent papers, inspect previous failure cases line by line, clean dirty dataset samples, remove obsolete checkpoints, and write downstream evaluation and plotting scripts.
