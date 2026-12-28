"""The watchman with the conch: grown in distance fields, fine enough for a near view. In metres, he faces +X, his feet stand on z = 0.
    python3 man.py      -> man.npz (surfaces: points, faces, colours, how far each point follows the lifting hands / the head) """
import numpy as np, math, sys
from scipy.ndimage import gaussian_filter
from opening_elephant import smin, cone, egg, nets, trilinear, speck, V3, R
from opening_people import face, HEADC, lin3, S0, closed
F32 = np.float32
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def grid(lo, hi, c): ax = [np.arange(l, h, c, F32) for l, h in zip(lo, hi)]; return ax, np.meshgrid(*ax, indexing='ij', sparse=True)
def ridge(p, s): n = speck(p, s); return (1 - np.abs(2 * n - 1)) ** 2
class Field:
    """A distance field that takes one piece after the other, each worked out only near itself."""
    def __init__(s, lo, hi, c): s.ax, _ = grid(lo, hi, c); s.lo = np.array([a[0] for a in s.ax], float); s.c = c; s.n = tuple(len(a) for a in s.ax); s.f = np.full(s.n, .05, F32)
    def add(s, fn, lo, hi, k=.0, cut=False):
        a = np.clip(((np.asarray(lo) - s.lo) / s.c).astype(int), 0, s.n); b = np.clip(((np.asarray(hi) - s.lo) / s.c).astype(int) + 2, 0, s.n)
        if (b <= a).any(): return
        P = np.meshgrid(*[s.ax[i][a[i]:b[i]] for i in range(3)], indexing='ij', sparse=True); w = tuple(slice(a[i], b[i]) for i in range(3)); d = fn(P).astype(F32); s.f[w] = -(smin(-s.f[w], d, k) if k else np.minimum(-s.f[w], d)) if cut else (smin(s.f[w], d, k) if k else np.minimum(s.f[w], d))
    def rod(s, a, b, ra, rb, k=.0, pad=.02): a, b = np.asarray(a, float), np.asarray(b, float); m = max(ra, rb) + pad; s.add(lambda P: cone(P, a, b, ra, rb), np.minimum(a, b) - m, np.maximum(a, b) + m, k)
    def twin(s): g = Field.__new__(Field); g.ax, g.lo, g.c, g.n = s.ax, s.lo, s.c, s.n; g.f = np.full(s.n, .05, F32); return g
    def mesh(s): V, F = nets(closed(s.f), s.lo, s.c); return V, F, s.normals(V)
    def normals(s, V):
        e = s.c; return unit(np.stack([trilinear(s.f, s.lo, s.c, V + e * np.eye(3)[i]) - trilinear(s.f, s.lo, s.c, V - e * np.eye(3)[i]) for i in range(3)], -1))
OUT = {}
def keep(name, V, F, col, lift=0., head=0., rest=None):
    n = len(V); col = np.broadcast_to(np.asarray(col, F32), (n, 3)); OUT.update({name + '_V': np.asarray(V, F32), name + '_F': np.asarray(F, np.int32), name + '_c': np.clip(col, 0, 1).astype(np.float16), name + '_l': np.broadcast_to(np.asarray(lift, F32), n).astype(np.float16), name + '_h': np.broadcast_to(np.asarray(head, F32), n).astype(np.float16), name + '_r': np.asarray(V if rest is None else rest, F32)}); print(name, n, flush=True)

# ------------------------------------------------------------------ the conch: Turbinella pyrum, drawn after the law of its growth (every whorl a scaled copy of the last)
L, ZCUT, TILT = .275, .024, R(19)
MOUTH = HEADC + V3(.106, 0, -.050); AX = V3(math.cos(TILT), 0, math.sin(TILT)); UP = V3(-math.sin(TILT), 0, math.cos(TILT)); NEAR = V3(0, -1, 0); APEX = MOUTH - AX * (ZCUT - .004)
_z = np.array([0, .10, .135, .17, .22, .29, .37, .46, .56, .66, .76, .86, .95, 1.0]) * L; _r = np.array([.0, .0, .30, .56, .80, .96, 1.0, .93, .76, .575, .425, .32, .25, .17]) * .066
from scipy.interpolate import PchipInterpolator
_P = PchipInterpolator(_z, _r); P1 = lambda z: np.where((z > 0) & (z < L), _P(np.clip(z, 0, L)), 0.); LIP = R(-75); GROW = math.log(1.62)
def shell_R(z, phi):
    """Radius of the shell at z along its axis (from the tip of the spire) and the angle phi (0 up, 90 degrees the side of the eye)."""
    q = ((np.asarray(phi) - LIP) / (2 * math.pi)) % 1; o = 0
    for n in range(6): s = np.exp(-GROW * (n + (1 - q)) * 1.) * math.exp(GROW * .5); s = np.minimum(s, 1.06) if n == 0 else s; o = np.maximum(o, s * P1(np.asarray(z) / np.maximum(s, .1) if n else np.asarray(z)))
    return o
def to_shell(p): d = np.asarray(p) - APEX; return d @ AX, np.arctan2(d @ NEAR, d @ UP), np.hypot(d @ NEAR, d @ UP)
def from_shell(z, phi, r): z, phi, r = [np.asarray(v, float)[..., None] for v in (z, phi, r)]; return APEX + z * AX + r * (np.cos(phi) * UP + np.sin(phi) * NEAR)
def conch():
    nz, na = 260, 420; z = ZCUT + (L - ZCUT) * np.linspace(0, 1, nz); a = LIP + np.linspace(0, 2 * math.pi, na); Z, A = np.meshgrid(z, a, indexing='ij'); r = shell_R(Z, np.where(A >= a[-1] - 1e-9, a[-1] - 1e-6, A)); r = np.maximum(gaussian_filter(r, (1.2, .8), mode=('nearest', 'nearest')), .0035)
    g = speck(np.stack([A * 26, Z * 30, 0 * Z], -1), 1.); fine = speck(np.stack([Z * 900, A * 3, 0 * Z + 4], -1), 1.); knob = np.exp(-((Z / L - .20) / .035) ** 2) * np.maximum(np.sin(A * 9), 0) ** 2; r = r + .0007 * (g - .5) + .0006 * (fine - .5) * (Z > .06) + .0022 * knob; P = from_shell(Z, A, r)
    # from the outside over the lip of the blow hole to the inside; the lip of the great opening is closed by a wall
    i = np.arange(nz * na).reshape(nz, na); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); V = [P.reshape(-1, 3)]; Fs = [F]; k = nz * na; hole = np.stack([from_shell(np.full(na, ZCUT + dz), a, r[0] * q) for dz, q in ((0., 1.), (-.0015, .92), (-.0012, .72), (.004, .62), (.012, .55))]); j = np.arange(5 * na).reshape(5, na) + k; Fs.append(np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 4)); V.append(hole.reshape(-1, 3)); k += 5 * na
    w = np.linspace(0, 1, 9); e0, e1 = P[:, 0], P[:, -1]; W = e0[:, None] * (1 - w)[None, :, None] + e1[:, None] * w[None, :, None]; mid = from_shell(Z[:, 0], np.full(nz, LIP + .55), np.maximum(r[:, 0] * .55, .003))[:, None]; W = W + (mid - W) * (np.sin(math.pi * w) ** .7)[None, :, None] * .75 * np.clip(np.linalg.norm(e0 - e1, axis=1) / .012, 0, 1)[:, None, None]; j = np.arange(nz * 9).reshape(nz, 9) + k; Fs.append(np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 4)); V.append(W.reshape(-1, 3))
    c = lin3('#e9dcc4')[None, None] * (.80 + .30 * g[..., None]); band = (speck(np.stack([Z * 260, A * 1.2, 0 * Z + 9], -1), 1.) - .5)[..., None]; c = c * (1 + .30 * band) ; st = np.clip(speck(np.stack([A * 5, Z * 60, 0 * Z + 2], -1), 1.) - .52, 0, 1)[..., None] * 1.5; c = c * (1 - st) + lin3('#a9713f') * st; d = np.clip(1 - (Z / L - ZCUT / L) / .10, 0, 1)[..., None] * .55; c = c * (1 - d) + lin3('#7a5a3c') * d
    ed = np.abs(np.gradient(np.gradient(r, axis=0), axis=0)); c = c * (1 - np.clip(ed / np.quantile(ed, .985), 0, 1) * .45)[..., None]
    keep('conch', np.concatenate(V), np.concatenate(Fs), np.concatenate([c.reshape(-1, 3), np.repeat(lin3('#4a3322')[None], 5 * na, 0), np.repeat(lin3('#c07a58')[None], nz * 9, 0)]), 1.)

# ------------------------------------------------------------------ hands that close round it
#        lengths of the three bones, thickness at knuckle, joints and tip
FING = [((.046, .027, .022), (.0112, .0098, .0088, .0074)), ((.050, .031, .024), (.0114, .0100, .0089, .0076)), ((.047, .029, .023), (.0108, .0094, .0084, .0072)), ((.037, .022, .020), (.0096, .0083, .0074, .0063))]
def walk(z, phi, dz, dphi, Ls, rs, lift=(.006, .0045, .003, .001)):
    """A finger laid on the shell: joints at the wanted distances from each other, each its own thickness above the surface."""
    at = lambda z, phi, h: from_shell(z, phi, shell_R(z, phi) * 1. + h); P = [at(z, phi, rs[0] + lift[0])]
    for k, l in enumerate(Ls):
        lo, hi = 0., 3.
        for _ in range(40):
            m = (lo + hi) / 2; q = at(z + dz * m, phi + dphi * m, rs[k + 1] + lift[k + 1]); lo, hi = (m, hi) if np.linalg.norm(q - P[-1]) < l else (lo, m)
        z, phi = z + dz * lo, phi + dphi * lo; P.append(at(z, phi, rs[k + 1] + lift[k + 1]))
    return np.array(P)
def one_hand(H, name, fing, wrist, thumb, back, elbow, col):
    """fing: four finger chains; wrist: its middle; thumb: chain; back: direction of the back of the hand."""
    wrist = np.asarray(wrist, float); mid = np.mean([f[0] for f in fing], 0); al = unit(mid - wrist); across = unit(fing[0][0] - fing[3][0]); back = unit(back - al * (back @ al)); seam = []
    f = Field(np.min([np.min(np.concatenate(list(fing) + [thumb]), 0), wrist, wrist + .05 * unit(elbow - wrist)], 0) - .045, np.max([np.max(np.concatenate(list(fing) + [thumb]), 0), wrist, wrist + .05 * unit(elbow - wrist)], 0) + .045, CELL)
    # palm: four rods from the wrist to the knuckles, flesh between them
    for i, ch in enumerate(fing): w0 = wrist + across * (.013 - .0087 * i) + al * .006; f.rod(w0 - back * .003, ch[0] - back * .004, .0155, .0125 + .0008 * (i < 3), .012)
    f.rod(mid + across * .016 - back * .009 - al * .018, mid - across * .020 - back * .009 - al * .020, .0115, .0105, .010); f.rod(wrist + al * .02 - back * .010 - across * .012, mid - across * .026 - al * .03 - back * .010, .015, .012, .012)      # ball of the little finger
    f.rod(wrist - al * .002, wrist + unit(elbow - wrist) * .06, .0225, .024, .018); f.rod(wrist + across * .010, wrist + unit(elbow - wrist) * .06 + across * .010, .0185, .021, .012); f.rod(wrist - across * .012, wrist + unit(elbow - wrist) * .06 - across * .010, .0180, .020, .012)
    f.add(lambda P: egg(P, wrist - across * .017 + back * .013 - al * .012, (.0085, .0085, .0085)), wrist - .05, wrist + .05, .010)      # knob of the ulna
    nails = []
    for i, (ch, (Ls, rs)) in enumerate(zip(fing, FING)):
        g = f.twin()
        side = unit(np.cross(ch[1] - ch[0], ch[2] - ch[1])); bk = []
        for k in range(3):
            d = unit(ch[k + 1] - ch[k]); o = unit(np.cross(d, side)); o = o * np.sign(o @ (ch[k] - (APEX + AX * ((ch[k] - APEX) @ AX)))); bk.append(o); a, b = ch[k], ch[k + 1]; m = (a + b) / 2 - o * .0012; ra, rb = rs[k], rs[k + 1]; rm = (ra + rb) / 2 * 1.03; g.rod(a, m, ra * .985, rm, .007); g.rod(m, b, rm, rb * .985, .007)
            if k < 2: g.add(lambda P, c=b + o * .0012, r=rb: egg(P, c, (r * .965,) * 3), b - .03, b + .03, .008)
        g.add(lambda P, c=ch[3] - bk[2] * .0010 - unit(ch[3] - ch[2]) * .003: egg(P, c, (rs[3] * 1.08,) * 3), ch[3] - .03, ch[3] + .03, .003)
        f.f = smin(f.f, g.f, .0022); seam.append((ch[1] + bk[0] * rs[1] * .8, unit(ch[2] - ch[0]), rs[1])); seam.append((ch[2] + bk[1] * rs[2] * .8, unit(ch[3] - ch[1]), rs[2])); seam.append((ch[0] + back * .010, al, .012)); nails.append((ch[2], ch[3], bk[2], rs[3])); f.add(lambda P, c=ch[0] + back * .0035: egg(P, c, (.0105,) * 3), ch[0] - .03, ch[0] + .03, .009)
        t0 = wrist + across * (.006 - .004 * i) + al * .015 + back * .0125; t1 = ch[0] - al * .012 + back * .0072; f.rod(t0, t1, .0022, .0026, .006)      # sinews
    tr = (.0165, .0124, .0110, .0096); g = f.twin(); side = unit(np.cross(thumb[1] - thumb[0], thumb[2] - thumb[1]) + 1e-6)
    for k in range(3): g.rod(thumb[k], thumb[k + 1], tr[k], tr[k + 1], .005)
    for j_, f_ in ((1, 1.10), (2, 1.13)): g.add(lambda P, c=thumb[j_], q=tr[j_] * f_: egg(P, c, (q,) * 3), thumb[j_] - .03, thumb[j_] + .03, .004)
    seam.append((thumb[1] + unit(thumb[1] - (APEX + AX * ((thumb[1] - APEX) @ AX))) * .010, unit(thumb[2] - thumb[0]), .013))
    d = unit(thumb[3] - thumb[2]); o = unit(np.cross(d, side)); o = o * np.sign(o @ (thumb[2] - (APEX + AX * ((thumb[2] - APEX) @ AX)))); g.add(lambda P: egg(P, thumb[3] - o * .001 - d * .003, (.0098,) * 3), thumb[3] - .03, thumb[3] + .03, .004); nails.append((thumb[2], thumb[3], o, .0095)); seam.append((thumb[2] + o * .008, d, .011))
    f.f = smin(f.f, g.f, .010); f.rod(thumb[0] + (thumb[1] - thumb[0]) * .3, fing[0][0] - al * .025 - back * .006, .0095, .009, .016)      # web of the thumb
    V, F, N = f.mesh(); dV = np.zeros(len(V)); shade = np.ones(len(V))
    for c, d, r in seam:      # creases over the joints
        q = V - c; t = q @ d; w = np.exp(-((q ** 2).sum(1) - t * t * .4) / (r * 1.0) ** 2); wr = np.sin(t * 2 * math.pi / .0030 + 2.2 * speck(V, 160.)); dV -= .00060 * w * np.maximum(wr, -.2); shade *= 1 - .34 * w * np.clip(wr, 0, 1) - .17 * w
    vein = ridge(V * [1, 1, 1], 34.) ** 6 * np.clip(N @ back, 0, 1) ** 2 * np.clip(1 - np.linalg.norm(V - (mid + wrist) / 2, axis=1) / .06, 0, 1); dV += .0011 * vein; dV += .00035 * (speck(V, 420.) - .5) + .0005 * (speck(V, 120.) - .5); V = V + N * dV[:, None]
    inner = np.clip(-(N @ back) * 1.4 - .1, 0, 1)[:, None] * .35; c = lin3(col) * (.86 + .28 * speck(V, 60.))[:, None] * shade[:, None]; c = c * (1 - inner) + lin3('#b98263') * inner; keep(name, V, F, c, 1.)
    NV, NF, k = [], [], 0
    for a, b, o, r in nails:      # a nail: a small curved shield, let into the back of the last bone
        d = unit(b - a); o = unit(o - d * (o @ d)); s = np.cross(d, o); u, v = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 21), indexing='ij'); an = u * 1.02; sq = (1 - np.abs(v) ** 3.5 * .35); p = b - d * .0012 + (np.sin(an * sq) * r * 1.02)[..., None] * s + ((np.cos(an * sq) * r * 1.02 + .0009 - .0016 * (np.maximum(np.abs(u), np.abs(v)) > .97)) - .0004 * v ** 2)[..., None] * o + (v * r * .92 * (1 - .16 * u ** 2 * (v > 0)))[..., None] * d; i = np.arange(17 * 21).reshape(17, 21) + k; NV.append(p.reshape(-1, 3)); NF.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); k += 17 * 21
    q = np.concatenate(NV); v = np.tile(np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 21), indexing='ij')[1].ravel(), len(nails)); w = np.clip((v - .72) / .15, 0, 1)[:, None]; uu = np.tile(np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 21), indexing='ij')[0].ravel(), len(nails)); rim = np.clip((np.maximum(np.abs(uu), -v) - .80) / .12, 0, 1)[:, None] * (1 - w); keep(name + '_nails', q, np.concatenate(NF), (1 - .55 * rim) * lin3('#8d5b45') * (1 - w) + lin3('#a68464') * w, 1.)
CELL = .0011
LIFTS = ((.007, .0115, .0095, .003), (.006, .0045, .0025, .0006), (.006, .0065, .0030, .0006), (.007, .0100, .0105, .0055))      # every finger bends in its own way
SKIN = '#8f5c3d'
def D(z, phi, h): return from_shell(z, R(phi), shell_R(z, R(phi)) + h)
def hands():
    global WR, WL, ER, EL_
    H = None
    # the right hand (near the eye) closes from the near side over the top, the first finger towards the lips
    fr = [walk(z, R(p), dz, R(-60), FING[i][0], FING[i][1], LIFTS[i]) for i, (z, p, dz) in enumerate(((.096, 99, .013), (.120, 104, .007), (.1405, 111, .002), (.159, 122, -.006)))]
    mid = np.mean([c[0] for c in fr], 0); WR = mid + (-UP * .080 + NEAR * .004 - AX * .034); th = np.array([WR + UP * .026 - AX * .020 - NEAR * .006, D(.088, 150, .015), D(.074, 124, .0125), D(.071, 92, .0100)])
    ER = elbow(S0 * [1, -1, 1], WR, V3(-.15, -.75, -1.)); one_hand(H, 'right', fr, WR, th, NEAR, ER, SKIN)
    # the left hand lies under it from the far side: its finger ends come up in front of us
    fl = [walk(z, R(p), dz, R(60), FING[i][0], FING[i][1], LIFTS[3 - i]) for i, (z, p, dz) in enumerate(((.184, 246, -.006), (.206, 238, .001), (.2255, 234, .005), (.2425, 231, .011)))]
    mid = np.mean([c[0] for c in fl], 0); WL = mid + (-UP * .076 + NEAR * .016 - AX * .016); th = np.array([WL + UP * .030 - AX * .006 + NEAR * .014, D(.206, 190, .0150), D(.214, 152, .0122), D(.224, 118, .0100)])
    EL_ = elbow(S0, WL, V3(-.10, .60, -1.)); one_hand(H, 'left', fl, WL, th, -NEAR, EL_, SKIN)
def elbow(s, w, hint, a=.292, b=.262):
    d = w - s; l = np.linalg.norm(d); u = d / l; q = (a * a - b * b + l * l) / (2 * l); k = math.sqrt(max(a * a - q * q, .0004)); p = hint - u * (hint @ u); return s + u * q + unit(p) * k

# ------------------------------------------------------------------ head
def head():
    c = .0021; lo, hi = HEADC + V3(-.15, -.13, -.19), HEADC + V3(.14, .13, .12); ax, P = grid(lo, hi, c); full = lambda v: np.broadcast_to(v, [len(a) for a in ax]).astype(F32); X, Y, Z = P; M = [X, abs(Y), Z]; h = HEADC; lo = np.array([a[0] for a in ax]); q = lambda x, y, z: h + V3(x, y, z)
    f = full(face(P, (.2, .3, 0, 0), 0)); f = smin(f, egg(M, q(.058, .040, -.044), (.030, .024, .024)), .02)      # cheeks full of breath
    f = smin(f, cone(M, q(.086, .012, .024), q(.060, .058, .020), .0085, .008), .012); f = smin(f, egg(M, q(.0735, .031, .006), (.0125, .0135, .0095)), .004)      # lids, closed
    f = -smin(-f, cone(M, q(.0865, .020, .0015), q(.080, .043, .0025), .0012, .0010), .002); f = smin(f, egg(P, q(.104, 0, -.048), (.012, .016, .010)), .006)
    # an ear with its rim and hollow
    e = q(-.008, .082, -.004); f = smin(f, egg(M, e, (.019, .008, .031)), .006); f = -smin(-f, egg(M, e + V3(.002, .0075, .003), (.0115, .0055, .019)), .003); f = smin(f, egg(M, e + V3(.013, .004, -.004), (.005, .005, .008)), .003); f = smin(f, egg(M, e + V3(.003, .001, -.031), (.009, .006, .010)), .004)
    nk = full(smin(cone(P, (-.030, 0, 1.38), (.002, 0, 1.545), .060, .055), cone(M, (.02, .02, 1.42), (-.02, .062, 1.55), .012, .014), .012)); f = smin(f, nk, .03); V, F = nets(closed(f), lo, c); g = np.stack(np.gradient(f, c), -1); N = unit(np.stack([trilinear(g[..., i], lo, c, V) for i in range(3)], -1)); V = V + N * (.0005 * (speck(V, 260.) - .5) + .0008 * (speck(V, 90.) - .5))[:, None]
    def d0(V, k):      # how far a point of the skin is from where the beard grows
        d = V - h; ay = np.abs(d[:, 1]); return np.maximum.reduce([d[:, 2] - (-.050 + np.clip(ay - .030, 0, 1) * .78 + np.clip(.050 - d[:, 0], 0, 1) * .62), -.004 - d[:, 0], -.125 - d[:, 2]]) if k == 'jaw' else np.maximum.reduce([.080 - d[:, 0], np.abs(d[:, 2] + .034 + ay * .25) - .0065, ay - .036])
    n_ = np.clip((V[:, 0] - h[0] - .083) / .01, 0, 1) * np.clip(1.6 - np.abs(V[:, 1]) / .016, 0, 1) * np.clip(1.7 - np.abs(V[:, 2] - h[2] + .008) / .022, 0, 1); V[:, 0] -= n_ * np.maximum(V[:, 0] - h[0] - .086, 0) * .38; V[:, 1] *= 1 - .28 * n_      # a finer nose
    dn = np.clip((1.555 - V[:, 2]) / .07, 0, 1); hw = 1 - dn * dn * (3 - 2 * dn); col = lin3(SKIN) * (.88 + .24 * speck(V, 45.))[:, None]; b = np.clip(1.4 - np.abs(V - q(.066, .055, -.03)) / .03, 0, 1).min(1)[:, None]; bd = np.maximum(np.exp(-np.maximum(d0(V, 'jaw'), 0) / .004), np.exp(-np.maximum(d0(V, 'mo'), 0) / .002))[:, None] * .80; keep('head', V, F, col * (1 - .1 * b) * (1 - bd) + lin3('#1a120c') * bd, 0., hw)
    # beard, moustache, brows: single hairs
    g_ = np.random.default_rng(5); d = V - h; ay = np.abs(d[:, 1]); jaw = (d[:, 2] < -.050 + np.clip(ay - .030, 0, 1) * .78 + np.clip(.050 - d[:, 0], 0, 1) * .62) & (d[:, 0] > -.004) & (d[:, 2] > -.125) & ~((d[:, 0] > .083) & (d[:, 2] > -.066) & (ay < .03)); mo = (d[:, 0] > .080) & (np.abs(d[:, 2] + .034 + ay * .25) < .0065) & (ay < .036) & (ay > .002); br = (np.abs(d[:, 2] - .027 + ((ay - .034) / .02) ** 2 * .003) < .0042) & (ay > .012) & (ay < .054) & (d[:, 0] > .05); side = (np.abs(d[:, 0] - .018) < .009) & (d[:, 2] > -.04) & (d[:, 2] < .035) & (ay > .05)
    S, T, W = [], [], []
    for mask, n, ln, kind in ((jaw, 14000, .046, 0), (jaw, 1500, .055, 4), (mo, 160, .034, 1), (mo, 2600, .030, 1), (br, 900, .010, 2), (side, 1400, .012, 3)):
        i = np.nonzero(mask)[0]; i = g_.choice(i, n); r = V[i] + g_.normal(0, .0008, (n, 3)); m = N[i]; y = np.sign(r[:, 1:2]); l = ln * g_.uniform(.55, 1.15, n)[:, None]; K = 9; pts = [r - m * .0015]; v = m * .55 + (np.array([[.18, 0, -1.]]) if kind in (0, 3, 4) else np.concatenate([-.45 + 0 * y, y * 1., -.42 + 0 * y], 1) if kind == 1 else np.concatenate([-.3 + 0 * y, y, .15 + 0 * y], 1)) * .8; v = unit(v); clump = r + 0; seed = np.round(r / .009) * .009; end = V3(.055, 0, -.175) + h
        for s in range(1, K):
            w = s / K; pull = (V3(.12, 0, -1.) if kind in (0, 3, 4) else np.concatenate([-.30 + 0 * y, y * .5, -.55 + .9 * w + 0 * y], 1) if kind == 1 else np.concatenate([-.3 + 0 * y, y, -.1 + 0 * y], 1)); wide = (np.sin(seed @ np.array([[812.9, 278.2, 537.7], [391.3, 911.7, 127.1], [173.9, 619.1, 733.3]]).T) * 4375.5) % 1 - .5; wave = np.stack([speck(seed * 90 + 7 * a + s * .33, 1.) - .5 for a in range(3)], -1); one = g_.normal(0, .10 if kind < 4 else .16, (n, 3)); v = unit(v + .30 * np.asarray(pull) + 1.1 * wave * (kind in (0, 4)) + .4 * wave + .55 * wide * (kind in (0, 4)) * min(1, s / 4) + one + (.35 * unit(end - r) * w if kind in (0, 4) else 0)); pts.append(pts[-1] + v * l / K)
        p = np.stack(pts, 1)
        S.append(p); T.append(np.full(n, (.00011, .00012, .00009, .00008, .00085)[kind] * (6 if n == 160 else 1)) * g_.uniform(.7, 1.3, n)); lock = np.round((r + .004 * (speck(r, 90.)[:, None] - .5)) / .0075); lt = (np.sin(lock @ np.array([12.9, 78.2, 37.7])) * 43758.5) % 1; W.append(np.clip(lt ** 2.2 * .85 + .15 * g_.random(n) + (g_.random(n) < .06) * .4, 0, 1) if kind != 4 else g_.random(n) ** 1.6)
    OUT.update(hair=np.concatenate(S).astype(F32), hair_r=np.concatenate(T).astype(F32), hair_g=np.concatenate(W).astype(F32)); print('hairs', len(OUT['hair']))
    # the turban: one long cloth wound round and round
    c = .0021; lo, hi = h + V3(-.18, -.16, -.03), h + V3(.15, .16, .20); ax, P = grid(lo, hi, c); lo = np.array([a[0] for a in ax]); X2, Y2, Z2 = P; f = np.broadcast_to(egg(P, h + V3(-.012, 0, .066), (.101, .088, .084)), [len(a) for a in ax]).astype(F32).copy(); tone = np.zeros(f.shape, np.int8)
    for n_, (up, rr_, tl, yaw, fat) in enumerate(((.034, .096, 13, 0, .024), (.043, .104, -13, 20, .026), (.066, .101, 17, 35, .026), (.076, .098, -19, -30, .025), (.098, .083, 14, 80, .026), (.108, .074, -16, -70, .025), (.126, .050, 9, 120, .025), (.134, .028, 0, 0, .022))):
        c0 = h + V3(-.014, 0, up); x_, y_, z_ = X2 - c0[0], Y2 - c0[1], Z2 - c0[2]; ya = R(yaw); u_ = x_ * math.cos(ya) + y_ * math.sin(ya); v_ = y_ * math.cos(ya) - x_ * math.sin(ya); t = R(tl); w_ = v_ * math.cos(t) + z_ * math.sin(t); z_ = z_ * math.cos(t) - v_ * math.sin(t); an = np.arctan2(w_, u_); rr = np.hypot(u_, w_ * 1.13); tube = np.arctan2(z_, rr - rr_); wob = .9 * np.sin(an * 2 + n_ * 1.7) + .35 * np.sin(an * 3 + n_)
        fold = .0034 * np.abs(np.sin(tube * 3.1 + wob)) ** .8 + .0011 * np.sin(tube * 8.5 + 1.6 * wob + n_); d = np.hypot(rr - rr_, z_ * .86) - fat * (1 + .08 * np.sin(2 * an + n_)) + .0018 - fold; f = smin(f, d.astype(F32), .0025)
    f = np.maximum(f, h[2] + .036 - Z2 - .26 * np.clip(-(X2 - h[0]) + .03, 0, .3)); V, F = nets(closed(f), lo, c); g = np.stack(np.gradient(f, c), -1); N = unit(np.stack([trilinear(g[..., i], lo, c, V) for i in range(3)], -1)); p = V * [60, 60, 200]; V = V + N * (.0004 * (speck(V * [14, 14, 60], 1.) - .5))[:, None]; cv = np.clip(trilinear(gaussian_filter(f, 3) - f, lo, c, V) / .002, -1, 1); keep('turban', V, F, lin3('#a8401c') * (.82 + .30 * speck(V, 25.) - .32 * np.clip(-cv, 0, 1) + .10 * np.clip(cv, 0, 1))[:, None], 0., 1.)
    tl = Field(h + V3(-.24, -.10, -.36), h + V3(-.04, .10, .10), .0025); a, b, e = h + V3(-.112, -.022, .050), h + V3(-.142, -.030, -.06), h + V3(-.175, -.034, -.27)      # the loose end hangs down his back
    tl.add(lambda P: (lambda t: np.hypot((P[0] - (a[0] + (e[0] - a[0]) * t ** 1.2)) * 1.6, 0) - .0065 - .003 * np.sin(P[1] * 260 + 2 * t * 3) * 1. )(np.clip((a[2] - P[2]) / (a[2] - e[2]), 0, 1)), h + V3(-.24, -.1, -.36), h + V3(-.04, .1, .1)); Z_ = np.meshgrid(*tl.ax, indexing='ij', sparse=True); t = np.clip((a[2] - Z_[2]) / (a[2] - e[2]), 0, 1); tl.f = np.maximum(tl.f, np.maximum(np.abs(Z_[1] + .026) - .018 - .030 * t, np.maximum(Z_[2] - a[2], e[2] - Z_[2]))).astype(F32); V, F, N = tl.mesh(); keep('tail', V, F, lin3('#9c3a1a') * (.75 + .4 * speck(V, 40.))[:, None], 0., np.clip(1 - (h[2] - V[:, 2]) / .5, .4, 1))

# ------------------------------------------------------------------ clothes
def clothes():
    c = .0046; lo, hi = V3(-.30, -.46, .02), V3(.34, .46, 1.56); f = Field(lo, hi, c); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); Sr, Sl = S0 * [1, -1, 1], S0; ax, P = grid(lo, hi, c); X, Y, Z = P; M = [X, abs(Y), Z]
    torso = smin(smin(egg(P, (-.012, 0, .955), (.13, .172, .16)), egg(P, (.004, 0, 1.10), (.115, .152, .17)), .06), smin(egg(P, (-.008, 0, 1.285), (.135, .176, .185)), cone(M, (-.02, .02, 1.445), (-.015, .165, 1.420), .055, .058), .06), .05)
    # sleeves of the coat, gathered in rings above the wrist
    for nm, s, e, w, hint in (('sleeveR', Sr, ER, WR, 1), ('sleeveL', Sl, EL_, WL, 2)):
        g = Field(np.min([s, e, w], 0) - .10, np.max([s, e, w], 0) + .10, .0026); w1 = w + unit(e - w) * .022; g.rod(s, e, .064, .054, 0, .1); g.rod(e, w1, .055, .0315, .03, .1); V, F, N = g.mesh(); t = np.clip(((V - e) @ (w1 - e)) / ((w1 - e) @ (w1 - e)), 0, 1); al = unit(w1 - e); q = V - (e + ((V - e) @ al)[:, None] * al); an = np.arctan2(q @ np.cross(al, (0, 0, 1)), q @ (0, 0, 1)); s_ = (V - e) @ al; ph = s_ * (1 + .7 * t) / .027 + 1.1 * np.sin(an + 3 * hint) + .7 * np.sin(2 * an + 9 * s_) + 3.4 * speck(V, 13.); q2 = np.stack([s_ * 17 + 1.1 * np.sin(an + hint) + 1.6 * speck(V, 9.), np.cos(an) * 1.1, np.sin(an) * 1.1], 1); fold = ridge(q2 + .8 * speck(V, 17.)[:, None], 1.) ** 1.3 * (.35 + .75 * t) + .45 * ridge(q2 * [2.1, 1.7, 1.7] + 7, 1.) * t; el = np.exp(-(np.linalg.norm(V - e, axis=1) / .07) ** 2); dv = .0068 * fold * (.35 + 1.1 * speck(V + 7, 16.)) + .016 * el * ridge(V * [1, 1, 1.5], 26.) + .008 * ridge(V * [1, 1, .6], 15.) + .004 * (speck(V, 30.) - .5) - .003; near_ = np.clip((np.linalg.norm(w1 - e) - s_ - .010) / .035, 0, 1); dv = dv * near_ - .0022 * (1 - near_)
        end = s_ - np.linalg.norm(w1 - e); V = V + N * dv[:, None]; pushin = np.clip((end + .003) / .006, 0, 1); keep(nm, V, F, lin3('#94805c') * (.80 + .28 * speck(V, 30.) - .22 * np.clip(1 - fold * 3, 0, 1) * t)[:, None], np.clip(np.maximum(((V - s) @ unit(e - s)) / np.linalg.norm(e - s) * .55, (.55 + .45 * t) * (np.linalg.norm(V - w1, axis=1) < np.linalg.norm(e - w1) + .06)), 0, 1))
        cu = Field(w1 - .06, w1 + .06, .0015); cu.add(lambda P: np.maximum(np.abs(cone(P, w1 - al * .012, w1 + al * .008, .0352, .0342) - .001) - .0024, np.abs((P[0] - w1[0]) * al[0] + (P[1] - w1[1]) * al[1] + (P[2] - w1[2]) * al[2] - .001) - .012), w1 - .06, w1 + .06); V, F, N = cu.mesh(); keep(nm + '_cuff', V, F, lin3('#7a2a1c') * (.8 + .4 * speck(V, 60.))[:, None], 1.)
    # coat with a skirt to the knee, sash
    r = np.hypot(X, Y * .86); an = np.arctan2(Y, X + 1e-6); fl = np.clip((1.02 - Z) / .52, 0, 1); sk = r - (.140 + .135 * fl ** .85 + .020 * fl * np.sin(an * 11 + 2.5 * fl)); sk = np.maximum(sk, np.maximum(Z - 1.05, .50 + .010 * np.sin(an * 5) - Z)); coat = np.maximum(smin(torso, sk, .04), Z - 1.475); full = lambda v: np.broadcast_to(v, f.n).astype(F32)
    f.f = full(coat).copy(); V, F, N = f.mesh(); dv = .008 * ridge(V * [1.2, 1.2, .8], 11.) + .003 * ridge(V, 30.); V = V + N * dv[:, None]; keep('coat', V, F, lin3('#94805c') * (.70 + .45 * dv / .008)[:, None])
    f.f = full(np.maximum(torso - .031 - .005 * np.sin((Z + .3 * X * np.sign(Y + 1e-6) * .4) * 190), np.abs(Z - 1.035) - .045)).copy(); V, F, N = f.mesh(); keep('sash', V, F, lin3('#6d1f17') * (.7 + .5 * speck(V, 50.))[:, None])
    legs = smin(cone(M, (.0, .092, .60), (.0, .100, .10), .075, .052), egg(M, (.05, .110, .045), (.125, .048, .042)), .02); f.f = full(legs).copy(); V, F, N = f.mesh(); V = V + N * (.006 * ridge(V * [1, 1, 2.5], 13.))[:, None]; shoe = (V[:, 2] < .085)[:, None]; keep('legs', V, F, np.where(shoe, lin3('#3a2012'), lin3('#a8987a')))
    # a blanket against the night, thrown round neck and shoulders
    c = .0036; lo, hi = V3(-.31, -.40, .80), V3(.27, .40, 1.565); f = Field(lo, hi, c); ax, P = grid(lo, hi, c); X, Y, Z = P; full = lambda v: np.broadcast_to(v, f.n).astype(F32); M = [X, abs(Y), Z]
    Er, El = Sr + (ER - Sr) * .80, Sl + (EL_ - Sl) * .80; b = smin(smin(egg(P, (-.012, 0, 1.24), (.150, .185, .26)), cone(M, (-.03, .02, 1.45), (-.015, .170, 1.425), .070, .072), .07), smin(cone(P, Sr, Er, .080, .076), cone(P, Sl, El, .080, .076), .02), .07); b = smin(b, cone(P, (-.05, 0, 1.18), (-.07, 0, .92), .15, .17), .08)
    hem = 1.02 + .17 * np.clip((X + .02) / .16, 0, 1.4) + .020 * np.sin(Y * 17); neck = -smin(-(b - .012), smin(cone(P, (-.045, 0, 1.40), (.012, 0, 1.62), .078, .095), egg(P, (.16, .0, 1.41), (.10, .085, .10)), .03), .016); f.f = full(np.maximum(neck, np.maximum(hem - Z, Z - 1.56))).copy()
    for n_, (y0, zz, rr_) in enumerate(((0, 1.462, .100), (0, 1.440, .118))):      # its upper edge lies in rolls round the neck
        x_, y_, z_ = X + .034 + .0 * Z, Y, Z - zz - .24 * (-(X + .03)); a_ = np.arctan2(y_, x_); q = np.hypot(np.hypot(x_ * .92, y_ * .86) - rr_ - .012 * np.sin(a_ * 2 + n_), z_ * 1.05); f.f = smin(f.f, full(q - .021 - .0035 * np.sin(np.arctan2(z_, np.hypot(x_, y_) - rr_) * 4 + a_ * 3 + n_)), .012)
    V, F, N = f.mesh(); d = V - V3(-.03, 0, 1.48); an = np.arctan2(d[:, 1], -d[:, 0]); dn = np.clip(-d[:, 2] / .35, 0, 1); q = np.stack([an * 5.5 + 2.2 * dn * np.tanh(an * 2.5), dn * 1.7, 0 * an], 1); w = np.clip(-d[:, 2] / .07 - .2, 0, 1); f1, f2 = ridge(q + .5 * speck(V, 7.)[:, None], .75), ridge(q * [2.1, 1.2, 1] + 5 + .7 * speck(V, 12.)[:, None], .9); dv = (.030 * f1 ** 1.5 * (.45 + .75 * dn) + .009 * f2) * w + .0010 * ridge(V, 30.) - .001; V = V + N * dv[:, None]; e = (V[:, 2] - (1.02 + .17 * np.clip((V[:, 0] + .02) / .16, 0, 1.4) + .020 * np.sin(V[:, 1] * 17))); bd = ((e > .030) & (e < .046) | (e > .054) & (e < .060))[:, None]
    el = np.minimum(np.linalg.norm(V - ER, axis=1), np.linalg.norm(V - EL_, axis=1)); keep('blanket', V, F, np.where(bd, lin3('#a97a34'), lin3('#4a2f27')) * (.62 + .55 * f1 * w + .25 * speck(V, 60.) + .1)[:, None], np.clip(1 - el / .26, 0, 1) * .5)

def far():
    from world import fewer
    F = dict(OUT)
    for k in [q[:-2] for q in OUT if q.endswith('_V')]:
        X = np.c_[OUT[k + '_V'], OUT[k + '_c'], np.c_[OUT[k + '_l'], OUT[k + '_h'], 0 * OUT[k + '_l']]].astype(float); c = .007 if OUT[k + '_V'].shape[0] > 2000 else .001; V, f, C = fewer(X[:, :3], OUT[k + '_F'], X[:, 3:6], c); _, _, l = fewer(X[:, :3], OUT[k + '_F'], X[:, 6:], c); F.update({k + '_V': V.astype(F32), k + '_F': f.astype(np.int32), k + '_c': C.astype(np.float16), k + '_l': l[:, 0].astype(np.float16), k + '_h': l[:, 1].astype(np.float16), k + '_r': V.astype(F32)})
    np.savez('man_far.npz', **F); print('far', sum(len(F[q]) for q in F if q.endswith('_V')))
if __name__ == '__main__': conch(); hands(); head(); clothes(); OUT.update(WR=WR, WL=WL, ER=ER, EL=EL_, MOUTH=MOUTH, AX=AX, APEX=APEX); np.savez('man.npz', **OUT); far()
