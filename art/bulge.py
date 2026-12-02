from PIL import Image
import math, sys
src, out, cx, cy, rx, ry, k = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:8])
im = Image.open(src).convert('RGBA'); px = im.load(); o = im.copy().load()
def mul(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (c[3],)
for y in range(int(cy-ry*1.6), int(cy+ry*1.6)+1):
  for x in range(int(cx-rx*1.6), int(cx+rx*1.6)+1):
    if o[x,y][3] == 0: continue
    dy = (y-cy)/ry; dx = (x-cx)/(rx*(1+.22*dy)); r = math.hypot(dx, dy)
    if r < 1:
      nz = math.sqrt(1 - r*r); nx, ny = dx, dy          # sphere normal
      light = (-nx*.55 - ny*.65 + nz*.5)                # lit from upper-left-front
      f = 1 + k*light*(.55 if light > 0 else 1.2); c = mul(o[x,y], f)
      if light > .3: c = tuple(int(c[i]*.8 + (o[x,y][0]*f*.62)*.2) for i in range(3)) + (c[3],)
      px[x,y] = c
    elif r < 1.45 and dy > -.2:
      px[x,y] = mul(o[x,y], 1 - k*.9*(1.45 - r)/.45 * (.4 + .6*max(0, dy)))   # soft crease shadow below/around
# fabric pull: two faint strain lines from the hip toward the mound
for (x0,y0) in [(cx-rx*2.2, cy-ry*1.4), (cx+rx*2.0, cy-ry*1.5)]:
  for t in [i/20 for i in range(4, 15)]:
    x, y = int(round(x0 + (cx-x0)*t)), int(round(y0 + (cy-ry*.6-y0)*t))
    if o[x,y][3]: px[x,y] = mul(px[x,y], .8)
im.save(out)
