# Requirements-grounded Turtle tests

status: approved
feature_slug: turtle_test_requirements
approved_on: 2026-12-01
approval_note: User explicitly approved the consolidated requirements with "I approve these requirements" after reviewing scope, acceptance criteria, constraints, and the resolved clarification decisions.

## Goal and users

Help engineers using `turtle-engineer-test` obtain tests that validate intended requirements and detect implementation mistakes, including relevant edge cases. The user selected this improvement during clarification on 2026-12-01.

## Scope

- Ground expected test results in the active plan and approved requirements when available.
- Identify relevant boundary cases, invalid inputs, and failure states within the active step.
- Prevent test expectations from being weakened merely to make failing tests pass.
- Make coverage choices reviewable through a compact TEST mode A table.

## Exclusions

- Feature logic changes during TEST.
- Changes to Turtle's workflow order or plan completion ownership.
- Exhaustive edge-case enumeration or a new testing framework/tooling requirement.
- Implementation, backlog creation, and planning during this clarification.

## Behavior and ownership

Current behavior: TEST mode A reviews coverage; mode B implements the identified tests. The current skill asks for edge cases and failure states, but also says to base tests on actual implementation. Its inputs do not explicitly include approved requirements. DEBUG already distinguishes implementation problems from test problems.

Requested behavior: expected results should reflect intended requirements rather than automatically reproduce observed implementation behavior.

Use the active plan and approved requirements when available to establish expected results. An approved brief is not newly mandatory for workflows that do not have one. Use implementation code to understand setup and execution paths, not as the sole justification for intended results.

When implementation clearly contradicts an unambiguous approved requirement, TEST mode A identifies the requirement-based test and mode B implements it. Report the resulting failure and route the implementation issue through the existing recovery workflow; do not change feature logic or weaken the expected result. The user explicitly selected this behavior during clarification.

When requirements leave an expected edge-case result unspecified, TEST may continue with clear cases. Flag the unresolved case and ask for clarification before writing its expectation. TEST completion remains blocked until the missing requirement is resolved. Do not infer the intended result solely from current code. The user explicitly selected this behavior during clarification.

When the active plan and approved requirements disagree, flag the conflict and require reconciliation rather than automatically favoring either source. Unaffected tests may proceed, but the conflicting expectation and TEST completion remain blocked until the requirements agree. The user explicitly selected this behavior during clarification.

TEST mode A provides a compact coverage table mapping each relevant behavior to its requirement source, selected normal/boundary/failure cases, expected results, and the mistake each test would catch. Briefly explain significant omissions. Select cases relevant to the active step's risks rather than requiring every possible edge case. The user explicitly selected this evidence format during clarification.

Do not weaken an expected result, remove an assertion, or skip a relevant case solely to make tests pass. Corrections to incorrect tests must be justified by intended requirements rather than by the implementation's observed output; retain the existing DEBUG distinction between test issues and implementation issues.

TEST remains scoped to the first unchecked plan step and owns test changes only. The plan step remains unchecked throughout validation.

## Acceptance criteria

- Test expectations are grounded in the active plan and available approved requirements.
- With no associated requirements brief, a sufficiently clear active plan can ground expected results; this improvement does not require creating a brief for every existing workflow.
- Coverage considers relevant boundaries, invalid inputs, and failure states for the active step.
- Mode A returns a compact coverage table containing requirement sources, selected cases, expected results, and mistakes caught, with explanations for significant omissions. It stays scoped to relevant risks and does not require exhaustive case enumeration.
- A failing test is not weakened solely to obtain a passing result.
- An expectation changed to correct a test is supported by requirements; current implementation output alone does not justify the change. Assertions and relevant cases are not removed or skipped solely to get a passing result.
- Given a requirement allowing ages 18 and older and code allowing only ages over 18, mode A identifies a test expecting age 18 to be accepted, and mode B implements that test. The failure is reported and the code issue follows existing recovery routing; TEST does not change the expected result to rejection.
- Given username validation without a specified result for whitespace-only input, TEST can proceed with clear cases, reports the missing expectation, and asks for clarification before writing that case. It does not claim completion while the question remains unresolved.
- Given a plan requiring an 8-character password minimum and an approved brief requiring 12, TEST reports the conflict without choosing a threshold. Unaffected tests may proceed, but the conflicting expectation and TEST completion remain blocked pending reconciliation.
- TEST does not change feature logic or workflow completion state.

## Constraints

- Preserve `EXECUTE -> VERIFY -> ENGINEER CHECKPOINT -> TEST -> DEBUG if needed -> PLAN STEP UPDATE`.
- Preserve TEST's test-only scope and separate review and implementation modes.
- Shared contract changes must remain consistent across affected skills and system documentation.
- This brief records proposed requirements, not implemented changes.

## Open questions

None. The user explicitly approved the consolidated requirements on 2026-12-01.

## References

- [TEST skill](../../.agents/skills/turtle-engineer-test/SKILL.md)
- [DEBUG skill](../../.agents/skills/turtle-engineer-debug/SKILL.md)
- [Workflow and TEST modes](../system/workflow.md)
- [Shared rules](../system/rules.md)
- [Architecture](../../architecture.md)
- [Repository map](../../repo_map.md)
