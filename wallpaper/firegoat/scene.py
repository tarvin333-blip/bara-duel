"""Fire goat live wallpaper. python3 scene.py out.mp4 [--T 8] [--size 916] | --still out.png [--at .2]
Paintings by the user (goat, chalice); code cuts, warps and adds light. Units = goat.webp pixels, y shifted by PT."""
import sys, subprocess, argparse
from multiprocessing import Pool
import numpy as np, cv2
from scipy import ndimage as N
import comp as C
cv2.setNumThreads(1); TAU = 2 * np.pi
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--T', type=float, default=8); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--size', default='tall'); ap.add_argument('--still', action='store_true'); ap.add_argument('--notitle', action='store_true'); ap.add_argument('--at', type=float, default=0.); A = ap.parse_args()
PT, PB, W, H0 = 230, 207, 1125, 2000; HT = H0 + PT + PB                 # painting extended for tall phones
OW, OH = 1080, 2340; Z = OW / W
def k(n): return n if A.T > 5 else max(1, round(n * .45))
def sn(t, n=1, ph=0.): return np.sin(TAU * (k(n) * t + ph))
def remap(im, x, y, b=cv2.BORDER_CONSTANT): return cv2.remap(im, np.asarray(x, np.float32), np.asarray(y, np.float32), cv2.INTER_LINEAR, borderMode=b)
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def g(a, s): return cv2.GaussianBlur(a, (0, 0), s)
TY = 1938                                                                # title top
CUP = (580, 1890, .272)                                                  # foot centre x, foot y, scale

PROF = [(690, 616, 1313), (740, 627, 1306), (790, 645, 1292), (840, 670, 1268), (880, 700, 1236), (920, 742, 1192), (950, 787, 1143), (975, 842, 1086), (992, 893, 1040), (1004, 901, 1034), (1016, 910, 1026), (1030, 926, 1010), (1060, 936, 1000), (1100, 942, 994), (1140, 938, 1000), (1165, 926, 1008), (1182, 921, 1012), (1196, 930, 1004), (1215, 938, 998), (1260, 942, 996), (1300, 940, 1002), (1340, 930, 1012), (1375, 912, 1030), (1400, 890, 1050)]
def cupmask():                                                           # measured outline: the shaded side is as dark as the background, so no threshold finds it
    ys = np.arange(690, 1401); p = np.float32(PROF); l, r = np.interp(ys, p[:, 0], p[:, 1]), np.interp(ys, p[:, 0], p[:, 2]); m = np.zeros((1932, 1932), np.uint8)
    cv2.fillPoly(m, [np.int32(np.r_[np.c_[l, ys], np.c_[r, ys][::-1]] * 16)], 255, cv2.LINE_AA, 4)
    cv2.ellipse(m, (965 * 16, 641 * 16), (355 * 16, 104 * 16), 1.2, 0, 360, 255, -1, cv2.LINE_AA, 4); cv2.ellipse(m, (966 * 16, 1469 * 16), (212 * 16, 85 * 16), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
    return g(m.astype(np.float32) / 255, 1.6)
def build():
    B = C.B.copy(); L = {}
    # painted sparks would hang still in the air: paint them out, moving ones replace them
    hot = (B[..., 2] - B[..., 0] > .16) & (B[..., 2] > .28); l, n = N.label(hot, np.ones((3, 3))); a = N.sum(hot, l, range(n + 1)); ob = N.find_objects(l); m = np.zeros(hot.shape, np.uint8)
    solid = cv2.dilate((np.isin(l, np.where(a > 160)[0]) & (l > 0)).astype(np.uint8), np.ones((9, 9)))
    for i in range(1, n + 1):
        if a[i] <= 160 and ob[i - 1][0].stop < 1480 and not solid[l == i].any(): m[l == i] = 255
    yy, xx = np.mgrid[:H0, :W]; bl = B.max(2) - cv2.medianBlur((B.max(2) * 255).astype(np.uint8), 21) / 255. > .13; l2, n2 = N.label(bl, np.ones((3, 3))); a2 = N.sum(bl, l2, range(n2 + 1)); m[(l2 > 0) & (a2[l2] < 170) & (((xx > 455) & (xx < 640) & (yy > 720) & (yy < 850)) | ((xx > 700) & (yy > 840) & (yy < 1010))) & (solid == 0)] = 255
    m[(xx > 330) & (xx < 850) & (yy > 1080) & (yy < 1400) & (solid > 0)] = 0
    B8 = (B * 255).astype(np.uint8); B = np.where(cv2.dilate(m, np.ones((7, 7)))[..., None] > 0, cv2.inpaint(B8, cv2.dilate(m, np.ones((7, 7))), 5, cv2.INPAINT_TELEA) / 255., B).astype(np.float32)
    def pad(a):
        lo = cv2.GaussianBlur(a, (0, 0), 24, borderType=cv2.BORDER_REPLICATE); hi = (a - lo)[70:330]; e = 60                # the outer 60 px are the painting's worn edge
        o = np.zeros((HT, W, 3), np.float32); o[PT:PT + H0] = a; tile = np.concatenate([hi, hi[::-1]] * 2)
        for sl, ref, d in ((slice(0, PT + e + 60), lo[e + 60:e + 180].mean(0), -1), (slice(PT + H0 - e - 60, HT), lo[H0 - e - 160:H0 - e - 60].mean(0), 1)):
            n_ = sl.stop - sl.start; ref = cv2.GaussianBlur(ref[None], (0, 0), 40)[0]; new = ref[None] * np.linspace(1 if d > 0 else .72, .72 if d > 0 else 1, n_)[:, None, None] + tile[:n_]
            w = ss(0, 60, np.arange(n_)) if d > 0 else 1 - ss(n_ - 60, n_, np.arange(n_)); o[sl] = new * w[:, None, None] + np.where(np.isfinite(o[sl]), o[sl], 0) * (1 - w[:, None, None])
        return np.clip(o, 0, 1).astype(np.float32)
    head = np.exp(-(((xx - 400) / 170) ** 2 + ((yy - 880) / 110) ** 2)); L['base'] = pad(B + B * head[..., None].astype(np.float32) * np.float32([.10, .28, .42]))
    # light: star core, star halo, rune body, rune glow (black = no light)
    Zr = np.zeros_like(B); cx, cy = C.STAR; r = np.hypot(C.xx - cx, C.yy - cy)
    st = np.maximum.reduce([C.ray(cx, cy, np.pi / 2, 96, 4.8), C.ray(cx, cy, 0, 66, 4.2), C.ray(cx, cy, np.pi / 4, 34, 3.2), C.ray(cx, cy, -np.pi / 4, 34, 3.2)])
    s = C.add(Zr, st * .92 * C.grain, C.GOLD); L['star'] = pad0(C.add(s, g(st, 1) * np.exp(-(r / 22) ** 2), C.HOT))
    L['halo'] = pad0((.15 * np.exp(-(r / 130) ** 1.1) + .32 * np.exp(-(r / 28) ** 2))[..., None] * (C.EMB * .55 + C.GOLD * .45) * C.grain[..., None])
    m = C.rune(*C.RUNE); t = np.clip((yy - C.RUNE[1] + C.RUNE[2] / 2) / C.RUNE[2], 0, 1)[..., None]; col = C.GOLD * (1 - t) + (C.GOLD * .45 + C.EMB * .55) * t
    L['rune'] = pad0((m * np.clip(.90 + .10 * C.nz(2) + .03 * C.nz(7), .5, 1))[..., None] * col); L['glow'] = pad0(g(m, 40)[..., None] * .95 * (C.EMB * .7 + C.GOLD * .2) + g(m, 11)[..., None] * .5 * C.EMB)
    # chalice: silhouette from its own light against the black
    c = cv2.imread(C.os.path.dirname(C.os.path.abspath(__file__)) + '/src/cup.webp').astype(np.float32) / 255; c = cv2.resize(c, (1932, 1932)); al = cupmask()
    z = CUP[2]; q = np.dstack([c * al[..., None] * 1.18, al])[480:1620, 560:1370]; q = cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); L['cup'] = np.clip(q, 0, 1); L['cupat'] = (965 - 560) * z, (1552 - 480) * z
    # title (title.js draws the mask): same gold to ember as the rune, dry-brush grain
    m = cv2.resize(cv2.imread(C.os.path.dirname(C.os.path.abspath(__file__)) + '/src/title.png', 0), (W, 230), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; t = np.linspace(-.1, 1.1, 230)[:, None, None].clip(0, 1); t = np.float32(t)
    L['ti'] = (m * np.clip(.92 + .09 * C.nz(1.6)[:230] + .05 * C.nz(5)[:230], .5, 1))[..., None] * (C.GOLD * (1 - t) + (C.GOLD * .5 + C.EMB * .5) * t); L['tg'] = g(m, 16)[..., None] * .50 * C.EMB + g(m, 5)[..., None] * .22 * C.EMB
    rng = np.random.default_rng(11); src = [(780, 1040, 90), (780, 1010, 60), (700, 1050, 50), (548, 850, 16), (548, 850, 16), (665, 1330, 30), (345, 1290, 25), (890, 1430, 14), (835, 1090, 30)]
    L['sp'] = [(*src[i % len(src)], rng.uniform(170, 380), rng.uniform(0, 1), rng.uniform(1.5, 3.1), rng.uniform(-40, 50), rng.integers(1, 3)) for i in range(34)]
    f = np.random.default_rng(2).standard_normal((160, 280)).astype(np.float32); f = cv2.GaussianBlur(np.tile(f, (1, 3)), (0, 0), 26, sigmaY=9)[:, 280:560]; f = (f - f.min()) / (f.max() - f.min()); L['fog'] = np.tile(ss(.42, 1., f), (1, 2))
    return L
def pad0(a): return cv2.copyMakeBorder(a.astype(np.float32), PT, PB, 0, 0, cv2.BORDER_CONSTANT)

# flames: centre x, y, radii, root y (the part below it holds still), strength, phase
FL = [(548, 838, 34, 62, 868, 7, .0), (775, 990, 60, 120, 1062, 13, .2), (690, 1040, 60, 42, 1066, 7, .55), (850, 1090, 48, 62, 1120, 7, .7), (345, 1290, 52, 76, 1350, 8, .35), (672, 1320, 50, 92, 1385, 11, .85), (884, 1430, 28, 96, 1490, 9, .1), (516, 1510, 22, 56, 1550, 6, .6)]
def field(X, Y, t):
    dx = np.zeros_like(X); dy = np.zeros_like(X)
    for x, y, rx, ry, root, amp, ph in FL:
        w = np.exp(-(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2) ** 1.5) * ss(root + 8, y - ry * .7, Y)
        dx += w * amp * (sn(t, 6, Y / 95 + ph) + .55 * sn(t, 9, Y / 48 + X / 90 + ph * 2)); dy += w * amp * (.9 * sn(t, 5, ph * 3 + X / 80) + .5 * sn(t, 8, Y / 70 + ph))
    def rot(px, py, deg, w): a = np.deg2rad(deg) * w; return -(Y - py) * a, (X - px) * a
    for px, py, deg, w in ((855, 1150, 4.5 * sn(t, 2, .1), ss(862, 925, X) * ss(1105, 1135, Y) * (1 - ss(1225, 1250, Y))),            # tail
                           (262, 1078, 3.6 * sn(t, 2, .4), ss(1080, 1165, Y) * (1 - ss(278, 306, X)) * (1 - ss(1175, 1200, Y))),       # beard
                           (365, 950, 7 * np.exp(-((t - .62) / .018) ** 2) - 5 * np.exp(-((t - .665) / .018) ** 2), (1 - ss(30, 62, np.hypot(X - 402, Y - 922))))):
        a, b = rot(px, py, deg, w); dx += a; dy += b
    w = np.exp(-(((X - 640) / 230) ** 2 + ((Y - 1190) / 130) ** 2)); br = sn(t, 2, .15); dx += (X - 640) * .006 * w * br; dy += (Y - 1080) * .012 * w * br              # breath
    w = np.exp(-(((X - 340) / 230) ** 2 + ((Y - 960) / 190) ** 2)); dy += 2.2 * w * sn(t, 2, .05)                                                             # head follows it
    f = 1 - ss(1150, 1215, Y) * 0; w = ss(1230, 1300, Y) * (1 - ss(1425, 1452, Y)) * np.maximum(1 - ss(170, 290, X), ss(935, 1000, X)); dx += 13 * w * sn(t, 1, Y / 500); dy += 4 * w * sn(t, 1, X / 420 + .3)   # clouds
    leg = np.maximum.reduce([np.exp(-(((X - x) / 34) ** 2)) for x in (415, 480, 690, 842)]) * (1 - ss(1590, 1612, Y)); d = ss(1475, 1900, Y); w = ss(1470, 1520, Y) * (1 - leg)
    dx += w * (2.0 + 6.5 * d) * (sn(t, 3, Y / (34 + 40 * d)) + .5 * sn(t, 4, -Y / 23 + X / 400)); dy += w * (1.2 + 2 * d) * sn(t, 3, X / 260 + Y / 60)                    # water
    return dx, dy

def add(F, m): F += (1 - F) * m
def frame(t):
    L = LY; zm = 1.012 + .008 * sn(t, 1); cx, cy = W / 2, 1000 + PT
    X, Y = np.meshgrid(((np.arange(OW, dtype=np.float32) + .5) / Z - cx) / zm + cx, ((np.arange(OH, dtype=np.float32) + .5) / Z - cy) / zm + cy); Yi = Y - PT
    s = 3; dx, dy = field(X[::s, ::s], Yi[::s, ::s], np.float32(t)); dx = cv2.resize(dx.astype(np.float32), (OW, OH)); dy = cv2.resize(dy.astype(np.float32), (OW, OH))
    rm = lambda im, ox=0., oy=0.: remap(im, X - ox - .5, Y - oy - .5)
    F = remap(L['base'], X - dx - .5, Y - dy - .5, cv2.BORDER_REFLECT)
    P = lambda x, y: (((x - cx) * zm + cx) * Z, ((y + PT - cy) * zm + cy) * Z)
    # firelight: warm pixels near each flame breathe, a soft glow spills around it
    xs, ys = X[::6, ::6], Yi[::6, ::6]; G = np.zeros(xs.shape, np.float32); S = np.zeros(xs.shape, np.float32)
    for x, y, rx, ry, root, amp, ph in FL:
        f = .5 + .28 * sn(t, 5, ph) + .14 * sn(t, 8, ph * 2) + .10 * sn(t, 13, ph * 5); G += np.exp(-(((xs - x) / (rx * 1.7)) ** 2 + ((ys - y) / (ry * 1.4)) ** 2)) * f; S += np.exp(-(((xs - x) / (rx * 2.6)) ** 2 + ((ys - y + 10) / (ry * 2.0)) ** 2)) * f * amp / 11
    G = cv2.resize(G, (OW, OH))[..., None]; S = cv2.resize(S, (OW, OH))[..., None]; warm = np.clip((F[..., 2:] - F[..., :1]) * 1.8, 0, 1)
    F = F * (1 + .75 * G * warm); add(F, S * np.float32([.012, .045, .105]))
    # low mist sliding along the horizon, wraps once per loop
    fh = L['fog'].shape[1] // 2; y0, y1 = int(P(0, 1330)[1]), int(P(0, 1560)[1]); fx = (np.arange(OW) / OW * fh * .40)[None, :].astype(np.float32); fy = np.linspace(0, 159, y1 - y0, dtype=np.float32)[:, None]
    env = (np.sin(np.pi * np.linspace(0, 1, y1 - y0)) ** 1.6)[:, None]; M = 0
    for sp_, o in ((1, 0), (-1, 77)): M = M + remap(L['fog'], np.broadcast_to((fx + o + sp_ * t * fh) % fh, (y1 - y0, OW)).astype(np.float32), np.broadcast_to(fy, (y1 - y0, OW)).copy())
    add(F[y0:y1], (M * env * .085)[..., None] * np.float32([1., .80, .62]))
    # star and rune
    fl = 3.2 * sn(t, 1, .2); p = .5 + .5 * sn(t, 2, -.1); q = .5 + .5 * sn(t, 2, -.28)
    yb = slice(int(P(0, 60)[1]), int(P(0, 1000)[1])); Fy = F[yb]
    def rs(im, oy): return remap(im, X[yb] - .5, Y[yb] - oy - .5)
    add(Fy, rs(L['halo'], 0) * (.75 + .6 * p)); add(Fy, rs(L['star'], 0) * (.80 + .2 * p)); add(Fy, np.clip(rs(L['glow'], fl) * (.55 + .95 * q), 0, 1)); ru = rs(L['rune'], fl); sw = .5 + .5 * np.sin(TAU * (k(2) * t - (Y[yb] - PT - 690) / 300 - .28))[..., None]; add(Fy, ru * (.74 + .26 * sw))
    # rings opening on the water, from the chalice and the hooves
    R = np.zeros((OH, OW), np.uint8); yb0 = int(P(0, 1500)[1])
    for x, y, r0, r1, a, off in ((CUP[0], CUP[1] - 14, 60, 330, 1., 0), (CUP[0], CUP[1] - 14, 60, 330, 1., .5), (450, 1590, 50, 190, .55, .3), (840, 1580, 40, 160, .5, .75)):
        u = (k(2) * t + off) % 1; e = np.sin(np.pi * u) ** 1.2 * (1 - .45 * u) * a; X0, Y0 = P(x, y); rr = (r0 + (r1 - r0) * u) * Z
        o = np.zeros_like(R); cv2.ellipse(o, (int(X0 * 16), int(Y0 * 16)), (int(rr * 16), int(rr * .2 * 16)), 0, 0, 360, int(150 * e), 2, cv2.LINE_AA, 4); R = np.maximum(R, o)
    br = np.clip(.42 + .6 * np.sin(X[yb0:] / 41 + 2.1 * np.sin(Yi[yb0:] / 17)) + .3 * np.sin(X[yb0:] / 13), .06, 1)                         # broken like a dry brush
    add(F[yb0:], (cv2.GaussianBlur(R[yb0:], (0, 0), .8) / 255. * br * .62)[..., None] * np.float32([.42, .60, .78]))
    chalice(F, t, P, zm)
    if not A.notitle:                                                                                                       # lit from below, a slow gleam passes once a loop; it does not zoom with the scene
        a = int((TY + PT) * Z); b = min(OH, a + int(230 * Z)); mx, my = np.meshgrid((np.arange(OW) + .5) / Z, (np.arange(a, b) + .5) / Z - TY - PT); q = .5 + .5 * sn(t, 2, -.45); d = F[a:b]
        gl = np.exp(-((mx + (my - 100) * .4 - (150 + 830 * ss(.30, .72, t))) / 55) ** 2) * np.sin(np.pi * np.clip((t - .30) / .42, 0, 1)) ** .5; ti = remap(L['ti'], mx - .5, my - .5)
        d *= 1 - .45 * remap(L['tg'], mx - .5, my - .5).max(2, keepdims=True); add(d, remap(L['tg'], mx - .5, my - .5) * (.55 + .6 * q)); add(d, np.clip(ti * (.80 + .12 * q + .5 * gl[..., None]), 0, 1))
    # sparks: short dashes that sway, cool and fade
    for x, y, sp_, rise, ph, r, dr, n in L['sp']:
        u = (k(n) * t + ph) % 1; a = np.clip(min(u * 9, (1 - u) * 2.2), 0, 1) * (.72 + .28 * np.sin(TAU * (u * 5 + ph))); sx = x + sp_ * np.sin(ph * 40) + dr * u + 13 * np.sin(TAU * (u * 1.4 + ph)); X0, Y0 = P(sx, y - rise * u ** .85)
        i, j = int(X0), int(Y0); 
        if not (14 < i < OW - 14 and 14 < j < OH - 14): continue
        yy, xx = np.mgrid[-13:14, -13:14].astype(np.float32); vx = xx - (X0 - i); vy = yy - (Y0 - j); vx = vx + vy * .35 * np.cos(TAU * (u * 1.4 + ph)); rr = r * (1 - .45 * u)
        co = np.exp(-(vx / rr) ** 2 - (vy / (rr * 1.6)) ** 2); hl = np.exp(-(vx ** 2 + vy ** 2) / 50.) * .16; c = C.HOT * (1 - u) ** 2 + np.float32([.16, .50, .98]) * (1 - (1 - u) ** 2)
        add(F[j - 13:j + 14, i - 13:i + 14], np.clip((co * a)[..., None] * c + (hl * a)[..., None] * C.EMB, 0, 1))
    F += DITH
    return (np.clip(F, 0, 1) * 255 + .5).astype(np.uint8)

def chalice(F, t, P, zm):
    c = LY['cup']; h, w = c.shape[:2]; ax, ay = LY['cupat']; z = Z * zm; X0, Y0 = P(CUP[0], CUP[1]); X0 += 2.5 * sn(t, 1, .25)
    fire = .5 + .3 * sn(t, 5, .85) + .2 * sn(t, 8, .7); bw, bh = int(w * z) + 40, int(h * z * 1.75) + 20; x0, y0 = int(X0 - ax * z) - 20, int(Y0 - ay * z) - 10
    xx, yy = np.meshgrid(np.arange(bw, dtype=np.float32) + x0 - X0, np.arange(bh, dtype=np.float32) + y0 - Y0); u, v = xx / z + ax, yy / z
    # reflection first: flipped at the foot, squashed, broken by the water
    dep = np.clip(v / (h * .40), 0, 1); wob = (1.5 + 7 * dep) * (sn(t, 3, v / (15 + 14 * dep)) + .5 * sn(t, 4, -v / 9)); r = remap(c, (u + wob).astype(np.float32), (ay - 12 - v / .40).astype(np.float32)); r = r * ((v > -12) * (1 - dep) ** 1.1 * .55)[..., None]
    d = F[y0:y0 + bh, x0:x0 + bw]; hh, ww = d.shape[:2]; r = r[:hh, :ww]; d *= 1 - r[..., 3:] * .8; d += r[..., :3]
    m = remap(c, u, (v + ay))[:hh, :ww]; a = m[..., 3:]; rgb = m[..., :3]
    vy = (v[:hh, :ww] + ay) / h; inn = ((vy > .06) & (vy < .20))[..., None] * a; warm = np.clip((rgb[..., 2:] - rgb[..., :1]) * 2.2, 0, 1)                         # the liquid catches the fire
    rgb = rgb * (.94 + .16 * fire + warm * (.15 + .5 * fire * (.35 + .65 * inn))); d *= 1 - a; d += rgb
    # contact: the foot sits in the water
    q = np.exp(-((xx[:hh, :ww] / (62 * z)) ** 2 + ((yy[:hh, :ww] + 2) / 5.) ** 2))[..., None] * .22; d += (1 - d) * q * np.float32([.30, .52, .74])

LY = build(); DITH = (np.random.default_rng(1).random((OH, OW, 1), np.float32) - .5) / 110
def fit(f):
    if A.size == 'tall': return f
    s = cv2.resize(f, (886, 1920), interpolation=cv2.INTER_AREA)[:, 24:-24]; p = 121; w = ss(0, 60, np.arange(60))[None, :, None]     # sides: edge colour carried on + grain, no mirror
    o = cv2.copyMakeBorder(s, 0, 0, p, p, cv2.BORDER_REPLICATE).astype(np.float32)
    for a in (o, o[:, ::-1]):
        e = cv2.GaussianBlur(a[:, p + 10:p + 70].mean(1, keepdims=True), (0, 0), sigmaX=.1, sigmaY=9); new = e * np.linspace(.8, 1, p + 60)[None, :, None] + SIDE; w = ss(p, p + 60, np.arange(p + 60))[None, :, None]; a[:, :p + 60] = new * (1 - w) + a[:, :p + 60] * w
    return (np.clip(o, 0, 255) + .5).astype(np.uint8)
SIDE = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 5, (1920, 181, 1)).astype(np.float32), (0, 0), .9)[..., None]
NF = int(round(A.T * A.fps))
def job(i): return fit(frame(i / NF)).tobytes()
if __name__ == '__main__':
    if A.still: cv2.imwrite(A.out, fit(frame(A.at))); sys.exit()
    w, h = (OW, OH) if A.size == 'tall' else (1080, 1920)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(A.fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '17', '-aq-mode', '3', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(job, range(NF)): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
