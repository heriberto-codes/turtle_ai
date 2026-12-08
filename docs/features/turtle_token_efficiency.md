# Turtle Foundation Context Efficiency

## Summary

- Condensed `architecture.md` and `repo_map.md` while retaining structural facts, ownership, protected paths, required catalog sections, and inbound anchors. Procedural detail now links to authoritative contracts.
- Added fingerprint-based foundation context reuse across all 28 skills and four shared system documents. Updated both foundation-writing skills with concise generation and refresh guidance for adopting projects.
- Decoded UTF-8 character counts include whitespace:

| Document | Original | Completed |
| --- | --- | --- |
| `architecture.md` | 30,302 | 9,422 |
| `repo_map.md` | 17,849 | 6,254 |
| Combined | 48,151 | 15,676 |

- Reduced combined text by 67.44%, within the approved 16,000-character limit. This measures document size, not billed-token savings.

## Architecture Impact

- The [shared reuse rule](../system/rules.md#foundation-context-reuse) applies only to the two foundation documents. Existing phase responsibilities, bootstrap behavior, comprehension gate, and state ownership remain intact.
- No runtime, API, database, dependency, persistent cache, registry, or state controller was added. Plans, code, briefs, approvals, gate evidence, Git state, and remote checks retain their existing freshness requirements.

## Decisions

- Check SHA-256 fingerprints on every invocation. Reuse each file independently only when its exact contents and comparison evidence remain available for the same repository/file identity and matching current digest; emit identity/digest evidence instead of repeating the document.
- Read fresh after changed contents, lost context/evidence, or a repository switch. Hash the same byte snapshot supplied as context and recheck afterward. Fingerprint failures fall back to reading; required read failures and persistent instability follow existing stop/routing rules.
- Editing foundation output invalidates prior reuse evidence. Fingerprints provide freshness evidence, never authorization or proof of a passed gate.
- Keep adopting-project documents focused on relevant facts and authoritative references. The source repository's numerical size limit is not universal.

## Test Impact

- The [completed plan](../plans/turtle_token_efficiency_plan.md) and checked [backlog item](../backlog.md) follow the [approved brief](../briefs/turtle_token_efficiency_brief.md). Required execution, verification, comprehension, testing, and plan-update gates completed; DEBUG was unnecessary.
- Existing coverage was sufficient; no tests or test tooling changed. All 79 CI regression tests passed without failures, errors, or skips. Metadata, links, catalog, whitespace, and patch whitespace checks passed with the complete validation inventory.
- The default tracked-only link check initially omitted the untracked brief target. All four validators subsequently passed using the supported explicit inventory containing tracked paths plus the brief and plan, without staging. That result does not claim the default tracked-only command passed.
- Manual contract review covered first use, unchanged reuse, external edits/read races, compaction, lost evidence, repository switches, optional bootstrap, fingerprint/read failures, edited outputs, and preserved gates. These walkthroughs do not constitute automated agent-compliance tests.
- Security and performance reviews found no actionable issues.

## Deployment Notes

- Distribute all affected skills and shared contracts together from the same revision. No application deployment or migration is required; no version bump or release publication was performed.

## Follow-ups / Accepted Risks

- Reuse relies on agents recognizing whether exact contents and matching evidence remain in conversation. Missing evidence requires a fresh read; static checks cannot guarantee future compliance.
- Fingerprinting still reads file bytes. Actual latency, token billing, and platform-cache effects were not measured. No blocking follow-ups remain for this feature.
