# Clarification artifact formats

Inspect and reuse existing project conventions before introducing these defaults. Use relative Markdown links between artifacts, resolved from the containing file. Do not create empty glossary or ADR files when no term or decision qualifies.

## Feature brief

Default path: `docs/briefs/<feature_slug>_brief.md`.

### Requirements ownership

Optional document metadata `requirements_owner` identifies the authoring skill: `turtle-clarify` or `turtle-ci-cd`. Absence means legacy `turtle-clarify` ownership; do not rewrite existing briefs solely to add it. New CI/CD setup briefs must explicitly record `requirements_owner: turtle-ci-cd`; CLARIFY may record `requirements_owner: turtle-clarify` on new briefs.

Validate ownership before editing, approval, or brief handoff. Unknown, repeated/conflicting, or ambiguous owner metadata stops for reconciliation without guessing, changing the owner, or creating a duplicate. Subject matter, titles, and feature slugs do not define ownership: a brief about developing the Turtle CI/CD skill remains CLARIFY-owned when unmarked. An inaccessible associated brief also blocks handoff; if its owner cannot be established, report that limit rather than inventing one.

CLARIFY handles its explicit/legacy briefs and stops with a recommendation for CI/CD when the owner is `turtle-ci-cd`. CI/CD handles its own setup briefs and stops with a CLARIFY recommendation for explicit/legacy CLARIFY briefs. Consumers route draft/incomplete or materially revised requirements to the resolved owner. BACKLOG/PLAN read owner metadata but never rewrite it. Existing TICKETS fallback to CLARIFY remains valid because CLARIFY dispatches by owner before editing. Approval is still document metadata, not a new controller or permission for implementation.

The format below is shared by both authoring skills. CI/CD organizes setup details inside the existing sections and writes only its authorized brief; glossary and ADR authorship remains with CLARIFY. See [CI/CD setup guidance](../../turtle-ci-cd/references/setup_specification.md) for its detailed content.

Use these document fields and sections; adapt presentation to an existing brief while keeping approval and open questions unambiguous:

```markdown
# <Feature title>

status: draft
feature_slug: <snake_case_slug>
approved_on: none
approval_note: none

## Goal and users
<Problem, desired outcome, and intended users.>

## Scope
<Included behavior.>

## Exclusions
<Explicitly out of scope.>

## Behavior and ownership
<User actions, rules, permissions, edge cases, and responsibilities.>

## Acceptance criteria
<Observable outcomes that can guide implementation and validation.>

## Constraints
<Relevant technical, product, and repository constraints.>

## Open questions
<Blocking questions, or none. Label user-approved nonblocking deferrals.>

## References
<Relevant repository paths, source backlog item, design, glossary, and ADR links.>
```

On explicit approval, use `status: approved`, the approval date in `YYYY-MM-DD`, and a short note describing the user's agreement to the presented requirements. On a material revision, set status to draft and current approval fields to `none`. Do not copy a prior approval onto changed requirements. Clearly distinguish proposed behavior from existing implementation.

Blocking questions or unverified critical assumptions prevent approval. Individual decisions do not approve the consolidated brief. Both owners preserve valid prior decisions and resume the same brief; neither approval nor recorded provider recommendations prove executed checks, configured infrastructure, or deployment.

## Glossary

Default path: root `glossary.md`. If the repository already uses `GLOSSARY.md` or a different glossary location, update that file instead. Keep existing format and casing.

Use one concise entry per confirmed project-specific term, with its meaning and a useful distinction or example when needed. Search for synonyms and equivalent entries first. Add or refine an entry without duplicating it; ask before replacing a conflicting meaning. Do not fill the glossary with generic technical definitions.

## Architectural decision record (ADR)

An ADR preserves why an architectural choice was made. It is a decision record, not a backlog task or implementation plan.

Default path: `docs/adr/NNNN_<decision_slug>.md`, such as `0001_classroom_ownership.md`. Inspect existing numbering and use the next unused number, preserving established naming and status conventions. Reuse an equivalent ADR; when replacing an existing decision, follow the project's supersession convention and preserve its history.

Capture a concise title, date, status (accepted only for a confirmed decision), context, decision, alternatives considered, and consequences, including the accepted tradeoff. Link the feature brief and relevant prior ADRs. Record only decisions meeting all three criteria from the skill: costly reversal, surprising without context, and real tradeoff. Routine scope answers belong in the brief or conversation.

## Backlog and plan links

The consuming skills own these writes. A backlog item keeps its concise checkbox title and places brief metadata beneath it:

```markdown
- [ ] add classroom membership
  - Brief: [Approved requirements](briefs/classroom_membership_brief.md)
```

Keep the exact existing checkbox text and status when reusing an item. Retain any unrelated metadata. A plan links to that same brief from `docs/plans/`, using `../briefs/classroom_membership_brief.md`, and links relevant ADRs using `../adr/<record>.md`. A brief reference adds context; it never changes completion state or replaces design approval.

The brief's recorded `feature_slug` is the canonical identity for its downstream design and plan paths. In this example, `feature_slug: classroom_membership` means `docs/design/classroom_membership/` and `docs/plans/classroom_membership_plan.md`, even though the backlog title starts with `add`. Consumers must reconcile a conflicting supplied slug, brief filename, or known existing artifact identity before proceeding; they must not silently rename artifacts or choose a different directory to bypass design approval. Preserve established identity when creating or resuming the brief.
