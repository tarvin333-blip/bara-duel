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
    # needle warden: the briefs base was drawn in another pose, so the outfit stage is the reference and there is
    # no B stage; sources are real transparent PNGs (their own alpha is used). Stages 1 and 2 ride so low that the
    # root shows above the cloth: 'peek' draws it and mosaics it, then puts the cloth back on top.
    'wneedle': {
        'T': {},
        'ref': 'A',
        'stages': [('A', 'dressed'), ('A1', 'torn1'), ('A2', 'torn2')],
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
    out[m] *= (1 + .035 * rng.standard_normal((H, W)))[m][:, None]
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., None] / 255
    out = a * (1 - soft) + out * soft
    out = organ_mosaic(out, b['organ'])
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))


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
        if name in cf['T']:
            im = align(im, cf['T'][name], W, H)
        if key == 'C':
            im = bare(im, cf['bare'])
        if key in cf.get('peek', {}):
            im = peek(im, cf['peek'][key])
        if own is not None:
            c = np.asarray(im).astype(float); af = np.clip(own, .05, 1)[..., None]
            c = np.clip((c - (1 - af) * 255) / af, 0, 255)                  # un-matte the white we composited on
            imgs[key] = defringe(c, own)
        else:
            imgs[key] = cutout(im)
    rk = cf.get('ref', 'B')
    ref = imgs[rk]
    for key in imgs:
        if key not in (rk, 'B', 'C'):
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
