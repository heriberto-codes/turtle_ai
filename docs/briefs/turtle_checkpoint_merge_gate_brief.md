# Require checkpoint approval before merging

status: approved
feature_slug: turtle_checkpoint_merge_gate
requirements_owner: turtle-clarify
approved_on: 2026-12-16
approval_note: The user explicitly approved the branch-only pilot, separate maintainer verification, revision-specific approval, and enforcement against direct-push bypass.

## Goal and users

Require engineers to demonstrate understanding through Turtle’s engineer checkpoint before their changes can merge into a covered GitHub branch. Give the reviewer enough evidence to confirm the PASS applies to the changes being merged.

## Scope

A GitHub merge safeguard for Turtle checkpoint approval. The pilot covers pull requests targeting `codex/engineer-checkpoint-hardening` in the Turtle AI repository.

## Exclusions

- Classroom workflows, student and teacher roles, and grading.
- Release and deployment changes.
- Rollout to `main` or to repositories that install Turtle.

## Behavior and ownership

Turtle’s current checkpoint evaluates the engineer’s answers and records its verdict in the original conversation. TEST and PLAN STEP UPDATE use that evidence within Turtle. The existing repository CI workflow runs source checks and regressions.

An authorized maintainer who is neither the pull request author nor the engineer whose answers are under review verifies the original evaluated answers and PASS against the current changes. The maintainer records approval for the exact pull request revision. When the maintainer cannot verify the original exchange, or the reviewed implementation has changed, the engineer repeats the checkpoint before merging.

## Acceptance criteria

1. A pull request targeting the pilot branch is blocked from merging when approval is missing, rests on an unsupported claim of PASS, or applies to a different revision.
2. Attempts by the pull request author or the engineer who answered the checkpoint to approve their own evidence leave the gate pending.
3. The checkpoint gate clears when a separate authorized maintainer verifies the original evaluated answers and PASS and approves the current pull request revision. The pull request remains subject to the repository’s other required checks.
4. A new pull request revision requires a new approval. If the reviewed implementation changed, the engineer must pass a fresh checkpoint before the maintainer can approve it.
5. Direct pushes to the pilot branch cannot be used to bypass the checkpoint approval requirement.

## Constraints

Reuse the existing checkpoint questions, evaluations, and PASS criteria. Keep the first rollout small and preserve existing required checks and protections. Before enabling the pilot, verify that the assigned reviewer can inspect the original conversation and that GitHub can enforce the required approval on the pilot branch.

## Open questions

None. The pilot uses a separate authorized maintainer for checkpoint review.

## References

- [Engineer checkpoint requirements](turtle_engineer_checkpoint_brief.md)
- [Checkpoint PASS evidence](../system/rules.md#checkpoint-pass-evidence)
- [Repository CI workflow](../../.github/workflows/repository_ci.yml)
- [Repository CI protection rollout](../guides/repository_ci.md#separate-publication-and-protection-rollout)
