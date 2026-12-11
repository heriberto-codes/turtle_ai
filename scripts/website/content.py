"""Explicit public inputs for the documentation build, independent of Git inventory."""

from datetime import date
import json
from pathlib import Path, PurePosixPath
import re


SKILL_CONTRACT = re.compile(r"\.agents/skills/(turtle-[a-z0-9-]+)/SKILL\.md")
SKILL_REFERENCE_MAP = "website/skill_reference_map.json"
SKILL_REFERENCE_SECTIONS = ("purpose", "example_context", "outputs", "handoff")
STABLE_TAG = re.compile(
    r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


class BuildError(ValueError):
    """An input or output boundary prevents a safe build."""


def reject_symlinks(path: Path) -> None:
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise BuildError("input/output paths must not contain symbolic links")


def canonical_path(name: str) -> None:
    relative = PurePosixPath(name)
    if (not name or relative.is_absolute() or ".." in relative.parts
            or relative.as_posix() != name or "\\" in name
            or any(ord(char) < 32 or ord(char) == 127 for char in name)):
        raise BuildError("inputs must use canonical repository-relative paths")


def input_path(root: Path, name: str) -> Path:
    canonical_path(name)
    path = root / name
    reject_symlinks(path)
    if not path.resolve().is_relative_to(root):
        raise BuildError("input escapes the source root")
    return path


def read_input(root: Path, name: str) -> str:
    return input_path(root, name).read_text(encoding="utf-8")


def unique_keys(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise BuildError("content map contains duplicate keys")
        result[key] = value
    return result


def public_source(name: str) -> bool:
    return name == "README.md" or re.fullmatch(
        r"(?:docs/(?:guides|system|releases)/[a-z0-9_/-]+\.md|"
        r"\.agents/skills/turtle-[a-z0-9-]+/(?:SKILL\.md|references/[a-z0-9_-]+\.md))",
        name,
    ) is not None


def directory_route(route: str) -> bool:
    return re.fullmatch(r"/(?:[a-z0-9][a-z0-9_-]*/)*", route) is not None


def nonempty_string(value) -> bool:
    return (isinstance(value, str) and bool(value.strip())
            and not any(ord(char) < 32 or ord(char) == 127 for char in value))


def stable_version(tag: str) -> tuple[int, int, int] | None:
    match = STABLE_TAG.fullmatch(tag)
    return tuple(int(part) for part in match.groups()) if match else None


def release_version(source: str) -> tuple[int, int, int]:
    match = re.fullmatch(r"docs/releases/v(0|[1-9][0-9]*)_(0|[1-9][0-9]*)_(0|[1-9][0-9]*)\.md", source)
    if match is None:
        raise BuildError(f"{source}: release history requires a stable versioned release-note filename")
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch)


class Content:
    """Admit only mapped public documents, assets and intentional repository links."""

    def __init__(self, root: Path, *, read_text=None):
        self.root = root
        self.read_text = read_text or (lambda name: read_input(root, name))
        mapping = json.loads(self.read_text("website/content_map.json"),
                             object_pairs_hook=unique_keys)
        required = {"schema_version", "pages"}
        if (not isinstance(mapping, dict) or not required <= mapping.keys()
                or mapping.keys() - required - {"assets", "external_sources", "readme_setup", "copy_prompts"}):
            raise BuildError("content map requires schema_version and pages; unknown fields are rejected")
        if type(mapping["schema_version"]) is not int or mapping["schema_version"] != 1:
            raise BuildError("unsupported content map schema_version")
        self.copy_prompts = mapping.get("copy_prompts", False)
        if type(self.copy_prompts) is not bool:
            raise BuildError("copy_prompts must be a boolean")
        pages = mapping["pages"]
        if not isinstance(pages, list) or not pages:
            raise BuildError("content map requires a nonempty pages list")
        routes, selections = set(), set()
        for index, page in enumerate(pages, 1):
            location = f"content map page {index}"
            fields = {"source", "route", "title"}
            selectors = {"section", "readme_setup_before", "article_sections"}
            if (not isinstance(page, dict) or not fields <= page.keys()
                    or page.keys() - fields - selectors
                    or not all(nonempty_string(value) for key, value in page.items()
                               if key != "article_sections")):
                raise BuildError(f"{location}: requires source, route, title and supported optional selectors")
            if len(page.keys() & selectors) > 1:
                raise BuildError(f"{location}: section, README setup and article selectors are mutually exclusive")
            if "article_sections" in page:
                sections = page["article_sections"]
                if (not isinstance(sections, list) or not sections
                        or not all(nonempty_string(section) for section in sections)
                        or len(sections) != len(set(sections))):
                    raise BuildError(f"{location}: article_sections must list unique heading IDs")
            source, route = page["source"], page["route"]
            canonical_path(source)
            if not public_source(source):
                raise BuildError(f"{location}: source must be public Markdown")
            if not directory_route(route):
                raise BuildError(f"{location}: route must be a canonical directory-index URL")
            selection = (source, page.get("section"))
            if route in routes or selection in selections:
                raise BuildError(f"{location}: duplicate route or source/section selection")
            routes.add(route)
            selections.add(selection)
        self.pages = sorted(pages, key=lambda page: page["route"])
        self.whole_sources = {source for source, section in selections if section is None}
        self.skill_sources = {
            match[1]: source for source in sorted(self.whole_sources)
            if (match := SKILL_CONTRACT.fullmatch(source))
        }
        self.skill_reference_map = load_skill_reference_map(self.read_text, self.skill_sources)
        self.readme_setup = mapping.get("readme_setup", [])
        if (not isinstance(self.readme_setup, list)
                or any(not isinstance(part, dict) or "section" not in part
                       or part.keys() - {"section", "stop_before"}
                       or not all(nonempty_string(value) for value in part.values())
                       for part in self.readme_setup)):
            raise BuildError("readme_setup must list README section selectors with optional stop_before headings")
        has_setup_pages = any("readme_setup_before" in page for page in self.pages)
        if has_setup_pages and (not self.readme_setup or ("README.md", None) not in selections):
            raise BuildError("README setup pages require readme_setup selectors and a mapped README overview")
        self.assets = {}
        assets = mapping.get("assets", [])
        if not isinstance(assets, list):
            raise BuildError("content map assets must be a list")
        asset_routes = set()
        for index, asset in enumerate(assets, 1):
            if (not isinstance(asset, dict) or set(asset) != {"source", "route"}
                    or not all(nonempty_string(value) for value in asset.values())):
                raise BuildError(f"content map asset {index}: requires source and route strings")
            name, route = asset["source"], asset["route"]
            canonical_path(name)
            if (not re.fullmatch(r"assets/[A-Za-z0-9_/-]+\.(?:png|jpg|jpeg|webp)", name)
                    or not re.fullmatch(r"/assets/[A-Za-z0-9_/-]+\.(?:png|jpg|jpeg|webp)", route)
                    or PurePosixPath(route).as_posix() != route
                    or ".." in PurePosixPath(route).parts):
                raise BuildError(f"content map asset {index}: only explicit raster assets are supported")
            if name in self.assets or route in asset_routes:
                raise BuildError(f"content map asset {index}: duplicate source or route")
            if not input_path(root, name).is_file():
                raise BuildError(f"content map asset {index}: mapped asset is missing")
            self.assets[name] = route
            asset_routes.add(route)
        external = mapping.get("external_sources", [])
        if (not isinstance(external, list) or not all(isinstance(name, str) for name in external)
                or len(external) != len(set(external))):
            raise BuildError("external_sources must be a unique list of repository evidence paths")
        for name in external:
            canonical_path(name)
            if (name not in {"LICENSE", "architecture.md", "repo_map.md",
                             ".github/workflows/repository_ci.yml"}
                    and not re.fullmatch(r"docs/features/[a-z0-9_]+\.md", name)):
                raise BuildError("external_sources may only name license, foundation, completed feature evidence or the repository CI workflow")
        self.external_sources = set(external)
        self.sources = {}
        for name in sorted({page["source"] for page in self.pages}):
            try:
                text = self.read_text(name)
            except (OSError, UnicodeError) as exc:
                raise BuildError(f"{name}: mapped public input must be readable UTF-8") from exc
            if name.startswith("docs/releases/") and not re.match(
                r"\A# [^\n]+\n\nStatus: \*\*Released\*\*\n(?:\n|$)", text
            ):
                raise BuildError(f"{name}: only explicitly released notes may be mapped")
            self.sources[name] = without_frontmatter(name, text)

    def release_pages(self) -> list[dict]:
        """Return whole, explicitly mapped notes in descending version order."""
        return sorted(
            (page for page in self.pages
             if page["source"].startswith("docs/releases/") and "section" not in page),
            key=lambda page: release_version(page["source"]), reverse=True,
        )

    def release_metadata(self, source: str) -> tuple[str, str]:
        """Read display metadata from a mapped Released note, without querying GitHub."""
        version = release_version(source)
        header = re.match(
            r"\A# Turtle AI (?P<tag>[^`\n]+)\n\nStatus: \*\*Released\*\*\n\n"
            r"Tag: `(?P=tag)`\. Publication date: (?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2}) \(America/New_York\)\.\n",
            self.sources[source],
        )
        if header is None or stable_version(header["tag"]) != version:
            expected = "v" + ".".join(map(str, version))
            raise BuildError(f"{source}: release heading, tag and publication date must match {expected}")
        try:
            published = date.fromisoformat(header["date"]).isoformat()
        except ValueError as exc:
            raise BuildError(f"{source}: invalid release publication date {header['date']}") from exc
        return header["tag"], published

    def skill_reference_tokens(self, documents: dict) -> dict:
        """Resolve curated sections against the same prepared public Markdown as the pages."""
        references = {}
        for name, selectors in self.skill_reference_map.items():
            contract = self.skill_sources[name]
            reference = {
                field: self.skill_reference_section(
                    documents, contract, selectors[field], f"{name}.{field}"
                )
                for field in SKILL_REFERENCE_SECTIONS
            }
            invocation = "$" + name
            prompt_selector = selectors.get("example_prompt")
            if prompt_selector is None:
                reference["example_prompt"] = invocation
            else:
                location = f"{name}.example_prompt"
                _, tokens = self.skill_reference_section(
                    documents, contract, prompt_selector, location
                )
                reference["example_prompt"] = select_skill_prompt(
                    tokens, invocation, prompt_selector["first_line"], location
                )
            references[name] = reference
        return references

    def skill_reference_section(self, documents: dict, contract: str,
                                selector, location: str) -> tuple[str, list]:
        source, section = ((contract, selector) if isinstance(selector, str) else
                           (selector.get("source", contract), selector["section"]))
        if source not in self.whole_sources:
            raise BuildError(f"{SKILL_REFERENCE_MAP}: {location} must select a mapped whole public source")
        tokens, sections = documents[source]
        if section not in sections:
            raise BuildError(f"{SKILL_REFERENCE_MAP}: {location}: {source} has no heading {section}")
        start, end = sections[section]
        if isinstance(selector, dict) and "stop_before" in selector:
            boundary = selector["stop_before"]
            if boundary not in sections or not start < sections[boundary][0] <= end:
                raise BuildError(f"{SKILL_REFERENCE_MAP}: {location}: {boundary} must follow {section} within its range")
            end = sections[boundary][0]
        body = tokens[start + 3:end]
        if not any(
            token.type in {"inline", "fence", "code_block"} and token.content.strip()
            and (index == 0 or body[index - 1].type != "heading_open")
            for index, token in enumerate(body)
        ):
            raise BuildError(f"{SKILL_REFERENCE_MAP}: {location}: {source} heading {section} has no content")
        return source, body

    def readme_setup_tokens(self, documents: dict) -> list:
        """Select the shared stages from the prepared README, in map order."""
        if not self.readme_setup:
            return []
        if "README.md" not in documents:
            raise BuildError("readme_setup requires a mapped README source")
        tokens, sections = documents["README.md"]
        selected = []
        for part in self.readme_setup:
            section = part["section"]
            if section not in sections:
                raise BuildError(f"README.md: setup section {section} is missing")
            start, end = sections[section]
            stop_before = part.get("stop_before")
            if stop_before is not None:
                if stop_before not in sections or not start < sections[stop_before][0] <= end:
                    raise BuildError(f"README.md: setup boundary {stop_before} must follow {section} within its range")
                end = sections[stop_before][0]
            selected.extend(tokens[start:end])
        return selected


def load_skill_reference_map(read_text, skill_sources: dict) -> dict:
    try:
        mapping = json.loads(read_text(SKILL_REFERENCE_MAP), object_pairs_hook=unique_keys)
    except FileNotFoundError as exc:
        if not skill_sources:
            return {}
        raise BuildError(f"{SKILL_REFERENCE_MAP}: required for mapped skill contracts") from exc
    except (OSError, UnicodeError) as exc:
        raise BuildError(f"{SKILL_REFERENCE_MAP}: expected a readable UTF-8 map") from exc
    except ValueError as exc:
        raise BuildError(f"{SKILL_REFERENCE_MAP}: {exc}") from exc
    if (not isinstance(mapping, dict) or set(mapping) != {"schema_version", "skills"}
            or type(mapping["schema_version"]) is not int or mapping["schema_version"] != 1
            or not isinstance(mapping["skills"], dict)):
        raise BuildError(f"{SKILL_REFERENCE_MAP}: expected schema_version 1 and a skills object")
    skills = mapping["skills"]
    missing = sorted(skill_sources.keys() - skills.keys())
    unknown = sorted(skills.keys() - skill_sources.keys())
    if missing or unknown:
        raise BuildError(f"{SKILL_REFERENCE_MAP}: missing skills {missing}; unknown skills {unknown}")
    required = set(SKILL_REFERENCE_SECTIONS)
    for name, selectors in skills.items():
        if (not isinstance(selectors, dict) or not required <= selectors.keys()
                or selectors.keys() - required - {"example_prompt"}):
            raise BuildError(f"{SKILL_REFERENCE_MAP}: {name} requires exactly {', '.join(SKILL_REFERENCE_SECTIONS)} and an optional example_prompt")
        for field, selector in selectors.items():
            if field != "example_prompt" and nonempty_string(selector):
                continue
            fields = {"section", "first_line"} if field == "example_prompt" else {"section"}
            if (not isinstance(selector, dict) or not fields <= selector.keys()
                    or selector.keys() - fields - {"source", "stop_before"}
                    or not all(nonempty_string(value) for value in selector.values())):
                raise BuildError(f"{SKILL_REFERENCE_MAP}: {name}.{field} has an invalid selector")
    return skills


def select_skill_prompt(tokens: list, invocation: str, first_line: str, location: str) -> str:
    if first_line != invocation and not first_line.startswith(invocation + " "):
        raise BuildError(f"{SKILL_REFERENCE_MAP}: {location} must invoke {invocation}")
    examples = set()
    for token in tokens:
        if token.type in {"fence", "code_block"} and token.content.partition("\n")[0] == first_line:
            examples.add(token.content.removesuffix("\n"))
        if token.type == "inline":
            examples.update(child.content for child in token.children or []
                            if child.type == "code_inline" and child.content == first_line)
    if len(examples) != 1:
        raise BuildError(f"{SKILL_REFERENCE_MAP}: {location} must match one distinct source prompt")
    return examples.pop()


def without_frontmatter(name: str, text: str) -> str:
    """Hide metadata without interpreting YAML or touching fenced prompts."""
    lines = text.splitlines(keepends=True)
    if lines and lines[0].rstrip("\r\n") == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"), None)
        if end is None:
            raise BuildError(f"{name}: initial frontmatter is missing its closing delimiter")
        lines[:end + 1] = ["\n"] * (end + 1)
    return "".join(lines)
