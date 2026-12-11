# Turtle AI Documentation Website Design Audit

## Objective and audience

Help new users understand Turtle AI, install it in an existing project or a new repository, and begin their first workflow. Returning users must also be able to browse or search the released skill reference, workflow guides, and historical release notes within the website.

The [approved requirements brief](../../briefs/turtle_documentation_landing_page_brief.md) defines a full documentation website from launch. Its canonical identity is `turtle_documentation_landing_page`; the name does not reduce the approved scope to a landing page.

## Evidence inspected

- [README](../../../README.md): introduction, prerequisites, installation alternatives, installation checks, foundation sequence, workflow choices, categorized skill catalog, release links, and limitations.
- [Engineering Workflow guide](../../guides/planning_workflow.md): entry paths, planning, implementation gates, recovery, resumption, and finalization structure.
- [Design Workflow contract](../../system/design-workflow.md): section confirmation, explicit direction selections, assembly, checkpoint approval, and handoff boundaries.
- [Architecture](../../../architecture.md) and [repository map](../../../repo_map.md): Markdown-based product, content locations, asset inventory, and absence of an application runtime.
- [v2.3.0 release notes](../../releases/v2_3_0.md): versioned release and upgrade content structure. The README identifies this as the published source version; no remote latest-release verification was performed in this audit.
- Visually inspected the [1024-pixel logo](../../../assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png) and [overview illustration](../../../assets/turtleAI.png) as local images.
- Repository file discovery found no website HTML/CSS, package manifest, or Fly application configuration. No existing design workspace was found.

This is a source-content and brand audit for a new interface. No website screenshots, browser behavior, viewport rendering, keyboard behavior, or measured contrast were available to inspect. Visual inspection of the two brand images does not establish website usability or accessibility.

## Current design inventory

| Area | Existing evidence | Website implication |
| --- | --- | --- |
| Identity | Turtle wordmark, turtle motif, dark green and bright lime imagery; slogan “Build with AI. Keep understanding.” | Reuse recognizable branding; supporting interface colors remain proposals. |
| Entry experience | One long README with anchored sections | Content exists, but a website hierarchy and navigation have not been designed. |
| Onboarding | Installation options and foundation steps in README | Reuse instructions and expose the approved existing-project/new-repository choice clearly. |
| Skill discovery | Categorized table links conceptually to 28 named skills; detailed contracts live in `.agents/skills/` | A consistent reader-facing reference template and searchable catalog are needed. |
| Workflow explanation | Engineering guide and shared design/system Markdown | Preserve explicit sequence and stop conditions when presenting workflow summaries. |
| Release history | Markdown release and migration notes | Provide current-release context and historical notes without a version selector. |
| Components and tokens | No website components, CSS tokens, font specification, or interaction system found | No existing frontend component system can be claimed or reused. |

## Strengths to preserve

- The introduction describes Turtle as Codex skills and workflow rules, with understanding as the central benefit. Keep that distinction visible and avoid implying a hosted AI execution service.
- Installation already separates copying Turtle material from generating a project's foundation documents. Preserve that order and the warning against copying this repository's foundation files into another project.
- Skill names, workflow categories, explicit gates, and Markdown ownership provide a strong basis for consistent navigation and reference pages.
- Source branding is recognizable and available in multiple formats. Keep meaningful guidance as accessible text alongside imagery.
- Release and upgrade notes provide material for ongoing use, beyond the first installation.

## Findings ordered by impact

| Priority | Observed evidence | Likely user impact | Recommended design response |
| --- | --- | --- | --- |
| High | The README contains installation alternatives, foundation setup, discovery choices, optional ticketing, design, and engineering paths in one document. | A beginner must distinguish several decisions before knowing the first action. | Give onboarding a prominent entry point and expose the existing-project/new-repository choice before detailed instructions. Retain the common installation → foundation → first-workflow sequence. |
| High | The current skill catalog is a category/name table, while operational details live in individual skill contracts. | Readers need to inspect multiple source files to learn when to invoke a skill and what follows it. | Design a browsable catalog and a consistent on-site reference view with purpose, example chat prompt, outputs, prerequisites, and next gate or stop condition. |
| High | No website navigation or keyword-search interface exists. | The approved browse/search experience has no existing interaction pattern to preserve. | Establish global navigation and a clearly labeled search entry, result links, keyboard/focus behavior, and an explicit no-results state. |
| High | Documentation spans README, guides, system contracts, skill contracts, and release notes; internal feature artifacts share the wider `docs/` tree. | A broad file listing would mix public guidance with internal workflow tracking and could expose draft product claims. | Organize curated public topics and distinguish current documentation from release history. Internal briefs, plans, and design state are excluded from public navigation and search. Content mapping is a planning decision. |
| Medium | Installation has lengthy multiline prompts, shell examples, and ordered instructions. | Narrow screens and dense reading layouts could make instructions hard to follow or copy correctly. | Explore readable article widths, clear heading hierarchy, labeled code/prompt blocks, and deliberate overflow treatment. Label Turtle invocations as Codex chat prompts. |
| Medium | The overview image visibly says “27 skills”; README text explains that it represents the earlier catalog, while the current source introduction says 28. | Reusing the illustration as a current feature summary could contradict surrounding guidance. | Do not use the old image as current catalog evidence. Prefer accessible text for current counts; any reuse must retain its historical context. Asset revision is outside this audit. |
| Medium | The logo includes dark green lettering and a small embedded slogan; no contrast or small-size tests exist. | Small or dark-background placements may lose legibility. | Evaluate the unmodified asset against proposed surfaces at real display sizes; provide accessible naming and readable text for essential messaging. |

These are content and interaction gaps relative to approved requirements, not observed failures in a running website. Proposed layout treatments are recommendations awaiting user selection.

## Reusable elements and proposed visual direction

- Reuse the existing logo variants under `assets/Turtleai_logo/`; select an appropriate unmodified variant during mockups after checking legibility.
- Reuse the product positioning, categorized skill names, installation source, workflow sequence, and release-note structure from repository Markdown.
- Dark green and lime are observed brand cues, not validated interface tokens. Explore readable neutral surfaces, dark text, and restrained green accents as a recommendation; test proposed text/control combinations before approval.
- No typography, spacing scale, or light/dark theme contract exists. Mockups may propose them without introducing a theme-switcher requirement.
- Preserve source instructions as the content authority. Mockup copy illustrates their presentation; it must not create a competing set of workflow rules.

## Responsive and accessibility considerations

- Demonstrate desktop and narrow-screen navigation, with an accessible mobile menu and focus behavior when collapsed.
- Keep the primary onboarding action and search discoverable without requiring a large hero image.
- Make article headings and anchors usable, keep long prompts readable, and prevent code/table overflow from widening the whole page.
- Show labeled search controls, focused and selected results, no-results feedback, and return-to-reading behavior. Do not rely on a keyboard shortcut as the only way to search.
- Provide visible keyboard focus, semantic landmarks, heading order, descriptive links, and text equivalents for essential graphics. Current-page indicators must not depend on color alone.
- For docs pages, explore a clear topic navigation and local contents treatment that collapses appropriately on smaller screens. No actual responsive or assistive-technology validation has occurred yet.

## Constraints, assumptions, and missing evidence

- Full website scope includes installation, both onboarding paths, every released skill reference, workflow guides, and historical release notes. Website search and current stable-release context are required.
- One current documentation set; no version selector. Current content must follow the latest eligible stable release rather than unrelated development changes.
- Fly.io and its default `.fly.dev` hostname are approved deployment choices. Automatic eligible-release publishing and lightweight hosting constrain later planning; they need no visitor-facing deployment controls.
- Framework, source directory, search technology, app name, sizing, and cost estimate remain approved deferrals. This audit selects none of them.
- Requirements approval is recorded; section confirmation, visual selections, and complete-design approval are still outstanding.
- No existing website baseline or user-study evidence exists. Content-based findings can guide mockups now; rendered desktop/mobile previews and keyboard behavior must be inspected when mockups exist.
- Preserve unrelated CI changes. This transition owns only this audit and controller state; it does not edit public source documents or assets.

## Prioritized mockup opportunities

1. Establish a coherent site navigation/search pattern and a clear newcomer action.
2. Make the two onboarding paths easy to distinguish while preserving their shared prerequisite order.
3. Demonstrate catalog discovery and an individual skill reference, including a prompt and an explicit handoff or stop.
4. Demonstrate a workflow article with topic navigation, headings, anchors, code, and an explanation of the comprehension gate.
5. Integrate current-release context and historical release links without suggesting multiple documentation editions.

## Proposed design sections

The following order is a proposal for user confirmation. These are design units for the full site: the landing page introduces the content areas, and the catalog/reference and workflow units also demonstrate representative linked documentation views. They are not a proposal to place every full article on the landing page. Later assembly should combine the selected landing sections and retain the representative documentation views for whole-site review.

| Order | Section identity | User-facing section | Rationale and mockup coverage |
| --- | --- | --- | --- |
| 1 | `site_navigation_and_search` | Navigation and search | Establish shared branding, topic access, current-release context, mobile navigation, results, and no-results states. |
| 2 | `introduction` | What Turtle AI does | Explain the benefit and lead newcomers to getting started with a clear primary action. |
| 3 | `getting_started` | Get started: existing or new project | Present both approved entry paths and the installation/foundation/first-workflow sequence, with a representative onboarding view. |
| 4 | `skill_catalog_and_reference` | Skill catalog and skill pages | Show categorized discovery and a representative reference page with example prompt, outputs, and next gate. |
| 5 | `workflow_guides_and_reading_layout` | Workflow guides and documentation layout | Show design/engineering guide entry points and the reusable reading experience, including contents, anchors, code blocks, and workflow gates. |
| 6 | `releases_and_upgrades` | Releases and upgrades | Connect the current documentation to its stable release and expose historical notes and migration guidance. |
| 7 | `site_footer` | Footer and project links | Provide repository, license, and supporting documentation links without distracting from onboarding. |

No section is confirmed or visually selected by this audit. There are no mockups or approved design yet.
