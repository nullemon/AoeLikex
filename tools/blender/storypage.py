"""The page on which every story is told: a sheet of old paper in a slim border, standing on a table in the terrace of a fort before sunrise, with arms, a lamp, a relief and coins round it. Drawings and words are set in by the game.

    W=960 H=540 SAMPLES=16 python3 tools/blender/storypage.py <outdir> rough            places, sizes and light, in plain shapes
    W=1200 H=1200 SAMPLES=96 python3 tools/blender/storypage.py <outdir> <thing>        one thing alone, on dark, in the light of the page
    W=2560 H=1440 ... <outdir> page                                                     all together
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
BOX = (.215, .06, .785, .755)                      # the paper in the picture: left, top, right, bottom


def light(k=1.):
    """The flame on the left, a sky before sunrise behind, and what the open side behind us gives: soft and weak."""
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); b.inputs[0].default_value = lin4('#7f93b4'); b.inputs[1].default_value = .10 * k
    def area(at_, to, size, e, c): l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e * k, size, lin(c); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at_; o.rotation_euler = (Vector(at_) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; return o
    area((-1.15, .55, 1.25), (.05, 2., .35), .7, 26, '#ffe2bd'); area((1.7, 3.3, 1.3), (.4, 1.9, .2), .9, 34, '#b4c6e6'); area((-1.9, 3.4, 1.1), (-.4, 1.9, .3), .8, 16, '#ffc9a0'); area((1.2, .3, 1.), (.5, 1.8, .2), 1.6, 7., '#d5d3d8')
    o = area((-.25, -.35, 2.3), (0, 1.7, .1), 2.4, 34, '#ffe9cf'); o.data.shape = 'RECTANGLE'; o.data.size_y = 1.7      # what steel and lacquer mirror
    l = bpy.data.lights.new('flame', 'POINT'); l.energy = 2.6 * k; l.color = lin('#ffae62'); l.shadow_soft_size = .012; o = bpy.data.objects.new('flame', l); s.collection.objects.link(o); x, y = at(*LAMP[:2]); o.location = (x, y - .05, LAMP[2] + .04)


LAMP = (.105, 1.80, .385)


def rough():
    from pavilion import simple
    pa, wo, st, gd, dk, re = simple('pa', '#d9c08f', .8), simple('wo', '#4a2c19', .5), simple('st', '#9aa0a4', .3, 1.), simple('gd', '#c08c3c', .35, 1.), simple('dk', '#1c1412', .35), simple('re', '#6a3a26', .6)
    a, t, b, c = BOX; x0, x1 = at(a, SHEET)[0], at(c, SHEET)[0]; z0, z1 = up(b, SHEET), up(t, SHEET); box(x1 - x0, .01, z1 - z0, ((x0 + x1) / 2, SHEET, (z0 + z1) / 2), pa); f = .016
    for q in ((x1 - x0 + 2 * f, .03, f, 0, z0 - f / 2), (x1 - x0 + 2 * f, .03, f, 0, z1 + f / 2), (f, .03, z1 - z0, x0 - f / 2, (z0 + z1) / 2), (f, .03, z1 - z0, x1 + f / 2, (z0 + z1) / 2)): box(*q[:3], (q[3], SHEET - .005, q[4]), wo)
    box(3., 1.6, .05, (0, 2.2, -.025), wo); box(1.0, .05, .075, (0, 1.88, .0375), re)
    for i in range(4): box(.16, .01, .045, ((i - 1.5) * .20, 1.853, .040), gd)
    x, y = at(.095, 2.16); loft([(0, .215, .215), (.02, .205, .205), (.05, .15, .15), (.07, .06, .06), (.072, .001, .001)], dk, None, (x, y, .25), (97, 0, 8), seg=48); [ball(.018, gd, None, (x + .075 * u, y - .07, .25 + .075 * v)) for u in (-1, 1) for v in (-1, 1)]
    x, y = at(LAMP[0], LAMP[1]); loft([(0, .06, .06), (.02, .05, .05), (.04, .014, .014), (.30, .012, .012), (.33, .06, .06), (.35, .065, .065), (.352, .001, .001)], gd, None, (x, y, 0), seg=32); ball(.012, simple('fl', '#ffffff', Emission_Color=lin4('#ffb050'), Emission_Strength=30.), None, (x, y - .05, LAMP[2] + .012), (1, 1, 2.4)).visible_shadow = False
    x, y = at(.895, 1.80); loft([(0, .175, .165), (.03, .15, .14), (.15, .128, .12), (.17, .128, .12), (.25, .11, .10), (.31, .06, .055), (.33, .012, .012), (.44, .002, .002)], st, None, (x, y, 0), seg=40)
    x, y = at(.90, 2.22); o = box(.30, .035, .36, (x, y, .31), re); o.rotation_euler = (R(-8), 0, R(-10))
    p = Vector((*at(.90, 1.50), .02)); q = Vector((*at(.30, 1.78), .012)); d = q - p; n = Vector((-d.y, d.x, 0)).normalized(); pts = [p + d * t_ - n * .11 * (t_ ** 2 - t_) * -1.6 for t_ in np.linspace(0, 1, 30)]; tube(pts, .016, st); tube([p, p - d.normalized() * .14], .017, gd); print('talwar', d.length)
    g = random.Random(4)
    for i in range(9): x, y = at(g.uniform(.13, .30), g.uniform(1.58, 1.74)); loft([(0, .014, .014), (.003, .014, .014), (.0031, .001, .001)], gd, None, (x, y, .001 + .003 * (i % 3)), seg=20)
    m = simple('sky', '#000000', Emission_Color=lin4('#c88a6a'), Emission_Strength=.5); box(30, .1, 14, (0, 22, 3), m); box(9, .1, 3, (-3, 20, -.3), simple('hill', '#23283a', 1.))
    box(4, .12, .30, (0, 3.6, .05), simple('wall', '#5b4a44', .9))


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


def inlaid(name, path, bright='#c3c7c8', dull='#4b433c', gold='#d9a441', scale=60., rough_=.2, wear=.62, ground=None):
    """Steel (or, with ground, lacquer) with gold laid in after the drawing at path; 'at' holds the place in it (0..1). The gold stands a hair above, is rubbed off where hands go, and dirt sits along its edge."""
    import desk; m, n, b = desk.principled(name)
    if not n: return m
    A = n.node('Attribute', 1, dict(attribute_name='at')); i = n.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); i.image.colorspace_settings.name = 'Non-Color'; i.interpolation = 'Cubic'; n.L.new(A, i.inputs[0]); g = n.xyz(i.outputs[0])[0]
    p = n.node('TexCoord', 3); f, h = n.noise(p, scale * .2, 6, .65, .5), n.noise(p, scale * 1.1, 5, .6); water_ = n.step(.44, .58, n.noise(n.vec('MULTIPLY', p, (1., 1., 2.6)), scale * 1.5, 7, .7, 2.2)); sc = desk.scratches(n, p, scale * 3.6, .7, .03); hollow = n.step(.507, .44, n.node('NewGeometry', 'Pointiness')); blued = n.step(.10, .20, g); edge = n.math('MULTIPLY', n.math('MULTIPLY', n.step(.28, .6, g), n.step(.95, .6, g)), .9)
    keep = n.math('MULTIPLY', n.step(.45, .55, g), n.step(wear + .26, wear + .06, n.math('ADD', n.math('MULTIPLY', h, .45), n.math('MULTIPLY', f, .55)))); dirt = n.math('MINIMUM', n.math('ADD', n.math('MULTIPLY', hollow, .9), n.math('ADD', n.math('MULTIPLY', n.step(.54, .78, f), .42), n.math('MULTIPLY', edge, .7))), 1.)
    base = n.mix(n.math('MULTIPLY', water_, .55), bright, tuple(q * .62 for q in lin(bright))) if not ground else n.mix(f, ground, tuple(q * 1.9 for q in lin(ground))); base = n.mix(n.math('MULTIPLY', blued, .9), base, '#141518'); c = n.mix(keep, n.mix(dirt, base, dull), n.mix(n.math('MULTIPLY', dirt, .7), gold, '#5e4015')); c = n.mix(n.math('MULTIPLY', sc, .3), c, bright if not ground else '#6b5848')
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('SUBTRACT', 1., n.math('MULTIPLY', dirt, .3)) if not ground else keep); n.put(b.inputs['Roughness'], n.math('ADD', rough_, n.math('ADD', n.math('MULTIPLY', dirt, .28), n.math('ADD', n.math('MULTIPLY', h, .14), n.math('MULTIPLY', sc, .15)))))
    desk.bump(n, b, n.math('ADD', n.math('MULTIPLY', keep, 1.), n.math('ADD', n.math('MULTIPLY', sc, -.5), n.math('MULTIPLY', h, .5))), .00035); return m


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
def dhal(at_, r=.235, back=-6., turn=14.):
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


# ------------------------------------------------------------------ one after the other, or all
def spot(x, d): return (*at(x, d), 0.)
THINGS = dict(helmet=(lambda: helmet(spot(.885, 1.80)), (.765, .20, 1.01, .985)),
    talwar=(lambda: talwar((*at(.79, 1.56), .058), (*at(.15, 1.82), .050)), (.10, .72, 1.0, 1.0)),
    dhal=(lambda: dhal((*at(.098, 1.955), .262)), (-.075, .16, .270, .86)))       # how it is built; where it stands in the picture (left, top, right, bottom)


def close(b):
    """The eye of the page, but only this piece of its picture, as large as the new picture allows."""
    c = bpy.context.scene.camera.data; l, t, r, u = b; h = (u - t) * 9 / 16; w = max(r - l, h * W / H); mx, my = (l + r) / 2, (t + u) / 2; c.lens = 18 / (HALF * w); c.shift_x = (mx - .5) / w; c.shift_y = (.5 - my + .5 - LOW) * 9 / 16 / w


if __name__ == '__main__':
    s = grand(W, H, int(os.environ.get('SAMPLES', 48))); eye((0, 0, EYE), HALF, 1 - LOW, W, H); light(1. if WHAT in ('rough', 'page') else 1.35)
    if WHAT == 'rough': rough()
    else:
        for k in WHAT.split('+'): THINGS[k][0](); print(k, 'built', flush=True)
        '+' in WHAT or close(tuple(float(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else THINGS[WHAT][1]); import desk; X = np.linspace(-1.6, 1.6, 2); box(3.2, 1.7, .04, (0, 2.2, -.020), desk.principled('under')[0]); bpy.data.materials['under'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin4('#20140d')
    snap(os.path.join(OUT, os.environ.get('NAME', WHAT) + '.png')); [os.remove(f) for f in TEMP]
