# 8 Small-Batch Manuscript Audit Checklists (<= 5 Rules Each)

Assign at most ONE batch (never more than 5 rules) to each parallel `research` subagent. Require exact file path, line/page number, verbatim quote, and concrete replacement for every finding.

## Batch 1: Readability and Grounding (5 Rules)

1. Can a cross-domain reader follow the Abstract and first two paragraphs of Introduction without looking up abbreviations?
2. Is every core mechanism traced through at least one concrete input example instead of staying purely symbolic?
3. Are there undefined abbreviations, invented jargon, bureaucratic phrasing, or empty transition sentences?
4. Are there zero-content framing or wrap-up paragraphs ("In summary, this section...")?
5. Are there excessive quotes, dense parentheticals, arbitrary bolding, or formulaic "not X, but Y" templates?

## Batch 2: Engineering Residue and Evidence Boundaries (4 Rules)

1. Do text, captions, tables, or appendices leak internal dev tags (`v2`, `Stage-2b++`, `iter_xxxxxx`), codenames, or local paths?
2. Are any `TODO`, `FIXME`, draft comments, or placeholder `XX%` values left behind?
3. Are recent field claims stated without verification in the manuscript or cited literature?
4. Do habitual hedging words (`may`, `might`, `could`, `potentially`, `arguably`) obscure missing evidence?

## Batch 3: Cross-Section Numeric and Table Consistency (5 Rules)

1. Do headline metrics, gains, and latencies match across Abstract, Introduction, Main Table, and Conclusion?
2. Are dataset sizes, train/val/test splits, and parameter counts consistent across all sections?
3. Are bold (best) and underline (second best) applied correctly (especially for lower-is-better `↓` metrics)?
4. Are tables free of vertical rules (`|`), using `booktabs` and uniform decimal precision per column?
5. Does prose claiming "significantly outperforms" omit metrics where the method ties or trails?

## Batch 4: Equations, Symbols, and Assumptions (5 Rules)

1. Is every symbol defined with physical meaning or shape on first use, with no symbol reused for two meanings?
2. Do textual subscripts use `\text{...}` and do displayed equations carry proper sentence punctuation?
3. Are implicit assumptions (fixed sampling rate, full rank, zero mean, i.i.d.) stated explicitly?
4. Are non-standard abbreviations expanded on first use, avoiding abbreviations for terms appearing <3 times?
5. Are signs, log bases, and normalization factors consistent between prose, loss definitions, and metrics?

## Batch 5: Figure Quality and Text-Figure Alignment (5 Rules)

1. Does every `\ref{fig:...}` or `\ref{tab:...}` mention state the key takeaway in one sentence?
2. Do figure fonts avoid Arial, Helvetica, and TeX Gyre Heros, keeping minimum size `>= 7pt` at print scale?
3. Are colors, markers, and line styles consistent for each method across figures?
4. Do subplots vary chart types and display sample-level distributions alongside aggregates?
5. Are rendered PNGs free of clipping, label overlap, legend occlusion, or contradictions with body prose?

## Batch 6: External Baselines and Experimental Rigor (5 Rules)

1. Do main tables compare head-to-head against at least 2 established external SOTA open-source baselines?
2. Were all baselines evaluated under identical splits and inference hyperparameters (no mismatched pasted scores)?
3. Is a single fixed random seed recorded alongside hardware, batch size, and inference budget?
4. Do ablations isolate real core contributions instead of comparing against crippled hyperparameters?
5. Are real-world OOD examples and representative failure analyses included alongside cherry-picked wins?

## Batch 7: Storyline and Section Transitions (4 Rules)

1. Is every contribution listed in Abstract supported by a dedicated method subsection and experimental table?
2. Do prior-work limitations in Introduction motivate the exact proposed design without detours?
3. Does `Related Work` compare mechanisms against recent key papers instead of listing papers by year?
4. Does Conclusion stop cleanly at solved questions, applicability boundaries, and real limitations?

## Batch 8: Citation Hygiene and Submission Compliance (4 Rules)

1. Parse all `.bib` entries with `bibtexparser` and verify authenticity, first author, year, and published venue online.
2. In double-blind versions, verify author names, affiliations, grants, repo URLs, local paths, and acknowledgements are stripped.
3. Confirm build logs show zero `Undefined` references/citations and zero `Overfull \hbox` > `10pt`.
4. Confirm experimental setups, hyperparameter tables, and code docs are sufficient for peer reproduction.
