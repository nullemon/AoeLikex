"""The sound of the new trailer (order 22): one score from the first to the last second, every effect laid by hand, three cries. All instruments are our own (tools/music).

    python3 score22.py WORK [score|fx|all]      WORK/cries holds prahar.wav hamla.wav maaro.wav (tools/voice/trailer_cries.py); writes WORK/score.f32, WORK/sound.wav and the row of numbers

A beat is half a second. The melody is the signature of the game, "the horns": Age . of In . di a. It is heard soft over the city, bright over the village, dark in the rain, whole in the charge
and once more at the name. Under everything lies one low tone that never stops: where the drums leave, it stays. No raw sound of the game's shots is used.
"""
import math, os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); sys.path[:0] = [R + '/tools/' + q for q in ('music', 'sound', 'blender', 'film/films20')]
import compose as C, signature as G, conch as K
from cut22 import AT, END
C.SR = SR = 48000; SA = C.SA; _ = None; WORK = sys.argv[1] if len(sys.argv) > 1 else '.'; db = lambda x: 10 ** (x / 20)
T = AT      # seconds of every picture

def score():
    s = G.Sign('royal', .5, END * 2, 22, .40); s.drum = .85; b = {k: v * 2 for k, v in T.items()}; mode = lambda m: setattr(s, 'm', C.MODES[m]); CALL = G.CALL
    # ---- the one tone, the whole film long: Sa in the depth, its fifth breathing over it
    n = s.n; t = np.arange(n) / SR; key = [(0, .55), (3, .7), (6, .5), (11, .45), (13, .95), (17, .9), (22, .8), (30, .9), (30.5, 1.35), (34, 1.35), (34.6, .8), (41.5, .9), (45, 1.35), (47.5, 1.45), (50, 1.1), (55.4, .9), (56, 1.4), (59.5, 1.), (64, .9), (66, .8), (70, .5), (END, 0), (END + 9, 0)]; g = np.interp(t, *zip(*key)); f = SA / 2
    for c in (0, 1):
        x = sum(a * (1 + .22 * np.sin(2 * np.pi * (.11 + .035 * k) * t + k * 1.7 + c * 1.1)) * np.sin(2 * np.pi * f * k * t * (1 + (.0009 if c else -.0009) * (k % 2)) + k + 2.2 * c * (k > 2)) for k, a in ((1, .75), (2, 1.), (3, .55), (4, .42), (5, .16), (6, .22), (8, .10))); x *= g * .082; s.dry[c] += x; s.send[c] += x * .5
    # ---- 0: the gate. 3: the city opens
    s.hit(0, 1.05); s.put(s.pluck(SA / 2, 6, .8), 0, .7); s.put(s.horn(SA / 2, 3.2, .4, 1.8), .2, .34, 0, 1.8); s.voices(s.choir(SA, 3.4, 'men', 'o', 7, 1.2), 1, .30, 1.5); s.roll(4, 6, .03, .34, .25)
    s.hit(6, .55); s.put(s.tala(), 6, 1., .3); s.harp('0+4 7 9 7 8 7 4 7', 6, .50, -.25, SA, 3.2, .75); s.horns([(0, 1.5), (4, .5), (9, 1.5), (8, .5), (7, 2.)], 6, .26, True, 4); s.sung([(0, 1.5), (4, .5), (9, 1.5), (8, .5), (7, 2.)], 6, .40, 'women', 'a', 0, 6); s.sing([(4, 1), (5, .5), (7, 2.5, 'sway'), (8, 1), (7, 1)], 6, .34, .25)
    # ---- 6: the village; every age a stroke, and one voice more on the bright form of the tune
    mode('home'); a = b['village']; V = [(0, .75), (4, .25), (9, .5), (8, .5), (7, 1.)]      # three beats, the call in small
    for k, q in enumerate((0, 3, 6, 8)): s.hit(a + q, .55 + .13 * k); s.put(s.tala(), a + q, .6 + .2 * k, .35)
    for i in range(3): s.harp('0 4 7 4 2 4', a + 3 * i, .44, .28, SA, 1.6)
    s.follow(V, a, .50, busy=False); s.sing(V, a + 3, .46, .2); s.follow(V, a + 3, .36, busy=False); s.sung(V, a + 6, .44, 'women', 'a', 0, 6); s.sing(V, a + 6, .40, .2); s.horns(V[:2], a + 8, .26, True, 4); s.beats('D.tN.t', a + 3, a + 6, .5); s.beats('D.tNtN', a + 6, a + 9, .6); s.beats('DtNtTN', a + 9, a + 14, .68)
    s.pound(a + 6, a + 14, ((0, 1, 1), (1.5, .5, 0)), .34, 3); s.harp('9 8 7 8', b['market'], .46, -.2, SA, 1.4); s.sing([(9, .5), (8, .5), (7, .5), (8, .5), (4, 1.6, 'shake')], b['market'], .42, .2)
    # ---- 13: night and rain. The tune at half pace in the low horns, the flat second bites
    mode('royal'); a = b['night']; s.hit(a, .75); s.section(SA / 2, 1.6, a, .44, .6, 4); s.sung([(0, 3), (1, 1), (0, 4)], a, .52, 'men', 'o', 0, 8); s.horns([(0, 2), (1, 1), (0, 1), (-1, 1.), (0, 3.)], a, .26, True, 4)
    for q in range(8): s.put(s.war(1.25), a + q, .30 + .02 * q, -.06, 1.1); s.put(s.war(1.05), a + q + .5, .15 + .015 * q, .14, 1.1)
    s.hit(b['night'] + 6, .7)
    # ---- 17: the conch has the word. Then the drums, slow, under the flag
    a = b['conch']; s.sung([(0, 5.5)], a + .2, .26, 'men', 'o', 0, 6); s.put(s.pluck(SA / 2, 6, .8), a, .5); a = b['flag']; [s.hit(a + q, v) for q, v in ((0, .5), (1.5, .3), (2, .55), (3, .42), (3.5, .5))]
    # ---- 22: the ride: three and three and two; 26: the elephants: every second a foot
    a = b['ride']; beat = ((0, 1), (.75, .62), (1.5, .85), (2, .4), (2.5, .55), (3, .95), (3.5, .6))
    for r in (0, 1):
        for q, v in beat: s.put(s.war(1.2 if v > .8 else .86), a + 4 * r + q, (.52 + .10 * r) * v, -.1 if v > .8 else .16, .9)
        s.beats('X.tT.tN.t.N.X.TT', a + 4 * r, a + 4 * r + 4, .62 + .1 * r); s.hit(a + 4 * r, .62)
    s.horns([(0, .75), (0, .25), (4, 1.), (3, .5), (2, .5), (1, 1.)], a, .30, True, 5); s.horns([(4, .75), (4, .25), (7, 1.), (8, .5), (7, .5), (5, 1.)], a + 4, .33, True, 5); s.sung([(4, 1), (7, 1.5), (8, .5), (7, 1)], a + 4, .42, 'men', 'a', 0, 7)
    a = b['tusker']; s.pound(a, a + 8, ((0, 1.15, 1), (1, .45, 0), (2, .95, 1), (3, .45, 0), (3.5, .5, 0)), .72); s.hit(a, .8); s.hit(a + 4, .85); s.horns([(0, 1.5), (1, .5), (0, 1), (-1, 1)], a, .36, True, 6); s.horns([(4, 1.5), (5, .5), (7, 1), (8, 1.)], a + 4, .38, True, 6); s.sung([(0, 1.5), (1, .5), (0, 1), (-1, 1), (4, 1.5), (5, .5), (7, 1), (8, 1)], a, .50, 'men', 'a', 0, 8); s.beats('D.tDN.tt G.tTN.TT', a, a + 7, .56, .3); s.roll(a + 5, a + 8, .10, .62)
    # ---- 30: both armies. The drums stop on a stroke; the tone, and a heart
    a = b['line']; s.hit(a, .95); s.put(s.tala(), a, .9, .3); s.put(s.pluck(SA / 2, 6, .7), a, .6); s.voices(s.choir(SA, 4.6, 'men', 'o', 7, .8), a + .5, .34, 1.4); s.put(s.horn(SA / 2, 4.4, .3, 1.8), a + .3, .32, 0, 1.6)
    for q, v in ((2, .42), (2.5, .28), (4 - .5 * 0, .0), (5.75, .0), (6.25, .40), (6.6, .27), (8.0, .5), (8.4, .34)): v and s.put(s.war(1.35), a + q, v, 0, 1.)
    # ---- 34.5: the charge. Everybody on the call, twice, the second time higher
    a = b['charge']; s.all_(a, 1.0); s.hit(a, 1.3); s.put(s.tala(), a, 1.6, .3)
    for r in range(3):
        for q, v in beat:
            if 4 * r + q < 13.5: s.put(s.war(1.2 if v > .8 else .86), a + 4 * r + q, .74 * v, -.1 if v > .8 else .16, .8)
    s.beats('X.tTtTN.tTN.XtTT', a, a + 14, .78); [s.harp('0 0 4 0 7 4 1 0', a + 4 * r, .40, .28, SA / 2, 1.2) for r in range(3)]
    e = b['tusks']; s.hit(e, 1.3); s.put(s.tala(), e, 1.5, -.3); s.section(SA / 2, 1.3, e, .52, .9, 5); L = [(9, 1), (8, .5), (7, .5), (8, 1), (4, 1)]; s.horns(L, e, .40, True, 6); s.sung(L, e, .60, 'men', 'a', 0, 9); s.sung(L, e, .46, 'women', 'a', 1, 6)
    e = b['lances']; s.hit(e, 1.3); s.put(s.tala(), e, 1.5, .3); L = [(7, .5), (8, .5), (9, 1), (11, 1.), (9, .6)]; s.horns(L, e, .42, True, 6); s.sung(L, e, .62, 'men', 'a', 0, 9); s.sung(L, e, .46, 'women', 'a', 1, 6)
    # ---- 41.5: the guns. Tight and low; the blows are theirs; after the second only the tone
    a = b['volley']; s.hit(a, .8); s.beats('D.t.t.t.', a, a + 5.9, .5); s.pound(a, a + 6, ((0, .8, 1), (.5, .3, 0), (1, .45, 1), (1.5, .3, 0)), .46, 2); s.section(SA / 2, 1.0, a, .34, .6, 4); s.section(SA / 2, .9, a + 4, .30, .6, 4); s.roll(a + .75, a + 2, .04, .4); s.roll(a + 4.25, a + 6, .04, .55); s.hit(a + 2, 1.); s.hit(a + 6, 1.15); s.voices(s.choir(SA, 3.2, 'men', 'o', 7, .6), a + 7, .34, 1.4); s.put(s.pluck(SA / 2, 5, .7), a + 6, .5)
    # ---- 47.5: the great gun: a breath, the shot, the stone; with the stone the horns come back, falling
    a = b['gun']; s.put(s.war(1.35), a, .5, 0, 1.1); s.put(s.war(1.35), a + 1, .42, 0, 1.1); s.hit(a + 2, 1.1); s.roll(a + 3, a + 5.5, .06, .75); s.section(SA * 16 / 15 / 2, 1.5, a + 3, .32, .7, 4)
    a = b['fall']; s.hit(a, 1.35); s.put(s.tala(), a, 1.5, .3); L = [(9, 1), (8, .5), (7, 1), (5, .5), (4, 1.)]; s.horns(L, a, .42, True, 7); s.sung(L, a, .62, 'men', 'a', 0, 9); s.hit(a + 2, .9); s.pound(a, a + 4, ((0, 1, 1), (1, .6, 1), (1.5, .5, 0), (2, .9, 1), (3, .7, 1), (3.5, .7, 0)), .70); s.roll(a + 2, a + 4, .15, .7)
    a = b['gap']; s.hit(a, 1.25); s.put(s.tala(), a, 1.5, -.3); L = [(0, .75), (4, .25), (9, 1.), (8, .5), (9, .5), (11, 1.), (9, .5), (8, 1.4)]; s.horns(L, a, .44, True, 7); s.sung(L, a, .62, 'men', 'a', 0, 9); s.sung(L, a, .5, 'women', 'a', 1, 6); s.beats('X.tTtTN.tTN.XtTT', a, a + 6, .78)
    for q, v in [*beat, *[(4 + q, v) for q, v in beat if q < 2]]: s.put(s.war(1.2 if v > .8 else .86), a + q, .72 * v, -.1 if v > .8 else .16, .8)
    # ---- 55.5: rain. One slow foot a second
    a = b['storm']; s.hit(a, .8); s.sung([(0, 3), (1, 1.), (0, 3.6)], a, .44, 'men', 'o', 0, 8); s.section(SA / 2, 3.6, a, .30, .4, 4); s.section(SA / 2 * 16 / 15, 1.6, a + 3, .22, .4, 3)
    # ---- 59.5: six pictures, six strokes, each a step higher. 64: the fires; 66: the name
    a = b['six']; D = (0, 1, 2, 3, 4, 5)
    for k, d in enumerate(D): e = a + 1.5 * k; s.hit(e, .85 + .08 * k); s.put(s.tala(), e, .8 + .12 * k, .3 * (-1) ** k); s.section(s.hz(d + 0), .72, e, .34 + .02 * k, .85, 6); s.section(s.hz(d) / 2, .72, e, .30, .7, 4); s.voices(s.choir(s.hz(d) , .85, 'men', 'a', 8, .12), e, .55, 1.2); s.put(s.war(.9), e + .75, .5, .15, .9); s.put(s.war(.9), e + 1.125, .4, .15, .9)
    a = b['title']; s.hit(a, .9); s.section(s.hz(4), 1.7, a, .30, .6, 5); s.section(SA / 2, 1.9, a, .4, .7, 4); s.voices(s.choir([(s.hz(4), 1.), (s.hz(8), 1.)], 2.1, 'women', 'a', 6, .5), a, .42, 1.4); s.voices(s.choir([(s.hz(0), 1.), (s.hz(1), 1.)], 2.1, 'men', 'a', 8, .5), a, .5, 1.4); s.roll(a + .5, a + 4, .06, .95)
    e = b['name']; s.hit(e, 1.5); s.hit(e + .02, 1.); s.put(s.tala(), e, 2., .3); s.put(s.tala(), e, 1.5, -.35); s.section(s.hz(7), 4.6, e, .46, .85, 7); s.section(s.hz(0), 4.8, e, .42, .7, 5); s.section(SA / 2, 5., e, .46, .8, 5); s.section(s.hz(7) * 1.5, 4.4, e, .28, .7, 4); s.section(s.hz(9), 4.2, e, .22, .7, 3); s.voices(s.choir(s.hz(7), 5., 'men', 'a', 9, .15), e, .7, 1.5); s.voices(s.choir(s.hz(9), 4.8, 'women', 'a', 6, .3), e, .42, 1.6); s.voices(s.choir(s.hz(4), 4.8, 'women', 'a', 6, .3), e, .42, 1.6)
    s.put(s.war(1.3), e + 4, .5, 0, 1.2); s.put(s.war(1.3), e + 8, .3, 0, 1.2); s.harp('9 8 7', e + 7, .34, .3, dur=5, step=1.)
    x = s.finish()[:, :round(END * SR)].T.astype(np.float32); return x

# ------------------------------------------------------------------ what is laid by hand
def load(p, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def snd(n): return load(f'{R}/assets/sound/{n}.mp3')
def edge(x, a=.01, z=.4):
    x = x.copy(); i, j = int(a * SR), min(len(x), int(z * SR)); x[:i] *= (np.sin(np.linspace(0, np.pi / 2, i)) ** 2)[:, None]; x[-j:] *= (np.cos(np.linspace(0, np.pi / 2, j)) ** 2)[:, None]; return x
def rms(x, to):      # its loudest 0.2 s at this level (dB)
    e = np.convolve((x ** 2).mean(1), np.ones(9600) / 9600, 'same').max(); return x * db(to) / math.sqrt(e + 1e-12)
def flt(x, lo=20, hi=20000):
    f = np.fft.rfftfreq(len(x), 1 / SR)[:, None]; return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4) / np.sqrt(1 + (f / hi) ** 4), len(x), axis=0)
g = np.random.default_rng(22)
def pan(x, p): return x * [min(1, 1 - p), min(1, 1 + p)]
def hoofs(secs, horses, far, stone=False, seed=1):
    """A canter: three beats and a rest, near the music's own time; every horse a little off, near ones clear, the many only a rolling."""
    import opening_cut as O; r = np.random.RandomState(seed); out = np.zeros((int((secs + .6) * SR), 2)); bank = [np.interp(np.arange(0, 1, 1 / (len(h) * SR / 44100)) * len(h), np.arange(len(h)), h) for h in ((O.stone_hoof if stone else O.hoof)(r) for _ in range(24))]
    for h in range(horses):
        per = .5 * (1 + r.normal(0, .02)); ph = r.uniform(0, .5) if h else 0; v = 1 / (1 + far * h / horses * 4); p = r.uniform(-.7, .7) if h else .1; k = 0
        while (t := k * per + ph) < secs:
            for d, w in ((0, .8), (.13, .7), (.25, 1.)):
                x = bank[r.randint(24)] * v * w * r.uniform(.7, 1.1); i = max(0, int((t + d + r.normal(0, .006)) * SR)); m = min(len(x), len(out) - i); out[i:i + m] += x[:m, None] * [1 - max(0, p), 1 + min(0, p)]
            k += 1
    return out
def step():      # an elephant's foot: a low push, then wet earth
    import opening_cut as O; r = np.random.RandomState(int(g.integers(1 << 30))); x = O.step(r, 1.); x = np.interp(np.arange(0, len(x) - 1, 44100 / SR), np.arange(len(x)), x); return np.stack([x, x], 1)
def call(low=.85, high=3.5):      # the conch of the game, blown longer, whole, in the tune's own Sa
    r = np.random.default_rng(901); src = K.shell(); o = np.zeros(int((low + high + 2.2) * K.R)); lo = K.tone(src, K.LOW, 293.7, low, r, .8, .06, creep=.86, rise=.13, sag=1.05, up=1., swell=0., att=.09, rel=.07); hi = K.tone(src, K.HIGH, 578, high, r, .85, .05, creep=.90, rise=.12, sag=.93, up=1.016, swell=.40, att=.06, rel=.75)
    o[:len(lo)] += .62 * lo; i = int((low - .05) * K.R); o[i:i + len(hi)] += hi; x = K.land(o, 1, low + high + 1.9); x = np.interp(np.arange(0, len(x) - 1, K.R / SR), np.arange(len(x)), x); return np.stack([x, np.r_[np.zeros(14), x[:-14]]], 1)
def shots(n, spread=.075):
    out = np.zeros((int(2.6 * SR), 2)); src = [snd(f'matchlock_{k}') for k in (1, 2, 3)]
    for q in range(n): x = src[q % 3]; at = np.arange(0, len(x) - 1, g.uniform(.86, 1.1)); x = np.stack([np.interp(at, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); i = int(g.uniform(0, spread) * SR); m = min(len(x), len(out) - i); out[i:i + m] += pan(x[:m], g.uniform(-.8, .8)) * g.uniform(.5, 1)
    m = int(2.4 * SR); t = np.arange(m) / SR; roll = flt(g.standard_normal((m, 2)), 50, 420) * (np.exp(-t * 2.6) * np.clip(t / .05, 0, 1))[:, None]; return rms(out, -14) + np.pad(rms(roll, -20), ((0, len(out) - m), (0, 0)))
def stones(secs=3.2, n=420):
    """A wall comes down: heavy blocks first, then bricks, then grit that runs out."""
    out = np.zeros((int((secs + 1) * SR), 2)); L = len(out); t = np.arange(L) / SR; e = np.clip(t / .25, 0, 1) * np.exp(-np.maximum(0, t - 1.0) * 1.7); out += rms(flt(g.standard_normal((L, 2)), 32, 130) * e[:, None], -15) + rms(flt(g.standard_normal((L, 2)), 300, 2600) * (e ** 1.5)[:, None], -29)
    for _ in range(n):
        a = secs * g.beta(1.5, 3.2); big = g.random() < .22 * math.exp(-a); f = g.uniform(70, 170) if big else g.uniform(260, 1500); m = int((.22 if big else .05) * SR); u = np.arange(m) / SR; x = (np.sin(2 * np.pi * f * u * (1 + .15 * np.exp(-u * 60))) + .9 * np.convolve(g.standard_normal(m), np.ones(6 if big else 3) / 3, 'same')) * np.exp(-u * (22 if big else 85)) * min(1, 1); i = int(a * SR); q = (.20 if big else .055) * g.lognormal(0, .4); out[i:i + m] += pan(np.stack([x, x], 1), g.uniform(-.7, .7)) * q
    return out
def rain(secs, wet=1.):      # out of the new sound of the rain film
    f = WORK + '/rain.wav'; x = load(f) if os.path.exists(f) else np.stack([flt(g.standard_normal((SR * 60, 1)), 300, 6000)[:, 0]] * 2, 1); return x[80 * SR:int((80 + secs) * SR)]

def lay():
    n = round(END * SR); fx = np.zeros((n, 2)); log = []; cry = lambda k: load(f'{WORK}/cries/{k}.wav')
    def put(name, x, at, to, a=.01, z=.4, p=0.): x = rms(edge(pan(x, p), a, z), to); i = round(at * SR); m = min(len(x), n - i); fx[i:i + m] += x[:m]; e = np.abs(x).max(1); on = np.flatnonzero(e > db(-46)); log.append((at, at + (on[-1] / SR if len(on) else 0), name))
    put('gate', snd('gate_open_1'), 1.0, -19, .1, .9); put('creak', flt(snd('creak_2'), 60, 2500), .7, -26, .2, .6)
    put('koel', snd('koel_1'), 4.0, -30, .02, .5, .4); put('market', snd('market_1')[:int(3.4 * SR)], T['market'] - .6, -27, .6, 1.2); put('hammer', snd('hammer_1'), T['smith'], -21); put('hammer', snd('hammer_2'), T['smith'] + .5, -22)
    put('rain', rain(6.4), T['night'] - .5, -24, .8, 2.6); put('hoofs on stone', hoofs(3.9, 5, .8, True, 3) * np.interp(np.arange(int(4.5 * SR)) / SR, [0, 3, 4.5], [.35, 1, .25])[:, None], T['night'], -21, .2, 1.); put('thunder', load(f'{R}/assets/sound/thunder_near_1.mp3'), T['night'] + 3.02, -15, .005, 2.5)
    put('conch', call(), T['conch'] + .15, -18, .01, .3); put('cloth', flaps(2.6), T['flag'], -27, .2, .8)
    put('hoofs', hoofs(4.0, 9, .8, False, 5), T['ride'], -19, .05, .7); [put('foot', step(), T['tusker'] + k, -19, .005, .4, .15 * (-1) ** k) for k in range(4)]; put('trumpet', snd('elephant_trumpet_1'), T['tuskers'] + .1, -18, .01, .6)
    put('wind', wind(6.0), T['line'], -25, 1., 1.6); put('horse', snd('horse_snort_1'), T['line'] + 1.0, -26, .01, .3, -.4)
    put('PRAHAAR', cry('prahar'), T['cry'], -11.5, .001, .8); put('HAMLA', cry('hamla'), T['answer'], -10.5, .002, 1.2)
    put('hoofs, many', hoofs(6.6, 26, 1., False, 7), T['charge'] + .1, -17, .4, 1.2); put('trumpet', snd('elephant_trumpet_3'), T['tusks'] - .15, -17, .01, .6, -.3); f1 = snd('elephantfall_1'); th = np.zeros((max(len(f1), int(1.2 * SR)), 2)); th[:len(f1)] += rms(f1, -8); th[:int(1.2 * SR)] += rms(thud(), 0); put('the blow', th, T['tusks'], -13); put('lances', clash(), T['lances'], -15, .002, .6); put('horse', snd('horse_neigh_1'), T['lances'] + .6, -23, .01, .5, .4)
    put('volley 1', shots(24), T['volley'] + 1, -11.5, .001, .9); put('men fall', falls(12), T['volley'] + 1.25, -23, .01, .5); put('volley 2', shots(30), T['volley'] + 3, -10.5, .001, 1.); put('men fall', falls(24), T['volley'] + 3.3, -22, .01, .6); put('wind', wind(4.2), T['volley'] + 3.6, -25, .8, 1.4)
    put('the great gun', cannon(), T['gun'] + 1, -9.5, .001, 1.); put('hit', thud(1.2), T['gun'] + 1.55, -14); put('cracks', cracks(), T['gun'] + 1.7, -23, .01, .4); put('the wall', stones(), T['fall'], -13, .02, 1.2)
    put('hoofs', hoofs(3.2, 24, .8, False, 9), T['gap'] - .3, -17, .4, .8); put('MAARO', cry('maaro'), T['gap'] + .4, -16, .002, 1.2)
    put('rain', rain(5.4), T['storm'] - .5, -21, .6, 1.4); [put('foot', step(), T['storm'] + .5 + k, -15, .005, .4) for k in range(4)]; put('trumpet, near', snd('elephant_trumpet_2'), T['storm'] + 1.6, -15, .01, .9)
    put('conch', call(.6, 3.4), T['name'] - .5, -20, .01, .3); put('fires', flt(wind(3.), 200, 3000), T['title'], -28, .5, 1.)
    return fx.astype(np.float32), log
def wind(secs): n = int(secs * SR); t = np.arange(n) / SR; return flt(g.standard_normal((n, 2)), 150, 700) * (1 + .5 * np.sin(2 * np.pi * .33 * t) + .25 * np.sin(2 * np.pi * .9 * t + 1))[:, None]
def flaps(secs): n = int(secs * SR); t = np.arange(n) / SR; e = np.abs(np.sin(2 * np.pi * 1.55 * t + .6 * np.sin(2.1 * t))) ** 5; return flt(g.standard_normal((n, 2)), 170, 1700) * (.12 + e)[:, None]
def thud(v=1.): m = int(1.2 * SR); t = np.arange(m) / SR; x = np.sin(2 * np.pi * np.cumsum(48 + 60 * np.exp(-t * 22)) / SR) * np.exp(-t * 6) + .5 * flt(g.standard_normal((m, 1)), 120, 1400)[:, 0] * np.exp(-t * 16); return np.stack([x, x], 1) * np.clip(t / .002, 0, 1)[:, None]
def cannon():
    a = snd('cannon_1'); b = snd('cannon_3'); m = int(3.6 * SR); x = np.zeros((m, 2)); x[:min(m, len(a))] += a[:m] / np.abs(a).max(); x[:min(m, len(b))] += .6 * b[:m] / np.abs(b).max(); t = np.arange(m) / SR; boom = np.sin(2 * np.pi * np.cumsum(36 + 55 * np.exp(-t * 16)) / SR) * np.exp(-t * 2.8); roll = flt(g.standard_normal((m, 2)), 40, 260); return x + .7 * boom[:, None] + rms(roll, -16) * (np.exp(-t * 1.7) * np.clip(t / .08, 0, 1))[:, None] * 2
def cracks():
    out = np.zeros((int(1.3 * SR), 2))
    for a in np.sort(g.uniform(0, .85, 16)): m = int(.03 * SR); u = np.arange(m) / SR; x = flt(g.standard_normal((m, 1)), 500, 5200)[:, 0] * np.exp(-u * 190); i = int(a * SR); out[i:i + m] += pan(np.stack([x, x], 1), g.uniform(-.3, .3)) * (.4 + a)
    return out
def clash():
    out = np.zeros((int(1.6 * SR), 2))
    for q in range(16): x = snd(('spear_1', 'shield_1', 'shield_2', 'sword_2', 'spear_3', 'stab_1')[q % 6]); x = x / np.abs(x).max(); i = int((abs(g.normal(0, .14)) if q else 0) * SR); m = min(len(x), len(out) - i); out[i:i + m] += pan(x[:m], g.uniform(-.7, .7)) * g.uniform(.4, 1)
    m = len(out); return out / np.abs(out).max() + .6 * np.pad(thud(), ((0, m - int(1.2 * SR)), (0, 0)))
def falls(k):
    out = np.zeros((int(2.2 * SR), 2))
    for q in range(k): m = int(.25 * SR); u = np.arange(m) / SR; x = flt(g.standard_normal((m, 1)), 70, 600)[:, 0] * np.exp(-u * 26) * np.clip(u / .006, 0, 1); i = int(g.beta(1.6, 2.6) * 1.5 * SR); out[i:i + m] += pan(np.stack([x, x], 1), g.uniform(-.8, .8)) * g.uniform(.5, 1)
    return out

# ------------------------------------------------------------------ together
def lufs(x): e = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype('<f4').tobytes(), capture_output=True).stderr.decode(); return float(e.rsplit('I:', 1)[1].split('LUFS')[0])
def join():
    x = np.fromfile(WORK + '/score.f32', np.float32).reshape(-1, 2).astype(float); fx, log = lay(); n = len(fx); x = x[:n]; x *= db(-18.5 - lufs(x)); t = np.arange(n) / SR
    # the score bows to the cries, the conch and the great blows, and never by more than a few dB
    dip = np.zeros(n); D = lambda a, z, d, u=.12, v=.5: np.minimum(dip, -d * np.clip((t - a + u) / u, 0, 1) * np.clip((z + v - t) / v, 0, 1), out=dip); D(T['conch'], T['conch'] + 4.2, 4, .3, 1.); D(T['cry'], T['cry'] + 1.1, 5); D(T['answer'], T['charge'] - .1, 5, .1, .15); D(T['gun'] + 1, T['gun'] + 1.8, 3); D(T['storm'] + 1.6, T['storm'] + 3.4, 3); x *= db(dip)[:, None]
    # how the whole thing grows: the village soft, the charge great, the six pictures climb, the name is the greatest
    x *= db(np.interp(t, [0, 5.9, 6, 12.9, 13, 17, 22, 26, 30, 34.4, 34.5, 41.4, 41.6, 47, 50, 55.4, 55.6, 59.4, 59.5, 63.9, 65.8, 66, 70, END], [0, 0, -2.5, -2.5, -1, -1.5, -.5, 1, 0, 0, 1.5, 2, -1, 0, 1.5, 1.5, 0, 0, 1, 4.5, 4, 5.5, 4.5, 5]))[:, None]
    mix = x + fx; mix = flt(np.concatenate([mix, np.zeros((SR, 2))]), 28, 19000)[:n]; mix *= np.clip((END - t) / 1.2, 0, 1)[:, None] ** 1.3; gain = 0; raw = mix
    for _ in range(4): gain += -16 - lufs(limit(raw * db(gain)))
    mix = limit(raw * db(gain)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', WORK + '/sound.wav'], input=mix.astype('<f4').tobytes(), check=True); numbers(mix, log); return mix
def limit(x, top=db(-1.8)):      # looks 4 ms ahead, lets go in 90 ms
    a = np.abs(x).max(1); k = 192; q = np.minimum(1, top / np.maximum(a, 1e-9)); p = np.pad(q, (k, k), constant_values=1.); w = np.lib.stride_tricks.sliding_window_view(p, 2 * k + 1).min(1); out = np.empty(len(w)); y = 1.; r = 1 - math.exp(-1 / (.09 * SR)); w = w.tolist()
    for i, v in enumerate(w): y = v if v < y else y + (v - y) * r; out[i] = y
    out = np.convolve(np.pad(out, (96, 96), mode='edge'), np.ones(193) / 193, 'valid'); return np.clip(x * out[:, None], -top, top)
def numbers(x, log):
    q = SR // 4; e = [10 * math.log10((x[i:i + q] ** 2).mean() + 1e-12) for i in range(0, len(x) - q + 1, q)]; print('LUFS %.1f peak %.1f' % (lufs(x), 20 * math.log10(np.abs(x).max())))
    for s in range(0, len(e), 20): print('%5.1f' % (s / 4), ' '.join('%3.0f' % v for v in e[s:s + 20]))
    print('under -34 dB between 1 and 70 s:', [(i / 4, round(v)) for i, v in enumerate(e) if 1 <= i / 4 < 70 and v < -34]); print('jumps over 14 dB:', [(i / 4, round(e[i] - e[i - 1])) for i in range(1, len(e)) if abs(e[i] - e[i - 1]) > 14 and i / 4 < 70])
    many = max((sum(1 for a, b, _ in log if a <= s < b), s) for s in np.arange(0, END, .1)); print('most effects at one time:', many[0], 'at %.1f' % many[1], [n for a, b, n in log if a <= many[1] < b])
if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    if what in ('score', 'all'): score().tofile(WORK + '/score.f32')
    if what in ('fx', 'all'): join()
