// Handle real article targets before the shared navigation's sample destinations.
function readingAnchor(event) {
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  const target = document.getElementById(id);
  if (!target) return;
  if (event) event.stopImmediatePropagation();
  if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
  document.querySelector('#topics')?.classList.remove('open');
  document.querySelector('#menu')?.setAttribute('aria-expanded', 'false');
  target.focus({preventScroll: true});
  target.scrollIntoView({block: 'start'});
}
window.addEventListener('hashchange', readingAnchor);
window.addEventListener('load', () => { if (location.hash) readingAnchor(); });
for (const button of document.querySelectorAll('[data-copy]')) {
  button.addEventListener('click', async () => {
    const id = button.dataset.copy;
    const status = document.getElementById(id + '_status');
    try {
      await navigator.clipboard.writeText(document.getElementById(id).textContent);
      status.textContent = 'Prompt copied. Paste it into your project’s Codex chat.';
    } catch {
      status.textContent = 'Copy unavailable. Select the prompt text and copy it manually.';
    }
  });
}
