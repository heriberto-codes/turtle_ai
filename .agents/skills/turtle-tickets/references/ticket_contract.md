# Ticket identity and recovery contract

## Local association

Store the association beneath exactly one selected item in `docs/backlog.md`:

```markdown
- [ ] add classroom membership
  - Brief: [Approved requirements](briefs/classroom_membership_brief.md)
  - Feature: classroom_membership
  - Ticket: [#42](https://github.com/owner/repo/issues/42)
```

The Brief line is optional when no associated brief exists. Feature and Ticket metadata are owned by TICKETS; BACKLOG preserves them when reusing an item. PLAN reads them and retains an existing ticket link in newly created plans only. No skill may infer completion from an Issue's state, and no ticket is required for planning. Preserve the original checkbox, title, spacing, brief, and other metadata rather than reconstructing the whole backlog. Do not alter existing valid metadata merely to reorder it. Multiple or contradictory Feature/Ticket entries require reconciliation.

## Stable feature identity

- Reuse the associated brief's valid recorded `feature_slug`, reconciling saved Feature metadata, supplied slug, and known plan/design identities. Without a brief, preserve an existing valid Feature or artifact identity; reconcile explicit input rather than replacing it. All must agree before writes.
- A valid identity uses lowercase letters, numbers, and underscores, with no empty value or leading/trailing/repeated underscores. If no identity exists, derive a concise lowercase snake_case identifier from the item once, stripping checkbox/formatting clutter and punctuation. Check other backlog items and known artifacts for collisions; ask instead of attaching unrelated work to an existing identity. Do not persist a proposed value in preview.
- Include exactly this standalone HTML comment in newly created Issue bodies, substituting the reconciled value: `<!-- turtle-feature: classroom_membership -->`. Match the entire marker and value, not a substring or ordinary mention of the slug. Repository identity is part of the match; a slug in another repository is not sufficient.
- Display title and Project membership are not identity. Never regenerate the feature identity because a title was renamed. Existing legacy Issues confirmed by the user need not acquire a marker: their verified saved Ticket association is the durable local reference, and their remote content stays unchanged.

## Matching rules

| Evidence | Required behavior |
| --- | --- |
| Saved Ticket link | Read the Issue from GitHub. Verify host/repository, canonical Issue URL/number, and that it is not a PR. A contradictory feature marker or another item's conflicting association blocks reuse. A missing marker is allowed for a previously confirmed legacy association. |
| No saved link; one exact feature-marker match | Read and verify that Issue, then reuse it unchanged. Include both open and closed Issues; never reopen a closed match or create its replacement automatically. |
| Similar title, no saved association or exact marker | Show the candidate and ask whether it is the selected work before linking or creating another Issue. An explicit confirmation plus verified Issue identity may establish the local association. |
| Multiple exact matches, conflicting evidence, stale/inaccessible link, or transferred destination | Stop for reconciliation. Do not silently choose, overwrite a link, follow a transfer into another repository for writes, or create a replacement. |
| No established match | Create only after sufficiently complete duplicate discovery, no unresolved candidates, and no known unresolved prior creation attempt. |

Search is useful for discovery but an empty or truncated search does not establish absence. When there is no verified saved association, obtain sufficient repository Issue listing evidence covering all required pages and both states, and inspect exact markers plus plausible legacy candidates. REST listings default to open Issues, so explicitly request `state=all`; exclude entries with `pull_request`. Do not limit matching to recent Issues or a fixed first page. If access, pagination, result limits, or resource constraints prevent sufficient discovery, report the limitation and stop instead of claiming no match. A verified saved association does not require an unrelated full-repository scan.

Recheck immediately before creation; this reduces races but is not atomic. The first version requires one active run per feature across chats/computers, without a lock service or exactly-once guarantee. Known simultaneous or unresolved attempts must finish or be reconciled before another create is allowed.

## New Issue content

Use a concise title and a body containing the exact marker, problem, grounded scope, acceptance criteria as an unchecked checklist, and references to available briefs/plans. A body checklist describes acceptance criteria, not Turtle plan completion. Never claim local-only artifacts are published or approved when they are not. Reusing an Issue must not rewrite it to fit this structure or add a marker, comment, or management field.

## Failure and recovery

| Outcome | Report and next action |
| --- | --- |
| Local Feature write fails before creation | Stop without a remote create. Explain the local blocker. |
| Create rejected | Report the rejection and stop; do not automatically retry or change authentication/destination. |
| Create may have succeeded, response missing | Perform read-only reconciliation using the destination and exact feature marker, verifying any returned URL. If found, reuse and continue verification; if not established, report unconfirmed and stop. Do not repeat creation through any tool. |
| Issue verified, backlog save fails or its item changed | Keep the Issue; report partial success with verified URL and the unsaved association. Recovery rereads the item, reconciles identity, and reuses that Issue. Never delete it or make another. |
| Issue readback unavailable or mismatched | Report confirmed response details and verification failure/uncertainty. Do not save an unverified new association or report full success. |
| Local association readback fails or differs | Report partial success/uncertainty and the known Issue URL; do not claim the association is saved or overwrite intervening edits. |

Before resuming after an uncertain attempt, reconcile it through fresh evidence and available prior context; absence from one search is insufficient. If uncertainty remains, stop rather than interpreting a rerun as permission to create again. Include destination, stable identity, known URL, and unresolved work in the handoff so a new chat can resume. There is no separate durable attempt ledger; do not claim cross-session exactly-once guarantees. The saved Feature marker and verified Issue URL support recovery even when a local Ticket write failed.

## GitHub operations and sources

Prefer sufficient connected GitHub tools. Otherwise use authenticated CLI/API targeting the verified repository explicitly. REST equivalents are listing `GET /repos/{owner}/{repo}/issues` with `state=all` and pagination, creation `POST /repos/{owner}/{repo}/issues` with only title/body, and readback `GET /repos/{owner}/{repo}/issues/{issue_number}`. Issue endpoints can return PRs, identifiable by `pull_request`; those are never ticket matches. Inspect observed permissions/errors rather than requesting or changing credentials as a side effect.

- [GitHub Issues REST API](https://docs.github.com/en/rest/issues/issues)
- [GitHub REST pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api)

Use structured tool/API arguments or safe temporary body-file input, never shell interpolation of ticket content. Do not mutate GitHub Projects, labels, assignees, milestones, existing Issue content/state, or repository settings.
