# Turtle CI/CD Setup Skill

status: approved
feature_slug: turtle_ci_cd
approved_on: 2026-12-02
approval_note: User explicitly approved the consolidated requirements brief after reviewing the proposed details and its placement in Discovery.

## Goal and users

Help developers establish CI/CD through repository-grounded assessment, guided choices, and an approved setup specification. The skill is reusable across projects and intended for both the user and other developers adopting Turtle AI. Its primary job is setup, rather than operating ongoing releases.

## Scope

Confirmed requirements:

- Inspect each project's stack, existing CI, test/build commands, and deployment setup; clarify missing choices.
- Produce a setup specification rather than write pipeline configuration. Hand implementation off to Turtle's existing workflow.
- Support GitHub Actions first. Respect existing CI choices, recognize other platforms, and clearly state limits on detailed setup support rather than automatically recommend migration.
- For GitHub projects without CI, recommend GitHub Actions with reasons and obtain the developer's confirmation.
- Treat hosting as a separate project-specific choice. When no host is selected, clarify application needs, budget, and constraints, compare suitable options, and obtain the developer's choice.
- Recommend automatic checks and a deliberate developer-triggered production release by default. Automatic production deployment requires an explicit developer choice.
- Include post-deployment verification and recovery guidance, with project-specific rollback limitations.
- Own the setup discussion and explicit approval of the resulting specification using the existing requirements brief format. Recommend BACKLOG after approval and stop.
- Place the skill in Discovery, after foundation context and before backlog structuring, planning, and implementation.

Additional details approved with this brief:

- Name the skill `turtle-ci-cd`.
- Handle one selected setup scope per invocation: a repository-wide setup or one application/service. Ask which to assess when several targets are plausible.
- Cover applicable checks and triggers, builds/artifacts, deployment environments and release triggers, credential/permission requirements without values, cost constraints, health verification, recovery, prerequisites, and observable acceptance criteria. Explain non-applicable sections rather than force an application deployment model onto every repository.
- Distinguish existing evidence from recommendations. Missing tests, build commands, or infrastructure are visible gaps, not invented working capabilities or passing validation.
- Consult current official documentation when recommendations depend on provider capabilities, pricing, or plan restrictions. Preserve a draft with explicit blockers when there is insufficient evidence for a supported setup.

## Exclusions

- Pipeline/application configuration changes, test implementation, dependency installation, account/infrastructure provisioning, credential changes, workflow execution/reruns, deployments, rollback execution, PR merging, and release publication. The skill authors requirements; implementation and operational actions remain separate.
- Broad detailed setup support for every CI provider in the first version, ongoing release operation, and background monitoring.
- Changes to `turtle-tickets`. The user noted broader platform support there as a future consideration and explicitly deferred it. This note does not create a backlog item or authorize ticket-skill changes.

This clarification creates requirements only, not the proposed skill or a pipeline in this repository.

## Behavior and ownership

### Current behavior

Turtle has separate staging, commit, push, and optional GitHub PR skills. Push and PR do not merge or publish releases; PR creation does not establish passing CI. This source repository has no existing CI workflow or application deployment process.

CLARIFY currently owns requirements briefs. BACKLOG and PLAN already consume approved briefs and preserve their identities and approval gates. The specialized ownership below is proposed behavior, requiring coordinated contract changes.

### Proposed setup skill

Read the adopting project's `AGENTS.md`, `architecture.md`, `repo_map.md`, relevant source/configuration, and associated requirements. Investigate repository facts before asking the developer. Work through unresolved setup choices one focused question at a time, preserving decisions and explaining consequential tradeoffs.

Save the setup specification as `docs/briefs/<feature_slug>_brief.md`, using the existing brief sections, stable snake_case identity, and draft/approved metadata. The brief is the specification; do not introduce a competing specification file or write an implementation plan. Resume the same target's draft rather than restart or duplicate it.

The new skill owns CI/CD setup briefs authored through it; CLARIFY retains its general requirements role. Reconcile existing associated briefs and ownership before editing, without silently taking over or overwriting unrelated requirements. Consuming skills must route incomplete or materially changed setup requirements to the appropriate authoring skill rather than always assuming CLARIFY. Update all affected contracts consistently.

Present the consolidated setup specification and require explicit approval of that version. Individual choices, silence, and interview completion do not approve the whole brief. Blocking questions or unverified critical assumptions prevent approval. Material requirements revisions reset approval to draft. Approval is document metadata, not a new workflow controller or evidence of completed implementation.

After approval, return the brief path/status, feature identity, concise decisions and limitations, and recommend a separate `turtle-backlog` invocation. Preserve BACKLOG -> PLAN -> implementation gates, including any applicable design gate. Never automatically invoke the next phase or edit backlog/plan completion state. Specification approval does not establish a working pipeline or deployed application.

## Acceptance criteria

1. A GitHub project without CI receives a grounded assessment and a GitHub Actions recommendation requiring developer confirmation before becoming a settled setup choice.
2. Existing CI and hosting are inspected and respected. Other CI platforms have explicit support limits; migration is not assumed. Missing critical evidence keeps the affected specification draft.
3. A missing host leads to clarification of application needs, budget, and constraints, suitable options, and a confirmed target separate from CI platform selection.
4. Production defaults to a deliberate release action after required checks; automatic deployment requires an explicit developer choice.
5. The specification covers the applicable content listed in Scope, including post-deployment verification and recovery limitations. Missing commands/capabilities and unverified assumptions remain visible.
6. Ambiguous targets are resolved before target-specific writing; resumption preserves identity, decisions, and valid content without duplicating or overwriting unrelated briefs.
7. The saved brief remains draft until explicit approval of the consolidated version without blocking questions. Material revisions invalidate approval. Draft or incomplete setup requirements cannot bypass handoff gates through another source path.
8. Approval yields a recommendation for BACKLOG and a stop. Separate BACKLOG/PLAN invocations consume the same approved requirements and route revisions to their owner while preserving existing gates.
9. The setup skill edits only its authorized requirements artifact. It does not change application/pipeline configuration, execute pipelines or releases, provision infrastructure, change credentials, or mutate completion state.
10. The skill, affected requirements consumers, shared documents, architecture, repository map, and public usage guidance agree on its ownership, limits, approval, and handoff.

## Constraints

- Preserve the plan-driven implementation loop and engineer comprehension gate.
- Distinguish recommendations, observed behavior, approval, executed validation, and deployed state.
- Update every affected skill and system document for shared contract changes.
- Preserve artifact identities and valid content; add no new state controller.
- Never expose secret values, credentials, or `.env` contents. Describe needed credential names/purposes and permissions without retrieving or recording values.
- Generic CI/CD terminology needs no glossary addition. No confirmed choice currently warrants an ADR under CLARIFY's three-part test.

## Open questions

None. The user explicitly approved the consolidated requirements, including the additional details, ownership extension, acceptance criteria, and Discovery placement. No questions were deferred.

## References

- [Repository instructions](../../AGENTS.md)
- [Architecture](../../architecture.md)
- [Repository map](../../repo_map.md)
- [Workflow and requirements handoff](../system/workflow.md)
- [Clarification skill](../../.agents/skills/turtle-clarify/SKILL.md)
- [Brief format](../../.agents/skills/turtle-clarify/references/artifact_formats.md)
- [Backlog skill](../../.agents/skills/turtle-backlog/SKILL.md)
- [Planning skill](../../.agents/skills/turtle-plan/SKILL.md)
- [Push skill](../../.agents/skills/turtle-engineer-push/SKILL.md)
- [Pull request skill](../../.agents/skills/turtle-engineer-pull-request/SKILL.md)
