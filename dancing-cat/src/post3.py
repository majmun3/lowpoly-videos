"""Finishing pass for the third video: bright clean grade, soft edge blur, white flash on every cut. No text.
Starts and ends on white, so it joins the white flash of the "In this town..." intro and also loops.
Usage: python post3.py in_dir out_dir [frames ...]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from post import W, H, zoomed
from post2 import MX, MY, EDGE

FRAMES, BEATS = 823, 64
CUT = [round(c * FRAMES / BEATS) + 1 for c in range(0, BEATS + 1, 4)]
AFTER, BEFORE = (1., .80, .50, .24, .08), (.92, .55, .22)                   # flash strength by frames since / until a cut


def process(a):
    src, dst, f = a; b = (f - .5) * BEATS / FRAMES; im = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255; assert im.shape == (H, W, 3)
    im = cv2.remap(im, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 0 if 12 <= b % 16 else math.exp(-3 * (b % 1)); acc = np.zeros_like(im)
    for i in range(7):
        acc += zoomed(im, 1 + (.05 + .035 * k) * i / 7)
    im = im * (1 - EDGE) + acc / 7 * EDGE
    l = (im @ np.float32([.114, .587, .299]))[..., None]; x = np.clip(l * 1.06, 0, 1); im = im * ((x + .30 * x * (1 - x)) / np.maximum(l, 1e-4)); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.10
    s = cv2.resize(np.clip(im - .90, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(s, (0, 0), 14) * .5, (W, H)); im = im * (1 - .10 * EDGE)
    since, until = min(f - c for c in CUT if f >= c), min(c - f for c in CUT if c > f); fl = max(AFTER[since] if since < len(AFTER) else 0, BEFORE[until - 1] if until <= len(BEFORE) else 0)
    im = im + (1 - im) * fl + np.random.default_rng(f).normal(0, .005, (H, W, 1)).astype(np.float32)
    cv2.imwrite(f'{dst}/{f:04d}.png', (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1); fr = [int(a) for a in sys.argv[3:]] or range(1, FRAMES + 1)
    gone = [f for f in fr if not os.path.exists(f'{src}/{f:04d}.png')]; assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(4) as ex:
        print('processed', sum(1 for _ in ex.map(process, [(src, dst, f) for f in fr], chunksize=4)))
