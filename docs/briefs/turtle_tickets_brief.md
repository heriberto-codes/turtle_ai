# Turtle Tickets

status: approved
feature_slug: turtle_tickets
approved_on: 2026-11-29
approval_note: User explicitly approved the consolidated requirements with "yes I approve these requirements" after reviewing scope, safeguards, acceptance criteria, and exclusions.

## Goal and users

Help engineers using Turtle turn selected repository backlog work into linked external tickets. This is a proposed skill; ticket integration is not currently implemented.

## Scope

- The first version supports GitHub Issues as its only ticket service, confirmed by the user on 2026-11-29.
- Create and link tickets only: create a GitHub Issue or return an existing matching Issue, leaving existing ticket content unchanged. Confirmed by the user during clarification.
- Issues only: users add Issues to GitHub Projects manually. The user explicitly selected this first-version scope after discussing optional Project placement and duplicate safeguards.
- Handle one selected backlog item per invocation: create or reuse one Issue, verify its association, report the result, and stop.
- A sufficiently detailed backlog item may be ticketed without a requirements brief. When a brief is associated, require explicit approval of that brief; do not bypass it by using backlog text alone. An implementation plan is not required before ticket creation.
- Newly created Issues use a structured description covering the problem, approved scope, a checklist of observable acceptance criteria, and references to available relevant briefs or plans. Ground content in recorded requirements rather than inventing details; pause when essential information is missing. Existing Issues remain unchanged.
- A normal `turtle-tickets` invocation authorizes creating or reusing the selected Issue and recording its verified backlog association when scope, destination, and requirements are clear. A separate confirmation is not required for the same action. Support `turtle-tickets preview` to inspect and present the proposal without remote writes or repository artifact changes. Platform permissions still apply.

## Exclusions

- Linear, Jira, and other ticket services in the first version.
- Updating existing ticket content, including updates requested explicitly.
- Automatic or background synchronization between GitHub and repository artifacts.
- Adding Issues to GitHub Projects or managing board placement and Project fields.
- Batch processing multiple backlog items or automatically proceeding to another item.
- Setting labels, assignees, or milestones; users manage these manually in the first version.
- Coordinating simultaneous runs for the same feature across chats or computers.

## Behavior and ownership

- Respect an explicitly selected backlog item. Without a named item, use the item clearly selected in the conversation only when its association with exactly one existing backlog item is unambiguous; otherwise ask the user to choose. Do not automatically select the first unchecked item or invent a new backlog item.
- Resolve the destination from the current project's Git configuration when it identifies one unambiguous GitHub repository. If the destination is unclear, ask the user before creating an Issue rather than guessing.
- An existing matching Issue is reused without changing its content. Duplicate checks use repository and feature/Issue identity independently of Project membership.
- Record a stable snake_case feature identity beneath the backlog item as `Feature: <feature_slug>`, alongside its Ticket link. Reuse the reconciled identity from an associated brief or existing plan; if none exists, derive and save a concise identity once. Include the same reference in newly created Issues. Title changes do not regenerate this identity; conflicting identities require clarification rather than silent replacement.
- Save the verified Issue URL directly beneath the matching item in `docs/backlog.md`, using an indented metadata line such as `  - Ticket: [#42](https://github.com/owner/repo/issues/42)`. Preserve the item's exact checkbox text, completion status, brief link, and unrelated metadata. Do not introduce a separate ticket tracking file.
- Include duplicate safeguards: retain a local Issue association, verify it on subsequent invocations, and check GitHub for an existing match before creation when the association is absent. Newly created Issues carry a stable feature reference. Search must account for open and closed Issues.
- A similar title alone does not establish a match. If an existing Issue has no saved ticket association or matching stable feature identity, ask the user to confirm whether it represents the selected work before linking it or creating another Issue. Do not automatically reuse an Issue based on its title.
- Ambiguous matches, inaccessible evidence, or an uncertain creation result must stop creation for reconciliation rather than trigger another automatic creation attempt.
- Require one active `turtle-tickets` run per feature in the first version. Finish or reconcile that run before starting another for the same feature; separate features may be handled independently. This is a usage constraint, not a guarantee of automatic coordination across chats or computers.
- If creation may have succeeded but confirmation is missing, report the uncertain result and reconcile against GitHub before any later creation attempt. Do not automatically retry creation; if the Issue is found and verified, reuse it and recover its backlog association.
- If the Issue is created successfully but saving its backlog association fails, preserve the Issue and report partial success with its verified URL and the local write failure. Recovery must reuse that Issue and repair the association rather than delete it or create another Issue.
- Before reporting completion, read back the created or reused Issue from GitHub to verify its repository and identity, then read back the selected backlog item's saved Feature and Ticket metadata to verify the correct association. Creation and file-write responses alone are insufficient. If either verification cannot be completed, report the confirmed outcome and the remaining failure or uncertainty rather than claiming full success.
- Manual Project placement must not cause a matching Issue to be treated as new work.
- When creating a new implementation plan, `turtle-plan` includes the selected backlog item's existing GitHub ticket link when present. `turtle-tickets` does not edit existing plans; the backlog remains the stored ticket association.
- Preserve Turtle's existing requirements, design, implementation, and completion ownership boundaries.
- Stop for unclear requirements and recommend `turtle-clarify`. An associated draft, missing, ambiguously approved, or conflicting brief blocks ticket creation until reconciled through the requirements workflow.

## Acceptance criteria

- The first version targets GitHub Issues without requiring another ticket service.
- When a matching Issue exists, return it without changing its content instead of creating a duplicate.
- The skill does not update existing ticket content or run background synchronization.
- The skill does not add Issues to Projects or modify Project fields.
- Repeating an invocation for a feature with a verified matching Issue returns the existing Issue, even after manual Project placement.
- One invocation handles at most one selected backlog item and does not create Issues for other items.
- A bare invocation uses the conversation's clearly selected existing backlog item; missing or ambiguous selection requires user clarification rather than defaulting to the first unchecked item.
- A sufficiently detailed backlog item without an associated brief or implementation plan can produce a ticket; an associated unapproved brief blocks creation even if the backlog title seems clear.
- With an unambiguous current-project GitHub destination, use that repository without requiring the user to name it each time. Ambiguous destinations block creation until the user resolves the target.
- A created or reused Issue has its verified link recorded beneath the selected backlog item without changing the checkbox, title, brief link, or unrelated metadata; no separate ticket tracking file is created.
- Newly created Issues contain the grounded problem, scope, acceptance checklist, and available relevant artifact references. Missing essential requirements block creation instead of producing invented criteria.
- The skill does not set labels, assignees, or milestones on newly created or reused Issues.
- The backlog's stable Feature identity and the reference in a newly created Issue agree with existing brief/plan identity. Renaming the backlog title preserves that identity; conflicts block creation.
- Normal mode creates or reuses directly when the required checks pass. Preview shows the destination and proposed Issue content or existing match without creating an Issue or changing local artifacts.
- A newly created plan includes the selected backlog item's existing ticket link when present. Running `turtle-tickets` leaves existing plans unchanged.
- A missing confirmation after a possible Issue creation does not trigger automatic recreation. The skill reports uncertainty and requires reconciliation before another creation attempt; a verified recovered Issue is reused.
- A title-only candidate without a saved association or matching feature identity prompts user confirmation; the skill neither silently links it nor creates another Issue while that match is unresolved.
- A failed backlog association write after successful creation produces a partial-success report containing the verified Issue URL. The Issue is preserved and reused during recovery; the skill does not report the association as saved.
- First-version instructions require one active run per feature and do not claim to coordinate simultaneous runs across chats or computers.
- Full success is reported only after the GitHub Issue and the selected backlog item's saved association have both been read back and verified. If either check fails, report the confirmed outcome and the unresolved failure or uncertainty; do not claim completion.

## Constraints

- Follow the repository's Markdown-based skill architecture and bounded invocation model.
- This clarification produces requirements only; it does not create tickets, backlog items, plans, or implementation.

## Open questions

None. The user explicitly approved the consolidated requirements on 2026-11-29.

## References

- [Architecture](../../architecture.md)
- [Feature terminology](../../glossary.md)
- [Workflow and requirements handoff](../system/workflow.md#requirements-handoff)
- [Existing backlog](../backlog.md)
- [Backlog skill](../../.agents/skills/turtle-backlog/SKILL.md)
- [Planning skill](../../.agents/skills/turtle-plan/SKILL.md)
- [Existing GitHub PR skill](../../.agents/skills/turtle-engineer-pull-request/SKILL.md)
