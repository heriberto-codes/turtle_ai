# Requirements-grounded Turtle Tests Implementation Plan

feature_slug: turtle_test_requirements

Selected backlog item: strengthen turtle-engineer-test with requirements-grounded coverage

## Architecture grounding

Turtle is a repository-scoped Markdown workflow protocol with 27 skills, not an application runtime. Follow [architecture.md](../../architecture.md), [AGENTS.md](../../AGENTS.md), and [repo_map.md](../../repo_map.md). Skill instructions define procedures; shared system documents define cross-skill contracts. Preserve the first-unchecked-step model, separate TEST review/implementation modes, comprehension gate, existing recovery routes, and sole completion authority of PLAN STEP UPDATE.

There is no backend/frontend framework, router, API, database, authentication/session system, or deployment service. Durable workflow context lives in Markdown artifacts; some gate evidence lives in conversation. Validation uses contract inspection, scenario walkthroughs, metadata/reference checks, and Git diffs; there is no existing automated contract-test suite or CI.

## Approved requirements and design grounding

The [requirements brief](../briefs/turtle_test_requirements_brief.md) is approved on 2026-12-01 with explicit user approval and no open questions. Its filename, canonical identity, supplied slug, and selected backlog association agree. No associated ticket, relevant ADR reference, existing feature plan, or matching design workspace was found. No design approval gate applies to this handoff.

Implement requirement-grounded expectations, relevant boundaries/invalid inputs/failure states, the compact coverage table, and safeguards against weakening tests. Clear requirement/code mismatches produce requirement-based tests and reported failures. Missing or conflicting expectations block affected tests and TEST completion while unaffected work can continue. An approved brief remains optional when no brief is associated and the active plan supplies clear expectations.

## Tech stack

Existing Markdown skill contracts and system/reader documentation, inspected with local repository tools. No new frameworks, dependencies, application code, persistent state format, mutation-testing tool, or test infrastructure. No third-party runtime behavior needs external documentation for this plan.

## Files impacted

- `.agents/skills/turtle-engineer-test/SKILL.md`: expectation sources, relevant case selection, coverage table, mode B safeguards, and honest failure/blocker reporting.
- `.agents/skills/turtle-engineer-debug/SKILL.md`: requirement-grounded distinction between code and test issues; unresolved requirements must not trigger a guessed implementation fix.
- `.agents/skills/turtle-engineer-plan-step-update/SKILL.md`: unresolved TEST expectation/conflict blockers prohibit completion even when executed tests pass.
- `docs/system/workflow.md`, `docs/system/rules.md`, and `docs/system/state.md`: align TEST behavior, recovery, and completion evidence without new phases or state.
- `architecture.md`: clarify the distinction between evidence of existing implementation and intended test behavior, and summarize the updated validation contract.
- `docs/guides/planning_workflow.md`: explain the implemented TEST review output, missing/conflicting expectations, and failure recovery.

The approved brief and backlog are read-only inputs. The skill count, paths, ownership model, README overview, and repository map remain accurate without structural changes; review them for consistency rather than adding unrelated edits. Preserve release history, assets, and completed feature records.

## Data / DB changes

None. Retain existing plan/brief paths and metadata. Add no controller, coverage registry, or persisted TEST status schema.

## API endpoints

None. No external service calls or integrations are required.

## Frontend components

None. The user-facing output is the existing skill conversation and its compact Markdown coverage table.

## Implementation approach

- Read the active plan and its available approved requirements to establish intended results. Discover the associated brief from existing plan/backlog references as needed, retaining current approval safeguards. Use implementation and existing tests to understand setup, execution paths, and coverage; do not treat their output as the sole oracle. Remove contradictory wording that says to base expectations on actual implementation. Keep the distinction local to validation rather than changing unrelated repository-truth rules.
- In mode A, map relevant behaviors to requirement sources, selected normal/boundary/failure cases, expected results, and mistakes caught. Include invalid inputs where applicable, explain significant omissions, retain exact test paths and update/add decisions, and reuse existing coverage. Case selection stays minimal and risk-based, without mandatory exhaustive categories or mutation tooling. Mode A remains read-only.
- Distinguish three cases explicitly: a clear requirement contradicted by code, an unspecified expectation, and conflicting requirement sources. For clear mismatches, mode A identifies the test and mode B implements it; report the observed failure and route the implementation issue through existing recovery. Do not let the existing feature-change stop condition prevent writing the agreed requirement-based test. Stop before any feature logic change, including changes for testability.
- For unspecified or conflicting expectations, do not guess, automatically prioritize plan versus brief, or rewrite either artifact. Continue unaffected work, report the specific blocker and request clarification/reconciliation, and withhold TEST completion. Preserve mode A-to-B scope; resolved requirements that change coverage require an updated mode A assessment before implementation.
- Preserve correct failing expectations. Test corrections require requirement-based justification; removing assertions, skipping relevant cases, or adopting current output solely to get a pass is prohibited. Keep code repairs in EXECUTE and test repairs in TEST, with existing repeated validation gates. DEBUG must not route an unresolved requirements conflict into an assumed code fix.
- Keep implemented tests distinct from passing validation. Use applicable existing checks and report actual outcomes, execution limitations, failures, and unresolved expectations honestly; never claim an unrun check passed. PLAN STEP UPDATE must reject unresolved TEST blockers as well as failing results. Preserve the existing loop and checkbox ownership.
- Update all shared operational contract locations together, then explain the implemented behavior in reader guidance. Do not add a phase, automate subsequent skill invocations, or alter brief approval ownership.

## Risks and edge cases

Observed code may be mistaken for intended behavior; existing tests can encode the same bug. A brief may be absent, inaccessible, unapproved, or inconsistent with the plan. A passing subset must not hide unresolved relevant expectations. Existing broad stop clauses and DEBUG's unclear/mixed fallback can contradict the approved ability to add bug-revealing tests or wait for requirements. Keep those clauses consistent without redesigning recovery. Excessive case enumeration would undermine Turtle's minimal scope. Narrative walkthroughs demonstrate instruction consistency, not reliable model compliance or executed application tests.

## Security concerns

Use synthetic scenario data and existing repository data-handling rules. Do not expose credentials or `.env` contents, add external dependencies, modify protected/generated application paths, or run destructive setup as part of validation. No new security-sensitive integration is introduced.

## Testing strategy

Run each step through separate VERIFY, ENGINEER CHECKPOINT, and TEST phases before PLAN STEP UPDATE; keep checkboxes unchecked until those gates pass. Use existing available skill metadata validation, local relative-link checks, whitespace review, and focused cross-contract inspection. Do not introduce a new framework or permanent test suite for this change.

During TEST, exercise these requirement-derived scenarios against the revised instructions and report walkthrough evidence separately from executed checks:

- Age 18 is allowed by requirements but rejected by code: mode A selects the accepting boundary test; mode B may implement it; the failure remains visible and follows the code-repair route.
- Whitespace-only username behavior is unspecified: unaffected cases proceed, no expected result is invented for that case, and TEST completion stays blocked pending clarification.
- Plan minimum password length is 8 while the approved brief says 12: report both sources, select neither threshold automatically, continue unaffected cases, and block completion pending reconciliation.
- No associated brief and a clear active plan: expected results can be grounded in the plan without requiring a new brief. An associated unapproved or inaccessible brief is surfaced rather than silently bypassed.
- Existing tests already cover the relevant cases: mode A maps that coverage without redundant tests; mode B remains unnecessary when there are no updates/additions. Missing mode A output still blocks mode B.
- A proposed expectation correction is supported by requirements versus justified only by observed output: permit the justified test repair through existing routing; reject weakening, removing assertions, or skipping relevant cases solely for a pass.
- The coverage table provides sources, selected cases, expected results, mistakes caught, and significant omissions; irrelevant categories do not force additional tests.
- All executed tests pass but a relevant expectation is unresolved: TEST cannot claim completion and PLAN STEP UPDATE cannot check off the step. A required code/testability change stops test-only work and follows the existing repair gates.

For reader guidance, verify invocation examples, links, mode separation, blocker wording, and unchanged phase order against the implemented contracts. A walkthrough or successful Markdown check is not evidence that application tests ran or that the workflow mechanically enforces compliance.

## Assumptions and unresolved questions

No blocking requirements questions remain. The first step groups tightly coupled TEST, recovery, state-gate, and shared documentation changes because AGENTS.md requires shared contracts to stay aligned in the same change. The second step is public usage guidance, not a completed-feature record. No version bump, release, ticket, branch operation, or implementation is authorized by this planning invocation. No plan or backlog completion marker is changed here.

## Step-by-step plan

- [x] Update `.agents/skills/turtle-engineer-test/SKILL.md` with requirement-grounded expectations, the compact coverage table, relevant edge-case selection, clear bug-revealing test handling, missing/conflicting expectation blockers, and test-only safeguards; align the affected recovery and completion rules in `.agents/skills/turtle-engineer-debug/SKILL.md`, `.agents/skills/turtle-engineer-plan-step-update/SKILL.md`, `docs/system/workflow.md`, `docs/system/rules.md`, `docs/system/state.md`, and `architecture.md` as one coordinated contract change, preserving mode separation, existing loop order, and checkbox ownership.
- [x] Update `docs/guides/planning_workflow.md` to explain the implemented requirement sources, compact coverage review, bug-revealing tests, unresolved-expectation blockers, and requirement-justified test corrections, retaining existing invocation patterns and recovery gates.
