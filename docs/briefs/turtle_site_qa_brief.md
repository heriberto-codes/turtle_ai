# Turtle site QA skill

status: approved
feature_slug: turtle_site_qa
requirements_owner: turtle-clarify
approved_on: 2026-12-14
approval_note: The user explicitly approved the consolidated site QA requirements, including navigation sampling, signed-in checks, local and staging limits on data changes, and opt-in Markdown reports.

## Goal and users

Give Turtle AI users a standalone skill for checking the behavior of a site they point it to in a real browser.

## Scope

- Run browser QA against a user-supplied site URL.
- Check the supplied page and sample a few pages through the site's navigation by default.
- By default, check page loads, broken navigation links, JavaScript errors, failed requests that affect the page, mobile and desktop layouts, and basic keyboard navigation.
- Cover public pages and pages available after the user signs in.
- Support checks that leave site data intact on local, staging, and production sites. Support explicitly authorized flows that change site data on local and staging sites only.
- Prefer Playwright and allow comparable browser automation when it can perform the requested checks.
- Summarize the run in chat and save a Markdown report on request.

## Exclusions

- Changes to Turtle's existing implementation gates or plan-completion rules.
- Site data changes outside the actions authorized for the run.
- QA actions that change site data on production.

## Behavior and ownership

Turtle's TEST skill validates the active implementation step. DESIGN AUDIT reviews an existing interface to inform design. The repository also runs a Playwright suite tied to its documentation site. The proposed skill gives users a separate way to check a site directly.

When the requested pages require sign-in, the user signs in through the browser. The skill then continues the requested checks with the authenticated browser session. If the signed-in pages remain inaccessible, report the access limitation and which checks were affected.

A URL-only run uses navigation and other interactions that leave site data intact. Users can direct the run to specific pages or describe a journey and the behavior they expect to verify. A user can also request a specific flow that changes site data on a local or staging site. Use the identified environment, authorized action, and any test inputs and expected outcome needed to verify the flow. An explicit request that authorizes the specific action on an eligible target is sufficient within the skill. If a consequential action or its target is unclear, ask before taking that action and continue any independent checks.

Summarize the pages checked, findings and steps to reproduce them, relevant evidence, and blocked checks in chat. End the summary by asking whether the user would like to save the results as a Markdown report. A request for the report up front or an affirmative reply to the offer authorizes saving it. If the report was already requested, include the saved file path with the summary. The report covers the same run and includes relevant evidence such as screenshots or error details when available.

## Acceptance criteria

- Given an accessible in-scope site URL and browser automation, the skill opens the site in a real browser and reports the checks it ran and what it observed.
- Given only a URL for a site with several accessible navigation destinations, the skill checks the supplied page, follows a small sample of the site's navigation, and identifies which pages it checked.
- For a default run, the skill reports results for page loads and sampled navigation links, observed JavaScript errors and page-impacting request failures, layout at mobile and desktop viewport sizes, and basic keyboard navigation. Identify any check the browser tooling or site access prevented.
- Given a requested page behind sign-in, the skill continues QA once the user has signed in through the browser and reports the results for the pages it can access.
- Given a URL-only run on a page with a form submission that would create a record, the skill leaves the record uncreated.
- Given a local or staging site and an explicitly authorized test form submission with sufficient inputs, the skill runs the requested flow and reports the observed outcome and any resulting site change it can verify.
- Given a production URL and a requested submission that would change site data, the skill reports the submission as outside the run's scope and completes any independent checks that leave site data intact.
- Given a run with no report request, the skill summarizes the results in chat and asks whether to save a Markdown report. It waits for the user to opt in before writing the report.
- Given a report request up front or acceptance of the offer after the run, the skill saves a Markdown report with pages checked, reproduction steps for findings, relevant evidence, and blocked checks, and returns its path.

## Constraints

- Preserve Turtle's existing plan-driven workflow and artifact ownership.
- Keep personal data, sign-in credentials, and session secrets out of QA reports and evidence.

## Open questions

None.

## References

- [Engineering TEST skill](../../.agents/skills/turtle-engineer-test/SKILL.md)
- [Design audit skill](../../.agents/skills/turtle-design-audit/SKILL.md)
- [Turtle documentation site browser tests](../../tests/website/test_browser.py)
- [Implementation loop](../system/workflow.md#implementation-loop)
