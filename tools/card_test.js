// Card system test for web/depths.  usage: node tools/card_test.js --unit
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => { try { localStorage.setItem('bd_tutOff', '1'); localStorage.removeItem('baraDepths1'); } catch (e) {} const stub = { finished: Promise.resolve(), cancel() {}, set onfinish(f) {} }; Element.prototype.animate = () => stub; });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname, '../web/depths/index.html'));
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
