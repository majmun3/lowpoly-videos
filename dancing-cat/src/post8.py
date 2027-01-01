"""Finishing pass for the eighth video: warm home, cold years, glowing stage; speech bubbles, one time card, captions for the three spoken lines.
Usage: python post8.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from post import W, H, FONT, zoomed, word
from post2 import MX, MY, EDGE
from post6 import put, WHITE, GOLD, PINK

BEATS, FRAMES, DROP, END, RIP = 72, 810, 44, 64, 13.75; P = .375
CUT = [math.ceil(c * FRAMES / BEATS + .5 - 1e-6) for c in (4, 7, 9.5, 12.5, 16, 19, 21.5, 25, 28, 31, 33, 34.625, 36.25, 38, 41, 44, 48, 51, 52, 55, 56, 58, 60, 64, 68)]      # same beats as dadstory.py
A, B, C = .06, 41.35 * P, 56.1 * P                          # the three spoken lines start here; word times read off voice/dad.wav
SUBS = [(A + t, s, z, c) for t, s, z, c in ((.0, 'IN', 180, WHITE), (.12, 'THIS', 180, WHITE), (.32, 'TOWN', 180, WHITE), (.65, 'CATS', 190, WHITE), (.93, "DON'T", 190, WHITE), (1.14, 'DANCE!', 220, PINK), (1.72, '', 0, WHITE))] + \
       [(B + t, s, z, c) for t, s, z, c in ((0, 'HE', 190, WHITE), (.14, 'DANCED', 215, WHITE), (.44, 'ANYWAY!', 230, PINK), (DROP * P - B, '', 0, WHITE))] + [(C + t, s, z, c) for t, s, z, c in ((0, 'AND', 180, WHITE), (.09, 'SO', 180, WHITE), (.36, 'DID', 180, WHITE), (.46, 'HIS', 180, WHITE), (.60, 'DAD!', 250, GOLD), (1.35, '', 0, WHITE))]
# beat in, beat out, text, where (x, y), where the tail points (x, y), size
BUBBLES = [(0, 3.85, 'DAD, LOOK!', 640, 470, 770, 700, 92), (4.25, 6.85, 'I CAN DANCE!', 660, 560, 760, 800, 84), (7.95, 9.4, '...', 760, 330, 640, 470, 120), (9.8, 12.3, "THAT'S ME!", 540, 300, 430, 560, 92), (14.25, 15.9, "CATS DON'T DANCE.", 540, 300, 540, 480, 92), (20.35, 21.45, 'AGAIN.', 310, 560, 235, 960, 100), (24.1, 24.95, 'OW.', 620, 900, 560, 1060, 110),
           (31.85, 32.95, 'AGAIN.', 540, 330, 540, 480, 120), (58.5, 59.9, 'DAD?!', 560, 290, 540, 440, 130), (64.35, 67.9, 'OK. CATS DO DANCE.', 560, 290, 690, 480, 88)]


def bubble(im, text, x, y, tx, ty, size, k, a):
    f = ImageFont.truetype(FONT, size); l, t, r, b = f.getbbox(text); w, h = (r - l) / 2 + 42, (b - t) / 2 + 32; x = min(max(x, w + 34), W - w - 34); L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); dx, dy = tx - x, ty - y; n = math.hypot(dx, dy) or 1; px, py = -dy / n * 30, dx / n * 30
    for o, c in ((9, (18, 16, 20, 255)), (0, (255, 253, 246, 255))):
        d.polygon([(x + px * (1 + o / 20), y + py * (1 + o / 20)), (x - px * (1 + o / 20), y - py * (1 + o / 20)), (tx + dx / n * o * 1.6, ty + dy / n * o * 1.6)], fill=c); d.rounded_rectangle((x - w - o, y - h - o, x + w + o, y + h + o), 34 + o, fill=c)
    d.text((x, y - (size * .30 if text == '...' else 0)), text, font=f, fill=(18, 16, 20, 255), anchor='mm')
    if k != 1:
        M = L.transform((W, H), Image.AFFINE, (1 / k, 0, tx - tx / k, 0, 1 / k, ty - ty / k), Image.BICUBIC); L = M
    if a < 1:
        L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(L)


def titles(im, t, b):
    for b0, b1, s, x, y, tx, ty, size in BUBBLES:
        if b0 <= b < b1:
            bubble(im, s, x, y, tx, ty, size, 1 if b0 == 0 else 1 - .55 * max(0, 1 - (b - b0) / .30) ** 2 + .06 * math.sin(math.pi * min(1, (b - b0) / .5)), min(1, (b1 - b) / .2))
    if 38.2 <= b < 40.9:
        put(im, word('10 YEARS LATER', 168, WHITE), W / 2, 330, 1 + .25 * max(0, 1 - (b - 38.2) / .35) ** 2, min(1, (40.9 - b) / .3))
    for t0, s, size, c in reversed(SUBS):
        if t >= t0 - .02:
            if s:
                put(im, word(s, size, c), W / 2, 1455, 1 + .30 * max(0, 1 - (t - t0 + .02) / .10) ** 2)
            return


def process(a):
    src, dst, f = a; b = (f - .5) * BEATS / FRAMES; q = b - DROP; drop = DROP <= b < END; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3) and im.std((0, 1)).max() > .01, f'frame {f} is blank: is the camera inside a wall?'
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = math.exp(-3.4 * (q % 1)) if drop and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
    age = min([f - c for c in CUT if f >= c] + [99]); z = {0: .46, 1: .16, 2: .05}.get(age, 0) if drop else 0; n = 22 if z else 14; acc = np.zeros_like(im)       # the story is cut hard, the dance with zoom blur
    for i in range(n):
        acc += zoomed(im, 1 + (z or .04 + .08 * k) * i / n)
    im = acc / n if z else im * (1 - EDGE) + acc / n * EDGE
    # brightness, colourfulness, tint (blue, green, red) per chapter
    g, s, tint = (1.75, 1.05, (.90, 1, 1.07)) if b < RIP else (1.60, .55, (1.0, 1, 1.0)) if b < 19 else (1.95, .80, (1.08, 1, .95)) if b < 28 else (1.55, .85, (1.02, 1, 1.0)) if b < 31 else (1.75, .85, (1.06, 1, .96)) if b < 38 else (1.55, 1.05, (1, 1, 1)) if b < 68 else (1.15, 1.08, (.95, 1, 1.04))
    l = (im @ np.float32([.114, .587, .299]))[..., None]; x = np.clip(l * g, 0, 1); x = x + .6 * x * (1 - x) * (2 * x - .55); im = (l + (im - l) * s) * (x / np.maximum(l, 1e-4)) * np.float32(tint)
    q_ = cv2.resize(np.clip(im - .78, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(q_, (0, 0), 5) * .45 + cv2.GaussianBlur(q_, (0, 0), 24) * .8, (W, H)); im = im * (1 - (.60 if b < DROP else .40) * EDGE ** 1.3)
    if drop and q < .45:
        im += (1 - im) * .92 * (1 - q / .45) ** 1.5         # one white flash, on the drop only
    im = im * min(1, .25 + .75 * (b - 19) / .6) if 19 <= b < 19.6 else im; im += np.random.default_rng(f).normal(0, .008 if b >= DROP else .014, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); titles(im, (f - .5) / 30, b); im.convert('RGB').save(f'{dst}/{f:04d}.png', compress_level=1); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
