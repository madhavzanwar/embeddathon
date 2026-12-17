const { chromium } = require('playwright');
// Records docs/demo video: start the app on port 8000 first, then: NODE_PATH=$(npm root -g) node scripts/demo/record_demo.js
// Output: scripts/demo/raw/*.webm; convert with ffmpeg -i raw/X.webm -c:v libx264 -pix_fmt yuv420p out.mp4
const ROOT = require('path').resolve(__dirname, '../..');
const W = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir: require('path').join(__dirname, 'raw'), size: { width: 1280, height: 720 } } });
  const p = await ctx.newPage();
  await p.goto('file://' + __dirname + '/stage.html');
  await p.evaluate(([r]) => { const st = document.createElement('style'); st.textContent = `@font-face{font-family:PJ;src:url("file://${r}/app/static/fonts/plus-jakarta-sans.woff2")}`; document.head.appendChild(st); }, [ROOT]);
  const cap = (s, t, x) => p.evaluate(([s, t, x]) => cap(s, t, x), [s, t, x]);
  await p.evaluate(() => showCard('Kisan Sawal', '<p>A farmer types a farming question in Marathi, Hindi or English.</p><p>The app shows up to three real past answers from the Kisan Call Centre, or says honestly that it is not sure and gives the helpline 1800-180-1551.</p><p style="margin-top:28px;color:#bfe0b8">The only AI model inside: BharatGen Param 2 Embedding.</p>'));
  await p.evaluate(() => document.getElementById('app').src = 'http://localhost:8000/');
  await W(7000);
  const f = p.frames().find(x => x.url().startsWith('http://localhost:8000'));
  await cap('Start', 'Pick your language', 'No voice typing and no automatic language detection. The farmer chooses <b>मराठी, हिंदी or English</b>.');
  await W(4000);
  const ask = async (li, q, step, title, body) => {
    await f.click(`#langs button:nth-child(${li})`); await W(700);
    await cap(step, title, body);
    await f.fill('#q', ''); await f.click('#q'); await f.type('#q', q, { delay: 70 }); await W(600);
    await f.click('#go');
    await f.waitForFunction(() => (!document.querySelector('#results').hidden && document.querySelector('#loading').hidden) || !document.querySelector('#notsure').hidden, null, { timeout: 90000 });
    await W(800);
  };
  const scroll = async (px, steps = 6) => { for (let i = 0; i < steps; i++) { await f.evaluate(d => window.scrollBy({ top: d, behavior: 'smooth' }), px / steps); await W(450); } };
  // Marathi
  await ask(1, 'कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे', '1 · Marathi', 'Cotton pink bollworm', 'The question is turned into a vector by <b>Param 2 Embedding</b> and compared with 45,000 past Kisan Call Centre answers.');
  await cap('1 · Marathi', 'Real past answers', 'Each card is a real KCC answer with crop, state and date. A yellow note says when the match is not certain, with the helpline.');
  await W(3500); await scroll(900); await W(1500);
  await f.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' })); await W(1000);
  await cap('1 · Marathi', 'Word search, side by side', 'The <b>Words only</b> tab is plain keyword search (BM25, no AI), so judges and farmers can compare. "Best matches" merges both lists.');
  await f.click('#tab-w'); await W(3500); await scroll(500, 4); await W(1500);
  await f.evaluate(() => window.scrollTo({ top: 0 })); await f.click('#tab-m'); await W(800);
  await f.click('#back1'); await W(800);
  // Hindi
  await ask(2, 'गेहूं में दीमक का इलाज बताइए', '2 · Hindi', 'Termite in wheat', 'Same index, different language. Answers in the same language are shown first.');
  await W(3000); await scroll(700); await W(2000);
  await f.evaluate(() => window.scrollTo({ top: 0 })); await f.click('#back1'); await W(800);
  // Not sure
  await ask(3, 'what is the cricket score today', '3 · Off-topic', 'Honest "not sure"', 'When the best match is too weak (similarity below a cut-off chosen on test data), the app does not guess. It gives the Kisan Call Centre number.');
  await W(6000);
  // Architecture
  await p.evaluate(([r]) => showImg('file://' + r + '/docs/architecture.png', 'Every Param 2 call goes through one file (<b>app/param2.py</b>) and is logged. The corpus is embedded once offline; at run time only the question is embedded.'), [ROOT]);
  await W(9000);
  await p.evaluate(() => showCard('Honest numbers', '<p>On 36 fresh questions written after the app was frozen: the right answer is in the top 3 for <b>22 of 36 (61%)</b>. Word search alone: 19 of 36.</p><p>Romanised Hindi and Marathi (typed in English letters) is the weakest case.</p><p>3 of 8 fresh off-topic questions still get a weak match instead of "not sure".</p><p>After the API ends, 7,018 prepared questions still work from saved vectors.</p>'));
  await W(11000);
  await p.evaluate(() => showCard('Kisan Sawal', '<p>Code, README with every model call, and the full evaluation:</p><p><b>github.com/madhavzanwar/embeddathon</b></p><p style="margin-top:28px;color:#bfe0b8">Data: Kisan Call Centre records, Ministry of Agriculture &amp; Farmers Welfare, via data.gov.in (Government Open Data License – India).</p>'));
  await W(6000);
  await ctx.close(); await b.close();
})();
