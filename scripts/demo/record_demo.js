// Records the captioned demo video (about 4-5 minutes) of the real app.
// Needs: the app on port 8000 (SUBMISSION_MODE=1, Param 2 key), and for the "after 6 pm" part the same app on
// port 8001 with the API-end clock forced to "ended" and no key (see scripts/demo/after_api_end.py).
// Run: NODE_PATH=$(npm root -g) node scripts/demo/record_demo.js   -> scripts/demo/raw/*.webm
// Convert: ffmpeg -i raw/X.webm -c:v libx264 -pix_fmt yuv420p -movflags +faststart out.mp4
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '../..');
// Pauses of 2.5-10 s (app scenes) are shortened; the long text cards keep their full reading time.
const W = ms => new Promise(r => setTimeout(r, ms >= 2500 && ms <= 10000 ? ms * 0.65 : ms));

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir: path.join(__dirname, 'raw'), size: { width: 1280, height: 720 } } });
  const p = await ctx.newPage();
  await p.goto('file://' + __dirname + '/stage.html');
  await p.evaluate(([r]) => { const st = document.createElement('style'); st.textContent = `@font-face{font-family:PJ;src:url("file://${r}/app/static/fonts/plus-jakarta-sans.woff2")}`; document.head.appendChild(st); }, [ROOT]);
  const cap = (s, t, x) => p.evaluate(([s, t, x]) => cap(s, t, x), [s, t, x]);
  const card = (h, x) => p.evaluate(([h, x]) => showCard(h, x), [h, x]);
  const appFrame = port => p.frames().find(x => x.url().startsWith(`http://localhost:${port}/`) && !x.url().includes('/board'));
  const load = async (port) => { await p.evaluate(u => { document.getElementById('app').src = u; }, `http://localhost:${port}/`); await W(2500); return appFrame(port); };

  // ---- Intro cards
  await card('Kisan Sawal', '<p>Find what the Kisan Call Centre already told other farmers with the same problem.</p><p>Marathi · Hindi · English</p><p style="margin-top:28px;color:#bfe0b8">BharatGen Embeddathon 2026 · The only AI model inside: BharatGen Param 2 Embedding.</p>');
  let f = await load(8000);
  await W(7000);
  await card('The problem', '<p>The Kisan Call Centre (1800-180-1551) logs every farmer call with the question and the advice given. The public archive used here has <b>1.42 crore calls</b>.</p><p>The same problems come back every season: pink bollworm, termites, yellow leaves. That advice is public, but a farmer cannot search it.</p>');
  await W(14000);
  await card('What Kisan Sawal does', '<p>1. The farmer picks a language and types the problem, in their own words.</p><p>2. The app shows up to <b>three real past answers</b> from the call centre, with crop, place and date.</p><p>3. If nothing is close enough, it says <b>"we are not sure"</b> and gives the helpline. It never writes advice of its own.</p>');
  await W(15000);

  // ---- Ask screen
  await cap('The app', 'One screen to ask', 'Big text, works on a cheap phone. The farmer <b>chooses</b> Marathi, Hindi or English: no voice typing, no automatic language detection, no translation.');
  await W(7000);
  await f.evaluate(() => window.scrollTo({ top: 400, behavior: 'smooth' })); await W(1500);
  await cap('The app', 'Examples and a safety note', 'Tap-to-ask examples help first-time users. A note reminds farmers to check with the local Krishi Vigyan Kendra before spraying.');
  await W(6000);
  await f.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' })); await W(1200);

  const typeQ = async (li, q, delay = 110) => {
    await f.click(`#langs button:nth-child(${li})`); await W(900);
    await f.fill('#q', ''); await f.click('#q'); await f.type('#q', q, { delay }); await W(800);
  };
  const go = async () => {
    await f.click('#go');
    await f.waitForFunction(() => (!document.querySelector('#results').hidden && document.querySelector('#loading').hidden) || !document.querySelector('#notsure').hidden, null, { timeout: 90000 });
    await W(900);
  };
  const scroll = async (px, steps = 8, pause = 550) => { for (let i = 0; i < steps; i++) { await f.evaluate(d => window.scrollBy({ top: d, behavior: 'smooth' }), px / steps); await W(pause); } };
  const top = async () => { await f.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' })); await W(900); };
  const back = async () => { await top(); const ns = await f.$eval('#notsure', e => !e.hidden); await f.click(ns ? '#back2' : '#back1'); await W(900); };

  // ---- Marathi
  await cap('1 · Marathi', 'A cotton farmer asks', '"कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे" (How do I control pink bollworm in cotton?)');
  await typeQ(1, 'कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे');
  await cap('1 · Marathi', 'Crop name recognised', 'While typing, a plain word list (no AI) spots the crop and shows its name in other languages, as found in real call-centre records. Tap a chip to see where it came from.');
  await W(4000);
  const chip = f.locator('#crop-match .crop-chip').nth(1);
  if (await chip.count()) { await chip.click(); await W(5000); await f.locator('#crop-match .crop-chip').nth(1).click(); await W(800); }
  await cap('1 · Marathi', 'Param 2 Embedding at work', 'The question is turned into 2,048 numbers by <b>Param 2 Embedding</b> (one call, logged) and compared with 45,000 past answers that were turned into numbers once, in advance.');
  await go();
  await W(4000);
  await cap('1 · Marathi', 'Real past answers', 'Each card is a real call-centre answer: year first (old advice can be outdated), the answer, the original question, crop, district and state.');
  await W(6000);
  await cap('1 · Marathi', 'An honest warning', 'The yellow box says the match is good but not certain, with a one-tap call button. A dose warning reminds the farmer to check the quantity before use.');
  await W(3000); await scroll(700); await W(3000);
  const more = await f.$('#cards .card button.more:not([hidden])');
  if (more) { await cap('1 · Marathi', 'Read the full answer', 'Long answers are shortened; one tap opens the full text and the full question.'); await more.click(); await W(5000); await more.click(); await W(800); }
  await top();
  await cap('1 · Marathi', 'Narrow it down', 'Crop and state chips come from the results themselves. Tap a state to see only advice given there.');
  const st = await f.$('#facets1 button:nth-of-type(2)');
  await W(3000);
  if (st) { await f.evaluate(() => document.querySelector('#facets1').scrollIntoView({ behavior: 'smooth', block: 'center' })); await W(1200); }
  const stBtns = await f.$$('#facets1 button');
  if (stBtns.length > 3) { await stBtns[3].click(); await W(4500); await (await f.$$('#facets1 button'))[2].click(); await W(2000); }
  await top();
  await cap('1 · Marathi', 'Word search, side by side', 'The <b>Words only</b> tab is plain keyword search (BM25, no AI). "Best matches" merges the Param 2 ranking with it, and the line under the chips says how many answers word search alone missed.');
  await W(3000); await f.click('#tab-w'); await W(5000); await scroll(500, 5); await W(2000); await top(); await f.click('#tab-m'); await W(2500);
  await back();

  // ---- Hindi
  await cap('2 · Hindi', 'Same app, in Hindi', '"गेहूं में दीमक का इलाज बताइए" (What is the treatment for termites in wheat?)');
  await typeQ(2, 'गेहूं में दीमक का इलाज बताइए');
  await W(3000);
  await go();
  await cap('2 · Hindi', 'Termite remedies from past calls', 'The same 45,000 records serve all three languages. Answers in the language the farmer chose are shown first; this preference can be switched off.');
  await W(5000); await scroll(900, 9); await W(3000);
  await back();

  // ---- English
  await cap('3 · English', 'In English', '"yellow leaves in paddy what to apply"');
  await typeQ(3, 'yellow leaves in paddy what to apply', 90);
  await W(2500); await go();
  await cap('3 · English', 'Meaning, not just words', 'Param 2 matches the meaning across languages: an English question can find an answer the call centre gave in Hindi, as here.');
  await W(6000); await scroll(600, 6); await W(3000);
  await back();

  // ---- Off-topic
  await cap('4 · Off-topic', 'A question it should not answer', '"what is the cricket score today"');
  await typeQ(3, 'what is the cricket score today', 90);
  await W(2000); await go();
  await cap('4 · Off-topic', 'Honest "not sure"', 'If the closest past answer is too far in meaning (a cut-off chosen on test questions), the app does not guess. A wrong tip can harm a crop, so it sends the farmer to the call centre.');
  await W(9000);
  await back();

  // ---- Officer board
  await p.evaluate(() => showWide('For officers: what farmers asked', 'A second page for Krishi Vigyan Kendra and agriculture officers. Real call counts by state, district, month and crop (plain counts), and themes in past answers grouped with the stored Param 2 vectors (no new model call).', 'http://localhost:8000/board'));
  await W(3000);
  const bf = p.frames().find(x => x.url().includes('/board'));
  if (bf) {
    await bf.waitForSelector('#f-state option[value="Maharashtra"]', { state: 'attached', timeout: 30000 }).catch(() => {});
    await W(3000);
    await bf.selectOption('#f-state', 'Maharashtra').catch(() => {});
    await bf.waitForFunction(() => !document.querySelector('#vol').hidden && document.querySelector('#th-list').children.length > 0, null, { timeout: 60000 }).catch(() => {});
    await W(4000);
    for (let i = 0; i < 6; i++) { await bf.evaluate(() => document.scrollingElement.scrollBy({ top: 140, behavior: 'smooth' })); await W(900); }
    await W(2500);
    for (let i = 0; i < 6; i++) { await bf.evaluate(() => document.scrollingElement.scrollBy({ top: 160, behavior: 'smooth' })); await W(900); }
    await W(3500);
  }

  // ---- After the API ends
  await card('After 6 pm today', '<p>The organisers\' Param 2 API ends on 17 December 2026, 6 pm IST.</p><p>The app keeps working. 7,018 likely questions were turned into numbers in advance; a question close to one of them borrows its numbers, and the screen says so. Anything else falls back to word search.</p><p style="color:#bfe0b8">Next: the same app, simulated as if the API has already ended.</p>');
  f = await load(8001);
  await W(12000);
  await cap('After the API ends', 'A prepared question', 'The cotton question was prepared in advance, so it still gets real Param 2 meaning results. The notice at the top says this honestly.');
  await typeQ(1, 'कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे', 40);
  await go(); await W(7000); await back();
  await cap('After the API ends', 'A similar question', '"tomato leaf curl virus control" was never prepared, but it is close to a prepared one. The notice names the question whose numbers it borrowed.');
  await typeQ(3, 'tomato leaf curl virus control', 70);
  await go(); await W(8000); await back();

  // ---- Architecture and rules
  await p.evaluate(([r]) => showImg('file://' + r + '/docs/architecture.png', 'Before: 45,000 cleaned call-centre answers are turned into numbers once, offline. Live: only the farmer\'s question is embedded. Every Param 2 call goes through one file (<b>app/param2.py</b>) and is logged.'), [ROOT]);
  await W(16000);
  await p.evaluate(([r]) => showImg('file://' + r + '/docs/workflow.png', 'The whole workflow, from the public data to the answer on the phone.'), [ROOT]);
  await W(12000);
  await card('Rules we kept', '<p>Param 2 Embedding is the only AI model. No chatbot, no translation, no voice typing, no OCR, no re-ranker.</p><p>The API key stays on the server, never in the code or the browser.</p><p>The README lists every model call the product makes, and every call is logged.</p><p>Cost: ₹0.</p>');
  await W(15000);
  await card('Honest numbers', '<p>36 fresh questions, written and committed before a single run: the right answer is in the top 3 for <b>22 of 36 (61%)</b>. Word search alone: 19 of 36.</p><p>Median speed on 17 December: about half a second per search.</p><p>Weak spots: questions typed in English letters ("gehu me dimak"), and 3 of 8 fresh off-topic questions got a weak match instead of "not sure".</p><p>Full details: EVALUATION.md.</p>');
  await W(18000);
  await card('Kisan Sawal', '<p>Code, README with every model call, and the evaluation:</p><p><b>github.com/madhavzanwar/embeddathon</b></p><p style="margin-top:28px;color:#bfe0b8">Data: Kisan Call Centre records, Ministry of Agriculture &amp; Farmers Welfare, published on data.gov.in (Government Open Data License – India).</p>');
  await W(9000);
  await ctx.close(); await b.close();
})();
