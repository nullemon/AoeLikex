"""The 28 sounds of the game that held one of the 38 recordings of which nobody could say under which licence they stand (docs/sound-sources.md, "Nothing found"), made anew.
    python3 more_sounds.py [sound ...]     writes new/<sound>_<k>.mp3, new/more_takes.json (loudness, peak, length for js/takes.js; what each file is made of). Needs numpy, scipy, pyworld, ffmpeg.

The same way as clean_sounds.py, whose tools it uses: calculated, and from sounds of the game whose recordings ALL stand in the two lists "CC0 seen". take() refuses anything else.
old_measures.json holds what was measured on the files that stood there before (length, loudness, peak, strength of nine bands, bit rate); nothing else of them is read, so this runs without them.
Two old cocks are used again. That cock_1 (371881) and cock_2 (429706) are free of the unconfirmed 200339 was found by comparing waves: the cock in `village`, for which only 200339 is named, is cock_3 (likeness 0.83,
the others 0.40 and 0.22, which is chance); the list that came with the recordings calls take 1 the one from Bali, and only 429706 is left for take 2. In the same way bark_1 was found to be 413544 (unconfirmed); of the
two other barks and of the neighs nobody can say which is which, so none of them is used."""
import sys, os, json, re, shutil, subprocess
import numpy as np
import clean_sounds as cs
from clean_sounds import *
from scipy.ndimage import gaussian_filter1d
OLD = json.load(open(os.path.join(HERE, 'old_measures.json')))
KNOWN = {'cock_1': ['371881'], 'cock_2': ['429706']}  # single takes whose one recording is known (see above)
MADE = set('sword spear sabre cut shoot matchlock ballstone ramming gunfall hammer collapse treefall creak deer cock bark langur bulbul horse_neigh river crickets rain_hush rain_patter fire night_forest village thunder thunder_near'.split())
def allowed(f):
    if f in KNOWN: return set(KNOWN[f]) <= OK
    n = f.rsplit('_', 1)[0]
    if f in ('thunder_3', 'thunder_4', 'rain_drops_1', 'rain_gust_1'): return True
    if n in MADE: return False
    ids = {i for t, r, w in tier.ROW[n] for i in r}; return bool(ids) and ids <= OK
cs.allowed = allowed  # take() asks this one
def ids(f): return KNOWN.get(f) or sorted({i for t, r, w in tier.ROW[f.rsplit('_', 1)[0]] for i in r}, key=int)
def own(f, *a, **k):  # a sound made here before this one
    USED[NOW[0]] |= USED.get(f) or set(json.load(open(NEW + 'more_takes.json'))[f]['used']) | {'new ' + f}; x = rd(NEW + f + '.mp3'); return x
rnd = lambda: R[0]
curve = lambda n, pts: np.interp(np.linspace(0, 1, int(n)), *zip(*pts))
def wander(n, hz_, deep):  # a slow irregular coming and going round 1
    m = max(4, int(n / SR * hz_) + 4); return 1 + deep * np.interp(np.linspace(0, m - 1.001, int(n)), np.arange(m), noise(m))

# ------------------------------------------------------------------ steel, air, stone
def blade(f0, secs, ring, n=26, bright=1.):  # a bar of steel: bending swings 1 : 2.76 : 5.4 : 8.9 ..., twisting ones between them, each split in two that beat against one another
    r = np.array([1, 2.757, 5.404, 8.933, 13.34, 18.64]); r = np.concatenate([r, r[1:] * 1.37 * U(.96, 1.04, 5), r[2:] * .79 * U(.95, 1.05, 4)]); m = int(secs * SR + .5); t = np.arange(m) / SR; y = np.zeros(m)
    for q in r:
        f = f0 * q * U(.985, 1.015)
        if f > 15500: continue
        d = ring * (3000 / max(f, 2600)) ** .5 * min(1, f / 2600) * lu(.16, 1.9); a = lu(.2, 1.) * (f / 3000) ** (1.3 * bright if f < 3000 else -.3)  # a hand holds the blade: its slow swings die at once, and only a few of the quick ones sing on
        for s in (1, 1 + U(.0015, .006)): y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * s * t + U(0, 6.28))
    return y / np.abs(y).max()
def clash(secs, f, ring, hits, scrape=(0, 0, 0), dull=.5):  # two blades: they meet, jump apart and meet again within some thousandths of a second, and then one slides along the other; both ring
    n = int(secs * SR + .5); e = [Z(n), Z(n)]
    for t, g in hits:
        for q in e: m = int(U(20, 60)); i = int((t + U(0, .0006)) * SR); q[i:i + m] += noise(m) * np.hanning(m) * g * U(.7, 1.1)
    a, b, g = scrape
    if g:
        t = a
        while t < b: u = (t - a) / (b - a); i = int(t * SR); [q.__setitem__(slice(i, i + 24), q[i:i + 24] + noise(24) * np.hanning(24) * g * lu(.3, 1.4) * np.sin(np.pi * u) ** .5) for q in e]; t += U(.6, 1.5) / (330 + 900 * u)
    y = sum(fftconvolve(q, np.concatenate([noise(50) * np.hanning(50) * dull, Z(1)]))[:n] * .15 + fftconvolve(q, blade(ff, secs, ring))[:n] for q, ff in zip(e, f)); return bank(y)
def sweep(secs, tune, loud, wide=.8, rough=.35):  # a blade through the air: rushing whose height goes along `tune` (part, Hz) and whose strength goes along `loud`
    n = int(secs * SR + .5); N, h = 1024, 256; x = noise(n + 2 * N); w = np.hanning(N); f = np.maximum(np.fft.rfftfreq(N, 1 / SR), 20); y = Z(n + 3 * N); o = Z(n + 3 * N)
    for i in range(0, n + N, h):
        c = np.exp(np.interp((i - N / 2) / n, [p for p, v in tune], [np.log(v) for p, v in tune])); g = np.exp(-.5 * (np.log2(f / c) / (wide * .5)) ** 2) + .16 * np.exp(-.5 * (np.log2(f / c / 2.1) / wide) ** 2); y[i:i + N] += np.fft.irfft(np.fft.rfft(x[i:i + N] * w) * g) * w; o[i:i + N] += w * w
    y = (y / np.maximum(o, .1))[N // 2:N // 2 + n]; return bank(y * curve(n, loud) * np.maximum(.1, 1 + rough * gaussian_filter1d(noise(n), 160) * 25))
def iron(k, a=0., b=None, s=1., g=0.):  # iron on iron: the end of `ramrod`, where the rod strikes (an anvil)
    t = (.612, .662, .738)[k - 1]; return take(f'ramrod_{k}', t + a, None if b is None else t + b, s, g, .0004, .06)
def stone(size, g=0.):  # one stone strikes others: a knock (stone on stone, slowed by its size), the push into the ground, grit
    j = int(U(1, 4)); y = Z(.35 * SR); put(y, take(f'click_{j}', 0, None, 1 / size * U(.85, 1.15), 0, .0004, .03), 0); put(y, take(f'arrowwall_{int(U(1, 4))}', 0, .06, U(.75, 1.) / size ** .7, -7, .0004, .03), 0); put(y, bank(thump(230 / size, 120 / size, .2, .022 * size ** .5)), 0, -9 + 2.5 * np.log2(size))
    put(y, bank(grains(.2 * SR, when(30, 0, .15, .15), 900, 7000)), .002, -20); return y * db(g)
def rubble(y, a, b, n, big=(1.2, 3.5), at=.15, g=0., sink=9.):  # n stones between a and b, the big ones first, every one jumping on a little
    for t in np.sort(when(n, a, b, at, 1.5)):
        u = (t - a) / (b - a); s = lu(*big) * (1 - .55 * u); v = g - sink * u + U(-9, 2); gap = U(.06, .14) * s ** .3
        for j in range(int(U(1, 4))):
            if t < len(y) / SR - .08: put(y, stone(s, v), t)
            t += gap; gap *= U(.55, .8); v -= U(3, 7)
    return y
def dust(n, a, top, fall, lo=60, hi=900):  # the rush of what pours down
    t = np.arange(n) / SR; e = np.where(t < a, 0, np.minimum(1, (t - a) / top) * np.exp(-np.maximum(0, t - a - top) / fall)); return bank(bp(noise(n), lo, hi, 1) * e * np.maximum(.2, wander(n, 14, .3)))
def crack(g=0., s=1., k=None):  # wood splits: fibres that tear one after another within some thousandths of a second, on the body of the trunk
    k = k or int(U(1, 4)); n = int(.3 * SR); y = Z(n); put(y, take(f'chop_{k}', 0, .10, s, 0, .0003, .05), 0); put(y, take(f'arrowwall_{k}', (.10, .125, .09)[k - 1], (.17, .20, .16)[k - 1], .8 * s, 1, .0004, .02), .004)
    for t in np.cumsum(rnd().exponential(.006, 9)): put(y, bank(wood(U(300, 700) * s, .06, .006, 1.6)), t, U(-16, -7))
    put(y, bank(wood(U(110, 160) * s, .25, .035)), 0, -8); put(y, bank(grains(.2 * SR, when(50, 0, .18, .08, 3), 900, 8000, .0004, .003)), 0, -14); return y * db(g)

def sword(n, k):
    s = n / SR; f = ((430, 612), (372, 545), (505, 668))[k - 1]; hits = (((0, 1), (.0042, .5), (.013, .7), (.031, .22)), ((0, 1), (.007, .75), (.019, .35), (.052, .3)), ((0, .9), (.0028, 1), (.011, .3), (.024, .42)))[k - 1]
    y = clash(s, f, (.10, .12, .10)[k - 1], hits, ((.03, .15, .11), (.05, .2, .10), (.03, .11, .09))[k - 1]); j = k % 3 + 1
    put(y, bank(iron(k, 0, None, (1.5, 1.35, 1.65)[k - 1])), 0, -2); put(y, bank(bp(noise(n), 1800, 11000, 1) * np.exp(-np.arange(n) / SR / .055) * np.maximum(.2, wander(n, 60, .4))), 0, -10); put(y, bank(iron(j, 0, .12, 1.9)), hits[1][0], -11); put(y, bank(take(f'shield_{k}', 0, .12, 1.5)), 0, -12)  # hilt and hand take the blow
    put(y, bank(take(f'click_{k}', 0, None, 1.2)), 0, -9); return y
def spear(n, k):
    y = Z(n); s = n / SR; a = .029; put(y, sweep(a + .05, [(0, 700), (.6, 1500), (1, 900)], [(0, .15), (.55, 1), (1, 0)], .9), 0, -15)
    put(y, clash(s - a, ((690, 910), (610, 1020), (760, 1000))[k - 1], (.040, .045, .05)[k - 1], ((0, 1), (.0035, .6), (.012, .3)), (.012, .06, .10)), a, 0); put(y, bank(iron(k, 0, .15, (2., 1.8, 2.15)[k - 1])), a, -8)
    put(y, bank(take(f'arrowwall_{k}', 0, .07, (1.1, .95, 1.2)[k - 1])), a, -3); put(y, bank(take(f'chop_{k}', 0, .16, (1.4, 1.25, 1.5)[k - 1], 0, .0004, .08)), a + .002, -6); put(y, bank(wood((380, 330, 420)[k - 1], .2, .03, 1.3)), a, -9)
    put(y, bank(take(f'arrowwall_{k % 3 + 1}', 0, .06, 1.3)), a + (.075, .10, .085)[k - 1], -14); return y  # the shafts knock together
def sabre(n, k):
    y = Z(n); s = n / SR; a = (.10, .135, .09)[k - 1]; put(y, sweep(.24, [(0, (620, 480, 420)[k - 1]), (.35, (1500, 1100, 760)[k - 1]), (1, (420, 380, 330)[k - 1])], [(0, .35), (.14, 1), (.45, .7), (1, 0)], 1., .3), 0, 0)
    put(y, sweep(.2, [(0, 2500), (.4, 5200), (1, 1900)], [(0, .1), (.35, 1), (1, 0)], .7), .0, -14)  # the edge hisses
    put(y, clash(s - a, ((560, 730), (640, 830), (520, 700))[k - 1], (.09, .085, .12)[k - 1], ((0, 1), (.004, .3)), (.0, .07, .16), .2), a, (-10, -9, -6)[k - 1]); put(y, bank(iron(k, 0, None, (2.1, 2.3, 1.9)[k - 1])), a, (-17, -16, -13)[k - 1]); return y
def cut(n, k):
    y = Z(n); a = (.075, .078, .088)[k - 1]; put(y, sweep(a + .06, [(0, (900, 700, 620)[k - 1]), (.5, (2300, 1900, 1700)[k - 1]), (1, 900)], [(0, .3), (.4, 1), (.8, .5), (1, 0)], 1.1), 0, -1); put(y, sweep(a + .02, [(0, 3000), (.5, 6000), (1, 2500)], [(0, .1), (.6, 1), (1, 0)], .7), 0, -13)
    put(y, bank(take(f'stab_{k}', 0, None, (1.05, .98, 1.1)[k - 1], 0, .0005, .06)), a, -1); put(y, bank(take(f'stab_{k % 3 + 1}', .05, None, 1.3, 0, .004, .06)), a + .03, -7); put(y, bank(take(f'pluck_{k}', .04, .15, 1.15, 0, .001, .06)), a, -10)
    put(y, bank(grains(n, a + rnd().beta(1.3, 3, 260) * .22, 900, 6500, .0008, .004)), 0, -12); return y  # cloth and flesh part: many small tears
def shoot(n, k):  # the string snaps forward and stops, the limbs of the bow shake, the arrow rushes off
    y = Z(n); s = n / SR; f = (92, 78, 104)[k - 1]; put(y, bank(modes(np.array([1, 2.02, 3.07, 4.15, 5.3, 6.4]) * f * 1.6, [.045, .035, .028, .02, .015, .01], [1, .9, .8, .6, .5, .4], .25, .003)), .004, -6)
    put(y, bank(take(f'chop_{k}', 0, .07, (1.3, 1.1, 1.45)[k - 1], 0, .0003, .03)), .0, -2); put(y, bank(take(f'pluck_{k}', .052, .09, 1.5)), 0, -9); put(y, bank(wood((210, 170, 240)[k - 1], .25, .04)), .003, -5); put(y, bank(take(f'click_{k}', 0, .03, 1.4)), (.017, .022, .015)[k - 1], -5); put(y, bank(take(f'chop_{k % 3 + 1}', 0, .05, 1.5, 0, .0003, .03)), (.017, .022, .015)[k - 1], -5)
    put(y, sweep((.15, .19, .2)[k - 1], [(0, 1500), (.15, 2700), (1, 800)], [(0, .2), (.08, 1), (.3, .3), (1, 0)], 1.2, .3), .012, (-9, -11, -14)[k - 1]); put(y, quiver(f * .9, s - .03, (.055, .07, .10)[k - 1]), .008, (-15, -14, -8)[k - 1])  # the string goes on humming
    put(y, bank(take(f'error_{k}', 0, .09, 1.1)), .015, -9)
    if k > 1: put(y, bank(take(f'pluck_{k}', .05, .1, 1.7)), s * (.42, .5)[k - 2], -25)  # the archer's hand falls back
    return y
def matchlock(n, k):
    y = Z(n); s = n / SR; q = (1.62, 1.48, 1.75)[k - 1]; put(y, bank(take(f'cannon_{(1, 3, 1)[k - 1]}', 0, None, q, 0, .0003, .3)), 0, 0); put(y, bank(take(f'cannon_{(3, 1, 2)[k - 1]}', 0, .5, q * 1.2, 0, .0003, .3)), .002, -6); t = np.arange(n) / SR
    y += .8 * bank(noise(n) * np.minimum(1, t / .0004) * np.exp(-t / .010)) + .42 * bank(hp(noise(n), 900, 1) * np.exp(-t / .045)) + .2 * bank(bp(noise(n), 300, 2600, 1) * np.exp(-t / .16))  # the crack of the powder, its fire, the smoke that rushes out
    w = Z(n); i = np.arange(int(.0065 * SR)); w[:len(i)] = np.interp(i / len(i), [0, .04, .96, 1], [0, 1, -1, 0]); y += .55 * w + put(Z(n), bank(thump(150, 62, .4, .05)), 0, -7)
    for d, g, c in ((.093, -17, 2400), (.171, -20, 1700), (.31, -23, 1200), (.52, -27, 800)): d *= (1, 1.15, .88)[k - 1]; put(y, lp(y[:int(.5 * SR)].copy(), c, 1) * np.interp(np.arange(int(.5 * SR)) / SR, [0, .25, .5], [1, .4, 0]), d, g)  # woods and walls give it back
    
    for c, d in ((900, .30), (2600, .14)): low = sosfiltfilt(hz(c, 'low', 1), y); y = low + (y - low) * np.exp(-np.maximum(0, t - .06) / d)
    return y * np.interp(t, [0, .3, s * .55, s * .97], [1, .75, .35, .02])  # the far away gives back only what is low
def ballstone(n, k):
    y = Z(n); s = n / SR; q = (.8, .72, .88)[k - 1]; put(y, bank(take(f'cannon_{k % 3 + 1}', .02, .8, q * 1.1, 0, .002, .5)), 0, -9); put(y, bank(thump(125, 46, .7, .12)), 0, -1); put(y, bank(take(f'ballearth_{k}', 0, .5, q, 0, .0003, .3)), 0, -3); put(y, bank(take(f'tusk_{k}', 0, .13, q)), 0, -4)
    put(y, bank(take(f'pick_{k}', 0, .3, q * .8, 0, .0003, .15)), 0, -3); put(y, bank(take(f'arrowwall_{k}', 0, None, .55, 0, .0003, .15)), .003, -5)  # the stones burst
    for t in np.cumsum(rnd().exponential(.018, 9)): put(y, stone(lu(.9, 2.), U(-16, -8)), t)
    rubble(y, .10, s * .93, 34, (.8, 2.8), .2, -6, 9); y += dust(n, 0, .015, .26, 60, 2600) * db(-13); put(y, bank(grains(n, when(900, .02, s * .9, .15, 2.2), 400, 6000)), 0, -17); return y
def ramming(n, k):  # the rammer drives the charge home: wood and cloth in a tube of bronze, closed behind
    y = Z(n); q = (.95, .85, 1.08)[k - 1]; put(y, bank(take(f'tusk_{k}', 0, .15, q, 0, .0004, .07)), 0, 0); put(y, bank(take(f'shield_{k}', 0, .25, q * .85, 0, .0004, .12)), 0, -5); put(y, bank(thump(110, 66, .4, .08)), 0, -3)
    put(y, bank(modes(np.array([88, 262, 437, 455, 610, 1010]) * q, [.07, .055, .05, .045, .03, .015], [.9, .7, 1, .8, .35, .15], .7, .006)), .002, -10); e = noise(n) * np.exp(-np.arange(n) / SR / .075); put(y, bank(sum(bp(e, f * q * .8, f * q * 1.25, 1) * a for f, a in ((88, 1.), (262, .8), (445, .9), (900, .25)))), .002, -5); put(y, bank(iron(k, 0, None, .8 * q)), .003, -21); put(y, bank(take(f'error_{k}', .13, None, .7 * q)), .13, -14); return y
def gunfall(n, k):
    y = Z(n); s = n / SR; q = (.9, .82, .98)[k - 1]; put(y, crack(-5, .9, k), 0); put(y, crack(-9, 1.2, k % 3 + 1), .035); a = .065
    put(y, bank(take(f'ram_{k}', 0, None, q, 0, .0004, .12)), a, 0); put(y, bank(take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .5, q, 0, .0008, .25)), a, -2); put(y, bank(thump(105, 45, .6, .11)), a, -1); put(y, crack(-4, .7, (k + 1) % 3 + 1), a + .05)
    for t, g in ((.20, -12), (.29, -10), (.37, -14)): put(y, crack(g, U(.8, 1.3)), a + t)
    b = (.70, .78, .62)[k - 1]; put(y, bank(iron(k, 0, .22, .50)), b, -16); put(y, bank(iron(k % 3 + 1, 0, .2, .62)), b + .002, -17); put(y, bank(thump(92, 50, .4, .09)), b, -3); put(y, bank(take(f'tusk_{k}', 0, .13, .7)), b, -5)  # the barrel strikes the ground
    for d, g, p in ((.185, -8, .75), (.33, -13, .9), (.43, -18, 1.)):  # and rolls against the wheel
        if b + d < s - .08: put(y, bank(take(f'chop_{int(U(1, 4))}', 0, .2, p, 0, .0004, .1)), b + d, g + 1); put(y, bank(iron(int(U(1, 4)), 0, None, p * .8)), b + d, g - 8); put(y, bank(thump(130 * p, 70, .2, .04)), b + d, g)
    put(y, bank(grains(n, when(420, a, s * .95, .2, 2), 500, 7000, .0006, .005)), 0, -17); y += dust(n, a, .02, .2, 70, 1500) * db(-17); return y * np.interp(np.arange(n) / SR, [0, b + .1, s], [1, 1, .12])
def hammer(n, k):
    y = Z(n); q = (1., .94, 1.05)[k - 1]; put(y, bank(take(f'built_{k}', 0, .27, q, 0, .0002, .1)), 0, 0); put(y, bank(take(f'chop_{k}', 0, .09, 1.05 * q, 0, .0003, .05)), 0, -5); put(y, bank(wood((345, 315, 370)[k - 1], .25, .018, 1.)), .0, -9); put(y, bank(wood(150 * q, .25, .035)), 0, -8); return y
def collapse(n, k):
    y = Z(n); s = n / SR; a = (.27, .25, .285)[k - 1]; q = (.8, .74, .86)[k - 1]
    for t, g in ((0, -9), (.06, -12), (.13, -7), (.19, -9)): put(y, crack(g, U(.6, .9)), t * a / .27 + U(0, .01))
    j = k % 3 + 1; put(y, bank(take(f'cannon_{j}', .03, 1.2, .95, 0, .01, .8)), a, -7); put(y, bank(take(f'ballearth_{k}', 0, .9, q, 0, .0008, .4)), a, -2); put(y, bank(take(f'gate_close_{k}', (.36, .32, .40)[k - 1], None, q, 0, .001, .2)), a, -3); put(y, bank(take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .6, q * .9, 0, .001, .3)), a + .03, -2)
    put(y, bank(take(f'ram_{j}', 0, None, q * .9, 0, .001, .15)), a + .13, -4); put(y, bank(take(f'built_{j}', BEAM[j - 1], BEAM[j - 1] + .5, q, 0, .001, .25)), a + .31, -6); put(y, bank(take(f'elephantfall_{k}', .35, 1.1, .9, 0, .02, .4)), a + .1, -9); put(y, bank(take(f'ballearth_{j}', 0, .8, q * .9, 0, .001, .4)), a + .55, -8)
    for t, g in ((.08, -9), (.2, -11), (.38, -10), (.52, -14), (.8, -16)): put(y, crack(g, U(.6, 1.)), a + t)
    rubble(y, a + .02, s * .97, 85, (1., 4.5), .3, -4, 6); y += dust(n, a, .04, .75, 55, 1700) * db(-9) + dust(n, a, .1, 1., 1200, 6000) * db(-23); put(y, bank(grains(n, when(1500, a, s * .97, .3, 1.2), 300, 5500)), 0, -14); return y * np.interp(np.arange(n) / SR, [0, s * .85, s], [1, .9, .1])
def leaves(n, times, g0):  # twigs and leaves: many small pulls at a bush and branches that break, at random heights, times and distances
    y = Z(n)
    for t, g in zip(times, g0): j = int(U(1, 4)); a = U(.0, .22); put(y, lp(take(f'pluck_{j}', a, a + U(.05, .16), lu(.65, 1.5), 0, .008, .03), lu(2500, 12000), 1), t, g + U(-9, 0))
    return y
def treefall(n, k):
    y = Z(n); s = n / SR; b = (1.05, 1.12, .98)[k - 1]; q = (.8, .74, .86)[k - 1]; t = 0; gap = .15
    while t < b * .62: put(y, crack(U(-9, -1) if t else -1, U(.55, .85)), t); t += gap * U(.6, 1.3); gap *= .84  # the fibres go, one after another, faster and faster
    put(y, bank(groan(b * .8, [26, 34, 55, 90, 130], [.3, .8, 1, .7, .2], 1.05)), .05, -11)
    e = np.interp(np.arange(n) / SR, [0, .25, b - .02, b + .05, b + .6, s], [0, .02, .6, 1, .3, .05]); y += bank(bp(noise(n), 700, 7000, 1) * e * np.maximum(.1, wander(n, 11, .4))) * db(-15)  # the crown rushes through the air
    ts = np.concatenate([.3 + (b - .3) * rnd().beta(3, 1, 45), b + U(0, 1, 120) ** 1.4 * (s - b - .2)]); ts = ts[ts < s - .15]; y += leaves(n, ts, np.interp(ts, [0, b, b + .3, s], [-16, -6, -4, -9]))
    put(y, bank(take(f'built_{k}', BEAM[k - 1], BEAM[k - 1] + .8, q * .85, 0, .001, .4)), b, 0); put(y, bank(take(f'ballearth_{k}', 0, .9, q, 0, .001, .4)), b, -4); put(y, bank(take(f'elephantfall_{k % 3 + 1}', .4, 1.2, .95, 0, .01, .4)), b, -10); put(y, bank(thump(100, 44, .8, .14)), b, 0); put(y, bank(take(f'ram_{k}', 0, None, q * .8, 0, .001, .2)), b + .15, -6)
    for d in np.concatenate([rnd().exponential(.35, 9), U(.3, s - b - .4, 9)]): t = b + .03 + d; t < s - .3 and put(y, crack(-6 - 4 * d + U(-7, 1), lu(.75, 1.7)), t)  # branches break under it
    put(y, bank(grains(n, b + rnd().exponential(.6, 1100), 500, 8000, .0005, .004)), 0, -14); return y * np.interp(np.arange(n) / SR, [0, s * .75, s], [1, .8, .05])
def groan(secs, rate, loud, f0):  # like creak() of clean_sounds.py, but every slip is of another strength, breadth and place, two of them run side by side, and the wood round them is large
    n = int(secs * SR + .5); y = Z(n)
    for j in range(2):
        q = curve(n, list(zip(np.linspace(0, 1, len(rate)), rate))) * (1, .73)[j] * np.maximum(.35, wander(n, 9, .28)); ph = np.cumsum(q) / SR; at = np.where(np.diff(np.floor(ph)) > 0)[0]; e = Z(n + 400)
        for i in at: i = min(n - 1, max(0, i + int(U(-.25, .25) * SR / q[i]))); m = int(lu(8, 160)); g = lu(.12, 1.) * np.interp(i / n, np.linspace(0, 1, len(loud)), loud); e[i:i + m] += g * np.hanning(m) * (1 + 1.2 * noise(m)) / m ** .5; c = int(lu(1, 5)); [e.__setitem__(slice(p, p + 6), e[p:p + 6] + g * U(.1, .4) * noise(6)) for p in (i + rnd().integers(20, 300, c)) if p < n]
        f = f0 * np.array([95, 142, 205, 290, 410, 560, 760, 1010, 1370, 1900, 2700]) * U(.88, 1.12, 11); h = sum(a * modes([v], [d], [1.], .16, .0005) for v, a, d in zip(f, [.5, .7, .9, 1, .95, .9, .7, .6, .45, .3, .18], np.geomspace(.028, .002, 11))); y += fftconvolve(e, h)[:n] * (1, .7)[j]
    return fade(y, .02, .06)
def creak_(n, k):  # the trunk groans, wood on wood that sticks and slips, and single fibres go
    y = Z(n); s = n / SR
    for a, b, r, g, f in (((.0, .42, [11, 17, 14, 22], -8, .62), (.40, .45, [15, 24, 33, 28], -4, .55), (.88, .8, [13, 20, 38, 62, 70], 0, .6)), ((.0, .75, [14, 19, 25, 21, 30], -3, .52), (.72, .5, [12, 18, 16], -8, .6), (1.15, .95, [16, 26, 44, 72, 60], 0, .55)))[k - 1]: put(y, bank(groan(b, np.array(r) * 1.7, [.05, .7, 1, .9, .1], f * 1.7)), a, g)
    for t, g in (((.27, -14), (.78, -3), (1.17, -6), (1.55, -4)), ((.04, -8), (.61, -9), (.98, -5), (1.24, -7), (1.72, -3), (1.93, -9)))[k - 1]: put(y, crack(g, U(.5, .75)), t)
    e = np.interp(np.arange(n) / SR, [0, .2, s * .8, s], [.2, .7, 1, .1]); y += bank(lp(noise(n), 210, 2) * e * np.maximum(.05, wander(n, 9, .6))) * db(-9)  # the weight of the tree works in the ground
    return y

# ------------------------------------------------------------------ thunder: a flash some kilometres long, bent at every step; each piece of it sends out one push of air, and the far ones come later
def flash(secs, near, tall, sideways, tail):
    n = int(secs * SR + .5); m = 5000; d = rnd().standard_normal((m, 3)); d = gaussian_filter1d(d, 3, axis=0) + 1.6 * gaussian_filter1d(rnd().standard_normal((m, 3)), 60, axis=0) * 6; d[:, 2] = np.abs(d[:, 2]) * .8; d[:, 0] += sideways; p = np.cumsum(d, 0); p *= tall / np.abs(p).max(); p[:, 1] += near
    r = np.sqrt((p ** 2).sum(1)); t = (r - r.min()) / 340; q = np.linalg.norm(np.gradient(p, axis=0), axis=1); ax = np.abs((np.gradient(p, axis=0) * p).sum(1) / (q * r + 1e-9)); a = q * (1 - .85 * ax) / r * np.repeat(lu(.25, 2.2, m // 50), 50); y = Z(n + SR); i = (t * SR).astype(int); g = i < n; np.add.at(y, i[g], a[g] * np.sign(U(-.15, 1, g.sum())))
    w = np.interp(np.linspace(0, 1, int(.019 * SR)), [0, .06, .94, 1], [0, 1, -1, 0]); y = fftconvolve(y, w)[:n + SR]; h = noise(int(tail * 3 * SR)) * np.exp(-np.arange(int(tail * 3 * SR)) / SR / tail); h = lp(h, 500, 1); h *= np.minimum(1, np.arange(len(h)) / SR / .12); return (y + fftconvolve(y, h / np.sqrt((h ** 2).sum()))[:len(y)] * 1.1)[:n]
def ring_band(x, lo, hi, a=2, b=2): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / hi) ** (2 * b)) / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * a)), len(x))  # as in tools/sound/rain.py
def rolling(n, k, top, rise, near, far):
    s = n / SR; t = np.arange(n) / SR; y = Z(n); starts = far
    for a, g, dist, tall in starts: x = bank(flash(s, dist, tall, U(-.3, .3), U(1.2, 1.8))); x = ring_band(np.concatenate([x, Z(SR)]), 40, top * (1 if g > -4 else .75), 2, 2.5)[:n]; put(y, fade(x, .01, .01), a, g)
    soft = np.convolve(np.abs(y), np.ones(4000) / 4000, 'same'); y /= np.sqrt(1 + (soft / (np.percentile(soft, 80) + 1e-9)) ** .75)  # no single hard blow: it frightens nobody
    r = ring_band(noise(n), 45, top * .8, 2, 2.5) * np.interp(t, [0, .8, s * .45, s], [.1, 1, .6, 0]) * np.maximum(.1, wander(n, 1.6, .4)); y = bank(y) + .2 * bank(r)
    return y * np.sin(np.clip(t / rise, 0, 1) * np.pi / 2) ** 2 * np.minimum(1, (s - t) / 1.8) ** 2 * np.interp(t, [0, s * .3, s * .65, s], [1, 1, .5, .18])
def thunder(n, k): return rolling(n, k, (250, 230)[k - 1], (.45, .8)[k - 1], 1, (((0, 0, 1500, 2600), (1.7, -2, 2100, 2200), (3.9, -5, 2600, 2400)), ((0, -3, 2400, 2400), (1.2, 0, 1900, 2600), (3.4, -4, 2800, 2200)))[k - 1])
def thunder_near(n, k): return rolling(n, k, (500, 560)[k - 1], (.16, .3)[k - 1], 1, (((0, 0, 900, 2300), (.9, -3, 1500, 2400), (3.1, -6, 2300, 2300)), ((0, -1, 1000, 2600), (1.6, 0, 1300, 2300), (4.2, -6, 2400, 2400)))[k - 1])

# ------------------------------------------------------------------ rounds: everything is laid on a ring, so the end runs into the beginning by itself
def lay(y, x, t, g=0.): i = (int(t * SR) + np.arange(len(x))) % len(y); np.add.at(y, i, x * db(g)); return y
def hue(n, pts, rough=0.):  # rushing on a ring with a given colour: (Hz, dB)
    f = np.fft.rfftfreq(n, 1 / SR); return bank0(np.fft.irfft(np.fft.rfft(noise(n)) * db(np.interp(np.log(np.maximum(f, 15)), [np.log(p) for p, v in pts], [v for p, v in pts])), n))
def bank0(x): return x / np.sqrt((x ** 2).mean())
def tide(n, deep, lo, hi):  # slow coming and going between lo and hi times a second, itself a round, around 1
    s = n / SR; f = np.fft.rfftfreq(n, 1 / SR); X = np.zeros(len(f), complex); g = (f >= lo) & (f <= hi); X[g] = (rnd().standard_normal(g.sum()) + 1j * rnd().standard_normal(g.sum())) / np.sqrt(f[g]); x = np.fft.irfft(X, n); return np.maximum(.03, 1 + deep * x / x.std())
def echo_ring(x, secs, lo, hi):  # the place round it, on the ring
    n = len(x); h = noise(n) * np.exp(-np.arange(n) / SR / secs); f = np.fft.rfftfreq(n, 1 / SR); H = np.fft.rfft(h) / np.sqrt(1 + (f / hi) ** 4) / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4); w = np.fft.irfft(np.fft.rfft(x) * H, n); return w / np.sqrt((h ** 2).sum())
def bubbles(n, per_s, fa, fb, slope, ring=(8, 26), climb=.1, gather=0.):  # water: every sound of a stream is a bubble that closes and rings, the small ones high and short; `gather`: they come in heaps
    s = n / SR; N = int(per_s * s); y = Z(n); t = U(0, s, N)
    if gather: c = U(0, s, int(s * 3)); m = rnd().random(N) < gather; t[m] = (c[rnd().integers(0, len(c), m.sum())] + rnd().exponential(.10, m.sum())) % s
    for a in t:
        f = lu(fa, fb); q = U(*ring); d = min(.06, q / (np.pi * f)); m = int(6 * d * SR) + 20; u = np.arange(m) / SR; g = (f / fa) ** slope * min(3., rnd().lognormal(-.6, .7)); w = 2 * np.pi * f * (u + climb * U(0, 1.6) * u * u / (12 * d)); y_ = np.sin(w + U(0, 6.28)) * np.exp(-u / d) * np.minimum(1, u / min(.0015, 1.2 / f)) * g; i = int(a * SR)
        if i + m <= n: y[i:i + m] += y_
        else: lay(y, y_, a)
    return y
def river(n, k):  # close by: a broad even flow, over it the talk of the water at stones and roots
    flow = hue(n, ((60, -14), (200, -5), (500, 0), (1200, -2), (3000, -9), (8000, -17), (16000, -27))) * tide(n, .10, .1, .8); lap = hue(n, ((60, -30), (300, -4), (900, 0), (2500, -8), (9000, -26))) * np.maximum(0, tide(n, .5, .3, 2.6) - .55)
    small = bubbles(n, 1500, 900, 6500, -.75, gather=.35) * tide(n, .22, .15, 1.2); big = bubbles(n, (75, 60)[k - 1], 260, 1100, -.35, (9, 22), .16, .7) * tide(n, .35, .1, .6); y = bank0(flow) * .62 + bank0(lap) * .30 + bank0(small) * .55 + bank0(big) * (.36, .33)[k - 1]
    return y + echo_ring(y, .05, 200, 3000) * .3
def singer(n, f, rate, pulse, chirp, gap, near, turn=.02, on=.95):  # one cricket: a wing strikes `rate` times a second for `chirp` pulses, then rests `gap` s; each stroke is a short swelling of nearly one tone
    s = n / SR; y = Z(n); t = U(0, gap + chirp / rate); per = chirp / rate + gap; N = max(1, round(s / per)); f = f * U(.985, 1.015); talk = tide(n, .5, .05, .25)
    for c in range(N):
        a = (t + c * s / N + U(-.12, .12) * gap) % s; loud = db(U(-3, 0)) * min(1.2, talk[int(a * SR) % n]); own_ = f * U(1 - turn / 3, 1 + turn / 3); m0 = max(1, chirp + int(U(-1.5, 1.5) if chirp > 3 else 0))
        for j in range(m0):
            m = int(pulse * U(.92, 1.08) * SR); u = np.linspace(0, 1, m); e = np.sin(np.pi * u ** .8) ** 1.4 * (1 + .12 * np.sin(2 * np.pi * 3 * u + 1)); q = own_ * (1 + turn * (.5 - u) + .003 * rnd().standard_normal()); w = 2 * np.pi * np.cumsum(q) / SR + U(0, 6)
            x = (np.sin(w) + .10 * np.sin(2 * w + 1) + .03 * np.sin(3 * w)) * e * (1 + .05 * noise(m)) * loud * U(.8, 1) * np.interp(j / m0, [0, .2, .8, 1], [.55, 1, 1, .7]); lay(y, x, a + (j + U(-.02, .02)) / rate)
    y = bank(y); r = echo_ring(y, .09, 1500, 9000); return (y * near + bank(r) * (1 - near) * .8) * near ** .5
def field(n, k, forest=0):  # many of them, two or three near, a whole meadow far off that melts into one shimmer
    y = Z(n)
    near = (((4350, 28, .021, 16, .52, 1.), (4620, 31, .018, 4, .75, .42), (3980, 26, .022, 3, .95, .34)), ((4620, 30, .020, 13, .56, 1.), (5600, 52, .011, 9, .27, .36), (4150, 27, .022, 4, .85, .40)))[k - 1]
    for f, r, p, c, g, q in near: y += singer(n, f, r, p, c, g, q)
    for _ in range(16): f = lu(3700, 5300) if U(0, 1) < .8 else lu(5500, 7200); y += singer(n, f, U(24, 40), U(.012, .02), int(U(3, 14)), U(.2, .7), U(.08, .18)) * db(U(-15, -9))
    mead = hue(n, ((500, -60), (2500, -28), (3700, -6), (4400, 0), (5200, -5), (7000, -22), (12000, -30))) * tide(n, .15, .1, 1.) * tide(n, .25, 18, 45); high = hue(n, ((5000, -60), (8500, -12), (11500, 0), (14000, -6), (17000, -30))) * tide(n, .25, .08, .5) * (1 + .5 * np.sin(2 * np.pi * round(n / SR * (43, 37)[k - 1]) * np.arange(n) / n) * tide(n, .2, .5, 4)); air_ = hue(n, ((80, -20), (300, -6), (900, 0), (2500, -6), (8000, -16)))
    m = np.sqrt((y ** 2).mean()); return y + mead * m * .12 + high * m * (.14, .18)[k - 1] + (0 if forest else air_ * m * .05)
def crickets(n, k): return field(n, k)
def fire(n, k):  # flames that flutter, gas that hisses from the wood, and the crackling: pops in heaps, a few loud, very many faint, each with a sound of its own
    s = n / SR; roar = hue(n, ((30, -30), (70, -6), (130, 0), (240, -3), (500, -14), (1500, -24), (6000, -34))) * np.maximum(.35, tide(n, .28, 1.5, 9)) * tide(n, .15, .1, 1.); hiss = hue(n, ((1000, -34), (3500, -14), (7000, 0), (10000, -4), (15000, -12))) * np.maximum(.45, tide(n, .20, .2, 3) * tide(n, .14, 8, 40)); y = roar * .8 + hiss * (.17, .20)[k - 1]; p = Z(n)
    t = 0; heap = 0
    while t < s:
        t += rnd().exponential(.012 if heap > 0 else (.115, .10)[k - 1]); heap = heap - 1 if heap > 0 else int(rnd().exponential(5)) if U(0, 1) < .22 else 0; a = min(3.4, rnd().lognormal(-.55, .85)); f = lu(1100, 9500) / (1 + .12 * a); d = lu(.00025, .0022) * (1 + .15 * a); m = int(8 * d * SR) + 30; u = np.arange(m) / SR
        x = np.exp(-u / d) * (np.sin(2 * np.pi * f * u + U(0, 6)) + .55 * np.sin(2 * np.pi * f * U(1.4, 2.3) * u) + .8 * rnd().standard_normal(m)) * np.minimum(1, u / .00008) * a; lay(p, x, t)
        if a > 1.5: v = bank(wood(lu(260, 620), .12, .008, 1.5)) * a * .55; lay(p, v, t + .0003)  # the log itself knocks
    return y + (p + echo_ring(p, .035, 300, 6000) * .35) * 5.
def owl(n, y, t, g, f):  # an owl far off in the trees: two soft calls, the second longer and falling
    for d, l, a in ((0, .30, .8), (.95, .85, 1.)):
        m = int(l * SR); u = np.linspace(0, 1, m); q = f * np.interp(u, [0, .15, .5, 1], [.94, 1.01, 1., .93]) * (1 + .006 * np.sin(2 * np.pi * 5.5 * l * u) + .002 * lp(noise(m), 30) * 10); w = 2 * np.pi * np.cumsum(q) / SR; e = np.interp(u, [0, .12, .5, .85, 1], [0, .8, 1, .6, 0]) * (1 + .1 * (l > .5) * np.sin(2 * np.pi * 9 * l * u)); lay(y, fade((np.sin(w) + .10 * np.sin(2 * w + .5) + .05 * np.sin(3 * w)) * e + .05 * bp(noise(m), f * .7, f * 2.2, 1) * e, .04, .1) * a, t + d, g)
    return y
def night_forest(n, k):  # insects near and far, frogs at a pond, an owl, hardly a breath of wind in the leaves
    y = Z(n); w = take(f'wind_{k}'); assert len(w) == n; y += bank0(lp(w, 900, 1)) * .8; ins = field(n, k, 1); y += bank0(ins) * .62 * tide(n, .12, .05, .15); far = Z(n)
    for t0, m in ((1.2, 4), (8.6, 5), (15.3, 3)) if k == 1 else ((3.4, 4), (11.2, 3), (16.4, 5)):
        for j in range(m): lay(far, lp(take(f'frog_{int(U(1, 4))}', 0, None, U(.88, 1.12), 0, .02, .1), 3200, 1), t0 + j * U(.72, .98), U(-8, 0))
    for t in ((6.1, 14.9) if k == 1 else (6.9, 18.6)): owl(n, far, t, -12, (392, 352)[k - 1])
    far = far / np.sqrt((far ** 2).mean()); return y + far * .42 + bank0(echo_ring(far, .22, 200, 2500)) * .30
def village(n, k):  # at work, some way off: a mallet, an axe, a cock, a goat, a dog, fowl, some people, whose words are cut so short that none can be understood
    y = Z(n); s = n / SR; w = take(f'wind_{k}'); bed = bank0(lp(w, 900, 2)) * .055; fs = sorted(f for f in glob.glob(VOICE + '*0.mp3') if re.search('_(' + '|'.join(PEOPLE) + r')0\.mp3$', f)); V = [rd(f) for f in fs]; V = [v / (np.sqrt((v ** 2).mean()) + 1e-6) for v in V]; USED[NOW[0]].add('voices'); talk = Z(n)
    for p in range(7):
        q, g, who = U(.9, 1.1), -U(0, 8), PEOPLE[p % 6]; own_ = [v for f, v in zip(fs, V) if f'_{who}0' in f]; t = U(0, s); end = t + s
        while t < end - .6: v = own_[int(U(0, len(own_)))]; L = U(.2, .5); a = U(0, max(.01, len(v) / SR - L)); x = lp(fade(pitch(v[int(a * SR):int((a + L) * SR)], q), .05, .09), 1500, 1); lay(talk, x, t, g + U(-4, 2)); t += len(x) / SR * U(.8, 1.05) + (U(1.2, 3.5) if U(0, 1) < .3 else 0)
    y += bank0(talk) * .065
    A, B, C = (((.95, .70, 7), (11.5, 1.47, 4), 8.0), ((2.0, .73, 6), (12.2, 1.52, 4), 9.3))[k - 1]
    for j in range(A[2]): lay(y, bank(lp(take(f'built_{1 + j % 3}', 0, .27, U(.72, .78), 0, .0004, .1), 2600, 1)), A[0] + j * A[1] + U(-.03, .03), U(-9.5, -7) + 14)  # a mallet
    for j in range(B[2]): lay(y, bank(lp(take(f'chop_{1 + j % 3}', 0, None, U(.85, .95), 0, .0004, .15), 3000, 1)), B[0] + j * B[1] + U(-.06, .06), U(-8, -6) + 11)  # an axe
    lay(y, bank(lp(take(f'cock_{k}', 0, None, U(.97, 1.03), 0, .02, .1), 3200, 1)), C, 1.5); lay(y, bank(lp(take(('goat_1', 'goat_3')[k - 1], 0, None, .98, 0, .02, .1), 3000, 1)), (17.4, 17.7)[k - 1], 0); lay(y, bank(lp(take(('cow_1', 'cow_3')[k - 1], 0, None, .97, 0, .1, .3), 1300, 1)), (10.0, 10.4)[k - 1], -2)
    for t, g in (((6.0, -6), (6.42, -4), (16.55, -8)), ((7.6, -7), (16.3, -5), (16.75, -4)))[k - 1]: x = own(f'bark_{1 + k}'); lay(y, bank(lp(pitch(x, U(.94, 1.)), 2600, 1)), t, g + 3)
    for t in ((3.3, 14.6), (.6, 14.2))[k - 1]: lay(y, bank(lp(take(f'hen_{int(U(1, 4))}', 0, None, U(.95, 1.05), 0, .02, .1), 3000, 1)), t, -5)
    return y + echo_ring(y, .16, 180, 1800) * .30 + bed
# rain: the owner's choice was the first version. The calculated layers are the very same (same row of chances as in tools/sound/rain.py); where recordings of rain lay under them there is now rushing made of drops
RAIN = np.random.default_rng(1576)
def r_swell(n, depth, waves): t = np.arange(n) / n * 2 * np.pi; s = sum(np.sin(k * t + RAIN.uniform(0, 6.28)) / k ** 0.5 for k in waves); return 1 + depth * s / np.abs(s).max()
def pour(n, per_s, fa, fb, slope, soft):  # drops so many that they melt: single swings of each height, laid down by their number, and a rushing below them
    m = 60; y = Z(n); f = np.exp(np.linspace(np.log(fa), np.log(fb), m)) * U(.98, 1.02, m)
    for q in f:
        N = rnd().poisson(per_s * n / SR / m); e = np.bincount(rnd().integers(0, n, N), rnd().lognormal(-.5, .8, N) * np.sign(U(-1, 1, N)), n); d = U(3, 9) / (np.pi * q) * 2; u = np.arange(int(8 * d * SR)) / SR; h = np.sin(2 * np.pi * q * u) * np.exp(-u / d) * np.minimum(1, u * q / 1.5); H = np.fft.rfft(np.concatenate([h, Z(n - len(h))])); y += np.fft.irfft(np.fft.rfft(e) * H, n) * (q / fa) ** slope
    return bank0(y) + soft * hue(n, ((fa / 3, -24), (fa, -3), ((fa * fb) ** .5, 0), (fb, -6), (fb * 3, -30)))
def rain_hush(n, k):
    global RAIN
    RAIN = np.random.default_rng(1576); far = RAIN.standard_normal(n); sw = r_swell(n, 0.16, (2, 3, 5, 7)); x = bank0(ring_band(pour(n, 9000, 220, 2600, -.35, .8), 160, 1300)) + .8 * bank0(ring_band(pour(n, 5000, 260, 2200, -.3, .9), 160, 1100)) + .7 * bank0(ring_band(far, 140, 520, 2, 1.5)); return ring_band(x, 130, 2200) * sw
def rain_patter(n, k):
    global RAIN
    RAIN = np.random.default_rng(1576); RAIN.standard_normal(OLD['rain_hush_1']['n']); r_swell(1000, .16, (2, 3, 5, 7)); d = Z(n); secs = n // SR
    for _ in range(secs * 260): m = int(SR * RAIN.uniform(0.003, 0.011)); t = np.arange(m * 3) / SR; f = RAIN.uniform(500, 2100); i = RAIN.integers(n); p = RAIN.uniform(0, 6); x = np.sin(2 * np.pi * f * t + p) * np.exp(-t * SR / m * 1.8) * np.minimum(1, t / 0.0009) * min(0.75, RAIN.lognormal(-1.2, 0.6)); d[(i + np.arange(len(x))) % n] += x
    x = bank0(ring_band(d, 350, 2600)) + .75 * bank0(ring_band(pour(n, 3500, 420, 3200, -.3, .7), 400, 2400)); return ring_band(x, 300, 3000) * r_swell(n, 0.12, (1, 3, 4))

# ------------------------------------------------------------------ voices of animals. A throat: folds that open and shut (their pitch moves, no two swings alike, sometimes every second one is weaker), breath between them, and above them a mouth whose hollows move
def smooth(n, hz_): return bank0(gaussian_filter1d(noise(n + 8), SR / hz_ / 6))[:n]
def throat(secs, tune, hollows, loud, breath=.1, rough=.02, half=0., sharp=.12, shake=(0, 0), growl=0., second=None, damp=1.):
    """tune: (part, Hz); hollows: lists of (part, Hz, width, strength); loud: (part, strength); breath: share of rushing; rough: how far swings differ; half: how much weaker every second swing is (part, 0..1);
    sharp: how sudden the folds shut (small: bright); shake: (times a second, part of the pitch); growl: noise in the pitch, for hoarse calls; second: another, deeper voice at the same time (tune, strength)"""
    S = 2 * SR; n = int(secs * SR + .5); m = 2 * n; u = np.linspace(0, 1, m); t = np.arange(m) / S
    def slow(hz_, a): v = gaussian_filter1d(noise(n + 8), SR / hz_ / 6)[:n]; return np.repeat(v / v.std(), 2) * a
    def folds(tn, hf, sh):
        f = np.exp(np.interp(u, [p for p, v in tn], [np.log(v) for p, v in tn])) * (1 + shake[1] * np.sin(2 * np.pi * np.cumsum(shake[0] * (1 + slow(4, .12))) / S)) * (1 + slow(18, .006 + rough * .35) + slow(120, rough + growl)); ph = np.cumsum(np.maximum(20, f)) / S; i = ph.astype(int); q = ph - i; N = i.max() + 2; g = np.maximum(.05, 1 + rough * 4 * rnd().standard_normal(N)); g[::2] *= 1 - (np.interp(np.arange(0, N, 2) / N, *zip(*hf)) if hf else 0)
        o = np.where(q < .62, .5 - .5 * np.cos(np.pi * q / .62), np.where(q < .62 + sh, .5 + .5 * np.cos(np.pi * (q - .62) / sh), 0)); return np.gradient(o * g[i], ph + 1e-12 * np.arange(m)) * 0 + np.concatenate([[0], np.diff(o * g[i])]) * S / np.maximum(f, 20) / 6, o
    x, o = folds(tune, half if isinstance(half, list) else [(0, half), (1, half)], sharp)
    if second: x2, o2 = folds(second[0], None, sharp * 1.3); x = x + x2 * np.interp(u, *zip(*second[1])) if isinstance(second[1], list) else x + second[1] * x2
    b = hp(noise(m), 500, 1); b = b * (.35 + .65 * o) * (np.interp(u, *zip(*breath)) if isinstance(breath, list) else breath); x = (x + b * 1.2); y = np.zeros(m); H = []
    for h in hollows: H.append([np.interp(u[::32], [p[0] for p in h], [p[j] for p in h]) for j in (1, 2, 3)])
    from scipy.signal import lfilter
    for F, B, A in H:  # each hollow rings for itself; its place moves in steps of a third of a thousandth of a second
        z = np.zeros(2); out = np.empty(m)
        for c in range(len(F)):
            a, e = c * 32, min(m, c * 32 + 32); R_ = np.exp(-np.pi * B[c] * damp / S); w = 2 * np.pi * F[c] / S; bb = [(1 - R_ * R_) * A[c] * .5, 0, -(1 - R_ * R_) * A[c] * .5]; out[a:e], z = lfilter(bb, [1, -2 * R_ * np.cos(w), R_ * R_], x[a:e], zi=z)
        y += out
    y = y * np.interp(u, *zip(*loud)); return bank(resample_poly(y, 1, 2)[:n])
def world(x, f0): import pyworld as pw; x = np.ascontiguousarray(x); t = np.arange(len(f0)) * .005; return pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR)
def woods(y, g=-14, far=.35, a=350, b=3500):  # trees and huts give a call back late and scattered
    n = len(y); h = np.zeros(n)
    for _ in range(60): h[int(min(n - 1, rnd().exponential(far * .5) * SR + .012 * SR))] += U(-1, 1)
    h += .05 * noise(n) * np.exp(-np.arange(n) / SR / far); h = bp(h * np.minimum(1, np.arange(n) / SR / .02), a, b, 1); h /= np.sqrt((h ** 2).sum()) + 1e-9; return y + fftconvolve(y, h)[:n] * db(g)
def deer(n, k):  # chital: one short high bark, clear at its heart, hoarse where it breaks out
    y = Z(n); f = (905, 985, 890)[k - 1]
    def cry(q, l): return throat(l, [(0, q * .72), (.10, q * 1.02), (.32, q * 1.17), (.6, q * 1.05), (.85, q * .78), (1, q * .62)], [[(0, 900, 260, .7), (.3, 1250, 300, 1), (1, 850, 260, .7)], [(0, 2100, 420, .5), (.3, 2550, 420, .62), (1, 2000, 400, .3)], [(0, 3900, 700, .3), (1, 3600, 700, .16)], [(0, 6100, 1200, .10), (1, 5800, 1200, .04)]], [(0, 0), (.035, .8), (.12, 1), (.45, .85), (.75, .4), (1, 0)], [(0, .5), (.12, .16), (.5, .10), (1, .3)], .02, [(0, .35), (.12, .05), (.6, 0), (1, .3)], .22, growl=.012)
    put(y, cry(f, (.215, .20, .205)[k - 1]), .004)
    if k == 3: put(y, cry(f * .97, .21), .60 + .008, -1.5)
    return woods(y, -23, .15)
def bark(n, k):  # village dog of middle size
    def woof(f, l, g=1.): return throat(l, [(0, f * .62), (.10, f * 1.0), (.28, f * 1.14), (.55, f * .92), (1, f * .55)], [[(0, 480, 170, .8), (.2, 860, 230, 1.), (.55, 760, 210, .9), (1, 480, 170, .6)], [(0, 1150, 260, .55), (.22, 1580, 300, .8), (1, 1150, 260, .3)], [(0, 2500, 420, .3), (.25, 2850, 420, .42), (1, 2500, 420, .12)], [(0, 4100, 800, .15), (.3, 4300, 800, .2), (1, 3900, 800, .04)]], [(0, 0), (.03, .55), (.10, 1), (.38, .85), (.62, .38), (.85, .1), (1, 0)], [(0, .8), (.1, .32), (.45, .24), (1, .6)], .035, [(0, .6), (.12, .3), (.4, .45), (.7, .65), (1, .8)], .10, growl=.02, damp=1.1)
    y = Z(n)
    if k == 1: put(y, woof(470, .185), .002)
    elif k == 2: put(y, woof(395, .20), .002)
    else: put(y, woof(420, .17), .002, -1); put(y, woof(400, .15), .235, -4)
    return woods(y, -21, .12, 250, 2600)
def langur(n, k):  # grey langur: the cough that warns, then the deep round whoops of the male, with the breath drawn in between
    y = Z(n)
    def cough(l=.13): return throat(l, [(0, 210), (.2, 330), (.6, 270), (1, 170)], [[(0, 620, 200, 1), (.4, 780, 220, 1), (1, 520, 200, .7)], [(0, 1450, 320, .7), (1, 1250, 320, .3)], [(0, 2700, 600, .3), (1, 2500, 600, .1)]], [(0, 0), (.04, 1), (.35, .7), (1, 0)], [(0, 1.1), (.3, .7), (1, .9)], .09, [(0, .6), (1, .8)], .12, growl=.09)
    def whoop(f, l): return throat(l, [(0, f * .74), (.25, f * .90), (.6, f * 1.10), (.85, f * 1.13), (1, f * .95)], [[(0, 400, 110, 1), (.6, 520, 110, 1.), (1, 450, 110, .9)], [(0, 930, 220, .20), (.6, 1080, 220, .28), (1, 900, 220, .1)], [(0, 2300, 500, .05), (1, 2300, 500, .03)]], [(0, 0), (.18, .5), (.45, .95), (.72, 1), (.9, .5), (1, 0)], [(0, .16), (.4, .05), (1, .12)], .012, 0, .34)
    def gasp(l): return throat(l, [(0, 260), (1, 330)], [[(0, 700, 260, .7), (1, 900, 260, .7)], [(0, 1500, 350, .6), (1, 1800, 350, .6)], [(0, 2900, 700, .3), (1, 3100, 700, .3)]], [(0, 0), (.5, 1), (1, 0)], 1.6, .08, .6, .3, growl=.05)
    put(y, cough(), .005, -1); f = (455, 420)[k - 1]; t = (.25, .29)[k - 1]
    for j in range(3):
        l = (.215, .235)[k - 1] * (1, 1.04, .97)[j]; put(y, whoop(f * (1, 1.035, 1.01)[j], l), t, (-3, 0, -1)[j]); put(y, gasp(.085), t + l + .012, -25); t += l + (.135, .115)[k - 1] + U(-.01, .01)
    return woods(y, -20, .2, 200, 1800)
def bulbul(n, k):  # a small bird has two throats and hardly a mouth: nearly pure whistles that leap and glide within hundredths of a second
    y = Z(n); song = ([(.0, .085, [(0, 1900), (.5, 2180), (1, 2050)], .55, 0), (.115, .10, [(0, 2550), (.25, 3150), (.6, 2750), (1, 2350)], .9, 0), (.245, .15, [(0, 2250), (.2, 2650), (.7, 2500), (1, 2080)], 1., 26), (.44, .075, [(0, 2850), (1, 2300)], .7, 0), (.545, .23, [(0, 2150), (.15, 2520), (.55, 2620), (1, 2250)], 1., 34)],
        [(.0, .10, [(0, 2050), (.6, 2360), (1, 2200)], .6, 0), (.13, .075, [(0, 3050), (1, 2380)], .8, 0), (.23, .16, [(0, 2300), (.3, 2780), (1, 2350)], 1., 30), (.43, .07, [(0, 2700), (.4, 3000), (1, 2500)], .75, 0), (.525, .20, [(0, 2050), (.25, 2450), (1, 2180)], .95, 0)],
        [(.0, .12, [(0, 1750), (.4, 2080), (1, 1960)], .7, 0), (.155, .09, [(0, 2500), (.3, 2900), (1, 2260)], .85, 0), (.275, .19, [(0, 1950), (.2, 2350), (.8, 2240), (1, 1980)], 1., 28), (.52, .08, [(0, 2700), (1, 2100)], .7, 0), (.63, .09, [(0, 2150), (.5, 2560), (1, 2350)], .85, 0), (.755, .24, [(0, 1880), (.2, 2200), (.6, 2290), (1, 1900)], 1., 32)])[k - 1]
    for t, l, tn, g, trill in song:
        m = int(l * SR); u = np.linspace(0, 1, m); f = np.interp(u, [p for p, v in tn], [v for p, v in tn]); f = gaussian_filter1d(np.pad(f, 400, mode='edge'), 130)[400:-400] * (1 + .0035 * smooth(m, 60)) * (1 + (.022 * np.sin(2 * np.pi * trill * l * u) if trill else 0)); w = 2 * np.pi * np.cumsum(f) / SR; e = np.sin(np.pi * u ** .68) ** 1.3 * (1 + .10 * smooth(m, 45)) * (1 + (.3 * np.sin(2 * np.pi * trill * l * u + 1) if trill else 0))
        x = np.sin(w + .10 * smooth(m, 200)) + .075 * np.sin(2 * w + 1) + .022 * np.sin(3 * w) + .03 * bp(noise(m), 1500, 6000, 1); put(y, x * np.maximum(0, e) * g, t + .004)
    return sosfiltfilt(hz(1300, 'high', 3), woods(y, -13, .16, 1200, 6000))
def horse_neigh(n, k):  # high to begin with, then falling, with the shaking of the whole body in it; under the high voice a deep one; at the end breath through the nostrils
    y = Z(n); s = n / SR; tube = lambda d: [[(0, 640, 190, .5), (.5, 820, 200, .55), (1, 560, 190, .8)], [(0, 1330, 260, 1.), (.5, 1450, 260, 1.), (1, 1080, 240, .8)], [(0, 2350, 380, .55), (.5, 2550, 380, .6), (1, 2100, 380, .4)], [(0, 3600, 600, .28), (1, 3300, 600, .16)], [(0, 5200, 900, .1 * d), (1, 5000, 900, .05 * d)]]
    if k < 3:
        f = (1210, 1330)[k - 1]; l = s - (.26, .22)[k - 1]; sh = (9.2, 10.1)[k - 1]; m = int(l * SR + .5); x = throat(l, [(0, f * .62), (.05, f * .86), (.13, f), (.35, f * 1.03), (.58, f * .95), (.8, f * .84), (1, f * .62)], tube(1), [(0, .1), (.05, .7), (.14, 1), (.6, .85), (.85, .55), (1, .08)], [(0, .3), (.2, .10), (.6, .16), (1, .8)], .008, [(0, .05), (.35, .10), (.7, .25), (1, .6)], .30, (sh, (.092, .115)[k - 1]), .004, ([(0, 118), (.3, 150), (.7, 165), (1, 105)], [(0, .1), (.3, .3), (.7, .8), (1, 1.6)]))
        u = np.linspace(0, 1, len(x)); ph = 2 * np.pi * np.cumsum(sh * (1 + .05 * smooth(len(x), 3))) / SR; x = x * (1 + np.interp(u, [0, .12, .4, 1], [0, .25, .55, .75]) * np.sin(ph + .6)) + .03 * np.interp(u, [0, .3, 1], [.2, .5, 1.6]) * bank(bp(noise(len(x)), 700, 5000, 1)) * (1 + .7 * np.sin(ph + 1.2)) * np.interp(u, [0, .1, .9, 1], [0, 1, .7, 0]); put(y, bank(hp(x, 330, 2)), .006); put(y, bank(take(f'horse_snort_{k}', .02, .5, (.95, 1.05)[k - 1], 0, .08, .15)), l - .12, -9)
    else:  # the soft nicker to somebody it knows: mouth shut, a chain of low pulses that quicken
        for a, l, f, g in ((.02, .78, 96, -3), (.92, .92, 108, 0)):
            x = throat(l, [(0, f * .85), (.3, f * 1.12), (.7, f), (1, f * .72)], [[(0, 260, 90, 1), (1, 300, 90, 1)], [(0, 540, 130, .8), (1, 600, 130, .7)], [(0, 1250, 260, .4), (.5, 1420, 260, .5), (1, 1200, 260, .3)], [(0, 2350, 500, .2), (1, 2200, 500, .1)]], [(0, 0), (.12, .7), (.4, 1), (.8, .7), (1, 0)], [(0, 1.), (.5, .7), (1, 1.3)], .05, .25, .2, growl=.03); u = np.linspace(0, 1, len(x)); ph = 2 * np.pi * np.cumsum(np.interp(u, [0, .5, 1], [13, 17, 14]) * (1 + .08 * smooth(len(x), 4))) / SR
            x = x * np.clip(.62 + .38 * np.sin(ph) + .10 * smooth(len(x), 25), .1, 1.2); put(y, bank(x), a, g); put(y, bank(take(f'horse_snort_{1 + (a > .5)}', .03, .55, .9, 0, .15, .2)), a + .08, g - 14)
    return woods(y, -17, .18, 250, 3000)
def cock(n, k):
    import pyworld as pw  # another bird made of the voice of the second: larger, slower, the last call held longer and falling
    x = np.ascontiguousarray(take('cock_2')); t = np.arange(0, len(x) / SR, .005); z = ring_band(np.concatenate([x, Z(4096)]), 500, 5000)[:len(x)]; f0, tt = pw.harvest(z, SR, 380, 1100, 5.); f0 = pw.stonemask(z, f0, tt, SR); v = f0 > 0; f = np.interp(np.arange(len(f0)), np.where(v)[0], f0[v]); from scipy.signal import medfilt; f = gaussian_filter1d(medfilt(f, 21), 2.5); sp, ap = world(x, f); m = int(n / SR / .005); p = np.linspace(0, 1, m); L = len(f) - 1
    at = np.interp(p, *zip(*COCK3)) * L; i = at.astype(int); j = np.minimum(i + 1, L); w = (at - i)[:, None]; S = np.exp(np.log(sp[i]) * (1 - w) + np.log(sp[j]) * w); A = ap[i] * (1 - w) + ap[j] * w; F = f[i] * (1 - w[:, 0]) + f[j] * w[:, 0]; bins = np.arange(S.shape[1]) * 1.09; S = np.array([np.interp(bins, np.arange(len(r_)), r_, right=1e-12) for r_ in S]); F = F * np.interp(p, [0, .3, .7, 1], [.88, .86, .90, .82]) * (1 + .004 * gaussian_filter1d(noise(m), 2) * 3)
    y = pw.synthesize(np.ascontiguousarray(F), np.ascontiguousarray(S), np.ascontiguousarray(np.clip(A, .001, 1)), SR); r_ = Z(n); return put(r_, fade(y, .01, .06), 0)
COCK3 = [(0, 0), (.13, .115), (.24, .17), (.42, .33), (.70, .66), (1, 1)]

ALL = dict(sword=sword, spear=spear, sabre=sabre, cut=cut, shoot=shoot, matchlock=matchlock, ballstone=ballstone, ramming=ramming, gunfall=gunfall, hammer=hammer, collapse=collapse, treefall=treefall, creak=creak_, thunder=thunder, thunder_near=thunder_near, river=river, crickets=crickets, rain_hush=rain_hush, rain_patter=rain_patter, fire=fire, night_forest=night_forest, deer=deer, bark=bark, langur=langur, bulbul=bulbul, horse_neigh=horse_neigh, cock=cock, village=village)
CALC = dict(sword='two blades (bars of steel with their bending and twisting swings), sliding edge', spear='steel point, shaft, short rush of air', sabre='sweep through the air, singing blade', cut='sweep through the air, small tears', shoot='string, limbs of the bow, arrow that rushes off', matchlock='crack, fire and push of the powder, echo of the woods', ballstone='thump, stones that jump, dust, grit', ramming='tube of bronze, thump', gunfall='splitting wood, thump, dust, splinters', hammer='peg and beam', collapse='splitting wood, 75 rolling stones, dust, grit', treefall='tearing fibres, groan of the trunk, rush of the crown, thump, splinters', creak='wood that sticks and slips, tearing fibres, low groan', river='flow, lapping, 30000 bubbles', crickets='19 crickets and the shimmer of a meadow', rain_hush='rushing, drops', rain_patter='drops on leaves and earth, rushing', fire='flames, hissing gas, crackling', night_forest='insects, owl', village='echo of the place', deer='a throat', bark='a throat', langur='a throat', bulbul='whistles', horse_neigh='a throat with two voices', cock='take 3: pitch, throat and pace changed (WORLD vocoder)', thunder='a flash kilometres long whose every piece is heard at its own time, echo', thunder_near='a flash kilometres long whose every piece is heard at its own time, echo')
LOOP = {'river', 'crickets', 'rain_hush', 'rain_patter', 'fire', 'night_forest', 'village'}; FAR = {'thunder', 'thunder_near'}
AIR = dict(sword=(-17, .09, 400, 7000), spear=(-18, .06), sabre=(-19, .08), cut=(-20, .04), shoot=(-24, .05, 150, 2000), ballstone=(-14, .13, 100, 3000), gunfall=(-15, .1, 100, 4000), hammer=(-19, .05), ramming=(-15, .08, 80, 2500), collapse=(-14, .16, 90, 2500), treefall=(-15, .15, 100, 3500), creak=(-15, .1, 120, 2500))
CAP = dict(thunder=14, thunder_near=14, creak=10)
def lean(x, b0, cap, ring=False):  # leans the nine bands towards those measured on the old sound, softly and never by more than cap dB, with no ringing before the blow
    b1 = 10 * np.log10(np.maximum([(np.abs(np.fft.rfft(x)) ** 2)[(np.fft.rfftfreq(len(x), 1 / SR) >= a) & (np.fft.rfftfreq(len(x), 1 / SR) < c)].sum() for a, c in OCT], 1e-9)); b1 -= 10 * np.log10((10 ** (b1 / 10)).sum()); b0 = np.array(b0); g = np.clip((np.maximum(b0, -50) - np.maximum(b1, -50)) * .85, -cap, cap); c = np.log([np.sqrt(a * b) for a, b in OCT])
    if ring: return np.fft.irfft(np.fft.rfft(x) * db(np.interp(np.log(np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 20)), c, g)), len(x))
    N = 8192; lg = np.interp(np.log(np.maximum(np.fft.fftfreq(N, 1 / SR).__abs__(), 20)), c, g) * np.log(10) / 20; ce = np.fft.ifft(lg).real; ce[1:N // 2] *= 2; ce[N // 2 + 1:] = 0; return fftconvolve(x, np.fft.ifft(np.exp(np.fft.fft(ce))).real)[:len(x)]
def loudness(x):  # LUFS of a round
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype('<f4').tobytes(), capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
def crc16(b):
    c = 0
    for v in b:
        c ^= v
        for _ in range(8): c = c >> 1 ^ (0xA001 if c & 1 else 0)
    return c
LEAD = 2304
def widen(path):  # a round is encoded with two frames of itself before and after it, so that the encoder is at its ease at the seam; the head of the file is told to leave them out (as the first rounds of the game have it)
    b = bytearray(open(path, 'rb').read()); h = b.find(b'\xff\xfb'); i = b.find(b'Info', h); j = i + 8 + 4 + 4 + 100 + 4; assert b[i + 7] == 15 and b[j:j + 4] == b'Lavc'; q = j + 34; d = int.from_bytes(b[j + 21:j + 24], 'big'); good = crc16(b[h:q]) == int.from_bytes(b[q:q + 2], 'big')
    b[j + 21:j + 24] = ((d >> 12) + LEAD << 12 | (d & 4095) + LEAD).to_bytes(3, 'big')
    if good: b[q:q + 2] = crc16(b[h:q]).to_bytes(2, 'big')
    open(path, 'wb').write(b)
def finish(name, k, x):
    f = f'{name}_{k}'; o = OLD[f]; n = o['n']; loop = name in LOOP; assert len(x) == n, (len(x), n)
    if name in AIR: x = air(x, *AIR[name])
    for _ in range(2): x = lean(x, o['bands'], CAP.get(name, 8), loop)
    if not loop and name not in FAR: x = hp(x, 32, 1); x = fade(x, .0003, .05 if n < 30000 else .12)
    top = db(-1.6 if not loop and name not in FAR else -4.4)
    if name not in FAR: top = min(top, db(o['peak'] + (2.5 if name not in ANIMAL else 4)))
    for _ in range(8):
        x = x * db(o['lufs'] - loudness(x) if loop else o['loud'] - meas(x)[0]) if name not in FAR else x / np.abs(x).max() * db(o['peak']); 
        if loop: x = limit(np.concatenate([x[-999:], x, x[:999]]), top)[999:-999]
        elif name not in FAR: x = limit(x, top)
    out = NEW + f + '.mp3'; gain = 1.
    for _ in range(3):  # the encoder leaves its own small loss
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f"{o['rate']}k", '-map_metadata', '-1', out], input=(np.concatenate([x[-LEAD:], x, x[:LEAD]]) if loop else x).__mul__(gain).astype('<f4').tobytes(), check=True); loop and widen(out); y = rd(out); d = np.abs(x).max() / np.abs(y).max() if name in FAR else 10 ** ((meas(x)[0] - meas(y)[0]) / 20)
        if abs(d - 1) < .01: break
        gain *= d
    assert len(y) == n and np.abs(y).max() < .99, (f, len(y), n, np.abs(y).max()); return y
ANIMAL = {'deer', 'cock', 'bark', 'langur', 'bulbul', 'horse_neigh'}
def show(f, y):
    o = OLD[f]; m = meas(y); e = lambda b: ' '.join(f'{v:+.0f}' for v in b); m2 = len(y) // 441; q = np.sqrt((y[:m2 * 441].reshape(m2, 441) ** 2).mean(1)); print(f'{f:15s}', f"loud {o['loud']} > {m[0]}  peak {o['peak']} > {m[1]}  rms {o['rms']} > {10 * np.log10((y ** 2).mean()):.1f}  rise {o['rise']} > {np.argmax(q > .5 * q.max()) * .01:.2f}  bands off", e(bands(y) - np.array(o['bands'])), '| env', *env(y), flush=True)
def main():
    J = NEW + 'more_takes.json'; info = json.load(open(J)) if os.path.exists(J) else {}
    for name in sys.argv[1:] or ALL:
        for k in [k for k in (1, 2, 3) if f'{name}_{k}' in OLD]:
            if f'{name}_{k}' in KNOWN: shutil.copyfile(G + f'{name}_{k}.mp3', NEW + f'{name}_{k}.mp3'); info[f'{name}_{k}'] = dict(take=[*meas(rd(NEW + f'{name}_{k}.mp3')), round(OLD[f'{name}_{k}']['n'] / SR, 2)], used=[f'{name}_{k}']); continue  # stays as it is
            f = NOW[0] = f'{name}_{k}'; USED[f] = set(); R[0] = np.random.default_rng([ord(c) for c in name] + [k, SEED.get(f, 0)]); y = finish(name, k, ALL[name](OLD[f]['n'], k)); info[f] = dict(take=[*meas(y), round(len(y) / SR, 2)], used=sorted(USED[f])); show(f, y)
            json.dump(dict(sorted(info.items())), open(J, 'w'), indent=1)
SEED = {}  # another throw of the dice for single takes
if __name__ == '__main__': main()
