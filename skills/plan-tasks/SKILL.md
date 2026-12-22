---
name: plan-tasks
description: "Use when asked to break a brief into numbered tasks, plan a feature's work, or extend or amend an existing tasks.md."
argument-hint: "[brief path or feature]"
---

# plan-tasks

Plan: $ARGUMENTS

Read the brief, the repository's rules, and the code the feature touches. Without a brief, offer `write-brief`. Write `tasks/<feature>/tasks.md`: the complete plan, every task the brief needs from the first to the last.

The code is the only source of truth. A Markdown file in the repository (a README, a PRD, `AGENTS.md`, a comment) records what someone believed when they wrote it. Check every fact the plan relies on (a path, an API, a behavior, a number) in the code, or measure it.

## Choose the approach

For each part of the work, find how the strongest existing implementations solve the same problem, in their source code when it is available. Choose the most rigorous, state-of-the-art approach that holds up: the one a senior engineer who knows the field would defend. The simplest or fastest approach is right only when it is also the best, and the plan says why. Rigor is not over-engineering: an abstraction, option, or layer earns its place through a need the brief or the code shows. A task that makes a choice the brief has not decided names it and the option it beats.

When a task has a score (a failing test, a benchmark, an image to match), state the score, give what you found as a starting point, and leave the approach to the worker, who can find a better one by trying. Fix the approach in the plan only when the brief decided it or other tasks depend on it. When the score does not exist yet, an earlier task builds it.

## Shape the plan

- Cover the whole brief now. Every C-ID maps to tasks: a risky assumption becomes an early `proof`, an external dependency a `wait`, an edge case or failure mode a line of some task's Done when. The plan has no Later section; what the brief excludes stays under its **Not now**.
- Put first the tasks most likely to change the rest: proofs that settle an assumption, then data model, interfaces, and user-facing behavior. Mechanical work comes last.
- Give each task one coherent result a person can review in one sitting. Name only true prerequisites, including an external decision that must come first.
- Write each Done when as a check the worker can run by itself. For speed or quality, give the baseline, the target, how it is measured, and what must stay the same. For something people look at, name the reference it is compared with and the finish the brief asks for.
- `change` produces one atomic code change and its tests.
- `proof` establishes a fact, such as a seven-day trial. Say whether its target is a fixed revision or the final integrated result. It needs evidence even with no code diff.
- `wait` tracks an external event or decision: who settles it, and how to observe it.

Use `read` for human review by default, and `trust (reason)` only for a named, independent oracle that covers the outcome. Both need the user's acceptance. Cite applicable rule IDs when the repository asks for them.

Write the plan's prose in the user's language. Field names, status values, task IDs, code, paths, and identifiers stay as they are, since the checker reads them.

## File format

```markdown
# Tasks: Session recovery

Brief: [brief.md](brief.md)
Branch: feature/recovery

## T1 · Restore a disconnected session
Status: todo
Kind: change
A reconnect should reuse the running shell so the user keeps their work.
Done when: Reconnecting restores the previous prompt and process ID.
Covers: C1
Depends on: none
Review: read

## Changelog

- 2026-12-17: T4 added after T2 found that a restart drops the process ID.
```

`Depends on` and `Covers` take comma-separated IDs. Every C-ID of the brief maps to a task, its whole outcome included: trial duration, platforms, and failure cases. Records (task branch, commit, tested tree, landing, PR, pending CI, evidence) live in `state.json` beside the plan, which the run maintains; see [the shared checks](../run-tasks/references/checks.md).

## Review the plan

Before handing off, give the brief, the plan, the repository's rules, and the code to a reviewer that did not write the plan: a fresh subagent, or a prompt for a fresh session when the harness has none. It judges against the code only: every fact the plan states, whether each Done when is observable from a real entry point, the coverage of every C-ID, the order of dependencies, and whether each approach the plan fixes is the most rigorous one that holds up without over-engineering. It reports blocking findings with their evidence. Fix each confirmed one, then have the changed tasks and those that depend on them reviewed again, until a pass finds none.

## Amend the plan

The plan changes when the work teaches something: a bug found, a better approach, an incompatibility, a missing step. Add a task with the next free ID or rewrite a task that has not started; IDs never change. Review a new or rewritten task as above, and record each amendment under `## Changelog` with its date and reason. A change to a decision of the brief waits for the user.

When the user changes a requirement midway, in words or by marking up a picture, update the brief, then only the tasks the change touches. Whatever they did not name stands, every other Done when included. A finished task the change touches gets a new task that reworks it.

## Finish

For an existing plan, follow [the migration instructions](../run-tasks/references/checks.md) first. Run the [plan check](../run-tasks/references/checks.md) and fix what it reports. Show a short table of IDs, titles, dependencies, and review levels, then the plan review's outcome. The next step is `run-tasks`.
