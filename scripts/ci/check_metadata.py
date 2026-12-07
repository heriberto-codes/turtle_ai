"""Validate initial YAML frontmatter for every inventoried Turtle skill."""

from pathlib import PurePosixPath

from common import Diagnostic, InventoryError, Repository, report

try:
    import yaml
except ImportError:
    yaml = None


if yaml is not None:
    class UniqueKeyLoader(yaml.SafeLoader):
        """Keep SafeLoader behavior while rejecting repeated explicit keys."""

        def __init__(self, stream):
            super().__init__(stream)
            self._checked_mappings = set()

        def flatten_mapping(self, node):
            # Aliases reuse nodes that PyYAML may already have expanded in
            # place. Check each node's original keys only once, allowing merge
            # defaults to be overridden without hiding explicit duplicates.
            if node in self._checked_mappings:
                return super().flatten_mapping(node)
            seen = set()
            for key_node, _ in node.value:
                key = (
                    ("merge",)
                    if key_node.tag == "tag:yaml.org,2002:merge"
                    else self.construct_object(key_node)
                )
                try:
                    duplicate = key in seen
                    seen.add(key)
                except TypeError as exc:
                    raise yaml.constructor.ConstructorError(
                        "while constructing a mapping", node.start_mark,
                        "mapping keys must be hashable", key_node.start_mark,
                    ) from exc
                if duplicate:
                    raise yaml.constructor.ConstructorError(
                        "while constructing a mapping", node.start_mark,
                        "duplicate mapping key", key_node.start_mark,
                    )
            self._checked_mappings.add(node)
            super().flatten_mapping(node)


def check_metadata(repository: Repository) -> tuple[int, list[Diagnostic]]:
    """Return attempted file count and errors; accept fixture repositories too."""
    if yaml is None:
        raise InventoryError(
            "PyYAML is missing; run python -m pip install -r scripts/ci/requirements.txt"
        )
    directories = repository.skill_directories()
    if not directories:
        return 0, [Diagnostic(".agents/skills", "required Turtle skill inventory is empty")]
    errors = []
    names = {}
    for directory in directories:
        path = f"{directory}/SKILL.md"
        try:
            text = repository.read_text(path)
        except InventoryError as exc:
            errors.append(Diagnostic(path, str(exc).removeprefix(f"{path}: ")))
            continue
        lines = text.splitlines(keepends=True)
        if not lines or lines[0].rstrip("\r\n") != "---":
            errors.append(Diagnostic(path, "initial YAML frontmatter must start with ---", 1))
            continue
        end = next(
            (index for index in range(1, len(lines)) if lines[index].rstrip("\r\n") == "---"),
            None,
        )
        if end is None:
            errors.append(Diagnostic(path, "initial YAML frontmatter needs a closing ---", 1))
            continue
        frontmatter = "".join(lines[1:end])
        loader = None
        try:
            loader = UniqueKeyLoader(frontmatter)
            node = loader.get_single_node()
            metadata = loader.construct_document(node) if node is not None else None
        except yaml.YAMLError as exc:
            mark = getattr(exc, "problem_mark", None)
            line = mark.line + 2 if mark else 2
            if isinstance(exc, yaml.reader.ReaderError):
                # read_text normalizes CR/CRLF; retain YAML's other printable
                # line breaks when converting the reader's character offset.
                line = 2 + sum(
                    character in "\n\x85\u2028\u2029"
                    for character in frontmatter[:exc.position]
                )
            # Do not echo YAML snippets or unknown field values into CI logs.
            reason = "duplicate mapping key" if getattr(exc, "problem", None) == "duplicate mapping key" else "invalid or unsafe YAML frontmatter"
            errors.append(Diagnostic(path, reason, line))
            continue
        finally:
            if loader is not None:
                loader.dispose()
        if not isinstance(metadata, dict):
            errors.append(Diagnostic(path, "frontmatter must be a YAML mapping", 2))
            continue
        field_lines = {
            key.value: key.start_mark.line + 2
            for key, _ in node.value
            if isinstance(key, yaml.ScalarNode) and key.tag == "tag:yaml.org,2002:str"
        }
        for field in ("name", "description"):
            value = metadata.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(Diagnostic(path, f"{field} must be a nonempty string", field_lines.get(field, 2)))
        name = metadata.get("name")
        if isinstance(name, str) and name.strip():
            line = field_lines.get("name", 2)
            if name != PurePosixPath(directory).name:
                errors.append(Diagnostic(path, "name must match its skill directory", line))
            if name in names:
                errors.append(Diagnostic(path, f"name duplicates the skill in {names[name]}", line))
            else:
                names[name] = path
    return len(directories), errors


def main() -> int:
    try:
        count, errors = check_metadata(Repository())
    except InventoryError as exc:
        return report("metadata", 0, [Diagnostic("repository", str(exc))])
    except Exception as exc:
        # Unexpected failures must fail closed without printing document data.
        return report("metadata", 0, [Diagnostic("repository", f"internal metadata error ({type(exc).__name__})")])
    return report("metadata", count, errors)


if __name__ == "__main__":
    raise SystemExit(main())
