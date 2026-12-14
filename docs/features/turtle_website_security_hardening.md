# Turtle AI Website Security Hardening

## Summary

- Restricted production publishing to eligible stable releases and tightened the browser security policy for the static documentation site. [Approved brief](../briefs/turtle_website_security_hardening_brief.md) · [Completed plan](../plans/turtle_website_security_hardening_plan.md)
- Corrected the maintainer guide after the security review found that its setup instructions still referred to the retired repository secret. [Website maintenance guide](../guides/website_maintenance.md#flyio-setup)

## Architecture Impact

- A read-only job selects the eligible stable release. The production job verifies the release ID, tag, event commit, and checkout before building. It checks the image against the built site and revalidates release eligibility before pushing the image and again before deploying its verified digest. [Website Publish workflow](../../.github/workflows/website_publish.yml)
- NGINX applies an enforced Content Security Policy to regular and custom 404 responses. The policy blocks framing from every origin and permits the site resources exercised during validation, including the specific WakaTime badge. [NGINX configuration](../../website/nginx.conf)

## Decisions

- Protect release-like tags with a maintainer-only bypass for creation, updates, and deletion. Admit the same tag patterns to `website-production` and use the release selector to determine eligibility. [Release tag ruleset](https://github.com/heriberto-codes/turtle_ai/rules/29414835)
- Store the named, expiring app-scoped token as `WEBSITE_FLY_DEPLOY_TOKEN` in `website-production`. The publish step passes it to Fly CLI as `FLY_API_TOKEN`. The guide retains the instructions for secure input and keeping the value out of files and logs. [Website maintenance guide](../guides/website_maintenance.md#release-publication-workflow)
- Review the resource policy in report-only mode before enabling enforcement. Enforce the framing restriction throughout the preview and production rollout.

## Test Impact

- Website Checks ran on the [hardening merge revision](https://github.com/heriberto-codes/turtle_ai/commit/aa6f0b21ffc992c0d222692589aa832f79f099c5) and passed 115 tests with zero skips. The suite covers release eligibility and checkout mismatches, image and deployment guards, response headers on regular pages and the custom 404, and Chromium navigation, search, clipboard, asset loading, and framing behavior.
- The guide correction passed comparison with the workflow and the link and whitespace validators. The tracked-only link check flagged the backlog reference to the untracked brief. The same validators passed with the brief and plan included in an explicit read-only inventory. The security follow-up confirmed the documentation finding was resolved in the working copy.

## Deployment Notes

- [PR #15](https://github.com/heriberto-codes/turtle_ai/pull/15) integrated the hardening into `main`. The maintainer published [v2.5.1](https://github.com/heriberto-codes/turtle_ai/releases/tag/v2.5.1) from the checked [PR #16 merge commit](https://github.com/heriberto-codes/turtle_ai/commit/9488790bdc02144304473b2b949838273a547b46), which triggered the production rollout.
- [Website Publish](https://github.com/heriberto-codes/turtle_ai/actions/runs/49168153636) deployed the verified image digest `sha256:4601477608a24bbfe0ff4da98cc69693cc8b1a372b55a1d026cb1718597eb1d8`. The Fly Machine matched that digest, and the public build metadata reported `v2.5.1` and commit `9488790bdc02144304473b2b949838273a547b46`. Live checks confirmed the enforced headers on successful and 404 responses. [Public build metadata](https://turtle-ai-docs.fly.dev/build_info.json)
- Confirmed removal of the one-time `WEBSITE_FIRST_DEPLOYMENT` repository variable. Removed the legacy repository-level `FLY_API_TOKEN` secret only after verifying the environment-backed rollout, then confirmed the dedicated secret remained in `website-production`.
