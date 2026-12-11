# Turtle AI Documentation Website Design Specification

Status: revised navigation/search B, introduction B, getting-started B, skill-catalog/reference A, workflow-guide/reading-layout A, and releases/upgrades A are selected. Footer B is selected. The complete responsive design is assembled; complete-design checkpoint and approval remain pending.

Canonical feature: `turtle_documentation_landing_page`.

This specification covers all seven selected sections, their earlier alternatives, and the complete assembled direction **Guided documentation**. The [audit](audit.md), [approved requirements](../../briefs/turtle_documentation_landing_page_brief.md), and [controller state](workflow-state.md) govern scope. Full-site assembly is complete; the feature-level design checkpoint is the next transition. Onboarding, reference, and workflow guides retain their selected templates. Release articles use continuous reading with inline contents, consistent with selected guide A.

## Review entry points

- [Complete assembled direction: Guided documentation](mockups/assembled/index.html).
- [Assembly review hub](mockups/index.html), with the linked setup, catalog/reference, workflow, and release views.
- Assembly-specific [landing styles](mockups/assembled/landing.css), [shared continuity styles](mockups/assembled/assembly.css), and [navigation/search behavior](mockups/assembled/navigation.js).

- [Earlier footer comparison](mockups/site_footer/index.html).
- [Footer A: Quiet close](mockups/site_footer/direction_a.html#site_footer) and [footer B: Resource map](mockups/site_footer/direction_b.html#site_footer).
- Editable footer [styles](mockups/site_footer/footer.css) and [anchor behavior](mockups/site_footer/footer.js).
- [Earlier release comparison](mockups/releases_and_upgrades/index.html).
- [Release A: Release first](mockups/releases_and_upgrades/direction_a.html) and [release B: Upgrade first](mockups/releases_and_upgrades/direction_b.html).
- Shared [release history](mockups/releases_and_upgrades/history.html), [current notes](mockups/releases_and_upgrades/v2_3_0.html), [historical migration example](mockups/releases_and_upgrades/v2_0_0.html), and [upgrade reading route](mockups/releases_and_upgrades/upgrade.html).
- Editable release [styles](mockups/releases_and_upgrades/releases.css) and [interactions](mockups/releases_and_upgrades/releases.js).
- [Earlier workflow-guide/reading-layout comparison](mockups/workflow_guides_and_reading_layout/index.html).
- [Guide entry A: Choose a guide](mockups/workflow_guides_and_reading_layout/direction_a.html), [engineering A](mockups/workflow_guides_and_reading_layout/engineering_a.html), and [design A](mockups/workflow_guides_and_reading_layout/design_a.html).
- [Guide entry B: Follow the handoffs](mockups/workflow_guides_and_reading_layout/direction_b.html), [engineering B](mockups/workflow_guides_and_reading_layout/engineering_b.html), and [design B](mockups/workflow_guides_and_reading_layout/design_b.html).
- Editable guide [styles](mockups/workflow_guides_and_reading_layout/reading.css) and [interactions](mockups/workflow_guides_and_reading_layout/reading.js).
- [Earlier skill-catalog/reference comparison](mockups/skill_catalog_and_reference/index.html).
- [Skill entry A: Browse the workflow](mockups/skill_catalog_and_reference/direction_a.html), [grouped catalog](mockups/skill_catalog_and_reference/catalog_a.html), and [continuous reference](mockups/skill_catalog_and_reference/reference_a.html?skill=turtle-clarify).
- [Skill entry B: Start with your goal](mockups/skill_catalog_and_reference/direction_b.html), [filtered catalog](mockups/skill_catalog_and_reference/catalog_b.html), and [reference with quick facts](mockups/skill_catalog_and_reference/reference_b.html?skill=turtle-clarify).
- Skill-specific editable [styles](mockups/skill_catalog_and_reference/catalog.css), [interactions](mockups/skill_catalog_and_reference/catalog.js), and [review summaries](mockups/skill_catalog_and_reference/skill_data.js).
- [Earlier getting-started comparison](mockups/getting_started/index.html).
- [Getting-started A: Choose a guide](mockups/getting_started/direction_a.html).
- [Getting-started B: Find your path](mockups/getting_started/direction_b.html).
- [A continuous onboarding guide](mockups/getting_started/guide_a.html?path=existing).
- [B staged onboarding guide](mockups/getting_started/guide_b.html?path=new).
- Getting-started editable [styles](mockups/getting_started/getting_started.css) and [interactions](mockups/getting_started/getting_started.js).
- [Earlier introduction comparison](mockups/introduction/index.html).
- [Introduction A: Clear welcome](mockups/introduction/direction_a.html).
- [Introduction B: Workflow in view](mockups/introduction/direction_b.html).
- Introduction-only [editable CSS](mockups/introduction/introduction.css).
- [Earlier navigation comparison](mockups/site_navigation_and_search/index.html).
- [Direction A: Top navigation](mockups/site_navigation_and_search/direction_a.html).
- [Direction B: Persistent topic sidebar](mockups/site_navigation_and_search/direction_b.html).
- Shared editable [styles](mockups/styles.css) and [sample interactions](mockups/navigation.js).

The mockups can be opened directly in a browser; all fonts, styles, scripts, and assets are local. A local preview server was also used for verification. JavaScript enables menu/search demonstrations. These are isolated design artifacts, not a website implementation or production search index.

## Shared content and identity

Retain the original colors and proportions of the [existing Turtle AI logo](../../../assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-512w.png) on a pale or white surface. In revised B, a CSS viewport displays only the wordmark, omitting the embedded tagline as requested. The source image itself is unchanged. A retains the initial full-logo treatment. The accessible home-link name is “Turtle AI documentation home.” B's separate readable positioning text in the sidebar remains. Do not repurpose the historical 27-skill infographic as current content.

Topics are Overview, Get started, Skill catalog, Workflow guides, and Releases. The current documentation label is informational, not a version selector. `v2.3.0` illustrates the release identified by repository documentation, without claiming a fresh remote latest-release check. Production must derive the label and published search corpus from the latest eligible stable release under the approved requirements. Releases includes historical notes without introducing separate documentation editions.

GitHub is an intentional external project link. Other topic/result links represent on-site destinations, using local hashes and explicit preview feedback until their full pages are designed. No Turtle command is executed by these interactions. Search excludes internal briefs, plans, design records, and workflow tracking; sample copy is illustrative and does not become a second authoritative documentation set.

## Direction A: Top navigation

Conservative option: carry familiar README topic categories into a two-row website header. The upper row gives the logo, documentation/release context, a visible search button, and repository access. The lower row exposes every public topic and a distinct Start here action. The current topic uses both weight and an underline.

Search opens a centered, native modal dialog. This reserves the reading area for the page and makes search a focused task. Opening moves focus into a labeled input; native modal behavior keeps keyboard focus within the dialog. Close, Escape, or clicking outside the dialog returns to the page. Escape explicitly closes even when a search query is present. Opening through the button returns focus to that button on dismissal; opening through a shortcut returns to the invoking control through native dialog behavior. Selecting a result closes search and moves focus to destination feedback.

Below 761px, topic links collapse into a Menu disclosure, search remains visible, and release context becomes a separate slim line. Menu expands below the header in normal flow, with `aria-expanded` and `aria-controls`; Escape collapses it and restores menu-button focus. No hover-only navigation is required. At very narrow widths header controls wrap rather than widening the page.

Tradeoff: two desktop navigation rows use vertical space; search requires opening the dialog. The pattern leaves room for the later landing-page introduction and future article layout. Start here repeats the Get started destination intentionally for beginners.

Previews: [desktop](mockups/previews/navigation_a_desktop.png), [phone](mockups/previews/navigation_a_mobile.png), [phone menu](mockups/previews/navigation_a_mobile_menu.png), [matching search](mockups/previews/navigation_a_search.png), [no matches](mockups/previews/navigation_a_empty.png), [phone search](mockups/previews/navigation_a_mobile_search.png).

## Direction B: Persistent topic sidebar

More ambitious option: establish a documentation workspace with a dark green, desktop topic sidebar and a pale reading/search area. The logo sits on a light backing to preserve its original colors. A lime current-topic treatment adds weight and `aria-current` rather than relying solely on hue. A compact top strip carries stable-release context and the repository link.

Requested revision: remove the tagline inside the logo and make the Turtle AI wordmark a bit larger. The revised wordmark image width is 200px on a wide desktop, 178px at intermediate sidebar widths, and 176px on mobile, compared with the original 165px desktop and 140px mobile presentation. A 512:104 CSS viewport exposes source rows 54–158; the full wordmark occupies rows 59–148 and the tagline begins at row 163. This removes the tagline from both B placements without redrawing or stretching the identity. The light desktop backing expands to the available rail width. [Desktop logo detail](mockups/previews/navigation_b_logo_desktop.png) and [mobile logo detail](mockups/previews/navigation_b_logo_mobile.png) show the revised treatment. A, topic navigation, search, and other sections retain their prior designs. A production asset/treatment decision remains for planning after design approval.

The desktop rail is 264px wide, reducing to 230px at intermediate widths, and stays visible while the content scrolls. Search is an integrated pane with its label and results in the main area. It is immediately usable without a dialog and displays suggested pages before typing. Results remain in ordinary document/tab order. The main area is bounded to 900px, including horizontal padding.

Below 761px, the sidebar becomes a Menu disclosure beneath the compact brand/release header. Its DOM placement moves with the breakpoint so keyboard users encounter the opened links after the button. Search stays directly in the main flow. Escape closes the menu, or clears an active inline search when the menu is closed. The large search pane uses more vertical room than A, particularly with initial suggestions on a phone.

Tradeoff: the rail consumes horizontal reading space, and the visible result pane competes with page content. Later introduction and article mockups must explicitly resolve how their content shares space with this chosen search treatment; this section does not silently determine or approve those layouts. No additional navigation categories, filters, accounts, or theme switcher are proposed.

Previews: [desktop](mockups/previews/navigation_b_desktop.png), [phone](mockups/previews/navigation_b_mobile.png), [phone menu](mockups/previews/navigation_b_mobile_menu.png), [matching search](mockups/previews/navigation_b_search.png), [no matches](mockups/previews/navigation_b_empty.png), [phone search](mockups/previews/navigation_b_mobile_search.png).

## Proposed tokens and components

The logo and green/lime identity cues exist already. All interface tokens and components below are proposals; no existing frontend component library or typography system was found.

| Token/component | Proposal |
| --- | --- |
| Typeface | Local system sans-serif; no web-font dependency. |
| Body / supporting text | 16px body; 13–14px secondary text; 11–12px category/context labels; line-height 1.55. |
| Context heading | 28–36px, medium/bold, slightly tight tracking; only a navigation specimen heading. |
| Ink / muted | `#142c26` / `#52665f`. |
| Main surface / raised surface | `#fcfdf9` / white. |
| Green / sidebar | `#12583e` / `#103f30`. |
| Selected lime / selected ink | `#c0ed66` / `#19351e`; lime is a highlight, not small text on white. |
| Subtle surface / borders | `#f0f5ed` / `#dbe3dc`. |
| Focus ring | 3px `#387ad6`, with offset; input group receives a visible focus-within ring. |
| Spacing | Predominantly 8, 12, 16, 24, 32, 44px; desktop layout breathes, phone gutters 18–22px. |
| Corners | 7–9px controls, 14–16px search panels/dialog. |
| Proposed components | Topic navigation, release label, menu disclosure, search trigger/dialog (A), search pane (B), labeled input, clear action, categorized result link, result-count status, no-results message. |

The comparison page and review strip are design-review controls and are excluded from the eventual product interface. Destination feedback is likewise a mockup aid.

## Search states and behavior

Both options demonstrate six sample public pages across onboarding, skill reference, workflow guidance, and release notes. This is a deliberately small illustrative corpus, not coverage of all released skills.

- Empty query: suggested page links.
- Typing: case-insensitive keyword matching across title, category, description, and sample keywords. Multiple words must all match; a leading `$` is accepted for skill prompts.
- Matches: category, descriptive page title, short excerpt, visible focus/hover treatment, and a linked destination.
- No matches: explicit “No matching pages” message, count status, and advice to try a broader topic or browse topics.
- Clear: resets suggestions and retains input focus.
- Result activation: Enter or pointer opens local destination feedback, updates topic context, closes any modal/menu, and moves focus to the feedback.
- Keyboard: Tab/Shift+Tab visit real links/buttons; Enter activates them; Ctrl/Cmd+K focuses search; Escape follows the direction-specific dismissal behavior above. No unsupported arrow-key selection is advertised.

Search is synchronous and local in these mockups, so no loading/network-error state is needed. Production search technology, indexing, query ranking, and index-load failure handling remain planning decisions. Any technology requiring an asynchronous index must provide honest loading/failure feedback. Publication must generate the real corpus from curated released Markdown and route links to actual website pages/anchors.

## Accessibility and verification

Semantic navigation/main/search landmarks, a skip link, labeled search controls, descriptive link text, a polite result-count announcement, visible focus, native buttons, `aria-current`, and disclosure state are included. No results appear merely on hover. The asset has accessible naming; essential workflow guidance does not depend on the logo's embedded lettering. Search result titles remain text, not images.

Rendered and visually inspected desktop (1440px) and phone (390px) default, search, empty, and menu views, including the comparison page. Programmatic viewport checks at 320, 390, 768, and 1024px found no page-wide horizontal overflow for either direction. Initial desktop/phone renders exposed a mobile sidebar ordering issue; the final mockup places the expanded menu below its header and follows the button in tab order.

Executed interaction checks verified matching and unmatched queries, result destination feedback for both options, keyboard result activation for A, Ctrl+K input focus for A, Escape dismissal/focus return for A, and mobile menu Tab/Escape behavior for both options. Escape initially collided with the browser's search-field clearing behavior; an explicit dialog dismissal handler corrected it and the final checks passed. The screenshots are final renders after those adjustments.

Calculated representative text contrast ratios: body/paper 14.50:1, muted/white 6.13:1, green/white 8.43:1, sidebar text/green 11.13:1, selected ink/lime 9.91:1. Focus blue/white is 4.27:1. These checks cover key proposed combinations, not every pixel, state, asset detail, or a full accessibility audit. Screen readers, browser/device diversity, real mobile keyboards, full-corpus search, and final article/page layouts still require later validation. No production build, deployment, or release checks were performed.

Revision verification: visually inspected the enlarged desktop and phone wordmarks, confirming the full Turtle AI lettering and turtle motif remain visible without the embedded tagline. Refreshed all B previews. Width checks at 320, 390, 768, 1024, and 1440px found no horizontal overflow; matching/no-results search and the mobile menu tab order still worked. Source-image pixel rows were inspected read-only to determine the CSS viewport. No raster image was edited and no production brand asset was changed.

## Selection and implementation implications

The user explicitly accepted revised navigation/search B with “Accept revised B,” introduction B with “I am going with introduction b,” getting-started B with “Go with option b,” catalog/reference A with “I want to go with A,” and workflow guides A with “I choose A,” as recorded in controller state. Releases/upgrades A and B await an explicit choice, combination, or revision request. Footer remains pending. Full-page assembly and feature checkpoint are not ready.

The design does not select a framework, content directory, search package, Fly app configuration, or hosting cost. It preserves the approved current-stable documentation model and Markdown content authority. The Fly release-publishing requirement belongs to later planning/implementation; no visitor-facing deployment controls are introduced here. All mockup code stays isolated and must not be imported into production.


## Introduction: shared scope and continuity

The two alternatives change only the introduction and reuse the selected B shell: persistent green topic rail, enlarged wordmark without its embedded tagline, stable-release strip, mobile Menu disclosure, and the full inline search pane. Original selected navigation HTML, shared CSS, sample interaction script, and production logo remain unchanged. The separate readable sidebar positioning line remains, consistent with the accepted revision.

Both introduce Turtle as Codex skills and Markdown workflow rules used within a project. The primary Get started link represents installation guidance, followed later by foundation setup and a first workflow. Neither option runs commands, adds an installer, claims automatic execution, or replaces the engineering gates. No unverified skill count or new release claim is introduced. Introductory copy adapts the README’s positioning for visual review; production must publish from curated released Markdown rather than maintain these mockup copies as another source.

**Relationship to search:** in both options the introduction leads the main reading area, followed by “Looking for a specific page?” and the complete selected search pane, including its six initial suggestions. The pane remains in normal flow with the same controls, results, and behavior; it is not converted into a modal or hidden behind a new action. This explicitly resolves the prior navigation-stage layout question without redesigning the selected search treatment. The tradeoff is a longer landing page and search below the first phone viewport. Ctrl/Cmd+K still focuses and scrolls to the input. Later assembly must preserve this choice if the user selects either introduction, or surface any material conflict for review.

The confirmed later sections are not designed or assembled here. CTA and search links still show destination feedback, rather than pretending that complete articles or onboarding views exist.

## Introduction A: Clear welcome

Conservative direction emphasizing a quiet explanation and a prominent first action.

- **Hierarchy:** context breadcrumb; small Codex positioning label; large “Build with AI. Keep understanding.” headline; benefit statement; plain-language product definition; Get started action and secondary Explore the skills link; three short principles. The search pane follows the complete introduction.
- **Components:** proposed text-led hero, paired action links, and a three-column principle strip. Existing logo, selected B shell, local system type, and shared search are reused. The headline is accessible page text, separate from the removed embedded logo tagline.
- **Tokens:** existing paper/green/ink/muted/border palette. Headline 38–58px on larger layouts and 34–46px on phones; lead 21px desktop/19px phone, explanation 15px, principle text 13px with 14px labels. Hero margin 54px desktop/40px phone; action gap 20px; principle gap 20px and 24px top padding. Primary control uses existing green/white, 8px radius, minimum 48px height.
- **Responsive behavior:** a single text column with readable 590px copy width within the selected 900px content boundary. Principles use three columns above 760px and a vertical list on phones. Actions wrap naturally; heading scales without page-wide overflow.
- **Interactions and states:** primary links to installation; secondary links to skill discovery. Both demonstrate destination feedback, with focus moved to that feedback. Hover and keyboard focus use the shared patterns. There is no new loading, error, or expanded hero state because the hero is static content.
- **Accessibility:** one semantic page h1, descriptive links, visible focus, plain-language text. Principles are readable text rather than icon-only claims. Search follows a level-two heading; its no-results heading remains level three.
- **Tradeoff:** less immediate explanation of the comprehension gate than B; the principles summarize rather than teach the loop. This is the shorter phone introduction and leaves detailed workflow explanation to the guide section.

Editable [A mockup](mockups/introduction/direction_a.html). Previews: [desktop](mockups/previews/introduction_a_desktop.png), [phone](mockups/previews/introduction_a_mobile.png), [phone no-results state](mockups/previews/introduction_a_empty_mobile.png).

## Introduction B: Workflow in view

More explanatory direction pairing the welcome with a static illustration of one engineering step.

- **Hierarchy:** context breadcrumb; “Small steps. Clear understanding.” headline, benefit and definition, Get started and How the workflow works links; adjacent “Inside one plan step” panel. The panel lists Execute, Verify, Engineer checkpoint, and Test, with readable Debug-if-needed and completion conditions below. The search pane follows the introduction.
- **Components:** proposed two-column hero and ordered workflow panel. These are explanatory documentation components, not interactive progress controls or a new state system. The panel highlights understanding using lime plus an explicit “Engineer checkpoint” label and explanatory text. It represents only the implementation loop after planning; it does not replace discovery, optional design, or planning with Execute as the first installation command.
- **Tokens:** same brand asset and shared tokens as A. Desktop h1 36–44px, lead 18px, explanation 14px. Two equal hero columns with a 32px gap. Panel uses mint, a 1px border, 16px radius, and 24–26px padding; heading 21px, gate labels 13px, explanatory text 12px. The lime checkpoint uses dark selected ink and keeps its label visible.
- **Responsive behavior:** side by side above 1080px. From 761–1080px, welcome and panel stack, with the ordered stages in a two-column grid following normal row order. At 760px and below, both stack and the stages return to a single column; heading uses the same 34–46px phone scale as A. Actions wrap without truncation. Desktop actions stack to preserve room beside the illustration.
- **Interactions and states:** primary installation and secondary workflow-guide destinations show local feedback and focus transfer. The workflow illustration itself has no fake play button or clickable gate. Existing search and menu states remain available below/around it. No loading state is required for static local content.
- **Accessibility:** real text, an ordered list, labeled explanatory aside, correctly ordered headings, and checkpoint emphasis conveyed by words as well as color. The full loop remains described: conditional debugging precedes the separately gated plan-step completion. The paragraph does not suggest that the user manually checks a box before the required gates pass.
- **Tradeoff:** makes Turtle’s understanding gate visible sooner, at the cost of more content and a substantially longer phone introduction. The detailed workflow section must teach the full sequence without treating this summary as a substitute for the skill contracts.

Editable [B mockup](mockups/introduction/direction_b.html). Previews: [desktop](mockups/previews/introduction_b_desktop.png), [phone](mockups/previews/introduction_b_mobile.png), [phone no-results state](mockups/previews/introduction_b_empty_mobile.png). [Comparison preview](mockups/previews/introduction_comparison_desktop.png).

## Introduction verification and implementation limits

Rendered and visually inspected both introductions at 1440px and 390px, plus the desktop comparison. Width checks at 320, 390, 768, 1024, and 1440px found no page-wide horizontal overflow; both logo instances loaded and all six initial suggestions remained available. All selected navigation CSS/JS and original B HTML were preserved. Neither alternative introduces animation, external fonts, dependencies, a framework, or a hosting decision.

Browser interaction checks exercised both Get started links, both secondary destinations, mobile Menu Tab/Escape behavior, Ctrl+K search focus, a matching `$turtle-clarify` query, Enter activation and destination focus, no-results feedback, and Clear resetting six suggestions. No page-script errors were observed. The new primary-action hover uses a darker green with white text; other major colors reuse the previously checked text combinations. These are mockup checks, not a full accessibility audit, screen-reader validation, production link/index checks, or deployment evidence.

The introductory wording and workflow summary must come from the same eligible released content as the rest of the eventual site. Reference documents remain authoritative for exact skill invocations, failure recovery, and state updates. No production files, plans, or backlog completion were changed.


## Getting started: shared scope and preserved decisions

This transition creates only the third confirmed section and representative onboarding guides. Navigation/search B and introduction B remain selected and their source files are unchanged. The new screens use the same rail, enlarged tagline-free wordmark, stable-release context, mobile menu, neutral surfaces, focus ring, and inline search. The active topic changes to Get started, a normal page state rather than a navigation redesign. Overview/home links return to the selected introduction specimen. No complete landing assembly or later-section design is implied.

Both alternatives support an existing project and a new repository. Each follows preparation → installation → installation check → project foundation → first workflow. The content adapts the README; the complete Codex-assisted installation prompt and read-only installation-check prompt are copied exactly from its code blocks. Both keep the manual-copy alternative in a disclosure, preserve local files/customizations, and distinguish installed skills/system/license material from project-specific foundation documents.

Both guides show the foundation requests individually, in order: `$turtle-agents`, a fresh chat after creating or changing `AGENTS.md`, `$turtle-architecture`, then `$turtle-repo-map`. The guide asks AGENTS to preserve the shared plan-step, comprehension, and state ownership rules. New repositories include a clearly labeled terminal example for creating an empty Git folder, with `my_project` explicitly identified as a replacement name. Existing-project guidance omits those commands and preserves existing code and tools. Neither path scaffolds an app or chooses a stack.

The first-workflow section explains clarification and explicit brief approval when requirements are unclear, a separate BACKLOG invocation, design exploration for meaningful interface decisions, and planning once the required design approval exists. It preserves explicit later EXECUTE authorization. These guide summaries do not create new routing rules or replace released skill contracts.

The entry specimens use an h1 for isolated review. During full landing assembly, getting started must become an h2 beneath the selected introduction h1, with child headings adjusted consistently. Representative onboarding pages retain their own h1. The selected inline search pane appears after the current section/article; full landing assembly must include only one shared pane in the previously selected introduction/search position, not duplicate one per section. This is a composition instruction, not authorization to redesign search.

## Getting-started A: Choose a guide

Conservative option: two visible path cards lead directly to a continuous article.

- **Intent and hierarchy:** headline and plain-language lead; equally weighted existing-project and new-repository cards; a three-stage shared route; prerequisites; unchanged inline search. Both paths are visible without interacting with a selector.
- **Components and assets:** proposed path cards, ordered route summary, and prerequisite callout reuse the selected shell and existing logo. The linked [continuous guide](mockups/getting_started/guide_a.html?path=existing) has path-switch links, local contents anchors, five ordered sections, labeled prompt/code blocks, and a manual-copy disclosure.
- **Typography and tokens:** system sans, shared ink/muted/green/mint/border values; section heading 32–46px desktop and 34px phone, lead 18px/16px, card title 23px/22px, descriptions 14px. Card radius 14px, gap 20px, padding 28px wide/22px narrow. Primary links are green/white, 8px radius, minimum 48px tall. Route headings 13px and secondary text 12px keep the summary compact.
- **Responsive behavior:** two card columns above 1080px, one below; the route also becomes vertical below that breakpoint. Guide copy stays inside the selected 900px content boundary. Local contents links wrap on desktop and form a vertical list on phones. Prompt text wraps within its block without changing copied newlines.
- **Interaction/content states:** card links open `guide_a.html?path=existing` or `?path=new`; path links switch between them. Contents anchors scroll to and focus real sections instead of opening sample destination feedback. The article remains readable as a continuous sequence; manual-copy instructions expand independently. No installation/completion state is stored.
- **Accessibility:** descriptive link names, a labeled local navigation, ordered steps, visible focus, and code regions that can receive keyboard focus. The card text explains the distinction without relying on a graphic. Copy status is announced in its associated block.
- **Tradeoff:** fastest direct access and easy side-by-side comparison; the phone entry is longer because both cards and the shared route remain visible. The full article is long, so the contents links matter. This onboarding-specific layout does not preselect the general reading-layout section.

Editable [entry A](mockups/getting_started/direction_a.html) and [guide A](mockups/getting_started/guide_a.html?path=existing). Entry previews: [desktop](mockups/previews/getting_started_a_desktop.png), [phone](mockups/previews/getting_started_a_mobile.png). Guide previews: [existing desktop](mockups/previews/setup_guide_a_existing_desktop.png), [existing phone](mockups/previews/setup_guide_a_existing_mobile.png), [new desktop](mockups/previews/setup_guide_a_new_desktop.png), [new phone](mockups/previews/setup_guide_a_new_mobile.png), [installation prompt on phone](mockups/previews/setup_guide_a_install_mobile.png), [foundation on phone](mockups/previews/setup_guide_a_foundation_mobile.png).

## Getting-started B: Find your path

More guided option: a single starting-point question reveals the corresponding route, followed by a guide organized into expandable stages.

- **Intent and hierarchy:** concise welcome; question in a bordered panel; existing/new native radio choices; revealed route summary after a selection; explicit Open my setup guide action; prerequisites; shared inline search. No choice is preselected.
- **Components and assets:** proposed native fieldset/radio group, route preview, and standard GET navigation. The linked [staged guide](mockups/getting_started/guide_b.html?path=new) reuses the path switch, text, prompt blocks, and callouts from A but uses five independent native details/summary panels. Preparation is initially expanded; any number of stages can remain open.
- **Typography and tokens:** same assets and palette as A. Chooser radius 16px, padding 28px desktop/20px phone; question 18px, choice labels 14px, explanatory text 12px. Selected choice uses both a checked radio and a 2px green border on mint. Revealed route uses a 20px heading and 14px ordered list. Guide summary titles are 17px desktop/16px phone with 20px/16–18px summary padding. Shared prompt blocks use 13px monospace desktop/12px phone and a labeled light header.
- **Responsive behavior:** choices sit side by side above 1080px and stack below. The preview stays in document flow and expands page height when shown. Guide stages always form one vertical sequence, preventing clipped multi-column instructions on phones. Long prompts wrap at narrow widths while preserving the clipboard payload.
- **Interaction/content states:** initial no-choice state; existing-project route; new-repository route; native required-field feedback if submitted without a selection; correct query-string destination; open/closed stage panels; manual-copy disclosure; copied/unavailable feedback. Native radio arrow-key behavior and keyboard-operable summaries are retained. This is a reading aid, not an onboarding completion tracker, command runner, or automatic workflow controller.
- **Accessibility:** fieldset/legend and full clickable labels, a real checked input, selection text in a polite status, native form validation, descriptive submit action, and native summary expand/collapse semantics. Stage order and headings remain in the document. The current path is marked with `aria-current` in its switch navigation.
- **Tradeoff:** shows the relevant route after one question and lets readers open instructions in smaller chunks. It adds a selection/submit interaction compared with A, and collapsed content requires opening each stage. The reveal makes the phone page longer after selection. Query-specific guide wording and route preview use local JavaScript; production routing must deliver the correct path without depending on these illustrative DOM replacements.

Editable [entry B](mockups/getting_started/direction_b.html) and [guide B](mockups/getting_started/guide_b.html?path=new). Entry previews: [desktop](mockups/previews/getting_started_b_desktop.png), [phone](mockups/previews/getting_started_b_mobile.png), [new path selected on phone](mockups/previews/getting_started_b_selected_mobile.png). Guide previews: [existing desktop](mockups/previews/setup_guide_b_existing_desktop.png), [existing phone](mockups/previews/setup_guide_b_existing_mobile.png), [new desktop](mockups/previews/setup_guide_b_new_desktop.png), [new phone](mockups/previews/setup_guide_b_new_mobile.png), [installation prompt on phone](mockups/previews/setup_guide_b_install_mobile.png), [foundation on phone](mockups/previews/setup_guide_b_foundation_mobile.png). [Comparison preview](mockups/previews/getting_started_comparison_desktop.png).

## Getting-started verification and implementation limits

Rendered both entry sections and both path variants of each onboarding guide at desktop and phone sizes. Visually inspected entry screens, the selected B route, guide opening views, wrapped installation prompts, and the comparison; foundation previews were also saved. Entry width checks covered 320, 390, 768, 1024, and 1440px; guide checks covered 320, 390, 768, and 1440px. Opening all guide disclosures at 320, 768, and 1440px produced no page-wide overflow. New/existing guides show or omit new-repository commands correctly. No page-script errors were observed during the initial viewport run.

Interaction checks verified both A cards and both B form destinations, required-choice validation, an A local anchor and focus transfer, B summary activation using Enter, mobile Menu tab order, Ctrl+K search focus, matching and no-results search. Clipboard success and failure were exercised using a browser-local stub: the captured payload matched the displayed installation code exactly, and both truthful status messages appeared. No actual user clipboard, command execution, installation, or filesystem mutation through the website was involved. Real clipboard permissions and browser/device diversity remain later validation concerns.

Static checks verified unique HTML IDs, local file targets including form actions, clean new-file whitespace, unchanged hashes for all selected navigation/introduction artifacts, and exact installation/check-prompt equality with README. The new controls use previously checked green/white, ink/mint, and muted/white combinations; full accessibility and screen-reader validation remain outstanding.

All guide copy is an isolated presentation specimen. Production must publish the curated released Markdown, derive release labels/counts/prompts from the same eligible stable revision, generate real on-site routes/search links, and avoid manually synchronizing these HTML copies. v2.3.0 is the repository-grounded example, not a fresh remote release assertion. Framework, search implementation, Fly configuration, and costs remain deferred. No production assets/code, backlog state, plan, checkpoint, or approval artifact was changed. The user subsequently selected getting-started B; its source artifacts remain unchanged during the skill-catalog transition.

## Skill catalog and reference: shared scope

The fourth confirmed design unit includes a landing section, a complete 28-name catalog, and linked reference templates. Both directions retain the selected B shell, enlarged wordmark, mobile navigation, release context, and inline global search. Home/Overview and Get started link to the existing selected specimens. Skill catalog is the current topic. None of the selected source HTML, CSS, or JavaScript was changed.

Both catalogs cover the 28 names found in the README/skill inventory. Seven browsing groups separate Foundation (3), Discovery (6), Design (4), Planning (1), Engineering (6), Hardening (2), and Finalization (6). These groups help discovery; they do not prescribe that every skill is mandatory or must run in list order. Ticketing is optional; design applies when meaningful interface decisions need review. The active plan step remains unchecked until the complete engineering loop passes.

All 28 catalog links open on-site reference examples using `reference_a.html?skill=<name>` or the B equivalent. Each displays purpose, when to use it, a Codex chat prompt, outputs, handoff/stop conditions, and scope/source. The default example is CLARIFY; EXECUTE, TEST, and the long PLAN STEP UPDATE name also demonstrate engineering content. Prompts are text to copy, never execution controls. A next-skill link is guidance conditional on its adjacent gate, not automatic invocation. CLARIFY includes consolidated requirements approval; EXECUTE leads to VERIFY; TEST distinguishes coverage review, test implementation, and passing validation; PLAN STEP UPDATE requires every gate. Design approval remains separate from implementation authorization.

The review data is local, source-informed presentation copy; `description` fields are read from the inspected skill files. It is not a production content source or proof that the working tree matches a remote release. Production must publish curated Markdown from the same eligible stable revision, validate all released skill pages/links/prompts, and avoid maintaining a duplicate JavaScript catalog by hand. The v2.3.0 source links are intentional external provenance links. Visitors can read the reference guidance without following them.

Shared global search still has six illustrative pages and destination feedback. The new B catalog filter searches all 28 local skill summaries, independently of that pane. It does not expand or replace the selected global-search design. Workflow guides/releases still use sample destinations. The landing section uses h1 for isolated review; assembly must make it h2 beneath the selected introduction and adjust child headings. Retain one global search pane at the previously selected position, rather than repeating the pane from every isolated section.

## Skill direction A: Browse the workflow

Conservative direction: expose the full workflow structure and use ordinary links to move into reference content.

- **Hierarchy:** “Every step has a skill” introduction, seven category cards with counts and descriptions, Browse all 28 skills action, beginner setup link, and existing global search. Category cards open their category anchor in the catalog.
- **Catalog:** seven wrapping category jump links, then visible named groups. Every skill is a full-row link with its exact name, a short purpose, and a trailing arrow. No content is hidden by a default filter.
- **Reference:** breadcrumb back to catalog, skill name and purpose, an expandable contents list, then a continuous article: When to use it → Example prompt → What you get → What happens next → Scope and source. A mint gate panel emphasizes prerequisites and handoff. Related-reference links and global search follow.
- **Tokens/components:** reuse existing system sans, ink/muted/green/mint/white surfaces and focus blue. Landing cards have a 1px border, 14px radius, 24px padding, 14px gap; heading 44px desktop, 38px intermediate, 34px phone, lead 18px/16px. Category titles 19px; catalog group titles 24px; names 15px. Reference title 36px desktop/30px phone, body 15px/14px, section headings 23px/22px. Wrapped prompt monospace 13px/12px, 1.8 line-height. Primary action minimum 48px, category controls 44px.
- **Responsive behavior:** category grid has two columns above 1080px, one at or below. Catalog rows stay single-column. Contents remains above the article at every width. Long names, source paths, and prompts wrap without changing the copied payload; the selected shell retains its 760px menu breakpoint.
- **Interactions/accessibility:** real category and article anchors move keyboard focus to their sections and close the mobile menu. Native contents summary supports Enter/Space. Links and copy controls retain visible focus; copy feedback uses an associated polite status. All categories and article sections remain in document order.
- **Tradeoff:** easy scanning and a clear overview, with fewer controls to learn. Seven landing cards and all 28 catalog rows produce longer pages, especially on phones; returning users have global search and category jumps rather than a local catalog filter.

Previews: landing [desktop](mockups/previews/skill_entry_a_desktop.png) / [phone](mockups/previews/skill_entry_a_mobile.png); catalog [desktop](mockups/previews/skill_catalog_a_desktop.png) / [phone](mockups/previews/skill_catalog_a_mobile.png); reference [desktop](mockups/previews/skill_reference_a_desktop.png) / [phone](mockups/previews/skill_reference_a_mobile.png); [long prompt](mockups/previews/skill_reference_a_long_prompt_mobile.png) / [next gate](mockups/previews/skill_reference_a_gate_mobile.png).

## Skill direction B: Start with your goal

More interactive direction: start with a task, narrow the catalog, and expose quick reference facts.

- **Hierarchy:** “Find your next step” introduction; seven goal buttons in one labeled group; a preview of up to three skills in the chosen stage; a link to that filtered catalog; Browse all 28 skills; setup guidance and shared global search. Discovery is the initial browsing example, not a suggested authorization to begin work. The count makes clear when more skills exist in that group.
- **Catalog:** labeled Find a skill input and native Workflow stage select, Reset filters, an announced result count, and linked skill cards. Default is all 28. A goal link supplies an initial phase query; direct catalog access starts at All stages. Matching is case-insensitive, all query words must match, and a leading `$` is accepted. Names, purpose/use/output summaries, and stage labels are searched. Zero matches shows explicit advice; reset clears both controls and focuses the local input. This filter is separate from the labeled documentation-wide search below it.
- **Reference:** the same complete guidance as A, with a quick-facts strip for stage, prompt location, and deliberate user invocation. Above 1080px, local contents occupies a 156px right column with a 32px gap, sticky 24px from the viewport top. Article comes first visually, while the small contents navigation precedes it in DOM order. At narrower widths contents returns above the article as a native disclosure; it starts open and can be collapsed at any size. The shared global rail remains unchanged.
- **Tokens/components:** reuse A/shared colors and type sizes. Goal panel 28px desktop/22px by 18px phone, 16px radius; buttons minimum 44px, 8px radius, 8px gaps. Selected goal uses lime, 2px green border, bold text, and `aria-pressed`. Catalog filters use mint, 24px/20px by 18px padding, 14px radius, 48px inputs/select. Cards use white, 1px border, 12px radius, 22px padding, 14px gap; names 16px. Facts strip has top/bottom rules and 13px values.
- **Responsive behavior:** goal buttons wrap naturally. Catalog filter fields and two-column cards become single-column at or below 1080px. At 760px and below, facts stack into label/value rows and title/prompt sizes reduce as in A. Nothing relies on horizontal scrolling or hover to reveal content.
- **Interactions/accessibility:** native buttons remain in Tab order and use Enter/Space; the selected goal is announced by pressed state, result counts by status. Inputs/select have explicit labels and result associations. Reset is a real button. Reference anchors, native disclosures, copy feedback, mobile menu, and focus behavior match A. An unknown reference name shows Skill not found with a catalog link; an unknown phase falls back to All stages. No user progress is persisted.
- **Tradeoff:** helps users narrow a large catalog and keeps article navigation nearby on wide screens. Adds controls, query-specific state, and a second search scope. The selected global inline search remains below each isolated page, so full-site assembly must keep its location and labeling coherent. Filters and query-driven reference content use JavaScript in this prototype; production must deliver readable reference pages from released content and provide reliable routes independently of this demonstration technique.

Previews: landing [desktop](mockups/previews/skill_entry_b_desktop.png) / [phone](mockups/previews/skill_entry_b_mobile.png); catalog [desktop](mockups/previews/skill_catalog_b_desktop.png) / [phone](mockups/previews/skill_catalog_b_mobile.png), [filtered phone](mockups/previews/skill_catalog_b_filtered_mobile.png), [no matches](mockups/previews/skill_catalog_b_empty_desktop.png); reference [desktop](mockups/previews/skill_reference_b_desktop.png) / [phone](mockups/previews/skill_reference_b_mobile.png), [long prompt](mockups/previews/skill_reference_b_long_prompt_mobile.png), [next gate](mockups/previews/skill_reference_b_gate_mobile.png). [Comparison preview](mockups/previews/skill_comparison_desktop.png).

## Skill catalog/reference verification and limits

Rendered both entry, catalog, and default reference screens at 1440px and 390px; visually inspected representative desktop/phone layouts, filtered results, long prompt wrapping, gate callouts, and the comparison. Automated width checks covered all six screens at 320, 390, 768, 1024, and 1440px, plus all 28 skill queries in both reference templates at 320px and 1440px, with no page-wide overflow. All 56 reference paths displayed the requested name and nonempty outputs/handoff. No script errors were observed in the initial rendering run.

Exercised all seven B goals and their catalog destinations, initial phase selection, both 28-item inventories, a six-item engineering filter, an exact command query, no matches/reset, invalid skill/phase handling, category-anchor focus, reference-anchor focus, native summary Enter behavior, mobile menu Tab/Escape, and global-search shortcut/no-results. Clipboard behavior was checked with browser-local success/failure stubs: captured text equaled the displayed prompt, with truthful copied/manual-copy feedback. The user clipboard was not touched. No commands were run or GitHub operations invoked by these mockups.

Static checks covered unique HTML IDs, new local file targets, clean whitespace, matching 28-name source inventory, and preserved hashes for 58 existing artifacts/source files. Shared navigation, selected introductions/onboarding, public Markdown, and assets remain unchanged. Screen readers, real mobile keyboards, actual clipboard permissions, production routes/content fidelity, full-corpus global search, and browser/device diversity require later validation. No framework, deployment, cost, plan, backlog completion, checkpoint, or final design approval is selected by these artifacts. The controller records readiness separately and must now wait for an explicit section decision.


## Workflow guides and reading layout: shared scope

The user selected skill-catalog/reference **A — Browse the workflow**. Its category cards, grouped catalog, and continuous reference remain unchanged, alongside the three selected B sections. The fifth design unit now proposes a guide-entry landing section and two linked article examples per direction: design and engineering. It does not create releases, footer, full-site assembly, or an approval artifact.

Both directions reuse the selected B shell, enlarged wordmark without embedded tagline, mobile Menu, release context, and inline search pane. Workflow guides is the current topic; Overview, Get started, and Skill catalog link to their selected examples. Article skill links open selected reference A. The global search still demonstrates six sample pages with destination feedback; it is not a production index or a new search design. Releases remains a sample destination. Public source files and all previously selected HTML/CSS/JS/assets remain unchanged.

Content is a source-informed presentation summary of [Engineering Workflow](../../guides/planning_workflow.md), [Design Workflow](../../system/design-workflow.md), [Workflow Reference](../../system/workflow.md), and [Global Rules](../../system/rules.md). Engineering covers prerequisites, optional discovery, backlog/planning, the five-phase implementation loop with conditional DEBUG recovery, new-chat resumption, and finalization. TEST distinguishes read-only Mode A, separate Mode B when tests need changes, and executed passing validation with no blockers. VERIFY and engineer checkpoint both require PASS. Only PLAN STEP UPDATE marks the active step complete after the full loop. Design covers its one-transition controller, explicit section and full-design decisions, later backlog/planning, and separate implementation authorization. A design-created plan joins engineering at the build loop without duplicate backlog/planning.

Commands are labeled **Codex chat prompts**, never terminal execution buttons. The feature identifier `contact_form` is explicitly an example. Prompt controls copy only displayed text and announce success or a manual-copy fallback. No command execution, filesystem action, progress tracking, or automatic next-skill invocation exists in the mockups. Source links intentionally open the v2.3.0 Markdown on GitHub as optional provenance; the on-site summaries remain readable without following them.

The guide articles are statically readable even without JavaScript. JavaScript adds anchor focus, copy feedback, mobile-menu behavior, and the illustrative global search. Production must derive curated content, exact source prompts, headings, real routes, and search entries from the same eligible stable release revision. These HTML summaries are isolated design evidence, not a second manually maintained publishing source. v2.3.0 remains the local repository's example version, not a fresh remote latest-release assertion.

## Guide direction A: Choose a guide

Conservative direction: offer two equally weighted entry points and a familiar continuous documentation article.

- **Hierarchy:** “Choose your workflow” introduction; two linked cards for design and engineering; an Already have a plan panel linking directly to build/resume anchors; installation/foundation link; existing global search. Each whole card is one descriptive link, without nested controls.
- **Reading:** breadcrumb and descriptive title/lead, native expandable contents list above the article, visible continuous sections with dividers, a five-row engineering table, understanding-gate callout, labeled prompt blocks, source provenance, then global search. Design decisions use an ordered list with headings. All article content stays visible independently of the contents disclosure.
- **Tokens/components:** existing ink, green, muted, paper, white, mint, line, and focus tokens. Entry title 44px desktop, 38px intermediate, 34px phone; lead 18px/16px. Two cards with 16px gap, 14px radius, 26px padding (24px phone); titles 25px/23px. Article body 15px/14px, line-height 1.85; section headings 25px/23px. Contents 13px links, minimum 44px targets; summary minimum 48px. Gate panels 22px × 24px padding, 3px green edge. Table 14px/13px with 16px × 14px cells (12px × 9px phone), scoped headers and caption. Prompts 13px/12px monospace, 1.8 line-height, 20px/16px padding; Copy prompt minimum 44px.
- **Responsive behavior:** entry cards use two columns above 1080px and one at or below. Contents stays above the article at all widths. The fixed-layout table wraps long names within cells; a bounded, labeled overflow region contains exceptional table overflow rather than widening the page. Prompt/path text wraps visually without changing the copied payload. Shared mobile navigation switches at 760px.
- **Interaction/accessibility:** semantic article sections and nested headings, native contents disclosure, real local anchors, focus transfer to section targets, skip link, visible focus, table caption/header scope, labeled prompts and per-prompt status. A design-to-engineering handoff reaches the correct build anchor and focuses it. Contents links close the mobile menu when applicable.
- **Tradeoff:** consistent with selected catalog/reference A and easy to read as one document. The inline contents consumes initial phone space; narrow tables create tall rows and break long command names. The whole article remains available for browser find and ordinary scrolling.

Editable [entry](mockups/workflow_guides_and_reading_layout/direction_a.html), [engineering guide](mockups/workflow_guides_and_reading_layout/engineering_a.html), and [design guide](mockups/workflow_guides_and_reading_layout/design_a.html). Previews: entry [desktop](mockups/previews/workflow_entry_a_desktop.png) / [phone](mockups/previews/workflow_entry_a_mobile.png); engineering [desktop](mockups/previews/workflow_engineering_a_desktop.png) / [phone](mockups/previews/workflow_engineering_a_mobile.png), [320px table](mockups/previews/workflow_engineering_a_table_mobile.png), [resume prompt](mockups/previews/workflow_engineering_a_prompt_mobile.png); design [desktop](mockups/previews/workflow_design_a_desktop.png) / [phone](mockups/previews/workflow_design_a_mobile.png), [handoff](mockups/previews/workflow_design_a_handoff_mobile.png).

## Guide direction B: Follow the handoffs

More structured direction: show how optional design leads into the shared engineering path and emphasize the decisions inside each article.

- **Hierarchy:** “See how the work connects” introduction; connected design and engineering entry blocks with a visible planning/authorization handoff; direct links for no-design planning, an existing plan, and returning work; setup link; global search. The first block explicitly applies when an experience needs design, and the planning shortcut makes the bypass visible. This illustration does not prescribe design for every feature.
- **Reading:** the same source-informed sections as A, presented as numbered chapter cards with visible content. On wide desktop, local contents occupies a sticky right column; engineering replaces the table with a numbered sequence and explicitly highlights the understanding checkpoint in lime/mint. Design decisions remain an ordered list inside their chapter. Chapters are not progress indicators or completion controls.
- **Tokens/components:** same shared colors, type, code blocks, source panel, and focus behavior as A. Journey container 16px radius with 1px border; entry blocks 28px padding, 22px gap, 38px green number circles, 26px headings. Handoff panel uses mint and a downward arrow backed by explicit text. Phone uses 24px × 18px padding, 14px gap, 28px circles, 23px headings. Chapter cards use white, 14px radius, 24px padding (22px × 18px phone), 20px vertical gaps; chapter labels 11px uppercase. Gate sequence uses 27px number circles, dividers, and a bordered understanding panel with a lime number circle and explicit PASS text.
- **Responsive behavior:** above 1080px the reading grid has a flexible article, 28px gap, and 164px contents column sticky 24px from viewport top. At or below 1080px, contents returns above the article in normal flow. It starts open and can be collapsed at any width. Contents precedes the article in DOM order; visual desktop placement moves it right. Every chapter remains visible, and long names/prompts wrap. The selected shell's gutters, rail, and mobile breakpoint remain unchanged.
- **Interaction/accessibility:** native links and contents disclosure; chapter anchors move focus and scroll without triggering sample-destination feedback. Numbers and arrows supplement text, never replace it. Copy, source links, mobile menu, skip link, global search shortcut, and no-results states match A. Nothing requires hover, a login, or saved state.
- **Tradeoff:** makes handoffs and the understanding gate easier to spot, with nearby contents on desktop. Extra card padding and the side column narrow the article and lengthen reading on phones. These guide-specific chapter cards do not override selected continuous reference A or expandable onboarding B. Assembly must preserve those decisions; broader template unification would require an explicit later revision rather than silently applying B everywhere.

Editable [entry](mockups/workflow_guides_and_reading_layout/direction_b.html), [engineering guide](mockups/workflow_guides_and_reading_layout/engineering_b.html), and [design guide](mockups/workflow_guides_and_reading_layout/design_b.html). Previews: entry [desktop](mockups/previews/workflow_entry_b_desktop.png) / [phone](mockups/previews/workflow_entry_b_mobile.png); engineering [desktop](mockups/previews/workflow_engineering_b_desktop.png) / [phone](mockups/previews/workflow_engineering_b_mobile.png), [understanding gate](mockups/previews/workflow_engineering_b_gates_mobile.png), [resume prompt](mockups/previews/workflow_engineering_b_prompt_mobile.png); design [desktop](mockups/previews/workflow_design_b_desktop.png) / [phone](mockups/previews/workflow_design_b_mobile.png), [handoff](mockups/previews/workflow_design_b_handoff_mobile.png). [Comparison preview](mockups/previews/workflow_comparison_desktop.png).

## Guide verification, assembly notes, and limits

Rendered all six screens at 1440px and 390px. Visually inspected both landing directions, the desktop B article, mobile A contents/table, B gate sequence, wrapped resume prompt, design handoff, and comparison. Width checks for all six screens at 320, 390, 768, 1024, and 1440px found no page-wide overflow. No page-script errors were observed in the initial rendering run.

Interaction checks exercised each guide's resume-anchor focus and disclosure using Enter; direct fragment entry and design-to-engineering build handoff in both directions; mobile Menu tab order and Escape; global search shortcut, no matches, and Clear. Copy success/failure used browser-local stubs and verified exact displayed-text payloads and truthful status messages, without touching the user clipboard. Static validation checks local file targets, fragment IDs, unique IDs, source skill-link names, whitespace, and preserved-file hashes. Full screen-reader validation, actual clipboard permissions, mobile keyboard/browser diversity, production routes, full content fidelity, and released-content publication remain later work.

Assembly should use h2 for this landing unit beneath the selected introduction, adjusting child headings accordingly. Retain one global search pane at the selected landing position; do not repeat panes from each isolated section. Preserve representative linked guide pages for complete-site review. No framework, Fly setup/sizing/cost, release deployment, plan, backlog completion, final checkpoint, or complete-design approval is selected here. The controller records section readiness separately and waits for the user's explicit direction choice.

## Releases and upgrades: shared scope and continuity

The active `releases_and_upgrades` design unit introduces release information on the landing page and includes representative on-site history, release articles, and upgrade guidance. Five selected sections remain unchanged: revised navigation B, introduction B, getting-started B, catalog/reference A, and workflow guides A. The prior guide comparison is archived at its own entry point. Both release alternatives retain the selected rail, larger cropped wordmark, stable-docs context, phone menu, and complete sample search pane. The shared shell and production brand files are unchanged.

Content is adapted from local public notes for [v2.3.0](../../releases/v2_3_0.md), [v2.2.0](../../releases/v2_2_0.md), [v2.1.0](../../releases/v2_1_0.md), and [v2.0.0](../../releases/v2_0_0.md). Each on-site article presents summary, changes, compatibility, upgrade instructions, and validation limits. The v2.0.0 article includes all ten legacy-to-current skill names and the changed COMMIT default. Internal feature records and plans are excluded; intentional GitHub links provide tagged source provenance. The reading examples condense source detail and are not a replacement content authority. Production must publish curated released Markdown, including full relevant notes and supported historical releases, rather than manually maintain these HTML copies.

`v2.3.0` is the stable release example identified by the local repository; no live latest-release lookup occurred. Publication dates retain the source's America/New_York context. Historical articles explicitly identify their version and link to current notes while the shared documentation label stays on v2.3.0. The installed-version choice is a navigation aid within upgrade guidance, not a documentation version selector, compatibility detector, installer, or saved progress tracker.

The release publishing policy remains the approved requirement for later implementation: latest eligible published stable release, same-revision content, successful build/checks before automatic Fly deployment; exclude drafts, GitHub prereleases, beta/rc tags, and older stable releases superseded by a newer eligible version. No visitor-facing deployment controls or claims of working infrastructure are introduced.

## Release direction A: Release first

- **Intent and hierarchy:** emphasize continuity with the selected card/list patterns. “Know what changed” leads to a large current-release card with date, version, feature summary, release-notes action, and a direct upgrade-section link. Earlier releases follow as a chronological list; history and the one-current-docs explanation are visible below.
- **Structure/components:** current card, primary notes link, secondary upgrade link, three historical rows, All release notes, informational current-docs panel, and the selected inline search pane. The shared history lists all four source-backed examples and links to each on-site article. It also exposes the optional reading-route aid.
- **Tokens:** existing green, paper, ink, mint, line, and system font; current card has a 4px green top border, 1px surrounding border, 14px corners, and 28px padding. Version title 40px, release title 23px, description 15px with 1.8 line height. List rows use an 80px version column, flexible description, and 18px arrow; 14px gaps and 23px vertical padding. Primary links have at least 46px height and 7px corners. No new assets, dependency, or color system.
- **Responsive behavior:** desktop release entries align version and summary; at 760px and below, each version sits above its description with a separate arrow column. Cards use 24px × 18px padding, version text 36px, and vertically stacked actions. The shared shell's rail/gutters/mobile breakpoint stay unchanged; longer text wraps without widening the page.
- **Interaction/accessibility:** real links open history or release articles; the upgrade action targets the current article's upgrade heading and moves keyboard focus there. Dates use `time`; chronological history is an ordered list; the active Releases topic uses text/arrow and `aria-current`. Status badges use explicit words. No hover-only affordance or click-to-expand release content.
- **Tradeoff:** readers see what changed immediately and can browse without making a choice. They must identify the relevant earlier upgrade notes themselves unless they open the shared reading aid. The list uses more landing space as history grows; production should limit the landing subset and retain all eligible history on its dedicated page.

Editable [A entry](mockups/releases_and_upgrades/direction_a.html). Previews: [desktop](mockups/previews/release_entry_a_desktop.png) / [phone](mockups/previews/release_entry_a_mobile.png).

## Release direction B: Upgrade first

- **Intent and hierarchy:** prioritize returning users deciding how to update their installation. “Make your next upgrade clear” leads to a mint upgrade feature and prominent Find your upgrade guidance action. Current changes and historical notes become two secondary cards, followed by a beginner installation link and current-docs explanation.
- **Structure/components:** upgrade feature, current stable label, two task cards, native installed-version select, explicit submit button, ordered reading-route result, missing-version feedback, unknown/other-version advice, and already-current advice. The release-history and continuous article templates are shared with A; this alternative does not redesign previously selected reading layouts.
- **Tokens:** shared palette/type/focus; mint feature has a 1px border, 14px corners, and 30px padding. Feature heading 30px, descriptive copy 16px/1.8. Secondary cards use equal columns with 20px gap and 24px padding; heading 21px. Upgrade form uses white, 14px corners, 26px padding, 48px native select, 15px field label, and the shared 46px primary button. Route result uses mint, 14px corners, 24px padding, and a 22px heading.
- **Responsive behavior:** task cards become a single column at 1080px and below. At 760px and below, feature/form/result padding reduces to 18px horizontally, feature title to 27px, select text to 14px; entry heading is 34px and lead 16px. Native select remains bounded by the container. Choices and route links remain in document order.
- **Interaction/states:** the form starts without a selected version. Submit without one marks the field invalid, explains the required choice, and focuses the select. v2.2.0 reveals one reading step, v2.1.0 two, v2.0.0 three, and v1.1.0 four, in ascending release order; links target each article's actual upgrade section. Changing the choice hides the prior route and clears prior validation before another explicit submit. Unknown/another version shows source-record advice and a history link; v2.3.0 shows current-example context and compatibility guidance. No guessed upgrade route is offered for unrepresented versions.
- **Accessibility:** labeled native select with hint, keyboard-operable form/button, polite result status, explicit invalid-field state, and focus/scroll to a named result section. The result heading identifies the chosen starting version. Without JavaScript, the visible history fallback retains access to upgrade articles. No installation or current-docs state changes; there are no completion controls or persisted selections.
- **Tradeoff:** explains the reading sequence before users touch their files, but adds a choice/submit step and requires reliable released-source mappings. This is an ordered reading route, not a requirement to install every intermediate release separately: the result explicitly says to use the target release's coordinated source while reconciling intervening changes. Production must derive available versions and links from real history, with honest handling of older, unknown, prerelease, or customized installations.

Editable [B entry](mockups/releases_and_upgrades/direction_b.html) and [reading-route form](mockups/releases_and_upgrades/upgrade.html). Previews: entry [desktop](mockups/previews/release_entry_b_desktop.png) / [phone](mockups/previews/release_entry_b_mobile.png); form [desktop](mockups/previews/release_upgrade_desktop.png) / [phone](mockups/previews/release_upgrade_mobile.png); [four-step route](mockups/previews/release_upgrade_route_mobile.png).

## Shared release reading and history

Both directions use continuous articles and an inline native contents disclosure, preserving selected guide A's reading approach. Contents starts open. Each real section anchor moves focus to its heading region on activation or direct fragment entry, without the shared sample-destination feedback. All release article text is readable without JavaScript. Notes state their historical status before the contents; compatibility warnings explain changed names and COMMIT behavior in readable text.

Typography: entry heading 44px (38px at 1080px, 34px at 760px), lead 18px/1.7 (16px/1.8 phone), article 15px/1.85 (14px phone), section headings 24px (23px phone), code 13px (12px phone). Sections have simple dividers and 24px scroll margin. Contents uses 10px corners, 20px horizontal padding (16px phone), a 48px summary, and at least 44px links. Historical and informational panels use mint with a 3px green border; the breaking-change callout has a 4px green border and explicit wording. The migration table has caption, scoped column/row headers, fixed wrapping columns, and a bounded focusable overflow region; long names may wrap over several lines at narrow widths. This trades row height for readable complete names.

Examples: history [desktop](mockups/previews/release_history_desktop.png) / [phone](mockups/previews/release_history_mobile.png); current article [desktop](mockups/previews/release_current_desktop.png) / [phone](mockups/previews/release_current_mobile.png); historical article [desktop](mockups/previews/release_historical_desktop.png) / [phone](mockups/previews/release_historical_mobile.png); [legacy mapping on phone](mockups/previews/release_historical_mapping_mobile.png); [comparison](mockups/previews/release_comparison_desktop.png).

## Release verification and assembly limits

Rendered both entries, history, upgrade form, current notes, and historical notes at desktop/phone sizes. Visually inspected both desktop entries, the B phone entry, current phone article, four-step reading route, and historical mapping. Width checks covered all eight release screens at 320, 390, 768, 1024, and 1440px without page-wide overflow. Initial render checks observed no script errors. A browser cache retained an earlier comparison until cache was bypassed; the final comparison preview reflects the release choices.

Executed 72 responsive/interaction assertions covering missing choice and field focus, all four upgrade routes, clearing stale routes, stable docs context, unknown/current advice, direct route fragments, anchor focus, native contents Enter behavior, mobile menu tab order/Escape, global search shortcut, no matches, and Clear. The unchanged shared search is still a six-page specimen with sample destination feedback; it is not a production release index. Static checks cover new/archive/comparison file targets, fragment IDs, duplicate IDs, whitespace, specification links, release metadata, legacy names, and preserved-file hashes. No production checks, release eligibility execution, deployment, installed-version detection, or full screen-reader/browser-device coverage is claimed.

Assembly should introduce this section with h2 below the earlier selected sections and retain the representative history/articles. Use only one global landing search pane at the introduction's selected position; isolated section panes must not be repeated. Preserve selected onboarding/reference/guide behavior. Footer, full-site assembly, final checkpoint, and complete-design approval remain later transitions. The user subsequently selected release A — Release first. Preserve its current-release card, chronological history, and continuous on-site articles during assembly.


## Footer scope and selected continuity

The `site_footer` unit is the last confirmed section. The six selected sections remain unchanged: revised navigation B, introduction B, getting-started B, catalog/reference A, workflow guides A, and releases A. The prior release comparison is archived under its section folder. These isolated screens demonstrate the footer beneath the shared search specimen; their explanatory heading and Jump to the footer link are review aids, not proposed landing copy. The footer is outside `main`, inside the workspace, and does not extend beneath the desktop rail.

Both alternatives originally provided on-site documentation links, intentional external links to the repository and the v2.3.0-tagged MIT license, the copyright notice from the local LICENSE, and Back to top. The selected B website credit is superseded by the user-requested correction below. Repository/license links carry an arrow and an accessible external-link label and open in the same tab. They do not expose internal plans/design artifacts as product navigation. The local README and LICENSE ground the repository URL, license type, and original 2026 copyright holder; no live remote-link verification occurred. Production must derive release-specific source/license references from the selected released source and retain required notices. No new accounts, newsletter, social destinations, or hosting controls are proposed.

## Footer direction A: Quiet close

- **Intent:** a conservative, low-distraction ending that reuses existing link and divider patterns. A text identity introduces a compact list of essential destinations, then copyright and Back to top close the page.
- **Hierarchy/components:** Turtle AI home link; one wrapping footer navigation containing Get started, Skill catalog, Workflow guides, Release notes, GitHub, and MIT license; a separated bottom row. Documentation categories match the selected shell. Workflow guides opens the selected guide entry rather than choosing a guide for the reader.
- **Tokens/assets:** shared palette, local system font, white surface, line border; 21px bold identity, 14px resource links, 12px copyright, 13px Back to top. Inner width matches the shared 900px content boundary; 32px top/44px horizontal/24px bottom padding, link gaps of 24px, and minimum 44px link height. This footer uses accessible text identity; no new image asset.
- **Responsive behavior:** links wrap naturally at desktop/intermediate widths. At 760px and below, resources use two equal columns, 16px gap, and 20px gutters. The copyright and top action stack, with a 4px gap. Links stay fully visible without disclosures.
- **Tradeoff:** adds little visual weight and is easy to scan, but readers take another step through the workflow guide entry to reach a specific guide. Repeated primary categories intentionally offer navigation at the end of long pages.

Editable [A](mockups/site_footer/direction_a.html#site_footer). Previews: full [desktop](mockups/previews/footer_a_desktop.png) / [phone](mockups/previews/footer_a_mobile.png); footer detail [desktop](mockups/previews/footer_a_detail_desktop.png) / [phone](mockups/previews/footer_a_detail_mobile.png).

## Footer direction B: Resource map

- **Intent:** a more expansive ending that offers direct paths for returning readers, grouping resources by purpose rather than putting them in one flat row.
- **Hierarchy/components:** cropped wordmark and short product description; Learn (Get started, Skill catalog), Workflows (Design guide, Engineering guide), and Project (Release notes, GitHub, MIT license); shared copyright/top-action row. Group headings are semantic h2 elements beneath the page h1. One named Footer navigation contains all three groups.
- **Tokens/assets:** existing mint background, green links, ink headings, muted description, and line dividers; no new colors, fonts, or dependencies. Reuses the selected unmodified 512px source logo with its CSS crop hiding the embedded tagline. Footer wordmark width is 184px; description is 13px/1.8; headings 13px bold, links 14px with at least 44px height. Top padding is 36px. Desktop identity column 190px; gap 32px; three resource columns use 1 / 1.2 / 1 proportions with 20px gaps.
- **Responsive behavior:** at 1080px and below, identity moves above the three groups to preserve readable link widths alongside the rail. At 760px and below, Learn and Workflows occupy two columns and Project spans the next row; gaps are 24px by 16px. Wordmark remains 184px; descriptive text wraps within 280px. Bottom row stacks as in A. There are no collapsed/hidden footer destinations.
- **Tradeoff:** direct guide links make the ending useful as a small site map and reinforce the product identity, at the cost of more vertical space, especially on a phone. It repeats content already available in the rail; the reader does not need to use it to complete onboarding.

Editable [B](mockups/site_footer/direction_b.html#site_footer). Previews: full [desktop](mockups/previews/footer_b_desktop.png) / [phone](mockups/previews/footer_b_mobile.png); footer detail [desktop](mockups/previews/footer_b_detail_desktop.png) / [phone](mockups/previews/footer_b_detail_mobile.png). [Comparison preview](mockups/previews/footer_comparison_desktop.png).

## Footer interaction, verification, and assembly implications

All resource destinations are native links. Back to top and the review jump link move focus to their actual targets and scroll there, including direct fragment entry and repeat activation. The scoped anchor handler prevents real sections from triggering the shared search specimen's destination feedback. The footer landmark and its named navigation are distinct from main content and topic navigation. Existing visible focus and hover treatments are retained; no color-only current state is required in this global footer. Text and links wrap without truncation. There is no footer loading, error, or empty state because it is static navigation.

Rendered A and B at desktop and phone sizes, inspected both desktop details, B phone detail, A full phone screen, and the comparison. Checked both alternatives at 320, 390, 768, 1024, and 1440px without page-wide overflow or initial script errors. Executed 37 browser assertions for jump/top/direct-fragment focus, no spurious search feedback, search shortcut/no-results/Clear, menu tab order/Escape, footer landmark, resource target heights, explicit external links, and local footer destination responses. Static validation checks HTML targets/fragments/unique IDs, specification paths, whitespace, and preserved mockup hashes. This is bounded visual/keyboard verification, not a full screen-reader, browser/device, remote-link, or production validation pass.

Assembly must attach the selected footer once after the landing release unit and consistently at the end of representative documentation pages. Keep the single global landing search pane at the selected introduction position; the isolated footer's search and review heading are not additional landing sections. Use one page-level h1, appropriate section headings, one main, and one footer landmark per assembled screen. Back to top must point to the assembled main target, and all relative destinations must be reconciled with the final mockup routes. Preserve selected onboarding, reference, guide, release, and logo behavior. Footer selection, assembly, and explicit complete-design approval remain separate transitions. Framework, content pipeline, Fly.io configuration/cost, and production implementation remain later work.


## Complete assembly: Guided documentation

The complete direction combines exactly the user's selected navigation B (revised wordmark), introduction B, getting-started B, catalog/reference A, workflow guides A, releases A, and footer B. The user selected footer B with “Lets go with B.” Section selections are recorded; this assembly is not complete-design approval. The historical audit and section-exploration notes above remain evidence of those earlier stages.

The editable website mockup lives under [assembled/](mockups/assembled/index.html). Original section HTML, CSS, JavaScript, and previews remain unchanged. The footer comparison is archived at its section entry point; the root index is now a review hub. The assembly contains one landing HTML and 15 linked HTML screens, with query variants for both setup paths and all 28 skill references. Copies are intentional isolated design artifacts, not a second production content authority.

### Landing order and hierarchy

| Order | Selected unit | Placement and retained behavior |
| --- | --- | --- |
| 1 | Navigation/search B | One shared desktop rail, top release context, cropped larger wordmark, mobile Menu, and search pattern. |
| 2 | Introduction B | Welcome beside Execute → Verify → Engineer checkpoint → Test; debug remains conditional and step completion gated. One global search pane follows the introduction. |
| 3 | Getting started B | Existing/new native radio choice, initially unselected; path preview and guide submission; shared prerequisites. |
| 4 | Catalog A | Seven category cards linking into the grouped 28-skill catalog; continuous skill references. |
| 5 | Guides A | Equal design/engineering entry cards, direct build/resume links, continuous articles with inline contents. |
| 6 | Releases A | Current-release card, earlier chronological notes, one-current-documentation explanation, and on-site upgrade sections/history. |
| 7 | Footer B | Wordmark, short product description, Learn/Workflows/Project groups, copyright and Back to top; repeated consistently on reading pages. |

The main page has one h1. Later unit titles become h2 and their subordinate headings move down one level while retaining selected visual sizes. Main content has one search form and one footer landmark. Repeated search panes, standalone breadcrumbs, explanatory section-review headings, and scope notes were removed from the landing assembly. A small review strip links back to the separate review hub; it is excluded from the product design.

### Shared tokens, responsive transitions, and continuity

The original selected shell remains the basis: paper `#fcfdf9`, white, ink `#142c26`, muted `#52665f`, green `#12583e`, dark rail `#103f30`, lime `#c0ed66`, mint `#f0f5ed`, line `#dbe3dc`, 3px blue focus; local system sans-serif, no font or runtime dependency. The unchanged source logo is cropped through the selected CSS viewport, preserving the enlarged wordmark without its embedded tagline. Original section components retain their selected colors, type, padding, corners, and responsive changes.

Assembly-only styles prefix landing component selectors by unit, preventing similarly named buttons, headings, and callouts from changing another selected section. Necessary continuity adds a 1px divider, 64px top gap, and 56px top padding between landing units; phone values are 44px/36px. These separators establish one readable page without redesigning its sections. Footer link arrows get 3px spacing, and its identity link receives a 44px minimum target height. The workspace can shrink safely within the shared grid and keeps the footer after main content.

At widths above 1080px the 264px rail, bounded 900px main, paired introduction, paired category/guide cards, and grouped footer remain. From 761–1080px the rail is 230px, main gutters are 28px, introduction stacks with a two-column step panel, category/guide cards stack, and footer identity moves above its three groups. At 760px and below the menu moves below the header in tab order, content uses 20px gutters, introduction/step panel and controls stack, release rows reflow, footer uses two resource columns plus a full-width Project group, and the bottom row stacks. No footer disclosure hides destinations.

### Connected reading views and interactions

The landing navigation links to its actual sections; linked article navigation opens the selected topic entry pages. All wordmarks return to the assembled home. Catalog category cards land on their matching group, setup forms retain existing/new query paths, and the design guide joins the engineering guide at its real Build section. Direct fragments, contents links, and repeat activation focus the target, open containing setup details when needed, scroll into view, and close the mobile menu. Back to top focuses the main target on each screen.

Search retains the selected inline presentation, six initial suggestions, case-insensitive all-word matching, support for a leading `$`, explicit no-results feedback, Clear, and Ctrl/Cmd+K. Assembly replaces sample destination feedback with real links to the assembled views. Its static review corpus contains 41 entries: all 28 skill references, setup topics/paths, workflow guides, catalog, current notes, history, historical notes, and upgrade guidance. The pane's scope caption now reads “Current docs · release history,” matching those destinations without implying independently versioned documentation sets. Historical notes remain explicitly labeled while current usage context stays at the local source example, v2.3.0. No live latest-release lookup occurred.

The 41-entry review corpus is not a selected production indexing technology or proof that all public documentation has been indexed. Production must derive the curated website and its search from one eligible released Markdown revision, with real full-content coverage and link validation. Internal briefs/plans/design tracking are absent from the assembled product navigation and corpus; the review strip/hub are design-only artifacts. Existing installation prompts, skill summaries, understanding gates, copy success/failure feedback, guide disclosures, release compatibility warnings, and optional upgrade reading-route behavior remain intact. No website interaction runs a Turtle command or changes workflow progress.

### Assembly previews and executed checks

- Complete landing: [desktop](mockups/previews/assembly_home_desktop.png) / [phone](mockups/previews/assembly_home_mobile.png); [phone introduction](mockups/previews/assembly_intro_mobile.png), [setup](mockups/previews/assembly_setup_mobile.png), [catalog](mockups/previews/assembly_catalog_mobile.png), and [guides](mockups/previews/assembly_guides_mobile.png).
- Representative reading: skill reference [desktop](mockups/previews/assembly_reference_desktop.png) / [phone](mockups/previews/assembly_reference_mobile.png); engineering [desktop](mockups/previews/assembly_engineering_desktop.png) / [phone](mockups/previews/assembly_engineering_mobile.png); historical release [desktop](mockups/previews/assembly_historical_desktop.png) / [phone](mockups/previews/assembly_historical_mobile.png); [upgrade section on phone](mockups/previews/assembly_upgrade_mobile.png).
- Footer: [desktop](mockups/previews/assembly_footer_desktop.png) / [phone](mockups/previews/assembly_footer_mobile.png); [review hub](mockups/previews/assembly_review_desktop.png).

Rendered the landing, all 15 linked screens, and both setup query variants at 320, 390, 768, 1024, and 1440px: 85 route/width combinations passed without page-wide overflow, script errors, or failed local HTTP responses. Visually inspected the complete desktop landing, phone introduction/setup/guides/footer, representative reference and historical reading, desktop engineering, and review hub. Corrected stylesheet and rebased route references found during initial assembly validation; final checks use the corrected files.

Executed 93 browser assertions covering one global landing search/footer, initially unselected and required setup choice, both guide paths and correct conditional content, keyboard details, direct fragment opening/focus, intro navigation, mobile menu tab order/Escape/close, global search/no-results/Clear, real reference result navigation, all 28 reference queries and corresponding search results, grouped catalog count, design-to-engineering handoff, historical status, current docs context, and upgrade target focus. Another 14 assertions verified exact simulated clipboard payloads, honest copy success/failure messages across setup/reference/engineering, missing upgrade-version feedback, and all four reading routes. Clipboard API stubs were confined to browser checks and did not use the user's clipboard. An additional unknown-skill walkthrough showed Skill not found with catalog recovery.

Static validation passed for 18 HTML files (16 assembled screens plus hub/archive), 597 local targets/fragments, 41 search routes, unique IDs, single h1/main/search/footer per assembled screen, whitespace, and all 152 prior mockup-file hashes. Specification links are checked separately after this update. No selected source mockup or production asset was changed.

### Tradeoffs, limits, and next gate

The landing is deliberately long because it retains the selected introduction, visible search suggestions, onboarding choice, seven category cards, guide cards, chronological release subset, and resource footer. Phone users can jump through Menu or the introductory actions rather than scroll every section. Article search remains in its selected inline position after reading content; the keyboard shortcut can focus it directly. These are visible design tradeoffs for the complete-design checkpoint, not silent layout changes. No material selection conflict was found during assembly.

Verification is bounded Chromium visual/keyboard and local structural evidence. Full screen-reader/device/browser coverage, real clipboard permissions, live external-link verification, full released-content fidelity, production search generation, and deployment remain unverified. This is an isolated design, with adapted reading examples; it does not meet the production content/publication acceptance criteria by itself. Framework/source location/search implementation, Fly.io app/resource sizing and incremental cost, and release deployment remain deferred to planning/setup. No plan, production implementation, checkpoint questions, approval artifact, or backlog completion was created by assembly.

The controller may now record `assembly_status: complete` and `status: checkpoint_pending`. Run `$turtle-design-next` for the separate one-question-at-a-time complete-design checkpoint of **Guided documentation**. Explicit complete-design approval remains required before backlog/planning handoff.


## Footer credit correction — 2026-12-05

At the user’s explicit request, selected footer B and all 16 assembled HTML pages now show **© 2026 HROMAN CODES, LLC · Turtle AI**, with the complete credit linking to `https://heriberto.codes` in a new tab, as subsequently requested by the user (`target="_blank"`, `rel="noopener noreferrer"`). This is a website footer credit; the existing source LICENSE and its required notices are unchanged. The credit is underlined, inherits the footer text color, retains visible keyboard focus, and has a minimum 44px link height. Archived footer A remains historical. This small copy/link correction uses the shared design workflow’s exception for “a small copy correction with an already-defined result”; it does not change section selections or advance the pending complete-design checkpoint.

Verified the exact credit, native destination, keyboard tab order, minimum 44px height, and absence of horizontal overflow on the selected footer specimen, assembled landing, and assembled skill reference at 320, 390, 768, and 1440px. Visually inspected updated [desktop](mockups/previews/footer_credit_desktop.png) and [phone](mockups/previews/footer_credit_mobile.png) footer previews. These supersede the footer credit shown in earlier preview images. External destination availability was not checked.
