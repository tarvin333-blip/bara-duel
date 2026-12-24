"""Star, light thread and rune added as light on the painted fire goat. python3 comp.py out.jpg"""
import sys, os, numpy as np, cv2
B = cv2.imread(os.path.dirname(os.path.abspath(__file__)) + '/src/goat.webp').astype(np.float32) / 255; H, W = B.shape[:2]
yy, xx = np.mgrid[:H, :W].astype(np.float32); rng = np.random.default_rng(3)
def nz(s, sy=None):
    n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), s, sigmaY=sy or s); return n / n.std()
def g(a, s): return cv2.GaussianBlur(a, (0, 0), s)
lum = B.max(2); grain = np.clip(1 + .16 * nz(1.1) + .12 * nz(3), .4, 1.6)             # paper tooth
GOLD = np.float32([.42, .74, .98]); EMB = np.float32([.10, .42, .95]); HOT = np.float32([.72, .92, 1.])
def add(F, m, c): return 1 - (1 - F) * (1 - np.clip(m, 0, 1)[..., None] * c)
def ray(cx, cy, ang, L, w):
    c, s = np.cos(ang), np.sin(ang); u = (xx - cx) * c + (yy - cy) * s; v = -(xx - cx) * s + (yy - cy) * c; t = np.clip(1 - np.abs(u) / L, 0, 1)
    return np.clip((w * t ** 1.7 + .15 - np.abs(v)) / 1.1 + .5, 0, 1) * (t > 0) * t ** .5
def stroke(a, b, w0, w1):
    """a brush stroke: chisel ends, width easing from w0 to w1, slightly dry edges"""
    a, b = np.float32(a), np.float32(b); ab = b - a; L = np.hypot(*ab); c, s = ab / L
    u = (xx - a[0]) * c + (yy - a[1]) * s; v = -(xx - a[0]) * s + (yy - a[1]) * c + WOB; t = np.clip(u / L, 0, 1)
    w = w0 + (w1 - w0) * t; e = np.minimum(u + v * .7, L - u + v * .7)
    return np.clip(np.minimum(w - np.abs(v), e) / 1.3 + .5 + EDGE, 0, 1)
WOB = 1.1 * nz(26); EDGE = .16 * nz(1.3)
def rune(cx, cy, h):                                    # Laguz: a stave and one falling arm
    x = cx - .17 * h
    return np.maximum(stroke((x, cy - h / 2), (x, cy + h / 2), .040 * h, .022 * h), stroke((x - .012 * h, cy - h / 2 + .018 * h), (x + .43 * h, cy - .10 * h), .034 * h, .018 * h))
STAR = (572, 500); RUNE = (582, 690, 150)
def comp():
    F = B.copy(); cx, cy = STAR
    st = np.maximum.reduce([ray(cx, cy, np.pi / 2, 96, 4.8), ray(cx, cy, 0, 66, 4.2), ray(cx, cy, np.pi / 4, 34, 3.2), ray(cx, cy, -np.pi / 4, 34, 3.2)])
    r = np.hypot(xx - cx, yy - cy); F = add(F, (.13 * np.exp(-(r / 130) ** 1.1) + .30 * np.exp(-(r / 28) ** 2)) * grain, EMB * .55 + GOLD * .45); F = add(F, st * .92 * grain, GOLD); F = add(F, g(st, 1) * np.exp(-(r / 22) ** 2), HOT)
    m = rune(*RUNE); F = add(F, g(m, 40) * .95 * grain, EMB * .7 + GOLD * .2); F = add(F, g(m, 11) * .45, EMB)
    t = np.clip((yy - RUNE[1] + RUNE[2] / 2) / RUNE[2], 0, 1)[..., None]; col = GOLD * (1 - t) + (GOLD * .45 + EMB * .55) * t       # gold above, ember below
    a = (m * np.clip(.90 + .10 * nz(2) + .07 * nz(7), .5, 1))[..., None]; F = F * (1 - a) + col * a; F = add(F, np.clip(g(m, 2) - .75, 0, 1) * 1.6 * (1 - t[..., 0] * .6), HOT)
    head = np.exp(-(((xx - 400) / 170) ** 2 + ((yy - 880) / 110) ** 2)); F = F + F * head[..., None] * np.float32([.10, .28, .42])        # the light touches the horns
    return F
if __name__ == '__main__': cv2.imwrite(sys.argv[1], np.clip(comp() * 255, 0, 255).astype(np.uint8), [1, 93])
