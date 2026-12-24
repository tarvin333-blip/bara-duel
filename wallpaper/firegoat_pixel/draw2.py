"""Fire goat, version 2: lineless painterly pixel art. No outlines, no pointed tips: every form is built from upright, blunt slabs of colour.
python3 draw2.py out.png [scale]   canvas 540x1170, x2 = 1080x2340   (pose polygons come from draw.py)"""
import sys
import numpy as np, cv2
import draw as D
from draw import W, H, xx, yy, hx, blocks, poly, sm, T, P, S, bump, HB, VB, SB, MB
I = np.zeros((H, W, 3), np.uint8); RG = np.random.default_rng(2027)
def col(ramp, v): return ramp[np.clip(np.floor(v * len(ramp)), 0, len(ramp) - 1).astype(int)]
K = 2; J = np.zeros((H * K, W * K, 3), np.uint8); I0 = I.copy()                # J: fine canvas for the flat brush, off the grid; I: coarse copy that simple blocks are written to
def sync():
    c = (I != I0).any(2); m = np.kron(c, np.ones((K, K), bool)); J[m] = np.kron(I, np.ones((K, K, 1), np.uint8))[m]; I0[:] = I
def slabs(tgt, m, layers, seed=0):
    """cover mask m with flat-brush slabs that take one colour each; a slab is laid only if enough of it is inside, so edges step instead of being drawn"""
    sync(); r = np.random.default_rng(seed); M = cv2.resize(m.astype(np.float32), None, fx=K, fy=K, interpolation=cv2.INTER_LINEAR) > .5; ii = cv2.integral(M.astype(np.uint8)); ys, xs = np.nonzero(M); own = np.zeros(M.shape, bool); t = tgt.astype(np.int32)
    if not len(xs): return
    for dens, w0, w1, h0, h1, frac, err in layers:
        n = int(len(xs) / K ** 2 * dens * 1.5); q = r.integers(0, len(xs), n)
        for x, y, w, h in zip(xs[q], ys[q], r.integers(max(2, w0 * K - 1), w1 * K + 1, n), r.integers(h0 * K, h1 * K + 1, n)):
            a, b = max(0, x - w // 2), max(0, y - h // 2); c, d = min(W * K, a + w), min(H * K, b + h); p = t[y // K, x // K]
            if ii[d, c] - ii[b, c] - ii[d, a] + ii[b, a] < frac * (c - a) * (d - b): continue
            if err and own[y, x] and np.abs(J[y, x].astype(np.int32) - p).sum() < err: continue
            J[b:d, a:c] = p; own[b:d, a:c] = True
    I[:] = J[::K, ::K]; I0[:] = I
UP = [(.10, 3, 6, 10, 30, .72, 0), (.16, 2, 4, 6, 18, .74, 60), (.22, 2, 3, 3, 9, .70, 70), (.25, 1, 2, 2, 6, .72, 95)]      # upright slabs, coarse to fine
FINE = [(.25, 2, 4, 5, 14, .84, 0), (.45, 2, 3, 3, 9, .84, 50), (.7, 1, 2, 2, 6, .84, 60), (.9, 1, 1, 1, 4, .86, 60)]
SQ = [(.05, 6, 14, 4, 9, .6, 0), (.12, 3, 8, 2, 6, .6, 50), (.20, 2, 4, 2, 4, .6, 60)]
ALL = np.ones((H, W), bool)
SKY = hx('0f86a6 1699b2 20abbb 31bcc3 55cecb 8adfd6'); CLOUD = hx('5877cc 7596e0 96b5ea bad0f2 dbeaf7 fbfaf0')
ROCK = hx('150f33 231a50 33296f 453d92 5a5fb4 7391cf 9cc0e4'); SUN = hx('6d2450 a8324a dc5232 fb8427 ffb83a ffe46a'); LEAF = hx('10283f 15444c 216b48 4c9a34 98cc2b e8f04c')
WAT = hx('15367a 1c58a4 2a7fc2 42a8d6 7ad2e6 d2f6f4'); GOAT = hx('130b2b 20144a 32206a 4d2f86 77398a b34468 e8653a ffa336 ffd65c'); COOL = hx('17164a 1f2f74 2a4f9c 3a7cc0')
FIRE = hx('8f2458 cf3040 f7602a ff9a2a ffd23f fff3a8'); GOLD = hx('4b2050 8d3a3a cf6a28 f6a22c ffd050 fff2b4')

# ---- sky, clouds: calm square dabs, so the upright strokes below stand out
I[:] = col(SKY, .02 + .92 * (yy / 420) ** 1.05); sync(); slabs(col(SKY, .02 + .92 * (yy / 420) ** 1.05 + .03 * MB), ALL, [(.03, 10, 34, 3, 9, 0, 0), (.02, 4, 14, 2, 4, 0, 0)], 1)
def cloud(puffs, seed, lo=0.):
    r = np.random.default_rng(seed); tgt = np.zeros((H, W, 3), np.uint8); m = np.zeros((H, W), bool)
    for x, y, s in puffs:
        k = [(x, y, s)] + [(x + s * np.cos(a) * .75, y + s * np.sin(a) * .6, s * r.uniform(.30, .60)) for a in r.uniform(np.pi * .95, np.pi * 2.05, 9)]
        for cx, cy, q in sorted(k, key=lambda t: -t[2]):
            dx, dy = (xx - cx) / q, (yy - cy) / (q * .9); g = np.maximum(np.abs(dx), np.abs(dy)) * .35 + np.hypot(dx, dy) * .72 + 1.6 * MB / q < 1; v = .60 + .36 * (dx * .6 - dy * .8) - lo - .26 * np.clip((yy - y) / s, 0, 1.4) + .06 * MB; tgt[g] = col(CLOUD, v)[g]; m |= g
    slabs(tgt, m, SQ, seed)
cloud([(4, 246, 46), (46, 300, 42), (0, 332, 60), (72, 352, 46)], 5); cloud([(264, 200, 54), (232, 260, 42), (272, 300, 62), (206, 336, 42), (250, 352, 54)], 8); cloud([(28, 74, 14), (50, 80, 11)], 9, .1); cloud([(214, 42, 12), (236, 46, 16)], 12, .1); cloud([(140, 366, 36), (96, 372, 36), (184, 372, 36), (40, 384, 32), (236, 384, 32)], 13, .14)

# ---- the rock: tall slabs running down, lit planes against shadow planes
c5 = blocks((6, 16), (H * 2, H * 2), 80, 24); c2 = blocks((2, 4), (H * 2, H * 2), 260, 25); long = blocks((2, 5), (22, 80), 1500, 26)
for x0, x1, top, sd in ((-20, 16, 372, 1), (12, 34, 388, 4), (254, 290, 358, 2), (236, 260, 382, 3)):
    t = top + 12 * blocks((3, 7), (H * 2, H * 2), 120, 40 + sd)[-1]; m = (xx > x0) & (xx < x1) & (yy > t); slabs(col(hx('4877c0 5a93d2 72abe0 94c8ec'), .3 + .35 * c2 + .4 * (yy - top) / 150), m, UP[:2], 40 + sd)
L_ = 4 + .10 * np.clip(yy - 440, 0, None) + 4 * blocks((W * 2, W * 2), (10, 34), 60, 22); R_ = 266 - .09 * np.clip(yy - 440, 0, None) + 4 * blocks((W * 2, W * 2), (10, 34), 60, 23)
rock = (xx > L_) & (xx < R_) & (yy > 408); fade = np.clip((yy - 490) / 95, 0, 1) ** 1.3
v = .40 + .22 * c5 + .14 * c2 + .16 * long - .10 * np.clip((yy - 425) / 60, 0, 1) + .50 * fade; tgt = col(ROCK, v); sun = (c5 * .8 + .4 * c2 + .55 * long - 1.1 * np.clip((yy - 420) / 130, 0, 1) > -.10) & (c5 > .05); tgt[sun] = col(SUN, .70 - .55 * np.clip((yy - 420) / 100, 0, 1) + .18 * c2 + .14 * long)[sun]
slabs(tgt, rock, [(.08, 3, 7, 18, 60, .8, 0), (.12, 2, 4, 8, 30, .78, 60), (.18, 1, 3, 3, 12, .75, 80)], 50)

# ---- pool: upright reflections, then water carried straight over the lip
pool = ((xx - 135) / 132) ** 2 + ((yy - 404) / 22) ** 2 < 1; pc = blocks((2, 7), (6, 26), 2600, 33); slabs(col(WAT, .34 + .46 * np.clip((408 - yy) / 26, -.3, 1) + .20 * pc), pool, [(.12, 3, 7, 4, 14, .8, 0), (.2, 2, 4, 2, 7, .75, 50)], 51)
falls = np.zeros((H, W), bool)
for x0, x1, sd in ((30, 60, 31), (206, 236, 32), (78, 86, 34), (184, 190, 35), (245, 250, 36)):
    b = blocks((2, 4), (H * 2, H * 2), 200, sd)[-1]; m = (xx >= x0) & (xx < x1) & (yy > 412 + 3 * b) & (yy < (585 if x1 - x0 > 12 else 512 + 24 * b)); falls |= m; slabs(col(WAT, .56 + .30 * blocks((2, 4), (18, 90), 3000, sd) + .14 * b + .12 * (yy < 428)), m, [(.12, 2, 5, 16, 50, .8, 0), (.2, 1, 3, 6, 22, .8, 60)], sd)

# ---- arch and chalice: planes only
CX, FT_ = 135, 528
def arch(hw, top, bot): return (np.abs(xx - CX) < hw) & (yy > top + hw * (1 - np.sqrt(np.clip(1 - (np.abs(xx - CX) / hw) ** 2, 0, 1)))) & (yy < bot)
o = arch(39, 446, 546); tg = col(ROCK, .60 + .16 * c2 + .12 * SB); rt = xx > CX + 2; tg[rt] = col(SUN, .60 - .22 * np.clip((yy - 460) / 80, 0, 1) + .18 * MB + .10 * c2)[rt]; slabs(tg, o, [(.10, 3, 7, 5, 9, .8, 0), (.2, 2, 5, 3, 6, .75, 60)], 61)
inn = arch(28, 457, 541); gl = np.exp(-(((xx - CX) / 23) ** 2 + ((yy - 502) / 36) ** 2)); slabs(col(np.vstack([ROCK[:3], hx('5a2560 a03356 e0603a')]), .02 + .74 * gl + .16 * c2), inn, UP[:3], 62)
slabs(col(SUN, .34 + .30 * (xx > CX) + .16 * MB + .16 * (yy < 531)), (np.abs(xx - CX) < 19) & (yy > FT_ - 1) & (yy < 547), FINE, 63)
cup = np.zeros((H, W), bool)
for a, b, w in ((-42, -34, 17), (-34, -30, 16), (-30, -26, 14), (-26, -22, 10), (-22, -19, 5), (-19, -6, 2), (-14, -11, 4), (-6, -3, 6), (-3, 0, 11)): cup |= (np.abs(xx - CX) <= w) & (yy >= FT_ + a) & (yy < FT_ + b)
hw = np.maximum(1, cup.sum(1) / 2.)[:, None]; u = (xx - CX) / hw; v = np.where(u < -.62, .60, np.where(u < -.2, .92, np.where(u < .28, .66, np.where(u < .72, .34, .56)))); slabs(col(GOLD, v + .04 * SB - .12 * ((yy > FT_ - 28) & (yy < FT_ - 19))), cup, [(.5, 2, 4, 3, 9, .95, 0), (.9, 1, 3, 2, 5, .95, 40), (1.2, 1, 1, 1, 3, 1, 40)], 64)
for dy, a, b in ((-44, 11, 0), (-43, 15, 10), (-42, 17, 14), (-41, 17, 15), (-40, 17, 13), (-39, 15, 8), (-38, 11, 0)):
    w_ = yy.astype(int) == FT_ + dy; I[w_ & (np.abs(xx - CX) <= a)] = GOLD[5 if dy > -42 else 4]
    if b: I[w_ & (np.abs(xx - CX) <= b)] = ROCK[1]; I[w_ & (xx > CX) & (xx < CX + b - 3)] = FIRE[2]; I[w_ & (xx > CX + 3) & (xx < CX + b - 6)] = FIRE[4]
I[(np.abs(xx - CX) <= 1) & (np.abs(yy - FT_ + 28) <= 4) | (np.abs(xx - CX) <= 4) & (np.abs(yy - FT_ + 28) <= 1)] = GOLD[5]

# ---- goat: light from the fire above and behind, sky blue bouncing up from the water
GA = np.zeros((H, W), bool); LAND = I.copy()
def part(names, off=0., bumps=(), lay=FINE, seed=0, cool=0.):
    m = np.zeros((H, W), bool)
    for n in names: m |= poly(T(P[n]))
    d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); h = np.sqrt(np.minimum(d, 18)) * 3.2
    for b in bumps: h = h + 3.2 * b[4] * bump(*b[:4])
    gy, gx = np.gradient(sm(h, 2.0)); n = np.sqrt(gx * gx + gy * gy + 1); l = (gx * -.42 * -1 * -1 + 0 * gx) / n; key = (-gx * .55 * -1 * -1 + gy * .85) / n                 # height rises inward: gy > 0 on top planes, gx < 0 on right planes
    v = .31 + off + .42 * key + .045 * VB + .03 * long; tgt = col(GOAT, v); fr = (gx / n > .30) | (gy / n < -.42); c = fr & (v < .44) & (VB + .4 * MB > -.95); tgt[c] = col(COOL, .40 + cool + .9 * np.clip(gx / n, 0, 1) * .5 + .14 * VB)[c]
    slabs(tgt, m, lay, seed); GA[m] = True
def blunt(name, i, k):                                                       # take the needle off a tip
    p = np.float32(P[name]); a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; ub, uc = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); return [*map(tuple, p[:i]), tuple(b + ub * k), tuple(b + uc * k), *map(tuple, p[i + 1:])]
P['hornN'] = blunt('hornN', 9, 26); P['hornF'] = blunt('hornF', 9, 20); P['ear'] = blunt('ear', 4, 8); P['earF'] = blunt('earF', 0, 10); P['beard'] = blunt('beard', 5, 14)
def horn(name, off, seed):
    m = poly(T(P[name])); m |= np.roll(m, 1, 1); d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); gy, gx = np.gradient(sm(d, 1.2)); tone = hx('3b2358 74375c b8583e ea8f38 ffc650 fff0b0'); slabs(col(tone, .46 + off + .42 * gy + .12 * blocks((2, 4), (H * 2, H * 2), 200, seed)), m, [(.6, 2, 3, 3, 7, .8, 0), (.9, 1, 2, 2, 4, .8, 50), (1.3, 1, 1, 1, 3, .84, 60)], seed); GA[m] = True
FF = np.zeros((H, W), bool)
def fire(x, y, w, h, seed, q=1.):
    """fire as standing bars on the fine canvas: flat tops, stepped heights, hot at the foot"""
    sync(); r = np.random.default_rng(seed); (x, y), = T([(x, y)]); x *= K; y *= K; w *= S * K; h *= S * K; ph = r.uniform(0, 6)
    def bar(a, b, y0, y1, c): a, b, y0, y1 = max(0, int(a)), int(b), max(0, int(y0)), int(y1); J[y0:y1, a:b] = FIRE[c]; FF[y0 // K:(y1 + 1) // K, a // K:(b + 1) // K] = True
    for rep in range(2):                                                    # a tall back row, then a shorter hot row in front
        a = x - w * (1 - .15 * rep)
        while a < x + w * (1 - .15 * rep):
            b = int(r.integers(4, 11)); u = (a + b / 2 - x) / w; lob = .80 + .20 * np.cos(u * 6 + ph + rep); t = h * (1 - .92 * np.abs(u) ** 2.6) * lob * r.choice([.42, .58, .72, .84, .94, 1.]) * (1 - .45 * rep); z = y + r.integers(-4, 6) - 10 * abs(u) ** 2; top = z - t
            if t > 5:
                for c, f in zip((5, 4, 3, 2, 1, 0), (.17, .24, .22, .18, .12, .07)): e = max(2, t * f * r.uniform(.65, 1.35)); bar(a, a + b, z - e, z, max(0, c - (abs(u) > .5) - (abs(u) > .78))); z -= e
                if rep == 0 and r.random() < .30 * q: k = int(r.integers(4, 12)); v_ = top - r.integers(5, 26); bar(a, a + min(b, 4), v_ - k, v_, int(r.integers(1, 5)))
            a += b
    I[:] = J[::K, ::K]; I0[:] = I
horn('hornF', -.20, 71); part(['earF'], 0, seed=72); part(['legFF'], -.06, seed=73, cool=.1); part(['legHF'], -.06, seed=74, cool=.1); part(['tail'], .06, seed=75)
fire(676, 1080, 62, 130, 81); fire(772, 1084, 74, 290, 101); fire(842, 1128, 44, 190, 83)
part(['legHN'], .04, seed=76); part(['legFN'], .04, seed=77)
part(['body'], .02, [(468, 1200, 84, 150, 9), (786, 1200, 96, 150, 10), (630, 1160, 150, 110, 7), (385, 1080, 66, 130, 6)], [(.12, 3, 6, 10, 28, .84, 0), (.22, 2, 4, 6, 18, .82, 60), (.3, 1, 3, 3, 10, .82, 75), (.35, 1, 2, 2, 7, .84, 90)], 78)
part(['beard'], -.02, seed=79); part(['head'], .05, [(300, 985, 66, 66, 5), (222, 1050, 42, 36, 4)], seed=80); horn('hornN', .04, 84); part(['ear'], .06, seed=85); slabs(col(SUN, .30 + .2 * VB), poly(T([(372, 944), (404, 914), (408, 924), (396, 942), (376, 954)])), [(1, 2, 2, 2, 4, .6, 0)], 86)
# face, in blocks
def bk(x, y, w, h, c): (a, b), = T([(x, y)]); a, b = int(round(a)), int(round(b)); I[b:b + h, a:a + w] = c
for dx, dy, w in ((0, 0, 3), (3, 2, 3), (6, 3, 5), (11, 2, 3), (14, 0, 2)): (a, b), = T([(268, 972)]); I[int(b) + dy:int(b) + dy + 2, int(a) + dx:int(a) + dx + w] = GOAT[0]; I[int(b) + dy - 2:int(b) + dy, int(a) + dx:int(a) + dx + w] = GOAT[5 if dx in (3, 6) else 4]
bk(200, 1040, 3, 2, GOAT[0]); bk(198, 1068, 7, 2, GOAT[0]); bk(224, 1062, 5, 2, GOAT[0])
fire(650, 1378, 62, 190, 91); fire(352, 1322, 40, 130, 92); fire(884, 1500, 26, 150, 93); fire(515, 1548, 22, 90, 94); fire(552, 852, 17, 84, 95); fire(915, 1200, 20, 60, 96)
d = cv2.distanceTransform((~FF).astype(np.uint8), cv2.DIST_L2, 5) + 3 * VB; g = GA & ~FF & (d < 4); near = I.copy(); near[g] = col(hx('4a1f5a 7a2a58 b8404c'), 1 - d / 4.2)[g]; slabs(near, g, [(.5, 1, 3, 3, 8, .7, 0)], 97)
# reflection pulled straight down, in slabs
G2 = GA | FF; ref = np.zeros((H, W, 3), np.uint8); rm = np.zeros((H, W), bool)
for x in range(W):
    c = np.nonzero(G2[:, x])[0]; foot = c.max() if len(c) else 0
    if foot < 392: foot = 0
    for y in range(max(foot + 1, 396), 426):
        s = int((foot if foot else 402) - (y - (foot if foot else 402)) * 4.2)
        if 0 < s < H and G2[s, x] and pool[y, x] and pc[y, x] > -.5: ref[y, x] = hx('6d2a62 a83a58 d9583e')[(s // 3 + x // 2) % 3] if FF[s, x] else (I[s, x] * .55 + WAT[0] * .45).astype(np.uint8); rm[y, x] = True
slabs(ref, rm, [(.5, 1, 3, 3, 10, .7, 0), (.6, 1, 2, 2, 5, .75, 60)], 98)
for x, y, w in ((407, 1580, 9), (473, 1595, 12), (686, 1568, 9), (840, 1587, 11)):
    (a, b), = T([(x, y)]); a, b = int(a), int(b)
    for i in range(-w, w, 4): I[b + 1 + abs(i) // 6:b + 3 + abs(i) // 6, a + i:a + i + RG.integers(2, 4)] = WAT[4 + int(RG.random() < .4)]

# ---- plants: small slabs, then strands hanging straight down
def bush(x, y, r, seed, off=0.):
    q = np.random.default_rng(seed)
    for _ in range(int(r * 6)):
        a, d = q.uniform(0, 6.28), q.uniform(0, 1) ** .5; cx, cy = x + np.cos(a) * d * r * 1.35, y + np.sin(a) * d * r * .8; w, h = q.integers(2, 5), q.integers(2, 6); v = .42 + off - .40 * np.sin(a) * d + .22 * np.cos(a) * d + q.uniform(-.14, .14); X, Y = int(cx), int(cy); I[max(Y, 0):max(Y + h, 0), max(X, 0):max(X + w, 0)] = col(LEAF, np.float32(v))
for i, (x, y, r) in enumerate(((8, 410, 16), (24, 424, 11), (68, 430, 9), (94, 433, 12), (116, 437, 9), (150, 437, 9), (172, 434, 13), (198, 430, 9), (242, 424, 11), (262, 408, 16), (14, 396, 9), (258, 392, 10), (98, 541, 8), (174, 542, 9))): bush(x, y, r, 60 + i, -.08 if y > 500 else 0)
q = np.random.default_rng(5)
for x in list(q.integers(62, 206, 34)) + list(q.integers(4, 30, 9)) + list(q.integers(238, 264, 9)):
    if abs(x - CX) < 25: continue
    y, n = int(q.integers(424, 438)), int(q.integers(8, 46)); w = int(q.integers(1, 4)); k = 0
    while k < n: j = int(q.integers(3, 9)); I[y + k:y + k + j, x:x + w] = col(LEAF, np.float32(.86 - .62 * k / n + q.uniform(-.14, .10))); k += j

# ---- star and rune: stepped blocks of light
sx, sy = 143, 134
hal = np.hypot(xx - sx, (yy - sy) * .8) + 3 * VB; h_ = hal < 25; t = I.copy(); t[h_] = SKY[4]; t[hal < 15] = SKY[5]; slabs(t, h_, [(.12, 2, 4, 4, 12, .7, 0)], 99)
for a, b, c in ((2, 21, 3), (4, 14, 4), (6, 7, 5)): I[(np.abs(xx - sx) < a) & (np.abs(yy - sy) <= b)] = FIRE[c]
for a, b, c in ((2, 15, 3), (3, 11, 4), (5, 8, 5)): I[(np.abs(yy - sy) < a) & (np.abs(xx - sx) <= b)] = FIRE[c]
RX, RY = 138, 166
for i in range(8): I[RY + i * 4:RY + i * 4 + 4, RX:RX + 5] = FIRE[(5, 5, 4, 4, 4, 3, 3, 2)[i]]
for i in range(5): I[RY + 1 + i * 3:RY + 7 + i * 3, RX + 5 + i * 3:RX + 8 + i * 3] = FIRE[(5, 4, 4, 3, 3)[i]]
sync()
if __name__ == '__main__': k = int(sys.argv[2]) if len(sys.argv) > 2 else 2; cv2.imwrite(sys.argv[1], np.kron(J[..., ::-1], np.ones((k, k, 1), np.uint8)))
