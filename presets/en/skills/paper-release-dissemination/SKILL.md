---
name: paper-release-dissemination
description: >-
  Pre-submission checks for double-blind anonymization, clean arXiv source bundling, and open-source GitHub repository preparation. Use before submitting anonymized manuscripts, uploading to arXiv, or publishing code repositories.
---

# Submission, arXiv, and Open-Source Release Checks

Complete all three sections before submitting a paper, uploading an arXiv bundle, or making a code repository public.

## 1. Double-Blind Anonymization

1. Check body and appendix text: hide or replace author names, Acknowledgements, grant numbers, institutional emails, and personal GitHub/homepage URLs. Convert identifying self-citations ("in our previous work [Smith et al.]") to third person ("Smith et al. showed...").
2. Check metadata and paths: set `\hypersetup{pdfauthor={}, pdftitle={...}}` in LaTeX, clear image EXIF and PDF metadata, and remove all local absolute paths and internal codenames from `.tex`, `Makefile`, and supplementary files.
3. Recompile from scratch in a clean directory and verify page limits and zero missing references.

## 2. Clean arXiv Source Bundle

Remove `% TODO` notes, internal discussion comments, unused images, and local bilingual review drafts. Include the precompiled `.bbl` file. Extract the tarball into a fresh empty directory and compile cleanly with `texlive` or `tectonic` to confirm zero missing figures, fonts, or citations.

## 3. Public GitHub Repository Hygiene

Keep the public repository clean: exclude internal experiment tables, `v2`-style dev labels, debug log folders, internal cluster scripts, internal hostnames, credentials, checkpoints, and raw training logs.

Make `README.md` get a peer running a minimal example in under 3 minutes: installation commands, weight/data download links, a one-line example command, directory map, and real sample outputs. Test the clean setup once before pushing.
