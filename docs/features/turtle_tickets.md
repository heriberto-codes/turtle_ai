# Turtle Tickets

## Summary

Added optional `turtle-tickets` to create or reuse one GitHub Issue for a selected existing backlog item and save its verified association. Read-only preview shows the proposal or existing match without remote mutations or repository artifact writes. Ticketing may run before planning and remains optional.

## Architecture Impact

- Added the Markdown-only [skill contract](../../.agents/skills/turtle-tickets/SKILL.md) and [identity/recovery reference](../../.agents/skills/turtle-tickets/references/ticket_contract.md), with no scripts, dependencies, or application runtime.
- TICKETS owns only the selected backlog item's stable `Feature:` identity and verified `Ticket:` link. GitHub owns Issue state; Turtle retains its two existing workflow state systems, with no ticket registry or attempt ledger.
- Updated BACKLOG to preserve associations and PLAN to reconcile saved identity and include existing ticket links in newly created plans. Updated shared workflow/state/rule contracts, architecture, repository map, README, and engineering guide together. The source catalog now contains 27 skills.

## Decisions

- Require an explicitly selected or unambiguously conversation-selected existing item; never default to the first unchecked item. A sufficiently detailed standalone item needs no brief or plan, but any associated brief, including a matching unlinked brief, must have explicit requirements approval and no blockers.
- Reconcile brief, saved Feature, supplied slug, and known artifact identities before writing. Preserve stable identity through title changes; newly created Issues carry the exact `<!-- turtle-feature: <feature_slug> -->` marker.
- Resolve and verify one GitHub destination from current-project Git configuration. Prefer sufficient connected tools, with authenticated CLI/API fallback and explicit targets. Missing capabilities or permissions stop the action without tool installation or authentication changes.
- Verify saved links or exact feature matches across open and closed Issues, excluding PRs. Without a verified saved association, require sufficiently complete paginated discovery; similar-title candidates require user confirmation, while conflicts or incomplete evidence block creation.
- Create at most once. Reconcile uncertain outcomes through read-only evidence rather than automatically retrying. Read back the remote Issue and local association before reporting full success; preserve a verified Issue and report partial success if local saving fails.
- Preserve existing Issues unchanged and retain the backlog item's title, checkbox, brief, and unrelated metadata. Project placement, labels, assignees, and milestones remain manual; no background synchronization or automatic existing-plan updates occur.
- Keep requirements, design approval, and Turtle completion independent of ticket links and Issue closure. PLAN needs neither a ticket nor a remote Issue lookup. Each skill invocation stops after its own responsibility.

## API Changes

- No Turtle API was added. The contract permits GitHub repository Issue listing, creation with title/body, and single-Issue readback through available tools. It excludes existing-Issue mutation and Project management.
- Fetched content is treated as data. Creation uses structured arguments or safe temporary body-file input rather than shell interpolation of ticket content.

## Test Impact

Both [plan steps](../plans/turtle_tickets_plan.md) completed EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. DEBUG was not needed. The matching [backlog item](../backlog.md) is checked.

- Step 1 validation passed skill-authoring checks for the new skill and changed consumers, 27 folder/frontmatter-name and catalog checks, local references and artifact-link fixtures, and whitespace checks. Thirty-eight instruction walkthroughs covered selection, requirements, identity, preview, duplicate discovery, failure recovery, and consumer handoffs.
- Step 2 validation passed 52 rendered local links and anchors across the README and engineering guide, catalog/installation counts, and whitespace checks. Optional no-ticket planning and agreement with the implemented contracts were reviewed. Published v2.0.0 release notes and the overview image were preserved.
- No permanent tests, test framework, or repository dependencies were added. Walkthroughs reviewed instruction behavior; they were not live GitHub Issue creation or end-to-end autonomous executions. Live authentication, permission failures, and adversarial remote content were not exercised.
- Security review found no actionable findings. Performance review found no blocking issues and accepted the discovery scaling cost below; no latency or request-count benchmarks were run.

## Deployment Notes

- Install the current source's 27 skill folders, including supporting references, and four shared system documents from one source revision. No application deployment or database change is required.
- Ticketing requires sufficient GitHub access and tool capabilities. Other workflows remain usable without GitHub.
- Published v2.0.0 still contains 26 skills. This feature introduces no version bump or release publication; the unchanged 26-skill overview image is identified as older in adjacent README guidance.

## Follow-ups / Accepted Risks

- One active run per feature across chats/computers is a usage constraint. A fresh pre-create recheck reduces races but provides no distributed lock or exactly-once guarantee; unresolved attempts require reconciliation.
- Without a verified saved association, complete duplicate discovery can grow with repository Issue history. Preserve the saved-link fast path and stop if resource limits prevent reliable discovery rather than weakening duplicate checks. This is an accepted, nonblocking performance cost.
- Procedural safeguards depend on agent and tool adherence. Gate evidence remains partly conversational, and no repository-owned automated contract test suite or durable attempt ledger was introduced.
