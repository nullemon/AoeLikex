"""Sights of the Indian countryside: wells, steps to the river, lotus tanks, carts, haystacks, resting cattle, peafowl, bananas.
See kit.py for how to run. js/flora.js decides where they stand. Nothing here stops anyone: people walk past or over them.
Names that end in _b are a second picture of the same thing, shown now and then so that animals seem alive."""
from kit import *
from scenery import foliage, limb, bark, shade, jit, roots, fronds, SUN
from decor import tufts, pad, GREEN, DRY
import bld_animals as A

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


def ghat():
    """Steps of worn stone down to the water. They run across the screen and go down towards the viewer."""
    al, dn = Vector((.70711, .70711, 0)), Vector((.70711, -.70711, 0)); L, n, run_, drop = 1.45, 6, .17, .075
    for k in range(-2, n):
        z1 = .20 - max(0, k) * drop; z0 = -.30; y0 = (k - 2.6) * run_; u = -L + (U(0, .2)); wet = k >= n - 2
        while u < L - .06:
            w = min(U(.24, .42), L - u); c = '#%02x%02x%02x' % tuple(int(int(h, 16) * (.62 if wet else 1)) for h in (lambda s: (s[1:3], s[3:5], s[5:7]))(rnd.choice(STONE))); p = al * (u + w / 2) + dn * (y0 + run_ / 2); box(w * .965, run_ * 1.02, z1 - z0, (p.x, p.y, (z0 + z1) / 2 + U(-.008, .008)), mat(c, .5 if wet else .92, noise=.32, scale=9, bump=.6), rot=(0, 0, 45), jitter=.006); u += w
    for s in (-1, 1):           # low walls with a plain round post at both ends
        p = al * (s * (L + .10)) + dn * (-.02); box(.20, 1.10, .42, (p.x, p.y, .08), mat('#7d705c', .92, noise=.3, scale=8, bump=.6), rot=(0, 0, 45 - 0)); q = al * (s * (L + .10)) + dn * .46; box(.27, .27, .50, (q.x, q.y, .10), mat('#86795f', .9, noise=.25, scale=8, bump=.5), rot=(0, 0, 45)); ball(.13, mat('#8c7f69', .85, noise=.25, scale=9), None, (q.x, q.y, .42), (1, 1, .85), seg=16)
    p = al * -.55 + dn * -.62; jar(p.x, p.y, 1.1, z=.2); p = al * -.25 + dn * -.66; jar(p.x, p.y, .85, '#8c4a2c', z=.2)
    moss = mat('#5d7038', 1, noise=.4, scale=20)
    for k in range(16): p = al * U(-L, L) + dn * U(-.40, .42); q = (p.dot(dn) / run_ + 2.6); ball(U(.02, .045), moss, None, (p.x, p.y, .20 - max(0, math.floor(q)) * drop + .002), (1.5, 1.1, .2), seg=7)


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


def beast(face, skin, dark, pale, horn, hump=True, turn=-35, look=0, s=1., low=0.):
    """A cow or buffalo at rest with its legs folded under it, along +X. look turns the head."""
    j = joint(None, (0, 0, -low)); j.rotation_euler = (0, 0, R(turn)); j.scale = (s, s, s); before = set(bpy.data.objects); m = mat(skin); hoof = mat('#2a211a', .6); feet = []
    bend([(-.70, .24, .03, .04), (-.66, .25, .13, .14), (-.50, .29, .20, .22), (-.25, .27, .25, .235), (.02, .27, .25, .24), (.26, .31, .20, .24), (.42, .36, .14, .20), (.50, .40, .10, .13)], m=m, par=j)
    for y in (-1, 1):
        ball(.10, m, j, (-.44, y * .11, .47), (1.1, .7, .6), seg=12); ball(.06, m, j, (-.66, y * .07, .38), (1, .8, .9), seg=10)       # hip and pin bones
        ball(.17, m, j, (-.42, y * .21, .19), (1.45, .55, .95), (0, -20, 0), seg=14); ball(.12, m, j, (.27, y * .15, .36), (.75, .55, 1.6), (0, 18, 0), seg=12)      # thigh and shoulder blade
        limb_(j, [(-.30, y * .27, .10), (-.10, y * .32, .07), (-.26, y * .36, .05)], .066, .052, m); feet.append((-.31, y * .37, .035))
        limb_(j, [(.32, y * .15, .22), (.54, y * .19, .09), (.34, y * .25, .05)], .080, .052, m); feet.append((.30, y * .26, .035))
        for k in range(5): x = -.20 + k * .085; tube([(x + .03 * q, y * (.238 * math.sin(.5 + q * .42)), .28 + .235 * math.cos(.5 + q * .42)) for q in range(5)], .011, m, j, seg=5)      # ribs
    tube([(-.60 + .1 * k, 0, .505 + (.0 if k < 7 else .03)) for k in range(9)], .024, m, j, seg=6)                    # the line of the back
    if hump: ball(.12, m, j, (.27, 0, .60), (1.15, .60, 1.0), (0, 24, 0), seg=14); ball(.07, m, j, (.22, 0, .69), (1, .6, .8), seg=10)
    h = joint(j, (.40, 0, .40)); h.rotation_euler = (0, R(-6 if look else 0), R(look))
    bend([(-.12, -.05, .12, .17), (.06, .05, .085, .14), (.18, .15, .070, .105), (.26, .23, .068, .085)], m=m, par=h)
    if hump:      # the dewlap, in folds
        for q in (-.02, .0, .02): bend([(-.06, -.20, .012, .05), (.06, -.13 + q, .014, .085), (.17, .00, .012, .05)], m=m, par=h, seg=8)
    hd = joint(h, (.27, 0, .25)); hd.rotation_euler = (0, R(38), 0); bend([(-.09, .02, .05, .05), (-.03, .03, .082, .080), (.06, .01, .074, .080), (.16, -.02, .048, .062), (.27, -.025, .045, .050), (.31, -.03, .03, .035)], m=m, par=hd)
    for y in (-1, 1): ball(.022, m, hd, (.055, y * .068, .05), (1.3, .8, .8), seg=8); ball(.052, m, hd, (-.03, y * .14, .015), (.55, 1.6, .30), (0, 0, y * -16), seg=9); ball(.03, m, hd, (.13, y * .040, -.045), (1.7, .7, 1), seg=8)
    S, D, P = lin(skin), lin(dark), lin(pale); inv = None; bpy.context.view_layer.update(); back = j.matrix_world.inverted(); hm = hd.matrix_world.inverted(); fc = lin(face)
    def paint(p, n, f):
        q = back @ p; e = hm @ p; k = max(0, min(1, .45 + f * .9 + (.55 if q.x > .22 else 0) * (q.z > .30) - .5 * max(0, n.z) + (.4 if q.z < .10 else 0))); c = mixed(S, D, k * .85); c = mixed(c, P, max(0, min(.7, .30 - f * 1.1 - .9 * abs(n.z) * .3 - (q.x > .2) * .4)))
        if -.05 < e.x < .4 and abs(e.y) < .12 and abs(e.z) < .14: c = mixed(c, fc, max(0, min(.95, (e.x - .20) * 14)))
        return c
    fuse(before, paint)
    ball(.036, mat('#1d1512', .5), hd, (.312, 0, -.018), (.5, 1.1, .8), seg=9)
    for f in feet: ball(.036, hoof, j, f, (1.4, .9, .8), seg=8)
    limb_(j, [(-.71, 0, .36), (-.82, .02, .22), (-.76, .14, .06), (-.62, .28, .03)], .020, .011, mat(dark, .9)); ball(.034, mat('#231b16', 1), j, (-.58, .30, .035), (1.8, 1, .8), seg=7)
    for y in (-1, 1): ball(.014, mat('#0c0806', .2), hd, (.062, y * .082, .046), seg=7); limb_(hd, horn(y), .025, .006, mat('#5a5046' if hump else '#4a4340', .5))
    return j


def limb_(par, pts, r0, r1, m): q = [tuple(p) for p in spline(pts, 4)]; n = len(q) - 1; ball(r0, m, par, q[0], seg=8); ball(r1, m, par, q[-1], seg=8); return tube(q, [r0 + (r1 - r0) * i / n for i in range(n + 1)], m, par, seg=8)


UPH = lambda y: [(-.05, y * .05, .06), (-.075, y * .11, .12), (-.085, y * .14, .19), (-.075, y * .13, .26)]
BACK = lambda y: [(-.05, y * .06, .06), (-.08, y * .16, .06), (-.16, y * .22, .08), (-.24, y * .20, .13), (-.27, y * .14, .17)]
def cow(b=False): beast('#4e443c', '#867b6a', '#5a5148', '#9a8f7c', UPH, True, 28, -30 if b else -8, 1.0); tufts(GREEN, (16, .15, .13, (.55, -.62)), (14, .13, .12, (-.62, -.30)))
def cow2(b=False): beast('#2f211a', '#6b4630', '#452c1f', '#855c40', UPH, True, 235, 28 if b else 6, .97); tufts(GREEN, (16, .15, .13, (.2, -.62)), (12, .13, .12, (.60, .10)))
def buffalo(b=False):
    """Up to the back in the river; the cut edge below is the waterline."""
    beast('#2b2826', '#3d3936', '#2a2725', '#4c4744', BACK, False, 12, -28 if b else -4, 1.08, .22)
    for o in list(bpy.context.scene.collection.objects):      # nothing under the water
        if o.type != 'MESH' or o.is_shadow_catcher: continue
        bpy.context.view_layer.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True); o.parent = None; o.matrix_world = Matrix(); bm.to_mesh(o.data); bm.free()
    w = mat('#8fa8a0', .9); q = R(12)
    for r in (1.0, 1.16): tube([(math.cos(q) * x - math.sin(q) * y + .02, math.sin(q) * x + math.cos(q) * y, .004) for x, y in ((.84 * r * math.cos(k * .2244), .34 * r * math.sin(k * .2244)) for k in range(28)) ], .010 if r == 1 else .006, w, closed=True, seg=4)


def peacocks(b=False):
    """A cock with his train folded, and a hen pecking by him."""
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
        if cock:      # the train: long feathers lying one over another, each with its eye
            V, F, C = [], [], []; T = [lin(c) for c in ('#2c7a4e', '#3c8e54', '#26695c', '#6a8a3c')]
            for k in range(46):
                u = (k + .5) / 46; w = U(-1, 1); L = .42 + .92 * (1 - u) + U(-.05, .05); p0 = Vector((-.12, w * .07, .40 + .04 * u)); p1 = Vector((-.12 - L, w * (.09 + .15 * L), max(.03, .40 - .27 * L ** 1.1) + .05 * u * (1 - abs(w)))); md = (p0 + p1) / 2 + Z * .05; sd = Vector((0, .024, 0)); c = shade(rnd.choice(T), U(.7, 1.2)); i = len(V); V += [p0 - sd, p0 + sd, md + sd * 1.2, p1 + sd * .8, p1 - sd * .8, md - sd * 1.2]; F.append((i, i + 1, i + 2, i + 3, i + 4, i + 5)); C += [shade(c, .7)] * 2 + [c] + [shade(c, 1.2)] * 2 + [c]
                e = p1 + (p0 - p1) * .06 + Z * .014; ball(.030, mat('#c08a3c', .5), j, tuple(e), (1.25, .85, .25), seg=8); ball(.018, mat('#1f3f9c', .3), j, tuple(e + Z * .006), (1.1, .9, .4), seg=6)
            mesh(V, F, mat('#ffffff', .4, vcol=True), j, cols=C, smooth=False)
        else: rod((-.12, 0, .36), (-.42, 0, .24), .07, brown_, j, r2=.05, seg=7)
    bird(.10, -.06, 18 if not b else 8, .92, True, False); bird(.30, -.60, 220, .80, False, not b); tufts(GREEN, (14, .13, .12, (-.1, .42)))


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


T = dict(group='decor', side=110, up=130, colours=48)
KIND = dict(well=dict(fn=well), ghat=dict(fn=ghat, side=220), pond=dict(fn=pond, side=170), cart=dict(fn=cart, side=170), haystack=dict(fn=haystack), herostone=dict(fn=herostone), cow=dict(fn=cow), cow_b=dict(fn=lambda: cow(True)), cow2=dict(fn=cow2), cow2_b=dict(fn=lambda: cow2(True)),
            buffalo=dict(fn=buffalo, flat=True), buffalo_b=dict(fn=lambda: buffalo(True), flat=True), peacocks=dict(fn=peacocks, side=200), peacocks_b=dict(fn=lambda: peacocks(True), side=200), banana=dict(fn=banana, up=170))
if __name__ == '__main__': run({k: dict(T, **v) for k, v in KIND.items()})
