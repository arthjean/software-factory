---
name: plan-tasks
description: "Split a feature brief into the next wave of numbered tasks (T1, T2, ...), each one reviewable commit written for a human reader. Use when asked to plan, break down, or decompose a brief or feature into tasks."
argument-hint: "[brief path or feature]"
---

# plan-tasks

Plan: $ARGUMENTS

Read `tasks/<feature>/brief.md` and the code it touches, then write or extend `tasks/<feature>/tasks.md`. Without a brief, ask whether to run `write-brief` first.

## Shape the wave

- A task is one coherent change a person reviews in one sitting. Work that needs more becomes two tasks.
- Plan only the next wave: the tasks whose shape the code shows today. Later work gets one line each under `## Later`, detailed when its wave comes, because a plan written too far ahead goes stale. Each new wave turns the `## Later` lines it covers into tasks and deletes the ones the work made moot.
- Order the wave so the tasks most likely to be overturned land first: data model, interfaces, user-facing behavior. Mechanical work comes last.
- Keep dependencies honest: a task depends only on what it truly needs, so independent tasks can run in parallel.

The wave is done when every Done-when line of the brief is covered by a task in this wave or a line under `## Later`.

## Write

A new `tasks.md` starts with:

```markdown
# Tasks: <feature>

Brief: [brief.md](brief.md) · Branch: <feature branch> · Status: todo → running → to review → accepted → delivered, or blocked
```

The branch is where accepted tasks land; pick a name that follows the repository's branch convention.

Each task:

```markdown
## T3 · <imperative title>
Status: todo
<Two to four sentences: what changes and why, plain enough for a reader who knows the product but not this code.>
Done when: <one to three facts observable from a real entry point>
Depends on: T1 | none
Review: read | trust (<why>)
```

- `Review: read` is the default: the user reads the whole diff. `Review: trust` fits only work an oracle checks, such as a reference implementation the code must match, a differential test against the old behavior, or a test suite that fully specifies it. Name the oracle.
- The task states the outcome and its proof; the implementing agent chooses the files, the steps, and the tests.
- Numbers continue across waves and never change once written, so `T5` always means the same task.

## Finish

Show the wave as a table (id, title, depends on, review), then the `## Later` lines. The next step is `run-tasks`.
