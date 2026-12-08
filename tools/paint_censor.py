"""Mosaic + SECRET on a painted scene whose bare crotch came out flat (no organ). Draws a shaft shape with a hairy base,
covers it with a stepped-ellipse mosaic and the SECRET bar, in the style of ben_s6-8.
usage: python3 tools/paint_censor.py ben_s5   (reads web/art/paint/<id>_plain.webp, writes web/art/paint/<id>.webp)"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
CFG = {   # shaft base (bx, by), tip (tx, ty), mosaic centre/half sizes, cell, SECRET bar centre and size
  'ben_s5': dict(base=(205, 410), tip=(209, 456), c=(207, 430), rx=24, ry=32, cell=8, bar=(207, 432, 64, 16)),
}
def run(nm, seed=5):
    c = CFG[nm]; random.seed(seed)
    img = Image.open(f'web/art/paint/{nm}_plain.webp').convert('RGBA'); W, H = img.size
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); s = ImageDraw.Draw(sh)
    (bx, by), (tx, ty) = c['base'], c['tip']
    s.ellipse([bx - 15, by - 10, bx + 15, by + 10], fill=(96, 64, 46, 255))                                   # hairy base
    for _ in range(160):
        x = bx + random.gauss(0, 7); y = by + random.gauss(0, 5); L = random.uniform(2, 4); a = random.uniform(0, 6.28)
        s.line([(x, y), (x + L * np.cos(a), y + L * np.sin(a))], fill=(48, 30, 22, 255), width=1)
    s.ellipse([bx - 12, by + 2, bx + 1, by + 18], fill=(176, 118, 90, 255)); s.ellipse([bx - 1, by + 3, bx + 12, by + 19], fill=(170, 112, 86, 255))   # balls
    s.line([(bx, by + 2), (tx, ty - 6)], fill=(210, 148, 114, 255), width=11)                                # shaft
    s.ellipse([tx - 6, ty - 12, tx + 6, ty], fill=(194, 112, 98, 255))                                       # head
    cx, cy, rx, ry, cell = *c['c'], c['rx'], c['ry'], c['cell']
    clip = Image.new('L', img.size, 0); ImageDraw.Draw(clip).ellipse([cx - rx + 2, cy - ry + 2, cx + rx - 2, cy + ry - 2], fill=255)
    sh.putalpha(Image.fromarray(np.minimum(np.asarray(sh.getchannel('A')), np.asarray(clip))))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(.8)))
    ar = np.asarray(img).astype(float); res = ar.copy()
    for gy in range(cy - ry - cell, cy + ry + cell, cell):
        for gx in range(cx - rx - cell, cx + rx + cell, cell):
            if ((gx + cell / 2 - cx) / rx) ** 2 + ((gy + cell / 2 - cy) / ry) ** 2 > 1: continue
            sl = (slice(gy, gy + cell), slice(gx, gx + cell)); res[sl][..., :3] = ar[sl][..., :3].mean((0, 1))
    img = Image.fromarray(res.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(img)
    x, y, bw, bh = c['bar']; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 11)
    d.rectangle([x - bw // 2, y - bh // 2, x + bw // 2, y + bh // 2], fill=(10, 8, 8, 240)); d.text((x, y + 1), 'SECRET', font=f, fill=(236, 226, 200, 255), anchor='mm')
    img.convert('RGB').save(f'web/art/paint/{nm}.webp', quality=92, method=6); print(nm, 'ok')
if __name__ == '__main__': run(sys.argv[1])
