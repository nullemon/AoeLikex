"""The sound of the rain film (order 23): somebody sits dry under the eaves while the rain falls all round. Calculated from nothing, no recordings, stereo, 48 kHz.

    python3 tools/sound/rain_film.py OUT.wav [seconds=600] [layer,layer...]      needs numpy, scipy, numba, ffmpeg. A layer alone: far leaves roof eaves gutter thunder life music

Everything lies on a ring: what sounds past the end goes on at the beginning, so the end joins the start by itself.
Rain is drops here, not noise: every drop has its own strength, colour, distance and place. A place is a small difference of time (up to 0.6 ms), of brightness
and of strength between the ears; added up to one channel it stays whole. sky() says how hard it rains; all layers follow it, the gutter some seconds later.
The music: a low bamboo flute and one long plucked string in Megh, the raga of the rains (S mR mRP nmP nS; it rests on Re, and Re is touched from Ma).
"""
import json, multiprocessing as mp, os, subprocess, sys, time
import numpy as np
from numba import njit
from scipy.fft import irfft, rfft

SR = 48000
r = np.random.default_rng(2312)
db = lambda x: 10 ** (x / 20)


# ------------------------------------------------------------------ tools on the ring
def shape(x, gain):      # gain(f): any curve, worked out on the ring
    return irfft(rfft(x, axis=0, workers=2) * (lambda g: g[:, None] if x.ndim > 1 else g)(gain(np.fft.rfftfreq(len(x), 1 / SR))), len(x), axis=0, workers=2)
def lo(fc, k=1): return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * k))
def hi(fc, k=1): return lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * k))
def both(*g): return lambda f: np.prod([q(f) for q in g], axis=0)
def unit(x): return x / np.sqrt((x ** 2).mean() + 1e-20)
def noise(n, same):      # two ears hearing partly the same: same 0 = all round, 1 = one point
    a, b = r.standard_normal((2, n)); c = np.sqrt((1 + same) / 2); s = np.sqrt((1 - same) / 2); return np.stack([c * a + s * b, c * a - s * b], 1)
def wander(n, lo_s, hi_s, sd=1.):
    """A value that comes and goes in waves of lo_s to hi_s seconds, never the same twice; itself a ring."""
    T = n / SR; k = np.arange(max(1, int(T / hi_s)), int(T / lo_s) + 2); t = np.arange(0, n, 480) / n; y = (np.cos(2 * np.pi * np.outer(t, k) + r.uniform(0, 6.283, len(k))) * r.rayleigh(1, len(k))).sum(1)
    y = (y - y.mean()) / y.std() * sd; return np.interp(np.arange(n), np.arange(0, n + 480, 480)[:len(y) + 1], np.r_[y, y[0]])
def bump(n, at, up, down, flat=0.):      # rises in up seconds, stays, sinks in down seconds, round the ring
    T = n / SR; t = (np.arange(n) / SR - at + T / 2) % T - T / 2; s = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1)); return s((t + up) / up) * (1 - s((t - flat) / down))
def room(x, secs=.75, dark=2600, first=.011):
    """The one soft room of all layers: a porch, a yard, trees."""
    m = int(secs * 1.6 * SR); t = np.arange(m) / SR; ir = noise(m, .1) * np.exp(-6.9 * t / secs)[:, None]; ir[:int(first * SR)] = 0; h = np.zeros((len(x), 2)); h[:m] = ir; g = lo(dark, 1)
    H = rfft(shape(h, both(g, hi(140))), axis=0, workers=2); y = irfft(rfft(x, axis=0, workers=2) * H, len(x), axis=0, workers=2); return y / np.sqrt((ir ** 2).sum(0).mean())


@njit(cache=True, fastmath=True)
def fall(out, at, az, vol, f, q, a, nd, nl, na, far, seed):
    """Lays down drops. For each: damped tones f with q seconds to fade and strength a, and a tick of noise (nd seconds, brightness nl, strength na); far: how dull it is, in Hz."""
    np.random.seed(seed); N = len(out)
    for i in range(len(at)):
        s = np.sin(az[i]); late = int(abs(s) * .0006 * SR); near = 1 if s > 0 else 0; m = int(min(.25, 6 * max(nd[i], q[i].max())) * SR); k1 = 1 - np.exp(-6.283 * nl[i] / SR); k2 = 1 - np.exp(-6.283 * min(far[i], 21000.) / SR)
        k3 = 1 - np.exp(-6.283 * (15000 * (1 - abs(s)) ** 1.5 + 2200) / SR); g = vol[i]; g2 = g * (1 - .42 * abs(s)); n1 = 0.; y = 0.; z = 0.; ph = np.random.uniform(0, 6.283)
        for j in range(m):
            t = j / SR; n1 += k1 * (np.random.normal() - n1); x = na[i] * n1 * np.exp(-t / nd[i]) * min(1., j / 6.)
            for h in range(f.shape[1]):
                if a[i, h] > 0: x += a[i, h] * np.sin(6.283185 * f[i, h] * t + ph * h) * np.exp(-t / q[i, h]) * min(1., t / .0006)
            y += k2 * (x - y); z += k3 * (y - z); p = at[i] + j; out[p % N, near] += g * y; out[(p + late) % N, 1 - near] += g2 * z


def times(rate, n):      # so many a second, as chance will have it; rate may change with time
    if np.isscalar(rate): return np.sort(r.integers(0, n, r.poisson(rate * n / SR)))
    c = np.cumsum(rate[::480]) * .01; return np.sort((np.interp(r.uniform(0, c[-1], r.poisson(c[-1])), c, np.arange(len(c))) * 480).astype(np.int64) % n)
def U(a, b, n): return r.uniform(a, b, n)
def LU(a, b, n): return np.exp(r.uniform(np.log(a), np.log(b), n))
def cols(*v): return np.stack(v, 1)


# ------------------------------------------------------------------ the layers
def far(n, sky):
    """1. The wide hush. It loses its brightness slowly and steadily, as far rain does; a heavy minute is also a brighter one."""
    x = noise(n, .28); a = shape(x, lambda f: hi(170, 1)(f) * (1 + (f / 520) ** 2) ** -.42 * lo(9000, 1)(f)); b = shape(noise(n, .1), lambda f: hi(1800, 1)(f) * (1 + (f / 2500) ** 2) ** -.35 * lo(13000, 1)(f))
    return unit(a) * db(7.5 * sky + 1.1 * wander(n, 5, 14))[:, None] + .16 * unit(b) * db(10 * sky + 1.2 * wander(n, 4, 11))[:, None]

def leaves(n, sky, gust):
    """2. Rain on leaves. Three distances. A leaf gives a short dull tap and lets the drop burst: a tick of air, no clear note (that would be glass)."""
    out = np.zeros((n, 2)); wide = db(8 * sky + 3 * gust)
    for rate, v, dull, spread, mean in ((1500, .20, 5200, .5, 0), (420, .42, 10500, .7, 0), (60, 1., 19000, .75, 0)):      # the wood, the bushes, the big leaves beside the porch
        at = times(rate * wide, n); m = len(at); size = r.lognormal(0, spread, m); f1 = LU(380, 1500, m) / size ** .2; f2 = LU(1600, 4200, m)
        fall(out, at, U(-1.5, 1.5, m), v * np.minimum(size, 4.5) * .5, cols(f1, f2), cols(U(.0018, .0055, m), U(.0006, .0016, m)), cols(U(.15, .7, m), U(.0, .32, m)), U(.0004, .0019, m) * size ** .3, LU(1900, 9000, m), U(1.1, 2.6, m), dull * U(.6, 1.2, m), 1)
    return out

def roof(n, sky):
    """3. Clay tiles overhead: each has a dull tone of its own, and below them the warm air of the porch hums along."""
    out = np.zeros((n, 2)); at = times(520 * db(9 * sky), n); m = len(at); tile = r.integers(0, 900, m); tf = np.exp(r.normal(np.log(430), .42, 900)); tf = np.where((tf < 190) | (tf > 1300), 430 * r.uniform(.6, 1.9, 900), tf); ta = U(-1.35, 1.35, 900); size = r.lognormal(0, .55, m)
    fall(out, at, ta[tile], .5 * np.minimum(size, 4), cols(tf[tile] * U(.86, 1.16, m), tf[tile] * U(2., 2.8, m)), cols(U(.0032, .0075, m), U(.002, .005, m)), cols(U(.4, 1, m), U(.1, .35, m)), U(.0006, .002, m), LU(1500, 5000, m), U(.5, 1.3, m), U(2200, 4600, m), 2)
    y = unit(out); return shape(y + .36 * unit(shape(room(y, .32, 1500, .003), lambda f: 1 + 1.5 * np.exp(-((f - 210) / 90) ** 2))) , both(lo(3600, 1), hi(110)))

def eaves(n, sky, only=None):
    """4. The drops from the eaves, near enough to touch. The tone of a drop in water is the bubble it leaves: it rings after a short wait and climbs a little as it dies."""
    out = np.zeros((n, 2)); T = n / SR
    #        side  mean gap  note    ring   level clay
    spots = ((-.95, 2.3, 620, .034, 1.00, 1), (.80, 2.9, 940, .026, .80, 0), (.42, 4.6, 1500, .017, .55, 0), (-.35, 6.3, 430, .040, .62, 1), (1.25, 5.4, 1180, .022, .60, 0))
    for az, gap, f0, q0, v, clay in spots:
        t = r.uniform(0, gap)
        while t < T - .02:
            i = int(t * SR); here = db(3 * sky[i]); g = v * min(1.6, r.lognormal(0, .30)); a = az + r.normal(0, .05); f = f0 * np.exp(r.normal(0, .27)); sings = r.random() < .3; w = int(r.uniform(.007, .019) * SR); one = lambda f, q, a_, nd, nl, na, at=0, g=g, side=a, d=20000.: fall(out, np.array([i + at]), np.array([side]), np.array([g]), np.array([f]), np.array([q]), np.array([a_]), np.array([nd]), np.array([nl]), np.array([na]), np.array([d]), int(r.integers(1 << 30)))
            one([f * 2.2], [.002], [.12], .0011, 9000., .62)      # the touch
            blip(out, i + w, a, g * (.85 if sings else .55), f, q0 * r.uniform(.75, 1.3) * (1 if sings else .22), r.uniform(.06, .20)); one([f * 1.3], [.004], [.05], .0045, LU(1800, 4200, 1)[0], 0. if sings else .5, w)      # one drop in three sings, the others only splash
            if r.random() < .45: blip(out, i + w + int(r.uniform(.02, .06) * SR), a + r.normal(0, .08), g * r.uniform(.15, .4), f * r.uniform(1.4, 2.4), q0 * .6, .12)      # a second small bubble
            for _ in range(r.integers(1, 5)): one([LU(2200, 5200, 1)[0]], [.0016], [.18], .0007, 14000., .45, w + int(r.uniform(.025, .14) * SR), g * r.uniform(.08, .28), a + r.normal(0, .25))      # what springs up falls back
            if clay and sings: one([192. if f0 > 500 else 158., 415. if f0 > 500 else 338.], [.050, .024], [.34, .16], .002, 900., .1, w, d=1800.)      # the pot answers
            t += gap * r.gamma(7, 1 / 7) / here
    return out

@njit(cache=True)
def blip(out, at, az, vol, f, q, climb):
    N = len(out); s = np.sin(az); near = 1 if s > 0 else 0; late = int(abs(s) * .0006 * SR); ph = 0.; z = 0.; k = 1 - np.exp(-6.283 * (15000 * (1 - abs(s)) ** 1.5 + 2200) / SR)
    for j in range(int(q * 8 * SR)):
        t = j / SR; ph += 6.283185 * f * (1 + climb * (1 - np.exp(-t / (q * 1.5)))) / SR; x = vol * (np.sin(ph) + .10 * np.sin(2 * ph)) * np.exp(-t / q) * (1 - np.exp(-t / .0011)); z += k * (x - z); p = at + j; out[p % N, near] += x; out[(p + late) % N, 1 - near] += z * (1 - .42 * abs(s))

def gutter(n, sky):
    """5. Running water: hundreds of small bubbles a second from one side. It swells some seconds after the rain did."""
    k = int(9 * SR); c = np.cumsum(np.r_[sky[-k:], sky]); late = (c[k:] - c[:-k]) / k; late = np.roll(late, int(3 * SR)); out = np.zeros((n, 2)); at = times(330 * db(9 * late) * db(1.6 * wander(n, .8, 5)), n); m = len(at); f = LU(420, 3000, m) * db(1.2 * late[at]); v = r.lognormal(0, .6, m) * (f / 900) ** -.55
    stream(out, at, -1.05 + r.normal(0, .16, m), np.minimum(v, 5) * .3 * db(3 * late[at]), f, .7 * (f / 1000) ** -.9 * .011 * U(.7, 1.5, m), U(.05, .35, m)); h = shape(noise(n, .6), lambda f: hi(700)(f) * lo(4200, 1)(f)) * [1.25, .6]
    return shape(unit(out) + .16 * unit(h) * db(9 * late)[:, None], both(lo(7500), hi(220)))
@njit(cache=True)
def stream(out, at, az, v, f, q, c):
    for i in range(len(at)): blip(out, at[i], az[i], v[i], f[i], q[i], c[i])

def thunder(n, plan):
    """6. Far and deep. A long flash is heard bit by bit, the near end first: several rolls, each softer in its beginning than a drum, wandering from one side to the other."""
    out = np.zeros((n, 2))
    for at, secs, way, v, *away in plan:
        away = away[0] if away else 0.; m = int((secs + 3) * SR); t = np.arange(m) / SR; a = np.zeros(m); b = np.zeros(m); k = r.integers(3, 6); fade = r.uniform(6, 10); u = np.r_[0, np.sort(r.uniform(2.2, max(3.5, secs - fade), k - 1))]; g = r.uniform(.45, .8, k); g[0] = 1.; g[1] = .9
        for q, w in zip(u, g):      # each roll swells up, no crack, and overlaps the next
            d = t - q; up, down = r.uniform(2.2, 2.8) if q == 0 else r.uniform(1.4, 2.6), r.uniform(2.6, 4.2); e = w * np.clip(d / up, 0, 1) ** 2 * (3 - 2 * np.clip(d / up, 0, 1)) * np.exp(-np.maximum(0, d - up) / down); a += e; b += e * np.exp(-np.maximum(0, d) / 2.5)
        end = np.clip((secs + 3 - t) / fade, 0, 1) ** 1.6; a *= end; b *= end * (1 - away)
        rough = lambda per, sd: np.exp(sd * np.interp(t, np.arange(0, secs + 4, per), r.standard_normal(len(np.arange(0, secs + 4, per)))))
        x = noise(m, .55); low = unit(shape(x, both(hi(28, 2), lo(95, 2)))); mid = unit(shape(x, both(hi(70, 1), lo(210, 2)))); top = unit(shape(noise(m, .3), both(hi(160), lo(420, 2)))); side = np.interp(t / secs, [0, 1], [-.75, .75] if way > 0 else [.75, -.75]); pan = np.stack([np.cos((side + 1) * np.pi / 4), np.sin((side + 1) * np.pi / 4)], 1) * 1.35
        body = unit(shape(noise(m, .4), both(hi(240, 2), lo(800, 1), lo(1800, 1)))); tumble = np.interp(t, np.arange(0, secs + 4, .13), r.gamma(1.6, 1 / 1.6, len(np.arange(0, secs + 4, .13)))) ** .7      # what a small loudspeaker can still give: the tumbling above the rumble
        y = (.36 * low * (a * rough(.6, .16))[:, None] + (.62 - .3 * away) * mid * (a * rough(.4, .18))[:, None] + (3.4 - 2.4 * away) * body * (b * tumble)[:, None] + 1.3 * top * (b * rough(.3, .2))[:, None]) * pan
        i = int(at * SR); np.add.at(out, (i + np.arange(m)) % n, y / np.abs(y).max() * v)
    return out + .30 * unit(room(out, 2.8, 700, .06)) * np.sqrt((out ** 2).mean())

def life(n, sky, gust, frogs, bell, fire=1.):
    """7. Life, sparingly: frogs that answer each other when it thins, crickets behind them, one cow bell far off, a hearth, a gust in the palms."""
    out = np.zeros((n, 2)); dry = np.zeros((n, 2)); T = n / SR
    def croak(at, side, f, pulses, rate, v):
        m = int((pulses / rate + .05) * SR); t = np.arange(m) / SR; ph = (t * rate) % 1; e = np.exp(-ph * 5.5) * np.clip(ph / .06, 0, 1) * (t < pulses / rate) * np.interp(t * rate / pulses, [0, .35, .8, 1], [.35, 1, 1, .5]); w = f * (1 + .05 * np.sin(np.pi * t / t[-1])); p = 2 * np.pi * np.cumsum(w) / SR; x = e * (np.sin(p) + .45 * np.sin(2.02 * p + 1) + .12 * np.sin(3.1 * p)) * v; put(out, x, at, side)
    for a, b in frogs:
        t = a; k = 0
        while t < b:
            side, f = ((-1.1, 610), (1.0, 780), (.55, 540), (-.7, 690))[k % 2 if r.random() < .7 else r.integers(2, 4)]; f *= r.uniform(.93, 1.07); side += r.normal(0, .08); vol = r.uniform(.6, 1) * np.sin(np.pi * (t - a) / (b - a)) ** .5
            for j in range(r.integers(2, 5)): croak(t + j * r.uniform(.40, .58), side, f * r.uniform(.975, 1.025), r.integers(5, 12), r.uniform(29, 43), vol * r.uniform(.7, 1))
            t += r.uniform(2.4, 6.5); k += 1
    if frogs:      # crickets: only when the rain lets them through
        for f, side, g in ((4150, -1.3, .5), (4480, .9, .7), (3900, 1.4, .4), (4300, -.5, .3)):
            t = np.arange(n) / SR; chirp = 1 / r.uniform(.55, .8); e = ((t * chirp + r.uniform(0, 1)) % 1 < .32) * (.5 - .5 * np.cos(2 * np.pi * 27 * t)); put(dry, .035 * g * e * np.sin(2 * np.pi * f * t) * sum(bump(n, (a + b) / 2, (b - a) / 2, (b - a) / 2) for a, b in frogs), 0, side)
    for t0 in bell:      # a cow turns her head
        for j, dt in enumerate(np.cumsum(r.uniform(.28, .9, 5))):
            m = int(1.1 * SR); t = np.arange(m) / SR; put(out, sum(g * np.sin(2 * np.pi * 710 * q * t) * np.exp(-t / d) for q, g, d in ((1, 1, .22), (1.52, .6, .16), (2.33, .35, .09), (3.6, .15, .05))) * np.clip(t / .002, 0, 1) * r.uniform(.25, .6), t0 + dt, 1.2)
    out *= 2.6 * db(-4); out = shape(.22 * out + unit(room(out, 1.9, 1600, .04)) * np.sqrt((out ** 2).mean()) * .97, lo(2400)) if frogs or len(bell) else out
    at = times(2.6 * fire * db(6 * wander(n, 2, 9)), n); m = len(at); fall(dry, at, r.normal(.62, .10, m), r.lognormal(-.6, .75, m).clip(0, 1.5) * .24, cols(LU(700, 2600, m)), cols(U(.0008, .003, m)), cols(U(.2, .8, m)), LU(.0003, .003, m), LU(3000, 14000, m), U(1, 2.4, m), np.full(m, 15000.), 5)      # wood
    g = np.clip(gust - .5, 0, None); at = times(900 * g, n); m = len(at)      # dry palm leaves rub: thousands of short scratches
    if m: fall(dry, at, U(-.2, 1.5, m), .16 * g[at] * r.lognormal(0, .5, m), cols(np.full(m, 900.)), cols(np.full(m, .001)), cols(np.zeros(m)), U(.002, .009, m), LU(1500, 5200, m), U(.8, 1.8, m), np.full(m, 9000.), 6)
    return out + dry + .10 * unit(shape(noise(n, .2), both(hi(160), lo(600)))) * (np.clip(gust, 0, None) ** 1.3)[:, None]
def put(out, x, at, side):
    s = np.sin(side); late = int(abs(s) * .0006 * SR); i = int(at * SR); n = len(out); near = 1 if s > 0 else 0; ix = (i + np.arange(len(x))) % n; np.add.at(out[:, near], ix, x); np.add.at(out[:, 1 - near], (ix + late) % n, np.convolve(x, [.5, .3, .2], 'same') * (1 - .45 * abs(s)))

# ------------------------------------------------------------------ 8. the music
SA = 146.83 * 1.5 / 1.5; N_ = {'S': 1, 'R': 9 / 8, 'm': 4 / 3, 'P': 3 / 2, 'n': 9 / 5}
def hz(q): return SA * 2 * N_[q.strip('.\'')] * 2. ** (q.count("'") - q.count('.'))      # . the octave below, ' above
def flute(notes, beat=1.2):
    """Low bansuri. notes: (note, beats, how it comes: 'm~' slides from there, 'an' swings slowly towards Ma as Re does in Megh). One breath, no joints."""
    n = int((sum(b for _, b, *_ in notes) * beat + .5) * SR); lf, a = np.zeros(n), np.zeros(n); i = 0; last = None
    for q, b, *o in notes:
        m = int(b * beat * SR); t = np.arange(m) / SR; L = m / SR; o = o[0] if o else ''
        if q == '_': lf[i:i + m] = np.log2(last); last = None; i += m; continue
        g = np.full(m, np.log2(hz(q))); frm = np.log2(hz(o[:-1])) if o.endswith('~') else np.log2(last) if last else g[0] - .05; slow = .30 if o.endswith('~') else .11
        g += (frm - g[0]) / (1 + np.exp((t - slow * 1.3) / (slow * .30)))
        if o == 'an': g += (np.log2(hz('m')) - np.log2(hz('R'))) * .40 * (.5 - .5 * np.cos(2 * np.pi * .95 * t)) * np.clip((t - .3) / .5, 0, 1) * np.clip((L - t) / .7, 0, 1)
        g += .0042 * np.sin(2 * np.pi * 4.6 * t) * np.clip((t - .7) / .9, 0, 1) * np.clip((L - t) / .5, 0, 1)
        lf[i:i + m] = g; a[i:i + m] = (np.clip(t / .16, 0, 1) if last is None else 1 - .16 * np.exp(-t / .06)) * (.74 + .26 * np.sin(np.pi * np.clip(t / L, 0, 1))); last = hz(q); i += m
        if i < n and notes[-1][0] == q and (q, b) == notes[-1][:2]: lf[i:] = g[-1]
    k = int(.030 * SR); w = np.hanning(k) / np.hanning(k).sum(); lf = np.convolve(np.pad(lf, k, 'edge'), w, 'same')[k:-k]; k = int(.12 * SR); w = np.hanning(k) / np.hanning(k).sum(); a = np.convolve(np.pad(a, k), w, 'same')[k:-k]
    drift = np.interp(np.arange(n), np.arange(0, n + 4800, 4800), r.standard_normal(len(np.arange(0, n + 4800, 4800)))); f = 2 ** (lf + .0012 * drift); a = a * (1 + .05 * drift); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(g * a ** (1 + .5 * k) * np.sin(k * ph + .6 * k) for k, g in enumerate((1, .30, .16, .05, .022, .010), 1))
    air = unit(shape(r.standard_normal(n), lambda q: np.exp(-(np.log2(np.maximum(q, 1) / 1500) / 1.2) ** 2))); return x + .045 * air * a ** .7 * (1 + .6 * np.sin(ph))
def string(f, secs=9., soft=1.):
    """One long tone of a gut string on a gourd."""
    t = np.arange(int(secs * SR)) / SR; x = sum(np.sin(np.pi * k * .21) / k ** (1.5 + .3 * soft) * np.sin(2 * np.pi * k * f * (1 + .00004 * k * k) * t * 1 + k) * np.exp(-t * (.42 + .16 * k + .02 * k * k)) for k in range(1, 15)); return x * (1 - np.exp(-t / .004)) * np.clip((secs - t) / 1.5, 0, 1)
def tanpura(secs):      # P. S S S, the string touching its bridge: the high partials bloom after the stroke
    out = np.zeros((int((secs + 8) * SR), 2)); T = 0; k = 0
    while T < secs:
        f = (SA * .75, SA, SA * 1.0018, SA / 2)[k % 4]; t = np.arange(int(7 * SR)) / SR; x = sum(np.sin(2 * np.pi * h * f * t + h * h) * np.exp(-t * (.45 + .03 * h)) * (h ** -.75) * (1 - np.exp(-t / (.02 + .028 * h))) for h in range(1, 20)); i = int(T * SR); m = min(len(x), len(out) - i); p = (-.25, .2, -.1, .1)[k % 4]; out[i:i + m] += x[:m, None] * [.7 - p, .7 + p] * r.uniform(.8, 1); T += 1.25 + r.normal(0, .02) + (k % 4 == 3) * .3; k += 1
    t = np.arange(len(out)) / SR; return out * (np.clip(t / 5, 0, 1) * np.clip((secs + 8 - t) / 8, 0, 1))[:, None]
PHRASES = [      # at 50 beats a minute
    [("n.", 1), ("S", 1.5), ("R", 4, 'an'), ("_", .6), ("m", .8), ("R", 1, 'm~'), ("P", 2.6, 'R~'), ("m", .8), ("R", 3, 'm~'), ("S", 3.2, 'R~')],
    [("R", 1), ("m", 1), ("P", 3), ("n", 1.2, 'P~'), ("m", .8), ("P", 3), ("_", .5), ("m", 1), ("R", 3, 'm~'), ("n.", 1), ("S", 3.5)],
    [("S'", 3), ("n", 1), ("P", 2.4, 'n~'), ("m", 1), ("R", 3.2, 'm~'), ("_", .5), ("n.", 1), ("P.", 2, 'n.~'), ("n.", 1), ("S", 3.5)]]
PLUCK = [(0, 'S', 1.), (2.6, 'm', .55), (3.9, 'R', .8), (7.6, 'm', .5), (8.8, 'P', .75), (12.2, 'n', .5), (13.4, 'P', .6), (14.6, 'm', .5), (15.8, 'R', .75), (19.6, 'S', .9)]      # the string alone
ASK = [("R", 1), ("m", 1), ("P", 3), ("m", .8), ("R", 2.6, 'm~')]; REPLY = [(9.6, 'P', .7), (10.8, 'm', .55), (12.0, 'R', .8), (15.0, 'n.', .55), (16.2, 'S', .95)]      # the flute asks, the string answers
SHORT = [("n.", 1), ("S", 1.5), ("R", 3.4, 'an'), ("m", .8), ("R", 1.6, 'm~'), ("S", 3.0, 'R~')]
def music(n, plan):
    """plan: (second, which). Each phrase comes out equally loud (its own average is 1); main() lays it under the rain of its own minute."""
    whole = np.zeros((n, 2))
    for at, k in plan:
        N = int(48 * SR); out = np.zeros((N, 2)); wet = np.zeros((N, 2)); o = 6.; L = 22.
        def blow(x, side=.12): put(out, x * .5, o, side); put(wet, x * .5, o, -.2)
        def pluck(t, q, v): y = string(hz(q) / 2, 9., 1.) * v; put(out, y * .6, o + t, -.45); put(wet, y * .6, o + t, .3)
        if k in (0, 4):
            x = flute(PHRASES[0] if k == 0 else SHORT); L = len(x) / SR; blow(x)
            for t, q, v in ((-2.6, 'S', .55), (4.4, 'P', .36), (9.2, 'R', .40), (13.6, 'm', .30), (L - .6, 'S', .55)):
                if k == 0 or t < 5 or t > L - 2: pluck(t, q, v)
        elif k == 1:
            for t, q, v in PLUCK: pluck(t * 1.05, q, v)
        elif k == 2:
            x = flute(ASK); blow(x); [pluck(t + .6, q, v) for t, q, v in REPLY]; L = 18.
        elif k == 3:      # one long low tone
            x = flute([("S.", 7.), ("_", .7), ("S.", 6.)]); t = np.arange(len(x)) / SR; x *= .55 + .45 * np.sin(2 * np.pi * np.clip(t / t[-1], 0, 1) * 1. - np.pi / 2) ** 2; L = len(x) / SR; blow(x, 0.)
        d = tanpura(L + 5) * (.040, .030, .036, .10, .036)[k]; i = int((o - 4) * SR); out[i:i + len(d)] += d[:N - i]; y = .75 * out + .75 * unit(room(wet, 3.2, 2400, .035)) * np.sqrt((wet ** 2).mean()); y[-SR:] *= np.linspace(1, 0, SR)[:, None]
        a, b = int(o * SR), int((o + L) * SR); y /= np.sqrt((y[a:b] ** 2).mean()); np.add.at(whole, (int((at - o) * SR) + np.arange(N)) % n, y); print('phrase %d: %.0f s from %.0f' % (k, L, at), file=sys.stderr)
    return whole


# ------------------------------------------------------------------ together
def ten_minutes(n):
    """Three waves of rain, none like another; once, before the seventh minute, hardly more than the drops from the eaves; nine thunders, five near and four far; five phrases; and round again."""
    sky = -.14 + .24 * wander(n, 9, 50) + .70 * bump(n, 98, 34, 30, 12) + .84 * bump(n, 214, 52, 52, 30) + .62 * bump(n, 486, 13, 27, 9) - 1.6 * bump(n, 388, 30, 30, 14)
    gust = .42 * wander(n, 6, 25) + .9 * bump(n, 90, 6, 9, 2) + 1.3 * bump(n, 205, 7, 11, 3) + 1. * bump(n, 480, 4, 8, 1) - .5 * bump(n, 388, 24, 26, 14) - .1
    return dict(sky=sky, gust=gust, thunder=[(12, 17, 1, .95), (90, 15, -1, .5, .5), (134, 18, -1, .9), (214, 19, 1, 1.5), (286, 15, -1, .5, .5), (350, 17, 1, .85), (408, 16, -1, .3, .8), (476, 19, -1, 1.), (530, 15, 1, .5, .5)], frogs=[(136, 157), (366, 430), (524, 542)], bell=[], music=[(42, 0), (161, 1), (314, 2), (438, 3), (550, 4)])
LEVEL = dict(far=-7.5, leaves=-4.5, roof=-8., eaves=-13., gutter=-15.5, thunder=-3.5, life=-22., music=-11.5)      # of each layer against the whole, dB (its own average over the ring); the music: against the rain of its own seconds

def layer(q):
    global r
    t = time.time(); r = np.random.default_rng(2312 + q[1]); keep = os.environ.get('KEEP') and f"{os.environ['KEEP']}/{q[0]}.npy"      # KEEP=folder: layers once worked out are taken from there (delete the file of one that was changed)
    if keep and os.path.exists(keep): return np.load(keep)
    x = WORK[q[0]](); x = (x if q[0] == 'music' else unit(x)).astype(np.float32); keep and np.save(keep, x); print(q[0], '%.0f s' % (time.time() - t), file=sys.stderr, flush=True); return x
def main(path, secs=600, only=None):
    n = int(secs * SR); p = ten_minutes(n); sky, gust = p['sky'], p['gust']
    second = lambda x: [round(float(v), 3) for v in x[::SR]]; json.dump(dict(rain=second(np.clip(.52 + .40 * sky, .03, 1)), gust=second(np.clip(gust, 0, 1.5)), flash=[[q[0] - (1.4 if len(q) < 5 else 3.), round(min(1., q[3]) * (1 - (q[4] if len(q) > 4 else 0)), 2)] for q in p['thunder']]), open(path + '.sky.json', 'w'))      # for the picture
    make = dict(far=lambda: far(n, sky), leaves=lambda: leaves(n, sky, gust), roof=lambda: roof(n, sky), eaves=lambda: eaves(n, sky), gutter=lambda: gutter(n, sky), thunder=lambda: thunder(n, p['thunder']), life=lambda: life(n, sky, gust, p['frogs'], p['bell']), music=lambda: music(n, p['music']))
    mix, wet = np.zeros((n, 2)), np.zeros((n, 2)); SEND = dict(far=0, leaves=.16, roof=.12, eaves=.13, gutter=.22, thunder=0, life=.2, music=0); stems = {}
    global WORK
    WORK = make; names = [k for k in make if not only or k in only]
    with mp.get_context('fork').Pool(int(os.environ.get('WAYS', 3))) as pool:      # each layer has its own chances: one can be changed without moving the others
        for name, x in zip(names, pool.map(layer, [(k, list(make).index(k)) for k in sorted(names, key=names.index)], chunksize=1)):
            if name == 'music':      # each phrase under the rain of its own seconds
                for at, _ in p['music']: a = int((at - 8) * SR); w = np.arange(a, a + 50 * SR) % n; g = np.sqrt((mix[w[8 * SR:28 * SR]] ** 2).mean()) if len(names) > 1 else 1; x[w] *= g
            x = x * np.float32(db(LEVEL[name])); stems[name] = x; mix += x; wet += x * SEND[name]
    mix += room(wet) if wet.any() else 0; mix = shape(mix, both(hi(24, 2), lambda f: (1 + (f / 5500) ** 2) ** -.3)); m = mix.mean(1, keepdims=True); mix = m + .70 * (mix - m); g = loud(mix); mix *= db(-23 - g)
    if 'thunder' in stems: write(path + '.thunder.wav', stems['thunder'] * db(-23 - g))      # alone, for the cut of the short film
    top = db(-4.5); a = np.abs(mix); k = db(-9); mix = np.where(a > k, np.sign(mix) * (k + (top - k) * np.tanh((a - k) / (top - k))), mix)      # only the loudest drops are rounded
    write(path, mix); return mix, stems
def write(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', path], input=x.astype('<f4').tobytes(), check=True)
def loud(x):
    e = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype('<f4').tobytes(), capture_output=True).stderr.decode(); return float(e.rsplit('I:', 1)[1].split('LUFS')[0])

if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 600, sys.argv[3].split(',') if len(sys.argv) > 3 else None)
