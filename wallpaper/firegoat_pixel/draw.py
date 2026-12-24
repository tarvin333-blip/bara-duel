"""Fire goat as pixel art, drawn entirely in code (no image model, no photo filter): python3 draw.py out.png [scale]
The pose is traced by hand from our own goat painting; every pixel comes from small colour ramps on a 270x585 grid."""
import sys
import numpy as np, cv2
W, H = 270, 585
yy, xx = np.mgrid[:H, :W].astype(np.float32); R = np.random.default_rng(27)
def hx(s): return np.uint8([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()])
SKY = hx('1487a8 1b9db4 27b3bf 3cc5c8 63d3cf 93e0d6'); CLOUD = hx('5f7fcf 7b9be0 9dbcec c0daf4 dff0f8 fbfdf6')
FAR = hx('4a7fc4 5c95d3 74abdf 93c4ea'); ROCK = hx('1b1238 2a1b52 3a2b72 4a4394 5866b4 7690cf'); WARM = hx('7a2442 b83a3c e8622c ff9a2a ffd04a fff0a0')
LEAF = hx('132a45 17464f 23704a 4a9e35 97cf2c e4f04a'); WAT = hx('173a7a 1f57a0 2b7fbf 3fa9d2 74d2e2 c8f5f2'); COAT = hx('120a28 1e1240 2d1c5c 41307f 5749a4 7474cc')
HORN = hx('3a2350 6b3a55 a35a4a d98a45 f7c15c fff0b0'); GOLD = hx('4a1f3a 8a3a2c c96a24 f5a42a ffd65a fff8cf'); FIRE = hx('8a1f4a d4322f ff6a1c ffa622 ffe04a fffbd0')
I = np.zeros((H, W, 3), np.uint8); I[:] = SKY[0]
def blocks(w, h, n, seed, amp=1.):                                        # noise made of small rectangles: gives the clustered, dabbed look
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for x, y, i, j, v in zip(r.integers(-w[1], W, n), r.integers(-h[1], H, n), r.integers(w[0], w[1] + 1, n), r.integers(h[0], h[1] + 1, n), r.uniform(-1, 1, n)): a[max(y, 0):max(y + j, 0), max(x, 0):max(x + i, 0)] = v
    return a * amp
def put(ramp, v, m): i = np.clip(np.floor(v * len(ramp)), 0, len(ramp) - 1).astype(int); I[m] = ramp[i][m]
def poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.float32(p)))], 1); return m > 0
def sm(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def dot(x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: I[y, x] = c
def line(p, c, w=1): cv2.polylines(I, [np.int32(np.round(np.float32(p)))], False, tuple(int(v) for v in c), w, cv2.LINE_8)
HB = blocks((3, 14), (1, 2), 9000, 1); VB = blocks((1, 3), (5, 26), 9000, 2); SB = blocks((1, 4), (1, 3), 26000, 3); MB = blocks((3, 9), (2, 6), 5000, 4)

# ---- sky and cumulus
put(SKY, .02 + .9 * (yy / 420) ** 1.05 + .085 * HB + .05 * MB + .03 * SB, yy >= 0)
def cloud(puffs, seed, lo=0.):
    r = np.random.default_rng(seed); n1 = MB * 2.2 + SB * 1.3
    for x, y, s in puffs:
        k = [(x, y, s)] + [(x + s * np.cos(a) * .72, y + s * np.sin(a) * .55, s * r.uniform(.32, .58)) for a in r.uniform(np.pi * .95, np.pi * 2.05, 9)]
        for cx, cy, q in sorted(k, key=lambda t: -t[2]):
            dx, dy = (xx - cx) / q, (yy - cy) / (q * .86); d = np.hypot(dx, dy); m = d + n1 / q < 1
            v = .60 + .34 * (dx * .55 - dy * .80) + .10 * SB + .10 * MB - lo - .24 * np.clip((yy - y) / s, 0, 1.4); put(CLOUD, v, m)
cloud([(6, 250, 44), (44, 300, 40), (0, 330, 60), (70, 350, 44)], 5); cloud([(262, 205, 52), (232, 262, 40), (272, 300, 62), (205, 335, 40), (250, 350, 52)], 8)
cloud([(30, 70, 13), (48, 76, 10)], 9, .1); cloud([(214, 40, 11), (232, 44, 14)], 12, .1); cloud([(140, 366, 34), (96, 372, 34), (184, 372, 34), (40, 384, 30), (236, 384, 30)], 13, .16)
for x, y in ((62, 118), (68, 114), (75, 120), (196, 128), (203, 124), (90, 96)): line([(x - 2, y - 1), (x, y), (x + 2, y - 1)], CLOUD[5])

# ---- far blue rocks in the haze
for x0, x1, top, sd in ((-20, 13, 374, 1), (10, 30, 388, 4), (256, 290, 362, 2), (238, 262, 384, 3)):
    t = top + 9 * blocks((2, 5), (H * 2, H * 2), 160, 40 + sd)[-1]; m = (xx > x0 + 3 * VB) & (xx < x1 + 3 * VB) & (yy > t); put(FAR, .25 + .3 * VB + .5 * (yy - top) / 150, m)

# ---- the rock the goat stands on: columns that run down like wet paint
TOP = 398
edge = 5 * blocks((4, 12), (H, H), 90, 21)[0]; L_, R_ = 6 + .10 * np.clip(yy - 440, 0, None) + 3 * blocks((W, W), (3, 14), 120, 22), 263 - .09 * np.clip(yy - 440, 0, None) + 3 * blocks((W, W), (3, 14), 120, 23)
cliff = (xx > L_) & (xx < R_) & (yy > TOP + 14); col = blocks((5, 17), (H * 2, H * 2), 70, 24); fine = blocks((1, 3), (H * 2, H * 2), 300, 25)
v = .44 + .24 * col + .13 * fine + .16 * VB + .05 * SB - .16 * np.clip((yy - 425) / 60, 0, 1) + .42 * np.clip((yy - 505) / 80, 0, 1) ** 1.4; put(ROCK, v, cliff)
lit = cliff & (col + .5 * fine + .35 * VB > .62) & (yy < 500 + 30 * fine); put(WARM, .16 + .34 * np.clip(1 - (yy - 425) / 80, 0, 1) + .14 * VB + .08 * SB, lit)                                                    # sunlit faces
crk = cliff & (np.abs(blocks((1, 1), (18, 60), 160, 26)) > .82); I[crk] = ROCK[0]
# broken courses of old masonry
for x, y, w in ((66, 446, 26), (178, 452, 24), (14, 470, 20), (236, 476, 18)):
    for j in range(5):
        for i in range(w // 6):
            if R.random() < .72: X, Y = x + i * 6 + (j % 2) * 3, y + j * 5; b = WARM[1 + R.integers(0, 2)] if R.random() < .45 else ROCK[3 + R.integers(0, 2)]; I[Y:Y + 4, X:X + 5] = b; I[Y, X:X + 5] = np.minimum(255, b.astype(int) + 38)

# ---- arch with the chalice
CX, AT, AB = 135, 452, 540
def arch(hw, top, bot): return (np.abs(xx - CX) < hw) & (yy > top + hw * 1.15 * (1 - np.sqrt(np.clip(1 - ((np.abs(xx - CX) + hw * .35) / (hw * 1.35)) ** 2, 0, 1)))) & (yy < bot)
o = arch(38, AT - 14, AB + 6); put(ROCK, .56 + .14 * SB + .2 * MB + .16 * (xx > CX), o); ang = np.arctan2(yy - (AT + 22), xx - CX)
jo = o & ((np.abs((ang * 6.2) % 1) < .13) & (yy < AT + 24) | ((yy.astype(int) - AT) % 9 == 0) & (yy >= AT + 24)); I[jo] = ROCK[1]
wl = o & (xx > CX + 4) & (SB + MB > -.2) & ~jo; put(WARM, .42 + .12 * SB + .16 * MB, wl); inn = arch(27, AT, AB); I[arch(29, AT - 2, AB)] = ROCK[0]
gl = np.exp(-(((xx - CX) / 22) ** 2 + ((yy - 500) / 34) ** 2)); put(np.vstack([ROCK[:3], WARM[:3]]), .06 + .80 * gl + .07 * VB, inn)
ped = (np.abs(xx - CX) < 17 + 3 * (yy > 531)) & (yy > 526) & (yy < AB + 6); put(WARM, .30 + .34 * (yy < 529) + .14 * SB + .12 * ((xx - CX) / 17), ped)
def cup(cx, foot):
    P = [(-17, -40), (-16.5, -36), (-15, -31), (-12, -26), (-8, -22), (-3.5, -19.5), (-2.2, -17), (-2, -13), (-3.4, -11.6), (-2, -10), (-2, -6), (-4, -4), (-10, -2), (-11, 0)]
    m = poly([(cx + a, foot + b) for a, b in P] + [(cx - a, foot + b) for a, b in P[::-1]]); hw = np.array([max(1., (m[y] > 0).sum() / 2) for y in range(H)], np.float32)[:, None]; u = (xx - cx) / hw
    put(GOLD, .50 + .36 * np.exp(-((u + .50) / .24) ** 2) + .20 * np.exp(-((u - .80) / .16) ** 2) - .22 * np.exp(-((u - .30) / .34) ** 2) - .10 * np.clip((yy - foot + 34) / 15, 0, 1) * (yy < foot - 19) + .06 * SB, m)
    I[(m > 0) & (sm(m, .8) < .72)] = GOLD[1]
    e = ((xx - cx) / 17.4) ** 2 + ((yy - foot + 40) / 4.6) ** 2; I[e < 1] = GOLD[4]; q = ((xx - cx) / 15) ** 2 + ((yy - foot + 40) / 3.1) ** 2 < 1; put(np.vstack([ROCK[:3], WARM[1:5]]), .16 + .62 * np.exp(-(((xx - cx - 5) / 6) ** 2 + ((yy - foot + 40) / 1.7) ** 2)) + .10 * HB, q)
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (0, 2), (0, -2), (0, 3), (0, -3), (2, 0), (-2, 0)): dot(cx + a, foot - 30 + b, GOLD[5])
cup(CX, 526)

# ---- pool on top, spilling over as falls
pool = (((xx - 135) / 131) ** 2 + ((yy - 405) / 23) ** 2 + .07 * HB < 1); put(WAT, .30 + .42 * np.clip((418 - yy) / 40, 0, 1) + .20 * HB + .05 * SB, pool)
for x0, x1, sd in ((33, 58, 31), (208, 232, 32)):
    m = (xx > x0 - .02 * (yy - 420) + 2 * VB) & (xx < x1 + .05 * (yy - 420) + 2 * VB) & (yy > 418); put(WAT, .56 + .34 * blocks((1, 3), (12, 60), 5000, sd) + .10 * VB + .10 * (yy < 426), m)
mist = np.clip((yy - 535) / 50, 0, 1) + .30 * MB + .22 * HB + .25 * np.exp(-((xx - 48) / 26) ** 2) + .25 * np.exp(-((xx - 224) / 26) ** 2); put(CLOUD, .06 + .34 * mist, (mist > .62) & (yy > 528) & ~((np.abs(xx - CX) < 40) & (yy < 552)))

# ---- goat (coordinates of the painting, traced by hand)
S, FY = .27, 411
def T(p): return [((x - 190) * S + 33, (y - 1590) * S + FY) for x, y in p]
P = dict(
 hornF=[(272, 905), (290, 868), (312, 838), (340, 818), (370, 809), (402, 812), (430, 830), (455, 852), (475, 885), (478, 898), (458, 878), (435, 858), (400, 838), (370, 836), (340, 852), (315, 880), (296, 908)],
 earF=[(231, 884), (246, 900), (264, 908), (250, 934), (240, 915)],
 legFF=[(388, 1320), (408, 1400), (408, 1440), (416, 1480), (412, 1530), (400, 1555), (386, 1578), (428, 1578), (440, 1552), (448, 1540), (442, 1500), (445, 1450), (454, 1400), (460, 1320)],
 legHF=[(685, 1310), (700, 1390), (718, 1430), (712, 1470), (700, 1505), (680, 1535), (658, 1562), (706, 1566), (720, 1542), (730, 1535), (733, 1495), (750, 1450), (766, 1420), (755, 1380), (750, 1310)],
 tail=[(840, 1112), (870, 1128), (888, 1155), (902, 1183), (915, 1195), (942, 1188), (930, 1208), (934, 1216), (912, 1226), (890, 1222), (872, 1206), (862, 1185), (850, 1160)],
 legHN=[(780, 1340), (808, 1400), (832, 1450), (836, 1500), (832, 1540), (816, 1584), (862, 1584), (867, 1550), (876, 1535), (869, 1500), (866, 1460), (872, 1405), (856, 1340)],
 legFN=[(452, 1320), (465, 1400), (463, 1440), (472, 1480), (470, 1530), (458, 1565), (446, 1594), (497, 1592), (502, 1560), (511, 1553), (501, 1500), (506, 1440), (517, 1390), (526, 1320)],
 body=[(385, 955), (402, 975), (418, 986), (420, 1002), (436, 1012), (440, 1032), (458, 1046), (480, 1050), (522, 1054), (552, 1070), (600, 1080), (640, 1072), (690, 1063), (730, 1057), (765, 1055), (790, 1070), (815, 1092), (838, 1112), (856, 1128), (852, 1150), (862, 1175), (864, 1205), (856, 1240), (874, 1296), (858, 1290), (868, 1345), (852, 1340), (862, 1372), (846, 1366), (836, 1400), (822, 1360), (802, 1432), (790, 1398), (774, 1428), (758, 1390), (738, 1372), (726, 1326), (706, 1336), (690, 1376), (672, 1352), (650, 1394), (630, 1368), (612, 1384), (596, 1356), (566, 1366), (546, 1348), (548, 1398), (532, 1390), (536, 1424), (512, 1396), (500, 1360), (478, 1384), (458, 1352), (432, 1374), (422, 1344), (398, 1332), (378, 1376), (366, 1326), (348, 1300), (336, 1262), (332, 1222), (316, 1202), (307, 1170), (310, 1140), (302, 1110), (298, 1078), (335, 1045), (350, 990)],
 beard=[(232, 1080), (243, 1100), (232, 1136), (241, 1130), (238, 1152), (253, 1186), (258, 1160), (270, 1146), (284, 1120), (288, 1095), (296, 1070)],
 head=[(250, 922), (241, 948), (238, 966), (224, 986), (204, 1011), (191, 1030), (187, 1046), (189, 1060), (196, 1071), (206, 1081), (222, 1087), (240, 1085), (264, 1080), (290, 1076), (312, 1070), (338, 1056), (352, 1030), (357, 992), (374, 966), (386, 955), (352, 920), (330, 912), (300, 902), (270, 904)],
 hornN=[(290, 908), (310, 880), (345, 848), (385, 823), (420, 812), (460, 809), (500, 819), (535, 837), (556, 857), (573, 896), (550, 880), (525, 861), (495, 849), (465, 845), (430, 850), (400, 863), (376, 884), (358, 906), (345, 928), (318, 918)],
 ear=[(348, 938), (370, 922), (395, 904), (416, 893), (424, 899), (421, 922), (411, 946), (395, 960), (376, 964), (366, 976), (352, 952)])
def bump(cx, cy, rx, ry): (a, b), = T([(cx, cy)]); return np.sqrt(np.clip(1 - ((xx - a) / (rx * S)) ** 2 - ((yy - b) / (ry * S)) ** 2, 0, 1))
GA = np.zeros((H, W), bool)
def part(name, off=0., fur=0, bumps=(), warm=1., ang=1.9):
    m = poly(T(P[name])); d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); h = np.sqrt(np.minimum(d, 16)) * 3.0
    for b in bumps: h = h + 2.7 * b[4] * bump(*b[:4])
    h = sm(h, 1.6); gy, gx = np.gradient(h); n = np.sqrt(gx * gx + gy * gy + 1); v = .40 + off + (.31 * (gx * .30 + gy * .95) + .05) / n + .05 * SB + .06 * MB                                     # soft sky light from above
    tmp = v.copy()
    r = np.random.default_rng(len(name) + 7); ys, xs = np.nonzero(m)
    for i in r.integers(0, len(xs), fur):                                       # fur: short strokes that follow the coat
        x, y = xs[i], ys[i]; a = ang + .55 * np.sin(x / 31. + y / 47.) + r.uniform(-.2, .2); l = r.uniform(3, 9); q = tuple(int(round(z)) for z in (x + np.cos(a) * l, y + np.sin(a) * l)); c = float(v[y, x] + r.choice([-.15, -.08, .13, .20]))
        cv2.line(tmp, (int(x), int(y)), q, c, 1)
    put(COAT, tmp, m)
    # rim: fire and sun catch the top and back edges, the sky catches the front
    up = m & ~np.roll(m, 1, 0); rt = m & ~np.roll(m, -1, 1); lf = m & ~np.roll(m, 1, 1); dn = m & ~np.roll(m, -1, 0); k = SB + .6 * MB; old = GA.copy(); GA[m] = True; ins = np.roll(old, 1, 0) & up | np.roll(old, -1, 1) & rt | np.roll(old, 1, 1) & lf | np.roll(old, -1, 0) & dn; keep = I.copy()
    I[dn & (k > .1)] = COAT[0]; I[lf] = WARM[2]; I[lf & (k > .15)] = WARM[3]; I[rt] = WARM[2]; I[rt & (k > -.1)] = WARM[3]; I[up] = WARM[3] if warm > .5 else WARM[2]; I[up & (k > -.35)] = WARM[4] if warm > .5 else WARM[3]
    u2 = m & np.roll(up, 1, 0) & (k > .25); I[u2] = WARM[2]
    I[ins] = np.where((up & (k > .2))[..., None], COAT[4], COAT[0])[ins]; b2 = m & np.roll(ins, 1, 0) & (k > .35); I[b2] = keep[b2]
    return m
def horn(name, off):
    m = poly(T(P[name])); p = np.float32(T(P[name])); d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); gy, gx = np.gradient(sm(d, 1)); (ax, ay), = T([(440, 1010)]); a = np.arctan2(yy - ay, xx - ax); rid = ((a * 15) % 1) < .30
    v = .46 + off - .32 * -gy * 1.0 * 1 + .04 * SB; v = np.where(rid, v - .17, v); put(HORN, v, m); I[m & ~np.roll(m, 1, 0)] = HORN[5 if off == 0 else 3]; I[m & ~np.roll(m, -1, 0)] = WARM[2]

FM = np.zeros((H, W), bool); FT = blocks((2, 4), (H * 2, H * 2), 260, 77)
def flame(x, y, w, h, lean=0., seed=0, n=5):                                 # licking tongues on a ragged foot, core low, no closed teardrop
    r = np.random.default_rng(seed); (x, y), = T([(x, y)]); w *= S; h *= S; f = np.full((H, W), -9., np.float32); foot = y + 2.2 * MB + 1.4 * SB + 5 * np.clip(1 - np.abs(xx - x) / w, 0, 1) - 3 + 3 * FT
    for i in range(n):
        q = 1 if i == 0 else r.uniform(.34, .80); ox = r.uniform(-.12, .12) * w if i == 0 else (i / (n - 1) * 2 - 1) * .74 * w; U = (y - yy) / (h * q); ph = r.uniform(0, 6)
        c = x + ox * (1 - .35 * np.clip(U, 0, 1)) + lean * h * U * np.abs(U) + w * .30 * np.sin(U * 4.6 + ph) * np.clip(U, 0, 1); hw = w * (.46 if i == 0 else .32) * np.clip(1 - U, 0, 1) ** .9 * (1 + .25 * np.sin(U * 9 + ph))
        f = np.maximum(f, np.where((yy < foot + 2) & (U < 1), hw - np.abs(xx - c), -9))
    t = np.clip(f / (w * .36), 0, 1); u = np.clip((y - yy) / h, 0, 1); v = .06 + .56 * t * (1 - .45 * u) + .34 * np.exp(-((u - .12) / .26) ** 2) * t + .05 * SB; v = np.where(yy > foot - 1, v - .22, v); put(FIRE, v, f > 0); FM[f > 0] = True
def ember():                                                                # firelight soaking into the fur around each flame
    d = cv2.distanceTransform((~FM).astype(np.uint8), cv2.DIST_L2, 5) + 2.6 * SB + 1.6 * MB; c = GA & ~FM & (I.astype(int).sum(2) < 420) & (I[..., 2] >= I[..., 0])
    for lim, k in ((4.6, COAT[2] // 2 + WARM[0] // 2), (2.7, WARM[0]), (1.3, WARM[1])): I[c & (d < lim)] = k
def reflect():                                                              # broken mirror in the pool, taken from the goat just drawn
    src = I.copy(); g0 = GM.copy()
    for y in range(FY - 6, 428):
        s = int(FY - 3 - (y - FY + 3) * 2.6); o = int(round(2.2 * HB[y, 60] + 1.5 * np.sin(y * 1.9)))
        if s < 0: break
        for x in range(4, W - 4):
            if g0[s, (x + o) % W] and pool[y, x] and not g0[y, x] and HB[y, x] > -.62: c = src[s, (x + o) % W].astype(int); I[y, x] = (c * .55 + WAT[0].astype(int) * .45).astype(np.uint8)

B0 = I.copy()
horn('hornF', -.16); part('earF', -.06, 0, warm=0); part('legFF', -.12, 40, warm=0); part('legHF', -.12, 50, warm=0); part('tail', 0, 60, ang=1.0)
part('legHN', -.03, 60); part('legFN', -.03, 60)
part('body', 0, 1500, [(468, 1210, 78, 130, 8), (782, 1200, 92, 135, 9), (625, 1170, 150, 100, 6), (385, 1090, 62, 120, 5), (440, 1300, 60, 60, 4), (600, 1290, 120, 60, 4)])
part('beard', .02, 50); part('head', .05, 170, [(300, 985, 62, 62, 4), (222, 1050, 40, 34, 3)], ang=2.3); horn('hornN', 0); part('ear', .06, 20, ang=2.4)
e = poly(T([(366, 948), (408, 908), (412, 920), (400, 942), (374, 956)])); put(WARM, .22 + .12 * SB, e)
# face
def L(p, c, w=1): line(T(p), c, w)
L([(266, 962), (280, 952), (300, 950), (324, 958)], COAT[5]); L([(270, 966), (282, 957), (300, 955), (322, 963)], COAT[4]); L([(268, 974), (280, 985), (300, 988), (326, 976)], WARM[4]); L([(272, 978), (284, 990), (302, 993), (322, 984)], COAT[0])
L([(197, 1046), (204, 1040), (213, 1036)], COAT[0], 1); L([(196, 1070), (214, 1071), (232, 1064), (244, 1056)], COAT[0]); L([(206, 1076), (226, 1073), (240, 1064)], WARM[2])
# hoofs
for p in ([(386, 1578), (396, 1560), (432, 1562), (428, 1580)], [(446, 1594), (456, 1572), (500, 1572), (497, 1594)], [(658, 1564), (672, 1548), (712, 1552), (706, 1568)], [(816, 1586), (824, 1564), (865, 1564), (862, 1586)]): m = poly(T(p)); put(HORN, .12 + .22 * SB + .2 * (xx % 7 < 2), m)
# fire on the coat
for a in ((640, 1080, 44, 60, .1, 10), (694, 1074, 60, 130, .06, 11), (764, 1072, 78, 285, .07, 14), (812, 1098, 54, 165, .14, 12), (852, 1134, 36, 105, .22, 13), (345, 1310, 44, 125, -.14, 21), (386, 1360, 34, 80, .1, 22), (656, 1392, 60, 200, .16, 23), (606, 1376, 40, 70, .05, 25), (878, 1510, 32, 165, .10, 26), (512, 1556, 26, 100, .16, 27), (562, 884, 22, 74, -.05, 28), (916, 1210, 24, 60, .2, 31)): flame(*a)
ember()
GM = (I != B0).any(2); reflect()
for x, y, r in ((407, 1580, 44), (473, 1594, 62), (686, 1566, 46), (840, 1586, 60)):                                        # rings round the hoofs
    (a, b), = T([(x, y)])
    for q, c in ((1, WAT[5]), (1.7, WAT[4])):
        t = np.linspace(.12 * np.pi, .92 * np.pi, 60)
        for i, z in enumerate(t):
            if (i // 7) % 3 != 2: dot(a + np.cos(z) * r * q * S, b + np.sin(z) * r * q * S * .24, c)

# ---- plants on the rim
def bush(x, y, r, seed, off=0.):
    q = np.random.default_rng(seed)
    for _ in range(int(r * 5)):
        a, d = q.uniform(0, np.pi * 2), q.uniform(0, 1) ** .5; cx, cy = x + np.cos(a) * d * r * 1.35, y + np.sin(a) * d * r * .8; w, h = q.integers(2, 5), q.integers(1, 4); v = .42 + off - .42 * np.sin(a) * d + .22 * np.cos(a) * d + q.uniform(-.16, .16)
        X, Y = int(cx), int(cy); I[max(Y, 0):max(Y + h, 0), max(X, 0):max(X + w, 0)] = LEAF[int(np.clip(v * 6, 0, 5))]
for i, (x, y, r) in enumerate(((10, 412, 15), (24, 424, 12), (70, 431, 9), (88, 434, 12), (112, 438, 9), (150, 438, 9), (172, 435, 13), (195, 431, 10), (246, 423, 13), (262, 410, 15), (16, 398, 9), (256, 395, 9))): bush(x, y, r, 60 + i)
bush(132, 441, 7, 90); bush(100, 540, 8, 91, -.12); bush(172, 541, 9, 92, -.08); bush(184, 536, 6, 93)
q = np.random.default_rng(5)
for x in list(q.integers(64, 204, 26)) + list(q.integers(4, 30, 7)) + list(q.integers(238, 264, 7)):                       # hanging vines
    if abs(x - CX) < 26: continue
    n = int(q.integers(8, 44)); y0 = 432 if 60 < x < 210 else 424
    for j in range(n):
        if q.random() < .86: dot(x + (q.random() < .12), y0 + j, LEAF[int(np.clip(4.6 - 3.6 * j / n + q.uniform(-1, .6), 0, 5))])
for x in q.integers(62, 206, 60): h = q.integers(3, 9); line([(x, 433), (x + q.integers(-2, 3), 433 - h)], LEAF[q.integers(2, 6)])

# ---- star, rune, sparks
sx, sy = 143, 138
for r, c in ((17, SKY[4]), (11, WARM[5])): m = np.hypot(xx - sx, yy - sy) + 2.2 * SB < r; I[m & (((xx + yy) % 2 == 0) | (r < 12))] = c if r > 12 else SKY[5]
def star(L1, L2, D, c):
    dx, dy = np.abs(xx - sx), np.abs(yy - sy); I[(dx * L1 / 2.6 + dy < L1) | (dy * L2 / 2.4 + dx < L2) | ((np.abs(dx - dy) < 1) & (dx < D))] = c
star(25, 18, 8, FIRE[2]); star(21, 15, 6, FIRE[4]); star(13, 9, 4, FIRE[5])
RX, RY, RH = 138, 166, 31
def rune(w, c): cv2.fillPoly(I, [np.int32([(RX - w, RY - w), (RX + 3 + w, RY - w + 1), (RX + 15 + w, RY + 11), (RX + 14 + w, RY + 14 + w), (RX + 3 + w, RY + 6 + w), (RX + 3 + w, RY + RH + w), (RX - w, RY + RH - 1 + w)])], tuple(int(z) for z in c))
rune(2, WARM[0]); rune(1, FIRE[1]); rune(0, FIRE[4]); m = (np.abs(I.astype(int) - FIRE[4]).sum(2) == 0) & (xx > RX - 1) & (xx < RX + 18) & (yy > RY - 1) & (yy < RY + RH + 1); put(FIRE, .98 - .52 * (yy - RY) / RH + .05 * SB, m)
q = np.random.default_rng(9)
for bx, by, sp, n in ((785, 960, 90, 30), (560, 800, 36, 9), (320, 1260, 40, 9), (890, 1380, 30, 7), (670, 1250, 40, 6)):
    for _ in range(n):
        (a, b), = T([(bx + q.normal(0, sp), by - abs(q.normal(0, sp * 1.2)))]); c = FIRE[q.integers(2, 6)]
        if GM[int(b), int(a)]: continue
        dot(a, b, c)
        if q.random() < .5: dot(a, b - 1, c)
if __name__ == '__main__': k = int(sys.argv[2]) if len(sys.argv) > 2 else 4; cv2.imwrite(sys.argv[1], np.kron(I[..., ::-1], np.ones((k, k, 1), np.uint8)))
