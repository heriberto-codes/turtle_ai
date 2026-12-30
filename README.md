<p align="center">
  <img
    src="assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png"
    alt="Turtle AI — Build with AI. Keep understanding."
    width="720"
  />
</p>

[![wakatime](https://wakatime.com/badge/github/heriberto-codes/turtle_ai.svg)](https://wakatime.com/badge/github/heriberto-codes/turtle_ai)

# Turtle AI

> Build with AI without losing understanding.

Turtle AI is a collection of Codex **skills**—reusable instructions for specific tasks—and Markdown workflow rules that help you build software in small, reviewable steps. You add Turtle to your project's **repository** (the project folder and its Git history), then use its skills in Codex chat to plan, design, implement, and review changes.

**[Start here →](https://turtle-ai-docs.fly.dev/getting_started/)** Choose a setup guide for an existing project or a new repository.

You bring the project, development tools, and testing environment. Turtle provides the workflow: AI helps with the work, and you stay responsible for understanding the result.

[Read the Turtle AI documentation](https://turtle-ai-docs.fly.dev/)

**Version:** v2.7.1 — [Release notes and upgrade guide](docs/releases/v2_7_1.md)

Turtle AI v2.7.1 adds a short introduction video to the documentation homepage. The release includes 30 skills, including Turtle Deploy for first-time Fly.io deployments. Check [GitHub Releases](https://github.com/heriberto-codes/turtle_ai/releases) for published versions.

## Why Understanding Is a Gate

It is easy to accept AI-generated code that works without knowing why it works. Turtle makes understanding a required **checkpoint**: a short conversation that checks whether you can explain the change before moving on.

For a contact form, that might mean explaining where validation happens, why an invalid email is rejected, and how the form connects to the rest of your app. If something is unclear, the checkpoint helps you work through it. You do not need to get every answer right on the first try.

The goal is to keep changes small enough to review, test, and understand so you can maintain your own project later.

## Before You Start

- Use a Codex environment that supports repository skills and `AGENTS.md` instructions.
- Have a project folder under Git version control. A new project can start with an empty repository; an existing project can keep its current files and tools.
- Have the tools needed to run and test your project, such as its language runtime or framework. Turtle itself has no package dependencies or application server to start.

Follow [installation](#install-turtle-in-your-project), [foundation setup](#set-up-your-project-foundation), and then [choose a workflow](#choose-your-workflow). The [skill catalog](#skill-catalog) is a reference once you know the path you need.

## Install Turtle in Your Project

Both options use the published **v2.7.1 tag with 30 skills**. Installation copies the workflow material. Generate your project's foundation documents afterward. Keep all skills and shared system documents on the same tagged revision.

### Option A: Ask Codex to Install Turtle

Open **your destination project folder** in Codex—not the Turtle repository—and paste this into Codex chat:

```text prompt
Add Turtle AI to the project currently open in Codex:
https://github.com/heriberto-codes/turtle_ai

Confirm the destination project path before writing files.
If the destination is ambiguous, ask me to identify it.

Download or clone the v2.7.1 tag into a temporary
location outside my project. Use one source revision throughout
and report its commit ID.

Copy only:
- All 30 turtle-* skill directories, including their contents,
  into this project's .agents/skills/.
- workflow.md, design-workflow.md, state.md, and rules.md from
  Turtle's docs/system/ into this project's docs/system/.
- Turtle's LICENSE into docs/licenses/turtle-ai-LICENSE.txt.

Inspect destination files before copying. Preserve unrelated
skills, project documentation, and my project's existing license.
Leave identical files unchanged. If existing files differ, report
the conflicts and ask before replacing or merging anything.

Do not copy Turtle's AGENTS.md, architecture.md, or repo_map.md;
those describe Turtle itself, not my project.
Do not modify application code, run downloaded scripts, generate
foundation documents, install skills globally, commit, or push.

Verify the installed files and report changes, missing files,
and unresolved conflicts. Do not claim installation is complete
if required files are missing or conflicts remain.

Then explain how to start a fresh Codex session, check skill
availability, and begin the existing foundation setup.
```

This is **Codex-assisted copying**, not a built-in Turtle installer. Codex may ask you to approve network access or file permissions. If downloading is unavailable, use the manual option below. Review its installation report and resolve any conflicts before continuing to [Check Your Installation](#check-your-installation).

### Option B: Install Manually

1. Get the [v2.7.1 source](https://github.com/heriberto-codes/turtle_ai/tree/v2.7.1). Select **Code → Download ZIP** and extract it, or download the source archive from the [release page](https://github.com/heriberto-codes/turtle_ai/releases/tag/v2.7.1). Or run this in a terminal from a folder where you keep source repositories:

   ```bash
   git clone --branch v2.7.1 --single-branch https://github.com/heriberto-codes/turtle_ai.git
   ```

2. Find `.agents/skills/` in the downloaded Turtle folder. Folders starting with a dot may be hidden: press **Command + Shift + .** in macOS Finder, or enable **View → Show → Hidden items** in Windows File Explorer.
3. In your own project folder, create `.agents/skills/` if needed. Copy all **30 `turtle-*` folders**, including their contents, into it. Keep any unrelated skills already there.
4. Create `docs/system/` in your project if needed. Copy these four files from Turtle's `docs/system/`: `workflow.md`, `design-workflow.md`, `state.md`, and `rules.md`. The design skills read these shared documents directly.
5. Preserve Turtle's license notice: create `docs/licenses/` and copy Turtle's root `LICENSE` into it as `turtle-ai-LICENSE.txt`. Keep your project's own license file as it is.
6. Open **your project folder** in Codex and continue to [Check Your Installation](#check-your-installation).

If a destination skill folder or system document already has the same name, compare it with the incoming copy before replacing anything. Preserve local customizations and resolve differences explicitly. For later Turtle updates, repeat this comparison using skills and system documents from the same source revision.

### Upgrade an Existing Installation

From v2.7.0, keep your existing installation. See the [v2.7.1 upgrade guidance](docs/releases/v2_7_1.md#upgrade-from-v270) for this documentation website patch.

From v2.6.0, follow the [v2.7.0 upgrade guidance](docs/releases/v2_7_0.md#upgrade-from-v260) to add Turtle Deploy and update the checkpoint, testing, and plan-step rules together.

From v2.5.1, follow the [v2.6.0 upgrade guidance](docs/releases/v2_6_0.md#upgrade-from-v251) to install Site QA and refresh the shared workflow reference from the same tag.

From v2.5.0, see the [v2.5.1 upgrade guidance](docs/releases/v2_5_1.md#upgrade-from-v250). The website patch requires no changes to an existing Turtle installation.

From v2.4.0, compare all 28 skills and four shared system documents against the v2.5.0 tag, and preserve your project's customizations and workflow state. Follow the [v2.5.0 upgrade guidance](docs/releases/v2_5_0.md#upgrade-from-v240).

From v2.3.0, v2.4.0 adds foundation-context reuse across all 28 skills. Follow the [v2.4.0 upgrade guidance](docs/releases/v2_4_0.md#upgrade-from-v230) to update all installed skills and shared system documents together.

From v2.2.0, v2.3.0 adds optional CI/CD setup assessment and requirements ownership. Compare all 28 skill folders and update the changed CLARIFY, BACKLOG, and PLAN consumers together with all four shared system documents from the same tagged revision, preserving local customizations. Read the [v2.3.0 upgrade guidance](docs/releases/v2_3_0.md#upgrade-from-v220). Existing unmarked briefs remain CLARIFY-owned; no ownership backfill or plan/design state conversion is required.

From v2.1.0, v2.2.0 strengthens TEST coverage, recovery, and completion rules. Compare and update the 27 skill folders and all four shared system documents from the same tagged revision, preserving local customizations. Read the [v2.2.0 upgrade guidance](docs/releases/v2_2_0.md#upgrade-from-v210), especially the stricter requirement blockers and test-only scope. No skill rename, plan/design format conversion, or new brief is required when none is associated.

From v2.0.0, v2.1.0 adds optional GitHub ticketing without renaming skills or changing existing plan/design state formats. Compare and update all 27 skill folders and the four shared system documents from one source revision, preserving local customizations. Read the [v2.1.0 upgrade guidance](docs/releases/v2_1_0.md#upgrade-from-v200); ticketing is optional, and existing work needs no ticket backfill.

From v1.1.0 or earlier, the v2 upgrade includes breaking changes: legacy engineering skill names have been replaced, and COMMIT now creates a Git commit by default. Follow the [v2.0.0 migration notes](docs/releases/v2_0_0.md#upgrade-from-v110) as well.

The implementation, debugging, hardening, and finalization skills now use the `turtle-engineer-<skill>` prefix. Use the [skill catalog](#skill-catalog) to identify the new names. Compare each corresponding legacy folder with the incoming version and carry forward any local customizations before replacing it with the renamed folder. Keep only the renamed copy of each affected skill, update the shared system documents from the same revision, and start a fresh Codex chat to rediscover the skills.

### Check Your Installation

After either installation option, start a fresh Codex chat in **your project** so it can discover the copied skills.

The v2.7.1 installation should follow this layout. The tree shows two examples and omits the other 28 skill folders.

```text
your-project/
|-- .agents/skills/
|   |-- turtle-agents/SKILL.md
|   |-- turtle-architecture/SKILL.md
|   `-- ...
`-- docs/
    |-- system/
    |   |-- workflow.md
    |   |-- design-workflow.md
    |   |-- state.md
    |   `-- rules.md
    `-- licenses/turtle-ai-LICENSE.txt
```

Paste this into Codex chat to check the installation without changing files:

```text prompt
Check my Turtle AI installation without modifying files. Confirm that all
30 turtle-* skill folders have a readable SKILL.md with a matching name,
and report whether those skills are available in this Codex session.
Check for workflow.md, design-workflow.md, state.md, and rules.md under
docs/system/, plus docs/licenses/turtle-ai-LICENSE.txt. Report missing
files or name conflicts. Do not run the skills or generate foundation files yet.
```

Resolve any missing files or conflicts before following [Set Up Your Project Foundation](#set-up-your-project-foundation). Installation does not create or refresh your project's `AGENTS.md`, `architecture.md`, or `repo_map.md`.

### How to Invoke a Skill

Enter skill requests in **Codex chat**, one at a time. For example:

```text
$turtle-agents
```

These are chat requests, not terminal commands. Codex also documents `/skills` as a way to select a skill; see [OpenAI's invocation guidance](https://developers.openai.com/blog/eval-skills). You can add context after the skill name, including the feature you want to work on.

## Set Up Your Project Foundation

Run these skills in order, waiting for each to finish:

| Order | Enter in Codex chat | Creates or refreshes |
| --- | --- | --- |
| 1 | `$turtle-agents` | `AGENTS.md`: repository rules and safety constraints. |
| 2 | `$turtle-architecture` | `architecture.md`: the current system blueprint. |
| 3 | `$turtle-repo-map` | `repo_map.md`: a navigation guide to important files and boundaries. |

After creating or changing `AGENTS.md`, begin a fresh Codex chat in the project before continuing so the repository instructions are loaded. For a Turtle-managed project, ask `$turtle-agents` to include the plan-step order, comprehension gate, and state ownership rules from `docs/system/rules.md` in its concise guardrails.

The foundation skills preserve valid existing content and update it incrementally. `$turtle-agents` can run before the other two documents exist. It creates uppercase `AGENTS.md`; if only legacy lowercase `agents.md` exists, it migrates its valid content to the canonical filename. If both exist, it stops for you to reconcile them. Other Turtle skills use lowercase only as a temporary fallback when uppercase is absent.

The foundation documents in **this Turtle repository describe Turtle itself**. Generate your project's versions from its own files instead of copying Turtle's versions. In an empty project, record unknowns honestly; these skills do not choose or scaffold an application stack. Refresh the documents after initial scaffolding and whenever rules, architecture, or repository structure materially change.

## Choose Your Workflow

Choose whether your feature needs design exploration first. Both paths lead to the same engineering workflow for implementation, review, and testing.

If you have a selected idea whose requirements are unclear, start with `$turtle-clarify`, for example `$turtle-clarify clarify classroom membership`. It asks one question at a time and saves a feature brief for your explicit requirements approval. Then invoke `$turtle-backlog` to create or reuse an item linked to that brief, followed by design work when needed or `$turtle-plan`. CLARIFY is optional; it stops before backlog, planning, and implementation. See the [requirements handoff](docs/system/workflow.md#requirements-handoff).

For CI/CD setup requirements, use `$turtle-ci-cd` after foundation setup, for example `$turtle-ci-cd assess CI/CD setup for this repository`. It assesses one repository or application/service, asks one question at a time, and saves choices in `docs/briefs/<feature_slug>_brief.md`. Resume with `$turtle-ci-cd resume docs/briefs/<feature_slug>_brief.md`, replacing the placeholder with the saved identity.

It respects existing CI and hosting. For GitHub without CI it recommends GitHub Actions for your confirmation; detailed support is GitHub Actions-first, with limits stated for other providers. Missing applicable hosting is a separate choice based on application needs, budget, and constraints, supported by current official documentation. It recommends automatic checks and a deliberate developer production release action; automatic production deployment requires explicit selection.

Explicitly approve the consolidated setup brief after blocking questions and critical evidence gaps are resolved. Then invoke `$turtle-backlog` separately with that same brief, followed by `$turtle-plan` and the implementation loop. Assessment writes only requirements: it does not configure pipelines, run checks or deployments, provision infrastructure, or retrieve secret values. Approval establishes intended outcomes, not a working setup or completed validation. See [CI/CD Setup Requirements](docs/guides/planning_workflow.md#cicd-setup-requirements) for scope, resumption, and ownership rules.

Once a backlog item exists, optionally use `$turtle-tickets` to create or reuse one GitHub Issue and save its verified link beneath that item. It may run before planning; an associated brief must be approved. Name the item or use one already unambiguously selected in the conversation; TICKETS asks when selection is unclear and never defaults to the first unchecked item.

| Enter in Codex chat | Result |
| --- | --- |
| `$turtle-tickets add classroom membership` | Create or reuse an Issue for that existing backlog item and save its association. |
| `$turtle-tickets preview add classroom membership` | Show the proposal or existing match without remote mutations or repository artifact writes. |

Existing Issues remain unchanged, and GitHub Project placement is manual. Run one ticket invocation per feature at a time; uncertain creation must be reconciled before another attempt. See [Optional GitHub Issue](docs/guides/planning_workflow.md#optional-github-issue) for destination selection, duplicate safeguards, recovery, and new-plan links.

### Path A: Design Workflow

Use this path when a feature changes a page, screen, user journey, or interaction and you want to explore design choices before implementation.

[Design Workflow](docs/system/design-workflow.md).

### Path B: Engineering Workflow

Use this path for backend work, internal refactors, maintenance, or UI changes where the intended design is already clear.

[Engineering Workflow](docs/guides/planning_workflow.md).

### Standalone Site QA

Use `$turtle-site-qa http://localhost:3000` to check a site in a real browser. The default run samples the starting page and up to three more pages from its navigation, then summarizes what it observed and which checks were blocked. [Site QA skill](.agents/skills/turtle-site-qa/SKILL.md).

### Standalone Deployment

Use `$turtle-deploy preview` to review the organization, app name, proposed files, and prerequisites for one local app. Use `$turtle-deploy deploy` to request its first Fly.io deployment. After you approve the reviewed actions, the skill prepares the approved files, creates the app, deploys the selected source, and checks the live version and health. [Deploy skill](.agents/skills/turtle-deploy/SKILL.md).

## What's Included

![Turtle AI overview with 30 skills, an optional design workflow, 5 implementation steps with debugging when needed, and 2 state systems.](assets/turtleAI.png)

- **30 skills in v2.7.1**, including standalone browser QA and first-time Fly.io deployment.
- **Optional requirements clarification** with an approved feature brief, confirmed glossary terms, and architectural decision records (ADRs) for significant tradeoffs.
- **CI/CD setup requirements** with confirmed platform, hosting, and release choices in an approved brief before separate implementation work.
- **Optional GitHub Issue creation/linking** for one selected backlog item, with verified reuse and a read-only preview.
- **Optional design workflow** to explore mockups and approve a direction before coding.
- **5-step implementation loop:** execute → verify → engineer checkpoint (understand the change) → test → plan step update. Debugging is conditional recovery, not an extra required step.
- **2 state systems:** design workflow progress and implementation-plan progress.

## Skill Catalog

Turtle AI v2.7.1 includes 30 project-local skills in `.agents/skills/`.

| Category | Skills |
| --- | --- |
| Foundation | `turtle-agents`, `turtle-architecture`, `turtle-repo-map` |
| Discovery | `turtle-ideate`, `turtle-clarify`, `turtle-ci-cd`, `turtle-backlog`, `turtle-tickets` (optional), `turtle-analyze` |
| Design (optional) | `turtle-design-next`, `turtle-design-audit`, `turtle-design-mockup`, `turtle-design-checkpoint` |
| Planning | `turtle-plan` |
| Implementation | `turtle-engineer-execute`, `turtle-engineer-verify`, `turtle-engineer-checkpoint`, `turtle-engineer-test`, `turtle-engineer-debug`, `turtle-engineer-plan-step-update` |
| Hardening | `turtle-engineer-security`, `turtle-engineer-performance` |
| Finalization | `turtle-engineer-backlog-update`, `turtle-engineer-document`, `turtle-engineer-add`, `turtle-engineer-commit`, `turtle-engineer-push`, `turtle-engineer-pull-request` (optional) |
| Standalone QA | `turtle-site-qa` |
| Standalone Deployment | `turtle-deploy` (optional) |

After feature finalization, invoke `$turtle-engineer-add` to stage reviewed files, `$turtle-engineer-commit` to create a commit, and `$turtle-engineer-push` to publish it, one at a time. Each invocation authorizes only its named action when scope is clear; `$turtle-engineer-push` authorizes pushing the current branch, including `main` or `master`, after its usual checks without another branch confirmation. **Changed behavior:** `$turtle-engineer-commit` previously prepared only a message; it now creates the commit by default. Request `$turtle-engineer-commit message only` for a draft without committing. See [Finalize the Feature](docs/guides/planning_workflow.md#finalize-the-feature) for the full sequence and checks.

For GitHub PR review, begin implementation on an appropriate feature branch, then optionally invoke `$turtle-engineer-pull-request` separately after push. Direct-push workflows remain supported. PR creation requires the existing completed gates and a clean branch whose published head matches the reviewed local commit. It returns an existing matching open PR unchanged and does not imply approval, passing CI, or merge.

| Enter in Codex chat | Result |
| --- | --- |
| `$turtle-engineer-pull-request` | Create a PR ready for review. |
| `$turtle-engineer-pull-request draft` | Create a draft after the same completion gates. |
| `$turtle-engineer-pull-request preview` | Prepare PR text and destination without creating or updating a PR. |

PR text drafting now belongs to `$turtle-engineer-pull-request preview`; commit-message drafting remains with `$turtle-engineer-commit message only`. PR preview may describe committed unpublished work with outstanding gates labeled, excluding uncommitted changes. Optional PR inspection/creation requires sufficient connected GitHub tools or authenticated GitHub CLI/API access. The [PR skill](.agents/skills/turtle-engineer-pull-request/SKILL.md) defines target resolution, templates, creation checks, and verification.

## Foundation and Workflow Files

Turtle's foundation and workflow files have distinct responsibilities:

| Location | Role |
| --- | --- |
| Root `AGENTS.md` | Concise repository guardrails loaded as Codex instructions. |
| Root `architecture.md` | Current system blueprint, boundaries, and ownership. |
| Root `repo_map.md` | Navigation guide to important files and protected paths. |
| `.agents/skills/*/SKILL.md` | Detailed procedure for one skill, loaded when that skill applies. |
| `docs/system/` | Shared workflow and state rules used across skills. |

Skill procedures define each phase's operational behavior. Repository files remain authoritative if architecture or navigation documentation becomes stale. Keep the foundation current as your project evolves.

## Current Limitations

Turtle is an instruction-based workflow carried out by Codex, with human review and file-based state. It does not mechanically enforce every gate or guarantee bug-free or secure code. Some gate evidence lives in the conversation, so a new chat may need to re-establish it. This source repository provides static validators, focused regression tests, and a CI workflow; hosted execution and merge enforcement still require the separate rollout. Automated checks do not establish contract/scenario correctness, and mockup previews depend on the tools available in your environment. See [architectural risks](architecture.md#known-risks) for the current maintenance concerns.

## Maintaining This Repository

Source maintainers can follow the [Repository Validation guide](docs/guides/repository_ci.md) to set up Python 3.13, run all four validators and their regression suite locally, and follow the protection/readback runbook. The [Repository CI workflow](.github/workflows/repository_ci.yml) defines the **Turtle repository CI** job for PRs targeting `main` and pushes to `main`, with a read-only token and failure-preserving checks. Publication, hosted validation, and required checks including administrator enforcement remain separate pending rollout work. Maintainers must inspect passing CI for the exact revision before manually publishing a release; this workflow does not automate or mechanically gate releases. Maintenance dependencies are separate from the material installed into your project, and all human workflow gates remain required.

## Documentation

The README is the starting guide. These documents explain the system and its detailed workflow rules:

- [Architecture](architecture.md)
- [Repository Map](repo_map.md)
- [Workflow Reference](docs/system/workflow.md)
- [Design Workflow](docs/system/design-workflow.md)
- [Engineering Workflow](docs/guides/planning_workflow.md)
- [Repository Validation](docs/guides/repository_ci.md)
- [State System](docs/system/state.md)
- [Global Rules](docs/system/rules.md)
- [v2.7.1 Release Notes and Upgrade Guide](docs/releases/v2_7_1.md)
- [v2.7.0 Release Notes and Upgrade Guide](docs/releases/v2_7_0.md)
- [v2.6.0 Release Notes and Upgrade Guide](docs/releases/v2_6_0.md)
- [v2.5.1 Release Notes and Upgrade Guide](docs/releases/v2_5_1.md)
- [v2.5.0 Release Notes and Upgrade Guide](docs/releases/v2_5_0.md)
- [v2.4.0 Release Notes and Upgrade Guide](docs/releases/v2_4_0.md)
- [v2.3.0 Release Notes and Upgrade Guide](docs/releases/v2_3_0.md)
- [v2.2.0 Release Notes and Upgrade Guide](docs/releases/v2_2_0.md)
- [v2.1.0 Release Notes and Upgrade Guide](docs/releases/v2_1_0.md)
- [v2.0.0 Release Notes and Upgrade Guide](docs/releases/v2_0_0.md)

## License

Turtle AI is licensed under the [MIT License](LICENSE). When copying or redistributing Turtle material, retain its copyright and license notice. The installation steps preserve a copy under `docs/licenses/` alongside your project's existing license.
