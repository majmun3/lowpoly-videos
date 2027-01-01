"""Finishing pass for the seventh video: the town loses its colour with every cat that goes and gets it back with every cat that returns. Counter on top, captions below.
Usage: python post7.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image
from headcount import BEATS, CATS, CUTS, DROP, END, FRAMES, left
from post import W, H
from post import zoomed, word
from post2 import MX, MY, EDGE
from post6 import put, WHITE, GOLD, PINK

CUT = [math.ceil(c * FRAMES / BEATS + .5 - 1e-6) for c in CUTS[1:]]
A, B, C, D = .05, 3.17, 4.22, 12.85                         # the four spoken lines start here; word times read off voice/last_cat.wav
GREEN, RED = (96, 235, 110), (255, 70, 60)
SUBS = [(A + t, s, z, c) for t, s, z, c in ((0, 'IN', 190, WHITE), (.11, 'THIS', 190, WHITE), (.32, 'TOWN', 190, WHITE), (.72, 'EVERY', 190, WHITE), (.98, 'TIME', 190, WHITE), (1.17, 'YOU', 190, WHITE), (1.31, 'SCROLL', 230, GOLD), (1.72, 'A', 190, WHITE), (1.85, 'CAT', 190, WHITE), (2.18, 'DISAPPEARS!', 205, RED))] + \
       [(B + t, s, z, c) for t, s, z, c in ((0, "THERE'S", 190, WHITE), (.17, 'ONLY', 190, WHITE), (.36, 'ONE', 190, WHITE), (.62, 'LEFT', 230, PINK))] + [(C + t, s, z, c) for t, s, z, c in ((0, 'PLEASE', 190, WHITE), (.32, "DON'T", 190, WHITE), (.47, 'SCROLL!', 230, PINK), (1.02, '', 0, WHITE))] + \
       [(D + t, s, z, c) for t, s, z, c in ((0, 'FOLLOW', 240, GOLD), (.51, 'AND', 190, WHITE), (.60, 'ONE', 190, WHITE), (.75, 'MORE', 190, WHITE), (1.02, 'CAT', 190, WHITE), (1.28, 'COMES', 190, WHITE), (1.53, 'HOME!', 240, GOLD))]


def titles(im, t, b):
    n = left(b); j = next((j for j in range(1, 7) if left(max(0, b - j * BEATS / FRAMES)) != n), 9); pop = max(0, 1 - j / 5); home = b >= (D + 1.53) / .375; c = PINK if n == 1 else GREEN if b >= DROP and (pop or b >= 26) else RED if pop else WHITE
    put(im, word('CATS LEFT' if b < DROP else 'CATS IN TOWN', 88, WHITE), W / 2, 158); put(im, word(f'{n} + YOU' if home else str(n), 195 if home else 235, GOLD if home else c), W / 2, 345, 1 + .28 * pop + (.35 * max(0, 1 - (t - D - 1.53) / .12) if home else 0))
    for t0, s, size, col in reversed(SUBS):
        if t >= t0 - .02:
            if s:
                put(im, word(s, size, col), W / 2, 1455, 1 + .30 * max(0, 1 - (t - t0 + .02) / .10) ** 2)
            return


def process(a):
    src, dst, f = a; b = (f - .5) * BEATS / FRAMES; q = b - DROP; drop = DROP <= b < END; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = math.exp(-3.4 * (q % 1)) if drop and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
    age = min([f - c for c in CUT if f >= c] + [99]); z = {0: .48, 1: .17, 2: .05}.get(age, 0) * (1 if drop else .45); n = 22 if z else 14; acc = np.zeros_like(im)
    for i in range(n):
        acc += zoomed(im, 1 + (z or .05 + .08 * k) * i / n)
    im = acc / n if z else im * (1 - EDGE) + acc / n * EDGE
    joy = np.mean([((left(max(0, b - d)) - 1) / (CATS - 1)) for d in np.linspace(0, .7, 8)]) ** .75; joy = 0. if 8.5 <= b < DROP else joy                # 0 = alone, 1 = everybody home
    lin = im ** 2.2; hi = lin.max(2, keepdims=True); pink = np.clip(((hi - lin.min(2, keepdims=True)) / np.maximum(hi, 1e-4) - .72) / .1, 0, 1) * np.clip(((lin[..., :1] - lin[..., 1:2]) / np.maximum(lin[..., 2:], 1e-4) - .08) / .08, 0, 1) * (lin[..., 2:] >= hi - 1e-6)      # his mask never fades
    l = (im @ np.float32([.114, .587, .299]))[..., None]; x = np.clip(l * (.80 + .30 * joy), 0, 1); x = x + (.75 - .15 * joy) * x * (1 - x) * (2 * x - .75 + .20 * joy); s = .06 + 1.10 * joy; s = s + (1.15 - s) * pink
    im = (l + (im - l) * s) * (x / np.maximum(l, 1e-4)); im = im * (1 + (1 - joy) * np.float32([.05, 0, -.03]))
    g = cv2.resize(np.clip(im - .82, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(g, (0, 0), 5) * .4 + cv2.GaussianBlur(g, (0, 0), 24) * .6, (W, H)); im = im * (1 - (.30 + .40 * (1 - joy)) * EDGE ** 1.3)
    if drop and q < .45:
        im += (1 - im) * .92 * (1 - q / .45) ** 1.5         # one white flash, on the drop only
    im += np.random.default_rng(f).normal(0, .006 + .010 * (1 - joy), (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); titles(im, (f - .5) / 30, b); im.convert('RGB').save(f'{dst}/{f:04d}.png', compress_level=1); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
