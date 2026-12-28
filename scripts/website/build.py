"""Build explicitly mapped documentation without network access."""

import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from string import Template
from urllib.parse import quote

from content import (
    BuildError, Content, SKILL_REFERENCE_SECTIONS, input_path, reject_symlinks, release_version,
    stable_version,
)
from releases import ReleaseSnapshot
from render import (
    Renderer, close_guide_table, heading_slug, heading_text, open_guide_table, prompt_block,
    render_prompt_fence, walk,
)

try:
    from markdown_it import MarkdownIt
except ImportError:
    MarkdownIt = None


CATALOG_ROUTE = "/skills/"
CATALOG_CATEGORIES = {
    "Foundation": ("foundation", "Set up your project", "Establish repository rules, architecture, and navigation."),
    "Discovery": ("discovery", "Define the work", "Explore ideas, clarify requirements, and organize work."),
    "Design (optional)": ("design", "Design the experience", "Review visual choices before implementation planning."),
    "Planning": ("planning", "Make a plan", "Turn one selected feature into small, ordered steps."),
    "Implementation": ("engineering", "Build one step", "Implement, verify, understand, and test the active step."),
    "Hardening": ("hardening", "Review completed work", "Inspect security and performance risks before finalization."),
    "Finalization": ("finalization", "Finish and share", "Record completion, then stage, commit, and publish separately."),
}
SKILL_SECTIONS = {
    "skill_use": "When to use it",
    "skill_prompt": "Example prompt",
    "skill_outputs": "What you get",
    "skill_handoff": "What happens next",
    "skill_source": "Scope and source",
}

ENGINEERING_SOURCE = "docs/guides/planning_workflow.md"
ENGINEERING_JUMPS = {
    "build-one-plan-step-at-a-time": "Build one plan step at a time",
    "resume-existing-work": "Resume existing work",
}

RELEASES_ROUTE = "/releases/"
UPGRADES_ROUTE = "/upgrades/"
NOT_FOUND_ROUTE = "/404.html"
SEARCH_INDEX_ROUTE = "/search_index.json"
BUILD_INFO_ROUTE = "/build_info.json"
HOME_VIDEO_POSTER = "assets/turtle_ai_youtube_thumbnail.jpg"

SETUP_ROUTE = "/getting_started/"
SETUP_PATHS = {
    "existing": ("/getting_started/existing/", "Existing project"),
    "new": ("/getting_started/new/", "New repository"),
}


SEARCH_PLACEMENT = "<!-- search-placement -->"
SHELL_IDS = {"site_content", "site_navigation", "search_heading", "search_input", "search_results"}


def shell_links(content: Content, renderer: Renderer) -> dict:
    """Resolve shell destinations against this build's mapped source corpus."""
    routes = {page["route"] for page in content.pages}
    if "/" not in routes or "README.md" not in renderer.documents:
        raise BuildError("shared shell requires a mapped README overview")
    getting_started = (SETUP_ROUTE if SETUP_ROUTE in routes else
                       renderer.resolve("README.md", "#install-turtle-in-your-project"))
    catalog = (CATALOG_ROUTE if CATALOG_ROUTE in routes else
               renderer.resolve("README.md", "#skill-catalog"))
    guides = ("/#guides" if any("article_sections" in page for page in content.pages)
              else renderer.resolve("README.md", "docs/system/workflow.md"))
    releases = RELEASES_ROUTE if RELEASES_ROUTE in routes else readme_release_route(renderer)
    return {
        "Overview": "/",
        "Get started": getting_started,
        "Skill catalog": catalog,
        "Workflow guides": guides,
        "Releases": releases,
        "Design guide": renderer.resolve("README.md", "docs/system/design-workflow.md"),
        "Engineering guide": renderer.resolve("README.md", ENGINEERING_SOURCE),
        "GitHub": "https://github.com/heriberto-codes/turtle_ai",
        "MIT license": renderer.resolve("README.md", "LICENSE"),
    }


def readme_release_route(renderer: Renderer) -> str:
    """Follow the first README release-notes pointer within the preview corpus."""
    readme = "README.md"
    href = next((token.attrGet("href") for token in walk(renderer.documents[readme][0])
                 if token.type == "link_open"
                 and (token.attrGet("href") or "").startswith("docs/releases/")), None)
    if href is None:
        raise BuildError("README.md: shared shell requires a mapped release-notes link")
    return renderer.resolve(readme, href)


def shell_navigation(links: dict, page: dict) -> tuple[str, str]:
    """Author shell markup using only escaped URLs and fixed navigation labels."""
    route = page["route"]
    current = ("Get started" if route.startswith(SETUP_ROUTE) else
               "Skill catalog" if route.startswith(CATALOG_ROUTE) else
               "Releases" if route.startswith(RELEASES_ROUTE) or route == UPGRADES_ROUTE else
               "Overview" if page["source"] == "README.md" else
               "Workflow guides" if route.startswith("/guides/") else
               None if route == NOT_FOUND_ROUTE else "Overview")
    navigation = []
    landing_links = {"Overview": "/", "Get started": "/#get_started", "Skill catalog": "/#skills",
                     "Workflow guides": "/#guides", "Releases": "/#releases"}
    for label in ("Overview", "Get started", "Skill catalog", "Workflow guides", "Releases"):
        selected = ' aria-current="page" data-current-topic="true"' if label == current else ""
        destination = landing_links[label] if route == "/" else links[label]
        navigation.append(f'        <a href="{escape(destination, quote=True)}"{selected}>{label}</a>')
    footer = []
    for group, labels in (("Learn", ("Get started", "Skill catalog")),
                          ("Workflows", ("Design guide", "Engineering guide")),
                          ("Project", ("Releases", "GitHub", "MIT license"))):
        footer.append(f"              <div><h2>{group}</h2>")
        for label in labels:
            text = "Release notes" if label == "Releases" else label
            arrow = ' <span aria-label="external link">↗</span>' if label in {"GitHub", "MIT license"} else ""
            footer.append(f'                <a href="{escape(links[label], quote=True)}">{text}{arrow}</a>')
        footer.append("              </div>")
    return "\n".join(navigation), "\n".join(footer)


def source_section(renderer: Renderer, source: str, selector: str) -> list:
    """Select from prepared tokens; missing source shapes are build errors."""
    if source not in renderer.documents or selector not in renderer.documents[source][1]:
        raise BuildError(f"{source}: landing section selector {selector} is missing")
    tokens, sections = renderer.documents[source]
    start, end = sections[selector]
    return tokens[start:end]


def first_paragraph(tokens: list, source: str, *, allow_nested: bool = False) -> list:
    for start, token in enumerate(tokens):
        if token.type == "paragraph_open" and (allow_nested or token.level == 0):
            end = next(index for index in range(start + 1, len(tokens))
                       if tokens[index].type == "paragraph_close" and tokens[index].level == token.level)
            return tokens[start:end + 1]
    expected = "summary requires a paragraph" if allow_nested else "landing summary requires a top-level paragraph"
    raise BuildError(f"{source}: {expected}")


def table_rows(tokens: list, source: str) -> list:
    """Read the first source table's body cells without interpreting its prose."""
    start = next((index for index, token in enumerate(tokens) if token.type == "table_open"), None)
    if start is None:
        raise BuildError(f"{source}: landing summary requires a source table")
    end = next(index for index in range(start + 1, len(tokens)) if tokens[index].type == "table_close")
    rows, row, cell = [], None, None
    for token in tokens[start:end]:
        if token.type == "tr_open":
            row = []
        elif token.type == "td_open":
            cell = []
        elif token.type == "inline" and cell is not None:
            cell.extend(token.children or [])
        elif token.type == "td_close":
            row.append(cell)
            cell = None
        elif token.type == "tr_close" and row:
            rows.append(row)
    if not rows:
        raise BuildError(f"{source}: landing summary requires table body rows")
    return rows


def setup_stage(renderer: Renderer, source: str, tokens: list, *,
                local_fragments: frozenset[str] = frozenset(), expanded: bool = False) -> str:
    """Keep the original heading ID and Markdown inside a native disclosure."""
    heading = renderer.render_tokens(source, tokens[:3], local_fragments=local_fragments)
    body = tokens[3:]
    manual = next((index for index, token in enumerate(body)
                   if token.type == "heading_open" and token.attrGet("id") == "option-b-install-manually"), None)
    if manual is None:
        instructions = renderer.render_tokens(
            source, body, local_fragments=local_fragments, copy_prompts=True,
        )
    else:
        instructions = renderer.render_tokens(
            source, body[:manual], local_fragments=local_fragments, copy_prompts=True,
        )
        instructions += setup_stage(renderer, source, body[manual:], local_fragments=local_fragments)
    opened = " open" if expanded else ""
    return (f'<details class="setup-stage"{opened}><summary>{heading}</summary>\n'
            f'<div class="setup-stage-body">{instructions}</div></details>\n')


def setup_guide(renderer: Renderer, page: dict) -> str:
    source = page["source"]
    tokens, sections = renderer.documents[source]
    before = page["readme_setup_before"]
    preparation = "prepare-your-project"
    if preparation not in sections or sections[preparation][0] >= sections[before][0]:
        raise BuildError(f"{source}: setup requires preparation before the first workflow")
    prep_start = sections[preparation][0]
    workflow_start = sections[before][0]

    readme = renderer.readme_setup
    shared_stages = ("install-turtle-in-your-project", "check-your-installation", "set-up-your-project-foundation")
    boundaries = [(token.attrGet("id"), index) for index, token in enumerate(readme)
                  if token.type == "heading_open" and token.attrGet("id") in shared_stages]
    if tuple(heading for heading, _ in boundaries) != shared_stages or boundaries[0][1] != 0:
        raise BuildError("README.md: setup guide requires installation, check, and foundation stages")
    installation, check, foundation = (index for _, index in boundaries)
    stages = [(source, tokens[prep_start:workflow_start]),
              ("README.md", readme[installation:check]),
              ("README.md", readme[check:foundation]),
              ("README.md", readme[foundation:]),
              (source, tokens[workflow_start:])]

    path_links = []
    for route, label in SETUP_PATHS.values():
        current = ' aria-current="page"' if route == page["route"] else ""
        path_links.append(f'<a href="{route}"{current}>{label}</a>')

    stage_links, panels = [], []
    for index, (origin, stage) in enumerate(stages):
        identifier = escape(stage[0].attrGet("id"), quote=True)
        label = escape(heading_text(stage[1].children or []))
        stage_links.append(f'<a href="#{identifier}">{label}</a>')
        fragments = frozenset(renderer.readme_setup_anchors) if origin == "README.md" else frozenset()
        panels.append(setup_stage(renderer, origin, stage, local_fragments=fragments, expanded=index == 0))
    return (f'<article class="setup-guide">{renderer.render_tokens(source, tokens[:prep_start])}'
            f'<nav class="setup-paths" aria-label="Project starting point">{"".join(path_links)}</nav>'
            f'<nav class="setup-stage-links" aria-label="Setup stages">{"".join(stage_links)}</nav>'
            + "".join(panels) + "</article>")


def catalog_inventory(content: Content, renderer: Renderer) -> tuple[dict, list]:
    """Share the README category order and whole-contract coverage with the landing."""
    names_by_source = {source: name for name, source in content.skill_sources.items()}
    skill_pages = {names_by_source[page["source"]]: page for page in content.pages
                   if page["source"] in names_by_source and "section" not in page}
    categories, seen, identifiers = [], set(), set()
    slots = table_rows(source_section(renderer, "README.md", "skill-catalog"), "README.md")
    for cells in slots:
        if len(cells) != 2:
            raise BuildError("README.md: landing catalog requires Category and Skills cells")
        label = heading_text(cells[0])
        identifier, title, description = CATALOG_CATEGORIES.get(label, (heading_slug(label), label, ""))
        names = [token.content for token in cells[1] if token.type == "code_inline"]
        if not label.strip() or identifier in identifiers:
            raise BuildError("README.md: skill catalog requires unique nonempty categories")
        if (not names or len(names) != len(set(names))
                or any(name not in skill_pages or name in seen for name in names)):
            raise BuildError("README.md: landing catalog has duplicate or unmapped skills")
        seen.update(names)
        identifiers.add(identifier)
        categories.append((identifier, label, title, description, names))
    if seen != set(skill_pages):
        raise BuildError("README.md: landing catalog must cover every mapped whole-skill reference")
    return skill_pages, categories


def skill_count_label(count: int) -> str:
    return f"{count} skill" if count == 1 else f"{count} skills"


def catalog_summaries(renderer: Renderer, skill_pages: dict) -> dict:
    """Use the workflow's named skill purposes, with contract prose for other skills."""
    workflow = "docs/system/workflow.md"
    _, sections = renderer.documents.get(workflow, ([], {}))
    summaries = {}
    for section in ("foundation", "discovery", "optional-design", "planning",
                    "implementation-loop", "hardening", "finalization"):
        if section not in sections:
            continue
        for cells in table_rows(source_section(renderer, workflow, section), workflow):
            purpose = heading_text(cells[-1]).strip()
            if not purpose:
                continue
            for cell in cells[:-1]:
                for token in cell:
                    name = token.content.removeprefix("$")
                    if token.type == "code_inline" and token.content.startswith("$") and name in skill_pages:
                        summaries[name] = purpose

    for name in skill_pages.keys() - summaries.keys():
        source, tokens = renderer.skill_references[name]["purpose"]
        paragraph = first_paragraph(tokens, source, allow_nested=True)
        purpose = heading_text(paragraph[1].children or []).strip()
        sentence, separator, _ = purpose.partition(". ")
        summaries[name] = sentence + ("." if separator else "")
    return summaries


def category_cards(skill_pages: dict, categories: list, catalog_link: str) -> str:
    cards = []
    for identifier, label, title, description, names in categories:
        count = skill_count_label(len(names))
        if catalog_link == CATALOG_ROUTE:
            href = CATALOG_ROUTE + "#" + quote(identifier)
            detail = f'<p>{escape(description)}</p>' if description else ""
            cards.append(f'<a class="catalog-card" href="{escape(href, quote=True)}">'
                         f'<p class="catalog-meta">{escape(label)} · {count}</p>'
                         f'<h3>{escape(title)}</h3>{detail}'
                         '<span class="catalog-arrow" aria-hidden="true">↗</span></a>')
        else:
            members = "".join(f'<li><a href="{escape(skill_pages[name]["route"], quote=True)}">'
                              f'<code>{escape(name)}</code></a></li>' for name in names)
            cards.append(f'<div class="home-card"><h3>{escape(label)}</h3><p class="home-count">{count}</p>'
                         f'<ul class="home-skill-links">{members}</ul></div>')
    return "\n".join(cards)


def catalog_body(template: Template, inventory: tuple, summaries: dict) -> str:
    skill_pages, categories = inventory
    jumps, groups = [], []
    for identifier, label, _, description, names in categories:
        anchor = escape(identifier, quote=True)
        jumps.append(f'<a href="#{quote(identifier)}">{escape(label)}</a>')
        rows = []
        for name in names:
            route = escape(skill_pages[name]["route"], quote=True)
            summary = escape(summaries[name])
            rows.append(f'<li><a href="{route}"><span><strong>{escape(name)}</strong>'
                        f'<small>{summary}</small></span><span class="catalog-arrow" aria-hidden="true">↗</span></a></li>')
        detail = f'<p class="catalog-meta">{escape(description)}</p>' if description else ""
        groups.append(f'<section class="catalog-group" id="{anchor}" tabindex="-1">'
                      f'<div class="catalog-group-header"><h2>{escape(label)}</h2>'
                      f'<p class="catalog-meta">{skill_count_label(len(names))}</p></div>{detail}'
                      f'<ul class="catalog-rows">{"".join(rows)}</ul></section>')
    return template.substitute(count=skill_count_label(len(skill_pages)), jumps="\n".join(jumps),
                               groups="\n".join(groups))


def skill_body(template: Template, renderer: Renderer, page: dict, name: str,
               summary: str, supporting_pages: list) -> str:
    reference = renderer.skill_references[name]
    if renderer.pages[page["route"]][2] & {*SKILL_SECTIONS, "skill_title"}:
        raise BuildError(f'{page["source"]}: content anchor conflicts with the skill layout')
    excerpts = {
        field: renderer.render_tokens(
            *reference[field], include_anchors=False, heading_start=3,
            skill_handoff_for=name if field == "handoff" else None,
        )
        for field in SKILL_REFERENCE_SECTIONS
    }
    contents = "".join(f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in SKILL_SECTIONS.items())
    supporting = ""
    if supporting_pages:
        links = "".join(f'<li><a href="{escape(item["route"], quote=True)}">'
                        f'{escape(item["title"])}</a></li>' for item in supporting_pages)
        supporting = f'<h3>Supporting references</h3><ul>{links}</ul>'
    contract = renderer.render_tokens(page["source"], renderer.pages[page["route"]][1], heading_start=3)
    prompt = reference["example_prompt"]
    example = (prompt_block(prompt, skill_example=True) if renderer.content.copy_prompts
               else f'<pre class="skill-prompt"><code>{escape(prompt)}</code></pre>')
    return template.substitute(
        catalog_link=f'<a href="{CATALOG_ROUTE}">Skill catalog</a>',
        name=escape(name), summary=escape(summary), contents=contents,
        prompt=example, source=escape(page["source"]),
        supporting=supporting, contract=contract, **excerpts,
    )


def supporting_reference(renderer: Renderer, page: dict, owner: dict) -> str:
    route = escape(owner["route"], quote=True)
    name = escape(owner["source"].split("/")[2])
    return (f'<article class="skill-reference"><nav class="skill-breadcrumb" aria-label="Breadcrumb">'
            f'<a href="{CATALOG_ROUTE}">Skill catalog</a> <span aria-hidden="true">/</span> '
            f'<a href="{route}">{name}</a></nav>{renderer.render(page)}</article>')


def engineering_jumps(renderer: Renderer) -> str:
    """Link to the selected engineering source anchors from the landing and design guide."""
    if not any(page["source"] == ENGINEERING_SOURCE and "article_sections" in page
               for page in renderer.content.pages):
        return ""
    links = []
    for anchor, label in ENGINEERING_JUMPS.items():
        destination = renderer.resolve(ENGINEERING_SOURCE, f"#{anchor}")
        links.append(f'<li><a href="{escape(destination, quote=True)}">{label}</a></li>')
    return ('<div class="workflow-jumps"><p><strong>Already have a plan?</strong></p>'
            f'<ul>{"".join(links)}</ul></div>')


def article_body(template: Template, renderer: Renderer, page: dict, jumps: str, *,
                 current_release: dict | None = None) -> str:
    source = page["source"]
    _, tokens, anchors = renderer.pages[page["route"]]
    selectors = set(page["article_sections"])
    boundaries = [index for index, token in enumerate(tokens) if token.type == "heading_open"
                  and token.attrGet("id") in selectors]
    intro = renderer.render_tokens(source, tokens[:boundaries[0]], local_fragments=anchors)
    contents, sections = [], []
    breadcrumb = '<a href="/#guides">Workflow guides</a>'
    context = ""
    if current_release:
        breadcrumb = '<a href="/releases/">Releases</a>'
        if page["route"] == current_release["route"]:
            context = '<p class="release-article-context"><strong>Current release notes</strong></p>'
        else:
            current_link = release_anchor(current_release["route"], current_release["tag"] + " release notes")
            context = ('<div class="release-article-context"><p><strong>Historical release notes</strong></p>'
                       f'<p>Current documentation follows the {current_link}.</p></div>')
    for start, end in zip(boundaries, [*boundaries[1:], len(tokens)]):
        identifier = tokens[start].attrGet("id")
        anchor = escape(identifier, quote=True)
        label = escape(heading_text(tokens[start + 1].children or []))
        contents.append(f'<li><a href="#{escape(quote(identifier), quote=True)}">{label}</a></li>')
        caption = None
        row_headers = False
        section_class = "article-section"
        if source == ENGINEERING_SOURCE and identifier == "build-one-plan-step-at-a-time":
            caption = "Implementation loop for one plan step"
        elif (current_release and identifier == "breaking-changes"
              and any(token.type == "table_open" for token in tokens[start:end])):
            caption = "Breaking changes"
            row_headers = True
            section_class += " release-compatibility"
        section = renderer.render_tokens(
            source, tokens[start:end], local_fragments=anchors,
            copy_prompts=True, guide_table_caption=caption,
            guide_table_row_headers=row_headers, link_skills=True,
        )
        sections.append(f'<section class="{section_class}" aria-labelledby="{anchor}">{section}</section>')
    return template.substitute(
        breadcrumb=breadcrumb, article_context=context, introduction=intro,
        contents="".join(contents), sections="\n".join(sections),
        workflow_jumps=jumps if source == "docs/system/design-workflow.md" else "",
    )


def release_anchor(route: str, label: str, *, primary: bool = False) -> str:
    style = ' class="home-primary"' if primary else ""
    return f'<a href="{escape(route, quote=True)}"{style}>{escape(label)}</a>'


def release_entries(renderer: Renderer) -> dict:
    """Collect mapped release metadata in descending version order."""
    entries = {}
    for page in renderer.content.release_pages():
        source, route = page["source"], page["route"]
        tag, published = renderer.content.release_metadata(source)
        _, tokens, anchors = renderer.pages[route]
        sections = page.get("article_sections", [])
        compatibility = next((name for name in ("compatibility-and-limits", "breaking-changes")
                              if name in sections), None)
        upgrades = []
        for index, token in enumerate(tokens):
            if token.type == "heading_open" and token.attrGet("id") in sections:
                title = heading_text(tokens[index + 1].children or [])
                previous = title.removeprefix("Upgrade from ")
                if previous != title and (previous_version := stable_version(previous)) is not None:
                    upgrades.append((token.attrGet("id"), previous, previous_version))
        if len(upgrades) != 1 or not compatibility or "summary" not in anchors:
            raise BuildError(f"{source}: map the release summary, compatibility and one upgrade section")
        upgrade, previous, previous_version = upgrades[0]
        if previous_version >= release_version(source):
            raise BuildError(f"{source}: the upgrade starting version must precede {tag}")
        summary = first_paragraph(source_section(renderer, source, "summary"), source)
        entries[route] = {
            "tag": tag, "route": route, "published": published,
            "summary": renderer.render_tokens(source, summary),
            "summary_text": heading_text(next(token for token in summary if token.type == "inline").children or []),
            "previous": previous, "upgrade": f"{route}#{upgrade}",
            "compatibility": f"{route}#{compatibility}",
        }
    return entries


def release_listing(template: Template, entries: dict, current: dict, *, landing: bool) -> str:
    history = [entry for entry in entries.values() if entry != current][:3] if landing else entries.values()
    rows = []
    for entry in history:
        route = escape(entry["route"], quote=True)
        summary = escape(entry["summary_text"])
        tag = escape(entry["tag"])
        published = escape(entry["published"])
        rows.append(f'<li><a href="{route}"><strong>{tag}</strong> <span>{summary} '
                    f'<time datetime="{published}">{published}</time></span>'
                    '<span aria-hidden="true">→</span></a></li>')
    resources = [release_anchor(UPGRADES_ROUTE, "Find your upgrade guidance")]
    if landing:
        resources.insert(0, release_anchor(RELEASES_ROUTE + "#release_history", "All release notes"))
    published = escape(current["published"])
    return template.substitute(
        subheading="h3" if landing else "h2",
        version=escape(current["tag"]),
        published=f'<time datetime="{published}">{published}</time> (America/New_York)',
        summary=current["summary"],
        notes_link=release_anchor(current["route"], f'Read {current["tag"]} release notes', primary=True),
        upgrade_link=release_anchor(current["upgrade"], f'Upgrade to {current["tag"]}'),
        history_heading="Earlier releases" if landing else "Release history",
        history="\n".join(rows) or "<li>No earlier release notes are available.</li>",
        resources="\n".join(resources),
    )


def preview_release_listing(content: Content, renderer: Renderer) -> str:
    """Keep the simple notes list for maps without the release reading routes."""
    current = readme_release_route(renderer)
    notes = content.release_pages()
    featured = next((page for page in notes if page["route"] == current), None)
    if featured is None:
        raise BuildError("README.md: landing release pointer requires a whole release-notes page")
    history = [
        f'<li>{release_anchor(page["route"], page["title"])}</li>'
        for page in notes if page != featured
    ]
    return (
        '<div class="home-release-card"><p class="home-eyebrow">Release notes</p>'
        f'<h3>{release_anchor(current, featured["title"])}</h3></div>'
        '<h3>Other release notes</h3><ul class="home-release-history">'
        + "".join(history or ["<li>No other release notes are available.</li>"]) + "</ul>"
    )


def upgrade_body(renderer: Renderer, page: dict, entries: dict, current: dict) -> str:
    """Offer source-backed migration sequences through native disclosure links."""
    by_version = {stable_version(entry["tag"]): entry for entry in entries.values()}
    paths = []
    steps = []
    step = current
    while step:
        steps.insert(0, f'<li>{release_anchor(step["upgrade"], "Upgrade to " + step["tag"])}</li>')
        start = escape(step["previous"])
        paths.append(f'<details class="skill-contents"><summary>From {start}</summary>'
                     f'<ol>{"".join(steps)}</ol></details>')
        step = by_version.get(stable_version(step["previous"]))
    _, tokens, anchors = renderer.pages[page["route"]]
    source = page["source"]
    heading = renderer.render_tokens(source, tokens[:3], heading_start=1)
    guidance = renderer.render_tokens(source, tokens[3:], local_fragments=anchors)
    history_link = release_anchor(RELEASES_ROUTE + "#release_history", "Browse release history")
    compatibility_link = release_anchor(current["compatibility"], f'{current["tag"]} compatibility notes')
    return (
        '<article class="workflow-article"><nav class="skill-breadcrumb" aria-label="Breadcrumb">'
        '<a href="/releases/">Releases</a></nav>'
        f'{heading}<p>Read the steps from your installed version in order. Use the target release’s '
        'tagged source when updating your files.</p>'
        f'<p>Already on {escape(current["tag"])}? Read the {compatibility_link}.</p>'
        f'{"".join(paths)}<p>If your installed version is missing, identify its tag or source revision '
        f'and compare any local changes before choosing a path. {history_link}.</p>{guidance}</article>'
    )


def home_content(content: Content, renderer: Renderer, links: dict, page: dict,
                 chooser: str | None, inventory: tuple, jumps: str, releases: str) -> str:
    """Compose the landing from this explicit public corpus, never mockup data."""
    source = "docs/guides/introduction.md"
    if page["source"] != source or "section" in page:
        raise BuildError("landing route requires the whole mapped docs/guides/introduction.md")
    template = Template(content.read_text("website/templates/home.html"))
    fields = {"introduction", "definition", "understanding_link", "workflow_stages",
              "workflow_finish", "prerequisites", "setup_chooser", "categories",
              "skill_count", "category_count", "catalog_action", "design_summary", "design_link",
              "engineering_summary", "engineering_link", "workflow_jumps", "release_context",
              "release_listing", "readme_link", "video_shortcut", "video_section"}
    if not template.is_valid() or set(template.get_identifiers()) != fields:
        raise BuildError("home template requires the exact landing placeholders")
    reserved = {"home_intro", "step_title", "get_started", "skills", "guides", "releases",
                "home_setup_title", "home_catalog_title", "home_guides_title", "home_releases_title"}
    poster_route = content.assets.get(HOME_VIDEO_POSTER)
    video_shortcut = video_section = ""
    if poster_route:
        reserved.add("intro_video")
        video_shortcut = ('<a href="#intro_video" class="home-video-shortcut">'
                          '<span aria-hidden="true">▸</span> Watch intro (2:20)</a>')
        video_section = f'''<section class="home-video" aria-labelledby="intro_video">
  <h2 id="intro_video" tabindex="-1">Watch the Turtle AI introduction</h2>
  <div class="home-video-card">
    <img class="home-video-poster" src="{escape(poster_route, quote=True)}" width="1280" height="720"
         alt="Build with AI. Understand every change. A lime-green turtle beside the Turtle AI logo.">
    <div class="home-video-actions">
      <button class="home-video-play" type="button" hidden><span aria-hidden="true">▸</span> Play intro (2:20)</button>
      <a href="https://youtu.be/3rYF_gZH8mE">Watch on YouTube <span aria-hidden="true">↗</span></a>
    </div>
  </div>
</section>'''
    if renderer.pages["/"][2] & reserved:
        raise BuildError("landing source anchor conflicts with an authored section")
    introduction = source_section(renderer, source, "small-steps-clear-understanding")
    # Keep the single page heading and lead; the later section supplies release context.
    introduction = introduction[:next((index for index, token in enumerate(introduction)
                                      if token.type == "heading_open" and token.tag == "h2"),
                                     len(introduction))]
    readme = "README.md"
    readme_tokens = renderer.documents[readme][0]
    definitions = [index for index, token in enumerate(readme_tokens)
                   if token.type == "inline" and token.level == 1
                   and heading_text(token.children or []).startswith("Turtle AI is a collection of Codex")]
    if len(definitions) != 1:
        raise BuildError("README.md: landing requires the product-definition paragraph")
    definition = readme_tokens[definitions[0] - 1:definitions[0] + 2]

    skill_pages, categories = inventory
    catalog_link = links["Skill catalog"]
    catalog_action = ""
    if catalog_link == CATALOG_ROUTE:
        setup_link = escape(links["Get started"], quote=True)
        catalog_action = (f'<a class="home-primary catalog-action" href="{CATALOG_ROUTE}">'
                          f'Browse all {len(skill_pages)} skills <span aria-hidden="true">→</span></a>'
                          f'<p class="catalog-start">New to Turtle? <a href="{setup_link}">Start with setup</a>.</p>')

    workflow = "docs/system/workflow.md"
    gates = {}
    for cells in table_rows(source_section(renderer, workflow, "implementation-loop"), workflow):
        if len(cells) != 4:
            raise BuildError(f"{workflow}: landing loop requires Step, Skill, Gate Type and Purpose cells")
        names = [token.content.removeprefix("$") for token in cells[1] if token.type == "code_inline"]
        if len(names) != 1 or names[0] in gates or names[0] not in skill_pages:
            raise BuildError(f"{workflow}: landing loop requires unique mapped skill names")
        gates[names[0]] = heading_text(cells[3])
    stages = []
    for index, (name, label) in enumerate((("execute", "Execute"), ("verify", "Verify"),
                                          ("checkpoint", "Engineer checkpoint"), ("test", "Test")), 1):
        key = "turtle-engineer-" + name
        if key not in gates:
            raise BuildError(f"{workflow}: landing loop is missing {key}")
        emphasis = ' class="home-understanding"' if name == "checkpoint" else ""
        stages.append(f'<li{emphasis}><span class="home-step-number" aria-hidden="true">{index:02}</span>'
                      + '<div><strong>' + label + '</strong><p>' + escape(gates[key]) + '</p></div></li>')
    finish = []
    for name, label in (("debug", "Debug if needed"), ("plan-step-update", "Plan step update")):
        key = "turtle-engineer-" + name
        if key not in gates:
            raise BuildError(f"{workflow}: landing loop is missing {key}")
        finish.append('<p><a href="' + escape(skill_pages[key]["route"], quote=True) + '">'
                      + label + '</a>. ' + escape(gates[key]) + '</p>')

    prerequisites = renderer.render_tokens(readme, source_section(renderer, readme, "before-you-start")[3:])
    if chooser is None:
        prerequisites += ('<a class="home-primary" href="' + escape(links["Get started"], quote=True)
                          + '">Start with installation <span aria-hidden="true">→</span></a>')
    else:
        prerequisites = '<div class="setup-prerequisites"><h3>Before you start</h3>' + prerequisites + '</div>'

    return template.substitute(
        introduction=renderer.render_tokens(source, introduction),
        definition=renderer.render_tokens(readme, definition),
        video_shortcut=video_shortcut, video_section=video_section,
        understanding_link=('<a class="home-understanding-link" href="'
                            + escape(renderer.resolve(readme, "#why-understanding-is-a-gate"), quote=True)
                            + '">Why understanding is a gate</a>'),
        workflow_stages="\n".join(stages), workflow_finish="".join(finish),
        prerequisites=prerequisites, setup_chooser=chooser or "",
        categories=category_cards(skill_pages, categories, catalog_link),
        skill_count=len(skill_pages), category_count=len(categories), catalog_action=catalog_action,
        design_summary=renderer.render_tokens(readme, first_paragraph(
            source_section(renderer, readme, "path-a-design-workflow"), readme)),
        design_link=('<a href="' + escape(links["Design guide"], quote=True)
                     + '">Read the design guide <span aria-hidden="true">→</span></a>'),
        engineering_summary=renderer.render_tokens(readme, first_paragraph(
            source_section(renderer, readme, "path-b-engineering-workflow"), readme)),
        engineering_link=('<a href="' + escape(links["Engineering guide"], quote=True)
                          + '">Read the engineering guide <span aria-hidden="true">→</span></a>'),
        workflow_jumps=jumps,
        release_context=renderer.render_tokens(source, source_section(renderer, source, "one-current-documentation-set")[3:]),
        release_listing=releases,
        readme_link=('<a href="' + escape(renderer.resolve(readme, "/README.md"), quote=True)
                     + '">Read the complete README reference <span aria-hidden="true">→</span></a>'),
    )


class SearchText(HTMLParser):
    """Extract reading text and real fragment targets from rendered page bodies."""

    HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
    BLOCKS = HEADINGS | {
        "article", "aside", "blockquote", "br", "caption", "dd", "details", "div", "dt",
        "header", "hr", "li", "ol", "p", "section", "summary", "table", "td", "th", "tr", "ul",
    }
    CONTROLS = {"button", "form", "nav", "pre", "script", "style", "template"}
    VOID = {"br", "hr", "img", "input", "wbr"}

    def __init__(self):
        super().__init__()
        self.sections = []
        self.fragment = ""
        self.heading = []
        self.text = []
        self.reading_heading = False
        self.skipped_tag = None
        self.skipped_depth = 0

    def handle_starttag(self, tag, pairs):
        if self.skipped_tag:
            if tag == self.skipped_tag:
                self.skipped_depth += 1
            return
        attrs = dict(pairs)
        classes = (attrs.get("class") or "").split()
        if (tag in self.CONTROLS or "hidden" in attrs or attrs.get("aria-hidden") == "true"
                or "prompt-heading" in classes or ("skill-contents" in classes and "open" in attrs)):
            if tag not in self.VOID:
                self.skipped_tag = tag
                self.skipped_depth = 1
            return

        identifier = attrs.get("id") or (attrs.get("name") if tag == "a" else None)
        if identifier:
            self.finish_section()
            self.fragment = quote(identifier, safe="")
        if tag in self.HEADINGS:
            self.reading_heading = not self.heading
        if tag in self.BLOCKS:
            self.handle_data(" ")

    def handle_endtag(self, tag):
        if self.skipped_tag:
            if tag == self.skipped_tag:
                self.skipped_depth -= 1
                if self.skipped_depth == 0:
                    self.skipped_tag = None
            return
        if tag in self.HEADINGS:
            self.reading_heading = False
        if tag in self.BLOCKS:
            self.handle_data(" ")

    def handle_data(self, data):
        if not self.skipped_tag:
            parts = self.heading if self.reading_heading else self.text
            parts.append(data)

    def finish_section(self):
        title = " ".join("".join(self.heading).split())
        text = " ".join("".join(self.text).split())
        if title or text:
            self.sections.append({"fragment": self.fragment, "title": title, "text": text})
        self.heading.clear()
        self.text.clear()


def search_entry(page: dict, body: str) -> dict:
    parser = SearchText()
    parser.feed(body)
    parser.close()
    parser.finish_section()
    return {"route": page["route"], "title": page["title"], "sections": parser.sections}


def contained_output(source: Path, output_root: Path, output: Path) -> Path:
    """Resolve an output directory inside an explicit, separate boundary."""
    reject_symlinks(output_root)
    reject_symlinks(output)
    boundary, target = output_root.resolve(), output.resolve()
    if not target.is_relative_to(boundary):
        raise BuildError("output must be contained in output-root")
    if source.is_relative_to(boundary):
        raise BuildError("output-root must not contain the source root")
    if boundary.is_relative_to(source) and not boundary.is_relative_to(source / "website/dist"):
        raise BuildError("output-root inside source must be under website/dist")
    return target


def source_directory(source_root: Path) -> Path:
    reject_symlinks(source_root)
    source = source_root.resolve(strict=True)
    if not source.is_dir():
        raise BuildError("source-root must be a directory")
    return source


def output_file(route: str) -> Path:
    path = Path(route.lstrip("/"))
    return path / "index.html" if route.endswith("/") else path


def json_output(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def prepare_site(source: Path, release: str, source_commit: str | None, *,
                 verified_release: bool = False) -> tuple[dict, dict]:
    """Render the public files and build metadata without writing to disk."""
    if not release.strip() or any(ord(char) < 32 or ord(char) == 127 for char in release):
        raise BuildError("release must be a nonempty, single-line label")
    if source_commit is not None and not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise BuildError("source-commit must be a full lowercase Git commit SHA")
    if MarkdownIt is None:
        raise BuildError("install scripts/website/requirements.txt in the website environment")
    snapshot = ReleaseSnapshot(source, release, source_commit) if verified_release else None
    if snapshot:
        for name in ("build.py", "check_site.py", "content.py", "releases.py", "render.py"):
            if Path(__file__).with_name(name).read_bytes() != snapshot.read_bytes(f"scripts/website/{name}"):
                raise BuildError(f"{name}: run the website tools from the selected release checkout")
    content = Content(source, read_text=snapshot.read_text if snapshot else None)
    template = Template(content.read_text("website/templates/base.html"))
    placeholders = {"title", "release", "release_status", "content", "wordmark", "context", "navigation",
                    "footer_navigation", "static_resources", "getting_started_link",
                    "after_search", "search_topics"}
    if not template.is_valid() or set(template.get_identifiers()) != placeholders:
        raise BuildError("base template requires the exact shared-shell placeholders")
    # Raw HTML is parsed only so Renderer can reconstruct the documented safe
    # subset. No source HTML token reaches output without that policy.
    parser = MarkdownIt("commonmark", {"html": True}).enable("table")
    parser.add_render_rule("fence", render_prompt_fence)
    parser.add_render_rule("table_open", open_guide_table)
    parser.add_render_rule("table_close", close_guide_table)
    renderer = Renderer(content, parser, release, source_commit=source_commit if snapshot else None)
    links = shell_links(content, renderer)
    entries, current_release, releases_template = {}, None, None
    if RELEASES_ROUTE in renderer.pages:
        if UPGRADES_ROUTE not in renderer.pages:
            raise BuildError("release reading routes require a mapped upgrade guide")
        entries = release_entries(renderer)
        current_release = entries.get(readme_release_route(renderer))
        if current_release is None:
            raise BuildError("README.md: release pointer requires a whole mapped release article")
        releases_template = Template(content.read_text("website/templates/releases.html"))
        fields = {"subheading", "version", "published", "summary", "notes_link", "upgrade_link",
                  "history_heading", "history", "resources"}
        if not releases_template.is_valid() or set(releases_template.get_identifiers()) != fields:
            raise BuildError("releases template requires the exact release listing placeholders")
    if source_commit is not None:
        if current_release is None or current_release["tag"] != release:
            raise BuildError("source-commit requires a release tag matching the featured release notes")
        newest_route = next(iter(entries))
        if current_release["route"] != newest_route:
            raise BuildError("source-commit requires the featured release to be the newest mapped release")
    not_found = Template(content.read_text("website/templates/not_found.html"))
    if not not_found.is_valid() or set(not_found.get_identifiers()) != {"recovery_links"}:
        raise BuildError("404 template requires the recovery_links placeholder")
    recovery_links = "\n".join(
        f'    <li><a href="{escape(links[label], quote=True)}">{label}</a></li>'
        for label in ("Overview", "Get started", "Skill catalog")
    )
    jumps = engineering_jumps(renderer)
    article_routes = {page["route"] for page in content.pages if "article_sections" in page}
    article_template = None
    if article_routes:
        article_template = Template(content.read_text("website/templates/article.html"))
        if (not article_template.is_valid() or set(article_template.get_identifiers())
                != {"breadcrumb", "article_context", "introduction", "contents", "sections", "workflow_jumps"}):
            raise BuildError("article template requires the exact guide placeholders")
    inventory = catalog_inventory(content, renderer)
    skill_pages, categories = inventory
    catalog_entry = renderer.pages.get(CATALOG_ROUTE)
    catalog_template = skill_template = None
    summaries = {}
    skill_page_names, reference_owners, supporting_pages = {}, {}, {}
    if catalog_entry:
        if catalog_entry[0]["source"] != "README.md" or catalog_entry[0].get("section") != "skill-catalog":
            raise BuildError("catalog route requires the mapped README skill-catalog section")
        if {identifier for identifier, *_ in categories} & SHELL_IDS:
            raise BuildError("README.md: catalog category anchor conflicts with a shared-shell landmark")
        catalog_template = Template(content.read_text("website/templates/catalog.html"))
        if not catalog_template.is_valid() or set(catalog_template.get_identifiers()) != {"count", "jumps", "groups"}:
            raise BuildError("catalog template requires the exact catalog placeholders")
        skill_template = Template(content.read_text("website/templates/skill.html"))
        if (not skill_template.is_valid()
                or set(skill_template.get_identifiers()) != {"name", "summary", "contents", "purpose",
                                                            "example_context", "prompt", "outputs", "handoff",
                                                            "source", "contract", "supporting", "catalog_link"}):
            raise BuildError("skill template requires the exact reference placeholders")
        summaries = catalog_summaries(renderer, skill_pages)
        skill_page_names = {page["route"]: name for name, page in skill_pages.items()}
        for page in content.pages:
            parts = page["source"].split("/")
            if len(parts) == 5 and parts[:2] == [".agents", "skills"] and parts[3] == "references":
                name = parts[2]
                if name not in skill_pages:
                    raise BuildError(f'{page["source"]}: supporting reference requires a mapped skill contract')
                supporting_pages.setdefault(name, []).append(page)
                reference_owners[page["route"]] = skill_pages[name]
    setup_entry = renderer.pages.get(SETUP_ROUTE)
    setup_template = None
    setup_links = {}
    if setup_entry:
        for path, (route, label) in SETUP_PATHS.items():
            if route not in renderer.pages or "readme_setup_before" not in renderer.pages[route][0]:
                raise BuildError(f"setup chooser requires a mapped guide at {route}")
            setup_links[route] = (
                f'    <a href="{escape(route, quote=True)}" data-path="{escape(path, quote=True)}">'
                f'{escape(label)}</a>'
            )
        setup_template = Template(content.read_text("website/templates/setup.html"))
        if (not setup_template.is_valid()
                or set(setup_template.get_identifiers()) != {"path_links", "preview_heading"}):
            raise BuildError("setup template requires the exact chooser placeholders")
    logo = "assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png"
    if logo not in content.assets:
        raise BuildError("shared shell requires the mapped released Turtle AI wordmark asset")
    wordmark = ('<span class="wordmark"><img src="'
                + escape(content.assets[logo], quote=True)
                + '" alt="Turtle AI" width="1024" height="410"></span>')
    # Generated routes belong to authored markup substitutions, like navigation.
    static_resources = ('<link rel="stylesheet" href="/static/styles.css">\n'
                        '  <script src="/static/navigation.js" defer></script>\n'
                        '  <script src="/static/search.js" defer></script>')
    getting_started_link = ('<a href="' + escape(links["Get started"], quote=True)
                            + '">Start with installation →</a>')
    search_topics = "\n".join(
        f'            <a href="{escape(links[label], quote=True)}">{label}</a>'
        for label in ("Get started", "Skill catalog", "Engineering guide", "Releases")
    )
    # Read only the named authored files and explicitly admitted raster
    # assets. Never copy a directory, follow symlinks, or include mockup code.
    static_files = ["styles.css", "navigation.js", "search.js"]
    if HOME_VIDEO_POSTER in content.assets:
        static_files.append("home_video.js")
    if setup_entry:
        static_files.append("setup.js")
    copy_routes = set()
    if content.copy_prompts:
        copy_routes = article_routes | setup_links.keys() | skill_page_names.keys()
    if copy_routes:
        static_files.append("copy.js")
    files = {"/static/" + name: content.read_text("website/static/" + name).encode("utf-8")
             for name in static_files}
    files.update({route: snapshot.read_bytes(name) if snapshot else input_path(source, name).read_bytes()
                  for name, route in sorted(content.assets.items())})
    rendered = {}
    search_index = []
    documentation_context = "Documentation" if snapshot else "Documentation preview"
    error_page = {"route": NOT_FOUND_ROUTE, "source": "", "title": "Page not found"}
    for page in [*content.pages, error_page]:
        route = page["route"]
        if route in renderer.pages and renderer.pages[route][2] & SHELL_IDS:
            raise BuildError(f'{page["source"]}: content anchor conflicts with a shared-shell landmark')
        navigation, footer = shell_navigation(links, page)
        resources = static_resources
        if route in copy_routes:
            resources += '\n  <script src="/static/copy.js" defer></script>'
        chooser = None
        if setup_template is not None and route in {"/", SETUP_ROUTE}:
            chooser = setup_template.substitute(
                path_links="\n".join(setup_links.values()),
                preview_heading="h3" if route == "/" else "h2",
            )
            resources += '\n  <script src="/static/setup.js" defer></script>'
        if route == NOT_FOUND_ROUTE:
            body = not_found.substitute(recovery_links=recovery_links)
        elif route == "/":
            if HOME_VIDEO_POSTER in content.assets:
                resources += '\n  <script src="/static/home_video.js" defer></script>'
            releases = (release_listing(releases_template, entries, current_release, landing=True)
                        if current_release else preview_release_listing(content, renderer))
            body = home_content(content, renderer, links, page, chooser, inventory, jumps, releases)
        elif route == CATALOG_ROUTE:
            body = catalog_body(catalog_template, inventory, summaries)
        elif route in skill_page_names:
            name = skill_page_names[route]
            body = skill_body(skill_template, renderer, page, name, summaries[name],
                              supporting_pages.get(name, []))
        elif route in reference_owners:
            body = supporting_reference(renderer, page, reference_owners[route])
        elif route == SETUP_ROUTE:
            body = (f'<h1>{escape(page["title"])}</h1>{chooser}'
                    f'<div class="setup-prerequisites">{renderer.render(page)}</div>')
        elif route in setup_links:
            body = setup_guide(renderer, page)
        elif route == RELEASES_ROUTE:
            body = ('<article class="workflow-article"><h1>Know what changed</h1>'
                    + release_listing(releases_template, entries, current_release, landing=False)
                    + renderer.render(page) + '</article>')
        elif route == UPGRADES_ROUTE and current_release:
            body = upgrade_body(renderer, page, entries, current_release)
        elif route in article_routes:
            body = article_body(article_template, renderer, page, jumps,
                                current_release=current_release if route in entries else None)
        else:
            body = renderer.render(page)
        if route == "/":
            parts = body.split(SEARCH_PLACEMENT)
            if len(parts) != 2:
                raise BuildError("home template requires one search placement after the introduction")
            before_search, after_search = parts
        else:
            before_search, after_search = body, ""
        if route != NOT_FOUND_ROUTE:
            search_index.append(search_entry(page, body))
        html = template.substitute(
            title=escape(page["title"], quote=True),
            release=escape(release, quote=True),
            release_status="Stable release" if snapshot else "Unverified preview",
            content=before_search,
            after_search=after_search,
            wordmark=wordmark,
            context=f"Release notes · {documentation_context}" if page["source"].startswith("docs/releases/") else documentation_context,
            navigation=navigation,
            footer_navigation=footer,
            static_resources=resources,
            getting_started_link=getting_started_link,
            search_topics=search_topics,
        )
        rendered[route] = html.encode("utf-8")
    files[SEARCH_INDEX_ROUTE] = json_output(search_index)
    files[BUILD_INFO_ROUTE] = json_output({"release": release, "commit": snapshot.commit if snapshot else None})
    return rendered, files


def build(source_root: Path, release: str, output_root: Path, output: Path, *,
          source_commit: str | None = None, verified_release: bool = False) -> int:
    source = source_directory(source_root)
    target = contained_output(source, output_root, output)
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise BuildError("output must be a new or empty directory; existing output is never deleted")
    pages, files = prepare_site(source, release, source_commit, verified_release=verified_release)
    # Validate and render every input before creating output. Never overwrite or
    # recursively clean a directory; a failed write can leave partial output.
    target.mkdir(parents=True, exist_ok=True)
    for route, data in (pages | files).items():
        destination = target / output_file(route)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(data)
    return len(pages) - 1


def site_arguments(parser: argparse.ArgumentParser, *, checking: bool = False) -> None:
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--release", required=True, help="preview label or verified release tag")
    parser.add_argument("--source-commit", help="supplied commit SHA for the matching release tag")
    parser.add_argument("--verified-release", action="store_true",
                        help="require a clean checkout matching a selected release tag and commit")
    parser.add_argument("--output-root", type=Path, required=True, help="explicit allowed output boundary")
    parser.add_argument("--output", type=Path, required=True,
                        help="built site directory" if checking else "new/empty directory inside output-root")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    site_arguments(parser)
    args = parser.parse_args()
    try:
        count = build(args.source_root, args.release, args.output_root, args.output,
                      source_commit=args.source_commit, verified_release=args.verified_release)
    except BuildError as exc:
        print(f"website build: {exc}")
        return 1
    except (OSError, UnicodeError, ValueError):
        # Do not echo source text, arbitrary JSON values, or filesystem details.
        print("website build: failed; check map JSON, readable UTF-8 inputs, and writable contained output")
        return 1
    kind = "release" if args.verified_release else "preview"
    print(f"website build: wrote {count} {kind} page(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
