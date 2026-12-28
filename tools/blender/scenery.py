"""Pixel-style trees, fruit bushes and rock outcrops. See kit.py for how to run."""
from kit import *
import bmesh
from mathutils import noise as pn

UP = Vector((0, 0, 1))
pa.team_of = lambda rgb: np.zeros(rgb.shape[:-1], bool)      # nothing here wears the player's colour: keep dark browns from being taken for it


# ------------------------------------------------------------------ foliage
def shade(c, k): return [x * k for x in c]


LEAVES = {}      # name of a leaf mesh -> the normal its shading was worked out with (None: plain leaves); stages.py turns both when a tree falls
FRUIT = []       # names of the fruit, so that stages.py can pick them


SUN, EYE = Vector((-.233, -.50, .833)), Vector((.612, -.612, .5))


def foliage(clumps, greens, L=.075, wide=.5, blades=7, dens=1., droop=.35, floor=-.75, tint=1., core=.50, ragged=.16, warm='#a8b83a', cool='#1f4a1c', under='#1c3010', hang=0., heart=False):
    """Loose sprigs of small leaves around a set of balls (x, y, z, r[, flatness]).
    Every leaf is shaded as part of its leaf mass and of the whole crown, so the masses read as light tops and dark hollows."""
    V, F, C, N = [], [], [], []; tones = [lin(g) for g in greens]; warm, cool = lin(warm), lin(cool); dark = mat(under, 1, noise=.6, scale=9)
    z0, z1 = min(c[2] - c[3] for c in clumps), max(c[2] + c[3] for c in clumps); mid = Vector((sum(c[0] for c in clumps) / len(clumps), sum(c[1] for c in clumps) / len(clumps), z0 + (z1 - z0) * .42))
    ext = max(max(abs(c[0] - mid.x), abs(c[1] - mid.y)) + c[3] for c in clumps); base = tones[0]
    for x, y, z, r, *fl in clumps:
        fl = fl[0] if fl else .75; c = Vector((x, y, z))
        if core and r > .2: LEAVES[ball(r * core, dark, None, c - UP * r * .06, (1, 1, fl), seg=12).name] = None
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
                sd = sd.normalized() * ln * wide * .5; i0 = len(V); w_ = .30 if heart else .45; V += [st + o * ln * (.10 if heart else 0), st + o * ln * w_ + sd, st + o * ln * (1.25 if heart else 1), st + o * ln * w_ - sd]; N += [nr] * 4
                F.append((i0, i0 + 1, i0 + 2, i0 + 3) if sd.cross(o).dot(EYE) > 0 else (i0 + 3, i0 + 2, i0 + 1, i0)); g = lit * rnd.uniform(.86, 1.14); C += [shade(tone, g * .72), shade(tone, g), shade(tone, g * 1.18), shade(tone, g)]
    ob = mesh(V, F, mat('#ffffff', .75, vcol=True), cols=C); ob.data.normals_split_custom_set_from_vertices(N); LEAVES[ob.name] = N; return ob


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
    LEAVES[mesh(V, F, mat('#ffffff', .6, vcol=True), cols=C, smooth=False).name] = None
    nut = mat('#40311c', .45)
    for k in range(12): a = k * .55; ball(.052, nut, None, top + Vector((.17 * math.cos(a), .17 * math.sin(a), -.08 - .09 * (k % 2))), seg=9)


def fruits(cl, col, r, n, face=60, long=1.25, stem=.03, low=-.5, high=.45, out=.75):
    """Fruit hung on the sides of the leaf masses that face the camera."""
    ms = [mat(c, .4) for c in col]
    for x, y, z, q, *f in cl:
        for k in range(n):
            a = R(-45 + rnd.uniform(-face, face)); h = rnd.uniform(low, high); s = math.sqrt(1 - h * h); w = q * 1.06 + r * out; FRUIT.append(ball(r * rnd.uniform(.88, 1.12), rnd.choice(ms), None, (x + math.cos(a) * s * w, y + math.sin(a) * s * w, z + h * w * .78 - stem), (1, 1, long), seg=9).name)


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


# ------------------------------------------------------------------ more trees of India
def bamboo(n=30, tall=2.75):
    """A dense clump of thorny bamboo: many jointed canes from one foot, bending outwards under feathery leaves."""
    canes = [mat(c, .5, noise=.25, scale=14, grain=(1, 1, .4)) for c in ('#93a248', '#a5a950', '#7c9040', '#b5a655')]; knot = mat('#5b5a2c', .8); cl = []
    for k in range(n):
        q = math.sqrt((k + .5) / n); a = k * 2.39996 + rnd.uniform(-.2, .2); c, s = math.cos(a), math.sin(a); h = tall * (1.06 - .36 * q * q) * rnd.uniform(.86, 1.05); r0 = .27 * q; o = (.16 + .62 * q) * rnd.uniform(.8, 1.2)
        P = [Vector((c * (r0 + o * t ** 2.2), s * (r0 + o * t ** 2.2), h * (t - .13 * q * t ** 4))) for t in [i / 11 for i in range(12)]]
        w = rnd.uniform(.026, .036); m = canes[k % 4]; tube([tuple(p) for p in P], [w * (1 - .75 * i / 11) for i in range(12)], m, seg=6)
        for i in range(1, 8): d = (P[i + 1] - P[i]).normalized() * .010; rod(P[i] - d, P[i] + d, w * (1 - .75 * i / 11) * 1.28, knot, seg=6)
        for i in (6, 8, 9, 10, 11):
            if rnd.random() < .84: p = P[i]; cl.append((p.x + c * .05 + rnd.uniform(-.08, .08), p.y + s * .05 + rnd.uniform(-.08, .08), p.z - .03, rnd.uniform(.13, .20), .75))
    foliage(cl, ['#7d9c3c', '#8eac48', '#6a8a34', '#a0b454'], L=.115, wide=.17, blades=6, dens=.62, droop=.85, floor=-.9, tint=1.02, core=0, ragged=.3, warm='#c2bc5c', cool='#38602a', under='#3a5220', hang=.4)
    for k in range(9): a = k * .7; q = rnd.uniform(.28, .42); rod((q * math.cos(a), q * math.sin(a), 0), (q * 1.1 * math.cos(a), q * 1.1 * math.sin(a), rnd.uniform(.12, .5)), .03, mat('#a48b58', .8), r2=.012, seg=6)      # young shoots


def plinth(r=.62, h=.20):
    """The brick seat that villages build around an old tree: worn courses, trodden earth on top."""
    cols = [mat(c, .95, noise=.3, scale=14, bump=.6) for c in ('#8f5f48', '#9c6d50', '#80503a', '#a07c60', '#77604c')]; core = mat('#4a3626', 1); n = 26
    V = [(r * .95 * math.cos(6.2832 * k / 40), r * .95 * math.sin(6.2832 * k / 40), z) for z in (0, h - .02) for k in range(40)]; mesh(V, [(k, (k + 1) % 40, 40 + (k + 1) % 40, 40 + k) for k in range(40)] + [tuple(range(40, 80))], core)
    for c in range(3):
        for k in range(n):
            if c == 2 and rnd.random() < .05: continue
            a = 6.2832 * (k + .5 * (c % 2)) / n; box(.13, 6.2832 * r / n * .93, h / 3 * .90, ((r - .05) * math.cos(a), (r - .05) * math.sin(a), h * (c + .5) / 3), rnd.choice(cols), rot=(0, 0, math.degrees(a)), jitter=.006)
    ball(r * .90, mat('#8d6c48', 1, noise=.4, scale=9, bump=.8), None, (0, 0, h - .02), (1, 1, .07), seg=30)


def peepal():
    """An old sacred fig on its brick seat: pale fluted trunk, open crown, heart leaves with a light flutter."""
    plinth(); m = bark('#a89a82', .4)
    for k in range(7): a = k * .9; limb([(.17 * math.cos(a), .17 * math.sin(a), .16), (.10 * math.cos(a), .10 * math.sin(a), .55), (.07 * math.cos(a + .5), .07 * math.sin(a + .5), 1.0), (.10 * math.cos(a + .8), .10 * math.sin(a + .8), 1.4)], .10, .06, m)
    roots(m, .2, 8, .40, .34)
    cl = jit([(0, 0, 2.86, .36, .85), (.36, -.30, 2.60, .34, .8), (-.40, -.24, 2.66, .35, .8), (.32, .38, 2.62, .34, .8), (-.36, .36, 2.62, .34, .8), (.04, -.66, 2.22, .31, .75), (.72, .04, 2.20, .32, .75), (-.76, .02, 2.24, .32, .75), (.04, .70, 2.22, .31, .75),
              (.60, -.54, 1.88, .27, .7), (-.60, -.56, 1.86, .27, .7), (.62, .58, 1.86, .26, .7), (-.62, .58, 1.86, .26, .7), (.14, -.86, 1.66, .18, .7), (-.92, -.18, 1.72, .19, .7), (.92, .20, 1.70, .19, .7)], .04)
    for x, y, z, r, f in cl: limb([(x * .06, y * .06, 1.05), (x * .45, y * .45, z - .5), (x * .92, y * .92, z - .06)], .075, .022, m, 4)
    foliage(cl, ['#66893a', '#749642', '#557632', '#84a24c'], L=.085, wide=.80, blades=5, dens=1.15, droop=.9, tint=.98, warm='#aab45a', cool='#28502c', hang=.4, heart=True)
    new = mat('#b5653c', .7)      # a few copper-red young leaves at the tips
    for k in range(20): x, y, z, r, f = rnd.choice(cl); a = R(-45 + rnd.uniform(-70, 70)); ball(.030, new, None, (x + r * 1.04 * math.cos(a), y + r * 1.04 * math.sin(a), z + r * rnd.uniform(-.1, .6)), (1, 1, .5), seg=6)


def neem():
    """Round airy crown of feathery narrow leaves on a short dark trunk that forks early."""
    m = bark('#6e5f50', .55); limb([(0, 0, 0), (.02, .01, .4), (0, 0, .85)], .125, .10, m); roots(m, .13, 7, .30, .13)
    cl = jit([(0, 0, 2.52, .33, .9), (.32, -.28, 2.34, .30, .85), (-.36, -.22, 2.38, .31, .85), (.30, .34, 2.34, .30, .85), (-.32, .34, 2.36, .30, .85), (.02, -.56, 2.00, .28, .8), (.60, .02, 1.98, .29, .8), (-.64, .02, 2.02, .29, .8), (.02, .60, 2.00, .28, .8),
              (.46, -.44, 1.66, .24, .75), (-.48, -.46, 1.64, .24, .75), (.48, .48, 1.64, .23, .75), (-.48, .48, 1.64, .23, .75), (.0, 0, 2.1, .3, .8), (.68, -.18, 1.58, .15, .75), (-.70, -.16, 1.60, .15, .75)])
    for x, y, z, r, f in cl: limb([(0, 0, .72), (x * .42, y * .42, z - .55), (x * .92, y * .92, z - .05)], .060, .018, m, 4)
    foliage(cl, ['#5d8a3a', '#6d9a44', '#4d7a34', '#80a84e'], L=.100, wide=.20, blades=9, dens=.80, droop=.55, tint=1.05, core=.3, ragged=.24, warm='#aab85a', cool='#24502c')
    fruits(cl[1:11], ['#c9c25a', '#b5b84c'], .020, 4, 70, 1.3, .03, -.5, .3, .4)


def palash():
    """Flame of the forest: a small crooked tree, nearly leafless, on fire with orange claw-shaped flowers."""
    m = bark('#7d6d5c', .55); limb([(0, 0, 0), (.05, -.03, .3), (-.02, .03, .65), (.03, 0, 1.0)], .115, .08, m); roots(m, .12, 6, .27, .12); tips = []
    for k in range(12):
        a = k * 2.4; q = .74 * math.sqrt((k + .4) / 12); h = 1.62 + .80 * (1 - q) + rnd.uniform(-.12, .18); c, s = math.cos(a), math.sin(a); p = (c * q * .5 + rnd.uniform(-.06, .06), s * q * .5 + rnd.uniform(-.06, .06), .62 + h * .36); limb([(0, 0, .72 + .03 * k), p, (c * q * .86, s * q * .86, h - .14), (c * q, s * q, h)], .048, .014, m, 4)
        for j in range(4): b = a + (j - 1.5) * .7; e = (c * q + math.cos(b) * .20, s * q + math.sin(b) * .20, h + rnd.uniform(-.08, .20)); limb([(c * q * .8, s * q * .8, h - .18), (c * q + math.cos(b) * .08, s * q + math.sin(b) * .08, h), e], .018, .008, m, 3, 6); tips.append(e)
    cl = [(x, y, z, rnd.uniform(.115, .165), .8) for x, y, z in tips]
    foliage(cl, ['#d8662a', '#e27a34', '#c4501e', '#e89048'], L=.062, wide=.62, blades=6, dens=.95, droop=.1, tint=1.0, core=0, ragged=.3, warm='#f0b060', cool='#8a3014', under='#7a2c14')
    foliage([(x * .92, y * .92, z - .10, .11, .7) for x, y, z in tips[::4]], ['#7f8c44', '#909a50'], L=.09, wide=.8, blades=4, dens=.7, core=0, warm='#b0a858', cool='#4a5a2c')
    for k in range(24): a, q = rnd.uniform(0, 6.28), rnd.uniform(.12, .74); ball(.024, mat(('#cf6428', '#b8501e')[k % 2], .8), None, (q * math.cos(a), q * math.sin(a), .010), (1.3, .8, .4), seg=6)      # fallen flowers


def fronds(top, fans, ln, leaf, tones, dry, sag=.55, n=20, stalk='#8a8a4c', wide=.028, vee=.35):
    """Feather leaves of a palm: arching stalks with a comb of narrow leaflets on both sides."""
    V, F, C = [], [], []; tones = [lin(c) for c in tones]; dry = [lin(c) for c in dry]; st, sd_ = mat(stalk, .7), mat('#94744a', .9)
    for a, e in fans:
        old = e < -25; e = R(e + rnd.uniform(-5, 5)); a += rnd.uniform(-.15, .15); H = Vector((math.cos(a), math.sin(a), 0)); L = ln * rnd.uniform(.88, 1.1) * (.72 if old else 1); g = sag * rnd.uniform(.8, 1.2) * (.4 if old else 1); side = Vector((-H.y, H.x, 0))
        P = lambda t: top + H * (L * math.cos(e) * t) + UP * (L * (math.sin(e) * t - g * t * t)); pts = [P(i / 8) for i in range(9)]; tube([tuple(p) for p in pts], [.019 * (1 - .8 * i / 8) for i in range(9)], sd_ if old else st, seg=5); tone = rnd.choice(dry if old else tones)
        for i in range(n):
            t = .16 + .84 * (i + .5) / n; p = P(t); fw = (P(min(1, t + .04)) - P(t - .04)).normalized(); up = side.cross(fw).normalized(); up = up if up.z > 0 else -up; w = leaf * math.sin(math.pi * min(1, .18 + t * .80)) ** .7 * rnd.uniform(.85, 1.12)
            for s in (-1, 1):
                d = (side * s * .80 + fw * .55 + up * vee - UP * (.35 * t + (.5 if old else 0))).normalized(); q = p + d * w - UP * w * .22; mid_ = p + d * w * .5 + up * .01; b = fw * wide; i0 = len(V); V += [p - b * .5, mid_ - b, q, mid_ + b, p + b * .5]; F.append((i0, i0 + 1, i0 + 2, i0 + 3, i0 + 4))
                nr = up * .8 + side * s * -.3; lit = (.50 + .62 * max(0, nr.normalized().dot(SUN)) + .10 * t) * rnd.uniform(.80, 1.16) * (.85 if e < 0 else 1); C += [shade(tone, lit * k) for k in (.6, .85, 1.3, 1.05, .7)]
    LEAVES[mesh(V, F, mat('#ffffff', .55, vcol=True), cols=C, smooth=False).name] = None


def datepalm():
    """Wild date palm: rough trunk studded with old leaf bases, a dense grey-green ball of a crown, strings of orange fruit."""
    q = spline([(0, 0, 0), (-.02, .01, .6), (.03, 0, 1.3), (.06, .01, 1.9)], 10); m = mat('#6f5c44', .95, noise=.4, scale=16, bump=.8); base = [mat(c, .95) for c in ('#8d7452', '#7b6446', '#5f4b34')]; roots(m, .13, 9, .22, .07)
    tube([tuple(p) for p in q], .105, m, seg=12); z = .10; k = 0
    while z < 1.86:           # the stumps of old leaves wind up the trunk
        a = k * 2.39996; t = z / 1.9 * (len(q) - 1); c = q[int(t)]; d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((c[0], c[1], z)); rod(p + d * .085, p + d * .155 + UP * .075, .034, base[k % 3], r2=.022, seg=5); z += .0165; k += 1
    top = Vector((.06, .01, 1.94)); fans = [(k * 2.39996, e) for k, e in enumerate((84, 74, 70, 64, 60, 54, 50, 46, 44, 40, 36, 32, 30, 26, 24, 20, 16, 14, 10, 6, 4, 0, -4, -8, -10, -14, -18, -40, -52, -46, -60, -56))]
    fronds(top, fans, .92, .20, ('#6c8a52', '#7b9860', '#5d7a48', '#8aa268'), ('#b09058', '#9a7c4a', '#c0a26a'), sag=.42, n=22, wide=.016, vee=.55); ball(.13, mat('#6a5232', 1), None, top)
    nut = [mat(c, .5) for c in ('#d08a30', '#c07428', '#dda244')]
    for a in (-70, -30, 15, -115):
        d = Vector((math.cos(R(a)), math.sin(R(a)), 0)); e = top + d * .30 - UP * .16; limb([top + d * .06, top + d * .20 + UP * .04, e], .014, .010, mat('#c98f3c', .7), 4, 5)
        for j in range(26): ball(.021, nut[j % 3], None, e + Vector((rnd.uniform(-.075, .075), rnd.uniform(-.075, .075), -rnd.uniform(0, .26))), (1, 1, 1.4), seg=6)


def coconut():
    """Slender leaning ringed trunk, long drooping feather leaves, green and gold nuts."""
    q = spline([(-.16, .05, 0), (-.10, .03, .4), (.02, 0, 1.2), (.14, -.03, 2.1), (.18, -.04, 2.85)], 10); m = mat('#94866f', .95, noise=.35, scale=14, bump=.6, grain=(1, 1, 3)); d = mat('#65594a', .95)
    tube([tuple(p) for p in q], [.105 - .045 * min(1, i / 14) for i in range(len(q))], m, seg=12); roots(m, .10, 10, .20, .06, at=(-.16, .05))
    for i in range(2, len(q) - 1, 2): p, r = q[i], .105 - .045 * min(1, i / 14); tube([(p[0] + r * 1.03 * math.cos(a), p[1] + r * 1.03 * math.sin(a), p[2]) for a in (.5236 * j for j in range(12))], .005, d, closed=True, seg=4)
    top = Vector((.18, -.04, 2.86)); fans = [(k * 2.39996, e) for k, e in enumerate((88, 78, 74, 66, 60, 54, 48, 42, 38, 34, 28, 24, 18, 14, 8, 4, 0, -6, -12, -18, -48, -58))]
    fronds(top, fans, 1.12, .27, ('#5f8436', '#6d9240', '#50762e', '#7e9c4a'), ('#b8964e', '#a4803e'), sag=.62, n=24, wide=.019, vee=.05, stalk='#a3a250')
    nut = [mat(c, .45) for c in ('#8a9a3a', '#b08c38', '#7a8c34')]
    for k in range(11): a = k * .62; ball(.066, nut[k % 3], None, top + Vector((.15 * math.cos(a), .15 * math.sin(a), -.09 - .09 * (k % 2))), (1, 1, 1.2), seg=10)


def ashoka():
    """The ashoka of old poems: a small, dense, dark tree with hanging leaves and flat heads of orange-red flowers."""
    m = bark('#6b5a4a', .5); limb([(0, 0, 0), (.01, 0, .4), (0, .01, .9)], .105, .08, m); roots(m, .11, 7, .26, .12)
    cl = jit([(0, 0, 2.26, .30, .95), (.26, -.24, 2.02, .29, .9), (-.30, -.20, 2.06, .29, .9), (.26, .28, 2.04, .28, .9), (-.28, .28, 2.04, .28, .9), (.0, -.46, 1.64, .28, .9), (.50, .0, 1.62, .28, .9), (-.52, .02, 1.66, .28, .9), (.02, .50, 1.64, .27, .9), (.36, -.36, 1.28, .22, .85), (-.38, -.36, 1.28, .22, .85), (.38, .38, 1.28, .21, .85), (0, 0, 1.7, .36, .9)])
    for x, y, z, r, f in cl[:-1]: limb([(0, 0, .55), (x * .45, y * .45, z - .4), (x * .92, y * .92, z - .06)], .050, .018, m, 4)
    foliage(cl, ['#35702f', '#407c36', '#2c602a', '#4f8a40'], L=.105, wide=.26, blades=8, droop=1.0, tint=1.0, warm='#84a040', cool='#123a22', core=.42, hang=.3)
    col = [mat(c, .7) for c in ('#e08a34', '#d8662a', '#c84824', '#eaa648')]
    for x, y, z, r, f in cl[1:12]:
        for k in range(4):
            a = R(-45 + rnd.uniform(-85, 85)); h = rnd.uniform(-.2, .8); s = math.sqrt(1 - h * h); p = Vector((x + math.cos(a) * s * r * 1.04, y + math.sin(a) * s * r * 1.04, z + h * r * f * 1.05))
            for j in range(20): ball(rnd.uniform(.010, .017), col[(j + k) % 4], None, p + Vector((rnd.uniform(-.075, .075), rnd.uniform(-.075, .075), rnd.uniform(-.025, .025))), seg=5)


# ------------------------------------------------------------------ rock
def rock(size, at, colour, cuts=13, turn=0., lean=(0, 0), rough=.012, fine=.034, broken=(), fresh=None):
    """A block split by random flat planes, then weathered: pitted faces, open cracks, worn pale edges. colour(p, n) gives the paint.
    broken: planes (point, normal) where pickaxes have taken a piece off; those faces are ragged and painted by `fresh`."""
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
    cut(Vector((0, 0, .004)), Vector((0, 0, -1))); new = bm.faces.layers.int.new('new')
    for co, no in broken:
        old = set(bm.faces); cut(Vector(co), Vector(no).normalized())
        for f in bm.faces:
            if f not in old and f.normal.dot(Vector(no).normalized()) > .95: f[new] = 1
    if not bm.faces: bm.free(); return None
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(7):
        e = [x for x in bm.edges if x.calc_length() > fine]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update(); big = max(size); tint = {}; hit = {v: all(f[new] for f in v.link_faces) for v in bm.verts}
    for v in bm.verts:
        n = v.normal; q = v.co * (2.6 / big ** .5); bend = max([(f.normal - n).length for f in v.link_faces] or [0])
        joint = abs(pn.noise(Vector((q.x + q.z * .3, q.y - q.z * .3, q.z * .7)))); crack = max(0, 1 - joint / .045); pit = pn.fractal(v.co * 11, .8, 2.1, 3)
        tint[v] = (1 + min(.38, bend * .8)) * (1 - .62 * crack) * (1 + .10 * pit)
        if hit[v]:      # a break is stepped, with sharp dark chinks
            chip = pn.cell(v.co * 9) ; tint[v] = 1 + .20 * chip - .55 * crack; v.co = v.co + n * (.022 * chip - .02 * crack) * min(1, big * 3); continue
        if v.co.z > .01: v.co = v.co + n * (pit * rough - crack * .03 * min(1, big * 2) - bend * .012)
    bm.normal_update(); V, F, C = [], [], []
    for f in bm.faces:
        i0 = len(V); V += [v.co.copy() for v in f.verts]; F.append((i0, i0 + 1, i0 + 2)); C += [shade((fresh if f[new] else colour)(v.co, f.normal), tint[v]) for v in f.verts]
    bm.free(); return mesh(V, F, mat('#ffffff', .9, noise=.18, scale=16, vcol=True), cols=C, smooth=False)


def pebbles(n, colour, r0=.42, r1=.60, s=(.035, .07)):
    for k in range(n):
        a = 6.283 * k / n + rnd.uniform(-.35, .35); q = rnd.uniform(r0, r1); z = s[0] + (s[1] - s[0]) * rnd.random() ** 2; rock((z, z * rnd.uniform(.6, .95), z * rnd.uniform(.8, 1.4)), (q * math.cos(a), q * math.sin(a)), colour, 7, a)


def hew(left, i, size, at, colour, cuts, turn, lean, fresh):
    """A rock from which pieces have been broken: the same block as in the whole outcrop, cut by ragged slanting planes."""
    k = 1 if left is None else left[i]; z = size[2] * k; a = i * 2.1 + k * 5; planes = [] if k >= 1 else [((at[0] + lean[0] * z, at[1] + lean[1] * z, z), (.30 + .25 * math.cos(a), -.30 + .25 * math.sin(a), 1)), ((at[0] + lean[0] * z + size[0] * .45, at[1] - size[1] * .45, z * .6), (.9, -.9, .55 + .3 * math.sin(a * 2)))]
    o = rock(size, at, colour, cuts, turn, lean, broken=planes, fresh=fresh)
    if k <= 0.02 and o: bpy.data.objects.remove(o)


def ground_shade(p): return .62 + .38 * min(1, p.z / .14)


def paint_stone(p, n):
    """Warm weathered grey, buff in places, with grey-green and ochre lichen on the upper sides."""
    w = pn.fractal(p * 3.2, .9, 2, 3); c = mixed(lin('#a39c90'), lin('#c0b49e') if w > 0 else lin('#7f7c78'), min(1, abs(w) * 1.8))
    if n.z > .15:
        t = pn.fractal(p * 7 + Vector((3, 7, 1)), .8, 2, 3)
        if t > .30: c = mixed(c, lin('#8d9466'), .65)
        elif t < -.52: c = mixed(c, lin('#b09a62'), .6)
    return shade(c, (.60 + .26 * max(0, n.z)) * ground_shade(p))


def stone(left=None):
    """left: what the pickaxes have spared, as a share of each rock's height; 1 is untouched, 0 gone (stages.py)."""
    for i, (size, at, cuts, turn, lean) in enumerate((((.34, .28, .90), (-.14, .18), 10, .4, (.07, 0)), ((.27, .23, .64), (.27, .22), 9, 1.2, (.06, .05)), ((.24, .22, .60), (-.36, -.10), 9, 2.0, (-.05, 0)), ((.30, .23, .44), (.04, -.24), 9, .2, (.04, -.05)), ((.19, .17, .34), (.38, -.12), 8, .9, (0, 0)),
                                       ((.13, .11, .20), (-.26, -.38), 8, 1.9, (0, 0)), ((.11, .10, .15), (.30, -.36), 8, 2.7, (0, 0)))): hew(left, i, size, at, paint_stone, cuts, turn, lean, lambda p, n: shade(mixed(lin('#e2d8c0'), lin('#c3b490'), .5 + .5 * pn.noise(p * 5)), (.66 + .24 * max(0, n.z)) * ground_shade(p)))
    pebbles(24, paint_stone, .46, .68, (.022, .075))


GOLD_C = ('#ffcf2e', '#f5b51c', '#ffe066')


def paint_iron(p, n):
    """The rock that bears gold (its key stays `iron`): dark brown rock with broad tilted veins of white quartz, and bright gold running in the quartz."""
    w = pn.fractal(p * 4, .9, 2, 3); bed = p.z * 1.0 - (p.x + p.y) * .62 + w * .05; s = math.sin(bed * 15) + .35 * math.sin(bed * 37 + 1)
    c = mixed(lin('#5e5148'), lin('#7b6a58'), min(1, max(0, w + .35))); k = .78
    if s > .35: c = mixed(lin('#e9e4d8'), lin('#cfc8ba'), min(1, max(0, .5 + w))); k = .92
    if s > .86 and pn.noise(p * 9 + Vector((5, 1, 3))) > -.25: c = lin(GOLD_C[0] if w > 0 else GOLD_C[1]); k = 1.12
    return shade(c, (k + .30 * max(0, n.z)) * ground_shade(p))


def nugget(p, n): return shade(lin(GOLD_C[int(abs(p.x * 97 + p.y * 61)) % 3]), (1.0 + .35 * max(0, n.z)) * ground_shade(p))


def fresh_gold(p, n):
    """A broken face: white quartz, with gold in streaks."""
    s = math.sin((p.z - (p.x + p.y) * .62) * 30 + 2 * pn.noise(p * 6)); return shade(lin(GOLD_C[0]) if s > .70 else mixed(lin('#f1ede2'), lin('#d6cfc0'), .5 + .5 * pn.noise(p * 5)), (.74 + .26 * max(0, n.z)) * ground_shade(p))


def iron(left=None):
    """left: what the pickaxes have spared, as a share of each rock's height; 1 is untouched, 0 gone (stages.py)."""
    for i, (size, at, cuts, turn, lean) in enumerate((((.30, .20, .98), (-.16, .18), 8, .5, (.26, .10)), ((.24, .17, .78), (.22, .22), 8, 1.0, (.24, .12)), ((.22, .20, .58), (-.42, -.06), 8, .3, (.18, .10)), ((.28, .17, .52), (-.02, -.22), 8, .7, (.26, .10)), ((.19, .15, .40), (.34, -.12), 8, .9, (.18, .12)),
                                       ((.13, .10, .18), (-.30, -.36), 8, 1.9, (0, 0)), ((.12, .10, .15), (.26, -.38), 8, 2.7, (0, 0)))): hew(left, i, size, at, paint_iron, cuts, turn, lean, fresh_gold)
    pebbles(16, paint_iron, .46, .68, (.022, .072)); pebbles(9, nugget, .36, .64, (.024, .046))      # washed-out nuggets lie round the foot


# ------------------------------------------------------------------ wide pictures: the opening, the start screen, the credits
# Shared by opening.py and pavilion.py. Full-resolution pictures with a true camera, not sprites. Order of use: wide(), camera(), sunlight(), dusk_sky(), models, shoot() for every layer, finish().
class Net:
    """Writes shader nodes as formulas: n = Net(tree); a = n.noise(n.pos(), 4); n.mix(a > .5, '#aa0000', '#0000aa'). Numbers, colours (hex) and other nodes may be mixed freely."""
    def __init__(s, tree): s.t, s.N, s.L = tree, tree.nodes, tree.links
    def put(s, q, i):
        if isinstance(q, Sk): s.L.new(q.o, i)
        elif isinstance(q, str): i.default_value = (*lin(q), 1) if len(i.default_value) == 4 else lin(q)
        elif isinstance(q, (tuple, list)) and hasattr(i.default_value, '__len__') and len(i.default_value) == 4 and len(q) == 3: i.default_value = (*q, 1)
        else: i.default_value = q
    def node(s, kind, out=0, props=None, **inp):
        n = s.N.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inp.items(): s.put(v, n.inputs[int(k[1:])] if k[0] == '_' and k[1:].isdigit() else n.inputs[k.replace('_', ' ')])
        return Sk(s, n.outputs[out])
    def m(s, op, *a): return s.node('Math', props={'operation': op}, **{'_%d' % i: q for i, q in enumerate(a)})
    def v(s, op, *a, out=0):
        n = s.N.new('ShaderNodeVectorMath'); n.operation = op
        for i, q in enumerate(a): s.put(q, n.inputs['Scale'] if op == 'SCALE' and i == 1 else n.inputs[i])
        return Sk(s, n.outputs[1 if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 0])
    def pos(s, kind='Object'): return s.node('TexCoord', kind)      # Object, Generated, Window; in a world Generated is the direction of view
    def world(s): return s.node('NewGeometry', 'Position')
    def normal(s): return s.node('NewGeometry', 'Normal')
    def split(s, p): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(p.o, n.inputs[0]); return [Sk(s, o) for o in n.outputs]
    def vec(s, x, y, z): return s.node('CombineXYZ', _0=x, _1=y, _2=z)
    def noise(s, p, scale=5., detail=4., rough=.5, twist=0., kind='FBM'):
        n = s.N.new('ShaderNodeTexNoise'); n.noise_type = kind; s.L.new(p.o, n.inputs['Vector'])
        for k, q in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', twist)): s.put(q, n.inputs[k])
        return Sk(s, n.outputs[0])
    def cells(s, p, scale=5., feature='F1', out='Distance', smooth=1.): n = s.N.new('ShaderNodeTexVoronoi'); n.feature = feature; s.L.new(p.o, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; return Sk(s, n.outputs[out])
    def step(s, x, a, b, lo=0., hi=1.): return s.node('MapRange', props={'interpolation_type': 'SMOOTHSTEP'}, _0=x, _1=a, _2=b, _3=lo, _4=hi)
    def mix(s, f, a, b, how='MIX'):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = how; s.put(f, n.inputs[0]); c = [i for i in n.inputs if i.type == 'RGBA']; s.put(a, c[0]); s.put(b, c[1]); return Sk(s, next(o for o in n.outputs if o.type == 'RGBA'))
    def ramp(s, x, *stops):
        """stops: (place 0 to 1, colour hex or grey number)"""
        n = s.N.new('ShaderNodeValToRGB'); s.put(x, n.inputs[0]); e = n.color_ramp.elements
        for i, (p, c) in enumerate(stops): q = e[i] if i < 2 else e.new(p); q.position = p; q.color = (*lin(c), 1) if isinstance(c, str) else (c, c, c, 1)
        return Sk(s, n.outputs[0])
    def bump(s, h, dist=.02, strength=1.): return s.node('Bump', _0=strength, Distance=dist, Height=h)


class Sk:
    """One output of a node, with arithmetic."""
    def __init__(s, n, o): s.n, s.o = n, o
    def __add__(s, q): return s.n.m('ADD', s, q)
    def __sub__(s, q): return s.n.m('SUBTRACT', s, q)
    def __mul__(s, q): return s.n.m('MULTIPLY', s, q)
    def __truediv__(s, q): return s.n.m('DIVIDE', s, q)
    def __pow__(s, q): return s.n.m('POWER', s, q)
    def __gt__(s, q): return s.n.m('GREATER_THAN', s, q)
    def __lt__(s, q): return s.n.m('LESS_THAN', s, q)
    def __rsub__(s, q): return s.n.m('SUBTRACT', q, s)
    __radd__, __rmul__ = __add__, __mul__


def paint_of(name, fn, rough=.85, metal=0., spec=.3):
    """A new surface. fn(net) gives its colour, or a dict of inputs of the Principled shader: {'Base Color': .., 'Roughness': .., 'Normal': ..}."""
    m = bpy.data.materials.new(name); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); n = Net(m.node_tree); r = fn(n); r = r if isinstance(r, dict) else {'Base Color': r}
    for k, q in {'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, **r}.items(): n.put(q, b.inputs[k])
    return m


def wide(w, h, samples=24):
    """An empty scene for a full-resolution picture; colours leave it linear (finish() does the rest)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); s = bpy.context.scene; r, c = s.render, s.cycles; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 5, 2, 2, 3, 24, 0; c.sample_clamp_indirect = 3; c.use_denoising = True; c.use_light_tree = True; r.use_persistent_data = True; r.film_transparent = True
    s.view_settings.view_transform = 'Standard'; s.world = bpy.data.worlds.new('w'); vl = s.view_layers[0]; vl.use_pass_mist = True; m = s.world.mist_settings; m.use_mist = True; m.start, m.depth, m.falloff = 0, 2000, 'LINEAR'; return s


def camera(at, to, lens=35., shift=(0, 0), focus=None, fstop=4.):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 5000; c.clip_start = .05; c.shift_x, c.shift_y = shift; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    bpy.context.view_layer.update(); return o


def sunlight(towards, colour='#ffb060', power=5., soft=1.):
    """towards: from the scene to the sun; colour is light, not paint."""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle = power, lin(colour), R(soft); o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = Vector(towards).to_track_quat('Z', 'Y').to_euler(); return o


def shoot(path, shown, sky=False, samples=None):
    """Renders only `shown` (objects); everything else stays invisible but still casts its shadow and light. Returns light (h, w, 4), premultiplied and linear, and the distance from the camera (h, w)."""
    import OpenEXR
    s = bpy.context.scene; on = {o.name for o in shown}; n = s.cycles.samples
    for o in s.objects:
        if o.type == 'MESH': o.visible_camera = o.name in on
    s.render.film_transparent = not sky; s.cycles.samples = samples or n; f = s.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '16'; s.render.filepath = path; bpy.ops.render.render(write_still=True); s.cycles.samples = n
    ch = {k: c for p in OpenEXR.File(path, separate_channels=True).parts for k, c in p.channels.items()}; g = lambda e: next(np.asarray(c.pixels, np.float32) for k, c in ch.items() if k.endswith(e)); a, m = np.dstack([g('Combined.' + k) for k in 'RGBA']), g('Mist.Z'); k = a[..., 3]; return a, np.where(k > .004, np.clip((m - (1 - k)) / np.maximum(k, .004), 0, 1), 1) * 2000      # at an edge the empty part counts as endlessly far: taken out


def rays(w, h):
    """Direction of view of every pixel, in the world, unit length; and where the camera stands."""
    c = bpy.context.scene.camera; m = np.array(c.matrix_world); f = c.data.view_frame(scene=bpy.context.scene); (x1, y1, z), (x0, y0, _) = f[0], f[2]; X, Y = np.meshgrid(x0 + (x1 - x0) * (np.arange(w) + .5) / w, y1 + (y0 - y1) * (np.arange(h) + .5) / h); d = np.stack([X, Y, np.full_like(X, z)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); return d @ m[:3, :3].T, m[:3, 3]


def air(a, dist, sun, near, away, thick=.012, low=0., fall=6., start=0., most=1., glow=5.):
    """Haze over a picture from shoot(). thick: how fast it closes with distance; low: extra haze lying on the ground, thinning out over `fall` units of height; near / away: its colour towards the sun and away from it (linear)."""
    h, w = dist.shape; d, eye = rays(w, h); t = np.maximum(dist - start, 0); z = d[..., 2] * dist / fall; z0 = max(0, eye[2]) / fall; e = np.where(np.abs(z) < 1e-3, 1, -np.expm1(-np.clip(z, -8, 40)) / np.where(np.abs(z) < 1e-3, 1, z)) * math.exp(-z0); k = np.minimum(1 - np.exp(-t * (thick + low * e)), most)[..., None]
    s = np.clip(d @ np.array(Vector(sun).normalized()), 0, 1)[..., None]; g = s ** glow; c = np.array(near) * g + np.array(away) * (1 - g); out = a.copy(); out[..., :3] = a[..., :3] * (1 - k) + c * k * a[..., 3:]; return out


def over(back, front): return np.concatenate([front[..., :3] + back[..., :3] * (1 - front[..., 3:]), front[..., 3:] + back[..., 3:] * (1 - front[..., 3:])], -1)


def finish(rgb, expose=1., bloom=.10, warm=0., vivid=1.06, fade=.0, edge=.25, grain=.006, blackpoint=.004):
    """From linear light to the finished picture (h, w, 3) 0 to 255: glow round the bright parts, a film-like curve, a little grain, darker corners."""
    from scipy.ndimage import gaussian_filter as G
    h, w = rgb.shape[:2]; x = np.maximum(rgb[..., :3] * expose - blackpoint, 0); hot = np.minimum(x, 12.)
    if bloom: x = x * (1 - bloom) + bloom * sum(np.dstack([G(hot[..., i], w * q) for i in range(3)]) * k for q, k in ((.004, .35), (.018, .35), (.07, .30)))
    M = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]]); M2 = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]])      # the usual fitted film curve
    y = x @ M.T; y = (y * (y + .0245786) - .000090537) / (y * (.983729 * y + .4329510) + .238081); y = np.clip(y @ M2.T, 0, 1); L = y @ np.array([.2126, .7152, .0722]); y = np.clip(L[..., None] + (y - L[..., None]) * vivid, 0, 1); y = y * (1 + np.array([.06, 0, -.08]) * warm)
    Y, X = np.mgrid[0:h, 0:w]; r = np.hypot((X / w - .5) * 1.0, (Y / h - .5) * .8); y = y * (1 - edge * np.clip((r - .25) / .45, 0, 1) ** 1.6)[..., None]; s = np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055); s = fade + s * (1 - fade); return np.clip(s + np.random.default_rng(1).normal(0, grain, (h, w, 1)), 0, 1) * 255


# ================================================================== the big pictures: intro, start screen, credits (opening.py, pavilion.py, credits.py)
# Full-resolution scenes, not sprites. Here 1 unit = 1 metre, +Y is away from the eye, Z up. In order: grand(), eye(), sky(), then models, then haze() last.
class Nodes:
    """Short hand for shader graphs. n = Nodes(tree); n.math('MULTIPLY', a, b); every call returns the output socket; a, b may be sockets or numbers."""
    def __init__(s, tree): s.t = tree; s.N, s.L = tree.nodes, tree.links
    def node(s, kind, out=0, props=None, **ins):
        o = s.N.new('ShaderNode' + kind); [setattr(o, k, v) for k, v in (props or {}).items()]
        for k, v in ins.items(): s.put(o.inputs[int(k[1:])] if k[0] == '_' else o.inputs[k], v)
        return o.outputs[out]
    def put(s, sock, v):
        if hasattr(v, 'links'): s.L.new(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0., c=0., clamp=False): return s.node('Math', 0, dict(operation=op, use_clamp=clamp), _0=a, _1=b, _2=c)
    def vec(s, op, a, b=(0, 0, 0), k=None):
        o = s.N.new('ShaderNodeVectorMath'); o.operation = op; s.put(o.inputs[0], a); s.put(o.inputs[1], b)
        if k is not None: s.put(o.inputs['Scale'], k)
        return o.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']
    def mix(s, f, a, b):
        o = s.N.new('ShaderNodeMix'); o.data_type = 'RGBA'; c = lambda v: lin4(v) if isinstance(v, (str, tuple, list)) else v
        s.put(o.inputs[0], f); s.put(o.inputs[6], c(a)); s.put(o.inputs[7], c(b)); return o.outputs[2]
    def ramp(s, f, stops):
        """stops: (place 0..1, '#colour' or grey value), ..."""
        o = s.N.new('ShaderNodeValToRGB'); s.put(o.inputs[0], f); e = o.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = lin4(c)
        return o.outputs[0]
    def noise(s, at, scale, detail=5, rough=.55, warp=0.): return s.node('TexNoise', 0, None, Vector=at, Scale=scale, Detail=detail, Roughness=rough, Distortion=warp)
    def xyz(s, v): o = s.N.new('ShaderNodeSeparateXYZ'); s.put(o.inputs[0], v); return o.outputs
    def comb(s, x, y, z): return s.node('CombineXYZ', 0, None, X=x, Y=y, Z=z)
    def step(s, a, b, v): return s.node('MapRange', 0, dict(interpolation_type='SMOOTHSTEP'), _0=v, _1=a, _2=b)


def lin4(c, k=1.): return (*[q * k for q in (lin(c) if isinstance(c, str) else (c,) * 3 if isinstance(c, (int, float)) else c)][:3], 1)


VIEW = {}      # what sky() and haze() must agree on: sun direction, colours, place of the eye


def grand(w, h, samples=24, look='AgX - Medium High Contrast', exposure=0., clear=False):
    """Empty scene for a full-resolution picture: Cycles, denoised. clear=True leaves the background transparent, for a layer."""
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); s = bpy.context.scene; r, c = s.render, s.cycles; r.engine = 'CYCLES'
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.debug_use_compact_bvh = True
    r.film_transparent = clear; r.resolution_x, r.resolution_y = w, h; r.image_settings.color_mode = 'RGBA' if clear else 'RGB'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; return s


def eye(at, half, rise, w, h, near=.05):
    """Camera that looks level along +Y, so that upright things stay upright. half: how far one sees to each side at distance 1; rise: share of the picture above the horizon."""
    cam = bpy.data.cameras.new('eye'); o = bpy.data.objects.new('eye', cam); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o; o.location = at; o.rotation_euler = (R(90), 0, 0)
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 18 / half; cam.shift_y = (rise - .5) * h / w; cam.clip_start, cam.clip_end = near, 60000; VIEW['eye'] = Vector(at); return o


def sky(az, el, power=5., colour='#ffd09a', zenith='#4a5f8c', middle='#c3a59a', low='#f6c27c', glow='#ffb04a', cloud=.5, lit='#ffd9a0', shade_='#8a6f86', strength=1., soft=1.2, seed=0., stars=0.):
    """Sun and painted sky. az: degrees to the right of straight ahead (90 = from the right, 180 = from behind); el: height of the sun. cloud 0..1. Returns the sun lamp."""
    d = Vector((math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))); VIEW.update(sun=d, glow=glow, low=low); s = bpy.context.scene
    l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle = power, lin(colour), R(soft); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = Nodes(w.node_tree); v = n.vec('NORMALIZE', n.node('TexCoord', 0)); x, y, z = n.xyz(v); up = n.math('MAXIMUM', z, 0.)
    base = n.ramp(up, [(0, low), (.10, n and middle), (.42, zenith), (1, shade_hex(zenith, .55))]); c = n.math('MAXIMUM', n.vec('DOT_PRODUCT', v, tuple(d)), 0.)
    g = n.math('ADD', n.math('MULTIPLY', n.math('POWER', c, 7.), .55), n.math('MULTIPLY', n.math('POWER', c, 120.), 1.6)); g = n.math('ADD', g, n.math('MULTIPLY', n.math('POWER', c, 2500.), 14.))
    if cloud:
        k = n.math('DIVIDE', 1., n.math('ADD', up, .16)); at = n.comb(n.math('ADD', n.math('MULTIPLY', x, k), seed), n.math('MULTIPLY', n.math('MULTIPLY', y, k), 1.7), seed)
        a = n.noise(at, 1.15, 8, .58, .5); b = n.noise(n.vec('ADD', at, tuple(q * .16 for q in (d.x, d.y, 0))), 1.15, 8, .58, .5); m = n.step(.62 - .30 * cloud, .86 - .30 * cloud, a); m = n.math('MULTIPLY', m, n.step(0., .07, up))
        side = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', a, b), 3.2), .45, clamp=True); side = n.math('ADD', side, n.math('MULTIPLY', n.math('POWER', c, 3.), .45), clamp=True); base = n.mix(n.math('MULTIPLY', m, .92), base, n.mix(side, shade_, lit))
    col = n.vec('ADD', base, n.vec('SCALE', lin4(glow)[:3], k=g))
    if stars: q = n.node('TexVoronoi', 0, None, Vector=v, Scale=160.); col = n.vec('ADD', col, n.vec('SCALE', (1, 1, 1), k=n.math('MULTIPLY', n.math('LESS_THAN', q, .045), n.math('MULTIPLY', n.noise(v, 60), stars))))
    b = n.node('Background', 0, None, Color=col, Strength=strength); out = n.N.new('ShaderNodeOutputWorld'); n.L.new(b, out.inputs[0]); return o


def shade_hex(c, k): return tuple(q * k for q in (lin(c) if isinstance(c, str) else c))


def haze(reach=900., colour='#b9a7a6', sunny='#ffc987', start=20., low=0., tall=60., thick=2.5, strength=1., only=None, skip=(), focus=3.):
    """Air between the eye and the far things, put into every material: call it last. reach: distance at which about two thirds of a thing are lost;
    low, tall, thick: mist lying on the valley floor (height of the floor, how high it reaches, how much denser it is there). skip: names of materials left clear. focus: how closely the sunny colour keeps to the sun."""
    d = VIEW['sun']
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get('aired') or (only and m not in only) or m.name in skip: continue
        n = Nodes(m.node_tree); out = next((q for q in n.N if q.type == 'OUTPUT_MATERIAL' and q.is_active_output), None)
        if not out or not out.inputs[0].links: continue
        m['aired'] = 1; S = out.inputs[0].links[0].from_socket;
        if S.node.type != 'EMISSION': m.cycles.emission_sampling = 'NONE'      # else Cycles takes every leaf that shines through the air for a lamp: gigabytes and noise
        p = n.node('NewGeometry', 0); away = n.vec('SUBTRACT', p, tuple(VIEW['eye'])); L = n.vec('LENGTH', away); z = n.xyz(p)[2]
        dens = n.math('ADD', 1., n.math('MULTIPLY', thick, n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', n.math('SUBTRACT', z, low), 0.), -1. / tall))))
        f = n.math('SUBTRACT', 1., n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', n.math('MAXIMUM', n.math('SUBTRACT', L, start), 0.), -1. / reach), dens)))
        lp = n.N.new('ShaderNodeLightPath'); f = n.math('MULTIPLY', f, n.math('SUBTRACT', 1., lp.outputs['Is Diffuse Ray'])); c = n.math('POWER', n.math('MAXIMUM', n.vec('DOT_PRODUCT', n.vec('NORMALIZE', away), tuple(d)), 0.), focus)
        e = n.node('Emission', 0, None, Color=n.mix(c, colour, sunny), Strength=strength); mx = n.N.new('ShaderNodeMixShader'); n.L.new(f, mx.inputs[0]); n.L.new(S, mx.inputs[1]); n.L.new(e, mx.inputs[2]); n.L.new(mx.outputs[0], out.inputs[0])


def weathered(name, col, dark='#2a1a12', pale=None, size=1., rough=.85, bump=.5, vcol=False, moss=0., spots=.35, wet=0., crack=.0):
    """Old stone, plaster or earth for things near the eye: cloudy colour, grain, dirt in hollows, rubbed edges (needs a fine mesh), stains, moss on top. size: metres of one large blotch. vcol: colour from the mesh attribute 'col', col then tints it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.node('NewGeometry', 0); k = 1. / size; geo = n.N.new('ShaderNodeNewGeometry')
    a, f, g = n.noise(at, 1.4 * k, 6, .6, .3), n.noise(at, 9 * k, 6, .65), n.noise(at, 70 * k, 4, .7); base = n.node('Attribute', 0, dict(attribute_name='col')) if vcol else None
    c = n.vec('SCALE', n.vec('MULTIPLY', base, lin4(col)[:3]) if vcol else lin4(col)[:3], k=n.math('ADD', .55, n.math('ADD', n.math('MULTIPLY', a, .55), n.math('MULTIPLY', g, .35))))
    c = n.mix(n.math('MULTIPLY', n.step(.52, .72, f), spots), c, dark); pt = geo.outputs['Pointiness']; c = n.mix(n.math('MULTIPLY', n.step(.50, .42, pt), .75), c, dark)
    if pale: c = n.mix(n.math('MULTIPLY', n.step(.52, .60, n.math('ADD', pt, n.math('MULTIPLY', n.math('SUBTRACT', f, .5), .08))), .7), c, pale)
    if moss: c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', n.step(.2, .8, n.xyz(geo.outputs['Normal'])[2]), n.step(.45, .62, a)), moss), c, '#4a5426')
    h = n.math('ADD', n.math('MULTIPLY', f, .7), n.math('MULTIPLY', g, .35))
    if crack: v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.vec('ADD', at, n.vec('SCALE', n.node('TexNoise', 1, None, Vector=at, Scale=3 * k), k=.35 * size)), Scale=1.1 * k); e = n.step(.0, .012, v); h = n.math('ADD', h, n.math('MULTIPLY', e, crack)); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1., e), .6 * min(1, crack)), c, dark)
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('SUBTRACT', rough, n.math('MULTIPLY', n.step(.4, .7, a), wet))); bp = n.N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02 * size; n.put(bp.inputs['Height'], h); n.L.new(bp.outputs[0], b.inputs['Normal']); return m


def surface(X, Y, Z, m, col=None, closed=False, keep=None, smooth=True):
    """Fast mesh from grids of points (rows, columns); col: rows x columns x 3 linear colours; closed: the last column joins the first; keep: which points exist."""
    r, c = X.shape; v = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(r * c).reshape(r, c); j = np.concatenate([i, i[:, :1]], 1) if closed else i; q = np.stack([j[:-1, :-1], j[:-1, 1:], j[1:, 1:], j[1:, :-1]], -1).reshape(-1, 4)
    if keep is not None: k = keep.ravel(); q = q[k[q].all(1)]
    me = bpy.data.meshes.new('surface'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(q), smooth)); me.update(calc_edges=True)
    if col is not None: me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([col, np.ones((r, c, 1))], -1).astype(np.float32).ravel())
    me.materials.append(m); o = bpy.data.objects.new('surface', me); bpy.context.scene.collection.objects.link(o); return o


def water(z, m_deep='#12302f', wave=1., calm=.06, size=20000., long=1., at=(0, 0), body=0., tint='#2f7f78'):
    """River or tank: a mirror broken by two sizes of ripples. wave: metres of the longer ripple; long: how far they are drawn out sideways. body: share of the water's own colour tint, which holds against a golden sky."""
    m = bpy.data.materials.new('water'); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); p = n.vec('MULTIPLY', n.node('NewGeometry', 0), (1. / wave / long, 1. / wave, 0))
    h = n.math('ADD', n.noise(p, .8, 3, .5, .4), n.math('MULTIPLY', n.noise(p, 3.1, 4, .6), .35)); patch = n.step(.42, .62, n.noise(n.vec('MULTIPLY', p, (.035, .06, 1)), 1., 3))
    n.put(b.inputs['Base Color'], lin4(m_deep)); n.put(b.inputs['Roughness'], n.math('ADD', calm, n.math('MULTIPLY', patch, .10))); b.inputs['IOR'].default_value = 1.33; bp = n.N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .10 * wave; n.put(bp.inputs['Strength'], n.math('ADD', .25, n.math('MULTIPLY', patch, .5))); n.put(bp.inputs['Height'], h); n.L.new(bp.outputs[0], b.inputs['Normal'])
    if body: o = next(q for q in n.N if q.type == 'OUTPUT_MATERIAL'); mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = body; n.L.new(b.outputs[0], mx.inputs[1]); n.L.new(n.node('BsdfDiffuse', 0, None, Color=lin4(tint)), mx.inputs[2]); n.L.new(mx.outputs[0], o.inputs[0])
    s = size; return mesh([(at[0] - s, at[1] - s, z), (at[0] + s, at[1] - s, z), (at[0] + s, at[1] + s, z), (at[0] - s, at[1] + s, z)], [(0, 1, 2, 3)], m)


def leafage(name='leaf', col='#4d6a24', glow='#a8b040'):
    """Leaves that let the light through; the colour is multiplied by the attribute 'col'."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); a = n.node('Attribute', 0, dict(attribute_name='col')); r = n.node('ObjectInfo', 'Random'); k = n.math('ADD', .7, n.math('MULTIPLY', r, .6)); q = lambda c: n.vec('SCALE', n.vec('MULTIPLY', a, lin4(c)[:3]), k=k)
    mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .38; n.L.new(n.node('BsdfDiffuse', 0, None, Color=q(col)), mx.inputs[1]); n.L.new(n.node('BsdfTranslucent', 0, None, Color=q(glow)), mx.inputs[2]); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(mx.outputs[0], o.inputs[0]); return m


def crown(kind='round', seed=0, leaves=2600, leaf=.34, m=None, wood='#3d2c20'):
    """One tree about 10 m high as a mesh to be set many times with grove(). kind: round (mango, neem), wide (banyan), tall (ashoka), palm."""
    g = np.random.default_rng(seed); m = m or bpy.data.materials.get('leaf') or leafage(); v, f, c = [], [], []
    def card(p, d, side, l, w, k):
        i = len(v); a, b, e = p, p + d * l * .5, p + d * l; v.extend([a, b + side * w, e, b - side * w]); f.append((i, i + 1, i + 2, i + 3)); c.extend([(k,) * 3] * 4)
    if kind == 'palm':
        top = Vector((g.uniform(-.6, .6), g.uniform(-.6, .6), 9.6)); trunk = [Vector((top.x * (t ** 2), top.y * (t ** 2), top.z * t)) for t in np.linspace(0, 1, 8)]
        for i in range(17):
            az, el = i * 2.4, R(70 - i * 6.4); P = [top]; dd = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            for q in range(9): dd = (dd + Vector((0, 0, -.16))).normalized(); P.append(P[-1] + dd * .42)
            sd = Vector((-math.sin(az), math.cos(az), 0))
            for q in range(1, 9):
                for e in (-1, 1):
                    for h in (0, .5): p = P[q].lerp(P[q - 1], h); card(p, (sd * e + (P[q] - P[q - 1]).normalized() * .7 + Vector((0, 0, -.35))).normalized(), (P[q] - P[q - 1]).normalized(), 1.05 * math.sin(math.pi * (q + 1) / 11) + .2, .07, .7 + .5 * g.random())
        r = .17
    else:
        W, H0, H1, nb = dict(round=(3.6, 3.0, 9.0, 15), wide=(5.8, 3.4, 9.0, 22), tall=(1.7, 1.4, 11.0, 13))[kind]; blobs = []
        for i in range(nb): a, t = i * 2.4, (i + .5) / nb; rad = W * math.sin(math.pi * (.16 + .74 * t)) * g.uniform(.45, .85); blobs.append((Vector((rad * math.cos(a), rad * math.sin(a), H0 + (H1 - H0) * t)), W * g.uniform(.30, .46)))
        for i in range(leaves):
            q, rr = blobs[i % nb]; d = Vector(g.standard_normal(3)).normalized(); p = q + Vector((d.x, d.y, d.z * .72)) * rr * g.uniform(.72, 1.05); l = (d + Vector(g.standard_normal(3)) * .55 + Vector((0, 0, -.35))).normalized(); card(p, l, l.cross(Vector(g.standard_normal(3))).normalized(), leaf * g.uniform(.8, 1.6), leaf * .36, (.55 + .45 * max(0, d.z * .5 + .5)) * g.uniform(.75, 1.25))
        trunk = [Vector((0, 0, 0)), Vector((.1, 0, H0 * .6)), Vector((.0, .1, H0 * 1.25)), Vector((0, 0, (H0 + H1) / 2))]; r = W * .085
    n = len(f); T_ = trunk
    for i, p in enumerate(T_): v.extend([p + Vector((math.cos(a), math.sin(a), 0)) * r * (1.25 - .7 * i / len(T_)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]); c.extend([(1, 1, 1)] * 8)
    s = len(v) - 8 * len(T_); f += [(s + i * 8 + k, s + i * 8 + (k + 1) % 8, s + i * 8 + 8 + (k + 1) % 8, s + i * 8 + 8 + k) for i in range(len(T_) - 1) for k in range(8)]
    o = mesh(v, f, m, cols=c, smooth=False); o.data.materials.append(mat(wood, .95)); [setattr(p, 'material_index', 1) for p in list(o.data.polygons)[n:]]; me = o.data; bpy.data.objects.remove(o); return me


def grove(kinds, spots, seed=1, size=(.8, 1.25)):
    """Sets trees from crown() at spots (x, y, z), each turned and sized its own way."""
    g = random.Random(seed); C = bpy.context.scene.collection
    for p in spots: o = bpy.data.objects.new('tree', g.choice(kinds)); o.location = p; k = g.uniform(*size); o.scale = (k * g.uniform(.9, 1.1), k * g.uniform(.9, 1.1), k); o.rotation_euler = (0, 0, g.uniform(0, 6.28)); C.objects.link(o)


class Town:
    """Far houses, walls and towers gathered in one mesh: t = Town(); t.house(...); t.wall(...); t.tower(...); t.done(). Sizes in metres, plain enough for a distance of 150 m and more."""
    def __init__(s, seed=1): s.v, s.f, s.c, s.k = [], [], [], []; s.g = random.Random(seed)
    def add(s, pts, faces, col, kind=0): i = len(s.v); s.v += [tuple(p) for p in pts]; s.c += [col] * len(pts); s.f += [tuple(i + q for q in f) for f in faces]; s.k += [kind] * len(faces)
    def box(s, x, y, z, w, d, h, col, turn=0., kind=0, taper=1.):
        c, q = math.cos(turn), math.sin(turn); P = [(x + (a * w * c - b * d * q) / 2 * k, y + (a * w * q + b * d * c) / 2 * k, z + e * h) for e, k in ((0, 1.), (1, taper)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.add(P, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], col, kind)
    def lathe(s, x, y, z, rings, col, seg=12, kind=0):
        P = [(x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg), z + h) for h, r in rings for k in range(seg)]; s.add(P, [(i * seg + k, i * seg + (k + 1) % seg, i * seg + seg + (k + 1) % seg, i * seg + seg + k) for i in range(len(rings) - 1) for k in range(seg)] + [tuple(range(len(P) - seg, len(P)))], col, kind)
    def tone(s, cols): c, k = lin(s.g.choice(cols)), s.g.uniform(.82, 1.12); return tuple(q * k for q in c)
    def kiosk(s, x, y, z, r, cols=('#c9a184',), top=('#e8dccb',)):
        """Chhatri: four posts, a broad eave, a ribbed cap."""
        c = s.tone(cols); [s.box(x + a * r * .8, y + b * r * .8, z, r * .22, r * .22, r * 1.7, c) for a in (-1, 1) for b in (-1, 1)]; s.box(x, y, z + r * 1.7, r * 2.9, r * 2.9, r * .16, c); s.lathe(x, y, z + r * 1.86, [(0, r * .95), (r * .35, r * 1.02), (r * .8, r * .78), (r * 1.1, r * .36), (r * 1.3, r * .06), (r * 1.7, r * .03)], s.tone(top), 12)
    def house(s, x, y, z, w, d, h, turn=0., cols=('#c98f68', '#d6a67c', '#b87a58', '#e0bf98', '#cda488'), lamps=.05, roof=True):
        """Flat-roofed town house: parapet, rows of windows on the four sides, a room or kiosk on the roof, now and then an awning. lamps: share of lit windows."""
        g = s.g; c = s.tone(cols); dk = tuple(q * .10 for q in c); s.box(x, y, z - 6, w, d, h + 6, c, turn); ca, sa = math.cos(turn), math.sin(turn); T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); rim = tuple(min(1, q * 1.2) for q in c)
        s.box(x, y, z + h, w * 1.05, d * 1.05, .35, rim, turn); s.box(x, y, z + h + .35, w * .98, d * .98, .75, c, turn); fl = max(1, int(h / 3.1))
        for side in range(4):
            L, o = ((w, d) if side % 2 == 0 else (d, w)); n = max(1, int(L / 2.3)); a = turn + side * math.pi / 2; cu, su = math.cos(a), math.sin(a)
            for i in range(fl):
                for j in range(n):
                    if g.random() < .14: continue
                    u = (j + .5) / n * L - L / 2; on = g.random() < lamps; ww, hh = .85, (1.5 if i else 1.9); px, py = x + u * cu + (o / 2 + .03) * su, y + u * su - (o / 2 + .03) * cu; zz = z + i * 3.1 + (.9 if i else .1)
                    s.add([(px + e * ww / 2 * cu, py + e * ww / 2 * su, zz + f) for e, f in ((-1, 0), (1, 0), (1, hh), (0, hh + .35), (-1, hh))], [(0, 1, 2, 3, 4)], lin('#ffb25a') if on else dk, 1 if on else 0)
                    if g.random() < .13: s.box(px + .5 * su, py - .5 * cu, zz + hh + .25, 1.9, 1.1, .12, lin(g.choice(('#a5261c', '#c98a2a', '#2f5d6a', '#a5261c', '#d8c49a'))), a)
                if i: s.box(x + (o / 2 + .12) * su, y - (o / 2 + .12) * cu, z + i * 3.1 + .25, L, .3, .16, rim, a)
        if roof:
            q = g.random(); u, v = g.uniform(-.2, .2) * w, g.uniform(-.2, .2) * d
            if q < .45: s.box(*T(u, v), z + h + .3, w * .45, d * .45, 2.8, c, turn); s.box(*T(u, v), z + h + 3.1, w * .52, d * .52, .3, rim, turn)
            elif q < .72: s.kiosk(*T(u, v), z + h + .4, min(w, d) * .2)
    def wall(s, P, z, h, t=2.2, cols=('#b0694c', '#a85f45', '#ba7658'), merlon=1.1):
        """Battlemented wall along the points P (x, y) or (x, y, foot)."""
        for a, b in zip(P, P[1:]):
            za, zb = (a[2] if len(a) > 2 else z), (b[2] if len(b) > 2 else z); L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / (merlon * 1.6))); an = math.atan2(b[1] - a[1], b[0] - a[0])
            for i in range(n): u = (i + .5) / n; x, y, f = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, za + (zb - za) * u; c = s.tone(cols); s.box(x, y, f - 10, L / n * 1.04, t, h + 10, tuple(q * .97 for q in c), an); s.box(x, y, f + h, L / n * 1.04, t * 1.2, .35, tuple(q * 1.15 for q in c), an); s.box(x, y, f + h + .3, merlon, t * .4, merlon * 1.35, c, an, taper=.72)
    def tower(s, x, y, z, r, h, cols=('#b0694c', '#a85f45'), kiosk=True):
        c = s.tone(cols); s.lathe(x, y, z - 10, [(0, r * 1.2), (10, r * 1.16), (10 + h * .7, r), (10 + h * .72, r * 1.08), (10 + h * .76, r * 1.08), (10 + h * .8, r), (10 + h * .9, r * 1.12), (10 + h, r * 1.12)], c, 18); n = 14
        for k in range(n): a = 2 * math.pi * k / n; s.box(x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a), z + h, r * .30, r * .16, r * .42, c, a + math.pi / 2, taper=.7)
        if kiosk: s.lathe(x, y, z + h, [(0, r * .8), (r * .25, r * .8)], c, 12); s.kiosk(x, y, z + h + r * .25, r * .55)
    def done(s, name='town', lamp=6.):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array([(*c, 1) for c in s.c], np.float32).ravel()); me.materials.append(weathered(name + '_wall', '#ffffff', '#4a3226', None, 7., .92, .25, True, 0, .22)); m = bpy.data.materials.new(name + '_lamps'); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(n.node('Emission', 0, None, Color=n.node('Attribute', 0, dict(attribute_name='col')), Strength=lamp), o.inputs[0]); me.materials.append(m)
        me.polygons.foreach_set('material_index', s.k); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def red_cloth(col='#b3221a'):
    """The player's magenta becomes a dyed cloth in everything built so far."""
    c = lin4(col)
    for k, m in list(MATS.items()):
        if k[0] == TEAM: next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = c; [setattr(q.inputs[0], 'default_value', c[:3]) for q in m.node_tree.nodes if q.type == 'VECT_MATH']


def tile_box(w, h, c, r, i, lap=24):
    """Tile i (0, 1, ... row by row from the top) of a picture w x h cut into c columns and r rows: left, top, right, bottom, with lap pixels more on every side that has a neighbour."""
    x, y = i % c, i // c; return max(0, w * x // c - lap), max(0, h * y // r - lap), min(w, w * (x + 1) // c + lap), min(h, h * (y + 1) // r + lap)


def snap(path):
    """Renders the scene to a png and says how long it took. TILE=4x2:3 renders only tile 3 of 4 columns and 2 rows, to name@WxH_4x2-3.png; tools/render/stitch.py joins them."""
    import time, resource; t = time.time(); s = bpy.context.scene; q = s.render; mb = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024; print('memory', mb(), 'MB', flush=True); T_ = os.environ.get('TILE')
    if T_:
        g, i = T_.split(':'); c, r = (int(v) for v in g.split('x')); w, h = q.resolution_x, q.resolution_y; a, b, e, f = tile_box(w, h, c, r, int(i)); q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x, q.border_min_y, q.border_max_y = a / w, e / w, 1 - f / h, 1 - b / h; path = path[:-4] + '@%dx%d_%s-%s.png' % (w, h, g, i)
    q.filepath = path; q.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('snap', os.path.basename(path), round(time.time() - t), 's', mb(), 'MB')


T = dict(node=True, side=170, colours=48)
KINDS = {'tree0': dict(T, fn=sal, up=200), 'tree1': dict(T, fn=banyan, up=190), 'tree2': dict(T, fn=palmyra, up=200), 'tree3': dict(T, fn=mango), 'tree4': dict(T, fn=sal, up=200, seed=21), 'tree5': dict(T, fn=banyan, up=190, seed=33), 'berry': dict(T, fn=bush),
         'tree6': dict(T, fn=bamboo, up=190), 'tree7': dict(T, fn=lambda: bamboo(20, 2.3), up=190, seed=9), 'tree8': dict(T, fn=peepal, up=200, side=190), 'tree9': dict(T, fn=neem, up=180), 'tree10': dict(T, fn=palash, up=170),
         'tree11': dict(T, fn=datepalm, up=190), 'tree12': dict(T, fn=coconut, up=220, side=200), 'tree13': dict(T, fn=ashoka, up=180), 'tree14': dict(T, fn=palash, up=170, seed=15), 'stone': dict(T, fn=stone), 'iron': dict(T, fn=iron)}


def turned_about(fn, deg):
    """The same rocks seen from another side, so that a row of them is not one picture again and again."""
    def go(*a):
        had = set(bpy.data.objects); fn(*a); bpy.context.view_layer.update(); m = Matrix.Rotation(math.radians(deg), 4, 'Z')
        for o in set(bpy.data.objects) - had:
            if not o.parent: o.matrix_world = m @ o.matrix_world
        bpy.context.view_layer.update()
    return go


for q, a, b in (('2', 115, 12), ('3', 236, 27)):
    for k in ('stone', 'iron'): KINDS[k + q] = dict(KINDS[k], fn=turned_about(globals()[k], a))
    KINDS['berry' + q] = dict(KINDS['berry'], seed=b)
if __name__ == '__main__': run(KINDS)
