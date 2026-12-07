"""Read-only repository inventory and diagnostics shared by maintenance checks."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import os
import subprocess


DEFAULT_ROOT = Path(__file__).resolve().parents[2]


class InventoryError(Exception):
    """Required repository inputs could not be selected or read safely."""


@dataclass(frozen=True)
class Diagnostic:
    path: str
    message: str
    line: int | None = None

    def __str__(self) -> str:
        location = self.path if self.line is None else f"{self.path}:{self.line}"
        return f"{location}: {self.message}"


def _git(root: Path, *arguments: str) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise InventoryError("Git is unavailable; install Git and retry") from exc
    if result.returncode:
        raise InventoryError("Git inventory failed; use a readable repository root")
    return result.stdout


class Repository:
    """Select tracked paths, or an explicit file list for isolated fixtures.

    Paths are repository-relative POSIX strings. Contents always come from the
    working tree, including edits to tracked files that have not been staged.
    """

    def __init__(
        self,
        root: Path = DEFAULT_ROOT,
        files: Iterable[str] | None = None,
    ) -> None:
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise InventoryError("repository root must be an existing directory")
        if files is None:
            git_root = Path(os.fsdecode(_git(self.root, "rev-parse", "--show-toplevel")).rstrip("\n"))
            if git_root.resolve() != self.root:
                raise InventoryError("inventory root must be the Git repository root")
            raw = _git(self.root, "ls-files", "--cached", "--full-name", "-z")
            files = (os.fsdecode(item) for item in raw.split(b"\0") if item)
        selected = set()
        for name in files:
            path = PurePosixPath(name)
            if (
                not name
                or path.is_absolute()
                or ".." in path.parts
                or path.as_posix() != name
                or ".git" in path.parts
                or "\0" in name
            ):
                raise InventoryError("inventory contains an invalid repository-relative path")
            selected.add(name)
        self.files = tuple(sorted(selected))
        if not self.files:
            raise InventoryError("repository inventory is empty; stage intended inputs first")

    def read_text(self, name: str) -> str:
        """Read a selected UTF-8 file without following links into local state."""
        if name not in self.files:
            raise InventoryError(f"{name}: required file is absent from the inventory")
        relative = PurePosixPath(name)
        current = self.root
        for part in relative.parts:
            if part in {".git", ".aws", ".ssh", ".venv_ci", "__pycache__"} or part == ".env" or part.startswith(".env."):
                raise InventoryError(f"{name}: refusing to read local environment or credential state")
            current /= part
            if current.is_symlink():
                raise InventoryError(f"{name}: validator inputs must not be symbolic links")
        try:
            return current.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise InventoryError(f"{name}: required file must be readable UTF-8 text") from exc

    def skill_directories(self) -> tuple[str, ...]:
        """Infer skill folders from all selected files, including support files."""
        directories = set()
        for name in self.files:
            parts = PurePosixPath(name).parts
            if len(parts) >= 3 and parts[:2] == (".agents", "skills") and parts[2].startswith("turtle-"):
                directories.add("/".join(parts[:3]))
        return tuple(sorted(directories))


def report(check: str, count: int, diagnostics: Iterable[Diagnostic]) -> int:
    """Print counts even on failure, and return a process exit status."""
    errors = list(diagnostics)
    for error in errors:
        print(error)
    print(f"{check}: checked {count} file(s); {len(errors)} error(s)")
    return int(bool(errors))
