# Turtle Clarify Plan

## Architecture grounding

Turtle is a Markdown-based skill protocol. Add one optional discovery skill and update its consumers and shared documentation together so the requirements handoff has a consistent contract. Preserve the existing design controller, implementation checklist, and comprehension gate.

## Approved scope

The user approved implementing the discussed `turtle-clarify` plan. It clarifies one selected idea through repository-grounded, one-question-at-a-time discussion. Persist a draft/approved feature brief, confirmed terms, and only significant architectural decisions. Requirements approval is explicit and does not approve design or implementation.

## Files impacted

- `.agents/skills/turtle-clarify/SKILL.md` and `references/artifact_formats.md`
- `.agents/skills/turtle-backlog/SKILL.md` and `.agents/skills/turtle-plan/SKILL.md`
- `docs/system/workflow.md`, `state.md`, `rules.md`, and `design-workflow.md`
- `docs/guides/planning_workflow.md`, `README.md`, `architecture.md`, and `repo_map.md`

## Implementation approach

Use the existing skill format with no scripts, dependencies, or UI metadata. The new brief lives at `docs/briefs/<feature_slug>_brief.md`; default terminology and decision paths are `glossary.md` and `docs/adr/NNNN_<decision_slug>.md`, preserving established project conventions. A backlog item links to its approved brief, and the plan retains the brief and relevant ADR references. Existing ideation and approved-design paths remain valid.

## Risks and edge cases

Preserve existing artifacts and statuses; avoid duplicate terminology, ADRs, and backlog items. Resume from existing briefs, reset materially revised approved briefs to draft, stop handoff on draft/missing/ambiguous requirements, and reconcile conflicts with approved design. No new controller state, ticket integration, stable backlog IDs, or automatic downstream invocation. Preserve `.playwright-mcp/`.

## Security, testing, and validation

No application code, API, database, credentials, or external writes are involved. Use the skill-creator metadata validator while authoring. Follow EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE, leaving the step unchecked until every gate passes. In TEST, inspect Markdown references, skill counts, and whitespace, and walk through adaptive questioning, pause/resume, revised approval, duplicate reuse, established glossary conventions, ambiguous selection, and blocked/approved downstream handoffs. Distinguish instruction walkthroughs from observed execution; do not add a test framework or create example project artifacts in this repository.

## Assumptions and unresolved questions

The approved conversational plan is the source for this maintenance work; no new backlog entry or completion change is part of implementation. No unresolved product decisions remain. The overview image remains unchanged and is labeled as predating this skill. Commit, push, and publication are outside this request.

## Step-by-step plan

- [x] Add the `turtle-clarify` skill and artifact-format reference, connect approved briefs to `turtle-backlog` and `turtle-plan`, and update all affected shared contracts, architecture, repository map, engineering guide, and README together for the requirements handoff and 26-skill catalog, preserving existing approval gates and state ownership.
