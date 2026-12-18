# Turtle AI Workflow Reference

This document contains the full Turtle AI workflow. The README gives the short version; this file is the operational reference.

## Workflow Overview

```text
FOUNDATION -> DISCOVERY -> OPTIONAL DESIGN -> PLANNING -> IMPLEMENTATION LOOP -> HARDENING -> FINALIZATION
```

## Foundation

Run these in order at initial setup, then refresh the affected documents when repository rules, architecture, or structure materially change. In an empty repository, record unknowns and refresh after initial scaffolding.

| Order | Skill | Purpose |
| --- | --- | --- |
| 1 | `$turtle-agents` | Define project rules and safety constraints so AI follows repository conventions. |
| 2 | `$turtle-architecture` | Capture the system blueprint and architectural patterns to preserve. |
| 3 | `$turtle-repo-map` | Create a high-level navigation map of important files, protected paths, and critical modules. |

This order is also the bootstrap contract for a new project:

- `$turtle-agents` inspects the repository directly and creates `AGENTS.md`; missing `architecture.md` and `repo_map.md` do not block it.
- `$turtle-architecture` requires `AGENTS.md` but may run before `repo_map.md` exists.
- `$turtle-repo-map` runs after both `AGENTS.md` and `architecture.md` exist.

`AGENTS.md` is the canonical repository-instructions filename. Turtle skills temporarily accept lowercase `agents.md` only when the canonical file is absent. `$turtle-agents` owns migration: it renames a legacy-only file while preserving its valid content, and it stops for user reconciliation when both variants exist.

Begin a fresh Codex session after creating or changing repository instructions. When adopting Turtle in another project, copy the skill folders and all four shared system documents, then generate that project's foundation context; see the [README setup guide](https://github.com/heriberto-codes/turtle_ai#install-turtle-in-your-project).

Foundation loading on every skill invocation follows [foundation context reuse](rules.md#foundation-context-reuse): fingerprint-check the same repository/file and reuse only matching available contents; otherwise read fresh, preserving bootstrap above. This applies only to `architecture.md` and `repo_map.md`; all current-artifact, code, approval/gate, Git, and remote checks retain their phase-specific freshness requirements. No blanket linked-document read is added.

## Discovery

Use discovery when direction, scope, or repository context is unclear.

| Skill | When useful | Purpose |
| --- | --- | --- |
| `$turtle-analyze` | Repository or module context is unfamiliar or stale. | Build a working mental model of the repository. |
| `$turtle-ideate` | Feature direction needs exploration. | Generate grounded feature ideas. |
| `$turtle-clarify` | One selected idea has unclear requirements. | Ask one question at a time and produce an explicitly approved requirements brief. |
| `$turtle-ci-cd` | One repository or application/service needs CI/CD setup requirements. | Assess current setup, confirm platform/hosting/release choices, and produce an approved setup brief without configuring or operating infrastructure. |
| `$turtle-backlog` | Ideas are ready to persist, or requirements/design have explicit approval. | Persist and prioritize features in `docs/backlog.md`. |
| `$turtle-tickets` (optional) | One existing backlog item needs a GitHub Issue. | Create or reuse one Issue and save its verified association; preview is read-only. |

Discovery is not a mandatory fixed sequence. Without design exploration, turn ideation output into a backlog item and then plan it, or plan an existing unchecked item directly. Use CLARIFY when a selected idea needs requirements work, including a direct user idea or existing backlog item. With design exploration, use the design controller; after approval it creates or reuses the backlog item and creates the plan, in separate invocations.

### Requirements handoff

`turtle-clarify` inspects the repository, then asks one consequential question at a time, adapting to each answer. It incrementally saves `docs/briefs/<feature_slug>_brief.md`: goal, users, scope, exclusions, behavior, acceptance criteria, constraints, open questions, and references. The brief starts as `draft`; only explicit user approval of the consolidated requirements permits `approved`. Material revisions reset approval to draft. Pause/resume uses the same brief and unresolved questions.

Requirements ownership is optional metadata: `requirements_owner: turtle-clarify` or `requirements_owner: turtle-ci-cd`; absence means legacy CLARIFY ownership. New CI/CD setup briefs record their owner explicitly. Validate ownership before edits, approval, or handoff. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation. Titles, CI/CD vocabulary, and slugs never transfer ownership; briefs about building the Turtle CI/CD skill remain CLARIFY-owned when unmarked. Do not rewrite legacy briefs solely to add metadata or create duplicates to evade ownership. The [shared brief format](../../.agents/skills/turtle-clarify/references/artifact_formats.md) defines this contract.

Route incomplete or materially revised requirements to their resolved owner. CLARIFY stops and recommends CI/CD for CI/CD-owned briefs, including when another skill routes through its legacy CLARIFY fallback; CI/CD likewise stops and recommends CLARIFY for explicit/legacy CLARIFY briefs. Unknown or inaccessible ownership requires reconciliation before routing. BACKLOG/PLAN consume approved briefs without editing owner metadata. The existing TICKETS procedure remains unchanged.

CLARIFY writes confirmed project terms into root `glossary.md` as they resolve, reusing an established glossary path/casing. It writes confirmed decisions into `docs/adr/NNNN_<decision_slug>.md` only when costly to reverse, surprising without context, and a real tradeoff; follow existing ADR conventions. Ordinary discussion remains in the conversation. The brief summarizes requirements rather than transcribing every decision. ADRs explain architectural choices; they are not backlog tasks. CI/CD writes only its authorized brief, not glossary or ADR files.

After requirements approval, invoke `turtle-backlog` separately to create or reuse an equivalent item and add a relative brief link beneath its concise checkbox title. Preserve its exact existing text and completion status. Then invoke `turtle-plan`, which reads that same brief and relevant ADRs, retains their links, and uses the acceptance criteria in its implementation and testing approach. Missing, draft, ambiguously approved, or blocking unresolved requirements and unverified critical assumptions stop a brief-based handoff, including when discovered through another source path. Existing ideation and approved-design paths remain valid when no brief is associated.

For a brief-based handoff, BACKLOG preserves and returns the brief's recorded snake_case `feature_slug`; PLAN resolves that canonical identity before design lookup or plan path selection. A verb-first backlog title does not change it. Missing/invalid brief identity or disagreement with a supplied slug, brief filename, or known existing design/plan identity stops for reconciliation without renaming artifacts or falling back to another directory. Title-derived slugs remain the fallback only when no brief or explicit slug is associated.

Requirements approval is document metadata, not a new workflow controller or completion gate for existing steps. It cannot approve design or implementation. If matching design work exists, its approval gates still apply; conflicting brief and design requirements must be reconciled through their owners before handoff. CLARIFY recommends the next skill and stops; it never writes the backlog, plans, controller state, or production code.

### CI/CD setup requirements

After foundation context, `$turtle-ci-cd` handles one selected repository-wide or application/service setup. Resolve ambiguous targets before target-specific writes; inspect existing stack, commands, CI, hosting, and release behavior before asking one focused question at a time. Resume the same target's brief and preserve decisions. Its specification uses the existing brief sections and approval fields, with explicit CI/CD ownership; it introduces no new artifact or controller.

Respect existing CI/hosting. For GitHub without CI, recommend GitHub Actions with reasons and obtain confirmation. Recognize other CI providers with explicit limits on detailed support rather than assuming migration. Resolve missing applicable hosting through application needs, budget, constraints, documented options, and the developer's choice. Default recommendations are automatic checks and a deliberate developer production release action; automatic production deployment requires explicit selection. Manual release triggers and environment reviewer approval are separate mechanisms with capabilities to verify.

Consult current official documentation through Context7 for provider/framework advice and official-provider browsing where needed. Cover applicable checks/triggers, builds/artifacts, environments/releases, credential names/purposes and permissions without values, costs, prerequisites, post-deployment verification, recovery limits, and observable outcomes. Explain non-applicable sections for CI-only repositories. Missing commands are visible gaps, not invented capabilities; unavailable critical documentation, account capabilities, or unresolved choices keep the brief draft. Do not promise recovery from irreversible data or external changes.

Present the consolidated setup brief for explicit approval after all blocking questions and critical assumptions are resolved. Individual choices do not approve it; material revisions clear approval and return it to draft. Approval is requirements evidence, not executed validation, configured infrastructure, or deployment. Return path/status, identity/scope, decisions, limits, and prerequisites. After approval recommend a separate BACKLOG invocation and stop, retaining BACKLOG -> PLAN -> implementation and applicable design gates. CI/CD never writes configuration, tests, plans, backlog/completion state, or other artifacts, provisions infrastructure/accounts, changes credentials, executes checks/pipelines/deployments/rollbacks, merges, or publishes releases. See the [skill](../../.agents/skills/turtle-ci-cd/SKILL.md) and [setup reference](../../.agents/skills/turtle-ci-cd/references/setup_specification.md).

### Optional GitHub tickets

After a backlog item exists, invoke `$turtle-tickets` separately when an Issue is useful; it is not a required phase and may run before planning. Use an explicit selection or the conversation's uniquely selected existing item, never the first unchecked item by default. An associated brief must have explicit approved requirements and no blocking questions; a sufficiently detailed item with no associated brief needs neither a brief nor a plan. Ticket creation does not approve design or implementation.

Normal invocation authorizes one create or unchanged reuse and its verified association when requirements and destination are clear, subject to platform permissions. `$turtle-tickets preview` inspects and proposes without remote mutations or repository artifact writes. Resolve the current project's unambiguous GitHub repository from Git configuration and fresh GitHub evidence; ask when unclear. Prefer sufficient connected tools, otherwise authenticated CLI/API with explicit targets.

TICKETS owns only indented `Feature: <feature_slug>` and `Ticket: [#number](https://github.com/owner/repo/issues/number)` metadata beneath the selected item. Preserve its exact title, checkbox/status, brief link, and unrelated metadata. Reconcile saved identity with brief, supplied slug, and known plan/design identity. Without one, derive and save a concise snake_case identity once in normal mode. Newly created Issues carry the same exact feature marker; existing Issues remain unchanged. BACKLOG preserves these optional associations, and PLAN uses saved identity when no brief exists, retaining the existing link in newly created plans. No ticket is required and existing plans are not synchronized.

Verify saved Issue links and discover exact feature matches across open and closed Issues independently of title or Project placement. Similar titles need user confirmation; conflicts, multiple matches, inaccessible or incomplete evidence, and uncertain creation stop for reconciliation. Create at most once; do not automatically retry, even through another tool. Read back the Issue and saved local association before reporting full success. Keep a verified Issue if local saving fails and report partial success with its URL for recovery by reuse.

The first version supports GitHub Issues only, one item per invocation and one active run per feature. It does not coordinate simultaneous chats/computers or guarantee exactly-once creation. Project placement and labels/assignees/milestones are manual; no background synchronization, Issue updates, or completion-state changes occur. See the [ticket skill](../../.agents/skills/turtle-tickets/SKILL.md) and its [identity/recovery contract](../../.agents/skills/turtle-tickets/references/ticket_contract.md). Each invocation stops without automatically chaining another skill.

## Optional Design

For user-facing work, complete the optional design phase before planning. For work without meaningful design decisions, proceed directly from discovery.

Use `$turtle-design-next` as the state-aware controller. Run it repeatedly; each invocation performs exactly one safe transition and then stops.

```text
AUDIT -> SECTION CONFIRMATION -> SECTION MOCKUPS AND SELECTIONS -> ASSEMBLY -> CHECKPOINT -> BACKLOG -> PLAN
```

The controller pauses for the user to:

- confirm the audit's proposed ordered section list
- select, combine, or revise each section's mockup directions
- explicitly approve the complete assembled design

It stores controller state in `docs/design/<feature_slug>/workflow-state.md`. It may finish by creating the matching backlog item and implementation plan, but it never runs `$turtle-engineer-execute` or changes production code.

The specialist commands remain available for manual use:

| Skill | Purpose |
| --- | --- |
| `$turtle-design-audit` | Inspect the current interface and propose design opportunities and page sections. |
| `$turtle-design-mockup` | Create or revise isolated responsive mockup directions. |
| `$turtle-design-checkpoint` | Review the assembled design and capture explicit approval for planning. |

See `docs/system/design-workflow.md` for artifact ownership, state values, and transition rules.

## Planning

| Order | Skill | Purpose |
| --- | --- | --- |
| 1 | `$turtle-plan` | Convert a selected backlog item into `docs/plans/<feature_slug>_plan.md`. |

When a matching design workspace exists, planning requires its approved design. `$turtle-design-next` can invoke the same planning contract after approval and backlog creation, then stops before implementation.

When a selected item has an associated requirements brief, planning also requires its explicit approval and no blocking requirements questions. The plan retains that brief and relevant ADR references; neither approval source replaces the other.

## Implementation Loop

Each plan step moves through this loop:

```text
EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE
```

| Step | Skill | Gate Type | Purpose |
| --- | --- | --- | --- |
| 1 | `$turtle-engineer-execute` | Build | Implement only the first unchecked plan step. |
| 2 | `$turtle-engineer-verify` | Quality | Review correctness, scope, and plan alignment. |
| 3 | `$turtle-engineer-checkpoint` | Comprehension | Confirm the engineer can explain the change. |
| 4 | `$turtle-engineer-test` | Validation | Review requirement-grounded coverage, implement needed tests, and report actual validation and blockers. |
| As needed | `$turtle-engineer-debug` | Recovery | Diagnose failures, then apply the minimal correct fix when needed. |
| 5 | `$turtle-engineer-plan-step-update` | State Control | Mark the step complete only after all checks pass. |

This loop runs repeatedly until all plan steps are complete.

ENGINEER CHECKPOINT evaluates the engineer's answers and leaves the current question pending if asked to waive it. Both TEST modes and PLAN STEP UPDATE require [verifiable checkpoint evidence](rules.md#checkpoint-pass-evidence) for the active step and implementation. When a new chat cannot verify the evaluated answers and PASS, repeat the checkpoint before advancing.

DEBUG is a recovery path only when needed. Failed reviews, checkpoints, or tests stop advancement; they do not authorize updating the checkbox. Diagnose unclear causes, route code or plan-alignment fixes through EXECUTE and test fixes through TEST, and repeat the affected validation gates before PLAN STEP UPDATE. After code changes, return through VERIFY, ENGINEER CHECKPOINT, and TEST. A checkpoint misunderstanding follows its bounded recovery conversation; it does not automatically require a code fix.

## Test Modes

`$turtle-engineer-test` has two modes.

### Mode A: Review

- Establish expected results from the active plan and available approved requirements. Discover associated briefs from plan/backlog references and confirm explicit approval; a clear active plan suffices when no brief is associated. Surface inaccessible, missing, or unapproved associated briefs rather than bypassing them.
- Return a compact coverage table: relevant behavior, requirement source, selected cases, expected results, mistakes caught, and existing coverage/update/add/blocker with exact test paths where known. Include relevant boundaries, invalid inputs, and failure states; explain significant omissions without exhaustive categories or required mutation tooling.
- Reuse sufficient existing coverage and identify only necessary updates/additions. Implementation and existing tests inform setup and execution paths; their output alone does not establish intended results.
- Do not write or modify tests in this mode.

### Mode B: Implement

- Write or update only the tests identified in review mode.
- Keep test scope limited to the active plan step.
- Follow existing test patterns and conventions.
- Implement agreed requirement-based tests even when code clearly contradicts the requirement. Report the observed failure and route code repair through existing recovery; preserve the correct expected result.
- Do not modify feature logic, including for testability. Stop before any needed feature change and follow the implementation repair route.
- Justify test corrections from requirements; never weaken expectations, remove assertions, or skip relevant cases solely to obtain a pass.

Mode A runs before Mode B. If Mode A identifies tests to add or update, run `$turtle-engineer-test` again and it will continue in the correct mode.

If a relevant expectation is unspecified or requirements conflict, report the missing expectation or both conflicting sources and request clarification/reconciliation before affected tests. Do not choose plan over brief or brief over plan automatically, or rewrite requirements during TEST. Unaffected cases may proceed; TEST completion remains blocked. Refresh mode A before mode B when resolution changes coverage.

Mode A stays read-only; mode B requires actionable mode A output. Existing sufficient coverage needs no mode B. Neither completing a coverage review nor implementing tests alone establishes passing validation. Run applicable existing checks and report actual commands/checks, outcomes, execution limitations, failures, and unresolved expectations. Separate walkthrough evidence from executed automated checks; never claim an unrun check passed. Required unrun checks and unresolved expectation/brief blockers prohibit TEST completion and [PLAN STEP UPDATE](../../.agents/skills/turtle-engineer-plan-step-update/SKILL.md) even if all executed tests pass. The first unchecked step remains active, without a new controller or persisted TEST status schema.

## Debug Modes

`$turtle-engineer-debug` has two modes.

### Mode A: Diagnose

- Identify the root cause of the failure.
- Determine whether the issue is in code, plan alignment, or tests.
- Distinguish a clear requirement/code mismatch from an unspecified expectation or conflicting sources. Preserve requirement-correct tests; do not infer the intended result from observed output.
- For unresolved requirements, request clarification/reconciliation through their owners and withhold affected fixes and TEST completion. For unclear/mixed causes, continue diagnosis and stop before a guessed fix; do not default to EXECUTE.
- Do not apply fixes in this mode.

### Mode B: Apply Fix

- Apply only the minimal fix identified in diagnose mode.
- Fix the correct layer: code, plan alignment, or tests.
- Do not introduce unrelated scope.
- Apply only a diagnosed fix with clear expectations through the selected EXECUTE or TEST route. Code repairs repeat VERIFY, ENGINEER CHECKPOINT, and TEST. Test repairs require fresh applicable validation and [checkpoint evidence](rules.md#checkpoint-pass-evidence) that still applies to the reviewed implementation. Unresolved requirements remain blocking.

Use `$turtle-engineer-debug` when a workflow or runtime/manual validation failure needs diagnosis. Follow its selected repair route; diagnosis or a fix alone is not evidence that the step is complete.

## Hardening

| Order | Skill | Purpose |
| --- | --- | --- |
| 1 | `$turtle-engineer-security` | Review new or changed behavior for security risks. |
| 2 | `$turtle-engineer-performance` | Review performance-sensitive paths when relevant. |

## Finalization

| Order | Skill | Purpose |
| --- | --- | --- |
| 1 | `$turtle-engineer-backlog-update` | Mark the feature complete in `docs/backlog.md`. |
| 2 | `$turtle-engineer-document` | Capture completed feature decisions and outcomes in `docs/features/`. |
| 3 | `$turtle-engineer-add` | Inspect and stage the reviewed changes for this work. |
| 4 | `$turtle-engineer-commit` | Review staged content, prepare the message, create one commit, and verify it. |
| 5 | `$turtle-engineer-push` | Inspect the destination and outgoing commits, push the current branch, and verify the result. |
| 6 (optional) | `$turtle-engineer-pull-request` | Create a GitHub PR ready for review, create an explicitly requested draft, or return an existing matching open PR unchanged. |

Git finalization follows `$turtle-engineer-add` -> `$turtle-engineer-commit` -> `$turtle-engineer-push` -> optional `$turtle-engineer-pull-request`, invoked separately after existing completion gates. Direct-push workflows remain supported. Each skill owns one operation, reports its intent and result, and stops without invoking the next. An invocation authorizes its named action when scope is clear; ambiguous scope requires clarification, and platform permission requirements still apply. These skills cannot pass validation gates or mark plan/backlog state complete.

- ADD stages explicit relevant paths, including additions and deletions, while preserving unrelated staging and working-folder changes. Mixed-purpose or uncertain partial-staging intent requires clarification before changing the index.
- COMMIT creates one ordinary commit from the reviewed index and never stages or pushes. Empty or unrelated staging blocks commit creation. Unstaged content is not included. A normal invocation now creates the commit, replacing the former message-only default; an explicit message-only/preview request remains read-only.
- PR text belongs to PULL REQUEST preview, not COMMIT. Commit-message-only requests remain with COMMIT.
- PUSH publishes existing commits only, with a clean working folder and attached branch. It resolves the configured upstream or, without one, an unambiguous origin/current-branch destination; inspects fresh evidence and all outgoing commits; and verifies the resulting remote tip. A bare `$turtle-engineer-push` authorizes the current branch and resolved destination, including main/master on either end, without additional branch confirmation. A differently named configured upstream remains the destination. Ambiguous or conflicting destinations still require clarification; preview-only requests remain read-only and platform permissions still apply.

- PULL REQUEST creates one ready-for-review PR by default, or a draft on explicit request, after the same completion gates. It requires a clean attached branch and fresh proof that the published head matches reviewed local HEAD. It resolves the head and base repositories/branches independently, including existing forks, and reviews the complete proposed diff and commit range. An exact matching open PR is returned unchanged. `$turtle-engineer-pull-request preview` drafts committed changes without remote writes, may include labeled unpublished work or outstanding gates, and excludes uncommitted changes. Preview does not establish readiness.

For PR workflows, begin implementation on an appropriate feature branch under the repository's branch conventions. These finalization skills do not create or switch branches or repair work already published to the base branch. PUSH may recommend the optional PR skill after a verified push or synchronized result; it never invokes it.

PR creation requires sufficient connected GitHub tools or authenticated GitHub CLI/API access. Prefer a sufficient connector; otherwise use explicit CLI/API targets that cannot implicitly push or fork. Preview must not call `gh pr create --dry-run`, which may push. GitHub owns PR state; no new Turtle state file is added, and creation does not imply approval, passing CI, or merge. See the [PR skill](../../.agents/skills/turtle-engineer-pull-request/SKILL.md) for templates, duplicate lookup, failure reconciliation, and readback verification.

Rejected operations stop without automatic history repair or retries. Never force-push, push tags or all branches, amend commits, bypass hooks, automatically pull/rebase, or resolve conflicts in these skills. ADD, COMMIT, and PUSH never open PRs; only PULL REQUEST owns creation. None merges PRs, enables auto-merge, or publishes releases. See each skill's contract for inspection, verification, and failure handling.

## Standalone QA

| Skill | When useful | Purpose |
| --- | --- | --- |
| `$turtle-site-qa` | You have a site URL and want a browser-based functional check. | Sample navigation and report observed page loads, broken links, browser errors, layout, and keyboard focus. |

Invoke Site QA independently of the implementation loop. Use its chat results to understand the pages and checks covered during that run. [Site QA skill](../../.agents/skills/turtle-site-qa/SKILL.md).

## Standalone Deployment

| Skill | When useful | Purpose |
| --- | --- | --- |
| `$turtle-deploy` | You want to preview or perform the first Fly.io deployment of one local app. | Preview the target, prerequisites, and proposed files. Deploy after explicit approval and verify the live version and health. |

Invoke Deploy independently of the implementation loop and preserve the project's applicable release checks and Turtle gates. A bare invocation or `preview` returns read-only findings in chat. A `deploy` request starts with that preview and waits for approval of the reviewed file writes, app creation, and deployment. Use the developer's existing Fly.io access. If an attempt stops partway through, reconcile the exact app and deployment state before retrying. [Deploy skill](../../.agents/skills/turtle-deploy/SKILL.md).

## Recommended Project Structure

This is the recommended structure after adopting Turtle AI. It is not necessarily the literal file tree of this repository.

```text
project-root
|-- .agents/
|   `-- skills/
|       |-- turtle-agents/
|       |   `-- SKILL.md
|       |-- turtle-architecture/
|       |   `-- SKILL.md
|       |-- turtle-repo-map/
|       |   `-- SKILL.md
|       |-- turtle-ideate/
|       |   `-- SKILL.md
|       |-- turtle-clarify/
|       |   |-- SKILL.md
|       |   `-- references/artifact_formats.md
|       |-- turtle-ci-cd/
|       |   |-- SKILL.md
|       |   `-- references/setup_specification.md
|       |-- turtle-backlog/
|       |   `-- SKILL.md
|       |-- turtle-tickets/
|       |   |-- SKILL.md
|       |   `-- references/ticket_contract.md
|       |-- turtle-analyze/
|       |   `-- SKILL.md
|       |-- turtle-design-next/
|       |   `-- SKILL.md
|       |-- turtle-design-audit/
|       |   `-- SKILL.md
|       |-- turtle-design-mockup/
|       |   `-- SKILL.md
|       |-- turtle-design-checkpoint/
|       |   `-- SKILL.md
|       |-- turtle-plan/
|       |   `-- SKILL.md
|       |-- turtle-engineer-execute/
|       |   `-- SKILL.md
|       |-- turtle-engineer-verify/
|       |   `-- SKILL.md
|       |-- turtle-engineer-checkpoint/
|       |   `-- SKILL.md
|       |-- turtle-engineer-test/
|       |   `-- SKILL.md
|       |-- turtle-engineer-debug/
|       |   `-- SKILL.md
|       |-- turtle-engineer-plan-step-update/
|       |   `-- SKILL.md
|       |-- turtle-engineer-security/
|       |   `-- SKILL.md
|       |-- turtle-engineer-performance/
|       |   `-- SKILL.md
|       |-- turtle-engineer-backlog-update/
|       |   `-- SKILL.md
|       |-- turtle-engineer-document/
|       |   `-- SKILL.md
|       |-- turtle-engineer-add/
|       |   `-- SKILL.md
|       |-- turtle-engineer-commit/
|       |   `-- SKILL.md
|       |-- turtle-engineer-push/
|       |   `-- SKILL.md
|       |-- turtle-engineer-pull-request/
|       |   `-- SKILL.md
|       |-- turtle-site-qa/
|       |   `-- SKILL.md
|       `-- turtle-deploy/
|           `-- SKILL.md
|-- docs/
|   |-- analysis/
|   |   `-- repo_analysis.md
|   |-- briefs/
|   |   `-- <feature_slug>_brief.md
|   |-- adr/
|   |   `-- NNNN_<decision_slug>.md
|   |-- design/
|   |   `-- <feature_slug>/
|   |       |-- workflow-state.md
|   |       |-- audit.md
|   |       |-- design-spec.md
|   |       |-- checkpoint.md
|   |       |-- approved-design.md
|   |       `-- mockups/
|   |-- system/
|   |   |-- design-workflow.md
|   |   |-- workflow.md
|   |   |-- state.md
|   |   `-- rules.md
|   |-- backlog.md
|   |-- plans/
|   |   `-- <feature_slug>_plan.md
|   `-- features/
|       `-- <feature_slug>.md
|-- AGENTS.md
|-- glossary.md
|-- architecture.md
`-- repo_map.md
```

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Concise repository guardrails loaded as Codex instructions. |
| `.agents/skills/` | Codex skills that execute the Turtle AI workflow. |
| `docs/analysis/` | Repository understanding and system insights. |
| `docs/briefs/` | Draft or explicitly approved requirements briefs owned by CLARIFY or CI/CD according to owner metadata; absent owner means legacy CLARIFY. |
| `glossary.md` | Confirmed project terminology; reuse an established glossary location. |
| `docs/adr/` | Architectural decision records for qualifying confirmed decisions. |
| `docs/design/` | Optional design evidence, mockups, approval, and controller state. |
| `docs/system/` | Shared workflow rules and system references. |
| `docs/backlog.md` | Feature backlog and prioritization. |
| `docs/plans/` | Active feature execution state. |
| `docs/features/` | Finalized feature records and outcomes. |
