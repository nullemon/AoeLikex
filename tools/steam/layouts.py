# where things stand in each picture (read by keyart.py). size: only the shape, the width is given on the command line. The elephant walks towards us, to the left.
AIR = dict(far=5200., mist=.0030, high=5.0, foot=0., low=(1.50, .93, .42), mid=(.66, .60, .56), top=(.085, .175, .37), glow=1.25, sky=.95, disc=0, cloud=.8, start=14., mistcol=(1., .94, .86))
KEY = lambda e=7000.: [(e, (1, .76, .50), (9., 6.0, 5.6), (0, .6, 2.3), 1.8, True), (620, (.86, .92, 1.), (-4., 8, 3.), (0, 1, 2.2), 5., True)]      # the morning on its face; the cool of the sky in the shade
GROVES = [(-60, -95, 20, 7, {'neem': 3, 'mango': 2, 'palmyra': 2}, 1.), (150, -170, 26, 8, {'neem': 3, 'banyan': 2}, 1.)]
ARMY = [(13, 44, 27, 36), (20, 70, 44, 56), (-34, -14, 34, 44), (-60, -20, 52, 66), (30, 110, 74, 92)]
FORT = lambda x, y=-430., k=1.5: (x, y, -13 * k, 200., k)
BASE = dict(size=(16, 9), eye=(1.0, 5.6, .80), aim=(1.62, 0, 2.86), lens=19.8, yaw=60, fort=FORT(245.), sun=(.95, -.10, .30), power=12., suncol=(1, .78, .52), lamps=KEY(), wisps=[(150, -240, -6, 620, 20, .35)], groves=GROVES, army=ARMY, grass=.52, stop=9.)
LAYOUTS['wide'] = BASE
LAYOUTS['head'] = dict(BASE, size=(920, 430), aim=(1.78, 0, 3.06), lens=20.2)
LAYOUTS['small'] = dict(BASE, size=(462, 174), aim=(3.55, 0, 2.92), lens=23., shift=(-.155, 0), fort=FORT(330.))
LAYOUTS['tall'] = dict(BASE, size=(2, 3), eye=(1.0, 5.5, .78), aim=(.58, 0, 3.58), lens=33.5, yaw=68, fort=FORT(190.), groves=GROVES[:1])
LAYOUTS['vert'] = dict(LAYOUTS['tall'], size=(748, 896), aim=(.60, 0, 3.62), lens=28.7, fort=FORT(215.))
LAYOUTS['phone'] = dict(LAYOUTS['tall'], size=(1440, 3200), eye=(1.0, 6.1, .78), aim=(.56, 0, 3.10), lens=39.5)
LAYOUTS['hero'] = dict(BASE, size=(3840, 1240), eye=(1.3, 8.0, .90), aim=(.55, 0, 2.62), lens=16., fort=FORT(-345.), groves=[(170, -190, 30, 6, {'neem': 3, 'banyan': 2}, .9)])      # the left is quiet: there Steam lays the name over it
# the head alone, to judge it (LAND=0 FORT=0 MEN=0): as the capsules see it, square from before, from a little above
HEAD = dict(BASE, size=(1, 1), fort=None, lens=70., stop=12.)
LAYOUTS['head1'] = dict(HEAD, eye=(1.0, 5.6, .80), aim=(1.22, 1.05, 2.5), lens=62.)
LAYOUTS['head2'] = dict(HEAD, yaw=90, eye=(0., 6.4, 1.6), aim=(.0, 1.2, 2.4))
LAYOUTS['head3'] = dict(HEAD, yaw=78, eye=(0., 6.0, 3.9), aim=(.62, 1.2, 2.5))
