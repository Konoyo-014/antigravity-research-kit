---
name: paper-figure-studio
description: >-
  Drawing, layout, and visual inspection workflow for research papers and technical presentations. Combines multi-candidate vector drawing ideas, typography and OKLab palette standards, and clean research page layout inside a single Antigravity, supporting interactive candidate picking and autonomous /goal mode with programmatic geometry checks and dual-perspective visual inspection.
---

# Research Figure Studio and Visual Inspection

I dread three things most in paper and presentation figures: first, dense tiny text and messy labels unreadable even when zoomed in; second, rough main architecture diagrams that omit the core innovation so outsiders cannot tell what we actually built; third, never rendering figures to inspect visually before submission, leading to text collisions, occlusion, clipping, or numbers disagreeing with the text after placement in two columns. This workflow adapts the multi-candidate vector drawing idea of [PaperDraw](https://github.com/xzx34/PaperDraw) (Apache 2.0) together with strict publication layout standards, running entirely inside a single Antigravity environment.

## Typography, Palette, and Layout Standards

Never use Arial, Helvetica, or TeX Gyre Heros for figure body text; default to `Lexend`, `Roboto Serif`, `Optima`, or `Avenir Heavy`. Calculated at final physical print size for single or double column, the smallest font inside any figure may never fall below `7pt` (keep annotations between `8pt` and `9pt`), and the thinnest line may never fall below `0.4pt`.

Keep colors restrained and layered using perceptually uniform `OKLab`-style palettes (2 to 3 primary contrast groups, muted low-saturation gray for helper gridlines); never slam garish pure RGB primaries together.

Never repeat the same bar or line chart mechanically across subplots of the same paper. Whenever data allows, combine box-and-strip plots, density bands with mean lines, error ribbons, or violin plots so readers see both aggregate statistical trends and raw sample-level distributions.

Never draw vertical rules in paper or report tables. Use subtle alternating row shading and `booktabs` horizontal rules, with inline micro-bars beside key metric columns so readers catch gaps at a glance without comparing decimal places digit by digit.

Before exporting a figure, set its physical dimensions to the real column width of the target venue (single column typically `3.25 in` to `3.45 in`, full double column typically `6.75 in` to `7.0 in`), exporting directly at real size rather than shrinking oversized plots with `\includegraphics[scale=...]` until text blurs. Keep labels concise, placing only words that genuinely aid reading; write plain captions stating what is plotted, which direction to read, and what core conclusion to draw. When an architecture diagram or illustration looks rough or needs elements crude vector code cannot draw cleanly, call the built-in `image-generator` subagent directly for clean artwork instead of hand-coding ugly `<svg>` paths.

## Two Drawing Modes Inside Single Antigravity

The bundled geometry-checking and grid scripts live in this skill's `scripts/` directory; full CLI usage and notes are in [figure_workflow.md](references/figure_workflow.md).

### Interactive Candidate Selection (Default for Key Main Figures)

When polishing an overview architecture diagram (Teaser or Pipeline) or core comparison plot, follow four steps:

1. Create `work/figures/<fig_name>/` in the project directory holding real data files or sketch requirements.
2. Launch 2 to 4 parallel `invoke_subagent(TypeName="self")` independent artists, each completing `generate -> render -> check -> fix` and outputting a standalone vector PDF (`candidate_a/figure.pdf`, `candidate_b/figure.pdf`, ...); delegate needed illustrations or transparent icons to the built-in `image-generator` subagent.
3. Combine candidates into `sheet.png` using `scripts/sheet.py grid`, inspect and share it with `read_file` or copy it to `~/Desktop` / `work/exports/` so I can pick.
4. After I choose a direction, run one focused refinement round, output `before-after.png` with `scripts/sheet.py compare`, and keep both the standalone vector PDF and 3x high-resolution PNG.

### Autonomous `/goal` Background Mode

When a long task advances autonomously without me watching live to pick candidates, follow four steps:

1. Render multiple candidate drafts in parallel and combine them into `sheet.png` with `scripts/sheet.py grid`.
2. Call an independent critic subagent (`invoke_subagent(TypeName="research")` or `self`) passing `sheet.png` via `read_file` to pick the best candidate on information clarity, type hierarchy, data fidelity, and zero occlusion, listing one concrete refinement checklist.
3. Execute that single refinement round and re-run programmatic geometry checks.
4. Save `sheet.png` and `before-after.png` to `work/figures/<fig_name>/` or `~/Desktop` so I can verify them at a glance when I return.

## Two Mandatory Checks Before Delivery

For every figure (including full compiled PDF pages), pass both checks below before handing it to me:

1. Programmatic geometry check: run `python3 scripts/figcheck.py <figure.pdf>` confirming exit code zero, zero text below `7pt`, zero strokes below `0.4pt`, zero text collisions or overlaps, zero clipping, and zero forbidden fonts.
2. Dual-perspective visual inspection: inspect the rendered 3x PNG directly in the main session with `read_file`, then have a second fresh-context independent subagent inspect the same PNG via `read_file`, verifying core innovations are drawn clearly, arrow directions match the prose, legends never cover data points, and two-column placement is never cramped. Fix issues and re-render before delivery.
