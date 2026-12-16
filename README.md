# Software Factory

Arthur's personal software factory: how he works with coding agents, from a one-page brief to small pull requests. It holds the skills under `skills/` and the agent definitions under `agents/`, for Claude Code, Codex, and other compatible agents.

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

## From idea to pull request

Five skills take a feature from an idea to small pull requests. You stay in the loop at two points: when the brief is written, and when you accept each task.

| Command | What it does |
|---|---|
| `/write-brief <feature>` | Asks you the questions that matter, one at a time, then writes a one-page brief: why, outcome, what done means, what is out of scope. |
| `/plan-tasks <brief>` | Splits the brief into the next wave of tasks, `T1`, `T2`, and so on, each small enough to review in one sitting. |
| `/run-tasks <tasks.md> [T1 ...]` | Implements and verifies each task, commits it on its own branch, and lists what is ready for you to review. |
| `/accept-task T1` | After you have read the task's diff, a fresh agent reviews it again, then the task lands or comes back with what blocks it. |
| `/deliver-tasks <tasks.md>` | Opens one pull request per accepted task, written for a human reader, and closes the feature once the brief holds. |

### Step by step

Everything runs in one session. The example is a feature called `smooth-scrolling`.

**1. Write the brief.**

```text
/write-brief scroll panes smoothly
```

Answer the questions. The agent writes `tasks/smooth-scrolling/brief.md`.

**2. Plan the tasks.**

```text
/plan-tasks tasks/smooth-scrolling/brief.md
```

The agent writes `tasks/smooth-scrolling/tasks.md` with the first wave of tasks and what each one depends on.

**3. Run the tasks.**

```text
/run-tasks tasks/smooth-scrolling/tasks.md
```

Always the same command, with no task numbers: the agent takes every task that is ready, runs independent ones in parallel, follows the dependencies, and goes on until nothing else can start. A task that fails its own proof is marked blocked, and the tasks that depend on it wait. It ends with the list of tasks waiting for your review.

**4. Review, then accept.**

Read the diff of a task, then:

```text
/accept-task T1
```

A fresh agent reviews it a second time. Nothing blocking: the task lands. A problem: the task goes back to `todo` with the finding written under it, and the next `/run-tasks` fixes it. Do the same for each task waiting for review.

**5. Repeat 3 and 4** until every task of the wave is accepted.

**6. Deliver.**

```text
/deliver-tasks tasks/smooth-scrolling/tasks.md
```

The agent opens one small pull request per accepted task. To watch CI and review until a pull request merges, type `/steward` on its branch.

**7. Next wave.** In a new session, run `/plan-tasks` on the same brief, then start again at step 3. When nothing is left, `/deliver-tasks` checks the brief one last time and marks the feature delivered.

The loop is always the same: run, review, accept, deliver. You step in only to review and accept. Rules that apply to every change stay in the repository's `RULES.md`, `AGENTS.md`, or `CLAUDE.md`, not in the brief.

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
