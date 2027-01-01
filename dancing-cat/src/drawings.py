"""The kid's crayon drawings for the eighth video. Usage: python drawings.py out_dir"""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter

W, H = 768, 576; out = sys.argv[1]


def crayon(d, pts, col, w, rnd, closed=False):
    """A wobbly wax line: many short overlapping dabs."""
    pts = pts + [pts[0]] if closed else pts
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
        for i in range(n):
            t = i / n; x, y = x0 + (x1 - x0) * t + rnd.uniform(-2.2, 2.2), y0 + (y1 - y0) * t + rnd.uniform(-2.2, 2.2); r = w / 2 * rnd.uniform(.65, 1.1); d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(max(0, min(255, c + rnd.randint(-14, 14))) for c in col))


def scribble(d, box, col, rnd, w=9, step=11):
    x0, y0, x1, y1 = box; y = y0
    while y < y1:
        crayon(d, [(x0 + rnd.uniform(-6, 6), y), (x1 + rnd.uniform(-6, 6), y + step * .6)], col, w, rnd); y += step


def cat(d, cx, base, s, fur, rnd, arms, pink=True, tie=False):
    L = lambda p, c, w, closed=False: crayon(d, [(cx + x * s, base - y * s) for x, y in p], c, w * s, rnd, closed); dark = tuple(int(c * .45) for c in fur); el = lambda x, y, a, b, n=26: [(x + math.cos(k * 2 * math.pi / n) * a, y + math.sin(k * 2 * math.pi / n) * b) for k in range(n)]
    for r in range(3, 33, 7):
        L(el(0, 78, r * .8, r * 1.15), fur, 9, True)
    for r in range(3, 32, 7):
        L(el(0, 142, r * 1.15, r), fur, 9, True)
    L(el(0, 78, 27, 38), dark, 4, True); L(el(0, 142, 37, 31), dark, 4, True)
    for q in (-1, 1):
        L([(q * 33, 160), (q * 36, 194), (q * 12, 172)], dark, 6); L([(q * 14, 42), (q * 22, 20), (q * 30, 2)], dark, 8); L([(q * 22, 100), (q * 44, 100 + arms[0]), (q * 58, 100 + arms[1])], dark, 8); L(el(q * 14, 146, 3, 5, 8), (20, 20, 25), 5, True); L([(q * 12, 132), (q * 46, 136)], dark, 2.5); L([(q * 12, 129), (q * 46, 124)], dark, 2.5)
    L([(-10, 128), (-4, 122), (0, 127), (4, 122), (10, 128)], (160, 40, 50), 4)
    if pink:
        for y in (160, 166, 172):
            L([(-34, y), (34, y)], (255, 60, 140), 7)
    if tie:
        L([(0, 108), (-7, 74), (0, 62), (7, 74), (0, 108)], (200, 30, 30), 8)


def star(d, x, y, r, rnd, col=(250, 195, 30)):
    crayon(d, [(x + math.cos(-math.pi / 2 + k * 4 * math.pi / 5) * r, y + math.sin(-math.pi / 2 + k * 4 * math.pi / 5) * r) for k in range(5)], col, 7, rnd, True)


def words(im, s, x, y, size, col, rnd):
    from PIL import ImageFont
    f = ImageFont.truetype(__file__.replace('src/drawings.py', 'fonts/Anton-Regular.ttf'), size); layer = Image.new('L', im.size); ImageDraw.Draw(layer).text((x, y), s, font=f, fill=255, anchor='mm'); px = layer.load(); d = ImageDraw.Draw(im)
    for _ in range(size * len(s) * 42):
        a, b = rnd.randrange(max(0, x - size * len(s) // 3), min(im.width, x + size * len(s) // 3)), rnd.randrange(max(0, y - size), min(im.height, y + size))
        if px[a, b] > 128:
            d.ellipse((a - 3, b - 3, a + 3, b + 3), fill=tuple(max(0, min(255, c + rnd.randint(-16, 16))) for c in col))


def page(seed):
    rnd = random.Random(seed); im = Image.new('RGB', (W, H), (250, 246, 234)); d = ImageDraw.Draw(im); return im, d, rnd


def stage(d, rnd):
    scribble(d, (40, 470, W - 40, 540), (170, 110, 60), rnd); scribble(d, (18, 40, 96, 460), (215, 40, 45), rnd, 10, 13); scribble(d, (W - 96, 40, W - 18, 460), (215, 40, 45), rnd, 10, 13)


im, d, rnd = page(1); stage(d, rnd); cat(d, W // 2, 476, 1.72, (200, 130, 60), rnd, (28, 62)); [star(d, x, y, r, rnd) for x, y, r in ((180, 150, 34), (590, 130, 38), (210, 300, 24), (572, 290, 26))]; words(im, 'ME', W // 2, 76, 92, (40, 90, 220), rnd); im.save(out + '/me.png')
t = im.copy().convert('RGBA'); cut = [(W // 2 + (18 if k % 2 else -16) + 8 * math.sin(k * 2.1), k * H / 11) for k in range(12)]; l = Image.new('RGBA', t.size); q = ImageDraw.Draw(l); q.line(cut, fill=(120, 105, 90, 255), width=5)
for y, a in ((90, -7), (250, 5), (400, -4), (520, 8)):       # sticky tape
    s = Image.new('RGBA', (210, 50), (255, 250, 200, 165)).rotate(a, expand=True, resample=Image.BICUBIC); l.alpha_composite(s, (W // 2 - s.width // 2, y - s.height // 2))
Image.alpha_composite(t, l).convert('RGB').save(out + '/taped.png')
im, d, rnd = page(2); stage(d, rnd); cat(d, W // 2 - 118, 476, 1.42, (200, 130, 60), rnd, (30, 66)); cat(d, W // 2 + 112, 476, 1.78, (135, 135, 145), rnd, (30, 66), False, True); [star(d, x, y, r, rnd) for x, y, r in ((170, 130, 30), (600, 110, 30), (384, 220, 24))]; words(im, 'ME + DAD', W // 2, 62, 80, (40, 90, 220), rnd); im.save(out + '/medad.png')
im = Image.new('RGB', (W, H), (226, 222, 210)); d = ImageDraw.Draw(im); rnd = random.Random(4); from PIL import ImageFont; d.text((W // 2, 66), 'THE DAILY CAT', font=ImageFont.truetype(__file__.replace('src/drawings.py', 'fonts/Anton-Regular.ttf'), 92), fill=(30, 28, 28), anchor='mm'); d.line((30, 124, W - 30, 124), fill=(30, 28, 28), width=6)
d.rectangle((46, 150, 360, 372), fill=(120, 116, 108)); d.ellipse((140, 190, 266, 330), fill=(70, 66, 62))
for x0, x1, y0 in ((400, 722, 156), (46, 360, 396), (400, 722, 396)):
    for y in range(y0, min(H - 20, y0 + 210), 19):
        d.line((x0, y, x1 - rnd.randint(0, 70), y), fill=(96, 92, 88), width=7)
im.save(out + '/news.png')
