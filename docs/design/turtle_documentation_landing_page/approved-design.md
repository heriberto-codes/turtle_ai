---
feature_slug: turtle_documentation_landing_page
status: approved
approved_on: 2026-12-05
selected_direction: Guided documentation
---

# Approved Design: Guided documentation

The user explicitly approved the complete **Guided documentation** design, including the footer changes, for `turtle-plan` on 2026-12-05. [Checkpoint evidence](checkpoint.md) records the homepage, desktop/phone, and final approval answers. Approval authorizes planning only; implementation requires a later explicit `$turtle-engineer-execute` invocation.

## Goals and structure

Build a full documentation website in this repository for newcomers to understand Turtle AI, install it, and begin a workflow, while returning readers can browse/search skill references, guides, and releases. Retain the [approved requirements brief](../../briefs/turtle_documentation_landing_page_brief.md) and its canonical feature slug.

The [assembled landing](mockups/assembled/index.html) and its connected documentation views are the approved visual reference. The [review hub](mockups/index.html) links representative screens; review controls are excluded from the product interface.

| Order | Selected section | Required design |
| --- | --- | --- |
| 1 | Navigation/search B, revised | Persistent desktop topic sidebar, enlarged wordmark without its embedded tagline, release context, mobile Menu, integrated search. |
| 2 | Introduction B — Workflow in view | Product explanation, Get started action, workflow diagram emphasizing the understanding checkpoint and required gates. |
| 3 | Getting started B — Find your path | Existing-project/new-repository choice, initially unselected; expandable guide stages preserving installation → foundation → first workflow. |
| 4 | Catalog/reference A — Browse the workflow | Seven workflow categories, grouped skill catalog, continuous reference pages with purpose, prompts, outputs, and handoff/stop conditions. |
| 5 | Guides A — Choose a guide | Design and engineering guide cards, continuous articles with inline contents, prompts, gates, recovery/resumption, and real cross-guide links. |
| 6 | Releases A — Release first | Current-release card, chronological history, on-site release articles, compatibility and upgrade guidance; one current documentation set. |
| 7 | Footer B — Resource map | Wordmark, Learn/Workflows/Project link groups, footer credit, and Back to top on landing and reading pages. |

One search pane follows the homepage introduction. Reading pages retain search after article content. Preserve real topic, result, contents, and cross-guide destinations, with descriptive native links and appropriate focus movement. Search includes initial suggestions, case-insensitive keyword matching, support for a leading `$`, clear results/no-results feedback, Clear, and Ctrl/Cmd+K focus access. It never executes Turtle commands.

The footer credit must read **© 2026 HROMAN CODES, LLC · Turtle AI**. Link the complete credit to `https://heriberto.codes` in a new tab with `target="_blank"` and `rel="noopener noreferrer"`. Retain underlining, visible keyboard focus, and at least a 44px target height. Source license notices remain unchanged.

## Required visual system and responsive behavior

- Reuse the existing Turtle logo proportions/colors and the approved larger wordmark presentation without its embedded tagline. The mockup crops the unchanged [source asset](../../../assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-512w.png); planning determines the production treatment.
- Use local system sans-serif, paper `#fcfdf9`, white surfaces, ink `#142c26`, muted `#52665f`, green `#12583e`, dark rail `#103f30`, lime `#c0ed66`, mint `#f0f5ed`, and borders `#dbe3dc`. Preserve the specification's type/spacing and 3px `#387ad6` focus treatment.
- Above 1080px, retain the 264px sidebar and bounded 900px main area, paired introduction/cards, and grouped footer. At 761–1080px, use a 230px rail and stack the appropriate content/cards. At 760px and below, use Menu navigation, 20px content gutters, stacked content/controls, reflowed release rows, and the two-column footer groups with Project spanning both columns.
- Preserve the enlarged wordmark sizes demonstrated in the specification, semantic landmarks and heading order, skip link, keyboard access, labeled controls, current-topic indication, and mobile Menu focus/Escape behavior. Anchors and Back to top focus their destinations. Code/table overflow must not widen the page.

## Accepted tradeoffs and planning questions

The user accepted the long landing page with section shortcuts, persistent desktop sidebar, phone Menu and stacked content, and inline search placement after the introduction or reading content. No design revisions remain outstanding.

Framework, source directory, production search/content generation, Fly.io app name/resource sizing, and incremental hosting cost remain approved planning/setup deferrals. Follow the brief's Fly.io/default `.fly.dev` and automatic eligible-stable-release publishing requirements. Derive public content, skill inventory, release labels, and search from the eligible released Markdown revision; the mockup's v2.3.0 and 28 skills are source examples, not a permanently fixed release/count. Historical notes do not introduce independently versioned docs. Exclude internal briefs, plans, and design tracking from publication.

The isolated mockup demonstrates design and representative reading content. Prior Chromium/layout/keyboard checks are design evidence; full content fidelity, production search generation, broader accessibility/browser coverage, and deployment still require implementation validation. Keep mockup code isolated and do not import it into the application. Repository architecture controls technical decisions; preserve unrelated CI work and Turtle workflow gates.

## Source references

- [Audit](audit.md)
- [Design specification, including assembly and footer correction](design-spec.md)
- [Approved requirements](../../briefs/turtle_documentation_landing_page_brief.md)
- [Checkpoint and approval evidence](checkpoint.md)
- [Complete assembled mockup](mockups/assembled/index.html)
- [Review hub and connected screens](mockups/index.html)
- [Current architecture](../../../architecture.md) and [repository map](../../../repo_map.md)
