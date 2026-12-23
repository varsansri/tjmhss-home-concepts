// Full-page screenshots of each concept (desktop + mobile) from local files.
const puppeteer = require('C:/Users/varsa/tjmhss-seo/evidence/node_modules/puppeteer-core');
const path = require('path'); const fs = require('fs');
const ROOT = path.resolve(__dirname, '..'); const OUT = path.join(ROOT, '_shots'); fs.mkdirSync(OUT, { recursive: true });
const slugs = process.env.ONLY ? process.env.ONLY.split(',') : ['1-sunny-classroom', '2-campus-story', '3-playful-notebook', '4-bright-and-bold', '5-clean-and-colourful', '6-grand-campus', '7-warm-arches', '8-school-stories', '9-happy-circles', '10-blue-and-gold'];
(async () => {
  const b = await puppeteer.launch({ executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', headless: 'new' });
  for (const s of slugs) for (const [tag, w, h, m] of [['desk', 1366, 800, false], ['mob', 390, 844, true]]) {
    const p = await b.newPage(); await p.setViewport({ width: w, height: h, isMobile: m, deviceScaleFactor: 1 });
    await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); const BASE = process.env.BASE; await p.goto(BASE ? BASE + s + '/' : 'file:///' + path.join(ROOT, s, 'index.html').replace(/\\/g, '/'), { waitUntil: 'networkidle0', timeout: 90000 });
    await p.evaluate(() => document.querySelectorAll('[loading=lazy]').forEach(i => i.loading = 'eager')); await p.evaluate(() => { const f = document.querySelector('iframe.map'); if (f) f.scrollIntoView(); }); await new Promise(r => setTimeout(r, 3000));
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } scrollTo(0, 0); });
    const MAP = 'data:image/jpeg;base64,' + fs.readFileSync(path.join(OUT, 'map.jpg')).toString('base64');
    await p.evaluate(src => { const f = document.querySelector('iframe.map'); if (f) { const i = document.createElement('img'); i.src = src; i.className = 'map'; i.style.objectFit = 'cover'; f.replaceWith(i); } }, MAP);
    await p.evaluate(() => document.querySelectorAll('details.more').forEach(d => d.open = true)); await p.addStyleTag({ content: '.float{animation:none!important}.site-header{position:relative!important}' });
    await new Promise(r => setTimeout(r, process.env.BASE ? 4000 : 1200));
    await p.screenshot({ path: path.join(OUT, `${s}-${tag}.png`), fullPage: true });
    const hh = await p.evaluate(() => document.body.scrollHeight); console.log(s, tag, hh, 'sideways', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 'broken', await p.evaluate(() => [...document.images].filter(i => !i.naturalWidth).map(i => i.src)));
    await p.close();
  }
  await b.close();
})();
