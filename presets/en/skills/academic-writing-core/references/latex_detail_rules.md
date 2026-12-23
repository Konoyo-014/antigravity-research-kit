# LaTeX Detail Rules for Research Papers

After finishing a draft or modifying `.tex`, check every item across these four groups:

## Expression Tightness and Precision

Strip extra filler words and roundabout phrasing: write `because` instead of `due to the fact that`, and delete empty phrases such as `it is worth noting that`, `we can observe that`, and `as shown in Table X, we can see that`.

Claim breadth depends strictly on what experimental tables support. Before writing "significantly outperforms all baselines" or "universally effective", check whether every dataset and metric truly leads; if it leads only on some metrics, state plainly under which conditions it leads and on which metrics it ties.

Strictly separate correlation from causation. Keep ablations distinct from correlational analyses; without a strict intervention experiment, never write a correlation as a causal mechanism.

## Symbols, Equations, and Terminology Consistency

Use only one spelling and one symbol for the same physical quantity, hyperparameter, or module name across the whole paper (body, figures, tables, and appendices); never swap words merely to avoid repetition.

Expand non-standard abbreviations on first use. Write concepts appearing only once or twice in full; introduce an abbreviation only when used repeatedly three or more times.

Use `\text{...}` for textual subscripts inside inline and displayed equations to distinguish them from math variables, and follow normal English sentence punctuation (comma or period) at the end of displayed equations.

## Figures, Tables, and Layout Discipline

Every time the body cites `\ref{fig:...}` or `\ref{tab:...}`, do not stop at "see Figure 2"; state in one sentence upfront the core conclusion the reader should draw from that figure or table.

Format all tables with `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) and zero vertical rules. Shade the core proposed method row lightly with `\rowcolor`, bold the best score, underline the second best, and state metric direction (`↑` or `↓`) and units in headers.

Never hard-code figure/table numbers or leave bare links; use `\ref`, `\cref`, and `\eqref` for all cross-references. Leave zero uncleaned `TODO` or `FIXME` draft comments in body text or footnotes.

## Fonts, Citations, and Compilation Hygiene

Check the build log for zero `Undefined reference`, zero `Undefined citation`, and zero severe `Overfull \hbox` wider than `10pt` (fix hyphenation or table width when present).

Use LaTeX quotes `` ``...'' ``, em-dashes `---`, en-dashes `--` for numeric ranges, and `\times` for multiplication instead of the letter `x`.
