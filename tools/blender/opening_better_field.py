"""The battlefield of the gallop and of the war elephant, a second making: living grass to the horizon instead of bare earth and dust. Called by opening_better.py.

Riders, horses, flags, elephant, army, light and camera come from opening_film.py unchanged (also when they are mended there). New here: the turf and its height, seven kinds of grass and herbs that lean
with the wind and bend under hooves and feet, bushes, trees of several kinds near and far, a haze without an edge, and bits of turf that fly where a hoof leaves the ground.
"""
import os, math, types
import numpy as np
import opening_film as OF, opening_land as LA, opening_cloth as OC, opening_army as OA
from opening_film import Mat, lin, flat_mesh, Mover, ball, V3, R, speck, height, FPS
from opening_fort import sm
from opening_better import shutter


# ------------------------------------------------------------------ grass
class Meadow:
    """Tufts grown blade by blade, each kind a few times, and set down in great numbers: one little square for each tuft carries its place, turn, lean and size, so that even a hundred thousand are light."""
    PAL = dict(green=('#688040', '#567232', '#78904a', '#8b9758', '#4a662e'), dry=('#cfc09a', '#bba97c', '#dccfa8', '#a2986a', '#b5a078'), mixed=('#8f9658', '#6f8446', '#b9ae80', '#5f783c', '#cbbf94'))
    def __init__(s, seed=3):
        n = Mat('grass'); c = n.col('c'); t = n.node('BsdfTranslucent', n.mix(1., c, '#f6f3dc', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.55, Specular_IOR_Level=.3); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .48; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.m = n.m; s.g = np.random.RandomState(seed); s.kinds, s.sets = {}, []
        for name, cnt, a in (('turf', 4, dict(blades=70, tall=.15, wide=.10, pal='green', w=.0022, bend=1.0)), ('meadow', 4, dict(blades=75, tall=.30, wide=.11, pal='mixed', w=.0024, bend=.8)), ('dry', 4, dict(blades=70, tall=.40, wide=.09, pal='dry', w=.0022, bend=.7, ears=8)), ('tall', 4, dict(blades=95, tall=.85, wide=.10, pal='mixed', w=.0034, bend=.8, ears=10)), ('plume', 3, dict(blades=100, tall=.95, wide=.11, pal='mixed', w=.0036, bend=.9, plumes=7)), ('herb', 3, dict(blades=0, tall=.22, wide=.10, pal='green', w=.0, bend=.6, herbs=9))):
            s.kinds[name] = [s.grow(name + str(k), **a) for k in range(cnt)]
    def grow(s, name, blades, tall, wide, pal, w, bend, ears=0, plumes=0, herbs=0):
        import bpy
        g = s.g; V, F, C, k = [], [], [], 0; P_ = [lin(c) for c in s.PAL[pal]]; sz = g.uniform(.85, 1.15)
        def strip(p, d, l, e, an, be, c, n=5, tip=.1):      # a bent blade; gives back its middle line
            nonlocal k
            q, L = p, [p]
            for h in range(n): an += be / n; q = q + (d * math.sin(an) + V3(0, 0, math.cos(an))) * l / n; L.append(q)
            for h, q in enumerate(L): u = h / n; f = 1 - (1 - tip) * u ** 1.5; V.extend([q - e * f, q + e * f]); C.extend([c * (.42 + .68 * u)] * 2)
            F.extend([(k + 2 * h, k + 2 * h + 1, k + 2 * h + 3, k + 2 * h + 2) for h in range(n)]); k += 2 * n + 2; return L, an
        def card(a, b, e, c): nonlocal k; m = (a + b) / 2; V.extend([a, m - e, b, m + e]); C.extend([c] * 4); F.append((k, k + 1, k + 2, k + 3)); k += 4
        for _ in range(int(blades * g.uniform(.8, 1.2))): a = g.uniform(0, 6.283); d = V3(math.cos(a), math.sin(a), 0); b = a + g.normal() * .8; strip(d * wide * g.rand() ** .6 * sz, V3(math.cos(b), math.sin(b), 0), tall * sz * g.uniform(.45, 1.1), V3(-math.sin(b), math.cos(b), 0) * w * g.uniform(.7, 1.3), g.uniform(.03, .30), bend * g.uniform(.3, 1.5), P_[g.randint(5)] * g.uniform(.75, 1.15))
        for _ in range(ears):      # stalks with a narrow ear
            a = g.uniform(0, 6.283); d = V3(math.cos(a), math.sin(a), 0); L, an = strip(d * wide * .5 * g.rand(), d, tall * sz * g.uniform(1.15, 1.5), V3(-d[1], d[0], 0) * .0013, .03, .35, lin('#b99d5c') * g.uniform(.8, 1.1), 5, .8); t = L[-1] - L[-2]; t /= np.linalg.norm(t)
            for i in range(16): u = g.normal(size=3); u -= t * (u @ t); u /= np.linalg.norm(u); q = L[-1] + t * (-.07 + .10 * i / 16); card(q, q + t * .016 + u * .008, np.cross(t, u) * .0028, lin('#cdb276') * g.uniform(.8, 1.15))
        for _ in range(plumes):      # wild sugar cane, which whitens the river plains of India after the rains
            a = g.uniform(0, 6.283); d = V3(math.cos(a), math.sin(a), 0); L, an = strip(d * wide * .5 * g.rand(), d, tall * sz * g.uniform(1.25, 1.6), V3(-d[1], d[0], 0) * .0018, .03, .40, lin('#a99a5c'), 6, .8); q = L[-1]; t = L[-1] - L[-2]; t /= np.linalg.norm(t); ln = g.uniform(.20, .30)
            for i in range(150): z = g.rand() ** .8; u = g.normal(size=3); u -= t * (u @ t); u /= np.linalg.norm(u); p = q + t * (z * ln - .04) + d * .25 * z * z * ln; l = .045 * (1 - .6 * z) * g.uniform(.6, 1.2); card(p, p + t * l + u * l * .55, np.cross(t, u) * .0011, lin('#e4d9c0') * g.uniform(.85, 1.1))
        for _ in range(herbs):      # broad leaves low over the ground
            a = g.uniform(0, 6.283); d = V3(math.cos(a), math.sin(a), 0); L, an = strip(d * .02, d, tall * sz * g.uniform(.6, 1.2), V3(-d[1], d[0], 0) * .002, .2, .7, lin('#6a7238'), 5, .7)
            for i in range(1, 6):
                for e in (1, -1): u = V3(-d[1], d[0], 0) * e + d * .5 + V3(0, 0, .35 * g.rand()); u /= np.linalg.norm(u); l = .065 * g.uniform(.6, 1.2); card(L[i], L[i] + u * l, np.cross(u, (0, 0, 1.)) * l * .30, P_[g.randint(5)] * g.uniform(.7, 1.15))
        o = flat_mesh('grass' + name, V, F, s.m, cols=dict(c=np.array(C)), smooth=True); me = o.data; bpy.data.objects.remove(o); return me
    def sow(s, kind, x, y, size, live=True):
        """Sets tufts of one kind on these places. live: they lean anew in every picture."""
        import bpy
        K = s.kinds[kind]; g = s.g; own = g.randint(len(K), size=len(x))
        for k, me in enumerate(K):
            i = np.flatnonzero(own == k); m = len(i)
            if not m: continue
            X, Y = x[i], y[i]; d = dict(P=np.stack([X, Y, land(X, Y) - .012], 1), a=g.uniform(0, 6.283, m), k=size[i] * g.uniform(.8, 1.2, m), tilt=g.normal(size=(m, 2)) * .07, live=live); q = np.arange(4 * m).reshape(-1, 4); o = flat_mesh('sown', s.squares(d, 0 * d['tilt']), q, s.m, smooth=False); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.instance_faces_scale = 1.; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False; c = bpy.data.objects.new('tuft', me); bpy.context.scene.collection.objects.link(c); c.parent = o; d['o'] = o; s.sets.append(d)
    def squares(s, d, lean):
        l = d['tilt'] + lean; n = np.c_[l, np.ones(len(l))]; n /= np.linalg.norm(n, axis=1, keepdims=True); u = np.c_[np.cos(d['a']), np.sin(d['a']), 0 * d['a']]; u -= n * (u * n).sum(1, keepdims=True); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u); h = (d['k'] / 2)[:, None]; P = d['P']; return np.stack([P - (u + v) * h, P + (u - v) * h, P + (u + v) * h, P - (u - v) * h], 1)
    def to(s, t):
        for d in s.sets:
            if not d['live']: continue
            P = d['P']; w = OF.WIND(P + [0, 0, .4], t); w2 = OF.WIND(P + [0, 0, .4], t - .2); lean = (w + w2)[:, :2] * .5 * .055; lean = lean + s.press(P, t, d['k']); o = d['o']; o.data.vertices.foreach_set('co', s.squares(d, lean).astype(np.float32).ravel()); o.data.update()
    bodies = []      # what passes: functions of t that give (x, y, half width, length of the trail in seconds, speed, strength)
    def press(s, P, t, k):
        """Grass gives way before a body, lies down beside and under it and gets up again behind it."""
        L = np.zeros((len(P), 2))
        for f in s.bodies:
            x, y, w, last, v, much = f(t); dx, dy = x - P[:, 0], P[:, 1] - y; near = np.exp(-(dy / w) ** 2); age = np.clip(dx, 0, None) / v; on = np.where(dx > 0, np.exp(-age / last) * (1 - .25 * np.sin(np.clip(age * 9, 0, 9)) * np.exp(-age * 2)), np.exp(-(dx / .45) ** 2)); a = near * on * much; L[:, 0] += .75 * a; L[:, 1] += np.where(dy >= 0, 1, -1) * a * .65 * np.clip(np.abs(dy) / w * 1.5, .2, 1)
        return L


def land(x, y): return height(np.asarray(x, float), np.asarray(y, float))
def turf_mat():
    """What shows between the blades: dark earth, moss, trodden straw; far off it takes the colour of the whole meadow."""
    n = Mat('turf'); p = n.node('NewGeometry'); a, b, c = n.noise(p, .30, 5, .6), n.noise(p, 2.6, 6, .65), n.noise(p, 46., 4, .65); far = n.map(n.node('CameraData', out=2), 14., 70., 0., 1., 'SMOOTHSTEP'); near = n.mix(n.map(b, .36, .64), '#584a30', '#5c6231'); near = n.mix(n.map(c, .48, .66, 0, .75), near, '#8c7a48'); near = n.v('SCALE', near, n.map(n.noise(p, 130., 3), .3, .7, .55, 1.2)); wide = n.noise(n.v('MULTIPLY', p, (.035, .11, 0.)), 1., 5, .6); mead = n.mix(n.map(wide, .36, .64), '#8a8a46', '#b59d5c'); mead = n.mix(n.map(n.noise(p, .9, 5, .7), .42, .66, 0, .6), mead, '#66703a'); return n.set(Base_Color=n.mix(far, near, mead), Roughness=.95, Specular_IOR_Level=.1, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, .06), n.f('MULTIPLY', c, .02)), 1., 1.))
def ground(x0, x1, y0, y1, step=.05, far=True):
    """The same gentle land as before, in one piece to the horizon: squares grow with the distance, so that there is no edge between near and far."""
    def axis(a, b, st):
        L = [b]; h = st
        while L[-1] < 6000: h *= 1.07; L.append(L[-1] + h)
        K = [a]; h = st
        while K[-1] > -6000: h *= 1.07; K.append(K[-1] - h)
        return np.r_[K[::-1], np.arange(a + st, b - st / 2, st), L]
    x, y = axis(x0, x1, .10), axis(-10, 16, .10); X, Y = np.meshgrid(x, y, indexing='ij'); Z = land(X, Y); d = np.hypot(X, Y); Z = Z * np.clip(1 - (d - 400) / 800, 0, 1); flat_mesh('ground', np.stack([X, Y, Z], -1), OC.grid_faces(len(x), len(y)), turf_mat())


def sow_field(M, x0, x1, lanes, eye, g, low=.33, tall=(-99., 999.), much=lambda y: 1., thin=1.):
    """Who grows where. tall: y from, to where high grass may stand; much: how high the rest grows at y; thin: how much of the eared grass stands before the first horse. lanes: y from, to of the ground on which horses run: lower grass, so that legs and hooves are seen. eye: y of the camera."""
    def scatter(per, a, b, c, d): n = int(per * (b - a) * (d - c)); return g.uniform(a, b, n), g.uniform(c, d, n)
    def patch(x, y, f, k): return speck(np.stack([x, y, 0 * x + k], 1), f)
    def add(kind, x, y, size, ok, live=True): ok = ok & ((kind not in ('tall', 'plume')) | ((y > tall[0]) & (y < tall[1]))); M.sow(kind, x[ok], y[ok], (np.broadcast_to(size, x.shape) * much(y) ** (.45 if kind in ('tall', 'plume') else 1.))[ok], live)
    lane = lambda y: sm(lanes[0] - 1.3, lanes[0] - .2, y) * sm(lanes[1] + 1.6, lanes[1] + .3, y)
    y0, y1 = eye + 1.3, 20.
    x, y = scatter(20, x0, x1, y0, y1); add('turf', x, y, g.uniform(.7, 1.25, len(x)), g.rand(len(x)) < .55 + .7 * patch(x, y, .9, 1))
    x, y = scatter(13, x0, x1, y0, y1); q = patch(x, y, .55, 2); add('meadow', x, y, (.55 + .75 * q) * (1 - low * lane(y)), q > .34)
    x, y = scatter(8, x0, x1, y0, y1); q = patch(x, y, .42, 7); add('dry', x, y, (.60 + .7 * q) * (1 - low * lane(y)), (q > .50) & ((y > .6) | (g.rand(len(x)) < thin)))
    x, y = scatter(4.5, x0, x1, y0, y1); q = patch(x, y, .33, 12); add('tall', x, y, .45 + .65 * q, (q > .47) & (lane(y) < .15) & ((y > lanes[1]) | (y > eye + 3.)) & ((y > 0) | (q > .60)))
    x, y = scatter(1.1, x0, x1, y0, y1); q = patch(x, y, .22, 21); add('plume', x, y, .55 + .5 * q, (q > .52) & (lane(y) < .1) & (y > lanes[1]))
    x, y = scatter(1.6, x0, x1, y0, y1); add('herb', x, y, g.uniform(.6, 1.4, len(x)), patch(x, y, .8, 30) > .55)
    # farther off: fewer and larger, out to where the haze takes them
    for a, b, per, big in ((20, 42, 5., 1.35), (42, 90, 1.7, 2.1), (90, 190, .45, 3.6)):
        w = .36 * b; X0, X1 = x0 - w * .8, x1 + w * .45
        for kind, part, lo, k in (('meadow', .55, .30, 3), ('dry', .30, .46, 7), ('tall', .16, .55, 12), ('plume', .07, .60, 21)): x, y = scatter(per * part, X0, X1, a, b); q = patch(x, y, .16, k); add(kind, x, y, big * (.7 + .5 * q) * (.75 if kind in ('tall', 'plume') else 1), q > lo, False)
    print('tufts', sum(len(d['P']) for d in M.sets), flush=True)


# ------------------------------------------------------------------ turf that flies
class Clods:
    """Bits of turf and blades of grass that a hoof throws up when it leaves the ground; no dust. Takes the place of opening_film.Dust: every piece flies its own curve and lies where it falls."""
    def __init__(s, puffs, *a, earth=18, blades=55, power=1., **k):
        g = np.random.RandomState(6); E = [p for p in sorted(puffs) if p[4] < 0]; n = len(E); nc, nb = n * earth, n * blades; e = np.array([p[:3] for p in E], float); f = lambda m: np.repeat(e, m, 0)
        def start(m, up, side): q = f(m); c = len(q); s_ = g.rand(c) ** .6 * power; return q[:, 0] + g.uniform(0, .05, c), np.c_[q[:, 1:] + g.normal(size=(c, 2)) * .06, np.full(c, .03)], np.c_[g.normal(size=c) * .5 - .7, g.normal(size=c) * side, up * s_ + .45]
        s.c, s.b = start(earth, 3.0, .7), start(blades, 3.3, .9); u, F = ball((0, 0, 0), 1., 8); s.u = u; m = len(u); k_ = .007 + .027 * g.rand(nc) ** 2.2; s.shape = (u[None] * (1 + .55 * (g.rand(nc, m, 1) - .5))) * k_[:, None, None] * g.uniform(.6, 1.2, (nc, 1, 3)); s.spin = g.normal(size=(nc, 3)) * 9; s.bspin = g.normal(size=(nb, 3)) * 7; l = g.uniform(.03, .11, nb)[:, None]; w = .0019; s.blade = np.stack([np.c_[-l, 0 * l - w, 0 * l], np.c_[-l, 0 * l + w, 0 * l], np.c_[0 * l, 0 * l + w, .18 * l], np.c_[0 * l, 0 * l - w, .18 * l], np.c_[l, 0 * l + w * .2, 0 * l], np.c_[l, 0 * l - w * .2, 0 * l]], 1) * .5; s.w = a[0] if a else None
        q = Mat('clod'); p = q.attr('c'); q.set(Base_Color=q.col('c'), Roughness=.95); pal = np.array([lin(c) for c in ('#4d3c27', '#5f4a30', '#3f3220', '#57602c')]); C = np.repeat(pal[g.randint(4, size=nc)] * g.uniform(.7, 1.2, (nc, 1)), m, 0); s.mc = Mover(flat_mesh('clods', s.at(s.c, s.shape, s.spin, 0., 9.81), (F[None] + m * np.arange(nc)[:, None, None]).reshape(-1, 4), q.m, cols=dict(c=C), smooth=False))
        q = Mat('flying'); q.set(Base_Color=q.col('c'), Roughness=.6); t = q.node('BsdfTranslucent', q.col('c')); x = q.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .4; q.L.new(q.b.outputs[0], x.inputs[1]); q.L.new(t, x.inputs[2]); q.L.new(x.outputs[0], q.o.inputs[0]); pal = np.array([lin(c) for c in ('#7f8c42', '#a89a55', '#c2a866', '#61742f')]); C = np.repeat(pal[g.randint(4, size=nb)], 6, 0); F = (np.array([(0, 1, 2, 3), (3, 2, 4, 5)])[None] + 6 * np.arange(nb)[:, None, None]).reshape(-1, 4); s.mb = Mover(flat_mesh('flying', s.at(s.b, s.blade, s.bspin, 0., 6.), F, q.m, cols=dict(c=C), smooth=False))
    def at(s, S, Q, spin, t, G):
        t0, P, v = S; a = t - t0; z0 = P[:, 2]; T = (v[:, 2] + np.sqrt(v[:, 2] ** 2 + 2 * G * .03)) / G; b = np.clip(a, 0, T); p = P + v * b[:, None]; p[:, 2] = z0 + v[:, 2] * b - G / 2 * b * b; p[:, 2] += land(P[:, 0], P[:, 1]) + np.where(a >= T, .01, 0); an = spin * b[:, None]; c, d = np.cos(an), np.sin(an); M = np.zeros((len(a), 3, 3)); cz, sz, cx, sx = c[:, 2], d[:, 2], c[:, 0], d[:, 0]; M[:, 0, 0], M[:, 0, 1], M[:, 1, 0], M[:, 1, 1], M[:, 1, 2], M[:, 2, 0], M[:, 2, 1], M[:, 2, 2], M[:, 0, 2] = cz, -sz * cx, sz, cz * cx, -cz * sx, 0, sx, cx, sz * sx; Q = np.einsum('nij,nkj->nki', M, Q) + p[:, None]; Q[(a < 0) | (a > T + .6)] = [0, 0, -5.]; return Q.reshape(-1, 3)
    def to(s, t, path):
        s.mc.to(*(s.at(s.c, s.shape, s.spin, q, 9.81) for q in (t, t + 1 / FPS))); s.mb.to(*(s.at(s.b, s.blade, s.bspin, q, 6.) for q in (t, t + 1 / FPS))); open(path, 'wb').close()
class NoDust:
    def __init__(s, *a, **k): pass
    def to(s, t, path): open(path, 'wb').close()


# ------------------------------------------------------------------ trees and bushes
class Grove(LA.Grove):
    """Besides khejri, date palm and bush: mango (a broad dark dome), tamarind (tall, light green, full), babul (a flat light roof on leaning stems), palmyra (a straight stem with fans) and a dense green shrub."""
    def __init__(s, seed=5):
        super().__init__(seed); bark = s.bark
        for kind, cnt in (('mango', 3), ('tamarind', 3), ('babul', 3), ('palmyra', 2), ('shrub', 4)): s.k[kind] = [s.plant(kind, np.random.RandomState(seed * 77 + 13 * i + len(kind))) for i in range(cnt)]
    def plant(s, kind, g):
        import bpy
        P, F, tips, off = [], [], [], 0
        def tube(c, r, seg=6): nonlocal off; v, f = OA.tube(c, r, seg); P.append(v); F.append(f + off); off += len(v)
        def limb(a, d, l, r, deep, last, wild, up=.04):
            m = 7; p = [np.array(a, float)]; q = np.array(d, float); q /= np.linalg.norm(q)
            for _ in range(m): q = q + g.normal(size=3) * wild + [0, 0, up]; q /= np.linalg.norm(q); p.append(p[-1] + q * l / m)
            tube(p, np.linspace(r, r * .55, m + 1), 9 if deep == 0 else 5); [tips.append(p[i]) for i in ((3, 5, 7) if deep >= last - 1 else ())]
            if deep < last:
                for _ in range(g.randint(3, 6)): i = g.randint(3, m + 1); u = g.normal(size=3); u -= q * (u @ q); u /= np.linalg.norm(u); limb(p[i], q * .55 + u * g.uniform(.6, 1.0) * ([1, 1, .25] if kind == 'babul' else 1.) + [0, 0, .25 if kind == 'babul' else .15], l * g.uniform(.55, .78), r * .5, deep + 1, last, wild, up)
        if kind == 'palmyra':
            h = g.uniform(8, 11); z = np.linspace(0, 1, 40); cv = np.stack([.5 * z * z * g.normal(), .5 * z * z * g.normal(), h * z], 1); tube(cv, .20 * (1 - .25 * z) + .14 * np.exp(-z * 14) + .006 * (np.arange(40) % 2), 12); top = cv[-1]; L, C = [], []
            for i in range(34):
                a = i * 2.39996; el = math.radians(np.interp(i, [0, 10, 24, 33], [75, 40, 0, -50])) + g.normal() * .1; d = V3(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)); st = g.uniform(.9, 1.2); e0 = top + d * st; tube([top, top + d * st * .5, e0], [.03, .022, .016], 4); sd = np.cross(d, (0, 0, 1)); sd /= np.linalg.norm(sd) + 1e-6; up_ = np.cross(sd, d)
                for j in np.linspace(-1.9, 1.9, 24): w = d * math.cos(j) + sd * math.sin(j); ln = .95 * g.uniform(.85, 1.1) * (1 - .12 * abs(j)); n_ = (sd * math.cos(j) - d * math.sin(j)) * .035; fo = up_ * .05 * (1 if int((j + 2) * 6) % 2 else -1); e1 = e0 + w * ln + V3(0, 0, -.22 * ln); m_ = e0 + w * ln * .6; L += [e0, m_ - n_ + fo, e1, m_ + n_]; C += [lin('#7d6a44' if i > 28 else ('#5c6b38', '#6a783f', '#4c5b30')[g.randint(3)]) * g.uniform(.75, 1.15)] * 4
            L, C = np.array(L), np.array(C)
        else:
            if kind == 'mango': h = g.uniform(1.8, 2.6); tube([(0, 0, -.2), (.03, 0, h * .5), (0, .05, h)], [.42, .33, .30], 12); [limb((0, 0, h * g.uniform(.8, 1)), (math.cos(a) * w, math.sin(a) * w, .8), g.uniform(2.2, 2.9), .17, 0, 2, .14) for a, w in zip(np.arange(11) * 2.4, (.2, .6, .9, 1.2, 1.5, .5, 1.0, 1.4, 1.7, .8, 1.3))]; n, sp, size, down, pal = 60000, (.44, .44, .36), .15, -.7, ('#3c5226', '#4a602c', '#5a6e34', '#334820', '#6f7a3c')
            elif kind == 'tamarind': h = g.uniform(2.3, 3.1); tube([(0, 0, -.2), (-.04, 0, h * .5), (0, .06, h)], [.38, .29, .26], 12); [limb((0, 0, h * g.uniform(.75, 1)), (math.cos(a) * w, math.sin(a) * w, 1.), g.uniform(2.6, 3.5), .16, 0, 2, .15) for a, w in zip(np.arange(11) * 2.4, (.15, .4, .7, .9, 1.1, .3, .8, 1.0, 1.2, .5, .9))]; n, sp, size, down, pal = 80000, (.42, .42, .36), .105, -.5, ('#56693a', '#667a42', '#778a4c', '#48592e', '#8b9356')
            elif kind == 'babul': [limb((0, 0, -.1), (math.cos(a) * .45, math.sin(a) * .45, 1.), g.uniform(2.2, 3.), .12, 0, 2, .15, -.02) for a in g.uniform(0, 6.28, 1) + np.arange(4) * 1.6]; n, sp, size, down, pal = 56000, (.34, .34, .13), .095, -.1, ('#73803f', '#868c4c', '#66743a', '#979152')
            else: [limb((g.normal() * .12, g.normal() * .12, -.05), (g.normal() * .8, g.normal() * .8, 1.), g.uniform(.45, .8), .020, 1, 2, .20) for _ in range(16)]; n, sp, size, down, pal = 9000, (.11, .11, .09), .032, -.2, [('#5b6c33', '#6b7b3c', '#4a5b2a', '#7f8446'), ('#7f8350', '#6c7340', '#948d58', '#5d6638')][g.randint(2)]
            Q = np.array(tips); i = g.randint(len(Q), size=n); c0 = Q[i] + np.clip(g.normal(size=(n, 3)), -1.7, 1.7) * sp
            if kind == 'babul': flat = lambda z: np.where(z > 2.3, 2.3 + (z - 2.3) * .42, z); c0[:, 2] = np.maximum(flat(c0[:, 2]), 1.5 + .4 * g.rand(n)); [q.__setitem__((slice(None), 2), flat(q[:, 2])) for q in P]      # the crown spreads like a roof
            u = g.normal(size=(n, 3)) + [0, 0, down]; u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(u, g.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1, keepdims=True); sz = (size * g.uniform(.6, 1.25, n))[:, None]; L = np.stack([c0 - u * sz, c0 - v * sz * .32, c0 + u * sz, c0 + v * sz * .32], 1).reshape(-1, 3); inner = np.clip((c0[:, 2] - c0[:, 2].min()) / np.ptp(c0[:, 2]), 0, 1)[:, None]; C = np.repeat(np.array([lin(q) for q in pal])[g.randint(len(pal), size=n)] * g.uniform(.7, 1.2, (n, 1)) * (.7 + .4 * inner), 4, 0)
        w = flat_mesh('wood', np.concatenate(P), np.concatenate(F), s.bark); l = flat_mesh('leaves', L, np.arange(len(L)).reshape(-1, 4), s.leaf, cols=dict(c=C), smooth=False); d = (w.data, l.data); [bpy.data.objects.remove(o) for o in (w, l)]; return d


def country(near, clear_of=()):
    def go(LA_, sun, C0, clear=15., seed=31, palms=14, wide=0.):
        """Bushes and trees from fifteen metres to the hills, groups and open places between them; the old hills and the old fort; the air."""
        G = Grove(); g = np.random.RandomState(seed); seen = []
        def spread(kinds, n, y0, y1, a, b, pw=1., gap=4., bunch=.0):
            m = tries = 0
            while m < round(n * (1 + wide / 16)) and tries < 20 * n + 200:
                tries += 1; y = y0 + (y1 - y0) * g.rand() ** pw; x = C0[0] - .30 * (y - C0[1]) + g.uniform(-.46, .46) * (y - C0[1]) + (g.uniform(-wide, wide) if wide else 0)
                if any(math.hypot(x - q, y - k) < (gap + e) / 2 for q, k, e in seen) or any(p <= y <= q for p, q in clear_of) or g.rand() > .35 + 1.3 * (speck(np.array([[x, y, 5.]]), .035)[0] > .47): continue
                seen.append((x, y, gap)); m += 1; G.put(kinds[g.randint(len(kinds))], x, y, g.uniform(a, b), g.uniform(0, 6.28), g.randint(12), None if y < 300 else 0.)
        spread(('shrub', 'shrub', 'bush'), 70 if near else 10, 13.5, 36, .6, 1.25, 1., 1.6); spread(('shrub', 'bush'), 90, 34, 140, .9, 1.9, 1.1, 2.5)
        if near:      # loose rows along the whole ride, so that every moment has trees near, farther and far
            for y, gap, kinds, a, b in ((27., 15., ('babul', 'shrub', 'mango', 'shrub', 'palmyra'), .55, .75), (44., 13., ('mango', 'palmyra', 'babul', 'tamarind', 'babul', 'mango', 'date'), .75, 1.), (70., 12., ('babul', 'mango', 'palmyra', 'mango', 'tamarind', 'babul', 'palmyra'), .9, 1.2)):
                w = .36 * (y - C0[1]); xs = np.arange(4 - .42 * (y - C0[1]) - w, 38 - .42 * (y - C0[1]) + w, gap)
                for i, x in enumerate(xs): x, yy = x + g.uniform(-.33, .33) * gap, y + g.uniform(-4, 5); k = kinds[i % len(kinds)]; G.put(k, x, yy, g.uniform(a, b) * (2. if k == 'shrub' else 1), g.uniform(0, 6.28), g.randint(12)); seen.append((x, yy, 9.))
        spread(('babul', 'khejri', 'mango', 'tamarind', 'mango'), 26, 55, 130, .85, 1.2, 1., 9.); spread(('palmyra', 'date'), 9, 55, 170, .8, 1.15, 1., 6.); spread(('mango', 'tamarind', 'babul', 'khejri'), 60, 130, 420, .9, 1.35, 1.1, 9.); spread(('mango', 'tamarind'), 110, 300, 760, 1., 1.5, 1., 9.)
        X, Y, Z = LA.ridge(820., 270., 165., -1100, 700, 3); LA.fort(X, Y, Z, -330., -30.); LA.ridge(2000., 620., 430., -2600, 1700, 8, n=(420, 80)); LA.ridge(3700., 900., 720., -4600, 2900, 5, n=(380, 70)); LA.haze(sun, far=float(os.environ.get('FAR', 1500.)), low=float(os.environ.get('LOW', 330.)), deep=float(os.environ.get('DEEP', 9.)), clear=clear)
    return go


# ------------------------------------------------------------------ the two scenes
def with_these(fn, **new): d = dict(vars(OF)); d.update(new); return types.FunctionType(fn.__code__, d, fn.__name__, fn.__defaults__, fn.__closure__)
def few_stones(n, *a, **k): OF.stones(n // 9, *a, **k)
def draw(what, frames):
    if os.environ.get('OLD'): return OF.draw(what, frames)
    M = {}
    def air(s):
        s.render.motion_blur_shutter = float(os.environ.get('SHUTTER', .10 if what == 'horses' else .4))
    sh = shutter(OF, air=air)
    if what == 'horses':
        import opening_rideflags as RF; team = []
        def riders(*a, **k):      # the old poles and flags of the two flag riders go, new ones of true cloth come
            team[:] = OF.riders(*a, **k)
            for i in RF.DOWN: team[i].th.p = [q for q in team[i].th.p if q[0]['name'] not in ('pole', 'knob')]
            return team
        def mesh(name, *a, **k):
            o = OF.flat_mesh(name, *a, **k); o.hide_render = name == 'riderflag'; return o
        class Field(Meadow):
            def to(s, t): super().to(t); [x.to(round(t * FPS)) for x in s.flags]
        def grass(spots, wind, **k):
            m = Field(); m.flags = RF.both(team); sow_field(m, -14., 50., (-.2, 9.6), -8.6, np.random.RandomState(6), low=.40, tall=(10.5, 999.), much=lambda y: np.interp(y, [-7.5, -4, -1.2, 0, 2.5, 9, 12], [.30, .34, .44, .66, .88, 1., 1.15]), thin=.45)
            for i, (_, _, y, _, _) in enumerate(OF.HORSES): r = OF.gait_of(i); m.bodies.append(lambda t, r=r, y=y: (r.x0 + r.v * (t - r.t0) + .9, y, .42, 1.1, r.v, 1.))
            return m
        with_these(OF.draw_horses, riders=riders, flat_mesh=mesh, ground=ground, Grass=grass, Dust=Clods, stones=few_stones, country=country(True), shoot=sh)(frames)
    else:
        import opening_head; opening_head.everywhere(); b = OF.bull_for(what).walk
        def grass(spots, wind, **k):
            m = Meadow(); sow_field(m, -12., 16., (-.9, .9), -12.6, np.random.RandomState(6), low=.35, tall=(4., 9.), much=lambda y: np.interp(y, [-11.3, -6, -2, 1.5, 6, 12, 18, 20, 60, 62], [.42, .50, .56, .62, .70, .55, .45, .36, .36, 1.]))
            for leg in OF.LAND:      # each foot presses for itself
                m.bodies.append(lambda t, leg=leg: (lambda p: (p[0][0] + .18, p[0][1], .30, 1.6, .9, 1.3 if p[3] < 0 else .35))(b.foot(leg, t)))
            return m
        with_these(OF.draw, ground=ground, Grass=grass, Dust=NoDust, stones=few_stones, country=country(False, ((19.5, 27.5), (28, 31), (34.5, 47), (50., 58.))), shoot=sh)(what, frames)
