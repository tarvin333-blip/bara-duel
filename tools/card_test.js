// Card system test for web/depths.  usage: node tools/card_test.js --unit | --sim <battles>
const { chromium } = require('playwright');
const SIM = process.argv.includes('--sim'), N = +(process.argv[process.argv.indexOf('--sim') + 1] || 10);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => { try { localStorage.setItem('bd_tutOff', '1'); localStorage.removeItem('baraDepths1'); } catch (e) {} const stub = { finished: Promise.resolve(), cancel() {}, set onfinish(f) {} }; Element.prototype.animate = () => stub; });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../web/depths/index.html'));
  if (SIM) {   // auto battles through the card round loop
    const out = await p.evaluate(async (N) => {
      const ids = ['ben', 'tiger', 'jay', 'dave', 'ming', 'singh'], res = { r: [], rounds: [], plays: 0, sp: [] };
      newGame(); S.cards = true; S.roster = ids.map(id => mkHero(BYID[id]));
      window.SPEED = 0; window.AUTO = true; window.CTR_AT = 0; res.ctr = 0;
      const orig = playCard; let plays = 0; playCard = async (c, t) => { plays++; return orig(c, t); };
      for (let g = 0; g < N; g++) {
        const party = ids.slice().sort(() => Math.random() - .5).slice(0, 3).map(id => S.roster.find(h => h.id === id));
        party.forEach(h => { h.hp = hStats(h).hpMax; h.dd = false; h.cloth = h.clothMax; h.fade = 0; });
        RUN = { area: 'prison', len: 'short', afx: artFxTable(), party: party.map(h => h.uid), items: {}, light: 100, gold: 0, steps: 0, lost: [], battles: 0, safe: true, freedHunks: [], xp: 0 };
        const r = await Promise.race([battle(false), new Promise(r => setTimeout(() => r('timeout'), 30000))]);
        res.ctr += (B.ctrUsed || 0); res.chain = Math.max(res.chain || 0, B.chainMax || 0); res.r.push(r); if (r === 'timeout') { res.stuck = { round: B.round, sp: B.cs.sp, hand: B.cs.hand.map(c => c.n + '/' + cardWhy(c)), h: alive('h').map(h => h.name + ' ' + h.hp + (h.stunR ? ' stun' : '')), e: alive('e').map(e => e.name + ' ' + e.hp) }; break; } res.rounds.push(B.round); res.sp.push(B.cs.sp);
        if (S.dead.length) S.dead.length = 0;
      }
      res.plays = plays; return res;
    }, N);
    const t = {}; out.r.forEach(x => t[x] = (t[x] || 0) + 1);
    console.log('card battles:', JSON.stringify(t), '| avg rounds:', (out.rounds.reduce((a, b) => a + b, 0) / Math.max(1, out.rounds.length)).toFixed(1), '| cards played:', out.plays, '| counters used:', out.ctr, '| best chain:', out.chain, '| page errors:', errs.length);
    if (out.stuck) console.log('  STUCK', JSON.stringify(out.stuck));
    errs.slice(0, 10).forEach(x => console.log('  ERR', x));
    await b.close(); process.exit(errs.length || t.timeout || out.ctr < 1 || out.rounds.some(r => r < 1) ? 1 : 0);
  }
  const out = await p.evaluate(() => {
    const ids = ['ben', 'tiger', 'jay', 'dave', 'ming', 'singh'], bad = [], info = {};
    newGame(); S.roster = ids.map(id => mkHero(BYID[id]));
    if (!S.deck || !Array.isArray(S.deck.sup) || !S.coll) bad.push('save fields missing');
    // hero cards
    for (const h of S.roster) {
      const cs = heroCards(h); info[h.id] = cs.length;
      if (cs.length < 6 || cs.length > 8) bad.push(`${h.id}: ${cs.length} cards`);
      if (!cs.some(c => c.counter)) bad.push(`${h.id}: no counter card`);
      const ids2 = new Set(cs.map(c => c.cid)); if (ids2.size !== cs.length) bad.push(`${h.id}: duplicate cid`);
      for (const c of cs) {
        if (!(c.cost >= 0 && c.cost <= 3)) bad.push(`${h.id}/${c.n}: cost ${c.cost}`);
        if (!STANCE[c.stance]) bad.push(`${h.id}/${c.n}: stance ${c.stance}`);
        if (!c.sk || !c.sk.n) bad.push(`${h.id}: card without skill`);
      }
    }
    // every card has legal targets in a normal fight (hero in the first rank its `use` allows)
    RUN = { area: 'prison', len: 'short', afx: artFxTable(), party: S.roster.slice(0, 3).map(h => h.uid), items: {}, light: 100, gold: 0, steps: 0, lost: [], battles: 0, safe: true, freedHunks: [], xp: 0 };
    const area = AREAS.find(a => a.id === RUN.area);
    for (const h of S.roster) {
      const foes = enemyGroup(area, false);
      B = { units: [mkHU(h), mkHU(S.roster[(S.roster.indexOf(h) + 1) % 6]), ...foes], round: 1, over: false };
      const u = B.units[0];
      for (const c of heroCards(h)) { if (c.sk.tgt === 'ally' || c.sk.tgt === 'allies' || c.sk.tgt === 'self') { if (!validTargets(u, c.sk).length) bad.push(`${h.id}/${c.n}: no ally target`); } else { const r = validTargets(u, c.sk); if (!Array.isArray(r)) bad.push(`${h.id}/${c.n}: validTargets not array`); } }
    }
    // support cards
    for (const id of Object.keys(SUPDEF)) {
      const c = supCard(id, 0); if (!c) { bad.push('sup ' + id); continue; }
      if (!RAR.includes(c.rar)) bad.push(id + ' rarity'); if (!STANCE[c.stance]) bad.push(id + ' stance');
      const foes = enemyGroup(area, false); B = { units: [mkHU(S.roster[0]), ...foes], round: 1, over: false };
      if (!validTargets(B.units[0], c.sk).length) bad.push(`sup ${id}: no targets`);
    }
    // deck + draw
    S.coll = { wchain_A: 2, wsumo_C: 1 }; S.deck = { sup: ['wchain_A', 'wchain_A', 'wchain_A', 'wsumo_C', 'nope'] };
    const dk = partyDeck(); const sups = dk.filter(c => c.type === 'sup').length;
    if (sups !== 3) bad.push('deck support count ' + sups + ' (wanted 3: owned copies only)');
    const cs = mkCardState(dk); let r = drawCards(cs, 5); if (cs.hand.length !== 5) bad.push('draw 5');
    r = drawCards(cs, 5); if (cs.hand.length !== 7 || r.burnt.length !== 3) bad.push(`hand cap: hand ${cs.hand.length}, burnt ${r.burnt.length}`);
    cs.disc = cs.pile; cs.pile = []; drawCards(cs, 1); if (!cs.pile.length && !cs.disc.length) bad.push('reshuffle');
    return { bad, info, deck: dk.length };
  });
  console.log('cards per hero:', JSON.stringify(out.info), '| deck size:', out.deck, '| problems:', out.bad.length, '| page errors:', errs.length);
  out.bad.slice(0, 30).forEach(x => console.log('  BAD', x)); errs.slice(0, 10).forEach(x => console.log('  ERR', x));
  await b.close(); process.exit(out.bad.length || errs.length ? 1 : 0);
})();
