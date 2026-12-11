(() => {
  "use strict";
  const chooser = document.querySelector("[data-setup-chooser]");
  if (!chooser) return;

  const form = chooser.querySelector("form");
  const links = chooser.querySelector("[data-setup-links]");
  const destinations = Array.from(links.querySelectorAll("a[data-path]"));
  const preview = chooser.querySelector("[data-setup-preview]");
  const startingPoints = preview.querySelectorAll("[data-path]");
  const status = chooser.querySelector("[data-setup-status]");

  function selectedGuide() {
    return destinations.find((link) => link.dataset.path === form.elements.path.value);
  }

  function showPath() {
    const guide = selectedGuide();
    for (const start of startingPoints) {
      start.hidden = start.dataset.path !== guide?.dataset.path;
    }
    preview.hidden = !guide;
    status.textContent = guide ? `${guide.textContent} setup path shown.` : "";
  }

  form.addEventListener("change", showPath);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const guide = selectedGuide();
    if (guide) window.location.assign(guide.href);
  });
  window.addEventListener("pageshow", showPath);
  showPath();
  form.hidden = false;
  links.hidden = true;
})();
