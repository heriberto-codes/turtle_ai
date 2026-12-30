# README and first-change onboarding

status: approved
feature_slug: readme_onboarding
requirements_owner: turtle-clarify
approved_on: 2026-12-29
approval_note: The user explicitly approved the README update and the shared first-change tutorial as the scope for the branch.

## Goal and users

Help GitHub visitors understand Turtle AI and find the setup guide for their project. Give newcomers a single walkthrough from completed setup to their first completed plan step. Keep detailed references easy to find for returning users.

## Scope

- Make **Start here** the primary action near the top of the README. Link directly to the hosted setup chooser and keep the short product explanation and contact-form checkpoint example nearby.
- Keep installation instructions, workflow references, the skill catalog, and release history available in the repository. Clarify the current installation wording for the published release.
- Add one Markdown first-change guide to the existing documentation site and link to it from both setup guides. Use a small, concrete change and show the artifacts, Codex prompts, and expected results at each handoff.
- Review the updated README and a local preview of the documentation before any publication.

## Exclusions

- Site redesign, a repository-wide documentation reorganization, changes to skill behavior or workflow rules, and release publication.

## Behavior and ownership

- Readers can follow **Start here** from GitHub, choose their setup path, and continue to the same first-change guide after creating their project foundation.
- The tutorial makes its sample project prerequisites clear. It shows how to select or create a backlog item through a supported handoff, review its plan, and complete the first unchecked step through EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. It shows when the user answers or approves and what evidence permits continuation.
- Maintain the walkthrough once in the repository and render it through the existing site content map.

## Acceptance criteria

- A GitHub visitor can identify what Turtle does, why the checkpoint matters, and where to start from the README opening.
- Readers of both setup guides can reach the same tutorial. The walkthrough shows where to enter skill requests, what files to expect, what passing the checkpoint looks like, and when the active checkbox can change from `[ ]` to `[x]`.
- Existing setup, catalog, release, and workflow links resolve. The documentation preview builds with the tutorial and both setup links in place.

## Constraints

- Preserve the existing documentation layout, shared README sections consumed by the site, and established anchors. Keep the plan-driven order and comprehension gate as documented.

## Open questions

None.

## References

- [README](../../README.md)
- [New repository setup](../guides/getting_started_new.md)
- [Existing project setup](../guides/getting_started_existing.md)
- [Engineering Workflow](../guides/planning_workflow.md)
- [Website content map](../../website/content_map.json)
