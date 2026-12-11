// Section-specific demonstrations; no installation or completion state is stored.
const pathChoice = new URLSearchParams(location.search).get('path') === 'new' ? 'new' : 'existing';
if (document.querySelector('.setup_guide')) {
  const fresh = pathChoice === 'new';
  document.querySelector('[data-guide-title]').textContent = fresh ? 'Start Turtle in a new repository' : 'Add Turtle to an existing project';
  document.querySelector('[data-guide-lead]').textContent = fresh ? 'Begin with an empty Git repository. Install Turtle, describe your project, then choose a first workflow.' : 'Keep your code and tools. Add Turtle’s skills, then refresh the documents that describe your project.';
  document.querySelector('[data-path-label]').textContent = fresh ? 'New repository' : 'Existing project';
  document.querySelector('[data-path-copy]').hidden = fresh;
  document.querySelector('.new_repository').hidden = !fresh;
  document.querySelector(`[data-path-link="${pathChoice}"]`).setAttribute('aria-current','page');
  document.title = (fresh ? 'New repository' : 'Existing project') + ' — Setup guide — Turtle AI';
}
const chooser = document.querySelector('.path_chooser');
if (chooser) chooser.addEventListener('change', () => {
  const fresh = chooser.elements.path.value === 'new';
  document.querySelector('#route_preview').hidden = false;
  document.querySelector('#route_title').textContent = fresh ? 'An empty repository, ready for Turtle.' : 'Your existing project, with Turtle alongside it.';
  document.querySelector('#route_first').textContent = fresh ? 'Create an empty Git repository and open it in Codex.' : 'Open your existing project in Codex and preserve its files.';
  document.querySelector('#choice_status').textContent = (fresh ? 'New repository' : 'Existing project') + ' selected. Open the guide when you’re ready.';
});
for (const button of document.querySelectorAll('[data-copy]')) button.addEventListener('click', async () => {
  const block = button.closest('.code_block');
  try {
    await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).textContent);
    block.querySelector('.copy_status').textContent = 'Copied. Paste into ' + (button.dataset.copy === 'new_repo_commands' ? 'your terminal.' : 'Codex chat.');
  } catch {
    block.querySelector('.copy_status').textContent = 'Copy is unavailable. Select the text and copy it manually.';
  }
});
// Real reading anchors take priority over the shared sample-destination feedback.
window.addEventListener('hashchange', event => {
  const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (!target || target.id === 'content') return;
  event.stopImmediatePropagation();
  if (target.matches('details')) target.open = true;
  target.setAttribute('tabindex', '-1');
  target.focus();
  target.scrollIntoView();
}, true);
