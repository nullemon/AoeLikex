"""Steel and brass for the war elephant of the key art: small plates in rows over mail, on brow, trunk, breast and shoulders; a round boss on the brow; steel points on the tusks.
Our own design, no sign and no picture on it. Everything is laid on the resting hide (opening_elephant.shape) by rays; every plate then follows the hide under its middle as one stiff piece."""
import math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import opening_film as FM, opening_elephant as EL
from opening_elephant import V3, hp, TB, TIP, HEAD, EYE
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)


def steel():
    """old steel: bright where hands polish it, brown in the low places"""
    n = FM.Mat('plate'); r = n.attr('rest'); e = n.attr('edge', False); k = n.attr('own', False); f = n.noise(r, 22., 6, .68); g = n.noise(r, 120., 3, .6); s = n.noise(n.v('MULTIPLY', r, (9., 9., 160.)), 1., 3)
    c = n.mix(n.map(k, 0, 1), '#55565a', '#a09d97'); c = n.mix(n.map(f, .50, .72, 0, .75), c, '#5a4030'); c = n.mix(n.map(e, .55, 1., 0, .70), c, '#e4dfd3')
    # battle: long scratches, and the dust of the wall where it can lie
    up = n.node('SeparateXYZ', n.node('NewGeometry', out=1)).node.outputs[2]; cut = n.map(n.noise(n.v('MULTIPLY', r, (26., 26., 5.)), 1.6, 4, .7), .60, .66); c = n.mix(n.f('MULTIPLY', cut, .55), c, '#e6e1d6'); du = n.f('MULTIPLY', n.map(up, .05, .90, .04, .60), n.map(n.noise(r, 7., 5, .68), .36, .62)); c = n.mix(du, c, '#b39870')
    return n.set(Base_Color=c, Metallic=n.f('MULTIPLY', n.map(f, .5, .72, 1., .55), n.map(du, 0., 1., 1., .15)), Roughness=n.f('ADD', n.f('ADD', n.map(f, .3, .7, .17, .50), n.f('MULTIPLY', du, .4)), n.f('MULTIPLY', s, .10)), Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .0006), n.f('MULTIPLY', f, .0020)), 1., .7))
def gilt():
    n = FM.Mat('gilt'); r = n.attr('rest'); f = n.noise(r, 30., 6, .66); g = n.noise(r, 90., 3); return n.set(Base_Color=n.mix(n.map(f, .44, .70), '#d8a03c', '#6d441a'), Metallic=1., Roughness=n.map(f, .3, .7, .22, .50), Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .0006), n.f('MULTIPLY', f, .002)), 1., .7))
def mail():
    """riveted rings, by formula, in the measure of the resting hide"""
    n = FM.Mat('mail'); x = n.node('SeparateXYZ', n.attr('rest')).node.outputs; W = .017; row = n.f('FLOOR', n.f('DIVIDE', x[2], W * .72)); a = n.f('ADD', x[1], n.f('MULTIPLY', x[0], .8)); cell = lambda v, w: n.f('SUBTRACT', n.f('FRACT', n.f('DIVIDE', v, w)), .5)
    u, v = cell(n.f('ADD', a, n.f('MULTIPLY', n.f('FLOORED_MODULO', row, 2.), W / 2)), W), cell(x[2], W * .72); d = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', u, u), n.f('MULTIPLY', v, v))); ring = n.map(n.f('ABSOLUTE', n.f('SUBTRACT', d, .36)), .06, .16, 1., 0.); f = n.noise(n.attr('rest'), 9., 5, .7); c = n.mix(n.map(f, .4, .65), '#8d8a86', '#5f4a38')
    return n.set(Base_Color=n.v('SCALE', c, n.map(ring, 0, 1, .06, .95)), Metallic=n.map(ring, 0, 1, .2, .95), Roughness=n.map(f, .3, .7, .32, .55), Normal=n.bump(n.f('MULTIPLY', ring, .004), 1., 1.))
def quilt(name='redhem', col='#7a1a14', low='#4d0f0c'):
    n = FM.Mat(name); r = n.attr('rest'); g = n.noise(r, 30., 5, .65); w = n.noise(n.v('MULTIPLY', r, (300., 300., 900.)), 1., 2); return n.set(Base_Color=n.mix(n.map(g, .3, .7), col, low), Roughness=.9, Sheen_Weight=.3, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .004), n.f('MULTIPLY', w, .0008)), 1., .9))


class Armour:
    def __init__(s, bull):
        s.b = bull; S = bull.S; s.V, s.N, s.W, s.F = S['V'].astype(float), S['N'].astype(float), S['W'], S['faces']; s.tree = BVHTree.FromPolygons([tuple(v) for v in s.V.tolist()], s.F.tolist()); from scipy.spatial import cKDTree; s.kd = cKDTree(s.V)
        s.P = {k: dict(V=[], F=[], w=[], rest=[], edge=[], own=[], n=0) for k in ('plate', 'gilt', 'hem')}; s.M = dict(plate=steel(), gilt=gilt(), hem=quilt()); s.g = np.random.RandomState(5); s.done = []; s.eyes = [hp(EYE[0], EYE[1] * q, EYE[2]) for q in (1, -1)]
    def ray(s, o, d):
        """from outside inwards: place and even normal of the hide"""
        h = s.tree.ray_cast(Vector(o), Vector(unit(d)))
        if h[0] is None: return None
        p = np.array(h[0]); i = s.kd.query(p, k=10)[1]; return p, unit(s.N[i].mean(0))
    def add(s, kind, V, F, at, edge=None, own=None, w=None):
        q = s.P[kind]; V = np.asarray(V, float); i = s.kd.query(at, k=6)[1]; w = s.W[i].mean(0) if w is None else w; q['V'].append(V); q['F'].append(np.asarray(F) + q['n']); q['n'] += len(V); q['w'].append(np.tile(w, (len(V), 1))); q['rest'].append(V); q['edge'].append(np.zeros(len(V)) if edge is None else edge); q['own'].append(np.full(len(V), s.g.rand() if own is None else own))
    def rivet(s, p, n, r=.0065, w=None): V, F = FM.ball((0, 0, 0), r, 8); s.add('gilt', V + p + n * r * .2, F, p, w=w)
    def plate(s, p, n, down, wide, high, kind='plate', lift=.012, bulge=.10, rivets=True):
        """one plate, a little domed, its lower end round and lying over the next one"""
        n = unit(n); dn = unit(down - n * (down @ n)); x = np.cross(dn, n); a, b = 9, 9; U, T = np.meshgrid(np.linspace(-1, 1, a), np.linspace(0, 1, b), indexing='ij'); wd = wide / 2 * (1 - .55 * np.clip((T - .72) / .28, 0, 1) ** 2.2); c = p[None, None] + x * (U * wd)[..., None] + dn * ((T - .45) * high)[..., None]
        h = lift + .010 * T + bulge * wide * (1 - U ** 2) * .9 - .35 * wide * .10; C = c + n * h[..., None]; q = np.arange(a * b).reshape(a, b); f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); rim = np.concatenate([q[:, 0], q[-1, 1:], q[-2::-1, -1], q[0, -2:0:-1]]); R = C.reshape(-1, 3)[rim]; m = len(rim); k = a * b; low = R - n * .006; i = np.arange(m); j = (i + 1) % m
        V = np.r_[C.reshape(-1, 3), R, low]; F = np.r_[f, np.stack([k + i, k + j, k + m + j, k + m + i], 1)]; e = np.maximum(abs(U) ** 6, T ** 9).ravel(); s.add(kind, V, F, p, np.r_[e, np.ones(m), np.zeros(m)])
        if rivets: [s.rivet(p + x * u * wide * .32 - dn * high * .36 + n * (lift + bulge * wide * .5 + .002), n, .0048 + .06 * (wide - .05)) for u in (-1, 1)]
    def layer(s, pick, off, mat, name, thick=.0):
        """a skin of mail over the chosen part of the hide"""
        F = s.F[pick[s.F].all(1)]; u, k = np.unique(F, return_inverse=True); F = k.reshape(F.shape); V = s.V[u] + s.N[u] * off; o = FM.flat_mesh(name, V, F, mat, dict(rest=s.V[u])); s.done.append((o, EL.Skin(V, s.W[u]))); return u, F
    def trim(s, P, r=.012, kind='gilt', off=.012):
        """a rolled edge along points on the hide; each short piece follows its own place"""
        P = EL.spline(np.asarray(P), 6); i = s.kd.query(P, k=8)[1]; n = np.array([unit(s.N[q].mean(0)) for q in i]); X, F, t = FM.pipe(P + n * off, np.full(len(P), r), 10); w = s.W[i].mean(1); q = s.P[kind]; q['V'].append(X); q['F'].append(F + q['n']); q['n'] += len(X); q['w'].append(np.repeat(w, 10, 0)); q['rest'].append(X); q['edge'].append(np.zeros(len(X))); q['own'].append(np.zeros(len(X)))

    def head(s):
        c = hp(1.66, 0, 2.42); D = math.radians; eye = lambda p: min(np.linalg.norm(p - e) for e in s.eyes); ok = lambda p: eye(p) > .205 and p[2] > 1.86
        def at(az, el): d = V3(math.cos(D(el)) * math.cos(D(az)), math.cos(D(el)) * math.sin(D(az)), math.sin(D(el))); return s.ray(c + d * 1.2, -d)
        lim = lambda el: np.interp(el, [-34, -20, 0, 14, 30, 50, 66], [24, 34, 46, 62, 66, 66, 60])      # how far round to the temples
        for row, el in enumerate(np.arange(66, -36, -5.6)):      # like tiles: every second row moved by half a plate, no line down the middle
            m = lim(el); r = at(0, el); rad = np.linalg.norm(r[0] - c) * math.cos(D(el)); wide = .060; n = max(1, int(round(D(2 * m) * rad / wide / 2))); step = 2 * m / (2 * n)
            for k in np.arange(-n, n + 1) + (.5 if row % 2 else 0.):
                if k > n: continue
                a = k * step; q = at(a, el)
                if q is None or not ok(q[0]): continue
                p, nn = q; q2 = at(a, el - 4); down = unit(q2[0] - p); s.plate(p, nn, down, wide * 1.02, .088, 'plate')
        d = s.V - c; az = np.degrees(np.arctan2(d[:, 1], d[:, 0])); el = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))); ey = np.min([np.linalg.norm(s.V - e, axis=1) for e in s.eyes], 0); s.hpick = (abs(az) < lim(el) + 3) & (el > -36) & (el < 70) & (ey > .238) & (s.b.S['head'] + s.b.S['trunk'] > .6); s.leather = mail(); s.layer(s.hpick, .007, s.leather, 'mailhead')
        for sd in (1, -1):      # rolled edge: from the crown round the temple, about the eye, to the cheek
            L = []
            for el_ in np.arange(68, -35, -4.): q = at(sd * (lim(el_) + 2), el_); L.append(q[0])
            L = np.array(L); e = s.eyes[0 if sd > 0 else 1]; dd = L - e; r = np.linalg.norm(dd, axis=1); k = r < .200; L[k] = e + dd[k] / r[k][:, None] * .200; L = np.array([s.V[s.kd.query(x)[1]] for x in L]); L = np.r_[L[:1], (L[:-2] + 2 * L[1:-1] + L[2:]) / 4, L[-1:]]; s.trim(L, .011)
            a = np.linspace(D(-150), D(150), 16)
        q = at(0, 68); L = [at(a, 68)[0] for a in np.linspace(-62, 62, 13)]; s.trim(L, .012)
        # the boss on the brow: three steps, a ring of studs, a short point
        p, n = at(0, 9); s.boss(p + n * .010, n, .155)
    def cheek(s):
        """two straps over the cheek, from the plates back to the ear, red with a gilt edge and small drops: the bare side of the head has something to say"""
        for sd in (1, -1):
            for pts, drop in (([(1.93, 2.30), (1.84, 2.20), (1.73, 2.14), (1.60, 2.13)], 1), ([(1.90, 2.17), (1.82, 2.04), (1.72, 1.97), (1.60, 1.96)], 0)):
                Q = EL.spline([(x, 0, z) for x, z in pts], 5); P = [s.ray(hp(x, 1.5 * sd, z), (0, -sd, 0)) for x, _, z in Q]; P = [p for p in P if p]
                if len(P) < 4: continue
                C_ = [p[0] for p in P]; s.trim(C_, .015, 'hem', .010); [s.trim([p + V3(0, 0, e) for p in C_], .0055, 'gilt', .014) for e in (.017, -.017)]
                for p, n in P[1::3]:
                    s.rivet(p + n * .020, n, .011)
                    if drop: V, F = FM.ball((0, 0, 0), .013, 10); s.add('gilt', V * [1, 1, 1.7] + p + n * .020 - V3(0, 0, .045), F, p)
    def boss(s, p, n, R, point=True):
        prof = [(1., 0), (1.02, .05), (.96, .10), (.86, .11), (.82, .17), (.62, .24), (.56, .23), (.52, .32), (.30, .44), (.26, .43), (.20, .60)] + ([(.13, .95), (.06, 1.45), (.004, 1.85)] if point else [(.10, .64), (.004, .66)]); m = 48; x = unit(np.cross(n, (0, 1, .1))); y = np.cross(n, x); a = np.arange(m) * 2 * math.pi / m; ram = unit(np.array((1., 0., -.10)) + .18 * n); V = np.concatenate([p + n * min(h, .50) * R + ram * max(h - .50, 0) * R * 1.15 + (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) * r * R for r, h in prof]); i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(m), indexing='ij'); k = (j + 1) % m; F = np.stack([i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j], -1).reshape(-1, 4); s.add('gilt', V, F, p)
        for a in np.arange(18 if point else 10) * 2 * math.pi / (18 if point else 10): s.rivet(p + n * .13 * R + (math.cos(a) * x + math.sin(a) * y) * R * .91, n, R * .055)
        for a in np.arange(12 if point else 7) * 2 * math.pi / (12 if point else 7): s.rivet(p + n * .25 * R + (math.cos(a) * x + math.sin(a) * y) * R * .68, n, R * .07)
    def band(s, c, fw, side, u, r, half, far):
        """one smooth ring of brass across the trunk, with a rolled edge above and below and a row of studs; every point follows the hide under it"""
        A = np.linspace(-86, 86, 45); T = np.linspace(-1, 1, 7); G = np.full((45, 7, 3), np.nan); N = np.zeros((45, 7, 3)); W = np.zeros((45, 7, s.W.shape[1]))
        for i, a in enumerate(A):
            dr = fw * math.cos(math.radians(a)) + side * math.sin(math.radians(a))
            for j, t in enumerate(T):
                h = s.ray(c + u * t * half + dr * .8, -dr)
                if h is None or np.linalg.norm(h[0] - c - u * t * half) > far * r: continue
                G[i, j] = h[0]; N[i, j] = h[1]; W[i, j] = s.W[s.kd.query(h[0], k=8)[1]].mean(0)
        ok = np.isfinite(G[:, :, 0]).all(1); i0 = i1 = 22
        if not ok[22]: return
        while i0 > 0 and ok[i0 - 1]: i0 -= 1
        while i1 < 44 and ok[i1 + 1]: i1 += 1
        G, N, W = G[i0:i1 + 1], N[i0:i1 + 1], W[i0:i1 + 1]; m = len(G)
        for _ in range(3): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
        N /= np.linalg.norm(N, axis=2)[..., None]; C = G + N * (.021 + .007 * (1 - T ** 2))[None, :, None]; q = np.arange(m * 7).reshape(m, 7); f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); s.addw('gilt', C.reshape(-1, 3), f, W.reshape(-1, W.shape[2]))
        for j in (0, 6): P = G[:, j] + N[:, j] * .021; X, F, _ = FM.pipe(P, np.full(m, .0075), 10); s.addw('gilt', X, F, np.repeat(W[:, j], 10, 0))
        for i in range(2, m - 1, 4): s.rivet(C[i, 3], N[i, 3], .0075, w=W[i, 3])
    def addw(s, kind, X, F, w): q = s.P[kind]; q['V'].append(X); q['F'].append(np.asarray(F) + q['n']); q['n'] += len(X); q['w'].append(w); q['rest'].append(X); q['edge'].append(np.zeros(len(X))); q['own'].append(np.zeros(len(X)))
    def trunk(s, end=.74):
        d = TIP - TB; L = np.linalg.norm(d); u = unit(d); fw = unit(np.cross((0, 1, 0), u)); fw = fw if fw[0] > 0 else -fw; side = V3(0, 1, 0)
        t = -.175; k = 2; q = (s.V - TB) @ u / L; ang = np.degrees(np.arctan2((s.V - TB) @ side, (s.V - TB - np.outer(q * L, u)) @ fw)); ey = np.min([np.linalg.norm(s.V - e, axis=1) for e in s.eyes], 0); s.layer((s.b.S['trunk'] + s.b.S['head'] > .5) & (ey > .238) & (s.V[:, 0] > 1.98) & (np.abs(s.V[:, 1]) < .30) & (q > -.24) & (q < end + .015) & (abs(ang) < np.where(q < .30, 112, 88)), .006, s.leather, 'mailtrunk'); edges = {1: [], -1: []}
        while t < end:
            if k % 5 == 4: s.band(TB + d * t, fw, side, u, EL.TR(t), (.080 - .058 * t) * .60, 1.45 if t > .16 else 1.9 if t > -.085 else 2.3); t += (.080 - .058 * t) * .82 / L; k += 1; continue
            r = EL.TR(t); m = 7 if t < .45 else 5; wide = math.pi * r * 1.02 / m * 1.04; high = .080 - .058 * t
            for a in (np.arange(m) - (m - 1) / 2) * 172 / m:
                dr = fw * math.cos(math.radians(a)) + side * math.sin(math.radians(a)); h = s.ray(TB + d * t + dr * .8, -dr)
                if h is None or np.linalg.norm(h[0] - TB - d * t) > (1.45 if t > .16 else 1.9 if t > -.085 else 2.3) * r: continue
                s.plate(h[0], h[1], u, wide, high * 1.25, 'gilt' if k % 5 == 4 else 'plate', .010, .09, rivets=t < .45)
            t += high * .82 / L; k += 1
        for sd in (1, -1):
            P = []
            for t in np.linspace(.05, end, 26): dr = fw * math.cos(1.54) + side * sd * math.sin(1.54); h = s.ray(TB + d * t + dr * .8, -dr); P.append(h[0]) if h else None
            s.trim(P, .009)
        P = []
        for a in np.linspace(-88, 88, 15): dr = fw * math.cos(math.radians(a)) + side * math.sin(math.radians(a)); h = s.ray(TB + d * end + dr * .8, -dr); P.append(h[0])
        s.trim(P, .010)
    def breast(s):
        """rows of larger plates from the throat over breast and shoulders, a red hem below"""
        c = lambda z: V3(.62, 0, z); D = math.radians; lo = lambda a: 1.50 + .10 * (abs(a) / 100) ** 2; hi = lambda a: 2.10 + .45 * min(1, abs(a) / 70); wide = .092
        hd = s.b.S['head'] + s.b.S['trunk']
        def at(a, z):      # from inside outwards, so that jaw and trunk before the breast are not met; None where the head begins
            d = V3(math.cos(D(a)), math.sin(D(a)), 0); q = s.ray(c(z), d); return None if q is None or hd[s.kd.query(q[0], k=6)[1]].mean() > .38 else q
        rows = np.arange(2.52, 1.50, -.098)
        for j, z in enumerate(rows):
            a = -104. + (j % 2) * 3.
            while a < 104:
                q = at(a, z)
                if q is None: a += 5; continue
                r = np.hypot(*(q[0] - c(z))[:2]); inc = max(.35, abs(q[1] @ V3(math.cos(D(a)), math.sin(D(a)), 0)))
                if lo(a) + .03 < z < hi(a): s.plate(q[0], q[1], V3(0, 0, -1), wide, .128, 'plate', .016, .07)
                a += math.degrees(wide * .98 * inc / r)
        x = s.V - c(0); a = np.degrees(np.arctan2(x[:, 1], x[:, 0])); sel = (abs(a) < 106) & (s.V[:, 2] > np.vectorize(lo)(a)) & (s.V[:, 2] < np.vectorize(hi)(a) + .04) & (hd < .40); s.layer(sel, .012, mail(), 'mailbreast')
        P = [at(a, lo(a)) for a in np.linspace(-104, 104, 40)]; P = [p[0] for p in P if p]; s.trim(P, .026, 'hem', .014); s.trim([p + V3(0, 0, .035) for p in P], .010, 'gilt', .020)
        for i in range(0, 40, 1):      # brass drops along the hem
            a = -98 + i * 5.; q = at(a, lo(a) - .045)
            if a < 99 and q: V, F = FM.ball((0, 0, 0), .017, 10); s.add('gilt', V * [1, 1, 1.5] + q[0] + q[1] * .022, F, q[0])
    def ankles(s):
        """a brass ring with small bells above each foot"""
        for leg, q in (('hand', EL.FORE[3]), ('pes', EL.HIND[3])):
            for sd, k in ((1, 'L'), (-1, 'R')):
                w = np.zeros(s.W.shape[1]); w[s.b.J.index(leg + k)] = 1; c = V3(q[0] - .01, sd * q[1], .27); P = []
                for a in np.linspace(0, 2 * math.pi, 40, endpoint=False): d = V3(math.cos(a), math.sin(a), 0); h = s.ray(c, d); P.append(h[0] + d * .012 if h else c + d * .16)
                P = np.array(P); [s.add('gilt', *(lambda x: (x[0], x[1]))(FM.pipe(np.r_[P, P[:2]] + [0, 0, z], np.full(42, r), 10)), c, w=w) for z, r in ((0, .017), (.034, .010), (-.034, .010))]
                for p in P[::3]: V, F = FM.ball((0, 0, 0), .020, 10); s.add('gilt', V + p + (p - c) * .06 + [0, 0, -.058], F, c, w=w)
    def tusks(s):
        """steel sleeves with a brass collar and a point"""
        w = np.zeros(s.W.shape[1]); w[s.b.J.index('head')] = 1
        for sd in (1, -1):
            c, r = EL.tusk(sd); q = np.linspace(0, 1, len(c)); k = np.linspace(.80, 1, 22); P = np.stack([np.interp(k, q, c[:, i]) for i in range(3)], 1); rr = np.interp(k, q, r); e = P[-1] - P[-2]; e = unit(e); P = np.r_[P, [P[-1] + e * .05, P[-1] + e * .12]]; rr = np.r_[np.maximum(rr + .005, .020 * (1 - (k - .80) / .20) + .012), .010, .0012]; V, F, _ = FM.pipe(P, rr, 26); s.add('gilt', V, F, c[-1], w=w, own=.9)
            p = P[0]; t = unit(P[1] - P[0]); z = np.array((-.030, -.030, -.018, -.010, .0, .010, .018, .030, .030)); R0 = rr[0]; V, F, _ = FM.pipe(p + t * z[:, None], R0 + np.array((-.006, .008, .013, .008, .010, .008, .013, .008, -.004)), 30); s.add('gilt', V, F, p, w=w)
    def build(s):
        s.head(); s.cheek(); s.trunk(); s.breast(); n0 = s.P['gilt']['n']; s.tusks(); s.tusk_part = (n0, s.P['gilt']['n']); s.ankles()
        for k, q in s.P.items():
            V = np.concatenate(q['V']); o = FM.flat_mesh(k, V, np.concatenate(q['F']), s.M[k], dict(rest=np.concatenate(q['rest']), edge=np.concatenate(q['edge']), own=np.concatenate(q['own']))); s.done.append((o, EL.Skin(V, np.concatenate(q['w'])))); print('armour', k, len(q['V']), flush=True)
        return s
    def to(s, rec):
        for o, sk in s.done: o.data.vertices.foreach_set('co', sk(rec['B']).ravel()); o.data.update()
