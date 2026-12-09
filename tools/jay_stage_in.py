"""Put a finished Jay stage picture into the game cards.
usage: python3 tools/jay_stage_in.py <picture.png|webp> <stage>   (stage = A, A1, A2, B or C)
Checks it is the same 864x1152 transparent canvas as the other stages (a different size would make Jay jump when the
stage changes), crops it like the rest and writes web/art/pcard/jay_<stage>.webp (560 px wide).
Then, for the bare stage, set PC_NOBARE = {} in web/depths/index.html (or jay: 'C') so the game uses jay_C."""
import sys
from PIL import Image
import numpy as np
CROP = (141, 13, 744, 1144)
src, st = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA'); print('size', im.size)
if im.size != (864, 1152): sys.exit('wrong size: it must be 864x1152, the same canvas as art/src/jay/A.webp (no resizing, no cropping)')
a = np.asarray(im)[:, :, 3]; ys, xs = np.where(a > 20); print('figure box', xs.min(), xs.max(), ys.min(), ys.max(), 'transparent', round((a < 10).mean(), 3))
if (a < 10).mean() < .3: sys.exit('the background is not transparent')
ref = np.asarray(Image.open('art/src/jay/A.webp').convert('RGBA'))[:, :, 3]; ry, rx = np.where(ref > 20)
print('shift vs A:', xs.min() - rx.min(), xs.max() - rx.max(), ys.min() - ry.min(), ys.max() - ry.max(), '(all about 0 = he does not jump)')
c = im.crop(CROP); c = c.resize((560, round(c.height * 560 / c.width)), Image.LANCZOS)
c.save(f'web/art/pcard/jay_{st}.webp', quality=90, method=6); print('written web/art/pcard/jay_%s.webp' % st, c.size)
