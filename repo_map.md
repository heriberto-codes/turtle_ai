# Turtle AI Repository Map

## Purpose

Source navigation for maintainers/skills; generated outputs are separate. Foundation loading follows [context reuse](docs/system/rules.md#foundation-context-reuse) with per-invocation fingerprint checks and fresh-read fallback. Read linked procedures when relevant.

## Top-Level

| Path | Responsibility |
| --- | --- |
| `README.md`, `LICENSE` | Public entry point and MIT license. |
| `AGENTS.md`, `architecture.md`, `repo_map.md` | Guardrails, blueprint, navigation. |
| `.agents/skills/` | 30 repo-scoped skill contracts. |
| `docs/system/`, `docs/guides/`, `docs/releases/` | Shared contracts, public guides, release history. |
| `assets/` | Illustrations and logos. |
| `scripts/ci/`, `tests/ci/` | Source validators, dependency pins, regressions. |
| `.github/workflows/repository_ci.yml` | Repository CI wiring; hosted/enforcement rollout unverified. |
| `.github/workflows/website_checks.yml` | Independent PR-to-main and push-to-main website preview, browser, and container checks. |
| `.github/workflows/website_publish.yml` | Serialized publication of checked stable-release images to Fly by digest. Live setup and rollout are pending. |
| `scripts/website/`, `tests/website/` | Isolated Python documentation preview build/pins and focused regressions. |
| `website/` | Explicit content map, shared/landing templates, authored CSS/JavaScript, static container configuration; `dist/` is ignored output. |
| `.gitignore` | macOS metadata, root `.venv_ci/`/`.venv_website/`, scoped CI/website Python caches, and `website/dist/`. |

## Primary Entry Points

[README](README.md): introduction. [Architecture](architecture.md): blueprint. Skills below: procedures. [Engineering Workflow](docs/guides/planning_workflow.md): planning/finalization. [CI guide](docs/guides/repository_ci.md): maintenance. [Website maintenance](docs/guides/website_maintenance.md): local preview, release provenance, and publication workflow.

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

### Standalone QA

- `.agents/skills/turtle-site-qa/SKILL.md`

### Standalone Deployment

- `.agents/skills/turtle-deploy/SKILL.md`

## Public Workflow Guides

[Engineering Workflow](docs/guides/planning_workflow.md) and [CI guide](docs/guides/repository_ci.md) serve readers/maintainers. [Introduction](docs/guides/introduction.md) supplies the landing headline/lead and current-documentation/preview explanation; [website maintenance](docs/guides/website_maintenance.md) owns build commands, public source/section/HTML/link policies, and limitations. These guides are separate from the four installed system contracts.

## Repository Maintenance

`scripts/ci/common.py`: Git inventory, working-tree/fixture reads, diagnostics. `check_metadata.py`, `check_links.py`, `check_catalog.py`, `check_whitespace.py`: frontmatter, local links/fragments, distribution, whitespace. `requirements.txt`: Python 3.13 dependency pins. `tests/ci/`: isolated regressions. [CI guide](docs/guides/repository_ci.md): commands/rules, inventory, guarded discovery, rollout, manual releases. Checks do not establish scenario correctness or human gates; hosted enforcement remains unverified.

## Documentation Website

| Path | Responsibility |
| --- | --- |
| `scripts/website/build.py` | Deterministic preview and verified-release builds, contained output, shared shell, and source-mapped pages and assets. |
| `scripts/website/check_site.py` | Read-only output inventory, source consistency, HTML landmarks/links, and search coverage checks. |
| `scripts/website/releases.py` | Read-only GitHub release selection, tag-to-commit resolution, checkout verification, and pre-deployment provenance checks. |
| `scripts/website/content.py` | Strict map/schema, contained public reads, inert frontmatter, explicit assets/repository evidence; independent of Git index. |
| `scripts/website/render.py` | Section/token extraction, stable headings, safe tables/HTML, preserved prompts, source link/asset rewriting. |
| `scripts/website/requirements.txt` | Independent Python 3.13 Markdown parser/runtime pins. |
| `scripts/website/requirements_test.txt` | Website build pins plus pinned Playwright and greenlet for validation. |
| `website/content_map.json` | Explicit sources, optional sections, routes/titles, raster assets and external evidence. |
| `website/skill_reference_map.json` | Per-skill section and prompt selectors resolved by `scripts/website/content.py` against mapped public Markdown. |
| `website/templates/base.html` | Responsive sidebar/Menu, escaped title/release label, honest preview context, shared resource footer. |
| `website/templates/home.html` | B introduction/gates, getting-started, inventory-backed category, guide and release summaries. |
| `website/templates/catalog.html`, `website/templates/skill.html` | Grouped catalog at `/skills/` and continuous skill references with source-selected examples, handoffs, full contracts, and links to supporting references. |
| `website/templates/setup.html`, `website/static/setup.js` | Setup choices and path preview on the landing and `/getting_started/`, plus direct links to the two setup guides. |
| `website/templates/article.html` | Continuous design, engineering, and release articles with source-mapped sections and inline contents. |
| `website/templates/releases.html` | Featured notes and release history on the landing and `/releases/`, with links to compatibility and `/upgrades/` reading guidance. |
| `website/templates/not_found.html` | Shared-shell 404 recovery page emitted at `/404.html`. |
| `website/static/search.js` | Keyword search of the generated `search_index.json`, with anchored results and browse recovery. |
| `website/static/copy.js` | Clipboard feedback for Codex chat prompts on guide, setup, and skill pages. |
| `website/static/styles.css`, `navigation.js` | Approved responsive shell/landing/footer, cropped wordmark, focus, Menu and fragment behavior; no-JavaScript navigation remains visible. |
| `website/Dockerfile`, `nginx.conf`, `.dockerignore` | Digest-pinned static server for checked output with directory indexes, HTTP 404 recovery, and a build metadata health probe. |
| `website/dist/` | Ignored generated previews and local container staging, never workflow state or installed artifacts. |

The map admits the introduction at `/`, complete README at `/guides/overview/`, setup chooser and staged guides at `/getting_started/`, `/getting_started/existing/`, and `/getting_started/new/`, public guides/system docs, skill contracts/references, and explicitly released notes. The builder renders all mapped inputs before writing new/empty output and emits only named static files and mapped raster assets. Landing counts reconcile the README category table with mapped whole-skill references; gate explanations come from the workflow table. The featured note follows the README pointer. Release history lists explicitly mapped notes, and upgrade reading routes link to the matching article sections without changing documentation context. Shell/footer links lead to the setup chooser, grouped catalog, and release history. Search indexes the rendered content of every mapped page, including historical release notes. The builder emits `/build_info.json` with the release label and a commit for verified builds. Verified builds check the clean release checkout against the selected tag and commit. The publication workflow revalidates GitHub and deployed site metadata before deploying the checked registry digest. The first deployment uses authenticated empty-app evidence with explicit app and commit authorization. [Website maintenance](docs/guides/website_maintenance.md) contains detailed policies/commands.

## Release Notes

- [v2.7.1](docs/releases/v2_7_1.md) adds the introduction video to the documentation homepage.
- [v2.7.0](docs/releases/v2_7_0.md) adds first-time Fly.io deployment and verifiable engineer checkpoint evidence.
- [v2.6.0](docs/releases/v2_6_0.md) adds standalone browser QA.
- [v2.5.1](docs/releases/v2_5_1.md) hardens website publishing and browser security headers.
- [v2.5.0](docs/releases/v2_5_0.md) adds the documentation website.
- [v2.4.0](docs/releases/v2_4_0.md) covers foundation context reuse and repository CI.
- [v2.3.0](docs/releases/v2_3_0.md) adds CI/CD requirements and ownership guidance.
- [v2.2.0](docs/releases/v2_2_0.md) strengthens TEST safeguards.
- [v2.1.0](docs/releases/v2_1_0.md) adds optional ticketing.
- [v2.0.0](docs/releases/v2_0_0.md) covers migration from v1.1.0.

Release notes include dates, compatibility details, validation limits, and upgrade guidance. Check Git tags and GitHub Releases for publication status.

## Shared System Documentation

- [workflow.md](docs/system/workflow.md): phases, bootstrap, handoffs, downstream structure.
- [state.md](docs/system/state.md): state sources, detection, reconciliation, external ownership.
- [rules.md](docs/system/rules.md): global invariants, comprehension, recovery.
- [design-workflow.md](docs/system/design-workflow.md): design schema, values, ownership, approvals.

## Public Assets

`assets/turtleAI.png` is the README overview. `assets/Turtleai_logo/` contains `png/`, `jpg/`, `svg/`, `webp/`, and `pdf/` logo variants.

## Repository-Owned vs. Generated Artifacts

Source owns skills, shared/public docs, foundation, CI and documentation-build tooling/pins, website map/templates/static sources, README, license, and assets. Website previews under `website/dist/` are ignored output. Workflow outputs below exist only when needed; absence is not a missing source component.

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

The installed Turtle workflow has no application runtime or infrastructure dependencies. The source website uses a static container and focused `tests/website/` regressions. Repository facts prevail over stale docs. Refresh changed skills, docs, entry points, directories, and protections.
