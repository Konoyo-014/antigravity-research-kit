---
name: independent-review-panel
description: >-
  在单个 Antigravity 环境内通过并行全新上下文子代理执行独立技术联审与隔离盲审（强制使用 search_web 查核同期研究），并可选配合 scripts/panel_review.py 调用用户自行配置的外部 OpenAI 兼容模型接口。
---

# 独立联审与隔离盲审

碰到重要选题、技术方案分岔或者论文投稿前的模拟审稿时，不要只听主会话自己的判断。在单个 Antigravity 内，并行拉起 3 到 4 个彼此完全隔离、全新上下文的 `research` 子代理独立评审，谁都看不到另外几家的意见。

## 单个 Antigravity 默认席位分工

| 席位 | 角色定位 | 关注重点 |
| :--- | :--- | :--- |
| 1 | 领域专家审稿人 | 科学问题真伪、创新性、实验公平性与结论可信度 |
| 2 | 数学与工程审查员 | 公式推导、边界条件、算法漏洞与复现完整性 |
| 3 | 跨领域读者审稿人 | 动机铺垫、故事主线、可读性与概念理解成本 |
| 4 | 学术编辑与表达审查员 | 章节衔接、图表规范、措辞一致性与冗余清理 |

并行调用 `invoke_subagent(TypeName="research", Role=..., Prompt=...)`，每个子代理拥有独立上下文，不会看到主会话历史或其他审稿人的输出。

## 隔离盲审三条硬规矩

执行盲审或模拟审稿时，必须遵守下面三条（内置 `blind_review_guard.py` 钩子也会自动拦截违规调用）：

1. 只传剥离注释、内部版本号和本地路径后的纯净编译 PDF 路径。禁止在提示词里透露旧版版本号（`v2`、`iter_`）、`previous draft`、`we fixed`、`work/SPEC.md`、`work/HANDOFF.md` 或修改历史。
2. 强制要求评审子代理使用 `search_web` 检索截至评审当天的最新同期文献，禁止只靠记忆判定新颖性。
3. 意见返回后，如果某条意见没给出可核对的正文位置或检索来源，标明证据不足，不要硬编进结论。

## 可选：外部多模型接口脚本

如果用户希望跨多家模型家族交叉盲审，可自行准备一份 JSON 配置文件（列出多个 OpenAI 兼容接口的 `name`、`model`、`api_base`、`api_key_env`），调用本技能附带的 `scripts/panel_review.py`：

```bash
# 隔离盲审纯净 PDF（自动拒绝 --context）
python3 scripts/panel_review.py \
  --mode blind-review \
  --config path/to/panel_models.json \
  --pdf work/clean_submission.pdf \
  --prompt "按顶会审稿人标准给出打分、强项、P0 致命缺陷、P1 必须补强点与三条最优先修改。" \
  --out-dir work/review/panel_blind

# 技术方案独立评审
python3 scripts/panel_review.py \
  --mode council \
  --config path/to/panel_models.json \
  --input work/PROPOSAL.md \
  --out-dir work/review/panel_proposal
```

结果汇总后，分别整理各家一致指出的问题以及少数派提出的尖锐分歧。不要为了显得一致而抹平反对意见，也不要未经判断全盘照抄，逐条决定接受、部分接受、澄清或拒绝。
