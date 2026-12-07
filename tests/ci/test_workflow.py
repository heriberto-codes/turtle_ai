"""CI wiring and runner regressions selected in TEST mode A.

Expectations: turtle_repository_ci_plan.md, CI wiring/testing strategy and
active workflow step; approved brief criteria 4-6 and 8. Static assertions
do not establish hosted execution or merge enforcement.
"""

import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

import yaml

from test_metadata import FixtureCase


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_TEXT = (ROOT / ".github/workflows/repository_ci.yml").read_text(encoding="utf-8")
# BaseLoader keeps the event key `on` a string, without YAML 1.1 booleans.
WORKFLOW = yaml.load(WORKFLOW_TEXT, Loader=yaml.BaseLoader)
JOB = WORKFLOW["jobs"]["repository_ci"]
STEPS = JOB["steps"]
REGRESSION_SCRIPT = STEPS[-1]["run"]
REQUIRED_MODULES = ("metadata", "links", "catalog", "whitespace")
PASSING_TEST = """import unittest
class Example(unittest.TestCase):
    def test_example(self):
        self.assertTrue(True)
"""


class WorkflowContractTests(unittest.TestCase):
    def test_events_job_and_permissions_are_unconditional_and_bounded(self):
        self.assertEqual(WORKFLOW["on"], {
            "pull_request": {"branches": ["main"]},
            "push": {"branches": ["main"]},
        })
        self.assertEqual(WORKFLOW["permissions"], {"contents": "read"})
        self.assertEqual(set(WORKFLOW["jobs"]), {"repository_ci"})
        self.assertEqual(JOB["name"], "Turtle repository CI")
        self.assertEqual(JOB["runs-on"], "ubuntu-24.04")
        self.assertGreater(int(JOB["timeout-minutes"]), 0)
        self.assertLessEqual(int(JOB["timeout-minutes"]), 15)
        self.assertEqual(JOB["defaults"]["run"]["shell"], "bash")
        for key in ("if", "continue-on-error", "permissions", "environment", "uses"):
            self.assertNotIn(key, JOB)

    def test_only_pinned_setup_actions_and_read_only_validation_are_present(self):
        actions = [step for step in STEPS if "uses" in step]
        self.assertEqual(len(actions), 2)
        for step, action in zip(actions, ("actions/checkout", "actions/setup-python")):
            self.assertRegex(step["uses"], rf"^{action}@[0-9a-f]{{40}}$")
        self.assertEqual(STEPS[0], actions[0])
        self.assertEqual(actions[0]["with"], {"persist-credentials": "false"})
        self.assertEqual(actions[1]["with"], {"python-version": "3.13"})
        self.assertEqual(len(STEPS), 9)
        self.assertNotRegex(WORKFLOW_TEXT, r"secrets\s*[.\[]|continue-on-error:")
        for step in STEPS:
            self.assertNotIn("env", step)
            self.assertNotIn("shell", step)
            self.assertNotRegex(step.get("run", ""), r"\|\||set\s+\+e|exit\s+0")

        setup = STEPS[3]
        self.assertEqual(setup["id"], "dependencies")
        self.assertNotIn("if", setup)
        for command in (
            "python -m venv .venv_ci",
            ".venv_ci/bin/python -m pip install -r scripts/ci/requirements.txt",
            ".venv_ci/bin/python --version",
            '"$GITHUB_WORKSPACE" >> "$GITHUB_PATH"',
        ):
            self.assertIn(command, setup["run"])
        revision_log = STEPS[1]["run"]
        for value in ("$GITHUB_EVENT_NAME", "$GITHUB_SHA", "git rev-parse HEAD"):
            self.assertIn(value, revision_log)

    def test_all_validations_remain_required_after_an_earlier_failure(self):
        validators = STEPS[4:8]
        self.assertEqual([step["run"] for step in validators], [
            f"python scripts/ci/check_{module}.py" for module in REQUIRED_MODULES
        ])
        self.assertEqual(STEPS[-1]["name"], "Run CI regression tests")
        for step in STEPS[4:]:
            # This status function overrides implicit success(); dependency-only
            # gating attempts later checks without masking the earlier failure.
            self.assertEqual(re.sub(r"\s+", "", step["if"]),
                             "${{!cancelled()&&steps.dependencies.outcome=='success'}}")

    def test_documented_local_runner_has_identical_guards_and_result_policy(self):
        guide = (ROOT / "docs/guides/repository_ci.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```bash\nbash -e <<'BASH'\n(.*?)\nBASH\n```", guide, re.S)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].strip(), REGRESSION_SCRIPT.strip())


class RegressionRunnerTests(FixtureCase):
    def setUp(self):
        super().setUp()
        for module in REQUIRED_MODULES:
            self.write(f"tests/ci/test_{module}.py", "# Nonempty required module.\n")

    def run_guarded_script(self):
        environment = os.environ.copy()
        environment["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.defpath
        environment.pop("PYTHONPATH", None)
        return subprocess.run(
            ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", REGRESSION_SCRIPT],
            cwd=self.root, env=environment, capture_output=True, text=True,
            check=False, timeout=30,
        )

    def test_passing_tests_succeed_and_discovery_ignores_other_filenames(self):
        self.write("tests/ci/test_metadata.py", PASSING_TEST)
        self.write("tests/ci/example.py", "raise RuntimeError('must not load')\n")
        result = self.run_guarded_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Ran 1 test", result.stderr)

    def test_missing_or_empty_required_modules_fail_before_discovery(self):
        for module in REQUIRED_MODULES:
            for missing in (True, False):
                with self.subTest(module=module, missing=missing):
                    path = self.root / f"tests/ci/test_{module}.py"
                    original = path.read_bytes()
                    self.write("tests/ci/test_probe.py", "print('DISCOVERY_REACHED')\n" + PASSING_TEST)
                    if missing:
                        path.unlink()
                    else:
                        path.write_bytes(b"")
                    try:
                        result = self.run_guarded_script()
                        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                        self.assertNotIn("DISCOVERY_REACHED", result.stdout + result.stderr)
                    finally:
                        path.write_bytes(original)

    def test_zero_tests_fail_even_with_all_required_modules_present(self):
        result = self.run_guarded_script()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("no tests ran", result.stderr)

    def test_discovered_failures_errors_skips_and_unexpected_successes_fail(self):
        cases = {
            "failure": ("import unittest\nclass Bad(unittest.TestCase):\n"
                        "    def test_bad(self): self.fail('fixture')\n", "FAILED (failures=1)"),
            "error": ("import unittest\nclass Bad(unittest.TestCase):\n"
                      "    def test_bad(self): raise RuntimeError('fixture')\n", "FAILED (errors=1)"),
            "import_error": ("raise RuntimeError('fixture import error')\n", "FAILED (errors=1)"),
            "method_skip": ("import unittest\nclass Bad(unittest.TestCase):\n"
                            "    @unittest.skip('fixture')\n"
                            "    def test_bad(self): pass\n", "skipped tests are not allowed"),
            "class_skip": ("import unittest\n@unittest.skip('fixture')\n"
                           "class Bad(unittest.TestCase):\n"
                           "    def test_bad(self): pass\n", "skipped tests are not allowed"),
            "module_skip": ("import unittest\nraise unittest.SkipTest('fixture')\n",
                            "skipped tests are not allowed"),
            "unexpected_success": ("import unittest\nclass Bad(unittest.TestCase):\n"
                                   "    @unittest.expectedFailure\n"
                                   "    def test_bad(self): pass\n", "unexpected successes=1"),
        }
        self.write("tests/ci/test_metadata.py", PASSING_TEST)
        for name, (source, diagnostic) in cases.items():
            with self.subTest(name=name):
                # A new discovered module must not be omitted by the runner.
                self.write("tests/ci/test_extra.py", source)
                result = self.run_guarded_script()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(diagnostic, result.stderr)


if __name__ == "__main__":
    unittest.main()
