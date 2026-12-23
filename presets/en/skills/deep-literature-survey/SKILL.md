---
name: deep-literature-survey
description: >-
  Conduct deep, causal literature surveys for a specified research direction. Use when starting a new topic, reading core papers end-to-end, verifying external SOTA from the last two years, analyzing timeline evolution, or clarifying the field trajectory before writing Related Work. Focuses on representative works, data scale, model size, core mechanism evolution, and real flaws rather than flat list-style summaries.
---

# Deep Literature Survey

When I ask you to survey a direction or read several papers carefully, I do not want a flat list saying "A proposed X, B proposed Y, C proposed Z", nor a second-hand impression scraped from abstracts. Lay out the research trajectory clearly: how people originally solved this problem, where they got stuck, who got around it and by what crucial change, how far the strongest recognized external SOTA has actually come today, and where the genuine unsolved problems still lie.

## How to Search and Read

Check the current real date first. Focus on representative papers from strong groups over the last two years, top-venue Oral and Spotlight papers, and widely recognized baselines instead of treating three-year-old baselines as the current state of the art. Follow the chronological evolution of the problem itself and explain causal links between steps instead of dumping a log ordered by year or author name.

If I hand you an arXiv link or a specific paper directly, do not draw conclusions from the abstract alone. Fetch the `ar5iv` HTML, arXiv LaTeX source, or PDF with `curl`, read the full text, appendix equations, experimental tables, and hyperparameter settings end-to-end, and then find 3 to 5 direct competitors for a head-to-head comparison. Remember the global rule: if I ask for core literature related to A and you turn up irrelevant papers B, C, and D that fail the requirement, leave B, C, and D in the search log and do not stuff them into the survey report.

For every truly important core paper, verify five groups of facts with your own eyes from the original tables, appendix, or official repository. If something cannot be found, write honestly that it cannot be found; do not estimate from memory or fabricate:

1. Parameter count, backbone architecture (for example DiT, Codec, Autoregressive LLM), and the core mechanism change.
2. Training dataset names, effective duration or sample count, source mixture ratios, and cleaning or filtering strategies.
3. Actual training compute (how many GPUs of what model, for how long) and inference latency (for example RTF or time to first token/packet).
4. Official public benchmark names, evaluation protocol (multiple choice, open generation, subjective rating, or objective metrics), and raw scores.
5. Limitations the paper itself admits, or real weaknesses visible directly in the experimental tables and examples.

## How to Organize the Output

When explaining the core mechanism of an important paper, do not just toss out abstract nouns; pick one concrete input example from start to finish and write down what the data actually turns into after passing through the key modules. Put the survey—together with verifiable arXiv IDs, venue and year, and code or weight repository links—into `work/survey.md` in the project directory or the document I specify, following the structure in [survey_template.md](references/survey_template.md).

Before sending it to me, check three things yourself: did you miss any direct head-to-head external SOTA competitor from the last 12 months; did you personally see every dataset size, parameter count, and score in the table inside the original paper or official repository; and if you read three plain paragraphs to a peer from another field, would they understand on the first pass where the real turning points of the last three years happened?
