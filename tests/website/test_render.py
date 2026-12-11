"""Rendering tests from approved requirements and TEST mode A.

Expectations: plan Content and routing / Security concerns / Content-rendering
testing row, plus the brief's source ownership and working-link criteria.
"""

from html import escape
from html.parser import HTMLParser
import unittest

from test_build import BuildFixtureCase, website_build
from test_content import HOME


BEGINNER_README = (
    "# Fixture documentation\n\n"
    "## Install Turtle in your project\n\n"
    "```text\n{prompt}\n```\n\n"
    "### Upgrade an existing installation\n\nUpgrade-only fixture guidance.\n\n"
    "### Check your installation\n\nCheck the fixture.\n\n"
    "## Set up your project foundation\n\nSet up the fixture foundation.\n\n"
    "## Choose your workflow\n\nChoose a fixture workflow.\n"
)
BEGINNER_SETUP = [
    {"section": "install-turtle-in-your-project", "stop_before": "upgrade-an-existing-installation"},
    {"section": "check-your-installation"},
    {"section": "set-up-your-project-foundation"},
]


class Elements(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.codes = []
        self.code = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))
        if tag == "code":
            self.code = []

    def handle_data(self, text):
        if self.code is not None:
            self.code.append(text)

    def handle_endtag(self, tag):
        if tag == "code" and self.code is not None:
            self.codes.append("".join(self.code))
            self.code = None


class RenderTests(BuildFixtureCase):
    def assert_rejected_without_writes(self, **kwargs):
        self.complete_shell()
        super().assert_rejected_without_writes(**kwargs)

    def render(self, text, pages=None, release="working_tree", **extra):
        self.write(self.source / "README.md", text)
        self.map_pages([HOME] if pages is None else pages, **extra)
        content = website_build.Content(self.source)
        parser = website_build.MarkdownIt("commonmark", {"html": True}).enable("table")
        renderer = website_build.Renderer(content, parser, release)
        return {page["route"]: renderer.render(page) for page in content.pages}

    def test_heading_ids_preserve_unicode_duplicates_and_explicit_anchors(self):
        html = self.render(
            '<span id="repeat"></span>\n\n# Repeat\n\n## Repeat\n\n'
            '# Café `$go` ![Turtle](https://example.com/turtle.png)\n\n# !!!\n\n'
            '[first](#repeat-1) [second](#repeat-2) [unicode](#caf%C3%A9-go-turtle)\n'
        )["/"]
        elements = Elements(html).elements
        identifiers = [attrs["id"] for _, attrs in elements if "id" in attrs]
        self.assertEqual(identifiers, ["repeat", "repeat-1", "repeat-2", "café-go-turtle", "section"])
        self.assertEqual([attrs["href"] for tag, attrs in elements if tag == "a"],
                         ["/#repeat-1", "/#repeat-2", "/#caf%C3%A9-go-turtle"])

    def test_section_keeps_full_source_ids_reference_definitions_and_nested_content(self):
        self.write(self.source / "docs/guides/target.md", "# Destination\n")
        text = (
            '# Introduction\n\nEXCLUDED_INTRO\n\n## Repeat\n\nEXCLUDED_FIRST\n\n'
            '## Repeat\n\nSelected [link][target].\n\n### Child\n\nNested.\n\n'
            '> ## Quoted\n> Quote remains.\n\n'
            '```text\n$prompt <example>\n```\n\n# End\n\nEXCLUDED_END\n\n'
            '[target]: docs/guides/target.md#destination\n'
        )
        html = self.render(text, pages=[
            dict(HOME, route="/selected/", section="repeat-1"),
            {"source": "docs/guides/target.md", "route": "/target/", "title": "Target"},
        ])["/selected/"]
        self.assertIn('<h2 id="repeat-1">Repeat</h2>', html)
        self.assertIn('<h3 id="child">Child</h3>', html)
        self.assertIn("Quote remains.", html)
        self.assertIn('href="/target/#destination"', html)
        self.assertIn("$prompt <example>\n", Elements(html).codes)
        for omitted in ("EXCLUDED_INTRO", "EXCLUDED_FIRST", "EXCLUDED_END"):
            self.assertNotIn(omitted, html)

    def test_invalid_selectors_and_split_html_sections_fail_before_output(self):
        cases = (
            ("# Public\n", "missing"),
            ("> # Quoted\n", "quoted"),
            ("# Intro\n\n<details>\n\n## Selected\n\nBody.\n\n</details>\n", "selected"),
        )
        for text, section in cases:
            with self.subTest(section=section, text=text):
                self.write(self.source / "README.md", text)
                self.map_pages([dict(HOME, section=section)])
                self.assert_rejected_without_writes()

    def test_invalid_article_heading_selections_fail_before_output(self):
        source = "docs/guides/example.md"
        self.write(self.source / source, (
            "# Guide\n\nReading introduction.\n\n## Top level\n\n"
            "### Subheading\n\nBody.\n\n> ## Quoted heading\n"
        ))
        for identifier in ("missing", "guide", "subheading", "quoted-heading"):
            with self.subTest(identifier=identifier):
                self.map_pages([HOME, {
                    "source": source, "route": "/guides/example/", "title": "Guide",
                    "article_sections": ["top-level", identifier],
                }])
                self.assert_rejected_without_writes(
                    expected=f"{source}: article section {identifier} must match a top-level h2")

    def test_prompts_and_code_are_preserved_and_never_executed(self):
        marker = self.root / "example_executed"
        prompt = f'from pathlib import Path\nPath({str(marker)!r}).touch()\n$tool <tag> & "quote"\n---\n'
        html = self.render(
            '# Prompts\n\n```python\n' + prompt + '```\n\n'
            '    <script>inert()</script>\n\nInline `$tool --flag=<value>`.\n'
        )["/"]
        self.assertEqual(Elements(html).codes,
                         [prompt, "<script>inert()</script>\n", "$tool --flag=<value>"])
        self.assertFalse(marker.exists())
        self.assertNotIn("<script>", html)

    def beginner_guide_pages(self):
        pages = [HOME]
        for path in ("existing", "new"):
            source = f"docs/guides/getting_started_{path}.md"
            self.write(self.source / source, (
                f"# {path.title()} project\n\n"
                "## Prepare your project\n\nPrepare the fixture.\n\n"
                "## Start your first workflow\n\nStart the fixture workflow.\n"
            ))
            pages.append({"source": source, "route": f"/getting_started/{path}/", "title": path.title(),
                          "readme_setup_before": "start-your-first-workflow"})
        return pages

    def test_beginner_guides_use_the_current_readme_prompt_and_exclude_upgrade(self):
        pages = self.beginner_guide_pages()
        for prompt in ("$install <project> & confirm\n  Keep this indentation.",
                       "$install --updated <project>\n\n  Keep the blank line."):
            html = self.render(BEGINNER_README.format(prompt=prompt), pages=pages, readme_setup=BEGINNER_SETUP)
            self.assertIn("Upgrade-only fixture guidance.", html["/"])
            for page in pages[1:]:
                route = page["route"]
                with self.subTest(route=route, prompt=prompt):
                    self.assertEqual(Elements(html[route]).codes, [prompt + "\n"])
                    self.assertNotIn("Upgrade-only fixture guidance.", html[route])

    def test_invalid_beginner_setup_selectors_fail_before_writes(self):
        pages = self.beginner_guide_pages()
        install, *remaining = BEGINNER_SETUP
        cases = (
            ("missing README heading", pages, [dict(install, section="missing-setup"), *remaining],
             "README.md: setup section missing-setup is missing"),
            ("boundary beyond installation", pages, [dict(install, stop_before="choose-your-workflow"), *remaining],
             "README.md: setup boundary choose-your-workflow must follow install-turtle-in-your-project within its range"),
            ("missing insertion heading", [*pages[:-1], dict(pages[-1], readme_setup_before="missing-workflow")],
             BEGINNER_SETUP, "docs/guides/getting_started_new.md: README setup insertion heading missing-workflow is missing"),
        )
        for name, case_pages, selectors, diagnostic in cases:
            with self.subTest(name=name):
                self.write(self.source / "README.md", BEGINNER_README.format(prompt="$install"))
                self.map_pages(case_pages, readme_setup=selectors)
                self.assert_rejected_without_writes(expected=diagnostic)

    def test_tables_and_balanced_safe_html_keep_content_and_rewrite_links(self):
        self.write(self.source / "docs/guides/target.md", "# Target\n")
        html = self.render(
            '| Name | Link |\n| --- | --- |\n| Table | [read](docs/guides/target.md#target) |\n\n'
            '<details open><summary>More</summary>\n'
            '<p align="center"><a href="docs/guides/target.md#target" title="A &amp; B">Read</a></p>\n'
            '</details>\n', pages=[HOME,
                {"source": "docs/guides/target.md", "route": "/guide/", "title": "Guide"}],
        )["/"]
        elements = Elements(html).elements
        self.assertIn(("table", {}), elements)
        self.assertIn(("td", {}), elements)
        self.assertIn(("details", {"open": None}), elements)
        self.assertIn(("p", {"align": "center"}), elements)
        self.assertEqual([attrs["href"] for tag, attrs in elements if tag == "a"],
                         ["/guide/#target", "/guide/#target"])
        self.assertIn(("a", {"href": "/guide/#target", "title": "A & B"}), elements)

    def test_unsafe_html_attributes_urls_and_invalid_anchors_are_rejected(self):
        cases = (
            '<script>alert(1)</script>', '<style>body{display:none}</style>',
            '<iframe src="https://example.com"></iframe>', '<!-- comment -->',
            '<!DOCTYPE html>', '<?instruction?>', '<span onclick="run()">Text</span>',
            '<span id="one" id="two">Text</span>', '<span id="has space">Text</span>',
            '<span id="same"></span><a name="same"></a>', '<div><span></div></span>',
            '<details>Unclosed', '<img src="https://example.com/p.png">',
            '<img src="https://example.com/p.png" alt="x" width="0">',
            '<a href="javascript:alert(1)">Bad</a>', '<a href="//example.com">Bad</a>',
            '<a href="https://user:password@example.com">Bad</a>',
            '<img src="mailto:person@example.com" alt="Bad">',
        )
        for text in cases:
            with self.subTest(text=text):
                self.write(self.source / "README.md", text + "\n")
                self.assert_rejected_without_writes()

    def test_exact_placeholders_are_literal_but_modified_forms_are_rejected(self):
        literals = ("<paste FULL output here>", "<paste tests from TEST mode A here>")
        html = self.render("\n\n".join(literals) + "\n")["/"]
        for literal in literals:
            self.assertIn(escape(literal, quote=False), html)
            self.assertNotIn(literal, html)
        self.assertNotIn("paste", [tag for tag, _ in Elements(html).elements])
        for text in ('<paste FULL output here id="ghost">', '<paste tests from TEST mode A here onclick="run()">',
                     '<paste FULL output here/>', '<paste something else>'):
            with self.subTest(text=text):
                self.write(self.source / "README.md", text + "\n")
                self.assert_rejected_without_writes()

    def test_image_alt_children_are_text_not_elements_anchors_or_references(self):
        image = ('![<span id="ghost">Label</span> [description](docs/plans/private.md)]'
                 '(https://example.com/image.png)')
        html = self.render("# Example\n\n" + image + "\n")["/"]
        elements = Elements(html).elements
        self.assertFalse(any(tag == "span" or "href" in attrs or attrs.get("id") == "ghost"
                             for tag, attrs in elements))
        attrs = next(attrs for tag, attrs in elements if tag == "img")
        self.assertEqual(attrs["alt"], '<span id="ghost">Label</span> description')
        self.assertEqual(attrs["src"], "https://example.com/image.png")
        self.write(self.source / "README.md", "# Example\n\n" + image + "\n\n[Jump](#ghost)\n")
        self.assert_rejected_without_writes()
        real = self.render(image + '\n\n<span id="ghost">Target</span>\n\n[Jump](#ghost)\n')["/"]
        self.assertEqual(sum(attrs.get("id") == "ghost" for _, attrs in Elements(real).elements), 1)
        self.assertIn('href="/#ghost"', real)
        self.write(self.source / "README.md", '![Label](//example.com/image.png)\n')
        self.assert_rejected_without_writes()

    def test_source_relative_root_encoded_and_section_links_choose_real_routes(self):
        self.write(self.source / "docs/guides/target.md", '# Café\n\n## Selected\n\nBody.\n')
        self.write(self.source / "docs/guides/caller.md",
                   '[relative](target.md#caf%C3%A9) [root](/README.md#home)\n')
        pages = [HOME,
                 {"source": "docs/guides/caller.md", "route": "/caller/", "title": "Caller"},
                 {"source": "docs/guides/target.md", "route": "/whole/", "title": "Whole"},
                 {"source": "docs/guides/target.md", "route": "/selected/", "title": "Section",
                  "section": "selected"}]
        result = self.render('# Home\n\n[section](docs/guides/target.md#selected)\n', pages)
        self.assertIn('href="/whole/#selected"', result["/"])
        self.assertIn('href="/whole/#caf%C3%A9"', result["/caller/"])
        self.assertIn('href="/#home"', result["/caller/"])
        # Without a whole-document page, only anchors inside the selection resolve.
        selected_only = [HOME, pages[-1]]
        result = self.render('[section](docs/guides/target.md#selected)\n', selected_only)
        self.assertIn('href="/selected/#selected"', result["/"])
        for url in ('docs/guides/target.md', 'docs/guides/target.md#caf%C3%A9'):
            with self.subTest(url=url):
                self.write(self.source / "README.md", f'[outside]({url})\n')
                self.assert_rejected_without_writes()

    def test_mapped_assets_and_intentional_external_evidence_are_rewritten(self):
        self.write(self.source / "assets/logo.png", b"raster fixture")
        assets = [{"source": "assets/logo.png", "route": "/assets/public.png"}]
        for release, revision in (("v2.3.0", "v2.3.0"), ("working_tree", "main")):
            with self.subTest(release=release):
                html = self.render(
                    '![Logo](assets/logo.png)\n\n<img src="assets/logo.png" alt="Logo" width="12">\n\n'
                    '[license](LICENSE) [evidence](docs/features/example.md#decision)\n\n'
                    '[workflow](.github/workflows/repository_ci.yml)\n\n'
                    '[external](https://example.com/docs?q=1#heading) [mail](mailto:reader@example.com)\n',
                    release=release, assets=assets,
                    external_sources=["LICENSE", "docs/features/example.md",
                                      ".github/workflows/repository_ci.yml"],
                )["/"]
                elements = Elements(html).elements
                self.assertEqual([attrs["src"] for tag, attrs in elements if tag == "img"],
                                 ["/assets/public.png", "/assets/public.png"])
                hrefs = [attrs["href"] for tag, attrs in elements if tag == "a"]
                base = f"https://github.com/heriberto-codes/turtle_ai/blob/{revision}/"
                self.assertEqual(hrefs, [base + "LICENSE", base + "docs/features/example.md#decision",
                                         base + ".github/workflows/repository_ci.yml",
                                         "https://example.com/docs?q=1#heading", "mailto:reader@example.com"])

    def test_invalid_local_references_fail_before_any_page_is_written(self):
        self.write(self.source / "docs/guides/target.md", "# Target\n")
        self.write(self.source / "assets/logo.png", b"raster fixture")
        self.map_pages([HOME, {"source": "docs/guides/target.md", "route": "/target/", "title": "Target"}],
                       assets=[{"source": "assets/logo.png", "route": "/assets/logo.png"}])
        for url in ('/docs/guides/missing.md', '/docs/guides/target.md#missing',
                    '/docs/guides/target.md?query=1', '/docs/guides/%GG.md',
                    '/docs/guides/%FF.md', '../../../outside.md',
                    '%2e%2e/%2e%2e/%2e%2e/outside.md',
                    '/docs/guides/%5ctarget.md', '/docs/guides/%00target.md',
                    '/assets/logo.png#fragment', '/docs/plans/private.md', '/LICENSE',
                    '/.github/workflows/repository_ci.yml'):
            with self.subTest(url=url):
                if url == "/LICENSE":
                    # The shell must declare LICENSE evidence. Retain the
                    # undeclared-evidence rejection at the narrow renderer
                    # boundary where absence of that declaration is valid.
                    self.write(self.source / "docs/guides/target.md", '<a href="/LICENSE">Invalid</a>\n')
                    with self.assertRaisesRegex(website_build.BuildError, "unresolved public reference"):
                        self.render("# Home\n", pages=[HOME, {
                            "source": "docs/guides/target.md", "route": "/target/", "title": "Target"}])
                    self.assertFalse(self.output.exists())
                    continue
                # The later page fails, proving earlier valid pages aren't written.
                self.write(self.source / "README.md", "# Valid first page\n")
                self.write(self.source / "docs/guides/target.md", f'<a href="{url}">Invalid</a>\n')
                self.assert_rejected_without_writes()


if __name__ == "__main__":
    unittest.main()
