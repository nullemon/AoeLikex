"""The music of the second teaser: tunes, instruments and hands of the game's own composing file (tools/music/compose.py, by calculation, no recordings), set to the cut of this film.
    python3 score.py out.f32      48000 stereo float. A beat is 0.5 s = 30 pictures. Beats below are beats of the film (see CUT in cut.py)."""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.environ.get('AOI', HERE + '/../../next76'), 'tools', 'music'))
import compose as C
from compose import Song, SA, TUNE, REPLY, MODES, _
END = 141
H = [(0, .75), (0, .25), (2, .5), (3, .5), (4, 1.5, 'shake'), (3, .5), (4, .5), (6, .5), (4, .5), (3, .5), (2, 1), (3, 1, 'kan'), (0, .75), (0, .25), (2, .5), (3, .5), (4, 1), (6, 1), (7, 2.5, 'shake'), (6, .5), (4, 1)]   # "banners", its first and second line
K = [(7, .75), (7, .25), (8, .5), (7, .5), (6, 1.5, 'shake'), (4, .5), (6, .5), (4, .5), (3, .5), (2, .5), (3, 1), (4, 1, 'kan'), (2, .75), (3, .25), (4, .5), (3, .5), (2, .5), (1, .5), (-1, 1), (0, 3.5, 'glide'), (_, .5)]
s = Song('dawn', .5, END, 52, .42); s.drum = .62; mode = lambda m: setattr(s, 'm', MODES[m])
hit = lambda b, v=1., t=1.: (s.put(s.war(1.2), b, .95 * v, -.05, 1.3, 0), s.put(s.war(.9), b, .5 * v, .15, 1., 0), s.put(s.hand('X'), b, .5 * v, 0, .8, 0), s.put(s.tala(), b, 1.0 * t, .3, 1.3, 0))
def roll(a, b, v0, v1, step=.25): [s.put(s.war(1.1 if k % 4 else .9), a + k * step, v0 + (v1 - v0) * k / ((b - a) / step), .1 * (-1) ** k, .9) for k in range(int((b - a) / step))]
# ---- 0: the river. One flute, the drone, a trumpet far away
s.drone(0, 14, 7, .34); s.put(s.horn(SA * 1.5, 4.2, .3, 2.2), .4, .15, -.5, 2.4)
s.sing([(3, 1.5), (4, .75), (5, 3, 'shake'), (4, 1.5), (3, .75), (4, 3), (3, 1), (2, 1.5, 'glide')], 1, .46, .12); s.harp('0 . 2 . 3 . 5 .', 8, .26, dur=3.4, step=.5); s.put(s.war(1.2), 8, .20, 0, 1.6)
# ---- 14: the village grows. With every age one voice more on the same tune
mode('plain'); riff = '0 0 4 0 3 0 2 1'; s.drone(14, 34, 4, .30)
for b in range(14, 34, 4): s.harp(riff if b % 8 == 6 else '0 0 4 0 6 4 3 2', b, .36, .28, SA / 2, 1.2)
s.put(s.war(1.1), 14, .34, 0, 1.4, 0); s.put(s.tala(), 14, .5, .3); s.beats('D...N..tG...N.t.', 14, 20, .42, .4); s.beats('D.t.N.tt G.t.NtN.', 20, 28, .54); s.beats('D.tTN.tt G.tTN.TT', 28, 34, .60)
s.follow(H, 18, .46, busy=False); s.sing(H, 18, .40, .2); hN = lambda a, b, L=H: [q for q, t in zip(L, np.cumsum([0] + [q[1] for q in L])) if a <= t < b]
s.sung(hN(6, 16), 24, .42, 'men', 'a', 0, 7); s.blow(hN(10, 16), 28, .24); s.sung(hN(10, 16), 28, .34, 'women', 'a', 1)
for b, v in ((20, .5), (24, .65), (28, .85)): hit(b, v, v)
s.pound(24, 34, ((0, 1, 1), (1.5, .55, 0), (2, .8, 1), (3.5, .55, 0)), .42)
# ---- 34: work and market, the second line, light; it comes home at 50
s.sung(K, 34, .44, 'women', 'a', 1, 6); s.sing(K, 34, .48, .2); s.follow(K, 34, .34, busy=False); s.sung(K, 34, .28, 'men', 'a', 0); s.put(s.tala(), 34, .7, .3)
for b in range(34, 50, 4): s.harp(riff if b % 8 == 2 else '0 0 4 0 6 4 3 2', b, .34, .28, SA / 2, 1.2); s.put(s.tala(b % 8 == 2), b, .45, .42)
s.beats('D.t.N.tt G.t.NtN.', 34, 46, .52); s.beats('D.tTN.tt', 46, 50, .5); s.pound(42, 50, ((0, 1, 1), (2, .7, 1)), .42); hit(46, .5, .6); s.blow(K[-9:], 42, .18); s.harp('0+4+7', 50, .36, dur=4)
# ---- 52: nothing but the conch (laid by cut.py). 56: the host
mode('dread'); hit(56, .55, .0)
for b in range(56, 72, 2): s.put(s.war(1.25), b, .34 + .022 * (b - 56), -.05, 1.3); s.put(s.war(1.35), b + .5, .20 + .015 * (b - 56), .05, 1.3)
s.put(s.horn(SA / 2, 4.8, .35, 1.6), 56, .30, -.4, 2.); s.put(s.horn(SA * 16 / 15 / 2, 4.2, .4, 1.4), 64, .30, .4, 2.); s.put(s.pluck(SA / 2, 6, .7), 56, .4, -.2); s.put(s.pluck(SA / 2 * 16 / 15, 5, .7), 60, .3, .2); s.put(s.pluck(SA / 2, 6, .7), 64, .4, -.2)
s.sung([(0, 7.5), (_, .5), (1, 7.5), (_, 0)], 58, .30, 'men', 'o', 0, 7)
s.beats('t...t.t.D...t.T.', 64, 70, .45, .6); s.beats('X.tTN.tT D.D.NtTt', 66, 74, .52, .3); s.pound(66, 74, ((0, 1, 1), (1.5, .6, 0), (2, .9, 1), (3, .5, 0), (3.5, .6, 0)), .52)
for b in (66, 70): s.put(s.tala(), b, .7, .3); s.harp('0 0 1 0 3 2 1 2', b, .36, -.3, SA / 2, 1.)
s.blow([(4, 1.5), (4, .5), (5, 2), (4, 1.5), (4, .5), (7, 1.9)], 66, .20); roll(72, 74, .16, .5); hit(74, .8, .5)
# ---- 74 to 78: both lines stand. A voice, one drum like a heart
s.put(s.war(1.35), 75, .16, 0, 1.2); s.put(s.war(1.35), 77, .12, 0, 1.2)
# ---- 78: the battle
mode('plain'); hit(78, 1.1, 1.1); hit(82, .7, .9); hit(86, .7, .9); hit(88, .9, 1.); g, h = 'X.tTN.tT D.D.NtTt', 'D.DtNtTt G.tTX.TT'
s.beats(g, 78, 86, .66); s.beats(h, 86, 92, .70); s.beats('X.X.X.TT', 92, 94, .74); s.pound(78, 94, ((0, 1.1, 1), (.75, .55, 0), (1.5, .7, 1), (2.5, .85, 1), (3, .5, 0), (3.5, .6, 0)), .62)
for b in np.arange(78, 94, 1.): s.put(s.rim(), b + .5, .30, .3, .4)
for i, b in enumerate(range(78, 94, 4)): s.harp(('0 0 2 0 4 0 3 2', '6 4 6 3 4 2 0 .')[i % 2], b, .40, -.3, SA / 2, 1.); s.put(s.tala(), b, .6, .42)
s.blow(H, 78, .28); s.sung(H, 78, .50, 'men', 'a', 0, 7); s.follow(H, 78, .30, busy=False)
# ---- 94: the storm. Half as fast, twice as wide
hit(94, 1.1, 1.2); D = [(4, 3, 'shake'), (6, 1), (7, 3, 'sway'), (8, 1), (9, 2, 'shake'), (8, 1), (7, 1), (6, 2), (7, 1.8), (_, .2)]
s.sung(D, 94, .50, 'women', 'a', 1, 6); s.sing(D, 94, .36, .25); s.sung([(0, 3.8), (_, .2), (0, 3.8), (_, .2), (-1, 3.8), (_, .2), (0, 3.8), (_, .2)], 94, .46, 'men', 'o', 0, 7); s.blow([(0, 3.8), (_, .2), (0, 3.8), (_, .2), (-1, 3.8), (_, .2), (4, 3.6)], 94, .20)
s.pound(94, 106, ((0, 1.2, 1), (2, .7, 1), (3.5, .6, 0)), .66); s.beats('D...N.t.G...N..t', 94, 102, .5); s.beats('D.tTN.tt G.tTN.TT', 102, 110, .62, .3); hit(98, .8, 1.); hit(102, .8, .9); hit(106, .9, .9); roll(106, 110, .18, .62)
for b in range(94, 110, 4): s.harp('0 4 7 4 0 4 6 4', b, .32, .28, SA / 2, 1.6)
# ---- 110: three names, three strokes, three beats each. 119: the last name, and then the music leaves
fall = [(4, .5), (6, .5), (4, .5), (3, .5), (2, .5), (3, .5)]
for k in range(3): b = 110 + 3 * k; hit(b, 1., 1.1); s.blow(fall, b, .22 + .03 * k); s.sung(fall, b, .44, 'men', 'a', 0, 7); s.follow(fall, b, .36, busy=False); s.pound(b, b + 3, ((1, .6, 1), (1.5, .5, 0), (2, .8, 1), (2.5, .6, 0)), .55)
hit(119, 1.05, 1.1); s.sung([(0, 3)], 119, .42, 'men', 'o', 0, 7); s.put(s.pluck(SA / 2, 6, .7), 119, .5, 0); s.put(s.pluck(SA / 2, 5, .6), 125, .20, 0)
# ---- 132: the title
hit(132, 1.35, 1.4); s.blow([(0, 5)], 132, .34); s.blow([(4, 5)], 132, .24); s.blow([(7, 4.6)], 132, .16); s.sung([(0, 5.5)], 132, .52, 'men', 'a', 0, 7); s.sung([(4, 5.5)], 132, .36, 'women', 'a', 0, 6); s.harp('0+4+7', 132, .55, dur=5); s.put(s.war(1.2), 134, .5, 0, 1.2); s.put(s.war(1.2), 136, .34, 0, 1.2)
s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 3.6, 'meend')], 135, .36, .15)
x = s.finish()[:, :int((END * .5 + 1) * C.SR)]
# the pauses are real ones: what still rings is led down
t = np.arange(x.shape[1]) / C.SR; q = np.interp(t, [0, 26, 26.5, 27.9, 28, 37.05, 37.6, 38.98, 39, 59.5, 61.5, 64.6, 65.4, 65.97, 66, 99], [1, 1, .22, .10, 1, 1, .30, .22, 1, 1, .30, .16, 0, 0, 1, 1]); x = x * q
x /= np.abs(x).max(); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .4 * np.tanh((np.abs(x) - .5) / .4)), x)
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(C.SR), '-ac', '2', '-i', '-', '-ar', '48000', '-f', 'f32le', sys.argv[1]], input=x.T.astype('<f4').tobytes(), check=True)
