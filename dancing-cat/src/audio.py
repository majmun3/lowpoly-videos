"""Soundtrack: the user's song (cut so the drop lands on beat 8) + deadpan documentary narrator.
Usage: python audio.py song.wav kokoro.onnx voices.bin out_dir
Writes narration.wav and mix.wav. New narration text also needs new word times in post.py (SUBS)."""
import sys
import numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro

SONG, ONNX, VOICES, OUT = sys.argv[1:5]
SR, FPS, FRAMES = 48000, 30, 427
N = round(FRAMES / FPS * SR)
BPM, START = 135.05, 4.2418                       # measured: beat 0 of the cut; the drop is 8 beats later
VO_AT = 0.10                                      # seconds: the narrator starts immediately

y, sr = sf.read(SONG, always_2d=True); assert len(y) / sr > START + 32 * 60 / BPM, 'song too short for the cut'
cut = y[round(START * sr): round((START + 32 * 60 / BPM) * sr)]
song = signal.resample(cut, N)                    # +0.1 % so exactly 32 beats fill 427 frames: picture, sound and loop agree

TEXT = "In this world, there's a cat... that can't stop dancing."
k = Kokoro(ONNX, VOICES); vo, vsr = k.create(TEXT, voice='bm_lewis', speed=.98, lang='en-gb')
vo = signal.resample_poly(vo, SR, vsr); on = np.flatnonzero(np.abs(vo) > .01); vo = vo[on[0]: on[-1] + 1200]
sos = signal.butter(2, 80, 'high', fs=SR, output='sos'); vo = signal.sosfilt(sos, vo)
vo += .35 * signal.sosfilt(signal.butter(2, 200, 'low', fs=SR, output='sos'), vo)          # chesty broadcast tone
vo = np.tanh(vo / np.abs(vo).max() * 1.8); vo *= .80 / np.abs(vo).max()
sf.write(f'{OUT}/narration.wav', vo, SR)
print('narration %.2fs, drop at %.2fs' % (len(vo) / SR, 8 * FRAMES / FPS / 32))

i0 = round(VO_AT * SR); track = np.zeros(N); track[i0:i0 + len(vo)] = vo
env = np.convolve((np.abs(track) > .02).astype(float), np.ones(SR // 5) / (SR // 5), 'same').clip(0, 1) ** .5
mix = song * (1 - .45 * env)[:, None] * .92 + np.stack([track, track], 1) * .95
f = round(.004 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; mix[-f:] *= np.linspace(1, 0, f)[:, None]       # click-free loop point
mix = np.tanh(mix * 1.05) / np.tanh(1.05); mix *= .89 / np.abs(mix).max()
sf.write(f'{OUT}/mix.wav', mix, SR, subtype='PCM_24')
