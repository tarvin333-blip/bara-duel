"""Stipple chest hair and a happy trail onto a bare sprite.
   python3 bodyhair.py in.png out.png cx cyTop cyBot navelX navelY [dens]"""
import colorsys, sys, random
from PIL import Image
inp, out = sys.argv[1:3]
CX, CY0, CY1, NX, NY = map(float, sys.argv[3:8])
DENS = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
im = Image.open(inp).convert('RGBA'); px = im.load(); W, H = im.size
def skin(c):
    r, g, b, a = c
    if a < 200: return False
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    return 0 < h < .14 and .12 < s < .78 and v > .3
def dark(x, y, f):
    c = px[x, y]
    if skin(c): px[x, y] = tuple(max(0, int(v*f)) for v in c[:3]) + (c[3],)
rnd = random.Random(11)
for y in range(int(CY0), int(CY1) + 1):
    t = (y - CY0) / max(1, CY1 - CY0)                       # 0 at the collarbone, 1 where the trail starts
    mid = CX + (NX - CX) * t                                 # the chest's midline leans with the 3/4 view
    half = 16 - 12 * t
    for x in range(int(mid - half) - 1, int(mid + half) + 2):
        if not (0 <= x < W and 0 <= y < H): continue
        d = abs(x - mid) / max(1, half)
        pr = (1 - d * d) * (.62 - .2 * t) * DENS
        if rnd.random() < pr: dark(x, y, .84 if rnd.random() < .55 else .9)
for y in range(int(CY1), int(NY) + 5):                       # the trail runs down past the navel
    t = (y - CY1) / max(1, NY - CY1)
    mid = CX + (NX - CX) * min(1, t * 1.1 + .9)
    w = 1.5 if y < NY else 1
    for x in range(int(mid - w) - 1, int(mid + w) + 2):
        if 0 <= x < W and 0 <= y < H and abs(x - mid) <= w and rnd.random() < .8: dark(x, y, .8)
im.save(out)
