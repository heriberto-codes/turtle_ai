# Requirements-grounded Turtle Tests

## Summary

- Updated `turtle-engineer-test` to derive expected results from the active plan and available approved requirements. Coverage reviews now connect selected cases to their sources, expected results, and mistakes caught.
- Aligned DEBUG, PLAN STEP UPDATE, shared system contracts, architecture, and the Engineering Workflow guide with the revised testing and recovery rules.

## Architecture Impact

- Changed three existing Markdown skill contracts and their shared documentation. The 27-skill catalog and existing implementation loop remain intact.
- TEST coverage and validation evidence stay within the existing workflow; no controller, coverage registry, persisted TEST status schema, application runtime, or dependency was added.
- PLAN STEP UPDATE retains sole ownership of plan checkbox completion and rejects unresolved TEST blockers as well as failed or required unrun checks.

## Decisions

- Use implementation and existing tests to understand setup, execution paths, and coverage; their observed output alone cannot establish intended results. A clear plan suffices without an associated brief; an associated brief retains explicit approval and access safeguards.
- Keep Mode A read-only, with a compact six-column coverage table and explanations for significant omissions. Select minimal cases by risk, including relevant boundaries, invalid inputs, and failure states. Reuse sufficient coverage; Mode B implements only actionable Mode A scope.
- Permit requirement-correct tests that expose an implementation bug. Preserve failing expectations and route code repairs through EXECUTE and repeated validation gates. Test corrections require requirements-based justification; TEST stops before feature logic changes, including changes for testability.
- Report unspecified or conflicting expectations without guessing or automatically preferring plan over brief. Unaffected cases may proceed, but completion stays blocked pending clarification or reconciliation through the owning skills. Refresh Mode A if resolution changes coverage.
- Distinguish implemented tests from passing validation and manual walkthroughs from executed checks. DEBUG stops unclear or mixed fixes pending evidence rather than defaulting to a code change. Each invocation stops without chaining skills.

## Test Impact

- Both [plan steps](../plans/turtle_test_requirements_plan.md) completed EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. DEBUG was unnecessary. The matching [backlog item](../backlog.md) is checked; expectations came from the [approved brief](../briefs/turtle_test_requirements_brief.md).
- Manual contract walkthroughs passed for eight scenarios in each step: the age-18 boundary bug, unspecified whitespace-only usernames, conflicting password minima, optional versus blocked associated briefs, coverage reuse and Mode A prerequisites, justified test corrections, minimal coverage-table content, and completion blockers or feature-change recovery. These reviewed instructions rather than executing application tests.
- Executed checks passed: skill metadata validation for TEST, DEBUG, and PLAN STEP UPDATE; 14 local links across the operational changes and requirements artifacts; and whitespace checks. Guide checks passed for 27 local links, 17 anchors, formatting, and the six-column example.
- No permanent tests or test framework were added; Mode B was unnecessary for this Markdown-only feature. Security and performance reviews found no actionable issues. No runtime benchmarks were run.

## Deployment Notes

- Update the three affected skill contracts together with the shared system documents from the same revision; the architecture and public guide describe the coordinated change. No application deployment or database migration is required.
- No version bump or release publication was performed for this feature.

## Follow-ups / Accepted Risks

- These are procedural safeguards. Walkthroughs and Markdown checks do not establish reliable future agent compliance or mechanical enforcement; some gate evidence remains conversational.
- Validation helpers remained temporary. The repository still has no permanent automated contract-test suite or CI workflow. No blocking follow-ups remain for this feature.
