"""Catalog regressions from the approved CI plan and TEST mode A.

Fixtures model the current installation contract, not production parser output.
All malformed documents and Git/index mutations stay in temporary repositories.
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
    import check_catalog as catalog
finally:
    sys.path.pop(0)


EXAMPLE = ".agents/skills/turtle-example/SKILL.md"
CONTROLLER = ".agents/skills/turtle-design-next/SKILL.md"
SITE_QA = ".agents/skills/turtle-site-qa/SKILL.md"
DEPLOY = ".agents/skills/turtle-deploy/SKILL.md"
SUPPORT = ".agents/skills/turtle-example/references/detail.md"
WORKFLOW = "docs/system/workflow.md"
SYSTEM_FILES = ("workflow.md", "design-workflow.md", "state.md", "rules.md")


class CatalogFixtureCase(FixtureCase):
    def setUp(self):
        super().setUp()
        install_files = (
            ".agents/skills/ docs/system/ docs/licenses/turtle-ai-LICENSE.txt\n"
            "workflow.md design-workflow.md state.md rules.md\n"
        )
        self.documents = {
            "README.md": (
                "# Fixture\n\n## What's Included\n- 3 skills\n\n"
                "Older illustration: 27 skills from v1.0.0.\n\n"
                "## Install Turtle in Your Project\n4 skills from v2.3.0.\n\n"
                "### Option A: Ask Codex to Install Turtle\n```text\n"
                "Copy 4 skills from v2.3.0 and the source `LICENSE` to destination.\n"
                "Copy four system documents.\n" + install_files + "```\n\n"
                "### Option B: Install Manually\n"
                "Copy 4 skills from v2.3.0 and the source `LICENSE` to destination.\n"
                "Copy four files from docs/system/.\n" + install_files +
                "[source](https://github.com/heriberto-codes/turtle_ai/tree/v2.3.0)\n"
                "[release](https://github.com/heriberto-codes/turtle_ai/releases/tag/v2.3.0)\n"
                "```sh\ngit clone --branch v2.3.0 --single-branch "
                "https://github.com/heriberto-codes/turtle_ai.git\n```\n\n"
                "### Check Your Installation\nv2.3.0\n```text\n" + install_files +
                "turtle-example/SKILL.md\nother 3 skill folders\n```\n\n"
                "## Upgrade an Existing Installation\n27 skills from v1.0.0.\n\n"
                "## Skill Catalog\n3 skills\n\n"
                "| Category | Skills |\n| --- | --- |\n"
                "| Foundation | `turtle-example` |\n"
                "| Design | `turtle-design-next` |\n"
                "| Standalone QA | `turtle-site-qa` |\n\n"
                "### Invocation examples\n| Command | Meaning |\n| --- | --- |\n"
                "| `$turtle-example` | Invoke the example |\n"
            ),
            "architecture.md": (
                "# Architecture\n\n## Architectural Layers\n3 skills\n\n"
                "## Repository Structure\n```text\n3 skills\n```\n\n"
                "## Workflow Components\n| Phase | Skills |\n| --- | --- |\n"
                "| Foundation | `turtle-example` |\n"
                "| Design | `turtle-design-next` |\n"
                "| Standalone QA | `turtle-site-qa` |\n"
            ),
            "repo_map.md": (
                "# Map\n\n## Top-Level\n3 skills\n\n## Skill Contracts\n"
                f"- `{EXAMPLE}`\n- `{CONTROLLER}`\n- `{SITE_QA}`\n"
            ),
            "LICENSE": "Fixture license\n",
            WORKFLOW: (
                "# Workflow\n\n## Foundation\n| Role | Skills |\n| --- | --- |\n"
                "| Foundation | `turtle-example` |\n\n## Discovery\n\n"
                "## Optional Design\nUse `$turtle-design-next` to coordinate.\n\n"
                "## Planning\n\n## Implementation Loop\n\n## Hardening\n\n"
                "## Finalization\n\n## Standalone QA\n| Role | Skills |\n| --- | --- |\n"
                "| Browser QA | `$turtle-site-qa` |\n\n"
                "## Standalone Deployment\n\n"
                "## Recommended Project Structure\n```text\n"
                "turtle-example/\nturtle-design-next/\nturtle-site-qa/\n```\n"
            ),
            EXAMPLE: (
                "---\nname: turtle-example\ndescription: Example\n---\n"
                "[detail](references/detail.md)\n"
            ),
            CONTROLLER: "---\nname: turtle-design-next\ndescription: Controller\n---\n",
            SITE_QA: "---\nname: turtle-site-qa\ndescription: Browser QA\n---\n",
            SUPPORT: "# Detail\n",
        }
        for name in SYSTEM_FILES[1:]:
            self.documents[f"docs/system/{name}"] = f"# {name}\n"

    def fixture(self, changes=None, *, omit=()):
        documents = self.documents | (changes or {})
        for path, content in documents.items():
            self.write(path, content)
        return self.repository(*(path for path in documents if path not in omit))

    def invoke_main(self, repository):
        output = StringIO()
        with patch.object(catalog, "Repository", return_value=repository):
            with redirect_stdout(output):
                status = catalog.main()
        return status, output.getvalue()

    def assert_diagnostic(self, errors, path, message, *, line=None):
        matches = [error for error in errors if error.path == path and message in error.message]
        self.assertTrue(matches, errors)
        if line is not None:
            self.assertTrue(any(error.line == line for error in matches), matches)


class CatalogRosterTests(CatalogFixtureCase):
    def test_valid_distribution_and_historical_claims(self):
        repository = self.fixture({"docs/releases/old.md": "27 skills from v0.1.0.\n"})
        self.assertEqual(catalog.check_catalog(repository), (12, []))
        readme = self.documents["README.md"].replace("27 skills from v1.0.0", "99 skills from v0.0.1")
        self.assertEqual(catalog.check_catalog(self.fixture({"README.md": readme})), (12, []))

    def test_each_roster_rejects_missing_extra_and_duplicate_entries(self):
        targets = (
            ("README.md", "`turtle-example`", "Skill Catalog"),
            ("architecture.md", "`turtle-example`", "Workflow Components"),
            ("repo_map.md", f"- `{EXAMPLE}`", "Skill Contracts"),
            (WORKFLOW, "`turtle-example`", "workflow phase roles"),
            (WORKFLOW, "turtle-example/\n", "Recommended Project Structure"),
        )
        for path, declaration, label in targets:
            for kind in ("missing", "extra", "duplicate"):
                with self.subTest(path=path, roster=label, kind=kind):
                    replacement = {
                        "missing": "",
                        "extra": declaration.replace("turtle-example", "turtle-unlisted"),
                        "duplicate": declaration + ("\n" if path == "repo_map.md" else " ") + declaration,
                    }[kind]
                    # A tree roster needs one directory entry on each line.
                    if label == "Recommended Project Structure" and kind == "duplicate":
                        replacement = declaration * 2
                    original = self.documents[path]
                    changed = original.replace(declaration, replacement, 1)
                    _, errors = catalog.check_catalog(self.fixture({path: changed}))
                    self.assert_diagnostic(errors, path, f"{kind} skill in {label}")

    def test_workflow_controller_prose_is_a_required_role(self):
        changed = self.documents[WORKFLOW].replace("Use `$turtle-design-next`", "Controller omitted")
        _, errors = catalog.check_catalog(self.fixture({WORKFLOW: changed}))
        self.assert_diagnostic(errors, WORKFLOW, "missing skill in workflow phase roles: turtle-design-next")

    def test_deployment_role_requires_a_workflow_table_entry(self):
        heading = "## Standalone Deployment\n"
        role = "| Skill | Purpose |\n| --- | --- |\n| `$turtle-deploy` | Preview a first deployment |\n"
        workflow = self.documents[WORKFLOW].replace("turtle-site-qa/\n", "turtle-site-qa/\nturtle-deploy/\n")
        row = "| Standalone Deployment | `turtle-deploy` |\n"
        readme = self.documents["README.md"].replace("3 skills\n", "4 skills\n")
        changes = {
            DEPLOY: "---\nname: turtle-deploy\ndescription: Deployment preview\n---\n",
            "README.md": readme.replace("\n### Invocation examples", row + "\n### Invocation examples"),
            "architecture.md": self.documents["architecture.md"].replace("3 skills", "4 skills") + row,
            "repo_map.md": self.documents["repo_map.md"].replace("3 skills", "4 skills") + f"- `{DEPLOY}`\n",
            WORKFLOW: workflow.replace(heading, heading + "\n" + role),
        }
        self.assertEqual(catalog.check_catalog(self.fixture(changes)), (13, []))

        changes[WORKFLOW] = workflow.replace(heading, heading + "\nUse `$turtle-deploy` to preview.\n")
        _, errors = catalog.check_catalog(self.fixture(changes))
        self.assert_diagnostic(errors, WORKFLOW, "missing skill in workflow phase roles: turtle-deploy")

    def test_source_removal_and_missing_definition_are_detected(self):
        _, errors = catalog.check_catalog(self.fixture(omit=(CONTROLLER,)))
        self.assert_diagnostic(errors, "README.md", "extra skill in Skill Catalog: turtle-design-next")
        count, errors = catalog.check_catalog(self.fixture(omit=(EXAMPLE,)))
        self.assertEqual(count, 12)
        self.assert_diagnostic(errors, EXAMPLE, "absent from the inventory")

    def test_readme_table_context_excludes_examples_labels_prose_and_code(self):
        original = self.documents["README.md"]
        noise = (
            "| Command | Meaning |\n| --- | --- |\n| `$turtle-example` | Example |\n\n"
            "A prose mention of `turtle-example`.\n\n"
            "```md\n| Category | Skills |\n| --- | --- |\n"
            "| Fake | `turtle-unlisted` |\n```\n\n"
        )
        changed = original.replace("3 skills\n\n| Category", "3 skills\n\n" + noise + "| Category")
        changed = changed.replace("| Foundation | `turtle-example` |", "| `turtle-example` | `$turtle-example` |")
        self.assertEqual(catalog.check_catalog(self.fixture({"README.md": changed})), (12, []))
        changed = changed.replace("| `turtle-example` | `$turtle-example` |", "| `turtle-example` | omitted |")
        _, errors = catalog.check_catalog(self.fixture({"README.md": changed}))
        self.assert_diagnostic(errors, "README.md", "missing skill in Skill Catalog: turtle-example")

    def test_required_sections_cannot_be_missing_duplicate_or_fenced(self):
        for path, title in (("README.md", "Skill Catalog"),
                            ("architecture.md", "Workflow Components"),
                            ("repo_map.md", "Skill Contracts"),
                            (WORKFLOW, "Foundation"),
                            (WORKFLOW, "Standalone QA"),
                            (WORKFLOW, "Standalone Deployment")):
            for replacement in (f"## Renamed {title}", f"```md\n## {title}\n```", f"## {title}\n\n## {title}"):
                with self.subTest(path=path, replacement=replacement):
                    changed = self.documents[path].replace(f"## {title}", replacement, 1)
                    _, errors = catalog.check_catalog(self.fixture({path: changed}))
                    self.assert_diagnostic(errors, path, f"expected one current '{title}' section")


class CatalogInstallationTests(CatalogFixtureCase):
    def test_source_license_name_with_sentence_punctuation_is_valid(self):
        # The distribution contract requires naming LICENSE; ordinary sentence
        # punctuation does not turn that filename into a different target.
        original = self.documents["README.md"]
        cases = (
            ("bare", "LICENSE"),
            ("inline_code", "`LICENSE`"),
            ("period_before_space", "LICENSE. Next sentence."),
            ("period_before_newline", "LICENSE."),
            ("formatted_period", "`LICENSE`."),
            ("closing_delimiter", "(LICENSE.)"),
            ("section_end", "LICENSE."),
        )
        for title in ("Option A: Ask Codex to Install Turtle", "Option B: Install Manually"):
            start = original.index(f"### {title}")
            end = original.index("\n### ", start + 1)
            body = original[start:end]
            for label, wording in cases:
                with self.subTest(option=title, case=label):
                    changed_body = body.replace("source `LICENSE` to destination.", f"source {wording}", 1)
                    if label == "section_end":
                        # Place the sole source claim last, without a trailing
                        # blank line, to exercise the end of the selected body.
                        changed_body = body.replace("source `LICENSE` to destination.", "source file to destination.", 1)
                        changed_body = changed_body.rstrip() + "\n\nCopy source LICENSE."
                    changed = original[:start] + changed_body + original[end:]
                    self.assertEqual(catalog.check_catalog(self.fixture({"README.md": changed})), (12, []))

    def test_source_license_requires_complete_filename(self):
        original = self.documents["README.md"]
        for title in ("Option A: Ask Codex to Install Turtle", "Option B: Install Manually"):
            start = original.index(f"### {title}")
            end = original.index("\n### ", start + 1)
            body = original[start:end]
            line = original[:start].count("\n") + 2
            for name in ("LICENSE.md", "LICENSE.txt", "LICENSE-extra", "MYLICENSE",
                         "OTHER-LICENSE", "turtle-ai-LICENSE.txt"):
                with self.subTest(option=title, filename=name):
                    changed_body = body.replace("source `LICENSE`", f"source `{name}`", 1)
                    changed = original[:start] + changed_body + original[end:]
                    self.assertEqual(catalog.check_catalog(self.fixture({"README.md": changed})), (
                        12, [common.Diagnostic("README.md", f"{title} must copy the source LICENSE", line)],
                    ))

    def test_current_skill_counts_and_pictured_remainder(self):
        claims = (
            ("README.md", "- 3 skills", "What's Included"),
            ("README.md", "## Skill Catalog\n3 skills", "Skill Catalog"),
            ("architecture.md", "## Architectural Layers\n3 skills", "Architectural Layers"),
            ("architecture.md", "3 skills\n```", "Repository Structure"),
            ("repo_map.md", "## Top-Level\n3 skills", "Top-Level"),
        )
        for path, claim, label in claims:
            for replacement, message in ((claim.replace("3 skills", "4 skills"), f"{label} skill count must be 3"),
                                         (claim.replace("3 skills", "several skills"), f"missing current skill count in {label}")):
                with self.subTest(path=path, label=label, replacement=replacement):
                    changed = self.documents[path].replace(claim, replacement, 1)
                    _, errors = catalog.check_catalog(self.fixture({path: changed}))
                    self.assert_diagnostic(errors, path, message)
        original = self.documents["README.md"]
        published_claim = "4 skills from v2.3.0."
        invalid_total = "Install Turtle in Your Project must declare one positive published skill count"
        installation_claims = (
            (published_claim, "5 skills from v2.3.0.",
             "Option A: Ask Codex to Install Turtle skill count must be 5"),
            (published_claim, "several skills from v2.3.0.", invalid_total),
            (published_claim, "-4 skills from v2.3.0.", invalid_total),
            (published_claim, "2.4 skills from v2.3.0.", invalid_total),
            (published_claim, "0 skills from v2.3.0.", invalid_total),
            (published_claim, "4 skills and 5 skills from v2.3.0.", invalid_total),
            ("Copy 4 skills", "Copy 3 skills", "Option A: Ask Codex to Install Turtle skill count must be 4"),
            ("Copy 4 skills", "Copy several skills", "missing current skill count in Option A: Ask Codex to Install Turtle"),
            ("other 3 skill folders", "other 2 skill folders", "Check Your Installation skill count must be 3"),
        )
        for claim, replacement, message in installation_claims:
            with self.subTest(claim=claim, replacement=replacement):
                changed = original.replace(claim, replacement, 1)
                _, errors = catalog.check_catalog(self.fixture({"README.md": changed}))
                self.assert_diagnostic(errors, "README.md", message)

    def test_system_counts_words_digits_formatting_and_compounds(self):
        original = self.documents["README.md"]
        claim = "Copy four files from docs/system/."
        line = original.splitlines().index(claim) + 1
        valid = ("four", "4", "FOUR", "**four**", "`four`")
        invalid = ("three", "3", "THREE", "**three**", "`three`", "twenty-four", "one hundred and four", "four hundred")
        for count in (*valid, *invalid):
            with self.subTest(count=count):
                changed = original.replace(claim, f"Copy {count} files from docs/system/.")
                attempted, errors = catalog.check_catalog(self.fixture({"README.md": changed}))
                self.assertEqual(attempted, 12)
                if count in valid:
                    self.assertEqual(errors, [])
                else:
                    self.assertEqual(len(errors), 1, errors)
                    self.assert_diagnostic(errors, "README.md", "system-document count must be four", line=line)

    def test_source_versions_missing_or_inconsistent_fail_in_each_current_section(self):
        original = self.documents["README.md"]
        bodies = (
            "4 skills from v2.3.0.",
            "Copy 4 skills from v2.3.0 and the source `LICENSE` to destination.",
            "### Option B: Install Manually",
            "### Check Your Installation\nv2.3.0",
        )
        for marker in bodies:
            for mode in ("missing", "mismatch"):
                with self.subTest(marker=marker, mode=mode):
                    start = original.index(marker)
                    end = original.find("\n### ", start + 1)
                    if end < 0:
                        end = original.index("\n## Upgrade", start)
                    # Start at the actual section boundary for the first two.
                    body = original[start:end]
                    replacement = body.replace("v2.3.0", "unversioned" if mode == "missing" else "v9.9.9")
                    changed = original[:start] + replacement + original[end:]
                    _, errors = catalog.check_catalog(self.fixture({"README.md": changed}))
                    self.assert_diagnostic(errors, "README.md", "missing source version" if mode == "missing" else "source versions must agree")

    def test_manual_source_mechanisms_and_installation_material_are_required(self):
        original = self.documents["README.md"]
        start = original.index("### Option B: Install Manually")
        end = original.index("### Check Your Installation")
        manual = original[start:end]
        requirements = (
            ("/tree/v2.3.0", "/tree/unversioned", "manual installation needs"),
            ("/releases/tag/v2.3.0", "/releases/unversioned", "manual installation needs"),
            ("git clone --branch", "git clone --wrong-flag", "manual installation needs"),
            *((name, "omitted-document", f"must include system document {name}") for name in SYSTEM_FILES),
            *((name, "omitted-path", f"must include {name}") for name in
              (".agents/skills/", "docs/system/", "docs/licenses/", "turtle-ai-LICENSE.txt")),
            ("source `LICENSE`", "source omitted", "must copy the source LICENSE"),
            ("Copy 4 skills", "Copy 3 skills", "Option B: Install Manually skill count must be 4"),
        )
        for old, new, message in requirements:
            with self.subTest(old=old):
                changed = original[:start] + manual.replace(old, new) + original[end:]
                _, errors = catalog.check_catalog(self.fixture({"README.md": changed}))
                self.assert_diagnostic(errors, "README.md", message)


class CatalogDistributionTests(CatalogFixtureCase):
    def test_required_file_failures_continue_and_count_distinct_attempts(self):
        paths = (EXAMPLE, "LICENSE", *(f"docs/system/{name}" for name in SYSTEM_FILES))
        for path in paths:
            for failure in ("unselected", "missing", "empty", "invalid_utf8", "unreadable"):
                with self.subTest(path=path, failure=failure):
                    repository = self.fixture(omit=(path,) if failure == "unselected" else ())
                    if failure == "missing":
                        (self.root / path).unlink()
                    elif failure in {"empty", "invalid_utf8"}:
                        self.write(path, " \n" if failure == "empty" else b"\xffprivate-body")
                    # Independently invalid current claim proves checking continues.
                    self.write("repo_map.md", self.documents["repo_map.md"].replace("3 skills", "4 skills"))
                    original_read = repository.read_text

                    def read(name):
                        if name == path and failure == "unreadable":
                            raise common.InventoryError(f"{name}: cannot read input (PermissionError)")
                        return original_read(name)

                    with patch.object(repository, "read_text", side_effect=read):
                        count, errors = catalog.check_catalog(repository)
                    self.assertEqual(count, 12)
                    self.assertTrue(any(error.path == path for error in errors), errors)
                    self.assert_diagnostic(errors, "repo_map.md", "Top-Level skill count must be 3")
                    self.assertNotIn("private-body", "\n".join(map(str, errors)))

    def test_empty_skill_inventory_is_not_a_pass(self):
        repository = self.fixture(omit=(EXAMPLE, CONTROLLER, SITE_QA, SUPPORT))
        _, errors = catalog.check_catalog(repository)
        self.assert_diagnostic(errors, ".agents/skills", "required Turtle skill inventory is empty")

    def test_supporting_references_and_nontext_targets(self):
        binary = ".agents/skills/turtle-example/assets/image.bin"
        html = ".agents/skills/turtle-design-next/detail.html"
        changes = {
            EXAMPLE: self.documents[EXAMPLE] + (
                "[repeat](references/detail.md)\n"
                "[cross](../turtle-design-next/detail.html)\n"
                "![binary](assets/image.bin)\n[dir](references/)\n"
            ),
            SUPPORT: '<a href="../../turtle-design-next/detail.html">cross</a>\n',
            html: '<a href="../turtle-example/references/detail.md">back</a>\n',
            binary: b"\xff\x00\xfe",
        }
        self.assertEqual(catalog.check_catalog(self.fixture(changes)), (13, []))
        for target in ("references/private-marker.md", "references/detail.md/", "references/detail.md%2F"):
            with self.subTest(target=target):
                source = self.documents[EXAMPLE] + f"\n[private-body]({target})\n"
                line = len(source.splitlines())
                _, errors = catalog.check_catalog(self.fixture({EXAMPLE: source}))
                self.assert_diagnostic(errors, EXAMPLE, "supporting-reference target must exist", line=line)
                self.assertNotIn("private-marker", "\n".join(map(str, errors)))
        for failure in ("unselected", "missing", "unreadable"):
            with self.subTest(failure=failure):
                repository = self.fixture(omit=(SUPPORT,) if failure == "unselected" else ())
                if failure == "missing":
                    (self.root / SUPPORT).unlink()
                original_read = repository.read_text

                def read(name):
                    if failure == "unreadable" and name == SUPPORT:
                        raise common.InventoryError(f"{name}: cannot read input (PermissionError)")
                    return original_read(name)

                with patch.object(repository, "read_text", side_effect=read):
                    _, errors = catalog.check_catalog(repository)
                if failure == "unreadable":
                    self.assert_diagnostic(errors, SUPPORT, "cannot read input")
                else:
                    self.assert_diagnostic(errors, EXAMPLE, "supporting-reference target must exist", line=5)

    def test_external_links_and_code_examples_are_ignored_without_network(self):
        source = self.documents[EXAMPLE] + (
            "\n[remote](https://example.invalid/missing)\n"
            "[remote](//example.invalid/missing)\n"
            "`[fake](references/missing.md)`\n\n"
            "```md\n[fake](references/missing.md)\n```\n"
        )
        with patch.object(socket, "create_connection", side_effect=AssertionError("network forbidden")) as connect:
            with patch.object(socket, "getaddrinfo", side_effect=AssertionError("network forbidden")) as resolve:
                self.assertEqual(catalog.check_catalog(self.fixture({EXAMPLE: source})), (12, []))
        connect.assert_not_called()
        resolve.assert_not_called()


class CatalogCommandTests(CatalogFixtureCase):
    def test_dependency_inventory_and_internal_errors_exit_nonzero(self):
        repository = self.fixture()
        with patch.object(catalog, "MarkdownIt", None):
            status, output = self.invoke_main(repository)
        self.assertEqual(status, 1)
        self.assertIn("markdown-it-py is missing", output)
        self.assertIn("catalog: checked 0 file(s); 1 error(s)", output)
        for exception in (common.InventoryError("inventory unavailable"), RuntimeError("private-internal-detail")):
            output = StringIO()
            with patch.object(catalog, "Repository", side_effect=exception):
                with redirect_stdout(output):
                    self.assertEqual(catalog.main(), 1)
            expected = "inventory unavailable" if isinstance(exception, common.InventoryError) else "internal catalog error (RuntimeError)"
            self.assertIn(expected, output.getvalue())
            self.assertNotIn("private-internal-detail", output.getvalue())
        with patch.object(catalog, "check_catalog", side_effect=RuntimeError("private-parser-detail")):
            status, output = self.invoke_main(repository)
        self.assertEqual(status, 1)
        self.assertIn("internal catalog error (RuntimeError)", output)
        self.assertNotIn("private-parser-detail", output)

    def test_cli_uses_selected_working_tree_and_preserves_files_and_index(self):
        repository = self.fixture()
        self.git("init", "--quiet")
        plan = self.write("docs/plans/fixture_plan.md", "- [ ] Fixture step\n")
        backlog = self.write("docs/backlog.md", "- [ ] Fixture feature\n")
        self.write(".agents/skills/turtle-unselected/SKILL.md", b"\xffprivate-unselected")
        for name in ("common.py", "check_links.py", "check_catalog.py"):
            destination = self.root / "scripts/ci" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SCRIPT_DIRECTORY / name, destination)
        self.git("add", "--", *repository.files, plan, backlog)
        index_before = self.git("ls-files", "--stage")
        cwd = self.root / "unrelated"
        cwd.mkdir()
        for valid in (True, False):
            with self.subTest(valid=valid):
                if not valid:
                    changed = self.documents["README.md"].replace("Copy four files", "Copy three files")
                    self.write("README.md", changed)
                before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*")
                          if p.is_file() and ".git" not in p.relative_to(self.root).parts}
                result = subprocess.run(
                    [sys.executable, "-B", str(self.root / "scripts/ci/check_catalog.py")],
                    cwd=cwd, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, 0 if valid else 1, result.stdout + result.stderr)
                self.assertIn(f"catalog: checked 12 file(s); {0 if valid else 1} error(s)", result.stdout)
                self.assertEqual(result.stderr, "")
                if not valid:
                    line = changed.splitlines().index("Copy three files from docs/system/.") + 1
                    self.assertIn(f"README.md:{line}: installation system-document count must be four", result.stdout)
                self.assertNotIn("private-unselected", result.stdout)
                self.assertEqual(self.git("ls-files", "--stage"), index_before)
                after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*")
                         if p.is_file() and ".git" not in p.relative_to(self.root).parts}
                self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
