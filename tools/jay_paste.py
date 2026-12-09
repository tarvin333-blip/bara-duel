"""Jay bare stage C: the user's nude (art/src/jay/B4_nude.webp, black background) + the user's organ drawing pasted on
and mosaicked. usage: python3 tools/jay_paste.py  -> art/src/jay/C.webp (864x1152 transparent), then tools/jay_stage_in.py"""
import numpy as np, sys
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
S = dict(cx=398, top=626, sc=1.22, cell=26)
im = Image.open('art/src/jay/B4_nude.webp').convert('RGB'); ar = np.asarray(im).astype(float)
# cut the black background out (flood from the border; dark outlines stay because they are not connected through pure black)
dark = ar.max(2) < 22; lab, n = ndi.label(dark); edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); edge.discard(0)
sizes = ndi.sum(dark, lab, range(n + 1)); big = {i for i in range(1, n + 1) if sizes[i] > 300}; bg = np.isin(lab, list(edge | big))
alpha = (~bg).astype(float); alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))).astype(float) / 255
o = Image.open('art/src/jay/organ_ref.png').convert('RGBA'); oa = np.asarray(o).astype(float)
box = o.getbbox(); o = o.crop((80, 40, 170, 172)); oa = np.asarray(o).astype(float)
m = oa[..., 3] / 255; rgb = oa[..., :3]
# keep only the organ itself: drop the pale paper-white fringe
white = (rgb.min(2) > 215); m = m * (~white)
m = ndi.binary_opening(m > .5, iterations=1).astype(float); m = ndi.binary_fill_holes(m > .5).astype(float)
lab2, k = ndi.label(m > .5)
if k > 1: m = (lab2 == (1 + np.argmax(ndi.sum(m, lab2, range(1, k + 1))))).astype(float)
# match the organ's skin to Jay's: his warm lit thigh skin vs the drawing's mean
ys, xs = np.mgrid[700:780, 300:360]; tk = ar[ys, xs].reshape(-1, 3); tk = tk[(tk[:, 0] > 170) & (tk[:, 0] - tk[:, 2] > 50)]; jskin = np.median(tk, 0)
sk = (m > .5) & (rgb[..., 0] - rgb[..., 2] > 25) & (rgb[..., 0] > 150); oskin = np.median(rgb[sk], 0); print('skin', jskin, oskin)
f = jskin / oskin; rgb2 = np.clip(rgb * (.55 + .45 * f), 0, 255)
W = int(o.width * S['sc']); Hh = int(o.height * S['sc'])
R = Image.fromarray(rgb2.astype(np.uint8)).resize((W, Hh), Image.LANCZOS); M = Image.fromarray((m * 255).astype(np.uint8)).resize((W, Hh), Image.LANCZOS)
x0, y0 = S['cx'] - W // 2, S['top']
out = ar.copy(); full = np.zeros(ar.shape[:2])
mm = np.asarray(M).astype(float) / 255
out[y0:y0 + Hh, x0:x0 + W] = out[y0:y0 + Hh, x0:x0 + W] * (1 - mm[..., None]) + np.asarray(R).astype(float) * mm[..., None]
full[y0:y0 + Hh, x0:x0 + W] = mm
# mosaic: grid anchored on the organ box, a cell becomes a block when the organ covers 30% of it
c = S['cell']; res = out.copy(); rng = np.random.default_rng(5)
for gy in range(y0 - c, y0 + Hh + c, c):
    for gx in range(x0 - c, x0 + W + c, c):
        cov = full[gy:gy + c, gx:gx + c]
        if cov.size == 0 or cov.mean() < .12: continue
        reg = out[gy:gy + c, gx:gx + c]; w = (cov > .3)[..., None]
        col = (reg * w).sum((0, 1)) / max(w.sum(), 1) * (1 + rng.normal(0, .035))
        res[gy:gy + c, gx:gx + c] = np.clip(col, 0, 255)
out = res
rgba = np.dstack([out, alpha * 255]).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save('art/src/jay/C.webp', lossless=True)
bgc = Image.new('RGBA', (864, 1152), (40, 40, 48, 255)); bgc.alpha_composite(Image.fromarray(rgba))
bgc.crop((250, 520, 600, 860)).resize((700, 680)).save('docs/portrait/jay_C_paste.png')
