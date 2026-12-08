"""Draw a black rubber nightstick into a painted picture (ChatGPT refuses the suggestive poses, so the stick is ours).

draw_baton(rgb, cfg) -> rgb
  cfg: top (x, y) end of the handle, bot (x, y) end of the stick, w width in px,
       cloth: box (x0, y0, x1, y1) where the briefs/trousers are: inside it the stick runs under the cloth,
       so only a ridge pressed into the fabric shows; outside, the rubber is painted.
Light comes from the upper left as in our paintings: a broad soft sheen, a thin specular line, dark rims,
grip rings on the handle, a flared knob at the top, a soft shadow cast on the skin to the lower right.
"""
import math
import numpy as np
from PIL import Image, ImageFilter


def _blur(m, s):
    return np.asarray(Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float) / 255


def cloth_mask(a, box):
    """Dark briefs inside box (their sheen included by a mode filter)."""
    H, W = a.shape[:2]; x0, y0, x1, y1 = box
    m = np.zeros((H, W), bool); sub = a[y0:y1, x0:x1]
    dark = (sub.max(2) < 115) & (np.abs(sub[..., 0] - sub[..., 2]) < 30)
    d = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(5))
    d = np.asarray(d.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0    # close the holes (sheen spots)
    skin = (sub[..., 0] - sub[..., 2] > 45) & (sub[..., 0] > 120)
    d = Image.fromarray(((d & ~skin) * 255).astype(np.uint8))
    m[y0:y1, x0:x1] = np.asarray(d.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11))) > 0   # painted spots inside
    return m


def whiten(rgb, mask, tone=(250, 244, 234)):
    """Black briefs -> white cotton: the fabric's own light and shade kept (stretched to a light range),
    folds and the shadow under the belly stay darker, edges blended."""
    a = np.asarray(rgb).astype(float)
    lum = a.mean(2); v = lum[mask]
    lo, hi = np.percentile(v, 3), np.percentile(v, 99)
    n = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)
    col = np.array(tone, float)[None, None, :] * (.5 + .5 * n[..., None] ** .8)
    col = col * np.array([1, .985, .965])                       # a little warmth from his skin
    k = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
    return Image.fromarray(np.clip(a * (1 - k) + col * k, 0, 255).round().astype(np.uint8))


LAST_MASK = None


def draw_baton(rgb, c):
    a = np.asarray(rgb).astype(float)
    H, W = a.shape[:2]
    (tx, ty), (bx, by), w = c['top'], c['bot'], c['w']
    L = math.hypot(bx - tx, by - ty); ux, uy = (bx - tx) / L, (by - ty) / L; px, py = -uy, ux
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    al = (xx - tx) * ux + (yy - ty) * uy          # along the stick from the top
    ac = (xx - tx) * px + (yy - ty) * py          # across
    r = np.full((H, W), w / 2.0)
    knob = c.get('knob', 18)
    r = np.where(al < knob, w / 2 * (1.14 - .06 * np.clip(al / knob, 0, 1)), r)          # flared knob
    r = np.where((al >= knob) & (al < knob + 6), w / 2 * .93, r)                         # neck under the knob
    inside = (al >= 0) & (al <= L) & (np.abs(ac) <= r)
    capr = w / 2 * 1.14                                                                   # round ends
    endT = np.hypot(xx - tx, yy - ty) <= capr
    endB = np.hypot(xx - bx, yy - by) <= w / 2
    stick = inside | (endT & (al < 0)) | (endB & (al > L))
    t = np.clip(ac / np.maximum(r, 1), -1, 1)
    # cloth box: below its top edge per column (the first dark cloth pixel) the stick is under the fabric
    x0, y0, x1, y1 = c['cloth']
    clothm = c['mask'] if 'mask' in c else cloth_mask(a, c['cloth'])
    under = np.zeros((H, W), bool)
    for x in range(x0, x1):
        ys_ = np.nonzero(clothm[:, x])[0]
        if len(ys_): under[ys_.min():ys_.max() + 2, x] = True     # top to bottom of the cloth (its highlights included)
    out = a.copy()
    # cast shadow on the skin: offset to the lower right, soft
    sh = np.zeros((H, W)); sh[stick & ~under] = 1
    sh = np.roll(np.roll(sh, int(w * .28), 1), int(w * .2), 0)
    sh = _blur(sh, w * .22) * (~stick) * (~under) * c.get('shadow', .5)
    out *= (1 - sh)[..., None]
    # rubber
    base = np.array(c.get('col', [38, 36, 42]), float)
    body = .55 + .5 * np.sqrt(np.clip(1 - t * t, 0, 1))
    sheen = np.exp(-((t + .38) / .2) ** 2) * 70 + np.exp(-((t + .45) / .05) ** 2) * 120   # broad sheen + specular line
    rim = np.exp(-((t - .9) / .1) ** 2) * 26                                               # warm bounce from his skin on the right
    grip = np.where((al > knob + 8) & (al < c.get('grip', 120)), .82 + .18 * (np.sin(al * 2 * math.pi / 9) > 0), 1)
    col = base[None, None, :] * body[..., None] * grip[..., None] + sheen[..., None] * np.array([.9, .92, 1]) + rim[..., None] * np.array([1, .7, .5])
    # top cap: a lit ellipse on the end of the knob
    cap = endT & (al < 3)
    col[cap] = col[cap] * .7 + 30
    rng = np.random.default_rng(7)
    col += rng.normal(0, 3.5, (H, W))[..., None]                                          # painted grain, not CG-clean
    col = np.where((np.abs(t) > .9)[..., None], col * .55, col)                           # dark line art at the rims
    vis = stick & ~under
    edge = _blur(vis.astype(float), .7)
    out = out * (1 - edge[..., None]) + col * edge[..., None]
    # under the cloth: the fabric is stretched over the stick: lift it on the lit side, darken the far edge
    ridge = stick & under
    if ridge.any():
        k = _blur(ridge.astype(float), 1.5)
        lift = (np.exp(-((t + .3) / .35) ** 2) * 75 - np.exp(-((t - .85) / .2) ** 2) * 25) * k
        out[under] += lift[under][:, None] * np.array([.95, .95, 1])
        # thin cotton: the dark rod shows faintly through it
        if c.get('sheer'):
            sk = _blur((stick & under).astype(float), 2) * under
            out = out * (1 - c['sheer'] * sk[..., None] * (.75 + .25 * np.sqrt(np.clip(1 - t * t, 0, 1)))[..., None]) + c['sheer'] * sk[..., None] * base * .6
        # tension creases running from the stick out into the fabric, fading
        cr = np.zeros((H, W))
        for s in (-1, 1):
            for k_ in range(3):
                off = (k_ + 1) * w * .9
                cr += np.exp(-((ac - s * (w / 2 + off * .6)) / 7) ** 2) * np.exp(-((al - (L * (.55 + .12 * k_))) / (w * 1.2)) ** 2)
        out[under] += (cr * 9)[under][:, None]
        # the rounded end pushing out the bottom of the pouch, and the shadow along the far side
        endb = np.exp(-(((xx - bx) ** 2 + (yy - by) ** 2) / (2 * (w * .45) ** 2))) * under
        out += (endb * 26)[..., None]
        far = np.exp(-((ac - w * .62) / 4) ** 2) * (al > 0) * (al < L) * under
        out *= (1 - .35 * far)[..., None]
        # the waistband ridge where the stick goes in: a short bright lip
        lip = vis.copy(); lip[:] = False
        for x in range(x0, x1):
            ys_ = np.nonzero(under[:, x] & stick[:, x])[0]
            if len(ys_) and vis[ys_.min() - 1, x]: lip[ys_.min():ys_.min() + 3, x] = True   # only where the rubber goes in
        out[lip] = out[lip] * .6 + 60
    global LAST_MASK
    LAST_MASK = vis
    if 'behind' in c:   # below this row his thighs are in front of the stick: the end slips into the gap between them
        th = (np.arange(H)[:, None] > c['behind']) & c['opaque'] & ~stick_bg(a)
        out[th] = a[th]; LAST_MASK = vis & ~th
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))


def stick_bg(a):
    return a.min(2) > 243          # white background of the composited source
