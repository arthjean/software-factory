# Agent Skills

Public collection of Agent Skills and agent definitions used by Arthur across Codex, Claude Code, and other compatible coding agents.

The collection is being rebuilt: skills will live under `skills/` and agents under `agents/claude/` and `agents/codex/`.

## Install

Install from GitHub with the [`skills` CLI](https://github.com/vercel-labs/skills):

```bash
bunx skills add arthjean/skills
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

A typical feature:

```text
/write-brief scroll panes smoothly
/plan-tasks tasks/smooth-scrolling/brief.md
/run-tasks tasks/smooth-scrolling/tasks.md
# read the diff of T1
/accept-task T1
/deliver-tasks tasks/smooth-scrolling/tasks.md
```

Run `/run-tasks` and `/accept-task` again until every task is accepted, and `/plan-tasks` again when the next wave is due. Both files live in `tasks/<feature>/`; rules that apply to every change stay in the repository's `RULES.md`, `AGENTS.md`, or `CLAUDE.md`.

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

## Update

Update every installed skill to its latest version:

```bash
bunx skills update
```

## License

Original material authored by Arthur is available under the MIT License.
