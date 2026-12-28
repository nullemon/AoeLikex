"""The music of the feature film (76 s): instruments and hands of the game's own composing file (tools/music/compose.py, by calculation, no recordings), tune "TUNE"/"REPLY" of that file, newly set to this cut.
    python3 score.py out.f32      48000 stereo float. A beat is 0.5 s = 30 pictures; the numbers are beats of the film (CUT in cut.py)."""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.environ.get('AOI', '/home/user/AoeLikex'), 'tools', 'music'))
import compose as C
from compose import Song, SA, TUNE, REPLY, MODES, _
END = 152
s = Song('home', .5, END, 31, .42); s.drum = .62; mode = lambda m: setattr(s, 'm', MODES[m])
hit = lambda b, v=1., t=1.: (s.put(s.war(1.2), b, .95 * v, -.05, 1.3, 0), s.put(s.war(.9), b, .5 * v, .15, 1., 0), s.put(s.tala(), b, 1.0 * t, .3, 1.3, 0))
def roll(a, b, v0, v1, step=.25): [s.put(s.war(1.1 if k % 4 else .9), a + k * step, v0 + (v1 - v0) * k / ((b - a) / step), .1 * (-1) ** k, .9) for k in range(int((b - a) / step))]
RIFF, RIFF2 = '0 . 4 . 3 . 2 4', '0 4 7 4 6 4 3 2'
# ---- 0: moss. One harp, single drops, a flute; 13: the clouds; 15 to 25: the rain, only the drone, low voices, a few notes
s.drone(0, 30, 6, .30); s.put(s.tala(), 0, .55, .3); s.harp('0 . 4 . 3 . 5 . 4 . 3 . 2 .', 0, .40, dur=3.2, step=1); s.harp('7 9 7 6 5 4', 6.5, .22, .3, dur=2.6, step=.5)
s.sing(TUNE[:6], 2, .42, .14); s.put(s.war(1.3), 13, .30, 0, 1.6); s.sung([(0, 5), (_, .5), (1, 4.5), (_, 0)], 14, .30, 'men', 'o', 0, 7)
s.harp('9 . 7 . . 8 . 5 . 7 . . 6 . 4 . 7 . 5 .', 15, .20, .35, dur=2.2, step=.5); s.sung([(4, 3, 'shake'), (3, 2)], 19, .24, 'women', 'a', 1); s.sing([(3, 1.5), (4, .5), (5, 2.5, 'shake')], 25.5, .40, .18); roll(28.5, 30, .10, .30)
# ---- 30: the year: rice, grass, animals. The whole tune, hands on the small drums
s.drone(30, 81, 6, .26); hit(30, .5, .8)
for b in range(30, 78, 4): s.harp(RIFF if b % 8 == 6 else RIFF2, b, .32, .28, SA / 2, 1.2)
s.beats('D...N..tG...N.t.', 30, 39, .46, .3); s.beats('D.t.N.tt G.t.NtN.', 39, 61, .54); s.follow(TUNE, 30, .44, busy=False); s.sing(TUNE, 30, .46, .2)
s.put(s.tala(), 39, .6, .3); s.pound(39, 47, ((0, 1, 1), (1.5, .5, 0), (2, .7, 1)), .34)
s.follow(REPLY, 47, .40, busy=False); s.sing(REPLY, 47, .46, .2); s.sung(REPLY[:5], 47, .22, 'women', 'a', 1); [s.put(s.tala(), b, .5, .3) for b in (47, 53, 57)]
# ---- 61: the hall rises; 69, 73, 77: the ages. With every age one voice more
hit(61, .6, .7); s.beats('D.t.N.tt G.t.NtN.', 61, 69, .56, .2); s.beats('D.tTN.tt G.tTN.TT', 69, 81, .62); s.follow(TUNE, 61, .44, busy=False); s.sing(TUNE, 61, .40, .2)
for b, v in ((69, .75), (73, .85), (77, 1.)): hit(b, v, v)
s.pound(69, 81, ((0, 1, 1), (1.5, .55, 0), (2, .8, 1), (3.5, .55, 0)), .44); s.sung([(0, 3.8), (_, .2), (2, 3.8), (_, .2), (4, 3.6)], 69, .40, 'men', 'a', 0, 7); s.sung([(4, 3.8), (_, .2), (6, 3.6)], 73, .32, 'women', 'a', 1); s.blow([(4, 2), (6, 2)], 77, .22); roll(79.5, 81, .15, .45)
# ---- 81: the army; 90: the gate; 99: the king. In the scale with the soft third
mode('plain'); hit(81, 1., 1.); s.beats('X.tTN.tT D.D.NtTt', 81, 99, .62, .1); s.pound(81, 99, ((0, 1.05, 1), (.75, .5, 0), (1.5, .7, 1), (2.5, .85, 1), (3.5, .6, 0)), .56)
W = [(0, 1), (0, .5), (2, .5), (3, 2, 'shake'), (4, 1), (3, .5), (2, .5), (0, 3)]; s.blow(W, 81, .24); s.sung(W, 81, .40, 'men', 'a', 0, 7); s.follow(W, 81, .30, busy=False)
W2 = [(4, 1), (4, .5), (6, .5), (7, 2, 'shake'), (6, 1), (4, .5), (3, .5), (4, 3)]; hit(90, 1., 1.1); s.blow(W2, 90, .26); s.sung(W2, 90, .46, 'men', 'a', 0, 7); s.follow(W2, 90, .34, busy=False); hit(97.2, .8, .0)
for i, b in enumerate(range(81, 105, 4)): s.harp(('0 0 2 0 4 0 3 2', '6 4 6 3 4 2 0 .')[i % 2], b, .36, -.3, SA / 2, 1.); s.put(s.tala(), b, .5, .42)
hit(99, 1.1, 1.2); s.beats('D.DtNtTt G.tTX.TT', 99, 107, .64); s.pound(99, 106, ((0, 1.2, 1), (1, .5, 0), (2, .9, 1), (3, .7, 0)), .62); s.sung([(7, 3.5, 'shake'), (6, .5), (4, 3)], 99, .46, 'women', 'a', 0, 6); s.blow([(0, 3.8), (_, .2), (4, 3)], 99, .24)
# ---- 107: the page. One string, one flute, no drum
hit(107, .7, .9); s.drone(107, 122, 6, .22); s.harp('0 . 3 . 4 . 2 . 3 . 0 .', 108, .30, dur=3.4, step=1); s.sing([(4, 2, 'shake'), (3, 1), (2, 1), (3, 1, 'kan'), (0, 3.5, 'meend')], 111, .40, .15)
# ---- 122: the fire, low; 133: they build again, and the light scale comes back
s.put(s.war(1.35), 122, .55, 0, 1.5); s.put(s.horn(SA / 2, 4.2, .3, 1.6), 122, .24, -.3, 2.); [s.put(s.war(1.3), b, .24, 0, 1.2) for b in (124, 125.5)]; s.put(s.war(1.3), 126.8, .7, 0, 1.5); s.sung([(0, 4), (_, 0)], 127, .30, 'men', 'o', 0, 7)
mode('home'); s.drone(129, 145, 6, .28); s.sing([(3, 1.5), (4, .5), (5, 2, 'shake')], 129.5, .40, .18); s.beats('D.t.N.tt G.t.NtN.', 133, 145, .52, .3); s.pound(133, 145, ((0, 1, 1), (2, .7, 1)), .36)
for b in range(133, 145, 4): s.harp(RIFF2, b, .34, .28, SA / 2, 1.2)
s.follow(REPLY[:9], 134, .42, busy=False); s.sing(REPLY[:9], 134, .44, .2); s.put(s.tala(), 137, .7, .3); s.sung(REPLY[3:9], 138, .28, 'women', 'a', 1); roll(143.5, 145, .16, .5)
# ---- 145: the title
hit(145, 1.2, 1.3); s.blow([(0, 5)], 145, .28); s.blow([(4, 5)], 145, .20); s.sung([(0, 5.5)], 145, .48, 'men', 'a', 0, 7); s.sung([(4, 5.5)], 145, .34, 'women', 'a', 0, 6); s.harp('0+4+7', 145, .55, dur=5); s.put(s.war(1.2), 147, .4, 0, 1.2); s.sing([(4, 1, 'kan'), (3, .5), (2, .5), (0, 3, 'meend')], 147, .32, .15)
x = s.finish()[:, :int((END * .5 + 1) * C.SR)]; x /= np.abs(x).max(); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .4 * np.tanh((np.abs(x) - .5) / .4)), x)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(C.SR), '-ac', '2', '-i', '-', '-ar', '48000', '-f', 'f32le', sys.argv[1]], input=x.T.astype('<f4').tobytes(), check=True)
