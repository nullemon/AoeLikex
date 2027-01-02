"""The narrators of version 7.   python voices.py <folder with the models> <out folder> <voice>      -> out/<voice>/NN.wav (48 kHz, one channel) and lines.json
commander, fighter, queen: Supertonic 3 (made-up voices of the model, MIT code, open weights).  own: the owner's voice, made by Pocket TTS (CC-BY 4.0) from the recording the owner gave for this film; the recording itself is not in the repository.
Several takes of every line; a take counts only when a speech recogniser (Whisper small) writes the same words; of those the one with the most life (melody, brightness) is kept."""
import sys, os, json, re, numpy as np, sherpa_onnx as so, soundfile as sf
from math import gcd
from scipy.signal import resample_poly, butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cut7 import WORDS
M, OUT, V = sys.argv[1:4]; KIND = dict(commander=('super', 6, .86), fighter=('super', 5, .9), queen=('super', 1, .9), own=('pocket', OUT + '/../me.wav', 1.))[V]; SR = 48000; TAKES = int(os.environ.get('TAKES', 5))
d = lambda n: f'{M}/{n}/{n}/'
if KIND[0] == 'super':
    q = d('sherpa-onnx-supertonic-3-tts-int8-2026-05-11'); E = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=q + 'duration_predictor.int8.onnx', text_encoder=q + 'text_encoder.int8.onnx', vector_estimator=q + 'vector_estimator.int8.onnx', vocoder=q + 'vocoder.int8.onnx', tts_json=q + 'tts.json', unicode_indexer=q + 'unicode_indexer.bin', voice_style=q + 'voice.bin'), num_threads=1)))
else:
    q = d('sherpa-onnx-pocket-tts-2026-01-26'); E = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=q + 'lm_flow.onnx', lm_main=q + 'lm_main.onnx', encoder=q + 'encoder.onnx', decoder=q + 'decoder.onnx', text_conditioner=q + 'text_conditioner.onnx', vocab_json=q + 'vocab.json', token_scores_json=q + 'token_scores.json'), num_threads=1)))
q = d('sherpa-onnx-whisper-small.en'); R = so.OfflineRecognizer.from_whisper(encoder=q + 'small.en-encoder.int8.onnx', decoder=q + 'small.en-decoder.int8.onnx', tokens=q + 'small.en-tokens.txt', num_threads=1)
RS = lambda y, a, b: resample_poly(y, b // gcd(a, b), a // gcd(a, b))
def hear(y, sr): s = R.create_stream(); s.accept_waveform(16000, np.pad(RS(y, sr, 16000), (4000, 9000)).astype('f4')); R.decode_stream(s); return s.result.text.strip()
plain = lambda t: re.sub('[^a-z0-9]', '', t.lower().replace('sixteen', '16').replace('sixty-nine', '69').replace("they're", 'they are'))
def melody(y, sr):
    o = []; n = int(.04 * sr); lim = np.sqrt(np.mean(y * y)) * .35
    for i in range(0, len(y) - 2 * n, int(.01 * sr)):
        w = y[i:i + 2 * n] * np.hanning(2 * n)
        if np.sqrt(np.mean(w * w)) < lim: continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2); lo, hi = int(sr / 420), int(sr / 65); k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]: o.append(12 * np.log2(sr / k))
    return np.array(o) if o else np.zeros(1)
def life(y, sr): f = melody(y, sr); S = np.abs(np.fft.rfft(y)) ** 2; q = np.fft.rfftfreq(len(y), 1 / sr); v = float(np.std(f)); return min(v, 4.5) - max(0., v - 5) + .35 * float(10 * np.log10(S[(q > 1000) & (q < 4000)].sum() / S[(q > 80) & (q < 1000)].sum())), float(np.median(f)), float(np.std(f))
def speak(text, k):
    g = so.GenerationConfig(); g.speed = KIND[2] * (1, .97, 1.03, .94, 1.06)[k % 5]; g.num_steps = 14 if KIND[0] == 'super' else 5
    if KIND[0] == 'super': g.sid = KIND[1]; g.extra = {'lang': 'en'}
    else:
        r, sr = sf.read(KIND[1]); g.reference_audio = r[:int(12 * sr)].astype('f4'); g.reference_sample_rate = sr; g.silence_scale = .2; g.extra = {'temperature': str(.8 + .1 * (k % 3)), 'seed': str(k + 1)}
    o = E.generate(text, g); return np.array(o.samples, float), o.sample_rate
def polish(y):      # nearer and harder: no rumble, bright, close pressed, a thin lower voice under it
    f = lambda a, b, x: sosfiltfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    y = f(75, 15000, y); y = y + .55 * f(2200, 5200, y); e = np.sqrt(np.convolve(y * y, np.ones(1440) / 1440, 'same')) + 1e-5; y = y * (e / e.max() + .05) ** -.38; y = y / np.abs(y).max(); y = np.tanh(2.1 * y) / np.tanh(2.1); return y / np.abs(y).max() * .8
os.makedirs(f'{OUT}/{V}', exist_ok=True); book = []
for k, t in enumerate(WORDS):
    best = None; last = ''
    for n in range(TAKES + 5):
        if n >= TAKES and best: break
        y, sr = speak(t.replace('Wishlist', 'Wish list') if V == 'own' else t, n); e = np.sqrt(np.convolve(y * y, np.ones(240) / 240, 'same')); on = np.flatnonzero(e > e.max() * .035); y = y[max(0, on[0] - 120):on[-1] + 900]; last = hear(y, sr)
        if plain(last) != plain(t) or not .25 < len(y) / sr < 2.6: continue
        L = life(y, sr)
        if plain(hear(polish(RS(y, sr, SR)), SR)) != plain(t): continue
        if best is None or L[0] > best[1][0]: best = (y, L, last, n)
    if best is None: print('NO CLEAR TAKE', t, '| heard:', last, flush=True); best = (y, life(y, sr), 'NOT CLEAR: ' + last, n)
    y = polish(RS(best[0], sr, SR)); y[:200] *= np.linspace(0, 1, 200); y[-1200:] *= np.linspace(1, 0, 1200); sf.write(f'{OUT}/{V}/{k:02d}.wav', y.astype('f4'), SR); m = re.sub(r'\s+', ' ', hear(y, SR)); book.append(dict(text=t, heard=m, sec=round(len(y) / SR, 2), pitch=round(float(2 ** (best[1][1] / 12))), melody=round(best[1][2], 1), take=best[3])); print(V, book[-1], flush=True)
json.dump(book, open(f'{OUT}/{V}/lines.json', 'w'), indent=1)
