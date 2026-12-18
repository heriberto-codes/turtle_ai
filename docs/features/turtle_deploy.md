# Turtle Deploy

## Summary

`$turtle-deploy` previews the first Fly.io deployment of one local app in an existing organization. The read-only report covers the target, proposed or reusable deployment files, build and startup requirements, and unresolved prerequisites. After explicit approval, the skill applies the reviewed file changes, creates the app, deploys the reviewed source, and checks the live version and health. [Skill contract](../../.agents/skills/turtle-deploy/SKILL.md)

## Architecture Impact

- Codex runs the standalone Markdown skill. Fly.io owns app, release, and Machine state. The selected project supplies its release checks. CI/CD setup remains the responsibility of `$turtle-ci-cd`. [Architecture](../../architecture.md#workflow-components) · [Workflow](../system/workflow.md#standalone-deployment)
- The repository catalog checks include a standalone deployment role, and the documentation site has a skill reference with a read-only preview example. [Catalog tests](../../tests/ci/test_catalog.py) · [Website reference map](../../website/skill_reference_map.json)

## Decisions

- Approval applies to the exact destination, file changes, build and deployment inputs, builder behavior, release commands, and resource changes. Changes to those inputs require renewed approval. [Authorization](../../.agents/skills/turtle-deploy/SKILL.md#authorize-and-deploy)
- Authenticated Fly CLI commands use a private configuration directory and official endpoints. Direct API reads use fixed HTTPS origins, verify TLS, and disable redirects and proxies. Local release checks run without Fly credentials or saved login access, or use existing passing evidence for the reviewed inputs. [Fly access](../../.agents/skills/turtle-deploy/SKILL.md#inspect-the-fly-destination) · [Release checks](../../.agents/skills/turtle-deploy/SKILL.md#authorize-and-deploy)
- Verification requires a successful release tied to the attempt, the expected version across all intended process groups, and health evidence for that version or those Machines. HTTP apps also require read-only URL reachability evidence. An uncertain write pauses further writes until the app and rollout are reconciled. A retry requires separate approval. [Live verification](../../.agents/skills/turtle-deploy/SKILL.md#verify-the-live-deployment) · [Reconciliation](../../.agents/skills/turtle-deploy/SKILL.md#reconcile-a-partial-failure)

## Test Impact

- All three plan steps passed the required engineering gates. The final validation passed 80 repository CI tests, 63 website Python tests, the metadata, link, catalog, and whitespace validators, and the 55-page local website preview check. [Completed plan](../plans/turtle_deploy_plan.md#step-by-step-plan)
- Offline walkthroughs covered preview, release verification, uncertain rollout outcomes, and trusted endpoint restrictions. A dummy subprocess fixture verified credential isolation and preservation of the saved configuration and handoff file when a local release check succeeded or failed.

## Deployment Notes

The skill is available in the working source. The developer supplies any required runtime settings and a database reachable from the deployed app. Validation was local and offline. A live first deployment remains unverified. [Project prerequisites](../../.agents/skills/turtle-deploy/SKILL.md#inspect-the-project-and-prerequisites)
