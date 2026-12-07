"""Step-two link regressions from the approved plan and TEST mode A.

The plan's Links testing row and repository_ci.md's supported syntax define
the expectations. All inputs and Git/index mutations stay in temp fixtures.
"""

from contextlib import redirect_stdout
from io import StringIO
import shutil
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_metadata import FixtureCase, SCRIPT_DIRECTORY, common

sys.path.insert(0, str(SCRIPT_DIRECTORY))
try:
    import check_links as links
finally:
    sys.path.pop(0)


class LinkFixtureCase(FixtureCase):
    def invoke_main(self, repository):
        output = StringIO()
        with patch.object(links, "Repository", return_value=repository):
            with redirect_stdout(output):
                status = links.main()
        return status, output.getvalue()

    def assert_rejected(self, repository, source, line, message):
        count, errors = links.check_links(repository)
        self.assertGreater(count, 0)
        self.assertEqual(len(errors), 1, errors)
        self.assertEqual((errors[0].path, errors[0].line), (source, line))
        self.assertIn(message, errors[0].message)


class LinkSyntaxTests(LinkFixtureCase):
    def test_markdown_links_images_references_and_tables(self):
        target = self.write("target.md", "# Destination\n")
        image = self.write("image.bin", b"\xff\x00\xfe")
        syntax = (
            "[inline](target.md#destination)",
            "[label][ref]\n\n[ref]: target.md#destination",
            "[ref][]\n\n[ref]: target.md#destination",
            "[ref]\n\n[ref]: target.md#destination",
            "![alt](image.bin)",
            "![alt][ref]\n\n[ref]: image.bin",
            "| Link |\n| --- |\n| [cell](target.md#destination) |",
            "~~[strike](target.md#destination)~~",
        )
        for content in syntax:
            for valid in (True, False):
                with self.subTest(content=content, valid=valid):
                    source = self.write("source.md", content + "\n")
                    selected = (source, target, image) if valid else (source,)
                    count, errors = links.check_links(self.repository(*selected))
                    self.assertEqual(count, 2 if valid else 1)
                    self.assertEqual(len(errors), 0 if valid else 1, errors)
                    if errors:
                        self.assertEqual(errors[0].path, source)
                        self.assertEqual(errors[0].line, 3 if content.startswith("| Link") else 1)
                        self.assertIn("missing or outside", errors[0].message)

    def test_html_multiline_attributes_entities_and_locations(self):
        target = self.write("a&b.bin", b"\xff")
        content = '\n<a\n href="a&amp;b.bin">link</a>\n<img\n src="a&amp;b.bin">\n'
        for extension in ("md", "html", "htm", "HTML"):
            with self.subTest(extension=extension):
                source = self.write(f"source.{extension}", content)
                self.assertEqual(links.check_links(self.repository(source, target)), (1, []))
                count, errors = links.check_links(self.repository(source))
                self.assertEqual(count, 1)
                self.assertEqual([(e.path, e.line) for e in errors], [(source, 2), (source, 4)])
                self.assertTrue(all("missing or outside" in e.message for e in errors))

    def test_relative_root_same_file_queries_and_single_decoding(self):
        target = self.write("a b/É.markdown", "# Déjà vu\n")
        literal_percent = self.write("literal%20.bin", b"\xff")
        source = self.write("docs/source.MD", (
            "# Here\n"
            "[self](#here)\n"
            "[relative](../a%20b/%C3%89.markdown?ignored=%GG#d%C3%A9j%C3%A0-vu)\n"
            "[root](/a%20b/%C3%89.markdown#d%C3%A9j%C3%A0-vu)\n"
            "[once](../literal%2520.bin)\n"
            "[query](?ignored=anything#here)\n"
        ))
        self.assertEqual(links.check_links(self.repository(source, target, literal_percent)), (2, []))

    def test_directories_require_selected_descendants_and_binary_is_not_read(self):
        asset = self.write("assets/image.bin", b"\xff\xfe\x00")
        source = self.write("source.md", "[dir](assets/)\n[image](assets/image.bin)\n")
        self.assertEqual(links.check_links(self.repository(source, asset)), (1, []))
        self.write("source.md", "[unselected](assets/)\n")
        self.assert_rejected(self.repository(source), source, 1, "must target a tracked directory")

    def test_trailing_slash_requires_directory_after_decoding(self):
        target = self.write("target.md", "# Heading\n")
        child = self.write("directory/child.bin", b"\xff")
        invalid = (
            "target.md/", "target.md%2F", "/target.md/",
            "/target.md%2f?query=value#heading", "target.md/?query=value#heading",
        )
        valid = ("target.md#heading", "directory/", "directory%2F", "/", "./")
        for extension in ("md", "html"):
            for destination in (*invalid, *valid):
                with self.subTest(extension=extension, destination=destination):
                    content = (f"[link]({destination})" if extension == "md"
                               else f'<a href="{destination}">link</a>')
                    source = self.write(f"source.{extension}", content + "\n")
                    repository = self.repository(source, target, child)
                    if destination in invalid:
                        self.assert_rejected(repository, source, 1, "must target a tracked directory")
                    else:
                        self.assertEqual(links.check_links(repository), (2, []))

    def test_missing_unselected_escaping_symlink_and_protected_targets(self):
        target = self.write("target.bin", b"\xff")
        (self.root / "alias.bin").symlink_to(self.root / target)
        (self.root / "alias_dir").symlink_to(self.root, target_is_directory=True)
        cases = (
            ("missing.bin", (), "missing or outside"),
            (target, (), "missing or outside"),
            ("../outside.bin", (), "escapes the repository root"),
            ("alias.bin", ("alias.bin",), "must not be a symbolic link"),
            ("alias_dir/target.bin", ("alias_dir/target.bin",), "must not be a symbolic link"),
            ("alias_dir/", ("alias_dir/target.bin",), "must not be a symbolic link"),
            (".env", (), "environment or credential state"),
            (".env.local", (), "environment or credential state"),
            (".aws/config", (), "environment or credential state"),
            (".git/config", (), "environment or credential state"),
        )
        for destination, selected, message in cases:
            with self.subTest(destination=destination):
                source = self.write("source.md", f"[link]({destination})\n")
                self.assert_rejected(self.repository(source, *selected), source, 1, message)


class AnchorTests(LinkFixtureCase):
    def test_visible_heading_text_setext_punctuation_unicode_and_duplicates(self):
        target = self.write("target.md", (
            "# *Bold* [Link](target.md) `Code` ![Alt](image.bin)\n"
            "Setext Heading\n---\n"
            "# Café, Θ! 42_Yes 🚀\n"
            "# Two  Spaces\n"
            "# e\u0301\n"
            "# Repeat\n# Repeat\n# Repeat-1\n# Repeat\n"
        ))
        image = self.write("image.bin", b"\xff")
        fragments = (
            "bold-link-code-alt", "setext-heading", "café-θ-42_yes-",
            "two--spaces", "e\u0301", "repeat", "repeat-1", "repeat-1-1", "repeat-2",
        )
        source = self.write("source.md", "\n".join(f"[link](target.md#{f})" for f in fragments))
        self.assertEqual(links.check_links(self.repository(source, target, image)), (2, []))
        for fragment in ("two-spaces", "é", "repeat-3", "Café-θ-42_yes-"):
            with self.subTest(fragment=fragment):
                self.write(source, f"[link](target.md#{fragment})\n")
                self.assert_rejected(self.repository(source, target, image), source, 1, "does not match")

    def test_explicit_anchors_entities_case_and_independent_numbering(self):
        target = self.write("target.md", (
            '<a id="repeat"></a>\n\n# Repeat\n# Repeat\n'
            '<span id="Case&amp;Value"></span>\n<a name="Named"></a>\n'
        ))
        html = self.write("target.html", '<h1>No generated ID</h1><a id="ID"></a><a name="Old"></a>\n')
        source = self.write("source.md", (
            "[one](target.md#repeat)\n[two](target.md#repeat-1)\n"
            "[entity](target.md#Case%26Value)\n[named](target.md#Named)\n"
            "[html](target.html#ID)\n[old](target.html#Old)\n"
        ))
        self.assertEqual(links.check_links(self.repository(source, target, html)), (3, []))
        for destination in ("target.md#repeat-2", "target.md#named", "target.html#id", "target.html#no-generated-id"):
            with self.subTest(destination=destination):
                self.write(source, f"[link]({destination})\n")
                self.assert_rejected(self.repository(source, target, html), source, 1, "does not match")


class ExclusionTests(LinkFixtureCase):
    def test_code_frontmatter_comments_and_literal_templates_are_ignored(self):
        source = self.write("source.md", (
            '---\nexample: "[fake](missing-yaml.md)"\n---\n'
            "```md\n[fake](missing-fence.md)\n```\n\n"
            "    [fake](missing-indent.md)\n\n"
            "`[fake](missing-inline.md)`\n\n"
            '<!-- <a href="missing-comment.md"> -->\n\n'
            "`docs/<feature_slug>_plan.md`\n[undefined reference]\n"
        ))
        self.assertEqual(links.check_links(self.repository(source)), (1, []))
        self.write(source, (self.root / source).read_text() + "\n[real](missing.md)\n")
        self.assert_rejected(self.repository(source), source, 17, "missing or outside")

    def test_hidden_html_contents_are_ignored_but_element_src_is_checked(self):
        for extension in ("md", "html"):
            for tag in ("pre", "code", "script", "style", "textarea"):
                with self.subTest(extension=extension, tag=tag):
                    source = self.write(f"source.{extension}", (
                        f'<{tag}>\n<a id="Hidden" href="missing.bin">fake</a>\n'
                        f'[fake](missing.md)\n</{tag}>\n'
                    ))
                    self.assertEqual(links.check_links(self.repository(source)), (1, []))
                    self.write(source, (self.root / source).read_text() + '\n<a href="#Hidden">link</a>\n')
                    self.assert_rejected(self.repository(source), source, 6, "does not match")
        source = self.write("script.html", '<script src="missing.js"></script>\n')
        self.assert_rejected(self.repository(source), source, 1, "missing or outside")

    def test_templates_used_as_actual_links_are_checked(self):
        for extension, content in (
            ("md", "[template](docs/%3Cfeature_slug%3E_plan.md)\n"),
            ("html", '<a href="docs/&lt;feature_slug&gt;_plan.md">template</a>\n'),
        ):
            with self.subTest(extension=extension):
                source = self.write(f"source.{extension}", content)
                self.assert_rejected(self.repository(source), source, 1, "missing or outside")

    def test_external_schemes_and_protocol_relative_urls_make_no_network_calls(self):
        destinations = (
            "https://example.invalid/missing#absent", "HTTP://example.invalid/",
            "mailto:nobody@example.invalid", "data:image/png;base64,AAAA",
            "vscode://example.invalid/missing", "custom+app.1:missing",
            "//example.invalid/missing", "javascript:void(0)",
        )
        source = self.write("source.md", "\n".join(f'<a href="{d}">link</a>' for d in destinations)
                            + '\n<https://example.invalid/autolink>\n')
        with patch.object(socket, "create_connection", side_effect=AssertionError("network forbidden")) as connect:
            with patch.object(socket, "getaddrinfo", side_effect=AssertionError("network forbidden")) as resolve:
                self.assertEqual(links.check_links(self.repository(source)), (1, []))
        connect.assert_not_called()
        resolve.assert_not_called()


class LinkFailureTests(LinkFixtureCase):
    def test_malformed_urls_fail_with_sanitized_source_lines(self):
        cases = (
            ("private-marker%GG.bin?query=private-query", "invalid percent escape"),
            ("private-marker.bin#bad%GG", "invalid percent escape"),
            ("private-marker%FF.bin", "UTF-8 URL encoding"),
            ("private-marker.bin#%FF", "UTF-8 URL encoding"),
            ("private-marker%00.bin", "control character"),
            ("private-marker.bin#%01", "control character"),
            ("private-marker%5Cfile.bin", "backslash"),
            ("private-marker\x01.bin", "control character"),
        )
        for destination, message in cases:
            with self.subTest(destination=destination):
                source = self.write("source.html", f'\n<a href="{destination}">private-body</a>\n')
                self.assert_rejected(self.repository(source), source, 2, message)
                status, output = self.invoke_main(self.repository(source))
                self.assertEqual(status, 1)
                self.assertIn("source.html:2:", output)
                for private in ("private-marker", "private-query", "private-body"):
                    self.assertNotIn(private, output)

    def test_base_and_unsupported_fragment_targets_fail(self):
        target = self.write("target.md", "# Heading\n")
        asset = self.write("assets/image.svg", '<svg id="shape"/>\n')
        cases = (
            ('<base href="private-marker/">', "base URLs are unsupported"),
            ('<a href="assets/image.svg#shape">link</a>', "unsupported fragment target"),
            ('<a href="assets/#section">link</a>', "unsupported fragment target"),
            ('<a href="target.md#L3-L5">link</a>', "source-line fragment"),
            ('<a href="target.md#:~:text=private-marker">link</a>', "text-selection"),
        )
        for content, message in cases:
            with self.subTest(content=content):
                source = self.write("source.html", content + "\n")
                self.assert_rejected(self.repository(source, target, asset), source, 1, message)

    def test_empty_document_selection_fails(self):
        asset = self.write("asset.bin", b"\xff")
        status, output = self.invoke_main(self.repository(asset))
        self.assertEqual(status, 1)
        self.assertIn("required Markdown/HTML inventory is empty", output)
        self.assertIn("links: checked 0 file(s); 1 error(s)", output)

    def test_failed_source_reads_count_attempts_and_continue(self):
        for failure in ("missing", "invalid_utf8", "unreadable"):
            with self.subTest(failure=failure):
                bad = "bad.md"
                (self.root / bad).unlink(missing_ok=True)
                if failure != "missing":
                    self.write(bad, b"\xff" if failure == "invalid_utf8" else "private-body\n")
                source = self.write("source.md", "[fragment](bad.md#heading)\n[other](missing.bin)\n")
                repository = self.repository(bad, source)
                original = repository.read_text

                def read(name):
                    if name == bad and failure == "unreadable":
                        raise common.InventoryError(f"{bad}: cannot read input (PermissionError)")
                    return original(name)

                with patch.object(repository, "read_text", side_effect=read):
                    count, errors = links.check_links(repository)
                self.assertEqual(count, 2)
                self.assertEqual(len(errors), 3, errors)
                self.assertEqual(errors[0].path, bad)
                self.assertEqual([(e.path, e.line) for e in errors[1:]], [(source, 1), (source, 2)])
                if failure != "missing":
                    self.assertIn("fragment target could not be parsed", errors[1].message)
                self.assertIn("missing or outside", errors[2].message)
                self.assertNotIn("private-body", "\n".join(map(str, errors)))

    def test_parser_failure_prevents_fragment_acceptance_and_continues(self):
        bad = self.write("bad.md", "# Heading\n")
        source = self.write("source.md", "[link](bad.md#heading)\n[other](missing.bin)\n")
        original = links.parse_document

        def parse(path, text, parser):
            if path == bad:
                raise ValueError("private-parser-detail")
            return original(path, text, parser)

        with patch.object(links, "parse_document", side_effect=parse):
            count, errors = links.check_links(self.repository(bad, source))
        self.assertEqual(count, 2)
        self.assertEqual(len(errors), 3, errors)
        self.assertIn("cannot parse link document (ValueError)", errors[0].message)
        self.assertIn("fragment target could not be parsed", errors[1].message)
        self.assertIn("missing or outside", errors[2].message)
        self.assertNotIn("private-parser-detail", "\n".join(map(str, errors)))

    def test_dependency_inventory_and_internal_failures_exit_nonzero(self):
        source = self.write("source.md", "# Heading\n")
        with patch.object(links, "MarkdownIt", None):
            status, output = self.invoke_main(self.repository(source))
        self.assertEqual(status, 1)
        self.assertIn("markdown-it-py is missing", output)
        self.assertIn("links: checked 0 file(s); 1 error(s)", output)
        output = StringIO()
        with patch.object(links, "Repository", side_effect=common.InventoryError("inventory unavailable")):
            with redirect_stdout(output):
                self.assertEqual(links.main(), 1)
        self.assertIn("repository: inventory unavailable", output.getvalue())
        with patch.object(links, "check_links", side_effect=RuntimeError("private-internal-detail")):
            status, output = self.invoke_main(self.repository(source))
        self.assertEqual(status, 1)
        self.assertIn("internal link error (RuntimeError)", output)
        self.assertNotIn("private-internal-detail", output)


class LinkCommandTests(LinkFixtureCase):
    def test_cli_success_failure_and_no_repository_writes(self):
        self.git("init", "--quiet")
        source = self.write("source.md", "[link](target.md#heading)\n")
        target = self.write("target.md", "# Heading\n")
        plan = self.write("docs/plans/fixture_plan.md", "- [ ] Fixture step\n")
        backlog = self.write("docs/backlog.md", "- [ ] Fixture feature\n")
        for name in ("common.py", "check_links.py"):
            destination = self.root / "scripts/ci" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SCRIPT_DIRECTORY / name, destination)
        self.git("add", "--", source, target, plan, backlog)
        index_before = self.git("ls-files", "--stage")
        cwd = self.root / "unrelated"
        cwd.mkdir()
        for valid in (True, False):
            with self.subTest(valid=valid):
                if not valid:
                    self.write(source, "\n[link](private-marker.md?private-query#absent)\n")
                before = {p: (self.root / p).read_bytes() for p in (source, target, plan, backlog)}
                result = subprocess.run(
                    [sys.executable, "-B", str(self.root / "scripts/ci/check_links.py")],
                    cwd=cwd, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0 if valid else 1)
                self.assertIn(f"links: checked 4 file(s); {0 if valid else 1} error(s)", result.stdout)
                self.assertEqual(result.stderr, "")
                if not valid:
                    self.assertIn("source.md:2: local target is missing or outside", result.stdout)
                    self.assertNotIn("private-marker", result.stdout)
                    self.assertNotIn("private-query", result.stdout)
                self.assertEqual(self.git("ls-files", "--stage"), index_before)
                self.assertEqual({p: (self.root / p).read_bytes() for p in before}, before)


if __name__ == "__main__":
    unittest.main()
