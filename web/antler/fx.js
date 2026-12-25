// Stage renderer. Everything, light and numbers included, is drawn at true pixel size on one small canvas;
// the browser scales it up (CSS, pixelated), so a frame costs the same on every screen.
const cv = document.getElementById('stage'), cx = cv.getContext('2d');
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; return [c, x]; };
const lx = cx;
let [glo, gx] = mk(8, 8), [b1, bx1] = mk(8, 8), [b2, bx2] = mk(8, 8);
const IMG = {}, V = { w: 170, h: 240, k: 2, css: 1, t: 0, ts: 1, speed: 1, shake: 0, stop: 0, imp: null, now: 0, dim: 0, dimTo: 0, zoom: 1, zoomTo: 1, zx: 0, zy: 0, flash: 0, flashC: '#fff', bg: null, weather: 'snow', scroll: 0 };
const SPR = [], PAR = [], LIT = [], NUM = [], RING = [], waits = [];
const rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.random() * a.length | 0];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

function load(src) {
  return IMG[src] || (IMG[src] = new Promise(res => { const i = new Image(); i.onload = async () => { let b = i; if (/^(fx|mon|bg)\/|-(battle|action)$/.test(src) && window.createImageBitmap) try { b = await createImageBitmap(i); } catch {} res(IMG[src] = b); }; i.onerror = () => { console.error('missing ' + src); res(IMG[src] = null); }; i.src = 'a/' + src + '.webp'; }));
}
const im = s => { const i = IMG[s]; if (i === undefined) load(s); return i && !i.then ? i : null; };

function fit() {
  const r = cv.parentNode.getBoundingClientRect(); if (!r.width) return;
  const d = Math.min(3, devicePixelRatio || 1), W = Math.round(r.width * d), H = Math.round(r.height * d);
  const k = Math.max(1, Math.floor(W / 145));
  V.k = k; V.css = k / d; V.w = Math.ceil(W / k); V.h = Math.ceil(H / k); cv.width = V.w; cv.height = V.h; cv.style.width = V.w * V.css + 'px'; cv.style.height = V.h * V.css + 'px'; cx.imageSmoothingEnabled = false;
  [glo, gx] = mk(V.w, V.h);
  [b1, bx1] = mk(V.w >> 1, V.h >> 1); [b2, bx2] = mk(V.w >> 3, V.h >> 3); bx1.imageSmoothingEnabled = bx2.imageSmoothingEnabled = true;
}

// ---- time ----
const wait = ms => new Promise(r => waits.push({ t: V.t + ms, r }));
function tween(ms, f, ease = t => t) { const t0 = V.t; return new Promise(r => waits.push({ t: t0 + ms, r: () => { f(1); r(); }, up: () => f(ease(Math.min(1, (V.t - t0) / ms))) })); }
const eOut = t => 1 - (1 - t) ** 3, eIn = t => t ** 3;
// the whole stage holds still for ms of real time; the listed actors tremble in place meanwhile
function hitstop(ms, who = []) { if (V.speed > 20) return; V.stop = Math.max(V.stop, performance.now() + ms / Math.sqrt(V.speed)); for (const a of who) a.jit = V.stop; }
// impact frame: the scene turns to ink and light for a few frames, only on heavy blows
function impact(who, x, y, c) { if (V.speed > 20 || calm || V.now - (V.impT || -1e4) < 700) return; V.impT = V.now; V.imp = { t: performance.now(), who, x, y, c, a: Math.random() * 6 }; }
const GLI = []; // attack flash: a four-point glint where the blow starts, and the attacker lights up
function glint(a, c = '#fff', dx = 0, dy = 0) { const p = { x: a.x + a.ox + dx, y: a.y + a.oy - (a.boss ? 30 : 18) + dy }; GLI.push({ ...p, c, t: V.t }); a.flash = V.t; a.flashC = c; light(p.x, p.y, 26, c, 220); }
const shake = n => V.shake = Math.max(V.shake, calm ? n * .25 : n);
const flash = (c = '#fff', a = .8) => { V.flashC = c; V.flash = calm ? a * .3 : a; };
const light = (x, y, r, c, ms = 380) => LIT.push({ x, y, r, c, t: V.t, ms });
const ring = (x, y, r, c, ms = 420, w = 3) => RING.push({ x, y, r, c, ms, w, t: V.t });
const dim = a => V.dimTo = a;
function zoomAt(x, y, z) { V.zx = x; V.zy = y; V.zoomTo = calm ? 1 : z; }

// ---- sprites from the effect strips ----
function fx(name, x, y, o = {}) {
  const d = FXD[name]; if (!d) { console.error('no fx ' + name); return { dur: 0 }; }
  const s = Object.assign({ n: name, d, x, y, fps: 18, sc: 1, t0: V.t + (o.delay || 0), glow: 1, vx: 0, vy: 0, rot: 0 }, o);
  s.dur = o.life || d[2] / s.fps * 1000; SPR.push(s); return s;
}
function drawSpr(c, s, a = 1) {
  const i = im('fx/' + s.n); if (!i) return;
  const [w, h, n, ax, ay] = s.d, age = V.t - s.t0;
  let f = Math.floor(age / 1000 * s.fps); f = s.hold != null ? s.hold : s.life ? f % n : Math.min(n - 1, f);
  c.save(); c.globalAlpha = a; c.translate(Math.round(s.x), Math.round(s.y)); if (s.rot) c.rotate(s.rot); c.scale(s.flip ? -s.sc : s.sc, s.sc);
  c.drawImage(i, f * w, 0, w, h, -ax, -ay, w, h); c.restore();
}
function puffs(n, x, y, cols, o = {}) {
  if (V.speed > 20) return;
  for (let i = 0; i < n; i++) {
    const a = o.up ? rnd(-2.6, -.5) : rnd(0, 6.283), v = rnd(.2, 1) * (o.v || 90);
    PAR.push({ x: x + rnd(-1, 1) * (o.r || 3), y: y + rnd(-1, 1) * (o.r || 3), vx: Math.cos(a) * v + (o.vx || 0), vy: Math.sin(a) * v + (o.vy || 0), g: o.g ?? 120, dr: o.dr ?? 1.8, c: pick(cols), s: Math.random() < .3 ? 2 : 1, t: V.t, ms: rnd(.5, 1) * (o.ms || 600), glow: o.glow ?? 1 });
  }
}
async function gather(x, y, cols, ms = 420) { // sparks sucked into a point: the wind-up of big moves
  if (V.speed < 20) for (let i = 0; i < 34; i++) { const a = rnd(0, 6.28), r = rnd(22, 52), m = rnd(.5, 1) * ms; PAR.push({ x: x + Math.cos(a) * r, y: y + Math.sin(a) * r, tx: x, ty: y, c: pick(cols), s: 1, t: V.t + rnd(0, ms * .4), ms: m, glow: 1, vx: 0, vy: 0, g: 0, dr: 0 }); }
  await wait(ms);
}
async function shot(name, a, b, ms, o = {}) { // projectile with a trail
  const s = fx(name, a.x, a.y, Object.assign({ life: 1e9 }, o)), ang = Math.atan2(b.y - a.y, b.x - a.x); let last = 0;
  if (o.aim) s.rot = ang + (o.turn || 0);
  await tween(ms, t => {
    s.x = a.x + (b.x - a.x) * t; s.y = a.y + (b.y - a.y) * t - Math.sin(t * Math.PI) * (o.arc || 0); if (o.spin) s.rot = t * o.spin;
    if (t - last > .05) { last = t; puffs(3, s.x, s.y, o.cols || ['#fff'], { v: 22, g: 20, ms: 380 }); if (o.ghost) fx(name, s.x, s.y, { life: 130, hold: 0, rot: s.rot, fade: 1, flip: o.flip }); }
  }, o.ease);
  s.life = s.dur = 0;
}
// damage number: pops, hops with weight, bounces once, blinks out. ramp = key of RAMP
function num(x, y, txt, ramp, big, icon, delay = 0) { if (V.speed > 20) return; const s = numSprite('' + txt, ramp), w = (s.width * (big ? 2 : 1) + (icon ? 12 : 0)) / 2 + 2, word = !/^[\d+]+$/.test(txt); NUM.push({ x: Math.max(w, Math.min(V.w - w, x)), y, s, big, word, icon, vx: word || big || delay ? 0 : rnd(-9, 9), t: V.t + delay }); }
function sparks(n, x, y, cols, v = 190, dir = 0) { if (V.speed > 20) return; for (let i = 0; i < n; i++) { const a = dir ? rnd(-.8, .8) + (dir < 0 ? 3.14 : 0) : rnd(0, 6.283), q = rnd(.45, 1) * v; PAR.push({ x, y, vx: Math.cos(a) * q, vy: Math.sin(a) * q, g: 60, dr: 5, c: pick(cols), s: 1, tr: 5, t: V.t, ms: rnd(160, 320), glow: 1 }); } }

// ---- actors ----
const ACT = [];
function mkActor(o) { const a = Object.assign({ ox: 0, oy: 0, anim: 'idle', at: 0, seed: rnd(0, 900), flash: 0, alpha: 1 }, o); ACT.push(a); return a; }
const FR = {
  hero: { idle: [0, 1], idleMs: 420, act: [0, 1, 2, 3, 4, 5, 6], wind: [0, 1], strike: [2, 3, 4, 5, 6] },
  mon: { idle: [0, 1, 2, 3], idleMs: 190, wind: [5, 6, 7, 8], strike: [9, 10, 11], hurt: [12, 13] },
};
const HURT = { striker: 4, vanguard: 5, frost: 6, cleric: 5, archer: 4, scythe: 4 }, CAST = { striker: 2, vanguard: 6, frost: 4, cleric: 6, archer: 5, scythe: 5 };
const play = (a, anim) => { a.anim = anim; a.at = V.t; };
function frameOf(a) { // -> image, cell, frame, feet row
  const age = V.t - a.at, hero = a.kind === 'hero', seq = n => Math.min(FR[a.kind][n].length - 1, age / 65 | 0);
  if (hero) {
    if (a.anim === 'wind' || a.anim === 'strike') return ['hero/' + a.id + '-action', 64, FR.hero[a.anim][seq(a.anim)], 60];
    const f = a.anim === 'hurt' ? HURT[a.id] : a.anim === 'cast' ? CAST[a.id] : a.still ? 0 : (V.t + a.seed) / 420 & 1;
    return ['hero/' + a.id + '-battle', 32, f, 31];
  }
  if (a.anim !== 'idle') return ['mon/' + a.id, 64, FR.mon[a.anim][seq(a.anim)], 60];
  const f = (V.t + a.seed) % 3600; return ['mon/' + a.id, 64, a.frozen ? 0 : f < 130 ? 4 : ((V.t + a.seed) / 190 | 0) % 4, 60];
}
const [tint, tx] = mk(64, 64);
function drawActor(a) {
  if (a.gone) return;
  const [src, c, f, feet] = frameOf(a), i = im(src), jit = a.jit > V.now ? ((V.now / 28 | 0) & 1 ? 2 : -2) : 0, x = Math.round(a.x + a.ox) + jit, y = Math.round(a.y + a.oy); if (!i) return;
  lx.fillStyle = 'rgba(16,12,40,.38)'; const sw = a.boss ? 20 : 11; for (const [d, w] of [[-1, sw - 3], [0, sw], [1, sw - 3]]) lx.fillRect(x - w, Math.round(a.y) + d, w * 2, 1);
  for (const g of a.ghosts || []) { const al = 1 - (V.t - g.t) / 240; if (al > 0) { lx.globalAlpha = al * .5; blit(i, c, f, g.x - c / 2, y - feet, g.c); } }
  lx.globalAlpha = a.alpha; lx.drawImage(i, f * c, 0, c, c, x - c / 2, y - feet, c, c);
  if (a.frozen) { lx.globalAlpha = .55; blit(i, c, f, x - c / 2, y - feet, '#8fe6ff'); }
  lx.globalAlpha = 1;
}
function silh(a, col, al = 1, grow = 0) { // solid shape of an actor, drawn over the effects
  if (a.gone) return; const [src, c, f, feet] = frameOf(a), i = im(src); if (!i) return; const jit = a.jit > V.now ? ((V.now / 28 | 0) & 1 ? 2 : -2) : 0, x = Math.round(a.x + a.ox) + jit - c / 2, y = Math.round(a.y + a.oy) - feet; lx.globalAlpha = al;
  if (grow) for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) blit(i, c, f, x + p, y + q, col); else blit(i, c, f, x, y, col); lx.globalAlpha = 1;
}
function blit(i, c, f, dx, dy, col) { tx.globalCompositeOperation = 'source-over'; tx.clearRect(0, 0, 64, 64); tx.drawImage(i, f * c, 0, c, c, 0, 0, c, c); tx.globalCompositeOperation = 'source-in'; tx.fillStyle = col; tx.fillRect(0, 0, 64, 64); lx.drawImage(tint, 0, 0, c, c, Math.round(dx), Math.round(dy), c, c); }
async function dash(a, x, y, ms, col) {
  const x0 = a.ox, y0 = a.oy; a.ghosts = []; let last = -1;
  await tween(ms, t => { a.ox = x0 + (x - x0) * t; a.oy = y0 + (y - y0) * t; if (col && t - last > .14) { last = t; a.ghosts.push({ x: Math.round(a.x + a.ox), t: V.t, c: col }); } }, eOut);
}
function shatter(a, cols) { // the sprite breaks into its own pixels
  const [src, c, f, feet] = frameOf(a), i = im(src); a.gone = true; if (!i || V.speed > 20) return;
  const [q, qx] = mk(c, c); qx.drawImage(i, f * c, 0, c, c, 0, 0, c, c); const d = qx.getImageData(0, 0, c, c).data;
  for (let y = 0; y < c; y++) for (let x = 0; x < c; x++) { const p = (y * c + x) * 4; if (d[p + 3] < 99 || (a.boss && (x + y) % 2)) continue;
    PAR.push({ x: a.x + a.ox + x - c / 2, y: a.y + a.oy + y - feet, vx: rnd(-8, 30), vy: rnd(-46, -8), g: -22, dr: .5, c: `rgb(${d[p]},${d[p + 1]},${d[p + 2]})`, s: 1, t: V.t + (feet - y) * 9 + rnd(0, 160), ms: rnd(500, 1100), glow: Math.random() < .25 }); }
}

// ---- weather ----
const WX = { snow: ['#fff', '#cfe4ff'], ember: ['#ffb24d', '#ff6a3a', '#ffe08a'], star: ['#c9b6ff', '#8fe6ff'], glint: ['#8ff0ff', '#fff'] };
const FL = Array.from({ length: 46 }, () => ({ x: Math.random(), y: Math.random(), v: rnd(.03, .1), p: rnd(0, 6), s: Math.random() < .2 ? 2 : 1, c: Math.random() * 3 | 0 }));

let last = 0;
function step(dt) { V.t += dt; for (let i = waits.length - 1; i >= 0; i--) { const w = waits[i]; if (V.t >= w.t) { waits.splice(i, 1); w.r(); } else if (w.up) w.up(); } }
function loop(now) {
  requestAnimationFrame(loop);
  if (V.speed > 20) return; // the test pumps step() itself
  V.now = performance.now(); const real = Math.min(50, now - last); last = now; const dt = V.now < V.stop ? 0 : real * V.ts * V.speed; if (dt) step(dt);
  if (document.body.dataset.scr === 'battle' || V.show) render(dt, real);
}
const LG = {}; // stepped light discs, cached by colour and radius
function disc(c, r) { const k = c + r; if (LG[k]) return LG[k]; const [q, x] = mk(r * 2, r * 2); x.fillStyle = c; for (const [m, a] of [[1, .07], [.8, .11], [.6, .18], [.36, .32]]) { x.globalAlpha = a; for (let y = -r; y < r; y++) { const w = Math.round(Math.sqrt(Math.max(0, (r * m) ** 2 - (y + .5) ** 2))); if (w) x.fillRect(r - w, r + y, w * 2, 1); } } return LG[k] = q; }
let tfm = '';
function render(dt, real = dt) {
  const { w, h } = V, d = dt / 1000, rd = real / 1000, O = 8;
  V.shake = Math.max(0, V.shake - rd * 24); V.flash = Math.max(0, V.flash - rd * 4); V.dim += (V.dimTo - V.dim) * Math.min(1, d * 9); V.zoom += (V.zoomTo - V.zoom) * Math.min(1, d * 10);
  const sh = Math.min(O - 1, V.shake), sx = sh ? Math.round(rnd(-1, 1) * sh) : 0, sy = sh ? Math.round(rnd(-1, 1) * sh) : 0;
  lx.setTransform(1, 0, 0, 1, sx, sy); lx.globalAlpha = 1; lx.globalCompositeOperation = 'source-over'; lx.fillStyle = '#14122b'; lx.fillRect(-O, -O, w + O * 2, h + O * 2); gx.clearRect(0, 0, w, h);
  const bg = V.bg && im(V.bg);
  if (bg) { const s = Math.max(1, (h + O * 2) / bg.height), bw = bg.width * s, sway = calm ? 0 : Math.sin(V.t / 9000) * 14; lx.drawImage(bg, Math.round((w - bw) / 2 + sway), Math.round(h + O - bg.height * s), Math.round(bw), Math.round(bg.height * s)); }
  if (V.dim > .01) { lx.fillStyle = `rgba(10,6,34,${V.dim})`; lx.fillRect(-O, -O, w + O * 2, h + O * 2); }
  const up = V.weather === 'ember', col = WX[V.weather], glow = V.weather !== 'snow', tw = V.weather === 'glint' || V.weather === 'star';
  FL.forEach(f => { f.y += f.v * d * (up ? -1 : 1) * 1.4; if (f.y > 1) f.y = 0; if (f.y < 0) f.y = 1; const c = f.s > 1 && glow ? gx : lx; c.globalAlpha = tw ? .35 + .65 * Math.abs(Math.sin(V.t / 700 + f.p)) : .85; c.fillStyle = col[f.c % col.length]; c.fillRect(Math.round((f.x * w + Math.sin(V.t / 1400 + f.p) * 9 + w) % w), Math.round(f.y * h), f.s, f.s); });
  lx.globalAlpha = gx.globalAlpha = 1;
  for (let i = SPR.length - 1; i >= 0; i--) { const s = SPR[i], age = V.t - s.t0; if (age > s.dur) { SPR.splice(i, 1); continue; } s.x += s.vx * d; s.y += s.vy * d; }
  const vis = s => V.t >= s.t0;
  for (const s of SPR) if (s.back && vis(s)) { drawSpr(lx, s); if (s.glow) drawSpr(gx, s, .5); }
  if (B && B.tg && B.tg.hp > 0 && !B.foeTurn) { const t = B.tg, r = (t.boss ? 23 : 15) + ((V.t / 260 | 0) & 1); lx.fillStyle = '#ffd670'; for (const m of [-1, 1]) { lx.fillRect(t.x + m * r - (m > 0 ? 4 : 0) | 0, t.y - 4 | 0, 4, 1); lx.fillRect(t.x + m * r - (m > 0 ? 1 : 0) | 0, t.y - 4 | 0, 1, 3); lx.fillRect(t.x + m * r - (m > 0 ? 4 : 0) | 0, t.y + 4 | 0, 4, 1); lx.fillRect(t.x + m * r - (m > 0 ? 1 : 0) | 0, t.y + 2 | 0, 1, 3); } }
  const order = [...ACT].sort((p, q) => p.y - q.y); for (const a of order) drawActor(a);
  for (const s of SPR) if (!s.back && vis(s)) { const al = s.fade ? .5 * (1 - (V.t - s.t0) / s.dur) : 1; if (s.glow) drawSpr(gx, s, al); else drawSpr(lx, s, al); }
  for (let i = PAR.length - 1; i >= 0; i--) {
    const p = PAR[i], age = V.t - p.t; if (age < 0) { if (!p.tx) { lx.fillStyle = p.c; lx.fillRect(Math.round(p.x), Math.round(p.y), p.s, p.s); } continue; } if (age > p.ms) { PAR.splice(i, 1); continue; }
    let x = p.x, y = p.y; if (p.tx != null) { const q = eIn(age / p.ms); x += (p.tx - x) * q; y += (p.ty - y) * q; } else { p.vx -= p.vx * p.dr * d; p.vy += (p.g - p.vy * p.dr) * d; p.x += p.vx * d; p.y += p.vy * d; }
    const c = p.glow ? gx : lx; if (age > p.ms * .75 && (i + (age / 40 | 0)) & 1) continue; c.fillStyle = p.c; c.fillRect(Math.round(x), Math.round(y), p.s, p.s);
    if (p.tr) { const v = Math.hypot(p.vx, p.vy) || 1, n = Math.min(p.tr, v / 16 | 0); for (let j = 1; j <= n; j++) c.fillRect(Math.round(x - p.vx / v * j), Math.round(y - p.vy / v * j), 1, 1); }
  }
  for (let i = RING.length - 1; i >= 0; i--) { const r = RING[i], q = (V.t - r.t) / r.ms; if (q > 1) { RING.splice(i, 1); continue; } gx.globalAlpha = 1 - q; gx.strokeStyle = r.c; gx.lineWidth = Math.max(1, r.w * (1 - q)); gx.beginPath(); gx.ellipse(r.x, r.y, r.r * eOut(q) + 1, (r.r * eOut(q) + 1) * (r.flat || 1), 0, 0, 6.3); gx.stroke(); gx.globalAlpha = 1; }
  lx.drawImage(glo, 0, 0);
  // bloom and stepped lights, all at pixel size
  bx1.clearRect(0, 0, b1.width, b1.height); bx1.drawImage(glo, 0, 0, b1.width, b1.height); bx2.clearRect(0, 0, b2.width, b2.height); bx2.drawImage(b1, 0, 0, b2.width, b2.height);
  lx.globalCompositeOperation = 'screen'; lx.imageSmoothingEnabled = true; lx.globalAlpha = .2; lx.drawImage(b1, 0, 0, w, h); lx.globalAlpha = .55; lx.drawImage(b2, 0, 0, w, h); lx.imageSmoothingEnabled = false; lx.globalCompositeOperation = 'lighter';
  for (let i = LIT.length - 1; i >= 0; i--) { const l = LIT[i], q = (V.t - l.t) / l.ms; if (q > 1) { LIT.splice(i, 1); continue; } const r = Math.max(4, l.r / 4 | 0) * 4; lx.globalAlpha = Math.ceil((1 - q) * 4) / 4 * .55; lx.drawImage(disc(l.c, r), Math.round(l.x) - r, Math.round(l.y) - r); }
  lx.globalCompositeOperation = 'source-over'; lx.globalAlpha = 1;
  // attack and hit flashes sit above every effect: solid for the first beat, then a rim that blinks out
  for (const a of order) if (a.flash) { const q = V.t - a.flash; if (q < 60) silh(a, a.flashC || '#fff'); else if (q < 150 && (q / 30 | 0) & 1) silh(a, a.flashC || '#fff', .75); }
  for (let i = GLI.length - 1; i >= 0; i--) { const g = GLI[i], q = (V.t - g.t) / 230; if (q > 1) { GLI.splice(i, 1); continue; } const n = Math.round(16 * Math.sin(q * Math.PI)), m = n >> 2, x = Math.round(g.x), y = Math.round(g.y); lx.fillStyle = g.c; lx.fillRect(x - n, y, n * 2 + 1, 1); lx.fillRect(x, y - n, 1, n * 2 + 1); lx.fillStyle = '#fff'; lx.fillRect(x - m * 2, y - 1, m * 4 + 1, 3); lx.fillRect(x - 1, y - m * 2, 3, m * 4 + 1); lx.fillRect(x - m, y - m, m * 2 + 1, m * 2 + 1); }
  if (V.imp) { const p = V.imp, q = V.now - p.t; if (q > 130) V.imp = null; else { const inv = q < 45; lx.fillStyle = inv ? '#fff6e0' : '#120e2e'; lx.fillRect(-O, -O, w + O * 2, h + O * 2); lx.fillStyle = inv ? '#120e2e' : p.c;
    for (let i = 0; i < 26; i++) { const a = p.a + i * .2417 + (i % 3) * .05, r0 = 26 + (i * 37 % 23), wd = .018 + (i * 13 % 5) * .008; lx.beginPath(); lx.moveTo(p.x + Math.cos(a) * r0, p.y + Math.sin(a) * r0); lx.lineTo(p.x + Math.cos(a - wd) * 400, p.y + Math.sin(a - wd) * 400); lx.lineTo(p.x + Math.cos(a + wd) * 400, p.y + Math.sin(a + wd) * 400); lx.fill(); }
    for (const a of order) if (a.kind === 'hero' || p.who.includes(a)) silh(a, inv ? '#120e2e' : p.who.includes(a) ? '#ffffff' : p.c); } }
  for (let i = NUM.length - 1; i >= 0; i--) { const n = NUM[i], a = V.t - n.t, life = n.word ? 950 : n.big ? 1000 : 780; if (a < 0) continue; if (a > life) { NUM.splice(i, 1); continue; } if (a > life - 160 && (a / 40 | 0) & 1) continue;
    const s = (n.big ? 2 : 1) + (a < 55 && !n.word && !n.icon ? 1 : 0), T = a / 1000, hop = n.word ? 14 * eOut(Math.min(1, a / 300)) : T < .42 ? 26 * Math.sin(T / .42 * Math.PI * .82) : 26 * Math.sin(.82 * Math.PI) - 0 + 5 * Math.abs(Math.sin((T - .42) * 9)) * Math.max(0, 1 - (T - .42) * 3), W = n.s.width * s, H = n.s.height * s, x = Math.round(n.x + n.vx * T - W / 2 + (n.icon ? 6 : 0)), y = Math.round(n.y - hop - H / 2);
    lx.drawImage(n.s, x, y, W, H); if (n.icon) lx.drawImage(ICV[n.icon], x - 12, y + (H - 11 >> 1)); }
  lx.setTransform(1, 0, 0, 1, 0, 0); if (V.flash > .02) { lx.globalAlpha = Math.ceil(V.flash * 5) / 5; lx.fillStyle = V.flashC; lx.fillRect(0, 0, w, h); lx.globalAlpha = 1; }
  const z = V.zoom, nt = Math.abs(z - 1) < .004 ? 'none' : `translate(${(V.zx - V.zx * z) * V.css}px,${(V.zy - V.zy * z) * V.css}px) scale(${z})`; if (nt !== tfm) cv.style.transform = document.getElementById('huds').style.transform = tfm = nt;
}

// ---- sound ----
const SND = { on: true, buf: {} }; let ac, mus;
try { SND.on = localStorage.antlerSnd !== '0'; } catch {}
function audioOn() { if (ac) { if (ac.state === 'suspended') ac.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ac = new C(); if (mus && SND.on) mus.play().catch(() => {}); }
async function sfx(n, vol = .5, rate = 1) {
  if (!SND.on || !ac || V.speed > 20) return; let b = SND.buf[n];
  if (!b) b = SND.buf[n] = fetch(`a/snd/${n}.mp3`).then(r => r.arrayBuffer()).then(a => ac.decodeAudioData(a)).then(d => SND.buf[n] = d).catch(() => null);
  b = await b; if (!b) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.playbackRate.value = rate * rnd(.96, 1.04); g.gain.value = vol; s.connect(g).connect(ac.destination); s.start();
}
function music(n) { if (mus && mus.n === n) return; if (mus) mus.pause(); mus = new Audio(`a/snd/${n}.mp3`); mus.n = n; mus.loop = true; mus.volume = .32; if (SND.on && ac) mus.play().catch(() => {}); }
function toggleSnd() { SND.on = !SND.on; try { localStorage.antlerSnd = SND.on ? '1' : '0'; } catch {} if (mus) SND.on ? mus.play().catch(() => {}) : mus.pause(); return SND.on; }
