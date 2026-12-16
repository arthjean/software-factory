---
name: plan-tasks
description: "Use when asked to break a brief into numbered tasks, plan the next wave, or extend an existing tasks.md."
argument-hint: "[brief path or feature]"
---

# plan-tasks

Plan: $ARGUMENTS

Read the brief, the repository's rules, and the relevant code. Without a brief, offer `write-brief`. Write or extend `tasks/<feature>/tasks.md`. Keep IDs stable across waves.

## Shape the wave

Plan only what the current code makes clear. Lead with the choices most likely to change (data, interfaces, user experience). Give each task one coherent result a person can review in one sitting. Name only true prerequisites, including any external decision that must come first. Leave implementation details to the worker.

- `change` produces one atomic code change and its tests.
- `proof` establishes a fact, such as a seven-day trial. Specify whether the target is a fixed historical revision or the final integrated result. It needs evidence even when there is no code diff.
- `wait` tracks an external event or decision. Name who can settle it and how to observe it. Keep optional work outside the required graph.

Use `read` for human review by default. Use `trust (reason)` only for a named, independent oracle that covers the outcome. Both require the user's acceptance. Cite applicable rule IDs when the repo asks for them.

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

## Later

- C2, C3 | Check recovery across an upgrade and a server restart.
```

Use comma-separated IDs in `Depends on` and `Covers`. Every required C-ID in the brief must map to a task or a `Later` item. Check that the **whole** outcome is covered, including trial duration, platforms, and failure cases. Turn deferred items into tasks as the wave advances. Keep optional ideas in the brief's exclusions.

For existing plans, follow [the compatibility instructions](../run-tasks/references/checks.md) before changing any historical record. Run the [plan check](../run-tasks/references/checks.md) and fix omissions. Show a short table of IDs, titles, dependencies and review levels, then what remains. The next step is `run-tasks`.
