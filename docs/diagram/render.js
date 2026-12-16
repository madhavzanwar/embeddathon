// Renders the diagram sources to PNG (local files only, no network).
// Run: NODE_PATH=$(npm root -g) node docs/diagram/render.js   (all)  or  ... render.js workflow
const path = require('path');
const { chromium } = require('playwright');
const ALL = ['architecture', 'workflow'];
const ns = JSON.parse(require('fs').readFileSync(path.join(__dirname, '..', '..', 'config.json'), 'utf8')).not_sure;
const CUTS = {sure: ns.min_top1_cosine, weak: ns.weak_min_top1_cosine};
(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : ALL;
  const browser = await chromium.launch();
  for (const name of names) {
    const page = await browser.newPage({ viewport: { width: 1800, height: 2200 }, deviceScaleFactor: 2 });
    await page.addInitScript(c => { window.CUTS = c; }, CUTS);
    page.on('request', r => { if (!r.url().startsWith('file:')) throw new Error('outside request: ' + r.url()); });
    page.on('pageerror', e => { console.error(name, e.message); process.exitCode = 1; });
    await page.goto('file://' + path.join(__dirname, name + '.html'));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.locator('#d').screenshot({ path: path.join(__dirname, '..', name + '.png') });
    await page.close();
  }
  await browser.close();
})();
