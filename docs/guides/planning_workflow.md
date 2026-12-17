# Engineering Workflow

[Back to Choose Your Workflow](../../README.md#choose-your-workflow)

Use this path for backend work, internal refactors, maintenance, or other work that needs no design exploration.

The implementation, recovery, and finalization instructions below apply to both workflow paths.

## Getting Started

Complete [installation](../../README.md#install-turtle-in-your-project) and [foundation setup](../../README.md#set-up-your-project-foundation) in your own project before using this guide. Enter skill requests in Codex chat, one at a time.

If you need to understand existing code first, use `$turtle-analyze`. If you need grounded feature ideas, use `$turtle-ideate`. Analysis is useful when entering an unfamiliar repository or module; it is not required before every small change.

If you have one idea but its requirements are unclear, use `$turtle-clarify`, for example `$turtle-clarify clarify classroom membership`. It inspects relevant code, asks one question at a time, and saves a draft at `docs/briefs/<feature_slug>_brief.md`. Explicitly approve the consolidated requirements before handing the brief to backlog or planning. Confirmed project terms go into the existing glossary (default `glossary.md`); significant architectural tradeoffs go into decision records under `docs/adr/`. An ADR explains why a choice was made; it is not a backlog task.

For CI/CD setup requirements, use `$turtle-ci-cd` as described below. It belongs in Discovery before backlog and planning.

If you are starting work without design exploration, begin with [Choose a Backlog Item and Create a Plan](#choose-a-backlog-item-and-create-a-plan).

If the [Design Workflow](../system/design-workflow.md) has already created your plan, do not repeat backlog creation or planning. Review that plan, then continue to [Build One Plan Step at a Time](#build-one-plan-step-at-a-time). You can use the same entry point for any existing plan; if implementation has already started, first [resume from its recorded state](#resume-existing-work).

## CI/CD Setup Requirements

The [published v2.3.0 installation](../../README.md#install-turtle-in-your-project) contains 28 skills, including `turtle-ci-cd`. When upgrading from v2.2.0 or earlier, update the affected consumer skills and shared system documents together; do not add the skill alone to older contracts. See the [v2.3.0 upgrade guide](../releases/v2_3_0.md#upgrade-from-v220).

After foundation setup, select one repository-wide setup or one application/service. The skill inspects relevant source, documented commands, existing CI, hosting, and releases before asking focused questions one at a time. When several targets are plausible, it asks you to select one before writing target-specific requirements.

| Enter in Codex chat | Result |
| --- | --- |
| `$turtle-ci-cd assess CI/CD setup for this repository` | Assess one setup and start or reuse its requirements brief. |
| `$turtle-ci-cd assess CI/CD setup for the billing service` | Select that service, resolving any ambiguity before writing. |
| `$turtle-ci-cd pause and save the current setup discussion` | Save resolved choices and open questions in the draft, then stop. |
| `$turtle-ci-cd resume docs/briefs/billing_ci_cd_brief.md` | Resume that same brief's target, identity, decisions, and open questions. |

The service and brief filename are examples; use your selected target and saved path. The brief at `docs/briefs/<feature_slug>_brief.md` is the setup specification, with no separate specification file. New briefs record `requirements_owner: turtle-ci-cd`. Existing unmarked briefs remain CLARIFY-owned, as do explicit `requirements_owner: turtle-clarify` briefs; CI/CD subject matter never transfers ownership. Each authoring skill routes briefs owned by the other without edits. Unknown or conflicting ownership or identity requires reconciliation rather than a duplicate brief. See the [shared brief contract](../../.agents/skills/turtle-clarify/references/artifact_formats.md).

Existing CI and hosting choices are respected. For a GitHub repository without CI, the skill recommends GitHub Actions with project-specific reasons and asks for confirmation. Detailed support is GitHub Actions-first; other providers are recognized with explicit support limits rather than automatic migration. If deployment applies and no host is selected, application needs, budget, and constraints guide a separate hosting discussion and confirmed choice. Provider capabilities, costs, and material account restrictions need current official documentation and relevant project evidence; unavailable critical evidence keeps the brief draft.

The default recommendation is automatic checks and a deliberate developer production release action after required checks. Automatic production deployment requires your explicit selection. A manual release trigger and protected-environment reviewer approval are separate mechanisms whose applicable capabilities must be verified. The brief covers applicable checks/triggers, commands, builds/artifacts, environments/releases, credential names/purposes and permissions without values, costs, prerequisites, observable health checks, and recovery limits. Repositories without an application deployment can have CI-only requirements with non-applicable areas explained. Missing test/build commands remain visible implementation prerequisites when their intended behavior is defined; unknown critical requirements remain blockers.

Assessment permits safe, read-only repository inspection. It does not run tests, builds, installations, pipelines, releases, or rollbacks, retrieve secret values, or configure infrastructure. A documented command is evidence of configuration, not proof that it passes. The skill writes only its authorized brief, preserving choices across pauses and resumption.

Review the consolidated specification and explicitly approve that version after blocking questions and unverified critical assumptions are resolved. Individual choices and silence do not approve the whole brief. Material revisions return it to draft and clear current approval metadata. Approval records requirements; it does not prove working infrastructure, executed validation, deployment, or implementation completion.

After approval, the skill recommends BACKLOG and stops. Invoke each handoff separately, using the same brief and identity:

1. `$turtle-backlog use the approved brief docs/briefs/billing_ci_cd_brief.md` to create or reuse the linked item.
2. `$turtle-plan` with that selected backlog item to produce its implementation plan.
3. Follow [Build One Plan Step at a Time](#build-one-plan-step-at-a-time) for configuration, tests, and other scoped implementation work. Operational actions require their own authorization; the assessment does not authorize them.

Independent design approval remains required when a matching design workspace exists. See the [CI/CD skill](../../.agents/skills/turtle-ci-cd/SKILL.md) and its [setup guidance](../../.agents/skills/turtle-ci-cd/references/setup_specification.md) for the full assessment boundary.

## Choose a Backlog Item and Create a Plan

A **backlog** is the list of features you might build, stored in `docs/backlog.md`. A **plan** breaks one selected feature into small implementation steps. Turtle saves these and other **artifacts**—files produced by the workflow—inside your project.

1. If the feature is not already in the backlog, use `$turtle-backlog` with IDEATE output, an approved CLARIFY or CI/CD brief, or an approved design. Requirements discovery is optional, and an existing suitable backlog item can be used directly when no associated brief requires approval. For a brief-based feature, BACKLOG creates or reuses the matching item and links its approved brief beneath the checkbox title, preserving existing status.
2. Optionally run `$turtle-tickets` for that existing item to create or reuse a GitHub Issue before planning. See [Optional GitHub Issue](#optional-github-issue); a ticket is not required.
3. Run `$turtle-plan` with the selected backlog item. If you omit a selection, it chooses the first unchecked backlog item.
4. Review the resulting plan before starting implementation.

If no unchecked backlog item exists, planning stops. Add an appropriate item through the backlog phase before requesting a new plan.

For a brief-based handoff, planning reads that same approved brief and relevant ADRs, retains their links, and carries acceptance criteria into the approach and validation strategy. Draft or missing approval, blocking requirements questions, and unverified critical assumptions stop the handoff. BACKLOG and PLAN validate ownership and route revisions to the resolved authoring skill; absent owner metadata means legacy CLARIFY. Material brief revisions require renewed approval. Requirements approval does not approve design or implementation; resolve conflicts with existing design work before planning. CLARIFY and CI/CD recommend a next skill and stop, so invoke each phase separately.

### Optional GitHub Issue

Use `$turtle-tickets` when you want to share one existing backlog item as a GitHub Issue. Select it explicitly, or use the item already unambiguously selected in the conversation. With missing or ambiguous selection, the skill asks; unlike PLAN, it never defaults to the first unchecked item. A sufficiently detailed standalone item needs neither a brief nor a plan. If a brief is associated, including a matching unlinked brief, it must exist and record explicit approved requirements with no blockers. Missing essential scope or acceptance criteria requires clarification.

| Enter in Codex chat | Result |
| --- | --- |
| `$turtle-tickets` | Handle the conversation's uniquely selected existing item, or ask for selection. |
| `$turtle-tickets add classroom membership` | Create or reuse one Issue for that existing item and save its verified association. |
| `$turtle-tickets preview add classroom membership` | Inspect and show the destination, identity, proposed content or existing match, and intended association without remote mutations or repository artifact writes. |

A normal invocation authorizes that one create/reuse and association when requirements and destination are clear; it does not need another approval for the same action. Platform permissions still apply. The skill resolves the repository from current-project Git configuration, verifies it through GitHub, and asks when the destination is unclear. It prefers sufficient connected GitHub tools, with authenticated CLI/API fallback; missing access or capabilities stops the action without installing tools or changing authentication. Ticketing can precede implementation and does not require PR finalization gates, a clean checkout, or a published branch.

New Issues contain the grounded problem, scope, acceptance checklist, and available brief/plan references. Local-only artifacts are identified as local paths rather than presented as published links. TICKETS saves stable `Feature:` identity and verified `Ticket:` metadata beneath the selected backlog item, for example:

```markdown
- [ ] add classroom membership
  - Brief: [Approved requirements](briefs/classroom_membership_brief.md)
  - Feature: classroom_membership
  - Ticket: [#42](https://github.com/owner/repo/issues/42)
```

The example's repository and Issue number are placeholders; use the verified actual URL. Brief metadata is optional only when no associated brief exists. TICKETS preserves the original checkbox, title, status, brief link, and unrelated metadata. BACKLOG preserves the association when reusing the item. When PLAN creates a new plan, it includes an existing ticket link alongside requirements references. Neither skill requires a ticket, and TICKETS never edits existing plans or synchronizes their links. Ticket links and Issue closure do not approve requirements/design/implementation or complete Turtle checkboxes.

Duplicate checks verify saved links and exact feature markers across open and closed Issues, independently of titles or board placement. Similar titles alone require your confirmation. Multiple matches, conflicting identities, inaccessible links, or incomplete discovery stop creation for reconciliation. Moving an Issue to a GitHub Project manually does not make it new work. Existing Issues remain unchanged, including closed status; Project placement, labels, assignees, and milestones are manual. There is no background synchronization.

Use one active run per feature across chats and computers. A fresh pre-create recheck reduces races but provides no distributed lock or exactly-once guarantee. If creation may have succeeded without confirmation, reconcile through read-only evidence before any later creation attempt; never automatically retry creation, including through another tool. If an Issue is verified but saving its backlog link fails, preserve the Issue and use its reported URL to recover by reuse. Full success requires both GitHub Issue readback and saved local association readback; otherwise the result reports partial success or uncertainty. Each invocation reports and stops. See the [ticket skill](../../.agents/skills/turtle-tickets/SKILL.md) and [identity/recovery contract](../../.agents/skills/turtle-tickets/references/ticket_contract.md) for the full procedure.

### Plan Files

A **feature slug** is a short identifier used in filenames: `contact_form` uses lowercase words separated by underscores. Replace `<feature_slug>` in example paths with that identifier.

The plan is saved as `docs/plans/<feature_slug>_plan.md`. For example, a feature using `contact_form` has the path `docs/plans/contact_form_plan.md`.

When a requirements brief is associated, its recorded `feature_slug` supplies the shared identity for design and plan paths. For example, a backlog item titled `add classroom membership` linked to a brief with `feature_slug: classroom_membership` uses `classroom_membership_plan.md` and checks `docs/design/classroom_membership/`. Reconcile it with saved `Feature:` metadata, supplied slugs, and known artifact identities before choosing paths; conflicting or invalid identity stops planning. Without a brief, use a valid saved Feature identity when present and reconcile explicit input. Otherwise use an explicit slug, deriving one from the title only when neither exists. Renaming a title does not regenerate saved identity. Malformed or contradictory Ticket metadata also requires reconciliation rather than an invented replacement.

### Existing Design Work

If a matching design workspace exists, planning requires its explicit approval even when planning is invoked directly. Choosing this path does not bypass that requirement. See the [Design Workflow](../system/design-workflow.md#planning-handoff) for the approval and planning handoff rules.

## Build One Plan Step at a Time

If your repository uses pull request review, begin implementation on an appropriate feature branch following its branch conventions. Choose the branch before the first `$turtle-engineer-execute`; Turtle's finalization skills do not create or switch branches. Direct-push workflows remain supported.

A **plan step** is one small checkbox item in the feature's plan. The first unchecked `[ ]` item is the active step. Run each skill below separately for the same feature, and continue only when its required result is satisfied:

| Order | Enter in Codex chat | What happens |
| --- | --- | --- |
| 1 | `$turtle-engineer-execute` | Implements only the active step. |
| 2 | `$turtle-engineer-verify` | Reviews correctness, scope, and alignment with the plan; requires PASS. |
| 3 | `$turtle-engineer-checkpoint` | Checks your understanding through a short conversation; requires PASS. |
| 4 | `$turtle-engineer-test` | Reviews requirement-based coverage, then implements identified tests in a follow-up invocation when needed. Requires passing applicable validation and no unresolved blockers. |
| 5 | `$turtle-engineer-plan-step-update` | Checks completion evidence, then marks only that step `[x]` and identifies the next one. |

```text
EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> PLAN STEP UPDATE
```

For example, enter `$turtle-engineer-execute feature_slug: contact_form` to identify the feature. Keep using that slug for its later phases, especially when more than one feature has a plan.

`$turtle-engineer-test` starts with **Mode A**, a read-only review of the tests needed for this step. If it identifies tests to add or update, invoke it again with that review output and request **Mode B** to implement only those tests. Mode B requires actionable Mode A output. If existing coverage is sufficient, reuse it; Mode B is unnecessary. Each invocation reports and stops without automatically invoking the next skill.

The checkbox stays unchecked throughout implementation and validation. Only `$turtle-engineer-plan-step-update` marks it complete after the required gates pass. Repeat the loop for the next unchecked step until the plan has none left.

Implementation stops if the active step requires work outside its scope or conflicts with `architecture.md`. Update the plan to resolve the issue before continuing; do not silently expand the work.

> The engineer checkpoint asks at most three questions, one at a time, about the actual change. A material gap allows one guided retry, then one multiple-choice recovery. An unresolved recovery stops the checkpoint. A request to waive a question leaves it pending. TEST and PLAN STEP UPDATE require a verifiable PASS for the active step and implementation. See the [Engineer Checkpoint skill](../../.agents/skills/turtle-engineer-checkpoint/SKILL.md) for the full interaction rules.

### Review Coverage Against Requirements

TEST establishes expected results from the active plan and available approved requirements, following associated brief references in the plan or backlog. With no associated brief, a clear plan is sufficient. A missing, inaccessible, draft, or ambiguously approved associated brief is a blocker; it cannot be silently bypassed. Implementation and existing tests help identify setup, execution paths, and coverage, but their output alone does not establish the correct expectation. Existing tests can repeat an implementation mistake.

Mode A returns a compact coverage table linking each relevant behavior to its source, selected cases, expected results, mistakes caught, and existing coverage or exact test paths to update/add. For example, this synthetic row assumes an approved requirement allowing ages 18 and older; the paths illustrate artifacts in an adopting project:

| Relevant behavior | Requirement source | Selected cases | Expected results | Mistakes caught | Existing coverage / update / add / blocked |
| --- | --- | --- | --- | --- | --- |
| Minimum age | `docs/briefs/age_eligibility_brief.md`, acceptance criterion: ages 18 and older | Boundary: age 18 | Accepted | Code incorrectly requires age >18 | Add in `tests/test_age_eligibility.py` |

Select normal cases and relevant boundaries, invalid inputs, and failure states according to the active step's risks. Explain significant omissions and deferred cases; exhaustive categories and new testing tools are not required. See the [TEST skill](../../.agents/skills/turtle-engineer-test/SKILL.md) for the full output format.

If code rejects age 18, Mode A still selects the accepting test and Mode B implements it. Preserve that expectation, report the actual validation result, and route a failure through [failure recovery](#when-something-fails). TEST stops before changing feature logic, including changes needed for testability. Do not weaken expectations, remove assertions, or skip relevant cases solely to obtain a pass. An incorrect test may be corrected when intended requirements justify the correction; observed output alone is insufficient.

If whitespace-only username behavior is unspecified, request clarification before writing that case's expectation. If the plan requires an 8-character password minimum while its approved brief requires 12, cite both and request reconciliation without choosing either threshold. Unaffected cases with clear expectations may proceed, but TEST completion remains blocked. Requirements and plan revisions belong to their owning skills; TEST does not rewrite those artifacts. If resolution changes coverage, refresh Mode A before Mode B implements the affected cases.

Run applicable existing checks and report actual commands/checks, outcomes, failures, execution limitations, and unresolved expectations. Label manual walkthroughs separately from executed automated checks. Reviewed coverage or implemented tests alone do not complete TEST. Failed results, required checks that could not run, unresolved expectations/conflicts, and associated-brief blockers prevent TEST completion and PLAN STEP UPDATE even when every executed test passes.

## When Something Fails

Stop advancing the step. If the cause is unclear, use `$turtle-engineer-debug` in **Mode A** with the full failure output to diagnose it. Follow its recommended repair route:

| Finding | Next action |
| --- | --- |
| Incorrect code or a mismatch with the plan | Apply the scoped fix through the recommended EXECUTE debug/verify-fix mode. |
| Incorrect or missing tests | Return to TEST review and the identified test implementation work. Justify corrections from requirements and preserve correct failing expectations. |
| Missing/conflicting expectations or associated-brief approval/access blockers | Request clarification/reconciliation through the requirements or plan owner. Continue only unaffected TEST work; refresh Mode A if resolution changes coverage before Mode B. Keep completion blocked. |
| Cause remains unclear or mixed | Continue diagnosis and report missing evidence before applying a fix. |
| A misunderstanding at the checkpoint | Work through the checkpoint's explanation and recovery questions; investigate code if the misunderstanding exposes an implementation problem. |

Use DEBUG when a failure needs diagnosis. Code fixes return through VERIFY, ENGINEER CHECKPOINT, and TEST. Test fixes require fresh applicable validation and [checkpoint evidence](../system/rules.md#checkpoint-pass-evidence) that still applies to the reviewed implementation. Resolve failed gates before running PLAN STEP UPDATE.

See the [Workflow Reference](../system/workflow.md) for test/debug modes and the [State System](../system/state.md) for completion rules.

## Resume Existing Work

When you return in a new chat, name the feature slug and ask Codex to read `docs/plans/<feature_slug>_plan.md`, report the active step, and identify missing gate evidence without changing files. Codex can reuse a checkpoint PASS if it can independently access the original exchange and verify the answers and result for that step and implementation. If all you have is a pasted transcript or screenshot, repeat ENGINEER CHECKPOINT. Start with VERIFY if its review is missing or stale.

For example, replace the feature slug and plan path with your own:

```text prompt
For feature_slug: contact_form, read docs/plans/contact_form_plan.md. Report the active step and identify missing gate evidence without changing files.
```

If the first unchecked step already appears implemented, `$turtle-engineer-execute` may report `already_satisfied` without editing code. This does not complete the step: VERIFY must review the existing implementation, the engineer checkpoint must PASS, and TEST must complete with applicable validation results before `$turtle-engineer-plan-step-update` can mark it `[x]`.

If no unchecked plan steps remain, proceed to [Finalize the Feature](#finalize-the-feature).

## Finalize the Feature

After all plan steps are complete:

1. Run `$turtle-engineer-security` to review security risks and `$turtle-engineer-performance` for relevant performance risks. Address findings through the appropriate workflow before finalizing.
2. Run `$turtle-engineer-backlog-update` to mark the matching backlog item complete.
3. Run `$turtle-engineer-document` to record the completed feature in `docs/features/<feature_slug>.md`.
4. Run `$turtle-engineer-add` to inspect and stage only the reviewed files for this work.
5. Run `$turtle-engineer-commit` to review the staged changes, prepare the message, create one commit, and verify it.
6. Run `$turtle-engineer-push` to inspect the destination and all outgoing commits, push the current branch, and verify the remote result.
7. If your repository uses GitHub PR review, optionally run `$turtle-engineer-pull-request` to create a PR ready for review or return an existing matching open PR unchanged.

Invoke the finalization skills separately: `$turtle-engineer-add` → `$turtle-engineer-commit` → `$turtle-engineer-push` → optional `$turtle-engineer-pull-request`. Each invocation authorizes its own action when scope is clear; the skill reports the intended operation, performs it, reports the result, and stops. It asks when scope or the destination is ambiguous. Platform permission prompts still apply. None of these skills completes workflow gates or marks plan/backlog items complete.

`$turtle-engineer-add` preserves unrelated staging and working-folder edits, asking before staging mixed-purpose changes. `$turtle-engineer-commit` stops for empty or unrelated staging and leaves unstaged edits untouched. **Changed behavior:** a normal `$turtle-engineer-commit` now creates the commit; it previously prepared text only. Request `$turtle-engineer-commit message only` to draft a message without changing Git state.

`$turtle-engineer-push` requires a clean working folder and an attached branch. It uses the configured upstream, or `origin` with the current branch name when no upstream exists and the destination is clear. Invoke `$turtle-engineer-push` once to authorize pushing the current branch after its usual checks, including when the local branch or destination is `main` or `master`; no extra branch confirmation is required. A differently named configured upstream remains the destination. Ambiguous or conflicting destinations still require clarification, preview-only requests remain read-only, and platform permissions still apply. The skill stops on a rejected push or conflicting history rather than repairing it. It never force-pushes, pushes tags or all branches, opens a PR, or publishes a release.

### Optional GitHub Pull Request

`$turtle-engineer-pull-request` requires the same completed gates, a clean attached branch, and fresh evidence that the published head matches the reviewed local commit. It resolves the head and base separately, including forks and differently named upstream branches, and reviews the whole proposed change. It follows your PR template when present and describes only observed validation. An existing exact matching open PR is returned without changing its text or draft status.

| Enter in Codex chat | Result |
| --- | --- |
| `$turtle-engineer-pull-request` | Create a PR ready for review. |
| `$turtle-engineer-pull-request draft` | Create a draft after the same completion gates. |
| `$turtle-engineer-pull-request preview` | Prepare PR text and destination without creating or updating a PR. |

PR drafting now belongs to this skill; use preview instead of asking `$turtle-engineer-commit` for a PR summary. Preview can describe committed changes before push, labeling unpublished work and outstanding gates and excluding uncommitted changes. It does not establish readiness.

Use sufficient connected GitHub tools or authenticated GitHub CLI/API access. The skill does not install tools, push commits, create branches or forks, change existing PRs, merge, or enable auto-merge. If work is already published to the base branch or there is no proposed diff, it stops without repairing history. Creation failures stop; an uncertain result permits a read-only lookup, never an automatic second creation attempt. The skill verifies the resulting PR and reports its link and status. Review, CI, approval, and merging follow your repository's process; PR creation does not imply any of them passed.

## If You Get Stuck

| Situation | What to do |
| --- | --- |
| Turtle skills are missing | Confirm you opened your project, copied each skill into `.agents/skills/<skill-name>/SKILL.md`, and started a fresh Codex session. Repeat the [installation check](../../README.md#check-your-installation). |
| A foundation file is missing | Run the missing foundation skill in [setup order](../../README.md#set-up-your-project-foundation). Do not copy Turtle's own blueprint into your project. |
| Turtle pauses for approval | Reply with the requested confirmation, selection, or revision. For design, include it with the next `$turtle-design-next` request; see the [Design Workflow](../system/design-workflow.md#automated-mode). |
| A review, checkpoint, or test fails | Keep the step unchecked and follow [failure recovery](#when-something-fails). |
| You return in a new chat | Follow [Resume Existing Work](#resume-existing-work) to identify the active step and missing gate evidence before continuing. |
| A CI/CD setup discussion is unfinished | Invoke `$turtle-ci-cd resume` with its saved brief path; preserve the same target and identity. See [CI/CD Setup Requirements](#cicd-setup-requirements). |
| Design work is already in progress | Run `$turtle-design-next` with its slug to resume from recorded design state. If several workspaces exist, name the one you want. See the [Design Workflow](../system/design-workflow.md#automated-mode). |

## References

- [Workflow Reference](../system/workflow.md): the full phase sequence and test/debug modes.
- [State System](../system/state.md): active-step detection, reconciliation, and completion rules.
- [Global Rules](../system/rules.md): shared workflow invariants.
- [Choose Your Workflow](../../README.md#choose-your-workflow): return to the README.
