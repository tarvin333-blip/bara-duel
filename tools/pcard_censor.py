"""Stage-3 painted cards: the briefs are replaced by a bare body with a mosaic over a shaft shape with pubic hair, plus the SECRET bar.
usage: python3 tools/pcard_censor.py ben|tiger|dave   (reads web/art/pcard/<id>_B.webp (dave: dave_Cplain.webp), writes web/art/pcard/<id>_C.webp)
The mosaic hides everything: it is skin-toned blocks with the suggestion of a shaft, as in the other censored paintings."""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
CFG = {   # bbox of the briefs, mosaic centre (cx, cy), half sizes, test for the briefs colours
  'ben':   dict(box=(172, 362, 400, 482), c=(276, 452), rx=44, ry=60, white=190, red=False),
  'tiger': dict(box=(160, 388, 382, 508), c=(273, 462), rx=44, ry=61, white=205, red=True),
  # dave holds his hat over the crotch: the white jock strap at the hip is painted out and the mosaic + SECRET sits over the hat
  'dave':  dict(src='dave_Cplain', out='dave_C', box=(140, 385, 224, 430), c=(300, 506), rx=44, ry=58, white=170, red=False),
}
BAR = False   # the user dropped the SECRET bar (2026-12-08): mosaic only
def run(hid, cell=14, seed=7):
    cfg = CFG[hid]; random.seed(seed); np.random.seed(seed)
    im = Image.open(f"web/art/pcard/{cfg.get('src', hid + '_B')}.webp").convert('RGBA'); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    x0, y0, x1, y1 = cfg['box']; inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    briefs = inb & (A > 200) & (((R > cfg['white']) & (G > cfg['white']) & (B > cfg['white'])) | ((R > 140) & (G < 100) & (B < 100) if cfg['red'] else False))
    m = Image.fromarray((briefs * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    m = np.asarray(m.filter(ImageFilter.MaxFilter(5))) > 0   # also swallows the dark piping and stripes
    m &= inb & (A > 100)
    # skin source pixels: orange-ish, not dark, not in the mask
    skin = (A > 200) & ~m & (R > 150) & (R < 238) & (R - B > 45) & (G > 90) & (G < 185)
    cur = a[..., :3].copy(); known = skin.copy()
    for _ in range(220):   # diffusion fill: masked pixels take the mean of known neighbours
        w = known.astype(float); acc = np.zeros_like(cur); cnt = np.zeros((H, W))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0: continue
                acc += np.roll(np.roll(cur * w[..., None], dy, 0), dx, 1); cnt += np.roll(np.roll(w, dy, 0), dx, 1)
        new = m & ~known & (cnt > 0)
        if not new.any(): break
        cur[new] = acc[new] / cnt[new][:, None]; known |= new
    fill = np.asarray(Image.fromarray(cur.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)   # smooth the patch so no banding shows
    out = a.copy(); out[m, :3] = fill[m]
    img = Image.fromarray(out.astype(np.uint8), 'RGBA').filter(ImageFilter.SMOOTH)
    img.putalpha(Image.fromarray(a[..., 3].astype(np.uint8)))
    cx, cy = cfg['c']; rx, ry = cfg['rx'], cfg['ry']
    d = ImageDraw.Draw(img)
    # pubic hair on the skin: a triangle on the lower belly, fine curved strokes, denser near the base
    bodyA = a[..., 3]
    mcy, mry = cy - 14, ry + 14   # the mosaic grows upward so the hair is only felt through the block colours
    for _ in range(420):
        t = random.random() ** .55; y = cy - 72 + t * 50; half = 8 + t * 36; x = cx + random.gauss(0, half * .45)
        if ((x - cx) / rx) ** 2 + ((y - mcy) / mry) ** 2 > .8: continue
        if bodyA[int(min(max(y, 0), H - 1)), int(min(max(x, 0), W - 1))] < 200: continue
        L = random.uniform(3, 6); ang = random.uniform(.3, 2.8)
        d.line([(x, y), (x + L * np.cos(ang), y + L * np.sin(ang))], fill=(74, 46, 32, random.randint(60, 120)), width=1)
    # the shaft shape under the mosaic: hairy base, balls, shaft hanging down, head
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); s = ImageDraw.Draw(sh)
    s.ellipse([cx - 40, cy - 54, cx + 40, cy - 14], fill=(118, 80, 58, 255))                                 # hairy base (mean colour of skin and hair)
    for _ in range(500):
        x = cx + random.gauss(0, 15); y = cy - 34 + random.gauss(0, 9); L = random.uniform(3, 6); ang = random.uniform(0, 6.28)
        s.line([(x, y), (x + L * np.cos(ang), y + L * np.sin(ang))], fill=(52, 34, 26, 255), width=2)
    s.ellipse([cx - 30, cy - 8, cx - 2, cy + 22], fill=(186, 128, 98, 255)); s.ellipse([cx + 2, cy - 8, cx + 30, cy + 22], fill=(180, 122, 92, 255))   # balls
    s.rounded_rectangle([cx - 11, cy - 22, cx + 11, cy + 38], radius=10, fill=(214, 152, 118, 255))     # shaft
    s.ellipse([cx - 12, cy + 26, cx + 12, cy + 48], fill=(196, 112, 100, 255))                          # head
    clip = Image.new('L', img.size, 0); ImageDraw.Draw(clip).ellipse([cx - rx + 6, mcy - mry + 6, cx + rx - 6, mcy + mry - 6], fill=255)   # nothing drawn may leave the mosaic
    sh.putalpha(Image.fromarray(np.minimum(np.asarray(sh.getchannel('A')), np.asarray(clip))))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(1.1)))
    # stepped-ellipse mosaic: each block is the mean colour of the body under it
    ar = np.asarray(img).astype(float); res = ar.copy(); gx0 = cx - (rx // cell + 1) * cell
    for gy in range(mcy - mry - cell, mcy + mry + cell, cell):
        for gx in range(gx0, cx + rx + cell, cell):
            mx, my = gx + cell / 2, gy + cell / 2
            if ((mx - cx) / rx) ** 2 + ((my - mcy) / mry) ** 2 > 1: continue
            sl = (slice(gy, gy + cell), slice(gx, gx + cell)); al = bodyA[sl] > 100
            if al.mean() < .5 and ((sh.getchannel('A').crop((gx, gy, gx + cell, gy + cell))).getbbox() is None): continue
            use = al if al.sum() > 4 else np.ones_like(al)
            res[sl][..., :3] = ar[sl][..., :3][use].mean(0); res[sl][..., 3] = 255
    img = Image.fromarray(res.astype(np.uint8), 'RGBA')
    if BAR:
        d = ImageDraw.Draw(img); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 10)
        bw, bh = 56, 15; bx, by = cx - bw // 2, cy + 37 - bh // 2   # small, on the head
        d.rectangle([bx, by, bx + bw, by + bh], fill=(8, 6, 6, 245)); d.text((cx, by + bh / 2 + 1), 'SECRET', font=f, fill=(236, 226, 200, 255), anchor='mm')
    img.save(f"web/art/pcard/{cfg.get('out', hid + '_C')}.webp", quality=90, method=6); print(hid, 'ok')
    bg = Image.new('RGBA', img.size, (40, 28, 30, 255)); bg.alpha_composite(img); bg.crop((cx - 150, cy - 130, cx + 150, cy + 150)).convert('RGB').resize((600, 560)).save(f'/tmp/claude-0/s/587747025641/scratchpad/{hid}_cens.jpg')


def run_dave(seed=7, mosaic=False):
    """Dave holds his hat over his crotch. (1) The white jock strap at his hip is replaced by the skin right under it, copied
    up column by column with a gradient correction so the top and bottom edges match (texture kept, no blurred smear).
    (2) The hat is left clean: the mosaic peeks out under the brim, in the gap between his thighs, as if he hangs below it."""
    random.seed(seed)
    im = Image.open('web/art/pcard/dave_Cplain.webp').convert('RGBA'); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    hm = Image.new('L', (W, H), 0); ImageDraw.Draw(hm).ellipse([206, 356, 391, 557], fill=255); hat = np.asarray(hm) > 0   # the hat, measured on the painting (a colour test also caught shaded skin)
    # --- 1. strap
    x0, y0, x1, y1 = 146, 382, 216, 424
    box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon([(148, 385), (222, 395), (219, 424), (149, 414)], fill=255)   # the band and its dark outlines, measured on the painting
    def rimx(y):   # the hat's left rim on row y: the first run of 3 dark-brown pixels (a 1-2 px grey strap outline is not it)
        dk = (R[y, 190:250] < 135) & (A[y, 190:250] > 200)
        for k in range(len(dk) - 2):
            if dk[k] and dk[k + 1] and dk[k + 2]: return 190 + k
        return 250
    RIM = np.array([rimx(y) if 360 < y < 480 else 250 for y in range(H)])
    m = (np.asarray(pm) > 0) & (np.arange(W)[None, :] < RIM[:, None])
    out = a.copy(); cols = [x for x in range(x0, x1) if m[:, x].any()]
    def edge(y):   # the left outline of his body on row y
        r = np.nonzero(A[y, 100:260] > 128)[0]; return 100 + r[0] if len(r) else 0
    def srcx(x, y):   # where to copy from on row y: inside the body, and never from the hat rim
        return min(max(x, edge(y) + 2), RIM[y] - 8)   # keep clear of the rim's light and dark outline
    dT, dB, spans = {}, {}, {}
    for x in cols:
        ys = np.nonzero(m[:, x])[0]; t, b = ys.min(), ys.max(); off = (b - t + 1) + 3; spans[x] = (t, b, off)
        def diff(y): sy = min(H - 1, y + off); return a[y, x, :3] - a[sy, srcx(x, sy), :3] if a[y, x, 3] > 200 and R[y, x] > 185 and R[y, x] - B[y, x] > 55 and x < RIM[y] - 3 else None   # only skin may set the colour
        dT[x], dB[x] = diff(t - 1), diff(b + 1)
    xs = np.array(cols)
    def smooth(d):   # spread the edge corrections sideways so columns do not stripe
        v = np.array([d[x] if d[x] is not None else [np.nan] * 3 for x in cols])
        for c in range(3):
            col = v[:, c]; ok = ~np.isnan(col)
            col[~ok] = np.interp(xs[~ok], xs[ok], col[ok]) if ok.any() else 0; v[:, c] = col
        k = np.exp(-np.arange(-6, 7) ** 2 / 18); k /= k.sum()
        return np.stack([np.convolve(np.pad(v[:, c], 6, mode='edge'), k, 'valid') for c in range(3)], 1)
    sT, sB = smooth(dT), smooth(dB); eT, eB = edge(y0), edge(y1)
    for i, x in enumerate(cols):
        t, b, off = spans[x]
        for y in range(t, b + 1):
            if not m[y, x]: continue
            f = (y - t + 1) / (b - t + 2); sy = min(H - 1, y + off); src = a[sy, srcx(x, sy)]
            out[y, x, :3] = np.clip(src[:3] + sT[i] * (1 - f) + sB[i] * f, 0, 255)
            e = eT + (eB - eT) * (y - y0) / (y1 - y0)   # his outline runs straight from above the band to below it
            out[y, x, 3] = 255 * min(1, max(0, x - e + .5))
    # feather: a 1 px soft edge between the patch and the original
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
    out = a * (1 - soft) + out * soft
    img = Image.fromarray(out.astype(np.uint8), 'RGBA')
    if not mosaic: img.save('web/art/pcard/dave_C.webp', quality=90, method=6); print('dave ok (strap only)'); return
    # --- 2. the mosaic hanging below the brim (off: the user wants none, the hat hides everything)
    cx, cy, rx, ry, cell = 277, 580, 33, 42, 9
    hatA = hat.copy()
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); s = ImageDraw.Draw(sh)
    s.ellipse([cx - 27, cy - 30, cx - 1, cy + 2], fill=(178, 120, 92, 255)); s.ellipse([cx + 1, cy - 28, cx + 27, cy + 4], fill=(170, 112, 86, 255))   # balls under the brim
    for _ in range(160):
        x = cx + random.gauss(0, 12); y = cy - 22 + random.gauss(0, 5); L = random.uniform(3, 6); ang = random.uniform(.8, 2.4)
        s.line([(x, y), (x + L * np.cos(ang), y + L * np.sin(ang))], fill=(70, 46, 34, 255), width=2)
    s.rounded_rectangle([cx - 11, cy - 30, cx + 11, cy + 30], radius=10, fill=(214, 150, 116, 255))   # shaft
    s.ellipse([cx - 12, cy + 20, cx + 12, cy + 42], fill=(198, 114, 100, 255))                         # head
    clip = Image.new('L', img.size, 0); ImageDraw.Draw(clip).ellipse([cx - rx + 3, cy - ry + 3, cx + rx - 3, cy + ry - 3], fill=255)
    al = np.minimum(np.asarray(sh.getchannel('A')), np.asarray(clip)); al[hatA] = 0; sh.putalpha(Image.fromarray(al))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(1)))
    ar = np.asarray(img).astype(float); res = ar.copy(); shA = np.asarray(sh.getchannel('A'))
    for gy in range(cy - ry - cell, cy + ry + cell, cell):
        for gx in range(cx - rx - cell, cx + rx + cell, cell):
            if ((gx + cell / 2 - cx) / rx) ** 2 + ((gy + cell / 2 - cy) / ry) ** 2 > 1: continue
            sl = (slice(gy, gy + cell), slice(gx, gx + cell))
            if hatA[sl].mean() > .25: continue                      # never over the hat
            body = (ar[sl][..., 3] > 100) & ~hatA[sl]
            if body.mean() < .5 and shA[sl].max() < 100: continue   # empty air stays empty
            res[sl][..., :3] = ar[sl][..., :3][body].mean(0) if body.sum() > 4 else ar[sl][..., :3].mean((0, 1))
            res[sl][..., 3] = np.where(hatA[sl], res[sl][..., 3], 255)
    # the hat keeps its own pixels even where a block touched its edge
    res[hatA] = ar[hatA]
    img = Image.fromarray(res.astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 13)
    bw, bh = 74, 20; bx, by = cx - bw // 2, 566 - bh // 2   # half on the brim, so the blocks below it show
    d.rectangle([bx, by, bx + bw, by + bh], fill=(8, 6, 6, 245)); d.text((cx, by + bh / 2 + 1), 'SECRET', font=f, fill=(236, 226, 200, 255), anchor='mm')
    img.save('web/art/pcard/dave_C.webp', quality=90, method=6); print('dave ok')


if __name__ == '__main__': run_dave() if sys.argv[1] == 'dave' else run(sys.argv[1])
