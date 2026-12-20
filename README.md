# Software Factory

Arthur's personal software factory: how he works with coding agents, from a one-page brief to reviewed changes. It holds the skills under `skills/` and the agent definitions under `agents/`, for Claude Code, Codex, and other compatible agents.

## Install

Install from GitHub with the [`skills` CLI](https://github.com/vercel-labs/skills):

```bash
bunx skills add arthjean/software-factory
```

## Update

Update every installed skill to its latest version:

```bash
bunx skills update -g
```

## From idea to delivery

You make two decisions: what the feature must do and which results you accept. The agent implements, tests, reviews and repairs the work in between.

Install all five skills together. Their [shared checker](skills/run-tasks/references/checks.md) needs Git and Node.js, with no package dependencies.

### Step by step

**1. [Write the brief](skills/write-brief/SKILL.md)**

```text
/write-brief scroll panes smoothly
```

Answer the questions one at a time. Read `tasks/smooth-scrolling/brief.md` and check its numbered outcomes before planning. The brief and the plan are written in your language and stay on your machine: add `/tasks/` to the repository's `.gitignore`.

**2. [Plan the work](skills/plan-tasks/SKILL.md)**

```text
/plan-tasks tasks/smooth-scrolling/brief.md
```

The agent writes `tasks.md`: every task the brief needs, from the first to the last. Each task changes code, proves a result or waits for an external event, and every outcome maps to tasks. Before handing off, a fresh agent reviews the plan against the code, the only source of truth, and against the most rigorous approach that holds up. When the work later finds a bug or a better approach, the agent adds or rewrites tasks and records why in the plan's `Changelog`.

**3. [Run the tasks](skills/run-tasks/SKILL.md)**

```text
/run-tasks tasks/smooth-scrolling/tasks.md
```

With no IDs, the agent runs everything ready, starting a fresh worker per task and running independent work in parallel. Each result gets an independent review. If two different repairs fail for the same reason, that task stops and unrelated work continues.

**4. Review the inbox and [accept results](skills/accept-task/SKILL.md)**

Blockers come first. A ready task looks like this:

> **T1 · Keep the viewport steady · read**
>
> Scrolling up now keeps the same line in view when new output arrives. The replay passed on Windows and Linux. macOS still needs CI.
>
> Commit: `4a9bf21`

Read the diff for `read` tasks or inspect the named test or reference for `trust` tasks. Suggest an alternative in your own words, or accept the results you want:

```text
/accept-task T1 T2 local
```

The agent checks that the results still match what you saw. Sensitive changes get another independent review. A material change comes back to you. Here, `local` keeps the accepted work on your machine.

**5. Repeat steps 3 and 4** as blockers clear and the plan's tasks become ready.

**6. [Deliver the accepted work](skills/deliver-tasks/SKILL.md)**

```text
/deliver-tasks tasks/smooth-scrolling/tasks.md pr
```

This opens a small pull request per change and follows checks and reviews. You decide when to merge. Proofs and external confirmations need no PR.

### Choose a delivery mode

Set a preference such as `Task delivery: pr` in trusted repository guidance. The inbox tells you what acceptance will trigger. Override it for one batch by naming the mode.

| Mode | After acceptance |
|---|---|
| `local` | Keep results local. This is the fallback without an agreed route. |
| `pr` | Open PRs automatically. An explicit `/deliver-tasks` also defaults to PRs without a preference. |
| `direct` | With explicit permission for this repository, fast-forward its default branch after required checks. Repository protections still apply. |

### Resume and close

Repeat `/run-tasks` after an interruption or `/deliver-tasks` to reconcile existing PRs. A PR is `submitted` when opened, `integrated` when its change reaches the default branch and `delivered` when the required evidence holds. Close the brief once every outcome holds on the integrated result.

Delivery cleans up behind itself. Each landing removes its worktrees and branches, locally and on the remote, and syncs your default branch. Closing the brief removes the feature, proof and checkpoint branches. Only the landed work and the `tasks/<feature>/` record remain.

See [shared checks and migration](skills/run-tasks/references/checks.md) for existing plans.

## Third-party skills

Arthur also uses these collections alongside his own.

### [jakubkrehel/skills](https://github.com/jakubkrehel/skills)

Skills by Jakub Krehel that help agents design, build, and review polished interfaces, from UI details and motion to typography, color, accessibility, layout, and interface copy. Arthur uses every skill in this collection.

```bash
bunx skills add jakubkrehel/skills
```

### [mattpocock/skills](https://github.com/mattpocock/skills)

Small, composable engineering skills by Matt Pocock that keep the developer in control. Arthur uses one of them, `diagnosing-bugs`, a disciplined loop for hard bugs and performance regressions, so the command installs only that skill.

```bash
bunx skills@latest add mattpocock/skills --skill diagnosing-bugs
```

### [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill)

Cloudflare's skill that turns a coding agent into a security auditor: it maps the codebase, hunts for vulnerabilities, has independent agents try to disprove each finding, and writes a report of what holds up.

```bash
bunx skills add cloudflare/security-audit-skill --skill security-audit
```

## License

Original material authored by Arthur is available under the MIT License.
