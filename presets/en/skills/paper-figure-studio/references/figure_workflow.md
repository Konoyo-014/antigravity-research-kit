# Figure Check and Comparison Sheet CLI

The installer copies `figcheck.py` and `sheet.py` into this skill's `scripts/` directory. Both scripts import `pymupdf` (`fitz`), and `sheet.py` also imports `pillow` (`PIL`).

```bash
# Install optional dependencies
pip install pymupdf pillow

# 1. Check typography, stroke widths, clipping, and text overlap
python3 scripts/figcheck.py work/figures/fig1/candidate_a/figure.pdf
python3 scripts/figcheck.py work/figures/fig1/candidate_a/figure.pdf --json

# 2. Render a vector PDF page to a 3x PNG
python3 scripts/sheet.py render work/figures/fig1/candidate_a/figure.pdf work/figures/fig1/candidate_a/figure.png --scale 3.0

# 3. Compose a labeled candidate grid (accepts PDF or PNG inputs)
python3 scripts/sheet.py grid work/figures/fig1/sheet.png \
  A=work/figures/fig1/candidate_a/figure.pdf \
  B=work/figures/fig1/candidate_b/figure.pdf \
  C=work/figures/fig1/candidate_c/figure.pdf \
  D=work/figures/fig1/candidate_d/figure.pdf \
  --cols 2

# 4. Compose a before/after refinement comparison
python3 scripts/sheet.py compare work/figures/fig1/before-after.png \
  work/figures/fig1/candidate_a/figure.pdf \
  work/figures/fig1/final/figure.pdf \
  --labels Before After
```

## Deliverables Checklist

- Standalone vector `.pdf` exported at target physical column width.
- 3x PNG render and reproducible source (`.py` or `.html`).
- Passing `figcheck.py` run (exit code `0`) and two independent visual inspection notes.
