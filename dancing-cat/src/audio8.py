"""Sound for the eighth video: a small piano score written for the story (happy, torn, lonely, hopeful), foley, three spoken lines, 20 beats of the song.
Usage: python audio8.py song.wav voice.wav out.wav      New narration (voice.py) needs new line and word times here and in post8.py (SUBS)."""
import sys
import numpy as np, soundfile as sf
from scipy import signal
from post8 import A, B, C, DROP as DB, END as EB, P, RIP

SR = 48000; N, DROP, END = 27 * SR, round(DB * P * SR), round(EB * P * SR); T0 = 5.0145 - .003     # T0: first kick in the user's file
SONG, VOICE, OUT = sys.argv[1:4]; rnd = np.random.default_rng(8); t = lambda s: np.arange(round(s * SR)) / SR
filt = lambda x, f, kind, o=2: signal.sosfilt(signal.butter(o, f, kind, fs=SR, output='sos'), x); noise = lambda s: rnd.normal(0, 1, round(s * SR)); mix, keys = np.zeros(N), np.zeros(N + 4 * SR)


def put(x, b, g=1., to=None):
    to = mix if to is None else to; i = round(b * P * SR); x = x[:max(0, len(to) - i)]; to[i:i + len(x)] += x * g


def note(m, d=2.2, v=1.):                                   # a soft felt piano
    f = 440 * 2 ** ((m - 69) / 12); q = t(d); x = sum(a * np.sin(2 * np.pi * f * h * (1 + .0003 * h * h) * q + h) * np.exp(-q * (1.1 + .55 * h) * (f / 260) ** .35) for h, a in ((1, 1), (2, .42), (3, .18), (4, .08), (5, .04))); return v * x * np.minimum(1, q / .006) + v * .02 * filt(noise(d), 1800, 'low') * np.exp(-q * 60)


def chord(b, ms, v=1., roll=.06, d=3.):
    for i, m in enumerate(ms):
        put(note(m, d, v), b + i * roll, .16, keys)


# happy, a little clumsy (0 - 13.5)
for i, m in enumerate((67, 71, 74, 79, 76, 74, 71, 74, 72, 76, 79, 84, 83, 79, 76, 74, 67, 71, 74, 79, 78, 79, 81, 83, 84, 86)):
    put(note(m, .9, .9), .5 * i, .15, keys)
for i, m in enumerate((43, 50, 48, 52, 43, 50, 50)):
    put(note(m, 1.6, .8), 2 * i, .16, keys)
# alone (16 - 31), then again and again (31 - 41)
for k, (r, arp) in enumerate(((40, (64, 67, 71, 76)), (36, (64, 67, 72, 76)), (43, (62, 67, 71, 74)), (38, (62, 66, 69, 74)), (40, (64, 67, 71, 79)))):
    b = 16 + 3.1 * k
    if b < 31:
        chord(b, (r, r + 12), .9)
        for j, m in enumerate(arp):
            put(note(m, 2.4, .75), b + .35 + .68 * j, .15, keys)
for k, (r, arp) in enumerate(((40, (64, 71, 76, 79)), (36, (64, 67, 72, 79)), (43, (67, 71, 74, 79)), (38, (66, 69, 74, 81)))):
    b = 31 + 2.5 * k; chord(b, (r, r + 7, r + 12), .9 + .12 * k, .03)
    for j in range(5):
        put(note(arp[j % 4] + (12 if k > 1 and j > 2 else 0), 1.6, .8 + .1 * k), b + .5 * j, .15, keys)
pad = np.zeros(N)
for b0, b1, ms in ((31, 33.5, (52, 59, 64)), (33.5, 36, (48, 55, 64)), (36, 38.5, (55, 62, 67)), (38.5, 41.3, (50, 57, 66))):
    q = t((b1 - b0) * P + .5); x = sum(signal.sawtooth(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * (1 + d) * q) for m in ms for d in (-.003, .003)); put(filt(x, 1100, 'low') * np.minimum(1, q / .5) * np.minimum(1, (q[-1] - q) / .5), b0, .011 + .002 * (b0 - 31), pad)
# the two drawings (68 - 72)
chord(67.9, (43, 55, 62, 67, 71), 1.0, .12, 2.2); chord(69.9, (74, 79, 83), .9, .14, 1.4)
room = noise(1.8) * np.exp(-t(1.8) * 3.6); room[0] = 0; wet = signal.fftconvolve(keys, filt(room, 2600, 'low'))[:len(keys)]; keys = keys + .05 * wet / np.abs(wet).max() * np.abs(keys).max() * 6; mix += keys[:N] * .9 + pad
# ---- foley
def rustle(d, f=(1500, 7000)): return filt(noise(d), f, 'band') * (.4 + .6 * np.abs(filt(noise(d), 18, 'low')) / .03).clip(0, 1.5) * np.sin(np.pi * np.arange(round(d * SR)) / (d * SR)) ** .6
put(rustle(.35), .1, .05); put(rustle(.40), 7.6, .11); rip = filt(noise(.34), [900, 9000], 'band') * (rnd.random(round(.34 * SR)) > .45) * (1 - t(.34) / .34) ** .5; put(rip, RIP - .12, .55); put(rustle(.8), 16.1, .04)
tape = filt(noise(.28), [2200, 9000], 'band') * np.linspace(.3, 1, round(.28 * SR)); put(tape, 19.3, .12); put(tape, 20.0, .09)
boom = lambda f, d, s: np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-t(s) * 30))) / SR) * np.exp(-t(s) * d); put(boom(62, 11, .5), 23.75, .75); put(rustle(.3, (200, 1200)), 22.4, .10)
drops = filt(noise(12 * P + .2), [500, 8000], 'band'); e = np.ones(len(drops)); e[:4000] *= np.linspace(0, 1, 4000); e[-9000:] *= np.linspace(1, 0, 9000); w = round(3 * P * SR); e[w:2 * w] *= .0; put(drops[:round(3.1 * P * SR)], 25, .035); put(drops[:round(2.0 * P * SR)], 31, .028); put(drops[:round(1.62 * P * SR)], 34.625, .035)
for j in range(3):                                          # the judges
    put(rustle(.10), 28.65 + .55 * j, .16); q = t(.30); put(signal.square(2 * np.pi * (150 - 14 * j) * q) * np.exp(-q * 7), 28.75 + .55 * j, .10)
for b in (41.1, 41.45, 42.5, 42.85, 43.65):                # his heart
    put(boom(48, 13, .4), b, .50)
crowd = filt(noise(12.), [400, 2600], 'band') * (1 + .25 * filt(noise(12.), 3, 'low') / .012).clip(.4, 1.6); q = t(12.); put(crowd * np.minimum(1, q / .3) * np.exp(-q * .9), DB, .055); put(crowd[:round(3.2 * SR)] * np.minimum(1, t(3.2) / .25) * np.exp(-t(3.2) * .8), 60, .07); put(crowd[:round(2.4 * SR)] * np.minimum(1, t(2.4) / .1) * (1 - t(2.4) / 2.4) ** 1.2, EB, .10)
clap = filt(noise(.02), [900, 5000], 'band') * np.exp(-t(.02) * 200)
for b in np.sort(rnd.uniform(EB, EB + 5.5, 420)):
    put(clap, b, .06 * (1 - (b - EB) / 6))
q = t(.24); put(np.sin(2 * np.pi * (70 * q + 160 * q * q)) * (q / .24) ** 2.5 + filt(noise(.24), 3000, 'high') * (q / .24) ** 4 * .5, DB - .245 / P, .14)
q = t(.9); put(np.sin(2 * np.pi * (38 * q + 42 * (1 - np.exp(-q * 14)) / 14 * 1.6)) * np.exp(-q * 4.5), DB, .40)
# ---- the song
y, sr = sf.read(SONG, always_2d=True); y = signal.resample_poly(y.mean(1), SR, sr); assert len(y) / SR > T0 + 24 * P, 'song too short'
at = lambda k: round((T0 + k * P) * SR); xf = round(.004 * SR); ramp = np.linspace(0, 1, xf); song = np.zeros(END - DROP); pos = 0
for a, b in ((0, 12), (16, 24)):                            # keeps both of the song's own fills (beats 7 and 23)
    x = y[at(a):at(b)].copy(); x[-xf:] *= ramp[::-1]; x[:xf] *= ramp if a else 1; song[pos:pos + len(x)] += x[:len(song) - pos]; pos += len(x)
song += .55 * filt(song, [42, 115], 'band'); song = np.tanh(song / np.abs(song).max() * 1.7); mix[DROP:END] += song * .80
# ---- his voice; the music steps back while he talks
v, r = sf.read(VOICE); v = filt(signal.resample_poly(v, SR, r), 80, 'high'); v += .25 * filt(v, 2500, 'high'); v = np.tanh(v / np.abs(v).max() * 2.0) * .86
for t0, a, b in ((A, 0, 1.64), (B, 1.66, 2.58), (C, 2.60, 3.62)):
    x = v[round(a * SR):round(b * SR)].copy(); e = round(.02 * SR); x[:e] *= np.linspace(0, 1, e); x[-e:] *= np.linspace(1, 0, e); i = round(t0 * SR); env = np.zeros(N); env[i:i + len(x)] = 1; w = np.ones(round(.06 * SR)); env = np.convolve(env, w / len(w), 'same')
    low = filt(mix, 160, 'low'); mix = low * (1 - .50 * env) + (mix - low) * (1 - .84 * env); alone = np.zeros(N); alone[i:i + len(x)] = x * 1.4; band = lambda s: np.sqrt((filt(s, [300, 4000], 'band')[i:i + len(x)] ** 2).mean()); gap = 20 * np.log10(band(alone) / band(mix)); mix += alone; print('line %.2f-%.2f, %.0f dB above the rest' % (t0, t0 + len(x) / SR, gap)); assert gap > 9, 'the voice drowns in the music'
assert B + .92 <= DB * P + .02, 'the second line runs into the drop'
f = round(.004 * SR); mix[:f] *= np.linspace(0, 1, f); e = round(.35 * SR); mix[-e:] *= np.linspace(1, 0, e); mix = np.tanh(mix * 1.05); mix *= .84 / np.abs(mix).max(); mix = signal.resample_poly(np.clip(signal.resample_poly(mix, 4, 1), -.80, .80), 1, 4) * .76; mix = signal.sosfiltfilt(signal.butter(4, 15500, 'low', fs=SR, output='sos'), mix); sf.write(OUT, np.stack([mix, mix], 1), SR, subtype='PCM_24')
