# Turtle AI State System

Turtle AI has two explicit state systems: an optional Design Workflow State for pre-planning design decisions and the Plan-Driven State System for implementation.

## Foundation context evidence

[Foundation context reuse](rules.md#foundation-context-reuse) uses conversation-local repository/file identity, available contents, and matching SHA-256 evidence for `architecture.md` and `repo_map.md` only. It creates no persisted state or controller. Missing context/evidence or a repository switch requires fresh reads; preserve optional bootstrap. Plans, design/controller artifacts, briefs, gate evidence, Git state, and remote checks remain subject to their existing current-state detection and freshness rules.

## Requirements approval metadata

Requirements briefs live at `docs/briefs/<feature_slug>_brief.md`. Optional `requirements_owner` is `turtle-clarify` or `turtle-ci-cd`; absence means legacy CLARIFY ownership without requiring a metadata rewrite. New CI/CD setup briefs explicitly record their owner. Validate ownership before edits, approval, or handoff; unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation. Titles, subject matter, and slugs do not transfer ownership. CLARIFY dispatches CI/CD-owned briefs to CI/CD without rewriting them, including on indirect ticket fallback; CI/CD routes explicit/legacy CLARIFY briefs back without edits. Consumers route incomplete/materially changed requirements to the resolved owner, never silently change metadata or bypass an associated draft. Inaccessible briefs/ownership remain explicit blockers.

Their `draft`/`approved` status records explicit approval of consolidated requirements, not implementation progress or a third controller state system. A material revision returns the brief to draft and clears current approval metadata until renewed approval. Individual decisions, confirmed glossary terms, and accepted ADRs do not approve the entire brief. CI/CD writes only its authorized brief; it reuses the existing sections, stable feature identity, and approval fields rather than adding another specification file, registry, or controller. Resumption preserves the selected target and valid prior decisions; ambiguous targets/identities must be reconciled before target-specific writing.

A brief-based backlog/planning handoff requires an approved brief with explicit approval evidence and no blocking requirements questions or unverified critical assumptions. Design approval remains independently required when matching design work exists. Brief approval never changes controller state, plan checkboxes, or backlog completion. CI/CD approval establishes setup requirements only, not executed checks, working infrastructure, or deployed state; it recommends a separate BACKLOG invocation and stops. Existing TEST/DEBUG recovery continues through the relevant requirements/plan owner without changing implementation gates or adding persisted state.

## GitHub Issue associations

GitHub owns Issue identity, content, and open/closed state. Optional `turtle-tickets` owns only the selected backlog item's indented `Feature:` stable snake_case identity and verified `Ticket:` Issue URL. These are context/association metadata, not a third Turtle controller, separate registry, or completion state. BACKLOG preserves them; PLAN reconciles saved identity and includes an existing ticket link when creating a new plan, without requiring a ticket or changing an existing plan solely to sync links.

The brief's reconciled feature identity stays canonical when associated. Without a brief, a saved Feature identity survives display-title changes and takes precedence over deriving a new slug. Conflicting brief/Feature/input/artifact identities stop handoff without overwriting metadata or renaming artifacts. Issue closure or Project placement never marks a backlog or plan checkbox complete.

Normal ticket invocation can create/reuse one Issue and save its verified association before implementation; it does not inherit PR finalization gates. Associated brief approval is still required. Preview performs no remote mutations or repository artifact writes. Full success requires GitHub Issue readback and local association readback. Unknown creation outcomes require reconciliation, never an automatic retry. Local association failure preserves the Issue and reports partial success with its known URL for recovery by reuse. Require one active run per feature; no distributed lock or durable attempt ledger is introduced. See the [ticket contract](../../.agents/skills/turtle-tickets/references/ticket_contract.md) for matching and recovery limits.

## Design Workflow State

When `$turtle-design-next` is used, the design source of truth is:

```text
docs/design/<feature_slug>/workflow-state.md
```

The controller owns this file. Design specialists may read it but cannot edit it. Each controller invocation performs exactly one transition and preserves the confirmed section order, section status, selected direction, assembly status, checkpoint status, backlog reference, and plan path.

```mermaid
flowchart TD
A[AUDIT] --> B[SECTION CONFIRMATION]
B --> C[SECTION MOCKUP]
C --> D{USER SELECTION}
D -- Revise --> C
D -- Selected, more sections --> C
D -- All selected --> E[PAGE ASSEMBLY]
E --> F[DESIGN CHECKPOINT]
F -- Changes requested --> C
F -- Explicit approval --> G[BACKLOG]
G --> H[PLAN]
H --> I[STOP BEFORE EXECUTE]
```

The controller pauses rather than inferring section confirmation, direction selection, revision acceptance, final approval, or which workspace to use when multiple active workspaces exist.

Approved design state can authorize backlog creation and planning only. It never authorizes production implementation.

See `docs/system/design-workflow.md` for the full schema and controlled values.

## Plan-Driven State System

The Plan-Driven State System is the implementation control layer of Turtle AI.

All implementation-loop state is derived from one source of truth:

```text
docs/plans/<feature_slug>_plan.md
```

Instead of tracking progress manually, Turtle AI determines the current step, next action, and completion status by reading the plan file.

## State Concepts

| Concept | Description |
| --- | --- |
| Source of truth | `docs/plans/<feature_slug>_plan.md` |
| Active step | First unchecked `[ ]` item |
| Completed step | Most recent checked `[x]` item |
| Step transition | Only via `turtle-engineer-plan-step-update` |
| Completion condition | No unchecked `[ ]` items remain |
| State ownership | Controlled by the plan file |

## State Flow

```mermaid
flowchart TD
A[Plan file: docs/plans/<feature_slug>_plan.md] --> B[Current Step Detector]
B --> C[EXECUTE]
C --> D{VERIFY}
D -- PASS --> E{ENGINEER CHECKPOINT}
D -- FAIL --> H[DEBUG when diagnosis is needed]
E -- Verifiable PASS --> F[TEST]
E -- FAIL --> J[STOP and revisit understanding or implementation]
J -- Technical issue --> H
J -- Retry checkpoint --> E
F --> G{Validation passes without blockers?}
G -- No --> H
G -- Unresolved expectations --> L[Clarify or reconcile through requirements/plan owner]
L -- Resolved, refresh coverage if changed --> F
H -- Code or plan-alignment fix --> C
H -- Test fix --> F
G -- Yes --> K{All required gates passed?}
K -- Checkpoint evidence missing or stale --> E
K -- Other gate incomplete --> D
K -- Yes --> I[PLAN STEP UPDATE]
I --> A
```

Keep the first unchecked step active until PLAN STEP UPDATE. Before TEST or PLAN STEP UPDATE, apply the [checkpoint evidence rule](rules.md#checkpoint-pass-evidence) to the current step and implementation. If a new chat cannot verify the evaluated answers and PASS, repeat the checkpoint. If VERIFY evidence is also missing or stale, return to VERIFY first.

DEBUG is conditional diagnosis, not an unconditional phase. Follow the diagnosed repair route and resolve all failed gates before updating the plan. Code fixes repeat VERIFY, ENGINEER CHECKPOINT, and TEST. Test fixes require fresh applicable test results and checkpoint evidence that still applies to the reviewed implementation.

TEST expectations derive from the active plan and available approved requirements, not solely from observed implementation or existing test output. Associated briefs retain explicit approval safeguards; no brief is required when none is associated and the active plan is clear. Missing/inaccessible/unapproved associated briefs, unspecified expectations, and conflicting requirements block TEST completion. Report the specific blocker and request clarification/reconciliation without automatically choosing a source or rewriting requirements. Unaffected cases may proceed; refresh TEST mode A if resolution changes coverage before implementing affected cases in mode B.

TEST mode A provides a read-only, compact coverage table with sources, relevant selected cases, expected results, mistakes caught, exact test paths and update/add decisions, and significant omissions. Mode B implements only its actionable scope. A clear code mismatch permits the requirement-based test and failure reporting; preserve correct expectations and route code repairs through existing gates. Test corrections require requirement-based justification; TEST never changes feature logic, including for testability.

Test implementation and passing validation are distinct. Report actual checks/results and execution limitations, separating walkthroughs from executed automated checks. PLAN STEP UPDATE requires satisfied coverage and passing applicable validation with no required unrun checks, failing results, unresolved expectations/conflicts, or associated-brief blockers; a passing subset does not suffice. Unclear/mixed diagnosis must not default to a guessed code fix. These are gate evidence in the existing loop, not a new controller, coverage registry, or persisted TEST status schema. Only PLAN STEP UPDATE changes the first unchecked step to checked after all gates pass.

## Current Step Detector Pattern

1. Read `docs/plans/<feature_slug>_plan.md`.
2. Find all checklist items.
3. Treat the first unchecked `[ ]` item as the active step.
4. For `EXECUTE`, `VERIFY`, `ENGINEER CHECKPOINT`, `TEST`, and `DEBUG`, operate on the first unchecked step.
5. For prompts acting on completed work after loop completion, use the most recently checked `[x]` item.
6. If no unchecked steps remain, treat the plan as complete and move to finalization as appropriate.

Do not ask for the current step if it can be derived from the plan file.

## State Reconciliation

If the first unchecked step already appears implemented in the working tree, the plan still controls state.

| Condition | Behavior |
| --- | --- |
| Step already implemented in code | `EXECUTE` may return `already_satisfied`. |
| Step appears complete but is not marked | The step remains unchecked `[ ]`. |
| Verification required | `VERIFY` must review the existing implementation. |
| Testing required | `TEST` still runs if applicable. |
| State update | Only `turtle-engineer-plan-step-update` can change `[ ]` to `[x]`. |

Rules:

- Do not mark steps complete based on code alone.
- Always pass through `VERIFY` and `TEST` before updating state.
- Never skip `PLAN STEP UPDATE`.

This prevents workflow deadlocks and keeps the plan file as the single source of truth when code and plan state are temporarily out of sync.

## Git and Pull Request State

Finalization adds no third Turtle state system. Git owns staging, commits, and published branch refs; GitHub owns PR identity, head/base, open/closed status, and draft state. `$turtle-engineer-pull-request` inspects current evidence and may create one PR after the existing gates, or return an exact matching open PR unchanged. It never writes a PR-state file or changes plan, backlog, design, or feature-record state.

Plan/backlog completion describes completed and understood implementation; it does not mean the change has been pushed, reviewed, approved, or merged. PR creation is optional and does not change those completion markers. Draft creation requires the same gates as ready-for-review creation. Preview may describe committed unpublished work and outstanding gates, but performs no remote writes and cannot establish completion or PR readiness.
