"""Match a sprite's skin colours to a reference sprite: python3 skinmatch.py ref.png src.png out.png"""
import colorsys, sys
from PIL import Image
ref, src, out = sys.argv[1:4]

BOX = tuple(map(int, sys.argv[4].split(','))) if len(sys.argv) > 4 else None
def skin(px, w, h):
    acc = []
    x0, y0, x1, y1 = BOX if BOX else (0, 0, w, h)
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a < 200: continue
            hh, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
            if .02 < hh < .12 and .15 < s < .75 and v > .25: acc.append((hh, s, v))
    return acc
def stats(a):
    n = len(a); return tuple(sum(t[i] for t in a)/n for i in range(3))
A = Image.open(ref).convert('RGBA'); B = Image.open(src).convert('RGBA')
sa, sb = stats(skin(A.load(), *A.size)), stats(skin(B.load(), *B.size))
dh, fs, fv = sa[0]-sb[0], sa[1]/sb[1], sa[2]/sb[2]
px = B.load()
for y in range(B.size[1]):
    for x in range(B.size[0]):
        r, g, b, a = px[x, y]
        if a < 10: continue
        hh, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
        if not (.0 < hh < .14 and s > .1): continue          # leave whites, blacks, hair reds alone
        hh = max(0, min(1, hh+dh)); s = max(0, min(1, s*fs)); v = max(0, min(1, v*fv))
        r2, g2, b2 = colorsys.hsv_to_rgb(hh, s, v)
        px[x, y] = (int(r2*255), int(g2*255), int(b2*255), a)
B.save(out); print('dh %.4f fs %.3f fv %.3f' % (dh, fs, fv))
