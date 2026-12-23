---
name: plain-research-report
description: >-
  Write clear, cognitive-offloading research progress reports, experiment summaries, design notes, and non-paper updates. Lead with conclusions and concrete examples before engineering status and verifiable file links. Keep answers to simple questions brief and direct.
---

# Plain Research Progress Reports

When reporting progress, weekly updates, or experiment summaries, offload cognitive burden so a reader who did not follow every step grasps what was learned, how it compares against baselines, and what remains open.

For a quick question or short status check, reply in a few direct, rigorous lines. For a full progress report, structure it into three parts below without an empty framing intro or wrap-up summary.

## 1. Lead with Scientific Conclusions

State three things upfront: what hypothesis was tested, what the evidence supports, and what to do next. Use concrete subjects and verbs: which model, on which public benchmark, compared against which external baseline under identical settings, moving which metric from X to Y. Present the current best design cleanly without abandoned-version changelogs.

Use clean Markdown tables for multi-experiment comparisons and summarize only the top findings in prose. Never leak internal dev tags (`v2`, `Stage-2b++`, `iter_xxxxxx`).

## 2. Walk Through Real Examples

Whenever outputs involve model generation, error analysis, perception, long context, or tool use, trace 1–3 real examples end-to-end: sample ID, raw input, key intermediate step, baseline output, current output, and why it succeeded or failed. Include 1–2 unresolved failure cases alongside wins.

For audio, video, or interactive UI results, package real inputs and comparison outputs into a self-contained HTML page under `work/` or Desktop (never `/tmp`) so the reader can inspect them directly.

## 3. Accurate Status and Verifiable Links

Label every item as `Planned`, `Executed`, or `Verified`. Report an overall completion percentage grounded in verified vs remaining effort and explain the basis. Attach clickable `file://` links for key numbers, plots, and conclusions. Call out external blockers or real forks clearly with parallel options. See [non_paper_genres.md](references/non_paper_genres.md) for non-paper formats.
