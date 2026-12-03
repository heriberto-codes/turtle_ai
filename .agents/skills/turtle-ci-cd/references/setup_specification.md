# CI/CD setup specification guidance

Use this reference for the selected setup scope after resolving target and ownership. The output is the existing requirements brief, not pipeline configuration or a second specification file. Follow the [shared brief format and ownership contract](../../turtle-clarify/references/artifact_formats.md).

## Repository assessment

Inspect only relevant source and safe configuration/documentation. Identify:

- Repository platform, selected application/service or repository-wide boundary, stack/runtime, and existing CI/hosting/release configuration.
- Documented commands and working directories for applicable tests, lint, type checks, security checks, builds, and packaging. Label each as observed configuration, developer-confirmed, proposed prerequisite, or unknown; reading a command never proves it runs successfully.
- Existing artifacts, runtime dependencies, persistence, migrations, external services, and hosting constraints that affect deployment or recovery.
- Existing release actors, triggers, branch/tag conventions, environments, and account/plan evidence available without retrieving secrets.

Preserve existing provider choices and useful behavior. Safe, read-only repository inspection commands such as `rg`, `cat`, and `git ls-files` are permitted. Do not run project checks, tests, builds, application commands, installations, pipelines, releases, rollbacks, or other operational commands, or query secret values to assess readiness. Missing tests/builds require explicit follow-up requirements when needed, not imaginary commands. Projects without an existing test suite are not universally blocked: define suitable checks and clearly separate prerequisites from existing capabilities.

For documentation/skill-only projects, CI checks may be relevant while application hosting, runtime health checks, or database rollback are not. Explain each non-applicable area instead of imposing staging/production or a deployment model.

## Platform, hosting, and release decisions

- For GitHub with no CI, explain why GitHub Actions fits the inspected repository and seek confirmation. For another existing CI provider, retain the choice, recognize available evidence, and disclose the first version's GitHub Actions-first detailed support. Unsupported critical setup details keep the brief draft pending evidence; do not silently migrate.
- Treat hosting as its own choice. If applicable and absent, clarify runtime/application needs, persistence, regions/compliance constraints when relevant, budget, expected usage, and operational preferences one decision at a time. Compare suitable hosts using current official documentation; obtain a confirmed target. If hosting is unnecessary, record why.
- Recommend automatic checks on appropriate events and a deliberate developer action to release production after required checks. Record the actor, eligible revision/artifact, prerequisites, trigger, and failure behavior. Automatic production deployment needs explicit selection; never silently adopt it from a default or assumption.
- A manually triggered workflow and approval of an environment job are different mechanisms. Consult current [manual workflow guidance](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) and [deployment environment guidance](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) through Context7 when recommending GitHub mechanisms. Verify relevant account plan, repository visibility, and permission constraints; do not promise reviewer gates to every account or assume dispatch proves a safe release.
- Record source URLs and what each supports, separating provider documentation from evidence of this project's configured capabilities. Verify current cost/usage limits and pricing assumptions from official sources when material. If critical evidence cannot be obtained, identify the missing evidence and keep a draft. Do not record fixed universal prices or present a recommendation as a confirmed developer decision.

## Organize the existing brief

Keep shared metadata (`status`, `feature_slug`, `approved_on`, `approval_note`) and explicitly add `requirements_owner: turtle-ci-cd` on new briefs. Preserve established sections:

| Brief section | Setup content |
| --- | --- |
| Goal and users | Selected scope, developer/operator audience, desired setup outcome. |
| Scope | Applicable CI, build, deployment, verification, and recovery requirements; existing capabilities versus implementation prerequisites. |
| Exclusions | Operational actions and configuration edits excluded from this requirements discussion; project-specific exclusions. |
| Behavior and ownership | Evidence inventory, confirmed platform/host, decisions and actors, triggers, commands, artifacts, environment/release behavior, failure paths, health and recovery requirements. |
| Acceptance criteria | Observable outcomes for later implementation/validation, including blocked-release and failed-health behavior where applicable. No claim that the current assessment executed them. |
| Constraints | Runtime/provider/account constraints, budget, required credential names/purposes and least necessary permissions without values, security boundaries, recovery limitations. |
| Open questions | Blocking decisions/evidence, unverified critical assumptions, prerequisites needing definition; distinguish explicitly accepted nonblocking implementation follow-ups. |
| References | Relevant repository paths, associated backlog/plan/design context, and current official documentation supporting recommendations. |

Within those sections, cover applicable details:

| Area | Decisions needed for an actionable handoff |
| --- | --- |
| Checks and triggers | Commands, working directory/runtime, events and branch scope, required versus optional checks, failure behavior, and prerequisites for absent commands. |
| Builds and artifacts | Build/package needs, artifact identity and promotion between checks/release, retention or distribution constraints where relevant; explain if no build is needed. |
| Environments and release | Applicable targets, confirmed host, release actor and deliberate trigger by default, any explicitly selected automation, prerequisites, revision/artifact selection, deployment ordering, and prevention of release after failed required checks. |
| Credentials and permissions | Required names/purposes, scope, responsible configuration actor, provider-supported authentication approach and restrictions; never values, `.env` contents, or credential-bearing URLs. |
| Budget and readiness | Relevant plan/usage limits, cost assumptions and official sources, account/infrastructure prerequisites, missing evidence and explicit support limits. |
| Post-deployment verification | Project-specific health/smoke checks, observable expected results, responsible actor, timing, and stop/escalation behavior on failure; describe future validation rather than running it. |
| Recovery | Prior artifact/version availability, proposed rollback or forward-fix approach, decision actor, observable recovery result, and boundaries. Identify irreversible migrations/data changes, external side effects, or backups that limit recovery; never promise guaranteed rollback. |

Do not confuse a prerequisite implementation task with an unresolved requirement. A defined future test command can be an implementation prerequisite; an unknown required check or unsupported critical deployment capability is a requirements blocker. Approval needs clear intended outcomes and sufficient evidence, not already functioning infrastructure.

## Resumption and approval limits

Resume the same target/identity/owner from saved choices and open questions. Never replace a CLARIFY-owned brief just because its subject involves CI/CD. Resolve target, identity, and ownership conflicts before edits; do not create another brief to evade them.

An unchanged approved brief may be returned as approved. If requirements materially change, clear approval metadata and return to draft. Present the consolidated version for explicit approval only after blocking questions and critical evidence gaps are resolved. Individual platform or hosting confirmations do not approve the whole specification. A user-approved nonblocking deferral must be labeled and cannot hide an unknown critical requirement.

Return path, status, identity, scope, decisions, limits, and next recommendation. Approved setup requirements recommend BACKLOG separately and stop; they do not certify execution, readiness of infrastructure, deployment, or completion of any implementation gate.
