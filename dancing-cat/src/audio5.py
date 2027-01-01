"""Sound for the fifth video: the user's song (build-up, drop, 15 beats) with its drop looped to 27 beats, plus a few quiet effects.
Usage: python audio5.py song.wav out.wav"""
import sys
import numpy as np, soundfile as sf
from scipy import signal

SR, FR = 48000, 48000 // 30; N, DROP, END = 418 * FR, 105 * FR, (105 + 27 * 11) * FR; T0, P = 3.4555, .36275       # first kick and beat length in the user's file; stretched 1 % so a beat is exactly 11 frames
rnd = np.random.default_rng(5); t = lambda s: np.arange(round(s * SR)) / SR; filt = lambda x, f, kind, o=2: signal.sosfilt(signal.butter(o, f, kind, fs=SR, output='sos'), x); mix = np.zeros(N)


def put(x, at, g=1.):
    i = round(at * SR); x = x[:N - i]; mix[i:i + len(x)] += x * g


y, sr = sf.read(sys.argv[1], always_2d=True); y = signal.resample_poly(y.mean(1), SR, sr); assert len(y) / SR > T0 + 15 * P, 'song too short'
y = np.interp(np.arange(round(len(y) * (11 / 30) / P)) * P / (11 / 30), np.arange(len(y)), y); beat, zero = 11 * FR, round(T0 * SR * (11 / 30) / P); xf = round(.004 * SR); ramp = np.linspace(0, 1, xf)
lead = y[max(0, zero - DROP):zero].copy(); song = np.zeros(END); song[DROP - len(lead):DROP] = lead; pos = DROP
for a, b in ((0, 12), (0, 12), (12, 15)):                   # the file's own TikTok boom starts right after beat 15
    q = y[zero + a * beat:zero + b * beat].copy(); q[:xf] *= ramp; q[-xf:] *= ramp[::-1]; song[pos:pos + len(q)] += q; pos += len(q)
pk = np.abs(song).max(); drop = song[DROP:] + .35 * filt(song[DROP:], [45, 120], 'band'); song = np.concatenate([song[:DROP] / pk * .62, np.tanh(drop / np.abs(drop).max() * 1.5) * .82]); mix[:END] = song
# --- effects
sec = lambda f: f / 30
q = t(.55); put(np.sin(2 * np.pi * np.cumsum(190 + 70 * np.sin(2 * np.pi * 7.5 * q) * np.exp(-q * 4) - 90 * q) / SR) * np.exp(-q * 6), sec(56), .16)                                    # the flop
q = t(.8); put(filt(rnd.normal(0, 1, len(q)), [500, 6000], 'band') * (q / .8) ** 3, sec(105) - .8, .10)                                                                          # riser
boom = lambda d: np.sin(2 * np.pi * (36 * t(d) + 4.6 * (1 - np.exp(-t(d) * 16)))) * np.exp(-t(d) * 5); put(boom(.9), sec(105), .38); put(boom(.55), sec(402), .75)
for f, g in ((369, .10), (380, .08), (391, .11), (402, .30), (407, .22), (411, .20)):                                                                                             # fireworks
    q = t(.5); put(filt(rnd.normal(0, 1, len(q)), [120, 1500], 'band') * np.exp(-q * 13) + filt(rnd.normal(0, 1, len(q)), 3500, 'high') * np.exp(-q * 7) * (rnd.random(len(q)) > .985) * 3, sec(f), g)
e = round(.05 * SR); mix[-e:] *= np.linspace(1, 0, e); mix = signal.resample_poly(np.clip(signal.resample_poly(np.tanh(mix * 1.05), 4, 1), -.86, .86), 1, 4) * .80
sf.write(sys.argv[2], np.stack([mix, mix], 1), SR, subtype='PCM_24'); print('%.3f s, drop at %.3f s, music ends %.3f s' % (N / SR, DROP / SR, END / SR))
