// Lv8 / role / skill-path test for web/depths. usage: node tools/path_test.js <battles>
const { chromium } = require('playwright');
const N = +(process.argv[2] || 40);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => {
    try { localStorage.setItem('bd_tutOff', '1'); localStorage.removeItem('baraDepths1'); } catch (e) {}
    const stub = { finished: Promise.resolve(), cancel() {}, set onfinish(f) {} };
    Element.prototype.animate = () => stub;
  });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../web/depths/index.html'));
  const out = await p.evaluate(async (N) => {
    const ids = ['ben', 'tiger', 'jay', 'dave', 'ming', 'singh'], res = { bad: [], seen: {}, battles: {} };
    newGame(); S.roster = ids.map(id => mkHero(BYID[id]));
    const H = id => S.roster.find(h => h.id === id);
    S.roster.forEach(a => S.roster.forEach(o => { if (a !== o) a.bond[o.uid] = 10; }));
    // 1) level table and stat growth
    if (XP_LV.length !== 9 || lvOf(90) !== 8 || lvOf(89) !== 7) res.bad.push('XP_LV');
    const h0 = H('ben'); const hp = []; for (let l = 0; l <= 8; l++) { h0.lvl = l; hp.push(hStats(h0).hpMax); }
    if (hp.some((v, i) => i && v < hp[i - 1])) res.bad.push('hp not monotonic ' + hp);
    res.hp = hp.join(',');
    // old save catch-up: xp 90 but lvl 4 -> norm fixes it
    { const h = S.roster[0]; h.xp = 90; h.lvl = 4; norm(S); if (h.lvl !== 8) res.bad.push('norm did not catch up lvl ' + h.lvl); h.xp = 0; h.lvl = 0; }
    // 2) paths: every tier changes either the kit or has flags; tiers unlock at 3/5/8
    for (const id of ids) for (const k of ['a', 'b']) {
      const h = H(id); h.path = k; const base = JSON.stringify(baseKit(h));
      const counts = [];
      for (const lv of [2, 3, 5, 8]) { h.lvl = lv; counts.push(pathTier(h)); }
      if (counts.join() !== '0,1,2,3') res.bad.push(`${id}${k} tiers ${counts}`);
      h.lvl = 8; const final = JSON.stringify(kit(h));
      const P = PATHS[id][k];
      if (P.t.some(t => !t.k && !t.f)) res.bad.push(`${id}${k} empty tier`);
      if (P.t.some(t => t.k) && final === base) res.bad.push(`${id}${k} kit unchanged`);
      h.lvl = 2; if (JSON.stringify(kit(h)) !== base) res.bad.push(`${id}${k} kit changed below Lv3`);
    }
    // spot checks on patched skills
    { const g = H('ben'); g.lvl = 8; g.path = 'b'; if (kit(g)[2].cd !== 0 || kit(g)[1].selfProt !== .2 || pathFlag(g, 'counter') !== .5) res.bad.push('ben b'); g.path = 'a'; if (kit(g)[3].bleed[1] !== 3 || kit(g)[3].tgt.length !== 3) res.bad.push('ben a');
      const m = H('ming'); m.lvl = 8; m.path = 'b'; const ks = kit(m)[2]; if (ks.tgt !== 'allies' || ks.cd !== 2) res.bad.push('ming b ' + JSON.stringify(ks)); m.path = 'a'; if (kit(m)[1].fadeSelf !== 0 || !kit(m)[0].hit2) res.bad.push('ming a');
      const j = H('jay'); j.lvl = 8; j.path = 'a'; if (kit(j)[1].tgt.length !== 3 || !kit(j)[1].bleed) res.bad.push('jay a');
      const sg = H('singh'); sg.lvl = 8; sg.path = 'b'; if (!kit(sg)[1].aoe || kit(sg)[1].cd !== 2) res.bad.push('singh b'); }
    // 3) auto battles at Lv8 with random paths; collect which floaters appear
    const fl0 = floater; floater = function (u, txt, ...r) { res.seen[txt] = (res.seen[txt] || 0) + 1; return fl0.call(this, u, txt, ...r); };
    window.SPEED = 0;
    window.AUTO = async u => {
      const opts = u.sk.filter(s => !(u.cd && u.cd[s.n] > 0) && validTargets(u, s).length);
      const sk = opts.length ? pick(opts) : null; if (!sk) return;
      await useSkill(u, sk, pick(validTargets(u, sk)));
    };
    const mkRun = party => { RUN = { area: 'forge', len: 'short', afx: artFxTable(), party: party.map(h => h.uid), items: {}, light: 80, gold: 0, steps: 0, lost: [], battles: 0, safe: true, freedHunks: [], xp: 0 }; };
    for (let g = 0; g < N; g++) {
      S.roster.forEach(h => { h.lvl = 8; h.path = pick(['a', 'b']); h.fade = R(0, 60); });
      const party = ids.slice().sort(() => Math.random() - .5).slice(0, 4).map(H);
      party.forEach(h => { h.hp = hStats(h).hpMax; h.dd = false; h.cloth = h.clothMax; });
      mkRun(party);
      const r = await Promise.race([battle(false), new Promise(r => setTimeout(() => r('timeout'), 30000))]);
      res.battles[r] = (res.battles[r] || 0) + 1; if (r === 'timeout') break;
      if (S.dead.length) S.dead.length = 0;
    }
    return res;
  }, N);
  console.log('hp Lv0-8:', out.hp, '| battles:', JSON.stringify(out.battles), '| problems:', out.bad.length, '| page errors:', errs.length);
  const want = ['ดูแลใจ', 'สวนกลับ', 'จังหวะดี', 'เลือดขึ้นหน้า', 'ฮึกเหิม', 'กันดาเมจ', 'ติดเป้า'];
  console.log('triggers seen:', want.map(w => w + '=' + (out.seen[w] || 0)).join(' '));
  out.bad.forEach(x => console.log('  BAD', x)); errs.slice(0, 10).forEach(x => console.log('  ERR', x));
  await b.close(); process.exit(out.bad.length || errs.length ? 1 : 0);
})();
