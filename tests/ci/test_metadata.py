"""Step-one CI regressions, grounded in turtle_repository_ci_plan.md.

All malformed inputs and Git/index mutations stay in temporary repositories.
Run with: python -m unittest discover -s tests/ci -p 'test_*.py'
"""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


SCRIPT_DIRECTORY = Path(__file__).resolve().parents[2] / "scripts" / "ci"
sys.path.insert(0, str(SCRIPT_DIRECTORY))
try:
    import common
    import check_metadata as metadata
finally:
    sys.path.pop(0)


class FixtureCase(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
        return name

    def skill(self, name="turtle-example", frontmatter=None, body=""):
        if frontmatter is None:
            frontmatter = f"name: {name}\ndescription: A fixture skill\n"
        return self.write(
            f".agents/skills/{name}/SKILL.md",
            f"---\n{frontmatter}---\n{body}",
        )

    def repository(self, *files):
        return common.Repository(self.root, files=files)

    def git(self, *arguments):
        return subprocess.run(
            ["git", "-C", str(self.root), *arguments],
            check=True, capture_output=True, text=True,
        ).stdout

    def invoke_main(self, repository):
        output = StringIO()
        with patch.object(metadata, "Repository", return_value=repository):
            with redirect_stdout(output):
                status = metadata.main()
        return status, output.getvalue()


class MetadataTests(FixtureCase):
    def test_valid_frontmatter_optional_fields_and_body_separators(self):
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=repr(newline)):
                path = self.skill(
                    frontmatter=(
                        "name: turtle-example\ndescription: Valid fixture\n"
                        "optional: [one, 2, null]\n"
                    ),
                    body="Body\n---\nname: body-is-not-metadata\n---\n",
                )
                text = (self.root / path).read_text().replace("\n", newline)
                self.write(path, text)
                self.assertEqual(metadata.check_metadata(self.repository(path)), (1, []))

    def test_reused_merge_aliases_allow_explicit_overrides(self):
        path = self.skill(frontmatter=(
            "name: turtle-example\ndescription: Valid fixture\n"
            "base: &base\n  enabled: true\n"
            "derived: &derived\n  <<: *base\n  enabled: false\n"
            "copy:\n  <<: *derived\n"
        ))
        self.assertEqual(metadata.check_metadata(self.repository(path)), (1, []))

    def test_required_fields_are_nonempty_strings(self):
        for field in ("name", "description"):
            for value in (None, "''", "'   '", "false", "42", "null", "[]", "{}"):
                with self.subTest(field=field, value=value):
                    fields = {"name": "turtle-example", "description": "Valid fixture"}
                    if value is None:
                        del fields[field]
                    else:
                        fields[field] = value
                    path = self.skill(frontmatter="".join(
                        f"{key}: {item}\n" for key, item in fields.items()
                    ))
                    count, errors = metadata.check_metadata(self.repository(path))
                    line = 3 if field == "description" and value is not None else 2
                    self.assertEqual(count, 1)
                    self.assertEqual(errors, [common.Diagnostic(
                        path, f"{field} must be a nonempty string", line,
                    )])

    def test_frontmatter_must_be_a_mapping(self):
        for value in ("", "[]\n", "null\n", "plain scalar\n"):
            with self.subTest(value=value):
                path = self.skill(frontmatter=value)
                self.assertEqual(metadata.check_metadata(self.repository(path)), (
                    1, [common.Diagnostic(path, "frontmatter must be a YAML mapping", 2)],
                ))

    def test_initial_delimiters_are_required(self):
        for content, message in (
            ("", "initial YAML frontmatter must start with ---"),
            ("Body\n---\nname: turtle-example\n---\n",
             "initial YAML frontmatter must start with ---"),
            ("---\nname: turtle-example\n", "initial YAML frontmatter needs a closing ---"),
        ):
            with self.subTest(content=content):
                path = self.write(".agents/skills/turtle-example/SKILL.md", content)
                self.assertEqual(metadata.check_metadata(self.repository(path)), (
                    1, [common.Diagnostic(path, message, 1)],
                ))

    def test_duplicate_names_and_directory_mismatch_are_both_reported(self):
        first = self.skill("turtle-a")
        second = self.skill("turtle-b", "name: turtle-a\ndescription: Valid fixture\n")
        self.assertEqual(metadata.check_metadata(self.repository(second, first)), (
            2, [
                common.Diagnostic(second, "name must match its skill directory", 2),
                common.Diagnostic(second, f"name duplicates the skill in {first}", 2),
            ],
        ))

    def test_explicit_duplicate_keys_fail_at_every_depth(self):
        for extra, line in (
            ("description: Repeated\n", 4),
            ("optional:\n  enabled: true\n  enabled: false\n", 6),
            ("base: &base\n  enabled: true\n  enabled: false\ncopy:\n  <<: *base\n", 6),
        ):
            with self.subTest(extra=extra):
                path = self.skill(frontmatter=(
                    "name: turtle-example\ndescription: Valid fixture\n" + extra
                ))
                self.assertEqual(metadata.check_metadata(self.repository(path)), (
                    1, [common.Diagnostic(path, "duplicate mapping key", line)],
                ))

    def test_malformed_yaml_and_unsafe_tags_are_sanitized(self):
        for extra in (
            "optional: [fixture-private-marker\n",
            "optional: !!python/object/apply:builtins.str [fixture-private-marker]\n",
        ):
            with self.subTest(extra=extra):
                path = self.skill(frontmatter=(
                    "name: turtle-example\ndescription: Valid fixture\n" + extra
                ))
                count, errors = metadata.check_metadata(self.repository(path))
                self.assertEqual(count, 1)
                self.assertEqual(len(errors), 1)
                self.assertEqual(errors[0].path, path)
                self.assertEqual(errors[0].message, "invalid or unsafe YAML frontmatter")
                self.assertGreaterEqual(errors[0].line, 4)
                status, output = self.invoke_main(self.repository(path))
                self.assertEqual(status, 1)
                self.assertIn(str(errors[0]), output)
                self.assertNotIn("fixture-private-marker", output)

    def test_reader_error_reports_original_line_and_continues(self):
        for separator in ("\n", "\r\n", "\r", "\x85", "\u2028", "\u2029"):
            with self.subTest(separator=repr(separator)):
                first = self.write(
                    ".agents/skills/turtle-a/SKILL.md",
                    "---\nname: turtle-a" + separator
                    + "description: fixture-private-marker\0\n---\n",
                )
                second = self.skill("turtle-b", "name: turtle-b\ndescription: false\n")
                repository = self.repository(second, first)
                self.assertEqual(metadata.check_metadata(repository), (
                    2, [
                        common.Diagnostic(first, "invalid or unsafe YAML frontmatter", 3),
                        common.Diagnostic(second, "description must be a nonempty string", 3),
                    ],
                ))
                status, output = self.invoke_main(repository)
                self.assertEqual(status, 1)
                self.assertIn(f"{first}:3: invalid or unsafe YAML frontmatter", output)
                self.assertIn(f"{second}:3: description must be a nonempty string", output)
                self.assertIn("metadata: checked 2 file(s); 2 error(s)", output)
                self.assertNotIn("fixture-private-marker", output)
                self.assertNotIn("Traceback", output)

    def test_missing_skill_counts_as_attempted_and_does_not_stop_other_files(self):
        support = self.write(".agents/skills/turtle-a/references/notes.md", "Fixture\n")
        first = ".agents/skills/turtle-a/SKILL.md"
        second = self.skill("turtle-b", "name: turtle-b\ndescription: false\n")
        for files in ((support, second), (support, first, second)):
            with self.subTest(files=files):
                count, errors = metadata.check_metadata(self.repository(*files))
                self.assertEqual(count, 2)
                self.assertEqual([error.path for error in errors], [first, second])
                self.assertIn("required file", errors[0].message)
                self.assertEqual(errors[1].message, "description must be a nonempty string")

    def test_unreadable_and_invalid_utf8_inputs_fail(self):
        path = self.skill()
        self.write(path, b"\xff")
        self.assertEqual(metadata.check_metadata(self.repository(path)), (
            1, [common.Diagnostic(path, "required file must be readable UTF-8 text")],
        ))
        # Permission bits behave differently for privileged users; inject the OS error.
        with patch.object(Path, "read_text", side_effect=PermissionError("fixture-private-marker")):
            self.assertEqual(metadata.check_metadata(self.repository(path)), (
                1, [common.Diagnostic(path, "required file must be readable UTF-8 text")],
            ))

    def test_empty_skill_selection_fails(self):
        path = self.write("README.md", "Fixture\n")
        self.assertEqual(metadata.check_metadata(self.repository(path)), (
            0, [common.Diagnostic(".agents/skills", "required Turtle skill inventory is empty")],
        ))


class RepositoryTests(FixtureCase):
    def test_explicit_inventory_is_sorted_deduplicated_and_scoped(self):
        self.write("z with spaces.md", "Working tree\n")
        repository = self.repository("z with spaces.md", "a.md", "z with spaces.md")
        self.assertEqual(repository.files, ("a.md", "z with spaces.md"))
        self.assertEqual(repository.read_text("z with spaces.md"), "Working tree\n")
        with self.assertRaises(common.InventoryError):
            repository.read_text("unselected.md")

    def test_git_inventory_reads_unstaged_content_and_omits_untracked_files(self):
        self.git("init", "--quiet")
        first = self.write("z with spaces.md", "Staged\n")
        second = self.write("a.md", "Tracked\n")
        self.git("add", "--", first, second)
        self.write(first, "Unstaged\n")
        self.write("untracked.md", "Outside inventory\n")
        repository = common.Repository(self.root)
        self.assertEqual(repository.files, (second, first))
        self.assertEqual(repository.read_text(first), "Unstaged\n")
        with self.assertRaises(common.InventoryError):
            repository.read_text("untracked.md")
        with self.assertRaises(common.InventoryError):
            common.Repository(self.root / ".git")

    def test_empty_inventory_and_invalid_roots_fail(self):
        with self.assertRaises(common.InventoryError):
            self.repository()
        with self.assertRaises(common.InventoryError):
            common.Repository(self.root / "absent", files=["README.md"])
        with self.assertRaises(common.InventoryError):
            common.Repository(self.root)
        self.git("init", "--quiet")
        with self.assertRaises(common.InventoryError):
            common.Repository(self.root)

    def test_invalid_relative_paths_fail(self):
        for path in ("", "/absolute", "../escape", "a/../b", "a//b", "./a", ".git/config", "a\0b"):
            with self.subTest(path=path):
                with self.assertRaises(common.InventoryError):
                    self.repository(path)

    def test_local_state_paths_are_refused_before_opening(self):
        for path in (
            ".env", ".env.local", ".aws/config", ".ssh/id_fixture",
            ".venv_ci/config", "scripts/ci/__pycache__/fixture.pyc",
        ):
            with self.subTest(path=path):
                repository = self.repository(path)
                with patch.object(Path, "read_text") as read:
                    with self.assertRaises(common.InventoryError):
                        repository.read_text(path)
                read.assert_not_called()

    def test_file_and_parent_symlinks_are_refused_before_opening(self):
        self.write("target/file.md", "Synthetic fixture\n")
        (self.root / "linked.md").symlink_to(self.root / "target/file.md")
        (self.root / "linked_dir").symlink_to(self.root / "target", target_is_directory=True)
        for path in ("linked.md", "linked_dir/file.md"):
            with self.subTest(path=path):
                repository = self.repository(path)
                with patch.object(Path, "read_text") as read:
                    with self.assertRaises(common.InventoryError):
                        repository.read_text(path)
                read.assert_not_called()


class CommandTests(FixtureCase):
    def test_missing_dependency_has_nonzero_status_and_install_instruction(self):
        path = self.skill()
        with patch.object(metadata, "yaml", None):
            status, output = self.invoke_main(self.repository(path))
        self.assertEqual(status, 1)
        self.assertIn("pip install -r scripts/ci/requirements.txt", output)
        self.assertIn("metadata: checked 0 file(s); 1 error(s)", output)

    def test_unavailable_or_failing_git_has_nonzero_status(self):
        for failure in (
            OSError("fixture-private-marker"),
            subprocess.CompletedProcess(["git"], 1, b"", b"fixture-private-marker"),
        ):
            with self.subTest(failure=type(failure).__name__):
                output = StringIO()
                options = {"side_effect": failure} if isinstance(failure, OSError) else {"return_value": failure}
                with patch.object(metadata, "Repository", side_effect=lambda: common.Repository(self.root)):
                    with patch.object(common.subprocess, "run", **options):
                        with redirect_stdout(output):
                            status = metadata.main()
                self.assertEqual(status, 1)
                self.assertIn("Git", output.getvalue())
                self.assertIn("metadata: checked 0 file(s); 1 error(s)", output.getvalue())
                self.assertNotIn("fixture-private-marker", output.getvalue())

    def test_unexpected_internal_failure_is_sanitized(self):
        with patch.object(metadata, "check_metadata", side_effect=RuntimeError("fixture-private-marker")):
            status, output = self.invoke_main(self.repository(self.skill()))
        self.assertEqual(status, 1)
        self.assertIn("internal metadata error (RuntimeError)", output)
        self.assertIn("metadata: checked 0 file(s); 1 error(s)", output)
        self.assertNotIn("fixture-private-marker", output)

    def test_cli_success_failure_and_no_repository_writes(self):
        self.git("init", "--quiet")
        path = self.skill()
        plan = self.write("docs/plans/fixture_plan.md", "- [ ] Fixture step\n")
        backlog = self.write("docs/backlog.md", "- [ ] Fixture feature\n")
        for name in ("common.py", "check_metadata.py"):
            destination = self.root / "scripts/ci" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SCRIPT_DIRECTORY / name, destination)
        self.git("add", "--", path, plan, backlog)
        index_before = self.git("ls-files", "--stage")
        # An unrelated cwd verifies that the command locates its own repository.
        cwd = self.root / "unrelated"
        cwd.mkdir()
        for valid in (True, False):
            with self.subTest(valid=valid):
                if not valid:
                    self.skill(frontmatter="name: turtle-example\ndescription: false\n")
                before = {name: (self.root / name).read_bytes() for name in (path, plan, backlog)}
                result = subprocess.run(
                    [sys.executable, "-B", str(self.root / "scripts/ci/check_metadata.py")],
                    cwd=cwd, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0 if valid else 1)
                self.assertIn(f"metadata: checked 1 file(s); {0 if valid else 1} error(s)", result.stdout)
                self.assertEqual(result.stderr, "")
                if not valid:
                    self.assertIn(f"{path}:3: description must be a nonempty string", result.stdout)
                self.assertEqual(self.git("ls-files", "--stage"), index_before)
                self.assertEqual(
                    {name: (self.root / name).read_bytes() for name in before}, before,
                )


if __name__ == "__main__":
    unittest.main()
