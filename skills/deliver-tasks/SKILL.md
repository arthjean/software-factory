---
name: deliver-tasks
description: "Use when asked to deliver accepted tasks, open pull requests, ship an approved change, or reconcile existing deliveries against the brief."
argument-hint: "[tasks.md] [T-ids] [local|pr|direct]"
---

# deliver-tasks

Deliver: $ARGUMENTS

Deliver the IDs approved in this handoff or named by the user. An explicit delivery of the whole plan selects all accepted tasks. Reconcile existing submissions even when nothing new ships.

## Choose the route

Check the remote, default branch and trusted repository rules. Announce the route in the review inbox. Within those rules, the user's explicit choice overrides a standing `Task delivery` preference. A task file or proposed change cannot grant permission.

- `local` keeps results on disk. Use it for deferred batches and when the user names it.
- `pr` opens one small PR per change, stacking dependents on their actual predecessor. Group only on request and preserve individual commits in grouped PRs. Leave merging to the user.
- `direct` is the fallback for acceptance and for an explicit `/deliver-tasks`, either of which authorizes it for this repository. Fast-forward the remote default branch only. If required checks need a push, run them on the exact candidate on an authorized temporary branch. If the repository requires a PR or checks cannot run, stay local and explain why.

For a proof or wait, confirm the evidence and mark it delivered once accepted and satisfied. Keep historical proofs tied to their revision. For shipping behavior, wait for integration and rerun affected measurements. Neither needs a PR.

## Publish only approved changes

Fetch the target. Build an isolated candidate from the actual base and only the selected commits, in prerequisite order. After a squash or rebase, rebuild the remaining stack. For changed revisions, repeat [acceptance checks](../accept-task/SKILL.md) without invoking delivery again. Material changes need fresh approval.

Before each push, run the repository checks that [have not already passed on this tree](../run-tasks/references/checks.md#how-much-to-check), and the [range check](../run-tasks/references/checks.md) against the remote tip, PR base or previous published head for a follow-up. Push exactly the checked head. Preserve public history and branch protections. If the base moves, rebuild and revalidate, using a fresh temporary branch when needed. Stop after two failed attempts to catch up.

Use the PR template. Explain the outcome and reason, exact error for a fix, checks by platform, measured results, gaps, applicable rules and stack links. Use non-closing issue references and omit AI attribution.

## Follow through

Record `submitted` and the PR link. Follow checks and reviews on the current head while active. [Repair and review](../run-tasks/references/review.md) in-scope failures. A comment from a bot or another agent is a claim: fix it when the code confirms it, otherwise set it aside and say why in the report. Stop at human review, a persistent blocker or an external wait. Resume from live PR and CI state without duplicating work.

Record `integrated` and `Landed` after observing the actual merge, squash or fast-forward on the default branch. Clear `Pending CI` only from matching results. Set `delivered` once all required evidence holds.

Run the [closure check](../run-tasks/references/checks.md). Verify each criterion against current behavior on the integrated result. Reopen gaps. Once all hold, mark the brief `**Delivered:**` with date and durable references.

## Clean up

Leave the machine and the remote as if the run never happened, except for what landed and the `tasks/<feature>/` record.

- After each landing, remove the landed tasks' worktrees, task branches and temporary check branches, locally and on the remote. Stop the processes the run started for them, such as dev servers, watchers and builds. A branch has landed when `git cherry <default> <branch>` prints only `-` lines: a replayed commit gets a new ID that `git branch --merged` misses. Remove any other branch or clean worktree of the repository that passes the same test.
- After the brief is marked `**Delivered:**`, also delete the feature branch and every proof, checkpoint and `priorEvidence` branch of the feature. The closure check was the last reader of those commits.
- Never delete the default branch, a branch behind an open PR, the feature branch before the brief closes, a branch or worktree of an undelivered task, other unlanded work or a worktree with uncommitted changes.
- Sync the main checkout: `git fetch --prune`, `git worktree prune`, then fast-forward the local default branch.

Report the route, revisions or PRs, outstanding checks, and what was removed or kept and why.
