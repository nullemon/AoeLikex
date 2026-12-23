"""Pixel-style trees, fruit bushes and rock outcrops. See kit.py for how to run."""
from kit import *
import bmesh

UP = Vector((0, 0, 1))


# ------------------------------------------------------------------ foliage
def shade(c, k): return [x * k for x in c]


def foliage(clumps, greens, L=.17, wide=.30, blades=6, dens=1., droop=.45, floor=-.55, tint=1.):
    """Leafy tufts all over a set of balls (x, y, z, r[, flatness]): bright on top, dark underneath, over a dark core."""
    V, F, C = [], [], []; core = mat('#16260c', 1); tones = [lin(g) for g in greens]
    z0, z1 = min(c[2] - c[3] for c in clumps), max(c[2] + c[3] for c in clumps)
    for x, y, z, r, *fl in clumps:
        fl = fl[0] if fl else .75; c = Vector((x, y, z)); ball(r * .84, core, None, c, (1, 1, fl), seg=14)
        n = int(dens * 34 * (r / .4) ** 2) + 8
        for i in range(n):
            h = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rnd.uniform(-.25, .25); h += rnd.uniform(-.06, .06)
            if h < floor or h > 1: continue
            s = math.sqrt(max(0, 1 - h * h)); d = Vector((s * math.cos(a), s * math.sin(a), h))
            p = c + Vector((d.x, d.y, d.z * fl)) * r * rnd.uniform(.90, 1.06)
            ax = (d + UP * .55).normalized(); t1 = ax.orthogonal().normalized(); t2 = ax.cross(t1); a0 = rnd.uniform(0, 6.28)
            lit = tint * (.20 + 1.15 * max(0, h * .5 + .5) ** 1.5) * (.72 + .36 * (p.z - z0) / (z1 - z0)); tone = rnd.choice(tones)
            for k in range(blades):
                b = a0 + 6.283 * k / blades + rnd.uniform(-.2, .2); o = t1 * math.cos(b) + t2 * math.sin(b); ln = L * rnd.uniform(.8, 1.2); q = ax.cross(o) * ln * wide
                m1 = p + o * ln * .5 + ax * ln * .12; tip = p + o * ln - ax * ln * droop - UP * ln * .12; i0 = len(V)
                V += [p + ax * ln * .05, m1 + q - ax * ln * .10, m1, m1 - q - ax * ln * .10, tip]
                F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3), (i0 + 1, i0 + 4, i0 + 2), (i0 + 2, i0 + 4, i0 + 3)]
                g = lit * rnd.uniform(.86, 1.14); C += [shade(tone, g * .55), shade(tone, g * .95), shade(tone, g * 1.12), shade(tone, g * .85), shade(tone, g * 1.22)]
    return mesh(V, F, mat('#ffffff', .75, vcol=True), cols=C, smooth=False)


def bark(col, noise=.45): return mat(col, .95, noise=noise, scale=15, bump=1., grain=(1.6, 1.6, .28))


def roots(m, r, n, reach, z=.16, a0=.4, at=(0, 0)):
    for k in range(n):
        a = a0 + 6.283 * k / n + rnd.uniform(-.2, .2); q = reach * rnd.uniform(.8, 1.15); c, s = math.cos(a), math.sin(a); b = a + rnd.uniform(-.4, .4)
        tube([(at[0] + c * r * .35, at[1] + s * r * .35, z * 1.7), (at[0] + c * r * .85, at[1] + s * r * .85, z * .7), (at[0] + c * q * .7, at[1] + s * q * .7, .045), (at[0] + c * q * .7 + math.cos(b) * q * .4, at[1] + s * q * .7 + math.sin(b) * q * .4, .012)], [r * .5, r * .42, r * .24, .012], m)


def limb(pts, r0, r1, m, sub=5):
    q = spline(pts, sub); n = len(q) - 1
    return tube([tuple(p) for p in q], [r0 + (r1 - r0) * i / n for i in range(n + 1)], m, seg=10)


def sal():
    m = bark('#8a6a4a')
    limb([(0, 0, 0), (.02, 0, .5), (-.01, .02, 1.2), (.03, 0, 1.9), (0, 0, 2.7)], .125, .05, m); roots(m, .13, 7, .34)
    cl = [(0, .02, 2.92, .33, .8), (.26, -.22, 2.66, .30, .8), (-.30, -.10, 2.62, .31, .8), (.08, .34, 2.62, .32, .8), (.46, .10, 2.26, .32, .72), (-.10, -.46, 2.24, .32, .72), (-.50, .06, 2.20, .32, .72), (.06, .50, 2.18, .30, .72), (0, 0, 2.3, .28, .8), (.46, -.36, 1.88, .28, .7), (-.42, -.40, 1.80, .27, .7), (-.42, .42, 1.82, .27, .7), (.46, .42, 1.78, .27, .7), (.06, -.42, 1.56, .19, .7)]
    for x, y, z, r, f in cl[3:]: limb([(0, 0, z - .42), (x * .5, y * .5, z - .22), (x * .9, y * .9, z - .02)], .045, .022, m, 3)
    foliage(cl, ['#4f8a1c', '#5f9c20', '#437a18', '#74ac28'], L=.15, tint=.74)


def banyan():
    m = bark('#94704a')
    for k, (dx, dy) in enumerate(((.10, .02), (-.10, .06), (.02, -.11), (-.03, .12), (0, 0))):      # a trunk of fused stems
        a = 1.26 * k; limb([(dx * 1.8, dy * 1.8, 0), (dx, dy, .4), (dx * .7 + .05 * math.cos(a), dy * .7 + .05 * math.sin(a), .85), (dx * 3.4, dy * 3.4, 1.45)], .13, .07, m)
    roots(m, .22, 9, .52, .15)
    cl = [(0, 0, 2.12, .50, .7), (.42, -.40, 1.94, .42, .68), (-.44, -.34, 1.96, .42, .68), (.42, .42, 1.94, .42, .68), (-.40, .42, 1.96, .42, .68), (0, -.72, 1.70, .36, .66), (.76, -.02, 1.70, .38, .66), (-.80, .04, 1.72, .38, .66), (.02, .78, 1.70, .36, .66),
          (.70, -.62, 1.62, .28, .62), (-.68, -.68, 1.52, .32, .62), (.72, .64, 1.52, .32, .62), (-.70, .62, 1.52, .30, .62), (.38, -.86, 1.56, .22, .6), (1.0, .28, 1.46, .26, .6), (-1.0, -.30, 1.48, .26, .6), (-.34, -.96, 1.44, .24, .6), (.98, -.34, 1.56, .22, .6)]
    for x, y, z, r, f in cl[1:]: limb([(x * .10, y * .10, .80), (x * .5, y * .5, z - .36), (x * .95, y * .95, z - .06)], .075, .03, m, 4)
    hang = bark('#a98458', .35)
    for x, y in ((.70, -.58), (-.52, -.70), (.92, .22), (-.86, -.10), (.60, .66), (.22, -.88)):    # aerial roots that reached the ground
        w = rnd.uniform(-.05, .05); limb([(x, y, 1.45), (x + w, y + w, .9), (x - w, y, .35), (x, y, 0)], .026, .045, hang, 4); limb([(x + .05, y + .03, 1.4), (x - .02, y + .04, .7), (x + .03, y, 0)], .018, .03, hang, 4)
        roots(hang, .05, 5, .14, .05, rnd.uniform(0, 3), (x, y))
    for k in range(16):           # and thin ones still hanging free
        a = rnd.uniform(0, 6.28); q = rnd.uniform(.45, .95); x, y = q * math.cos(a), q * math.sin(a); rod((x, y, 1.5), (x + .02, y, rnd.uniform(.55, .95)), .015, hang, r2=.012, seg=5)
    foliage(cl, ['#548614', '#64961a', '#467610', '#7ca824'], L=.15, tint=.70, wide=.34)


def palmyra():
    q = spline([(0, 0, 0), (.02, -.01, .5), (.06, -.02, 1.3), (.08, 0, 2.1), (.06, .02, 2.62)], 12); m = mat('#7d6a54', .95, noise=.3, scale=12, bump=.6, grain=(1, 1, 2.5)); d = mat('#4b3c2d', .95)
    tube([tuple(p) for p in q], [.155 - .055 * min(1, i / 16) + .012 * (i % 2) for i in range(len(q))], m, seg=14); roots(m, .13, 9, .24, .06)
    for p in q[2::3]: tube([(p[0] + .112 * math.cos(a), p[1] + .112 * math.sin(a), p[2]) for a in (.449 * i for i in range(14))], .012, d, closed=True, seg=5)
    top = Vector((.06, .02, 2.62)); stalk = mat('#8f9a3e', .8); V, F, C = [], [], []
    greens = [lin(g) for g in ('#7a9c2c', '#668a24', '#8eac38', '#567a20')]; dry = [lin(g) for g in ('#a98a4a', '#8f713a')]
    fans = [(a * 2.39996, e) for a, e in enumerate((84, 58, 52, 60, 30, 24, 34, 26, 32, 2, -6, 6, -2, 4, -8, -34, -42, -36, -44, -38))]
    for a, e in fans:           # stiff round fans, each a pleated disc cut into points
        e = R(e + rnd.uniform(-6, 6)); a += rnd.uniform(-.2, .2); o = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); old = e < R(-30)
        ln = rnd.uniform(.42, .54); b = top + o * ln; rod(top, b, .018, stalk, r2=.014, seg=6)
        side = o.cross(UP).normalized() if abs(o.z) < .97 else Vector((1, 0, 0)); nrm = side.cross(o).normalized(); rad = rnd.uniform(.37, .44) * (.7 if old else 1); tone = rnd.choice(dry if old else greens); n = 13
        for k in range(n):
            g = R(-118 + 236 * k / (n - 1)); u = o * math.cos(g) + side * math.sin(g); w = (o * -math.sin(g) + side * math.cos(g)); hw = rad * .115; i0 = len(V); r2 = rad * (1 - .16 * abs(g) / 2) * rnd.uniform(.92, 1.06)
            V += [b, b + u * r2 * .62 - w * hw, b + u * r2 * .62 + nrm * .035, b + u * r2 * .62 + w * hw, b + u * r2 - nrm * .05 - UP * .05]
            F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3), (i0 + 1, i0 + 4, i0 + 2), (i0 + 2, i0 + 4, i0 + 3)]
            lit = (.40 + .75 * max(0, math.sin(e) * .5 + .5)) * rnd.uniform(.86, 1.14); C += [shade(tone, lit * .4), shade(tone, lit * .8), shade(tone, lit * 1.2), shade(tone, lit * .7), shade(tone, lit * 1.35)]
    mesh(V, F, mat('#ffffff', .6, vcol=True), cols=C, smooth=False)
    nut = mat('#4a2f22', .45)
    for k in range(9): a = k * .7; ball(.062, nut, None, top + Vector((.15 * math.cos(a), .15 * math.sin(a), -.10 - .08 * (k % 2))), seg=10)


def fruits(cl, col, r, n, face=.15, long=1.25, stem=.03):
    """Fruit hung on the sides of the leaf balls that face the camera."""
    ms = [mat(c, .45) for c in col]
    for x, y, z, q, *f in cl:
        for k in range(n):
            a = R(-45 + rnd.uniform(-75, 75)); h = rnd.uniform(-.45, .45); s = math.sqrt(1 - h * h); p = (x + math.cos(a) * s * (q + r * .9), y + math.sin(a) * s * (q + r * .9), z + h * q * .75 - stem)
            ball(r, rnd.choice(ms), None, p, (1, 1, long), seg=10)


def mango():
    m = bark('#8d6644')
    limb([(0, 0, 0), (.01, 0, .3), (0, 0, .62)], .16, .12, m); roots(m, .17, 8, .42)
    cl = [(0, 0, 1.72, .44, .8), (.40, -.34, 1.56, .38, .78), (-.42, -.28, 1.58, .38, .78), (.36, .40, 1.58, .38, .78), (-.36, .42, 1.58, .37, .78), (.02, -.62, 1.28, .34, .78), (.66, .02, 1.28, .35, .78), (-.68, .06, 1.30, .34, .78), (.04, .66, 1.28, .34, .78), (.54, -.54, 1.12, .28, .78), (-.50, -.54, 1.14, .28, .78), (.54, .54, 1.12, .28, .78)]
    cl = [(x, y, z + .16, r * .94, f) for x, y, z, r, f in cl if not (x > .5 and y == -.54)]
    for x, y, z, r, f in cl[1:]: limb([(0, 0, .5), (x * .5, y * .5, z - .40), (x * .92, y * .92, z - .08)], .075, .03, m, 4)
    foliage(cl, ['#3a7a18', '#468a1c', '#306a14', '#5c9a22'], L=.19, tint=.95, wide=.21, blades=7, droop=.62)
    fruits([cl[k] for k in (1, 2, 3, 5, 5, 6, 6)], ['#f0a028', '#e88a20', '#f4b838'], .058, 3)


def bush():
    m = bark('#7a5a3a'); cl = []
    for x, y, r, h in ((-.24, .20, .30, .78), (.24, .16, .27, .66), (.02, -.20, .29, .60), (-.36, -.18, .19, .34), (.36, -.22, .20, .32)):
        for k in range(4): a = k * 1.57 + r * 9; limb([(x, y, 0), (x + .08 * math.cos(a), y + .08 * math.sin(a), h * .5), (x + .16 * math.cos(a), y + .16 * math.sin(a), h)], .032, .016, m, 3)
        cl += [(x, y, h, r, .85)]
        if r > .25:
            for k in range(3): a = k * 2.1 + h * 5; cl.append((x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), h - .16, r * .66, .8))
    foliage(cl, ['#6a9c1c', '#7aaa22', '#588a18', '#8cb82c'], L=.125, tint=.84, wide=.30, dens=1.35)
    fruits([c for c in cl if c[3] > .18], ['#f08a1c', '#f6a02a', '#e8701a'], .042, 5, long=1.05, stem=0)


# ------------------------------------------------------------------ rock
def rock(size, at, colour, cuts=13, turn=0., lean=(0, 0), rough=.10, fine=.05):
    """A block split by random flat planes, so it has real facets; sits flat on the ground. colour(p, n) gives the paint."""
    sx, sy, sz = size; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    def cut(co, no):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]; e = bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, clear_outer=True)['geom_cut']
        e = [x for x in e if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.contextual_create(bm, geom=e)
    for k in range(cuts):
        h = 1 - 1.55 * (k + .5) / cuts; a = k * 2.4 + rnd.uniform(-.5, .5) + turn; s = math.sqrt(max(0, 1 - h * h)); n = Vector((s * math.cos(a), s * math.sin(a), h)); cut(n * rnd.uniform(.72, 1.12), n)
    c, s = math.cos(turn), math.sin(turn)
    for v in bm.verts:
        x, y, z = v.co.x * sx, v.co.y * sy, (v.co.z + .55) / 1.5 * sz; v.co = Vector((x * c - y * s + z * lean[0] + at[0], x * s + y * c + z * lean[1] + at[1], z))
    cut(Vector((0, 0, .004)), Vector((0, 0, -1)))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); normals = {}
    for _ in range(6):
        e = [x for x in bm.edges if x.calc_length() > fine]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update(); V, F, C = [], [], []
    for f in bm.faces:
        i0 = len(V); V += [v.co.copy() for v in f.verts]; F.append((i0, i0 + 1, i0 + 2)); C += [colour(v.co, f.normal) for v in f.verts]
    bm.free(); return mesh(V, F, mat('#ffffff', .85, noise=.22, scale=9, bump=.5, vcol=True), cols=C, smooth=False)


def pebbles(n, colour, r0=.42, r1=.60, s=(.035, .07)):
    for k in range(n):
        a = 6.283 * k / n + rnd.uniform(-.2, .2); q = rnd.uniform(r0, r1); z = rnd.uniform(*s); rock((z, z * .8, z * 1.3), (q * math.cos(a), q * math.sin(a)), colour, 7, a)


def wave(p): return math.sin(p.x * 7.1 + p.z * 3) * .5 + math.sin(p.y * 9.3 - p.z * 5.2 + 1) * .3 + math.sin(p.x * 17 + p.y * 13 + p.z * 11) * .2


def paint_stone(p, n):
    a, b, c = lin('#a9a8a4'), lin('#8b8d94'), lin('#c2bdb0')
    w = wave(p); crack = abs(math.sin(p.x * 5 - p.y * 4 + p.z * 6 + w * 1.6)) < .07; k = (.66 + .30 * max(0, n.z)) * (.62 if crack else 1) * (.8 + .2 * min(1, p.z / .15))
    return shade(c if w > .35 else b if w < -.35 else a, k)


def stone():
    paint = paint_stone
    for size, at, cuts, turn, lean in (((.36, .30, .92), (-.12, .16), 11, .4, (.08, 0)), ((.28, .25, .60), (.27, .20), 10, 1.2, (.06, .05)), ((.26, .24, .56), (-.34, -.12), 10, 2.0, (-.05, 0)), ((.32, .25, .50), (.06, -.24), 10, .2, (.04, -.05)), ((.19, .18, .32), (.40, -.14), 9, .9, (0, 0))): rock(size, at, paint, cuts, turn, lean)
    pebbles(14, paint, .50, .66, (.045, .085))


def iron():
    a, b, c = lin('#4e4e58'), lin('#3a3a44'), lin('#74747f'); r1, r2 = lin('#96421a'), lin('#5e2614')
    def paint(p, n):
        w = wave(p); s = math.sin(p.z * 13 - (p.x + p.y) * 9 + w * 2.2); k = (.80 + .42 * max(0, n.z)) * (.75 + .25 * min(1, p.z / .15))
        return shade(r1 if s > .80 else r2 if s > .45 else c if w > .4 else b if w < -.2 else a, k)
    for size, at, cuts, turn, lean in (((.32, .24, .95), (-.16, .16), 9, .5, (.24, .10)), ((.24, .20, .74), (.22, .22), 9, 1.4, (.22, .12)), ((.22, .24, .54), (-.42, -.08), 9, .3, (.16, .10)), ((.28, .20, .52), (-.02, -.22), 9, .8, (.24, .10)), ((.19, .18, .40), (.34, -.12), 9, 2.2, (.16, .12))): rock(size, at, paint, cuts, turn, lean)
    pebbles(13, paint, .50, .66, (.045, .085))


T = dict(node=True, side=170, colours=48)
if __name__ == '__main__': run({'tree0': dict(T, fn=sal, up=200), 'tree1': dict(T, fn=banyan, up=190), 'tree2': dict(T, fn=palmyra, up=200), 'tree3': dict(T, fn=mango), 'berry': dict(T, fn=bush), 'stone': dict(T, fn=stone), 'iron': dict(T, fn=iron)})
