---
name: paper-release-dissemination
description: >-
  Pre-submission checks, double-blind anonymization cleanup, arXiv source bundling, and open-source GitHub repository/data preparation standards. Use before submitting anonymized reviews, uploading to arXiv, or publishing code repositories.
---

# Paper Submission and Open-Source Release Checks

After the paper is written and experiments finish, the easiest mistakes hide in wrap-up details: accidentally leaking author names or local paths in a double-blind draft, shipping a broken arXiv bundle missing files, or publishing a GitHub repository looking like a messy internal scratch folder full of debug scripts. Clean and verify all three sections below before submitting, uploading to arXiv, or publishing code.

## 1. Double-Blind Anonymization Check (Mandatory Before Anonymized Review)

First check body and appendix text: confirm author names, Acknowledgements, grant numbers, institutional emails, and personal GitHub or homepage URLs are replaced with anonymous links or hidden macros. Rewrite identifying self-citations (such as "in our previous work [Smith et al.]") into objective third person ("Smith et al. showed...").

Next check source files, figures, and PDF metadata:

- Clear personal identifiers from PDF metadata `Author`, `Creator`, and `Producer` (set `\hypersetup{pdfauthor={}, pdftitle={...}}` in LaTeX).
- Strip every local absolute path (such as `/Users/...`, `/home/...`, `/mnt/...`) and internal team codename from `.tex`, `Makefile`, image metadata (EXIF and PDF metadata), and anonymous supplementary archives.
- After cleanup, recompile the anonymized bundle from scratch in a clean directory, verify page count strictly matches venue limits, and verify zero missing references in the build log.

## 2. arXiv Source Bundle Cleanup

Delete every `% TODO`, internal discussion comment, and unused old image (`unused_*.pdf`, `draft_*.png`) from the bundle folder to shrink size and avoid exposing draft notes.

Include the precompiled `.bbl` file in the tarball so arXiv servers do not trip re-running BibTeX. Extract `arxiv_bundle.tar.gz` into a completely empty directory and compile it for real with `texlive` or `tectonic` to confirm zero missing images, fonts, or undefined references.

Keep bilingual side-by-side reading PDFs strictly on your local Desktop or showcase page; never bundle them inside the arXiv tarball.

## 3. GitHub Open-Source Repository Preparation

An open-source repository should look like a standard, crisp paper repo, not a dump of internal experiment report tables, `v2`-style internal dev tags, self-check log directories, or debug scripts. When releasing an author reproduction, state plainly in `README.md` the full scope from training to evaluation.

Let `README.md` get a peer running the minimal inference example in under 3 minutes: clean install commands, weight download links, a single-line example input/output command, clear directory layout, and real sample audio/visual/interactive comparison outputs.

Strip internal cluster scheduling scripts (internal cluster paths, account names, intranet addresses, credential placeholder files), bulky checkpoints, and raw training logs completely, leaving only core model implementations, training entry configs, and official evaluation scripts. Before going public, run the inference and evaluation commands for real in a clean environment and verify terminal outputs before pushing.
