// Renders every SVG in this folder to PNG (1080px and 3000px) with headless Chromium.
// Run: node render_png.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = __dirname;
  const outDir = path.join(dir, 'png');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(dir, file), 'utf8');
    for (const [suffix, scale] of [['', 1], ['@3000', 3000 / 1080]]) {
      const page = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: scale });
      await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
      await page.locator('svg').screenshot({
        path: path.join(outDir, file.replace('.svg', `${suffix}.png`)),
        omitBackground: true,
      });
      await page.close();
    }
    console.log('rendered', file);
  }
  await browser.close();
})();
