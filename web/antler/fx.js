// Stage renderer. Everything is drawn at true pixel size on a small canvas, then scaled up;
// light (bloom, flashes, numbers) is added on top at screen resolution.
const cv = document.getElementById('stage'), cx = cv.getContext('2d');
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; return [c, x]; };
let [low, lx] = mk(8, 8), [glo, gx] = mk(8, 8), [b1, bx1] = mk(8, 8), [b2, bx2] = mk(8, 8);
const IMG = {}, V = { w: 170, h: 240, k: 2, css: 1, t: 0, ts: 1, speed: 1, shake: 0, dim: 0, dimTo: 0, zoom: 1, zoomTo: 1, zx: 0, zy: 0, flash: 0, flashC: '#fff', bg: null, weather: 'snow', scroll: 0 };
const SPR = [], PAR = [], LIT = [], NUM = [], RING = [], waits = [];
const rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.random() * a.length | 0];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

function load(src) {
  return IMG[src] || (IMG[src] = new Promise(res => { const i = new Image(); i.onload = () => res(IMG[src] = i); i.onerror = () => { console.error('missing ' + src); res(IMG[src] = null); }; i.src = 'a/' + src + '.webp'; }));
}
const im = s => { const i = IMG[s]; if (i === undefined) load(s); return i instanceof Image ? i : null; };

function fit() {
  const r = cv.getBoundingClientRect(); if (!r.width) return;
  const d = Math.min(3, devicePixelRatio || 1), W = Math.round(r.width * d), H = Math.round(r.height * d);
  const k = Math.max(1, Math.floor(W / 145));
  cv.width = W; cv.height = H; V.k = k; V.css = k / d; V.w = Math.ceil(W / k); V.h = Math.ceil(H / k);
  [low, lx] = mk(V.w, V.h); [glo, gx] = mk(V.w, V.h);
  [b1, bx1] = mk(V.w >> 1, V.h >> 1); [b2, bx2] = mk(V.w >> 3, V.h >> 3); bx1.imageSmoothingEnabled = bx2.imageSmoothingEnabled = true;
}

// ---- time ----
const wait = ms => new Promise(r => waits.push({ t: V.t + ms, r }));
function tween(ms, f, ease = t => t) { const t0 = V.t; return new Promise(r => waits.push({ t: t0 + ms, r: () => { f(1); r(); }, up: () => f(ease(Math.min(1, (V.t - t0) / ms))) })); }
const eOut = t => 1 - (1 - t) ** 3, eIn = t => t ** 3;
function hitstop(ms) { if (V.speed < 20) { V.ts = .06; setTimeout(() => V.ts = 1, ms); } }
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
const num = (x, y, txt, c, big) => NUM.push({ x: typeof txt === 'string' && txt.length > 4 ? Math.max(V.w * .17, Math.min(V.w * .83, x)) : x + rnd(-5, 5), y, txt, c, big, t: V.t });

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
  const [src, c, f, feet] = frameOf(a), i = im(src), x = Math.round(a.x + a.ox), y = Math.round(a.y + a.oy); if (!i) return;
  lx.fillStyle = 'rgba(16,12,40,.38)'; const sw = a.boss ? 20 : 11; for (const [d, w] of [[-1, sw - 3], [0, sw], [1, sw - 3]]) lx.fillRect(x - w, Math.round(a.y) + d, w * 2, 1);
  for (const g of a.ghosts || []) { const al = 1 - (V.t - g.t) / 240; if (al > 0) { lx.globalAlpha = al * .5; blit(i, c, f, g.x - c / 2, y - feet, g.c); } }
  lx.globalAlpha = a.alpha; lx.drawImage(i, f * c, 0, c, c, x - c / 2, y - feet, c, c);
  if (a.frozen) { lx.globalAlpha = .55; blit(i, c, f, x - c / 2, y - feet, '#8fe6ff'); }
  const fl = 1 - (V.t - a.flash) / 130; if (a.flash && fl > 0) { lx.globalAlpha = fl; blit(i, c, f, x - c / 2, y - feet, a.flashC || '#fff'); }
  lx.globalAlpha = 1;
  function blit(i, c, f, dx, dy, col) { tx.globalCompositeOperation = 'source-over'; tx.clearRect(0, 0, 64, 64); tx.drawImage(i, f * c, 0, c, c, 0, 0, c, c); tx.globalCompositeOperation = 'source-in'; tx.fillStyle = col; tx.fillRect(0, 0, 64, 64); lx.drawImage(tint, 0, 0, c, c, Math.round(dx), Math.round(dy), c, c); }
}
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
  const dt = Math.min(50, now - last) * V.ts * V.speed; last = now; step(dt);
  if (document.body.dataset.scr === 'battle' || V.show) render(dt);
}
function render(dt) {
  const { w, h } = V, d = dt / 1000;
  V.shake = Math.max(0, V.shake - d * 26); V.flash = Math.max(0, V.flash - d * 3.4); V.dim += (V.dimTo - V.dim) * Math.min(1, d * 9); V.zoom += (V.zoomTo - V.zoom) * Math.min(1, d * 10);
  lx.globalAlpha = 1; lx.fillStyle = '#14122b'; lx.fillRect(0, 0, w, h); gx.clearRect(0, 0, w, h);
  const bg = V.bg && im(V.bg);
  if (bg) { const s = Math.max(1, (h + 4) / bg.height), bw = bg.width * s, sway = calm ? 0 : Math.sin(V.t / 9000) * 14; lx.imageSmoothingEnabled = false; lx.drawImage(bg, Math.round((w - bw) / 2 + sway), Math.round(h - bg.height * s), Math.round(bw), Math.round(bg.height * s)); }
  if (V.dim > .01) { lx.fillStyle = `rgba(10,6,34,${V.dim})`; lx.fillRect(0, 0, w, h); }
  // flakes behind the fighters
  const up = V.weather === 'ember', col = WX[V.weather];
  FL.forEach((f, i) => { f.y += f.v * d * (up ? -1 : 1) * 1.4; if (f.y > 1) f.y = 0; if (f.y < 0) f.y = 1; const x = Math.round((f.x * w + Math.sin(V.t / 1400 + f.p) * 9 + w) % w), y = Math.round(f.y * h); const c = f.s > 1 && V.weather !== 'snow' ? gx : lx; c.globalAlpha = V.weather === 'glint' || V.weather === 'star' ? .35 + .65 * Math.abs(Math.sin(V.t / 700 + f.p)) : .85; c.fillStyle = col[f.c % col.length]; c.fillRect(x, y, f.s, f.s); });
  lx.globalAlpha = gx.globalAlpha = 1;
  for (let i = SPR.length - 1; i >= 0; i--) { const s = SPR[i], age = V.t - s.t0; if (age > s.dur) { SPR.splice(i, 1); continue; } s.x += s.vx * d; s.y += s.vy * d; }
  const vis = s => V.t >= s.t0;
  for (const s of SPR) if (s.back && vis(s)) { drawSpr(lx, s); if (s.glow) drawSpr(gx, s, .5); }
  if (B && B.tg && B.tg.hp > 0 && !B.busy) { const t = B.tg, r = (t.boss ? 23 : 15) + Math.sin(V.t / 200); lx.strokeStyle = '#ffd670'; lx.lineWidth = 1; for (const s of [0, 1, 2, 3]) { lx.beginPath(); lx.ellipse(t.x, t.y, r, r * .32, 0, s * 1.57 + V.t / 900, s * 1.57 + .95 + V.t / 900); lx.stroke(); } }
  for (const a of [...ACT].sort((p, q) => p.y - q.y)) drawActor(a);
  for (const s of SPR) if (!s.back && vis(s)) { const al = s.fade ? .5 * (1 - (V.t - s.t0) / s.dur) : 1; if (s.glow) drawSpr(gx, s, al); else drawSpr(lx, s, al); }
  for (let i = PAR.length - 1; i >= 0; i--) {
    const p = PAR[i], age = V.t - p.t; if (age < 0) { if (!p.tx) { lx.fillStyle = p.c; lx.fillRect(Math.round(p.x), Math.round(p.y), p.s, p.s); } continue; } if (age > p.ms) { PAR.splice(i, 1); continue; }
    let x = p.x, y = p.y; if (p.tx != null) { const q = eIn(age / p.ms); x += (p.tx - x) * q; y += (p.ty - y) * q; } else { p.vx -= p.vx * p.dr * d; p.vy += (p.g - p.vy * p.dr) * d; p.x += p.vx * d; p.y += p.vy * d; }
    const c = p.glow ? gx : lx; if (age > p.ms * .75 && (i + (age / 40 | 0)) & 1) continue; c.fillStyle = p.c; c.fillRect(Math.round(x), Math.round(y), p.s, p.s);
  }
  for (let i = RING.length - 1; i >= 0; i--) { const r = RING[i], q = (V.t - r.t) / r.ms; if (q > 1) { RING.splice(i, 1); continue; } gx.globalAlpha = 1 - q; gx.strokeStyle = r.c; gx.lineWidth = Math.max(1, r.w * (1 - q)); gx.beginPath(); gx.ellipse(r.x, r.y, r.r * eOut(q) + 1, (r.r * eOut(q) + 1) * (r.flat || 1), 0, 0, 6.3); gx.stroke(); gx.globalAlpha = 1; }
  lx.drawImage(glo, 0, 0);
  // to the screen
  const k = V.k, sx = V.shake ? Math.round(rnd(-1, 1) * V.shake) * k : 0, sy = V.shake ? Math.round(rnd(-1, 1) * V.shake) * k : 0;
  cx.setTransform(1, 0, 0, 1, 0, 0); cx.imageSmoothingEnabled = false; cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const z = V.zoom, zx = V.zx * k, zy = V.zy * k; cx.setTransform(z, 0, 0, z, zx - zx * z + sx, zy - zy * z + sy);
  cx.drawImage(low, 0, 0, w * k, h * k);
  bx1.clearRect(0, 0, b1.width, b1.height); bx1.drawImage(glo, 0, 0, b1.width, b1.height); bx2.clearRect(0, 0, b2.width, b2.height); bx2.drawImage(b1, 0, 0, b2.width, b2.height);
  cx.globalCompositeOperation = 'screen'; cx.imageSmoothingEnabled = true; cx.globalAlpha = .22; cx.drawImage(b1, 0, 0, w * k, h * k); cx.globalAlpha = .6; cx.drawImage(b2, 0, 0, w * k, h * k); cx.globalAlpha = 1; cx.globalCompositeOperation = 'lighter';
  for (let i = LIT.length - 1; i >= 0; i--) { const l = LIT[i], q = (V.t - l.t) / l.ms; if (q > 1) { LIT.splice(i, 1); continue; } const g = cx.createRadialGradient(l.x * k, l.y * k, 0, l.x * k, l.y * k, l.r * k); g.addColorStop(0, l.c); g.addColorStop(1, 'transparent'); cx.globalAlpha = (1 - q) * .5; cx.fillStyle = g; cx.fillRect((l.x - l.r) * k, (l.y - l.r) * k, l.r * 2 * k, l.r * 2 * k); }
  cx.globalCompositeOperation = 'source-over'; cx.globalAlpha = 1; cx.textAlign = 'center'; cx.lineJoin = 'round';
  for (let i = NUM.length - 1; i >= 0; i--) { const n = NUM[i], q = (V.t - n.t) / 900; if (q > 1) { NUM.splice(i, 1); continue; }
    const pop = q < .12 ? 1.9 - q / .12 * .9 : 1, fs = (n.big ? 25 : 17) * k * pop, y = (n.y - eOut(q) * 20) * k; cx.globalAlpha = q > .7 ? (1 - q) / .3 : 1; cx.font = `${fs}px "Jersey 10", "Chakra Petch", sans-serif`; cx.lineWidth = 3 * k; cx.strokeStyle = '#1b1636'; cx.strokeText(n.txt, n.x * k, y); cx.fillStyle = n.c; cx.fillText(n.txt, n.x * k, y); }
  cx.setTransform(1, 0, 0, 1, 0, 0); if (V.flash > .01) { cx.globalAlpha = V.flash; cx.fillStyle = V.flashC; cx.fillRect(0, 0, cv.width, cv.height); } cx.globalAlpha = 1;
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
