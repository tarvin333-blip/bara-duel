"""Ming bare stage C from the user's own finished paste (art/src/ming/C_user.png, 831x1248 canvas, same as the other stages):
adds the stepped mosaic over the organ. usage: python3 tools/ming_mosaic.py -> art/src/ming/C.png"""
import numpy as np
from PIL import Image
im = np.asarray(Image.open('art/src/ming/C_user.png').convert('RGBA')).astype(float)
rgb, al = im[..., :3], im[..., 3] / 255
X0, Y0, c = 316, 668, 27
cells = {0: (1, 2), 1: (0, 1, 2, 3), 2: (0, 1, 2, 3), 3: (0, 1, 2, 3), 4: (0, 1)}   # row -> columns: hair, shaft + balls, then the head
out, a2 = rgb.copy(), al.copy(); rng = np.random.default_rng(7)
for r, cs in cells.items():
    for k in cs:
        y, x = Y0 + r * c, X0 + k * c; w = al[y:y + c, x:x + c, None]
        if w.sum() < 20: continue
        col = (rgb[y:y + c, x:x + c] * w).sum((0, 1)) / w.sum() * (1 + rng.normal(0, .04))
        out[y:y + c, x:x + c] = np.clip(col, 0, 255)
        if r < 4: a2[y:y + c, x:x + c] = 1
        else: a2[y:y + c, x:x + c] = np.where(al[y:y + c, x:x + c] > .5, 1, a2[y:y + c, x:x + c])
Image.fromarray(np.dstack([out, a2 * 255]).astype(np.uint8), 'RGBA').save('art/src/ming/C.png'); print('ok')
