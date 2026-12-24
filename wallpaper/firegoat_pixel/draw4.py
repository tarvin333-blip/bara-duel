"""Fire goat, version 4: as version 3, but clouds and plants are one continuous mass, fur hangs over every joint, flames are flowing tongues.
Few shades, long pulls. Each surface owns 4-6 colours; a stroke is one upright strip that keeps its colour until the light really changes.
python3 draw4.py out.png [scale]   canvas 540x1170, x2 = 1080x2340   (pose polygons come from draw.py)"""
import sys
import numpy as np, cv2
from draw import hx, T, P, S, bump
K = 2; W, H = 540, 1170; yy, xx = np.mgrid[:H, :W].astype(np.float32); J = np.zeros((H, W, 3), np.uint8)
X, Y = xx / K, yy / K                                                        # coarse coordinates (270x585), used for the layout
def col(ramp, v): return ramp[np.clip(np.floor(v * len(ramp)), 0, len(ramp) - 1).astype(int)]
def sm(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.float32(p) * K))], 1); return m > 0
def rect(x, y, w, h, c): J[max(0, int(y * K)):max(0, int((y + h) * K)), max(0, int(x * K)):max(0, int((x + w) * K))] = c
def runs(q): e = np.flatnonzero(np.r_[True, q[1:] != q[:-1], True]); return e[:-1], e[1:]
def pull(ramp, v, m, w=(4, 12), mn=16, jit=.05, still=.5, seed=0):
    """paint mask m in upright strips: one colour per run, short runs swallowed by the longer neighbour; `still` = share of strips without an offset (keeps big calm masses)"""
    v = np.broadcast_to(v, (H, W)); r = np.random.default_rng(seed); n = len(ramp); xs = np.flatnonzero(m.any(0)); x = xs[0]; done = np.zeros((H, W), bool)
    while x <= xs[-1]:
        b = int(r.integers(w[0], w[1] + 1)); s = slice(x, min(W, x + b)); c = m[:, s]; k = c.mean(1) >= .5; x += b
        if not k.any(): continue
        f = (v[:, s] * c).sum(1) / np.maximum(1, c.sum(1)) + (0 if r.random() < still else r.uniform(-jit, jit))
        for a0, a1 in zip(*runs(k)):
            if not k[a0]: continue
            q = np.clip(np.floor(f[a0:a1] * n), 0, n - 1).astype(int)
            while True:
                i, j = runs(q); L = j - i
                if len(L) < 2 or L.min() >= mn: break
                t = int(L.argmin()); u = t - 1 if t == len(L) - 1 or (t > 0 and L[t - 1] >= L[t + 1]) else t + 1; q[i[t]:j[t]] = q[i[u]]
            J[a0:a1, s] = ramp[q][:, None]; done[a0:a1, s] = True
    return done
def run_down(m, n, l=(16, 60), w=(2, 4), up=.3, seed=0):
    """second pass: where two shades meet, the brush drags one of them on over the other in a thin, long line"""
    r = np.random.default_rng(seed); g = m[:-1] & m[1:] & (J[:-1] != J[1:]).any(2); ys, xs = np.nonzero(g)
    if not len(xs): return
    for i in r.integers(0, len(xs), n):
        x, y, b, k = xs[i], ys[i], int(r.integers(w[0], w[1] + 1)), int(r.integers(l[0], l[1] + 1)); u = r.random() < up; y0, y1 = (max(0, y - k), y + 1) if u else (y + 1, min(H, y + 1 + k)); c = J[y + 1 if u else y, x].copy()
        if m[y0:y1, x:x + b].mean() > .97: J[y0:y1, x:x + b] = c
def strips(w, seed, lo=-1., hi=1.):                                          # one random value per strip, full height
    r = np.random.default_rng(seed); o = np.zeros(W, np.float32); x = 0
    while x < W: b = int(r.integers(w[0], w[1] + 1)); o[x:x + b] = r.uniform(lo, hi); x += b
    return o
def dabs(w, h, n, seed):
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for x, y, i, j, v in zip(r.integers(-w[1], W, n), r.integers(-h[1], H, n), r.integers(w[0], w[1] + 1, n), r.integers(h[0], h[1] + 1, n), r.uniform(-1, 1, n)): a[max(y, 0):max(y + j, 0), max(x, 0):max(x + i, 0)] = v
    return a
DB = dabs((8, 26), (4, 12), 5000, 4)
SKY = hx('1590ad 1ea5b9 2fb9c3 4cc9ca'); CLOUD = hx('97aee6 bccdf1 fbf8e6')
ROCK = hx('1f1849 2d2a6c 3a4690 4a6cb4 6fa4d4'); SUN = hx('8c2f54 d24a4c f4803a ffbe52'); LEAF = hx('14304c 1f5a50 4a9440 9fd02f eef052')
WAT = hx('1f4f9c 2f86c6 58bcdc a9e6ea'); GOAT = hx('1b1446 30256f 5b318a b5446c f0763a'); COOL = hx('23418f 3a74bf'); FIRE = hx('b52c50 f0562e ff9a2c ffd84a'); GOLD = hx('7a3140 c9692c f5a832 ffdd6a fff4c0'); DARK = ROCK[0]

# ---- sky and clouds: flat areas, only their borders are broken
J[:] = col(SKY, .05 + .80 * (Y / 400) + .030 * DB)
Xb, Yb = (xx // 6) * 3 + 1.5, (yy // 4) * 2 + 1.                         # cloud light is read on small blocks, so borders step
def fbm(seed, sizes=(70, 30, 13), amps=(1., .55, .3)):
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for z, k in zip(sizes, amps): a += k * cv2.resize(r.uniform(-1, 1, (H // z + 3, W // z + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return a
def mass(puffs, seed, warp, blk, soft):
    """one body out of many puffs: a shared height field, bent by noise, lit from the upper right; read on small blocks"""
    bx, by = blk; px = lambda a: a[(yy.astype(int) // by) * by, (xx.astype(int) // bx) * bx]; n1, n2 = fbm(seed), fbm(seed + 50); Xw, Yw = X + warp * n1, Y + warp * .8 * n2; h = np.zeros((H, W), np.float32)
    for x, y, q, *b in puffs: e = np.clip(1 - ((Xw - x) / q) ** 2 - ((Yw - y) / (q * .86)) ** 2, 0, 1); h = np.maximum(h, (e > 0) * (q * np.sqrt(e) + (b[0] if b else 0)))
    m = h > .5; g = sm(h, soft); gy, gx = np.gradient(g); gx, gy = -gx * K, -gy * K; n = np.sqrt(gx * gx + gy * gy + 1); return px(m), px((gx * .45 - gy * .68 + .42) / n)
def cloud(puffs, seed, lo=0., flat=None):
    r = np.random.default_rng(seed); k = list(puffs)
    for x, y, q in puffs:
        for a in r.uniform(np.pi * .95, np.pi * 2.05, 11): z = q * r.uniform(.22, .52); k.append((x + q * .86 * np.cos(a), y + q * .72 * np.sin(a), z))
        if q > 20:
            for a, d in zip(r.uniform(0, 2 * np.pi, 9), r.uniform(.1, .75, 9)): k.append((x + q * d * np.cos(a), y + q * d * np.sin(a) * .8, q * r.uniform(.24, .42), q * np.sqrt(1 - d * d) * .72))
    bigc = puffs[0][2] > 20; m, l = mass(k, seed, 3.6 if bigc else 1.8, (1, 1), 5.); top = min(y - q for x, y, q in puffs); v = .24 + .90 * l - lo + .13 * fbm(seed + 9, (54, 22), (1., .7)) - .14 * np.clip((Y - top) / 170, 0, 1)
    if flat: m &= Y < flat + 1.4 * fbm(seed + 3, (24, 10), (1., .6))
    m = pull(CLOUD, v, m, (7, 20) if bigc else (5, 12), 12 if bigc else 5, .05, .4, seed)               # cream and lavender slabs with stair-stepped rims
    lit = m & (J == CLOUD[2]).all(2); shade = m & ~lit; band = lambda a, b, d: np.nonzero(a & (cv2.dilate(b.astype(np.uint8), np.ones((d, d))) > 0))
    for (ys, xs), c, n, w, h in ((band(shade, lit, 17), CLOUD[2], 24, (4, 9), (12, 40)), (band(lit, shade, 21), CLOUD[1], 22, (4, 10), (10, 32)), (band(~m & (yy < 640), lit, 15), CLOUD[2], 7, (3, 5), (12, 30)), (band(shade, lit, 13), CLOUD[2], 10, (12, 28), (4, 7))):   # slivers, holes, loose bits beside the rim
        if len(xs):
            for i in r.integers(0, len(xs), n if bigc else n // 9): a, b = int(r.integers(*w)), int(r.integers(*h)) // (1 if bigc else 2); J[ys[i]:ys[i] + b, xs[i]:xs[i] + a] = c
cloud([(4, 246, 46), (46, 300, 42), (0, 332, 60), (72, 352, 46)], 5); cloud([(264, 200, 54), (232, 260, 42), (272, 300, 62), (206, 336, 42), (250, 352, 54)], 8); cloud([(26, 76, 12), (42, 72, 14), (58, 80, 9)], 9, .02, 84); cloud([(208, 46, 9), (226, 42, 14), (246, 48, 11)], 12, .02, 55); cloud([(140, 366, 36), (96, 372, 36), (184, 372, 36), (40, 384, 32), (236, 384, 32)], 13, .16)
for x, y, w in ((60, 118, 4), (66, 115, 3), (204, 122, 4), (92, 97, 3), (188, 88, 3)): rect(x, y, w, 1, CLOUD[2])

# ---- far rocks, then the cliff: a handful of tall planes, each nearly one colour
for x0, x1, top, sd in ((-20, 16, 376, 1), (12, 32, 392, 4), (254, 290, 362, 2), (238, 260, 386, 3)): t = top + 12 * strips((12, 28), 40 + sd); m = (X > x0) & (X < x1) & (Y > t); pull(hx('6c9bd8 88b6e4 a3cdef'), .3 + .5 * (Y - top) / 200, m, (8, 20), 60, .15, .5, 40 + sd)
L_, R_ = 5 + 3 * strips((10, 24), 22) + .10 * np.clip(Y - 450, 0, None), 266 + 3 * strips((10, 24), 23) - .10 * np.clip(Y - 450, 0, None)
rock = (X > L_) & (X < R_) & (Y > 408); pl = strips((26, 64), 27); drip = strips((4, 14), 28)
v = .30 + .15 * pl + .62 * np.clip((Y - 500 - 26 * drip) / 85, 0, 1); rock = pull(ROCK, v, rock, (4, 14), 44, .10, .55, 50); run_down(rock, 420, (30, 110), (2, 5), .4, 52)
for x, w, y0, y1, k in ((61, 15, 424, 500, 0), (188, 8, 426, 470, .1), (197, 7, 424, 520, -.12), (238, 6, 428, 480, .1), (256, 9, 418, 505, 0), (14, 9, 428, 476, .1)):   # sunlit faces: solid, bottoms pulled out to uneven lengths
    m = (X >= x) & (X < x + w) & (Y > y0) & (Y < y1 + 22 * strips((4, 10), int(x))); m = pull(SUN, .80 + k - .62 * (Y - y0) / (y1 - y0), m, (4, 10), 34, .10, .5, int(x)); run_down(m, 16, (20, 60), (2, 4), .2, int(x))

# ---- pool and falls
pool = ((X - 135) / 132) ** 2 + ((Y - 404) / 22) ** 2 < 1; pool = pull(WAT, .30 + .56 * np.clip((409 - Y) / 24, 0, 1) + .07 * strips((8, 22), 33), pool, (6, 16), 8, .12, .5, 51); run_down(pool, 90, (6, 18), (2, 5), .3, 53)
for x0, x1, sd in ((30, 60, 31), (206, 236, 32), (79, 86, 34), (245, 250, 36)):
    big = x1 - x0 > 12; m = (X >= x0) & (X < x1) & (Y > 410) & (Y < (586 if big else 505 + 20 * strips((4, 8), sd))); f = .52 + .30 * strips((6, 18), sd) + .16 * np.clip((424 - Y) / 14, 0, 1) + .22 * np.clip((Y - 520 - 30 * strips((4, 12), sd + 9)) / 60, 0, 1); m = pull(WAT, f, m, (4, 12), 60, .10, .6, sd); run_down(m, 60 if big else 6, (40, 150), (2, 4), .4, sd)

# ---- arch and chalice
CX, FT = 135, 528
def arch(hw, top, bot): return (np.abs(X - CX) < hw) & (Y > top + hw * (1 - np.sqrt(np.clip(1 - (np.abs(X - CX) / hw) ** 2, 0, 1)))) & (Y < bot)
o = arch(39, 446, 546); pull(ROCK[1:], .60 + .10 * strips((8, 16), 61), o & (X < CX + 1), (8, 16), 30, .08, .6, 61); pull(SUN, .84 - .50 * np.clip((Y - 462) / 78, 0, 1), o & (X >= CX + 1), (6, 14), 30, .10, .5, 62); run_down(o, 40, (14, 44), (2, 4), .3, 66)
inn = arch(28, 457, 541); gl = np.exp(-(((X - CX) / 21) ** 2 + ((Y - 505) / 34) ** 2)); pull(hx('1a1340 2b1f5a 5e2560 a23a58'), .06 + .74 * gl, inn, (6, 14), 26, .07, .5, 63); run_down(inn, 40, (16, 50), (2, 4), .5, 65)
st = (np.abs(X - CX) < 19) & (Y >= FT) & (Y < 547); pull(SUN, np.where(X < CX - 4, .36, .62) - .16 * (Y > 538), st, (8, 14), 12, .04, .7, 64); rect(CX - 19, FT, 38, 2, SUN[3])
for a, b, w in ((-42, -34, 17), (-34, -30, 16), (-30, -26, 14), (-26, -22, 10), (-22, -19, 5), (-19, -14, 2), (-14, -11, 4), (-11, -6, 2), (-6, -3, 6), (-3, 0, 11)):
    for u0, u1, c in ((-1, -.66, 2), (-.66, -.18, 4 if a > -40 and a < -26 else 3), (-.18, .34, 2), (.34, .76, 1), (.76, 1, 0 if a > -34 else 1)): rect(CX + w * u0, FT + a, max(.5, w * (u1 - u0)), b - a, GOLD[c])
for dy, a in ((-44, 11), (-43, 15), (-42, 16), (-41, 15), (-40, 11)): rect(CX - a, FT + dy, 2 * a, 1, GOLD[1] if dy < -42 else DARK)                                             # the mouth is a dark plane; only its far lip catches light
rect(CX + 1, FT - 42, 12, 2, FIRE[1]); rect(CX + 4, FT - 42, 6, 1, FIRE[3]); rect(CX - 1, FT - 34, 2, 9, GOLD[4]); rect(CX - 4, FT - 31, 8, 2, GOLD[4])

# ---- goat
GA = np.zeros((H, W), bool); FF = np.zeros((H, W), bool)
def big(c): return cv2.resize(c.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
def part(names, off=0., bumps=(), w=(3, 8), mn=14, seed=0, cool=.30, jit=.05, s=6., nd=20, ld=(8, 30), fall=0., nw=.52):
    m = np.zeros((H, W), bool)
    for n in names: m |= poly(T(P[n]))
    h = np.sqrt(np.minimum(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) / K, 18)) * 3.2
    for b in bumps: h = h + 3.2 * b[4] * big(bump(*b[:4]))
    gy, gx = np.gradient(sm(h, s)); gy, gx = gy * K, gx * K; n = np.sqrt(gx * gx + gy * gy + 1); f = .33 + off + nw * (-gx * .50 + gy * .85) / n + fall * (.5 - np.clip((Y - 262) / 82, 0, 1))
    if fall: f = np.maximum(f, .86 - .46 * np.clip((np.cumsum(m, 0) - 12) / 44, 0, 9))    # the back always catches the fire
    m = pull(GOAT, f, m, w, mn, jit, .55, seed); c = sm((gx / n > cool) | (gy / n < -.45), 4) > .5; c &= m & (f < .52)
    if c.sum() > 120: pull(COOL, .35 + .5 * np.clip(gx / n, 0, 1), c, w, mn, .10, .6, seed + 500)
    run_down(m, nd, ld, (2, 3), .25, seed); GA[m] = True; return m
def blunt(name, i, k): p = np.float32(P[name]); a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; ub, uc = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); P[name] = [*map(tuple, p[:i]), tuple(b + ub * k), tuple(b + uc * k), *map(tuple, p[i + 1:])]
for a in (('hornN', 9, 26), ('hornF', 9, 20), ('ear', 4, 8), ('earF', 0, 10), ('beard', 5, 14)): blunt(*a)
def horn(name, off, seed): m = poly(T(P[name])); gy, gx = np.gradient(sm(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5), 2.5)); pull(hx('4a2a63 a34a50 ee9038 ffd25c'), .50 + off + .46 * gy, m, (4, 7), 5, .06, .6, seed); GA[m] = True
def fire(x, y, w, h, seed, n=5, lean=.10, foot=0.):
    """tongues that sway and share one body: hot low and in the middle, cooling to the rim; read in narrow strips, tips blunt"""
    r = np.random.default_rng(seed); (x, y), = T([(x, y)]); x *= K; y *= K; w *= S * K; h *= S * K; v = np.zeros((H, W), np.float32); ys = np.arange(max(0, int(y - h * 1.1)), min(H, int(y + .12 * h + 6)))
    for i in range(n):
        u = 0 if n == 1 else -1 + 2 * (i + r.uniform(.2, .8)) / n; hh = h * (1 - .62 * abs(u) ** 1.5) * r.uniform(.72, 1.); ww = w * (1.25 / n ** .72) * r.uniform(.85, 1.15); x0 = x + u * w * .86; ph, am = r.uniform(0, 6), ww * r.uniform(.25, .5); fy = y - foot * h * abs(u) ** 1.5 + r.uniform(-.03, .03) * h
        for yy_ in ys:
            t = (fy - yy_) / hh
            if t > 1 or t < -.14: continue
            tt = max(t, 0); hw = ww * (1 - tt) ** .62 * (1 + .30 * np.sin(np.pi * min(1, tt * 1.7))) * (1 if t > 0 else max(.1, 1 + t * 6.5)); cx = x0 + am * np.sin(ph + tt * 4.6) * tt - u * w * .30 * tt + lean * hh * tt * tt
            if hw < 2.5: hw = 2.5
            d = np.abs(xx[0] - cx) / hw; k = d < 1; v[yy_, k] = np.maximum(v[yy_, k], (.94 - .74 * tt - .42 * d[k] ** 1.6 * (.5 + tt)))
    m = v > .02; p = pull(FIRE, np.clip(sm(v, 1.2), .03, 1), m, (2, 6), 5, .07, .5, seed); FF[p] = True; run_down(p, int(w * h / 260), (5, 16), (2, 3), .7, seed)
    for _ in range(int(2 + h / 40)): a, b = x + r.uniform(-.8, 1.) * w, y - h * r.uniform(.6, 1.35); k = int(r.integers(4, 11)); J[max(0, int(b)):max(0, int(b) + k), int(a):int(a) + int(r.integers(2, 5))] = FIRE[r.integers(1, 4)]
def hang(m, x0, x1, lo, hi, seed, up=4, dens=.9, clip=None):
    """fur over a joint: strands picked up just inside the lower edge of m and pulled on past it, long and short in groups"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6, 2); x = int(T([(x0, 0)])[0][0] * K); x1 = int(T([(x1, 0)])[0][0] * K)
    while x < x1:
        b = int(r.integers(2, 6)); c = np.flatnonzero(m[:, x])
        if len(c) and r.random() < dens:
            e = c.max() - int(r.integers(2, up + 3)); k = J[e, x + b // 2 if m[e, min(W - 1, x + b // 2)] else x].copy(); g = .5 + .30 * np.sin(x / 9 + ph[0]) + .20 * np.sin(x / 4 + ph[1]); n = int((lo + (hi - lo) * g) * r.uniform(.65, 1.15)); q = np.zeros((H, W), bool); q[e:c.max() + n, x:x + b] = True
            if clip is not None: q &= clip
            J[q] = k; GA[q] = True
        x += b
horn('hornF', -.20, 71); part(['earF'], 0, seed=72); part(['legFF'], -.12, seed=73, cool=2, w=(4, 8), mn=20); part(['legHF'], -.12, seed=74, cool=2, w=(4, 8), mn=20); part(['tail'], .06, seed=75)
fire(690, 1092, 74, 150, 81, 5); fire(776, 1096, 84, 300, 105, 6); fire(850, 1140, 46, 190, 83, 4)
part(['legHN'], .02, seed=76, w=(3, 7), mn=20); part(['legFN'], .02, seed=77, w=(3, 7), mn=20)
bm = part(['body'], .10, [(468, 1210, 80, 140, 6), (786, 1200, 92, 140, 7), (630, 1150, 170, 110, 8), (385, 1090, 62, 120, 4)], (3, 10), 15, 78, .40, .07, 9., 260, (16, 64), .62, .34)
hang(bm, 385, 560, 6, 46, 101, 14); hang(bm, 560, 735, 1, 12, 108, 8); hang(bm, 735, 905, 6, 46, 109, 14)                                            # belly and thigh fur falls over the tops of the legs
bd = part(['beard'], .02, seed=79, w=(2, 5)); hang(bd, 230, 290, 2, 18, 102)
hd = part(['head'], .08, [(300, 985, 66, 66, 5), (222, 1050, 42, 36, 4)], (3, 6), 9, 80, .46, .04, 6., 18, (5, 16)); hang(hd, 292, 398, 10, 52, 103, 16, .8, bm | hd); hang(hd, 240, 292, 2, 14, 104, 6, .7)
horn('hornN', .04, 84); er = part(['ear'], .06, seed=85, mn=8, w=(2, 5)); J[poly(T([(372, 944), (404, 914), (408, 924), (396, 942), (376, 954)]))] = SUN[0]
nk = bm & (Y < 330) & ~hd & ~er; run_down(nk, 130, (18, 70), (2, 4), .1, 106)
def at(x, y): return T([(x, y)])[0]
a, b = at(268, 972)
for dx, dy, w in ((0, 0, 3), (3, 1.5, 3), (6, 2.5, 5), (11, 1.5, 3), (14, 0, 2)): rect(a + dx, b + dy, w, 2, GOAT[0])
for x, y, w in ((200, 1040, 3), (200, 1068, 7), (224, 1062, 5)): a, b = at(x, y); rect(a, b, w, 1.5, GOAT[0])
fire(632, 1368, 62, 220, 91, 5, .02, .22); fire(362, 1300, 34, 190, 92, 3, -.05, .2); fire(552, 852, 16, 90, 95, 2); fire(918, 1206, 22, 90, 96, 2); fire(866, 1576, 24, 170, 93, 3, .05, .1); fire(506, 1568, 20, 140, 94, 3, .05, .1)
ng = (bm & ~hd & ~er | FF) & (Y > 268); run_down(ng & (sm(FF, 12) > .06), 170, (8, 30), (2, 3), .2, 107)                               # fire and fur are dragged into each other

# ---- reflection: the legs simply run on down into the water
r = np.random.default_rng(98); x = 0; RF = np.zeros((H, W), bool)
while x < W:
    b = int(r.integers(5, 12)); c = GA[:, x:x + b].mean(1) > .5
    if c.any() and np.flatnonzero(c).max() > 780: foot = np.flatnonzero(c).max(); q = np.zeros((H, W), bool); q[foot + 1:foot + int(r.integers(16, 44)), x:x + b] = True; q &= pool; J[q] = hx('24499a')[0]; RF |= q
    x += b
z = pool & ~RF & (Y > 408 + 5 * strips((8, 20), 97)); J[z & (J == WAT[2]).all(2)] = WAT[1]
for x, y, w in ((407, 1590, 7), (473, 1602, 9), (686, 1576, 7), (840, 1594, 8)): a, b = at(x, y); rect(a - w, b + 1, w - 1, 1.5, WAT[3]); rect(a + 2, b + 2, w - 2, 1.5, WAT[3])

# ---- plants: a dark mass, a middle mass, light caps; vines are single long pulls
def plants(puffs, seed, off=0.):
    r = np.random.default_rng(seed); k = []
    for x, y, q in puffs:
        k.append((x, y, q))
        for a in r.uniform(0, 2 * np.pi, 7): z = q * r.uniform(.3, .55); k.append((x + q * .9 * np.cos(a), y + q * .7 * np.sin(a), z))
    m, l = mass(k, seed, 2.8, (1, 1), 2.4); v = .10 + off + .74 * l + .15 * fbm(seed + 9, (30, 12), (1., .7)); m = pull(LEAF, v, m, (4, 11), 5, .07, .35, seed); ys, xs = np.nonzero(m); n = len(xs)
    for i in r.integers(0, n, n // 130):                                      # steps on the rim and flat caps catching the light
        x, y = xs[i], ys[i]; flat = r.random() < .45; w, h = (int(r.integers(8, 20)), int(r.integers(3, 6))) if flat else (int(r.integers(3, 7)), int(r.integers(7, 18))); J[max(0, y - h // 2):y + h // 2 + 1, max(0, x - w // 2):x + w // 2 + 1] = col(LEAF, np.float32(v[y, x] + r.uniform(-.08, .16)))
    return m
def vines(m, x0, x1, seed, lo, hi):
    """hanging growth: strips that start inside the leaves, lengths rising and falling together"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6, 3); x = int(x0 * K)
    while x < x1 * K:
        b = int(r.integers(2, 6)); c = np.flatnonzero(m[:, min(W - 1, max(0, x))]); wv = .5 + .28 * np.sin(x / 17 + ph[0]) + .22 * np.sin(x / 7 + ph[1])
        if len(c) and r.random() < .80:
            y = c.max() - 5; n = int((lo + (hi - lo) * wv ** 1.7) * K * r.uniform(.6, 1.1)); d = int(r.choice([0, 1, 1, 2])); J[y:y + n, max(0, x):x + b] = LEAF[d]
            if r.random() < .5: J[y:y + int(n * r.uniform(.3, .65)), max(0, x):x + b] = LEAF[d + 1]
        x += b + int(r.random() < .3) * 3
r = np.random.default_rng(60); lip = [(x + r.uniform(-2, 2), 432 + r.uniform(-2, 2), r.uniform(6, 11)) for x in range(66, 206, 8) if not 78 < x < 86]
m = plants(lip, 60, -.02); vines(m, 62, 104, 61, 8, 46); vines(m, 104, 166, 62, 3, 14); vines(m, 166, 206, 63, 8, 46)
for side, x0, x1, sd in (([(2, 404, 17), (14, 414, 13), (25, 424, 8), (6, 426, 11)], 0, 29, 70), ([(268, 402, 17), (256, 412, 13), (245, 423, 8), (263, 426, 11)], 240, 270, 71)): m = plants(side, sd); vines(m, x0, x1, sd, 8, 50); plants(side[1:], sd + 5, -.02)
plants([(94, 542, 6), (102, 544, 5)], 80, -.14); plants([(170, 544, 6), (179, 543, 7)], 81, -.10)

# ---- star and rune
sx, sy = 143 * K, 132 * K; r = np.random.default_rng(99); HL = hx('2fb9c3 55cbc9 8fdfd2')
for lev, (R, sp) in enumerate(((62, .9), (42, .8), (24, .7))):                 # glow: upright pulls of lighter sky, longest in the middle, thinning out sideways
    x = -R
    while x < R:
        b = int(r.integers(3, 8)); e = (1 - (abs(x + b / 2) / R) ** 1.7); a, c = (R * 1.15 * e * r.uniform(.62, 1.12) for _ in range(2))
        if e > 0 and r.random() < 1.25 - .55 * abs(x) / R * sp: J[int(sy - a):int(sy + c), sx + x:sx + x + b] = HL[lev]
        x += b
def beam(w, h, c): J[sy - h:sy + h, sx - w:sx + w] = c
for w, h, c in ((2, 74, HL[2]), (3, 52, FIRE[3]), (5, 28, FIRE[3]), (3, 38, GOLD[4]), (34, 2, HL[2]), (22, 3, FIRE[3]), (12, 5, FIRE[3]), (15, 3, GOLD[4]), (7, 15, GOLD[4]), (10, 8, GOLD[4])): beam(w, h, c)
for i, c in enumerate((GOLD[4], FIRE[3], FIRE[2], FIRE[1])): rect(138, 166 + (0, 7, 18, 27)[i], 5, (7, 11, 9, 5)[i], c)
for i in range(5): rect(143 + i * 3, 167 + i * 3, 3, 6, (GOLD[4], FIRE[3], FIRE[3], FIRE[2], FIRE[2])[i])
if __name__ == '__main__': k = int(sys.argv[2]) if len(sys.argv) > 2 else 2; cv2.imwrite(sys.argv[1], np.kron(J[..., ::-1], np.ones((k, k, 1), np.uint8)))
