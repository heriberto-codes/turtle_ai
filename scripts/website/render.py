"""Render mapped Markdown tokens with stable anchors and a small HTML policy."""

from copy import deepcopy
from html import escape
from html.parser import HTMLParser
import posixpath
import re
import unicodedata
from urllib.parse import quote, unquote, urlsplit

from content import BuildError, public_source


def heading_text(tokens) -> str:
    parts = []
    for token in tokens:
        if token.type in {"text", "code_inline"}:
            parts.append(token.content)
        elif token.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
        elif token.type == "image":
            parts.append(heading_text(token.children or []))
    return "".join(parts)


def heading_slug(text: str) -> str:
    # Match the repository link checker's GitHub-style Unicode fragment policy.
    return "".join("-" if char == " " else char for char in text.strip().lower()
                   if char in " -_" or unicodedata.category(char)[0] in "LMN") or "section"


def walk(tokens):
    for token in tokens:
        yield token
        # Image children become escaped alt text, never rendered elements.
        if token.children and token.type != "image":
            yield from walk(token.children)


def safe_url(url: str) -> None:
    if (not url or any(ord(char) <= 32 or ord(char) == 127 for char in url)
            or "\\" in url or url.startswith("//")):
        raise BuildError("URLs must be nonempty, without controls, whitespace or protocol-relative hosts")
    try:
        parsed = urlsplit(url)
        if parsed.scheme and (parsed.scheme.lower() not in {"http", "https", "mailto"}
                              or (parsed.scheme.lower() in {"http", "https"} and not parsed.netloc)):
            raise BuildError("unsupported or unsafe URL scheme")
        if parsed.username is not None or parsed.password is not None:
            raise BuildError("credential-bearing URLs are unsupported")
    except ValueError as exc:
        raise BuildError("invalid URL") from exc


class SafeHTML(HTMLParser):
    """Rebuild allowed raw HTML; never pass source markup through unchanged."""

    LITERAL_PLACEHOLDERS = {"<paste FULL output here>", "<paste tests from TEST mode A here>"}
    TAGS = {"p", "div", "span", "a", "img", "br", "hr", "details", "summary",
            "strong", "em", "b", "i", "code", "pre", "ul", "ol", "li",
            "table", "thead", "tbody", "tr", "th", "td", "blockquote"}
    VOID = {"img", "br", "hr"}
    ATTRS = {"a": {"href", "name", "title"}, "img": {"src", "alt", "width", "height", "title"},
             "p": {"align"}, "div": {"align"}, "details": {"open"},
             "th": {"colspan", "rowspan"}, "td": {"colspan", "rowspan"}}

    def __init__(self, rewrite, *, include_anchors=True):
        super().__init__(convert_charrefs=True)
        self.rewrite = rewrite
        self.include_anchors = include_anchors
        self.stack = []
        self.ids = set()
        self.output = []

    def identifier(self, value):
        if not value or re.search(r"[\s<>\"'`\x00-\x1f\x7f]", value):
            raise BuildError("HTML anchors require a nonempty identifier without whitespace or markup")
        if value in self.ids:
            raise BuildError("duplicate explicit HTML anchor")
        self.ids.add(value)

    def handle_starttag(self, tag, attrs):
        # Existing skill prompts contain these unfenced literal placeholders.
        # Admit only their exact spelling as escaped text, not as HTML tags.
        raw = self.get_starttag_text()
        if raw in self.LITERAL_PLACEHOLDERS:
            self.handle_data(raw)
            return
        if tag not in self.TAGS:
            raise BuildError("raw HTML tag is outside the supported safe policy")
        seen, output = set(), []
        for key, value in attrs:
            if key in seen or key not in self.ATTRS.get(tag, set()) | {"id"}:
                raise BuildError("raw HTML attribute is duplicate or outside the supported safe policy")
            seen.add(key)
            if key == "open":
                if value not in {None, "", "open"}:
                    raise BuildError("details open must be a boolean attribute")
                output.append("open")
                continue
            if value is None:
                raise BuildError("raw HTML attribute requires a value")
            if key in {"id", "name"}:
                self.identifier(value)
                if not self.include_anchors:
                    continue
            if key in {"width", "height", "colspan", "rowspan"} and not re.fullmatch(r"[1-9][0-9]{0,3}", value):
                raise BuildError("HTML dimensions and spans must be positive integers up to four digits")
            if key == "align" and value not in {"left", "center", "right"}:
                raise BuildError("HTML align must be left, center or right")
            if key in {"href", "src"}:
                safe_url(value)
                value = self.rewrite(value, key == "src")
            output.append(f'{key}="{escape(value, quote=True)}"')
        if tag == "img" and not {"src", "alt"} <= seen:
            raise BuildError("HTML images require src and alt")
        self.output.append("<" + tag + (" " + " ".join(output) if output else "") + ">")
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            raise BuildError("raw HTML must have balanced, correctly nested tags")
        self.stack.pop()
        self.output.append(f"</{tag}>")

    def handle_data(self, data):
        self.output.append(escape(data, quote=False))

    def handle_comment(self, data):
        raise BuildError("HTML comments are unsupported in published content")

    def handle_decl(self, decl):
        raise BuildError("HTML declarations are unsupported in published content")

    def handle_pi(self, data):
        raise BuildError("HTML processing instructions are unsupported")

    def unknown_decl(self, data):
        raise BuildError("HTML declarations are unsupported in published content")

    def finish(self):
        self.close()
        if self.stack:
            raise BuildError("raw HTML must have balanced, correctly nested tags")


def sanitize(tokens, rewrite, *, include_anchors=True, unlinked_code=None):
    html = SafeHTML(rewrite, include_anchors=include_anchors)
    for token in walk(tokens):
        if token.type in {"html_inline", "html_block"}:
            html.output = []
            html.feed(token.content)
            # Flush incomplete text as escaped data into this token's output,
            # rather than dropping buffered text when the next token starts.
            html.close()
            token.content = "".join(html.output)
        elif unlinked_code is not None and token.type == "code_inline" and "a" not in html.stack:
            unlinked_code.add(id(token))
    html.finish()
    return html.ids


def link_skill_mentions(tokens, skill_sources, current_skill, unlinked_code):
    """Link exact skill names without rewriting the surrounding instructions."""
    for token in tokens:
        if token.type != "inline" or not token.children:
            continue
        children, inside_link = [], False
        for child in token.children:
            if child.type in {"link_open", "link_close"}:
                inside_link = child.type == "link_open"
            name = child.content.removeprefix("$")
            if not inside_link and id(child) in unlinked_code and name != current_skill and name in skill_sources:
                opening = type(child)("link_open", "a", 1)
                opening.attrSet("href", "/" + skill_sources[name])
                children.extend((opening, child, type(child)("link_close", "a", -1)))
            else:
                children.append(child)
        token.children = children


def prompt_block(prompt: str, *, skill_example: bool = False) -> str:
    pre_class = ' class="skill-prompt"' if skill_example else ""
    return (
        '<div class="prompt-block" data-copy-prompt>'
        '<div class="prompt-heading"><span>Codex chat prompt</span>'
        '<button type="button" hidden>Copy prompt</button></div>'
        f'<pre{pre_class}><code>{escape(prompt)}</code></pre>'
        '<p class="copy-status" role="status"></p></div>\n'
    )


def render_prompt_fence(self, tokens, index, options, env):
    token = tokens[index]
    if env.get("copy_prompts") and (
        token.info.strip() == "text prompt"
        or (token.info.strip() == "text" and token.content.startswith("$turtle-"))
    ):
        return prompt_block(token.content)
    return self.fence(tokens, index, options, env)


def open_guide_table(self, tokens, index, options, env):
    table = self.renderToken(tokens, index, options, env)
    caption = tokens[index].meta.get("guide_table_caption")
    if caption is None:
        return table
    label = escape(caption, quote=True)
    return (f'<div class="article-table" role="region" aria-label="{label}" tabindex="0">'
            f'{table}<caption>{label}</caption>\n')


def close_guide_table(self, tokens, index, options, env):
    table = self.renderToken(tokens, index, options, env)
    return table + '</div>\n' if tokens[index].meta.get("guide_table_region") else table


class Renderer:
    def __init__(self, content, parser, release: str, *, source_commit: str | None = None):
        self.content = content
        self.parser = parser
        self.revision = source_commit or (release if re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", release) else "main")
        self.documents = {}
        self.pages = {}
        for source, text in content.sources.items():
            try:
                self.documents[source] = self.prepare(text)
            except BuildError as exc:
                raise BuildError(f"{source}: {exc}") from exc
        self.skill_references = content.skill_reference_tokens(self.documents)
        self.readme_setup = content.readme_setup_tokens(self.documents)
        self.readme_setup_anchors = sanitize(deepcopy(self.readme_setup), lambda url, image: url)
        for token in self.readme_setup:
            if token.type == "heading_open":
                identifier = token.attrGet("id")
                if identifier in self.readme_setup_anchors:
                    raise BuildError(f"README.md: setup sections repeat anchor {identifier}")
                self.readme_setup_anchors.add(identifier)
        for page in content.pages:
            source = page["source"]
            tokens, sections = self.documents[source]
            section = page.get("section")
            if section is not None:
                if section not in sections:
                    raise BuildError(f"{source}: mapped section selector does not match a top-level heading ID")
                start, end = sections[section]
                tokens = tokens[start:end]
            if "article_sections" in page:
                selected_sections = []
                for identifier in page["article_sections"]:
                    start, end = sections.get(identifier, (-1, -1))
                    if start < 0 or tokens[start].tag != "h2":
                        raise BuildError(f"{source}: article section {identifier} must match a top-level h2")
                    selected_sections.extend(tokens[start:end])
                intro_end = next(start for start, _ in sections.values() if tokens[start].tag == "h2")
                tokens = tokens[:intro_end] + selected_sections
            selected = deepcopy(tokens)
            # Recheck balance at extraction boundaries; never emit half a disclosure.
            anchors = sanitize(selected, lambda url, image: url)
            anchors.update(token.attrGet("id") for token in selected if token.type == "heading_open")
            setup_before = page.get("readme_setup_before")
            if setup_before is not None:
                if setup_before not in sections:
                    raise BuildError(f"{source}: README setup insertion heading {setup_before} is missing")
                if anchors & self.readme_setup_anchors:
                    raise BuildError(f"{source}: README setup anchors conflict with guide anchors")
                anchors.update(self.readme_setup_anchors)
            self.pages[page["route"]] = (page, selected, anchors)

    def prepare(self, text):
        tokens = self.parser.parse(text)
        used = sanitize(tokens, lambda url, image: url)
        headings = []
        for index, token in enumerate(tokens):
            if token.type != "heading_open":
                continue
            base = heading_slug(heading_text(tokens[index + 1].children or []))
            identifier, suffix = base, 0
            while identifier in used:
                suffix += 1
                identifier = f"{base}-{suffix}"
            used.add(identifier)
            token.attrSet("id", identifier)
            if token.level == 0:
                headings.append((index, int(token.tag[1:]), identifier))
        sections = {}
        for index, level, identifier in headings:
            end = next((other for other, depth, _ in headings if other > index and depth <= level), len(tokens))
            sections[identifier] = (index, end)
        return tokens, sections

    def resolve(self, source: str, url: str, image: bool = False, *,
                local_fragments: frozenset[str] = frozenset()) -> str:
        safe_url(url)
        parsed = urlsplit(url)
        if parsed.scheme:
            if image and parsed.scheme.lower() not in {"http", "https"}:
                raise BuildError("external images require HTTP or HTTPS")
            return url
        if parsed.netloc or parsed.query or re.search(r"%(?![0-9a-fA-F]{2})", parsed.path + parsed.fragment):
            raise BuildError("local links require a path/fragment without query strings or invalid escapes")
        try:
            path = unquote(parsed.path, encoding="utf-8", errors="strict")
            fragment = unquote(parsed.fragment, encoding="utf-8", errors="strict")
        except UnicodeError as exc:
            raise BuildError("local links require UTF-8 URL encoding") from exc
        if "\\" in path or any(ord(char) < 32 or ord(char) == 127 for char in path + fragment):
            raise BuildError("local links contain a backslash or control character")
        target = (posixpath.normpath(path.lstrip("/")) if path.startswith("/") else
                  posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source)
        if target == ".." or target.startswith("../"):
            raise BuildError("local link escapes the source root")
        suffix = "#" + quote(fragment, safe="-._~") if fragment else ""
        if target in self.content.assets:
            if fragment:
                raise BuildError("raster assets cannot have fragments")
            return self.content.assets[target]
        if not image:
            if not path and fragment in local_fragments:
                return suffix
            candidates = [(page, anchors) for page, _, anchors in self.pages.values()
                          if page["source"] == target and (fragment in anchors if fragment else "section" not in page)]
            if candidates:
                candidates.sort(key=lambda candidate: ("section" in candidate[0], candidate[0]["route"]))
                return candidates[0][0]["route"] + suffix
            if target in self.content.external_sources:
                return ("https://github.com/heriberto-codes/turtle_ai/blob/" + self.revision + "/"
                        + quote(target, safe="/") + suffix)
        detail = f" to {target}" if public_source(target) else ""
        raise BuildError(f"unresolved public reference{detail}; map its source/asset and section or declare intentional repository evidence")

    def render(self, page):
        source = page["source"]
        selected = self.pages[page["route"]][1]
        setup_before = page.get("readme_setup_before")
        if setup_before is None:
            return self.render_tokens(source, selected)
        start, _ = self.documents[source][1][setup_before]
        return (
            self.render_tokens(source, selected[:start])
            + self.render_tokens("README.md", self.readme_setup,
                                 local_fragments=frozenset(self.readme_setup_anchors))
            + self.render_tokens(source, selected[start:])
        )

    def render_tokens(self, source, selected, *, local_fragments=frozenset(),
                      include_anchors=True, heading_start=None, skill_handoff_for=None,
                      copy_prompts=False, guide_table_caption=None,
                      guide_table_row_headers=False, link_skills=False):
        """Render a composition with the original source's link and HTML policy."""
        tokens = deepcopy(selected)
        headings = [token for token in walk(tokens) if token.type in {"heading_open", "heading_close"}]
        if headings and heading_start is not None:
            offset = heading_start - min(int(token.tag[1:]) for token in headings)
            for token in headings:
                token.tag = f"h{min(6, int(token.tag[1:]) + offset)}"
        if not include_anchors:
            for token in headings:
                token.attrs.pop("id", None)

        def rewrite(url, image):
            return self.resolve(source, url, image, local_fragments=local_fragments)

        try:
            unlinked_code = set() if link_skills or skill_handoff_for is not None else None
            sanitize(tokens, rewrite, include_anchors=include_anchors, unlinked_code=unlinked_code)
            if unlinked_code is not None:
                link_skill_mentions(tokens, self.content.skill_sources, skill_handoff_for, unlinked_code)
            for token in walk(tokens):
                attr = {"link_open": "href", "image": "src"}.get(token.type)
                if attr is not None:
                    token.attrSet(attr, rewrite(token.attrGet(attr), attr == "src"))
            if guide_table_caption is not None:
                table_start = next((index for index, token in enumerate(tokens)
                                    if token.type == "table_open"), None)
                if table_start is None:
                    raise BuildError("build guide requires its workflow gate table")
                table_end = next(index for index in range(table_start + 1, len(tokens))
                                 if tokens[index].type == "table_close")
                tokens[table_start].meta["guide_table_caption"] = guide_table_caption
                tokens[table_end].meta["guide_table_region"] = True
                first_cell = False
                for token in tokens[table_start:table_end]:
                    if token.type == "th_open":
                        token.attrSet("scope", "col")
                    elif guide_table_row_headers and token.type == "tr_open":
                        first_cell = True
                    elif first_cell and token.type == "td_open":
                        token.tag = "th"
                        token.attrSet("scope", "row")
                    elif first_cell and token.type == "td_close":
                        token.tag = "th"
                        first_cell = False
            env = {"copy_prompts": copy_prompts and self.content.copy_prompts}
            return self.parser.renderer.render(tokens, self.parser.options, env)
        except BuildError as exc:
            raise BuildError(f"{source}: {exc}") from exc
