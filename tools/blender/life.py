"""Living animals of the land: goats, cattle, buffalo, dogs, langurs, blackbuck, peafowl, hens, egrets, crows, parakeets, kites.

    python3 tools/blender/life.py <outdir> <name>          renders every frame in eight directions, writes <outdir>/<name>.png and .json
    python3 tools/blender/life.py <outdir> <name> view     one row of the frames beside a man, three times enlarged (from the finished sheet)
    python3 tools/blender/life.py <outdir> install         copies the finished sheets to assets/sprites/life_<name>.png and life.json
DIRS=1,5 renders only some directions while testing.

Every animal is built in metres, looking along +X, once for each frame of its movement, and then turned. The parts are melted into one skin;
each point of the skin takes the colour of the part it came from. js/life.js moves them; it knows the frames by the names given here.
Direction d means: turned d x 45 degrees, anticlockwise seen from above, from map +x (towards the lower right of the screen).
"""
from core import *
from core import OUT, WHAT, SPR, TMP
import core as pa, glob, shutil
from mathutils import noise as pn, kdtree
from PIL import ImageFilter

M = .57            # a man of 1.70 m is .97 tiles high
pa.INK = .80
Z = Vector((0, 0, 1)); Y = Vector((0, 1, 0))
sin, cos, pi = math.sin, math.cos, math.pi
def V(*a): return Vector(a)
def mix(a, b, t): t = max(0, min(1, t)); return [p + (q - p) * t for p, q in zip(a, b)]
def mul(c, k): return [x * k for x in c]


# ------------------------------------------------------------------ parts
PARTS, FEATHERS = [], []
def add(v, f, col): PARTS.append(([Vector(p) for p in v], f, lin(col) if isinstance(col, str) else col))


def skin(pts, col, yaw=0., seg=12, sub=4):
    """A limb or trunk along points (x, y, z, half width, half depth)."""
    q = spline(pts, sub); v, f = [], []; side = V(-sin(yaw), cos(yaw), 0)
    for i, p in enumerate(q):
        d = Vector(q[min(i + 1, len(q) - 1)][:3]) - Vector(q[max(i - 1, 0)][:3]); s = (side - d * side.dot(d) / max(d.length_squared, 1e-9)).normalized(); u = d.normalized().cross(s)
        v += [Vector(p[:3]) + s * max(p[3], .001) * cos(a) + u * max(p[4], .001) * sin(a) for a in (2 * pi * k / seg for k in range(seg))]
    f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(q) - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range(len(v) - seg, len(v)))]
    add(v, f, col)


def egg(p, r, col, m=None, seg=12):
    """An ellipsoid with half axes r, turned by the matrix m."""
    n = seg // 2; m = m or Matrix.Identity(3); p = Vector(p); v = [p + m @ V(r[0] * sin(pi * i / n) * cos(2 * pi * k / seg), r[1] * sin(pi * i / n) * sin(2 * pi * k / seg), r[2] * cos(pi * i / n)) for i in range(n + 1) for k in range(seg)]
    add(v, [(i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg) for i in range(n) for k in range(seg)], col)


def melt(voxel, paint, soft=3):
    """All parts become one skin."""
    vs, fs, cs = [], [], []
    for v, f, c in PARTS: i = len(vs); vs += v; fs += [[i + k for k in q] for q in f]; cs += [c] * len(v)
    PARTS.clear(); kd = kdtree.KDTree(len(vs))
    for i, v in enumerate(vs): kd.insert(v, i)
    kd.balance(); w = mat('#ffffff', .85, noise=.10, scale=30, vcol=True); ob = mesh(vs, fs, w); a = ob.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True; b = ob.modifiers.new('s', 'SMOOTH'); b.iterations = soft; b.factor = .5
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me; me.materials.clear(); me.materials.append(w); ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    at = [(v.co.copy(), v.normal.copy()) for v in me.vertices]; out = []      # read first: colouring a point makes Blender work out all normals anew
    for co, no in at:
        near = kd.find_n(co, 3); s = sum(1 / (d + 1e-4) for _, _, d in near); out += [*paint(co, no, [sum(cs[k][j] / (d + 1e-4) for _, k, d in near) / s for j in range(3)]), 1]
    ca.data.foreach_set('color', out)
    return ob


def feather(p0, p1, w, c0, c1, up=Z, bow=0., tip=.75, fat=.5):
    """One flat feather from root to tip; bow lifts its middle, fat is where it is widest."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; s = up.cross(d).normalized() * w; b = up * bow; i = [p0 - s * .35, p0 + s * .35, p0 + d * fat + b + s, p0 + d * .88 + b * .5 + s * tip, p1, p0 + d * .88 + b * .5 - s * tip, p0 + d * fat + b - s]
    a, z = [lin(c) if isinstance(c, str) else c for c in (c0, c1)]; FEATHERS.append((i, [a, a, mix(a, z, fat), mix(a, z, .9), z, mix(a, z, .9), mix(a, z, fat)]))
def plume():
    if not FEATHERS: return
    v, f, c = [], [], []
    for p, q in FEATHERS: i = len(v); v += p; c += q; f.append(tuple(range(i, i + 7)))
    FEATHERS.clear(); mesh(v, f, mat('#ffffff', 1., vcol=True), cols=c, smooth=False)


def bead(p, r, col, sc=(1, 1, 1), rough=.3): ball(r, mat(col, rough), None, tuple(p), sc, seg=8)
def spot(p, r, col, m=None):
    """Something too small for the skin: a comb, a wattle."""
    o = ball(1, mat(col, .7), None, (0, 0, 0), r, seg=9); o.matrix_world = Matrix.Translation(Vector(p)) @ (m or Matrix.Identity(3)).to_4x4()
def stick(pts, r, col, seg=6): tube([tuple(p) for p in pts], r, mat(col, .8), seg=seg)


def knee(a, b, l1, l2, ahead):
    """The bend of a leg between a and b: two bones of length l1, l2, bent forward (+1) or back (-1)."""
    d = b - a; L = min(d.length, (l1 + l2) * .999); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - k * k)); u = d.normalized(); n = V(-u.z, 0, u.x) * -1
    if n.x * ahead < 0: n = -n
    return a + u * k + n * h


# ------------------------------------------------------------------ four-footed animals
def step(ph, stride, lift, duty):
    """Where a foot is in its step: forward of its rest place, and off the ground."""
    ph %= 1
    if ph < duty: return stride * (.5 - ph / duty), 0.
    t = (ph - duty) / (1 - duty); return stride * (-.5 + t * t * (3 - 2 * t)), lift * sin(pi * t)


def gait(kind, t, stride, lift):
    ph, duty = {'walk': ((.0, .5, .25, .75), .64), 'trot': ((.0, .5, .5, .0), .46)}[kind]     # hind left, hind right, fore left, fore right
    return [step(t + p, stride, lift, duty) for p in ph]


def beast(S, P):
    """S: the measures and colours of the kind, P: the pose. Feet are (forward, up) from their rest places."""
    pitch, up = R(P.get('pitch', 0)), P.get('up', 0.); xm = (S['hip'][0] + S['sh'][0]) / 2; zm = S['sh'][1]
    def B(x, y, z): dx, dz = x - xm, z - zm; return V(xm + dx * cos(pitch) - dz * sin(pitch), y, zm + dx * sin(pitch) + dz * cos(pitch) + up)
    c = S['coat']; skin([(*B(x, 0, z), w, h) for x, z, w, h in S['body']], c, seg=18)
    for q in S.get('lumps', ()): egg(B(*q[0]), q[1], q[2] if len(q) > 2 else c, Matrix.Rotation(-pitch, 3, 'Y'))
    feet = P.get('feet', [(0, 0)] * 4); wide = S['wide']; r = S['leg']; hoof = S['hoof']; sock = S.get('sock', c)
    for n, (fx, fz) in enumerate([] if P.get('swim') else feet):
        y = wide if n % 2 == 0 else -wide; hind = n < 2
        if P.get('lie'): fold(S, P, B, hind, y); continue
        x0, z0 = S['hip'] if hind else S['sh']; a = B(x0, y * .8, z0); f = V(x0 + fx + (S.get('back', -.03) if hind else 0), y * .92, fz + .02)
        if hind:
            can = S['can']; tilt = -.10 - fx * .55 - fz * 1.1; hock = f + V(sin(tilt) * can, 0, cos(tilt) * can); l = S['thigh']; st = knee(a, hock, l * .52, l * .52, 1)
            egg(a * .6 + st * .4, S['ham'], c, Matrix.Rotation(R(18), 3, 'Y')); skin([(*a, r * 1.9, r * 2.6), (*st, r * 1.5, r * 2.0), (*mix(st, hock, .6), r * 1.0, r * 1.15), (*hock, r * .95, r * 1.15), (*mix(hock, f, .5), r * .72, r * .8), (*f, r * .8, r * .9)], c, seg=10)
        else:
            l = z0 * .5; k = knee(a, f, l * 1.0, l * 1.02, 1 if fz > .01 else 1); k = k if (k - (a + f) / 2).length < .3 * l or fz > .01 else (a + f) / 2 + V(.012, 0, 0)
            egg(a * .86 + k * .14, (r * 2.6, r * 1.7, r * 4.0), c); skin([(*a, r * 1.8, r * 2.3), (*mix(a, k, .55), r * 1.2, r * 1.5), (*k, r * 1.0, r * 1.05), (*mix(k, f, .5), r * .70, r * .76), (*f, r * .80, r * .9)], c, seg=10)
        if sock != c: skin([(*mix(hock if hind else k, f, .25), r * .85, r * .95), (*mix(hock if hind else k, f, .6), r * .78, r * .86), (*f, r * .86, r * .95)], sock, seg=8)
        egg(f + V(r * .35, 0, -.004), (r * 1.35, r * .95, r * .95), hoof, seg=8)
    # neck and head
    na, nl, yaw = R(P.get('neck', S['neck'])), S['nlen'] * P.get('reach', 1), R(P.get('yaw', 0)); b = B(*S['nb'][:1], 0, S['nb'][1]); d = V(cos(na) * cos(yaw), cos(na) * sin(yaw), sin(na)); e = b + d * nl; w, h = S['nw']; back = b - V(cos(na * .5) * .7, 0, sin(na * .5) * .3) * nl * .45; sag = V(0, 0, 1) * nl * .06
    skin([(*back, w * 1.25, h * 1.35), (*b, w * 1.1, h * 1.2), (*(b + d * nl * .5 + sag), w * .80, h * .80), (*e, w * .66, h * .62)], S.get('neckcol', c), yaw * .5, seg=14)
    ha = na + R(P.get('head', S['head'])); H = V(cos(ha) * cos(yaw), cos(ha) * sin(yaw), sin(ha)); sd = V(-sin(yaw), cos(yaw), 0); U_ = H.cross(sd); m = Matrix((H, sd, U_)).transposed(); hl = S['hl']; at = lambda x, y, z: e + m @ V(x * hl, y * hl, z * hl); face = S.get('face', c)
    skin([(*at(x, 0, z), w * hl, h * hl) for x, z, w, h in S['skull']], face, yaw, seg=14)
    if 'nose' in S: egg(at(*S['nose'][:3]), [hl * q for q in S['nose'][3:6]], S['nose'][6], m, seg=10)
    if S.get('muzzle'): egg(at(.62, 0, -.10), (hl * .17, hl * .20, hl * .16), '#1c1613', m, 8)      # the langur's black face in its pale ruff
    er, tw = S['ear'], P.get('ears', 0)
    for s in (1, -1):
        o = at(er['at'][0], s * er['at'][1], er['at'][2]); q = m @ V(er['to'][0], s * er['to'][1], er['to'][2] + tw * .2).normalized(); L = er['len']; up_ = q.cross(H).normalized(); skin([(*(o - q * L * .1), er['w'] * .5, .010), (*(o + q * L * .45 + Z * er.get('lift', 0) * L), er['w'], .012), (*(o + q * L), er['w'] * .25, .008)], er.get('col', c), yaw + (pi / 2 if er.get('flat') else 0), seg=8, sub=3)
        ey = S.get('eye', (.30, .235, .10)); bead(at(ey[0], s * ey[1], ey[2]), S.get('eyer', hl * .075), '#0a0604'); EYES.append((at(ey[0], s * ey[1], ey[2]), hl * .20))
    if 'horn' in S:
        for s in (1, -1): S['horn'](at, s, m, hl)
    if S.get('beard'): skin([(*at(.72, 0, -.24), .016, .016), (*at(.72, 0, -.24) - Z * S['beard'] * .6, .018, .020), (*at(.70, 0, -.24) - Z * S['beard'], .004, .004)], S.get('beardcol', c), seg=7)
    if S.get('dewlap'): skin([(*(b - d * nl * .1 - Z * h * .9), .02, .05), (*(b + d * nl * .4 - Z * h * 1.05), .018, .075), (*(e - Z * h * .5), .015, .03)], c, yaw * .5, seg=8)
    if not P.get('swim'): S['tail'](S, P, B)


def fold(S, P, B, hind, y):
    """The folded legs of an animal at rest."""
    r, c, up = S['leg'], S['coat'], P['up']; s = 1 if y > 0 else -1; D = S['wide']
    if hind:
        x, z = S['hip']; k = S['thigh']; egg((x + .06 * k, y * 1.35, (z + up) * .62), (k * .52, D * .8, k * .40), c, Matrix.Rotation(R(-18), 3, 'Y')); skin([(x - .25 * k, y * 1.9, r * 1.6, r * 1.3, r * 1.4), (x + .2 * k, y * 2.25, r * 1.2, r, r * 1.1), (x + .85 * k, y * 2.35, r * .95, r * .8, r * .8)], c, seg=9); egg((x + .93 * k, y * 2.35, r * .9), (r * 1.4, r * .95, r * .85), S['hoof'], seg=8)
    elif S.get('paws'):      # a dog stretches its forelegs out before it
        x, z = S['sh']; k = z * .62; skin([(x - .02, y * 1.0, z + up, r * 1.8, r * 2.2), (x - .02, y * 1.15, r * 1.6, r * 1.3, r * 1.4), (x + k * .6, y * 1.1, r * 1.1, r, r), (x + k, y * 1.1, r * 1.0, r * 1.1, r)], c, seg=9)
    else:
        x, z = S['sh']; k = z * .55; skin([(x, y, z + up, r * 1.8, r * 2.2), (x + .35 * k, y * 1.35, r * 2.6, r * 1.4, r * 1.5), (x + .62 * k, y * 1.5, r * 1.7, r * 1.15, r * 1.2)], c, seg=9); skin([(x + .62 * k, y * 1.5, r * 1.5, r * 1.1, r * 1.1), (x + .1 * k, y * 1.95, r * 1.0, r * .8, r * .8)], c, seg=9); egg((x + .02, y * 2.0, r * .9), (r * 1.4, r * .95, r * .85), S['hoof'], seg=8)


EYES = []
def tail_cord(S, P, B):
    x, z = S['rump']; L = S['tl']; sw = P.get('swish', 0.); a = B(x, 0, z); low = max(.05, a.z - L); p = [a + V(.05, 0, -.01), a + V(-.05, sw * .1, -L * .12), V(a.x - .06, sw * .5 * L, a.z - (a.z - low) * .6), V(a.x - .05, sw * L, low)]
    if P.get('lie'): p = [a, a + V(-.08, .04, -L * .25), V(a.x - .02, .25, .06), V(a.x + .22, .40, .04)]
    skin([(*q, S['leg'] * k, S['leg'] * k) for q, k in zip(p, (.75, .55, .40, .36))], S['coat'], seg=7); q = p[-1]; e = (p[-1] - p[-2]).normalized() if P.get('lie') else V(0, sw * .3, -1).normalized(); skin([(*q, .020, .020), (*(q + e * .07), .034, .034), (*(q + e * .16), .008, .008)], S.get('tuft', '#1a1310'), seg=8)
def tail_up(S, P, B):      # goat and blackbuck: a short tail carried up or laid down
    x, z = S['rump']; a = B(x, 0, z); g = R(P.get('tail', S.get('tailup', 60))); L = S['tl']; d = V(-cos(g), P.get('swish', 0) * .5, sin(g)); skin([(*(a - d * .04), S['leg'] * 1.0, S['leg']), (*(a + d * L * .5), S['leg'] * 1.1, S['leg'] * .8), (*(a + d * L), S['leg'] * .35, S['leg'] * .35)], S.get('tuft', S['coat']), seg=8)
def tail_curl(S, P, B):    # the pariah dog's tail curls over his back
    x, z = S['rump']; a = B(x, 0, z); r = S['leg']
    if P.get('lie'): p = [a, a + V(-.08, .06, -.05), V(a.x - .04, .20, .04), V(a.x + .14, .27, .035)]
    else: w = P.get('swish', 0) * .10; p = [a, a + V(-.09, w * .3, .06), a + V(-.10, w * .8, .17), a + V(-.01, w, .22), a + V(.05, w, .15)]
    skin([(*q, r * k, r * k) for q, k in zip(p, (1.1, 1.15, 1.15, .9, .5))], S['coat'], seg=8)
    if not P.get('lie'): skin([(*p[-2], r * 1.0, r * 1.0), (*p[-1], r * .5, r * .5)], S['pale'], seg=8)
def tail_arch(S, P, B):    # the langur's: longer than himself, carried in a high bow over his back
    x, z = S['rump']; a = B(x, 0, z); r = S['leg'] * .80; s = P.get('swish', 0.); k = 1
    p = [a, a + V(-.13, s * .02, .10), a + V(-.16, s * .05, .34), a + V(.02, s * .10, .52), a + V(.24, s * .14, .50), a + V(.36, s * .16, .38)]
    skin([(*q, r * w, r * w) for q, w in zip(p, (1.2, 1, .9, .85, .85, 1.0))], S['coat'], seg=8); skin([(*p[-1], r, r), (*(p[-1] + V(.05, 0, -.08)), r * .9, r * .9)], '#6d6458', seg=7)


def cattle(coat, neckcol, face, nose, horn, sock=None, hump=True, wide=1.):
    def horns(at, s, m, hl):
        p = [at(-.02, s * .16, .16)] + [at(-.02, s * .16, .16) + m @ V(x, s * y, z) for x, y, z in horn]; q = [tuple(k) for k in spline([tuple(k) for k in p], 4)]; n = len(q) - 1
        tube(q, [(.040 if hump else .052) * (1 - .74 * i / n) for i in range(n + 1)], mat('#857a66' if hump else '#4d463f', .5), seg=8); k = int(n * .72); tube(q[k:], [(.022 if hump else .029) * (1 - .52 * i / (n - k)) for i in range(n - k + 1)], mat('#2a221c', .5), seg=7)
    return dict(coat=coat, neckcol=neckcol, face=face, sock=sock or coat, hoof='#1d1612', leg=.050, wide=.17 * wide, back=-.04,
        body=[(-.80, 1.10, .05, .07), (-.74, 1.05, .15, .20), (-.56, 1.00, .235 * wide, .27), (-.25, .92, .275 * wide, .32), (.08, .90, .285 * wide, .335), (.36, .94, .235 * wide, .315), (.56, .99, .175, .26), (.68, 1.02, .12, .19)],
        lumps=[((-.60, .14, 1.20), (.09, .05, .05)), ((-.60, -.14, 1.20), (.09, .05, .05)), ((.40, .15, .98), (.12, .07, .24)), ((.40, -.15, .98), (.12, .07, .24))] + ([((.36, 0, 1.33), (.19, .10, .18), neckcol), ((.31, 0, 1.44), (.10, .055, .09), neckcol)] if hump else []) + ([((-.34, 0, .60), (.13, .10, .08), '#8f6a5a')] if hump else []),
        sh=(.42, .88), hip=(-.60, .98), can=.40, thigh=.70, ham=(.17, .10, .26), neck=22, nlen=.50, nb=(.58, 1.06), nw=(.115, .20), head=-62, hl=.47, dewlap=hump,
        skull=[(-.10, .00, .10, .12), (.02, .02, .20, .20), (.26, .01, .205, .215), (.55, -.03, .135, .160), (.86, -.05, .115, .125), (1.0, -.05, .07, .085)], nose=(.98, 0, -.05, .06, .115, .085, nose), eye=(.27, .205, .07),
        ear=dict(at=(.0, .20, .04), to=(-.10, 1, -.22), len=.24, w=.062, col=coat), horn=horns, tail=tail_cord, rump=(-.79, 1.13), tl=.92, voxel=.021, px=(190, 140, 88, 98), size=1.08, colours=48)


ZEBU = [(.0, .05, .08), (-.01, .10, .20), (.01, .10, .34), (.03, .07, .46)]
SICKLE = [(-.05, .12, .00), (-.17, .23, -.01), (-.30, .25, .05), (-.38, .18, .12), (-.38, .09, .16)]
GREYCOW = cattle('#a59c8e', '#6f675d', '#968d80', '#1d1815', ZEBU)
REDCOW = cattle('#7d4426', '#5e2f1b', '#743d22', '#2b1a14', [(-.02, .10, .03), (-.05, .20, .10), (-.03, .24, .22), (.02, .20, .32)])
PIEDCOW = cattle('#b3a896', '#a89c8a', '#5b3320', '#241a15', [(.0, .08, .05), (-.02, .15, .14), (.0, .16, .26), (.03, .11, .36)])
BUFFALO = cattle('#2f2b29', '#2a2624', '#2d2927', '#0e0c0b', SICKLE, sock='#3a3531', hump=False, wide=1.22); BUFFALO.update(nw=(.135, .19), neck=20, colours=36, hornr=.052)

def hornlet(at, s, m, hl):
    q = [tuple(k) for k in spline([tuple(at(.06, s * .13, .15) + m @ V(*p)) for p in ((0, 0, 0), (-.03, s * .02, .06), (-.09, s * .045, .11), (-.16, s * .06, .12))], 3)]; tube(q, [.017 - .011 * i / (len(q) - 1) for i in range(len(q))], mat('#4a4036', .6), seg=7)
def spiral(at, s, m, hl):
    a = at(.06, s * .12, .16); d = (m @ V(-.52, s * .34, .80)).normalized(); n = 40; L = .50; o = d.orthogonal().normalized(); q = d.cross(o); P = [a + d * L * i / n + (o * cos(i * .62 + s) + q * sin(i * .62 + s) * s) * .024 * min(1, i / 6) * (1 - .5 * i / n) for i in range(n + 1)]
    tube([tuple(p) for p in P], [.020 * (1 - .72 * i / n) for i in range(n + 1)], mat('#2c2520', .55), seg=7)


def goat(coat, neckcol, face, sock, ear, horn=True):
    return dict(coat=coat, neckcol=neckcol, face=face, sock=sock, hoof='#1b1512', leg=.024, wide=.075, back=-.02, pale='#b8a88e',
        body=[(-.40, .60, .02, .03), (-.36, .58, .075, .095), (-.24, .545, .118, .135), (-.05, .52, .140, .150), (.13, .54, .125, .150), (.26, .57, .088, .125), (.33, .59, .055, .085)], lumps=[((.20, .062, .56), (.055, .032, .105)), ((.20, -.062, .56), (.055, .032, .105)), ((-.22, 0, .38), (.055, .045, .045), '#8a6a5a')],
        sh=(.21, .52), hip=(-.29, .55), can=.20, thigh=.38, ham=(.085, .050, .125), neck=48, nlen=.27, nb=(.29, .60), nw=(.050, .085), head=-72, hl=.215,
        skull=[(-.10, 0, .10, .12), (.04, .04, .21, .22), (.28, .04, .205, .215), (.58, -.02, .135, .150), (.86, -.05, .105, .115), (1.0, -.05, .06, .07)], nose=(.98, 0, -.05, .05, .09, .06, '#33261f'), eyer=.0165, eye=(.30, .205, .09),
        ear=dict(at=(.02, .19, .06), to=(.10, .55, -1), len=.17, w=.036, col=ear, flat=False), horn=hornlet if horn else None, beard=.09, tail=tail_up, rump=(-.40, .64), tl=.12, voxel=.0125, px=(110, 90, 50, 62), size=1.18, colours=40)
GOATS = dict(goat_a=goat('#241d1a', '#241d1a', '#2b2320', '#8f7a60', '#6a4c34'), goat_b=goat('#8a5a34', '#74492a', '#6b4326', '#2a1e17', '#4a2f1e'), goat_c=goat('#c4b8a2', '#6b4128', '#6b4128', '#b3a690', '#5a3520'))
for g_ in GOATS.values():
    if g_['horn'] is None: del g_['horn']

DOG = dict(coat='#96693a', neckcol='#926436', face='#8a5e32', pale='#cdb288', sock='#c3a276', hoof='#b79a72', leg=.021, wide=.060, back=-.02, paws=True,
    body=[(-.31, .50, .02, .03), (-.28, .48, .062, .075), (-.17, .45, .080, .090), (-.02, .425, .090, .115), (.12, .42, .092, .130), (.22, .45, .070, .105), (.28, .47, .045, .07)], lumps=[((.17, .050, .44), (.045, .028, .085)), ((.17, -.050, .44), (.045, .028, .085))],
    sh=(.17, .40), hip=(-.23, .45), can=.155, thigh=.32, ham=(.070, .040, .105), neck=44, nlen=.17, nb=(.23, .49), nw=(.060, .074), head=-56, hl=.235,
    skull=[(-.06, 0, .12, .13), (.10, .03, .235, .225), (.30, .03, .215, .205), (.50, -.05, .135, .145), (.80, -.07, .105, .110), (.96, -.07, .06, .07)], nose=(.98, 0, -.03, .055, .06, .05, '#0e0a09'), eyer=.014, eye=(.40, .150, .10),
    ear=dict(at=(.02, .15, .16), to=(-.12, .30, 1), len=.095, w=.030, col='#8a5c30'), tail=tail_curl, rump=(-.30, .51), tl=.3, voxel=.0115, px=(104, 90, 50, 62), size=1.18, colours=36)

def buck(male):
    c = '#2b211c' if male else '#a8794a'
    return dict(coat=c, neckcol=c, face=c, sock=c, pale='#d8ccb6', hoof='#17110e', leg=.019, wide=.070, back=-.025,
        body=[(-.46, .76, .02, .03), (-.42, .74, .070, .085), (-.29, .70, .105, .125), (-.08, .67, .118, .140), (.12, .68, .110, .145), (.26, .71, .080, .125), (.34, .74, .050, .085)], lumps=[((.22, .058, .70), (.055, .030, .110)), ((.22, -.058, .70), (.055, .030, .110))],
        sh=(.23, .66), hip=(-.34, .70), can=.285, thigh=.46, ham=(.085, .045, .135), neck=56, nlen=.34, nb=(.30, .76), nw=(.045, .072), head=-70, hl=.215, eyer=.0185, eye=(.30, .20, .08),
        skull=[(-.10, 0, .10, .12), (.04, .04, .20, .20), (.28, .03, .19, .19), (.58, -.02, .115, .125), (.88, -.04, .085, .09), (1.0, -.04, .05, .06)], nose=(.98, 0, -.02, .05, .06, .05, '#100c0a'),
        ear=dict(at=(-.02, .15, .10), to=(-.35, .75, .62), len=.135, w=.030, col='#8f7356' if male else '#b48a5c'), **(dict(horn=spiral) if male else {}), tail=tail_up, tailup=-55, rump=(-.45, .79), tl=.13, tuft=c, voxel=.0125, px=(150, 132, 66, 92), size=1.12, colours=40)

LANGUR = dict(coat='#8f8169', neckcol='#a3957b', face='#b3a68c', pale='#c9bca2', sock='#6f6252', hoof='#17110f', leg=.023, wide=.060, back=-.03,
    body=[(-.29, .47, .03, .04), (-.26, .46, .068, .075), (-.13, .455, .074, .080), (.03, .45, .078, .088), (.15, .46, .070, .085), (.22, .48, .045, .06)], lumps=[((.13, .050, .46), (.045, .026, .080)), ((.13, -.050, .46), (.045, .026, .080))],
    sh=(.14, .44), hip=(-.23, .45), can=.18, thigh=.35, ham=(.062, .036, .095), neck=48, nlen=.09, nb=(.20, .51), nw=(.050, .060), head=-48, hl=.15,
    skull=[(-.35, .10, .25, .28), (.05, .14, .46, .46), (.30, .10, .40, .40), (.46, .04, .28, .30)], nose=(.42, 0, .02, .16, .32, .33, '#14100e'), muzzle=1, eyer=.0105, eye=(.58, .13, .13),
    ear=dict(at=(.12, .42, .08), to=(-.1, 1, .15), len=.040, w=.028, col='#1a1412'), tail=tail_arch, rump=(-.28, .50), tl=1, voxel=.0110, px=(120, 116, 54, 86), size=1.22, colours=36)


# ------------------------------------------------------------------ how each coat is painted: p in metres from the animal's middle, n the way the skin faces, c the colour of the part
def fbm(p, f): p = Vector(p) * f; return pn.noise(p) + .5 * pn.noise(p * 2.1)
def shaded(belly=.5, top=.12, speck=.10, f=9): return lambda p, n, c: mul(c, 1 + top * n.z - belly * max(0, -n.z - .2) * .5 + speck * fbm(p, f))
def p_cow(kind):
    base = shaded(.7, .10, .10, 5); brown, white, dark = lin('#5b3320'), lin('#b9ae9c'), lin('#2a2420')
    def paint(p, n, c):
        if kind == 'pied' and p.x < .62 and p.z > .30: c = mix(c, brown, (pn.noise(Vector((p.x * 2.6 + 3, p.y * 2.2, p.z * 2.4 + 7))) - .04) * 14)
        if kind == 'grey': c = mix(c, dark, .30 * max(0, 1 - abs(p.z - .30) * 5) + .35 * max(0, (p.x - .35) * 2) * (p.z < 1.0))
        if kind == 'red': c = mix(c, dark, .35 * max(0, 1 - p.z * 2.6))
        if kind == 'buff': c = mix(c, lin('#4a433d'), .5 * max(0, .5 - p.z) + .25 * max(0, n.z))
        return base(p, n, c)
    return paint
def p_goat(kind):
    base = shaded(.5, .14, .16, 14); w, k = lin('#c4b8a2'), lin('#1f1916')
    def paint(p, n, c):
        if kind == 'c' and p.x < .24 and p.z > .3: c = mix(c, lin('#6b4128'), (pn.noise(Vector((p.x * 6 + 1, p.y * 5, p.z * 5 + 2))) - .10) * 14)
        if kind == 'b': c = mix(c, k, 1.4 * max(0, n.z - .82) * 6 * (p.z > .55) * (abs(p.y) < .03))      # a dark line along the back
        if kind == 'a' and p.x < .2 and p.z > .3: c = mix(c, w, (pn.noise(Vector((p.x * 5 + 9, p.y * 4, p.z * 5))) - .20) * 14)
        return base(p, n, c)
    return paint
def p_dog(p, n, c): return shaded(.2, .10, .10, 12)(p, n, mix(c, lin('#cdb288'), 1.5 * max(0, -n.z - .25) + (.8 if p.x > .20 and p.z < .46 and n.x > .3 else 0)))
def p_buck(male):
    pale = lin('#d8ccb6'); tan = lin('#8a6238')
    def paint(p, n, c):
        c = mix(c, pale, (.615 - p.z - .05 * n.z) * 30 * (abs(p.x) < .42) * (p.z > .42)); inner = (p.y > 0) != (n.y > 0)
        if p.z < .5 and inner and abs(n.y) > .3: c = mix(c, pale, .9)
        if male and p.x < -.40 and p.z > .55: c = mix(c, pale, .7 * (n.x < -.5))
        if not male: c = mix(c, tan, .3 * max(0, n.z))
        for e, r in EYES:
            if (p - e).length < r * 1.15: c = mix(c, pale, 1.0 if male else .55)     # the white ring round the eye
        if male and p.x > .40 and n.z < -.35: c = mix(c, pale, .8)
        return shaded(.15, .16, .08, 12)(p, n, c)
    return paint
def p_langur(p, n, c): return shaded(.35, .14, .14, 16)(p, n, mix(c, lin('#8a7a62'), .4 * max(0, n.z)) if max(c) > .1 else c)


# ------------------------------------------------------------------ sitting and scratching have bodies of their own
def langur_sit(P):
    """On his haunches, hands on his knees or at his mouth, the tail behind him on the ground."""
    c, pale, black = LANGUR['coat'], '#cfc2a8', '#120e0c'; t = P.get('hand', 0); yaw = R(P.get('yaw', 0)); r = .024
    skin([(-.08, 0, .06, .08, .08), (-.06, 0, .16, .098, .100), (-.01, 0, .30, .085, .090), (.03, 0, .42, .075, .070), (.05, 0, .50, .05, .05)], c, seg=14)
    for s in (1, -1):
        skin([(-.06, s * .07, .10, .05, .06), (.10, s * .10, .22, .038, .045), (.18, s * .10, .27, .030, .034)], c, seg=9); skin([(.18, s * .10, .26, .028, .030), (.14, s * .10, .12, .020, .024), (.12, s * .095, .025, .020, .022)], c, seg=9); skin([(.10, s * .095, .018, .022, .016), (.21, s * .10, .014, .024, .013)], black, seg=8)
        h = V(.19, s * .09, .30) if not (t and s > 0) else V(.17 + .02 * t, .035, .44 + .03 * t); el = V(.10, s * .125, .30) if h.z < .4 else V(.13, .11, .33)
        skin([(.03, s * .075, .43, .032, .036), (*el, .024, .026), (*h, .017, .018)], c, seg=8); egg(h, (.024, .018, .018), black, seg=8)
    d = V(cos(yaw), sin(yaw), 0); sd = V(-sin(yaw), cos(yaw), 0); e = V(.055, 0, .555); m = Matrix((d, sd, Z)).transposed(); egg(e, (.070, .066, .068), pale, m); egg(e + d * .012 - Z * .035, (.055, .078, .035), pale, m); egg(e + d * .050 - Z * .006, (.030, .042, .042), black, m); egg(e + d * .072 - Z * .026, (.030, .026, .022), black, m)
    for s in (1, -1): egg(e + sd * s * .064 - Z * .002, (.010, .018, .022), black, m, 8); bead(e + d * .080 + sd * s * .019 + Z * .010, .008, '#8a5a2c')
    tl = [(-.12, 0, .07), (-.26, -.04, .035), (-.40, .05, .030), (-.52, .18, .030), (-.50, .32, .030)]; skin([(*q, .017, .017) for q in tl], c, seg=8)


def dog_scratch(P):
    """Sitting, leaning over, a hind foot at the neck."""
    c, pale = DOG['coat'], DOG['pale']; k = P['k']; skin([(-.12, .02, .06, .06, .07), (-.09, .015, .14, .088, .098), (0, 0, .27, .085, .098), (.08, -.01, .38, .070, .080), (.11, -.02, .45, .05, .055)], c, seg=14)
    for s in (1, -1): skin([(.07, s * .05, .34, .034, .044), (.11, s * .055, .18, .022, .024), (.12, s * .055, .025, .020, .020)], c, seg=8); egg((.135, s * .055, .016), (.032, .022, .016), pale, seg=8)
    skin([(-.09, -.07, .13, .05, .07), (.02, -.115, .10, .035, .04), (.03, -.12, .03, .020, .022), (.11, -.12, .018, .018, .015)], c, seg=9)
    f = V(.075 + .02 * k, .115, .40 + .045 * k); skin([(-.08, .07, .15, .05, .065), (.02, .16, .20, .034, .040), (-.02, .20, .30 + .02 * k, .020, .022), (*f, .015, .016)], c, seg=9)
    e = V(.13, .035, .475); d = V(.80, .52, -.18).normalized(); sd = V(-.5, .84, .2); sd = (sd - d * sd.dot(d)).normalized(); u = d.cross(sd); m = Matrix((d, sd, u)).transposed(); skin([(.09, 0, .40, .055, .06), (*e, .045, .048)], c, seg=10)
    skin([(*(e + d * x * .215 + u * z * .215), w * .215, h * .215) for x, z, w, h in DOG['skull']], DOG['face'], math.atan2(d.y, d.x), seg=12); egg(e + d * .21, (.012, .013, .011), '#0e0a09', m, 8)
    for s in (1, -1): skin([(*(e + sd * s * .030 + u * .03), .014, .010), (*(e + sd * s * .045 + u * .08 - d * .01), .022, .010), (*(e + sd * s * .055 + u * .125 - d * .02), .006, .006)], '#8a5c30', math.atan2(d.y, d.x) + pi / 2, seg=7); bead(e + d * .085 + sd * s * .034 + u * .022, .014, '#0a0604')
    skin([(-.14, .02, .06, .024, .024), (-.24, -.03, .035, .024, .024), (-.30, -.14, .03, .020, .020), (-.24, -.24, .028, .010, .010)], c, seg=8)


# ------------------------------------------------------------------ birds
def wing(S, side, a1, a2, sweep_, root, body):
    """A spread wing: the arm rises by a1, the hand by a2 more (degrees); every flight feather is its own."""
    W = S['wing']; L, ch = W['len'], W['chord']; a1, a2 = R(a1), R(a2); sw = R(sweep_); E = root + V(cos(a1) * 0 + sin(sw) * -.02, side * cos(a1) * L * .42, sin(a1) * L * .42) + V(.10 * L, 0, 0); d2 = V(-sin(sw), side * cos(sw) * cos(a1 + a2), cos(sw) * sin(a1 + a2)).normalized(); T_ = E + d2 * L * .30
    up1 = V(0, -side * sin(a1), cos(a1)); up2 = V(0, -side * sin(a1 + a2), cos(a1 + a2)); cov, fl, tip = W['cov'], W['fl'], W['tip']; n = 8
    for k in range(n): t = k / (n - 1); p = root.lerp(E, t); feather(p + V(.0, 0, 0), p + V(-ch * (1.0 - .06 * t), side * L * .03, -.004), ch * .16, fl, tip, up1, tip=.9)
    m = W.get('fingers', 9)
    for k in range(m): t = k / (m - 1); p = E.lerp(T_, t); a = t ** 1.15 * R(W.get('fan', 78)); d = V(-cos(a), 0, 0) + d2 * sin(a) + V(-d2.x * 0, 0, 0); ln = ch * (1 - t) + L * W.get('hand', .62) * t; ln = ch * .98 + (L * W.get('hand', .60) - ch * .98) * sin(t * pi / 2) * (1 - .10 * (t > .95)); feather(p, p + d.normalized() * ln, ch * W.get('slim', .13), fl, tip, up2, tip=W.get('blunt', .7), fat=.6)
    for k in range(9): t = k / 8; p = root.lerp(E, t) if t < .7 else E.lerp(T_, (t - .7) / .3); u = up1 if t < .7 else up2; feather(p + u * .006 + V(ch * .03, 0, 0), p + u * .006 + V(-ch * (.55 - .22 * t), side * L * .02, 0), ch * .13, W.get('cov0', cov), cov, u, tip=.9)
    b = W['bone']; stick([root, E, T_], [b * 1.5, b * 1.2, b * .6], W.get('cov0', cov), 7)


def bird(S, P):
    """Standing: P has neck (points from the breast), feet [(x, z)] and tilt. Flying: flap (a1, a2, sweep)."""
    fly = 'flap' in P; tilt = R(P.get('tilt', S['tilt'] if not fly else S.get('flytilt', 4))); z0 = P.get('z', S['z']) if not fly else S.get('flyz', 0) + P.get('lift', 0); o = V(0, 0, z0); yaw = R(P.get('yaw', 0))
    B = lambda x, y, z: o + V(x * cos(tilt) - z * sin(tilt), y, x * sin(tilt) + z * cos(tilt)); skin([(*B(x, 0, z), w, h) for x, z, w, h in S['body']], S['coat'], seg=16)
    pts = P.get('neck', S['neck']); q = [B(x, 0, z) if k == 0 else o + V(x * cos(yaw) if k > 1 else x, x * sin(yaw) if k > 1 else 0, z) for k, (x, z, _) in enumerate(pts)]; skin([(*p, r, r) for p, (_, _, r) in zip(q, pts)], S.get('neckcol', S['coat']), yaw * .6, seg=10)
    e = q[-1]; d = P.get('beak', S.get('beakdir', -8)); d = V(cos(R(d)) * cos(yaw), cos(R(d)) * sin(yaw), sin(R(d))); sd = V(-sin(yaw), cos(yaw), 0); u = d.cross(sd); m = Matrix((d, sd, u)).transposed(); r = S['hr']; egg(e, (r * 1.2, r * .92, r), S.get('headcol', S.get('neckcol', S['coat'])), m)
    bl, bw = S['beak']; bc = S['beakcol']; hook = S.get('hook', 0); tube([tuple(p) for p in (e + d * r * .7, e + d * (r + bl * .5) - u * bl * hook * .15, e + d * (r + bl) - u * bl * hook)], [bw, bw * .72, bw * .12], mat(bc, .5), seg=7)
    for s in (1, -1): bead(e + d * r * .45 + sd * s * r * .82 + u * r * .18, S.get('eyer', r * .24), S.get('eyecol', '#0a0604'))
    if 'extra' in S: S['extra'](e, d, sd, u, r, P)
    if fly:
        root = B(S['body'][3][0] + .02, 0, S['body'][3][3] * .45)
        for s in (1, -1): wing(S, s, *P['flap'], root + V(0, s * S['body'][3][2] * .7, 0), B)
        if S.get('trail'): L = S['trail']; [stick([B(-.12, s * .012, -.02), B(-.12 - L * .75, s * .014, -.03), B(-.12 - L, s * .016, -.035)], S['lr'], S['legcol'], 5) for s in (1, -1)]
    else:
        for n, (fx, fz) in enumerate(P.get('feet', [(0, 0), (0, 0)])):
            s = 1 if n == 0 else -1; hip = B(S.get('hipx', -.01), s * S['wide'], -S['body'][3][3] * .55); f = V(fx + .012, s * S['wide'] * .85, fz + .006); l = (hip.z - .006) * .54 + .002; k = knee(hip, f, l, l, -1); lr = S['lr']; stick([hip, k, f], [lr * 1.5, lr, lr], S['legcol'], 6); egg(hip, (S['wide'] * .9, S['wide'] * .7, S['body'][3][3] * .5), S.get('thighcol', S['coat']), seg=8)
            for a in (-32, 0, 32, 180): a = R(a); L = S['toe'] * (.6 if a > 3 else 1); stick([f, f + V(cos(a) * L, sin(a) * L, -.002 if fz < .005 else -.35 * L)], [lr * .9, lr * .5], S['legcol'], 5)
        if not P.get('bare'):
            for s in (1, -1): F_ = S['fold']; egg(B(F_[0], s * F_[1], F_[2]), F_[3], S.get('wingcol', S['coat']), Matrix.Rotation(-tilt + R(F_[4]), 3, 'Y') @ Matrix.Rotation(R(s * 5), 3, 'Z'))
    S['tailfn'](S, P, B)


def fantail(S, P, B):
    n, L, w, spread, drop = S['tailf']; spread = P.get('spread', spread); a0 = B(S['body'][0][0] + .02, 0, S['body'][0][1]); t = R(P.get('tail', drop)); lens = S.get('fork', 0)
    for k in range(n): q = 2 * k / (n - 1) - 1; a = R(spread) * q; ln = L * (1 - lens * (1 - abs(q)) if lens > 0 else 1 + lens * abs(q)); d = V(-cos(a) * cos(t), sin(a), cos(a) * sin(t)); feather(a0 + Z * .003 * (n - abs(q) * n) * .2, a0 + d * ln, w, S['tailcol'][0], S['tailcol'][1], tip=S.get('blunttail', .8), fat=.6)


def comb(big):
    def f(e, d, sd, u, r, P):
        m = Matrix((d, sd, u)).transposed(); red = '#c0281c'
        for k in range(4 if big else 3): spot(e + d * r * (.85 - .55 * k) + u * r * (1.05 + (.4 if big else .05) * sin(.6 + k * .7)), (r * .42, r * .26, r * (.85 if big else .62)), red, m)
        for s in (1, -1): spot(e + d * r * .8 - u * r * (1.25 if big else 1.0) + sd * s * r * .25, (r * .30, r * .20, r * (.75 if big else .38)), red, m); spot(e + d * r * .45 + sd * s * r * .82, (r * .5, r * .16, r * .42), '#b8402c', m)
    return f
def crest(e, d, sd, u, r, P):      # the peafowl's little crown
    for k in range(5): a = (k - 2) * .27; q = e + u * r * .8; t = q + (u * cos(a) - d * (sin(a) - .25)) * r * 2.1; stick([q, t], r * .10, '#20443a', 4); egg(t, (r * .25, r * .16, r * .25), '#2a5a8a' if P.get('cock') else '#3f6a4a', seg=6)
def sickles(S, P, B):              # the cock's tail: high arching feathers
    a0 = B(S['body'][0][0] + .02, 0, S['body'][0][1] + .01)
    for k in range(13):
        q = (k % 5 - 2) / 2; h = 1 - (k // 5) * .22; c = ('#123a30', '#173f4a', '#1b2a24')[k % 3]; p0 = a0; p1 = a0 + V(-.07 * h, q * .035, .15 * h); p2 = a0 + V(-.18 * h - .02 * (k % 3), q * .07, .18 * h); p3 = a0 + V(-.27 * h, q * .09, .05 * h); up = V(-.6, 0, .8)
        for a, b, w in ((p0, p1, .022), (p1, p2, .024), (p2, p3, .018)): feather(a, b + (b - a) * .15, w, c, '#2c6a56' if k % 2 else '#1f4f6a', up, tip=.9)


EYE1, EYE2, EYE3 = '#c08c34', '#2a9f9a', '#101c5a'
def train(S, P, B):
    """The peacock's train. open 0: folded behind him, 1: spread like a wheel; every long feather ends in an eye."""
    o = P.get('open', 0.); a0 = B(-.15, 0, .05); G = ('#2f7438', '#3f8743', '#2a6650', '#5a853a'); lean = P.get('lean', -.22); q = o * o * (3 - 2 * o); shake = P.get('shake', 0)
    for ring, (n, L) in enumerate(((18, 1.18), (16, .95), (13, .72), (10, .50))):
        for k in range(n):
            u = (k + .5 * (ring % 2)) / (n - .5) * 2 - 1; a = R(90 - u * 102); opened = V(lean, cos(a), sin(a)); shut = V(-1, u * .15 * (1 + ring * .2), -.31 + .035 * ring + .02 * abs(u)); d = (shut * (1 - q) + opened * q); d.normalize(); wob = .02 * sin(k * 2.3 + shake * 3); d.y += wob * o; d.x += wob * o * .5
            ln = L * (1 + .02 * sin(k * 7)); p0 = a0 + V(-.02 * ring * (1 - q) + .02 * ring * q, 0, .008 * ring + .02 * q); up = V(1, 0, .2).lerp(Z, 1 - q).normalized() if q > .3 else Z; tip_ = p0 + d * ln; w = (.030 + .030 * q) * (1.0 - .10 * ring)
            if tip_.z < .03: tip_.z = .03 + .006 * ring
            c = mul(lin(G[(k + ring) % 4]), .75 + .5 * ((k * 7 + ring * 3) % 5) / 5); feather(p0, tip_, w, mul(c, .35), c, up, tip=1.0, fat=.72)
            m = 1 if q > .5 else .85; e = p0.lerp(tip_, .955) + up * .010
            if q > .5 or k % 2 == 0 or ring > 1:
                f = (.30, 1, 1) if q > .5 else (1.15, .9, .2)
                ball(.054 * m, mat(EYE1, .6), None, tuple(e), f, seg=8); ball(.036 * m, mat(EYE2, .5), None, tuple(e + up * .012), f, seg=8); ball(.019 * m, mat(EYE3, .4), None, tuple(e + up * .022), f, seg=6)
    if q > .3:                     # the short brown wing quills held out behind the fan
        for s in (1, -1): egg(a0 + V(-.05, s * .10, -.02), (.05, .10, .09), '#9a6a3c', seg=8)


def dark_tail(S, P, B): fantail(S, P, B)


HEN = dict(coat='#7a4a26', neckcol='#b07a34', wingcol='#4e2e18', thighcol='#8a5c34', tilt=14, z=.205, wide=.036, lr=.0085, legcol='#b89440', toe=.040, hipx=.0,
    body=[(-.125, .035, .012, .016), (-.10, .025, .042, .045), (-.04, .00, .068, .072), (.02, -.005, .072, .078), (.075, .005, .052, .060), (.105, .02, .028, .034)], neck=[(.070, .01, .052), (.100, .070, .038), (.112, .125, .027), (.122, .160, .024)], hr=.026, beak=(.026, .011), beakcol='#c79a4a', extra=comb(False), eyecol='#1a0c06', eyer=.0062,
    fold=(-.02, .064, .012, (.095, .020, .050), 4), tailfn=fantail, tailf=(9, .150, .030, 20, 36), tailcol=('#4a2c18', '#2a1a12'), voxel=.0070, px=(64, 60, 30, 42), size=1.55, colours=32)
COCK = dict(HEN, coat='#5a1f14', neckcol='#c07a24', wingcol='#7a2a16', thighcol='#1f2a26', tilt=22, z=.27, beak=(.026, .010), body=[(-.125, .05, .014, .018), (-.10, .03, .045, .048), (-.04, .00, .070, .076), (.02, -.005, .074, .082), (.08, .005, .054, .064), (.11, .02, .030, .036)], neck=[(.075, .03, .056), (.112, .110, .042), (.125, .185, .028), (.137, .235, .025)], hr=.028, extra=comb(True), tailfn=sickles, px=(76, 76, 40, 54))
PEACOCK = dict(coat='#1b3f7c', neckcol='#1f4a9a', headcol='#1f4a9a', wingcol='#a08a64', thighcol='#6a5238', tilt=8, z=.42, wide=.055, lr=.0115, legcol='#8c8070', toe=.07, hipx=-.03,
    body=[(-.22, .05, .02, .03), (-.18, .04, .075, .075), (-.06, .01, .115, .115), (.05, .00, .118, .125), (.14, .02, .080, .095), (.19, .04, .040, .05)], neck=[(.13, .03, .070), (.205, .14, .044), (.215, .28, .030), (.235, .38, .028)], hr=.034, beak=(.042, .012), beakcol='#a89c86', extra=crest, eyecol='#e6dcc8', eyer=.009,
    fold=(-.05, .100, .025, (.150, .026, .075), 4), tailfn=train, tailcol=None, voxel=.0115, px=(196, 160, 92, 106), size=1.12, colours=56)
PEAHEN = dict(PEACOCK, coat='#6f5a40', neckcol='#4f6a48', headcol='#6a4a34', wingcol='#7a6448', thighcol='#a8967a', size=1.08, tailfn=fantail, tailf=(9, .30, .030, 9, -10), tailcol=('#5a4632', '#6f5a42'), px=(110, 96, 54, 66), colours=36)
EGRET = dict(coat='#cfccc0', neckcol='#cfccc0', wingcol='#cdc9bc', thighcol='#d0ccbe', tilt=22, z=.27, wide=.030, lr=.0085, legcol='#1c1a16', toe=.05, hipx=-.02, flyz=0, flytilt=3,
    body=[(-.15, .02, .012, .014), (-.12, .012, .034, .036), (-.05, .00, .056, .060), (.02, -.004, .058, .064), (.08, .004, .040, .046), (.115, .015, .022, .028)], neck=[(.085, .02, .036), (.155, .06, .025), (.115, .165, .020), (.135, .245, .020)], hr=.026, beak=(.080, .0105), beakcol='#c79a34', eyecol='#2a200c', eyer=.0055,
    fold=(-.045, .050, .010, (.120, .016, .044), 2), tailfn=fantail, tailf=(5, .075, .020, 9, 0), tailcol=('#d0ccbe', '#dcd8cc'), trail=.20, wing=dict(len=.47, chord=.17, cov='#cfccc0', fl='#c9c5b6', tip='#dedacf', bone=.010, fan=70, hand=.50), voxel=.0085, px=(124, 110, 58, 70), size=1.45, colours=28)
CROW = dict(coat='#0b0a0c', neckcol='#4e4a47', headcol='#0c0b0c', wingcol='#0e0c11', thighcol='#0c0b0c', tilt=14, z=.135, wide=.026, lr=.0068, legcol='#121012', toe=.032, hipx=-.01,
    body=[(-.13, .02, .010, .012), (-.10, .012, .034, .034), (-.03, .00, .052, .055), (.03, .00, .050, .055), (.075, .01, .036, .040), (.10, .02, .024, .026)], neck=[(.075, .015, .036), (.10, .055, .030), (.12, .085, .024)], hr=.0245, beak=(.045, .0095), beakcol='#141214', hook=.12, eyecol='#3a322a', eyer=.0055,
    fold=(-.045, .045, .010, (.115, .014, .034), 2), tailfn=fantail, tailf=(7, .150, .022, 9, -10), tailcol=('#0c0b0d', '#141118'), wing=dict(len=.40, chord=.15, cov='#121014', fl='#0a090b', tip='#100e12', bone=.010, fan=66, hand=.56, slim=.15), voxel=.0075, px=(100, 84, 46, 50), size=1.45, colours=28)
PARAKEET = dict(coat='#5f9a34', neckcol='#6aa53a', headcol='#6aa53a', tilt=10, z=.1, wide=.02, lr=.004, legcol='#777', toe=.02, body=[(-.085, .005, .008, .008), (-.065, .003, .024, .024), (-.02, 0, .036, .036), (.02, 0, .036, .037), (.055, .002, .028, .030), (.075, .004, .02, .022)], neck=[(.06, .002, .024), (.085, .006, .022), (.10, .008, .021)], hr=.0225, beak=(.016, .012), beakcol='#a3261c', hook=.7,
    fold=(0, .03, 0, (.08, .01, .02), 0), tailfn=fantail, tailf=(6, .24, .013, 6, 2), fork=-.55, blunttail=.4, tailcol=('#4c8a3a', '#3f86a0'), wing=dict(len=.235, chord=.085, cov='#6aa53a', fl='#3f7030', tip='#2c4a30', bone=.007, fan=62, hand=.62, slim=.17, blunt=.5), voxel=.006, px=(72, 64, 36, 30), size=1.55, colours=24)
KITE = dict(coat='#402c1c', neckcol='#4c3826', headcol='#5a4632', tilt=0, flytilt=1, z=.1, wide=.03, lr=.006, legcol='#b89440', toe=.03, body=[(-.20, .01, .015, .015), (-.15, .006, .040, .040), (-.05, .00, .062, .058), (.04, .00, .064, .060), (.11, .006, .048, .048), (.15, .012, .034, .034)], neck=[(.12, .01, .042), (.17, .012, .036), (.195, .012, .034)], hr=.036, beak=(.030, .013), beakcol='#2c2620', hook=.7,
    fold=(0, .05, 0, (.1, .01, .03), 0), tailfn=fantail, tailf=(9, .27, .028, 17, 0), fork=.16, blunttail=.95, tailcol=('#6a4c30', '#4a3524'), wing=dict(len=.76, chord=.22, cov='#5c4229', cov0='#4c3622', fl='#352517', tip='#140e09', bone=.016, fingers=10, fan=72, hand=.50, slim=.115, blunt=.55), voxel=.011, px=(150, 120, 74, 62), size=1.05, colours=30)


def p_bird(kind):
    base = shaded(.35, .16, .12, 30); buff = lin('#a08a64'); brown = lin('#4a3826')
    def paint(p, n, c):
        if kind in ('hen', 'cock') and c[0] < .5: c = mul(c, .82 + .36 * (.5 + .5 * sin(p.x * 210 + 9 * sin(p.z * 150 + p.y * 90))) if kind == 'hen' else 1)
        if kind == 'peacock' and max(abs(a - b) for a, b in zip(c, buff)) < .05: c = mix(c, brown, .5 + .5 * sin(p.x * 120 + p.z * 60))
        if kind == 'peacock' and p.z < .8: c = mix(c, lin('#1d6a72'), .35 * max(0, .5 + fbm(p, 14))) if c[2] > c[0] * 2 else c
        if kind == 'peahen': c = mix(c, lin('#b8a88c'), .9 * max(0, .43 - p.z) * 9) if p.x < .17 else c
        if kind == 'parakeet' and .068 < p.x < .078 and n.z < .75: c = mix(c, lin('#3a1a1e'), .8)      # the ring round the neck
        return base(p, n, c)
    return paint


# ------------------------------------------------------------------ the movements. name: [poses]; stride: metres covered by one round of the walk
def walk(kind, n, stride, lift, bob=.0, **kw):
    out = []
    for i in range(n):
        t = i / n; p = dict(feet=gait(kind, t, stride, lift), up=bob * cos(4 * pi * t), swish=.5 * sin(2 * pi * t), **kw); p['neck'] = p.get('neck', 0) + 2.5 * sin(4 * pi * t) if 'neck' in p else None; p = {k: v for k, v in p.items() if v is not None}; out.append(p)
    return out
def strut(n, stride, lift, neck, dip=.012, **kw):
    """Birds walk with the head held still in the air while the body moves on: it goes back a little and then darts forward."""
    out = []
    for i in range(n):
        t = i / n; h = dip * (1 - 2 * abs((t * 2) % 1 - .5) * 2); out.append(dict(feet=[step(t, stride, lift, .6), step(t + .5, stride, lift, .6)], neck=[(x + h * (k / (len(neck) - 1)), z, r) for k, (x, z, r) in enumerate(neck)], **kw))
    return out
def flaps(n, up, down, wrist, sweep_, lift):
    out = []
    for i in range(n): a = 2 * pi * i / n; k = cos(a); out.append(dict(flap=((up - down) / 2 * k + (up + down) / 2, -wrist * sin(a) - wrist * .3, sweep_ + 14 * max(0, -sin(a + .2))), lift=-lift * sin(a - .3)))
    return out

def bound(S):
    """The blackbuck's leap: gather, spring, hang in the air with the legs drawn up, reach, land, swing through."""
    h = .17; P = [dict(feet=[(.24, 0), (.18, 0), (-.05, .10), (-.12, .14)], up=-.05, pitch=6, neck=52), dict(feet=[(-.24, .02), (-.30, .02), (.12, .32), (.05, .36)], up=.14, pitch=19, neck=50), dict(feet=[(-.34, .36), (-.40, .42), (.26, .66), (.18, .70)], up=.44, pitch=9, neck=52), dict(feet=[(-.20, .66), (-.26, .72), (.30, .68), (.22, .74)], up=.50, pitch=-2, neck=55), dict(feet=[(-.10, .46), (-.16, .50), (.32, .26), (.24, .36)], up=.30, pitch=-11, neck=60), dict(feet=[(.12, .24), (.05, .28), (.16, .0), (.08, .02)], up=.03, pitch=-13, neck=64)]
    for p in P: p['tail'] = 55
    return P


GRAZE = dict(goat=dict(neck=-46, head=-22, reach=1.25), cow=dict(neck=-46, head=-30, reach=1.22), buck=dict(neck=-46, head=-22, reach=1.30))
def four(kind, S, paint, nw, stride, lift, bob, extra=None, walkneck=None):
    g = GRAZE.get(kind); fr = {}
    fr['stand'] = [dict(), dict(yaw=38, ears=1, swish=.6), dict(yaw=-34, swish=-.5)]
    if g: spread = [(0, 0), (0, 0), (.05, 0), (-.05, 0)]; fr['graze'] = [dict(g, feet=spread), dict(g, feet=spread, yaw=14, head=g['head'] - 8, swish=.7, tail=30), dict(g, neck=g['neck'] + 7, feet=spread, yaw=-9, swish=-.3)]
    fr['walk'] = walk('trot' if kind == 'dog' else 'walk', nw, stride, lift, bob, neck=(S['neck'] - 12 if walkneck is None else walkneck)); fr.update(extra or {}); return dict(S=S, paint=paint, fr=fr, stride=stride / (.64 if kind != 'dog' else .46), make=beast)

ANIMALS = {}
for k_, (S_, n_) in dict(cow_a=(GREYCOW, 'grey'), cow_b=(REDCOW, 'red'), cow_c=(PIEDCOW, 'pied')).items():
    ANIMALS[k_] = four('cow', S_, p_cow(n_), 8, .62, .12, .008, dict(lie=[dict(lie=1, up=-.60, neck=26), dict(lie=1, up=-.60, neck=20, yaw=32, ears=1), dict(lie=1, up=-.60, neck=20, yaw=-30)]), 8)
ANIMALS['buffalo'] = dict(S=BUFFALO, paint=p_cow('buff'), make=beast, stride=1, water=True, fr=dict(lie=[dict(swim=1, up=-1.02, neck=40, head=-58), dict(swim=1, up=-1.02, neck=38, yaw=36, head=-56, ears=1), dict(swim=1, up=-1.05, neck=32, yaw=-32, head=-44)]))
for k_, S_ in GOATS.items(): ANIMALS[k_] = four('goat', S_, p_goat(k_[-1]), 6, .30, .06, .005)
ANIMALS['dog'] = four('dog', DOG, p_dog, 6, .30, .09, .012, dict(lie=[dict(lie=1, up=-.325, neck=42), dict(lie=1, up=-.325, neck=-22, head=6, reach=1.05), dict(lie=1, up=-.325, neck=40, yaw=48)], scratch=[dict(k=0), dict(k=1)]), 34)
for k_, male in (('buck', True), ('doe', False)): ANIMALS[k_] = four('buck', buck(male), p_buck(male), 6, .40, .08, .005, dict(leap=bound(None)), 44)
ANIMALS['langur'] = four('langur', LANGUR, p_langur, 6, .34, .07, .008, dict(sit=[dict(), dict(yaw=42), dict(hand=1), dict(hand=.3, yaw=-25)]), 18)
def birds(S, kind, fr, stride=1): return dict(S=S, paint=p_bird(kind), fr=fr, stride=stride, make=bird)
PECK = lambda S, x, z: [(*S['neck'][0],), (S['neck'][0][0] + x * .45, (S['neck'][0][1] + z) * .5 + .03, S['neck'][1][2]), (S['neck'][0][0] + x * .75, z * .7, S['neck'][-1][2]), (S['neck'][0][0] + x, z, S['neck'][-1][2])]
hen_low = PECK(HEN, .075, -.165); ANIMALS['hen'] = birds(HEN, 'hen', dict(stand=[dict(), dict(yaw=50)], peck=[dict(neck=hen_low, beak=-68, tilt=-8), dict(neck=[(x, z + .035, r) for x, z, r in hen_low], beak=-55, tilt=-4)], walk=strut(6, .10, .03, HEN['neck']), scare=[dict(flap=(50, 10, 10)), dict(flap=(-8, -14, 18))]), .10 / .6)
HEN['wing'] = dict(len=.19, chord=.10, cov='#8a5a30', fl='#5a3a20', tip='#3a2618', bone=.008, hand=.5, fan=60, slim=.18); HEN['flyz'] = .215
cl = PECK(COCK, .09, -.215); up_ = [(.07, .04, .048), (.095, .14, .035), (.10, .23, .026), (.115, .285, .025)]; ANIMALS['cock'] = birds(COCK, 'cock', dict(stand=[dict(), dict(yaw=45)], crow=[dict(neck=up_, beak=38, tilt=34)], peck=[dict(neck=cl, beak=-66, tilt=-6), dict(neck=[(x, z + .04, r) for x, z, r in cl], beak=-55)], walk=strut(6, .12, .035, COCK['neck'])), .12 / .6)
pl = [(.13, .02, .066), (.25, -.02, .044), (.30, -.20, .031), (.325, -.345, .030)]; ck = dict(cock=1)
ANIMALS['peacock'] = birds(PEACOCK, 'peacock', dict(stand=[dict(ck), dict(ck, yaw=45)], peck=[dict(ck, neck=pl, beak=-64)], walk=strut(6, .22, .07, PEACOCK['neck'], .02, **ck), fan=[dict(ck, open=.35), dict(ck, open=.7), dict(ck, open=1, lean=-.26), dict(ck, open=1, lean=-.16, shake=1), dict(ck, open=1, lean=-.21, shake=2, yaw=20)]), .22 / .6)
ANIMALS['peahen'] = birds(PEAHEN, 'peahen', dict(stand=[dict(), dict(yaw=45)], peck=[dict(neck=pl, beak=-64), dict(neck=[(x, z + .05, r) for x, z, r in pl], beak=-50)], walk=strut(6, .20, .06, PEAHEN['neck'], .02)), .20 / .6)
en = EGRET['neck']; stalk = [(.085, .02, .036), (.165, .05, .025), (.185, .13, .020), (.24, .185, .020)]; hunt = [(.085, .01, .036), (.16, -.02, .025), (.20, -.10, .020), (.235, -.200, .020)]; tuck = [(.085, .01, .034), (.125, -.02, .026), (.105, .035, .020), (.135, .045, .017)]
ANIMALS['egret'] = birds(EGRET, 'egret', dict(stand=[dict(), dict(neck=[(.085, .02, .034), (.135, .05, .027), (.10, .115, .023), (.12, .155, .021)]), dict(yaw=45)], peck=[dict(neck=stalk, beak=-20), dict(neck=hunt, beak=-55, tilt=4)], walk=strut(6, .17, .06, stalk, .02, beak=-14), fly=[dict(p, neck=tuck, beak=-3) for p in flaps(6, 48, -34, 20, 6, .02)]), .17 / .6)
crowlow = [(.075, .0, .036), (.115, -.015, .029), (.145, -.055, .024)]; ANIMALS['crow'] = birds(CROW, 'crow', dict(stand=[dict(), dict(yaw=50), dict(neck=[(.075, .015, .036), (.11, .045, .030), (.14, .065, .024)], beak=8, tilt=2, tail=-24)], peck=[dict(neck=crowlow, beak=-52, tilt=-14)], walk=strut(6, .11, .03, CROW['neck'], .012), fly=flaps(6, 46, -30, 16, 8, .015)), .11 / .6)
ANIMALS['parakeet'] = birds(PARAKEET, 'parakeet', dict(fly=flaps(6, 52, -42, 14, 16, .01)))
ANIMALS['kite'] = birds(KITE, 'kite', dict(glide=[dict(flap=(9, -7, 10)), dict(flap=(13, -4, 6), tail=6)], fly=flaps(4, 34, -20, 14, 10, .02)))
MADE = {('langur', 'sit'): langur_sit, ('dog', 'scratch'): dog_scratch}
AIR = {('hen', 'scare'): False}


# ------------------------------------------------------------------ pictures
def clear():
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not o.is_shadow_catcher: bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        if not m.users: bpy.data.meshes.remove(m)


def frame(sc, ground, W, H, AX, AY, wet=False, air=False):
    """One picture: only the part that the animal and its shadow cover is rendered."""
    bpy.context.view_layer.update(); P = []; obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]
    for o in obs: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); m = np.array(o.matrix_world); P.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    p = np.concatenate(P); z = np.maximum(p[:, 2:], 0); q = p + z * np.array([.28, .60, -1.]); m = np.array(sc.camera.matrix_world.inverted()); k = PPU
    def at(a): u = a @ m[:3, :3].T + m[:3, 3]; return u[:, 0] * k + W / 2, H / 2 - u[:, 1] * k
    x, y = at(p if air else np.concatenate([p, q])); r = sc.render; r.use_border, r.use_crop_to_border = True, False; pad = 4
    if x.min() < 1 or x.max() > W - 1 or y.min() < 1 or y.max() > H - 1: print('CLIPPED', WHAT, x.min(), x.max() - W, y.min(), y.max() - H)
    r.border_min_x, r.border_max_x = max(0, (x.min() - pad) / W), min(1, (x.max() + pad) / W); r.border_min_y, r.border_max_y = max(0, 1 - (y.max() + pad) / H), min(1, 1 - (y.min() - pad) / H)
    rgb, cov, sh = render_layers(ground, W, H); rgb, s = crisp(rgb, cov); L = (rgb @ np.array([.3, .59, .11]))[..., None]; rgb = (L + (rgb - L) * .74) * np.array([1., 1.03, 1.03]) * (1 - (.30 if WHAT != 'egret' else 0) * np.clip((L / 255 - .32) / .5, 0, 1)); rim = s & (~np.roll(s, -1, 0) | ~np.roll(s, -1, 1) | ~np.roll(s, 1, 1) | ~np.roll(s, 1, 0)); keep = (rgb[..., 0] > 2.1 * rgb[..., 1]) & (rgb[..., 0] > 70) & (WHAT in ('hen', 'cock', 'parakeet')); red = rgb.copy(); fat = np.array(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))) > 0      # a dark line round everything that is thick enough to keep its colour inside it
    rgb[rim & fat] *= .50 if WHAT in ('egret', 'parakeet', 'hen', 'cock', 'crow') else .40; rgb[rim & ~fat] *= .82; rgb[keep] = red[keep] * 1.15; sh = np.array(Image.fromarray((np.clip(sh, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)), np.float32) / 255
    if air or wet: return rgb, s, sh * 0
    near, legs = np.zeros((2, H, W), np.uint8)
    def dot(on, a): u, v = at(a); on[np.clip(v.astype(int), 0, H - 1), np.clip(u.astype(int), 0, W - 1)] = 255
    low = p[(p[:, 2] < .025)].copy(); low[:, 2] = 0; dot(near, low); i = (p[:, 2] < .30); dot(legs, q[i])
    a = np.array(Image.fromarray(near).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur((1.4, .7))), np.float32) / 255; b = np.array(Image.fromarray(legs).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
    sh = np.maximum(sh, b); a = np.clip(a * 1.4, 0, 1); return rgb, s, np.where(a > .2, np.maximum(sh, a * 1.6), sh)


def afloat(im, sil, H0):
    """Rings of light where the hide meets the water, and a broken dark picture below."""
    a = np.array(im); H, W = sil.shape
    for x in range(W):
        ys = np.nonzero(sil[:, x])[0]
        if not len(ys): continue
        y = ys[-1]; a[max(0, y - 2):y, x, :3] = a[max(0, y - 2):y, x, :3] * .6; a[y, x] = (40, 60, 62, 220)
        if y + 10 >= H: continue
        if sin(x * .33) + sin(x * .71 + 1) > -1.1: a[y + 1, x] = (196, 212, 202, 225)
        for q in range(2, 9):
            if sin(q * 1.9 + sin(x * .2)) > -.3 + q * .08: a[y + q, x] = (22, 32, 36, 120)
    return Image.fromarray(a)


def drown(ob):
    import bmesh; bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(ob.data); bm.free()


def render(name):
    A = ANIMALS[name]; S = A['S']; W, H, AX, AY = fit(*S['px']); g = scene(W, H, AX, AY); sc = bpy.context.scene; sc.cycles.samples = int(os.environ.get('SAMPLES', 10)); sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
    dirs = [int(d) for d in os.environ.get('DIRS', '0,1,2,3,4,5,6,7').split(',')]; only = os.environ.get('ANIM'); raw = {}; n = 0; anims = {}
    for an, poses in A['fr'].items():
        if only and an not in only.split(','): continue
        anims[an] = [n, len(poses)]
        for P in poses:
            clear(); EYES.clear(); P = dict(P); make = MADE.get((name, an)); make(P) if make else A['make'](S, P); melt(S['voxel'], A['paint']); plume(); root = joint(); air = 'flap' in P and an != 'scare'
            for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]:
                if A.get('water'): drown(o)
                o.parent = root
            root.scale = (S['size'] * M,) * 3; g.location.z = 0
            for d in dirs: root.rotation_euler = (0, 0, d * pi / 4); raw[d, n] = frame(sc, g, W, H, AX, AY, A.get('water'), air)
            n += 1
        print(name, an, flush=True)
    pal = palette_of([v[:2] for v in raw.values()], S['colours']); cut = {}
    for k, (rgb, s, sh) in raw.items():
        im = sprite(rgb, s, sh, pal); im = afloat(im, s, AY) if A.get('water') else im; b = im.getchannel('A').getbbox(); cut[k] = (im.crop(b), AX - b[0], AY - b[1])
    WW = 1024 if sum((v[0].width + 1) * (v[0].height + 1) for v in cut.values()) < 1024 * 1000 else 2048; x = y = row = 0; pos = {}
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > WW: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (max(pos[k][0] + cut[k][0].width for k in cut), y + row))
    for k, p in pos.items(): sheet.paste(cut[k][0], p)
    save_png(sheet, os.path.join(OUT, name + '.png')); json.dump(dict(pixel=DENS, dirs=len(dirs), anims=anims, stride=round(A['stride'] * S['size'] * M, 3), frames=[[*pos[d, f], *cut[d, f][0].size, *cut[d, f][1:]] for d in dirs for f in range(n)]), open(os.path.join(OUT, name + '.json'), 'w'), separators=(',', ':')); print('done', name, sheet.size)
    if os.path.exists(TMP): os.remove(TMP)


def view(name, scale=3):
    m = json.load(open(os.path.join(OUT, name + '.json'))); a = Image.open(os.path.join(OUT, name + '.png')).convert('RGBA'); mm = json.load(open(os.path.join(SPR, 'manifest.json')))['units']['villager']; f = mm['frames'][0]; man = Image.open(os.path.join(SPR, mm.get('file', 'villager.png'))).convert('RGBA').crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))
    n = len(m['frames']) // m['dirs']; F = m['frames']; cw = max(q[4] for q in F) + max(q[2] - q[4] for q in F) + 3; ax = max(q[4] for q in F) + 1; ch = max(q[5] for q in F) + max(q[3] - q[5] for q in F) + 4; ay = max(q[5] for q in F) + 2; ay = max(ay, f[5] + 2); ch = max(ch, ay + 14); W = cw * n + 50; v = Image.new('RGBA', (W, ch * m['dirs']), (98, 128, 58, 255))
    if name == 'buffalo': v.paste((44, 92, 100, 255), (0, 0, *v.size))
    for i, q in enumerate(F): v.alpha_composite(a.crop((q[0], q[1], q[0] + q[2], q[1] + q[3])), (i % n * cw + ax - q[4], i // n * ch + ay - q[5]))
    v.alpha_composite(man, (W - 48, ay - f[5])); v.resize((v.width * scale, v.height * scale), 0).convert('RGB').save(os.path.join(OUT, name + '_view.png')); print(v.size)


def install():
    m = {}
    for j in sorted(glob.glob(os.path.join(OUT, '*.json'))):
        n = os.path.basename(j)[:-5]; e = json.load(open(j)); assert e['dirs'] == 8, n; shutil.copy(os.path.join(OUT, n + '.png'), os.path.join(SPR, 'life_%s.png' % n)); m[n] = e
    p = os.path.join(SPR, 'life.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(m); json.dump(old, open(p, 'w'), separators=(',', ':'), sort_keys=True); print('installed', *m)


if __name__ == '__main__':
    if WHAT == 'install': install()
    elif len(sys.argv) > 3 and sys.argv[3] == 'view': view(WHAT, int(os.environ.get('SCALE', 3)))
    else: render(WHAT)
