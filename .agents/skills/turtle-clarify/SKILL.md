---
name: turtle-clarify
description: Clarify one selected feature idea or existing requirement through repository-grounded questions and an explicitly approved feature brief. Use before backlog structuring or planning when requirements are unclear; do not use to generate ideas, design mockups, or implement code.
---

# Turtle Clarify

Turn one selected idea into clear requirements. Ask one question at a time, preserve the user's decisions, and stop at a requirements handoff.

## Foundation context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.

## Read and select

- Read `AGENTS.md` (or legacy `agents.md` only when uppercase is absent) and the discovery and requirements handoff sections of `docs/system/workflow.md`; load `architecture.md` and `repo_map.md` under the foundation context rule above.
- Accept a user idea, selected IDEATE output, existing backlog item, or existing feature brief. If several targets are plausible, ask which one to clarify before writing feature-specific artifacts. Do not invent a target or run ideation automatically.
- Inspect the relevant implementation and existing requirements, terminology, and ADRs. Read `docs/system/design-workflow.md` and the matching design evidence when design work exists. Distinguish current behavior from proposed behavior and user choices from assumptions.
- Resolve a concise snake_case `feature_slug`, reusing an existing feature identity when appropriate. Inspect `docs/briefs/<feature_slug>_brief.md` before writing; reuse it for the same feature and avoid overwriting an unrelated brief. Resume from recorded decisions and open questions instead of restarting the interview.
- Before editing or approving an existing brief, validate requirements ownership using [references/artifact_formats.md](references/artifact_formats.md). Absent `requirements_owner` means legacy `turtle-clarify`; explicit `turtle-clarify` also belongs here. For `turtle-ci-cd`, recommend `$turtle-ci-cd` and stop without rewriting it, including when reached through another skill's CLARIFY fallback. Unknown, repeated/conflicting, or ambiguous ownership stops for reconciliation. Never infer ownership from CI/CD vocabulary or a feature slug, transfer ownership silently, or create a duplicate to evade it. Briefs about building the Turtle CI/CD skill remain CLARIFY-owned unless explicitly reconciled otherwise.

## Clarification conversation

1. Identify the most consequential unresolved requirement. Work in dependency order as useful: goal and users, scope and exclusions, behavior and ownership, edge cases, constraints, and observable acceptance criteria. Investigate repository facts instead of asking the user to supply them.
2. Ask exactly one focused question and wait for its answer. For meaningful choices, give concise options, tradeoffs, and an evidence-based recommendation; allow a different answer. Do not bundle several decisions into one question or present a fixed questionnaire.
3. Adapt to the answer. Challenge contradictions and hidden assumptions with concrete consequences; do not treat a recommendation or silence as agreement. Confirm ambiguous answers before recording them as decisions.
4. Update the draft brief incrementally with resolved requirements and remaining questions. Persist confirmed project terms as they resolve. Record an ADR only when the confirmed decision meets all three criteria below. Ordinary discussion stays in the conversation; the brief is a requirements summary, not a transcript.
5. Continue until no blocking requirements ambiguity remains. If the user pauses, preserve the draft and open questions, report where to resume, and stop. An approved brief needing no changes may be returned with its existing approval intact.

## Owned artifacts

Read [references/artifact_formats.md](references/artifact_formats.md) before creating or updating these artifacts.

| Artifact | Purpose and write boundary |
| --- | --- |
| `docs/briefs/<feature_slug>_brief.md` | CLARIFY-owned durable requirements handoff, subject to the ownership check above. Capture goal, users, scope, exclusions, behavior, acceptance criteria, constraints, open questions, and relevant links. Default to `draft`. |
| Root `glossary.md` | Confirmed project-specific terms and definitions, written when resolved. Reuse an established glossary path/casing instead of creating a second glossary. |
| `docs/adr/NNNN_<decision_slug>.md` | Confirmed architectural decisions that are costly to reverse, surprising without context, **and** involve a real tradeoff. All three are required. Reuse existing ADR conventions and equivalent records; do not create an ADR for every answer. |

Create only needed directories and files. Preserve valid existing content. Confirm conflicting definitions or decisions with the user rather than silently replacing them. Glossary and ADR entries can be confirmed while the brief remains draft; they do not imply approval of the whole feature.

## Requirements approval

- Present the consolidated brief, including scope, acceptance criteria, constraints, and any nonblocking questions explicitly deferred by the user. Ask for explicit approval of those requirements.
- Set `status: approved` only after explicit user agreement to that version. Record the approval date and a concise approval note. Do not infer approval from interview completion or approval of individual answers.
- If an approved brief changes materially, reset it to `draft`, clear its current approval metadata, and seek renewed approval. Editorial changes that preserve requirements do not invalidate approval.
- Do not approve while blocking requirements questions remain. If the brief and approved design conflict, surface the conflict and require reconciliation through their owning skills; requirements approval cannot replace design approval.

## Output and stop

Return the brief path and status, a concise requirements summary, any glossary/ADR paths changed, and unresolved questions. For an approved brief, recommend `$turtle-backlog` to create or reuse a linked item; recommend the design workflow when exploration is needed. If the matching backlog item is already linked and ready, `$turtle-plan` may be the next route subject to its gates. Recommend only; do not invoke the next skill automatically.

Do not write backlog items, implementation plans, design approval/controller state, production code, tickets, or final feature records. Do not mark backlog or plan checkboxes complete. Requirements approval authorizes only the requirements handoff; design and implementation gates remain separate.
