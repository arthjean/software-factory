# Sources and reasons

Reference for [`write-skill`](../SKILL.md): why each rule holds and where it comes from. Read on 2026-12-23. When a rule matters and the model is newer than the ones named here, read that model's own guide before relying on it.

## Contents

- [Why short](#why-short)
- [Goal and finish line](#goal-and-finish-line)
- [Structure that now costs more than it gives](#structure-that-now-costs-more-than-it-gives)
- [Checking and review](#checking-and-review)
- [What makes a skill worth having](#what-makes-a-skill-worth-having)
- [Testing a skill](#testing-a-skill)
- [Where the sources disagree](#where-the-sources-disagree)
- [Source list](#source-list)

## Why short

- Anthropic removed over 80% of the Claude Code system prompt for Claude 5 models with no measurable loss on its coding evaluations. It found it had overconstrained the model, in the system prompt and in skills. [S2]
- Instructions from the system prompt, skills, and the user collide inside one request, and the model spends thought on the conflict. [S2]
- Skills work best as light guides that carry opinions and knowledge particular to a person, a team, or a product. [S2]
- Because a skill is reused so widely, a rule that is too specific will be wrong for some of its tasks. [S3]

## Goal and finish line

- Asked only for a strong chess engine within an hour, Opus 5.6 trained a small neural network in every run without being told to, and won 98 of 100 games against the engines Opus 5.5 built. The author doubts it would have happened with the steps spelled out. The advice that follows: give a score, a failing test, or a number to beat, and keep the rest open. [S1]
- Give the goal, the reasons, and the completion criteria. Prescribe steps only when their order or completeness matters. For a rule you keep, say when it applies and why. [S4]
- Hand over the drawing, sketch, or screenshot itself. For design work, a mockup in code carries more than a description. [S1] [S2]

## Structure that now costs more than it gives

Measured by Anthropic on a small support-desk benchmark with 44 tickets, so read the sizes as illustrative [S4]:

| Added instruction | Cost per ticket | Gain |
|---|---|---|
| Look the order up again after any refund | about +23% | none |
| A reviewer on every tool call | about +89% | none |
| Fact-finding must go to a specialist subagent | about +55% | none reported |
| "Be extra careful on every ticket" | about +11% | none reported |

- MUST and IMPORTANT are applied too widely by current models. Keep the rule as a normal sentence. A rule that cannot be broken belongs in a deny rule, a hook, or a CI check, because a written rule is still up to the model. [S5]
- Asking the model to write out its reasoning is unnecessary and can cause a refusal on Opus 5.5. [S4]
- Examples narrow what current models explore. [S2]
- "Sacrifice grammar" and similar rules make Opus 5.6 replies hard to read. [S1]

## Checking and review

- Opus 5.6 checks its work more than Opus 5.5 and waits for the checks, so some tasks take longer. The article gives a cap for routine work and an exception for risky changes and bugs that are hard to reproduce. [S1]
- Check finished work against clear criteria, send back specific failures, and limit retries. [S4]
- For visual work, reviewers that did not build it judge the draft. Cap the rounds, for example at two, and ask what is still weak or unchecked. [S1]
- Asking what does not match between several documents shows errors in them and whether the model read them. [S1]
- Opus 5.6 sometimes stops when another agent objects, even wrongly. Tell it to think independently. [S1]
- Describe the controls of an app the model drives. Otherwise it learns them at the cost of screenshots. [S1]

## What makes a skill worth having

- The gotchas section holds the most useful content of a skill. Most of Anthropic's best skills began as a few lines and a single gotcha. [S3]
- Skills that verify a product had the most measurable effect on output quality at Anthropic. [S3]
- The best skills do one kind of job. Those that straddle several confuse the agent. [S3]
- The description tells the model when to use the skill. It is not a summary. [S3]
- Scripts let the model spend its effort on what to do next instead of rewriting the same code. [S3]

## Testing a skill

- Compare fresh sessions with and without the skill, and measure separately whether it starts and whether the result is right. Context left over from writing the skill hides its gaps. [S6]
- Start from the failures seen without the skill, and write just enough to fix them. [S7]
- Never paste a failure into the prompt. Fix the cause, and keep some cases aside to detect a fix that only suits the test. [S8]

## Where the sources disagree

- **Forceful wording.** The platform guide [S7] suggests "MUST" when a rule is missed, and `skill-creator` suggests "pushy" descriptions. The newer articles [S4] [S5] show that strong wording is over-applied. This skill follows the newer ones: name the cases precisely instead of insisting.
- **Checklists and examples.** [S7] recommends step checklists and example pairs. [S2] and [S4] found that both constrain current models. This skill keeps them for fragile procedures and exact formats.
- **Whether to have this skill at all.** [S7] says Claude knows the skill format without a "writing skills" skill. That is why `SKILL.md` covers what to put in and leave out, and the format sits in its own reference.

## Source list

- [S1] [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/), claude.dev, 2026-12-21
- [S2] [The new rules of context engineering for Claude 5 generation models](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/), claude.dev, 2026-07-24
- [S3] [Lessons from building Claude Code: How we use skills](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/), claude.dev, 2026-06-03
- [S4] [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/), claude.dev, 2026-12-08
- [S5] [Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/), claude.dev, 2026-12-16
- [S6] [Extend Claude with skills](https://code.claude.com/docs/en/skills), Claude Code docs
- [S7] [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), Claude Platform docs
- [S8] [Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/), claude.dev, 2026-09-28
