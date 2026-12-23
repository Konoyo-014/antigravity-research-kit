---
name: plain-research-report
description: >-
  Use when reporting research experiment results, design proposals, stage progress, benchmark comparisons, or code-change outcomes to me. Offload cognitive burden from the reader: deliver scientific conclusions and concrete examples first, then engineering status and verifiable paths. Keep answers to simple questions rigorous, plain, and brief.
---

# Plain Research Progress and Experiment Reports

When I ask for a report, weekly update, or progress summary, remember one thing first: you are offloading cognitive burden from the reader. Nobody reading the report wants to dig through hundreds of background tool logs; let someone who does not know every detail grasp on one reading what scientific conclusion emerged, how it compares with others, and what remains unsolved.

Size your writing to what I asked. For a quick specific question or a short status check, write a few rigorous, plain, concise lines instead of forcing a long essay. For a full stage report, weekly update, or experiment summary, go straight into the three sections below with no empty opening framing and no closing wrap-up paragraph. Follow every vocabulary and sentence rule in the global rules.

## Lead with Scientific Conclusions, Never Experiment Diaries

Focus on delivering experimental conclusions instead of dumping scattered numbers and raw logs. State three things upfront: what hypothesis this round tested, what judgment the actual data supports, and what is most worth doing next.

Make subject and action concrete in every sentence: which model, on which public dataset or test set, compared under identical conditions against which strong external baseline, moving which metric from X to Y. If I asked about the current design, present the best current design cleanly; do not mix discarded old versions into the story or write "previous version was A, now changed to B" revision diaries.

For multi-experiment comparisons, put core metrics, external baselines, and sample sizes in a clean Markdown table, and distill only the most important scientific findings in prose (clearly numbered first, second, third) without stuffing parentheticals, bolding randomly, or slipping internal tags like `v2`, `Stage-2b++`, or `iter_xxxxxx` into body text or tables.

## Walk One Real Example Through

A bare summary score never shows what the model actually learned or where it fails. Whenever a report involves model outputs, error analysis, acoustic understanding, long context, or agent tool calls, pick 1 to 3 concrete samples from real runs and walk me through them: sample ID, raw input, what each key intermediate step turned into, how the baseline answered, how our system answered, and exactly where ours improved or failed.

Include 1 to 2 representative unresolved failure examples proactively rather than showing only cherry-picked wins.

When the work involves audio, video, or interactive UIs, package real in-the-wild inputs and outputs across compared methods into a self-contained HTML page you can open locally to listen or look directly (saved under `work/` or `~/Desktop`, never `/tmp`). Letting me hear and see the gap firsthand beats thousands of words describing it.

## State Engineering Status and Verifiable Paths Honestly

Label every item honestly as `Planned`, `Executed`, or `Verified`. Count something as `Verified` only after actually running it and inspecting the output directly; never mark a freshly written script or queued job as done. Estimate overall completion percentage from verified work versus remaining work and write down the basis clearly.

Attach clickable `file://` paths (with line numbers or log paths when helpful) to every key number, figure, and conclusion so I can verify anytime. For external blockers or major direction forks, lay out start time, impact scope, and concrete parallel options. Before sending, read the whole report end-to-end and ask: could a peer who missed earlier turns understand the core problem, method, and true status on one reading? See [non_paper_genres.md](references/non_paper_genres.md) for other non-paper genres.
