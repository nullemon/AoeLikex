"""The battle cries. A speech model says the words, this file turns speech into shouting, and many men into one roar.

    python3 tools/voice/shout.py <folder with kokoro-v1.0.onnx, voices-v1.0.bin and config.json> [word ...]
    needs numpy, onnxruntime, pyworld, scipy, ffmpeg. Model: Kokoro-82M (Apache licence), as packed by kokoro-onnx (MIT).

Writes assets/voice/<word>1-3.mp3 (one man each) and <word>_all.mp3 (a line of men). The words, what they mean and where each
is written down: docs/eras.md. The game's side of it: js/cries.js.
"""
import json, os, subprocess, sys
import numpy as np, onnxruntime as ort, pyworld as pw
from scipy.signal import butter, fftconvolve, sosfilt

SR, HERE = 24000, os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'assets', 'voice')
WORDS = {  # as they sound (IPA)
    'tishtha': 'tˈɪʂʈʰə tˈɪʂʈʰə!', 'abhidravata': 'ɐbʰɪdɾˈʌʋətə!', 'grihnita': 'ɡɾɪhɳˈiːtə!', 'hata': 'hˈʌtə hˈʌtə!',
    'edu': 'ˈeɖu ˈeɖu!', 'vidu': 'ʋˈɪɖu ʋˈɪɖu!', 'gir': 'dˈɪh dˈɑːr ɡˈiːr!', 'alala': 'ɑlɑlˈɑː!', 'eleleu': 'ɛlɛlˈɛuː!'}
ANSWERS = {  # spoken, not shouted: when a man is chosen, and when he is sent
    'kim': 'kɪm kɐɾɐʋˈɑːɳɪ?', 'ajna': 'ɑːɡjˈɑːpəjə!', 'gacchami': 'ɡɐʧʰˈɑːmɪ.', 'tatha': 'tɐtʰˈɑː!', 'karomi': 'kɐɾˈoːmɪ.',
    'enna': 'ˈɛnnə pˈɐɳɪ?', 'celvom': 'sˈɛlʋoːm!', 'nandru': 'nˈɐndru!',
    'farman': 'fɐɾmˈɑːn?', 'baram': 'fɐɾmˈɑːn bˈɐɾɐm.', 'ravim': 'ɾɐʋˈiːm!',
    'keleue': 'kˈɛlɛue!', 'tidei': 'tˈi dˈeːi?', 'iomen': 'ˈiːomɛn!', 'estai': 'ˈɛstaɪ tˈauta.'}
HELD = {'alala': .68, 'eleleu': .72}  # long calls rather than words: spoken more slowly
# voice, pitch of the shout in Hz, size of the throat (above 1: a smaller man), speed
MEN = [('hm_omega', 215, 1.0, 1.12), ('hm_psi', 250, 1.05, 1.2), ('am_fenrir', 190, .95, 1.08)]


def say(net, vocab, voices, ipa, voice, speed):
    t = [vocab[c] for c in ipa]
    a = net.run(None, {'tokens': np.array([[0, *t, 0]], np.int64), 'style': voices[voice][len(t)].astype(np.float32).reshape(1, -1), 'speed': np.array([speed], np.float32)})[0].ravel().astype(float)
    loud = np.sqrt(np.convolve(a * a, np.ones(480) / 480, 'same')); on = np.flatnonzero(loud > loud.max() * .05)
    return a[max(0, on[0] - 300):on[-1] + 900]


def shout(a, hz, throat, calm=False):
    """Shouting is higher, sings a wider curve, opens the mouth (more strength at 1 to 4 kHz) and roughens the voice."""
    f0, t = pw.dio(a, SR, f0_floor=60, f0_ceil=400); f0 = pw.stonemask(a, f0, t, SR); sp = pw.cheaptrick(a, f0, t, SR); ap = pw.d4c(a, f0, t, SR)
    n, k = len(f0), np.linspace(0, 1, len(f0)); mid = np.median(f0[f0 > 0]); r = np.random.default_rng(int(hz))
    bend = 1 + .2 * np.sin(np.pi * np.minimum(1, k * 1.15)) - .16 * np.maximum(0, k - .75) / .25  # up into the word, down as the breath ends
    f = np.where(f0 > 0, hz * (np.maximum(f0, 1) / mid) ** .7 * bend * (1 + .012 * r.standard_normal(n)), 0)
    hzs = np.linspace(0, SR / 2, sp.shape[1]); from_ = np.clip(hzs / (throat * 1.06), 0, SR / 2)
    lift = 10 ** (np.interp(hzs, [0, 400, 1000, 2600, 4200, 8000, 12000], [-7, -3, 4, 11, 8, 0, -4]) / 10)
    if calm: lift = lift ** .35; bend = bend ** .3; f = np.where(f0 > 0, hz * np.maximum(f0, 1) / mid, 0)
    sp = np.array([np.interp(from_, hzs, s) for s in sp]) * lift
    if not calm: ap = np.clip(ap + np.interp(hzs, [0, 1500, 5000], [0, .05, .18]), 0, 1)
    # the last vowel is held: its frames are used more slowly
    where = np.interp(np.linspace(0, 1, int(n * (1 if calm else 1.12))), [0, .7, 1], [0, .7 if calm else .78, 1]) * (n - 1); i = np.round(where).astype(int)
    y = pw.synthesize(f[i], sp[i].copy(order='C'), ap[i].copy(order='C'), SR)
    y = sosfilt(butter(2, 160, 'high', fs=SR, output='sos'), y); y /= np.abs(y).max()
    y = np.tanh(y * (1.2 if calm else 2.6)); y[-1200:] *= np.linspace(1, 0, 1200)
    return y / np.abs(y).max()


def field(y, wet, length):
    """Open ground: a short wash of echoes, no hall."""
    r = np.random.default_rng(5); n = int(SR * length); h = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 9 / length)
    h = sosfilt(butter(2, [300, 3500], 'band', fs=SR, output='sos'), h); h /= np.sqrt((h ** 2).sum())
    out = np.concatenate([y, np.zeros(n)]); out[:len(y) + n - 1] += wet * fftconvolve(y, h); return out


def crowd(men, seed):
    r = np.random.default_rng(seed); out = np.zeros(int(max(map(len, men)) * 1.25 + SR * .4))
    for q in range(16):
        y = men[q % len(men)]; y = np.interp(np.arange(0, len(y) - 1, r.uniform(.88, 1.13)), np.arange(len(y)), y); at = int(abs(r.normal(0, .075)) * SR); m = min(len(y), len(out) - at)
        out[at:at + m] += y[:m] * r.uniform(.4, 1)
    return out


def save(name, y):
    y = y / np.abs(y).max() * .9
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '56k', os.path.join(OUT, name + '.mp3')], input=y.astype('<f4').tobytes(), check=True)


if __name__ == '__main__':
    src = sys.argv[1]; vocab = json.load(open(os.path.join(src, 'config.json')))['vocab']; voices = np.load(os.path.join(src, 'voices-v1.0.bin'))
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; net = ort.InferenceSession(os.path.join(src, 'kokoro-v1.0.onnx'), o); os.makedirs(OUT, exist_ok=True)
    for w in sys.argv[2:] or [*WORDS, *ANSWERS]:
        if w in ANSWERS:
            for i, (v, hz, th, sp) in enumerate(MEN): save(f'{w}{i + 1}', field(shout(say(net, vocab, voices, ANSWERS[w], v, sp), hz * .62, th, True), .08, .15))
            print(w, flush=True); continue
        men = [shout(say(net, vocab, voices, WORDS[w], v, sp * HELD.get(w, 1)), hz, th) for v, hz, th, sp in MEN]
        for i, y in enumerate(men): save(f'{w}{i + 1}', field(y, .22, .25))
        save(w + '_all', field(crowd(men, len(w)), .35, .5)); print(w, [round(len(y) / SR, 2) for y in men], flush=True)
