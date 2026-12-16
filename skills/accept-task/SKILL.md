---
name: accept-task
description: "Accept a reviewed task by id (T5): run an independent adversarial review of its commit against the brief and the repository rules, then land it on the feature branch or send it back. Use when the user accepts or approves a task by its id."
argument-hint: "[T-ids]"
---

# accept-task

Accept: $ARGUMENTS

The user has read the task's diff at the depth its `Review` field asks for and accepts it. Add the second, independent review, then land the commit or send the task back. With several ids, handle them in dependency order. A task lands only after every task it depends on is `accepted` or `delivered`: name the missing ones and stop there.

## Review

1. Locate the task in `tasks.md`, its branch from its `Task branch:` line, the feature branch from the `Branch:` line, the brief, and the repository's rules (`RULES.md`, `AGENTS.md`, `CLAUDE.md`).
2. Hand the review to a reviewer that did not write the code: a fresh subagent. Give it the diff without the commit message (`git diff`), the task text, the brief, and the rules. The commit message holds the implementer's notes and reasoning, and a reviewer that reads them inherits their blind spots. When the harness has no subagents, write that reviewer prompt for the user to run in a fresh session, stop, and resume from its report.
3. The reviewer reports only what would block the merge: a Done-when that does not hold, a broken rule (cite its ID), behavior unreachable from a real entry point, a regression, a security hole. Each finding carries `file:line`, why it is wrong, and how to show it fails.
4. Check every finding against the code yourself and keep only those that hold.

## Land or send back

- **No blocking finding:** rebase the task branch onto the feature branch, rerun the checks covering the change when the base moved, then fast-forward the feature branch to it. A rebase conflict or a failing check counts as a blocking finding. Set `Status: accepted`.
- **Blocking findings:** leave the branch unlanded, add them under the task as `Review findings:`, and set `Status: todo` so `run-tasks` picks it up again. Its dependents that are not yet accepted return to `todo` too, since their branches carry the old commit.

Report one line per task: accepted with its commit, or sent back with its findings. List each task's `Pending CI:` proof, since it is still owed.

Every commit stays local: `deliver-tasks` pushes and opens the pull requests.
