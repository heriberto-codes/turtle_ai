# Turtle CI/CD Setup Skill

## Summary

- Added `turtle-ci-cd` and its setup reference for repository-grounded CI/CD assessment in Discovery. It guides platform, hosting, and release choices into an explicitly approved requirements brief before a separate BACKLOG handoff.
- Aligned CLARIFY, BACKLOG, PLAN, all four shared system documents, architecture, navigation, and public guidance with the new requirements owner and its boundaries.

## Architecture Impact

- Working source now contains 28 Markdown skill contracts. The existing brief is the setup specification; no additional specification, registry, controller, runtime, or dependency was introduced.
- Added optional `requirements_owner` metadata shared by CLARIFY and CI/CD. New CI/CD briefs identify their owner explicitly; unmarked legacy briefs remain CLARIFY-owned. Consumers validate ownership and route revisions accordingly.
- Preserved independent design approval, the implementation loop, sole plan-checkbox ownership, and existing ticket contracts. Ticket skill files were unchanged.

## Decisions

- Assess one repository-wide or application/service scope, resolving ambiguous targets before writing. Resume the same brief and identity while preserving valid decisions; reconcile unknown or conflicting ownership instead of transferring or duplicating briefs.
- Permit safe, read-only repository inspection while excluding project checks, builds, installations, operational commands, and secret retrieval. Documented commands establish configuration evidence, not passing validation.
- Respect existing CI and hosting. Recommend GitHub Actions for GitHub repositories without CI, subject to confirmation; disclose limits for other providers. Resolve missing applicable hosting separately through project needs, budget, constraints, and a confirmed choice.
- Recommend automatic checks and a deliberate developer production release after required checks. Automatic production deployment needs explicit selection. Provider advice requires current official documentation and relevant capability evidence; manual triggers and reviewer approval remain distinct mechanisms.
- Cover applicable commands, artifacts, environments, credential names/purposes and permissions without values, costs, prerequisites, health verification, recovery limits, and observable acceptance criteria. Explain non-applicable areas and retain critical unknowns as draft blockers.
- Require explicit approval of the consolidated brief; material changes reset approval. The skill writes only its authorized brief, recommends a separate BACKLOG invocation after approval, and stops. Approval does not establish executed checks, working infrastructure, or deployment.

## Test Impact

- Both [plan steps](../plans/turtle_ci_cd_plan.md) completed EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE. Step 1 required a scoped EXECUTE correction after VERIFY identified ambiguous inspection permissions; subsequent validation passed. DEBUG was unnecessary. The matching [backlog item](../backlog.md) is checked against the [approved brief](../briefs/turtle_ci_cd_brief.md).
- Executed static checks passed: YAML metadata validation for the new skill and three affected consumer skills, local references and fragments, final-newline/trailing-whitespace checks, and diff whitespace checks. The standard Python metadata validator could not start because PyYAML was unavailable; equivalent Ruby YAML validation passed.
- Step 1 reference checks covered 18 local links and 5 fragments. Step 2 documentation checks covered 66 local references and 36 fragments. Source/tag inspection confirmed 28 working-source skills versus 27 in v2.2.0; published installation blocks and excluded ticket, release, and asset paths were preserved.
- Manual contract walkthroughs passed for target selection, provider/hosting choices, release defaults, missing evidence, CI-only scope, resumption, legacy/conflicting ownership, approval resets, consumer handoffs, and write/operation boundaries. These inspected instructions rather than executing live provider workflows.
- No permanent tests or test framework were added; TEST Mode B was unnecessary. Security and performance reviews found no concrete findings. No runtime benchmarks were run.

## Deployment Notes

- Adopt the new skill together with the affected consumer skills and shared contracts from the same source revision. Copying only `turtle-ci-cd` into v2.2.0 is insufficient.
- The addition remains unreleased working-source behavior. Published v2.2.0 installation guidance retains its 27-skill scope, and the existing overview image is labeled as the earlier catalog. No version bump, release publication, pipeline configuration, or deployment was performed.

## Follow-ups / Accepted Risks

- Validation establishes Markdown and contract consistency, not reliable future agent compliance or live account/provider behavior. Installations, hosting, pipelines, deployments, and recovery were not exercised.
- Validation helpers remained temporary; the repository has no permanent automated contract-test suite or CI workflow. Some validation-gate evidence remains conversational. No blocking follow-ups remain for this feature.
