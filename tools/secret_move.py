"""Move the SECRET bar of an already censored painting onto the head of the mosaic, small (user 2026-12-08).
The old bar is found as a near-black box in `old` (x0,y0,x1,y1, measured), filled back in column by column:
columns over the mosaic extend the block above/below (top half from above, bottom half from below, so blocks stay blocks),
other columns mirror the texture just outside the bar. Then a small bar is drawn at `head` (centre) with `font` px text.
The first run keeps the bar-less picture as <id>_nobar.webp (not committed) so the bar can be moved again.
usage: python3 tools/secret_move.py ben_s6 [...]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = 'web/art/paint/'
CFG = {   # old bar box, head centre of the new bar, font px
  'ben_s6':   dict(old=(179, 421, 254, 440), head=(205, 442), font=7),
  'ben_s7':   dict(old=(178, 460, 249, 478), head=(220, 484), font=7),
  'ben_s8':   dict(old=(143, 408, 212, 426), head=(187, 440), font=7),
  'tiger_s8': dict(old=(163, 384, 232, 402), head=(178, 442), font=8),
  'ming_7':   dict(old=(464, 668, 630, 713), head=(548, 668), font=13, pad=5),
  'ming_8':   dict(old=(715, 650, 880, 694), head=(790, 770), font=13, pad=5),
}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


def unbar(a, box, pad=2):
    x0, y0, x1, y1 = box; x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    h = y1 - y0; mid = y0 + h // 2; out = a.copy().astype(float); af = a.astype(float)
    flat = np.array([np.abs(np.diff(af[y0 - 6:y0, x], axis=0)).max() < 14 and np.abs(np.diff(af[y1:y1 + 6, x], axis=0)).max() < 14 for x in range(x0, x1)])
    blk = np.zeros_like(flat)   # mosaic = the longest run of flat columns (stray flat skin columns would make stripes)
    best, run = (0, 0), 0
    for k, f in enumerate(flat):
        run = run + 1 if f else 0
        if run > best[1]: best = (k - run + 1, run)
    if best[1] >= 6: blk[best[0]:best[0] + best[1]] = True
    rng = np.random.default_rng(3)
    t = ((np.arange(y0, y1) - y0 + .5) / h)[:, None]
    for k, x in enumerate(range(x0, x1)):
        if blk[k]: out[y0:mid, x] = af[y0 - 1, x]; out[mid:y1, x] = af[y1, x]   # blocks stay blocks
        else:   # skin or cloth: blend the rows just outside, plus grain like the skin around
            up, dn = af[y0 - 3:y0, x].mean(0), af[y1:y1 + 3, x].mean(0)
            out[y0:y1, x] = up * (1 - t) + dn * t
    g = rng.normal(0, 2.2, (h, x1 - x0, 1)) * (~blk)[None, :, None]
    out[y0:y1, x0:x1] += g
    return np.clip(out, 0, 255).astype(np.uint8)


def run(pid):
    c = CFG[pid]; keep = f'{D}{pid}_nobar.webp'
    if os.path.exists(keep): a = np.asarray(Image.open(keep).convert('RGB')).copy()
    else:
        a = unbar(np.asarray(Image.open(D + pid + '.webp').convert('RGB')).copy(), c['old'], c.get('pad', 2))
        Image.fromarray(a).save(keep, lossless=True)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, c['font'])
    hx, hy = c['head']; bw, bh = round(c['font'] * 5.6), round(c['font'] * 1.5)
    d.rectangle([hx - bw / 2, hy - bh / 2, hx + bw / 2, hy + bh / 2], fill=(10, 8, 8))
    d.text((hx, hy + 1), 'SECRET', font=f, fill=(236, 226, 200), anchor='mm')
    im.save(D + pid + '.webp', quality=92, method=6); print(pid, 'ok')


if __name__ == '__main__':
    for p in sys.argv[1:] or CFG: run(p)
