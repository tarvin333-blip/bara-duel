"""Build web/antler/a/ui/antler-pixel.woff2: a proportional Thai + Latin pixel font (1 font pixel = 1/16 em).
Glyph bitmaps start from GNU Unifont (SIL OFL 1.1 / GPL2+ with font exception); widths, marks and some letters are redrawn here.
usage: python3 tools/antler_font.py [unifont.otf]   (pip install fonttools brotli pillow)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
SRC = ImageFont.truetype(sys.argv[1] if len(sys.argv) > 1 else '/usr/share/fonts/opentype/unifont/unifont.otf', 16, layout_engine=ImageFont.Layout.BASIC)
OUT = os.path.join(os.path.dirname(__file__), '..', 'web', 'antler', 'a', 'ui', 'antler-pixel.woff2')
U, BASE = 64, 14  # units per pixel; row under which the letters stand
SQ = ['##...#', '##...#', '.#...#', '.#...#', '.#...#', '.#...#', '.#...#', '.#####']  # square feet, so that it is not read as kho khai
DRAWN = {'บ': SQ, 'ป': ['.....#'] * 2 + SQ, 'ษ': SQ[:4] + ['.#.####', '.#...#', '.#...#', '.#####'], 
  '0': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.']}
ABOVE, TONE, BELOW, NIK = 'ัิีึื็', '่้๊๋์', 'ฺุู', 'ํ'
def cells(ch):
    if ch in DRAWN: r = DRAWN[ch]; return {(x, BASE - len(r) + y) for y, l in enumerate(r) for x, c in enumerate(l) if c == '#'}
    im = Image.new('1', (40, 20)); ImageDraw.Draw(im).text((16, 0), ch, 1, font=SRC); return {(x - 16, y) for y in range(20) for x in range(40) if im.getpixel((x, y))}
def glyph(px):
    p = TTGlyphPen(None)
    for y in {y for _, y in px}:
        row = sorted(x for x, yy in px if yy == y); s = e = row[0]
        for x in row[1:] + [None]:
            if x is not None and x == e + 1: e = x; continue
            a, b, t = s * U, (e + 1) * U, (BASE - y) * U; p.moveTo((a, t)); p.lineTo((b, t)); p.lineTo((b, t - U)); p.lineTo((a, t - U)); p.closePath()
            if x is not None: s = e = x
    return p.glyph()
G, M, C = {'.notdef': TTGlyphPen(None).glyph()}, {'.notdef': (512, 0)}, {}
def put(name, px, adv, code=None):
    G[name] = glyph(px) if px else TTGlyphPen(None).glyph(); M[name] = (adv * U, min((x for x, _ in px), default=0) * U)
    if code: C[code] = name
for o in list(range(0x20, 0x7f)) + [0xb7, 0xd7] + list(range(0xe01, 0xe3b)) + list(range(0xe3f, 0xe5c)):
    ch, n = chr(o), 'u%04X' % o; px = cells(ch)
    if ch in ABOVE + TONE + BELOW + NIK:
        r = max(x for x, _ in px); px = {(x - r - 2, y + (2 if ch == NIK else 0)) for x, y in px}; put(n, px, 0, o)
        if ch in TONE: put(n + 'l', {(x, y + 2) for x, y in px}, 0)
        continue
    if not px: put(n, px, 4, o); continue
    l = min(x for x, _ in px); px = {(x - l, y) for x, y in px}; put(n, px, max(x for x, _ in px) + 2, o)
order = list(G); fb = FontBuilder(16 * U, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(C); fb.setupGlyf(G); fb.setupHorizontalMetrics(M)
fb.setupHorizontalHeader(ascent=15 * U, descent=-3 * U); fb.setupNameTable({'familyName': 'Antler Pixel', 'styleName': 'Regular', 'licenseDescription': 'SIL Open Font License 1.1. Based on GNU Unifont.'})
fb.setupOS2(sTypoAscender=15 * U, sTypoDescender=-3 * U, usWinAscent=15 * U, usWinDescent=3 * U); fb.setupPost()
nm = lambda s: ' '.join('u%04X' % ord(c) for c in s); cons = nm([c for c in map(chr, range(0xe01, 0xe2f)) if c not in 'ปฝฟฬ'])
fb.addOpenTypeFeatures(f"""languagesystem DFLT dflt; languagesystem thai dflt; languagesystem latn dflt;
lookup low {{ {' '.join(f'sub {nm(t)} by {nm(t)}l;' for t in TONE)} }} low;
feature ccmp {{ sub [{cons}] [{nm(TONE)}]' lookup low; sub [{cons}] [{nm(BELOW)}] [{nm(TONE)}]' lookup low; }} ccmp;""")
fb.font.flavor = 'woff2'; fb.save(OUT); print(len(order), 'glyphs', os.path.getsize(OUT), 'bytes')
