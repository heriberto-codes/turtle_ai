"""Container integration checks for the documentation website.

Coverage comes from the plan's Build checks and container section and the
approved brief's public content boundary. With a local Docker engine running:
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
        cls.docker_path = shutil.which("docker")
        if cls.docker_path is None:
            raise RuntimeError("Docker CLI is required to validate the website container")
        cls.docker("version")

        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name).resolve()
        cls.context = cls.root / "context"
        cls.context.mkdir()
        cls.site = cls.context / "site"
        arguments = [
            "--source-root", str(REPOSITORY), "--release", "working_tree",
            "--output-root", str(cls.context), "--output", str(cls.site),
        ]
        for script in (SCRIPT, CHECK_SCRIPT):
            cls.command(sys.executable, "-B", str(script), *arguments)

        for name in ("Dockerfile", "nginx.conf", ".dockerignore"):
            shutil.copyfile(REPOSITORY / "website" / name, cls.context / name)
        for name in (
            ".git/config", ".env.fixture", "docs/design/decision.md",
            "docs/plans/private.md", "scripts/website/build.py", "source.md",
        ):
            sentinel = cls.context / name
            sentinel.parent.mkdir(parents=True, exist_ok=True)
            sentinel.write_text("Synthetic test content\n", encoding="utf-8")

    @staticmethod
    def command(*arguments, input_text=None, timeout=30):
        result = subprocess.run(
            arguments, input=input_text, capture_output=True, text=True, timeout=timeout,
        )
        if result.returncode:
            raise RuntimeError(
                f"{' '.join(arguments)} exited {result.returncode}\n{result.stdout}{result.stderr}"
            )
        return result.stdout.strip()

    @classmethod
    def docker(cls, *arguments, **kwargs):
        return cls.command(cls.docker_path, *arguments, **kwargs)

    def test_build_context_excludes_source_design_and_credential_fixtures(self):
        exported = self.root / "exported_context"
        # Export exactly what Docker permits COPY to see in the staged directory.
        self.docker(
            "buildx", "build", "--file", "-", "--output", f"type=local,dest={exported}",
            str(self.context), input_text="FROM scratch\nCOPY . /\n", timeout=240,
        )
        entries = {path.name for path in exported.iterdir()}
        self.assertTrue({"nginx.conf", "site"} <= entries, entries)
        self.assertEqual(entries - {"Dockerfile", ".dockerignore", "nginx.conf", "site"}, set())

    def test_checked_site_is_served_from_the_built_image(self):
        tag = f"turtle-ai-docs:test-{uuid4().hex}"
        self.docker("build", "--tag", tag, str(self.context), timeout=240)
        self.addCleanup(self.docker, "image", "rm", tag)
        image = self.docker("image", "inspect", "--format", "{{.Id}}", tag)
        self.assertRegex(image, r"^sha256:[0-9a-f]{64}$")
        container = self.docker("create", "--publish", "127.0.0.1::8080", image)
        self.addCleanup(self.docker, "container", "rm", "--force", container)
        self.docker("start", container)
        self.assertEqual(self.docker("container", "inspect", "--format", "{{.Image}}", container),
                         image)
        self.wait_until_healthy(container)

        binding = self.docker("port", container, "8080/tcp")
        self.assertRegex(binding, r"^127\.0\.0\.1:[0-9]+$")
        port = int(binding.rsplit(":", 1)[1])
        self.assert_responses(port)
        self.assert_packaged_site(container)

    def wait_until_healthy(self, container):
        deadline = monotonic() + 45
        while True:
            status = self.docker(
                "container", "inspect", "--format",
                "{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}", container,
            )
            if status == "healthy":
                return
            if status != "starting" or monotonic() >= deadline:
                self.fail(f"Website container did not become healthy (status: {status})")
            sleep(1)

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
                self.assertTrue(body == (self.site / file_name).read_bytes(),
                                f"Served bytes differ from checked output for {route}")

    @staticmethod
    def get(port, route):
        with closing(HTTPConnection("127.0.0.1", port, timeout=5)) as connection:
            connection.request("GET", route)
            with connection.getresponse() as response:
                headers = {key.lower(): value for key, value in response.getheaders()}
                return response.status, headers, response.read()

    def assert_packaged_site(self, container):
        packaged = self.root / "packaged_site"
        self.docker("cp", f"{container}:/srv/turtle_ai_docs", str(packaged))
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
