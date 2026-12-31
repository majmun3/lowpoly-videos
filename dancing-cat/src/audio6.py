"""Sound for the sixth video: narrator, New Year's Eve, 20 beats of the "dance for food" song, a biceps that gives up.
Usage: python audio6.py song.wav kokoro.onnx voices.bin out.wav      New narration needs new word times in post6.py (SUBS)."""
import sys
import numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
from post6 import KEEP, shown

SR, P = 48000, .375; N = len(KEEP) * SR // 30; CUTOUT = 450 - len(KEEP); DROP, END = (round((b * P - CUTOUT / 30) * SR) for b in (14, 34)); T0 = 5.0145 - .003     # T0: first kick in the user's file
SONG, ONNX, VOICES, OUT = sys.argv[1:5]; rnd = np.random.default_rng(6); t = lambda s: np.arange(round(s * SR)) / SR
filt = lambda x, f, kind, o=2: signal.sosfilt(signal.butter(o, f, kind, fs=SR, output='sos'), x); noise = lambda s: rnd.normal(0, 1, round(s * SR)); mix = np.zeros(N)


def put(x, at, g=1.):
    i = round(at * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g


y, sr = sf.read(SONG, always_2d=True); y = signal.resample_poly(y.mean(1), SR, sr); assert len(y) / SR > T0 + 24 * P, 'song too short'
at = lambda k: round((T0 + k * P) * SR); xf = round(.004 * SR); ramp = np.linspace(0, 1, xf); song = np.zeros(END - DROP); pos = 0
for a, b in ((0, 12), (16, 24)):                            # keeps both of the song's own fills (beats 7 and 23)
    q = y[at(a):at(b)].copy(); q[-xf:] *= ramp[::-1]; q[:xf] *= ramp if a else 1; song[pos:pos + len(q)] += q[:len(song) - pos]; pos += len(q)
song += .55 * filt(song, [42, 115], 'band'); song = np.tanh(song / np.abs(song).max() * 1.7)
k = Kokoro(ONNX, VOICES); FAST = 1.35                       # sped up like a tape: quicker and higher, the "in this town" sound
def say(text, speed):
    v, r = k.create(text, voice='am_fenrir', speed=speed, lang='en-us'); v = signal.resample(v, round(len(v) / FAST * SR / r)); on = np.flatnonzero(np.abs(v) > .01); v = filt(v[on[0]:on[-1] + 1200], 80, 'high')
    v += .35 * filt(v, 2500, 'high'); v = np.tanh(v / np.abs(v).max() * 2.4); return v * .86 / np.abs(v).max()
tail = shown(37.8); LINES = ((.05, 'In this town, everyone gets jacked at midnight!', 1.0), (2.08, 'But this cat fell asleep!', .95), (3.10, 'He danced anyway!', 1.0), (tail, 'Maybe next year.', .95))
for (t0, text, speed), stop in zip(LINES, (2.0, 3.05, DROP / SR + .02, N / SR)):
    v = say(text, speed); put(v, t0, 1.4); print('%-50s %.2f-%.2f' % (text, t0, t0 + len(v) / SR)); assert t0 + len(v) / SR <= stop, 'the line runs into the next one'
# --- the night: rockets, pops, the clock, a snore
rocket = lambda: filt(noise(.6), [90, 900], 'band') * np.exp(-t(.6) * 10) + filt(noise(.6), 3500, 'high') * np.exp(-t(.6) * 6) * (rnd.random(round(.6 * SR)) > .985) * 2.5
for b, g in ((0, .16), (.9, .10), (1.7, .10), (2.7, .10), (3.6, .09), (5.0, .14), (5.7, .16), (6.6, .13), (7.1, .12), (12, .09), (12.9, .10), (34.4, .13), (35.8, .10), (37.6, .13), (38.7, .11)):
    put(rocket(), shown(b), g)
for i in range(9):                                          # one pop per cat
    q = t(.13); put(np.sin(2 * np.pi * (320 + 45 * i) * q * (1 + 2.2 * q)) * np.exp(-q * 34), shown(4.75) + .085 * i * P, .20)
bell = sum(a * np.sin(2 * np.pi * 196 * m * t(2.2)) * np.exp(-t(2.2) * d) for m, a, d in ((.5, .6, 1.4), (1, 1, 1.8), (1.19, .6, 2.4), (1.5, .4, 2.8), (2, .5, 3.2), (2.74, .25, 4.5))); put(bell, shown(6.3), .10)
q = t(1.0); snore = filt(noise(1.0), [110, 700], 'band') * (.5 + .5 * signal.sawtooth(2 * np.pi * 27 * q)) * np.sin(np.pi * q) ** 1.5; put(snore, shown(8), .16)
q = t(.24); put(np.sin(2 * np.pi * (70 * q + 160 * q * q)) * (q / .24) ** 2.5 + filt(noise(.24), 3000, 'high') * (q / .24) ** 4 * .5, DROP / SR - .245, .16)
q = t(.9); put(np.sin(2 * np.pi * (38 * q + 42 * (1 - np.exp(-q * 14)) / 14 * 1.6)) * np.exp(-q * 4.5), DROP / SR, .40); put(filt(noise(.5), 2500, 'high') * np.exp(-t(.5) * 9), DROP / SR, .12)
q = t(.7); put(np.sin(2 * np.pi * np.cumsum(200 + 80 * np.sin(2 * np.pi * 7 * q) * np.exp(-q * 3.5) - 90 * q) / SR) * np.exp(-q * 5), shown(35.6), .30)                                 # the biceps
mix[DROP:END] += song * .80; f = round(.004 * SR); mix[:f] *= np.linspace(0, 1, f); mix[-f:] *= np.linspace(1, 0, f)
mix = np.tanh(mix * 1.05); mix *= .84 / np.abs(mix).max(); mix = signal.resample_poly(np.clip(signal.resample_poly(mix, 4, 1), -.80, .80), 1, 4) * .76; mix = signal.sosfiltfilt(signal.butter(4, 15500, 'low', fs=SR, output='sos'), mix); sf.write(OUT, np.stack([mix, mix], 1), SR, subtype='PCM_24')
