"""Fit Dave's 176x180 stance sprites into the game's 128x180 canvas (figure bottom at y=175) and write web/art/dave_*.png incl. c1/c0 diff layers."""
import numpy as np, sys
from PIL import Image
SRC = ['chars/davest3w_A_0.png', 'chars/davest3w_A1_0.png', 'chars/davest3w_B_0.png']
OUT = sys.argv[1] if len(sys.argv) > 1 else '../web/art'
def fit(p):
    im = Image.open(p).convert('RGBA'); w, h = im.size; s = 128 / w
    r = im.resize((128, round(h * s)), Image.LANCZOS); a = np.array(r)
    a[:, :, 3] = np.where(a[:, :, 3] > 110, 255, 0)
    # snap colours of edge pixels so no halo from transparent neighbours
    c = Image.fromarray(a); can = Image.new('RGBA', (128, 180), (0, 0, 0, 0)); can.paste(c, (0, 175 - 128)); return np.array(can).astype(int)
def diff(top, under):
    d = np.abs(top[:, :, :3] - under[:, :, :3]).sum(2)
    m = (top[:, :, 3] > 0) & ((d > 60) | (under[:, :, 3] == 0))
    out = top.copy(); out[~m, 3] = 0; return out.astype(np.uint8)
A, A1, B = map(fit, SRC)
for n, a in [('A', A), ('A1', A1), ('B', B), ('c1', diff(A, A1)), ('c0', diff(A1, B))]:
    Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/dave_{n}.png')
    print(n, Image.fromarray(a.astype(np.uint8)).getbbox())
