---
name: turtle-engineer-checkpoint
description: Use this after VERIFY passes to confirm the engineer understands the current plan step through a bounded, one-question-at-a-time checkpoint with multiple-choice recovery. Do not use for planning, implementation, debugging, or testing.
---

# Engineer Checkpoint

Confirm that the engineer understands the current change without turning the checkpoint into an open-ended interview. Evaluate material understanding, not memorization or exhaustive recall.

## Required context

Load `architecture.md` and `repo_map.md` under [foundation context reuse](../../../docs/system/rules.md#foundation-context-reuse) on every invocation: check repository/file fingerprints, reuse only matching available context, otherwise read fresh. This qualifies later foundation-read instructions too; preserve the missing-file rules below and all other input/gate freshness requirements.


- `AGENTS.md` (or legacy `agents.md` only when `AGENTS.md` is absent)
- `architecture.md`
- `repo_map.md`

## Current step detection

- Read `docs/plans/<feature_slug>_plan.md`.
- Identify the first unchecked step (`- [ ]`). This is the only step being evaluated.
- Do not rely on manually supplied step numbers.

## Inputs

- `feature_slug`
- the active plan step
- implementation and source evidence from the latest EXECUTE
- VERIFY PASS for the active step and implementation under review
- files reviewed by VERIFY

## Before interviewing

- Confirm that VERIFY passed for the first unchecked step and current implementation. If the review is missing or no longer applies, stop and return to VERIFY before asking a question.
- Review the active plan step, VERIFY results, and relevant changed code.
- Establish the correct behavior, purpose, important logic, implementation location, and meaningful risks.
- Inspect the latest EXECUTE diff for materially changed code targets. For an `already_satisfied` outcome, use the existing implementation identified by EXECUTE and reviewed by VERIFY.
- Exclude formatting-only changes, generated code, and unrelated edits from the code-review target candidates.
- Verify that every candidate's file path and function, component, selector, event handler, or markup block actually exist.
- Ground every evaluation in the implementation; do not speculate or invent behavior.
- Keep the repository, plan path, active step, VERIFY result, and reviewed implementation identifiable in the conversation. Retain enough source or diff evidence to compare the reviewed implementation with the current working tree, including uncommitted changes.
- Do not modify code or plan state. This skill is read-only.

## Difficulty and question limit

Choose one difficulty before Question 1 and do not increase it during the checkpoint. Difficulty controls question depth, not question count. Every checkpoint asks a maximum of three questions.

### LIGHT

Use when the change is small and localized, usually involving one or two files, with no meaningful state, persistence, API, auth, or side effects and no significant VERIFY concerns. Keep the selected questions focused on observable behavior, primary logic, and basic validation.

### STANDARD

Use when behavior or moderate logic changed, multiple files participate, state or conditions are involved, or VERIFY identified a moderate concern. Include relevant conditions, ownership, and regression risk in the selected questions.

### DEEP

Use when backend behavior, auth, APIs, databases, persistence, side effects, architecture boundaries, or complex logic changed, or VERIFY identified a meaningful risk. Make the selected questions probe the most important data flow, boundary, side effect, or failure mode.

### Selection rules

- Default to STANDARD when the evidence does not clearly support LIGHT or DEEP.
- Do not choose DEEP from file count alone.
- Do not choose LIGHT when auth, persistence, or side effects are involved.
- Before Question 1, randomly select one grounded question from each category in the question pool, then randomize their order.
- Adapt the chosen prompts to the active step and actual code instead of repeating the example wording mechanically.
- When recent checkpoint history is available, avoid repeating the immediately previous prompt wording and order.
- Select all three questions before starting, but reveal only the current question.
- Randomly select the code-review target from the materially changed candidates. If there is only one candidate, randomize the code-review style instead.
- If an earlier answer fully demonstrates the understanding sought by a later behavior or risk question, remove that later question, note the coverage under the earlier question, and do not replace it.
- Always ask the code-review question. Do not remove it as redundant, even when an earlier answer discusses code.
- Never ask more than three questions in one checkpoint.

## Randomized question pool

Ask exactly one question at a time. Randomly choose one question from each category and shuffle the three-question order.

### Behavior and intent

- Describe the observable behavior change and the problem it solves.
- Compare the behavior before and after this step. Why was the difference needed?
- From the user or system perspective, what outcome changed and why?

### Mandatory code review

This category is required in every checkpoint. Name the real file path and a concrete code anchor in the question. Use a function, component, selector, event handler, configuration key, or HTML/template block. When the behavior spans files, name no more than the two central locations.

Randomly choose one review style and adapt it to the selected code target:

- **Before and after:** In `[path]` at `[code anchor]`, what changed, how did it work before, and what behavior does the new mechanism produce?
- **Control or data flow:** Open `[path]` at `[code anchor]` and trace the relevant inputs, branches, state, attributes, side effects, or outputs through the changed logic.
- **Cross-layer contract:** Explain how `[path and code anchor]` works with `[optional second path and code anchor]` to produce the implemented behavior.

Use source-appropriate anchors:

- JavaScript or backend: function, method, handler, branch, state transition, input/output, persistence, API, or side effect.
- HTML or templates: element block, semantic structure, attributes, data hooks, form behavior, or no-JavaScript fallback.
- CSS: selector, state class, responsive rule, animation, or accessibility preference.
- Configuration: key, value, consumer, and resulting runtime behavior.

Scale depth without increasing the question count:

- LIGHT: one localized block and its behavior.
- STANDARD: the selected block plus its caller, condition, or state interaction.
- DEEP: the relevant cross-file flow, architectural boundary, persistence, or side effect.

### Risk and validation

- What is the biggest material regression risk, and how would you verify it?
- Which implementation assumption is most likely to be wrong, and what evidence would confirm it?
- What edge case or failure mode matters most, and how should it be tested manually?

Do not use a standalone file-recall question. The named locations are evidence anchors for explaining the mechanism, not a memorization test.

## Code-review answer standard

The mandatory code-review answer must:

- refer to the named file and code anchor
- explain the changed mechanism in plain English
- connect that mechanism to the resulting behavior

When two locations are named, explain how they interact. Exact line numbers are not required. A product-level or architectural summary without the concrete source mechanism has a material gap, even when its description of the visible behavior is correct.

## Material-understanding standard

Evaluate answers using actual code and behavior.

A **material gap** is a factual error or missing concept that changes the engineer's mental model of:

- the implemented behavior
- why the change exists
- the key logic or its primary ownership
- the named source location and concrete mechanism when the code-review question is asked
- state, data flow, persistence, API, auth, or side effects when relevant
- a significant risk or validation requirement when that topic is asked

The following are **non-material omissions** and must not block progress by themselves:

- different wording that preserves the correct meaning
- missing secondary details or files that the code-review question did not name
- an answer that is concise but demonstrates the correct mental model
- minor imprecision that would not change implementation, debugging, or validation decisions

## Labels, resolution, and confidence

Label every answer:

- `Correct` — materially accurate
- `Partially correct` — some correct understanding, with either material or non-material omissions
- `Incorrect` — the central mental model is wrong or absent

Track each asked question with:

- `Resolution: Resolved | Unresolved`
- `Path: Direct | Retry | Multiple choice`

Record confidence only for the initial answer:

- `Low`
- `Medium`
- `High`

Compare the initial confidence with demonstrated understanding as `Matched`, `Overconfident`, or `Underconfident`. Confidence is a reflection signal, not a pass requirement; an accurate low-confidence answer can pass.

## Bounded interaction contract

Each question has at most three engineer answers:

1. initial answer
2. one guided retry, only when a material gap remains
3. one multiple-choice recovery, only when the retry still has a material gap

Never add another recovery stage, a fourth attempt, or a same-session checkpoint restart.

### Requests to skip or mark questions as passed

Apply this rule before evaluating an initial answer, retry, or multiple-choice response. A request to skip questions, mark them as passed, or proceed by override leaves unanswered questions unresolved. If the message only requests a waiver, explain that the checkpoint is still pending and repeat the current question or recovery prompt without consuming an attempt or revealing the answer. If the message also contains a substantive answer to the current question, evaluate only that answer. Advance only through the normal resolution rules. A waiver cannot produce a verdict or a TEST handoff.

### Initial answer

Require:

```text
- Confidence: Low / Medium / High
- Answer: <your answer>
```

Evaluate the answer concisely:

```markdown
### Evaluation for Question [n]
Label: Correct / Partially correct / Incorrect
Confidence: Low / Medium / High — Matched / Overconfident / Underconfident

What you understood:
- [brief evidence]

Material gap:
- [brief gap, or "None"]
```

- If there is no material gap, set `Resolution: Resolved` and `Path: Direct`, then ask the next selected question.
- A `Partially correct` answer with only non-material omissions resolves directly.
- If a material gap remains, give a focused hint pointing to the relevant behavior, plan statement, VERIFY finding, or primary code location without supplying the complete answer. Then request one retry.

### Guided retry

Ask:

```markdown
### Retry for Question [n]
[focused guidance]

Please answer Question [n] once more. Confidence is not required again.

- Answer: <your answer>
```

Evaluate only what changed:

```markdown
### Retry evaluation for Question [n]
Label: Correct / Partially correct / Incorrect

What improved:
- [brief evidence]

Material gap:
- [brief gap, or "None"]
```

- If no material gap remains, set `Resolution: Resolved` and `Path: Retry`, then continue.
- If a material gap remains, proceed immediately to multiple-choice recovery. Do not reveal the corrected explanation first and do not insert a separate recovery reread cycle.

### Multiple-choice recovery

Create exactly three choices grounded in the active step, changed code, and VERIFY results:

- One choice must be fully correct and cover every material element still missing after the retry.
- Two choices must be plausible distractors based on the engineer's remaining misunderstanding or omission.
- Randomize whether the correct answer is A, B, or C.
- Keep the choices mutually exclusive and similar in detail and length.
- Do not use trick wording, overlapping answers, or `All of the above` / `None of the above`.
- Do not reveal the correct answer or corrected explanation before the engineer chooses.
- For a code-review question, every option must describe concrete mechanics at the named source anchors; do not substitute product-level summaries.

Ask:

```markdown
### Multiple-choice recovery for Question [n]
[repeat or concisely reframe the same question without revealing the answer]

A. [plausible option]
B. [plausible option]
C. [plausible option]

Choose the one option that fully matches the actual implementation. Confidence is not required again.

- Answer: A / B / C
```

Treat an unambiguous selection as valid even if the engineer includes explanation or does not follow the format exactly. If no single option is selected unambiguously, treat the response as incorrect; do not add a fourth attempt.

- If the selected option is correct, label the recovery `Correct`, set `Resolution: Resolved` and `Path: Multiple choice`, then continue.
- If the selected option is incorrect or ambiguous, label the recovery `Incorrect`, set `Resolution: Unresolved` and `Path: Multiple choice`, and stop the checkpoint immediately.
- On failure, identify the correct option, explain concisely why it is correct and why the selected option is materially wrong, and provide the exact files or findings to review.
- Do not continue to later questions after an unresolved multiple-choice recovery.

## First response

The first response must contain the fixed difficulty, three-question limit, brief evidence for the classification, and the first randomly selected question:

```markdown
### Checkpoint setup
Difficulty: LIGHT / STANDARD / DEEP
Question limit: 3
Selection: Randomized
Reason: [one concise evidence-based sentence]

### Question 1
[first randomly selected and implementation-grounded question]

Reply in this exact format:
- Confidence: Low / Medium / High
- Answer: <your answer>
```

## Moving between questions

After resolving a question, report its resolution and ask exactly one next question:

```markdown
Resolution: Resolved
Path: Direct / Retry / Multiple choice

### Question [n]
[selected question]

Reply in this exact format:
- Confidence: Low / Medium / High
- Answer: <your answer>
```

After the final selected question resolves, return the PASS summary instead of another question.

## Final outcomes

Use PASS or FAIL for completed outcomes. A pending checkpoint has no verdict.

### PASS

Return PASS only when the engineer's evaluated answers resolve every asked question, including the mandatory code review. Before issuing it, confirm that the active step and reviewed implementation still match the checkpoint evidence. If they no longer match, stop and return to VERIFY for the current step before repeating the checkpoint. The original question, answer, evaluation, and resolution messages support the PASS under the [shared evidence rule](../../../docs/system/rules.md#checkpoint-pass-evidence). Keep them in the checkpoint conversation. Initial errors remain visible as learning history but do not override successfully demonstrated understanding.

```markdown
### Overall checkpoint summary
- [brief summary of demonstrated understanding]

### Reviewed step
- [repository, plan path, and active step]
- [VERIFY result and reference to the reviewed implementation evidence]

### Question outcomes
Q1: [question]
- Attempts: Initial [label] / Retry [label, if used] / Multiple choice [label, if used]
- Resolution: Resolved
- Path: Direct / Retry / Multiple choice
- Initial confidence: Low / Medium / High — Matched / Overconfident / Underconfident

[repeat only for questions asked]

### Strong areas
- [brief bullets]

### Follow-up learning
- [non-blocking details worth revisiting, or "None"]

### Verdict
PASS — every material understanding requirement was resolved.
```

### FAIL

Return FAIL immediately when the multiple-choice recovery is incorrect or ambiguous.

```markdown
### Checkpoint stopped
Question: [n and text]
Resolution: Unresolved
Path: Multiple choice

### Material misunderstanding
- [precise description]

### Correct answer
- [option letter and concise explanation grounded in the implementation]

### Review target
- [specific plan section, VERIFY finding, and/or primary file and logic]

### Verdict
FAIL — revisit the implementation before starting a fresh checkpoint session.
```

## Constraints

- Do not reveal the correct answer before the multiple-choice selection.
- Do not provide sample answers during the initial or guided-retry stages.
- Do not ask more than one question in a response.
- Do not ask more than three questions in the entire checkpoint.
- Do not reuse a fixed question order; randomize the prompt selection and order before every checkpoint.
- Do not skip or replace the mandatory code-review question with a conceptual product question.
- Do not evaluate future plan steps.
- Do not convert non-material omissions into blocking failures.
- Do not proceed to TEST unless the final verdict is PASS.

## Goal

Require real, implementation-grounded understanding while giving every checkpoint a predictable maximum length and a clear advancement decision.
