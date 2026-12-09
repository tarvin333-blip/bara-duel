"""Ming bare stage C: the user's nude (art/src/ming/C_nude.png, cut from the grey background) + the user's own organ
drawing (art/src/organs/hang_front.png) pasted, skin-matched and mosaicked.
usage: python3 tools/ming_paste.py [nomosaic]  -> art/src/ming/C.png (and C_nomosaic.png)"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
S = dict(cx=390, top=688, sc=1.3, cell=28)
im = Image.open('art/src/ming/C_nude.png').convert('RGBA'); base = np.asarray(im).astype(float); ar = base[..., :3]; alpha = base[..., 3] / 255
o = Image.open('art/src/organs/hang_front.png').convert('RGBA'); oa = np.asarray(o).astype(float); m = oa[..., 3] / 255; rgb = oa[..., :3]
m = ndi.binary_fill_holes(m > .45).astype(float)
ys, xs = np.mgrid[690:760, 440:500]; tk = ar[ys, xs].reshape(-1, 3); tk = tk[(tk[:, 0] > 170) & (tk[:, 0] - tk[:, 2] > 50)]; mskin = np.median(tk, 0)
sk = (m > .5) & (rgb[..., 0] - rgb[..., 2] > 25) & (rgb[..., 0] > 150); oskin = np.median(rgb[sk], 0); print('skin', mskin, oskin)
f = mskin / oskin; rgb2 = np.clip(rgb * (.45 + .55 * f), 0, 255)
W = int(o.width * S['sc']); Hh = int(o.height * S['sc'])
R = Image.fromarray(rgb2.astype(np.uint8)).resize((W, Hh), Image.LANCZOS); M = Image.fromarray((m * 255).astype(np.uint8)).resize((W, Hh), Image.LANCZOS)
x0, y0 = S['cx'] - W // 2, S['top']; mm = np.asarray(M).astype(float) / 255
out = ar.copy(); full = np.zeros(ar.shape[:2]); a2 = alpha.copy()
out[y0:y0 + Hh, x0:x0 + W] = out[y0:y0 + Hh, x0:x0 + W] * (1 - mm[..., None]) + np.asarray(R).astype(float) * mm[..., None]
full[y0:y0 + Hh, x0:x0 + W] = mm; a2 = np.maximum(a2, full)
def save(o_, name): Image.fromarray(np.dstack([np.clip(o_, 0, 255), a2 * 255]).astype(np.uint8), 'RGBA').save(name)
save(out, 'art/src/ming/C_nomosaic.png')
c = S['cell']; res = out.copy(); rng = np.random.default_rng(5)
for gy in range(y0 - c, y0 + Hh + c, c):
    for gx in range(x0 - c, x0 + W + c, c):
        cov = full[gy:gy + c, gx:gx + c]
        if cov.size == 0 or cov.mean() < .22: continue
        reg = out[gy:gy + c, gx:gx + c]; w = (cov > .3)[..., None]
        res[gy:gy + c, gx:gx + c] = np.clip((reg * w).sum((0, 1)) / max(w.sum(), 1) * (1 + rng.normal(0, .035)), 0, 255)
        a2[gy:gy + c, gx:gx + c] = 1.0
save(res, 'art/src/ming/C.png'); print('ok', x0, y0, W, Hh)
