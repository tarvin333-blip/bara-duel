// node tools/antler_test.js sim N   -> N auto runs (win rate, where runs end)
// node tools/antler_test.js shots DIR -> every hero card, ultimate and boss move, as contact frames
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..', 'web', 'antler'), [, , mode, arg, only] = process.argv;
const T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp', png: 'image/png', mp3: 'audio/mpeg' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURI(q.url.split('?')[0]).replace(/\/$/, '/index.html')); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[f.split('.').pop()] || 'text/plain' }); r.end(d); }); }).listen(0), url = `http://127.0.0.1:${srv.address().port}/`;
  const br = await chromium.launch(), errs = [];
  const open = async (o = {}) => { const p = await (await br.newContext({ viewport: { width: +process.env.W || 390, height: +process.env.H || 844 }, deviceScaleFactor: +process.env.D || 1, ...o })).newPage(); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/fonts\.g|ERR_/.test(m.text()) && errs.push(m.text())); p.on('response', r => r.status() === 404 && errs.push('404 ' + r.url())); await p.goto(url); await p.waitForFunction('window.READY'); return p; };
  if (mode === 'sim') {
    const run = async i => { const p = await open(); const r = await p.evaluate(async i => {
      V.speed = 60; const mc = new MessageChannel(), q = []; mc.port1.onmessage = () => q.shift()(); const macro = () => new Promise(r => { q.push(r); mc.port2.postMessage(0); }); const sl = async () => { for (let i = 0; i < 6; i++) { step(45); await macro(); } }; picks = shuffle([...HID]).slice(0, 3); window.RESULT = null; newRun(); let turns = 0; const log = []; const t0 = Date.now();
      while (!window.RESULT && Date.now() - t0 < 50000) { await sl();
        const sh = $('#sheet'); if (sh.classList.contains('on')) { const c = sh.querySelectorAll('.three .card'), r = sh.querySelector('.rc'), b = sh.querySelectorAll('.btn'); if (r) r.click(); else if (c.length) { if (S.deck.length < 22) { c[0].click(); c[0].click(); } else b[0].click(); } else if (sh.querySelector('.scr')) { const k = sh.querySelectorAll('.card')[Math.random() * 6 | 0]; k.click(); k.click(); } else if (b.length === 2) b[S.hp < S.max * .6 ? 0 : 1].click(); continue; }
        if (!B) { if (document.body.dataset.scr === 'map') { log.push(S.hp); $('#mGo').click(); } continue; } if (B.busy) continue;
        if (B.ult >= 100) { castUlt(pick(S.party)); continue; }
        const inc = alive().reduce((s, f) => { const [k, v, n = 1] = f.mv[f.mi % f.mv.length]; return s + (f.frozen || (k !== 'atk' && k !== 'big') ? 0 : foeAtk(f, v) * n); }, 0) - B.blk; B.tg = alive().sort((a, b) => a.hp - b.hp)[0];
        const sc = c => { const d = stat(c); if (d.c > B.en) return -1; let s = (d.eqBlk ? B.blk : (d.dmg || 0) * d.hits) * (d.all ? alive().length * .8 : 1) + (d.burn || 0) + (d.mark || 0) * 3 + (d.pow || 0) * 5 + (d.draw || 0) * 4 + (d.en || 0) * 8 + (d.weak || 0) * 2; s += Math.min(d.blk || 0, Math.max(0, inc)) * 1.15 + Math.min(d.heal || 0, S.max - S.hp); if (!B.acted.has(d.h)) s += 2; return s / Math.max(.6, d.c); };
        const best = [...B.hand].sort((a, b) => sc(b) - sc(a))[0]; if (best && sc(best) > 0) playCard(best); else { turns++; endTurn(); } }
      return { r: window.RESULT || 'timeout', at: S.zone + 1 + '-' + (S.node + 1), hp: S.hp, turns, deck: S.deck.length, party: S.party.join(), log: log.join(' ') }; }, i); await p.context().close(); return r; };
    const N = +arg || 6, out = []; for (let i = 0; i < N; i += 4) out.push(...await Promise.all(Array.from({ length: Math.min(4, N - i) }, (_, k) => run(i + k)))); out.forEach(o => console.log(JSON.stringify(o))); console.log('wins', out.filter(o => o.r === 'win').length, '/', N);
  } else {
    fs.mkdirSync(arg, { recursive: true }); const p = await open(); const snap = n => p.screenshot({ path: `${arg}/${n}.png` });
    await snap('0-title'); await p.click('#bNew'); await snap('1-pick'); await p.click('#pGo'); await p.waitForTimeout(500); await snap('2-map'); await p.click('#mGo'); await p.waitForFunction('B&&!B.busy'); await p.waitForTimeout(600); await snap('3-battle');
    await p.locator('#hand .card').nth(2).click({ position: { x: 14, y: 80 } }); await p.waitForTimeout(300); await snap('4-select'); const cardN = await p.evaluate('B.hand.length'); await p.locator('.fh button').first().click({ force: true }); await p.waitForTimeout(150); if (await p.evaluate('B.hand.length') >= cardN) errs.push('tap foe did not play the card');
    // effects: slow time, grab frames from the canvas
    const grab = (js, n, step) => p.evaluate(async ([js, n, step]) => { const fr = [], c = document.createElement('canvas'); c.width = 195 * n; c.height = 258; const x = c.getContext('2d'); V.speed = 1; let done; eval(js).then(() => done = 1); for (let i = 0; i < n; i++) { const t = V.t; while (V.t < t + step) await new Promise(requestAnimationFrame); x.drawImage(cv, 0, 0, cv.width, cv.height, i * 195, 0, 195, 258); } while (!done) await new Promise(requestAnimationFrame); return c.toDataURL().split(',')[1]; }, [js, n, step]);
    const reset = (pa, z, bo) => p.evaluate(async ([pa, z, bo]) => { B = null; closeSheet(); S = { party: pa, zone: z, node: bo ? 3 : 1, hp: 999, max: 999, deck: [], relics: [], won: 9 }; for (const id in CARD) if (pa.includes(CARD[id].h)) S.deck.push({ id }); V.speed = 8; startBattle(); while (!B || B.busy) await new Promise(r => setTimeout(r, 30)); B.foes.forEach(f => f.hp = f.max = 9999); V.speed = 1; }, [pa, z, bo]);
    const hs = ['striker', 'vanguard', 'archer', 'frost', 'cleric', 'scythe'];
    for (const h of hs) { if (only && only !== h) continue; await reset([h, ...hs.filter(x => x !== h).slice(0, 2)], hs.indexOf(h) % 5, false); const ids = await p.evaluate(h => Object.keys(CARD).filter(i => CARD[i].h === h), h);
      for (const id of ids) fs.writeFileSync(`${arg}/c-${h}-${id}.png`, Buffer.from(await grab(`(()=>{B.busy=false;B.en=9;B.blk=20;const c={id:'${id}'};B.hand.push(c);return playCard(c)})()`, 5, 165), 'base64'));
      fs.writeFileSync(`${arg}/u-${h}.png`, Buffer.from(await grab(`(()=>{B.busy=false;B.ult=100;return castUlt('${h}')})()`, 12, 260), 'base64')); }
    if (!only || only === 'boss') for (let z = 0; z < 5; z++) { await reset(['striker', 'vanguard', 'archer'], z, true); fs.writeFileSync(`${arg}/b-${z}.png`, Buffer.from(await grab(`(()=>{const f=B.foes[0];B.busy=true;f.mi=f.mv.findIndex(m=>m[0]==='big');return foeAct(f)})()`, 9, 210), 'base64')); }
  }
  console.log('errors', errs.length, [...new Set(errs)].slice(0, 8)); await br.close(); srv.close();
})();
