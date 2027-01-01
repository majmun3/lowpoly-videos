"""Narration in the "in this town" voice. The voice belongs to a friend of the channel owner, who allowed it for these videos: do not use it for anything else.
Makes many takes, keeps the one with the right words that sounds most like the reference clip.
Usage: python voice.py models_dir clip.wav "What he should say." out.wav [takes]
  clip.wav: his voice only (music removed), starting with a clean sentence of about 5 s, 20 s or more in total
  models_dir, all from github.com/k2-fsa/sherpa-onnx releases: pocket/ (sherpa-onnx-pocket-tts-int8-2026-01-26, CC-BY-4.0), whisper/ (sherpa-onnx-whisper-small.en), speaker.onnx (wespeaker_en_voxceleb_resnet34_LM)"""
import re, sys
import librosa, numpy as np, sherpa_onnx as so, soundfile as sf

D, CLIP, TEXT, OUT = sys.argv[1:5]; TAKES = int(sys.argv[5]) if len(sys.argv) > 5 else 20; p, w = D + '/pocket/', D + '/whisper/small.en-'
tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(num_threads=4, pocket=so.OfflineTtsPocketModelConfig(lm_flow=p + 'lm_flow.int8.onnx', lm_main=p + 'lm_main.int8.onnx', encoder=p + 'encoder.onnx', decoder=p + 'decoder.int8.onnx', text_conditioner=p + 'text_conditioner.onnx', vocab_json=p + 'vocab.json', token_scores_json=p + 'token_scores.json'))))
asr = so.OfflineRecognizer.from_whisper(encoder=w + 'encoder.int8.onnx', decoder=w + 'decoder.int8.onnx', tokens=w + 'tokens.txt', num_threads=4, language='en', task='transcribe')
spk = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=D + '/speaker.onnx', num_threads=4)); plain = lambda s: re.sub('[^a-z]+', ' ', s.lower()).strip()


def like(x, sr):
    s = spk.create_stream(); s.accept_waveform(16000, librosa.resample(x, orig_sr=sr, target_sr=16000)); s.input_finished(); v = np.array(spk.compute(s)); return v / np.linalg.norm(v)


def heard(x, sr):
    s = asr.create_stream(); s.accept_waveform(16000, np.pad(librosa.resample(x, orig_sr=sr, target_sr=16000), (4000, 8000))); asr.decode_stream(s); return s.result.text


y, sr = sf.read(CLIP, dtype='float32'); assert y.ndim == 1 and len(y) / sr > 12, 'need a mono clip with more than 12 s of his voice'
him = like(y[5 * sr:], sr); ref = librosa.resample(y[:int(4.75 * sr)], orig_sr=sr, target_sr=24000); best = (0, None, 0)
for k in range(TAKES):
    g = so.GenerationConfig(); g.reference_audio = ref / np.abs(ref).max() * .8; g.reference_sample_rate = 24000; g.num_steps = 5; g.extra = {'seed': str(k)}; r = tts.generate(TEXT, g); x = np.array(r.samples, dtype='f4')
    score = float(like(x, r.sample_rate) @ him); ok = plain(heard(x, r.sample_rate)) == plain(TEXT); print('take %d: %.2f like him, %s' % (k, score, 'right words' if ok else 'wrong words'), flush=True); best = max(best, (score, x, r.sample_rate), key=lambda q: q[0]) if ok else best
assert best[0] > .5, 'no take is close enough: try more takes or a cleaner clip'
sf.write(OUT, best[1], best[2]); print('saved the best take (%.2f)' % best[0])
