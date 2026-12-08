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
  'ben_s5': dict(base=(207, 432), ang=170, L=82, g=28, cell=6, balls=False, light=-1, bar=.5, font=11),
}
def run(nm):
    c = CFG[nm]
    img = Image.open(f'web/art/paint/{nm}_plain.webp').convert('RGB'); ar = np.asarray(img).astype(float); H, W = ar.shape[:2]
    bx, by = c['base']; a = math.radians(c['ang']); ux, uy = math.sin(a), math.cos(a); px, py = -uy, ux
    L, g = c['L'], c['g']
    # his skin: the median of warm, lit pixels around the base
    ys, xs = np.mgrid[max(0, by - 70):by - 10, max(0, bx - 40):bx + 40]; pick = ar[ys, xs].reshape(-1, 3)
    pick = pick[(pick[:, 0] > 150) & (pick[:, 0] - pick[:, 2] > 50)]; skin = np.median(pick, 0) if len(pick) > 20 else np.array([214, 150, 118])
    shaftC, headC, hairC = skin * [.84, .66, .62], skin * [.74, .50, .47], skin * [.55, .5, .5]   # deeper, redder; head darker, not pink
    yy, xx = np.mgrid[0:H, 0:W].astype(float); dx, dy = xx - bx, yy - by
    al, ac = dx * ux + dy * uy, dx * px + dy * py            # along the shaft from the base, across it
    f = np.clip(al / L, 0, 1); half = g / 2 * (1 + .1 * np.sin(f * math.pi)) * (1 - .08 * f)
    shaft = (al >= -2) & (al <= L - g * .45) & (np.abs(ac) <= half)
    hx, hy = bx + ux * (L - g * .45), by + uy * (L - g * .45); hr = g * .58
    hd = np.hypot(xx - hx, yy - hy); head = hd <= hr
    hair = (np.hypot(dx, dy) <= g * .62) & (al < g * .12)    # a small tuft where it leaves the fly (a big one read as a dark box)
    balls = np.zeros_like(shaft)
    if c['balls']:
        for k in (-1, 1):
            cx_, cy_ = bx + px * k * g * .48 - ux * g * .45, by + py * k * g * .48 - uy * g * .45
            balls |= np.hypot(xx - cx_, yy - cy_) <= g * .62
    lt = c['light']   # which side the light comes from (+1 / -1 across the shaft)
    t = np.clip(ac / np.maximum(half, 1), -1, 1)
    shade = .55 + .55 * np.sqrt(np.clip(1 - t * t, 0, 1)) + .18 * t * lt   # round: lit middle, dark edges, a brighter lit side
    col = np.zeros((H, W, 3)); mask = np.zeros((H, W), bool)
    for m_, base_, sh_ in ((balls, skin * [.72, .56, .52], .9), (shaft, shaftC, None), (hair, hairC, 1.0)):
        if not m_.any(): continue
        col[m_] = base_ * (shade[m_][:, None] if sh_ is None else sh_); mask |= m_
    hs = .6 + .55 * np.sqrt(np.clip(1 - (hd / hr) ** 2, 0, 1)) + .15 * lt * np.clip(((xx - hx) * px + (yy - hy) * py) / hr, -1, 1)
    col[head] = headC * hs[head][:, None]; mask |= head
    out = ar.copy(); out[mask] = col[mask]
    # mosaic only where the organ is: a cell becomes a block when the organ covers a third of it, and takes the organ's mean colour
    cell = c['cell']; res = ar.copy()
    y0, y1 = np.nonzero(mask.any(1))[0][[0, -1]]; x0, x1 = np.nonzero(mask.any(0))[0][[0, -1]]
    for gy in range(y0 - cell, y1 + cell, cell):
        for gx in range(x0 - cell, x1 + cell, cell):
            sl = (slice(max(0, gy), gy + cell), slice(max(0, gx), gx + cell)); mm = mask[sl]
            if mm.mean() < .34: continue
            res[sl] = out[sl][mm].mean(0)
    img = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', c['font'])
    cx_, cy_ = bx + ux * L * c['bar'], by + uy * L * c['bar']; bw, bh = int(c['font'] * 5.8), int(c['font'] * 1.45)
    d.rectangle([cx_ - bw / 2, cy_ - bh / 2, cx_ + bw / 2, cy_ + bh / 2], fill=(10, 8, 8)); d.text((cx_, cy_ + 1), 'SECRET', font=fo, fill=(236, 226, 200), anchor='mm')
    img.save(f'web/art/paint/{nm}.webp', quality=92, method=6); print(nm, 'ok, skin', skin.round())
if __name__ == '__main__': run(sys.argv[1])
