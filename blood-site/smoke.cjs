// Run against the generated files using an installed Chromium and Playwright.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const origin = 'https://bench.test';

async function previewThemes(page) {
  // The regular visit saved dark mode. Preview changes must stay in the URL.
  await page.goto(origin + '/?theme=orbit&keep=1');
  const bar = page.locator('.preview');
  const root = page.locator('html');
  await bar.waitFor();
  assert.equal(await root.getAttribute('data-preview'), 'orbit');
  await page.locator('[data-filter="games"]').click();
  const count = await page.locator('.card:visible').count();
  await bar.getByRole('button', { name: 'Press' }).click();
  assert.equal(await root.getAttribute('data-theme'), 'light');
  assert.equal(await page.locator('.card:visible').count(), count);
  assert.equal(new URL(page.url()).searchParams.get('keep'), '1');
  assert.equal(await page.locator('.footer a').last().getAttribute('href'), '/feed.xml');
  await bar.getByRole('button', { name: 'Orbit' }).click();
  await page.locator('.theme-toggle:visible').click();
  assert.equal(await page.evaluate(() => localStorage.getItem('bw:data-theme')), 'dark');
  await page.locator('.nav').getByRole('link', { name: 'search' }).click();
  await bar.waitFor();
  assert.equal(await root.getAttribute('data-theme'), 'light');
  await page.locator('#search-input').fill('godot');
  await page.locator('#results-container a[href*="/hello-game-dev/"]').click();
  await bar.waitFor();
  assert.equal(await root.getAttribute('data-preview'), 'orbit');
  await page.locator('.tag-link[href$="#godot"]').click();
  await bar.waitFor();
  assert.equal(new URL(page.url()).hash, '#godot');
  await bar.getByRole('link', { name: 'Exit preview' }).click();
  await page.waitForURL(origin + '/categories/#godot');
  assert.equal(await bar.count(), 0);
  assert.equal(await root.getAttribute('data-theme'), 'dark');
}

async function smoke(browser) {
  const page = await browser.newPage();
  const errors = [];
  const requests = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    requests.push(url);
    if (url.origin !== origin) return route.abort();
    const file = url.pathname.endsWith('/') ? url.pathname + 'index.html' : url.pathname;
    return route.fulfill({ path: path.join(__dirname, 'target/dist', file) });
  });
  await page.goto(origin);
  assert.ok(requests.every(url => url.origin === origin && !url.pathname.endsWith('.css')));
  assert.deepEqual(await page.locator('.footer nav a').allTextContents(),
    ['x', 'bluesky', 'itch.io', 'github', 'linkedin', 'rss']);
  for (const chip of await page.locator('.chip').all()) {
    await chip.click();
    assert.equal(await chip.getAttribute('aria-pressed'), 'true');
    assert.equal(await page.locator('.card:visible').count(), Number(await chip.locator('.n').innerText()));
  }
  await page.locator('.theme-toggle:visible').click();
  await page.reload();
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'light');
  await page.locator('.theme-toggle:visible').click();
  assert.equal(await page.locator('html').getAttribute('data-theme'), 'dark');
  await page.locator('.nav a[href="/search/"]').click();
  const input = page.locator('#search-input');
  await input.fill('gOdOt');
  assert.ok(await page.locator('#results-container li:visible').count() > 0);
  await input.fill('nothing-matches-this-query');
  assert.ok(await page.locator('#no-results').isVisible());
  await input.fill('');
  assert.ok(await page.locator('#results-container').isHidden());
  for (const width of [320, 390, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    for (const route of ['/', '/archive/', '/categories/', '/search/', '/hello-game-dev/']) {
      await page.goto(origin + route);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.equal(overflow, 0, route + ' overflows at ' + width);
    }
  }
  assert.ok(!requests.some(url => url.pathname.startsWith('/themes/')));
  await previewThemes(page);
  for (const name of ['orbit', 'press']) {
    await page.goto(origin + '/?theme=' + name);
    await page.waitForFunction(name => getComputedStyle(document.querySelector('.ident'),
      name === 'orbit' ? '::after' : '::before').backgroundImage.includes(name + '.svg'), name);
    for (const width of [320, 390, 768, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      for (const selector of ['.preview', '.site-shell']) {
        const overflow = await page.locator(selector).evaluate(el => el.scrollWidth - el.clientWidth);
        assert.equal(overflow, 0, name + ' ' + selector + ' overflows at ' + width);
      }
    }
  }
  assert.deepEqual(errors, []);
  console.log('Verified requests, filters, saved mode, preview themes, search and responsive widths');
}

chromium.launch({ executablePath: process.env.CHROMIUM || '/usr/bin/chromium' })
  .then(async browser => {
    try { await smoke(browser); } finally { await browser.close(); }
  });
