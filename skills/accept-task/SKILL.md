---
name: accept-task
description: "Use when the user explicitly accepts or approves tasks by ID (T5, T6), or suggests an alternative to a reviewed result. Only acceptance authorizes integration."
argument-hint: "[T-ids] [local|pr|direct]"
---

# accept-task

Accept: $ARGUMENTS

Identify the feature, task IDs and exact results shown in the inbox. Resolve ambiguous IDs before acting. Read the brief, trusted rules and [shared checks](../run-tasks/references/checks.md). A suggestion or an alternative is feedback. Evaluate it against the code, adjust if warranted and show the result again. Change only what it names, marks on a screenshot included: the rest of what the user saw stays, and every Done when still applies. Turn a broad remark ("make it nicer") into specific changes and list them with the result. Only explicit acceptance of identified results authorizes integration.

Handle accepted IDs in dependency order. A prerequisite needs human acceptance or a later state. Hold only affected IDs if a prerequisite is missing. Approval applies only to the named IDs.

## Validate what the user saw

- Confirm the reviewed revision, tested tree and evidence still apply. For unchanged routine work, reuse the completed independent review and its checks. Require a fresh independent pass for [sensitive changes](../run-tasks/references/checks.md#how-much-to-check), missing review evidence or changed results. Inspect the final integrated candidate, including conflict resolutions, against the trusted rules.
- For changes, replay only the task commit onto the current local feature branch in isolation. If the base changed, compare the effective diff, recheck affected behavior and refresh the evidence before integration. Fast-forward the feature branch only if its tip is still the expected base. Keep the approved branch and commit references current.
- For proofs, check the measurement against the intended version. For waits, confirm the condition still holds. Neither requires merging a branch.
- If a check, review or integration fails, invoke [review and repair](../run-tasks/references/review.md) in this run. Keep going through technical fixes. If the result materially changes, return it to `to review` with a short explanation for the user. Wait for fresh acceptance before publishing it.

Set `accepted` only for results that pass. Record the approved revision and any outstanding CI. Run the shared check again. Continue straight into [deliver-tasks](../deliver-tasks/SKILL.md) for just these IDs using the announced mode or the user's explicit override. A local or deferred batch stays local. If no mode was agreed, deliver `direct`: acceptance authorizes it. Report one line per outcome and any unresolved evidence.
