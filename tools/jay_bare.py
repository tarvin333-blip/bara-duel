"""Jay stage C: the torn loincloth of art/src/jay/B.webp is painted out in code (Gemini draws up to the loincloth),
the crotch and the inner thighs are carried on as skin, the gap between the thighs below the crotch turns transparent,
then the hanging organ is drawn and mosaicked (paint_censor.organ_mosaic).
usage: python3 tools/jay_bare.py   -> art/src/jay/C.webp + scratchpad zoom"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, 'tools'); from paint_censor import organ_mosaic

SRC, OUT = 'art/src/jay/B.webp', 'art/src/jay/C.webp'
BOX = (250, 596, 610, 820)            # where the loincloth may be (below the belt)
CROTCH = 742                          # first row of the gap between the thighs
# inner thigh edges below the crotch (x at CROTCH, x at the bottom of BOX), measured on the picture
LEFT, RIGHT = (400, 389), (416, 441)
BOW = [(550, 592), (572, 592), (568, 630), (560, 662), (554, 700), (550, 722), (528, 722), (530, 690), (537, 650), (546, 616)]   # lower bow limb, kept as drawn
STRING = ((451, 520), (540, 712))   # bowstring from above the belt to the lower bow tip
HIPL, HIPR = (285, 276, 262), (556, 572, 590)   # outer hip/thigh outline x at the belt, at y 650, at the bottom
ORGAN = dict(base=(408, 648), ang=0, L=124, g=40, bend=.03, cell=26, balls=True, bo=.62, light=-1,
             htint=[.95, .74, .74], hair_up=(38, 18, -18))

def main():
    im = Image.open(SRC).convert('RGBA'); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    x0, y0, x1, y1 = BOX; inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    skinlike = (R > 120) & (R - B > 35) & (R > G + 12)
    brown = (R - B > 40) & (G < 110) & (R < 175) & (R > G + 15)            # belt, bow and the dark outlines: kept
    grey = (np.minimum(np.minimum(R, G), B) > 130) & (np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B) < 30)   # bowstring
    # pixels the edit did not touch (bow, string, thighs) are the same as in A1: never cloth
    a1 = np.asarray(Image.open('art/src/jay/A1.webp').convert('RGBA')).astype(float)
    same = (np.abs(a1[..., :3] - a[..., :3]).sum(2) < 24) & (a1[..., 3] > 200)
    same &= ~((G >= R - 6) & (R < 170))   # green cloth that happens to sit where A1 had cloth is still cloth
    bp = Image.new('L', (W, H), 0); ImageDraw.Draw(bp).polygon(BOW, fill=255); same |= (np.asarray(bp) > 0) & ~((G >= R - 6) & (R < 170))
    green = inb & (A > 30) & ~skinlike & ~grey & ~same
    m = np.asarray(Image.fromarray((green * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0   # + its rim
    m &= inb & (A > 10) & ~grey & ~same
    # the gap: below the crotch, between the inner thigh edges (rounded apex)
    yy, xx = np.mgrid[0:H, 0:W]; t = np.clip((yy - CROTCH) / (y1 - CROTCH), 0, 1)
    lx = LEFT[0] + (LEFT[1] - LEFT[0]) * t; rx = RIGHT[0] + (RIGHT[1] - RIGHT[0]) * t
    apex = (yy >= CROTCH - 10) & (((xx - (LEFT[0] + RIGHT[0]) / 2) / ((RIGHT[0] - LEFT[0]) / 2 + 2)) ** 2 + ((yy - CROTCH) / 10.) ** 2 < 1)
    gap = inb & (((yy >= CROTCH) & (xx > lx) & (xx < rx)) | apex)
    # outside the hips: flaps of cloth hanging beside the body turn transparent
    hl = np.interp(yy, [y0, 650, y1], HIPL); hr = np.interp(yy, [y0, 650, y1], HIPR)
    outside = inb & ((xx < hl) | (xx > hr))
    skinfill = m & ~gap & ~outside
    # skin sources: warm lit pixels outside the cloth
    skin = (A > 200) & ~m & (R > 150) & (R - B > 45) & (G > 90)
    cur = a[..., :3].copy(); known = skin.copy()
    for _ in range(260):
        w = known.astype(float); acc = np.zeros_like(cur); cnt = np.zeros((H, W))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0: continue
                acc += np.roll(np.roll(cur * w[..., None], dy, 0), dx, 1); cnt += np.roll(np.roll(w, dy, 0), dx, 1)
        new = skinfill & ~known & (cnt > 0)
        if not new.any(): break
        cur[new] = acc[new] / cnt[new][:, None]; known |= new
    fill = np.asarray(Image.fromarray(cur.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float)
    out = a.copy(); out[skinfill, :3] = fill[skinfill]; out[skinfill, 3] = 255
    out[gap & m, 3] = 0
    out[outside & m, 3] = 0
    # the belt casts a soft shade on the skin under it
    for k in range(16):
        r = y0 + k; f = .78 + .22 * k / 15; sel = skinfill[r]; out[r, sel, :3] *= f
    out[gap & (yy >= CROTCH) & ~skinlike, 3] = 0   # loose dark scraps left in the gap
    img = Image.fromarray(out.astype(np.uint8), 'RGBA')
    # cel outlines along the inner thighs and the crotch apex, like the rest of the painting
    d = ImageDraw.Draw(img); ol = (78, 46, 34, 255)
    pts = [(LEFT[0] + (LEFT[1] - LEFT[0]) * k / 20, CROTCH + (y1 - CROTCH) * k / 20) for k in range(21)]
    d.line(pts, fill=ol, width=3)
    pts = [(RIGHT[0] + (RIGHT[1] - RIGHT[0]) * k / 20, CROTCH + (y1 - CROTCH) * k / 20) for k in range(21)]
    d.line(pts, fill=ol, width=3)
    d.arc([LEFT[0], CROTCH - 9, RIGHT[0], CROTCH + 9], 180, 360, fill=ol, width=3)
    for H3 in (HIPL, HIPR):   # outer hip outline where the cloth flaps were
        d.line([(H3[0], y0), (H3[1], 650), (H3[2], y1)], fill=ol, width=3)
    # only keep outline pixels where the cloth was (not over existing skin outside the box)
    ar = np.asarray(img).astype(float); keep = np.where((m | ~inb)[..., None], ar, out)
    keep[..., 3] = np.where(gap & m & (keep[..., 3] < 250), 0, keep[..., 3])
    # the bowstring was drawn over the cloth: draw it again over the new skin
    sc = tuple(int(v) for v in a[520, 451, :3]); im2 = Image.fromarray(np.clip(keep, 0, 255).astype(np.uint8), 'RGBA')
    ImageDraw.Draw(im2).line([STRING[0], STRING[1]], fill=sc + (255,), width=2); keep = np.asarray(im2).astype(float)
    rgb = organ_mosaic(keep[..., :3].copy(), ORGAN)
    res = np.dstack([rgb, keep[..., 3]]); res[..., 3] = np.maximum(res[..., 3], (np.abs(rgb - keep[..., :3]).sum(2) > 3) * 255)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGBA').save(OUT, quality=92)
    z = Image.new('RGBA', (W, H), (34, 32, 52, 255)); z.alpha_composite(Image.open(OUT).convert('RGBA'))
    z.crop((240, 520, 640, 880)).resize((800, 720)).convert('RGB').save('/tmp/claude-0/s/587747025641/scratchpad/jayC.jpg')
    print('ok')

if __name__ == '__main__': main()
