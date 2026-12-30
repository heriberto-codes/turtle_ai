# Improve README onboarding and add a shared first-change tutorial

Feature slug `readme_onboarding`

Backlog item `improve README onboarding and add a shared first-change tutorial`

## Architecture grounding

The repository is the source for the public Markdown documentation. The static site maps public sources to directory-index routes. It reuses the README introduction on the homepage and extracts its installation and foundation sections into both setup guides. Preserve that shared content and use the existing article renderer for the new walkthrough. [Architecture](../../architecture.md) · [Repository map](../../repo_map.md)

## Approved requirements grounding

Make the setup chooser the primary action in the README opening. Preserve the plain-language introduction, checkpoint example, and reference links. After setup, readers on either site path can follow one walkthrough from an eligible backlog item to one completed plan step. Existing links resolve and a local preview is available for review. [Approved brief](../briefs/readme_onboarding_brief.md)

## Tech stack

GitHub-rendered Markdown, JSON content mapping, and the existing Python static preview builder, templates, and site checker. The tutorial uses the existing copyable Codex prompt format.

## Files impacted

| Path | Change |
| --- | --- |
| `README.md` | Show the hosted setup chooser near the top and clarify the current installation release wording. |
| `docs/guides/first_change.md` | Add the shared walkthrough. |
| `docs/guides/getting_started_new.md` and `docs/guides/getting_started_existing.md` | Link to the walkthrough from each first-workflow section. |
| `website/content_map.json` | Publish the Markdown article at `/guides/first_change/` with the existing article layout. |

## Implementation approach

Keep the README definition paragraph beginning with `Turtle AI is a collection of Codex` because the homepage builder selects it by that prefix. Place the **Start here** link near the introduction and point it at the hosted `/getting_started/` chooser. Keep the featured release link, consumed heading IDs, and installation source, skill count, and prompts consistent. Use release wording that also reads correctly when extracted into a setup page.

Use a focused behavior such as rejecting a blank email in an existing contact form. State the example prerequisites and how a reader with a different or empty project can choose a comparable, testable change once project code is available. Show a supported path into the backlog and plan, including explicit brief approval when creating an item from CLARIFY. Then show separate Codex prompts, expected outputs, user decisions, and pause points for EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. Show an illustrative checkpoint answer grounded in the sample change, the need for a current PASS, and the difference between TEST review and a follow-up test edit when needed. End after the first step changes to checked. Use relative Markdown links from both setup guides so the builder can render them as local site routes.

## Risks and edge cases

- README heading changes or a rewritten definition prefix could break existing site extraction or bookmarks. Keep the current selectors and verify the rendered homepage and setup sections.
- A new project may have no app or test command after foundation setup. State that prerequisite explicitly and avoid implying Turtle scaffolds an app or that an unrun required check passes.
- Beginners may see design approval, a checkpoint example, or a passing test as permission to advance. Show the distinct approvals and the actual evidence required before the checkbox changes.

## Security concerns

Use ordinary Markdown and the current public source allowlist. Keep example prompts scoped to the reader's practice project and use illustrative paths and results. The change introduces one static documentation route and uses the existing templates. It requires no API, database, authentication, credentials, or deployment changes.

## Testing strategy

After the checkpoint passes for each active step, use the existing repository link and catalog checks and build and check an unverified website preview in a fresh temporary output directory. Include in-scope new Markdown in the validator's candidate inventory while it is untracked. [Repository link checks](../guides/repository_ci.md#local-links-and-fragments) · [Preview build and checks](../guides/website_maintenance.md#build-a-preview)

- README step. Confirm the first action reaches the setup chooser, the checkpoint example and reference links are present, and both generated setup pages still contain the checked installation and foundation instructions.
- Tutorial step. Follow each rendered setup link to the same article. Confirm its heading links and copyable prompts render, then walk through the example from the eligible backlog item to one checked plan step. Compare each handoff and expected result against the approved brief and [engineering loop](../guides/planning_workflow.md#build-one-plan-step-at-a-time). Share the local preview for review.

## Assumptions and unresolved questions

The branch uses the existing hosted setup chooser and documentation layout. The contact form is a tutorial example, with an equivalent small change allowed in the reader's own project. No unresolved requirements were identified.

## Step-by-step plan

- [x] Update `README.md` to make **Start here** the primary action and clarify current installation wording while preserving the shared introduction, checkpoint example, established headings, and reference links.
- [x] Add `docs/guides/first_change.md`, map it in `website/content_map.json`, and link to it from `docs/guides/getting_started_new.md` and `docs/guides/getting_started_existing.md` so readers can follow one complete first-step walkthrough in the existing article layout.
