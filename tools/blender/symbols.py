"""The orders of the panel.   python symbols.py <folder> <names... | all>"""
import sys; from hdkit import *
R = {}
def sym(f): R[f.__name__] = f; return f
NOFIT = set()
def sword(t, g, z):
    slab(t([(-.15, -.42), (.15, -.42), (.15, .92), (0, 1.22), (-.15, .92)]), '#e4eef6', g, z, .12, .05, .25); slab(t([(.0, -.42), (.13, -.42), (.13, .91), (0, 1.17)]), '#8fb0cc', g, z + .03, .12, .02, .25)
    slab(t(smooth([(-.42, -.50), (-.36, -.40), (0, -.38), (.36, -.40), (.42, -.50), (.30, -.56), (0, -.55), (-.30, -.56)], 6)), GOLD, g + 'h', z + .05, .2, .05); slab(t(box(-.10, .10, -.92, -.52)), RED, g + 'r', z + .02, .2, .06); x, y = t([(0, -1.02)])[0]; ball((x, y, z + .03), .17, GOLD, g + 'k')
@sym
def i_amove(): sword(T(42, .06, .0), 'a', 0); sword(T(-42, -.06, .0), 'b', .3)
def crown(t, z=0, g='c'):
    """A tall Indian crown in steps, pointed at the top, one red jewel."""
    slab(t(smooth([(-.30, .52), (-.16, .84), (0, 1.22), (.16, .84), (.30, .52)], 8, False)), GOLD, g + '3', z, .3, .08); slab(t(smooth([(-.50, .22), (-.44, .52), (-.26, .66), (.26, .66), (.44, .52), (.50, .22)], 6, False)), GOLD, g + '2', z + .06, .34, .08); slab(t(smooth([(-.68, -.10), (-.66, .18), (-.48, .34), (.48, .34), (.66, .18), (.68, -.10)], 6, False)), GOLD, g + '1', z + .12, .38, .08); slab(t(box(-.76, .76, -.30, -.04)), '#ffc83a', g + 'b', z + .2, .4, .09)
    slab(t(smooth([(0, .40), (.19, .16), (0, -.06), (-.19, .16)], 8)), RED, g + 'j', z + .4, .2, .07)
TALL = [(-.74, .74), (0, .92), (.74, .74), (.80, .1), (.58, -.52), (0, -.98), (-.58, -.52), (-.80, .1)]
def shield(t, col, g='s', z=0.):
    P = lambda k: smooth([(x * k, y * k) for x, y in TALL], 10); slab(t(P(1.)), GOLD, g, z, .22, .08); slab(t(P(.80)), col, g + 'i', z + .08, .22, .08); (x, y), = t([(0, .04)]); s = t([(0, 0), (1, 0)]); k = s[1][0] - s[0][0]; ball((x, y, z + .2), .25 * k, GOLD, g + 'n', (1, 1, .7))
@sym
def i_guard(): shield(T(0, 0, -.52, .76), RED); crown(T(0, 0, .62, .92), .3)
@sym
def i_hold(): shield(T(0, 0, 0, 1.18), BLUE)
@sym
def i_stop():
    f = lambda a, b, r, z=0.: tube([a, b], r, '#cf8a52', 'h', z, rough=.5)
    slab(smooth([(-.44, -.46), (-.50, -.05), (-.44, .20), (0, .26), (.42, .18), (.46, -.10), (.36, -.48), (0, -.54)], 8), '#cf8a52', 'h', 0, .34, .14, .5)
    f((-.40, .10), (-.47, .66), .125); f((-.13, .15), (-.16, .92), .13); f((.145, .15), (.16, .86), .13); f((.38, .08), (.45, .58), .115); f((.34, -.26), (.76, .10), .135, .04)
    slab(box(-.50, .46, -1.06, -.56), RED, 'c', .05, .44, .10); slab(box(-.54, .50, -.70, -.50), GOLD, 'b', .10, .48, .07)
@sym
def i_patrol(): slab(arcarrow(.78, .19, 200, 38, .44, 44), GOLD, 'a', 0, .22, .07); slab(arcarrow(.78, .19, 20, -142, .44, 44), GOLD, 'b', 0, .22, .07)
@sym
def i_wait():
    g = np.random.RandomState(4)
    for x, y, r in ((-.72, -.34, .40), (.72, -.34, .40), (-.62, .22, .42), (.62, .22, .42), (0, .56, .46), (-.32, .46, .36), (.34, .46, .36), (0, -.42, .46), (-.36, -.44, .38), (.36, -.44, .38), (0, 0, .6)): ball((x, y, -.3), r, '#2c8a2c', 'b%.1f' % x, (1, 1, .6), .8)
    for x in (-.41, .41): slab(smooth([(x - .36, -.0), (x, .25), (x + .36, .0), (x, -.23)], 12), '#fff6dc', 'e%s' % x, .34, .12, .04); disc((x + .04, .01), .17, '#1a0f0a', 'p%s' % x, .44, .10, .04); ball((x - .02, .08, .54), .05, '#ffffff', 'p%s' % x)
exec(open('symbols2.py').read()) if os.path.exists('symbols2.py') else None
if __name__ == '__main__':
    out, *N = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for n in (list(R) if N == ['all'] else N): start(); M.clear(); R[n](); shot('%s/%s.png' % (out, n), n not in NOFIT); print(n, flush=True)
