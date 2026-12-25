"""Bake the card pictures of web/antler: each pose redrawn small (94x92, 40 colours, hard edges, one dark outline).
Run after tools/antler_assets.py. usage: python3 tools/antler_cards.py"""
import os, re
from PIL import Image, ImageChops, ImageFilter
A = os.path.join(os.path.dirname(__file__), '..', 'web', 'antler'); W, H = 94, 92; os.makedirs(f'{A}/a/card', exist_ok=True)
for h, p in sorted(set(re.findall(r"h: '(\w+)'.*? p: '([\w-]+)'", open(f'{A}/data.js').read()))):
    im = Image.open(f'{A}/a/hero/{h}-{p}.webp').convert('RGBA'); im = im.crop(im.getbbox()); tall = im.height > im.width * 1.15
    k = 100 / im.width if tall else max(82 / im.height, 88 / im.width); k = min(k, 200 / im.height)
    sm = im.convert('RGBa').resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert('RGBA')
    a = sm.getchannel('A').point(lambda v: 255 if v > 110 else 0); rgb = sm.convert('RGB').filter(ImageFilter.UnsharpMask(.8, 90, 2)).quantize(40, dither=Image.NONE).convert('RGB')
    body = Image.new('RGBA', (W, H)); pos = ((W - sm.width) // 2, 5 if tall else H - sm.height - 1); t = rgb.convert('RGBA'); t.putalpha(a); body.paste(t, pos)
    m = Image.new('L', (W + 4, H + 4)); m.paste(body.getchannel('A'), (2, 2)); rim = m
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): rim = ImageChops.lighter(rim, ImageChops.offset(m, *d))
    out = Image.new('RGBA', (W, H)); out.paste((23, 20, 58, 255), (0, 0), rim.crop((2, 2, W + 2, H + 2))); out.alpha_composite(body); out.save(f'{A}/a/card/{h}-{p}.webp', lossless=True, method=6)
