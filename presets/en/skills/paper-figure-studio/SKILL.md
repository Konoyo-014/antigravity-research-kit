---
name: paper-figure-studio
description: >-
  Multi-candidate vector figure design, typography checks, and dual visual review for research papers and technical reports. Runs inside a single Antigravity environment using parallel subagents, built-in image-generator, scripts/figcheck.py, and scripts/sheet.py.
---

# Research Figure Studio and Visual QA

Avoid three failure modes in paper figures: tiny cluttered text, diagrams that omit the actual innovation, and uninspected figures that collide or clip after placement in a two-column page. This workflow adapts the multi-candidate approach popularized by [PaperDraw](https://github.com/xzx34/PaperDraw) (Apache 2.0) to run cleanly inside a single Antigravity environment.

## Typography, Palette, and Layout Standards

Avoid Arial, Helvetica, and TeX Gyre Heros in figure text; default to `Lexend`, `Roboto Serif`, `Optima`, or `Avenir Heavy`. At final physical print size, keep the smallest font `>= 7pt` (target `8pt`–`9pt` for annotations) and minimum stroke width `>= 0.4pt`.

Use restrained, perceptually uniform `OKLab`-style palettes (2–3 primary contrast groups plus muted grays for gridlines and context). Vary chart types across subplots; combine box/strip plots, density bands, error ribbons, or violin plots to show both aggregate trends and sample-level distributions.

Format tables with `booktabs`, subtle alternating row tints, optional inline micro-bars, and zero vertical rules.

Export figures directly at the target column width (typically `3.25–3.45 in` single-column, `6.75–7.0 in` double-column) instead of shrinking oversized plots with `\includegraphics[scale=...]`. Use the built-in `image-generator` subagent for clean illustrations or transparent icons rather than hand-coding crude `<svg>` paths.

## Single-Antigravity Multi-Candidate Workflow

See [figure_workflow.md](references/figure_workflow.md) for CLI commands.

### Interactive Selection Mode

1. Create `work/figures/<fig_name>/` with real data files and figure requirements.
2. Spawn 2–4 parallel `invoke_subagent(TypeName="self")` artists, each producing an independent HTML/SVG/matplotlib source and vector PDF (`candidate_a/figure.pdf`, `candidate_b/figure.pdf`, ...).
3. Run `scripts/sheet.py grid work/figures/<fig_name>/sheet.png A=candidate_a/figure.pdf B=candidate_b/figure.pdf ...`, display `sheet.png` via `read_file` (or copy to Desktop / `work/exports/`) for user selection.
4. Refine the selected candidate once, generate `before-after.png` with `scripts/sheet.py compare`, and keep both vector PDF and 3x PNG outputs.

### Autonomous `/goal` Mode

1. Generate multiple candidates and assemble `sheet.png`.
2. Launch an independent critic subagent (`invoke_subagent(TypeName="research")` or `self`) to inspect `sheet.png` with `read_file`, pick the strongest candidate on clarity, hierarchy, fidelity, and zero collisions, and list specific fixes.
3. Apply one refinement round and re-run geometry checks.
4. Save `sheet.png` and `before-after.png` in `work/figures/<fig_name>/` (or Desktop) for later verification.

## Two Mandatory Pre-Delivery Checks

1. Programmatic geometry check: run `python3 scripts/figcheck.py <figure.pdf>` and confirm exit code `0` (no forbidden fonts, no `< 7pt` text, no `< 0.4pt` strokes, zero clipping or text overlap).
2. Dual visual inspection: inspect the rendered 3x PNG in the main session with `read_file`, and have a second fresh-context subagent inspect the same PNG independently to check arrow directions, label collisions, legend occlusion, and factual alignment with prose.
