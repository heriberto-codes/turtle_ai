"""Check a built documentation site against its explicit public source tree."""

import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from build import (
    NOT_FOUND_ROUTE, SEARCH_INDEX_ROUTE, contained_output, output_file,
    prepare_site, site_arguments, source_directory,
)
from content import BuildError
from render import safe_url


class PageMarkup(HTMLParser):
    def __init__(self, route: str, data: bytes):
        super().__init__()
        self.route = route
        self.anchors = set()
        self.landmarks = Counter()
        self.links = []
        self.errors = []
        self.feed(data.decode("utf-8"))
        self.close()
        for landmark in ("site header", "main content", "documentation navigation", "site footer"):
            if self.landmarks[landmark] != 1:
                self.errors.append(f"{route}: expected exactly one {landmark} landmark")

    def handle_starttag(self, tag, pairs):
        line = self.getpos()[0]
        if len({name for name, _ in pairs}) != len(pairs):
            self.errors.append(f"{self.route}:{line}: duplicate HTML attribute")
            return
        attrs = dict(pairs)
        anchors = {attrs["id"]} if "id" in attrs else set()
        if tag == "a" and "name" in attrs:
            anchors.add(attrs["name"])
        for anchor in anchors:
            if not anchor or any(char.isspace() for char in anchor):
                self.errors.append(f"{self.route}:{line}: empty or invalid anchor")
            elif anchor in self.anchors:
                self.errors.append(f"{self.route}:{line}: duplicate ID or named anchor")
            else:
                self.anchors.add(anchor)
        if tag == "header" and "site-header" in (attrs.get("class") or "").split():
            self.landmarks["site header"] += 1
        elif tag == "main":
            self.landmarks["main content"] += 1
            if attrs.get("id") != "site_content":
                self.errors.append(f"{self.route}:{line}: main must have the site_content ID")
        elif tag == "nav" and attrs.get("aria-label") == "Documentation topics":
            self.landmarks["documentation navigation"] += 1
        elif tag == "footer":
            self.landmarks["site footer"] += 1
        for attr in ("href", "src"):
            if attr in attrs:
                self.links.append((line, attr, attrs[attr] or ""))


def output_inventory(target: Path, expected: dict) -> tuple[dict, list]:
    """Inspect only the directories that can contain explicitly generated files."""
    expected_paths = {output_file(route): route for route in expected}
    directories = {parent for path in expected_paths for parent in path.parents}
    pending = [Path(".")]
    actual, errors = {}, []
    while pending:
        parent = pending.pop()
        for path in sorted((target / parent).iterdir()):
            relative = parent / path.name
            if relative not in directories and relative not in expected_paths:
                errors.append(f"{parent}: unexpected output entry outside the public inventory")
            elif path.is_symlink():
                errors.append(f"{relative}: output must not contain symbolic links")
            elif relative in directories:
                if path.is_dir():
                    pending.append(relative)
                else:
                    errors.append(f"{relative}: expected an output directory")
            elif path.is_file():
                actual[expected_paths[relative]] = path.read_bytes()
            else:
                errors.append(f"{relative}: expected a regular output file")
    for route in sorted(expected.keys() - actual.keys()):
        errors.append(f"{output_file(route)}: missing required output file")
    return actual, errors


def check_destination(url: str, current: str, pages: dict, actual: dict) -> None:
    safe_url(url)
    parsed = urlsplit(url)
    if parsed.scheme:
        return
    if parsed.query or re.search(r"%(?![0-9a-fA-F]{2})", parsed.path + parsed.fragment):
        raise BuildError("invalid query or percent escape in local URL")
    path = unquote(parsed.path, errors="strict")
    fragment = unquote(parsed.fragment, errors="strict")
    route = path or current
    if route not in actual:
        raise BuildError("local route or asset is missing from the public output")
    if fragment:
        if route not in pages or fragment not in pages[route].anchors:
            raise BuildError("fragment does not match a target on the destination page")


def check_search(data: bytes, routes: set, pages: dict, actual: dict) -> None:
    index = json.loads(data)
    if not isinstance(index, list):
        raise BuildError("expected a list of indexed pages")
    seen = set()
    for entry in index:
        if not isinstance(entry, dict) or not isinstance(entry.get("route"), str):
            raise BuildError("search entry requires a page route")
        route = entry["route"]
        if route not in routes or route in seen:
            raise BuildError("search routes must be unique and resolve to mapped reading pages")
        sections = entry.get("sections")
        if not isinstance(sections, list) or not sections:
            raise BuildError(f"{route}: search entry requires reading sections")
        for section in sections:
            if not isinstance(section, dict) or not isinstance(section.get("fragment"), str):
                raise BuildError(f"{route}: search section requires a fragment field")
            fragment = section["fragment"]
            if fragment:
                try:
                    check_destination(f"#{fragment}", route, pages, actual)
                except (BuildError, UnicodeError) as exc:
                    raise BuildError(f"{route}: search section has an invalid or missing fragment") from exc
        seen.add(route)
    for route in sorted(routes - seen):
        raise BuildError(f"{route}: reading page missing from search")


def check_site(source_root: Path, release: str, output_root: Path, output: Path, *,
               source_commit: str | None = None, verified_release: bool = False) -> list[str]:
    source = source_directory(source_root)
    target = contained_output(source, output_root, output)
    if not target.is_dir():
        raise BuildError("output must be an existing built site directory")
    expected_pages, expected_files = prepare_site(source, release, source_commit,
                                                   verified_release=verified_release)
    expected = expected_pages | expected_files
    actual, errors = output_inventory(target, expected)
    pages = {}
    for route, data in actual.items():
        if data != expected[route]:
            errors.append(f"{output_file(route)}: differs from the expected build for this source and release")
        if route in expected_pages:
            try:
                pages[route] = PageMarkup(route, data)
            except UnicodeError:
                errors.append(f"{output_file(route)}: page must be UTF-8 HTML")

    for route, page in pages.items():
        errors.extend(page.errors)
        for line, attr, url in page.links:
            try:
                check_destination(url, route, pages, actual)
            except BuildError as exc:
                errors.append(f"{route}:{line}: {attr}: {exc}")
            except (UnicodeError, ValueError):
                errors.append(f"{route}:{line}: {attr}: invalid URL")

    if SEARCH_INDEX_ROUTE in actual:
        try:
            check_search(actual[SEARCH_INDEX_ROUTE], expected_pages.keys() - {NOT_FOUND_ROUTE}, pages, actual)
        except BuildError as exc:
            errors.append(f"{SEARCH_INDEX_ROUTE}: {exc}")
        except (UnicodeError, ValueError):
            errors.append(f"{SEARCH_INDEX_ROUTE}: invalid UTF-8 JSON")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    site_arguments(parser, checking=True)
    args = parser.parse_args()
    try:
        errors = check_site(args.source_root, args.release, args.output_root, args.output,
                            source_commit=args.source_commit, verified_release=args.verified_release)
    except BuildError as exc:
        errors = [str(exc)]
    except (OSError, UnicodeError, ValueError):
        errors = ["failed; check that the source and contained output are readable"]
    if errors:
        for error in errors:
            print(f"website check: {error}")
        return 1
    print("website check: built site matches the public source inventory")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
