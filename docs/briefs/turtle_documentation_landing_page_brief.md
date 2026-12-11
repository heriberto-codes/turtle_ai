# Turtle AI Documentation Website

status: approved
feature_slug: turtle_documentation_landing_page
requirements_owner: turtle-clarify
approved_on: 2026-12-04
approval_note: The user explicitly approved the consolidated requirements, including the proposed defaults and decisions deferred to design and planning.

## Goal and users

Create a full documentation website for Turtle AI from the first release, with source maintained in this repository. The primary audience is new users. Help them understand Turtle AI, install it, and begin their first workflow without needing to leave the website to read the documentation.

## Scope

- A full documentation website from the first release, including a landing page, installation guidance, a skill catalog, workflow guides, and release notes.
- New-user guidance covering what Turtle AI does, installation, and starting a first workflow.
- Getting started guidance supports both adopting Turtle in an existing project and setting up Turtle in a new repository.
- Website source maintained in the existing Turtle AI repository.
- Host the website on Fly.io, as selected by the user.
- Launch on the Fly app's default `.fly.dev` address; a custom domain is not required for the first release.
- Automatically build, check, and deploy website updates to Fly.io when a stable Turtle release is published on GitHub; no separate manual website-publish action is required.
- Use repository Markdown as the documentation content source, improving existing documents and adding beginner guides where needed.
- Publish one current documentation set for the latest published stable Turtle release, updating it with each eligible release. Historical release notes remain part of the documentation.
- Documentation is hosted within the website, with organized sections and navigation. Detailed page organization and visual layout belong to design exploration.
- Include documentation navigation and keyword search for skills, commands, and topics in the first release.
- Provide a reference page for every skill in the latest published release, covering when to use it, example prompts, outputs, and the next applicable workflow step.

## Exclusions

- Multiple independently browsable documentation versions and a version selector are outside the first-release scope.
- Development-only capabilities are not presented as available in the latest published release.
- Custom-domain setup is outside the first-release scope; the user selected the default Fly.io address for launch.
- Draft releases and prereleases, including beta and release-candidate versions, do not update the public documentation website.

Publish a curated public documentation set. Internal feature briefs, implementation plans, and design/workflow tracking artifacts are not website content. Account systems and interactive execution of Turtle commands are outside this documentation feature.

This clarification invocation does not create website code, mockups, a backlog item, or an implementation plan.

## Behavior and ownership

Current behavior: the root README introduces Turtle AI, explains installation and foundation setup, and links to Markdown workflow guides and release notes. Branding assets exist under `assets/`. No website implementation or application stack was found during inspection.

Visitors can read the documentation within the website. Repository Markdown is the documentation content source; maintain shared instructions in one place rather than manually synchronizing separate website copies. Improve existing documents and add beginner guides in the repository where needed.

The published documentation describes the latest published stable Turtle release and updates with each eligible release. Keep unreleased development instructions out of current usage guidance. Historical release notes do not constitute separate versioned documentation sets.

Publishing an eligible stable Turtle release on GitHub triggers an automated website build and documentation checks. Deploy the checked website to Fly.io when those checks pass, using documentation aligned with the published release rather than unrelated development changes. Failed builds or documentation checks prevent deployment. The user explicitly selected automatic publishing after reviewing the manual and automatic options.

Only stable releases are eligible: exclude draft releases, releases marked as prereleases on GitHub, and version tags with prerelease suffixes such as `-beta.1` or `-rc.1`. Keep the website on the latest eligible stable release; publishing an older release must not replace newer documentation. Exact workflow configuration belongs to implementation planning.

Visitors can browse documentation sections or search by keyword for a skill, command, or topic and open the matching documentation page. Search covers the published documentation set.

The public documentation is readable without signing in and usable on phones, tablets, and desktops. Navigation and search support keyboard operation, visible focus, and labeled controls. Search displays a clear message when nothing matches. Documentation links and heading anchors resolve to the appropriate website pages, with intentional external references kept as external links.

Getting started lets visitors choose an existing-project or new-project path. Both paths explain Turtle installation and foundation setup before guiding the visitor into a first workflow, respecting the documented workflow gates.

The skill catalog links to an on-site reference page for each released skill. Each reference explains when to use the skill, gives an example prompt, describes its outputs, and explains its workflow handoff or stop condition. Keep these explanations aligned with the released skill contracts; describing a next step does not imply automatic execution or bypass an approval gate.

## Acceptance criteria

- The resulting feature provides a full Turtle AI documentation website whose source lives in this repository.
- A new visitor can find an explanation of Turtle AI, installation guidance, and guidance for starting a first workflow.
- A visitor can choose getting started guidance appropriate to either an existing project or a new repository, then follow installation, foundation setup, and first-workflow guidance in the documented order.
- Visitors can navigate to and read installation guidance, the skill catalog, workflow guides, and release notes within the website.
- Shared documentation content is maintained in repository Markdown and published on the website without requiring manual updates to duplicate website copies.
- Current usage guidance identifies and describes the latest published stable Turtle release, without presenting unreleased capabilities as released. No documentation version selector is required.
- Visitors can search the published documentation by keyword and follow matching results to documentation pages.
- Every skill in the latest published release has an on-site reference page with usage guidance, an example prompt, outputs, and its next applicable workflow step or stop condition.
- Publishing an eligible Turtle release triggers the website build and documentation checks, then deployment to Fly.io after successful checks, without a separate manual publishing action. A failed build or documentation check prevents deployment.
- Drafts, beta versions, release candidates, and other prereleases leave the public website unchanged. Publishing an older stable release does not replace newer documentation.
- Visitors can read the public docs without signing in; use navigation and search on phones, tablets, and desktops; and operate both by keyboard with visible focus and labeled controls. An unmatched search displays an explicit no-results message.
- Published documentation links, page anchors, and referenced public assets resolve correctly. Build and documentation checks validate the site before deployment.

## Constraints

- Preserve the repository's existing skills, workflow contracts, and plan-driven comprehension gates.
- Treat repository files as evidence of current behavior; distinguish proposed features from implemented capabilities.
- Preserve unrelated uncommitted repository CI work.
- No fixed hosting budget or hard monthly cap was specified. Prefer a lightweight setup suitable for low traffic, and document the estimated incremental Fly.io cost during deployment preparation. The user's existing combined website bill is context, not a promised price or a limit for this new site.
- Hosting provider: Fly.io. Its official static-site guide confirms support for serving built HTML, CSS, and JavaScript from a container. This is feasibility evidence, not a selected framework or existing deployment.
- Automatic production deployment on release publication is an explicit user choice. This brief records the requirement; no deployment workflow or infrastructure has been configured by clarification.
- Launch address: the selected Fly app's default `.fly.dev` hostname. Choose the app name during implementation/setup; no domain purchase or custom DNS configuration is required for this scope.
- User-approved planning handoff: choose the documentation framework, source directory, search implementation, Fly app name, and resource sizing during planning and setup. These choices must satisfy this brief and preserve the repository's existing workflow behavior. Exact hosting cost depends on that configuration and usage; no fixed cost estimate is established by this brief.
- Requirements approval does not approve design or authorize production implementation.

## Open questions

None blocking. The user approved the consolidated scope, public-content boundary, usability/content-validation baseline, and planning handoff on 2026-12-04.

User-approved nonblocking deferrals: framework selection, detailed visual layout, app naming/resource sizing, and the resulting cost estimate belong to the later design, planning, and setup stages. No website, deployment workflow, or infrastructure is claimed to exist or to have passed validation.

## References

- [Public introduction and installation instructions](../../README.md)
- [Engineering workflow guide](../guides/planning_workflow.md)
- [Shared workflow reference](../system/workflow.md)
- [Current architecture](../../architecture.md)
- [Repository map and brand asset locations](../../repo_map.md)
- [Fly.io static website hosting](https://docs.fly.io/languages-and-frameworks/static)
- [Fly.io deployment documentation](https://docs.fly.io/launch/deploy)
- [Fly.io deployment with GitHub Actions](https://docs.fly.io/launch/continuous-deployment-with-github-actions)
- [GitHub Actions release events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)
- [Fly.io custom domains and default addresses](https://docs.fly.io/networking/custom-domain)
- [Semantic Versioning and prerelease suffixes](https://semver.org/)
- [GitHub stable and prerelease settings](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)
