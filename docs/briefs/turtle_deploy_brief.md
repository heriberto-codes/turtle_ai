# Turtle Deploy Skill

status: approved
feature_slug: turtle_deploy
requirements_owner: turtle-clarify
approved_on: 2026-12-18
approval_note: The user explicitly approved the consolidated v1 requirements for preparing, creating, deploying, and verifying one local app on Fly.io for the first time.

## Goal and users

Give the developer an optional Turtle skill that takes an app running locally and puts it online on Fly.io for the first time.

## Scope

- Support one selected local app that has never been deployed. Start from the developer's existing Fly.io account and organization.
- Preview the local project, destination organization, new app name, and deployment prerequisites. When authorized, create the Fly.io app in that organization and deploy the local project to it.
- Reuse suitable build and deployment files. When files are missing and the project supplies enough evidence to determine how it builds and starts, prepare the missing Fly.io configuration or build files for review.
- Verify the live deployment against the expected version and applicable health checks.

## Exclusions

- Scope covers the first deployment. Ongoing release workflows and CI/CD pipeline setup are separate work.
- The developer owns database setup. A project that requires a database uses one already set up for the deployment.

## Behavior and ownership

- `$turtle-deploy` is a standalone skill invoked for a first deployment. `$turtle-ci-cd` owns CI/CD setup requirements in Discovery.
- Identify the local project from the request and repository evidence. Use the signed-in developer's Fly.io access to identify available organizations. Use an explicitly selected organization or an unambiguous match and ask the developer to choose if several are plausible.
- Show the local project, target organization, proposed app name, proposed file changes, and any blocker before creating the app or deploying. Write the reviewed files and create and deploy the Fly.io app only with authorization for those actions.
- Deploy the selected local project directly to the selected Fly.io app. If the build or start behavior cannot be determined from the project, identify the missing information before creating the app.
- After deployment, report the app URL, expected and observed version, health result, and any failure or unavailable evidence. Distinguish a failure to create the app from a failure to deploy after it was created.

## Acceptance criteria

- For a supported local project and an authorized target, the skill creates the app under the selected organization and deploys the selected local project to it.
- For a supported project missing deployment files, preview shows the proposed files and why each is needed. The deploy action writes only the approved deployment files and preserves suitable existing files.
- Preview and verification are read-only. An unresolved destination, app name that belongs to another app, missing creation permission, or unresolved build or start requirements are reported before creation or deployment.
- If the project requires a database and one is unavailable for the deployment, report it as a prerequisite before creating or deploying the Fly.io app.
- A deployment is verified when live evidence identifies the expected version or artifact and the applicable health checks pass. If evidence is missing or the version differs, report the specific gap or mismatch.
- If app creation succeeds and deployment fails, identify the created app and report the failure. Establish the app and deployment state before a retry so the first deployment can resume without creating a duplicate app.

## Constraints

- Preserve the project's release checks and applicable Turtle implementation and comprehension gates.
- Use the developer's existing Fly.io access. Keep credentials and secret values out of reports and artifacts.

## Open questions

None.

## References

- [Turtle workflow](../system/workflow.md)
- [Turtle CI/CD skill](../../.agents/skills/turtle-ci-cd/SKILL.md)
- [Fly.io app creation](https://docs.fly.io/flyctl/cmd/fly_apps_create)
- [Fly.io organization listing](https://docs.fly.io/flyctl/cmd/fly_orgs_list)
- [Website release and build metadata](../guides/website_maintenance.md#select-and-verify-a-release)
