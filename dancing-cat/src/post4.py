"""Finishing pass for the fourth video: moody colour story, black & white drop where only red survives, zoom-blur cuts, word-by-word captions.
Usage: python post4.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image
from post import W, H, zoomed, word
from post2 import MX, MY, EDGE

FRAMES, BEATS, DROP, END = 540, 48, 12, 44
CUT = [round(c * FRAMES / BEATS) + 1 for c in (2.5, 4.625, 7.375, 10.125, 12, 16, 19, 20, 24, 27, 28, 32, 36, 40, 44, 46.25)]        # same beats as SHOTS in scene4.py
WHITE, FOOD, RED = (255, 255, 255), (255, 214, 64), (255, 48, 48)
SUBS = [(.06, 'IN', WHITE), (.17, 'THIS', WHITE), (.36, 'TOWN', WHITE), (.95, 'THIS', WHITE), (1.14, 'CAT', WHITE), (1.39, 'HAS', WHITE), (1.62, 'TO', WHITE), (1.77, 'DANCE', WHITE), (2.02, 'FOR', WHITE), (2.18, 'FOOD', FOOD),
        (2.80, '', WHITE), (3.00, 'ITS', WHITE), (3.18, 'BOWL', WHITE), (3.62, 'WAS', WHITE), (3.83, 'EMPTY.', RED), (4.5, '', WHITE)]     # read off the narration waveform


def caption(im, t):
    for t0, s, c in reversed(SUBS):
        if t >= t0 - .02:
            if s:
                w = word(s, 190 if c == WHITE else 240, c); k = 1 + .30 * max(0, 1 - (t - t0 + .02) / .10) ** 2; w = w.resize((round(w.width * k), round(w.height * k)), Image.BICUBIC); im.alpha_composite(w, ((W - w.width) // 2, 1455 - w.height // 2))
            return
    return


def process(a):
    src, dst, f = a; b = (f - .5) * BEATS / FRAMES; q = b - DROP; drop = DROP <= b < END; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = math.exp(-3.4 * (q % 1)) if drop and not (6.667 <= q < 7 or 22.667 <= q < 23) else 0
    age = min([f - c for c in CUT if f >= c] + [99]); z = {0: .55, 1: .20, 2: .06}.get(age, 0) * (1 if drop else .7); n = 22 if z else 16; acc = np.zeros_like(im)
    for i in range(n):
        acc += zoomed(im, 1 + (z or .10 + .07 * k) * i / n)
    im = acc / n if z else im * (1 - EDGE) + acc / n * EDGE
    l = (im @ np.float32([.114, .587, .299]))[..., None]
    if drop:                                                # hard black and white; only things that are truly red keep their colour
        r = im[..., 2:]; red = np.clip(((r - im[..., :2].max(2, keepdims=True)) / np.maximum(r, .06) - .66) / .16, 0, 1); x = 1.10 * (1 - np.exp(-2.35 * np.clip(l - .025, 0, None))); x = np.clip(x + .75 * x * (1 - x) * (2 * x - .70), 0, 1); im = np.repeat(x, 3, 2) * (1 - red) + im * np.float32([.8, .8, 1.25]) * red
        im = np.dstack([zoomed(im[..., 0], 1 + .004 * k), im[..., 1], zoomed(im[..., 2], 1 - .004 * k)])
    else:
        x = np.clip(l * 1.30, 0, 1); im = im * ((x + .5 * x * (1 - x) * (2 * x - .5)) / np.maximum(l, 1e-4)); g = im.mean(2, keepdims=True); im = g + (im - g) * .86
    s = cv2.resize(np.clip(im - (.80 if drop else .68), 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(s, (0, 0), 5) * .45 + cv2.GaussianBlur(s, (0, 0), 24) * .8, (W, H)); im = im * (1 - .55 * EDGE ** 1.3)
    if drop and q < .45:
        im += (1 - im) * .92 * (1 - q / .45) ** 1.5         # one white flash, on the drop only
    im += np.random.default_rng(f).normal(0, .018 if drop else .010, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); caption(im, (f - .5) / 30)
    if drop and q < 1.7:
        w = word('DANCE!', 330, RED).rotate(5, Image.BICUBIC, expand=True); s = 1 + .8 * max(0, 1 - q / .30) ** 2; w = w.resize((round(w.width * s), round(w.height * s)), Image.BICUBIC); w.putalpha(w.getchannel('A').point(lambda v, o=min(1, (1.7 - q) / .5): int(v * o)))
        big = Image.new('RGBA', (W, H)); big.paste(w, ((W - w.width) // 2, 330 - w.height // 2)); im.alpha_composite(big)
    im.convert('RGB').save(f'{dst}/{f:04d}.png', compress_level=1); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
