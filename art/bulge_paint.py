#!/usr/bin/env python3
"""Fill out the crotch on the painted cut-ins.

Two things happen inside one small ellipse and nothing happens outside it:
a local spherize pushes the existing paint outward so the pouch reads rounder,
and a sphere-normal light adds a top highlight and a lower-rim shadow. The
paint keeps its own colour, fabric grain and line work -- nothing is painted
on top. The ellipse is kept clear of waistbands and seams so they stay
straight; the only hand-tuned numbers are in SPEC below.

    python3 bulge_paint.py                      # list what is recorded, writes nothing
    python3 bulge_paint.py --write ben_art1 ... # apply to the named files

The warp is NOT idempotent: running it twice over the same file bulges it
twice. That is why --write takes explicit names and never does the whole
table -- SPEC is the record of what each file was given, not a to-do list.
"""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

np.seterr(invalid='ignore')
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'art', 'paint')

#            cx     cy     rx    ry    amt  shade lift
SPEC = {
    'tiger_g2': (.552, .726, .068, .058, .19, .15, .10),   # loose muay-thai shorts: a soft swell only
    'tiger_g3': (.545, .675, .055, .050, .26, .17, .11),   # white briefs, standing
    'tiger_g4': (.408, .692, .056, .050, .26, .17, .11),   # lying on the bed
    'tiger_g5': (.278, .682, .052, .055, .28, .18, .12),   # lying, three-quarter
    'tiger_n1': (.510, .600, .042, .052, .28, .16, .11),   # the hand wrap hanging over him
    # Ben lives in stiff denim, so his swell is softer than cloth that clings
    'ben_art1':  (.470, .496, .050, .044, .23, .16, .11),  # standing, hand in pocket
    'ben_art2':  (.500, .496, .050, .044, .23, .16, .11),  # standing, arms crossed
    'ben_art3':  (.468, .586, .050, .044, .23, .16, .11),  # perched on the stool
    'ben_art4':  (.546, .546, .054, .046, .23, .16, .11),  # sunk in the armchair
}

def bulge(im, cx, cy, rx, ry, amt=.26, shade=.17, lift=.11):
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    CX, CY, RX, RY = cx * W, cy * H, rx * W, ry * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - CX) / RX, (yy - CY) / RY
    r = np.sqrt(dx * dx + dy * dy)
    inside = r < 1
    # sample nearer the centre inside the disc, by 0 at the rim and amt in the middle
    f = np.where(inside, 1 - amt * np.sin(np.pi * np.clip(r, 0, 1)) ** 1.4, 1.0)
    sx, sy = CX + (xx - CX) * f, CY + (yy - CY) * f
    out = np.empty_like(a)
    for c in range(a.shape[2]):
        out[..., c] = map_coordinates(a[..., c], [sy, sx], order=1, mode='nearest')
    # a sphere over the same disc, lit from the upper left
    nz = np.sqrt(np.clip(1 - r * r, 0, 1))
    lam = np.clip(-.45 * dx - .62 * dy + nz * .78, -1, 1)
    k = np.where(inside, 1 + lift * np.clip(lam, 0, 1) ** 1.6 - shade * np.clip(-lam, 0, 1) ** 1.2, 1)
    k = gaussian_filter(k, max(1.0, min(RX, RY) * .16))
    out[..., :3] = np.clip(out[..., :3] * k[..., None], 0, 255)
    return Image.fromarray(out.astype(np.uint8), im.mode)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if '--write' not in sys.argv:
        for name, p in SPEC.items():
            print('%-12s cx=%.3f cy=%.3f rx=%.3f ry=%.3f amt=%.2f' % ((name,) + p[:5]))
        print('\nnothing written; pass --write and the names to apply')
        sys.exit()
    if not args:
        sys.exit('--write needs file names: the warp is not idempotent')
    for name in args:
        f = os.path.join(ART, name + '.webp')
        im = Image.open(f).convert('RGB')
        bulge(im, *SPEC[name]).save(f, 'WEBP', quality=90, method=6)
        print('wrote', name, im.size)
