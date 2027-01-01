"""Finishing pass for the second video: fisheye, radial edge blur, defocus cuts, colour -> black & white at the freeze. No text.
Usage: python post2.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from post import W, H, zoomed

FRAMES, BEATS, CUTS = 396, 22, [0, 2, 4, 6, 7, 8, 12, 16, 20]
cut_frames = [round(c * FRAMES / BEATS) + 1 for c in CUTS]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx - W / 2) / (H / 2), (yy - H / 2) / (H / 2); r2 = X * X + Y * Y
k = 1 / (1 + .16)                                                              # barrel distortion, scaled so no border shows
MX, MY = X * (1 + .16 * r2) * k * (H / 2) + W / 2, Y * (1 + .16 * r2) * k * (H / 2) + H / 2
t = np.clip((np.sqrt((X / .62) ** 2 + (Y / 1.0) ** 2) - .62) / .60, 0, 1)[..., None]; EDGE = t * t * (3 - 2 * t); VIG = 1 - .55 * EDGE ** 1.4


def process(a):
    src, dst, f = a; b = (f - .5) * BEATS / FRAMES; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); bw = b >= 7; kick = math.exp(-3.2 * ((b * 2) % 1)) if not 7 <= b < 8 else 0
    age = min([f - c for c in cut_frames if f >= c])                           # frames since the last cut
    acc = np.zeros_like(im); n = 9
    for i in range(n):
        acc += zoomed(im, 1 + (.11 + .06 * kick) * i / n)
    im = im * (1 - EDGE) + acc / n * EDGE
    if age < 2 and f > 2:
        s = (26, 7)[age]; q = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = cv2.resize(cv2.GaussianBlur(q, (0, 0), s), (W, H), interpolation=cv2.INTER_LINEAR)
    l = (im @ np.float32([.114, .587, .299]))[..., None]
    if bw:
        x = np.clip((l - .035) * 1.42, 0, 1); x = x + .85 * x * (1 - x) * (2 * x - .72); im = np.repeat(x, 3, 2)          # punchy newspaper contrast
    else:
        x = np.clip(l * 1.18, 0, 1); im = im * ((x + .5 * x * (1 - x) * (2 * x - .5)) / np.maximum(l, 1e-4)); c = .0015 + .003 * kick; im = np.dstack([zoomed(im[..., 0], 1 + c), im[..., 1], zoomed(im[..., 2], 1 - c)])
    s = cv2.resize(np.clip(im - (.72 if bw else .66), 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(s, (0, 0), 5) * .4 + cv2.GaussianBlur(s, (0, 0), 24) * .7, (W, H))
    im = im * VIG
    if 8 <= b < 8.25:
        im += (1 - im) * .8 * (1 - (b - 8) / .25)
    im += np.random.default_rng(f).normal(0, .022 if bw else .010, (H, W, 1)).astype(np.float32)
    cv2.imwrite(f'{dst}/{f:04d}.png', (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
