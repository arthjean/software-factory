# Agent Guidance Authoring Rubric

Use this rubric to decide what belongs in an instruction chain and to preserve
equivalent behavior across Codex and Claude Code.

## Contents

- [Provider semantics](#provider-semantics)
- [Placement test](#placement-test)
- [Authoring test](#authoring-test)
- [Migrating a CLAUDE.md](#migrating-a-claudemd)
- [Acceptance checks](#acceptance-checks)

## Provider semantics

### Codex

- Codex loads instructions once per run.
- Global discovery selects the first non-empty
  `$CODEX_HOME/AGENTS.override.md` or `$CODEX_HOME/AGENTS.md`.
- Project discovery walks from the project root to the working directory. In
  each directory it selects at most one file in this order:
  `AGENTS.override.md`, `AGENTS.md`, then configured fallback names.
- Files are concatenated root to leaf. Nearer project guidance appears later.
- The combined project chain stops at `project_doc_max_bytes`, 32 KiB by
  default.
- Current GPT models follow `AGENTS.md` and skill instructions closely; unclear
  or conflicting guidance can make them pause early and leave work unfinished.

Sources: [OpenAI, Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md);
[OpenAI, Using GPT-6](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6-astra)

### Claude Code

- Since version 2.1.277, Claude Code reads `AGENTS.md` directly when no
  `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists in the working
  directory or above it. One such file is enough to hide every `AGENTS.md`
  loaded at launch.
- `~/.claude/CLAUDE.md`, a managed `CLAUDE.md`, and `.claude/rules/` do not count
  for that check and load alongside `AGENTS.md`.
- At session start it loads each `AGENTS.md` and `.claude/AGENTS.md` from the
  working directory and the directories above it. It loads a nested one when it
  opens a file there with the Read tool, provided that subdirectory has no
  `CLAUDE.md` of its own. A rule that must hold earlier belongs at the root.
- It does not read `AGENTS.override.md` or `AGENTS.local.md`.
- The Project instructions setting in `/config` changes this behavior:
  `claude-md-and-agents-md` reads both files, `claude-md` ignores `AGENTS.md`.
- `@path` imports work inside `AGENTS.md` and still consume context, but Codex
  sees them as plain text: use a link for shared guidance.
- Contradictory instructions may be followed arbitrarily. Anthropic recommends
  fewer than 200 lines per instruction file.
- Use `.claude/rules/` for modular or path-scoped Claude-only rules and skills
  for task-specific procedures.

Source: [Anthropic, How Claude remembers your project](https://code.claude.com/docs/en/memory)
(read on 2026-12-22)

## Placement test

Keep a candidate only when it is durable, changes agent behavior, is not cheap
to infer, has a narrow valid scope, and can be checked. Then place it once:

| Candidate | Destination |
|---|---|
| One-off task constraint | Current prompt |
| Preference or fact learned incidentally during work | Claude Code auto-memory, not `AGENTS.md` |
| Personal default across repositories | Global `AGENTS.md` for Codex, `~/.claude/CLAUDE.md` for Claude Code, from one canonical source |
| Shared durable repository rule | Root `AGENTS.md` |
| Subtree-specific rule | Nested `AGENTS.md` |
| Claude-only rule, path-scoped or not | `.claude/rules/*.md` |
| Long architecture or policy knowledge | Linked repository documentation, or the code that states it (tests, schemas, mockups) |
| Repeatable task procedure | Skill |
| Objective invariant | Test, type, linter, hook, or CI |
| Codex runtime setting | `.codex/config.toml` or another Codex surface |

Reject:

- repository tours that duplicate discoverable structure;
- generic advice such as "write clean code" or "be careful";
- reasoning nudges such as "think carefully" or "think step by step": current
  models already reason before replying, and depth is an effort setting;
- word-saving rules for replies ("sacrifice grammar", telegraphic style): they
  make Opus 5.6 replies hard to read;
- sediment gates ("ask before", "confirm first") written to restrain an older
  model, unless they protect an irreversible or externally visible action;
- worst-case absolutes ("never write multi-line comments") where a pointer to
  the local standard ("match the surrounding code's comment density") lets the
  agent judge each case;
- exhaustive style rules already enforced by tooling;
- guessed commands, architecture, ownership, or product behavior;
- contradictory layers that depend on model precedence;
- temporary work state, credentials, PII, and machine-specific paths in shared
  repository guidance.

## Authoring test

Grade every retained line:

1. **Specificity**: name the exact behavior, boundary, command, or artifact.
2. **Fidelity**: preserve semantic strength; do not infer bans or permissions
   from a preference, observed pattern, or unmentioned alternative.
3. **Scope**: state where the rule applies.
4. **Actionability**: give the preferred action, not only a prohibition.
5. **Safe path**: for a guardrail, name the valid alternative or exception.
6. **Evidence**: tie factual claims to repository artifacts or user authority.
7. **Verification**: identify an inspectable completion signal.
8. **Uniqueness**: keep the meaning in one authoritative location.
9. **Context value**: remove the line if the agent behaves the same without it.
   The test is model-relative: rerun it when the models change.
10. **Model neutrality**: where Codex and Claude defaults diverge (when to stop,
    how much to delegate, how deep to verify, reply style), state the target
    behavior once in shared guidance instead of correcting one model's quirk.

Prefer concise headings and short rules. Explain rationale only when it prevents
misapplication. Put consequential guidance before lower-risk conventions.

## Migrating a CLAUDE.md

Handle each repository `CLAUDE.md` or `.claude/CLAUDE.md`, nested ones included,
by what it holds:

| Content | Action |
|---|---|
| Only `@AGENTS.md`, a symlink to it, or a sentence pointing at it | Delete the file |
| An import plus Claude-only behavior | Move that behavior to `.claude/rules/*.md`, then delete the file |
| Shared rules | Run each through the placement test, move what passes to the `AGENTS.md` of the same scope, then delete the file |

Delete a file only once every rule it held is moved or named as dropped in the
report. Remove a `SessionStart` hook that prints `AGENTS.md`: it would load the
content twice.

Some sessions still read only `CLAUDE.md`: a version before 2.1.277, the setting
`claude-md`, or the built-in plugin that reads `AGENTS.md` disabled. When you
find evidence of one, report it and recommend the update or the setting.

## Acceptance checks

- The canonical source and all effective scopes are named.
- Every command, linked file, and import target exists.
- The amount of checking is stated for routine and risky changes.
- No `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` hides an `AGENTS.md`
  from Claude Code, or the report names the one that does.
- Any `@path` import inside `AGENTS.md` is acyclic.
- No effective chain contains duplicated or contradictory meanings.
- Shared guidance contains no secret, PII, or private machine-only detail.
- Each `AGENTS.md` remains below the 200-line target.
- The combined Codex project chain remains below its configured byte limit.
- Root and representative nested directories produce the intended effective
  rules in fresh sessions when live validation is authorized.

Do not assume guidance improves performance. Recent empirical work reports
mixed outcomes: one study found higher inference cost without general success
gains, while another associated `AGENTS.md` with lower median runtime and token
usage. Anthropic removed over 80% of Claude Code's system prompt for its
Claude 5 generation models with no measurable loss on its coding evaluations.
Favor non-standard practices that agents cannot infer, and use representative
A/B tasks when the performance impact matters.

Sources:
[Gloaguen et al., 2026](https://arxiv.org/abs/2602.11988);
[Lulla et al., 2026](https://arxiv.org/abs/2601.20404);
[Anthropic, The new rules of context engineering for Claude 5 generation models](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/).
