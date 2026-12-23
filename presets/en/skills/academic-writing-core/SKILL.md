---
name: academic-writing-core
description: >-
  Use whenever the primary deliverable is natural-language prose for human readers: papers, reports, proposals, applications, emails, rebuttals, captions, slides, or documentation—covering drafting, rewriting, editing, translating, summarizing, and restructuring, plus LaTeX detail checks and bilingual review PDF export. Pure code or config tasks do not trigger it.
---

# Academic Writing Judgment

## Scope

Invoke this skill whenever producing or editing natural-language text intended for human readers. Map academic terms naturally to non-paper genres: map "main thread" to the core communication goal, "section function" to the job of that paragraph, and "reviewer" to the reader requesting revisions.

## Core Priority Order

Treat a paper first as communication between researchers, and second as a formatted artifact. Resolve trade-offs in this order:

1. Factual and evidentiary integrity
2. Research meaning and strength of claims
3. Accurate reader comprehension
4. Main thread and section function
5. Local requests from user or reviewers
6. Stylistic preference

## Write for Clear First-Pass Reading

Ask whether a reader with domain fundamentals—but without your internal history—can restate the paragraph's core point after one pass. If not, fix the communication before polishing style:

- Name who did what, what was compared, what was observed, and what conclusion follows.
- Prefer concrete subjects, active verbs, familiar syntax, and clear logical transitions.
- Lead with the problem, finding, or relationship before introducing detail.
- Use technical terms only when they sharpen precision, save repetition, or connect to existing literature; define non-standard terms on first use.
- Split sentences that pack multiple argumentative moves.
- Write for a smart, busy, skeptical peer without over-explaining basic domain knowledge.

For bloated academic prose, run a two-step rewrite: reduce the sentence to its plainest proposition, then restore only the terminology, conditions, and modality required to preserve meaning. For example, turn "X provides a potentially useful lens through which Y may be considered" into "X may help explain or assess Y", and replace undefined "representational congruence" with "similarity between representations".

## Pre-Draft Judgment

Before writing: (1) identify the task (drafting, meaning-preserving edit, restructuring, rebuttal, or explanation); (2) map the problem, contributions, evidence, reader background, and current claim strength; (3) separate body candidates (evidence, method, formal arguments) from informal supporting notes; (4) choose the minimal sufficient edit scale; and (5) label status accurately as `Planned`, `Executed`, or `Verified`.

## Eight Constraints

1. **Main thread governs local edits**: verify whether a local request strengthens the core argument or fills an evidence gap before adopting it.
2. **Proportional length**: match length to argumentative value; do not pad one-sentence points into paragraphs or compress real gaps into decorative phrases.
3. **Judgment over compliance**: classify suggestions as `accept`, `partial accept`, `clarify`, or `reject`.
4. **Direct claims and grouped boundaries**: cut habitual hedging (`may`, `might`, `could`, `potentially`, `arguably`, `it is worth noting`). Place real limitations affecting interpretation, generalization, or reproduction once where they belong.
5. **Plain precision**: strip decorative metaphors, empty quotes, stacked modifiers, noun chains, and wrap-up sentences. Write `use` instead of `utilization` and `similarity` instead of `congruence` unless formally defined.
6. **Accessible terminology**: reuse established concepts rather than coining one-off labels.
7. **Meaning invariants during editing**: never alter correlation vs causation, certainty/modality strength, quantifiers, scope, baselines, novelty strength, chronology, actors, or data sources. List substantive logical improvements separately.
8. **Section boundaries**: keep Introduction (problem, gap, contributions), Related Work (standalone or integrated into Introduction), Method (mechanism, assumptions, implementation), Results (evidence only), Discussion (interpretation and boundaries), and Conclusion (synthesized findings without new claims) focused on their jobs.

## Bilingual Drafting and LaTeX Hygiene

When producing bilingual papers, draft plain logic in one language first and translate sentence-by-sentence with matching claim strength. Keep abstracts crisp (innovation, method/benchmark, headline result). Keep body prose focused on key findings and essential numbers, moving granular numbers to tables or appendices. Never place internal version tags (`v2`, `Stage-2b++`, `iter_xxxxxx`), script names, or disk paths in paper text, captions, tables, or appendices.

Trace core mechanisms through one concrete input example from start to finish. After modifying `.tex` files, run the checks in [latex_detail_rules.md](references/latex_detail_rules.md). Verify every `\cite{}` against its `.bib` entry (real authors, year, published venue vs preprint). After major chapter drafts or restructures, export a clean PDF (and bilingual side-by-side PDF when applicable) to the Desktop or `work/exports/`.

## Rebuttals

Identify the core concern behind each reviewer comment and mark your decision (`accept`, `partial accept`, `clarify`, `reject`). State only verified changes in past tense; keep planned work in conditional or planned wording.

## Pre-Delivery Checklist

1. Does every addition serve the main thread and section function?
2. Is length proportional to argumentative value?
3. Are defensive disclaimers and empty summaries removed?
4. Can a reader grasp who did what, found what, and why it matters on one pass?
5. Are causality, modality, scope, quantifiers, baselines, and claim strength unchanged?
6. Are planned items kept strictly distinct from executed and verified work?
