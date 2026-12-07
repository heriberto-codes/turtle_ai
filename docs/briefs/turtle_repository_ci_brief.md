# Turtle AI Repository CI Setup

status: approved
feature_slug: turtle_repository_ci
requirements_owner: turtle-ci-cd
approved_on: 2026-12-03
approval_note: User explicitly approved the presented consolidated repository-wide CI-only requirements after confirming GitHub Actions, all four required checks, both triggers, merge enforcement including administrators, and standard hosted Linux runners without artifact uploads.

## Goal and users

Assess repository-wide CI for Turtle AI's Markdown skill distribution and define a repeatable quality gate for maintainers and contributors. The user requested this assessment on 2026-12-03. This brief concerns the source repository's checks and release readiness, not development of the already implemented `turtle-ci-cd` skill.

## Scope

- Repository: `heriberto-codes/turtle_ai`; default branch `main`.
- Assess automatic validation of skill metadata, documentation references, installation/distribution consistency, and whitespace.
- CI-only setup: validate changes and enforce passing CI before merging. Maintainers continue to publish tagged source releases manually after checks pass for the exact selected revision.
- Record reproducible check tooling as an implementation prerequisite; no working commands or checks are assumed.
- Hosting, application deployment environments, database migrations, runtime smoke tests, and data recovery are non-applicable: Turtle distributes instructions and documents, with no application runtime.

## Exclusions

- Editing pipeline configuration, implementing validators/tests, installing dependencies, changing repository settings, or running checks during this assessment.
- Provisioning infrastructure, retrieving secrets, creating credentials, merging, tagging, publishing releases, or operating recovery.
- Release automation, release workflows, package publication, artifact promotion, deployment environments, and deployment/recovery automation in the future implementation scope.
- Replacing human comprehension checkpoints, workflow approvals, or contract review with CI results.
- Changing the completed `turtle_ci_cd` feature, its legacy CLARIFY-owned brief, or existing plan/backlog/design state.

## Behavior and ownership

### Observed setup

| Area | Evidence and limits |
| --- | --- |
| Platform | Connected GitHub repository metadata confirms a public, non-archived repository, default branch `main`, and administrative permission for the connected identity. Read-only GitHub CLI/API inspection on 2026-12-03 confirms Actions is enabled with all actions allowed. The branch-protection endpoint reports `Branch not protected` for `main`, and its active-rules endpoint returns an empty list. Account plan and billing settings were not inspected. |
| Stack | Markdown skill contracts with YAML frontmatter, shared workflow documents, public guides, release notes, license, and image assets. Current foundation documentation and v2.3.0 describe 28 skills. |
| CI | No checked-in GitHub Actions, GitLab CI, CircleCI, Azure Pipelines, Jenkins, or Buildkite configuration found in the working tree inventory. External checks configured outside this repository have not been verified. |
| Tests/build | No repository-owned test suite, scripts directory, package manifest, Makefile, or executable build process found. There is no persistent test/build entry point to wire into CI. |
| Prior validation | Feature/release records describe ad hoc metadata, local-link/fragment, catalog, whitespace, and manual scenario checks. The latest release notes report a missing PyYAML dependency with a Ruby YAML fallback. These are historical records, not checks executed in this assessment or reusable scripts present in the repository. |
| Distribution/releases | README installs skills, four system documents, and the license from the same published tag. It identifies v2.3.0 and links a GitHub Release. No release automation is checked in; current remote tags/releases were not independently enumerated. |
| Hosting/data | No server, application host, database, migrations, or deployment configuration. Source tags and release documentation are the distribution model. |

### Confirmed scope and decisions

- The requested assessment is repository-wide. There are no competing application/service targets.
- Existing foundation context is available. No existing brief, backlog item, plan, or design workspace was found for this repository CI setup.
- `turtle_ci_cd` identifies development of the setup skill, not this target. Its approved unmarked brief retains legacy CLARIFY ownership and remains unchanged. This setup uses the distinct canonical identity `turtle_repository_ci`.
- The developer explicitly confirmed GitHub Actions as the CI provider on 2026-12-03.
- The developer confirmed all four proposed checks as required for CI to pass: skill metadata, local links and heading anchors, distribution/catalog consistency, and whitespace. Required rules include valid YAML/required metadata with matching skill folder names; existing local targets and supported fragments; complete installation files and accurate current counts while preserving historical release details; and final newlines/trailing whitespace rules that allow intentional Markdown formatting.
- The developer confirmed automatic checks on both pull requests targeting `main` and every push to `main`.
- The developer confirmed that passing CI must be required before pull requests can merge into `main`, including merges by repository administrators. Administrators must not bypass the required CI checks. Implementing enforcement is in scope for a later implementation phase; no repository settings are changed by this assessment.
- The developer selected CI-only scope, retaining deliberate manual release publication after checks pass. No release automation is included.
- The developer selected standard GitHub-hosted Linux runners with no artifact uploads. No paid runner or external service is required or proposed for this setup.
- The developer explicitly approved the consolidated requirements on 2026-12-03 after reviewing the full summary and brief. Approval covers requirements only; implementation must preserve the confirmed administrator enforcement and CI-only scope.

### Consolidated setup requirements

- Use standard GitHub-hosted Linux runners for the four required static checks, without artifact uploads or a paid external service. Official documentation currently describes standard hosted runner compute as free for public repositories; larger runners, storage, visibility changes, and account policies require separate consideration. This is not a guarantee of the account's total bill, and this setup does not configure billing controls.
- Implement required merge enforcement separately from workflow configuration: `main` currently has neither branch protection nor active repository rules. The confirmed workflow triggers do not establish that enforcement.
- Official GitHub branch-protection documentation supports required status checks for public repositories, including GitHub Free. Enforcement must use required status checks on `main` with bypass disabled for administrators, matching the confirmed policy. Maintainers configure this separately after stable CI check names exist, preserving any new protection discovered during implementation. No active merge-queue rule was returned for `main`; adding a merge queue later would require additional event coverage beyond the two confirmed triggers.
- Keep external network-link availability and broad Markdown style linting outside the four required checks. Static checks cannot prove future agent compliance, user comprehension, or live provider behavior; human contract/scenario review remains necessary.

### Commands, artifacts, permissions, and recovery

- Existing commands: no reusable test, lint, type-check, security-scan, build, or package commands found. No application build or deploy artifact is needed for the observed distribution model.
- Implementation prerequisite: implement and document deterministic repository-root validator entry points, runtime/dependency versions, and actionable file-level failure output for the four confirmed checks. Exact paths and commands will be selected during planning/implementation; this brief does not present hypothetical commands as executable capabilities.
- CI permissions: explicitly limit the workflow's `GITHUB_TOKEN` to `contents: read`; require no custom secrets, PAT, deployment credentials, or environment values for static validation. Maintainers own workflow and protection configuration; the CI token must not change repository settings. Preserve fork pull-request restrictions and do not use a privileged event to execute untrusted contribution code. No credential values or `.env` files were inspected.
- Output: check status and logs identifying the checked revision and failures. No package upload or separately retained artifact is included for this CI-only setup. Existing provider log-retention defaults may remain; no custom retention policy or stored build artifact is needed.
- Any of the four required checks failing must cause CI to fail and block pull-request merging into `main`, including administrator merges, once enforcement is implemented. The selected enforcement must not allow administrators to bypass CI. Maintainers must inspect passing checks for the exact revision before manually publishing it; this CI-only scope does not mechanically gate GitHub Release publication.
- Post-deployment health checks, database rollback, deployment environments, and release-trigger/reviewer mechanisms are non-applicable to this CI-only implementation. CI verification instead requires observable check results and merge-enforcement validation during the later implementation workflow.
- Recovery from a CI regression is a reviewed correction validated through the same workflow; it does not automatically revert a merged change or an installed skill. Release-distribution recovery automation is excluded. Previously copied files in adopting projects cannot be centrally rolled back, and CI does not guarantee recoverability of manually published releases.

## Acceptance criteria

Approved intended outcomes; none are claimed as implemented or tested by this assessment:

1. Approved requirements identify the CI provider, checks, exact event/branch policy, permissions, and failure behavior without claiming the pipeline already exists.
2. Later implementation provides documented, reproducible entry points for all four required checks, with defined runtime/dependencies. Valid fixtures pass and representative malformed metadata, missing local targets/fragments, catalog or installation mismatches, and disallowed whitespace fail with useful diagnostics. Failure of any required check makes CI fail.
3. Installation consistency checks account for historical versions, local-link checks account for supported Markdown/HTML syntax, and existing valid formatting is preserved through explicit rules rather than broad silent exclusions.
4. CI runs automatically for pull requests targeting `main` and every push to `main`, reporting the validated revision. Required status checks prevent pull-request merges into `main`, including administrator merges, when CI fails or has not completed. All four validators must actually run and pass before the required CI result succeeds; missing or skipped validation must not be reported as success. Administrators cannot bypass the required CI checks. The selected enforcement mechanism must be supported by verified repository capabilities; status reporting alone does not satisfy enforcement.
5. Static CI needs no custom secrets or deployment host. It neither alters workflow completion state nor replaces Turtle's comprehension and approval gates.
6. Implementation is CI-only: no release/deployment workflow, package artifact, release credential, or automatic publication is added. Maintainers retain responsibility for manually publishing only revisions with passing checks; CI does not mechanically prevent manual release publication. CI-regression recovery uses reviewed corrections rather than automatic rollback.
7. Approval follows resolution of blocking decisions and critical evidence gaps, and applies only to this consolidated requirements version. Implementation, backlog, and planning remain separate.
8. CI uses standard GitHub-hosted Linux runners, uploads no artifacts, and requires no paid runner or external service. Logs provide enough detail to reproduce and diagnose check failures.

## Constraints

- Only this requirements brief may be written by this assessment. No project checks, builds, pipelines, releases, or recovery actions were run.
- Preserve Turtle's plan-driven state system and skill/artifact ownership boundaries.
- Current provider advice is supported by official documentation retrieved through Context7 on 2026-12-03, with official GitHub pages also consulted. Provider documentation establishes general capabilities, not this account's configured settings.
- GitHub evidence confirms visibility, default branch, administrative access, Actions enabled with all actions allowed, and absent enforcement on `main`. It does not establish spending controls or a working pipeline. Recheck relevant provider settings during implementation before depending on them.
- Runtime and validator tooling are future implementation prerequisites. No dependencies may be assumed installed because historical checks used them.
- The selected cost model uses standard GitHub-hosted Linux runners, no artifact uploads, and no paid external service. A later change to paid runners/services, repository visibility, or artifact storage requires revisiting the requirements and current pricing; it is not authorized by this brief. Spending controls remain uninspected and are not assumed configured.

## Open questions

None. Provider, four required checks, triggers, merge enforcement including administrators, CI-only scope, and runner/artifact choices are resolved. Relevant account capabilities have sufficient evidence for this scope; uninspected billing controls are not a dependency or claimed capability.

The consolidated requirements were explicitly approved on 2026-12-03. Validator entry points/runtime/dependencies, workflow configuration, stable required check names, and branch protection configuration remain implementation prerequisites rather than unanswered requirements. No working pipeline, executed validation, or enforcement is claimed. No nonblocking requirements deferrals have been granted. Continue through a separate BACKLOG invocation using this same brief and canonical identity, then separate planning and implementation gates.

## References

- [Repository instructions](../../AGENTS.md), [architecture](../../architecture.md), and [repository map](../../repo_map.md).
- [README and installation model](../../README.md).
- [Workflow and requirements handoff](../system/workflow.md).
- [Existing backlog](../backlog.md); no item yet associated with this setup target.
- [v2.3.0 release and validation limits](../releases/v2_3_0.md).
- [Prior CI/CD skill feature record](../features/turtle_ci_cd.md) and [its separate legacy-owned requirements](turtle_ci_cd_brief.md); context only, not this setup's authority.
- [CI/CD skill](../../.agents/skills/turtle-ci-cd/SKILL.md), [setup specification guidance](../../.agents/skills/turtle-ci-cd/references/setup_specification.md), and [brief ownership/format](../../.agents/skills/turtle-clarify/references/artifact_formats.md).
- [GitHub repository](https://github.com/heriberto-codes/turtle_ai): metadata observed through the connected GitHub tool on 2026-12-03.
- Read-only GitHub API observations on 2026-12-03: `GET /repos/heriberto-codes/turtle_ai/branches/main/protection` returned HTTP 404 with `Branch not protected`; `GET /repos/heriberto-codes/turtle_ai/rules/branches/main` returned `[]`; `GET /repos/heriberto-codes/turtle_ai/actions/permissions` returned `enabled: true` and `allowed_actions: all`. The connector lacks these settings endpoints, so authenticated GitHub CLI was used. No settings were changed.
- [GitHub Actions events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows): pull request/push events and fork restrictions.
- [GitHub workflow syntax and permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax): explicit minimum token permissions.
- [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches): public-repository availability, required status checks, and administrator bypass; consulted after Context7 did not return sufficient branch-protection evidence.
- [GitHub Actions billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage) and [hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners): standard public-repository runner compute and its distinction from other billed usage.
