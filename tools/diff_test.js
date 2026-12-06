// Difficulty test for level-scaled enemies in web/depths: random-AI auto battles per area and party level.
// usage: node tools/diff_test.js <battles per cell>
const { chromium } = require('playwright');
const N = +(process.argv[2] || 20);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 420 } });
  await p.addInitScript(() => {
    try { localStorage.setItem('bd_tutOff', '1'); localStorage.removeItem('baraDepths1'); } catch (e) {}
    const stub = { finished: Promise.resolve(), cancel() {}, set onfinish(f) {} };
    Element.prototype.animate = () => stub;
  });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../web/depths/index.html'));
  const out = await p.evaluate(async (N) => {
    const ids = ['ben', 'tiger', 'jay', 'dave', 'ming', 'singh'], res = { rows: [], bad: [] };
    newGame(); S.roster = ids.map(id => mkHero(BYID[id])); S.tailor = 0;
    const H = id => S.roster.find(h => h.id === id);
    window.SPEED = 0; window.AUTOASK = () => 0;
    window.AUTO = async u => { const opts = u.sk.filter(s => !(u.cd && u.cd[s.n] > 0) && validTargets(u, s).length); const sk = opts.length ? pick(opts) : null; if (!sk) return; await useSkill(u, sk, pick(validTargets(u, sk))); };
    // unit checks
    { const a1 = AREAS[0], a4 = AREAS[3], hs8 = [{ lvl: 8 }, { lvl: 8 }, { lvl: 8 }], hs1 = [{ lvl: 1 }];
      if (areaSp(a1, hs8) !== 3.5 || areaSp(a4, hs8) !== .5 || areaSp(a1, hs1) !== 0 || areaSp(a4, hs1) !== 0) res.bad.push('areaSp');
      if (threatOf(a1, hs1) !== 1 || threatOf(a4, hs8) < 4 || threatOf(a1, hs8) !== 5) res.bad.push('threat ' + [threatOf(a1, hs1), threatOf(a4, hs8), threatOf(a1, hs8)]); }
    for (const [ai, area] of AREAS.entries()) for (const boss of [false, true]) for (const pl of [areaExp(area), 8]) {
      if (pl === 8 && areaExp(area) === 8) continue;
      let win = 0, rounds = 0, caps = 0, g = 0, xp = 0, n = 0, sp = 0;
      for (let k = 0; k < N; k++) {
        S.roster.forEach(h => { h.lvl = Math.min(8, pl); h.path = pick(['a', 'b']); h.fade = 0; h.sku = {}; });
        const party = ids.slice().sort(() => Math.random() - .5).slice(0, 3).map(H);
        party.forEach(h => { h.hp = hStats(h).hpMax; h.dd = false; h.cloth = h.clothMax; });
        RUN = { area: area.id, len: 'short', afx: artFxTable(), party: party.map(h => h.uid), items: {}, light: 100, gold: 0, steps: 0, lost: [], battles: 0, safe: true, freedHunks: [], xp: 0, sp: areaSp(area, party) };
        sp = RUN.sp; const foes = enemyGroup(area, boss); RUN.foes = foes; caps += foes.filter(f => f.captain).length;
        const r = await Promise.race([battle(boss), new Promise(r => setTimeout(() => r('timeout'), 30000))]);
        if (r === 'timeout') { res.bad.push('timeout'); break; }
        if (r === 'win') { win++; await Promise.race([afterBattle(boss), new Promise(r => setTimeout(r, 3000))]); } rounds += B.round; n++;
        g += RUN.gold; xp += RUN.xp; if (S.dead.length) S.dead.length = 0;
      }
      res.rows.push({ area: area.id, boss, partyLv: pl, sp, win: Math.round(win / n * 100), rounds: +(rounds / n).toFixed(1), captains: +(caps / n).toFixed(2), gold: Math.round(g / n), xp: +(xp / n).toFixed(1) });
    }
    return res;
  }, N);
  console.log('area      boss  partyLv  sp   win%  rounds  captains  gold  xp');
  out.rows.forEach(r => console.log(r.area.padEnd(9), String(r.boss).padEnd(5), String(r.partyLv).padEnd(8), String(r.sp).padEnd(4), String(r.win).padEnd(5), String(r.rounds).padEnd(7), String(r.captains).padEnd(9), String(r.gold).padEnd(5), r.xp));
  console.log('problems:', out.bad.length, '| page errors:', errs.length); out.bad.forEach(x => console.log('  BAD', x)); errs.slice(0, 8).forEach(x => console.log('  ERR', x));
  await b.close(); process.exit(out.bad.length || errs.length ? 1 : 0);
})();
