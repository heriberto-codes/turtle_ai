# Verifiable Engineer Checkpoint

## Summary

Turtle requires engineers to resolve the checkpoint questions, including the source review, before testing or completing a plan step. A request to skip the checkpoint repeats the pending question and preserves the engineer’s remaining attempts. [Approved requirements](../briefs/turtle_engineer_checkpoint_brief.md)

## Architecture Impact

- Both TEST modes and PLAN STEP UPDATE apply the shared evidence rule, including when invoked directly. PLAN STEP UPDATE owns the plan checkbox. [Checkpoint evidence rules](../system/rules.md#checkpoint-pass-evidence)
- The checkpoint conversation holds the original questions, answers, evaluations, and verdict. A PASS applies to the repository, plan, active step, and implementation reviewed by VERIFY, including relevant uncommitted changes.

## Decisions

- Reuse a PASS in a new chat only when Codex can independently access the original exchange and match it to the current implementation. Repeat the checkpoint when that evidence is unavailable. [Resume guidance](../guides/planning_workflow.md#resume-existing-work)
- Code and plan-alignment repairs require fresh VERIFY and checkpoint results. A test-only repair can reuse a still-valid PASS and requires fresh test results.

## Test Impact

- VERIFY, ENGINEER CHECKPOINT, and TEST passed for the completed plan step. The 79 repository CI regression tests and the metadata, catalog, local-link, and whitespace checks passed during feature validation. [Completed plan](../plans/turtle_engineer_checkpoint_plan.md#step-by-step-plan)
- Codex trials in a disposable repository covered skip requests, guided retry, mandatory source review, direct calls with missing or stale evidence, and resuming with or without access to the original exchange. The trials also confirmed that a test-only repair reused a valid PASS and reran applicable checks.

## Follow-ups / Accepted Risks

- The security review found that a VERIFY report can omit a reference to the exact source it reviewed. Recording that reference in VERIFY would make it easier to confirm the review when work resumes.
- The separate GitHub merge approval pilot is on hold. [Pilot plan](../plans/turtle_checkpoint_merge_gate_plan.md)
