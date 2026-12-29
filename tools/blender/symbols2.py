def turban(x, y, r, c, g, z=0.):
    """Wound cloth: a high round top, folds from both sides that cross over the brow, and a jewel."""
    ball((x, y + r * .98, z), r * 1.0, c, g + 't0', (1.10, .80, .8))
    for k, (h, w, f) in enumerate(((.98, 1.02, .30), (.60, 1.10, .27))):
        for q in (-1, 1): P = smooth([(x - q * r * w, y + r * (h - .22)), (x - q * r * .62, y + r * (h - .02)), (x + q * r * .22, y + r * (h + .34))], 10, False); n = len(P); tube([(a, b, r * (.15 + (.75 + .12 * k + .05 * q) * math.sin(math.pi / 2 * m / (n - 1)))) for m, (a, b) in enumerate(P)], [r * f * (.75 + .35 * math.sin(math.pi * m / (n - 1))) for m in range(n)], c, g + 't%d%d' % (k, q), z)
    ball((x, y + r * .80, z + r * 1.45), r * .19, GOLD if c != GOLD else RED, g + 'j', (1, 1.25, .6))
def head(x, y, r, cloth, g, z=0., beard=False):
    ball((x, y, z), r, SKIN, g, (.92, 1.05, .8)); turban(x, y, r, cloth, g, z)
    for q in (-1, 1): ball((x + q * r * .34, y - r * .06, z + r * .76), r * .11, DARK, g + 'e')
    tube([(x - r * .42, y - r * .46, r * .74), (x, y - r * .36, r * .86), (x + r * .42, y - r * .46, r * .74)], [r * .05, r * .12, r * .05], DARK, g + 'm', z)
@sym
def i_together():
    head(-.66, -.42, .42, IVORY, 'a'); head(.66, -.42, .42, IVORY, 'b'); head(0, -.46, .46, RED, 'c', .5); slab(arrow((0, .30), (0, 1.12), .17, .42, .42), GOLD, 'z', 0, .22, .07)
DOT = .235
def dots(P, k=1.): [ball((x * k, y * k, 0), DOT, GOLD, 'd%d' % i, (1, 1, .55)) for i, (x, y) in enumerate(P)]
@sym
def i_front(): dots([(x, -.72) for x in (-.93, -.31, .31, .93)]); slab(arrow((0, -.34), (0, 1.0), .19, .50, .56), RED, 'z', 0, .24, .07)
def form(n, P): f = lambda: dots(P); f.__name__ = 'i_f_' + n; R['i_f_' + n] = f; NOFIT.add('i_f_' + n)
form('free', [(-.80, .62), (.10, .86), (.86, .34), (-.22, .10), (-.92, -.42), (.36, -.44), (-.20, -.88), (.92, -.80)]); form('line', [(x, y) for y in (.32, -.32) for x in (-.93, -.31, .31, .93)]); form('column', [(x, y) for x in (-.32, .32) for y in (-.93, -.31, .31, .93)])
form('wedge', [(0, .70), (-.33, .10), (.33, .10), (-.66, -.50), (0, -.50), (.66, -.50)]); form('ring', [(.86 * math.sin(a * math.pi / 4), .86 * math.cos(a * math.pi / 4)) for a in range(8)]); form('loose', [(-.88, .88), (.88, .88), (0, 0), (-.88, -.88), (.88, -.88)])
def door(x):
    slab([(x - .62, -1.05), (x - .62, 1.05), (x + .62, 1.05), (x + .62, -1.05), (x + .40, -1.05), (x + .40, .80), (x - .40, .80), (x - .40, -1.05)], STONE, 'f', 0, .3, .05); slab(box(x - .42, x + .42, -1.05, .82), '#2a160c', 'k', -.2, .1, .01); slab(box(x - .74, x + .74, .84, 1.10), RED, 't', .08, .34, .06)
@sym
def i_inside(): door(.42); slab(arrow((-1.12, -.16), (.62, -.16), .20, .50, .56), GREEN, 'a', .5, .24, .07)
@sym
def i_out(): door(-.42); slab(arrow((-.52, -.16), (1.18, -.16), .20, .50, .56), GREEN, 'a', .5, .24, .07)
def hammer(t, z=0., g='h'):
    slab(t(box(-.10, .10, -1.10, .62)), WOOD, g, z, .24, .08); slab(t([(-.62, .38), (.40, .38), (.70, .52), (.70, .80), (.40, .94), (-.62, .94)]), '#8fa9bf', g + 's', z + .1, .4, .08); slab(t(box(-.74, -.52, .32, 1.0)), '#c9dae8', g + 'f', z + .12, .44, .07)
@sym
def i_build(): hammer(T(-38, .02, 0, 1.06))
@sym
def i_demolish():
    B = '#cf4a26'; slab([(-1.1, -1.0), (-.16, -1.0), (.02, -.72), (-.18, -.50), (.0, -.22), (-1.1, -.22)], B, 'a', 0, .4, .07); slab([(.06, -1.0), (1.1, -1.0), (1.1, -.22), (.22, -.22), (.04, -.50), (.24, -.72)], B, 'b', 0, .4, .07); hammer(T(-52, .06, .36, .86), .5)
def cross(c):
    a = smooth([(-.98, .62), (-.66, .96), (-.1, .30), (.52, -.30), (1.02, -.88), (.76, -1.02), (.2, -.62), (-.42, .02)], 10); b = [(-x * .98, y * 1.02) for x, y in a]; slab(a, c, 'x', 0, .24, .07); slab(b, c, 'x', .02, .24, .07)
@sym
def g_dismiss(): cross(RED)
@sym
def i_dismiss(): cross(RED)
@sym
def i_cancel(): cross(IVORY)
@sym
def i_gather():
    tube([(-.62, -1.12), (-.62, 1.06)], .085, WOOD, 'p'); ball((-.62, 1.12, 0), .15, GOLD, 'k'); slab(smooth([(-.54, .96), (-.1, 1.04), (.3, .90), (.92, .98), (.86, .5), (.92, .04), (.3, -.04), (-.1, .10), (-.54, .02)], 8), RED, 'f', .04, .14, .05)
@sym
def i_bell():
    lathe([(0, -.62), (.74, -.62), (.86, -.70), (.90, -.60), (.78, -.40), (.62, -.10), (.55, .30), (.44, .58), (.22, .74), (0, .78)], GOLD, 'b'); lathe([(.80, -.42), (.84, -.38), (.76, -.26), (.70, -.24)], RED, 'r'); ball((0, -.80, .1), .21, '#b8740c', 'k'); tube([(.17 * math.cos(a), .92 + .17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .075, GOLD, 'o', 0, True)
def gate(shut):
    A = [(-.52, -1.0)] + ring((0, .10), .52, 30, 180, 0) + [(.52, -1.0)]; A[1:1] = []; O = [(-1.08, -1.0), (-1.08, .74), (-.74, .74), (-.74, 1.0), (-.36, 1.0), (-.36, .74), (-.18, .74), (-.18, 1.0), (.18, 1.0), (.18, .74), (.36, .74), (.36, 1.0), (.74, 1.0), (.74, .74), (1.08, .74), (1.08, -1.0)]
    slab(O + A[::-1], STONE, 's', 0, .4, .05); I = [(x * 1.04, y) for x, y in A]
    if shut: slab([(x * (1.), y) for x, y in A], '#8a4516', 'd', -.1, .2, .03); [slab(box(x - .02, x + .02, -.98, .5), '#4a220a', 'd', .0, .06, .01) for x in (-.26, 0, .26)]; slab(box(-.70, .70, -.42, -.16), GOLD, 'b', .3, .2, .07)
    else:
        slab(I, '#23120a', 'k', -.3, .1, .01); [slab([(q * .52, -1.0), (q * .52, .12), (q * .30, .34), (q * .24, -.82)], '#a55a22', 'l%d' % q, -.1, .1, .03) for q in (-1, 1)]
@sym
def i_gateopen(): gate(False)
@sym
def i_gateshut(): gate(True)
@sym
def i_pursue():
    L = lambda P, r, c, g, z=0: tube(P, r, c, g, z, rough=.5); s = SKIN; L([(.02, -.06), (-.34, -.34), (-.80, -.24)], [.17, .14, .10], s, 'l', -.2); L([(.06, -.06), (.44, -.22), (.34, -.66), (.52, -.68)], [.18, .15, .10, .08], s, 'r', .1); L([(.10, .52), (-.28, .40), (-.40, .10)], [.12, .10, .09], s, 'a', -.25); L([(.06, .02), (.16, .50)], [.24, .25], RED, 'b', .05); L([(.18, .54), (.48, .30), (.80, .48)], [.12, .10, .09], s, 'c', .3); ball((.30, .92, .05), .22, s, 'h'); ball((.26, 1.06, .08), .27, IVORY, 't', (1.05, .66, 1), rot=-12); slab(arrow((-.95, -1.04), (1.0, -1.04), .13, .34, .42), GOLD, 'z', 0, .22, .06)
@sym
def i_eye():
    slab(smooth([(-1.12, 0), (-.5, .52), (0, .64), (.5, .52), (1.12, 0), (.5, -.46), (0, -.56), (-.5, -.46)], 10), '#fff6e2', 'w', 0, .2, .07); disc((0, .03), .47, BLUE, 'i', .1, .2, .07); disc((0, .03), .22, '#120a06', 'p', .2, .16, .06); ball((-.15, .20, .34), .10, '#ffffff', 'p'); tube(smooth([(-1.12, .04), (-.5, .58), (0, .70), (.5, .58), (1.12, .04)], 10, False), [.04 + .07 * math.sin(math.pi * i / 40) for i in range(41)], DARK, 'l', .12)
@sym
def i_next(): slab(arrow((-1.05, 0), (1.05, 0), .32, .82, .98), GOLD, 'a', 0, .3, .09)
@sym
def i_muster():
    lathe([(0, -.86), (.50, -.86), (.70, -.62), (.86, -.20), (.90, .14)], RED, 'b'); lathe([(.90, .06), (.97, .10), (.97, .28), (.90, .32)], GOLD, 'r'); ball((0, .29, 0), .92, IVORY, 's', (1, .30, 1)); [slab([(x - .05, -.72), (x + .05, -.72), (x * 1.5 + .06, .04), (x * 1.5 - .06, .04)], GOLD, 'o%.1f' % x, .95, .06, .02) for x in (-.44, 0, .44)]
    for q in (-1, 1): tube([(q * .22, .42), (q * .92, 1.12)], .07, WOOD, 'k%d' % q, 1.1); ball((q * .20, .40, 1.1), .14, WOOD, 'k%d' % q)
# ---- top bar
@sym
def g_food_l():
    g = np.random.RandomState(3)
    for i, a in enumerate(np.linspace(-34, 34, 9)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); z = .3 - abs(a) / 90; tube([(s * .25, -.25), (s * .9, -.25 + c * .7)], .06, '#d99a1c', 's', z)
        for k in range(5): d = .55 + k * .155; [ball((s * d + q * c * .07, -.25 + c * d - q * s * .07, z), .095, '#ffc02e', 'e%d' % i, (.8, 1.35, .8), rot=-a + q * 22) for q in (-1, 1)]
        ball((s * 1.36, -.25 + c * 1.36, z), .085, '#ffc02e', 'e%d' % i, (.7, 1.5, .8), rot=-a); tube([(s * .2, -.3), (s * .75, -.98 - .04 * c)], .065, '#d99a1c', 'u', z)
    tube([(-.27, -.32), (0, -.38), (.27, -.32)], .13, RED, 'r', .42)
@sym
def g_wood_l():
    for i, (x, y) in enumerate(((-.62, -.44), (.10, -.44), (-.26, .20))):
        r = .37; dx, dy = .92, .46; a = math.degrees(math.atan2(dy, dx)); n = [(x + r * math.cos(math.radians(b)), y + r * math.sin(math.radians(b))) for b in np.linspace(a + 90, a + 270, 24)]; m = [(x + dx + r * math.cos(math.radians(b)), y + dy + r * math.sin(math.radians(b))) for b in np.linspace(a - 90, a + 90, 24)]; z = (.8, .4, 1.2)[i]
        slab(n + m, '#b5622a', 'b%d' % i, z, .3, .13); [tube([(x + dx * .42 - dy * k, y + dy * .42 + dx * k), (x + dx * .98 - dy * k, y + dy * .98 + dx * k)], .028, '#7a3d12', 'b%d' % i, z + .15) for k in (-.12, .16)]
        disc((x, y), r, '#ffe49a', 'e%d' % i, z + .14, .2, .05); tube(ring((x, y), r * .52, 32), .026, '#c98a3a', 'e%d' % i, z + .25, True); ball((x, y, z + .24), .055, '#c98a3a', 'e%d' % i)
@sym
def g_stone_l():
    a, b, c, d, e, f, g = (-1.0, .44), (-.04, .08), (-.04, -1.0), (-1.0, -.58), (.06, .92), (1.0, .56), (1.0, -.48); slab([a, b, c, d], '#cfd0cc', 'l', 0, .1, .03); slab([b, f, g, c], '#8d9096', 'r', 0, .1, .03); slab([a, e, f, b], '#f6f4ea', 't', 0, .1, .03)
@sym
def g_iron_l():
    for i, (x, y) in enumerate(((-.48, -.36), (.52, -.36), (.02, .42))): disc((x, y), .60, GOLD, 'a%d' % i, i * .2, .2, .07); disc((x, y), .42, '#ffd24a', 'b%d' % i, i * .2 + .06, .2, .05)
@sym
def g_people(): head(0, -.1, .8, RED, 'a'); tube([(-.62, -1.02), (0, -1.12), (.62, -1.02)], .22, IVORY, 'k', -.3)
@sym
def s_idle():
    L = lambda P, r, c, g, z=0: tube(P, r, c, g, z, rough=.5); s = SKIN; L([(0, -.36), (0, .26)], [.40, .36], IVORY, 'b'); [L([(q * .22, -.52), (q * .74, -.40), (q * .16, -.86)], [.21, .19, .13], RED, 'l%d' % q, .3) for q in (-1, 1)]; [L([(q * .36, .30), (q * .62, -.02), (q * .66, -.26)], [.13, .11, .11], s, 'a%d' % q, .55) for q in (-1, 1)]; head(0, .76, .36, GOLD, 'h', .3)
def dome(x, z=0., s=1.):
    """An Indian helmet: a round dome with a spike, a gold rim, mail hanging down the back (to the right)."""
    P = lambda Q: [(x + s * a, s * b) for a, b in Q]
    slab(P(smooth([(-.36, -.10), (-.20, -.62), (.10, -1.0), (.56, -1.10), (.84, -.92), (.80, -.10)], 8)), '#54748e', 'c', z - .1, .24, .06)
    for j, y in enumerate((-.42, -.62, -.82)):
        for k in range(4 - (j > 1)):
            a = .02 + .21 * k + .10 * (j % 2); tube([(x + s * (a + .075 * math.cos(q)), s * (y + .075 * math.sin(q))) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)], .026 * s, '#e6f0f8', 'c', z + .06, True)
    slab(P([(.80 * math.cos(math.radians(a)), -.12 + .86 * math.sin(math.radians(a))) for a in range(0, 181, 5)]), '#a9c8e0', 'h', z + .08, .5, .16); slab(P(smooth([(-.10, .70), (-.03, 1.02), (0, 1.36), (.03, 1.02), (.10, .70)], 6)), GOLD, 'k', z + .3, .2, .05); slab(P(ring((0, .74), .19, 24)), GOLD, 'k', z + .32, .2, .06); slab(P(box(-.90, .90, -.30, -.02)), GOLD, 'b', z + .3, .4, .09); slab(P(smooth([(0, .30), (.16, .12), (0, -.0), (-.16, .12)], 6)), RED, 'j', z + .5, .2, .06)
@sym
def s_army():
    dome(-.28); tube([(.88, -1.12), (.88, .74)], .085, WOOD, 's', -.2); slab([(.88, 1.40), (1.12, .94), (.98, .64), (.78, .64), (.64, .94)], '#e4f0f8', 'p', -.15, .16, .05)
@sym
def s_box():
    for q in range(4):
        t = T(90 * q); [slab(t(box(x, x + .34, .86, 1.04)), IVORY, 'd%d%d' % (q, i), 0, .14, .05) for i, x in enumerate((-.98, -.44, .10, .64 if 0 else .62))]
    slab(T(0, .02, -.02, 1.15)([(-.42, .56), (.52, -.16), (.12, -.20), (.34, -.62), (.12, -.72), (-.08, -.30), (-.36, -.56)]), GOLD, 'a', .3, .2, .06)
@sym
def s_home():
    slab(box(-1.0, 1.0, -1.02, .06), STONE, 'w', 0, .3, .05); slab(box(-1.10, 1.10, -1.10, -.92), '#c9a868', 'f', .1, .4, .05); R0 = [(-1.20, -.02), (-1.16, .34), (-.94, .68), (-.52, .90), (0, .96), (.52, .90), (.94, .68), (1.16, .34), (1.20, -.02)]; slab(smooth(R0, 8, False), RED, 'r', .1, .4, .12); slab(box(-1.24, 1.24, -.14, .06), GOLD, 'g', .24, .3, .06)
    A = lambda r, y: [(-r, -.94)] + ring((0, y), r, 30, 180, 0) + [(r, -.94)]; slab(A(.60, -.14)[::-1], GOLD, 'a', .4, .3, .07); slab(A(.42, -.18)[::-1], '#2a140a', 'd', .56, .1, .02); [slab([(q * .42, -.92), (q * .42, .02), (q * .22, .06), (q * .22, -.80)][::q], '#a55a22', 'l%d' % q, .62, .1, .02) for q in (-1, 1)]
    tube([(0, .90), (0, 1.62)], .05, WOOD, 'p', .0); slab([(.03, 1.60), (.58, 1.42), (.03, 1.20)], RED, 'v', .05, .14, .04)
exec(open('symbols3.py').read()) if os.path.exists('symbols3.py') else None
