# Shared checks

Run from the target repository with Node.js. Resolve the script relative to this file (one directory up, then `scripts/check-tasks.cjs`). The five skills install together. The checker reads files and local Git objects only. It never grants approval or changes a branch.

```text
node <script> tasks/<feature>/tasks.md
node <script> tasks/<feature>/tasks.md --publish <base-sha> <head-sha> T3 T5
node <script> tasks/<feature>/tasks.md --close <default-tip-sha>
```

Use full commit IDs. For publication list only the approved **change** tasks in candidate order. Use the actual PR base, remote default tip or previous published head for a follow-up. For closure supply the freshly observed default tip. Stop the affected operation on errors. Fix stale metadata against evidence, never by inventing a passing result.

## Minimal state

Keep the [plan format](../../plan-tasks/SKILL.md). Add only current state and references, one field per line. No notes, logs or review findings in `tasks.md`.

- `todo`, `running` or `blocked`. For a blocker use `Blocked: <short reason>`. Resume when resolved. Keep diagnostic detail in the task commit or a local checkpoint on its branch.
- `to review` means independently reviewed. `accepted` means the user accepted that result. For changes and proofs record `Task branch: <local branch>`, `Commit: <full SHA>` and `Tree: <tested Git tree ID>`. Use a clean candidate, excluding the coordinator's tracking edits. Obtain the tree with `git rev-parse "HEAD^{tree}"` in the tested checkout. For waits use `Evidence: <record link or ID>`. Record outstanding CI as `Pending CI: <check>` only while owed.
- `submitted` records `PR: <link>`. `integrated` adds `Landed: <full SHA>`. `delivered` keeps the durable references. A landed branch can be removed. Keep local proof commits reachable. For an existing repo-mandated proof record use `Evidence` with its immutable location and tested revision in place of a proof commit.
- Preserve the tracker separately from task commits. Checkpoint brief and status together under the repository's tracking policy between waves. Never include a tracking commit in an unrelated delivery.

The range check validates the selected records and all their prerequisites, including changes behind proofs and waits. The full plan and closure checks validate every record. A landing must contain the reviewed commit or reproduce its exact file changes (paths, modes and before/after object IDs). For a squash that combines changes or resolves conflicts, review the actual combined candidate and reconcile the records before closing. The tree check confirms the recorded snapshot, not that tests actually ran. Inspect test output, approval, applicable rules, changes to the environment, external evidence and remote state separately.

## Existing work

Reconcile the tracker with Git and live PRs. Preserve IDs and history. Number the brief's outcomes and map each to tasks or deferred work. Split the old header into separate Brief and Branch lines. Resolve alternative prerequisites against evidence.

Before trimming notes, verify a copy in the task commit or a separate local evidence commit. Keep its branch reachable and record the SHA as `Prior evidence`. Follow `Resume` references when restarting work. Preserve shared history and recheck old delivery claims. Where independent review is uncertain, mark the task `Recheck` and clear it only after confirming or repeating that review.
