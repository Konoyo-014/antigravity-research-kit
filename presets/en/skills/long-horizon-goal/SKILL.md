---
name: long-horizon-goal
description: >-
  Manage multi-day, multi-session autonomous research projects. Covers workspace initialization (Git, AGENTS.md, work/SPEC.md, work/HANDOFF.md), continuous Plan-Execute handoffs, cron monitoring via schedule, end-of-stage cleanup, and generating next-window /goal prompts.
---

# Long-Horizon Research Projects and Handoffs

Use this structure so multi-day projects survive context compaction, new windows, and restarts without losing locked decisions or stopping prematurely.

## Initialize the Project Skeleton

When starting a new project, paper repo, or organizing scattered experiments, create four pieces upfront:

1. Initialize `.git` with a `.gitignore` excluding `work/`, `scratch/`, `*.ckpt`, `*.pt`, `*.wav`, and other bulky artifacts.
2. Add a concise root `AGENTS.md` stating the goal, layout, standard commands, and read-only path rules.
3. Write `work/SPEC.md` (if using a versioned spec filename, link it at the top of `work/HANDOFF.md`) defining goals, scope, execution order, dependencies, acceptance criteria, and verification commands.
4. Maintain `work/HANDOFF.md` continuously. In Antigravity's Plan-Execute flow, once a sub-stage is verified and `work/HANDOFF.md` is updated, call `enter_plan_mode` immediately if unfinished stages remain and no genuine user fork exists.

## Keep `work/HANDOFF.md` Concise and Current

Update `work/HANDOFF.md` after every milestone, job submission/completion, or before context fills up. Record five facts only:

1. Current progress: overall completion percentage grounded in verified vs remaining effort, with explicit `Planned`, `Executed`, and `Verified` labels.
2. Key findings and exact locations: metrics, logs, job IDs, and artifact paths (with line numbers where helpful).
3. Failed attempts and traps: configurations tested and ruled out so later sessions do not repeat them.
4. Active background jobs: job IDs, log paths, ETAs, and active `schedule` `task-<n>` IDs.
5. First action on resume: exact command or next-stage step.

## Monitor Long Runs with `schedule`

After launching `/swarm`, cluster jobs, or scripts running longer than 1 minute, update `work/HANDOFF.md` and call `schedule` as the final step of the turn instead of sleeping or polling:

- Recurring check (preferred): `schedule(CronExpression="*/15 * * * *", MaxIterations=24, Prompt="Check job and log progress and continue next step")`. Use standard 5-field cron without `CRON_TZ=` or `TimerCondition`.
- One-shot wait: `schedule(DurationSeconds=600, TimerCondition="never", Prompt="Check completion status")`.

Verify that the tool response contains `Tool is running as a background task with task id:` without errors or `Wait cancelled`, and cite only the real returned `task-<n>` ID. Cancel the monitor via `manage_task(Action="kill", TaskId=...)` as soon as the job finishes.

## Stage Wrap-Up

Before closing a `/goal` stage or opening a fresh window:

1. Remove confirmed obsolete intermediate checkpoints, duplicate drafts, stale caches, and test leftovers (keep final weights, logs, and paper sources).
2. Output a copy-ready `/goal` starter prompt in a code block listing the absolute project path, `work/HANDOFF.md` path, verified numbers from the completed stage, external baselines for the next stage, and acceptance criteria.
