"""The page on which every story is told: a sheet of old paper in a slim border, standing on a table in the terrace of a fort before sunrise, with arms, a lamp, a relief and coins round it. Drawings and words are set in by the game.

    W=1200 H=1200 SAMPLES=96 python3 tools/blender/storypage.py <outdir> <thing>        one thing alone, on dark, in the light of the page
    W=2560 H=1440 ... <outdir> page                                                     all together, without the flames (TILE=3x2:0 for one piece of it)
    W=640 H=360 ... <outdir> glow                                                       only what the lamp gives, for its flicker
    W=2560 H=1440 ... <outdir> flames                                                   the flames alone on black, 36 pictures that close a ring, to be added to the page
All in metres; the table top is z = 0, the eye looks along +Y.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math, random
import numpy as np
import bpy
from mathutils import Vector
from core import joint, mesh, ball, rod, tube, loft, box, lin
from scenery import Nodes, lin4, surface, grand, eye, snap

R = math.radians; W, H = int(os.environ.get('W', 960)), int(os.environ.get('H', 540)); OUT, WHAT = sys.argv[1:3] if __name__ == '__main__' else ('.', '')
EYE, HALF, LOW = .42, .36, .672                    # height of the eye, half the width seen at distance 1, share of the picture below the eye's height
at = lambda x, d: ((x - .5) * 2 * HALF * d, d)     # x: share of the picture from the left, d: distance from the eye
up = lambda y, d: EYE + (1 - y - LOW) * 2 * HALF * d * 9 / 16      # y: share of the picture from the top
SHEET = 2.0                                        # distance of the paper
BOX = (.195, .046, .805, .745)                      # the paper in the picture: left, top, right, bottom


def light(k=1.):
    """The flame on the left, a sky before sunrise behind, and what the open side behind us gives: soft and weak."""
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); b.inputs[0].default_value = lin4('#7f93b4'); b.inputs[1].default_value = .10 * k
    def area(at_, to, size, e, c): l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e * k, size, lin(c); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at_; o.rotation_euler = (Vector(at_) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; return o
    area((-1.15, .55, 1.25), (.05, 2., .35), .7, 17, '#ffe6c8'); area((1.7, 3.3, 1.3), (.4, 1.9, .2), .9, 34, '#b4c6e6'); area((-1.9, 3.4, 1.1), (-.4, 1.9, .3), .8, 16, '#ffc9a0'); area((1.2, .3, 1.), (.5, 1.8, .2), 1.6, 7., '#d5d3d8')
    o = area((-.25, -.35, 2.3), (0, 1.7, .1), 2.4, 34, '#ffe9cf'); o.data.shape = 'RECTANGLE'; o.data.size_y = 1.7      # what steel and lacquer mirror
    l = bpy.data.lights.new('flame', 'POINT'); l.energy = 5.2 * k; l.color = lin('#ffbe80'); l.shadow_soft_size = .012; o = bpy.data.objects.new('flame', l); s.collection.objects.link(o); x, y = at(*LAMP[:2]); o.location = (x + .06, y - .02, LAMP[2] + .06)


LAMP = (.112, 1.70, .385)


# ------------------------------------------------------------------ gold laid into metal: patterns drawn flat, white on black
class Inlay:
    """A flat drawing w x h (in its own units, 4 points each), laid round a thing: vines, leaves, flowers, lines."""
    def __init__(s, w, h, k=4): from PIL import Image, ImageDraw; s.w, s.h, s.k, s.f = w, h, k, lambda x, y: (x, y); s.im = Image.new('L', (int(w * k), int(h * k)), 0); s.d = ImageDraw.Draw(s.im)
    def poly(s, P, v=255): s.d.polygon([(x * s.k, y * s.k) for x, y in (s.f(*q) for q in P)], fill=v)
    def line(s, P, t, v=255):
        P = [(x * s.k, y * s.k) for x, y in (s.f(*q) for q in P)]; r = t * s.k / 2; s.d.line(P, fill=v, width=max(1, round(2 * r)), joint='curve'); [s.d.ellipse((x - r, y - r, x + r, y + r), fill=v) for x, y in (P[0], P[-1])]
    def dot(s, x, y, r, v=255): x, y = s.f(x, y); s.d.ellipse([q * s.k for q in (x - r, y - r, x + r, y + r)], fill=v)
    def leaf(s, x, y, a, l, w, bend=0., v=255, vein=True):
        c = lambda t: (x + l * t * math.cos(a + bend * t), y + l * t * math.sin(a + bend * t)); n = lambda t: a + bend * t * 2 + math.pi / 2; wd = lambda t: w / 2 * math.sin(math.pi * t ** .8) ** .9 if t > 0 else 0; T = np.linspace(0, 1, 14)
        s.poly([(c(t)[0] + wd(t) * math.cos(n(t)), c(t)[1] + wd(t) * math.sin(n(t))) for t in T] + [(c(t)[0] - wd(t) * math.cos(n(t)), c(t)[1] - wd(t) * math.sin(n(t))) for t in T[::-1]], v)
        if vein: s.line([c(t) for t in np.linspace(.08, .8, 8)], w * .09, 0)
    def flower(s, x, y, r, n=7, a0=0., v=255):
        for i in range(n): s.leaf(x, y, a0 + 2 * math.pi * i / n, r, r * 4.1 / n, 0, v)
        s.dot(x, y, r * .34, 0); s.dot(x, y, r * .24, v)
    def vine(s, y, amp, step, n, x0=0., t=.8, flower=True):
        """A stem that swings from side to side round the whole thing, a flower in every hollow, leaves on both sides."""
        f = lambda x: y + amp * math.sin(math.pi * (x - x0) / step); s.line([(x, f(x)) for x in np.linspace(x0, x0 + n * step, n * 24)], t)
        for i in range(n):
            x = x0 + (i + .5) * step; e = 1 if i % 2 == 0 else -1; b = f(x); s.line([(x - step * .42 + step * .42 * q, f(x - step * .42) * (1 - q) + (y - e * amp * .35) * q + e * amp * .35 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 12)], t * .8)
            s.flower(x, y - e * amp * .35, amp * .62, 7, i) if flower else s.leaf(x, y + e * amp * .4, -e * math.pi / 2, amp * 1.2, amp * .7)
            for q, a, l in ((-.30, -.9, .8), (.16, .7, .75), (.34, -.5, .7), (-.08, 2.4, .55)): X = x + q * step; s.leaf(X, f(X), e * a, amp * l, amp * .34, e * .7)
    def save(s, name): f = os.path.join(OUT, '_%s_%d.png' % (name, os.getpid())); s.im.save(f); TEMP.append(f); return f


TEMP = []


def inlaid(name, path, bright='#c3c7c8', dull='#4b433c', gold='#d9a441', scale=60., rough_=.2, wear=.62, ground=None, relief=.00035):
    """Steel (or, with ground, lacquer) with gold laid in after the drawing at path; 'at' holds the place in it (0..1). The gold stands a hair above, is rubbed off where hands go, and dirt sits along its edge."""
    import desk; m, n, b = desk.principled(name)
    if not n: return m
    A = n.node('Attribute', 1, dict(attribute_name='at')); i = n.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); i.image.colorspace_settings.name = 'Non-Color'; i.interpolation = 'Cubic'; n.L.new(A, i.inputs[0]); g = n.xyz(i.outputs[0])[0]
    p = n.node('TexCoord', 3); f, h = n.noise(p, scale * .2, 6, .65, .5), n.noise(p, scale * 1.1, 5, .6); water_ = n.step(.44, .58, n.noise(n.vec('MULTIPLY', p, (1., 1., 2.6)), scale * 1.5, 7, .7, 2.2)); sc = desk.scratches(n, p, scale * 3.6, .7, .03); sc = n.math('MULTIPLY', sc, .22) if name == 'lacquer' else sc; hollow = n.step(.507, .44, n.node('NewGeometry', 'Pointiness')); blued = n.step(.10, .20, g); edge = n.math('MULTIPLY', n.math('MULTIPLY', n.step(.28, .6, g), n.step(.95, .6, g)), .9)
    keep = n.math('MULTIPLY', n.step(.45, .55, g), n.step(wear + .26, wear + .06, n.math('ADD', n.math('MULTIPLY', h, .45), n.math('MULTIPLY', f, .55)))); dirt = n.math('MINIMUM', n.math('ADD', n.math('MULTIPLY', hollow, .9), n.math('ADD', n.math('MULTIPLY', n.step(.54, .78, f), .42), n.math('MULTIPLY', edge, .7))), 1.)
    base = n.mix(n.math('MULTIPLY', water_, .55), bright, tuple(q * .62 for q in lin(bright))) if not ground else n.mix(f, ground, tuple(q * 1.9 for q in lin(ground))); base = n.mix(n.math('MULTIPLY', blued, .9), base, '#141518'); c = n.mix(keep, n.mix(dirt, base, dull), n.mix(n.math('MULTIPLY', dirt, .7), gold, '#5e4015')); c = n.mix(n.math('MULTIPLY', sc, .3), c, bright if not ground else '#6b5848')
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('SUBTRACT', 1., n.math('MULTIPLY', dirt, .3)) if not ground else keep); n.put(b.inputs['Roughness'], n.math('ADD', rough_, n.math('ADD', n.math('MULTIPLY', dirt, .28), n.math('ADD', n.math('MULTIPLY', h, .14), n.math('MULTIPLY', sc, .15)))))
    desk.bump(n, b, n.math('ADD', n.math('MULTIPLY', keep, 1.), n.math('ADD', n.math('MULTIPLY', sc, -.5), n.math('MULTIPLY', h, .5))), relief); return m


def place_in(o, u, v): o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([u, v, 0 * u], -1).astype(np.float32).ravel()); return o


# ------------------------------------------------------------------ the helmet
def rings(j, at_, a0, a1, rows, pitch, mats, pick, seed=2):
    """Mail of true rings: every ring goes through its four neighbours; rows lean to and fro. at_(a, t): the skin they hang in; pick(k, i, n): which metal."""
    g = random.Random(seed); nr, ns = 14, 6; R0, r0 = pitch * .60, pitch * .125; VF = [([], []) for _ in mats]; cs = [(math.cos(2 * math.pi * u / nr), math.sin(2 * math.pi * u / nr)) for u in range(nr)]; cw = [(math.cos(2 * math.pi * w / ns), math.sin(2 * math.pi * w / ns)) for w in range(ns)]; ln = sum((at_(a0 + (a1 - a0) * k / 60, .3) - at_(a0 + (a1 - a0) * (k + 1) / 60, .3)).length for k in range(60)); n = int(ln / pitch)
    for i in range(rows):
        t = (i + .5) / rows
        for k in range(n):
            a = a0 + (a1 - a0) * (k + (.5 if i % 2 else 0) + .25) / n; q = pick(k, i, n)
            if q is None or g.random() < .003: continue
            p = at_(a, t); du = (at_(a + .004, t) - p).normalized(); dv = (at_(a, t + .004) - p).normalized(); nn = du.cross(dv).normalized(); tilt = (.55 if i % 2 else -.55) + g.uniform(-.13, .13); e1 = du * math.cos(tilt) + nn * math.sin(tilt); e2 = (dv + nn * g.uniform(-.12, .12)).normalized(); ax = e1.cross(e2).normalized(); V, F = VF[q]; b = len(V)
            for c, s_ in cs:
                o = e1 * c + e2 * s_
                for cc, ss in cw: V.append(p + o * (R0 + r0 * cc) + ax * (r0 * ss * .8))
            F += [(b + u * ns + w, b + ((u + 1) % nr) * ns + w, b + ((u + 1) % nr) * ns + (w + 1) % ns, b + u * ns + (w + 1) % ns) for u in range(nr) for w in range(ns)]
    for (V, F), m in zip(VF, mats): F and mesh(V, F, m, j)


def plume(j, root, lean, m, seed, l=.125, n=4):
    """A few heron feathers in a tube: a bending shaft each, and fine barbs that hang from it, longest in the middle."""
    g = random.Random(seed)
    for f in range(n):
        q = g.uniform(-.25, .25) + (f - (n - 1) / 2) * .8; L = l * g.uniform(.85, 1.15); out = Vector((lean.x * math.cos(q) - lean.y * math.sin(q), lean.x * math.sin(q) + lean.y * math.cos(q), 0)); c = lambda t: root + Vector((0, 0, 1)) * L * (t - .22 * t ** 3) + out * L * (.05 * t + .42 * t ** 3); sd = out.cross(Vector((0, 0, 1))).normalized(); tube([tuple(c(t)) for t in np.linspace(0, 1, 12)], [.0011 * (1 - .85 * t) for t in np.linspace(0, 1, 12)], m, j, seg=5)
        for i in range(260):
            t = .10 + .90 * i / 260; e = 1 if i % 2 else -1; d = (c(min(1, t + .02)) - c(t - .02)).normalized(); b = L * .24 * math.sin(math.pi * min(1, .12 + t * .86)) ** .7 * g.uniform(.7, 1.1); s_ = (sd * e * g.uniform(.5, .9) + d * .75 + Vector((g.uniform(-.12, .12), g.uniform(-.12, .12), 0))).normalized(); p = c(t); tube([tuple(p + s_ * b * w + Vector((0, 0, -1)) * b * .55 * w * w) for w in (0, .35, .7, 1.)], [.00042, .00036, .00026, .00008], m, j, seg=3)


def helmet(at_, turn=-122., k=1.):
    """Helmet of a horseman of Rajasthan: a bowl of watered steel with a vine laid in gold, a four-sided spike, a nose guard that slides, two feather tubes, and a curtain of mail with brass rings set among the steel ones in lozenges, cut to points. It sits on a turned wooden block, so that the mail hangs."""
    import desk; j = joint(None, at_); j.rotation_euler = (0, 0, R(turn)); j.scale = (k,) * 3; gd = desk.metal('gilt_worn', '#d6a24a', '#5a4526', .24, 90.); r, z0 = .112, .185; g = random.Random(8); N, M = 480, 170
    q = Inlay(880, 300); q.poly([(0, 214), (880, 214), (880, 300), (0, 300)], 64); [q.line([(0, y), (880, y)], w) for y, w in ((294, 5), (213, 4), (220, 1.4), (286, 1.4))]; q.vine(253, 25, 55, 16, t=2.4)
    for i in range(8):
        x = (i + .5) * 110; q.leaf(x, 209, -math.pi / 2, 124, 84, 0, 255, False); q.leaf(x, 207, -math.pi / 2, 115, 73, 0, 64, False); q.line([(x, 205), (x, 150)], 2.); q.flower(x, 138, 17, 9); q.leaf(x, 121, -math.pi / 2, 20, 8); [q.leaf(x, 200 - o * 17, -math.pi / 2 + e * .95, 24 - o * 2, 9.5, -e * .6) for o in range(3) for e in (-1, 1)]
        X = x + 55; q.flower(X % 880, 150, 11, 8); q.leaf(X % 880, 136, -math.pi / 2, 20, 8); q.line([(X % 880, 163), (X % 880, 205)], 1.8); [q.leaf(X % 880, 190 - o * 14, -math.pi / 2 + e * .8, 15, 6, -e * .5) for o in range(2) for e in (-1, 1)]
    q.poly([(0, 0), (880, 0), (880, 78), (0, 78)], 64); q.line([(0, 80), (880, 80)], 4); [(q.leaf(i * 55 + 27.5, 77, -math.pi / 2, 74, 50, 0, 255, False), q.leaf(i * 55 + 27.5, 74, -math.pi / 2, 58, 33, 0, 64, False), q.leaf(i * 55 + 27.5, 72, -math.pi / 2, 42, 14)) for i in range(16)]; m = inlaid('helmet_steel', q.save('helmet'))
    a = np.linspace(0, 2 * math.pi, N + 1); t = np.linspace(0, 1, M)[:, None]; dents = [(g.uniform(0, 6.28), g.uniform(.1, .8), g.uniform(.07, .16), g.uniform(.0006, .0022)) for _ in range(14)]; prof = np.cos(t * math.pi / 2 * .985) ** .62; f = r * prof; f = f - sum(d * np.exp(-(((a - b + math.pi) % 6.2832 - math.pi) / s_) ** 2 - ((t - e) / s_ * 1.4) ** 2) for b, e, s_, d in dents); Z = z0 + r * 1.22 * np.sin(t * math.pi / 2) ** 1.02 + .010 * t ** 8; o = surface(f * np.cos(a) * 1.06, f * np.sin(a), Z + 0 * a, m); o.parent = j; place_in(o, np.broadcast_to(a / 2 / math.pi, f.shape), np.broadcast_to(t * .985 + .0, f.shape))
    for z, w, e in ((-.001, .0052, 1.015), (.0245, .0024, 1.004)): tube([(r * e * 1.06 * math.cos(b), r * e * math.sin(b), z0 + z) for b in np.linspace(0, 2 * math.pi, 121)[:-1]], w, gd, j, closed=True, seg=10)
    sp = z0 + r * 1.22 + .006; loft([(0, .030, .030), (.004, .033, .033), (.008, .030, .030), (.012, .016, .016), (.018, .013, .013), (.024, .019, .019), (.031, .020, .020), (.037, .012, .012), (.041, .0085, .0085)], gd, j, (0, 0, sp), seg=32)
    V = [(w * c, w * s_, sp + z) for z, w in ((.038, .0082), (.050, .0100), (.085, .0072), (.135, .0036), (.170, .0006)) for c, s_ in ((1, 0), (0, 1), (-1, 0), (0, -1))]; mesh(V, [(i * 4 + b, i * 4 + (b + 1) % 4, i * 4 + 4 + (b + 1) % 4, i * 4 + 4 + b) for i in range(4) for b in range(4)], desk.metal('steel_worn', '#aeb3b6', '#4a4038', .22, 60.), j, smooth=False)
    # nose guard: a flat bar in a bracket, a leaf-shaped plate at each end
    x = r * 1.06 + .010; bar = [(-.125, .0004), (-.121, .006), (-.112, .0135), (-.100, .0165), (-.088, .0135), (-.078, .0072), (-.070, .0050), (.055, .0050), (.062, .0072), (.072, .0135), (.084, .0160), (.098, .0125), (.110, .0050), (.117, .0004)]; Zb = np.interp(np.linspace(0, 1, 120), np.linspace(0, 1, 14), [b[0] for b in bar]); Wb = np.interp(Zb, [b[0] for b in bar], [b[1] for b in bar]); U = np.linspace(-1, 1, 13)
    q = Inlay(33, 242, 8); q.line([(16.5, 60), (16.5, 175)], 2.2); [q.flower(16.5, y, 9, 8) for y in (32, 218)]; [q.leaf(16.5, y, a_, 9, 4) for y, a_ in ((48, 1.57), (22, -1.57), (202, -1.57), (229, 1.57))]; xb = x + .004 - .30 * np.maximum(Zb - .02, 0) ** 1.35 * 1.2
    for e in (1, -1): o = surface((xb + e * .0012 + .0012 * e)[:, None] + e * .0022 * (1 - U ** 2) * (Wb[:, None] > .003), (U[::-e] if e < 0 else U)[None] * Wb[:, None], (z0 + Zb)[:, None] + 0 * U, inlaid('nose_steel', q.save('nose')) if not bpy.data.materials.get('nose_steel') else bpy.data.materials['nose_steel']); o.parent = j; place_in(o, .5 + (U * (1 if e > 0 else -1))[None] * Wb[:, None] / .033, np.broadcast_to(((Zb + .125) / .242)[:, None], (120, 13)))
    box(.012, .024, .016, (x + .001, 0, z0 + .017), gd, j); ball(.0052, gd, j, (x + .011, 0, z0 + .017)); rod((x + .010, 0, z0 + .017), (x + .022, 0, z0 + .017), .0022, gd, j); box(.0025, .013, .010, (x + .024, 0, z0 + .017), gd, j)
    pl, n, b = desk.principled('heron')
    if n: b.inputs['Base Color'].default_value = lin4('#e6ddcb'); b.inputs['Roughness'].default_value = .55; b.inputs['Sheen Weight'].default_value = .4
    for e in (.60, -.60):
        c, s_ = math.cos(e) * r * 1.06, math.sin(e) * r; d = Vector((c, s_, 0)).normalized(); V = lambda h, o_: tuple(Vector((c, s_, z0 + h)) + d * o_); loft([(0, .0060, .0060), (.006, .0075, .0075), (.012, .0058, .0058), (.040, .0052, .0052), (.046, .0070, .0070), (.052, .0056, .0056), (.082, .0074, .0074), (.088, .0092, .0092), (.090, .0080, .0080), (.080, .0060, .0060)], gd, j, V(.010, .0085), seg=20); [box(.010, .010, .004, V(h, .003), gd, j) for h in (.022, .052)]; plume(j, Vector(V(.094, .0085)), (d * .25 + Vector((-1., 0, 0))).normalized(), pl, 7 + int(e * 10))
    lin_, n, b = desk.principled('quilt')
    if n: p = n.node('TexCoord', 3); n.put(b.inputs['Base Color'], n.mix(n.noise(p, 40., 5), '#6b1613', '#a33424')); b.inputs['Roughness'].default_value = .95
    tube([(r * 1.02 * math.cos(b), r * .96 * math.sin(b), z0 - .006 + .001 * math.sin(b * 40)) for b in np.linspace(0, 2 * math.pi, 241)[:-1]], .0062, lin_, j, closed=True, seg=8)
    def skin(b, t_): fo = math.sin(b * 7 + .6) * .6 + math.sin(b * 11 + 2) * .4; q_ = r * (1.02 + .10 * t_ + .16 * t_ ** 3) + .0085 * fo * t_ ** .8; z = z0 - .004 - .178 * t_; lo = .0045; z = lo + math.log1p(math.exp((z - lo) / .004)) * .004; return Vector((q_ * 1.06 * math.cos(b), q_ * math.sin(b), z))
    def pick(k_, i, n_):
        p_, half = 18, 9; w = abs(((k_ + (.5 if i % 2 else 0)) % p_) - half); deep = 40 + (half - w) * 1.0
        if i > deep: return None
        u = abs((i % 18) - 9) / 9 + w / half; return 1 if .80 < u < 1.02 or u < .16 or i > deep - 2 or i < 2 else 0
    rings(j, skin, .40, 2 * math.pi - .40, 50, .0060, [desk.metal('mail_steel', '#8b8f92', '#2c231d', .34, 220.), desk.metal('mail_brass', '#c08d3e', '#4a3216', .32, 220.)], pick)
    a_ = np.linspace(0, 2 * math.pi, 361); zz = np.linspace(0, 1, 60)[:, None]; pu = np.abs(np.sin(a_ * 13)) ** .55 * np.abs(np.sin(zz * math.pi * 5)) ** .4; q_ = (.086 + .012 * zz + .0045 * pu); o = surface(q_ * 1.05 * np.cos(a_), q_ * np.sin(a_), z0 - .075 + .080 * zz + 0 * a_, lin_); o.parent = j
    wd = desk.principled('block'); m_, n, b = wd
    if n: p = n.node('TexCoord', 3); w_ = n.noise(n.vec('MULTIPLY', p, (1., 1., .12)), 60., 5, .6, .6); n.put(b.inputs['Base Color'], n.mix(w_, '#2b170c', '#5b361d')); b.inputs['Roughness'].default_value = .42
    loft([(0, .080, .080), (.008, .084, .084), (.018, .078, .078), (.026, .050, .050), (.05, .044, .044), (.15, .052, .052), (.19, .085, .085), (.24, .080, .080)], m_, j, seg=48); return j


# ------------------------------------------------------------------ the sword
def skin(j, P, m, u=None, v=None, closed=True):
    """A surface through sections P (n x k x 3), with places for the inlay."""
    P = np.asarray(P, float); n, k = P.shape[:2]
    if closed: P = np.concatenate([P, P[:, :1]], 1); k += 1
    o = surface(P[..., 0], P[..., 1], P[..., 2], m); o.parent = j; return place_in(o, np.broadcast_to(np.linspace(0, 1, k) if u is None else u, (n, k)), np.broadcast_to(np.linspace(0, 1, n)[:, None] if v is None else v, (n, k)))


def talwar(hilt, tip, lean=58.):
    """Curved sword with a disc pommel. hilt, tip: where the cross and the point are; lean: how far the flat of the blade stands up towards us. The edge is below. Blade of watered steel with two grooves; hilt of blued iron with a vine of gold; a madder silk tassel."""
    import desk; from mathutils import Matrix; L = .76; SAG = .23; gd = desk.metal('gilt_worn', '#d6a24a', '#5a4526', .24, 90.); a, b = Vector(hilt), Vector(tip); ch = math.atan2(SAG, L); X = (b - a).normalized(); side_ = Vector((0, 0, 1)); Z = X.cross(side_).normalized() * -1; Y = Z.cross(X); k = (b - a).length / math.hypot(L, SAG)
    if Z.y > 0: Z = -Z
    M = Matrix((X, X.cross(Z) * (1 if X.cross(Z).z > 0 else -1), Z)).transposed(); e = 1 if M.determinant() > 0 else -1; M = Matrix.Rotation(R(-(90 - lean)) * (1 if X.x > 0 else 1), 3, Vector((X.x, X.y, 0)).normalized() * (1 if X.x < 0 else -1)) @ M @ Matrix.Rotation(-ch, 3, 'Z'); j = joint(None, a); j.matrix_world = Matrix.Translation(a) @ (M * k).to_4x4()
    # blade: sections across, from back (+y) to edge (-y) on both faces
    N = 420; T = np.linspace(0, 1, N); cx = L * T; cy = SAG * T ** 2; tx, ty = np.full(N, L), 2 * SAG * T; q = np.hypot(tx, ty); nx, ny = -ty / q, tx / q; w = .0172 * (1 - .10 * T) + .0028 * np.exp(-((T - .74) / .11) ** 2); tipp = np.clip((T - .90) / .10, 0, 1); hi = w * (1 - tipp ** 1.6) + .0002; lo = -w * np.sqrt(np.clip(1 - tipp ** 2.4, 0, 1)) - .0002; g = random.Random(4)
    sh = [(1., .00), (.97, .0030), (.90, .0036), (.80, .0036), (.74, .0021), (.60, .0019), (.52, .0033), (.44, .0033), (.38, .0021), (.26, .0021), (.18, .0033), (.02, .0034), (-.45, .0025), (-.80, .0014), (-.97, .0004), (-1., .0)]; fu = np.clip(np.minimum((T - .05) / .02, (.80 - T) / .05), 0, 1); wedge = np.interp
    row = []
    for f_, th in sh + [(f_, -th) for f_, th in sh[::-1][1:-1]]:
        flat = np.interp(f_, [-1., -.97, .02, .90, 1.], [0, .0004, .0034, .0036, 0]); th = np.sign(th) * (flat + (abs(th) - flat) * fu); y = np.where(f_ >= 0, f_ * hi, -f_ * lo); y = y + (0 if f_ > -.95 else np.array([.0009 * max(0, math.sin(i * .83) * math.sin(i * .137) - .72) * 3 for i in range(N)])); row.append(np.stack([cx + nx * y, cy + ny * y, th * (1 - .45 * T) * (1 - tipp ** 3)], -1))
    P = np.stack(row, 1); K = P.shape[1]; q = Inlay(1000, 60, 4); lf = lambda x, y, *r: q.leaf(x, y, *r)
    q.poly([(8, 6), (150, 6), (176, 30), (150, 54), (8, 54)], 64); q.line([(8, 6), (150, 6), (176, 30), (150, 54), (8, 54), (8, 6)], 3); q.flower(48, 30, 17, 9); q.flower(104, 30, 13, 8); [q.leaf(x, 30, a_, l, 8, b_) for x, a_, l, b_ in ((66, .5, 24, -.6), (66, -.5, 24, .6), (30, 2.6, 20, .6), (30, -2.6, 20, -.6), (120, .3, 24, -.4), (120, -.3, 24, .4), (90, 2.4, 14, .4), (90, -2.4, 14, -.4))]; q.leaf(180, 30, 0, 46, 13); q.flower(236, 30, 7, 7); q.leaf(246, 30, 0, 26, 8)
    v_ = np.array([(1 - f_) / 2 for f_, _ in sh] + [(1 - f_) / 2 for f_, _ in sh[::-1][1:-1]]); u_ = np.broadcast_to(T[:, None], (N, K + 1)); o = skin(j, P, inlaid('watered', q.save('blade'), '#c9cdce', '#5a4c3e', scale=95., rough_=.15, wear=.62), u_, np.broadcast_to(np.concatenate([v_, v_[:1]]), (N, K + 1))); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = R(20)
    # hilt: grip that swells, tongues over the blade, cross with buds, disc, dome, bow
    q = Inlay(300, 330, 4); q.poly([(0, 0), (300, 0), (300, 330), (0, 330)], 64); [q.line([(0, y), (300, y)], 3) for y in (6, 40, 290, 324)]; q.vine(23, 11, 25, 12, t=1.6); q.vine(307, 11, 25, 12, t=1.6)
    for i in range(6):
        for h in range(5): x = i * 50 + 25 * (h % 2) + 12; y = 68 + h * 49; q.flower(x % 300, y, 13, 7, h); [q.leaf((x + 25 * c) % 300, y + 24 * c, a_, 15, 5.5) for c, a_ in ((.62, .8), (-.62, 3.94))]; [q.leaf((x - 25 * c) % 300, y + 24 * c, a_, 15, 5.5) for c, a_ in ((.62, 2.35), (-.62, 5.5))]
    ir = inlaid('hilt_iron', q.save('hilt'), '#8d9194', '#241a14', scale=80., wear=.66); A = np.linspace(0, 2 * math.pi, 61)[:-1]; S_ = [(-.128, .0095, .0085), (-.118, .0100, .0088), (-.104, .0118, .0098), (-.084, .0160, .0118), (-.066, .0186, .0130), (-.050, .0180, .0128), (-.034, .0142, .0112), (-.020, .0116, .0102), (-.006, .0120, .0104), (.004, .0126, .0108)]; X_ = np.linspace(-.128, .004, 90); from scipy.interpolate import PchipInterpolator as Pc; ry, rz = (Pc([q_[0] for q_ in S_], [q_[i] for q_ in S_])(X_) for i in (1, 2))
    skin(j, [[(x, y * math.cos(b_), z * math.sin(b_)) for b_ in A] for x, y, z in zip(X_, ry, rz)], ir)
    for e in (1, -1):                                              # tongue: a pointed leaf on each face of the blade; and the arms of the cross
        U = np.linspace(-1, 1, 15); t = np.linspace(0, 1, 40); wt = .0118 * np.interp(t, [0, .25, .55, .8, .93, 1], [.9, .72, .95, .72, .35, .02]); V = np.stack([(.000 + .062 * t)[:, None] + 0 * U, (U * (e))[None] * wt[:, None], e * (.0040 + .0052 * (1 - .75 * t)[:, None] * np.sqrt(np.clip(1.02 - U ** 2, 0, 1)))], -1); skin(j, V, ir, np.broadcast_to(.5 + U * .10, (40, 15)), np.broadcast_to((.15 + t * .5)[:, None], (40, 15)), closed=False)
        loft([(0, .0112, .0100), (.010, .0082, .0075), (.026, .0062, .0060), (.036, .0068, .0066), (.041, .0100, .0098), (.047, .0118, .0114), (.053, .0098, .0096), (.057, .0050, .0050), (.060, .0036, .0036), (.063, .0008, .0008)], gd, j, (-.001, e * .002, 0), (-90 * e, 0, 0), seg=28)
    D = [(.0, .010), (.001, .020), (.0025, .0345), (.0042, .0368), (.0060, .0365), (.0072, .0340), (.0066, .0320), (.0056, .0300), (.0072, .0200), (.0110, .0150), (.0170, .0120), (.0215, .0070), (.0235, .0042), (.0270, .0056), (.0300, .0048), (.0330, .0008)]; hh = np.interp(np.linspace(0, 15, 120), range(16), [d[0] for d in D]); rr = np.interp(np.linspace(0, 15, 120), range(16), [d[1] for d in D]); rr = __import__('scipy.ndimage', fromlist=['x']).gaussian_filter1d(rr, 1.2); A2 = np.linspace(0, 2 * math.pi, 97)[:-1]
    q = Inlay(400, 200, 4); q.poly([(0, 0), (400, 0), (400, 200), (0, 200)], 64); [q.line([(0, y), (400, y)], w_) for y, w_ in ((30, 5), (72, 5), (84, 2), (128, 3))]; [q.leaf(i * 25 + 12, 122, -math.pi / 2, 34, 18) for i in range(16)]; [q.leaf(i * 25 + 12, 36, math.pi / 2, 32, 15) for i in range(16)]; [q.leaf(i * 40 + 20, 170, -math.pi / 2, 38, 24) for i in range(10)]
    jp = joint(j, (-.127, 0, 0)); jp.rotation_euler = (0, R(-14), R(14)); skin(jp, [[(-h, r_ * math.cos(b_), r_ * math.sin(b_)) for b_ in A2] for h, r_ in zip(hh, rr)], inlaid('pommel_iron', q.save('pommel'), '#8d9194', '#241a14', scale=80., wear=.66))
    B = np.array([(.002, -.052, 0), (-.012, -.0585, 0), (-.040, -.0560, 0), (-.070, -.0500, 0), (-.095, -.0440, 0), (-.112, -.0425, 0), (-.122, -.0475, 0), (-.127, -.0560, 0)]); from core import spline as spl; B = np.array(spl([tuple(q_) for q_ in B], 14))[:, :3]; Tn = np.gradient(B, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; wb = np.interp(np.linspace(0, 1, len(B)), [0, .12, .5, .85, 1], [.0050, .0066, .0052, .0058, .0030]); skin(j, [[(b_[0] - t_[1] * .0022 * math.cos(c), b_[1] + t_[0] * .0022 * math.cos(c), w_ * math.sin(c)) for c in np.linspace(0, 2 * math.pi, 25)[:-1]] for b_, t_, w_ in zip(B, Tn, wb)], ir); ball(.0062, gd, j, tuple(B[-1]), (1, 1.2, 1), seg=16)
    # tassel of silk from the ring in the dome
    si, n, b = desk.principled('silk')
    if n: b.inputs['Base Color'].default_value = lin4('#8e1d1a'); b.inputs['Roughness'].default_value = .38; b.inputs['Sheen Weight'].default_value = .5; b.inputs['Anisotropic'].default_value = .5
    bpy.context.view_layer.update(); top = j.matrix_world @ Vector((-.1625, -.010, 0)); r_ = [top + Vector((.006 * math.sin(c), 0, .006 * math.cos(c))) for c in np.linspace(0, 6.283, 17)[:-1]]; tube(r_, .0012, gd, closed=True, seg=6); f = lambda t: Vector((top.x - .022 * t + .010 * math.sin(t * 4), top.y - .045 * t, max(.008, top.z - .006 - (top.z + .02) * t ** .8 * 1.05)))
    for e in (0, 1, 2): tube([tuple(f(t) + Vector((.0012 * math.cos(t * 60 + e * 2.09), .0012 * math.sin(t * 60 + e * 2.09), 0))) for t in np.linspace(0, 1, 60)], .0013, si, seg=6)
    p0 = f(1.); d = Vector((-.92, -.30, 0)).normalized(); s_ = Vector((-d.y, d.x, 0)); loft([(0, .003, .003), (.004, .0075, .0075), (.012, .0085, .0085), (.016, .0065, .0065), (.018, .0082, .0082), (.024, .0080, .0080)], gd, None, tuple(p0), (0, 90, math.degrees(math.atan2(d.y, d.x))), seg=24); g = random.Random(9)
    for i in range(420): c, r0 = g.uniform(0, 6.283), math.sqrt(g.random()) * .0072; l = g.uniform(.060, .072); q0 = p0 + d * .022 + s_ * r0 * math.cos(c) + Vector((0, 0, r0 * math.sin(c))); sp = r0 * math.cos(c) * g.uniform(1.4, 3.); tube([tuple(Vector((*(q0 + d * l * t + s_ * (sp * t + .0016 * math.sin(t * 9 + i))).xy, max(.0010 + .0016 * g.random(), q0.z + .004 * math.sin(math.pi * t) - (q0.z - .001) * t ** 1.3)))) for t in (0, .25, .5, .75, 1.)], .00042, si, seg=4)
    return j


# ------------------------------------------------------------------ the shield
def dhal(at_, r=.235, back=-6., turn=9.):
    """Round shield of hardened hide under many coats of dark lacquer, painted in gold: two bands of vine, a ring of petals, a sprig between the four bosses. Cuts, dents, a rim rubbed down to the hide."""
    import desk; from mathutils import Matrix; j = joint(None, at_); j.rotation_euler = (R(90 + back), 0, R(turn)); gd = desk.metal('gilt_worn', '#d6a24a', '#5a4526', .24, 90.); g = random.Random(12)
    dome = lambda e: .058 * (1 - e ** 2.1) * (1 - .12 * np.exp(-(e / .2) ** 2)) + .016 * np.clip((e - .90) / .10, 0, 1) ** 1.6
    q = Inlay(1000, 1000, 4); C = 500.; ring_ = lambda e, w, v=255: (setattr(q, 'f', lambda x, y: (x, y)), q.line([(C + e * C * math.cos(b), C + e * C * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 361)], w, v))
    def bent(e, n): c = 2 * math.pi * e * C; q.f = lambda x, y: (C + (e * C - y) * math.cos(x / c * 2 * math.pi), C + (e * C - y) * math.sin(x / c * 2 * math.pi)); return c / n
    for e, w in ((.965, 5), (.945, 2), (.765, 2), (.748, 6), (.30, 5), (.285, 1.6)): ring_(e, w)
    st = bent(.855, 26); q.vine(0, 27, st, 26, t=3.); st = bent(.722, 60); [q.leaf((i + .5) * st, 8, math.pi / 2, 44, 24) for i in range(60)]; st = bent(.722, 120); [q.dot(i * st, 58, 3.4) for i in range(0, 120, 2)]
    st = bent(.245, 1); q.f = lambda x, y: (x, y); q.flower(C, C, 128, 12); q.flower(C, C, 66, 10, .3)
    for i in range(8):                                                 # sprigs of a flowering plant, eight, so that nothing looks like a cross
        a = (i + .5) * math.pi / 4; m = lambda x, y, a=a: (C + (x * math.cos(a) - y * math.sin(a)), C + (x * math.sin(a) + y * math.cos(a))); q.f = m
        q.line([(158 + t * 120, 5 * math.sin(t * 5)) for t in np.linspace(0, 1, 12)], 3.4); q.flower(298, 0, 25, 9); q.leaf(320, 0, 0, 24, 9)
        for e in (-1, 1):
            for o, (l, w) in enumerate(((40, 13), (44, 14), (38, 12))): q.leaf(172 + o * 30, 0, e * (.95 - o * .12), l, w, -e * .6)
            q.line([(236 + t * 52, e * (34 * t + 22 * t * t)) for t in np.linspace(0, 1, 9)], 2.2); q.flower(292, e * 58, 13, 7)
    q.f = lambda x, y: (x, y); n = 720; e = np.concatenate([np.linspace(.002, .93, 210), np.linspace(.932, 1., 34)])[:, None]; b = np.linspace(0, 2 * math.pi, n + 1); X, Y = e * np.cos(b), e * np.sin(b); Zz = dome(e) + 0 * b; from pavilion import noisy
    Zz = Zz + .0022 * noisy(X * 3 + 9, Y * 3 + 9, 1.2, 5, 3) + .00016 * noisy(X * 26 + 90, Y * 26 + 90, 1., 6, 2)
    for _ in range(26):                                                # cuts and knocks
        c, d_, a, l, w = *(g.uniform(-.75, .75) for _ in range(2)), g.uniform(0, 3.14), g.uniform(.03, .16), g.uniform(.0025, .006); u, v = (X - c) * math.cos(a) + (Y - d_) * math.sin(a), -(X - c) * math.sin(a) + (Y - d_) * math.cos(a); Zz = Zz - g.uniform(.0006, .0016) * np.exp(-(v / w) ** 2) * np.clip(1 - (u / l) ** 2, 0, 1)
    for _ in range(12): c, d_, w = g.uniform(-.8, .8), g.uniform(-.8, .8), g.uniform(.02, .06); Zz = Zz - g.uniform(.0006, .0020) * np.exp(-((X - c) ** 2 + (Y - d_) ** 2) / w ** 2)
    m = inlaid('lacquer', q.save('dhal'), '#5a4030', '#3a2417', '#cf9a3e', 26., .20, .60, ground='#150b08'); bs = next(q_ for q_ in m.node_tree.nodes if q_.type == 'BSDF_PRINCIPLED'); bs.inputs['Coat Weight'].default_value = .35; bs.inputs['Coat Roughness'].default_value = .16
    o = surface(X * r, Y * r, Zz * r / .235, m); o.parent = j; place_in(o, X / 2 + .5, .5 - Y / 2); hide, k, bb = desk.principled('hide')
    if k: p = k.node('TexCoord', 3); f = k.noise(p, 34., 6, .7); k.put(bb.inputs['Base Color'], k.mix(f, '#24140c', '#6a452a')); bb.inputs['Roughness'].default_value = .6; desk.bump(k, bb, f, .0008)
    z1 = float(dome(np.array(1.))) * r / .235; tube([(r * (1.004 + .0015 * math.sin(c * 5)) * math.cos(c), r * (1.004 + .0015 * math.sin(c * 5)) * math.sin(c), z1 - .001) for c in np.linspace(0, 2 * math.pi, 241)[:-1]], .0042, hide, j, closed=True, seg=10)
    for i in range(150): c, w = 2 * math.pi * i / 150, .008; tube([(r * (1.012 - .034 * t) * math.cos(c + w * t), r * (1.012 - .034 * t) * math.sin(c + w * t), z1 + .0052 * math.sin(math.pi * (t * .75 + .12)) - .0035 * t * 0) for t in (0, .25, .5, .75, 1.)], .0009, hide, j, seg=5)      # the thong it is sewn with
    for i in range(4):                                                 # bosses
        c = math.pi / 4 + i * math.pi / 2; e0 = .42; h = .001; sl = float(dome(np.array(e0 + h)) - dome(np.array(e0 - h))) / (2 * h * .235); nr = Vector((-sl * math.cos(c), -sl * math.sin(c), 1.)).normalized(); jb = joint(j, (r * e0 * math.cos(c), r * e0 * math.sin(c), float(dome(np.array(e0))) * r / .235 + .0006)); jb.rotation_euler = nr.to_track_quat('Z', 'Y').to_euler()
        P = []
        for r_, z, sc in ((.0001, .0195, 0), (.0035, .0190, 0), (.0050, .0160, 0), (.0048, .0145, 0), (.0100, .0138, 0), (.0150, .0112, 0), (.0178, .0072, 0), (.0186, .0050, 0), (.0190, .0046, 0), (.0200, .0052, .2), (.0240, .0048, .7), (.0285, .0022, 1.), (.0290, .0004, 1.)): P.append([(r_ * (1 - .16 * sc * (1 - abs(math.sin(8 * b_)) ** .7)) * math.cos(b_), r_ * (1 - .16 * sc * (1 - abs(math.sin(8 * b_)) ** .7)) * math.sin(b_), z - .0012 * sc * (1 - abs(math.sin(8 * b_)) ** .5)) for b_ in np.linspace(0, 2 * math.pi, 193)[:-1]])
        skin(jb, P, gd)
    return j


# ------------------------------------------------------------------ the page itself, and the cover it lies on
def spots(h, w, scale, seed, oct=5):
    """Smooth noise 0..1 on a picture, scale in its points."""
    from scipy.ndimage import zoom, gaussian_filter; g = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.; tot = 0.
    for o in range(oct):
        q = max(1.2, scale / 2 ** o); a = g.random((int(h / q) + 4, int(w / q) + 4)).astype(np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32) / q; from scipy.ndimage import map_coordinates as mc; out += amp * mc(a, [y + 1, x + 1], order=1, mode='reflect'); tot += amp; amp *= .55
    return np.clip((gaussian_filter(out, 1.) / tot - .5) * 1.9 + .5, 0, 1)


def paper_picture(w, h, k):
    """Colour, gold and height of a sheet of old handmade paper w x h (1000 units wide), k points to the unit: fibres, folded in three, a tide mark, browned toward the rim; the painted border of an album page: red and gold lines, a band of indigo with a vine of gold and red flowers."""
    from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter as blur; W_, H_ = int(w * k), int(h * k); y, x = np.mgrid[0:H_, 0:W_].astype(np.float32) / k; g = random.Random(31); L = lambda c: np.array(lin(c), np.float32); sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1)); e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    big, mid, fine = spots(H_, W_, 260 * k, 1), spots(H_, W_, 60 * k, 2), spots(H_, W_, 9 * k, 3); C = np.ones((H_, W_, 3), np.float32) * L('#f7ecd2'); mix = lambda C, c, a: C * (1 - a[..., None]) + L(c) * a[..., None] if isinstance(c, str) else C * (1 - a[..., None]) + c * a[..., None]
    C = mix(C, '#e2d0a4', .55 * sm(.35, .85, big)); C = mix(C, '#fbf5e4', .35 * sm(.55, .9, mid)); rim = sm(105, 0, e + 70 * (mid - .5) + 30 * (big - .5)); C = mix(C, '#c08f4e', .74 * rim ** 1.35); C = mix(C, '#6f4a26', .60 * sm(16, 0, e + 16 * (fine - .5) + 12 * (mid - .5)) ** 1.6)
    # fibres: thousands of fine hairs, pale and brown
    f1, f2 = Image.new('L', (W_, H_), 0), Image.new('L', (W_, H_), 0); d1, d2 = ImageDraw.Draw(f1), ImageDraw.Draw(f2)
    for i in range(15000):
        a, l, b = g.uniform(0, 6.283), g.uniform(5, 26) * k, g.uniform(-1.3, 1.3); px, py = g.uniform(0, W_), g.uniform(0, H_); P = [(px, py)]
        for t in range(7): a += b / 7; px += l / 7 * math.cos(a); py += l / 7 * math.sin(a); P.append((px, py))
        (d1 if i % 3 else d2).line(P, fill=g.randrange(60, 230), width=1 if g.random() < .8 else 2)
    f1, f2 = (blur(np.asarray(f, np.float32) / 255, .6) for f in (f1, f2)); C = mix(C, '#fffaf0', .42 * f1); C = mix(C, '#9b7a48', .30 * f2); h_ = .35 * f1 + .3 * f2 + .5 * (fine - .5)
    for _ in range(110): cx, cy, q = g.uniform(0, w), g.uniform(0, h), g.uniform(.8, 3.6); x0, x1, y0, y1 = (int(max(0, v)) for v in ((cx - 4 * q) * k, (cx + 4 * q) * k, (cy - 4 * q) * k, (cy + 4 * q) * k)); u = np.exp(-(((x[y0:y1, x0:x1] - cx) ** 2 + (y[y0:y1, x0:x1] - cy) ** 2) / q ** 2)) * g.uniform(.08, .34); C[y0:y1, x0:x1] = mix(C[y0:y1, x0:x1], '#8a5a2a', u)      # age spots
    for cx, cy, q, a in ((965, 40, 150, .30), (60, h - 10, 120, .26)): d = np.hypot(x - cx, y - cy) + 34 * (mid - .5) + 12 * (fine - .5); C = mix(C, '#b0824a', a * (np.exp(-((d - q) / 2.6) ** 2) + .32 * sm(q + 2, q - 60, d)))      # tide marks
    for d in (x - w * .345 + 4 * (big - .5), x - w * .672 + 4 * (big - .5)): C = mix(C, '#a07a48', .20 * np.exp(-np.abs(d - .8) / 1.5) * (.4 + mid)); C = mix(C, '#fffaf0', .35 * np.exp(-np.abs(d + 1.4) / 1.3)); h_ += 2.2 * np.exp(-np.abs(d) / 1.8)      # folds
    # the painted border
    A, B = 16., 32.; gold, red, blue, rose = (Inlay(w, h, k) for _ in range(4)); fr = lambda q, o, t: q.line([(o, o), (w - o, o), (w - o, h - o), (o, h - o), (o, o)], t)
    fr(blue, (A + B) / 2, B - A - 3); fr(gold, A, 2.4); fr(gold, B, 2.4); fr(red, A - 4., 1.5); fr(red, B + 4., 2.0); fr(blue, B + 7.4, .8); fr(gold, B + 6., .6)
    def run(n, L_, to):
        st = L_ / n; ps = [Inlay.vine]
        for q in (gold, rose): q.f = to
        f = lambda t: 3.7 * math.sin(math.pi * t / st); gold.line([(t, f(t)) for t in np.linspace(0, L_, n * 18)], 1.05)
        for i in range(n):
            t = (i + .5) * st; e_ = 1 if i % 2 == 0 else -1; rose.flower(t, -e_ * 1.2, 4.6, 6, i); gold.dot(t, -e_ * 1.2, 1.3)
            for u, a, l in ((-.36, -.9, 7.), (.30, -2.2, 7.), (-.17, 1.0, 5.5), (.17, 2.2, 5.5)): gold.leaf(t + u * st, f(t + u * st), e_ * a, l * .82, 2.3, .3, vein=False)
        for q in (gold, rose): q.f = lambda X, Y: (X, Y)
    m = (A + B) / 2; nx, ny = 44, 30; run(nx, w - 2 * B - 6, lambda t, v: (B + 3 + t, m + v)); run(nx, w - 2 * B - 6, lambda t, v: (B + 3 + t, h - m - v)); run(ny, h - 2 * B - 6, lambda t, v: (m + v, B + 3 + t)); run(ny, h - 2 * B - 6, lambda t, v: (w - m - v, B + 3 + t))
    for cx in (m, w - m):
        for cy in (m, h - m): red.poly([(cx - 7, cy - 7), (cx + 7, cy - 7), (cx + 7, cy + 7), (cx - 7, cy + 7)]); blue.poly([(cx - 8, cy - 8), (cx + 8, cy - 8), (cx + 8, cy + 8), (cx - 8, cy + 8)], 0); gold.flower(cx, cy, 6.6, 8); gold.line([(cx - 7.6, cy - 7.6), (cx + 7.6, cy - 7.6), (cx + 7.6, cy + 7.6), (cx - 7.6, cy + 7.6), (cx - 7.6, cy - 7.6)], 1.1)
    for _ in range(900):                                              # flecks of gold leaf in the margin outside
        t = g.random(); o = abs(g.gauss(0, 9)) + 2; X, Y = (g.uniform(0, w), o if t < .25 else h - o) if t < .5 else (o if t < .75 else w - o, g.uniform(0, h)); a = g.uniform(0, 3); q_ = g.uniform(.4, 1.5); gold.poly([(X + q_ * math.cos(a + c), Y + q_ * math.sin(a + c) * g.uniform(.5, 1)) for c in (0, 1.6, 3.1, 4.7)], 200)
    ar = lambda q: np.asarray(q.im.resize((W_, H_)), np.float32) / 255; rub = spots(H_, W_, 2.6 * k, 17, 2); worn = lambda a, k_: a * (1 - k_ * .8 * sm(.56, .80, .62 * rub + .22 * fine + .16 * mid)); bl, rd, gl, ro = worn(ar(blue), .75), worn(ar(red), .7), worn(ar(gold), .8), worn(ar(rose), .6); C = mix(C, '#22335a', .90 * bl * (.82 + .3 * mid).clip(0, 1)); C = mix(C, '#9a2a1c', .9 * rd); C = mix(C, '#c0452e', .92 * ro); C = mix(C, '#c9962f', .92 * gl); h_ += .5 * gl + .15 * bl
    # torn, felted edge of the sheet
    out = e - 1.5 - 4.5 * sm(.45, .95, mid) * fine - 2.4 * spots(H_, W_, 3.2 * k, 9, 3) - 7 * sm(.80, .95, spots(H_, W_, 34 * k, 12, 3)); al = sm(-.4, .7, out); C = mix(C, '#fff6e2', .5 * sm(3.4, .4, out) * f1.clip(.3, 1)); return C, gl, h_, al


def as_image(name, a, data=False):
    """A numpy picture (rows from the top) as an image in Blender."""
    h, w = a.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :a.shape[2] if a.ndim > 2 else 3] = a if a.ndim > 2 else a[..., None]; i = bpy.data.images.new(name, w, h, float_buffer=True, alpha=True); i.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'; i.pixels.foreach_set(q[::-1].ravel()); i.update(); i.pack(); return i


def where_page(): a, t, b, c = BOX[0], BOX[1], BOX[2], BOX[3]; return at(a, SHEET)[0], at(b, SHEET)[0], up(c, SHEET), up(t, SHEET)


def paper():
    """The sheet: bowed and buckled a little, two folds, the lower right corner free and lifted."""
    import desk; from pavilion import noisy; x0, x1, z0, z1 = where_page(); w, h = x1 - x0, z1 - z0; k = float(os.environ.get('POINTS', 3.0)); C, gl, h_, al = paper_picture(1000, 1000 * h / w, k); m = bpy.data.materials.new('sheet'); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); A = n.node('Attribute', 1, dict(attribute_name='at'))
    tex = lambda im: (lambda i: (setattr(i, 'image', im), setattr(i, 'interpolation', 'Cubic'), n.L.new(A, i.inputs[0]), i.outputs[0])[-1])(n.N.new('ShaderNodeTexImage')); q = n.xyz(tex(as_image('more', np.stack([gl, np.clip(h_ * .25 + .3, 0, 1), al], -1), True))); n.put(b.inputs['Base Color'], tex(as_image('colour', C))); n.put(b.inputs['Metallic'], n.math('MULTIPLY', q[0], .85)); n.put(b.inputs['Roughness'], n.math('SUBTRACT', .86, n.math('MULTIPLY', q[0], .52))); b.inputs['Specular IOR Level'].default_value = .25; n.put(b.inputs['Alpha'], q[2]); desk.bump(n, b, q[1], .0016)
    U, V = np.meshgrid(np.linspace(0, 1, 460), np.linspace(0, 1, 320)); X, Y = U * w, V * h; out = .0035 + .0030 * noisy(X * 5 + 3, Y * 5 + 3, 1., 21, 3) + .0010 * noisy(X * 24 + 3, Y * 24 + 3, 1., 23, 2) + .0036 * np.exp(-np.abs(U - .345) * w / .022) - .0022 * np.exp(-np.abs(U - .672) * w / .022); out = np.maximum(out, .0015)
    d = np.clip(((X - w) * .80 + (h - 0 * Y) * 0 + (.0 - Y) * .60 + .105) / .105, 0, 1); lift = d; a = lift * 2.05; ro = .105 / 2.05; run = lift * .105; out = out + np.where(lift > 0, ro * (1 - np.cos(a)), 0); sh = np.where(lift > 0, run - ro * np.sin(a), 0); X, Y = X - sh * .80, Y + sh * .60      # the free corner rolls towards us
    for cx, cy, l in ((0, h, .010), (w, h, .012), (0, 0, .006)): out = out + l * np.clip(1 - np.hypot(X - cx, Y - cy) / .11, 0, 1) ** 2
    o = surface(x0 + X, SHEET - out, z0 + Y, m); place_in(o, U, V); return o


def cover():
    """The board under it: madder leather, a vine tooled in gold round the margin, corners of pierced brass with nails, three straps that hold the sheet."""
    import desk; x0, x1, z0, z1 = where_page(); a, b_, c, d = .046, .046, .040, .040; X0, X1, Z0, Z1 = x0 - a, x1 + b_, z0 - c, z1 + d; w, h = X1 - X0, Z1 - Z0; u = 1000 / w; q = Inlay(1000, h * u, 3.4); hh = h * u; fr = lambda o, t, v=255: q.line([(o, o), (1000 - o, o), (1000 - o, hh - o), (o, hh - o), (o, o)], t, v)
    fr(9, 2.6); fr(14, 1.2); fr(48, 1.2); fr(53, 2.6)
    def run(n, L_, to): q.f = to; q.vine(0, 11, L_ / n, n, t=1.7); q.f = lambda x, y: (x, y)
    m_ = 31; run(30, 1000 - 124, lambda t, v: (62 + t, m_ + v)); run(30, 1000 - 124, lambda t, v: (62 + t, hh - m_ - v)); run(20, hh - 124, lambda t, v: (m_ + v, 62 + t)); run(20, hh - 124, lambda t, v: (1000 - m_ - v, 62 + t))
    m = inlaid('madder', q.save('cover'), '#8a4a34', '#1c0805', '#c9973f', 46., .36, .50, ground='#43100c', relief=.0022); nn = Nodes(m.node_tree); bs = next(g for g in nn.N if g.type == 'BSDF_PRINCIPLED'); old = bs.inputs['Normal'].links[0].from_node; gr = nn.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=nn.node('TexCoord', 3), Scale=420.); e = nn.N.new('ShaderNodeBump'); e.inputs['Distance'].default_value = .0006; nn.put(e.inputs['Height'], gr); nn.L.new(e.outputs[0], old.inputs['Normal'])      # grain of the leather
    N, M = 420, 300; U, V = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, M)); ed = np.minimum(np.minimum(U, 1 - U) * w, np.minimum(V, 1 - V) * h); rr = .009; Yb = np.where(ed < rr, rr - np.sqrt(np.clip(rr ** 2 - (rr - ed) ** 2, 0, None)), 0); from pavilion import noisy; Yb = Yb + .0010 * noisy(U * 9, V * 6, 1., 41, 3); o = surface(X0 + U * w, SHEET + .003 + Yb, Z0 + V * h, m); place_in(o, U, V); box(w - .004, .016, h - .004, ((X0 + X1) / 2, SHEET + .021, (Z0 + Z1) / 2), desk.principled('under_cover')[0])
    # brass corners: a lobed plate with engraved leaves
    s_ = .088; n = 230; u_, v_ = np.meshgrid(np.linspace(0, s_, n), np.linspace(0, s_, n)); r_ = np.hypot(u_ - s_ * 1.02, v_ - s_ * 1.02); an = np.arctan2(s_ * 1.02 - v_, s_ * 1.02 - u_); cut = r_ - .054 - .0042 * np.abs(np.sin(an * 6)); e_ = np.minimum(np.minimum(cut, .0 + np.minimum(u_, v_) + .001), np.minimum(s_ - u_, s_ - v_) + 0); keep = e_ > 0; q = Inlay(100, 100, 6); q.leaf(8, 8, math.pi / 4, 36, 17); [q.leaf(14, 14, math.pi / 4 + e * .75, 34, 11, -e * .6) for e in (-1, 1)]; [q.flower(x, y, 7, 7) for x, y in ((54, 10), (10, 54))]; [q.leaf(x, y, a_, 24, 8) for x, y, a_ in ((62, 11, .1), (11, 62, 1.47), (46, 9, 3.0), (9, 46, 4.85))]; [q.dot(x, y, 2.) for x, y in ((90, 12), (12, 90))]
    mk = np.asarray(q.im.resize((n, n)), np.float32) / 255; from scipy.ndimage import gaussian_filter as blur; mk = blur(mk, .8); hi = .0030 * np.clip(e_ / .0028, 0, 1) ** .5 - .0019 * mk; br = desk.metal('brass_corner', '#a97e3a', '#23170b', .33, 95.)
    for cx, sx in ((X0, 1), (X1, -1)):
        for cz, sz in ((Z0, 1), (Z1, -1)):
            f = 1 if sx * sz > 0 else -1; o = surface((cx + sx * (u_ - .0012))[:, ::f], (SHEET + .0028 - hi + .004 * np.exp(-np.minimum(u_, v_) / .004))[:, ::f], (cz + sz * (v_ - .0012))[:, ::f], br, keep=keep[:, ::f])
            for a_, b2 in ((.0075, .0075), (.077, .011), (.011, .077)): ball(.0036, br, None, (cx + sx * a_, SHEET - .0006, cz + sz * b2), (1, .7, 1), seg=16)
    # straps over three corners of the sheet
    m2, n2, b2 = desk.principled('strap')
    if n2: p = n2.node('TexCoord', 3); f = n2.noise(p, 60., 6, .65); n2.put(b2.inputs['Base Color'], n2.mix(f, '#33100b', '#7a3524')); b2.inputs['Roughness'].default_value = .5; desk.bump(n2, b2, n2.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=p, Scale=520.), .0005)
    gd = desk.metal('gilt_worn', '#d6a24a', '#5a4526', .24, 90.)
    for cx, sx, cz, sz in ((x0, 1, z1, -1), (x1, -1, z1, -1), (x0, 1, z0, 1)):
        P, Q = Vector((cx + sx * .070, 0, cz - sz * .010)), Vector((cx - sx * .010, 0, cz + sz * .070)); d_ = (Q - P); nr = Vector((-d_.z, 0, d_.x)).normalized(); T = np.linspace(0, 1, 40); wd = .0068; prof = [(-1, .0), (-.92, .0014), (-.7, .0018), (0, .0019), (.7, .0018), (.92, .0014), (1, .0)]; G = np.array([[tuple(P + d_ * t + nr * wd * a_ + Vector((0, SHEET - .0095 - .0050 * math.sin(math.pi * t) - y_ + .010 * (abs(2 * t - 1)) ** 6, 0))) for a_, y_ in prof] for t in T]); f = 1 if (d_.cross(nr)).y < 0 else -1; surface(G[:, ::f, 0], G[:, ::f, 1], G[:, ::f, 2], m2)
        for a_ in (-.72, .72): tube([tuple(P + d_ * t + nr * wd * a_ + Vector((0, SHEET - .0116 - .0050 * math.sin(math.pi * t) + .010 * (abs(2 * t - 1)) ** 6, 0))) for t in T], .0005, gd, seg=6)
        for t in (.035, .965): e = P + d_ * t; ball(.0042, gd, None, (e.x, SHEET - .0065, e.z), (1, .7, 1), seg=16)


# ------------------------------------------------------------------ the lamp
def turned(prof, m, j, seg=128, fl=0, amp=0., where=None):
    """A form from the lathe: prof = (radius, height) from below to above, joined smoothly; fl flutes of depth amp where where(t) is near 1; places for the inlay go round and up."""
    from scipy.interpolate import PchipInterpolator as Pc; P = np.array(prof, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.linspace(0, d[-1], 40 * len(P) // 2); q, z = Pc(d, P[:, 0])(t), Pc(d, P[:, 1])(t); a = np.linspace(0, 2 * math.pi, seg + 1); w = np.array([where(x / d[-1]) if where else 1. for x in t])[:, None]; q = np.maximum(q, 1e-4)[:, None] * (1 - amp * w * (1 - np.abs(np.sin(a * fl / 2)) ** .6) if fl else 1 + 0 * a)
    o = surface(q * np.cos(a), q * np.sin(a), z[:, None] + 0 * a, m); o.parent = j; return place_in(o, a / 2 / math.pi + 0 * q, (t / d[-1])[:, None] + 0 * q)


FLAMES = []                                        # the flames and the breath of light round them (that stays in the page): object, its points at rest, foot, height, number
def flicker(s, n=36):
    """The flames alone: everything else is black and only covers them. Each sways and stretches in its own time; after n pictures all stand as at first."""
    q = s.render; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.; [setattr(o, 'hide_render', True) for o in s.objects if o.type == 'LIGHT']; black = bpy.data.materials.new('black'); black.use_nodes = True; t = black.node_tree; t.nodes.clear(); t.links.new(t.nodes.new('ShaderNodeEmission').outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); next(k for k in t.nodes if k.type == 'EMISSION').inputs[1].default_value = 0.; own = {o.name for o, *_ in FLAMES}; [setattr(o, 'hide_render', True) for o, *_ in FLAMES if o.name[:4] == 'glow']
    for o in s.objects:
        if o.type == 'MESH' and o.name not in own: o.data.materials.clear(); o.data.materials.append(black)
    l, t_, r_, b = FLAMEBOX; q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x, q.border_min_y, q.border_max_y = l, r_, 1 - b, 1 - t_; q.image_settings.file_format = 'PNG'
    for k in range(n):
        w = 2 * math.pi * k / n
        for o, P, foot, h, i in FLAMES:
            z = np.clip((P[:, 2] - foot[2]) / h, 0, 1); sway = .07 * math.sin(w + i * 2.1) + .035 * math.sin(3 * w + i) + .02 * math.sin(5 * w + 3 * i); tall = 1 + .07 * math.sin(2 * w + i * 1.3) + .045 * math.sin(5 * w + i * 2.7); V = P.copy()
            if o.name[:4] == 'glow': continue
            V[:, 2] = foot[2] + (P[:, 2] - foot[2]) * tall; V[:, 0] += h * z ** 1.8 * (sway + .035 * np.sin(5 * z - 4 * w + i)); V[:, :2] = foot[:2] + (V[:, :2] - foot[:2]) * [1, 1] * (1 - .10 * (tall - 1) / .1)
            o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update()
        q.filepath = os.path.join(OUT, 'flame-%02d.png' % k); bpy.ops.render.render(write_still=True); print('flame', k, flush=True)
FLAMEBOX = (.0, .235, .235, .475)
def flame_mat():
    """Light that is thin at its rim: blue at the wick, almost white in the body, amber above."""
    m = bpy.data.materials.new('flame'); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); h = n.xyz(n.node('TexCoord', 'Generated'))[2]; f = n.math('SUBTRACT', 1., n.node('LayerWeight', 'Facing', None, Blend=.5)); a = n.math('MULTIPLY', n.step(.02, .55, f), n.math('ADD', .25, n.math('MULTIPLY', n.step(.02, .26, h), .75))); c = n.ramp(h, [(0, '#4c62ff'), (.12, '#c98a5a'), (.30, '#ffd690'), (.62, '#ffc264'), (1, '#ff8a2c')]); mx = n.N.new('ShaderNodeMixShader'); n.put(mx.inputs[0], a); n.L.new(n.node('BsdfTransparent', 0), mx.inputs[1]); n.L.new(n.node('Emission', 0, None, Color=c, Strength=n.math('ADD', 1.5, n.math('MULTIPLY', n.step(.04, .34, h), 11.))), mx.inputs[2]); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(mx.outputs[0], o.inputs[0]); return m


def glow(at_, r, col, k):
    """The breath of light round a flame, which smoke and tired eyes see."""
    m = bpy.data.materials.new('glow'); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); d = n.vec('LENGTH', n.vec('SUBTRACT', n.node('TexCoord', 'Generated'), (.5, .5, .5))); e = n.math('POWER', n.math('MAXIMUM', n.math('SUBTRACT', 1., n.math('MULTIPLY', d, 2.)), 0.), 2.6); ad = n.N.new('ShaderNodeAddShader'); n.L.new(n.node('BsdfTransparent', 0), ad.inputs[0]); n.L.new(n.node('Emission', 0, None, Color=lin4(col), Strength=n.math('MULTIPLY', e, k)), ad.inputs[1]); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(ad.outputs[0], o.inputs[0])
    x, y, z = at_; o = mesh([(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r)], [(0, 1, 2, 3)], m); [setattr(o, 'visible_' + q, False) for q in ('shadow', 'diffuse', 'glossy')]; return o


def lamp(at_, top=.335):
    """Standing oil lamp of cast brass: a stepped foot with petals, a stem of knobs and fluted bulbs, a wide dish drawn out into five lips; oil, soot, green in the corners, drops that ran down."""
    import desk; j = joint(None, at_); j.rotation_euler = (0, 0, R(-20)); m, n, b = desk.principled('old_brass')
    if n:
        p = n.node('TexCoord', 3); hollow = n.step(.505, .43, n.node('NewGeometry', 'Pointiness')); f, g = n.noise(p, 16., 6, .65, .5), n.noise(p, 90., 5, .6); run = n.step(.55, .66, n.noise(n.vec('MULTIPLY', p, (1., 1., .10)), 95., 3)); d = n.math('MINIMUM', n.math('ADD', n.math('MULTIPLY', hollow, 1.), n.math('ADD', n.math('MULTIPLY', n.step(.38, .66, f), .70), n.math('MULTIPLY', run, .40))), 1.); sc = desk.scratches(n, p, 190., .9)
        c = n.mix(n.math('MULTIPLY', d, .92), '#c08f42', '#24160b'); green = n.math('MULTIPLY', n.math('MULTIPLY', hollow, n.step(.46, .62, g)), .75); c = n.mix(green, c, '#4f7a66'); c = n.mix(n.math('MULTIPLY', sc, .3), c, '#e8c070'); soot = n.step(top + .012, top + .050, n.math('ADD', n.xyz(p)[2], n.math('MULTIPLY', n.math('SUBTRACT', f, .5), .05))); c = n.mix(n.math('MULTIPLY', soot, .55), c, '#120c08')
        n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('SUBTRACT', 1., n.math('MAXIMUM', n.math('MULTIPLY', d, .35), green))); n.put(b.inputs['Roughness'], n.math('ADD', .22, n.math('ADD', n.math('MULTIPLY', d, .30), n.math('MULTIPLY', g, .14)))); desk.bump(n, b, n.math('ADD', n.math('MULTIPLY', g, .8), n.math('MULTIPLY', sc, -.6)), .0005)
    H_ = top; turned([(.0, .0), (.072, .0), (.076, .004), (.075, .010), (.066, .014), (.064, .019), (.068, .023), (.066, .028)], m, j); turned([(.064, .027), (.060, .036), (.044, .052), (.026, .062), (.019, .068)], m, j, fl=20, amp=.10)
    k = (H_ - .100) / .235; z = lambda v: .066 + (v - .066) * k
    turned([(r_, z(v)) for r_, v in ((.017, .062), (.024, .068), (.026, .073), (.022, .078), (.0125, .084), (.0115, .092), (.019, .097), (.0205, .101), (.017, .105), (.0105, .110))], m, j); turned([(r_, z(v)) for r_, v in ((.0105, .109), (.016, .118), (.0245, .134), (.0255, .146), (.018, .162), (.0105, .172))], m, j, fl=14, amp=.13)
    turned([(r_, z(v)) for r_, v in ((.0105, .171), (.0195, .176), (.0215, .180), (.0185, .184), (.0100, .189), (.0090, .200), (.0095, .214), (.0165, .218), (.0180, .222), (.0150, .226), (.0098, .231))], m, j); turned([(r_, z(v)) for r_, v in ((.0098, .230), (.0140, .240), (.0205, .254), (.0190, .268), (.0120, .280), (.0100, .286))], m, j, fl=12, amp=.13); turned([(r_, z(v)) for r_, v in ((.0100, .285), (.0200, .290), (.0225, .2945), (.0195, .299), (.0140, .303), (.0180, .309), (.0300, .316))], m, j)
    nu = 241; a = np.linspace(0, 2 * math.pi, nu); lip = np.abs(np.cos(2.5 * (a - .4))) ** 22; V = []                                    # the dish
    for zz, q, c in ((-.022, .010, 0), (-.021, .032, .0), (-.014, .056, .15), (-.004, .070, .6), (.0035, .0745, 1.), (.0055, .0745, 1.), (.0050, .0715, .96), (-.0010, .066, .7), (-.0090, .052, .2), (-.0140, .030, .0), (-.0150, .001, 0)): V.append([((q + .036 * c * l) * math.cos(b_), (q + .036 * c * l) * math.sin(b_), H_ + zz + .0050 * c * l) for b_, l in zip(a[:-1], lip)])
    V = np.array(V); from scipy.interpolate import PchipInterpolator as Pc; V = Pc(np.arange(11), V)(np.linspace(0, 10, 90)); skin(j, V, m); oil, n, b = desk.principled('oil')
    if n: b.inputs['Base Color'].default_value = lin4('#7a5314'); b.inputs['Roughness'].default_value = .03; b.inputs['Transmission Weight'].default_value = .5; b.inputs['Coat Weight'].default_value = 1.
    q = [(.061 + .024 * l) for l in lip[:-1]]; mesh([(0, 0, H_ - .0035)] + [(r_ * math.cos(b_), r_ * math.sin(b_), H_ - .0035) for r_, b_ in zip(q, a)], [(0, i + 1, (i + 1) % (nu - 1) + 1) for i in range(nu - 1)], oil, j); w_, n, b = desk.principled('wick_burnt')
    if n: b.inputs['Base Color'].default_value = lin4('#241a12'); b.inputs['Roughness'].default_value = 1.
    fm = flame_mat(); FL = []; g = random.Random(6)
    for i in range(5):
        b_ = .4 + i * 2 * math.pi / 5; c, s_ = math.cos(b_), math.sin(b_); P = lambda r_, h: (r_ * c, r_ * s_, H_ + h); tube([P(.030, -.004), P(.066, -.001), P(.098, .0075), P(.103, .0135)], [.0030, .0032, .0034, .0018], w_, j)
        if i in (1, 4) or i == 3 and False: continue                    # two have burnt out
        h = (.050, 0, .040, .056, 0)[i]; bpy.context.view_layer.update(); o_ = j.matrix_world @ Vector(P(.1015, .0105)); FL.append((o_, h)); T = np.linspace(0, 1, 26); V = [[(o_.x + h * .155 * math.sin(math.pi * t ** .58) ** .85 * math.cos(e) + h * .05 * t * t * math.sin(i * 2.), o_.y + h * .155 * math.sin(math.pi * t ** .58) ** .85 * math.sin(e), o_.z + h * t) for e in np.linspace(0, 2 * math.pi, 25)[:-1]] for t in T]; q = skin(joint(), V, fm); q.visible_shadow = False; gl = glow((o_.x, o_.y - .012, o_.z + h * .45), .13, '#ffb27a', .30); gl.name = 'glow'; [FLAMES.append((x, np.array([v.co[:] for v in x.data.vertices]), np.array(f_), h, i)) for x, f_ in ((q, o_), (gl, (o_.x, o_.y - .012, o_.z + h * .45)))]
    turned([(r_, H_ - .015 + v) for r_, v in ((.013, .0), (.0085, .010), (.0075, .022), (.0125, .027), (.0135, .031), (.0100, .036), (.0062, .041), (.0060, .052), (.0095, .056), (.0105, .060), (.0070, .065), (.0035, .068), (.0004, .070))], m, j); return j, FL


# ------------------------------------------------------------------ the relief
def plate_height(kk=3):
    """The relief as heights (units of 1/300 of the width): figures of frieze.py under a cusped arch, a row of shield bearers below, a border of flowers."""
    import frieze as FZ; from scipy.ndimage import gaussian_filter as blur, zoom; W_, H_ = 300, 400; y, x = np.mgrid[0:H_ * kk, 0:W_ * kk].astype(np.float32) / kk; Z = np.zeros_like(x)
    def put_(name, cx, foot, k, z=0., high=1.):
        f, w, h, ox, oy, k0 = FZ.FIG[name]; c = FZ.block(name, k0 * k); q = blur(np.where(c.M, c.H, 0.), .7); q = zoom(q, kk / FZ.K, order=1); m = zoom(c.M.astype(np.float32), kk / FZ.K, order=1) > .5; from scipy.ndimage import distance_transform_edt as dt; dd = dt(np.pad(m, 1))[1:-1, 1:-1] / kk; q = q + 7.5 * k * np.sqrt(np.clip(1 - (1 - np.minimum(dd / (9 * k), 1)) ** 2, 0, 1)) / 1.5; a, b_ = q.shape; Y0, X0 = int((foot - oy * k) * kk), int(cx * kk - b_ / 2); ys, xs = slice(max(0, Y0), min(Z.shape[0], Y0 + a)), slice(max(0, X0), min(Z.shape[1], X0 + b_)); t, mm = q[ys.start - Y0:ys.stop - Y0, xs.start - X0:xs.stop - X0], m[ys.start - Y0:ys.stop - Y0, xs.start - X0:xs.stop - X0]; Z[ys, xs] = np.where(mm, np.maximum(Z[ys, xs], 0) * .25 + (t * .8 / k + 4.) * high + z, Z[ys, xs])
    put_('tree0', 74, 256, 1.42, 1., .5); put_('tree1', 236, 256, 1.46, 1., .5); put_('sword', 152, 259, 1.98, 5., 1.1); [put_(nm, cx, 367, .76, 0., 1.) for cx, nm in ((64, 'spear'), (118, 'shield'), (172, 'archer'), (232, 'horn'))]
    hill = 5 * np.abs(np.sin(x / 11 + (np.floor(y / 7) % 2) * 1.57)) * ((y > 246) & (y < 260) & (x > 29) & (x < 271)); Z = np.where(Z < .5, hill, Z)
    q = Inlay(W_, H_, kk); q.line([(28, 262), (272, 262)], 5); q.line([(28, 271), (272, 271)], 2); q.line([(28, 370), (272, 370)], 4)
    for i in range(5): t = 40 + i * 55; q.leaf(t % 300, 34, 1.2, 26, 9, .5); q.leaf(t % 300, 34, 1.9, 26, 9, -.5); q.flower(t, 36, 9, 7)
    fr = lambda o, t: q.line([(o, o), (W_ - o, o), (W_ - o, H_ - o), (o, H_ - o), (o, o)], t); fr(3, 4); fr(26, 3.4)
    for i in range(12): [q.flower(26 + i * 22.55, Y, 8.6, 8, i) for Y in (14.5, H_ - 14.5)]
    for i in range(1, 16): [q.flower(X, 14.5 + i * 23.2, 8.6, 8, i) for X in (14.5, W_ - 14.5)]
    g = np.asarray(q.im.resize((W_ * kk, H_ * kk)), np.float32) / 255; return np.maximum(Z, 5.5 * np.sqrt(blur(g, .8 * kk / 2))) + 4.5 * (np.minimum(np.minimum(x, W_ - x), np.minimum(y, H_ - y)) < 26), x, y


def plate(at_, turn=-12., back=9., w=.30):
    """A plate of cast copper from an old gate: a horseman with his sword raised, four men with shields below him, a border of flowers. Rubbed bright on the high places, green in the deep ones, cast flaws, a bent corner."""
    import desk; from pavilion import noisy; from scipy.ndimage import gaussian_filter as blur; Z, x, y = plate_height(); u = w / 300; st = max(1, int(os.environ.get('COARSE', 1))); g = np.random.default_rng(3); Z = blur(Z, .8); low = np.clip((blur(Z, 9) - Z) / 5. + .12, 0, 1); flat = 1 - np.clip((Z - .8) / 2.6, 0, 1); flat = blur(flat, 1.2); Z = Z + .5 * noisy(x / 9., y / 9., 1., 4, 4)
    for _ in range(60): cx, cy, r_ = g.uniform(0, 300), g.uniform(0, 400), g.uniform(.6, 3.2); Z = Z - g.uniform(.5, 1.6) * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r_ ** 2)
    bend = 9. * np.clip((x + (400 - y) * 0 + (60 - y) * 1. - 262) / 60, 0, 1) ** 2 + 1.6 * noisy(x / 120, y / 120, 1., 8, 2); X, Y, D = (x - 150) * u, -(Z * .80 + bend) * u, (400 - y) * u; X, Y, D, L, G_ = (q[::st, ::st] for q in (X, Y, D, low, flat)); m, n, b = desk.principled('copper')
    if n:
        p = n.node('TexCoord', 3); deep, ground, _ = n.xyz(n.node('Attribute', 0, dict(attribute_name='col'))); f, h = n.noise(p, 14., 6, .65, .6), n.noise(p, 110., 5, .65); gr = n.math('MULTIPLY', n.step(.06, .62, n.math('ADD', n.math('ADD', deep, n.math('MULTIPLY', ground, .16)), n.math('MULTIPLY', n.math('SUBTRACT', f, .5), .9))), n.step(.24, .62, h)); br = n.step(.085, -.03, n.math('ADD', deep, n.math('MULTIPLY', n.math('SUBTRACT', f, .5), .35)))
        br = n.math('MULTIPLY', br, n.math('SUBTRACT', 1., n.math('MULTIPLY', ground, .72))); c = n.mix(br, '#3a1d12', '#b9764a'); c = n.mix(n.math('MULTIPLY', gr, .85), c, n.mix(h, '#2f5e52', '#7fae98')); c = n.mix(n.math('MULTIPLY', n.step(.45, .9, deep), .7), c, '#160e0a'); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('SUBTRACT', 1., n.math('MULTIPLY', gr, .9))); n.put(b.inputs['Roughness'], n.math('ADD', .30, n.math('ADD', n.math('MULTIPLY', gr, .45), n.math('MULTIPLY', h, .18)))); desk.bump(n, b, h, .0006)
    j = joint(None, at_); j.rotation_euler = (R(-back), 0, R(turn)); o = surface(X[::-1], Y[::-1], D[::-1], m, np.stack([L[::-1], G_[::-1], 0 * L], 2)); o.parent = j; e = box(w * .996, .010, w * 4 / 3 * .996, (0, .0085, w * 2 / 3), m, j); [ball(.0065, desk.metal('brass_corner', '#a97e3a', '#23170b', .33, 95.), j, (sx * (w / 2 - .0145), -.010, z), (1, .6, 1), seg=16) for sx in (-1, 1) for z in (.0145, w * 4 / 3 - .0145)]; return j


# ------------------------------------------------------------------ coins
def coin(m, r, seed, fl):
    """One struck coin: uneven round, a ring of dots, a flower or a leaf or a net of lines; worn; the die set a little beside the middle."""
    g = random.Random(seed); n, k = 64, 26; a = np.linspace(0, 2 * math.pi, n + 1); q = Inlay(100, 100, 3); [q.dot(50 + 43 * math.cos(c), 50 + 43 * math.sin(c), 2.2) for c in np.linspace(0, 2 * math.pi, 27)[:-1]]
    if fl == 0: q.flower(50, 50, 33, 8)
    elif fl == 1: q.leaf(50, 86, -math.pi / 2, 70, 26); [q.leaf(50, 80 - o * 16, -math.pi / 2 + e * .8, 26, 9, -e * .5) for o in range(3) for e in (-1, 1)]
    elif fl == 2: q.flower(50, 50, 15, 6); [q.flower(50 + 26 * math.cos(c), 50 + 26 * math.sin(c), 9, 6) for c in np.linspace(0, 2 * math.pi, 8)[:-1]]
    else: [q.line([(50 + 34 * math.cos(c), 50 + 34 * math.sin(c)), (50 + 34 * math.cos(c + 2.51), 50 + 34 * math.sin(c + 2.51))], 3) for c in np.linspace(0, 2 * math.pi, 8)[:-1]]; q.dot(50, 50, 6)
    from scipy.ndimage import gaussian_filter as blur, map_coordinates as mc; H_ = blur(np.asarray(q.im, np.float32) / 255, 1.5); ox, oy = g.uniform(-7, 7), g.uniform(-7, 7); T = np.linspace(0, 1, 44)[:, None]; rr = r * (1 + .035 * np.sin(a * 2 + seed) + .022 * np.sin(a * 5 + seed * 2)); X, Y = T * np.cos(a), T * np.sin(a); hh = mc(H_, [(50 + oy + Y * 48) * 3, (50 + ox + X * 48) * 3], order=1, mode='constant'); hh = hh * (.55 + .45 * np.sin(X * 3 + seed) * np.cos(Y * 2.4)); Z = .0011 + .0012 * hh + .0004 * np.cos(X * 2 + seed)
    ring_ = [(1.0, .0009), (1.02, .0004), (1.02, -.0006), (1.0, -.0010), (.0, -.0010)]; P = np.concatenate([np.stack([T * rr * np.cos(a), T * rr * np.sin(a), Z], -1)] + [np.stack([f_ * rr * np.cos(a), f_ * rr * np.sin(a), z + 0 * a], -1)[None] for f_, z in ring_]); j = joint(); skin(j, P[:, :-1], m); return j


def coins(xy, d, seed=3):
    """Money of several lands and ages, silver, gold and copper, in a slid pile: storycoins.json keeps how they lay after they had been dropped once (radius, place, turn)."""
    import desk, json; g = random.Random(seed); M = [desk.metal('coin_silver', '#a5a196', '#1d1a17', .36, 260.), desk.metal('coin_gold', '#d2a040', '#4a2e10', .28, 260.), desk.metal('coin_copper', '#9c5a36', '#24140c', .40, 260.)]; cx, cy = xy
    for i, (r, x, y, z, *q) in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'storycoins.json')))):
        if math.hypot(x, y) > .15: continue
        j = coin(M[g.choice((0, 0, 1, 1, 2))], r, i, g.randrange(4)); from mathutils import Quaternion as Q; j.rotation_mode = 'QUATERNION'; q = Q(q); q = q if (q @ Vector((0, 0, 1))).z > 0 else q @ Q((1, 0, 0), math.pi); j.rotation_quaternion = q @ Q((0, 0, 1), g.uniform(0, 6.283)); j.location = (cx + x, cy + y, z)


# ------------------------------------------------------------------ wood, cloth, rail
def wood(name, dark, light_, rough_=.40, along=1.):
    """Old hard wood: rings and pores along x, hollows black with oil and dust, edges rubbed pale."""
    import desk; m, n, b = desk.principled(name)
    if not n: return m
    p = n.node('TexCoord', 3); x, y, z = n.xyz(p); q = n.comb(n.math('MULTIPLY', x, along), y, z); w = n.noise(n.vec('MULTIPLY', p, (1.6, 7., 7.)), 1.6, 4, .55, .4); ring = n.node('TexWave', 0, dict(bands_direction='Z', wave_profile='SAW'), Vector=n.comb(n.math('MULTIPLY', x, .10), n.math('MULTIPLY', y, .4), n.math('ADD', n.math('ADD', z, n.math('MULTIPLY', y, .3)), n.math('MULTIPLY', w, .10))), Scale=26., Distortion=2.2, Detail=3.); fine = n.noise(n.vec('MULTIPLY', p, (9., 260., 260.)), 1., 4, .7); pore = n.step(.60, .74, n.noise(n.vec('MULTIPLY', p, (30., 620., 620.)), 1., 2)); hollow = n.step(.505, .43, n.node('NewGeometry', 'Pointiness')); edge = n.step(.515, .60, n.node('NewGeometry', 'Pointiness')); f = n.noise(p, 9., 6, .65, .5); sc = desk.scratches(n, p, 60., 1.7, .03)
    c = n.mix(n.math('ADD', n.math('MULTIPLY', ring, .55), n.math('MULTIPLY', fine, .45)), dark, light_); c = n.mix(n.math('MULTIPLY', pore, .7), c, '#0d0705'); c = n.mix(n.math('MULTIPLY', n.step(.52, .72, f), .45), c, tuple(v * .35 for v in lin(dark))); c = n.mix(n.math('MULTIPLY', hollow, .85), c, '#0c0604'); c = n.mix(n.math('MULTIPLY', edge, .5), c, tuple(v * 1.7 for v in lin(light_))); c = n.mix(n.math('MULTIPLY', sc, .28), c, tuple(v * 1.6 for v in lin(light_)))
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('ADD', rough_, n.math('ADD', n.math('MULTIPLY', fine, .14), n.math('MULTIPLY', f, .16)))); b.inputs['Specular IOR Level'].default_value = .4; desk.bump(n, b, n.math('SUBTRACT', n.math('MULTIPLY', fine, .5), n.math('ADD', n.math('MULTIPLY', pore, .8), n.math('MULTIPLY', sc, .8))), .0007); return m


def table_():
    """The table: broad old boards; near the front a band of flowers cut into them, worn by sleeves."""
    m = wood('board', '#2f190d', '#6d4324', .36); g = np.random.default_rng(4); from pavilion import noisy; y0 = 1.30
    for i, d in enumerate((.21, .24, .19, .27, .30, .34)):
        U, V = np.meshgrid(np.linspace(0, 1, 420), np.concatenate([np.linspace(0, .06, 8), np.linspace(.07, .93, 60), np.linspace(.94, 1, 8)])); X, Y = (U - .5) * 3.2, V * (d - .003); e = np.minimum(V, 1 - V) * d; Z = -.006 * np.clip(1 - e / .009, 0, 1) ** 2 + .0014 * noisy(X * 3, Y * 9 + i * 7, 1., 50 + i, 3) - .0016 * np.clip(noisy(X * 22, Y * 22 + i * 9, 1., 60 + i, 2) - .55, 0, 1); o = surface(X + i * .13, Y, Z, m); o.location = (-i * .13, y0, -.0012 * (i % 2)); mesh([(-1.6, y0, -.05), (1.6, y0, -.05), (1.6, y0, -.004), (-1.6, y0, -.004)], [(0, 1, 2, 3)], m); y0 += d


def cloth(name, x0, x1, y0, y1, turn, ground, motif, seed, folds=9., high=.012, silk=False, clear=()):
    """A cloth thrown on the table: it lies in folds that run together, flat where things stand (clear: x, y, reach); a printed or woven pattern, a border, worn threads."""
    import desk; from pavilion import noisy; from scipy.ndimage import gaussian_filter as blur; w, h = x1 - x0, y1 - y0; N, M = int(w / .0022), int(h / .0022); U, V = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, M)); X, Y = (U - .5) * w, (V - .5) * h; a = noisy(X * 4, Y * 4, 1., seed, 3); b_ = noisy(X * 2.2 + 5, Y * 2.2 + 5, 1., seed + 1, 2); ph = (X * math.cos(R(turn)) + Y * math.sin(R(turn))) * folds * 6.283 + a * 5.5; fold = np.clip(.5 + .5 * np.sin(ph), 0, 1) ** 2.4 * np.clip(.35 + b_, 0, 1); c, s_ = math.cos(R(turn * .25)), math.sin(R(turn * .25)); Xw, Yw = (x0 + x1) / 2 + X * c - Y * s_, (y0 + y1) / 2 + X * s_ + Y * c; k = np.ones_like(X)
    for cx, cy, q in clear: k = k * np.clip((np.hypot(Xw - cx, Yw - cy) - q) / .05, 0, 1)
    Z = .0022 + high * fold * (.12 + .88 * k) + .0010 * noisy(X * 30, Y * 30, 1., seed + 2, 2); e = np.minimum(np.minimum(U, 1 - U) * w, np.minimum(V, 1 - V) * h); Xw = Xw + .004 * noisy(Y * 30, X * 0, 1., seed + 4, 2) * (e < .02); m, n, b = desk.principled(name); q = Inlay(1000 * w, 1000 * h, 2.4); W_, H_ = 1000 * w, 1000 * h; fr = lambda o, t: q.line([(o, o), (W_ - o, o), (W_ - o, H_ - o), (o, H_ - o), (o, o)], t); fr(7, 3); fr(40, 3); fr(45, 1.2)
    for i in range(int(W_ / 26)): [(q.leaf((i + .5) * 26, Y_, -1.57 * d_, 24, 11, .3), q.dot((i + 1) * 26, Y_ - 11 * d_, 2.4)) for Y_, d_ in ((36, 1), (H_ - 12, 1))]
    for i in range(int(H_ / 26)): [q.leaf(X_, (i + .5) * 26, 0, 24, 11, .3) for X_ in (12, W_ - 36)]
    for i in range(int((W_ - 100) / 42)):
        for l in range(int((H_ - 90) / 42)): xx, yy = 70 + i * 42 + 21 * (l % 2), 66 + l * 42; q.flower(xx, yy, 11, 7, i) if motif == 'print' else q.leaf(xx, yy + 9, -math.pi / 2, 20, 9); q.leaf(xx, yy + 24, -math.pi / 2 + .5, 11, 5) if motif == 'print' else q.dot(xx + 21, yy + 3, 1.8)
    o = surface(Xw, Yw, Z, m); place_in(o, U, V); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .0012
    if n:
        A = n.node('Attribute', 1, dict(attribute_name='at')); i = n.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(q.save(name)); i.image.colorspace_settings.name = 'Non-Color'; n.L.new(A, i.inputs[0]); g = n.xyz(i.outputs[0])[0]; x, y, z = n.xyz(n.node('TexCoord', 3)); p = n.node('TexCoord', 3); thr = lambda v: n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', v, 3000.))); wv = n.math('MULTIPLY', thr(x), thr(y)); f = n.noise(p, 26., 5, .65); g = n.math('MULTIPLY', g, n.step(.70, .46, f)); light__ = tuple(v * 1.5 for v in lin(ground)); c_ = n.mix(f, ground, light__); c_ = n.mix(n.math('MULTIPLY', g, .85), c_, '#c89a48' if silk else '#d8c39a'); c_ = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1., wv), .35), c_, tuple(v * .4 for v in lin(ground))); n.put(b.inputs['Base Color'], c_); n.put(b.inputs['Roughness'], .50 if silk else .9); b.inputs['Sheen Weight'].default_value = .10 if silk else .03; b.inputs['Sheen Roughness'].default_value = .5; b.inputs['Sheen Tint'].default_value = lin4('#c0402c' if silk else '#7f8fae'); silk and n.put(b.inputs['Metallic'], n.math('MULTIPLY', g, .7)); desk.bump(n, b, wv, .0004)
    return o


def cloths():
    cloth('red_silk', .20, .80, 1.44, 1.86, 28, '#5a0c0c', 'buti', 71, 7., .016, True, ((at(.885, 1.80)[0], 1.80, .13),)); cloth('printed', -.74, -.20, 1.43, 1.88, -24, '#1d2c44', 'print', 81, 8., .012, False, ((at(.118, 1.70)[0], 1.70, .09), (at(.30, 1.60)[0], 1.60, .10)))


RAIL = (.1765, .8235, 1.90, .064)                   # left, right, distance, height


def rail():
    """The low rail of carved wood in front of the page: a moulding of petals above, a flower at each end, and between them four plain polished fields for the words of the buttons, each in a thin line of brass."""
    import desk; from scipy.ndimage import gaussian_filter as blur; a, b_, d, h = RAIL; x0, x1 = at(a, d)[0], at(b_, d)[0]; w = x1 - x0; u = 1000 / w; hh = h * u; k = 3; q = Inlay(1000, hh, k); [q.leaf((i + .5) * 12.5, .6, math.pi / 2, 10.5, 11) for i in range(80)]; [q.dot((i + .5) * 12.5, hh - 3.4, 2.) for i in range(80)]; [q.line([(0, y), (1000, y)], 1.6) for y in (12.2, hh - 7.6)]
    fw, gap = 206., 17.; L = (1000 - 4 * fw - 3 * gap) / 2; F = [(L + i * (fw + gap), L + i * (fw + gap) + fw) for i in range(4)]; top, low = 16., hh - 11.; mid = (top + low) / 2
    for cx in (L / 2, 1000 - L / 2): q.flower(cx, mid, min(L * .42, 25), 9); [q.leaf(cx, mid + e * 24, e * math.pi / 2, 12, 7) for e in (-1, 1)]
    for i in range(3): cx = F[i][1] + gap / 2; q.leaf(cx, mid + 1, -math.pi / 2, 26, 11); q.leaf(cx, mid - 1, math.pi / 2, 26, 11)
    Z = blur(np.asarray(q.im, np.float32) / 255, 1.2) * 3.4; H_, W_ = Z.shape; y, x = np.mgrid[0:H_, 0:W_] / k; pane = np.zeros_like(Z)
    for p, r_ in F: e = np.minimum(np.minimum(x - p, r_ - x), np.minimum(y - top, low - y)); Z = np.where(e > 0, -2.2 * np.clip(e / 2.2, 0, 1) + 1.5 * np.clip((e - 4.6) / 2.4, 0, 1), Z); pane = np.where(e > 5.5, 1., pane)
    from pavilion import noisy; Z = Z + .35 * noisy(x / 22, y / 9, 1., 90, 3) - 1.2 * np.clip(noisy(x / 5, y / 4, 1., 91, 2) - .75, 0, 1); st = 2; X, Zz, Y = x0 + x / u, h - y / u, d - .5 * Z / u * 1.7; o = surface(X[::-st, ::st], Y[::-st, ::st], Zz[::-st, ::st], wood('rail_wood', '#3a1d10', '#8a5230', .30)); mesh([(x0, d + .004, h), (x1, d + .004, h), (x1, d + .05, h), (x0, d + .05, h)], [(0, 1, 2, 3)], bpy.data.materials['rail_wood']); [mesh([(X_, d - .0, 0), (X_, d + .05, 0), (X_, d + .05, h), (X_, d - .0, h)], [(0, 1, 2, 3) if X_ > 0 else (3, 2, 1, 0)], bpy.data.materials['rail_wood']) for X_ in (x0, x1)]
    gd = desk.metal('brass_line', '#c79a48', '#4a3216', .28, 120.)
    for p, r_ in F: P = [(x0 + X_ / u, d + .0022, h - Y_ / u) for X_, Y_ in ((p + 3.6, top + 3.6), (r_ - 3.6, top + 3.6), (r_ - 3.6, low - 3.6), (p + 3.6, low - 3.6))]; [rod(P[i], P[(i + 1) % 4], .0010, gd) for i in range(4)]
    tube([(x0, d - .002, h + .002), (x1, d - .002, h + .002)], .0032, wood('rail_wood', '', '')); return [(x0 + p / u, x0 + r_ / u, h - low / u, h - top / u) for p, r_ in F]


# ------------------------------------------------------------------ behind
def castle(C, L):
    """The fort on its hill, drawn where the picture leaves a view of it, left and right of the sheet: walls that climb, round towers, a palace with kiosks and domes, lamps in the windows."""
    from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter as blur; from pavilion import noisy; h, w = C.shape[:2]; k = 4
    for cx, by, sc, flip, seed in ((.098, .232, 1., 1, 3), (.875, .222, 1.05, -1, 7)):
        W_, H_ = 300, 230; im, li = Image.new('L', (W_ * k, H_ * k)), Image.new('L', (W_ * k, H_ * k)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(li); g = random.Random(seed); P = lambda q: [(x * k, y * k) for x, y in q]; box_ = lambda x0, y0, x1, y1, f=255: d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=f)
        def teeth(x0, x1, y, t=2.6, f=255):
            for i in range(max(1, int((x1 - x0) / (2 * t)))): X = x0 + (i + .25) * (x1 - x0) / max(1, int((x1 - x0) / (2 * t))); d.polygon(P([(X, y), (X, y - 2.2), (X + t / 2, y - 4.), (X + t, y - 2.2), (X + t, y)]), fill=f)
        def dome(x, y, r, f=255): d.polygon(P([(x + r * 1.06 * math.sin(a) * (1 + .10 * math.sin(2 * a)), y - r * 1.10 * math.cos(a) - (r * .22 if abs(a) < .12 else 0)) for a in np.linspace(-1.75, 1.75, 41)]), fill=f); d.line(P([(x, y - r), (x, y - r * 1.75)]), fill=f, width=int(.9 * k)); d.ellipse([(x - .9) * k, (y - r * 1.5 - .9) * k, (x + .9) * k, (y - r * 1.5 + .9) * k], fill=f)
        def kiosk(x, y, r, f=255):
            box_(x - r * 1.15, y - 1.6, x + r * 1.15, y, f); [box_(x + q * r * .92 - .8, y - r * 1.35, x + q * r * .92 + .8, y, f) for q in (-1, -.33, .33, 1)]; d.polygon(P([(x - r * 1.5, y - r * 1.25), (x - r * 1.05, y - r * 1.60), (x + r * 1.05, y - r * 1.60), (x + r * 1.5, y - r * 1.25)]), fill=f); dome(x, y - r * 1.75, r * .92, f)
        def tower(x, y, r, f=235): d.polygon(P([(x - r, y), (x + r, y), (x + r * 1.22, H_), (x - r * 1.22, H_)]), fill=f); box_(x - r * 1.12, y, x + r * 1.12, y + 3, 255); teeth(x - r * 1.12, x + r * 1.12, y, 2.4)
        # palace, storey behind storey
        box_(104, 92, 196, 172, 215); teeth(104, 196, 92, 2.2); box_(122, 70, 176, 100, 235); box_(119, 69, 179, 72, 255); [kiosk(*q) for q in (((149, 69, 10.5), (126, 69, 5.), (172, 69, 5.)) if seed == 3 else ((133, 69, 7.6), (166, 69, 7.6), (149.5, 69, 4.)))]; seed != 3 and (box_(222, 84, 240, 172, 235), teeth(220, 242, 84), kiosk(231, 82, 7.)); kiosk(109, 92, 5.6); kiosk(190, 92, 6.4)
        for X in range(128, 175, 8): e.polygon(P([(X, 90), (X, 82), (X + 1.8, 79), (X + 3.6, 82), (X + 3.6, 90)]), fill=g.choice((60, 255, 190, 0)))
        for X in range(110, 194, 9): e.polygon(P([(X, 112), (X, 105), (X + 1.6, 102.5), (X + 3.2, 105), (X + 3.2, 112)]), fill=g.choice((0, 0, 220, 110)))
        # walls that climb the hill
        for x0, x1, y in ((60, 116, 128), (180, 232, 122), (0, 70, 150), (224, 300, 144), (40, 260, 164)): box_(x0, y, x1, H_, 240); teeth(x0, x1, y)
        for x, y, r_ in ((66, 118, 9), (116, 124, 7), (184, 116, 9), (230, 126, 10), (24, 142, 8), (278, 136, 8), (96, 156, 8), (150, 160, 7), (208, 156, 9)): tower(x, y, r_)
        kiosk(66, 114, 6.2); seed == 3 and kiosk(230, 122, 6.6)
        d.polygon(P([(0, 176), (40, 168), (90, 178), (150, 172), (220, 180), (300, 170), (300, H_), (0, H_)]), fill=250)
        A, B = (np.asarray((q if flip > 0 else q.transpose(Image.FLIP_LEFT_RIGHT)).resize((int(W_ * sc), int(H_ * sc)), Image.LANCZOS), np.float32) / 255 for q in (im, li)); hh, ww = A.shape; x0, y0 = int(cx * w - ww / 2), int(by * h - 172 * sc); xs, ys = slice(max(0, x0), min(w, x0 + ww)), slice(max(0, y0), min(h, y0 + hh)); A, B = (q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] for q in (A, B)); yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32); al = np.clip(A * 1.25, 0, 1)[..., None]
        rim = np.clip((blur(A, 1.) - np.roll(blur(A, 1.), 3, 1)) * 2.2, 0, 1)[..., None]; low = np.clip((yy / A.shape[0] - .45) / .5, 0, 1)[..., None]; side = np.clip((A - .80) * 4, 0, 1)[..., None]; col = (L('#4b4164') * (1 - .35 * side) + L('#c98a70') * (.10 + .50 * low)) * (1 + .25 * noisy(xx / 9, yy / 14, 1., seed, 4)[..., None]) + L('#e8a06a') * rim * .55; C[ys, xs] = C[ys, xs] * (1 - al) + col * al + L('#ffb35c') * (blur(B, .8) * 1.6 + blur(B, 5.) * .8)[..., None]
    return C
def behind():
    """The terrace at the end of the day: a parapet with pointed merlons near, then a fort on its hill and ridges behind ridges, a few lamps, mist; heavy curtains at both sides."""
    import desk; from pavilion import noisy; from scipy.ndimage import gaussian_filter as blur; w, h = 1800, 1013; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; L = lambda c: np.array(lin(c), np.float32); C = np.zeros((h, w, 3), np.float32); t = np.clip(v / .30, 0, 1)[..., None]; C += L('#2b3a5c') * (1 - t) ** 1.6 + L('#eba468') * t ** 2.2 * 1.05 + L('#8d7f8e') * (4 * t * (1 - t)) * .40; cl = np.clip(noisy(u * 3.2, v * 26, 1., 4, 5) + .1, 0, 1)[..., None] * (1 - t) ** .5; C = C * (1 - .5 * cl) + L('#d98f74') * .5 * cl
    ridge = lambda base, amp, sc, sd: base + amp * noisy(u[0] * sc + sd, 0 * u[0] + sd, 1., sd, 5)
    for base, amp, sc, sd, col, mist in ((.215, .030, 2.6, 11, '#7a6a86', .60), (.262, .030, 3.4, 12, '#4a4462', .45), (.330, .030, 4.2, 13, '#2a2c42', .25)):
        r_ = ridge(base, amp, sc, sd)
        a = np.clip((v - r_[None]) * h / 2.2, 0, 1)[..., None]; f = np.clip((v - r_[None]) / .16, 0, 1)[..., None]; col_ = L(col) * (1 - mist * f) + L('#b77a68') * mist * f; tx = 1 + .22 * noisy(u * 60, v * 90, 1., sd + 5, 4)[..., None]; C = C * (1 - a) + col_ * a * tx
        if sd == 11: C = castle(C, L)
    C = blur(C, (1.1, 1.1, 0)); g = random.Random(5)
    for _ in range(30): cx, cy = (g.choice((g.gauss(.90, .035), g.gauss(.09, .035), g.uniform(0, 1))), g.uniform(.262, .34)); q = np.clip(1.25 - np.hypot(x[:1] - cx * w, y[:, :1] - cy * h) / g.uniform(3.5, 6.5), 0, 1)[..., None]; C = C + L('#ffb668') * np.minimum(q, .8) * g.uniform(.5, 1.6)
    m = bpy.data.materials.new('far'); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); i = n.N.new('ShaderNodeTexImage'); i.image = as_image('far', C); o_ = n.N.new('ShaderNodeOutputMaterial'); n.L.new(n.node('Emission', 0, None, Color=i.outputs[0], Strength=1.05), o_.inputs[0]); D = 26.; xs, zs = HALF * D * 1.04, None; o = mesh([(-xs, D, up(1.02, D)), (xs, D, up(1.02, D)), (xs, D, up(-.02, D)), (-xs, D, up(-.02, D))], [(0, 1, 2, 3)], m); q = o.data.uv_layers.new(name='uv'); [setattr(q.data[k_], 'uv', c) for k_, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_diffuse = o.visible_shadow = False
    st, n, b = desk.principled('stone'); p = n.node('TexCoord', 3); f = n.noise(p, 5., 7, .68, .4); n.put(b.inputs['Base Color'], n.mix(n.noise(p, 9., 7, .72, .6), '#5d463c', '#b39179')); b.inputs['Roughness'].default_value = .92; f2 = n.noise(p, 38., 6, .7); desk.bump(n, b, n.math('ADD', n.math('MULTIPLY', f, .35), n.math('MULTIPLY', f2, .35)), .010); d = 4.4
    for k_ in range(-6, 7):                                            # merlons: tall, pointed, with a slit
        cx = k_ * .30 + .06; hw, z0, z1 = .112, .50, .69; P = [(-hw, z0), (hw, z0), (hw, z1 - .11), (hw * .93, z1 - .070), (hw * .70, z1 - .030), (hw * .36, z1 + .002), (0, z1 + .045), (-hw * .36, z1 + .002), (-hw * .70, z1 - .030), (-hw * .93, z1 - .070), (-hw, z1 - .11)]; V = [(cx + X_, d, Z_) for X_, Z_ in P] + [(cx + X_, d + .16, Z_) for X_, Z_ in P]; N_ = len(P); mesh(V, [tuple(range(N_)), *[(q_, q_ + N_, (q_ + 1) % N_ + N_, (q_ + 1) % N_) for q_ in range(N_)]], st, smooth=False)
    box(6.4, .22, 1.1, (0, d + .1, -.03), st); box(6.4, .30, .035, (0, d + .08, .525), st)
    ve = cloth_mat('velvet', '#4a0f12')
    for sx in (-1, 1):                                                 # curtains
        X = np.linspace(0, 1, 260); T = np.linspace(0, 1, 80)[:, None]; e = .5 - .5 * sx; cx = at(.0 if sx < 0 else 1., 2.5)[0]; ww = .15 + .05 * np.sin(T * 2.2 + sx) - .05 * T; Xw = cx - sx * (ww * X) + sx * .06; Yw = 2.5 + .035 * np.sin(X * 34 + .8 * np.sin(T * 3) + sx) + .012 * np.sin(X * 71 + T * 4); o = surface(Xw[:, ::-sx], Yw[:, ::-sx], up(-.05, 2.5) + (0 * X + (-.3 - up(-.05, 2.5)) * T)[:, ::-sx], ve)
    s = bpy.context.scene
    for at_, to, size, e, c in (((2.6, 9., 2.4), (0, 4.4, .5), 1.6, 210, '#ffb07c'), ((-1.8, 3.4, 1.8), (-.4, 4.4, .5), 1., 26, '#9fb0d6')): l = bpy.data.lights.new('b', 'AREA'); l.energy, l.size, l.color = e, size, lin(c); o = bpy.data.objects.new('b', l); s.collection.objects.link(o); o.location = at_; o.rotation_euler = (Vector(at_) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False


def cloth_mat(name, col):
    import desk; m, n, b = desk.principled(name)
    if n: p = n.node('TexCoord', 3); f = n.noise(p, 12., 5, .65); n.put(b.inputs['Base Color'], n.mix(f, col, tuple(v * 1.8 for v in lin(col)))); b.inputs['Roughness'].default_value = .85; b.inputs['Sheen Weight'].default_value = .8; b.inputs['Sheen Roughness'].default_value = .4
    return m


# ------------------------------------------------------------------ one after the other, or all
def spot(x, d): return (*at(x, d), 0.)
THINGS = dict(helmet=(lambda: helmet(spot(.905, 1.80)), (.785, .20, 1.03, .985)),
    talwar=(lambda: talwar((*at(.79, 1.56), .058), (*at(.15, 1.82), .050)), (.10, .72, 1.0, 1.0)),
    dhal=(lambda: dhal((*at(.036, 1.885), .262)), (-.14, .16, .22, .86)),
    paper=(lambda: (paper(), cover()), (.165, .0, .835, .83)),
    lamp=(lambda: lamp((*at(.112, 1.70), 0.), .345), (-.03, .10, .28, .93)),
    plate=(lambda: (plate((*at(.932, 2.09), .128), w=.33), box(.40, .16, .12, (at(.935, 2.13)[0], 2.13, .062), wood('board', '#2f190d', '#6d4324', .36))), (.79, .06, 1.07, .72)),
    coins=(lambda: coins(at(.30, 1.62), 0), (.19, .84, .41, .98)),
    wood=(lambda: (table_(), cloths(), petals()), (.0, .74, 1., 1.)),
    rail=(rail, (.17, .77, .83, .90)),
    behind=(behind, (.0, .0, 1., 1.)))
ALL = ('behind', 'wood', 'paper', 'rail', 'plate', 'dhal', 'lamp', 'helmet', 'coins', 'talwar')       # how it is built; where it stands in the picture (left, top, right, bottom)


def petals(n=26):
    """Petals of marigold that fell from somewhere: small curled spoons."""
    import desk; m, nn, b = desk.principled('petal'); g = random.Random(17)
    if nn: p = nn.node('TexCoord', 3); nn.put(b.inputs['Base Color'], nn.mix(nn.noise(p, 45., 4), '#b8480c', '#e8962a')); b.inputs['Roughness'].default_value = .7
    for i in range(n):
        x, y = at(g.choice((g.uniform(.38, .72), g.uniform(.20, .55))), g.uniform(1.58, 1.80)); l, w, a, cu = g.uniform(.010, .016), g.uniform(.005, .007), g.uniform(0, 6.283), g.uniform(.3, 1.1); T, U = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 9), indexing='ij'); W_ = w * np.sin(np.pi * np.clip(T * .86 + .10, 0, 1)) ** .7; X, Y = T * l, U * W_; Z = .0008 + cu * (.0035 * U ** 2 * np.sin(np.pi * T) + .005 * T ** 2.2) + .0004 * np.sin(U * 9); surface(x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a), Z, m)


def areas():
    """Tells the game where things are, in shares of the picture (left, top, right, bottom)."""
    import json; px = lambda x, d: round(.5 + x / (2 * HALF * d), 4); py = lambda z, d: round(1 - LOW - (z - EYE) / (2 * HALF * d) * 16 / 9, 4); a, t, b, c = BOX; w = b - a; q = 44 / 1000 * w; f = (a + q, t + q * 16 / 9, b - q, c - q * 16 / 9); d = RAIL[2]; L = 1000 / (at(RAIL[1], d)[0] - at(RAIL[0], d)[0]); h = RAIL[3]; x0 = at(RAIL[0], d)[0]; m = (1000 - 4 * 206 - 51) / 2; hh = h * L; B = [[px(x0 + (m + i * 223) / L, d), py(h - 16 / L, d), px(x0 + (m + i * 223 + 206) / L, d), py(h - (hh - 11) / L, d)] for i in range(4)]; json.dump(dict(size=[2560, 1440], sheet=BOX, free=[round(v, 4) for v in f], drawing=[.225, .12, .545, .62], text=[.565, .11, .77, .69], buttons=B), open(os.path.join(OUT, 'page.json'), 'w'), indent=1); print('areas', f, B, flush=True)


def close(b):
    """The eye of the page, but only this piece of its picture, as large as the new picture allows."""
    c = bpy.context.scene.camera.data; l, t, r, u = b; h = (u - t) * 9 / 16; w = max(r - l, h * W / H); mx, my = (l + r) / 2, (t + u) / 2; c.lens = 18 / (HALF * w); c.shift_x = (mx - .5) / w; c.shift_y = (.5 - my + .5 - LOW) * 9 / 16 / w


if __name__ == '__main__':
    s = grand(W, H, int(os.environ.get('SAMPLES', 48))); eye((0, 0, EYE), HALF, 1 - LOW, W, H); whole = WHAT in ('page', 'glow', 'flames'); light(1. if whole else 1.35)
    if True:
        for k in (('lamp',) if WHAT == 'flames' else ALL if whole else WHAT.split('+')): THINGS[k][0](); print(k, 'built', flush=True)
        '+' in WHAT or whole or close(tuple(float(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else THINGS[WHAT][1]); import desk; whole or WHAT == 'wood' or box(3.2, 1.7, .04, (0, 2.2, -.020), desk.principled('under')[0]); desk.principled('under'); setattr(bpy.data.materials['under'].node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', lin4('#20140d'))
    if whole: c = s.camera.data; c.dof.use_dof = True; c.dof.focus_distance = 1.93; c.dof.aperture_fstop = c.lens / 1000 / (2 * .0034); areas()
    if WHAT == 'page' and not os.environ.get('LIT'): [setattr(o, 'visible_camera', False) for o, *_ in FLAMES if o.name[:4] != 'glow']
    if WHAT == 'glow': s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.; [setattr(o, 'hide_render', True) for o in s.objects if o.type == 'LIGHT' and o.data.type != 'POINT']; bpy.data.materials['far'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 0.; [setattr(o, 'visible_camera', False) for o, *_ in FLAMES if o.name[:4] != 'glow']
    if WHAT == 'flames': flicker(s); sys.exit()
    snap(os.path.join(OUT, os.environ.get('NAME', WHAT) + '.png')); [os.remove(f) for f in TEMP]
