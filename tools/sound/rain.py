"""Rain that one likes to listen to, and thunder that frightens nobody. Called by install.py.

    python3 tools/sound/rain.py <folder with effects/>

Rain is four soft layers of different lengths, so that together they never come round in the same way: rain_hush (the far, even rushing), rain_patter (fine drops on leaves and earth, melted together),
rain_drops (the gurgling of drops from the thatch into puddles, in the five notes S R G P D of the game's music), rain_gust (wind that goes through it).
Tried and thrown out: clear single drops with a note of their own (1500 to 6000 Hz). They sounded like glass and metal.
hush and patter hold the recordings 387225 and 431603, everything else is calculated. All is worked out on a ring (filters by Fourier transform), so the end joins the beginning by itself.
thunder: far, rolling (four); thunder_near: two, closer, without the crack. From 394071, 414064 and 424136, with a calculated roll.
"""
import os, subprocess, sys
import numpy as np

SR, SA = 44100, 146.83
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sound')
rng = np.random.default_rng(1576)


def read(path):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(float)


def band(x, lo, hi, a=2, b=2):  # soft slopes: a and b are how steep below lo and above hi (6 dB an octave each)
    f = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** (2 * b)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * a)))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def around(x, n, turns):  # a round of sound drawn out to n samples, turns times
    at = np.arange(n) * (turns * len(x) / n); i = np.floor(at).astype(int); u = at - i
    return x[i % len(x)] * (1 - u) + x[(i + 1) % len(x)] * u


def even(x):  # single knocks in a recording would give the round away: whatever stands out of the rushing is pressed down into it
    k = np.zeros(len(x)); k[:1323] = 1 / 1323; e = np.sqrt(np.maximum(0, np.fft.irfft(np.fft.rfft(x * x) * np.fft.rfft(k), len(x)))); e = np.roll(e, -661); return x / np.maximum(1, e / (1.25 * np.median(e)))


def swell(n, depth, waves):  # slow coming and going, itself a round
    t = np.arange(n) / n * 2 * np.pi; s = sum(np.sin(k * t + rng.uniform(0, 6.28)) / k ** 0.5 for k in waves); return 1 + depth * s / np.abs(s).max()


def put(d, at, s): d[(at + np.arange(len(s))) % len(d)] += s
def unit(x): return x / np.sqrt((x ** 2).mean())


def lighter(x):  # the owner's wish of 24 December: 3.5 dB less around 270 Hz, 2 dB more air around 3500, both as wide gentle hills
    f = np.maximum(20, np.fft.rfftfreq(len(x), 1 / SR)); hill = lambda at, wide: np.exp(-0.5 * (np.log2(f / at) / wide) ** 2)
    return np.fft.irfft(np.fft.rfft(x) * 10 ** ((-3.5 * hill(270, 1.1) + 2 * hill(3500, 0.8)) / 20), len(x))


def hush(rain, secs=43):
    n = secs * SR; x = unit(even(band(around(rain[0], n, 2), 160, 1300))) + 0.8 * unit(even(band(around(rain[1], n, 3), 160, 1100))) + 0.7 * unit(band(rng.standard_normal(n), 140, 520, 2, 1.5))
    return band(x, 130, 2200) * swell(n, 0.16, (2, 3, 5, 7))


def patter(rain, secs=31):
    n = secs * SR; d = np.zeros(n)
    for _ in range(secs * 260):  # a drop on a leaf or on soft earth: a tiny dull tap; so many that none is heard alone
        m = int(SR * rng.uniform(0.003, 0.011)); t = np.arange(m * 3) / SR; f = rng.uniform(500, 2100); put(d, rng.integers(n), np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * SR / m * 1.8) * np.minimum(1, t / 0.0009) * min(0.75, rng.lognormal(-1.2, 0.6)))
    x = unit(band(d, 350, 2600)) + 0.75 * unit(even(band(around(rain[1], n, 1), 400, 2400))); return band(x, 300, 3000) * swell(n, 0.12, (1, 3, 4))


def drops(secs=37):
    n = secs * SR; d = np.zeros(n); five = np.array([1, 9 / 8, 5 / 4, 3 / 2, 5 / 3]); eaves = [(rng.uniform(0.9, 1.7), rng.uniform(0, 1.5), rng.choice(five) * rng.choice([4, 4, 8])) for _ in range(5)]
    def plip(at, f, a):  # a bubble closes under the water: its note climbs a little as it dies
        m = int(SR * rng.uniform(0.07, 0.13)); t = np.arange(m) / SR; p = 2 * np.pi * np.cumsum(f * (1 + 0.10 * t / t[-1])) / SR; put(d, at, a * np.sin(p) * np.exp(-5.5 * t / t[-1]) * np.minimum(1, t / 0.004) * np.minimum(1, (t[-1] - t) / 0.01))
        k = int(SR * 0.012); put(d, max(0, at - k), 0.25 * a * band(rng.standard_normal(k * 4), 500, 1800)[:k] * np.hanning(k))
    for gap, first, note in eaves:  # the same edge of a roof lets its drops fall fairly evenly, and always into the same puddle
        t = first
        while t < secs - 0.15: plip(int(t * SR), SA * note * rng.uniform(0.995, 1.005), rng.uniform(0.25, 1) * 0.5); t += gap * rng.uniform(0.75, 1.3)
    for _ in range(secs * 3):  # on thatch and wood
        m = int(SR * 0.05); t = np.arange(m) / SR; f = rng.uniform(190, 420); put(d, rng.integers(n), rng.uniform(0.1, 0.45) * np.sin(2 * np.pi * f * t) * np.exp(-t * 95) * np.minimum(1, t / 0.003))
    out = band(d, 150, 2400); room = band(rng.standard_normal(n), 200, 1500) * np.exp(-np.arange(n) / SR * 9)  # a little of the yard around it
    return out + 0.05 * np.fft.irfft(np.fft.rfft(out) * np.fft.rfft(room), n)


def gust(secs=29):
    n = secs * SR; x = rng.standard_normal(n); s = np.clip(swell(n, 1, (2, 3, 5)) - 0.35, 0, None) ** 1.5
    return unit(band(x, 130, 420, 2, 2)) * s + 0.35 * unit(band(x, 350, 1100, 2, 2)) * s ** 1.6


def roll(secs, surges, top):  # thunder that is far: the same noise comes from many places of a long flash
    n = int(secs * SR); t = np.arange(n) / SR; e = np.zeros(n)
    for _ in range(surges):
        a = secs * 0.62 * rng.uniform(0, 1) ** 1.3; r = rng.uniform(0.15, 0.5); f = rng.uniform(0.7, 1.9); u = t - a
        e += rng.uniform(0.35, 1) * np.where(u < 0, 0, np.where(u < r, np.sin(np.clip(u / r, 0, 1) * np.pi / 2) ** 2, np.exp(-np.maximum(0, u - r) / f)))
    return unit(band(rng.standard_normal(n), 45, top, 2, 2.5)) * e * np.minimum(1, (secs - t) / 1.6) ** 2 * np.minimum(1, t / 0.3)


def clap(x, secs, rise, top, surges):  # a recorded one, its crack taken off, with a roll behind it
    n = int(secs * SR); d = np.zeros(n); m = min(len(x), n); y = band(np.concatenate([x, np.zeros(SR)]), 45, top, 2, 2.5)[:m]
    k = int(rise * SR); y[:k] *= np.sin(np.arange(k) / k * np.pi / 2) ** 2; q = int(0.8 * SR); y[m - q:] *= np.linspace(1, 0, q)
    soft = np.convolve(np.abs(y), np.ones(4000) / 4000, 'same'); y /= np.sqrt(1 + (soft / (np.percentile(soft, 80) + 1e-9)) ** 1.2); d[:m] = y / np.abs(y).max()
    r = roll(secs, surges, top * 0.8); return d + 0.45 * r / np.abs(r).max() * np.minimum(1, np.arange(n) / SR / 0.6)


def save(name, x, k=1, peak=0.5, rate='64k'):  # cutoff: thunder and gurgling have nothing up there, and without it the encoder leaves faint stripes of noise there
    if peak: x = x / np.abs(x).max() * peak
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', rate, *(['-cutoff', '3000'] if 'thunder' in name else ['-cutoff', '5000'] if name == 'rain_drops' else []), '-map_metadata', '-1', f'{OUT}/{name}_{k}.mp3'], input=x.astype('<f4').tobytes(), check=True)


def make(src):
    rain = [read(f'{src}/effects/rain_{k}.mp3') for k in (1, 3)]; th = [read(f'{src}/effects/thunder_{k}.mp3') for k in (1, 2, 3)]
    for name, make_it in (('rain_hush', lambda: hush(rain)), ('rain_patter', lambda: patter(rain)), ('rain_drops', drops), ('rain_gust', gust)):  # keep this order: the owner likes these very sounds, and each takes its chances from the same row
        x = make_it(); x *= 0.5 / np.abs(x).max(); save(name, x if name == 'rain_drops' else lighter(x), peak=None)
    for k, x in enumerate([clap(th[0], 9, 0.5, 260, 4), clap(th[2], 8, 0.4, 300, 5), roll(10, 7, 230), roll(8, 5, 280)]): save('thunder', x, k + 1, 0.6)
    for k, x in enumerate([clap(th[1], 8, 0.16, 520, 4), clap(th[0], 9, 0.4, 600, 5)]): save('thunder_near', x, k + 1, 0.6)



if __name__ == '__main__': make(sys.argv[1])
