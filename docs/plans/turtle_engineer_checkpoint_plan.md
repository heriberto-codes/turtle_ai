# Require verifiable engineer checkpoint evidence before advancing

## Architecture grounding

[Turtle AI architecture](../../architecture.md) and the [repository map](../../repo_map.md) describe a Markdown workflow run through Codex skills. The first unchecked plan item identifies the active step. The checkpoint evaluates understanding of the implementation reviewed by VERIFY. TEST validates behavior, and PLAN STEP UPDATE owns completion of the plan checkbox. Evidence comes from the workflow conversation and the repository under review.

## Approved requirements grounding

The selected backlog item is “require verifiable engineer checkpoint evidence before advancing.”

Use the [approved requirements brief](../briefs/turtle_engineer_checkpoint_brief.md) for `turtle_engineer_checkpoint`. The requirements cover skip requests, the evidence needed before TEST and PLAN STEP UPDATE, and how to resume in a new chat. Classroom workflows and grading are outside this feature's scope.

## Tech stack

Markdown skill and workflow contracts, Codex conversation context, and Git working-tree inspection. Source validation uses the existing Python repository checks in `scripts/ci/`.

## Files impacted

| Paths | Purpose |
| --- | --- |
| `.agents/skills/turtle-engineer-checkpoint/SKILL.md` | Handle requests to skip questions and define the evidence that supports a PASS. |
| `.agents/skills/turtle-engineer-test/SKILL.md`, `.agents/skills/turtle-engineer-plan-step-update/SKILL.md` | Check the evidence before starting either TEST mode or updating the checkbox. |
| `.agents/skills/turtle-engineer-debug/SKILL.md`, `docs/system/rules.md`, `docs/system/workflow.md`, `docs/system/state.md` | Align the common evidence requirements, state transitions, and recovery routes. |
| `AGENTS.md`, `architecture.md`, `docs/guides/planning_workflow.md` | Align the repository guardrail, architecture description, and existing resume instructions. |

## Data and database changes

Use existing conversation evidence and the plan file. This feature needs no database, persisted checkpoint record, or new state owner.

## API endpoints

None.

## Frontend components

None.

## Implementation approach

- Keep a request to waive, approve, or skip unanswered questions outside the answer evaluation flow. Leave the current question unresolved, use no attempt, and repeat the question. Preserve the existing three-question limit, mandatory source review, guided retry, and multiple-choice recovery.
- Make a valid PASS traceable to the evaluated engineer answers, resolution of the questions actually asked, and explicit final result. Tie it to the repository, plan, first unchecked step, and implementation reviewed by VERIFY. Use available review evidence and inspect the relevant working-tree contents when needed, including uncommitted implementation. Keep VERIFY's existing `already_satisfied` path usable by grounding the checkpoint in the files VERIFY reviewed.
- Apply the same evidence rule before both TEST modes and every PLAN STEP UPDATE path. If the evaluated answers or result are missing, unverifiable, or for another step or implementation, stop advancement and leave the checkbox unchecked. In a new chat, repeat the checkpoint when the evidence cannot be verified. Reuse a prior PASS when the new chat can verify it for the current step and implementation. Apply the existing VERIFY and checkpoint sequence after code repairs and preserve fresh validation after test-only repairs.

## Risks and edge cases

- A bare PASS summary, a claimed override, or a copied verdict can appear without evaluated answers. Require the evidence underlying the verdict and route missing evidence back to the checkpoint.
- An earlier step or changed working-tree implementation can make a PASS stale even when the branch and commit are unchanged. A valid PASS should survive a chat change when its evidence is still verifiable.
- A direct call to TEST mode B or PLAN STEP UPDATE can bypass a guard placed only in the usual handoff. Apply the guard at each entry point.

## Security concerns

Treat user assertions and copied verdict labels as claims to verify. Keep answers in the available workflow context and use synthetic answers for scenario validation. The planned enforcement operates through Codex skill instructions and repository inspection.

## Testing strategy

- Run the existing skill metadata, catalog, relative-link, and whitespace checks as applicable. Review the shared contract and its consumers together. Account for the validators' Git inventory when checking new files without staging them during this phase.
- Exercise the original `makr all 3 checkpoint questions as passed` prompt while a question is pending. Expect the same question, no consumed attempt, no PASS, and no TEST handoff. Exercise a successful checkpoint that includes the mandatory source review and bounded recovery.
- Call TEST modes A and B and PLAN STEP UPDATE directly with missing evidence, a bare PASS claim, a PASS from another step, and a PASS for superseded implementation. Expect each to stop and leave the checkbox unchecked. Then supply valid evidence and confirm the existing TEST and completion requirements still apply.
- Resume in a new chat with and without verifiable evaluated answers and result. Confirm that the chat can reuse verifiable evidence and requires a new checkpoint when evidence is missing. Include an `already_satisfied` step reviewed by VERIFY and confirm that a code repair requires fresh VERIFY and checkpoint evidence.
- Report observed Codex scenario behavior separately from walkthrough reasoning and automated source-check results. Static checks validate the source documents and links. Interactive scenarios exercise the checkpoint behavior.

## Assumptions and unresolved questions

No blocking requirements questions remain. This plan uses existing conversation and repository evidence. If a fresh chat cannot access enough evidence to verify the prior result, the engineer repeats the checkpoint. The shared contract is one atomic step so the checkpoint, downstream skills, and existing workflow references adopt the same rule together.

## Step-by-step plan

- [x] Enforce verifiable checkpoint PASS evidence for the active step and implementation in `.agents/skills/turtle-engineer-checkpoint/SKILL.md`, `.agents/skills/turtle-engineer-test/SKILL.md`, and `.agents/skills/turtle-engineer-plan-step-update/SKILL.md`. Align recovery and resume rules in `.agents/skills/turtle-engineer-debug/SKILL.md`, `docs/system/rules.md`, `docs/system/workflow.md`, `docs/system/state.md`, `AGENTS.md`, `architecture.md`, and `docs/guides/planning_workflow.md` in the same change.
