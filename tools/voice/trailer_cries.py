"""The three cries of the trailer (order 22): one commander "Prahaar!" (strike), the army "Hamla!" (attack), many far "Maaro!".

    python3 tools/voice/trailer_cries.py <folder with the model, see shout.py> OUTDIR      writes prahar.wav, hamla.wav, maaro.wav (48 kHz stereo)

The model puts a hum before a short first syllable, so the word is asked for after "suno" (listen) and cut out in the closed p, h or m.
The last vowel is held as a shout holds it. Each line is 60 men: twelve voices, up to four takes each, none twice alike in height, place, distance or time (up to 80 ms apart).
"""
import os, subprocess, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shout as V
from scipy.signal import resample_poly, sosfilt
SR = 48000
ASK = {'prahar': ['sˈʊnoː| pɾəhˈaːɾ!| kˈoː.'], 'hamlax': ['hˈʌmlaː!', 'hˈʌmlˈaː!', 'hˈəmlaː!| kˈoː.', 'hˈʌmlaː!| hˈʌmlaː!'], 'maarox': ['mˈaːɾoː!', 'mˈaːːɾˈoː!', 'mˈaːɾoː!| kˈoː.', 'mˈaːɾo!| mˈaːɾo!']}
# who says it how: only takes that a speech recogniser wrote down as the right word (way of asking, manner)
TAKES = {'hamlax': {'archer': [[3, 2], [1, 0], [3, 0], [2, 2]], 'cholab': [[1, 0], [2, 0], [2, 2]], 'guard': [[3, 0], [1, 0], [2, 2], [0, 2]], 'gunner': [[2, 0], [2, 2], [3, 0]], 'king': [[3, 0], [2, 0]], 'lancer': [[3, 2], [3, 0]], 'mahout': [[3, 2]], 'matchlock': [[3, 2], [2, 0], [3, 0]], 'rider': [[2, 0], [2, 2]], 'savar': [[3, 2], [3, 0], [2, 2]], 'spear': [[2, 0], [2, 2], [1, 0], [3, 2]], 'sword': [[3, 2], [2, 2], [2, 0], [3, 0]]}, 'maarox': {'archer': [[0, 0], [2, 2], [1, 0]], 'cholab': [[0, 2], [0, 0], [3, 2], [2, 2]], 'guard': [[0, 2], [1, 2], [0, 0]], 'gunner': [[1, 0], [0, 0]], 'king': [[2, 0], [0, 2]], 'matchlock': [[0, 0], [2, 0]], 'savar': [[0, 0]], 'spear': [[2, 0], [2, 2], [1, 0]], 'sword': [[0, 2], [1, 2]]}}
for w, q in ASK.items(): V.WORDS[w] = V.CRIES[w] = V.HINDI_CRIES[w] = q
MEN = ['guard', 'spear', 'sword', 'archer', 'rider', 'mahout', 'matchlock', 'gunner', 'savar', 'lancer', 'king', 'cholab']

def last(y):
    """What stands after the longest pause: the word without its helper."""
    e = np.sqrt(np.convolve(y * y, np.ones(360) / 360, 'same')); q = e < .045 * e.max(); q[:int(.12 * V.SR)] = False; best = (0, 0); a = None
    for i in range(len(q) * 3 // 4):
        if q[i] and a is None: a = i
        if not q[i] and a is not None:
            if i - a > best[0]: best = (i - a, i)
            a = None
    return y[max(0, best[1] - int(.022 * V.SR)):] if best[0] > .03 * V.SR else y

def hold(y, longer, at=.55):
    """Holds the last vowel: from `at` on the beats of the voice are laid down more often; the end still falls away."""
    import pyworld as pw
    f, t = pw.harvest(y, V.SR, f0_floor=80, f0_ceil=520); f = V.steady(f, np.ones(len(f))); n = 1 - at + longer; tot = at + n; k = np.linspace(0, 1, len(f)); g = f * np.interp(k, [0, at, .85, 1], [1, 1.02, 1.03, .93])
    return V.sing(y, f, g, ([0, at / tot, (at + n * .80) / tot, 1], [0, at, .90, 1], tot))

LONG, r_ = 1.0, np.random.default_rng(5)
def man(m, word, who, take, longer, at):
    y = V.make(m, word, who, take, True); 
    if word == 'prahar': return hold(last(y), longer, at)
    e = np.sqrt(np.convolve(y * y, np.ones(240) / 240, 'same')); y = y[max(0, np.flatnonzero(e > .18 * e.max())[0] - int(.02 * V.SR)):]; want = r_.normal(LONG, .05) * V.SR / len(y); return hold(y, max(.05, want - 1), at)      # all begin on the word and hold it nearly equally long, or nobody could understand it
def up(y): return resample_poly(y, 2, 1)
def place(out, y, at, side, g):
    s = np.sin(side); late = int(abs(s) * .0006 * SR); i = int(at * SR); c = [i, i]; c[0 if s > 0 else 1] += late; G = [np.cos((s + 1) * np.pi / 4), np.sin((s + 1) * np.pi / 4)]
    for k in (0, 1): n = min(len(y), len(out) - c[k]); out[c[k]:c[k] + n, k] += y[:n] * g * G[k] * 1.3
def field(x, r, wet, secs=1.5):
    """An open field with a wood and hills round it: no hall, but it carries."""
    m = int(secs * SR); t = np.arange(m) / SR; h = r.standard_normal((m, 2)) * (np.exp(-t * 5.2) * np.clip(t / .05, 0, 1))[:, None]; F = np.fft.rfft(h, axis=0); f = np.fft.rfftfreq(m, 1 / SR)[:, None]; h = np.fft.irfft(F / (1 + (f / 2600) ** 2) * f / (f + 250), m, axis=0); h /= np.sqrt((h ** 2).sum(0))
    for d, g in ((.19, .16), (.34, .09), (.52, .05)): h[int(d * SR)] += g * 4
    N = 1 << int(np.ceil(np.log2(len(x) + m))); w = np.fft.irfft(np.fft.rfft(x, N, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)[:len(x) + m]; w[:len(x)] = w[:len(x)] * wet + x; w[len(x):] *= wet; return w
def line(pool, r, count, far):
    out = np.zeros((int(3.0 * SR), 2))
    for q in range(count):
        y = pool[q % len(pool)]; y = np.interp(np.arange(0, len(y) - 1, r.uniform(.985, 1.02) if q < 8 else r.uniform(.94, 1.06)), np.arange(len(y)), y); d = q / count; y = sosfilt(V.butter(1, 9000 - 6500 * d * (.6 + .4 * far), fs=SR, output='sos'), y); place(out, y, (r.uniform(0, .025) if q < 8 and not far else r.uniform(0, .08)) if q else 0, r.uniform(-1.3, 1.3) if q > 2 else (0, -.5, .55)[q], (1 - .6 * d) * (3.2 if q < 8 and not far else 1))
    return out
def save(name, x, out): x = x / np.abs(x).max() * .8; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', f'{out}/{name}.wav'], input=x.astype('<f4').tobytes(), check=True); print(name, len(x) / SR, flush=True)

if __name__ == '__main__':
    m, out = V.Mouth(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); r = np.random.default_rng(22)
    y = up(man(m, 'prahar', 'king', [0, 0, .9], .75, .60)); x = np.zeros((len(y) + SR // 2, 2)); place(x, y, .002, 0, 1); low = resample_poly(sosfilt(V.butter(2, 260, fs=V.SR, output='sos'), y[::2]), 2, 1); place(x, low[:len(y)], .002, 0, .35); save('prahar', field(x, r, .30), out)
    ONLY = sys.argv[4:]
    for word, name, count, far, at in (('hamlax', 'hamla', 60, 0, .62), ('maarox', 'maaro', 60, 1, .62)):
        pool = [up(man(m, word, w, [i, k, .88], .5, at)) for w, L in TAKES[word].items() for i, k in L]; pool = [p / np.sqrt((p ** 2).mean()) * .1 for p in pool]; p2 = [pool[i] for i in r.permutation(len(pool))]; save(name, field(line(p2, r, count, far), r, .38 + .7 * far), out)
        if len(sys.argv) > 3: [save(f'one_{name}_{i}', np.stack([pool[i]] * 2, 1), out) for i in range(0, len(pool), 9)]
