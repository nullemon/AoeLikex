# where things stand in each picture (read by keyart.py)
AIR = dict(far=2600., mist=.0035, high=9., foot=0., low=(1.10, .72, .36), mid=(.80, .56, .36), top=(.42, .33, .27), glow=1.5, disc=0, cloud=.45, start=6., mistcol=(1., .90, .76))
LAMPS = [(260, (1, .84, .66), (5, 9, 3.5), (0, 1, 2.4), 3.5, False)]
WISP = [(0, -26, -.4, 90, 5, .45), (20, -60, -1, 160, 9, .5), (-30, -120, -2, 260, 16, .5)]
GROVES = [(60, -75, 16, 6, {'banyan': 2, 'neem': 3}, 1.), (-70, -95, 20, 7, {'neem': 3, 'mango': 2, 'palmyra': 2}, 1.), (30, -160, 30, 9, {'neem': 3, 'palash': 1}, 1.)]
BASE = dict(size=(1600, 900), eye=(1.2, 8.6, .85), aim=(.1, 0, 2.55), lens=32, yaw=68, step=.35, fort=(120., -560., -10., 200., 1.15), sun=(.88, .10, .30), lamps=LAMPS, wisps=WISP, groves=GROVES)
LAYOUTS['a'] = BASE
LAYOUTS['clay'] = dict(BASE, fort=None)
# three first tries: a straight at us, b three quarters with the fort at the left, c very low and near, the fort small and high between
LAYOUTS['a'] = dict(BASE, eye=(.5, 6.6, .75), aim=(.35, 0, 2.35), lens=27, yaw=84, fort=(150., -620., -8., 200., 1.15))
LAYOUTS['b'] = dict(BASE, eye=(1.6, 7.4, .95), aim=(1.45, 0, 2.30), lens=27, yaw=62, fort=(230., -560., -6., 200., 1.15))
LAYOUTS['c'] = dict(BASE, eye=(1.3, 5.2, .55), aim=(1.2, 0, 2.6), lens=21, yaw=66, fort=(210., -430., -4., 200., 1.15), sun=(.90, -.18, .26))
LAYOUTS['near'] = dict(LAYOUTS['c'], size=(1200, 1200), fort=None, eye=(1.6, 5.4, 2.0), aim=(.5, .9, 2.55), lens=46, focus=(.4, 1.6, 2.5))
LAYOUTS['near2'] = dict(LAYOUTS['near'], eye=(-2.4, 5.2, 2.2))
LAYOUTS['c'].update(eye=(1.3, 5.0, .55), aim=(1.0, 0, 2.55), lens=22.5, fort=(175., -330., -4., 200., 1.15))
LAYOUTS['c'].update(eye=(1.35, 5.3, .95), aim=(1.05, 0, 2.42), lens=23, fort=(215., -400., 2., 200., 1.15), sun=(.90, -.34, .27), grass=.72, lamps=[(420, (1, .86, .70), (4.5, 9, 3.2), (0, 1, 2.4), 3.5, False)])
LAYOUTS['d'] = dict(LAYOUTS['c'], eye=(1.75, 5.4, 1.15), aim=(1.15, 0, 2.42), yaw=62)
KEY = [(2600, (1, .74, .46), (9., 6.5, 5.5), (0, .6, 2.4), 1.6, True), (170, (.95, .82, .74), (-2., 9, 2.5), (0, 1, 2.2), 4., False)]      # a second morning on its face; a little light from the land before it
GOLD = dict(low=(1.35, .74, .27), mid=(.78, .46, .24), top=(.20, .17, .19), glow=2.4, sky=.80, cloud=.35, mist=.0045, far=1900., mistcol=(1., .86, .66))
LAYOUTS['e'] = dict(LAYOUTS['c'], eye=(1.5, 5.0, .95), aim=(1.0, 0, 2.55), lens=22, yaw=64, fort=(165., -400., 4., 200., 1.15), sun=(.80, -.60, .24), power=13., suncol=(1, .66, .34), lamps=KEY, air=GOLD, groves=[(-60, -95, 20, 7, {'neem': 3, 'mango': 2, 'palmyra': 2}, 1.), (150, -170, 26, 8, {'neem': 3, 'banyan': 2}, 1.)])
LAYOUTS['f'] = dict(LAYOUTS['e'], sun=(.93, -.30, .24), eye=(1.1, 5.0, .8), yaw=68)
KEY2 = [(4200, (1, .72, .42), (8.5, 7., 5.0), (0, .6, 2.5), 2.6, True), (420, (1., .84, .66), (-3., 9, 3.), (0, 1, 2.4), 5., True)]
GOLD2 = dict(GOLD, low=(1.45, .84, .34), mid=(1.02, .62, .32), top=(.34, .26, .23), cloud=.30, mist=.0040)
LAYOUTS['g'] = dict(LAYOUTS['f'], eye=(1.1, 5.0, .85), aim=(.95, 0, 2.62), lens=21.5, lamps=KEY2, air=GOLD2, wisps=[(150, -330, -6, 520, 26, .5)], grass=.85)
GOLD3 = dict(GOLD2, low=(1.55, .90, .36), mid=(1.22, .72, .34), top=(.44, .29, .22), cloud=.25, mist=.0021, high=11.)
LAYOUTS['g'].update(fort=(228., -570., -19.5, 200., 1.5), air=GOLD3, wisps=[(150, -300, -5, 620, 30, .4)])      # the fort's own plain lies 13 of its metres above its zero
