---
name: write-skill
description: Write, rewrite, shorten, or review an agent skill (a SKILL.md and its files). Use when the user asks to create a skill, turn a workflow, a correction, or this conversation into one, fix a skill that fires at the wrong time or is not followed, or update one for a newer model.
---

Write a skill a current model can use on a task its author never saw. Current models plan, pick a method, and test their work without being told, so a skill earns its length through what they lack: the user's opinions, the facts no file reveals, and a clear finish line. The usual failure is a skill that says too much. It collides with the user's request and the project's own rules, and it holds the model to a method when a better one was available.

Read [`references/format.md`](references/format.md) when you choose the frontmatter, the invocation, or the file layout: it holds the limits and what differs between Claude Code, claude.ai, and Codex. Read [`references/sources.md`](references/sources.md) when the user questions a rule, or when you update a skill for a newer model.

## Start from evidence

A skill fixes something the model gets wrong or cannot know. Find that first:

- In this conversation: what the user corrected, explained twice, or rejected.
- In the repository and its history: the procedure as it really runs, the scripts it already has, the fixes that came back.
- With neither, run a typical task without the skill and read what came out wrong.

Then check that a skill is the right home:

| What you found | Where it goes |
|---|---|
| Knowledge or a procedure needed on some tasks | A skill |
| A fact every session in the repository needs | `AGENTS.md` |
| A rule that must hold every single time | A hook, a permission rule, or a CI check |
| A mistake that a script or a document causes | A fix to that script or document |
| A need that will not come back | A prompt |
| A gap in what an existing skill covers | An edit to that skill |

When another home covers the whole need, or already does, propose that and wait for the answer before writing any skill, even though the user asked for one. A skill that repeats `AGENTS.md` or warns about a broken script costs attention and guarantees nothing. When only part of the need belongs elsewhere, write the skill for the rest and recommend the other fix. When the model already does the task well unaided, say so and stop there.

Look up what you can check yourself. Ask the user only for what changes the result and lives in their head: taste, scope edges, which actions need a yes. Leave a gap visible as an open point instead of filling it with an invented rule.

## What a skill carries

1. **The goal and its reason.** The reason lets the model handle the cases you did not list.
2. **Done.** A finish line the model can check itself, best as something it can run: a script, a failing test, a number to beat, a reference to compare with. Then leave the route open. Given only a goal and a score, a model can find an approach the author would never have written down.
3. **Gotchas.** Facts that contradict a reasonable assumption ("staging returns 200 even when the webhook failed; read `payment_events`"). They are the most valuable lines in a skill, and most good skills start as a few lines and one gotcha.
4. **Opinions.** What this user or team prefers where a competent peer could choose otherwise, named precisely.
5. **Stops.** The exact actions that wait for a yes. A broad category makes the model hold routine work.

Hand over things instead of describing them: a script for work that must come out the same each time, a template to copy, a real file that shows the wanted result.

**Match the freedom to the risk.** Write exact, ordered steps when the order or the completeness matters, as in a release, a migration, or a deletion. Everywhere else, give the goal and the constraints.

## What to cut

Run the **deletion test** on every line: would the model do the wrong thing without it? If not, delete the line. These usually fail:

- A method the model would choose anyway, and general advice on doing the job well.
- Checking rituals: "double-check your work", a review after each step, a second look at what a tool just confirmed. One check of the finished work against its finish line is enough.
- Mandatory subagents and fixed roles. Say when delegating is worth it and let the model divide the work.
- "Think hard", "be thorough", "be careful": effort is a setting, and these words only add cost.
- Capitals and absolutes (MUST, NEVER, CRITICAL). The model applies them too widely. Write a normal sentence that says when the rule applies and why.
- What the repository, a `--help`, or `AGENTS.md` already says.
- Examples that pin the answer to one shape. Keep them for an exact output format.
- Writing rules made to save words ("sacrifice grammar"): they make replies hard to read.
- Workarounds for an older model, and dated facts nobody will update.

## Lines that pay for themselves

Add one of these only when the skill's task calls for it:

- **How much to check.** Current models test a lot unprompted, and the user waits for it. Cap routine work ("run the affected tests once, the full suite once at the end") and lift the cap for a risky change or a bug that is hard to reproduce.
- **Work people will look at.** No test judges a page, a chart, or a scene. Ask for a fresh subagent to critique the first draft, a set number of rounds, and a closing note on what is still weak.
- **Several sources.** Ask what does not match between them.
- **Scope.** Ask the model to list other work it notices and leave it alone.
- **Several agents.** Say that another agent's objection is a claim to verify, not a reason to stop.
- **Driving a screen.** Describe the controls: what a drag, a scroll, or a shortcut does.
- **Long runs.** Give the real time limit, and ask for a short update at each major new part.

## Name and description

Decide who starts the skill. Let the model start it when it should recognize the need by itself. Reserve it for the user when timing or side effects matter (deploy, send, publish).

For a skill the model can start, the description is all it sees when choosing, so write it as a trigger and not as a summary:

- What the skill does, then "Use when" with one trigger per distinct case, in the words the user really types.
- The main case first, because long listings get cut from the end.
- The nearest neighbor and where the line falls, when another skill could answer the same request.

Name the skill after its task (`write-release-notes`, not `release`): some agents list only the names.

## Files

- `SKILL.md` holds what every run needs, with the most important lines at the top. Aim for one or two screens; past 500 lines, split it.
- A reference file holds what only some runs need. Link it straight from `SKILL.md` and say when to read it: "read `redlining.md` when the document has tracked changes" works, "see also" does not.
- For a script, say whether to run it or read it. Make its errors say what to fix.
- Phrase a rule for the whole task ("run the tests after each edit"), because the file is read once and not again.
- Give each rule one home, and keep one word for one thing.

## Prove it

The author's session hides the gaps, so test in fresh ones. Take two or three requests the user would really type, including one the skill should leave alone. Run a request with the skill and again without it, then compare what came out:

- **It fires** on the right requests and stays quiet on the neighboring one.
- **It changes the result.** Where both runs come out the same, the skill or that part of it is not needed.
- **It is followed.** When a run ignores a line, look for a conflict or a vague condition before writing it louder.

Fix the cause in general terms. Pasting the failing case into the skill makes the test pass and helps no other task. After two rounds, stop and report what still fails.

Match this to the change: a wording edit needs no run, a new skill needs the comparison, and a skill that can deploy or delete is tested where it can do no harm. When runs would be long or costly, ask first. For a measured benchmark, hand over to `skill-creator` or `claude plugin eval` where available.

## Changing an existing skill

Read the whole folder and find what reads it: other skills, a README, scripts. Change what the request or an observed failure points to, and keep the rest. Try deleting or sharpening a line before adding one. For a newer model, look first for lines written around an older one; in Claude Code, `/doctor prompt-audit` finds some of them.

## What to return

The path, what the skill makes the model do differently, what you tested and what happened, and the open points only the user can settle. When something went untested, say so.
