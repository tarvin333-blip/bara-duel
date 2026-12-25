const $ = s => document.querySelector(s), app = $('#app');
let S = null, B = null, picks = ['striker', 'vanguard', 'archer'];
const scr = n => { document.body.dataset.scr = n; if (n === 'battle') requestAnimationFrame(fit); };
const save = () => { try { localStorage.antlerRun = JSON.stringify(S); } catch {} };
const has = r => S.relics.includes(r);
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---- cards ----
const up = v => Math.ceil(v * 1.4);
function stat(c) { // numbers of a deck card, upgraded or not
  const d = Object.assign({ hits: 1 }, CARD[c.id]); if (!c.up) return d;
  for (const k of ['dmg', 'blk', 'heal']) if (d[k]) d[k] = up(d[k]);
  if (d.eqBlk) d.dmg = 6; for (const k of ['burn', 'mark', 'pow', 'draw', 'en']) if (d[k] && !d.dmg && !d.blk) d[k]++; return d;
}
const mult = (v, t) => Math.floor((v + (B ? B.pow : 0)) * (B && B.weak ? .75 : 1) * (t && t.mark ? 1.5 : 1));
function cardText(d) {
  const t = [], w = d.all ? 'ทุกตัว ' : '';
  if (d.eqBlk) t.push(`โจมตี ${w}<b>เท่าเกราะ${d.dmg ? ' +' + d.dmg : ''}</b>`); else if (d.dmg) t.push(`โจมตี${w} <b>${B ? mult(d.dmg) : d.dmg}${d.hits > 1 ? ' × ' + d.hits : ''}</b>`);
  if (d.exec) t.push('เลือดต่ำกว่าครึ่ง แรง ×2'); if (d.blk) t.push(`เกราะ <b>${d.blk}</b>`); if (d.heal) t.push(`ฟื้น <b>${d.heal}</b>`);
  if (d.burn) t.push(`เผาไหม้ <b>${d.burn}</b>`); if (d.chill) t.push(`หนาว <b>${d.chill}</b>`); if (d.mark) t.push(`เครื่องหมาย <b>${d.mark}</b>`); if (d.weak) t.push(`อ่อนแรง <b>${d.weak}</b>`);
  if (d.pow) t.push(`พลัง <b>+${d.pow}</b> ทั้งไฟต์`); if (d.draw) t.push(`จั่ว <b>${d.draw}</b>`); if (d.en) t.push(`พลังงาน <b>+${d.en}</b>`); if (d.ex) t.push('ใช้ครั้งเดียว');
  return t.length > 3 ? t.join(' · ') : t.join('<br>');
}
// the same rules as icons + numbers, for the face of the card
function cardIcons(d) {
  const e = (k, v, x = '') => `<span class="ef">${pi(k)}${v}${x}</span>`, t = [], D = 'sword';
  if (d.eqBlk) t.push(e(D, '=', pi('shield') + (d.dmg ? '+' + d.dmg : ''))); else if (d.dmg) t.push(e(D, B ? mult(d.dmg) : d.dmg, d.hits > 1 ? `<small>×${d.hits}</small>` : ''));
  if (d.exec) t.push(e('skull', '×2')); if (d.blk) t.push(e('shield', d.blk)); if (d.heal) t.push(e('heart', d.heal)); for (const k of ['burn', 'chill', 'mark', 'weak']) if (d[k]) t.push(e(k, d[k])); if (d.pow) t.push(e('pow', '+' + d.pow)); if (d.draw) t.push(e('draw', d.draw)); if (d.en) t.push(e('en', '+' + d.en));
  return t.join('');
}
const setH = (e, h) => { if (e._h !== h) { e._h = h; e.innerHTML = h; } };
const jolt = (e, c) => { if (V.speed > 20) return; e.classList.remove(c); void e.offsetWidth; e.classList.add(c); };
function cardEl(c) {
  const d = stat(c), h = HERO[d.h], e = document.createElement('div'); e.className = 'card' + (c.up ? ' up' : ''); e.style.cssText = `--f:url(a/ui/slot-${h.frame}.png);--c:${h.c}`;
  e.innerHTML = `<div class="art" style="background-image:url(a/card/${d.h}-${d.p}.webp)"></div><div class="nm">${d.n}${c.up ? '+' : ''}</div><div class="cost">${d.c}</div>${d.ex ? '<div class="ex">1 ครั้ง</div>' : d.all ? '<div class="ex al">ทุกตัว</div>' : ''}<div class="tx"></div><div class="fr"></div>`; setH(e.querySelector('.tx'), cardIcons(d)); return e;
}

// ---- run flow ----
function newRun() {
  S = { party: [...picks], zone: 0, node: 0, hp: 75, max: 75, deck: [], relics: [], won: 0 };
  for (const id in CARD) if (S.party.includes(CARD[id].h)) for (let i = 0; i < (CARD[id].start || 0); i++) S.deck.push({ id });
  save(); showMap();
}
function showMap() {
  B = null; const z = ZONE[S.zone], b = BOSS[z.boss], isB = NODE[S.node] === 'boss'; music('m-camp'); scr('map');
  const L = { fight: ['duel', 'ต่อสู้'], camp: ['cabin', 'พักแรม'], boss: ['trophy', 'บอส'] }, m = $('#map'); m.className = isB ? 'isboss' : '';
  m.innerHTML = `<img class="mbg" src="a/bg/${isB ? z.bbg : z.bg}.webp" alt=""><img class="mboss" src="a/boss/${z.boss}.webp" alt=""><div class="shade"></div><div class="mx"><div><p>ดินแดนที่ ${S.zone + 1} จาก 5</p><h2>${z.n}</h2><p>${isB ? b.n + ' ขวางทางอยู่' : 'เจ้าถิ่น: ' + b.n}</p></div>
  <div class="path">${NODE.map((n, i) => `<div class="${i < S.node ? 'done' : i === S.node ? 'now' : ''}"><img src="a/ui/i-${L[n][0]}.webp" alt="">${L[n][1]}</div>`).join('')}</div>
  <div class="stat"><span><img src="a/ui/i-heart.webp" alt=""> ${S.hp}/${S.max}</span><span><img src="a/ui/i-bag.webp" alt=""> ${S.deck.length} ใบ</span><div class="rel">${S.relics.map(r => `<img src="a/relic/${r}.webp" title="${RELIC[r][0]}: ${RELIC[r][1]}" alt="${RELIC[r][0]}">`).join('')}</div></div>
  <div class="row"><button class="btn frost" id="mDeck">ดูเด็ค</button><button class="btn gold" id="mGo">${NODE[S.node] === 'camp' ? 'ก่อกองไฟ' : isB ? 'ท้าบอส' : 'ลุย'}</button></div></div>`;
  $('#mDeck').onclick = () => showDeck(); $('#mGo').onclick = () => { sfx('click'); NODE[S.node] === 'camp' ? camp() : startBattle(); };
}
function next() { S.node++; if (S.node >= NODE.length) { S.node = 0; S.zone++; } save(); showMap(); }
const sheet = h => { const s = $('#sheet'); s.innerHTML = h; s.classList.add('on'); return s; }, closeSheet = () => $('#sheet').classList.remove('on');
function showDeck(pickFn) {
  const s = sheet(`<h2>${pickFn ? 'เลือกการ์ดที่จะอัปเกรด' : 'เด็คของทีม'}</h2><div class="cards scr"></div><p class="desc">${pickFn ? 'แตะการ์ดเพื่อดูผลหลังอัปเกรด' : 'แตะการ์ดเพื่ออ่านคำอธิบาย'}</p><button class="btn">${pickFn ? 'ย้อนกลับ' : 'ปิด'}</button>`), box = s.querySelector('.cards');
  [...S.deck].sort((a, b) => a.id < b.id ? -1 : 1).forEach(c => { if (pickFn && c.up) return; const e = cardEl(c); e.onclick = () => { if (pickFn && e.classList.contains('pk')) return pickFn(c); box.querySelectorAll('.pk').forEach(x => { x.classList.remove('pk'); setH(x.querySelector('.tx'), cardIcons(stat(x._c))); }); e._c = c; e.classList.add('pk'); sfx('click', .3); const d = stat(pickFn ? { id: c.id, up: 1 } : c); setH(e.querySelector('.tx'), cardIcons(d)); s.querySelector('.desc').innerHTML = cardText(d).replace(/<br>/g, ' · ') + (pickFn ? '<br>แตะอีกครั้งเพื่ออัปเกรด' : ''); }; box.append(e); });
  s.querySelector(':scope>.btn').onclick = () => pickFn ? camp() : closeSheet();
}
function camp() {
  const heal = Math.round(S.max * .35) + (has('pastel-warm-cocoa') ? 15 : 0);
  const s = sheet(`<h2>พักแรมข้างกองไฟ</h2><div class="hero3 sleep">${S.party.map(h => `<img src="a/hero/${h}-defeated-asleep.webp" alt="">`).join('')}</div><p>เลือกได้อย่างเดียว เจ้าถิ่นรออยู่ข้างหน้า</p><button class="btn sage">นอนพัก ฟื้นเลือด ${heal}</button><button class="btn gold">ลับอาวุธ อัปเกรดการ์ด 1 ใบ</button>`), b = s.querySelectorAll('.btn');
  b[0].onclick = () => { sfx('heal'); S.hp = Math.min(S.max, S.hp + heal); closeSheet(); next(); };
  b[1].onclick = () => showDeck(c => { c.up = 1; sfx('crit-buff'); closeSheet(); next(); });
}
function rewardCards() {
  const pool = Object.keys(CARD).filter(id => S.party.includes(CARD[id].h) && (!CARD[id].start || Math.random() < .12)); const three = shuffle(pool).slice(0, 3).map(id => Math.random() < S.zone * .09 ? { id, up: 1 } : { id });
  return new Promise(res => {
    const s = sheet('<h2>เลือกการ์ดเข้าเด็ค</h2><div class="cards three"></div><p class="desc">แตะเพื่ออ่าน</p><button class="btn frost">ไม่เอา</button>'); let sel;
    three.forEach(c => { const e = cardEl(c); e.onclick = () => { if (sel === c) { sfx('gold'); S.deck.push(c); closeSheet(); return res(); } sel = c; sfx('click'); s.querySelectorAll('.pk').forEach(x => x.classList.remove('pk')); e.classList.add('pk'); s.querySelector('.desc').innerHTML = cardText(stat(c)).replace(/<br>/g, ' · ') + '<br>แตะอีกครั้งเพื่อรับ'; }; s.querySelector('.cards').append(e); });
    s.querySelector('.btn').onclick = () => { closeSheet(); res(); };
  });
}
function rewardRelic() {
  const three = shuffle(Object.keys(RELIC).filter(r => !has(r))).slice(0, 3); return new Promise(res => {
    const s = sheet('<h2>ของล้ำค่าจากเจ้าถิ่น</h2><p>เก็บไปได้ชิ้นเดียว</p>' + three.map(r => `<button class="rc"><img src="a/relic/${r}.webp" alt=""><span><b>${RELIC[r][0]}</b>${RELIC[r][1]}</span></button>`).join(''));
    s.querySelectorAll('.rc').forEach((b, i) => b.onclick = () => { const r = three[i]; S.relics.push(r); if (r === 'golden-bauble') { S.max += 15; S.hp += 15; } sfx('gold'); closeSheet(); res(); });
  });
}

// ---- battle set-up ----
const pt = a => ({ x: a.x + a.ox, y: a.y + a.oy - (a.boss ? 24 : 15) });
const alive = () => B.foes.filter(f => f.hp > 0);
function place() {
  const { w, h } = V, g = h - 22, hp = [[.15, -42], [.33, -21], [.16, 0]], fp = { 1: [[.72, -16]], 2: [[.6, -36], [.83, -4]], 3: [[.57, -44], [.84, -24], [.64, 0]] }[B.foes.length];
  B.heroes.forEach((a, i) => { a.x = w * hp[i][0]; a.y = g + hp[i][1]; }); B.foes.forEach((f, i) => { f.x = w * fp[i][0]; f.y = g + fp[i][1]; });
}
async function startBattle() {
  const z = ZONE[S.zone], boss = NODE[S.node] === 'boss'; let ids = [z.boss];
  if (!boss) { const n = S.node ? 3 : 2; ids = []; while (ids.length < n) { const m = pick(z.mon); if (ids.filter(x => x === m).length < 1 || ids.length >= z.mon.length) ids.push(m); } }
  ACT.length = SPR.length = PAR.length = NUM.length = LIT.length = RING.length = GLI.length = 0; V.imp = null; V.stop = 0; V.dim = V.dimTo = 0; V.zoom = V.zoomTo = 1;
  B = { foes: [], heroes: [], draw: shuffle(S.deck.map(c => ({ ...c }))), hand: [], disc: [], en: 0, blk: has('snow-crystal-shield') ? 10 : 0, pow: has('wolf-fang') ? 1 : 0, weak: 0, ult: has('jar-of-starlight') ? 40 : 0, turn: 0, acted: new Set(), busy: true, foeTurn: true, q: [], boss };
  B.heroes = S.party.map(id => mkActor({ kind: 'hero', id }));
  B.foes = ids.map((id, i) => { const d = boss ? BOSS[id] : MON[id], hp = Math.round(d.hp * (boss ? 1 + S.zone * .28 : z.hp * (ids.length > 2 ? .78 : 1))); return mkActor({ kind: 'mon', id, boss, n: d.n, el: d.el, mv: d.mv, mi: boss ? 0 : i % d.mv.length, hp, max: hp, blk: 0, pow: 0, burn: 0, chill: has('frost-shard') ? 1 : 0, mark: 0, weak: 0, hpShown: hp }); });
  B.tg = B.foes[0]; V.bg = 'bg/' + (boss ? z.bbg : z.bg); V.weather = z.wx; music(boss ? 'm-boss' : 'm-battle');
  $('#bWhere').textContent = `${z.n} · ${boss ? 'บอส' : 'ไฟต์ ' + (S.node + 1)}`; $('#hand').innerHTML = ''; $('#huds').innerHTML = '';
  scr('battle'); fit(); place(); sync(); const run = B;
  await Promise.all([V.bg, ...B.foes.map(f => 'mon/' + f.id), ...S.party.flatMap(h => [`hero/${h}-battle`, `hero/${h}-action`])].map(load));
  for (const a of B.heroes) { a.ox = -70; dash(a, 0, 0, 500); } await wait(150);
  if (boss) { zoomAt(B.foes[0].x, B.foes[0].y - 24, 1.7); sfx('enrage'); play(B.foes[0], 'wind'); shake(4); const f = B.foes[0]; ring(f.x, f.y - 20, 90, '#ff5a6a', 900, 6); puffs(40, f.x, f.y, ['#ff5a6a', '#ffd27a'], { v: 120, up: 1 }); banner(f.n, BOSS[f.id].say); await wait(1300); f.anim = 'idle'; zoomAt(f.x, f.y - 24, 1); } else { sfx('fight'); banner('เริ่มต่อสู้'); await wait(700); }
  if (B === run) startTurn();
}
function banner(t, sub = '') { const b = $('#banner'); if (V.speed > 20) return; b.innerHTML = t + (sub ? `<small>${sub}</small>` : ''); b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); }

// ---- HUD ----
const chips = o => ['burn', 'chill', 'mark', 'weak', 'pow'].filter(k => o[k] > 0).map(k => `<b>${pi(k)}${o[k]}</b>`).join('');
const foeAtk = (f, v) => Math.max(1, Math.round((v * ZONE[S.zone].at * (f.boss && S.zone ? .92 : 1) + f.pow) * (f.weak ? .75 : 1)));
function intent(f) {
  if (f.frozen) return ['fz', pi('chill') + 'แข็ง']; const [k, v, n] = f.mv[f.mi % f.mv.length];
  return k === 'atk' ? ['', pi('sword') + foeAtk(f, v) + (n ? '×' + n : '')] : k === 'big' ? ['big', pi('skull') + foeAtk(f, v)] : [k, pi({ blk: 'shield', pow: 'pow', weak: 'weak' }[k])];
}
// what the enemies are about to do to us, if nothing changes
const incoming = () => alive().reduce((s, f) => { const [k, v, n = 1] = f.mv[f.mi % f.mv.length]; return s + (f.frozen || f.burn >= f.hp || (k !== 'atk' && k !== 'big') ? 0 : foeAtk(f, v) * n); }, 0);
function preview(f) { // damage the card in hand would do to f, armour counted
  if (!B.sel || B.foeTurn) return 0; const d = stat(B.sel._c); if (!d.all && f !== B.tg) return 0; const dm = d.eqBlk ? B.blk + d.dmg : d.dmg; if (!dm) return 0; let v = mult(dm, f); if (d.exec && f.hp < f.max / 2) v *= 2; return Math.max(0, v * d.hits - f.blk);
}
function sync() {
  if (!B) return; const c = V.css;
  for (const f of B.foes) {
    if (!f.el_) { f.el_ = document.createElement('div'); f.el_.className = 'fh'; f.el_.innerHTML = `<button aria-label="เล็ง ${f.n}"></button><div class="int"></div><div class="ab">${pi('shield')}<div><i></i></div><b></b></div><div class="hb"><i></i><em></em><u></u><span></span></div><div class="st"></div>`; f.el_.querySelector('button').onclick = () => tapFoe(f); $('#huds').append(f.el_); }
    const e = f.el_, H = f.boss ? 54 : 38, q = s => e.querySelector(s); e.style.display = f.hp > 0 ? '' : 'none'; e.style.left = f.x * c + 'px'; e.style.top = (f.y + 4) * c + 'px'; e.style.zIndex = f.y | 0; if (f.boss) { e.style.width = '124px'; e.style.marginLeft = '-62px'; }
    q('button').style.cssText = `height:${(H + 4) * c}px;top:${-(H + 4) * c}px`; const [k, t] = intent(f), I = q('.int'); I.className = 'int ' + k; setH(I, t); I.style.top = -(H + 5) * c + 'px'; I.style.visibility = B.busy ? 'hidden' : '';
    const p = Math.max(0, f.hp / f.max * 100) + '%'; q('.hb i').style.width = q('em').style.width = p; setH(q('.st'), chips(f));
    f.blkMax = f.blk ? Math.max(f.blkMax || 0, f.blk) : 0; q('.ab').classList.toggle('on', f.blk > 0); q('.ab div i').style.width = (f.blkMax ? f.blk / f.blkMax * 100 : 0) + '%'; q('.ab b').textContent = f.blk || '';
    const pv = Math.min(f.hp, preview(f)); q('u').style.cssText = `width:${pv / f.max * 100}%;left:${(f.hp - pv) / f.max * 100}%`; const ko = pv > 0 && pv >= f.hp; e.classList.toggle('ko', ko); setH(q('.hb span'), (ko ? pi('skull') : '') + Math.max(0, f.hp)); e.classList.toggle('tg', f === B.tg && alive().length > 1);
  }
  const p = Math.max(0, S.hp / S.max * 100) + '%'; $('#hp i').style.width = $('#hp em').style.width = p; $('#hp span').textContent = `${Math.max(0, S.hp)}/${S.max}`; $('#hp').classList.toggle('low', S.hp < S.max * .3); setH($('#buffs'), chips({ pow: B.pow, weak: B.weak }));
  const inc = B.foeTurn ? 0 : incoming(), ar = $('#ar'), max = B.arMax = Math.max(20, B.blk, inc, B.foeTurn ? B.arMax || 0 : 0), loss = Math.min(S.hp, Math.max(0, inc - B.blk)); ar.classList.toggle('on', B.blk > 0); ar.style.setProperty('--seg', 500 / max + '%'); $('#ar .trk i').style.width = $('#ar .trk em').style.width = B.blk / max * 100 + '%'; $('#ar b').textContent = B.blk;
  $('#ar u').style.cssText = inc ? `left:${inc / max * 100}%` : 'display:none'; const nc = $('#inc'); nc.className = !inc ? 'none' : loss ? '' : 'safe'; setH(nc, inc ? pi('sword') + inc : ''); $('#hp u').style.cssText = `width:${loss / S.max * 100}%;left:${(S.hp - loss) / S.max * 100}%`;
  $('#en b').textContent = B.en; $('#en').classList.toggle('no', !B.en); $('#end').disabled = B.foeTurn; const free = B.en - B.q.reduce((s, x) => s + (x.c ? stat(x.c).c : 0), 0);
  const u = $('#ultrow'), full = B.ult >= 100; u.classList.toggle('full', full);
  if (u.dataset.p !== S.party.join()) { u.dataset.p = S.party.join(); u.innerHTML = S.party.map(h => `<button class="uh" data-h="${h}" aria-label="ท่าไม้ตาย ${HERO[h].n}" style="--c:${HERO[h].c};background-image:url(a/hero/${h}-battle.webp)"></button>`).join('') + '<div class="ug"><i></i><span></span></div>'; u.querySelectorAll('.uh').forEach(b => b.onclick = () => castUlt(b.dataset.h)); }
  u.querySelectorAll('.uh').forEach(b => b.classList.toggle('acted', B.acted.has(b.dataset.h))); u.querySelector('.ug i').style.width = Math.min(100, B.ult) + '%'; u.querySelector('.ug span').textContent = full ? 'แตะฮีโร่ ปล่อยท่าไม้ตาย!' : `ท่าไม้ตาย ${B.ult | 0}%`;
  for (const e of $('#hand').children) if (e._c) { const d = stat(e._c); e.classList.toggle('no', !e.classList.contains('q') && d.c > free); setH(e.querySelector('.tx'), cardIcons(d)); }
}
const hint = t => { const h = $('#hint'); setH(h, t || ''); h.classList.toggle('on', !!t); };
function layHand(fresh = []) {
  const H = $('#hand'), n = B.hand.length, step = Math.min(98, (app.clientWidth - (n > 6 ? 172 : 152)) / Math.max(1, n - 1));
  for (const e of [...H.children]) if (!B.hand.includes(e._c) && !e.classList.contains('go')) e.remove();
  B.hand.forEach((c, i) => {
    let e = [...H.children].find(x => x._c === c && !x.classList.contains('go')); if (!e) { e = cardEl(c); e._c = c; bindCard(e); if (fresh.includes(c)) { e.classList.add('new'); e.style.animationDelay = fresh.indexOf(c) * 60 + 'ms'; } H.append(e); }
    const k = i - (n - 1) / 2; { const m = app.clientWidth / 2 - 84, x = Math.round(k * step); e.style.setProperty('--x', x + 'px'); e.style.setProperty('--sx', Math.max(-m, Math.min(m, x)) + 'px'); } e.style.setProperty('--y', Math.round(Math.abs(k) ** 1.6 * 1.5) * 2 + 'px'); e.style.zIndex = i;
  });
}
function selCard(e) { $('#hand').querySelectorAll('.sel').forEach(x => x.classList.remove('sel')); B.sel = e; if (e) { e.classList.add('sel'); const d = stat(e._c), one = (d.dmg || d.eqBlk || d.mark) && !d.all && alive().length > 1; hint(cardText(d).replace(/<br>/g, ' · ') + `<br><small>${one ? 'แตะศัตรู หรือลากการ์ดขึ้น' : 'แตะการ์ดอีกครั้ง หรือลากขึ้น'}</small>`); sfx('click', .3); } else hint(); sync(); }
function bindCard(e) {
  let s = null; e.onpointerdown = v => { if (!B || B.foeTurn || B.over || e.classList.contains('q')) return; s = { x: v.clientX, y: v.clientY, sel: B.sel === e }; e.setPointerCapture(v.pointerId); if (!s.sel) selCard(e); };
  e.onpointermove = v => { if (!s) return; const dx = v.clientX - s.x, dy = v.clientY - s.y; if (s.mv || Math.hypot(dx, dy) > 9) { s.mv = true; s.dy = dy; e.classList.add('drag'); e.style.transform = `translate(calc(var(--x) + ${dx}px),${dy - 44}px) scale(1.3333)`; const f = foeAt(v.clientX, v.clientY); if (f && f !== B.tg) { B.tg = f; sync(); } } };
  e.onpointerup = e.onpointercancel = v => { if (!s) return; const t = s; s = null; e.classList.remove('drag'); e.style.transform = ''; if (v.type === 'pointercancel') return; if (t.mv) { if (t.dy < -70) playCard(e._c, e); } else if (t.sel) playCard(e._c, e); };
}
function foeAt(x, y) { const r = cv.getBoundingClientRect(); return alive().find(f => Math.abs((x - r.left) / V.css - f.x) < (f.boss ? 30 : 20) && Math.abs((y - r.top) / V.css - f.y + 18) < 30); }
function tapFoe(f) { if (B.foeTurn || B.over) return; B.tg = f; if (B.sel) { const e = B.sel; playCard(e._c, e); } else { sfx('click', .3); sync(); } }

// ---- turn loop ----
function drawN(n) { const got = []; while (n-- > 0 && B.hand.length < 8) { if (!B.draw.length) { if (!B.disc.length) break; B.draw = shuffle(B.disc); B.disc = []; } const c = B.draw.pop(); B.hand.push(c); got.push(c); } layHand(got); if (got.length) sfx('drop', .25, 1.5); }
function startTurn() {
  B.turn++; B.foeTurn = false; if (B.turn > 1) B.blk = 0; B.en = 3 + (B.turn === 1 && has('star-fragment') ? 1 : 0); B.acted.clear(); B.team = false; B.busy = false;
  if (!B.tg || B.tg.hp <= 0) B.tg = alive()[0]; drawN(5 + (B.turn === 1 && has('wind-up-key') ? 2 : 0)); sync();
  hint(!S.won && B.turn === 1 ? 'แตะการ์ดเพื่อดู แล้วแตะศัตรูเพื่อโจมตี' : !S.won && B.turn === 2 ? 'ใช้การ์ดครบทั้ง 3 ฮีโร่ในเทิร์นเดียว ได้พลังงานเพิ่ม 1' : '');
}
async function playCard(c, el) {
  const d = stat(c); if (!B || B.over || B.foeTurn) return; const poor = () => { sfx('deny', .4); hint('พลังงานไม่พอ'); jolt($('#en'), 'jolt'); if (el) el.classList.remove('q'); };
  if (B.busy) { // tap ahead: the card waits its turn while the last one is still landing
    if (B.q.length > 3 || B.q.some(x => x.c === c || x.fn)) return; if (d.c > B.en - B.q.reduce((s, x) => s + (x.c ? stat(x.c).c : 0), 0)) return poor();
    B.q.push({ c, el, tg: B.tg }); if (B.sel === el) selCard(null); if (el) el.classList.add('q'); sfx('click', .3); return sync(); }
  if (d.c > B.en) return poor();
  const run = B; B.busy = true; if (!el || B.sel === el) selCard(null); B.en -= d.c; if (!B.tg || B.tg.hp <= 0) B.tg = alive()[0]; B.hand.splice(B.hand.indexOf(c), 1); if (!d.ex) B.disc.push(c);
  if (el) { el.classList.remove('sel', 'new', 'q'); el.classList.add('go'); setTimeout(() => el.remove(), 350); } layHand(); sync(); await wait(90);
  B.ult += 7 + d.c * 5; const eqB = B.blk, dm = d.eqBlk ? eqB + d.dmg : d.dmg, T = d.all ? alive() : [B.tg], A = B.heroes[S.party.indexOf(d.h)]; let done = 0, sum = 0;
  const hit = () => { if (done >= d.hits || !dm) return; done++; const last = done === d.hits; B.multi = d.hits > 1 && !last; for (const t of T) if (t.hp > 0) { let v = mult(dm, t); if (d.exec && t.hp < t.max / 2) v *= 2; sum += v; strike(t, v, d.h); if (last) afflict(t, d); } if (last && d.hits > 1) { const p = pt(T[0]); num(T.length > 1 ? V.w * .7 : p.x, Math.max(40, Math.min(...T.map(t => pt(t).y)) - 44), sum, 'crit', 1, null, 320); } sync(); };
  await VFX[c.id]({ A, T, t: T[0], hit, d }); while (dm && done < d.hits) hit(); if (!dm) for (const t of T) afflict(t, d);
  if (d.blk) addBlk(d.blk); if (d.heal) heal(d.heal); if (d.pow) B.pow += d.pow; if (d.en) B.en += d.en; if (d.draw) drawN(d.draw);
  B.acted.add(d.h); dim(0); if (B.acted.size === 3 && !B.team) { B.team = true; B.en++; if (has('glowing-coal')) addBlk(5); banner('ทีมเวิร์ก', 'พลังงาน +1'); sfx('ready', .6); for (const a of B.heroes) { fx('starRing', a.x, a.y - 14); light(a.x, a.y - 14, 34, '#ffe08a'); } }
  sync(); await settle(run);
}
async function settle(run) {
  if (B !== run) return true; await wait(80); if (!alive().length) { win(); return true; } if (S.hp <= 0) { lose(); return true; }
  if (B.tg.hp <= 0) B.tg = alive()[0]; if (B.foeTurn) { sync(); return false; } B.busy = false; sync();
  while (!B.busy && B.q.length) { const x = B.q.shift(); if (x.fn) x.fn(); else { if (x.tg && x.tg.hp > 0) B.tg = x.tg; playCard(x.c, x.el); } } return false;
}
function strike(t, v, by) {
  const p = pt(t), had = t.blk, ab = Math.min(had, v), H = HERO[by] || { c: '#fff', g: '#fff' }; t.blk -= ab; const big = v >= 16; v -= ab; t.hp -= v; const kill = t.hp <= 0 && !t.dead;
  if (ab) { num(p.x - (v ? big ? 34 : 22 : 0), p.y - 4, ab, 'ice', 0, 'shield'); fx('shield', p.x - 8, p.y, { sc: .5, fps: 20, flip: 1 }); if (!t.blk) guardBreak(p); else sfx('shield', .5); }
  if (v) num(p.x, p.y - 14, v, big ? 'crit' : 'hit', big);
  t.flash = V.t; t.flashC = v ? '#fff' : '#9fe4ff'; play(t, 'hurt'); setBack(t); shake(kill || big ? 7 : 3); sfx(big ? 'crit' : 'hit', .5, B.multi ? 1.15 : 1);
  sparks(big ? 26 : 12, p.x, p.y, ['#fff', H.g, H.c], big ? 300 : 210, big ? 0 : 1); light(p.x, p.y, big ? 60 : 34, H.g, 240); if (big || kill) { ring(p.x, p.y, big ? 50 : 34, H.g, 380, 4); impact([t], p.x, p.y, H.c); }
  hitstop((kill ? 210 : big ? 170 : B.multi ? 60 : 95) + (t.boss && kill ? 160 : 0), [t]); if (t.el_) jolt(t.el_, 'jolt');
  const kb = t.boss ? 5 : big ? 13 : 7; t.ox = kb; tween(260, q => t.ox = kb * (1 - q) ** 2); if (kill) die(t);
}
function guardBreak(p) { sfx('shatter', .7); num(p.x, p.y - 46, 'เกราะแตก', 'ice'); sparks(22, p.x, p.y, ['#fff', '#a5ecff', '#4f8fff'], 260); for (let i = 0; i < 12; i++) PAR.push({ x: p.x + rnd(-8, 8), y: p.y + rnd(-9, 9), vx: rnd(-90, 90), vy: rnd(-130, -20), g: 420, dr: 1, c: pick(['#a5ecff', '#4f8fff', '#fff']), s: 2, t: V.t, ms: rnd(400, 700) }); ring(p.x, p.y, 30, '#a5ecff', 300, 3); shake(4); }
function setBack(a) { const at = a.at; tween(260, () => {}).then(() => { if (a.at === at) a.anim = 'idle'; }); }
function die(t) { t.dead = true; sfx(t.boss ? 'boom' : 'shatter', .6); const p = pt(t); tween(t.boss ? 650 : 160, () => { if (t.boss) { shake(4); if (Math.random() < .25) { fx(pick(['smash', 'holy', 'smashBig']), p.x + rnd(-18, 18), p.y + rnd(-18, 18)); light(p.x, p.y, 60, '#ffd27a', 200); } } }).then(() => { shatter(t); light(p.x, p.y, t.boss ? 120 : 50, '#ffffff', 500); ring(p.x, p.y, t.boss ? 110 : 40, '#fff', 600, 4); if (t.boss) { flash('#fff', .9); shake(9); fx('nova', p.x, p.y); } }); B.ult += 8; }
function afflict(t, d) {
  if (t.hp <= 0) return; const p = pt(t); let i = 0; const tag = (k, v, r) => num(p.x + 14, p.y - 2 + i * 10, '+' + v, r, 0, k, 160 + i++ * 110);
  if (d.burn) { const v = d.burn + (has('fire-opal') ? 1 : 0); t.burn += v; tag('burn', v, 'burn'); } if (d.mark) { const o = t.mark; t.mark = Math.max(t.mark, d.mark) + (t.mark ? 1 : 0); tag('mark', t.mark - o, 'hurt'); } if (d.weak) { t.weak += d.weak; tag('weak', d.weak, 'vio'); }
  if (d.chill) { t.chill += d.chill; const need = t.boss ? 5 : 3; if (t.chill >= need && !t.frozen) { t.frozen = true; t.chill = 0; sfx('freeze', .7); fx('ice-freeze', t.x, t.y + 2, { sc: t.boss ? 2 : 1, fps: 7 }); fx('stormIce', p.x, p.y); light(p.x, p.y, 60, '#8fe6ff'); sparks(18, p.x, p.y, ['#fff', '#8fe6ff'], 200); num(p.x, p.y - 34, 'แช่แข็ง', 'ice'); hitstop(90); } else tag('chill', d.chill, 'ice'); }
}
function addBlk(n) { B.blk += n; sfx('shield', .45); for (const a of B.heroes) { ring(a.x, a.y - 14, 20, '#9fe4ff', 380, 2); a.flash = V.t; a.flashC = '#a5ecff'; } num(V.w * .24, V.h - 78, '+' + n, 'ice', 0, 'shield'); jolt($('#ar'), 'gain'); }
function heal(n) { n = Math.min(n, S.max - S.hp); if (n <= 0) return; S.hp += n; sfx('heal', .5); for (const a of B.heroes) { fx('wreath', a.x, a.y - 2, { life: 600, fps: 10 }); for (let i = 0; i < 5; i++) fx(pick(['plus', 'heart']), a.x + rnd(-12, 12), a.y - rnd(0, 14), { life: rnd(500, 900), vy: rnd(-34, -16), delay: i * 70 }); light(a.x, a.y - 12, 30, '#a8ff9a', 600); } num(V.w * .24, V.h - 66, '+' + n, 'heal', 0, 'heart'); jolt($('#hp'), 'gain'); }
function hurtUs(v, a) {
  const had = B.blk, ab = Math.min(had, v); B.blk -= ab; v -= ab; S.hp -= v; B.ult += 4; const p = pt(a), big = v > 14; a.flash = V.t; a.flashC = v ? '#fff' : '#9fe4ff';
  if (ab) { num(p.x + (v ? big ? 34 : 22 : 0), p.y - 4, ab, 'ice', 0, 'shield'); fx('shield', p.x + 8, p.y, { sc: .5, fps: 16 }); jolt($('#ar'), 'jolt'); if (!B.blk) { guardBreak(p); jolt($('#ar'), 'brk'); } else sfx('shield', .5); }
  if (v) { num(p.x, p.y - 14, v, 'hurt', big); a.anim = 'hurt'; a.at = V.t; setBack(a); shake(big ? 7 : 4); flash('#ff2a3a', Math.min(.5, .15 + v / 40)); sparks(big ? 24 : 12, p.x, p.y, ['#fff', '#ff8b8b', '#ff3a4a'], 230, -1); hitstop(big ? 170 : 90, [a]); sfx(big ? 'hurt-heavy' : 'hit', .5); const kb = big ? 10 : 6; a.ox = -kb; tween(260, q => a.ox = -kb * (1 - q) ** 2); jolt($('#hp'), 'jolt'); } else { shake(2); hitstop(70, [a]); } sync();
}
async function endTurn() {
  if (!B || B.over || B.foeTurn) return; if (B.busy) { if (!B.q.some(x => x.fn)) B.q.push({ fn: endTurn }); return; } const run = B; B.busy = B.foeTurn = true; selCard(null); B.disc.push(...B.hand); B.hand = []; layHand(); sync(); await wait(140);
  for (const f of B.foes) {
    if (f.hp <= 0) continue; f.blk = 0;
    if (f.burn) { const p = pt(f); fx('flame', f.x, f.y + 1, { fps: 20 }); fx('fire', p.x, p.y); light(p.x, p.y, 40, '#ff8a3a'); puffs(14, p.x, p.y, ['#ffb24d', '#ff5a3a'], { up: 1, g: -60 }); f.hp -= f.burn; num(p.x, p.y - 10, f.burn, 'burn', 0, 'burn'); play(f, 'hurt'); setBack(f); hitstop(60, [f]); f.burn = Math.floor(f.burn / 2); f.flash = V.t; f.flashC = '#ffb24d'; if (f.hp <= 0) die(f); sync(); await wait(420); if (f.hp <= 0) continue; }
    if (f.frozen) { f.frozen = false; const p = pt(f); sfx('shatter', .5); fx('iceBig', p.x, p.y); puffs(20, p.x, p.y, ['#fff', '#8fe6ff'], { v: 120 }); num(p.x, p.y - 12, 'ขยับไม่ได้', 'ice'); f.weak = Math.max(0, f.weak - 1); f.mark = Math.max(0, f.mark - 1); sync(); await wait(420); continue; }
    await foeAct(f); if (S.hp <= 0) break; f.mi++; f.weak = Math.max(0, f.weak - 1); f.mark = Math.max(0, f.mark - 1); sync(); await wait(160);
  }
  if (B !== run) return; B.weak = Math.max(0, B.weak - (B.weakNew ? 0 : 1)); B.weakNew = false; dim(0); if (await settle(run)) return; banner('ตาของเรา'); await wait(350); startTurn();
}
async function foeAct(f) {
  const [k, v, n = 1] = f.mv[f.mi % f.mv.length], p = pt(f); play(f, 'wind');
  if (k === 'blk') { await wait(200); fx('f_wall', f.x, f.y, { flip: 1 }); fx('stormIce', p.x, p.y); { const g = Math.round(v * ZONE[S.zone].at); f.blk += g; num(p.x, p.y - 14, '+' + g, 'ice', 0, 'shield'); f.flash = V.t; f.flashC = '#a5ecff'; sync(); } sfx('shield', .5); await wait(300); f.anim = 'idle'; return; }
  if (k === 'pow') { await gather(p.x, p.y, ['#ff5a6a', '#ffd27a']); f.pow += v; fx('aura', f.x, f.y + 1, { sc: f.boss ? 1.5 : 1, life: 700, fps: 14, back: 1 }); light(p.x, p.y, 50, '#ff5a4a'); sfx('enrage', .4); num(p.x, p.y - 14, '+' + v, 'burn', 0, 'pow'); shake(2); await wait(420); f.anim = 'idle'; return; }
  if (k === 'weak') { await gather(p.x, p.y, ['#b06bff', '#fff']); for (const a of B.heroes) { fx('dark', a.x, a.y - 14); fx('skull-mark', a.x, a.y - 22, { sc: .5 }); } sfx('gale', .5); B.weak = Math.max(B.weak, v); B.weakNew = true; num(V.w * .22, V.h - 76, 'อ่อนแรง', 'vio'); await wait(520); f.anim = 'idle'; return; }
  if (k === 'big') { dim(.6); zoomAt(p.x, p.y, 1.25); sfx('skill-charge', .6); await gather(p.x, p.y, ['#ff5a6a', '#fff', '#ffd27a'], 700); zoomAt(p.x, p.y, 1); }
  else await wait(120); glint(f, '#ff6a5a', -8); await wait(90); let i = 0; const tg = pick(B.heroes), dmg = foeAtk(f, v);
  await FOEFX(f, k === 'big' ? B.heroes : [tg], () => { if (i++ < n) hurtUs(dmg, tg); }, n, k === 'big'); while (i < n) { i++; hurtUs(dmg, tg); } f.anim = 'idle'; dim(0); await wait(200);
}
async function castUlt(h) {
  if (!B || B.over || B.foeTurn) return; if (B.ult < 100) { hint(`${HERO[h].n}: ${HERO[h].ult.n} ใช้ได้เมื่อเกจเต็ม`); return; }
  if (B.busy) { if (!B.q.some(x => x.fn)) B.q.push({ fn: () => castUlt(h) }); return; } const run = B, u = HERO[h].ult, A = B.heroes[S.party.indexOf(h)]; B.busy = true; selCard(null); B.ult = 0; sync(); dim(.72); sfx('skill-charge', .7);
  if (V.speed < 20) { const c = $('#cut'); c.style.cssText = `--c:${HERO[h].c};--g:${HERO[h].g}`; c.innerHTML = `<div class="bd"></div><img src="a/hero/${h}-attack-2.webp" alt=""><b>${u.n}</b>`; c.style.setProperty('--sp', V.speed); c.classList.add('on'); sfx('skill-' + h, .8); await wait(1330); c.classList.remove('on'); }
  play(A, 'cast'); const T = alive(); let done; const hit = () => { if (done) return; done = 1; flash(HERO[h].g, .75); shake(10); for (const t of T) if (t.hp > 0) { strike(t, Math.floor(mult(u.dmg * (1 + S.zone * .15), t) * (has('aurora-orb') ? 1.3 : 1)), h); afflict(t, u); } sync(); };
  await ULT[h]({ A, T, hit, mid: { x: T.reduce((s, t) => s + t.x, 0) / T.length, y: T.reduce((s, t) => s + t.y, 0) / T.length } }); hit(); if (u.blk) addBlk(u.blk); if (u.heal) heal(u.heal); A.anim = 'idle'; dim(0); await settle(run);
}
async function win() {
  B.busy = B.over = true; const boss = B.boss, end = S.zone === 4 && boss; S.won++; for (const a of B.heroes) play(a, 'cast'); sfx('win', .6); banner('ชนะแล้ว'); for (let i = 0; i < 5; i++) { fx(pick(['star-burst', 'starRing', 'candy']), rnd(.15, .85) * V.w, rnd(.2, .55) * V.h, { delay: i * 170 }); } await wait(boss ? 1900 : 1250);
  if (has('shrine-charm')) S.hp = Math.min(S.max, S.hp + 6); B = null; if (end) return finale(); await rewardCards(); if (boss) { await rewardRelic(); S.hp = Math.min(S.max, S.hp + Math.round(S.max * .4)); } next();
}
function clearRun() { try { localStorage.removeItem('antlerRun'); } catch {} }
function finale() { clearRun(); music('m-victory'); sheet(`<div class="hero3">${S.party.map(h => `<img src="a/hero/${h}-victory.webp" alt="">`).join('')}</div><h2>คริสต์มาสกลับมาแล้ว</h2><p>แครมปัสยอมคืนถุงของขวัญ ทั้งสามเดินกลับหมู่บ้าน มีไฟในหน้าต่างรออยู่ทุกหลัง</p><p>เด็ค ${S.deck.length} ใบ · เลือดเหลือ ${S.hp}/${S.max}</p><button class="btn gold">กลับหน้าแรก</button>`).querySelector('.btn').onclick = () => { closeSheet(); title(); }; window.RESULT = 'win'; }
async function lose() { B.busy = B.over = true; clearRun(); dim(.8); sfx('lose', .7); V.ts = .4; await wait(500); V.ts = 1; const p = S.party; window.RESULT = 'lose'; const s = sheet(`<div class="hero3 sleep">${p.map(h => `<img src="a/hero/${h}-defeated-asleep.webp" alt="">`).join('')}</div><h2>หมดแรงแล้ว</h2><p>ทีมล้มลงที่${ZONE[S.zone].n} หิมะค่อยๆ ห่มให้จนหลับ</p><button class="btn gold">ลองใหม่ด้วยทีมเดิม</button><button class="btn frost">กลับหน้าแรก</button>`), b = s.querySelectorAll('.btn'); b[0].onclick = () => { closeSheet(); newRun(); }; b[1].onclick = () => { closeSheet(); title(); }; }

// ---- choreography: hero cards ----
const SEQ = {
  async melee(o, col, fn) { const { A, t } = o; play(A, 'wind'); sfx('atk-' + A.id, .5); glint(A, HERO[A.id].g, 8, -2); await wait(130); await dash(A, t.x - A.x - (t.boss ? 30 : 22), t.y - A.y + 1, 150, col); play(A, 'strike'); await wait(70); await fn(pt(t)); await wait(150); A.anim = 'idle'; dash(A, 0, 0, 260); await wait(180); },
  async cast(o, cols, fn, ms = 300) { const { A } = o, p = pt(A); play(A, 'cast'); glint(A, cols[1] || cols[0], 8, -8); dim(.45); sfx('atk-' + A.id, .5); fx('seal', A.x, A.y - 4, { sc: .8, fps: 34, back: 1 }); light(p.x, p.y, 40, cols[0], 600); await gather(p.x + 6, p.y - 4, cols, ms * .8); await fn(p); await wait(200); A.anim = 'idle'; },
};
const sweep = async (T, fn, gap = 110) => { for (const t of [...T].sort((a, b) => a.x - b.x)) { fn(t, pt(t)); await wait(gap); } };
const guard = (cols, fn) => o => SEQ.cast(o, cols, async () => { for (const a of B.heroes) { fn(a, pt(a)); await wait(60); } await wait(240); }, 200);
const FIRE = ['#fff3b8', '#ffb24d', '#ff5a3a'], ICE = ['#fff', '#9fe4ff', '#4fb8ff'], LEAF = ['#e8ffb0', '#6fe07a', '#2f9a55'], GOLD = ['#fff', '#ffe9a0', '#ffc24d'], VIO = ['#fff', '#c9a8ff', '#7a4dff'];
const VFX = {
  s1: o => SEQ.melee(o, '#ff6a4a', async p => { fx('slashB', p.x, p.y, { fps: 24 }); puffs(18, p.x, p.y, FIRE, { v: 130, vx: 40 }); light(p.x, p.y, 46, '#ff7a3a'); o.hit(); }),
  s0: guard(FIRE, (a, p) => { fx('slashC', p.x + 9, p.y, { fps: 16 }); fx('starIn', p.x + 6, p.y); }),
  s2: o => SEQ.melee(o, '#ff4a3a', async p => { for (let i = 0; i < 2; i++) { fx('crimson-claw', p.x, p.y, { flip: i, fps: 22 }); puffs(20, p.x, p.y, FIRE, { v: 140 }); light(p.x, p.y, 50, '#ff4a2a'); o.hit(); await wait(170); } fx('flame', o.t.x, o.t.y); }),
  s3: o => (dim(.55), SEQ.melee(o, '#ffd27a', async p => { fx('goldCut', p.x, p.y, { fps: 26 }); await wait(90); fx('goldCut', p.x, p.y, { fps: 26, flip: 1 }); await wait(110); fx('cross', p.x, p.y, { sc: 1.5, fps: 14 }); puffs(40, p.x, p.y, GOLD, { v: 170 }); light(p.x, p.y, 80, '#ffd27a', 600); o.hit(); await wait(160); })),
  s4: o => SEQ.cast(o, FIRE, async p => { const w = fx('fireBig', p.x, p.y, { life: 420, sc: 1 }); w.vx = 200; play(o.A, 'strike'); shake(3); await sweep(o.T, (t, q) => { fx('lava', t.x, t.y + 1, { fps: 16 }); fx('fireBig', q.x, q.y, { delay: 60 }); puffs(26, q.x, q.y, FIRE, { up: 1, v: 130, g: 60 }); light(q.x, q.y, 60, '#ff6a2a', 500); }, 130); o.hit(); }),
  s5: o => SEQ.cast(o, FIRE, async () => { for (const a of B.heroes) { fx('aura', a.x, a.y + 1, { life: 900, fps: 14, back: 1 }); fx('sun', a.x, a.y - 16, { life: 500, fps: 10 }); puffs(18, a.x, a.y, FIRE, { up: 1, v: 100, g: -40 }); light(a.x, a.y - 12, 44, '#ff7a3a', 800); } sfx('crit-buff', .6); shake(3); await wait(520); }, 420),
  v1: o => SEQ.melee(o, '#c9a8ff', async p => { fx('hit', p.x, p.y, { fps: 24 }); fx('bash', p.x - 4, p.y, { fps: 16 }); fx('slam', o.t.x, o.t.y - 4); puffs(16, p.x, o.t.y, ['#ffe9a0', '#c9a8ff', '#8a7a9a'], { up: 1, glow: 0 }); light(p.x, p.y, 44, '#ffd96b'); o.hit(); }),
  v0: guard(VIO, (a, p) => { fx('shield', p.x + 6, p.y, { sc: .6, fps: 12 }); light(p.x, p.y, 34, '#c9a8ff'); }),
  v2: o => SEQ.melee({ A: o.A, t: { x: o.T[0].x - 26, y: V.h - 30 } }, '#c9a8ff', async () => { shake(7); sfx('boom', .6); flash('#ffd96b', .25); await sweep(o.T, (t, q) => { fx('uRock', t.x, t.y + 3, { fps: 14, glow: 0 }); fx('jaw', t.x, t.y + 2, { fps: 16, delay: 50 }); puffs(22, t.x, t.y, ['#8a7a9a', '#ffd96b', '#5a4a6a'], { up: 1, v: 140, g: 260, glow: 0 }); light(q.x, q.y, 46, '#ffd96b'); shake(5); }, 120); o.hit(); await wait(200); }),
  v3: o => SEQ.cast(o, GOLD, async () => { const p = pt(o.t); fx('crown', o.t.x, o.t.y + 2, { sc: 1.3, fps: 16 }); shake(5); puffs(26, o.t.x, o.t.y, ['#8a7a9a', '#ffd96b'], { up: 1, v: 150, g: 260, glow: 0 }); light(p.x, p.y, 56, '#ffd96b'); o.hit(); await wait(280); }),
  v4: guard(GOLD, (a, p) => { fx('tower', a.x, a.y + 3, { fps: 13 }); fx('geyser', a.x, a.y, { back: 1 }); light(p.x, p.y, 44, '#ffd96b', 700); shake(3); }),
  v5: o => SEQ.cast(o, VIO, async () => { const p = pt(o.t); fx('geode', o.t.x, o.t.y + 2, { sc: 1.2, fps: 18 }); await wait(480); fx('smashV', p.x, p.y, { sc: 1.4 }); for (let i = 0; i < 10; i++) { const a = rnd(0, 6.28); fx('shard', p.x, p.y, { life: 520, hold: i % 4, vx: Math.cos(a) * 120, vy: Math.sin(a) * 120, rot: a }); } light(p.x, p.y, 70, '#a86bff', 500); o.hit(); await wait(200); }),
  a1: o => SEQ.cast(o, LEAF, async p => { play(o.A, 'strike'); const q = pt(o.t); await shot('arrow', { x: p.x + 12, y: p.y }, q, 190, { aim: 1, cols: LEAF, ghost: 1 }); fx('needleBig', q.x, q.y); fx('stabBig', q.x, q.y); light(q.x, q.y, 44, '#8fff9a'); o.hit(); }, 160),
  a0: guard(LEAF, (a, p) => { fx('puff', a.x, a.y); fx('wreath', a.x, a.y - 8, { life: 500, fps: 14 }); for (let i = 0; i < 6; i++) fx('leaf', p.x, p.y, { life: 600, fps: 8, vx: rnd(-40, 40), vy: rnd(-50, 5) }); }),
  a2: o => SEQ.cast(o, ICE, async () => { const q = pt(o.t); fx('trap', o.t.x, o.t.y + 5, { fps: 14 }); sfx('freeze', .4); shake(3); await wait(150); fx('clawIce', q.x, q.y); ring(q.x, q.y, 34, '#ff7d9d', 600, 3); light(q.x, q.y, 40, '#9fe4ff'); o.hit(); await wait(180); }, 160),
  a3: o => SEQ.cast(o, LEAF, async p => { play(o.A, 'strike'); fx('arrow', p.x, p.y - 8, { life: 320, vx: 70, vy: -330, rot: -1.2 }); await wait(280); for (let i = 0; i < 3; i++) { for (const t of o.T) { const q = pt(t); fx('arrow-rain', q.x + rnd(-6, 6), q.y - 2, { fps: 24, flip: i & 1 }); for (let j = 0; j < 4; j++) { const x = q.x + rnd(-16, 16); fx('p_dagger', x - 26, q.y - 90, { life: 170, vx: 150, vy: 520, delay: j * 25, hold: 0, sc: .5, rot: 1.9 }); } puffs(9, q.x, q.y, LEAF, { v: 110 }); light(q.x, q.y, 38, '#8fff9a', 250); } o.hit(); await wait(190); } }, 240),
  a4: o => SEQ.cast(o, LEAF, async () => { sfx('gale', .6); await sweep(o.T, (t, q) => { fx('whirlwind', q.x, q.y - 4, { sc: 1.2, fps: 18 }); for (let i = 0; i < 9; i++) fx('leaf', q.x + rnd(-14, 14), q.y + 12, { life: 700, fps: 9, vx: rnd(-50, 50), vy: rnd(-90, -20), delay: i * 30 }); light(q.x, q.y, 46, '#6fe07a', 500); }, 90); o.hit(); await wait(200); }),
  a5: o => SEQ.cast(o, GOLD, async p => { const q = pt(o.t); sfx('orb', .5); await shot('golden-eagle', { x: p.x, y: p.y - 46 }, q, 420, { cols: GOLD, ghost: 1, ease: eIn, fps: 14 }); fx('holyBig', q.x, q.y, { sc: 1.2 }); fx('clawBig', q.x, q.y); for (let i = 0; i < 9; i++) fx('feather', q.x, q.y, { life: 900, fps: 7, vx: rnd(-46, 46), vy: rnd(-46, 20) }); light(q.x, q.y, 76, '#ffd27a', 600); puffs(30, q.x, q.y, GOLD, { v: 160 }); o.hit(); await wait(180); }),
  f1: o => SEQ.cast(o, ICE, async p => { play(o.A, 'strike'); const q = pt(o.t); await shot('lance', { x: p.x + 14, y: p.y - 4 }, q, 200, { aim: 1, cols: ICE, ghost: 1 }); fx('iceBig', q.x, q.y); fx('clawIce', q.x, q.y); puffs(18, q.x, q.y, ICE, { v: 130 }); light(q.x, q.y, 48, '#7fdcff'); o.hit(); }, 220),
  f0: o => SEQ.cast(o, ICE, async () => { fx('f_wall', V.w * .42, V.h - 38, { life: 480 }); fx('f_break', V.w * .42, V.h - 36, { delay: 480 }); for (const a of B.heroes) fx('starIn', a.x, a.y - 14); light(V.w * .35, V.h - 50, 70, '#7fdcff', 700); await wait(420); }, 200),
  f2: o => SEQ.cast(o, ICE, async () => { sfx('freeze', .5); await sweep(o.T, (t, q) => { fx('ice-lotus', t.x, t.y + 6, { fps: 13, sc: 1.1 }); fx('flower', q.x, q.y, { delay: 180 }); puffs(18, q.x, q.y, ICE, { v: 90, up: 1, g: 40 }); light(q.x, q.y, 54, '#7fdcff', 600); }); await wait(120); o.hit(); await wait(180); }),
  f3: o => SEQ.cast(o, ICE, async () => { sfx('gale', .7); dim(.65); for (let i = 0; i < 3; i++) { for (const t of o.T) { const q = pt(t); fx(['stormSnow', 'snowBlast', 'stormIce'][i], q.x, q.y); light(q.x, q.y, 50, '#9fe4ff', 350); } for (let j = 0; j < 16; j++) fx('flake', rnd(0, V.w * .6), rnd(0, V.h * .7), { life: 600, vx: 220, vy: 90, rot: rnd(0, 6) }); shake(4); o.hit(); await wait(260); } }, 420),
  f4: o => SEQ.cast(o, ICE, async () => { const q = pt(o.t); sfx('orb', .6); fx('f_beam', o.t.x, o.t.y + 2, { life: 520, fps: 20, sc: 1.2 }); fx('f_land', o.t.x, o.t.y + 3, { sc: 1.2 }); light(q.x, q.y - 20, 80, '#4dffd0', 800); shake(4); await wait(300); o.hit(); fx('f_end', o.t.x, o.t.y + 2, { delay: 220, sc: 1.2 }); fx('aurora', q.x, q.y); puffs(26, q.x, q.y, ['#fff', '#5dffd8', '#8a7aff'], { v: 140 }); await wait(260); }),
  f5: guard(ICE, (a, p) => { fx('snowflake', p.x, p.y - 8, { fps: 8 }); fx('starRing', p.x, p.y); puffs(10, p.x, p.y, ICE, { v: 60, g: -30 }); }),
  c1: o => SEQ.cast(o, GOLD, async p => { const q = pt(o.t); await shot('comet', { x: p.x + 10, y: p.y - 10 }, q, 280, { cols: GOLD, arc: 34, fps: 20, aim: 1 }); fx('holyBig', q.x, q.y); fx('starRing', q.x, q.y); light(q.x, q.y, 48, '#ffe08a'); puffs(18, q.x, q.y, GOLD, { v: 120 }); o.hit(); }, 220),
  c0: guard(GOLD, (a, p) => { fx('wingOpen', a.x, a.y - 4, { fps: 16, back: 1 }); fx('wingBeat', a.x, a.y - 4, { delay: 520, fps: 16, back: 1 }); for (let i = 0; i < 4; i++) fx('feather', p.x, p.y - 6, { life: 800, fps: 6, vx: rnd(-26, 26), vy: rnd(-20, 16) }); light(p.x, p.y, 40, '#ffe9a0', 700); }),
  c2: o => SEQ.cast(o, ['#fff', '#ffd0dc', '#ffb0c4'], async () => { fx('warm-milk', V.w * .24, V.h - 44, { fps: 8 }); await wait(620); light(V.w * .24, V.h - 60, 70, '#ffd0dc', 800); }, 160),
  c3: o => SEQ.cast(o, GOLD, async () => { const q = pt(o.t); sfx('orb', .6); fx('judge', o.t.x, o.t.y - 4, { fps: 22, sc: 1.4 }); await wait(230); light(q.x, q.y - 30, 100, '#ffe08a', 700); flash('#fff6d0', .3); fx('holyBig', q.x, q.y); puffs(36, q.x, o.t.y, GOLD, { up: 1, v: 170, g: 60 }); shake(6); o.hit(); await wait(280); }, 420),
  c4: guard(GOLD, (a, p) => { fx('starRing', p.x, p.y, { sc: 1 }); fx('star-bolt', p.x, p.y - 4); light(p.x, p.y, 36, '#ffe9a0'); }),
  c5: guard(GOLD, (a, p) => { fx('smite', a.x, a.y - 2, { fps: 30 }); light(p.x, p.y - 10, 50, '#ffe9a0', 800); }),
  r1: o => SEQ.melee(o, '#a58cff', async p => { fx('frost-crescent', p.x - 2, p.y, { fps: 20, sc: 1.1 }); fx('slashBV', p.x, p.y, { fps: 24 }); puffs(18, p.x, p.y, VIO, { v: 130 }); light(p.x, p.y, 48, '#a58cff'); o.hit(); }),
  r0: guard(VIO, (a, p) => { fx('violet-fire', a.x, a.y + 4, { sc: .8, back: 1 }); fx('p_ghost', p.x, p.y - 6, { life: 600, vy: -26 }); light(p.x, p.y, 34, '#8a5dff'); }),
  r2: o => SEQ.cast(o, VIO, async () => { const q = pt(o.t); fx('chain', q.x, q.y, { sc: 1.2, fps: 14 }); sfx('freeze', .4); await wait(180); shake(3); fx('darkBig', q.x, q.y); light(q.x, q.y, 50, '#8a5dff'); o.hit(); await wait(200); }, 200),
  r3: o => SEQ.cast(o, VIO, async () => { const q = pt(o.t); fx('skull-mark', q.x, q.y - 16, { fps: 11, sc: 1.1 }); ring(q.x, q.y, 44, '#a86bff', 700, 4); puffs(22, q.x, q.y, VIO, { up: 1, g: -50 }); light(q.x, q.y - 12, 60, '#8a4dff', 800); await wait(420); }, 200),
  r4: o => SEQ.cast(o, VIO, async () => { const q = pt(o.t); fx('violet-fire', o.t.x, o.t.y + 5, { sc: 1.3, fps: 12 }); fx('flameEnd', o.t.x, o.t.y, { delay: 260 }); puffs(40, q.x, o.t.y, VIO, { up: 1, v: 120, g: -70, ms: 900 }); light(q.x, q.y, 70, '#8a4dff', 900); shake(4); o.hit(); await wait(360); }, 340),
  r5: o => SEQ.cast(o, VIO, async () => { const q = pt(o.t); sfx('gale', .5); fx('falling-scythe', q.x, q.y - 14, { sc: 1.6, fps: 14 }); await wait(230); fx('darkCut', q.x, q.y, { sc: 1.4, fps: 22 }); fx('smashV', q.x, q.y, { sc: 1.3 }); light(q.x, q.y, 84, '#a58cff', 600); puffs(34, q.x, q.y, VIO, { v: 170 }); shake(6); o.hit(); await wait(240); }, 380),
};
// ---- ultimates ----
const ULT = {
  async striker({ T, hit, mid }) { const s = fx('stag', -40, mid.y + 6, { sc: 2, life: 1e9, fps: 16 }); fx('flames', 0, V.h - 6, { life: 1200, fps: 14, sc: 2, back: 1 }); let l = 0, h = 0; await tween(950, t => { s.x = -50 + t * (V.w + 110); if (t - l > .035) { l = t; puffs(7, s.x - 20, s.y - rnd(4, 50), FIRE, { v: 60, vx: -70, g: -20, ms: 800 }); fx('stag', s.x, s.y, { sc: 2, life: 170, hold: l * 20 % 8 | 0, fade: 1 }); light(s.x, s.y - 30, 60, '#ffb24d', 260); shake(3); } if (!h && s.x > mid.x) { h = 1; for (const t of T) { const p = pt(t); fx('cross', p.x, p.y, { sc: 1.6, fps: 12 }); fx('fireBig', p.x, p.y); } hit(); } }); s.dur = 0; await wait(250); },
  async vanguard({ T, hit, mid }) { fx('seal', mid.x, mid.y, { sc: 2, fps: 30, back: 1 }); await gather(mid.x, mid.y - 30, GOLD, 520); const s = fx('shield', mid.x, -50, { sc: 2.4, life: 1e9, hold: 0 }); await tween(230, t => s.y = -50 + (mid.y - 24 + 50) * t, eIn); s.dur = 0; fx('shield', mid.x, mid.y - 24, { sc: 2.4, fps: 9 }); sfx('boom', .8); for (const t of T) { const p = pt(t); fx('uRock', t.x, t.y + 4, { sc: 1.3, glow: 0, fps: 12 }); fx('geyser', t.x, t.y, { sc: 1.6 }); puffs(30, p.x, t.y, ['#ffd96b', '#c9a8ff', '#8a7a9a'], { up: 1, v: 200, g: 280 }); } light(mid.x, mid.y - 20, 130, '#ffd96b', 900); ring(mid.x, mid.y, 120, '#ffd96b', 700, 7); hit(); await wait(700); },
  async archer({ T, hit, mid }) { const gy = Math.max(38, mid.y - 104); fx('gate', mid.x, gy, { sc: 1.9, fps: 7 }); light(mid.x, gy, 90, '#8fff9a', 1000); sfx('orb', .7); await gather(mid.x, gy, LEAF, 620); const s = fx('bigArrow', mid.x, gy, { sc: 1.7, life: 1e9 }); await tween(210, t => { s.y = gy + (mid.y - 20 - gy) * t; puffs(4, s.x, s.y, LEAF, { v: 60 }); }, eIn); s.dur = 0; sfx('burst', .8); fx('runeBurst', mid.x, mid.y - 18, { sc: 2.4, fps: 12 }); for (const t of T) { const p = pt(t); fx('star-burst', p.x, p.y, { sc: 1.2, delay: 80 }); for (let i = 0; i < 12; i++) fx('leaf', p.x, p.y, { life: 1100, fps: 8, vx: rnd(-90, 90), vy: rnd(-110, 10) }); } light(mid.x, mid.y - 20, 130, '#c8ff8a', 900); ring(mid.x, mid.y - 14, 120, '#c8ff8a', 700, 6); hit(); await wait(700); },
  async frost({ T, hit, mid }) { const s = fx('clock', mid.x, mid.y - 30, { sc: 2, hold: 0, life: 1e9 }); sfx('orb', .7); light(mid.x, mid.y - 30, 110, '#7fdcff', 900); await wait(560); V.ts = .15; await wait(60); V.ts = 1; s.dur = 0; sfx('freeze', .9); fx('clock', mid.x, mid.y - 30, { sc: 2, fps: 13 }); for (const t of T) { fx('crystals', t.x, t.y + 5, { sc: 1.4, fps: 9 }); const p = pt(t); fx('flower', p.x, p.y, { sc: 1.2 }); puffs(26, p.x, p.y, ICE, { v: 160 }); } for (let i = 0; i < 18; i++) fx('flake', rnd(0, V.w), rnd(-10, 40), { life: 1300, vy: rnd(50, 130), vx: rnd(-20, 20), rot: rnd(0, 6) }); light(mid.x, mid.y - 20, 140, '#9fe4ff', 1000); hit(); await wait(800); },
  async cleric({ T, hit }) { fx('sun', V.w / 2, 34, { sc: 2, life: 1500, fps: 8 }); light(V.w / 2, 34, 160, '#ffe9a0', 1600); sfx('orb', .7); await gather(V.w / 2, 34, GOLD, 520); for (const t of T) { fx('smite', t.x, t.y - 2, { sc: 2, fps: 30 }); fx('judge', t.x, t.y - 4, { sc: 1.7, fps: 20, delay: 160 }); } await wait(420); for (const t of T) { const p = pt(t); fx('starRing', p.x, p.y, { sc: 1.6 }); puffs(34, p.x, t.y, GOLD, { up: 1, v: 200, g: 40 }); light(p.x, p.y - 30, 110, '#ffe08a', 800); } sfx('burst', .7); hit(); for (const a of B.heroes) fx('wingBeat', a.x, a.y - 4, { life: 900, fps: 14, back: 1 }); await wait(700); },
  async scythe({ T, hit, mid }) { const x = mid.x - 34, y = mid.y + 8; fx('violet-fire', x, y, { sc: 2, back: 1, fps: 12 }); fx('reaper', x, y, { sc: 1.5, fps: 12, life: 620 }); light(x, y - 50, 110, '#8a5dff', 1000); puffs(50, x, y, VIO, { up: 1, v: 110, g: -40, ms: 1100 }); await wait(620); fx('reaperSwing', x, y, { sc: 1.5, fps: 13 }); sfx('gale', .8); await wait(300); fx('darkCut', mid.x, mid.y - 22, { sc: 2.4, fps: 14 }); for (const t of T) { const p = pt(t); fx('frost-crescent', p.x, p.y, { sc: 1.4 }); fx('darkBig', p.x, p.y); puffs(26, p.x, p.y, VIO, { v: 180 }); light(p.x, p.y, 90, '#a58cff', 700); } hit(); await wait(390); fx('reaperEnd', x, y, { sc: 1.5, fps: 13 }); await wait(500); },
};
// ---- enemy attacks ----
const EL = { cookie: ['p_cookie', 'cookie', '#ffd0a0'], jelly: ['p_jelly', 'jelly', '#ff8ab0'], snow: ['p_snowball', 'snowBig', '#dff4ff'], ice: ['p_ice', 'iceBig', '#8fe6ff'], gears: ['p_gear', 'gears', '#ffd27a'], aurora: ['p_wisp', 'aurora', '#7dffe0'], fire: ['p_coal', 'fireBig', '#ff8a3a'], dark: ['p_orb', 'darkBig', '#b06bff'] };
async function FOEFX(f, T, hit, n, big) {
  const a = pick(T), tgt = { x: a.x, y: a.y - 14 }, p = pt(f), e = EL[f.el];
  if (!f.boss && e) { for (let i = 0; i < n; i++) { play(f, 'strike'); await shot(e[0], { x: p.x - 10, y: p.y }, tgt, 240, { arc: 26, spin: -9, cols: [e[2], '#fff'] }); fx(e[1], tgt.x, tgt.y, { flip: 1 }); light(tgt.x, tgt.y, 40, e[2]); puffs(12, tgt.x, tgt.y, [e[2], '#fff']); hit(); await wait(110); } return; }
  if (!f.boss) { await dash(f, a.x - f.x + 22, a.y - f.y + 1, 170, '#fff'); for (let i = 0; i < n; i++) { play(f, 'strike'); fx(f.el === 'bite' ? 'bite' : 'slashA', tgt.x, tgt.y, { flip: 1, fps: 24 }); puffs(12, tgt.x, tgt.y, ['#fff', '#ffd0d0']); hit(); await wait(190); } f.anim = 'idle'; dash(f, 0, 0, 240); await wait(160); return; }
  const cen = { x: V.w * .22, y: V.h - 44 }, C = { axe: ['#ffd0a0', '#ff8a5a'], snowboss: ['#fff', '#9fe4ff'], gearboss: ['#ffd27a', '#fff'], queen: ['#fff', '#8fb4ff'], krampus: ['#6fb8ff', '#fff'] }[f.el];
  if (big) { // signature moves: hit the whole team, damage lands once
    play(f, 'strike'); sfx('boom', .7);
    if (f.el === 'axe') { await shot('axe', { x: p.x, y: 20 }, cen, 480, { sc: 1.8, fps: 14, cols: C, ease: eIn, arc: 20 }); fx('icing', cen.x, cen.y + 22, { sc: 1.6, fps: 14 }); fx('candy', cen.x, cen.y, { sc: 1.3 }); }
    if (f.el === 'snowboss') { const s = fx('p_snowball', V.w + 10, 20, { sc: 3.4, life: 1e9 }); await tween(560, t => { s.x = V.w - (V.w - cen.x) * t; s.y = 20 + (cen.y - 20) * t; s.rot = -t * 9; puffs(3, s.x, s.y, C, { v: 40 }); }, eIn); s.dur = 0; fx('snowBlast', cen.x, cen.y, { sc: 1.8 }); fx('stormSnow', cen.x, cen.y, { sc: 1.8, delay: 80 }); }
    if (f.el === 'gearboss') { for (let i = 0; i < 6; i++) { shot('p_gear', { x: p.x, y: p.y - 10 }, { x: cen.x + rnd(-24, 24), y: cen.y + rnd(-22, 22) }, 340, { arc: rnd(10, 60), spin: -12, cols: C, sc: 1.3 }); await wait(70); } await wait(280); fx('gears', cen.x, cen.y, { sc: 1.7 }); fx('smashBig', cen.x, cen.y, { sc: 1.3 }); }
    if (f.el === 'queen') { fx('nova', cen.x, cen.y - 50, { sc: 1.2 }); for (const h of T) { for (let i = 0; i < 4; i++) shot('p_ice', { x: h.x + rnd(-20, 50), y: -10 }, { x: h.x + rnd(-9, 9), y: h.y - 8 }, 300 + i * 70, { cols: C, aim: 1, ease: eIn, turn: 1.57 }); } await wait(480); for (const h of T) { fx('crystals', h.x, h.y + 4, { fps: 14 }); fx('flower', h.x, h.y - 14); } }
    if (f.el === 'krampus') { const s = fx('hammer', cen.x + 30, -30, { sc: 2.4, life: 1e9, fps: 12 }); await tween(480, t => { s.x = cen.x + 30 * (1 - t); s.y = -30 + (cen.y + 20) * t; }, eIn); s.dur = 0; for (const h of T) { fx('flame', h.x, h.y + 2, { sc: 1.3, fps: 13 }); fx('uRock', h.x, h.y + 3, { glow: 0 }); } fx('smashV', cen.x, cen.y, { sc: 2 }); }
    light(cen.x, cen.y, 130, C[1], 800); ring(cen.x, cen.y, 110, C[0], 600, 6); puffs(60, cen.x, cen.y, C, { v: 200, r: 14 }); shake(11); hit(); await wait(420); return;
  }
  if (f.el === 'snowboss' || f.el === 'queen') { for (let i = 0; i < n; i++) { play(f, 'strike'); await shot(f.el === 'queen' ? 'p_ice' : 'p_snowball', { x: p.x - 14, y: p.y - 6 }, tgt, 230, { arc: f.el === 'queen' ? 6 : 30, spin: f.el === 'queen' ? 0 : -8, cols: C, sc: 1.2 }); fx(f.el === 'queen' ? 'iceBig' : 'snowBig', tgt.x, tgt.y, { flip: 1 }); light(tgt.x, tgt.y, 50, C[1]); puffs(16, tgt.x, tgt.y, C); hit(); await wait(120); } return; }
  await dash(f, a.x - f.x + 32, a.y - f.y + 1, 190, C[0]); for (let i = 0; i < n; i++) { play(f, 'strike'); await wait(60); fx({ axe: 'icingCut', gearboss: 'goldCut', krampus: 'darkCut' }[f.el], tgt.x, tgt.y, { flip: 1, fps: 22, sc: 1.2 }); fx({ axe: 'cookie', gearboss: 'smash', krampus: 'flameEnd' }[f.el], tgt.x, tgt.y + (f.el === 'krampus' ? 14 : 0), { flip: 1 }); light(tgt.x, tgt.y, 56, C[1]); puffs(18, tgt.x, tgt.y, C, { v: 130, vx: -40 }); hit(); await wait(220); } f.anim = 'idle'; dash(f, 0, 0, 260); await wait(180);
}

// ---- screens ----
function title() { S = null; let r; try { r = JSON.parse(localStorage.antlerRun || 'null'); } catch {} music('m-title'); scr('title'); $('#bCont').style.display = r ? '' : 'none'; $('#bNew').classList.toggle('gold', !r); $('#bCont').onclick = () => { S = r; showMap(); }; $('#bNew').onclick = pickScreen; }
function pickScreen() {
  scr('pick'); const g = $('#pGrid'); g.innerHTML = HID.map(h => `<button class="pc" data-h="${h}" style="--c:${HERO[h].c}"><img src="a/hero/${h}-portrait.webp" alt=""><b>${HERO[h].n}<small>${HERO[h].about}</small></b></button>`).join('');
  const draw = h => { g.querySelectorAll('.pc').forEach(b => { b.classList.toggle('on', picks.includes(b.dataset.h)); b.ariaPressed = picks.includes(b.dataset.h); }); $('#pGo').disabled = picks.length !== 3; $('#pInfo').innerHTML = h ? `<b>${HERO[h].n}</b> ${HERO[h].job}<br>ท่าไม้ตาย ${HERO[h].ult.n}` : picks.length === 3 ? 'แตะเพื่อสลับคนในทีม' : `เลือกอีก ${3 - picks.length} คน`; };
  g.querySelectorAll('.pc').forEach(b => b.onclick = () => { const h = b.dataset.h, i = picks.indexOf(h); if (i >= 0) picks.splice(i, 1); else { if (picks.length === 3) picks.shift(); picks.push(h); } sfx('click', .4); draw(h); }); draw(); $('#pGo').onclick = () => { sfx('ready', .6); newRun(); };
}
$('#end').onclick = () => { sfx('click', .4); endTurn(); }; $('#bDeck').onclick = () => showDeck();
const sndL = () => setH($('#bSnd'), pi(SND.on ? 'snd' : 'mute')); $('#bSnd').onclick = () => { toggleSnd(); sndL(); }; sndL();
const spd = f => { V.speed = f ? 2 : 1.1; $('#bSpd').textContent = f ? '×2' : '×1'; $('#bSpd').classList.toggle('on', f); try { localStorage.antlerSpd = f ? '1' : ''; } catch {} }; let fast = false; try { fast = !!localStorage.antlerSpd; } catch {} spd(fast); $('#bSpd').onclick = () => { sfx('click', .3); spd(fast = !fast); };
addEventListener('pointerdown', audioOn, true); addEventListener('resize', () => { fit(); if (B) { place(); layHand(); sync(); } });
document.addEventListener('visibilitychange', () => { if (mus) document.hidden ? mus.pause() : SND.on && ac && mus.play().catch(() => {}); });
(async () => {
  const L = [...Object.keys(FXD).map(k => 'fx/' + k), ...HID.flatMap(h => ['battle', 'action', 'portrait', 'attack-1', 'attack-2'].map(p => `hero/${h}-${p}`)), 'bg/title']; let n = 0;
  for (const f of Object.values(CARD)) (window.KEEP = window.KEEP || []).push(Object.assign(new Image(), { src: `a/card/${f.h}-${f.p}.webp` }));
  for (const f of ['btn-berry', 'btn-gold', 'btn-frost', 'btn-sage', ...HID.map(h => 'slot-' + HERO[h].frame)]) (window.KEEP = window.KEEP || []).push(Object.assign(new Image(), { src: `a/ui/${f}.png` }));
  await Promise.all([...L.map(s => load(s).then(() => $('#lbar').style.width = ++n / L.length * 100 + '%')), Promise.race([document.fonts.load('16px "Antler Pixel"', 'กำ1'), new Promise(r => setTimeout(r, 2500))]).catch(() => {})]);
  requestAnimationFrame(loop); title(); window.READY = true;
})();
