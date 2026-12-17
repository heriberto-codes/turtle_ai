"""Publish a maintainer's verified checkpoint approval for the Turtle pilot."""

import argparse
from contextlib import closing
from dataclasses import dataclass
from http.client import HTTPException, HTTPSConnection
import json
import os
import re
import sys


REPOSITORY = "heriberto-codes/turtle_ai"
PILOT_BRANCH = "codex/engineer-checkpoint-hardening"
STATUS_CONTEXT = "Turtle checkpoint approval"
REVIEW_ATTESTATION = "Turtle checkpoint PASS verified"
SHA = re.compile(r"[0-9a-f]{40}")


class ApprovalError(Exception):
    """Required checkpoint or pull request evidence could not be confirmed."""


@dataclass(frozen=True)
class MergeCandidate:
    author_id: int
    sha: str


class GitHub:
    def __init__(self, token: str):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "turtle-checkpoint-approval",
            "X-GitHub-Api-Version": "2026-03-10",
        }

    def request(self, method: str, path: str, payload: dict | None = None) -> tuple[object, str]:
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        expected = 201 if method == "POST" else 200
        try:
            # A fixed HTTPS host and no redirect handling keep the token on GitHub's API.
            with closing(HTTPSConnection("api.github.com", timeout=15)) as connection:
                connection.request(method, f"/repos/{REPOSITORY}{path}", body, self.headers)
                with connection.getresponse() as response:
                    if response.status != expected:
                        raise ApprovalError(f"GitHub returned HTTP {response.status} for {method} {path}")
                    return json.loads(response.read()), response.getheader("Link", "")
        except (OSError, HTTPException, ValueError):
            raise ApprovalError(f"Could not confirm GitHub's response to {method} {path}") from None


def merge_candidate(github: GitHub, pr_number: int, base_sha: str, head_sha: str) -> MergeCandidate:
    pull, _ = github.request("GET", f"/pulls/{pr_number}")
    if not isinstance(pull, dict):
        raise ApprovalError("GitHub returned incomplete pull request details")
    try:
        number = pull["number"]
        state = pull["state"]
        draft = pull["draft"]
        merged = pull["merged"]
        base = pull["base"]
        repository = base["repo"]["full_name"]
        branch = base["ref"]
        current_base = base["sha"]
        current_head = pull["head"]["sha"]
        author_id = pull["user"]["id"]
        mergeable = pull["mergeable"]
        merge_sha = pull["merge_commit_sha"]
    except (KeyError, TypeError):
        raise ApprovalError("GitHub returned incomplete pull request details") from None

    if (number, repository, branch) != (pr_number, REPOSITORY, PILOT_BRANCH):
        raise ApprovalError("The pull request does not target the Turtle checkpoint pilot")
    if state != "open" or draft is not False or merged is not False:
        raise ApprovalError("Checkpoint approval requires an open, non-draft pull request")
    if (current_base, current_head) != (base_sha, head_sha):
        raise ApprovalError("The pull request base or head changed. Review the current revision")
    if type(author_id) is not int or author_id <= 0:
        raise ApprovalError("GitHub did not identify the pull request author")
    if (
        mergeable is not True
        or not isinstance(merge_sha, str)
        or SHA.fullmatch(merge_sha) is None
        or merge_sha in {base_sha, head_sha}
    ):
        raise ApprovalError("GitHub has no current test merge commit. Resolve conflicts or retry when it is ready")
    return MergeCandidate(author_id, merge_sha)


def review_summary(base_sha: str, head_sha: str) -> str:
    return f"{REVIEW_ATTESTATION} for base {base_sha} and head {head_sha}"


def checkpoint_review(github: GitHub, pr_number: int, base_sha: str, head_sha: str, reviewer_id: int) -> int:
    latest = None
    seen_reviews = set()
    page = 1
    while True:
        reviews, links = github.request("GET", f"/pulls/{pr_number}/reviews?per_page=100&page={page}")
        if not isinstance(reviews, list) or (page > 1 and not reviews):
            raise ApprovalError("GitHub returned an incomplete pull request review list")
        for review in reviews:
            if not isinstance(review, dict):
                raise ApprovalError("GitHub returned incomplete review details")
            review_id = review.get("id")
            if type(review_id) is not int or review_id <= 0 or review_id in seen_reviews:
                raise ApprovalError("GitHub returned an invalid or repeated review ID")
            seen_reviews.add(review_id)
            reviewer = review.get("user")
            if isinstance(reviewer, dict) and reviewer.get("id") == reviewer_id:
                if reviewer.get("type") != "User":
                    raise ApprovalError("Checkpoint approval requires the designated human reviewer")
                # GitHub lists reviews chronologically. Comments and drafts do not replace a decision.
                if review.get("state") not in ("COMMENTED", "PENDING"):
                    latest = review
        if 'rel="next"' not in links:
            break
        page += 1

    if latest is None or latest.get("state") != "APPROVED" or latest.get("commit_id") != head_sha:
        raise ApprovalError("The designated maintainer must approve the current pull request head")
    body = latest.get("body")
    if not isinstance(body, str) or body.strip() != review_summary(base_sha, head_sha):
        raise ApprovalError("The maintainer must submit a checkpoint approval for the current base and head commits")
    return latest["id"]


def publish_approval(
    github: GitHub,
    pr_number: int,
    base_sha: str,
    head_sha: str,
    engineer_id: int,
    reviewer_id: int,
) -> str:
    candidate = merge_candidate(github, pr_number, base_sha, head_sha)
    if reviewer_id in (candidate.author_id, engineer_id):
        raise ApprovalError("The pull request author or checkpoint engineer cannot approve this checkpoint")
    review_id = checkpoint_review(github, pr_number, base_sha, head_sha, reviewer_id)
    if merge_candidate(github, pr_number, base_sha, head_sha) != candidate:
        raise ApprovalError("The test merge candidate changed. Review the current revision")

    payload = {
        "context": STATUS_CONTEXT,
        "state": "success",
        "description": "Checkpoint PASS verified by the designated maintainer",
        "target_url": f"https://github.com/{REPOSITORY}/pull/{pr_number}#pullrequestreview-{review_id}",
    }
    status, _ = github.request("POST", f"/statuses/{candidate.sha}", payload)
    if not isinstance(status, dict) or any(status.get(field) != value for field, value in payload.items()):
        raise ApprovalError("GitHub did not confirm the checkpoint status. Inspect the pull request before retrying")
    return candidate.sha


def positive_id(value: str) -> int:
    if re.fullmatch(r"[1-9][0-9]*", value):
        return int(value)
    raise argparse.ArgumentTypeError("expected a positive integer")


def full_sha(value: str) -> str:
    if SHA.fullmatch(value):
        return value
    raise argparse.ArgumentTypeError("expected a full 40-character lowercase commit SHA")


def main() -> int:
    summary_template = review_summary("<base-sha>", "<head-sha>")
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "After inspecting the original checkpoint conversation and matching it to the reviewed changes, "
            f'approve the PR with the review summary "{summary_template}", using both full commit SHAs. '
            "Use trusted local configuration to set TURTLE_CHECKPOINT_REVIEWER_ID to the designated maintainer's "
            "GitHub account ID and TURTLE_CHECKPOINT_APP_TOKEN to the pilot App's installation token."
        ),
    )
    parser.add_argument("pr_number", type=positive_id, help="pilot pull request number")
    parser.add_argument("--base-sha", type=full_sha, required=True, help="reviewed base commit")
    parser.add_argument("--head-sha", type=full_sha, required=True, help="reviewed pull request head commit")
    parser.add_argument(
        "--engineer-id", type=positive_id, required=True, help="verified GitHub ID of the engineer who answered"
    )
    args = parser.parse_args()

    token = os.environ.get("TURTLE_CHECKPOINT_APP_TOKEN")
    if not token:
        parser.error("set TURTLE_CHECKPOINT_APP_TOKEN to the pilot App's installation token")
    try:
        reviewer_id = positive_id(os.environ.get("TURTLE_CHECKPOINT_REVIEWER_ID", ""))
    except argparse.ArgumentTypeError:
        parser.error("set TURTLE_CHECKPOINT_REVIEWER_ID to the designated maintainer's GitHub account ID")

    try:
        merge_sha = publish_approval(
            GitHub(token), args.pr_number, args.base_sha, args.head_sha, args.engineer_id, reviewer_id
        )
    except ApprovalError as exc:
        print(f"Checkpoint approval blocked: {exc}", file=sys.stderr)
        return 1
    print(f"Published {STATUS_CONTEXT} for PR #{args.pr_number} at test merge commit {merge_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
