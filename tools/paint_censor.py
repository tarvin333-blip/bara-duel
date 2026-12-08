"""Mosaic + SECRET on a painted scene whose bare crotch came out flat (no organ).
Learnt from the user's reference censors (2026-12-08):
  * the mosaic follows the organ's own outline as a stepped silhouette; it is not a blob or an ellipse around it, and the
    skin around it stays sharp (that stepped silhouette is what makes it read as an organ);
  * colours come from the man's own skin but deeper and redder (more blood), the head the same family a step darker, never pink;
  * every cell keeps the light: a lit side, a dark side, a darker underside, so the cylinder still reads through the blocks;
  * cells about 2-3% of the picture width.
Each picture sets its own organ (base, direction 0 = hanging / 180 = standing up, length, girth, cell) scaled to the man.
usage: python3 tools/paint_censor.py ben_s5   (reads web/art/paint/<id>_plain.webp, writes web/art/paint/<id>.webp)"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
import numpy as np
CFG = {
  # ben_s5: open fly, waist ~200 px wide in a 264 px picture: big man, standing up out of the fly along his belly; balls stay in the jeans
  'ben_s5': dict(base=(208, 392), ang=176, L=96, g=30, bend=.06, cell=10, balls=True, light=-1, bar=0, font=7)   # bar: small, on the head (user 2026-12-08),
}
def run(nm):
    c = CFG[nm]
    ar = np.asarray(Image.open(f'web/art/paint/{nm}_plain.webp').convert('RGB')).astype(float)
    Image.fromarray(np.clip(organ_mosaic(ar, c), 0, 255).astype(np.uint8)).save(f'web/art/paint/{nm}.webp', quality=92, method=6); print(nm, 'ok')
def organ_mosaic(ar, c):
    """ar: H x W x 3 float. Returns the picture with the organ drawn and mosaicked (SECRET bar only if c['bar'])."""
    H, W = ar.shape[:2]; rng = np.random.default_rng(3)
    bx, by = c['base']; a = math.radians(c['ang']); ux, uy = math.sin(a), math.cos(a); px, py = -uy, ux
    L, g = c['L'], c['g']
    # his skin: the median of warm, lit pixels around the base
    ys, xs = np.mgrid[max(0, by - 70):by - 10, max(0, bx - 40):bx + 40]; pick = ar[ys, xs].reshape(-1, 3)
    pick = pick[(pick[:, 0] > 150) & (pick[:, 0] - pick[:, 2] > 50)]; skin = np.median(pick, 0) if len(pick) > 20 else np.array([214, 150, 118])
    # the local skin under and around the organ, light included: a normalised blur over warm skin pixels only, so the organ
    # takes the colour and the light of the belly it lies on (a fixed tint jumped out of the picture and looked fake)
    from PIL import ImageFilter
    sk = ((ar[..., 0] > 120) & (ar[..., 0] - ar[..., 2] > 40)).astype(float)
    blur = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(float)
    num = np.stack([blur(ar[..., k] * sk) for k in range(3)], -1); den = blur(sk * 255)[..., None] / 255
    field = np.where(den > .05, num / np.maximum(den, 1e-3), skin)
    tint = np.array(c.get('tint', [.95, .88, .86])); htint = np.array(c.get('htint', [.94, .74, .76]))   # head: redder, a touch of purple, still from his skin
    yy, xx = np.mgrid[0:H, 0:W].astype(float); dx, dy = xx - bx, yy - by
    al, ac = dx * ux + dy * uy, dx * px + dy * py            # along the shaft from the base, across it
    f = np.clip(al / L, 0, 1); ac = ac - c.get('bend', 0) * L * f * f   # a slight curve, not a ruler
    half = g / 2 * (1 + .1 * np.sin(f * math.pi)) * (1 - .08 * f)
    shaft = (al >= -2) & (al <= L - g * .45) & (np.abs(ac) <= half)
    fb = (L - g * .45) / L; hx, hy = bx + ux * (L - g * .45) + px * c.get('bend', 0) * L * fb * fb, by + uy * (L - g * .45) + py * c.get('bend', 0) * L * fb * fb; hr = g * .58
    hd = np.hypot(xx - hx, yy - hy); head = hd <= hr
    hair = (np.hypot(dx, dy) <= g * .45) & (al < g * .08)    # a small tuft where it leaves the fly (a big one read as a dark box)
    if c.get('hair_up'):   # a dark pubic patch above the root, mosaicked with the organ (it also hides where a painted-out garment ended)
        rx, ry, oy = c['hair_up']; hair |= ((xx - bx) / rx) ** 2 + ((yy - (by + oy)) / ry) ** 2 <= 1
    balls = np.zeros_like(shaft); bsh = np.ones((H, W))
    if c['balls']:
        for k in (-1, 1):
            bo = c.get('bo', -.75); cx_, cy_ = bx + px * k * g * .5 + ux * g * bo, by + py * k * g * .5 + uy * g * bo; br = g * .62   # bo: balls along the shaft (+, hanging) or behind the base (-, standing up)
            dd = np.hypot(xx - cx_, yy - cy_); inn = dd <= br; balls |= inn
            sp = .5 + .62 * np.sqrt(np.clip(1 - (dd / br) ** 2, 0, 1)) + .12 * lt_ * np.clip(((xx - cx_) * px + (yy - cy_) * py) / br, -1, 1) if (lt_ := c['light']) else 1
            bsh = np.where(inn, np.minimum(bsh, sp) if k == 1 else sp, bsh)
    lt = c['light']   # which side the light comes from (+1 / -1 across the shaft)
    t = np.clip(ac / np.maximum(half, 1), -1, 1)
    shade = .52 + .62 * np.sqrt(np.clip(1 - t * t, 0, 1)) + .16 * t * lt   # round: lit middle, dark edges, a brighter lit side
    # veins: two sinuous dark lines along the shaft; a dark rim under the head
    for ph, amp, off in ((0, .22, .18), (2.1, .16, -.28)):
        vt = off + amp * np.sin(f * 7 + ph); shade = np.where(np.abs(t - vt) < .09, shade * .8, shade)
    shade = np.where((al > L - g * 1.05) & (al < L - g * .8), shade * .72, shade)
    texture = 1 + .1 * rng.standard_normal((H, W))   # skin grain, hair and wrinkles so every block is its own colour
    col = np.zeros((H, W, 3)); mask = np.zeros((H, W), bool)
    hairtex = np.where(rng.random((H, W)) < .45, .45, 1.0)   # dark strands among skin
    seam = np.abs(ac) < g * .06   # the line between the balls
    for m_, tn, sh_ in ((balls, tint * .88, bsh * np.where(seam, .7, 1) * (1 + .14 * rng.standard_normal((H, W)))), (shaft, tint, shade * texture), (hair, tint * (.62 if c.get('hair_up') else .8), hairtex * texture)):
        if not m_.any(): continue
        col[m_] = field[m_] * tn * sh_[m_][:, None]; mask |= m_
    hs = (.55 + .6 * np.sqrt(np.clip(1 - (hd / hr) ** 2, 0, 1)) + .14 * lt * np.clip(((xx - hx) * px + (yy - hy) * py) / hr, -1, 1)) * texture
    col[head] = field[head] * htint * hs[head][:, None]; mask |= head
    out = ar.copy(); out[mask] = col[mask]
    # mosaic only where the organ is: a cell becomes a block when the organ covers a third of it, and takes the organ's mean colour
    # blocks inside, but the outline is the organ's own soft round edge (squares at the rim read as a box)
    cell = c['cell']; blk = ar.copy()
    y0, y1 = np.nonzero(mask.any(1))[0][[0, -1]]; x0, x1 = np.nonzero(mask.any(0))[0][[0, -1]]
    for gy in range(y0 - cell, y1 + cell, cell):
        for gx in range(x0 - cell, x1 + cell, cell):
            sl = (slice(max(0, gy), gy + cell), slice(max(0, gx), gx + cell)); mm = mask[sl]
            if mm.any():   # each block its own colour: a little light and warmth jitter, as a real mosaic over skin, hair and shade
                j = rng.normal(0, .07); w = rng.normal(0, .03); blk[sl] = out[sl][mm].mean(0) * (1 + j) * np.array([1 + w, 1, 1 - w])
    from PIL import ImageFilter as IF
    if c.get('soft'):   # round rim (the user's phone mock-up)
        edge = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(IF.MaxFilter(3)).filter(IF.GaussianBlur(1.6))).astype(float)[..., None] / 255
        res = ar * (1 - edge) + blk * edge
    else:   # hard square steps, a narrow column of blocks along the shaft (the user's photo references): a cell is a block when the organ covers 30% of it
        res = ar.copy()
        for gy in range(y0 - cell, y1 + cell, cell):
            for gx in range(x0 - cell, x1 + cell, cell):
                sl = (slice(max(0, gy), gy + cell), slice(max(0, gx), gx + cell))
                if mask[sl].mean() >= .3: res[sl] = blk[sl]
    if not c.get('bar'): return res   # the user dropped the SECRET bar (2026-12-08): mosaic only
    img = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', c['font'])
    cx_, cy_ = bx + ux * L * c['bar'], by + uy * L * c['bar']; bw, bh = int(c['font'] * 5.8), int(c['font'] * 1.45)
    d.rectangle([cx_ - bw / 2, cy_ - bh / 2, cx_ + bw / 2, cy_ + bh / 2], fill=(10, 8, 8)); d.text((cx_, cy_ + 1), 'SECRET', font=fo, fill=(236, 226, 200), anchor='mm')
    return np.asarray(img).astype(float)
if __name__ == '__main__': run(sys.argv[1])
