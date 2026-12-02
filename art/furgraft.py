"""Carry a sprite's body hair from one stage to a barer one: python3 furgraft.py src.png dst.png out.png x0 y0 x1 y1"""
import colorsys, sys
from PIL import Image
src, dst, out = sys.argv[1:4]; X0, Y0, X1, Y1 = map(int, sys.argv[4:8])
a = Image.open(src).convert('RGBA'); b = Image.open(dst).convert('RGBA')
ap = a.load(); bp = b.load(); o = b.copy().load()
def skin(c):
    r, g, bl, al = c
    if al < 200: return False
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, bl/255)
    return 0 < h < .13 and .1 < s < .8 and v > .25
n = 0
for y in range(Y0, Y1):
    for x in range(X0, X1):
        c = ap[x, y]
        if not skin(c) or not skin(o[x, y]): continue
        ring = [ap[x+dx, y+dy] for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)
                if 0 <= x+dx < a.size[0] and 0 <= y+dy < a.size[1] and skin(ap[x+dx, y+dy])]
        if len(ring) < 8: continue
        loc = sorted(sum(p[:3]) for p in ring)[int(len(ring)*.72)]        # the lit skin around it
        f = sum(c[:3]) / max(1, loc)
        if f < .93:                                                        # this pixel is a hair, not skin
            bp[x, y] = tuple(max(0, min(255, int(v*max(f, .62)))) for v in o[x, y][:3]) + (o[x, y][3],)
            n += 1
b.save(out); print('hair pixels', n)
