# Turtle Repository CI Plan

feature_slug: turtle_repository_ci

## Architecture grounding

Turtle is a Markdown-first distribution of 28 Codex skills and four shared system documents, with tagged source releases and manual installation. It has no backend/frontend framework, routing, API, application state, database, authentication service, package build, or deployment runtime. `architecture.md` permits automated validation around metadata and references without changing the workflow protocol. Existing validation is ad hoc; repository inspection confirms no reusable scripts, tests, or CI configuration. No architecture/implementation conflict was found.

Keep skill contracts, shared workflow semantics, human comprehension gates, artifact ownership, and plan checkbox transitions unchanged. The new Python tooling is repository maintenance infrastructure, not an installed Turtle runtime. Update foundation descriptions alongside the infrastructure they describe.

## Approved requirements grounding

Selected backlog item: **add GitHub Actions CI with required merge checks**.

Authority: [approved CI setup brief](../briefs/turtle_repository_ci_brief.md), owned by `turtle-ci-cd`, explicitly approved on 2026-12-03. Its filename, recorded identity, and requested slug agree. No saved Feature/Ticket metadata, referenced ADR, or matching design workspace exists. The [glossary](../../glossary.md#feature-identity-feature_slug) supplies the existing identity definition; no design approval gate applies.

| Brief acceptance criteria | Implementation and evidence |
| --- | --- |
| 1, 7: approved boundaries and separate phases | Retain the approved brief as read-only authority; this artifact plans work without claiming implementation or changing workflow state. |
| 2, 3: four reproducible checks and valid/invalid cases | Implement metadata, links/fragments, distribution/catalog, and whitespace validators with explicit rules and focused fixture tests. Preserve valid syntax, Markdown hard breaks, and historical release counts. |
| 4: both triggers, actual validation, required checks including admins | Add unconditional PR-to-main and push-to-main CI with one stable required result; configure and verify separate branch protection, including administrator enforcement. |
| 5: least privilege and unchanged human gates | Use `contents: read`, ordinary `pull_request`, no custom secrets, and no state-writing validator behavior. |
| 6, 8: CI only and selected runner/output policy | Standard hosted Linux, logs with revision/diagnostics, no artifact uploads, release/deployment automation, or paid service. Retain deliberate manual publication of checked revisions. |

## Tech stack

Retain Markdown/YAML skill sources. Add Python 3.13 maintenance scripts, standard-library `unittest`, PyYAML for safe frontmatter parsing, and `markdown-it-py` for CommonMark tokens; these parser dependencies add no application or test framework. Pin direct and transitive dependency versions in `scripts/ci/requirements.txt` after verifying compatible releases during implementation. Use a project-local virtual environment; do not depend on globally installed Python packages or historical Ruby fallbacks.

Use GitHub Actions on standard `ubuntu-24.04` runners with checkout and Python setup actions pinned to verified full commit SHAs. Verify current action/runtime compatibility when implementing rather than guessing immutable refs here.

Current official guidance consulted through Context7: [Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [status expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions), and [Markdown token parsing](https://markdown-it-py.readthedocs.io/en/latest/using.html#the-token-stream). [Protected-branch documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) establishes separate enforcement, unique check names, and administrator restrictions. Recheck provider settings before writes.

## Files impacted

- `scripts/ci/common.py`: shared deterministic file inventory, root handling, and diagnostics.
- `scripts/ci/check_metadata.py`, `scripts/ci/check_links.py`, `scripts/ci/check_catalog.py`, `scripts/ci/check_whitespace.py`: four independent repository-root command entry points.
- `scripts/ci/requirements.txt`: pinned maintenance dependencies.
- `tests/ci/test_metadata.py`, `tests/ci/test_links.py`, `tests/ci/test_catalog.py`, `tests/ci/test_whitespace.py`, `tests/ci/test_workflow.py`: focused regression tests, created through the TEST phase as coverage requires.
- `.github/workflows/repository_ci.yml`: automatic CI and stable check name.
- `docs/guides/repository_ci.md`: operational rules, commands, diagnostics, protection setup/readback, and manual release checks, introduced incrementally with the tooling.
- `.gitignore`: local validation environment and Python cache exclusions only.
- `README.md`, `architecture.md`, `repo_map.md`: maintenance entry points, new paths, and accurate limits as infrastructure is added.

External configuration: protection for `heriberto-codes/turtle_ai` branch `main`. The brief, backlog, existing feature records, historical releases, skill procedures, assets, and four installed system documents remain outside implementation edits. Fix a discovered source defect only when supported by approved rules and within the active step; do not rewrite valid content to appease a validator.

## Data / DB changes

None. Add no workflow controller, status registry, or persisted gate-evidence schema. GitHub stores check results and branch protection; existing Markdown artifacts retain their owners.

## API endpoints

No product endpoints. Maintainer rollout uses authenticated GitHub settings/check-run inspection for this explicit repository and branch. Prefer sufficient connected GitHub tools; use authenticated CLI/API when necessary. The CI token never configures protection.

## Frontend components

None. User-facing maintenance output consists of CLI diagnostics, GitHub check logs/results, and operational guidance.

## Implementation approach

Use four standalone commands invoked from the repository root: `python scripts/ci/check_metadata.py`, `python scripts/ci/check_links.py`, `python scripts/ci/check_catalog.py`, and `python scripts/ci/check_whitespace.py`. These are planned entry points, not existing capabilities. Each exits nonzero for invalid input, unreadable required files, empty required inventories, or internal errors; diagnostics identify file, line where available, and violated rule. Print a checked-file count so a vacuous run is visible.

Inventory version-controlled inputs deterministically through Git and read their current working-tree contents. Explain that intended new files must be staged to enter this inventory; explicit temporary fixture roots/file lists support tests without changing the real index. Never recursively inspect arbitrary local environments, ignored files, credentials, or `.git` contents. Validate the whole selected inventory rather than only the diff; file-level checks cannot depend on a PR base or full Git history.

| Check | Rules and boundaries |
| --- | --- |
| Metadata | Every `.agents/skills/turtle-*` directory has a readable `SKILL.md`; parse only its initial delimited YAML frontmatter with a safe loader that rejects duplicate keys. Require a mapping, nonempty string `name` and `description`, unique names, and a name matching the directory. Do not parse later Markdown separators as metadata or invent unsupported optional-field restrictions. |
| Local links/fragments | Parse Markdown inline/reference links, images, and embedded HTML `href`/`src` attributes, including multiline HTML. Resolve relative paths against the source file and root-relative paths against the repo; decode URL escaping and separate queries/fragments. Validate local existence and supported Markdown/HTML anchors, including same-file fragments, ATX/setext headings, inline-formatted headings, and duplicate heading suffixes. Derive GitHub-style heading IDs with tested punctuation/Unicode behavior. Ignore external schemes and protocol-relative URLs without network requests. Ignore fenced/indented examples and inline code; literal template paths are not links. Support explicit HTML IDs/named anchors. Document any genuinely unsupported fragment syntax with diagnostics rather than silently accepting it. |
| Catalog/distribution | Compare discovered skills against the README Skill Catalog and current rosters in `architecture.md`, `repo_map.md`, and `docs/system/workflow.md`; detect missing/duplicate/extra entries. Verify four required system documents, `LICENSE`, skill supporting-reference targets, and current installation instructions/counts in the README. Verify installation source versions agree within the current installation instructions. Select current claims by section/context, not by globally replacing or comparing every number: upgrade notes, published release notes, and the explicitly older 27-skill image remain historical. Do not fetch tags or assert that remote releases exist. |
| Whitespace | Check tracked maintained text such as Markdown, Python, YAML, plain text, `LICENSE`, and `.gitignore` for a final newline and forbidden trailing spaces/tabs. Permit exactly two trailing spaces on nonblank Markdown content lines as intentional hard breaks; reject blank-line whitespace, tabs, and excess trailing spaces. Skip binary brand assets by explicit file-type policy. Any other valid existing formatting needs a narrow documented rule and fixture, never a broad directory exclusion. |

Keep dependencies and helpers small; prefer parser tokens and standard-library HTML/URL utilities over a repository-wide link regex. Standard-library tests construct minimal temporary repositories/files, so malformed fixtures do not become broken documentation in the actual repository.

Create one job named **Turtle repository CI** in `.github/workflows/repository_ci.yml`. Trigger on `pull_request` targeting `main` and every `push` to `main`, without path filters or change-based job skipping. After checkout/setup/dependency installation, run the four validators in separate logged steps that still attempt remaining validators after an earlier validation failure, while retaining a failed overall result. Run the regression suite in the same job. Do not use `continue-on-error`, success-masking shell commands, optional validation, or skipped tests as success. Setup failure must also fail the job. Log the actual checked-out SHA and event; a PR checks its merge revision, while a push checks its pushed revision. Use a bounded timeout, `contents: read`, and checkout without persisted credentials. Add no artifact upload, cache service, privileged PR event, release trigger, publication credential, or deployment job.

Configure protection separately once the workflow has been published and its observed job context is known. Require **Turtle repository CI**, bound to the observed GitHub Actions app where supported; enable administrator enforcement and strict up-to-date checks. Preserve newly discovered protections rather than replacing them with a minimal payload. Do not add review quotas, a merge queue, or unrelated policy changes. Keep force pushes and deletions disabled. Read back the effective settings and active rules. Administrators able to edit protection are not prevented from changing policy itself; the requirement is that merges cannot bypass the configured required checks.

## Risks & edge cases

- False positives from example paths, HTML, escaped URLs, duplicate headings, and historical catalog prose could make CI unusable. Focused fixtures and a whole-repository baseline are required; exclusions need explicit reasons.
- Git inventory omits unstaged new paths. Operational instructions must state this limitation and tests must cover empty/missing inventory and filenames with spaces.
- GitHub accepts some skipped/neutral checks for protection. Keep the required job unconditional and ensure all four validators actually execute and pass before it succeeds. First-time fork approval may leave CI waiting; waiting is not a pass.
- Check-name drift or existing/new protection can block merges. Inspect fresh configuration, preserve it, and use the observed unique context rather than inventing another status name.
- Hosted runtime/action/package releases can change. Verify compatibility and immutable action pins during implementation, and keep all commands identical locally and in CI.
- Static success does not prove skill compliance, human comprehension, external URL availability, or a published release's correctness. Human contract/scenario review remains necessary.

## Security concerns

Parse YAML safely and never execute document examples or fixture content. Validation reads scoped repository inputs and writes no plan/backlog/controller state. Fork code runs with a read-only token, no custom secrets, and no `pull_request_target`. Pin trusted actions and dependency versions. Never print credentials or `.env` contents. Maintainers use existing authenticated access for settings; no PAT or administrator credential enters CI. Protection changes require fresh readback and must not weaken existing policy.

## Testing strategy

Each checkbox follows separate EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE invocations. TEST first maps approved expectations to coverage, then implements necessary tests under the exact paths above; tests are not implementation work in EXECUTE. Run `python -m unittest discover -s tests/ci -p 'test_*.py'` once coverage exists, plus applicable validators. Report actual outcomes and distinguish static inspection, fixture execution, and hosted results.

| Coverage | Expected evidence |
| --- | --- |
| Metadata | Valid frontmatter passes; malformed YAML, duplicate keys/names, missing/wrong-type fields, directory mismatch, missing file, and empty inventory fail. Later Markdown separators remain valid. |
| Links | Inline/reference/image and multiline HTML links pass; missing target and missing fragment fail. Include encoded spaces, root/same-file references, setext/duplicate/formatted/Unicode headings, explicit HTML anchors, and fake links in code that must be ignored. External links trigger no network calls. |
| Catalog | Current repository passes with historical 27-skill references intact; independently remove a skill, catalog entry, required system file/license, or installation version agreement and expect a targeted failure. Supporting-reference failures remain visible. |
| Whitespace | Final newline and intentional two-space Markdown breaks pass; missing final newline, trailing tabs/excess spaces, and whitespace-only lines fail. Binary assets are not decoded as text. |
| CI wiring | `tests/ci/test_workflow.py` checks the actual YAML's events, branch scope, runner, permissions, fixed job name, four command invocations, failure handling, test invocation, and absence of artifact/release/deployment actions. Inspect YAML with a loader that preserves event keys rather than YAML 1.1 coercing `on` to a boolean. Controlled validator failures demonstrate nonzero exits; do not substitute static workflow tests for a live run. |
| Hosted rollout/enforcement | Observe a PR-to-main run and a push-to-main run with checked SHAs and all validators. Observe a failing fixture change on a disposable PR branch blocking merge, then its correction passing. Read protection/rules and admin-visible merge eligibility for pending/failing checks; never attempt a destructive merge or bypass as a test. Read back administrator enforcement and required context/app binding. Do not publish intentionally invalid changes to main. |

The repository has no test harness today. Add only the small `unittest` suite needed for these validators; broad Markdown styling, network-link monitoring, application tests, performance benchmarks, and deployment tests are outside scope.

## Assumptions and unresolved questions

No blocking product requirements remain. Runtime/parser choices, stable check name, strict protection, and test paths above are implementation decisions within the approved scope. Exact package versions and action SHAs require implementation-time verification. The brief's dated GitHub evidence is sufficient for planning but must be refreshed before provider changes.

Bootstrap dependency: live Actions evidence and observed status names require publishing the reviewed workflow. This planning invocation neither publishes it nor changes settings. Complete local steps through their existing gates, then arrange a separately authorized maintainer publication before the final rollout step. Completed-work Git finalization skills must not be used to imply that the unfinished rollout has passed; if their gates prevent bootstrap publication, surface that constraint and obtain an explicit bounded publication instruction rather than bypassing the gates or checking off the rollout. No shared workflow contract change is proposed.

The last step remains pending until remote prerequisites and actual hosted/enforcement checks are satisfied. A local pass, written runbook, or configured protection alone does not complete the feature. Manual release publication continues only after passing CI for the exact selected revision and is not mechanically gated by this work. No version bump, release, merge, ticket, branch operation, or final feature record is part of this plan.

## Step-by-step plan

- [x] Add `scripts/ci/common.py`, `scripts/ci/check_metadata.py`, and pinned `scripts/ci/requirements.txt` for deterministic repository inventory, safe frontmatter validation, and actionable failures; add narrow local environment/cache exclusions to `.gitignore` and the initial setup/metadata commands in `docs/guides/repository_ci.md`, and align `architecture.md`, `repo_map.md`, and the README maintenance entry point with this first validation infrastructure.
- [x] Add `scripts/ci/check_links.py` using the shared inventory, Markdown tokens, and HTML/URL utilities to validate local targets and supported heading/HTML fragments while ignoring code examples and external destinations; record the exact supported syntax and command in `docs/guides/repository_ci.md` and its entry point in `repo_map.md`.
- [x] Add `scripts/ci/check_catalog.py` to compare current skill rosters and installation requirements against source files, detect distribution mismatches, and preserve historical counts/version prose; record its section-scoped rules and command in `docs/guides/repository_ci.md` and its entry point in `repo_map.md`.
- [x] Add `scripts/ci/check_whitespace.py` for final newlines and trailing-whitespace rules with explicit Markdown hard-break and binary-asset handling; record the rules and command in `docs/guides/repository_ci.md` and its entry point in `repo_map.md`.
- [x] Add `.github/workflows/repository_ci.yml` with the single stable `Turtle repository CI` job, both approved triggers, standard Linux runner, read-only token, pinned actions, all four validator commands and regression tests, revision logs, and failure-preserving execution; align the CI behavior, limits, local commands, protection runbook, and manual release instructions in `docs/guides/repository_ci.md`, `README.md`, `architecture.md`, and `repo_map.md`.
- [ ] After separately authorized publication of `.github/workflows/repository_ci.yml`, use `docs/guides/repository_ci.md` to inspect and configure `heriberto-codes/turtle_ai` main protection for the observed `Turtle repository CI` context, strict checks, and administrator enforcement while preserving existing protections; read back effective settings and satisfy hosted PR/push and blocked-merge validation before considering this rollout step complete, without merging, releasing, or adding credentials to CI.
