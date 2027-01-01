"""Sound for the fourth video: narrator, night-town foley, the reference song's drop (24 beats) extended to 32, one kibble.
Usage: python audio4.py song.wav kokoro.onnx voices.bin out.wav      New narration needs new word times in post4.py (SUBS)."""
import sys
import numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro

SR, P = 48000, .375; N, DROP, END = 18 * SR, round(12 * P * SR), round(44 * P * SR); T0 = 5.0145 - .003     # T0: first kick in the user's file
SONG, ONNX, VOICES, OUT = sys.argv[1:5]; rnd = np.random.default_rng(4); t = lambda s: np.arange(round(s * SR)) / SR
filt = lambda x, f, kind, o=2: signal.sosfilt(signal.butter(o, f, kind, fs=SR, output='sos'), x)
mix = np.zeros(N)


def put(x, at, g=1.):
    i = round(at * SR); x = x[:N - i]; mix[i:i + len(x)] += x * g


# --- song: beats 0-24, then 8-16 again (the riff repeats every 16 beats). The file's own TikTok boom starts 2 ms after beat 24.
y, sr = sf.read(SONG, always_2d=True); y = signal.resample_poly(y.mean(1), SR, sr); assert len(y) / SR > T0 + 24 * P, 'song too short'
at = lambda k: round((T0 + k * P) * SR); xf = round(.004 * SR); ramp = np.linspace(0, 1, xf); song = np.zeros(END - DROP); pos = 0
for a, b in ((0, 24), (8, 16)):
    q = y[at(a):at(b)].copy(); q[-xf:] *= ramp[::-1]; q[:xf] *= ramp if a else 1; song[pos:pos + len(q)] += q[:len(song) - pos]; pos += len(q)
song += .55 * filt(song, [42, 115], 'band'); song = np.tanh(song / np.abs(song).max() * 1.7)               # heavier, dirtier kick
# --- narrator
k = Kokoro(ONNX, VOICES)
def say(text):
    v, r = k.create(text, voice='bm_lewis', speed=1.15, lang='en-gb'); v = signal.resample_poly(v, SR, r); on = np.flatnonzero(np.abs(v) > .01); v = filt(v[on[0]:on[-1] + 1200], 80, 'high')
    v += .35 * filt(v, 200, 'low'); v = np.tanh(v / np.abs(v).max() * 1.8); return v * .86 / np.abs(v).max()
A, B = say('In this town, this cat has to dance for food.'), say('Its bowl was empty.'); t1 = .06; t2 = t1 + len(A) / SR + .40
put(A, t1, 1.4); put(B, t2, 1.4); print('line 1 %.2f-%.2f, line 2 %.2f-%.2f, drop 4.50' % (t1, t1 + len(A) / SR, t2, t2 + len(B) / SR)); assert t2 + len(B) / SR < 4.42, 'narrator runs into the drop'
# --- foley
wind = filt(rnd.normal(0, 1, N), [180, 650], 'band'); wind *= (1 + .4 * np.sin(2 * np.pi * .3 * np.arange(N) / SR)) * .035; hush = np.ones(N); hush[DROP:END] = 0; put(wind * hush, 0)
q = t(.95); w = filt(rnd.normal(0, 1, len(q)), [300, 2600], 'band') * np.sin(np.pi * q / .95) ** 3; put(w, .10, .16)                          # fly-in whoosh
q = t(.24); put(np.sin(2 * np.pi * (70 * q + 160 * q * q)) * (q / .24) ** 2.5 + filt(rnd.normal(0, 1, len(q)), 3000, 'high') * (q / .24) ** 4 * .5, 4.255, .16)     # intake of breath before the drop
q = t(.9); put(np.sin(2 * np.pi * (38 * q + 42 * (1 - np.exp(-q * 14)) / 14 * 1.6)) * np.exp(-q * 4.5), 4.5, .40); q = t(.5); put(filt(rnd.normal(0, 1, len(q)), 2500, 'high') * np.exp(-q * 9), 4.5, .12)      # impact
ting = lambda f, d: sum(a * np.sin(2 * np.pi * f * m * t(.6)) * np.exp(-t(.6) * d * m ** .5) for m, a in ((1, 1), (2.76, .55), (5.4, .3)))
hit = 45.25 * P; put(ting(2350, 13), hit, .30); put(ting(2480, 22), hit + .175, .13); put(ting(2420, 30), hit + .30, .06)                    # one kibble, three bounces
mix[DROP:END] += song * .80
f = round(.004 * SR); mix[:f] *= np.linspace(0, 1, f); mix[-f:] *= np.linspace(1, 0, f); mix = np.tanh(mix * 1.05) / np.tanh(1.05); mix = signal.resample_poly(np.clip(signal.resample_poly(mix, 4, 1), -.93, .93), 1, 4) * .60      # clip between samples too, then leave room: loud square kicks overshoot when a phone app re-compresses them
sf.write(OUT, np.stack([mix, mix], 1), SR, subtype='PCM_24'); sf.write(OUT.replace('.wav', '_vo.wav'), np.concatenate([np.zeros(round(t1 * SR)), A, np.zeros(round(.40 * SR)), B]), SR)
