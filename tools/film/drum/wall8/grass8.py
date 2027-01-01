"""The ground before the wall of scene 8: dry grass in clumps at the foot of the wall and in the front corners, weeds and small flowers, plants in the lowest joints, a trodden path with footprints, straw and cracks.
All of it grows out of its own random numbers, so that nothing else in the scene changes. x counts from the wall towards the camera, y along the wall."""
import math, numpy as np
from opening_film import *
import opening_cloth as OC
from opening_elephant import speck
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
X1, Y0, Y1 = 6.6, -9.6, 9.0
GUARDS = ((2.6, -4.2), (3.4, -5.2), (1.7, -3.3), (1.7, 3.0), (3.1, 3.9), (4.5, 2.5))
nz = lambda x, y, s, k=0: speck(np.stack([x + 11.3 * k, y - 7.1 * k, 0 * x + 3.7 * k], -1), s)
way = lambda y: 2.55 + .35 * np.sin(y * .55 + .6) + .15 * np.sin(y * 1.7)      # the middle of the path
def path(x, y): return np.exp(-(np.abs(x - way(y)) / (1.05 + .25 * np.sin(y * .9))) ** 4)
def base(x, y): return .03 * (speck(np.stack([x, y, 0 * x], -1), .7) - .5) + .014 * (speck(np.stack([x, y, 0 * x], -1), 5.) - .5)

def corner(x, y): return ss(x, 3.3, 4.5) * (.12 + .88 * ss(np.abs(y + .9), 1.3, 3.2))      # the two lower corners of the picture
def density(x, y):
    """how much grows at a place, 0..1"""
    n = ss(nz(x, y, 1.15), .34, .66); m = ss(nz(x, y, 3.2, 1), .25, .7)
    foot = np.exp(-(np.maximum(x - .04, 0) / .62) ** 2) * (.38 + .62 * ss(nz(x, y, .9, 2), .30, .58))
    front = corner(x, y) * (.35 + .65 * n)
    stray = (.30 + .56 * n) * (.42 + .58 * m) * (1 - .26 * path(x, y))      # it grows wherever it is let
    d = np.maximum(np.maximum(foot, front) * (.45 + .55 * m), stray)
    for gx, gy in GUARDS: d = np.maximum(d, .78 * np.exp(-(((x - gx) / .75) ** 2 + ((y - gy) / .85) ** 2) ** 2) * (.45 + .55 * ss(nz(x, y, 2.4, 7), .3, .6)))
    for gx, gy in GUARDS: d = d * (1 - .30 * np.exp(-(((x - gx) / .30) ** 2 + ((y - gy) / .34) ** 2)))
    return np.clip(d, 0, 1)

# ------------------------------------------------------------------ what the moment does to it
def shake(x, y, f, blows):
    """(push x, push y) in parts of the blade's length: a breath of wind, and the air of the two blows and of the burst"""
    t = f / 24; w = .05 * np.sin(1.7 * t + .8 * x + .5 * y) + .035 * np.sin(3.9 * t + 2.1 * y + x); px, py = .3 * w, w
    for tb, a, wide in ((blows[0], .22, 2.0), (blows[1], .42, 2.8), (blows[2], 1.15, 4.0)):
        q = t - tb / 24 - x / 14; on = q > 0; k = np.where(on, a * np.minimum(1, q / .05) * np.exp(-np.maximum(q, 0) / .42) * np.cos(np.maximum(q, 0) * 7.5) , 0) * np.exp(-((y - .1) / wide) ** 2) * np.exp(-x / 5.); dy = np.clip((y - .1) / 2.2, -1, 1); px, py = px + k * .85, py + k * .75 * dy
    return px, py
def pressed(x, y, f, TT, half, first):
    """0..1: what the fallen stones have beaten down so far; where the wall came out and the elephant walks it lies flat"""
    out = np.zeros(len(x)); P = np.c_[x, y]
    for q in range(first, int(min(f, 110)) + 1):
        T = TT[q]; low = np.flatnonzero((half > .07) & (T[:, 2] - half * .9 < .22) & (T[:, 0] > -.3) & (T[:, 0] < X1 + 1))
        if not len(low): continue
        d = np.hypot(P[:, None, 0] - T[low, 0], P[:, None, 1] - T[low, 1]); out = np.maximum(out, (d < half[low] * 1.05 + .06).any(1) * 1.)
    return out
def flat_by_burst(x, y, f, burst):
    return float(ss(f, burst - 1, burst + 5)) * (1 - ss(np.abs(y - .1), 2.1, 3.3)) * (.90 - .52 * ss(x, 1.2, 3.4))

# ------------------------------------------------------------------ the blades
SEG = 4
def blades(r, cx, cy, n, high, wide):
    k = np.repeat(np.arange(len(cx)), n); m = len(k); a = r.uniform(0, 2 * math.pi, m); rad = wide[k] * r.random(m) ** .7; a2 = a + r.normal(0, .5, m); dry = r.beta(1.5, 1.1, len(cx))[k] * .66 + .38 * r.random(m)
    return dict(c=k, x=cx[k] + rad * np.cos(a), y=cy[k] + rad * np.sin(a), az=a2, L=high[k] * r.uniform(.45, 1.12, m), th=r.uniform(.02, .24, m) + .5 * rad, b=r.uniform(.15, 1.05, m) ** 1.3, w=r.uniform(.0016, .0034, m), dry=np.clip(dry, 0, 1), q=r.random(m))
def grow(B, xw, press, push, z0):
    c = B['c']; p = press[c]; L = B['L'] * (1 - .25 * p); th = B['th'] + p * 1.18; b = B['b'] * (1 - .6 * p); ca, sa = np.cos(B['az']), np.sin(B['az']); pos = np.stack([B['x'], B['y'], z0[c] - .012], 1); V = []; d = np.stack([ca, sa], 1); side = np.stack([-sa, ca, 0 * ca], 1)
    for j in range(SEG + 1):
        t = j / SEG; an = np.minimum(1.60, th + b * t * 1.1); ex = np.stack([push[0][c], push[1][c]], 1) * (t ** 1.3)[:, None] if np.ndim(t) else np.stack([push[0][c], push[1][c]], 1) * t ** 1.3 * (1 - p)[:, None]
        if j: s = np.c_[d * np.sin(an)[:, None] + ex, np.cos(an)]; s /= np.linalg.norm(s, axis=1)[:, None]; pos = pos + s * (L / SEG)[:, None]; pos[:, 2] = np.maximum(pos[:, 2], z0[c] + .004)
        w = B['w'] * ((1 - t ** 1.7) * .95 + .05); V += [pos - side * w[:, None], pos + side * w[:, None]]
    V = np.stack(V, 1); V[..., 0] += xw; n = len(V); F = np.concatenate([np.array([2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2]) + 2 * (SEG + 1) * np.arange(n)[:, None] for j in range(SEG)]); return V.reshape(-1, 3), F
def grass_mat():
    n = Mat('drygrass'); c = n.col('c'); bs = n.b; n.set(Base_Color=c, Roughness=.62, Specular_IOR_Level=.25); tr = n.N.new('ShaderNodeBsdfTranslucent'); mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .38; n.L.new(c, tr.inputs[0]); n.L.new(bs.outputs[0], mx.inputs[1]); n.L.new(tr.outputs[0], mx.inputs[2]); n.L.new(mx.outputs[0], n.o.inputs[0]); return n.m
GREEN, OLIVE, STRAW, PALE = (np.array(q) for q in ((.075, .130, .030), (.145, .170, .046), (.40, .285, .115), (.55, .43, .22)))
def tint(dry, q):
    d = dry[:, None] * (.62 + .38 * (dry[:, None] > .80)); return np.where(d < .40, GREEN + (OLIVE - GREEN) * d / .40, np.where(d < .75, OLIVE + (STRAW - OLIVE) * (d - .40) / .35, STRAW + (PALE - STRAW) * (d - .75) / .25)) * (.78 + .44 * q[:, None])

def leaf(p, d, up, L, w, sag=.35):
    """a small leaf of six points, folded along its middle"""
    s = np.cross(d, up); s /= np.linalg.norm(s) + 1e-9; m = p + d * L * .5; e = p + d * L - np.array([0, 0, sag * L * .5]); return [p, m + s * w + up * w * .35, e, m - s * w + up * w * .35, m]
LF = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
def weeds(ids, place, z0):
    """rosettes, little branching weeds and small flowers on thin stems"""
    V, F, C = [], [], []
    def add(P, faces, col): k = len(V); V.extend(P); F.extend([tuple(k + i for i in f) for f in faces]); C.extend([col] * len(P))
    for w_, (x, y), z in zip(ids, place, z0):      # every weed has its own random numbers: when one goes, the others stay as they are
        r = np.random.default_rng(83000 + int(w_)); kind, size = int(r.integers(0, 3)), r.uniform(.7, 1.25)
        o = np.array([x, y, z]); g = np.array((.060, .105, .030)) * r.uniform(.8, 1.35) + np.array((.03, .02, 0)) * r.random(); up = np.array([0, 0, 1.])
        if kind == 0:
            for i in range(int(r.integers(8, 14))): a = r.uniform(0, 6.28); e = r.uniform(.12, .6); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); add(leaf(o, d, up, size * r.uniform(.06, .12), size * r.uniform(.012, .019)), LF, g * r.uniform(.8, 1.2))
        for i in range(int(r.integers(3, 7)) if kind else int(r.integers(0, 3))):
            a = r.uniform(0, 6.28); e = r.uniform(.9, 1.45); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); L = size * r.uniform(.10, .24); s = np.cross(d, up); s /= np.linalg.norm(s); tip = o + d * L; w = .0014; add([o - s * w, o + s * w, tip + s * w * .6, tip - s * w * .6], [(0, 1, 2), (0, 2, 3)], g * .9)
            for j in range(int(r.integers(4, 9)) if kind else 1): h = r.uniform(.2, .95); a2 = r.uniform(0, 6.28); d2 = np.array([math.cos(a2), math.sin(a2), .35]); d2 /= np.linalg.norm(d2); add(leaf(o + d * L * h, d2, up, size * r.uniform(.022, .048), size * r.uniform(.006, .011)), LF, g * r.uniform(.85, 1.25))
            if kind == 2 or not kind:      # a flower, as broad as a fingernail
                col = np.array([(.78, .58, .06), (.74, .70, .58), (.42, .24, .50)][int(r.choice(3, p=(.5, .38, .12)))]); n_ = d * .6 + up * .4; n_ /= np.linalg.norm(n_); u = np.cross(n_, [1, .2, 0]); u /= np.linalg.norm(u); v = np.cross(n_, u); R_ = r.uniform(.007, .012)
                for q in range(5): b = q * 1.2566; d3 = u * math.cos(b) + v * math.sin(b); s3 = np.cross(n_, d3); add([tip, tip + d3 * R_ * .7 + s3 * R_ * .42 + n_ * .002, tip + d3 * R_ * 1.25 + n_ * .003, tip + d3 * R_ * .7 - s3 * R_ * .42 + n_ * .002], [(0, 1, 2), (0, 2, 3)], col)
    return np.array(V), np.array(F), np.array(C)
def joint_plant(r, p, size):
    """a little plant that has taken root in a joint and hangs out of it towards the light"""
    V, F, C = [], [], []; out = np.array([1., 0, 0]); up = np.array([0, 0, 1.]); g = np.array((.070, .115, .034))
    def add(P, faces, col): k = len(V); V.extend(P); F.extend([tuple(k + i for i in f) for f in faces]); C.extend([col] * len(P))
    for i in range(int(17 * size)):
        d = out * r.uniform(.5, 1.) + np.array([0, r.normal(0, .65), r.normal(.45, .45)]); d /= np.linalg.norm(d); L = size * r.uniform(.10, .30); q = np.array(p) + np.array([0, r.normal(0, .04 * size), 0]); n = 7; w = .0016
        for j in range(n):
            e = q + d * L / n; d = d + np.array([0, 0, -.16]); d /= np.linalg.norm(d); s = np.cross(d, out + .01); s /= np.linalg.norm(s) + 1e-9; add([q - s * w, q + s * w, e + s * w, e - s * w], [(0, 1, 2), (0, 2, 3)], np.array((.10, .085, .040))); q = e
            for _ in range(3): a = r.normal(0, 1, 3) + d * .8 + out * .5; a /= np.linalg.norm(a); add(leaf(q, a, up, size * r.uniform(.022, .046), size * r.uniform(.007, .013)), LF, g * r.uniform(.7, 1.35) + np.array((.05, .03, 0)) * r.random() ** 3)
    return np.array(V), np.array(F), np.array(C)

# ------------------------------------------------------------------ the earth
def earth(xw):
    h = .022; x, y = np.arange(-.10, X1 + .001, h), np.arange(Y0, Y1 + .001, h); X, Y = np.meshgrid(x, y, indexing='ij'); Z = base(X + xw, Y); way_ = path(X, Y); r = np.random.default_rng(81)
    Z = Z + .016 * np.exp(-(np.maximum(X, 0) / .28) ** 2) + .012 * (nz(X, Y, 9., 3) - .5) * (1 - .6 * way_) + .006 * (nz(X, Y, 22., 4) - .5) - .010 * way_
    D = 0 * Z; soft = 0 * Z
    for i in range(150):      # footprints: most go along the path, old ones are nearly gone
        yy = r.uniform(Y0 + .5, Y1 - .5); xx = way(yy) + r.normal(0, .55); a = (math.pi / 2 if r.random() < .5 else -math.pi / 2) + r.normal(0, .30) if r.random() < .85 else r.uniform(0, 6.28); dp = .011 * r.uniform(.25, 1.); i0, i1 = np.searchsorted(x, (xx - .25, xx + .25)); j0, j1 = np.searchsorted(y, (yy - .25, yy + .25)); U, W_ = X[i0:i1, j0:j1] - xx, Y[i0:i1, j0:j1] - yy; u, v = U * math.cos(a) + W_ * math.sin(a), -U * math.sin(a) + W_ * math.cos(a)
        wd = .040 + .010 * np.tanh(u * 18); e = (u / .125) ** 2 + (v / wd) ** 2; D[i0:i1, j0:j1] += dp * (-np.exp(-e ** 2.2) + .35 * np.exp(-((np.sqrt(e) - 1.25) / .22) ** 2)); soft[i0:i1, j0:j1] += np.exp(-e ** 2.2) * dp / .011
    Z = Z + np.clip(D, -.014, .008)
    for gx, gy in GUARDS: e = np.exp(-(((X - gx) / .42) ** 2 + ((Y - gy) / .42) ** 2) ** 2); Z = Z * (1 - e) + e * .009      # firm under the guards' shoes
    V = np.stack([X + xw, Y, Z + .004], -1); gr = density(X.ravel(), Y.ravel())
    n = Mat('wallearth'); p = n.node('NewGeometry'); wy, dn, ft = n.attr('way', False), n.attr('grow', False), n.attr('foot', False); a_, b_, c_ = n.noise(p, .9, 6, .65), n.noise(p, 3.6, 6, .68), n.noise(p, 34., 5, .7)
    col = n.mix(n.map(a_, .36, .64), '#a37c4e', '#7c5a38'); col = n.mix(n.map(b_, .46, .70, 0, .75), col, '#5f452c'); col = n.mix(n.map(n.noise(p, 2.1, 5, .6), .56, .74, 0, .55), col, '#c2a070'); col = n.mix(n.f('MULTIPLY', wy, n.map(b_, .30, .62, .25, .75)), col, '#b8935f'); col = n.mix(n.f('MULTIPLY', dn, .55), col, '#5d4a2c'); col = n.mix(n.f('MULTIPLY', ft, .35), col, '#6d5033'); col = n.mix(n.map(c_, .50, .72, 0, .45), col, '#cfae80')
    wob = n.v('ADD', p, n.v('SCALE', n.noise(p, 3., 3, out=1), .16)); k1 = n.node('TexVoronoi', feature='DISTANCE_TO_EDGE', Vector=wob, Scale=5.2); k2 = n.node('TexVoronoi', feature='DISTANCE_TO_EDGE', Vector=wob, Scale=13.); where = n.f('MULTIPLY', n.map(n.noise(p, .75, 4, .6), .47, .60), n.map(wy, .2, .8, 1., .35)); cr = n.f('MULTIPLY', n.f('MAXIMUM', n.map(k1, 0, .022, 1, 0), n.f('MULTIPLY', n.map(k2, 0, .030, 1, 0), .55)), where); col = n.mix(n.f('MULTIPLY', cr, .78), col, '#33230f')
    hgt = n.f('ADD', n.f('MULTIPLY', c_, .006), n.f('ADD', n.f('MULTIPLY', n.noise(p, 120., 3, .7), .0016), n.f('ADD', n.f('MULTIPLY', b_, .012), n.f('MULTIPLY', cr, -.010)))); n.set(Base_Color=col, Roughness=.95, Specular_IOR_Level=.2, Normal=n.bump(hgt, 1., 1.))
    flat_mesh('wallearth', V, OC.grid_faces(len(x), len(y)), n.m, dict(way=way_.ravel(), grow=gr, foot=np.clip(soft, 0, 1).ravel()))
    def level(px, py): i = np.clip(np.round((np.asarray(px) - x[0]) / h).astype(int), 0, len(x) - 1); j = np.clip(np.round((np.asarray(py) - y[0]) / h).astype(int), 0, len(y) - 1); return Z[i, j] + .004
    return level

def ground(f, xw, TT, half, blows, ST=None):
    """everything for picture f; half: half the size of every falling stone"""
    level = earth(xw); r = np.random.default_rng(82); m = grass_mat()
    n = 42000; cx, cy = r.uniform(.02, X1 - .1, n) ** 1., r.uniform(Y0 + .1, Y1 - .1, n); near = r.random(n) < .34; cx = np.where(near, .03 + np.abs(r.normal(0, .30, n)), cx); D = density(cx, cy); keep = r.random(n) < D ** 1.35 * np.where(near, .36, .17 + .30 * corner(cx, cy)); cx, cy, D = cx[keep], cy[keep], D[keep]
    nfoot = np.exp(-(cx / .5) ** 2); big = np.exp(r.normal(0, .32, len(cx))); high = np.where(cx > 3.3, .09 + .20 * D, .08 + .13 * D + .24 * nfoot * D) * big; high = np.clip(high, .04, np.where(cx > 3.3, .38, .68)); wide = np.clip(.025 + .16 * high * r.uniform(.6, 1.4, len(cx)), .02, .10); num = np.clip((18 + 56 * D * r.uniform(.4, 1.3, len(cx))).astype(int), 10, 80)
    for gx, gy in GUARDS: high = high * (1 - .45 * np.exp(-(((cx - gx) / .5) ** 2 + ((cy - gy) / .5) ** 2)))      # trodden where a guard stands
    high = high * (1 - .35 * path(cx, cy)); B = blades(r, cx, cy, num, high, wide); pr = np.maximum(pressed(cx, cy, f, TT, half, blows[1]), flat_by_burst(cx, cy, f, blows[2])); z0 = level(cx, cy); V, F = grow(B, xw, pr, shake(cx, cy, f, blows), z0); col = np.repeat(tint(B['dry'], B['q']), 2 * (SEG + 1), 0); up = np.tile(np.repeat(np.linspace(.55, 1.12, SEG + 1), 2), len(B['c']))[:, None]; flat_mesh('drygrass', V, F, m, {}, dict(c=np.clip(col * up, 0, 1)))
    w = r.random((900, 2)) * [X1 - .3, Y1 - Y0 - .4] + [.08, Y0 + .2]; w = w[r.random(900) < np.clip(density(w[:, 0], w[:, 1]) * .55 + .03, 0, 1) * (1 - .9 * path(w[:, 0], w[:, 1]))][:120]; ids = np.flatnonzero((pressed(w[:, 0], w[:, 1], f, TT, half, blows[1]) < .5) & (flat_by_burst(w[:, 0], w[:, 1], f, blows[2]) < .5)); w = w[ids]
    P, Q, C = weeds(ids, w, level(w[:, 0], w[:, 1])); P[:, 0] += xw; flat_mesh('weeds', P, Q, m, {}, dict(c=C), smooth=False)
    k = 1100; sx, sy = r.uniform(.05, X1 - .2, k), r.uniform(Y0 + .2, Y1 - .2, k); ok = r.random(k) < .35 + .65 * nz(sx, sy, 1.3, 6); sx, sy = sx[ok], sy[ok]; k = len(sx); a = r.uniform(0, 6.28, k); L = r.uniform(.03, .13, k); z = level(sx, sy) + .005; d = np.stack([np.cos(a), np.sin(a)], 1) * L[:, None] / 2; s = np.stack([-np.sin(a), np.cos(a)], 1) * r.uniform(.0010, .0020, k)[:, None]; bow = r.normal(0, .10, k)[:, None] * s / np.linalg.norm(s, axis=1)[:, None] * L[:, None]; c0 = np.stack([sx + xw, sy], 1)      # straw
    V = np.stack([np.c_[c0 - d - s, z], np.c_[c0 - d + s, z], np.c_[c0 + bow - s, z + .003], np.c_[c0 + bow + s, z + .003], np.c_[c0 + d - s, z + .001], np.c_[c0 + d + s, z + .001]], 1).reshape(-1, 3); F = np.concatenate([np.array(q) + 6 * np.arange(k)[:, None] for q in ((0, 1, 3, 2), (2, 3, 5, 4))]); flat_mesh('straw', V, F, m, {}, dict(c=np.repeat(PALE * r.uniform(.6, 1.15, k)[:, None], 6, 0)))
    if ST is not None: import green8; green8.vines(f, xw, TT, ST, blows, m)
    print('clumps', len(cx), 'blades', len(B['c']), 'weeds', len(w), flush=True)
