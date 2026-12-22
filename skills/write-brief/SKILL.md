---
name: write-brief
description: "Use when asked to scope a feature, write a brief, or clarify requirements before planning. Interview the user and capture decisions and observable outcomes."
argument-hint: "[feature]"
---

# write-brief

Brief: $ARGUMENTS

Write `tasks/<feature>/brief.md`: one page a person reads in two minutes, holding the intent the code cannot show. The brief says what must be true and why; `plan-tasks` turns it into work later, against the code as it stands then. Rules that outlive the feature live in the repository's `RULES.md`, `AGENTS.md`, or `CLAUDE.md`, and the brief points at them rather than restating them.

## Find the unknowns

1. Read what the feature touches: the code, the repository's rules, and every reference the user named. When comparable source code exists (an upstream project, a sibling feature already built), it is the strongest reference: name it. Open a sketch, screenshot, or marked-up drawing itself, never a description of it. When several sources cover the same thing, look for what does not match between them: each mismatch joins the list below.
2. Run a blind-spot pass: list each assumption you would otherwise make silently. Look hardest at requirements that feel too obvious to write down, user-facing behavior, data and interface changes, platforms, and failure modes. Show the user the list before the first question, so they can add to it.
3. Interview the user one question at a time, most consequential first, through the whole list: the architecture, what the user sees and how polished it must be (a rough first version, or a set number of review rounds), defaults, and how it fails. Give your recommended answer with each question, and settle an assumption from cited evidence instead of asking only when the evidence leaves no real choice. When the list is done, ask what it still misses. When the user cannot be asked (an unattended run), decide from the evidence and mark the decision `(assumed)`.

When the user needs to see alternatives to decide, explore a disposable prototype before settling that choice. Flag unresolved product or architecture decisions that would change the outcome. An assumption never grants permission to publish or make an irreversible change.

The step is done when every assumption is answered by the user, decided from cited evidence, or listed under Unknowns, or when the user ends the interview.

## Write

```markdown
# Brief: <feature>

**Why:** the problem, who has it, and the evidence.
**Outcome:** what the user sees once it ships.
**Done when:**
- C1 The user can ...
- C2 The command returns ...
**Not now:** what a reader would otherwise assume is in scope.
**Decided:** each choice already made, the options it beat, and the evidence.
**References:** code paths, upstream sources, mockups, prior art.
**Unknowns:** each open question, and who or what settles it.
```

Write the brief in the user's language; the field names and C-IDs stay as they are, since the checker reads them. Give each of the 2 to 5 observable outcomes a stable ID (C1, C2, ...), one bullet per outcome. The strongest outcome is one the agent can score by itself: a failing case that must pass, an image to match, or a number to beat, with how it is measured and what must stay the same. Keep optional work under **Not now**. Every line reads plainly to someone who never saw the conversation. A number comes from evidence or the user. The plan, the tests, and the file list belong to the implementing agent, so the brief carries outcomes only.

Save each image the user showed in `tasks/<feature>/` and list its path under **References**, so later agents open the original. Ask for the file when you cannot save it.

A change that reshapes the architecture replaces the **Decided:** line with a `## Decisions` section: each decision with the options considered, the choice, and the evidence behind it.

## Finish

Report the brief's path, leading with the decisions most likely to be overturned and the open Unknowns. The next step is `plan-tasks`.
