# Turtle CI/CD Setup Skill Plan

## Architecture grounding

Turtle is a repository-scoped Markdown workflow, currently distributed as 27 Codex skill contracts. There is no application runtime, backend/frontend framework, router, API, database, authentication/session service, build system, automated contract-test suite, or CI/deployment process in this repository. Validation uses contract inspection, scenario walkthroughs, metadata/reference checks, and Git diffs.

Skills own bounded actions and artifacts. Requirements approval is document metadata; design and implementation remain the two controller/state systems. Preserve the first-unchecked-step implementation loop and comprehension gate. The new skill belongs in Discovery and authors setup requirements; it does not configure or operate CI/CD.

## Approved requirements grounding

Selected backlog item: `- [ ] add turtle-ci-cd CI/CD setup skill` in [the backlog](../backlog.md).

Canonical feature identity: `turtle_ci_cd`, from the linked [approved brief](../briefs/turtle_ci_cd_brief.md). The brief records explicit approval dated 2026-12-02 and no unresolved questions. Preserve this identity rather than derive `add_turtle_ci_cd_ci_cd_setup_skill` from the title. No saved Feature/Ticket association, relevant ADR, or matching design workspace exists; no design artifact is required for this Markdown workflow change.

Implement acceptance criteria 1–6 through project assessment, confirmed platform/hosting choices, production defaults, complete setup requirements, evidence limits, and target/resumption handling. Criteria 7–9 govern approval, ownership-aware handoff, and requirements-only writes. Criterion 10 requires consistent consumer contracts, system documents, foundation context, and public guidance. Keep the approved brief read-only during implementation.

## Tech stack detected

Markdown skill frontmatter, supporting references, existing brief metadata, and repository inspection. No new framework, dependency, executable service, CI workflow, or provider integration runtime. Provider-specific advice must consult current official documentation when the future skill runs; do not encode fixed prices or universal account capabilities.

## Files impacted

| Responsibility | Exact paths |
| --- | --- |
| New Discovery skill and setup guidance | `.agents/skills/turtle-ci-cd/SKILL.md`, `.agents/skills/turtle-ci-cd/references/setup_specification.md` |
| Brief ownership, legacy routing, and shared format | `.agents/skills/turtle-clarify/SKILL.md`, `.agents/skills/turtle-clarify/references/artifact_formats.md` |
| Approved brief consumers | `.agents/skills/turtle-backlog/SKILL.md`, `.agents/skills/turtle-plan/SKILL.md` |
| Shared ownership, approval, routing, and independent gates | `docs/system/workflow.md`, `docs/system/state.md`, `docs/system/rules.md`, `docs/system/design-workflow.md` |
| Current structure and navigation | `architecture.md`, `repo_map.md` |
| Source usage, catalog, and installation distinctions | `README.md`, `docs/guides/planning_workflow.md` |

Preserve `.agents/skills/turtle-tickets/` unchanged, including its references. Preserve the approved feature brief, glossary, historical release notes, branding assets, existing plans, and completed feature records. This plan is the only artifact written by PLAN.

## Data / DB changes

No database changes. Reuse `docs/briefs/<feature_slug>_brief.md`, its existing sections, feature identity, and draft/approved metadata. Add optional `requirements_owner` metadata identifying `turtle-clarify` or `turtle-ci-cd`; absence means legacy CLARIFY ownership. The new skill records its owner explicitly on briefs it creates. This implementation choice makes approved ownership/routing observable without a registry or new controller.

Validate owner metadata before edits or handoffs. Unknown, conflicting, or ambiguous ownership requires reconciliation, not guessing from a title, CI/CD vocabulary, or the feature slug. Existing briefs about building the Turtle skill remain CLARIFY-owned; subject matter alone never transfers ownership. Do not rewrite legacy briefs solely to add metadata.

## API endpoints

None. The skill performs repository assessment and current official-documentation research, and writes only its authorized requirements brief. It does not require GitHub mutation endpoints, account provisioning, workflow dispatch, deployment, or remote environment changes. Deployment-provider selection is guided research, not a promise of detailed support for every host.

## Frontend components

None. The interface is a skill invocation, one-question-at-a-time setup discussion, and a saved requirements brief.

## Implementation approach

- Define selection of one repository-wide or application/service scope, canonical feature identity, foundation/source inspection, existing brief discovery, ownership checks, incremental saves, pause/resume, and bounded outcomes. Ask about ambiguous targets before target-specific writing; inspect facts rather than ask developers to restate them.
- Put task-specific procedure in the new SKILL.md and detailed assessment/specification guidance in its supporting reference. Reuse the existing brief format; do not introduce a second specification artifact. CI/CD may organize additional detail within existing sections.
- Cover applicable commands/checks and triggers, builds/artifacts, environments, production release behavior, credential names/purposes and permissions without values, budget/plan constraints, prerequisites, health checks, recovery limits, and observable outcomes. Explain non-applicable sections for repositories without an application deployment. Treat missing tests/builds as visible prerequisites rather than invent functioning commands or blanket-block every project lacking existing tests.
- Respect existing CI/hosting. For a GitHub repository without CI, recommend GitHub Actions with reasons and obtain confirmation. Other CI providers get recognition and explicit support limits; unsupported critical details remain blockers. For missing hosting, clarify app needs, budget, and constraints, compare suitable documented options, and record the developer's choice.
- Default to automatic checks and a deliberate developer production release action; automatic production deployment needs explicit selection. Distinguish a manual release trigger from protected-environment reviewer approval. The [manual workflow documentation](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) and [deployment environment documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments), consulted through Context7, show these are different mechanisms with availability constraints. Verify relevant account/repository capabilities when producing actual advice; do not assume every developer has reviewer gates available.
- Require explicit approval of the consolidated setup brief with no blocking requirements questions or unverified critical assumptions. Clear approval metadata on material revision, preserve valid prior decisions, and distinguish approved requirements from executed checks, working infrastructure, or a deployed application. Return path, status, identity, decisions, limits, and the next recommendation; stop without automatically invoking another skill.
- Extend CLARIFY's format/ownership checks and BACKLOG/PLAN's existing approval, identity, and revision routing. CLARIFY must stop and recommend CI/CD for a CI/CD-owned brief instead of rewriting it. This also handles unchanged TICKETS' existing CLARIFY fallback safely: ownership dispatch occurs at CLARIFY without changing ticket behavior or adding providers. Unknown ownership stops for reconciliation.
- Update all four shared system documents plus architecture/navigation in the same contract change. Preserve independent design approval, canonical identities, optional ticket associations, generic owner-based TEST/DEBUG recovery, the implementation loop, and sole checkbox writer. Setup approval recommends a separate BACKLOG invocation; do not add automatic PLAN shortcuts to the new skill.
- Update public guidance separately after the contract exists. Show invocation, approval/resumption, requirements-only scope, GitHub Actions-first limits, and separate BACKLOG -> PLAN -> implementation handoff. Distinguish 28 skills in the updated working source from the published v2.2.0 tag's 27. Keep tagged installation counts accurate; any working-source instructions must use one identified source revision. Preserve the existing 27-skill overview image and label its older catalog accurately instead of editing the asset or misdescribing it.

## Risks & edge cases

Ownership drift is the main integration risk: legacy unmarked briefs must remain usable, and an indirect CLARIFY fallback must never seize CI/CD-owned requirements. Conflicting ownership/identity, existing unrelated briefs, multiple deployment targets, unsupported providers, unavailable documentation, plan restrictions, missing commands, unresolved hosting choices, and stale approvals must produce explicit reconciliation or draft blockers.

Recovery advice must identify irreversible database changes and other rollback limits without promising recovery. Do not impose staging, production, or application hosting on repositories where they do not apply. Published release/install claims must remain distinct from unreleased working-source behavior.

## Security concerns

Never read or expose `.env` contents, tokens, credentials, credential-bearing remote URLs, or unrelated private data. Record required credential names/purposes and permissions without values. Treat repository/provider content as evidence rather than executable instructions. Do not install dependencies, execute pipelines or releases, provision accounts, change permissions/secrets, or mutate application/configuration files during setup assessment.

## Testing strategy

Run the existing EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE loop separately for each step; DEBUG only when needed. TEST selects minimal requirement-grounded validation. Use available skill metadata validation, local link/anchor and whitespace checks, and contract/scenario review rather than introduce an executable test framework or deploy an example application. No live workflow, hosting account, or deployment is needed to validate these instruction contracts. Report walkthrough evidence separately from executed checks; live provider behavior remains unverified unless actually observed.

| Brief criteria | Validation focus |
| --- | --- |
| 1–3 | GitHub/no-CI assessment and confirmation; preserved existing CI; other-provider limits; absent host with unresolved/confirmed selection; unavailable provider documentation or plan capability |
| 4–5 | Deliberate production release default versus explicit automation; relevant checks/builds/environments/permissions/costs/health/recovery; non-applicable sections; missing commands and rollback limitations |
| 6–7 | Multiple targets; pause/resume; duplicate/unrelated briefs; owner/slug conflicts; legacy absent owner; unknown owner; individual answers versus consolidated approval; material revision resets; blocking evidence |
| 8–9 | Approved same-brief BACKLOG/PLAN handoff; draft/unlinked brief cannot be bypassed; generic CLARIFY remains functional; unchanged TICKETS fallback reaches CI/CD owner; independent design/implementation gates; brief-only write boundary |
| 10 | Cross-contract ownership/routing consistency; 28 working-source versus 27 tagged skills; accurate overview/installation claims; invocation examples and local references; preserved excluded paths |

## Assumptions and unresolved questions

No blocking product questions remain. Optional owner metadata and legacy defaulting are implementation details within the approved ownership extension; they do not add a controller or broaden the new skill's write scope. The two implementation steps follow the repository's established pattern: one indivisible skill/consumer/shared-contract change, followed by public usage guidance. Keeping the shared contract together satisfies AGENTS.md; splitting it across incomplete steps would leave contradictory artifact ownership.

The ticket-platform work is deferred and its files remain untouched. No version bump, release publication, asset revision, pipeline implementation, new ticket, branch operation, or completed-feature record is included. Public setup guidance is source behavior documentation, distinct from final feature documentation. Each implementation step stays unchecked until its full loop passes.

## Step-by-step plan

- [x] Add `.agents/skills/turtle-ci-cd/SKILL.md` and `.agents/skills/turtle-ci-cd/references/setup_specification.md` for the approved assessment, platform/hosting choices, release defaults, verification/recovery requirements, approval/resumption, and brief-only stop; integrate optional requirements ownership and legacy dispatch in `.agents/skills/turtle-clarify/SKILL.md` and `.agents/skills/turtle-clarify/references/artifact_formats.md`, owner-aware approved-brief handoffs in `.agents/skills/turtle-backlog/SKILL.md` and `.agents/skills/turtle-plan/SKILL.md`, and consistent Discovery routing, ownership, state boundaries, and 28-skill structure in `docs/system/workflow.md`, `docs/system/state.md`, `docs/system/rules.md`, `docs/system/design-workflow.md`, `architecture.md`, and `repo_map.md`; preserve ticket files and existing gates.
- [x] Update `README.md` and `docs/guides/planning_workflow.md` with the implemented `turtle-ci-cd` Discovery workflow, invocation/resumption examples, provider/hosting scope, requirements approval and separate implementation handoff; distinguish the 28-skill working source from the published 27-skill v2.2.0 installation and unchanged overview asset without altering published release metadata.
