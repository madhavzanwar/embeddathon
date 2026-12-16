// Renders docs/diagram/architecture.html to docs/architecture.png (local files only, no network).
// Run: NODE_PATH=$(npm root -g) node docs/diagram/render.js
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1700, height: 1210 }, deviceScaleFactor: 2 });
  page.on('request', r => { if (!r.url().startsWith('file:')) throw new Error('outside request: ' + r.url()); });
  await page.goto('file://' + path.join(__dirname, 'architecture.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.locator('#d').screenshot({ path: path.join(__dirname, '..', 'architecture.png') });
  await browser.close();
})();
