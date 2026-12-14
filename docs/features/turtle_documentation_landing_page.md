# Turtle AI Documentation Website

## Summary

- Launched public Turtle AI documentation with setup paths for new and existing projects, workflow guides, skill references with copyable prompts, and release history. Readers can browse with keyboard navigation or search the published pages by keyword. [Documentation website](https://turtle-ai-docs.fly.dev/) · [Approved brief](../briefs/turtle_documentation_landing_page_brief.md) · [Completed plan](../plans/turtle_documentation_landing_page_plan.md)

## Architecture Impact

- A Python build renders explicitly mapped Markdown and assets into static HTML, a search index, and public build metadata. A site checker validates links, anchors, and search coverage before the checked output is packaged in an unprivileged NGINX image. [Build](../../scripts/website/build.py) · [Content map](../../website/content_map.json) · [Site checker](../../scripts/website/check_site.py) · [Dockerfile](../../website/Dockerfile)
- Website Checks validates previews on pull requests and pushes to `main`. Publishing an eligible stable GitHub Release triggers Website Publish. It checks out the selected release commit, runs the website checks, and revalidates release eligibility before pushing the image and again before deploying the verified digest. [Website Checks](../../.github/workflows/website_checks.yml) · [Website Publish](../../.github/workflows/website_publish.yml)

## Decisions

- Generate the browser search index from rendered page text and headings. Use the public source map to control what can be published. [Search and content policy](../guides/website_maintenance.md#documentation-search)
- Serve the site over HTTPS on the default Fly.io hostname with one 256 MB shared-CPU Machine. Fly can stop the Machine when idle and start it on the next request. [Fly configuration](../../website/fly.toml)

## Test Impact

- The v2.5.1 publish job passed 115 website tests with zero skips, including Chromium navigation, search, and clipboard checks and Docker checks for the custom HTTP 404 and enforced security headers. [Publish run](https://github.com/heriberto-codes/turtle_ai/actions/runs/49168153636/job/151252485652) · [Browser tests](../../tests/website/test_browser.py) · [Container tests](../../tests/website/test_container.py)
- The rollout test gate passed 23 local release and workflow tests with zero skips. Fixtures cover older stable releases, prereleases, and a release superseded after the image push, and confirm those cases skip deployment. [Release tests](../../tests/website/test_releases.py) · [Publish workflow tests](../../tests/website/test_publish_workflow.py)

## Deployment Notes

- The maintainer published v2.5.1 from commit `9488790bdc02144304473b2b949838273a547b46`, which triggered the verified rollout. The serving Fly Machine matched the checked image digest `sha256:4601477608a24bbfe0ff4da98cc69693cc8b1a372b55a1d026cb1718597eb1d8`. Public build metadata reported the same tag and commit. [GitHub release](https://github.com/heriberto-codes/turtle_ai/releases/tag/v2.5.1) · [Publish run](https://github.com/heriberto-codes/turtle_ai/actions/runs/49168153636) · [Public build metadata](https://turtle-ai-docs.fly.dev/build_info.json)
- Live rollout checks confirmed representative guides, the search index, HTTP-to-HTTPS redirection, and the custom 404. Normal and 404 responses carried the enforced Content Security Policy. An HTTPS request to the stopped Machine woke it and returned build metadata in 1.57 seconds. [NGINX configuration](../../website/nginx.conf) · [Hardening record](turtle_website_security_hardening.md)

## Follow-ups / Accepted Risks

- The first request after an idle stop can take longer while Fly starts the Machine. [Fly configuration](../../website/fly.toml)
