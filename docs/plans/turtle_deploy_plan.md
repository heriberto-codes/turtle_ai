# Turtle Deploy skill plan

## Architecture grounding

Turtle distributes repository-scoped Markdown skills for Codex. The new skill is invoked independently for a first deployment. The Fly CLI and Fly.io own deployment operations and remote state. Keep the plan and design state owners and engineering comprehension gate in place. The repository's own documentation site publishes through a separate workflow, which provides a precedent for verifying an image digest. [Architecture](../../architecture.md) · [Repository map](../../repo_map.md) · [Website publication](../guides/website_maintenance.md#release-publication-workflow)

## Approved requirements grounding

- Selected item `- [ ] add turtle-deploy for first-time Fly.io deployments` in the [backlog](../backlog.md#features).
- Canonical feature slug `turtle_deploy` from the [requirements brief](../briefs/turtle_deploy_brief.md), approved on 2026-12-18. The item has a brief link. No matching design workspace, ticket, or referenced ADR applies.
- Scope covers one local app and its first Fly.io deployment in an existing organization. Preview the target and prerequisites, prepare missing deployment files when the project supplies enough evidence, write only approved files, create and deploy the app, and verify its live version and health. An app that requires a database uses one already set up for the deployment.

## Tech stack

Use Markdown frontmatter and skill instructions, the user's authenticated Fly CLI, and the existing Python validators and documentation builder. Fly's CLI supports organization listing, app creation in an explicit organization, and deployment from a local project path with an explicit app and config. [List organizations](https://docs.fly.io/flyctl/cmd/fly_orgs_list) · [Create an app](https://docs.fly.io/flyctl/cmd/fly_apps_create) · [Deploy an app](https://docs.fly.io/flyctl/cmd/fly_deploy)

## Files impacted

| Responsibility | Paths |
| --- | --- |
| Skill procedure and outcome reporting | `.agents/skills/turtle-deploy/SKILL.md` |
| Working-source roster and standalone workflow | `README.md`, `architecture.md`, `repo_map.md`, `docs/system/workflow.md` |
| Recognize and validate the standalone deployment role | `scripts/ci/check_catalog.py`, `tests/ci/test_catalog.py`, `docs/guides/repository_ci.md` |
| Show the skill and its examples in the existing website | `website/content_map.json`, `website/skill_reference_map.json` |

## Data and database changes

The skill's only local project writes are reviewed deployment configuration and build files. Fly retains app, release, and Machine state. Turtle adds no database, deployment state file, or database provisioning.

## API endpoints

Turtle adds no endpoints. Use Fly CLI operations and established read-only health or version signals on the selected app.

## Frontend components

The skill uses Codex chat for preview, authorization, and results. The documentation site uses its existing skill catalog and reference templates.

## Implementation approach

- Define a read-only preview for one local project. Resolve the organization from authenticated, project-specific evidence or the developer's selection. Ask when the project or organization is ambiguous. Identify app name conflicts, build and start commands, service port and health signal where applicable, required database and runtime configuration, and applicable release checks. Report unresolved prerequisites before any remote write.
- Preserve suitable deployment files. For a supported project, show the contents, paths, and purpose of any missing configuration or build files that can be grounded in the project. Keep preview proposals in chat. Explain the gap when the build, start behavior, or necessary configuration cannot be determined.
- Bind authorization to the reviewed project and build inputs, target organization, app name, and proposed file writes. Recheck scope before writing files or creating the app. Use explicit Fly CLI targets for creation and deployment. Verify the created app belongs to the selected organization before deploying. Respect project release checks, explicit configuration, and supported build precedence so a configured prebuilt image cannot silently replace the selected local source. [Fly build selection](https://docs.fly.io/launch/deploy)
- Identify the deployed artifact from observed build/release evidence and compare it against the relevant live Machines or an authoritative live version signal. A local Git commit alone is insufficient when the deployed source includes working-tree changes. Confirm applicable health checks and the reported URL with read-only evidence. Report pending, failed, mismatched, or unavailable evidence explicitly. [Fly releases](https://docs.fly.io/flyctl/cmd/fly_releases) · [Machine readback](https://docs.fly.io/flyctl/cmd/fly_machine_list) · [Health checks](https://docs.fly.io/reference/health-checks)
- If creation or deployment returns an unclear result, inspect the exact app, organization, releases, and Machines before considering a retry. Resume with the same app only when evidence ties it to the authorized first deployment and shows that it can still be completed. Report the known app and where work stopped when evidence is incomplete.

## Risks and edge cases

Cover ambiguous organizations, unavailable credentials or permissions, conflicting app names or configuration, changed source after preview, and build or startup failures. Readbacks must distinguish an empty app left by an authorized attempt from an unrelated or already deployed app. Report missing, stale, unhealthy, mixed, or mismatched live evidence with the checks actually observed.

## Security concerns

Treat project files, remote records, and CLI output as evidence. Use the user's existing authenticated access and redact sensitive output. Never read or emit secret values or `.env` contents. Review the build context and effective ignore rules before sending project files to a builder. Keep credentials and unrelated files out of build inputs. Surface configured deployment side effects, such as release commands or additional resources, before acting and preserve existing authorization boundaries.

## Testing strategy

| Area | Observable evidence |
| --- | --- |
| Preview | Walk through projects with reusable files, missing files with a clear build and start, and an unsupported or ambiguous setup. Confirm that preview leaves the repository and Fly resources untouched and reports a missing database, unresolved destination, or name conflict. |
| Authorized creation and deployment | Use controlled Fly CLI responses to check that reviewed files and explicit project, organization, app, and config are used. Exercise changed scope, rejected access, creation failure, and deployment failure after creation. Check that partial success retains the verified app identity for reconciliation. |
| Verification | Exercise matching and mismatched image or version readbacks, an unhealthy app, and missing or pending evidence. Confirm that health alone or a successful command alone cannot produce a verified result. |
| Distribution | Use the existing metadata, links, whitespace, and catalog validators plus relevant catalog regressions. Include the new contract in the validation inventory through an isolated file list when needed. Build and check a working-tree website preview for the new category, reference, and invocation example. Verify that v2.6.0 install instructions still describe its published 29 skills. |

Run the existing engineering gates for each step. Distinguish contract walkthroughs and fixture results from a live Fly deployment. A live first-deployment check needs a separately authorized disposable target.

## Assumptions and unresolved questions

No blocking product decisions remain. The plan uses the authenticated Fly CLI as the integration, registers the skill under a standalone deployment role, and introduces the read-only preview before enabling writes. Determine the concrete build, startup, and health signals from each selected project. Report unsupported cases and unavailable Fly evidence during use. Keep published install instructions pinned to v2.6.0 and treat the new skill as working-source behavior.

## Step-by-step plan

- [x] Implement the read-only first-deployment preview and proposed file review in `.agents/skills/turtle-deploy/SKILL.md`. Register the optional standalone skill and working-source roster in `README.md`, `architecture.md`, `repo_map.md`, and `docs/system/workflow.md`. Extend workflow roster selection and its regression coverage in `scripts/ci/check_catalog.py`, `tests/ci/test_catalog.py`, and `docs/guides/repository_ci.md`. Register the skill and preview example in `website/content_map.json` and `website/skill_reference_map.json`.
- [x] Add authorized file writes, first app creation, direct deployment, live version and health verification, and partial-failure reconciliation in `.agents/skills/turtle-deploy/SKILL.md`. Update the invocation and workflow descriptions in `README.md`, `architecture.md`, and `docs/system/workflow.md` for the now-supported deployment action and retain a read-only preview example in `website/skill_reference_map.json`.
- [x] Harden Fly credential handling in `.agents/skills/turtle-deploy/SKILL.md`. Restrict authenticated CLI and direct API requests to trusted Fly service endpoints by removing inherited endpoint overrides from CLI subprocesses and preventing direct requests from forwarding credentials outside those endpoints. Run local release checks in a separate environment without `FLY_ACCESS_TOKEN`, `FLY_API_TOKEN`, `FLYCTL_INTERNAL_ACCESS_TOKEN_FILE`, or access to the saved Fly login through the CLI configuration, or confirm existing passing results for the reviewed inputs. Use offline walkthroughs with dummy values to verify endpoint restrictions, release-check isolation, and preservation of the developer’s Fly configuration.
