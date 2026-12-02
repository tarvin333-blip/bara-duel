"""Shade a rounded bulge into every sprite's crotch, using the jiggle regions as the anchor.
   python3 bulge_all.py [--write] [id ...]"""
import json, math, os, re, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', 'web', 'art')
src = open(os.path.join(HERE, '..', 'web', 'depths', 'regions.js')).read()
REG = json.loads(re.search(r'const REG = (\{.*?\});', src, re.S).group(1))
for m in re.finditer(r'REG\.(\w+) = \{ (.*?) \};', src):          # the hand-added painted-sheet entries
    body = '{' + re.sub(r'(\w+):', r'"\1":', m.group(2)) + '}'
    REG[m.group(1)] = json.loads(body)
WRITE = '--write' in sys.argv
# the crotch anchor on these sits on something else in the sprite (a weapon, a hat, a prop, thin air)
SKIP = {'arthur','bao','buck','dave','dracula','hiro','jompon','kan','kenta','magnus','marin',
        'oat','phupha','rocco','sak','ursa','vito','wade','tiger','dan','q','wneedle'}
# a few anchors sit slightly off the groin: nudge (dx, dy) in sprite pixels
OFFS = {'ben': (2, 3), 'ek': (-2, 9), 'singh': (8, -2), 'jompon': (0, 7), 'wsumo': (3, 4), 'champ': (0, 2), 'ton': (0, 3)}
ids = [a for a in sys.argv[1:] if not a.startswith('--')] or sorted(REG)
def shade(im, cx, cy, rx, ry, k=.66):
    px = im.load(); o = im.copy().load(); w, h = im.size
    inside = total = 0; lum = []
    for y in range(max(0, int(cy-ry)), min(h, int(cy+ry)+1)):
        for x in range(max(0, int(cx-rx)), min(w, int(cx+rx)+1)):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                total += 1
                if o[x, y][3] > 200: inside += 1; lum.append(max(o[x, y][:3]))
    if not total or inside / total < .8: return False            # the region isn't solid body: leave it alone
    k *= 1.75 if sum(lum)/len(lum) < 90 else 1.3 if sum(lum)/len(lum) < 140 else 1   # dark cloth needs a harder light
    def mul(c, f): return tuple(max(0, min(255, int(v*f))) for v in c[:3]) + (c[3],)
    for y in range(max(0, int(cy-ry*1.6)), min(h, int(cy+ry*1.6)+1)):
        for x in range(max(0, int(cx-rx*1.6)), min(w, int(cx+rx*1.6)+1)):
            if o[x, y][3] < 200: continue
            dy = (y-cy)/ry; dx = (x-cx)/(rx*(1+.22*dy)); r = math.hypot(dx, dy)
            if r < 1:
                nz = math.sqrt(1-r*r)
                light = -dx*.55 - dy*.65 + nz*.5
                px[x, y] = mul(o[x, y], 1 + k*light*(.55 if light > 0 else 1.2))
            elif r < 1.45 and dy > -.2:
                px[x, y] = mul(o[x, y], 1 - k*.9*(1.45-r)/.45*(.4+.6*max(0, dy)))
    return True
done = skip = 0
for cid in ids:
    reg = REG.get(cid) or {}
    c = reg.get('crotch')
    if not c or cid in SKIP: skip += 1; continue
    cx, cy, rx, ry = c
    for st in ('A', 'A1', 'B'):
        f = os.path.join(ART, f'{cid}_{st}.png')
        if not os.path.exists(f): continue
        im = Image.open(f).convert('RGBA')
        ox, oy = OFFS.get(cid, (0, 0))
        if shade(im, cx + ox, cy + oy + ry*.15, rx*.42, ry*.85):
            done += 1
            if WRITE: im.save(f)
            else: im.save(os.path.join('/tmp/claude-0/bulge_preview', f'{cid}_{st}.png'))
        else: skip += 1
print(f'shaded {done}, skipped {skip}, write={WRITE}')
