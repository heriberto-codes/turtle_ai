# Engineer checkpoint enforcement

status: approved
feature_slug: turtle_engineer_checkpoint
requirements_owner: turtle-clarify
approved_on: 2026-12-16
approval_note: The user explicitly approved the consolidated requirements after confirming that a new chat must repeat the checkpoint when it cannot verify the evaluated answers and result.

## Goal and users

Require engineers using the standard Turtle AI workflow to demonstrate understanding of the active plan step before advancing. A request to mark questions as passed without answers must leave the comprehension gate incomplete.

## Scope

The engineer checkpoint and the downstream decisions to enter TEST and complete the active plan step.

## Exclusions

- Classroom workflows, student and teacher roles, and grading.

## Behavior and ownership

The current checkpoint contract requires resolution of every asked question and always includes an implementation-grounded code review. The reported interaction declared a PASS and directed the engineer to TEST even though the engineer submitted no answers.

The checkpoint determines whether the engineer's answers meet the existing material-understanding standard. TEST and PLAN STEP UPDATE require a checkpoint PASS for the active step under review. PLAN STEP UPDATE retains ownership of completing the plan checkbox.

To accept a PASS, Turtle must be able to verify the evaluated answers and explicit result for the current plan step and implementation. A bare PASS label or the engineer's assertion that the checkpoint passed does not establish that evidence. If a new Codex chat cannot verify the evaluated answers or the result, the engineer must repeat the checkpoint before the workflow advances. Code repairs follow the existing loop and require a fresh checkpoint after VERIFY passes.

## Acceptance criteria

1. A request to mark all checkpoint questions as passed without answers leaves the current question unresolved, uses no answer attempt, and produces no PASS or TEST handoff.
2. Invoking TEST or PLAN STEP UPDATE without verifiable checkpoint evidence for the current step and implementation stops advancement and leaves the plan step unchecked. A PASS for an earlier step or superseded implementation does not clear the gate.
3. A new chat with missing evaluated answers, a missing result, or only an unsupported claim of PASS requires a fresh checkpoint. A new chat that can verify the evaluated answers and PASS for the current step and implementation may use the prior result.
4. The engineer can earn a PASS by resolving the checkpoint questions, including the mandatory code-review question, through the existing bounded answer and recovery flow.

## Constraints

Preserve the current phase order, active-step selection, and bounded recovery flow. Align the affected skill procedures and shared system documents when the contract changes.

## Open questions

None.

## References

- [Engineer checkpoint](../../.agents/skills/turtle-engineer-checkpoint/SKILL.md)
- [TEST](../../.agents/skills/turtle-engineer-test/SKILL.md)
- [Plan step update](../../.agents/skills/turtle-engineer-plan-step-update/SKILL.md)
- [Shared checkpoint rules](../system/rules.md#engineer-checkpoint)
