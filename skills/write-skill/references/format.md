# Format, limits, and invocation

Reference for [`write-skill`](../SKILL.md). Checked on 2026-12-23 against the pages listed at the end. Product limits move: when one decides a choice, check the current page.

## Contents

- [Folder](#folder)
- [Frontmatter](#frontmatter)
- [Who starts the skill](#who-starts-the-skill)
- [How a skill lives in the context](#how-a-skill-lives-in-the-context)
- [Claude Code features](#claude-code-features)
- [Checks](#checks)
- [Pages](#pages)

## Folder

```text
skill-name/
  SKILL.md             required
  references/*.md      read when a condition in SKILL.md is met
  scripts/*            run, not read
  assets/*             copied or filled in for the output
  agents/openai.yaml   optional, for Codex and ChatGPT
```

- Follow the layout the repository's other skills already use.
- Link every reference file directly from `SKILL.md`. A file reached through another reference may be read only in part.
- Give a reference file over 100 lines a table of contents.
- Use forward slashes in paths, and name an MCP tool in full with its server.
- List the packages a script needs. Do not assume they are installed.

## Frontmatter

The opening `---` is the first line of the file. When the YAML does not parse, Claude Code still loads the body but drops every field, so the skill stops firing and shows no error. Quote a description that contains a colon followed by a space.

| Field | Rule |
|---|---|
| `name` | At most 64 characters: lowercase letters, digits, hyphens. Same as the folder. No `claude` or `anthropic` in it. |
| `description` | At most 1,024 characters, third person or imperative, no XML tags. |

These six fields work everywhere: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Any other field makes a claude.ai upload or an API package fail. Claude Code accepts more, and ignores a misspelled field in silence. The ones worth knowing:

| Claude Code field | Use |
|---|---|
| `disable-model-invocation: true` | Only the user can start the skill. |
| `user-invocable: false` | Only the model can start it: background knowledge. |
| `argument-hint`, `arguments` | Show and name what the user types after the skill's name. |
| `paths` | Activate only for files matching a pattern. |
| `disallowed-tools` | Block tools while the skill is active. |
| `context: fork`, `agent` | Run in a separate subagent. It does not see the conversation, so the skill must contain the whole task. |
| `model`, `effort` | Override the session. Leave them out unless a test shows the need: levels do not carry over from one model to the next. |
| `hooks` | Enforce a rule while the skill is in use. |

`allowed-tools` grants permission; it does not restrict. List the narrowest commands that work, such as `Bash(git status *)`.

## Who starts the skill

| | Claude Code | Codex |
|---|---|---|
| Model and user (default) | nothing to set | nothing to set |
| User only | `disable-model-invocation: true` in the frontmatter | `policy.allow_implicit_invocation: false` in `agents/openai.yaml` |

- A skill used by both products needs both settings.
- In Claude Code, a user-only skill costs no context until it is called, but no other skill can call it either.
- In Claude Code, each listed description costs context on every turn. The whole listing gets about 1% of the context window, and past that the least used skills lose their description. One entry is cut at 1,536 characters.
- Codex CLI 0.176.0 and later lists names and locations only. The model picks a skill from its name, so the name must describe the task.

## How a skill lives in the context

- Claude Code inserts `SKILL.md` once, when the skill starts, and does not read it again. Rules that hold for the whole task must be phrased that way.
- After the conversation is summarized, Claude Code keeps the first 5,000 tokens of each skill, within 25,000 tokens for all of them. What matters most goes at the top.
- A script costs only its output. A reference file costs nothing until it is read.

## Claude Code features

These do nothing on claude.ai or through the API:

- `` !`command` `` at the start of a line or after a space runs before the model reads the skill, and its output takes the command's place. A command that fails cancels the whole skill, so add `|| true` where a non-zero exit is normal.
- `$ARGUMENTS`, `$0`, or a named argument receives what the user typed. With no placeholder, the text is added at the end of the skill.
- `${CLAUDE_SKILL_DIR}` is the skill's own folder. Use it to call a bundled script.
- `${CLAUDE_PLUGIN_DATA}` is a stable folder for a plugin skill that keeps data between runs.

For a setting that differs by user, such as a channel or an account, have the skill ask once and store the answer in a file. Keep secrets out of it.

## Checks

- `claude plugin validate <skills folder>` finds frontmatter that does not parse.
- `claude plugin eval` runs test prompts with and without a plugin. `skill-creator` does the same for a single skill, with a page to compare results.
- `/skill-doctor` shows what each skill costs and how often it is used.
- Try a new skill in a new session. For a skill that will be used with several models, test the smallest one too: it needs more guidance.

## Pages

- [Extend Claude with skills](https://code.claude.com/docs/en/skills), Claude Code docs
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), Claude Platform docs
- [Build skills](https://developers.openai.com/codex/skills), OpenAI docs
- [Agent Skills specification](https://agentskills.io/specification)
