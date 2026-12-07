"""Check inventoried text formatting while preserving Markdown hard breaks."""

from pathlib import PurePosixPath

from common import Diagnostic, InventoryError, Repository, report


# Only these binary asset formats bypass text reads. SVG remains UTF-8 text;
# unknown formats must not silently bypass validation based on their contents.
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf"}
MARKDOWN_SUFFIXES = {".md", ".markdown"}


def check_whitespace(repository: Repository) -> tuple[int, list[Diagnostic]]:
    """Return attempted text-file count and errors, including fixture inputs."""
    paths = [path for path in repository.files
             if PurePosixPath(path).suffix.lower() not in BINARY_SUFFIXES]
    if not paths:
        return 0, [Diagnostic("repository", "required text inventory is empty")]
    errors = []
    for path in paths:
        try:
            text = repository.read_text(path)
        except InventoryError as exc:
            errors.append(Diagnostic(path, str(exc).removeprefix(f"{path}: ")))
            continue
        # Shared reads normalize line endings. Split only at normalized newlines
        # so Unicode separators in content cannot hide trailing spaces or tabs.
        lines = text.split("\n")
        if text and not text.endswith("\n"):
            errors.append(Diagnostic(path, "nonempty text must end with a newline", len(lines)))
        markdown = PurePosixPath(path).suffix.lower() in MARKDOWN_SUFFIXES
        for number, line in enumerate(lines, 1):
            content = line.rstrip(" \t")
            trailing = line[len(content):]
            if not trailing:
                continue
            if markdown and content.strip() and trailing == "  ":
                continue
            rule = (
                "trailing whitespace is forbidden; Markdown hard breaks require exactly two spaces on a nonblank line"
                if markdown else "trailing spaces and tabs are forbidden"
            )
            errors.append(Diagnostic(path, rule, number))
    return len(paths), errors


def main() -> int:
    try:
        count, errors = check_whitespace(Repository())
    except InventoryError as exc:
        return report("whitespace", 0, [Diagnostic("repository", str(exc))])
    except Exception as exc:
        return report("whitespace", 0, [Diagnostic("repository", f"internal whitespace error ({type(exc).__name__})")])
    return report("whitespace", count, errors)


if __name__ == "__main__":
    raise SystemExit(main())
