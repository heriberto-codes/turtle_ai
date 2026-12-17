# Pilot required checkpoint approval before merging

## Architecture grounding

Turtle’s Markdown skills keep the original evaluated exchange and PASS in the checkpoint conversation. GitHub owns pull requests, commit statuses, and branch enforcement. The pilot adds a maintainer-operated check at that boundary and leaves the existing checkpoint and plan gates in place. [Architecture](../../architecture.md#security-and-safety-model) · [Checkpoint evidence](../system/rules.md#checkpoint-pass-evidence)

## Approved requirements grounding

The [approved brief](../briefs/turtle_checkpoint_merge_gate_brief.md) applies only to pull requests into `codex/engineer-checkpoint-hardening`. A separate authorized maintainer must verify the original evidence and approve the exact revision. Missing, unverifiable, self-approved, or stale evidence keeps the gate blocked. Direct pushes must not bypass the gate. The pilot excludes `main`, adopting repositories, classrooms, and release or deployment changes.

## Tech stack

Use Python 3.13 and standard-library `unittest`, consistent with the repository’s maintenance tools. Use a dedicated GitHub App, GitHub’s pull-request and commit-status REST APIs, and a branch ruleset. The existing [repository CI workflow](../../.github/workflows/repository_ci.yml) remains the source of its current checks.

## Files impacted

- `scripts/ci/checkpoint_approval.py` for the maintainer-run status publisher.
- `tests/ci/test_checkpoint_approval.py` for offline publisher regressions.
- GitHub settings for `heriberto-codes/turtle_ai`, limited to the pilot App installation and the ruleset matching `refs/heads/codex/engineer-checkpoint-hardening`.

## Data and database changes

GitHub stores the approving review, revision, and status. The checkpoint conversation stays in its original location.

## API endpoints

Use GitHub’s existing [pull request](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request), [review](https://docs.github.com/en/rest/pulls/reviews#list-reviews-for-a-pull-request), and [commit status](https://docs.github.com/en/rest/commits/statuses#create-a-commit-status) endpoints. Turtle gains no server endpoints.

## Frontend components

The GitHub pull request shows the approval and required status.

## Implementation approach

1. The designated maintainer verifies the engineer’s identity and original evaluated answers and PASS against the proposed changes. The maintainer submits an approving GitHub review for the reviewed head SHA. The local publisher takes the PR number, reviewed base and head SHAs, and the verified engineer identity. It checks GitHub’s current target, author, revision, and approval from the designated reviewer. It rejects the PR author or checkpoint engineer as reviewer. The reviewer must confirm the original evidence before publishing.
2. Publish `Turtle checkpoint approval` from the dedicated App against the current GitHub test merge SHA after rechecking the reviewed base and head. The status links to the approving review and contains only the result. Use the test merge SHA to bind approval to the changes and base reviewed. GitHub’s ordinary stale-review setting is diff-based. Requiring the App’s status addresses a changed revision whose diff stayed the same. [Required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks#required-check-needs-to-succeed-against-the-latest-commit-sha) · [Stale review behavior](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-pull-request-reviews-before-merging)
3. Apply an active ruleset with the exact pilot ref, a required PR with one approval and stale-review dismissal, and the status bound to the observed App ID. Use strict required checks and an empty bypass list, and block force pushes and deletion. Preserve any effective rules. Read back both the saved ruleset and matching rules before relying on it. [Ruleset options](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) · [Rules API](https://docs.github.com/en/rest/repos/rules)

## Risks and edge cases

- If the base or head advances before publication, the merge candidate is missing, or GitHub’s response is ambiguous, leave the status unpublished. A different revision needs reapproval. Changed implementation, or evidence that the maintainer cannot verify, sends the engineer back through the checkpoint before approval.
- A commit status is associated with a SHA. Verify on GitHub that an earlier status, ordinary approval, or status from another source cannot clear a different PR or merge candidate. Stop rollout if the required current test merge status cannot be enforced. Do not fall back to a status on the head commit or to an unrestricted status source.
- A maintainer who can edit repository policy can change the protection itself. Capture active settings and GitHub’s merge decision as rollout evidence.

## Security concerns

Keep App credentials in the designated reviewer’s trusted local environment. Grant the App only pull-request read and commit-status write access on this repository. Keep credential values, transcripts, and private evidence out of PRs, status payloads, logs, and source control. The publisher runs from a reviewed checkout and does not execute code from the PR. The App’s status records the maintainer’s attestation.

## Testing strategy

- Run the existing repository CI regression suite and focused publisher tests against mocked GitHub responses. Cover missing or dismissed review, author or engineer self-approval, another reviewer, an out-of-scope target, missing merge SHA, an API failure, a head or base change during publishing, and a single successful write to the expected merge SHA.
- On an authorized disposable PR into the pilot branch, confirm GitHub blocks a missing check, an unsupported PASS or ordinary approval, an approval from another source, and approval for an earlier revision. Check a new head with an identical diff, a source change that requires a fresh checkpoint, and a second PR reusing the original head SHA. Confirm valid approval for the current merge candidate clears the checkpoint rule while other applicable checks still apply. Verify the exact ref and empty bypass list in the hosted ruleset and use read-only mergeability evidence. Record PR and status links and SHAs without copying the checkpoint conversation.

## Assumptions and unresolved questions

GitHub reports a public personal repository with administrative access. The pilot branch was found locally and was absent from the hosted branch search. GitHub returned no active ruleset rules for the pilot ref at planning time. Recheck hosted branch protection and matching rules after publication. Before enabling the rule, verify the assigned maintainer can inspect the original conversation, publish the reviewed pilot baseline with separate authorization, and confirm GitHub attributes the observed status to the pilot App. The [existing CI rollout guide](../guides/repository_ci.md#separate-publication-and-protection-rollout) describes the publication boundary. There are no open product requirements.

## Step-by-step plan

- [x] Implement the reviewer-operated publisher in `scripts/ci/checkpoint_approval.py` and its offline regression coverage in `tests/ci/test_checkpoint_approval.py`.
- [ ] Enable and validate the GitHub ruleset for `refs/heads/codex/engineer-checkpoint-hardening`, requiring the App-bound status from `scripts/ci/checkpoint_approval.py` and an approved pull request with no bypass actors.
