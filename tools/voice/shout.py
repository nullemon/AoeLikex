"""The battle cries. A speech model says the words, this file turns speech into shouting, and many men into one roar.

    python3 tools/voice/shout.py <folder with kokoro-v1.0.onnx, voices-v1.0.bin and config.json> [word ...]
    needs numpy, onnxruntime, pyworld, scipy, ffmpeg. Model: Kokoro-82M (Apache licence), as packed by kokoro-onnx (MIT).

Writes assets/voice/<word>0-3.mp3 (one man each, 0 a king) and <word>_all.mp3 (a line of men). The words, what they mean and where each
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
# Each people has its own men: (voice or blend of two, pitch of the shout in Hz, size of the throat (above 1: a smaller man), speed). Number 0 is the king.
INDIA = [('am_onyx+hm_omega', 172, .9, .95), ('hm_omega', 215, 1.0, 1.12), ('hm_psi', 250, 1.05, 1.2), ('hm_psi+am_fenrir', 196, .95, 1.08)]
CAST = {'north': INDIA, 'tamil': [('hm_psi+am_onyx', 175, .92, 1.0), ('hm_psi+am_michael', 228, 1.03, 1.14), ('hm_omega+am_adam', 205, .97, 1.1), ('hm_psi', 262, 1.08, 1.2)],
    'persian': [('bm_george+hm_omega', 168, .9, .95), ('bm_george+im_nicola', 205, .96, 1.08), ('im_nicola+hm_omega', 232, 1.03, 1.12), ('am_fenrir+hm_psi', 190, .93, 1.05)],
    'greek': [('em_alex+am_onyx', 185, .94, 1.0), ('em_alex', 222, 1.0, 1.1), ('im_nicola', 240, 1.05, 1.14), ('em_alex+am_fenrir', 200, .95, 1.06)]}
PEOPLE = {'edu': 'tamil', 'vidu': 'tamil', 'enna': 'tamil', 'celvom': 'tamil', 'nandru': 'tamil', 'gir': 'persian', 'farman': 'persian', 'baram': 'persian', 'ravim': 'persian',
    'alala': 'greek', 'eleleu': 'greek', 'keleue': 'greek', 'tidei': 'greek', 'iomen': 'greek', 'estai': 'greek'}

# women of the village: files 4 to 6 of the words that villagers use
WOMEN = [('hf_alpha', 0, 1.0, 1.02), ('hf_beta', 0, 1.0, 1.10), ('hf_alpha+hf_beta', 0, 1.05, 1.0)]
HERS = ('kim', 'ajna', 'gacchami', 'tatha', 'karomi')


def say(net, vocab, voices, ipa, voice, speed):
    t = [vocab[c] for c in ipa]
    a = net.run(None, {'tokens': np.array([[0, *t, 0]], np.int64), 'style': np.mean([voices[v][len(t)] for v in voice.split('+')], 0).astype(np.float32).reshape(1, -1), 'speed': np.array([speed], np.float32)})[0].ravel().astype(float)
    loud = np.sqrt(np.convolve(a * a, np.ones(480) / 480, 'same')); on = np.flatnonzero(loud > loud.max() * .05)
    return a[max(0, on[0] - 300):on[-1] + 900]


def speak(a, throat, king):
    """An answer: the voice as it is, only the man's size changed (the tape run a little faster or slower), a chest behind it, a firm level."""
    y = np.interp(np.arange(0, len(a) - 1, throat ** .7), np.arange(len(a)), a)
    y = sosfilt(butter(2, 80, 'high', fs=SR, output='sos'), y); y /= np.abs(y).max()
    y = y + (.35 if king else .15) * sosfilt(butter(1, 260, 'low', fs=SR, output='sos'), y) + .35 * sosfilt(butter(1, [1800, 5000], 'band', fs=SR, output='sos'), y)
    env = np.sqrt(np.maximum(1e-6, sosfilt(butter(1, 12, fs=SR, output='sos'), y * y))); y = y * (env / env.max() + .15) ** -.35  # soft ends stay clear among blows
    y = np.tanh(1.5 * y / np.abs(y).max()); k = 700; y[:120] *= np.linspace(0, 1, 120); y[-k:] *= np.linspace(1, 0, k)
    return y


def shout(a, hz, throat):
    """Shouting is higher, sings a wider curve, opens the mouth (more strength at 1 to 4 kHz) and roughens the voice."""
    f0, t = pw.dio(a, SR, f0_floor=60, f0_ceil=400); f0 = pw.stonemask(a, f0, t, SR); sp = pw.cheaptrick(a, f0, t, SR); ap = pw.d4c(a, f0, t, SR)
    n, k = len(f0), np.linspace(0, 1, len(f0)); mid = np.median(f0[f0 > 0]); r = np.random.default_rng(int(hz))
    bend = 1 + .2 * np.sin(np.pi * np.minimum(1, k * 1.15)) - .16 * np.maximum(0, k - .75) / .25  # up into the word, down as the breath ends
    f = np.where(f0 > 0, hz * (np.maximum(f0, 1) / mid) ** .7 * bend * (1 + .012 * r.standard_normal(n)), 0)
    hzs = np.linspace(0, SR / 2, sp.shape[1]); from_ = np.clip(hzs / (throat * 1.06), 0, SR / 2)
    lift = 10 ** (np.interp(hzs, [0, 400, 1000, 2600, 4200, 8000, 12000], [-7, -3, 4, 11, 8, 0, -4]) / 10)
    sp = np.array([np.interp(from_, hzs, s) for s in sp]) * lift
    ap = np.clip(ap + np.interp(hzs, [0, 1500, 5000], [0, .05, .18]), 0, 1)
    # the last vowel is held: its frames are used more slowly
    where = np.interp(np.linspace(0, 1, int(n * 1.12)), [0, .7, 1], [0, .78, 1]) * (n - 1); i = np.round(where).astype(int)
    y = pw.synthesize(f[i], sp[i].copy(order='C'), ap[i].copy(order='C'), SR)
    y = sosfilt(butter(2, 160, 'high', fs=SR, output='sos'), y); y /= np.abs(y).max()
    # the rasp of a strained throat: every other beat of the voice weaker, and breath torn along with it
    q = np.interp(np.arange(len(y)) / SR, np.arange(len(i)) * .005, f[i]); beat = np.cumsum(q) / SR; edge = np.interp(np.linspace(0, 1, len(y)), [0, .25, .8, 1], [.12, .3, .38, .5])
    y = y * (1 - edge * (.5 + .5 * np.cos(np.pi * beat * 1.0)))
    b = sosfilt(butter(2, [1200, 6500], 'band', fs=SR, output='sos'), r.standard_normal(len(y))); y = y + b * np.abs(y) * .3
    y = np.tanh(y * 2.6); y[-1200:] *= np.linspace(1, 0, 1200)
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
    loud = np.sqrt(np.convolve(y * y, np.ones(960) / 960, 'same')); y = y / loud[loud > loud.max() * .2].mean() * .27  # every man equally loud
    y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .32 * np.tanh((np.abs(y) - .6) / .32)), y)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '56k', os.path.join(OUT, name + '.mp3')], input=y.astype('<f4').tobytes(), check=True)


if __name__ == '__main__':
    src = sys.argv[1]; vocab = json.load(open(os.path.join(src, 'config.json')))['vocab']; voices = np.load(os.path.join(src, 'voices-v1.0.bin'))
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; net = ort.InferenceSession(os.path.join(src, 'kokoro-v1.0.onnx'), o); os.makedirs(OUT, exist_ok=True)
    for w in sys.argv[2:] or [*WORDS, *ANSWERS]:
        for f in os.listdir(OUT):
            if f.rstrip('.mp3').rstrip('0123456') == w or f == w + '_all.mp3': os.remove(os.path.join(OUT, f))
        men, cast = [], CAST[PEOPLE.get(w, 'north')]
        for i, (v, hz, th, sp) in enumerate(cast):
            a = say(net, vocab, voices, {**WORDS, **ANSWERS}[w], v, sp * HELD.get(w, 1))
            y = shout(a, hz, th) if w in WORDS else speak(a, th, i == 0); men.append(y)
            save(f'{w}{i}', field(y, *((.22, .25) if w in WORDS else (.06, .12))))
        for i, (v, _, th, sp) in enumerate(WOMEN if w in HERS else ()): save(f'{w}{4 + i}', field(speak(say(net, vocab, voices, ANSWERS[w], v, sp * HELD.get(w, 1)), th, False), .06, .12))
        if w in WORDS: save(w + '_all', field(crowd(men, len(w)), .35, .5))
        print(w, flush=True)
