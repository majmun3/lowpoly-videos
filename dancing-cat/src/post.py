"""Finishing pass on the rendered frames: grade, bloom, impact zoom/flash/colour split, grain, subtitles.
Usage: python post.py main_dir crowd_dir out_dir [first-last]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, FRAMES, BEATS = 1080, 1920, 30, 427, 32
FONT = ROOT + '/fonts/Anton-Regular.ttf'
VO = 0.10                                    # narrator start; word times below are read off the narration waveform
ACCENT, WHITE = (196, 255, 60), (255, 255, 255)
SUBS = [(0.76, [[('IN', .00, 156, WHITE), ('THIS', .13, 156, WHITE), ('WORLD,', .38, 156, WHITE)]]),
        (1.93, [[("THERE'S", .78, 156, WHITE), ('A', 1.0, 156, WHITE), ('CAT', 1.17, 206, ACCENT)]]),
        (3.42, [[('THAT', 1.95, 132, WHITE), ("CAN'T", 2.14, 132, WHITE), ('STOP', 2.42, 132, WHITE)], [('DANCING.', 2.76, 205, ACCENT)]])]
IMPACT = {8: 1.0, 12: .45, 16: .35, 22.75: .85, 24: .55, 27: .5, 29: .3, 31: .4}      # beats with a flash / zoom-blur accent


def word(text, size, color):
    f = ImageFont.truetype(FONT, size); s = max(8, size // 13); l, t, r, b = f.getbbox(text, stroke_width=s)
    im = Image.new('RGBA', (r - l + 24, b - t + 24)); d = ImageDraw.Draw(im)
    d.text((12 - l + 6, 12 - t + 8), text, font=f, fill=(0, 0, 0, 150), stroke_width=s, stroke_fill=(0, 0, 0, 150))      # soft offset shadow
    d.text((12 - l, 12 - t), text, font=f, fill=color + (255,), stroke_width=s, stroke_fill=(0, 0, 0, 255)); return im


def subtitles(im, t):
    t -= VO
    for end, lines in SUBS:
        if t < end:
            y = 290 if len(lines) == 1 else 160
            for ln in lines:
                ws = [word(w, s, c) for w, _, s, c in ln]; gap = 4; x = (W - sum(w.width for w in ws) - gap * (len(ws) - 1)) / 2; hm = max(w.height for w in ws)
                for w, (_, t0, _, _) in zip(ws, ln):
                    if t >= t0 - .02:
                        k = 1 + .28 * max(0, 1 - (t - t0 + .02) / .11) ** 2; q = w.resize((round(w.width * k), round(w.height * k)), Image.BICUBIC) if k > 1.004 else w
                        im.alpha_composite(q, (max(0, round(x + w.width / 2 - q.width / 2)), max(0, round(y + (hm - w.height) / 2 + w.height / 2 - q.height / 2))))
                    x += w.width + gap
                y += hm - 6
            return


def zoomed(a, s):
    M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * .56 * (1 - s)]]); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - .50 * np.clip(((xx / W - .5) / .78) ** 2 + ((yy / H - .52) / .78) ** 2, 0, 1)[..., None] ** 1.3


def process(args):
    src, crd, dst, f = args
    b = (f - .5) * BEATS / FRAMES; a = cv2.imread(f'{src}/{f:04d}.png').astype(np.float32) / 255
    c = cv2.imread(f'{crd}/{f:04d}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; assert a.shape == (H, W, 3) and c.shape == (H, W, 4), (a.shape, c.shape)
    a = a * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]                                        # ravers go behind the cat (he is cut out of their layer)
    imp = max([v * math.exp(-5.5 * (b - h)) for h, v in IMPACT.items() if b >= h] + [0])
    since = min([b - h for h in IMPACT if b >= h] + [9])
    # impact zoom blur (first ~3 frames), then colour split
    if imp > .12 and since < .26:
        acc = np.zeros_like(a); n = 7
        for k in range(n):
            acc += zoomed(a, 1 + imp * .075 * k / n)
        a = acc / n
    k = .0012 + .010 * imp
    a = np.dstack([zoomed(a[..., 0], 1 + k), a[..., 1], zoomed(a[..., 2], 1 - k)])            # BGR: blue out, red in
    # grade
    a = np.clip(a, 0, 1.5); l = a @ np.float32([.114, .587, .299]); x = np.clip(l * (1.12 + .16 * max(0, min(1, 8 - b, 1) if b < 8 else (b - 31.2) / .8)), 0, 1)   # contrast on brightness only: the fur keeps the sheet's hue
    a *= ((x + .55 * x * (1 - x) * (2 * x - .55)) / np.maximum(l, 1e-4))[..., None]
    # bloom
    s = cv2.resize(np.clip(a - .66, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(s, (0, 0), 4) * .55 + cv2.GaussianBlur(s, (0, 0), 15) * .75 + cv2.GaussianBlur(s, (0, 0), 44) * .55
    a = a + cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR) * (1 + .5 * imp)
    a *= VIG
    if since < .30 and imp > .3:                                                              # short soft flash on the biggest hits only
        a += (1 - a) * .62 * imp ** 2 * (1 - since / .30)
    a += np.random.default_rng(f).normal(0, .011, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(cv2.cvtColor((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA')
    subtitles(im, (f - .5) / FPS); im.convert('RGB').save(f'{dst}/{f:04d}.png', compress_level=1); return f


if __name__ == '__main__':
    src, crd, dst = sys.argv[1:4]; os.makedirs(dst, exist_ok=True); cv2.setNumThreads(1)
    lo, hi = map(int, (sys.argv[4] if len(sys.argv) > 4 else f'1-{FRAMES}').split('-'))
    todo = [(src, crd, dst, f) for f in range(lo, hi + 1)]; gone = [f'{d}/{f}' for *_, f in todo for d in (src, crd) if not os.path.exists(f'{d}/{f:04d}.png')]
    assert not gone, f'missing frames would shift the picture off the beat: {gone[:10]}'
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        n = sum(1 for _ in ex.map(process, todo, chunksize=4))
    print('processed', n)
