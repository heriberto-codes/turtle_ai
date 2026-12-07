# Turtle AI Architecture

## Overview

Turtle AI is a repository-scoped, Markdown-based workflow protocol for AI-assisted software development. It runs through Codex skills rather than through an application server or executable runtime. Its purpose is to keep work small, reviewable, aligned with an explicit plan, and gated by engineer understanding.

The primary users are engineers who install or copy Turtle's skills into a software repository and then invoke the workflow through Codex. This repository is both the source distribution for those skills and the reference implementation of Turtle's workflow contracts.

## System Model

```text
Engineer request
      |
      v
Codex instruction loading -----> AGENTS.md
      |
      v
Skill routing ------------------> .agents/skills/<skill>/SKILL.md
      |                                  |
      |                                  v
      |                         docs/system/*.md
      |                                  |
      v                                  v
Repository inspection <---- architecture.md + repo_map.md
      |
      v
Owned Markdown artifacts and bounded repository changes
      |
      v
Next workflow gate or explicit stop
```

There is no long-running Turtle process. Each invocation loads the applicable instructions, derives current state from repository artifacts, performs one bounded responsibility, reports its result, and stops or routes to the next phase.

## Architectural Layers

| Layer | Location | Responsibility |
| --- | --- | --- |
| Repository guardrails | `AGENTS.md` | Concise, always-active rules, instruction hierarchy, safety boundaries, and workflow invariants. |
| Skill contracts | `.agents/skills/*/SKILL.md` | Procedures, inputs, outputs, ownership boundaries, stop conditions, and routing for the 28 working-source Turtle skills. |
| Shared system contracts | `docs/system/` | Cross-skill workflow, state, design, and global rule definitions. |
| Foundation context | `architecture.md`, `repo_map.md` | Current system blueprint and repository navigation used by every Turtle phase. |
| Workflow artifacts | Generated in adopting repositories | Requirements briefs, terminology, ADRs, backlog, design evidence, plans, analysis, and completed feature records that carry context and state between invocations. |
| Public documentation | `README.md`, `docs/guides/`, `docs/releases/`, `assets/` | Product introduction, quick start, workflow summary, reader guides, release and migration notes, branding, and visual documentation. |
| Repository maintenance | `scripts/ci/`, `tests/ci/`, `.github/workflows/repository_ci.yml` | Read-only Python inventory, metadata, local Markdown/HTML link/fragment, catalog/distribution, and whitespace validation with regression tests and CI wiring for the source repository; separate from the installed workflow. |

## Repository Structure

```text
.
|-- .github/workflows/    # Repository CI wiring; hosted execution/enforcement pending rollout
|-- .agents/skills/       # 28 repo-scoped Codex skill contracts in working source
|-- assets/               # README and brand imagery
|-- docs/guides/          # Public workflow guides
|-- docs/releases/        # Release status, changes, and migration notes
|-- docs/system/          # Shared workflow and state contracts
|-- scripts/ci/           # Local metadata/link/catalog/whitespace validation and pinned dependencies
|-- tests/ci/             # Focused maintenance-validator regressions
|-- AGENTS.md             # Always-active maintenance guardrails
|-- architecture.md       # This system blueprint
|-- repo_map.md           # High-level navigation map
|-- LICENSE               # MIT license and copyright notice
`-- README.md              # Public entry point
```

Turtle-generated feature artifacts such as `docs/briefs/`, `glossary.md`, `docs/adr/`, `docs/backlog.md`, `docs/plans/`, `docs/design/`, `docs/analysis/`, and `docs/features/` are part of the downstream workflow contract. They are not required to exist in this source repository unless Turtle is actively using them for its own feature work.

`docs/guides/` contains public reader guidance, including the Engineering Workflow guide covering planning, implementation, failure recovery, resumption, and feature finalization. These guides are separate from the four shared system documents copied during installation; they do not add installation requirements or change skill contracts.

`docs/guides/repository_ci.md` documents source-maintainer setup, inventory, metadata validation, supported local link/fragment syntax, section-scoped catalog/installation rules, whitespace/binary-file policy, CI failure behavior, protection/readback rollout, and manual release readiness. `scripts/ci/` is repository maintenance infrastructure, not an installed Turtle runtime. Metadata, link, catalog, and whitespace regression tests exist under `tests/ci/`. Repository CI wiring exists; hosted execution and required merge enforcement remain pending the separately authorized rollout.

`docs/releases/` records version scope, compatibility changes, upgrade guidance, and publication status. Unreleased notes describe a proposed release; Git tags and GitHub Releases remain separate publication actions.

## System Boundaries

### Inside Turtle AI

- Repository-scoped skill definitions and their routing rules.
- Shared workflow, state, design, and safety documentation.
- File naming, artifact ownership, and transition contracts.
- Bounded staging, commit creation, single-branch push, optional GitHub Issue creation/linking, and optional GitHub PR creation procedures carried out through Codex and repository tooling.
- CI/CD setup assessment and requirements authorship through `turtle-ci-cd`, with confirmed provider/hosting/release choices and a separate implementation handoff; that skill performs no pipeline configuration or deployment operation.
- Source-repository maintenance checks with deterministic Git inventory, safe skill-frontmatter validation, local Markdown/HTML link/fragment validation, current catalog/distribution comparisons, and whitespace validation without network requests.
- Source-repository GitHub Actions wiring for the validators and regression suite; hosted results and branch protection remain GitHub-owned and require separate rollout evidence.
- Public usage documentation and brand assets.

### Outside Turtle AI

- Codex skill discovery, instruction loading, reasoning, and tool execution.
- Git storage, authentication, remote branch protections, and the host repository's branching, review, and release policies.
- GitHub Issue/PR storage, API/CLI availability, authentication, permissions, Project organization, CI, approval, and merging.
- Application code, frameworks, databases, APIs, tests, and deployment systems in repositories that adopt Turtle.
- Optional rendering or visual-inspection tools used when producing design mockups.

Turtle's installed workflow does not provide an application runtime, API, database, authentication or authorization service, background worker, deployment target, package build, or telemetry service.

## Workflow Components

| Phase | Skills | Architectural role |
| --- | --- | --- |
| Foundation | `turtle-agents`, `turtle-architecture`, `turtle-repo-map` | Establish repository rules, system structure, and navigation context. |
| Discovery | `turtle-ideate`, `turtle-clarify`, `turtle-ci-cd`, `turtle-backlog`, `turtle-tickets` (optional), `turtle-analyze` | Develop grounded understanding, clarify general or CI/CD setup requirements, persist candidate work, and optionally associate one backlog item with a GitHub Issue. |
| Optional design | `turtle-design-next`, `turtle-design-audit`, `turtle-design-mockup`, `turtle-design-checkpoint` | Produce and approve isolated design evidence without changing production code. |
| Planning | `turtle-plan` | Convert one backlog item, its approved requirements brief when associated, and any approved design into an atomic implementation plan. |
| Implementation | `turtle-engineer-execute`, `turtle-engineer-verify`, `turtle-engineer-checkpoint`, `turtle-engineer-test`, `turtle-engineer-debug`, `turtle-engineer-plan-step-update` | Implement one plan step through correctness, comprehension, testing, recovery, and controlled state transition. |
| Hardening | `turtle-engineer-security`, `turtle-engineer-performance` | Review completed behavior for security and performance risks. |
| Finalization | `turtle-engineer-backlog-update`, `turtle-engineer-document`, `turtle-engineer-add`, `turtle-engineer-commit`, `turtle-engineer-push`, `turtle-engineer-pull-request` | Close backlog state, record the completed feature, then stage reviewed changes, create a commit, push existing commits, and optionally open a GitHub PR through separate invocations. |

## Request and Control Flow

The top-level workflow is:

```text
FOUNDATION -> DISCOVERY -> OPTIONAL DESIGN -> PLANNING
           -> IMPLEMENTATION LOOP -> HARDENING -> FINALIZATION
```

For a typical skill invocation:

1. Codex loads `AGENTS.md` and selects the smallest applicable skill.
2. The skill reads `architecture.md`, `repo_map.md`, its required system contracts, and the current workflow artifacts.
3. Repository files remain the source of truth for existing implementation when documentation and tracked behavior conflict. TEST expectations instead derive from the active plan and available approved requirements; observed code or test output alone does not define intended results.
4. The skill derives state rather than asking for information already recorded in an owned artifact.
5. The skill performs only its declared responsibility and modifies only artifacts it owns.
6. The skill returns a bounded result, stop condition, or next valid route.

## State and Artifact Ownership

Turtle uses repository files as durable coordination boundaries.

### Requirements context

Requirements briefs use `docs/briefs/<feature_slug>_brief.md`. Optional `requirements_owner` identifies `turtle-clarify` or `turtle-ci-cd`; absent metadata means legacy CLARIFY ownership and does not require rewriting old briefs. New CI/CD setup briefs explicitly record their owner. CLARIFY additionally owns confirmed terminology in `glossary.md` (or the established glossary) and qualifying ADRs under `docs/adr/`; CI/CD writes only its authorized brief. Both ask one question at a time, preserve decisions on resumption, and require explicit approval of the consolidated brief. Material revisions reset status to draft and clear current approval metadata. Brief approval is document metadata, not a third workflow controller or implementation completion state.

Validate ownership before edits, approval, or handoff. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation; subject matter and slugs never transfer it. Briefs about building the CI/CD skill remain CLARIFY-owned when unmarked. CLARIFY stops and recommends CI/CD for CI/CD-owned briefs, including indirect TICKETS fallback; CI/CD similarly routes explicit/legacy CLARIFY briefs back without edits. BACKLOG/PLAN validate owner metadata and route incomplete/materially changed requirements to the resolved authoring skill, never silently taking ownership or bypassing a draft through another source. Inaccessible briefs/ownership remain blockers. This dispatch preserves existing ticket contracts and generic owner-based TEST/DEBUG recovery.

BACKLOG creates or reuses an item with a relative brief link; PLAN reads and retains the same approved requirements and relevant ADRs. Draft/missing/ambiguous approval, blocking questions, and unverified critical assumptions stop this handoff. Existing ideation and approved-design paths remain supported when no brief is associated. Requirements approval cannot replace design approval or authorize implementation; conflicts require reconciliation through the owning skills.

In a brief-based handoff, its recorded snake_case `feature_slug` is the canonical identity shared by brief, design, and plan. BACKLOG preserves it and PLAN reconciles it before selecting artifact paths or checking design approval. Conflicting explicit slugs, brief filenames, or known existing artifact identities stop the handoff; a different backlog title cannot bypass design evidence by changing the lookup directory.

### CI/CD setup requirements

`turtle-ci-cd` runs in Discovery after foundation context for one selected repository-wide or application/service scope. It resolves ambiguous targets before writing, inspects stack/commands/CI/hosting/releases, and resumes the same brief and identity. It respects existing providers, recommends GitHub Actions with confirmation for GitHub without CI, and treats missing applicable hosting as a separate documented developer choice based on application needs, budget, and constraints. Other CI providers retain explicit limits on detailed support; current official documentation supports provider-specific advice rather than fixed prices or universal account promises.

Default recommendations are automatic checks and a deliberate developer production release action after required checks. Automatic production deployment requires explicit selection; manual release triggers and protected-environment reviewer approval are distinct capabilities to verify. The brief covers applicable commands/triggers, builds/artifacts, environments/releases, credential names/purposes and permissions without values, costs, prerequisites, observable post-deployment checks, and recovery limits. Missing commands remain visible gaps; non-applicable hosting/deployment sections are explained. Critical unsupported details or unverified assumptions keep requirements draft.

The existing brief is the setup specification; no additional controller, registry, or specification file exists. Consolidated approval recommends a separate BACKLOG invocation and stops, preserving BACKLOG -> PLAN -> implementation and independent design gates. Approval proves neither executed checks nor working infrastructure/deployment. The skill never changes configuration/tests, installs dependencies, provisions accounts/infrastructure, changes credentials/permissions, executes checks/pipelines/releases/rollbacks, merges, publishes releases, or changes completion state.

### Optional ticket associations

`turtle-tickets` creates or reuses one GitHub Issue for one selected existing backlog item and owns only that item's stable `Feature:` identity and verified `Ticket:` link. The associated brief's reconciled slug remains canonical; otherwise a saved Feature identity survives title changes and is reconciled with known artifact identities. BACKLOG preserves metadata; PLAN reads it and includes an existing ticket link in newly created plans. No ticket is mandatory, and existing plans are not synchronized.

GitHub owns Issue state; associations add no controller or registry. Normal invocation authorizes one create/reuse and local association when scope/destination are clear; preview is read-only. Ticketing may precede planning and does not require completed implementation or PR gates, but an associated brief must be approved. Duplicate discovery covers open/closed Issues, and title-only candidates require confirmation. Unknown outcomes stop automatic creation; failed local saves preserve the Issue and report partial success. Full success requires remote and local readback. One active run per feature is a usage constraint without distributed locking or exactly-once guarantees. Project placement and labels/assignees/milestones remain manual; no existing Issue updates or background synchronization occurs.

### Design state

- Source of truth: `docs/design/<feature_slug>/workflow-state.md`.
- Sole writer: `turtle-design-next`.
- Specialist design skills may read controller state but may not edit it.
- Explicit user decisions are required for section confirmation, direction selection, requested revisions, and final design approval.
- Approved design may authorize backlog creation and planning, never production implementation.

### Implementation state

- Source of truth: `docs/plans/<feature_slug>_plan.md`.
- Active step: the first unchecked `[ ]` checklist item.
- Sole completion writer: `turtle-engineer-plan-step-update`.
- The active step remains unchecked through execute, verify, engineer checkpoint, test, and any debug cycle.
- No unchecked items means implementation is complete and may proceed to hardening and finalization.

TEST mode A reviews requirement-grounded coverage in a compact table mapping relevant behaviors to sources, selected cases, expected results, and mistakes caught, retaining exact test paths and update/add decisions and explaining significant omissions. Case selection is minimal and risk-based, including relevant boundaries, invalid inputs, and failure states. Mode A remains read-only; mode B implements only its actionable scope, reusing existing coverage when sufficient.

Associated briefs are discovered from existing plan/backlog references and retain explicit approval safeguards. A clear plan suffices when no brief is associated. Missing/inaccessible/unapproved associated briefs, unspecified expectations, and conflicting requirements block affected tests and TEST completion while unaffected cases may proceed. Request clarification/reconciliation through the owning skills without automatically prioritizing plan or brief or rewriting requirements in TEST/DEBUG; refresh mode A if resolution changes coverage before mode B.

A clear requirement/code mismatch permits a requirement-based test and reported failure. Preserve correct expectations; test corrections need requirement-based justification, never just observed output or a desired pass. TEST cannot change feature logic, including for testability. DEBUG distinguishes code/test issues from unresolved requirements and stops unclear/mixed fixes pending evidence. Code repairs follow EXECUTE, VERIFY, ENGINEER CHECKPOINT, and TEST; test repairs require fresh applicable validation and retain checkpoint PASS requirements.

Implemented tests do not establish passing validation. Report actual checks, outcomes, failures, execution limitations, and unresolved expectations, distinguishing walkthrough evidence from executed checks. PLAN STEP UPDATE rejects failing validation, required unrun checks, and unresolved TEST expectations/conflicts or associated-brief blockers even if all executed tests pass. These rules add no phase, controller, coverage registry, or persisted TEST status schema; existing loop order and checkbox ownership remain unchanged.

### Git and PR finalization

Git remains the source of truth for staging, commits, and remote branch refs; no Turtle state file is added. `turtle-engineer-add` owns scoped index updates, `turtle-engineer-commit` owns one ordinary commit from the reviewed index, and `turtle-engineer-push` owns publishing existing commits to one resolved branch. They cannot change plan/backlog completion state or bypass unfinished gates.

`turtle-engineer-pull-request` owns PR text preparation and optional creation after push; it defaults to ready for review, supports explicit draft creation after the same gates, and returns exact matching open PRs unchanged. Preview is read-only and may describe committed unpublished work with outstanding gates labeled. Creation requires a clean attached branch and a published head matching reviewed local HEAD, with head and base resolved independently. GitHub owns PR state; no third Turtle state system is introduced. PR creation neither changes completion markers nor implies approval, passing CI, or merge. PR review workflows begin implementation on an appropriate feature branch; these finalization skills never create or switch branches.

The PR skill prefers sufficient connected GitHub tools, with authenticated CLI/API fallback and explicit targets preventing implicit pushes or forks. It never pushes, modifies existing PRs, merges, or enables auto-merge. COMMIT routes PR drafting to PR preview; PUSH may recommend PR creation after a verified push/synchronized result without invoking it. Direct-push workflows remain supported.

Each invocation authorizes only its named action when scope is clear. A bare `turtle-engineer-push` authorizes pushing the current branch to its resolved destination after the usual checks, including a local or destination main/master branch, without additional branch confirmation. Preview-only requests remain read-only, and platform permissions still apply. Ambiguous scope or configuration and rejected operations stop without automatic repair. A normal `turtle-engineer-commit` now creates a commit; an explicit message-only request preserves read-only drafting.

### Supporting artifacts

| Artifact | Owner or primary writer | Purpose |
| --- | --- | --- |
| `AGENTS.md` | `turtle-agents` | Repository conventions and safety constraints. |
| `architecture.md` | `turtle-architecture` | Current structural blueprint and constraints. |
| `repo_map.md` | `turtle-repo-map` | High-level navigation and protected paths. |
| `docs/briefs/<feature_slug>_brief.md` | Resolved `turtle-clarify` or `turtle-ci-cd` owner; absent metadata means legacy CLARIFY | Requirements summary/setup specification and explicit draft/approved metadata. |
| `glossary.md` or established glossary | `turtle-clarify` during clarification | Confirmed project-specific terminology, recorded as resolved. |
| `docs/adr/NNNN_<decision_slug>.md` or established ADR convention | `turtle-clarify` during clarification | Confirmed choices with costly reversal, surprising context, and real tradeoffs. |
| `docs/backlog.md` | `turtle-backlog` for items, `turtle-tickets` for Feature/Ticket associations, `turtle-engineer-backlog-update` for completion | Candidate work, optional verified Issue associations, and completed feature state. |
| `docs/design/<feature_slug>/` | Design controller and specialist skills according to contract | Audit, mockups, decisions, approval, and controller state. |
| `docs/plans/<feature_slug>_plan.md` | `turtle-plan`, then `turtle-engineer-plan-step-update` for checklist transitions | Ordered implementation steps and progress. |
| `docs/analysis/repo_analysis.md` | `turtle-analyze` when persistence is useful | Optional repository understanding. |
| `docs/features/<feature_slug>.md` | `turtle-engineer-document` | Final implementation record. |

## Architectural Principles

- **Comprehension before progress:** engineer understanding is a required gate, not an optional review.
- **One bounded responsibility:** each skill owns a narrow phase and must not bypass another skill's gate.
- **Explicit state:** durable Markdown artifacts carry design and implementation state between invocations.
- **Single-writer transitions:** controller and plan state have named owners to prevent conflicting updates.
- **Repository grounding:** tracked behavior establishes existing implementation; active plans and approved requirements establish intended test results. Unresolved requirements conflicts require reconciliation.
- **Minimal change:** skills preserve existing patterns, avoid scope expansion, and stop on unresolved conflicts.
- **Human approval:** design choices, comprehension, destructive operations, and ambiguous conflicts are not inferred.

## Security and Safety Model

Turtle's security model is procedural. `AGENTS.md` and individual skill boundaries prohibit exposing secrets, modifying protected or generated paths without authorization, silently resolving conflicting instruction files, or crossing workflow ownership boundaries. Security and performance skills review completed changes, while the host repository remains responsible for technical controls such as authentication, authorization, secret storage, dependency policy, and deployment security.

## Build, Run, and Deployment

Turtle's installed workflow has no application compilation, startup, or deployment process. It is activated when a compatible Codex environment opens the repository and discovers `.agents/skills/`. Adopting projects install the workflow by copying skills, shared system documents, and the license; they do not need the source repository's maintenance dependencies.

Source maintainers use Python 3.13 in a local `.venv_ci` environment with the runtime dependencies pinned in `scripts/ci/requirements.txt`. `python scripts/ci/check_metadata.py` validates the initial YAML frontmatter of inventoried Turtle skills. `python scripts/ci/check_links.py` validates inventoried Markdown/HTML references and supported heading/HTML anchors using Markdown tokens and standard-library HTML/URL utilities. `common.py` selects sorted Git-tracked paths, reads current working-tree UTF-8 inputs, rejects missing/empty inventories and unsafe input paths, and provides file/line diagnostics and counts. Isolated fixture roots and file lists are supported without changing the real index. New files and link targets must enter the Git inventory before they are included. See the [repository validation guide](docs/guides/repository_ci.md) for setup and exact rules.

`python scripts/ci/check_catalog.py` compares discovered skills with the named current rosters, checks current installation counts and source-version agreement, and checks required system/license files and supporting-reference targets. Section-scoped comparisons preserve upgrade notes, release history, and the older overview illustration. It neither fetches releases nor executes installation instructions.

`python scripts/ci/check_whitespace.py` checks inventoried UTF-8 text for final newlines and trailing spaces/tabs, allowing exactly two trailing spaces on nonblank Markdown lines. Explicit binary file types are skipped without decoding; SVG and extensionless text remain checked. It uses the shared reader and standard library without rewriting files.

`.github/workflows/repository_ci.yml` defines one unconditional **Turtle repository CI** job on `ubuntu-24.04` for pull requests targeting `main` and pushes to `main`, without path/change filters. Full-SHA-pinned checkout/setup actions, checkout without persisted credentials, `contents: read`, Python 3.13, an isolated `.venv_ci`, and a 15-minute timeout bound its execution. Logs identify the event and checked-out revision; PRs check their merge revision and pushes check their pushed revision. After successful dependency setup, all four validators and the regression suite run in separate steps even after an earlier validation failure, unless cancelled; failures remain failed. Setup failures prevent validation and fail the job. No custom secrets, artifact uploads, cache service, release trigger, or deployment is added.

Hosted PR/push results and strict required-check enforcement for administrators remain unverified pending separately authorized publication and protection rollout. The guide requires fresh settings/readback and blocked-merge evidence while preserving existing protections. Maintainers inspect passing checks for the exact source revision before manual release publication; CI does not mechanically gate releases. Contract/scenario review and Git diffs still require separate validation, and automated checks do not replace human workflow gates.

## Key Dependencies

- A Codex environment that supports repository-scoped skills and `AGENTS.md` instructions.
- A Git repository that stores skill definitions, system documentation, and generated workflow artifacts.
- Markdown-compatible tooling for reading and reviewing the contracts.
- Git, Python 3.13, and pinned PyYAML, markdown-it-py, and mdurl packages for source-maintainer validation only. Metadata validation uses PyYAML; link validation uses markdown-it-py and its mdurl dependency.
- Host-repository tools required by the software being planned, implemented, tested, or reviewed.
- Sufficient connected GitHub tools or authenticated GitHub CLI/API access when optional Issue or PR workflows are used; other workflows do not require GitHub.

## Known Risks

- **Contract drift:** duplicated concepts across skills and system documents can diverge without automated cross-contract checks.
- **Stale foundation context:** inaccurate architecture or navigation files can misdirect every downstream phase that reads them.
- **Limited automated validation:** local metadata/link/catalog/whitespace validation, focused regression tests, and repository CI wiring exist. Hosted results and required merge-check enforcement remain unverified until separate rollout; static success does not establish workflow-contract correctness.
- **Conversational gate evidence:** some verification, comprehension, and testing results exist primarily in the active conversation rather than durable per-step records.
- **Tool-dependent design verification:** preview rendering and visual inspection depend on capabilities available in the host environment.

These risks are documented here for visibility. Resolving them requires separately scoped workflow changes.

## Extension Points

- Add a new phase by defining a focused skill contract, its inputs and outputs, artifact ownership, routing, and corresponding shared documentation.
- Extend an existing phase by updating its owning `SKILL.md` and every affected shared contract in the same change.
- Add automated validation around frontmatter, links, cross-skill references, artifact ownership, and state transitions without changing the Markdown-first architecture.

## Maintenance Triggers

Refresh this document when any of the following changes:

- skill categories, names, or responsibilities
- workflow phase order or routing
- state source of truth or single-writer ownership
- generated artifact locations or schemas
- instruction hierarchy or repository boundaries
- build, validation, integration, or deployment characteristics

Refresh `repo_map.md` whenever tracked paths, entry points, or protected locations change.

## Open Questions

- What durable format should capture per-step gate evidence across Codex sessions?
- Which contract and scenario checks should become the repository's first automated validation suite?
- Should security and performance reviews gain explicit blocking verdicts and repair routing?
