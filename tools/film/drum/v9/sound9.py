"""The sound of trailers 8, 9 and 10. Instruments and tools: version 7 (sound7.py); here only what is played when.
    python sound9.py <cut8 | cut9 | cut10> <folder with the voices (say8.py)> <out folder>      -> music.wav effects.wav voice.wav mix.wav (48000 stereo)
f = picture of the film (24 a second); a beat = 12 pictures, beat 0 on picture 0."""
import os, sys, json, subprocess, importlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); V7 = HERE + '/../v7'; CUT, VO, OUT = sys.argv[1:4]; sys.path[:0] = [HERE, V7, V7 + '/../../../music']; T_ = importlib.import_module(CUT); os.makedirs(OUT, exist_ok=True)
src = open(V7 + '/sound7.py').read(); cutat = lambda a, b: src[src.index(a):src.index(b)]
head = cutat('import os, sys', '# --- a blow on the wall').replace('from cut7 import *', 'END, HIT, SAY, SEG, CLICK = T_.END, T_.HIT, T_.SAY, T_.SEG, T_.CLICK').replace('F0 = 42', 'F0 = 0').replace('VO, OUT = sys.argv[1:3]; VOICES = sys.argv[3:]', '').replace('HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = V7'); assert 'F0 = 0;' in head; exec(head)
tools = cutat('def rd(n):', "air('wind_1', 0, 42"); tools = tools  # effects
def lowpass(x, f): X_ = np.fft.rfft(x); q = np.fft.rfftfreq(x.shape[-1], 1 / SR); return np.fft.irfft(X_ / (1 + (q / f) ** 2), x.shape[-1])
# ---------------------------------------------------------------- music in blocks
def blk(f, v=1.6, bell=.5, b=.9): stroke(fb(f), v, bell); boom(fb(f), b)
def floor(a, b, v=.5, oct2=.3, up=.5, down=.6): bed(fb(a), fb(b), SA / 4, v, up, down); (bed(fb(a), fb(b), SA / 2, oct2, up, down) if oct2 else None)
def war_(a, b, v=.8, brass=None, k=1, o=True):
    a, b = fb(a), fb(b); bed(a, b, SA / 4, .65, .05, .1); drive(a, b, v, v * 1.15, k); ost(a, b, RIDE, v * 1.25, v * 1.45)
    if o: ost(a, b, RIDE, v * .6, v * .8, 1)
    s.beats('X.tTN.tT D.D.NtTt', a, b, v, .2)
    if brass: s.blow(brass, a, .5)
def finale(f, L): 
    V = fb(f); stroke(V, 2., 1.4); boom(V, 1.3, 27.); bed(V, V + L, SA / 4, .72, .05, 1.5); bed(V, V + L - 1, SA / 2, .5, .1, 1.); bed(V, V + L - 1, SA * .75, .32, .2, 1.); s.blow(BIG, V, .50); s.follow(BIG, V, .40, busy=False); s.sing(BIG, V, .34, .15); s.voices(s.choir(SA, 4.4, 'men', 'a', 8, .12), V, .44); s.voices(s.choir(SA * 1.5, 4.4, 'men', 'a', 6, .12), V, .28); drive(V, V + L - 2, .7, .85, 1); ost(V, V + L - 2, RIDE, .95, 1.1)
def legends(v0=1.6):
    E_ = HIT + [T_.LAST]
    for k in range(len(HIT)):
        a, b = fb(E_[k]), fb(E_[k + 1]); g = (0, 2, 3, 4) if len(HIT) == 4 else (0, 2, 4); g = g[k]; stroke(a, v0 + .1 * k, .7); boom(a, .95 + .05 * k); shout(a, .5 + .1 * k); growl(a, b - a, g, .55 + .08 * k); bed(a, b, s.hz(g, SA / 2), .34 + .05 * k, .1, .05); drive(a + .5, b, .22 + .08 * k, .36 + .1 * k, (0, 1, 1, 2)[k])
        for d, q in ((g, .34 + .04 * k), (g + 4, .24 + .03 * k)): s.blow([(d, (b - a) * .95)], a, q)
def grind(f0, L=.74):
    n = int(L * SR); t = np.arange(n) / SR; g_ = np.random.default_rng(9).normal(0, 1, n); g_ = sosfiltfilt(butter(2, [90, 900], 'band', fs=SR, output='sos'), g_) * (.45 + .55 * np.abs(np.sin(2 * np.pi * (9 * t + 8 * t * t)))) * np.clip(t / .05, 0, 1); g_ = g_ / np.abs(g_).max() * 10 ** (-12 / 20); g_[-400:] *= np.linspace(1, 0, 400); add(g_, int(f0 / 24 * SR), 0)
def gunfire(f, n, sp, db=-8, big=True):
    for k in range(n): lay(f'new/matchlock_{k % 5 + 1}', f + abs(r.normal(0, sp)), db - r.uniform(0, 7), r.uniform(-.8, .8), r.uniform(.94, 1.25))
    for k in range(3): lay(f'new/volley_{k + 1}', f + 1.5 * k, db - 3, (-.6, .6, 0)[k], 1.1)
    if big: lay('new/cannon_1', f, db + 1, .2, .85)
def hooves(a, b, db=-8, st=7):
    for k, f in enumerate(np.arange(a, b, st)): lay(f'new/gallop_{k % 5 + 1}', f, db, .3 * (-1) ** k, 1.05)
def feet(a, b, db=-14, st=12):
    for k, f in enumerate(np.arange(a, b, st)): lay(f'new/march_{k % 4 + 1}', f, db - r2.uniform(0, 2), r2.uniform(-.7, .7), r2.uniform(.72, .9))
def breach(f, L=72):      # the wall; f: the first picture of the breach
    blow(f + 6 - 6, 1, 1); lay('new/collapse_1', f + .6, 0, -.3, .75, .08); lay('new/collapse_3', f + 7, -3, .35, .8); lay('collapse_1', f + 4, -6, 0, .8); lay('new/collapse_4', f + 24, -8, -.2, .9); lay('elephant_rumble_3', f + 14, -7, 0, .85); trumpet(f + 20, -3, .05, .84); trumpet(f + 22, -14, -.6, .80)
def ink(f, n, db=-26):      # a reed pen on paper
    for k in range(n): x = np.random.default_rng(int(f) + k).normal(0, 1, int(.16 * SR)); t = np.arange(len(x)) / SR; x = sosfiltfilt(butter(2, [1800, 7000], 'band', fs=SR, output='sos'), x) * np.sin(np.pi * t / t[-1]) ** .7 * (1 + .6 * np.sin(2 * np.pi * 38 * t)); add(x / np.abs(x).max() * 10 ** (db / 20), int((f + k * 5.2) / 24 * SR), .15)
def mouse():      # a real button: down and up, dry, always the same
    def tick(f0, L, g, seed): n = int(L * SR); t = np.arange(n) / SR; z = np.random.default_rng(seed).normal(0, 1, n); x = z * np.exp(-t / .0011) * .9 + np.sin(2 * np.pi * f0 * t) * np.exp(-t / .0042) + .6 * np.sin(2 * np.pi * f0 * 1.73 * t + 1) * np.exp(-t / .0026) + .35 * np.sin(2 * np.pi * 620 * t) * np.exp(-t / .007); return g * x * np.clip(t / .0002, 0, 1)
    x = np.zeros(int(.16 * SR)); a, b = tick(2750, .05, 1., 1), tick(3350, .04, .55, 2); x[:len(a)] += a; j = int(.082 * SR); x[j:j + len(b)] += b; return x / np.abs(x).max()
if CUT == 'cut9':
    # music: almost nothing until the drum; it stops whenever the player clicks at a great moment
    floor(66, 140, .22, 0, 1.5, .1); rise(fb(118), fb(138), .22); blk(138, 1.9, .4, 1.1); heart((12.6, 13.4), .35); floor(146, 228, .34, .0, .8, .4); far(fb(192), .8); far(fb(216), .9)
    B_ = fb(228); stroke(B_, 1.1, .7); floor(228, 290, .42, .34, .2, .3); s.sing([(0, 1), (2, .5), (4, 2.3, 'shake'), (3, .6)], B_ + .25, .36, .14); s.harp('0+4 . 7 . 4 . 7 . 0+4 .', B_, .24, dur=2.)
    stroke(fb(288), 1.2, .6); floor(288, 396, .46, .32, .3, .5); s.blow([(0, 2), (4, 3.5)], fb(300), .24); s.beats('D...D...D...D.T.', fb(312), fb(390), .30, .4)
    s.harp('0 . 4 . 2 . 4 . 0 . 4 . 3 . 2 . 0 . 4', fb(402), .30, dur=1.4); floor(396, 522, .30, .0, .3, .02); s.beats('D.......N.......', fb(402), fb(522), .26, .2); ost(fb(450), fb(520), '0 . . . 2 . . . 0 . . . 3 . 2 .', .28, .5)
    ost(fb(540), fb(558), '0 0 0 1 0 0 2 1', .35, .8); drive(fb(540), fb(558), .12, .45, 0); blk(558, 1.5, .4); floor(558, 642, .5, 0, .1, .1); drive(fb(558), fb(642), .40, .62, 1); ost(fb(558), fb(642), '0 0 0 1 0 0 2 1', .7, 1.05); stroke(fb(594), 1., .3); stroke(fb(630), 1.5, .5)
    drive(fb(642), fb(696), .28, .46, 0); ost(fb(642), fb(708), '0 . 0 1 0 . 3 2', .55, .95); floor(642, 708, .5, 0, .1, .05); rise(fb(684), fb(708), .42)
    blk(708, 1.9, .9, 1.1); growl(fb(708), 3.5, 0, .9); floor(708, 792, .62, .34, .05, .3); s.put(s.horn(SA * .5, 2.2, .3, .35), fb(709), .5, .2, 2.2, 0); stroke(fb(732), 1.1, .2); stroke(fb(756), .9, .2)
    blk(792, 1.9, .8, 1.1); blk(816, 1.9, .9, 1.1); shout(fb(816), .8); floor(792, 882, .5, .3, .05, .05); drive(fb(834), fb(882), .26, .62, 1); ost(fb(834), fb(882), '0 0 0 1 0 0 3 2', .5, 1.1); roll(fb(864), fb(882), .2, 1., .125)
    blk(882, 1.9, 1.); war_(882, 972, .84, BIG[:5]); growl(fb(882), 2.5, 0, .8); [stroke(fb(f), v, .4) for f, v in ((906, 1.6), (924, 1.5), (936, 1.6), (948, 1.2), (960, 1.8), (966, 1.5))]; [shout(fb(f), .8) for f in (906, 936, 960)]; rise(fb(936), fb(972), .6)
    W3 = fb(1014); stroke(W3, 2.1, 1.4); s.put(nagara(.95, 1.25), W3, 1., 0, 1.4, 0); boom(W3, 1.4, 27.); growl(W3, 5., 0, 1.); bed(W3, fb(1092), SA / 4, .8, .05, 1.); bed(W3, fb(1092), SA / 2, .42, .1, 1.); [s.blow([(d, 3.6)], W3, v) for d, v in ((0, .46), (4, .36), (7, .30))]; s.voices(s.choir(SA, 2.4, 'men', 'a', 8, .1), W3, .5)
    s.harp('0 . 4 3 2 . 0', fb(1098), .26, dur=1.2)
    blk(1134, 1.3, .6, .7); drive(fb(1134), fb(1212), .36, .56, 0); s.beats('D.tTN.tT D.D.NtTt', fb(1134), fb(1212), .5, .3); floor(1134, 1224, .45, 0, .05, .05); ost(fb(1134), fb(1212), '0 . 0 2 0 . 3 2', .5, .9); blk(1224, 1.9, 1.); war_(1224, 1284, .6, [(4, 1), (6, 1), (7, 2), (4, 1.5)], 1, False); roll(fb(1272), fb(1284), .4, 1.1, .125)
    legends()
    V = fb(1440); stroke(V, 1.3, 1.); floor(1440, 1522, .55, .48, .2, .02); bed(V, fb(1522), SA * .75, .34, .4, .02); s.sing([(0, 1), (2, .5), (3, .5), (4, 3, 'shake'), (6, 1)], V + .3, .42, .1); s.follow([(0, 1), (2, 1), (4, 3)], V + .3, .30, busy=False); s.voices(s.choir(SA, 3., 'men', 'o', 7, .5), V + .5, .30)
    finale(1584, 9.5); stroke(fb(1668), 1.3, .8); blk(1710, 1.8, 1., .9); floor(1668, 1800, .4, .3, .2, 2.); blk(1752, 1.3, .8, .6); stroke(fb(1764), 1.2, .6); s.harp('0+4 . 7 . 4 . 0', fb(1764), .24, dur=2.2); stroke(fb(1824), 1.7, .3); boom(fb(1824), .9)
    MUTE = [(521, 524, 538, 540), (972, 972.5, 1013.8, 1014), (1520, 1521, 1583.8, 1584), (1802, 1810, 1823.8, 1824), (1862, 1872, 1900, 1906)]
    far(fb(1908), .8); far(fb(1920), .7); stroke(fb(2084), 1.1, .2)
    LEV = [0, 12, 138, 228, 396, 558, 642, 708, 792, 882, 972, 1014, 1092, 1212, 1284, 1440, 1584, 1668, 1752, 1824]; LVL = [.8, .8, 1., .8, .7, .9, .82, 1., 1.05, 1.15, 1.15, 1.25, .8, 1., 1.1, .95, 1.2, .95, .9, 1.1]
elif CUT == 'cut8':
    Q = T_.at; f_ = lambda n, d=0: fb(Q[n] + d)
    floor(20, Q['c1'], .34, .0, 2., .6); s.harp('0 . . 4 . . 2 . . 0 . .', f_('a1', 20), .22, dur=2.2); s.sing([(0, 1), (2, .5), (4, 2.5, 'shake')], f_('a2', 6), .30, .14)
    stroke(f_('a4', 12), 1.2, .8); boom(f_('a4', 12), .5); s.harp('0+4 . 7 . 4 . 7 .', f_('a4', 12), .24, dur=2.)
    for k, (v, g) in enumerate(((1.5, 0), (1.75, 2), (2.05, 4))): z = f_('a5', 48 * k); stroke(z, v, .7 + .2 * k); boom(z, .7 + .2 * k); bed(z, z + 4, s.hz(g, SA / 2), .30 + .05 * k, .1, .3); s.blow([(g, 3.4)], z, .26 + .07 * k); drive(z + .5, z + 4, .16 + .1 * k, .3 + .12 * k, min(k, 1))
    ost(f_('a5', 48), f_('a5', 156), '0 . . 1 0 . 2 1', .4, .9); roll(f_('a5', 140), f_('a5', 156), .1, .6, .125)
    s.put(s.horn(SA * .5, 3., .2, .3), f_('c1', 2), .55, -.2, 2.8, 0); floor(Q['c1'], Q['dates'], .44, .0, .3, .05); [far(f_('c1', d), v) for d, v in ((12, .7), (24, .8), (36, .9), (48, 1.), (60, 1.1), (72, 1.2))]; bed(f_('c1', 30), f_('dates'), s.hz(1, SA / 4), .36, 2., .05); rise(f_('c2'), f_('c2', 47), .45)
    z = f_('dates'); stroke(z, 1.9, 1.3); boom(z, 1.2, 27.); growl(z, 4., 0, .8); blk(Q['dates'] + 30, 1.6, .9); floor(Q['dates'], Q['b1'], .5, .3, .05, .2); roll(f_('dates', 50), f_('b1'), .2, 1.1, .125)
    DEG = (0, 0, 2, 3, 4, 4)
    for k in range(6):      # the same field, six strokes: every century is fuller than the one before
        z = f_(f'b{k + 1}'); e = z + T_.S6 / 12 + (2 if k == 5 else 0); g = DEG[k]; stroke(z, 1.7 + .08 * k, .9); boom(z, .95 + .06 * k); shout(z, .35 + .1 * k); growl(z, 3., g, .5 + .07 * k); bed(z, e, SA / 4, .5, .05, .1); bed(z, e, s.hz(g, SA / 2), .26 + .04 * k, .1, .1); drive(z + .5, e, .26 + .09 * k, .36 + .1 * k, (0, 0, 1, 1, 1, 2)[k]); s.blow([(g, 1.5), (g + 2, 1), (g + 4, 2)] if k % 2 else [(g, 2), (g + 4, 2.5)], z, .28 + .04 * k)
        if k: ost(z, e, ('', '0 . . 1 0 . 2 1', '0 . 0 1 0 . 2 1', '0 . 0 1 0 . 3 2', RIDE, RIDE)[k], .45 + .12 * k, .6 + .14 * k)
        if k > 1: s.beats('X.tTN.tT D.D.NtTt', z, e, .35 + .1 * k, .2)
    s.voices(s.choir(SA, 3., 'men', 'a', 8, .2), f_('b6'), .36); rise(f_('b7'), f_('a8'), .6)
    V = f_('a8'); stroke(V, 1.8, 1.2); boom(V, 1.2, 27.); war_(Q['a8'], Q['m1'], .66, [(0, 1), (2, 1), (4, 3)], 1, False); roll(f_('a8', 84), f_('m1'), .3, 1.1, .125)
    war_(Q['m1'], Q['r2'], .84, BIG, 2); [stroke(f_(f'm{k}'), 1.3 + .07 * k, .3) for k in range(1, 9)]; [boom(f_(f'm{k}'), .5 + .05 * k) for k in range(1, 9)]; shout(f_('m6'), .7); blk(Q['m7'] + 12, 1.9, .5); roll(f_('m8', 12), f_('r2'), .4, 1.2, .125)
    for k in range(5): z = f_(f'r{k + 2}'); e = f_(f'r{k + 3}') if k < 4 else f_('c3'); g = (0, 2, 3, 4, 7)[k]; stroke(z, 1.7 + .08 * k, .7); boom(z, .95 + .05 * k); shout(z, .45 + .08 * k); growl(z, e - z, g % 7, .5 + .07 * k); bed(z, e, s.hz(g, SA / 2), .30 + .04 * k, .1, .05); drive(z + .5, e, .22 + .08 * k, .34 + .1 * k, (0, 1, 1, 2, 2)[k]); [s.blow([(d, (e - z) * .95)], z, v) for d, v in ((g, .32 + .03 * k), (g + 4, .22 + .03 * k))]
    z = f_('c3'); e = f_('hush'); bed(z, e, SA / 4, .6, .05, .02); drive(z, e, .5, 1.05, 2); ost(z, e, RIDE, .7, 1.5); s.beats('X.tTN.tT D.D.NtTt', z, e, .7, .5); rise(z + 3, e, .9); roll(e - 2, e, .3, 1.3, .125); bed(z + 4, e, SA / 2 * 16 / 15, .36, .6, .02)
    W3 = f_('c4'); stroke(W3, 2.1, 1.4); s.put(nagara(.95, 1.25), W3, 1., 0, 1.4, 0); boom(W3, 1.4, 27.); growl(W3, 5., 0, 1.); bed(W3, f_('title'), SA / 4, .8, .05, .2); bed(W3, f_('title'), SA / 2, .42, .1, .2); [s.blow([(d, 4.2)], W3, v) for d, v in ((0, .46), (4, .36), (7, .30))]; s.voices(s.choir(SA, 2.8, 'men', 'a', 8, .1), W3, .5)
    blk(Q['card4'], 1.9, 1.); blk(Q['card4'] + 24, 2., 1.); shout(f_('card4', 24), 1.); drive(f_('card4', 24), f_('title'), .3, .8, 1); rise(f_('card4', 36), f_('title'), .5)
    finale(Q['title'], 8.5); blk(Q['cta'], 1.6, .8, .8); stroke(f_('cta', 12), 1.4, .6); floor(Q['cta'], Q['studio'] - 2, .42, .3, .2, 1.5); stroke(f_('studio'), 1.8, .3); boom(f_('studio'), 1.)
    MUTE = [(Q['dates'] - 1.2, Q['dates'] - .8, Q['dates'] - .2, Q['dates']), (Q['hush'], Q['hush'] + 2, Q['c4'] - .2, Q['c4']), (Q['studio'] - 14, Q['studio'] - 4, Q['studio'] - .2, Q['studio'])]
    LEV = [0, Q['a4'], Q['a5'], Q['a5'] + 96, Q['c1'], Q['c2'], Q['dates'], Q['b1'], Q['b4'], Q['b6'], Q['a8'], Q['m1'], Q['r2'], Q['c3'], Q['c3'] + 90, Q['c4'], Q['card4'], Q['title'], Q['cta'], Q['studio']]; LVL = [.8, .85, .9, 1., .8, .9, 1.05, .9, 1., 1.15, 1., 1.05, 1.05, .95, 1.15, 1.25, 1.1, 1.2, .9, 1.1]
elif CUT == 'cut8o':
    Q = T_.at; f_ = lambda n, d=0: fb(Q[n] + d)
    def end_(k): z = f_(f'title{k}'); stroke(z, 2., 1.4); boom(z, 1.3, 27.); bed(z, z + 5, SA / 4, .72, .05, 1.2); bed(z, z + 5, SA * .75, .32, .1, 1.); s.blow([(0, 1), (2, 1), (4, 2.5)], z, .46); s.voices(s.choir(SA, 2.2, 'men', 'a', 8, .1), z, .4)
    floor(0, Q['hush2'], .44, 0, .2, .03); heart([b for b in np.arange(1, 8, 1.5)], .6); rise(f_('p2b'), f_('hush2'), .5); drive(f_('p2b'), f_('hush2'), .3, .8, 1); end_(2)
    blk(Q['p3a'] + 18, 1.8, .7); floor(Q['p3a'], Q['p3c'], .5, .25, .1, .1); blk(Q['p3b'], 1.7, .9); s.blow([(0, 1.5), (4, 3)], f_('p3b'), .3); blk(Q['p3c'], 1.8, .8); drive(f_('p3c'), f_('title3'), .45, 1., 2); ost(f_('p3c'), f_('title3'), RIDE, .6, 1.3); bed(f_('p3c'), f_('title3'), SA / 4, .6, .05, .03); rise(f_('p3c', 48), f_('title3'), .6); end_(3)
    for n, g in (('p4a', 0), ('p4b', 3)): blk(Q[n], 1.6, .8); bed(f_(n), f_(n, 48), s.hz(g, SA / 2), .34, .05, .1); s.blow([(g, 3.5)], f_(n), .26)
    blk(Q['p4c'], 1.8, 1.); floor(Q['p4c'], Q['title4'], .5, 0, .05, .05); drive(f_('p4c'), f_('title4'), .4, .9, 1); ost(f_('p4c'), f_('title4'), '0 . 0 1 0 . 3 2', .5, 1.2); end_(4)
    floor(Q['p5a'], Q['p5c'], .32, 0, 1., .3); s.harp('0 . 4 . 2 . 4 . 0', f_('p5a', 10), .24, dur=2.)
    for k, (v, g) in enumerate(((1.5, 0), (1.75, 2), (2.05, 4))): z = f_('p5c', 48 * k); e = min(z + 4, f_('title5')); stroke(z, v, .7 + .2 * k); boom(z, .7 + .2 * k); bed(z, e, s.hz(g, SA / 2), .30 + .05 * k, .1, .1); s.blow([(g, 3.)], z, .26 + .07 * k); drive(z + .5, e, .2 + .14 * k, .34 + .16 * k, min(k, 1))
    end_(5)
    MUTE = [(Q['hush2'], Q['hush2'] + 2, Q['title2'] - .2, Q['title2'])] + [(Q[f'end{k}'] + 2, Q[f'end{k}'] + 12, Q[f'end{k}'] + 17, Q[f'end{k}'] + 18) for k in (2, 3, 4)]
    LEV = [0, END]; LVL = [1., 1.]
else:
    B_ = fb(12); floor(12, 120, .42, .36, .6, .2); s.sing([(0, 1), (2, .5), (4, 2., 'shake'), (3, .5), (2, .5), (3, 1), (4, 2., 'kan')], B_ + .3, .36, .14); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 4 . 7 .', B_, .24, dur=2.); s.beats('D...N.t.D.D.N.t.', fb(36), fb(120), .26, .2); stroke(fb(72), .9, .8)
    blk(120, 1.7, .4); floor(120, 168, .42, 0, .1, .2); far(fb(144), 1.1)
    blk(168, 1.5, .4); floor(168, 234, .5, 0, .1, .1); drive(fb(168), fb(234), .34, .60, 1); ost(fb(168), fb(234), '0 0 0 1 0 0 2 1', .6, 1.); blk(234, 1.7, .3); growl(fb(234), 3.5, 1, .85); floor(234, 294, .5, 0, .1, .2); drive(fb(246), fb(290), .3, .6, 1); s.put(s.horn(SA * .5 * 16 / 15, 1.8, .3, .25), fb(236), .5, .2, 2., 0); blk(264, 1.5, .3, .7); roll(fb(276), fb(294), .2, 1., .125)
    blk(294, 1.6, .4); s.put(s.horn(SA, 2.9, .24, .35), fb(295), .95, -.1, 2.8, 0); floor(294, 372, .5, .25, .2, .3); far(fb(324), 1.1); far(fb(342), 1.2); far(fb(354), 1.3); far(fb(363), 1.3)
    floor(372, 462, .55, 0, .5, .05); heart(np.arange(fb(384), fb(460), 1.5), .5); [far(fb(f), .7 + .1 * k) for k, f in enumerate(range(384, 460, 12))]; bed(fb(390), fb(462), s.hz(1, SA / 4), .34, 2., .05); rise(fb(426), fb(462), .4)
    blk(510, 2.2, 1.3, 1.4); growl(fb(510), 3., 0, .9); bed(fb(510), fb(552), SA / 4, .6, .05, .3)
    drive(fb(552), fb(624), .30, .60, 0); ost(fb(552), fb(624), '0 . 0 1 0 . 3 2', .55, 1.1); floor(552, 624, .5, 0, .1, .05); blk(572, 1.5, .5); blk(608, 1.8, .9); roll(fb(612), fb(624), .4, 1.1, .125)
    blk(624, 2., 1., 1.1); war_(624, 672, .66, [(0, 1), (1, 1), (4, 2)], 0, False); growl(fb(624), 3., 0, .9); [stroke(fb(f), 1.3, .2) for f in (636, 648, 660)]; blk(672, 1.9, .8); war_(672, 720, .9, [(4, 1), (6, 1), (7, 2)]); shout(fb(672), 1.); roll(fb(708), fb(720), .5, 1.2, .125); blk(720, 1.9, .6); blk(732, 2., 1.1); shout(fb(732), .9); war_(732, 774, .84, BIG[:3])
    bed(fb(774), fb(816), SA / 4, .34, .05, .02); heart((65.2, 66.7), .6); rise(fb(798), fb(816), .5)
    blk(820, 2., 1.2, 1.2); war_(820, 936, .9, BIG[:6]); growl(fb(820), 3., 0, .9); [stroke(fb(f), v, .4) for f, v in ((840, 1.7), (852, 1.3), (864, 1.4), (876, 1.9), (888, 2.), (912, 1.4))]; [shout(fb(f), .9) for f in (840, 888)]; growl(fb(888), 3., 1, .9)
    blk(936, 1.6, .6, .9); floor(936, 996, .55, 0, .05, .02); roll(fb(960), fb(996), .15, 1.25, .125); rise(fb(960), fb(996), .8); bed(fb(960), fb(996), SA / 2 * 16 / 15, .4, .6, .02)
    W3 = fb(1014); stroke(W3, 2.1, 1.4); s.put(nagara(.95, 1.25), W3, 1., 0, 1.4, 0); boom(W3, 1.4, 27.); growl(W3, 6., 0, 1.); bed(W3, fb(1086), SA / 4, .8, .05, .3); bed(W3, fb(1086), SA / 2, .42, .1, .3); [s.blow([(d, 4.6)], W3, v) for d, v in ((0, .46), (4, .36), (7, .30))]; s.voices(s.choir(SA, 2.8, 'men', 'a', 8, .1), W3, .5); drive(fb(1044), fb(1086), .5, .9, 1)
    legends(1.75)
    blk(1194, 1.9, 1.2); V = fb(1194); s.blow([(4, 1), (6, 1), (7, 3), (6, 1), (4, 1)], V, .44); floor(1194, 1278, .6, .5, .05, .1); drive(V, fb(1278), .55, .8, 1); s.beats('X.tTN.tT D.D.NtTt', V, fb(1278), .7, .2); roll(fb(1266), fb(1278), .4, 1.1, .125)
    blk(1278, 2., 1.); blk(1302, 2., 1.); shout(fb(1278), .9); shout(fb(1302), 1.); floor(1278, 1338, .5, .3, .05, .05); drive(fb(1306), fb(1338), .3, .8, 0); rise(fb(1314), fb(1338), .5)
    finale(1338, 9.); blk(1428, 1.6, .8, .8); stroke(fb(1440), 1.4, .6); floor(1428, 1492, .42, .3, .2, 1.5); stroke(fb(1494), 1.8, .3); boom(fb(1494), 1.)
    MUTE = [(461, 464, 509.8, 510), (995.8, 996, 1013.8, 1014), (1478, 1490, 1493.8, 1494)]
    LEV = [0, 120, 168, 294, 372, 510, 552, 624, 774, 820, 936, 1014, 1086, 1194, 1338, 1428, 1494]; LVL = [.8, .9, .9, 1., 1., 1.1, .9, 1.1, .7, 1.15, .95, 1.25, 1.15, 1.05, 1.2, .9, 1.1]
m = s.finish()[:, :END * MR // 24]; m = np.stack([resample_poly(c, 3, 2) for c in m]); m = np.pad(m, ((0, 0), (0, max(0, N - m.shape[1]))))[:, :N]
exec(tools); r2 = np.random.default_rng(32)
# ---------------------------------------------------------------- effects
A = {}
for a in SEG: A.setdefault(a[0], a[1:])
if CUT == 'cut9':
    air('wind_1', 0, 138, -27, -.3, 1., .5, 1); air('crickets_1', 10, 168, -41, .4, 1., .4, 3); lay('horse_snort_1', 30, -30, .6, .9); lay('new/shield_1', 84, -33, -.5, .8); sand(138, -10, 2, 1.1)
    air('night_forest_1', 168, 228, -42, -.3, .1, .3, 2); air('fire_1', 168, 290, -27, .35, .1, .6, 6); feet(180, 228, -25, 14); lay('gate_open_1', 236, -12, 0, .62); lay('new/gate_open_1', 236, -11, .05, .7); lay('creak_1', 244, -19, -.2, .7); rush(256, .7, .8, -19, -.3, .3, 160, 4200, 7); air('market_1', 258, 292, -31, .1, .4, .3, 4)
    air('wind_2', 288, 396, -32, .2, .3, .5, 3); feet(294, 392, -17); lay('horse_snort_2', 306, -20, .5)
    rush(397, .3, .4, -22, -.3, .3, 300, 5200, 8); ink(426, 17); ink(526, 6, -23); ink(646, 10); ink(664, 7)
    hooves(558, 642, -9); air('rain_gust_1', 558, 642, -24, -.35, .05, .1, 6); air('rain_patter_1', 558, 642, -25, .35, .05, .1, 6); lay('thunder_near_2', 594, -5, .2, 1., .24); lay('new/horse_neigh_2', 566, -19, -.3); hooves(644, 690, -19)
    for k, f in enumerate((710, 724, 738, 752, 772)): lay(f'new/tread_{k % 5 + 1}', f, -7, .1, .6)
    trumpet(728, -9, -.2, .9); lay('creak_2', 720, -20, .2, .8); air('wind_2', 708, 882, -33, 0, .3, .2, 1); feet(792, 834, -14); sand(792, -11, 3)
    for k, f in enumerate((838, 846, 858)): lay(f'new/ramrod_{k + 1}', f, -17, (-.4, .5, .1)[k])
    lay('click_1', 866, -13, .2, .8); gunfire(885, 26, 3.5); hooves(904, 926, -7); trumpet(924, -7, .2, .95); gunfire(939, 24, 2.5); hooves(964, 972, -6, 4); lay('new/charge_1', 906, -9, .2); lay('new/charge_3', 938, -10, -.3); air('new/battle_1', 884, 972, -23, 0, .2, .02, 5); sand(960, -12, 5)
    air('wind_1', 974, 1012, -33, .2, .1, .1, 2); lay('pick_1', 984, -24, .3, .6); grind(996, .74); breach(1014); lay('new/shield_2', 1040, -16, .4, .8)
    air('wind_2', 1092, 1140, -30, -.3, .3, .3, 1); lay('new/clothfall_2', 1094, -12, .15, 1.25)
    lay('new/cannon_1', 1212, -4, -.3, .9); lay('new/cannon_2', 1215, -6, -.2, .95); lay('new/cannon_3', 1218, -6, -.1, .9); lay('new/ballstone_1', 1220, -6, .2, .8); lay('new/collapse_2', 1223, -3, .2, .9); lay('new/collapse_3', 1227, -7, .3, .9); hooves(1226, 1284, -12); lay('new/charge_1', 1230, -11, -.2); air('new/battle_1', 1232, 1284, -25, 0, .3, .1, 9); feet(1134, 1206, -20)
    for k, h in enumerate(HIT): sand(h, -10 + .5 * k, 20 + k, .8)
    air('wind_2', 1440, 1584, -28, -.3, .5, .3, 1); feet(1446, 1516, -17); feet(1586, 1660, -15); air('wind_1', 1872, 2080, -34, -.2, .3, .5, 2); lay('bulbul_1', 1890, -26, .4); lay('new/chop_2', 1877, -12, .1, .95); lay('new/chop_4', 1960, -12, .1, .95); air('new/march_1', 1914, 1950, -24, .4, .3, .5, 0) if 0 else feet(1914, 1950, -18, 8); lay('elephant_rumble_1', 1918, -16, .5, .8); [lay(f'new/tread_{k + 1}', 2026 + 9 * k, -24, .1, 1.5) for k in range(5)]; lay('new/charge_2', 1588, -12, .3); sand(1825, -10, 40, 1.1)
elif CUT == 'cut8':
    a = Q['a1']; air('wind_1', 0, Q['c1'], -28, -.3, .8, .5, 1); lay('bulbul_1', a + 18, -27, .5); lay('bulbul_1', a + 104, -30, -.4, .95); [lay(f'new/chop_{k + 1}', f, -5 - 2 * k, .15, .95) for k, f in enumerate((a + 12, a + 36))]; lay('new/treefall_2', a + 54, -9, .1, .95)
    lay('new/bringstone_2', Q['a2'] + 20, -15, .3); [lay(f'new/hoe_{k + 1}', Q['a3'] + d, -13, -.1) for k, d in enumerate((12, 36))]; air('village_1', Q['a3'], Q['a5'] + 60, -33, .2, .6, 1., 4); lay('cock_1', Q['a4'] - 4, -26, -.5); air('fire_1', Q['a4'], Q['a5'], -36, .3, .4, .4, 6)
    for k in range(3): sand(Q['a5'] + 48 * k, -15 + k, 20 + k, .8); lay(f'new/built_{k + 2}', Q['a5'] + 48 * k + 5, -11 + k, .2 * (-1) ** k, .8); lay(f'new/place_{k + 1}', Q['a5'] + 48 * k + 3, -8 + k, -.1, .55)
    air('market_1', Q['a5'] + 60, Q['c1'], -26, .1, .8, .1, 4)
    air('wind_2', Q['c1'], Q['dates'], -25, .2, .15, .05, 3); lay('horse_snort_1', Q['c1'] + 14, -17, .15, .9); lay('new/shield_1', Q['c1'] + 50, -28, -.5, .8); feet(Q['c1'] + 26, Q['c2'], -19, 6); lay('elephant_rumble_1', Q['c1'] + 54, -15, -.4, .8)
    lay('new/shoot_2', Q['c2'] + 1, -9, -.3, .8); air('fire_2', Q['c2'], Q['c2'] + 47, -14, 0, .1, .03, 2); rush(Q['c2'] + 2, 1.5, .3, -15, -.6, .3, 260, 3600, 8); lay('new/arrowwall_2', Q['c2'] + 46.6, 0, 0, .7); lay('new/arrowground_1', Q['c2'] + 46.6, -4, 0, .6)
    for k in range(1, 7): sand(Q[f'b{k}'], -11 + .4 * k, 30 + k, 1.1); rush(Q[f'b{k}'], .25, .5, -17, -.6, .6, 140, 3200, 30 + k)
    L_ = T_.S6; air('wind_2', Q['b1'], Q['a8'], -33, 0, .2, .2, 1); feet(Q['b1'] + 6, Q['b2'], -14); [lay(f'new/shoot_{k + 1}', Q['b1'] + 25 + .8 * k, -12, -.6 + .2 * k) for k in range(6)]
    [lay(f'new/tread_{k + 1}', Q['b2'] + 6 + 12 * k, -7, .2, .6) for k in range(4)]; trumpet(Q['b2'] + 8, -8, .2, .9); hooves(Q['b3'] + 2, Q['b4'], -7); lay('new/charge_1', Q['b3'] + 8, -10, -.2); lay('new/horse_neigh_2', Q['b3'] + 18, -18, .4)
    [lay(f'new/shoot_{k % 6 + 1}', Q['b4'] + 12 + 1.5 * k, -13 - r.uniform(0, 4), r.uniform(-.8, .8), r.uniform(.9, 1.1)) for k in range(18)]; [(lay(f'new/creak_{k + 1}', Q['b4'] + d, -11, -.4 + .3 * k, .7), lay(f'new/ballstone_{k + 1}', Q['b4'] + d + 22, -10, .5, .7)) for k, d in enumerate((0, 10, 18))]; [lay(f'new/arrowwall_{k % 5 + 1}', Q['b4'] + 30 + 3 * k, -16, .4) for k in range(7)]
    gunfire(Q['b5'] + 2, 24, 2.5, -8, False); gunfire(Q['b5'] + 26, 24, 2.5, -8, False); gunfire(Q['b5'] + 50, 24, 2.5, -7, False); lay('new/cannon_1', Q['b6'], -2, -.3, .85); [lay(f'new/cannon_{k % 4 + 1}', Q['b6'] + d, -6, -.3 + .1 * k, .9) for k, d in enumerate((2, 5, 7, 9, 13))]; lay('new/collapse_1', Q['b6'] + 16, -1, .3, .75, .08); lay('new/collapse_3', Q['b6'] + 26, -5, .35, .8); lay('new/collapse_4', Q['b6'] + 44, -9, .3, .9); air('new/battle_1', Q['b3'], Q['a8'], -26, 0, .4, .3, 5)
    rush(Q['b7'] - 4, 1.3, .6, -13, -.3, .3, 110, 3000, 12); lay('new/cannon_1', Q['a8'] + 29, -6, -.3, .9); lay('new/cannon_2', Q['a8'] + 37, -8, -.1, .95); lay('new/ballstone_2', Q['a8'] + 42, -8, .3, .8); feet(Q['a8'] + 10, Q['m1'], -17)
    lay('new/treefall_1', Q['m1'], -11, .3); lay('new/chop_3', Q['m1'] + 8, -12, .2); lay('new/built_2', Q['m2'] + 2, -9, 0, .9); lay('new/hammer_2', Q['m2'] + 8, -14, -.3); lay('new/ageup_1', Q['m3'], -13, 0); feet(Q['m4'], Q['m5'], -9, 6); hooves(Q['m5'], Q['m6'], -7, 5); lay('new/sword_2', Q['m5'] + 4, -11, .2); lay('new/charge_2', Q['m5'], -12, -.2)
    trumpet(Q['m6'] + 1, -8, -.1, .92); lay('new/wounded_1', Q['m6'] + 6, -17, .2); lay('new/cannon_4', Q['m7'] + 2, -3, -.3, .85); lay('new/collapse_1', Q['m7'] + 12, -3, .3, .8); lay('new/collapse_3', Q['m7'] + 20, -8, .3, .9); air('new/battle_2', Q['m8'], Q['r2'], -16, 0, .1, .1, 9); [lay(f'new/sword_{k + 1}', Q['m8'] + 4 * k, -14, .3 * (-1) ** k) for k in range(5)]
    for k in range(5): sand(Q[f'r{k + 2}'], -11 + .5 * k, 50 + k, .8)
    feet(Q['r2'] + 4, Q['r4'], -16); lay('elephant_rumble_2', Q['r2'] + 10, -15, -.3, .9); hooves(Q['r4'], Q['r5'], -11); lay('new/gate_open_2', Q['r5'] + 2, -16, -.2, .8); hooves(Q['r6'], Q['c3'], -9)
    hooves(Q['c3'], Q['hush'], -6, 5); hooves(Q['c3'] + 30, Q['hush'], -6, 4); lay('new/charge_1', Q['c3'] + 6, -9, -.4); lay('new/charge_3', Q['c3'] + 30, -9, .4); lay('new/charge_2', Q['c3'] + 62, -7, 0); lay('new/horse_neigh_4', Q['c3'] + 42, -16, .4)
    blow(Q['c4'], 1, 1); lay('new/collapse_2', Q['c4'] + .5, -6, 0, .8); [lay(f'new/{n}_{k % 4 + 1}', Q['c4'] + k * 1.7, -9 - .4 * k, r.uniform(-.7, .7), r.uniform(.85, 1.1)) for k, n in enumerate(('shield', 'spear', 'sword', 'shield', 'horsefall', 'sword', 'spear', 'shield', 'sword', 'stab', 'sword', 'shield'))]; air('new/battle_1', Q['c4'], Q['title'], -18, 0, .05, 1.2, 9); sand(Q['c4'], -8, 60, 1.2)
    air('wind_2', Q['title'], Q['studio'], -30, -.3, .3, .5, 1); feet(Q['title'] + 2, Q['cta'], -15); lay('new/charge_2', Q['title'] + 4, -12, .3); sand(Q['studio'] + 1, -10, 40, 1.1)
elif CUT == 'cut8o':
    air('wind_1', 0, Q['hush2'], -26, -.3, .5, .05, 1); feet(20, Q['p2b'], -16); lay('horse_snort_1', 30, -20, .3); trumpet(Q['p2b'] + 2, -10, .2, .92); air('new/battle_1', Q['p2b'], Q['hush2'], -18, 0, .2, .03, 5)
    trumpet(Q['p3a'] + 14, -7, .1, .88); air('new/battle_1', Q['p3a'], Q['p3b'], -20, 0, .1, .1, 9); feet(Q['p3b'], Q['p3c'], -13); hooves(Q['p3c'], Q['title3'], -6, 5); lay('new/charge_1', Q['p3c'] + 6, -10, -.4); lay('new/charge_3', Q['p3c'] + 50, -9, .4)
    hooves(Q['p4a'], Q['p4b'], -11); lay('new/gate_open_2', Q['p4b'] + 2, -16, -.2, .8); feet(Q['p4b'], Q['p4c'], -14); lay('new/cannon_1', Q['p4c'] + 29, -6, -.3, .9); lay('new/cannon_2', Q['p4c'] + 37, -8, -.1, .95)
    a = Q['p5a']; air('wind_1', a, Q['p5c'] + 30, -30, -.3, .6, .5, 4); [lay(f'new/chop_{k + 1}', f, -5 - 2 * k, .15, .95) for k, f in enumerate((a + 12, a + 36))]; lay('new/treefall_2', a + 54, -9, .1, .95); lay('new/bringstone_2', Q['p5b'] + 20, -15, .3); [lay(f'new/built_{k + 2}', Q['p5c'] + 48 * k + 5, -11 + k, .2 * (-1) ** k, .8) for k in range(3)]; air('market_1', Q['p5c'] + 48, Q['title5'], -26, .1, .8, .1, 4)
    for k in range(2, 6): sand(Q[f'title{k}'], -10, 70 + k, 1.1)
else:
    air('fire_1', 8, 60, -25, .35, .2, .6, 6); lay('gate_open_1', 20, -12, 0, .62); lay('new/gate_open_1', 20, -11, .05, .7); rush(40, .7, .9, -19, -.3, .3, 160, 4200, 7); air('market_1', 42, 120, -31, .1, .5, .2, 4); lay('parakeet_1', 58, -28, .6)
    for k, f in enumerate((76, 93, 110)): lay(f'new/tread_{k + 1}', f, -13, .05, .7)
    trumpet(90, -15, .3, 1.); air('wind_1', 120, 168, -26, -.3, .05, .1, 1); air('crickets_1', 122, 168, -42, .4, .1, .1, 3); hooves(168, 234, -9); air('rain_gust_1', 168, 294, -23, -.35, .05, .1, 6); air('rain_patter_1', 168, 294, -25, .35, .05, .1, 6); lay('thunder_near_1', 169, -6, .2, .9, .1); lay('thunder_near_2', 245, -3, .2, 1., .24); lay('thunder_3', 274, -11, -.2, .9); feet(238, 294, -11, 7); lay('new/horse_neigh_2', 186, -19, -.3)
    air('fire_1', 294, 372, -26, .35, .1, .2, 6); air('night_forest_1', 294, 372, -42, -.3, .1, .2, 2); rush(330, .6, .5, -22, -.5, .5, 120, 2200, 12)
    feet(378, 462, -13, 6); air('wind_2', 372, 510, -31, .2, .3, .1, 3)
    for k, f in enumerate(range(390, 462, 12)): lay(f'new/tread_{k % 5 + 1}', f, -15 + k, (-.5, .5)[k % 2], .5)
    lay('elephant_rumble_1', 420, -13, .3, .8); sand(510, -9, 2, 1.1); sand(548, -20, 3)
    rush(553, .3, .4, -22, -.3, .3, 300, 5200, 8); ink(569, 2, -17); ink(580, 5); lay('new/place_1', 572, -10, -.2, .7); lay('new/place_2', 608, -8, .1, .6); hooves(582, 612, -22)
    for k, f in enumerate((626, 638, 650, 662)): lay(f'new/tread_{k + 1}', f, -6, .1, .6)
    trumpet(626, -5, -.2, .88); lay('new/charge_1', 632, -11, .2); hooves(672, 720, -6); lay('new/charge_2', 674, -9, -.2); lay('new/horse_neigh_1', 680, -18, -.3)
    for k, f in enumerate((684, 692, 701, 712)): lay(f'new/sword_{k + 1}', f, -12, .3 * (-1) ** k)
    sand(720, -11, 4); air('new/battle_1', 732, 774, -23, 0, .05, .1, 5); hooves(734, 770, -14); lay('click_1', 800, -11, .2, .8); lay('click_2', 805, -13, -.3, .8); gunfire(819, 30, 3.5, -7); gunfire(842, 30, 3., -7); lay('new/charge_3', 848, -9, -.3); air('new/battle_1', 820, 936, -22, 0, .2, .2, 9); sand(876, -11, 5); lay('new/cannon_1', 888, -6, 0, .9); lay('new/collapse_2', 889, -6, .3, .95); hooves(892, 934, -13); lay('new/charge_1', 896, -11, .2)
    lay('new/shield_1', 942, -15, .3, .8); lay('pick_1', 950, -20, .3, .6); grind(996, .74); breach(1014); lay('new/charge_1', 1052, -11, .3, .95); lay('new/charge_3', 1066, -12, -.3, .95)
    for k, h in enumerate(HIT): sand(h, -10 + .5 * k, 20 + k, .8)
    lay('new/clothfall_2', 1196, -11, .15, 1.25); air('wind_2', 1194, 1428, -30, -.3, .2, .5, 1); feet(1230, 1278, -14); feet(1340, 1420, -15); lay('new/charge_2', 1232, -12, .3); lay('new/charge_2', 1340, -12, -.3); sand(1495, -10, 40, 1.1)
# ---------------------------------------------------------------- the open land answers; then the silences
n = N; FN = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(FN, 1 / SR); h = np.fft.rfft(ir, FN) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, FN) ** 2).sum()); fx[c] += .40 * np.fft.irfft(np.fft.rfft(fx[c], FN) * h, FN)[:n]
T = np.arange(N) / SR * 24; m *= np.interp(T, LEV, LVL); bq = lambda x, lo, hi, g: x + g * sosfiltfilt(butter(1, [lo, hi], 'band', fs=SR, output='sos'), x); m = bq(m, 24, 60, -.42); m = bq(m, 250, 5200, 1.0); m = bq(m, 2200, 9000, .7); m = np.tanh(m / 2.2) * 2.2
for a, b, c_, d in MUTE: m *= np.interp(T, [a, b, c_, d], [1, 0, 0, 1])
wall = A[{'cut8': 'hush', 'cut8o': 'hush2'}.get(CUT, 'crack')][0]; fx *= np.interp(T, [wall - .6, wall, wall + .4, END], [1, .5, 1, 1]); fade = np.interp(T, [0, 4, END - 9, END - 1], [0, 1, .6, 0]); m *= fade; fx *= fade
# ---------------------------------------------------------------- voices
def polish(y, who):      # near and natural: no rumble, a little clarity, calm loudness; nothing is made deeper
    f = lambda a, b, x: sosfiltfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x); y = f(70, 15000, y); y = y + (.35 if who == 'me' else .15) * f(2400, 6500, y); e = np.sqrt(np.convolve(y * y, np.ones(2400) / 2400, 'same')) + 1e-5; y = y * (e / e.max() + .08) ** -.22; y = y / np.sqrt((y[np.abs(y) > .05 * np.abs(y).max()] ** 2).mean()) * .16; y[:240] *= np.linspace(0, 1, 240); y[-1900:] *= np.linspace(1, 0, 1900); return y
vo = np.zeros(N); where = []
for who, k, f in SAY:
    sr, y = wavfile.read(f'{VO}/{who}/{k}.wav'); y = (y / 32768. if y.dtype == np.int16 else y).astype(float); y = polish(resample_poly(y, SR, sr), who); i = int(f / 24 * SR); y = y[:N - i]; vo[i:i + len(y)] += y; where.append((json.load(open(f'{VO}/{who}/{k}.json'))['text'], f, f + len(y) / SR * 24, who)); print('%-54s %4d to %6.1f   %6.2f s' % (where[-1][0], f, where[-1][2], f / 24))
bad = [(a[0], round(a[2]), b[0], b[1]) for a, b in zip(where, where[1:]) if a[2] > b[1] - 2]; print('LINES MEET', bad) if bad else print('no lines meet')
ec = np.zeros(N); [ec.__setitem__(slice(q, None), ec[q:] + sosfiltfilt(butter(1, [300, 3000], 'band', fs=SR, output='sos'), vo)[:-q] * g) for dl, g in ((.083, .12), (.171, .07), (.29, .04)) for q in (int(dl * SR),)]
ref = np.percentile(np.abs(m), 99.9); m = m / ref * .58; fx = fx * .62; vo = np.stack([vo + ec, vo + np.roll(ec, int(.011 * SR))])
bp = butter(2, [200, 4000], 'band', fs=SR, output='sos'); pw = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12); dip = np.zeros(N); lv = np.ones(N); P0 = {}
for w, a, b, who in where: g = np.clip(8. - (pw(vo, a, b) - pw(m + fx, a, b)), -5, 2.5); lv[int((a - 1) / 24 * SR):int((b + 9) / 24 * SR)] = 10 ** (g / 20)
vo = vo * uniform_filter1d(lv, 400)
for w, a, b, who in where: need = float(np.clip(13. - (pw(vo, a, b) - pw(m + fx, a, b)), 2., 14.)); dip = np.maximum(dip, need * np.interp(T, [a - 7, a - 1, b, b + 10], [0, 1, 1, 0]))
dip = uniform_filter1d(dip, int(.12 * SR)); m = m * 10 ** (-dip / 20); fx = fx * 10 ** (-dip / 20); ck = np.zeros((2, N)); K_ = mouse() * .62
for f in CLICK: i = int(f / 24 * SR); ck[:, i:i + len(K_)] += K_; w = np.interp(T, [f - 1, f, f + 3, f + 7], [1, .45, .45, 1]); m *= w; fx *= w
def limit(x, top=.80, w=.004): pk = np.abs(resample_poly(x, 4, 1, axis=1)).reshape(2, -1, 4).max((0, 2)); g = np.minimum(1, top / np.maximum(pk, 1e-9)); k = int(w * SR); g = minimum_filter1d(g, 2 * k + 1); return uniform_filter1d(g, k)
G = float(os.environ.get('GAIN', 1.25)); x = (m + fx + vo + ck) * G; g = limit(x); print('limiter: at most %.1f dB, over 3 dB for %.2f s' % (-20 * np.log10(g.min()), (g < .708).mean() * N / SR))
for w, a, b, who in where: print('%5.1f dB over the rest: %s' % (pw(vo, a, b) - pw(m + fx, a, b), w))
for n_, y in (('music', m), ('effects', fx), ('voice', vo), ('clicks', ck), ('mix', m + fx + vo + ck)): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{OUT}/{n_}.wav'], input=(y * G * g).T.astype('<f4').tobytes(), check=True)
