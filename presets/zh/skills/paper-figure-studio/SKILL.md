---
name: paper-figure-studio
description: >-
  科研论文与技术汇报的多候选矢量出图、排版与视觉验收工作流。在单个 Antigravity 内通过并行子代理绘制多个候选方案，配合内置 image-generator、程序几何检查脚本 figcheck.py 与拼图脚本 sheet.py，完成双视角视觉审看。
---

# 科研图表制作与视觉检查

论文和汇报里的图表最怕三件事：满图密密麻麻的小字；方法主框图省略了核心创新点；图画完没渲染出来检查，放进双栏论文后碰字、遮挡、越界或者数字跟正文对不上。本工作流参考 [PaperDraw](https://github.com/xzx34/PaperDraw)（Apache 2.0）的多候选思路，完全在单个 Antigravity 环境内运行。

## 字体、配色与版面要求

图表正文字体避开 Arial、Helvetica 和 TeX Gyre Heros，默认统一使用 `Lexend`、`Roboto Serif`、`Optima` 或者 `Avenir Heavy`。按最终双栏或者单栏排版的实际物理尺寸计算，图里最小的字号不低于 `7pt`（注释尽量在 `8pt` 到 `9pt` 之间），线条最细不低于 `0.4pt`。

配色使用基于 `OKLab` 感知均匀色阶的多层次调色板（主对比色控制在 2 到 3 组，辅助背景线用低饱和度灰色）。不同子图不要机械重复同一种柱状图或者折线图，数据允许时结合箱线加散点、密度分布带加均值线、误差阴影带或者小提琴组合图，同时保留全局统计和样本级原始分布。

论文和报告表格禁止画竖线，统一用淡色交替行底纹和 `booktabs` 横线，可在关键指标列旁附带内嵌微柱状条（micro-bars）。

导出图之前，按目标期刊或者会议的真实柱宽设定物理尺寸（单栏通常在 `3.25 in` 到 `3.45 in` 之间，双栏通栏通常在 `6.75 in` 到 `7.0 in` 之间），直接按真实尺寸导出，不要靠 `\includegraphics[scale=...]` 硬缩。需要精致插画或者透明背景图标时，调用内置 `image-generator` 子代理生成，不要手写粗糙的 `<svg>` `path`。

## 单个 Antigravity 多候选出图流程

详细脚本用法见 [图表工具手册](references/figure_workflow.md)。

### 对话交互选图模式

1. 在项目目录里新建 `work/figures/<fig_name>/`，放好真实数据文件或者草图要求。
2. 并行调用 2 到 4 个 `invoke_subagent(TypeName="self")` 作为独立候选绘制者，各自输出独立的 HTML/SVG/matplotlib 源稿与矢量 PDF（例如 `candidate_a/figure.pdf`、`candidate_b/figure.pdf`）。
3. 运行 `scripts/sheet.py grid work/figures/<fig_name>/sheet.png A=candidate_a/figure.pdf B=candidate_b/figure.pdf ...`，用 `read_file` 展示给用户挑选，或复制到桌面 / `work/exports/`。
4. 用户选定方向后精修一轮，用 `scripts/sheet.py compare` 生成前后对比图 `before-after.png`，最终保存独立矢量 PDF 与 3 倍分辨率高清 PNG。

### `/goal` 无人值守出图模式

1. 并行生成多个候选方案并合成 `sheet.png`。
2. 调用独立评审子代理（`invoke_subagent(TypeName="research")` 或 `self`）使用 `read_file` 查看 `sheet.png`，按信息清晰度、字号层级、数据真实性和零遮挡选出最优候选，并列出具体修改清单。
3. 完成一轮精修后重新渲染并复跑几何检查。
4. 将 `sheet.png` 与 `before-after.png` 保存到 `work/figures/<fig_name>/` 或桌面方便回来核对。

## 交付前必须通过两项检查

1. 程序几何检查：运行 `python3 scripts/figcheck.py <figure.pdf>`，确认退出零报错，没有任何禁用字体、小于 `7pt` 的文字、低于 `0.4pt` 的细线、文字碰撞重叠或者越界裁切。
2. 双视角视觉审看：主会话用 `read_file` 查看渲染后的 3 倍分辨率 PNG，再派一个全新上下文子代理独立用 `read_file` 审看同一张 PNG，核查核心创新点是否画清楚、箭头方向是否与正文一致、图例是否盖住数据点。发现问题先修再重渲染。
