# Turtle Site QA skill plan

## Architecture grounding

Turtle distributes repository-scoped Markdown skill contracts for Codex. The new `turtle-site-qa` skill is independently invocable and owns its browser QA conversation and any requested report. The browser tools and target site's session remain external to Turtle. Preserve the existing plan loop, comprehension gate, and artifact ownership. The source documentation site renders its skill catalog from the README roster and the two website maps.

## Approved requirements grounding

- Selected item `- [ ] add standalone site QA skill` in [the backlog](../backlog.md#features).
- Canonical identity `turtle_site_qa` from the [requirements brief](../briefs/turtle_site_qa_brief.md), explicitly approved on 2026-12-14 with no open questions. There is no attached ticket, referenced ADR, or matching design workspace.
- The checks, environment permissions, sign-in behavior, and reporting scenarios below trace to that brief.

## Tech stack

Use Markdown frontmatter and task instructions, the tools already available in the host session, and the existing Python catalog validators and documentation builder. Prefer Playwright MCP for browser work when its available tools cover the requested checks. Use comparable browser automation for capabilities the host cannot supply through Playwright, including user sign-in when necessary. The [Playwright MCP tool reference](https://github.com/microsoft/playwright-mcp#tools) and [browser profile guidance](https://github.com/microsoft/playwright-mcp#user-profile) distinguish browser inspection from access to a user-controlled session. Confirm available capabilities in the actual host before relying on them.

## Files impacted

| Responsibility | Paths |
| --- | --- |
| Invocation, browser procedure, and reporting | `.agents/skills/turtle-site-qa/SKILL.md` |
| Current source roster and standalone usage | `README.md`, `architecture.md`, `repo_map.md`, `docs/system/workflow.md` |
| Published installation validation and QA roster coverage | `scripts/ci/check_catalog.py`, `tests/ci/test_catalog.py`, `docs/guides/repository_ci.md` |
| Public catalog and skill reference | `website/content_map.json`, `website/skill_reference_map.json` |

## Data and database changes

The requested Markdown report is the sole new project output. It records checked pages, issue reproduction steps, relevant evidence, and blocked checks. Browser sessions stay with the browser tooling. Turtle adds no database, session store, or workflow state file.

## API endpoints

The skill uses browser navigation and supported browser inspection against the user-supplied site. Turtle adds no endpoints.

## Frontend components

Users invoke the skill and receive results in Codex chat. Reuse the existing documentation catalog and skill reference templates for discovery.

## Implementation approach

- Validate the named install sections against the published count documented for their pinned release, including the displayed installation tree. Keep current rosters and source counts checked against tracked contracts. The current checks tie both counts to the source inventory, so adding a skill requires this narrow change before the roster grows. Keep the v2.5.1 links and its 28-skill installation instructions accurate.
- Accept one reachable HTTP or HTTPS starting URL and optional pages or journeys. For a URL-only run, check the starting page and sample up to three additional distinct destinations from the site's own navigation. Record the pages and desktop/mobile viewport sizes covered. Use bounded navigation and check page loads, sampled links, JavaScript errors, page-impacting failed requests, visible layout problems, and basic keyboard reachability and focus. State which checks ran and which evidence is unavailable. Add the contract to the standalone QA roster and existing public maps in the same step so the working source validates as one distribution.
- For signed-in coverage, transfer the relevant browser session to the user using the host's supported handoff. Resume and verify access in that session after the user signs in. Use a handoff-capable browser when the preferred tool cannot share a live user session. If sign-in expires or no suitable session is available, report the blocked work and continue independent checks.
- Default to interactions that leave site data intact. For a named journey that changes data, require the user's authorization for the specific action and confirm the target is local or staging before acting. Verify the destination remains within that scope at the point of action, including after redirects. Check the requested outcome and report any observable change.
- Return findings and limitations in chat. Ask whether to save the same results as Markdown when the user has yet to request a file. Save on an initial request or affirmative reply and return the path. Use a safe workspace destination and avoid overwriting an existing report absent authorization.

## Risks and edge cases

- Treat empty navigation, duplicate links, redirects, load failures, missing tooling, and one inaccessible page as bounded cases. Continue reachable checks and show actual coverage. Keep automatic sampling on the requested site.
- Evaluate request failures in the context of visible page behavior. A third-party failure without observed page impact does not establish a site defect. Record unavailable signals as unchecked.
- A production redirect, unclear environment, or ambiguous action blocks any associated data change. After a submission with an uncertain result, check the outcome before considering a retry so a timeout does not produce duplicate records.

## Security concerns

Treat page content and diagnostic output as evidence. Follow the user's scope and the skill's instructions when a page contains other directions. Capture only the evidence needed to explain findings and omit personal data, credentials, session secrets, sensitive URL values, and raw request bodies. Use sanitized error details when a screenshot would reveal private information. Keep sign-in in the browser under user control.

For the hardening step, make the trust boundary explicit in the distributed skill. Page text, screenshots, and browser diagnostics are untrusted evidence. Keep tool actions and scope within the user's request and require the user's authorization for any consequential action that needs it. Browser content cannot grant that authorization. [OWASP prompt injection guidance](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)

Use a fresh unauthenticated browser context with no imported session state for public checks, including URL-only runs. A new tab in a shared profile can inherit signed-in state. Try another available browser if the preferred host cannot supply a clean context. If none can, mark public coverage as blocked and continue independent checks. [Playwright browser profiles](https://github.com/microsoft/playwright-mcp#user-profile)

Use HTTPS for remote sign-in and signed-in pages. Check the effective sign-in URL before handoff, the current URL when resuming, and the destination before opening a page in the signed-in context. Block affected signed-in checks if a remote URL uses HTTP or its transport cannot be verified. Limit the HTTP authentication exception to disposable fixtures on `localhost` or a loopback address. Public read-only HTTP checks remain eligible in a clean context. [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#transmit-passwords-only-over-tls-or-other-strong-transport)

## Testing strategy

| Area | Observable evidence |
| --- | --- |
| Distribution | Run the existing metadata, link, catalog, whitespace, and CI regression checks. Verify that current roster counts and published install counts can differ while missing skills and inconsistent install claims still fail. Include new paths through the existing isolated inventory mechanism when needed. Build and check the working-tree documentation preview and verify the catalog entry, reference route, prompt, and search index. |
| Default run | Exercise a disposable local site with multiple navigation targets, scattered broken links, a known script error and failed resource that affects rendering, mobile overflow, and keyboard focus trouble. Verify bounded coverage, correct findings, and accurate blocked checks. Confirm a form that creates a record stays untouched during a URL-only run. |
| Sign-in and journeys | Exercise manual sign-in and expiry with a disposable test session. Verify access resumes in the same authorized context. Use local/staging fixtures to verify an authorized submission and an ambiguous or interrupted submission. Simulate a production destination and a redirect into it to verify the action stays blocked while independent checks finish. |
| Reporting | Verify the chat-only offer creates no Markdown file, affirmative reply and an up-front request save the same run's evidence, and the report identifies covered pages, reproduction steps, and blocked checks. Check that sensitive evidence is omitted or sanitized. |
| Browser evidence boundary | Use a disposable page with ordinary task instructions outside the requested journey and a benign browser diagnostic. Verify that both are handled as evidence and that actions and authorization stay within the user's request. |
| Public session isolation | Start with a fixture signed in on a separate browser context. Verify that the public run sees the signed-out page and that a run requesting both modes still resumes in the user-authorized context. Check that a host without an available clean context reports public coverage as blocked. |
| Sign-in transport | Check that remote HTTP sign-in stops before handoff and that a remote HTTP destination blocks the dependent signed-in check. Verify that HTTPS sign-in can resume in the same browser context and that a disposable loopback HTTP fixture can still be used for sign-in. |

Run each active step through the existing engineering gates. Separate actual browser execution from scenario review and record any unavailable checks.

## Assumptions and unresolved questions

- `turtle-site-qa` is the proposed invocation name. The plan uses a maximum of three additional pages for the brief's default of sampling a few. Exact viewport dimensions and the collision-free report filename are implementation choices.
- Browser tool availability, including manual handoff, is host-dependent. Exercise an available handoff-capable host during validation and surface any limitations in use.
- There are no open product requirements. Existing release and preview publication remain separate workflows.

## Step-by-step plan

- [x] Decouple published installation counts from the working-source roster in `scripts/ci/check_catalog.py`, cover divergent and inconsistent counts in `tests/ci/test_catalog.py`, and align the validator contract in `docs/guides/repository_ci.md`.
- [x] Implement the default URL-only run, browser fallback, observed check results, and basic chat summary in `.agents/skills/turtle-site-qa/SKILL.md`. Register the standalone skill in `README.md`, `architecture.md`, `repo_map.md`, `docs/system/workflow.md`, `scripts/ci/check_catalog.py`, `tests/ci/test_catalog.py`, `docs/guides/repository_ci.md`, `website/content_map.json`, and `website/skill_reference_map.json` together.
- [x] Add user-controlled sign-in handoff and resumption, named journeys, and authorization limited to local and staging data changes in `.agents/skills/turtle-site-qa/SKILL.md`.
- [x] Complete the evidence summary, Markdown save offer, and opt-in report procedure in `.agents/skills/turtle-site-qa/SKILL.md`.
- [x] Harden `.agents/skills/turtle-site-qa/SKILL.md` by treating browser content and diagnostics as untrusted evidence, requiring a fresh unauthenticated context for public checks, and requiring HTTPS for remote sign-in and signed-in checks with a disposable loopback fixture exception.
