// Real on-page anchors take precedence over the shared shell's sample routes.
function releaseAnchor(event) {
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
window.addEventListener('hashchange', releaseAnchor);
window.addEventListener('load', () => { if (location.hash) releaseAnchor(); });
const upgradeForm = document.querySelector('.upgrade_form');
if (upgradeForm) {
  const select = document.getElementById('installed_version');
  const route = document.getElementById('upgrade_route');
  const status = document.getElementById('route_status');
  const steps = [
    {version: '2.0.0', title: 'Migrate v1.1.0 → v2.0.0', detail: 'Renamed skills and COMMIT’s changed default.'},
    {version: '2.1.0', title: 'Review v2.0.0 → v2.1.0', detail: 'Optional ticketing and shared consumers.'},
    {version: '2.2.0', title: 'Review v2.1.0 → v2.2.0', detail: 'Requirement-based tests and completion safeguards.'},
    {version: '2.3.0', title: 'Review v2.2.0 → v2.3.0', detail: 'CI/CD assessment and requirements ownership.'}
  ];
  select.addEventListener('change', () => {
    route.hidden = true;
    route.replaceChildren();
    status.textContent = '';
    select.removeAttribute('aria-invalid');
  });
  upgradeForm.addEventListener('submit', event => {
    event.preventDefault();
    const value = select.value;
    if (!value) {
      route.hidden = true;
      select.setAttribute('aria-invalid', 'true');
      status.textContent = 'Choose your installed version to show a reading route.';
      select.focus();
      return;
    }
    const title = document.createElement('h2'); title.id = 'route_title';
    const intro = document.createElement('p');
    route.replaceChildren(title, intro);
    if (value === 'unknown') {
      title.textContent = 'Confirm your starting version';
      intro.textContent = 'Check your installation record or the tag you copied. Local customizations may differ from an official release. Use the history to compare changes before choosing an upgrade path.';
      const link = document.createElement('a'); link.href = 'history.html'; link.textContent = 'Browse release history →'; route.append(link);
    } else if (value === '2.3.0') {
      title.textContent = 'You’re at the current source example';
      intro.textContent = 'v2.3.0 matches the release used in this mockup. Review its compatibility notes and check your installation if you have local changes.';
      const link = document.createElement('a'); link.href = 'v2_3_0.html#compatibility'; link.textContent = 'Review compatibility →'; route.append(link);
    } else {
      const start = {'1.1.0':0, '2.0.0':1, '2.1.0':2, '2.2.0':3}[value];
      const applicable = steps.slice(start);
      title.textContent = 'From v' + value + ' to v2.3.0';
      intro.textContent = 'Read these notes in order before updating files. Use the target release’s tagged source for a coordinated update; reconcile all intervening changes. This is a reading route, not a command runner.';
      const list = document.createElement('ol');
      for (const step of applicable) {
        const item = document.createElement('li'), link = document.createElement('a'), detail = document.createElement('p');
        link.href = 'v' + step.version.replaceAll('.', '_') + '.html#upgrade'; link.textContent = step.title;
        detail.textContent = step.detail; item.append(link, detail); list.append(item);
      }
      route.append(list);
    }
    route.hidden = false;
    status.textContent = 'Reading guidance shown below.';
    route.focus({preventScroll:true});
    route.scrollIntoView({block:'start'});
  });
}
