# Turtle AI Architecture

## Overview

Turtle AI is a repository-scoped Markdown workflow protocol executed through Codex skills. Engineers install it for small, reviewable, understood changes. This repository is the source distribution and reference implementation.

## System Model

```text
Engineer -> Codex loads AGENTS.md -> selected SKILL.md
                                       |
                docs/system/ + architecture.md + repo_map.md
                                       |
                repository inspection -> bounded change -> next gate/stop
```

There is no long-running Turtle process.

## Architectural Layers

| Layer | Location | Responsibility |
| --- | --- | --- |
| Guardrails | `AGENTS.md` | Safety, hierarchy, invariants. |
| Skills | `.agents/skills/` | 30 skill procedures and boundaries. |
| Shared contracts | `docs/system/` | Workflow, state, design, rules. |
| Foundation | `architecture.md`, `repo_map.md` | Blueprint and navigation. |
| Artifacts | Adopting repositories | Requirements, decisions, design, plans, records. |
| Public docs | `README.md`, `docs/guides/`, `docs/releases/`, `assets/` | Usage, releases, branding. |
| Maintenance | `scripts/ci/`, `tests/ci/`, `.github/workflows/` | Static checks, regressions, CI. |
| Documentation website | `scripts/website/`, `website/`, `tests/website/`, `.github/workflows/website_*.yml` | Static documentation builds, independent preview validation, and release publication. |

## Repository Structure

```text
.agents/skills/       30 skill contracts
docs/system/         four installed contracts
docs/guides/         public guidance
docs/releases/       release/migration history
scripts/ci/          validators/dependencies
tests/ci/            regressions
scripts/website/     static preview builder/pins
tests/website/       preview regressions
website/             content map, templates, static sources; dist/ ignored
.github/workflows/   CI and website publication
assets/              illustrations/logos
AGENTS.md            guardrails
architecture.md      blueprint
repo_map.md          navigation
README.md            entry point
LICENSE              MIT license
```

[The map](repo_map.md) lists skills/artifacts. Public guides are separate from installed contracts; release notes distinguish status from tags/GitHub Releases.

## System Boundaries

### Inside Turtle AI

Skill/shared contracts, artifact ownership, bounded changes, optional Issue/PR operations, and source validation. CI/CD requirements have a separate implementation handoff. Source-maintainer tooling builds static documentation previews and packages checked stable releases for publication.

### Outside Turtle AI

Codex execution, Git/GitHub services and permissions, Fly.io resources and permissions, adopting applications, and design rendering. The installed workflow has no client/server, API, database, authentication, worker, build, deployment, or telemetry runtime. The source documentation website is a separate presentation and deployment boundary. Live Fly hosting requires separate setup and rollout.

## Workflow Components

| Phase | Skills | Role |
| --- | --- | --- |
| Foundation | `turtle-agents`, `turtle-architecture`, `turtle-repo-map` | Foundation context. |
| Discovery | `turtle-ideate`, `turtle-clarify`, `turtle-ci-cd`, `turtle-backlog`, `turtle-tickets`, `turtle-analyze` | Grounded discovery. |
| Optional design | `turtle-design-next`, `turtle-design-audit`, `turtle-design-mockup`, `turtle-design-checkpoint` | Design and approval. |
| Planning | `turtle-plan` | Atomic plan. |
| Implementation | `turtle-engineer-execute`, `turtle-engineer-verify`, `turtle-engineer-checkpoint`, `turtle-engineer-test`, `turtle-engineer-debug`, `turtle-engineer-plan-step-update` | Execution and gates. |
| Hardening | `turtle-engineer-security`, `turtle-engineer-performance` | Risk review. |
| Finalization | `turtle-engineer-backlog-update`, `turtle-engineer-document`, `turtle-engineer-add`, `turtle-engineer-commit`, `turtle-engineer-push`, `turtle-engineer-pull-request` | Records and Git/PR. |
| Standalone QA | `turtle-site-qa` | Bounded browser checks and observed results in chat. |
| Standalone Deployment | `turtle-deploy` | Optional first Fly.io deployment of one local app, with preview, authorization, and live verification. |

## Request and Control Flow

Foundation -> Discovery -> Optional Design -> Planning -> Implementation Loop -> Hardening -> Finalization.

[Site QA](.agents/skills/turtle-site-qa/SKILL.md) runs independently and uses browser automation provided by the Codex environment. Its checks and results are scoped to the site and pages sampled in that run.

[Deploy](.agents/skills/turtle-deploy/SKILL.md) runs independently. It previews the local project, proposed files, and destination in chat. After explicit approval it writes the reviewed files and uses the authenticated Fly CLI to create the app and deploy the reviewed source. It verifies the live version and health through read-only checks and uses Fly evidence to reconcile partial failures. Fly.io owns app and deployment state.

Skills read `AGENTS.md` and required contracts/current artifacts; the two foundation files use [fingerprint-based context reuse](docs/system/rules.md#foundation-context-reuse), preserving bootstrap and dynamic-state/gate checks. Each derives state, performs its owned task, then stops/routes. Code establishes current behavior; plans/approved requirements establish test expectations. [Sequencing](docs/system/workflow.md); [usage](docs/guides/planning_workflow.md).

## State and Artifact Ownership

Two workflow state systems have single writers. Requirements approval and Git/GitHub metadata add no controller. [state.md](docs/system/state.md) defines detection and reconciliation.

### Requirements context

Brief owner is CLARIFY or CI/CD; absent means legacy CLARIFY, unknown/conflicting blocks handoff. Its slug is canonical downstream. Material revisions reset consolidated approval; BACKLOG/PLAN retain the approved brief. Approval cannot replace design approval or authorize implementation. [Ownership/formats](.agents/skills/turtle-clarify/references/artifact_formats.md); [handoff](docs/system/workflow.md#requirements-handoff).

### CI/CD setup requirements

[CI/CD](.agents/skills/turtle-ci-cd/SKILL.md) assesses one repo/app/service setup after foundation and writes only its brief. Approval proves neither infrastructure nor checks; no configuration/operations occur. [Setup specification](.agents/skills/turtle-ci-cd/references/setup_specification.md): choices, evidence, separate BACKLOG handoff.

### Optional ticket associations

TICKETS owns one backlog item's Feature/Ticket association; GitHub owns Issue content/state. Ticketing may precede planning with associated brief approval. [Ticket contract](.agents/skills/turtle-tickets/references/ticket_contract.md): identity, matching, readback, recovery. No sync service, distributed lock, or registry exists.

### Design state

`docs/design/<feature_slug>/workflow-state.md` is written only by `turtle-design-next`; specialists read it. User decisions/approval are explicit. Approved design permits backlog/planning, never production implementation. [Design contract](docs/system/design-workflow.md): schema, artifacts, values, and handoff.

### Implementation state

The first unchecked plan item stays active through EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST and necessary DEBUG. Only PLAN STEP UPDATE completes it after all gates; existing code alone is insufficient. No unchecked steps permits hardening/finalization.

TEST and PLAN STEP UPDATE require [verifiable checkpoint evidence](docs/system/rules.md#checkpoint-pass-evidence) for the active step and implementation. The checkpoint keeps the evaluated answers and result in the workflow conversation. If the result cannot be verified when work resumes, repeat the checkpoint.

[Rules](docs/system/rules.md) and [TEST modes](docs/system/workflow.md#test-modes) define requirement-grounded coverage, code/test repair, and validation evidence. Unresolved requirements/brief blockers, failures, and required unrun checks block completion. No persisted TEST schema exists.

### Git and PR finalization

Git owns index/commits/refs; GitHub owns PRs. ADD -> COMMIT -> PUSH -> optional PR are separate gated actions; direct pushes remain supported. COMMIT creates a commit unless message-only. Bare PUSH authorizes the resolved branch including main/master after checks/platform permissions.

[PR](.agents/skills/turtle-engineer-pull-request/SKILL.md) follows publication, defaults ready, supports draft/preview, reuses matching open PRs, never pushes/merges, and proves neither approval nor CI. [Contracts](repo_map.md#finalization) own targeting, tooling, failures; no new state writer.

### Supporting artifacts

[Artifact paths/writers](repo_map.md#repository-owned-vs-generated-artifacts). Foundation skills own their documents; CLARIFY owns glossary/ADR clarification writes.

## Architectural Principles

Comprehension before progress; bounded responsibilities; Markdown state/single writers; grounded facts; minimal changes; explicit approvals. Update all affected skills/system documents for shared changes. Read linked detail only when relevant.

## Security and Safety Model

[AGENTS.md](AGENTS.md)/skills protect secrets, protected paths, instruction conflicts, and ownership. Security/performance skills review completed work; host repositories own technical controls.

## Build, Run, and Deployment

Installation copies skills, four shared documents, and the license for Codex activation. Offline source validators use sorted Git inventory/working-tree reads; new paths need inventory inclusion, fixtures support isolated file lists. [CI guide](docs/guides/repository_ci.md): setup, rules, guarded regressions, diagnostics, rollout, manual releases.

One **Turtle repository CI** job runs on PRs to/pushes to `main`: pinned actions, read-only permissions, 15-minute timeout. Checks continue after validation failures, preserving failure; setup failure/cancellation leaves validation incomplete. No custom secrets/uploads/cache/release automation/deployment. Hosted results/strict enforcement remain unverified pending separate rollout. Releases need passing checks for the exact revision; static checks cannot replace scenario review/human gates.

### Documentation preview build

`scripts/website/build.py` reads one explicit source tree, release display label, and new/empty contained output. `content.py` admits mapped public Markdown/assets and named external repository evidence; `render.py` extracts sections/tokens, assigns stable headings, safely reconstructs HTML, and rewrites source links. Internal tracking, symlinks, unsafe HTML/URLs, and unresolved references fail before output writes. Only named shell CSS/JavaScript and mapped raster assets are emitted; nothing is copied recursively. Source-tree output is restricted to ignored `website/dist/`, never deleted/overwritten.

`website/content_map.json` maps the Markdown landing introduction at `/`, the complete README at `/guides/overview/`, public guides/system documents, skill contracts/supporting references, and explicitly released notes. `home.html` composes README definition/prerequisites/path summaries, catalog membership reconciled against every mapped whole-skill reference, and workflow-table gate purposes, conditional debug, and separately gated completion. Counts derive from that inventory. The README pointer supplies the featured release. The landing and `/releases/` list explicitly mapped released notes in descending numeric version order, with summaries and dates drawn from Markdown. Current and historical articles share inline contents and link to the applicable compatibility and upgrade headings. The reading routes at `/upgrades/` follow the source notes' upgrade headings; preview labels remain independent of the featured release. Complete README prompts/anchors remain on its reference route.

`setup.html` and `setup.js` provide the path chooser on the landing and at `/getting_started/`, with ordinary links to both guides when JavaScript is unavailable. Each guide combines its path-specific Markdown with shared README stages in independent native disclosures. The build preserves Markdown headings, prompt text, and local fragment links.

`base.html`, authored CSS, and `navigation.js` provide the responsive sidebar/Menu, cropped wordmark, preview context, keyboard/fragment focus, and shared resource footer. The exact company credit links safely in a new tab. Landing sections follow introduction → getting started → catalog → guides → releases, with paired desktop layouts and responsive stacking. Preview pages keep their unverified label. Verified release builds identify the selected stable tag.

`website/skill_reference_map.json` selects purpose, example context, outputs, and handoff sections from the mapped skill contracts and public supporting Markdown. The build resolves the selectors against the same prepared documents used by the preview and rejects missing coverage or stale selectors. The landing links to grouped categories at `/skills/`. `catalog.html` and `skill.html` present source-mapped summaries, prompts, outputs, handoffs, full contracts, and links to supporting references within the shared shell. The design and engineering routes compose mapped Markdown sections in `article.html` with inline contents, stable anchors, and build/resume links. `copy.js` copies the displayed Codex chat prompts on guide, setup, and skill pages and reports success or manual-copy feedback. The build generates a search index from the rendered reading text and headings of every mapped page. The shared search pane follows the landing introduction or the reading content. The builder emits a 404 recovery page and public build metadata with the release label and a commit for verified builds. The read-only site checker checks artifacts against the mapped source, verifies landmarks and local targets, and checks search coverage. The local Docker build packages checked output in a staged context and serves it through digest-pinned, unprivileged NGINX on port 8080. The server returns the generated recovery page with HTTP 404 and uses the unchanged build metadata for its health check. The read-only release tool selects the highest eligible published stable version, resolves its tag to a commit, and refreshes that evidence before deployment alongside the served metadata. Verified builds use a clean checkout and compare consumed inputs with that commit. [Website maintenance](docs/guides/website_maintenance.md) owns setup, commands, source selectors, HTML/link/output policies, and current limits; adopting projects do not install this tooling.

A separate **Turtle website checks** job uses a read-only event checkout on PRs targeting and pushes to `main`. It builds and checks a working-tree preview, then runs the website Python, Chromium, and Docker regressions. Website test pins in `scripts/website/requirements_test.txt` reuse the build requirements.

**Website Publish** serializes stable release selection, build, checks, and deployment in one GitHub Actions workflow. It matches the selected tag and commit to the event checkout, checks the generated site, runs the website regressions, and verifies the image web root against the checked files. Before registry publication and again before deployment of the verified digest, it revalidates the GitHub release and deployed site metadata. An authorized first deployment uses authenticated evidence of an empty Fly app in place of site metadata. These operations use an app-scoped Fly token and require no separate deployment state store.

## Key Dependencies

Codex, Git, Markdown tooling, project tools. Source validation uses Python 3.13/`.venv_ci` and pinned PyYAML, markdown-it-py, mdurl (`scripts/ci/requirements.txt`). Documentation previews use a separate `.venv_website` environment and independently pinned markdown-it-py/mdurl (`scripts/website/requirements.txt`); no frontend framework or Node runtime. Local container validation also uses Docker. Optional Issues/PRs need sufficient GitHub tools or authenticated CLI/API.

## Known Risks

Contract drift; stale foundation; static-check limits; unverified hosted CI/enforcement; conversational gate evidence; host-dependent design previews. Fixes require separate scope.

## Extension Points

Focused skills with coordinated ownership/routing/contracts; further contract/state validation.

## Maintenance Triggers

Refresh for changed roles, phases, ownership, schemas, boundaries, or integrations; update the map for paths, entry points, and protections.

## Open Questions

Durable per-step gate evidence; further automated contract/scenario checks; blocking verdicts/recovery for security/performance reviews.
