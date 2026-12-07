"""Whitespace regressions selected in TEST mode A for turtle_repository_ci.

Expectations come from the plan's Whitespace rules/testing row and the
repository_ci.md whitespace policy. All fixture and index writes are temporary.
"""

from contextlib import redirect_stdout
from io import StringIO
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_metadata import FixtureCase, SCRIPT_DIRECTORY, common

sys.path.insert(0, str(SCRIPT_DIRECTORY))
try:
    import check_whitespace as whitespace
finally:
    sys.path.pop(0)


class WhitespaceFixtureCase(FixtureCase):
    def invoke_main(self, repository):
        output = StringIO()
        with patch.object(whitespace, "Repository", return_value=repository):
            with redirect_stdout(output):
                status = whitespace.main()
        return status, output.getvalue()


class WhitespaceRuleTests(WhitespaceFixtureCase):
    def test_empty_files_and_normalized_final_newlines_pass(self):
        for content in ("", "\n", "one\ntwo\n", "one\r\ntwo\r\n", "one\rtwo\r"):
            with self.subTest(content=repr(content)):
                source = self.write("source.txt", content)
                self.assertEqual(whitespace.check_whitespace(self.repository(source)), (1, []))

    def test_missing_final_newline_reports_last_content_line(self):
        for content, line in (("one", 1), ("one\ntwo", 2), ("one\r\ntwo", 2)):
            with self.subTest(content=repr(content)):
                source = self.write("source.txt", content)
                count, errors = whitespace.check_whitespace(self.repository(source))
                self.assertEqual(count, 1)
                self.assertEqual(len(errors), 1, errors)
                self.assertEqual((errors[0].path, errors[0].line), (source, line))
                self.assertIn("must end with a newline", errors[0].message)

    def test_exact_two_space_markdown_hard_breaks_pass(self):
        for suffix in ("md", "markdown", "MD", "MARKDOWN"):
            with self.subTest(suffix=suffix):
                source = self.write(f"source.{suffix}", (
                    "Content  \n\tIndented content  \n\n```text\nExample  \n```\n"
                ))
                self.assertEqual(whitespace.check_whitespace(self.repository(source)), (1, []))

    def test_disallowed_trailing_spaces_tabs_and_blank_lines(self):
        endings = (" ", "  ", "   ", "    ", "\t", " \t", "\t ", "\t  ")
        for suffix in ("md", "markdown", "py"):
            for content in ("private-body", "", "\t"):
                for ending in endings:
                    if suffix != "py" and content == "private-body" and ending == "  ":
                        continue  # The allowed exception has its own positive fixture.
                    with self.subTest(suffix=suffix, content=content, ending=repr(ending)):
                        source = self.write(f"source.{suffix}", f"first\n{content}{ending}\n")
                        count, errors = whitespace.check_whitespace(self.repository(source))
                        self.assertEqual(count, 1)
                        self.assertEqual(len(errors), 1, errors)
                        self.assertEqual((errors[0].path, errors[0].line), (source, 2))
                        self.assertIn("trailing", errors[0].message)
                        self.assertNotIn("private-body", str(errors[0]))

    def test_leading_and_internal_whitespace_is_allowed(self):
        source = self.write("source.py", "\t  first  second\tthird\n\n")
        self.assertEqual(whitespace.check_whitespace(self.repository(source)), (1, []))


class WhitespaceInventoryTests(WhitespaceFixtureCase):
    def test_binary_formats_are_skipped_without_reading(self):
        binary = [
            self.write(f"assets/image.{suffix}", b"\xff\x00\xfe")
            for suffix in ("png", "jpg", "jpeg", "gif", "webp", "ico", "pdf",
                           "PNG", "JPG", "JPEG", "GIF", "WEBP", "ICO", "PDF")
        ]
        source = self.write("source.md", "Content\n")
        repository = self.repository(source, *binary)
        with patch.object(repository, "read_text", wraps=repository.read_text) as read:
            self.assertEqual(whitespace.check_whitespace(repository), (1, []))
        read.assert_called_once_with(source)

    def test_binary_only_selection_fails_without_reading(self):
        asset = self.write("image.png", b"\xff")
        repository = self.repository(asset)
        with patch.object(repository, "read_text", side_effect=AssertionError("binary read")) as read:
            status, output = self.invoke_main(repository)
        read.assert_not_called()
        self.assertEqual(status, 1)
        self.assertIn("repository: required text inventory is empty", output)
        self.assertIn("whitespace: checked 0 file(s); 1 error(s)", output)

    def test_text_formats_extensionless_and_unknown_files_are_checked(self):
        sources = [
            self.write(name, "private-body \n")
            for name in ("image.svg", "LICENSE", ".gitignore", "source.py", "source.yml",
                         "source.html", "source.txt", "unknown.bin")
        ]
        count, errors = whitespace.check_whitespace(self.repository(*sources))
        self.assertEqual(count, len(sources))
        self.assertEqual([(e.path, e.line) for e in errors], [(p, 1) for p in sorted(sources)])
        self.assertTrue(all("trailing" in e.message for e in errors))

    def test_failed_text_reads_count_attempts_and_continue(self):
        for failure in ("missing", "invalid_utf8", "unreadable"):
            with self.subTest(failure=failure):
                bad = "bad.bin"
                (self.root / bad).unlink(missing_ok=True)
                if failure != "missing":
                    self.write(bad, b"\xff" if failure == "invalid_utf8" else "private-body\n")
                source = self.write("source.txt", "private-body\t\n")
                original = common.Path.read_text

                def read(path, *args, **kwargs):
                    if path == self.root / bad and failure == "unreadable":
                        raise PermissionError("private-read-detail")
                    return original(path, *args, **kwargs)

                with patch.object(common.Path, "read_text", new=read):
                    status, output = self.invoke_main(self.repository(bad, source))
                self.assertEqual(status, 1)
                self.assertIn("bad.bin: required file must be readable UTF-8 text", output)
                self.assertIn("source.txt:1: trailing spaces and tabs are forbidden", output)
                self.assertIn("whitespace: checked 2 file(s); 2 error(s)", output)
                for private in ("private-body", "private-read-detail"):
                    self.assertNotIn(private, output)


class WhitespaceCommandTests(WhitespaceFixtureCase):
    def test_main_success_validation_failure_and_sanitized_internal_failure(self):
        source = self.write("source.txt", "Content\n")
        self.assertEqual(self.invoke_main(self.repository(source)), (
            0, "whitespace: checked 1 file(s); 0 error(s)\n",
        ))
        self.write(source, "private-body\t")
        status, output = self.invoke_main(self.repository(source))
        self.assertEqual(status, 1)
        self.assertIn("source.txt:1: nonempty text must end with a newline", output)
        self.assertIn("source.txt:1: trailing spaces and tabs are forbidden", output)
        self.assertIn("whitespace: checked 1 file(s); 2 error(s)", output)
        self.assertNotIn("private-body", output)
        with patch.object(whitespace, "check_whitespace", side_effect=RuntimeError("private-detail")):
            status, output = self.invoke_main(self.repository(source))
        self.assertEqual(status, 1)
        self.assertEqual(output, (
            "repository: internal whitespace error (RuntimeError)\n"
            "whitespace: checked 0 file(s); 1 error(s)\n"
        ))

    def test_inventory_failure_exits_nonzero_with_zero_count(self):
        output = StringIO()
        with patch.object(whitespace, "Repository", side_effect=common.InventoryError("inventory unavailable")):
            with redirect_stdout(output):
                self.assertEqual(whitespace.main(), 1)
        self.assertEqual(output.getvalue(), (
            "repository: inventory unavailable\n"
            "whitespace: checked 0 file(s); 1 error(s)\n"
        ))

    def test_cli_checks_selected_working_tree_without_repository_writes(self):
        self.git("init", "--quiet")
        source = self.write("source with spaces.txt", "Content\n")
        plan = self.write("docs/plans/fixture_plan.md", "- [ ] Fixture step\n")
        backlog = self.write("docs/backlog.md", "- [ ] Fixture feature\n")
        untracked = self.write("untracked.txt", "private-untracked\t")
        scripts = []
        for name in ("common.py", "check_whitespace.py"):
            relative = f"scripts/ci/{name}"
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SCRIPT_DIRECTORY / name, destination)
            scripts.append(relative)
        self.git("add", "--", source, plan, backlog)
        index_before = self.git("ls-files", "--stage")
        cwd = self.root / "unrelated"
        cwd.mkdir()
        for valid in (True, False):
            with self.subTest(valid=valid):
                if not valid:
                    self.write(source, "\nprivate-body\t")  # Leave the indexed version valid.
                before = {p: (self.root / p).read_bytes()
                          for p in (source, plan, backlog, untracked, *scripts)}
                status_before = self.git("status", "--short", "--untracked-files=all")
                result = subprocess.run(
                    [sys.executable, "-B", str(self.root / "scripts/ci/check_whitespace.py")],
                    cwd=cwd, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0 if valid else 1)
                self.assertIn(f"whitespace: checked 3 file(s); {0 if valid else 2} error(s)", result.stdout)
                self.assertEqual(result.stderr, "")
                if not valid:
                    self.assertIn(f"{source}:2: nonempty text must end with a newline", result.stdout)
                    self.assertIn(f"{source}:2: trailing spaces and tabs are forbidden", result.stdout)
                for private in ("private-body", "private-untracked", "untracked.txt"):
                    self.assertNotIn(private, result.stdout)
                self.assertEqual(self.git("ls-files", "--stage"), index_before)
                self.assertEqual(self.git("status", "--short", "--untracked-files=all"), status_before)
                self.assertEqual({p: (self.root / p).read_bytes() for p in before}, before)


if __name__ == "__main__":
    unittest.main()
