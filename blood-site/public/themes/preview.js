// Only the preview URL opts in. Leave the visitor's saved light/dark setting alone.
const root = document.documentElement;
const url = new URL(location.href);
const defaults = { bench: root.dataset.theme || 'dark', orbit: 'dark', press: 'light' };
const modes = { ...defaults };
const initial = url.searchParams.get('theme');
const theme = Object.hasOwn(modes, initial) ? initial : 'bench';
const mode = url.searchParams.get('mode');
if (mode === 'light' || mode === 'dark') modes[theme] = mode;

for (const name of ['preview', 'orbit', 'press']) {
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = '/themes/' + name + '.css';
  document.head.append(link);
}

if (document.readyState === 'loading') {
  await new Promise(resolve => document.addEventListener('DOMContentLoaded', resolve, { once: true }));
}

const bar = document.createElement('aside');
bar.className = 'preview';
bar.setAttribute('aria-label', 'Theme preview');
bar.innerHTML = `
  <button data-skin="bench">Bench</button>
  <button data-skin="orbit">Orbit</button>
  <button data-skin="press">Press</button>
  <a aria-label="Exit preview" title="Exit preview">×</a>`;
document.body.prepend(bar);

const buttons = bar.querySelectorAll('button');
const links = [...document.querySelectorAll('.site-shell a[href]')].filter(a =>
  a.origin === location.origin && a.pathname.endsWith('/'));

function show(skin) {
  root.dataset.preview = skin;
  root.dataset.theme = modes[skin];
  for (const button of buttons) button.setAttribute('aria-pressed', button.dataset.skin === skin);
  const current = new URL(location.href);
  for (const link of [current, ...links]) {
    const next = new URL(link.href);
    next.searchParams.set('theme', skin);
    if (modes[skin] === defaults[skin]) next.searchParams.delete('mode');
    else next.searchParams.set('mode', modes[skin]);
    link.href = next.href;
  }
  history.replaceState(history.state, '', current);
  current.searchParams.delete('theme');
  current.searchParams.delete('mode');
  bar.querySelector('a').href = current.href;
}

for (const button of buttons) button.addEventListener('click', () => show(button.dataset.skin));
for (const toggle of document.querySelectorAll('.theme-toggle')) {
  toggle.removeAttribute('data-bw-remember');
  toggle.addEventListener('click', () => {
    modes[root.dataset.preview] = toggle.dataset.bwValue;
    show(root.dataset.preview);
    document.querySelector('.theme-toggle[data-bw-value="' +
      (root.dataset.theme === 'dark' ? 'light' : 'dark') + '"]').focus({ preventScroll: true });
  });
}
show(theme);
