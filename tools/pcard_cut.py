# cut a painted hero card out of a generated image (alpha already there, or flood-fill the near-black background)
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
def cut(src, dst, W=560):
    im = Image.open(src).convert('RGBA'); a = np.asarray(im)
    if a[...,3].min() == 255:   # opaque: background is black, flood it from the border
        m = Image.fromarray(np.where(a[...,:3].max(axis=2) < 14, 255, 0).astype(np.uint8)).copy(); w, h = m.size
        for p in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2)]:
            if m.getpixel(p) == 255: ImageDraw.floodfill(m, p, 128)
        al = Image.fromarray(np.where(np.asarray(m) == 128, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        im.putalpha(al)
    im.putalpha(im.split()[3].point(lambda v: 0 if v < 40 else v))   # a faint glow around the figure is dropped
    im = im.crop(im.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox())
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); im.save(dst, quality=88, method=6); print(dst, im.size)
if __name__ == '__main__': cut(sys.argv[1], sys.argv[2])
