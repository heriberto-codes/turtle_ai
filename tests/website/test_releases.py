"""Release selection and pre-deploy checks against fixture GitHub and site responses.

Expectations come from the plan's Release selection and publication section
and the approved brief's stable-release and downgrade criteria.
"""

from email.message import Message
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/website"))
try:
    import releases
finally:
    sys.path.pop(0)


REPOSITORY = "example/turtle"
API = "https://api.github.com/repos/example/turtle"
SITE = "https://docs.example.invalid"
PROVENANCE = SITE + "/build_info.json"
COMMIT = "a" * 40
OTHER_COMMIT = "b" * 40
ANNOTATION = "c" * 40


def release(tag="v2.10.0", release_id=10, **fields):
    return {
        "tag_name": tag, "id": release_id, "draft": False, "prerelease": False,
        "published_at": "2026-12-05T12:00:00Z", "target_commitish": "main", **fields,
    }


def page_url(number):
    return f"{API}/releases?per_page=100&page={number}"


def link(number, relation):
    return f'<https://api.github.com/repositories/123/releases?per_page=100&page={number}>; rel="{relation}"'


def response(data, *links):
    body = BytesIO(json.dumps(data).encode("utf-8"))
    body.status = 200
    body.headers = Message()
    for value in links:
        body.headers.add_header("Link", value)
    return body


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.github = releases.GitHubReleases(REPOSITORY)
        self.responses = {}
        opener = self.enterContext(patch.object(releases, "build_opener"))
        self.open = opener.return_value.open
        self.open.side_effect = self.open_fixture

    def open_fixture(self, request, *, timeout):
        entry = self.responses[request.full_url]
        if isinstance(entry, Exception):
            raise entry
        return entry

    def arrange_latest(self, tag="v2.10.0", release_id=10, commit=COMMIT):
        latest = release(tag, release_id)
        self.responses[page_url(1)] = response([latest])
        self.responses[f"{API}/git/ref/tags/{tag}"] = response({
            "ref": f"refs/tags/{tag}", "object": {"type": "commit", "sha": commit},
        })
        return latest

    def select(self, publication, *, action="published", event_name="release"):
        return releases.select_for_event(self.github, event_name, {
            "action": action, "repository": {"full_name": REPOSITORY}, "release": publication,
        })

    def revalidate(self, **options):
        return releases.revalidate(self.github, 10, "v2.10.0", COMMIT, SITE,
                                   **options)

    def test_discovery_paginates_and_selects_highest_eligible_semantic_version(self):
        self.responses[page_url(1)] = response([
            release("v2.9.0", 9, published_at="2026-12-06T12:00:00Z"),
            release("v9.0.0", 90, draft=True, published_at=None),
            release("v8.0.0", 80, prerelease=True),
            release("v7.0.0-beta.1", 70),
            release("v6.0.0-rc.1", 60),
        ], link(2, "next"), link(2, "last"))
        self.responses[page_url(2)] = response([release()])
        self.assertEqual(self.github.latest(), releases.Release(10, "v2.10.0", (2, 10, 0)))
        self.assertEqual([call.args[0].full_url for call in self.open.call_args_list],
                         [page_url(1), page_url(2)])

    def test_discovery_rejects_duplicate_ids_and_equal_precedence_across_pages(self):
        for other in (release("v2.9.0"), release("2.10.0", 20), release("v2.10.0+build.1", 20)):
            with self.subTest(other=other):
                self.responses[page_url(1)] = response([release()], link(2, "next"))
                self.responses[page_url(2)] = response([other])
                with self.assertRaisesRegex(releases.ReleaseError, "duplicate releases or equal-precedence"):
                    self.github.latest()

    def test_discovery_rejects_incomplete_or_contradictory_pagination(self):
        for links, second_page, diagnostic in (
            ((link(2, "last"),), None, "inconsistent .* pagination"),
            ((link(2, "next"), link(3, "last")), [release()], "inconsistent .* pagination"),
            ((link(2, "next"),), [], "incomplete release list"),
        ):
            with self.subTest(links=links):
                self.responses[page_url(1)] = response([release("v2.9.0", 9)], *links)
                if second_page is not None:
                    self.responses[page_url(2)] = response(second_page)
                with self.assertRaisesRegex(releases.ReleaseError, diagnostic):
                    self.github.latest()

    def test_discovery_requires_explicit_eligibility_and_accessible_release_evidence(self):
        missing_flag = release()
        del missing_flag["prerelease"]
        for entries, diagnostic in (
            ([missing_flag], "explicit draft and prerelease flags"),
            ([release(published_at=None)], "publication timestamp"),
            ([release(prerelease=True)], "no eligible stable releases"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.responses[page_url(1)] = response(entries)
                with self.assertRaisesRegex(releases.ReleaseError, diagnostic):
                    self.github.latest()
        self.responses[page_url(1)] = URLError("fixture API unavailable")
        with self.assertRaisesRegex(releases.ReleaseError, "GitHub releases"):
            self.github.latest()

    def test_selection_skips_ineligible_and_older_events(self):
        for publication, options in (
            (release(), {"event_name": "push"}),
            (release(), {"action": "edited"}),
            (release(draft=True), {}),
            (release(prerelease=True), {}),
            (release("v3.0.0-rc.1"), {}),
        ):
            with self.subTest(publication=publication, options=options):
                self.assertEqual(self.select(publication, **options)["decision"], "skip")
        self.open.assert_not_called()

        self.arrange_latest()
        self.assertEqual(self.select(release("v2.9.0", 9))["decision"], "skip")
        self.assertEqual([call.args[0].full_url for call in self.open.call_args_list], [page_url(1)])

    def test_selection_resolves_lightweight_and_annotated_refs_to_commits(self):
        for annotated in (False, True):
            with self.subTest(annotated=annotated):
                latest = self.arrange_latest()
                if annotated:
                    self.responses[f"{API}/git/ref/tags/v2.10.0"] = response({
                        "ref": "refs/tags/v2.10.0", "object": {"type": "tag", "sha": ANNOTATION},
                    })
                    self.responses[f"{API}/git/tags/{ANNOTATION}"] = response({
                        "sha": ANNOTATION, "object": {"type": "commit", "sha": COMMIT},
                    })
                self.assertEqual(self.select(latest), {
                    "decision": "build", "release_id": 10, "release": "v2.10.0", "commit": COMMIT,
                })

    def test_selection_refuses_missing_or_inconsistent_tag_refs(self):
        url = f"{API}/git/ref/tags/v2.10.0"
        for ref, diagnostic in (
            (HTTPError(url, 404, "Missing", {}, BytesIO()), "GitHub tag reference: HTTP 404"),
            (response({"ref": "refs/tags/v2.9.0"}), "does not match the selected release"),
            (response({"ref": "refs/tags/v2.10.0", "object": {"type": "commit", "sha": "a" * 7}}),
             "invalid Git object"),
        ):
            with self.subTest(diagnostic=diagnostic):
                latest = self.arrange_latest()
                self.responses[url] = ref
                with self.assertRaisesRegex(releases.ReleaseError, diagnostic):
                    self.select(latest)

    def test_revalidation_deploys_unchanged_candidate_when_served_version_is_older(self):
        self.arrange_latest()
        self.responses[PROVENANCE] = response({"release": "v2.9.0", "commit": OTHER_COMMIT})
        self.assertEqual(self.revalidate(), {
            "decision": "deploy", "release_id": 10, "release": "v2.10.0", "commit": COMMIT,
        })

    def test_verified_empty_app_deploys_without_requesting_public_provenance(self):
        self.arrange_latest()
        self.assertEqual(self.revalidate(verified_empty_app=True), {
            "decision": "deploy", "release_id": 10, "release": "v2.10.0", "commit": COMMIT,
        })
        self.assertEqual([call.args[0].full_url for call in self.open.call_args_list], [
            page_url(1), f"{API}/git/ref/tags/v2.10.0",
        ])

    def test_verified_empty_app_still_skips_superseded_releases(self):
        self.arrange_latest("v2.11.0", 11, OTHER_COMMIT)
        self.assertEqual(self.revalidate(verified_empty_app=True)["decision"], "skip")

    def test_verified_empty_app_still_rejects_moved_tags(self):
        self.arrange_latest(commit=OTHER_COMMIT)
        with self.assertRaisesRegex(releases.ReleaseError, "tag commit changed"):
            self.revalidate(verified_empty_app=True)

    def test_revalidation_skips_superseded_candidates_and_repeated_publications(self):
        self.arrange_latest("v2.11.0", 11, OTHER_COMMIT)
        self.assertEqual(self.revalidate()["decision"], "skip")
        for served_tag, served_commit in (("v2.11.0", OTHER_COMMIT), ("v2.10.0", COMMIT)):
            with self.subTest(served_tag=served_tag):
                self.arrange_latest()
                self.responses[PROVENANCE] = response({"release": served_tag, "commit": served_commit})
                self.assertEqual(self.revalidate()["decision"], "skip")

    def test_revalidation_rejects_moved_tag_and_conflicting_served_version(self):
        self.arrange_latest(commit=OTHER_COMMIT)
        with self.assertRaisesRegex(releases.ReleaseError, "tag commit changed"):
            self.revalidate()

        for served_tag, served_commit in (("2.10.0", COMMIT), ("v2.10.0", OTHER_COMMIT)):
            with self.subTest(served_tag=served_tag, served_commit=served_commit):
                self.arrange_latest()
                self.responses[PROVENANCE] = response({"release": served_tag, "commit": served_commit})
                with self.assertRaisesRegex(releases.ReleaseError, "served version has a different tag or commit"):
                    self.revalidate()

    def test_revalidation_rejects_preview_or_unreadable_served_provenance_even_on_first_deploy(self):
        for evidence in (
            response({"release": "v2.10.0", "commit": None}),
            response({"release": "v2.10.0", "commit": "abc123"}),
            URLError("fixture site unavailable"),
            HTTPError(PROVENANCE, 503, "Unavailable", {}, BytesIO()),
        ):
            with self.subTest(evidence=evidence):
                self.arrange_latest()
                self.responses[PROVENANCE] = evidence
                with self.assertRaisesRegex(releases.ReleaseError, "served build provenance"):
                    self.revalidate(first_deployment=True)

    def test_revalidation_allows_missing_provenance_only_on_authorized_first_deployment(self):
        for first_deployment in (False, True):
            with self.subTest(first_deployment=first_deployment):
                self.arrange_latest()
                self.responses[PROVENANCE] = HTTPError(PROVENANCE, 404, "Missing", {}, BytesIO())
                if first_deployment:
                    self.assertEqual(self.revalidate(first_deployment=True)["decision"], "deploy")
                else:
                    with self.assertRaisesRegex(releases.ReleaseError, "served build provenance: HTTP 404"):
                        self.revalidate()

        self.responses[page_url(1)] = HTTPError(page_url(1), 404, "Missing", {}, BytesIO())
        with self.assertRaisesRegex(releases.ReleaseError, "GitHub releases: HTTP 404"):
            self.revalidate(first_deployment=True)
