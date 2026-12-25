"""Shot 5 of the opening film: a red sandstone palace over its water garden at evening. The eye glides out of a pavilion, past a curtain in the wind, along a row of fountains.

    python3 tools/blender/opening_palace.py move                    works out the curtain once (tools/film/palace.npz)
    W=1280 SAMPLES=28 python3 tools/blender/opening_palace.py draw <out> 0-5      pictures <out>/palace/0000.png ... (144 in all)

Built after the palace gardens of Agra, Delhi and Amber: cusped arches, deep stone eaves on brackets, open roof pavilions, white marble let into red stone, a long basin with a row of jets. No inscription, no sign of any faith.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'palace', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
SECONDS, SUN5 = 6., (110., 7.5)
FRONT, HALF, POOL, LEVEL = 46., 15.4, 2.2, -.20              # where the palace front stands, half its width, half the basin's width, the water's level
LAMPS = [(FRONT + 2., 0., 6.6, 1.6)] + [(FRONT + 2., s * y, 3.75, 1.) for y in (5.1, 8.6, 12.1) for s in (1, -1)] + [(FRONT + 2., s * y, 8.75, .7) for y in (5.1, 8.6, 12.1) for s in (1, -1)]
JETS = [6.2 + 3.5 * k for k in range(10)]; HIGH = 1.75       # places and height of the jets
RED, DEEP, WHITE = lin('#a2553c'), lin('#74372a'), lin('#cfc0a6')


def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noisy(x, y, s, seed=0, oct=4):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x.ravel() / s + 17.3 * seed, y.ravel() / s - 9.1 * seed, np.full(x.size, seed * 3.7)], 1); o = np.zeros(x.size); a = .5
    for _ in range(oct): o += a * (speck(p, 1.) * 2 - 1); p = p * 2.03 + 5.1; a *= .55
    return o.reshape(x.shape)


# ------------------------------------------------------------------ stone
def masonry(U, V, w, h, seed):
    """Squared blocks laid nearly without mortar: a tint for every block, and how near the joint is."""
    from opening_fort import blocks
    d, A = blocks(U + 60, V + 5, w, h, seed, .006, .22); return ((.80 + .40 * A[..., 0:1]) * (1 + (A[..., 1:2] - .5) * [.10, .16, .20])) * (1 - .38 * np.exp(-np.maximum(d, 0) / .012))[..., None]


def sandstone(name='sandstone', polish=.62):
    """Fine-grained red stone, cut and rubbed smooth, with paler veins, soot under the eaves and rain marks."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f = n.noise(p, 2.2, 8, .62); g = n.noise(p, 60., 4, .6); run = n.noise(n.v('MULTIPLY', p, (3.5, 3.5, .28)), 1., 5, .62); vein = n.noise(n.v('MULTIPLY', p, (.7, .7, 5.)), 1.3, 5, .6, .8)
    k = n.f('MULTIPLY', n.f('MULTIPLY', n.map(f, .25, .75, .70, 1.22), n.map(g, .3, .7, .88, 1.10)), n.map(run, .42, .72, 1.06, .72)); b = n.mix(n.map(vein, .55, .72, 0, .16), n.v('SCALE', c, k), '#c98a66'); return n.set(Base_Color=b, Roughness=n.map(f, .3, .7, polish - .08, polish + .12), Specular_IOR_Level=.35, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', f, .006), n.f('MULTIPLY', g, .0012)), 1., .8))


def cusped(u, v, w, h, spring, n=9, deep=.13):
    """How far a point lies from the edge of a scalloped arch (minus: inside the opening). Foot at v = 0, w: half width, h: height of the point."""
    u = np.abs(u); a = np.linspace(0, 1, 400); X = w * np.cos(a * math.pi / 2) ** .82; Y = spring + (h - spring) * np.sin(a * math.pi / 2) ** 1.12; L = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; m = (n + 1) // 2; s = (np.arange(m) + .5) / (n / 2.) * L[-1]; s = s[s <= L[-1] + 1e-6]; cx, cy = np.interp(s, L, X), np.interp(s, L, Y); r = L[-1] / n * 1.02
    q = np.interp(np.clip(v, spring, h), Y, X); body = np.where(v <= spring, u - w, np.where(v < h, (u - q) * .8, 9.)) + r * .62; d = body
    for x, y in zip(cx, cy): e = np.array((x, (y - spring))); l = np.hypot(*e) + 1e-9; k = r * .62; d = np.minimum(d, np.hypot(u - (x - e[0] / l * k), v - (y - e[1] / l * k)) - r)
    return np.maximum(np.minimum(d, np.maximum(u - w + r * .10, v - spring)), -v)


def pierced(name, U, V, d, out, C, place, thick, m, back=False):
    """A wall with openings: d > 0 is stone. The edge follows the drawing exactly, and the thickness of the wall shows inside every opening."""
    ny, nx = U.shape; du = U[0, 1] - U[0, 0]; gy, gx = np.gradient(d, V[:, 0], U[0]); l = np.sqrt(gx * gx + gy * gy) + 1e-6; near = np.abs(d / l) < .72 * du; k = np.where(near, -d / l, 0.); k[[0, -1]] = 0; k[:, [0, -1]] = 0; U2, V2 = U + k * gx / l, V + k * gy / l; ok = (d > 0) | near; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = ok.ravel(); F = F[o[F].all(1) & ((d > 0).ravel()[F].any(1))]
    P = place(U2, V2, out).reshape(-1, 3); c = C.reshape(-1, 3); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); key = np.sort(E, 1) @ [ny * nx, 1]; _, first, cnt = np.unique(key, return_index=True, return_counts=True); E = E[first[cnt == 1]]; n = len(P); Q = place(U2, V2, np.full_like(out, -thick)).reshape(-1, 3); L = [F, np.stack([E[:, 1], E[:, 0], E[:, 0] + n, E[:, 1] + n], 1)]
    if back: L.append(F[:, ::-1] + n)
    F = np.concatenate(L); used = np.unique(F); new = np.full(2 * n, -1); new[used] = np.arange(len(used)); ob = flat_mesh(name, np.r_[P, Q][used], new[F], m, cols=dict(c=np.r_[c, c * .93][used]), smooth=False)
    ob.data.polygons.foreach_set('use_smooth', np.r_[np.ones(len(L[0]), bool), np.zeros(sum(map(len, L[1:])), bool)]); return ob
def band(x, a, w, soft=.012): return sm(a - soft, a + soft, x) * (1 - sm(a + w - soft, a + w + soft, x))
def petals(u, period): return np.abs(((u / period) % 1) - .5) * 2      # 0 in the middle of each leaf


def boxes(name, L, m):
    """Many squared stones with worn edges as one mesh: (x0, x1, y0, y1, z0, z1, colour)."""
    V, F, C = [], [], []; e = .012; q = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for x0, x1, y0, y1, z0, z1, col in L:
        k = len(V)
        for ax in range(3):      # every corner in three points, each drawn in on two sides
            for a, b, c in q: p = [(x0, x1)[a], (y0, y1)[b], (z0, z1)[c]]; s_ = [1 - 2 * a, 1 - 2 * b, 1 - 2 * c]; V.append([p[j] + (0 if j == ax else e * s_[j]) for j in range(3)]); C.append(col)
        I = lambda ax, a, b, c: k + 8 * ax + 4 * a + 2 * b + c
        F += [(I(0, 0, 0, 0), I(0, 0, 0, 1), I(0, 0, 1, 1), I(0, 0, 1, 0)), (I(0, 1, 0, 0), I(0, 1, 1, 0), I(0, 1, 1, 1), I(0, 1, 0, 1)), (I(1, 0, 0, 0), I(1, 1, 0, 0), I(1, 1, 0, 1), I(1, 0, 0, 1)), (I(1, 0, 1, 0), I(1, 0, 1, 1), I(1, 1, 1, 1), I(1, 1, 1, 0)), (I(2, 0, 0, 0), I(2, 0, 1, 0), I(2, 1, 1, 0), I(2, 1, 0, 0)), (I(2, 0, 0, 1), I(2, 1, 0, 1), I(2, 1, 1, 1), I(2, 0, 1, 1))]
        for b in (0, 1):
            for c in (0, 1): F += [(I(1, 0, b, c), I(1, 1, b, c), I(2, 1, b, c), I(2, 0, b, c)), (I(0, b, 0, c), I(0, b, 1, c), I(2, b, 1, c), I(2, b, 0, c)), (I(0, b, c, 0), I(0, b, c, 1), I(1, b, c, 1), I(1, b, c, 0))]
    return flat_mesh(name, V, F, m, cols=dict(c=np.array(C)), smooth=False)
def turned(name, prof, at, m, seg=48, ribs=0, col=WHITE, cut=None):
    """A form from the lathe: prof = (radius, height)."""
    r, z = np.array(prof, float).T; a = np.arange(seg) * 2 * math.pi / seg; k = 1 + (.025 * np.cos(a * ribs) if ribs else 0 * a); P = np.stack([r[:, None] * np.cos(a) * k, r[:, None] * np.sin(a) * k, z[:, None] + 0 * a], -1) + np.array(at); n = len(r); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); q = (j + 1) % seg; F = np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1).reshape(-1, 4); return flat_mesh(name, P, F, m, cols=dict(c=np.broadcast_to(col, (n * seg, 3))))
def eave(name, x, y0, y1, z, out, drop, m, face=-1.):
    """A deep stone eave, sloping down and outwards, on carved brackets. The wall looks towards face * x."""
    f = face; V = np.array([(x, y0, z + .10), (x, y1, z + .10), (x + f * out, y1 + .0, z - drop + .05), (x + f * out, y0 - .0, z - drop + .05), (x, y0, z), (x, y1, z), (x + f * out, y1, z - drop), (x + f * out, y0, z - drop)]); flat_mesh(name, V, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], m, cols=dict(c=np.tile(RED * .95, (8, 1))), smooth=False); L = []; n = max(2, int((y1 - y0) / .85))
    P = np.array([(0, -.95), (.10, -.93), (.16, -.72), (.30, -.62), (.36, -.44), (.55, -.36), (.62, -.22), (.86, -.16), (.90, -.06), (0, 0.)]); V, F, k = [], [], 0; s = out / 1.3
    for y in np.linspace(y0 + .25, y1 - .25, n):
        c = len(P); q = P * s; w = .075
        for d in (-w, w): V += [(x + f * a, y + d, z - drop * min(a / out, 1) + b + (0.02 if b == 0 else 0)) for a, b in q]
        F += [(k + i, k + (i + 1) % c, k + c + (i + 1) % c, k + c + i) for i in range(c)]; F += [(k, k + i, k + i + 1, k + c - 1) for i in range(1, c - 2)] + [(k + c, k + c + c - 1, k + c + i + 1, k + c + i) for i in range(1, c - 2)]; k += 2 * c
    flat_mesh(name + 'arm', V, F, m, cols=dict(c=np.tile(RED * .85, (len(V), 1))), smooth=False)


def chhatri(x, y, z, w, m, mw, cell=.05):
    """An open roof pavilion: four cusped arches, eave, drum and dome with a plain knob."""
    h = w * 1.05; u = np.arange(-w / 2, w / 2 + 1e-6, cell); v = np.arange(0, h + 1e-6, cell); U, V = np.meshgrid(u, v); d = cusped(U, V - .30, w / 2 * .74, h * .90 - .30, h * .52 - .30, 7); d = np.where(V < .30, np.maximum(d, .3 - V + .02), d); rim = band(d, .05, .05); C = RED * (1 - rim[..., None]) + WHITE * rim[..., None]; o = .03 * rim
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        pl = lambda U, V, t, a=sx, b=sy: np.stack([x + a * (w / 2 + t) - b * U, y + b * (w / 2 + t) + a * U, z + V], -1); pierced('chhatri', U, V, d, o, C, pl, .16, m, True)
    e = w * .5 + w * .26; b = w / 2; zt = z + h; V = [(x + sx * b, y + sy * b, zt + .10) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + sx * e, y + sy * e, zt - .16) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V += [(a, b_, c - .06) for a, b_, c in V]
    F = [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)] + [(i + 8, (i + 1) % 4 + 8, (i + 1) % 4 + 12, i + 12) for i in range(4)] + [(i + 4, i + 12, (i + 1) % 4 + 12, (i + 1) % 4 + 4) for i in range(4)]; flat_mesh('eave', V, F, m, cols=dict(c=np.tile(RED, (16, 1))), smooth=False); boxes('drum', [(x - b * .98, x + b * .98, y - b * .98, y + b * .98, zt - .02, zt + .24, RED * .9)], m)
    r = w * .46; a = np.linspace(0, 1, 26); prof = [(r * .96, 0), (r * .96, .10 * r), (r * 1.02, .12 * r)] + [(r * 1.04 * math.cos(q * math.pi / 2) ** .72 * (1 + .05 * math.sin(q * math.pi)), .14 * r + r * 1.02 * q ** 1.02) for q in a[:-1]] + [(.10 * r, 1.17 * r), (.17 * r, 1.22 * r), (.06 * r, 1.29 * r), (.09 * r, 1.36 * r), (.012, 1.62 * r)]; turned('dome', prof, (x, y, zt + .22), mw, 64, 16)


def front(m, mw):
    """The palace: arcade below, triple windows above, a high middle arch, carved bands, pierced parapet."""
    cell = .034; u = np.arange(-HALF, HALF + 1e-6, cell); v = np.arange(0, 12.4, cell); U, V = np.meshgrid(u, v); d = np.full(U.shape, 9.); BAY = [s * y for y in (5.1, 8.6, 12.1) for s in (1, -1)]; rim = np.zeros(U.shape)
    c = cusped(U, V - 1.2, 2.35, 7.6, 4.9, 13); d = np.minimum(d, c); rim += band(c, .10, .07) + band(c, .34, .05); box = np.maximum(np.abs(U) - 3.15, V - 9.75); rim += band(-box, .08, .06) * (V > 1.2); small = np.zeros(U.shape)
    for y in BAY:
        c = cusped(U - y, V - 1.2, 1.22, 3.75, 2.3, 9); d = np.minimum(d, c); rim += band(c, .07, .05); q = np.maximum(np.abs(U - y) - 1.56, np.abs(V - 3.2) - 2.05); rim += band(-q, .05, .04)
        for k in (-1, 0, 1): c = cusped(U - y - k * .98, V - 7.3, .36, 1.95, 1.25, 7); d = np.minimum(d, c); rim += band(c, .05, .035)
        q = np.maximum(np.abs(U - y) - 1.56, np.abs(V - 8.35) - 1.45); rim += band(-q, .04, .035); small += (np.abs(U - y) < 1.5) * band(V, 6.75, .42, .01)
    lattice = small * ((np.abs(((U + V) / .16) % 1 - .5) < .20) | (np.abs(((U - V) / .16) % 1 - .5) < .20)); leaf = petals(U, .34); frieze = band(V, 6.32, .30, .01) * sm(.95, .75, leaf + (V - 6.32) / .30 * .55) + band(V, 10.05, .34, .01) * sm(.95, .75, petals(U, .40) + (V - 10.05) / .34 * .55); foot = band(V, .12, .85, .01) * (.5 + .5 * np.cos(U * 2 * math.pi / .9)) ** .5
    mer = 11.55 + .62 * (1 - petals(U, .62) ** 1.7); d = np.minimum(d, (mer - V) * .7); line = band(V, 1.02, .08) + band(V, 6.20, .05) + band(V, 6.66, .05) + band(V, 9.95, .05) + band(V, 10.45, .06) + band(V, 11.32, .05); out = .05 * np.clip(rim, 0, 1) + .045 * lattice + .06 * frieze + .07 * np.clip(line, 0, 1) + .035 * foot + .04 * (np.abs(U) < 3.2) * (V < 9.8) - .05 * small * (1 - lattice)
    w = np.clip(rim + .85 * frieze + line * .8, 0, 1)[..., None]; C = RED * masonry(U, V, .85, .42, 4) * (1 + .24 * noisy(U, V, 1.1, 3, 3)[..., None]) * (1 - w) + WHITE * (.86 + .16 * noisy(U, V, .5, 6, 3)[..., None]) * w; C = C * (1 - .34 * sm(.52, .74, noisy(U, V * .16, .55, 12, 4) + .5) * sm(3.2, .2, np.minimum(np.abs(6.0 - V), np.abs(10.9 - V)) + (V > 10.9) * .4))[..., None]; C = C * (1 - .30 * np.exp(-((V - 5.6) / .5) ** 2) - .30 * np.exp(-((V - 9.6) / .5) ** 2))[..., None]
    pl = lambda U, V, t: np.stack([FRONT - t, -U, V], -1); pierced('front', U, V, d, out, np.clip(C, 0, 1), pl, 1.1, m)
    L = [(FRONT + 5.2, FRONT + 5.5, -HALF, HALF, 0, 11.4, DEEP * .45), (FRONT + 1.05, FRONT + 5.3, -HALF, HALF, 1.0, 1.2, DEEP), (FRONT + 1.05, FRONT + 5.3, -HALF, -2.9, 6.0, 6.5, DEEP), (FRONT + 1.05, FRONT + 5.3, 2.9, HALF, 6.0, 6.5, DEEP), (FRONT + .2, FRONT + 14, -HALF, HALF, 10.6, 11.2, RED * .8)] + [(FRONT, FRONT + 14, s * HALF - .3, s * HALF + .3, 0, 11.4, RED) for s in (1, -1)]
    for y in [s * q for q in (3.35, 6.85, 10.35, 13.9) for s in (1, -1)]: L.append((FRONT + .9, FRONT + 5.3, y - .22, y + .22, 1.2, 10.6, DEEP))
    L += [(FRONT - 3.2 + .4 * k, FRONT + .05, -4.2 + .0 * k, 4.2, .15 * k, .15 * (k + 1), RED * (1.05 - .03 * k)) for k in range(8)]; boxes('rooms', L, m)
    # a second row of arches inside, lanterns between the two
    u = np.arange(-HALF, HALF + 1e-6, .06); v = np.arange(0, 9.6, .06); U, V = np.meshgrid(u, v); q = (U + 1.0) % 2.0 - 1.0; d = cusped(q, V - 1.2, .72, 3.2, 2.0, 7); d = np.where(V > 6.4, cusped(q, V - 6.5, .60, 2.3, 1.4, 7), d); mid = np.abs(U) < 3.3; d = np.where(mid, cusped(U, V - 1.2, 1.5, 5.2, 3.3, 9), d); rim = band(d, .05, .05)[..., None]; pierced('inner', U, V, d, 0 * U, DEEP * .75 * (1 - rim) + WHITE * .6 * rim, lambda U, V, t: np.stack([FRONT + 2.9 - t, -U, V], -1), .5, m)
    n = Mat('lantern'); e = n.node('Emission', (1., .50, .15), 26.); n.L.new(e, n.o.inputs[0]); br = plain('lanternbrass', '#8a6428', .4)
    for x, y, z, k in LAMPS: turned('lantern', [(.0, -.17), (.07, -.15), (.115, -.04), (.115, .05), (.07, .14), (.0, .15)], (x, y, z), n.m, 16).visible_shadow = False; turned('cap', [(.0, -.20), (.09, -.16), (.0, -.155)], (x, y, z), br, 16); turned('cap', [(.13, .05), (.08, .16), (.02, .22), (.008, .9), (.0, .9)], (x, y, z), br, 16)
    # projecting balconies on brackets, and an eight-sided tower at each corner
    for y in (8.6, -8.6):
        cell_ = .03; u = np.arange(-1.45, 1.45 + 1e-6, cell_); v = np.arange(0, 3.1, cell_); U, V = np.meshgrid(u, v); q = (U + 1.45) % (2.9 / 3) - 2.9 / 6; d = cusped(q, V - .75, .37, 1.95, 1.25, 7); rim = band(d, .04, .04) + band(V, .66, .06) + band(V, .02, .06) + band(V, 2.86, .06); lat = (V > .1) * (V < .64) * ((np.abs(((U + V) / .13) % 1 - .5) < .2) | (np.abs(((U - V) / .13) % 1 - .5) < .2)); w = np.clip(rim, 0, 1)[..., None]; C = RED * 1.05 * masonry(U, V, .6, .4, 9) * (1 - w) + WHITE * .9 * w; pierced('balcony', U, V, d, .03 * w[..., 0] + .03 * lat, C, lambda U, V, t, y=y: np.stack([FRONT - 1.05 - t, y - U, 6.75 + V], -1), .14, m, True)
        boxes('balconybox', [(FRONT - 1.15, FRONT, y - 1.52, y + 1.52, 6.55, 6.80, RED)] + [(FRONT - 1.05, FRONT, y + s * 1.45 - .06, y + s * 1.45 + .06, 6.75, 7.45, RED) for s in (1, -1)] + [(FRONT - 1.12, FRONT - .98, y + s * 1.38 - .07, y + s * 1.38 + .07, 6.75, 9.85, RED) for s in (1, -1)] + [(FRONT - .9 + .3 * k, FRONT, y + s * 1.0 - .09, y + s * 1.0 + .09, 6.25 - .32 * k, 6.56 - .32 * k, RED * .9) for k in range(3) for s in (1, 0, -1)], m); eave('eave3', FRONT - 1.05, y - 1.75, y + 1.75, 9.92, .62, .20, m); a = np.linspace(0, 1, 14); boxes('balconytop', [(FRONT - 1.05, FRONT, y - 1.5, y + 1.5, 9.78, 10.02, RED * .9)], m)
        X, A = np.meshgrid(np.linspace(-1.15, .0, 8), np.linspace(-1, 1, 25)); z = 10.02 + .62 * (1 - np.abs(A) ** 2.2) * (1 - .55 * (np.abs(X + .55) / .62) ** 2.); i = np.arange(X.size).reshape(X.shape); flat_mesh('vault', np.stack([FRONT + X, y + 1.55 * A, z], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, ::-1], mw, cols=dict(c=np.tile(WHITE, (X.size, 1))))
    for s in (1, -1):
        cx, cy, rad = FRONT + 1.6, s * (HALF + 1.7), 2.35; side = 2 * rad * math.tan(math.pi / 8); u = np.arange(-side / 2, side / 2 + 1e-6, .04); v = np.arange(0, 12.6, .04); U, V = np.meshgrid(u, v); d = np.minimum(cusped(U, V - 7.1, .42, 2.1, 1.35, 7), 9.); nic = cusped(U, V - 1.4, .60, 3.4, 2.3, 9); rim = band(d, .05, .04) + band(nic, .05, .05) + band(V, 6.2, .07) + band(V, 6.7, .05) + band(V, 10.4, .07) + band(V, 11.3, .06) + band(V, 1.0, .08); w = np.clip(rim, 0, 1)[..., None]; d = np.minimum(d, (12.0 + .55 * (1 - petals(U, side / 3) ** 1.7) - V) * .7); C = RED * masonry(U, V, .8, .42, 14) * (1 - w) * (1 - .3 * sm(.02, -.02, nic))[..., None] + WHITE * .85 * w
        for k in range(8): b = k * math.pi / 4; pierced('tower', U, V, d, .04 * w[..., 0] - .22 * sm(.02, -.02, nic), C, lambda U, V, t, b=b: np.stack([cx + (rad + t) * math.cos(b) - U * math.sin(b), cy + (rad + t) * math.sin(b) + U * math.cos(b), V], -1), .35, m)
        turned('towerfloor', [(0, 11.5), (rad * 1.05, 11.5)], (cx, cy, 0), m, 8, 0, RED); turned('towereave', [(rad * 1.06, 10.95), (rad * 1.42, 10.62), (rad * 1.42, 10.54), (rad * 1.05, 10.78)], (cx, cy, 0), m, 8, 0, RED); chhatri(cx, cy, 11.5, 2.9, m, mw)
    for s in (1, -1): eave('eave1', FRONT - .02, *sorted((s * 3.35, s * HALF)), 6.1, 1.35, .42, m)
    eave('eave2', FRONT - .02, -HALF, HALF, 10.95, 1.5, .45, m); [chhatri(FRONT + 1.6, s * y, 11.2, w, m, mw) for y, w in ((6.6, 2.3),) for s in (1, -1)]; chhatri(FRONT + 4.2, 0, 11.2, 5.0, m, mw)


def wings(m, mw):
    """Low garden walls with blind arches on both sides, a roof pavilion at each near corner."""
    x0, x1 = 9., FRONT; cell = .045; u = np.arange(x0, x1 + 1e-6, cell); v = np.arange(0, 5.0, cell); U, V = np.meshgrid(u, v); per = 3.7; q = (U - x0) % per - per / 2; c = cusped(q, V - .5, 1.15, 3.1, 1.9, 9); rim = band(c, .08, .05) + band(np.minimum(per / 2 - np.abs(q), 9), .16, .05) * (V < 4.05) * (V > .4) + band(V, 4.05, .06) + band(V, 4.35, .05); d = (4.62 + .36 * (1 - petals(U, .5) ** 1.7) - V) * .7; nic = sm(.02, -.02, c); w = np.clip(rim, 0, 1)[..., None]
    C = np.clip((RED * masonry(U, V, .8, .40, 7) * (1 + .24 * noisy(U, V, 1.2, 8, 3)[..., None]) * (1 - .30 * nic[..., None])) * (1 - w) + WHITE * .85 * w, 0, 1)
    for s in (1, -1): pierced('wing', U, V, d, .05 * w[..., 0] - .42 * nic, C, lambda U, V, t, s=s: np.stack([U, s * (HALF - .6 - t), V], -1)[:, :], .7, m, True); chhatri(x0 + 1.4, s * (HALF + .3), 4.6, 2.3, m, mw)


def floor(m, mw):
    """Terrace, walks and the kerb of the basin; pattern of eight-pointed stars in two stones."""
    def star(X, Y, k):
        a, b = (X / k) % 1 - .5, (Y / k) % 1 - .5; r = np.maximum(np.abs(a), np.abs(b)); q = (np.abs(a) + np.abs(b)) / math.sqrt(2); s = np.minimum(r, q); return s, np.minimum(.5 - np.abs(a), .5 - np.abs(b))
    def slab(x0, x1, y0, y1, step, k, z=0.):
        x, y = np.arange(x0, x1 + step, step), np.linspace(y0, y1, int((y1 - y0) / step) + 1); X, Y = np.meshgrid(x, y); s, e = star(X, Y, k); w = sm(.302, .290, s); g = np.maximum(band(s, .290, .016, .004), sm(.016, .008, e)); own = np.sin(np.floor(X / k) * 12.99 + np.floor(Y / k) * 78.2 + 3 * (w > .5)) * 43758.5; own = (own - np.floor(own))[..., None]; C = (RED * .82 * (1 - w[..., None]) + lin('#b08a6c') * w[..., None]) * (.84 + .32 * own) * (1 + .30 * noisy(X, Y, .6, 4, 4)[..., None]) * (1 - .6 * g[..., None]); i = np.arange(X.size).reshape(X.shape); flat_mesh('floor', np.stack([X, Y, z - .004 * g], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, cols=dict(c=np.clip(C, 0, 1).reshape(-1, 3)))
    slab(-5., 4., -6.5, 6.5, .02, .72); [slab(4., FRONT, *sorted((s * (POOL + .42), s * 5.4)), .026, .84) for s in (1, -1)]; slab(JETS[-1] + 3.4, FRONT, -POOL - .42, POOL + .42, .04, .84); E = JETS[-1] + 3.0
    u = np.arange(3.85, E + .42, .02)      # the kerb: a row of carved leaves dipping into the water
    for s in (1, -1): b = np.linspace(0, 1, 15); U, B = np.meshgrid(u, b); dn = sm(.45, 1., B); lf = petals(U, .30); y = s * (POOL + .44 - .44 * sm(0, .55, B) + .05 * dn * (1 - lf ** 2)); z = .055 * sm(0, .12, B) - .34 * dn; i = np.arange(U.size).reshape(U.shape); flat_mesh('kerb', np.stack([U, y, z], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, ::s], mw, cols=dict(c=(WHITE * .84 * (1 + .30 * noisy(U, B * .5, .45, 21, 4))[..., None] * (1 - .25 * dn * lf ** 3 - .45 * np.exp(-np.abs(((U + .3) / 1.1) % 1 - .5) * 1.1 / .008) * 0 - .5 * np.exp(-np.abs(U / 1.1 - np.round(U / 1.1)) * 1.1 / .007) - .35 * sm(.8, 1., B))[..., None]).reshape(-1, 3)))
    boxes('ends', [(3.4, 3.85, -POOL - .4, POOL + .4, -.6, .055, WHITE * .95), (E, E + .45, -POOL - .4, POOL + .4, -.6, .055, WHITE * .95), (3., E + 1, -POOL - .1, POOL + .1, -.9, -.8, lin('#24443f'))] + [(4., FRONT, *sorted((s * 5.4, s * 5.62)), -.2, .10, WHITE * .8) for s in (1, -1)], mw); earth = Mat('soil'); earth.set(Base_Color='#4a3a26', Roughness=.95); flat_mesh('soil', [(-60, -60, -.06), (140, -60, -.06), (140, -5.5, -.06), (-60, -5.5, -.06), (-60, 5.5, -.06), (140, 5.5, -.06), (140, 60, -.06), (-60, 60, -.06)], [(0, 1, 2, 3), (4, 5, 6, 7)], earth.m)
    for x in JETS: turned('lotus', [(.0, .10), (.05, .11), (.10, .07), (.16, .09), (.20, .05), (.13, -.02), (.07, -.10), (.07, -.6)], (x, 0, LEVEL), mw, 48, 12, WHITE)
    for x in JETS[:-1]: [turned('spout', [(.0, .05), (.03, .05), (.05, .02), (.06, -.05), (.04, -.6)], (x + 1.75, sy * 1.62, LEVEL), mw, 20, 0, WHITE) for sy in (1, -1)]


def pavilion(m, mw):
    """The near arch, large and finely carved, with the wall, the ceiling and the side pillars of the pavilion the eye starts in."""
    cell = .012; u = np.arange(-3.6, 3.6 + 1e-6, cell); v = np.arange(0, 4.75, cell); U, V = np.meshgrid(u, v); d = cusped(U, V, 1.86, 3.95, 2.35, 11); r1, r2, r3 = band(d, .035, .03, .004), band(d, .16, .016, .004), band(d, .40, .03, .004); a = np.arctan2(V - 2.35, U); s = np.where(V > 2.35, a * 2.0, U * 0 + (2.35 - V)); wave = np.sin(s * 14.); vine = np.exp(-((d - .28 - .045 * wave) / .009) ** 2) + sm(.055, .045, np.hypot(((s * 14 / math.pi) % 1 - .5) * .22, d - .28 + .03 * np.sign(np.sin(s * 14)))); vine = vine * (d > .18) * (d < .39)
    fr = np.maximum(np.abs(U) - 2.75, V - 4.42); r4 = band(-fr, .02, .03, .004) + band(-fr, .12, .02, .004); X, Y = np.abs(U) - 2.05, V - 3.75; R_ = np.hypot(X, Y); T = np.arctan2(Y, X); fl = sm(.004, -.004, R_ - .19 * (.72 + .28 * np.abs(np.cos(4 * T)))) * (R_ > .05) + band(R_, .245, .018, .004); fl = fl * (d > .42); w = np.clip(r1 + r3 + r4 + fl, 0, 1); s2 = V + .3; wv = np.sin(s2 * 6.4); ax = np.abs(U) - 3.17; v2 = np.exp(-((ax - .11 * wv) / .012) ** 2) + sm(.105, .09, np.hypot((((s2 * 6.4 / math.pi) % 1) - .5) * .49, ax + .05 * np.sign(np.sin(s2 * 6.4))) * (1 + .18 * np.cos(5 * np.arctan2(ax + .05 * np.sign(np.sin(s2 * 6.4)), (((s2 * 6.4 / math.pi) % 1) - .5) * .49)))); v2 = np.clip(v2, 0, 1) * (np.abs(ax) < .26) * (V < 4.4) * (V > .25); w = np.clip(w + band(.29 - np.abs(ax), 0., .025, .004) * (V < 4.42), 0, 1); vine = vine + v2; C = np.clip(RED * masonry(U, V, .75, .46, 17) * (1 + .22 * noisy(U, V, .5, 5, 4)[..., None]) * (1 - w[..., None]) + WHITE * (.9 + .14 * noisy(U, V, .3, 9, 3)[..., None]) * w[..., None], 0, 1); C = C * (1 - .3 * sm(.15, .22, d) * sm(.40, .36, d) * (1 - np.clip(vine, 0, 1)))[..., None]; out = .022 * np.clip(r1 + r3 + r4, 0, 1) + .016 * np.clip(vine, 0, 1) + .014 * fl + .008 * r2
    pierced('arch', U, V, d, out, C, lambda U, V, t: np.stack([1.9 - t, -U, V], -1), .55, m, True); boxes('hall', [(-5., 2.5, -4.6, 4.6, 4.72, 5.1, RED * .8), (1.93, 2.45, 3.55, 9., 0, 4.75, RED), (1.93, 2.45, -9., -3.55, 0, 4.75, RED)] + [(x - .2, x + .2, y - .2, y + .2, 0, 4.75, RED * .9) for x in (-1.6, -5.) for y in (4.2, -4.2)], m)
    rod = [(1.62, y, 3.62) for y in np.linspace(-2.3, 2.3, 9)]; P, F, _ = pipe(rod, np.full(9, .020), 12); flat_mesh('rod', P, F, plain('brass5', '#a8782c', .32)); [turned('knob', [(.0, -.06), (.045, -.03), (.05, 0), (.045, .03), (0, .06)], (1.62, s * 2.33, 3.62), plain('brass6', '#a8782c', .32), 20) for s in (1, -1)]


# ------------------------------------------------------------------ the curtain
NU, NV = 81, 73
class Curtain:
    """Fine cotton on rings: gathered in folds at the rod, free below, in the evening wind that comes through the arch."""
    def __init__(s, y0, y1, wide, long, seed=2):
        s.a = np.linspace(0, 1, NU); s.y0, s.y1, s.wide, s.long = y0, y1, wide, long; u, v = np.meshgrid(s.a, np.linspace(0, 1, NV), indexing='ij'); s.uv = np.stack([u.ravel(), v.ravel()], 1); rest = np.stack([0 * u, u * wide, -v * long], -1).reshape(-1, 3); c = s.c = OC.Cloth(rest, wide * long * .11 / (NU * NV)); I = c.sheet(NU, NV, 0., 2.5e-3, .9); c.pin(I[:, 0]); s.top = I[:, 0]; c.leash(np.arange(c.n), np.repeat(I[:, 0], NV), 1.006); s.n = 9; k = u * 2 * math.pi * s.n; amp = .062; c.P = np.stack([1.62 + amp * np.sin(k) * (1 - .25 * v), y0 + (y1 - y0) * u + .012 * np.sin(2 * k), 3.57 - v * long], -1).reshape(-1, 3); c.goal = c.P.copy(); c.drag = .8; s.wind = OC.Wind((-1.25, -.35, 0), .75, seed, (4., 2.4, 1.4, .8, .5, .3)); s.rec = []
        c.hits.append(lambda P, old: np.where(P[:, 2:] < .015, np.c_[old[:, :2] * .8 + P[:, :2] * .2, np.full(len(P), .015)], P))
    def air(s, P, t): g = .35 + .95 * max(0., math.sin(1.05 * t + .4)) ** 2 + .25 * math.sin(2.3 * t + 1); return s.wind(P, t) * g * np.clip(.35 + .9 * (3.6 - P[:, 2:]) / 3.4, 0, 1.2)
    def run(s, n, warm=5.):
        for k in range(-int(warm * FPS), n + 2):
            s.c.t = k / FPS; s.c.step(1 / FPS, 22, s.air)
            if k >= 0: s.rec.append(s.c.P.astype(np.float32).copy())
        return s.rec
def curtains(): return [Curtain(.95, 1.78, 2.1, 3.53, 2), Curtain(-1.80, -1.28, 1.5, 3.53, 5)]
def move(): L = curtains(); pack('palace', {'curtain%d' % i: c.run(int(SECONDS * FPS)) for i, c in enumerate(L)})
def curtain_mat():
    n = Mat('curtain'); q = n.node('SeparateXYZ', n.attr('at')).node.outputs; u, v = q[0], q[1]; X, Y = n.f('MULTIPLY', u, 15.), n.f('MULTIPLY', v, 27.); a, b = n.f('SUBTRACT', n.f('FRACT', n.f('ADD', X, n.f('MULTIPLY', n.f('FLOOR', n.f('MODULO', Y, 2.)), .5))), .5), n.f('SUBTRACT', n.f('FRACT', Y), .5); r = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', a, a), n.f('MULTIPLY', b, b))); T = n.f('ARCTAN2', b, a); fl = n.f('SUBTRACT', n.f('MULTIPLY', n.f('ADD', n.f('MULTIPLY', n.f('ABSOLUTE', n.f('COSINE', n.f('MULTIPLY', T, 2.5))), .10), .10), 1.), r); fl = n.map(fl, -.01, .01)
    hem = n.f('MAXIMUM', n.map(v, .955, .958), n.map(v, .925, .922, 0, n.map(v, .915, .912, 1., 0.))); c = n.mix(fl, '#c9892e', '#8e2418'); c = n.mix(hem, c, '#8a1f1a'); w = n.noise(n.v('MULTIPLY', n.attr('at'), (900., 60., 1.)), 1., 2); c = n.v('SCALE', c, n.map(w, .3, .7, .86, 1.12)); tr = n.node('BsdfTranslucent', n.mix(1., c, '#ffd9a0', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.7, Sheen_Weight=.25); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .50; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(tr, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); return n.m


# ------------------------------------------------------------------ water
class Pool:
    """The surface: rings run out from every jet and cross each other, with a breath of wind on top."""
    def __init__(s):
        x = [3.6]
        while x[-1] < JETS[-1] + 3.05: x.append(x[-1] + .018 + .0032 * (x[-1] + 3))
        s.X, s.Y = np.meshgrid(np.array(x), np.arange(-POOL - .03, POOL + .031, .036)); i = np.arange(s.X.size).reshape(s.X.shape); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); g = np.random.RandomState(4); s.w = [(k := 2 * math.pi / l, a_ := g.uniform(0, 6.28), .0011 * l ** .8 * g.uniform(.5, 1.), g.uniform(0, 6.28)) for l in np.geomspace(.12, 1.3, 26)]; s.ph = g.uniform(0, 6.28, (3 * len(JETS), 5))
        n = Mat('water'); p = n.node('NewGeometry', out=0); t = n.node('Value'); t.node.name = 'time'; f = n.noise(n.v('ADD', n.v('SCALE', p, 16.), n.node('CombineXYZ', n.f('MULTIPLY', t, .9), t, n.f('MULTIPLY', t, 1.6))), 1., 3, .55); s.t = t.node; n.set(Base_Color='#0f2a26', Roughness=.025, IOR=1.33, Normal=n.bump(f, .0035, 1.)); s.o = Mover(flat_mesh('water', s.at(0), F, n.m))
    def at(s, t):
        X, Y = s.X, s.Y; z = np.zeros(X.shape)
        for k, a, A, p in s.w: z += A * np.sin(k * (X * math.cos(a) + Y * math.sin(a)) - math.sqrt(9.81 * k) * t + p)
        for j, (x, y0, big) in enumerate([(x, 0., 1.) for x in JETS] + [(x + 1.75, sy * 1.62, .5) for x in JETS[:-1] for sy in (1, -1)]):
            r = np.hypot(X - x, Y - y0) + 1e-3; e = np.exp(-r / 1.15) / np.sqrt(.25 + r)
            for i, l in enumerate((.11, .17, .26, .38, .6)): k = 2 * math.pi / l; z += .0042 * big * l ** .35 * e * np.sin(k * r - math.sqrt(9.81 * k) * t + s.ph[j, i] + .7 * np.sin(3 * np.arctan2(Y - y0, X - x) + 1.3 * t + i))
        return np.stack([X, Y, LEVEL + z], -1).reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS)); s.t.outputs[0].default_value = t * 1.6


class Jets:
    """Every drop of every jet: thrown up, slowed by the air, torn apart, falling back in a loose bell; some jump once more from the surface."""
    def __init__(s):
        g = np.random.RandomState(6); s.L = []; V0 = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); F0 = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; V, F = list(V0), []; m = {}
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in m: p = V[a] + V[b]; V.append(p / np.linalg.norm(p)); m[k] = len(V) - 1
            return m[k]
        for a, b, c in F0: x, y, z = mid(a, b), mid(b, c), mid(c, a); F += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        s.V = np.array(V); J = [(x, 0., HIGH, 5200) for x in JETS] + [(x + 1.75, sy * 1.62, .72, 1500) for x in JETS[:-1] for sy in (1, -1)]; n = [int(c / (1 + (x / 20) ** 1.3)) for x, _, _, c in J]; N = sum(n); s.x, s.y, hi = (np.repeat([q[k] for q in J], n) for k in (0, 1, 2)); s.v = np.sqrt(2 * 9.81 * hi) * (1 + g.normal(size=N) * .035) * np.where(g.rand(N) < .25, g.uniform(.55, 1., N), 1.); a = g.uniform(0, 6.28, N); sp = np.abs(g.normal(size=N)) * .034 + .010; s.d = np.stack([np.cos(a) * sp, np.sin(a) * sp], 1); s.T = 2 * s.v / 9.81 + .06; s.p = g.rand(N); s.r = (.0034 * g.gamma(5., .2, N) + .0008) * (1 + s.x / 45); s.pull = g.uniform(1.2, 2.6, N); s.hop = g.rand(N) < .3; s.j = g.normal(size=(N, 3)); s.w = 1 / s.T
        n = Mat('drops'); n.set(Base_Color='#e9f1f5', Roughness=.12, IOR=1.33, Transmission_Weight=.55, Specular_IOR_Level=.6); I = np.arange(N)[:, None, None] * len(V) + np.array(F)[None]; s.o = Mover(flat_mesh('drops', s.at(0, 0), I.reshape(-1, 3), n.m)); s.N = N
    def at(s, t, dt):
        """Place of every drop at t + dt; whichever flight it is on at t."""
        a = (t * s.w * .92 + s.p) % 1 * s.T / .92; b = a + dt; g = lambda q: s.v * q - 4.905 * q * q; z = .09 + g(b); wob = .010 * np.sin(b * 9 + s.j[:, :1].T[0] * 9); x = s.d * (s.v * b)[:, None] * 1.0; up = (b > s.T) & s.hop; c = b - s.T; z = np.where(up, .75 * c - 4.905 * c * c - .02, z); x = x + np.where(up[:, None], s.j[:, :2] * .5 * c[:, None], 0); P = np.stack([s.x + x[:, 0] + wob, s.y + x[:, 1] + .03 * b * b, LEVEL + z], 1); vz = s.v - 9.81 * b; st = 1 + s.pull * np.exp(-b * 5.) ; R3 = np.stack([s.r, s.r, s.r * st], 1); return (P[:, None] + s.V[None] * R3[:, None]).reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t, 0), s.at(t, 1 / FPS))


# ------------------------------------------------------------------ what grows and flies
def greens(seed=3):
    """Lawn and flower beds as woven tiles, cypresses and round trees behind them."""
    import bpy, opening_land as LA
    g = np.random.RandomState(seed); n = Mat('green'); c = n.col('c'); t = n.node('BsdfTranslucent', n.mix(1., c, '#e4f090', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.55, Specular_IOR_Level=.3); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .35; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); pal = np.array([lin(q) for q in ('#4f6a2c', '#5d7834', '#476028', '#6d7f3a')])
    def tile(N, tall, flowers=0):
        p = np.c_[g.rand(N, 2) - .5, np.zeros(N)]; a = g.uniform(0, 6.28, N); h = tall * g.uniform(.5, 1.2, N); w = g.uniform(.0025, .005, N) * (1 + tall * 2); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); e = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * w[:, None]; b = d * (h * g.uniform(.1, .6, N))[:, None]; V = np.stack([p - e, p + e, p + b * .35 + [0, 0, 1] * h[:, None] * .6 + e * .8, p + b * .35 + [0, 0, 1] * h[:, None] * .6 - e * .8, p + b + [0, 0, 1] * h[:, None] + e * .1, p + b + [0, 0, 1] * h[:, None] - e * .1], 1).reshape(-1, 3); k = np.arange(N)[:, None] * 6; F = np.r_[k + [0, 1, 2, 3], k + [3, 2, 4, 5]]; col = pal[g.randint(4, size=N)] * g.uniform(.7, 1.2, N)[:, None]; C = (col[:, None] * np.array([.5, .5, .9, .9, 1.15, 1.15])[None, :, None]).reshape(-1, 3)
        if flowers:
            Vs, Fs, Cs, q = [V], [F], [C], len(V); u, f = ball((0, 0, 0), 1., 10)
            for _ in range(flowers): r = g.uniform(.022, .038); z = tall * g.uniform(.8, 1.2); Vs.append(u * [r, r, r * .7] * (1 + .12 * g.normal(size=(len(u), 1))) + [g.uniform(-.5, .5), g.uniform(-.5, .5), z]); Fs.append(np.asarray(f) + q); q += len(u); Cs.append(np.tile(lin(('#e08a1a', '#d8641a', '#e6a824')[g.randint(3)]) * g.uniform(.8, 1.1), (len(u), 1)))
            V, F, C = map(np.concatenate, (Vs, Fs, Cs))
        o = flat_mesh('tile', V, F, n.m, cols=dict(c=C), smooth=False); d = o.data; bpy.data.objects.remove(o); return d
    def lay(d, x, y, z=-.05): o = bpy.data.objects.new('t', d); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, g.randint(4) * math.pi / 2); return o
    lawn, bed = [tile(5200, .085) for _ in range(3)], [tile(900, .30, 34) for _ in range(3)]
    for s in (1, -1):
        for x in np.arange(4.4, FRONT - 3, 1.): lay(bed[g.randint(3)], x, s * 6.15); [lay(lawn[g.randint(3)], x, s * y) for y in np.arange(7.15, 14.4, 1.)]
    # not a carpet: longer blades along the kerb, clover and dry places, petals blown from the beds
    tuft, dry, petals_ = [tile(260, .20) for _ in range(3)], [tile(2600, .11) for _ in range(2)], []
    for d in dry: a = d.color_attributes['c']; q = np.empty(len(d.vertices) * 4, np.float32); a.data.foreach_get('color', q); q = q.reshape(-1, 4); q[:, :3] = q[:, :3] * [1.9, 1.45, 1.2]; a.data.foreach_set('color', q.ravel())
    for s in (1, -1):
        for x in np.arange(4.4, FRONT - 3, .5):
            for y in (5.72, 6.72): o = lay(tuft[g.randint(3)], x + g.normal() * .1, s * (y + g.normal() * .03)); o.scale = (.5, .16, g.uniform(.7, 1.3)); o.rotation_euler = (0, 0, g.choice((0, math.pi)))
        for x, y in g.uniform((4.4, 7.3), (FRONT - 4, 14.), (150, 2)):
            if noisy(np.array([x]), np.array([y]), 3.4, 12, 3)[0] > .06: o = lay(dry[g.randint(2)], x, s * y, -.04); k = g.uniform(.7, 1.5); o.scale = (k, k * g.uniform(.6, 1.), g.uniform(.8, 1.2))
        for _ in range(170): petals_.append((g.uniform(5, FRONT - 4), s * (6.5 + abs(g.normal()) * 1.3 * g.choice((1, 1, 1, -.9)))))
    P = np.array(petals_); a = g.uniform(0, 6.28, len(P)); k = g.uniform(.012, .022, len(P)); V = np.stack([np.c_[P[:, 0] + k * np.cos(a + i * math.pi / 2) * (1, .6)[i % 2], P[:, 1] + k * np.sin(a + i * math.pi / 2) * (1, .6)[i % 2], np.where(abs(P[:, 1]) < 5.7, .012, .055) + .012 * (i % 2)] for i in range(4)], 1).reshape(-1, 3); flat_mesh('petals', V, np.arange(len(V)).reshape(-1, 4), n.m, cols=dict(c=np.repeat(np.array([lin('#e08a1a'), lin('#c8551a')])[g.randint(2, size=len(P))], 4, 0)), smooth=False)
    G = LA.Grove(9)
    for s in (1, -1):
        for x, y, k, z in ((14., 10.8, 'neem', .62), (24., 11.2, 'neem', .70), (35., 10.6, 'neem', .62), (30., 21., 'neem', 1.3), (18., 22., 'neem', 1.2), (44., 22., 'date', 1.2), (8., 20., 'date', 1.1), (60., 24., 'neem', 1.5)): G.put(k, x + g.normal() * .4, s * (y + g.normal() * .4), z, g.uniform(0, 6), g.randint(4), 0.)
    # cypresses: dense dark flames of scale leaves
    for s in (1, -1):
        for x in np.arange(10., FRONT - 6, 5.2):
            N = 9000; h = 4.4 * g.uniform(.72, 1.18); fat = g.uniform(.8, 1.2); tilt = g.normal(size=2) * .10; z = g.rand(N) ** 1.15; a = g.uniform(0, 6.28, N); r = .52 * fat * (np.sin(np.pi * np.clip(z * .86 + .10, 0, 1)) ** .8) * (1 - .55 * z) * (1 + .16 * np.sin(3 * a + 7 * z + x) + .10 * np.sin(5 * a + 13 * z)) * g.uniform(.72, 1.02, N); p = np.stack([r * np.cos(a) + tilt[0] * z * z * 2, r * np.sin(a) + tilt[1] * z * z * 2, .25 + z * h], 1); d = np.stack([np.cos(a) * .35, np.sin(a) * .35, 1 + 0 * a], 1) + g.normal(size=(N, 3)) * .22; d /= np.linalg.norm(d, axis=1, keepdims=True); e = np.cross(d, g.normal(size=(N, 3))); e /= np.linalg.norm(e, axis=1, keepdims=True); l = g.uniform(.10, .22, N)[:, None]; V = np.stack([p, p + d * l * .5 + e * .016, p + d * l, p + d * l * .5 - e * .016], 1).reshape(-1, 3); C = np.repeat(np.array([lin('#3a4f2a'), lin('#475f33'), lin('#304524')])[g.randint(3, size=N)] * (.55 + .6 * (r / .52))[:, None], 4, 0); o = flat_mesh('cypress', V, np.arange(4 * N).reshape(-1, 4), n.m, cols=dict(c=C), smooth=False); o.location = (x, s * 8.1, 0); q, f, _ = pipe([(x, s * 8.1, 0), (x, s * 8.1, h * .8)], [.07, .02], 8); flat_mesh('stem', q, f, G.bark)


class Parakeets:
    """A few rose-ringed parakeets crossing the garden: quick beats, long tails."""
    def __init__(s, n=6):
        g = np.random.RandomState(8); s.b = [(V3(27 + g.uniform(-3, 4), 17 + 2.1 * k + g.normal() * .6, 6.4 + g.normal() * .7), V3(g.normal() * .4, -9.2 + g.normal() * .3, .35 + g.normal() * .15), g.uniform(0, 6.28), g.uniform(5.4, 6.4)) for k in range(n)]; m = plain('parakeet', '#4f9a2c', .6); s.F = None; s.o = Mover(flat_mesh('birds', s.at(0), s.F, m))
    def at(s, t):
        V, F, k = [], [], 0
        for p, v, ph, f in s.b:
            q = p + v * t + V3(0, 0, .10 * math.sin(2 * t + ph)); w = math.sin(2 * math.pi * f * t + ph); d = v / np.linalg.norm(v); e = np.cross(d, (0, 0, 1)); e /= np.linalg.norm(e); u = np.cross(e, d); B, f_, _ = pipe([q + d * a for a in (.17, .15, .11, .04, -.05, -.12, -.24, -.38)], [.004, .022, .030, .036, .030, .016, .010, .003], 8); V.append(B); F.append(np.asarray(f_) + k); k += len(B)
            for sd in (1, -1):
                a1, a2 = .75 * w + .15, 1.05 * math.sin(2 * math.pi * f * t + ph - .7); r = lambda l, a, x: q + d * x + e * sd * l * math.cos(a) + u * l * math.sin(a); s1 = r(.11, a1, 0) - q; tip = s1 + e * sd * .15 * math.cos(a2) + u * .15 * math.sin(a2); V.append(np.array([q + d * .06, q - d * .05, q + s1 + d * .055, q + s1 - d * .07, q + tip - d * .03, q + tip - d * .055])); F.append(np.array([(0, 1, 3, 2), (2, 3, 5, 4)]) + k); k += 6
        s.F = np.concatenate(F); return np.concatenate(V)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


class Walkers:
    """A servant comes along the basin with an oil lamp on a brass tray, a guard walks away on the other side."""
    def __init__(s):
        import bpy, opening_army as OA, opening_land as LA, opening_people as OP
        class Lamp(OA.Foot):
            def __init__(q, seed): super().__init__(seed, 0., 0., .92, .03, flag=2.); q.m = OP.Man('mahout', seed, .013, coat='#cfc4a8'); q.th = OA.Things(); q.pole = 1.; q.th.add('tray', *OA.turned([(0, .0), (.0, .15), (.012, .17), (.028, .18), (.02, .165), (.008, .15), (.008, 0)], 30), 'brass', '#b08a3c', 'spear', dust=.02); q.th.add('lamp', *OA.turned([(.01, .0), (.01, .035), (.03, .016), (.05, .05), (.075, .055), (.07, .02)], 24), 'brass', '#b08a3c', 'spear', dust=.02)
            def places(q, k):
                t = k / FPS; m = q.m; z = m.size; bob = .012 * math.sin(4 * math.pi * t / q.T_); c = {sd: ((.34, .135 * sd, 1.06 + bob), (-.5, .7, -.7)) for sd in (1, -1)}; B = m.march(t, q.x, q.y, q.v, q.T_, carry=c); C = B['chest']; M = np.eye(4); M[:3, 3] = (C @ np.append(V3(.37, 0, 1.045 + bob) * z, 1))[:3]; return B, {'spear': M}
        s.a, s.b = Lamp(7), OA.Foot(31, 0., 0., .95, .02); M = LA.stuffs(); s.T = [LA.Troupe(q, M, 'walker') for q in (s.a, s.b)]; from mathutils import Matrix; s.M = [Matrix.Translation((20.5, 3.75, .0)) @ Matrix.Rotation(math.pi, 4, 'Z'), Matrix.Translation((22., -3.9, 0.))]
        for q, w in zip(s.T, s.M):
            for o in q.ob: o.matrix_world = w
        n = Mat('wick'); e = n.node('Emission', (1., .50, .12), 60.); n.L.new(e, n.o.inputs[0]); v, f = ball((0, 0, 0), 1., 12); s.f = flat_mesh('wick', v * [.011, .011, .030], f, n.m); s.f.visible_shadow = False; l = bpy.data.lights.new('wicklight', 'POINT'); l.energy = 9; l.color = (1., .52, .2); l.shadow_soft_size = .02; s.l = bpy.data.objects.new('wicklight', l); bpy.context.scene.collection.objects.link(s.l)
    def to(s, k):
        from mathutils import Vector
        [q.to(k) for q in s.T]; L = [s.M[0] @ Vector((s.a.places(k + j)[1]['spear'] @ np.array((0, 0, .11, 1)))[:3]) for j in (0, 1)]; g = 1 + .12 * math.sin(k * 1.9) + .08 * math.sin(k * 3.7); K = []
        for q in L: m = np.eye(4); m[2, 2] = g; m[:3, 3] = q; K.append(m)
        rail(s.f, K); s.l.location = L[0] + Vector((0, 0, .05)); s.l.data.energy = 9 * g


class House:
    """Quiet people about the palace: a woman walks along the arcade with a tray of flowers, one stands at the balcony, a gardener sits at the marigolds."""
    def __init__(s):
        import opening_army as OA, opening_land as LA, opening_women as OW; from mathutils import Matrix; M = LA.stuffs(); s.L = []
        class One:
            def __init__(q, m, f, th=None, at=None): q.m, q.f, q.th, q.g = m, f, th, at
            def static(q): return [dict(name=n, F=F, mat=m, rest=V, col=c) for n, V, F, W, m, c in q.m.parts] + (q.th.static() if q.th else [])
            def at(q, k): B = q.f(k / FPS); return q.m.mesh(B) + (q.th.at({'tray': B['chest'] @ OW.move(V3(*q.g) * q.m.size)}) if q.th else [])
        def tray(kind):
            th = OA.Things(); g = np.random.RandomState(4); th.add('dish', *OA.turned([(0, .0), (.0, .15), (.03, .20), (.07, .23), (.062, .22), (.012, .14), (.012, 0)], 26), 'brass', '#a07a35', 'tray')
            for i in range(26): r_, a_ = .17 * math.sqrt(g.rand()), g.uniform(0, 6.28); u, f = ball((0, 0, 0), 1., 8); th.add('fl%d' % i, u * [.034, .034, .026] + [r_ * math.cos(a_), r_ * math.sin(a_), .05 + .05 * g.rand()], f, 'cloth', ('#e08a1a', '#d8641a', '#e6a824', '#d9cdb8')[g.randint(4)], 'tray')
            return th
        hold = {sd: ((.27, .17 * sd, 1.10), (-.5, .7, -.7)) for sd in (1, -1)}; a, b, c = OW.Woman(1), OW.Woman(2), OW.Man('mahout', 12, .013, coat='#b9a882'); sill = {1: ((.30, .20, 1.08), (-.4, .8, -.5)), -1: ((.30, -.14, 1.06), (-.4, .8, -.5))}
        for e, x, y, z, turn in ((One(a, lambda t: a.march(t, 0, 0, .78, 1.16, carry=hold), tray(0), (.30, 0, 1.07)), FRONT + 1.25, 12.6, 1.2, -90), (One(b, lambda t: OW.stand(b, t, 6., -14., 8., sill, 2)), FRONT - .62, -8.52, 6.80, 180), (One(c, lambda t: OW.squat(c, t)), 17.6, -5.45, .0, -75)):
            q = LA.Troupe(e, M, 'house'); s.L.append(q); m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(R(turn), 4, 'Z')
            for o in q.ob: o.matrix_world = m
    def to(s, k): [q.to(k) for q in s.L]


# ------------------------------------------------------------------ the picture
def eye_at(t): q = ease(t, -2.2, 7.4); return look(V3(-3.6 + 6.1 * q, -.55 + .50 * q, 1.62 - .20 * q) + by_hand(t, 41, .022), V3(30., .55 - .50 * q, 4.1 - .3 * q) + by_hand(t, 42, .12))
def draw_palace(frames):
    import bpy, time
    s, cam = scene(sun=SUN5, exposure=float(os.environ.get('EXPOSURE', .0)), clouds=1.7, cloudseed=42., power=40.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transmission_bounces, c_.transparent_max_bounces = 5, 3, 2, 2, 8; cam.data.lens = 27; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6
    m, mw = sandstone(), sandstone('marble', .30); front(m, mw); wings(m, mw); floor(m, mw); pavilion(m, mw); os.environ.get('LEAN') or greens(); print('built', flush=True)
    for x, y, z, k in LAMPS: l = bpy.data.lights.new('lamp', 'POINT'); l.energy = 150 * k; l.color = (1., .52, .19); l.shadow_soft_size = .12; o = bpy.data.objects.new('lamp', l); o.location = (x, y, z); s.collection.objects.link(o)
    K = unpack('palace'); cm = curtain_mat(); C_ = []
    for i in range(2):
        q = K['curtain%d' % i].astype(float); u, v = np.meshgrid(np.linspace(0, 1, 2 * NU - 1), np.linspace(0, 1, 2 * NV - 1), indexing='ij'); C_.append((Mover(flat_mesh('curtain', OC.finer(q[0], NU, NV, 2).reshape(-1, 3), OC.grid_faces(2 * NU - 1, 2 * NV - 1), cm, dict(at=np.stack([u.ravel() * (1 if i == 0 else .7), v.ravel(), 0 * u.ravel()], 1)))), q))
    pool, jets, birds, folk = Pool(), Jets(), Parakeets(), Walkers(); house = House(); d = os.path.join(OUT, 'palace'); os.makedirs(d, exist_ok=True); print('all built', flush=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; a, b = eye_at(t), eye_at(t + 1 / FPS); rail(cam, (a, b)); cam.data.dof.focus_distance = 14.; pool.to(t); jets.to(t); birds.to(t); folk.to(f); house.to(f); [o.to(*(OC.finer(q[f + j], NU, NV, 2) for j in (0, 1))) for o, q in C_]; s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.png'; shoot(p); print('picture', f, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    if ARG[0] == 'move': move()
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
        draw_palace(L)
