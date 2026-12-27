"""Sights of the Indian countryside: wells, steps to the river, lotus tanks, carts, haystacks, resting cattle, peafowl, bananas.
See kit.py for how to run. js/flora.js decides where they stand. Nothing here stops anyone: people walk past or over them.
Names that end in _b are a second picture of the same thing, shown now and then so that animals seem alive."""
from kit import *
from scenery import foliage, limb, bark, shade, jit, roots, fronds, SUN
from decor import tufts, pad, GREEN, DRY
import bld_animals as A
import kit

Z = Vector((0, 0, 1))
STONE = ['#7f7464', '#746957', '#8a7e6a', '#6a5f50', '#786c5a']; BRICK = ['#8f5f48', '#9c6d50', '#80503a', '#a07c60', '#77604c']
TIMBER = lambda: mat('#74502f', .9, noise=.5, scale=11, bump=.8, grain=(3, 3, .5))
def U(a, b): return rnd.uniform(a, b)


def stones(m, r0, r1, z0, z1, n, cols, off=0., gap=.93):
    """One ring of cut stones."""
    for k in range(n):
        a = 6.2832 * (k + off) / n; r = (r0 + r1) / 2; box(r1 - r0, 6.2832 * r / n * gap, (z1 - z0) * .92, (r * math.cos(a), r * math.sin(a), (z0 + z1) / 2), mat(rnd.choice(cols), .95, noise=.3, scale=13, bump=.6), rot=(0, 0, math.degrees(a)), jitter=.007)


def jar(x, y, s, col='#a55a34', z=.0, water=True):
    A_ = mat(col, .75, noise=.2, scale=10)
    loft([(0, .06 * s, .06 * s), (.08 * s, .135 * s, .135 * s), (.17 * s, .125 * s, .125 * s), (.22 * s, .055 * s, .055 * s), (.265 * s, .085 * s, .085 * s)], A_, None, (x, y, z), sub=4); ball(.062 * s, mat('#1c1510', 1), None, (x, y, z + .262 * s), (1, 1, .15), seg=12)


def well():
    """Village well: a stone ring, two forked posts and a spoked wheel for the rope."""
    stones(None, .52, .80, 0, .05, 15, STONE); stones(None, .34, .53, 0, .15, 13, BRICK); stones(None, .34, .52, .15, .28, 13, BRICK, .5); stones(None, .31, .55, .28, .36, 11, STONE)
    ball(.33, mat('#14201f', .15), None, (0, 0, .15), (1, 1, .05), seg=24); w = TIMBER()
    for s in (-1, 1):
        x = .44 * s; rod((x, 0, .30), (x, 0, 1.18), .048, w, r2=.040); rod((x, 0, 1.12), (x, .10, 1.32), .034, w, r2=.024); rod((x, 0, 1.12), (x, -.10, 1.32), .034, w, r2=.024)
    rod((-.56, 0, 1.22), (.56, 0, 1.22), .034, w); hub = mat('#5b3d24', .8)
    for s in (-.035, .035): tube([(s, .25 * math.cos(a), 1.22 + .25 * math.sin(a)) for a in (.349 * k for k in range(18))], .020, w, closed=True, seg=6)
    for k in range(6): a = k * 1.0472; rod((0, 0, 1.22), (0, .24 * math.cos(a), 1.22 + .24 * math.sin(a)), .017, w, seg=6)
    ball(.06, hub, None, (0, 0, 1.22), seg=10); rope = mat('#c2a267', .9)
    rod((0, -.255, 1.22), (0, -.20, .30), .013, rope, seg=5); tube([(0, .255, 1.22), (.06, .40, .80), (.20, .56, .40), (.30, .52, .38), (.36, .60, .04), (.46, .64, .02)], .013, rope, seg=5)
    ball(.10, mat('#6d4a2c', .8, noise=.3, scale=12), None, (0, -.20, .30), (1, 1, 1.1), seg=12)      # leather bucket
    jar(.62, -.34, 1.15); jar(.78, -.10, .9, '#8c4a2c'); jar(.40, -.66, 1.0, '#b06a40')


def quads(V, F, C, p, c): i = len(V); V += p; F.append((i, i + 1, i + 2, i + 3)); C += [c] * 4


def tone(c, k): return '#%02x%02x%02x' % tuple(int(max(0, min(255, int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))


AL, DN = Vector((.70711, .70711, 0)), Vector((.70711, -.70711, 0))      # across the screen, and towards the viewer
RUN, DROP, TOP, EDGE = .27, .075, .30, -1.43      # depth and height of a step, height of the platform, where the platform ends
def block(u, d, w, dep, z0, z1, col, rough=.92): p = AL * u + DN * d; return box(w, dep, z1 - z0, (p.x, p.y, (z0 + z1) / 2), mat(col, rough, noise=.30, scale=9, bump=.6), rot=(0, 0, 45), jitter=.004)


def ghat():
    """Broad steps down into the river: pale worn treads, dark risers, wider towards the water, a platform on top.
    The last steps lie under water: that part of the picture is left partly see-through."""
    tread = ['#857862', '#776a56', '#8f826b', '#7e715c']; riser = ['#4d4438', '#443b31', '#564c3f']
    def course(d, dep, L, z, lo, n, wet=0., seed=0):
        u = -L; k = 0
        while u < L - .02:
            w = min(U(.34, .56), L - u); w = L - u if L - u - w < .16 else w; g = 1 - .42 * wet
            block(u + w / 2, d + dep / 2 + .012, w * .982, dep + .024, z - .034, z + U(-.004, .004), tone(rnd.choice(tread), g), .92 - .45 * wet); block(u + w / 2, d + dep / 2 - .02, w * .99, dep, lo, z - .034, tone(rnd.choice(riser), g), .95); u += w; k += 1
    L = 1.42
    for r in range(3): course(EDGE - .34 * (r + 1), .34, L, TOP, -.05, r)                     # paving of the platform
    for k in range(8): course(EDGE + RUN * k, RUN, L + .02 + .085 * (k + 1), TOP - DROP * (k + 1), TOP - DROP * (k + 1) - .30, k, (0, 0, .25, .8, 1, 1, 1, 1)[k])
    for x in (-1, 1): block(x * (L + .04), EDGE - .50, .20, 1.06, -.05, TOP + .13, '#74684f'); block(x * (L + .04), EDGE + .02, .27, .27, -.05, TOP + .22, '#95886f'); q = AL * x * (L + .04) + DN * (EDGE + .02); ball(.12, mat('#9f9279', .85, noise=.25, scale=9), None, (q.x, q.y, TOP + .27), (1, 1, .8), seg=16)
    for u, d, z, a, c in ((.62, EDGE + .10, TOP - DROP, 1.1, '#9a5030'), (.86, EDGE + .14, TOP - DROP, .85, '#84452a'), (-.72, EDGE + RUN * 2.4, TOP - 3 * DROP, .95, '#a55a34')): p = AL * u + DN * d; jar(p.x, p.y, a, c, z=z)
    moss = mat('#55683a', 1, noise=.4, scale=20)
    for j in range(20): k = rnd.choice((2, 3, 3)); p = AL * U(-L, L) + DN * (EDGE + RUN * k + U(.0, .05)); ball(U(.018, .040), moss, None, (p.x, p.y, TOP - DROP * (k + 1) + .004), (1.6, 1.1, .2), seg=7)
    zw = TOP - 4 * DROP - .035; line = DN * (EDGE + 4 * RUN) + Vector((0, 0, zw)); real = kit.sprite
    def drowned(rgb, s, shadow, pal):
        a = np.array(real(rgb, s, shadow, pal)); H = a.shape[0]; row = int(KIND_UP * DENS + ((EDGE + 4 * RUN) * .5 - zw * .866) * PPU); y, x = np.mgrid[:H, :a.shape[1]]; edge = row + np.round(1.3 * np.sin(x * .11) + .9 * np.sin(x * .29 + 1)); d = y - edge; on = a[..., 3] > 0
        low = on & (d >= 0); t = np.clip(np.floor(d / 9) / 6, 0, 1)[..., None]; c = a[..., :3].astype(float); a[..., :3] = np.where(low[..., None], c * (.62 - .22 * t) + np.array((24, 62, 66)) * (.5 + .3 * t), c); a[..., 3] = np.where(low, np.clip(205 - 34 * np.floor(d / 9), 24, 205), a[..., 3])
        foam = on & (d >= -1) & (d < 1) & (np.sin(x * .37) + np.sin(x * .83 + 2) > -.7); a[foam] = (206, 218, 206, 235); wet = on & (d < -1) & (d > -7); a[wet, :3] = (a[wet, :3] * .72).astype(np.uint8)
        im = Image.fromarray(a[..., :3]).quantize(56, method=Image.MEDIANCUT, dither=0).convert('RGB'); out = np.dstack([np.array(im), a[..., 3]]); return Image.fromarray(out.astype(np.uint8), 'RGBA')
    kit.sprite = drowned
KIND_UP = 130


def pavilion():
    """What stands on the platform: an open stone shelter on four posts, and a lamp pillar. Raised to the height of the platform."""
    z = TOP; st, sh_, dk = '#8d8069', '#706451', '#5d5344'
    def at(u, d): return (AL * u + DN * d)
    block(0, 0, .98, .74, z, z + .07, sh_); block(0, 0, .90, .66, z + .07, z + .12, st)
    for u in (-.36, .36):
        for d in (-.25, .25):
            p = at(u, d); block(u, d, .15, .15, z + .12, z + .22, st); rod((p.x, p.y, z + .22), (p.x, p.y, z + 1.02), .052, mat(st, .9, noise=.25, scale=8, bump=.4), r2=.045, seg=8); block(u, d, .17, .17, z + 1.02, z + 1.10, sh_); tube([(p.x + .062 * math.cos(a), p.y + .062 * math.sin(a), z + .62) for a in (.524 * i for i in range(12))], .014, mat(sh_, .9), closed=True, seg=5)
    block(0, 0, .92, .68, z + 1.10, z + 1.18, sh_); block(0, 0, 1.16, .90, z + 1.18, z + 1.23, st)      # beam and wide eave
    for k, q in enumerate((.92, .72, .52, .32)): block(0, 0, q, q * .74, z + 1.23 + .065 * k, z + 1.29 + .065 * k, (st, sh_)[k % 2])
    p = at(0, 0); ball(.13, mat(st, .85, noise=.2, scale=9), None, (0, 0, z + 1.50), (1, 1, .75), seg=16); rod((0, 0, z + 1.58), (0, 0, z + 1.74), .024, mat('#b98a34', .4, .6), r2=.004); ball(.036, mat('#b98a34', .4, .6), None, (0, 0, z + 1.62), seg=9)
    cl = mat('#b5482c', .9); mg = mat('#c98a28', .9)      # a marigold string along the beam
    for k in range(27): u = -.42 + .84 * k / 26; p = at(u, .37); ball(.020, (mg, cl)[(k // 2) % 2], None, (p.x, p.y, z + 1.12 - .07 * abs(math.sin(k * math.pi / 6.5))), seg=6)


def lamp():
    """A stone lamp pillar with a bowl of oil burning on top."""
    z = TOP; m = mat('#8d8069', .9, noise=.25, scale=8, bump=.4); block(0, 0, .30, .30, z, z + .10, '#857861'); block(0, 0, .22, .22, z + .10, z + .18, '#a3957c'); rod((0, 0, z + .18), (0, 0, z + .82), .052, m, r2=.040, seg=8)
    for q in (.36, .64): tube([(.060 * math.cos(a), .060 * math.sin(a), z + q) for a in (.524 * i for i in range(12))], .015, m, closed=True, seg=5)
    loft([(0, .04, .04), (.05, .10, .10), (.09, .125, .125), (.10, .10, .10)], m, None, (0, 0, z + .82), sub=3); ball(.030, mat('#e8a83a', .6), None, (0, 0, z + .96), (1, 1, 1.9), seg=8); ball(.016, mat('#fff0b0', .6), None, (.01, -.01, z + .95), (1, 1, 1.9), seg=7)


def pond():
    """A small square tank with steps on every side and lotus on the water. Only what can be seen through the opening is built."""
    a, V, F, C = 1.02, [], [], []; q = 1.2247; n, run_, dr = 4, .125, .085
    def put(P, col, k): quads(V, F, C, P, shade(lin(col), k * U(.84, 1.14)))
    for s in range(n):
        d0, d1 = s * dr, (s + 1) * dr; e = s * run_; r1 = e + run_
        for side in (0, 1):
            # side 0: along the far left wall (x = -a), faces +X; side 1: along the far right wall (y = a), faces -Y
            u = -a
            while u < a - .02:
                w = min(U(.17, .30), a - u); g = .003
                def cut(v, d): return max(v, -a + q * d) if side == 0 else min(v, a - q * d)
                def pt(t, off, d): return Vector((-a + off, cut(t, d), -d)) if side == 0 else Vector((cut(t, d), a - off, -d))
                t0, t1 = (u + g, u + w - g); col = rnd.choice(STONE)
                if (t1 > -a + q * d1 + .01 if side == 0 else t0 < a - q * d1 - .01):
                    A0 = [pt(t0, e, d0), pt(t0, e, d1), pt(t1, e, d1), pt(t1, e, d0)]; B0 = [pt(t0, e, d1), pt(t0, r1, d1), pt(t1, r1, d1), pt(t1, e, d1)]
                    if side: A0, B0 = A0[::-1], B0[::-1]
                    put(A0, col, .50 - .04 * s); put(B0, col, .92 - .10 * s)
                u += w
    mesh(V, F, mat('#ffffff', .9, noise=.3, scale=12, vcol=True), cols=C, smooth=False)
    d = n * dr; e = n * run_; W = [(-a + e - .13, max(-a + q * d, -a), -d + .012), (a - q * d, max(-a + q * d, -a), -d + .012), (a - q * d, a - e + .13, -d + .012), (-a + e - .13, a - e + .13, -d + .012)]
    # the water reaches the near edge of the opening, seen at a slant
    mesh(W, [(0, 1, 2, 3)], mat('#1f4a44', 1, noise=.3, scale=5), smooth=False)
    c = Vector(((-a + e + a - q * d) / 2, (-a + q * d + a - e) / 2, -d + .03))
    for k, (x, y, r) in enumerate(((-.14, .16, .12), (.16, -.16, .11), (.20, .14, .09), (-.18, -.12, .08), (.0, .0, .10), (-.30, .30, .07), (.32, -.02, .06))):
        n0 = len(bpy.data.objects); pad(c.x + x, c.y + y, r, k, c.z)
    for x, y, s in ((-.06, .12, 1.), (.17, -.04, .8), (-.2, -.02, .7)):
        for m_, tilt, col in ((9, 25, '#cf8f98'), (7, 52, '#e2b4b6'), (4, 76, '#efd8d2')):
            for j in range(m_): b = 6.283 * j / m_ + tilt; h = R(tilt); w = .088 * s; ball(w * .5, mat(col, .6), None, (c.x + x + math.cos(b) * math.cos(h) * w * .55, c.y + y + math.sin(b) * math.cos(h) * w * .55, c.z + .03 + math.sin(h) * w * .55), (1, .5, .28), (0, -tilt, math.degrees(b)), seg=7)
    # rim of flat slabs, and four plain corner posts
    for side in range(4):
        u = -a - .2
        while u < a + .2 - .02:
            w = min(U(.26, .42), a + .2 - u); p = (u + w / 2, -a - .10) if side == 0 else (a + .10, u + w / 2) if side == 1 else (u + w / 2, a + .10) if side == 2 else (-a - .10, u + w / 2); s = (w * .96, .20, .06) if side % 2 == 0 else (.20, w * .96, .06); box(*s, (*p, .03), mat(rnd.choice(STONE), .92, noise=.3, scale=9, bump=.6), jitter=.006); u += w
    for x in (-1, 1):
        for y in (-1, 1): box(.22, .22, .26, (x * (a + .1), y * (a + .1), .13), mat('#86795f', .9, noise=.25, scale=8, bump=.5)); ball(.10, mat('#8c7f69', .85, noise=.25, scale=9), None, (x * (a + .1), y * (a + .1), .28), (1, 1, .8), seg=14)


def wheel(x, y, r, m, iron, lean=0):
    tube([(x + r * math.cos(k * .2618), y, r + r * math.sin(k * .2618)) for k in range(24)], .040, m, closed=True, seg=7); ball(.075, m, None, (x, y, r), (1, 1.5, 1), seg=12); rod((x, y - .13, r), (x, y + .13, r), .030, iron)
    for k in range(10): a = k * .6283; rod((x, y, r), (x + r * .97 * math.cos(a), y, r + r * .97 * math.sin(a)), .021, m, r2=.017, seg=6)


def cart():
    """An ox cart let down on its shaft, with a load of straw."""
    m, d = TIMBER(), mat('#5b3d24', .85, noise=.3, scale=9); r = .40; t = R(9)
    def P(x, y, z): return (x * math.cos(t) + z * math.sin(t) - .25, y, r + .10 + z * math.cos(t) - x * math.sin(t))
    for y in (-.30, .30): rod(P(-.62, y, 0), P(.62, y, 0), .036, m)
    for k in range(9): x = -.56 + k * .14; rod(P(x, -.36, .045), P(x, .36, .045), .034, A.wood('y', k), seg=6)
    for y in (-.36, .36):
        for k in range(6): x = -.55 + k * .22; rod(P(x, y, .03), P(x, y * 1.18, .36), .018, m, seg=6)
        rod(P(-.60, y * 1.17, .33), P(.60, y * 1.17, .33), .020, m, seg=6)
    for y in (-.12, .12): rod(P(.55, y * 2, 0), P(1.72, 0, -.02), .032, m)
    e = P(1.72, 0, .0); rod((e[0], -.44, e[2] + .04), (e[0], .44, e[2] + .04), .034, d); rod((-.25, -.52, r), (-.25, .52, r), .034, d); wheel(-.25, -.50, r, m, d); wheel(-.25, .50, r, m, d)
    for y in (-.36, -.18, .18, .36): rod((e[0], y, e[2] + .02), (e[0], y, e[2] + .24), .012, d, seg=5)
    A.hay(-.29, 0, .56, .34, .46, 700, z=.55); rope = mat('#c2a267', .9)
    for x in (-.45, -.12): tube([(x, .42 * math.cos(b), .52 + .50 * math.sin(b)) for b in (.3 + k * .2546 for k in range(11))], .013, rope, seg=5)


def haystack():
    """Straw built up round a pole after the harvest, with a tied top."""
    A.hay(0, 0, .52, .52, .74, 1300, z=.0); A.hay(0, 0, .40, .40, .72, 900, z=.42); rod((0, 0, .9), (.02, 0, 1.36), .024, TIMBER()); A.hay(.01, 0, .13, .13, .34, 160, z=.98)
    rope = mat('#8a6a3c', .9); tube([(.45 * math.cos(k * .3491), .45 * math.sin(k * .3491), .66 + .02 * math.sin(k * 2)) for k in range(18)], .013, rope, closed=True, seg=5); A.litter(-.62, .62, -.62, .62, 90)


def herostone():
    """Old memory stones by the wayside: slabs with a cut border and a plain round, one leaning, one low. No figures."""
    from scenery import rock, paint_stone
    def slab(x, y, w, h, th, col, tilt, turn):
        j = joint(None, (x, y, 0)); j.rotation_euler = (R(tilt), 0, R(turn)); m = mat(col, .95, noise=.35, scale=7, bump=.8); lo = mat('#5d5548', 1, noise=.3, scale=9); n = 9; top = [(w / 2 * math.cos(math.pi * k / n), h - w * .30 + w * .30 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        S = [(w / 2, 0)] + top + [(-w / 2, 0)]; V = [(a, s * th / 2, b) for s in (-1, 1) for a, b in S]; k = len(S); mesh(V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m, j, smooth=False)
        I = [(a * .80, .03 * h + b * .92) for a, b in S]; tube([(a, -th / 2 - .001, b) for a, b in I], .009, lo, j, closed=True, seg=4)
        c = h * .72; tube([(w * .22 * math.cos(q), -th / 2 - .002, c + w * .22 * math.sin(q)) for q in (.3927 * i for i in range(16))], .010, lo, j, closed=True, seg=4); ball(w * .07, lo, j, (0, -th / 2, c), (1, .3, 1), seg=8)
        for q in range(4): z = h * (.16 + .085 * q); rod((-w * .30, -th / 2 - .001, z), (w * (.30 - .06 * (q == 3)), -th / 2 - .001, z), .006, lo, j, seg=4)      # lines of writing, worn away
    slab(-.06, .08, .46, .98, .13, '#7d7160', -5, 38); slab(.36, .22, .36, .66, .12, '#6e6455', -10, 52); slab(-.42, -.20, .30, .42, .12, '#867a66', 6, 30)
    for k in range(9): a = k * .8; rock((.06, .05, .06), (.05 + .46 * math.cos(a), -.05 + .40 * math.sin(a)), paint_stone, 7, a)
    tufts(DRY, (24, .20, .16, (.28, -.22)), (18, .17, .14, (-.30, .26)))


def pillar():
    """Ashoka's pillar at Kaushambi: one smooth, tapering shaft of buff sandstone, plain, with a few worn lines of writing low down. No capital, no figure, nothing round it but its footing."""
    sand = mat('#b59a78', .42, noise=.22, scale=5, bump=.25); lo = mat('#7d684e', .9, noise=.2, scale=9); n = 14; H = 2.75
    stones(None, .20, .40, 0, .07, 11, STONE); loft([(.05 + H * k / n, .165 - .050 * k / n, .165 - .050 * k / n) for k in range(n + 1)] + [(.05 + H + .010, .098, .098)], sand, None, (0, 0, 0), sub=2); ball(.108, lo, None, (0, 0, .05 + H), (1, 1, .12), seg=20)
    for q in range(6):                                    # the lines of writing, on the side one sees
        z = .74 + .052 * q; r = .166 - .050 * (z - .05) / H; tube([(r * math.cos(a), r * math.sin(a), z) for a in (-1.35 + .16 * i for i in range(9 - 2 * (q == 0)))], .0055, lo, seg=4)
    tufts(DRY, (20, .15, .13, (.34, .16)), (16, .14, .12, (-.32, .18)))


# ------------------------------------------------------------------ animals
def fuse(before, paint, voxel=.021, smooth=5):
    """Melt the balls and tubes made since `before` into one skin, then paint it point by point: paint(p, n)."""
    from mathutils import noise as pn
    bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; V, F = [], []
    for o in obs:
        i = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[i + k for k in q.vertices] for q in o.data.polygons]; bpy.data.objects.remove(o)
    ob = mesh(V, F, mat('#ffffff', .85, noise=.14, scale=30, vcol=True)); a = ob.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True; b = ob.modifiers.new('s', 'SMOOTH'); b.iterations = smooth; b.factor = .5
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me; me.materials.clear(); me.materials.append(mat('#ffffff', .85, noise=.14, scale=30, vcol=True))
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices): ca.data[i].color = (*paint(v.co, v.normal, pn.fractal(v.co * 5, .8, 2.1, 3)), 1)
    return ob


def bend(rings, y=0., m=None, par=None, seg=16): return sweep([(x, z, w, h) for x, z, w, h in rings], m, par, 4, seg)


def contour():
    """A dark line round an animal, so that it stands out from the grass at the size of the game."""
    pa.INK = .80; real = kit.crisp
    def dark(rgb, cov):
        out, s = real(rgb, cov); rim = s & (~np.roll(s, -1, 0) | ~np.roll(s, -1, 1) | ~np.roll(s, 1, 1) | ~np.roll(s, 1, 0)); out[rim] = out[rim] * .34; return out, s
    kit.crisp = dark


def beast(coat, horn, hump=True, turn=30, look=0, s=1., low=0., stand=False, graze=False, rope='#b5472c', tips='#a8402a'):
    """A cow, ox or buffalo along +X, lying with folded legs or standing. coat: skin, shade, pale, muzzle and, if spotted, the colour of the spots."""
    contour(); up = .52 if stand else 0; j = joint(None, (0, 0, -low)); j.rotation_euler = (0, 0, R(turn)); j.scale = (s, s, s); before = set(bpy.data.objects); m = mat(coat[0]); hoof = mat('#1d1612', .6); feet = []
    bend([(x, z + up, w, h) for x, z, w, h in ((-.64, .30, .03, .05), (-.60, .31, .12, .13), (-.46, .32, .175, .195), (-.24, .29, .205, .215), (.0, .28, .21, .225), (.22, .33, .175, .235), (.38, .39, .12, .19), (.46, .43, .09, .13))], m=m, par=j)
    for y in (-1, 1):
        ball(.07, m, j, (-.44, y * .10, .49 + up), (1.2, .8, .6), seg=10); ball(.11, m, j, (.24, y * .13, .40 + up), (.75, .5, 1.6), (0, 18, 0), seg=12)
        if stand:
            q = .05 * y; ball(.15, m, j, (-.45, y * .11, .24 + up), (1.0, .62, 1.35), seg=12); limb_(j, [(-.46, y * .12, .60), (-.50, y * .12, .40), (-.57 + q, y * .12, .27), (-.53 + q, y * .12, .04)], .085, .036, m); feet.append((-.515 + q, y * .12, .035))
            limb_(j, [(.26, y * .12, .62), (.28 - q, y * .12, .32), (.27 - q, y * .12, .04)], .078, .036, m); feet.append((.285 - q, y * .12, .035)); ball(.050, m, j, (.28 - q, y * .12, .30), seg=8)
        else:
            ball(.16, m, j, (-.44, y * .20, .20), (1.25, .62, 1.05), (0, -20, 0), seg=14); limb_(j, [(-.56, y * .27, .10), (-.38, y * .33, .07), (-.10, y * .36, .055)], .066, .040, m); feet.append((-.055, y * .365, .045))
            limb_(j, [(.28, y * .15, .24), (.50, y * .20, .12), (.60, y * .22, .10)], .080, .056, m); limb_(j, [(.60, y * .225, .085), (.40, y * .29, .055)], .052, .038, m); feet.append((.36, y * .30, .045))
        for k in range(4): x = -.16 + k * .085; tube([(x + .03 * q, y * (.200 * math.sin(.5 + q * .42)), .29 + up + .210 * math.cos(.5 + q * .42)) for q in range(5)], .010, m, j, seg=5)
    if hump: ball(.125, m, j, (.23, 0, .63 + up), (1.05, .62, 1.05), (0, 28, 0), seg=14); ball(.075, m, j, (.17, 0, .74 + up), (1, .6, .9), seg=10)
    down = graze and stand; h = joint(j, (.38, 0, .44 + up)); h.rotation_euler = (0, R(58 if down else -10), R(look))
    bend([(-.12, -.05, .10, .16), (.05, .06, .078, .125), (.17, .18, .064, .092), (.25, .30, .060, .075)], m=m, par=h)
    if hump:
        for q in (-.015, .015): bend([(-.10, -.24, .012, .06), (.04, -.15 + q, .015, .095), (.16, .02, .012, .05)], m=m, par=h, seg=8)      # the dewlap, in folds
    hd = joint(h, (.27, 0, .33)); hd.rotation_euler = (0, R(20 if down else 42), 0); hd.scale = (1.18,) * 3; bend([(-.09, .02, .05, .05), (-.03, .03, .080, .080), (.06, .01, .072, .078), (.16, -.02, .046, .058), (.27, -.025, .045, .048), (.31, -.03, .03, .035)], m=m, par=hd)
    for y in (-1, 1): ball(.022, m, hd, (.055, y * .068, .05), (1.3, .8, .8), seg=8); ball(.056, m, hd, (-.045, y * .145, -.01), (.5, 1.7, .32), (y * 18, 0, y * -16), seg=9); ball(.03, m, hd, (.13, y * .040, -.045), (1.7, .7, 1), seg=8)
    S, D, P, M = (lin(c) for c in coat[:4]); spots = lin(coat[4]) if len(coat) > 4 else None; bpy.context.view_layer.update(); back = j.matrix_world.inverted(); hm = hd.matrix_world.inverted(); from mathutils import noise as pn
    def paint(p, n, f):
        q = back @ p; e = hm @ p; z = q.z - up; inhead = -.12 < e.x < .4 and abs(e.y) < .22 and abs(e.z) < .16
        c = mixed(S, P, max(0, min(1, .5 * n.z + f * .5))); k = .10 + f * .4 + (.75 if hump and q.x > .10 and z > .42 and not inhead else 0) + max(0, -n.z) * .8      # dark hump and neck, dark belly
        if spots and pn.noise(Vector((q.x * 3.6 + 3, q.y * 3.2, z * 3.6 + 7))) > .02 and not inhead: c = mixed(c, spots, .95); k *= .5
        if spots and inhead and e.y > 0: c = mixed(c, spots, .9)
        if not stand and abs(q.y) < .25 and z < .14: k += .9                       # deep shade between body and legs
        if stand and z < -.02: k += .25 + .5 * (z < -.36)
        c = mixed(c, D, max(0, min(.95, k)))
        if inhead: c = mixed(c, M, max(0, min(.95, (e.x - .19) * 12))); c = mixed(c, D, .55 * max(0, 1 - abs(e.x - .06) * 14) * (e.z > .0) * (abs(e.y) > .045))
        return c
    fuse(before, paint, .019, 4)
    ball(.030, mat('#120c0a', .5), hd, (.318, 0, -.012), (.5, 1.15, .7), seg=9)
    for f in feet: ball(.040, hoof, j, f, (1.35, .9, .8), seg=8)
    zt = .36 + up; limb_(j, [(-.62, 0, zt), (-.71, .02, zt - .12), (-.70, .04 if stand else .14, .16 if stand else .06), (-.69 if stand else -.56, .05 if stand else .28, .30 if stand else .03)][:3] if stand else [(-.62, 0, zt), (-.72, .02, .22), (-.66, .16, .06), (-.52, .32, .03)], .022, .013, mat(coat[1], .9)); ball(.042, mat('#1a1310', 1), j, (-.70, .04, .14) if stand else (-.49, .335, .035), (.8, .8, 2.) if stand else (1.8, 1, .8), seg=8)
    for y in (-1, 1):
        ball(.017, mat('#080504', .2), hd, (.062, y * .080, .046), seg=7); P_ = [tuple(q) for q in spline(horn(y), 4)]; n_ = len(P_) - 1; hc = mat('#7d705c' if hump else '#6a6258', .5)
        tube(P_, [.036 - .026 * i / n_ for i in range(n_ + 1)], hc, hd, seg=8)
        if tips: t = P_[-5:]; tube(t, [.021 - .012 * i / 4 for i in range(5)], mat(tips, .5), hd, seg=8)      # painted for a feast day
    if rope:
        d = Vector((.20, 0, .24)).normalized(); w = Vector((0, 1, 0)); v = d.cross(w); c = Vector((.10, 0, .115)); tube([tuple(c + w * .088 * math.cos(a) + v * .128 * math.sin(a)) for a in (.349 * i for i in range(18))], .017, mat(rope, .8), h, closed=True, seg=6); b = c + v * .150 * (1 if v.z < 0 else -1); ball(.034, mat('#c49a3c', .35, .6), h, tuple(b), (1, 1, 1.2), seg=8)
        tube([(.24, y_, z_) for y_, z_ in ((-.05, .025), (0, .040), (.05, .025), (.052, -.05), (0, -.078), (-.052, -.05))], .008, mat('#a98a50', .9), hd, closed=True, seg=5)
    return j


def limb_(par, pts, r0, r1, m): q = [tuple(p) for p in spline(pts, 4)]; n = len(q) - 1; ball(r0, m, par, q[0], seg=8); ball(r1, m, par, q[-1], seg=8); return tube(q, [r0 + (r1 - r0) * i / n for i in range(n + 1)], m, par, seg=8)


UPH = lambda y: [(-.05, y * .05, .06), (-.075, y * .11, .12), (-.085, y * .14, .19), (-.075, y * .13, .26)]
BACK = lambda y: [(-.05, y * .06, .06), (-.08, y * .16, .06), (-.16, y * .22, .08), (-.24, y * .20, .13), (-.27, y * .14, .17)]
GREY = ('#5d574e', '#2a2622', '#70685c', '#2f2823'); BROWN = ('#6a3f27', '#2f1a11', '#824f32', '#24150f'); PIED = ('#83796a', '#3a322a', '#958b7b', '#2f2621', '#54301d')
def cow(b=False): beast(GREY, UPH, True, 26, -34 if b else -14, .98); tufts(GREEN, (16, .15, .13, (.55, -.62)), (14, .13, .12, (-.62, -.30)))
def cow2(b=False): beast(BROWN, UPH, True, 236, 34 if b else 14, .98, tips='#c08a30'); tufts(GREEN, (16, .15, .13, (.2, -.62)), (12, .13, .12, (.60, .10)))
def cow3(b=False): beast(PIED, UPH, True, 232, 12, .98, stand=True, graze=not b, rope='#c08a30'); tufts(GREEN, (16, .15, .13, (-.62, -.52)), (12, .13, .12, (.40, .10)))
def buffalo(b=False):
    """Up to the back in the river; the cut edge below is the waterline."""
    beast(('#4a4541', '#1f1c1a', '#645e58', '#151211'), BACK, False, 20, -34 if b else -14, 1.06, .29, rope=None, tips=None)
    for o in list(bpy.context.scene.collection.objects):      # nothing under the water
        if o.type != 'MESH' or o.is_shadow_catcher: continue
        bpy.context.view_layer.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True); o.parent = None; o.matrix_world = Matrix(); bm.to_mesh(o.data); bm.free()
    real = kit.sprite
    def afloat(rgb, s, shadow, pal):      # a ring of light where the hide meets the water, and a broken dark picture of him below it
        a = np.array(real(rgb, s, shadow, pal)); H, W = s.shape
        for x in range(W):
            ys = np.nonzero(s[:, x])[0]
            if not len(ys) or ys[-1] < KIND_UP * DENS - 26: continue
            y = ys[-1]; a[y - 3:y, x, :3] = a[y - 3:y, x, :3] * .6; a[y, x] = (40, 60, 62, 220)
            if math.sin(x * .33) + math.sin(x * .71 + 1) > -1.1: a[y + 1, x] = (196, 212, 202, 225)
            for q in range(2, 11):
                if math.sin(q * 1.9 + math.sin(x * .2)) > -.3 + q * .07: a[y + q, x] = (22, 32, 36, 120)
        return Image.fromarray(a)
    kit.sprite = afloat


def peacocks(b=False, fan=False):
    """A cock with his train folded or spread, and a hen pecking by him."""
    contour()
    blue, green, brown_ = mat('#1b3f7c', .5), mat('#24684e', .5), mat('#7a6248', .8, noise=.4, scale=20); leg = mat('#8c8070', .8)
    def bird(x, y, turn, s, cock, down):
        j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(turn)); j.scale = (s, s, s); body = blue if cock else brown_; before = set(bpy.data.objects)
        ball(.15, body, j, (0, 0, .34), (1.35, .85, .92), (0, -12, 0), seg=14); ball(.13, mat('#b09a78' if cock else '#a08560', .8, noise=.4, scale=40), j, (-.05, 0, .37), (1.35, .92, .80), (0, 8, 0), seg=12)
        N = [(.13, 0, .40), (.22, 0, .46), (.29, 0, .34), (.36, 0, .16)] if down else [(.12, 0, .40), (.20, 0, .50), (.19, 0, .66), (.23, 0, .76)]
        limb_(j, N, .075, .036, body); e = Vector(N[-1]); ball(.046, body, j, tuple(e), (1.2, .9, 1), seg=9); bpy.context.view_layer.update(); back = j.matrix_world.inverted(); hue = [lin(c) for c in (('#1a3a78', '#1d5a72', '#8f7a5a', '#4a3a2a') if cock else ('#6a5a42', '#7d6a50', '#8f7c60', '#54442f'))]
        def paint(p, n, f): q = back @ p; bars = .5 + .5 * math.sin(q.x * 90 + q.z * 40 + f * 5); c = mixed(hue[0], hue[1], max(0, min(1, .4 + f * 1.4))); return mixed(c, mixed(hue[2], hue[3], bars), max(0, min(1, (.03 - q.x + (q.z - .34) * .5) * 12))) if q.z > .24 else c
        fuse(before, paint, .016, 3); rod(e + Vector((.04, 0, 0)), e + Vector((.10, 0, -.04 if down else -.012)), .015, mat('#c9bda6', .5), j, r2=.004, seg=6); ball(.016, mat('#efe6d6', .6), j, tuple(e + Vector((.02, -.036, .008))), seg=6)
        for k in range(5): d = Vector((-.05 + .024 * k, 0, .10)); rod(e + Vector((0, 0, .03)), e + d, .004, green, j, seg=4); ball(.012, blue, j, tuple(e + d), seg=5)
        for q in (-.05, .05): rod((0, q, .24), (.03, q, 0), .012, leg, j, seg=5); rod((-.02, q, .008), (.09, q, .008), .008, leg, j, seg=4)
        if cock and fan:      # spread like a wheel behind him, leaning back a little; every feather ends in an eye
            V, F, C = [], [], []; T = [lin(c) for c in ('#2f6b34', '#3f7f3c', '#2a5f4a', '#57803a')]; o = Vector((-.10, 0, .36)); lean = -.16 if b else -.24
            for ring, (n_, L, w_) in enumerate(((23, .92, .058), (21, .74, .056), (17, .55, .052), (13, .37, .048))):
                for k in range(n_):
                    a = R(-14 + 208 * (k + .5 * (ring % 2) * .8) / (n_ - 1)); d = Vector((lean, math.cos(a), math.sin(a))).normalized(); sd = Vector((0, -math.sin(a), math.cos(a))); L_ = L * U(.97, 1.03); f = Vector((.018 * ring, 0, 0)); p0 = o + f; c = shade(T[(k + ring) % 4], U(.7, 1.1)); i = len(V); V += [p0, p0 + d * L_ * .55 - sd * w_ * .55, p0 + d * L_ - sd * w_, p0 + d * (L_ + .05), p0 + d * L_ + sd * w_, p0 + d * L_ * .55 + sd * w_ * .55]; F.append((i, i + 1, i + 2, i + 3, i + 4, i + 5)); C += [shade(c, .35), shade(c, .6), shade(c, 1.1), shade(c, 1.3), shade(c, 1.1), shade(c, .6)]
                    e = p0 + d * (L_ - .02) + Vector((.012, 0, 0)); r_ = R(0); ball(.040, mat('#b88a34', .5), j, tuple(e), (.25, 1, 1), seg=9); ball(.026, mat('#2a8f8a', .4), j, tuple(e + Vector((.007, 0, 0))), (.3, 1, 1), seg=8); ball(.015, mat('#14246a', .3), j, tuple(e + Vector((.013, 0, 0))), (.4, 1, 1), seg=7)
            mesh(V, F, mat('#ffffff', .5, vcol=True), j, cols=C, smooth=False)
        elif cock:      # the train: long feathers lying one over another, each with its eye
            V, F, C = [], [], []; T = [lin(c) for c in ('#2c7a4e', '#3c8e54', '#26695c', '#6a8a3c')]
            for k in range(46):
                u = (k + .5) / 46; w = U(-1, 1); L = .42 + .92 * (1 - u) + U(-.05, .05); p0 = Vector((-.12, w * .07, .40 + .04 * u)); p1 = Vector((-.12 - L, w * (.09 + .15 * L), max(.03, .40 - .27 * L ** 1.1) + .05 * u * (1 - abs(w)))); md = (p0 + p1) / 2 + Z * .05; sd = Vector((0, .024, 0)); c = shade(rnd.choice(T), U(.7, 1.2)); i = len(V); V += [p0 - sd, p0 + sd, md + sd * 1.2, p1 + sd * .8, p1 - sd * .8, md - sd * 1.2]; F.append((i, i + 1, i + 2, i + 3, i + 4, i + 5)); C += [shade(c, .7)] * 2 + [c] + [shade(c, 1.2)] * 2 + [c]
                e = p1 + (p0 - p1) * .06 + Z * .014; ball(.030, mat('#c08a3c', .5), j, tuple(e), (1.25, .85, .25), seg=8); ball(.018, mat('#1f3f9c', .3), j, tuple(e + Z * .006), (1.1, .9, .4), seg=6)
            mesh(V, F, mat('#ffffff', .4, vcol=True), j, cols=C, smooth=False)
        else: rod((-.12, 0, .36), (-.42, 0, .24), .07, brown_, j, r2=.05, seg=7)
    bird(.0, .06, (-45 if fan else 18) if not b else (-52 if fan else 8), .86 if fan else 1.0, True, False); bird(.52 if fan else .30, -.72 if fan else -.60, 220, .84, False, not b); tufts(GREEN, (14, .13, .12, (-.1, .42)))


def banana():
    """Three banana plants of different height with torn paddle leaves, one hung with fruit."""
    V, F, C = [], [], []; tones = [lin(c) for c in ('#56802f', '#648c38', '#4a722a', '#76984a')]; dry = [lin(c) for c in ('#a8874c', '#8f7040')]; st = mat('#8f9a52', .7, noise=.35, scale=9, grain=(2, 2, .4)); sh = mat('#8a6b44', .95, noise=.3, scale=10)
    for x, y, h, n in ((-.02, .10, 1.42, 9), (.36, -.18, 1.02, 7), (-.36, -.22, .82, 7), (.12, -.42, .38, 4)):
        tube([(x, y, 0), (x + .01, y, h * .5), (x, y, h)], [.10, .080, .045], st, seg=10)
        for k in range(5): a = k * 1.3; limb([(x + .10 * math.cos(a), y + .10 * math.sin(a), .02), (x + .085 * math.cos(a), y + .085 * math.sin(a), h * U(.3, .7))], .030, .008, sh, 3, 5)
        for k in range(n):
            old = k >= n - 1 and h > .5; a = k * 2.39996 + x * 5; e = R((82, 66, 58, 48, 40, 30, 22, 14, 8)[k] if not old else -40); H = Vector((math.cos(a), math.sin(a), 0)); L = (.42 + .34 * h) * U(.9, 1.1) * (.7 if old else 1); side = Vector((-H.y, H.x, 0)); p0 = Vector((x, y, h - .03)); g = .62 if not old else .1
            P = lambda t: p0 + H * (L * math.cos(e) * t) + Z * (L * (math.sin(e) * t - g * t * t)); tone = rnd.choice(dry if old else tones); tube([tuple(P(i / 7)) for i in range(8)], [.020 * (1 - .75 * i / 7) for i in range(8)], mat('#b4bc6c' if not old else '#8f7040', .7), seg=5); m = 11
            for s in (-1, 1):
                torn = 0
                for i in range(m):
                    t0, t1 = .16 + .84 * i / m, .16 + .84 * (i + (.80 if rnd.random() < .30 else 1.0)) / m; w = lambda t: .125 * (L / .8) * math.sin(math.pi * min(1, .10 + t * .90)) ** .55; torn = torn if rnd.random() < .6 else U(-.06, .05)
                    q = [P(t0), P(t1), P(t1) + side * s * w(t1) + Z * (.05 + torn - .10 * (torn < 0)), P(t0) + side * s * w(t0) + Z * (.05 + torn)]; i0 = len(V); V += q; F.append((i0, i0 + 1, i0 + 2, i0 + 3) if s > 0 else (i0 + 3, i0 + 2, i0 + 1, i0)); b = (.72 + .40 * max(0, (Z * .9 - side * s * .35).normalized().dot(SUN))) * U(.90, 1.10); C += [shade(tone, b * .75)] * 2 + [shade(tone, b * 1.12)] * 2
    mesh(V, F, mat('#ffffff', .5, vcol=True), cols=C, smooth=False)
    limb([(-.02, .10, 1.36), (.10, -.10, 1.40), (.17, -.20, 1.18), (.17, -.21, .82)], .020, .012, st, 4); fr = [mat(c, .5) for c in ('#b9b04a', '#a3a840', '#c9b450')]
    for r in range(5):
        for k in range(8): a = k * .785 + r * .3; d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((.17, -.205, 1.16 - .062 * r)); rod(p + d * .035, p + d * .085 + Z * .055, .017, fr[(k + r) % 3], r2=.011, seg=6)
    ball(.045, mat('#7a2f3c', .5), None, (.17, -.21, .78), (1, 1, 1.6), seg=9); tufts(GREEN, (14, .13, .12, (.45, .15)), (14, .14, .13, (-.42, .12)))


def shelter():
    """The same open shelter on flat ground, in line with the houses: in a fort or a town (sight 'pavilion_g'). The one above stands on the platform of the river steps, and its shadow falls below it."""
    global TOP, AL, DN, block
    keep = TOP, AL, DN, block; TOP, AL, DN = 0, Vector((1, 0, 0)), Vector((0, -1, 0))
    def block(u, d, w, dep, z0, z1, col, rough=.92): return box(w, dep, z1 - z0, (u, -d, (z0 + z1) / 2), mat(col, rough, noise=.30, scale=9, bump=.6), jitter=.004)
    pavilion(); TOP, AL, DN, block = keep


T = dict(group='decor', side=110, up=130, colours=48)
KIND = dict(well=dict(fn=well), ghat=dict(fn=ghat, side=260, up=KIND_UP, colours=64), pavilion=dict(fn=pavilion, up=170), pavilion_g=dict(fn=shelter, up=170, side=140), lamp=dict(fn=lamp), pond=dict(fn=pond, side=170), cart=dict(fn=cart, side=170), haystack=dict(fn=haystack), herostone=dict(fn=herostone), pillar=dict(fn=pillar, up=250), cow=dict(fn=cow), cow_b=dict(fn=lambda: cow(True)), cow2=dict(fn=cow2), cow2_b=dict(fn=lambda: cow2(True)), cow3=dict(fn=cow3), cow3_b=dict(fn=lambda: cow3(True)),
            peafan=dict(fn=lambda: peacocks(False, True), up=150), peafan_b=dict(fn=lambda: peacocks(True, True), up=150),
            buffalo=dict(fn=buffalo, flat=True), buffalo_b=dict(fn=lambda: buffalo(True), flat=True), peacocks=dict(fn=peacocks, side=200), peacocks_b=dict(fn=lambda: peacocks(True), side=200), banana=dict(fn=banana, up=170))
if __name__ == '__main__': run({k: dict(T, **v) for k, v in KIND.items()})
