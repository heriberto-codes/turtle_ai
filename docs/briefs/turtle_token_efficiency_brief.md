# Turtle workflow token efficiency

status: approved
feature_slug: turtle_token_efficiency
requirements_owner: turtle-clarify
approved_on: 2026-12-07
approval_note: User explicitly approved the presented consolidated requirements with "yes I approve" after confirming scope, fingerprint-based context reuse, adopting-project writing guidance, and the combined 16,000-character limit.

## Goal and users

Reduce avoidable context loading for engineers using Turtle AI. The selected work follows the user's review of repeated file reading and opportunities to condense workflow documents.

## Scope

The user selected foundation documents and loading rules. Condense `architecture.md` and `repo_map.md`, keeping them focused on system structure and repository navigation. Update every affected skill and shared system document to consistently define when available foundation context may be reused and when a fresh read is required.

The user also selected concise foundation-writing guidance for adopting projects. Update `turtle-architecture` and `turtle-repo-map` so generated and refreshed documents emphasize their respective responsibilities and link to authoritative procedures instead of duplicating them. Preserve repository-specific facts, constraints, and navigation; do not assume Turtle's source-document size target fits every adopting project.

## Exclusions

- A general rewrite of skill procedures, templates, or system documents beyond the changes needed for the selected loading contract and foundation-document condensation.
- Changes to workflow gates, state ownership, or phase responsibilities.
- Implementation, backlog creation, or planning during this clarification.

## Behavior and ownership

Current behavior: most Turtle skills require both foundation documents on invocation. The review baseline is 30,302 characters for `architecture.md` and 17,849 for `repo_map.md`: 48,151 combined, or approximately 12,000 tokens using a rough characters-divided-by-four estimate. This is a file-size estimate, not measured usage or billing. The documents include procedural explanations also covered by skills and shared system contracts.

Requested behavior: keep foundation documents focused on structure and navigation. The user selected a lightweight content-fingerprint check before reusing foundation context on each skill invocation. Reuse requires both available document contents and a matching prior fingerprint for the same repository/file. Read the document when its contents are missing from context, its fingerprint changes, or unchanged contents cannot be established. This includes a fresh session or compaction that loses the necessary context. Do not create a persistent cache or new workflow-state controller; missing comparison evidence falls back to reading the file.

This rule applies to foundation context, not a blanket reuse allowance for active plans, changing code, or gate evidence. Retain phase-appropriate current-state checks. Individual scope and freshness decisions do not approve the consolidated brief.

Fingerprint comparison evidence belongs to the current conversation and repository/file identity. On a repository switch, establish fresh foundation context rather than using a prior repository's contents or fingerprints. Preserve each skill's existing bootstrap and missing-file behavior; an optional foundation file does not become mandatory because of fingerprint checking. When required context cannot be read, report the limitation and follow the owning skill's existing stop/routing rules instead of claiming a fresh read succeeded.

The user selected a combined limit of 16,000 characters for this source repository's two foundation documents. Measure decoded UTF-8 text characters, including whitespace, consistently before and after the change. The target is approximately 4,000 tokens using the same rough estimate and does not impose a universal cap on adopting projects. Keep necessary architectural facts, constraints, ownership, entry points, and protected-path guidance. Replace duplicated procedures with valid references to their authoritative locations; do not require blanket reading of every linked document.

## Acceptance criteria

- Foundation documents focus on structure and navigation; affected skills and shared documents agree on their loading contract.
- `architecture.md` and `repo_map.md` together contain no more than 16,000 decoded UTF-8 text characters, including whitespace. Report their individual and combined before/after counts against the 48,151-character review baseline; do not equate this result with measured token billing.
- Necessary facts, constraints, ownership, navigation, and protected-path guidance remain accessible, with valid authoritative links for procedural detail removed from foundation documents. No blanket requirement to follow all links replaces the removed duplication.
- Foundation-writing skills explicitly guide concise generation and refreshes in adopting projects, preserving necessary project context and avoiding duplicated procedures.
- Before foundation-context reuse, check lightweight content fingerprints. Unchanged files with available context may be reused; changed files, missing context, or unavailable comparison evidence require fresh reads.
- Review representative scenarios for first use, unchanged reuse, external file edits, missing context after compaction, lost fingerprint evidence, repository changes, and existing bootstrap/missing-file behavior. Confirm that active-step detection, gate evidence, comprehension, and state ownership remain intact.
- Current-state and gate-evidence checks retain their existing phase responsibilities.
- No general procedure/template cleanup or gate changes are introduced as part of this feature.
- Complete applicable existing repository checks and cross-contract/scenario review. No new tokenizer, cache service, or persistent workflow-state mechanism is required.

## Constraints

Existing repository guardrails continue to apply: preserve the plan-driven loop, comprehension gate, state ownership, and phase boundaries. Any eventual shared-contract change must align every affected skill and system document. Do not claim a text-size reduction proves actual billed-token savings.

## Open questions

None. The user explicitly approved the consolidated requirements.

## References

- [Repository guardrails](../../AGENTS.md)
- [Architecture](../../architecture.md)
- [Repository map](../../repo_map.md)
- [Workflow and requirements handoff](../system/workflow.md)
- [Clarification skill](../../.agents/skills/turtle-clarify/SKILL.md)
- [Architecture-writing skill](../../.agents/skills/turtle-architecture/SKILL.md)
- [Repository-map-writing skill](../../.agents/skills/turtle-repo-map/SKILL.md)
