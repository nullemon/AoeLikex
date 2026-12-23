"""Pixel-style trees, fruit bushes and rock outcrops. See kit.py for how to run."""
from kit import *
import bmesh
from mathutils import noise as pn

UP = Vector((0, 0, 1))
pa.team_of = lambda rgb: np.zeros(rgb.shape[:-1], bool)      # nothing here wears the player's colour: keep dark browns from being taken for it


# ------------------------------------------------------------------ foliage
def shade(c, k): return [x * k for x in c]


SUN, EYE = Vector((-.233, -.50, .833)), Vector((.612, -.612, .5))


def foliage(clumps, greens, L=.075, wide=.5, blades=7, dens=1., droop=.35, floor=-.75, tint=1., core=.50, ragged=.16, warm='#a8b83a', cool='#1f4a1c', under='#1c3010', hang=0.):
    """Loose sprigs of small leaves around a set of balls (x, y, z, r[, flatness]).
    Every leaf is shaded as part of its leaf mass and of the whole crown, so the masses read as light tops and dark hollows."""
    V, F, C, N = [], [], [], []; tones = [lin(g) for g in greens]; warm, cool = lin(warm), lin(cool); dark = mat(under, 1, noise=.6, scale=9)
    z0, z1 = min(c[2] - c[3] for c in clumps), max(c[2] + c[3] for c in clumps); mid = Vector((sum(c[0] for c in clumps) / len(clumps), sum(c[1] for c in clumps) / len(clumps), z0 + (z1 - z0) * .42))
    ext = max(max(abs(c[0] - mid.x), abs(c[1] - mid.y)) + c[3] for c in clumps); base = tones[0]
    for x, y, z, r, *fl in clumps:
        fl = fl[0] if fl else .75; c = Vector((x, y, z))
        if core and r > .2: ball(r * core, dark, None, c - UP * r * .06, (1, 1, fl), seg=12)
        mass = rnd.uniform(.86, 1.14); hue = rnd.uniform(-1, 1); q1, q2, q3 = (rnd.uniform(0, 6.28) for _ in range(3))
        n = int(dens * 28 * (r / L) ** 2 / blades * (wide / .5) ** -.5) + 5
        for i in range(n):
            h = 1 - 2 * (i + .5) / n + rnd.uniform(-.06, .06); a = i * 2.39996 + rnd.uniform(-.5, .5)
            if h < floor or h > 1: continue
            s = math.sqrt(max(0, 1 - h * h)); d = Vector((s * math.cos(a), s * math.sin(a), h))
            lump = 1 + .13 * math.sin(3 * a + q1 + 2 * h) + .10 * math.sin(5 * h + q2 + 2 * a) + .07 * math.sin(7 * a + q3)     # not a perfect ball
            if h < -.2 and rnd.random() < .45: continue
            deep = rnd.random() ** 2; rr = r * lump * (1.0 - .30 * deep + (ragged if rnd.random() < .12 else 0))
            p = c + Vector((d.x, d.y, d.z * fl)) * rr; big = (p - mid) / ext; nr = (d * .6 + big * .7 + UP * .12).normalized()
            out = (d + Vector((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(-.5, .4) - hang))).normalized(); t1 = out.orthogonal().normalized(); t2 = out.cross(t1)
            lit = tint * mass * (.42 + .92 * max(0, .5 + .5 * nr.dot(SUN)) ** 1.7) * (1 - .42 * deep) * (.70 + .38 * (p.z - z0) / (z1 - z0)) * rnd.uniform(.90, 1.10) * (1 if h > -.15 else .62)
            tone = rnd.choice(tones); g = max(0, hue) * .22 + max(0, lit - .95) * .30; tone = mixed(tone, warm, min(.45, g)); tone = mixed(tone, cool, min(.5, max(0, -hue) * .22 + max(0, .62 - lit) * .6))
            for k in range(blades):
                b0 = 6.283 * k / blades + rnd.uniform(-.4, .4); o = (out * rnd.uniform(.1, .9) + t1 * math.cos(b0) + t2 * math.sin(b0) - UP * droop).normalized(); ln = L * rnd.uniform(.75, 1.25); st = p + out * ln * rnd.uniform(-.7, .5) + o * ln * .12
                fc = nr * .7 + EYE * .5 + SUN * .7 + Vector([rnd.uniform(-.5, .5) for _ in range(3)]); sd = o.cross(fc)
                if sd.length < .01: continue
                sd = sd.normalized() * ln * wide * .5; i0 = len(V); V += [st, st + o * ln * .45 + sd, st + o * ln, st + o * ln * .45 - sd]; N += [nr] * 4
                F.append((i0, i0 + 1, i0 + 2, i0 + 3) if sd.cross(o).dot(EYE) > 0 else (i0 + 3, i0 + 2, i0 + 1, i0)); g = lit * rnd.uniform(.86, 1.14); C += [shade(tone, g * .72), shade(tone, g), shade(tone, g * 1.18), shade(tone, g)]
    ob = mesh(V, F, mat('#ffffff', .75, vcol=True), cols=C); ob.data.normals_split_custom_set_from_vertices(N); return ob


def bark(col, noise=.45): return mat(col, .95, noise=noise, scale=18, bump=1., grain=(1.8, 1.8, .22))


def roots(m, r, n, reach, z=.16, a0=.4, at=(0, 0)):
    for k in range(n):
        a = a0 + 6.283 * k / n + rnd.uniform(-.2, .2); q = reach * rnd.uniform(.8, 1.15); c, s = math.cos(a), math.sin(a); b = a + rnd.uniform(-.4, .4)
        tube([(at[0] + c * r * .35, at[1] + s * r * .35, z * 1.7), (at[0] + c * r * .85, at[1] + s * r * .85, z * .7), (at[0] + c * q * .7, at[1] + s * q * .7, .045), (at[0] + c * q * .7 + math.cos(b) * q * .4, at[1] + s * q * .7 + math.sin(b) * q * .4, .012)], [r * .5, r * .42, r * .24, .012], m)


def limb(pts, r0, r1, m, sub=5, seg=10):
    """A branch. Its rings keep one direction, so the skin never twists shut on a bend."""
    q = [Vector(p) for p in spline(pts, sub)]; n = len(q) - 1; V = []
    ref = Vector((0, 0, 1)) if abs((q[-1] - q[0]).normalized().z) < .5 else Vector((1, .3, 0))
    for i, p in enumerate(q):
        d = (q[min(i + 1, n)] - q[max(i - 1, 0)]).normalized(); u = (ref - d * ref.dot(d)).normalized(); w = d.cross(u); r = r0 + (r1 - r0) * i / n
        V += [p + (u * math.cos(6.2832 * k / seg) + w * math.sin(6.2832 * k / seg)) * r for k in range(seg)]
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n) for k in range(seg)]
    return mesh(V, F + [tuple(range(n * seg, n * seg + seg))], m)


def jit(cl, k=.03):
    """The same crown never twice: move and resize the leaf masses a little."""
    return [(x + rnd.uniform(-k, k), y + rnd.uniform(-k, k), z + rnd.uniform(-k, k), r * rnd.uniform(.93, 1.07), f) for x, y, z, r, f in cl]


def sal():
    """Tall and upright, straight grey-brown trunk, leaf masses in loose storeys."""
    m = bark('#857361', .5)
    limb([(0, 0, 0), (.02, 0, .5), (-.01, .02, 1.2), (.03, 0, 1.9), (0, 0, 2.75)], .118, .04, m); roots(m, .12, 7, .32, .15)
    cl = jit([(.02, .02, 3.02, .26, .95), (.20, -.16, 2.80, .24, .85), (-.24, -.06, 2.74, .26, .85), (.06, .28, 2.72, .26, .85), (.40, .06, 2.42, .26, .72), (-.06, -.38, 2.40, .27, .72), (-.44, .04, 2.34, .27, .72), (.04, .44, 2.32, .26, .72), (.02, .02, 2.46, .26, .8),
         (.46, -.30, 2.04, .24, .66), (-.36, -.38, 1.94, .25, .66), (-.42, .36, 1.98, .24, .66), (.42, .38, 1.90, .25, .66), (.10, -.46, 1.66, .18, .66), (-.50, -.04, 1.62, .15, .66)])
    for x, y, z, r, f in cl[3:]: limb([(0, 0, z - .46), (x * .5, y * .5, z - .26), (x * .95, y * .95, z - .04)], .042, .016, m, 3)
    foliage(cl, ['#587f2c', '#638532', '#4b7228', '#70913c'], L=.078, wide=.62, tint=1.03, dens=1.15, warm='#9aa64a')


def banyan():
    """Broad, low and dark, standing on its own aerial roots."""
    m = bark('#8a7552', .5)
    for k, (dx, dy) in enumerate(((.10, .02), (-.10, .06), (.02, -.11), (-.03, .12), (.09, -.08), (0, 0))):      # a trunk of fused stems
        a = 1.26 * k; limb([(dx * 2.0, dy * 2.0, 0), (dx * 1.1, dy * 1.1, .4), (dx * .8 + .05 * math.cos(a), dy * .8 + .05 * math.sin(a), .85), (dx * 3.4, dy * 3.4, 1.45)], .12, .065, m)
    roots(m, .22, 10, .56, .15)
    cl = jit([(0, 0, 2.16, .40, .7), (.40, -.36, 1.98, .36, .66), (-.42, -.32, 2.02, .36, .66), (.40, .40, 1.98, .36, .66), (-.38, .40, 2.00, .36, .66), (0, -.72, 1.74, .33, .62), (.78, -.02, 1.74, .34, .62), (-.82, .04, 1.76, .34, .62), (.02, .78, 1.74, .33, .62),
          (.68, -.60, 1.58, .27, .58), (-.66, -.66, 1.54, .28, .58), (.72, .64, 1.52, .28, .58), (-.70, .62, 1.52, .28, .58), (.30, -.92, 1.48, .20, .56), (1.02, .28, 1.48, .22, .56), (-1.02, -.30, 1.48, .23, .56), (-.30, -1.0, 1.44, .19, .56), (1.02, -.32, 1.52, .20, .56)], .04)
    for x, y, z, r, f in cl[1:]: limb([(x * .10, y * .10, .80), (x * .5, y * .5, z - .36), (x * .95, y * .95, z - .06)], .072, .026, m, 4)
    hang = bark('#a08c62', .35)
    for x, y in ((.70, -.58), (-.52, -.70), (.92, .22), (-.86, -.10), (.60, .66), (.22, -.88)):    # aerial roots that reached the ground
        w = rnd.uniform(-.05, .05); limb([(x, y, 1.5), (x + w, y + w, .9), (x - w, y, .35), (x, y, 0)], .022, .038, hang, 4); limb([(x + .05, y + .03, 1.45), (x - .02, y + .04, .7), (x + .03, y, 0)], .014, .026, hang, 4)
        roots(hang, .04, 5, .13, .05, rnd.uniform(0, 3), (x, y))
    for k in range(22):           # and thin ones still hanging free
        a = rnd.uniform(0, 6.28); q = rnd.uniform(.45, .98); x, y = q * math.cos(a), q * math.sin(a); rod((x, y, 1.5), (x + .02, y, rnd.uniform(.60, 1.05)), .012, hang, r2=.008, seg=5)
    foliage(cl, ['#4e7a2a', '#59862e', '#416c26', '#68923a'], L=.082, wide=.66, tint=.95, warm='#86a03a', cool='#173c1c')


def turned(o, side, nrm):
    """Twist a fan on its stalk by chance, but not so that the viewer sees only its edge."""
    for _ in range(6):
        a = rnd.uniform(-.8, .8); s, n = side * math.cos(a) + nrm * math.sin(a), nrm * math.cos(a) - side * math.sin(a)
        if abs(n.dot(EYE)) > .40: break
    return s, n


def palmyra():
    q = spline([(0, 0, 0), (.02, -.01, .5), (.06, -.02, 1.3), (.08, 0, 2.1), (.06, .02, 2.62)], 12); m = mat('#75695a', .95, noise=.4, scale=14, bump=.8, grain=(1, 1, 3)); d = mat('#544a3e', .95)
    tube([tuple(p) for p in q], [.150 - .055 * min(1, i / 16) + .006 * (i % 2) for i in range(len(q))], m, seg=14); roots(m, .13, 11, .22, .06)
    for i in range(1, len(q) - 4, 2):
        p, r = q[i], .150 - .055 * min(1, i / 16); t = rnd.uniform(-.02, .02); tube([(p[0] + r * 1.02 * math.cos(a), p[1] + r * 1.02 * math.sin(a), p[2] + t * math.cos(a)) for a in (.449 * j for j in range(14))], .007, d, closed=True, seg=4)
    top = Vector((.06, .02, 2.62)); V, F, C = [], [], []; stalk = mat('#8f9348', .8); oldstalk = mat('#7d6540', .9)
    greens = [lin(g) for g in ('#62823a', '#527434', '#728f46', '#46662e')]; dry = [lin(g) for g in ('#c0a060', '#a88850', '#d2b476', '#8f7044')]
    fans = [(a * 2.39996, e) for a, e in enumerate((82, 56, 50, 60, 28, 24, 36, 22, 30, 4, -4, 8, -2, 2, -10, 10, 40, 14, -46, -54, -60, -50, -64, -56, -68, -48, -58))]
    for a, e in fans:           # stiff folded fans, cut into separate spikes; the dead ones hang as a skirt
        old = e < -30; e = R(e + rnd.uniform(-6, 6)); a += rnd.uniform(-.2, .2); o = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        ln = rnd.uniform(.20, .34) if old else rnd.uniform(.38, .54); b = top + o * ln - UP * (.16 if old else 0); rod(top, b, .015, oldstalk if old else stalk, r2=.011, seg=5)
        side = o.cross(UP).normalized() if abs(o.z) < .97 else Vector((1, 0, 0)); nrm = side.cross(o).normalized(); side, nrm = turned(o, side, nrm)
        rad = rnd.uniform(.34, .42) * (.78 if old else 1); tone = rnd.choice(dry if old else greens); n = 17; span = R(64 if old else 122); cup = rnd.uniform(.05, .13)
        for k in range(n):
            g = -span + 2 * span * k / (n - 1); u = o * math.cos(g) + side * math.sin(g); w = o * -math.sin(g) + side * math.cos(g); hw = rad * span / n * .60; i0 = len(V); r2 = rad * (1 - .10 * abs(g)) * rnd.uniform(.92, 1.08); f = nrm * cup * rad; tip = UP * rnd.uniform(.02, .06)
            V += [b, b + u * r2 * .60 - w * hw + f * .6, b + u * r2 * .60 + nrm * .022 + f * .6, b + u * r2 * .60 + w * hw + f * .6, b + u * r2 + f * .7 - tip]
            F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3), (i0 + 1, i0 + 4, i0 + 2), (i0 + 2, i0 + 4, i0 + 3)]
            lit = (.95 if old else .52 + .55 * max(0, math.sin(e) * .5 + .5)) * rnd.uniform(.80, 1.14); tn = mixed(tone, dry[0], .5) if not old and rnd.random() < .07 else tone; C += [shade(tn, lit * .5), shade(tn, lit * .75), shade(tn, lit * 1.15), shade(tn, lit * .62), shade(tn, lit * 1.35)]
    mesh(V, F, mat('#ffffff', .6, vcol=True), cols=C, smooth=False)
    nut = mat('#40311c', .45)
    for k in range(12): a = k * .55; ball(.052, nut, None, top + Vector((.17 * math.cos(a), .17 * math.sin(a), -.08 - .09 * (k % 2))), seg=9)


def fruits(cl, col, r, n, face=60, long=1.25, stem=.03, low=-.5, high=.45, out=.75):
    """Fruit hung on the sides of the leaf masses that face the camera."""
    ms = [mat(c, .4) for c in col]
    for x, y, z, q, *f in cl:
        for k in range(n):
            a = R(-45 + rnd.uniform(-face, face)); h = rnd.uniform(low, high); s = math.sqrt(1 - h * h); w = q * 1.06 + r * out; ball(r * rnd.uniform(.88, 1.12), rnd.choice(ms), None, (x + math.cos(a) * s * w, y + math.sin(a) * s * w, z + h * w * .78 - stem), (1, 1, long), seg=9)


def mango():
    """Dense round dome of long hanging leaves, with fruit."""
    m = bark('#77604a', .5)
    limb([(0, 0, 0), (.01, 0, .3), (0, 0, .66)], .155, .115, m); roots(m, .165, 9, .40)
    cl = jit([(0, 0, 1.94, .38, .85), (.36, -.32, 1.76, .33, .8), (-.40, -.26, 1.80, .34, .8), (.34, .38, 1.78, .33, .8), (-.34, .40, 1.80, .33, .8), (.02, -.60, 1.46, .32, .8), (.64, .02, 1.46, .32, .8), (-.68, .04, 1.50, .32, .8), (.04, .66, 1.46, .32, .8), (-.50, -.54, 1.32, .26, .78), (.54, .54, 1.30, .26, .78), (.50, -.46, 1.34, .24, .78), (.02, -.02, 1.70, .36, .8)])
    for x, y, z, r, f in cl[1:-1]: limb([(0, 0, .52), (x * .5, y * .5, z - .42), (x * .92, y * .92, z - .08)], .070, .024, m, 4)
    foliage(cl, ['#3f7a30', '#4a8634', '#346c2c', '#5a963c'], L=.105, wide=.30, blades=8, droop=.75, tint=.98, warm='#8fa63c', cool='#123820', core=.6)
    fruits([cl[k] for k in (1, 2, 5, 5, 6, 6, 9, 11)], ['#e8a02c', '#dc8428', '#eab840', '#c9a83a'], .045, 3, 60, 1.25, .02, -.35, .5, .1)


def bush():
    """Wild fruit bush: low, bright and heavy with ripe orange fruit, so food is spotted at once."""
    m = bark('#7a6450'); cl = []
    for x, y, r, h in ((-.24, .20, .27, .78), (.24, .16, .25, .66), (.02, -.20, .26, .60), (-.36, -.18, .18, .36), (.36, -.22, .19, .34)):
        for k in range(4): a = k * 1.57 + r * 9; limb([(x, y, 0), (x + .08 * math.cos(a), y + .08 * math.sin(a), h * .5), (x + .16 * math.cos(a), y + .16 * math.sin(a), h)], .026, .012, m, 3)
        cl += [(x, y, h, r, .85)]
        if r > .23:
            for k in range(3): a = k * 2.1 + h * 5; cl.append((x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), h - .18, r * .68, .8))
    foliage(cl, ['#6f9a34', '#7ca63c', '#5f8a2e', '#8cb048'], L=.066, wide=.60, tint=1.06, warm='#b4c050', cool='#2c5a20')
    ripe = [c for c in cl if c[1] - c[0] < .25]
    for k in range(3): fruits(ripe, ['#f07a18', '#f49a22', '#e25a14'], .040, 3, 70, 1.05, 0, -.35, .75, .6)


# ------------------------------------------------------------------ rock
def rock(size, at, colour, cuts=13, turn=0., lean=(0, 0), rough=.012, fine=.034):
    """A block split by random flat planes, then weathered: pitted faces, open cracks, worn pale edges. colour(p, n) gives the paint."""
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
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(7):
        e = [x for x in bm.edges if x.calc_length() > fine]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update(); big = max(size); tint = {}
    for v in bm.verts:
        n = v.normal; q = v.co * (2.6 / big ** .5); bend = max([(f.normal - n).length for f in v.link_faces] or [0])
        joint = abs(pn.noise(Vector((q.x + q.z * .3, q.y - q.z * .3, q.z * .7)))); crack = max(0, 1 - joint / .045); pit = pn.fractal(v.co * 11, .8, 2.1, 3)
        tint[v] = (1 + min(.38, bend * .8)) * (1 - .62 * crack) * (1 + .10 * pit)
        if v.co.z > .01: v.co = v.co + n * (pit * rough - crack * .03 * min(1, big * 2) - bend * .012)
    bm.normal_update(); V, F, C = [], [], []
    for f in bm.faces:
        i0 = len(V); V += [v.co.copy() for v in f.verts]; F.append((i0, i0 + 1, i0 + 2)); C += [shade(colour(v.co, f.normal), tint[v]) for v in f.verts]
    bm.free(); return mesh(V, F, mat('#ffffff', .9, noise=.18, scale=16, vcol=True), cols=C, smooth=False)


def pebbles(n, colour, r0=.42, r1=.60, s=(.035, .07)):
    for k in range(n):
        a = 6.283 * k / n + rnd.uniform(-.35, .35); q = rnd.uniform(r0, r1); z = s[0] + (s[1] - s[0]) * rnd.random() ** 2; rock((z, z * rnd.uniform(.6, .95), z * rnd.uniform(.8, 1.4)), (q * math.cos(a), q * math.sin(a)), colour, 7, a)


def ground_shade(p): return .62 + .38 * min(1, p.z / .14)


def paint_stone(p, n):
    """Warm weathered grey, buff in places, with grey-green and ochre lichen on the upper sides."""
    w = pn.fractal(p * 3.2, .9, 2, 3); c = mixed(lin('#a39c90'), lin('#c0b49e') if w > 0 else lin('#7f7c78'), min(1, abs(w) * 1.8))
    if n.z > .15:
        t = pn.fractal(p * 7 + Vector((3, 7, 1)), .8, 2, 3)
        if t > .30: c = mixed(c, lin('#8d9466'), .65)
        elif t < -.52: c = mixed(c, lin('#b09a62'), .6)
    return shade(c, (.60 + .26 * max(0, n.z)) * ground_shade(p))


def stone():
    for size, at, cuts, turn, lean in (((.34, .28, .90), (-.14, .18), 10, .4, (.07, 0)), ((.27, .23, .64), (.27, .22), 9, 1.2, (.06, .05)), ((.24, .22, .60), (-.36, -.10), 9, 2.0, (-.05, 0)), ((.30, .23, .44), (.04, -.24), 9, .2, (.04, -.05)), ((.19, .17, .34), (.38, -.12), 8, .9, (0, 0)),
                                       ((.13, .11, .20), (-.26, -.38), 8, 1.9, (0, 0)), ((.11, .10, .15), (.30, -.36), 8, 2.7, (0, 0))): rock(size, at, paint_stone, cuts, turn, lean)
    pebbles(24, paint_stone, .46, .68, (.022, .075))


def paint_iron(p, n):
    """Near-black ore in thin tilted beds, rust-red where the bands weather out."""
    w = pn.fractal(p * 4, .9, 2, 3); bed = p.z * 1.0 - (p.x + p.y) * .62 + w * .035; s = math.sin(bed * 21) + .5 * math.sin(bed * 47 + 1)
    c = mixed(lin('#383a38'), lin('#5c5c62'), min(1, max(0, w + .35))); c = mixed(c, lin('#86401a'), .95) if s > .74 else mixed(c, lin('#4a3018'), .8) if s > .40 else c
    if s > 1.25: c = mixed(c, lin('#9a5a30'), .6)
    return shade(c, (.82 + .30 * max(0, n.z)) * ground_shade(p))


def iron():
    for size, at, cuts, turn, lean in (((.30, .20, .98), (-.16, .18), 8, .5, (.26, .10)), ((.24, .17, .78), (.22, .22), 8, 1.0, (.24, .12)), ((.22, .20, .58), (-.42, -.06), 8, .3, (.18, .10)), ((.28, .17, .52), (-.02, -.22), 8, .7, (.26, .10)), ((.19, .15, .40), (.34, -.12), 8, .9, (.18, .12)),
                                       ((.13, .10, .18), (-.30, -.36), 8, 1.9, (0, 0)), ((.12, .10, .15), (.26, -.38), 8, 2.7, (0, 0))): rock(size, at, paint_iron, cuts, turn, lean)
    pebbles(22, paint_iron, .46, .68, (.022, .072))


T = dict(node=True, side=170, colours=48)
if __name__ == '__main__': run({'tree0': dict(T, fn=sal, up=200), 'tree1': dict(T, fn=banyan, up=190), 'tree2': dict(T, fn=palmyra, up=200), 'tree3': dict(T, fn=mango), 'tree4': dict(T, fn=sal, up=200, seed=21), 'tree5': dict(T, fn=banyan, up=190, seed=33), 'berry': dict(T, fn=bush), 'stone': dict(T, fn=stone), 'iron': dict(T, fn=iron)})
