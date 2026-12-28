"""Preview-builder regressions selected in TEST mode A, including the landing.

Expectations: the active plan's deterministic build, Content and routing,
Build checks, and Security concerns; the approved brief's public boundary.
All malformed inputs and build outputs stay in temporary fixtures.
Run: python -B -m unittest discover -s tests/website -p 'test_*.py'
"""

from contextlib import redirect_stdout
from io import StringIO
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlsplit
from unittest.mock import patch


REPOSITORY = Path(__file__).resolve().parents[2]
SCRIPT = REPOSITORY / "scripts/website/build.py"
CHECK_SCRIPT = SCRIPT.with_name("check_site.py")
SKILL_REFERENCE_MAP = "website/skill_reference_map.json"
INTRO_VIDEO_POSTER = "assets/turtle_ai_youtube_thumbnail.jpg"
INTRO_VIDEO_SCRIPT = "static/home_video.js"
sys.path.insert(0, str(SCRIPT.parent))
try:
    import build as website_build
finally:
    sys.path.pop(0)


class ShellElements(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.links = []
        self.topic_links = []
        self.in_topic_navigation = False
        self.link = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag == "nav":
            self.in_topic_navigation = attrs.get("aria-label") == "Documentation topics"
        if tag == "a":
            self.link = (attrs, [])

    def handle_data(self, text):
        if self.link is not None:
            self.link[1].append(text)

    def handle_endtag(self, tag):
        if tag == "a" and self.link is not None:
            link = (self.link[0], "".join(self.link[1]))
            self.links.append(link)
            if self.in_topic_navigation:
                self.topic_links.append(link)
            self.link = None
        if tag == "nav":
            self.in_topic_navigation = False


class BuildFixtureCase(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.make_source("source")
        self.boundary = self.root / "output_root"
        self.output = self.boundary / "preview"

    def write(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)

    def make_source(self, name):
        source = self.root / name
        relative = "website/templates/base.html"
        self.write(source / relative, (REPOSITORY / relative).read_bytes())
        self.map_pages([{"source": "README.md", "route": "/", "title": "Home"}], source)
        self.write(source / "README.md", "# Fixture documentation\n\nA **small** preview.\n")
        return source

    def map_pages(self, pages, source=None, **extra):
        source = source or self.source
        self.write(source / "website/content_map.json", json.dumps({
            "schema_version": 1, "pages": pages, **extra,
        }))
        path = source / SKILL_REFERENCE_MAP
        if path.exists():
            # Dropping shell pages also drops their reference entries.
            whole_sources = {page["source"] for page in pages if "section" not in page}
            references = json.loads(path.read_text())
            references["skills"] = {
                name: selectors for name, selectors in references["skills"].items()
                if f".agents/skills/{name}/SKILL.md" in whole_sources
            }
            self.write(path, json.dumps(references))

    def map_skill_references(self, sections, source=None):
        path = (source or self.source) / SKILL_REFERENCE_MAP
        mapping = json.loads(path.read_text()) if path.exists() else {"schema_version": 1, "skills": {}}
        for name, section in sections.items():
            mapping["skills"][name] = dict.fromkeys(("purpose", "example_context", "outputs", "handoff"), section)
        self.write(path, json.dumps(mapping))

    def complete_shell(self, source=None):
        """Opt in to a small composed landing; Content/Renderer stay narrow."""
        source = source or self.source
        mapping_path = source / "website/content_map.json"
        mapping = json.loads(mapping_path.read_text())
        # The approved introduction owns /; preserve complete README examples
        # on a reading route rather than force them into the composed hero.
        for page in mapping["pages"]:
            if page["source"] == "README.md" and "section" not in page and page["route"] == "/":
                page["route"] = "/guides/overview/"
        stages = ("execute", "verify", "checkpoint", "test", "debug", "plan-step-update")
        skill_sections = {}
        for stage in stages:
            skill = f"turtle-engineer-{stage}"
            name = f".agents/skills/{skill}/SKILL.md"
            if not any(page["source"] == name for page in mapping["pages"]):
                mapping["pages"].append({"source": name, "route": f"/skills/{skill}/",
                                         "title": stage})
                self.write(source / name, f"# {stage}\n\nFixture skill.\n")
                skill_sections[skill] = stage
        if skill_sections:
            self.map_skill_references(skill_sections, source)
        support = (
            ("docs/system/workflow.md", "/guides/workflow/", "Workflow"),
            ("docs/system/design-workflow.md", "/guides/design/", "Design"),
            ("docs/guides/planning_workflow.md", "/guides/engineering/", "Engineering"),
            ("docs/releases/v2_3_0.md", "/releases/v2_3_0/", "Release"),
        )
        for name, route, title in support:
            if not any(page["source"] == name for page in mapping["pages"]):
                mapping["pages"].append({"source": name, "route": route, "title": title})
                text = f"# {title}\n\n"
                if name.startswith("docs/releases/"):
                    text += "Status: **Released**\n\n"
                if name == "docs/system/workflow.md":
                    text += ("## Implementation loop\n\n"
                             "| Step | Skill | Gate Type | Purpose |\n"
                             "| --- | --- | --- | --- |\n"
                             + "".join(f"| {i} | `$turtle-engineer-{stage}` | Gate | {stage} purpose. |\n"
                                       for i, stage in enumerate(stages, 1)) + "\n")
                self.write(source / name, text + "Fixture body.\n")
        readme = source / "README.md"
        text = readme.read_text()
        if "Turtle AI is a collection of Codex" not in text:
            text += "\n\nTurtle AI is a collection of Codex skills for a fixture project.\n"
        skills = [page["source"].split("/")[2] for page in mapping["pages"]
                  if page["source"].startswith(".agents/skills/")
                  and page["source"].endswith("/SKILL.md") and "section" not in page]
        sections = {
            "Install Turtle in your project": "Fixture installation.",
            "Why understanding is a gate": "Explain the result before continuing.",
            "Before you start": "Fixture prerequisites.",
            "Path A: Design workflow": "Fixture design summary.",
            "Path B: Engineering workflow": "Fixture engineering summary.",
            "Skill catalog": ("| Category | Skills |\n| --- | --- |\n| Engineering | "
                              + ", ".join(f"`{name}`" for name in skills) + " |"),
        }
        for heading, body in sections.items():
            if "## " + heading not in text:
                text += "\n\n## " + heading + "\n\n" + body + "\n"
        if "docs/releases/" not in text:
            text += "\n[Release notes](docs/releases/v2_3_0.md)\n"
        self.write(readme, text)
        intro = "docs/guides/introduction.md"
        if not any(page["route"] == "/" for page in mapping["pages"]):
            mapping["pages"].append({"source": intro, "route": "/", "title": "Landing"})
            self.write(source / intro, "# Small steps. Clear understanding.\n\nFixture introduction.\n\n"
                       "## One current documentation set\n\nOne current set; previews are unverified.\n")
        for name in ("home.html", "not_found.html"):
            relative = "website/templates/" + name
            self.write(source / relative, (REPOSITORY / relative).read_bytes())
        logo = "assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png"
        assets = mapping.setdefault("assets", [])
        if not any(asset["source"] == logo for asset in assets):
            assets.append({"source": logo, "route": "/" + logo})
            self.write(source / logo, (REPOSITORY / logo).read_bytes())
        external = mapping.setdefault("external_sources", [])
        if "LICENSE" not in external:
            external.append("LICENSE")
        for name in ("styles.css", "navigation.js", "search.js"):
            relative = "website/static/" + name
            self.write(source / relative, (REPOSITORY / relative).read_bytes())
        self.write(mapping_path, json.dumps(mapping))

    def expected_manifest(self, source=None):
        mapping = json.loads(((source or self.source) / "website/content_map.json").read_text())
        routes = {page["route"] for page in mapping["pages"]}
        files = {"static/styles.css", "static/navigation.js", "static/search.js",
                 "search_index.json", "404.html", "build_info.json"}
        if any(asset["source"] == INTRO_VIDEO_POSTER for asset in mapping.get("assets", [])):
            files.add(INTRO_VIDEO_SCRIPT)
        if "/getting_started/" in routes:
            files.add("static/setup.js")
        if mapping.get("copy_prompts"):
            files.add("static/copy.js")
        return ({(Path(route.strip("/")) / "index.html").as_posix() for route in routes}
                | {asset["route"].lstrip("/") for asset in mapping.get("assets", [])}
                | files)

    def arguments(self, source=None, output=None, boundary=None, release="v2.3.0",
                  source_commit=None, verified_release=False):
        arguments = [
            "--source-root", str(source or self.source), "--release", release,
            "--output-root", str(boundary or self.boundary),
            "--output", str(output or self.output),
        ]
        if source_commit is not None:
            arguments.extend(["--source-commit", source_commit])
        if verified_release:
            arguments.append("--verified-release")
        return arguments

    def run_checker(self, **kwargs):
        return subprocess.run(
            [sys.executable, "-B", str(CHECK_SCRIPT), *self.arguments(**kwargs)],
            cwd=self.root, capture_output=True, text=True,
        )

    def invoke(self, **kwargs):
        captured = StringIO()
        with patch.object(sys, "argv", [str(SCRIPT), *self.arguments(**kwargs)]):
            with redirect_stdout(captured):
                status = website_build.main()
        return status, captured.getvalue()

    def snapshot(self):
        return {
            path.relative_to(self.root).as_posix(): (
                ("link", str(path.readlink())) if path.is_symlink()
                else ("directory",) if path.is_dir()
                else ("file", path.read_bytes())
            )
            for path in self.root.rglob("*")
        }

    def assert_rejected_without_writes(self, expected=None, **kwargs):
        before = self.snapshot()
        status, diagnostic = self.invoke(**kwargs)
        self.assertEqual(status, 1, diagnostic)
        self.assertIn("website build:", diagnostic)
        self.assertNotIn("Traceback", diagnostic)
        if expected:
            self.assertIn(expected, diagnostic)
        else:
            # A missing environment/shell must never make a negative case pass.
            self.assertNotIn("install scripts/website/requirements.txt", diagnostic)
            self.assertNotIn("shared shell requires", diagnostic)
            self.assertNotIn("unresolved public reference to docs/system/", diagnostic)
            self.assertNotIn("landing route requires", diagnostic)
            self.assertNotIn("landing section selector", diagnostic)
            self.assertNotIn("landing summary requires", diagnostic)
            self.assertNotIn(SKILL_REFERENCE_MAP, diagnostic)
        self.assertEqual(self.snapshot(), before)


class BuildTests(BuildFixtureCase):
    def make_source(self, name):
        source = super().make_source(name)
        self.complete_shell(source)
        return source

    def assert_shell_destinations(self, source=None, workflow_guides="/guides/workflow/"):
        mapping = json.loads(((source or self.source) / "website/content_map.json").read_text())
        overview = next(page["route"] for page in mapping["pages"]
                        if page["source"] == "README.md" and "section" not in page)
        pages = {}
        for path in self.output.rglob("index.html"):
            relative = path.parent.relative_to(self.output).as_posix()
            route = "/" if relative == "." else "/" + relative + "/"
            pages[route] = ShellElements(path.read_text())
        for route, parsed in pages.items():
            with self.subTest(page=route):
                ids = [attrs["id"] for _, attrs in parsed.elements if "id" in attrs]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(sum(tag == "header" and attrs.get("class") == "site-header"
                                     for tag, attrs in parsed.elements), 1)
                for tag in ("main", "footer"):
                    self.assertEqual(sum(found == tag for found, _ in parsed.elements), 1)
                self.assertEqual(sum(tag == "aside" and attrs.get("id") == "site_navigation"
                                     for tag, attrs in parsed.elements), 1)
                self.assertEqual(sum(tag == "aside" for tag, _ in parsed.elements), 2 if route == "/" else 1)
                if route == "/":
                    self.assertIn(("aside", {"class": "home-step-card", "aria-labelledby": "step_title"}),
                                  parsed.elements)
                self.assertIn(("main", {"class": "reading-content", "id": "site_content", "tabindex": "-1"}),
                              parsed.elements)
                self.assertIn(("nav", {"class": "topic-links", "aria-label": "Documentation topics"}), parsed.elements)
                self.assertIn(("nav", {"class": "footer-groups", "aria-label": "Footer"}), parsed.elements)
                current = [(attrs, label) for attrs, label in parsed.topic_links if "aria-current" in attrs]
                self.assertEqual(len(current), 1)
                current_attrs, current_label = current[0]
                self.assertEqual(current_attrs["aria-current"], "page")
                if route in {"/", overview}:
                    self.assertEqual((current_label, current_attrs["href"]), ("Overview", "/"))
                elif route.startswith("/getting_started/"):
                    self.assertEqual((current_label, current_attrs["href"]), ("Get started", "/getting_started/"))
                elif route.startswith("/skills/"):
                    catalog = "/skills/" if "/skills/" in pages else overview + "#skill-catalog"
                    self.assertEqual((current_label, current_attrs["href"]), ("Skill catalog", catalog))
                elif route.startswith("/guides/"):
                    self.assertEqual((current_label, current_attrs["href"]), ("Workflow guides", workflow_guides))
                else:
                    expected = "/releases/" if route.startswith("/releases/") else "/"
                    self.assertTrue(current_attrs["href"].startswith(expected), current)
                credit = [(attrs, text) for attrs, text in parsed.links if attrs.get("class") == "footer-credit"]
                self.assertEqual(credit, [({"class": "footer-credit", "href": "https://heriberto.codes",
                                           "target": "_blank", "rel": "noopener noreferrer"},
                                          "© 2026 HROMAN CODES, LLC · Turtle AI")])
                self.assertEqual(sum(text == "Back to top ↑" and attrs["href"] == "#site_content"
                                     for attrs, text in parsed.links), 1)
                for attrs, _ in parsed.links:
                    url = urlsplit(attrs["href"])
                    if url.scheme or url.netloc:
                        continue
                    target = url.path or route
                    self.assertIn(target, pages, attrs)
                    if url.fragment:
                        target_ids = {a["id"] for _, a in pages[target].elements if "id" in a}
                        self.assertIn(unquote(url.fragment), target_ids, attrs)

    def assert_workflow_articles(self, mapping):
        for guide in ("design", "engineering"):
            route = f"/guides/{guide}/"
            with self.subTest(guide=guide):
                page = next(page for page in mapping["pages"] if page["route"] == route)
                source = (REPOSITORY / page["source"]).read_text(encoding="utf-8")
                html = (self.output / route.strip("/") / "index.html").read_text(encoding="utf-8")
                article = re.search(r'<article class="workflow-article">(.*?)</article>', html, re.S)
                self.assertIsNotNone(article, "Guide is missing its article")
                body = article.group(1)
                headings = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', body)
                self.assertEqual([anchor for anchor, _ in headings], page["article_sections"])
                for _, label in headings:
                    self.assertIn("## " + unescape(label), source.splitlines())
                contents = re.search(r'<nav aria-label="On this page">(.*?)</nav>', body, re.S)
                self.assertIsNotNone(contents, "Guide is missing its inline contents")
                self.assertEqual([(attrs["href"], label) for attrs, label in ShellElements(contents[1]).links],
                                 [("#" + anchor, unescape(label)) for anchor, label in headings])

                if guide == "engineering":
                    table = re.search(r"<table>\s*<caption>([^<]+)</caption>(.*?)</table>", body, re.S)
                    self.assertIsNotNone(table, "Implementation gate table needs a caption")
                    self.assertEqual(table[1], "Implementation loop for one plan step")
                    elements = ShellElements(table[2])
                    self.assertEqual([attrs.get("scope") for tag, attrs in elements.elements if tag == "th"],
                                     ["col"] * 3)
                    stages = ("execute", "verify", "checkpoint", "test", "plan-step-update")
                    self.assertEqual([label for _, label in elements.links],
                                     [f"$turtle-engineer-{stage}" for stage in stages])
                    self.assertEqual(sum(tag == "tr" for tag, _ in elements.elements), len(stages) + 1)

                    callouts = re.findall(r"<blockquote>(.*?)</blockquote>", body, re.S)
                    self.assertTrue(any(
                        "The engineer checkpoint asks at most three questions, one at a time" in callout
                        and 'href="/skills/turtle-engineer-checkpoint/"' in callout
                        for callout in callouts
                    ), "Engineering guide is missing its understanding gate callout")

    def assert_release_articles_and_history(self, mapping):
        def html_at(route):
            return (self.output / route.strip("/") / "index.html").read_text(encoding="utf-8")

        releases = {page["source"]: page["route"] for page in mapping["pages"]
                    if page["source"].startswith("docs/releases/") and "section" not in page}
        readme = (REPOSITORY / "README.md").read_text(encoding="utf-8")
        current_source = re.search(r"\]\((docs/releases/[^)]+\.md)\)", readme)[1]
        current_route = releases[current_source]
        history = sorted(releases, key=lambda source: tuple(
            map(int, Path(source).stem.removeprefix("v").split("_"))
        ), reverse=True)
        recorded = {}
        for source in history:
            route = releases[source]
            notes = (REPOSITORY / source).read_text(encoding="utf-8")
            published = re.search(r"Publication date: (\d{4}-\d{2}-\d{2})", notes)[1]
            summary = notes.split("## Summary\n\n", 1)[1].split("\n\n", 1)[0].replace("`", "")
            recorded[route] = (published, summary)

            with self.subTest(release=route):
                html = html_at(route)
                shell, main = html.split("<main ", 1)
                article = main.split('<article class="workflow-article">', 1)[1].split("</article>", 1)[0]
                self.assertIn("<strong>Unverified preview</strong><span>working_tree</span>", shell)
                self.assertIn("<span>Release notes · Documentation preview</span>", shell)
                contents = article.split('<nav aria-label="On this page">', 1)[1].split("</nav>", 1)[0]
                headings = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', article)
                self.assertEqual([unescape(label) for _, label in headings],
                                 re.findall(r"^## (.+)$", notes, re.M))
                self.assertEqual([(attrs["href"], text) for attrs, text in ShellElements(contents).links],
                                 [("#" + anchor, unescape(label)) for anchor, label in headings])
                header = article.split("</header>", 1)[0]
                if route == current_route:
                    self.assertIn("Current release notes", header)
                else:
                    self.assertIn("Historical release notes", header)
                    self.assertIn(current_route, [attrs["href"] for attrs, _ in ShellElements(header).links])

        for route in ("/", "/releases/"):
            with self.subTest(listing=route):
                html = html_at(route)
                card = html.split('<div class="home-release-card">', 1)[1].split("</div>", 1)[0]
                published, summary = recorded[current_route]
                self.assertIn(current_route, [attrs["href"] for attrs, _ in ShellElements(card).links])
                self.assertIn(summary, unescape(re.sub(r"<[^>]+>", "", card)))
                self.assertIn(f'<time datetime="{published}">{published}</time> (America/New_York)', card)
                listing = html.split('class="home-release-history release-history">', 1)[1].split("</ol>", 1)[0]
                parsed = ShellElements(listing)
                expected = [releases[source] for source in history]
                if route == "/":
                    expected = [note for note in expected if note != current_route][:3]
                self.assertEqual([attrs["href"] for attrs, _ in parsed.links], expected)
                self.assertEqual([attrs["datetime"] for tag, attrs in parsed.elements if tag == "time"],
                                 [recorded[note][0] for note in expected])
                for attrs, text in parsed.links:
                    self.assertIn(recorded[attrs["href"]][1], text)

        legacy = html_at(releases["docs/releases/v2_0_0.md"])
        breaking = legacy.split('aria-labelledby="breaking-changes">', 1)[1].split("</section>", 1)[0]
        table = breaking.split("<table>", 1)[1].split("</table>", 1)[0]
        self.assertIn("<caption>Breaking changes</caption>", table)
        self.assertEqual([attrs.get("scope") for tag, attrs in ShellElements(table).elements if tag == "th"],
                         ["col", "col"] + ["row"] * 10)
        self.assertIn("COMMIT now writes to Git.", breaking)

    def assert_catalog_and_skill_references(self, mapping):
        def page_html(route):
            return (self.output / route.strip("/") / "index.html").read_text(encoding="utf-8")

        skills = {Path(page["source"]).parent.name: page["route"] for page in mapping["pages"]
                  if page["source"].startswith(".agents/skills/") and page["source"].endswith("/SKILL.md")
                  and "section" not in page}
        readme = (REPOSITORY / "README.md").read_text(encoding="utf-8")
        roster = readme.split("## Skill Catalog\n", 1)[1].split("\n## ", 1)[0]
        categories = [(label.strip(), re.findall(r"`(turtle-[^`]+)`", names))
                      for label, names in re.findall(r"^\|([^|\n]+)\|([^|\n]+)\|$", roster, re.M)
                      if "`turtle-" in names]
        catalog = page_html("/skills/")
        groups = re.findall(r'<section class="catalog-group" id="([^"]+)"[^>]*>(.*?)</section>', catalog, re.S)
        self.assertEqual(len(groups), len(categories))
        jumps = catalog.split('aria-label="Skill categories"', 1)[1].split("</nav>", 1)[0]
        self.assertEqual([attrs["href"] for attrs, _ in ShellElements(jumps).links],
                         ["#" + anchor for anchor, _ in groups])
        self.assertCountEqual([name for _, names in categories for name in names], list(skills))
        for (_, group), (label, names) in zip(groups, categories):
            with self.subTest(category=label):
                self.assertIn(f"<h2>{label}</h2>", group)
                self.assertEqual([attrs["href"] for attrs, _ in ShellElements(group).links],
                                 [skills[name] for name in names])

        sections = ["When to use it", "Example prompt", "What you get", "What happens next", "Scope and source"]
        for name, route in skills.items():
            with self.subTest(skill=name):
                content = page_html(route)
                article = content.split('<article class="skill-reference"', 1)[1].split("</article>", 1)[0]
                breadcrumb = re.search(r'<nav\b[^>]*\saria-label="Breadcrumb"[^>]*>(.*?)</nav>', article, re.S)
                self.assertIsNotNone(breadcrumb, "Skill reference is missing its breadcrumb")
                self.assertEqual(
                    [(attrs.get("href"), label.strip()) for attrs, label in ShellElements(breadcrumb[1]).links],
                    [("/skills/", "Skill catalog")],
                )
                self.assertIn(f"<code>{name}</code></h1>", article)
                self.assertEqual(re.findall(r'<h2 id="skill_\w+"[^>]*>([^<]+)</h2>', article), sections)
                prompt = re.search(r'<pre class="skill-prompt"><code>(.*?)</code></pre>', article, re.S)
                self.assertIsNotNone(prompt, route)
                self.assertEqual(unescape(prompt[1]).split()[0], "$" + name)

        for stage, destinations in (("execute", ("verify",)), ("debug", ("execute", "test")),
                                    ("test", ("plan-step-update",))):
            with self.subTest(handoff=stage):
                content = page_html(skills[f"turtle-engineer-{stage}"])
                handoff = content.split('<section class="skill-handoff"', 1)[1].split("</section>", 1)[0]
                links = {attrs["href"] for attrs, _ in ShellElements(handoff).links}
                self.assertTrue({skills[f"turtle-engineer-{target}"] for target in destinations} <= links)
                if stage == "test":
                    text = unescape(re.sub(r"<[^>]+>", "", handoff))
                    self.assertIn("Required unrun checks and unresolved expectation/brief blockers prohibit TEST "
                                  "completion and PLAN STEP UPDATE even if all executed tests pass.", text)

        for page in mapping["pages"]:
            source = Path(page["source"])
            if source.parts[:2] == (".agents", "skills") and source.parent.name == "references":
                with self.subTest(supporting=page["route"]):
                    owner = skills[source.parts[2]]
                    scope = page_html(owner).split('<h3>Supporting references</h3>', 1)[1].split("</section>", 1)[0]
                    self.assertIn(page["route"], [attrs["href"] for attrs, _ in ShellElements(scope).links])
                    breadcrumb = page_html(page["route"]).split('aria-label="Breadcrumb"', 1)[1].split("</nav>", 1)[0]
                    self.assertIn(owner, [attrs["href"] for attrs, _ in ShellElements(breadcrumb).links])

    def assert_beginner_guides(self, overview):
        stages = [
            "prepare-your-project", "install-turtle-in-your-project",
            "check-your-installation", "how-to-invoke-a-skill",
            "set-up-your-project-foundation", "start-your-first-workflow",
        ]
        install = '<h2 id="install-turtle-in-your-project">'
        upgrade = '<h3 id="upgrade-an-existing-installation">'
        check = '<h3 id="check-your-installation">'
        foundation = '<h2 id="set-up-your-project-foundation">'
        first_workflow = '<h2 id="start-your-first-workflow">'
        readme_installation = overview.split(install, 1)[1].split(upgrade, 1)[0]
        readme_later_stages = overview.split(check, 1)[1].split('<h2 id="choose-your-workflow">', 1)[0]
        prompt_pattern = re.compile(r"<pre><code[^>]*>(.*?)</code></pre>", re.DOTALL)
        expected_prompts = [
            unescape(code) for code in prompt_pattern.findall(readme_installation + readme_later_stages)
        ]
        self.assertTrue(expected_prompts)
        for path, own_command, other_command in (
            ("existing", "git rev-parse --show-toplevel", "git init"),
            ("new", "git init", "git rev-parse --show-toplevel"),
        ):
            with self.subTest(path=path):
                html = (self.output / f"getting_started/{path}/index.html").read_text(encoding="utf-8")
                headings = [attrs["id"] for tag, attrs in ShellElements(html).elements
                            if tag in {"h2", "h3"} and "id" in attrs]
                self.assertEqual([heading for heading in headings if heading in stages], stages)
                self.assertNotIn("upgrade-an-existing-installation", headings)
                preparation, after_install = html.split(install, 1)
                self.assertRegex(preparation, rf"<code\b[^>]*>{re.escape(own_command)}\s*</code>")
                self.assertNotRegex(preparation, rf"<code\b[^>]*>{re.escape(other_command)}\s*</code>")
                setup, workflow = after_install.split(first_workflow, 1)
                self.assertEqual([unescape(code) for code in prompt_pattern.findall(setup)], expected_prompts)
                self.assertEqual(
                    re.findall(r"<td><code>(\$turtle-[a-z-]+)</code></td>", setup.split(foundation, 1)[1]),
                    ["$turtle-agents", "$turtle-architecture", "$turtle-repo-map"],
                )
                setup_links = {attrs["href"] for attrs, _ in ShellElements(setup).links}
                self.assertTrue({"#check-your-installation", "#set-up-your-project-foundation"} <= setup_links)
                workflow_links = {attrs["href"] for attrs, _ in ShellElements(workflow.split("</main>", 1)[0]).links}
                self.assertTrue({"/guides/workflow/#requirements-handoff", "/guides/design/",
                                 "/guides/engineering/"} <= workflow_links)

    def test_shell_across_overview_skill_guide_and_release_pages(self):
        mapping = json.loads((self.source / "website/content_map.json").read_text())
        skill = ".agents/skills/turtle-example/SKILL.md"
        self.write(self.source / skill, "# Example skill\n\nUsage.\n")
        mapping["pages"].append({"source": skill, "route": "/skills/turtle-example/", "title": "Example"})
        self.write(self.source / "website/content_map.json", json.dumps(mapping))
        self.map_skill_references({"turtle-example": "example-skill"})
        readme = self.source / "README.md"
        self.write(readme, readme.read_text().replace("| Engineering | ", "| Engineering | `turtle-example`, "))
        for release, revision in (("v2.3.0", "v2.3.0"), ("working_tree", "main")):
            with self.subTest(release=release):
                self.output = self.boundary / release
                status, diagnostic = self.invoke(release=release)
                self.assertEqual(status, 0, diagnostic)
                self.assert_shell_destinations()
                for path in self.output.rglob("index.html"):
                    html = path.read_text()
                    self.assertIn("Unverified preview", html)
                    self.assertIn(f"<span>{release}</span>", html)
                    context = ("Release notes · Documentation preview" if "/releases/" in str(path)
                               else "Documentation preview")
                    self.assertIn(f"<span>{context}</span>", html)
                    self.assertIn(f'blob/{revision}/LICENSE', html)
                    for group in ("Learn", "Workflows", "Project"):
                        self.assertIn(f"<h2>{group}</h2>", html)

    def test_shell_inputs_fail_closed_before_output(self):
        cases = ("css_missing", "js_missing", "css_utf8", "js_directory", "css_symlink",
                 "static_parent_symlink", "logo_missing", "logo_unmapped", "overview",
                 "release_pointer", "workflow", "design", "engineering", "license",
                 "site_content", "site_navigation")
        for case in cases:
            with self.subTest(case=case):
                source = self.make_source("shell_inputs/" + case)
                mapping_path = source / "website/content_map.json"
                mapping = json.loads(mapping_path.read_text())
                expected = ""
                if case.endswith("_missing"):
                    name = {"css_missing": "website/static/styles.css", "js_missing": "website/static/navigation.js",
                            "logo_missing": mapping["assets"][0]["source"]}[case]
                    (source / name).unlink()
                    expected = "mapped asset is missing" if case == "logo_missing" else "website build: failed"
                elif case == "css_utf8":
                    self.write(source / "website/static/styles.css", b"\xff")
                    expected = "website build: failed"
                elif case == "js_directory":
                    path = source / "website/static/navigation.js"
                    path.unlink()
                    path.mkdir()
                    expected = "website build: failed"
                elif case in {"css_symlink", "static_parent_symlink"}:
                    path = source / ("website/static" if case == "static_parent_symlink" else "website/static/styles.css")
                    real = path.with_name(path.name + ".real")
                    path.rename(real)
                    path.symlink_to(real, target_is_directory=real.is_dir())
                    expected = "symbolic links"
                elif case == "logo_unmapped":
                    mapping["assets"] = []
                    expected = "shared shell requires the mapped released Turtle AI wordmark asset"
                elif case == "overview":
                    mapping["pages"] = [page for page in mapping["pages"] if page["source"] != "README.md"]
                    expected = "shared shell requires a mapped README overview"
                elif case == "release_pointer":
                    text = (source / "README.md").read_text().replace("[Release notes](docs/releases/v2_3_0.md)", "")
                    self.write(source / "README.md", text)
                    expected = "README.md: shared shell requires a mapped release-notes link"
                elif case in {"workflow", "design", "engineering"}:
                    mapping["pages"] = [page for page in mapping["pages"] if page["route"] != f"/guides/{case}/"]
                    expected = "unresolved public reference"
                elif case == "license":
                    mapping["external_sources"] = []
                    expected = "unresolved public reference"
                else:
                    workflow = source / "docs/system/workflow.md"
                    self.write(workflow, workflow.read_text() + f'\n<span id="{case}"></span>\n')
                    expected = "content anchor conflicts with a shared-shell landmark"
                self.write(mapping_path, json.dumps(mapping))
                self.assert_rejected_without_writes(source=source, expected=expected)

    def test_cli_requires_all_four_inputs(self):
        arguments = self.arguments()
        for index in range(0, len(arguments), 2):
            with self.subTest(argument=arguments[index]):
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT),
                     *arguments[:index], *arguments[index + 2:]],
                    cwd=self.root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(arguments[index], result.stderr)
                self.assertFalse(self.boundary.exists())

    def test_cli_reads_explicit_source_from_another_working_directory(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *self.arguments()],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("wrote 12 preview page(s)", result.stdout)
        html = (self.output / "guides/overview/index.html").read_text(encoding="utf-8")
        self.assertIn('<h1 id="fixture-documentation">Fixture documentation</h1>', html)
        self.assertIn("<strong>small</strong>", html)

    def assert_search_corpus(self, mapping):
        entries = json.loads((self.output / "search_index.json").read_text(encoding="utf-8"))
        self.assertCountEqual([entry["route"] for entry in entries],
                              [page["route"] for page in mapping["pages"]])
        sections = {entry["route"]: entry["sections"] for entry in entries}
        for route, excerpts in sections.items():
            with self.subTest(search_route=route):
                html = (self.output / route.strip("/") / "index.html").read_text(encoding="utf-8")
                elements = ShellElements(html).elements
                anchors = {attrs["id"] for _, attrs in elements if "id" in attrs}
                anchors.update(attrs["name"] for tag, attrs in elements if tag == "a" and "name" in attrs)
                self.assertTrue(excerpts)
                for excerpt in excerpts:
                    if excerpt["fragment"]:
                        self.assertIn(unquote(excerpt["fragment"]), anchors, excerpt)

        landing_text = "Their release label does not establish that their content matches a published release."
        self.assertEqual([section["fragment"] for section in sections["/"] if landing_text in section["text"]],
                         ["one-current-documentation-set"])
        notes = (REPOSITORY / "docs/releases/v2_2_0.md").read_text(encoding="utf-8")
        summary = notes.split("## Summary\n\n", 1)[1].split("\n\n", 1)[0]
        publication = re.search(r"Publication date: (\d{4}-\d{2}-\d{2})", notes)[1]
        historical = next(section for section in sections["/releases/v2_2_0/"]
                          if section["fragment"] == "summary")
        self.assertEqual(historical["title"], "Summary")
        self.assertIn(summary, historical["text"])
        historical_entry = f"v2.2.0 {summary} {publication}"
        full_history = next(section for section in sections["/releases/"]
                            if section["fragment"] == "release_history")
        landing_history = next(section for section in sections["/"]
                               if section["fragment"] == "release_history")
        self.assertIn(historical_entry, full_history["text"])
        self.assertNotIn(historical_entry, landing_history["text"])

    def test_actual_repository_mapped_corpus_smoke_build(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT),
             *self.arguments(source=REPOSITORY, release="working_tree")],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        mapping = json.loads((REPOSITORY / "website/content_map.json").read_text(encoding="utf-8"))
        expected = {
            (Path(page["route"].strip("/")) / "index.html").as_posix()
            for page in mapping["pages"]
        }
        self.assertTrue({"getting_started/index.html", "getting_started/existing/index.html",
                         "getting_started/new/index.html"} <= expected)
        self.assertEqual({p.relative_to(self.output).as_posix()
                          for p in self.output.rglob("*") if p.is_file()},
                         self.expected_manifest(REPOSITORY))
        check = self.run_checker(source=REPOSITORY, release="working_tree")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertEqual(json.loads((self.output / "build_info.json").read_text()),
                         {"release": "working_tree", "commit": None})
        recovery_page = (self.output / "404.html").read_text()
        recovery = re.search(r"<article\b[^>]*>(.*?)</article>", recovery_page, re.S)
        self.assertIsNotNone(recovery)
        self.assertIn("<h1>Page not found</h1>", recovery[1])
        self.assertEqual([(attrs["href"], label) for attrs, label in ShellElements(recovery[1]).links],
                         [("/", "Overview"), ("/getting_started/", "Get started"), ("/skills/", "Skill catalog")])
        poster = INTRO_VIDEO_POSTER
        self.assertIn({"source": poster, "route": "/" + poster}, mapping["assets"])
        for asset in mapping["assets"]:
            self.assertEqual((self.output / asset["route"].lstrip("/")).read_bytes(),
                             (REPOSITORY / asset["source"]).read_bytes())
        self.assert_shell_destinations(REPOSITORY, workflow_guides="/#guides")
        self.assert_workflow_articles(mapping)
        self.assert_release_articles_and_history(mapping)
        self.assert_search_corpus(mapping)
        self.assert_catalog_and_skill_references(mapping)
        self.assertIn(f'wrote {len(expected)} preview page(s)', result.stdout)
        html = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertEqual((self.output / INTRO_VIDEO_SCRIPT).read_bytes(),
                         (REPOSITORY / "website" / INTRO_VIDEO_SCRIPT).read_bytes())
        for path in sorted(expected | {"404.html"}):
            with self.subTest(player_script=path):
                scripts = [attrs for tag, attrs in ShellElements((self.output / path).read_text()).elements
                           if tag == "script" and attrs.get("src") == "/" + INTRO_VIDEO_SCRIPT]
                self.assertEqual(scripts, [{"src": "/" + INTRO_VIDEO_SCRIPT, "defer": None}]
                                 if path == "index.html" else [])
        self.assertIn("Turtle AI", html)
        self.assertIn("Unverified preview", html)
        self.assertIn("working_tree", html)
        overview = (self.output / "guides/overview/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/guides/repository_ci/"', overview)
        self.assert_beginner_guides(overview)
        prerequisites = re.search(r'<h2 id="before-you-start">[^<]+</h2>\s*(<ul>.*?</ul>)', overview, re.S)
        self.assertIsNotNone(prerequisites, "README reference is missing the prerequisites list")
        for path in ("index.html", "getting_started/index.html"):
            with self.subTest(chooser=path):
                chooser = (self.output / path).read_text(encoding="utf-8")
                self.assertIn('<script src="/static/setup.js" defer></script>', chooser)
                published = re.search(r'<div class="setup-prerequisites">.*?(<ul>.*?</ul>)', chooser, re.S)
                self.assertIsNotNone(published, "Chooser is missing the prerequisites list")
                self.assertEqual(published.group(1), prerequisites.group(1))
        self.assertIn({"source": "docs/guides/repository_ci.md",
                       "route": "/guides/repository_ci/", "title": "Repository Validation"},
                      mapping["pages"])
        guide = (self.output / "guides/repository_ci/index.html").read_text(encoding="utf-8")
        self.assertIn('<h1 id="repository-validation">Repository Validation</h1>', guide)
        self.assertIn('href="https://github.com/heriberto-codes/turtle_ai/blob/main/'
                      '.github/workflows/repository_ci.yml"', guide)
        self.assertFalse(any(p.suffix in {".yml", ".yaml"} for p in self.output.rglob("*")))

    def test_catalog_uses_list_only_purpose_when_a_workflow_row_is_missing(self):
        name = "turtle-example"
        source = f".agents/skills/{name}/SKILL.md"
        route = f"/skills/{name}/"
        mapping_path = self.source / "website/content_map.json"
        mapping = json.loads(mapping_path.read_text())
        mapping["pages"].extend([
            {"source": "README.md", "section": "skill-catalog", "route": "/skills/", "title": "Skill catalog"},
            {"source": source, "route": route, "title": "Example"},
        ])
        self.write(mapping_path, json.dumps(mapping))
        for template in ("catalog", "skill"):
            path = f"website/templates/{template}.html"
            self.write(self.source / path, (REPOSITORY / path).read_bytes())
        self.write(self.source / source,
                   "# Example\n\n- Review the submitted work. Keep the complete explanation.\n"
                   "- Check the surrounding context.\n")
        self.map_skill_references({name: "example"})
        readme = self.source / "README.md"
        self.write(readme, readme.read_text().replace("| Engineering | ", f"| Engineering | `{name}`, "))

        status, diagnostic = self.invoke()
        self.assertEqual(status, 0, diagnostic)
        catalog = (self.output / "skills/index.html").read_text()
        for skill, summary in ((name, "Review the submitted work."),
                               ("turtle-engineer-execute", "execute purpose.")):
            with self.subTest(skill=skill):
                self.assertRegex(catalog, rf'<a href="/skills/{skill}/"><span><strong>{skill}</strong>\s*'
                                          rf'<small>{re.escape(summary)}</small>')
                page = (self.output / "skills" / skill / "index.html").read_text()
                self.assertIn(f'<p class="catalog-lead">{summary}</p>', page)
        page_html = (self.output / "skills" / name / "index.html").read_text()
        purpose = page_html.split('id="skill_use"', 1)[1].split("</section>", 1)[0]
        self.assertIn("<li>Review the submitted work. Keep the complete explanation.</li>", purpose)
        self.assertIn("<li>Check the surrounding context.</li>", purpose)

    def test_deterministic_mapped_pages_exclude_unmapped_sources(self):
        self.write(self.source / "docs/guides/example.md", (
            "# Café\n\nGuide with inline `$turtle-engineer-verify`.\n\n"
            "<details><summary>More</summary>\n\n## Additional context\n\n"
            "Reading text in a closed disclosure.\n\n</details>\n\n"
            "```text\nFENCED_CODE_CANARY\n```\n"
        ))
        self.write(self.source / "docs/guides/unmapped.md", "PRIVATE_FIXTURE_CANARY\n")
        self.write(self.source / "docs/plans/private.md", "PRIVATE_FIXTURE_CANARY\n")
        self.map_pages([
            {"source": "docs/guides/example.md", "route": "/guides/example/", "title": "Guide"},
            {"source": "README.md", "route": "/", "title": "Home"},
        ])
        self.complete_shell()
        self.write(self.source / "website/static/unmapped.js", "PRIVATE_FIXTURE_CANARY\n")
        self.write(self.source / "assets/unmapped.png", b"PRIVATE_FIXTURE_CANARY")
        before = {p: p.read_bytes() for p in self.source.rglob("*") if p.is_file()}
        outputs = (self.output, self.boundary / "another_preview")
        trees = []
        for output in outputs:
            status, diagnostic = self.invoke(output=output)
            self.assertEqual(status, 0, diagnostic)
            trees.append({
                p.relative_to(output).as_posix(): p.read_bytes()
                for p in output.rglob("*") if p.is_file()
            })
        self.assertEqual(trees[0], trees[1])
        self.assertEqual(set(trees[0]), self.expected_manifest())
        for name, content in trees[0].items():
            self.assertNotIn(str(self.root).encode(), content)
            self.assertNotIn(b"PRIVATE_FIXTURE_CANARY", content)
            if name.endswith((".html", ".css", ".js")):
                self.assertNotIn(b"\r", content)
                self.assertTrue(content.endswith(b"\n"))
            if name.endswith(".html"):
                self.assertIn(b"Unverified preview", content)
        guide = trees[0]["guides/example/index.html"].decode("utf-8")
        self.assertIn("Café", guide)
        self.assertIn("FENCED_CODE_CANARY", guide)
        index = trees[0]["search_index.json"].decode("utf-8")
        example = next(page for page in json.loads(index) if page["route"] == "/guides/example/")
        by_fragment = {section["fragment"]: section for section in example["sections"]}
        self.assertEqual(by_fragment["caf%C3%A9"]["title"], "Café")
        self.assertIn("Guide with inline $turtle-engineer-verify.", by_fragment["caf%C3%A9"]["text"])
        self.assertEqual(by_fragment["additional-context"]["title"], "Additional context")
        self.assertIn("Reading text in a closed disclosure.", by_fragment["additional-context"]["text"])
        self.assertNotIn("FENCED_CODE_CANARY", index)
        self.assertNotIn("Search the documentation", index)
        self.assertNotIn("Skip to content", index)
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_html_is_inert_and_preview_label_is_always_visible(self):
        self.map_pages([{
            "source": "README.md", "route": "/", "title": '<script>alert("title")</script>',
        }])
        marker = self.root / "example_executed"
        self.write(self.source / "README.md", (
            '```html\n'
            '<script>alert("body")</script>\n\n'
            '<img src=x onerror="alert(1)">\n```\n\n'
            '[unsafe](javascript:alert(1))\n\n'
            '```python\nfrom pathlib import Path\n'
            f'Path({str(marker)!r}).touch()\n```\n'
        ))
        self.complete_shell()
        status, diagnostic = self.invoke(release='v2.3.0 <img src=x onerror="alert(1)"> &')
        self.assertEqual(status, 0, diagnostic)
        html = (self.output / "guides/overview/index.html").read_text(encoding="utf-8")
        elements = ShellElements(html).elements
        self.assertEqual([attrs for tag, attrs in elements if tag == "script"],
                         [{"src": "/static/navigation.js", "defer": None},
                          {"src": "/static/search.js", "defer": None}])
        images = [attrs for tag, attrs in elements if tag == "img"]
        self.assertEqual(len(images), 3)
        self.assertTrue(all(attrs["alt"] == "Turtle AI" and "onerror" not in attrs for attrs in images))
        self.assertNotIn('href="javascript:', html.lower())
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("&quot;title&quot;", html)
        self.assertIn("Unverified preview</strong><span>v2.3.0 &lt;img", html)
        self.assertIn("&amp;", html)
        self.assertIn('<pre><code class="language-python">', html)
        self.assertFalse(marker.exists())

    def test_new_empty_equal_boundary_and_allowed_source_output(self):
        cases = (
            (self.boundary / "new", self.boundary, False),
            (self.boundary / "empty", self.boundary, True),
            (self.root / "equal", self.root / "equal", False),
            (self.source / "website/dist/preview", self.source / "website/dist", False),
        )
        for output, boundary, existing in cases:
            with self.subTest(output=output):
                if existing:
                    output.mkdir(parents=True)
                status, diagnostic = self.invoke(output=output, boundary=boundary)
                self.assertEqual(status, 0, diagnostic)
                self.assertTrue((output / "index.html").is_file())

    def test_nonempty_directory_and_existing_file_remain_unchanged(self):
        self.write(self.output / "sentinel.txt", b"keep these exact bytes\x00\xff")
        self.assert_rejected_without_writes()
        existing_file = self.boundary / "existing_file"
        self.write(existing_file, "keep this file\n")
        self.assert_rejected_without_writes(output=existing_file)

    def test_escaping_and_overlapping_output_boundaries_are_rejected(self):
        cases = (
            (self.root / "outside", self.boundary),
            (self.root / "output_root_sibling/preview", self.boundary),
            (self.boundary / "../escaped", self.boundary),
            (self.source / "website/dist/preview", self.source),
            (self.root / "preview", self.root),
            (self.source / "docs/output", self.source / "docs"),
            (self.source / "website/dist_sibling/preview", self.source / "website/dist_sibling"),
        )
        for output, boundary in cases:
            with self.subTest(output=output, boundary=boundary):
                self.assert_rejected_without_writes(output=output, boundary=boundary)

    def test_symlinks_in_inputs_outputs_or_parents_are_rejected(self):
        cases = ("source", "source_parent", "markdown", "markdown_parent", "map",
                 "template", "output_root", "output", "output_parent")
        for case in cases:
            with self.subTest(case=case):
                source = self.make_source(f"symlinks/{case}/source")
                boundary = source.parent / "output_root"
                output = boundary / "preview"
                if case in ("source", "source_parent"):
                    alias = source.parent / "alias"
                    alias.symlink_to(source if case == "source" else source.parent,
                                     target_is_directory=True)
                    source = alias if case == "source" else alias / "source"
                elif case == "markdown_parent":
                    public = source.parent / "public"
                    self.write(public / "guide.md", "# Guide\n")
                    # Use a fresh public parent without the support documents.
                    (source / "docs/guides").rename(source / "docs/guides.real")
                    (source / "docs/guides").symlink_to(public, target_is_directory=True)
                    self.map_pages([{
                        "source": "docs/guides/guide.md", "route": "/", "title": "Guide",
                    }], source)
                elif case in ("markdown", "map", "template"):
                    relative = {"markdown": "README.md", "map": "website/content_map.json",
                                "template": "website/templates/base.html"}[case]
                    original = source / relative
                    real = original.with_name(original.name + ".real")
                    original.rename(real)
                    original.symlink_to(real)
                else:
                    real = source.parent / "real_output"
                    real.mkdir()
                    if case == "output_root":
                        boundary.symlink_to(real, target_is_directory=True)
                    elif case == "output":
                        boundary.mkdir()
                        output.symlink_to(real, target_is_directory=True)
                    else:
                        alias = source.parent / "output_alias"
                        alias.symlink_to(real, target_is_directory=True)
                        boundary = alias / "nested"
                        output = boundary / "preview"
                self.assert_rejected_without_writes(source=source, boundary=boundary, output=output)

    def test_invalid_map_shapes_duplicates_and_routes_fail_before_output(self):
        page = {"source": "README.md", "route": "/", "title": "Home"}
        mappings = [
            "{", "[]", '{"schema_version":1,"schema_version":1,"pages":[]}',
            '{"schema_version":1,"pages":[{"source":"README.md","route":"/",'
            '"title":"Home","title":"Duplicate"}]}',
            json.dumps({"schema_version": True, "pages": [page]}),
            json.dumps({"schema_version": 2, "pages": [page]}),
            json.dumps({"schema_version": 1, "pages": []}),
            json.dumps({"schema_version": 1, "pages": [{"source": "README.md"}]}),
        ]
        invalid_pages = [
            [page, dict(page, route="/other/")],
            [page, dict(page, source="docs/guides/other.md")],
            [dict(page, title=42)], [dict(page, title=" ")],
            *[[dict(page, route=route)] for route in
              ("relative/", "/../escaped/", "/guide", "//", "/a/../../escaped/")],
        ]
        mappings.extend(json.dumps({"schema_version": 1, "pages": pages})
                        for pages in invalid_pages)
        for index, mapping in enumerate(mappings):
            with self.subTest(case=index):
                self.write(self.source / "website/content_map.json", mapping)
                self.assert_rejected_without_writes()

    def test_private_noncanonical_and_escaping_sources_are_rejected(self):
        sources = (
            "docs/briefs/private.md", "docs/plans/private.md", "docs/design/private.md",
            ".env", "docs/guides/../../private.md", "/README.md",
            "docs/guides/./guide.md", "docs//guides/guide.md", "docs\\guides\\guide.md",
        )
        self.write(self.source / "private.md", "PRIVATE_FIXTURE_CANARY\n")
        self.write(self.source / "docs/guides/guide.md", "# Public fixture\n")
        for private in ("docs/briefs/private.md", "docs/plans/private.md", "docs/design/private.md"):
            self.write(self.source / private, "PRIVATE_FIXTURE_CANARY\n")
        for source in sources:
            with self.subTest(source=source):
                self.map_pages([{"source": source, "route": "/", "title": "Home"}])
                self.assert_rejected_without_writes()

    def test_missing_unreadable_and_invalid_templates_fail_before_any_page_is_written(self):
        cases = ("map", "template", "later_page", "directory_input", "utf8",
                 "unknown_placeholder", "missing_placeholder", "invalid_placeholder")
        for case in cases:
            with self.subTest(case=case):
                source = self.make_source(f"invalid_inputs/{case}")
                if case in ("map", "template"):
                    relative = "website/content_map.json" if case == "map" else "website/templates/base.html"
                    (source / relative).unlink()
                elif case == "later_page":
                    self.map_pages([
                        {"source": "README.md", "route": "/", "title": "Home"},
                        {"source": "docs/guides/missing.md", "route": "/later/", "title": "Later"},
                    ], source)
                elif case == "directory_input":
                    (source / "README.md").unlink()
                    (source / "README.md").mkdir()
                elif case == "utf8":
                    self.write(source / "README.md", b"\xff\xfe")
                else:
                    template = {
                        "unknown_placeholder": "$title $release $content $unexpected",
                        "missing_placeholder": "$title $content",
                        "invalid_placeholder": "$title $release $content $",
                    }[case]
                    self.write(source / "website/templates/base.html", template)
                self.assert_rejected_without_writes(source=source)

    def test_empty_or_multiline_release_labels_are_rejected(self):
        for release in ("", "  ", "v2.3.0\nnext", "v2.3.0\x00"):
            with self.subTest(release=repr(release)):
                self.assert_rejected_without_writes(release=release)

    def test_missing_parser_fails_with_setup_guidance(self):
        with patch.object(website_build, "MarkdownIt", None):
            self.assert_rejected_without_writes(expected="install scripts/website/requirements.txt")
            status, diagnostic = self.invoke()
        self.assertEqual(status, 1)
        self.assertIn("scripts/website/requirements.txt", diagnostic)

    def test_write_failure_returns_nonzero_without_exposing_exception_details(self):
        real_open = Path.open

        def fail_output(path, mode="r", *args, **kwargs):
            if path.is_relative_to(self.output):
                raise OSError("PRIVATE_FIXTURE_CANARY")
            return real_open(path, mode, *args, **kwargs)

        with patch.object(Path, "open", fail_output):
            status, diagnostic = self.invoke()
        self.assertEqual(status, 1)
        self.assertIn("website build: failed", diagnostic)
        self.assertNotIn("PRIVATE_FIXTURE_CANARY", diagnostic)
        self.assertNotIn("Traceback", diagnostic)
        self.assertFalse((self.output / "index.html").exists())


class SiteCheckTests(BuildFixtureCase):
    def make_source(self, name):
        source = super().make_source(name)
        self.complete_shell(source)
        return source

    def build_site(self, **kwargs):
        status, diagnostic = self.invoke(**kwargs)
        self.assertEqual(status, 0, diagnostic)

    def assert_check_rejected(self, diagnostic_pattern, **kwargs):
        before = self.snapshot()
        result = self.run_checker(**kwargs)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, diagnostic_pattern)
        self.assertEqual(self.snapshot(), before)

    def test_checker_rejects_missing_files_and_private_output(self):
        self.build_site()
        mapping = json.loads((self.source / "website/content_map.json").read_text())
        missing_paths = ("skills/turtle-engineer-execute/index.html", mapping["assets"][0]["route"].lstrip("/"))
        for relative in missing_paths:
            with self.subTest(path=relative):
                path = self.output / relative
                original = path.read_bytes()
                path.unlink()
                self.assert_check_rejected(re.escape(relative) + r": missing required output file")
                self.write(path, original)

        self.write(self.output / "docs/plans/private.md", "Unmapped fixture text.")
        self.assert_check_rejected(r"unexpected output entry outside the public inventory")

    def test_checker_rejects_symlink_to_expected_file_bytes(self):
        self.build_site()
        path = self.output / "static/styles.css"
        copy = self.root / "stylesheet.css"
        self.write(copy, path.read_bytes())
        path.unlink()
        path.symlink_to(copy)
        self.assert_check_rejected(r"static/styles\.css: .*symbolic links")

    def test_checker_rejects_site_outside_output_root(self):
        self.build_site()
        self.assert_check_rejected(r"output must be contained in output-root",
                                   boundary=self.root / "other_boundary")

    def test_checker_reports_broken_local_links_duplicate_ids_and_missing_landmarks(self):
        self.build_site()
        path = self.output / "404.html"
        original = path.read_text()
        cases = (
            ('href="/"', 'href="/missing/"', r"href: local route or asset is missing"),
            ("<h1>", '<h1 id="site_content">', r"duplicate ID or named anchor"),
            ('aria-label="Documentation topics"', 'aria-label="Other topics"',
             r"expected exactly one documentation navigation landmark"),
        )
        for old, new, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                self.assertIn(old, original)
                self.write(path, original.replace(old, new, 1))
                self.assert_check_rejected(r"/404\.html:.*" + diagnostic)

    def test_checker_rejects_duplicate_attributes_even_when_html_matches_source(self):
        template = self.source / "website/templates/not_found.html"
        original = template.read_text()
        self.assertIn("<h1>", original)
        self.write(template, original.replace("<h1>", '<h1 id="site_content" id="recovery_title">', 1))
        self.build_site()
        self.assert_check_rejected(r"/404\.html:[0-9]+: duplicate HTML attribute")

    def test_checker_rejects_missing_search_page(self):
        self.build_site()
        route = "/guides/workflow/"
        index = self.output / "search_index.json"
        entries = json.loads(index.read_text())
        self.assertIn(route, [entry["route"] for entry in entries])
        self.write(index, json.dumps([entry for entry in entries if entry["route"] != route]))
        self.assert_check_rejected(r"/search_index\.json: /guides/workflow/: reading page missing from search")

    def test_checker_rejects_search_fragment_when_its_page_still_exists(self):
        self.build_site()
        route = "/guides/workflow/"
        fragment = "implementation-loop"
        entries = json.loads((self.output / "search_index.json").read_text())
        entry = next(entry for entry in entries if entry["route"] == route)
        self.assertIn(fragment, [section["fragment"] for section in entry["sections"]])
        page = self.output / route.strip("/") / "index.html"
        original = page.read_text()
        anchor = f' id="{fragment}"'
        self.assertIn(anchor, original)
        self.write(page, original.replace(anchor, "", 1))
        self.assert_check_rejected(r"/search_index\.json: /guides/workflow/: .*invalid or missing fragment")

    def add_release_reading_routes(self):
        mapping_path = self.source / "website/content_map.json"
        mapping = json.loads(mapping_path.read_text())
        mapping["pages"].extend((
            {"source": "docs/guides/introduction.md", "route": "/releases/",
             "title": "Releases", "section": "one-current-documentation-set"},
            {"source": "README.md", "route": "/upgrades/", "title": "Upgrades",
             "section": "upgrade-an-existing-installation"},
            {"source": "docs/releases/v2_4_0.md", "route": "/releases/v2_4_0/", "title": "Release"},
        ))
        for page in mapping["pages"]:
            if not page["source"].startswith("docs/releases/"):
                continue
            current = Path(page["source"]).stem
            tag, previous = ("v2.3.0", "v2.2.0") if current == "v2_3_0" else ("v2.4.0", "v2.3.0")
            page["article_sections"] = ["summary", "compatibility-and-limits", "upgrade-from-" + previous.replace(".", "")]
            self.write(self.source / page["source"], (
                f"# Turtle AI {tag}\n\nStatus: **Released**\n\n"
                f"Tag: `{tag}`. Publication date: 2026-12-03 (America/New_York).\n\n"
                "## Summary\n\nPublic release notes.\n\n"
                "## Compatibility and limits\n\nFixture requirements.\n\n"
                f"## Upgrade from {previous}\n\nFixture upgrade instructions.\n"
            ))
        self.write(mapping_path, json.dumps(mapping))
        for name in ("article.html", "releases.html"):
            relative = "website/templates/" + name
            self.write(self.source / relative, (REPOSITORY / relative).read_bytes())
        readme = self.source / "README.md"
        self.write(readme, readme.read_text().replace("v2_3_0.md", "v2_4_0.md", 1)
                   + "\n## Upgrade an existing installation\n\nFixture upgrade guidance.\n")

    def test_checker_matches_release_notes_and_keeps_preview_commit_unverified(self):
        self.add_release_reading_routes()
        commit = "a" * 40
        latest = {"release": "v2.4.0", "source_commit": commit}
        self.build_site(**latest)
        metadata = self.output / "build_info.json"
        self.assertEqual(json.loads(metadata.read_text()), {"release": "v2.4.0", "commit": None})
        self.assertIn("<strong>Unverified preview</strong>", (self.output / "index.html").read_text())
        result = self.run_checker(**latest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_check_rejected(r"release tag matching the featured release notes",
                                   release="v2.3.0", source_commit=commit)

        self.write(metadata, json.dumps({"release": "v2.4.0", "commit": "b" * 40}))
        self.assert_check_rejected(r"build_info\.json: differs from the expected build", **latest)

        readme = self.source / "README.md"
        self.write(readme, readme.read_text().replace("v2_4_0.md", "v2_3_0.md", 1))
        older_output = self.boundary / "older"
        self.build_site(release="v2.3.0", output=older_output)
        self.assert_check_rejected(r"featured release to be the newest mapped release",
                                   release="v2.3.0", source_commit=commit, output=older_output)

    def git(self, *arguments):
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.autocrlf=false",
             "-c", "commit.gpgsign=false", "-c", "user.name=Website Test",
             "-c", "user.email=website-test@example.invalid", *arguments],
            cwd=self.source, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def tagged_checkout(self, tag="v2.4.0", *, ignored=None):
        self.add_release_reading_routes()
        note = self.source / "docs/releases/v2_4_0.md"
        self.write(note, note.read_text().replace("v2.4.0", tag))
        for name in ("build.py", "check_site.py", "content.py", "releases.py", "render.py"):
            self.write(self.source / "scripts/website" / name, SCRIPT.with_name(name).read_bytes())
        if ignored:
            self.write(self.source / ".gitignore", f"/{ignored}\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "Website release fixture")
        self.git("tag", tag)
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all"), "")
        return {"release": tag, "source_commit": self.git("rev-parse", "HEAD"), "verified_release": True}

    def test_verified_build_and_checker_preserve_exact_tag_and_commit(self):
        for tag in ("2.4.0", "v2.4.0+build.1"):
            with self.subTest(tag=tag):
                self.source = self.make_source(tag)
                candidate = self.tagged_checkout(tag)
                commit = candidate["source_commit"]
                output = self.boundary / tag
                self.build_site(output=output, **candidate)
                self.assertEqual(json.loads((output / "build_info.json").read_text()),
                                 {"release": tag, "commit": commit})
                html = (output / "index.html").read_text()
                self.assertIn(f"<strong>Stable release</strong><span>{tag}</span>", html)
                self.assertIn(f"https://github.com/heriberto-codes/turtle_ai/blob/{commit}/LICENSE", html)
                result = self.run_checker(output=output, **candidate)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verified_build_rejects_dirty_checkout(self):
        candidate = self.tagged_checkout()
        readme = self.source / "README.md"
        original = readme.read_bytes()
        for path, initial in ((readme, original), (self.source / "untracked.md", None)):
            with self.subTest(path=path.name):
                self.write(path, "# Uncommitted document\n")
                self.assert_rejected_without_writes("requires a clean checkout", **candidate)
                if initial is None:
                    path.unlink()
                else:
                    self.write(path, initial)

    def test_verified_build_rejects_missing_or_mismatched_ref(self):
        candidate = self.tagged_checkout()
        self.assert_rejected_without_writes("HEAD does not match source-commit",
                                            **dict(candidate, source_commit="f" * 40))
        self.assert_rejected_without_writes("Git could not verify the release snapshot",
                                            **dict(candidate, release="2.4.0"))
        self.git("commit", "--allow-empty", "-qm", "Move fixture tag away from HEAD")
        self.assert_rejected_without_writes("local release tag does not resolve to source-commit",
                                            **dict(candidate, source_commit=self.git("rev-parse", "HEAD")))

    def test_verified_build_rejects_present_input_missing_from_commit(self):
        ignored = "website/static/search.js"
        candidate = self.tagged_checkout(ignored=ignored)
        self.assertTrue((self.source / ignored).is_file())
        self.assert_rejected_without_writes("Git could not verify the release snapshot (cat-file)", **candidate)


class LandingTests(BuildFixtureCase):
    """Mode A: approved Introduction B, source ownership and safe failures."""

    def make_source(self, name):
        source = super().make_source(name)
        self.complete_shell(source)
        return source

    def home(self, **kwargs):
        status, diagnostic = self.invoke(**kwargs)
        self.assertEqual(status, 0, diagnostic)
        return (self.output / "index.html").read_text()

    def test_landing_structure_and_summaries_follow_markdown(self):
        for relative, before, after in (
            ("docs/guides/introduction.md", "Fixture introduction.", "A changed introduction."),
            ("README.md", "skills for a fixture project.", "skills for a changed project."),
            ("README.md", "Fixture prerequisites.", "Changed prerequisites."),
            ("README.md", "Fixture design summary.", "Changed design summary."),
            ("README.md", "Fixture engineering summary.", "Changed engineering summary."),
            ("docs/system/workflow.md", "checkpoint purpose.", "Explain & check the result."),
        ):
            path = self.source / relative
            self.write(path, path.read_text().replace(before, after))
        html = self.home()
        parsed = ShellElements(html)
        self.assertEqual(sum(tag == "h1" for tag, _ in parsed.elements), 1)
        sections = [attrs["id"] for tag, attrs in parsed.elements
                    if tag == "section" and "id" in attrs]
        self.assertEqual(sections, ["home_intro", "get_started", "skills", "guides", "releases"])
        for text in ("A changed introduction.", "skills for a changed project.",
                     "Changed prerequisites.", "Changed design summary.", "Changed engineering summary.",
                     "Explain &amp; check the result."):
            self.assertIn(text, html)
        stages = html.split('<ol class="home-stages">', 1)[1].split("</ol>", 1)[0]
        labels = ("Execute", "Verify", "Engineer checkpoint", "Test")
        self.assertEqual(sorted(labels, key=stages.index), list(labels))
        self.assertEqual(stages.count('<li class="home-understanding">'), 1)
        highlighted = stages.split('<li class="home-understanding">', 1)[1].split("</li>", 1)[0]
        self.assertIn("Engineer checkpoint", highlighted)
        self.assertIn("Explain &amp; check the result.", highlighted)
        for stage in ("execute", "verify", "test"):
            self.assertIn(stage + " purpose.", stages)
        self.assertIn("Debug if needed</a>. debug purpose.", html)
        self.assertIn("Plan step update</a>. plan-step-update purpose.", html)
        self.assertRegex(html, r"6 skills\s*·\s*1 workflow categor(?:y|ies)")
        self.assertIn("No other release notes are available.", html)
        controls = [(tag, attrs.get("class") or attrs.get("role") or attrs.get("type"))
                    for tag, attrs in parsed.elements if tag in {"button", "input", "form"}]
        self.assertEqual(controls, [("button", "menu-button"), ("form", "search"),
                                    ("input", "search"), ("button", "button")])
        for marker in ("review-strip", "review-hub", "mockups/"):
            self.assertNotIn(marker, html)

    def test_catalog_membership_counts_and_labels_follow_inventory(self):
        name = ".agents/skills/turtle-example/SKILL.md"
        mapping_path = self.source / "website/content_map.json"
        mapping = json.loads(mapping_path.read_text())
        mapping["pages"].append({"source": name, "route": "/skills/turtle-example/", "title": "Example"})
        self.write(mapping_path, json.dumps(mapping))
        self.write(self.source / name, "# Example\n\nPublic skill.\n")
        self.map_skill_references({"turtle-example": "example"})
        readme = self.source / "README.md"
        # Insert the row inside the catalog, before the following release pointer.
        text = readme.read_text()
        self.write(readme, text.replace("\n[Release notes]", "| Extra & useful | `turtle-example` |\n\n[Release notes]"))
        html = self.home()
        self.assertIn("7 skills · 2 workflow categories", html)
        self.assertIn("<h3>Extra &amp; useful</h3>", html)
        self.assertIn('<p class="home-count">1 skill</p>', html)
        catalog = html.split('id="skills"', 1)[1].split('id="guides"', 1)[0]
        actual = [attrs["href"] for attrs, _ in ShellElements(catalog).links]
        expected = [page["route"] for page in mapping["pages"]
                    if page["source"].startswith(".agents/skills/") and page["source"].endswith("/SKILL.md")]
        self.assertCountEqual(actual, expected)

    def test_six_generated_anchors_keep_destinations_labels_and_classes(self):
        parsed = ShellElements(self.home())
        expected = (
            ("Why understanding is a gate", "/guides/overview/#why-understanding-is-a-gate", "home-understanding-link"),
            ("Start with installation →", "/guides/overview/#install-turtle-in-your-project", "home-primary"),
            ("Read the design guide →", "/guides/design/", None),
            ("Read the engineering guide →", "/guides/engineering/", None),
            ("Release", "/releases/v2_3_0/", None),
            ("Read the complete README reference →", "/guides/overview/", None),
        )
        for label, href, css_class in expected:
            with self.subTest(label=label):
                matches = [attrs for attrs, text in parsed.links if text == label and attrs.get("class") == css_class]
                self.assertEqual(matches, [{"href": href, **({"class": css_class} if css_class else {})}])

    def test_featured_release_follows_readme_and_history_uses_numeric_order(self):
        mapping_path = self.source / "website/content_map.json"
        mapping = json.loads(mapping_path.read_text())
        title = '<script>alert("notes")</script> & Notes'
        for version, label in (("2_9_0", title), ("2_10_0", "Ten")):
            name = f"docs/releases/v{version}.md"
            mapping["pages"].append({"source": name, "route": f"/releases/v{version}/", "title": label})
            self.write(self.source / name, "# Notes\n\nStatus: **Released**\n\nPublic notes.\n")
        self.write(mapping_path, json.dumps(mapping))
        readme = self.source / "README.md"
        self.write(readme, readme.read_text().replace("docs/releases/v2_3_0.md", "docs/releases/v2_9_0.md"))
        self.write(self.source / "docs/releases/v9_0_0.md", "# Future changes\n\nStatus: **Unreleased**\n")
        html = self.home(release="v99.0.0")
        self.assertFalse((self.output / "releases/v9_0_0").exists())
        self.assertIn('<h3><a href="/releases/v2_9_0/">&lt;script&gt;alert(&quot;notes&quot;)&lt;/script&gt; &amp; Notes</a></h3>', html)
        history = html.split('<ul class="home-release-history">', 1)[1].split("</ul>", 1)[0]
        self.assertEqual([attrs["href"] for attrs, _ in ShellElements(history).links],
                         ["/releases/v2_10_0/", "/releases/v2_3_0/"])
        self.assertIn("One current set; previews are unverified.", html)
        self.assertIn("Unverified preview</strong><span>v99.0.0</span>", html)
        self.assertEqual([attrs for tag, attrs in ShellElements(html).elements if tag == "script"],
                         [{"src": "/static/navigation.js", "defer": None},
                          {"src": "/static/search.js", "defer": None}])

    def test_missing_or_inconsistent_landing_sources_fail_before_writes(self):
        cases = ("selector", "definition", "catalog_table", "duplicate_skill", "unmapped_skill",
                 "omitted_skill", "missing_gate", "gate_columns", "conflicting_id", "conflicting_video_id")
        for case in cases:
            with self.subTest(case=case):
                source = self.make_source("invalid_landing/" + case)
                path = source / "README.md"
                text = path.read_text()
                expected = ""
                if case == "selector":
                    text = text.replace("## Before you start", "## Renamed prerequisites")
                    expected = "landing section selector before-you-start is missing"
                elif case == "definition":
                    text = text.replace("Turtle AI is a collection of Codex", "A different definition")
                    expected = "product-definition paragraph"
                elif case == "catalog_table":
                    text = text.replace("| Category | Skills |", "Catalog without a table.").replace("| --- | --- |", "")
                    expected = "landing summary requires a source table"
                elif case in {"duplicate_skill", "unmapped_skill", "omitted_skill"}:
                    replacement = {"duplicate_skill": "`turtle-engineer-execute`, `turtle-engineer-execute`",
                                   "unmapped_skill": "`turtle-unknown`", "omitted_skill": ""}[case]
                    text = text.replace("`turtle-engineer-execute`", replacement)
                    expected = "cover every mapped" if case == "omitted_skill" else "duplicate or unmapped skills"
                elif case in {"missing_gate", "gate_columns"}:
                    path = source / "docs/system/workflow.md"
                    text = path.read_text()
                    if case == "missing_gate":
                        row = next(line for line in text.splitlines() if "`$turtle-engineer-test`" in line)
                        text = text.replace(row, "")
                    else:
                        # Remove the whole column; Markdown pads individual short rows.
                        text = "\n".join(line.rsplit("|", 2)[0] + "|" if line.startswith("|") else line
                                         for line in text.splitlines()) + "\n"
                    expected = "missing turtle-engineer-test" if case == "missing_gate" else "Purpose cells"
                else:
                    anchor = "skills"
                    if case == "conflicting_video_id":
                        anchor = "intro_video"
                        poster = INTRO_VIDEO_POSTER
                        self.write(source / poster, (REPOSITORY / poster).read_bytes())
                        script = "website/" + INTRO_VIDEO_SCRIPT
                        self.write(source / script, (REPOSITORY / script).read_bytes())
                        map_path = source / "website/content_map.json"
                        mapping = json.loads(map_path.read_text())
                        mapping["assets"].append({"source": poster, "route": "/" + poster})
                        self.write(map_path, json.dumps(mapping))
                    path = source / "docs/guides/introduction.md"
                    text = path.read_text() + f'\n<span id="{anchor}"></span>\n'
                    expected = "anchor conflicts with an authored section"
                self.write(path, text)
                self.assert_rejected_without_writes(source=source, expected=expected)

    def test_invalid_home_template_fails_before_writes(self):
        for case in ("missing", "unknown", "invalid", "absent", "symlink"):
            with self.subTest(case=case):
                source = self.make_source("invalid_home_template/" + case)
                path = source / "website/templates/home.html"
                text = path.read_text()
                expected = "exact landing placeholders"
                if case == "absent":
                    path.unlink()
                    expected = "website build: failed"
                elif case == "symlink":
                    real = path.with_suffix(".real")
                    path.rename(real)
                    path.symlink_to(real)
                    expected = "symbolic links"
                else:
                    text = text.replace("$definition", "") if case == "missing" else text + ("$unknown" if case == "unknown" else "$")
                    self.write(path, text)
                self.assert_rejected_without_writes(source=source, expected=expected)


if __name__ == "__main__":
    unittest.main()
