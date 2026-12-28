"""Container integration checks for the documentation website.

Coverage includes packaging, serving checked output, and the approved security
header rollout. With a local Docker engine running:
python -B -m unittest discover -s tests/website -p 'test_container.py'
"""

from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import unittest
from urllib.parse import urlsplit
from uuid import uuid4

from test_build import CHECK_SCRIPT, REPOSITORY, SCRIPT


WAKATIME_BADGE = "https://wakatime.com/badge/github/heriberto-codes/turtle_ai.svg"


def command(*arguments, input_text=None, timeout=30):
    result = subprocess.run(
        arguments, input=input_text, capture_output=True, text=True, timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(
            f"{' '.join(arguments)} exited {result.returncode}\n{result.stdout}{result.stderr}"
        )
    return result.stdout.strip()


def docker(*arguments, **kwargs):
    docker_path = shutil.which("docker")
    if docker_path is None:
        raise RuntimeError("Docker CLI is required to validate the website container")
    return command(docker_path, *arguments, **kwargs)


def stage_checked_site(context):
    docker("version")
    context.mkdir()
    arguments = [
        "--source-root", str(REPOSITORY), "--release", "working_tree",
        "--output-root", str(context), "--output", str(context / "site"),
    ]
    for script in (SCRIPT, CHECK_SCRIPT):
        command(sys.executable, "-B", str(script), *arguments)
    for name in ("Dockerfile", "nginx.conf", ".dockerignore"):
        shutil.copyfile(REPOSITORY / "website" / name, context / name)


def start_website_container(context, add_cleanup):
    tag = f"turtle-ai-docs:test-{uuid4().hex}"
    docker("build", "--tag", tag, str(context), timeout=240)
    add_cleanup(docker, "image", "rm", tag)
    image = docker("image", "inspect", "--format", "{{.Id}}", tag)
    container = docker("create", "--publish", "127.0.0.1::8080", image)
    add_cleanup(docker, "container", "rm", "--force", container)
    docker("start", container)
    wait_until_healthy(container)

    binding = docker("port", container, "8080/tcp")
    match = re.fullmatch(r"127\.0\.0\.1:([0-9]+)", binding)
    if match is None:
        raise RuntimeError(f"Unexpected website container binding: {binding!r}")
    return container, image, int(match[1])


def wait_until_healthy(container):
    deadline = monotonic() + 45
    while True:
        status = docker(
            "container", "inspect", "--format",
            "{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}", container,
        )
        if status == "healthy":
            return
        if status != "starting" or monotonic() >= deadline:
            raise RuntimeError(f"Website container did not become healthy (status: {status})")
        sleep(1)


class DockerfileTests(unittest.TestCase):
    def test_static_server_base_image_is_digest_pinned(self):
        dockerfile = (REPOSITORY / "website/Dockerfile").read_text(encoding="utf-8")
        bases = re.findall(r"^[ \t]*FROM[ \t]+(\S+)", dockerfile, re.MULTILINE | re.IGNORECASE)
        self.assertTrue(bases, "Dockerfile requires a digest-pinned static server base")
        for base in bases:
            with self.subTest(base=base):
                self.assertRegex(base, r"^[^@]+@sha256:[0-9a-f]{64}$")


class ContainerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name).resolve()
        cls.context = cls.root / "context"
        cls.site = cls.context / "site"
        stage_checked_site(cls.context)
        for name in (
            ".git/config", ".env.fixture", "docs/design/decision.md",
            "docs/plans/private.md", "scripts/website/build.py", "source.md",
        ):
            sentinel = cls.context / name
            sentinel.parent.mkdir(parents=True, exist_ok=True)
            sentinel.write_text("Synthetic test content\n", encoding="utf-8")

    def test_build_context_excludes_source_design_and_credential_fixtures(self):
        exported = self.root / "exported_context"
        # Export exactly what Docker permits COPY to see in the staged directory.
        docker(
            "buildx", "build", "--file", "-", "--output", f"type=local,dest={exported}",
            str(self.context), input_text="FROM scratch\nCOPY . /\n", timeout=240,
        )
        entries = {path.name for path in exported.iterdir()}
        self.assertTrue({"nginx.conf", "site"} <= entries, entries)
        self.assertEqual(entries - {"Dockerfile", ".dockerignore", "nginx.conf", "site"}, set())

    def test_checked_site_is_served_from_the_built_image(self):
        container, image, port = start_website_container(self.context, self.addCleanup)
        self.assertRegex(image, r"^sha256:[0-9a-f]{64}$")
        self.assertEqual(docker("container", "inspect", "--format", "{{.Image}}", container),
                         image)
        self.assert_responses(port)
        self.assert_packaged_site(container)

    def assert_responses(self, port):
        status, headers, _ = self.get(port, "/guides/engineering")
        self.assertIn(status, {301, 302, 307, 308})
        redirect = urlsplit(headers["location"])
        self.assertIn(redirect.netloc, {"", f"127.0.0.1:{port}"})
        self.assertEqual(redirect.path, "/guides/engineering/")

        for route, expected_status, media_types, file_name in (
            ("/", 200, {"text/html"}, "index.html"),
            ("/guides/engineering/", 200, {"text/html"}, "guides/engineering/index.html"),
            ("/static/styles.css", 200, {"text/css"}, "static/styles.css"),
            ("/static/search.js", 200, {"text/javascript", "application/javascript"}, "static/search.js"),
            ("/static/home_video.js", 200, {"text/javascript", "application/javascript"}, "static/home_video.js"),
            ("/assets/turtleAI.png", 200, {"image/png"}, "assets/turtleAI.png"),
            ("/search_index.json", 200, {"application/json"}, "search_index.json"),
            ("/build_info.json", 200, {"application/json"}, "build_info.json"),
            ("/missing/", 404, {"text/html"}, "404.html"),
            ("/static/", 404, {"text/html"}, "404.html"),
        ):
            with self.subTest(route=route):
                status, headers, body = self.get(port, route)
                self.assertEqual(status, expected_status)
                media_type = headers.get("content-type", "").split(";", 1)[0].strip().lower()
                self.assertIn(media_type, media_types)
                self.assertEqual(headers.get("cache-control"), "no-cache")
                self.assertEqual(headers.get("x-content-type-options"), "nosniff")
                self.assertEqual(headers.get("referrer-policy"), "strict-origin-when-cross-origin")
                self.assert_csp_headers(headers)
                self.assertTrue(body == (self.site / file_name).read_bytes(),
                                f"Served bytes differ from checked output for {route}")

    def assert_csp_headers(self, headers):
        self.assertNotIn("content-security-policy-report-only", headers)
        policy = headers.get("content-security-policy", "")
        directives = {}
        for directive in filter(str.strip, policy.split(";")):
            name, *sources = directive.split()
            self.assertNotIn(name, directives)
            directives[name] = set(sources)
        self.assertEqual(directives, {
            "default-src": {"'none'"},
            "script-src": {"'self'"},
            "style-src": {"'self'"},
            "img-src": {"'self'", WAKATIME_BADGE},
            "connect-src": {"'self'"},
            "worker-src": {"'none'"},
            "base-uri": {"'none'"},
            "form-action": {"'self'"},
            "frame-src": {"https://www.youtube-nocookie.com"},
            "frame-ancestors": {"'none'"},
        })

    @staticmethod
    def get(port, route):
        with closing(HTTPConnection("127.0.0.1", port, timeout=5)) as connection:
            connection.request("GET", route)
            with connection.getresponse() as response:
                headers = {key.lower(): value for key, value in response.getheaders()}
                return response.status, headers, response.read()

    def assert_packaged_site(self, container):
        packaged = self.root / "packaged_site"
        docker("cp", f"{container}:/srv/turtle_ai_docs", str(packaged))
        expected = {path.relative_to(self.site) for path in self.site.rglob("*")}
        observed = {path.relative_to(packaged) for path in packaged.rglob("*")}
        self.assertEqual(observed, expected)
        for relative in sorted(expected):
            with self.subTest(path=relative):
                original = self.site / relative
                copied = packaged / relative
                self.assertFalse(copied.is_symlink())
                if original.is_dir():
                    self.assertTrue(copied.is_dir())
                else:
                    self.assertTrue(copied.is_file())
                    self.assertTrue(copied.read_bytes() == original.read_bytes(),
                                    f"Packaged bytes differ for {relative}")
