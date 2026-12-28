"""Documentation browser regressions (unittest + the plan's Playwright library).

Sources: approved-design Goals/structure and responsive behavior; approved brief
keyboard/no-JS/link acceptance criteria; active plan shell, setup and guide steps. Requires
website requirements, Playwright and its Chromium binary in the test environment.
Missing prerequisites fail the suite rather than silently skipping coverage.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.parse import urlsplit

from test_build import BuildFixtureCase, REPOSITORY, website_build
from test_container import WAKATIME_BADGE, stage_checked_site, start_website_container


INTRO_VIDEO_URL = "https://youtu.be/3rYF_gZH8mE"
INTRO_PLAYER_URL = "https://www.youtube-nocookie.com/embed/3rYF_gZH8mE?autoplay=1&playsinline=1"
YOUTUBE_DOMAINS = ("youtu.be", "youtube.com", "youtube-nocookie.com", "ytimg.com", "googlevideo.com")


def is_youtube_request(request):
    host = urlsplit(request.url).hostname or ""
    return any(host == domain or host.endswith("." + domain) for domain in YOUTUBE_DOMAINS)


def release_reading_expectations(source):
    def version_number(tag):
        return tag.removeprefix("v").split("+", 1)[0]

    readme = (source / "README.md").read_text(encoding="utf-8")
    current, current_note = re.search(
        r"^\*\*Version:\*\* (\S+).*?\]\((docs/releases/[^)]+)\)",
        readme, re.MULTILINE,
    ).groups()
    content_map = json.loads((source / "website/content_map.json").read_text(encoding="utf-8"))
    notes = {}
    for page in content_map["pages"]:
        if "section" in page or not page["source"].startswith("docs/releases/"):
            continue
        note = (source / page["source"]).read_text(encoding="utf-8")
        version = re.search(r"^Tag: `([^\s`]+)`", note, re.MULTILINE)[1]
        previous = re.search(r"^## Upgrade from (\S+)$", note, re.MULTILINE)[1]
        upgrade, = (anchor for anchor in page["article_sections"] if anchor.startswith("upgrade-from-"))
        notes[version_number(version)] = (previous, f'{page["route"]}#{upgrade}')
    featured = next(page for page in content_map["pages"] if page["source"] == current_note)
    compatibility, = (
        anchor for anchor in featured["article_sections"]
        if anchor in ("compatibility-and-limits", "breaking-changes")
    )

    # Read the links from the current note back through the documented upgrade history.
    upgrades = []
    version = version_number(current)
    while version in notes:
        previous, destination = notes[version]
        if previous in {start for start, _ in upgrades}:
            raise ValueError("Mapped release notes contain a cycle in their upgrade history")
        upgrades.append((previous, destination))
        version = version_number(previous)
    return current, featured["route"], compatibility, tuple(reversed(upgrades))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def serve(directory, add_cleanup):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(directory)))
    add_cleanup(server.server_close)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    add_cleanup(lambda: thread.join(timeout=2))
    add_cleanup(server.shutdown)
    return f"http://127.0.0.1:{server.server_port}"


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name).resolve()
        corpus = cls.root / "corpus"
        website_build.build(REPOSITORY, "working_tree", cls.root, corpus)
        cls.corpus_origin = serve(corpus, cls.addClassCleanup)
        cls.release_version, cls.release_route, cls.compatibility_anchor, cls.upgrades = (
            release_reading_expectations(REPOSITORY)
        )
        fixture = BuildFixtureCase()
        fixture.setUp()
        cls.addClassCleanup(fixture.doCleanups)
        fixture.write(fixture.source / "README.md", (
            '# Fixture documentation\n\n'
            '[Jump to disclosure](#inside) [Jump to café](#caf%C3%A9)\n\n'
            '<details><summary>Closed disclosure</summary>\n\n'
            '## Inside\n\nDisclosure body.\n\n</details>\n\n'
            '## Café\n\nUnicode target.\n\n'
            '```text\n' + 'long_unbroken_code_' * 100 + '\n```\n\n'
            '| Name | Wide value |\n| --- | --- |\n| Example | ' + 'wide_column_' * 100 + ' |\n\n'
            + '\n\n'.join('Readable paragraph. ' * 15 for _ in range(16)) + '\n'
        ))
        fixture.complete_shell()
        website_build.build(fixture.source, "working_tree", fixture.boundary, fixture.output)
        cls.fixture_origin = serve(fixture.output, cls.addClassCleanup)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 390, "height": 900})
        self.addCleanup(self.context.close)
        # External availability is outside this local shell step. No remote fetch
        # is required to establish native external-link behavior.
        self.context.route("https://**/*", lambda route: route.fulfill(status=200, body="External destination"))
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("requestfailed", lambda request: self.errors.append(request.url)
                     if request.url.startswith("http://127.0.0.1:") else None)
        self.page.on("response", lambda response: self.errors.append(f"{response.status} {response.url}")
                     if response.status >= 400 and response.url.startswith("http://127.0.0.1:")
                     and not response.url.endswith("/favicon.ico") else None)
        self.addCleanup(lambda: self.assertEqual(self.errors, []))

    def goto(self, path="/", fixture=False):
        if fixture and path.startswith("/") and (path == "/" or path.startswith("/#")):
            path = "/guides/overview/" + path[1:]
        self.page.goto((self.fixture_origin if fixture else self.corpus_origin) + path)

    def assert_focus(self, selector):
        self.assertTrue(self.page.locator(selector).evaluate("element => element === document.activeElement"), selector)

    def assert_visible_focus(self, selector):
        style = self.page.locator(selector).evaluate("element => {const s=getComputedStyle(element); return [s.outlineStyle,s.outlineWidth,s.outlineColor]}")
        self.assertEqual(style, ["solid", "3px", "rgb(56, 122, 214)"])

    def test_representative_pages_responsive_shell(self):
        routes = ("/", "/skills/turtle-engineer-execute/", "/guides/engineering/", "/releases/v2_0_0/",
                  "/getting_started/", "/getting_started/existing/")
        for width in (320, 390, 760, 761, 768, 1024, 1080, 1081, 1440):
            self.page.set_viewport_size({"width": width, "height": 900})
            for route in routes:
                with self.subTest(width=width, route=route):
                    self.goto(route)
                    metrics = self.page.evaluate("""() => {
                      const box = s => document.querySelector(s).getBoundingClientRect();
                      const style = s => getComputedStyle(document.querySelector(s));
                      const main=box('main'), rail=box('#site_navigation'), footer=box('.footer-inner');
                      const groups=[...document.querySelectorAll('.footer-groups > div')].map(e=>e.getBoundingClientRect().toJSON());
                      return {overflow:document.documentElement.scrollWidth-innerWidth,
                        main:main.toJSON(),rail:rail.toJSON(),footer:footer.toJSON(),groups,
                        railPosition:style('#site_navigation').position,gutter:parseFloat(style('main').paddingLeft),
                        menu:!document.querySelector('.menu-button').hidden,
                        sidebarHidden:document.querySelector('#site_navigation').hidden,
                        targets:[...document.querySelectorAll('.topic-links a,.footer-groups a,.footer-bottom a,.menu-button')]
                          .filter(e=>e.getClientRects().length).map(e=>e.getBoundingClientRect().height)};
                    }""")
                    self.assertLessEqual(metrics["overflow"], 1)
                    self.assertLessEqual(metrics["main"]["width"], 900)
                    self.assertEqual(metrics["main"]["width"], metrics["footer"]["width"])
                    self.assertTrue(all(height >= 44 for height in metrics["targets"]))
                    self.assertEqual(metrics["menu"], width <= 760)
                    self.assertEqual(metrics["sidebarHidden"], width <= 760)
                    self.assertEqual(metrics["gutter"], 20 if width <= 760 else 28 if width <= 1080 else 44)
                    if width > 760:
                        self.assertEqual(metrics["rail"]["width"], 230 if width <= 1080 else 264)
                        self.assertEqual(metrics["railPosition"], "sticky")
                        self.assertGreaterEqual(metrics["main"]["x"], metrics["rail"]["right"])
                        self.page.locator("footer").scroll_into_view_if_needed()
                        self.assertAlmostEqual(self.page.locator("#site_navigation").bounding_box()["y"], 0, delta=1)
                    else:
                        learn, workflows, project = metrics["groups"]
                        self.assertAlmostEqual(learn["y"], workflows["y"], delta=1)
                        self.assertGreater(project["y"], learn["y"])
                        self.assertGreater(project["width"], learn["width"])
                    credit = self.page.locator(".footer-credit")
                    credit.scroll_into_view_if_needed()
                    box = credit.bounding_box()
                    self.assertGreaterEqual(box["x"], 0)
                    self.assertLessEqual(box["x"] + box["width"], width + 1)
                    self.page.keyboard.press("Tab")
                    credit.focus()
                    self.assert_visible_focus(".footer-credit")

    def test_wordmark_preserves_source_proportions_and_approved_crop(self):
        # The approved requirement is the unchanged raster's intrinsic ratio,
        # which need not equal the nominal HTML width/height attributes.
        png = (REPOSITORY / "assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png").read_bytes()
        intrinsic = list(struct.unpack(">II", png[16:24]))
        for width in (320, 390, 768, 1024, 1440):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.goto()
                logos = self.page.locator(".wordmark").evaluate_all("""elements => elements.filter(e=>e.getClientRects().length).map(e=>{
                  const b=e.getBoundingClientRect(), img=e.querySelector('img'), i=img.getBoundingClientRect();
                  return {w:b.width,h:b.height,iw:i.width,ih:i.height,offset:b.top-i.top,
                    natural:[img.naturalWidth,img.naturalHeight],overflow:getComputedStyle(e).overflow};})""")
                self.assertEqual(len(logos), 2)
                self.assertEqual(logos[0]["w"], 176 if width <= 760 else 178 if width <= 1080 else 200)
                self.assertEqual(logos[1]["w"], 184)
                for logo in logos:
                    self.assertEqual(logo["natural"], intrinsic)
                    self.assertAlmostEqual(logo["w"] / logo["h"], 512 / 104, delta=.01)
                    self.assertAlmostEqual(logo["iw"] / logo["ih"], intrinsic[0] / intrinsic[1], delta=.01)
                    self.assertAlmostEqual(logo["offset"] / logo["w"], 54 / 512, delta=.001)
                    self.assertEqual(logo["overflow"], "hidden")

    def test_landing_reflows_and_keeps_checkpoint_emphasis(self):
        for width in (320, 390, 760, 761, 768, 1024, 1080, 1081, 1440):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.goto()
                layout = self.page.evaluate("""() => {
                  const box=s=>document.querySelector(s).getBoundingClientRect().toJSON();
                  const columns=s=>getComputedStyle(document.querySelector(s)).gridTemplateColumns.split(' ').length;
                  return {welcome:box('.home-welcome'), workflow:box('.home-step-card'),
                    intro:box('#home_intro'), poster:box('.home-video-poster'),
                    videoLink:box('.home-video-actions a'),
                    stageColumns:columns('.home-stages'), cardColumns:columns('#guides .home-cards'),
                    overflow:document.documentElement.scrollWidth-innerWidth,
                    highlight:getComputedStyle(document.querySelector('.home-understanding')).backgroundColor};
                }""")
                self.assertLessEqual(layout["overflow"], 1)
                self.assertEqual(self.page.locator("main h1").count(), 1)
                self.assertEqual(self.page.locator(".home-stages strong").all_text_contents(),
                                 ["Execute", "Verify", "Engineer checkpoint", "Test"])
                self.assertEqual(self.page.locator(".home-understanding strong").inner_text(), "Engineer checkpoint")
                self.assertEqual(layout["highlight"], "rgb(192, 237, 102)")
                self.assertEqual(layout["stageColumns"], 2 if 760 < width <= 1080 else 1)
                self.assertEqual(layout["cardColumns"], 2 if width > 1080 else 1)
                poster = self.page.locator(".home-video-poster")
                self.assertEqual(poster.get_attribute("src"), "/assets/turtle_ai_youtube_thumbnail.jpg")
                self.assertIn("understand every change", (poster.get_attribute("alt") or "").lower())
                self.assertEqual(poster.evaluate("img => [img.naturalWidth, img.naturalHeight]"), [1280, 720])
                poster_box, intro_box, video_link = layout["poster"], layout["intro"], layout["videoLink"]
                self.assertAlmostEqual(poster_box["width"], intro_box["width"], delta=2)
                self.assertAlmostEqual(poster_box["width"] / poster_box["height"], 16 / 9, delta=.01)
                self.assertGreaterEqual(poster_box["left"], intro_box["left"])
                self.assertLessEqual(poster_box["right"], intro_box["right"])
                self.assertGreaterEqual(video_link["top"], poster_box["bottom"])
                self.assertGreaterEqual(video_link["left"], intro_box["left"])
                self.assertLessEqual(video_link["right"], intro_box["right"])
                self.assertGreaterEqual(video_link["height"], 44)
                if width > 1080:
                    self.assertGreaterEqual(layout["workflow"]["x"], layout["welcome"]["right"])
                    self.assertAlmostEqual(layout["workflow"]["y"], layout["welcome"]["y"], delta=1)
                else:
                    self.assertGreaterEqual(layout["workflow"]["y"], layout["welcome"]["bottom"])

    def test_landing_links_support_keyboard_and_native_no_javascript_reading(self):
        from playwright.sync_api import expect

        youtube_requests = []

        def record_youtube_request(request):
            if is_youtube_request(request):
                youtube_requests.append(request.url)

        self.page.on("request", record_youtube_request)
        jump = '.home-primary-actions a[href="#intro_video"]'
        destinations = (
            ('.home-primary-actions a[href="#get_started"]', "/#get_started", "#get_started"),
            (jump, "/#intro_video", "#intro_video"),
            ('.home-actions a[href="#guides"]', "/#guides", "#guides"),
            (".home-understanding-link", "/guides/overview/#why-understanding-is-a-gate", "#why-understanding-is-a-gate"),
            ("#guides .home-card:first-child > a", "/guides/design/", "main h1"),
            ("#guides .home-card:last-child > a", "/guides/engineering/", "main h1"),
            (".home-release-card a", self.release_route, "main h1"),
            ("#releases > a", "/guides/overview/", "main h1"),
        )
        for selector, destination, target in destinations:
            with self.subTest(selector=selector):
                self.goto()
                if selector == jump:
                    self.assertEqual(youtube_requests, [])
                    self.assertEqual(self.page.get_by_role("link", name="Watch intro (2:20)", exact=True)
                                     .get_attribute("href"), "#intro_video")
                    self.assertGreaterEqual(self.page.locator(jump).bounding_box()["height"], 44)
                self.page.locator(selector).focus()
                self.assert_visible_focus(selector)
                self.page.keyboard.press("Enter")
                self.page.wait_for_url(self.corpus_origin + destination)
                self.assertTrue(self.page.locator(target).is_visible())
                if "#" in destination:
                    self.assert_focus(target)
                if selector == jump:
                    heading = self.page.get_by_role("heading", name="Watch the Turtle AI introduction", exact=True)
                    expect(heading).to_be_in_viewport()
                    self.assert_visible_focus(target)
                    self.assertEqual(youtube_requests, [])
        for width, label, path in ((320, "Existing project", "existing"), (1440, "New repository", "new")):
            with self.subTest(no_javascript=width, path=path):
                context = self.browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
                try:
                    context.route("https://**/*", lambda route: route.fulfill(status=200, body="External destination"))
                    page = context.new_page()
                    page.goto(self.corpus_origin)
                    self.assertEqual(page.locator("main h1").count(), 1)
                    self.assertEqual(page.locator(".home-stages strong").all_text_contents(),
                                     ["Execute", "Verify", "Engineer checkpoint", "Test"])
                    self.assertTrue(page.locator("#site_navigation").is_visible())
                    poster = page.locator(".home-video-poster")
                    self.assertTrue(poster.is_visible())
                    self.assertEqual(poster.evaluate("img => img.naturalWidth"), 1280)
                    expect(page.get_by_role("button", name="Play intro (2:20)", exact=True)).to_be_hidden()
                    expect(page.locator(".home-video iframe")).to_have_count(0)
                    page.locator(jump).click()
                    page.wait_for_url(self.corpus_origin + "/#intro_video")
                    fallback = page.get_by_role("link", name="Watch on YouTube", exact=True)
                    self.assertTrue(fallback.is_visible())
                    self.assertEqual(fallback.get_attribute("href"), INTRO_VIDEO_URL)
                    fallback.click()
                    page.wait_for_url(INTRO_VIDEO_URL)
                    page.go_back()
                    page.locator('.home-primary-actions a[href="#get_started"]').click()
                    page.wait_for_url(self.corpus_origin + "/#get_started")
                    self.assertTrue(page.locator("#get_started").is_visible())
                    self.assertFalse(page.locator("#get_started .setup-form").is_visible())
                    link = page.get_by_role("navigation", name="Setup guides").get_by_role("link", name=label)
                    link.press("Enter")
                    page.wait_for_url(self.corpus_origin + f"/getting_started/{path}/")
                    self.assertTrue(page.locator(".setup-guide h1").is_visible())
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                finally:
                    context.close()

    def test_intro_player_loads_on_pointer_touch_and_keyboard_activation(self):
        from playwright.sync_api import expect

        for activation, width in (("pointer", 1440), ("touch", 320), ("keyboard", 390)):
            with self.subTest(activation=activation), self.browser.new_context(
                viewport={"width": width, "height": 900}, has_touch=activation == "touch",
            ) as context:
                context.set_default_timeout(5000)
                context.route("https://**/*", lambda route: route.abort())
                context.route(INTRO_PLAYER_URL, lambda route: route.fulfill(
                    content_type="text/html", body="<button>Player control</button>",
                ))
                page = context.new_page()
                requests = []
                page.on("request", lambda request: requests.append(request.url) if is_youtube_request(request) else None)
                page.goto(self.corpus_origin)
                self.assertEqual(requests, [])
                page.get_by_role("link", name="Watch intro (2:20)", exact=True).click()
                page.wait_for_url(self.corpus_origin + "/#intro_video")
                section = page.locator(".home-video")
                heading = section.get_by_role("heading")
                player = section.locator("iframe")
                play = section.get_by_role("button", name="Play intro (2:20)", exact=True)
                fallback = section.get_by_role("link", name="Watch on YouTube", exact=True)
                expect(player).to_have_count(0)
                self.assertEqual(requests, [])
                self.assertGreaterEqual(play.bounding_box()["height"], 44)

                with page.expect_request(INTRO_PLAYER_URL):
                    if activation == "touch":
                        play.tap()
                    elif activation == "keyboard":
                        page.keyboard.press("Tab")
                        expect(play).to_be_focused()
                        page.keyboard.press("Enter")
                    else:
                        play.click()

                expect(player).to_have_count(1)
                expect(player).to_have_attribute("title", "Turtle AI introduction video")
                expect(player).to_have_attribute("src", INTRO_PLAYER_URL)
                expect(section.locator(".home-video-poster")).to_have_count(0)
                expect(play).to_be_hidden()
                expect(heading).to_be_focused()
                expect(fallback).to_be_visible()
                expect(fallback).to_have_attribute("href", INTRO_VIDEO_URL)
                self.assertEqual(requests, [INTRO_PLAYER_URL])

                card = section.locator(".home-video-card").bounding_box()
                bounds = player.bounding_box()
                self.assertGreaterEqual(bounds["width"], 200)
                self.assertGreaterEqual(bounds["height"], 200)
                self.assertGreaterEqual(bounds["x"], card["x"])
                self.assertLessEqual(bounds["x"] + bounds["width"], card["x"] + card["width"])
                self.assertGreaterEqual(fallback.bounding_box()["height"], 44)
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth"))

                control = section.frame_locator("iframe").get_by_role("button", name="Player control")
                expect(control).to_be_visible()
                if activation == "keyboard":
                    page.keyboard.press("Tab")
                    expect(control).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(fallback).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(control).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(fallback).to_be_focused()
                    for shortcut in ("Control+k", "Meta+k"):
                        fallback.focus()
                        page.keyboard.press(shortcut)
                        expect(page.get_by_role("searchbox", name="Search the documentation")).to_be_focused()

    def test_intro_video_link_works_when_player_request_is_blocked(self):
        from playwright.sync_api import expect

        self.page.route(INTRO_PLAYER_URL, lambda route: route.abort("blockedbyclient"))
        self.goto()
        play = self.page.get_by_role("button", name="Play intro (2:20)", exact=True)
        with self.page.expect_event("requestfailed", predicate=lambda request: request.url == INTRO_PLAYER_URL):
            play.click()
        fallback = self.page.get_by_role("link", name="Watch on YouTube", exact=True)
        expect(fallback).to_be_visible()
        fallback.click()
        self.page.wait_for_url(INTRO_VIDEO_URL)

    def test_setup_choosers_require_a_choice_and_preview_both_paths(self):
        choices = (
            ("existing", "An existing project", "Open your existing project in Codex."),
            ("new", "A new repository", "Create a Git repository and open it in Codex."),
        )
        for entry in ("/#get_started", "/getting_started/"):
            for path, label, first_step in choices:
                with self.subTest(entry=entry, path=path):
                    self.goto(entry)
                    form = self.page.locator(".setup-form")
                    preview = form.locator(".setup-preview")
                    submit = form.get_by_role("button", name="Open my setup guide")
                    radio = form.get_by_role("radio", name=label)
                    checked = form.locator("input:checked")
                    self.assertTrue(form.is_visible())
                    self.assertEqual(checked.count(), 0)
                    self.assertFalse(preview.is_visible())

                    submit.press("Enter")
                    self.assertEqual(self.page.url, self.corpus_origin + entry)
                    self.assertTrue(radio.evaluate("input => input.validity.valueMissing"))
                    self.assert_focus('.setup-form input[value="existing"]')
                    self.assertFalse(preview.is_visible())

                    radio.press("Space")
                    self.assertEqual(checked.count(), 1)
                    self.assertEqual(checked.get_attribute("value"), path)
                    self.assertTrue(preview.is_visible())
                    self.assertEqual(preview.locator("li").first.inner_text(), first_step)
                    self.assertEqual(self.page.url, self.corpus_origin + entry)

                    submit.press("Enter")
                    self.page.wait_for_url(self.corpus_origin + f"/getting_started/{path}/")
                    self.assertTrue(self.page.locator(".setup-guide h1").is_visible())

    def test_setup_guide_disclosures_work_by_keyboard_at_phone_width(self):
        path = "/getting_started/existing/"
        for javascript in (True, False):
            with self.subTest(javascript=javascript):
                context = self.browser.new_context(java_script_enabled=javascript,
                                                   viewport={"width": 320, "height": 900})
                try:
                    page = context.new_page()
                    page.set_default_timeout(5000)
                    page.goto(self.corpus_origin + path)
                    stages = page.locator(".setup-guide > details")
                    opened = page.locator(".setup-guide > details[open]")
                    self.assertEqual(stages.count(), 5)
                    self.assertEqual(opened.locator(":scope > summary > [id]").evaluate_all(
                        "headings => headings.map(heading => heading.id)"), ["prepare-your-project"])

                    install = stages.filter(has=page.locator("#install-turtle-in-your-project"))
                    install.locator(":scope > summary").press("Enter")
                    manual = install.locator("details")
                    self.assertFalse(manual.evaluate("details => details.open"))
                    manual.locator("summary").press("Enter")
                    self.assertTrue(manual.evaluate("details => details.open"))

                    foundation = "#set-up-your-project-foundation"
                    if javascript:
                        stage_links = page.get_by_role("navigation", name="Setup stages")
                        stage_links.get_by_role("link", name="Set Up Your Project Foundation").press("Enter")
                        page.wait_for_url(self.corpus_origin + path + foundation)
                        page.wait_for_function("document.activeElement.id === 'set-up-your-project-foundation'")
                    else:
                        stages.filter(has=page.locator(foundation)).locator(":scope > summary").press("Enter")
                    self.assertEqual(opened.locator(":scope > summary > [id]").evaluate_all(
                        "headings => headings.map(heading => heading.id)"),
                        ["prepare-your-project", "install-turtle-in-your-project", "set-up-your-project-foundation"])
                    self.assertTrue(manual.evaluate("details => details.open"))
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                finally:
                    context.close()

    def test_setup_prerequisite_fragment_keeps_the_current_sidebar_topic(self):
        for javascript in (True, False):
            with self.subTest(javascript=javascript):
                context = self.browser.new_context(java_script_enabled=javascript)
                try:
                    page = context.new_page()
                    page.set_default_timeout(5000)
                    page.goto(self.corpus_origin + "/getting_started/#before-you-start")
                    topics = page.get_by_role("navigation", name="Documentation topics")
                    self.assertEqual(topics.locator('a[aria-current="page"]').all_text_contents(), ["Get started"])
                    self.assertTrue(page.locator("#before-you-start").is_visible())
                    if javascript:
                        page.wait_for_function("document.activeElement.id === 'before-you-start'")
                    else:
                        self.assertFalse(page.locator(".setup-form").is_visible())
                        guides = page.get_by_role("navigation", name="Setup guides")
                        self.assertTrue(guides.get_by_role("link", name="Existing project").is_visible())
                        self.assertTrue(guides.get_by_role("link", name="New repository").is_visible())
                finally:
                    context.close()

    def test_long_code_and_tables_stay_inside_reading_area(self):
        for width in (320, 390, 768, 1024, 1440):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.goto(fixture=True)
                self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                for selector in ("main pre", "main table"):
                    self.assertTrue(self.page.locator(selector).evaluate_all("elements => elements.length>0 && elements.every(e => {const b=e.getBoundingClientRect(), m=e.closest('main').getBoundingClientRect();return b.left>=m.left && b.right<=m.right && getComputedStyle(e).overflowX==='auto'})"))
                self.assertTrue(self.page.locator("main pre").evaluate("e=>e.scrollWidth>e.clientWidth"))

    def test_workflow_guides_follow_keyboard_links_at_phone_width(self):
        viewport = {"width": 320, "height": 900}
        self.page.set_viewport_size(viewport)
        native = self.browser.new_context(java_script_enabled=False, viewport=viewport)
        self.addCleanup(native.close)
        design = "/guides/design/"
        engineering = "/guides/engineering/"
        build = "build-one-plan-step-at-a-time"
        resume = "resume-existing-work"

        for page in (self.page, native.new_page()):
            scripted = page is self.page
            with self.subTest(javascript=scripted):
                page.set_default_timeout(5000)
                page.goto(self.corpus_origin + "/#guides")
                page.locator(f'#guides a[href="{design}"]').press("Enter")
                page.wait_for_url(self.corpus_origin + design)
                contents = page.get_by_role("navigation", name="On this page")
                summary = page.locator(".article-contents summary")
                summary.press("Enter")
                self.assertFalse(contents.is_visible())
                self.assertTrue(page.locator("h2#planning-handoff").is_visible())
                summary.press("Space")
                contents.get_by_role("link", name="Planning Handoff").press("Enter")
                page.wait_for_url(self.corpus_origin + design + "#planning-handoff")
                if scripted:
                    page.wait_for_function("document.activeElement.id === 'planning-handoff'")
                    self.assert_visible_focus("#planning-handoff")

                for anchor in (build, resume):
                    destination = engineering + "#" + anchor
                    page.locator(f'.workflow-jumps a[href="{destination}"]').press("Enter")
                    page.wait_for_url(self.corpus_origin + destination)
                    self.assertTrue(page.locator(f"h2#{anchor}").is_visible())
                    if scripted:
                        page.wait_for_function("id => document.activeElement.id === id", arg=anchor)
                    if anchor == build:
                        region = page.get_by_role("region", name="Implementation loop for one plan step")
                        self.assertTrue(region.get_by_role("table").is_visible())
                        self.assertTrue(region.evaluate("""element => {
                            const region = element.getBoundingClientRect();
                            const article = element.closest("article").getBoundingClientRect();
                            return region.left >= article.left && region.right <= article.right;
                        }"""))
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                    if anchor == build:
                        page.goto(self.corpus_origin + design)

    def test_release_primary_links_meet_approved_target_height(self):
        # Release direction A specifies a 46px minimum for primary links.
        for width in (320, 1440):
            self.page.set_viewport_size({"width": width, "height": 900})
            for route in ("/", "/releases/"):
                with self.subTest(width=width, route=route):
                    self.goto(route)
                    link = self.page.get_by_role("link", name=f"Read {self.release_version} release notes")
                    self.assertEqual(link.get_attribute("href"), self.release_route)
                    self.assertGreaterEqual(link.bounding_box()["height"], 46)

    def test_release_upgrade_links_focus_the_article_headings(self):
        self.page.set_viewport_size({"width": 320, "height": 900})
        self.goto()
        self.page.get_by_role("link", name="All release notes").press("Enter")
        self.page.wait_for_url(self.corpus_origin + "/releases/#release_history")
        self.page.wait_for_function("document.activeElement.id === 'release_history'")
        self.assert_visible_focus("#release_history")

        _, upgrade = self.upgrades[-1]
        upgrade_anchor = upgrade.split("#", 1)[1]
        self.page.get_by_role("link", name=f"Upgrade to {self.release_version}").press("Enter")
        self.page.wait_for_url(self.corpus_origin + upgrade)
        self.page.wait_for_function("id => document.activeElement.id === id", arg=upgrade_anchor)
        self.assert_visible_focus(f"#{upgrade_anchor}")

        contents = self.page.get_by_role("navigation", name="On this page")
        label = {"compatibility-and-limits": "Compatibility and limits", "breaking-changes": "Breaking changes"}
        contents.get_by_role("link", name=label[self.compatibility_anchor]).press("Enter")
        self.page.wait_for_url(f"{self.corpus_origin}{self.release_route}#{self.compatibility_anchor}")
        self.assert_focus(f"#{self.compatibility_anchor}")

    def test_upgrade_reading_routes_work_without_javascript(self):
        context = self.browser.new_context(java_script_enabled=False, viewport={"width": 320, "height": 900})
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.goto(self.corpus_origin + "/upgrades/")
        self.assertCountEqual(
            page.locator("main details summary").all_text_contents(),
            [f"From {started_on}" for started_on, _ in self.upgrades],
        )
        for index, (started_on, _) in enumerate(self.upgrades):
            with self.subTest(started_on=started_on):
                route = page.locator("main details").filter(has_text=f"From {started_on}")
                summary = route.locator("summary")
                self.assertFalse(route.get_by_role("link").first.is_visible())
                summary.press("Enter")
                self.assertEqual(route.get_by_role("link").evaluate_all("links => links.map(link => link.pathname + link.hash)"),
                                 [href for _, href in self.upgrades[index:]])
                summary.press("Space")
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)

        page.get_by_text("From v1.1.0", exact=True).press("Enter")
        page.get_by_role("link", name="Upgrade to v2.0.0", exact=True).press("Enter")
        page.wait_for_url(self.corpus_origin + dict(self.upgrades)["v1.1.0"])
        self.assertTrue(page.locator("#upgrade-from-v110").is_visible())
        region = page.locator('[role="region"][aria-label="Breaking changes"]')
        self.assertTrue(region.get_by_role("table").is_visible())
        self.assertEqual(region.get_attribute("tabindex"), "0")
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)

    def test_prompt_copy_reports_the_clipboard_result_on_each_surface(self):
        from playwright.sync_api import expect

        self.context.add_init_script("""
            window.testClipboard = {};
            Object.defineProperty(navigator, "clipboard", {
                value: {
                    writeText(text) {
                        window.testClipboard.text = text;
                        return new Promise((resolve, reject) => {
                            window.testClipboard.finish = success => {
                                if (success) resolve();
                                else reject(new Error("Clipboard denied"));
                            };
                        });
                    }
                }
            });
        """)
        native = self.browser.new_context(java_script_enabled=False)
        self.addCleanup(native.close)
        native_page = native.new_page()
        install = 'details:has(h2#install-turtle-in-your-project)'
        surfaces = (
            ("/guides/design/", 'section[aria-labelledby="getting-started"]', "pre code"),
            ("/getting_started/existing/", install, "pre code"),
            ("/skills/turtle-design-audit/", 'section[aria-labelledby="skill_prompt"]', "pre.skill-prompt code"),
        )
        for path, section, code_selector in surfaces:
            with self.subTest(surface=path):
                self.goto(path)
                native_page.goto(self.corpus_origin + path)
                if section == install:
                    for page in (self.page, native_page):
                        page.locator(f"{install} > summary").press("Enter")
                block = self.page.locator(section).locator("[data-copy-prompt]").first
                code = block.locator(code_selector)
                self.assertTrue(code.is_visible())
                displayed = code.text_content()
                self.assertGreater(len(displayed.splitlines()), 1)
                button = block.get_by_role("button", name="Copy prompt")
                status = block.get_by_role("status")
                for success, message in (
                    (True, "Prompt copied."),
                    (False, "Clipboard unavailable. Select and copy the prompt manually."),
                ):
                    button.press("Enter")
                    self.assertEqual(self.page.evaluate("window.testClipboard.text"), displayed)
                    self.assertEqual(status.text_content(), "")
                    self.page.evaluate("success => window.testClipboard.finish(success)", success)
                    expect(status).to_have_text(message)
                self.assertEqual(code.text_content(), displayed)

                native_block = native_page.locator(section).locator("[data-copy-prompt]").first
                native_code = native_block.locator(code_selector)
                self.assertTrue(native_code.is_visible())
                self.assertEqual(native_code.text_content(), displayed)
                self.assertFalse(native_block.get_by_role("button", name="Copy prompt").is_visible())

    def test_catalog_and_reference_keyboard_journey(self):
        self.page.set_viewport_size({"width": 320, "height": 900})
        self.goto()
        audit = "/skills/turtle-design-audit/"
        destinations = (
            ('#skills a[href="/skills/#engineering"]', "/skills/#engineering", "#engineering"),
            ('.catalog-jumps a[href="#design"]', "/skills/#design", "#design"),
            (f'.catalog-rows a[href="{audit}"]', audit, None),
        )
        for selector, path, target in destinations:
            with self.subTest(destination=path):
                if path == "/skills/#design":
                    # Let the same-page hashchange finish moving focus before opening the row.
                    self.page.evaluate("""() => {
                        window.catalogJumpComplete = false;
                        window.addEventListener("hashchange", () => {
                            window.catalogJumpComplete = true;
                        }, {once: true});
                    }""")
                link = self.page.locator(selector)
                link.focus()
                self.assert_visible_focus(selector)
                link.press("Enter")
                self.page.wait_for_url(self.corpus_origin + path)
                if path == "/skills/#design":
                    self.page.wait_for_function("window.catalogJumpComplete")
                if target:
                    self.assert_focus(target)

        contents = self.page.locator(".skill-contents summary")
        contents.press("Enter")
        contents_navigation = self.page.get_by_role("navigation", name="On this page")
        self.assertFalse(contents_navigation.is_visible())
        contents.press("Space")
        self.assertTrue(contents_navigation.is_visible())
        prompt_link = ".skill-contents a[href='#skill_prompt']"
        self.page.locator(prompt_link).focus()
        self.assert_visible_focus(prompt_link)
        self.page.keyboard.press("Enter")
        self.page.wait_for_url(self.corpus_origin + audit + "#skill_prompt")
        self.assert_focus("#skill_prompt")
        self.assertEqual(
            self.page.locator(".skill-prompt code").text_content(),
            "$turtle-design-audit Audit the existing contact form on my portfolio for keyboard accessibility.\n"
            "Use feature_slug: contact_form. Inspect the contact page and its frontend files.",
        )

    def test_catalog_and_long_reference_content_reflow(self):
        for width in (320, 390, 768, 1024, 1440):
            self.page.set_viewport_size({"width": width, "height": 900})
            for route in ("/skills/", "/skills/turtle-design-audit/", "/skills/turtle-engineer-plan-step-update/"):
                with self.subTest(width=width, route=route):
                    self.goto(route)
                    self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                    if route == "/skills/turtle-design-audit/":
                        prompt = self.page.locator(".skill-prompt")
                        self.assertTrue(prompt.evaluate("e => e.scrollWidth <= e.clientWidth + 1"))

    def test_catalog_supporting_references_work_without_javascript(self):
        context = self.browser.new_context(java_script_enabled=False, viewport={"width": 320, "height": 900})
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(5000)
        skill = "/skills/turtle-ci-cd/"
        reference = skill + "references/setup_specification/"
        page.goto(self.corpus_origin + "/skills/")
        page.locator(f'.catalog-rows a[href="{skill}"]').press("Enter")
        page.wait_for_url(self.corpus_origin + skill)
        page.get_by_role("link", name="Scope and source", exact=True).press("Enter")
        page.wait_for_url(self.corpus_origin + skill + "#skill_source")
        supporting_link = page.get_by_role("link", name="Setup specification", exact=True)
        self.assertEqual(supporting_link.get_attribute("href"), reference)
        supporting_link.press("Enter")
        page.wait_for_url(self.corpus_origin + reference)
        self.assertTrue(page.locator("main h1").is_visible())
        page.get_by_role("navigation", name="Breadcrumb").get_by_role("link", name="turtle-ci-cd").press("Enter")
        page.wait_for_url(self.corpus_origin + skill)

    def test_keyboard_menu_topic_navigation_escape_and_resize_focus(self):
        self.goto()
        menu = self.page.get_by_role("button", name="Menu", exact=True)
        menu.focus()
        self.page.keyboard.press("Enter")
        self.assertEqual(menu.get_attribute("aria-expanded"), "true")
        self.page.keyboard.press("Tab")
        self.assert_focus(".topic-links a:first-child")
        self.assert_visible_focus(".topic-links a:first-child")
        self.page.keyboard.press("Tab")
        self.page.keyboard.press("Enter")
        self.page.wait_for_url("**/#get_started")
        self.assert_focus("#get_started")
        self.assertEqual(menu.get_attribute("aria-expanded"), "false")
        self.page.wait_for_function("document.querySelector('.topic-links [aria-current]').textContent==='Get started'")
        self.assertEqual(self.page.locator('.topic-links [aria-current]').inner_text(), "Get started")
        menu.focus()
        self.page.keyboard.press("Space")
        self.page.keyboard.press("Tab")
        self.page.keyboard.press("Escape")
        self.assert_focus(".menu-button")
        self.assertEqual(menu.get_attribute("aria-expanded"), "false")
        menu.press("Enter")
        self.page.get_by_role("navigation", name="Documentation topics").get_by_role("link", name="Workflow guides").focus()
        self.page.keyboard.press("Enter")
        self.page.wait_for_url("**/#guides")
        self.assert_focus("#guides")
        self.assertEqual(menu.get_attribute("aria-expanded"), "false")
        self.page.wait_for_function("document.querySelector('.topic-links [aria-current]').textContent==='Workflow guides'")
        self.assertEqual(self.page.locator('.topic-links [aria-current]').inner_text(), "Workflow guides")

    def test_resize_keeps_focus_out_of_hidden_navigation(self):
        self.goto("/guides/workflow/")
        menu = self.page.get_by_role("button", name="Menu", exact=True)
        self.page.set_viewport_size({"width": 761, "height": 900})
        self.page.wait_for_function("document.querySelector('.menu-button').hidden && !document.querySelector('aside').hidden")
        self.page.locator(".topic-links a").first.focus()
        self.assert_focus(".topic-links a:first-child")
        self.page.set_viewport_size({"width": 760, "height": 900})
        self.page.wait_for_function("document.activeElement.matches('.menu-button')")
        self.assertFalse(self.page.locator("aside").is_visible())
        self.page.set_viewport_size({"width": 761, "height": 900})
        self.page.wait_for_function("document.activeElement.matches('.topic-links [aria-current]')")
        self.assertTrue(self.page.locator("aside").is_visible())
        self.assertFalse(menu.is_visible())

    def test_skip_anchors_history_disclosure_and_repeated_back_to_top(self):
        self.goto(fixture=True)
        self.page.keyboard.press("Tab")
        self.assert_focus(".skip-link")
        self.assert_visible_focus(".skip-link")
        self.page.keyboard.press("Enter")
        self.assert_focus("#site_content")
        self.page.get_by_role("link", name="Jump to disclosure").click()
        self.page.wait_for_url("**/#inside")
        self.assert_focus("#inside")
        self.assertTrue(self.page.locator("details").evaluate("e=>e.open"))
        self.page.get_by_role("link", name="Jump to café").click()
        self.page.wait_for_url("**/#caf%C3%A9")
        self.assert_focus("#café")
        self.page.go_back()
        self.page.wait_for_function("document.activeElement.id==='inside'")
        self.page.go_forward()
        self.page.wait_for_function("document.activeElement.id==='café'")
        for _ in range(2):
            self.page.get_by_role("link", name="Back to top").click()
            self.assert_focus("#site_content")
            self.assertLess(self.page.locator("main").bounding_box()["y"], 40)
            self.assert_visible_focus("#site_content")
        self.goto("/#inside", fixture=True)
        self.assert_focus("#inside")
        self.assertTrue(self.page.locator("details").evaluate("e=>e.open"))
        # Disclosure remains a native keyboard control too.
        summary = self.page.locator("summary")
        summary.focus()
        summary.press("Enter")
        self.assertFalse(self.page.locator("details").evaluate("e=>e.open"))

    def test_modified_and_external_links_keep_native_behavior(self):
        self.goto(fixture=True)
        link = self.page.get_by_role("link", name="Jump to disclosure")
        # Observe dispatch without invoking OS/browser shortcut behavior. The
        # listener must leave modified events uncancelled and disclosure closed.
        for modifier in ("ctrlKey", "metaKey", "shiftKey", "altKey"):
            result = link.evaluate("""(element, modifier) => {
              const event=new MouseEvent('click',{bubbles:true,cancelable:true,button:0,[modifier]:true});
              let cancelled;const observer=e=>{cancelled=e.defaultPrevented;e.preventDefault()};
              document.addEventListener('click',observer,{once:true});element.dispatchEvent(event);
              return {cancelled,open:document.querySelector('details').open};} """, modifier)
            self.assertEqual(result, {"cancelled": False, "open": False})
        with self.page.expect_popup() as popup_info:
            self.page.locator(".footer-credit").click()
        popup = popup_info.value
        self.addCleanup(popup.close)
        popup.wait_for_load_state()
        self.assertEqual(popup.url, "https://heriberto.codes/")
        self.assertTrue(popup.evaluate("window.opener===null"))
        self.assertEqual(self.page.url, self.fixture_origin + "/guides/overview/")

    def test_search_placement_matching_and_keyboard_navigation(self):
        from playwright.sync_api import expect

        pane = self.page.locator("[data-documentation-search]")
        search = pane.get_by_role("searchbox", name="Search the documentation")
        topics = pane.get_by_role("navigation", name="Suggested pages")
        status = pane.get_by_role("status")
        results = pane.get_by_role("list", name="Search results")
        for width, route, previous, following, shortcut in (
            (390, "/", ".home-video", "#get_started", "Control+k"),
            (1440, "/", ".home-video", "#get_started", "Meta+k"),
            (1440, "/guides/engineering/", "article.workflow-article", None, "Meta+k"),
        ):
            with self.subTest(route=route, width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.goto(route)
                self.assertEqual(pane.count(), 1)
                if route == "/":
                    expect(self.page.locator("#home_intro + .home-video")).to_have_count(1)
                self.assertTrue(pane.evaluate(
                    "(pane, [before, after]) => pane.previousElementSibling?.matches(before) && "
                    "(after ? pane.nextElementSibling?.matches(after) : !pane.nextElementSibling)",
                    [previous, following],
                ))
                expect(topics.get_by_role("link", name="Skill catalog")).to_be_visible()
                self.page.keyboard.press(shortcut)
                expect(search).to_be_focused()
                self.assert_visible_focus("#search_input")
                search.fill("  $TuRtLe-AgEnTs   repository  ")
                reference = results.locator('a[href^="/skills/turtle-agents/#"]')
                expect(reference).to_be_visible()
                expect(reference).to_contain_text("turtle-agents")
                expect(topics).to_be_hidden()

        search.fill("turtle-agents zzturtlemissingword")
        expect(status).to_contain_text("No matching pages")
        expect(results).to_be_hidden()
        expect(topics).to_be_visible()
        clear = pane.get_by_role("button", name="Clear")
        self.page.keyboard.press("Tab")
        expect(clear).to_be_focused()
        self.page.keyboard.press("Enter")
        expect(search).to_have_value("")
        expect(search).to_be_focused()
        expect(status).to_have_text("")
        expect(topics).to_be_visible()

        self.page.set_viewport_size({"width": 390, "height": 900})
        self.goto("/guides/design/", fixture=True)
        self.page.keyboard.press("Control+k")
        search.fill("CaFÉ unicode target")
        expect(status).to_have_text("1 matching page.")
        result = results.get_by_role("link")
        expect(result).to_have_attribute("href", "/guides/overview/#caf%C3%A9")
        expect(result).to_contain_text("Unicode target.")
        self.page.keyboard.press("Tab")
        expect(clear).to_be_focused()
        self.page.keyboard.press("Tab")
        expect(result).to_be_focused()
        self.assert_visible_focus("#search_results a")
        self.page.keyboard.press("Enter")
        self.page.wait_for_url("**/guides/overview/#caf%C3%A9")
        expect(self.page.get_by_role("heading", name="Café", exact=True)).to_be_focused()

    def test_search_reports_loading_and_renders_literal_result_text(self):
        from playwright.sync_api import expect

        pane = self.page.locator("[data-documentation-search]")
        status = pane.get_by_role("status")
        topics = pane.get_by_role("navigation", name="Suggested pages")
        results = pane.locator("#search_results")
        loading = []

        def respond(route):
            loading.append((status.inner_text(), topics.is_visible(), results.is_visible()))
            route.fulfill(json=[{
                "route": "/", "title": "Documentation",
                "sections": [{"fragment": "one-current-documentation-set", "title": "Literal text",
                              "text": "<em>Plain search text</em>"}],
            }])

        self.page.route("**/search_index.json", respond)
        self.goto()
        pane.get_by_role("searchbox").fill("plain search")
        expect(status).to_have_text("1 matching page.")
        self.assertEqual(loading, [("Loading the search index…", True, False)])
        expect(results.get_by_role("link")).to_contain_text("<em>Plain search text</em>")
        expect(results.locator("em")).to_have_count(0)

    def test_search_keeps_topic_links_when_index_is_unavailable(self):
        from playwright.sync_api import expect

        index_url = self.corpus_origin + "/search_index.json"
        pane = self.page.locator("[data-documentation-search]")
        status = pane.get_by_role("status")
        for code, body in ((503, "Service unavailable"), (200, "{broken JSON")):
            with self.subTest(code=code):
                self.page.route(index_url, lambda route: route.fulfill(
                    status=code, content_type="application/json", body=body), times=1)
                self.goto()
                with self.page.expect_response(index_url) as response:
                    pane.get_by_role("searchbox").fill("turtle-agents")
                self.assertEqual(response.value.status, code)
                expect(status).to_contain_text("Search is unavailable")
                expect(pane.locator("#search_results")).to_be_hidden()
                suggestion = pane.get_by_role("navigation", name="Suggested pages").get_by_role(
                    "link", name="Skill catalog")
                suggestion.click()
                self.page.wait_for_url("**/skills/")
                if code >= 400:
                    self.errors.remove(f"{code} {index_url}")
                    # Chromium can cancel the body after the client handles the error status.
                    if index_url in self.errors:
                        self.errors.remove(index_url)
                self.assertEqual(self.errors, [])

    def test_no_javascript_keeps_topics_content_footer_and_native_anchors(self):
        for width in (320, 390, 768, 1440):
            with self.subTest(width=width):
                context = self.browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
                try:
                    page = context.new_page()
                    page.goto(self.fixture_origin + "/guides/overview/")
                    self.assertTrue(page.locator("main h1").is_visible())
                    self.assertFalse(page.get_by_role("button", name="Menu").is_visible())
                    self.assertTrue(page.locator("aside").is_visible())
                    links = page.locator(".topic-links a")
                    self.assertEqual(links.count(), 5)
                    self.assertTrue(all(link.is_visible() for link in links.all()))
                    before = page.evaluate("scrollY")
                    page.locator('.topic-links a[href="/guides/overview/#install-turtle-in-your-project"]').click()
                    page.wait_for_url("**/guides/overview/#install-turtle-in-your-project")
                    # Native fragment scrolling can clamp at the document end;
                    # the target must be in view, not at an invented top offset.
                    page.wait_for_function("scrollY>0")
                    self.assertGreater(page.evaluate("scrollY"), before)
                    target = page.locator("#install-turtle-in-your-project").bounding_box()
                    self.assertGreaterEqual(target["y"], 0)
                    self.assertLess(target["y"] + target["height"], 900)
                    page.locator('.topic-links a[href="/guides/workflow/"]').click()
                    page.wait_for_url("**/guides/workflow/")
                    self.assertTrue(page.locator("main h1").is_visible())
                    page.get_by_role("link", name="Back to top").click()
                    page.wait_for_url("**/#site_content")
                    self.assertTrue(page.locator(".footer-credit").is_visible())
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                    pane = page.locator("[data-documentation-search]")
                    self.assertFalse(pane.get_by_role("searchbox").is_visible())
                    topics = pane.get_by_role("navigation", name="Suggested pages")
                    topics.get_by_role("link", name="Engineering guide").click()
                    page.wait_for_url("**/guides/engineering/")
                    self.assertTrue(page.locator("main h1").is_visible())
                finally:
                    context.close()


class NginxBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        context = Path(temporary.name).resolve() / "context"
        stage_checked_site(context)
        _, _, port = start_website_container(context, cls.addClassCleanup)
        cls.origin = f"http://127.0.0.1:{port}"
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        self.context.set_default_timeout(5000)
        self.page = self.context.new_page()

    def assert_no_csp_violations(self):
        self.assertEqual(self.page.evaluate("window.cspViolations"), [], self.page.url)

    def test_enforced_policy_preserves_reader_journeys(self):
        from playwright.sync_api import expect

        self.context.add_init_script("""
            window.cspViolations = [];
            document.addEventListener("securitypolicyviolation", event => {
                window.cspViolations.push({
                    directive: event.effectiveDirective,
                    disposition: event.disposition,
                    resource: event.blockedURI,
                });
            });
        """)
        badge_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>'
        # Keep the published URL in the policy check without depending on a live badge response.
        self.context.route(WAKATIME_BADGE, lambda route: route.fulfill(
            content_type="image/svg+xml", body=badge_svg,
        ))
        self.context.route(INTRO_PLAYER_URL, lambda route: route.fulfill(
            content_type="text/html", body="<button>Player control</button>",
        ))
        self.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)

        self.page.goto(self.origin + "/")
        expect(self.page.locator(".site-layout")).to_have_css("display", "grid")
        self.page.get_by_role("button", name="Play intro (2:20)", exact=True).click()
        expect(self.page.frame_locator(".home-video iframe").get_by_role("button", name="Player control")).to_be_visible()
        self.assert_no_csp_violations()
        self.page.get_by_role("link", name=re.compile("Read the engineering guide")).click()
        self.page.wait_for_url(self.origin + "/guides/engineering/")
        jump = "#build-one-plan-step-at-a-time"
        self.page.locator(f'a[href="{jump}"]').first.click()
        self.page.wait_for_url(self.origin + "/guides/engineering/" + jump)
        expect(self.page.locator(jump)).to_be_in_viewport()

        search = self.page.get_by_role("searchbox", name="Search the documentation")
        with self.page.expect_response(self.origin + "/search_index.json") as index:
            search.fill("turtle-agents repository")
        self.assertTrue(index.value.ok)
        results = self.page.get_by_role("list", name="Search results")
        result = results.locator('a[href^="/skills/turtle-agents/#"]')
        expect(result).to_be_visible()
        self.assert_no_csp_violations()
        result.click()
        self.page.wait_for_url("**/skills/turtle-agents/#*")

        prompt = self.page.locator('section[aria-labelledby="skill_prompt"] [data-copy-prompt]').first
        prompt.get_by_role("button", name="Copy prompt").click()
        expect(prompt.get_by_role("status")).to_have_text("Prompt copied.")
        self.assertEqual(self.page.evaluate("navigator.clipboard.readText()"),
                         prompt.locator("code").text_content())
        self.assert_no_csp_violations()

        with self.page.expect_response(WAKATIME_BADGE) as badge_response:
            self.page.goto(self.origin + "/guides/overview/")
        self.assertTrue(badge_response.value.ok)
        for source in (WAKATIME_BADGE, "/assets/turtleAI.png"):
            with self.subTest(asset=source):
                image = self.page.locator(f'img[src="{source}"]')
                self.assertGreater(image.evaluate("image => image.naturalWidth"), 0)
        self.assert_no_csp_violations()

        missing = self.page.goto(self.origin + "/missing/")
        self.assertEqual(missing.status, 404)
        expect(self.page.get_by_role("heading", name="Page not found")).to_be_visible()
        self.assert_no_csp_violations()

        # A disallowed data image must be blocked on the custom error page.
        decode_error = self.page.evaluate("""svg => {
            const image = document.createElement("img");
            image.src = "data:image/svg+xml," + encodeURIComponent(svg);
            document.body.append(image);
            return image.decode().then(() => null, error => error.name);
        }""", badge_svg)
        self.assertEqual(decode_error, "EncodingError")
        self.page.wait_for_function("window.cspViolations.length > 0")
        violation, = self.page.evaluate("window.cspViolations")
        self.assertEqual(violation["directive"], "img-src")
        self.assertEqual(violation["disposition"], "enforce")
        self.assertTrue(violation["resource"].startswith("data"), violation)

    def test_nginx_blocks_same_and_cross_origin_framing(self):
        target = self.origin + "/guides/engineering/"
        html = f'<iframe src="{target}"></iframe>'
        parent_file = "frame-parent.html"
        same_origin_parent = f"{self.origin}/{parent_file}"
        self.context.route(same_origin_parent, lambda route: route.fulfill(
            content_type="text/html", body=html,
        ))
        # Serve the other parent from a real loopback origin so Chromium's local network
        # access checks let the frame request reach NGINX.
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        directory = Path(temporary.name)
        (directory / parent_file).write_text(html, encoding="utf-8")
        other_origin = serve(directory, self.addCleanup)
        for parent in (same_origin_parent, f"{other_origin}/{parent_file}"):
            with self.subTest(parent=parent):
                with self.page.expect_event(
                    "requestfailed", predicate=lambda request: request.url == target,
                ) as blocked:
                    self.assertEqual(self.page.goto(parent).status, 200)
                self.assertEqual(blocked.value.failure, "net::ERR_BLOCKED_BY_RESPONSE")


if __name__ == "__main__":
    unittest.main()
