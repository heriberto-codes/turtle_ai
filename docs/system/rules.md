# Turtle AI Global Rules

These rules protect the workflow from partial execution, unclear ownership, and invalid state transitions.

## Foundation context reuse

This rule applies only to `architecture.md` and `repo_map.md`. Read this section when loading those inputs for each skill invocation; it does not require reading every system document or following every foundation link.

1. Resolve the current repository root and each applicable foundation file's identity (resolved root plus repository-relative file path). On every skill invocation, check a SHA-256 content fingerprint for each present file using available standard-library tooling. Hash only these two files; timestamps, size, or a remembered digest alone cannot establish reusable context.
2. Reuse a file's contents only when they remain available in the current conversation and prior comparison evidence binds those exact contents to the same repository/file identity and matching current digest. On unchanged reuse, emit only repository/file identity and digest evidence, not the full document again. Evaluate each file independently.
3. Otherwise read fresh contents and establish matching evidence. A fresh session, compaction losing contents, missing prior fingerprint evidence, a changed fingerprint, or a repository switch requires a fresh read. A switch requires fresh context even if filenames and digests match another repository. Never recover contents from a digest.
4. Bind the digest to the contents actually read: read one byte snapshot, compute SHA-256 from that snapshot, decode it as UTF-8 for context, and retain its repository/file identity and digest in the conversation. Recheck the current file's digest after the read before treating that context as current. Do not attach a separately obtained digest to unrelated contents. A mismatch invalidates reuse; obtain a fresh matching snapshot. If edits keep the file unstable, report that current context could not be established and use the skill's existing stop/routing rule.
5. If fingerprint checking fails, attempt a fresh read rather than claiming reuse. A successful fresh read can supply the current invocation's context; without matching digest evidence it cannot authorize later reuse. If required contents cannot be obtained, report the limitation and follow the owning skill's existing stop/routing rule. Preserve each skill's optional/missing-file behavior: AGENTS may run first without either file; ARCHITECTURE may precede the map; REPO MAP requires AGENTS and architecture, and may create its absent output. Existing design-skill missing-context fallbacks remain available.
6. After editing a foundation file, prior contents/evidence no longer qualify. Obtain the edited contents and matching fingerprint evidence before later reuse; an edit or successful write alone does not establish that evidence.

Fingerprints are temporary conversation evidence, not authorization, comprehension, workflow state, or a persistent cache. Add no cache file, registry, helper dependency, or state controller. Lost evidence falls back to a read.

This allowance does not cover `AGENTS.md`, skill procedures, shared system documents (including this rule), active plans, changing code, briefs, design artifacts/approvals, gate evidence, Git state, or remote checks. Preserve every phase's existing reads, inspections, current-step detection, approvals, comprehension gate, single-writer ownership, and freshness checks for those inputs. Read linked detail only as needed for the current phase; foundation reuse cannot establish a passed gate.

## Requirements handoff

- CLARIFY owns general requirements briefs, confirmed terminology, and qualifying ADRs. CI/CD owns its setup briefs and writes only that artifact. Neither writes backlog items, implementation plans, design approval, controller state, or production configuration during requirements work.
- Validate optional `requirements_owner` before edits, approval, or handoff: `turtle-clarify` and `turtle-ci-cd` are supported; absence means legacy CLARIFY. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation. Do not infer ownership from subject matter/slug, silently transfer it, rewrite legacy briefs solely to add metadata, or create duplicates to bypass it.
- Route incomplete/materially changed requirements to their resolved owner. CLARIFY stops and recommends CI/CD for CI/CD-owned briefs, including indirect ticket fallback; CI/CD routes explicit/legacy CLARIFY briefs back without edits. Inaccessible/unknown ownership remains a blocker. Ticket contracts stay unchanged.
- A brief-based handoff requires explicit approval of the consolidated requirements and no blocking questions or unverified critical assumptions. Individual choices do not approve the whole brief. Material requirements revisions reset the brief to draft, clear current approval metadata, and require renewed approval. Associated drafts cannot be bypassed through another source path.
- BACKLOG preserves existing item text/status and links the approved brief; PLAN reads and retains the same requirements and relevant ADR references.
- For brief-based handoffs, use the brief's reconciled `feature_slug` before design lookup or plan path selection. A backlog title cannot override it; missing, invalid, or conflicting identity stops the handoff without silently renaming artifacts.
- Requirements approval does not replace design approval or authorize implementation. Conflicts between a brief and approved design stop handoff for reconciliation through the owning skills.
- Existing ideation and approved-design paths remain supported; CLARIFY is optional.

## CI/CD requirements boundary

- Resolve one repository-wide or application/service target before target-specific writing. Resume its existing identity and authorized brief; preserve valid decisions and reconcile conflicts first.
- Respect existing providers. GitHub without CI receives a GitHub Actions recommendation needing confirmation; missing applicable hosting is a separate developer choice. Other providers retain explicit support limits. Consult current official documentation for provider advice and keep critical evidence gaps draft.
- Default recommendations are automatic checks and a deliberate developer production release action after required checks. Automatic production deployment requires explicit selection; manual triggering and environment reviewer approval are separate capabilities to verify for the relevant account/repository.
- Record missing commands as prerequisites, explain non-applicable deployment sections, and specify observable verification/recovery with limits. Never retrieve secret values or `.env` contents; record credential names/purposes and necessary permissions only.
- Setup approval does not prove executed validation, configured infrastructure, deployment, or recoverability. Recommend BACKLOG separately and stop; never automatically invoke another phase or shortcut gates. No configuration/test edits, installations, provisioning, permission/credential changes, workflow/release/rollback execution, merging, release publication, or completion-state changes belong to CI/CD requirements assessment.

## Optional ticket associations

- TICKETS handles one explicitly or unambiguously selected existing backlog item; it never defaults to the first unchecked item. A sufficiently detailed standalone item needs no brief/plan, but associated brief approval cannot be bypassed.
- Only TICKETS establishes/repairs Feature and Ticket association metadata. BACKLOG preserves it; PLAN reconciles saved identity and retains an existing ticket link in newly created plans. None of these links approves requirements/design/implementation or completes a checkbox.
- Reconcile feature identity before writes; display titles and Project membership do not define identity. GitHub owns Issue state, with no new Turtle controller or registry.
- Reuse verified matches across open and closed Issues unchanged. Title-only candidates require confirmation; conflicts, incomplete evidence, and uncertain outcomes block creation until reconciled. Never automatically repeat creation or delete an Issue to recover from a local save failure.
- Normal invocation authorizes its named create/reuse and local association when clear. Preview performs no remote mutations or repository artifact writes. Full success requires Issue and saved association readback; report partial/unconfirmed outcomes honestly.
- One active run per feature is required without automatic coordination across chats/computers. Ticketing does not synchronize existing Issues/plans, manage Projects or labels/assignees/milestones, perform Git finalization, or automatically invoke another skill.

## Step State Invariant

| Constraint | Description |
| --- | --- |
| Active step remains unchecked | The current step stays `[ ]` during the loop. |
| Completion gating | A step is marked `[x]` only after the full loop passes. |
| Loop order enforcement | `EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE`; use DEBUG for recovery when needed. |
| Single write authority | Only `turtle-engineer-plan-step-update` can change `[ ]` to `[x]`. |
| Scope of work | `EXECUTE`, `VERIFY`, `ENGINEER CHECKPOINT`, and `TEST` operate on the first unchecked step. |

Rules:

- Never mark a step complete during `EXECUTE`, `VERIFY`, `ENGINEER CHECKPOINT`, `TEST`, or `DEBUG`.
- Always complete the full loop before updating plan state.
- Do not skip any required stage in the loop; DEBUG is conditional recovery.

## Requirement-grounded TEST

- Expected results come from the active plan and available approved requirements. Discover associated briefs from plan/backlog references and retain explicit approval safeguards. No associated brief is required when a clear active plan is sufficient; a missing, inaccessible, or unapproved associated brief must be surfaced as a blocker.
- Implementation and existing tests show setup, execution paths, and existing coverage; observed output alone does not justify an intended result.
- TEST mode A is read-only and maps relevant behaviors to requirement sources, selected normal/boundary/invalid/failure cases, expected results, and mistakes caught in a compact table. Reuse existing coverage, retain exact test paths and update/add decisions, and explain significant omissions. Select minimal cases by risk, without exhaustive categories or required mutation tooling.
- A clear requirement/code mismatch permits the agreed test in mode B and requires honest failure reporting and implementation recovery. Preserve the correct expected result.
- Unspecified or conflicting expectations require clarification/reconciliation before affected tests. Do not automatically prioritize plan or brief or rewrite either in TEST/DEBUG. Continue unaffected work, but block TEST completion until every relevant issue is resolved. Refresh mode A when resolution changes coverage before mode B implements it.
- Never weaken expectations, remove assertions, or skip relevant cases solely to pass. Test corrections require requirement-based justification.
- TEST owns tests only; stop before feature logic changes, including changes for testability, and follow the implementation repair route.
- Implemented tests are not passing validation. Report actual checks, results, execution limitations, failures, and unresolved blockers; distinguish walkthroughs from executed checks and never claim an unrun check passed. Existing sufficient coverage needs no mode B, but still requires applicable validation evidence.
- PLAN STEP UPDATE rejects failing validation, required unrun checks, and unresolved TEST expectations/conflicts or associated-brief blockers even when every executed test passes. Keep the step unchecked; add no controller, coverage registry, or persisted TEST status schema.

## Debug Routing

When something fails, identify what is actually wrong before changing anything.

| Problem | Fix |
| --- | --- |
| The code contradicts clear requirements | Preserve requirement-correct tests and fix code through the implementation path. |
| The implementation does not match the plan | Adjust the code to match the plan. |
| The test is incorrect under intended requirements | Fix the test through TEST with requirement-based justification. |
| Requirements are unspecified, conflicting, or unavailable/unapproved | Request clarification/reconciliation; block affected fixes and completion while unaffected TEST work may continue. |
| The cause is unclear or mixed | Continue diagnosis; stop before a guessed code/test fix. |

Rules:

- Do not guess. Identify the root cause first.
- Do not change multiple layers at once.
- Fix only what is actually broken.
- Code or plan-alignment fixes return through EXECUTE, VERIFY, ENGINEER CHECKPOINT, and TEST. Test fixes return to TEST and require fresh applicable validation results.
- Resolve failed gates before PLAN STEP UPDATE. Reuse prior checkpoint evidence after a test-only fix only if it still meets the [PASS rule](#checkpoint-pass-evidence).

## Engineer Checkpoint

`ENGINEER CHECKPOINT` is a required comprehension gate before moving forward.

The engineer must be able to explain:

- what was implemented
- why it works
- how it fits into the system

If the engineer cannot demonstrate materially correct understanding after the bounded retry and multiple-choice recovery flow:

- stop the workflow
- do not proceed to `TEST` or `PLAN STEP UPDATE`
- revisit the implementation

Rules:

- This step enforces understanding, not correctness.
- Passing `VERIFY` does not guarantee passing `ENGINEER CHECKPOINT`.
- A request to waive or mark questions as passed leaves unanswered questions unresolved. A waiver alone uses no attempt. Repeat the current prompt and keep the checkpoint pending.
- Initial mistakes do not block progress when the engineer resolves the material misunderstanding during the bounded checkpoint.
- Confidence is tracked for reflection but does not determine the verdict.
- The engineer is the source of truth, not the AI.

### Checkpoint PASS evidence

Before either TEST mode or PLAN STEP UPDATE, use the original checkpoint messages in the current conversation or prior conversation history that Codex can independently access with the original sender roles. Verify both of the following against that exchange and the current repository:

- The engineer's answers and the checkpoint evaluations show that every asked question resolved, including the mandatory code review, and the checkpoint issued an explicit PASS.
- The result belongs to the same repository, plan, first unchecked step, and implementation reviewed by VERIFY. Compare the reviewed sources or diff with the relevant current working-tree contents, including uncommitted changes. Code or plan-alignment repairs require fresh VERIFY and checkpoint results.

A claimed override, a bare PASS, or a user-supplied copy of a prior exchange is insufficient on its own. This applies to full pasted transcripts, screenshots, and exported chat files. A new chat may reuse the PASS when the original exchange is available through conversation history and the result applies to the current step and implementation. If that evidence is missing, unverifiable, or stale, stop advancement, leave the step unchecked, and repeat ENGINEER CHECKPOINT. Return to VERIFY first if its review is missing or stale.

## Required Loop

Always follow this sequence:

```text
EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE
```

`DEBUG` branches from failures when diagnosis is needed and routes back to the appropriate repair phase. It is not required on a successful pass through the loop.

`PLAN STEP UPDATE` is required. A step is not complete until it runs.
