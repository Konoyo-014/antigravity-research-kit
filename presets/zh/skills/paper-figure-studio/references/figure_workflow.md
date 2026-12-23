# 图表检查与拼图工具手册

安装器会将 `figcheck.py` 与 `sheet.py` 放到本技能的 `scripts/` 目录下。两个脚本直接导入 `pymupdf`（`fitz`），`sheet.py` 同时依赖 `pillow`（`PIL`）。

```bash
# 安装可选依赖
pip install pymupdf pillow

# 1. 程序几何与字体检查（默认 >=7pt 字号、>=0.4pt 线宽、禁用 Arial/Helvetica/TeXGyreHeros、检查裁切与文字重叠）
python3 scripts/figcheck.py work/figures/fig1/candidate_a/figure.pdf
python3 scripts/figcheck.py work/figures/fig1/candidate_a/figure.pdf --json

# 2. 将矢量 PDF 渲染为 3 倍分辨率 PNG
python3 scripts/sheet.py render work/figures/fig1/candidate_a/figure.pdf work/figures/fig1/candidate_a/figure.png --scale 3.0

# 3. 拼合多候选方案对比网格（可直接传入 PDF 或 PNG）
python3 scripts/sheet.py grid work/figures/fig1/sheet.png \
  A=work/figures/fig1/candidate_a/figure.pdf \
  B=work/figures/fig1/candidate_b/figure.pdf \
  C=work/figures/fig1/candidate_c/figure.pdf \
  D=work/figures/fig1/candidate_d/figure.pdf \
  --cols 2

# 4. 生成精修前后并排对比图
python3 scripts/sheet.py compare work/figures/fig1/before-after.png \
  work/figures/fig1/candidate_a/figure.pdf \
  work/figures/fig1/final/figure.pdf \
  --labels Before After
```

## 交付清单

- 独立矢量 `.pdf`（按最终排版物理尺寸导出）。
- 3 倍分辨率 `.png` 与配套生成源稿（`.py` 或 `.html`），方便改数字重渲染。
- `figcheck.py` 退出码为 `0` 的实测记录与双视角视觉审看结论。
