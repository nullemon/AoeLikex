"""Shot 3 of the opening film: the gate of a market town in the morning. The crowd draws aside, and out of the dark passage an elephant steps into the sun, on the beat of the drum.

    CAST=<dir> python3 tools/blender/opening_gate.py move                    works out elephant and pennants once (tools/film/gate.npz)
    python3 tools/blender/opening_gate.py freeze                            builds the town behind the wall with city.py and keeps it (tools/film/gatetown.blend)
    CAST=<dir> W=1280 SAMPLES=14 python3 tools/blender/opening_gate.py draw <out> 0-5      pictures <out>/gate/0000.png ... (144 in all)
    python3 tools/blender/opening_gate.py check                             feet, distances and the moment of the step, in numbers

Built after the town gates of Gujarat, Malwa and Bundelkhand: brick under old limewash, a stone foot, a hanging gallery of carved timber, shops against the wall. The town and the fort above it are those of city.py.
The street runs along X, the gate stands at x = 0 and looks towards +X; the sun stands at +Y.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'gate', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
import opening_palace as PA, opening_fort as FO, opening_army as OA, opening_people as OP, opening_women as OW
from opening_fort import blocks, noisy, sm, sheet
SECONDS, N = 6., 144
SUN3 = (58., 11.5)                                             # bearing and height of the morning sun
STEP = 2.0                                                    # the moment at which the front foot comes down in the light (12.0 of the film)
EDGE = .60                                                    # where the shadow ends on the ground under that foot
TOWER = (1.434, 8.2, 3.4)                                      # the round tower that throws the shadow: middle and radius
ARCH, SPRING = 2.25, 2.95                                     # half the width of the passage, height at which the arch begins
BEAM = (14.1, 7.0)                                           # the gap beside the tower that lets one beam through: its far end, and the floor of the house built over it
LEFT, RIGHT, TOP, DEEP_ = -5.2, 5.2, 10.4, 8.                 # the gatehouse
NX, NY = -5.70, 1.70                                            # how far the near stall stands from the place it had when people filled the street
GALLERY = 6.75                                                # floor of the hanging gallery
BUFF, LIME, BRICK, SANDST = lin('#a88d69'), lin('#c9b48f'), lin('#8d5236'), lin('#a48a68')
WALK3 = Walk(period=2., stride=1.88, t0=-.5, x0=-2.974)
def mend(fn, *swap):
    """The same function with some of its numbers exchanged: opening_elephant.py itself stays as the other scenes need it."""
    import inspect, textwrap, opening_elephant as OE
    q = textwrap.dedent(inspect.getsource(fn))
    for a, b in swap: assert q.count(a) == 1, a; q = q.replace(a, b)
    d = dict(vars(OE)); exec(q, d); return d[fn.__name__]


class Turned(Walk):
    """The heavy walk of opening_elephant.py, the head turned a little to where we stand, so that an eye is seen."""
    def weigh(s): Turned.pose = mend(Walk.pose, ("rot('z', 1.8 * c(1, .33)", "rot('z', -4.5 + 1.8 * c(1, .33)"), ("rot('z', 1.6 * c(1, .40)", "rot('z', -4.5 + 1.6 * c(1, .40)"))
class Calm(Bull):
    """Ears that stand off and open when they like, each by itself: neither keeps step with the legs."""
    def loosen(s): Calm.bones = mend(Bull.bones, ("beat = math.sin(math.pi * min(u / .62, 1)) ** 2; calm = .55 + .45 * math.sin(2 * math.pi * (.09 * t + s.ph[5]))", "beat = s.flap(t, sd); calm = 1."), ("(4 + 32 * beat * calm)", "(30 + 36 * beat * calm)"))
    def flap(s, t, sd):
        if not hasattr(s, 'when'): g = np.random.RandomState(4); a = np.cumsum(g.uniform(1.35, 2.7, 12)) - 7.; s.when = {1: [(q, g.uniform(.5, 1.), g.uniform(1.1, 1.5)) for q in a], -1: [(q + g.uniform(.65, 1.05), g.uniform(.5, 1.), g.uniform(1.1, 1.5)) for q in a]}      # one opens while the other closes
        return sum(h * math.sin(math.pi * (t - q) / l) ** 2 for q, h, l in s.when[sd] if 0 < t - q < l)
WALK4 = Turned(WALK3.T, WALK3.L, t0=WALK3.t0, x0=WALK3.x0, heavy=1.)
def bull3(): return Calm(WALK4, .02, CAST, Dress(), OC.Wind((-.9, -.5, 0), .35, 2))


# ------------------------------------------------------------------ cloth and paint
def ridge(p):
    """Flat cloth between narrow creases; each crease has its own depth and width, some are missing."""
    q = p / math.pi; i = np.round(q); h = lambda k: np.modf(np.abs(np.sin(i * 12.9898 + k) * 43758.5453))[0]; w = .13 + .20 * h(1.); u = np.clip(np.abs(q - i) / w, 0, 1); return -(1 - u * u * (3 - 2 * u)) * np.clip(1.5 * h(4.) - .15, 0, 1.2) + .10 * np.sin(2 * p + 6 * h(9.) * 0)
def drape(m, col, edge):
    """The head cloth as one thin sheet: lies on the crown, falls free from the widest place, spreads over the shoulders and hangs down the back in folds that open towards the hem."""
    h = OW.HEADC; cell = .012; ax, P = OP.grid((-.40, -.46, .70), (.36, .46, 1.86), cell); lo = np.array([a[0] for a in ax]); D = OP.flesh(P, .05); f = smin(D['chest'] - .016, np.maximum(D['up'] - .012, abs(P[1]) - .26), .05); f = smin(f, D['neck'], .05); f = np.minimum(f, smin(egg(P, h + V3(-.022, 0, .022), (.112, .094, .102)), egg(P, h + V3(-.115, 0, -.02), (.050, .056, .052)), .03)); f = np.minimum(f, D['waist'] - .02); f = np.broadcast_to(f, [len(a) for a in ax]).astype(np.float32); nu, nv = 150, 120; u, v = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); o = h + V3(-.03, 0, .02); R0 = np.linspace(.02, .40, 96); g = np.random.RandomState(m.seed + 3); a1, a2 = g.uniform(0, 6.28, 2); out = np.zeros((nu, nv, 3)); nd = 34; zl = .93 + .035 * np.sin(2.2 * u + a1)
    H_ = np.linspace(0, 1, nv - nd); far = np.zeros((nu, nv)); prev = np.zeros(nu)
    for j in range(nv):
        if j < nd: ph = R(4 + 86 * j / (nd - 1)); z = np.full(nu, o[2]); el = math.cos(ph); fl = math.sin(ph)
        else: z = o[2] + (zl - o[2]) * H_[j - nd]; el, fl = 0., 1.
        open_ = np.interp(z, [.9, 1.15, 1.32, 1.44, 1.52, 1.75], [66, 74, 88, 104, 112, 112]) if j >= nd else np.full(nu, 112.); th = math.pi + u * np.radians(open_); dx, dy = np.cos(th) * fl, np.sin(th) * fl; q = np.stack([o[0] + dx[:, None] * R0, o[1] + dy[:, None] * R0, z[:, None] + el * R0], -1); d = trilinear(f, lo, cell, q.reshape(-1, 3)).reshape(nu, -1); hit = np.where((d < 0).any(1), R0[len(R0) - 1 - np.argmax((d < 0)[:, ::-1], 1)], 0.)
        if j >= nd: k = np.convolve(np.pad(hit, 6, 'edge'), np.ones(13) / 13, 'valid'); hit = np.maximum(hit, k); hit = np.maximum(hit, prev - .0022)      # cloth does not follow the hollow of the neck
        prev = hit; free = np.clip((j - nd * .7) / (nv - nd * .7), 0, 1); am = .003 + .020 * free ** .8; ang = u * 1.95; wob = .5 * np.sin(3.1 * free + a2) + .35 * np.sin(5 * ang + a1); e = ridge(ang * 8.5 + wob + 1.2 * np.sin(2 * ang + a2)) * am + .45 * am * np.sin(ang * 5.3 + a1 + 1.6 * free); rr = hit + .010 + am * .9 + e; out[:, j] = np.stack([o[0] + dx * rr, o[1] + dy * rr, z + el * rr], -1); far[:, j] = e / am
    V = out.reshape(-1, 3); c = np.repeat(col[None], len(V), 0) * (1 + .38 * np.clip(far.ravel(), -1, .2))[:, None]; b = np.zeros((nu, nv), bool); b[:4] = b[-4:] = True; b[:, -5:-1] = True; b[:, -8:-7] = True; c[b.ravel()] = edge * .9; a = np.clip((V[:, 2] - 1.40) / .13, 0, 1); a = a * a * (3 - 2 * a); e = np.clip((V[:, 2] - .98) / .16, 0, 1); w = np.zeros((len(V), len(OP.J)), np.float32); w[:, OP.J.index('head')] = a; w[:, OP.J.index('chest')] = (1 - a) * e; w[:, OP.J.index('waist')] = (1 - a) * (1 - e); return ('veil', V.astype(np.float32), OC.grid_faces(nu, nv), w, 'shade', np.clip(c, 0, 1))
# the nearest people wear cloth that was worked out over their walking bodies (tools/film/gatecloth.npz): seed of the man: how high the hanging coat begins, shoulder wrap or not
SEWN = {41: (1.085, True), 44: (1.085, True), 45: (1.085, False), 47: (1.085, False), 53: (1.085, False)}; RING, WRAP = 132, (61, 31)
class Shape:
    """The body in its sleeves, as the thing a wrap lies on."""
    def __init__(s, m): s.size = m.size; i = [k for k, q in enumerate(m.parts) if q[0] in ('body', 'coat_')]; s.parts = [('body%d' % k, *m.parts[k][1:]) for k in i]; s.skins = [m.skins[k] for k in i]
    def whole(s): return s
    def mesh(s, B): Ms = [B[j] for j in OP.J]; return [k(Ms) for k in s.skins]
def coat_cut(m):
    """The hanging part of a coat as flat cloth: rows from the chest (or the belt) to the hem, a little longer than the body above the belt, wider at the hem, gathered unevenly."""
    top = SEWN[m.seed][0]; hem = m.hem; g = np.random.RandomState(m.seed); a = np.arange(RING) * 2 * math.pi / RING; belt = 1.045; up = max(int(round((top - belt) / .027)), 1); dn = int(round((belt - hem) / .027)); z = np.r_[np.linspace(top, belt, up + 1), np.linspace(belt, hem, dn + 1)[1:]]; zz = [.60, 1.00, 1.10, 1.25, 1.38, 1.47]; f = np.clip((belt - z) / (belt - hem), 0, 1); ry = np.interp(np.maximum(z, 1.0), zz, [.205, .162, .158, .178, .186, .120]) + .070 * f; rx = np.interp(np.maximum(z, 1.0), zz, [.165, .118, .116, .124, .116, .080]) + .075 * f; puff = .030 * np.sin(math.pi * np.clip((z - belt) / max(top - belt, .05), 0, 1)) * (up > 2); e = 2 / 2.5; c, s_ = np.cos(a), np.sin(a); ox, oy = np.sign(c) * np.abs(c) ** e, np.sign(s_) * np.abs(s_) ** e
    w = sum(g.uniform(.5, 1.) * np.sin(k * a + g.uniform(0, 6.28)) for k in (9, 11, 14, 17)) / 2.2; am = .004 + .022 * f ** .7; k = 1 + puff / .15; P = np.stack([np.outer(ox, rx * k + am) + np.outer(w * c, am) + .004, np.outer(oy, ry * k + am) + np.outer(w * s_, am), np.repeat(z[None], RING, 0)], -1); return P, up
def sew():
    """Once: lets the coats and wraps fall and walk along for the length of the scene."""
    k_ = sys.argv; sys.argv = ['x', 'none', '.']; import opening_village as OV; sys.argv = k_; OV.SECONDS = SECONDS; only = ARG[2].split(',') if len(ARG) > 2 else None; D = dict(unpack('gatecloth')) if only else {}
    global _sewn; _sewn = {}      # nobody wears the old ones meanwhile
    for n, q in crowd().items():
        m = q.m
        if m.seed not in SEWN or (only and n not in only): continue
        z = m.size; t0 = -1.9; G = move((float(q.c[0](t0)), float(q.c[1](t0)), 0)) @ rot('z', q.head(t0)); I_ = np.linalg.inv(G); pose = lambda t: {j: I_ @ v for j, v in q.pose(max(t, t0)).items()}; back = lambda A: A @ G[:3, :3].T + G[:3, 3]
        P, up = coat_cut(m); NW = P.shape[1]; P = P.reshape(-1, 3) * z; c = OC.Cloth(P, .55 / len(P)); I = c.sheet(RING, NW, 0., 3e-3, .5)
        for step, soft in ((1, 0.), (2, .5)):
            for h in range(step): c.link(I[RING - step + h], I[h], soft)
        e = np.stack([I[-1, :-1], I[0, :-1], I[0, 1:], I[-1, 1:]], 1); c.quads = np.concatenate([c.quads, e]); c.w = np.maximum(np.bincount(c.quads.ravel(), minlength=c.n), 1); a, b = I[:, 0], I[:, up]; pins = {'chest' if up > 2 else 'waist': (a, P[a]), 'pelvis': (b, P[b])}
        if up > 2: bp = P[b].copy(); bp[:, 2] += .030 * z; pins['pelvis'] = (b, bp)      # drawn up through the belt: it bags over it
        c.pin(np.r_[a, b]); c.drag = 1.; low = I[:, up:].ravel(); c.leash(low, np.repeat(b, NW - up), 1.01); D[n + '_coat'] = back(OV.worn(c, pose, 0., pins, lambda B, P: OV.bodies(B, P, OV.LOWER + OV.BODY[2:4], z, .010), OC.Wind((-.5, .25, 0), .5, m.seed), 60))
        if SEWN[m.seed][1]: D[n + '_wrap'] = back(OV.wrap_(m.shape, pose, 0.))
        print(n, 'sewn', flush=True)
    pack('gatecloth', D)
_sewn = None
def sewn(name):
    global _sewn
    if _sewn is None: f = os.path.join(FILM, 'gatecloth.npz'); _sewn = unpack('gatecloth') if os.path.exists(f) else {}
    return _sewn.get(name)
class Hung:
    """Those cloths on their wearer, drawn with a finer mesh."""
    def __init__(s, name, m):
        s.L = []; P, up = coat_cut(m); col, edge = m.dyes; g = np.random.RandomState(m.seed + 5)
        for key, ring in (('_coat', True), ('_wrap', False)):
            Q = sewn(name + key)
            if Q is None: continue
            nu, nv = (RING, P.shape[1]) if ring else WRAP; F, sh = s.fine(Q[0], nu, nv, ring), None; nU, nV = F.shape[:2]; fc = OC.grid_faces(nU, nV)
            if ring: rest = s.fine(P.reshape(-1, 3), nu, nv, True); c = np.repeat(col[None], nU * nV, 0).reshape(nU, nV, 3); c[:, -2:] = edge * .8; c[:, -5:-4] = c[:, -5:-4] * .5 + edge * .4
            else: a, b = np.meshgrid(np.linspace(-.92, .92, nU), np.linspace(0, .84, nV), indexing='ij'); rest = np.stack([-.2 * np.cos(a / .2), -.2 * np.sin(a / .2), 1.5 - b], -1); c = np.repeat(m.wrap[None], nU * nV, 0).reshape(nU, nV, 3); d = np.minimum(np.minimum(a + .92, .92 - a), .84 - b); q = (d < .016) | ((d > .030) & (d < .040)); c[q] = c[q] * .35 + edge * .6
            c = c.reshape(-1, 3) * (1 + .22 * (speck(rest.reshape(-1, 3) + m.seed, 2.2) - .5))[:, None]; s.L.append((name + key, dict(name=key, F=fc, mat='woven' if hasattr(m, 'woven') and not (ring and SEWN[m.seed][1]) else 'cloth', rest=rest.reshape(-1, 3).astype(np.float32), col=np.clip(c, 0, 1)), nu, nv, ring))
    def fine(s, Q, nu, nv, ring):
        Q = np.asarray(Q, float).reshape(nu, nv, 3)
        if not ring: return OC.finer(Q, nu, nv, 3)
        w = 4; R_ = OC.finer(np.concatenate([Q[-w:], Q, Q[:w + 1]]), nu + 2 * w + 1, nv, 2); return R_[2 * w:2 * (w + nu) + 1]
    def static(s): return [q[1] for q in s.L]
    def at(s, k): return [s.fine(sewn(n)[min(max(k, 0), N + 1)], nu, nv, ring).reshape(-1, 3) for n, _, nu, nv, ring in s.L]
LEGS = ('#8f8168', '#5c352c', '#454a52', '#857658', '#6c573a', '#978a70')
def garb(m, k=1.):
    """Clothes that hang: pleats below the belt, cloth that bags over it, folds pulled from the shoulder, rings at elbow, wrist, knee and ankle. In the shape itself, with darker valleys, worn hems and uneven dye."""
    if hasattr(m, 'garbed'): return m
    if m.seed in (41, 45): m.woven = True
    m.garbed = True; P = []; g = np.random.RandomState(m.seed + 7); a1, a2, a3 = g.uniform(0, 6.28, 3); edge = lin(('#7a2a1c', '#b98a3a', '#2f3f5a', '#c9b78e')[g.randint(4)]); leg = lin(LEGS[g.randint(len(LEGS))])
    hem = min([float(np.min(q[1][:, 2])) for q in m.parts if q[0] in ('coat_', 'tunic', 'lower')] or [9.])
    if m.seed in SEWN:
        m.shape = Shape(m); m.hem = hem - .02; m.dyes = (np.median(np.asarray(next(q for q in m.parts if q[0] == 'coat_')[5], float), 0), edge); m.wrap = next((np.median(np.asarray(q[5], float), 0) for q in m.parts if q[0] == 'shawl'), None); cut = SEWN[m.seed][0]; m.parts = [q for q in m.parts if q[0] != 'shawl']
    over = [q[1][:, 2].min() for q in m.parts if q[0] == 'shawl']
    for n, V, F, W, mat, c in m.parts:
        if n == 'veil': P.append(drape(m, np.median(np.asarray(c, float), 0), edge)); continue
        if mat not in ('cloth', 'quilt') or n in ('turban', 'tail') or n.startswith(('sash', 'edge')):
            if n.startswith(('sash', 'edge')): V = np.asarray(V, float); d = V * [1, 1, 0]; V = (V + d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9) * (.024 if n[0] == 's' else .012)).astype(np.float32)
            P.append((n, V, F, W, mat, c)); continue
        V = np.asarray(V, float); x, y, z = V.T; q = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = np.zeros_like(V); [np.add.at(N, F[:, j], q) for j in range(4)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N[:, 2] *= .4; w = speck(V + m.seed, 3.2); t = np.arctan2(y, x + 1e-6); bell = lambda v, a, b: np.exp(-((v - a) / b) ** 2); f, sh, c = 0 * x, 0 * x, np.array(c, float)
        def fold(p, amp): nonlocal f, sh; e = ridge(p); f = f + (e + .55) * amp; sh = sh + np.minimum(e, 0) * np.minimum(amp / .008, 1.2)
        low = np.clip((1.0 - z) / .42, 0, 1) ** .8; arm = np.clip((np.abs(y) - .19) / .03, 0, 1) * (z > .88); a = np.clip((np.abs(y) - .178) / .31, 0, 1.1)
        if n in ('coat_', 'tunic', 'lower'):
            fold(t * 5.5 + 1.5 * np.sin(2 * t + a1) + 2.2 * w + .9 * z, .021 * low * (1 - arm)); fold(t * 8.5 + 1.2 * np.sin(3 * t + a3) + 2 * w + a2, .009 * (bell(z, 1.115, .045) + bell(z, .975, .04)) * (1 - arm)); f += .016 * bell(z, 1.125, .045) * (1 - arm); fold((z + (.75 + .3 * np.sin(a1)) * np.abs(y - .05 * np.sin(a3)) + .25 * x) * 24 + 5 * w, .0060 * bell(z, 1.29, .12) * (1 - arm)); ta = np.arctan2(x, z - 1.4 + .75 * np.abs(y)); fold(a * 27 + 1.8 * np.sin(ta + a3) + .9 * np.sin(2 * ta + a1) + 7 * w, arm * (.0012 + .0060 * bell(a, .52, .13) + .0048 * bell(a, .98, .12) + .004 * bell(a, .05, .10))); lo = z.min(); dn = np.clip((lo + .24 - z) / .24, 0, 1) * (1 - arm); rd = np.stack([np.cos(t), np.sin(t), 0 * t], 1); flare = dn ** 1.6 * (.016 + .013 * np.sin(3 * t + a2) + .006 * np.sin(7 * t + a1)); V = V + rd * flare[:, None]; f *= 1 - .4 * (z < lo + .012)
            if over: cov = np.clip((z - over[0] - .19) / .06, 0, 1) * (np.abs(y) < .37); f = f * (1 - cov) - .020 * cov
            b = (z < lo + .026) & (arm < .5); c[b] = edge * .8; b = (z > lo + .044) & (z < lo + .058) & (arm < .5); c[b] = c[b] * .4 + edge * .5; c *= (1 - .25 * np.clip((lo + .22 - z) / .22, 0, 1))[:, None]
        elif n == 'legs': c = leg * (c.mean(1) / c.mean())[:, None]; tl = np.arctan2(y - np.sign(y) * .098, x); sg = np.sign(y); fold(z * 34 + 2.2 * np.sin(tl + a1 + sg) + 1.2 * np.sin(2 * tl + a2) + 7 * w, .001 + .008 * bell(z, .47, .07) + .010 * bell(z, .19, .055)); fold(tl * 2.2 + 9 * z * sg + 4 * w + a3, .006 * bell(z, .60, .22) + .005 * bell(z, .32, .10)); f += .009 * bell(z, .34, .15) - .012 * bell(z, .135, .02); f -= .002 + .035 * np.clip((z - hem - .03) / .08, 0, 1); F = F[z[F].max(1) < hem + .20]
        elif n == 'skirt': md = np.median(c[z > .4], 0); b = np.clip((.40 - z) / .05, 0, 1)[:, None]; c = c * (1 - b) + md * b; b = np.clip(1.6 - np.abs(z - .150) / .010, 0, 1) + np.clip(1.4 - np.abs(z - .215) / .006, 0, 1); b = np.clip(b, 0, 1)[:, None] * .8; c = c * (1 - b) + lin('#c79a48') * b; fold(t * 8 + 1.5 * np.sin(3 * t + a1) + 2.2 * w, .013 * low)
        elif n == 'shawl': d = np.clip((1.62 - z) / .25, .18, 1); fold(t * 3.4 + 2.2 * z + 1.1 * np.sin(t + a2) + 1.5 * w, .012 * d); f = f + .030 * np.clip((1.17 - z) / .06, 0, 1); lo = z.min(); b = np.abs(((z - lo) / .030) % 2 - .5) < .22; b &= z < lo + .20; c[b] = c[b] * .45 + edge * .5
        elif n == 'bodice': fold((z - .8 * np.abs(y)) * 30 + 4 * w, .008 * bell(z, 1.20, .07) * np.clip((np.abs(y) - .05) / .06, 0, 1)); fold((z + .5 * np.abs(y)) * 40 + 5 * w, .004)
        else: fold(t * 9 + 4 * w + 12 * z, .004)
        if n in ('coat_', 'tunic'):      # a standing collar with its edge
            ax, G_ = OP.grid((-.22, -.24, 1.38), (.18, .24, 1.56), .011); D = OP.flesh(G_, .5); h = smin(D['chest'], D['neck'], .05); h = np.maximum(np.maximum(h - .017, abs(G_[1]) - .105), np.maximum(1.41 - G_[2], G_[2] - 1.492 + .28 * np.clip(G_[0] + .02, 0, .14))); v_, k_ = nets(OP.closed(np.broadcast_to(h, [len(q_) for q_ in ax])), np.array([q_[0] for q_ in ax]), .011); wc = np.zeros((len(v_), len(OP.J)), np.float32); up = np.clip((v_[:, 2] - 1.44) / .06, 0, 1) * .5; wc[:, OP.J.index('chest')] = 1 - up; wc[:, OP.J.index('neck')] = up; cc = np.repeat(np.median(c, 0)[None], len(v_), 0); cc[v_[:, 2] > 1.478 - .28 * np.clip(v_[:, 0] + .02, 0, .14)] = edge * .8; P.append(('collar', v_.astype(np.float32), k_, wc, 'cloth', cc))
        c = np.clip(c * (1 + .42 * np.clip(sh, -1.3, 0))[:, None] * (1 + .30 * (speck(V + 2 * m.seed, 2.1) - .5))[:, None], 0, 1); P.append((n, (V + N * f[:, None] * k).astype(np.float32), F, W, mat, c))
    if m.seed in SEWN: P = [(n, V, (F[~((np.abs(V[F][..., 1]) < .222) & (V[F][..., 2] < cut - .012)).any(1)] if n == 'coat_' else F), W, q, c) for n, V, F, W, q, c in P if not n.startswith('edge') and not (n == 'collar' and SEWN[m.seed][1])]; P = [(n, V, (F[~((np.abs(V[F][..., 1]) < .27) & (V[F][..., 2] > hem + .13) & (V[F][..., 2] < 1.03)).all(1)] if n in ('body', 'legs') else F), W, q, c) for n, V, F, W, q, c in P]
    if hasattr(m, 'woven'): P = [(n, V, F, W, 'woven' if n in ('coat_', 'collar', 'shawl') else q, c) for n, V, F, W, q, c in P]
    m.parts = P; m.skins = [Skin(V * m.size, W) for _, V, F, W, _, _ in P]; return m


FACE = (-.50, .50, .55, 3.25)      # the front of head and trunk that the painter covers: y from, to, z from, to
def face_art(path, d=1300):
    """The painted front of the animal: a great flower on the brow, rows of dots, a vine down the trunk. Flowers and leaves only."""
    from PIL import Image, ImageDraw, ImageFilter
    y0, y1, z0, z1 = FACE; S_ = 2; w, h = int((y1 - y0) * d) * S_, int((z1 - z0) * d) * S_; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(im); g = np.random.RandomState(2); q = lambda y, z: ((y - y0) * d * S_, (z1 - z) * d * S_); poly = lambda P, c: D.polygon([q(*p) for p in P], fill=c); white, red, pink, ochre, blue, green = '#e6ddc6', '#a82c18', '#c05a62', '#d99a26', '#2f6a78', '#3f6e44'
    def dot(y, z, r_, c): r_ *= g.uniform(.88, 1.12); D.ellipse([*q(y - r_, z + r_), *q(y + r_, z - r_)], fill=c)
    def leaf(y, z, a, l, wd, c): u = np.linspace(0, 1, 14); e = wd * np.sin(math.pi * u ** .8); X = np.r_[u * l, (u * l)[::-1]]; Y = np.r_[e, -e[::-1]]; poly([(y + p * math.cos(a) - k * math.sin(a), z + p * math.sin(a) + k * math.cos(a)) for p, k in zip(X, Y)], c)
    def flower(y, z, r_, n, c, c2, ring=True):
        for k in range(n): leaf(y, z, 2 * math.pi * (k + .5) / n, r_ * 1.18, r_ * .20, c2)
        for k in range(n): leaf(y, z, 2 * math.pi * k / n, r_, r_ * .24, c); leaf(y, z, 2 * math.pi * k / n, r_ * .72, r_ * .10, white)
        dot(y, z, r_ * .26, ochre); dot(y, z, r_ * .14, red)
        if ring: [dot(y + r_ * 1.36 * math.cos(b), z + r_ * 1.36 * math.sin(b), r_ * .055, white) for b in np.linspace(0, 6.283, int(n * 3) + 1)[:-1]]
    flower(0, 2.63, .092, 12, red, ochre); [dot(.170 * math.cos(b), 2.63 + .170 * math.sin(b), .0042, (white, ochre)[i % 2]) for i, b in enumerate(np.linspace(0, 6.283, 61)[:-1])]; [leaf(.142 * math.cos(b), 2.63 + .142 * math.sin(b), b, .024, .0065, (blue, green)[i % 2]) for i, b in enumerate(np.linspace(0, 6.283, 25)[:-1])]
    for sd in (1, -1):
        flower(sd * .225, 2.76, .042, 8, pink, green); flower(sd * .262, 2.50, .036, 8, blue, ochre)
        for i, c, r_ in ((0, white, .0050), (1, red, .0040), (2, ochre, .0050)):
            for u in np.linspace(0, 1, 30): dot(sd * (.030 + .020 * i + .27 * u ** 1.0 + .02 * i), 2.33 - .028 * i + .13 * math.sin(u * 2.2) - .06 * u, r_, c)
        for z in np.arange(2.20, .8, -.017): e = .098 - .040 * (2.2 - z) / 1.4; dot(sd * e, z, .0042, white); int((2.2 - z) / .017) % 2 or dot(sd * (e + .015), z, .0036, red)
    for i, z in enumerate(np.arange(2.24, .85, -.068)): k = 1 - .35 * (2.24 - z) / 1.4; [leaf(0, z, R(90 + sd * 52), .060 * k, .013 * k, (green, blue)[i % 2]) for sd in (1, -1)]; i % 2 == 0 and flower(0, z - .034, .025 * k, 6, (pink, red, ochre)[(i // 2) % 3], white, False)
    im = im.resize((w // S_, h // S_), 3).filter(ImageFilter.GaussianBlur(.5)); im.save(path); return path
def tusk(sd):
    """Longer and thinner than those of the war elephant, in one slow curve."""
    c = spline([hp(2.02, .165 * sd, 1.98), hp(2.15, .232 * sd, 1.73), hp(2.33, .298 * sd, 1.47), hp(2.60, .325 * sd, 1.31), hp(2.90, .290 * sd, 1.305), hp(3.16, .205 * sd, 1.44)], 7); n = len(c); return c, .047 * (1 - (np.arange(n) / (n - 1)) ** 2.2 * .88)
def crown(b):
    """The head of an old Asian bull seen from the front: two high domes with a dip between them, full temples and cheeks, loose skin in folds."""
    from scipy.sparse import coo_matrix, diags
    S = b.S = {k: b.S[k] for k in (b.S.files if hasattr(b.S, 'files') else b.S)}; V = np.array(S['V'], float); F = np.asarray(S['faces']); h = np.clip(S['W'][:, b.J.index('head')] * 1.6, 0, 1) * (1 - np.clip(np.asarray(S['trunk'], float), 0, 1)); i = np.r_[F[:, 0], F[:, 1], F[:, 2], F[:, 3]]; j = np.r_[F[:, 1], F[:, 2], F[:, 3], F[:, 0]]; A = coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), (len(V),) * 2).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; U = V.copy(); m = h * np.clip((V[:, 2] - 2.62) / .20, 0, 1)
    for _ in range(16): U += .5 * m[:, None] * (A @ U - U)
    x, y, z = U.T; e = lambda q, c, w: np.exp(-((q - c) / w) ** 2); top = z[m > .5].max(); up = np.clip((z - 2.60) / max(top - 2.60, .05), 0, 1); up = up * up * (3 - 2 * up)
    dome = e(np.abs(y), .165, .115); dip = e(y, 0, .058); U[:, 2] = z + h * up * (-.012 * dome + .010 * dip); U[:, 0] = x + h * (.016 * dome - .003 * dip) * e(z, top - .16, .16) * (x > 1.75)
    wide = .17 * e(z, 2.68, .26) * e(x, 1.82, .30) + .26 * e(z, 2.18, .20) * e(x, 1.90, .28) - .05 * e(z, 2.36, .06) * e(x, 2.02, .14); U[:, 1] = y * (1 + h * wide)
    q = np.sin(U[:, 0] * 75 + 12 * speck(U, 3.) + 9 * np.abs(U[:, 1])); U[:, 2] -= .0045 * m * np.clip(q - .3, 0, 1); print('crown: highest %.3f, was %.3f; widest cheek %.3f, was %.3f' % (U[m > .5, 2].max(), V[m > .5, 2].max(), np.abs(U[h > .5, 1]).max(), np.abs(V[h > .5, 1]).max())); S['V'] = U.astype(np.asarray(b.S['V']).dtype); e = np.cross(U[F[:, 2]] - U[F[:, 0]], U[F[:, 3]] - U[F[:, 1]]); Q = np.zeros_like(U); [np.add.at(Q, F[:, k], e) for k in range(4)]; Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-12; o = h > 0; Q *= np.sign((Q[~o] * S['N'][~o]).sum()); S['N'] = np.where(o[:, None], Q, S['N']).astype(np.float32); b.skin = type(b.skin)(S['V'], S['W'])
def hairs(b, tk, n=420):
    """Sparse stiff hair on the crown and brow, as old elephants have."""
    V, Q = b.S['V'], b.S['N']; g = np.random.RandomState(8); i = np.flatnonzero((V[:, 2] > 2.70) & (b.S['W'][:, b.J.index('head')] > .8) & (np.abs(V[:, 1]) < .34)); i = g.choice(i, n); P = V[i] + g.normal(size=(n, 3)) * .006; d = Q[i] + g.normal(size=(n, 3)) * .35 + [.25, 0, .1]; d /= np.linalg.norm(d, axis=1, keepdims=True); l = g.uniform(.025, .075, n)[:, None]; w = np.cross(d, g.normal(size=(n, 3))); w *= .0009 / np.linalg.norm(w, axis=1, keepdims=True); bend = np.array((.3, 0, -.25)); A = np.stack([P - w, P + w, P + d * l * .55 + w * .8, P + d * l * .55 - w * .8, P + d * l + bend * l * .35 + w * .3, P + d * l + bend * l * .35 - w * .3], 1); k = np.arange(n)[:, None] * 6; tk.rigid(flat_mesh('crownhair', A.reshape(-1, 3), np.concatenate([k + [0, 1, 2, 3], k + [3, 2, 4, 5]]), plain('crownhair', '#2a211b', .5), smooth=False), 'head')
def paint_face(b, art):
    """Lays the painted front on the hide and draws the creases of the skin deeper."""
    import bpy
    o = next(q for q in bpy.data.objects if q.name.startswith('hide')); a = o.data.attributes.new('front', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(b.S['N'][:, 0] * 1.9 - .35, 0, 1).astype(np.float32)); n = Mat.__new__(Mat); n.m = bpy.data.materials['hide']; n.t = n.m.node_tree; n.N, n.L = n.t.nodes, n.t.links; n.b = next(k for k in n.N if k.type == 'BSDF_PRINCIPLED'); x = n.node('SeparateXYZ', n.attr('rest')).node.outputs; q = n.N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(art, check_existing=True); q.image.alpha_mode = 'CHANNEL_PACKED'; q.extension = 'CLIP'; q.interpolation = 'Cubic'; n.L.new(n.node('CombineXYZ', n.map(x[1], FACE[0], FACE[1]), n.map(x[2], FACE[2], FACE[3])), q.inputs[0]); r = n.attr('rest'); worn = n.f('MULTIPLY', n.f('MULTIPLY', q.outputs[1], n.f('MULTIPLY', n.attr('front', False), n.attr('head', False))), n.map(n.noise(r, 24., 5, .7), .32, .48, .35, .96)); base = n.b.inputs['Base Color'].links[0].from_socket
    crease = n.map(n.cracks(n.v('MULTIPLY', n.v('ADD', r, n.v('SCALE', n.noise(r, 7., 3, out=1), .10)), (1., 1., 2.1)), 11.), 0, .10, .34, 1., 'SMOOTHSTEP'); ring = n.map(n.cracks(n.v('MULTIPLY', n.v('ADD', r, n.v('SCALE', n.noise(r, 5., 3, out=1), .09)), (1., 1., 3.6)), 7.5), 0, .085, 0., 1., 'SMOOTHSTEP'); low = n.map(n.node('SeparateXYZ', r).node.outputs[2], 1.7, 2.3, .74, .16); ring = n.f('SUBTRACT', 1., n.f('MULTIPLY', n.f('SUBTRACT', 1., ring), low)); base = n.v('SCALE', n.mix(.45, base, '#4a4746'), n.f('MULTIPLY', n.f('MULTIPLY', crease, ring), n.map(n.noise(r, 3.1, 5, .65), .35, .65, .42, .66))); n.L.new(n.mix(worn, base, q.outputs[0]), n.b.inputs['Base Color'])
    for k in n.N:
        if k.type == 'BUMP': k.inputs['Distance'].default_value *= 2.6; k.inputs['Strength'].default_value = 1.
    # less dust than in the field; bare pink skin only at the tip of the trunk and the rims of the ears
    tr = np.asarray(b.S['trunk'], float); z = np.asarray(b.S['V'])[:, 2]; get = lambda o, k: (lambda v: (o.data.attributes[k].data.foreach_get('value', v), v)[1])(np.zeros(len(o.data.vertices), np.float32)); put = lambda o, k, v: o.data.attributes[k].data.foreach_set('value', np.asarray(v, np.float32)); put(o, 'dust', .30 * get(o, 'dust')); put(o, 'pale', np.clip(tr * sm(1.05, .62, z), 0, 1) * .8)
    e = bpy.data.materials['ear']; n = Mat.__new__(Mat); n.m = e; n.t = e.node_tree; n.N, n.L = n.t.nodes, n.t.links; n.b = next(k for k in n.N if k.type == 'BSDF_PRINCIPLED'); c = n.b.inputs['Base Color'].links[0].from_socket; n.L.new(n.v('SCALE', c, n.map(n.attr('edge', False), .62, .97, .42, .95, 'SMOOTHSTEP')), n.b.inputs['Base Color'])
    for q in n.N:
        if q.type == 'BSDF_TRANSLUCENT': n.L.new(n.v('SCALE', q.inputs['Color'].links[0].from_socket, .62), q.inputs['Color'])
    # eyes a little larger and turned forwards in their lids, so that they are seen from the front
    own = lambda k: [q for q in bpy.data.objects if q.name.split('.')[0] == k]; pts = lambda q: np.array([v.co[:] for v in q.data.vertices])
    for q in own('eye'):
        c = pts(q).mean(0); sd = np.sign(c[1]); a = -sd * R(30); T = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))); out = T @ (0, sd, 0)
        for k in ('eye', 'lids', 'lashes'):
            for o_ in own(k):
                P = pts(o_)
                if np.sign(P[:, 1].mean()) != sd: continue
                w = np.ones(len(P)) if k != 'lids' else (1 - np.repeat(np.linspace(0, 1, 26), 72)) ** 1.3; P = P + w[:, None] * ((P - c) * 1.28 @ T.T + c + out * .016 - P); o_.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); o_.data.update()
    # they look ahead and hold a wet point of light, which falls on nothing else
    c = bpy.data.collections.new('eyes'); l = bpy.data.lights.new('wet', 'POINT'); l.energy, l.shadow_soft_size, l.color = 260., .16, (1., .93, .82); h = bpy.data.objects.new('wet', l); bpy.context.scene.collection.objects.link(h); h.location = (9.5, -3.4, 3.7); h.light_linking.receiver_collection = c; h.visible_volume_scatter = False
    for q in [q for q in bpy.data.objects if q.name.split('.')[0] == 'eye']:
        c.objects.link(q); P = np.zeros(3 * len(q.data.vertices), np.float32); q.data.attributes['rest'].data.foreach_get('vector', P); P = P.reshape(-1, 3); sd = np.sign(P[:, 1].mean()) if abs(P[:, 1].mean()) > .05 else np.sign(np.array([v.co[1] for v in q.data.vertices]).mean()); P = P - P.mean(0); d = np.array((.52, sd * .85, -.08)); put(q, 'ir', np.arccos(np.clip(P @ (d / np.linalg.norm(d)) / .043, -1, 1)))


# ------------------------------------------------------------------ people who walk where they want to
class Person:
    """Somebody with a way of their own: keys (moment, x, y), turn (moment, bearing in degrees). Every step is planned beforehand: a foot that stands, stands; it is lifted only to go somewhere else."""
    def __init__(s, man, keys, turn=None, T=1.08, carry=None, th=None, at=None, look=None, lean=3., z=0., seed=0, sit=None):
        from scipy.interpolate import PchipInterpolator as Pc
        garb(man)
        s.m, s.th, s.fix, s.carry, s.T, s.z, s.lean, s.sit = man, th, at or {}, carry or {}, T, z, lean, sit; g = s.g = np.random.RandomState(900 + seed); s.w = g.uniform(0, 6.28, 8); K = np.array(keys, float); K = np.r_[[K[0] - [9, 0, 0]], K, [K[-1] + [9, 0, 0]]] if len(K) > 1 else np.r_[[K[0] - [9, 0, 0]], [K[0] + [20, 0, 0]]]; s.c = [Pc(K[:, 0], K[:, k]) for k in (1, 2)]
        Q = np.array(turn, float); Q[:, 1] = np.degrees(np.unwrap(np.radians(Q[:, 1]))); s.q = Q; s.see = look; s.steps = {}
        duty = .62; f0 = g.rand()
        for sd, off in ((1, 0.), (-1, .5)):
            L, prev = [], None
            for n in range(-4, int((SECONDS + 3) / T) + 3):
                t0 = (n + off + f0) * T; tm = t0 + .5 * duty * T; h = R(s.head(tm)); p = np.array([s.c[0](tm), s.c[1](tm)]) + .088 * man.size * sd * np.array((-math.sin(h), math.cos(h))) + g.normal(size=2) * .008; a = math.degrees(h) + sd * 7
                if prev is not None and np.hypot(*(p - prev[0])) < .075 and abs(a - prev[1]) < 11: p, a = prev
                L.append((t0, p, a)); prev = (p, a)
            s.steps[sd] = L
    def head(s, t):
        q = s.q; k = np.searchsorted(q[:, 0], t); 
        if k == 0: return q[0, 1]
        if k == len(q): return q[-1, 1]
        u = (t - q[k - 1, 0]) / (q[k, 0] - q[k - 1, 0]); return q[k - 1, 1] + (q[k, 1] - q[k - 1, 1]) * u * u * (3 - 2 * u)
    def foot(s, sd, t):
        """Place on the ground, bearing, lift, pitch, share of the weight."""
        L, duty = s.steps[sd], .62 * s.T; i = max(j for j, q in enumerate(L[:-1]) if q[0] <= t); t0, p, a = L[i]; _, p2, a2 = L[i + 1]; far = np.hypot(*(p2 - p)); moved = far > 1e-6 or abs(a2 - a) > 1e-6; ah = V3(math.cos(R(a)), math.sin(R(a)), 0)[:2]; go = lambda b, c, h: float(np.clip(((c - b) @ np.array((math.cos(R(h)), math.sin(R(h))))) / .62, -.25, 1.1)); was = go(L[i - 1][1], p, a) if i else 0.; will = go(p, p2, a2)
        if t < t0 + duty: w = (t - t0) / duty; return p, a, 0., -17 * max(was, 0) * (1 - smooth(w / .14)) + 40 * max(will, 0) * smooth((w - .62) / .38) ** 1.4, 1. if .12 < w < .88 or not moved else .5
        if not moved: return p, a, 0., 0., 1.
        w = (t - t0 - duty) / (s.T - duty); q = smooth(w ** .9); up = max(will, 0); return p + (p2 - p) * q, a + (a2 - a) * q, (.030 + .035 * min(far / .6, 1)) * math.sin(math.pi * w), 40 * up + 13 * up * math.sin(min(w * 4, 1) * math.pi) - (57 * up) * smooth(w / .85), 0.
    def pose(s, t):
        m = s.m; z = m.size; w = s.w; h = s.head(t); x, y = float(s.c[0](t)), float(s.c[1](t)); e = .06; v = np.array([float(c(t + e) - c(t - e)) / (2 * e) for c in s.c]); sp = np.hypot(*v); k = min(sp / 1., 1.15); F = {sd: s.foot(sd, t) for sd in (1, -1)}; ld = F[1][4] - F[-1][4]; f0 = s.steps[1][0][0]; ph = (t - f0) / s.T; c = lambda f, q: math.cos(2 * math.pi * f * (ph - q)); side = V3(-math.sin(R(h)), math.cos(R(h)), 0); idle = 1 - min(k * 2, 1)
        off = side * (.020 * c(1, .30) * min(k * 2, 1) + .022 * math.sin(.62 * t + w[0]) * idle); r = move(V3(x, y, s.z - .028 * z + .016 * k * c(2, .13)) + off) @ rot('z', h) @ about((0, 0, .95 * z), rot('z', -4.5 * k * c(1, 0) + 3 * idle * math.sin(.4 * t + w[1])), rot('x', 2.4 * k * c(1, .32) + 2.0 * idle * math.sin(.62 * t + w[0])), rot('y', 2 + 2 * k)); A = {}
        for sd in (1, -1):
            p, a, up, pitch, _ = F[sd]; el = .115 * z if pitch > 0 else -.062 * z; cc, ss = math.cos(R(pitch)), math.sin(R(pitch)); d = V3(math.cos(R(a)), math.sin(R(a)), 0); f = move(V3(p[0], p[1], s.z + up) + d * (el - el * cc) + V3(0, 0, el * ss)) @ rot('z', a) @ rot('y', pitch); an = V3(OP.A0[0], OP.A0[1] * sd, OP.A0[2]) * z; F0 = f @ move(-V3(0, an[1], 0)); A[sd] = (F0, (F0 @ np.append(an, 1))[:3])
        L = .990 * (np.linalg.norm(OP.K0 - OP.H0) + np.linalg.norm(OP.A0 - OP.K0)) * z
        for _ in range(5):      # the body sinks as far as the longer leg asks for
            low = 0.
            for sd in (1, -1):
                hp_ = (r @ np.append(V3(OP.H0[0], OP.H0[1] * sd, OP.H0[2]) * z, 1))[:3]; d = A[sd][1] - hp_; fl = L * L - d[0] ** 2 - d[1] ** 2
                if fl > 0: low = max(low, -d[2] - math.sqrt(fl))
            if low < 1e-4: break
            r = move((0, 0, -low)) @ r
        yaw, nod = 0., 0.
        if s.see: g_ = s.see(t); q = V3(*g_[0]) - V3(x, y, s.z + 1.6 * z); yaw = ((math.degrees(math.atan2(q[1], q[0])) - h + 180) % 360 - 180); yaw = float(np.clip(yaw, -78, 78)) * g_[1]; nod = float(np.clip(-math.degrees(math.atan2(q[2], np.hypot(q[0], q[1]))), -28, 20)) * g_[1]
        look_ = yaw + 5 * math.sin(.7 * t + w[2]) + 3 * math.sin(1.3 * t + w[3]); tw = 8 * k * c(1, 0) + .22 * yaw; B = m.spine(r, s.lean + 3 * k + 1.2 * math.sin(.9 * t + w[4]), tw, nod * .8 + 2 * math.sin(.8 * t + w[5]), look_ - .22 * yaw)
        for K_, sd in (('L', 1), ('R', -1)):
            q = lambda u: V3(u[0], u[1] * sd, u[2]); F0, an = A[sd]; f = R(F[sd][1]); hint = V3(math.cos(f), math.sin(f), 0); lw = m.limb(B, B['pelvis'], q(OP.H0), q(OP.K0), q(OP.A0), an, hint, ('thigh' + K_, 'shin' + K_)); F0 = F0.copy(); F0[:3, 3] += lw - an; B['foot' + K_] = F0; s.slip = max(getattr(s, 'slip', 0), float(np.linalg.norm(lw - an)))
        C = B['chest']; pt = lambda u: (C @ np.append(np.array(u, float) * z, 1))[:3]
        for sd in (1, -1):
            q = s.carry.get(sd)
            if callable(q): q = q(t)
            if q is None: sw = -sd * c(1, .04) * k; q = ((.03 + .17 * sw + .015 * math.sin(1.1 * t + w[6]), sd * .265, .855 + .05 * abs(sw)), (-1, .25, -.1))
            m.hand(B, sd, pt(q[0]), *q[1:])
        return B
    kid = hung = None
    def ride(s, B, t):
        """The little one sits on the shoulders, legs in front, one hand on the turban, the other shows the elephant."""
        z, k = s.m.size, s.kid.size; S = B['chest'] @ move((-.112 * z, 0, 1.470 * z - .875 * k)) @ about((0, 0, .95 * k), rot('z', 4 * math.sin(.9 * t)), rot('y', -4 + 3 * math.sin(1.7 * t + 1))); h = (B['head'] @ np.append(V3(.07, .02, 1.72) * z, 1))[:3]; q = float(sm(1.8, 2.4, t)); C = lambda *v: OA.put(S, V3(*v) * k); g_ = s.see(t); return s.kid.sit(S, 66, 82, 6, 0, 2, 12 * math.sin(.8 * t), {1: h, -1: (1 - q) * C(.32, -.10, 1.15) + q * C(.50, -.24, 1.50 + .03 * math.sin(6 * t))})
    def static(s): return [dict(name=n, F=F, mat=q, rest=V, col=c) for m_ in ([s.m] + ([s.kid] if s.kid else [])) for n, V, F, W_, q, c in m_.parts] + (s.hung.static() if s.hung else []) + (s.th.static() if s.th else [])
    def at(s, k):
        t = k / FPS; B = s.sit(s, t) if s.sit else s.pose(t); out = s.m.mesh(B)
        if s.kid: out = out + s.kid.mesh(s.ride(B, t))
        if s.hung: out = out + s.hung.at(k)
        if s.th: out = out + s.th.at({n: f(s, B, t) for n, f in s.fix.items()})
        return out


def head_of(t): return np.array((WALK3.x0 + WALK3.v * (t - WALK3.t0) + 1.9, 0., 2.5))
def notice(t0, dt=.7, most=.9): return lambda t: (head_of(t), most * float(sm(t0, t0 + dt, t)))
def on_chest(p, turn=None): return lambda s, B, t: B['chest'] @ move(V3(*p) * s.m.size) @ (turn if turn is not None else np.eye(4))
def on_head(s, B, t):
    """What is carried on the head stays level, whatever the neck does."""
    M = np.eye(4); M[:3, 3] = (B['head'] @ np.append(V3(-.012, 0, 1.745) * s.m.size, 1))[:3]; h = R(s.head(t)); M[:3, :3] = rot('z', math.degrees(h))[:3, :3]; return M @ rot('x', 1.3 * math.sin(2.9 * t + s.w[7])) @ rot('y', 1.1 * math.sin(2.3 * t))
def staff_at(up, foot=None): return lambda s, B, t: s.m.grip(B, -1, up)


def lathe(prof, seg=30):
    r, z = np.array([(b, a) for a, b in prof], float).T; a = np.arange(seg) * 2 * math.pi / seg; P = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None] + 0 * a], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(r) - 1), np.arange(seg), indexing='ij'); q = (j + 1) % seg; return P, np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1).reshape(-1, 4)
def basket(T, where, r=.24, h=.17, fill='#c98a1e', heap=.10, seed=0, fruit=0., x=0, y=0, z=0):
    g = np.random.RandomState(seed); a = np.linspace(0, 2 * math.pi, 41)
    for k in range(int(h / .022)): q = k / (h / .022); rr = r * (.72 + .28 * q ** .7); T.add('coil', *OA.tube(np.stack([rr * np.cos(a) + x, rr * np.sin(a) + y, .012 + .022 * k + .004 * np.sin(a * 20 + math.pi * k) + z], 1), .0135, 6), 'rope', '#a58a56', where, dust=.05)
    V, F = lathe([(.02, .001), (.02, r * .72)]); T.add('floor', V + [x, y, z], F, 'rope', '#8a7040', where)
    if fruit:
        n = int(2.2 * (r / fruit) ** 2)
        for i in range(n): b = g.uniform(0, 6.28); d = math.sqrt(g.rand()) * (r - fruit * .8); u, f = ball((0, 0, 0), fruit * g.uniform(.88, 1.08), 12); T.add('fruit', u + [d * math.cos(b) + x, d * math.sin(b) + y, h * .75 + heap * (1 - (d / r) ** 2) * g.uniform(.6, 1.1) + z], f, 'leather', fill if isinstance(fill, str) else fill[g.randint(len(fill))], where, dust=.03)
    else: q = np.linspace(0, 1, 12); V, F = lathe([(h * .82 + heap * (1 - e) ** 1.0 * (1 - .15 * e), max(e * r * .97, .001)) for e in q[::-1]], 30); T.add('heap', V + [x, y, z], F, 'cloth', fill, where, dust=.02)


def fine(P, n=70):
    """A drawn outline made round: many points along the same curve."""
    from scipy.interpolate import PchipInterpolator as Pc
    P = np.array(P, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return [tuple(q) for q in Pc(l, P)(np.linspace(0, l[-1], n))]
def shawl(m, col, low=1.02, edge='#b98a3a', cell=.018):
    """A cloth round the shoulders, in long folds."""
    ax, P = OP.grid((-.30, -.46, .80), (.30, .46, 1.56), cell); D = OP.flesh(P, .4); X, Y, Z = P; lo = np.array([a[0] for a in ax]); M_ = [X, abs(Y), Z]
    back = egg(P, (-.012, 0, 1.24), (.118, .172, .235)); slope = cone(M_, (-.015, .03, 1.475), (-.010, .20, 1.375), .052, .050); f = smin(smin(D['chest'] + .008, back, .06), slope, .06); f = smin(f, np.maximum(D['up'] + .012, abs(Y) - .32), .05); f = smin(f, D['neck'] - .008, .05); f = smin(f, D['waist'], .06);      # a calm back; the cloth slopes from the neck over the shoulder
    turn = np.arctan2(Y, X + 1e-6); f = f - .020 - .016 * np.clip((1.36 - Z) * 5, 0, 1) - .012 * np.clip((1.25 - Z) * 5, 0, 1) - .007 * np.sin(turn * 11 + 5 * Z) * np.clip((1.40 - Z) * 5, 0, 1); f = np.maximum(f, np.maximum(low + .05 * np.sin(turn * 2 + 1) - .10 * (X < 0) - Z, Z - 1.50 + .10 * np.clip(X, 0, .2))); V, F = nets(OP.closed(np.broadcast_to(f, [len(a) for a in ax])), lo, cell)
    d = np.abs(V[:, 1]); a = np.clip((d - .19) / .09, 0, 1) * np.clip((1.42 - V[:, 2]) / .08, 0, 1); w = np.zeros((len(V), len(OP.J)), np.float32); e = np.clip((V[:, 2] - 1.02) / .16, 0, 1); w[:, OP.J.index('chest')] = (1 - .55 * a) * e; w[:, OP.J.index('waist')] = (1 - .55 * a) * (1 - e); i = V[:, 1] > 0; w[i, OP.J.index('upL')] = .55 * a[i]; w[~i, OP.J.index('upR')] = .55 * a[~i]; c = np.repeat(lin(col)[None], len(V), 0) * (1 + .16 * (speck(V + m.seed, 8.) - .5))[:, None]; b = V[:, 2] < low + .05 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 2 + 1) - .10 * (V[:, 0] < 0) + .035; c[b] = lin(edge) * .8; q = ('shawl', V.astype(np.float32), F, w, 'cloth', c); m.parts.append(q); m.skins.append(Skin(q[1] * m.size, w)); return m
def child(seed, size=.60, coat='#a8472a'):
    """A small one: the head larger for the body, no beard."""
    m = OP.Man('mahout', seed, .020, coat=coat); h = OP.J.index('head'); c = V3(0, 0, 1.50); P = []
    for q in m.parts:
        if q[0] in ('beard', 'moustache', 'turban', 'tail'): continue
        V = q[1].astype(float)
        if q[0] == 'head':      # short black hair, uneven at the edge
            u = V - OP.HEADC; e = u / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-9); rag = .012 * np.sin(e[:, 1] * 31) + .010 * np.sin(e[:, 2] * 23 + e[:, 0] * 17); cap = (u[:, 2] > .042 + rag - .9 * np.clip(.030 - u[:, 0], 0, .10)) & (u[:, 2] > -.055 + rag); F_ = q[2][cap[q[2]].all(1)]; H_ = V + e * (.016 + .004 * np.sin(e[:, 1:2] * 60 + 4 * e[:, :1]) + .003 * np.sin(e[:, 2:3] * 45)); k = q[3][:, h][:, None]; P.append(('hair', (H_ + (H_ - c) * .30 * k).astype(np.float32), F_, q[3], 'hair', np.repeat(lin('#15100c')[None], len(V), 0)))
        k = q[3][:, h][:, None]; P.append((q[0], (V + (V - c) * .30 * k).astype(np.float32), *q[2:]))
    m.parts = P; m.size = size; m.skins = [Skin(V * size, W) for _, V, F, W, _, _ in P]; return m
FOLD = {1: ((.215, -.09, 1.17), (-.3, 1, -.5)), -1: ((.235, .07, 1.12), (-.3, 1, -.5))}; CLASP = {sd: ((.235, .035 * sd, 1.02 - .02 * sd), (-.5, 1, -.3)) for sd in (1, -1)}
HIP = lambda sd: ((.055, .205 * sd, 1.045), (-.45, 1, .0)); BROW = ((.150, -.13, 1.585), (.0, 1, -.1)); CHIN = ((.150, .03, 1.43), (-.2, .8, -.7))


def crowd():
    """Who is there: no two dressed or moving alike, nobody with idle arms; close groups that open."""
    L = {}; g = np.random.RandomState(5); Man, Woman = OP.Man, OW.Woman; W = lambda t: float(sm(2.3, 2.9, t) * sm(4.9, 4.2, t))      # one of them greets the riders
    def one(name, *a, **k): L[name] = Person(*a, seed=len(L) * 7 + 3, **k)
    # in front of the eye, from behind, in the shade: they draw apart
    one('near1', shawl(Man('mahout', 41, .011, coat='#39404a'), '#4a2a2c', .98, cell=.012), [(.0, 9.05, -2.35), (.25, 9.04, -2.40), (1.6, 8.85, -3.73)], [(.0, 178), (.8, 222), (2.0, 170)], T=.98, carry={1: CLASP[1], -1: ((.20, -.10, 1.24), (-.3, .9, -.6))}, look=notice(-1., .5, .8))
    T = OA.Things(); basket(T, 'head', .25, .15, ('#c8741c', '#d08a26', '#b9651a'), .09, 3, .043); one('near2', Woman(4, .011, ('#5c2420', '#26313f', '#8c5a28')), [(.0, 8.65, -1.45), (.15, 8.65, -1.42), (2.1, 8.75, .85), (3.6, 8.4, 2.9)], [(0, 172), (.65, 82), (3., 96)], T=.98, carry={1: ((.05, .27, 1.70), (-.2, 1, .1)), -1: HIP(-1)}, th=T, at=dict(head=on_head), look=notice(-1., .5, .75))
    one('near3', shawl(Man('mahout', 44, .012, coat='#5a4a38'), '#2f3f4c', 1.0, cell=.013), [(.0, 8.0, -2.15), (.2, 8.0, -2.2), (1.7, 7.35, -3.62)], [(.0, 184), (.8, 250), (2.0, 172)], T=1.0, carry=FOLD, look=notice(-.5))
    one('near4', Man('mahout', 45, .012, coat='#6a3a2a'), [(.0, 9.2, -.85), (.1, 9.2, -.8), (1.5, 9.35, .75), (3., 9.9, 2.6)], [(.0, 176), (.6, 88), (3., 76)], T=.94, carry={1: HIP(1), -1: ((.17, -.16, 1.28), (-.3, .9, -.6))}, look=notice(-1., .5, .7))
    # in the elephant's way
    T = OA.Things(); V, F = OA.solid(lambda P: ((abs(P[0]) / .33) ** 2.6 + (abs(P[1]) / .17) ** 2.6 + (abs(P[2]) / .15) ** 2.6) ** (1 / 2.6) * .15 - .15 + .004 * np.sin(30 * P[0] + 9 * P[2]), (-.40, -.24, -.22), (.40, .24, .22), .016); T.add('sack', V, F, 'cloth', '#a8916a', 'back', dust=.2); one('bearer', Man('mahout', 47, .018, coat='#6f7f86'), [(.0, 6.3, -.95), (.1, 6.27, -1.0), (1.6, 5.45, -2.55)], [(.0, 185), (.7, 262), (1.5, 240), (2.5, 165)], T=.96, lean=5., carry={1: ((.16, .27, 1.60), (.1, 1, -.5)), -1: HIP(-1)}, th=T, at=dict(back=on_chest((-.02, .285, 1.60), rot('y', -6))), look=notice(.2))
    T = OA.Things(); P, F = lathe(fine([(0, .06), (0, .10), (.04, .145), (.12, .172), (.19, .158), (.245, .10), (.275, .070), (.315, .074), (.335, .098), (.340, .094), (.318, .066), (.29, .055)]), 96); T.add('pot', P + [0, 0, .03], F, 'brass', '#a5702e', 'head', dust=.10); a = np.linspace(0, 6.283, 25); T.add('ring', *OA.tube(np.stack([.07 * np.cos(a), .07 * np.sin(a), 0 * a + .018], 1), .022, 8), 'cloth', '#8a2a1c', 'head'); one('water', Woman(5, .018, ('#33506a', '#7a2230', '#cdb27a')), [(-.6, 4.75, -1.70), (0., 5.3, -1.95), (1.9, 7.0, -2.75), (2.2, 7.05, -2.80)], [(-.5, -22), (1.6, -26), (2.7, 60), (3.3, 130)], T=1.06, carry={-1: ((.03, -.25, 1.72), (-.2, 1, .1)), 1: ((.10, .20, .98), (-.6, .9, -.2))}, th=T, at=dict(head=on_head), look=notice(2.0))
    f_ = Man('mahout', 53, .018, coat='#9c7434'); one('father', f_, [(.0, 5.3, .35), (.1, 5.3, .4), (1.6, 4.95, 1.95)], [(.0, 150), (.6, 98), (1.4, 112), (2.3, 200)], T=.94, carry={sd: ((.155, .125 * sd, 1.27), (-.3, 1, -.6)) for sd in (1, -1)}, look=notice(.0, .7, .8)); L['father'].kid = garb(child(130))
    one('talk1', shawl(Man('mahout', 56, .018, coat='#b7a884'), '#7a3028'), [(.0, 4.0, .85), (.1, 4.0, .9), (1.5, 3.35, 2.65)], [(.0, 60), (.7, 105), (1.4, 112), (2.4, 200)], T=.94, carry=FOLD, look=notice(.0))
    one('talk2', Man('bearer', 58, .018), [(.0, 4.7, 1.5), (.1, 4.7, 1.52), (1.5, 4.2, 2.65)], [(.0, 235), (.6, 130), (1.2, 100), (2.2, 198)], T=.98, look=notice(-.2), carry={1: HIP(1), -1: lambda t: (tuple(V3(.20, -.10, 1.08) * (1 - W(t)) + V3(.30, -.34, 1.66 + .02 * math.sin(7 * t)) * W(t)), tuple(V3(-.4, .9, -.4) * (1 - W(t)) + V3(-.2, .9, -.6) * W(t)))})
    T = OA.Things(); basket(T, 'arm', .19, .16, '#7a8a3a', .07, 5, .03); one('basketwoman', Woman(6, .018, ('#a8621f', '#53202c', '#8c2f26')), [(.0, 5.9, .55), (.1, 5.95, .6), (1.7, 5.85, 2.35)], [(0., 190), (.6, 100), (1.6, 110), (2.6, 195)], T=1.0, carry={1: ((.17, .30, 1.02), (-.6, .8, -.4)), -1: ((.17, .10, 1.12), (-.4, .9, -.5))}, th=T, at=dict(arm=on_chest((.10, .285, .90))), look=notice(.1))
    # the group on the left, close together
    T = OA.Things(); T.add('stick', *OA.tube([(0, 0, -1.0), (0, .006, -.4), (0, 0, .22), (.03, 0, .27), (.07, 0, .26)], [.013, .014, .013, .013, .012], 8), 'wood', '#5a3a20', 'spear'); one('old', shawl(Man('mahout', 63, .018, coat='#c2b490'), '#8a7a5c', .92), [(.0, 3.7, -1.55), (.1, 3.7, -1.58), (1.7, 3.55, -2.50)], [(.0, 170), (.8, 230), (1.7, 170), (2.6, 140)], T=1.1, lean=11., carry={-1: ((.30, -.20, 1.05), (-.5, .8, -.6)), 1: CLASP[1]}, th=T, at=dict(spear=staff_at((.05, 0, 1))), look=notice(.3))
    one('mother', Woman(9, .018, ('#8a3a5a', '#3a3a52', '#b9852f')), [(.0, 3.1, -1.9), (.15, 3.1, -1.95), (1.6, 2.95, -3.05)], [(0, 120), (.8, 215), (1.7, 160), (2.6, 125)], T=1.0, carry={1: ((.20, .10, 1.10), (-.4, .9, -.5)), -1: CHIN}, look=notice(.2)); kid = child(133, .66, '#3f6a5e'); L['boy'] = Person(kid, [(.0, 4.5, -1.45), (.05, 4.5, -1.5), (1.0, 4.4, -2.30)], [(.0, 190), (.5, 250), (1.2, 180), (2., 150)], T=.72, carry={1: ((.20, .12, 1.18), (-.4, .9, -.5)), -1: lambda t: (tuple(V3(.20, -.10, 1.1) * (1 - Q(t)) + V3(.42, -.16, 1.42) * Q(t)), (-.3, .9, -.6))}, look=notice(-.2), seed=77); Q = lambda t: float(sm(1.4, 1.9, t) * sm(4.4, 3.8, t))      # the boy points
    one('merchant', shawl(Man('mahout', 77, .018, coat='#a7553a'), '#c0a468', 1.05), [(0., 2.35, -2.95), (.5, 2.35, -2.95), (1.5, 2.2, -3.45)], [(0., 300), (.9, 250), (1.7, 140)], look=notice(.5), carry={1: HIP(1), -1: BROW})
    one('friend', Man('mahout', 86, .018, coat='#55664e'), [(0., 4.9, -3.35)], [(0, 200), (1.2, 170)], look=notice(.1), carry=FOLD); one('friend2', shawl(Man('mahout', 88, .018, coat='#8a7a60'), '#35506a', .96), [(0., 4.35, -3.75)], [(0, 170), (1.4, 160)], look=notice(.35), carry=CLASP); one('friend3', Woman(12, .018, ('#6a7a3a', '#6e2430', '#a8432a')), [(0., 5.45, -3.95)], [(0, 180), (1.4, 165)], look=notice(.6), carry={1: CLASP[1], -1: CHIN})
    # the guards of the gate and the keeper who walks beside the animal
    for i, (x, y, sd_, h) in enumerate(((.95, -3.0, 61, 6), (.75, 3.15, 66, -8))): T = OA.Things(); OA.spear(T, 'spear', 2.45, g, 1.06); one('guard%d' % i, Man('spear', sd_, .022), [(0, x, y)], [(0, h), (.6 + i * .4, h), (1.8 + i * .4, h + (22, -14)[i])], carry={-1: ((.27, -.27, 1.10), (-.5, .8, -.6)), 1: HIP(1)}, th=T, at=dict(spear=staff_at((.03, -.02, 1))), look=notice(-3., .5, .55))
    T = OA.Things(); T.add('staff', *OA.tube([(0, 0, -1.02), (0, .004, -.3), (0, 0, .45)], [.013, .014, .012], 8), 'wood', '#5a3a20', 'spear'); v = WALK3.v; one('keeper', Man('mahout', 72, .022), [(t, WALK3.x0 + v * (t + .5) + 1.35, -1.40) for t in np.arange(-1., 8., 1.)], [(0, 0), (3, -3)], T=1.12, carry={-1: ((.27, -.24, .98), (-.6, .7, -.4))}, th=T, at=dict(spear=staff_at((.10, -.04, 1))), look=lambda t: (head_of(t), .35 + .25 * math.sin(.9 * t)))
    # at the shops
    one('buyer', Woman(7, .022, ('#5a6b3c', '#8a2a2a', '#c9b78e')), [(0, 3.35, -5.15)], [(0., 262), (1., 262), (2.0, 330)], look=notice(.8, .8, .9), carry={1: ((.24, .12, 1.06), (-.5, .7, -.7)), -1: HIP(-1)})
    one('seller', Man('mahout', 81, .022, coat='#cdbf9f'), [(0, 3.4, -6.75)], [(0, 88)], sit=lambda s, t: seated(s, t, (3.4, -6.80, .42), 80))
    # by the tower and up in the gallery
    one('tower1', shawl(Man('mahout', 95, .022, coat='#7f8d74'), '#6a2430'), [(0, 3.95, 3.65)], [(0, 200)], look=notice(-.5, .6, .8), carry=FOLD); one('tower2', Woman(10, .022, ('#2f4660', '#8c2a2a', '#c9b78e')), [(0, 4.95, 3.15)], [(0, 190), (1.4, 200)], look=notice(.4), carry=CLASP)
    sill = {1: ((.34, .20, 1.02), (-.4, .8, -.5)), -1: ((.34, -.16, 1.00), (-.4, .8, -.5))}
    for i, (y, wm, sd_) in enumerate(((-2.35, 1, 11), (-1.45, 0, 91), (.75, 0, 92), (1.45, 1, 13))): one('gallery%d' % i, Woman(sd_, .022, OW.DRESS[(i * 2 + 1) % 4]) if wm else Man('mahout', sd_, .022, coat='#c4b490'), [(0, 1.0, y)], [(0, 4 - 5 * i)], z=GALLERY + .07, lean=13., carry=sill, look=notice(-3., .5, .7))
    for n, q in L.items():
        if q.m.seed in SEWN and sewn(n + '_coat') is not None: q.hung = Hung(n, q.m)
    return L


def seated(s, t, at, h):
    """Cross-legged on a board, the hands at the goods, then resting while everybody looks."""
    z = s.m.size; q = float(sm(.6, 1.6, t)); M = move(at) @ rot('z', h) @ move((0, 0, -.86 * z)); g = s.see; hd = {sd: (M @ np.append(V3(.42 - .10 * q + .05 * (1 - q) * math.sin(3.1 * t + sd), .16 * sd, 1.02 + .06 * (1 - q) * math.sin(2.3 * t + 2 * sd)) * z, 1))[:3] for sd in (1, -1)}; B = s.m.sit(M, 84, 118, 8 + 6 * (1 - q), 4 * math.sin(.8 * t), 12 - 14 * q, (10 + 40 * q) * -1 + 5 * math.sin(.7 * t), hd); return B


# ------------------------------------------------------------------ on the elephant's back
class Court(OA.Howdah):
    """The seat without drums and shields: a merchant of the town on cushions, behind him a servant with a sunshade; the mahout at the neck."""
    def __init__(s, rec, J_):
        super().__init__(rec, J_, 0); T = s.T; gone = {'shield', 'rim', 'boss', 'bowl', 'skin', 'lace', 'shaft', 'blade', 'tuft', 'stick'}; T.p = [q for q in T.p if q[0]['name'] not in gone]; s.shp = {}; s.men = [OP.Man('mahout', 303, .013, coat='#2f5a50'), OP.Man('mahout', 311, .014, coat='#7e2a20')]; [garb(q) for q in s.men]
        for k, (x, y, a) in enumerate(((-.05, .33, 90), (-.05, -.33, 90), (-.38, .0, 0))): V, F = OA.solid(lambda P: ((abs(P[0]) / .30) ** 4 + ((P[1] ** 2 + P[2] ** 2) / .11 ** 2) ** 2) ** .25 * .11 - .11, (-.36, -.16, -.16), (.36, .16, .16), .018); V = V @ rot('z', 0 if a == 90 else 90)[:3, :3].T; T.add('bolster', V + [x, y, .235], F, 'cloth', ('#8a2a1c', '#2f4a5c', '#a8782a')[k], 'seat', dust=.06)
        for sy in (1, -1): x, q = np.meshgrid(np.linspace(-.80, .80, 60), np.linspace(0, 1, 10), indexing='ij'); V = np.stack([x, sy * (.545 + .012 * np.sin(x * 26) * q), .40 - .62 * q - .03 * np.abs(np.sin(x * 12)) * q], -1); T.add('side', V.reshape(-1, 3), OC.grid_faces(60, 10), 'cloth', '#8c2a1e', 'seat', dust=.05); c = T.p[-1][0]['col'].reshape(60, 10, 3); c[:, 8:] = lin('#c4953c'); c[:, 1:2] = lin('#c4953c')
        y, q = np.meshgrid(np.linspace(-.54, .54, 44), np.linspace(0, 1, 10), indexing='ij'); V = np.stack([.795 + .012 * np.sin(y * 26) * q, y, .40 - .58 * q - .03 * np.abs(np.sin(y * 12)) * q], -1); T.add('side', V.reshape(-1, 3), OC.grid_faces(44, 10), 'cloth', '#8c2a1e', 'seat', dust=.05); c = T.p[-1][0]['col'].reshape(44, 10, 3); c[:, 8:] = lin('#c4953c'); c[:, 1:2] = lin('#c4953c')
        z = np.linspace(-1.0, 1.02, 12); T.add('pole', *OA.tube(np.stack([0 * z, 0 * z, z], 1), .014, 8), 'wood', '#7a4a24', 'shade'); n, m = 97, 12; a = np.linspace(0, 2 * math.pi, n); q = np.linspace(0, 1, m); A, Q = np.meshgrid(a, q); rib = np.abs(np.sin(A * 6)); rr = .86 * Q * (1 - .045 * rib * Q); zz = 1.04 - .34 * Q ** 2.1 - .035 * rib * Q; P = np.stack([rr * np.cos(A), rr * np.sin(A), zz], -1); i = np.arange(n * m).reshape(m, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); T.add('canopy', P.reshape(-1, 3), F, 'shade', '#d8c39a', 'shade', dust=.05); c = T.p[-1][0]['col'].reshape(m, n, 3); c[7:9] = lin('#8a241a'); c[-1:] = lin('#8a241a')
        e = P[-1]; d = np.linspace(0, 1, 5); V = (e[None] * (1 + .0 * d[:, None, None]) + np.stack([0 * d, 0 * d, -d], 1)[:, None] * (.10 + .035 * np.abs(np.sin(a * 24)))[None, :, None]); i = np.arange(n * 5).reshape(5, n); T.add('valance', V.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), 'shade', '#8a241a', 'shade', dust=.04); T.add('knob', *(lambda P: (P[0] + [0, 0, 1.03], P[1]))(OA.turned([(0, .02), (.02, .03), (.05, .032), (.08, .012), (.13, .001)], 14)), 'brass', '#a07a35', 'shade')
    def at(s, k):
        t = k / FPS; S = s.M[k]; P = lambda *v: OA.put(S, V3(*v)); w = s.w; so = lambda f, i: math.sin(f * t + w[i]); a, b = s.men; tilt = lambda k_, i: math.degrees(math.asin(np.clip(s.M[max(min(k_, len(s.M) - 1), 0)][2, 1 if i == 0 else 0], -1, 1))) * (1 if i == 0 else -1); give = lambda k_, i: float(np.clip(-1.35 * tilt(k_ - 5, i), -6, 6)); out, pl = [], {'seat': S}
        z = a.size; A = S @ move((.12 + .010 * so(3.1, 0), 0, .17 - .86 * z)) @ about((0, 0, .95 * z), rot('z', -6 + 4 * so(.5, 1)), rot('x', -2.5 * so(3.14, 0))); Ma = a.sit(A, 82, 112, 2 + 2 * so(1.2, 2) + 2 * give(k, 1), 4 * so(.7, 3), 4 + 2 * so(1.1, 4), -16 + 14 * so(.55, 5), {1: OA.put(A, V3(.36, .25, .98) * z), -1: OA.put(A, V3(.34, -.24, .98) * z)}, side=1.4 * give(k, 0)); out += a.mesh(Ma)
        z = b.size; G = S @ move((-.52 + .010 * so(3.1, 4), -.10, .13 - .36 * z)) @ about((0, 0, .95 * z), rot('z', -8 + 4 * so(.5, 2)), rot('x', -4 * so(3.14, 5))); Mb = b.sit(G, 24, 66, 3 + 2 * so(1.6, 1) + 2.5 * give(k - 3, 1), 5 * so(.9, 0), 2 + 2 * so(1.3, 2), 6 + 14 * so(.55, 4), {-1: OA.put(G, V3(.31, -.060, 1.12) * z), 1: OA.put(G, V3(.33, .050, 1.34) * z)}, side=1.8 * give(k - 3, 0)); out += b.mesh(Mb); g1, g2 = b.grip(Mb, 1), b.grip(Mb, -1); pl['shade'] = b.grip(Mb, 1, (g1[:3, 3] - g2[:3, 3]) * [.55, .5, 1] + V3(.05, 0, .1))
        nk = s.rec[k][s.k.index('neck')]; z = s.mah.size; Nk = nk @ move((1.10, 0, 2.69 - .905 * z)) @ about((0, 0, .95 * z), rot('y', 4)); Mm = s.mah.sit(Nk, 46, 66, 8 + 3 * math.sin(2 * math.pi * t + .6), 3 * so(3.14, 0), 6 + 2.5 * math.sin(2 * math.pi * t + 1.4), 8 + 10 * so(.7, 2), {1: OA.put(Nk, V3(.34, .16, .98) * z), -1: OA.put(Nk, V3(.36, -.17, 1.00) * z)}); out += s.mah.mesh(Mm); pl['ankus'] = s.mah.grip(Mm, -1, V3(-.22, -.30, 1)); return out + s.T.at(pl)


class Closed(OA.Howdah):
    """The seat with nobody to be seen: slender posts, a domed cloth roof with a fringe, curtains drawn on all sides. Roof and curtains hang on the seat and follow it late."""
    TOPZ, OUT_ = 1.08, .040
    def __init__(s, rec, J_):
        super().__init__(rec, J_, 0); T = s.T; gone = {'shield', 'rim', 'boss', 'bowl', 'skin', 'lace', 'shaft', 'blade', 'tuft', 'stick', 'ankus', 'hook'}; T.p = [q for q in T.p if q[0]['name'] not in gone]; s.shp, s.men, s.mah = {}, [], None; X, Y, H = .74, .50, s.TOPZ; gold, red = lin('#c4953c'), lin('#7e1f18')
        for sx in (1, -1):
            for sy in (1, -1): P, F = OA.turned([(.40, .017), (.44, .024), (.47, .017), (.80, .015), (.84, .021), (.88, .015), (H, .014)], 14); T.add('post', P + [sx * X, sy * Y, 0], F, 'brass', '#a07a35', 'seat', dust=.08)
        for a, b in (((-X, -Y), (X, -Y)), ((-X, Y), (X, Y)), ((-X, -Y), (-X, Y)), ((X, -Y), (X, Y))): T.add('toprail', *OA.tube([(*a, H), (*b, H)], [.013, .013], 8), 'brass', '#a07a35', 'seat')
        for k, (n, L) in enumerate((((0, 1), 2 * X), ((0, -1), 2 * X), ((1, 0), 2 * Y), ((-1, 0), 2 * Y))):      # a lining behind the curtains: nothing shines through
            u, v = np.meshgrid(np.linspace(-L / 2, L / 2, 12), np.linspace(0, 1, 12), indexing='ij'); V = np.stack([n[0] * (X + .008) - n[1] * u, n[1] * (Y + .008) + n[0] * u, H - (H - .02) * v], -1); T.add('lining', V.reshape(-1, 3), OC.grid_faces(12, 12), 'cloth', '#4a1612', 'seat')
        # curtains: one strip per side, pleats that open towards the hem, a woven border and small flowers
        s.cur = []; c = .010; g = np.random.RandomState(6)
        for k, (n, L) in enumerate((((0, 1), 2 * X + .10), ((0, -1), 2 * X + .10), ((1, 0), 2 * Y + .10), ((-1, 0), 2 * Y + .10))):
            nu, nv = int(L * 1.0 / c), int(1.42 / .014); u, v = np.meshgrid(np.linspace(-L / 2, L / 2, nu), np.linspace(0, 1, nv), indexing='ij'); m = 13 if L > 1.3 else 9; wob = .25 * np.sin(u * 5 + k) + .12 * np.sin(u * 11 + 2 * k); ph = 2 * math.pi * m * (u / L) + 1.4 * wob + .5 * np.sin(3 * v + 3 * u); deep = (.007 + .011 * v ** .7) * (1 + .4 * np.sin(u * 7 + k)); f = deep * np.sin(ph) + .3 * deep * np.sin(2 * ph + 1); f = f + .012 * v; hem = .010 * np.sin(ph + .6) * v
            z = H - .005 - (H + .10) * v + hem; o = s.OUT_ + f; n_, e_ = V3(*n, 0), V3(-n[1], n[0], 0); base = V3(n[0] * X, n[1] * Y, 0); V = base + n_ * o[..., None] + e_ * u[..., None] + V3(0, 0, 1) * z[..., None]
            q = np.arange(nu) / nu * L * 1.35; low = (H + .10) * (1 - v); C = np.repeat(lin('#8c2a1f')[None], nu * nv, 0).reshape(nu, nv, 3) * (1 + .10 * np.sin(ph))[..., None]; a, b_ = np.meshgrid(q, np.linspace(0, H + .10, nv), indexing='ij'); ro = np.floor(b_ / .115); dx = (a + .055 * (ro % 2)) % .11 - .055; dz = b_ % .115 - .0575; fl = np.hypot(dx, dz) < .021 * (1 + .25 * np.cos(5 * np.arctan2(dz, dx))); C[fl] = lin('#c79a45') * .9
            for lo, hi, co in ((0, .016, gold), (.016, .075, lin('#22424a')), (.075, .092, gold)): C[(low >= lo) & (low < hi)] = co
            C[(low > .030) & (low < .060) & (np.sin(q * 90)[:, None] > .1)] = gold; mid = np.abs(u) < .028; C[mid & (np.abs(u) > .006)] = gold * .9; T.add('curtain', V.reshape(-1, 3), OC.grid_faces(nu, nv), 'drawn', '#8c2a1f', 'seat', dust=.05); T.p[-1][0]['col'][:] = C.reshape(-1, 3); s.cur.append((len(T.p) - 1, n_, v.ravel(), u.ravel(), k))
        # the roof
        n, m = 193, 26; a = np.linspace(0, 2 * math.pi, n); q = np.linspace(0, 1, m); A, Q = np.meshgrid(a, q); R0 = lambda A: ((np.abs(np.cos(A)) / .90) ** 3.4 + (np.abs(np.sin(A)) / .66) ** 3.4) ** (-1 / 3.4); rib = np.abs(np.sin(A * 4)) ** .8; h = lambda Q: .70 * (1 - Q ** 2.1) * (1 - .34 * np.sin(np.pi * np.clip(Q * 1.7, 0, 1)) * (1 - Q)); rr = R0(A) * Q * (1 - .030 * rib * Q); P = np.stack([rr * np.cos(A), rr * np.sin(A), H + .035 + h(Q) - .030 * rib * np.sin(np.pi * np.clip(Q, 0, 1))], -1); i = np.arange(n * m).reshape(m, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        T.add('canopy', P.reshape(-1, 3), F, 'shade', '#d8c39a', 'roof', dust=.05); co = T.p[-1][0]['col'].reshape(m, n, 3); co[(np.abs(np.sin(A * 4)) < .10) & (Q > .1)] = red; co[(Q > .80) & (Q < .84)] = gold * .9; co[(Q >= .84) & (Q < .93)] = red; co[Q >= .93] = gold * .9
        e = P[-1]; d = np.linspace(0, 1, 9); sc = np.abs(np.sin(a * 16)); V = e[None] * np.array([1, 1, 1.]) + (np.stack([0 * d, 0 * d, -d], 1)[:, None] * (.105 + .045 * sc)[None, :, None]); V[..., :2] *= (1 + .012 * np.sin(a * 48)[None] * d[:, None])[..., None]; i = np.arange(n * 9).reshape(9, n); T.add('valance', V.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), 'shade', '#7e1f18', 'roof', dust=.04); T.p[-1][0]['col'].reshape(9, n, 3)[7:] = gold
        for j in range(32):
            w = (j + .5) * math.pi / 16; p = V3(R0(w) * math.cos(w) * .985, R0(w) * math.sin(w) * .985, H + .035 - .150); T.add('tassel', *OA.tube([p + [0, 0, .012], p, p - [0, 0, .012], p - [0, 0, .020], p - [0, 0, .062]], [.003, .010, .010, .006, .013], 9), 'hair', '#c4953c', 'roof')
        T.add('finial', *(lambda P: (P[0] + [0, 0, H + .70], P[1]))(OA.turned([(0, .055), (.018, .060), (.03, .030), (.05, .022), (.085, .046), (.12, .030), (.14, .012), (.165, .018), (.185, .010), (.235, .001)], 20)), 'brass', '#b08a3c', 'roof', dust=.04); s.hang()
    def static(s): return s.T.static()
    def hang(s):
        """How far curtains and roof lag behind the seat: a pendulum under the moving roof, worked out for the whole scene."""
        top = np.array([OA.put(M, V3(0, 0, s.TOPZ)) for M in s.M]); acc = np.gradient(np.gradient(top, 1 / FPS, axis=0), 1 / FPS, axis=0); acc[:3] = acc[3]; acc[-3:] = acc[-4]; s.p, s.r = np.zeros((len(top), 2)), np.zeros((len(top), 2)); w = 3.6; p, v = np.zeros(2), np.zeros(2)
        for _ in range(2):      # the first round only brings it into swing
            for k in range(len(top)):
                for i in range(8): h = 1 / FPS / 8; v += h * (-w * w * p - 2 * .22 * w * v - .55 * acc[k, :2] / .9); p = p + v * h
                s.p[k] = np.clip(p, -.20, .20)
        tilt = np.array([(M[0, 2], M[1, 2]) for M in s.M]); j = lambda q: np.maximum(np.arange(len(tilt)) - q, 0); s.tilt = tilt; s.r = (tilt[j(3)] - tilt) * 1.1
    def at(s, k):
        S = s.M[k]; t = k / FPS; rx, ry = s.r[k]; roof = np.eye(4); roof[0, 2], roof[1, 2] = rx, ry; roof[0, 3], roof[1, 3] = -rx * s.TOPZ, -ry * s.TOPZ; out = s.T.at(dict(seat=S, roof=S @ roof)); d = s.p[k] - s.tilt[k]
        for i, n, v, u, q in s.cur:      # a curtain cannot swing inwards through the rail
            V = s.T.p[i][1]; go = float(n[:2] @ d) * 1.35; side = d - n[:2] * (n[:2] @ d); f = np.where(go > 0, go * v, go * .10 * np.sin(np.pi * v)); wv = .012 * v ** .8 * (np.sin(5.3 * u - 3.9 * t + 2 * q + 2 * v) + .6 * np.sin(9.1 * u + 5.7 * t + q)); W = V + n * (f + np.where(V[:, 2] < .46, np.abs(wv), wv))[:, None]; W[:, :2] += side[None] * (.9 * v)[:, None]; out[i] = OA.put(S, W)
        return out


# ------------------------------------------------------------------ stuffs
def shade(M):
    """Thin cloth that lets the light through."""
    m = Mat('shade'); c = m.col('c'); m.set(Base_Color=c, Roughness=.85); tr = m.node('BsdfTranslucent', m.mix(1., c, '#ffe6bb', 'MULTIPLY')); q = m.N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .5; m.L.new(m.b.outputs[0], q.inputs[1]); m.L.new(tr, q.inputs[2]); m.L.new(q.outputs[0], m.o.inputs[0]); M['shade'] = m.m
    m = Mat('drawn'); c, rs = m.col('c'), m.attr('rest'); wv = m.noise(m.v('MULTIPLY', rs, (260., 260., 420.)), 1., 3, .6); m.set(Base_Color=m.v('SCALE', c, m.map(wv, .35, .65, .50, .68)), Roughness=.88, Specular_IOR_Level=.2, Normal=m.bump(wv, .0008, .8)); M['drawn'] = m.m      # heavier cloth, no light through it
def woven(M):
    """Country cloth of the nearest people: thick threads, fine stripes of a lighter yarn, a little irregular."""
    m = Mat('woven'); c, rs = m.col('c'), m.attr('rest'); x = m.node('SeparateXYZ', m.v('ADD', rs, m.v('SCALE', m.noise(rs, 7., 3, out=1), .012))).node.outputs; an = m.f('MULTIPLY', m.f('ARCTAN2', x[1], x[0]), 15.); u = m.f('ABSOLUTE', m.f('SUBTRACT', m.f('FRACT', an), .5)); st = m.f('ADD', m.map(u, .035, .06, 1., 0.), m.f('MULTIPLY', m.map(m.f('ABSOLUTE', m.f('SUBTRACT', u, .15)), .012, .025, 1., 0.), .6)); wa, wb = m.noise(m.v('MULTIPLY', rs, (330., 330., 10.)), 1., 3, .6), m.noise(m.v('MULTIPLY', rs, (22., 22., 390.)), 1., 3, .6); wv = m.f('ADD', m.f('MULTIPLY', wa, .5), m.f('MULTIPLY', wb, .5)); dye = m.noise(rs, 5., 5, .65); base = m.v('SCALE', c, m.f('MULTIPLY', m.map(wv, .38, .62, .80, 1.15), m.map(dye, .3, .7, .82, 1.12))); base = m.mix(m.f('MULTIPLY', st, m.map(m.noise(rs, 9., 4, .7), .38, .62, .05, .34)), base, '#b8a07c'); m.set(Base_Color=base, Roughness=.92, Sheen_Weight=.22, Sheen_Roughness=.4, Normal=m.bump(wv, .0011, 1.)); M['woven'] = m.m
def linen(M):
    """Everyday cotton: finer than the soldiers' cloth, it is seen from near."""
    m = Mat('linen'); c, rs = m.col('c'), m.attr('rest'); h1, h2, h3 = m.noise(m.v('MULTIPLY', rs, (1., 1., .45)), 9., 4, .5, .6), m.noise(rs, 420., 2, .5), m.noise(rs, 5., 5, .65); wa, wb = m.noise(m.v('MULTIPLY', rs, (620., 620., 16.)), 1., 3, .6), m.noise(m.v('MULTIPLY', rs, (40., 40., 760.)), 1., 3, .6); m.set(Base_Color=m.v('SCALE', c, m.f('MULTIPLY', m.map(h1, .3, .7, .84, 1.10), m.map(m.f('ADD', m.f('MULTIPLY', wa, .5), m.f('MULTIPLY', wb, .5)), .36, .64, .89, 1.08))), Roughness=.9, Sheen_Weight=.16, Sheen_Roughness=.4, Normal=m.bump(m.f('ADD', m.f('MULTIPLY', h1, .012), m.f('ADD', m.f('MULTIPLY', h2, .0006), m.f('MULTIPLY', m.f('ADD', wa, wb), .0009))), 1., .9)); M['cloth'] = m.m; woven(M); [(setattr(q.inputs['Roughness'], 'default_value', .40), setattr(q.inputs['Specular IOR Level'], 'default_value', .5)) for q in M['skin'].node_tree.nodes if q.type == 'BSDF_PRINCIPLED']
def wallstuff(name='limewall'):
    """Brick under old limewash. c: colour of the wash or stone; b: 1 where the brick lies bare; at: metres along and up."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); bare = n.attr('b', False); f = n.noise(p, 2.4, 8, .66); g = n.noise(p, 26., 6, .64); run = n.noise(n.v('MULTIPLY', p, (4.5, 4.5, .30)), 1., 5, .64)
    b = n.node('TexBrick', n.v('ADD', n.attr('at'), n.v('SCALE', n.noise(p, 1.4, 3, out=1), .022))); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = .235; q.inputs['Row Height'].default_value = .068; q.inputs['Mortar Size'].default_value = .0075; q.inputs['Mortar Smooth'].default_value = .4; one = n.node('RGBToBW', b); br = n.mix(one, '#74493a', '#9b6c50'); br = n.v('SCALE', br, n.map(g, .3, .7, .70, 1.2)); br = n.mix(q.outputs[1], br, '#a08e72')
    mask = n.map(n.f('ADD', bare, n.f('MULTIPLY', n.f('SUBTRACT', g, .5), .55)), .42, .56, kind='SMOOTHSTEP'); wash = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .28, .72, .74, 1.14), n.map(g, .3, .7, .90, 1.07))); wash = n.mix(n.map(run, .52, .72, 0, .42), wash, '#5d4c3a'); base = n.mix(mask, wash, br)
    h = n.f('ADD', n.f('ADD', n.f('MULTIPLY', f, .012), n.f('MULTIPLY', g, .004)), n.f('MULTIPLY', mask, n.f('SUBTRACT', n.f('MULTIPLY', n.f('SUBTRACT', 1., q.outputs[1]), .009), .022))); return n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.25, Normal=n.bump(h, 1., 1.))
def stone(name='worn', rough=.80, fine=1., damp=False):
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f = n.noise(p, 3., 8, .66); g = n.noise(p, 34., 5, .62); sp = n.noise(p, 170., 2, .5); w = n.attr('water', False); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .28, .72, .72, 1.18), n.map(g, .3, .7, .84, 1.12))); base = n.mix(n.f('MULTIPLY', w, n.map(g, .36, .60, .75, 1.)), base, n.mix(n.map(sp, .4, .6), '#a68a64', '#b99e78')); ro = n.map(f, .3, .7, rough - .16, rough + .10)
    if damp: base = n.v('SCALE', base, n.f('MULTIPLY', n.map(n.noise(p, 78., 4, .7), .34, .66, .52, 1.42), n.map(n.noise(p, 260., 2, .6), .35, .65, .84, 1.12))); wt = n.map(n.f('ADD', n.attr('b', False), n.f('MULTIPLY', n.f('SUBTRACT', g, .5), .5)), .35, .75, kind='SMOOTHSTEP'); base = n.mix(wt, base, n.v('SCALE', base, .42)); ro = n.f('ADD', n.f('MULTIPLY', ro, n.f('SUBTRACT', 1., n.f('MULTIPLY', wt, .75))), .04)      # splashed water, half dried
    return n.set(Base_Color=base, Roughness=ro, Specular_IOR_Level=.4, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', f, .012 * fine), n.f('ADD', n.f('MULTIPLY', g, .0045 * fine), n.f('MULTIPLY', sp, .0012))), 1., .9))
def timber(name, along):
    n = Mat(name); p = n.node('NewGeometry', out=0); k = [26.] * 3; k['xyz'.index(along)] = 1.6; w = n.v('ADD', p, n.v('SCALE', n.noise(p, 1.6, 3, out=1), .05)); g = n.noise(n.v('MULTIPLY', w, tuple(k)), 1., 6, .66); f = n.noise(p, 2.2, 5, .6); c = n.v('SCALE', n.col('c'), n.f('MULTIPLY', n.map(g, .28, .72, .50, 1.30), n.map(f, .3, .7, .78, 1.15))); return n.set(Base_Color=n.mix(n.map(f, .52, .75, 0, .35), c, '#8d7a62'), Roughness=n.map(g, .3, .7, .55, .85), Normal=n.bump(g, .006, 1.))
def cotton(name, a, b, stripes=0., border=None):
    """Awning and hangings: woven, bleached by the sun, light comes through. at: metres across and along."""
    n = Mat(name); r = n.attr('at'); x = n.node('SeparateXYZ', r).node.outputs; w = n.noise(n.v('MULTIPLY', r, (240., 30., 1.)), 1., 2, .5); f = n.noise(r, 2.6, 6, .68); c = a
    if stripes: s_ = n.f('FRACT', n.f('MULTIPLY', x[0], 1 / stripes)); m = n.f('MULTIPLY', n.map(s_, .02, .05), n.map(s_, .47, .50, 1., 0.)); th = n.f('MULTIPLY', n.map(s_, .60, .615), n.map(s_, .645, .66, 1., 0.)); c = n.mix(n.f('MAXIMUM', m, th), a, b)
    c = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .74, 1.12), n.map(w, .3, .7, .9, 1.08))) if not isinstance(c, str) else n.mix(n.map(f, .3, .7), tuple(lin(a) * .72), tuple(lin(a) * 1.12)); c = n.mix(n.map(f, .56, .78, 0, .40), c, '#8f7c60'); tr = n.node('BsdfTranslucent', n.mix(1., c, '#ffe2b0', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.9, Sheen_Weight=.12); q = n.N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .42; n.L.new(n.b.outputs[0], q.inputs[1]); n.L.new(tr, q.inputs[2]); n.L.new(q.outputs[0], n.o.inputs[0]); return n.m


# ------------------------------------------------------------------ the gate
def arch_d(U, V, w=ARCH, k=.62): return np.where(V < SPRING, np.abs(U) - w, np.hypot(np.abs(U) + w * k, V - SPRING) - w * (1 + k))
def bands(d, *q): return sum(PA.band(d, a, w, .008) for a, w in q)


def front(m, ms):
    """The face of the gatehouse: stone foot, limewashed brick, a carved stone frame round the pointed arch, niches, a cornice with battlements."""
    cell = .022; u = np.arange(LEFT, RIGHT + 1e-6, cell); v = np.arange(0, TOP + 1.3, cell); U, V = np.meshgrid(u, v); d = arch_d(U, V); pt = PA.petals(U + .3, 1.18); mer = TOP + 1.15 * (1 - .75 * np.clip(pt * 1.25 - .22, 0, 1) ** 2.2) * np.clip((.90 - pt) / .10, 0, 1); d = np.minimum(d, (mer - V) * .8)
    fr = np.maximum(np.abs(U) - 3.30, V - 6.60); inside = (fr < 0); fram = bands(-fr, (.03, .07), (.34, .05)); a = arch_d(U, V); ring = bands(a, (.05, .06), (.42, .05)); vou = (a > .11) & (a < .42); s_ = np.where(V > SPRING, np.arctan2(V - SPRING, np.abs(U) + ARCH * .62) * ARCH * 1.62, V - SPRING); joint = np.minimum((s_ / .33) % 1, 1 - (s_ / .33) % 1) * .33; own = np.sin(np.floor(s_ / .33) * 12.9 + np.sign(U)) * .5 + .5
    lat = (-fr > .10) & (-fr < .34); t_ = np.where(np.abs(U) > 3.30 - .34, V, U); lz = np.abs(((t_ / .24) % 1) - .5) * 2; w_ = np.where(np.abs(U) > 3.30 - .34, np.abs(np.abs(U) - 3.30 + .22), np.abs(V - 6.60 + .22)) / .12; flower = sm(.16, .05, np.abs(np.hypot((lz - .0) * .12 / .12, w_) - .72)) + sm(.42, .30, np.hypot(lz, w_)); flower = flower * lat; q8 = np.abs(((t_ / .24 + .5) % 1) - .5) * 2; flower += sm(.30, .2, np.hypot(q8, w_)) * lat
    out = .10 * inside + .05 * np.clip(fram + ring, 0, 1) + .035 * np.clip(flower, 0, 1) - .02 * lat + vou * (.055 * (1 - np.exp(-joint / .014)) + .02 * own - .02)
    sq_ = np.maximum(np.abs(np.abs(U) - 2.45), np.abs(V - 5.72)); ro = bands(sq_ - .30, (.0, .05)) + sm(.13, .11, np.abs(np.abs(U) - 2.45) + np.abs(V - 5.72)); out += .04 * np.clip(ro, 0, 1) * inside      # plain sunk panels in the corners over the arch
    foot = V < 1.62 + .0 * U; dj, A = blocks(U + 40, V, .72, .40, 11, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); stone_ = (foot & ~vou) | inside; big = noisy(U, V, 1.6, 3, 4); mid = noisy(U, V, .35, 5, 3); out += foot * (.12 + .035 * sq + .03 * (A[..., 2] - .5)) * (~inside) + .010 * mid + .014 * (inside & ~vou & ~lat) * sq
    nic = np.full(U.shape, 9.)
    for y, z, w, h in ((-4.25, 2.35, .42, 1.30),): nic = np.minimum(nic, PA.cusped(U - y, V - z, w, h, h * .55, 7))
    out += -.22 * sm(.02, -.02, nic) + .05 * bands(nic, (.06, .06)); line = PA.band(V, 1.62, .10) * ~inside + PA.band(V, 9.35, .09) + PA.band(V, 9.62, .06) + PA.band(V, TOP - .1, .10); dent = PA.band(V, 9.44, .18) * (np.abs((U / .22) % 1 - .5) < .27); out += .09 * np.clip(line, 0, 1) + .07 * dent
    lime = LIME * (.92 + .22 * noisy(U, V, 2.6, 12, 4))[..., None] * np.array((1.0, .985, .95)); c = np.where(stone_[..., None], (SANDST * (.80 + .42 * A[..., :1]) * (1 + (A[..., 1:2] - .5) * [.06, .10, .16])) * (.45 + .55 * sq[..., None]), lime); st = SANDST * 1.12 * (1 + .2 * noisy(U, V, .4, 9, 3))[..., None]; carve = np.clip(fram + ring + flower + ro * inside + line + dent, 0, 1)[..., None]; c = c * (1 - carve) + st * carve; c = np.where(vou[..., None], SANDST * (.86 + .34 * own[..., None]) * (.40 + .60 * (1 - np.exp(-joint / .016)))[..., None], c); c = c * (1 - .45 * (lat * (1 - np.clip(flower, 0, 1))))[..., None]
    c = c * (1 - .38 * np.exp(-((V - 9.2) / .5) ** 2) - .25 * np.exp(-((V - 6.5) / .45) ** 2) * ~inside)[..., None] * (1 - .30 * sm(1.0, 0, V))[..., None]; bare = np.where(stone_ | (carve[..., 0] > .3), 0., np.clip(.40 + 1.15 * big + .45 * mid + .42 * sm(3.4, 1.6, V) + .30 * sm(9.0, 9.4, V) + .25 * np.exp(-((U - LEFT) / .5) ** 2) - .06, 0, 1))
    pl = lambda U, V, t: np.stack([t, U, V], -1); o = PA.pierced('gatefront', U, V, d, out, np.clip(c, 0, 1), pl, .9, m); extra(o, lambda P: (np.stack([P[:, 1] + 30, P[:, 2], 0 * P[:, 0]], 1), pick2(P, U, V, bare)))
def pick2(P, U, V, A): i = np.clip(np.round((P[:, 2] - V[0, 0]) / (V[1, 0] - V[0, 0])).astype(int), 0, A.shape[0] - 1); j = np.clip(np.round((P[:, 1] - U[0, 0]) / (U[0, 1] - U[0, 0])).astype(int), 0, A.shape[1] - 1); return A[i, j]
def extra(o, f):
    me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); at, b = f(P.reshape(-1, 3)); me.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', at.astype(np.float32).ravel()); me.attributes.new('b', 'FLOAT', 'POINT').data.foreach_set('value', b.astype(np.float32).ravel())
def plate(name, P, U, V, C, bare, m, flip=False):
    """A curved or flat wall as a net of points."""
    ny, nx = U.shape; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); return flat_mesh(name, P, F[:, ::-1] if flip else F, m, dict(at=np.stack([U, V, 0 * U], -1).reshape(-1, 3), b=bare.ravel()), dict(c=np.clip(C, 0, 1).reshape(-1, 3)))


def body(m, ms):
    """What is behind the face: the passage with its vault, the sides, and the round tower."""
    an = np.linspace(0, math.acos(.62 / 1.62), 60); py = np.r_[np.full(50, ARCH), ARCH * (1.62 * np.cos(an) - .62)[1:]]; pz = np.r_[np.linspace(0, SPRING, 50), SPRING + ARCH * 1.62 * np.sin(an)[1:]]; py, pz = np.r_[py, -py[-2::-1]], np.r_[pz, pz[-2::-1]]; l = np.r_[0, np.cumsum(np.hypot(np.diff(py), np.diff(pz)))]; q = np.arange(0, l[-1] + .01, .028); py, pz = np.interp(q, l, py), np.interp(q, l, pz); ny, nz = -np.gradient(pz, q), np.gradient(py, q); e = np.hypot(ny, nz); ny, nz = ny / e, nz / e; x = np.arange(-DEEP_, -.84, .03); X, Q = np.meshgrid(x, q); dj, A = blocks(X + 20, Q + 9, .62, .30, 21, .012, .25); sq = 1 - np.exp(-np.maximum(dj, 0) / .016); k = .022 * sq + .016 * (A[..., 2] - .5) + .008 * noisy(X, Q, .4, 3, 3); c = SANDST * .8 * (.7 + .5 * A[..., :1]) * (.35 + .65 * sq[..., None]); plate('vault', np.stack([X, py[:, None] + ny[:, None] * k, pz[:, None] + nz[:, None] * k], -1), X, Q, c, 0 * X, m, True); top = SPRING + ARCH * math.sqrt(1.62 ** 2 - .62 ** 2)
    B = lambda x0, x1, y0, y1, z0, z1, c: (x0, x1, y0, y1, z0, z1, c); PA.boxes('mass', [B(-DEEP_, -.05, LEFT, -ARCH - .02, 0, TOP - .4, LIME * .8), B(-DEEP_, -.05, ARCH + .02, RIGHT, 0, TOP - .4, LIME * .8), B(-DEEP_, -.05, LEFT, RIGHT, top + .05, TOP - .4, LIME * .8), B(-16., -2.4, 5.3, 12.5, 0, 11.5, LIME * .7), B(-DEEP_ - .5, -DEEP_, -3., 3., 0, 8., SANDST * .5), B(BEAM[0], 34., 8.3, 12., 0, 13., LIME * .7), B(2., BEAM[0] + .1, 8.3, 12., BEAM[1], 13., LIME * .7)], ms)
    u, v = np.arange(-DEEP_, .13, .03), np.arange(0, TOP, .03); U, V = np.meshgrid(u, v); big = noisy(U, V, 1.5, 33, 4); foot = V < 1.62; dj, A = blocks(U + 9, V, .72, .40, 12, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); c = np.where(foot[..., None], SANDST * (.8 + .4 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * (.92 + .2 * noisy(U, V, 2.2, 8, 3))[..., None]); plate('leftside', np.stack([U, LEFT - .02 - foot * (.10 + .03 * sq), V], -1), U, V, c, np.where(foot, 0, np.clip(.45 + 1.1 * big + .3 * sm(3.2, 1.6, V), 0, 1)), m)
    # the leaves of the door stand open against the walls of the passage
    W_ = lin('#4a3220'); L = []; I = []
    for sy in (1, -1):
        L += [B(-3.05, -.95, *sorted((sy * (ARCH - .02), sy * (ARCH - .12))), .08, 4.0, W_)] + [B(-3.0 + .30 * k, -2.93 + .30 * k + .05, *sorted((sy * (ARCH - .10), sy * (ARCH - .155))), .08, 4.0, W_ * .8) for k in range(7)]; I += [B(-3.05, -.95, *sorted((sy * (ARCH - .14), sy * (ARCH - .175))), z, z + .11, lin('#2c2520')) for z in (.5, 1.5, 2.5, 3.5)]
    PA.boxes('leaves', L, timber('leafwood', 'z')); PA.boxes('irons', I, plain('gateiron', '#2a2420', .5))
    # the tower
    cx, cy, r0 = TOWER; H_ = 14.5; a = np.arange(R(-215), R(95), .032 / r0); v = np.arange(0, H_, .036); A_, V = np.meshgrid(a, v); U = A_ * r0; foot = V < 1.9; dj, A = blocks(U + 60, V, .74, .42, 15, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); big, mid = noisy(U, V, 1.7, 41, 4), noisy(U, V, .35, 42, 3); line = np.clip(PA.band(V, 1.9, .11) + PA.band(V, 6.1, .10) + PA.band(V, 6.42, .06), 0, 1); dent = PA.band(V, 6.2, .22) * (np.abs((U / .26) % 1 - .5) < .27); r = r0 * (1 - .006 * V) + foot * (.12 + .035 * sq + .03 * (A[..., 2] - .5)) + .09 * line + .06 * dent + .012 * mid
    c = np.where(foot[..., None], SANDST * (.8 + .42 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * (.90 + .22 * noisy(U, V, 2.4, 43, 4))[..., None]); k = np.clip(line + dent, 0, 1)[..., None]; c = c * (1 - k) + SANDST * 1.1 * k; c *= (1 - .30 * sm(1., 0, V) - .32 * np.exp(-((V - 5.9) / .4) ** 2))[..., None]; bare = np.where(foot | (k[..., 0] > .3), 0, np.clip(.36 + 1.15 * big + .45 * mid + .42 * sm(3.6, 1.9, V), 0, 1)); plate('tower', np.stack([cx + r * np.cos(A_), cy + r * np.sin(A_), V], -1), U, V, c, bare, m)


def gallery():
    """A hanging gallery of carved timber over the arch and a closed balcony beside it."""
    P_, Q_, D_ = timber('post', 'z'), timber('beam', 'y'), timber('joist', 'x'); c = lin('#6b4629'); g = np.random.RandomState(3); z = GALLERY; y0, y1, o = -3.75, 3.35, 1.45; po, be, jo = [], [], []
    for y in np.linspace(y0 + .1, y1 - .1, 9): jo.append((-.05, o + .22, y - .07, y + .07, z - .20, z - .02, c * g.uniform(.8, 1.15))); [jo.append((-.05, a, y - .06, y + .06, z - .20 - b, z - .20 - b + .15, c * g.uniform(.75, 1.))) for a, b in ((.95, .15), (.62, .30), (.36, .45))]
    be += [(o + .02, o + .14, y0 - .05, y1 + .05, z - .30, z - .20, c), (.0, o + .10, y0, y1, z - .02, z + .05, c * 1.1), (o - .02, o + .10, y0, y1, z + .93, z + 1.02, c * 1.1), (o, o + .08, y0, y1, z + .10, z + .18, c), (o - .06, o + .10, y0 - .05, y1 + .05, z + 2.35, z + 2.52, c)]; Y = np.linspace(y0, y1, 8)
    for y in Y: po.append((o - .02, o + .11, y - .065, y + .065, z, z + 2.4, c * g.uniform(.9, 1.1))); po.append((o - .05, o + .14, y - .095, y + .095, z + 1.02, z + 1.14, c)); po.append((o - .05, o + .14, y - .095, y + .095, z + 2.05, z + 2.14, c)); [be.append((o + .0, o + .08, y - e, y + e, z + 2.14 + k * .075, z + 2.22 + k * .075, c * .95)) for k, e in enumerate((.17, .27, .37))]
    n = 58; [po.append((o + .02, o + .06, y - .017, y + .017, z + .18, z + .93, c * g.uniform(.8, 1.2))) for y in np.linspace(y0 + .06, y1 - .06, n)]; [be.append((o + .025, o + .055, y0, y1, zz, zz + .03, c)) for zz in (z + .42, z + .68)]
    PA.boxes('posts', po, P_); PA.boxes('beams', be, Q_); PA.boxes('joists', jo, D_)
    # roof of small tiles
    a = np.arange(y0 - .35, y1 + .35, .028); b = np.linspace(0, 1, 60); A, B = np.meshgrid(a, b); tl = (B * 9) % 1; row = np.floor(B * 9); prof = np.abs(np.sin((A / .17 + .5 * (row % 2) * 0) * math.pi)); X = -.05 + B * 2.15; Z = z + 3.25 - .80 * B - .10 * np.sin(B * math.pi) + .045 * prof + .035 * tl; own = np.sin(np.floor(A / .17) * 12.9 + row * 78.2) * 43758.5; own = own - np.floor(own); i = np.arange(A.size).reshape(A.shape); C = lin('#94583c') * (.62 + .62 * own[..., None]) * (.55 + .45 * prof[..., None] ** .5); flat_mesh('tiles', np.stack([X, A, Z], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, ::-1], stone('tile', .85), dict(water=0 * A.ravel()), dict(c=np.clip(C, 0, 1).reshape(-1, 3))); PA.boxes('dark', [(-.01, .03, y0 + .2, y1 - .2, z + .05, z + 2.5, lin('#2a1d14'))], P_)
    # closed balcony on the left
    y, z, w, o = -4.35, 4.35, 1.45, .85; L = [(-.02, o + .08, y - w / 2 - .06, y + w / 2 + .06, z - .10, z, c), (0, o, y - w / 2, y + w / 2, z, z + .85, c * .85), (0, o + .02, y - w / 2, y + w / 2, z + 2.0, z + 2.12, c), (0, o - .12, y - w / 2 + .05, y + w / 2 - .05, z + .8, z + 2.0, lin('#17100b'))]; [L.append((0, e, y + s * .48 - .08, y + s * .48 + .08, z - .10 - .16 * k - .14, z - .10 - .16 * k, c * .9)) for k, e in enumerate((.75, .52, .30)) for s in (1, -1)]; PA.boxes('balcony', L, Q_); po = [(o - .07, o + .04, y + e - .05, y + e + .05, z, z + 2.05, c) for e in np.linspace(-w / 2 + .05, w / 2 - .05, 4)]
    for k in range(3): m_ = y + (k - 1) * .485; po += [(o + .0, o + .03, m_ - .19, m_ + .19, z + .12, z + .70, c * 1.15)] + [(o - .04, o + .0, m_ + e - .012, m_ + e + .012, z + .86, z + 1.95, c) for e in np.linspace(-.18, .18, 5)]
    PA.boxes('balconyposts', po, P_); q = lin('#94583c'); PA.eave('balconyeave', -.02, y - w / 2 - .25, y + w / 2 + .25, z + 2.18, o + .45, .38, stone('eavestone', .85), face=1.)


def street(ms):
    """Stone slabs, worn round, with the dust of the road lying between and over them."""
    x = [13.2]
    while x[-1] > -14: x.append(x[-1] - (.012 + .0030 * abs(12.4 - x[-1])))
    x = np.array(x[::-1]); y = np.arange(-12., 6.6, .026); X, Y = np.meshgrid(x, y); d, A = blocks(Y + 50, X + 40 + .05 * np.sin(Y * .9), .66, .44, 5, .010); top = 1 - np.exp(-np.maximum(d - .004, 0) / .013); big, mid = noisy(X, Y, 2.6, 5, 4), noisy(X, Y, .30, 6, 3); tilt = (A[..., 0] - .5) * .035 * np.sin((Y + X) * 4.) ; z = -.046 + .034 * top + .024 * (A[..., 2] - .5) + .010 * mid + .026 * big + tilt * .5; sand = -.024 + .030 * noisy(X, Y, 1.7, 9, 4) + .030 * sm(-5.4, -6.4, Y) + .02 * sm(3.0, 4.6, Y) - .012 * np.exp(-(Y / 1.4) ** 2); w = sm(-.006, .008, sand - z); zz = np.maximum(z, sand + .004 * noisy(X, Y, .12, 13, 2)); c = np.array([lin(q) for q in ('#8f7a60', '#9c8668', '#82705a', '#a48e70')])[(A[..., 0] * 3.999).astype(int)] * (.82 + .34 * A[..., 1:2]) * (1 + .4 * mid[..., None]); c = c * top[..., None] + lin('#5a4630') * .8 * (1 - top[..., None]); damp = sm(.06, .24, noisy(X, Y, 1.9, 21, 4) + .10 * mid - .04 * top) * sm(-6.5, -4.5, Y); sheet('street', np.stack([X, Y, zz], -1), np.clip(c, 0, 1), stone('paving', .74, 1., True), water=w); extra(__import__('bpy').data.objects['street'], lambda P: (P * 0, damp.ravel()))
    n = Mat('soil'); p = n.node('NewGeometry', out=0); f = n.noise(p, .8, 7, .65); n.set(Base_Color=n.mix(f, '#8f7755', '#a98f6a'), Roughness=1.); flat_mesh('soil', [(-900, -900, -.10), (900, -900, -.10), (900, 900, -.10), (-900, 900, -.10)], [(0, 1, 2, 3)], n.m)
    g = np.random.RandomState(6); V, F, C, k = [], [], [], 0      # straw, chaff and small stones, more of it where nobody treads
    for _ in range(3200): a, b = g.uniform(0, 9.5), g.uniform(-7, 4.5) ; l, h = g.uniform(.03, .13), g.uniform(0, 3.14); d_ = V3(math.cos(h), math.sin(h), g.uniform(-.05, .08)) * l / 2; e = V3(-math.sin(h), math.cos(h), 0) * .0022; p = V3(a, b, .012 + .006 * g.rand()); V += [p - d_ - e, p - d_ + e, p + d_ + e, p + d_ - e]; F.append((k, k + 1, k + 2, k + 3)); C += [lin('#c2a468') * g.uniform(.6, 1.1)] * 4; k += 4
    n = Mat('straw'); n.set(Base_Color=n.col('c'), Roughness=.8); flat_mesh('straw', V, F, n.m, cols=dict(c=np.array(C)), smooth=False)


def townwall(m, ms):
    """The wall of the town, running off to the left behind the shops."""
    x0 = -2.2; u = np.r_[np.arange(LEFT - 26., LEFT - 8, .06), np.arange(LEFT - 8., LEFT + .3, .03)]; v = np.arange(0, 5.3, .03); U, V = np.meshgrid(u, v); foot = V < 1.3; dj, A = blocks(U + 90, V, .76, .42, 17, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .02); big, mid = noisy(U, V, 1.8, 51, 4), noisy(U, V, .35, 52, 3); pt = PA.petals(U, 1.15); ht = 4.0 + .95 * (1 - .75 * np.clip(pt * 1.25 - .2, 0, 1) ** 2.2) * np.clip((.90 - pt) / .10, 0, 1); line = np.clip(PA.band(V, 3.75, .10) + PA.band(V, 1.3, .09), 0, 1); c = np.where(foot[..., None], SANDST * (.8 + .42 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * .96 * (.90 + .24 * noisy(U, V, 2.6, 53, 4))[..., None]) * (1 - .35 * np.exp(-((V - 3.6) / .35) ** 2) - .3 * sm(.9, 0, V))[..., None]; c = c * (1 - line[..., None]) + SANDST * line[..., None]; bare = np.where(foot | (line > .3), 0, np.clip(.42 + 1.15 * big + .4 * mid + .4 * sm(2.8, 1.3, V), 0, 1)); d = (ht - V) * .8; out = foot * (.10 + .035 * sq) + .08 * line + .012 * mid; o = PA.pierced('townwall', U, V, d, out, np.clip(c, 0, 1), lambda U, V, t: np.stack([x0 + t, U, V], -1), .8, m, True); extra(o, lambda P: (np.stack([P[:, 1] + 90, P[:, 2], 0 * P[:, 0]], 1), pick3(P, u, V, bare)))
def pick3(P, u, V, A): i = np.clip(np.round(P[:, 2] / .03).astype(int), 0, A.shape[0] - 1); j = np.clip(np.searchsorted(u, P[:, 1]), 0, len(u) - 1); return A[i, j]


# ------------------------------------------------------------------ shops, cloth in the wind
class Sail:
    """A cloth held at some of its edges that breathes in the wind. f(u, v) gives its place at rest, k how freely each point moves."""
    def __init__(s, name, f, free, m, size, nu=60, nv=30, seed=0, amp=.05, way=(0, 0, 1), speed=5.):
        U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); s.P = f(U, V).reshape(-1, 3); s.k = np.broadcast_to(free(U, V), U.shape).ravel(); s.u, s.v = U.ravel() * size[0], V.ravel() * size[1]; g = np.random.RandomState(seed); s.w = [(g.uniform(1.5, 5.5), g.uniform(-2.5, 2.5), g.uniform(.7, 1.6) * speed, g.uniform(0, 6.28), 1 / (1 + i * .5)) for i in range(6)]; s.amp, s.way = amp, np.array(way, float); s.o = Mover(flat_mesh(name, s.P, OC.grid_faces(nu, nv), m, dict(at=np.stack([s.u, s.v, 0 * s.u], 1))))
    def at(s, t): e = sum(a * np.sin(kx * s.u + ky * s.v - w * t + p) for kx, ky, w, p, a in s.w); g = .7 + .3 * math.sin(1.3 * t + s.w[0][3]); return s.P + (e * s.k * s.amp * g)[:, None] * s.way
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


def lay(T, M, name):
    """Things that lie still, one mesh for each stuff."""
    for p in T.p: p[0]['rest'] = p[0]['rest'].astype(np.float32)
    for mat in sorted({p[0]['mat'] for p in T.p}):
        off, V, F, C = 0, [], [], []
        for q, v, _ in T.p:
            if q['mat'] == mat: V.append(v); F.append(np.asarray(q['F']) + off); C.append(q['col']); off += len(v)
        V = np.concatenate(V); flat_mesh(name, V, np.concatenate(F), M[mat], dict(rest=V), dict(c=np.concatenate(C)))
def edges(M):
    """What stands at the rim of the picture instead of people: brass pots and flower baskets, sacks, a loaded cart by the wall."""
    T = OA.Things(); w = 'x'; g = np.random.RandomState(8); mari = ('#a94400', '#b26200', '#943000')
    pot = fine([(0, .06), (0, .10), (.04, .145), (.12, .172), (.19, .158), (.245, .10), (.275, .070), (.315, .074), (.335, .098), (.340, .094), (.318, .066), (.29, .055)])
    def brass(x, y, k, z=0, col='#a5702e'): P, F = lathe([(h * k, r * k) for h, r in pot], 60); T.add('pot', P + [x, y, z], F, 'brass', col, w, dust=.12)
    def sack(x, y, z, a, k=1., col='#a8916a'): V, F = OA.solid(lambda P: ((abs(P[0]) / (.40 + .35 * P[1] ** 2)) ** 4 + (abs(P[1]) / (.21 + .30 * P[0] ** 2)) ** 3 + (abs(P[2]) / (.17 - .55 * P[0] ** 2)) ** 2.2) ** (1 / 3) * .15 - .15 + .007 * np.sin(24 * P[0] + 9 * P[2] + a) * np.sin(17 * P[1] + 5 * P[0]) + .004 * np.sin(41 * P[0] + 30 * P[1]), (-.50, -.34, -.24), (.50, .34, .24), .016); T.add('sack', V * k @ rot('z', a)[:3, :3].T + [x, y, z + .165 * k], F, 'cloth', col, w, dust=.25)
    for x, y, k in ((2.15, 2.95, 1.5), (2.62, 2.72, 1.05), (2.55, 3.22, 1.25)): brass(x, y, k)
    brass(2.15, 2.95, .85, .50, '#9a5f34')
    for i, (x, y, r_, h) in enumerate(((3.15, 3.0, .30, .22), (3.05, 3.62, .33, .24), (3.72, -2.38, .30, .22), (3.12, -2.86, .33, .24), (4.42, -2.42, .27, .20), (.95, -3.55, .36, .28), (1.05, -4.35, .33, .26))): basket(T, w, r_, h, mari, .15, 40 + i, .042, x, y, 0)
    brass(2.62, -3.30, 1.5); brass(2.95, -3.62, 1.05); brass(.72, -2.92, 1.7)
    # the cart: two high wheels of twelve spokes, planks, stakes, sacks; its pole rests on the ground
    cx, cy, R_ = 1.45, 4.05, .62; wd = '#6b4a2c'; at = lambda P: np.asarray(P, float) + [cx, cy, 0]; an = np.linspace(0, 2 * math.pi, 49)
    for sx in (1, -1):
        x = sx * .62; T.add('rim', *OA.tube(at(np.stack([0 * an + x, R_ * np.cos(an), R_ + R_ * .94 * np.sin(an)], 1)), [.045] * 49, 8), 'wood', wd, w, dust=.3); T.add('tyre', *OA.tube(at(np.stack([0 * an + x, (R_ + .035) * np.cos(an), R_ + (R_ + .035) * .94 * np.sin(an)], 1)), [.020] * 49, 6), 'iron', '#4d4842', w, dust=.3); T.add('hub', *OA.tube(at([(x + q, 0, R_) for q in (-.13, -.11, 0, .11, .13)]), [.05, .085, .10, .085, .05], 16), 'wood', '#5a3d24', w, dust=.2)
        for k in range(12): b = 2 * math.pi * (k + .35) / 12; T.add('spoke', *OA.tube(at([(x, .07 * math.cos(b), R_ + .07 * math.sin(b)), (x, R_ * .97 * math.cos(b), R_ + R_ * .91 * math.sin(b))]), [.026, .019], 8), 'wood', wd, w, dust=.25)
    T.add('axle', *OA.tube(at([(-.72, 0, R_), (.72, 0, R_)]), [.035, .035], 8), 'wood', wd, w); tl = lambda x, y, z: at((x, y, R_ + .12 + z + .13 * y))
    for k in range(6): x = -.45 + .18 * k; V, F = OA.solid(lambda P: ((abs(P[0]) / .085) ** 8 + (abs(P[1]) / 1.0) ** 8 + (abs(P[2]) / .022) ** 8) ** (1 / 8) * .022 - .022, (-.10, -1.04, -.04), (.10, 1.04, .04), .012); T.add('plank', np.array([tl(x + p[0], p[1], p[2]) for p in V]), F, 'wood', ('#7a5836', '#6b4a2c', '#83603c')[k % 3], w, k, dust=.3)
    for sx in (1, -1):
        for y in (-.9, -.3, .3, .9): T.add('stake', *OA.tube([tl(sx * .52, y, 0), tl(sx * .58, y, .42)], [.020, .017], 8), 'wood', wd, w)
        T.add('side', *OA.tube([tl(sx * .57, -1., .36), tl(sx * .57, 1., .36)], [.017, .017], 8), 'wood', wd, w); T.add('pole', *OA.tube([tl(sx * .35, -.8, -.05), at((sx * .05, -2.0 + 3.9, .06))], [.035, .03], 8), 'wood', wd, w)
    for x, y, z, a in ((-.2, -.5, .03, 5), (.25, -.45, .03, 175), (-.2, .2, .03, 8), (.25, .25, .03, 178), (.02, -.12, .30, 92)): p = tl(x, y, z); sack(p[0], p[1], p[2], a, .95, ('#6e5638', '#5f4a30', '#7a6142')[int(a) % 3])
    lay(T, M, 'edge')
def shops(M, ms):
    """Against the wall on the left: poles, striped awnings, boards with grain, spice, pots and bolts of cloth. In front of the eye the corner of another one."""
    import bpy
    P_, Q_ = timber('shoppole', 'z'), timber('shopboard', 'y'); c = lin('#7a5a3c'); S_ = []; g = np.random.RandomState(4)
    for i, (y0, y1, x1, z0, z1, (a, b), st) in enumerate(((-9.3, -6.75, 3.0, 3.05, 2.45, ('#c8b78f', '#8c2f22'), .42), (-13.2, -9.7, 3.3, 3.2, 2.35, ('#b99a5c', '#39536a'), .5))):
        x0 = -2.05; f = lambda U, V, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1: np.stack([x0 + (x1 - x0) * V, y0 + (y1 - y0) * U, z0 + (z1 - z0) * V - .30 * np.sin(math.pi * V) * (1 + .25 * np.sin(5 * U)) - .10 * np.sin(math.pi * U) * V], -1); S_.append(Sail('awning', f, lambda U, V: np.sin(math.pi * V) * (.3 + .7 * np.sin(math.pi * U)) + .5 * V * np.sin(math.pi * U), cotton('awning%d' % i, a, b, st), (y1 - y0, x1 - x0), 70, 60, i, .035)); fr = lambda U, V, x1=x1, y0=y0, y1=y1, z1=z1: np.stack([x1 + 0 * U, y0 + (y1 - y0) * U, z1 - .10 * np.sin(math.pi * U) - V * (.24 + .05 * np.abs(np.sin(U * 9 * math.pi)))], -1); S_.append(Sail('valance', fr, lambda U, V: V * 1.6, cotton('valance%d' % i, b, a), (y1 - y0, .3), 90, 8, i + 9, .035, (1, 0, .1)))
        PA.boxes('poles', [(x - .035, x + .035, y - .035, y + .035, 0, z, c * g.uniform(.8, 1.1)) for x, z in ((x1, z1 + .02),) for y in (y0, y1)] + [(1.2 - .035, 1.2 + .035, y - .03, y + .03, 0, .55, c) for y in np.linspace(y0 + .2, y1 - .2, 4)] + [(2.75, 2.82, y - .03, y + .03, 0, .5, c) for y in np.linspace(y0 + .2, y1 - .2, 4)], P_); PA.boxes('board', [(1.1 + .30 * k, 1.38 + .30 * k, y0 + .1, y1 - .1, .36, .41, c * g.uniform(.85, 1.15)) for k in range(6)], Q_)
    PA.boxes('nearboard', [(9.75 + NX, 10.95 + NX, -5.52 + NY + .23 * k, -5.31 + NY + .23 * k, .46, .515, c * g.uniform(.85, 1.15)) for k in range(5)], timber('nearwood', 'x')); PA.boxes('nearlegs', [(x + NX - .04, x + NX + .04, y + NY - .04, y + NY + .04, 0, .46, c) for x in (9.85, 10.85) for y in (-5.4, -4.5)] + [(9.78 + NX, 9.85 + NX, -5.52 + NY, -5.45 + NY, 0, 2.9, c)], P_)
    T = OA.Things(); w = 'x'; col = ('#c98a1e', '#8f2a16', '#b7a06a', '#6a7a34', '#d2c39c', '#5a3420')
    for i, (x, y, r) in enumerate(((2.55, -7.15, .25), (2.55, -7.72, .24), (2.52, -8.3, .26), (2.5, -8.9, .23), (2.0, -7.4, .22), (2.0, -8.0, .24), (1.95, -8.6, .22), (2.6, -10.1, .26), (2.6, -10.7, .25), (2.6, -11.4, .27))): basket(T, w, r, .15, col[i % 6], .16, i, x=x, y=y, z=.41)
    prof = np.array([(0, .06), (0, .10), (.05, .15), (.13, .18), (.21, .16), (.27, .10), (.30, .075), (.34, .080), (.36, .105), (.365, .10), (.34, .07)])
    for i, (x, y, z, k) in enumerate(((3.35, -6.6, 0, 1.5), (3.75, -7.1, 0, 1.25), (3.4, -7.45, 0, 1.0), (3.3, -6.6, .54, .9), (3.55, -9.4, 0, 1.6), (4.0, -9.75, 0, 1.2), (4.1, -9.2, 0, .9))): V, F = lathe([tuple(q) for q in prof * k], 30); T.add('jar', V + [x, y, z], F, 'leather', ('#94502f', '#a4603a', '#7c4128')[i % 3], w, i, dust=.18)
    for i in range(16): V, F = OA.solid(lambda P: ((abs(P[1]) / .36) ** 6 + ((P[0] ** 2 + P[2] ** 2) / .062 ** 2) ** 3) ** (1 / 6) * .062 - .062, (-.09, -.42, -.09), (.09, .42, .09), .016); T.add('bolt', V + [-1.4 + .14 * (i % 8), -10.3 - .75 * (i // 8), .47], F, 'cloth', ('#8a2a1c', '#2f4a5c', '#b9852f', '#6a7a4a', '#c9b78e', '#7a2a4a', '#3a3a52', '#a8542a')[i % 8], w, i, dust=.05)
    # the near corner: baskets close to the eye, out of focus
    for i, (x, y, z, r, cl, fr) in enumerate(((10.55, -4.62, .52, .27, ('#c8741c', '#d08a26', '#b9651a'), .045), (10.7, -5.2, .52, .25, '#8f2a16', 0), (10.1, -5.15, .52, .26, '#c98a1e', 0), (10.02, -4.60, .52, .20, ('#7d8c3a', '#8f9a44'), .035))): basket(T, w, r, .20, cl, .14, 20 + i, fr, x + NX, y + NY, z)
    lay(T, M, 'goods')
    # cloth over the rail of the gallery, a line of small pennants across the street
    for i, (y, w_, l, a, b, st) in enumerate(((-2.9, .85, 1.35, '#8e2a1e', '#c9a24a', .85), (-.35, .95, 1.5, '#c9b78e', '#39536a', .19), (2.15, .8, 1.25, '#b9852f', '#7a2230', .27))): f = lambda U, V, y=y, w_=w_, l=l: np.stack([1.45 + .13 + .02 * np.sin(V * 3) + .025 * np.sin(U * 14) * V, y + w_ * (U - .5) * (1 - .06 * V), GALLERY + 1.03 - l * V], -1); S_.append(Sail('hanging', f, lambda U, V: V ** 1.3, cotton('hanging%d' % i, a, b, st), (w_, l), 40, 40, 30 + i, .045, (1, .15, 0), 4.))
    f = lambda U, V: np.stack([3.65 + 1.9 * U, -4.45 + 1.75 * V, 2.62 - .34 * V - .16 * np.sin(math.pi * U) * V - .10 * np.sin(math.pi * V)], -1); S_.append(Sail('nearawning', f, lambda U, V: np.sin(math.pi * V) * .5 + .5 * V * np.sin(math.pi * U), cotton('nearawning', '#c8b78f', '#39536a', .45), (1.9, 1.75), 50, 50, 50, .03)); PA.boxes('nearpole', [(3.67, 3.73, -2.75, -2.69, 0, 2.32, c)], P_)
    S_.append(Garland()); return S_


class Petals:
    """Marigold petals that sail down from the gallery and lie on the stones where they land."""
    def __init__(s, n=330, lying=700):
        g = np.random.RandomState(21); s.g = g; N_ = n + lying; s.n = n; s.x, s.y = np.r_[g.normal(2.9, 1.5, n), g.normal(3., 2.1, lying)], np.r_[g.uniform(-3.4, 3.2, n), g.normal(0, 1.9, lying)]; s.v = g.uniform(.55, .90, n); s.z = g.uniform(6.2, 6.7, n); s.t = g.uniform(-9.5, 6., n); s.t[:120] = g.normal(STEP + .4, 1.0, 120) - 3.0; s.a, s.f, s.p = g.uniform(.06, .24, n), g.uniform(1.6, 3.2, n), g.uniform(0, 6.28, (n, 3)); s.w = g.uniform(3., 8., n) * g.choice((-1, 1), n); s.ax = g.normal(size=(n, 3)) * [1, 1, .35]; s.ax /= np.linalg.norm(s.ax, axis=1, keepdims=True); s.turn = g.uniform(0, 6.28, N_); s.tip = g.normal(size=(N_, 2)) * .22; k = g.uniform(.75, 1.25, N_)[:, None, None]
        u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 3), indexing='ij'); q = np.stack([u * .025, v * .0145 * np.sqrt(np.clip(1.08 - u ** 2, .02, 1)) * (1 + .25 * u), .005 * u ** 2 + .003 * v ** 2], -1).reshape(-1, 3); s.q = q[None] * k; F = np.asarray(OC.grid_faces(5, 3)); C = np.repeat(np.array([lin(c) for c in ('#c9730e', '#c9901a', '#b5480f', '#a02c44')])[g.choice(4, N_, p=[.42, .33, .19, .06])] * g.uniform(.8, 1.1, N_)[:, None], 15, 0); m = Mat('petals'); c = m.col('c'); m.set(Base_Color=c, Roughness=.7); s.o = Mover(flat_mesh('petals', s.at(0.), (F[None] + 15 * np.arange(N_)[:, None, None]).reshape(-1, 4), m.m, cols=dict(c=np.clip(C, 0, 1))))
    def at(s, t):
        n = s.n; a = np.maximum(t - s.t, 0); full = s.z / s.v; b = np.minimum(a, full); z = np.maximum(s.z - s.v * b - .05 * np.sin(2 * s.f * b + s.p[:, 1]) * np.minimum(1, full - b), 0); x = s.x[:n] + .16 * b + s.a * np.sin(s.f * b + s.p[:, 0]); y = s.y[:n] - .13 * b + s.a * np.cos(s.f * .83 * b + s.p[:, 1]); air = np.clip((full - b) / .25, 0, 1); an = s.w * (b - full) * air; c, d = np.cos(an)[:, None, None], np.sin(an)[:, None, None]; e = s.ax[:, None]
        ca, sa = np.cos(s.turn)[:, None], np.sin(s.turn)[:, None]; Q = s.q; Q = np.stack([Q[..., 0] * ca - Q[..., 1] * sa, Q[..., 0] * sa + Q[..., 1] * ca, Q[..., 2] + Q[..., 0] * s.tip[:, :1] + Q[..., 1] * s.tip[:, 1:]], -1); f = Q[:n]; f = f * c + np.cross(np.broadcast_to(e, f.shape), f) * d + e * (f * e).sum(-1, keepdims=True) * (1 - c); Q = np.concatenate([f, Q[n:]]); P = np.stack([np.r_[x, s.x[n:]], np.r_[y, s.y[n:]], np.r_[z, 0 * s.x[n:]] + .012], -1)[:, None]; Q = Q + P; Q[:n][t < s.t] += [0, 0, 4.]; return Q.reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


class Garland:
    """Marigolds and mango leaves on strings under the gallery and round the mouth of the gate."""
    def __init__(s):
        import bpy
        g = np.random.RandomState(3); V, F, C, D, k = [], [], [], [], 0; y = np.linspace(-3.55, 3.25, 8); n = Mat('flowers'); c = n.col('c'); n.set(Base_Color=c, Roughness=.85, Sheen_Weight=.2); L = []
        for a, b in zip(y, y[1:]): L += [(V3(1.60, a, 6.52), V3(1.60, b, 6.52), .62)]
        for a in y: L += [(V3(1.61, a, 6.50), V3(1.61, a + .02, 5.72 + .12 * g.rand()), 0.)]
        u0, f0 = ball((0, 0, 0), 1., 12); bump_ = 1 + .16 * np.sin(u0[:, 0] * 9) * np.sin(u0[:, 1] * 9 + 1) * np.sin(u0[:, 2] * 9 + 2)
        for a, b, sag in L:
            q = np.linspace(0, 1, 60); P = a + (b - a) * q[:, None] - V3(0, 0, 4 * sag) * (q * (1 - q))[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(l[-1] / .058)
            for i in range(m + 1):
                p = np.array([np.interp(i / m * l[-1], l, P[:, j]) for j in range(3)]); deep = (a[2] - p[2])
                if sag and i % 4 == 2:      # a leaf hangs between the flowers
                    w = V3(g.normal() * .3, 1, 0); w /= np.linalg.norm(w); h = g.uniform(.13, .18); v = np.array([p, p - [0, 0, h * .45] + w * .022, p - [.012, 0, h], p - [0, 0, h * .45] - w * .022]); V.append(v); F.append([(k, k + 1, k + 2, k + 3)]); C.append(np.repeat((lin('#4d6a2a') * g.uniform(.7, 1.2))[None], 4, 0)); D.append(np.full(4, deep + .1) + [0, .08, .16, .08]); k += 4; continue
                r_ = g.uniform(.030, .038); v = u0 * bump_[:, None] * r_ * [1, 1, .85] + p; V.append(v); fq = np.asarray(f0); F.append(fq + k if fq.shape[1] == 4 else np.c_[fq, fq[:, 2]] + k); C.append(np.repeat((lin(('#e08a14', '#d8a01e', '#cf5f14')[g.choice(3, p=[.5, .35, .15])]) * g.uniform(.85, 1.1))[None], len(v), 0) * (.7 + .5 * (bump_[:, None] - .84) / .32)); D.append(np.full(len(v), deep)); k += len(v)
        s.V, s.D = np.concatenate(V), np.concatenate(D); s.o = Mover(flat_mesh('garland', s.V, np.concatenate(F), n.m, cols=dict(c=np.clip(np.concatenate(C), 0, 1))))
    def at(s, t): e = .5 + .5 * math.sin(.9 * t); return s.V + np.stack([s.D * (.05 * np.sin(2.3 * t + s.V[:, 1] * 1.3) + .03 * e), s.D * .06 * np.sin(1.9 * t + s.V[:, 1] * .9 + 1), 0 * s.D], 1)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


class Doves:
    """Pigeons that peck in the dust and on the cornice, and all go up when the great foot comes down."""
    def __init__(s, n=10):
        g = np.random.RandomState(12); s.b = []; 
        for k in range(n):
            up = k > 5; p = V3(g.uniform(1.4, 2.6), g.uniform(-4.9, -3.9), .10) if k < 4 else V3(g.uniform(1.6, 2.6), g.uniform(3.7, 4.2), .10) if not up else V3(1.55, g.uniform(-3.4, 3.2), GALLERY + 1.09); s.b.append((p, V3(g.uniform(-.2, 1.2), g.uniform(-2.2, -.9) * (1 if k < 4 else -.4) if not up else g.uniform(-3, 1), g.uniform(2.6, 3.8) if not up else .8), STEP + g.uniform(-.55, .10) * (1 if not up else .3) + (.25 if up else 0), g.uniform(0, 6.28), g.uniform(7.5, 9.), g.uniform(0, 6.28)))
        s.b[1][0][1] -= .8; s.b[1][1][1] = -2.2      # not up behind the red turban
        s.F = None; m = plain('dove', '#6e7278', .6); P = s.at(0.); s.o = Mover(flat_mesh('doves', P, s.F, m))
    def at(s, t):
        V, F, k = [], [], 0
        for p, v, t0, ph, f, hd in s.b:
            a = max(t - t0, 0.); fly = float(sm(0, .12, a)); go = v * (a - .30 * (1 - math.exp(-a / .30))); q = p + go * [1, 1, 1] - V3(0, 0, .28 * a * a * (v[2] > 1)); b = V3(math.cos(hd), math.sin(hd), 0); 
            if not fly: peck = max(0, math.sin(2.1 * t + ph)) ** 6; d = b * (1 - .5 * peck) + V3(0, 0, -.6 * peck)
            else: d = v * [1, 1, .55]; d = d / np.linalg.norm(d) * fly + b * (1 - fly)
            d = d / np.linalg.norm(d); e = np.cross(d, (0, 0, 1)); e /= np.linalg.norm(e); u = np.cross(e, d); B, f_, _ = pipe([q + d * x + u * h for x, h in ((.165, .045), (.145, .05), (.12, .045), (.075, .012), (.02, 0), (-.05, 0), (-.10, .005), (-.18, .01))], [.004, .020, .022, .036, .050, .040, .022, .024], 8); V.append(B); F.append(np.asarray(f_) + k); k += len(B); w = math.sin(2 * math.pi * f * t + ph); w2 = math.sin(2 * math.pi * f * t + ph - .8)
            tl = np.linspace(-1, 1, 7); fan = .10 + .22 * fly; a_ = q - d * .12; T_ = np.stack([a_ + e * x * .018 for x in tl] + [a_ - d * (.115 - .012 * abs(x)) * (1 - .06 * (i % 2)) + e * x * (.04 + .16 * fan) - u * .01 for i, x in enumerate(tl)]); V.append(T_); F.append(np.array([(i, i + 1, i + 8, i + 7) for i in range(6)]) + k); k += 14
            for sd in (1, -1):      # the wing: an arm that bends at the wrist, long feathers at the end that part
                a1, a2 = (.35 + .95 * w) * fly, (.20 + 1.15 * w2) * fly; fold = 1 - fly; sp = np.linspace(0, 1, 13); arm = np.minimum(sp, .42); hand = np.maximum(sp - .42, 0); r1 = e * sd * math.cos(a1) + u * math.sin(a1); r2 = e * sd * math.cos(a2) + u * math.sin(a2); r1 = r1 * (1 - .80 * fold) - d * .45 * fold; r2 = r2 * (1 - .93 * fold) - d * .80 * fold; c0 = q + u * .022 + e * sd * .028 + r1 * (arm * .33)[:, None] + r2 * (hand * .33)[:, None]; lead = .055 + .03 * np.sin(np.minimum(sp / .42, 1) * math.pi * .5) - .11 * np.clip(sp - .42, 0, 1) ** 1.5 * 1.6; ch = .125 * (1 - .15 * sp) * np.where(sp > .9, .55, 1) * (1 + .13 * np.where(np.arange(13) % 2, 1, -1) * (sp > .45)); W_ = np.stack([c0 + d * lead[:, None], c0 + d * (lead - ch * .45)[:, None] + u * .010, c0 + d * (lead - ch)[:, None] - e * sd * (.02 * sp)[:, None]], 1).reshape(-1, 3); V.append(W_); F.append(np.array([(3 * i + b_, 3 * i + b_ + 1, 3 * i + b_ + 4, 3 * i + b_ + 3) for i in range(12) for b_ in (0, 1)]) + k); k += 39
        s.F = np.concatenate(F); return np.concatenate(V)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


# ------------------------------------------------------------------ the town behind
FILM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film'); TOWNFILE = os.path.join(FILM, 'gatetown.blend')
def freeze():
    """Houses over the wall and along the street behind the gate, as city.py builds them; kept so that later changes there never touch the film."""
    import bpy, city as TOWN
    bpy.ops.wm.read_factory_settings(use_empty=True); p = TOWN.Pile(); g = np.random.RandomState(8)
    for i, (x, y, w, d, fl, tu, st) in enumerate(((-9, -12.5, 6.5, 6., 3, 90, None), (-10, -19.5, 6., 6., 3, 90, 'haveli'), (-9, -26., 6., 6, 3, 90, None), (-10, -33, 6.5, 6, 3, 90, None), (-10, -41, 7., 6, 2, 90, None), (-19, -9, 5.5, 6., 4, 90, None), (-20, -15.5, 6., 6, 4, 90, 'haveli'), (-20, -23, 6.5, 6, 4, 90, None), (-21, -31, 6.5, 6, 4, 90, None), (-32, -14, 7, 7, 5, 90, 'haveli'), (-33, -23, 7, 7, 5, 90, None), (-34, -33, 7, 7, 4, 90, 'haveli'), (-34, -43, 7, 7, 4, 90, None), (-21, -41, 7, 7, 3, 90, None), (-13.5, -5.2, 9.6, 6., 4, 90, 'haveli'))): TOWN.dwelling(w, d, 40 + i * 13, fl, 0., st).set(p, (x, y, 0.), R(tu))
    p.done('gatetown', TOWN.materials(False)); L = set(bpy.data.objects); bpy.data.libraries.write(TOWNFILE, L, compress=True); print(os.path.getsize(TOWNFILE) // 1000, 'kB')
def bring(path, M):
    import bpy
    with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in b.objects: o.matrix_world = M @ o.matrix_world
    return b.objects


# ------------------------------------------------------------------ the picture
def eye_at(t): q = ease(t, .4, 7.2); return look(V3(7.10 + 1.85 * q, -1.95 - .20 * q, .56 + .10 * q) + by_hand(t, 51, .014), V3(0., -.40 + .20 * q, 2.30 + 1.25 * q) + by_hand(t, 52, .045))


def record():
    os.makedirs(CAST, exist_ok=True); b = bull3(); crown(b); WALK4.weigh(); b.loosen(); pack_bull('gate25', ears_clear(b, b.run(0, N + 1, FPS, warm=4.)))


def draw_gate(frames):
    import bpy, time, tempfile, opening_land as LA
    from mathutils import Matrix
    tmp = tempfile.mkdtemp(); lean = os.environ.get('LEAN', ''); rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); os.makedirs(CAST, exist_ok=True)
    s, cam = scene(sun=SUN3, exposure=float(os.environ.get('EXPOSURE', -.72)), clouds=1.1, cloudseed=17., power=135.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transparent_max_bounces = 5, 3, 2, 8; c_.sample_clamp_indirect = 4; cam.data.lens = 30; next(q for q in s.world.node_tree.nodes if q.type == 'BACKGROUND').inputs[1].default_value = .37; s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 5750)); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
    c_.debug_use_compact_bvh = True
    if hasattr(c_, 'volume_biased'): c_.volume_biased = True; c_.volume_step_rate = 2.
    M = LA.stuffs(); shade(M)
    linen(M)
    mw, ms = wallstuff(), stone(); mb = stone('masonry', .88); front(mw, ms); body(mw, mb); gallery(); street(ms); townwall(mw, ms); sails = shops(M, ms); edges(M); print('gate built', flush=True)
    if 'far' not in lean:
        bring(TOWNFILE, Matrix.Identity(4)); hill = V3(-225., -118., -6.); an = math.atan2(-3 - hill[1], 12 - hill[0]); bring(FO.FROZEN, Matrix.Translation(hill) @ Matrix.Rotation(an - math.radians(270.), 4, 'Z')); G = LA.Grove(9)
        for k, x, y, z, i in (('neem', -45., -9., 1.6, 2), ('date', -15.5, -13.5, 1.7, 0), ('date', -16., -30., 1.7, 1)): G.put(k, x, y, z, 1.3 * i + x, i, 0.)
    l = bpy.data.lights.new('wallglow', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 5., 3.; l.energy = float(os.environ.get('GLOW', 300)); l.color = (1., .80, .62); o = bpy.data.objects.new('wallglow', l); s.collection.objects.link(o); o.matrix_world = Matrix(look((2.2, -7.6, 3.2), (7.4, -2.6, 1.2)).tolist()); o.visible_camera = o.visible_volume_scatter = False
    birds = Doves(); each = [(o, 't') for o in sails + [birds, Petals()]]
    if 'bull' not in lean:
        rec = unpack_bull('gate25')
        if not os.path.exists(rug): rug_art(rug)
        if not os.path.exists(art): brow_art(art)
        b = bull3(); crown(b); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); face = os.path.join(CAST, 'face.png'); face_art(face); import opening_film; opening_film.tusk = tusk; tk = Tusker(b, rug, art); hairs(b, tk); each += [(tk, 'rec'), (LA.Troupe(Closed([r['B'] for r in rec], b.J), M, 'crew'), 'k')]
    if 'bull' not in lean: paint_face(b, face)
    print('all there', flush=True); LA.haze(SUN3, far=400., low=150., deep=5., strength=.34, clear=24.)
    P = footfalls(WALK4, -3., 6.5, .9)
    g = np.random.RandomState(12); P += [(t, g.uniform(-4, 8), g.uniform(-7, 4), g.uniform(.10, .35), .0) for t in np.arange(-6, 6.4, .05)]; dust = Dust(P, OC.Wind((.30, -.55, .10), .3, 4), ((-7., -9.5, -.1), (11., 6., 5.2)), cell=.12, seed=9, grains=150, dens=float(os.environ.get('DUST', .15)), grow=1.7, tint='#d6bf9c'); n = Mat('beamair'); n.L.new(n.node('VolumeScatter', (1., .93, .82), float(os.environ.get('AIR', .0043)), .35), n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]; a, b_ = V3(-.6, -11, -.05), V3(9.4, 8.2, 8.); air = flat_mesh('air', [(x, y, z) for x in (a[0], b_[0]) for y in (a[1], b_[1]) for z in (a[2], b_[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); air.visible_shadow = False; d = os.path.join(OUT, 'gate'); os.makedirs(d, exist_ok=True); print('all built', flush=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS
        for o, k in each: o.to(rec[f], rec[f + 1]) if k == 'rec' else o.to(f if k == 'k' else t)
        q = os.path.join(tmp, 'd%d.vdb' % f); 'dust' in lean or dust.to(t, q); a, b_ = eye_at(t), eye_at(t + 1 / FPS); rail(cam, (a, b_)); cam.data.dof.focus_distance = float(np.linalg.norm(a[:3, 3] - (head_of(t) - [.5, 0, 0]))); s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.png'; shoot(p); os.path.exists(q) and os.remove(q); print('picture', f, round(time.time() - t0, 1), 's', 'peak GB', round(__import__('resource').getrusage(0).ru_maxrss / 1e6, 2), flush=True)


def look_at(names, frame=int(os.environ.get('AT', 60))):
    """Some of the people alone in the same light, to judge their clothes."""
    import bpy, opening_land as LA
    s, cam = scene(sun=SUN3, exposure=-.72, power=135.); s.view_settings.white_balance_temperature = 6300; M = LA.stuffs(); shade(M); linen(M); C = crowd(); flat_mesh('floor', [(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], plain('floor', '#8f7a60')); w = 1.15 * len(names); s.render.resolution_x, s.render.resolution_y = 420 * len(names), 760; cam.data.lens = 50; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24
    for i, n in enumerate(names):
        p = C[n]; t = frame / FPS; x, y = float(p.c[0](t)), float(p.c[1](t)); T_ = LA.Troupe(p, M, n); T_.to(frame)
        for o in T_.ob: o.location = (-x, -y - (len(names) - 1) * .55 + i * 1.1, 0)
    rail(cam, (look((4.6, -1.2, 1.2), (0, 0, .98)),) * 2); s.frame_set(1); s.render.filepath = os.path.join(OUT, 'people.png'); bpy.ops.render.render(write_still=True)


def check():
    """Numbers instead of eyes: does a standing foot move, do people touch each other or the elephant, where is the front foot at the beat."""
    C = crowd(); a, b = WALK3.foot('FL', STEP - .04), WALK3.foot('FL', STEP + .06); cx, cy, r = TOWER; az = R(SUN3[0]); y = b[0][1]; print('front foot at the beat: x %.2f lift %.3f, then %.3f; edge of the shadow there %.2f' % (b[0][0], a[0][2], b[0][2], (cx * math.sin(az) - cy * math.cos(az) + r + y * math.cos(az)) / math.sin(az)))
    for n, p in C.items():
        if p.sit: continue
        for k in range(0, 145, 2): p.pose(k / FPS)
        print('%-12s leg short by %.1f mm' % (n, p.slip * 1000))
    N_ = list(C)
    for i, n in enumerate(N_):
        for m in N_[i + 1:]:
            if abs(C[n].z - C[m].z) > 1: continue
            D = [(math.hypot(*(float(C[n].c[k](t)) - float(C[m].c[k](t)) for k in (0, 1))), t) for t in np.arange(0, 6.1, .1)]; d = min(D)
            if d[0] < .85: print('near:', n, m, '%.2f m at %.1f s' % d)
        if C[n].z: continue
        for t in np.arange(0, 6.1, .1):      # the animal as a box from tail to tusks
            x, y = float(C[n].c[0](t)), float(C[n].c[1](t)); h = head_of(t)[0]; dx = max(h - 4.2 - x, x - h - 1.1, 0); dy = max(abs(y) - .95, 0)
            if math.hypot(dx, dy) < .38: print('elephant touches', n, 'at %.1f' % t, '%.2f %.2f' % (x, y)); break


if __name__ == '__main__':
    if ARG[0] == 'move': record()
    elif ARG[0] == 'freeze': freeze()
    elif ARG[0] == 'sew': sew()
    elif ARG[0] == 'check': check()
    elif ARG[0] == 'people': look_at(ARG[2].split(','))
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
        draw_gate(L)
