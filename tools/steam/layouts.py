# where things stand in each picture (read by keyart.py). size: only the shape, the width is given on the command line. The elephant walks towards us (+Y), a little to the left.
AIR = dict(far=1900., mist=.0021, high=11., foot=0., low=(1.30, .80, .24), mid=(.82, .50, .17), top=(.25, .145, .085), glow=2.4, sky=.80, disc=0, cloud=.28, start=6., mistcol=(1., .90, .62))
LAMPS = [(6400, (1, .72, .42), (8.5, 6.6, 5.4), (0, .6, 2.5), 2.2, True), (260, (1., .84, .66), (-3., 9, 3.), (0, 1, 2.4), 5., True), (9, (1, .88, .7), (-.2, 3.6, 2.6), (-.33, 1.5, 2.55), .25, False)]      # a second morning on its face, light from the bright land before it, a spark for its eye
GROVES = [(-60, -95, 20, 7, {'neem': 3, 'mango': 2, 'palmyra': 2}, 1.), (150, -170, 26, 8, {'neem': 3, 'banyan': 2}, 1.)]
BASE = dict(size=(16, 9), eye=(1.1, 5.0, .85), aim=(.95, 0, 2.66), lens=21., yaw=68, fort=(228., -570., -19.5, 200., 1.5), sun=(.93, -.30, .24), power=13., suncol=(1, .66, .34), lamps=LAMPS, wisps=[(150, -300, -5, 620, 30, .4)], groves=GROVES, grass=.85, stop=8.)
LAYOUTS['g'] = BASE
LAYOUTS['wide'] = dict(BASE, eye=(1.1, 5.2, .85), aim=(1.72, 0, 2.68), lens=20., fort=(345., -570., -19.5, 200., 1.5))      # room for the name at the left
LAYOUTS['head'] = dict(LAYOUTS['wide'], size=(920, 430), aim=(1.88, 0, 2.98), lens=20.5)
LAYOUTS['small'] = dict(LAYOUTS['wide'], size=(462, 174), aim=(2.50, 0, 3.02), lens=25., fort=(420., -570., -19.5, 200., 1.5))
LAYOUTS['tall'] = dict(BASE, size=(2, 3), eye=(1.1, 5.6, .85), aim=(.42, 0, 3.55), lens=34., fort=(130., -570., -19.5, 200., 1.5))
LAYOUTS['vert'] = dict(LAYOUTS['tall'], size=(748, 896), aim=(.42, 0, 3.72), lens=28.5, fort=(170., -570., -19.5, 200., 1.5))
LAYOUTS['phone'] = dict(LAYOUTS['tall'], size=(1440, 3200), eye=(1.1, 6.0, .85), aim=(.42, 0, 3.2), lens=42.)
LAYOUTS['hero'] = dict(BASE, size=(3840, 1240), eye=(1.5, 7.4, .95), aim=(.62, 0, 2.62), lens=16.6, fort=(345., -570., -19.5, 200., 1.5))
