"""Offline regressions for the pilot checkpoint approval publisher."""

from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call, patch


SCRIPT_DIRECTORY = Path(__file__).resolve().parents[2] / "scripts" / "ci"
sys.path.insert(0, str(SCRIPT_DIRECTORY))
try:
    import checkpoint_approval as approval
finally:
    sys.path.pop(0)


PR_NUMBER = 17
AUTHOR_ID = 101
ENGINEER_ID = 102
REVIEWER_ID = 103
REVIEW_ID = 78
BASE_SHA = "a" * 40
HEAD_SHA = "b" * 40
MERGE_SHA = "c" * 40
OTHER_SHA = "d" * 40
PULL_PATH = f"/pulls/{PR_NUMBER}"
PULL_READ = call("GET", PULL_PATH)
REVIEW_READ = call("GET", f"{PULL_PATH}/reviews?per_page=100&page=1")


def pull_request(*, branch="codex/engineer-checkpoint-hardening", base_sha=BASE_SHA,
                 head_sha=HEAD_SHA, merge_sha=MERGE_SHA):
    return {
        "number": PR_NUMBER,
        "state": "open",
        "draft": False,
        "merged": False,
        "base": {"repo": {"full_name": "heriberto-codes/turtle_ai"}, "ref": branch, "sha": base_sha},
        "head": {"sha": head_sha},
        "user": {"id": AUTHOR_ID},
        "mergeable": True,
        "merge_commit_sha": merge_sha,
    }


def approved_review(*, reviewer_id=REVIEWER_ID, base_sha=BASE_SHA, **overrides):
    return {
        "id": REVIEW_ID,
        "user": {"id": reviewer_id, "type": "User"},
        "state": "APPROVED",
        "commit_id": HEAD_SHA,
        "body": f"Turtle checkpoint PASS verified for base {base_sha} and head {HEAD_SHA}",
        **overrides,
    }


def github_with_responses(*responses):
    github = Mock(spec=approval.GitHub)
    github.request.side_effect = [(response, "") for response in responses]
    return github


class CheckpointApprovalTests(unittest.TestCase):
    def publish(self, github, reviewer_id=REVIEWER_ID):
        return approval.publish_approval(github, PR_NUMBER, BASE_SHA, HEAD_SHA, ENGINEER_ID, reviewer_id)

    def assert_approval_blocked(self, github, expected_reads, *, reviewer_id=REVIEWER_ID):
        with self.assertRaises(approval.ApprovalError):
            self.publish(github, reviewer_id)
        self.assertEqual(github.request.call_args_list, expected_reads)

    def test_author_and_checkpoint_engineer_cannot_approve(self):
        for reviewer_id in (AUTHOR_ID, ENGINEER_ID):
            with self.subTest(reviewer_id=reviewer_id):
                github = github_with_responses(pull_request(), [approved_review(reviewer_id=reviewer_id)])
                self.assert_approval_blocked(github, [PULL_READ], reviewer_id=reviewer_id)

    def test_approval_must_come_from_the_designated_maintainer(self):
        github = github_with_responses(pull_request(), [approved_review(reviewer_id=104)])
        self.assert_approval_blocked(github, [PULL_READ, REVIEW_READ])

    def test_missing_dismissed_ordinary_and_stale_reviews_are_rejected(self):
        cases = {
            "missing": [],
            "dismissed": [approved_review(state="DISMISSED")],
            "ordinary approval": [approved_review(body="Looks good to me")],
            "stale head": [approved_review(commit_id=OTHER_SHA)],
            "stale base with current head": [approved_review(base_sha=OTHER_SHA)],
        }
        for case, reviews in cases.items():
            with self.subTest(case=case):
                github = github_with_responses(pull_request(), reviews)
                self.assert_approval_blocked(github, [PULL_READ, REVIEW_READ])

    def test_out_of_scope_and_missing_merge_candidates_are_rejected(self):
        cases = {
            "different branch": pull_request(branch="main"),
            "missing test merge SHA": pull_request(merge_sha=None),
            "head used as test merge SHA": pull_request(merge_sha=HEAD_SHA),
        }
        for case, pull in cases.items():
            with self.subTest(case=case):
                github = github_with_responses(pull)
                self.assert_approval_blocked(github, [PULL_READ])

    def test_github_read_failure_leaves_approval_unpublished(self):
        with patch.object(approval, "HTTPSConnection") as https_connection:
            connection = https_connection.return_value
            response = connection.getresponse.return_value.__enter__.return_value
            response.status = 503

            with self.assertRaisesRegex(approval.ApprovalError, "HTTP 503"):
                self.publish(approval.GitHub("test-token"))

        connection.request.assert_called_once()
        self.assertEqual(connection.request.call_args.args[:2], ("GET", f"/repos/heriberto-codes/turtle_ai{PULL_PATH}"))

    def test_candidate_change_on_final_read_leaves_approval_unpublished(self):
        cases = {
            "base changed": pull_request(base_sha=OTHER_SHA),
            "head changed": pull_request(head_sha=OTHER_SHA),
            "test merge SHA changed": pull_request(merge_sha=OTHER_SHA),
        }
        for case, refreshed_pull in cases.items():
            with self.subTest(case=case):
                github = github_with_responses(pull_request(), [approved_review()], refreshed_pull)
                self.assert_approval_blocked(github, [PULL_READ, REVIEW_READ, PULL_READ])

    def test_valid_approval_publishes_once_to_the_test_merge_sha(self):
        expected_status = {
            "context": "Turtle checkpoint approval",
            "state": "success",
            "description": "Checkpoint PASS verified by the designated maintainer",
            "target_url": f"https://github.com/heriberto-codes/turtle_ai/pull/{PR_NUMBER}#pullrequestreview-{REVIEW_ID}",
        }
        github = github_with_responses(pull_request(), [approved_review()], pull_request(), expected_status)

        self.assertEqual(self.publish(github), MERGE_SHA)
        self.assertEqual(github.request.call_args_list, [
            PULL_READ,
            REVIEW_READ,
            PULL_READ,
            call("POST", f"/statuses/{MERGE_SHA}", expected_status),
        ])
