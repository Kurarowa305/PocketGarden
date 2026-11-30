const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const path = require('node:path');

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(path.resolve(__dirname, '../web/index.html')).href);
    assert(await page.isDisabled('[data-tutorial]'));
    await page.check('[value="本を読む"]');
    await page.click('[data-tutorial]');
    await page.check('[value="rose"]');
    await page.reload();
    assert(await page.isChecked('[value="rose"]'));
    await page.click('[data-tutorial]');
    await page.reload();
    assert.equal(await page.locator('[data-log]').count(),1);
    assert.match(await page.locator('[data-log]').innerText(),/本を読む/);
    assert.equal(await page.locator('.garden-card img').getAttribute('src'),'rose0.webp');
    await page.click('[data-tab="habits"]');
    await page.click('[data-add]');
    await page.fill('#name', '英語');
    await page.click('form button');
    await page.click('[data-tab="home"]');
    const habits = page.locator('[data-log]');
    const colors = item => item.evaluate(el => [
      getComputedStyle(el).backgroundColor,
      getComputedStyle(el.querySelector('.tick')).backgroundColor,
      el.querySelector('.tick').textContent
    ]);
    const first = habits.first(), other = habits.last();
    const initial = await colors(other);
    await first.click();
    assert(await page.locator('.growth').isVisible());
    assert.deepEqual(await colors(other), initial);
    assert.notDeepEqual(await colors(first), initial);
    assert(await other.isDisabled());
    await page.locator('.growth').waitFor({state:'hidden'});
    assert.deepEqual(await colors(other), initial);
    assert(await other.isEnabled());
    assert(await first.isDisabled());
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
