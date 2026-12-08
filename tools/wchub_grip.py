"""Chubby warden, gripping stage: the nightstick he grips goes INTO his briefs (ChatGPT refuses that edit).

Reads art/src/wchub/torn2_grip.webp (he grips the stick upright at his hip, its lower half hangs in a holster on
the belt) and writes art/src/wchub/torn2_tuck.webp. The stick is turned ~26 degrees so that, through his fist,
it runs down-left into the leg opening of the briefs:
  1. the old stick (knob above the fist, shaft below it) and the holster are removed: belt leather is copied
     from the belt beside it along its slant, skin is filled from the skin around (normalised blur) plus the fine
     detail of a real patch of his belly / thigh;
  2. the new stick is drawn along the new line (knob above the fist, a short stretch of rubber below it, then a
     ridge pressed into the pouch fabric: baton.draw_baton);
  3. his fist is put back on top exactly as painted.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import math
import numpy as np
from PIL import Image, ImageFilter
import baton
from paint_censor import organ_mosaic
from baton import draw_baton

SRC, OUT = 'art/src/wchub/torn2_grip.webp', 'art/src/wchub/torn2_tuck.webp'
OLD = dict(x=(598, 674), y=(626, 1142))  # the old stick + holster columns / rows
# belt edges measured on the painting (top / bottom row per column, straight between x 596 and 706)
BELT = dict(x0=598, x1=672, src=(574, 602), top=lambda x: 934 - 18 * (x - 596) / 110, bot=lambda x: 992 - 25 * (x - 596) / 110)
TEX_DX = 78                            # skin texture for the hole is taken from his thigh this far to the right
GRIP0 = (631, 748)                     # centre of the fist on the old stick
# his hand (thumb, fingers, back of the hand, wrist and a stretch of forearm), traced on the painting
HAND = [(584, 706), (590, 690), (600, 681), (617, 679), (640, 684), (656, 672), (675, 677), (700, 680), (720, 672),
        (745, 660), (790, 640), (790, 738), (770, 749), (755, 760), (740, 768), (725, 778), (710, 788), (690, 798),
        (670, 806), (655, 811), (630, 809),
        (615, 806), (603, 795), (598, 770), (596, 745), (596, 722), (590, 716)]
# his cock pushed up by the stick: ridge in the pouch (base -> top at the band), head over the band, 36 px cells (3.5%)
POP = dict(ridge_base=(516, 876), ridge_top=(546, 786), g=46, band=783,
           head=dict(base=(546, 772), ang=58, L=56, g=44, bend=-.06, cell=26, balls=False, light=-1))  # (user's sketch) out over the band, folded down to the right
SIDE = [(597, 832), (606, 828), (630, 818), (660, 805), (690, 792), (716, 780), (740, 772)]  # leg opening of the side panel (x, y)
STRAP_TOP = lambda x: 783 - max(0, x - 594) * .16                   # just under the top of the band
POUCH_EDGE = [(786, 612), (800, 612), (812, 609), (824, 604), (836, 597), (848, 590), (860, 584), (872, 576), (890, 563)]  # (y, x)
STRAP = dict(left=[(436, 771), (420, 766), (400, 760), (370, 751), (340, 745), (312, 741)],   # band centre, outward
             right=[(594, 786), (620, 785), (650, 781), (680, 776), (712, 770), (752, 764)], half=5)  # right side of the briefs
PIVOT = (735, 730)                     # his wrist: the hand turns about it
ANG = 28                               # degrees, clockwise: the fist tilts with the stick
WRIST = (708, 750)                     # the turn ramps from full (x <= 708) to none (x >= 750): the wrist bends
UP, TIP_Y = 22, 880                    # drawn stick: from just above the fist top down to this row (its end stays in the pouch)
KNOB = dict(box=(596, 630, 676, 706), pivot=(635, 700), up=58)  # the painted knob + neck above his fist, re-used:
                                       # cut out, turned to the new angle, its pivot put `up` px up the new axis
W_ST = 40
PATCH_BELLY, PATCH_THIGH = (470, 600, 560, 680), (680, 1000, 760, 1080)


def blur(z, s):
    return np.asarray(Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float)


def morph(m, *ops):
    im = Image.fromarray((m * 255).astype(np.uint8))
    for o in ops: im = im.filter(o)
    return np.asarray(im) > 0


def diffuse(a, hole, known):
    out = a.copy(); done = np.zeros(hole.shape, bool)
    for sg in (2, 4, 8, 16, 32, 64):
        den = blur(known * 255., sg) / 255
        num = np.stack([blur(a[..., k] * known, sg) for k in range(3)], -1)
        ok = hole & ~done & ((den > .08) | (sg == 64))
        out[ok] = num[ok] / den[ok][:, None]; done |= ok
    return out


def rowfill(a, hole, known, reach=14):
    """Fill each row's run of hole pixels by blending the known skin just left and right of it (rows keep their own
    light, nothing is pulled in from far above), then smooth down the columns a little."""
    out = a.copy(); H, W = hole.shape
    for y in range(H):
        xs = np.nonzero(hole[y])[0]
        if not len(xs): continue
        runs = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1)
        for r in runs:
            x0, x1 = r[0], r[-1]
            lk = [x for x in range(max(0, x0 - reach), x0) if known[y, x]]
            rk = [x for x in range(x1 + 1, min(W, x1 + 1 + reach)) if known[y, x]]
            lc = a[y, lk].mean(0) if lk else None; rc = a[y, rk].mean(0) if rk else None
            if lc is None and rc is None: continue
            if lc is None: lc = rc
            if rc is None: rc = lc
            t = (np.arange(x0, x1 + 1) - x0 + .5) / (x1 - x0 + 1)
            out[y, x0:x1 + 1] = lc * (1 - t)[:, None] + rc * t[:, None]
    sm = np.stack([blur(out[..., k], 2.5) for k in range(3)], -1)
    out[hole] = sm[hole]
    return out


def detail(a, box, H, W):
    x0, y0, x1, y1 = box; pt = a[y0:y1, x0:x1]
    d = pt - np.stack([blur(pt[..., k], 4) for k in range(3)], -1)
    return np.tile(d, (H // d.shape[0] + 1, W // d.shape[1] + 1, 1))[:H, :W]


def turn(p, deg):
    t = math.radians(deg); dx, dy = p[0] - PIVOT[0], p[1] - PIVOT[1]
    return (PIVOT[0] + dx * math.cos(t) - dy * math.sin(t), PIVOT[1] + dx * math.sin(t) + dy * math.cos(t))


def bilinear(img, sx, sy):
    H, W = img.shape[:2]
    sx = np.clip(sx, 0, W - 1.001); sy = np.clip(sy, 0, H - 1.001)
    x0, y0 = sx.astype(int), sy.astype(int); fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy) +
            (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


def bend_hand(a, alpha, H, W):
    """The hand layer (premultiplied rgb + alpha) turned about the wrist; the angle ramps to 0 across WRIST, so the
    forearm stays where it is and the wrist bends."""
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    s = np.clip((WRIST[1] - xx) / (WRIST[1] - WRIST[0]), 0, 1); s = s * s * (3 - 2 * s)
    t = -np.radians(ANG) * s                               # inverse map: output -> source
    dx, dy = xx - PIVOT[0], yy - PIVOT[1]
    sx = PIVOT[0] + dx * np.cos(t) - dy * np.sin(t); sy = PIVOT[1] + dx * np.sin(t) + dy * np.cos(t)
    layer = np.dstack([a * alpha[..., None], alpha])
    r = bilinear(layer, sx, sy)
    return r[..., :3], r[..., 3]


def main():
    raw = Image.open(SRC).convert('RGBA'); A = np.asarray(raw).astype(float)
    H, W = A.shape[:2]; al = A[..., 3] / 255
    wb = Image.new('RGBA', raw.size, 'white'); wb.alpha_composite(raw); a = np.asarray(wb.convert('RGB')).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    warm = (a[..., 0] - a[..., 2]) > 40
    from PIL import ImageDraw
    pim = Image.new('L', (W, H), 0); ImageDraw.Draw(pim).polygon(HAND, fill=255)
    poly = np.asarray(pim) > 0
    stickpx = (np.abs(a[..., 0] - a[..., 2]) < 28) & (a.max(2) < 130)          # the grey-black rubber
    hand = morph(poly & ~stickpx, ImageFilter.ModeFilter(5)) & poly
    fist = np.zeros((H, W), bool)                                             # (the hand is moved, not kept)
    GRIP = turn(GRIP0, ANG)
    # cloth of the briefs (pouch), its sheen included
    cloth = (a.max(2) < 100) & (np.abs(a[..., 0] - a[..., 2]) < 28) & (yy > 760) & (yy < 935) & (xx > 440) & (xx < 611)
    cloth = morph(cloth, ImageFilter.MaxFilter(7), ImageFilter.MinFilter(7)) & ~((xx > 590) & (yy > 900))  # not the holster top
    out = a.copy()
    # --- 1a. belt over the holster: the clean stretch of belt left of it, stretched sideways (stitching runs
    #     along the belt, so a sideways stretch does not show) and bent to the belt's own top / bottom lines
    beltm = np.zeros((H, W), bool)
    s0, s1 = BELT['src']; x0, x1 = BELT['x0'], BELT['x1']
    for x in range(x0 - 2, x1 + 2):
        sx = x0 - 1 - (x - x0) * (x0 - 1 - s0) / (x1 - x0)   # mirrored and stretched: seamless at x0
        t, b = BELT['top'](x), BELT['bot'](x); ts, bs = BELT['top'](sx), BELT['bot'](sx)
        for y in range(int(t) - 3, int(b) + 4):
            v = (y - t) / (b - t); sy = ts + v * (bs - ts)
            iy, fy = int(sy), sy - int(sy); ix, fx = int(sx), sx - int(sx)
            q = (a[iy, ix] * (1 - fx) + a[iy, ix + 1] * fx) * (1 - fy) + (a[iy + 1, ix] * (1 - fx) + a[iy + 1, ix + 1] * fx) * fy
            e = min(1, (x1 + 2 - x) / 4)                        # feather into the keeper on the right
            out[y, x] = q * e + a[y, x] * (1 - e); beltm[y, x] = True
    # --- 1b. old stick -> skin (not the fist, not the belt, not the pouch)
    ox, oy = OLD['x'], OLD['y']
    box = (xx >= ox[0]) & (xx < ox[1]) & (yy >= oy[0]) & (yy < oy[1])
    stick = box & ~warm & (al > .5)
    stick = morph(stick, ImageFilter.MaxFilter(15)) & box & ~beltm & ~cloth
    stick |= morph(poly, ImageFilter.MaxFilter(31)) & (xx < WRIST[1]) & ~beltm & ~cloth   # + the shade it cast
    # the corner of the pouch that was under his fingers: carry its rows on from the cloth beside it
    pc = stick & (yy >= 783) & (yy < 812) & (xx < 611)
    for y in range(783, 812):
        xs = np.nonzero(cloth[y, 560:611])[0]
        if len(xs): 
            xe = 560 + xs[-1]
            row = pc[y] & (xx[y] > xe) & (xx[y] < 611 - max(0, 794 - y) ** 2 / 9)   # rounded top corner
            out[y, row] = a[y, xe - 2]; cloth[y, row] = True
    stick &= ~cloth
    # low frequencies: skin diffused in from beyond a ring (the stick casts shade on the skin next to it);
    # high frequencies: the real hair / pores of his thigh TEX_DX to the right
    ring = morph(stick, ImageFilter.MaxFilter(9)) | morph(poly, ImageFilter.MaxFilter(45))  # + the hand's cast shade
    known = warm & (al > .9) & (a.max(2) > 130) & ~ring & ~fist & ~beltm   # skin, not dark brown outlines
    low = diffuse(out, ring, known.astype(float))
    lowb = np.stack([blur(low[..., k], 3) for k in range(3)], -1)
    def hpass(dx):   # fine detail of the skin dx to the side, and how sure it is skin there
        src = np.roll(a, -dx, axis=1)
        ok = np.clip((blur(np.roll(warm & (al > .9), -dx, axis=1) * 255., 3) / 255 - .9) * 10, 0, 1)
        return (src - np.stack([blur(src[..., k], 4) for k in range(3)], -1)), ok[..., None]
    hr, wr = hpass(TEX_DX); hl, wl = hpass(-TEX_DX)
    wr = wr * (1 - wl)                               # belly texture first (the hand area), thigh after
    hp = hr * wr + hl * wl
    # where the hand was, both neighbours hold hand or cloth: tile a clean patch of his belly instead
    hz = np.clip(blur((morph(stick, ImageFilter.MaxFilter(9)) & (yy < 835)) * 255., 4) / 255, 0, 1)[..., None]
    hp = hp * (1 - hz) + detail(a, PATCH_BELLY, H, W) * hz
    fill = lowb + hp
    k = np.clip(blur(stick * 255., 2.5) / 255 * 1.5, 0, 1)[..., None] * (~beltm)[..., None] * (~cloth)[..., None]
    out = out * (1 - k) + fill * k
    # the pouch's right side where it was hidden: a soft dark seam just outside the cloth
    seam = np.zeros((H, W))
    for y in range(783, 826):
        xs = np.nonzero(cloth[y, 560:640])[0]
        if len(xs): seam[y, 560 + xs[-1] + 1:560 + xs[-1] + 3] = 1
    seam = np.clip(blur(seam * 255., 1) / 255 * 1.6, 0, 1)[..., None]
    out = out * (1 - .45 * seam)
    # --- 2. the new stick along the turned line
    ux, uy = -math.sin(math.radians(ANG)), math.cos(math.radians(ANG))
    DOWN = (TIP_Y - GRIP[1]) / uy
    top = (GRIP[0] - ux * UP, GRIP[1] - uy * UP); bot = (GRIP[0] + ux * DOWN, GRIP[1] + uy * DOWN)
    pre = out.copy()
    img = draw_baton(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)),
                     dict(top=top, bot=bot, w=W_ST, cloth=(440, 760, 640, 940), mask=cloth, grip=0, knob=1, shadow=0))
    out = np.asarray(img).astype(float)
    # in front of the stick: the belt and buckle (rows 905-1006 that are neither pouch nor skin) and, below the
    # belt, his thighs (only the gap between them, transparent in the source, shows the stick's end)
    skin = warm & (a[..., 2] > .38 * a[..., 0])
    front = ((yy > 900) & (yy < 1007) & (xx < 600) & ~cloth) | ((yy >= 1000) & (al > .5))
    out[front] = pre[front]
    stickvis = baton.LAST_MASK & ~front
    # the painted knob, turned to the new angle (painted quality, not a code drawing)
    bx0, by0, bx1, by1 = KNOB['box']
    pm = (~warm & (al > .5))[by0:by1, bx0:bx1]
    pm = morph(pm, ImageFilter.ModeFilter(3), ImageFilter.MinFilter(3))   # 1 px in: no white rim
    pa = blur(pm * 255., .7)                         # soft rim: no stair steps once turned
    piece = Image.fromarray(np.dstack([a[by0:by1, bx0:bx1], pa]).astype(np.uint8), 'RGBA')
    ang = math.degrees(math.atan2(ux, uy))           # PIL turns counter-clockwise: up-axis tilts right
    px, py = KNOB['pivot'][0] - bx0, KNOB['pivot'][1] - by0
    rot = piece.rotate(ang, resample=Image.BICUBIC, center=(px, py), expand=False)
    pad = 40; canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ex, ey = GRIP[0] - ux * KNOB['up'], GRIP[1] - uy * KNOB['up']
    big = Image.new('RGBA', (piece.width + 2 * pad, piece.height + 2 * pad), (0, 0, 0, 0)); big.paste(piece, (pad, pad))
    rot = big.rotate(ang, resample=Image.BICUBIC, center=(px + pad, py + pad))
    canvas.paste(rot, (int(round(ex - px - pad)), int(round(ey - py - pad))))
    ca = np.asarray(canvas).astype(float); kk = ca[..., 3:] / 255
    out = out * (1 - kk) + ca[..., :3] * kk
    knobm = kk[..., 0] > .1
    # the pouch's right side (hidden by the old stick): one smooth curve from the waistband down into the leg
    # opening, instead of the straight cut + corner; cloth left of it, skin right of it, a soft dark outline on it
    ey, ex = np.array(POUCH_EDGE, float).T
    for y in range(int(ey[0]), int(ey[-1])):
        e = np.interp(y, ey, ex)
        row = out[y].copy()
        dark = np.nonzero(row[575:650].max(1) < 105)[0]
        old = 575 + dark[-1] if len(dark) else int(e)
        for x in range(int(e) - 6, max(old, int(e)) + 3):
            if x < e:                      # inside: the cloth a little way in, darker toward the rim
                if row[x].max() > 105: out[y, x] = row[int(e) - 9] * (.8 + .2 * (e - x) / 6)
            else:                          # outside: his skin from just past the old edge
                src = min(W - 1, x + (max(old, int(e)) - int(e)) + 4)
                out[y, x] = row[src]
    # (user's red triangle) the briefs' right side is a black panel, not skin: from the band down to a leg-opening
    # line that runs from the pouch edge up-right to the band at his hip
    lx_, ly_ = np.array(SIDE, float).T
    side = np.zeros((H, W), bool)
    for x in range(int(lx_[0]), int(lx_[-1])):
        side[int(STRAP_TOP(x)):int(np.interp(x, lx_, ly_)), x] = True
    ref = out[795:815, 588:606].reshape(-1, 3); ref = ref[ref.max(1) < 105]
    cb = np.median(ref, 0) if len(ref) else np.array([40, 38, 44])
    lo = np.array([np.interp(x, lx_, ly_) for x in range(W)])[None, :]
    up = np.array([STRAP_TOP(x) for x in range(W)])[None, :]
    v = np.clip((yy - up) / np.maximum(lo - up, 1), 0, 1)
    shp = .85 + .7 * np.exp(-((v - .35) / .22) ** 2) * np.clip((lx_[-1] - xx) / 60, .2, 1) - .3 * np.clip((v - .75) / .25, 0, 1)
    pc_ = cb[None, None] * shp[..., None] + np.random.default_rng(5).normal(0, 2.2, (H, W))[..., None]
    sk_ = np.clip(blur(side * 255., .8) / 255, 0, 1)[..., None]
    out = out * (1 - sk_) + pc_ * sk_
    sideline = np.zeros((H, W))
    for x in range(int(lx_[0]), int(lx_[-1])):
        y_ = np.interp(x, lx_, ly_); sideline[int(y_) - 1:int(y_) + 1, x] = 1
    sideline = np.clip(blur(sideline * 255., .8) / 255 * 1.4, 0, 1)
    sh2 = np.clip(blur(np.roll(side, 3, axis=0) * 255., 2.5) / 255 - side, 0, 1)
    out = out * (1 - .55 * sideline[..., None]) * (1 - .25 * sh2[..., None])
    cloth |= side
    ol = np.zeros((H, W))
    for y in range(int(ey[0]), int(ey[-1])):
        e = np.interp(y, ey, ex)
        if y < np.interp(e, lx_, ly_) - 2: continue   # the side panel carries on here: no outline
        ol[y, int(e) - 1:int(e) + 1] = 1
    ol = np.clip(blur(ol * 255., .8) / 255 * 1.4, 0, 1)
    out = out * (1 - .55 * ol[..., None])
    # (user's sketch) the stick shoved in pushes his cock up: its shaft shows as a ridge in the pouch beside the
    # stick and the head pops out over the waistband, mosaicked like every bare crotch in the game
    if POP:
        bx_, by_ = POP['ridge_base']; tx_, ty_ = POP['ridge_top']; g_ = POP['g']
        L_ = math.hypot(tx_ - bx_, ty_ - by_); vx, vy = (tx_ - bx_) / L_, (ty_ - by_) / L_
        al_ = (xx - bx_) * vx + (yy - by_) * vy; ac_ = (xx - bx_) * -vy + (yy - by_) * vx
        t_ = ac_ / (g_ / 2)
        kk_ = np.clip(al_ / 14, 0, 1) * np.clip((L_ + 4 - al_) / 6, 0, 1) * (np.abs(t_) < 1.6)
        lift = (62 * np.exp(-((t_ + .3) / .38) ** 2) - 30 * np.exp(-((t_ - .9) / .25) ** 2)) * kk_
        cm_ = np.clip(blur((cloth & (yy > POP['band'] + 2)) * 255., 1.5) / 255, 0, 1)
        lift = blur(lift + 128, 1.2) - 128
        out += (lift * cm_)[..., None] * np.array([.95, .95, 1])
        before = out.copy()
        out = organ_mosaic(out, POP['head'])
        keep = (baton.LAST_MASK & (yy < POP['band'])) | knobm      # it lies over the front of the briefs; the stick above the band stays in front
        out[keep] = before[keep]
        popm = np.abs(out - before).max(2) > 0
    # the briefs' waistband on his right side, hidden under the hand before: from the pouch corner up to his hip,
    # over the stick (it is tucked under the band), under the hand and the suspender strap
    # it is not drawn: the painted band on his LEFT side is copied, mirrored, along a matching path on the right
    # (same thickness, sheen and outlines), measured outward from the pouch on both sides
    Lx, Ly = np.array(STRAP['left'], float).T; Rx, Ry = np.array(STRAP['right'], float).T
    sL = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Lx), np.diff(Ly)))])
    sR = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Rx), np.diff(Ry)))])
    band = np.zeros((H, W)); col = np.zeros((H, W, 3)); hw = STRAP['half']
    for x in range(int(Rx[0]), int(Rx[-1])):
        sr = np.interp(x, Rx, sR); c_ = np.interp(x, Rx, Ry)
        xl = np.interp(sr, sL, Lx); yl = np.interp(sr, sL, Ly)
        for y in range(int(c_ - hw) - 2, int(c_ + hw) + 3):
            v = y - c_
            band[y, x] = np.clip(hw + .5 - abs(v), 0, 1)
            col[y, x] = bilinear(a, np.array(xl), np.array(yl + v))
    fade = np.clip((Rx[-1] - xx) / 10, 0, 1) * np.clip((xx - Rx[0]) / 8, 0, 1)   # wraps round his hip / grows out of the pouch's own top edge
    allow = (xx < 740) | (warm & (a.max(2) > 110))        # behind the suspender strap past his hip
    band *= allow * fade
    shb = np.clip(blur(np.roll(band, 2, axis=0) * 255., 2) / 255 - band, 0, 1) * allow
    out = out * (1 - .22 * shb[..., None])                # its faint shade on the skin under it
    out = out * (1 - band[..., None]) + col * band[..., None]
    strapm = band > .1
    # --- 3. his hand on top, turned with the stick
    ha = blur(hand * 255., .6) / 255
    hrgb, kf = bend_hand(a, ha, H, W)
    out = out * (1 - kf[..., None]) + hrgb
    fist = kf > .5
    # the hand's own soft shadow on the belly under it
    sh = np.clip(blur(np.roll(kf, 5, axis=0) * 255., 4) / 255 - kf, 0, 1)[..., None]
    out = out * (1 - .28 * sh)
    na = al.copy(); m_ = stick | beltm | knobm | strapm | stickvis | (popm if POP else False); na[m_] = 1
    res = np.dstack([np.clip(out, 0, 255), na * 255]).round().astype(np.uint8)
    Image.fromarray(res, 'RGBA').save(OUT, lossless=True)
    print('wrote', OUT, 'top', top, 'bot', bot)


if __name__ == '__main__':
    main()
