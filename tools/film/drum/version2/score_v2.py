"""The sound of version 2 of "The Drum" (directions of the owner, 2 January 2027): gate first, a narrator, cards on the drum, silence before the wall breaks.
python score_v2.py out.wav folder_with_voice_npy      1464 pictures, 61 s. A beat = 12 pictures = .5 s, counted from the first picture."""
import sys, os, json, numpy as np, subprocess
R_ = os.environ.get('ROOT', '.'); src = open(R_ + '/tools/film/drum/score_long.py').read()
OUT, VO = sys.argv[1:3]; G = globals(); HEAD = src[:src.index('# --- one tone under everything')].replace("__file__", "'%s/tools/film/drum/score_long.py'" % R_); exec(HEAD); END = 61.0; N_ = int(END * SR)
def stem(a=0, b=END, fi=.004, fo=.05):
    m = s.finish()[:, :N_]; m = np.pad(m, ((0, 0), (0, N_ - m.shape[1]))); t = np.arange(N_) / SR; return m * np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
def new(): G['s'] = Song('plain', .5, 132, 30, .40); s.drum = .85
def roll(a, n, v0, v1): [s.put(s.war(1.1 if k % 4 else .9), a + k * .25, v0 + (v1 - v0) * k / max(1, n - 1), .12 * (-1) ** k, .9) for k in range(n)]
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
# === 1: peace. The gate, the city, the festive elephant; stops dead at 10.5 s
bed(0, 24, SA / 4, .50, 2, 1); bed(2, 24, SA / 2, .36, 2, 1); bed(6, 24, SA * .75, .10, 2, 1)
s.harp('0 . 4 . 7 . 4 7', 1.5, .28, dur=3.); roll(3.5, 10, .06, .36); stroke(6, 1.1, .9); s.sing(T1[:10], 6, .34, .12); s.follow(T1[:10], 6, .42, busy=False); s.blow([(0, 4), (4, 4), (0, 4)], 6, .16); s.beats('D...N...G...N.t.', 6, 14, .40, .4)
s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 . 4 .', 6, .26, dur=2.6); stroke(14, .6, .8); s.beats('D.tTN.tT D.D.NtTt', 14, 21, .46, .1); [s.put(s.tala(), 14 + q, .20 + .06 * (q % 2 == 0), .25 * (-1) ** q, 1.2, 0) for q in range(7)]; s.blow([(4, 2), (3, 1), (2, 1), (0, 2.5)], 16, .16)
A = stem(0, 10.5, .3, .035)
# === 2: the storm gathers, the war wakes; stops dead at 42.9 s, before the wall breaks
new(); stroke(21, 1.5, .0); s.put(s.war(1.3), 21, 1., .1, 1.4, 0); bed(21, 60, SA / 4, .55, 1, 3); bed(29, 46, SA / 2, .28, 2, 2); bed(38, 52, SA * .75 / 2, .22, 2, 2)
roll(25, 8, .05, .5); stroke(27, 2.0, 1.1); s.put(s.war(1.3), 27, 1.1, .1, 1.5, 0); s.blow([(0, 2.2)], 27, .30)
for d, v, p in ((0, .52, -.1), (.1, .20, .3), (1.3, .17, .55), (2.6, .09, -.55)): s.put(s.horn(SA * (1 if d != .1 else .9985), 2.5, .34, .55), 30.33 + d, v, p, 1.8, 0)      # the conch, and the hills that answer
s.harp('0 . 4 . 7 4 0 7', 33.5, .20, dur=3.); stroke(37, .7, .7); s.blow([(0, 1.8)], 37, .22); roll(37, 8, .1, .5)
stroke(39, 1.6, .8); s.put(s.war(1.3), 39, .9, .1, 1.4, 0); stroke(40, 1.7, .4); s.put(s.war(1.2), 40, 1., -.1, 1.4, 0)
ost(41.5, 51.5, '0 0 0 1 0 0 2 1', .35, .85); s.pound(42, 51.3, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .52); stroke(42, 1., .3); stroke(48, 1.3, .8); s.blow([(0, 1.9), (1, 1.7)], 48, .24)
bed(51, 84, SA / 4, .60, 2, 2); bed(53, 70, SA / 2, .36, 2, 3)
stroke(52, .9, .6); s.sing(T1[:7], 52, .34, .12); s.follow(T1[:7], 52, .34, busy=False); s.blow([(0, 4), (0, 4)], 52, .12); s.beats('D...N...G...N.t.', 52, 60, .40, .5); ost(56, 60, '0 0 0 0 2 0 3 2', .25, .75); roll(57, 12, .14, .62); s.blow([(0, 1.9)], 58, .20)
E_ = 85.7; ost(60, E_, RIDE, .70, 1.0); ost(61, E_, RIDE, .28, .5, 1); s.beats('X.tTN.tT D.D.NtTt', 60, 83, .72, .2); s.pound(60, E_ - .5, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .66)
s.blow(BIG, 60, .34); s.follow(BIG, 60, .34, busy=False); s.blow(BIG, 71, .40); s.follow(BIG, 71, .36, busy=False); s.blow([(1, 1.5), (2, 1.5), (3, 1.5)], 82, .36)
for b, v, c in ((60, 1.25, .9), (64, 1.0, .6), (68, 1.5, .5), (69, 1.6, .8), (72, .9, .3), (75, 1.5, .5), (76, 1.6, .8), (79, .9, .3), (82, 1.0, .4), (1000 / 12, 1.2, 0), (1022 / 12, 1.4, 0)): stroke(b, v, c)
for b in (68, 69, 75, 76): s.put(s.war(1.3), b, .8, .1, 1.3, 0)
B = stem(10.5, 42.93, .001, .04)
# === 3: the wall, the flag, the last stroke, the land, the name
new(); stroke(87, 2.2, 1.3); [s.put(s.war(v_), 87 + q, 1.1, p, 1.5, 0) for v_, q, p in ((1.3, 0, .1), (.8, .03, -.2), (1.1, .5, .2))]; s.blow([(0, 4.4)], 87, .44); s.blow([(4, 4.2)], 87.05, .26); bed(87, 104, SA / 4, .6, .4, 3); bed(87, 93, SA / 2, .4, .3, 2)
ost(88, 91.8, '0 0 0 2 0 0 3 2', .8, .5); s.pound(88, 91.5, ((0, 1, 1), (.75, .5, 0), (1.5, .7, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .6, 0)), .55)
stroke(92, 1.2, .9); s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 1.5)], 92.5, .30, .1); s.harp('0 . 4 . 7 . 4 .', 93, .26, dur=3.5); stroke(95, 1.2, .5); roll(96.5, 6, .12, .5); stroke(98, 1.4, .9); roll(98.5, 6, .15, .6); s.blow([(0, 2)], 98, .26)
stroke(100, 1.8, 1.3); s.put(s.war(1.3), 100, 1.1, .1, 1.4, 0); [s.blow([(d, l)], 100, v) for d, v, l in ((0, .40, 9.5), (4, .30, 8.5), (7, .24, 7.5))]; s.harp('0+4+7', 100, .55, dur=6); s.follow([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 5, 'meend')], 104, .40, busy=False); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 5, 'meend')], 104, .32, .1); stroke(106, .5); bed(99, 119, SA / 4, .6, 1, 3); bed(99, 113, SA / 2, .4, 1, 3); s.blow([(0, 5.2)], 107, .34); s.blow([(4, 5)], 107.5, .24); s.harp('0 . 4 . 7 . 4 . 0+4', 107, .34, dur=3.); stroke(109, .55, .5); roll(110.5, 6, .08, .45)
stroke(112, 1.4, .9); s.blow([(0, 3.2)], 112, .28); stroke(116, .5); roll(117.5, 6, .08, .5); stroke(119, 2.1, .6); s.put(s.war(1.3), 119, 1.1, .1, 1.5, 0)
C_ = stem(43.495, END, .001, .3)
m = A * .85 + B + C_; m = m / np.abs(m).max() * 1.25
# === the chosen sounds
fxs = src[src.index("def rd(n)"):src.index("lay('wind_1', 0")]; exec(fxs); n6 = m.shape[1]
lay('gate_open_1', 1.05, -11, 0., .72); lay('gate_open_2', 1.35, -15, .1, .6); lay('wind_1', 0, -25, -.3); lay('elephant_rumble_1', 8.0, -21, .1); lay('wind_2', 10.6, -20, .3); lay('wind_1', 14.2, -23, -.3)
def part(nm, a, b, t, db, pan, up=.3, dn=.6):
    x = rd(nm); x = np.tile(x, 1 + int((b * SR) // len(x)))[int(a * SR):int(b * SR)]; u = np.arange(len(x)) / SR; x = x / np.abs(x).max() * 10 ** (db / 20) * np.clip(u / up, 0, 1) * np.clip((u[-1] - u) / dn, 0, 1); i = int(t * SR); a_ = (pan + 1) * np.pi / 4; x = x[:max(0, n6 - i)]; fx[0, i:i + len(x)] += x * np.cos(a_); fx[1, i:i + len(x)] += x * np.sin(a_)
part('market_1', 1, 8.9, 2.6, -24, 0, 1.6, .05); part('rain_gust_1', 3, 8.2, 20.95, -14, -.35, .08); part('rain_patter_1', 3, 8.2, 20.95, -18, .35, .08)
lay('thunder_near_1', 24.0, -5, .25); lay('horse_neigh_1', 31.9, -19, -.3)
exec(src[src.index("r2 = np.random.default_rng(32)"):src.index("tread(24.9")]); tread(26.6, 30.0, -19, -12); tread(37.2, 38.9, -20, -15, .3); tread(49.1, 52, -21, -25, .5)
i0 = src.index("def rush("); exec(src[i0:src.index("for k, z in enumerate(((258", i0)].replace('- 5.917', '- 0'))
for k, z in enumerate(((180, .8, .8, -13, -.7, .7, 120, 3000), (720, 1.0, .9, -17, -.4, .2, 80, 1500), (768, .3, .35, -14, .7, -.7, 140, 3200), (1044, .85, .1, -7, 0, 0, 90, 6000), (1100, .5, .8, -14, 0, 0, 90, 2500), (1430, .2, .7, -11, 0, 0, 180, 5200))): rush(*z, 200 + k)
for k in range(26): lay(f'matchlock_{k % 3 + 1}', 36 + .45 * (k / 25) + r.normal(0, .008), -12 - r.uniform(0, 7), k / 13 - 1, r.uniform(.86, 1.12))
for k in range(34): lay(f'matchlock_{k % 3 + 1}', 39.5 + abs(r.normal(0, .07)), -11 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.8, 1.05))
for t, db, rate in ((1000 / 24, -10, .8), (1022 / 24, -7, .75), (43.5, -3, .6)): lay('ballstone_1', t, db, -.1, rate); lay('ballstone_2', t + .03, db - 3, .2, rate)
part('collapse_2', .2, 1.05, 42.66, -19, .1, .25, .1)                # only stone grinding on stone
lay('collapse_1', 43.52, -4, -.2, .7); lay('collapse_2', 43.9, -6, .3, .65); lay('elephant_rumble_1', 44.1, -12, .0, .8)
u = np.arange(int(2.6 * SR)) / SR; boom = np.sin(2 * np.pi * np.cumsum(27 + 38 * np.exp(-u * 7)) / SR) * np.exp(-u * 1.7) * .55; i = int(43.5 * SR); fx[:, i:i + len(boom)] += boom      # felt more than heard
e0 = src.index("n = fx.shape[1]; N = 1 <<"); exec(src[e0:src.index("x = m + fx", e0)])
# === the narrator: the music makes room for the voice
L = dict(a1=1.55, a2=7.35, b=10.72, c1=16.98, c2=21.45, c3=23.3, d1=26.6, d2=29.05, e1=32.4, e2=35.5, e3=39.95, f1=46.2, f2=50.42)
v = np.zeros(n6); duck = np.zeros(n6); from_ = {}
from scipy.signal import resample_poly
for k, t in L.items():
    y = resample_poly(np.load(f'{VO}/{k}.npy').astype(float), SR, 24000); on = np.flatnonzero(np.abs(y) > .03); a, b = on[0], on[-1]; y = y[:min(len(y), b + int(.35 * SR))]; i = int(t * SR) - a; v[i:i + len(y)] += y; duck[max(0, i + a - int(.05 * SR)):i + b] = 1; from_[k] = (round(t, 2), round(t + (b - a) / SR, 2))
print(from_)
w = int(.16 * SR); duck = np.convolve(duck, np.hanning(w) / np.hanning(w).sum(), 'same'); ir = np.random.default_rng(8).normal(0, 1, (2, int(1.9 * SR))) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.6); NN = 1 << int(np.ceil(np.log2(n6 + ir.shape[1]))); q = np.fft.rfftfreq(NN, 1 / SR); V_ = np.fft.rfft(v, NN); hall = []
for c in range(2): h = np.fft.rfft(ir[c], NN) / (1 + (q / 2600) ** 2) * (q / (q + 160)); h /= np.sqrt((np.fft.irfft(h, NN) ** 2).sum()); hall.append(np.fft.irfft(V_ * h, NN)[:n6])
T = np.arange(n6) / SR; x = m + fx; x /= np.percentile(np.abs(x), 99.97); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .36 * np.tanh((np.abs(x) - .5) / .36)), x)
x = x * 10 ** (-7.5 * duck / 20) + (v + .16 * np.stack(hall)) * 1.55; x *= np.interp(T, [0, 60.2, 61], [1, 1, 0])
x = np.where(np.abs(x) > .7, np.sign(x) * (.7 + .2 * np.tanh((np.abs(x) - .7) / .2)), x)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', OUT], input=x.T.astype('<f4').tobytes(), check=True)
np.save(OUT + '.voice.npy', v.astype('f4'))
