# Repository Validation

This guide is for maintainers of the Turtle source repository. The tooling checks skill metadata, local documentation links, catalog/distribution consistency, and whitespace. The [Repository CI workflow](../../.github/workflows/repository_ci.yml) wires these checks and their regression tests into GitHub Actions. Hosted execution and required merge enforcement remain unverified until the separately authorized rollout below. These scripts are maintenance tools and are not part of the material copied into adopting projects.

## Local setup

Use Git and Python 3.13. From the repository root, create and activate an isolated environment, then install the pinned dependencies:

```bash
python3.13 -m venv .venv_ci
source .venv_ci/bin/activate
python -m pip install -r scripts/ci/requirements.txt
```

The environment and the Python caches under `scripts/ci/` and `tests/ci/` are ignored. No globally installed packages are assumed. Windows users can activate the same environment with `.venv_ci\Scripts\Activate.ps1` in PowerShell.

Runtime pins were checked against published package metadata on 2026-12-03: [PyYAML 6.0.4](https://pypi.org/project/PyYAML/6.0.4/), [markdown-it-py 4.3.0](https://pypi.org/project/markdown-it-py/4.3.0/), and [mdurl 0.1.2](https://pypi.org/project/mdurl/0.1.2/). These releases support Python 3.13. PyYAML supplies safe YAML parsing; markdown-it-py and its `mdurl` runtime dependency supply Markdown link parsing. Optional extras are excluded. Version compatibility from metadata does not establish an executed installation or passing validation.

## Inventory and diagnostics

`scripts/ci/common.py` derives the repository root from its own location and selects all paths returned by `git ls-files --cached --full-name -z`. Paths are sorted and deduplicated; NUL delimiters preserve filenames containing spaces. Validation reads current working-tree contents, including unstaged changes to tracked files. It does not read staged blobs, select only changed files, require a PR base, or traverse local directories recursively.

Untracked new files are outside this inventory. Stage intended new inputs through the normal staging workflow before relying on a repository-wide result. A tracked skill whose `SKILL.md` is missing from disk or the selected inventory fails even when supporting files remain. A completely removed skill directory is detected by the catalog validator when the documented rosters still include it. Unreadable inputs, Git errors, an empty inventory, and an empty Turtle skill selection fail rather than producing a vacuous pass.

Reads require UTF-8 files in the selected inventory. Symbolic-link inputs and paths into Git metadata, local validation environments/caches, `.env` files, or credential directories are rejected. The metadata command reads only skill definitions. No document examples are executed, no network links are fetched, and no workflow state is written.

Diagnostics use `path:line: rule` where a line is available. YAML line numbers refer to the original `SKILL.md`. YAML snippets and unknown field values are omitted from logs. The command prints an attempted-file count and an error count, exits zero only on success, and exits nonzero for validation, inventory, dependency, or internal failures. A missing or unreadable skill file counts as attempted; an inventory/setup failure reports zero.

For isolated fixture testing, `Repository(root=temporary_root, files=relative_paths)` accepts an explicit file list without Git. Omitting `files` inventories a real Git root instead. `check_metadata(repository)`, `check_links(repository)`, `check_catalog(repository)`, and `check_whitespace(repository)` return attempted counts and diagnostics without altering files or the index. Tests should use these entry points with temporary inputs, preserving the real repository's index and documentation.

## Skill metadata

With the local environment active, run:

```bash
python scripts/ci/check_metadata.py
```

Every selected `.agents/skills/turtle-*` directory must contain a readable, inventoried `SKILL.md`. Only its initial frontmatter is parsed: the first line must be `---`, followed by YAML and a closing `---` line. Delimiters occupy their own lines; LF and CRLF are accepted. Later Markdown separators and examples are body content.

Frontmatter must be a YAML mapping with nonempty string `name` and `description` fields. Names must be unique across skills and exactly match their containing directory. Additional fields remain allowed without extra schema restrictions. Parsing uses a `SafeLoader` subclass: unsafe/custom executable tags, malformed YAML, and repeated explicit mapping keys at any depth fail. Standard YAML merge defaults may be overridden by explicit keys; that is not a repeated explicit key. See [PyYAML safe parsing](https://pyyaml.org/wiki/PyYAMLDocumentation) for the parser's supported YAML types.

Static metadata success establishes only these structural properties. Human contract review and Turtle's VERIFY, comprehension checkpoint, TEST, and plan-state gates remain required. See the [Engineering Workflow](planning_workflow.md) for those responsibilities.

## Local links and fragments

With the same local environment active, run:

```bash
python scripts/ci/check_links.py
```

The command checks all inventoried `.md`, `.markdown`, `.html`, and `.htm` files, including files with no links. The summary counts attempted source documents, not individual links. An empty document selection, unreadable input, parse failure, or invalid local reference fails the command. It continues checking the remaining readable documents after a document fails.

Markdown uses CommonMark tokens with built-in table and strikethrough support and HTML enabled. No renderer, browser, document examples, or network client runs. Rules are:

| Area | Supported behavior |
| --- | --- |
| Markdown references | Inline links, reference-style links (including collapsed/shortcut references with definitions), images, and autolinks emitted by the parser. Link labels and image alt text do not become paths. |
| Embedded/standalone HTML | Actual `href` and `src` attributes, including multiline tags and entity-escaped attribute values. Explicit `id` attributes and `<a name="…">` anchors are collected. Comments and contents of `pre`, `code`, `script`, `style`, and `textarea` are ignored. |
| Examples and metadata | Fenced/indented code, inline code, and initial delimited YAML frontmatter are excluded. Literal/backticked template paths are not links. A template used as a real link receives the normal target check. |
| Destinations | Relative paths resolve against the source document; leading `/` resolves against the repository root. Separate the query and fragment before decoding UTF-8 percent escapes once; queries do not change the target. Empty paths refer to the source itself. |
| Target existence | Files must belong to the selected inventory and exist in the working tree. Directories must exist and contain selected descendants. A trailing slash in the decoded path requires a directory; file targets ending in `/` fail. Links outside the repository, symbolic links, and environment/credential paths fail. Binary targets are checked for existence without decoding their contents. |
| Markdown headings | ATX and setext headings use visible inline text, including formatted/link/code text and image alt text. Lowercase Unicode letters, marks and numbers are retained; hyphens/underscores are retained; ordinary spaces become hyphens; other punctuation, symbols (including emoji), and whitespace are removed. Unicode is not normalized and repeated spaces are not collapsed. Repeated generated IDs get `-1`, `-2`, etc., avoiding earlier generated IDs. Custom HTML anchors do not affect heading numbering. |
| Fragment matching | Decode the fragment once and match the generated heading ID or explicit HTML anchor exactly, including case for explicit anchors. HTML files require explicit IDs/named anchors; an HTML heading without an ID does not create a browser anchor. |
| External URLs | Every URL with a scheme, and protocol-relative URLs, are skipped without fetching them. This includes HTTPS, mail, data, and application-specific schemes. External availability and URL security are outside this check. |

Invalid percent escapes and control characters are diagnosed. Backslash paths, HTML `base` URLs, fragments on directories or non-Markdown/HTML files (such as PDF page selectors or SVG IDs), browser text-selection fragments, and GitHub source-line fragments are unsupported and fail rather than passing unchecked. Use an explicit Markdown/HTML anchor for local section navigation. Ordinary unmatched fragments report a missing heading/anchor. Undefined Markdown reference labels remain plain text under CommonMark, so they are not treated as resolved links.

Diagnostics identify the source file and line where available, without echoing the URL, query, or document contents. Markdown locations use the containing inline block/line; HTML locations use the opening tag line. A failure to parse a destination document also prevents accepting links to its fragments. Link success establishes static local references only and does not replace human workflow gates.

Parser behavior follows the pinned [markdown-it-py token API](https://markdown-it-py.readthedocs.io/en/latest/using.html#the-token-stream). Heading rules follow [GitHub section links and custom anchors](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links). Regression fixtures and the repository baseline must pass through VERIFY and TEST before this step is complete.

## Catalog and distribution

With the same environment active, run:

```bash
python scripts/ci/check_catalog.py
```

The expected skill set comes from the shared inventory's `.agents/skills/turtle-*` directories. Each must have a readable, nonempty `SKILL.md`. Missing, extra, and duplicate roster entries fail independently in these current sections:

| Document | Current roster selected |
| --- | --- |
| `README.md` | Inline-code skill names in the **Skills** body column of the **Skill Catalog** table with headers **Category** and **Skills**, including the Standalone QA and Standalone Deployment rows. Invocation examples are outside the selected table. |
| `architecture.md` | Inline-code skill names in the **Workflow Components** table. |
| `repo_map.md` | Full `.agents/skills/turtle-…/SKILL.md` inline-code paths in list items under **Skill Contracts**, including its subsections; later explanatory prose is excluded. |
| `docs/system/workflow.md` | Inline-code commands in tables under **Foundation**, **Discovery**, **Optional Design**, **Planning**, **Implementation Loop**, **Hardening**, **Finalization**, **Standalone QA**, and **Standalone Deployment**, plus the **Optional Design** paragraph beginning `Use` that declares `$turtle-design-next`. The fenced directory roster under **Recommended Project Structure** is checked separately. |

Each named section must occur exactly once. Markdown headings and tables are selected through parser tokens, so heading-like text inside examples cannot replace a required section. Roster entries use the existing inline-code/table/list/tree conventions; an entry removed from that syntax becomes missing.

The four required system files are `docs/system/workflow.md`, `docs/system/design-workflow.md`, `docs/system/state.md`, and `docs/system/rules.md`. They and the root `LICENSE` must be inventoried, readable UTF-8, and nonempty. Supporting Markdown/HTML documents inside skill directories are also read. Actual local Markdown/HTML references from these skill documents into `.agents/skills/` must resolve to inventoried existing files or directories without symlinks or unsafe paths. This reuses the link checker's parsing and target rules; the separate link command validates fragments and references outside skill folders. Binary supporting targets are checked for existence without decoding them.

Current numeric claims are compared with the discovered skill count in **Skill Catalog**, **Architectural Layers**, **Repository Structure**, and the map's **Top-Level** section. In **What's Included**, the check reads list claims. Review the infographic and its alt text when updating a release's skill count.

The introduction to **Install Turtle in Your Project** must declare one positive skill count for the pinned release. **Option A: Ask Codex to Install Turtle**, **Option B: Install Manually**, and **Check Your Installation** use that published total, including in fenced instructions. In the installation tree, `other … skill folders` subtracts the displayed skill paths from the published total. The tree cannot show more skill paths than the release count allows.

Each installation section must retain an explicit `vMAJOR.MINOR.PATCH` source version, and all such versions must agree across these current instructions. The manual option must retain its versioned source link, release link, and `git clone --branch … --single-branch` command for this repository. Both copying options and the installation check must name all four system documents, `.agents/skills/`, `docs/system/`, and the license destination `docs/licenses/…turtle-ai-LICENSE.txt`; copying options must name the source `LICENSE`. Explicit system-document counts in those sections must be four. The count parser recognizes digits and English cardinal words from zero through nineteen, tens through ninety, and hundred/thousand/million/billion, including space- or hyphen-separated compounds and `and`; word matching is case-insensitive and inline code/bold markers are ignored. Counts such as `three files` or `twenty-four system documents` fail. These are static checks of the documented installation contract, not execution of its examples.

**Upgrade an Existing Installation**, published release notes, and other historical version/count prose are outside these comparisons. No tags are fetched and no claim is made that a remote release exists or an installation succeeds. A synchronized removal from source and all current claims cannot be distinguished from an intentional catalog change by this check alone.

The summary counts distinct attempted input files, including missing required files and referenced text targets, rather than roster entries or repeated reads. Diagnostics identify the source path and line when available, omit reference contents, and continue after unreadable files. Empty skill inventories, missing sections, distribution mismatches, dependencies, and internal errors fail. VERIFY and TEST must establish the repository baseline and regression behavior; catalog success does not establish skill correctness or replace the human gates.

## Whitespace

With the same environment active, run:

```bash
python scripts/ci/check_whitespace.py
```

The command uses the shared inventory and standard library only. It treats every selected file as UTF-8 text except the explicit binary formats `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.ico`, and `.pdf` (case-insensitive extensions). These formats are skipped without opening or decoding their contents. SVG is text and is checked, as are Markdown, Python, YAML, HTML, plain text, extensionless `LICENSE`, and `.gitignore`. There are no directory exclusions or automatic binary-content guesses; an unlisted format must be readable UTF-8 or fails through the shared reader.

Nonempty text must end with a newline; empty files are allowed. Shared reads normalize LF, CRLF, and CR line endings. Trailing ASCII spaces and tabs are forbidden on every line, including whitespace-only lines. In `.md` and `.markdown` files only, exactly two trailing spaces on a nonblank content line are allowed as intentional Markdown hard breaks. This file-level exception also applies inside Markdown examples; it does not parse rendered Markdown. One space, three or more spaces, trailing tabs, and mixed trailing spaces/tabs fail. Leading indentation and internal whitespace are outside this check.

Diagnostics identify the file and offending line without echoing contents. Missing final newlines point to the last content line. The summary counts attempted text files, including unreadable ones, and excludes binary files. An empty text selection, unreadable text, inventory failure, or internal error fails. Remaining readable files are checked after a failure; no formatting is rewritten. VERIFY and the separate TEST gate must establish the baseline and regression behavior before this step can be completed.

## CI workflow and local reproduction

`.github/workflows/repository_ci.yml` defines one unconditional job named **Turtle repository CI** on `ubuntu-24.04`, with a 15-minute timeout. It runs for `pull_request` events targeting `main` and every `push` to `main`, without path filters or change-based job skipping. Pull requests use the event's merge revision; pushes use the pushed revision. The logs identify the event, event SHA, actual checked-out SHA, Python version, validator diagnostics/counts, and test results. A conflicting pull request may need its merge conflict resolved before GitHub can run ordinary PR checks.

Checkout does not persist credentials, and the workflow grants only `contents: read`. Python 3.13 and the pinned maintenance dependencies run in `.venv_ci`, as in local setup. There are no custom secrets, privileged PR events, artifact uploads, cache services, release triggers, or deployment jobs. Fork approval requirements can leave a run waiting; waiting, cancellation, or missing checks are not passing validation.

After successful setup, each validator and the regression suite uses `!cancelled() && steps.dependencies.outcome == 'success'` so an earlier validation failure does not skip later checks. Failed steps retain their failed result; no `continue-on-error` or success-masking command is used. A setup failure fails the job and prevents checks from running in an incomplete environment. Cancellation or timeout also leaves validation incomplete. The regression step requires the four existing validator test modules before discovery, avoiding success when those files are missing. Its unittest runner exits nonzero for failures, errors, unexpected successes, any skipped tests (including module/class skips), or zero tests run. The standard unittest CLI alone accepts skipped tests, so use the guarded runner below for the same result policy locally.

With the local environment active, run each command independently from the repository root and retain every exit status, even when an earlier command fails:

```bash
python scripts/ci/check_metadata.py
python scripts/ci/check_links.py
python scripts/ci/check_catalog.py
python scripts/ci/check_whitespace.py
```

Run the regression step with the same required-module checks and guarded runner as CI. The Bash wrapper stops on a missing/empty required module before discovery:

```bash
bash -e <<'BASH'
test -s tests/ci/test_metadata.py
test -s tests/ci/test_links.py
test -s tests/ci/test_catalog.py
test -s tests/ci/test_whitespace.py
python - <<'PY'
import sys
import unittest

suite = unittest.defaultTestLoader.discover("tests/ci", pattern="test_*.py")
result = unittest.TextTestRunner(verbosity=2).run(suite)
if result.skipped:
    print("CI regression validation failed: skipped tests are not allowed.", file=sys.stderr)
if result.testsRun == 0:
    print("CI regression validation failed: no tests ran.", file=sys.stderr)
sys.exit(0 if result.wasSuccessful() and result.testsRun > 0 and not result.skipped else 1)
PY
BASH
```

Local commands read the current tracked-file inventory, whereas a hosted checkout contains committed files. Include intended new scripts, tests, documentation, and link targets through the normal staging/review workflow before publication. A local pass neither proves hosted execution nor configures merge enforcement. Static checks also do not establish external URL availability, contract/scenario correctness, engineer comprehension, or compliance with Turtle's separate gates.

Action pins were checked on 2026-12-06 against the official releases and manifests: [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) at `3d3c42e5aac5ba805825da76410c181273ba90b1`, and [setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0) at `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`. Both use Node 24; their documented minimum runner version is 2.327.1. Standard GitHub-hosted runners supply the action runtime; Node is not a local validator dependency. When updating pins, verify the full commit, manifest/runtime compatibility, and relevant validation again. See [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) and [status expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions) for event, permissions, and failure-handling semantics.

## Separate publication and protection rollout

This runbook describes pending maintainer work. Writing the workflow does not publish it, configure protection, or establish that hosted checks pass. Publication and settings changes require a separately authorized rollout; do not bypass unfinished Turtle gates to bootstrap the workflow.

1. After local EXECUTE, VERIFY, ENGINEER CHECKPOINT, TEST, and PLAN STEP UPDATE gates, arrange bounded publication of the reviewed workflow, scripts, pins, and tests. If completed-work finalization rules prevent publishing the unfinished rollout, obtain an explicit bootstrap publication instruction. Do not mark rollout complete as a workaround.
2. Observe a real pull request targeting `main` and a separately authorized push to `main`. Confirm the event/checked-out SHAs and all four validator steps plus regression tests in each run. Record the exact **Turtle repository CI** check context and its GitHub Actions app identity from the observed check run; do not guess an app ID or substitute the workflow title **Repository CI**.
3. Before settings changes, freshly inspect `heriberto-codes/turtle_ai` visibility, administrative capability, Actions availability, `main` branch protection, and active repository rules. An earlier observation of absent protection is not current evidence. Read-only CLI examples are below; replace `CHECKED_SHA` with the full observed revision. A protection HTTP 404 means absent protection only after repository access and the API response establish that interpretation; authentication/network errors are blockers.

   ```bash
   gh api repos/heriberto-codes/turtle_ai
   gh api repos/heriberto-codes/turtle_ai/actions/permissions
   gh api repos/heriberto-codes/turtle_ai/branches/main/protection
   gh api repos/heriberto-codes/turtle_ai/rules/branches/main
   gh api --paginate repos/heriberto-codes/turtle_ai/commits/CHECKED_SHA/check-runs
   ```

4. In the repository's branch protection settings for `main`, require the observed **Turtle repository CI** status check and bind it to the observed GitHub Actions app where supported. Enable strict up-to-date checks and **Do not allow bypassing the above settings**, including administrators. Preserve every existing protection and applicable ruleset; add no review quota, merge queue, or unrelated policy. Keep force pushes and deletions disabled. If using an API update, build it from fresh complete settings rather than replacing protection with a minimal payload. Stop on unavailable capabilities or conflicting rules instead of weakening existing policy.
5. Read back effective protection and active rules after saving. Confirm strict checks, the exact context/app binding, administrator enforcement, and disabled force pushes/deletions. On a disposable PR branch, observe a representative invalid fixture blocking merge, then its reviewed correction passing. Inspect administrator-visible merge eligibility while checks are pending/failing; do not attempt a merge or bypass as a test. Never publish intentionally invalid input to `main`. Do not merge or push solely to manufacture rollout evidence without separate authorization.
6. Retain the checked SHAs, run links/results, settings readback, and blocked-merge evidence for the later gate. Missing PR/push runs, skipped validators, unavailable permissions, or incomplete enforcement evidence leave rollout pending.

[GitHub's protected-branch documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) explains required checks, strict up-to-date behavior, unique job names, and administrator bypass settings. Keep this job name unique across workflows. Administrators who can edit protection can still change the policy itself; enforcement governs merges under the configured policy. If a merge queue is introduced later, revisit event coverage before depending on this workflow.

## Manual release readiness and recovery

Before deliberately publishing a tag or GitHub Release, identify its exact commit and inspect the completed **Turtle repository CI** result and all validator/test steps for that revision. A passing PR merge revision does not establish that a different pushed/tagged commit passed. If the intended source revision has no passing hosted result, stop release publication until that evidence exists. Also complete the applicable human workflow and release review gates; CI does not replace them.

Release publication remains a separate maintainer action. This workflow creates no tag, release, package, or deployment and does not mechanically block manual GitHub Release publication. Recover from a validator or CI regression through a reviewed correction validated by the same checks and Turtle gates. Do not weaken checks or enforcement merely to obtain a pass. There is no automatic revert, installed-skill rollback, or centrally applied recovery for previously copied files.
