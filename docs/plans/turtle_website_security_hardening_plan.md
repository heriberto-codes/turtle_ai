# Harden Turtle AI Website Publishing and Browser Headers

**Selected backlog item** — harden Turtle AI website publishing and browser headers

**Feature slug** — `turtle_website_security_hardening`

## Architecture grounding

The website is a static build from allowlisted Markdown. Website Publish checks the selected GitHub release and exact commit, packages the checked output into an unprivileged NGINX image, and revalidates eligibility and served provenance before pushing the image and again immediately before deploying the verified digest to Fly.io. A separate workflow checks pull requests and pushes to `main`. The worktree's architecture and repository map still describe live rollout as pending. The published v2.5.0 site is already serving a verified release and commit, and the worktree and release snapshot have the same existing publication workflow. Use the current primary-branch baseline for integration. [Architecture](../../architecture.md#build-run-and-deployment) · [Repository map](../../repo_map.md#documentation-website) · [v2.5.0 release](https://github.com/heriberto-codes/turtle_ai/releases/tag/v2.5.0)

## Approved requirements grounding

Only the repository maintainer may create stable release tags. The production deployment job gets the app-scoped Fly credential through its GitHub environment. Clear the first-deployment variable and remove the repository-level credential after verifying deployment through the environment. Check a report-only Content Security Policy against the docs before enforcement, and block all framing. The existing approved site design governs navigation, search, and the appearance of the docs. [Approved security brief](../briefs/turtle_website_security_hardening_brief.md) · [Approved website design](../design/turtle_documentation_landing_page/approved-design.md)

## Tech stack

Python 3.13 build and release tooling, static HTML/CSS/JavaScript, NGINX 1.30.9 in a digest-pinned Docker image, GitHub Actions, and Fly.io. Existing website regressions use unittest, Chromium through Playwright, and Docker.

## Files impacted

- [Website Publish](../../.github/workflows/website_publish.yml) and [publication tests](../../tests/website/test_publish_workflow.py) for job gating and credential binding.
- [NGINX configuration](../../website/nginx.conf), [container tests](../../tests/website/test_container.py), and [browser tests](../../tests/website/test_browser.py) for headers and compatibility.
- External state includes GitHub tag rulesets, the production environment and Actions settings, and an app-scoped token on the existing Fly app. The existing [release selector](../../scripts/website/releases.py) and [stable-tag parser](../../scripts/website/content.py) define eligibility.
- The [website maintenance guide](../guides/website_maintenance.md) needs a follow-up correction to its Fly.io setup and release publication instructions.

## Data and database changes

The site continues to serve static files and existing build provenance. Collect CSP violations in the browser during validation.

## API endpoints

Use the existing `/build_info.json` health and provenance endpoint and `/search_index.json` for search. Browser diagnostics suffice for the report-only verification.

## Frontend components

Use the current shell, navigation, search, copy controls, deep links, and published assets as regression surfaces. Apply security headers in NGINX.

## Implementation approach

Protect the same set of release-like tag refs that the environment can admit, including both prefixed and unprefixed stable tags and supported build metadata. GitHub's ref patterns can be coarser than the site's version parser. Verify that rulesets cover every admitted ref and that the existing eligibility check still excludes prereleases and obsolete releases. Reuse the separate selection and publish responsibilities already present in the workflow by putting initial selection in a job without Fly credentials. Gate the production job on successful selection, and keep checkout verification, build, tests, image packaging, and publication in that job so the checked image stays on one runner. Keep the existing workflow concurrency group. The release event still deploys automatically after checks pass. [Deployment tag policies](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments#deployment-branches-and-tags) · [Tag protection rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)

Use a distinct environment secret, `WEBSITE_FLY_DEPLOY_TOKEN`, and expose it as `FLY_API_TOKEN` only to the publish step. A distinct name makes the first verified deployment attributable to the environment. On the browser side, exercise the report-only resource policy against an NGINX preview before enforcing it. Enforce the framing restriction independently during the preview, then include it in the full enforced policy. Use same-origin assets and search with narrowly verified exceptions for published external resources. [Secret scope](https://docs.github.com/en/actions/reference/security/secrets) · [NGINX response headers](https://nginx.org/en/docs/http/ngx_http_headers_module.html#add_header) · [Report-only CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy-Report-Only) · [Framing policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors)

## Risks and edge cases

- Check the GitHub bypass actor and its actual membership before activating tag protections. Verify the selected environment allows only governed tag refs so an otherwise writable branch or tag cannot access the credential.
- A split between selection and deployment can leave a candidate stale or introduce incorrect output transport. Validate the tag, release ID, commit, and checked-out revision again in the production job, and retain both existing revalidation guards.
- An overbroad CSP can break clipboard, local search fetches, or the external WakaTime badge. Check in the same container used to serve docs and cover the custom 404, where header inheritance matters.
- Keep the current site serving while changes wait for a genuine eligible release. Verify the hosted release with the environment secret before removing the legacy repository secret.
- The security review found that the setup guide still directs maintainers to recreate the retired repository secret. Following those instructions would put the credential outside the intended environment boundary and leave the workflow's required environment secret unconfigured on a fresh setup. Match both guide sections to the workflow's current credential binding. [Setup guide](../guides/website_maintenance.md#flyio-setup) · [Website Publish](../../.github/workflows/website_publish.yml)

## Security concerns

Keep deployment credentials scoped to the documentation app, out of code, logs, checked images, and job outputs. Keep the environment unavailable to pull requests and other branches, and the release workflow's GitHub permissions read-only. Use approved release tags and keep final deployment anchored to the verified digest. Keep framing protection active for all origins and make the resource policy as narrow as the checked site permits.

## Testing strategy

- Extend `tests/website/test_publish_workflow.py` with fixture assertions for the selection dependency, production environment, and distinct secret mapping. Keep coverage for failed checks, skipped candidates, registry mismatches, and the two revalidations. Reuse release fixtures for older releases, prereleases, and stable tag variants.
- Run the full website suite with Python 3.13, Chromium, Docker, Bash 4.4+, and jq using the [website maintenance guide](../guides/website_maintenance.md#website-checks). Check headers on the home, reading, custom 404, and provenance responses and preserve health, cache, content-type, and referrer behavior.
- Exercise navigation, search results, clipboard controls, and the published badge on the served container during report-only validation. Inspect browser CSP violations, then repeat the checks with enforcement and show that same-origin and cross-origin framing are both blocked.
- Confirm that [Repository CI](../../.github/workflows/repository_ci.yml) and [Website Checks](../../.github/workflows/website_checks.yml) pass on the exact commit selected for release. Check that the release note, README pointer, and website content map agree with the intended tag. [Release preparation checks](../guides/website_maintenance.md#select-and-verify-a-release)
- For hosted verification, read back rule targets and bypass, environment tag policy, and secret names. Verify a genuine eligible stable release passes through the environment job and compare the public tag and full commit with `/build_info.json` and the deployed digest. Use existing fixture outcomes for failure and skip scenarios.
- For the guide correction, compare both revised sections with the production job and publish step. Check that the environment, secret, and CLI variable names match, that the instructions retain app scope and expiry, and that the guide gives no directions to store the token at repository scope. Run the repository Markdown link and whitespace checks. This correction can be validated locally.

## Assumptions and unresolved questions

- The security review found a single publisher. Reconfirm that the selected GitHub bypass applies only to the repository maintainer before enabling it. If the current permission model cannot express this restriction, resolve that dependency before configuring protection.
- Production configuration, credential changes, and release publication require the appropriate authorization when those steps are reached. Local report-only validation is sufficient to qualify the candidate policy for enforcement. Hosted acceptance depends on the next genuine eligible release.
- Integration and release publication are separately authorized maintainer operations during rollout. Use the repository's normal review and merge process for the validated changes and the existing stable release process for publication. Each corresponding plan step requires readback evidence and the usual implementation gates. Turtle feature finalization follows hosted acceptance and legacy secret removal. [Turtle finalization](../system/workflow.md#finalization) · [Website release publication](../guides/website_maintenance.md#release-publication-workflow)

## Step-by-step plan

- [x] Use the bootstrap configuration referenced by `.github/workflows/website_publish.yml` to confirm production has a prior successful deployment, then remove `WEBSITE_FIRST_DEPLOYMENT` from GitHub Actions variables if present and verify its absence.
- [x] Configure and read back a GitHub tag ruleset covering every tag ref admitted for deployment by `.github/workflows/website_publish.yml`. Limit create, update, and delete bypass to the repository maintainer, and verify coverage against the stable-tag parser in `scripts/website/content.py`.
- [x] Configure the `website-production` GitHub Actions environment for `.github/workflows/website_publish.yml` with tag policies that admit only refs covered by the ruleset, then install an expiring token scoped to the app in `website/fly.toml` as the environment secret `WEBSITE_FLY_DEPLOY_TOKEN`. Verify the restrictions and secret name.
- [x] Bind `.github/workflows/website_publish.yml` to the production environment. Run release selection in a read-only job with no environment credential, gate the build and deploy job on its eligible result, verify the selected event checkout, and map the environment secret only into the publish step. Preserve concurrency, existing checks, both revalidations, and digest verification. Extend `tests/website/test_publish_workflow.py` for the new job and secret boundaries.
- [x] Add the report-only resource policy and enforced all-origin framing block in `website/nginx.conf`. Extend `tests/website/test_container.py` and `tests/website/test_browser.py` with header and compatibility checks on the served preview, then review browser violations for the current documentation journeys and assets.
- [x] Promote the verified resource policy to enforcement in `website/nginx.conf`, retain the all-origin framing block, and update the applicable assertions in `tests/website/test_container.py` and `tests/website/test_browser.py` to verify the enforced response and reader journeys.
- [x] Integrate the locally verified `.github/workflows/website_publish.yml`, `website/nginx.conf`, and their regression tests into `main` through the maintainer's normal review and merge process. Limit the integration diff to the reviewed hardening changes and record the resulting commit and its check results.
- [x] Have the maintainer publish the next genuine stable GitHub Release with explicit release authorization. Use a checked commit from `main` that includes the integrated workflow and CSP, with the matching release note in `docs/releases/` featured by `README.md` and mapped by `website/content_map.json`. Record the release tag, full commit SHA, and associated Website Publish run.
- [x] Observe the next genuinely eligible stable release through `.github/workflows/website_publish.yml` and verify the environment-backed deployment. Match the public provenance to the release tag and full commit, and match the deployed Fly digest to the workflow, then verify the live headers, health, 404, search, and representative documentation.
- [x] Remove the legacy repository Actions secret `FLY_API_TOKEN` after the environment-backed release passes. Verify that only the dedicated environment secret remains for `.github/workflows/website_publish.yml`.
- [x] Correct the Fly.io setup and release publication instructions in `docs/guides/website_maintenance.md`. Direct maintainers to store the named, expiring app-scoped token as `WEBSITE_FLY_DEPLOY_TOKEN` in the `website-production` GitHub Actions environment. Explain that the publish step in `.github/workflows/website_publish.yml` passes the secret to Fly CLI through the `FLY_API_TOKEN` environment variable. Preserve the instructions for secure input and keeping the token value out of files and logs.
