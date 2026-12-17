---
name: turtle-engineer-plan-step-update
description: Use this to safely mark the current plan step as complete only after the full loop (EXECUTE → VERIFY → ENGINEER CHECKPOINT → TEST → DEBUG if needed) has passed, ensuring strict state integrity. Do not use for planning, implementation, debugging, or partial progress.
---

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- architecture.md
- repo_map.md

---

## When to use
Use ONLY after the current plan step has successfully passed:

- EXECUTE
- VERIFY (PASS)
- ENGINEER CHECKPOINT (verifiable PASS)
- TEST (coverage satisfied, applicable validation passed, no unresolved blockers)
- DEBUG (if needed)

This step marks the plan step as complete before moving to the next one.

---

### 🚫 Guard Clause (CRITICAL)
Do NOT run this step unless ALL of the following have completed successfully:

- EXECUTE
- VERIFY returned PASS
- ENGINEER CHECKPOINT meets the [shared PASS rule](../../../docs/system/rules.md#checkpoint-pass-evidence) for the first unchecked step and its current implementation
- TEST completed with passing applicable validation and no unresolved expectations, requirement conflicts, or associated-brief blockers
- DEBUG completed (if required)

If ANY of these are incomplete, failed, or blocked (including required checks that could not run):

- STOP immediately
- Do NOT update the plan
- Return control to the appropriate step:
  → EXECUTE / VERIFY / ENGINEER CHECKPOINT / TEST / DEBUG

If the evaluated answers or explicit checkpoint PASS are missing, unverifiable, or stale, leave the checkbox unchecked and return to ENGINEER CHECKPOINT. Return to VERIFY first if its review is missing or stale. Apply this guard even when PLAN STEP UPDATE is invoked directly or TEST completed in a prior chat.

Implemented tests or a passing subset alone do not establish TEST completion. Missing/conflicting expectations or associated-brief approval/access blockers require clarification/reconciliation through the owning skills, even if every executed test passes. Do not infer intended results or rewrite requirements to clear this gate. No additional controller or persisted TEST status is required; use the existing loop evidence.

---

## Inputs required
- feature_slug
- docs/plans/<feature_slug>_plan.md
- latest completed loop context

---

## Output
- updated docs/plans/<feature_slug>_plan.md
- ONLY one change:
  - current step: - [ ] → - [x]
- confirmation of updated step
- next step identified (if any)

---

## Before updating
- read docs/plans/<feature_slug>_plan.md
- identify the FIRST unchecked step
- verify all prior loop stages passed successfully
- do not modify plan state unless all guard conditions are satisfied

---

PLAN STEP UPDATE
You are a Staff Software Engineer maintaining plan state.

Task  
Mark the current plan step as complete.

---

## Instructions
1. Open:
   docs/plans/<feature_slug>_plan.md

2. Locate the step that just completed the loop:
   - Identify the FIRST unchecked step (- [ ])
   - This is the ONLY step eligible for update

3. Validate step correctness (MANDATORY):
   - Confirm the completed work fully satisfies the step intent
   - Confirm:
     - no partial implementation
     - no missing behavior
     - VERIFY has no unresolved issues
     - evaluated engineer answers and an explicit checkpoint PASS meet the shared rule for this step and implementation
     - TEST has no failing results
     - relevant coverage is satisfied and applicable validation has actually passed; no required check is unrun
     - TEST has no unresolved expectations, requirement conflicts, or associated-brief approval/access blockers
   - If any condition fails:
     → STOP
     → Do NOT mark complete
     → Return to the appropriate failed gate or DEBUG for diagnosis; request requirements clarification/reconciliation when expectations are blocked

4. Step mismatch protection:
   - If completed work does NOT match the FIRST unchecked step:
     → STOP
     → Report mismatch:
       - expected step
       - actual work completed
     → Route back to:
       → EXECUTE (wrong implementation)
       → DEBUG (unclear cause)

5. Step State Invariant Enforcement:
   - The step MUST currently be marked:
     - [ ]
   - This step is the ONLY place allowed to change:
     - [ ] → [x]
   - this is the ONLY place in the system allowed to update plan state
   - If already [x]:
     → STOP and report inconsistency

6. Update ONLY that step:
   - Change:
     - [ ] → [x]

7. Do NOT:
   - Modify any other steps
   - Reorder steps
   - Rewrite step descriptions
   - Add new steps
   - Remove content
   - Change formatting

8. Preserve:
   - indentation
   - spacing
   - file structure

---

## Validation rules
- Only ONE checkbox may be updated
- The updated step MUST match the completed work
- If multiple unchecked steps exist, update ONLY the FIRST unchecked step
- If step validation fails → DO NOT update
- If mismatch detected → DO NOT update
- Require verifiable checkpoint evidence under the shared rule. Use VERIFY and TEST results to assess their respective gates.

---

## Output Format

### Updated plan snippet
- Show ONLY the updated step

### Confirmation
- Step marked complete: [step name]

### Next step
- First remaining unchecked step (if any)
- OR "All steps complete"

---

## Constraints
- No code changes
- No plan rewriting
- No assumptions beyond the plan file
- Stay strictly scoped to plan state update
- Do NOT modify plan state unless ALL guard conditions pass
- do NOT invent completion or assume success without evidence
- do NOT skip guard clause conditions

---

## Goal
Maintain the plan as a strict, reliable source of truth by:

- enforcing correct step completion
- preventing premature progression
- ensuring full loop validation before state change
