"""New versions of the 47 files of the game that hold a recording with a doubtful licence (docs/sound-sources.md, "Doubtful").
    python3 clean_sounds.py [sound ...]     writes new/<sound>_<k>.mp3, new/takes.json (loudness, peak, length for js/takes.js) and new/README.md. Needs numpy, scipy, pyworld, ffmpeg.

Made by calculation (wood and iron as sums of dying tones, soil and grit as thousands of small grains, hinges as wood that sticks and slips) and from sounds of the game
in whose table row every recording stands in the list "CC0 seen on the recording's own page" or "... by the same person / whole series". take() refuses anything else.
The people of the market are the game's own computed voices (Kokoro, assets/voice). Of the old files only length, loudness, bit rate and the strength of nine
frequency bands are read (measure()); no sample of them gets into a new file."""
import sys, os, json, re
from lib import *
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt
from fractions import Fraction
import tier
HERE = os.path.dirname(os.path.abspath(__file__)); NEW = HERE + '/new/'; os.makedirs(NEW, exist_ok=True); VOICE = os.path.join(HERE, '../../../assets/voice/')
USED = {}; NOW = [None]; R = [np.random.default_rng(1)]
OK = tier.A | tier.B; OWN = {'thunder_3', 'thunder_4', 'rain_drops_1', 'rain_gust_1', 'alarm_1', 'tutari_1'}
db = lambda g: 10 ** (g / 20); U = lambda a, b, n=None: R[0].uniform(a, b, n); lu = lambda a, b, n=None: np.exp(U(np.log(a), np.log(b), n))
def allowed(f):
    n = f.rsplit('_', 1)[0]; ids = {i for t, r, w in tier.ROW[n] for i in r}
    return f in OWN or (ids and ids <= OK)
CACHE = {}
def pitch(x, s):  # s 1.2: a fifth of the time shorter and higher
    f = Fraction(s).limit_denominator(60); return resample_poly(x, f.denominator, f.numerator) if f != 1 else x.copy()
def take(f, a=0, b=None, s=1., g=0., fi=.001, fo=.02):
    assert allowed(f), f
    USED.setdefault(NOW[0], set()).add(f); CACHE[f] = CACHE[f] if f in CACHE else rd(G + f + '.mp3')
    x = CACHE[f][int(a * SR):int(b * SR) if b else None]; x = pitch(x, s) * db(g); return fade(x, fi, fo)
def fade(x, a, b):
    x = x.copy(); na, nb = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR))); x[:na] *= .5 - .5 * np.cos(np.linspace(0, np.pi, na)); x[-nb:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, nb)); return x
def put(y, x, t, g=0.):
    i = int(t * SR); x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x * db(g); return y
Z = lambda n: np.zeros(int(n)); hz = lambda f, k, o=2: butter(o, f, k, fs=SR, output='sos')
lp = lambda x, f, o=2: sosfilt(hz(f, 'low', o), x); hp = lambda x, f, o=2: sosfilt(hz(f, 'high', o), x); bp = lambda x, a, b, o=2: sosfilt(hz([a, b], 'band', o), x)
noise = lambda n: R[0].standard_normal(int(n))
def modes(fs, ts, amps, secs, strike=.0012):  # a struck body: every way it can swing dies at its own pace; the blow itself is a short soft push
    n = int(secs * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, d, a in zip(fs, ts, amps): y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + U(0, 6.28))
    m = max(8, int(strike * SR)); h = np.hanning(m) * (1 + .5 * noise(m)); return fade(fftconvolve(y, h / np.abs(h).sum())[:n], .0004, .01)
def wood(f0, secs, ring=.03, bright=1., n=11):  # a beam or board: low swings long, high ones short
    f = f0 * np.array([1, 1.62, 2.3, 2.76, 3.9, 5.4, 6.3, 8.9, 11.2, 13.3, 17.])[:n] * U(.95, 1.05, n); return modes(f, ring * (f0 / f) ** .55, U(.6, 1.2, n) * (f / f0) ** (-.7 / bright), secs)
def grains(n, times, fa, fb, da=.0008, db_=.006, amp=1.):  # crumbs of soil, grit, splinters: every one a tiny knock with a tone and size of its own
    y = np.zeros(int(n))
    for t in times:
        f, d, a = lu(fa, fb), lu(da, db_), amp * lu(.08, 1.); m = int(d * 7 * SR) + 20; i = int(t * SR)
        if i + 8 >= n: continue
        u = np.arange(m) / SR; g = np.exp(-u / d) * (np.sin(2 * np.pi * f * u + U(0, 6)) * .6 + .8 * R[0].standard_normal(m) * .5) * np.minimum(1, u / .0002); g = g[:len(y) - i]; y[i:i + len(g)] += a * g
    return y
def when(n, a, b, at=.3, tight=2.):  # n moments between a and b, crowded near the part `at`
    return a + (b - a) * R[0].beta(1 + tight * at * 2, 1 + tight * (1 - at) * 2, int(n))
def soil(secs, n, at=.2, fa=300, fb=5000, a=0.): return grains(secs * SR, when(n, a, secs * .95, at), fa, fb) + .0
def thump(f0, f1, secs, t60):  # ground or flesh pushed in: a tone that sinks, with some breath in it
    n = int(secs * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / .03); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / t60) + .5 * lp(noise(n), f0 * 3) * np.exp(-t / t60 * 1.5) * 3; return fade(y, .002, .02)
def creak(secs, rate, env, f0=1., rough=.06, bright=1.):  # a hinge or board that sticks and slips `rate` times a second (a list of points); each slip knocks on the wood of the gate
    n = int(secs * SR); t = np.linspace(0, 1, n); r = np.interp(t, np.linspace(0, 1, len(rate)), rate); q = np.arange(0, n + 2205, 2205); w = np.interp(np.arange(n), q, R[0].standard_normal(len(q))); r = r * (1 + rough * w)
    ph = np.cumsum(r) / SR; k = np.where(np.diff(np.floor(ph)) > 0)[0]; e = np.interp(t, np.linspace(0, 1, len(env)), env); y = np.zeros(n)
    for i in k:
        i = min(n - 4, max(0, i + int(U(-1, 1) * rough * .6 * SR / r[i]))); y[i:i + 3] += np.array([.5, 1, .5]) * e[i] * U(.55, 1.1)
    y += .010 * noise(n) * e * (.5 + .5 * np.interp((ph % 1), [0, .7, 1], [1, 0, .3]))
    f = f0 * np.array([150, 235, 330, 455, 640, 870, 1130, 1480, 1900, 2450, 3100, 4000]) * U(.94, 1.06, 12); m = int(.12 * SR); u = np.arange(m) / SR; h = np.zeros(m)
    a = np.array([.12, .35, .9, 1, .95, .9, .8, .7, .55, .4, .28, .16]) ** (1 / bright)
    for fi, ai, di in zip(f, a, np.geomspace(.012, .0016, 12)): h += ai * np.exp(-u / di) * np.sin(2 * np.pi * fi * u + U(0, 1.5))
    return fade(hp(fftconvolve(y, h)[:n], 170), .02, .04)
def bank(x): return x / (np.abs(x).max() + 1e-9)
BEAM = (.657, .717, .618)  # where the beam falls in built_1, 2, 3
def air(y, g, t=.09, a=300, b=5000):  # open ground, walls and stones near by give a little of it back: without this there is dead silence between two knocks
    m = int(t * 5 * SR); h = bp(noise(m), a, b, 1) * np.exp(-np.arange(m) / SR / t) * np.minimum(1, np.arange(m) / SR / .006); return y + fftconvolve(y, h / np.sqrt((h ** 2).sum()))[:len(y)] * db(g)

# ------------------------------------------------------------------ the sounds. n: samples, k: 1, 2, 3
def quiver(f, secs, d):  # the shaft of an arrow that stuck: a rod held at one end, its swings brush what holds it
    n = int(secs * SR); t = np.arange(n) / SR; ph = 2 * np.pi * f * (t - .12 * t * t); s = np.sin(ph); y = np.sign(s) * np.abs(s) ** .8 + .3 * np.sin(6.27 * ph) * np.exp(-t / (d * .4)); return fade(lp(hp(y * np.exp(-t / d) * (1 + .3 * lp(noise(n), 90) * 10), 90), 2600), .004, .02)
def arrowhit(n, k):
    y = Z(n); put(y, take(f'stab_{k}', 0, .075, (1.12, 1.2, 1.08)[k - 1], 0, .0005, .012), 0); put(y, take(f'stab_{k % 3 + 1}', .08, None, (1.5, 1.35, 1.6)[k - 1], -1, .004, .05), .056 + .004 * k)
    put(y, quiver((92, 84, 101)[k - 1], .13, .028), .012, -25); put(y, take(f'pluck_{k}', .05, .09, 1.2, -22), 0); return y
def arrowshield(n, k):
    y = Z(n); put(y, take(f'chop_{(3, 1, 2)[k - 1]}', 0, .075, (1.5, 1.2, 1.35)[k - 1], 0, .0003, .02), 0); put(y, take(f'shield_{k}', 0, .16, (1.25, 1.1, 1.2)[k - 1], -5, .0003, .05), .001)
    put(y, bank(wood((410, 330, 370)[k - 1], .16, .022, 1.4)), 0, -9); put(y, quiver((118, 104, 111)[k - 1], .2, .045), .010, -19); put(y, grains(n, .02 + U(0, .09, 9), 900, 4000, .001, .004), 0, -26); return y
def arrowground(n, k):
    y = Z(n); s = n / SR; put(y, bank(thump((150, 135, 170)[k - 1], 75, .12, .022)), 0, -5); put(y, take(f'error_{k}', 0, .07, (1.1, 1., 1.2)[k - 1], 7, .0004, .02), 0); put(y, take(f'click_{k}', 0, .05, .6, -13), .001)
    put(y, bank(grains(n, when(260, 0, .09, .05, 5), 350, 5000, .0006, .004)), 0, -9); put(y, bank(grains(n, when(420, .05, s * .92, (.45, .55, .4)[k - 1], 3), 500, 6500, .0006, .0035)), 0, (-14, -8, -15)[k - 1]); put(y, quiver(88 + 6 * k, .16, .035), .012, -22); return y
def ballearth(n, k):
    y = Z(n); s = n / SR; put(y, bank(thump(120, 48, .5, .10)), 0, 1); put(y, take(f'tusk_{k}', 0, .11, .82, 5, .0004, .05), 0); put(y, take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .3, .8, 0, .002, .15), .10 + .01 * k)
    put(y, bank(grains(n, when(1500, .02, s * .7, .12, 3), 250, 5500, .0008, .006)), 0, -11); put(y, bank(lp(noise(n), 1500) * np.interp(np.arange(n) / SR, [0, .03, .2, .55], [0, 1, .5, 0])), 0, -22)
    for j in range(5): t = s * (.56 + .075 * j) + U(-.03, .03); v = (-27, -21, -20, -24, -27)[j] + U(-2, 2); put(y, fade(bank(thump(U(120, 220), 90, .09, .018)), .006, .03), t, v); put(y, bank(grains(.14 * SR, when(60, 0, .13, .25), 400, 6000)), t - .015, v)  # clods fall back
    return y
def pick(n, k):
    y = Z(n); s = n / SR; sp = (.93, 1.06, .9)[k - 1]; put(y, take(f'arrowwall_{k}', 0, (.095, .12, .09)[k - 1], sp, 0, .0003, .03), 0); put(y, take(f'click_{k}', 0, None, .72, -3), .0005); put(y, take(f'click_{k % 3 + 1}', 0, None, .85, -15), .115 + .02 * k)
    put(y, bank(modes(np.array([2350, 3420, 5150, 6900, 8800]) * (1, .94, 1.07)[k - 1], [.045, .04, .03, .022, .015], [.8, .6, 1, .7, .5], .3)), 0, -17); put(y, bank(thump(190, 110, .08, .02)), 0, -15)
    put(y, bank(grains(n, when(75, .02, .2, .2), 900, 9000, .0005, .003)), 0, -19)
    for j in range(7): t = .13 + (s - .2) * U(0, 1) ** .9; put(y, take(f'click_{1 + j % 3}', 0, .05, lu(1.1, 2.1), U(-30, -19), .0003, .02), t); put(y, bank(grains(.05 * SR, U(0, .03, 8), 1200, 9000, .0005, .002)), t, -27)  # chips on the ground
    return y
def pickiron(n, k):
    y = Z(n); s = n / SR; q = (1., 1.05, .955)[k - 1]; f = np.array([1180, 2260, 2275, 3890, 5230, 5262, 7010, 9150, 11400]) * q
    put(y, bank(modes(f, np.array([.035, .085, .080, .05, .055, .05, .045, .025, .015]), [.25, (1, 1, .12)[k - 1], (.7, .7, .1)[k - 1], (.35, .45, 1.3)[k - 1], .5, .4, .6, .35, .2], .45, .0006)), 0, -4); put(y, take(f'click_{k}', 0, None, .8, -2, .0003), 0)
    put(y, take(f'arrowwall_{k}', 0, .05, 1.1, -8, .0003, .02), 0)
    put(y, bank(thump(200, 120, .07, .018)), 0, -14); put(y, bank(grains(n, when(60, .03, s * .8, .3), 800, 8000, .0005, .003)), 0, -27)
    for j in range(3): put(y, take(f'click_{1 + j}', 0, .05, lu(1., 1.8), U(-30, -24), .0003, .02), U(.12, s - .1))
    return y
def hoe(n, k):
    y = Z(n); s = n / SR; put(y, bank(thump(170, 85, .12, .025)), 0, -7); put(y, take(f'error_{k}', 0, .08, .9, 6, .0004, .02), .0); put(y, take(f'click_{k}', 0, .08, .62, -9), 0); put(y, bank(modes(np.array([1750, 3100, 4600, 7300]) * U(.95, 1.05), [.02, .025, .018, .012], [.6, 1, .8, .5], .15)), 0, -20)
    put(y, bank(grains(n, when(500, 0, .16, .15, 4), 350, 7000, .0006, .004)), 0, -6)  # the blade goes in
    a = .09; put(y, bank(grains(n, when(1500, a, s * .93, (.35, .3, .45)[k - 1], 2.5), 450, 8000, .0005, .0035)), 0, -10)  # and draws the soil
    e = np.interp(np.arange(n) / SR, [0, a, a + .1, s * .7, s * .95], [0, .1, 1, .5, 0]); put(y, bank(bp(noise(n), 600, 5000, 1) * e * (1 + .8 * lp(noise(n), 35) * 25)), 0, -20); put(y, fade(bank(thump(130, 80, .15, .04)), .045, .06), a + .03, -15); return y
COIN = np.array([1, 1.006, 2.18, 2.19, 3.62, 3.64, 4.35, 5.3])
def coin(f, ring, hard): h = COIN * f; m = h < 17000; return bank(modes(h[m], (ring * (f / h) ** .6)[m], (np.array([1, .8, .8, .6, .5, .4, .35, .2]) * U(.6, 1.3, 8) * (h / f) ** (hard - .8))[m], .32, .0002))
def coins(n, k, many=None):
    y = Z(n); s = n / SR
    for c in range(many or 5):  # each coin falls, jumps ever lower and faster, and settles; under it the board it lies on
        f, ring = (lu(3200, 4900) if c % 2 else lu(2200, 2900)), U(.020, .050); t = (0, .09, .30, .47, .66, .5, .62)[c % 7] * s * 1.1 * U(.85, 1.12) if not many else U(0, s * .5); gap, v = U(.07, .15), U(.7, 1.); 
        for j in range(9):
            if t > s - .05: break
            put(y, coin(f * U(.997, 1.003), ring * U(.7, 1.1), U(.3, .9)), t, 20 * np.log10(v)); put(y, take(f'click_{1 + j % 3}', 0, .05, U(.9, 1.4), 20 * np.log10(v) - 5, .0002, .02), t); put(y, bank(wood(U(190, 240), .06, .012)), t, 20 * np.log10(v) - 18); t += gap; gap *= U(.55, .8); v *= U(.45, .7)
    return y
def ram(n, k):
    y = Z(n); s = n / SR; q = (.72, .62, .78)[k - 1]; put(y, take(f'shield_{k}', 0, None, q, 2, .0004, .1), 0); put(y, take(f'tusk_{k}', 0, .13, q * 1.05, 4, .0004, .06), .004); put(y, bank(thump(95, 52, .5, .085)), 0, -1)
    put(y, bank(wood((84, 70, 92)[k - 1], .5, .11, .8)), .003, -3); put(y, take(f'shield_{k % 3 + 1}', 0, None, q * .9, 1, .002, .1), (.12, .2, .15)[k - 1]); put(y, take(f'tusk_{k % 3 + 1}', 0, .13, .8, 3, .002, .06), (.13, .21, .24)[k - 1])  # the leaves rattle back in the frame
    put(y, bank(modes([310, 505, 830, 1390, 2150], [.05, .04, .03, .02, .012], [1, .9, .7, .5, .3], .3)), .125, -19); put(y, bank(grains(n, when(70, .05, s * .9, .4), 500, 5000, .001, .006)), 0, -21)
    for j in range(4): put(y, take(f'arrowwall_{1 + j % 3}', .10, .19, U(.6, .9), U(-27, -21), .001, .03), U(.2, s - .1))  # splinters
    return y
def slam(k, g=0.):
    y = Z(.75 * SR); q = (.80, .74, .86)[k - 1]; put(y, take(f'shield_{k}', 0, None, q, 0, .0004, .1), 0); put(y, take(f'tusk_{k}', 0, .11, q, 2, .0004, .05), .0); put(y, take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .24, q, 0, .001, .12), .012); put(y, bank(wood(105, .5, .10)), 0, -5); put(y, take(f'chop_{k}', 0, .2, q, -3, .0004, .08), .09); put(y, take(f'shield_{k % 3 + 1}', 0, None, q * .92, -3, .001, .1), .092)
    put(y, bank(modes([420, 690, 1150, 1870, 2900, 4300], [.07, .06, .045, .035, .02, .012], [1, .9, .8, .6, .4, .2], .4)), .095, -20)  # the iron bar jumps in its rings
    e = bank(lp(noise(.75 * SR), 260, 1)) * np.exp(-np.arange(int(.75 * SR)) / SR / .16); put(y, e, .01, -15); return y * db(g)  # the archway answers
def gate_open(n, k):
    y = Z(n); s = n / SR; latch = lambda g: put(put(Z(.3 * SR), take(f'error_{k}', 0, .13, .8, 8, .0004, .05), 0), bank(modes([640, 1010, 1730, 2600, 3900], [.03, .026, .02, .014, .01], [1, .9, .7, .5, .3], .2)), .03, -17) * db(g)
    if k == 1: put(y, latch(4), 0); put(y, take('shield_1', 0, None, .7, -7), .0); c = creak(1.75, [16, 30, 52, 38, 75, 120, 90, 60], [.25, .7, .5, .9, .4, 1, .9, 0], 1., .30); put(y, bank(c), .28, -4); put(y, bank(hp(creak(.7, [150, 235, 215], [.1, 1, 0], 1.6, .02, 1.6), 500)), 1.35, -8); put(y, slam(1), 2.02, -7)
    if k == 2: put(y, latch(0), 0); put(y, bank(lp(creak(.52, [92, 104, 88, 80], [.2, 1, .9, 0], .8, .025, .6), 1400)), .1, -9); put(y, lp(slam(2), 900), .6, -8)
    if k == 3: put(y, latch(-6), 0); put(y, bank(creak(2.02, [165, 150, 128, 118, 132, 150, 158, 150], [.03, .35, .8, .85, .6, .75, .95, .7, 1, .9, .2], 1.12, .018, 1.2)), .08, -3); put(y, bank(creak(2., [24, 40, 33, 52, 41], [.2, .7, .5, .8, 0], .8, .3, .7)), .1, -13); put(y, slam(3), 2.08, -11)
    return y
def gate_close(n, k):
    y = Z(n); t = (.66, .69, .72)[k - 1]
    if k == 1: put(y, bank(creak(.62, [28, 45, 80, 120], [.7, .3, .8, 0], 1.1, .28)), .02, -17); put(y, take('error_1', 0, .12, .9, -2), .30)
    if k == 2: put(y, bank(creak(.72, [190, 172, 160, 138], [1, .9, .7, .2], 1., .02)), 0, -13); put(y, bank(creak(.7, [35, 60, 40], [.4, .8, .2], .7, .3)), 0, -18)
    if k == 3: put(y, bank(creak(.74, [140, 150, 134, 146], [.7, 1, .9, .3], 1.2, .02, 1.3)), 0, -12)
    return put(y, slam(k), t)
def elephantfall(n, k):
    y = Z(n); s = n / SR; a = s * (.165, .175, .2)[k - 1]; b = a + (.30, .27, .36)[k - 1]; c = b + (.42, .5, .38)[k - 1]
    def body(q, g): z = Z(1.1 * SR); put(z, take(f'tusk_{k}', 0, .14, q, 4, .001, .06), 0); put(z, take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .3, q * .95, 3, .003, .15), .015); put(z, bank(thump(105, 44, .8, .13)), 0, 0); put(z, bank(lp(noise(1.1 * SR), 420, 1)) * np.exp(-np.arange(int(1.1 * SR)) / SR / .15), .01, -9); return z * db(g)
    put(y, body(.8, -13), 0); put(y, body(.58, 0), a); put(y, body(.66, -4), b); put(y, body(.75, -12), c)  # knees, side, head
    put(y, bank(grains(n, when(1100, a, s * .85, .15, 2.5), 200, 2600, .001, .008)), 0, -15); e = np.interp(np.arange(n) / SR, [0, a, a + .05, s * .6, s], [0, 0, 1, .4, 0]); put(y, bank(lp(noise(n), 190, 2) * e), 0, -13)
    r = take(f'elephant_rumble_{k}', .2, None, 1.25, 0, .15, .3); put(y, bank(hp(np.tanh(bank(r) * 3), 70)), a + .1, -10); w = lp(take(f'cow_{k}', .55, None, .52, 0, .25, .5), 700); w = w[:int((s - b - .02) * SR)]; put(y, bank(fade(w, .25, .5)), b, -13)  # the groan
    return y * np.interp(np.arange(n) / SR, [0, s * .7, s * .97], [1, .9, .12])
def hoof(f0, g=0., far=1.):  # a hoof on dry ground: hollow horn, the push into the earth, crumbs
    j = int(U(1, 4)); q = f0 * U(.93, 1.07); y = Z(.16 * SR); put(y, take(f'error_{j}', 0, .10, .62 * q, 9, .0006, .04), 0); put(y, take(f'tusk_{j}', 0, .09, 1.35 * q, 1, .0006, .04), .001); put(y, bank(thump(140 * q, 72 * q, .12, .026)), 0, -5)
    put(y, bank(grains(.12 * SR, when(45, 0, .09, .1, 3), 500, 6500, .0006, .004)), .004, -15); return lp(y, 9000 * far, 1) * db(g)
def gallop(n, horses, seed=0):
    y = Z(n); s = n / SR
    for h in range(horses):
        st = U(.43, .50); t = -U(0, st); q = U(.8, 1.25); g = -U(4, 12) if h else 0; far = U(.4, 1)
        while t < s:
            for b, v in ((0, -3), (.23, -1), (.44, 0), (.70, -2)):
                u = t + st * b + U(-.008, .008)
                if 0 <= u < s - .03: put(y, hoof(q * (1 + .06 * (b > .4)), g + v + U(-2.5, 1.5), far), u)
            t += st * U(.97, 1.03)
    return y
def tack(n, m): return bank(grains(n, U(0, n / SR * .95, m), 3200, 9000, .003, .012))  # bits and buckles
def charge(n, k):
    y = gallop(n, (4, 5, 4)[k - 1]); s = n / SR; e = 1 + .5 * bank(lp(noise(n), 6, 1)); put(y, bank(bp(noise(n), 90, 900, 1) * e), 0, -21 + 20 * np.log10(np.abs(y).max())); m = np.abs(y).max(); put(y, tack(n, 40) * m, 0, -27)
    put(y, bank(grains(n, U(0, s * .97, 1600), 400, 5000)) * m, 0, -21)
    for j in range(2): put(y, bank(take(f'horse_snort_{1 + (k + j) % 3}', 0, .5, U(1., 1.15), 0, .05, .15)) * m, s * (.2 + .42 * j) + U(0, .1), -19)
    return y * np.interp(np.arange(n) / SR, [0, .03, s * .75, s * .93, s], [.7, 1, 1, .3, .05])
def horsefall(n, k):
    y = Z(n); s = n / SR; a = s * (.36, .33, .39)[k - 1]
    for j, t in enumerate((.02, .11, .21, .31)): t < a - .03 and put(y, hoof((1.1, .95, 1.05)[k - 1] * U(.95, 1.05)), t * a / .42 * (1 + .1 * (j == 2)), -9 - 3 * (j % 2))
    def body(q, g): z = Z(.9 * SR); put(z, take(f'tusk_{k}', 0, .14, q, 3, .0006, .06), 0); put(z, take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .3, q, 0, .002, .15), .01); put(z, bank(thump(125, 58, .5, .08)), 0, 0); put(z, take(f'stab_{k}', 0, None, q * .8, -3), .02); return z * db(g)
    put(y, body(.78, 0), a); put(y, body(.9, -2), a + (.19, .17, .2)[k - 1]); put(y, bank(grains(n, when(900, a, s * .95, .15, 2.5), 300, 6000)), 0, -13); put(y, tack(n, 26) * np.interp(np.arange(n) / SR, [0, a - .01, a, s * .7, s], [.2, .2, 1, .3, 0]), 0, -21)
    e = np.interp(np.arange(n) / SR, [0, a, a + .03, s * .8, s], [0, 0, 1, .3, 0]); put(y, bank(bp(noise(n), 150, 3500, 1) * e), 0, -20)
    sn = take(f'horse_snort_{(1, 2, 1)[k - 1]}', 0, None, (1., 1.06, .94)[k - 1], 0, .03, .1); put(y, bank(sn), a + .22, -8); return y
def goatpitch(x, t, lo=330, hi=470):
    out = []; L = np.arange(SR // hi, SR // lo)
    for u in t: i = int(np.clip(u * SR - 800, 0, len(x) - 1600)); c = np.fft.irfft(np.abs(np.fft.rfft(x[i:i + 1600] * np.hanning(1600), 8192)) ** 2); out.append(SR / L[c[L].argmax()])
    from scipy.signal import medfilt
    return np.convolve(np.pad(medfilt(out, 21), 6, mode='edge'), np.ones(13) / 13, 'valid').astype(float)
def sheep(n, k):  # goats of the game taken apart into pitch, throat and breath, and put together as a sheep: deeper, a longer throat, a steady rough bleat with a slower and shallower shake
    import pyworld as pw
    f = ('goat_1', 'goat_3', 'goat_1')[k - 1]; x = take(f, (.08, .16, .10)[k - 1], (1.0, .74, .92)[k - 1]); x = np.ascontiguousarray(x); t = np.arange(0, len(x) / SR, .005); f0 = goatpitch(x, t); sp = pw.cheaptrick(x, f0, t, SR); q = np.fft.rfftfreq((sp.shape[1] - 1) * 2, 1 / SR); ap = np.tile(np.interp(q, [0, 900, 2500, 5000, 9000, 22050], [.03, .06, .18, .38, .65, .9]), (len(t), 1))  # how much of each height is breath
    m = int((n / SR - .03) / .005); u = np.linspace(0, len(t) - 1, m); i = u.astype(int); j = np.minimum(i + 1, len(t) - 1); w = (u - i)[:, None]; S = np.exp(np.log(sp[i]) * (1 - w) + np.log(sp[j]) * w); A = ap[i] * (1 - w) + ap[j] * w
    bins = np.arange(S.shape[1]) * (1.14, 1.06, 1.10)[k - 1]; S = np.array([np.interp(bins, np.arange(len(r)), r, right=1e-12) for r in S]); A = np.array([np.interp(bins, np.arange(len(r)), r, right=1.) for r in A])
    p = np.linspace(0, 1, m); base = (228, 338, 306)[k - 1]; T = p * m * .005; dep = (.020, .012, .015)[k - 1] * np.interp(p, [0, .2, .6, 1], [.2, .8, 1, 1.4]); rate = (7.2, 8.3, 7.7)[k - 1]; jit = np.interp(np.arange(m), np.arange(0, m + 6, 6), R[0].standard_normal(m // 6 + 2)[:len(np.arange(0, m + 6, 6))])
    sh = np.sin(2 * np.pi * np.cumsum(rate * (1 + .12 * jit)) * .005 + 1); F = base * np.interp(p, [0, .12, .5, .85, 1], [.86, 1., 1.03, .97, .84]) * (1 + dep * sh + .007 * jit)
    lev = np.log(S[:, 5:200].sum(1)); lev -= lev.max(); flat = -np.maximum(lev, -4) * .8; env = np.interp(p, [0, .06, .3, .7, .9, 1], [.12, .8, 1, .9, .55, .02]) * (1 + (.30, .18, .22)[k - 1] * sh * np.interp(p, [0, .5, 1], [.4, .8, 1.2])); S = S * np.exp(flat)[:, None] * (env ** 2)[:, None]
    y = pw.synthesize(np.ascontiguousarray(F), np.ascontiguousarray(S), np.ascontiguousarray(np.clip(A * (1 + .25 * np.abs(jit))[:, None], .001, 1)), SR); z = Z(n); return put(z, fade(y, .02, .06), .01)
PEOPLE = 'man elder wife granny girl boy'.split()
def market(n, k):  # goes round without a seam: everything is laid on a ring
    y = Z(n); fs = sorted(f for f in glob.glob(VOICE + '*0.mp3') if re.search('_(' + '|'.join(PEOPLE) + r')0\.mp3$', f)); V = [rd(f) for f in fs]; V = [v / (np.sqrt((v ** 2).mean()) + 1e-6) for v in V]; USED[NOW[0]].add('voices')
    def ring(x, t, g): i = (int(t * SR) + np.arange(len(x))) % n; np.add.at(y, i, x * db(g))
    near = Z(n)
    for p in range(44):  # each person says bits of phrases, one after the other, at their own pitch and distance; the bits are too short and too many to be understood
        t, q, g, dull = U(0, 20), U(.86, 1.12), -U(0, 13), lu(900, 3600); who = PEOPLE[p % 6]; own = [v for f, v in zip(fs, V) if f'_{who}0' in f]; end = t + 20
        while t < end - .6:
            v = own[int(U(0, len(own)))]; L = U(.22, .62); a = U(0, max(.01, len(v) / SR - L)); x = lp(fade(pitch(v[int(a * SR):int((a + L) * SR)], q), .05, .09), dull, 1); ring(x, t, g + U(-3, 2)); t += len(x) / SR * U(.75, 1.) + (U(.3, 1.8) if U(0, 1) < .22 else 0)
    h = noise(int(.7 * SR)) * np.exp(-np.arange(int(.7 * SR)) / SR / .13); h = lp(hp(h, 250), 3000); h /= np.sqrt((h ** 2).sum()); w = np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(np.concatenate([h, np.zeros(n - len(h))])), n); y = y * .55 + w * .8  # walls and stalls
    y /= np.sqrt((y ** 2).mean()); f = np.fft.rfftfreq(n, 1 / SR); hush = np.fft.irfft(np.fft.rfft(noise(n)) / (1 + (f / 500)) * (f > 120), n); y += hush / np.sqrt((hush ** 2).mean()) * .10  # feet, cloth, air
    for t in [(3.1, 9.2, 15.4), (1.9, 9.7, 13.2)][k - 1]: c = coins(int(.8 * SR), 1, 4); ring(bank(c), t, 12)
    for t0, m in [((5.6, 5), (16.8, 4)), ((3.6, 4), (11.6, 6))][k - 1]:
        for j in range(m): ring(bank(hp(take(f'chop_{1 + j % 3}', 0, .3, 1.3, 0, .0005, .1), 300)), t0 + j * .43 + U(-.02, .02), 8)  # somebody hammers
    for f, t, g in [(('goat_1', 7.6, 1), ('hen_1', 12.3, -1), ('goat_3', 17.6, -2), ('hen_3', .6, -3)), (('goat_2', 6.3, 0), ('hen_2', 15.6, -1), ('goat_1', 18.3, -2), ('cow_1', 8.1, -1))][k - 1]: ring(bank(lp(take(f, 0, None, U(.96, 1.05), 0, .01, .08), 3500)), t, g + 9)
    return y

ALL = dict(arrowhit=arrowhit, arrowshield=arrowshield, arrowground=arrowground, ram=ram, gate_open=gate_open, gate_close=gate_close, elephantfall=elephantfall, coins=coins, market=market, ballearth=ballearth, pick=pick, pickiron=pickiron, hoe=hoe, sheep=sheep, charge=charge, horsefall=horsefall)
CALC = dict(arrowhit='quivering shaft', arrowshield='board, quivering shaft, splinters', arrowground='push into the earth, crumbs of soil, quivering shaft', ram='gate leaf, thump, iron fittings, splinters', gate_open='hinge that sticks and slips, latch, archway', gate_close='hinge that sticks and slips, iron bar, archway', elephantfall='thump, soil, trembling ground', coins='every coin (disc with split tones) and its jumps', market='air, coins, echo of the walls', ballearth='thump, spray of soil, clods that fall back', pick='iron of the pick, grit', pickiron='ringing ore and iron, grit', hoe='blade, soil drawn', sheep='pitch, throat and shake of the voice (WORLD vocoder)', charge='push into the earth, crumbs, bits and buckles, rush', horsefall='thump, soil, buckles, rush')
AIR = dict(pick=(-15, .07), pickiron=(-17, .07), hoe=(-14, .06), ballearth=(-13, .11, 120, 3000), coins=(-17, .07, 300, 7000), horsefall=(-15, .1, 120, 3500), arrowground=(-14, .05), arrowshield=(-15, .035), arrowhit=(-20, .03), ram=(-13, .12, 80, 2500), charge=(-14, .1, 120, 3000), elephantfall=(-13, .14, 70, 1500))
LIMIT = {'gate_open': 6, 'gate_close': 7, 'market': 8, 'sheep': 12}
def band_match(x, old, cap):  # leans the nine bands towards those of the old sound, softly and never by more than cap dB
    b0, b1 = bands(old).astype(float), bands(x).astype(float); g = np.clip((np.maximum(b0, -45) - np.maximum(b1, -45)) * .8, -cap, cap); g -= g[b0 > -12].mean() if (b0 > -12).any() else 0; f = np.fft.rfftfreq(len(x) + 4096, 1 / SR); c = np.log([np.sqrt(a * b) for a, b in OCT]); G_ = np.interp(np.log(np.maximum(f, 20)), c, g)
    if len(x) == 882000: return np.fft.irfft(np.fft.rfft(x) * db(np.interp(np.log(np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 20)), c, g)), len(x))
    h = np.fft.irfft(db(np.interp(np.log(np.maximum(np.fft.rfftfreq(4096, 1 / SR), 20)), c, g)), 4096); H = np.fft.rfft(np.log(np.maximum(np.abs(np.fft.rfft(h)), 1e-6)).repeat(1)); lg = np.log(np.maximum(np.abs(np.fft.fft(h)), 1e-6)); ce = np.fft.ifft(lg).real; ce[1:2048] *= 2; ce[2049:] = 0; mp = np.fft.ifft(np.exp(np.fft.fft(ce))).real  # no ringing before the blow
    return fftconvolve(x, mp)[:len(x)]
def limit(x, top):  # peaks above `top` are led down by a gain that moves softly
    a = np.abs(x); need = np.minimum(1, top / np.maximum(a, 1e-9)); m = 66; from scipy.ndimage import minimum_filter1d, gaussian_filter1d
    return x * gaussian_filter1d(minimum_filter1d(need, 2 * m + 1), m / 3)
def finish(name, k, x):
    f = f'{name}_{k}'; old = rd(G + f + '.mp3'); n = len(old); x = x[:n]; loop = name == 'market'
    if name in AIR: x = air(x, *AIR[name])
    x = band_match(x, old, LIMIT.get(name, 9))
    top = [c for (a, c), v in zip(OCT, bands(old)) if v > -52][-1]
    if top < 18000 and not loop: x = sosfiltfilt(hz(top * .9, 'low', 3), x)  # the old one ends there too
    if name == 'sheep': x = lp(sosfiltfilt(hz(170, 'high', 3), x), 5200, 2)
    if not loop: x = hp(x, 32, 1); x = fade(x, .0003, .05 if n < 30000 else .1)
    A, P = meas(old); top = db(min(P + 2.5, -1.6))
    for _ in range(6): x *= db((A - meas(x)[0]) if not loop else 20 * np.log10(np.sqrt((old ** 2).mean() / (x ** 2).mean()))); x = limit(x, top)
    br = '64k' if loop else '96k' if n > 80000 or f == 'gate_open_2' else '112k'; out = NEW + f + '.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, '-map_metadata', '-1', out], input=(x / .95).astype('<f4').tobytes(), check=True); return rd(out), old
if __name__ == '__main__':
    J = NEW + 'takes.json'; info = json.load(open(J)) if os.path.exists(J) else {}
    for name in sys.argv[1:] or ALL:
        for k in (1, 2, 3)[:2 if name == 'market' else 3]:
            NOW[0] = f'{name}_{k}'; USED[NOW[0]] = set(); R[0] = np.random.default_rng([ord(c) for c in name] + [k]); n = len(rd(G + NOW[0] + '.mp3')); y, old = finish(name, k, ALL[name](n, k))
            info[NOW[0]] = dict(take=[*meas(y), round(len(y) / SR, 2)], used=sorted(USED[NOW[0]])); print(f'{NOW[0]:15s}', len(y) - n, 'old', meas(old), 'new', meas(y), '| bands', *(bands(y) - bands(old)), '| env', *env(y), flush=True)
    json.dump(info, open(J, 'w'), indent=1)
    ro = lambda f: f'`{f}` (' + ', '.join(tier.ROW[f.rsplit('_', 1)[0]][0][1]) + ')'
    with open(NEW + 'README.md', 'w') as h:
        h.write('# What the new sounds are made of\nWritten by `clean_sounds.py`. "Game sound" names files of assets/sound; the numbers behind them are ALL recordings their table row names, and every one stands in the lists "CC0 seen on the recording\'s own page" (**bold**) or "CC0 seen only on other recordings by the same person" of docs/sound-sources.md. None of the 12 doubtful, none of the 38 of which nothing was found.\n\n| File | Calculated | From game sounds |\n|---|---|---|\n')
        for f in sorted(info): u = [ro(x) for x in info[f]['used'] if x != 'voices'] + (['the game\'s own computed voices of men, women and children (`assets/voice/*_man0, _elder0, _wife0, _granny0, _girl0, _boy0`)'] if 'voices' in info[f]['used'] else []); h.write(f"| `{f}` | {CALC[f.rsplit('_', 1)[0]]} | {re.sub(r'(?<![0-9])(' + '|'.join(tier.A) + r')(?![0-9])', r'**\1**', '; '.join(u))} |\n")
