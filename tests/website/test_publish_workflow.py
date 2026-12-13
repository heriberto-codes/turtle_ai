"""Local publication checks for the approved release and fail-closed deployment rules.

Run the relevant workflow shell steps with fixture commands in place of Python,
Git, Docker and Fly. Bash 4.4+ and jq are required, as on the publication runner.
"""

import json
import os
from pathlib import Path
import re
from shlex import quote
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
import unittest

from test_build import REPOSITORY


SELECT = "Select the current stable release"
VERIFY_CHECKOUT = "Verify the selected release checkout"
BUILD = "Build and check the released documentation"
REGRESSIONS = "Run Python, Chromium, and Docker regressions"
PACKAGE = "Package and verify the release image"
PUBLISH = "Publish and deploy the checked image"
APP = "docs-fixture"
RELEASE = "v2.4.0"
RELEASE_ID = 24
COMMIT = "a" * 40
IMAGE_ID = "sha256:" + "b" * 64
DIGEST = "sha256:" + "c" * 64
REGISTRY = f"registry.fly.io/{APP}"
PUSH_TAG = f"docs-{COMMIT}-123-1"
DEPLOY_IMAGE = f"{REGISTRY}@{DIGEST}"

STUB = r"""
import json
import os
from pathlib import Path
import shutil
import sys

name, *args = sys.argv[1:]
log = Path(os.environ["CALLS"])
with log.open("a", encoding="utf-8") as target:
    target.write(json.dumps([name, *args]) + "\n")

match name, args:
    case "python", ["-m", "venv", path]:
        destination = Path(path) / "bin/python"
        destination.parent.mkdir()
        shutil.copyfile(Path(os.environ["STUB_BIN"]) / "python", destination)
        destination.chmod(0o755)
    case "python", ["-m", "pip", *_] | ["-m", "playwright", *_]:
        pass
    case "python", ["-B", "scripts/website/build.py", *_]:
        sys.exit(7 if os.environ["FAIL_CHECK"] == "build" else 0)
    case "python", ["-B", "scripts/website/check_site.py", *_]:
        sys.exit(7 if os.environ["FAIL_CHECK"] == "links" else 0)
    case "python", ["-B", "-"]:
        sys.exit(7 if os.environ["FAIL_CHECK"] == "browser" else 0)
    case "python", ["-B", "scripts/website/releases.py", "--repository", "fixture/turtle",
                    "select", "--event-name", "release", "--event", event] if event == os.environ["GITHUB_EVENT_PATH"]:
        print(os.environ["SELECTION"])
        sys.exit(int(os.environ["SELECTION_STATUS"]))
    case "python", ["-B", "scripts/website/releases.py", *_]:
        checks = sum("revalidate" in json.loads(line) for line in log.read_text().splitlines())
        print(json.dumps({"decision": os.environ[f"DECISION_{checks}"]}))
    case "git", ["rev-parse", "--verify", "HEAD"]:
        print(os.environ["CHECKOUT_HEAD"])
    case "git", ["rev-parse", "--verify", tag] if tag == os.environ["GITHUB_REF"] + "^{commit}":
        print(os.environ["CHECKOUT_TAG_COMMIT"])
    case "flyctl", ["machine", "list", "--app", _, "--json"]:
        print(os.environ["MACHINES"])
        sys.exit(int(os.environ["MACHINES_STATUS"]))
    case "flyctl", ["releases", "--app", _, "--json"]:
        print(os.environ["RELEASES"])
        sys.exit(int(os.environ["RELEASES_STATUS"]))
    case "flyctl", ["auth", "docker"] | ["deploy", *_]:
        pass
    case "docker", ["image", "tag", *_] | ["image", "pull", *_]:
        pass
    case "docker", ["image", "push", reference]:
        print(f"{reference.rsplit(':', 1)[1]}: digest: {os.environ['DIGEST']} size: 123")
    case "docker", ["image", "inspect", *_]:
        print(os.environ["REGISTRY_IMAGE_ID"])
    case _:
        sys.exit(f"Unexpected command: {name} {args}")
"""


class PublishWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bash = shutil.which("bash")
        cls.jq = shutil.which("jq")
        if cls.bash is None or cls.jq is None or subprocess.run(
            [cls.bash, "--noprofile", "--norc", "-c", "shopt -s inherit_errexit"],
            capture_output=True, timeout=10,
        ).returncode:
            raise RuntimeError("Publication workflow tests require Bash 4.4+ and jq on PATH")

        cls.workflow = (REPOSITORY / ".github/workflows/website_publish.yml").read_text(encoding="utf-8")
        cls.workflow_header, jobs = cls.workflow.split("\njobs:\n", 1)
        parts = re.split(r"^  ([\w-]+):\n", jobs, flags=re.MULTILINE)
        cls.jobs = dict(zip(parts[1::2], parts[2::2], strict=True))
        cls.job_steps = {}
        for job, body in cls.jobs.items():
            parts = re.split(r"^      - name: (.+)\n", body, flags=re.MULTILINE)
            cls.job_steps[job] = dict(zip(parts[1::2], parts[2::2], strict=True))

    def run_steps(self, *steps, job="website_publish", **overrides):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            bin_path = root / "bin"
            bin_path.mkdir()
            log = root / "calls.jsonl"
            stub = root / "stub.py"
            stub.write_text(dedent(STUB), encoding="utf-8")
            for name in ("docker", "flyctl", "git", "python"):
                executable = bin_path / name
                executable.write_text(
                    f'#!/bin/sh\nexec {quote(sys.executable)} -B {quote(str(stub))} {name} "$@"\n',
                    encoding="utf-8",
                )
                executable.chmod(0o755)
            (bin_path / "jq").symlink_to(self.jq)
            for name in ("test_browser.py", "test_container.py"):
                suite = root / "tests/website" / name
                suite.parent.mkdir(parents=True, exist_ok=True)
                suite.write_text("# Stub suite\n", encoding="utf-8")
            event = root / "event.json"
            event.write_text(json.dumps({"release": {"id": RELEASE_ID}}), encoding="utf-8")

            env = {
                "PATH": os.pathsep.join((str(bin_path), os.defpath)),
                "STUB_BIN": str(bin_path), "CALLS": str(log), "RUNNER_TEMP": str(root),
                "GITHUB_ENV": str(root / "github_env"), "GITHUB_PATH": str(root / "github_path"),
                "GITHUB_REPOSITORY": "fixture/turtle", "GITHUB_RUN_ID": "123",
                "GITHUB_RUN_ATTEMPT": "1", "GITHUB_EVENT_NAME": "release", "GITHUB_EVENT_PATH": str(event),
                "GITHUB_REF": f"refs/tags/{RELEASE}", "GITHUB_SHA": COMMIT,
                "WEBSITE_RELEASE": RELEASE, "WEBSITE_RELEASE_ID": str(RELEASE_ID),
                "WEBSITE_COMMIT": COMMIT, "WEBSITE_IMAGE_ID": IMAGE_ID,
                "CHECKOUT_HEAD": COMMIT, "CHECKOUT_TAG_COMMIT": COMMIT,
                "FLY_APP": APP, "FLY_CONFIG": str(root / "fly.toml"),
                "WEBSITE_FIRST_DEPLOYMENT": "", "MACHINES": "[]", "RELEASES": "[]",
                "MACHINES_STATUS": "0", "RELEASES_STATUS": "0", "DECISION_1": "deploy",
                "DECISION_2": "deploy", "DIGEST": DIGEST, "REGISTRY_IMAGE_ID": IMAGE_ID,
                "FAIL_CHECK": "", **overrides,
            }
            for step in steps:
                _, marker, script = self.job_steps[job][step].partition("        run: |\n")
                self.assertTrue(marker, step)
                step_env = {**env, "FLY_API_TOKEN": "fixture"} if step == PUBLISH else env
                result = subprocess.run(
                    [self.bash, "--noprofile", "--norc", "-eo", "pipefail"],
                    input=dedent(script), cwd=root, env=step_env, capture_output=True, text=True, timeout=15,
                )
                if result.returncode:
                    break
            calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
            return result, calls

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_only_eligible_selection_reaches_the_production_environment(self):
        self.assertIn("\non:\n  release:\n    types: [published]\n\n", self.workflow_header)
        self.assertIn("\npermissions:\n  contents: read\n\n", self.workflow_header)
        self.assertIn(
            "\nconcurrency:\n  group: website_publication\n  queue: max\n  cancel-in-progress: false\n",
            self.workflow_header,
        )
        self.assertNotRegex(self.workflow, r"(?m)^ +permissions:")
        selection = self.jobs["select_release"].split("    steps:\n", 1)[0]
        for output in ("build", "release", "commit", "release_id"):
            self.assertIn(f"      {output}: ${{{{ steps.select.outputs.{output} }}}}\n", selection)

        production = self.jobs["website_publish"].split("    steps:\n", 1)[0]
        self.assertIn("    needs: select_release\n", production)
        self.assertIn("    if: needs.select_release.outputs.build == 'true'\n", production)
        self.assertIn("    environment: website-production\n", production)
        self.assertEqual(re.findall(r"(?m)^ +environment: .+$", self.workflow),
                         ["    environment: website-production"])
        for variable, output in (("WEBSITE_RELEASE", "release"), ("WEBSITE_COMMIT", "commit"),
                                 ("WEBSITE_RELEASE_ID", "release_id")):
            self.assertIn(f"      {variable}: ${{{{ needs.select_release.outputs.{output} }}}}\n", production)

        token = "${{ secrets.WEBSITE_FLY_DEPLOY_TOKEN }}"
        publish = self.job_steps["website_publish"][PUBLISH].split("        run: |\n", 1)[0]
        self.assertIn(f"          FLY_API_TOKEN: {token}\n", publish)
        self.assertEqual(re.findall(r"\$\{\{[^\n]*\bsecrets\b[^\n]*\}\}", self.workflow, re.IGNORECASE), [token])

    def test_selection_only_emits_outputs_for_an_eligible_release(self):
        eligible = {"decision": "build", "release": RELEASE, "commit": COMMIT, "release_id": RELEASE_ID}
        for selection, status, expected_outputs in (
            (eligible, 0, ["build=true", f"release={RELEASE}", f"commit={COMMIT}", f"release_id={RELEASE_ID}"]),
            ({"decision": "skip"}, 0, []),
            (eligible, 7, []),
        ):
            with self.subTest(decision=selection["decision"], status=status), TemporaryDirectory() as directory:
                output_file = Path(directory) / "github_output"
                output_file.touch()
                result, _ = self.run_steps(
                    SELECT, job="select_release", GITHUB_OUTPUT=str(output_file),
                    SELECTION=json.dumps(selection), SELECTION_STATUS=str(status),
                )
                self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                self.assertCountEqual(output_file.read_text(encoding="utf-8").splitlines(), expected_outputs)

    def test_checkout_mismatch_stops_before_the_build(self):
        result, calls = self.run_steps(VERIFY_CHECKOUT, BUILD)
        self.assert_success(result)
        self.assertIn(["git", "rev-parse", "--verify", f"refs/tags/{RELEASE}^{{commit}}"], calls)
        self.assertIn(["python", "-B", "scripts/website/build.py"], [call[:3] for call in calls])

        for override in (
            {"WEBSITE_RELEASE_ID": str(RELEASE_ID + 1)}, {"GITHUB_REF": "refs/tags/v2.3.0"},
            {"GITHUB_SHA": "d" * 40}, {"CHECKOUT_HEAD": "d" * 40}, {"CHECKOUT_TAG_COMMIT": "d" * 40},
        ):
            with self.subTest(override=override):
                result, calls = self.run_steps(VERIFY_CHECKOUT, BUILD, PUBLISH, **override)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("does not match the immutable event checkout", result.stderr)
                self.assertTrue(all(call[0] == "git" for call in calls), calls)

    def test_failed_build_link_or_browser_check_stops_publication(self):
        # With the default success() condition, failed check steps prevent publishing.
        self.assertIn("    defaults:\n      run:\n        shell: bash\n", self.jobs["website_publish"])
        self.assertNotRegex(self.workflow, r"(?m)^\s*continue-on-error:", msg=self.workflow)
        steps = self.job_steps["website_publish"]
        ordered_steps = list(steps)
        self.assertLess(ordered_steps.index(VERIFY_CHECKOUT), ordered_steps.index(BUILD))
        for step in (BUILD, REGRESSIONS, PACKAGE):
            self.assertLess(ordered_steps.index(step), ordered_steps.index(PUBLISH))
        for step in (BUILD, REGRESSIONS, PACKAGE, PUBLISH):
            metadata = steps[step].split("        run: |", 1)[0]
            self.assertNotRegex(metadata, r"(?m)^        if:")
        for failure, last_command in (
            ("build", ["python", "-B", "scripts/website/build.py"]),
            ("links", ["python", "-B", "scripts/website/check_site.py"]),
            ("browser", ["python", "-B", "-"]),
        ):
            with self.subTest(failure=failure):
                result, calls = self.run_steps(BUILD, REGRESSIONS, PUBLISH, FAIL_CHECK=failure)
                self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
                self.assertEqual(calls[-1][:3], last_command)
                self.assertFalse(any(call[0] in {"docker", "flyctl"} for call in calls))

    def test_verified_empty_app_requires_exact_authorization_and_both_empty_inventories(self):
        for authorization, machines, releases, bypass in (
            (f"{APP}@{COMMIT}", "[]", "[]", True),
            (f"{APP}@{COMMIT}", "[]", "null", True),
            (f"other-app@{COMMIT}", "[]", "[]", False),
            (f"{APP}@{'d' * 40}", "[]", "[]", False),
            (f"{APP}@{COMMIT}", '[{"id":"machine"}]', "[]", False),
            (f"{APP}@{COMMIT}", "[]", '[{"Version":1}]', False),
        ):
            with self.subTest(authorization=authorization, machines=machines, releases=releases):
                result, calls = self.run_steps(
                    PUBLISH, WEBSITE_FIRST_DEPLOYMENT=authorization,
                    MACHINES=machines, RELEASES=releases, DECISION_1="skip",
                )
                self.assert_success(result)
                checks = [call for call in calls if "revalidate" in call]
                self.assertEqual(len(checks), 1)
                self.assertEqual("--verified-empty-app" in checks[0], bypass)
                if authorization == f"{APP}@{COMMIT}":
                    self.assertEqual(calls[:2], [
                        ["flyctl", "machine", "list", "--app", APP, "--json"],
                        ["flyctl", "releases", "--app", APP, "--json"],
                    ])
                self.assertEqual(calls[-1], checks[0])
                self.assertFalse(any(call[0] == "docker" for call in calls))

    def test_bad_fly_inventory_stops_before_publication(self):
        for override in (
            {"MACHINES_STATUS": "1"}, {"RELEASES_STATUS": "1"},
            {"MACHINES": "null"}, {"RELEASES": '{"unexpected":[]}'},
        ):
            with self.subTest(override=override):
                result, calls = self.run_steps(
                    PUBLISH, WEBSITE_FIRST_DEPLOYMENT=f"{APP}@{COMMIT}", **override,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(calls[0][:3], ["flyctl", "machine", "list"])
                self.assertTrue(all(call[0] == "flyctl" and call[1] in {"machine", "releases"} for call in calls))

    def test_registry_image_mismatch_or_superseded_release_prevents_deploy(self):
        for overrides, expected_status, last_call in (
            ({"REGISTRY_IMAGE_ID": DIGEST}, 1, "inspect"),
            ({"DECISION_2": "skip"}, 0, "revalidate"),
        ):
            with self.subTest(overrides=overrides):
                result, calls = self.run_steps(PUBLISH, **overrides)
                self.assertEqual(result.returncode, expected_status, result.stdout + result.stderr)
                self.assertIn(["docker", "image", "push", f"{REGISTRY}:{PUSH_TAG}"], calls)
                self.assertIn(last_call, calls[-1])
                self.assertFalse(any(call[:2] == ["flyctl", "deploy"] for call in calls))

    def test_deploy_uses_checked_digest_after_fresh_release_and_empty_app_checks(self):
        result, calls = self.run_steps(PUBLISH, WEBSITE_FIRST_DEPLOYMENT=f"{APP}@{COMMIT}")
        self.assert_success(result)
        self.assertEqual([(call[0], " ".join(call[1:3])) for call in calls], [
            ("flyctl", "machine list"), ("flyctl", "releases --app"),
            ("python", "-B scripts/website/releases.py"), ("flyctl", "auth docker"),
            ("docker", "image tag"), ("docker", "image push"),
            ("docker", "image pull"), ("docker", "image inspect"),
            ("flyctl", "machine list"), ("flyctl", "releases --app"),
            ("python", "-B scripts/website/releases.py"), ("flyctl", "deploy --app"),
        ])
        self.assertEqual(calls[2], calls[10])
        self.assertIn("--verified-empty-app", calls[10])
        self.assertEqual(calls[4][3:], [IMAGE_ID, f"{REGISTRY}:{PUSH_TAG}"])
        self.assertEqual(calls[6][-1], DEPLOY_IMAGE)
        self.assertEqual(calls[7][-1], DEPLOY_IMAGE)
        deploy = calls[-1]
        self.assertEqual(deploy[deploy.index("--app") + 1], APP)
        self.assertEqual(deploy[deploy.index("--image") + 1], DEPLOY_IMAGE)
