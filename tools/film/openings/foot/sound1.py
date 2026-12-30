"""Opening 1, step 4: the sound. Everything is reckoned here, except a kettle drum hit and a strip of wind which are our own.   python3 sound1.py <out.wav>"""
import sys, os, math
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender'); D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [D, B]; out = os.path.abspath(sys.argv[1]); sys.argv = ['opening_cut', 'x', 'elephant', 'x']
import numpy as np, subprocess, opening_cut as C, water1 as W
SR = C.SR; DUR = W.N / 24 if len(sys.argv) < 0 else 6.0; mix = np.zeros((int(DUR * SR), 2)); g = np.random.RandomState(3); band = C.band
def put(x, t, vol, pan=0.): C.add(mix, np.asarray(x, float) * vol, t, pan)
def boom(hard, long=1.1):
    """A foot of four tons, felt more than heard."""
    t = np.arange(int(long * SR)) / SR; f = 34 + 30 * np.exp(-t * 16); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.6) + .55 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR) * np.exp(-t * 8) + .30 * np.sin(2 * np.pi * np.cumsum(f * 3.6) / SR) * np.exp(-t * 13); n = g.normal(size=len(t)); x = np.tanh(1.8 * x) * .8 + .50 * band(n, 60, 260) * np.exp(-t * 9) + .12 * hard * band(n, 400, 2600) * np.exp(-t * 26); return x * np.minimum(t / .006, 1)
def patter(n, a, b, lo, hi, vol, dec):
    for _ in range(n): u = g.rand(); q = np.arange(int(.03 * SR)) / SR; f = g.uniform(lo, hi); put(np.sin(2 * np.pi * f * q) * np.exp(-q * g.uniform(150, 400)) + .5 * band(g.normal(size=len(q)), lo, hi * 1.6) * np.exp(-q * 300), a + (b - a) * u ** dec, vol * g.gamma(1.5, .5), g.uniform(-.6, .6))
for ts, A in W.STEPS:
    if ts < -.2: continue
    ts = max(ts, 0.)
    if ts == 2.: continue
    put(boom(.4 + .3 * A), ts + .005, .50 * min(A, 1.2) * (1.15 if ts < 2 else .8), .15 * math.sin(3 * ts)); patter(int(26 * A), ts + .03, ts + .32, 1800, 6500, .020 * A, 1.2)
    q = np.arange(int(.5 * SR)) / SR; put(band(g.normal(size=len(q)), 500, 1900) * np.exp(-q * 9) * (.5 + .5 * np.sin(2 * np.pi * 15 * q)) * np.minimum(q / .05, 1), ts + .03, .035 * A)      # the water shivers
# the blow: foot, water, drum
put(boom(1.6, 1.8), 1.985, 1.15); put(boom(1., 1.3), 2.0, .5, .2); t = np.arange(int(1.4 * SR)) / SR; n = g.normal(size=(len(t), 2)); put(band(n, 350, 7500) * (np.exp(-t * 11) * np.minimum(t / .008, 1))[:, None], 1.985, .55); put(band(n[::-1], 900, 9000) * (np.exp(-t * 4.2) * np.minimum(t / .12, 1))[:, None], 2.02, .17); patter(320, 2.15, 3.15, 900, 5200, .045, 1.3); patter(60, 2.1, 2.8, 250, 900, .05, 1.)
snd = os.path.join(B, '..', '..', 'assets', 'music', 'tuskers.mp3')
def drum(hard=1.):
    """A great war drum (nagara): skin tones of a kettle, not of a string."""
    t = np.arange(int(2.6 * SR)) / SR; f0 = 58 * (1 + .10 * np.exp(-t * 22)); x = sum(a * np.sin(2 * np.pi * np.cumsum(f0 * m) / SR + p) * np.exp(-t * q) for m, a, q, p in ((1, 1., 2.6, 0), (1.5, .55, 3.4, 1), (1.99, .36, 4.4, 2), (2.44, .22, 6., .5), (2.9, .14, 8., 1.4))); return (x + hard * .55 * band(g.normal(size=len(t)), 120, 1900) * np.exp(-t * 42)) * np.minimum(t / .002, 1)
put(drum(1.), 1.99, .62); [put(drum(.7), a, v, p) for a, v, p in ((3., .30, -.2), (3.5, .20, .2), (4., .36, -.2), (4.5, .22, .2), (4.75, .20, .1), (5., .46, 0), (5.5, .26, 0))]
# bells: the swing of the foot from 1.5 to 2.0 s, the knock at the blow, then the walk
def jingle(a, b, n, vol, pan=0.):
    for _ in range(n): f = g.choice((2350, 2620, 2890, 3240, 3610, 3980)) * g.uniform(.985, 1.015); put(C.bell(g, f, g.uniform(.10, .30), .35), g.uniform(a, b), vol * g.gamma(2., .5), pan + g.uniform(-.2, .2))
jingle(1.50, 1.62, 8, .022, .1); jingle(1.62, 1.95, 16, .016, .1); jingle(1.985, 2.06, 26, .060, .1); jingle(2.06, 2.5, 18, .020, .1); [jingle(a, a + .12, 9, v, p) for a, v, p in ((.5, .006, 0), (1., .010, -.2), (3., .022, -.2), (3.5, .016, .2), (4., .022, .2), (5., .018, -.1))]
put(C.bell(g, 420, 2.4, .2), 3.05, .035); put(C.bell(g, 405, 2.4, .2), 4.05, .03)
# air and the far host; it opens when the eye rises
t = np.arange(len(mix)) / SR; w = C.read(os.path.join(C.SOUNDS, 'wind_1.mp3'), 1., DUR + .1)[:len(mix)]; w = np.pad(w, ((0, len(mix) - len(w)), (0, 0))); mix += C.level(w, -38) ; rise = np.clip((t - 2.3) / 2., 0, 1)[:, None]
for i in range(1500): a = 2.2 + 3.8 * g.rand() ** .8; ph = round(a / .5) * .5 + g.normal() * .06; q = np.arange(int(.09 * SR)) / SR; put(band(g.normal(size=len(q)), 90, 900) * np.exp(-q * 45), ph, .012 * min((a - 2.) / 2.2, 1), g.uniform(-.8, .8))
r = C.read(os.path.join(C.SOUNDS, 'elephant_rumble_1.mp3')); put(r, .55, .35 * .1 / (np.abs(r).max() + 1e-6) * 3, -.1); tr = C.read(os.path.join(C.SOUNDS, 'elephant_trumpet_2.mp3')); put(tr, 3.55, .30 / (np.abs(tr).max() + 1e-6), -.05)
# a little space round it all, then the level
ir = np.exp(-np.arange(int(1.3 * SR)) / SR * 5)[:, None] * g.normal(size=(int(1.3 * SR), 2)); ir[:int(.012 * SR)] = 0; ir = band(ir, 120, 3600); ir /= np.sqrt((ir ** 2).sum(0)); L = len(mix) + len(ir); rv = np.fft.irfft(np.fft.rfft(mix, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(mix)]; mix = mix + .20 * rv; mix = np.tanh(mix * 1.05) ; mix *= np.minimum(1, (DUR - t) / .25)[:, None] ** .7; mix *= .89 / np.abs(mix).max()
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True); print('sound', out, 'loudness', round(20 * math.log10(np.sqrt((mix ** 2).mean())), 1), 'dB')
