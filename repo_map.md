# Turtle AI Repository Map

## Purpose

This map provides fast navigation for Turtle AI maintainers and for Turtle skills operating on this repository. It reflects tracked repository structure; planned or downstream-only artifacts are identified separately.

## Top-Level

| Path | Responsibility |
| --- | --- |
| `README.md` | Public entry point, version display, quick start, workflow summary, and documentation links. |
| `LICENSE` | MIT license and copyright notice to retain when copying Turtle material. |
| `AGENTS.md` | Always-active repository maintenance rules and workflow guardrails. |
| `architecture.md` | Current system blueprint, boundaries, flows, ownership, risks, and extension points. |
| `repo_map.md` | This high-level navigation reference. |
| `.agents/skills/` | The 28 repo-scoped Codex skill contracts published in v2.3.0 that implement Turtle's workflow. |
| `docs/guides/` | Public reader guides linked from the README, separate from installed system contracts. |
| `docs/releases/` | Release notes, publication status, and upgrade guidance. |
| `docs/system/` | Shared workflow, state, design, and global rule contracts. |
| `assets/` | README illustrations and Turtle AI logo files. |
| `scripts/ci/` | Source-maintainer inventory, metadata, local link/fragment, catalog/distribution, and whitespace validation with pinned Python dependencies; not copied into adopting projects. |
| `tests/ci/` | Focused metadata, link, catalog, and whitespace validator regressions. |
| `.github/workflows/repository_ci.yml` | Single stable repository CI job; hosted execution and enforcement await separately authorized rollout. |
| `.gitignore` | Ignores macOS `.DS_Store`, the root `.venv_ci/` environment, and scoped CI Python caches. |

## Primary Entry Points

| Goal | Start here |
| --- | --- |
| Understand Turtle AI | `README.md` |
| Review the v2.3.0 release and upgrade from v2.2.0 | `docs/releases/v2_3_0.md` |
| Review the v2.1.0 release and upgrade from v2.0.0 | `docs/releases/v2_1_0.md` |
| Review the v2.0.0 release and migrate from v1.1.0 | `docs/releases/v2_0_0.md` |
| Clarify requirements for one selected idea | `.agents/skills/turtle-clarify/SKILL.md` and its `references/artifact_formats.md` |
| Assess and approve CI/CD setup requirements before backlog/planning | `.agents/skills/turtle-ci-cd/SKILL.md` and its `references/setup_specification.md` |
| Create/reuse one GitHub Issue for a selected backlog item | `.agents/skills/turtle-tickets/SKILL.md` and its `references/ticket_contract.md` |
| Plan, implement, and finalize a feature | `docs/guides/planning_workflow.md` |
| Set up local source-repository validation and check skill metadata | `docs/guides/repository_ci.md` and `scripts/ci/check_metadata.py` |
| Check local Markdown/HTML links and supported fragments | `docs/guides/repository_ci.md` and `scripts/ci/check_links.py` (`python scripts/ci/check_links.py`) |
| Check current skill rosters and installation/distribution requirements | `docs/guides/repository_ci.md` and `scripts/ci/check_catalog.py` (`python scripts/ci/check_catalog.py`) |
| Check final newlines and trailing whitespace while preserving Markdown hard breaks | `docs/guides/repository_ci.md` and `scripts/ci/check_whitespace.py` (`python scripts/ci/check_whitespace.py`) |
| Understand repository CI, reproduce checks, and prepare protection/manual release validation | `.github/workflows/repository_ci.yml` and `docs/guides/repository_ci.md` |
| Stage reviewed changes, create a commit, or publish existing commits | `.agents/skills/turtle-engineer-add/SKILL.md`, `.agents/skills/turtle-engineer-commit/SKILL.md`, `.agents/skills/turtle-engineer-push/SKILL.md` |
| Prepare PR text or optionally open a GitHub PR after push | `.agents/skills/turtle-engineer-pull-request/SKILL.md` |
| Apply repository-wide maintenance rules | `AGENTS.md` |
| Understand system structure and state ownership | `architecture.md` |
| Run or modify one workflow phase | `.agents/skills/<skill>/SKILL.md` |
| Understand cross-skill sequencing | `docs/system/workflow.md` |
| Understand implementation or design state | `docs/system/state.md` and `docs/system/design-workflow.md` |
| Understand global invariants | `docs/system/rules.md` |

## Skill Contracts

Every tracked skill lives at `.agents/skills/<skill-name>/SKILL.md`.

### Foundation

- `.agents/skills/turtle-agents/SKILL.md`
- `.agents/skills/turtle-architecture/SKILL.md`
- `.agents/skills/turtle-repo-map/SKILL.md`

### Discovery

- `.agents/skills/turtle-ideate/SKILL.md`
- `.agents/skills/turtle-clarify/SKILL.md` (artifact formats in `turtle-clarify/references/artifact_formats.md`)
- `.agents/skills/turtle-ci-cd/SKILL.md` (requirements-only setup assessment; detailed specification guidance in `turtle-ci-cd/references/setup_specification.md`)
- `.agents/skills/turtle-backlog/SKILL.md`
- `.agents/skills/turtle-tickets/SKILL.md` (optional; identity, matching, and recovery in `turtle-tickets/references/ticket_contract.md`)
- `.agents/skills/turtle-analyze/SKILL.md`

### Optional Design

- `.agents/skills/turtle-design-next/SKILL.md`
- `.agents/skills/turtle-design-audit/SKILL.md`
- `.agents/skills/turtle-design-mockup/SKILL.md`
- `.agents/skills/turtle-design-checkpoint/SKILL.md`

### Planning

- `.agents/skills/turtle-plan/SKILL.md`

### Implementation Loop

- `.agents/skills/turtle-engineer-execute/SKILL.md`
- `.agents/skills/turtle-engineer-verify/SKILL.md`
- `.agents/skills/turtle-engineer-checkpoint/SKILL.md`
- `.agents/skills/turtle-engineer-test/SKILL.md`
- `.agents/skills/turtle-engineer-debug/SKILL.md`
- `.agents/skills/turtle-engineer-plan-step-update/SKILL.md`

### Hardening

- `.agents/skills/turtle-engineer-security/SKILL.md`
- `.agents/skills/turtle-engineer-performance/SKILL.md`

### Finalization

- `.agents/skills/turtle-engineer-backlog-update/SKILL.md`
- `.agents/skills/turtle-engineer-document/SKILL.md`
- `.agents/skills/turtle-engineer-add/SKILL.md`
- `.agents/skills/turtle-engineer-commit/SKILL.md`
- `.agents/skills/turtle-engineer-push/SKILL.md`
- `.agents/skills/turtle-engineer-pull-request/SKILL.md`

Invoke ADD -> COMMIT -> PUSH -> optional PULL REQUEST separately after existing workflow gates. Each owns only its named operation; `turtle-engineer-commit` creates a commit by default and supports explicit message-only drafting. A bare `turtle-engineer-push` authorizes the current branch, including main/master, after the usual checks without another branch confirmation. Direct-push workflows remain supported. PR drafting belongs to `turtle-engineer-pull-request preview`; PR creation defaults to ready for review, supports an explicit draft after the same gates, and reuses an exact matching open PR unchanged. PUSH may recommend it after verified push/synchronization without invoking it. GitHub owns PR state; these skills never change plan/backlog completion markers. See the skill contracts for scope, targets, tooling requirements, and verified outcomes.

Optional TICKETS is separate from Git finalization and may run for one existing backlog item before planning. It creates/reuses one GitHub Issue, preserves existing Issue content, and owns only that item's Feature/Ticket association metadata. Preview is read-only. BACKLOG preserves associations; PLAN uses reconciled identity and copies existing ticket links into new plans. Issue state stays in GitHub and never changes completion markers. See the ticket skill for requirements approval, duplicate confirmation, create-once recovery, and readback rules; Project placement remains manual.

Requirements briefs use optional `requirements_owner: turtle-clarify` or `requirements_owner: turtle-ci-cd`; absence means legacy CLARIFY. Validate ownership before edits, approval, or handoff; unknown, repeated/conflicting, or ambiguous values stop for reconciliation rather than inference from titles/slugs. CLARIFY dispatches CI/CD-owned briefs without edits, including indirect TICKETS fallback; CI/CD routes explicit/legacy CLARIFY briefs back. BACKLOG/PLAN consume the same approved brief and route revisions to its resolved owner. The shared format/ownership contract lives in `turtle-clarify/references/artifact_formats.md`.

CI/CD selects one repository-wide or application/service setup after foundation context and resumes its authorized brief. It respects providers, confirms GitHub Actions recommendations and separate hosting choices, defaults to deliberate developer production releases with automatic checks, and verifies current provider capabilities. It writes only setup requirements, keeps critical evidence gaps draft, and recommends BACKLOG separately after consolidated approval. Approval is not working infrastructure, executed validation, or deployment; implementation/design gates and the two state systems remain unchanged. No pipeline configuration or operational CI/CD runtime is added.

## Public Workflow Guides

| Path | Responsibility |
| --- | --- |
| `docs/guides/planning_workflow.md` | Engineering Workflow guide covering backlog selection, planning, design approval requirements, feature-branch guidance, and the implementation, recovery, resumption, and finalization shared by both paths, including optional GitHub PR creation. |
| `docs/guides/repository_ci.md` | Maintainer setup, tracked-file inventory, diagnostics, validator rules, local/CI commands and failure behavior, separate protection/readback rollout, and manual release readiness/recovery. |

Public guides support readers of the README; they are separate from the four shared system documents required during installation.

## Repository Maintenance

| Path | Responsibility |
| --- | --- |
| `scripts/ci/common.py` | Sorted Git inventory, selected working-tree reads, isolated fixture root/file-list support, and shared diagnostic/count reporting. |
| `scripts/ci/check_metadata.py` | Repository-root command for safe initial YAML frontmatter, duplicate keys/names, required string fields, and directory/name consistency. |
| `scripts/ci/check_links.py` | Repository-root command for inventoried Markdown/HTML targets and supported heading/HTML fragments; skips code examples and external URLs without network requests. |
| `scripts/ci/check_catalog.py` | Repository-root command comparing current skill rosters, counts, installation versions, required system/license files, and supporting-reference targets; preserves historical claims without fetching releases. |
| `scripts/ci/check_whitespace.py` | Repository-root command for final newlines and trailing spaces/tabs; permits two-space Markdown hard breaks and skips explicit binary file types without decoding them. |
| `scripts/ci/requirements.txt` | Pinned Python 3.13 YAML/Markdown maintenance parser dependencies and their runtime dependencies. |
| `tests/ci/` | Standard-library regression tests for all four validators, using isolated temporary fixtures. |
| `.github/workflows/repository_ci.yml` | **Turtle repository CI** on PRs targeting `main` and pushes to `main`; pinned actions, Python 3.13, read-only permissions, checked-SHA logs, four failure-preserving validators, and regression discovery within a 15-minute timeout. |

These scripts read repository inputs without modifying workflow state. Intended new inputs and link targets must be staged to enter the Git inventory; fixture file lists avoid modifying the actual index. Automated checks do not establish contract/scenario correctness or satisfy human gates. After successful setup, remaining CI validators/tests continue after an earlier validation failure while retaining the failed job result; cancellation/setup failure leaves validation incomplete. No custom secrets, artifact uploads, cache service, release automation, or deployment is included. Hosted CI results and strict required-check enforcement including administrators remain unverified pending separate publication/protection rollout. Manual releases require maintainer inspection of passing CI for the exact revision; CI does not mechanically enforce release publication.

## Release Notes

`docs/releases/v2_3_0.md` records the published v2.3.0 minor release: optional CI/CD setup assessment, requirements ownership, the 28-skill catalog, compatibility, validation limits, and upgrade guidance from v2.2.0. It includes the release tag and publication date.

`docs/releases/v2_2_0.md` records the published v2.2.0 minor release: requirement-based TEST coverage, recovery and completion safeguards, compatibility, validation limits, and upgrade guidance from v2.1.0. It includes the release tag and publication date.

`docs/releases/v2_1_0.md` records the published v2.1.0 minor release: optional GitHub ticketing, the 27-skill overview, compatibility, validation limits, and upgrade guidance from v2.0.0. It includes the release tag and publication date.

`docs/releases/v2_0_0.md` preserves the published v2.0.0 release date, changes since v1.1.0, compatibility breaks, and migration steps. Git tags and GitHub Releases are separate publication artifacts.

## Shared System Documentation

| Path | Responsibility |
| --- | --- |
| `docs/system/workflow.md` | End-to-end phase order, bootstrap rules, skill roles, and recommended downstream project structure. |
| `docs/system/state.md` | Design-controller and plan-driven state sources, requirements approval metadata, detection rules, reconciliation, and external Issue/Git/PR ownership. |
| `docs/system/rules.md` | Cross-skill invariants for step state, debug routing, comprehension, and loop ordering. |
| `docs/system/design-workflow.md` | Design workspace schema, artifact ownership, controlled values, approvals, and planning handoff. |

## Public Assets

| Path | Responsibility |
| --- | --- |
| `assets/turtleAI.png` | README pixel-art overview of the skill catalog, optional design workflow, implementation loop, and two state systems. |
| `assets/Turtleai_logo/png/` | PNG logo variants, including the README header image. |
| `assets/Turtleai_logo/jpg/` | JPEG logo variants. |
| `assets/Turtleai_logo/svg/` | Vector logo variants. |
| `assets/Turtleai_logo/webp/` | WebP logo variants. |
| `assets/Turtleai_logo/pdf/` | PDF logo variants. |

## Repository-Owned vs. Generated Artifacts

The source repository owns the skill contracts, shared documentation, public workflow guides, release notes, foundation documents, maintenance scripts and dependency pins, README, and assets listed above.

The following paths are workflow outputs created when a repository uses Turtle. They are documented contracts but are not permanent source modules in this repository:

| Generated path | Purpose |
| --- | --- |
| `docs/briefs/<feature_slug>_brief.md` | Requirements summary/setup specification and explicit approval metadata; resolved CLARIFY or CI/CD owner, absent owner defaults to legacy CLARIFY. |
| `glossary.md` or established glossary | Confirmed project terminology, recorded incrementally. |
| `docs/adr/NNNN_<decision_slug>.md` or established convention | Architectural decisions and accepted tradeoffs, separate from backlog tasks. |
| `docs/backlog.md` | Prioritized backlog, optional TICKETS-owned Feature/Ticket associations, and separately controlled completion state. |
| `docs/analysis/repo_analysis.md` | Optional persisted repository analysis. |
| `docs/design/<feature_slug>/` | Audit, mockups, design specification, checkpoint, approval, and controller state. |
| `docs/plans/<feature_slug>_plan.md` | Ordered implementation plan and checklist state. |
| `docs/features/<feature_slug>.md` | Completed feature record. |

Do not treat an absent generated path as a missing Turtle source component unless the active workflow requires that artifact.

## Common Maintenance Routes

| Change | Primary location | Also review |
| --- | --- | --- |
| Repository-wide guardrail | `AGENTS.md` | Affected skills and system documents. |
| One skill's procedure or boundary | Its `.agents/skills/*/SKILL.md` | `docs/system/` when the contract is shared. |
| Workflow phase order or shared routing | `docs/system/workflow.md` | Affected skills, `architecture.md`, and README summary. |
| State source, values, or ownership | `docs/system/state.md` or `docs/system/design-workflow.md` | Owning skills, `docs/system/rules.md`, and `architecture.md`. |
| Plan-loop invariant | `docs/system/rules.md` | Implementation-loop skills and architecture. |
| Public usage or skill catalog | `README.md` | Confirm paths and version statements. |
| Brand or README imagery | `assets/` | README image references. |
| Repository structure | Tracked files and directories | Refresh `repo_map.md` and, when structural, `architecture.md`. |

## Protected and Special Paths

- `.git/` is repository metadata and must not be edited directly.
- `.agents/skills/*/SKILL.md` files are operational contracts; change them only when workflow behavior is intentionally in scope.
- `docs/system/` contains shared contracts; coordinate changes across every affected skill.
- `assets/` contains public branding; modify it only for an explicit branding or documentation change.
- Generated downstream artifacts have named owners. Do not modify controller state or plan checklist state outside the owning skill.
- `.DS_Store` files are ignored metadata and are not repository content.

## Notes

- There are no application client/server, API, data, migration, or deployment components.
- `scripts/ci/` provides local metadata, link, catalog, and whitespace validation with focused `tests/ci/` regressions and `.github/workflows/repository_ci.yml` wiring. Hosted execution and merge enforcement remain pending separately authorized rollout.
- Repository files are authoritative when this map or `architecture.md` becomes stale.
- Update this map when skills, system documents, entry points, tracked directories, or protected paths change.
