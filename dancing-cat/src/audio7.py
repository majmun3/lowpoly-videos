"""Sound for the seventh video: the town's music plays from far away and gets quieter with every missing cat; narrator, pops, wind, the drop.
Usage: python audio7.py song.wav voice.wav out.wav      New narration (voice.py) needs new line and word times here and in post7.py (SUBS)."""
import sys
import numpy as np, soundfile as sf
from scipy import signal
from headcount import CATS, DROP as DB, END as EB, GONE, left
from post7 import A, B, C, D

SR, P = 48000, .375; N, DROP, END = 15 * SR, round(DB * P * SR), round(EB * P * SR); T0 = 5.0145 - .003     # T0: first kick in the user's file
SONG, VOICE, OUT = sys.argv[1:4]; rnd = np.random.default_rng(7); t = lambda s: np.arange(round(s * SR)) / SR
filt = lambda x, f, kind, o=2: signal.sosfilt(signal.butter(o, f, kind, fs=SR, output='sos'), x); noise = lambda s: rnd.normal(0, 1, round(s * SR)); mix = np.zeros(N)


def put(x, at, g=1.):
    i = round(at * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g


y, sr = sf.read(SONG, always_2d=True); y = signal.resample_poly(y.mean(1), SR, sr); assert len(y) / SR > T0 + 24 * P, 'song too short'
at = lambda k: round((T0 + k * P) * SR); xf = round(.004 * SR); ramp = np.linspace(0, 1, xf)
def part(*spans):
    out = []
    for n, (a, b) in enumerate(spans):
        q = y[at(a):at(b)].copy(); q[-xf:] *= ramp[::-1]; q[:xf] *= ramp if n else 1; out.append(q)
    return np.concatenate(out)
song = part((0, 12), (16, 24)); song = song + .55 * filt(song, [42, 115], 'band'); song = np.tanh(song / np.abs(song).max() * 1.7)      # keeps both of the song's own fills
far = lambda x: filt(x / np.abs(x).max(), 750, 'low', 3)
bed = far(part((0, 9))); vol = np.array([(left(i / SR / P) - 1) / (CATS - 1) for i in range(0, len(bed), 480)]).repeat(480)[:len(bed)]; vol = np.convolve(vol, np.ones(4800) / 4800, 'same'); put(bed * vol, 0, .30)                 # the party, one cat less each time
bed = far(part((8, 14))); put(bed, EB * P, .30)
v, r = sf.read(VOICE); v = filt(signal.resample_poly(v, SR, r), 80, 'high'); v += .25 * filt(v, 2500, 'high'); v = np.tanh(v / np.abs(v).max() * 2.0) * .86
for t0, a, b, stop in ((A, 0, 3.08, B), (B, 3.085, 4.08, C), (C, 4.16, 5.14, DROP / SR + .03), (D, 5.17, 7.05, N / SR)):                # the four lines inside the recording
    x = v[round(a * SR):round(b * SR)].copy(); e = round(.02 * SR); x[:e] *= np.linspace(0, 1, e); x[-e:] *= np.linspace(1, 0, e); x = x[:np.flatnonzero(np.abs(x) > .02)[-1] + e]; print('line %.2f-%.2f' % (t0, t0 + len(x) / SR)); assert t0 + len(x) / SR <= stop + .01, 'the line runs into the next one'; put(x, t0, 1.4)
pop = lambda f: np.sin(2 * np.pi * f * t(.12) * (1 + 2.4 * t(.12))) * np.exp(-t(.12) * 36)
for i, b in enumerate(sorted(GONE.values())):
    put(pop(560 - 14 * i), b * P, .24 if i < 3 else .15)
for q in range(1, 12):                                      # and home again, on the drum
    put(pop(300 + 40 * q), (DB + q) * P, .22)
w = filt(noise(2.6), [250, 900], 'band'); e = np.sin(np.pi * np.arange(len(w)) / len(w)) ** .7 * (1 + .4 * np.sin(2 * np.pi * .9 * t(2.6))); put(w * e, 8.0 * P, .075)                                                       # wind in an empty street
q = t(.24); put(np.sin(2 * np.pi * (70 * q + 160 * q * q)) * (q / .24) ** 2.5 + filt(noise(.24), 3000, 'high') * (q / .24) ** 4 * .5, DB * P - .245, .14)
q = t(.9); put(np.sin(2 * np.pi * (38 * q + 42 * (1 - np.exp(-q * 14)) / 14 * 1.6)) * np.exp(-q * 4.5), DB * P, .40); put(filt(noise(.5), 2500, 'high') * np.exp(-t(.5) * 9), DB * P, .12)
put(pop(880), D + 1.53, .25); mix[DROP:END] += song * .80; f = round(.004 * SR); mix[:f] *= np.linspace(0, 1, f); mix[-f:] *= np.linspace(1, 0, f)
mix = np.tanh(mix * 1.05); mix *= .84 / np.abs(mix).max(); mix = signal.resample_poly(np.clip(signal.resample_poly(mix, 4, 1), -.80, .80), 1, 4) * .76; mix = signal.sosfiltfilt(signal.butter(4, 15500, 'low', fs=SR, output='sos'), mix); sf.write(OUT, np.stack([mix, mix], 1), SR, subtype='PCM_24')
