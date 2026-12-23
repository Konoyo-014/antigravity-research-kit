---
name: long-horizon-goal
description: >-
  Full-lifecycle management for long-horizon autonomous research projects. Covers workspace initialization (Git, work/SPEC.md, work/HANDOFF.md), /goal or multi-stage experiment handoffs, periodic monitoring via schedule, end-of-stage cleanup of obsolete artifacts, and generating next-window /goal starter prompts.
---

# Long-Horizon Research Projects and Stage Handoffs

Long research tasks spanning multiple days or several conversation windows easily hit two failure modes: opening a fresh window forgets why earlier choices were made and where the latest results live; or stopping after one sub-stage to ask me whether to keep going. Manage directories, handoff notes, and monitoring with the habits below so work resumes seamlessly across context compactions or fresh windows.

## Set Up the Directory Skeleton Before Starting a New Project

Whenever creating a new research project or paper repo, or organizing scattered experiment directories into a clean workspace, build all four pieces upfront:

1. Initialize `.git` and write `.gitignore`, ignoring bulky intermediate artifacts such as `work/`, `scratch/`, `*.ckpt`, `*.pt`, and `*.wav` so the repository stays clean.
2. Write a concise `AGENTS.md` at the project root covering the goal, core directory layout, common commands, and data-path restrictions, without filler prose.
3. Write `SPEC.md` under `work/` (if a versioned master spec filename such as `work/SPEC_*.md` is enabled, be sure to link the active master spec filename at the top of `work/HANDOFF.md`), writing down goals, scope, execution order, dependencies, completion criteria, and concrete verification commands before starting.
4. Create `work/HANDOFF.md` as the live handoff record. In Antigravity's two-phase Plan-Execute workflow, after the execution model verifies the current sub-stage and refreshes `work/HANDOFF.md`, as long as the master spec has unfinished stages, overall progress is under 100%, and no fork requiring my decision exists, it must call `enter_plan_mode` immediately to hand back for planning the next sub-stage—never stop at a stage summary waiting for me to type "continue".

## Refresh `work/HANDOFF.md` Throughout Execution

After every key experiment milestone, submitting or collecting cluster jobs, or when the context window looks close to full, update `work/HANDOFF.md` immediately. Skip long background essays and write only these five concrete items:

1. Where things currently stand: an overall completion percentage grounded in verified work versus remaining work, explaining the basis and strictly separating `Planned`, `Executed`, and `Verified`.
2. Core conclusions and exact locations: exact paths to key experiment numbers, logs, and generated artifacts, with line numbers or job IDs whenever possible.
3. Dead ends tried and traps hit: state clearly which configurations already failed in practice so the next window does not step into them again.
4. Currently running background tasks: job IDs, log paths, estimated finish time, and active `schedule` monitoring task IDs.
5. The very first thing to do on wakeup: write down the exact check command or opening action of the next stage.

## Monitor Long Background Runs with `schedule`, Never Sit Idle

After launching `/swarm`, submitting cluster jobs, or running experiment scripts exceeding 1 minute, update `work/HANDOFF.md` first, then call `schedule` alone as the final step of the turn and end the turn instead of sleeping or refreshing logs every minute:

- Recurring checks for long jobs (preferred): `schedule(CronExpression="*/15 * * * *", MaxIterations=24, Prompt="Check task and log progress and continue next step")`. Use a standard 5-field expression with no `CRON_TZ=` and no `TimerCondition`.
- One-shot short wait: `schedule(DurationSeconds=600, TimerCondition="never", Prompt="Check results when timer fires")`.

After every call, check the tool output text directly to verify it contains `Tool is running as a background task with task id:` without errors or `Wait cancelled`, and write only the real `task-<n>` ID returned by the tool in your reply. As soon as the background job finishes, call `manage_task(Action="kill", TaskId=...)` to cancel the monitor task.

## End of Stage: Clean Obsolete Artifacts First, Then Give Me the Next Window's Starter Prompt

Whenever a `/goal` stage passes all verifications or before opening a fresh window for the next big step, do two things cleanly:

1. Remove confirmed obsolete failed intermediate checkpoints, duplicate drafts, useless caches, and test residue to free disk space and keep the workspace clean (be careful not to delete key final weights, result logs, or paper sources).
2. Give me a copy-ready next-stage `/goal` starter prompt in a code block containing the absolute project path, `work/HANDOFF.md` location, verified key numbers from the previous stage, external baselines to compare head-on next, and acceptance criteria so I can paste it straight into a fresh window and keep going.
