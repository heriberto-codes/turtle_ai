(() => {
  "use strict";
  const menu = document.querySelector(".menu-button");
  const sidebar = document.getElementById("site_navigation");
  const content = document.getElementById("site_content");
  const phone = window.matchMedia("(max-width: 760px)");
  if (!menu || !sidebar || !content) return;

  function closeMenu(returnFocus = false) {
    menu.setAttribute("aria-expanded", "false");
    sidebar.hidden = phone.matches;
    if (returnFocus && phone.matches) menu.focus();
  }

  function resizeMenu() {
    const hidingFocusedLinks = phone.matches && sidebar.contains(document.activeElement);
    const hidingFocusedButton = !phone.matches && document.activeElement === menu;
    menu.hidden = !phone.matches;
    closeMenu(hidingFocusedLinks);
    if (hidingFocusedButton) {
      (sidebar.querySelector("a[aria-current]") || sidebar.querySelector("a")).focus();
    }
  }

  menu.addEventListener("click", () => {
    const open = menu.getAttribute("aria-expanded") !== "true";
    menu.setAttribute("aria-expanded", String(open));
    sidebar.hidden = !open;
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && phone.matches && !sidebar.hidden) {
      event.preventDefault();
      closeMenu(true);
    }
  });

  function focusTarget(destination) {
    for (let parent = destination.parentElement; parent; parent = parent.parentElement) {
      if (parent.tagName === "DETAILS") parent.open = true;
    }
    if (!destination.hasAttribute("tabindex")) destination.setAttribute("tabindex", "-1");
    destination.focus({ preventScroll: true });
    destination.scrollIntoView({ block: "start" });
  }

  // Preserve native navigation, including modified clicks and URL history.
  // Same-page anchors additionally give keyboard focus to the actual target.
  document.addEventListener("click", (event) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest("a[href]");
    if (!link || link.target || link.hasAttribute("download")) return;
    const url = new URL(link.href, window.location.href);
    if (url.origin !== location.origin || url.pathname !== location.pathname || url.search !== location.search) return;
    if (url.hash) {
      let identifier;
      try { identifier = decodeURIComponent(url.hash.slice(1)); } catch { return; }
      const destination = document.getElementById(identifier);
      if (destination) focusTarget(destination);
    }
    if (phone.matches && sidebar.contains(link)) {
      closeMenu();
      if (!url.hash) content.focus();
    }
  });

  function focusFragment() {
    if (!location.hash) return;
    let identifier;
    try { identifier = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const destination = document.getElementById(identifier);
    if (!destination) return;
    focusTarget(destination);
  }

  function currentTopic() {
    const links = [...sidebar.querySelectorAll(".topic-links a")];
    const exact = links.find((link) => {
      const url = new URL(link.href);
      return url.pathname === location.pathname && url.hash === location.hash;
    });
    const selected = exact || links.find((link) => link.dataset.currentTopic === "true");
    for (const link of links) {
      if (link === selected) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
  }

  phone.addEventListener("change", resizeMenu);
  window.addEventListener("hashchange", () => { focusFragment(); currentTopic(); });
  resizeMenu();
  focusFragment();
  currentTopic();
})();
