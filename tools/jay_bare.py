"""Jay stage C from the user's clean briefs image art/src/jay/B3.webp (Gemini: the same picture in plain cream briefs,
made so the briefs are easy to paint out).
1. the briefs (a measured polygon, below the belt) are filled by diffusion from the skin around them: the thighs and
   the belly carry their colour and light in, which matches the smooth skin gradients of the cel painting;
2. a hard cel shadow under the belt, and the two groin creases drawn as thin tapering outlines where the leg
   openings of the briefs ran (that is where the creases of a bare body are);
3. the bowstring that crossed the briefs is drawn again;
4. the hanging organ + pubic hair block, mosaicked (paint_censor.organ_mosaic).
usage: python3 tools/jay_bare.py  -> art/src/jay/C.webp, web/art/pcard/jay_C.webp, scratchpad zoom"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, 'tools'); from paint_censor import organ_mosaic

SRC, OUT = 'art/src/jay/B3.webp', 'art/src/jay/C.webp'
BRIEFS = [(308, 598), (360, 599), (420, 600), (480, 599), (548, 597), (556, 613), (520, 626), (490, 643), (465, 666), (445, 691), (426, 709), (410, 713),
          (391, 708), (371, 687), (354, 662), (329, 642), (299, 622)]
BELT = [(294, 593), (360, 596), (420, 597), (480, 596), (558, 593)]          # bottom edge of the belt
CREASE_L = [(318, 634), (340, 648), (360, 666), (378, 688), (398, 707)]       # groin creases (along the old leg openings)
CREASE_R = [(512, 630), (488, 646), (466, 668), (448, 690), (428, 709)]
STRING = ((473, 560), (537, 680))
ORGAN = dict(base=(411, 634), ang=0, L=104, g=42, bend=.03, cell=26, balls=True, bo=.62, light=-1,
             htint=[.95, .74, .74], hair_up=(44, 22, -24))
CROP = (141, 13, 744, 1144)   # the same crop as jay_A/A1/A2/B

def line_taper(img, pts, col, w0=2.4):
    """a cel outline that thins out at both ends"""
    d = ImageDraw.Draw(img); n = len(pts) - 1
    for i in range(n):
        t = (i + .5) / n; w = max(1, round(w0 * (1 - abs(t - .5) * 1.4)))
        a = int(255 * (1 - abs(t - .5) * 1.1))
        d.line([pts[i], pts[i + 1]], fill=col + (a,), width=w)

def main():
    im = Image.open(SRC).convert('RGBA'); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(BRIEFS, fill=255)
    inner = np.asarray(Image.fromarray(A.astype(np.uint8)).filter(ImageFilter.MinFilter(7))) > 200   # keep the body's own outline (3 px)
    m = (np.asarray(pm.filter(ImageFilter.MaxFilter(3))) > 0) & inner
    skin = (A > 200) & ~m & (R > 150) & (R - B > 60) & (G > 100)
    # the fill also runs a few px into the belt in a scratch copy, so smoothing never pulls the belt's dark edge in
    belt_zone = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 0
    belt_zone &= ~m & ~skin
    cur = a[..., :3].copy(); known = skin.copy(); todo = m | belt_zone
    for _ in range(400):
        w = known.astype(float); acc = np.zeros_like(cur); cnt = np.zeros((H, W))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0: continue
                acc += np.roll(np.roll(cur * w[..., None], dy, 0), dx, 1); cnt += np.roll(np.roll(w, dy, 0), dx, 1)
        new = todo & ~known & (cnt > 0)
        if not new.any(): break
        cur[new] = acc[new] / cnt[new][:, None]; known |= new
    # relax the filled area a few times (Laplace smoothing inside the mask only) so no fronts of the fill show
    for _ in range(120):
        sm = (np.roll(cur, 1, 0) + np.roll(cur, -1, 0) + np.roll(cur, 1, 1) + np.roll(cur, -1, 1)) / 4
        cur[todo] = sm[todo]
    out = a.copy(); out[m, :3] = cur[m]; out[m, 3] = 255
    # hard cel shadow under the belt (2 px soft edge)
    yy, xx = np.mgrid[0:H, 0:W]
    by = np.interp(xx, [p[0] for p in BELT], [p[1] for p in BELT])
    dist = yy - by
    sh = m & (dist >= 0) & (dist < 10)
    f = np.where(dist < 8, .8, .8 + (dist - 7) * .07)
    tint = np.array([.88, .76, .72])   # warm cel shadow, not grey
    out[sh, :3] *= (1 - (1 - f[sh])[:, None] * (1 - tint) / .2)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
    # groin creases: a soft shaded fold (multiply) with a short thin cel line in its lower half
    sh2 = Image.new('L', (W, H), 0); d2 = ImageDraw.Draw(sh2)
    for c in (CREASE_L, CREASE_R): d2.line(c, fill=255, width=7)
    sh2 = np.asarray(sh2.filter(ImageFilter.GaussianBlur(3.5))).astype(float) / 255 * m
    ar0 = np.asarray(img).astype(float); ar0[..., :3] *= (1 - .2 * sh2)[..., None]
    img = Image.fromarray(np.clip(ar0, 0, 255).astype(np.uint8), 'RGBA')
    ol = (126, 72, 52)
    line_taper(img, CREASE_L[2:], ol, 2); line_taper(img, CREASE_R[2:], ol, 2)
    # cel shadow shapes: a hard-edged darker band on the inner side of each crease (as the thighs' own shadows are drawn)
    cs = Image.new('L', (W, H), 0); dc = ImageDraw.Draw(cs)
    for c, sgn in ((CREASE_L, 1), (CREASE_R, -1)):
        inner = [(x + sgn * 9, y - 4) for x, y in c[::-1]]
        dc.polygon(list(c) + inner, fill=255)
    cs = np.asarray(cs.filter(ImageFilter.GaussianBlur(.8))).astype(float) / 255 * m
    ar1 = np.asarray(img).astype(float); ar1[..., :3] *= (1 - cs[..., None] * (1 - np.array([.86, .76, .74])))
    img = Image.fromarray(np.clip(ar1, 0, 255).astype(np.uint8), 'RGBA')
    sc = tuple(int(v) for v in a[560, 473, :3])
    ImageDraw.Draw(img).line(list(STRING), fill=sc + (255,), width=2)
    ar = np.asarray(img).astype(float)
    rgb = organ_mosaic(ar[..., :3].copy(), ORGAN)
    res = np.dstack([rgb, ar[..., 3]]); res[..., 3] = np.maximum(res[..., 3], (np.abs(rgb - ar[..., :3]).sum(2) > 3) * 255)
    outim = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGBA'); outim.save(OUT, quality=92)
    c = outim.crop(CROP); c.resize((560, round(c.height * 560 / c.width)), Image.LANCZOS).save('web/art/pcard/jay_C.webp', quality=90, method=6)
    z = Image.new('RGBA', (W, H), (40, 36, 44, 255)); z.alpha_composite(outim)
    z.crop((250, 520, 610, 800)).resize((720, 560)).convert('RGB').save('/tmp/claude-0/s/587747025641/scratchpad/jayC.jpg')
    print('ok')

if __name__ == '__main__': main()
