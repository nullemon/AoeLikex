"""The river city of the start screen and of the end of the credits: a town that grew over centuries on the slope below a hill fort. Every house is worked out on its own: walls with real openings, party walls,
roof terraces with parapets, stair heads, washing, pots, cots, awnings, jali screens and hanging balconies; plaster that peels and runs. Built in the manner of Jodhpur, Bundi and the river front of Varanasi.
Used by pavilion.py and credits.py: city.build(height, CITY, CR, RIVER, COURSE, WIDE, night). Looked at alone with

    W=1280 H=720 SAMPLES=24 python3 tools/blender/city.py <outdir> <name> [day|dusk] [x,y,z,half,rise,turn]      one picture; the last word is another place for the eye
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math, random
import numpy as np
import bpy
from core import lin, ball, rod, tube, joint, mesh
import scenery as S
from scenery import Nodes, lin4, surface

PLASTER, MASON, WOOD, DARK, LAMP, CLOTH, CLAY, JALI, ROOF = range(9)      # materials of the town
L = lin
WASH = [('#cdbfa6', 3), ('#c2ae8e', 5), ('#c9a878', 4), ('#b98c62', 4), ('#b08a74', 2), ('#a3aeb0', 1), ('#8a9ea8', 1), ('#bfa28c', 3), ('#aa8e70', 4), ('#977760', 3)]      # old limewash, ochre, rose, indigo white, bare stone


NIGHT = [False]                                        # set by build(): is the town seen after dark


class Pile:
    """Quads by the hundred thousand: corners, a colour, a place on the wall (metres along, metres above its foot, metres below its top) and a material for each."""
    def __init__(s): s.P, s.C, s.U, s.M = [], [], [], []
    def add(s, P, C, U, M): s.P.append(P); s.C.append(C); s.U.append(U); s.M.append(M)
    def done(s, name, mats, wob=.05):
        P = np.concatenate(s.P); n = len(P); v = P.reshape(-1, 3); x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
        for k, a in ((.23, 1.), (.71, .55), (1.9, .22)): v[:, 0] += wob * a * np.sin(k * y + 1.7 * k * z + 2 * k); v[:, 1] += wob * a * np.sin(k * x * 1.1 + k * z * 1.3 + 5 * k); v[:, 2] += wob * a * .8 * np.sin(k * x + k * y * 1.2 + 9 * k)      # nothing old is quite straight
        me = bpy.data.meshes.new(name); me.vertices.add(n * 4); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32)); me.update(calc_edges=True)
        c = np.repeat(np.concatenate(s.C), 4, 0); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([c, np.ones((n * 4, 1))], 1).astype(np.float32).ravel()); me.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(s.U).astype(np.float32).ravel())
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate(s.M).astype(np.int32)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print(name, n, 'faces', flush=True); return o


class House:
    """One building in its own coordinates: x along the front, y into the hill, z up from the lane. set() puts it into the pile."""
    FACE = dict(front=0, right=1, back=2, left=3)
    def __init__(s, w, d, seed): s.w, s.d = w, d; s.g = random.Random(seed); s.q, s.c, s.u, s.m = [], [], [], []; s.people = []; s.trees = []
    def quad(s, p, c, m=PLASTER, u=None): s.q.append(p); s.c.append(c); s.m.append(m); s.u.append(u or [(p[i][0] + p[i][1], p[i][2], 9.) for i in range(4)])
    def on(s, f, a, z, n):
        """Point on face f: a metres along (seen from outside, left to right), height z, n metres out from the wall."""
        return ((a, -n, z), (s.w + n, a, z), (s.w - a, s.d + n, z), (-n, s.d - a, z))[f]
    def flat(s, f, a0, a1, z0, z1, n, c, m=PLASTER, top=99.): s.quad([s.on(f, a0, z0, n), s.on(f, a1, z0, n), s.on(f, a1, z1, n), s.on(f, a0, z1, n)], c, m, [(a0, z0, top - z0), (a1, z0, top - z0), (a1, z1, top - z1), (a0, z1, top - z1)])
    def slab(s, f, a0, a1, z0, z1, n0, n1, c, m=PLASTER, drop=0., top=99.):
        """A block standing out of face f from n0 to n1; drop: how much its outer edge hangs lower (eaves)."""
        A = lambda a, z, n: s.on(f, a, z, n); d = drop; U = lambda *q: [(a, z, top - z) for a, z in q]
        s.quad([A(a0, z0 - d, n1), A(a1, z0 - d, n1), A(a1, z1 - d, n1), A(a0, z1 - d, n1)], c, m, U((a0, z0), (a1, z0), (a1, z1), (a0, z1))); s.quad([A(a0, z1 - d, n1), A(a1, z1 - d, n1), A(a1, z1, n0), A(a0, z1, n0)], c, m); s.quad([A(a0, z0, n0), A(a1, z0, n0), A(a1, z0 - d, n1), A(a0, z0 - d, n1)], c, m)
        s.quad([A(a0, z0, n0), A(a0, z0 - d, n1), A(a0, z1 - d, n1), A(a0, z1, n0)], c, m); s.quad([A(a1, z0 - d, n1), A(a1, z0, n0), A(a1, z1, n0), A(a1, z1 - d, n1)], c, m)
    def box(s, x, y, z, w, d, h, c, m=PLASTER, turn=0., taper=1.):
        q, r = math.cos(turn), math.sin(turn); T = lambda a, b, k, e: (x + (a * w * q - b * d * r) / 2 * k, y + (a * w * r + b * d * q) / 2 * k, z + e * h); B = [T(a, b, 1, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; E = [T(a, b, taper, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): j = (i + 1) % 4; l = w if i % 2 == 0 else d; s.quad([B[i], B[j], E[j], E[i]], c, m, [(0, 0, h), (l, 0, h), (l, h, 0), (0, h, 0)])
        s.quad(E, c, m)
    def lathe(s, x, y, z, R_, c, m=PLASTER, seg=10, rib=0.):
        A = [2 * math.pi * k / seg for k in range(seg + 1)]
        for (z0, r0), (z1, r1) in zip(R_, R_[1:]):
            for k in range(seg): a, b = A[k], A[k + 1]; e = 1 + rib * (k % 2); f = 1 + rib * ((k + 1) % 2 if k + 1 < seg else 0); s.quad([(x + r0 * e * math.cos(a), y + r0 * e * math.sin(a), z + z0), (x + r0 * f * math.cos(b), y + r0 * f * math.sin(b), z + z0), (x + r1 * f * math.cos(b), y + r1 * f * math.sin(b), z + z1), (x + r1 * e * math.cos(a), y + r1 * e * math.sin(a), z + z1)], c, m, [(r0 * a, z0, 9), (r0 * b, z0, 9), (r1 * b, z1, 9), (r1 * a, z1, 9)])
    def tone(s, c, k=.12): e = 1 + s.g.uniform(-k, k); return tuple(min(1, q * e) for q in c)

    # -------------------------------------------------------------- openings
    def hole(s, f, a0, a1, z0, z1, o, c, top):
        """The wall cell a0..a1, z0..z1 with one opening o = (a, z, w, h, arch, filling) cut through it."""
        if not o: s.flat(f, a0, a1, z0, z1, 0, c, s.wm, top); return
        a, z, w, h, arch, fill = o; b, t = a + w, z + h; g = s.g; F = lambda *q: s.flat(f, *q, 0, c, s.wm, top)
        if a > a0: F(a0, a, z0, z1)
        if b < a1: F(b, a1, z0, z1)
        if z > z0: F(a, b, z0, z)
        k = .30; A = lambda u, v, n: s.on(f, u, v, n); r = tuple(q * .82 for q in c); rise = min(w * .55, h * .4) if arch else 0; n = 8 if arch else 1; arc = [(a, t)] if not arch else [(a + w * i / n, t - rise + rise * math.sin(math.pi * i / n) ** (.62 if arch == 1 else .85) * (1 - (.10 * abs(math.cos(math.pi * 3 * i / n)) if arch == 2 else 0))) for i in range(n + 1)]
        if arch:
            for (u0, v0), (u1, v1) in zip(arc, arc[1:]): s.quad([A(u0, v0, 0), A(u1, v1, 0), A(u1, z1, 0), A(u0, z1, 0)], c, s.wm, [(u0, v0, top - v0), (u1, v1, top - v1), (u1, z1, top - z1), (u0, z1, top - z1)]); s.quad([A(u0, v0, 0), A(u0, v0, -k), A(u1, v1, -k), A(u1, v1, 0)], r, s.wm)
        else: F(a, b, t, z1); s.quad([A(a, t, 0), A(a, t, -k), A(b, t, -k), A(b, t, 0)], r, s.wm)
        side = t - rise; s.quad([A(a, z, 0), A(a, z, -k), A(a, side, -k), A(a, side, 0)], r, s.wm); s.quad([A(b, z, -k), A(b, z, 0), A(b, side, 0), A(b, side, -k)], r, s.wm); s.quad([A(a, z, 0), A(b, z, 0), A(b, z, -k), A(a, z, -k)], s.tone(c), s.wm)
        wood = s.tone(g.choice((L('#3e2a1c'), L('#4b3a2a'), L('#2f4a50'), L('#5a3a22'), L('#46503c'))), .25)
        if fill == 'shut': m_ = (a + b) / 2; s.flat(f, a, m_ - .02, z, t, -k + .06, wood, WOOD); s.flat(f, m_ + .02, b, z, t, -k + .04, s.tone(wood), WOOD); s.flat(f, a, b, z, t, -k - .02, (.004, .003, .002), DARK)
        elif fill == 'jali': s.flat(f, a, b, z, t, -k + .12, s.tone(c, .08), JALI)
        elif fill == 'lit' and w > 1.15:                                   # a wide opening shows a dim room behind, with its lamp out of sight
            D_ = 1.9; c_ = tuple(q * .5 for q in c); [s.quad(q_, c_, s.wm) for q_ in ([A(a, z, -k), A(a, z, -D_), A(a, t, -D_), A(a, t, -k)], [A(b, z, -D_), A(b, z, -k), A(b, t, -k), A(b, t, -D_)], [A(a, t, -k), A(a, t, -D_), A(b, t, -D_), A(b, t, -k)], [A(a, z, -k), A(b, z, -k), A(b, z, -D_), A(a, z, -D_)])]
            nx, nz = 26, 18; warm = L('#ff9a48'); edge = lambda q: min(1., q / .16) ** .6
            for i in range(nx):                                        # the far wall, brightest round a lamp that stands low on the left, darker into the corners
                for j in range(nz): x_, y_ = (i + .5) / nx, (j + .5) / nz; e = (.05 + .52 * math.exp(-((x_ - .32) ** 2 / .055 + (y_ - .30) ** 2 / .085))) * (.45 + .55 * edge(min(x_, 1 - x_, 1 - y_))); s.flat(f, a + w * i / nx, a + w * (i + 1) / nx, z + h * j / nz, z + h * (j + 1) / nz, -D_, tuple(q * e for q in warm), LAMP)
            q_ = -k * .45; wd = L('#5a3f2b'); r_ = .035                 # a wooden frame with a post and a rail, and a cotton curtain drawn half aside
            for a0, a1, z0, z1 in ((a, b, z, z + .07), (a, b, t - .08, t), (a, a + .07, z, t), (b - .07, b, z, t), (a + w * .5 - r_, a + w * .5 + r_, z, t), (a, b, z + h * .70 - r_, z + h * .70 + r_)): s.slab(f, a0, a1, z0, z1, q_ - .07, q_, wd, WOOD)
            cl = L(('#a8763a', '#8c4a34', '#b7a27c')[int(a * 7 + z * 3) % 3]); n_ = 22; cw_ = w * .40; F_ = lambda i: q_ - .16 - .035 * math.sin(i * 1.9) - .015 * math.sin(i * .8)
            for i in range(n_): u0, u1 = b - .05 - cw_ * i / n_, b - .05 - cw_ * (i + 1) / n_; s.quad([A(u1, z + .05, F_(i + 1)), A(u0, z + .05, F_(i)), A(u0, t - .06, F_(i)), A(u1, t - .06, F_(i + 1))], tuple(q * (.75 + .25 * math.sin(i * 1.9 + 1)) for q in cl), CLOTH)
        elif fill == 'lit': e = g.uniform(.12, 1.) ** 2; s.flat(f, a, b, z, t, -k - .5, tuple(q * e for q in L(g.choice(('#ff9a48', '#ffb060', '#ff8a3a', '#ffc27c')))), LAMP); s.quad([A(a, z, -k), A(b, z, -k), A(b, z, -k - .5), A(a, z, -k - .5)], c, s.wm)
        elif NIGHT[0] and w > 1.15:                                      # after dark the eye still finds a trace of brown room in a wide opening: back wall, a post, a jar. No light of its own that would reach outside
            D_ = 1.7; nx, nz = 12, 9; br = L('#b07a4c'); p_ = .30 + .4 * ((a * 3.7 + z) % 1); cd = tuple(q * .3 for q in c); [s.quad(q_, cd, s.wm) for q_ in ([A(a, z, -k), A(a, z, -D_), A(a, t, -D_), A(a, t, -k)], [A(b, z, -D_), A(b, z, -k), A(b, t, -k), A(b, t, -D_)], [A(a, t, -k), A(a, t, -D_), A(b, t, -D_), A(b, t, -k)], [A(a, z, -k), A(b, z, -k), A(b, z, -D_), A(a, z, -D_)])]
            for i in range(nx):
                for j in range(nz): x_, y_ = (i + .5) / nx, (j + .5) / nz; e = .006 + .030 * math.exp(-((x_ - p_) ** 2 / .16 + (y_ - .25) ** 2 / .22)); s.flat(f, a + w * i / nx, a + w * (i + 1) / nx, z + h * j / nz, z + h * (j + 1) / nz, -D_, tuple(q * e for q in br), LAMP)
            u = a + w * (1 - p_); s.slab(f, u - .06, u + .06, z, t, -D_ + .35, -D_ + .47, tuple(q * .006 for q in br), LAMP); q_ = A(a + w * p_, z, -D_ + .5); s.lathe(q_[0], q_[1], q_[2], [(0, .09), (.12, .19), (.26, .20), (.36, .10), (.40, .12), (.40, 0)], tuple(q * .017 for q in L('#a8583a')), LAMP, 10)
        else: s.flat(f, a, b, z, t, -k - .02, (.006, .005, .004), DARK)
        if fill in ('open', 'lit', 'dark') and g.random() < .55:                       # leaves of a shutter standing open
            for u, e in ((a, -1), (b, 1)): o_ = g.uniform(.25, .95) * w / 2; q = g.uniform(.1, .9); v = [A(u, z + .03, .02), A(u + e * o_ * q, z + .03, o_ * (1 - q) + .03), A(u + e * o_ * q, t - rise * .5, o_ * (1 - q) + .03), A(u, t - rise * .5, .02)]; s.quad(v if e > 0 else v[::-1], wood, WOOD)
    def eave(s, f, a0, a1, z, out=.55, c=None):
        """A sloping stone eave on small brackets."""
        c = c or s.trim; s.slab(f, a0, a1, z, z + .09, 0, out, c, s.sm, .20)
        for i in range(max(2, int((a1 - a0) / .75))): u = a0 + (i + .5) * (a1 - a0) / max(2, int((a1 - a0) / .75)); s.slab(f, u - .05, u + .05, z - .32, z - .02, 0, out * .55, c, s.sm)
    def jharokha(s, f, a, z, w, h=2.1, roof=0):
        """A hanging balcony: stepped brackets, a parapet with panels, thin posts, three arches of dark air or lattice, a curved or domed roof."""
        n = .95; c = s.trim; A = a - w / 2; B = a + w / 2
        for i in range(3): s.slab(f, A + .12 + .0 * i, B - .12, z - .60 + .2 * i, z - .40 + .2 * i, 0, n * (.35 + .3 * i), s.tone(c, .05), s.sm)
        s.slab(f, A - .06, B + .06, z - .02, z + .08, 0, n + .08, c, s.sm); s.slab(f, A, B, z + .08, z + .80, 0, n, s.tone(c, .06), s.g.choice((s.sm, JALI))); s.slab(f, A + .1, B - .1, z + .8, z + h, 0, n - .16, (.012, .009, .007) if s.g.random() < .75 else s.tone(c), DARK if s.g.random() < .75 else JALI); k = max(2, round(w / .7))
        for i in range(k + 1): u = A + (B - A) * i / k; s.slab(f, u - .05, u + .05, z + .8, z + h, n - .1, n, c, s.sm)
        for u in (A, B): s.slab(f, u - .05, u + .05, z + .8, z + h, 0, .1, c, s.sm)
        s.slab(f, A - .05, B + .05, z + h - .25, z + h, n - .14, n, c, s.sm); s.slab(f, A - .3, B + .3, z + h, z + h + .08, 0, n + .32, s.tone(c, .05), s.sm, .16); y0 = z + h + .08; P = lambda u, v, zz: s.on(f, a + u * (w / 2 + .05), y0 + zz, (n + .02) * v); N = 8; cr = s.tone(s.cap, .1)
        if roof == 2: q = s.on(f, a, y0, n * .45); s.lathe(*q, [(0, w * .46), (.25, w * .47), (.6 * w * .55, w * .40), (w * .50, w * .20), (w * .58, .05), (w * .85, .02)], cr, s.sm, 10, -.05); return
        prof = lambda u: (.75 - .55 * abs(u) ** 2.2) if roof == 1 else .32
        for i in range(N): u, v = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; a_, b_ = prof(u), prof(v); s.quad([P(u, 1, a_ - .42), P(v, 1, b_ - .42), P(v, .25, b_), P(u, .25, a_)], cr, s.sm); s.quad([P(u, .25, a_), P(v, .25, b_), P(v, 0, b_), P(u, 0, a_)], cr, s.sm)

    # -------------------------------------------------------------- whole parts
    def wall(s, f, L_, z0, z1, c, top, kind='front', fl=0, night=0.):
        """One storey of one side."""
        g = s.g; h = z1 - z0; n = max(1, int(L_ / g.uniform(1.7, 2.5))); cw = L_ / n; door = g.randrange(n) if fl == 0 and kind == 'front' else -1; ws = s.win_w; row = g.random() < .22 and fl > 0
        for i in range(n):
            a0, a1 = i * cw, (i + 1) * cw; o = None; m = (a0 + a1) / 2 + g.uniform(-.3, .3) * min(1, max(0, cw - 1.2)); lift = g.uniform(-.18, .22)
            if i == door: w = min(cw - .3, g.uniform(1.1, 1.9)); o = (m - w / 2, z0 + .02, w, min(h - .5, 2.3), s.arch, g.choice(('shut', 'dark', 'dark', 'lit' if g.random() < night * 2 else 'dark')))
            elif kind == 'front' and fl == 0 and s.shop and cw > 1.5: w = cw - .45; o = (m - w / 2, z0 + .5, w, min(h - .9, 1.9), 0, 'lit' if g.random() < night * 2.4 else 'dark')
            elif g.random() < (.70 if kind == 'front' else .34): w = ws * g.uniform(.85, 1.15); hh = min(h - 1.3, (1.08 if fl else .62) * g.uniform(.75, 1.2)); w = min(w * g.choice((1., 1., .7)), cw - .3); fi = 'lit' if g.random() < night else g.choice(('shut', 'shut', 'dark', 'open', 'jali')); m = min(max(m, a0 + w / 2 + .1), a1 - w / 2 - .1); o = (m - w / 2, z0 + (.82 + lift if fl else 1.35), w, hh, s.arch if g.random() < .8 else 0, fi)
            s.hole(f, a0, a1, z0, z1, o, c, top)
            if o and i != door and g.random() < s.frames: a, z, w, hh = o[:4]; e = .10; [s.slab(f, *q, 0, .05, s.trim, s.sm) for q in ((a - e, a, z - e, z + hh + e), (a + w, a + w + e, z - e, z + hh + e), (a, a + w, z - e, z))]
            if o and g.random() < .30: s.eave(f, o[0] - .2, o[0] + o[2] + .2, min(z1 - .1, o[1] + o[3] + .16), .45)
            if o and i != door and o[5] in ('dark', 'open') and g.random() < .16: s.cloth(f, o[0] - .1, o[0] + o[2] + .1, o[1] + .15, .35)      # bedding or a sari over the sill
            if (i == door or (s.shop and fl == 0)) and kind == 'front' and g.random() < .45: s.awning(f, a0 + .1, a1 - .1, z0 + 2.55, g.uniform(1., 1.9))
    def cloth(s, f, a0, a1, z, out):
        c = s.tone(L(s.g.choice(('#8c2f24', '#b8862f', '#a9a08c', '#5a6f78', '#93453a', '#c9bfa6', '#6b2f3a', '#4d6350'))), .2); l = s.g.uniform(.6, 1.3); A = lambda u, v, n: s.on(f, u, v, n); k = 4
        for i in range(k): u, v = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k; e = lambda q: .06 * math.sin(q * 9); s.quad([A(u, z - l + e(u), .12 + e(u * 1.3)), A(v, z - l + e(v), .12 + e(v * 1.3)), A(v, z, .10), A(u, z, .10)], c, CLOTH)
    def awning(s, f, a0, a1, z, out):
        c = s.tone(L(s.g.choice(('#a89878', '#8a7a5c', '#8c3a2a', '#b5a67f', '#6f6a55', '#7c8a86'))), .2); A = lambda u, v, n: s.on(f, u, v, n); k = 5; dr = s.g.uniform(.3, .7)
        for i in range(k):
            for j in range(3): U = [a0 + (a1 - a0) * (i + e) / k for e in (0, 1)]; V = [(j + e) / 3 for e in (0, 1)]; Z = lambda u, v: z - dr * v - .14 * math.sin(math.pi * v) * (1 + .3 * math.sin(u * 7)) - .10 * math.sin(math.pi * (u - a0) / (a1 - a0)); s.quad([A(U[0], Z(U[0], V[1]), V[1] * out), A(U[1], Z(U[1], V[1]), V[1] * out), A(U[1], Z(U[1], V[0]), V[0] * out), A(U[0], Z(U[0], V[0]), V[0] * out)], c, CLOTH)
        for u in (a0 + .05, a1 - .05): p = s.on(f, u, 0, out); s.box(p[0], p[1], 0, .06, .06, z - dr, L('#4a3524'), WOOD)
    def chhatri(s, x, y, z, r, seg=8, c=None):
        """An open kiosk: plinth, posts with brackets, arches, a wide sloping eave, a low ribbed dome with a finial."""
        c = c or s.trim; s.lathe(x, y, z, [(0, r * 1.12), (.22, r * 1.12), (.22, 0)], c, s.sm, seg); h = r * 1.35 + .5
        for k in range(seg): a = 2 * math.pi * (k + .5) / seg; p = (x + r * .95 * math.cos(a), y + r * .95 * math.sin(a)); s.box(*p, z + .2, .16 + r * .03, .16 + r * .03, h, c, s.sm, a); b = 2 * math.pi * (k + 1.5) / seg; q = (x + r * .95 * math.cos(b), y + r * .95 * math.sin(b)); [s.quad([(p[0] + (q[0] - p[0]) * i / 4, p[1] + (q[1] - p[1]) * i / 4, z + .2 + h * (.72 + .22 * math.sin(math.pi * i / 4))), (p[0] + (q[0] - p[0]) * (i + 1) / 4, p[1] + (q[1] - p[1]) * (i + 1) / 4, z + .2 + h * (.72 + .22 * math.sin(math.pi * (i + 1) / 4))), (p[0] + (q[0] - p[0]) * (i + 1) / 4, p[1] + (q[1] - p[1]) * (i + 1) / 4, z + .2 + h), (p[0] + (q[0] - p[0]) * i / 4, p[1] + (q[1] - p[1]) * i / 4, z + .2 + h)], c, s.sm) for i in range(4)]
        t = z + .2 + h; s.lathe(x, y, t, [(.14, r * .9), (-.12, r * 1.5), (-.04, r * 1.52), (.22, r * .98), (.42, r * .96)], s.tone(c, .05), s.sm, seg * 2); s.lathe(x, y, t + .42, [(0, r * .92), (r * .16, r * .93), (r * .38, r * .80), (r * .56, r * .56), (r * .68, r * .28), (r * .73, r * .09), (r * .80, r * .12), (r * .86, r * .04), (r * 1.25, .02)], s.tone(s.cap, .08), s.sm, 20, -.035)
    def bangla(s, x, y, z, w, d, h, bays=5, c=None):
        """A pillared hall under a long roof whose ridge and eaves bend down at the ends."""
        c = c or s.trim; H = h * 1.15; s.box(x, y, z, w * .96, d * .96, .25, c, s.sm); s.box(x, y + d * .12, z + .2, w * .80, d * .40, H, tuple(q * .55 for q in c), s.sm)
        for i in range(bays + 1):
            u = x + (i / bays - .5) * w * .88
            for v in (-.42, .42): s.box(u, y + v * d, z + .2, .26, .26, H, c, s.sm)
            if i < bays:
                for j in range(6): a, b = (i + j / 6) / bays, (i + (j + 1) / 6) / bays; q = lambda t: z + .2 + H * (.66 + .28 * math.sin(math.pi * ((t * bays) % 1 if t * bays % 1 > 1e-6 else 0))); X = lambda t: x + (t - .5) * w * .88; qa, qb = z + .2 + H * (.66 + .28 * math.sin(math.pi * j / 6)), z + .2 + H * (.66 + .28 * math.sin(math.pi * (j + 1) / 6)); s.quad([(X(a), y - .42 * d - .06, qa), (X(b), y - .42 * d - .06, qb), (X(b), y - .42 * d - .06, z + .2 + H * 1.04), (X(a), y - .42 * d - .06, z + .2 + H * 1.04)], c, s.sm)
        N, K = 14, 8; f = lambda u, v: z + H + h * (.80 * (1 - abs(v) ** 1.25) * (1 - .22 * u * u) - .40 * abs(u) ** 2.4 + .42); cr = s.tone(s.cap, .05); p = lambda i, j, o=0.: (x + (2 * i / N - 1) * w / 2, y + (2 * j / K - 1) * d / 2, f(2 * i / N - 1, 2 * j / K - 1) - o)
        for i in range(N):
            for j in range(K): s.quad([p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], cr, s.sm); s.quad([p(i, j + 1, .3), p(i + 1, j + 1, .3), p(i + 1, j, .3), p(i, j, .3)], tuple(q * .7 for q in c), s.sm)
            for j in (0, K): s.quad([p(i, j, .3), p(i + 1, j, .3), p(i + 1, j), p(i, j)] if j == 0 else [p(i + 1, j, .3), p(i, j, .3), p(i, j), p(i + 1, j)], cr, s.sm)
        for i in (.26, .5, .74): u = 2 * i - 1; s.lathe(x + u * w / 2, y, f(u, 0) - .05, [(0, .16), (.18, .26), (.4, .20), (.52, .06), (.95, .02)], L('#a9803c'), CLAY, 8)
    def parapet(s, z, h, kind, c, sides=(0, 1, 2, 3), inset=0.):
        t = .22
        for f in sides:
            l = s.w if f % 2 == 0 else s.d; m = JALI if kind == 'jali' else s.wm; s.flat(f, 0, l, z, z + h, 0, c, m, z + h); s.quad([s.on(f, l, z, -t), s.on(f, 0, z, -t), s.on(f, 0, z + h, -t), s.on(f, l, z + h, -t)], s.tone(c), m, [(l, 0, h), (0, 0, h), (0, h, 0), (l, h, 0)]); s.slab(f, -.05, l + .05, z + h, z + h + .10, -t - .05, .07, s.trim, s.sm)
            if kind == 'merlon': n = max(2, int(l / .8)); [s.slab(f, (i + .22) * l / n, (i + .78) * l / n, z + h + .1, z + h + .55, -t, 0, s.tone(c, .08), s.wm) for i in range(n)]
    def clutter(s, z, busy=1.):
        """What people keep on their roofs."""
        g = s.g; w, d = s.w - .8, s.d - .8; at = lambda: (.4 + g.random() * w, .4 + g.random() * d)
        for _ in range(int(g.uniform(0, 5) * busy)): x, y = at(); r = g.uniform(.16, .34); s.lathe(x, y, z, [(0, r * .5), (r * .6, r), (r * 1.2, r * .85), (r * 1.5, r * .45), (r * 1.7, r * .55)], s.tone(L(g.choice(('#8a4a2c', '#a2603c', '#5a3626', '#9a8a70'))), .2), CLAY, 8)
        if g.random() < .30 * busy: x, y = at(); s.box(x, y, z + .38, 1.8, .85, .07, L('#b5a47e'), CLOTH, g.uniform(0, 3)); [s.box(x + a, y + b, z, .07, .07, .5, L('#4a3524'), WOOD) for a in (-.7, .7) for b in (-.3, .3)]
        if g.random() < .22 * busy: x, y = at(); s.box(x, y, z, g.uniform(.6, 1.4), g.uniform(.4, .9), g.uniform(.3, .8), s.tone(L('#6b5640'), .3), WOOD, g.uniform(0, 3))
        if g.random() < .42 * busy and s.w > 4:                      # a washing line from side to side
            y = g.uniform(.25, .75) * s.d; h = g.uniform(1.5, 2.0); x0, x1 = .35, s.w - .35; [s.box(x, y, z, .06, .06, h + .1, L('#4a3524'), WOOD) for x in (x0, x1)]; x = x0 + .3; sag = lambda q: h - .25 * math.sin(math.pi * (q - x0) / (x1 - x0)); s.quad([(x0, y, z + h), (x1, y, z + h), (x1, y, z + h + .02), (x0, y, z + h + .02)], L('#8a7a60'), WOOD)
            while x < x1 - .7:
                l, w_ = g.uniform(.7, 1.45), g.uniform(.6, 1.6); w_ = min(w_, x1 - .2 - x); c = s.tone(L(g.choice(('#cfc7b4', '#d8d2c2', '#a8342a', '#c08a2e', '#5b7384', '#8a4a5c', '#cfc7b4', '#5e7a5a', '#b9a98c'))), .15); k = 4; b = g.uniform(-.1, .22)
                for i in range(k): u, v = x + w_ * i / k, x + w_ * (i + 1) / k; e = lambda q: b + .07 * math.sin(q * 6); s.quad([(u, y - e(u), z + sag(u) - l), (v, y - e(v), z + sag(v) - l), (v, y, z + sag(v)), (u, y, z + sag(u))], c, CLOTH)
                x += w_ + g.uniform(.05, .7)
        if g.random() < .16 * busy:                                   # a mat or cloth on four poles for shade
            x, y = s.w * g.uniform(.3, .7), s.d * g.uniform(.3, .7); a, b, h = min(s.w * .3, 1.7), min(s.d * .25, 1.6), 2.1; c = s.tone(L(g.choice(('#a89878', '#8a7a5c', '#9c8b62', '#8f4334'))), .2); [s.box(x + e * a, y + f * b, z, .07, .07, h + .1 * f, L('#4a3524'), WOOD) for e in (-1, 1) for f in (-1, 1)]; q = lambda u, v: (x + u * a * 1.05, y + v * b * 1.05, z + h + .1 * v - .22 * (1 - u * u) * (1 - v * v) + .04 * math.sin(u * 5 + v * 3))
            for i in range(4):
                for j in range(4): U = lambda t: -1 + t / 2; s.quad([q(U(i), U(j)), q(U(i + 1), U(j)), q(U(i + 1), U(j + 1)), q(U(i), U(j + 1))], c, CLOTH)
        if g.random() < .30 * busy: s.people.append((*at(), z))

    def tiled(s, z):
        """A sloping roof of half-round clay tiles, patched and a little sunken, that hangs over the street; its gable is of earth."""
        g = s.g; w, d = s.w, s.d; rise = min(1.7, d * .26); base = L(g.choice(('#8a5238', '#7c4a34', '#965f42', '#6f4a38'))); back = d * g.choice((.5, 1.)); K, N = 9, max(6, int((w + .7) / .42)); f = lambda u, v: (-.35 + (w + .7) * u, -.75 + (back + .75) * v, z - .30 + (rise + .30) * v - .10 * math.sin(math.pi * u) * v - .05 * math.sin(math.pi * v))
        for j in range(K):
            for i in range(N):
                c = s.tone(base, .22); u0, u1, um = i / N, (i + 1) / N, (i + .5) / N; v0, v1 = j / K, (j + 1.1) / K; hi = lambda p, o: (p[0], p[1], p[2] + o); a, b, e, h = f(u0, v0), f(u1, v0), f(u1, min(1, v1)), f(u0, min(1, v1)); m0, m1 = hi(f(um, v0), .13), hi(f(um, min(1, v1)), .09); s.quad([hi(a, .05), m0, m1, h], c, CLAY); s.quad([m0, hi(b, .05), e, m1], tuple(q * .8 for q in c), CLAY)
        for i in range(int(w / .8) + 1): x = min(w, i * .8); s.slab(0, max(0, x - .05), x + .05, z - .42, z - .30, 0, .68, L('#4a3524'), WOOD, .18)
        for x in (0, w): s.quad([(x, 0, z), (x, back, z), (x, back, z + rise), (x, back * .02, z + .05)], s.tone(s.trim, .1), s.wm)
        if back < d:
            for j in range(5):
                for i in range(N): v = j / 5; q = lambda u, t: (-.35 + (w + .7) * u, back + (d + .4 - back) * t, z + rise - (rise + .2) * t); s.quad([q(i / N, v), q((i + 1) / N, v), q((i + 1) / N, v + .2), q(i / N, v + .2)], s.tone(base, .22), CLAY)
        else: s.quad([(w, d, z), (0, d, z), (0, d, z + rise), (w, d, z + rise)], s.trim, s.wm)

    def set(s, pile, at, turn, foot_down=7.):
        """Into the pile: at = where the left end of the front stands, turn = direction of the front."""
        q = np.array(s.q, float); c, r = math.cos(turn), math.sin(turn); x, y = q[..., 0].copy(), q[..., 1].copy(); q[..., 0] = at[0] + x * c - y * r; q[..., 1] = at[1] + x * r + y * c; q[..., 2] += at[2]; pile.add(q, np.array(s.c, float)[:, :3], np.array(s.u, float).reshape(-1, 3), np.array(s.m))
        T = lambda p: (at[0] + p[0] * c - p[1] * r, at[1] + p[0] * r + p[1] * c, at[2] + p[2]); return [T(p) for p in s.people]


def hut(w, d, seed, night=0.):
    """At the edge of the town: mud walls, a door, a thatch that sags and hangs over, a hearth, a fence of thorn."""
    s = House(w, d, seed); g = s.g; c = s.tone(L(g.choice(('#a07a58', '#b08c68', '#94694a', '#bda684'))), .1); s.wm = s.sm = PLASTER; s.trim = c; s.arch = 0; s.win_w = .5; s.frames = 0; s.shop = False; h = g.uniform(1.9, 2.4)
    for f in (0, 1, 3): s.wall(f, w if f == 0 else d, 0, h, c, h, 'front' if f == 0 else 'side', 0, night)
    [s.flat(f, 0, l, -5, 0, 0, tuple(q * .8 for q in c), MASON) for f, l in ((0, w), (1, d), (3, d))]; s.flat(2, 0, w, -2, h, 0, c); N, K = 12, 10; t = L(g.choice(('#8f7c58', '#7d6c50', '#a08a5c'))); rise = d * .42; p = lambda i, j, o=0.: (-.45 + (w + .9) * i / N, -.55 + (d + 1.1) * j / K, h - .25 + rise * (1 - abs(2 * j / K - 1) ** 1.15) * (1 - .10 * math.sin(math.pi * i / N)) + .05 * math.sin(i * 2.1 + j * 1.7 + seed) - o)
    for i in range(N):
        for j in range(K): s.quad([p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], s.tone(t, .16), CLAY)
        s.quad([p(i, 0, .28), p(i + 1, 0, .28), p(i + 1, 0), p(i, 0)], s.tone(tuple(q * .7 for q in t), .15), CLAY)
    for x in (-.02, w + .02): s.quad([(x, 0, h - .3), (x, d, h - .3), (x, d * .5, h + rise * .8), (x, d * .5, h + rise * .8)], tuple(q * .8 for q in c), PLASTER)
    for _ in range(g.randint(1, 4)): r = g.uniform(.15, .3); s.lathe(g.uniform(.2, w - .2), -g.uniform(.6, 1.6), 0, [(-.3, r * .5), (r * .6, r), (r * 1.2, r * .85), (r * 1.5, r * .45), (r * 1.7, r * .55)], s.tone(L('#8a4a2c'), .2), CLAY, 8)
    s.people.append((w * .5, -1.1, 0)); return s


def yard(w, d, seed, night=0.):
    """A walled court with rooms on two sides, a tree, a shed of mats against the wall."""
    s = House(w, d, seed); g = s.g; c = s.tone(pick(g), .1); s.wm, s.sm = PLASTER, PLASTER; s.trim = s.tone(c, .1); s.cap = c; s.arch = 1; s.win_w = .7; s.frames = .3; s.shop = False; h = g.uniform(1.9, 2.5); s.flat(0, 0, w, -7, 0, 0, tuple(q * .85 for q in c), MASON); s.wall(0, w, 0, h, c, h, 'front', 0, 0.); [s.flat(f, 0, d, -7, h, 0, c, PLASTER, h) for f in (1, 3)]; s.parapet(h, .1, 'plain', c, (0, 1, 3)); s.quad([(0, 0, .02), (w, 0, .02), (w, d, .02), (0, d, .02)], L('#a48a68'), ROOF)
    b = dwelling(w, d * .45, seed * 3 + 1, g.choice((1, 1, 2)), night); s.q += [[(p[0], p[1] + d * .55, p[2]) for p in q] for q in b.q]; s.c += b.c; s.u += b.u; s.m += b.m; s.people += [(p[0], p[1] + d * .55, p[2]) for p in b.people] + [(g.uniform(1, w - 1), d * .3, .03) for _ in range(g.randint(1, 3))]; s.clutter(.03, .8); s.trees.append((w * g.uniform(.25, .75), d * .3, 0, g.uniform(.3, .55))); return s


def pick(g, wash=None): W = wash or WASH; return L(g.choices([c for c, _ in W], [k for _, k in W])[0])


def dwelling(w, d, seed, floors, night=0., style=None, wash=None, sides=(0, 1, 3), crown=0):
    """A town house with its storeys, some of them drawn back into a terrace. style: None, 'haveli' (rich, carved), 'palace'. crown: bays of a pillared hall that stands on the uppermost roof."""
    s = House(w, d, seed); g = s.g; rich = style in ('haveli', 'palace'); c = s.tone(pick(g, wash), .14); s.wm = MASON if (g.random() < (.22 if not rich else .55)) else PLASTER; s.sm = MASON if rich else PLASTER; s.trim = s.tone(tuple(min(1, q * g.choice((1.08, 1.18, .85))) for q in c), .05) if g.random() < .7 else L('#b98f6e'); s.cap = tuple(min(1, q * 1.1) for q in c); s.arch = g.choice((0, 0, 1, 2) if not rich else (1, 2, 2)); s.win_w = g.uniform(.48, .82); s.frames = g.choice((.2, .5, .9)); s.shop = g.random() < .22 and not rich
    z = 0.; W0, D0 = s.w, s.d; s.slab(0, -.05, w + .05, -7., g.uniform(.15, .6), 0, g.uniform(.08, .5), s.tone(tuple(q * .8 for q in c)), MASON)                # footing on the slope
    [s.flat(f, 0, l, -7, 0, 0, tuple(q * .85 for q in c), MASON) for f, l in ((1, d), (3, d))]; hs = []; X0 = 0.
    for fl in range(floors):
        h = g.uniform(2.7, 3.4) * (1.12 if rich else 1.); top = z + h; cf = s.tone(c, .05) if g.random() < .75 else s.tone(pick(g, wash), .1)      # storeys were added and painted at different times
        for f in sides: s.wall(f, s.w if f % 2 == 0 else s.d, z, top, cf, top + .8, 'front' if f == 0 else 'side', fl, night)
        s.flat(2, 0, s.w, z, top, 0, cf, s.wm)
        if fl and g.random() < (.40 if not rich else .9): n = 1 if s.w < 6 else g.choice((1, 2, 3)); ro = g.choice((0, 1, 1, 1, 2)); [s.jharokha(0, s.w * (i + .5 + g.uniform(-.1, .1) * (n < 3)) / n, z + .35, min(s.w / n * .7, g.uniform(1.3, 2.2)), min(2.0, h - .7), ro) for i in range(n)]
        elif fl and g.random() < .36 and s.w > 3.2:                   # a wooden gallery along the whole storey
            o = 1.1; s.slab(0, .1, s.w - .1, z - .06, z + .06, 0, o, L('#5a4230'), WOOD); k = max(2, int(s.w / 1.3)); [s.slab(0, .15 + (s.w - .4) * i / k, .27 + (s.w - .4) * i / k, z, z + h - .45, o - .12, o, L('#4a3423'), WOOD) for i in range(k + 1)]; s.slab(0, .1, s.w - .1, z + .1, z + .85, o - .06, o - .02, L('#5a4230'), JALI if g.random() < .5 else WOOD); s.slab(0, 0, s.w, z + h - .42, z + h - .34, 0, o + .35, s.tone(L('#7a5a44')), CLAY, .35)
        if g.random() < .6: s.slab(0, 0, s.w, top - .10, top + .04, 0, .07, s.trim, s.sm)
        if g.random() < .42 or rich: s.eave(0, 0, s.w, top - .12, g.uniform(.45, .8))
        z = top; last = fl == floors - 1; tile = last and not rich and not crown and g.random() < .24; s.quad([(0, 0, z), (s.w, 0, z), (s.w, s.d, z), (0, s.d, z)], s.tone(L('#a08c74'), .15), ROOF)
        if tile: s.tiled(z); break
        ph = g.uniform(.45, 1.05); s.parapet(z, ph, g.choice(('plain', 'plain', 'plain', 'jali', 'merlon') if not rich else ('jali', 'merlon', 'jali')), s.tone(cf, .06), (0, 1, 2, 3))
        for _ in range(g.choice((0, 1, 1, 2))): a = g.uniform(.3, s.w - .3); s.slab(0, a - .05, a + .05, z + .05, z + .16, 0, .45, L('#8a7058'), CLAY, .05); s.flat(0, a - .14 - g.random() * .1, a + .12, z - g.uniform(1.5, 3.), z + .05, .012, tuple(q * .42 for q in cf), PLASTER, z)      # a spout and the stain below it
        if not last and not crown and s.w > 4 and g.random() < .55 and floors > 1:                   # the next storey is smaller; what is left becomes a terrace
            s.clutter(z, .9); cut = g.uniform(.2, .45); ax = g.random() < .55; o = (s.w * cut * g.choice((0, 1)), 0) if ax else (0, s.d * cut); q_ = House(s.w * (1 - cut) if ax else s.w, s.d if ax else s.d * (1 - cut), seed * 7 + fl); [setattr(q_, k, getattr(s, k)) for k in ('wm', 'sm', 'trim', 'cap', 'arch', 'win_w', 'frames')]; q_.shop = False; hs.append((s, X0)); q_.base = (o[0], o[1]); q_.up = s; s = q_; g = s.g; sides = (0, 1, 3)
    if tile: pass
    elif crown: [s.chhatri(x, y, z, 1.05) for x in (1.4, s.w - 1.4) for y in (1.4, s.d - 1.4)]; s.bangla(s.w / 2, s.d / 2, z, min(s.w * .80, 15), min(s.d * .48, 6.5), 2.6, crown)
    else: s.clutter(z, 1.5)
    if not crown and not tile and g.random() < .5 and s.w > 3.2:                                  # head of the stairs
        a, b, h = g.uniform(1.5, 2.2), g.uniform(1.6, 2.6), g.uniform(2., 2.5); x = g.choice((a / 2 + .1, s.w - a / 2 - .1)); y = s.d * g.uniform(.45, .8); cc = s.tone(c, .15); s.box(x, y, z, a, b, h, cc, s.wm); s.box(x, y, z + h, a + .3, b + .3, .12, s.trim, s.sm); s.quad([(x - .4, y - b / 2 - .02, z), (x + .4, y - b / 2 - .02, z), (x + .4, y - b / 2 - .02, z + 1.8), (x - .4, y - b / 2 - .02, z + 1.8)], (.01, .008, .006), DARK)
    if rich: [s.chhatri(x, y, z, g.uniform(.8, 1.2)) for x, y in ((1.3, 1.3), (s.w - 1.3, 1.3)) if s.w > 5 and g.random() < .45]
    while hasattr(s, 'up'):                                            # gather the drawn-back storeys into the first
        b, u = s.base, s.up; u.q += [[(p[0] + b[0], p[1] + b[1], p[2]) for p in q] for q in s.q]; u.c += s.c; u.u += s.u; u.m += s.m; u.people += [(p[0] + b[0], p[1] + b[1], p[2]) for p in s.people]; s = u
    return s


# ------------------------------------------------------------------ materials
def materials(night=False):
    def base(name):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); return m, n, b, n.node('Attribute', 0, dict(attribute_name='col')), n.node('Attribute', 1, dict(attribute_name='at')), n.node('NewGeometry', 0)
    def bump(n, b, h, d, k=1.): q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = d; q.inputs['Strength'].default_value = k; n.put(q.inputs['Height'], h); n.L.new(q.outputs[0], b.inputs['Normal'])
    def courses(n, at, w, h): q = n.N.new('ShaderNodeTexBrick'); n.put(q.inputs['Vector'], at); [n.put(q.inputs[k], v) for k, v in dict(Scale=1., Color1=lin4(.0), Color2=lin4(1.), Mortar=lin4(.5)).items()]; q.inputs['Brick Width'].default_value = w; q.inputs['Row Height'].default_value = h; q.inputs['Mortar Size'].default_value = .012 * h / .3; q.inputs['Mortar Smooth'].default_value = .4; q.inputs['Bias'].default_value = 0.; return q.outputs[0], q.outputs[1]
    def dirt(n, c, at, p, amount):
        """Black runs below the top edge, damp and mud at the foot, soot and patches everywhere."""
        u, v, t = n.xyz(at); run = n.noise(n.comb(n.math('MULTIPLY', u, 2.6), n.math('MULTIPLY', v, .22), n.xyz(p)[0]), 1., 4, .6); near = n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', t, 0.), -.55)); k = n.math('MULTIPLY', n.step(.38, .66, run), n.math('ADD', n.math('MULTIPLY', near, .95), .16)); c = n.mix(n.math('MULTIPLY', k, amount), c, '#2b231b')
        foot = n.math('MULTIPLY', n.step(1.5, .0, n.math('ADD', v, n.math('MULTIPLY', n.noise(p, 1.3, 3), 1.2))), n.step(-8., -6.9, v)); c = n.mix(n.math('MULTIPLY', foot, .55), c, '#4a3a2a'); g = n.noise(p, .45, 5, .62, .4); return n.mix(n.math('MULTIPLY', n.step(.50, .72, g), .42 * amount), c, '#6e5a46')
    M = []
    m, n, b, c, at, p = base('plaster'); f1, f2 = n.noise(p, 1.1, 6, .62, .5), n.noise(p, 7., 5, .65); c = n.vec('SCALE', c, k=n.math('ADD', .74, n.math('ADD', n.math('MULTIPLY', f1, .36), n.math('MULTIPLY', f2, .16)))); br, mo = courses(n, at, .30, .10); bare = n.step(.640, .665, n.math('ADD', n.noise(p, .55, 7, .66, .6), n.math('MULTIPLY', f2, .05))); wall_ = n.mix(mo, n.mix(br, '#77604a', '#948068'), '#a08d72'); wash = n.step(.47, .60, n.noise(n.vec('ADD', p, (31., 7., 3.)), .8, 6, .62)); c = n.mix(n.math('MULTIPLY', wash, .22), c, '#cdbfa8')
    c = n.mix(bare, c, wall_); c = dirt(n, c, at, p, .85); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], .93); bump(n, b, n.math('ADD', n.math('MULTIPLY', bare, -1.), n.math('MULTIPLY', f2, .35)), .035); M.append(m)
    m, n, b, c, at, p = base('mason'); br, mo = courses(n, n.vec('ADD', at, n.vec('SCALE', n.node('TexNoise', 1, None, Vector=p, Scale=.6), k=.16)), .74, .29); f2 = n.noise(p, 5., 6, .68); big = n.noise(p, .16, 4, .6); c = n.vec('SCALE', c, k=n.math('ADD', .55, n.math('ADD', n.math('MULTIPLY', br, .20), n.math('ADD', n.math('MULTIPLY', f2, .28), n.math('MULTIPLY', big, .32))))); c = n.mix(n.math('MULTIPLY', mo, n.math('MULTIPLY', n.step(.34, .66, n.noise(p, .9, 5)), .62)), c, '#4a382b'); c = dirt(n, c, at, p, .7); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], .92); bump(n, b, n.math('SUBTRACT', n.math('MULTIPLY', f2, .5), mo), .05); M.append(m)
    m, n, b, c, at, p = base('wood'); u, v, _ = n.xyz(at); gr = n.noise(n.comb(n.math('MULTIPLY', u, 14.), n.math('MULTIPLY', v, .8), 0.), 1., 4); n.put(b.inputs['Base Color'], n.vec('SCALE', c, k=n.math('ADD', .45, n.math('MULTIPLY', gr, 1.1)))); n.put(b.inputs['Roughness'], .8); M.append(m)
    m, n, b, c, at, p = base('dark'); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], 1.); M.append(m)
    m = bpy.data.materials.new('lamp_windows'); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); o = n.N.new('ShaderNodeOutputMaterial'); p = n.node('NewGeometry', 0); n.L.new(n.node('Emission', 0, None, Color=n.node('Attribute', 0, dict(attribute_name='col')), Strength=n.math('MULTIPLY', n.math('ADD', .25, n.noise(p, 1.6, 3)), .22 if night else 1.2)), o.inputs[0]); M.append(m)
    m, n, b, c, at, p = base('washing'); n.put(b.inputs['Base Color'], n.vec('SCALE', c, k=n.math('ADD', .6, n.math('MULTIPLY', n.noise(p, 5., 4), .7)))); n.put(b.inputs['Roughness'], 1.); tr = n.node('BsdfTranslucent', 0, None, Color=c); mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; n.L.new(b.outputs[0], mx.inputs[1]); n.L.new(tr, mx.inputs[2]); n.L.new(mx.outputs[0], next(q for q in n.N if q.type == 'OUTPUT_MATERIAL').inputs[0]); M.append(m)
    m, n, b, c, at, p = base('clay'); n.put(b.inputs['Base Color'], n.vec('SCALE', c, k=n.math('ADD', .55, n.math('MULTIPLY', n.noise(p, 6., 4), .8)))); n.put(b.inputs['Roughness'], .75); M.append(m)
    m, n, b, c, at, p = base('jali'); u, v, _ = n.xyz(at); q = n.node('TexVoronoi', 0, dict(voronoi_dimensions='2D'), Vector=n.comb(u, v, 0.), Scale=6.5, Randomness=0.); n.put(b.inputs['Base Color'], n.mix(n.step(.30, .36, q), (.008, .006, .005), n.vec('SCALE', c, k=n.math('ADD', .6, n.math('MULTIPLY', n.noise(p, 4., 4), .5))))); n.put(b.inputs['Roughness'], .9); M.append(m)
    m, n, b, c, at, p = base('roof'); f1, f2 = n.noise(p, .7, 6, .65), n.noise(p, 6., 4); n.put(b.inputs['Base Color'], n.mix(n.step(.42, .66, f1), n.vec('SCALE', c, k=n.math('ADD', .6, n.math('MULTIPLY', f2, .6))), '#5b4c3e')); n.put(b.inputs['Roughness'], .97); M.append(m)
    return M


# ------------------------------------------------------------------ the whole town
def rock(height, C, CR, qc, noisy, sm, fine=1.):
    """The cliff under the fort: beds that dip to one side, columns between upright joints, blocks that have fallen, scrub on the ledges."""
    na, nq = int(900 * fine), int(330 * fine); a = np.linspace(-math.pi + .15, .25, na); q0 = qc(a); t = np.linspace(0, 1, nq); A, T = np.meshgrid(a, t); Q = q0[None] + .20 * (1 - T) ** 1.5 - .055 * T; x, y = C[0] + CR * 1.12 * Q * np.cos(A), C[1] + CR * .95 * Q * np.sin(A); z = height(x, y, False); u = A * CR
    on = sm(.02, .16, T) * sm(1., .94, T); N = noisy; g = np.random.default_rng(12); bed = z + .13 * u + 2.2 * N(u, z, 46, 71, 3); edges = np.cumsum(g.choice((1.1, 1.6, 2.3, 3.4, 5.2), 80)) - 90 + bed.min() * 0; bed = bed - bed.min() - 90 + 2; k = np.clip(np.searchsorted(edges, bed), 0, 79); lo = edges[np.maximum(k - 1, 0)]; hi = edges[k]; f = np.clip((bed - lo) / np.maximum(hi - lo, .1), 0, 1)
    wide = g.uniform(2.2, 9., 80)[k]; us = u + g.uniform(0, 50, 80)[k] + 1.1 * N(u, bed, 9, 72, 3); c_ = np.floor(us / wide).astype(int); fu = us / wide - c_; R1 = g.normal(0, 1, (80, 256)); block = R1[k, c_ & 255]; crack = np.exp(-(np.minimum(fu, 1 - fu) * wide / .22) ** 2); seam = np.exp(-(np.minimum(f, 1 - f) * (hi - lo) / .20) ** 2); big = N(u, z * .35, 58, 73, 4); rid = 1 - 2 * np.abs(N(u, z * .5, 21, 79, 4)); mid = N(u, z, 5, 74, 5); small = N(u, z, 1.3, 75, 4); fall = sm(.45, .7, N(u, z, 26, 80, 3))
    out = on * (2.4 + 3.6 * big + 1.9 * rid + (.95 * block + .9 * g.normal(0, 1, 80)[k]) * (1 - .8 * fall) + .55 * mid * (1 + fall) + .22 * small - .9 * crack - .7 * seam); X, Y = x + np.cos(A) * out, y + np.sin(A) * out; Z = z + on * (.8 * mid * (.4 + fall) + .2 * small) - 1.6 * (1 - on)
    t_ = np.clip(.5 + .22 * R1[k, (c_ + 7) & 255] + .5 * N(u, bed * 2.5, 20, 76, 5), 0, 1)[..., None]; cc = np.array(L('#6f584a')) * (1 - t_) + np.array(L('#a58a74')) * t_; cc *= (1 - .55 * np.maximum(crack, seam) * on)[..., None] * (1 + .22 * small)[..., None]
    drk = sm(.15, .6, N(u, z * .10, 4.5, 77, 4))[..., None]; cc = cc * (1 - .5 * drk); steep = np.clip(np.abs(np.gradient(Z, axis=0)) / (np.hypot(np.gradient(X, axis=0), np.gradient(Y, axis=0)) + 1e-3), 0, 9); g = (sm(1.1, .4, steep) * sm(-.15, .3, N(X, Y, 6, 78)))[..., None]; cc = cc * (1 - g) + np.array(L('#5a6038')) * g
    m = S.weathered('cliff', '#ffffff', '#29201a', '#b9a28c', 2.4, .95, .9, True, 0, .35); surface(X, Y, Z, m, np.clip(cc, 0, 1)); P = [(X[i, j], Y[i, j], Z[i, j]) for i, j in zip(*np.nonzero((g[..., 0] > .5) & (np.random.default_rng(3).random(X.shape) < .006)))]; return P


def fort(pile, height, C, CR, qc, seed=3, night=0.):
    """Curtain walls of coursed red stone that rise from the cliff, half round bastions, and the palace inside: storeys drawn back into terraces."""
    g = random.Random(seed); hz = lambda x, y: float(height(np.array([x]), np.array([y]), False)[0]); at = lambda a, q: (C[0] + CR * 1.12 * q * math.cos(a), C[1] + CR * .95 * q * math.sin(a)); A = np.linspace(-math.pi - .1, .3, 15); P = [at(a, float(qc(np.array([a]))[0]) - .045 + g.uniform(-.012, .012)) for a in A]; RED_ = ('#9c745a', '#8c6650', '#ab8465', '#86604c', '#a3785c'); top0 = hz(*C); ppl = []
    for i, (p, q) in enumerate(zip(P, P[1:])):
        l = math.dist(p, q); an = math.atan2(q[1] - p[1], q[0] - p[0]); h = g.uniform(4.5, 10); base = top0 - 13; s = House(l, 3., 100 + i); s.wm = s.sm = MASON; c = s.tone(L(g.choice(RED_)), .08); s.trim = s.tone(c, .1); s.cap = c; H = 13 + h; n = 9; k = 5
        for u in range(k):                                             # the wall leans back a little on its way up
            z0, z1 = H * u / k, H * (u + 1) / k; o0, o1 = 2.2 * (1 - u / k) ** 1.5, 2.2 * (1 - (u + 1) / k) ** 1.5; s.quad([(0, -o0, z0), (l, -o0, z0), (l, -o1, z1), (0, -o1, z1)], s.tone(c, .05), MASON, [(0, z0, H - z0), (l, z0, H - z0), (l, z1, H - z1), (0, z1, H - z1)])
        s.slab(0, 0, l, H - .9, H - .65, 0, .35, s.trim, MASON); [s.slab(0, u + .1, u + .35, H - 1.5, H - .9, 0, .3, s.trim, MASON) for u in np.arange(.4, l - .4, 1.15)]; s.slab(0, 0, l, H - .65, H + .9, -.5, .32, c, MASON, top=H + .9)
        m = int(l / 1.5)
        for j in range(m):                                             # merlons with rounded heads, some broken
            if g.random() < .06: continue
            u, w = (j + .5) * l / m, 1.02; ht = 1.35 * g.uniform(.9, 1.05); c_ = s.tone(c, .08); s.slab(0, u - w / 2, u + w / 2, H + .9, H + .9 + ht * .6, -.45, .25, c_, MASON); s.slab(0, u - w * .36, u + w * .36, H + .9 + ht * .6, H + .9 + ht * .85, -.45, .25, c_, MASON); s.slab(0, u - w * .17, u + w * .17, H + .9 + ht * .85, H + .9 + ht, -.45, .25, c_, MASON); s.flat(0, u - .07, u + .07, H + 1.05, H + 1.6, .262, (.01, .008, .006), DARK)
        s.set(pile, (*p, base), an)
        r = g.choice((3., 4.2, 5.5, 7.4)) * g.uniform(.9, 1.1); hh = 13 + h + g.choice((-.5, 1.5, 3., 7.)) * g.uniform(.8, 1.2); t = House(1, 1, 200 + i); t.wm = t.sm = MASON; t.trim = t.cap = c = t.tone(L(g.choice(RED_)), .08); t.lathe(0, 0, 0, [(0, r * 1.32), (hh * .3, r * 1.14), (hh * .65, r * 1.03), (hh - 2., r), (hh - 1.9, r * 1.07), (hh - 1.6, r * 1.07), (hh - 1.5, r * 1.02), (hh, r * 1.02), (hh, r * .9), (hh - 1, r * .9), (hh - 1, 0)], c, MASON, 28); n = int(2 * math.pi * r / 1.6)
        for j in range(n): a = 2 * math.pi * j / n; c_ = t.tone(c, .08); [t.box(r * .97 * math.cos(a), r * .97 * math.sin(a), hh + z_, .5, w_, hq, c_, MASON, a) for z_, w_, hq in ((0, 1., .8), (.8, .72, .35), (1.15, .35, .25)) if g.random() > .04]
        k_ = g.random(); t.cap = L('#c9b697'); k_ < .35 and t.chhatri(0, 0, hh - 1, min(2.6, r * .45), g.choice((6, 8)))
        t.set(pile, (*p, base), g.uniform(0, 1))
    # the palace: blocks of different age against each other, the highest at the back
    W_ = [('#b08a68', 4), ('#c6a884', 3), ('#9c705a', 3), ('#d0bea0', 3)]; z = top0 + 1.; yf = lambda x: -.455 * CR * .95 * math.sqrt(max(.05, 1 - (x / (.455 * CR * 1.12)) ** 2)) + 5; x = -66.
    while x < 64:                                                      # the first rank stands on the wall itself, the others climb behind it
        w = g.uniform(9, 24); mid = 1 - abs(x + w / 2 + 6) / 75; an = math.atan2(yf(x + w) - yf(x), w); fl = max(2, round(1.5 + 4.2 * mid + g.uniform(-1.2, 1.2))); s = dwelling(w, 13, int(900 + x * 7), fl, night * .7, 'palace', W_); ppl += s.set(pile, (C[0] + x, C[1] + yf(x) + g.uniform(0, 3.5), z + g.uniform(-1, 2)), an); x += w * g.choice((1., 1., 1.15))
    for x, w, d, fl, back, cr in ((-40, 22, 16, 6, 16, 0), (-16, 30, 18, 8, 17, 5), (17, 24, 17, 6, 16, 0), (-4, 22, 18, 10, 33, 5), (-30, 20, 16, 8, 31, 3), (38, 18, 15, 5, 17, 0), (20, 20, 16, 8, 32, 3)): s = dwelling(w, d, int(1900 + x * 7), fl, night * .7, 'palace', W_, crown=cr); ppl += s.set(pile, (C[0] + x, C[1] + yf(x + w / 2) + back, z), g.uniform(-.06, .06))
    return ppl


def build(height, C, CR, RIVER, COURSE, WIDE, qc, noisy, sm, night=0., lod=1.):
    """Everything between the water and the top of the hill. Returns places for people (x, y, z) and trees."""
    NIGHT[0] = night > 0
    from scipy.spatial import cKDTree
    pile = Pile(); g = random.Random(11); KT = cKDTree(COURSE[:, :2]); ppl, trees = [], []; Q = np.linspace(.40, 1.45, 420); eye_a = math.atan2(-C[1], -C[0]); AA = np.linspace(eye_a - 1.9, eye_a + 1.9, 900); X = C[0] + CR * 1.12 * Q[:, None] * np.cos(AA), C[1] + CR * .95 * Q[:, None] * np.sin(AA); Zg = height(X[0], X[1], False); Dg = KT.query(np.stack([X[0].ravel(), X[1].ravel()], 1))[0].reshape(Zg.shape); qcl = qc(AA); n = 0
    lanes = sorted(g.uniform(AA[0], AA[-1]) for _ in range(17)); lvl = RIVER + 5.2; row = 0
    while lvl < RIVER + 50:
        q = np.full(len(AA), np.nan)
        for j in range(len(AA)): k = np.nonzero(Zg[:, j] >= lvl)[0]; q[j] = Q[k[-1]] if len(k) else np.nan
        q = np.where(q < qcl + .075, np.nan, q); q = np.where(np.isfinite(q), q + .010 * np.sin(AA * 23 + row * 2.1) + .006 * np.sin(AA * 61 + row), q); px, py = C[0] + CR * 1.12 * q * np.cos(AA), C[1] + CR * .95 * q * np.sin(AA); i = 0
        while i < len(AA) - 2:
            if not np.isfinite(q[i]): i += 1; continue
            a = AA[i]; w = g.choice((g.uniform(3.2, 5.), g.uniform(4.5, 7.5), g.uniform(7, 11))); rich = g.random() < .07 and w > 6; w = g.uniform(10, 15) if rich else w; j = i
            while j < len(AA) - 1 and np.isfinite(q[j + 1]) and math.hypot(px[j] - px[i], py[j] - py[i]) < w: j += 1
            L_ = math.hypot(px[j] - px[i], py[j] - py[i])
            if L_ < w * .8: i = j + 1; continue
            gap = any(AA[i] < b + .035 * math.sin(row * .9 + b * 5) < AA[j] for b in lanes); d2 = KT.query((px[i], py[i]))[0] - WIDE; f = noisy(np.array([px[i]]), np.array([py[i]]), 60, 41, 3)[0]
            if gap or d2 < 26 or g.random() < .045 + .16 * max(0, q[i] - 1.02):
                if d2 > 26 and g.random() < .75: m = (i + j) // 2; trees.append((px[m] + g.uniform(-1, 1), py[m] + g.uniform(-1, 1), lvl + .5, g.uniform(.45, .95)))
                i = j if not gap else i + max(1, int((j - i) * .45)); continue
            fl = max(1, min(4, round(g.gauss(1.95 - 1.1 * max(0, q[i] - 1.0) / .2 + .5 * f, .85)))) + (1 if rich else 0); edge_ = q[i] > 1.06 or abs(AA[i] - eye_a) > 1.2; kind = 'hut' if edge_ and g.random() < .55 else 'yard' if not rich and L_ > 5 and g.random() < .13 else None; d = g.uniform(7, 11); wash = [(c, k * (1 + 2.2 * max(0, f * (1 if e in (2, 3, 7) else -1 if e in (5, 6, 0) else 0)))) for e, (c, k) in enumerate(WASH)]; s = hut(min(L_, 6.5) * .85, g.uniform(3.6, 4.8), 4000 + n, night) if kind == 'hut' else yard(L_ + .02, d, 4000 + n, night) if kind == 'yard' else dwelling(L_ + .02, d, 4000 + n, fl, night, 'haveli' if rich else None, wash); an = math.atan2(py[j] - py[i], px[j] - px[i]); set_ = g.choice((0, 0, 0, g.uniform(-1.2, 1.6)))
            p = (px[i] - math.sin(an) * set_, py[i] + math.cos(an) * set_, lvl + g.uniform(-.5, .7)); t_ = an + g.uniform(-.05, .05); ppl += s.set(pile, p, t_); trees += [(p[0] + a_ * math.cos(t_) - b_ * math.sin(t_), p[1] + a_ * math.sin(t_) + b_ * math.cos(t_), p[2] + c_, k_) for a_, b_, c_, k_ in s.trees]; n += 1; i = j
        lvl += g.uniform(3.1, 4.3); row += 1
    print('houses', n, flush=True); ppl += fort(pile, height, C, CR, qc, 3, night); ppl += ghats(pile, height, RIVER, COURSE, WIDE, sm, night, trees); pile.done('town', materials(night > .05)); trees += [(x, y, z - .2, g.uniform(.10, .26)) for x, y, z in rock(height, C, CR, qc, noisy, sm, lod)]; return ppl, trees


SECTIONS = []                                       # flights of the river front as built: (left end, direction, length, how far the lowest step stands back, steps, rise, tread)


def ghats(pile, height, RIVER, COURSE, WIDE, sm, night, trees):
    """The river front: flights of stone steps of different age and width, broken by platforms and bastions, high plinth walls behind them, tall houses above."""
    g = random.Random(21); ppl = []; T = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(COURSE[:, :2], axis=0).T))]); at = lambda t: np.array([np.interp(t, T, COURSE[:, 0]), np.interp(t, T, COURSE[:, 1])]); i0 = T[np.argmin(np.abs(COURSE[:, 1] - 300) + 1e3 * (COURSE[:, 0] > 120))]; t = i0; k = 0
    while t < i0 + 330:
        l = g.uniform(13, 30); p, q = at(t), at(t + l); d = (q - p) / np.hypot(*(q - p)); nrm = np.array((d[1], -d[0])); hw = WIDE + 40 * float(sm(500, 2500, np.array(p[1]))); a, b = p + nrm * (hw - 3.), q + nrm * (hw - 3.); a, b = (b, a); L_ = float(np.hypot(*(b - a))); an = math.atan2(b[1] - a[1], b[0] - a[0]); s = House(L_, 4., 500 + k); s.wm = s.sm = MASON; c = s.tone(L(g.choice(('#b79a78', '#a98468', '#c2a88a', '#9d8570'))), .1); s.trim = s.tone(c, .12); s.cap = c; off = g.uniform(-1.5, 2.); n = g.randrange(17, 25); r, tr = .27, g.uniform(.38, .5); SECTIONS.append((tuple(a), an, L_, off, n, r, tr))
        for i in range(n):
            y = off + i * tr; z = i * r - .9; wet = max(.42, min(1, .42 + (z - .1) * .55)); cc = tuple(v * wet * e for v, e in zip(s.tone(c, .07), (1, 1.02 if wet < .8 else 1, .96))); m = 3; [s.quad([(L_ * u / m, y, z), (L_ * (u + 1) / m, y, z), (L_ * (u + 1) / m, y, z + r), (L_ * u / m, y, z + r)], s.tone(tuple(v * .86 for v in cc), .06), MASON, [(L_ * u / m, z, 9), (L_ * (u + 1) / m, z, 9), (L_ * (u + 1) / m, z + r, 9), (L_ * u / m, z + r, 9)]) for u in range(m)]; s.quad([(0, y, z + r), (L_, y, z + r), (L_, y + tr + .02, z + r), (0, y + tr + .02, z + r)], cc, MASON, [(0, y, 9), (L_, y, 9), (L_, y + tr, 9), (0, y + tr, 9)])
            if z > .3 and g.random() < .5: ppl.append((*(a + d * -1 * g.uniform(1, L_ - 1) + nrm * (y + .2)), RIVER + z + r))
            if z > 1 and g.random() < .20: x, w = g.uniform(1, L_ - 3), g.uniform(.9, 2.6); u = s.tone(L(g.choice(('#c9c0aa', '#a8342a', '#b98a35', '#5e7685', '#cfc7b4'))), .2); s.quad([(x, y + .03, z + r + .015), (x + w, y + .03, z + r + .015), (x + w, y + tr, z + r + .015), (x, y + tr, z + r + .015)], u, CLOTH); s.quad([(x, y - .02, z + .02), (x + w, y - .02, z + .02), (x + w, y - .02, z + r + .015), (x, y - .02, z + r + .015)], u, CLOTH)      # washing spread to dry
        y1, z1 = off + n * tr, n * r - .9
        for x in (0, L_ - .5):                                         # cheek walls and a bastion now and then
            for i in range(4): u, v = i / 4, (i + 1) / 4; s.box(x + .25, off + (u + v) / 2 * n * tr, -2., .7, n * tr / 4, 2. + v * z1 + .45, s.tone(c, .08), MASON)
        if g.random() < .6: x = g.uniform(.2, .8) * L_; R_ = g.uniform(2., 3.4); H = g.uniform(1.4, 3.6); s.lathe(x, off + 1.2, -3., [(0, R_ * 1.15), (3 + H, R_), (3 + H + .02, R_ * 1.08), (3 + H + .25, R_ * 1.08), (3 + H + .25, 0)], s.tone(c, .1), MASON, 8); s.cap = L('#c9b697'); g.random() < .45 and s.chhatri(x, off + 1.2, H + .25, R_ * .5); ppl.append((*(a - d * x + nrm * (off + 1.6)), RIVER + H + .27))
        for _ in range(3): x, y = g.uniform(1, L_ - 1), off + g.uniform(.2, .9) * n * tr; z = (y - off) / tr * r - .9 + r; rr = g.uniform(.15, .3); s.lathe(x, y, z, [(0, rr * .5), (rr * .7, rr), (rr * 1.3, rr * .8), (rr * 1.6, rr * .4), (rr * 1.75, rr * .5)], s.tone(L('#8a4a2c'), .3), CLAY, 8)
        ph = g.choice((g.uniform(.8, 2.4), g.uniform(2.4, 4.6))); s.d = 6; s.quad([(0, y1, z1), (L_, y1, z1), (L_, y1 + 2.5, z1), (0, y1 + 2.5, z1)], s.tone(c, .1), MASON); s.set(pile, (*a, RIVER), an)
        base = a + np.array((-math.sin(an), math.cos(an))) * (y1 + 2.2); w0 = 0.
        while w0 < L_ - 2:
            w = min(L_ - w0, g.uniform(6, 13)); w = L_ - w0 if L_ - w0 - w < 3 else w
            if g.random() < .10: trees.append((base[0] + d[0] * -(w0 + w / 2) + nrm[0] * 3, base[1] - d[1] * (w0 + w / 2) + nrm[1] * 3, RIVER + z1, g.uniform(.8, 1.2)))
            else:
                h = dwelling(w, g.uniform(9, 13), 7000 + k * 10 + int(w0), g.choice((1, 2, 2, 3, 3, 4)), night, 'haveli' if g.random() < .42 else None); hb = ph + g.uniform(-.8, .8); pl = House(w, 10, 8000 + k * 10 + int(w0)); pl.wm = pl.sm = MASON; pl.trim = s.trim; cc = pl.tone(c, .12); m = max(1, int(w / 3.4))
                for u in range(m): cw = w / m; o = (u * cw + cw / 2 - .55, .02, 1.1, min(2.2, hb - .6), 1, 'dark') if hb > 2.2 and g.random() < .5 else None; pl.hole(0, u * cw, (u + 1) * cw, 0, hb, o, cc, hb)
                [pl.flat(f, 0, 10, 0, hb, 0, cc, MASON, hb) for f in (1, 3)]; pl.slab(0, 0, w, hb - .1, hb + .15, 0, .25, pl.trim, MASON); [pl.slab(0, x_ - .35, x_ + .35, -.3, hb * g.uniform(.55, .9), 0, .55, pl.tone(cc), MASON, .4) for x_ in np.arange(1.2, w - .5, g.uniform(2.6, 4.5)) if hb > 2 and g.random() < .6]; hb > 3 and pl.slab(0, 0, w, hb * .55, hb * .55 + .18, 0, .14, pl.trim, MASON); o_ = base + np.array((math.cos(an), math.sin(an))) * w0; pl.set(pile, (*o_, RIVER + z1), an); ppl += h.set(pile, (*o_, RIVER + z1 + hb), an)
            w0 += w
        t += l * g.uniform(1.0, 1.06); k += 1
    return ppl


if __name__ == '__main__':
    sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]] + sys.argv[3:]; import pavilion as PV; PV.look(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'day', [float(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else None)
