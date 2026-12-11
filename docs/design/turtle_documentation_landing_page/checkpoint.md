---
feature_slug: turtle_documentation_landing_page
status: approved
started_on: 2026-12-05
approved_on: 2026-12-05
---

# Complete-site Design Checkpoint

## Direction under review

**Guided documentation** — the [complete assembled landing](mockups/assembled/index.html) and connected documentation views in the [review hub](mockups/index.html). Compared with the [audit](audit.md) and [design specification](design-spec.md), this direction gives beginners an introduction and setup path, while returning readers can browse or search skills, guides, and release history.

The seven section directions were explicitly selected before assembly: revised navigation B, introduction B, getting-started B, catalog/reference A, workflow guides A, releases A, and footer B. The user has explicitly approved the named complete-site direction **Guided documentation** for planning.

## Resolved decisions

- Preserve the enlarged Turtle AI wordmark without its embedded tagline.
- Preserve both existing-project and new-repository setup paths, the understanding gate, categorized skill references, continuous guides, and one current documentation set with historical release notes.
- Preserve the user's footer correction: **© 2026 HROMAN CODES, LLC · Turtle AI**, linking to `https://heriberto.codes` with `target="_blank"` and `rel="noopener noreferrer"`. The exact credit and attributes were rechecked on the assembled landing at checkpoint start.
- Review the complete full-site assembly rather than reopening section alternatives.
- The user accepted the assembled homepage order with “This is perfect. What now?” in response to the homepage-order question. Preserve introduction → search → setup → skills → guides → releases → footer. This response resolves hierarchy; it is not explicit approval for planning.
- The user answered “yes” to the complete-site desktop/phone behavior question. Preserve the persistent desktop sidebar, phone Menu and stacked content with section shortcuts, and inline search after the homepage introduction and after article content, with Ctrl/Cmd+K focus access.
- On 2026-12-05, the user answered “yes” to: “Do you approve the complete ‘Guided documentation’ design, including your footer changes, for `turtle-plan` to create the implementation plan?” The question explicitly limited authorization to planning and required a later `$turtle-engineer-execute` invocation to begin building. This is explicit complete-design approval.

## Requested revisions

None outstanding. The explicitly requested footer text, destination, and new-tab behavior are already included in the reviewed assembly.

## Accepted tradeoffs and implementation deferrals

- The landing is long: introduction and workflow explanation → inline search → setup choice → skill categories → workflow guides → releases → resource footer. Menu links and introductory actions provide section shortcuts.
- Desktop retains a topic sidebar; phone uses a Menu disclosure and stacked content. Article search remains after the reading content, with Ctrl/Cmd+K as an additional route to focus it.
- Prior section selections, the assembled homepage order, and the complete-site desktop/phone and article-search behavior are accepted. No revisions are outstanding.
- Framework, released-content publishing/search implementation, and Fly.io resources/cost remain planning decisions. This isolated mockup is not a production website.

## Remaining questions

None blocking design approval. The approved implementation deferrals above remain for planning/setup.

## Planning handoff

The [approved design](approved-design.md) records the selected complete direction and required behavior. Approval authorizes planning only. Continue with `$turtle-design-next` for the separate backlog-reuse transition; planning follows in a later transition. No production implementation or backlog completion is authorized by this checkpoint.
