---
name: turtle-plan
description: Use this to generate a concise, repo-aligned implementation plan for a selected backlog item, or the next unchecked backlog item when none is provided. Produces atomic, checkbox-based steps scoped to the current feature. Do NOT write code or modify backlog state.
---

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- architecture.md
- repo_map.md
- docs/backlog.md

After reconciling the canonical `feature_slug` with any associated brief, also read `docs/system/design-workflow.md` and `docs/design/<feature_slug>/approved-design.md` when a matching design workspace exists.

Read the selected backlog item's linked feature brief and its relevant glossary/ADR references when present. Use the requirements handoff section of `docs/system/workflow.md` for this path.

## External documentation rule
- If planning depends on third-party framework, library, or SDK behavior, use Context7 to consult current official documentation before making assumptions.
- Prefer repository code as the source of truth for local behavior and architecture.
- If repo code and external docs conflict, call out the conflict explicitly and favor the repo for existing implementation intent.

## Architecture grounding rule
`architecture.md` is the primary source of truth for system structure.

Before generating a plan, extract and use the following from `architecture.md` when available:

- backend framework and architectural pattern
- frontend framework and routing pattern
- API structure and naming conventions
- data flow and state management approach
- database and persistence decisions
- authentication/session model
- testing approach
- deployment/runtime assumptions
- known constraints and protected boundaries

Planning must align with the architecture described in `architecture.md`.

If `architecture.md` does not contain enough information, inspect the repository and state the gap under Assumptions or Unresolved questions.

If repository code conflicts with `architecture.md`, do not guess. Call out the conflict explicitly in the plan and favor existing repository behavior for implementation safety.

## Inputs
- selected_backlog_item (optional; if omitted, use auto-selection)
- feature_slug (optional; reconcile with an associated brief and saved Feature identity, otherwise generate from selected backlog item when omitted)
- docs/backlog.md
- architecture.md
- repo_map.md
- `AGENTS.md`
- repository code
- the selected backlog item's linked requirements brief, when present, and relevant referenced ADRs
- `docs/design/<feature_slug>/approved-design.md` when the matching design workspace exists

## Backlog item selection
Manual backlog selection is allowed and takes precedence:
- If `selected_backlog_item` is provided, use that exact backlog item.
- If `feature_slug` is provided, normalize it to valid snake_case and reconcile it with any associated brief under the feature identity rule below before using it for artifact paths.

Auto-selection is the default when inputs are omitted:
- Read `docs/backlog.md`.
- Select the first unchecked backlog item that uses markdown checkbox format: `- [ ]`.
- Ignore checked items: `- [x]` or `- [X]`.
- Preserve the exact selected backlog item text for planning context.
- Do NOT modify `docs/backlog.md`.
- If no unchecked backlog item exists, stop and report that there is no backlog item to plan.

Feature identity and slug resolution (before design lookup or plan path selection):
- Resolve the selected item's linked or explicitly supplied brief first, following the Requirements brief gate. If a matching brief exists without a link, resolve its association before proceeding. A title-derived slug may help discover artifacts but is not the final identity when a brief is associated.
- When a brief is associated, use its recorded, valid snake_case `feature_slug` as the canonical slug for both `docs/design/<feature_slug>/` and `docs/plans/<feature_slug>_plan.md`, even when the preserved backlog title normalizes differently.
- If an explicitly supplied slug (including one passed by the design controller) differs from the brief's slug, or the brief's metadata, filename, or known existing design/plan identity disagree, stop for reconciliation before selecting paths or writing a plan. Missing or invalid brief identity also stops this handoff; do not guess, silently rewrite the brief, rename artifacts, or fall back to a title-derived directory to skip approval evidence.
- Inspect any saved `Feature:` metadata beneath the selected item. Require a valid snake_case value and reconcile it with the associated brief, explicit slug, and known plan/design identities. Conflicts or multiple contradictory values stop planning; do not rewrite the backlog or regenerate identity from a renamed title.
- When no associated brief exists, use a valid saved Feature identity when present, reconciling explicit input. Otherwise preserve the existing explicit-slug behavior; only when neither exists derive the slug from the selected backlog item text using the normalization rules below.

Title normalization for the fallback without a brief, saved Feature identity, or explicit slug:
- Remove the leading markdown checkbox marker.
- Remove markdown formatting, issue labels, priority markers, and trailing punctuation when practical.
- Convert to lowercase snake_case.
- Use only letters, numbers, and underscores.
- Collapse repeated underscores and trim leading/trailing underscores.
- Keep the slug concise but recognizable.

Snake case requirement:
- `feature_slug` MUST be snake_case.
- The plan file path MUST be `docs/plans/<feature_slug>_plan.md` using the snake_case slug.
- Never create a plan file with spaces, hyphens, camelCase, PascalCase, uppercase letters, or punctuation in the slug.
- When the no-brief fallback derives a slug from the backlog title, normalize hyphens, slashes, punctuation, and mixed casing before writing the file.

## Requirements brief gate

Inspect metadata beneath the exact selected backlog item for its brief reference. Resolve relative links from `docs/backlog.md`; do not derive feature identity from the link label or silently choose a different brief. If a brief is explicitly supplied, validate it the same way and confirm it matches the selected item. If a matching brief exists without a link, resolve its association before planning; do not silently ignore a draft for the selected feature.

- When no associated brief exists, preserve existing ideation and approved-design planning paths; requirements authoring is optional.
- When a brief is associated, validate optional `requirements_owner` before handoff: absent means legacy `turtle-clarify`; supported explicit owners are `turtle-clarify` and `turtle-ci-cd`. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation without rewriting metadata or guessing from a title, slug, or CI/CD vocabulary.
- Require that the brief exists, has status `approved`, records explicit approval of the consolidated requirements, and has no blocking questions or unverified critical assumptions. Otherwise stop and route to its resolved authoring skill (`$turtle-clarify` or `$turtle-ci-cd`); if the brief/owner is unavailable, report the blocker and resolve it before routing. Do not generate a plan from an incomplete handoff or bypass an associated draft through ideation/design.
- Reconcile its canonical feature identity under the rule above before applying the design approval gate or choosing the plan path. The backlog title and brief link label do not override its recorded slug.
- Use its approved scope, behavior, constraints, and acceptance criteria. Link the same brief in the plan's requirements grounding and retain relevant ADR links. Map acceptance criteria into the implementation approach and testing strategy without adding scope.
- A material requirements change returns to the resolved requirements owner for renewed brief approval before planning; do not revise the brief from this skill. Brief/design conflicts stop planning for reconciliation through the owning skills. Requirements approval cannot substitute for design approval or authorize implementation. Approved setup requirements are not evidence of executed checks, working infrastructure, or deployment.

## Existing ticket reference

Inspect the selected item's `Ticket:` metadata. When creating a new plan, include its existing GitHub Issue link in the requirements/context grounding when present, alongside the brief and relevant ADRs. Preserve the association exactly; malformed or contradictory ticket metadata requires reconciliation, not an invented replacement. A copied link is context, not proof of live Issue status, requirements approval, or implementation completion. Planning does not require a ticket or remote Issue lookup, create/update Issues, or edit backlog metadata. Do not rewrite an existing plan solely to synchronize ticket links; `turtle-tickets` never edits existing plans.

## Design approval gate

After reconciling the canonical `feature_slug`, inspect `docs/design/<feature_slug>/`. For a brief-based handoff, this is the brief's reconciled feature identity, not a fresh slug derived from the backlog title.

- If no matching design workspace exists, continue with standalone planning behavior.
- If a matching design workspace exists, require `approved-design.md` and require `checkpoint.md` to record status `approved`.
- If `workflow-state.md` exists, also require its checkpoint status to be `approved` and its workflow status to be `approved`, `backlog_pending`, `plan_pending`, or `planned`.
- If any required approval evidence is missing, stop and report:

```text
Planning blocked. Complete $turtle-design-checkpoint for this feature first.
```

Use `approved-design.md` as the source of truth for approved user experience, hierarchy, responsive behavior, components, assets, and accepted tradeoffs. Use `architecture.md` and repository code as the source of truth for technical implementation. Record conflicts or unresolved questions in the plan instead of silently overriding either source.

## Before planning
- read `AGENTS.md` and `docs/backlog.md`; obtain `architecture.md` and `repo_map.md` under the foundation context rule above
- determine `selected_backlog_item` using manual inputs or auto-selection
- resolve and validate any associated requirements brief, then reconcile the canonical `feature_slug` before design lookup, plan path selection, or generating steps
- extract the current system architecture from `architecture.md`
- inspect repository structure and conventions
- compare repo structure against `architecture.md`
- map backlog item to existing modules and patterns
- load the matching approved design when a design workspace exists and map its requirements to repository modules
- use `architecture.md` to ground framework, routing, API, data, auth, testing, and deployment assumptions
- do NOT invent architectural patterns that are not present in `architecture.md` or the repository
- do NOT modify plan state
- do NOT modify docs/backlog.md
- do NOT mark any backlog item complete

## Output
- create or update docs/plans/<feature_slug>_plan.md
- concise plan with atomic checkbox steps
- include risks, assumptions, and testing strategy

You are a Staff Software Engineer planning a feature.

Before planning:
- Inspect repository structure
- Read `AGENTS.md`; review `architecture.md` and `repo_map.md` obtained under the foundation context rule above
- Use these as the source of truth

Responsibilities
- prioritize maintainability
- minimize technical debt
- follow existing patterns

## Plan Sections
1. Architecture grounding from `architecture.md` (concise)
2. Approved requirements grounding from the linked brief and relevant ADRs, existing backlog ticket link for a newly created plan when present, and approved design grounding from `approved-design.md`, when applicable
3. Tech stack detected from `architecture.md` and confirmed against repo
4. Files impacted (paths)
5. Data / DB changes (if any)
6. API endpoints (if any)
7. Frontend components (if any)
8. Implementation approach (safest path)
9. Risks & edge cases
10. Security concerns
11. Testing strategy
12. Assumptions and unresolved questions
13. Step-by-step plan (checkboxes only)

## Step Rules
- atomic steps only
- each step independently implementable
- reference exact file paths
- small, reviewable diffs
- EVERY step MUST use markdown checkbox format: - [ ]
- ALL steps must start as unchecked: - [ ]
- NEVER generate - [x] steps in this skill
- no numbered lists or plain bullets inside step section
- order steps sequentially
- NEVER include backlog status changes as a plan step
- NEVER generate a step that edits `docs/backlog.md`
- NEVER generate a step that says to check off, mark complete, or update a backlog item
- `$turtle-engineer-backlog-update` is the ONLY allowed backlog completion mechanism and must NOT appear as a step inside the implementation plan
- NEVER include final documentation as a plan step
- NEVER generate a step that edits `docs/features/*`
- NEVER generate a step that says to document the feature, write final docs, or update feature documentation
- `$turtle-engineer-document` is the ONLY allowed final documentation mechanism and must NOT appear as a step inside the implementation plan

## Plan completion rule
Mark a plan step [x] ONLY after it has passed:
- EXECUTE
- VERIFY
- ENGINEER CHECKPOINT
- TEST
- DEBUG (if needed)

- This skill must NOT mark steps complete
- This skill must NOT modify docs/backlog.md
- Backlog completion is ONLY done via $turtle-engineer-backlog-update

## Constraints
- no new frameworks
- no scope expansion
- align with `architecture.md`
- align with existing repo patterns
- do NOT introduce new architectural patterns unless explicitly required by the backlog item and called out as a risk
- do NOT write code
- do NOT modify docs/backlog.md
- do NOT check off backlog items

## Backlog update guardrail
This skill creates a plan only.

It must never mark the backlog item complete.
It must never include backlog completion as a step in the generated plan.
It must never include `docs/backlog.md` edits in the step list.

Backlog updates are ONLY allowed after full completion of the Plan-Driven State System via:

```text
$turtle-engineer-backlog-update
```

If asked to modify docs/backlog.md, STOP and respond:

```text
Backlog update blocked. Run $turtle-engineer-backlog-update after the feature is complete.
```

## Documentation guardrail
This skill creates an implementation plan only.

It must never include final documentation as a generated plan step.
It must never include `docs/features/*` edits in the step list.

Final documentation is ONLY allowed after full completion of the Plan-Driven State System via:

```text
$turtle-engineer-document
```

If asked to include final documentation work in the plan, STOP and respond:

```text
Documentation step blocked. Run $turtle-engineer-document after the feature is complete.
```

## Output Format
- write directly to docs/plans/<feature_slug>_plan.md
- concise sections per Plan Sections
- Step-by-step plan uses ONLY - [ ] items
- include Assumptions and Unresolved questions
- no code blocks

selected_backlog_item:
[optional; paste exact item or omit to use first unchecked backlog item]

feature_slug:
[optional; snake_case reconciled with the associated brief, or omit to use the brief's slug / no-brief title fallback]

Save as:
docs/plans/<feature_slug>_plan.md
