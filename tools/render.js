// Рисунки из build/svg в PNG. Заодно проверяет, что надписи не вылезли за поля.
// node tools/render.js <папка svg> <куда> <масштаб> [имена]
// Шрифты берутся из первой книги серии; другую папку можно задать переменной FONTS.
// Нужен Playwright (Chromium).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [svgDir, pngDir, scale, ...only] = process.argv.slice(2);
  const fdir = process.env.FONTS || path.join(__dirname, '..', '..', 'ai-automation-engineering', 'book', 'src', 'fonts');
  const FAM = { inter: 'Inter', interdisplay: 'Inter Display', mono: 'JetBrains Mono' };
  const face = fs.readdirSync(fdir).filter(f => /-\d+\.woff2$/.test(f)).map(f => { const [fam, w] = f.replace('.woff2', '').split('-');
    return `@font-face{font-family:'${FAM[fam]}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(fdir, f)).toString('base64')})}`; }).join('');
  fs.mkdirSync(pngDir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: +scale, viewport: { width: 1080, height: 1350 } });
  for (const f of fs.readdirSync(svgDir).filter(f => f.endsWith('.svg'))) {
    const n = f.replace('.svg', '');
    if (only.length && !only.includes(n)) continue;
    const svg = fs.readFileSync(path.join(svgDir, f), 'utf8');
    await p.setContent(`<!doctype html><meta charset="utf-8"><style>${face}*{margin:0}svg{display:block}</style>${svg}`);
    await p.evaluate(() => document.fonts.ready);
    // тексты, вылезшие за поля холста
    const bad = await p.evaluate(() => [...document.querySelectorAll('text')].map(t => {
      const r = t.getBoundingClientRect(); return [t.textContent.slice(0, 40), Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)];
    }).filter(r => r[1] < 40 || r[2] > 1040 || r[3] < 20 || r[4] > 1335));
    if (bad.length) console.log(n, 'out of margins:', JSON.stringify(bad));
    await p.screenshot({ path: path.join(pngDir, n + '.png'), clip: { x: 0, y: 0, width: 1080, height: 1350 } });
  }
  await b.close();
})();
