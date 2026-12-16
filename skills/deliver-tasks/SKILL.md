---
name: deliver-tasks
description: "Deliver accepted tasks (T1, T2, ...) as small pull requests, one task each, written for a human reader, and close the feature once its brief holds. Use when asked to deliver, ship, or open the pull requests for accepted tasks."
argument-hint: "[tasks.md path] [T-ids]"
---

# deliver-tasks

Deliver: $ARGUMENTS

Turn `accepted` tasks into pull requests a maintainer reads in one sitting, then close the feature when nothing is left. Invoking this skill authorizes pushing the task branches and opening their pull requests; merging stays with the user.

## Cut the pull requests

Take the named tasks, or else every `accepted` task, in dependency order. One task makes one pull request, carrying that task's single commit. Two consecutive tasks share one pull request only when neither makes sense alone and together they still read in one sitting; each keeps its own commit.

Accepted tasks sit in order on the feature branch (the `Branch:` line of `tasks.md`). A pull request's branch points at the feature branch commit of its last task and follows the repository's branch convention. When an earlier task's pull request is still open, base the new one on that branch and say so in its body; otherwise base it on the default branch. A squash or rebase merge rewrites the merged commits, so once a predecessor has merged, rebase the remaining task commits onto the default branch first: each pull request carries only its own commits. Before each push, run the checks the repository requires before a push.

## Write each pull request

The repository's pull request template and writing guide decide the sections and the title format: fill them. Within them, write the way Ghostty's maintainers do:

- The title names the outcome in plain words, not the mechanism.
- The first paragraph says what changes and why, for a reader who never saw the brief or the task. A fix quotes the exact error it ends.
- The proof says what ran, on which platform, and how far it reaches: "reproduced only in a unit test", "left to CI". Take it from the task's commit message, and its `Pending CI:` line from `tasks.md`. A number appears only when it was measured, with what and where.
- A pull request in a chain names the one it follows and the one that comes next.
- Keep it as short as the facts allow: no restated spec, no file tour, no closing summary.

Issues are linked with a non-closing reference. The commits and the body carry no AI attribution.

## Record

Under each delivered task, add `PR: <link>` and set `Status: delivered`.

## Close the feature

When every task is `delivered` and `## Later` is empty, walk the brief's Done-when lines: each one gets its evidence (a pull request, a test, an observed check) or is reported as still unproven. Add a `**Delivered:** <date>, <pull requests>` line under the brief's title only when every line holds.

## Finish

Report one line per pull request (link, title, base, tasks), then the Done-when lines still unproven. To watch CI and review until a pull request merges, the user types `/steward` on its branch.
