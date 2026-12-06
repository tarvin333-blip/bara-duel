"""Replace the round 'ball' bulge on Tiger's shorts (sprites A, A1) with a softer, longer, natural one.
usage: python3 tiger_bulge_fix.py <web/art dir> [--write]   (not idempotent: run once on the committed art)"""
import sys, math, numpy as np
from PIL import Image
D = sys.argv[1]; WRITE = '--write' in sys.argv
CX, CY, RX, RY = {'tiger_A': (54, 94, 6.5, 7), 'tiger_A1': (53, 94, 6.5, 7)}['tiger_A'], None, None, None
SPEC = {'tiger_A': (54.5, 94, 6.8, 7.2), 'tiger_A1': (53.5, 94, 6.8, 7.2)}
def fix(name):
    cx, cy, rx, ry = SPEC[name]
    a = np.array(Image.open(f'{D}/{name}.png').convert('RGBA')).astype(float); o = a.copy()
    for y in range(int(cy - ry * 1.4), int(cy + ry * 1.4) + 1):
        # fabric colour on this row from just outside the patch, left and right
        L = o[y, int(cx - rx - 3)]; R = o[y, int(cx + rx + 3)]
        for x in range(int(cx - rx * 1.4), int(cx + rx * 1.4) + 1):
            if o[y, x, 3] == 0: continue
            r = math.hypot((x - cx) / rx, (y - cy) / ry)
            if r >= 1.15: continue
            t = (x - (cx - rx - 3)) / (2 * rx + 6); base = L[:3] * (1 - t) + R[:3] * t
            w = 1 if r < .85 else (1.15 - r) / .3
            a[y, x, :3] = base * w + o[y, x, :3] * (1 - w)
    # a soft, slightly elongated swell: light on its upper-left, a gentle crease under it
    bx, by, brx, bry = cx, cy + 1.5, 3.6, 5.2
    for y in range(int(by - bry * 1.6), int(by + bry * 1.6) + 1):
        for x in range(int(bx - brx * 1.6), int(bx + brx * 1.6) + 1):
            if a[y, x, 3] == 0: continue
            dx, dy = (x - bx) / brx, (y - by) / bry; r = math.hypot(dx, dy)
            if r < 1:
                nz = math.sqrt(1 - r * r); l = -dx * .4 - dy * .35 + nz * .6
                f = 1 + .07 * (l - .45)
            elif r < 1.5 and dy > 0: f = 1 - .07 * (1.5 - r) / .5
            else: continue
            a[y, x, :3] *= f
    out = np.clip(a, 0, 255).astype(np.uint8)
    if WRITE: Image.fromarray(out).save(f'{D}/{name}.png')
    return out
def diff(top, under):
    d = np.abs(top[:, :, :3].astype(int) - under[:, :, :3].astype(int)).sum(2)
    m = (top[:, :, 3] > 0) & ((d > 60) | (under[:, :, 3] == 0)); o = top.copy(); o[~m, 3] = 0; return o
A, A1 = fix('tiger_A'), fix('tiger_A1'); B = np.array(Image.open(f'{D}/tiger_B.png').convert('RGBA'))
if WRITE:
    Image.fromarray(diff(A, A1)).save(f'{D}/tiger_c1.png'); Image.fromarray(diff(A1, B)).save(f'{D}/tiger_c0.png')
else:
    S = '/tmp/claude-0/-home-user-bara-duel/3b437d66-072a-5411-8a83-6fa467a98f45/scratchpad/tfix.png'
    W = Image.new('RGBA', (2 * 560 + 30, 480 + 20), (36, 28, 34, 255))
    for i, im in enumerate([A, A1]):
        c = Image.fromarray(im).crop((20, 75, 90, 135)).resize((560, 480), Image.NEAREST); W.paste(c, (10 + i * 570, 10), c)
    W.save(S)
