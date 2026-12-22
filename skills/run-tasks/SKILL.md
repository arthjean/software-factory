---
name: run-tasks
description: "Use when asked to run tasks.md or work through specific task IDs (T1, T2). Verify, review and repair each result before human acceptance."
argument-hint: "[tasks.md path] [T-ids]"
---

# run-tasks

Run: $ARGUMENTS

Work through the requested IDs or every ready task. Read the brief and repository guidance, including the rules on the trusted base. Use [the shared checks](references/checks.md) on entry, after dependency changes and before reporting. Keep all work local and leave acceptance and publication to the user.

## Keep the run moving

- Start `todo` tasks once every dependency is `to review` or further along. Recheck readiness after each result. A named ID still needs its prerequisites. A pending external condition blocks only work that actually needs it.
- Coordinate from the main checkout. Only the coordinator writes `tasks.md`. Set `running` before work. On resumption, check existing branches and workers first to avoid duplicate work.
- Start the feature branch from the default branch if needed. Give each task a fresh worker, even after a closely related task. Resume a worker only for the same task. Inspect its result yourself.
- Pass the worker only the brief, task, prerequisites, base, rules and checks, with the engineering bar: the code is the only source of truth, and the approach is the most rigorous, state-of-the-art one that holds up, never the quickest by default, without over-engineering. Give rules and references as files to open, images included, by absolute path (a worktree does not hold `tasks/`), since a summary loses detail. The worker decides within its task without asking another agent for permission, and lists other work it notices instead of doing it.
- Give each change its own worktree based on just its prerequisites. Record newly discovered dependencies. A proof needs a clean checkout of its target. A wait only needs access to its source.
- Run independent work together within available capacity. Serialize overlapping edits and heavy builds when they compete for disk or memory. Keep benchmarks on a quiet machine. Record interference that limits the result.
- Retry safe commands, repair failures and take conservative, reversible decisions within the brief without asking. Queue questions for the end. If a necessary choice contradicts the brief, requires new authority, credentials or a human-only action, mark just that task `blocked` and continue. Ask immediately only when no useful work can proceed and the answer is necessary. Respect prior denials.
- Amend the plan when the work shows it wrong or incomplete (a bug found, a better approach, an incompatibility, a missing step), as [plan-tasks](../plan-tasks/SKILL.md) describes, and run the new tasks in the same run. Report each amendment in the inbox, with the work noticed that the brief does not need.
- Tell the user in a sentence what you are starting, then in one line each time a task finishes, the plan changes or something slow launches. A quiet worker is usually planning or waiting on a command: check its processes before stopping it.

## Produce the result

**Change.** Wire behavior into a real entry point, remove replaced paths and use the repo's checks, [as many as the risk calls for](references/checks.md#how-much-to-check). For something people look at, render it, use it as they would and fix what looks worst before the review. For a bug, reproduce the failure first and show the fix at the consumer. Preserve existing checks unless intended behavior changes. Review any change to a check against the trusted version. Commit one task per local branch.

**Proof.** Run the experiment against an identified clean revision. Save the evidence in an empty local commit on a separate proof branch based on that revision. Keep it out of the shipping history. If the repository requires a different evidence location, follow its rule and reference that record. Split any fix into a separate change. A measurement that requires a merged change must wait for integration without holding up acceptance of its prerequisite.

**Wait.** Check the named condition without acting for the user. If absent, mark it blocked and move on. When observed, link the evidence. No synthetic change, commit or PR. Recheck the condition before acceptance.

For a change or proof, put the reason, tested revision or tree, entry point, commands, platform, results, material deviations and open limits in the commit body. Include raw measurements or a durable reference when required. Keep secrets and private logs out. Record CI-only obligations as pending CI in `state.json`. They may wait for publication. A local failure cannot be deferred to CI.

## Review and repair

Before `to review`, run [independent review and repair](references/review.md). Use the same loop when called from acceptance or delivery. Recheck dependent work after a prerequisite changes, including measurements. Keep the task branch when removing a clean worker checkout.

## Inbox

Finish every ready task before asking for decisions. Write the inbox in the user's language; commit messages and pull requests follow the repository's. Lead with blockers. For each ready task, give its ID, short title, review level and a diff or evidence pointer. In two to four short sentences say what changed, what was proved, what is still weak or unchecked, and any consequential choice. Ask only a real outstanding question. Keep logs in Git. State which delivery mode acceptance will trigger. The user can accept IDs or explain their approach in their own words.
