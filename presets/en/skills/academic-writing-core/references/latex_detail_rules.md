# LaTeX Detail Rules for Research Papers

Check these four groups after every draft or `.tex` edit:

## Conciseness and Precision

Cut filler phrases: write `because` instead of `due to the fact that`, and delete empty signposting such as `it is worth noting that`, `we can observe that`, and `as shown in Table X, we can see that`.

Match claim breadth strictly to experimental tables. Before claiming "outperforms all baselines" or "universally effective", verify every dataset and metric; otherwise state exactly where the method leads and where it ties or trails.

Separate correlation from causation. Without a controlled intervention, do not describe correlations as causal mechanisms.

## Symbols, Equations, and Terminology

Use one spelling and one symbol for each quantity, hyperparameter, or module across text, figures, tables, and appendices.

Expand non-standard abbreviations on first use. Introduce an abbreviation only when the concept appears at least three times; otherwise write the full phrase.

Use `\text{...}` for textual subscripts inside math mode and punctuate displayed equations as part of the surrounding English sentence.

## Figures, Tables, and Layout

When citing `\ref{fig:...}` or `\ref{tab:...}`, state in one sentence the main takeaway the reader should extract instead of writing only "see Figure 2".

Format tables with `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) and zero vertical rules. Highlight the proposed row with subtle `\rowcolor`, bold the best score, underline the second best, and label metric direction (`↑` / `↓`) and units in headers.

Never hard-code figure or table numbers or raw URLs; use `\ref`, `\cref`, and `\eqref`. Remove all `TODO` and `FIXME` draft notes.

## Typography, Citations, and Build Hygiene

Check build logs for zero `Undefined reference`, zero `Undefined citation`, and zero `Overfull \hbox` wider than `10pt`.

Use LaTeX quotes `` ``...'' ``, em-dashes `---`, en-dashes `--` for numeric ranges, and `\times` for multiplication instead of the letter `x`.
