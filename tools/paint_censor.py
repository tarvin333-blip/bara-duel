"""Mosaic + SECRET on a painted scene whose bare crotch came out flat (no organ).
Each image gets its own organ: base point, direction (0 = hanging down, 180 = standing up against the belly), length and girth
are set per image and scaled to the man's size in that picture, so no two pictures carry the same pasted patch.
The organ (hairy base, balls, shaft, head) is drawn first, then covered by a fine stepped mosaic that follows the shaft,
then the SECRET bar.  usage: python3 tools/paint_censor.py ben_s5   (reads <id>_plain.webp, writes <id>.webp in web/art/paint)"""
import sys, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
CFG = {
  # ben_s5: open fly, waist ~200 px wide in a 264 px picture: big man, standing up out of the fly along the belly
  'ben_s5': dict(base=(207, 426), ang=172, L=72, g=20, cell=6, pad=8, bar=0.5, font=12, balls=False)   # balls stay inside the jeans,
}
def run(nm, seed=5):
    c = CFG[nm]; random.seed(seed)
    img = Image.open(f'web/art/paint/{nm}_plain.webp').convert('RGBA'); W, H = img.size
    bx, by = c['base']; a = math.radians(c['ang']); ux, uy = math.sin(a), math.cos(a)   # unit vector from base to tip (0 deg = down)
    L, g = c['L'], c['g']; tx, ty = bx + ux * L, by + uy * L; px, py = -uy, ux                  # p = across the shaft
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); s = ImageDraw.Draw(sh)
    s.ellipse([bx - g * 1.2, by - g * .7, bx + g * 1.2, by + g * .7], fill=(96, 64, 46, 255))           # hairy base
    for _ in range(int(g * 14)):
        x = bx + random.gauss(0, g * .55); y = by + random.gauss(0, g * .35); l = random.uniform(2, 5); t = random.uniform(0, 6.28)
        s.line([(x, y), (x + l * math.cos(t), y + l * math.sin(t))], fill=(46, 30, 22, 255), width=1)
    for k in ((-1, 1) if c.get('balls', True) else ()):   # balls, sitting low at the base
        cx_, cy_ = bx + px * k * g * .45 - ux * g * .5, by + py * k * g * .45 - uy * g * .5 + g * .3
        s.ellipse([cx_ - g * .55, cy_ - g * .6, cx_ + g * .55, cy_ + g * .6], fill=(178 - 6 * k, 118 - 4 * k, 90, 255))
    # shaft: a tapered polygon, slightly thicker in the middle, with a ridge of shade on one side
    pts = []
    for side in (1, -1):
        for i in range(11):
            f = i / 10 if side == 1 else 1 - i / 10; w = g / 2 * (1 + .12 * math.sin(f * math.pi)) * (1 - .1 * f)
            pts.append((bx + ux * L * f + px * w * side, by + uy * L * f + py * w * side))
    s.polygon(pts, fill=(212, 148, 114, 255))
    s.line([(bx + px * g * .3, by + py * g * .3), (tx - ux * g * .5 + px * g * .3, ty - uy * g * .5 + py * g * .3)], fill=(176, 110, 86, 255), width=max(2, g // 5))
    hx, hy = tx - ux * g * .35, ty - uy * g * .35
    s.ellipse([hx - g * .62, hy - g * .62, hx + g * .62, hy + g * .62], fill=(196, 110, 98, 255))           # head
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(.7)))
    # mosaic: an ellipse along the shaft (from below the balls to past the head), fine square cells
    lo = g if c.get('balls', True) else 0; mx, my = bx + ux * (L - lo) / 2, by + uy * (L - lo) / 2; A = (L + lo) / 2 + c['pad']; Bw = g * 1.25 + c['pad']; cell = c['cell']
    ar = np.asarray(img).astype(float); res = ar.copy(); r = int(A + cell)
    for gy in range(int(my) - r, int(my) + r, cell):
        for gx in range(int(mx) - r, int(mx) + r, cell):
            dx, dy = gx + cell / 2 - mx, gy + cell / 2 - my; al, ac = dx * ux + dy * uy, dx * px + dy * py
            if (al / A) ** 2 + (ac / Bw) ** 2 > 1: continue
            sl = (slice(gy, gy + cell), slice(gx, gx + cell)); res[sl][..., :3] = ar[sl][..., :3].mean((0, 1))
    img = Image.fromarray(res.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(img)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', c['font'])
    cx_, cy_ = bx + ux * L * c['bar'], by + uy * L * c['bar']; bw, bh = int(c['font'] * 5.6), int(c['font'] * 1.4)
    d.rectangle([cx_ - bw / 2, cy_ - bh / 2, cx_ + bw / 2, cy_ + bh / 2], fill=(10, 8, 8, 240)); d.text((cx_, cy_ + 1), 'SECRET', font=f, fill=(236, 226, 200, 255), anchor='mm')
    img.convert('RGB').save(f'web/art/paint/{nm}.webp', quality=92, method=6); print(nm, 'ok')
if __name__ == '__main__': run(sys.argv[1])
