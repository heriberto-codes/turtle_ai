# Turtle Token Efficiency Plan

feature_slug: turtle_token_efficiency

## Architecture grounding

Turtle is a Markdown workflow protocol implemented by 28 Codex skills and four shared system documents. Foundation context lives in `architecture.md` and `repo_map.md`; skill procedures and shared workflow contracts remain authoritative. It has no application backend/frontend, routing, API, database, authentication service, or deployment runtime. Durable design and implementation state remain in their existing Markdown artifacts with their existing single writers and comprehension gate.

Repository inspection confirms the described maintenance infrastructure: Python 3.13 validators under `scripts/ci/`, standard-library regressions under `tests/ci/`, and `.github/workflows/repository_ci.yml`. The foundation documents repeat procedures already covered by skills/system contracts. Existing catalog validation depends on their section names and roster formats; preserve those interfaces. No implementation conflict affects this feature. Foundation prose still describes CI rollout as pending while the older CI plan is complete; this work does not establish remote enforcement status or reopen rollout.

## Approved requirements grounding

Selected backlog item: **reduce Turtle foundation document size and repeated context loading**.

Authority: [approved brief](../briefs/turtle_token_efficiency_brief.md), owned by `turtle-clarify`, explicitly approved on 2026-12-07. The brief filename, recorded slug, and requested identity agree. There is no Feature/Ticket metadata, referenced ADR, or matching design workspace; no design approval gate applies. The existing [feature identity definition](../../glossary.md#feature-identity-feature_slug) remains applicable.

| Approved criteria | Implementation and evidence |
| --- | --- |
| Focused foundation documents, preserved facts and navigation | Condense structure/navigation, retain ownership and protected boundaries, and replace procedural duplication with valid authoritative links. Keep linked detail available without requiring every link to be read. |
| Combined maximum of 16,000 characters | Measure decoded UTF-8 characters including whitespace; report each file and total against the confirmed 30,302 + 17,849 = 48,151 baseline. Retain the cap after both steps. This is text size, not measured billing. |
| Concise adopting-project generation/refresh | Update both foundation-writing skills to use relevant structural/navigation sections and preserve project facts rather than copy procedures or impose Turtle's numerical cap universally. |
| Fingerprint-based reuse and safe fallback | Align all 28 skills and affected shared documents on conversation-local comparison evidence tied to repository/file identity and available contents. Fresh reads cover changed files, missing context, and missing comparison evidence. |
| Preserved gates, bootstrap, and phase responsibilities | Review the scenario matrix below and every affected contract; keep current plans, code, approval/gate evidence, and remote-state checks outside the reuse allowance. |
| Existing checks and bounded scope | Run existing validators and regressions plus cross-contract review. Add no tokenizer, persistent cache/controller, dependency, or general procedure cleanup. |

## Tech stack

Retain Markdown contracts and existing maintenance tooling. Use an available standard-library SHA-256 calculation for lightweight file-content fingerprints, emitting only identity/digest evidence during unchanged reuse. No new library, framework, cache file, or installed helper is needed. Planning relies on repository contracts rather than new third-party behavior; no external documentation dependency is introduced.

## Files impacted

- `architecture.md`, `repo_map.md`: concise foundation context and subsequent loading-contract alignment.
- `docs/system/rules.md`: authoritative shared foundation-context reuse rule.
- `docs/system/workflow.md`, `docs/system/state.md`, `docs/system/design-workflow.md`: scoped references and consistent boundaries; no state schema changes.
- Every skill contract below: required-context wording and conflicting repeat-read instructions only. The two foundation-writing skills additionally receive concise generation/refresh guidance.

| Phase | Exact skill paths |
| --- | --- |
| Foundation | `.agents/skills/turtle-agents/SKILL.md`, `.agents/skills/turtle-architecture/SKILL.md`, `.agents/skills/turtle-repo-map/SKILL.md` |
| Discovery | `.agents/skills/turtle-analyze/SKILL.md`, `.agents/skills/turtle-ideate/SKILL.md`, `.agents/skills/turtle-clarify/SKILL.md`, `.agents/skills/turtle-ci-cd/SKILL.md`, `.agents/skills/turtle-backlog/SKILL.md`, `.agents/skills/turtle-tickets/SKILL.md` |
| Design | `.agents/skills/turtle-design-next/SKILL.md`, `.agents/skills/turtle-design-audit/SKILL.md`, `.agents/skills/turtle-design-mockup/SKILL.md`, `.agents/skills/turtle-design-checkpoint/SKILL.md` |
| Planning | `.agents/skills/turtle-plan/SKILL.md` |
| Implementation | `.agents/skills/turtle-engineer-execute/SKILL.md`, `.agents/skills/turtle-engineer-verify/SKILL.md`, `.agents/skills/turtle-engineer-checkpoint/SKILL.md`, `.agents/skills/turtle-engineer-test/SKILL.md`, `.agents/skills/turtle-engineer-debug/SKILL.md`, `.agents/skills/turtle-engineer-plan-step-update/SKILL.md` |
| Hardening | `.agents/skills/turtle-engineer-security/SKILL.md`, `.agents/skills/turtle-engineer-performance/SKILL.md` |
| Finalization | `.agents/skills/turtle-engineer-backlog-update/SKILL.md`, `.agents/skills/turtle-engineer-document/SKILL.md`, `.agents/skills/turtle-engineer-add/SKILL.md`, `.agents/skills/turtle-engineer-commit/SKILL.md`, `.agents/skills/turtle-engineer-push/SKILL.md`, `.agents/skills/turtle-engineer-pull-request/SKILL.md` |

`AGENTS.md`, the approved brief, maintenance scripts/tests, README, public guides, releases, and skill reference templates require no implementation edits. Inspect their links/contracts for compatibility; retain existing headings/anchors instead of broadening scope to change validators or public documentation.

## Data / DB changes

None. Fingerprints are temporary conversation evidence, not persisted workflow state or a cache registry.

## API endpoints

None.

## Frontend components

None.

## Implementation approach

First condense the two documents and align their writing guidance. Keep architecture focused on components, interactions, ownership, constraints, and maintenance dependencies; keep the map focused on actual paths, entry points, generated-artifact locations, and protected paths. Preserve the `Architectural Layers`, `Repository Structure`, and `Workflow Components` sections in architecture, `Top-Level` and `Skill Contracts` in the map, required numeric claims, and validator-recognized roster syntax. Preserve inbound anchors, including `Known Risks`. Necessary facts removed from prose must remain accessible at an authoritative linked location; retain a compact local statement if no such location exists. Do not change the current loading semantics in this step.

Then introduce the complete shared reuse rule in `docs/system/rules.md` and coordinate every affected skill, system document, and foundation description in one change. Replace unconditional foundation reread wording with required-context wording qualified by the shared rule, including repeated EXECUTE/PLAN/fix-mode instructions. Each skill should point to the targeted rule and make its applicability clear without requiring a blanket read of all system documents.

The rule applies only to `architecture.md` and `repo_map.md`. On each skill invocation, check content fingerprints before reuse; reuse requires available contents and matching prior comparison evidence for the same repository and file. Bind the digest to contents actually read, and account for edits between checking and reading rather than certifying unrelated versions. Changed or unstable files, fresh sessions, lost contents after compaction, absent digest evidence, or repository switches require fresh context. If checking fails, attempt a fresh read; if required context cannot be obtained, report the limitation and follow the skill's existing stop/routing rule. Preserve optional/missing-file bootstrap behavior. After editing a foundation file, establish matching context/evidence before later reuse.

Do not extend this allowance to `AGENTS.md`, skill procedures, shared system documents themselves, active plans, changing code, gate evidence, design approvals, briefs, Git state, or remote checks. Preserve each phase's existing inspection and freshness requirements. Reference detail only when needed by the current phase; no persistent mechanism or new gate is introduced.

## Risks & edge cases

- Over-condensation can hide constraints or break anchors/catalog discovery. Check facts, ownership, local links/fragments, required section formats, and all 28 roster entries before accepting size reduction.
- A digest alone cannot recover missing document contents or prove engineer comprehension. Missing context/evidence always falls back to a read; metadata timestamps alone do not establish unchanged content.
- Broad skill edits could accidentally relax active-step or approval checks. Limit them to foundation loading and review remaining repeated instructions for contradictions without rewriting unrelated procedures.
- Coordination across all skills is larger than an ordinary diff but is one indivisible shared-contract change under `AGENTS.md`. Do not split adoption into inconsistent skill subsets.
- The initial condensation should leave room below 16,000 characters for the later contract references. Actual token costs and platform caching are not measured by this feature.

## Security concerns

Hash only the two designated foundation files; do not inspect or output secrets, `.env` contents, or unrelated private paths. Repository/file identity prevents cross-repository reuse. Preserve instruction hierarchy, protected paths, and named artifact writers. Fingerprints are freshness evidence, not authorization or tamper-proof approval.

## Testing strategy

Each step passes separate EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE invocations, with DEBUG only when needed. Keep it unchecked throughout those gates. TEST reviews requirement-grounded coverage; the existing static validators plus scenario review are appropriate for these Markdown changes. Do not add tests that merely assert exact instructional wording or introduce new tooling.

Measure decoded UTF-8 text directly, including newlines and whitespace, before/after each step. Report architecture, map, and combined counts against the original baseline and assert the final total is at most 16,000. Review retained facts and references rather than using size alone as correctness evidence.

Run `.venv_ci/bin/python scripts/ci/check_metadata.py`, `.venv_ci/bin/python scripts/ci/check_links.py`, `.venv_ci/bin/python scripts/ci/check_catalog.py`, and `.venv_ci/bin/python scripts/ci/check_whitespace.py`, plus the existing guarded regression runner from [repository validation guidance](../guides/repository_ci.md), which rejects failures, skips, missing required modules, and zero tests. Use `git diff --check` for the patch. Validators read working-tree contents of tracked paths; new artifacts/targets need explicit inventory coverage through supported `Repository(files=...)` inspection or the normal staging phase. Do not silently treat omitted new files as validated or stage during planning/EXECUTE just for coverage.

| Scenario review | Expected result |
| --- | --- |
| First use/fresh session | Read required foundation context and establish matching fingerprints. |
| Same repository, available contents, unchanged fingerprints | Reuse contents without emitting the full files again. |
| External edit or edit during fingerprint/read | Detect mismatch/instability and obtain matching fresh contents/evidence before reuse. |
| Compaction loses contents; digest survives | Read again; the digest is insufficient. |
| Contents survive; prior digest evidence is lost | Read again and establish matching evidence. |
| Repository switches, even with same filenames/digests | Establish fresh context for the new repository. |
| Optional/missing bootstrap inputs | AGENTS can run first; architecture can precede the map; map still requires AGENTS and architecture. |
| Fingerprint failure or unreadable required document | Fall back to reading; report/route if required context remains unavailable. |
| Foundation-writing skill changes its output | Later reuse requires evidence matching the edited version. |
| Implementation/design/finalization invocation | Current-step detection, current artifacts and code, gate/approval evidence, comprehension, and single-writer ownership retain existing checks. |

For the writing guidance, review both new-project generation and refresh of existing documents: relevant project facts survive, unsupported components are not invented, authoritative procedures are linked, and adopting projects receive no universal 16,000-character cap. Cross-check all 28 skills and all four system documents against the shared rule; distinguish this review from executed validator evidence.

## Assumptions and unresolved questions

No blocking requirements questions remain. SHA-256 and a targeted shared-rule reference are implementation choices within the approved fingerprint contract. No cached-context optimization is active until the second step is implemented. Existing CI rollout prose does not establish current hosted status; external rollout, release publication, branching, and Git finalization are outside this plan.

## Step-by-step plan

- [x] Condense `architecture.md` and `repo_map.md` to at most 16,000 combined decoded UTF-8 characters, preserving necessary structural facts, ownership, protected paths, inbound anchors, and catalog-required sections/roster syntax; replace duplicated procedures with valid authoritative references, and update `.agents/skills/turtle-architecture/SKILL.md` and `.agents/skills/turtle-repo-map/SKILL.md` with concise generation/refresh guidance for adopting projects while preserving existing loading semantics and bootstrap behavior.
- [x] Add the foundation fingerprint/reuse contract in `docs/system/rules.md` and align `docs/system/workflow.md`, `docs/system/state.md`, `docs/system/design-workflow.md`, `architecture.md`, `repo_map.md`, and all 28 exact skill paths listed under Files impacted in one coordinated change; qualify every conflicting foundation read instruction with the same repository/file/context/fingerprint and fresh-read fallback rules, retain optional bootstrap and all dynamic-state/gate checks, and keep the foundation documents within the combined 16,000-character limit.
