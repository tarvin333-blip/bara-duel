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
    d = ImageDraw.Draw(img); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 15)
    bw, bh = 82, 22; bx, by = cx - bw // 2, cy + 4 - bh // 2
    d.rectangle([bx, by, bx + bw, by + bh], fill=(8, 6, 6, 245)); d.text((cx, by + bh / 2 + 1), 'SECRET', font=f, fill=(236, 226, 200, 255), anchor='mm')
    img.save(f"web/art/pcard/{cfg.get('out', hid + '_C')}.webp", quality=90, method=6); print(hid, 'ok')
    bg = Image.new('RGBA', img.size, (40, 28, 30, 255)); bg.alpha_composite(img); bg.crop((cx - 150, cy - 130, cx + 150, cy + 150)).convert('RGB').resize((600, 560)).save(f'/tmp/claude-0/s/587747025641/scratchpad/{hid}_cens.jpg')
if __name__ == '__main__': run(sys.argv[1])
