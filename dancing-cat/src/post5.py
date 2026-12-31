"""Finishing pass for the fifth video: cold and grey in 2026, flash, then warm, glowing, beat-driven 2027. Year text, no captions.
Usage: python post5.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageFilter
from post import W, H, zoomed, word
from post2 import MX, MY, EDGE

FRAMES, FPB, D = 418, 11, 105
CUTF = [0, 46, 78, 105, 127, 149, 171, 193, 215, 237, 259, 281, 325, 369, 391]        # same frames as glowup.py
GREY, WHITE, GOLD = (205, 214, 226), (255, 255, 255), (255, 196, 44)
LW = np.float32([.114, .587, .299])


def stamp(im, s, size, color, x, y, k=1., glow=None, alpha=1.):
    w = word(s, size, color); w = w.resize((max(1, round(w.width * k)), max(1, round(w.height * k))), Image.BICUBIC); L = Image.new('RGBA', (W, H)); L.paste(w, (round(x - w.width / 2), round(y - w.height / 2)))
    if glow:
        a = L.getchannel('A').filter(ImageFilter.GaussianBlur(34)).point(lambda v: min(255, int(v * .95))); g = Image.new('RGBA', (W, H), glow + (0,)); g.putalpha(a); im.alpha_composite(g)
    if alpha < 1:
        L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(L)


def titles(im, t):
    q = (t - D) / FPB; k = math.exp(-3.4 * (q % 1)) if 0 <= q < 27.2 else 0
    if t < D:
        last = '7' if t > 92 and int(t) % 3 == 0 else '6'; j = 7 * math.sin(t * 9) if t > 92 else 0; stamp(im, 'SKINNY', 92, GREY, W / 2 + j, 150); stamp(im, '202' + last, 250, WHITE, W / 2 - j, 310)
    elif 325 <= t < 369:                                    # side by side: a year over each head
        stamp(im, '2026', 170, GREY, W * .275, 440); stamp(im, '2027', 210, GOLD, W * .725, 420, 1 + .07 * k, (255, 90, 10))
    else:
        z = 1 + 1.6 * max(0, 1 - q / .42) ** 2 + .07 * k; stamp(im, 'JACKED', 92, WHITE, W / 2, 150, 1 + (z - 1) * .5); stamp(im, '2027', 250, GOLD, W / 2, 310, z, (255, 90, 10))


def process(a):
    src, dst, f = a; t = f - .5; q = (t - D) / FPB; on = q >= 0; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = math.exp(-3.4 * (q % 1)) if 0 <= q < 27.2 else 0
    age = min(int(t - c) for c in CUTF if t >= c); z = ({0: .42, 1: .16, 2: .05} if on else {0: .10}).get(age, 0) * (t > 1); z = max(z, .34 * max(0, (t - 97) / 8) ** 2 if t < D else 0); n = 20 if z else 12; acc = np.zeros_like(im)
    for i in range(n):
        acc += zoomed(im, 1 + (z or .05 + .08 * k) * i / n)
    im = acc / n if z else im * (1 - EDGE) + acc / n * EDGE
    l = (im @ LW)[..., None]
    if on:
        x = np.clip(l * 1.22, 0, 1); x = x + .85 * x * (1 - x) * (2 * x - .62); im = im * (x / np.maximum(l, 1e-4)); g = (im @ LW)[..., None]; im = g + (im - g) * 1.03; c = .0045 * k; im = np.dstack([zoomed(im[..., 0], 1 + c), im[..., 1], zoomed(im[..., 2], 1 - c)])
    else:
        x = np.clip(l * 1.75, 0, 1); x = x + .6 * x * (1 - x) * (2 * x - .6); im = im * (x / np.maximum(l, 1e-4)); g = (im @ LW)[..., None]; im = (g + (im - g) * .62) * np.float32([1.05, 1.0, .95])
    s = cv2.resize(np.clip(im - (.70 if on else .82), 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(s, (0, 0), 6) * .5 + cv2.GaussianBlur(s, (0, 0), 30) * .8, (W, H)) * (1 + .5 * k); im = im * (1 - (.35 if on else .75) * EDGE ** 1.2)
    fl = .95 * max(0, 1 - q / .55) ** 1.4 if on else .9 * max(0, (t - 101) / 4) ** 2
    im = im + (1 - im) * fl + np.random.default_rng(f).normal(0, .008 if on else .022, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); titles(im, t); im.convert('RGB').save(f'{dst}/{f:04d}.png', compress_level=1); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
