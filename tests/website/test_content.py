"""Public-input and skill-reference tests from the approved plan and TEST mode A.

Requirements: plan Content and routing / Security concerns, and brief public
content and skill-reference criteria.
Invalid maps, content and symlinks exist only inside temporary fixtures.
"""

import json
import unittest

from test_build import BuildFixtureCase, REPOSITORY, SKILL_REFERENCE_MAP, website_build


HOME = {"source": "README.md", "route": "/", "title": "Home"}


class ContentTests(BuildFixtureCase):
    def test_explicit_public_sources_and_distinct_sections_are_admitted(self):
        names = (
            "README.md", "docs/guides/example.md", "docs/system/example.md",
            ".agents/skills/turtle-example/SKILL.md",
            ".agents/skills/turtle-example/references/example.md", "docs/releases/v2_3_0.md",
        )
        pages = []
        for index, name in enumerate(names):
            text = "# One\n\n## Two\n\nPublic body.\n"
            if name.startswith("docs/releases/"):
                text = "# Release\n\nStatus: **Released**\n\nPublic body.\n"
            self.write(self.source / name, text)
            pages.append({"source": name, "route": f"/page_{index}/", "title": "Public"})
        pages.extend([dict(HOME, route="/one/", section="one"),
                      dict(HOME, route="/two/", section="two")])
        self.map_pages(pages)
        self.map_skill_references({"turtle-example": "two"})
        content = website_build.Content(self.source)
        self.assertEqual(set(content.sources), set(names))
        # Admission remains narrow; the integration build separately opts in
        # to the required shared shell and a whole README overview.
        pages[0]["route"] = "/"
        self.map_pages(pages)
        self.complete_shell()
        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)
        self.assertEqual({p.relative_to(self.output).as_posix()
                          for p in self.output.rglob("*") if p.is_file()}, self.expected_manifest())

    def test_frontmatter_is_hidden_without_interpreting_yaml_or_changing_body(self):
        metadata = "---\nunsafe: !!python/object/apply:unknown []\n---\n"
        body = "# Body\n\n```text\n---\n$example <literal>\n---\n```\n"
        self.write(self.source / "README.md", metadata + body)
        content = website_build.Content(self.source)
        self.assertEqual(content.sources["README.md"], "\n\n\n" + body)
        self.complete_shell()
        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)
        output = (self.output / "guides/overview/index.html").read_text(encoding="utf-8")
        self.assertNotIn("python/object", output)
        self.assertIn("$example &lt;literal&gt;", output)

    def test_unclosed_initial_frontmatter_is_rejected_without_writes(self):
        self.write(self.source / "README.md", "---\nname: missing delimiter\n# Body\n")
        self.assert_rejected_without_writes()

    def test_extended_map_schema_and_duplicate_selections_fail_closed(self):
        invalid = [
            {"unexpected": True}, {"pages": [dict(HOME, extra="unknown")]},
            *[{"pages": [dict(HOME, section=value)]} for value in (None, 1, "", " ")],
            {"pages": [dict(HOME, section="one"), dict(HOME, route="/other/", section="one")]},
            *[{"pages": [dict(HOME, article_sections=value)]}
              for value in ("one", [], ["one", "one"], ["one", " "])],
            {"pages": [dict(HOME, article_sections=["one"], section="one")]},
            {"pages": [dict(HOME, article_sections=["one"], readme_setup_before="one")]},
            {"assets": {}}, {"assets": [None]},
            {"assets": [{"source": "assets/logo.png"}]},
            {"external_sources": "LICENSE"}, {"external_sources": [None]},
            {"external_sources": ["LICENSE", "LICENSE"]},
        ]
        for extra in invalid:
            with self.subTest(extra=extra):
                self.write(self.source / "website/content_map.json", json.dumps({
                    "schema_version": 1, "pages": [HOME], **extra,
                }))
                self.assert_rejected_without_writes()

    def test_only_the_initial_released_header_admits_release_notes(self):
        name = "docs/releases/v1_0_0.md"
        self.map_pages([{"source": name, "route": "/release/", "title": "Release"}])
        for text in (
            "# Release\n\nStatus: **Unreleased**\n\n",
            "# Release\n\nDraft.\n\nStatus: **Released**\n\n",
            "# Release\n\n```text\nStatus: **Released**\n```\n",
            "# Release\n\nStatus: **Released** extra\n\n",
        ):
            with self.subTest(text=text):
                self.write(self.source / name, text)
                self.assert_rejected_without_writes()
        self.write(self.source / name, "# Release\n\nStatus: **Released**\n\nPublished notes.\n")
        self.assertIn(name, website_build.Content(self.source).sources)
        self.map_pages([HOME, {"source": name, "route": "/release/", "title": "Release"}])
        self.complete_shell()
        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)

    def test_assets_require_explicit_canonical_raster_paths_and_unique_routes(self):
        asset = {"source": "assets/logo.png", "route": "/assets/logo.png"}
        self.write(self.source / asset["source"], b"raster fixture")
        self.write(self.source / "assets/other.png", b"other raster fixture")
        invalid = [
            [dict(asset, source=name)] for name in (
                "assets/missing.png", "assets/logo.svg", "README.md", "../logo.png",
                "assets/./logo.png", "assets//logo.png",
            )
        ] + [
            [dict(asset, route=route)] for route in (
                "/assets/logo.svg", "/logo.png", "/assets/../logo.png", "/assets//logo.png",
            )
        ] + [[asset, asset], [asset, dict(asset, source="assets/other.png")],
             [asset, dict(asset, route="/assets/other.png")], [dict(asset, extra="unknown")]]
        for assets in invalid:
            with self.subTest(assets=assets):
                self.map_pages([HOME], assets=assets)
                self.assert_rejected_without_writes()
        self.map_pages([HOME], assets=[asset])
        self.assertEqual(website_build.Content(self.source).assets,
                         {"assets/logo.png": "/assets/logo.png"})

    def test_asset_symlinks_and_symlinked_parents_are_rejected(self):
        self.write(self.source / "actual/logo.png", b"raster fixture")
        for parent_link in (False, True):
            with self.subTest(parent_link=parent_link):
                name = "assets/linked/logo.png" if parent_link else "assets/logo.png"
                link = self.source / ("assets/linked" if parent_link else name)
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(self.source / ("actual" if parent_link else "actual/logo.png"),
                                target_is_directory=parent_link)
                self.map_pages([HOME], assets=[{"source": name, "route": "/assets/logo.png"}])
                self.assert_rejected_without_writes()

    def test_repository_evidence_cannot_admit_private_or_arbitrary_paths(self):
        for name in ("docs/plans/private.md", "docs/briefs/private.md", "docs/design/private.md",
                     ".env", "docs/guides/example.md", "../LICENSE", "docs/features/../private.md",
                     ".github/workflows/other.yml", ".github/workflows/repository_ci.yaml",
                     ".github/config.yml"):
            with self.subTest(name=name):
                self.map_pages([HOME], external_sources=[name])
                self.assert_rejected_without_writes()
        # Declared evidence need not be present: it is never read or copied.
        self.map_pages([HOME], external_sources=["LICENSE", "architecture.md", "repo_map.md",
                                                "docs/features/example.md",
                                                ".github/workflows/repository_ci.yml"])
        content = website_build.Content(self.source)
        self.assertIn(".github/workflows/repository_ci.yml", content.external_sources)
        self.assertEqual(set(content.sources), {"README.md"})
        self.assertFalse((self.source / ".github/workflows/repository_ci.yml").exists())
        self.complete_shell()
        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)
        self.assertEqual({p.relative_to(self.output).as_posix()
                          for p in self.output.rglob("*") if p.is_file()}, self.expected_manifest())
        self.assertFalse(any(p.suffix in {".yml", ".yaml"} for p in self.output.rglob("*")))

    def test_repository_ci_workflow_cannot_be_rendered_as_page_or_asset(self):
        workflow = ".github/workflows/repository_ci.yml"
        self.write(self.source / workflow, "name: WORKFLOW_FIXTURE_CANARY\n")
        for role in ("page", "asset"):
            with self.subTest(role=role):
                if role == "page":
                    self.map_pages([HOME, {"source": workflow, "route": "/workflow/",
                                           "title": "Workflow"}], external_sources=[workflow])
                else:
                    self.map_pages([HOME], external_sources=[workflow],
                                   assets=[{"source": workflow, "route": "/assets/workflow.png"}])
                self.assert_rejected_without_writes()


class SkillReferenceTests(BuildFixtureCase):
    def test_mapped_skills_have_complete_source_backed_references(self):
        mapping = json.loads((REPOSITORY / "website/content_map.json").read_text())
        skills = {page["source"].split("/")[2] for page in mapping["pages"]
                  if page["source"].startswith(".agents/skills/")
                  and page["source"].endswith("/SKILL.md") and "section" not in page}
        content = website_build.Content(REPOSITORY)
        parser = website_build.MarkdownIt("commonmark", {"html": True}).enable("table")
        renderer = website_build.Renderer(content, parser, "working_tree")
        references = renderer.skill_references
        self.assertTrue(skills)
        self.assertEqual(set(references), skills)
        for name, reference in references.items():
            with self.subTest(skill=name):
                for field in ("purpose", "example_context", "outputs", "handoff"):
                    self.assertTrue(renderer.render_tokens(*reference[field]).strip(), field)
                self.assertEqual(reference["example_prompt"].split()[0], "$" + name)

        self.assertEqual(
            references["turtle-design-audit"]["example_prompt"],
            "$turtle-design-audit Audit the existing contact form on my portfolio for keyboard accessibility.\n"
            "Use feature_slug: contact_form. Inspect the contact page and its frontend files.",
        )
        for name in ("turtle-engineer-security", "turtle-engineer-performance"):
            with self.subTest(handoff=name):
                source, tokens = references[name]["handoff"]
                self.assertEqual(source, "docs/guides/planning_workflow.md")
                handoff = renderer.render_tokens(source, tokens)
                instruction = "Address findings through the appropriate workflow before finalizing."
                next_gate = "$turtle-engineer-backlog-update"
                self.assertIn(instruction, handoff)
                self.assertIn(next_gate, handoff)
                self.assertLess(handoff.index(instruction), handoff.index(next_gate))

    def test_missing_or_incomplete_skill_reference_map_fails_before_output(self):
        self.complete_shell()
        path = self.source / SKILL_REFERENCE_MAP
        original = path.read_text()
        name = "turtle-engineer-execute"
        path.unlink()
        self.assert_rejected_without_writes(expected=f"{SKILL_REFERENCE_MAP}: required for mapped skill contracts")

        for case in ("missing skill", "unknown skill", "missing output"):
            with self.subTest(case=case):
                mapping = json.loads(original)
                skills = mapping["skills"]
                if case == "missing skill":
                    del skills[name]
                    expected = f"missing skills ['{name}']"
                elif case == "unknown skill":
                    skills["turtle-extra"] = skills[name]
                    expected = "missing skills []; unknown skills ['turtle-extra']"
                else:
                    del skills[name]["outputs"]
                    expected = f"{name} requires exactly purpose, example_context, outputs, handoff"
                self.assert_rejected_map(path, mapping, expected)

    def test_renamed_skill_heading_requires_a_selector_update(self):
        self.complete_shell()
        name = "turtle-engineer-execute"
        source = f".agents/skills/{name}/SKILL.md"
        path = self.source / source
        self.write(path, "# Renamed\n\nRead the [workflow](../../../docs/system/workflow.md#implementation-loop).\n")
        self.assert_rejected_without_writes(
            expected=f"{SKILL_REFERENCE_MAP}: {name}.purpose: {source} has no heading execute"
        )

        self.map_skill_references({name: "renamed"})
        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)
        page = (self.output / "skills" / name / "index.html").read_text()
        self.assertIn('id="renamed"', page)
        self.assertIn('href="/guides/workflow/#implementation-loop"', page)

    def test_invalid_skill_reference_selectors_fail_before_output(self):
        self.complete_shell()
        path = self.source / SKILL_REFERENCE_MAP
        original = path.read_text()
        name = "turtle-engineer-execute"
        invocation = "$" + name
        first_line = f"{invocation} Start the example."
        self.write(self.source / "docs/guides/unmapped.md", "# Guidance\n\nUnmapped source body.\n")
        self.write(self.source / f".agents/skills/{name}/SKILL.md",
                   f"# Execute\n\n```text\n{first_line}\nFirst body.\n```\n\n"
                   f"```text\n{first_line}\nSecond body.\n```\n")
        for field, selector, diagnostic in (
            ("handoff", {"source": "docs/guides/unmapped.md", "section": "guidance"},
             "must select a mapped whole public source"),
            ("example_prompt", {"section": "execute", "first_line": f"{invocation} Absent example."},
             "must match one distinct source prompt"),
            ("example_prompt", {"section": "execute", "first_line": first_line},
             "must match one distinct source prompt"),
        ):
            with self.subTest(field=field, selector=selector):
                mapping = json.loads(original)
                mapping["skills"][name][field] = selector
                self.assert_rejected_map(path, mapping, f"{name}.{field} {diagnostic}")

    def assert_rejected_map(self, path, mapping, expected):
        self.write(path, json.dumps(mapping))
        self.assert_rejected_without_writes(expected=f"{SKILL_REFERENCE_MAP}: {expected}")


if __name__ == "__main__":
    unittest.main()
