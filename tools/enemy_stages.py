"""Painted enemy stages from AI images (white background, same pose, edited stage by stage).

python3 tools/enemy_stages.py wchain

Reads art/src/<id>/{dressed,torn1,torn2,base_briefs}.webp, aligns every stage onto the base
(scale about the centre + shift; an upper and a lower transform blended down the body when
the legs drifted), cuts the white background out, pulls the skin colour of each stage back to
the base (AI edits darken the skin a little every round), optionally shades a bulge on the
briefs/loincloth, crops all stages with one box and writes web/art/ecard/<id>_{A,A1,A2,B}.webp.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CFG = {
    'wchain': {
        # (scale, dx, dy) for the upper body; optional lower-body transform blended from y0 to y1
        'T': {'dressed': ((.985, 0, -8),), 'torn1': ((1.1, 0, 4),),
              'torn2': ((1.085, 4, 0), (1.08, 0, -12), 760, 1000)},
        'stages': [('A', 'dressed'), ('A1', 'torn1'), ('A2', 'torn2'), ('B', 'base_briefs'), ('C', 'base_briefs')],
        # bare stage: the black briefs are painted out inside this box, then an organ is drawn and mosaicked (paint_censor)
        'bare': dict(box=(275, 560, 768, 830), organ=dict(base=(536, 712), ang=0, L=168, g=60, bend=.04, cell=34, balls=True, bo=.55, light=-1)),
        # bulge shading: centre, half width, half height (base coordinates), per stage
        'bulge': {'A2': (578, 835, 52, 56), 'B': (522, 752, 46, 46)},
        'W': 560,
    },
    # chubby warden: ChatGPT drew A/A1/A2 from the briefs base (same pose, no alignment needed); B and C are the
    # base with the nightstick drawn in code (tucked into the briefs / standing in front of the mosaic, its end
    # clamped between his thighs): ChatGPT refuses those
    'wchub': {
        'T': {},
        # A3: ChatGPT's picture of him holding the stick across the briefs (800 x 1225, other framing): 'fit' scales it
        'fit': {'torn2_hold': (60, 60, 700, 1210), 'torn2_tape': (60, 60, 700, 1210)}, 'ref': 'A', 'nomatch': ('C',),
        'stages': [('A', 'dressed'), ('A1', 'torn1'), ('A2', 'torn2'), ('A3', 'torn2_hold'), ('A4', 'torn2_tape'), ('C', 'base_briefs')],
        'bare': dict(box=(250, 690, 800, 965), organ=dict(base=(528, 812), ang=-4, L=150, g=62, bend=.03, cell=36, balls=True, bo=.55, light=-1)),
        'W': 560,
    },
    # sumo boss: front-facing base (more stages follow from ChatGPT)
    'wsumo': {
        'T': {}, 'ref': 'A', 'nomatch': ('C',),
        'stages': [('A', 'dressed'), ('A1', 'torn1'), ('C', 'base_briefs')],
        'bare': dict(box=(360, 850, 720, 1070), dim=.86, organ=dict(base=(514, 972), ang=-6, L=170, g=80, bend=.04, cell=36, balls=True, bo=.62, light=-1, htint=[.95, .72, .72], hair_up=(80, 42, -36))),
        'W': 560,
    },
    # needle warden: the briefs base was drawn in another pose, so the outfit stage is the reference and there is
    # no B stage; sources are real transparent PNGs (their own alpha is used). Stages 1 and 2 ride so low that the
    # root shows above the cloth: 'peek' draws it and mosaics it, then puts the cloth back on top.
    'wneedle': {
        'T': {},
        'ref': 'A', 'nomatch': (),
        'stages': [('A', 'dressed'), ('A1', 'torn1'), ('A2', 'torn2'), ('C', 'torn2')],
        # ChatGPT refused the nude edit, so C is torn2 with the loincloth painted out in code (bare_own):
        # cloth inside box; under the cloth, the body is the crotch (y < crotch) plus everything right of the inner
        # edge of his left thigh (curve, measured by eye); the rest of the cloth becomes transparent
        'bareown': dict(box=(340, 650, 790, 1200), crotch=812,
                        curve=[(690, 585), (812, 532), (860, 548), (900, 560), (950, 575), (1000, 592), (1050, 615), (1090, 630), (1120, 622), (1160, 610), (1200, 604)],
                        hips=(630, 800),
                        skinpatch=(660, 800, 760, 900),        # hairy thigh skin: its fine detail is tiled over the fill
                        thread=(470, 545, 895, 965),           # the gold thread that ran behind the flap: carried on to the thigh
                        organ=dict(base=(574, 752), ang=-6, L=150, g=60, bend=.03, cell=36, balls=True, bo=.55, light=-1)),
        'peek': {
            'A1': dict(base=(580, 648), ang=0, L=100, g=58, bend=0, cell=36, balls=False, light=-1, cut=728),
            'A2': dict(base=(586, 662), ang=0, L=100, g=52, bend=0, cell=36, balls=False, light=-1, cut=730),
        },
        'W': 560,
    },
}


def warp(im, s, dx, dy, W, H, fill):
    cx, cy = W / 2, H / 2
    return im.transform((W, H), Image.AFFINE, (1 / s, 0, cx - (cx + dx) / s, 0, 1 / s, cy - (cy + dy) / s),
                        resample=Image.BICUBIC, fillcolor=fill)


def align(im, t, W, H):
    up = warp(im, *t[0], W, H, (255, 255, 255))
    if len(t) == 1:
        return up
    lo = warp(im, *t[1], W, H, (255, 255, 255))
    y0, y1 = t[2], t[3]
    k = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)[:, None, None]
    a = np.asarray(up).astype(float) * (1 - k) + np.asarray(lo).astype(float) * k
    return Image.fromarray(a.round().astype(np.uint8))


def cutout(im):
    """Alpha from the white background connected to the border; soft 1-2 px edge."""
    a = np.asarray(im).astype(int)
    white = (a.min(2) > 236) & (a.max(2) - a.min(2) < 18)
    m = Image.fromarray((white * 255).astype(np.uint8)).copy()   # a fresh buffer: floodfill on a fromarray image did nothing
    W, H = m.size
    for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2)]:
        if m.getpixel(p) == 255:
            ImageDraw.floodfill(m, p, 128)
    bg = np.array(m) == 128
    bg |= enclosed_white(white & ~bg, a)
    # soft edge: near-white pixels on the rim get partial alpha by their whiteness
    alpha = (~bg).astype(float)
    ring = np.asarray(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    wh = np.clip((a.min(2) - 200) / 55, 0, 1)
    alpha = np.where(ring & ~bg, 1 - wh * .85, alpha)
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))).astype(float) / 255
    alpha[bg & ~ring] = 0
    # un-matte the white fringe: c = (c - (1-a)*255) / a
    c = a.astype(float)
    af = np.clip(alpha, .05, 1)[..., None]
    c = np.clip((c - (1 - af) * 255) / af, 0, 255)
    return defringe(c, alpha)


def defringe(c, alpha, grow=1, sig=2.2):
    """Kill the white halo: shrink alpha by `grow` px and repaint every rim pixel (and the band
    just inside it) with the colour of the solid pixels further in (normalised blur)."""
    A = Image.fromarray((alpha * 255).astype(np.uint8))
    for _ in range(grow):
        A = A.filter(ImageFilter.MinFilter(3))
    alpha = np.minimum(alpha, np.asarray(A.filter(ImageFilter.GaussianBlur(.5))).astype(float) / 255)
    solid = alpha > .995
    core = np.asarray(Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0
    w = core.astype(float)
    r = int(sig * 3)
    kk = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sig * sig)); kk /= kk.sum()

    def bl(x):
        x = np.pad(x.astype(float), r, mode='edge')
        x = np.apply_along_axis(lambda v: np.convolve(v, kk, 'valid'), 0, x)
        return np.apply_along_axis(lambda v: np.convolve(v, kk, 'valid'), 1, x)
    den = bl(w) + 1e-6
    fill = np.dstack([bl(c[..., i] * w) / den for i in range(3)])
    rim = (~core) & (alpha > 0)
    # how bright/whitish the rim pixel is decides how much of the inner colour replaces it
    lum = c.min(2)
    k = np.where(rim, np.clip(.55 + (lum - 140) / 160, .55, 1), 0)[..., None]
    k = k * (den[..., None] > .05)
    c = c * (1 - k) + fill * k
    return np.dstack([np.clip(c, 0, 255), alpha * 255]).round().astype(np.uint8)


def enclosed_white(wm, a, min_area=14):
    """White background trapped inside closed shapes (chain links, hooks, gap between arm and body):
    every 8-connected white blob of min_area px or more whose pixels are almost pure white."""
    from collections import deque
    H, W = wm.shape
    seen = np.zeros_like(wm)
    out = np.zeros_like(wm)
    mn = a.min(2)
    for y0, x0 in zip(*np.nonzero(wm)):
        if seen[y0, x0]:
            continue
        q, comp = deque([(y0, x0)]), []
        seen[y0, x0] = True
        while q:
            y, x = q.popleft(); comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and wm[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True; q.append((yy, xx))
        if len(comp) >= min_area:
            ys, xs = np.array(comp).T
            if mn[ys, xs].mean() > 243:
                out[ys, xs] = True
    return out


def skin_w(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    w = np.clip((r - b - 35) / 30, 0, 1) * np.clip((r - g - 12) / 20, 0, 1) * np.clip((r - 90) / 40, 0, 1)
    return w * np.clip((g - b + 5) / 20, 0, 1)


def match_skin(rgba, ref):
    """Per-channel mean/std transfer of skin pixels, applied only where the pixel looks like skin."""
    c, rc = rgba[..., :3].astype(float), ref[..., :3].astype(float)
    w, rw = skin_w(c) * (rgba[..., 3] > 200), skin_w(rc) * (ref[..., 3] > 200)
    m, rm = w > .7, rw > .7
    out = c.copy()
    for ch in range(3):
        mu, sd = c[..., ch][m].mean(), c[..., ch][m].std()
        rmu, rsd = rc[..., ch][rm].mean(), rc[..., ch][rm].std()
        t = (c[..., ch] - mu) * (rsd / sd) + rmu
        out[..., ch] = c[..., ch] + (t - c[..., ch]) * np.clip(w * 1.3, 0, 1)
    rgba = rgba.copy()
    rgba[..., :3] = np.clip(out, 0, 255).round()
    return rgba


def bulge(rgba, cx, cy, rx, ry):
    """Round shading on dark cloth so the crotch reads full: a soft highlight on the upper front,
    a darker core and a shadow under the bottom."""
    H, W = rgba.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(float)
    c = rgba[..., :3].astype(float)
    dark = np.clip((70 - c.max(2)) / 40, 0, 1)          # only black cloth takes it
    u, v = (x - cx) / rx, (y - cy) / ry
    d = np.sqrt(u ** 2 + v ** 2)
    inside = np.clip((1 - d) / .25, 0, 1)
    # light from the upper left: highlight band on the upper-left curve
    hl = np.exp(-((u + .28) ** 2 / .09 + (v + .32) ** 2 / .05)) * inside
    core = inside * np.clip(v + .2, 0, 1) * .35            # lower half deeper
    rim = np.exp(-((d - 1) ** 2) / .02) * np.clip(v, 0, 1)  # crease under it
    k = dark[..., None]
    c = c + k * (hl[..., None] * np.array([70, 62, 66]))
    c = c * (1 - k * (core + rim * .5)[..., None])
    rgba = rgba.copy()
    rgba[..., :3] = np.clip(c, 0, 255).round()
    return rgba


def bare(im, b):
    """Paint the black briefs out with the skin around them (normalised blur fill, fine to coarse, plus grain),
    then the organ + mosaic from paint_censor."""
    from paint_censor import organ_mosaic
    a = np.asarray(im).astype(float)
    H, W = a.shape[:2]
    x0, y0, x1, y1 = b['box']
    inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    cloth = inb & (a.max(2) < 140) & (np.abs(r - bl) < 30)   # black cloth and its grey highlights
    m = np.asarray(Image.fromarray((cloth * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    m &= inb
    known = (~m).astype(float) * (skin_w(a) > .3)
    out = a.copy()
    filled = np.zeros((H, W), bool)
    for sg in (2, 4, 8, 16, 32, 64):
        bk = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sg))).astype(float)
        den = bk(known * 255) / 255
        num = np.stack([bk(a[..., k] * known) for k in range(3)], -1)
        ok = m & ~filled & (den > .08)
        out[ok] = num[ok] / den[ok][:, None]
        filled |= ok
    rng = np.random.default_rng(5)
    out[m] *= (1 + .035 * rng.standard_normal((H, W)))[m][:, None] * b.get('dim', 1.0)   # 'dim': the crotch sits in the belly's shade
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., None] / 255
    out = a * (1 - soft) + out * soft
    out = organ_mosaic(out, b['organ'])
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))


def bare_own(rgb, alpha, b):
    """Loincloth (dark cloth + its gold trim) painted out of a transparent source: skin where the body is under it,
    transparent where it hung over the gap between the legs; then the organ + mosaic. Returns (rgb, alpha)."""
    from paint_censor import organ_mosaic
    a = np.asarray(rgb).astype(float); al = alpha.copy()
    H, W = a.shape[:2]
    x0, y0, x1, y1 = b['box']
    inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    dark = inb & (a.max(2) < 135) & (r - bl < 32) & (al > .5)
    dark = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(7))) > 0
    near = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(41))) > 0
    gold = near & inb & (r > 120) & (r - bl > 70) & (g > 80)
    trim = near & inb & ~(skin_w(a) > .5)          # the trim's own dark lines and shadows
    m = dark | gold | (trim & near)
    lum = a.mean(2); lb = np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(float)
    close = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))) > 0
    m |= close & inb & (lum < .72 * lb) & (al > .5)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
    m &= inb
    ys = np.array([p[0] for p in b['curve']], float); xs = np.array([p[1] for p in b['curve']], float)
    edge = np.interp(np.arange(H), ys, xs)          # x of the inner edge of his left thigh per row
    xx = np.arange(W)[None, :]
    body = (np.arange(H)[:, None] < b['crotch']) | (xx >= edge[:, None])
    # and only inside his hip outline (the sash ends overhang it): per row, the outermost opaque pixel where it
    # is skin; rows whose outermost pixel is cloth take the outline interpolated from the skin rows around them
    hy0, hy1 = b['hips']; R = np.arange(hy0, hy1)
    hl = np.full(H, np.nan); hr = np.full(H, np.nan); kl = np.zeros(H, bool); kr = np.zeros(H, bool)
    for y in R:
        op = al[y] > .5; cx_ = b['organ']['base'][0]
        if not op[cx_]: continue
        l_ = cx_
        while l_ > 0 and op[l_ - 1]: l_ -= 1        # the opaque run through his centre (not a loose scrap beside him)
        r_ = cx_
        while r_ < W - 1 and op[r_ + 1]: r_ += 1
        if not m[y, l_]: hl[y] = l_; kl[y] = True
        if not m[y, r_]: hr[y] = r_; kr[y] = True
    for side, k in ((hl, kl), (hr, kr)):
        side[R] = np.interp(R, R[k[R]], side[R][k[R]])
        sm = np.convolve(np.pad(side[R], 6, mode='edge'), np.ones(13) / 13, 'valid')
        side[R] = np.where(k[R], side[R], sm)
    rows_ = (np.arange(H) >= hy0) & (np.arange(H) < hy1)
    hl2 = np.nan_to_num(hl, nan=0); hr2 = np.nan_to_num(hr, nan=W)
    body &= ~(rows_[:, None] & ((xx < hl2[:, None]) | (xx > hr2[:, None])))
    # the narrow slit between his thighs right under the crotch: the hanging organ fills it, so it becomes skin
    gx0 = b['organ']['base'][0]; gy1 = int(b['organ']['base'][1] + .8 * b['organ']['L'])
    slit = np.zeros((H, W), bool)
    for y in range(b['crotch'], gy1):
        row = (al[y] > .5) & ~m[y]
        for x in range(gx0 - 95, gx0 + 40):
            if not row[x] and row[max(0, x - 50):x].any() and row[x + 1:x + 51].any(): slit[y, x] = True
    m |= slit; body |= slit
    fill = m & body
    gone = m & ~body
    known = (~m).astype(float) * (skin_w(a) > .3) * (al > .9)
    out = a.copy(); filled = np.zeros((H, W), bool)
    for sg in (2, 4, 8, 16, 32, 64):
        bk = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sg))).astype(float)
        den = bk(known * 255) / 255
        num = np.stack([bk(a[..., k] * known) for k in range(3)], -1)
        ok = fill & ~filled & (den > .08)
        out[ok] = num[ok] / den[ok][:, None]
        filled |= ok
    # hair and grain: the fine detail of a real patch of his thigh, tiled (a plain blur looked like plastic)
    px0, py0, px1, py1 = b['skinpatch']
    pt = a[py0:py1, px0:px1]
    det = pt - np.stack([np.asarray(Image.fromarray(pt[..., k].astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float) for k in range(3)], -1)
    ph, pw = det.shape[:2]
    tile = np.tile(det, (H // ph + 1, W // pw + 1, 1))[:H, :W]
    out[fill] += tile[fill]
    al[gone] = 0
    # the thigh's outline where the cloth hid it
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    rows = [y for y in range(y0, y1) if y >= b['crotch'] and fill[y].any()]
    pts = [(edge[y], y) for y in rows]
    if len(pts) > 1: d.line(pts, fill=(96, 52, 38), width=3)
    for side, k in ((hl, kl), (hr, kr)):
        hp = [(side[y], y) for y in R if not k[y]]
        if len(hp) > 1: d.line(hp, fill=(96, 52, 38), width=3)
    out2 = np.asarray(img.filter(ImageFilter.GaussianBlur(.6))).astype(float)
    ln = np.zeros((H, W), bool)
    for y in rows: ln[y, int(edge[y]) - 3:int(edge[y]) + 4] = True
    for y in R:
        for side, k in ((hl, kl), (hr, kr)):
            if not k[y]: ln[y, int(side[y]) - 3:int(side[y]) + 4] = True
    out = np.where(ln[..., None], out2, out)
    soft = np.asarray(Image.fromarray((fill * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
    out = a * (1 - soft) + out * soft
    # the thread: carry the slice at its last visible column on along its slope, up to the thigh
    tx0, tx1, ty0, ty1 = b['thread']
    th = (r > 150) & (r - bl > 80) & (alpha > .5) & ~m
    cols = [(x, np.nonzero(th[ty0:ty1, x])[0]) for x in range(tx0, tx1)]
    cols = [(x, ys_.mean() + ty0) for x, ys_ in cols if len(ys_) >= 3]
    if len(cols) > 5:
        cx_ = np.array([c_[0] for c_ in cols]); cy_ = np.array([c_[1] for c_ in cols])
        k_, c0 = np.polyfit(cx_, cy_, 1); xl = int(cx_.max()); yl = k_ * xl + c0
        sl = slice(int(yl) - 8, int(yl) + 9); col_rgb = a[sl, xl].copy(); col_a = alpha[sl, xl].copy() * th[sl, xl]
        for x in range(xl + 1, W):
            y = int(round(k_ * x + c0))
            if x >= edge[y]: break
            ys2 = np.arange(y - 8, y + 9)
            w_ = col_a[:, None]
            out[ys2, x] = out[ys2, x] * (1 - w_) + col_rgb * w_
            al[ys2, x] = np.maximum(al[ys2, x], col_a)
    al[fill] = 1
    # stray specks of cloth left over the gap: drop small opaque islands inside the box
    isl = (al > .1) & inb
    seen = np.zeros((H, W), bool)
    for y in range(y0, y1):
        for x in np.nonzero(isl[y] & ~seen[y])[0]:
            if seen[y, x]: continue
            st = [(y, x)]; comp = []; seen[y, x] = True
            while st:
                cy, cx = st.pop(); comp.append((cy, cx))
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < H and 0 <= nx < W and isl[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; st.append((ny, nx))
            if len(comp) <= 400:
                for cy, cx in comp: al[cy, cx] = 0
    # pinholes left in the slit after all that: close them from the opaque skin around
    hole = np.zeros((H, W), bool)
    for y in range(b['crotch'], gy1):
        op = al[y] > .5
        for x in range(gx0 - 95, gx0 + 40):
            if not op[x] and op[max(0, x - 50):x].any() and op[x + 1:x + 51].any(): hole[y, x] = True
    if hole.any():
        kn = (al > .5).astype(float)
        bk = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float)
        den = bk(kn * 255) / 255
        num = np.stack([bk(out[..., k] * kn) for k in range(3)], -1)
        out[hole] = num[hole] / np.maximum(den[hole], .05)[:, None]
        al[hole] = 1
    before = out.copy()
    out = organ_mosaic(out, b['organ'])
    al[np.abs(out - before).max(2) > 0] = 1         # blocks that hang over the gap are solid
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)), al


def peek(rgb, c):
    """The root of the shaft showing above a low waistband: draw + mosaic it, then put every dark cloth pixel back."""
    from paint_censor import organ_mosaic
    a = np.asarray(rgb).astype(float)
    c = dict(c)
    cut = c.pop('cut', None)  # rows below this are cloth whatever their colour (pouch highlights)
    out = organ_mosaic(a.copy(), c)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    cloth = ~((r - b > 30) & (r >= g))  # anything not warm skin/hair: grey pants, purple sash
    if cut:
        cloth[cut:] = True
    cloth = np.asarray(Image.fromarray((cloth * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(7))) > 0
    cloth = np.asarray(Image.fromarray((cloth * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))).astype(float)[..., None] / 255
    out = np.asarray(out).astype(float) * (1 - cloth) + a * cloth
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))


def fit_to(im, own, box, W, H):
    """box = (x0, y0, x1, y1) of the figure in `im`; it is scaled so its height fills H (minus 1 px) and centred on a white W x H canvas."""
    x0, y0, x1, y1 = box; k = (H - 2) / (y1 - y0)
    crop = im.crop(box).resize((round((x1 - x0) * k), H - 2), Image.LANCZOS)
    cv = Image.new('RGB', (W, H), (255, 255, 255)); cv.paste(crop, ((W - crop.width) // 2, 1))
    return cv, None


def run(id_):
    cf = CFG[id_]
    src = f'art/src/{id_}/'
    W, H = Image.open(src + cf['stages'][0][1] + '.webp').size
    imgs = {}
    for key, name in cf['stages']:
        raw = Image.open(src + name + '.webp')
        own = None
        if raw.mode == 'RGBA' and np.asarray(raw)[..., 3].min() < 250:      # a real transparent PNG: keep its alpha
            own = np.asarray(raw)[..., 3].astype(float) / 255
            wb = Image.new('RGBA', raw.size, 'white'); wb.alpha_composite(raw.convert('RGBA')); im = wb.convert('RGB')
        else:
            im = raw.convert('RGB')
        if name in cf.get('fit', {}):                                        # an image of another size/framing: scale the figure
            im, own = fit_to(im, own, cf['fit'][name], W, H)                 # to the canvas height, centred
        if name in cf['T']:
            im = align(im, cf['T'][name], W, H)
        if key == 'C' and 'bareown' in cf:
            im, own = bare_own(im, own, cf['bareown'])
        elif key == 'C':
            pre = np.asarray(im).astype(int)
            im = bare(im, cf['bare'])
            if own is not None:                                              # mosaic blocks over the gap between the thighs
                own = np.where(np.abs(np.asarray(im).astype(int) - pre).max(2) > 0, np.maximum(own, (np.asarray(im).min(2) < 243).astype(float)), own)
        if key in cf.get('peek', {}):
            im = peek(im, cf['peek'][key])
        if key in cf.get('baton', {}):
            from baton import draw_baton
            import baton as BT
            bc = dict(cf['baton'][key])
            if own is not None: bc['opaque'] = own > .5
            im = draw_baton(im, bc)
            if own is not None:                                              # the stick may hang over the background
                own = np.where(BT.LAST_MASK, 1.0, own)
        if own is not None:
            c = np.asarray(im).astype(float); af = np.clip(own, .05, 1)[..., None]
            c = np.clip((c - (1 - af) * 255) / af, 0, 255)                  # un-matte the white we composited on
            imgs[key] = defringe(c, own)
        else:
            imgs[key] = cutout(im)
    rk = cf.get('ref', 'B')
    ref = imgs[rk]
    for key in imgs:
        if key != rk and key not in cf.get('nomatch', ('B', 'C')):
            imgs[key] = match_skin(imgs[key], ref)
    for key, b in cf.get('bulge', {}).items():
        imgs[key] = bulge(imgs[key], *b)
    # one crop box for every stage
    al = np.maximum.reduce([im[..., 3] for im in imgs.values()]) > 10
    ys, xs = np.nonzero(al)
    pad = 12
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(W, xs.max() + pad), min(H, ys.max() + pad))
    sc = cf['W'] / (box[2] - box[0])
    for key, a in imgs.items():
        im = Image.fromarray(a, 'RGBA').crop(box)
        im = im.resize((cf['W'], round(im.height * sc)), Image.LANCZOS)
        im.save(f'web/art/ecard/{id_}_{key}.webp', quality=90, method=6)
        print(key, im.size)


if __name__ == '__main__':
    import os
    sys.path.insert(0, os.path.dirname(__file__))
    os.makedirs('web/art/ecard', exist_ok=True)
    for a in sys.argv[1:]:
        run(a)
