"""Fire goat, version 3: few shades, long pulls. Each surface owns 4-6 colours; a stroke is one upright strip that keeps its colour until the light really changes.
python3 draw3.py out.png [scale]   canvas 540x1170, x2 = 1080x2340   (pose polygons come from draw.py)"""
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
SKY = hx('1590ad 1ea5b9 2fb9c3 4cc9ca'); CLOUD = hx('7f9fe2 a5c0ec cbdff5 fbf9ee')
ROCK = hx('1f1849 2d2a6c 3a4690 4a6cb4 6fa4d4'); SUN = hx('8c2f54 d24a4c f4803a ffbe52'); LEAF = hx('14304c 1f5a50 4a9440 9fd02f eef052')
WAT = hx('1f4f9c 2f86c6 58bcdc a9e6ea'); GOAT = hx('1b1446 30256f 5b318a b5446c f0763a'); COOL = hx('23418f 3a74bf'); FIRE = hx('b52c50 f0562e ff9a2c ffd84a'); GOLD = hx('7a3140 c9692c f5a832 ffdd6a fff4c0'); DARK = ROCK[0]

# ---- sky and clouds: flat areas, only their borders are broken
J[:] = col(SKY, .05 + .80 * (Y / 400) + .030 * DB)
Xb, Yb = (xx // 6) * 3 + 1.5, (yy // 4) * 2 + 1.                         # cloud light is read on small blocks, so borders step
PT = dabs((22, 70), (10, 28), 1500, 6)[(yy.astype(int) // 4) * 4, (xx.astype(int) // 6) * 6]
def cloud(puffs, seed, lo=0.):
    r = np.random.default_rng(seed); v = np.full((H, W), -9., np.float32); nz = PT * 3
    for x, y, s in puffs:
        k = [(x, y, s)] + [(x + s * np.cos(a) * .75, y + s * np.sin(a) * .6, s * r.uniform(.32, .60)) for a in r.uniform(np.pi * .95, np.pi * 2.05, 8)]
        for cx, cy, q in sorted(k, key=lambda t: -t[2]):
            dx, dy = (X - cx) / q, (Y - cy) / (q * .9); g = np.maximum(np.abs(dx), np.abs(dy)) * .35 + np.hypot(dx, dy) * .72 + nz * .6 / q < 1
            dx, dy = (Xb - cx) / q, (Yb - cy) / (q * .9); v[g] = (.20 + .74 * (dx * .42 - dy * .62 + .62 * np.sqrt(np.clip(1.05 - dx * dx - dy * dy, 0, 1))) - lo - .20 * np.clip((Yb - y) / s, 0, 1.4) + .11 * PT)[g]
    q = np.where(v > -5, 1 + np.clip(np.floor(v * 4), 0, 3), 0).astype(np.uint8)
    for _ in range(3): q = cv2.medianBlur(q, 9)                              # no slivers
    q = np.kron(q[::2, ::2], np.ones((2, 2), np.uint8)); J[q > 0] = CLOUD[np.maximum(q, 1) - 1][q > 0]
cloud([(4, 246, 46), (46, 300, 42), (0, 332, 60), (72, 352, 46)], 5); cloud([(264, 200, 54), (232, 260, 42), (272, 300, 62), (206, 336, 42), (250, 352, 54)], 8); cloud([(28, 74, 14), (50, 80, 11)], 9, .05); cloud([(214, 42, 12), (236, 46, 16)], 12, .05); cloud([(140, 366, 36), (96, 372, 36), (184, 372, 36), (40, 384, 32), (236, 384, 32)], 13, .16)
for x, y, w in ((60, 118, 4), (66, 115, 3), (204, 122, 4), (92, 97, 3), (188, 88, 3)): rect(x, y, w, 1, CLOUD[3])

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
    run_down(m, nd, ld, (2, 3), .25, seed); GA[m] = True
def blunt(name, i, k): p = np.float32(P[name]); a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; ub, uc = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); P[name] = [*map(tuple, p[:i]), tuple(b + ub * k), tuple(b + uc * k), *map(tuple, p[i + 1:])]
for a in (('hornN', 9, 26), ('hornF', 9, 20), ('ear', 4, 8), ('earF', 0, 10), ('beard', 5, 14)): blunt(*a)
def horn(name, off, seed): m = poly(T(P[name])); gy, gx = np.gradient(sm(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5), 2.5)); pull(hx('4a2a63 a34a50 ee9038 ffd25c'), .50 + off + .46 * gy, m, (4, 7), 5, .06, .6, seed); GA[m] = True
def fire(x, y, w, h, seed, gap=0.):
    """standing bars: wide, blunt, 4 colours whose borders run nearly level from bar to bar, so the flame reads as big planes"""
    r = np.random.default_rng(seed); (x, y), = T([(x, y)]); x *= K; y *= K; w *= S * K; h *= S * K; ph = r.uniform(0, 6); a = x - w
    while a < x + w:
        b = int(r.integers(5, 13)); u = (a + b / 2 - x) / w; t = h * (1 - .90 * np.abs(u) ** 2.2) * (.76 + .24 * np.cos(u * 6 + ph)) * r.choice([.55, .78, .92, 1.]); z = y - 12 * u * u + r.integers(-2, 4)
        if t > 8 and r.random() >= gap:
            e = [z, z - t * r.uniform(.26, .36) * (1 - u * u), z - t * r.uniform(.56, .66), z - t * r.uniform(.84, .90), z - t]
            for c in range(4): J[max(0, int(e[c + 1])):int(e[c]), max(0, int(a)):int(a + b)] = FIRE[3 - c]
            FF[max(0, int(z - t)):int(z), max(0, int(a)):int(a + b)] = True
            if r.random() < .16: k = int(r.integers(8, 16)); q = int(z - t - r.integers(8, 26)); J[q - k:q, int(a):int(a) + min(b, 5)] = FIRE[int(r.integers(1, 4))]
        a += b
horn('hornF', -.20, 71); part(['earF'], 0, seed=72); part(['legFF'], -.12, seed=73, cool=2, w=(4, 8), mn=20); part(['legHF'], -.12, seed=74, cool=2, w=(4, 8), mn=20); part(['tail'], .06, seed=75)
fire(676, 1080, 62, 130, 81); fire(772, 1084, 74, 290, 101); fire(842, 1128, 44, 190, 83)
part(['legHN'], .02, seed=76, w=(4, 8), mn=20); part(['legFN'], .02, seed=77, w=(4, 8), mn=20)
part(['body'], .10, [(468, 1210, 80, 140, 6), (786, 1200, 92, 140, 7), (630, 1150, 170, 110, 8), (385, 1090, 62, 120, 4)], (3, 10), 15, 78, .40, .07, 9., 260, (16, 64), .62, .34)
part(['beard'], -.02, seed=79); part(['head'], .08, [(300, 985, 66, 66, 5), (222, 1050, 42, 36, 4)], (3, 6), 9, 80, .46, .03, 6., 12, (5, 12)); horn('hornN', .04, 84); part(['ear'], .06, seed=85, mn=8); m = poly(T([(372, 944), (404, 914), (408, 924), (396, 942), (376, 954)])); J[m] = SUN[0]
def at(x, y): return T([(x, y)])[0]
a, b = at(268, 972)
for dx, dy, w in ((0, 0, 3), (3, 1.5, 3), (6, 2.5, 5), (11, 1.5, 3), (14, 0, 2)): rect(a + dx, b + dy, w, 2, GOAT[0])
for x, y, w in ((200, 1040, 3), (200, 1068, 7), (224, 1062, 5)): a, b = at(x, y); rect(a, b, w, 1.5, GOAT[0])
fire(640, 1378, 62, 200, 91, .18); fire(352, 1322, 36, 130, 92); fire(884, 1500, 26, 150, 93); fire(515, 1548, 22, 90, 94); fire(552, 852, 17, 84, 95); fire(915, 1200, 20, 60, 96)

# ---- reflection: the legs simply run on down into the water
r = np.random.default_rng(98); x = 0; RF = np.zeros((H, W), bool)
while x < W:
    b = int(r.integers(5, 12)); c = GA[:, x:x + b].mean(1) > .5
    if c.any() and np.flatnonzero(c).max() > 780: foot = np.flatnonzero(c).max(); q = np.zeros((H, W), bool); q[foot + 1:foot + int(r.integers(16, 44)), x:x + b] = True; q &= pool; J[q] = hx('24499a')[0]; RF |= q
    x += b
z = pool & ~RF & (Y > 408 + 5 * strips((8, 20), 97)); J[z & (J == WAT[2]).all(2)] = WAT[1]
for x, y, w in ((407, 1590, 7), (473, 1602, 9), (686, 1576, 7), (840, 1594, 8)): a, b = at(x, y); rect(a - w, b + 1, w - 1, 1.5, WAT[3]); rect(a + 2, b + 2, w - 2, 1.5, WAT[3])

# ---- plants: a dark mass, a middle mass, light caps; vines are single long pulls
def bush(x, y, r0, seed, lo=0):
    q = np.random.default_rng(seed)
    for c, n, dx, dy, rr in ((0, 16, 0, .22, 1.), (1, 13, 0, .02, .92), (2, 12, .08, -.18, .85), (3, 7, .2, -.40, .62), (4, 2, .3, -.55, .45)):
        for _ in range(int(n * r0 / 12) + 1): a, d = q.uniform(0, 6.28), q.uniform(0, 1) ** .5 * rr; w, h = q.integers(3, 7), q.integers(3, 6); rect(x + r0 * (dx + 1.3 * d * np.cos(a)) - w / 2, y + r0 * (dy + .6 * d * np.sin(a)) - h / 2, w, h, LEAF[max(0, c - lo)])
for i, (x, y, r0) in enumerate(((8, 410, 16), (24, 424, 11), (68, 430, 10), (94, 433, 12), (118, 437, 10), (152, 437, 10), (174, 434, 13), (198, 430, 10), (242, 424, 11), (262, 408, 16), (14, 394, 9), (258, 390, 10), (98, 541, 8), (174, 542, 9))): bush(x, y, r0, 60 + i, int(y > 500))
q = np.random.default_rng(5)
for x in list(q.integers(62, 206, 20)) + list(q.integers(4, 30, 5)) + list(q.integers(238, 264, 5)):
    if abs(x - CX) > 24: n = int(q.integers(16, 58)); w = q.choice([1.5, 2, 3]); y = int(q.integers(428, 438)); rect(x, y, w, n, LEAF[1]); rect(x, y, w, n * q.uniform(.4, .7), LEAF[q.integers(2, 4)])

# ---- star and rune
sx, sy = 143, 134; e = 2.5 * strips((6, 12), 99); d = np.hypot(X - sx, (Y - sy) * .8) + e; J[d < 25] = hx('5fd0cd')[0]; J[d < 14] = hx('a4e6d8')[0]
for a, b, c in ((2, 21, 2), (4, 14, 3)): rect(sx - a, sy - b, 2 * a, 2 * b, FIRE[c]); rect(sx - b * .72, sy - a, b * 1.44, 2 * a, FIRE[c])
rect(sx - 5, sy - 7, 10, 14, GOLD[4]); rect(sx - 7, sy - 5, 14, 10, GOLD[4])
for i, c in enumerate((GOLD[4], FIRE[3], FIRE[2], FIRE[1])): rect(138, 166 + (0, 7, 18, 27)[i], 5, (7, 11, 9, 5)[i], c)
for i in range(5): rect(143 + i * 3, 167 + i * 3, 3, 6, (GOLD[4], FIRE[3], FIRE[3], FIRE[2], FIRE[2])[i])
if __name__ == '__main__': k = int(sys.argv[2]) if len(sys.argv) > 2 else 2; cv2.imwrite(sys.argv[1], np.kron(J[..., ::-1], np.ones((k, k, 1), np.uint8)))
