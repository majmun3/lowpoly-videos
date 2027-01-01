"""Music for the third video: the dance part of the reference clip (32 beats at 140 BPM), extended to 64 beats on the kick drum.
Usage: python audio3.py reference.wav out.wav"""
import sys
import numpy as np, soundfile as sf
from scipy.signal import resample

SR, P, T0, N = 48000, 60 / 140, 3.8036 - .003, round(823 / 30 * 48000)      # T0: the first kick after the intro's white flash
y, sr = sf.read(sys.argv[1], always_2d=True); assert len(y) / sr > 17.4, 'expected the full reference clip'
at = lambda n: round((T0 + n * P) * sr); xf = round(.006 * sr); ramp = np.linspace(0, 1, xf)[:, None]
END = round(17.42 * sr)                                                       # the clip's own music stops here, 0.1 s before beat 32
parts = [(at(0), at(28)), (at(12), at(16)), (at(0), END)]                     # beats 0-28, the first break again, then the whole thing
out = np.zeros((round(64 * P * sr) + xf, y.shape[1])); pos = 0
for i, (a, b) in enumerate(parts):
    q = y[a:b + xf].copy() if b != END else y[a:b].copy()
    if i:
        q[:xf] *= ramp
    q[-xf:] *= ramp[::-1]; out[pos:pos + len(q)] += q[:len(out) - pos]; pos += b - a
out = resample(out[:round(64 * P * sr)], N); out *= .84 / np.abs(out).max(); out = np.tanh(out * 1.5) / np.tanh(1.5) * .84
sf.write(sys.argv[2], out, SR, subtype='PCM_24'); print('%.3f s' % (N / SR))
