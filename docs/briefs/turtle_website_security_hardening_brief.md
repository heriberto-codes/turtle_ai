# Harden Turtle AI Website Publishing and Browser Headers

status: approved
feature_slug: turtle_website_security_hardening
requirements_owner: turtle-clarify
approved_on: 2026-12-12
approval_note: The user explicitly approved the consolidated requirements for release-tag protection, deployment credential access, first-deployment cleanup, and browser security headers.

## Goal and users

Protect production documentation publishing for Turtle AI maintainers and reduce browser-side risk for readers of the public documentation.

## Scope

- Limit stable release-tag creation to the repository maintainer and protect existing release tags against unauthorized changes or deletion.
- Use a dedicated GitHub Actions production environment to restrict access to the app-scoped Fly deployment credential to the website deployment job.
- Remove the one-time `WEBSITE_FIRST_DEPLOYMENT` variable if it is still set.
- Introduce a Content Security Policy in report-only mode before enforcing it. Block all embedding of public docs pages, including same-origin embedding.

## Exclusions

- Redesign of documentation pages, changes to published documentation content, and changes to hosting or the release eligibility rules.
- New deployment triggers or changes to non-website workflows.

## Behavior and ownership

The release event triggers the website workflow. It selects the latest eligible stable release, checks and builds the site from the exact release commit, then verifies that the candidate remains current before publishing the checked image and before deployment. The production workflow currently receives the Fly token from a repository Actions secret. The server sets content-type and referrer policy headers and has no Content Security Policy or framing header. The first-deployment variable was still present when checked during clarification.

The existing approved requirement is to deploy automatically after publishing an eligible stable release and passing the checks. The follow-up preserves that behavior. Only the repository maintainer may create stable release tags. Production secret access is intended for the deployment job only. The approved site design supplies the navigation, search, and asset behavior to preserve during the policy rollout.

## Acceptance criteria

- The repository maintainer can create stable release tags. Other actors cannot create those tags, and protection against unauthorized updates and deletions is verified.
- The production deployment job can access the app-scoped Fly token. Pull-request checks and other jobs lack access, and the repository-level copy has been removed after the environment-backed deployment is verified.
- An eligible stable release still deploys automatically after the existing checks pass. Ineligible releases or failed checks leave the served release unchanged. The live `/build_info.json` matches the deployed tag and commit.
- `WEBSITE_FIRST_DEPLOYMENT` is absent from repository Actions variables.
- A report-only policy is checked against representative docs pages before enforcement. The enforced policy preserves navigation, search, and the assets used by the published site, including the WakaTime badge where present. Public docs responses enforce a policy that blocks framing from every origin.

## Constraints

- Keep the Fly credential scoped to the documentation app and record only credential names and purposes.
- Preserve the approved release workflow, website design, and existing validation and provenance checks.
- Verify the effective protections on the repository and on the deployed site during implementation and rollout.

## Open questions

None.

## References

- [Approved website requirements](turtle_documentation_landing_page_brief.md)
- [Approved website design](../design/turtle_documentation_landing_page/approved-design.md)
- [Website maintenance and release publication](../guides/website_maintenance.md#release-publication-workflow)
- [Website Publish workflow](../../.github/workflows/website_publish.yml)
- [Website response headers](../../website/nginx.conf)
- [GitHub deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)
- [GitHub tag rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)
- [MDN Content Security Policy guidance](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/CSP)
