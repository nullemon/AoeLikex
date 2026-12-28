"""Sound and film file for openings 5 and 6.

    python opening_sound56.py mist|gate6 <folder of pictures> <film.mp4>

Only sounds of the game that are free of the recordings named in docs/sound-sources.md, or worked out here. Hooves, steps, bells and cloth
fall where the pictures show them. The hinges, the low drum and the breath before the leap are worked out here.
"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
A_ = sys.argv[1:]
from opening_cut import read, db, level, band, add, step, hoof, bell, SR, FPS, ROOT
game = lambda n: read(os.path.join(ROOT, 'assets', 'sound', n + '.mp3')); music = lambda n, a, d: read(os.path.join(ROOT, 'assets', 'music', n + '.mp3'), a, d); T = lambda d: np.arange(int(d * SR)) / SR
def drum(f=52., d=1.6, hard=1.): t = T(d); return np.sin(2 * np.pi * np.cumsum(f + 38 * np.exp(-t * 26)) / SR) * np.exp(-t * 3.6) * np.minimum(t / .003, 1) + hard * .25 * band(np.random.RandomState(1).normal(size=len(t)), 120, 900) * np.exp(-t * 28)
def drone(f, d, g): t = T(d); return sum(a * np.sin(2 * np.pi * f * m * t + g.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * r * t + g.uniform(0, 6))) for m, a, r in ((1, 1, .3), (1.503, .5, .23), (2.003, .45, .41), (3.01, .2, .57), (4.02, .08, .7)))
def beat(n, a, b):
    """The strongest beat of a piece between a and b seconds: there the music is laid under the turn of the picture."""
    x = np.abs(band(music(n, a, b - a).mean(1), 40, 400)); h = 441; e = np.convolve(x, np.ones(1323) / 1323, 'same')[::h]; return a + float(np.argmax(np.maximum(e[6:] - e[:-6], 0)) + 3) * h / SR
def fade(x, a, b): x = x.copy(); n, m = int(a * SR), int(b * SR); w = np.ones(len(x)); w[:n] = np.linspace(0, 1, n); w[len(x) - m:] *= np.linspace(1, 0, m); return x * (w[:, None] if x.ndim > 1 else w)


def mist(n):
    import opening_mist as MI
    C = np.array(MI.CLOCK); dur = n / FPS; s = np.zeros((int(dur * SR), 2)); g = np.random.RandomState(5); film = lambda real: float(np.interp(real, C[:n], np.arange(n) / FPS)); TJ = film(MI.TJ); put = lambda x, t, p=0.: add(s, x, t, p)
    put(level(np.tile(band(g.normal(size=(int(2 * SR), 2)), 150, 900), (4, 1))[:len(s)] * (1 + .5 * np.sin(2 * np.pi * .31 * T(dur))[:, None]), -41), 0); put(level(fade(drone(55., dur, g), .02, .4), -33), 0)
    put(level(drum(44, 1.6), -17), .0); put(level(drum(44, 1.6), -19), 1.); put(level(fade(band(game('horse_snort_1'), 200, 5000), .01, .05), -31), .55, -.2)
    for i, r in enumerate(MI.RIDE):          # every hoof, when it comes down; the clock of the film slows them during the leap
        x0 = MI.TJ + r[0] / MI.V0; Tg = .46 * (1 + .02 * (i % 4)); k0 = int(-x0 / Tg) - 1
        for m in range(-24, 14):
            for q, w in ((0., 1.), (.17, .8), (.30, .9), (.42, .7)):
                real = x0 + (m + q) * Tg + .013 * i
                if not C[0] < real < C[n - 1] or (i == 0 and abs(real - MI.TJ) < .42): continue
                far = max(1., math.hypot((real - x0) * MI.V0, r[1] - MI.EYE_[1]) / 3.); put(level(hoof(g), -21 - 13 * math.log10(far) + (4 if real > MI.TJ else 0) + g.uniform(-2, 2)) * w, film(real), float(np.clip((r[1] - MI.EYE_[1]) / 8, -.6, .6)))
    t = T(1.5); put(level(band(g.normal(size=(len(t), 2)), 90, 700) * (np.sin(np.pi * t / 1.5) ** 3)[:, None], -20), TJ - .75)          # the air the horse pushes before it
    put(level(drum(38, 2.4, 1.6), -9), TJ - .42); put(level(fade(game('horse_neigh_1'), .01, .1), -21), TJ - .95, .15); put(level(drum(46, 1.6, 1.4), -12), TJ + .62)
    hit = TJ + .62; q = beat('battle', 17., 21.); m = fade(music('battle', q - .5, dur - hit + .6), .45, .2); put(level(m, -13), hit - .5)
    return s


def gate6(n):
    dur = n / FPS; s = np.zeros((int(dur * SR), 2)); g = np.random.RandomState(6); put = lambda x, t, p=0.: add(s, x, t, p); t = T(3.); f = 41 + 13 * np.interp(t, [0, 1.2, 3.], [0, 1, .3]) + 3 * band(g.normal(size=len(t)), 1, 7) * 8; saw = np.cumsum(f) / SR; stick = (saw % 1 < .12) * g.uniform(.5, 1, len(t)); groan = band(stick, 110, 1500) * np.interp(t, [0, .08, 1.6, 2.7, 3.], [0, 1, .8, .5, 0]); put(level(groan, -22), 0., -.35); put(level(np.roll(groan, 900) * (1 + .4 * np.sin(9 * t)), -23), .07, .35)
    put(level(drum(40, 2., 2.), -10), 0.); put(level(fade(game('creak_1'), .01, .2), -23), .35, .3); put(level(fade(game('creak_2'), .01, .2), -24), 1.3, -.3); put(level(drum(48, 1.3, 2.2), -14), 2.60, .3); put(level(drum(44, 1.3, 2.2), -15), 2.66, -.3)
    up = lambda a, b: np.interp(T(dur), [0, a, b, dur], [.10, .15, 1, 1])[:, None]; L = len(s); long = lambda x: np.tile(x, (L // len(x) + 1, 1))[:L]; put(level(long(game('village_1')), -27) * up(.8, 3.), 0); voices = sum(band(g.normal(size=(L, 2)), a, b) * np.maximum(0, band(g.normal(size=(L, 1)), .7, 5)) for a, b in ((220, 420), (380, 800), (900, 1700))); put(level(voices, -35) * up(1., 3.), 0)
    put(level(game('elephant_trumpet_2'), -24), 3.1, .2); put(level(game('elephant_rumble_1'), -23), 1.9, .1)
    for k in range(int(dur)): put(level(bell(g, 392., 1.4, .2), -31), 1.6 + k * .95, .15); put(level(step(g), -25), 1.5 + k * 1., .1)
    for q, a, b, p in (('dove_1', 4.2, -33, -.5), ('parakeet_1', 4.9, -31, .4), ('hammer_1', 2.4, -33, .5), ('hammer_2', 3.4, -34, .5), ('cow_1', 5.2, -35, -.4)): put(level(game(q), b), a, p)
    hit = 3.35; q = beat('ages', 39., 44.); m = fade(music('ages', q - hit + .3, dur - .3), 1., .25); put(level(m, -13.5) * np.interp(T(len(m) / SR + 1)[:len(m)], [0, 2., hit - .3, dur], [.12, .3, 1, 1])[:, None], .3); return s


if __name__ == '__main__':
    what, src, out = A_; L = sorted(f for f in os.listdir(src) if f.endswith('.png') and len(f) == 8); n = len(L)
    if L != ['%04d.png' % k for k in range(n)]: sys.exit('pictures missing')
    s = dict(mist=mist, gate6=gate6)[what](n); s = s * .9 / np.abs(s).max() if np.abs(s).max() > .9 else s; loud = 20 * math.log10(math.sqrt(float((s ** 2).mean()))); s = np.tanh(s * db(-17.5 - loud) * 1.) * .95; s[:220] *= np.linspace(0, 1, 220)[:, None]; k = int(.25 * SR); s[-k:] *= np.linspace(1, 0, k)[:, None]
    w = out + '.f32'; s.astype(np.float32).tofile(w); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(src, '%04d.png'), '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-vf', 'scale=1280:720:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], check=True); os.remove(w); print(out, n / FPS, 's', os.path.getsize(out) // 1000, 'kB, loud', round(loud, 1))
