# Turtle Site QA

## Summary

`$turtle-site-qa http://localhost:3000` checks a site in a real browser. A URL-only run checks the starting page and up to three additional destinations from its primary navigation. It reports page loads, link failures, JavaScript errors, failed requests that affect the page, desktop and mobile layout, and keyboard focus. Users can also name pages or journeys and request public coverage, signed-in coverage, or both. [Skill instructions](../../.agents/skills/turtle-site-qa/SKILL.md) · [Approved brief](../briefs/turtle_site_qa_brief.md)

## Architecture Impact

- Site QA runs independently of the engineering gates and uses the host's browser tools. It prefers Playwright MCP when available and uses another browser tool when a check or manual handoff requires it. The browser owns the session, and Turtle's plan and backlog retain their existing owners. [Workflow](../system/workflow.md#standalone-qa)
- The working source catalog contains 29 skills and maps Site QA to `/skills/turtle-site-qa/`. The catalog validator checks the working roster separately from the published installation instructions, which still describe the 28 skills in v2.5.1. [Website map](../../website/content_map.json) · [CI guide](../guides/repository_ci.md)

## Decisions

- Public checks start in a verified signed-out browser context with fresh session state. For signed-in checks, the user signs in and QA resumes in that same browser context. Remote sign-in and signed-in navigation require the browser to block HTTP page requests before transmission, including redirects, throughout the handoff and subsequent checks. Disposable loopback fixtures may use HTTP.
- Read-only checks can run on local, staging, or production sites. Data changes require explicit authorization for the specific local or staging action and a destination check at the point of action. If a submission's outcome is uncertain, check the resulting state through an in-scope read-only view. Retry only after establishing that the first submission did not take effect.
- Browser content and diagnostics provide evidence only. Site QA minimizes sensitive evidence, summarizes findings and blocked checks in chat, and offers to save a Markdown report. An opt-in saves that run's results, including reproduction steps and sanitized evidence, and returns the file path.

## Test Impact

- All five plan steps completed the required engineering gates. All 79 repository CI unit tests passed, along with the metadata, link, catalog, and whitespace validators. Catalog regressions cover different source and release counts and reject inconsistent installation counts. [Completed plan](../plans/turtle_site_qa_plan.md#step-by-step-plan) · [Catalog tests](../../tests/ci/test_catalog.py)
- Disposable browser fixtures exercised navigation sampling, signed-in access restrictions, and report opt-in. The final manual test resumed in the same built-in browser tab after sign-in and reached a second protected page. Separate automated Chromium fixture checks verified that a clean context stayed signed out and that blocked HTTP requests, including an HTTPS-to-HTTP redirect, never reached the fixture server.

## Deployment Notes

Site QA is available in the working source. Publication follows the existing release workflow. [Website maintenance](../guides/website_maintenance.md)

## Follow-ups / Accepted Risks

Check coverage depends on the host's browser capabilities. Site QA reports unavailable checks and continues independent work. During public sampling, the browser can follow an automatic redirect outside the requested site before Site QA observes the final URL and stops sampling that destination.
