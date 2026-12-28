"""Joins the pictures of the two test openings with their sound: BL=<tools/blender> python opening_join.py stone|arrow <folder of pictures> <film.mp4>
Sounds: assets/sound (only shoot, creak, arrowwall, collapse, elephant_rumble, elephant_trumpet, wind: none of the twelve doubtful recordings), music: assets/music (tuskers, battle); iron, hooves, the string,
the blow on the shield and the deep tones are worked out here. Bright places of the picture get a soft glow, as in a lens."""
import sys, os, math, subprocess, tempfile, wave
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
sys.path.insert(0, os.environ.get('BL', '.'))
import opening_cut as CU
from opening_cut import SR, FPS, read, level, band, add, step, hoof
snd = lambda n: read(os.path.join(CU.SOUNDS, n)); mus = lambda n, a, d: read(os.path.join(os.path.dirname(CU.MUSIC), n + '.mp3'), a, d); g = np.random.RandomState(7); T = lambda d: np.arange(int(d * SR)) / SR; noise = lambda n: g.normal(size=n)


def onset(name, lo, hi):
    """The moment between lo and hi at which the music gets louder most suddenly: a beat to cut on."""
    x = mus(name, lo, hi - lo).mean(1); h = int(.02 * SR); e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-5; d = np.array([e[k:k + 4].mean() / (e[max(k - 6, 0):k].mean() + .02) * e[k:k + 25].mean() for k in range(6, len(e) - 25)]); return lo + (int(d.argmax()) + 6) * .02
def iron(big=1., f=2350.):
    """Hammer on chisel on stone: the ring of a short iron bar, the crack of the stone, grit that falls."""
    t = T(.9); x = sum(a * np.sin(2 * np.pi * f * m * t + g.uniform(0, 6)) * np.exp(-t * q) for m, a, q in ((1, .5, 16), (1.47, .35, 22), (2.09, .30, 30), (2.93, .2, 44))); x += 1.3 * band(noise(len(t)), 900, 6500) * np.exp(-t * 75) + 1.1 * np.sin(2 * np.pi * (70 + 90 * np.exp(-t * 60)) * t) * np.exp(-t * 26); gr = band(noise(len(t)) * (g.rand(len(t)) > .985), 1800, 9000); return big * (x + 2.4 * gr * np.exp(-(t - .16) ** 2 / .02))
def boom(f=44., d=1.6, q=3.2): t = T(d); return np.sin(2 * np.pi * np.cumsum(f + 55 * np.exp(-t * 26)) / SR) * np.exp(-t * q) * np.minimum(t / .004, 1) + .25 * band(noise(len(t)), 40, 260) * np.exp(-t * 9)
def swell(d, f0=52., rise=2.): t = T(d); u = t / d; x = sum(a * np.sin(2 * np.pi * f0 * m * t * (1 + .002 * math.sin(m))) for m, a in ((1, 1.), (1.5, .55), (2.003, .45), (3.01, .2))); return x * u ** rise + .35 * band(noise(len(t)), 150, 900) * u ** (rise + 1)


def stone(n):
    s = np.zeros((int(n / FPS * SR), 2)); f = lambda k: k / FPS
    for k, (b, v) in enumerate(((2, 1.), (15, .95), (27, 1.), (37, 1.05), (45, 1.15))): add(s, level(iron(v, 2350 + 130 * k), -15 + .6 * k), f(b), (-.1, .05, -.2, .2, .1)[k]); add(s, level(boom(48, .7, 7), -21 + k), f(b))
    add(s, level(swell(1.9), -21), f(3)); gr = band(noise(int(2.6 * SR)) * (g.rand(int(2.6 * SR)) > .99), 1500, 8000); add(s, level(gr, -33), f(50))      # grains run down
    add(s, level(boom(38, 2.2, 1.9), -15), f(50)); add(s, level(snd('elephant_rumble_1.mp3')[:int(2.4 * SR)], -20), f(76), .1); add(s, level(iron(.7, 1500), -25), f(88)); add(s, level(swell(1.15, 58, 2.4), -16), f(105) - 1.15)
    for k in (89, 91, 95, 99): add(s, level(snd('arrowwall_%d.mp3' % (1 + k % 3))[:int(.35 * SR)], -27), f(k), .2)
    add(s, level(snd('collapse_1.mp3')[:int(1.6 * SR)], -16.5), f(107)); add(s, level(snd('collapse_2.mp3')[:int(1.9 * SR)], -15.5), f(131)); add(s, level(boom(40, 1.8, 2.6), -12), f(107)); add(s, level(boom(36, 2., 2.2), -11), f(133)); add(s, level(snd('elephant_trumpet_1.mp3')[:int(1.9 * SR)], -15), f(119), -.1)
    for k in (139, 151, 163): add(s, level(step(g, 1.2), -13), f(k), .1)
    a = onset('tuskers', 8, 60); d = n / FPS - f(133); add(s, level(mus('tuskers', a, d), -15.5), f(133)); print('music tuskers from %.2f s' % a); return s


def arrow(n):
    s = np.zeros((int(n / FPS * SR), 2)); f = lambda k: k / FPS; c = snd('creak_1.mp3'); d = snd('creak_2.mp3'); add(s, level(band(c, 220, 4200)[:int(1.1 * SR)], -17), 0, .1); add(s, level(band(d, 260, 4200)[:int(.7 * SR)], -18), f(13), -.1); add(s, level(swell(1.1, 49, 2.), -19), .05)
    t = T(1.15); x = np.sin(2 * np.pi * np.cumsum(118 + 90 * (t / 1.15)) / SR) * (t / 1.15) ** 1.5 * (1 + .5 * np.sign(np.sin(2 * np.pi * 31 * t))); add(s, level(x, -32), 0)      # the string under load
    add(s, level(snd('shoot_1.mp3'), -12), f(28)); t = T(.5); add(s, level(np.sin(2 * np.pi * 96 * t) * np.exp(-t * 9) + .5 * np.sin(2 * np.pi * 193 * t) * np.exp(-t * 14), -18), f(28)); add(s, level(boom(46, 1., 5), -14), f(28))
    L = f(122) - f(28); t = T(L); w = band(noise(len(t)), 500, 3400) * (.55 + .45 * np.sin(2 * np.pi * (6.9 * t))) * np.interp(t / L, (0, .06, .75, 1), (0, 1, .8, 1.25)); w2 = band(noise(len(t)), 90, 500); add(s, level(w, -20), f(28), -.15); add(s, level(w2, -23), f(28), .15)
    for x0, p in ((62, .4), (86, -.4), (100, .45)):      # the cars that we overtake: hooves of two horses, wheels
        for k in range(26): u = f(x0) - .9 + k * .072 + g.normal() * .008; add(s, level(hoof(g), -21 - 14 * min(1, abs(u - f(x0)) / .9)), u, p)
        t = T(1.6); add(s, level(band(noise(len(t)), 60, 420) * np.exp(-((t - .8) / .3) ** 2) * (1 + .6 * np.sign(np.sin(2 * np.pi * 13 * t))), -22), f(x0) - .8, p)
    for k, x0 in enumerate((48, 72, 94)): add(s, level(snd('elephant_rumble_%d.mp3' % (1 + k % 3))[:int(.9 * SR)], -21), f(x0) - .3, (.4, -.4, .4)[k])
    for k in range(9): add(s, level(step(g, 1.), -20), f(34) + k * .40, .3 * (-1) ** k)      # the tread of many feet
    a = onset('battle', 6, 45); m = mus('battle', a, L); m *= np.interp(np.arange(len(m)) / len(m), (0, .8, 1), (.75, .9, 1.1))[:, None]; add(s, level(m, -15), f(29)); print('music battle from %.2f s' % a); add(s, level(swell(1.0, 62, 3.), -16), f(122) - 1.)
    s[int(f(122) * SR):] *= 0      # everything stops with the blow
    t = T(.9); th = np.sin(2 * np.pi * np.cumsum(58 + 120 * np.exp(-t * 40)) / SR) * np.exp(-t * 7) + .8 * band(noise(len(t)), 200, 2600) * np.exp(-t * 60) + .30 * np.sin(2 * np.pi * 37 * t) * np.exp(-t * 11) * (1 + np.sin(2 * np.pi * 41 * t)) + .22 * np.sin(2 * np.pi * 212 * t) * np.exp(-t * 16); add(s, level(th, -10.5), f(122)); add(s, level(snd('arrowwall_1.mp3')[:int(.12 * SR)], -21), f(122)); return s


def finish(s):
    """A small room behind everything, a soft ceiling, short fades."""
    n = int(.9 * SR); ir = noise(n)[:, None] * np.ones((1, 2)); ir[:, 1] = noise(n); ir = band(ir, 180, 3800) * np.exp(-np.arange(n) / SR * 6.5)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); m = len(s) + n; wet = np.fft.irfft(np.fft.rfft(s, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(s)]; x = s + .16 * wet; x = np.tanh(x * 1.25) / 1.25; x *= .89 / max(np.abs(x).max(), 1e-6) if np.abs(x).max() > .89 else 1; e = int(.12 * SR); x[-e:] *= np.linspace(1, 0, e)[:, None]; return x * .60      # about -14 LUFS, no peak over -2 dB


def main(what, src, out):
    from PIL import Image
    from scipy.ndimage import gaussian_filter as gf
    n, last = dict(stone=(168, 167), arrow=(144, 124))[what]; x = finish(dict(stone=stone, arrow=arrow)[what](n)); wav = os.path.join(tempfile.mkdtemp(), 's.wav'); w = wave.open(wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); r = np.sqrt((x ** 2).mean()); print('sound %.2f s, rms %.1f dB, peak %.2f' % (len(x) / SR, 20 * math.log10(r), np.abs(x).max()), 'per half second dB:', [round(20 * math.log10(np.sqrt((x[i:i + SR // 2] ** 2).mean()) + 1e-6)) for i in range(0, len(x), SR // 2)])
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE); gr = np.random.RandomState(1)
    for k in range(n):
        if k > last: a = np.zeros((720, 1280, 3), np.float32)
        else:
            a = np.asarray(Image.open(os.path.join(src, '%04d.png' % k)).convert('RGB').resize((1280, 720), Image.LANCZOS), np.float32) / 255; b = np.clip(a - .62, 0, 1) ** 1.2; amt = .55 if what == 'arrow' else .25; a = 1 - (1 - a) * (1 - np.clip(amt * (gf(b, (9, 9, 0)) + gf(b, (38, 38, 0))), 0, .9)); a = np.clip(a + gr.normal(size=(720, 1280, 1)) * .008, 0, 1)
            if what == 'arrow' and k > 122: a = a * (.45 if k == 123 else .12)
        p.stdin.write((a * 255 + .5).astype(np.uint8).tobytes())
    p.stdin.close(); sys.exit(p.wait())


if __name__ == '__main__': main(*sys.argv[1:4])
