"""The sound of the night of lamps: everything calculated, no recording. The conch is blown with the shell of our own alarm (conch.py), only held longer; flame, drums, the far answer of the fort."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
import conch as C
R = 44100; N = int(6.67 * R); T = np.arange(N) / R; g = np.random.default_rng(12); L = np.load('world.npz')['lamps']
bp = lambda x, a, b, k=2: sosfilt(butter(k, [a, b], 'bandpass', fs=R, output='sos'), x)
lp = lambda x, a, k=2: sosfilt(butter(k, a, 'lowpass', fs=R, output='sos'), x)
O = np.zeros((2, N))
def put(x, t, pan=0., v=1.): i = int(t * R); n = min(len(x), N - i); O[0, i:i + n] += x[:n] * v * np.cos((pan + 1) * np.pi / 4) * 1.41; O[1, i:i + n] += x[:n] * v * np.sin((pan + 1) * np.pi / 4) * 1.41
def room(x, sec, cut, pre=.02, wet=.4):
    n = int(sec * R); t = np.arange(n) / R; h = g.standard_normal(n) * np.exp(-t * 6.9 / sec); h = bp(h, 160, cut); h[:int(pre * R)] = 0; h /= np.sqrt((h ** 2).sum()); return np.r_[x, np.zeros(n)] + wet * np.pad(fftconvolve(x, h), (0, 2))[:len(x) + n]
def call(f1, f2, a, b, seed, swell=.55): q = np.random.default_rng(seed); src = C.shell(); o = np.zeros(int((a + b + .3) * R)); lo = C.tone(src, C.LOW, f1, a, q, .8, .06, creep=.86, rise=.13, sag=1.06, up=1., swell=0., att=.07, rel=.07); hi = C.tone(src, C.HIGH, f2, b, q, .95, .05, creep=.90, rise=.10, sag=.90, up=1.06, swell=swell, att=.05, rel=.5); o[:len(lo)] += .7 * lo; i = int((a - .06) * R); o[i:i + len(hi)] += hi; return lp(o, 7500, 1)
norm = lambda x: x / np.abs(x).max()
# the flame leaps up, then burns; the breath shakes it
n = g.standard_normal(N); e = np.clip(T / .05, 0, 1) * np.exp(-((T - .16) / .20) ** 2 * (T > .16)); O += norm(lp(n, 420) * e + .35 * bp(n, 400, 2600) * e ** 1.6) * .55
tr = 1 + .7 * np.sin(2 * np.pi * 11 * T) * np.exp(-np.maximum(T - .98, 0) / .9) * (T > .98); fade = np.exp(-np.maximum(T - 1.4, 0) / 1.6) * .9 + .1; O += lp(g.standard_normal(N), 260) * 1.1 * np.clip(T / .3, 0, 1) * tr * fade * .30
for t in np.sort(g.uniform(.15, 6.4, 70)): x = g.standard_normal(500) * np.exp(-np.arange(500) / g.uniform(20, 120)); put(bp(x, 1200, 7000), t, g.uniform(-.2, .7), .10 * g.uniform(.2, 1) ** 2 * float(np.interp(t, [0, 1.5, 4], [1, 1, .25])))
x = lp(bp(g.standard_normal(int(.34 * R)), 300, 2200) * np.sin(np.linspace(0, np.pi, int(.34 * R))) ** 2, 1800); put(x, .56, -.1, .10)      # he draws breath
# the conch
c = room(norm(call(268, 540, .60, 4.35, 901)), 3.2, 2600, .05, .42); put(norm(c), .92, .12, .50)
a = room(norm(call(201, 402, .55, 2.3, 77, .3)), 3.6, 1100, .10, 1.4); put(lp(norm(a), 1500), 3.35, .35, .16); a = room(norm(call(239, 480, .5, 1.9, 78, .3)), 3.6, 1000, .1, 1.4); put(lp(norm(a), 1300), 4.05, -.55, .13)      # two others answer from the fort
# every lamp takes fire with a soft breath; the wave is heard running away
for i in np.argsort(L[:, 5]):
    x, y, z, size, p, t, kind = L[i]; d = np.hypot(x, y)
    if t > 6.2 or (d > 140 and i % 5): continue
    m = int(.30 * R); s = np.arange(m) / R; w = lp(g.standard_normal(m), 260 + 2600 / (1 + d / 14)) * np.minimum(s / .03, 1) * np.exp(-s / .085); put(w, t, np.clip(np.arctan2(-y, x + 8) * 1.3, -.9, .9), .85 / (1 + d / 16))
# great kettle drums, slow at first, then closing up to one stroke when the whole hill burns
def drum(f, v, long): m = int(long * R); s = np.arange(m) / R; ph = 2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-s / .028))) / R; b = np.sin(ph) * np.exp(-s / (long * .26)) + .42 * np.sin(1.504 * ph + .3) * np.exp(-s / (long * .13)) + .25 * np.sin(1.99 * ph) * np.exp(-s / (long * .09)); k = lp(g.standard_normal(m), 1900) * np.exp(-s / .010) * 1.1; return np.tanh((b + k) * 1.3 * v)
hits = [(1.42, 1.), (2.06, .62), (2.38, .85), (2.86, .62), (3.10, .9), (3.42, .6), (3.58, .72), (3.80, .95)] + [(3.98 + q, .42 + .55 * i / 9) for i, q in enumerate(np.cumsum(np.linspace(.125, .085, 9)))] + [(5.02, 1.7)]; dr = np.zeros(N + R)
for t, v in hits: x = drum(67.5 if v > .8 else 90, v, 1.3 if v < 1.3 else 2.0); i = int((t + g.normal() * .004) * R); m = min(len(x), len(dr) - i); dr[i:i + m] += x[:m] * v
dr = room(dr, 2.2, 1500, .02, .5)[:N]; O += norm(dr) * .62 * np.array([[1.], [.96]])
# a low bed that opens with the light
bed = sum(a * np.sin(2 * np.pi * f * T * (1 + .0007 * k) + k) for k, (f, a) in enumerate(((67.5, 1.), (135., .55), (202.5, .40), (270., .18), (101.2, .35)))) * (1 + .15 * np.sin(2 * np.pi * .7 * T)); sw = np.clip((T - 1.3) / 3.7, 0, 1) ** 1.7; O += bed * sw * .06 * (1 + .5 * (T > 5.02))
hum = bp(g.standard_normal(N), 180, 900) * (1 + .5 * np.interp(T * 9, np.arange(80), g.standard_normal(80))); O += hum * np.clip((T - 3.6) / 1.5, 0, 1) * .05      # the host stirs
O *= np.clip((6.67 - T) / .55, 0, 1) ** .7; O = np.tanh(O / np.abs(O).max() * 1.35); O = O / np.abs(O).max() * .89; print('loudness', round(20 * np.log10(np.sqrt((O ** 2).mean())), 1)); O.T.astype('<f4').tofile('sound.f32')
if len(sys.argv) > 1:
    for nm, x in (('drum', dr), ('conch', np.r_[np.zeros(int(.92 * R)), norm(c)][:N]), ('all', O[0])): print(nm, [int(100 * np.sqrt((x[i:i + R // 6] ** 2).mean())) for i in range(R * 4, N - R // 6, R // 6)])
