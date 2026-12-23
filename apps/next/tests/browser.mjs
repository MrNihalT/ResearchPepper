import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { chromium } from 'playwright';

const origin = process.env.NEXT_BASE_URL ?? 'http://127.0.0.1:4400';
const modes = ['csr', 'ssr', 'ssg', 'isr'];
const screenshotDir = new URL('../../../tmp/screenshots/', import.meta.url);
await mkdir(screenshotDir, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });

try {
  for (const mode of modes) {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const page = await context.newPage();
    for (const workload of ['content', 'catalogue', 'interactive']) {
      const response = await page.goto(`${origin}/${mode}/${workload}`, { waitUntil: 'networkidle' });
      assert.equal(response.status(), 200, `${mode}/${workload}`);
      await page.getByTestId('meaningful-content').waitFor();
      assert.equal(await page.locator('main').getAttribute('data-mode'), mode);
      assert.equal(await page.locator('main').getAttribute('data-workload'), workload);
      const version = await page.locator('[data-version]').getAttribute('data-version');
      assert.match(version, /^[1-9]\d*$/);
      if (mode !== 'isr') assert.equal(version, '1');
      if (workload === 'content') {
        assert.ok((await page.locator('article h2').textContent()).startsWith('A Guide to Thoughtful Spaces'));
        assert.equal(await page.locator('article p').count(), 3);
      } else {
        assert.equal(await page.locator('.card').count(), 12);
        assert.equal(await page.locator('.card h2').first().textContent(), 'Amber Lamp');
      }
      if (workload === 'catalogue') {
        await page.getByRole('button', { name: 'Next' }).click();
        await page.getByText('Page 2').waitFor();
        assert.equal(await page.locator('.card').count(), 12);
        await page.getByLabel('Category').selectOption('lighting');
        await page.getByText('Page 1').waitFor();
        assert.equal(await page.locator('.card').count(), 12);
      }
      if (workload === 'interactive') {
        await page.getByRole('button', { name: 'Add Amber Lamp' }).click();
        await page.getByText('Cart items 1').waitFor();
        await page.getByRole('button', { name: 'Remove Amber Lamp' }).click();
        await page.getByText('Cart items 0').waitFor();
        await page.getByLabel('Search').fill('Amber');
        await page.getByRole('button', { name: 'Search' }).click();
        await page.waitForFunction(() => document.querySelectorAll('.card').length === 6);
        await page.screenshot({ path: new URL(`${mode}-interactive.png`, screenshotDir).pathname, fullPage: true });
      }
      console.log(`PASS ${mode}/${workload}`);
    }
    await context.close();
  }
} finally {
  await browser.close();
}
