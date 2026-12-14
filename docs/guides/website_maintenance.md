# Documentation Website Maintenance

The website tooling builds documentation from explicitly mapped public Markdown, templates, and assets. It also checks the generated site, packages it for container validation, and verifies release provenance. The website has its own validation workflow, separate from Turtle's installed skills and repository CI. The release publication workflow uses the checked static image for Fly deployment. Live hosting setup and rollout are pending.

## Local setup

Use Python 3.13 from the repository root with an isolated environment:

```bash
python3.13 -m venv .venv_website
source .venv_website/bin/activate
python -m pip install -r scripts/website/requirements.txt
```

Windows PowerShell activation is `.venv_website\Scripts\Activate.ps1`. Website dependencies remain separate from `scripts/ci/requirements.txt`. Pins were checked against published metadata on 2026-12-05: [markdown-it-py 4.3.0](https://pypi.org/project/markdown-it-py/4.3.0/) and its runtime dependency [mdurl 0.1.2](https://pypi.org/project/mdurl/0.1.2/). Both support Python 3.13; metadata compatibility is not evidence of an executed installation or passing tests.

## Fly.io setup

Use the Fly.io organization `hroman_codes-372` with app `turtle-ai-docs` in `iad` (Ashburn, Virginia). Fly.io reported the app name available on 2026-12-11. The default public address will be `https://turtle-ai-docs.fly.dev` after deployment. Fly.io selected Ashburn as the successor to Secaucus (`ewr`) in its region consolidation. [Fly.io region consolidation](https://community.fly.io/t/2027-region-consolidation/29308)

The launch target is one `shared-cpu-1x` Machine with 256 MB of RAM. The publication workflow uses `--ha=false` when it deploys the checked image. Fly Proxy redirects public HTTP requests to HTTPS, forwards traffic to NGINX on port 8080, and checks `GET /build_info.json` over the private network. When idle, the Machine can stop with zero instances kept running. An incoming request starts it again and may take longer to serve. [Fly app configuration](https://docs.fly.io/reference/configuration) · [Autostop and autostart](https://docs.fly.io/launch/autostop-autostart)

Fly's published `iad` rates as of 2026-12-11 put continuous compute for this Machine at about **US$2.19 per 30 days**. Autostop reduces compute charges to the running time. Budget separately for stopped root filesystem storage at $0.15 per GB-month and applicable North American egress at $0.02 per GB. This setup uses shared IPv4 and public IPv6 and requires no dedicated IPv4, volume, or database. [Fly pricing](https://fly.io/pricing/) · [Regional pricing example](https://www.fly.io/learn/host-a-remote-mcp-server/) · [Public networking](https://docs.fly.io/networking/services)

Once setup is separately authorized:

1. Create the empty app in the confirmed organization. Allocate shared IPv4 and public IPv6 for the app because the publication workflow passes `--no-public-ips`. Read back the app's organization, IPs, Machine list, and release history. The first deployment requires an empty Machine list and no release history. [Create a Fly app](https://docs.fly.io/flyctl/cmd/fly_apps_create) · [Public networking](https://docs.fly.io/networking/services)
2. Create a named, expiring deploy token scoped to that app. Use a secure input to store it as the `WEBSITE_FLY_DEPLOY_TOKEN` secret in the `website-production` GitHub Actions environment. Verify the secret name in that environment and keep the token value out of files and logs. [Fly app-scoped tokens](https://docs.fly.io/security/tokens#app-scoped-tokens) · [GitHub Actions secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)
3. Follow the [release publication workflow](#release-publication-workflow) for the separately authorized first deployment. Its `WEBSITE_FIRST_DEPLOYMENT` repository variable ties the empty-app check to the approved app and full release commit SHA.

## Website checks

The **Turtle website checks** job in `.github/workflows/website_checks.yml` runs for pull requests targeting `main` and pushes to `main`. It checks the event revision with read-only repository access and requires no configured secrets. It builds an unverified preview in a fresh runner directory and checks the generated structure, local links and fragments, and search coverage. The website regression suite exercises the build and release tools, browses the preview in Chromium, and builds and serves a checked site with Docker. Missing browser or container prerequisites, test failures, skipped tests, and empty test discovery fail the job.

To run the website regression suite locally, activate the website environment, start Docker with Buildx available, and install the test dependencies and Chromium:

```bash
python -m pip install -r scripts/website/requirements_test.txt
python -m playwright install chromium
python -B -m unittest discover -s tests/website -p 'test_*.py' -v
```

On Ubuntu, use `python -m playwright install --with-deps chromium` to include the browser's system dependencies. The test requirements include the build pins and add [Playwright 1.65.3](https://pypi.org/project/playwright/1.65.3/) and its runtime dependency [greenlet 3.5.6](https://pypi.org/project/greenlet/3.5.6/). For a separate build and structure check, use the preview commands below with a fresh output path.

## Build a preview

```bash
python scripts/website/build.py --source-root . --release working_tree --output-root website/dist --output website/dist/preview_01
python scripts/website/check_site.py --source-root . --release working_tree --output-root website/dist --output website/dist/preview_01
python -m http.server 8080 --bind 127.0.0.1 --directory website/dist/preview_01
```

Open `http://127.0.0.1:8080/` and stop the local server with Ctrl-C. Use a new directory such as `website/dist/preview_02` for the next build. The builder refuses nonempty destinations and never deletes or overwrites output. The environment, output, and website Python caches are narrowly ignored by Git. Do not serve the source repository itself.

The source, release label, and both output arguments are required for build and check. Paths resolve from the invoking working directory. `--source-root` contains both the content and the website map and templates. In preview mode `--release` is a display label, escaped in HTML. Every preview page says **Unverified preview**, even if the label resembles a release tag.

`--output-root` explicitly bounds writes; `--output` must equal it or be its descendant. The boundary cannot contain the source tree. A boundary inside the source tree must be under `website/dist/`; an external boundary is also supported, for example `--output-root /private/tmp/turtle_website --output /private/tmp/turtle_website/preview_01` on macOS. Use the real path to temporary storage, since input/output paths containing symbolic links (including a symlinked parent) are rejected. Output must be new or empty. Inputs are validated and rendered before writing; a filesystem failure can leave partial output, so retry in a fresh directory.

## Check a built preview

Run the checker with the same arguments as the build. It compares the output with the public source inventory and checks HTML landmarks, links, anchors, and search coverage. Missing, changed, unexpected, or symlinked output fails with a nonzero exit status. The checker reads the output in place.

The builder writes public metadata at `/build_info.json` with `release` and `commit` fields. Preview builds always emit a null commit. Preview callers can pass `--source-commit` with a 40-character lowercase SHA to validate that the label matches the featured, newest mapped release.

## Select and verify a release

`scripts/website/releases.py --repository OWNER/NAME select --event-name release --event PATH` reads a GitHub publication payload and returns a JSON decision. It uses the paginated GitHub release list, compares stable versions numerically, and resolves the selected tag to its commit. A build decision includes the release ID, tag, and full commit SHA. GitHub requests optionally use `GITHUB_TOKEN` from the environment.

Run both website commands from the selected checkout and pass the returned tag and SHA as `--release` and `--source-commit`, along with `--verified-release`. The checkout must be clean, the local tag must peel to the same commit as HEAD, and the website tools and consumed content must match the committed bytes. The release note heading and tag field must both use the exact selected tag, and the note must be the newest mapped release and the README's featured release. The filename keeps the numeric version in the `vMAJOR_MINOR_PATCH.md` format. The generated metadata retains the exact tag and commit, and repository evidence links use that commit.

Immediately before deployment, run `revalidate` with the same repository, `--release-id`, `--release`, `--source-commit`, and the site's HTTPS origin as `--site-url`. It refreshes the GitHub selection and tag resolution and compares the candidate with the served build metadata. Obsolete and already served candidates return a skip decision. Unreadable or preview provenance, inconsistent pagination, and conflicting tag or commit evidence fail. Use `--first-deployment` only after independently verifying that the site has never been deployed. That flag permits a missing metadata file with HTTP 404.

## Release publication workflow

**Website Publish** runs when a GitHub Release is published. The release tool selects the highest eligible stable version and resolves its tag to a commit. The workflow requires the selected tag and commit to match the release event checkout. It checks a fresh verified build with the pinned Python dependencies and runs the Python, Chromium, and Docker regressions. Missing suites, empty discovery, skipped tests, or failed checks stop publication. [GitHub release events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)

The workflow packages the checked files with the container configuration from the same commit. It compares the image's web root with the checked output, pushes the image to the app's private Fly registry, and confirms the returned digest resolves to the same image. The job logs the tag, commit, and digest and passes that digest to Fly. The app name and deployment configuration come from `website/fly.toml` in the release. The deployment job uses the `website-production` environment. Its **Publish and deploy the checked image** step passes the `WEBSITE_FLY_DEPLOY_TOKEN` secret to Fly CLI through the `FLY_API_TOKEN` environment variable. Public ingress is provisioned during separate app setup. [Fly registry](https://docs.fly.io/blueprints/using-the-fly-docker-registry) · [Fly deploy command](https://docs.fly.io/flyctl/cmd/fly_deploy)

One concurrency group covers selection through deployment. The workflow revalidates the GitHub release and the deployed site's `/build_info.json` before pushing the image and again just before deployment. The job logs a skip if a newer stable release appears or the site already serves the candidate. For the first deployment, the `WEBSITE_FIRST_DEPLOYMENT` repository variable must match `APP@FULL_COMMIT_SHA`. At each recheck, authenticated Fly readbacks must confirm an empty Machine list and no release history before the workflow passes `--verified-empty-app`. This flag lets release revalidation proceed without a public provenance response while still requiring the same GitHub release and commit. Clear the variable after bootstrap. [GitHub Actions concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

## Validate the static container locally

Run from the repository root with the website Python environment active and Docker running. Build and check the output in a fresh staging directory. The commands stop before packaging if the build or checker fails.

```bash
mkdir -p website/dist &&
site_context=$(mktemp -d website/dist/container_XXXXXX) &&
python scripts/website/build.py --source-root . --release working_tree \
  --output-root "$site_context" --output "$site_context/site" &&
python scripts/website/check_site.py --source-root . --release working_tree \
  --output-root "$site_context" --output "$site_context/site" &&
cp website/Dockerfile website/nginx.conf website/.dockerignore "$site_context/" &&
docker build --tag turtle-ai-docs:local "$site_context"
```

The staged Docker context contains the checked `site/` tree and the container files. NGINX runs as its unprivileged user and serves only that tree using the image's MIME type mappings. The [NGINX 1.30.9 Alpine image](https://github.com/nginx/docker-nginx-unprivileged/pkgs/container/nginx-unprivileged/1733953924?tag=1.30.9-alpine) is pinned to the publisher's multi-platform digest. The server sends `Cache-Control: no-cache` and serves fresh bytes when asked to revalidate documentation URLs. Its health check reads the original build metadata from `/build_info.json`.

Stop any preview already using port 8080, then start the container.

```bash
docker run --detach --rm --name turtle-ai-docs-local \
  --publish 127.0.0.1:8080:8080 turtle-ai-docs:local
```

Check that the home page, deep link, static assets, and search index return HTTP 200 with their expected content types and cache headers. The slashless route should redirect to the directory route. The missing route should return HTTP 404 with the generated recovery page.

```bash
site_url=http://127.0.0.1:8080
curl -fsSI "$site_url/"
curl -sSI "$site_url/guides/engineering"
curl -fsSI "$site_url/guides/engineering/"
curl -fsSI "$site_url/static/styles.css"
curl -fsSI "$site_url/static/search.js"
curl -fsSI "$site_url/assets/turtleAI.png"
curl -fsSI "$site_url/search_index.json"
curl -sS -o "$site_context/served_404.html" -w '%{http_code}\n' "$site_url/missing/"
cmp "$site_context/site/404.html" "$site_context/served_404.html"
curl -fsS "$site_url/build_info.json" -o "$site_context/served_build_info.json"
cmp "$site_context/site/build_info.json" "$site_context/served_build_info.json"
docker inspect --format '{{.State.Health.Status}}' turtle-ai-docs-local
docker cp turtle-ai-docs-local:/srv/turtle_ai_docs "$site_context/packaged_site"
diff -r "$site_context/site" "$site_context/packaged_site"
docker stop turtle-ai-docs-local
```

The health status should become `healthy` after the first successful probe. An empty `diff` confirms that the packaged web root matches the checked output, including the absence of source files and extra paths.

## Current content boundary

`website/content_map.json` schema version 1 requires `pages` and permits `assets`, `external_sources`, and `readme_setup`. Unknown fields and duplicate JSON keys fail. Each page has `source`, `route`, `title`, and an optional `section` or `readme_setup_before` selector. Routes are lowercase directory-index paths using letters, digits, underscores, and hyphens, with leading and trailing `/`. Sources use canonical repository-relative paths. Duplicate routes or identical source/section selections fail; the same source may supply distinct selected sections and one whole-document page.

The current map explicitly lists `docs/guides/introduction.md` at `/`, the complete README at `/guides/overview/`, the engineering guide, the source-maintainer Repository Validation guide (`docs/guides/repository_ci.md`) at `/guides/repository_ci/`, the four public system documents, current skill contracts and their supporting references, and published release notes. Mapped Markdown renders inside the approved shared shell/footer. The landing uses `website/templates/home.html` with source-derived summaries and a setup chooser. The dedicated catalog at `/skills/` groups mapped skills from the README table, and each skill reference combines selected sections with access to its full contract and supporting pages. Nothing is discovered recursively at build time. Adding a file does not publish it: a maintainer must admit it in the map. Public paths are README, lowercase Markdown paths in `docs/guides/`, `docs/system/`, `docs/releases/`, and `SKILL.md` or named `references/*.md` within `turtle-*` skill directories. Internal briefs, plans, actual design state, hidden/environment files, and other paths cannot become pages. Release-note inputs must begin with a level-one title, a blank line, and `Status: **Released**` on its own line followed by a blank line; a marker in a later example cannot substitute for that header.

Initial `---` frontmatter is masked without interpreting YAML, preserving source line positions. An unclosed delimiter fails. Metadata is not rendered or executed.

## Sections, headings, and prompts

The renderer parses CommonMark plus the parser's built-in table rule, using the pinned [token API](https://markdown-it-py.readthedocs.io/en/latest/using.html#the-token-stream). It retains fenced/indented code and inline-code tokens; snippets and prompts are never executed, substituted, or reformatted. Normal Markdown entity escaping still applies in the HTML representation. Reference-style Markdown links are resolved while parsing the whole document, before extracting a section.

Heading IDs follow the repository link checker's GitHub-style rules: lowercase visible text, retain Unicode letters/marks/numbers plus `-` and `_`, remove punctuation/symbols, and replace ordinary spaces with hyphens. An otherwise empty ID becomes `section`. Duplicates receive `-1`, `-2`, and so on, reserving explicit HTML anchors first. IDs are assigned in the full source before extraction, so a selected heading retains its full-document ID. Inline code and image alt text contribute visible heading text.

An optional `section` selects the exact generated ID of a heading outside lists/quotes, including that heading and all content until the next heading of equal or shallower depth. For example, a page with `"source": "README.md", "section": "install-turtle-in-your-project"` reuses the installation section without copying its prompts. Unknown selectors fail. A section boundary that would split raw HTML, such as half a disclosure, fails rather than producing malformed output.

`website/skill_reference_map.json` requires one entry for each mapped whole skill contract. The `purpose`, `example_context`, `outputs`, and `handoff` selectors use the same heading IDs. A string selects a section in the skill contract. An object can select a `section` in another mapped whole public `source` and optionally end at a `stop_before` heading. The prompt uses the skill's Codex invocation with its selected context unless an `example_prompt` selector names the exact `first_line` of a documented inline or fenced invocation. The builder preserves the text of a matching multiline prompt. Missing fields, missing or extra skills, empty or unknown sections, and missing or ambiguous prompt matches fail the build.

The catalog and skill headings share the published workflow table's purpose for each skill. Skills without a workflow table row use the opening sentence of the first paragraph in their mapped purpose, including prose in a list item. A skill handoff panel preserves source links and links exact inline-code mentions of other mapped skills to their reference pages. The surrounding gate and stop instructions and prompt text are preserved.

The setup chooser at `/getting_started/` and on the landing page links to `/getting_started/existing/` and `/getting_started/new/`. The radio preview is optional and direct links work without JavaScript. Each guide's `readme_setup_before` selector inserts the shared README sections from `readme_setup` before the first-workflow heading. The build presents preparation, installation, installation check, foundation, and first workflow in native disclosures. Preparation starts expanded, and installation contains a separate manual-copy disclosure. Headings retain their source IDs and relative links to other included setup stages stay on the active guide.

## Supported HTML policy

Raw HTML is parsed for validation, then rebuilt through a strict allowlist before reaching the template; arbitrary source HTML is never passed through. This supplements the parser's [security guidance](https://markdown-it-py.readthedocs.io/en/latest/security.html). The supported tags are `p`, `div`, `span`, `a`, `img`, `br`, `hr`, `details`, `summary`, `strong`, `em`, `b`, `i`, `code`, `pre`, `ul`, `ol`, `li`, `table`, `thead`, `tbody`, `tr`, `th`, `td`, and `blockquote`. Tags must balance and nest correctly. HTML blocks retain CommonMark's normal behavior: Markdown inside an HTML block is literal unless separated as Markdown by blank lines.

Every allowed tag may have `id`; links also permit `href`, `name`, and `title`; images require `src` and `alt` and permit `width`, `height`, and `title`. Paragraphs/divs permit `align` with `left`, `center`, or `right`; details permit boolean `open`; table cells permit `colspan` and `rowspan`. Dimensions/spans are positive integers of at most four digits. Explicit IDs/named anchors must be nonempty, unique, and contain no whitespace or markup characters. Other tags/attributes, duplicate attributes, comments, declarations, and processing instructions fail. Scripts, styles, event handlers, embedded documents, and forms are outside the policy. Text and attribute values are escaped when rebuilt; malformed fragments that parse as text remain inert escaped text.

The existing prompt placeholders `<paste FULL output here>` and `<paste tests from TEST mode A here>` are recognized only with those exact spellings and emitted as escaped literal text. They do not admit a `paste` tag or additional attributes. Markdown image descriptions become escaped alt text; their inline markup creates no elements or anchors and does not supply link or asset references for validation. The image's own source is still validated and rewritten.

HTTP, HTTPS, and mailto links are permitted; external images require HTTP or HTTPS. Unsafe schemes, credentials, controls, backslashes, and protocol-relative URLs in recognized links fail. Markdown that the parser refuses to recognize as a link stays inert literal text. Code examples containing HTML or URLs are preserved as code, outside the raw-HTML policy.

## Source links and assets

Markdown and allowed HTML links resolve relative to their original source file. Repository-root `/` paths are also supported. UTF-8 percent-encoded paths/fragments are decoded for lookup; malformed encoding, query strings on local links, path escapes, unmapped targets, and missing fragments fail before output is written. Links become absolute site routes with encoded fragments. A whole-source page is preferred when available; otherwise the first matching selected section by route supplies a linked heading. Fragment-free links require a whole-source page.

`assets` explicitly maps raster source paths under `assets/` to `/assets/` output URLs. PNG, JPEG, and WebP are supported; SVG and other active/document formats are not admitted by this policy. Mapped assets must exist without symbolic links. Their references are validated and rewritten, and their exact bytes are copied to the declared output URLs. The shell uses the already mapped 1024px logo through a CSS viewport to hide its embedded tagline; the source asset stays unchanged. The build emits `styles.css`, `navigation.js`, and `search.js` at `/static/`, along with `setup.js` when the setup chooser is mapped. No recursive static/asset discovery or copying occurs; symbolic links remain rejected. All asset bytes and shell files are read before output is created.

`external_sources` declares intentional repository-only evidence: LICENSE, the root architecture/map, individually named completed feature records, and the exact `.github/workflows/repository_ci.yml` path. These files are linked externally and never read, rendered, or copied by the build. The CI workflow exception permits only a repository link; YAML cannot be mapped as a page or asset, and no other workflow or configuration path is admitted. There is no general fallback for excluded tracking artifacts or unmapped public documents. Verified builds pin repository links to the selected commit. Preview links use the supplied label when it has `vMAJOR.MINOR.PATCH` syntax and use `main` for other labels. External URLs are preserved without network requests.

Missing/unreadable public sources, invalid maps/routes/selectors, unsafe HTML/URLs, unresolved references, and duplicate anchors fail with nonzero diagnostics identifying the public source or map entry where possible. All mapped pages render before any output directory is created. Titles and release labels remain escaped. Given identical inputs and dependency pins, output uses the same UTF-8/LF HTML and sorted routes without timestamps or machine paths.

## Shared shell and resource footer

The shared template uses escaped `title`/`release`/`getting_started` values and build-authored `wordmark`, `context`, `navigation`, `footer_navigation`, and rendered `content` substitutions. Unknown or missing placeholders fail. The mapped README overview, installation/catalog headings, public workflow/design/engineering guides, release-notes pointer, license evidence, and released logo are required shell inputs. `site_content`, `site_navigation`, `search_heading`, `search_input`, and `search_results` are reserved IDs.

Navigation links resolve to mapped content. On the landing, topic links jump to the real getting-started, catalog, guide, and release sections. On reading pages and in the resource footer, the setup link opens `/getting_started/`. The catalog link opens `/skills/`, and the release link follows the README release-notes pointer. The header shows the release label and identifies the build as a preview or a stable release. Release articles also show their reading context. The MIT license link follows the repository evidence policy.

Above 1080px the sidebar is 264px; intermediate widths use 230px. The reading/footer boundary is 900px. At 760px and below, Menu controls an in-flow topic disclosure immediately after the header; Escape returns focus to Menu. Without JavaScript, topic links remain visible and the inactive Menu button stays hidden. Native links, skip navigation, heading fragments, and Back to top work without script; JavaScript additionally focuses anchor destinations, opens enclosing disclosures for deep links, and updates current-topic indication. Focus has a visible blue outline. Tables/code scroll within the reading width. The footer groups Learn, Workflows, and Project remain visible on phones. The complete **© 2026 HROMAN CODES, LLC · Turtle AI** credit links to `https://heriberto.codes` in a new tab with `rel="noopener noreferrer"` and a minimum 44px target height.

## Landing composition

`website/templates/home.html` contains presentation markup and interface labels. `docs/guides/introduction.md` supplies the headline, lead, current-documentation explanation, and honest preview limitations. The builder composes the README product-definition paragraph, `before-you-start` prerequisites, and the first paragraphs of `path-a-design-workflow` and `path-b-engineering-workflow`. Installation and other full README anchors resolve to `/guides/overview/`; the homepage does not duplicate installation prompts or copy mockup content.

The first table under README's `skill-catalog` selector supplies category names and skill membership. Its unique names must exactly cover all explicitly mapped whole `SKILL.md` pages; supporting reference pages do not inflate counts. Counts and links derive from this reconciliation without a fixed version or skill total. The first table under the shared workflow's `implementation-loop` selector supplies the four gate purposes, conditional debug explanation, and separately gated plan-step update. Missing sections, required rows, mapped skills, or the product-definition paragraph stop the build rather than silently omitting summaries. Composition reuses the renderer's source-relative link and safe-HTML policy.

The featured release follows the README's mapped release-notes pointer. Other explicitly mapped released notes appear in descending numeric filename version order. Verified builds require the featured release to match the selected tag.

The landing retains the paired B introduction/checkpoint panel, ordered getting-started/catalog/guides/releases sections, semantic lists, responsive cards, and shared footer. Both documented local preview commands retain preview provenance.

## Documentation search

`/search_index.json` is generated from the rendered reading content of every mapped page, including historical release notes and text within disclosures. The index retains headings and fragments from the emitted HTML. It excludes shell navigation, form controls, hidden content, and fenced code. Inline commands remain searchable.

The pane follows the landing introduction or the article body. Search matches every entered keyword case-insensitively and accepts a leading `$` on skill names. Results link to the most relevant heading when available. Press Ctrl+K or Cmd+K to focus the input, then Tab to a result and Enter to open it. Clear returns focus to the input. Suggested pages are native links and remain available without JavaScript or when the index cannot load.
