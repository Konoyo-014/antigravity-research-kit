<div align="center">
  <img src="assets/logo.svg" width="84" height="84" alt="antigravity-research-kit">
  <h1>antigravity-research-kit</h1>
  <p><a href="README.md">English</a> &nbsp;|&nbsp; <b>简体中文</b></p>
</div>

面向**单个 Google Antigravity** 环境的开源科研工作流套装。仓库提供完整的**中文版（`presets/zh`）**与**英文版（`presets/en`）**全局规则、10 个科研与学术写作技能、6 个仅依赖 Python 标准库的生命周期钩子，以及矢量图表检查与可选多模型评审脚本，不需要多机互联、额外外部编程助手或私有模型网关即可直接运行。

## 单个 Antigravity 下的协作结构

```mermaid
flowchart LR
    Main["Antigravity 主会话"] --> Rules["rules/AGENTS.md（< 24 KB）"]
    Main --> Skills["10 个按需加载技能"]
    Main --> Hooks["6 个生命周期钩子（Python 标准库）"]
    Skills --> Research["并行 research 子代理（文献、8 批细则核查、隔离盲审）"]
    Skills --> Self["并行 self 子代理（多候选矢量出图）"]
    Skills --> Img["内置 image-generator 子代理"]
    Hooks --> OptGate["可选 OpenAI 兼容接口（文稿检查与 panel_review.py）"]
```

## 快速安装

需要 Python 3.9 及以上版本；安装器、卸载器与全部 6 个钩子只使用 Python 标准库。

```bash
git clone https://github.com/Konoyo-014/antigravity-research-kit.git
cd antigravity-research-kit

# 方式 A：安装为全局原生插件（推荐）
python3 scripts/install.py --lang zh --mode plugin
# 英文版：
python3 scripts/install.py --lang en --mode plugin

# 方式 B：仅安装到单个项目工作区
python3 scripts/install.py --lang zh --mode workspace --target /path/to/your/project

# 方式 C：安装为松散全局配置（仅合并 ark-* 钩子键和带标记的 GEMINI.md 规则块）
python3 scripts/install.py --lang zh --mode global

# 如不需要钩子，可追加 --no-hooks
python3 scripts/install.py --lang zh --mode plugin --no-hooks
```

卸载时只移除本套装创建的文件、键和规则块，保留你的其他配置：

```bash
python3 scripts/uninstall.py --mode plugin
python3 scripts/uninstall.py --mode workspace --target /path/to/your/project
python3 scripts/uninstall.py --mode global
```

### 可选 Python 依赖

使用图表 PDF 检查工具或解析 `.bib` 文件时按需安装：

```bash
pip install pymupdf pillow bibtexparser
```

## 内置技能（10 个）

| 技能 | 用途 | 随附脚本 |
| :--- | :--- | :--- |
| `deep-literature-survey` | 梳理近三年因果演进脉络，核实参数量、数据规模、算力与评分表，拿具体样本走通机制 | — |
| `research-taste-ideation` | 高上限选题、查实前沿数据与训练配方、给方案做减法、早期实验防误杀诊断 | — |
| `experiment-scale-eval` | 外部 SOTA 同口径对比、单次固定随机种子、多卡训练与 CPU/0-GPU 评测分工、端到端提速 | — |
| `long-horizon-goal` | 项目骨架（`AGENTS.md`、`work/SPEC.md`、`work/HANDOFF.md`）、Plan-Execute 连续交接与 `schedule` 巡检 | — |
| `academic-writing-core` | 清晰直接的学术写作规则、润色保义、中英双语写作流程与 LaTeX 细节核对 | — |
| `paper-figure-studio` | 并行子代理多候选矢量出图、`OKLab` 配色、无竖线 `booktabs` 表格与双视角视觉检查 | `figcheck.py`、`sheet.py` |
| `paper-deep-check` | 五阶段论文深审、8 批（每批 <= 5 条）并发细则检查、`.bib` 联网核实与 10 篇标杆打分 | `fetch_rating_benchmarks.py` |
| `independent-review-panel` | 隔离上下文并行 `research` 子代理联审与盲审（强制 `search_web` 查核同期研究） | `panel_review.py` |
| `paper-release-dissemination` | 双盲匿名清理、arXiv 源码包干净重编译与 GitHub 开源仓库整理 | — |
| `plain-research-report` | 减轻阅读负担的阶段进展汇报、真实样例与失败分析、HTML 演示页与非论文文体 | — |

## 生命周期钩子（6 个）

全部钩子支持 Antigravity 2.0 的 camelCase ProtoJSON 输入输出，遇到异常输入时自动放行。

| 钩子 | 触发时机 | 作用 |
| :--- | :--- | :--- |
| `hard_rules_guard.py` | `PreToolUse`（`run_command`） | 拦截破坏性 Git 回滚（`reset --hard`、`checkout --`、`restore`、`clean -f`）和 `/tmp` 访问（可通过 `AGY_ALLOW_TMP=1` 放行） |
| `schedule_guard.py` | `PreToolUse`（`schedule`） | 校验 `Prompt`、`DurationSeconds` 与 `CronExpression` 互斥、`TimerCondition` 以及标准 5 字段 cron（禁止 `CRON_TZ=`） |
| `blind_review_guard.py` | `PreToolUse`（`invoke_subagent`、`run_command`） | 拦截向盲审泄露旧版本标签、`SPEC`/`HANDOFF` 或 `--context`，强制 `panel_review.py --mode blind-review` 传入 `--pdf` |
| `compact_recover.py` | `PreInvocation` | 检测上下文压缩 `CHECKPOINT` 步骤，提醒重新读取 `AGENTS.md`、活跃 `work/SPEC*.md` 与 `work/HANDOFF.md` |
| `session_route_hint.py` | `SessionStart` | 会话启动在用户家目录或空工作区时，提醒先定位项目目录并读取项目规则与交接文件 |
| `quality_gate.py` | `Stop` | 零接口检测虚假定时声称、未满 100% 且无决策问题的半途中止、缺少视觉检查 PNG 的新 PDF，以及未完成的 `/goal` 规范 |

### 可选：接入 OpenAI 兼容接口做文稿检查与跨模型评审

`quality_gate.py` 的第四层文稿检查默认关闭。需要启用时，在启动 Antigravity 前设置环境变量：

```bash
export AGY_GATE_MODEL="your-model-id"
export AGY_GATE_API_KEY="your-api-key"
export AGY_GATE_API_BASE="https://api.openai.com/v1" # 可选
```

如需在 `independent-review-panel` 中跨多家模型家族盲审，可编写包含 `name`、`model`、`api_base`、`api_key_env` 的 JSON 配置文件，然后运行 `python3 scripts/panel_review.py --config path/to/panel_models.json ...`。

## 测试与校验

```bash
python3 -m unittest discover -s tests -v
agy plugin validate presets/zh --strict --json
agy plugin validate presets/en --strict --json
```

## 致谢与许可证

`paper-figure-studio` 中的多候选矢量出图思路与程序几何检查流程改编自 [PaperDraw](https://github.com/xzx34/PaperDraw)（Apache License 2.0）。

本仓库采用 [MIT License](LICENSE) 开源。
