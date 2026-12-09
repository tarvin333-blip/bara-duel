# Cut card art off a plain/painted background but keep effects (flying cards, swirls, steam).
# Usage: python3 tools/skill_fxcut.py <name>...  reads <name>_rgb.png (832x1248) and <name>_cut.png (rembg isnet-anime), writes <name>_fx.png
import os, sys, numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session
from scipy import ndimage as nd
s = new_session('isnet-anime')
for n in sys.argv[1:]:
    im = Image.open(n + '_rgb.png').convert('RGB'); a = np.array(im).astype(float)
    f = np.array(Image.open(n + '_cut.png'))[..., 3] / 255.
    # background estimate: large median on a small copy, upscaled
    w = (nd.binary_dilation(f > .05, iterations=6) == 0).astype(float)
    num = nd.gaussian_filter(a * w[..., None], (30, 30, 0)); den = nd.gaussian_filter(w, 30)[..., None]
    fill = np.where(w[..., None] > 0, a, num / np.maximum(den, 1e-3))
    sm = Image.fromarray(np.clip(fill, 0, 255).astype('uint8')).resize((208, 312), Image.BILINEAR)
    bgs = np.stack([nd.median_filter(np.array(sm)[..., c], size=21) for c in range(3)], -1).astype('uint8')
    if os.environ.get('GREYBG'):   # background is a neutral grey: big glows must not tint the estimate
        bgs = np.stack([nd.median_filter(np.array(sm).mean(2), size=int(os.environ.get('GREYBG')))] * 3, -1).astype('uint8')
    bg = np.array(Image.fromarray(bgs).resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))).astype(float)
    d = np.abs(a - bg).max(2)
    T = float(os.environ.get('FXT', 20)); fx = np.clip((d - T) / 44, 0, 1)
    fx = np.array(Image.fromarray((fx * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))) / 255.
    # grey background trapped inside the figure mask (gaps between legs and chair)
    sat = a.max(2) - a.min(2)
    g = (f > .5) & (d < 14) & (sat < 22)
    lab, k = nd.label(g)
    if k:
        sz = nd.sum(g, lab, range(1, k + 1)); keep = np.isin(lab, np.where(sz > 400)[0] + 1)
        keep = nd.binary_dilation(keep, iterations=2) & (d < 30)
        f = np.where(keep, 0, f); print(n, 'trapped px', int(keep.sum()))
    A = np.maximum(f, fx)
    out = a.copy(); m = (f < .5) & (A > .02)
    out[m] = np.clip((a[m] - bg[m] * (1 - A[m, None])) / np.maximum(A[m, None], .08), 0, 255)
    o = np.dstack([out, A * 255]).astype('uint8')
    Image.fromarray(o).save(n + '_fx.png')
    io = Image.fromarray(o); b = Image.new('RGBA', io.size, (40, 30, 60, 255)); b.alpha_composite(io); b.convert('RGB').save(n + '_fxd.jpg')
