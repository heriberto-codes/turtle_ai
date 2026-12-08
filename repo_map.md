# Turtle AI Repository Map

## Purpose

Source navigation for maintainers/skills; generated outputs are separate. Foundation loading follows [context reuse](docs/system/rules.md#foundation-context-reuse) with per-invocation fingerprint checks and fresh-read fallback. Read linked procedures when relevant.

## Top-Level

| Path | Responsibility |
| --- | --- |
| `README.md`, `LICENSE` | Public entry point and MIT license. |
| `AGENTS.md`, `architecture.md`, `repo_map.md` | Guardrails, blueprint, navigation. |
| `.agents/skills/` | 28 repo-scoped skill contracts, published in v2.3.0. |
| `docs/system/`, `docs/guides/`, `docs/releases/` | Shared contracts, public guides, release history. |
| `assets/` | Illustrations and logos. |
| `scripts/ci/`, `tests/ci/` | Source validators, dependency pins, regressions. |
| `.github/workflows/repository_ci.yml` | Repository CI wiring; hosted/enforcement rollout unverified. |
| `.gitignore` | macOS metadata, root `.venv_ci/`, scoped Python caches. |

## Primary Entry Points

[README](README.md): introduction. [Architecture](architecture.md): blueprint. Skills below: procedures. [Engineering Workflow](docs/guides/planning_workflow.md): planning/finalization. [CI guide](docs/guides/repository_ci.md): maintenance.

## Skill Contracts

Every tracked skill lives at `.agents/skills/<skill-name>/SKILL.md`.

### Foundation

- `.agents/skills/turtle-agents/SKILL.md`
- `.agents/skills/turtle-architecture/SKILL.md`
- `.agents/skills/turtle-repo-map/SKILL.md`

### Discovery

- `.agents/skills/turtle-ideate/SKILL.md`
- `.agents/skills/turtle-clarify/SKILL.md`
- `.agents/skills/turtle-ci-cd/SKILL.md`
- `.agents/skills/turtle-backlog/SKILL.md`
- `.agents/skills/turtle-tickets/SKILL.md`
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


## Public Workflow Guides

The two guides above serve readers/maintainers; neither is an installed system contract.

## Repository Maintenance

`scripts/ci/common.py`: Git inventory, working-tree/fixture reads, diagnostics. `check_metadata.py`, `check_links.py`, `check_catalog.py`, `check_whitespace.py`: frontmatter, local links/fragments, distribution, whitespace. `requirements.txt`: Python 3.13 dependency pins. `tests/ci/`: isolated regressions. [CI guide](docs/guides/repository_ci.md): commands/rules, inventory, guarded discovery, rollout, manual releases. Checks do not establish scenario correctness or human gates; hosted enforcement remains unverified.

## Release Notes

Published [v2.3.0](docs/releases/v2_3_0.md): CI/CD/ownership, 28 skills. Earlier: [v2.2.0](docs/releases/v2_2_0.md) TEST safeguards; [v2.1.0](docs/releases/v2_1_0.md) tickets; [v2.0.0](docs/releases/v2_0_0.md) v1.1.0 migration. Notes retain dates, compatibility, validation limits, upgrades. Git tags/Releases are separate.

## Shared System Documentation

- [workflow.md](docs/system/workflow.md): phases, bootstrap, handoffs, downstream structure.
- [state.md](docs/system/state.md): state sources, detection, reconciliation, external ownership.
- [rules.md](docs/system/rules.md): global invariants, comprehension, recovery.
- [design-workflow.md](docs/system/design-workflow.md): design schema, values, ownership, approvals.

## Public Assets

`assets/turtleAI.png` is the README overview. `assets/Turtleai_logo/` contains `png/`, `jpg/`, `svg/`, `webp/`, and `pdf/` logo variants.

## Repository-Owned vs. Generated Artifacts

Source owns skills, shared/public docs, foundation, CI tooling, README, license, and assets. Workflow outputs below exist only when needed; absence is not a missing source component.

| Generated path | Writer |
| --- | --- |
| `docs/briefs/<feature_slug>_brief.md` | Resolved CLARIFY/CI/CD owner; absent metadata means CLARIFY. |
| `glossary.md` or established glossary | CLARIFY: confirmed terms. |
| `docs/adr/NNNN_<decision_slug>.md` or established convention | CLARIFY: qualifying decisions/tradeoffs. |
| `docs/backlog.md` | BACKLOG: items; TICKETS: Feature/Ticket; BACKLOG UPDATE: completion. |
| `docs/analysis/repo_analysis.md` | ANALYZE: optional persisted understanding. |
| `docs/design/<feature_slug>/` | Controller/specialists under design contract. |
| `docs/plans/<feature_slug>_plan.md` | PLAN authors; PLAN STEP UPDATE completes checkboxes. |
| `docs/features/<feature_slug>.md` | DOCUMENT: completed feature record. |

## Common Maintenance Routes

Guardrails -> `AGENTS.md`; procedure -> owning `SKILL.md`; shared order/state/rules -> system contracts above. Coordinate affected skills/docs. Structure -> map/architecture; public/catalog -> README; branding -> assets/references.

## Protected and Special Paths

Never edit `.git/` directly or expose secrets/`.env` contents. Skills and `docs/system/` are operational contracts: change intentionally and coordinate shared behavior. Modify `assets/` only for explicit branding/documentation scope. Generated artifacts have named writers; controller/plan checkboxes stay with their owners. `.DS_Store` is ignored metadata.

## Notes

No application/API/database/migration/deployment components. Repository facts prevail over stale docs. Refresh changed skills, docs, entry points, directories, and protections.
