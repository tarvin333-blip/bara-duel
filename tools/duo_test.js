// Duo-perk test for web/depths: checks all 15 pairs resolve at every ♥ level, then plays auto battles with bonded parties and reports page errors.
// usage: node tools/duo_test.js <battles>
const { chromium } = require('playwright');
const N = +(process.argv[2] || 20);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 412, height: 880 } });
  await p.addInitScript(() => {
    try { localStorage.setItem('bd_tutOff', '1'); localStorage.removeItem('baraDepths1'); } catch (e) {}
    const stub = { finished: Promise.resolve(), cancel() {}, set onfinish(f) {} };
    Element.prototype.animate = () => stub;
  });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../web/depths/index.html'));
  const out = await p.evaluate(async (N) => {
    const ids = ['ben', 'tiger', 'jay', 'dave', 'ming', 'singh'], res = { pairs: [], battles: [], bad: [] };
    newGame(); S.roster = ids.map(id => mkHero(BYID[id]));
    const H = id => S.roster.find(h => h.id === id);
    S.roster.forEach(a => S.roster.forEach(o => { if (a !== o) a.bond[o.uid] = 10; }));
    const mkRun = party => { RUN = { area: 'prison', len: 'short', afx: artFxTable(), party: party.map(h => h.uid), items: {}, light: 100, gold: 0, steps: 0, lost: [], battles: 0, safe: true, freedHunks: [], xp: 0 }; };
    // 1) every pair, every level: each declared perk key must give a non-zero value for its owner
    for (const key of Object.keys(DUO)) {
      const [x, y] = key.split('|'), e = DUO[key];
      for (const lv of [1, 2, 3]) {
        const val = lv === 1 ? 3 : lv === 2 ? 6 : 10; H(x).bond[H(y).uid] = val; H(y).bond[H(x).uid] = val;
        mkRun([H(x), H(y)]); B = { units: [mkHU(H(x)), mkHU(H(y))], combo: 0, round: 1 };
        const [ux, uy] = B.units;
        for (const [owner, fx] of Object.entries(e.fx)) for (const k of Object.keys(fx)) {
          let v;
          if (owner === 'team') v = duoTeam(k);
          else { const u = owner === 'any' ? ux : owner === x ? ux : uy; v = duoV(u, k, k === 'healIn' || k === 'healPlus' ? (() => true) : undefined); }
          if (!(v > 0)) res.bad.push(`${key} lv${lv} ${owner}.${k}=${v}`);
          if (owner !== 'team' && v !== fx[k][lv - 1] * (owner === 'any' ? 1 : 1)) res.bad.push(`${key} lv${lv} ${owner}.${k} expected ${fx[k][lv - 1]} got ${v}`);
        }
      }
      H(x).bond[H(y).uid] = 10; H(y).bond[H(x).uid] = 10;
      res.pairs.push(key);
    }
    // non-adjacent heroes must get nothing
    mkRun([H('ben'), H('jay'), H('tiger')]); B = { units: ['ben', 'jay', 'tiger'].map(id => mkHU(H(id))), combo: 0, round: 1 };
    if (duoV(B.units[0], 'critStun')) res.bad.push('non-adjacent pair got a perk');
    // 2) auto battles with random bonded parties
    window.SPEED = 0;
    window.AUTO = async u => {
      const opts = u.sk.filter(s => !(u.cd && u.cd[s.n] > 0) && validTargets(u, s).length);
      const sk = opts.length ? pick(opts) : null; if (!sk) return;
      await useSkill(u, sk, pick(validTargets(u, sk)));
    };
    for (let g = 0; g < N; g++) {
      const party = ids.slice().sort(() => Math.random() - .5).slice(0, 4).map(H);
      party.forEach(h => { h.hp = hStats(h).hpMax; h.dd = false; h.cloth = h.clothMax; h.fade = 0; });
      mkRun(party); const g0 = RUN.gold;
      const r = await Promise.race([battle(false), new Promise(r => setTimeout(() => r('timeout'), 30000))]);
      res.battles.push(r); if (r === 'timeout') break;
      if (S.dead.length) S.dead.length = 0;
    }
    return res;
  }, N);
  const tally = {}; out.battles.forEach(r => tally[r] = (tally[r] || 0) + 1);
  console.log('pairs checked:', out.pairs.length, '| battles:', JSON.stringify(tally), '| perk problems:', out.bad.length, '| page errors:', errs.length);
  out.bad.slice(0, 20).forEach(x => console.log('  BAD', x)); errs.slice(0, 10).forEach(x => console.log('  ERR', x));
  await b.close(); process.exit(out.bad.length || errs.length ? 1 : 0);
})();
