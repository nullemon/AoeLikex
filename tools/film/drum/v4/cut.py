"""The plan of "The Wall", trailer version 4: one table for the picture (pictures.py), the sound (sound.py) and the report. f = picture of the film, 24 a second.
The beat is 12 pictures; beat b stands on picture 42 + 12 b (the second blow on the wall is beat 0)."""
K = 'docs/trailers/drum/kit/'; M = 'docs/film/intro-mend/'; WG = 'colorbalance=rs=.02:bs=-.03:rm=.03:bm=-.05:rh=.03:bh=-.06,'
END = 1284; F0 = 42
beat = lambda f: (f - F0) / 12
at = lambda b: F0 + 12 * b
# first picture in the film, one after the last, file, first picture in the file, filter ('' none); file None = black; '@name' = a transition
SEG = [(0, 42, K + '09.mp4', 0, ''), (42, 78, None, 0, ''), (78, 182, K + '01.mp4', 142, ''), (182, 214, K + 'between/T1.mp4', 0, ''), (214, 336, M + 'gate-whole-clouds.mp4', 22, WG), (336, 374, '@T2', 0, ''),
 (374, 392, K + 'E.mp4', 32, WG), (392, 430, '@T3', 0, ''), (430, 528, M + 'intro-new.mp4', 736, ''), (528, 548, '@T4', 0, ''), (548, 588, M + 'intro-new.mp4', 344, ''), (588, 628, '@T5', 0, ''), (628, 678, K + '03m.mp4', 48, ''),
 (678, 719, K + '04w.mp4', 0, ''), (719, 733, K + 'between/T7.mp4', 0, ''), (733, 762, K + '05w.mp4', 7, ''), (762, 786, K + '06.mp4', 14, ''), (786, 810, K + '07n.mp4', 1, ''), (810, 822, K + '05w.mp4', 48, ''), (822, 846, K + '07n.mp4', 48, ''),
 (846, 870, K + '08m.mp4', 0, ''), (870, 948, K + '09.mp4', 42, ''), (948, 966, None, 0, ''), (966, 1002, K + '12.mp4', 0, ''), (1002, 1038, K + '11m.mp4', 0, ''),      # never two flags one after the other: wall, black, flag, last stroke, land, with plain cuts
 (1038, 1206, K + '13-without-letters.mp4', 0, ''), (1206, END, None, 0, '')]
# the functions of trans.py with the scenes moved nearer: name -> (scene: its place in the time of trans.py), film = that time + d
TRANS = dict(T2=(dict(C=280), -88), T3=(dict(E=442), -100), T4=(dict(N=520, S=600), -106), T5=(dict(S=630, A=716), -136))
