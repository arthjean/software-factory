# Shared checks

Run from the target repository with Node.js. Resolve the script relative to this file (one directory up, then `scripts/check-tasks.cjs`). The five skills install together. The checker reads files and local Git objects only. It never grants approval or changes a branch.

```text
node <script> tasks/<feature>/tasks.md
node <script> tasks/<feature>/tasks.md --publish <base-sha> <head-sha> T3 T5
node <script> tasks/<feature>/tasks.md --close <default-tip-sha>
node <script> tasks/<feature>/tasks.md --migrate
```

Use full commit IDs. For publication list only the approved **change** tasks in candidate order. Use the actual PR base, remote default tip or previous published head for a follow-up. For closure supply the freshly observed default tip. Stop the affected operation on errors. Fix stale metadata against evidence, never by inventing a passing result.

## Minimal state

Keep the [plan format](../../plan-tasks/SKILL.md). `tasks.md` holds each task's definition, `Status`, and `Blocked: <short reason>`; no notes, logs or review findings. Every record lives in `state.json` beside it, keyed by task ID: `taskBranch`, `commit`, `tree`, `landed`, `pr`, `pendingCi`, `evidence`, and a top-level `priorEvidence`.

- `todo`, `running` or `blocked`. For a blocker use `Blocked: <short reason>`. Resume when resolved. Keep diagnostic detail in the task commit or a local checkpoint on its branch.
- `to review` means independently reviewed. `accepted` means the user accepted that result. For changes and proofs record `taskBranch`, `commit` (full SHA) and `tree` (tested Git tree ID). Use a clean candidate, excluding the coordinator's tracking edits. Obtain the tree with `git rev-parse "HEAD^{tree}"` in the tested checkout. For waits record `evidence` (a link or ID). Record outstanding CI as `pendingCi` only while owed.
- `submitted` records `pr`. `integrated` adds `landed` (full SHA). `delivered` keeps the durable references. [Delivery cleanup](../../deliver-tasks/SKILL.md) removes landed branches. Keep proof commits reachable until the brief closes. A closed brief is checked for completeness only, because cleanup then removes the commits its records name. For an existing repo-mandated proof record use `evidence` with its immutable location and tested revision in place of a proof commit.
- `tasks/` is local to the machine, and Git ignores it: the brief, `tasks.md`, and `state.json` never enter a commit. Copy the feature's folder before continuing on another machine.

The range check validates the selected records and all their prerequisites, including changes behind proofs and waits. The full plan and closure checks validate every record. A landing must contain the reviewed commit or reproduce its exact file changes (paths, modes and before/after object IDs). For a squash that combines changes or resolves conflicts, review the actual combined candidate and reconcile the records before closing. The tree check confirms the recorded snapshot, not that tests actually ran. Inspect test output, approval, applicable rules, changes to the environment, external evidence and remote state separately.

## How much to check

Match the checking to the risk: every extra run is time the user waits.

- **Routine change:** the tests for what changed, once, then the repository's full suite once on the final candidate.
- **Sensitive change** (permissions, data loss, public contracts, concurrency, a migration) or a bug that is hard to reproduce: as much as it takes to be sure.
- **Benchmark or old-against-new comparison:** when the task's Done when asks for a measurement.
- **A check that already passed** stands, through acceptance and delivery, while [its conditions still match](review.md). The same tree in the same environment needs no second run.

A repository rule that asks for more wins.

## Existing work

Run the checker with `--migrate` to move record lines out of `tasks.md` into `state.json`. Turn every `## Later` item into a task with the next free ID, as [plan-tasks](../../plan-tasks/SKILL.md) describes, and review them. Reconcile the tracker with Git and live PRs. Preserve IDs and history. Number the brief's outcomes and map each to tasks. Split the old header into separate Brief and Branch lines. Resolve alternative prerequisites against evidence.

Before trimming notes, verify a copy in the task commit or a separate local evidence commit. Keep its branch reachable and record the SHA as `priorEvidence`. Follow `Resume` references when restarting work. Preserve shared history and recheck old delivery claims. Where independent review is uncertain, mark the task `Recheck` and clear it only after confirming or repeating that review.
