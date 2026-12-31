// Run against the generated files using an installed Chromium and Playwright.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const origin = 'https://bench.test';

async function smoke(browser) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) return route.abort();
    const file = url.pathname.endsWith('/') ? url.pathname + 'index.html' : url.pathname;
    return route.fulfill({ path: path.join(__dirname, 'target/dist', file) });
  });
  await page.goto(origin);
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
  assert.deepEqual(errors, []);
  console.log('Verified filters, theme persistence, search and responsive widths');
}

chromium.launch({ executablePath: process.env.CHROMIUM || '/usr/bin/chromium' })
  .then(async browser => {
    try { await smoke(browser); } finally { await browser.close(); }
  });
