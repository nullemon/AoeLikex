"""What each short sound of the game is made of, measured (nobody here can hear). python3 ledger.py [folder] [name ...]: a line for every sound. Needs numpy, scipy, ffmpeg.
onset: ms until the loudest moment; tail: s until it is 30 dB below that; low: share of its strength under 150 Hz in dB (a phone gives nothing of it); body: 150 to 500 Hz; bite: 2 to 8 kHz; differ: how far two takes lie apart in colour (dB)."""
import sys, os, re, json, glob
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clean')); import lib
from lib import SR, rd, meas
def one(x):
    e = np.sqrt(np.convolve(x * x, np.ones(220) / 220, 'same') + 1e-12); p = int(e.argmax()); d = 20 * np.log10(e / e.max()); after = np.where(d[p:] > -30)[0]
    X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); s = lambda a, b: 10 * np.log10(X[(f >= a) & (f < b)].sum() / X.sum() + 1e-9)
    return dict(onset=1000 * p / SR, tail=(after[-1] if len(after) else 0) / SR, low=s(20, 150), body=s(150, 500), bite=s(2000, 8000), db=meas(x)[0], peak=meas(x)[1], phone=meas(lib.sosfilt(lib.butter(4, 150, 'high', fs=SR, output='sos'), x))[0], secs=len(x) / SR)
def bands(x):  # the colour of its first 0.4 s in third-octaves, as loud as all the others
    x = x[:int(.4 * SR)]; X = np.abs(np.fft.rfft(x, 32768)) ** 2; f = np.fft.rfftfreq(32768, 1 / SR); e = 100 * 2 ** (np.arange(22) / 3); b = np.array([X[(f >= a) & (f < c)].sum() for a, c in zip(e, e[1:])]); d = 10 * np.log10(b / b.sum() + 1e-5); return d
def differ(L):  # how far two takes lie apart in colour: dB, mean over the third-octaves and over all pairs
    r = [np.abs(bands(L[i]) - bands(L[j])).mean() for i in range(len(L)) for j in range(i)]; return float(np.mean(r)) if r else 0
def table(folder, names=None):
    G = {}
    for p in sorted(glob.glob(folder + '/*.mp3')):
        m = re.match(r'(.+)_(\d+)\.mp3', os.path.basename(p))
        if m and (not names or m[1] in names): G.setdefault(m[1], []).append(p)
    out = {}
    for n, L in G.items():
        X = [rd(p) for p in L]
        if len(X[0]) > 12 * SR: continue
        q = [one(x) for x in X]; out[n] = {k: round(float(np.mean([v[k] for v in q])), 3) for k in q[0]} | dict(takes=len(X), differ=round(differ(X), 1))
    return out
if __name__ == '__main__':
    a = sys.argv[1:]; folder = a[0] if a and os.path.isdir(a[0]) else lib.G; T = table(folder, [x for x in a if not os.path.isdir(x)] or None); print(json.dumps(T, indent=0) if os.environ.get('JSON') else '\n'.join(f"{n:17s} takes {t['takes']}  onset {t['onset']:4.0f} ms  tail {t['tail']:.2f} s  low {t['low']:5.1f}  body {t['body']:5.1f}  bite {t['bite']:5.1f}  loud {t['db']:5.1f}  phone {t['phone']:5.1f}  differ {t['differ']}" for n, t in T.items()))
