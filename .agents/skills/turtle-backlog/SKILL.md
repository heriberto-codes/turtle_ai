---
name: turtle-backlog
description: Use this when converting IDEATE output, an approved Turtle requirements brief, or an explicitly approved Turtle design into a structured backlog, or when updating docs/backlog.md with new items. Do not use for planning, implementation, debugging, or testing.
---

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- architecture.md
- repo_map.md

## When to use
Use after IDEATE to convert ideas into a persistent backlog, after CLARIFY, CI/CD setup, or design approval to persist the approved feature, or when updating the backlog with new items.

## Inputs required
- IDEATE output, an approved `docs/briefs/<feature_slug>_brief.md`, or `docs/design/<feature_slug>/approved-design.md`
- existing `docs/backlog.md` if present

At least one feature source must exist. When an approved design is the source, require it to state that the design is approved for planning, read it, and use its approved goal and scope without introducing unapproved design work. If its approval is missing or ambiguous, stop and route the feature to `$turtle-design-checkpoint`.

Also read `docs/system/design-workflow.md` when an approved design is the feature source.

## Requirements brief handoff

Inspect supplied briefs, brief links on the matching item, and an existing `docs/briefs/<feature_slug>_brief.md` when the feature identity is known. Resolve an ambiguous association before writing. Read the requirements handoff section of `docs/system/workflow.md` when a brief is associated. Validate optional `requirements_owner`: absent means legacy `turtle-clarify`; supported explicit owners are `turtle-clarify` and `turtle-ci-cd`. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation; do not infer it from subject matter or rewrite metadata.

Require explicit approval of the consolidated requirements, status `approved`, and no blocking questions or unverified critical assumptions. A missing, draft, incomplete, or ambiguously approved brief stops this handoff. Route incomplete requirements or material revisions to the resolved owner (`$turtle-clarify` or `$turtle-ci-cd`); if the brief/owner is unavailable, report that blocker and resolve it before routing. Do not infer requirements or fall back to ideation/design to bypass an associated brief. A material revision needs renewed approval by its owner before handoff; BACKLOG never edits the brief.

Use the brief's approved goal and scope. Compare the feature slug, meaning, and existing item wording before appending; reuse an equivalent item with its exact checkbox text and status. Beneath the item, add or preserve a relative Markdown brief link, for example `  - Brief: [Approved requirements](briefs/classroom_membership_brief.md)`. Keep the checkbox title concise and preserve other metadata. If an existing link points to a different brief, resolve the feature identity before replacing it.

For a brief-based handoff, preserve the brief's recorded snake_case `feature_slug` as the feature identity; do not regenerate it from the verb-first backlog title. Reconcile it with the brief filename, any supplied slug, and known existing design/plan identity before writing or checking design approval. Missing, invalid, or conflicting identity stops the handoff without renaming artifacts. Return the reconciled slug alongside the exact item and brief path so downstream planning uses the same identity.

Requirements approval does not approve design. When matching design work exists, require its explicit approval evidence under `docs/system/design-workflow.md` before this handoff. Surface brief/design conflicts and stop for reconciliation through the owning skills. Return the exact backlog item and brief path; do not invoke planning automatically.

## Existing ticket metadata

When creating or reusing an item, inspect saved `Feature:` identity and `Ticket:` association metadata. Preserve both on an existing item, including when its title differs from the feature slug. Reconcile Feature identity with an associated brief, supplied slug, and known plan/design identities before writing; conflicts stop the handoff instead of silently replacing metadata. Without a brief, a saved Feature identity remains stable and must not be regenerated from the title. Resolve any collision or ambiguous association before adding an item.

`turtle-tickets` owns establishing or repairing Feature/Ticket associations; BACKLOG does not create GitHub Issues, invent ticket links, or change existing associations. Ticket metadata is optional and does not replace requirements or design approval. Return an existing Feature identity and Ticket link when present alongside the exact item and brief path; recommend TICKETS separately when requested, never invoke it automatically.

## Output expected
- updated `docs/backlog.md`
- markdown task list
- grouped sections
- preserved status on existing items
- only new items appended when needed

## Before writing
- check if docs/backlog.md exists
- if it exists, read it and preserve its structure while extending it incrementally
- prefer editing existing sections over creating new ones; avoid duplication
- if it does not exist, create it (and create docs/ if missing)

## Rules
- this phase is for organizing ideas into a backlog; do NOT plan implementation details
- do NOT invent features or items not present in IDEATE output, an approved brief, an approved design, or the existing backlog
- preserve status of existing items; never flip [x] to [ ]
- avoid duplicates; merge with existing items when equivalent
- when the source is an approved design, normalize and compare the proposed item against existing feature wording and the feature slug; reuse an equivalent item instead of appending a duplicate
- keep items concise and actionable (one line each)
- use snake_case wording for file-like references when applicable
- treat approved requirements, approved design content, code, and the existing backlog as source of truth over assumptions; surface conflicts rather than silently resolving them

Convert the feature source into a structured product backlog.
- base all items on the supplied feature source and the existing backlog; do not introduce new scope

## Backlog Structure
Group items into:
- Features
- Architecture Improvements
- Client Improvements

## Formatting
Formatting rules

Use markdown task list format for every item:

- [ ] Not started
- [x] Completed

- keep descriptions short, verb-first (e.g., "add search filter", "refactor auth service")

Preserve the status of existing items when updating the backlog.

If an item already exists in docs/backlog.md:
- keep its existing status
- do not duplicate it
- return the exact existing item so a controller can pass it to `$turtle-plan`

If the item is new:
- add it as unchecked (- [ ])

Optional:
- Within each section, list the most practical / highest-leverage items first

## Output
Output the backlog as markdown.

Save to docs/backlog.md.
If docs/backlog.md does not exist, create it.
If docs/ does not exist, create it.

Do not remove completed items.
Do not change checked items back to unchecked.
Only append new items if they do not already exist.

## Notes
- prioritize highest-leverage items near the top of each section
- call out any assumptions explicitly if the feature source is ambiguous
- design approval authorizes backlog creation only; do not create a plan or modify production code
- requirements approval authorizes this brief handoff only; do not create a plan, complete backlog items, or modify production code
