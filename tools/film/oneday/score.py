"""The whole sound of the film "One Day": one piece of music played by the instruments of tools/music/compose.py, and the sounds of the land from assets/sound.
    python3 tools/film/oneday/score.py out.wav [--tall]      (numpy, ffmpeg; about half a minute)
Written to the times of cut.json. No voices, no thunder. The music is one arc: single strings in the dark; the flute at the sun; everybody at noon; thin when the clouds come; only drops and a few strings in
the rain; a string for every window that lights up; at the end the five notes of the signature (tools/music/signature.py), softly, the last one as the name stands there."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import compose as C
SR = C.SR = 44100; SA = C.SA; TALL = '--tall' in sys.argv; out = [a for a in sys.argv[1:] if a[0] != '-'][0]
cut = json.load(open(os.path.join(HERE, 'cut_tall.json' if TALL else 'cut.json'))); X = cut['cross']; T, t = {}, 0.
for n, d, *_ in cut['shots']: T[n] = t; t += d - X
END = t + X; N = int(END * SR); rng = np.random.default_rng(12)
at = lambda n, s=0.: T[n] + s if n in T else None

# ---------------------------------------------------------------- the music. One beat is 0.6 s; places are given in seconds.
B = .6; s = C.Song('dawn', B, int(END / B) + 2, 5, .46); s.drum = .5; _ = None
sec = lambda v: v / B
def harp(text, start, vol, step=.6, pan=-.22, dur=3.6): s.harp(text, sec(start), vol, pan, dur=dur, step=step / B)
def drone(a, b, every, vol):
    k = 0
    while a < b: s.put(s.pluck(SA / 2, 5, .75), sec(a), vol, -.1); s.put(s.pluck(SA * (.75 if k % 2 == 0 else 1), 4, .7), sec(a + every / 2), vol * .62, .15); a += every; k += 1
if not TALL:
    w = at('s02', 2.4)                                   # the sun
    drone(.5, w, 4.8, .30); harp('0 . . 2 . . 3 . . . 5', 1.6, .26); harp('3 . 2', 7.4, .20)
    drone(w, at('s09', 1), 2.4, .30)
    s.sing([(3, 1), (4, .5), (5, 3, 'sway'), (4, .5), (3, 1), (2, 2.5, 'meend'), (_, 1)], sec(w - .3), .34, .2)      # it rises over the water
    v = at('s03', .1); harp('0 2 3 5 3 2 3 . 0 2 3 5 7 5 3 .', v, .25, .3); harp('0 2 3 5 3 2 3 . 1 2 4 5 4 2 1 .', v + 4.8, .27, .3)
    s.beats('D..tN...G.t.N..t', sec(v + 2.4), sec(at('s06')), .30, .35)
    s.sing([(5, 1.5, 'kan'), (4, .5), (3, 2, 'sway'), (2, 1), (3, 1), (1, 2, 'shake'), (_, 1), (2, .5), (3, .5), (5, 2, 'sway'), (3, 1, 'meend')], sec(v + 2), .34, .22)
    harp('0 2 3 5 3 2 3 5 7 5', at('s04', 2.2), .28, .36); s.sing([(3, 1), (4, .5), (5, 2.5, 'sway')], sec(at('s04', 3.6)), .28, .2)
    m = at('s06', .1)                                    # noon: the tune of the game, all together
    s.sing(C.TUNE, sec(m), .42, .2); s.follow(C.TUNE, sec(m), .36); s.beats('X.tDN.tt G.tTN.TT', sec(m), sec(m + 7.2), .50); s.beats('D...N...G...N...', sec(m + 7.2), sec(at('s09')), .34)
    for k in range(6): s.put(s.tala(k % 2 == 0), sec(m + 1.2 * k), .42, .4)
    e = at('s07', .3)                                    # the elephants: broad and low
    for k in range(5): s.put(s.war(1.15), sec(e + 1.2 * k), .17 if k % 2 == 0 else .11, 0, 1.2)
    harp('0 . 3 . 5 . 3 . 2 . 0 . -2 . 0', e, .27, .3, dur=4); s.sing([(2, 2, 'sway'), (1, 1), (0, 3, 'meend'), (_, 1)], sec(e + 2.8), .30, .2)
    c = at('s09', .5)                                    # clouds: one long breath
    s.put(s.horn(SA * 1.5, 5.2, .28, 2.6), sec(c), .11, -.5, 2.4); s.sing([(5, 2, 'sway'), (4, 1), (3, 3, 'meend'), (_, 1)], sec(c + .4), .26, .15); harp('0', c, .28, dur=5); harp('-2', c + 2.6, .24, dur=5)
    harp('0 . . 2', at('s09', 4.5), .24, .6, dur=5); harp('-2 . . 0', at('s09', 5.9), .22, .6, dur=5)
    r = at('s10', 1.4); harp('5 . . 3 . . . 2 . 5', r, .20, .45, dur=4); harp('0 . . . . 3 . . . . 2 . . . . 0', at('s11', .8), .24, .45, dur=5); s.sing([(3, 2, 'sway'), (2, 1), (1, 1, 'shake'), (0, 3, 'meend')], sec(at('s11', 1.6)), .24, .1)
    d = at('s12', .2); drone(d, at('s13', 1), 3.6, .30)   # dusk: a string for every window
    for k, q in enumerate((3, 5, 2, 7, 3, 8, 5, 10, 7, 12)): s.put(s.pluck(s.hz(q), 4, .9), sec(d + .9 + k * .56), .26, (-1) ** k * .4, 1.4)
    s.sing([(5, 1, 'kan'), (4, .5), (3, 1.5, 'sway'), (2, 1), (1, 1, 'shake'), (2, 1), (0, 4, 'meend')], sec(d + 1.6), .32, .2); harp('0 . 3 . 5', at('s13', .3), .24, dur=5)
if TALL: PART = 'music'; exec(open(os.path.join(HERE, 'score_tall.py')).read())
LAST = END - 4.0                                          # the name stands there with this note
call = [(SA, 1.5), (SA * 1.5, .5), (SA * 2.5, 1.), (SA * 32 / 15, .5), (SA * 2, 4.)]; q = LAST - 3.5 * .78
for k, (f, b) in enumerate(call):
    s.put(s.pluck(f, 5.5, .95), sec(q), (.20, .16, .20, .16, .24)[k], -.12, 1.5); s.put(s.pluck(f / 2, 5, .8), sec(q), .10, .2, 1.3)
    if k == 4: s.put(s.pluck(SA / 2, 6, .8), sec(q), .17, 0, 1.4); s.put(s.pluck(SA * 3, 5, .8), sec(q + .05), .06, .35, 1.6); s.put(s.tala(), sec(q), .14, .3, 1.6)
    q += b * .78
# the same call breathed by the flute, one line, a little behind the string
class Raw(C.Song):
    def hz(z, d, base=SA): return base * {0: 1, 4: 1.5, 9: 2.5, 8: 32 / 15, 7: 2., 10: 8 / 3}[d]
raw = Raw('dawn', .78, 10, 3, .4); fl = raw.flute([(0, 1.5), (4, .5), (9, 1., 'kan'), (8, .5), (7, 3.6, 'meend')], 1); s.put(fl, sec(LAST - 3.5 * .78 + .04), .15, .12, 1.5, 0)
music = s.finish()[:, :N]; music = np.pad(music, ((0, 0), (0, N - music.shape[1])))

# ---------------------------------------------------------------- the land
cache = {}
def load(name):
    if name not in cache:
        p = os.path.join(ROOT, 'assets', 'sound', name + '.mp3'); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.astype(float); cache[name] = x / (np.sqrt((x[:, np.abs(x).max(0) > .02 * np.abs(x).max()] ** 2).mean()) + 1e-9)
    return cache[name]
land = np.zeros((2, N)); db = lambda v: 10 ** (v / 20)
def bed(name, level, points):
    """A sound that lies under the picture. points: (second, 0..1); level: dB. The loop is joined over a second and a half."""
    x = load(name); k = int(1.5 * SR); y = x.copy(); u = np.linspace(0, np.pi / 2, k); y[:, :k] = x[:, :k] * np.sin(u) + x[:, -k:] * np.cos(u); y = y[:, :-k]; y = np.tile(y, int(np.ceil(N / y.shape[1])) + 1)[:, 9000:9000 + N]
    g = np.interp(np.arange(N) / SR, [p for p, _ in points], [v for _, v in points]); land[:] += y * g ** 1.3 * db(level)
def low(x, f): h = np.fft.rfft(x); q = np.fft.rfftfreq(x.shape[-1], 1 / SR); return np.fft.irfft(h / (1 + (q / f) ** 4) ** .5, x.shape[-1])
def hit(x, t, level, pan=0., far=0):
    if t is None or t < 0: return
    x = np.atleast_2d(x); x = np.vstack([x, x]) if x.shape[0] == 1 else x.copy()
    if far: x = low(x, far)
    k = min(300, x.shape[1] // 4); x = x.copy(); x[:, :60] *= np.linspace(0, 1, 60); x[:, -k:] *= np.linspace(1, 0, k); i = int(t * SR); m = min(x.shape[1], N - i)
    if m > 0: a = (pan + 1) * np.pi / 4; land[0, i:i + m] += x[0, :m] * np.cos(a) * 1.41 * db(level); land[1, i:i + m] += x[1, :m] * np.sin(a) * 1.41 * db(level)
def call_(name, t, level, pan=0., far=0): hit(load(name), t, level, pan, far)
def bell(f=1180, dur=1.1):      # the little bronze bell at a cow's neck
    n = int(dur * SR); u = np.arange(n) / SR; x = sum(g * np.sin(2 * np.pi * f * r * u + r) * np.exp(-u / q) for r, g, q in ((1, 1, .30), (1.51, .55, .22), (2.07, .4, .15), (2.74, .22, .09), (.5, .3, .25))); return x * (1 - np.exp(-u * 2500)) * .5
def oar():                       # a blade goes in and draws: a short breath of noise that swells and falls, no bubbles
    n = int(.62 * SR); u = np.arange(n) / SR; z = low(rng.normal(0, 1, n), 900) - low(rng.normal(0, 1, n), 120) * .3; return z / z.std() * np.clip(u / .09, 0, 1) * np.exp(-np.clip(u - .09, 0, 9) * 7.5) * .8
def plink(f):                    # one drop on still water
    n = int(.16 * SR); u = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.clip(u / .05, 0, 1))) / SR) * np.exp(-u * 42) * (1 - np.exp(-u * 900))
def wings():
    n = int(.13 * SR); u = np.arange(n) / SR; z = low(rng.normal(0, 1, n), 1500); return z / z.std() * np.sin(np.pi * u / u[-1]) ** 2 * .7
def fine(level, points):         # the fine bright part of the rain, which the game's own takes leave out: thousands of tiny ticks on leaves and earth
    x = np.zeros((2, N)); n = int(260 * END); i = rng.integers(0, N - 400, n); u = np.arange(300)
    for j in i: q = rng.uniform(2400, 7600); x[rng.integers(0, 2), j:j + 300] += rng.lognormal(0, .7) * np.sin(2 * np.pi * q * u / SR) * np.exp(-u / rng.uniform(14, 40))
    for c in range(2): h = np.fft.rfft(rng.normal(0, .10, N)); f = np.fft.rfftfreq(N, 1 / SR); x[c] += np.fft.irfft(h * (f > 1500) * np.clip((f - 1500) / 2500, 0, 1) / (1 + (f / 6500) ** 4), N)
    k = np.interp(np.arange(N) / SR, [p for p, _ in points], [v for _, v in points]); x /= x.std(); w = 1 + .16 * np.interp(np.arange(N) / SR, np.arange(0, END + 1, .7), rng.normal(0, 1, len(np.arange(0, END + 1, .7)))); land[:] += x * k ** 1.3 * w * db(level)
def spray(d):                    # water out of a trunk: a breath of fine noise, high and soft, no bubbles
    n = int(d * SR); u = np.arange(n) / n; z = rng.normal(0, 1, n); z = z - low(z, 1400); z = low(z, 6500); return z / z.std() * np.sin(np.pi * u ** .8) ** 1.3 * (1 + .25 * np.sin(u * d * 41)) * .6
g = lambda n, v=0.: at(n, v)
if not TALL:
    E = END
    bed('crickets_1', -37, [(0, .0), (1.2, 1), (g('s02', .5), .9), (g('s02', 3), .15), (g('s12', 0), .05), (g('s12', 5), .6), (g('s13', 1), 1), (E, 1)])
    bed('river_1', -37, [(0, 0), (1, 1), (g('s02', 5), 1), (g('s03', .6), .12), (g('s07', -.4), .1), (g('s07', .6), 1), (g('s07', 6), 1), (g('s09', .6), .1), (g('s13'), .2), (g('s13', 1.2), .9), (E, .9)])
    bed('night_forest_1', -39, [(0, .5), (g('s02', 2), .2), (g('s02', 4), 0), (g('s12', 6), 0), (g('s13', 2), .9), (E, .9)])
    bed('village_1', -36, [(g('s03'), 0), (g('s03', 1), 1), (g('s04', .3), .8), (g('s04', 2), .25), (g('s06'), .4), (g('s06', 7), 0), (g('s12'), 0), (g('s12', 1.5), .5), (g('s12', 7), .15), (g('s13', 1), 0)])
    bed('market_1', -29, [(g('s06', -.5), 0), (g('s06', .9), 1), (g('s06', 5.8), 1), (g('s07', .8), 0)])
    bed('wind_1', -33, [(g('s04'), .2), (g('s07'), .25), (g('s09'), .3), (g('s09', 3.5), 1), (g('s10', 1), .8), (g('s10', 3.5), .2), (g('s11'), 0)])
    bed('rain_hush_1', -30, [(g('s10', .9), 0), (g('s10', 4.4), .55), (g('s11', .7), 1), (g('s11', 5.2), 1), (g('s12', .9), .22), (g('s12', 3), 0)])
    bed('rain_patter_1', -25, [(g('s10', 1.4), 0), (g('s10', 4.2), .7), (g('s11', .7), .8), (g('s11', 5.6), .75), (g('s12', .8), 0)])
    bed('rain_drops_1', -26, [(g('s11', -.4), 0), (g('s11', .7), 1), (g('s11', 6), 1), (g('s12', 1), .8), (g('s12', 7), .3), (g('s13', 1), 0)])      # the thatch drips on when it is over
    fine(-39, [(g('s10', .8), 0), (g('s10', 4.4), .6), (g('s11', .6), 1), (g('s11', 5.6), .9), (g('s12', 1.1), 0)])
    for k in range(6): hit(oar(), .7 + 1.16 * k, -29 - .5 * k, -.3 + .07 * k, 2600)
    for k in range(20): hit(wings(), 3.35 + k * .1, -31 - k * .45, .1 + k * .03)
    call_('koel_1', 2.4, -31, .5, 3500); call_('cock_1', 5.3, -33, .55, 3200); call_('koel_2', g('s02', .7), -29, -.5); call_('bulbul_1', g('s02', 2.2), -28, .6); call_('dove_1', g('s02', 4.6), -30, .5)
    hit(oar(), g('s02', 3.6), -25, 0)                      # the net comes down
    for k in range(26): hit(wings(), g('s02', 3.4) + k * .105 + rng.uniform(0, .05), -31 - k * .38, .45 - k * .035)
    call_('cock_2', g('s03', .5), -27, -.45); call_('hen_1', g('s03', 2.6), -31, -.2); call_('goat_1', g('s03', 4.2), -32, -.7); call_('creak_1', g('s03', 1.1), -31, 0); call_('bulbul_1', g('s03', 3.4), -31, .5)
    for k, v in enumerate((1.7, 2.05, 4.5, 4.8)): hit(bell(1180 if k % 2 else 1050), g('s03', v), -33, .25)
    for k, v in enumerate((.6, 1.7, 2.8, 3.9)): call_('hoe_%d' % (k % 3 + 1), g('s04', v), -29, .3)
    for k, v in enumerate((.9, 1.35, 2.7, 3.2, 4.3)): hit(bell(980 if k % 2 else 1130), g('s04', v), -31, .5)
    call_('cow_1', g('s04', 2.2), -31, .5, 3500); call_('crow_1', g('s04', 3.6), -34, -.6, 3500)
    for k in range(9): v = g('s03', .4) + 1.1 * k; v < g('s04', 3.2) and call_('new/chop_%d' % (k % 6 + 1), v, -27 - max(0, k - 4), .45, 5000)
    call_('coins_1', g('s06', 1.9), -29, .1); call_('coins_2', g('s06', 4.4), -30, -.3); call_('parakeet_2', g('s06', 3.4), -30, .4); [hit(bell(1240), g('s06', v), -32, -.5) for v in (2.6, 2.95, 5.4)]; call_('creak_2', g('s06', 3.7), -32, -.5)
    call_('elephant_rumble_1', g('s07', .5), -25, -.1); call_('elephant_rumble_2', g('s07', 4.6), -28, -.2)
    for k in range(13): call_('new/tread_%d' % (k % 5 + 1), g('s07', .25 + .5 * k), -31, -.15 + .02 * k); k < 9 and hit(oar(), g('s07', .3 + .5 * k), -33, -.15 + .02 * k)
    hit(spray(1.8), g('s07', 1.5), -28, -.35); hit(spray(1.8), g('s07', 4.7), -29, -.35)
    for k, v in enumerate((.8, 1.8, 2.8, 3.8, 4.8, 5.8, 6.8)): hit(bell(760, 1.4), g('s07', v), -30, 0)
    call_('peacock_1', g('s09', .8), -27, .1); call_('peacock_2', g('s09', 3.9), -31, -.5, 3000)
    for k, v in enumerate(np.cumsum(1.25 * .86 ** np.arange(16)) - .55): hit(plink(rng.uniform(900, 1900)), g('s10', .35 + v), -27 - (k % 3) * 2, rng.uniform(-.5, .5))
    for v, a in ((g('s11', 5.2), -33), (g('s12', 1.2), -29), (g('s12', 2.0), -31), (g('s12', 3.7), -30), (g('s13', 1.1), -29), (g('s13', 2.4), -31), (g('s13', 5.2), -33)): call_('frog_%d' % rng.integers(1, 4), v, a, rng.uniform(-.7, .7))
    for k in range(9): call_('new/march_%d' % (k % 4 + 1), g('s09', .6 + .6 * k), -38, -.3 + .06 * k)
    for v, a in ((1.1, -34), (3.3, -33), (5.9, -32)): call_('frog_%d' % rng.integers(1, 4), g('s11', v), a, rng.uniform(-.6, .6))
    call_('dove_2', g('s12', 2.9), -31, -.4); [hit(bell(1050), g('s12', v), -34, .5) for v in (4.4, 4.75, 6.2)]
    for k in range(4): hit(oar(), g('s13', .5 + 1.2 * k), -31 - 1.5 * k, .4 - .08 * k, 2400)
else: PART = 'land'; exec(open(os.path.join(HERE, 'score_tall.py')).read())

# ---------------------------------------------------------------- together
def rms(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
music *= db(-20 - rms(music)); mix = music + land * db(3.0)
fade = np.ones(N); k = int(.5 * SR); fade[:k] = np.linspace(0, 1, k) ** 1.5; k = int(2.6 * SR); fade[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.6; mix *= fade
def write(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', p], input=x.T.astype(np.float32).tobytes(), check=True)
def lufs(p):
    import re; e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+)', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+)', e)[-1])
def cap(x, top=.82):            # rounds off only the highest peaks
    a = np.abs(x).max(0); w = 441; q = np.lib.stride_tricks.sliding_window_view(np.pad(a, (w // 2, w // 2), mode='edge'), w)[::1].max(1)[:x.shape[1]]; g = np.minimum(1, top / np.maximum(q, 1e-9)); g = np.convolve(np.pad(g, (w // 2, w // 2), mode='edge'), np.hanning(w) / np.hanning(w).sum(), 'valid')[:x.shape[1]]; return x * g
for _ in range(3): write(mix, out); L, P = lufs(out); mix = cap(mix * db(-16 - L))
write(mix, out); print('length %.2f  loudness %.1f LUFS  peak %.1f dB' % (END, *lufs(out)))
if '--stems' in sys.argv: write(music, out.replace('.wav', '_music.wav')); write(land * db(3), out.replace('.wav', '_land.wav'))
