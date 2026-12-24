"""Layered 2.5D rig for the "ดูดวงฟรี" live wallpaper.
python3 rig.py out.mp4 [--T 6] [--fps 30] [--nologo] [--size tall|916]   render the loop
python3 rig.py --still out.png [--at 0.25]                              one frame
Art units are the 756x1344 source canvas. Every motion is an integer harmonic of T, so the loop is seamless."""
import sys, os, subprocess, argparse
from multiprocessing import Pool
import numpy as np, cv2
from scipy import ndimage as N
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/'
cv2.setNumThreads(1)
W, H = 1320, 2340            # wide master; "tall" crops the middle 1080
S = 1.28; OX = (W - 756 * S) / 2; OY = 435
UP = 2                       # source upscale before warping
TAU = 2 * np.pi

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--T', type=float, default=6); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--nologo', action='store_true'); ap.add_argument('--size', default='tall')
ap.add_argument('--parts', action='store_true'); ap.add_argument('--still', action='store_true'); ap.add_argument('--at', type=float, default=0.)
A = ap.parse_args()

def k(n): return n if A.T >= 5 else max(1, round(n / 2))       # keeps the speed similar on the short clip
def sn(t, n=1, ph=0.): return np.sin(TAU * (k(n) * t + ph))
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)

# ---------- loading and splitting ----------
def load(f):
    a = cv2.imread(SRC + f, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    a[..., 3][a[..., 3] < .04] = 0
    l, n = N.label(a[..., 3] > .04); s = N.sum(np.ones_like(l), l, range(n + 1)); s[0] = 0
    a[..., 3] *= (s >= 30)[l]
    return a, l, s

class Layer:
    def __init__(self, im, warp=None, depth=0., pad=14, up=UP):
        ys, xs = np.where(im[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        c = im[y0:y1, x0:x1].copy(); c[..., :3] *= c[..., 3:]
        c = cv2.copyMakeBorder(c, 4, 4, 4, 4, cv2.BORDER_CONSTANT)
        b = cv2.resize(c, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
        b = b + .45 * (b - cv2.GaussianBlur(b, (0, 0), 1.3))     # crisper line art after the upscale
        b[..., 3] = np.clip(b[..., 3], 0, 1); b[..., :3] = np.clip(b[..., :3], 0, b[..., 3:])
        self.im, self.x, self.y, self.up = b, x0 - 4, y0 - 4, up
        self.box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad); self.warp = warp; self.depth = depth
        self.c = ((x0 + x1) / 2, (y0 + y1) / 2)
    def render(self, t, cam):
        dx, dy = OX + cam[0] * self.depth, OY + cam[1] * self.depth
        a = max(0, int(self.box[0] * S + dx)); b = min(W, int(self.box[2] * S + dx) + 1)
        c = max(0, int(self.box[1] * S + dy)); d = min(H, int(self.box[3] * S + dy) + 1)
        X, Y = np.meshgrid((np.arange(a, b, dtype=np.float32) - dx) / S, (np.arange(c, d, dtype=np.float32) - dy) / S)
        if self.warp: X, Y = self.warp(X, Y, t)
        mx = ((X - self.x + .5) * self.up - .5).astype(np.float32); my = ((Y - self.y + .5) * self.up - .5).astype(np.float32)
        return a, c, cv2.remap(self.im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

def rot(X, Y, px, py, deg, w=1., sc=1.):
    """inverse-map a rotation (deg, clockwise on screen) and scale about a pivot, weighted by w"""
    r = -np.deg2rad(deg) * w; c, s = np.cos(r), np.sin(r); q = 1 + (1 / sc - 1) * w
    x, y = (X - px) * q, (Y - py) * q
    return px + c * x - s * y, py + s * x + c * y

# ---------- rigs ----------
def w_swirl(X, Y, t):
    e = .55 + .45 * ss(60, 230, np.hypot((X - 375) * 1.15, (Y - 740) * .62))
    dx = 4.2 * sn(t, 1, Y / 210 + X / 900) + 2.0 * sn(t, 2, Y / 95 - X / 300 + .3)
    dy = 3.2 * sn(t, 1, X / 190 + Y / 400 + .2) + 1.6 * sn(t, 2, Y / 120 + X / 160)
    return X - dx * e, Y - dy * e

def w_goat(X, Y, t):
    Y = Y - 5 * sn(t, 1, .1); X, Y = rot(X, Y, 440, 600, 1.3 * sn(t, 1, .3))
    # breathing belly
    w = np.exp(-(((X - 430) / 60) ** 2 + ((Y - 635) / 45) ** 2)); X = X - (X - 430) * .03 * w * sn(t, 2); Y = Y - (Y - 635) * .03 * w * sn(t, 2)
    # wing flap (bends from the shoulder, still next to the horn)
    w = ss(548, 625, X) * (1 - ss(572, 604, Y)); X, Y = rot(X, Y, 530, 575, -9 * sn(t, 2, .05) - 2, w)
    # cape ripple travelling to the tips
    w = ss(535, 660, X) * ss(578, 606, Y) * (1 - ss(655, 668, Y) * (1 - ss(560, 580, X)))
    p = X / 95; Y = Y - 9 * w * sn(t, 2, -p + .1); X = X - 4 * w * sn(t, 2, -p + .35)
    # tail
    w = ss(512, 545, X) * ss(660, 674, Y) * (1 - ss(552, 566, X)); X, Y = rot(X, Y, 506, 685, 9 * sn(t, 3), w)
    # feet dangle
    w = ss(660, 715, Y) * (1 - ss(495, 508, X)); X = X - 4.5 * w * sn(t, 1, .45)
    # flame flicker, the arrow itself stays straight
    arrow = np.abs((Y - 497) - (X - 235) * .27); w = (1 - ss(268, 312, X)) * ss(6, 34, arrow)
    X = X - w * (3.4 * sn(t, 3, Y / 42 + X / 80) + 2.2 * sn(t, 5, Y / 25)); Y = Y - w * (3.6 * sn(t, 4, X / 38 + Y / 60) + 2.0 * sn(t, 5, X / 24 + .4))
    return X, Y

def twitch(t, at, n=2, wd=.05):
    d = (t - at + .5) % 1 - .5; return np.exp(-(d / wd) ** 2) * np.sin(TAU * d / wd * n / 4)

def w_cat(X, Y, t):
    b = .012 * sn(t, 2); w = 1 - ss(300, 345, X); Y = Y + (Y - 1108) * -b * w * (1 - ss(1100, 1112, Y))
    # whole upper body rocks with the pour
    w = (1 - ss(985, 1075, Y)) * (1 - ss(300, 380, X)); X, Y = rot(X, Y, 225, 1070, 1.1 * sn(t, 1), w)
    # head nod
    w = (1 - ss(955, 1022, Y)) * (1 - ss(238, 300, X) * ss(925, 960, Y)); X, Y = rot(X, Y, 222, 1000, 2.6 * sn(t, 2, .2), w)
    # ears
    w = 1 - ss(20, 58, np.hypot(X - 138, Y - 925)); X, Y = rot(X, Y, 172, 945, 11 * twitch(t, .3), w)
    w = 1 - ss(12, 44, np.hypot(X - 232, Y - 872)); X, Y = rot(X, Y, 238, 905, 12 * twitch(t, .72), w)
    # tail
    w = (1 - ss(135, 205, X)) * ss(1022, 1052, Y); X, Y = rot(X, Y, 205, 1098, 7.5 * sn(t, 2, .1), w)
    # right paw
    w = (1 - ss(20, 46, np.hypot(X - 326, Y - 1055))); X, Y = rot(X, Y, 300, 1090, 5 * sn(t, 3, .4), w)
    # stream wobble
    w = ss(1010, 1075, Y) * ss(345, 372, X); X = X - 1.8 * w * sn(t, 3, -Y / 60)
    return X, Y

def cup_rig(cx, cy, tilt, ph, amp, rim):
    """rim: height of the water line above the cup centre, along the cup's own up axis"""
    ux, uy = np.sin(np.deg2rad(tilt)), -np.cos(np.deg2rad(tilt))
    def f(X, Y, t):
        Y = Y - 5 * amp * sn(t, 1, ph); X, Y = rot(X, Y, cx, cy, 4.5 * amp * sn(t, 1, ph + .25))
        h = (X - cx) * ux + (Y - cy) * uy; s = -(X - cx) * uy + (Y - cy) * ux
        w = ss(rim, rim + 60, h)
        st = 7 * w * sn(t, 3, ph) + 2.5 * w * sn(t, 4, ph + s / 60); la = 5.5 * w * sn(t, 2, ph * 2 + h / 130)
        return X - ux * st + uy * la, Y - uy * st - ux * la
    return f

def bob(c, ph, a=1.):
    def f(X, Y, t):
        Y = Y - 7 * a * abs(np.sin(np.pi * (k(2) * t + ph))) * -1 - 3; return rot(X, Y, *c, 10 * sn(t, 2, ph))
    return f
def twk(c, ph, n=2):
    def f(X, Y, t): return rot(X, Y, *c, 9 * sn(t, 1, ph), 1., .9 + .2 * sn(t, n, ph))
    return f

STAR = (377.5, 235.5); ST = .88                       # main star shrunk toward its lower tip
def starfit(X, Y): return 378 + (X - 378) / ST, 384 + (Y - 384) / ST
def w_star(X, Y, t):
    X, Y = starfit(X, Y); return rot(X, Y, *STAR, 3.5 * sn(t, 1), 1., 1 + .035 * sn(t, 2))
def w_ring(X, Y, t):
    X, Y = starfit(X, Y); return rot(X, Y, *STAR, 90 * t, 1., 1 + .03 * sn(t, 2, .5))
def w_rune(X, Y, t): return rot(X, Y - 2.5 * sn(t, 1, .2), 372, 778, 0, 1., 1 + .03 * sn(t, 2))

def build():
    L = {}
    sw, _, _ = load('6.webp'); 
    # flame tip: drop the torn scraps beside it (the star used to hide them) and close its red outline
    e = np.float32([(362, 316), (359, 328), (360, 340), (364, 349), (369, 357), (370, 366), (366, 375), (357, 384)])
    m = np.zeros((1344, 756), np.uint8); cv2.fillPoly(m, [np.int32(np.concatenate([e, [(340, 384), (341, 366), (344, 352), (338, 345), (338, 305), (366, 305)]]))], 255); sw[..., 3][m > 0] = 0
    sw[300:352, 402:416, 3] *= sw[300:352, 402:416, 3] > .75
    m = np.zeros((1344, 756), np.uint8); cv2.polylines(m, [np.int32(e * 16)], False, 255, 3, cv2.LINE_AA, 4); m = m[..., None] / 255.
    sw[..., :3] = sw[..., :3] * (1 - m) + np.float32([.20, .05, .90]) * m; sw[..., 3] = np.maximum(sw[..., 3], m[..., 0])
    L['swirl'] = Layer(sw, w_swirl, .35)
    g, _, _ = load('3.png'); L['goat'] = Layer(g, w_goat, 1.15, 24)
    ru, _, _ = load('5.png'); L['rune'] = Layer(ru, w_rune, .7)
    c, l, s = load('2.png')
    yy, xx = np.mgrid[:1344, :756]                      # the cat's own splash goes: the big cup has the same one
    cut = (xx > 303) & (yy > 1078) & ~((xx > 366) & (xx < 437) & (yy < 1138)); foot = yy < np.interp(xx, [300, 320, 333, 345, 346], [1103, 1101, 1092, 1075, 0])
    c[..., 3] *= ~(cut & ~foot); L['cat'] = Layer(c, w_cat, 1.0, 22)
    sm = c.copy(); inside = (xx > 330) & (yy > 984) & (c[..., 0] > .75) & (c[..., 2] < .75) & (c[..., 3] > .5)   # blue pixels of the stream (BGR)
    L['_stream'] = cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(inside.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))), np.ones((3, 3))).astype(np.float32), (0, 0), .8)
    cu, l, s = load('4.png'); ob = N.find_objects(l); cups, drops = [], []
    for i in range(1, len(s)):
        if s[i] < 30: continue
        o = np.zeros_like(cu); m = N.binary_dilation(l == i, iterations=1) & ((l == i) | (l == 0)); o[m] = cu[m]
        yy0, xx0 = ob[i - 1]; b = (xx0.start, yy0.start, xx0.stop, yy0.stop)
        if s[i] > 5000: cups.append((o, b))
        else: drops.append((o, b))
    L['cups'] = []
    def add(o, cx, cy, tilt, ph, amp, rim, d): L['cups'].append(Layer(o, cup_rig(cx, cy, tilt, ph, amp, rim), d, 20))
    par = {(99, 246): (212, 345, -14, 0.), (501, 257): (553, 372, 16, .35), (90, 544): (202, 637, -17, .6), (126, 708): (178, 820, 18, .15)}
    for o, b in cups:
        if b[:2] in par: cx, cy, ti, ph = par[b[:2]]; add(o, cx, cy, ti, ph, 1, 34, .85)
        elif b[1] > 1000:                               # big cup: pool apart from the cup
            blue = (yy > 1196) & (o[..., 0] > o[..., 2] + .12) & (o[..., 0] > .45)
            m = np.zeros((1344 * 4, 756 * 4), np.uint8); cv2.fillPoly(m, [np.int32([(300, 1060), (500, 1060), (500, 1175), (449, 1176), (442, 1187), (425, 1204), (408, 1214), (404, 1222), (407, 1229), (428, 1235), (430, 1246), (420, 1256), (385, 1260), (350, 1256), (340, 1247), (341, 1237), (362, 1230), (366, 1222), (362, 1214), (345, 1204), (328, 1187), (321, 1176), (300, 1175)]) * 4], 255)
            near = cv2.dilate(cv2.resize(m, (756, 1344), interpolation=cv2.INTER_AREA), np.ones((9, 9))) > 0
            pool = o.copy(); pool[..., 3] *= cv2.dilate(blue.astype(np.uint8), np.ones((2, 2))) > 0; pool[..., 3] *= ~near
            f = np.zeros_like(o); f8 = np.zeros((1344, 756), np.uint8); cv2.ellipse(f8, (388, 1240), (103, 35), 0, 0, 360, 255, -1, cv2.LINE_AA); f[..., :3] = (.98, .87, .62); cv2.ellipse(f, (385, 1232), (56, 27), 0, 0, 360, (1., .64, .04, 1), -1); f[..., 3] = f8 / 255.
            a = pool[..., 3:]
            f[..., :3] = f[..., :3] * (1 - a) + pool[..., :3] * a; f[..., 3] = np.maximum(f[..., 3], a[..., 0]); L['pool'] = Layer(f, None, 1.)
            o = o.copy(); o[..., 3] *= cv2.resize(m, (756, 1344), interpolation=cv2.INTER_AREA) / 255.; add(o, 385, 1190, 0, .5, 0, 36, 1.0)
        else:                                           # the two right cups touch: cut along the seam
            for up_, (cx, cy, ti, ph) in ((1, (560, 797, 24, .8)), (0, (517, 951, -14, .45))):
                q = o.copy(); seam = yy < np.interp(xx, [496, 512, 525, 535, 545, 575, 620], [838, 847, 853, 861, 869, 872, 872]); seam &= xx > 496; q[..., 3] *= seam if up_ else ~seam; add(q, cx, cy, ti, ph, 1, 34, .85)
    L['drops'] = [Layer(o, bob(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), i * .37), .95) for i, (o, b) in enumerate(drops)]
    st, l, s = load('7.png'); ob = N.find_objects(l); ring = np.zeros_like(st); L['stars'] = []; spr = None
    for i in range(1, len(s)):
        if s[i] < 30: continue
        o = np.zeros_like(st); m = N.binary_dilation(l == i, iterations=1) & ((l == i) | (l == 0)); o[m] = st[m]
        y_, x_ = ob[i - 1]; c_ = ((x_.start + x_.stop) / 2, (y_.start + y_.stop) / 2)
        if s[i] > 5000: L['star'] = Layer(o, w_star, .6)
        elif np.hypot(c_[0] - STAR[0], c_[1] - STAR[1]) < 142 and c_[0] > 240 and s[i] < 520: ring += o
        else:
            L['stars'].append(Layer(o, twk(c_, i * .29), .5))
            if s[i] > 1800: spr = (o, c_)
    # ring: one quarter copied four times, so a 90 degree turn per loop closes exactly
    ang = np.arctan2(yy - STAR[1], xx - STAR[0]); q = ((ang >= -np.pi / 2) & (ang < 0))[..., None]
    p = ring.copy(); p[..., :3] *= p[..., 3:]; p = p * q; r = np.zeros_like(p)
    for j in range(4): r += cv2.warpAffine(p, cv2.getRotationMatrix2D(STAR, 90 * j, 1), (756, 1344), flags=cv2.INTER_CUBIC)
    r = np.clip(r, 0, 1); r[..., :3] /= np.maximum(r[..., 3:], 1e-3); r[..., 3][r[..., 3] < .03] = 0; r = np.clip(r, 0, 1); L['ring'] = Layer(r, w_ring, .5, 30)
    # extra outlined sparkles where the flat picture had them
    o, c_ = spr
    for i, (x, y, z) in enumerate([(100, 381, .5), (655, 445, .5), (668, 553, .75), (92, 845, .65), (100, 893, .42), (672, 930, .95), (640, 975, .42), (140, 1165, .95), (590, 1140, .8)]):
        m = np.float32([[z, 0, x - z * c_[0]], [0, z, y - z * c_[1]]]); p = o.copy(); p[..., :3] *= p[..., 3:]
        p = cv2.warpAffine(p, m, (756, 1344), flags=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:], 1e-3)
        L['stars'].append(Layer(p, twk((x, y), .13 + i * .41, 2 + i % 2), .5))
    # logo: letters apart from the little sparkles
    lo, l, s = load('9.webp'); big = int(np.argmax(s)); L['logo'] = lo[100:660, 90:1260].copy(); L['_logomain'] = (l == big)[100:660, 90:1260].astype(np.float32)
    # background
    y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(-1, 1, W)[None, :, None]
    c0, c1, c2 = [np.float32(v[::-1]) / 255 for v in ((146, 224, 216), (188, 241, 232), (226, 249, 240))]
    b = np.where(y < .45, c0 + (c1 - c0) * (y / .45), c1 + (c2 - c1) * ((y - .45) / .55))
    glow = np.exp(-((x / .62) ** 2 + ((y - .56) / .3) ** 2)); b = b + (np.float32([.90, .97, 1.0]) - b) * glow * .55
    L['bg'] = b.astype(np.float32)
    rng = np.random.default_rng(5); L['dust'] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 7), rng.uniform(0, 1), i % 3 == 0) for i in range(80)]
    L['ember'] = [(rng.uniform(270, 500), rng.uniform(600, 1010), rng.uniform(110, 260), rng.uniform(0, 1), rng.uniform(3, 6.5), i % 4) for i in range(16)]
    L['jet'] = [((-1) ** i * rng.uniform(.75, 1.25), rng.uniform(48, 80), i / 7, rng.uniform(4.6, 7.)) for i in range(7)]
    return L

# ---------- drawing helpers ----------
def over(F, r):
    x, y, im = r; h, w = im.shape[:2]; d = F[y:y + h, x:x + w]; d *= 1 - im[..., 3:]; d += im[..., :F.shape[2]]
SH = 4
def poly(F, pts, col, a=1.):
    p = np.round(np.float32(pts) * 2 ** SH).astype(np.int32); x0, y0 = np.floor(np.min(pts, 0)).astype(int) - 2; x1, y1 = np.ceil(np.max(pts, 0)).astype(int) + 3
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [p - np.int32([x0, y0]) * 2 ** SH], 255, cv2.LINE_AA, SH); m = m[..., None] / 255. * a
    d = F[y0:y1, x0:x1]; d *= 1 - m; d[..., :3] += m * np.float32(col); 
    if F.shape[2] == 4: d[..., 3:] += m
def spark(x, y, r, th=0.):
    a = np.linspace(0, TAU, 49)[:-1]; q = r / (np.abs(np.cos(a)) ** .62 + np.abs(np.sin(a)) ** .62) ** 1.61; return np.stack([x + q * np.cos(a + th), y + q * 1.25 * np.sin(a + th)], 1)
def disc(x, y, r): a = np.linspace(0, TAU, 25)[:-1]; return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)
def drop(x, y, r, th):
    a = np.linspace(0, TAU, 33)[:-1]; px = r * np.cos(a); py = r * np.sin(a) * np.sin(a / 2) ** 1.2; c, s = np.cos(th), np.sin(th); return np.stack([x + c * px - s * py, y + s * px + c * py], 1)

def frame(t):
    cam = (13 * np.sin(TAU * t), 8 * np.sin(TAU * t + 1.2)); F = L['bg'].copy()
    for x, y, r, ph, star in L['dust']:
        a = max(0, .5 + .5 * sn(t, 2 if star else 1, ph)) ; X, Y = x + cam[0] * .15, y + cam[1] * .15
        if star: poly(F, spark(X, Y, r * 2.2 * (.6 + .4 * a)), (1, 1, 1), .85 * a)
        else: poly(F, disc(X, Y, r * .5), (1, 1, 1), .8 * a)
    G = np.zeros((H, W, 4), np.float32)
    P = lambda x, y, d: (x * S + OX + cam[0] * d, y * S + OY + cam[1] * d)
    over(G, L['ring'].render(t, cam)); over(G, L['swirl'].render(t, cam))
    for x, y, rise, ph, r, c in L['ember']:            # sparks rising through the fire
        q = (t * k(2) + ph) % 1; a = np.sin(np.pi * q) ** .6; X, Y = P(x + 9 * np.sin(TAU * (q * 1.5 + ph)), y - rise * q, .5)
        if c < 3: poly(G, spark(X, Y, r * 2.1 * a + 1.5), (.15, .35, .95), a); poly(G, spark(X, Y, r * 1.6 * a), ((.25, .85, 1.), (.3, .95, 1.), (.85, 1, 1.))[c], a)
        else: poly(G, disc(X, Y, r * a * .7 + .3), (.45, .95, 1), a)
    x, y, ru = L['rune'].render(t, cam); g = .55 + .45 * sn(t, 2); gl = cv2.GaussianBlur(ru, (0, 0), 13) * (1.1 + .9 * g); gl[..., 3] = np.clip(gl[..., 3], 0, 1); gl[..., :3] = np.minimum(gl[..., :3], gl[..., 3:])
    over(G, (x, y, gl)); over(G, (x, y, ru))
    over(G, L['pool'].render(t, cam))
    for j in range(2):                                  # ripples on the pool
        q = (t * k(2) + j / 2) % 1; X, Y = P(388, 1240, 1.); ov = np.zeros((130, 320), np.uint8); ax = (int((45 + 55 * q) * S * 16), int((15 + 18 * q) * S * 16))
        x0, y0 = int(X) - 160, int(Y) - 65; cv2.ellipse(ov, (int((X - x0) * 16), int((Y - y0) * 16)), ax, 0, 0, 360, 255, 3, cv2.LINE_AA, 4); m = ov[..., None] / 255. * np.sin(np.pi * q) * .8 * G[y0:y0 + 130, x0:x0 + 320, 3:]; d = G[y0:y0 + 130, x0:x0 + 320, :3]; d += (1 - d) * m
    over(G, L['star'].render(t, cam))
    for s in L['stars']: over(G, s.render(t, cam))
    over(G, L['goat'].render(t, cam))
    # cat, then moving streaks inside the stream
    over(G, L['cat'].render(t, cam)); over(G, stream(t, cam))
    for vx, up, ph, r in L['jet']:                      # droplets thrown out of the big cup
        q = (t * k(4) + ph) % 1; X, Y = P(385 + vx * 95 * q, 1125 - up * 4 * q * (1 - q) * .75 + 22 * q * q, 1.); a = np.clip(np.sin(np.pi * q) * 3, 0, 1); vy = -up * 3 * (1 - 2 * q) + 44 * q; th = np.arctan2(vy, vx * 95) + np.pi
        poly(G, drop(X, Y, (r + 2.4) * S * a, th), (.75, .3, .05), 1); poly(G, drop(X, Y, r * S * a, th), (1., .95, .5), 1); poly(G, disc(X - r * .25, Y - r * .3, r * .3 * a), (1, 1, 1), 1)
    for c in L['cups']: over(G, c.render(t, cam))
    for c in L['drops']: over(G, c.render(t, cam))
    # sticker rim and a soft tinted shadow, always following the moving shapes
    a = np.clip(G[..., 3], 0, 1); solid = (a > .5).astype(np.float32); rim = cv2.GaussianBlur(cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), .9)[..., None]
    sh = cv2.GaussianBlur(cv2.resize(rim[..., 0], (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5); sh = cv2.warpAffine(sh, np.float32([[1, 0, 0], [0, 1, 5]]), (W // 4, H // 4)); sh = cv2.resize(sh, (W, H))[..., None] * .30
    F = F * (1 - sh) + np.float32([.68, .62, .36]) * sh; F = F * (1 - rim) + rim; F = F * (1 - G[..., 3:]) + G[..., :3]
    # star light
    X, Y = P(378, 384 - (384 - 235.5) * ST, .6); yy, xx = np.ogrid[:H, :W]; d2 = (xx - X) ** 2 + (yy - Y) ** 2
    gl = (np.exp(-d2 / (2 * 95. ** 2)) * (.20 + .13 * sn(t, 2)))[..., None]; F = F + (np.float32([.80, .98, 1.]) - F) * np.clip(gl, 0, 1)
    if not A.nologo: logo(F, t, cam)
    return (np.clip(F, 0, 1) * 255 + .5).astype(np.uint8)

OUTER = np.float32([(338, 986), (372, 992), (402, 1012), (424, 1042), (434, 1075), (436, 1130)]); INNER = np.float32([(332, 1014), (350, 1022), (361, 1042), (367, 1068), (369, 1095), (371, 1130)])
def path(u, v):
    i = np.clip(v, 0, .9999) * 5; j = i.astype(int); f = (i - j)[:, None]; o = OUTER[j] * (1 - f) + OUTER[j + 1] * f; n = INNER[j] * (1 - f) + INNER[j + 1] * f; return n * (1 - u) + o * u
def stream(t, cam):
    x0, y0, x1, y1 = 325, 975, 445, 1142; q = 2 * S; w, h = int((x1 - x0) * q), int((y1 - y0) * q); M = np.zeros((h, w, 4), np.float32)
    for i in range(12):
        u = (.12, .82, .45, .65, .28, .93, .55, .2, .75, .38, .88, .5)[i]; v0 = ((t * k(6) + i * .381) % 1) * 1.5 - .3; ln = .16 + .05 * (i % 3)
        v = np.linspace(v0, v0 + ln, 14); ok = (v > .02) & (v < .99); 
        if ok.sum() < 4: continue
        v = v[ok]; p = path(u, v); z = np.linspace(0, 1, len(v)); th = (1.0 + 1.3 * (i % 2)) * np.sin(np.pi * z)[:, None] ** .8
        d = np.gradient(p, axis=0); n_ = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T)[:, None], 1e-3); pts = np.concatenate([p + n_ * th, (p - n_ * th)[::-1]]); pts = (pts - [x0, y0]) * q
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(pts * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m[..., None] / 255.; col = np.float32([1, 1, 1, 1] if i % 3 else [1, .78, .25, 1]); M = M * (1 - m) + col * m
    M = cv2.resize(M, (w // 2, h // 2), interpolation=cv2.INTER_AREA); m = cv2.resize(L['_stream'][y0:y1, x0:x1], (w // 2, h // 2)); M *= m[..., None] * .92
    return int(round(x0 * S + OX + cam[0])), int(round(y0 * S + OY + cam[1])), M

LW = 570; LY = 2172
def logo(F, t, cam):
    im = L['logo']; h, w = im.shape[:2]; z = LW / w * (1 + .012 * sn(t, 2)); cx, cy = W / 2 + cam[0] * .9, LY + 4 * sn(t, 1, .4)
    p = im.copy(); mn = L['_logomain']
    # sheen across the gold letters once per loop
    yy, xx = np.mgrid[:h, :w]; pos = -300 + (w + 700) * ss(.30, .62, np.float32(t)); b = np.exp(-((xx + yy * .45 - pos) / 42.) ** 2); gold = ss(.3, .6, p[..., 2]) * mn; p[..., :3] += (1 - p[..., :3]) * (b * gold * .85)[..., None]
    tw = np.where(mn > 0, 1, .55 + .45 * np.sin(TAU * (k(2) * t + xx / 260.))); p[..., 3] *= tw; p[..., :3] *= p[..., 3:]
    p = cv2.GaussianBlur(p, (0, 0), .5 / z * .7); bw, bh = int(w * z) + 30, int(h * z) + 30; x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    M = np.float32([[z, 0, cx - x0 - w * z / 2], [0, z, cy - y0 - h * z / 2]]); o = cv2.warpAffine(p, M, (bw, bh), flags=cv2.INTER_LINEAR); m = cv2.warpAffine(mn, M, (bw, bh))
    r = cv2.GaussianBlur(cv2.dilate((m > .5).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), (0, 0), .9)[..., None]
    y1 = min(H, y0 + bh); c = y1 - y0; d = F[y0:y1, x0:x0 + bw]; d *= 1 - r[:c]; d += r[:c]; d *= 1 - o[:c, :, 3:]; d += o[:c, :, :3]

L = build()
def fit(f):
    if A.size == 'tall': return f[:, 120:1200]
    return cv2.resize(f, (1083, 1920), interpolation=cv2.INTER_AREA)[:, 1:1081]
def job(i): return fit(frame(i / NF)).tobytes()
NF = int(round(A.T * A.fps))
if __name__ == '__main__':
    if A.parts:                                         # every separated piece on the full source canvas
        os.makedirs(A.out, exist_ok=True)
        for n, v in L.items():
            for i, q in enumerate(v if isinstance(v, list) else [v]):
                if not isinstance(q, Layer): continue
                b = cv2.resize(q.im, None, fx=1 / q.up, fy=1 / q.up, interpolation=cv2.INTER_AREA); b[..., :3] /= np.maximum(b[..., 3:], 1e-3); f = np.zeros((1360, 772, 4), np.float32)
                y, x = q.y + 8, q.x + 8; h, w = b.shape[:2]; f[y:y + h, x:x + w] = b[:1360 - y, :772 - x]; cv2.imwrite(f'{A.out}/{n}_{i + 1}.png', (np.clip(f[8:1352, 8:764], 0, 1) * 255).astype(np.uint8))
        sys.exit()
    if A.still: cv2.imwrite(A.out, fit(frame(A.at))); sys.exit()
    w, h = (1080, 2340) if A.size == 'tall' else (1080, 1920)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(A.fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(job, range(NF)): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
