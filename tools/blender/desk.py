"""The low table of the start screen and what lies on it: old teak, a painted map on folded cotton paper, a horseman's helmet with a skirt of true rings, a sword, a lamp, pens and ink. All of it used and worn.
Called by pavilion.table(). Looked at alone with

    W=1280 H=720 SAMPLES=48 python3 tools/blender/desk.py <outdir> <name> [x,y,z,half,rise,turn,down]
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math, random
import numpy as np
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
import scipy.ndimage as nd
from core import joint, mesh, ball, rod, tube, loft, lin
from scenery import Nodes, lin4, surface

R = math.radians


# ------------------------------------------------------------------ materials
def principled(name):
    m = bpy.data.materials.get(name)
    if m: return m, None, None
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); return m, n, next(q for q in n.N if q.type == 'BSDF_PRINCIPLED')


def bump(n, b, h, d, k=1.): q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = d; q.inputs['Strength'].default_value = k; n.put(q.inputs['Height'], h); n.L.new(q.outputs[0], b.inputs['Normal'])


def scratches(n, p, scale, seed, thin=.035):
    """Fine lines in several directions that begin and end anywhere: 0..1."""
    out = 0.
    for i in range(4):
        a = seed + i * .83; x, y, z = n.xyz(p); u = n.math('ADD', n.math('MULTIPLY', x, math.cos(a)), n.math('MULTIPLY', n.math('ADD', y, z), math.sin(a))); v = n.math('SUBTRACT', n.math('MULTIPLY', n.math('ADD', y, z), math.cos(a)), n.math('MULTIPLY', x, math.sin(a))); q = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.comb(n.math('MULTIPLY', u, scale * .035), n.math('MULTIPLY', v, scale), seed + i * 3.), Scale=1., Randomness=1.)
        out = n.math('ADD', out, n.math('MULTIPLY', n.step(thin, 0., q), n.step(.52, .66, n.noise(p, scale * .10 + i, 3))))
    return n.math('MINIMUM', out, 1.)


def metal(name, bright, dull, rough=.24, scale=70.):
    """Metal that is handled: bright where hands and cloth reach, dull in the hollows, scratched, with finger marks."""
    m, n, b = principled(name)
    if not n: return m
    p = n.node('TexCoord', 3); hollow = n.step(.505, .44, n.node('NewGeometry', 'Pointiness')); f, g = n.noise(p, scale * .16, 6, .65, .5), n.noise(p, scale * .9, 4); sc = scratches(n, p, scale * 3.2, .4); dullness = n.math('MINIMUM', n.math('ADD', n.math('MULTIPLY', hollow, .9), n.math('MULTIPLY', n.step(.46, .72, f), .75)), 1.); c = n.mix(dullness, bright, dull); c = n.mix(n.math('MULTIPLY', sc, .35), c, bright)
    prints = n.node('TexWave', 0, dict(wave_type='RINGS'), Vector=n.vec('ADD', p, n.vec('SCALE', n.node('TexNoise', 1, None, Vector=p, Scale=scale * .2), k=.02)), Scale=scale * 6., Distortion=2.); spot = n.step(.60, .68, n.noise(p, scale * .35, 2)); r = n.math('ADD', rough, n.math('ADD', n.math('MULTIPLY', dullness, .30), n.math('ADD', n.math('MULTIPLY', g, .10), n.math('MULTIPLY', n.math('MULTIPLY', prints, spot), .10))))
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('SUBTRACT', 1., n.math('MULTIPLY', dullness, .22))); n.put(b.inputs['Roughness'], r); bump(n, b, n.math('ADD', n.math('MULTIPLY', sc, -1.), n.math('MULTIPLY', f, .8)), .0004); return m


def teak(name='teak'):
    """Boards that a century of elbows, cups and lamps have polished, cut and stained."""
    m, n, b = principled(name)
    if not n: return m
    at = n.node('Attribute', 1, dict(attribute_name='at')); x, y, k = n.xyz(at); w = n.noise(n.comb(n.math('MULTIPLY', x, 1.3), n.math('MULTIPLY', y, 5.), n.math('MULTIPLY', k, 9.)), 1., 3); ring = n.node('TexWave', 0, dict(bands_direction='Y'), Vector=n.comb(n.math('MULTIPLY', x, .35), n.math('ADD', y, n.math('MULTIPLY', w, .16)), n.math('MULTIPLY', k, 3.7)), Scale=11., Distortion=3.5, Detail=3.); fine = n.noise(n.comb(n.math('MULTIPLY', x, 12.), n.math('MULTIPLY', y, 420.), k), 1., 3, .7); pore = n.step(.60, .72, n.noise(n.comb(n.math('MULTIPLY', x, 40.), n.math('MULTIPLY', y, 900.), k), 1., 2)); g = n.noise(n.comb(x, y, k), 3.2, 6, .62, .5); p = n.comb(x, y, 0.)
    c = n.mix(ring, '#4a2c18', '#7a5030'); c = n.mix(n.math('MULTIPLY', fine, .55), c, '#2e1a0e'); c = n.vec('SCALE', c, k=n.math('ADD', .62, n.math('MULTIPLY', n.node('TexWhiteNoise', 0, dict(noise_dimensions='1D'), W=k), .55))); c = n.mix(n.math('MULTIPLY', pore, .6), c, '#160c07'); worn = n.step(.50, .70, g); c = n.mix(n.math('MULTIPLY', worn, .38), c, '#a07c58'); sc = scratches(n, p, 46., 1.1, .05); c = n.mix(n.math('MULTIPLY', sc, .5), c, '#b08a62'); stain = n.step(.60, .66, n.noise(p, 2.1, 6, .55, .3)); c = n.mix(n.math('MULTIPLY', stain, .5), c, '#1c100a')
    for u, v, r in ((-1.32, .36, .048), (-1.24, .45, .048), (.42, .12, .041)):      # rings left by lamps and cups
        d = n.vec('LENGTH', n.vec('SUBTRACT', p, (u, v, 0.))); e = n.math('MULTIPLY', n.math('EXPONENT', n.math('MULTIPLY', n.math('POWER', n.math('MULTIPLY', n.math('SUBTRACT', d, r), 420.), 2.), -1.)), n.step(.30, .6, n.noise(p, 22., 3))); c = n.mix(n.math('MULTIPLY', e, .75), c, '#120a06')
    edge = n.node('Attribute', 0, dict(attribute_name='col')); c = n.vec('MULTIPLY', c, edge); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('ADD', .46, n.math('ADD', n.math('MULTIPLY', worn, .22), n.math('ADD', n.math('MULTIPLY', fine, .16), n.math('MULTIPLY', sc, .2))))); b.inputs['Specular IOR Level'].default_value = .28; bump(n, b, n.math('SUBTRACT', n.math('MULTIPLY', fine, -.35), n.math('ADD', n.math('MULTIPLY', pore, .5), n.math('MULTIPLY', sc, .9))), .0011); return m


# ------------------------------------------------------------------ the map
def chart(path, coast, lanka, streams, spline, n=3400):
    """The land as a painter of the court would draw it on burnished paper: washes that pool at their edges, ink of uneven strength, hills in rows, forests, walled towns. No names and no borders."""
    lo0, lo1, la0, la1 = 60.5, 98.5, 4.2, 37.5; w, h = n, int(n * (la1 - la0) / (lo1 - lo0) * 1.02); k = n / 1700; P = lambda q: [((a - lo0) / (lo1 - lo0) * w, (la1 - b) / (la1 - la0) * h) for a, b in q]; g = random.Random(4); r = np.random.default_rng(6)
    def cloudy(cell, s): q = nd.gaussian_filter(r.standard_normal((h // cell + 2, w // cell + 2)), s); q /= q.std(); return np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.BICUBIC))
    c0, lk0 = np.array(P(spline(coast, 14).tolist())), np.array(P(spline(lanka + lanka[:1], 14).tolist())); rough = lambda q: (q + nd.gaussian_filter1d(r.standard_normal(q.shape), 1.6, axis=0) * 5 * k); c, lk = [tuple(q) for q in rough(c0)], [tuple(q) for q in rough(lk0)]
    La = Image.new('L', (w, h)); d = ImageDraw.Draw(La); d.polygon([(-9, c[0][1]), *c, (w + 9, c[-1][1]), (w + 9, -9), (-9, -9)], fill=255); d.polygon(lk, fill=255); L = np.array(La) > 0; out, ins = nd.distance_transform_edt(~L).astype(np.float32), nd.distance_transform_edt(L).astype(np.float32); st, st2 = cloudy(8, 9), cloudy(4, 3); paper = np.array((206, 182, 140), np.float32); a = np.ones((h, w, 3), np.float32) * paper; mul = lambda k_, col: a.__imul__(1 - np.clip(k_, 0, 1)[..., None] * (1 - np.array(col, np.float32) / 255))
    mul((~L) * (.62 + .16 * st + .06 * st2 + .35 * np.exp(-out / (13 * k)) ), (112, 146, 142)); mul(L * (.22 + .10 * st2 + .55 * np.exp(-ins / (15 * k))), (196, 150, 92)); mul(L * np.clip(.16 * cloudy(8, 22), 0, .3), (150, 156, 96))
    ink = Image.new('L', (w, h)); d = ImageDraw.Draw(ink); wash = Image.new('RGB', (w, h), (255, 255, 255)); dw = ImageDraw.Draw(wash)
    def stroke(pts, wd, dark=235):                                      # a brush line: thick and thin, now and then running dry
        ph = g.uniform(0, 6)
        for i, (p, q) in enumerate(zip(pts, pts[1:])): v = wd * k * (.62 + .38 * math.sin(i * .37 + ph) + .15 * math.sin(i * 1.3 + ph)); v = max(1., v); d.line((p, q), fill=int(dark * (.78 + .22 * math.sin(i * .21 + ph * 2))), width=max(1, round(v))); e = v / 2; d.ellipse((q[0] - e, q[1] - e, q[0] + e, q[1] + e), fill=int(dark * .9))
    stroke(c, 3.6); stroke(lk, 3.6)
    for _ in range(1500):                                              # waves in small groups
        x, y = g.uniform(0, w), g.uniform(h * .3, h); i, j = int(y), int(x)
        if out[i, j] > 34 * k and g.random() < .5: l = g.uniform(12, 26) * k; [stroke([(x + (t / 8 - .5) * l * 2 + e * 5 * k, y + e * 6 * k - abs(math.sin(t / 8 * math.pi * 2)) * 4 * k) for t in range(9)], .9, 105) for e in range(g.choice((1, 2, 3)))]
    for s in streams:
        l = P(spline(s, 12).tolist()); l = [(x + 5 * k * math.sin(i * .5) + g.uniform(-1, 1) * k, y + 4 * k * math.sin(i * .37 + 1)) for i, (x, y) in enumerate(l)]; m = len(l)
        for i in range(m - 1): dw.line(l[i:i + 2], fill=(74, 112, 124), width=int((2 + 7 * i / m) * k)); e = (1 + 3.5 * i / m) * k; dw.ellipse((l[i][0] - e, l[i][1] - e, l[i][0] + e, l[i][1] + e), fill=(74, 112, 124))
        for e in (-1, 1): stroke([(x, y + e * (1.4 + 3.7 * i / m) * k) for i, (x, y) in enumerate(l)], .8, 150)
    H = []
    for s, n_, z, col in (([(72, 36.4), (75, 34.6), (78, 32), (81, 30), (84.5, 28.5), (88, 27.9), (92, 28.1), (95.5, 28.6)], 80, 37, (188, 196, 200)), ([(73, 24.4), (75, 26.4), (76.6, 28)], 13, 16, (190, 140, 104)), ([(74, 22.6), (77.5, 22.9), (81, 23.4)], 18, 16, (176, 150, 104)), ([(73.6, 20), (74.1, 16.5), (75.3, 13), (77, 9.4)], 27, 16, (140, 150, 98)), ([(84.5, 20.2), (81.5, 18), (79, 14.5)], 15, 14, (170, 150, 104)), ([(94.4, 26.4), (93.6, 23.4), (94, 20)], 16, 16, (140, 150, 98)), ([(66.6, 32), (67.6, 28.5), (66.8, 26.6)], 15, 16, (196, 160, 116))):
        l = P(spline(s, 12).tolist()); H += [(l[int(i * (len(l) - 1) / (n_ - 1))], z, col) for i in range(n_)]
    for (x, y), z, col in sorted([((q[0] + g.uniform(-10, 10) * k, q[1] + g.uniform(-15, 15) * (z / 18) * k), z * g.uniform(.75, 1.25) * k, col) for q, z, col in H], key=lambda q: q[0][1]):
        t = g.uniform(-.25, .25); prof = [(x + z * (u / 9 - 1) * 1.05, y - z * 1.25 * math.exp(-((u / 9 - 1 - t) * 1.7) ** 2) * (1 + .10 * math.sin(u * 2.3 + x)) + z * .10) for u in range(19)]; d.polygon([*prof, (x, y + z * .2)], fill=0); dw.polygon([*prof, (x, y + z * .2)], fill=tuple(int(q + (255 - q) * .25) for q in col)); [dw.polygon([(prof[u][0], prof[u][1]), (prof[u + 1][0], prof[u + 1][1]), (prof[u + 1][0] - z * .1, y + z * .12), (prof[u][0] - z * .1, y + z * .12)], fill=tuple(int(q * (.92 - .02 * (u - 9))) for q in col)) for u in range(10, 17)]; stroke(prof, 1.5, 215)
        for _ in range(4): u = g.randrange(10, 17); p = prof[u]; stroke([p, (p[0] - z * .05, p[1] + (y - p[1]) * g.uniform(.3, .8))], .7, 130)
    for _ in range(900):                                               # woods: small round trees in clumps
        x, y = g.uniform(0, w), g.uniform(h * .15, h * .98); i, j = int(y), int(x)
        if L[i, j] and ins[i, j] > 26 * k and st[i, j] > .15:
            s = g.uniform(3.6, 6.8) * k; col = g.choice(((116, 128, 70), (134, 138, 78), (104, 116, 72))); [dw.ellipse((x + e * s * .8 - s * .7, y + f * s * .6 - s * .7, x + e * s * .8 + s * .7, y + f * s * .6 + s * .7), fill=col) for e, f in ((-1, 0), (1, 0), (0, -1))]; stroke([(x, y), (x + g.uniform(-1, 1) * k, y + s * 1.5)], 1., 190); stroke([(x + s * 1.4 * math.cos(q), y - s * .3 - s * 1.1 * math.sin(q)) for q in np.linspace(-.2, 3.3, 9)], .8, 170)
    for x, y in P(((77.2, 28.6), (85.1, 25.5), (74.6, 24.8), (76.4, 15.3), (79.1, 10.9), (75.9, 22.9), (80.3, 16.5), (73.9, 18.5), (82.4, 21.5), (74.3, 31.5), (91.7, 26.0), (72.6, 23.))):
        s = 15 * k * g.uniform(.8, 1.2); wall = [(x - s, y + s * .6), (x + s, y + s * .6), (x + s * .9, y - s * .3), (x - s * .9, y - s * .3)]; d.polygon(wall, fill=0); dw.polygon(wall, fill=(170, 84, 60)); stroke([*wall, wall[0]], 1.6)
        for u in (-.95, -.3, .35, 1.): d.rectangle((x + u * s - s * .2, y - s * .85, x + u * s + s * .2, y + s * .6), fill=0); dw.rectangle((x + u * s - s * .2, y - s * .85, x + u * s + s * .2, y + s * .6), fill=(188, 104, 72)); stroke([(x + u * s - s * .2, y + s * .6), (x + u * s - s * .2, y - s * .85), (x + u * s, y - s * 1.15), (x + u * s + s * .2, y - s * .85), (x + u * s + s * .2, y + s * .6)], 1.2)
    lay = np.array(wash.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1.2 * k)), np.float32) / 255; dens = np.clip(.80 + .14 * st + .10 * st2, .3, 1)[..., None]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ed = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) + 1.3 * k * st2; inside = (ed > 62 * k).astype(np.float32); a *= 1 - dens * (1 - lay) * inside[..., None]; I = nd.gaussian_filter(np.array(ink, np.float32) / 255, .55 * k) * inside; mul(I * (.80 + .10 * st2), (46, 30, 22))
    for q0, q1, col, s in ((13, 25, (140, 44, 32), .82), (33, 36, (60, 40, 28), .8), (39, 53, (56, 84, 98), .75), (56, 59, (60, 40, 28), .8)): mul(((ed > q0 * k) & (ed < q1 * k)) * (s + .10 * st), col)
    al = np.minimum(np.abs((xx if 1 else yy) / (26 * k) % 1 - .5), 1); flower = (np.hypot(((np.where(np.minimum(yy, h - yy) < np.minimum(xx, w - xx), xx, yy)) / (28 * k) % 1 - .5) * 28, ed / k - 46) < 4.2); mul(flower * .8, (214, 170, 90)); a[flower] = a[flower] * .4 + np.array((198, 160, 92)) * .6
    # age: rubbed creases, a tide mark, finger grease at the edges, foxing, losses of paint
    fold = np.zeros((h, w), np.float32)
    for t in (.25, .5, .75): fold = np.maximum(fold, np.exp(-((xx - t * w + 3 * k * st2) / (4.5 * k)) ** 2))
    fold = np.maximum(fold, np.exp(-((yy - .5 * h + 3 * k * st2) / (4.5 * k)) ** 2)); rub = np.clip(fold * (.75 + .45 * st2), 0, 1)[..., None]; a = a * (1 - rub * .75) + np.array((222, 205, 172)) * rub * .75; halo = np.zeros_like(fold)
    for t in (.25, .5, .75): halo += np.exp(-((xx - t * w) / (26 * k)) ** 2)
    mul(np.clip(halo * .16 + .30 * np.exp(-ed / (55 * k)) * (1 + .5 * st), 0, .6), (140, 104, 64)); dd = np.hypot(xx - .93 * w, (yy - .12 * h) * 1.2) + 26 * k * st; mul(np.exp(-((dd - 260 * k) / (4 * k)) ** 2) * .38 + (dd < 260 * k) * .08, (120, 84, 46)); loss = (st2 + .7 * cloudy(8, 5) > 3.75); a[loss] = a[loss] * .35 + np.array((214, 194, 156)) * .65
    for _ in range(90): x, y, s = g.uniform(0, w), g.uniform(0, h), g.uniform(1.2, 4) * k; i0, i1, j0, j1 = int(max(0, y - 4 * s)), int(y + 4 * s), int(max(0, x - 4 * s)), int(x + 4 * s); a[i0:i1, j0:j1] *= 1 - .28 * np.exp(-((xx[i0:i1, j0:j1] - x) ** 2 + (yy[i0:i1, j0:j1] - y) ** 2) / s / s)[..., None]
    fib = nd.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (.7, 5)) + nd.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (5, .7)); a *= (1 + .030 * fib / fib.std() + .03 * st)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(path); return w / h


def paper_mat(path):
    m, n, b = principled('map_paper'); i = n.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); at = n.node('Attribute', 1, dict(attribute_name='at')); n.L.new(at, i.inputs[0]); x, y, z = n.xyz(at); n.put(b.inputs['Base Color'], i.outputs[0]); f = n.noise(n.comb(x, y, 0.), 260., 4, .7); n.put(b.inputs['Roughness'], n.math('ADD', .62, n.math('MULTIPLY', n.noise(n.comb(x, y, 0.), 14., 4), .25))); bump(n, b, f, .0005)
    return m


def map_sheet(noisy, sm, x0, y0, w, h, turn, z, m):
    """Folded for years and opened again: each panel bows a little, the creases stand up, the corners curl, the edge is nibbled."""
    n, k = 420, 330; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); X, Y = (u - .5) * w, (v - .5) * h; pu, pv = (u * 4) % 1, (v * 2) % 1; cu, cv = np.floor(u * 4).astype(int).clip(0, 3), np.floor(v * 2).astype(int).clip(0, 1); g = np.random.default_rng(5); bow = g.uniform(.002, .008, (2, 4))[cv, cu]; ridge = lambda d, s: np.exp(-np.abs(d) / s); wander = .004 * noisy(X * 6, Y * 6, 1.4, 33, 3)
    Z = bow * np.sin(np.pi * pu) * np.sin(np.pi * pv); [Z.__iadd__(s * .011 * ridge((u - t + wander) * w, .010)) for t, s in ((.25, 1), (.5, .35), (.75, 1))]; Z += .009 * ridge((v - .5 + wander) * h, .010) + .0035 * noisy(X * 5, Y * 5, 1.1, 31, 4) + .0012 * noisy(X * 30, Y * 30, 1., 35, 3); cr = np.minimum(np.hypot(u * w, v * h), 9); 
    for a, b, s in ((0, 0, .055), (1, 0, .018), (1, 1, .06), (0, 1, .03)): Z += s * sm(.16, 0, np.hypot((u - a) * w, (v - b) * h)) ** 1.6
    e = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h); nib = .004 * noisy(X * 40, Y * 40, 1., 36, 3) * sm(.02, 0, e); X = X + nib * np.sign(X); Y = Y + nib * np.sign(Y); c, s = math.cos(R(turn)), math.sin(R(turn)); o = surface(x0 + X * c - Y * s, y0 + X * s + Y * c, z + np.maximum(Z, 0) + .0015, m); o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([u, v, 0 * u], -1).astype(np.float32).ravel()); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .0011; q.offset = 0; return o


# ------------------------------------------------------------------ the things
def board(x0, x1, y0, y1, zt, seed=1):
    """The top: six boards with open joints, rounded worn edges, dents and two butterfly keys; a moulded frame below."""
    g = random.Random(seed); m = teak(); cut = [0]; [cut.append(cut[-1] + g.uniform(.8, 1.3)) for _ in range(6)]; cut = [y0 + (y1 - y0) * c / cut[-1] for c in cut]; cx = (x0 + x1) / 2
    for i, (a, b) in enumerate(zip(cut, cut[1:])):
        b -= .0025; nu, r = 160, .011; us = np.linspace(x0, x1, nu); prof = [(a + r * (1 - math.sin(q)), zt - r * (1 - math.cos(q))) for q in np.linspace(math.pi / 2, 0, 6)][::1]; prof = [(a, zt - .055)] + [(a + r * (1 - math.cos(q)), zt - r * (1 - math.sin(q))) for q in np.linspace(0, math.pi / 2, 7)] + [(a + (b - a) * t, zt) for t in np.linspace(.1, .9, 12)] + [(b - r * (1 - math.cos(q)), zt - r * (1 - math.sin(q))) for q in np.linspace(math.pi / 2, 0, 7)] + [(b, zt - .055)]; Y = np.array([p[0] for p in prof])[:, None] * np.ones(nu); Z = np.array([p[1] for p in prof])[:, None] * np.ones(nu); X = np.ones(len(prof))[:, None] * us; rg = np.random.default_rng(i + 3); dent = nd.gaussian_filter(rg.standard_normal(X.shape), (1.2, 2.)); edge = np.exp(-(np.minimum(Y - a, b - Y)) / .012); Z = Z - np.clip(dent * 1.4 - .35, 0, 1) * .006 * edge + .0012 * math.sin(i * 2.2); cc = (1 + .55 * edge * np.clip(.4 + dent * 2, 0, 1))[..., None] * np.ones(3); cc *= np.where(Z < zt - .02, .55, 1.)[..., None]
        o = surface(X, Y, Z, m, cc); o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([X - cx + i * 2.7 * 0, Y - y0, 0 * X + i + .37], -1).astype(np.float32).ravel())
        for e in (x0, x1): mesh([(e, a, zt - .055), (e, b, zt - .055), (e, b - r, zt - .001), (e, a + r, zt - .001)], [(0, 1, 2, 3) if e == x1 else (3, 2, 1, 0)], m)


def ring_skirt(j, r, fall=.20, mat=None, pitch=.0078):
    """Mail of true rings: rows that lean to and fro, every ring through its four neighbours, hanging from the brim and spreading on the table, open at the face."""
    rows = int((fall + .10) / (pitch * .62)); V, F = [], []; nr, ns = 12, 5; R0, r0 = pitch * .56, pitch * .095
    def at(a, t):
        q = r * (1.0 + .16 * t + .85 * max(0, (t - .70) / .30) ** 1.35) * (1 + (.03 + .10 * t) * math.sin(a * 9 + 1) * min(1, max(0, (t - .05) / .5))); z = .172 - .24 * t + .02 * math.sin(a * 9 + 1) * t; lo = .006 + .009 * (1 + math.sin(a * 9 + 1)) * min(1, max(0, (1.05 - t) * 4)); z = lo + math.log1p(math.exp((z - lo) / .008)) * .008; return Vector((q * math.cos(a), q * .93 * math.sin(a), z))
    a0, a1 = .62, 2 * math.pi - .62; g = random.Random(2)
    for i in range(rows):
        t = (i + .5) / rows; ln = sum((at(a0 + (a1 - a0) * k / 60, t) - at(a0 + (a1 - a0) * (k + 1) / 60, t)).length for k in range(60)); n = int(ln / pitch)
        for k in range(n):
            a = a0 + (a1 - a0) * (k + (.5 if i % 2 else 0) + .25) / n; p = at(a, t); du = (at(a + .004, t) - p).normalized(); dv = (at(a, t + .004) - p).normalized(); nn = du.cross(dv).normalized(); tilt = (.55 if i % 2 else -.55) + g.uniform(-.12, .12); e1 = (du * math.cos(tilt) + nn * math.sin(tilt)); e2 = (dv + nn * g.uniform(-.1, .1)).normalized(); ax = e1.cross(e2).normalized(); b = len(V)
            if g.random() < .004: continue                              # a lost ring
            for u in range(nr):
                q = 2 * math.pi * u / nr; o = e1 * math.cos(q) + e2 * math.sin(q)
                for w in range(ns): s = 2 * math.pi * w / ns; V.append(p + o * (R0 + r0 * math.cos(s)) + ax * (r0 * math.sin(s)))
            F += [(b + u * ns + w, b + ((u + 1) % nr) * ns + w, b + ((u + 1) % nr) * ns + (w + 1) % ns, b + u * ns + (w + 1) % ns) for u in range(nr) for w in range(ns)]
    print('rings', len(F) // (nr * ns), flush=True); return mesh(V, F, mat or metal('mail_steel', '#6c6e70', '#2c231d', .42, 220.), j)


def helmet(at, k=1., turn=0.):
    """Steel helmet of a Rajput horseman: fluted and dented bowl, gilt bands half worn off, spike, sliding nose guard, two plume tubes with real feathers, padding inside, the skirt of rings."""
    st, gd = metal('steel_worn', '#aeb3b6', '#4a4038', .24, 55.), metal('gilt_worn', '#d6a24a', '#5a4526', .26, 90.); j = joint(None, at); j.rotation_euler = (0, 0, R(turn)); j.scale = (k,) * 3; r = .125; nu, nv = 240, 60; g = random.Random(8); dents = [(g.uniform(0, 6.28), g.uniform(.1, .8), g.uniform(.08, .2), g.uniform(.001, .0035)) for _ in range(16)]; v = []
    for i in range(nv):
        t = i / (nv - 1) * .985; q, z = r * math.cos(t * math.pi / 2) ** .72, r * 1.28 * math.sin(t * math.pi / 2) ** 1.05
        for u in range(nu): a = 2 * math.pi * u / nu; f = q * (1 + .026 * abs(math.sin(8 * a)) ** .8 * (1 - t) * min(1, t * 6)); f -= sum(d * math.exp(-((((a - b + math.pi) % 6.2832 - math.pi) / s) ** 2 + ((t - e) / s * 1.4) ** 2)) for b, e, s, d in dents); v.append((f * math.cos(a), f * .93 * math.sin(a), .17 + z))
    mesh(v, [(i * nu + a, i * nu + (a + 1) % nu, i * nu + nu + (a + 1) % nu, i * nu + nu + a) for i in range(nv - 1) for a in range(nu)], st, j)
    for z, w, q in ((.176, .008, r * 1.02), (.189, .0035, r * 1.022), (.203, .005, r * 1.018)): tube([(q * math.cos(a), q * .935 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 90)[:-1]], w, gd, j, closed=True, seg=10)
    for i in range(44): a = 2 * math.pi * i / 44; ball(.0042, gd, j, (r * 1.045 * math.cos(a), r * .965 * math.sin(a), .1955), seg=8)      # rivets
    loft([(0, .036, .036), (.006, .040, .040), (.012, .038, .038), (.02, .018, .018), (.028, .021, .021), (.034, .024, .024), (.045, .010, .010), (.13, .0058, .0058), (.152, .0012, .0012)], gd, j, (0, 0, .17 + r * 1.26), seg=28)
    rod((r * 1.05, 0, .335), (r * 1.15, 0, .06), .0052, gd, j); loft([(0, .004, .010), (.02, .004, .024), (.05, .004, .013), (.08, .004, .013), (.10, .004, .021), (.12, .002, .003)], gd, j, (r * 1.14, 0, .015), seg=20); loft([(0, .004, .006), (.02, .005, .024), (.04, .005, .015), (.055, .003, .002)], gd, j, (r * 1.04, 0, .32), seg=20); rod((r * 1.02, -.012, .245), (r * 1.10, -.012, .245), .004, gd, j); rod((r * 1.02, .012, .245), (r * 1.10, .012, .245), .004, gd, j)
    pl = feather_mat()
    for a in (.62, -.62):
        c, s = math.cos(a) * r, math.sin(a) * r * .95; rod((c, s, .215), (c * 1.07, s * 1.07, .33), .0072, gd, j, .010); ball(.0105, gd, j, (c * 1.02, s * 1.02, .245), seg=12)
        for _ in range(230):                                           # heron plumes: one fine curved barb after the other
            q = g.random(); b = g.gauss(0, .55); l = .10 * g.uniform(.6, 1.15); d = Vector((c * 1.07, s * 1.07, .328)); u = Vector((-.25 + .25 * math.cos(b * 2), .5 * math.sin(b * 2), 1.)).normalized(); e = Vector((-.8, .5 * math.sin(b * 3) + g.uniform(-.2, .2), -.55)); tube([tuple(d + u * l * w + e * l * w * w * .8) for w in (0, .3, .55, .8, 1.)], [.0008, .0007, .0006, .0004, .0001], pl, j, seg=4)
    ring_skirt(j, r); return j


def feather_mat():
    m, n, b = principled('plume_barbs')
    if n: b.inputs['Base Color'].default_value = lin4('#d5cbb8'); b.inputs['Roughness'].default_value = .7
    return m


def talwar(at, turn=0., L=.80):
    """Curved sword with a disc pommel, out of its scabbard: watered steel with a nicked edge, gilt hilt rubbed to the iron; the scabbard of madder leather beside it."""
    j = joint(None, at); j.rotation_euler = (0, 0, R(turn)); gd = metal('gilt_worn', '#d6a24a', '#5a4526', .26, 90.); cur = lambda t: (.09 + t * L, .11 * (t ** 2) * L / .8); g = random.Random(4); m, n, b = principled('wootz')
    if n: p = n.node('TexCoord', 3); q = n.noise(n.vec('MULTIPLY', p, (1., 3.2, 1.)), 95., 8, .72, 1.6); w = n.step(.46, .56, q); sc = scratches(n, p, 260., 2.); f = n.noise(p, 11., 5); n.put(b.inputs['Base Color'], n.mix(n.math('MULTIPLY', n.step(.58, .74, f), .5), n.mix(w, '#7f868b', '#b9bfc2'), '#4a3b30')); b.inputs['Metallic'].default_value = 1.; n.put(b.inputs['Roughness'], n.math('ADD', .17, n.math('ADD', n.math('MULTIPLY', w, .08), n.math('ADD', n.math('MULTIPLY', sc, .15), n.math('MULTIPLY', f, .12))))); bump(n, b, sc, -.0003)
    N, v = 220, []
    for i in range(N + 1):
        t = i / N; x, y = cur(t); w = .0185 * (1 - .15 * t) * (1 if t < .86 else math.sqrt(max(0, 1 - ((t - .86) / .14) ** 2))) + .0004; nick = .0011 * max(0, math.sin(i * 1.7) * math.sin(i * .31) - .62) * 3 + (.0028 if i in (131, 132, 162) else 0); v += [(x, y - w + nick, .0108), (x, y - w * .35, .0140), (x, y + w * .12, .0150), (x, y + w * .30, .0132), (x, y + w * .62, .0132), (x, y + w * .80, .0150), (x, y + w, .0140), (x, y + w, .0112), (x, y, .0085)]
    K = 9; mesh(v, [(i * K + a, i * K + (a + 1) % K, i * K + K + (a + 1) % K, i * K + K + a) for i in range(N) for a in range(K)], m, j, smooth=False)
    loft([(-.075, .010, .012), (-.045, .013, .017), (-.01, .0165, .0195), (.012, .0155, .018), (.03, .012, .015), (.07, .010, .013), (.09, .012, .02), (.13, .004, .013), (.15, .002, .004)], gd, j, (0, 0, .018), (0, 90, 0), seg=28); rod((.075, -.055, .018), (.075, .055, .018), .0068, gd, j); [ball(.0115, gd, j, (.075, e * .058, .018), seg=16) for e in (-1, 1)]
    loft([(0, .036, .036), (.0025, .038, .038), (.006, .036, .036), (.009, .022, .022), (.016, .014, .014), (.024, .006, .006), (.03, .001, .001)], gd, j, (-.074, 0, .036), (0, -90, 0), seg=40); q = [(.075 - .146 * w, .052 + .012 * math.sin(math.pi * w) - .036 * w ** 3, .018 + .012 * w) for w in np.linspace(0, 1, 14)]; tube(q, .0042, gd, j)
    m, n, b = principled('madder_leather')
    if n: p = n.node('TexCoord', 3); f, h = n.noise(p, 9., 6, .65), n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=p, Scale=420.); n.put(b.inputs['Base Color'], n.mix(n.step(.50, .74, f), '#561712', '#8a5038')); n.put(b.inputs['Roughness'], n.math('ADD', .42, n.math('MULTIPLY', f, .3))); bump(n, b, n.math('ADD', h, n.math('MULTIPLY', scratches(n, p, 180., 3.), -.4)), .0006)
    P = [(*cur(t), .016) for t in np.linspace(0, 1, 60)]; sec = lambda i: .0195 if i < 54 else .0195 * (1 - (i - 53) / 9); V = []
    for i, (x, y, z) in enumerate(P): V += [(x - .02 + 0 * q, y - .085 - .03 * i / 60 + sec(i) * math.cos(q) * 1.15, max(.0015, z + sec(i) * .62 * math.sin(q))) for q in np.linspace(0, 2 * math.pi, 21)[:-1]]
    mesh(V, [(i * 20 + a, i * 20 + (a + 1) % 20, i * 20 + 20 + (a + 1) % 20, i * 20 + 20 + a) for i in range(59) for a in range(20)], m, j)
    for i0, i1 in ((0, 3), (13, 15), (27, 29), (54, 59)): V = [(P[i][0] - .02, P[i][1] - .085 - .03 * i / 60 + sec(i) * 1.09 * math.cos(q) * 1.15, max(.0012, .016 + sec(i) * .70 * math.sin(q))) for i in range(i0, i1 + 1) for q in np.linspace(0, 2 * math.pi, 21)[:-1]]; mesh(V, [(i * 20 + a, i * 20 + (a + 1) % 20, i * 20 + 20 + (a + 1) % 20, i * 20 + 20 + a) for i in range(i1 - i0) for a in range(20)], gd, j)
    return j


def lamp(at, flame=None):
    """A small standing oil lamp of brass: oil in the bowl, a wick lying in the lip, soot, spilt oil round the foot."""
    x, y, z = at; m = metal('brass_worn', '#b98b45', '#4a3a24', .27, 60.); loft([(0, .050, .050), (.004, .056, .056), (.012, .054, .054), (.018, .034, .034), (.026, .016, .016), (.040, .012, .012), (.046, .019, .019), (.054, .019, .019), (.060, .011, .011), (.085, .012, .012), (.095, .026, .026), (.108, .055, .055), (.122, .078, .078), (.130, .084, .084), (.132, .080, .080), (.122, .066, .066), (.114, .040, .040), (.112, .002, .002)], m, loc=at, seg=56)
    o, n, b = principled('oil')
    if n: b.inputs['Base Color'].default_value = lin4('#6b4a12'); b.inputs['Roughness'].default_value = .04; b.inputs['Transmission Weight'].default_value = .6
    V = [(x, y, z + .1235)] + [(x + .069 * math.cos(q), y + .069 * math.sin(q), z + .1235) for q in np.linspace(0, 2 * math.pi, 49)[:-1]]; mesh(V, [(0, i + 1, (i + 1) % 48 + 1) for i in range(48)], o); c, n, b = principled('wick_burnt')
    if n: b.inputs['Base Color'].default_value = lin4('#1a120c'); b.inputs['Roughness'].default_value = 1.
    tube([(x + .03, y - .01, z + .125), (x + .01, y - .045, z + .127), (x - .002, y - .074, z + .134), (x - .006, y - .084, z + .142)], [.0042, .0042, .0045, .0025], c)


def writing(at, turn=0.):
    """What the last one here left behind: an ink pot with its lid beside it, two reed pens, a rolled letter tied with thread, a folded one under a seal of wax and a small knife."""
    j = joint(None, at); j.rotation_euler = (0, 0, R(turn)); br = metal('brass_worn', '#c9963f', '#4b3a20', .25, 60.); ink, n, b = principled('ink')
    if n: b.inputs['Base Color'].default_value = lin4('#0a0807'); b.inputs['Roughness'].default_value = .08
    loft([(0, .024, .024), (.004, .027, .027), (.022, .029, .029), (.034, .022, .022), (.038, .016, .016), (.044, .018, .018), (.0445, .015, .015), (.034, .014, .014)], br, j, seg=36); V = [(0, 0, .036)] + [(.0145 * math.cos(q), .0145 * math.sin(q), .036) for q in np.linspace(0, 6.283, 25)[:-1]]; mesh(V, [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)], ink, j); loft([(0, .018, .018), (.004, .019, .019), (.010, .012, .012), (.014, .004, .004), (.019, .006, .006), (.023, .001, .001)], br, j, (.055, -.022, 0), (8, 0, 0), seg=28)
    reed, n, b = principled('reed')
    if n: p = n.node('TexCoord', 3); f = n.noise(n.vec('MULTIPLY', p, (8., 90., 90.)), 1., 4); n.put(b.inputs['Base Color'], n.mix(f, '#6b4a26', '#b28c56')); b.inputs['Roughness'].default_value = .45
    for x, y, a, l in ((-.05, -.055, 24, .17), (-.03, -.085, 11, .155)):
        c, s = math.cos(R(a)), math.sin(R(a)); q = lambda t, z: (x + c * t * l, y + s * t * l, z); tube([q(0, .0045), q(.10, .0045), q(.36, .0052), q(.38, .0045), q(.72, .0050), q(.74, .0045), q(1, .0042)], [.0038, .0040, .0040, .0046, .0040, .0045, .0038], reed, j, seg=10); tube([q(-.10, .0022), q(-.05, .0034), q(0, .0045)], [.0008, .0024, .0038], ink, j, seg=8)
    pap, n, b = principled('letter')
    if n: p = n.node('TexCoord', 3); f = n.noise(p, 30., 6, .65); n.put(b.inputs['Base Color'], n.mix(f, '#a8906a', '#d8c6a0')); b.inputs['Roughness'].default_value = .85; bump(n, b, n.noise(p, 300., 3), .0004)
    N, V = 70, []                                                      # a scroll is a spiral, seen at its ends
    for i in range(N): q = i / N * 5.2 * 2 * math.pi; e = .006 + .0016 * q / 2 / math.pi * 1.6; V += [(-.21 + .0015 * math.sin(i), .05 + e * math.cos(q), .0148 + e * math.sin(q)), (.02 + .002 * math.sin(i * .7), .078 + e * math.cos(q), .0148 + e * math.sin(q))]
    o = mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N - 1)], pap, j); thread, n, b = principled('red_thread')
    if n: b.inputs['Base Color'].default_value = lin4('#7a1a16'); b.inputs['Roughness'].default_value = .9
    for t in (.42, .455, .47): tube([(-.21 + .23 * t + .002 * math.sin(q), .05 + .028 * t + .0152 * math.cos(q), .0148 + .0152 * math.sin(q)) for q in np.linspace(0, 6.283, 25)[:-1]], .0011, thread, j, closed=True, seg=6)
    tube([(-.10, .066, .030), (-.085, .045, .018), (-.08, .025, .002), (-.055, .012, .0014), (-.03, .018, .0014)], .0011, thread, j, seg=6); return j


def place(noisy, sm, coast, lanka, streams, spline, out, TALL, X, Y0, Y1, zt, wd, token=None, folk=None):
    """Everything on the table, for the wide and for the upright picture. token(at, name, size, material, turn) sets a small carved figure."""
    board(X - wd / 2, X + wd / 2, Y0, Y1, zt); f = os.path.join(out, '_chart%d.png' % os.getpid()); asp = chart(f, coast, lanka, streams, spline); w = 1.42 if not TALL else 1.02; cx, cy = (X - .16, (Y0 + Y1) / 2 - .02) if not TALL else (-.05, (Y0 + Y1) / 2); map_sheet(noisy, sm, cx, cy, w, w / asp, -4, zt, paper_mat(f)); L = lambda u, v: (cx + u * w / 2, cy + v * w / asp / 2, zt + .012); br = metal('brass_worn', '#c9963f', '#4b3a20', .25, 60.); iv, n, b = principled('old_ivory_wood')
    if n: p = n.node('TexCoord', 3); q = n.noise(p, 26., 5); n.put(b.inputs['Base Color'], n.mix(q, '#8c7048', '#d6c094')); b.inputs['Roughness'].default_value = .42; bump(n, b, n.noise(p, 120., 3), .0006)
    if token:
        for n_, u, v, k, c, t in (('elephant_walk_2', -.34, .34, .062, br, -30), ('elephant_walk_6', .10, .20, .062, br, 200), ('rajput_guard_0', -.42, -.05, .058, iv, 20), ('rajput_guard_0', -.18, -.38, .058, br, 60), ('rajput_guard_0', .26, .46, .058, iv, 190)): token(L(u, v), n_, k, c, t)
    for i, (u, v) in enumerate(((-.90, -.88), (.90, .84), (-.92, .84))): x, y, z = L(u, v); k = (1., 1.12, .9)[i]; loft([(h * k, a * k, a * k) for h, a in ((0, .038), (.003, .041), (.010, .041), (.014, .036), (.022, .026), (.030, .031), (.036, .031), (.044, .017), (.056, .013), (.062, .019), (.070, .019), (.078, .008), (.086, .001))], br, loc=(x, y, z + .001), seg=40)
    if not TALL: helmet((X + .98, Y0 + .86, zt), 1.15, -118); talwar((X + .30, Y0 + .17, zt), 7, .80); writing((X - 1.12, Y0 + .30, zt), 12)
    else: helmet((.60, Y0 + .92, zt), 1.05, -120); talwar((-.30, Y0 + .16, zt), 12, .72)
    return cx, cy


if __name__ == '__main__':
    import pavilion as PV; from scenery import grand, eye, snap
    v = [float(q) for q in sys.argv[3].split(',')] if len(sys.argv) > 3 else (0, 0, 1.75, .62, .5, 8, 21); grand(PV.W, PV.H, int(os.environ.get('SAMPLES', 48))); s = bpy.context.scene; s.cycles.max_bounces = 6; eye(v[:3], v[3], v[4], PV.W, PV.H); s.camera.rotation_euler = (R(90 - v[6]), 0, R(-v[5])); X, Y0, Y1, zt, wd = (.62, 2.02, 3.42, .80, 3.7) if not PV.TALL else (0, 1.75, 3.0, .62, 2.0)
    place(PV.noisy, PV.sm, PV.COAST, PV.LANKA, PV.STREAMS, PV.spline, PV.OUT, PV.TALL, X, Y0, Y1, zt, wd, PV.token); lamp((X - wd / 2 + .52, Y0 + .95, zt)); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); b.inputs[0].default_value = lin4('#93a4bd'); b.inputs[1].default_value = .32
    for at, to, size, e, c in (((-3.2, 7.5, 3.4), (.5, 2.7, .8), .5, 900, '#ffd9ae'), ((-.4, 9., 5.), (.5, 2.7, .8), 4., 260, '#a9bedd'), ((3., -1., 2.8), (.5, 2.7, .8), 2.5, 22, '#c9b49a')): l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e, size, lin(c); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler()
    snap(os.path.join(PV.OUT, sys.argv[2] + '.png'))
