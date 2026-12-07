# Turtle Repository CI

## Summary

- Added four read-only repository validators for skill metadata, local links/fragments, catalog/distribution consistency, and whitespace, with focused regression tests and a [maintainer guide](../guides/repository_ci.md).
- Published the feature through [PR #9](https://github.com/heriberto-codes/turtle_ai/pull/9), now merged into `main`. GitHub Actions runs the stable **Turtle repository CI** check on pull requests targeting `main` and pushes to `main`.
- All six [plan steps](../plans/turtle_repository_ci_plan.md) and the matching [backlog item](../backlog.md) are checked complete. Completion reflects the required implementation, verification, engineer checkpoint, testing, and plan-step-update gates; individual gate evidence remains partly conversational.

## Architecture Impact

- Added source-maintenance tooling under `scripts/ci/`, standard-library regression tests under `tests/ci/`, and `.github/workflows/repository_ci.yml`. These files are separate from the skills and system documents copied into adopting repositories.
- Uses Python 3.13 with pinned PyYAML, markdown-it-py, and mdurl dependencies. No application runtime, API, database, workflow controller, or state registry was introduced.
- Automated consistency checks preserve the existing human comprehension and approval gates and do not write plan or backlog state.

## Decisions

- Inventory sorted Git-index paths and read their current working-tree contents. New files must be staged before ordinary validator commands include them. Reject unsafe paths, symlinks, and local environment/credential state; sanitize diagnostics.
- Parse initial skill frontmatter safely, reject duplicate keys, and require nonempty names/descriptions with unique directory-matching names.
- Parse Markdown/HTML references and supported headings/anchors, ignore code examples, and skip external destinations without network requests. Unsupported local fragment syntax fails explicitly.
- Compare current catalog and installation sections with source files while preserving historical counts and release prose. Permit intentional two-space Markdown hard breaks and skip explicitly listed binary formats.
- Use one unconditional job on `ubuntu-24.04` with a 15-minute timeout, full-SHA action pins, `contents: read`, and checkout credentials disabled. Log the checked revision; attempt remaining validators and tests after an earlier validation failure while retaining failure.
- Reject missing required test modules, zero discovered tests, skipped tests, and unsuccessful regression results. Keep branch protection separate from workflow execution and retain deliberate manual release publication.

## Test Impact

- Added 79 regression tests across metadata/inventory, links/fragments, catalog/distribution, whitespace, and workflow wiring. Fixtures cover valid and invalid inputs, missing/empty inventories, safe reads, sanitized failures, no-write behavior, historical claims, and failure-preserving test execution.
- Hosted [PR validation](https://github.com/heriberto-codes/turtle_ai/actions/runs/47730111257) and [main push validation](https://github.com/heriberto-codes/turtle_ai/actions/runs/47734152762) passed all four validators and the regression suite. These results cover the published implementation; finalization documentation was added afterward.
- Full-feature security and performance reviews covered PR #9 rather than only the final checkbox diff and found no actionable issues. The observed main job took about 14 seconds; this single run is operational evidence, not a benchmark.
- Disposable [PR #10](https://github.com/heriberto-codes/turtle_ai/pull/10) exercised an intentional metadata mismatch followed by its correction and was closed without merging. The completed rollout records blocked-merge validation; the later reviews did not recreate historical pending/failing merge observations.

## Deployment Notes

- Readback confirmed `main` requires **Turtle repository CI**, bound to the GitHub Actions app, with strict up-to-date checks and administrator enforcement. Force pushes and deletions remain disabled.
- CI adds no custom secrets, artifact uploads, cache service, release automation, or deployment. No version bump or release publication was performed for this feature.
- Manual release readiness still requires inspecting passing CI for the exact selected revision and completing the applicable human gates; this workflow does not mechanically gate tag or GitHub Release publication.

## Follow-ups / Accepted Risks

- Static validation does not establish skill compliance, engineer comprehension, external URL availability, or successful installation. Parser and dependency compatibility require maintenance when pins change.
- Maintainers able to edit branch protection can change policy. Enforcement describes the settings observed during review, not an immutable guarantee.
- Foundation documents and the rollout guide retain pre-rollout wording. This record captures the completed rollout; updating those files requires a separate scoped documentation change.
- Finalization documentation was not part of the cited hosted revisions and must enter the normal staging and CI flow before publication. No blocking feature follow-ups were identified.
