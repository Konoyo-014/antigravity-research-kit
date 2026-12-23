---
name: deep-literature-survey
description: >-
  Conduct deep, causal literature surveys for a research area. Use when starting a new topic, reading core papers end-to-end, verifying state-of-the-art baselines from the last two years, analyzing timeline evolution, or grounding Related Work. Prioritizes model sizes, data scale, core mechanisms, and real limitations over flat paper lists.
---

# Deep Literature Survey

Avoid flat "A proposed X, B proposed Y, C proposed Z" summaries and avoid relying on abstracts alone. Reconstruct the causal trajectory of the field: how researchers initially framed the problem, what bottleneck stalled progress, which concrete changes unlocked the next step, where external SOTA stands today, and which real problems remain unsolved.

## How to Search and Read

Check the current real date before searching. Focus on landmark works, oral/spotlight papers, and accepted baselines from the past two years. Organize notes around the evolution of the underlying technical problem rather than by author or calendar list.

When given an arXiv link or a specific paper, read the full text (ar5iv HTML, LaTeX source, or PDF) including appendices, equations, tables, and hyperparameters. Compare it head-to-head against 3 to 5 direct competitors. Keep irrelevant search hits out of the final report.

For every core paper, verify five facts directly from the original tables, appendix, or official code repository (mark unavailable items explicitly instead of guessing):

1. Parameter count, backbone architecture, and core mechanism change.
2. Dataset names, effective duration or sample count, source mixture, and filtering strategy.
3. Actual compute budget (GPU count, hardware type, wall-clock duration) and inference latency.
4. Official benchmark names, evaluation protocol, and raw scores.
5. Stated limitations and weaknesses visible directly in tables or failure examples.

## Output Format

Explain each influential mechanism by walking one concrete input sample end-to-end and showing what changes at each step. Write the survey—with verifiable arXiv IDs, venue/year, and code or weight links—to `work/survey.md` (or the requested path) following [survey_template.md](references/survey_template.md).

Before delivering, check three things: whether any competing SOTA paper from the past 12 months is missing; whether every dataset size, parameter count, and score in the table was verified directly from its source; and whether three plain paragraphs let a reader from another field grasp the real turning points of the past three years.
