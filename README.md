<div align="center">
  <img src="assets/logo.svg" width="84" height="84" alt="antigravity-research-kit">
  <h1>antigravity-research-kit</h1>
  <p><b>English</b> &nbsp;|&nbsp; <a href="README.zh-CN.md">简体中文</a></p>
</div>

An open-source research workflow kit designed for a **single Google Antigravity** installation. It packages strict global rules, 10 research and academic writing skills, 6 stdlib-only lifecycle hooks, and standalone PDF figure/review tools in complete **English (`presets/en`)** and **Chinese (`presets/zh`)** editions—with zero dependency on multi-machine meshes, external agent CLIs, or private model routers.

## How Single-Antigravity Replaces Multi-Agent Setups

```mermaid
flowchart LR
    Main["Main Antigravity Session"] --> Rules["rules/AGENTS.md (< 24 KB)"]
    Main --> Skills["10 On-Demand Skills"]
    Main --> Hooks["6 Lifecycle Hooks (Python stdlib)"]
    Skills --> Research["Parallel research subagents (literature, 8-batch audits, blind review)"]
    Skills --> Self["Parallel self subagents (multi-candidate figures)"]
    Skills --> Img["Built-in image-generator subagent"]
    Hooks --> OptGate["Optional OpenAI-compatible API gate & panel_review.py"]
```

## Quick Start

Requires Python 3.9+. Hooks and installers use the Python standard library only.

```bash
git clone https://github.com/Konoyo-014/antigravity-research-kit.git
cd antigravity-research-kit

# Option A: Install as a native global Antigravity plugin (recommended)
python3 scripts/install.py --lang en --mode plugin
# Or Chinese edition:
python3 scripts/install.py --lang zh --mode plugin

# Option B: Install into one project workspace only
python3 scripts/install.py --lang en --mode workspace --target /path/to/your/project

# Option C: Install as loose global config (merges ark-* keys into hooks.json & delimited block in GEMINI.md)
python3 scripts/install.py --lang en --mode global

# Skip hooks if you want rules + skills only
python3 scripts/install.py --lang en --mode plugin --no-hooks
```

Uninstall cleanly without touching any unrelated configuration:

```bash
python3 scripts/uninstall.py --mode plugin
python3 scripts/uninstall.py --mode workspace --target /path/to/your/project
python3 scripts/uninstall.py --mode global
```

### Optional Python Packages

Install only if you use the figure PDF tools or BibTeX parsing:

```bash
pip install pymupdf pillow bibtexparser
```

## Included Skills (10)

| Skill | Purpose | Bundled Script |
| :--- | :--- | :--- |
| `deep-literature-survey` | Causal literature timeline, verified parameter/data/compute tables, and concrete mechanism walkthroughs | — |
| `research-taste-ideation` | High-ceiling problem selection, real recipe tables, simplification audits, and stop/go criteria | — |
| `experiment-scale-eval` | External SOTA baselines, single recorded seed, multi-GPU training vs CPU/0-GPU evaluation, 10x–100x speedup focus | — |
| `long-horizon-goal` | Project skeleton (`AGENTS.md`, `work/SPEC.md`, `work/HANDOFF.md`), continuous Plan-Execute handoffs, and `schedule` monitoring | — |
| `academic-writing-core` | Clear first-pass writing rules, meaning-preserving edits, bilingual drafting, and LaTeX hygiene | — |
| `paper-figure-studio` | Multi-candidate vector figures via parallel subagents, `OKLab` palettes, `booktabs` tables, and dual visual QA | `figcheck.py`, `sheet.py` |
| `paper-deep-check` | 5-stage manuscript review, 8 small-batch (`<=5` rules) parallel audits, online `.bib` checks, and 10-paper calibration | `fetch_rating_benchmarks.py` |
| `independent-review-panel` | Isolated parallel `research` subagent reviews with strict PDF-only blind-review rules and `search_web` | `panel_review.py` |
| `paper-release-dissemination` | Double-blind anonymization, clean arXiv tarball verification, and public GitHub repository hygiene | — |
| `plain-research-report` | Cognitive-offloading progress reports, real sample walkthroughs, HTML demos, and non-paper formats | — |

## Lifecycle Hooks (6)

All hooks speak Antigravity 2.0 camelCase ProtoJSON and fail open on malformed input.

| Hook | Event | Behavior |
| :--- | :--- | :--- |
| `hard_rules_guard.py` | `PreToolUse` (`run_command`) | Blocks destructive Git rollbacks (`reset --hard`, `checkout --`, `restore`, `clean -f`) and `/tmp` access (override with `AGY_ALLOW_TMP=1`) |
| `schedule_guard.py` | `PreToolUse` (`schedule`) | Validates `Prompt`, `DurationSeconds` XOR `CronExpression`, `TimerCondition`, and 5-field cron syntax without `CRON_TZ=` |
| `blind_review_guard.py` | `PreToolUse` (`invoke_subagent`, `run_command`) | Blocks leaking revision labels, `SPEC`/`HANDOFF`, or `--context` into blind reviews and requires `--pdf` for `panel_review.py --mode blind-review` |
| `compact_recover.py` | `PreInvocation` | Detects context compaction `CHECKPOINT` steps and reminds the agent to reload `AGENTS.md`, active `work/SPEC*.md`, and `work/HANDOFF.md` |
| `session_route_hint.py` | `SessionStart` | Reminds sessions launched in a home directory or empty workspace to locate the target project directory first |
| `quality_gate.py` | `Stop` | Zero-API checks for phantom timer claims, premature stops below 100%, recently updated PDFs missing a visual-check PNG, and unfinished `/goal` specs |

### Optional OpenAI-Compatible Prose Gate & Review Panel

Layer 4 of `quality_gate.py` is **off by default**. To enable it, set these environment variables before launching Antigravity:

```bash
export AGY_GATE_MODEL="your-model-id"
export AGY_GATE_API_KEY="your-api-key"
export AGY_GATE_API_BASE="https://api.openai.com/v1" # optional
```

For `panel_review.py` in `independent-review-panel`, create a JSON config listing OpenAI-compatible endpoints (`name`, `model`, `api_base`, `api_key_env`) and pass `--config path/to/panel_models.json`.

## Tests and Validation

```bash
python3 -m unittest discover -s tests -v
agy plugin validate presets/en --strict --json
agy plugin validate presets/zh --strict --json
```

## Credits and License

The multi-candidate vector figure workflow and programmatic geometry-checking approach in `paper-figure-studio` are adapted from [PaperDraw](https://github.com/xzx34/PaperDraw) (Apache License 2.0).

This repository is released under the [MIT License](LICENSE).
