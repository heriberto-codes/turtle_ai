"""Select and revalidate releases for the Turtle AI documentation website."""

import argparse
from dataclasses import dataclass
from datetime import datetime
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from content import BuildError, input_path, stable_version, unique_keys


API = "https://api.github.com"
MISSING = object()
COMMIT = re.compile(r"[0-9a-f]{40}")


class ReleaseError(BuildError):
    """Release or source evidence is missing, inconsistent, or inaccessible."""


@dataclass(frozen=True)
class Release:
    id: int
    tag: str
    version: tuple[int, int, int]


def eligible_release(data) -> Release | None:
    if not isinstance(data, dict) or any(type(data.get(key)) is not bool for key in ("draft", "prerelease")):
        raise ReleaseError("GitHub release requires explicit draft and prerelease flags")
    if data["draft"] or data["prerelease"]:
        return None
    tag = data.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ReleaseError("GitHub release is missing a tag")
    version = stable_version(tag)
    if version is None:
        return None
    release_id, published_at = data.get("id"), data.get("published_at")
    try:
        published = datetime.fromisoformat(published_at) if isinstance(published_at, str) else None
    except ValueError:
        published = None
    if type(release_id) is not int or release_id <= 0 or published is None or published.tzinfo is None:
        raise ReleaseError("stable GitHub release requires an ID and publication timestamp")
    return Release(release_id, tag, version)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_json(url: str, description: str, *, headers: dict | None = None,
               allow_missing: bool = False) -> tuple[object, str]:
    request = Request(url, headers=headers or {})
    try:
        with build_opener(NoRedirect()).open(request, timeout=15) as response:
            if response.status != 200:
                raise ReleaseError(f"{description}: expected HTTP 200")
            data = json.load(response, object_pairs_hook=unique_keys)
            return data, ", ".join(response.headers.get_all("Link", []))
    except HTTPError as exc:
        with exc:
            if allow_missing and exc.code == 404:
                return MISSING, ""
            raise ReleaseError(f"{description}: HTTP {exc.code}") from None
    except (URLError, OSError, HTTPException, ValueError):
        raise ReleaseError(f"{description}: could not read valid JSON") from None


def pagination(link: str, page: int, known_last: int | None) -> tuple[bool, int | None]:
    pages = {}
    for part in link.split(",") if link else ():
        match = re.fullmatch(r'\s*<([^<>]+)>;\s*rel="([a-z]+)"\s*', part)
        if match is None:
            raise ReleaseError("invalid GitHub release pagination header")
        target, relation = match.groups()
        if relation not in {"next", "last"}:
            continue
        if relation in pages:
            raise ReleaseError("ambiguous GitHub release pagination")
        url = urlsplit(target)
        numbers = parse_qs(url.query, keep_blank_values=True).get("page", [])
        if ((url.scheme, url.netloc) != ("https", "api.github.com")
                or len(numbers) != 1 or not re.fullmatch(r"[1-9][0-9]*", numbers[0])):
            raise ReleaseError(f"invalid {relation} page for GitHub releases")
        pages[relation] = int(numbers[0])

    next_number = pages.get("next")
    if next_number is not None and next_number != page + 1:
        raise ReleaseError("invalid next page for GitHub releases")
    last = pages.get("last", known_last)
    has_next = next_number is not None
    if last is not None and (
        (known_last is not None and last != known_last)
        or last < page or has_next != (page < last)
    ):
        raise ReleaseError("inconsistent GitHub release pagination")
    return has_next, last


class GitHubReleases:
    def __init__(self, repository: str, token: str | None = None):
        if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repository) or repository.split("/")[1] in {".", ".."}:
            raise ReleaseError("repository must be a GitHub owner/name")
        self.repository = repository
        self.url = f"{API}/repos/{repository}"
        self.headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def latest(self) -> Release:
        by_version = {}
        ids = set()
        page, known_last = 1, None
        while True:
            data, link = fetch_json(f"{self.url}/releases?per_page=100&page={page}",
                                    "GitHub releases", headers=self.headers)
            if not isinstance(data, list) or (page > 1 and not data):
                raise ReleaseError("GitHub returned an incomplete release list")
            for entry in data:
                release = eligible_release(entry)
                if release is None:
                    continue
                if release.id in ids or release.version in by_version:
                    raise ReleaseError("GitHub returned duplicate releases or equal-precedence stable tags")
                ids.add(release.id)
                by_version[release.version] = release
            has_next, known_last = pagination(link, page, known_last)
            if not has_next:
                break
            # GitHub may advertise a numeric repository URL. Keep requests on
            # the original repository endpoint with the validated page number.
            page += 1
        if not by_version:
            raise ReleaseError("GitHub returned no eligible stable releases")
        return by_version[max(by_version)]

    def resolve(self, tag: str) -> str:
        if stable_version(tag) is None:
            raise ReleaseError("tag resolution requires a stable version")
        ref = f"refs/tags/{tag}"
        data, _ = fetch_json(f"{self.url}/git/ref/tags/{quote(tag, safe='')}",
                             "GitHub tag reference", headers=self.headers)
        if not isinstance(data, dict) or data.get("ref") != ref:
            raise ReleaseError("GitHub tag reference does not match the selected release")
        visited = set()
        while True:
            target = data.get("object")
            sha = target.get("sha") if isinstance(target, dict) else None
            if not isinstance(sha, str) or COMMIT.fullmatch(sha) is None:
                raise ReleaseError("GitHub tag points to an invalid Git object")
            if target.get("type") == "commit":
                return sha
            if target.get("type") != "tag" or sha in visited:
                raise ReleaseError("GitHub tag does not resolve to a commit")
            visited.add(sha)
            data, _ = fetch_json(f"{self.url}/git/tags/{sha}", "GitHub annotated tag",
                                 headers=self.headers)
            if not isinstance(data, dict) or data.get("sha") != sha:
                raise ReleaseError("GitHub returned an unexpected annotated tag object")


def select_for_event(github: GitHubReleases, event_name: str, event: dict) -> dict:
    if event_name != "release":
        return {"decision": "skip", "reason": "event is not a release publication"}
    if not isinstance(event, dict) or not isinstance(event.get("action"), str):
        raise ReleaseError("release event is missing its action")
    if event["action"] != "published":
        return {"decision": "skip", "reason": "release action is not published"}
    repository = event.get("repository")
    name = repository.get("full_name") if isinstance(repository, dict) else None
    if not isinstance(name, str) or name.casefold() != github.repository.casefold():
        raise ReleaseError("release event does not identify the requested repository")
    event_release = eligible_release(event.get("release"))
    if event_release is None:
        return {"decision": "skip", "reason": "published event is ineligible"}
    latest = github.latest()
    if event_release.version < latest.version and event_release.id != latest.id:
        return {"decision": "skip", "reason": "a newer stable release exists"}
    if event_release != latest:
        raise ReleaseError("published event does not match the current stable release")
    return {"decision": "build", "release_id": latest.id, "release": latest.tag,
            "commit": github.resolve(latest.tag)}


def served_provenance(site_url: str, *, first_deployment: bool = False) -> tuple[str, str] | None:
    url = urlsplit(site_url)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.path not in {"", "/"} or url.query or url.fragment):
        raise ReleaseError("site URL must be an HTTPS origin for the documentation site")
    data, _ = fetch_json(f"https://{url.netloc}/build_info.json", "served build provenance",
                         headers={"Accept": "application/json", "Cache-Control": "no-cache"},
                         allow_missing=first_deployment)
    if data is MISSING:
        return None
    if (not isinstance(data, dict) or set(data) != {"release", "commit"}
            or not isinstance(data["release"], str) or stable_version(data["release"]) is None
            or not isinstance(data["commit"], str) or COMMIT.fullmatch(data["commit"]) is None):
        raise ReleaseError("served build provenance must contain a stable release and full commit SHA")
    return data["release"], data["commit"]


def revalidate(github: GitHubReleases, release_id: int, tag: str, commit: str,
               site_url: str, *, first_deployment: bool = False,
               verified_empty_app: bool = False) -> dict:
    version = stable_version(tag)
    if release_id <= 0 or version is None or COMMIT.fullmatch(commit) is None:
        raise ReleaseError("candidate requires a release ID, stable tag, and full commit SHA")
    latest = github.latest()
    latest_commit = github.resolve(latest.tag)
    if latest.version > version and latest.id != release_id:
        return {"decision": "skip", "reason": "a newer stable release appeared before deployment"}
    if latest != Release(release_id, tag, version) or latest_commit != commit:
        raise ReleaseError("selected release or tag commit changed before deployment")
    served = None if verified_empty_app else served_provenance(
        site_url, first_deployment=first_deployment
    )
    if served is not None:
        served_tag, served_commit = served
        served_version = stable_version(served_tag)
        if served_version > version:
            return {"decision": "skip", "reason": "the site already serves a newer stable release"}
        if served_version == version:
            if (served_tag, served_commit) != (tag, commit):
                raise ReleaseError("served version has a different tag or commit")
            return {"decision": "skip", "reason": "the site already serves this release and commit"}
    return {"decision": "deploy", "release_id": release_id, "release": tag, "commit": commit}


class ReleaseSnapshot:
    """Read checked-out inputs and require their bytes to match the selected commit."""

    def __init__(self, source: Path, tag: str, commit: str | None):
        if stable_version(tag) is None or commit is None or COMMIT.fullmatch(commit) is None:
            raise ReleaseError("verified release requires a stable tag and full commit SHA")
        self.source, self.commit = source, commit
        root = Path(os.fsdecode(self.git("rev-parse", "--show-toplevel").rstrip(b"\n")))
        if root.resolve() != source:
            raise ReleaseError("verified source-root must be the Git checkout root")
        if self.git("rev-parse", "--verify", "HEAD^{commit}").strip() != commit.encode("ascii"):
            raise ReleaseError("verified checkout HEAD does not match source-commit")
        if self.git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}").strip() != commit.encode("ascii"):
            raise ReleaseError("local release tag does not resolve to source-commit")
        if self.git("status", "--porcelain=v1", "--untracked-files=all", "--ignore-submodules=none"):
            raise ReleaseError("verified release requires a clean checkout")

    def git(self, *arguments: str) -> bytes:
        try:
            result = subprocess.run(["git", "--no-optional-locks", "--no-replace-objects",
                                     "-C", str(self.source), *arguments],
                                    capture_output=True, check=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            raise ReleaseError(f"Git could not verify the release snapshot ({arguments[0]})") from None
        return result.stdout

    def read_bytes(self, name: str) -> bytes:
        path = input_path(self.source, name)
        if not path.is_file():
            raise ReleaseError(f"{name}: missing from the release checkout")
        committed = self.git("cat-file", "blob", f"{self.commit}:{name}")
        if path.read_bytes() != committed:
            raise ReleaseError(f"{name}: checkout bytes differ from the release commit")
        return committed

    def read_text(self, name: str) -> str:
        return self.read_bytes(name).decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, help="GitHub owner/name")
    commands = parser.add_subparsers(dest="command", required=True)
    select = commands.add_parser("select", help="select a build candidate from a publication event")
    select.add_argument("--event-name", required=True)
    select.add_argument("--event", type=Path, required=True, help="path to the GitHub event JSON")
    verify = commands.add_parser("revalidate", help="recheck a built candidate before deployment")
    verify.add_argument("--release-id", type=int, required=True)
    verify.add_argument("--release", required=True)
    verify.add_argument("--source-commit", required=True)
    verify.add_argument("--site-url", required=True)
    bootstrap = verify.add_mutually_exclusive_group()
    bootstrap.add_argument("--first-deployment", action="store_true",
                           help="permit HTTP 404 after independently verifying a first deployment")
    bootstrap.add_argument("--verified-empty-app", action="store_true",
                           help="skip the public lookup after verifying authorization and an empty Fly app")
    args = parser.parse_args()
    try:
        github = GitHubReleases(args.repository, os.environ.get("GITHUB_TOKEN"))
        if args.command == "select":
            event = None
            if args.event_name == "release":
                with args.event.open(encoding="utf-8") as handle:
                    event = json.load(handle, object_pairs_hook=unique_keys)
            decision = select_for_event(github, args.event_name, event)
        else:
            decision = revalidate(github, args.release_id, args.release, args.source_commit,
                                  args.site_url, first_deployment=args.first_deployment,
                                  verified_empty_app=args.verified_empty_app)
    except ReleaseError as exc:
        print(f"website releases: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError):
        print("website releases: invalid or unreadable release input", file=sys.stderr)
        return 1
    print(json.dumps(decision, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
