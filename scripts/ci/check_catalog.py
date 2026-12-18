"""Check current skill rosters and installation material without fetching releases."""

from pathlib import PurePosixPath
import re

from common import Diagnostic, InventoryError, Repository, report
from check_links import (
    DOCUMENT_SUFFIXES, MarkdownIt, heading_text, local_destination,
    parse_document, require_target,
)


SYSTEM_FILES = ("workflow.md", "design-workflow.md", "state.md", "rules.md")
SKILL_NAME = re.compile(r"turtle-[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"\bv\d+\.\d+\.\d+\b")
COUNT = re.compile(
    r"(?<![\w.−-])(?:(other)\s+)?([-−]?(?:\d*\.)?\d+)\s+"
    r"(?:(?:project-local|repo-scoped|working-source|Turtle|Codex)\s+)*"
    r"(?:turtle-\s+)?(?:skills?\b|folders\b)"
)
NUMBER_WORDS = (
    "zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    "thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    "twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
    "hundred|thousand|million|billion"
)
SYSTEM_COUNT = re.compile(
    r"\b(\d+|(?:" + NUMBER_WORDS + r")(?:[-\s]+(?:and|" + NUMBER_WORDS + r"))*)"
    r"\s+(?:shared\s+)?(?:system\s+)?(?:documents|files)\b",
    re.IGNORECASE,
)


def section(parser, text, title, path, errors, *, introductory=False):
    """Select one named Markdown section, never headings inside fenced examples."""
    tokens = parser.parse(text)
    matches = [index for index, token in enumerate(tokens)
               if token.type == "heading_open"
               and heading_text(tokens[index + 1].children or []) == title]
    if len(matches) != 1:
        errors.append(Diagnostic(path, f"expected one current '{title}' section"))
        return None
    index = matches[0]
    heading = tokens[index]
    start = heading.map[1]
    end = len(text.splitlines())
    for token in tokens[index + 3:]:
        if token.type == "heading_open" and (
            introductory or int(token.tag[1:]) <= int(heading.tag[1:])
        ):
            end = token.map[0]
            break
    return "\n".join(text.splitlines()[start:end]), start


def table_entries(parser, selected, *, headers=None):
    """Read body-cell names, optionally selecting a roster by its header row."""
    text, offset = selected
    entries = []
    in_cell = False
    in_header = False
    header_cells = []
    selected_table = headers is None
    column = 0
    for token in parser.parse(text):
        if token.type == "table_open":
            header_cells = []
            selected_table = headers is None
        elif token.type == "thead_open":
            in_header = True
        elif token.type == "thead_close":
            in_header = False
            selected_table = headers is None or tuple(header_cells) == headers
        elif token.type == "tr_open":
            column = 0
        elif token.type == "td_open":
            # A selected README roster has Category then Skills; category
            # labels and later invocation tables are not skill declarations.
            in_cell = selected_table and (headers is None or column == 1)
            column += 1
        elif token.type == "td_close":
            in_cell = False
        elif token.type == "inline" and in_header:
            header_cells.append(heading_text(token.children or []).strip())
        elif token.type == "inline" and in_cell:
            for child in token.children or []:
                if child.type == "code_inline":
                    name = child.content.removeprefix("$")
                    if SKILL_NAME.fullmatch(name):
                        entries.append((name, offset + token.map[0] + 1))
    return entries


def compare_roster(path, label, entries, expected, errors):
    seen = set()
    for name, line in entries:
        if name in seen:
            errors.append(Diagnostic(path, f"duplicate skill in {label}: {name}", line))
        seen.add(name)
        if name not in expected:
            errors.append(Diagnostic(path, f"extra skill in {label}: {name}", line))
    for name in sorted(expected - seen):
        errors.append(Diagnostic(path, f"missing skill in {label}: {name}"))


def skill_count_claims(selected):
    text, offset = selected
    for index, line in enumerate(text.splitlines(), offset + 1):
        # Formatting is immaterial to numeric claims; the wildcard in turtle-*
        # is removed too. Only explicitly selected current sections reach here.
        for match in COUNT.finditer(line.replace("*", "").replace("`", "")):
            token = match[2]
            # Keep malformed numeric claims visible to the validator.
            count = int(token) if token.isdecimal() else None
            yield count, bool(match[1]), index


def check_counts(path, label, selected, expected, errors, *, omitted=None):
    claims = list(skill_count_claims(selected))
    for count, other, index in claims:
        wanted = expected - omitted if other and omitted is not None else expected
        if count != wanted:
            errors.append(Diagnostic(path, f"{label} skill count must be {wanted}", index))
    if not claims:
        errors.append(Diagnostic(path, f"missing current skill count in {label}", selected[1] + 1))


def check_installation(parser, text, errors):
    path = "README.md"
    titles = (
        "Install Turtle in Your Project", "Option A: Ask Codex to Install Turtle",
        "Option B: Install Manually", "Check Your Installation",
    )
    published_count = None
    versions = []
    for title in titles:
        selected = section(parser, text, title, path, errors, introductory=True)
        if selected is None:
            continue
        body, offset = selected
        if title == titles[0]:
            totals = {count for count, other, _ in skill_count_claims(selected) if not other}
            if len(totals) == 1 and totals.isdisjoint({None, 0}):
                published_count = totals.pop()
            else:
                errors.append(Diagnostic(path, f"{title} must declare one positive published skill count", offset + 1))
        if published_count is not None:
            pictured = len(re.findall(r"\bturtle-[a-z0-9-]+/SKILL\.md\b", body))
            if pictured > published_count:
                errors.append(Diagnostic(path, f"{title} shows more skill folders than the published count", offset + 1))
            check_counts(path, title, selected, published_count, errors, omitted=pictured)
        matches = list(VERSION.finditer(body))
        if not matches:
            errors.append(Diagnostic(path, f"missing source version in {title}", offset + 1))
        for match in matches:
            versions.append((match[0], offset + body[:match.start()].count("\n") + 1))
        if title == titles[0]:
            continue
        for name in SYSTEM_FILES:
            if not re.search(r"(?<![\w.-])" + re.escape(name) + r"(?![\w.-])", body):
                errors.append(Diagnostic(path, f"{title} must include system document {name}", offset + 1))
        plain = body.replace("`", "").replace("*", "")
        for match in SYSTEM_COUNT.finditer(plain):
            if match[1].lower() not in {"four", str(len(SYSTEM_FILES))}:
                errors.append(Diagnostic(path, "installation system-document count must be four", offset + plain[:match.start()].count("\n") + 1))
        for required in (".agents/skills/", "docs/system/", "turtle-ai-LICENSE.txt", "docs/licenses/"):
            if required not in plain:
                errors.append(Diagnostic(path, f"{title} must include {required}", offset + 1))
        # A sentence-ending period is punctuation; filename extensions are not.
        if title != "Check Your Installation" and not re.search(
            r"(?<![\w.-])LICENSE(?=$|[^\w.-]|\.(?=\s|$|[)\]}\"']))", plain
        ):
            errors.append(Diagnostic(path, f"{title} must copy the source LICENSE", offset + 1))
        if title == "Option B: Install Manually":
            # Verify all three currently offered manual source mechanisms.
            sources = (
                r"https://github\.com/heriberto-codes/turtle_ai/tree/(v\d+\.\d+\.\d+)(?=[)#/\s])",
                r"https://github\.com/heriberto-codes/turtle_ai/releases/tag/(v\d+\.\d+\.\d+)(?=[)#/\s])",
                r"git clone --branch (v\d+\.\d+\.\d+) --single-branch https://github\.com/heriberto-codes/turtle_ai\.git\b",
            )
            for source in sources:
                if not re.search(source, body):
                    errors.append(Diagnostic(path, "manual installation needs a versioned source link, release link, and clone command", offset + 1))
    if len({version for version, _ in versions}) > 1:
        for _, line in versions:
            errors.append(Diagnostic(path, "current installation source versions must agree", line))


def check_catalog(repository: Repository) -> tuple[int, list[Diagnostic]]:
    """Return attempted distinct file count and diagnostics for scoped inputs."""
    if MarkdownIt is None:
        raise InventoryError(
            "markdown-it-py is missing; run python -m pip install -r scripts/ci/requirements.txt"
        )
    parser = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
    errors = []
    contents = {}

    def read(path):
        if path not in contents:
            try:
                contents[path] = repository.read_text(path)
            except InventoryError as exc:
                contents[path] = None
                errors.append(Diagnostic(path, str(exc).removeprefix(f"{path}: ")))
        return contents[path]

    directories = repository.skill_directories()
    expected = {PurePosixPath(directory).name for directory in directories}
    if not expected:
        errors.append(Diagnostic(".agents/skills", "required Turtle skill inventory is empty"))
    for path in ("README.md", "architecture.md", "repo_map.md", "LICENSE",
                 *(f"docs/system/{name}" for name in SYSTEM_FILES),
                 *(f"{directory}/SKILL.md" for directory in directories)):
        text = read(path)
        if text is not None and not text.strip():
            errors.append(Diagnostic(path, "required distribution file must not be empty", 1))

    # Include supporting Markdown/HTML documents: they can reference each other
    # across installed skill folders. No arbitrary local directory traversal.
    sources = {f"{directory}/SKILL.md" for directory in directories}
    sources.update(path for path in repository.files
                   if any(path.startswith(directory + "/") for directory in directories)
                   and PurePosixPath(path).suffix.lower() in DOCUMENT_SUFFIXES)
    files = set(repository.files)
    tracked_directories = {"."}
    for path in files:
        tracked_directories.update(str(parent) for parent in PurePosixPath(path).parents)
    for path in sorted(sources):
        text = read(path)
        if text is None:
            continue
        document = parse_document(path, text, parser)
        errors.extend(document.errors)
        for destination, line in document.links:
            try:
                local = local_destination(path, destination)
                if local is None:
                    continue
                target, _, directory_only = local
                if not target.startswith(".agents/skills/"):
                    continue
                require_target(repository, target, files, tracked_directories,
                               require_directory=directory_only)
                if target in files and PurePosixPath(target).suffix.lower() in DOCUMENT_SUFFIXES:
                    read(target)
            except InventoryError:
                errors.append(Diagnostic(path, "skill supporting-reference target must exist in the tracked distribution", line))

    for path, title in (("README.md", "Skill Catalog"),
                        ("architecture.md", "Workflow Components")):
        text = contents[path]
        if text is not None:
            selected = section(parser, text, title, path, errors)
            if selected is not None:
                headers = ("Category", "Skills") if path == "README.md" else None
                compare_roster(path, title, table_entries(parser, selected, headers=headers), expected, errors)

    path = "repo_map.md"
    if contents[path] is not None:
        selected = section(parser, contents[path], "Skill Contracts", path, errors)
        if selected is not None:
            body, offset = selected
            entries = []
            in_item = False
            for token in parser.parse(body):
                if token.type == "list_item_open":
                    in_item = True
                elif token.type == "list_item_close":
                    in_item = False
                elif token.type == "inline" and in_item:
                    for child in token.children or []:
                        if child.type == "code_inline":
                            match = re.fullmatch(r"\.agents/skills/(turtle-[a-z0-9-]+)/SKILL\.md", child.content)
                            if match:
                                entries.append((match[1], offset + token.map[0] + 1))
            compare_roster(path, "Skill Contracts", entries, expected, errors)

    path = "docs/system/workflow.md"
    if contents[path] is not None:
        roles = []
        for title in ("Foundation", "Discovery", "Optional Design", "Planning",
                      "Implementation Loop", "Hardening", "Finalization", "Standalone QA",
                      "Standalone Deployment"):
            selected = section(parser, contents[path], title, path, errors)
            if selected is not None:
                roles.extend(table_entries(parser, selected))
                if title == "Optional Design":
                    # The design controller is declared in prose, separately
                    # from the specialist table. Other prose mentions are not
                    # additional roster entries.
                    body, offset = selected
                    for token in parser.parse(body):
                        if token.type == "inline" and token.content.startswith("Use "):
                            for child in token.children or []:
                                if child.type == "code_inline" and child.content == "$turtle-design-next":
                                    roles.append(("turtle-design-next", offset + token.map[0] + 1))
        compare_roster(path, "workflow phase roles", roles, expected, errors)
        selected = section(parser, contents[path], "Recommended Project Structure", path, errors)
        if selected is not None:
            entries = []
            body, offset = selected
            for token in parser.parse(body):
                if token.type == "fence":
                    for index, line in enumerate(token.content.splitlines()):
                        match = re.search(r"\b(turtle-[a-z0-9-]+)/\s*$", line)
                        if match:
                            entries.append((match[1], offset + token.map[0] + index + 2))
            compare_roster(path, "Recommended Project Structure", entries, expected, errors)

    # Current numeric claims are selected separately from historical prose.
    claims = (("README.md", "Skill Catalog"),
              ("architecture.md", "Architectural Layers"),
              ("architecture.md", "Repository Structure"),
              ("repo_map.md", "Top-Level"))
    for path, title in claims:
        if contents[path] is not None:
            selected = section(parser, contents[path], title, path, errors)
            if selected is not None:
                check_counts(path, title, selected, len(expected), errors)
    if contents["README.md"] is not None:
        text = contents["README.md"]
        check_installation(parser, text, errors)
        selected = section(parser, text, "What's Included", "README.md", errors)
        if selected is not None:
            body, offset = selected
            # Only list claims; the image and its explicitly older caption are
            # historical, as are Upgrade an Existing Installation/release notes.
            current = "\n".join(line if re.match(r"^- ", line) else ""
                                for line in body.splitlines())
            check_counts("README.md", "What's Included", (current, offset), len(expected), errors)
    return len(contents), errors


def main() -> int:
    try:
        count, errors = check_catalog(Repository())
    except InventoryError as exc:
        return report("catalog", 0, [Diagnostic("repository", str(exc))])
    except Exception as exc:
        return report("catalog", 0, [Diagnostic("repository", f"internal catalog error ({type(exc).__name__})")])
    return report("catalog", count, errors)


if __name__ == "__main__":
    raise SystemExit(main())
