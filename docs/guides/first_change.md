# Make your first change with Turtle

Work through one small change from a backlog item to a checked plan step. This example shows how to stop an existing contact form from submitting when the email field is blank.

## Before you start

Open your project folder in Codex after installing Turtle and following the [foundation setup](../../README.md#set-up-your-project-foundation). You should have `AGENTS.md`, `architecture.md`, and `repo_map.md` in your project. Send each skill request as a separate message in **Codex chat**.

For this example, use a contact form you can run that currently submits with an empty email field. Know how to run the app and find its existing checks. If your project has no contact form, pick a comparable change with a result you can check. If the repository is empty, add or scaffold runnable project code first, then choose a change to practice on.

## Choose a backlog item

The **backlog** is the list of work in `docs/backlog.md`. If it already has a clear, unchecked item for your change, select it. If the item has an associated requirements brief, confirm the brief is approved before planning.

If you need an item for the contact form example, ask Turtle to clarify the behavior.

```text prompt
$turtle-clarify For feature_slug: blank_contact_email, clarify a change to my existing contact form. An empty or whitespace-only email should show a required-field message and stop submission. A valid email should still submit as before.
```

Answer Codex’s questions and review the brief it drafts at `docs/briefs/blank_contact_email_brief.md`. When it reflects what you want and the open questions are resolved, explicitly approve it in chat. You can say “I approve these requirements for `blank_contact_email`.” Once Codex records approval, use the approved brief to create the item.

```text prompt
$turtle-backlog Use the approved brief docs/briefs/blank_contact_email_brief.md.
```

Expect an unchecked item in `docs/backlog.md` with a link to that brief. Keep the exact item title for planning.

## Review the plan

Ask for a plan for your selected item. Replace the example title with the exact title in your backlog and use the feature slug returned for your work in the later prompts.

```text prompt
$turtle-plan Use the backlog item "Reject blank email in the contact form".
```

For the example, look for `docs/plans/blank_contact_email_plan.md`. Open the file and review the expected behavior and how you will check it. The first unchecked item is the **active step**. In this walkthrough, it is to prevent submission and show a required-field message when the email is blank.

```markdown
- [ ] Reject blank email before the contact form sends a request.
```

## Implement the active step

```text prompt
$turtle-engineer-execute feature_slug: blank_contact_email
```

Codex reports what it changed and where. Open the file it names and find the check that catches blank email before the form sends a request. The plan still shows `[ ]`.

## Verify the change

```text prompt
$turtle-engineer-verify feature_slug: blank_contact_email
```

Look for a **VERIFY PASS** for the active step. If verification finds a problem, resolve it through the scoped fix it recommends and verify again before continuing.

## Explain the change

```text prompt
$turtle-engineer-checkpoint feature_slug: blank_contact_email
```

Answer each question in chat using the implementation Codex reviewed. Here’s an example code-review question using an illustrative file path.

> In `src/contact_form.js`, how does `handleSubmit` stop a blank email from being submitted?

An answer could look like this.

> Confidence: High  
> Answer: In `src/contact_form.js`, `handleSubmit` trims the email before checking whether it’s empty. A value made of spaces counts as blank. The handler shows the required-field message and returns before it sends a request.

Use the actual file and logic from your project when you answer. Continue once the checkpoint issues an explicit **PASS** for the current step and implementation.

## Test the behavior

```text prompt
$turtle-engineer-test feature_slug: blank_contact_email
```

TEST starts with **Mode A**, a review of coverage. For this example, check that an empty email and a spaces-only email both show the required-field message and send no request, and that a valid email still submits through the usual path.

If existing coverage is sufficient, look for the results of the applicable checks. If Mode A identifies tests to add or update, send a follow-up in the same chat with that coverage review available.

```text prompt
$turtle-engineer-test Mode B for feature_slug: blank_contact_email. Use the Mode A findings above to implement the identified tests for the active step.
```

Continue when all required checks have actually run and passed and TEST reports no blockers. If a check fails or cannot run, keep the step unchecked and follow the [failure recovery guide](planning_workflow.md#when-something-fails).

## Mark the step complete

```text prompt
$turtle-engineer-plan-step-update feature_slug: blank_contact_email
```

Once the completion evidence is confirmed, reopen the plan. The active item you worked on now has an `[x]`. That completes your first plan step.

```markdown
- [x] Reject blank email before the contact form sends a request.
```
