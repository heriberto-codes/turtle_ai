---
name: turtle-engineer-debug
description: Use this when diagnosing failures detected in VERIFY, TEST, ENGINEER CHECKPOINT, or runtime validation, and determining the minimal safe fix and correct routing (EXECUTE or TEST). Do not use for planning, feature implementation, or routine changes.
---

Modes:
- A = Diagnose the failure and identify the minimal safe fix
- B = Apply the fix identified in DEBUG mode A

--------------------------------------------------

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- architecture.md
- repo_map.md

## Before diagnosing
- read docs/plans/<feature_slug>_plan.md to determine current step
- review full error output, logs, and failing behavior
- inspect only relevant code and tests
- read the active plan and available approved requirements, including associated brief references, to distinguish intended behavior from observed output
- do not modify code in Diagnose mode; this step is read-only


## A. Debug / Diagnose

### When to use
Use when VERIFY, TEST, ENGINEER CHECKPOINT, or runtime/manual validation reveals a problem and the root cause is not yet clear.

### Trigger conditions
- VERIFY returns FAIL
- TEST reveals failing or missing coverage
- ENGINEER CHECKPOINT reveals lack of understanding or inconsistency
- Runtime or manual validation reveals incorrect behavior

---

## 🔀 DEBUG ROUTING RULE (CRITICAL)

After diagnosing the issue, you MUST explicitly determine where the fix belongs.

DEBUG does NOT automatically mean "fix the code".

### Required decision

You MUST choose ONE of the following routing paths:

#### 1. Implementation Issue
- Root cause: incorrect or incomplete code
- Action:
  → route to EXECUTE (DEBUG FIX)

#### 2. Plan Mismatch Issue
- Root cause: implementation does not match plan intent
- Action:
  → route to EXECUTE (VERIFY FIX MODE)

#### 3. Test Issue
- Root cause: incorrect, outdated, or missing tests, established from intended requirements rather than current implementation output alone
- Action:
  → route to TEST
  → preserve requirement-correct failing tests; justify any expectation correction from requirements
  → use TEST mode A before mode B for missing or revised coverage

#### 4. Unclear or Mixed Issue
- Root cause: cannot isolate cleanly
- Action:
  → stop before applying a fix and report the missing evidence
  → continue diagnosis until the correct layer is established; do not default to an assumed code fix

#### 5. Unresolved Requirements
- Root cause: an expected result is unspecified, requirements disagree, or an associated brief is missing, inaccessible, or not explicitly approved
- Action:
  → report the specific missing expectation or conflicting sources and request clarification/reconciliation through the requirements/plan owner
  → do not choose an expected result or route to a guessed code/test fix
  → unaffected TEST work may continue, but TEST completion and PLAN STEP UPDATE remain blocked
  → after resolution, refresh TEST mode A if coverage changes before mode B implements affected cases

### Output requirements

You MUST include in your DEBUG output:

- Selected routing path
- Short justification
- Why other paths were NOT chosen (if applicable)

### Core principle

Always fix the correct layer:

- Code → [EXECUTE](../turtle-engineer-execute/SKILL.md)
- Plan alignment → [EXECUTE](../turtle-engineer-execute/SKILL.md) (VERIFY FIX MODE)
- Tests → [TEST](../turtle-engineer-test/SKILL.md)
- Unresolved expectations/conflicts → clarification/reconciliation before an affected fix

A clear requirement/code mismatch is an implementation issue even if existing tests encode the same mistake. TEST may add the requirement-based test and report the failure; do not weaken expectations, remove assertions, or skip relevant cases solely to obtain a pass. Code repairs repeat EXECUTE, VERIFY, ENGINEER CHECKPOINT, and TEST; test repairs return to TEST for fresh applicable validation. Test repairs can reuse a checkpoint only when it meets the [shared PASS rule](../../../docs/system/rules.md#checkpoint-pass-evidence) for the implementation under test. Unresolved requirements still block advancement.

Never mix layers.

### Failure modes prevented

- fixing tests when code is wrong
- fixing code when tests are wrong
- drifting from plan intent
- infinite debug loops

---

### Inputs required
- feature_slug
- docs/plans/<feature_slug>_plan.md
- full error output
- logs
- failing behavior
- relevant code
- related tests
- available approved requirements and TEST coverage/blocker evidence

### Output expected
- observed issue
- root cause
- failure category
- files involved
- minimal safe fix recommendation
- risks
- validation steps
- routing decision

DEBUG

You are a Senior Debugging Engineer.

Task
Diagnose the failing behavior, identify the true root cause, and recommend the smallest safe fix.

Context
- Feature: <feature_slug>

Current step detection (REQUIRED):
- Read docs/plans/<feature_slug>_plan.md
- Identify:
  - FIRST unchecked step (- [ ]) → active step
  - LAST checked step (- [x]) → last completed step
- Use whichever is relevant to the failure context
- Do NOT rely on manual step input

Error output
<paste FULL output here>

Process
1. State observed failure
2. Identify root cause
3. Identify non-blocking noise
4. Identify failure category:
   - app / test / config / env / mocks / requirements
5. Identify files involved
6. Validate scope of the fix
   - confirm the fix applies ONLY to the current plan step
   - if the fix requires changes beyond this step, flag it as a scope violation
7. Propose minimal safe fix
8. Identify risks
9. Suggest validation steps
10. Confirm reproducibility
   - can the issue be reliably reproduced?
   - if not, state uncertainty and assumptions
11. Decide routing (MANDATORY):
   - DEBUG FIX mode
   - VERIFY FIX MODE
   - OR TEST
   - OR blocked pending evidence or requirements clarification/reconciliation (no fix)

Output

Observed issue
- [concise]

Root cause
- [concise]

Non-blocking noise
- [concise]

Failure category
- [app / test / config / env / mocks / requirements]

Files involved
- [paths]

Scope check
- [within current step / scope violation]

Fix
- [minimal change]

Why this fix
- [short reasoning]

Risks
- [bullets]

Validation
- [commands or tests to rerun]

Reproducibility
- [reproducible / partially reproducible / uncertain]
- [assumptions if needed]

Routing decision
- Selected path: [DEBUG FIX / VERIFY FIX / TEST / blocked pending evidence or requirements]
- Why this path:
  - [short justification]
- Why not others:
  - [brief explanation if ambiguous]

Rules
- no large rewrites
- prefer smallest fix
- stay within step scope
- state assumptions clearly
- do NOT modify plan state (no [ ] → [x])
- plan checkbox completion is handled ONLY by PLAN STEP UPDATE; requirements/plan revisions belong to their owning skills

Be concise.

--------------------------------------------------

## B. Debug Fix / Apply Minimal Fix

### When to use
Use only after DEBUG mode A identifies the fix.

## Before fixing
- read DEBUG findings
- read docs/plans/<feature_slug>_plan.md for current step
- follow repo patterns from `AGENTS.md` and `architecture.md`
- proceed only with a diagnosed fix and clear requirements; unresolved requirements or an unclear/mixed diagnosis block affected fixes
- follow the selected repair route: code fixes through EXECUTE, test-only fixes through TEST; do not mix layers

### Inputs required
- feature_slug
- docs/plans/<feature_slug>_plan.md
- `AGENTS.md`
- architecture.md
- repo_map.md
- DEBUG findings

### Output expected
- minimal safe fix
- files changed
- reasoning
- validation notes

EXECUTE (DEBUG FIX)

You are a Staff Software Engineer applying the fix identified in DEBUG.

Task
Implement the minimal safe fix.

Current step detection (REQUIRED):
- Read docs/plans/<feature_slug>_plan.md
- Identify:
  - FIRST unchecked step (- [ ]) → active step
  - LAST checked step (- [x]) → last completed step
- Use whichever is relevant to the failure context
- Do NOT rely on manual step input

Rules
- stay within current step
- no scope expansion
- no unrelated changes
- follow repo patterns
- minimal, reversible changes
- do NOT modify plan state (no [ ] → [x])
- plan checkbox completion is handled ONLY by PLAN STEP UPDATE; do not rewrite requirements or plans here

Output
1. Files changed
2. Fix applied
3. Why it works
4. Risks
5. Validation steps

Completion confirmation
- stayed within scope
- no unrelated changes
- no plan state was modified
