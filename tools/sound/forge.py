"""The second set of sounds (31 December 2026): weight, body and tail, and four to six takes that truly differ. Writes assets/sound/new/<name>_<k>.mp3 and js/takes2.js.
    python3 tools/sound/forge.py [name ...]      needs numpy, scipy, ffmpeg
Everything is calculated here (struck wood, steel, stone and skins as sums of dying tones, soil and grit as thousands of grains, powder as shaped noise) or taken from sounds of the game
that stand in the CC0 lists of docs/sound-sources.md or were calculated for it before: take() of clean/clean_sounds.py. Nothing was downloaded. The old files stay where they are."""
import sys, os, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/clean'); ROOT = os.path.join(HERE, '../..')
import lib
from lib import SR, rd, meas, fftconvolve, sosfiltfilt
from fractions import Fraction
from scipy.signal import resample_poly, butter, sosfilt
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
NEW = os.path.join(ROOT, 'assets/sound/new/'); os.makedirs(NEW, exist_ok=True)
G = [np.random.default_rng(1)]; db = lambda g: 10 ** (g / 20); U = lambda a, b, n=None: G[0].uniform(a, b, n); lu = lambda a, b, n=None: np.exp(U(np.log(a), np.log(b), n)); pickone = lambda L: L[int(G[0].integers(len(L)))]
Z = lambda s: np.zeros(int(s * SR)); hz = lambda f, k, o=2: butter(o, f, k, fs=SR, output='sos')
lp = lambda x, f, o=2: sosfilt(hz(f, 'low', o), x); hp = lambda x, f, o=2: sosfilt(hz(f, 'high', o), x); bp = lambda x, a, b, o=2: sosfilt(hz([a, b], 'band', o), x)
noise = lambda s: G[0].standard_normal(int(s * SR)); T = lambda s: np.arange(int(s * SR)) / SR; top = lambda x: x / (np.abs(x).max() + 1e-9)
def fade(x, a=.0004, b=.03):
    x = x.copy(); na, nb = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR))); x[:na] *= .5 - .5 * np.cos(np.linspace(0, np.pi, na)); x[-nb:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, nb)); return x
def put(y, x, t=0., g=0.):
    i = int(t * SR); x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x * db(g); return y
CACHE = {}
def old(name, k, speed=1., a=0., b=None, start=True):  # an older take of the game, made to begin with its blow
    f = f'{name}_{k}'; CACHE[f] = CACHE[f] if f in CACHE else rd(lib.G + f + '.mp3'); x = CACHE[f]
    if start: e = np.convolve(np.abs(x), np.ones(88) / 88, 'same'); x = x[max(0, int(np.argmax(e > e.max() * .25)) - 90):]
    x = x[int(a * SR):int(b * SR) if b else None]; q = Fraction(float(speed)).limit_denominator(48); return top(fade(resample_poly(x, q.denominator, q.numerator), .0004, .03))
def modes(fs, ts, amps, secs, strike=.0012):
    t = T(secs); y = np.zeros(len(t))
    for f, d, a in zip(fs, ts, amps):
        if f < SR * .45: y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + U(0, 6.28))
    m = max(8, int(strike * SR)); h = np.hanning(m) * (1 + .5 * G[0].standard_normal(m)); return top(fade(fftconvolve(y, h / np.abs(h).sum())[:len(t)], .0003, .02))
def wood(f0, secs, ring=.03, bright=1., n=11):
    f = f0 * np.array([1, 1.62, 2.3, 2.76, 3.9, 5.4, 6.3, 8.9, 11.2, 13.3, 17.])[:n] * U(.93, 1.07, n); return modes(f, ring * (f0 / f) ** .55, U(.5, 1.3, n) * (f / f0) ** (-.7 / bright), secs)
def steel(f0, secs, ring=.25, n=9):  # a blade: a bar held at one end, that also twists
    f = f0 * np.array([1, 1.51, 2.76, 3.3, 5.4, 6.1, 8.93, 10.2, 13.3])[:n] * U(.97, 1.03, n); return modes(np.r_[f, f * U(1.002, 1.007, n)], np.r_[ring * (f0 / f) ** .35, ring * .8 * (f0 / f) ** .35], np.r_[U(.4, 1.2, n), U(.3, .8, n)], secs, .0004)
def stone(f0, secs, n=9):
    f = f0 * np.sort(U(1, 9, n)); return modes(f, U(.004, .016, n) * (f0 / f) ** .4, U(.4, 1.2, n), secs, .0005)
def skin(f0, secs, ring=.35, dull=1.):  # a kettle drum (nagara), struck off its middle; its pitch sinks a little after the blow
    t = T(secs); bend = 1 + .10 * np.exp(-t / .035); y = np.zeros(len(t))
    for q, a, d in [(1, 1, 1), (1.5, .62, .8), (1.99, .42, .62), (2.44, .28, .5), (2.89, .2, .4), (3.9, .1, .25)]: y += a * np.exp(-t / (ring * d)) * np.sin(2 * np.pi * f0 * q * np.cumsum(bend) / SR + U(0, 1))
    return top(fade(y + .55 * lp(noise(secs), 900 / dull) * np.exp(-t / .02) * 3, .0008, .05))
def thump(f0, f1, secs, t60, breath=.5):  # the push of something heavy: a tone that sinks. A little of its overtones, so that a small speaker tells of it too
    t = T(secs); f = f1 + (f0 - f1) * np.exp(-t / .03); y = np.sin(2 * np.pi * np.cumsum(f) / SR + .5) * np.exp(-t / t60); y = np.tanh(3.2 * y + .35) * .7 + breath * lp(noise(secs), f0 * 3) * np.exp(-t / t60 * 1.5) * 3; return top(fade(y, .0015, .03))
def grains(secs, times, fa, fb, da=.0008, dz=.006):
    y = Z(secs); n = len(y)
    for t in times:
        f, d, a = lu(fa, fb), lu(da, dz), lu(.08, 1.); m = int(d * 7 * SR) + 20; i = int(t * SR)
        if i < 0 or i + 8 >= n: continue
        u = np.arange(m) / SR; g = np.exp(-u / d) * (np.sin(2 * np.pi * f * u + U(0, 6)) * .6 + .4 * G[0].standard_normal(m)) * np.minimum(1, u / .0002); g = g[:n - i]; y[i:i + len(g)] += a * g
    return top(y)
def when(n, a, b, at=.3, tight=2.): return a + (b - a) * G[0].beta(1 + tight * at * 2, 1 + tight * (1 - at) * 2, int(n))
def rush(secs, fa, fb, rise, fall, power=1.):  # air, powder, dust
    t = T(secs); e = np.where(t < rise, (t / max(rise, 1e-4)) ** 1.5, np.exp(-np.maximum(0, t - rise) / fall)) ** power; return top(fade(bp(noise(secs), fa, fb, 2) * e, .001, .05))
def sweep(secs, fa, fb, at=.45, wide=.18, keen=1.):  # a blade or an arrow through the air: it comes and goes
    t = T(secs); u = t / secs; e = np.exp(-((u - at) / wide) ** 2); y = np.zeros(len(t)); x = noise(secs)
    for q in (.7, 1., 1.45): y += bp(x, fa * q, min(fb * q, 17000), 2) * np.exp(-((u - at * (1.25 - .25 * q)) / (wide * keen)) ** 2)
    return top(fade(y * e, .004, .02))
def roll(secs, cut, fall, rough=4.):  # the long low echo of hills and woods
    n = int(secs * SR); t = T(secs); q = np.interp(np.arange(n), np.arange(0, n + SR, int(SR / rough)), U(.25, 1.1, len(np.arange(0, n + SR, int(SR / rough))))); return top(fade(lp(lp(noise(secs), cut), cut * 1.6) * q * np.exp(-t / fall) * np.minimum(1, t / .06), .002, .3))
def ground(y, g=-22, t=.10, a=250, b=4200, late=.006):  # open ground and walls near by give a little of it back
    m = int(t * 6 * SR); u = np.arange(m) / SR; h = bp(G[0].standard_normal(m), a, b, 1) * np.exp(-u / t) * np.minimum(1, u / late); return y + fftconvolve(y, h / np.sqrt((h ** 2).sum()))[:len(y)] * db(g)
def limit(x, most):
    need = np.minimum(1, most / np.maximum(np.abs(x), 1e-9)); m = 66; return x * gaussian_filter1d(minimum_filter1d(need, 2 * m + 1), m / 3)
def string(f, secs, ring=1.2, bright=.5):  # a plucked string (Karplus and Strong)
    n = int(secs * SR); p = SR / f; L = int(p); b = lp(G[0].standard_normal(L), 1500 + 5000 * bright, 1); b = b - b.mean(); y = np.zeros(n + L + 2); y[1:L + 1] = b; r = .001 ** (p / SR / ring); fr = p - L
    for i in range(L + 1, n + L, L - 1): j = np.arange(i, min(i + L - 1, n + L)); y[j] = r * ((1 - fr) * y[j - L] + fr * y[j - L - 1]) * .5 + r * .5 * ((1 - fr) * y[j - L + 0] + fr * y[j - L - 1])
    return top(fade(y[L:n + L], .0008, .2))
# ------------------------------------------------------------------ the sounds: k = 0, 1, 2 ... Each take has its own size, pitch and little extra
def sword(k):
    y = Z((.85, .75, .95, .7, .9, .8)[k]); f = (1180, 1420, 980, 1650, 1080, 1290)[k]
    put(y, steel(f, .8, (.2, .13, .28, .1, .22, .16)[k]), 0, -5); put(y, steel(f * U(1.18, 1.4), .7, .12), .0006, -8); put(y, old('sword', k % 3 + 1, (.86, 1.12, .94, 1.24, .8, 1.04)[k]), 0, -3)
    put(y, thump(230, 120, .14, .032), 0, -4); put(y, wood(330, .12, .02), 0, -9); put(y, rush(.03, 1500, 9000, .0005, .004), 0, -6)
    if k in (1, 4): put(y, sweep(.24, 3200, 7600, .35, .28), .02, -11)      # edge slides along edge
    if k in (2, 5): put(y, steel(f * 1.3, .4, .08), (.075, .052)[k == 5], -9); put(y, thump(200, 130, .08, .02), (.075, .052)[k == 5], -13)  # it strikes a second time
    return ground(y, -23)
def sabre(k):
    y = Z(.75); s = (.12, .1, .14, .09, .13)[k]; put(y, sweep(s * 1.6, 900 + 250 * k, 5200, .62, .22), 0, -6); put(y, steel((1500, 1750, 1300, 1900, 1620)[k], .6, .12), s, -7); put(y, old('sabre', k % 3 + 1, (.9, 1.1, 1.2, .84, 1.0)[k]), .03, -5); put(y, thump(210, 100, .16, .035), s, -4); return ground(y, -24)
def spear(k):
    y = Z(.55); put(y, wood((240, 280, 210, 310, 260)[k], .3, .05, 1.2), 0, -3); put(y, old('spear', k % 3 + 1, (.9, 1.15, .8, 1.05, 1.25)[k]), 0, -4); put(y, thump(190, 95, .16, .04), 0, -3); put(y, steel((1900, 2300, 1700, 2100, 2500)[k], .25, .045), .001, -13)
    if k % 2: put(y, wood(420, .12, .02), .06 + .01 * k, -10)
    return ground(y, -24)
def shield(k):
    y = Z(.7); f = (128, 146, 112, 160, 136)[k]; put(y, wood(f, .5, .09, .8), 0, -1); put(y, thump(170, 78, .3, .07), 0, -2); put(y, old('shield', k % 3 + 1, (.86, 1.08, .78, 1.2, .95)[k]), 0, -3); put(y, rush(.02, 900, 6000, .0004, .003), 0, -7)
    put(y, steel(760 + 90 * k, .4, .07), .002, -15); put(y, grains(.5, when(12 + 3 * k, .04, .3), 700, 3200, .002, .01), 0, -19); return ground(y, -21)
def flesh(d=.3, f=150):  # dull and wet, without any splash
    y = put(Z(d), thump(f, f * .45, d * .8, .035, .9)); return put(y, lp(grains(d, when(50, .004, .1, .2, 3), 250, 1600, .002, .01), 2200), 0, -11)
def cut(k):
    y = Z(.5); s = (.045, .032, .055, .038, .05)[k]; put(y, sweep(s * 2.2, 1300 + 200 * k, 6800, .4, .22), 0, -7); put(y, flesh(.34, (165, 190, 140, 178, 152)[k]), s, 0); put(y, old('cut', k % 3 + 1, (1.1, .9, 1.25, .84, 1.0)[k], .05), s, -4); put(y, rush(.12, 700, 4200, .004, .03), s + .004, -12); return ground(y, -25)
def stab(k): y = Z(.48); put(y, flesh(.4, (138, 120, 156, 128, 146)[k])); put(y, old('stab', k % 3 + 1, (.92, 1.12, .82, 1.0, 1.22)[k]), 0, -2); put(y, rush(.014, 700, 5000, .0004, .002), 0, -12); put(y, rush(.16, 300, 2600, .02, .04), .03 + .008 * k, -15); return ground(y, -26)
def shoot(k):
    y = Z(.6); f = (118, 132, 106, 142, 124, 112)[k]; t = T(.3); s = np.tanh(3 * np.sin(2 * np.pi * f * (t - .1 * t * t))) * np.exp(-t / (.045 + .006 * (k % 3)))
    put(y, thump(240, 105, .14, .03), 0, -3); put(y, top(bp(s, 90, 2600)), 0, -7); put(y, wood((360, 420, 310, 460, 390, 340)[k], .14, .022, 1.3), .0005, -6); put(y, old('shoot', k % 3 + 1, (.9, 1.12, .8, 1.2, 1.0, 1.06)[k]), 0, -4); put(y, sweep(.34, 1500 + 180 * k, 6200, .22, .3, .8), .012, -13); return ground(y, -26)
def quiver(f, secs, d): t = T(secs); s = np.sin(2 * np.pi * f * (t - .12 * t * t)); return top(fade(np.sign(s) * np.abs(s) ** .8 * np.exp(-t / d), .001, .02))
def arrowhit(k): y = Z(.34); put(y, flesh(.24, (185, 210, 165, 198, 175)[k]), 0, 0); put(y, old('arrowhit', k % 3 + 1, (.9, 1.1, 1.2, .84, 1.0)[k]), 0, -3); put(y, rush(.01, 1500, 8000, .0003, .0015), 0, -10); put(y, quiver(86 + 7 * k, .2, .03), .008, -18); return ground(y, -27)
def arrowshield(k): y = Z(.5); put(y, wood((225, 260, 200, 285, 240)[k], .3, .05, 1.2), 0, 0); put(y, thump(210, 115, .12, .03), 0, -4); put(y, old('arrowshield', k % 3 + 1, (.88, 1.1, 1.22, .8, 1.0)[k]), 0, -3); put(y, quiver(96 + 8 * k, .4, .075), .008, -14); put(y, grains(.4, .02 + U(0, .12, 8 + k * 2), 900, 4200, .001, .004), 0, -21); return ground(y, -24)
def arrowwall(k):
    y = Z(.7); put(y, stone(1100 + 170 * k, .12), 0, 0); put(y, old('arrowwall', k % 3 + 1, (.86, 1.12, 1.0, 1.24, .8)[k]), 0, -3); put(y, thump(260, 150, .07, .014), 0, -6); t = .11 + .02 * k
    for j in range(2 + k % 3): put(y, wood(620 * U(.8, 1.3), .08, .012, 1.4), t, -13 - 3 * j); t += U(.05, .12)   # the broken shaft hops on the ground
    return ground(y, -22)
def arrowground(k): y = Z(.42); put(y, thump((165, 190, 148, 176, 156)[k], 80, .14, .026, .9), 0, 0); put(y, old('arrowground', k % 3 + 1, (.9, 1.14, 1.0, .8, 1.24)[k]), 0, -3); put(y, grains(.4, when(160, 0, .22, .08, 4), 350, 4800, .0006, .004), 0, -10); put(y, quiver(84 + 6 * k, .28, .055), .01, -16); return y
def matchlock(k):
    y = Z(1.9); g = (1, .86, 1.16, .94, 1.08)[k]; put(y, rush(.05, 1100, 15000, .0002, .0035), 0, 0); put(y, thump(210 * g, 58 * g, .5, .085), 0, 1); put(y, rush(.7, 160, 2600 * g, .002, .10), .001, -2); put(y, old('matchlock', k % 3 + 1, g), 0, -4)
    for j in range(3): put(y, rush(.5, 180, 1500 - 300 * j, .012, .07 + .03 * j), U(.13, .2) + .15 * j, -15 - 4 * j)   # houses and woods answer
    return put(y, roll(1.7, 420, .3), .04, -18)
def cannon(k):
    y = Z(4.2); g = (1, .9, 1.1, .82)[k]; put(y, rush(.09, 700, 13000, .0002, .009), 0, -3); put(y, thump(120 * g, 34 * g, 1.6, .30, .6), 0, 2); put(y, thump(210 * g, 70 * g, .5, .10), .002, -2); put(y, rush(1.2, 70, 1300 * g, .003, .20), .001, 0); put(y, old('cannon', k % 3 + 1, .88 * g), 0, -3)
    put(y, roll(4., 260 * g, .9), .10, -9); put(y, roll(3.4, 700, .6), .32 + .05 * k, -17)
    return y
def ballstone(k):
    y = Z(2.6); put(y, thump(150, 46, .9, .15), 0, 1); put(y, stone(420 + 60 * k, .2), 0, -1); put(y, rush(.12, 500, 9000, .0004, .014), 0, -3); put(y, old('ballstone', k % 3 + 1, (.9, 1.08, .8, 1.0)[k]), 0, -2); put(y, grains(2.4, when(260, .01, 1.0, .1, 3), 500, 6000, .0008, .008), 0, -11); put(y, rush(2., 120, 1500, .12, .4), 0, -15)
    for t in np.sort(when(9 + 2 * k, .18, 1.9, .35, 1.2)): put(y, stone(lu(260, 800), .16), t, -10 - 6 * t); put(y, thump(160, 90, .08, .02), t, -15 - 6 * t)
    return ground(y, -20, .16)
def ballearth(k): y = Z(1.8); put(y, thump(135, 40, .9, .15, .8), 0, 1); put(y, old('ballearth', k % 3 + 1, (.88, 1.06, .8, 1.0)[k]), 0, -2); put(y, rush(.4, 120, 1800, .003, .07), 0, -4); put(y, grains(1.7, when(500, .02, 1.4, .25, 2.4), 260, 4200, .001, .008), 0, -10); return ground(y, -24, .14)
def ram(k):
    y = Z(1.5); f = (62, 70, 56, 78)[k]; put(y, wood(f, 1.1, .20, .75), 0, 0); put(y, thump(120, 40, .7, .13), 0, 1); put(y, old('ram', k % 3 + 1, (.8, .95, .72, 1.05)[k]), 0, -2); put(y, wood(f * 3.1, .4, .06, 1.2), .0008, -7); put(y, grains(1., when(22, .03, .7, .2), 700, 3800, .002, .012), 0, -16)
    for t in U(.05, .5, 5): put(y, steel(lu(700, 1500), .3, .05), t, -23)      # hinges and bolts shake
    return ground(y, -18, .22, 90, 2600)
def tusk(k): y = Z(.8); put(y, thump((105, 118, 94, 112)[k], 44, .5, .09, .8), 0, 1); put(y, old('tusk', k % 3 + 1, (.84, 1.0, .76, 1.12)[k]), 0, -1); put(y, flesh(.4, 130), .004, -4); put(y, wood(190, .2, .03), .012, -14); return ground(y, -24)
def ballhit(k): y = Z(.5); put(y, rush(.02, 900, 9000, .0003, .003), 0, -5); put(y, flesh(.36, (170, 150, 190, 160, 140)[k]), 0, 0); put(y, old('stab', k % 3 + 1, (1.2, .95, 1.1, .86, 1.0)[k]), 0, -5); put(y, wood(300, .1, .014), 0, -12); return ground(y, -24)
def horsefall(k): y = Z(1.7); t = (.16, .22, .12)[k]; put(y, old('horsefall', k + 1, (.92, 1.04, .86)[k], start=False), 0, -2); put(y, thump(110, 44, .7, .12, .8), t, 1); put(y, thump(130, 60, .3, .06), t + .13, -5); put(y, grains(1.5, when(320, t, t + .9, .15, 3), 300, 4200, .001, .007), 0, -12); return ground(y, -24)
def elephantfall(k): y = Z(3.); t = (.34, .3, .4)[k]; put(y, old('elephantfall', k + 1, (.9, .96, .84)[k], start=False), 0, -3); put(y, thump(78, 28, 1.8, .34, .8), t, 3); put(y, thump(120, 46, .6, .12), t + .01, -1); put(y, thump(84, 36, .8, .16), t + .27, -4); put(y, grains(2.6, when(700, t, t + 1.8, .12, 3), 220, 3600, .001, .009), 0, -11); put(y, roll(2.4, 160, .7), t + .05, -8); return y
def collapse(k):
    y = Z(4.6); s = (.10, .16, .06, .2)[k]
    for j, t in enumerate(np.sort(U(0, s + .12, 4))): put(y, wood(lu(150, 420), .3, .05, 1.4), t, -9)                              # beams give way
    put(y, thump(95, 30, 1.7, .32, .7), s, 3); put(y, old('collapse', k % 3 + 1, (.84, .95, .76, .9)[k]), s * .5, -3); put(y, rush(3.6, 60, 900, .14, .55), s, 0); put(y, rush(3.4, 900, 5000, .25, .5), s, -15)
    for t in np.sort(when(26, s, s + 2.4, .18, 2.2)): h = (t - s); put(y, thump(lu(80, 170), 44, .35, lu(.04, .11)), t, -5 - 6 * h); put(y, stone(lu(180, 620), .2), t, -8 - 5 * h)
    put(y, grains(4.4, when(1100, s, s + 3.4, .2, 2), 400, 5200, .0008, .009), 0, -12); put(y, roll(4., 180, 1.0), s + .1, -7); return y
def treefall(k):
    y = Z(4.); put(y, old('treefall', k + 1, (.9, .98, .84)[k], start=False), 0, -2); e = np.convolve(CACHE[f'treefall_{k + 1}'] ** 2, np.ones(4410) / 4410, 'same'); t = float(np.argmax(e) / SR / (.9, .98, .84)[k]); put(y, thump(88, 32, 1.3, .22, .8), max(0, t - .02), 2); put(y, wood(74, .7, .13, .8), max(0, t - .02), -4); put(y, grains(3.8, when(260, t, min(3.6, t + 1.2), .15, 2), 500, 4500, .001, .007), 0, -15); return ground(y, -24, .2)
def gunfall(k): y = Z(2.); put(y, old('gunfall', k + 1, (.86, 1., .8)[k]), 0, -2); put(y, thump(110, 42, .7, .12), .06, 1); put(y, wood(120, .5, .08), .0, -4); put(y, steel(420, .8, .22), .2 + .05 * k, -14); put(y, thump(130, 60, .3, .06), .24 + .05 * k, -4); return ground(y, -22)
def hoof(f=120): y = Z(.16); put(y, thump(f * U(.85, 1.2), 56, .12, .024, .9), 0, 0); return put(y, grains(.15, when(40, 0, .09, .1, 3), 300, 3400, .0008, .005), 0, -9)
def gallop(k, horses=4, secs=2.2):  # three beats and a pause, every horse at its own pace
    y = Z(secs)
    for h in range(horses):
        step, t, a = U(.40, .47), U(0, .3), -3 * h * U(.3, 1)
        while t < secs - .3:
            for d, g in ((0, -4), (.09, -2), (.19, 0), (.27, -3)): put(y, hoof(130 - 8 * h), t + d * U(.92, 1.08), a + g + U(-2, 1))
            t += step * U(.97, 1.03)
    put(y, rush(secs, 200, 1400, secs * .4, secs), 0, -22); n = len(y); u = np.arange(n) / n; return y * np.minimum(1, np.minimum(u / .06, (1 - u) / .25))
def charge(k): y = gallop(k, 5 + k % 2, 2.6); put(y, lp(old('charge', k % 3 + 1, (.9, 1.05, .82, .96)[k], start=False), 5000), 0, -9); return y
def tread(k): y = Z(.95); put(y, thump((74, 82, 68, 78, 71)[k], 34, .7, .11, .9), .012, 1); put(y, thump(140, 66, .2, .04), .02, -7); put(y, grains(.9, when(260, .0, .42, .18, 2.4), 220, 2600, .001, .008), 0, -9); put(y, old('elephantfall', k % 3 + 1, 1.2, .1, .3), .02, -16); return ground(y, -26, .12, 80, 1500)
def march(k):  # thirty men walk: feet, leather, a little iron
    y = Z(2.4)
    for t in np.sort(U(0, 2.1, 74)): put(y, lp(thump(lu(120, 200), 80, .09, .018, 1.2), 1500), t, U(-9, 0)); put(y, grains(.1, when(14, 0, .07), 400, 3200, .0008, .004), t, U(-19, -11))
    for t in U(0, 2.1, 9): put(y, steel(lu(1800, 3600), .1, .018), t, U(-31, -25))
    n = len(y); u = np.arange(n) / n; return y * np.minimum(1, np.minimum(u / .12, (1 - u) / .2))
def volley(k):  # a whole row lets go together, and the flight of arrows leaves
    y = Z(1.5)
    for t in np.sort(np.abs(G[0].normal(.05, .035, 11 + 2 * k))): put(y, shoot(int(G[0].integers(6))), t, U(-9, -1))
    put(y, thump(200, 84, .3, .06), .045, 2); put(y, sweep(1.2, 900 + 120 * k, 4600, .3, .24, 1.1), .06, -3); return ground(y, -22, .16)
def chop(k):
    y = Z(.62); f = (172, 196, 150, 210, 184, 162)[k]; put(y, wood(f, .4, .055, 1.1), 0, 0); put(y, thump(190, 85, .2, .04), 0, -2); put(y, old('chop', k % 3 + 1, (.88, 1.1, .8, 1.2, 1.0, .94)[k]), 0, -2); put(y, rush(.012, 1500, 9000, .0003, .002), 0, -8); put(y, steel(2100 + 150 * k, .12, .02), 0, -18)
    if k % 2: put(y, grains(.5, when(16, .02, .22, .2), 700, 3600, .002, .008), 0, -13)          # a chip flies off
    return ground(y, -21, .13, 200, 3000)
def pick(k): y = Z(.7); put(y, stone((680, 780, 600, 860, 720, 640)[k], .2), 0, 0); put(y, thump(210, 105, .12, .025), 0, -3); put(y, old('pick', k % 3 + 1, (.86, 1.1, 1.2, .8, 1.0, .93)[k]), 0, -4); put(y, steel(1900 + 210 * k, .25, .04), .0004, -14); put(y, grains(.65, when(30 + 8 * k, .04, .5, .25), 700, 5200, .001, .006), 0, -15); return ground(y, -21)
def pickiron(k): y = Z(.8); put(y, steel((820, 960, 740, 1060)[k], .6, .13), 0, -3); put(y, stone(700 + 60 * k, .15), 0, -2); put(y, thump(200, 105, .12, .025), 0, -4); put(y, old('pickiron', k % 3 + 1, (.88, 1.08, 1.0, 1.2)[k]), 0, -5); return ground(y, -22)
def hammer(k):
    y = Z(.5); f = (235, 270, 210, 295, 250)[k]; put(y, wood(f, .28, .045, 1.1), 0, 0); put(y, thump(190, 100, .13, .03), 0, -3); put(y, old('hammer', k % 3 + 1, (.88, 1.08, .96, 1.18, .82)[k]), 0, -3)
    if k in (1, 3): put(y, wood(f * 1.12, .18, .03), .13, -9)
    return ground(y, -20, .12, 200, 3400)
def hoe(k): y = Z(.6); put(y, thump((150, 168, 136, 158, 144)[k], 70, .16, .032, .9), 0, 0); put(y, old('hoe', k % 3 + 1, (.88, 1.1, 1.0, .82, 1.2)[k]), 0, -2); put(y, grains(.55, when(210, .06, .42, .4, 2), 300, 3600, .001, .006), 0, -11); return y
def pluck(k): y = Z(.42); put(y, old('pluck', k % 3 + 1, (.84, 1.0, 1.18, .92, 1.1)[k]), 0, 0); put(y, thump(280, 170, .06, .012), .01, -9); put(y, grains(.4, when(24, .03, .28), 1400, 5200, .001, .004), 0, -15); return y
def place(k):  # stakes and a corner stone are set: here it will stand
    y = Z(.9); put(y, thump((130, 118, 142, 124)[k], 52, .4, .075), 0, 1); put(y, stone((360, 410, 330, 440)[k], .2), .001, -4); put(y, wood((180, 205, 165, 220)[k], .4, .06), .0, -3); t = (.12, .14, .1, .13)[k]; put(y, wood(300, .25, .04), t, -7); put(y, thump(170, 90, .12, .025), t, -8); put(y, grains(.8, when(60, .01, .4), 350, 3000, .001, .006), 0, -15); return ground(y, -20, .14)
SA = 146.83
def built(k):  # the last two blows of the mallet, the beam sits, and two or three notes of a plucked string over a soft drum
    y = Z(2.6); put(y, hammer(k), 0, -7); put(y, hammer(k + 1), .17, -6); put(y, thump(105, 42, .8, .16), .38, 0); put(y, wood(95, .7, .12, .8), .38, -3); put(y, skin(74, 1.6, .38, 1.6), .385, -2)
    for j, (n, t) in enumerate(((((1, 0), (1.5, .11), (2, .22)), ((1.5, 0), (2, .13)), ((1, 0), (1.125 * 1.333, .1), (2, .2)), ((1.5, 0), (1.875, .1), (2, .2)))[k])): put(y, string(SA * 2 * n, 2., 1.3, .35), .40 + t, -8 + j); put(y, string(SA * n, 2., 1.5, .25), .40 + t, -13)
    return ground(y, -19, .2, 200, 3000)
def bringwood(k):  # an armful of logs is laid down
    y = Z(.85)
    for j, t in enumerate(np.cumsum(U(.03, .12, 5 + k % 2))): put(y, wood(lu(170, 330), .25, .04), t, -2 * j - 2); put(y, thump(170, 90, .1, .024), t, -7 - 2 * j)
    return ground(y, -21)
def bringstone(k):
    y = Z(.8)
    for j, t in enumerate(np.cumsum(U(.02, .1, 6))): put(y, stone(lu(330, 800), .14), t, -3 - 2 * j); put(y, thump(180, 95, .09, .02), t, -6 - 2 * j)
    return ground(y, -21)
def bringfood(k): y = Z(.75); put(y, thump((150, 135, 165, 142)[k], 66, .22, .04, 1.1), 0, 0); put(y, rush(.6, 700, 4200, .03, .10), .015, -8); put(y, grains(.7, when(300, .02, .45, .2, 2), 900, 5200, .0006, .003), 0, -10); return y
def bringiron(k): y = bringstone(k) * .5; [put(y, steel(lu(2300, 4200), .3, .05), t, U(-16, -10)) for t in np.cumsum(U(.03, .08, 5))]; return y
def ageup(k):  # a new age: three strokes on the great drums, the last with the bronze behind it
    y = Z(5.); [put(y, skin(f, 2.2, r, 1.3), t, g) for f, r, t, g in ((62, .5, 0, -4), (62, .5, .36, -3), (55, .9, .78, 2), (110, .4, .78, -5))]; put(y, thump(80, 30, 2., .45), .78, 1); f = 98 * np.array([1, 2.0, 2.41, 3.0, 3.76, 4.5, 5.33, 6.6, 8.1]); put(y, modes(np.r_[f, f * 1.004], np.r_[np.linspace(1.6, .5, 9), np.linspace(1.4, .4, 9)], np.r_[np.linspace(1, .3, 9), np.linspace(.8, .25, 9)], 4., .004), .78, -9); return put(y, roll(3.8, 220, 1.), .85, -9)
def triumph(k):  # the field is won: the kettle drums run together and strike as one
    y = Z(4.8); t, d = 0., .15
    while t < 1.5: put(y, skin(pickone((92, 78, 104)), .5, .14), t, -14 + 10 * t / 1.5 + U(-1.5, 1)); d = max(.055, d * .93); t += d
    for u, g in ((1.62, 1), (2.0, -2), (2.2, 2.5)): put(y, skin(60, 2., .6, 1.2), u, g); put(y, skin(120, 1., .3), u, g - 5); put(y, thump(90, 36, .9, .22), u, g - 1)
    return put(y, roll(2.4, 260, .8), 2.25, -8)
def wounded(k):  # somebody with a name is struck down: two dull strokes like a heart, and one deep string that sinks
    y = Z(2.6); put(y, skin(58, 1., .22, 2.2), 0, 0); put(y, skin(52, 1.4, .34, 2.2), .27 + .03 * k, 1.5); t = T(2.1); f = SA * (1 - .06 * np.clip((t - .25) / 1.2, 0, 1)); s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) + .5 * np.sin(4 * np.pi * np.cumsum(f * 1.002) / SR); put(y, top(bp(s, 100, 1500) * np.exp(-t / .6) * np.minimum(1, t / .05)), .3, -9); return y
def battle(k, secs=17.):  # what is left of a great fight for the ear when single blows are too many: iron, wood, feet and hooves, dull and far, without a seam
    lap = 2.; y = Z(secs + lap); kit = [f(j) for f, m in ((sword, 6), (spear, 5), (shield, 5), (cut, 5), (arrowshield, 5), (shoot, 6)) for j in range(m)]
    for t in U(0, secs + lap - 1, int(secs * 15)): put(y, kit[int(G[0].integers(len(kit)))], t, U(-16, 0))
    for t in U(0, secs + lap - .3, int(secs * 26)): put(y, hoof(130), t, U(-14, -3))
    y = lp(lp(y, 2400), 3400); m = int(1.1 * SR); u = np.arange(m) / SR; h = bp(G[0].standard_normal(m), 120, 2600, 1) * np.exp(-u / .22) * np.minimum(1, u / .02); y = .55 * y + fftconvolve(y, h / np.sqrt((h ** 2).sum()))[:len(y)] * .9; n = int(secs * SR); q = np.arange(int(lap * SR)) / (lap * SR); o = y[:n].copy(); o[:len(q)] = o[:len(q)] * np.sqrt(q) + y[n:n + len(q)] * np.sqrt(1 - q); return o
def leaf(secs, f, slips, loud=0):  # a heavy gate leaf turns: wood that sticks and slips in its stone socket
    y = Z(secs); t = .03
    while t < secs - .25: put(y, wood(f * U(.9, 1.15) * (1 + .35 * t / secs), .16, .02, 1.1), t, loud - 10 + U(-4, 2)); t += slips * U(.75, 1.3) * (1.15 - .5 * t / secs)
    return y
def gate_open(k): y = Z(1.5); put(y, steel((410, 460, 370, 430)[k], .4, .07), 0, -9); put(y, wood(150, .35, .05), .004, -4); put(y, thump(130, 60, .25, .05), .004, -3); put(y, leaf(1.3, (190, 215, 170, 200)[k], .035), .12, -3); put(y, old('gate_open', k % 3 + 1, (.86, 1.0, .92, 1.1)[k], start=False), .1, -4); return ground(y, -20, .2, 120, 2600)
def gate_close(k): y = Z(1.7); put(y, leaf(.7, (200, 180, 220, 190)[k], .03), 0, -7); t = .62 + .04 * k; put(y, wood((68, 76, 62, 72)[k], .9, .15, .8), t, 0); put(y, thump(115, 42, .6, .11), t, 0); put(y, old('gate_close', k % 3 + 1, (.84, 1.0, .92, 1.08)[k]), t - .01, -5); put(y, steel(390 + 30 * k, .5, .09), t + .2, -9); put(y, thump(170, 90, .12, .025), t + .2, -9); return ground(y, -18, .22, 90, 2400)
def ramming(k): y = Z(.7); put(y, thump((150, 168, 138, 160)[k], 68, .3, .06), 0, 0); put(y, wood(210 + 12 * k, .25, .04), 0, -4); put(y, old('ramming', k % 3 + 1, (.88, 1.06, .96, 1.16)[k]), 0, -2); put(y, steel(560 + 40 * k, .3, .06), 0, -17); return ground(y, -23)
def ramrod(k): y = Z(1.1); put(y, old('ramrod', k % 3 + 1, (.9, 1.08, 1.0, 1.18)[k], start=False), 0, 0); e = np.convolve(np.abs(y), np.ones(441) / 441, 'same'); t = float(np.argmax(e) / SR); put(y, wood(320 + 25 * k, .12, .02), t, -7); put(y, thump(210, 120, .08, .018), t, -7); return y
def ricochet(k): y = Z(1.1); put(y, stone(900 + 120 * k, .1), 0, 0); put(y, thump(240, 130, .08, .016), 0, -6); put(y, old('ricochet', k % 3 + 1, (.86, 1.0, 1.14, .93)[k]), 0, -2); return ground(y, -22)
def coins(k):  # a handful on a wooden board
    y = Z(.95); put(y, wood(300, .15, .025), .005, -10); put(y, old('coins', k % 3 + 1, (.88, 1.0, 1.12, .94, 1.06)[k], start=False), 0, -3)
    for t in np.cumsum(U(.02, .09, 7)): put(y, steel(lu(2300, 3900), .3, .06), t, U(-15, -7)); put(y, wood(420, .06, .01), t, -18)
    return ground(y, -24)
def trained(k):  # he stands ready: the heel of a spear on the ground, a small drum answers
    y = Z(1.5); put(y, wood((230, 250, 215)[k], .3, .045), 0, -1); put(y, thump(150, 70, .25, .05), 0, -2); put(y, steel(1500, .3, .06), .003, -18); put(y, skin(98, .9, .2, 1.1), .20, -4); put(y, skin((147, 165, 131)[k], .8, .16, 1.), .33, -5); return ground(y, -20, .16, 150, 2600)
def creak(k): y = Z(2.2); put(y, old('creak', k % 2 + 1, (.88, .96, 1.1, 1.04)[k], start=False), 0, 0); put(y, leaf(1.9, (120, 135, 110, 128)[k], .06), .1, -7); return ground(y, -26, .15)
def clothfall(k):  # a tent: a pole cracks, the cloth flaps and sighs, it lands soft
    y = Z(2.); put(y, wood(260 + 30 * k, .25, .04, 1.4), 0, -2); put(y, wood(190, .3, .05), .09 + .03 * k, -4)
    for t in np.cumsum(U(.09, .2, 5)): put(y, rush(.22, 260, 2600, .02, .04), t, U(-9, -4))
    put(y, rush(1.2, 120, 1300, .12, .2), .55, -3); put(y, thump(105, 46, .5, .09, 1.1), .62 + .05 * k, 0); put(y, grains(1.8, when(60, .5, 1.3), 300, 2400, .001, .006), 0, -17); return ground(y, -24)
def horse_neigh(k): return old('horse_neigh', 1, (1., .9, 1.08, .95)[k], start=False)
def elephant_trumpet(k): y = Z(2.3); put(y, old('elephant_trumpet', k % 3 + 1, (1., 1., 1., .9, 1.09)[k], start=False), 0, 0); return ground(y, -19, .3, 200, 3000)
MANY = dict(sword=6, sabre=5, spear=5, shield=5, cut=5, stab=5, shoot=6, arrowhit=5, arrowshield=5, arrowwall=5, arrowground=5, matchlock=5, cannon=4, ballstone=4, ballearth=4, ram=4, tusk=4, ballhit=5, horsefall=3, elephantfall=3, collapse=4, treefall=3, gunfall=3, charge=4, gallop=5, tread=5, march=4, volley=4,
            chop=6, pick=6, pickiron=4, hammer=5, hoe=5, pluck=5, place=4, built=4, bringwood=4, bringstone=4, bringfood=4, bringiron=4, ageup=2, triumph=2, wounded=2, gate_open=4, gate_close=4, ramming=4, ramrod=4, ricochet=4, coins=5, trained=3, creak=4, clothfall=3, horse_neigh=4, elephant_trumpet=5, battle=2)
LOOP = {'battle'}
# How much of a sound may lie under 150 Hz (dB of the whole): enough to be felt, and the rest where a telephone still gives it. Blows and tools; great things; what is nearly all ground.
DEEP = dict.fromkeys('cannon collapse ballstone ballearth elephantfall ram treefall gunfall ageup triumph wounded'.split(), -3.2) | dict.fromkeys('tread gallop charge'.split(), -3.0) | dict(sword=-13, sabre=-13, spear=-11, pluck=-18, arrowwall=-14, bringiron=-10, march=-6, place=-4.5, built=-4.5, volley=-7, gate_close=-4.5, clothfall=-5, creak=-9, ricochet=-16, ramrod=-16, coins=-20, trained=-7, horse_neigh=-30, elephant_trumpet=-25)
SOFT = {'gate_open', 'gate_close', 'ramrod', 'coins', 'trained', 'creak', 'clothfall', 'horse_neigh', 'elephant_trumpet', 'charge', 'gallop', 'march', 'battle', 'built', 'ageup', 'triumph', 'wounded', 'treefall', 'elephantfall', 'horsefall', 'bringwood', 'bringstone', 'bringfood', 'bringiron'}  # no single blow at their beginning
def finish(name, x):
    if name in LOOP: x = x * db(-24) / np.sqrt((x ** 2).mean()); return limit(x, .5)
    x = sosfilt(hz(28, 'high', 2), x); n = len(x) + 4096; f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 20); X = np.fft.rfft(x, n)
    c = np.log([20, 160, 280, 480, 800, 1400, 2400, 4200, 7500, 20000]); own = np.r_[0, U(-3.2, 3.2, 8), 0]; own -= own.mean(); X = X * db(np.interp(np.log(f), c, own))  # every take has a colour of its own
    P = np.abs(X) ** 2; low = P[f < 150].sum(); high = P[f >= 150].sum(); want = 10 ** (DEEP.get(name, -7) / 10); g = np.sqrt(want / (1 - want) * high / low); g = np.clip(g, .1, 2.); X = X * (1 + (g - 1) / (1 + (f / 150) ** 6)); x = np.fft.irfft(X, n)[:len(x)]
    if name not in SOFT: e = np.convolve(np.abs(hp(x, 400)), np.ones(44) / 44, 'same'); i = int(np.argmax(e > e.max() * .5)); t = (np.arange(len(x)) - i + 40) / SR; x = x * (1 + .9 * np.exp(-np.maximum(t, 0) / .007) * (t > -.001))  # the blow itself stands out
    e = np.abs(x); last = np.where(np.maximum.accumulate(e[::-1])[::-1] > e.max() * .0012)[0][-1]; x = fade(x[:min(len(x), last + 900)], .0003, min(.25, len(x) / SR * .25)); return limit(top(x) * 1.7, db(-1.6))
def write(name, k, x):
    f = f'{NEW}{name}_{k + 1}.mp3'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k' if name in LOOP else '80k' if len(x) > 1.6 * SR else '112k', '-map_metadata', '-1', f], input=x.astype('<f4').tobytes(), check=True)
    y = rd(f); return [*meas(y), round(len(x) / SR if name in LOOP else len(y) / SR, 3)]
def job(a):
    name, k = a; G[0] = np.random.default_rng([ord(c) for c in name] + [k, 31]); return name, k, write(name, k, finish(name, globals()[name](k)))
if __name__ == '__main__':
    from multiprocessing import Pool
    J = HERE + '/forge_takes.json'; info = json.load(open(J)) if os.path.exists(J) else {}; todo = [(n, k) for n in (sys.argv[1:] or MANY) for k in range(MANY[n])]
    for n in {n for n, _ in todo}: info[n] = [None] * MANY[n]
    with Pool(os.cpu_count()) as p:
        for n, k, m in p.imap_unordered(job, sorted(todo, key=lambda q: q[0] not in LOOP)): info[n][k] = m
    info = {n: info[n] for n in MANY if n in info}; json.dump(info, open(J, 'w'))
    open(ROOT + '/js/takes2.js', 'w').write("// Written by tools/sound/forge.py: the second set of sounds, assets/sound/new/<name>_<1, 2, 3 ...>.mp3. Of each: loudness (dB, as the ear hears), peak (dB), length (s). Used by js/weight.js.\nexport const TAKES2 = {\n" + ''.join(f"  {n}: {json.dumps(v)},\n" for n, v in info.items()) + '};\n')
