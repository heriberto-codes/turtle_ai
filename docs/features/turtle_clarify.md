# Turtle Clarify

## Summary

Added optional `turtle-clarify` requirements discovery for one selected idea or existing requirement. It inspects relevant repository evidence, asks one focused question at a time, and saves a feature brief for explicit approval. Approved briefs feed backlog creation and planning through separate invocations.

## Architecture Impact

- Added the Markdown-only [skill contract](../../.agents/skills/turtle-clarify/SKILL.md) and [artifact formats](../../.agents/skills/turtle-clarify/references/artifact_formats.md), with no scripts, dependencies, or application runtime changes.
- CLARIFY owns `docs/briefs/<feature_slug>_brief.md`, confirmed project terminology in the established glossary, and qualifying ADRs. Brief approval is requirements metadata; Turtle retains its two existing workflow state systems.
- Updated BACKLOG, PLAN, and the design controller's handoff instructions alongside all four shared system documents, the engineering guide, architecture, repository map, and README. The catalog now contains 26 skills.

## Decisions

- Resume the same brief from recorded decisions and open questions. Require explicit approval of the consolidated requirements; material changes reset approval to draft and clear current approval metadata.
- Record confirmed project terms as they resolve, preserving existing glossary conventions. Create ADRs only for confirmed decisions that are costly to reverse, surprising without context, and involve a real tradeoff; reuse equivalent records and preserve history.
- BACKLOG preserves existing item text and status while linking the approved brief. PLAN retains that brief and relevant ADR references and uses its acceptance criteria. Missing or ambiguous approval, draft requirements, and blocking questions stop the handoff.
- Use an associated brief's valid recorded `feature_slug` as the canonical design and plan identity before choosing paths. Conflicting supplied slugs, brief filenames, or existing artifact identities require reconciliation. Without a brief, retain the existing explicit-slug or title-derived fallback.
- Keep requirements and design approval independent. An approved brief cannot bypass an existing design workspace's approval gate or authorize implementation. Blocked handoffs cannot advance design-controller status.
- Keep CLARIFY optional and recommend downstream skills without invoking them. It cannot write backlog items, plans, controller state, production code, tickets, final feature records, or completion checkboxes.
- Retain the existing overview image and label it as predating CLARIFY.

## Test Impact

The single [plan step](../plans/turtle_clarify_plan.md) completed EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. The matching [backlog item](../backlog.md) is checked. The initial VERIFY finding about feature identity was fixed through EXECUTE Mode B; re-VERIFY passed. All three checkpoint answers passed with high confidence.

- Existing skill-creator validation passed for the new skill and three changed consumer skills. Metadata checks confirmed 26 matching skill-folder/frontmatter names and an exact README catalog match.
- TEST checked 52 rendered local links and anchors across 14 scoped Markdown files, three example artifact-link resolutions, skill counts, and whitespace. `git diff --check` passed. No permanent tests or repository dependencies were added.
- Eleven instruction walkthroughs covered adaptive questioning and target selection, pause/resume, explicit approval and revision, glossary reuse, ADR criteria, approved and blocked handoffs, canonical identity, compatibility without a brief, independent design approval, and artifact ownership. These were instruction walkthroughs, not end-to-end autonomous skill executions.
- Scoped Turtle security and performance reviews found no actionable issues.

## Deployment Notes

Installation remains project-local copying of the 26 skill folders, including supporting references, and the four shared system documents from one source revision. No application deployment or database change is required.

## Follow-ups / Accepted Risks

Turtle remains an instruction-based protocol whose gates depend on agent adherence. Validation covered metadata, links, and instruction scenarios; it does not mechanically enforce the workflow. Gate evidence remains partly conversational, and no repository-owned automated contract test suite was introduced.
