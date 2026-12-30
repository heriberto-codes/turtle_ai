# README onboarding and shared first-change tutorial

## Summary

- **Start here** near the top of the README sends readers to the hosted setup chooser. The introduction, checkpoint example, and reference links remain available, and the install section identifies the published v2.7.1 tag. [README](../../README.md) · [Approved brief](../briefs/readme_onboarding_brief.md)
- Both setup guides lead to one tutorial. Readers practice rejecting a blank email in an existing contact form and follow separate Codex prompts from backlog selection through their first completed plan step. [Existing project setup](../guides/getting_started_existing.md) · [New repository setup](../guides/getting_started_new.md) · [First-change tutorial](../guides/first_change.md)

## Architecture Impact

- The content map renders the shared Markdown at `/guides/first_change/` with the existing article template, heading links, and clipboard script. The README sections consumed by the homepage and setup guides retain their established selectors. [Content map](../../website/content_map.json) · [Article template](../../website/templates/article.html) · [Completed plan](../plans/readme_onboarding_plan.md)

## Decisions

- Use the README to explain Turtle and direct readers to setup. Maintain one walkthrough in the documentation site for both project paths.
- Use the blank-email example to show what to review after each skill invocation. Readers use their own implementation to answer the checkpoint and advance after the required checks pass. [First-change tutorial](../guides/first_change.md)

## Test Impact

- The 36 website builder tests, repository link and catalog checks, and site validator passed. The final local preview contained 58 pages. [Build tests](../../tests/website/test_build.py) · [Site validator](../../scripts/website/check_site.py)
- Chromium confirmed both setup paths, all eight heading links, and nine visible prompt controls. The first prompt matched the clipboard exactly from either path. With JavaScript disabled, keyboard navigation and readable prompt text remained available.
- A read-through compared the sample handoffs and completion evidence with the engineering workflow. The contact form served as an illustrative walkthrough. [Engineering workflow](../guides/planning_workflow.md#build-one-plan-step-at-a-time)

## Deployment Notes

- Validation used a local preview. Production publication is pending through the existing stable-release workflow. [Website publication](../guides/website_maintenance.md#release-publication-workflow)
