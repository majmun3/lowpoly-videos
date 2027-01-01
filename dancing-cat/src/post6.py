"""Finishing pass for the sixth video: rich night colours for the story; black & white drop where only fireworks, confetti, visors and the pink mask keep their colour.
Usage: python post6.py in_dir out_dir [output frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image
from post import W, H, zoomed, word
from post2 import MX, MY, EDGE

FRAMES, BEATS, DROP, END = 450, 40, 14, 34
CUT = [math.ceil(c * FRAMES / BEATS + .5 - 1e-6) for c in (2.625, 5.625, 8, 11.75, 14, 18, 21, 22, 26, 30, 34, 37.5)]        # same beats as town.py
WHITE, GOLD, PINK = (255, 255, 255), (255, 206, 48), (255, 64, 150)
# which rendered frames are shown, in this order, so the pictures follow the narrator (audio6.py uses the same list). 1001-1040: the wake-up (133-157) rendered again in slow motion
SLOW = {1001 + i: 133 + i * 24 / 39 for i in range(40)}
KEEP = [round(1 + i * 29 / 19) for i in range(20)] + [*range(37, 80), *range(91, 129), *SLOW, *range(158, FRAMES + 1)]
TIME = [SLOW.get(f, f) for f in KEEP]                                          # rendered moment of every shown frame
shown = lambda b: sum(f <= b * FRAMES / BEATS for f in TIME) / 30              # rendered beat -> second in the finished video
OUTCUT = [next(o for o, f in enumerate(TIME, 1) if f >= c) for c in CUT]
A, B, C, D = .05, 2.12, 3.50, shown(37.4)                                      # the four spoken lines start here (see audio6.py); word times read off voice/midnight_cat.wav
SUBS = [(A, 'IN', 190, WHITE, 1455), (A + .10, 'THIS', 190, WHITE, 1455), (A + .27, 'TOWN', 190, WHITE, 1455), (A + .62, 'EVERYONE', 190, WHITE, 1455), (A + 1.01, 'GETS', 190, WHITE, 1455), (A + 1.20, 'JACKED', 250, GOLD, 1455), (A + 1.43, 'AT', 190, WHITE, 1455), (A + 1.52, 'MIDNIGHT', 215, GOLD, 1455),
        (2.08, '', 0, WHITE, 0), (B + .03, 'BUT', 190, WHITE, 1455), (B + .21, 'THIS', 190, WHITE, 1455), (B + .41, 'CAT', 190, WHITE, 1455), (B + .68, 'FELL', 190, WHITE, 1455), (B + .84, 'ASLEEP!', 230, PINK, 1455), (3.45, '', 0, WHITE, 0),
        (C + .03, 'HE', 190, WHITE, 1455), (C + .32, 'DANCED', 215, WHITE, 1455), (C + .75, 'ANYWAY!', 240, PINK, 1455), (shown(DROP), '', 0, WHITE, 0), (D + .02, 'MAYBE', 200, WHITE, 1455), (D + .34, 'NEXT', 200, WHITE, 1455), (D + .62, 'YEAR.', 240, PINK, 1455)]


def put(im, w, x, y, k=1., a=1., rot=0):
    w = w.resize((max(1, round(w.width * k)), max(1, round(w.height * k))), Image.BICUBIC); w = w.rotate(rot, Image.BICUBIC, expand=True) if rot else w; L = Image.new('RGBA', (W, H)); L.paste(w, (round(x - w.width / 2), round(y - w.height / 2)))
    if a < 1:
        L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(L)


def titles(im, t, b):
    if 8.2 < b < 11.75:                                     # snoring
        for i in range(3):
            q = ((b - 8.2) / 2.4 + i / 3) % 1
            if (b - 8.2) / 2.4 + i / 3 >= q and b - 8.2 > .3 * i:
                put(im, word('Z', 150, WHITE), 640 + 260 * q + 24 * math.sin(q * 9), 560 - 400 * q, .35 + .85 * q, min(1, q * 6, (1 - q) * 3), -14)
    for t0, s, size, c, y in reversed(SUBS):
        if t >= t0 - .02:
            if s:
                put(im, word(s, size, c), W / 2, y, 1 + (.30 if y > 1000 else .55) * max(0, 1 - (t - t0 + .02) / .10) ** 2, 1, 4 if y < 1000 else 0)
            return


def process(a):
    src, dst, o = a; f = KEEP[o - 1]; b = (TIME[o - 1] - .5) * BEATS / FRAMES; q = b - DROP; drop = DROP <= b < END; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = math.exp(-3.4 * (q % 1)) if drop and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
    age = min([o - c for c in OUTCUT if o >= c] + [99]); z = {0: .50, 1: .18, 2: .05}.get(age, 0) * (1 if drop else .45); n = 22 if z else 16; acc = np.zeros_like(im)
    for i in range(n):
        acc += zoomed(im, 1 + (z or .07 + .08 * k) * i / n)
    im = acc / n if z else im * (1 - EDGE) + acc / n * EDGE; l = (im @ np.float32([.114, .587, .299]))[..., None]
    if drop:
        lin = im ** 2.2; hi = lin.max(2, keepdims=True); keep = np.clip(((hi - lin.min(2, keepdims=True)) / np.maximum(hi, 1e-4) - .80) / .12, 0, 1) * np.clip((hi - .012) / .03, 0, 1)
        x = 1.10 * (1 - np.exp(-2.5 * np.clip(l - .025, 0, None))); x = np.clip(x + .75 * x * (1 - x) * (2 * x - .70), 0, 1); im = np.repeat(x, 3, 2) * (1 - keep) + np.clip(im * 1.35, 0, 1.2) * keep; im = np.dstack([zoomed(im[..., 0], 1 + .004 * k), im[..., 1], zoomed(im[..., 2], 1 - .004 * k)])
    else:
        x = np.clip(l * 1.45, 0, 1); im = im * ((x + .55 * x * (1 - x) * (2 * x - .45)) / np.maximum(l, 1e-4)); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.12
    s = cv2.resize(np.clip(im - (.80 if drop else .70), 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(s, (0, 0), 5) * .5 + cv2.GaussianBlur(s, (0, 0), 24) * .9, (W, H)); im = im * (1 - .50 * EDGE ** 1.3)
    if drop and q < .45:
        im += (1 - im) * .92 * (1 - q / .45) ** 1.5         # one white flash, on the drop only
    im += np.random.default_rng(f).normal(0, .016 if drop else .007, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); titles(im, (o - .5) / 30, b); im.convert('RGB').save(f'{dst}/{o:04d}.png', compress_level=1); return o


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, len(KEEP) + 1)
    gone = [KEEP[o - 1] for o in fr if not os.path.exists(f'{src}/{KEEP[o - 1]:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
