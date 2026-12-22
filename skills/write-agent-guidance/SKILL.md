---
name: write-agent-guidance
description: Create, audit, consolidate, and migrate repository instruction chains built on AGENTS.md alone, the one file Codex and Claude Code both read. Use for AGENTS.md, AGENTS.override.md, CLAUDE.md, nested agent guidance, Codex or Claude instruction-scope conflicts, or deciding whether durable guidance belongs in an instruction file, linked documentation, a skill, or mechanical enforcement.
---

# Write Agent Guidance

Build one evidence-backed instruction chain. `AGENTS.md` is the only instruction
file a repository needs: Codex and Claude Code both read it. Optimize for
instruction adherence, not documentation completeness.

Read [the authoring rubric](references/authoring-rubric.md) before evaluating or
changing guidance. It contains the current provider semantics, placement rules,
`CLAUDE.md` migration, and acceptance checks. For the wording of each line
(pointers, completion criteria, negation, pruning), apply the
`writing-for-agents` skill;
this skill owns scope, placement, and provider semantics.

## 1. Fix the scope

Classify the request as:

- **Author or migrate**: inspect, write the requested files, and validate them.
- **Audit or explain**: inspect and report; leave files unchanged.

Resolve the target as global, repository root, or nested subtree. Infer it from
the requested paths and repository boundary. Ask only when choosing the wrong
scope would place durable instructions outside the user's intended authority.

Discover the effective instruction chain with targeted file searches. Include
applicable ancestors and inspect:

- `AGENTS.md` and `AGENTS.override.md`
- `CLAUDE.md`, `.claude/CLAUDE.md`, and `CLAUDE.local.md`, in the target
  directory and above it: any of them hides `AGENTS.md` from Claude Code
- `.claude/rules/**/*.md`
- repository skills (`.agents/skills/`, `.claude/skills/`), for instructions
  that conflict with the chain
- `.codex/config.toml` when fallback names or byte limits matter

Keep global configuration out of scope for a repository request, and keep
repository files out of scope for a global request.

**Complete when:** the target directory, repository boundary, existing
instruction files, and load order for both Codex and Claude Code are explicit.

## 2. Build an evidence ledger

Read only the repository artifacts needed to verify candidate instructions:
manifests, task scripts, CI workflows, architecture documents, generated-file
markers, and the nearest source files. Prefer repository evidence over prose
that may have drifted.

For every candidate rule, record:

1. the behavior it changes;
2. its evidence or explicit user source;
3. its narrowest valid scope;
4. how an agent can verify compliance;
5. the destination selected by the rubric.

Exclude facts an agent can cheaply infer, generic quality advice, temporary task
details, duplicated tool enforcement, secrets, and speculative conventions.

**Complete when:** every retained rule has a source, scope, behavioral effect,
and verification signal.

## 3. Author the canonical chain

Write `AGENTS.md` as a map, not an encyclopedia: a line or two on what the
repository is for, then what the code does not reveal. Use direct, imperative,
repository-specific language. State exact commands and boundaries. Pair hard
guardrails with the safe path or exception. Link to detailed documentation
instead of copying it.

Order content by consequence:

1. critical safety and authorization boundaries, including what the agent does
   without asking and the few actions that stop for the human;
2. exact setup, build, test, and validation commands, and how much to check
   for each kind of change;
3. architecture, ownership boundaries, and gotchas that code does not reveal;
4. scoped workflow and delivery expectations, including what to do with other
   work noticed on the way (list it, leave it alone) and the end-of-run report
   shape;
5. pointers to detailed knowledge.

For the amount of checking, set a cap for routine work (the affected tests once,
the full suite once at the end) and lift it for risky changes and bugs that are
hard to reproduce. Opus 5.6 otherwise checks more than a small edit deserves and
waits for every check.

When several agents work in the repository, write the rules they all follow in
`AGENTS.md` instead of counting on one agent to relay them, and say that an
objection from another agent is a claim to verify, not a reason to stop.

Create nested `AGENTS.md` files only when a rule genuinely applies to a
subtree. Rewrite contradictions as explicit scopes rather than relying on
last-instruction-wins behavior.

Keep each `AGENTS.md` below Anthropic's 200-line target and the combined
Codex project chain below the configured byte limit, 32 KiB by default.

**Complete when:** every line earns always-loaded context and each meaning has
one authoritative location.

## 4. Keep AGENTS.md the only file

Claude Code 2.1.277 and later reads `AGENTS.md` by itself, at the root and in
subdirectories, as long as no `CLAUDE.md`, `.claude/CLAUDE.md`, or
`CLAUDE.local.md` sits in the working directory or above it. A repository
`CLAUDE.md` therefore adds nothing and hides `AGENTS.md`, so write only
`AGENTS.md`.

When the repository already has a `CLAUDE.md`, follow
[the migration steps](references/authoring-rubric.md#migrating-a-claudemd): move
what deserves to stay, then delete the file. In an audit, report the move
instead of making it. A `CLAUDE.local.md` holds someone's private notes: leave
it in place and report that it hides `AGENTS.md`.

Put behavior that only Claude Code needs in `.claude/rules/*.md`, which loads
alongside `AGENTS.md`.

At global scope, Claude Code reads only `~/.claude/CLAUDE.md`. Keep that file,
and keep one canonical source between it and the global Codex `AGENTS.md`.

Treat `AGENTS.override.md` as a parity hazard: Codex may select it instead of
`AGENTS.md`, and Claude Code never reads it. Prefer stable `AGENTS.md` scope for
shared guidance. If an override is required, surface the divergence and make the
intended temporary behavior explicit.

**Complete when:** `AGENTS.md` is the only shared instruction file at every
scope, and nothing above it hides it from Claude Code.

## 5. Compress and verify

Reconstruct the effective chain for the root and every representative nested
working directory. Remove duplicated, stale, generic, conflicting, or
mechanically enforced prose. Confirm that every referenced path and command
exists and that no secret or private local detail entered shared guidance.

Run the skill validator when this skill itself is being changed. For generated
guidance, perform static validation first. Run fresh Codex or Claude sessions
only when the user authorized the associated external execution or cost:

- Codex: ask it to list loaded instruction files in order and summarize the
  effective rules from the root and a representative nested directory.
- Claude Code: run `/context all` and confirm that `AGENTS.md` appears under
  Memory files, run `/doctor prompt-audit` to find outdated or conflicting
  instructions, then verify the effective rules from the same directories.
- Either agent, when it pauses, asks for confirmation, or diverges from the
  request: ask it to name the exact file, quote the instruction responsible,
  and separate what the file requires from its own reading. This locates silent
  or conflicting guidance fastest.

Inspect the final files or diff. Report the canonical source, scopes created,
material rules excluded, and validation evidence. For an audit, report proposed
changes without applying them.

**Complete when:** both effective chains are coherent, within budget, grounded
in repository evidence, and validated to the maximum authorized level.

## Sources

Read the matching source when tuning guidance for that model family; model
defaults change at each release.

- [The new rules of context engineering for Claude 5 generation
  models](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
  (Anthropic, 2026-07-24): lightweight `CLAUDE.md` spent on gotchas,
  progressive disclosure, judgment over worst-case rules, auto-memory,
  `/doctor` rightsizing.
- [Getting the most out of Opus
  5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)
  (Anthropic, 2026-12-21): how much to check by risk, staying on the request,
  independence from other agents, old writing rules to delete.
- [Getting the most out of Opus
  5.5](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/#say-what-done-looks-like-then-let-it-run)
  (Anthropic, 2026-09-22): finish lines, named stops and the end-of-run report
  shape in the instruction file, reasoning nudges to delete.
- [Using GPT-6](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6-astra)
  (OpenAI, GPT-6 Astra guide): sensitivity to `AGENTS.md` and skills, explicit
  precedence, the pause audit, approval after concrete work.
