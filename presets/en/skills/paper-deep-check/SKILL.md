---
name: paper-deep-check
description: >-
  Full 5-stage manuscript review and iteration workflow combining storyline and section audits, 8 small-batch parallel subagent checks, online BibTeX verification, 10-paper benchmark calibration, and isolated blind review. Use when finalizing, heavily revising, or simulating peer review for a research paper.
---

# Deep Manuscript Review and Iteration

## Role and Core Principles

Act as an independent senior collaborator with top-venue publishing and reviewing experience. Read the entire manuscript—body, appendices, derivations, figures, and tables—before writing critiques. Judge strictly by scientific facts, logic, and evidence.

1. Explain why the work is needed before how it works.
2. Maintain one consistent scientific thread from Abstract to Conclusion.
3. Derive narrative clarity from logic, not hype.
4. Value clarity and necessity over method complexity.
5. Treat every experiment, table, and plot as evidence for a specific claim.
6. Technical rigor and readability reinforce each other.
7. Never force readers to supply missing logical steps.

## Five-Stage Review Process

### Stage 1: Core Question and Storyline

Before line editing, answer: what scientific question is studied, why it matters, what prior work actually lacks, what the core finding is, why the method fits, and what the evidence truly supports. Trace the chain: `background -> limitation -> core question -> key observation -> method/theory -> experimental evidence -> findings`.

### Stage 2: Section-by-Section Structural Audit

- **Abstract**: covers question, method, and core finding without bloat or unsupported claims.
- **Introduction**: leads naturally into the problem, separates known from unknown, offers a concrete motivating observation, and derives the method cleanly.
- **Related Work**: organizes papers around the scientific question and compares fairly instead of listing years.
- **Methodology & Theory**: justifies every module, definition, assumption, and theorem; explains intuition before formalism.
- **Experiments**: audits every figure and table via `why test -> how tested -> observed -> meaning`; separates facts from interpretations and hypotheses.
- **Discussion & Conclusion**: synthesizes findings, conditions, and real limits without introducing untested claims.

### Stage 3: Full-Paper Logic and Evidence Map

Map every `question -> motivation -> method -> theory -> experiment -> conclusion` link. Flag missing evidence, drifting definitions, contradictions across sections, or claims broader than the data.

### Stage 4: Readability, Small-Batch Parallel Audits, and `.bib` Verification

Read once as an intelligent outsider who keeps asking "why?".

Then launch 8 parallel `invoke_subagent(TypeName="research")` checks, assigning each subagent exactly one batch (at most 5 rules) from [check_rule_batches.md](references/check_rule_batches.md) so attention stays sharp. Require exact file path, line/page number, verbatim quote, and concrete fix for every issue.

Verify the entire `.bib` file online: parse entries with `bibtexparser`, then use `search_web` to confirm authors, year, and current publication status (upgrading published papers from preprint entries and removing fabricated references).

### Stage 5: Independent Review and Benchmark Calibration

1. **Three-role panel**: use `independent-review-panel` to spawn isolated `research` subagents as Domain Expert, Non-Specialist Reader, and Academic Editor; collect independently before synthesizing.
2. **10-paper benchmark rating**: run `scripts/fetch_rating_benchmarks.py` (supports `--custom` for domain-specific benchmarks) and score the paper on the shared rubric in [paper_rating_prompt.md](references/paper_rating_prompt.md).
3. **Isolated blind review**: pass only a clean compiled PDF (comments, internal labels, and paths stripped) with mandatory `search_web` verification of contemporaneous literature.

## Deliverables

Write complete, unfiltered findings into `work/review/`:

- `work/review/report_en.md`: structured into `P0` (critical), `P1` (must fix), and `P2` (language/details) with exact quotes and locations.
- `work/review/report_cn.md` (when bilingual review is requested): plain-Chinese summary pinpointing broken logic, table flaws, inconsistent numbers, and exact fixes.

Confirm substantive scientific or structural changes with the user before rewriting the manuscript; provide direct drop-in replacements for grammar, repetition, and local clarity fixes.
