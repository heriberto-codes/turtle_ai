"""Validate inventoried Markdown/HTML links without fetching external URLs."""

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import PurePosixPath
import posixpath
import re
import unicodedata
from urllib.parse import unquote, urlsplit

from common import Diagnostic, InventoryError, Repository, report

try:
    from markdown_it import MarkdownIt
except ImportError:
    MarkdownIt = None


MARKDOWN_SUFFIXES = {".md", ".markdown"}
HTML_SUFFIXES = {".html", ".htm"}
DOCUMENT_SUFFIXES = MARKDOWN_SUFFIXES | HTML_SUFFIXES


@dataclass
class Document:
    links: list[tuple[str, int]] = field(default_factory=list)
    anchors: set[str] = field(default_factory=set)
    errors: list[Diagnostic] = field(default_factory=list)


class HTMLReferences(HTMLParser):
    """Collect actual tags, including multiline attributes, without rendering."""

    def __init__(self, path: str, document: Document):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.document = document
        self.hidden = []
        self.line_offset = 0

    def feed_fragment(self, content: str, line: int) -> None:
        self.line_offset = line - self.getpos()[0]
        self.feed(content)

    def handle_starttag(self, tag, attributes):
        hidden_tag = tag in {"pre", "code", "script", "style", "textarea"}
        if self.hidden:
            if hidden_tag:
                self.hidden.append(tag)
            return
        line = self.getpos()[0] + self.line_offset
        for key, value in attributes:
            if value is None:
                continue
            if key == "id" or (tag == "a" and key == "name"):
                self.document.anchors.add(value)
            if key in {"href", "src"}:
                if tag == "base":
                    self.document.errors.append(Diagnostic(
                        self.path, "HTML base URLs are unsupported; use repository-relative links", line,
                    ))
                else:
                    self.document.links.append((value, line))
        if hidden_tag:
            self.hidden.append(tag)

    def handle_endtag(self, tag):
        if tag in self.hidden:
            index = len(self.hidden) - 1 - self.hidden[::-1].index(tag)
            del self.hidden[index:]

    def handle_startendtag(self, tag, attributes):
        self.handle_starttag(tag, attributes)
        self.handle_endtag(tag)


def heading_text(tokens) -> str:
    """Flatten visible inline text, retaining code text and image alt text."""
    parts = []
    for token in tokens:
        if token.type in {"text", "code_inline"}:
            parts.append(token.content)
        elif token.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
        elif token.type == "image":
            parts.append(heading_text(token.children or []))
    return "".join(parts)


def heading_slug(text: str) -> str:
    """GitHub-style lowercase Unicode headings with punctuation removed.

    Keep letters, marks, numbers, hyphens and underscores; ordinary spaces
    become hyphens. Symbols (including emoji) and other whitespace disappear.
    Do not normalize Unicode or collapse consecutive spaces/hyphens.
    """
    return "".join(
        "-" if character == " " else character
        for character in text.strip().lower()
        if character in " -_" or unicodedata.category(character)[0] in "LMN"
    )


def without_frontmatter(text: str) -> str:
    """Mask initial delimited metadata, preserving original source line numbers."""
    lines = text.splitlines(keepends=True)
    if lines and lines[0].rstrip("\r\n") == "---":
        end = next((index for index in range(1, len(lines))
                    if lines[index].rstrip("\r\n") == "---"), None)
        if end is not None:
            lines[:end + 1] = ["\n" for _ in lines[:end + 1]]
    return "".join(lines)


def parse_document(path: str, text: str, parser) -> Document:
    document = Document()
    html = HTMLReferences(path, document)
    if PurePosixPath(path).suffix.lower() in HTML_SUFFIXES:
        html.feed_fragment(text, 1)
    else:
        tokens = parser.parse(without_frontmatter(text))
        generated = set()
        for index, token in enumerate(tokens):
            line = token.map[0] + 1 if token.map else 1
            if token.type == "html_block":
                html.feed_fragment(token.content, line)
            elif token.type == "heading_open" and not html.hidden:
                base = heading_slug(heading_text(tokens[index + 1].children or []))
                slug = base
                suffix = 0
                while slug in generated:
                    suffix += 1
                    slug = f"{base}-{suffix}"
                generated.add(slug)
                document.anchors.add(slug)
            elif token.type == "inline":
                for child in token.children or []:
                    if child.type == "html_inline":
                        html.feed_fragment(child.content, line)
                    elif not html.hidden:
                        attribute = {"link_open": "href", "image": "src"}.get(child.type)
                        if attribute:
                            destination = child.attrGet(attribute)
                            if destination is not None:
                                document.links.append((destination, line))
                    line += child.content.count("\n")
                    if child.type in {"softbreak", "hardbreak"}:
                        line += 1
    html.close()
    return document


def local_destination(source: str, destination: str) -> tuple[str, str, bool] | None:
    """Return path, fragment and directory requirement, or None for external URLs."""
    if destination.startswith("//") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", destination):
        return None
    if any(ord(character) < 32 for character in destination):
        raise InventoryError("unsupported control character in local link")
    try:
        url = urlsplit(destination)
    except ValueError as exc:
        raise InventoryError("invalid link URL") from exc
    if url.scheme or url.netloc or destination.startswith("//"):
        return None
    if re.search(r"%(?![0-9a-fA-F]{2})", url.path + url.fragment):
        raise InventoryError("invalid percent escape in local link")
    try:
        path = unquote(url.path, encoding="utf-8", errors="strict")
        fragment = unquote(url.fragment, encoding="utf-8", errors="strict")
    except UnicodeError as exc:
        raise InventoryError("local link must use UTF-8 URL encoding") from exc
    if "\\" in path or any(ord(character) < 32 for character in path + fragment):
        raise InventoryError("unsupported control character or backslash in local link")
    if not path:
        target = source
    elif path.startswith("/"):
        target = posixpath.normpath(path.lstrip("/"))
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
    if target == ".." or target.startswith("../"):
        raise InventoryError("local link escapes the repository root")
    return target, fragment, path.endswith("/")


def require_target(
    repository: Repository, target: str, files: set[str], directories: set[str],
    *, require_directory: bool,
) -> None:
    """Check selected targets without reading binary assets or following links."""
    current = repository.root
    for part in PurePosixPath(target).parts:
        if part in {".git", ".aws", ".ssh", ".venv_ci", "__pycache__"} or part == ".env" or part.startswith(".env."):
            raise InventoryError("local link targets environment or credential state")
        current /= part
        if current.is_symlink():
            raise InventoryError("local link target must not be a symbolic link")
    if require_directory and not (target in directories and current.is_dir()):
        raise InventoryError("local link ending in '/' must target a tracked directory")
    if target in files and current.is_file():
        return
    if target in directories and current.is_dir():
        return
    raise InventoryError("local target is missing or outside the tracked inventory")


def check_links(repository: Repository) -> tuple[int, list[Diagnostic]]:
    """Check the full selected document inventory, accepting fixture roots too."""
    if MarkdownIt is None:
        raise InventoryError(
            "markdown-it-py is missing; run python -m pip install -r scripts/ci/requirements.txt"
        )
    sources = [name for name in repository.files
               if PurePosixPath(name).suffix.lower() in DOCUMENT_SUFFIXES]
    if not sources:
        return 0, [Diagnostic("repository", "required Markdown/HTML inventory is empty")]
    parser = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
    documents = {}
    errors = []
    for source in sources:
        try:
            document = parse_document(source, repository.read_text(source), parser)
        except InventoryError as exc:
            errors.append(Diagnostic(source, str(exc).removeprefix(f"{source}: ")))
        except Exception as exc:
            errors.append(Diagnostic(source, f"cannot parse link document ({type(exc).__name__})"))
        else:
            documents[source] = document
            errors.extend(document.errors)
    files = set(repository.files)
    directories = {"."}
    for name in repository.files:
        directories.update(str(parent) for parent in PurePosixPath(name).parents)
    for source, document in documents.items():
        for destination, line in document.links:
            try:
                local = local_destination(source, destination)
                if local is None:
                    continue
                target, fragment, require_directory = local
                require_target(repository, target, files, directories,
                               require_directory=require_directory)
                if not fragment:
                    continue
                if PurePosixPath(target).suffix.lower() not in DOCUMENT_SUFFIXES:
                    raise InventoryError("unsupported fragment target; use a Markdown or HTML file")
                if target not in documents:
                    raise InventoryError("fragment target could not be parsed")
                if fragment not in documents[target].anchors:
                    if ":~:" in fragment or re.fullmatch(r"L\d+(?:-L?\d+)?", fragment):
                        raise InventoryError("unsupported text-selection or source-line fragment")
                    raise InventoryError("local fragment does not match a heading or HTML anchor")
            except InventoryError as exc:
                errors.append(Diagnostic(source, str(exc), line))
    return len(sources), errors


def main() -> int:
    try:
        count, errors = check_links(Repository())
    except InventoryError as exc:
        return report("links", 0, [Diagnostic("repository", str(exc))])
    except Exception as exc:
        return report("links", 0, [Diagnostic("repository", f"internal link error ({type(exc).__name__})")])
    return report("links", count, errors)


if __name__ == "__main__":
    raise SystemExit(main())
