---
name: run-tasks
description: "Implement tasks from a tasks.md by id (T1, T2, ...) until each is verified, committed on its own branch, and waiting for review. Use when asked to run or work through tasks of a tasks.md."
argument-hint: "[tasks.md path] [T-ids]"
---

# run-tasks

Run: $ARGUMENTS

Take the named tasks, or else every `todo` task whose dependencies are at least `to review`; after each task, select again, so tasks unblocked mid-run join it. Dependents of a `blocked` task stay `todo`. Read the brief and the repository's rules (`RULES.md`, `AGENTS.md`, `CLAUDE.md`) before editing. Carry every selected task through in one run, putting progress notes in the same message as the next action.

## Branches and the task file

The feature branch is the one named on the `Branch:` line of `tasks.md`; create it from the default branch when it does not exist yet. A task's branch starts from the feature branch, or from the branches of the tasks it depends on. You alone edit `tasks.md`, in the main checkout, and it never enters a task commit.

## Each task

1. Set `Status: running`, so anyone reading the file sees where the run stands.
2. Implement until its Done-when holds from a real entry point and every item under its `Review findings:` is resolved. New behavior is wired into a real execution path in the same task: a symbol nothing calls is unfinished work, and a replaced path is removed.
3. Verify with the repository's own definition of verified: its verify skill or the gate commands its guidance names, covering what changed. A bug fix carries a test that fails before the fix and passes after, reading the value where the user sees it. Proof that only CI on a pushed commit can give is recorded as pending and does not hold the task back.
4. Commit the task as one commit on its own local branch, in the repository's commit convention. The commit message carries the task's notes: what changed and why in one or two lines, the proof (entry point, command, result), and every deviation from the task text with its reason. A rerun after review findings amends the commit and rewrites its message.
5. Set `Status: to review`, and under the task write `Task branch: <branch>` and, when CI still owes a proof, `Pending CI: <what>`. `tasks.md` holds the state; the notes live in the commit.

When an edge case forces a departure from the plan, take the conservative option, record it as a deviation in the commit message, and keep going. When the work contradicts the brief itself, stop that task and ask.

## Workers

Every task gets its own worker: a fresh agent in its own worktree, through subagents, a workflow, or Paneflow panes (`paneflow-conductor`). A task that waits on another gets one too, so no task inherits the context of the tasks before it. Start independent tasks together. Brief each worker with steps 2 to 4 above, the brief's path, its task text, the rules files, the verify command, and the branch to start from, without the conversation. You keep the selection, `tasks.md`, and the check of each worker's proof before setting its task to `to review`; then remove its worktree and keep its branch.

## Blocked

Set `Status: blocked` and write `Blocked: <reason>` under the task when the same cause survives two distinct repairs, or when the task needs a decision, a credential, or proof only a human can give. Then continue with the other tasks.

## Finish

Report the review inbox, leading with blocked tasks and decisions waiting on the user. Then one line per task now `to review`: id, title, review level, branch, and what changed. The next step is `accept-task T<n>`.

Every commit stays local: `deliver-tasks` pushes and opens the pull requests, and destructive external actions wait for the user. Tests change only to match new intended behavior, and a check is never edited to make the change pass it.
