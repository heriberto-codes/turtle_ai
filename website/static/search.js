(() => {
  "use strict";

  const pane = document.querySelector("[data-documentation-search]");
  if (!pane) return;

  const form = pane.querySelector("form");
  const input = pane.querySelector("input");
  const clear = pane.querySelector("button");
  const status = pane.querySelector("[role='status']");
  const results = pane.querySelector(".search-results");
  const topics = pane.querySelector(".search-topics");
  let pages = [];
  let state = "idle";

  function validPage(page) {
    return page && typeof page.route === "string" && page.route.endsWith("/")
      && /^\/(?:[a-z0-9][a-z0-9_-]*\/)*$/.test(page.route)
      && typeof page.title === "string" && Array.isArray(page.sections)
      && page.sections.every((section) => section && typeof section.fragment === "string"
        && typeof section.title === "string" && typeof section.text === "string");
  }

  async function loadIndex() {
    state = "loading";
    try {
      const response = await fetch("/search_index.json");
      if (!response.ok) throw new Error("Search index request failed.");
      const index = await response.json();
      if (!Array.isArray(index) || !index.length || !index.every(validPage)) {
        throw new Error("Search index format is invalid.");
      }
      pages = index.map((page) => {
        const sections = page.sections.map((section) => ({
          ...section,
          heading: section.title.toLowerCase(),
          body: section.text.toLowerCase(),
        }));
        const title = page.title.toLowerCase();
        const keywords = [title, ...sections.map(({ heading, body }) => heading + " " + body)].join(" ");
        return { ...page, sections, titleKeywords: title, keywords };
      });
      state = "ready";
    } catch {
      state = "failed";
    }
    render();
  }

  function matchCount(text, terms) {
    return terms.filter((term) => text.includes(term)).length;
  }

  function findMatches(terms) {
    const matches = [];
    for (const page of pages) {
      if (!terms.every((term) => page.keywords.includes(term))) continue;

      let bestSection;
      let bestScore = 0;
      for (const section of page.sections) {
        const titleHits = matchCount(section.heading, terms);
        const totalHits = terms.filter((term) => section.heading.includes(term) || section.body.includes(term)).length;
        const score = 2 * totalHits + titleHits;
        if (!bestSection || score > bestScore || (score === bestScore && section.fragment && !bestSection.fragment)) {
          bestSection = section;
          bestScore = score;
        }
      }
      matches.push({ page, section: bestSection, titleHits: matchCount(page.titleKeywords, terms), score: bestScore });
    }
    return matches.sort((a, b) => b.titleHits - a.titleHits || b.score - a.score);
  }

  function excerpt(section, terms) {
    const positions = terms.map((term) => section.body.indexOf(term)).filter((position) => position >= 0);
    const firstMatch = positions.length ? Math.min(...positions) : 0;
    const start = firstMatch < 150 ? 0 : firstMatch - 48;
    const end = start + 180;
    const text = section.text.slice(start, end).trim();
    return (start ? "…" : "") + text + (end < section.text.length ? "…" : "");
  }

  function resultItem({ page, section }, terms) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = page.route + (section?.fragment ? "#" + section.fragment : "");
    link.textContent = section?.title && section.title.toLowerCase() !== page.titleKeywords
      ? page.title + " · " + section.title : page.title;
    item.append(link);
    if (section?.text) {
      const description = document.createElement("p");
      description.textContent = excerpt(section, terms);
      link.append(description);
    }
    return item;
  }

  function render() {
    const query = input.value.trim().toLowerCase().replace(/^\$/, "");
    const terms = [...new Set(query.split(/\s+/).filter(Boolean))];
    clear.hidden = !input.value;
    results.replaceChildren();
    results.hidden = true;
    topics.hidden = false;

    if (!terms.length) {
      status.textContent = "";
      return;
    }
    if (state === "idle") void loadIndex();
    if (state === "loading") {
      status.textContent = "Loading the search index…";
      return;
    }
    if (state === "failed") {
      status.textContent = "Search is unavailable. You can still browse the suggested pages.";
      return;
    }

    const matches = findMatches(terms);
    if (!matches.length) {
      status.textContent = "No matching pages. Try a broader topic or a skill name.";
      return;
    }

    results.replaceChildren(...matches.map((match) => resultItem(match, terms)));
    results.hidden = false;
    topics.hidden = true;
    status.textContent = matches.length === 1 ? "1 matching page." : matches.length + " matching pages.";
  }

  form.addEventListener("submit", (event) => event.preventDefault());
  input.addEventListener("input", render);
  clear.addEventListener("click", () => {
    input.value = "";
    input.focus();
    render();
  });
  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.key.toLowerCase() === "k") {
      event.preventDefault();
      input.focus();
    }
  });
  form.hidden = false;
  render();
})();
