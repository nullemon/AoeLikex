"""The start screen: seen from a carved stone pavilion above a river at the golden hour, with a fort city on the far bank. A full-resolution picture, not a sprite.

    W=640 H=360 SAMPLES=24 python3 tools/blender/pavilion.py <outdir> wide          the whole picture; W taller than H makes the upright one for phones
    ... <outdir> far:land,city,road                     only these parts are built
    W=560 H=120 ... <outdir> tablet                     a plain stone tablet for the menu
    ALPHA=1 ONLY=cloth ... <outdir> cloth:frame,cloth   a layer on a clear ground: ONLY is seen, the other parts built still give light and shade
    STILL=1                                             without flames and smoke, which the game moves itself
    GLIDE=0-239/960@12                                 a boat that crosses, in small windows (see glide())
    MOVE=8:0-47/192 BOX=.1,.6,.3,.5                     moments 0 to 47 of a round of 8 s in 192 that has no seam (see moments())
    TILE=4x2:3                                          only tile 3 of 4 columns and 2 rows (see snap() in scenery.py)
The whole at once needs 6 GB of memory; far and near are made one after the other and laid together: near = frame,cloth,lamp,table with ALPHA=1.
Parts: sky, land, city, road, frame (pillars, arch, beam, balustrade), cloth, lamp, table. CAST and CAST2: folders written by opening_cast.py; KEEP: folder for what is worked out once.
All ground here is measured in metres from a point on the floor under the eye; +Y is the view, the river lies 62 m below.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from hall import *
from core import joint, mesh, ball, rod, tube, box, loft, spline, lin      # hall.py has pieces of the same names
import scenery as S
from scenery import grand, eye, sky, haze, weathered, surface, water, crown, grove, Town, leafage, Nodes, lin4, snap
import opening_cast as cast
from scipy.spatial import cKDTree
import age4

W, H = int(os.environ.get('W', 640)), int(os.environ.get('H', 360)); TALL = H > W
SCR = '/tmp/claude-0/s/147468862314/scratchpad'
KEEP = os.environ.get('KEEP') or os.path.join(OUT, 'keep')          # carved slabs, worn hills and settled cloth, worked out once
CASTS = [os.environ.get('CAST', os.path.join(os.path.dirname(OUT), 'cast')), os.environ.get('CAST2', os.path.join(os.path.dirname(OUT), '..', 'opening', 'cast'))]
SUN = (-12., 5.8) if W >= H else (-9.5, 6.5)     # low over the river, in the second opening of the arch, clear of the menu
RIVER = -62.
# half the width at distance 1, share of the picture above the horizon, half the distance between the pillars, underside of the beam, distance of the frame
HALF, RISE, PX, ZB, PY = (.70, .40, 2.86, 2.76, 5.0) if not TALL else (.42, .37, 1.86, 4.05, 5.0)
g_ = np.random.default_rng(3)
PARTS = {}
ANCHOR = dict(flames=[], pennants=[], smoke=[])          # places in the scene where something moves on the screen
WIDE = 66.                                        # half the width of the river
FINE = int(os.environ.get('STEP', 3))         # carvings: every how many points of the slab become a point of the mesh; 2 for finals


def part(name, fn):
    """Builds one part and remembers which objects belong to it."""
    a = set(bpy.data.objects); fn(); PARTS.setdefault(name, []).extend(o for o in bpy.data.objects if o not in a and o.type in ('MESH', 'CURVE'))


def simple(name, col, rough=.6, metal=0., **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin4(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m


def brass(name='brass', col='#b98336', worn=.28):
    """Old cast metal: polished where hands touch it, brown in the hollows."""
    m = simple(name, col, worn, .95); n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.node('NewGeometry', 0); a, f = n.noise(at, 9, 5, .6), n.noise(at, 60, 4, .6); geo = n.N.new('ShaderNodeNewGeometry')
    d = n.math('MULTIPLY', n.step(.50, .46, geo.outputs['Pointiness']), .8); n.put(b.inputs['Base Color'], n.mix(n.math('MAXIMUM', d, n.math('MULTIPLY', n.step(.5, .72, a), .55)), col, '#2c1709')); n.put(b.inputs['Roughness'], n.math('ADD', worn, n.math('MULTIPLY', a, .3)))
    bp = n.N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .004; n.put(bp.inputs['Height'], n.math('ADD', a, n.math('MULTIPLY', f, .4))); n.L.new(bp.outputs[0], b.inputs['Normal']); return m


# ------------------------------------------------------------------ the land
COURSE = spline([(560, -60), (330, 110), (170, 235), (25, 315), (-105, 415), (-250, 550), (-440, 720), (-660, 960), (-900, 1330), (-900, 1900), (-700, 2600), (-1300, 3600), (-2500, 5200)], 40)      # middle of the river
KT = cKDTree(COURSE[:, :2] if COURSE.shape[1] > 2 else COURSE)
CITY = np.array((150., 545.)); CR = 175.; ROCK = 3.75          # middle and reach of the city hill; the side where its bare rock shows


def noisy(x, y, s, seed=0, oct=4):
    """Smooth random hills by layered value noise, -1..1."""
    out, amp, tot = 0., 1., 0.; g = np.random.default_rng(seed); T = g.uniform(-1, 1, (256, 256))
    for o in range(oct):
        u, v = x / s * 2 ** o + o * 17.3, y / s * 2 ** o + o * 9.1; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); q = lambda m, n: T[(i + m) & 255, (j + n) & 255]
        out = out + amp * ((q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b); tot += amp; amp *= .5
    return out / tot * 1.6


sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
ROAD = spline([(150, 128, -14), (92, 122, -15.5), (48, 112, -17), (8, 118, -20.5), (-34, 142, -31), (-66, 180, -46), (-84, 222, -59)], 30)      # comes round our hill and goes down to the ferry
RT = cKDTree(ROAD[:, :2])
LINE = np.concatenate([p + (q - p) * np.linspace(0, 1, 60, endpoint=False)[:, None] for p, q in zip(ROAD, ROAD[1:])] + [ROAD[-1:]]) if __name__ == '__main__' else ROAD      # the same road without gaps between its points, which cut flutes into the slope below it. Only for the start screen: the film's far bank keeps the ground it was drawn with
LT = cKDTree(LINE[:, :2])


def edge_of(a):
    """Where the plateau of the fort breaks off, as a share of CR, for the direction a from the middle of the hill."""
    return .50 + .040 * np.sin(2 * a + 1.) + .028 * np.sin(5 * a + 2.) + .014 * np.sin(11 * a) + .006 * np.sin(27 * a + 1)


RANGE = {}
def ranges():
    """The far hills: old quartzite ridges that run side by side like the Aravalli, worn by rain: a rising ground cut by its own streams, step by step. Gives heights, how much water gathers at each place, and the grid."""
    if RANGE: return RANGE
    def make():
        c = 15.; xs, ys = np.arange(-6600, 6600, c), np.arange(900, 10800, c); X, Y = np.meshgrid(xs, ys); a = R(24); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); v = v + 330 * noisy(X, Y, 2300, 51, 3); r = np.hypot(X, Y); d = KT.query(np.stack([X.ravel(), Y.ravel()], 1))[0].reshape(X.shape); half = WIDE + 40 * sm(500, 2500, Y)
        band = np.clip(1 - np.abs(((v / 1150) % 1) - .5) * 2.5, 0, 1) ** .8 * np.clip(.42 + 1.25 * noisy(u / 2.2, v, 620, 52, 4), .04, 1.15); lift = (band * 1. + .16 * np.clip(noisy(X, Y, 900, 53, 4) + .2, 0, 1)) * sm(1500, 2700, r) * sm(half + 120, half + 900, d) * (.55 + .45 * sm(-2600, 1500, -X + Y * .2)); ny, nx = X.shape; z = lift * 40 + 1.5 * noisy(X, Y, 60, 54, 4) * np.minimum(1, lift * 4); hard = 1 + .55 * noisy(u / 5, v, 90, 55, 3); N = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]; idx = np.arange(nx * ny).reshape(ny, nx)
        for step in range(34):
            best = np.zeros_like(z); rec = idx.copy(); dist = np.full(z.shape, c); P = np.pad(z, 1, mode='edge'); I = np.pad(idx, 1, mode='edge')
            for i, j in N: q = c * math.hypot(i, j); sl = (z - P[1 + i:ny + 1 + i, 1 + j:nx + 1 + j]) / q; k = sl > best; best[k] = sl[k]; rec[k] = I[1 + i:ny + 1 + i, 1 + j:nx + 1 + j][k]; dist[k] = q
            o = np.argsort(z, axis=None); rc = rec.ravel().tolist(); A = [1.] * (nx * ny)
            for i in o[::-1].tolist():
                if rc[i] != i: A[rc[i]] += A[i]
            A = np.array(A); K = (.060 * np.sqrt(A) / dist.ravel() * 3.2 / hard.ravel()).tolist(); zz = (z + lift * 9.5).ravel().tolist()
            for i in o.tolist():
                k = rc[i]
                if k != i and zz[k] < zz[i]: zz[i] = (zz[i] + K[i] * zz[k]) / (1 + K[i])
            z = np.array(zz).reshape(ny, nx); z = z + .10 * (nd.gaussian_filter(z, 1) - z)
        return dict(z=z.astype(np.float32), wet=np.log(A).reshape(ny, nx).astype(np.float32), x0=xs[0], y0=ys[0], c=c)
    f = os.path.join(KEEP, 'ranges.npz'); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): t = '%s.%d.npz' % (f, os.getpid()); np.savez(t, **make()); os.replace(t, f)
    RANGE.update({k: v for k, v in np.load(f).items()}); print('ranges', float(RANGE['z'].max()), flush=True); return RANGE


def far_at(x, y, what='z'): q = ranges(); return nd.map_coordinates(q[what], [(np.asarray(y) - q['y0']) / q['c'], (np.asarray(x) - q['x0']) / q['c']], order=3, mode='nearest')


def height(x, y, detail=True):
    x, y = np.asarray(x, float), np.asarray(y, float); sh = x.shape; p = np.stack([x.ravel(), y.ravel()], 1); d, _ = KT.query(p); d = d.reshape(sh); r = np.hypot(x, y)
    half = WIDE + 40 * sm(500, 2500, y); z = RIVER - 4 + 6.2 * sm(half - 14, half + 26, d) + (2.2 * noisy(x, y, 160, 1) + 1.) * sm(half + 10, half + 120, d)
    z = z + sm(1300, 1600, r) * (far_at(x, y) + sm(0, 40, far_at(x, y)) * (7 * noisy(x, y, 40, 56, 5)))
    q = np.hypot((x - CITY[0]) / 1.12, (y - CITY[1]) / .95) / CR; a = np.arctan2(y - CITY[1], x - CITY[0]); c = edge_of(a); hill = (39 + 4 * noisy(x, y, 48, 8)) * sm(1.17, .52, q) ** 1.15 + 23 * sm(c + .045, c, q) + 1.2 * noisy(x, y, 17, 23) * sm(1.1, .9, q) * sm(c, c + .08, q); z = z + hill * sm(half - 6, half + 30, d)
    own = -2.5 - .34 * np.maximum(0, y - 7) - .0011 * np.maximum(0, y - 7) ** 2 - .10 * np.maximum(0, -x - 10) + 2.5 * noisy(x, y, 26, 9); z = np.maximum(z, own * sm(300, 60, r) + -90 * sm(60, 300, r))
    e, i = LT.query(p); e, i = e.reshape(sh), i.reshape(sh); rz = LINE[i, 2]; z = np.maximum(z, rz - np.maximum(0, e - 3.6) * .62 - .012 * np.maximum(0, e - 3.6) ** 2 + .7 * noisy(x, y, 9, 10) * sm(3, 8, e)); z = np.where(e < 3.6, rz, z)
    return z if not detail else z + .5 * noisy(x, y, 14, 11) * sm(4, 9, e) * sm(half - 5, half + 20, d)


def blades(seed):
    """A tuft of dry grass, half a metre high."""
    g = random.Random(seed); V, F, C = [], [], []
    for _ in range(46):
        a, l, o = g.uniform(0, 6.283), g.uniform(.25, .62), g.uniform(.02, .24); x, y, b = o * math.cos(a), o * math.sin(a), g.uniform(.1, .55) * l; w = g.uniform(.008, .016); c = g.choice(((.95, .85, .55), (.7, .75, .4), (1.1, .95, .65))); k = len(V); s_, c_ = math.sin(a), math.cos(a)
        V += [(x - w * s_, y + w * c_, -.05), (x + w * s_, y - w * c_, -.05), (x + b * .4 * c_ + w * .8 * s_, y + b * .4 * s_ - w * .8 * c_, l * .6), (x + b * .4 * c_ - w * .8 * s_, y + b * .4 * s_ + w * .8 * c_, l * .6), (x + b * c_, y + b * s_, l)]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]; C += [c] * 5
    m = bpy.data.materials.get('grass') or leafage('grass', '#7d7544', '#b5a662'); o = mesh(V, F, m, cols=C); d = o.data; bpy.data.objects.remove(o); return d


def boulder(seed):
    m = bpy.data.materials.get('boulder') or weathered('boulder', '#8a7561', '#2c2119', '#b9a48c', .8, .95, .9); g = np.random.default_rng(seed); a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 33), np.linspace(.02, math.pi - .02, 17)); P = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1); k = np.full(a.shape, 9.)
    for _ in range(11): n = g.normal(size=3); n /= np.linalg.norm(n); k = np.minimum(k, g.uniform(.62, 1.) / np.maximum(P @ n, .05))
    P = P * np.minimum(k, 1.25)[..., None] * np.array((1., .8, .6)) + .02 * g.normal(size=(1, 1, 3)); o = surface(P[..., 0], P[..., 1], P[..., 2], m); d = o.data; bpy.data.objects.remove(o); return d


def land():
    na, nr = (1300, 1150) if W * H > 400000 else (900, 800); lim = math.atan(HALF) * 1.15; A, B = np.meshgrid(np.linspace(-lim, lim, na), np.exp(np.interp(np.linspace(0, 1, nr), (0, .42, .93, 1), (math.log(9), math.log(1400), math.log(6500), math.log(11000))))); X, Y = B * np.sin(A), B * np.cos(A); Z = height(X, Y); r = B
    a_ = np.arctan2(Y - CITY[1], X - CITY[0]); q_ = np.hypot((X - CITY[0]) / 1.12, (Y - CITY[1]) / .95) / CR; e_ = edge_of(a_); Z = Z - 7 * sm(e_ - .05, e_ - .01, q_) * sm(e_ + .17, e_ + .10, q_)      # room for the finely worked cliff
    gx = np.gradient(Z, axis=1) / np.maximum(np.hypot(np.gradient(X, axis=1), np.gradient(Y, axis=1)), 1e-6); gy = np.gradient(Z, axis=0) / np.maximum(np.gradient(B, axis=0), 1e-6); steep = np.hypot(gx, gy); d = KT.query(np.stack([X.ravel(), Y.ravel()], 1))[0].reshape(X.shape); half = WIDE + 40 * sm(500, 2500, Y)
    # fields in strips: each about 40 x 90 m, turned a little here and there
    t = .4 + .5 * np.round(noisy(X, Y, 500, 12, 1) * 2) / 2; u, v = X * np.cos(t) + Y * np.sin(t), -X * np.sin(t) + Y * np.cos(t); cell = (np.floor(u / 46).astype(int) * 73 + np.floor(v / 92).astype(int) * 151 + np.round(t * 8).astype(int) * 31) & 255; P = np.array([lin(c) for c in ('#7d8a36', '#a59a44', '#547434', '#b8a24e', '#456a2c', '#6f7c34', '#8f983c', '#7a6a38')]); pick = np.random.default_rng(4).integers(0, 8, 256)
    c = P[pick[cell]]; edge = np.minimum(np.abs((u / 46) % 1 - .5), np.abs((v / 92) % 1 - .5) * 2); c = np.where((edge > .46)[..., None], np.array(lin('#3f4a22')), c); n1 = noisy(X, Y, 60, 13)[..., None]; L = lambda h: np.array(lin(h))
    n4, n5 = noisy(X, Y, 7, 61, 4), noisy(X, Y, 1.6, 62, 3); mot = sm(-.25, .45, n1[..., 0] * .6 + n4)[..., None]; wild = (L('#8f8258') * (1 - mot) + L('#5d6337') * mot) * (1 + .30 * n5 + .15 * n4)[..., None]; bare_ = sm(.35, .6, noisy(X, Y, 22, 63, 5) + .4 * n5)[..., None]; wild = wild * (1 - bare_) + L('#a2805c') * (1 + .25 * n5[..., None]) * bare_; k = (sm(half + 60, half + 110, d) * sm(.10, .05, steep) * sm(230, 300, r))[..., None]; c = wild * (1 - k) + c * k; k = (sm(half + 34, half + 8, d + 10 * noisy(X, Y, 45, 14)))[..., None]; c = c * (1 - k) + L('#c9ae84') * k
    k = sm(.42, .75, steep + .12 * n1[..., 0])[..., None]; c = c * (1 - k) + L('#8c6a4e') * (1 + .4 * n1) * k; wet, hz = far_at(X, Y, 'wet'), far_at(X, Y); fold = np.clip((wet - 1.2) / 3.4, 0, 1); n2, n3 = noisy(X, Y, 90, 57, 5), noisy(X, Y, 26, 58, 4); dry = L('#a8966c') * (1 + .25 * n2)[..., None]; hc = dry * (1 - (.5 + .5 * n2)[..., None] * .5) + L('#8d8760') * ((.5 + .5 * n2) * .5)[..., None]; scr = np.clip(sm(.22, .62, fold + .38 * n3 + .22 * n2) + .30 * sm(.1, .5, n3), 0, 1)[..., None]; hc = hc * (1 - scr * .85) + L('#53583a') * (1 + .2 * n3[..., None]) * scr * .85
    beds = .5 + .5 * noisy(X * .35 + Z * 1.3, Y * .35, 60, 59, 5); rk = np.clip(sm(.34, .62, steep + .20 * n3) * (1 - .6 * fold), 0, 1)[..., None]; hc = hc * (1 - rk) + (L('#86705c') * (1 - beds[..., None]) + L('#b39a80') * beds[..., None]) * (1 + .3 * n3[..., None]) * rk; k = (sm(1300, 1900, r) * sm(3, 16, hz))[..., None]; c = c * (1 - k) + hc * k
    way = spline([(330, 620), (420, 900), (250, 1230), (-60, 1480), (-130, 1800), (160, 2150), (420, 2420), (330, 2800), (620, 3200), (980, 3500), (900, 4000)], 60)[:, :2]; w_ = cKDTree(way).query(np.stack([X.ravel(), Y.ravel()], 1))[0].reshape(X.shape) + 1.5 * n3; k = (sm(6.5, 3.5, w_) * sm(500, 700, r))[..., None] * .85; c = c * (1 - k) + L('#c4aa80') * k; e = RT.query(np.stack([X.ravel(), Y.ravel()], 1))[0].reshape(X.shape); k = sm(3.9, 3.0, e)[..., None]; c = c * (1 - k) + L('#b98f62') * (1 + .2 * n1) * k
    surface(X, Y, Z, weathered('earth', '#ffffff', '#4a3a22', None, 9., .95, .6, True, 0, .25), np.clip(c, 0, 1)); river_water()
    # trees: thick along the foot of our hill and the banks, groves between the fields, single ones far off
    lf = leafage('leaf', '#47702c', '#9fb23a'); T_ = [crown('round', i, 2600 if i < 2 else 1700, .46, lf) for i in range(3)] + [crown('wide', 5, 3200, .5, lf)]; pa_ = [crown('palm', i, m=lf) for i in range(2)]; g = np.random.default_rng(8); spots = []; palms = []; inner = []; low = []; bush = []; tuft = []; rocks = []
    def scatter(n, x0, x1, y0, y1, fn, out, mind=4.5):
        x, y = g.uniform(x0, x1, n), g.uniform(y0, y1, n); z = height(x, y, False); d = KT.query(np.stack([x, y], 1))[0] - (WIDE + 40 * sm(500, 2500, y)); e = RT.query(np.stack([x, y], 1))[0]; q = np.hypot((x - CITY[0]) / 1.12, (y - CITY[1]) / .95) / CR; ok = fn(x, y, z, d, e, q) & (d > 14) & (e > mind); out.extend(zip(x[ok], y[ok], z[ok] - .3))
    clump = lambda x, y, s, t: noisy(x, y, s, 21, 3) > t
    scatter(420, -190, 190, 42, 230, lambda x, y, z, d, e, q: (z < -16) & clump(x, y, 38, -.15) & ((e > 13) | (y > 128)) & (z + 9 < -.17 * np.hypot(x, y) + 3), spots); scatter(2600, -900, 900, 230, 1300, lambda x, y, z, d, e, q: clump(x, y, 130, .22) & (q > 1.05), spots); scatter(3000, -1900, 1600, 1200, 3400, lambda x, y, z, d, e, q: clump(x, y, 260, .15) & (far_at(x, y) < 25), spots); lo = leafage('scrub', '#4f5630', '#7d8044'); Q_ = [crown('round', 40 + i, 420, .62, lo) for i in range(3)]; scatter(60000, -2900, 2900, 1500, 5200, lambda x, y, z, d, e, q: (far_at(x, y) > 6) & ((far_at(x, y, 'wet') - 1.2) / 3.4 + .55 * noisy(x, y, 90, 57, 5) + .5 * g.random(len(x)) > .64), bush); grove(Q_, bush, 12, (.28, .75)); print('scrub', len(bush), flush=True); B_ = [blades(i) for i in range(4)] + Q_[:1]; near_ = lambda x, y, z, d, e, q: (e > 4) & (z + 9 < -.14 * np.hypot(x, y) + 7) & (noisy(x, y, 9, 64, 3) + .5 * g.random(len(x)) > .12); scatter(15000, -110, 110, 34, 150, near_, tuft); scatter(16000, -260, 160, 140, 330, near_, tuft); grove(B_[:4], tuft, 13, (.5, 1.5)); scatter(2600, -260, 200, 40, 330, lambda x, y, z, d, e, q: (e > 4) & (noisy(x, y, 30, 65, 3) > .12), rocks); grove([boulder(i) for i in range(4)], rocks, 14, (.15, 1.1)); scatter(900, -260, 160, 110, 330, lambda x, y, z, d, e, q: (e > 6) & (noisy(x, y, 40, 66, 3) > .05), low)
    scatter(500, -500, 500, 180, 1000, lambda x, y, z, d, e, q: (d < 60) & (q > 1.1) & clump(x, y, 60, .1), palms); scatter(160, 40, 420, 380, 720, lambda x, y, z, d, e, q: (q > .75) & (q < 1.15), palms)
    scatter(900, -20, 330, 390, 640, lambda x, y, z, d, e, q: (q > .5) & (q < 1.25) & clump(x, y, 26, .28), inner); scatter(700, -120, 150, 84, 170, lambda x, y, z, d, e, q: (e > 4.5) & (e < 34) & (y < 150), low); grove(T_, spots, 2, (.75, 1.3)); grove(T_, inner, 5, (.5, .85)); grove(T_[:3], low, 6, (.10, .30)); grove(pa_, palms, 3, (1., 1.5))


# ------------------------------------------------------------------ the city
MOVE = os.environ.get('MOVE') or (os.environ.get('GLIDE') or os.environ.get('MARCH')) and '8:0-0/1'                       # "8:0-47/192": a round of 8 seconds in 192 moments, of which this job makes 0 to 47
ROUND = float(MOVE.split(':')[0]) if MOVE else 8.


def flowing(n, make):
    """Something that changes with time (seconds) and comes round without a seam: two runs, one round apart, melt into each other; what melting takes from the height is given back."""
    if not MOVE: return make(0.)
    v = n.N.new('ShaderNodeValue'); v.name = 'moment'; a = v.outputs[0]; b = n.math('SUBTRACT', 1., a); one, two = make(n.math('MULTIPLY', a, ROUND)), make(n.math('MULTIPLY', n.math('SUBTRACT', a, 1.), ROUND)); w = n.math('DIVIDE', 1., n.math('SQRT', n.math('ADD', n.math('MULTIPLY', a, a), n.math('MULTIPLY', b, b)))); c = lambda q: n.math('SUBTRACT', q, .5); return n.math('ADD', .5, n.math('MULTIPLY', w, n.math('ADD', n.math('MULTIPLY', b, c(one)), n.math('MULTIPLY', a, c(two)))))


def moments(path):
    """Renders this job's moments of the round, or of what BOX=x0,x1,y0,y1 (shares of the picture, from below) takes in, to path-0000.png and on. Boats rock, water runs, smoke drifts; the light and everything else stand."""
    import time; _, q = MOVE.split(':'); q, n = q.split('/'); a, b = (int(v) for v in q.split('-')); n = int(n); s = bpy.context.scene; s.render.use_persistent_data = True; box_ = os.environ.get('BOX')
    if box_: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = (float(v) for v in box_.split(','))
    V = [q for m in bpy.data.materials if m.use_nodes for q in m.node_tree.nodes if q.name.startswith('moment')]; J = [(j, tuple(j.rotation_euler), j.location.z, i * 2.4) for i, j in enumerate(BOATS)]; s.cycles.seed = 3
    for k in range(a, b + 1):
        f = '%s-%04d.png' % (path, k)
        if os.path.exists(f): continue
        t = time.time(); u = k / n
        for v in V: v.outputs[0].default_value = u
        for j, e, z, h in J: w = 2 * math.pi * u; j.rotation_euler = (e[0] + R(1.3) * math.sin(3 * w + h), e[1] + R(.6) * math.sin(2 * w + h * 2), e[2] + R(.5) * math.sin(w + h)); j.location.z = z + .035 * math.sin(2 * w + h * 1.7)
        [q(u) for q in MOVERS]; flicker(u); s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('moment', k, round(time.time() - t), 's', flush=True)


def glide(path):
    """One boat under sail that crosses the river from behind the left pillar to behind the trees: GLIDE=0-239/1920@24: moments 0 to 239 of 1920, twenty-four a second (in 80 seconds it makes some 4 metres a second, a fresh evening wind; in 40 it raced). Only a small window that goes along with the boat is rendered, on the same moving water as the round of MOVE, so that it lies on it without a border. path.json: where each window belongs."""
    import json, time; from bpy_extras.object_utils import world_to_camera_view as seen; q, fps = os.environ['GLIDE'].split('@'); q, n = q.split('/'); a, b = (int(v) for v in q.split('-')); n, fps = int(n), float(fps); s = bpy.context.scene; T = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(COURSE[:, :2], axis=0).T))]); pos = lambda t: np.array([np.interp(t, T, COURSE[:, 0]), np.interp(t, T, COURSE[:, 1])]); near = lambda y: T[np.argmin(np.abs(COURSE[:, 1] - y) + 1e3 * (COURSE[:, 0] > 120))]
    t0, t1 = near(660), near(304); J = [(q, tuple(q.rotation_euler), q.location.z, i * 2.4) for i, q in enumerate(BOATS)]; BOATS.clear(); before = set(bpy.data.objects); boat(0, 0, 14, 0, 77, True, False, 3); new = [o for o in bpy.data.objects if o not in before]; j = BOATS.pop(); base = Vector((0, 0, j.location.z)); j.location = base; root = joint(None, (0, 0, 0)); [setattr(o, 'parent', root) for o in new if o.parent is None and o is not root]; haze(4600., '#9fabbb', '#f0cda2', 220., RIVER, 16., .30, .66, focus=6.); V = [q for m in bpy.data.materials if m.use_nodes for q in m.node_tree.nodes if q.name.startswith('moment')]; s.render.use_persistent_data = True; s.render.use_border = s.render.use_crop_to_border = True; s.cycles.seed = 3
    pw, ph = (round(W * .085), round(H * .20)) if not TALL else (round(W * .15), round(H * .11)); out = []
    bpy.context.view_layer.update()                                    # else the eye still stands at the origin when the first place is worked out
    for k in range(n):
        u = sail(k); t = t0 + (t1 - t0) * u; p, d = pos(t), pos(t + 6) - pos(t - 6); side = np.array((d[1], -d[0])) / np.hypot(*d) * (14 + 9 * math.sin(u * 5)); w = 2 * math.pi * k / fps; wake_at(p[0] + side[0], p[1] + side[1], math.atan2(d[1], d[0])); root.matrix_world = __import__('mathutils').Matrix.Translation((p[0] + side[0], p[1] + side[1], .03 * math.sin(w / 2.6))) @ __import__('mathutils').Euler((R(1.4) * math.sin(w / 3.7), R(.7) * math.sin(w / 2.9), math.atan2(d[1], d[0]))).to_matrix().to_4x4(); c = seen(s, s.camera, Vector((p[0] + side[0], p[1] + side[1], RIVER + 2.5))); x, y = round(c.x * W - pw / 2), round((1 - c.y) * H - ph * .52); out.append((x, y)); f = '%s-%04d.png' % (path, k)
        if k < a or k > b or os.path.exists(f) or x < 0 or x + pw > W: continue
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x / W, (x + pw) / W, 1 - (y + ph) / H, 1 - y / H; bpy.context.view_layer.update(); z = time.time()
        for v in V: v.outputs[0].default_value = (k / fps / ROUND) % 1
        for q, e, z0, h in J: w = 2 * math.pi * (k / fps / ROUND); q.rotation_euler = (e[0] + R(1.3) * math.sin(3 * w + h), e[1] + R(.6) * math.sin(2 * w + h * 2), e[2] + R(.5) * math.sin(w + h)); q.location.z = z0 + .035 * math.sin(2 * w + h * 1.7)      # the moored boats rock as in moments()
        s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('glide', k, round(time.time() - z), 's', flush=True)
    json.dump(dict(size=(pw, ph), picture=(W, H), fps=fps, at=out), open(path + '.json', 'w'))


def sail(k):
    """How far along its way (0 to 1) the boat under sail is at picture k. SAIL=8760,4876: the whole way of 548 m takes 8760 pictures (1.5 m a second, a light evening air), and picture 0 finds the boat where it would be after 4438."""
    n, a = (float(v) for v in os.environ.get('SAIL', '8760,4876').split(',')); return (k + a) / n % 1


BOATS = []
WICKS = []


def flicker(u):
    """Flames and the light they give at moment u (0 to 1) of the round: each breathes in its own way, now and then one ducks."""
    for i, (o, at, h) in enumerate(WICKS):
        k = lambda m, p: math.sin(2 * math.pi * m * u + i * 2.399 + p); b = 1 + .07 * k(7, 0) + .05 * k(13, 1) + .03 * k(29, 2) - .22 * max(0, k(2, 3)) ** 24; lean = R(4 * k(3, 1) + 3 * k(11, 2) + 9 * max(0, k(2, 3)) ** 24); m = __import__('mathutils').Matrix; o.matrix_world = m.Translation(Vector(at)) @ m.Rotation(lean, 4, 'Y') @ m.Rotation(R(3 * k(5, 4)), 4, 'X') @ m.Diagonal((1.04 - .04 * b, 1.04 - .04 * b, b, 1)) @ m.Translation(-Vector(at))
    L = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.name.startswith(('diya', 'lamp'))]
    for i, o in enumerate(L): e = o.get('full') or o.data.energy; o['full'] = e; k = lambda m, p: math.sin(2 * math.pi * m * u + i * 1.7 + p); o.data.energy = e * (1 + .06 * k(5, 0) + .05 * k(11, 1) + .03 * k(23, 2) - .12 * max(0, k(2, 3)) ** 16)


def wake(n, x, y, h):
    """What a boat under sail leaves behind it on the water h: two low swells that open from the bow, and between them a lane where the ripples are pressed flat. Nothing is there until wake_at() says where the boat is."""
    v = {}
    for k in ('x', 'y', 'c', 's', 'on'): q = n.N.new('ShaderNodeValue'); q.name = 'wake_' + k; q.outputs[0].default_value = 0.; v[k] = q.outputs[0]
    M = n.math; dx, dy = M('SUBTRACT', x, v['x']), M('SUBTRACT', y, v['y']); lx = M('ADD', M('MULTIPLY', dx, v['c']), M('MULTIPLY', dy, v['s'])); ly = M('ABSOLUTE', M('SUBTRACT', M('MULTIPLY', dy, v['c']), M('MULTIPLY', dx, v['s']))); d = M('SUBTRACT', 6.5, lx)
    live = M('MULTIPLY', v['on'], M('MULTIPLY', n.step(0., 4., d), M('EXPONENT', M('MULTIPLY', d, -1 / 26.)))); bell = lambda q: M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -1.))
    arm = bell(M('DIVIDE', M('SUBTRACT', ly, M('MULTIPLY', d, .30)), M('ADD', .55, M('MULTIPLY', d, .035)))); lane = M('MULTIPLY', live, bell(M('DIVIDE', ly, M('ADD', 1.3, M('MULTIPLY', d, .10)))))
    swell = M('MULTIPLY', M('MULTIPLY', live, arm), M('ADD', .075, M('MULTIPLY', .03, M('SINE', M('MULTIPLY', d, 1.7))))); return M('ADD', M('MULTIPLY', h, M('SUBTRACT', 1., M('MULTIPLY', lane, .8))), swell)


def wake_at(x, y, turn, on=1.):
    for m in bpy.data.materials:
        if m.use_nodes:
            for q in m.node_tree.nodes:
                if q.name.startswith('wake_'): q.outputs[0].default_value = dict(x=x, y=y, c=math.cos(turn), s=math.sin(turn), on=on)[q.name[5:].split('.')[0]]


def river_water():
    """A slow silty river in the evening air: waves of a few metres, ripples and the finest shiver on top, glassy lanes between, greener in the depth, brown where the mud is stirred along the bank."""
    o = water(RIVER, '#0d1712', 1., .03); m = o.data.materials[0]; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); p = n.node('NewGeometry', 0); x, y, z = n.xyz(p); lane = n.step(.40, .62, n.noise(n.comb(n.math('MULTIPLY', x, .010), n.math('MULTIPLY', y, .035), 0.), 1., 4, .55, .8)); f = lambda k, dx, a: flowing(n, lambda t: n.node('TexNoise', 0, dict(noise_dimensions='4D'), Vector=n.comb(n.math('MULTIPLY', n.math('ADD', x, n.math('MULTIPLY', t, .30)), k * dx), n.math('MULTIPLY', n.math('SUBTRACT', y, n.math('MULTIPLY', t, .26)), k), k * 7.), W=n.math('MULTIPLY', t, .16 * k ** .5), Scale=1., Detail=3., Roughness=.55, Distortion=a))
    h = n.math('ADD', n.math('MULTIPLY', f(.30, .55, .5), .16), n.math('MULTIPLY', n.math('ADD', .25, lane), n.math('ADD', n.math('MULTIPLY', f(1.5, .6, .6), .060), n.math('MULTIPLY', f(6., .7, .3), .011)))); h = wake(n, x, y, h); q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = 1.; q.inputs['Strength'].default_value = 1.; n.put(q.inputs['Height'], h); n.L.new(q.outputs[0], b.inputs['Normal']); n.put(b.inputs['Roughness'], n.math('ADD', .02, n.math('ADD', n.math('MULTIPLY', lane, .05), n.math('MULTIPLY', n.step(150., 900., n.vec('LENGTH', p)), .16))))
    silt = n.mix(n.noise(p, .02, 4), '#39412c', '#5a4d34'); u = next(q for q in n.N if q.type == 'OUTPUT_MATERIAL'); mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .22; n.L.new(b.outputs[0], mx.inputs[1]); n.L.new(n.node('BsdfDiffuse', 0, None, Color=silt), mx.inputs[2]); n.L.new(mx.outputs[0], u.inputs[0])


def fetch(name):
    """Folder that holds this figure of opening_cast.py; one that is nowhere is made now, in a process of its own."""
    c = next((c for c in CASTS if os.path.exists(os.path.join(c, name + '.blend'))), None)
    if not c:                                              # made aside and moved into place, so that several processes may want it at once
        import subprocess, shutil; c = CASTS[0]; aside = os.path.join(c, 'p%d' % os.getpid()); os.makedirs(aside, exist_ok=True); a, _, b = name.partition('_'); subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opening_cast.py'), aside, 'flag:' + b if a == 'flag' else a + ':' + b.replace('_', ':')], check=True, stdout=subprocess.DEVNULL); os.replace(os.path.join(aside, name + '.blend'), os.path.join(c, name + '.blend')); shutil.rmtree(aside)
    return c


def bake(name, at, k, turn, colour='#b3221a'):
    a = cast.load(fetch(name), name); o = a.copy(); bpy.context.scene.collection.objects.link(o); o.location = at; o.scale = (k,) * 3; o.rotation_euler = (0, 0, R(turn)); o.color = (*lin(colour), 1); return o


def city(night=0.):
    """The town, the fort and the river front (city.py), people on roofs and steps, trees in the yards, boats, smoke."""
    import city as TOWN; ppl, trees = TOWN.build(height, CITY, CR, RIVER, COURSE, WIDE, edge_of, noisy, sm, night, float(os.environ.get('LOD', 1))); g = random.Random(9); lf = bpy.data.materials.get('leaf') or leafage('leaf', '#3f5a2a', '#8a9a3a'); K_ = [crown('round', 11 + i, 4200, .40, lf) for i in range(2)] + [crown('wide', 15, 4600, .42, lf), crown('tall', 16, 2600, .36, lf)]
    for x, y, z, k in trees: grove(K_, [(x, y, z)], g.randrange(10 ** 6), (k * .9, k * 1.1))
    clear = [q() if callable(q) else q for q in CLEAR]
    for x, y, z in ppl:
        if any(math.hypot(x - a, y - b) < 70 for a, b, _ in clear): continue      # near the eye stand people of their own (landing.py)
        bake(g.choice(FOLK), (x, y, z + .02), g.uniform(.98, 1.12) * MAN, g.uniform(-60, 90), g.choice(('#8c2f24', '#b98a35', '#c9c0aa', '#4f6678', '#7a5a3a', '#d2c8b2')))      # seen from behind or from the side
    boats(); smoke(); hearths(g.sample([q for q in ppl if q[2] < RIVER + 60], min(len(ppl), 16)))


FOLK = ('villager_idle_0', 'villager_walk_1', 'villager_walk_5', 'villagerw_idle_0', 'villagerw_walk_2', 'villagerw_walk_6')
MAN = 1.33                                         # scale that makes a figure of the game 1.7 m tall


LOWERED = __name__ == '__main__' or bool(os.environ.get('LOWERED'))      # a furled sail lies with its yard along the boat: up on the mast the two make a cross. The film imports this file: LOWERED=1 there, when its river is drawn anew
def boat(x, y, L, turn, seed, sail=False, tent=False, crew=2, rope=None):
    """A planked river boat: strakes that overlap, ribs, thwarts, a deck of bamboo, oars, jars and bales; a furled or set sail; a rope to the shore."""
    g = random.Random(seed); j = joint(None, (x, y, RIVER + g.uniform(-.05, .05))); j.rotation_euler = (R(g.uniform(-2, 2)), R(g.uniform(-1, 1)), R(turn)); BOATS.append(j); wood, cloth_, straw, ropem = surf_wood(), leafage('sail', '#a89a80', '#a08a68'), simple('straw', '#8f7a4c', .95), simple('rope', '#8a7452', .95); U = np.linspace(-1, 1, 29); B = L * g.uniform(.10, .13)
    half = lambda u: B * (1 - abs(u) ** 2.4) ** .8 + .04; keel = lambda u: -.30 + .22 * L * .10 * abs(u) ** 3 * 4; rim = lambda u: .38 + .055 * L * abs(u) ** 2.6 + .05 * L * max(0, -u) ** 4; n = 6; V, F, C = [], [], []; tone_ = g.choice(((.20, .13, .085), (.27, .18, .115), (.13, .15, .15), (.24, .13, .09)))
    for side in (-1, 1):
        for k in range(n):                                             # one strake after the other, each a little proud of the one below
            c = tuple(q * g.uniform(.75, 1.2) for q in tone_) if k < n - 1 else tuple(q * 1.5 for q in tone_); b = len(V)
            for u in U:
                for e, o in ((k / n, .035), ((k + 1.08) / n, 0.)): a = min(e, 1.) * math.pi / 2; V.append((u * L / 2 * (1 + .04 * e), side * (half(u) * math.sin(a) ** .8 + o), keel(u) + (rim(u) - keel(u)) * (1 - math.cos(a)))); C.append(c)
            F += [(b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1) if side < 0 else (b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2, b + 2 * i) for i in range(len(U) - 1)]
        b = len(V)                                                     # gunwale
        for u in U: w = half(u); z = rim(u); V += [(u * L / 2 * 1.04, side * (w + .05), z), (u * L / 2 * 1.04, side * (w + .05), z + .07), (u * L / 2 * 1.04, side * (w - .07), z + .07), (u * L / 2 * 1.04, side * (w - .07), z)]; C += [tuple(q * 1.35 for q in tone_)] * 4
        F += [(b + 4 * i + a, b + 4 * i + a + 1, b + 4 * i + a + 5, b + 4 * i + a + 4) for i in range(len(U) - 1) for a in range(3)]
    mesh(V, F, wood, j, cols=C)
    for u in np.arange(-.75, .8, g.uniform(.2, .3)): w = half(u); bar_((u * L / 2, 0, rim(u) - .10), (.22, 2 * w, .05), wood, j, tone_)
    if g.random() < .8: bar_((-.62 * L / 2, 0, rim(-.62) - .02), (L * .17, 2 * half(-.62) * .9, .05), straw, j, None)
    for _ in range(g.randint(1, 3)): s_ = g.choice((-1, 1)); a = g.uniform(-.3, .4) * L; z = rim(.3); rod((a, s_ * half(2 * a / L) * .6, z), (a + g.uniform(1.8, 3.), s_ * (half(2 * a / L) + g.uniform(-.1, .9)), z + g.uniform(-.25, .25)), .035, wood, j)
    rod((-L * .46, 0, rim(-.92) + .9), (-L * .60, .25, -.5), .055, wood, j)
    for _ in range(g.randint(2, 7)): u = g.uniform(-.55, .6); r = g.uniform(.13, .26); ball(r, simple('jar%d' % g.randrange(3), g.choice(('#7d4329', '#96583a', '#5d3a2a')), .75), j, (u * L / 2, g.uniform(-.6, .6) * half(u), rim(u) - .12 + r), (1, 1, g.uniform(.8, 1.2)), seg=12)
    for _ in range(g.randint(0, 3)): u = g.uniform(-.4, .4); ball(.34, simple('bale', '#8b7a58', 1.), j, (u * L / 2, 0, rim(u) + .14), (1.3, .9, .62), seg=12)
    if tent:                                                           # a mat roof on bent hoops
        a0, a1 = -.22 * L, .20 * L; N_, M_ = 14, 12; P = [((a0 + (a1 - a0) * i / N_) , (half(0) + .06) * math.cos(math.pi * k / M_), rim(0) + (1.25 + .05 * math.sin(i * 2.1)) * math.sin(math.pi * k / M_) ** .8) for i in range(N_ + 1) for k in range(M_ + 1)]; mesh(P, [(i * 13 + k, i * 13 + k + 1, i * 13 + k + 14, i * 13 + k + 13) for i in range(N_) for k in range(M_)], straw, j)
        for i in range(0, N_ + 1, 3): tube([(q[0], q[1] * 1.02, q[2] + .02) for q in P[i * 13:i * 13 + 13]], [.03] * 13, wood, j)
    if sail is not False:
        h = L * .72; m = L * .06; rod((m, 0, 0), (m, 0, h * 1.06), .085, wood, j); [rod((m, 0, h), (u * L, v * half(2 * u), rim(2 * u)), .014, ropem, j) for u, v in ((-.46, 0), (.47, 0), (-.05, 1), (-.05, -1), (.16, 1), (.16, -1))]
        low = LOWERED and not sail; ya, yb = ((m + .12, -L * .24, h * .95), (m + .12, L * .24, h * .95)) if not low else ((-L * .33, .10, rim(-.66) + (.55 if not tent else 1.15)), (L * .15, .22, rim(.30) + (.95 if not tent else 1.45))); rod(ya, yb, .06, wood, j)
        if sail:                                                       # patched cloth, bellied, with seams
            NU, NV = 24, 20; P, K = [], []
            for v in np.linspace(0, 1, NV + 1):
                for u in np.linspace(0, 1, NU + 1): P.append((m + .12 + L * (.13 * math.sin(math.pi * min(1, v * 1.02)) * (1 - (2 * u - 1) ** 2 * .7) + .006 * math.sin(u * 40 + v * 3) * (1 - v)), (u - .5) * L * (.44 + .10 * (1 - v)), h * (.16 + .79 * v) + .02 * L * (2 * u - 1) ** 2 * (1 - v))); K.append((int(u * 7.99), int(v * 4.99)))
            tones = {}; mesh(P, [(i * (NU + 1) + k, i * (NU + 1) + k + 1, i * (NU + 1) + k + NU + 2, i * (NU + 1) + k + NU + 1) for i in range(NV) for k in range(NU)], cloth_, j, cols=[tuple(q * tones.setdefault(k, g.uniform(.62, 1.02)) for q in (1, .96, .88)) for k in K])
        elif low: tube([tuple(Vector(yb).lerp(Vector(ya), i / 16) + Vector((0, 0, .10 + .03 * math.sin(i * 1.9)))) for i in range(17)], [.05 + .11 * math.sin(math.pi * i / 16) * (1 + .25 * math.sin(i * 2.7)) for i in range(17)], cloth_, j)
        else: tube([(m + .15, L * (.24 - .48 * i / 16), h * .95 - .16 - .05 * math.sin(i * 1.9)) for i in range(17)], [.05 + .11 * math.sin(math.pi * i / 16) * (1 + .25 * math.sin(i * 2.7)) for i in range(17)], cloth_, j)
    for i in range(crew): u = (-.72, .3, .05, -.35)[i % 4]; q = Vector((u * L / 2, g.uniform(-.2, .2), rim(u) - .1)); q.rotate(j.rotation_euler); bake(g.choice(FOLK), tuple(q + j.location), g.uniform(.98, 1.1) * MAN, g.uniform(-60, 90), g.choice(('#8c2f24', '#b98a35', '#c9c0aa', '#4f6678')))
    if rope:
        q = Vector((L / 2, 0, rim(1))); q.rotate(j.rotation_euler); a, b = q + j.location, Vector(rope); tube([tuple(a.lerp(b, t) - Vector((0, 0, .5 * math.sin(math.pi * t)))) for t in np.linspace(0, 1, 9)], [.02] * 9, ropem)


def bar_(at, size, m, j, tone_=None):
    x, y, z = at; a, b, c = (q / 2 for q in size); mesh([(x + i * a, y + k * b, z + l * c) for l in (-1, 1) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, j, cols=[tuple(q * .9 for q in tone_)] * 8 if tone_ else None)


def surf_wood():
    m = bpy.data.materials.get('boatwood')
    if m: return m
    m = bpy.data.materials.new('boatwood'); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); o = n.node('TexCoord', 3); x, y, z = n.xyz(o); f = n.noise(n.comb(n.math('MULTIPLY', x, .5), n.math('MULTIPLY', y, 7.), n.math('MULTIPLY', z, 7.)), 2.2, 6, .65); wet = n.step(.55, .02, z)
    c = n.vec('SCALE', n.node('Attribute', 0, dict(attribute_name='col')), k=n.math('ADD', .45, n.math('MULTIPLY', f, 1.15))); n.put(b.inputs['Base Color'], n.mix(n.math('MULTIPLY', wet, .7), c, '#120f0b')); n.put(b.inputs['Roughness'], n.math('SUBTRACT', .82, n.math('MULTIPLY', wet, .45))); return m


MOVERS = []                                         # functions of the share of the round that move people and what they hold
CLEAR = []                                          # places (x, y, reach) where no boat may lie; may hold functions that give them once the town stands


def boats():
    """Boats lying with their bows on the water stairs, some in twos and threes, and a few under way."""
    no = [q() if callable(q) else q for q in CLEAR]; free = lambda x, y: all(math.hypot(x - a, y - b) > c for a, b, c in no); g = random.Random(3); T = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(COURSE[:, :2], axis=0).T))]); at = lambda t: np.array([np.interp(t, T, COURSE[:, 0]), np.interp(t, T, COURSE[:, 1])]); t = T[np.argmin(np.abs(COURSE[:, 1] - 300) + 1e3 * (COURSE[:, 0] > 120))] + 5; end = t + 320; k = 0
    while t < end:
        for _ in range(g.choice((1, 1, 2, 3))):
            p, q = at(t), at(t + 1); d = (q - p) / np.hypot(*(q - p)); nrm = np.array((d[1], -d[0])); L = g.uniform(6.5, 13); a = p + nrm * (WIDE - 3.4 - L * .5 + g.uniform(-1, .6)); free(a[0], a[1]) and boat(a[0], a[1], L, math.degrees(math.atan2(nrm[1], nrm[0])) + g.uniform(-22, 22), 50 + k, None if L > 9 and g.random() < .5 else False, g.random() < .35, g.choice((0, 1, 1, 2)), (*(p + nrm * (WIDE + 1.) + d * g.uniform(-2, 2)), RIVER + 1.)); t += g.uniform(2.6, 4.2); k += 1
        t += g.uniform(5, 26)
    for i, (x, y, L, turn, sl, tn, cr) in enumerate(((-104, 352, 13, 140, None, False, 3), (-196, 452, 12, 120, None, True, 2), (-8, 326, 9, 25, False, False, 2), (-292, 530, 12, 135, None, True, 2), (-96, 402, 9, 118, False, True, 2), (-390, 640, 14, 110, None, False, 0), (-560, 860, 20, 130, True, False, 0), (52, 296, 10, 200, None, True, 2), (-190, 500, 9, 60, False, False, 0), (-405, 700, 16, 100, True, False, 0))): free(x, y) and boat(x, y, L, turn, 20 + i, sl, tn, cr)


def veil(name, col, dens, scale=3., strength=1., soft=.5):
    """Flat card of smoke or dust: noise fading to nothing at its edges."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); uv = n.node('TexCoord', 'Generated'); x, y, z = n.xyz(uv); e = n.math('MULTIPLY', n.math('MULTIPLY', n.math('MULTIPLY', x, n.math('SUBTRACT', 1., x)), 4.), n.math('MULTIPLY', n.math('MULTIPLY', z, n.math('SUBTRACT', 1., z)), 4.))
    a = n.math('MULTIPLY', n.math('MULTIPLY', n.math('POWER', e, soft + .6), n.step(.28, .72, flowing(n, lambda t: n.noise(n.vec('MULTIPLY', n.vec('SUBTRACT', n.node('NewGeometry', 0), n.comb(n.math('MULTIPLY', t, .35), 0., n.math('MULTIPLY', t, 1.1))), (1. / scale,) * 3), 1., 5, .55, .6)))), dens); mx = n.N.new('ShaderNodeMixShader'); n.put(mx.inputs[0], a); n.L.new(n.node('BsdfTransparent', 0), mx.inputs[1]); n.L.new(n.node('Emission', 0, None, Color=lin4(col), Strength=strength), mx.inputs[2]); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(mx.outputs[0], o.inputs[0]); m['aired'] = 1; return m


def card(x, y, z, w, h, m):
    a = math.atan2(-x, y); c, s = math.cos(a), math.sin(a); o = mesh([(-w / 2 * c, -w / 2 * s, 0), (w / 2 * c, w / 2 * s, 0), (w / 2 * c, w / 2 * s, h), (-w / 2 * c, -w / 2 * s, h)], [(0, 1, 2, 3)], m, None, (x, y, z)); o.visible_shadow = False; o.visible_diffuse = False; return o


def hearths(places, seed=4):
    """Thin smoke of cooking fires over a few yards and roofs."""
    if os.environ.get('STILL'): return
    g = random.Random(seed); m = veil('smoke_thin', '#b4b6bc', .16, 3.2, 1.)
    for x, y, z in places: card(x, y, z, g.uniform(5, 9), g.uniform(12, 22), m)


def smoke():
    m = veil('smoke', '#b9b8ba', .13, 9., 1.); g = random.Random(5); P = ((66, 462, -40, 30), (118, 430, -44, 26), (180, 440, -36, 34), (232, 452, -40, 26), (275, 500, -40, 30), (-330, 640, -60, 60), (-120, 980, -60, 80), (-420, 860, -60, 80)); ANCHOR['smoke'] += P
    if os.environ.get('STILL'): return                  # the game draws the smoke itself
    for x, y, z, h in P:
        for k in range(5): card(x + k * 5 + k * k * 1.6, y - k, z + h * .16 * k, 9 + k * 7, h * .36, m)


# ------------------------------------------------------------------ the march on the road below
def road():
    if os.environ.get('MARCH'): import start_march; return start_march.road()      # the army on its way, picture by picture
    at = lambda s: (lambda i, f: (ROAD[i] * (1 - f) + ROAD[i + 1] * f, math.degrees(math.atan2(*(ROAD[i + 1] - ROAD[i])[[1, 0]]))))(int(s), s % 1); k = 1.35
    def put(name, s, side=0., size=1., col='#a81f16'): p, a = at(s); q = R(a + 90); bake(name, (p[0] + side * math.cos(q), p[1] + side * math.sin(q), p[2] - .05), k * size, a, col)
    # ROAD has 30 steps between its points: number 60 is at x 48
    for i, s in enumerate((52, 66, 81)): put(('warelephant_walk_2', 'warelephant_walk_6', 'elephant_walk_2')[i % 3], s, (.3, -.3, 0)[i], 1.32, ('#a81f16', '#c8791c', '#a81f16')[i])
    for i, s in enumerate((57.5, 59.6, 72.2, 74.4, 87.5, 90, 45, 42.4)): put(('rajput_walk_2', 'rajput_walk_5')[i % 2], s, (1.2, -1.1)[i % 2], 1.05)
    F_ = ('spearman_walk_0', 'spearman_walk_2', 'spearman_walk_4', 'spearman_walk_6', 'guardsman_walk_2', 'guardsman_walk_6', 'swordsman_walk_3'); g = random.Random(2)
    for i, s in enumerate(np.arange(20, 132, 1.15)):
        if any(abs(s - q) < 2.2 for q in (52, 66, 81)) or any(abs(s - q) < 1. for q in (57.5, 59.6, 72.2, 74.4, 87.5, 90, 45, 42.4)): continue
        for sd in (-1.7, 1.7): put(g.choice(F_), s + g.uniform(-.2, .2), sd + g.uniform(-.3, .3), 1.12)
    for s, f in ((49, 'mewar'), (63.5, 'chauhan'), (77, 'mewar'), (94, 'maratha'), (106, 'mewar')):
        p, a = at(s); o = bake('flag_' + f, (p[0], p[1] + 1.2, p[2] + 5.2), 1.55, 205, '#b3221a'); rod((p[0], p[1] + 1.2, p[2]), (p[0], p[1] + 1.2, p[2] + 6.4), .06, simple('pole', '#4a2e1c'))
    m = veil('dust', '#e8b27a', .42, 5., 1.15)
    for s in range(24, 128, 5): p, a = at(s); card(p[0] + 2, p[1] + 3.5, p[2] - .6, 15, 5.5 + 2.4 * math.sin(s), m)


# ------------------------------------------------------------------ carved stone near the eye
def stamp(s, x, y, r, fn):
    """Cuts one ornament on a small piece of the slab, so that a large slab stays quick: fn(piece, x, y) with the place inside the piece."""
    i0, i1, j0, j1 = max(0, int((x + s.m - r) * K)), min(s.nx, int((x + s.m + r) * K) + 1), max(0, int((y - r) * K)), min(s.ny, int((y + r) * K) + 1)
    if i1 <= i0 or j1 <= j0: return
    q = (slice(j0, j1), slice(i0, i1)); w = Slab.__new__(Slab); w.m = w.tile = 0; w.nx, w.ny = i1 - i0, j1 - j0; w.y, w.x = np.mgrid[0:w.ny, 0:w.nx] / K; w.H, w.C, w.A = s.H[q].copy(), s.C[q].copy(), s.A[q]; fn(w, x + s.m - i0 / K, y - j0 / K); s.H[q], s.C[q] = w.H, w.C


def lotus(s, x, y, r, z=0., n=12, h=6.): stamp(s, x, y, r * 1.06, lambda w, a, b: w.lotus(a, b, r, z, n, h))
def leafy(s, x, y, ang, l, w, h=3., z=0., curl=0.): stamp(s, x, y, l * 1.15 + abs(curl), lambda q, a, b: q.leafy(a, b, ang, l, w, h, z, curl))
def bead(s, x, y, r, h, z=0.): stamp(s, x, y, r * 1.2, lambda w, a, b: w.lay(w.disc(a, b, r), h, r, z))


def pack(s, free, z, rmax=15, rmin=4.5, seed=1, tile=0):
    """hall.pack for large slabs: lotuses where there is room, buds and leaves in what is left."""
    k = 4; f = np.pad(free, 1)[1:-1, 1:-1][::k, ::k]; X, Y = s.x[::k, ::k], s.y[::k, ::k]; d = nd.distance_transform_edt(np.pad(f, 1))[1:-1, 1:-1] / K * k; g = random.Random(seed)
    for n in range(1, 1500):
        j, i = np.unravel_index(np.argmax(d), d.shape); r = min(float(d[j, i]), rmax)
        if r < rmin: break
        x, y, q = X[j, i], Y[j, i], g.random(); a = g.uniform(0, 360); c = g.uniform(-3, 3)
        for ox in ((-tile, 0, tile) if tile else (0,)):
            u = x + ox
            if r > 8 and q < .6: lotus(s, u, y, r * .98, z, 9 + n % 4, 7)
            elif r > 6.5 and q < .85: [leafy(s, u, y + r * .8, 90 + b, r * 1.9, r * .9, 5, z + e, .1 * b) for b, e in ((52, 0), (-52, 0), (26, 1), (-26, 1), (0, 2))]
            else: leafy(s, u - math.cos(R(a)) * r * 1.25, y + math.sin(R(a)) * r * 1.25, a, r * 2.5, r * 1.25, 5, z, c)
            d = np.minimum(d, np.maximum(0, np.hypot(X - u, Y - y) - r * .97))


def drip(s, y0, y1, step=16, z=0.):
    """Row of petals hanging with their tips down, a smaller one between each pair."""
    for i in range(-1, int(s.w / step) + 2): x = (i + .5) * step; leafy(s, x + step / 2, y0 - 2, -90, (y1 - y0) * .92, step * .7, 3, z - 3)
    for i in range(-1, int(s.w / step) + 2):
        x = (i + .5) * step; L = y1 - y0
        def one(w, a, b): b -= L / 2; P = w.poly([(a - step * .46, b - 3), (a + step * .46, b - 3), (a + step * .47, b + L * .5), (a + step * .2, b + L - 3), (a, b + L), (a - step * .2, b + L - 3), (a - step * .47, b + L * .5)]); w.lay(P, 5, 5, z - 1); w.cut(w.poly([(a - step * .22, b), (a + step * .22, b), (a + step * .2, b + L * .42), (a, b + L - 6), (a - step * .2, b + L * .42)]), 2, 2)
        stamp(s, x, y0 + L / 2, max(step, L) * .75, one)


class Kept: pass
def kept(name, make):
    """Carvings take a while: each is worked out once and kept in <outdir>/keep. FRESH=1 cuts them anew."""
    d = KEEP; os.makedirs(d, exist_ok=True); f = os.path.join(d, name + ('_tall' if TALL else '') + '.npz')
    if not os.path.exists(f) or os.environ.get('FRESH'):
        s = make(); extra = None
        if isinstance(s, tuple): s, extra = s
        np.savez(f + '.%d.npz' % os.getpid(), x=s.x[0].astype(np.float32), y=s.y[:, 0].astype(np.float32), H=s.H.astype(np.float32), C=(np.clip(s.C, 0, 1) * s.expo).astype(np.float16), A=s.A, extra=np.array([]) if extra is None else extra, wh=(s.w, s.h)); os.replace(f + '.%d.npz' % os.getpid(), f)
    z = np.load(f); k = Kept(); k.H, k.C, k.A, k.extra, k.expo = z['H'], z['C'], z['A'], z['extra'], 1.; k.x, k.y = np.meshgrid(z['x'], z['y']); k.w, k.h = (int(q) for q in z['wh']); return k


def sand(C, k=.34):
    """The red of the game's carved wall drawn a little towards warm buff sandstone."""
    L_ = C @ np.array((.35, .5, .15)); return np.clip(C * (1 - k) + L_[..., None] * np.array((1.38, .98, .66)) * k, 0, 1)


def carve_on(s, place, m, step=FINE, back=0.):
    """A slab from relief.py as a mesh in the world: place(u, v, h) takes picture pixels (v down) and height and returns X, Y, Z."""
    X, Y, Z = place(s.x[::step, ::step], s.y[::step, ::step], s.H[::step, ::step]); return surface(X, Y, Z, m, sand(s.C[::step, ::step] * s.expo * 1.5), keep=s.A[::step, ::step])


def pillar_slab(h, w=768):
    """The skin of a pillar unrolled, h by w picture pixels: capital with hanging petals, plain fluted shaft between two carved bands, a bulb of tall petals, a square foot."""
    s = Slab(w, h, w, 0, 61, 0.); y = s.y; pr = np.zeros(h * K)          # pr: how far each height stands out from the shaft
    Y = np.arange(h * K) / K; b = h - 250.
    pr += 46 * smooth((70 - Y) / 70.) ** 1.2 + 10 * ((Y > 84) & (Y < 100)); bulb = np.clip((Y - (b + 6)) / 150., 0, 1); pr += 40 * np.sin(np.pi * bulb ** .8) * (Y > b) * (Y < b + 160); pr += 40 * (Y >= b + 160); pr -= 6 * (Y - 100).clip(0) / h * -1
    drip(s, 8, 74, 48, 0); s.lay((y > 84) & (y < 99), 7, 7, 2)
    for i in range(-1, 33): bead(s, i * 24 + 12, 112, 9.5, 8, 1)
    s.lay((y > 124) & (y < 134), 5, 5, 1); band = (y > 138) & (y < 214); s.flat(band, -5)
    for i in range(8): lotus(s, (i + .5) * 96, 176, 34, -5, 12, 9); [leafy(s, (i + 1) * 96, 176, a, 30, 13, 5, -4) for a in (90, -90)]
    s.lay((y > 216) & (y < 226), 5, 5, 1); fl = (y > 236) & (y < b - 100); u = (s.x / 48.) % 1; s.H = np.where(fl, 7 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - 3, s.H)
    s.lay((y > b - 94) & (y < b - 84), 5, 5, 1); s.flat((y > b - 82) & (y < b - 14), -5)
    for i in range(-1, 9):
        X = i * 96
        for a, q in ((-1, 0), (1, 0)): leafy(s, X + 48, b - 20, 90 + a * 34, 58, 20, 6, -5, a * 6)
        leafy(s, X + 48, b - 18, 90, 62, 22, 8, -4); lotus(s, X, b - 46, 19, -5, 10, 7)
    s.lay((y > b - 12) & (y < b), 7, 6, 2)
    for i in range(-1, 17): leafy(s, i * 48 + 24, b + 158, 90, 150, 46, 9, -2)
    for i in range(-1, 17): leafy(s, i * 48, b + 160, 90, 128, 50, 10, 2)
    s.lay((y > b + 158) & (y < b + 176), 9, 8, 4); s.lay((y > b + 182) & (y < b + 194), 6, 6, 4); pack(s, (y > b + 200) & (y < h - 14), 0, 24, 6, 7, w)
    chisel(s, .4); dress(s, 4, paint=.0, gild=.0, amp=.4); return s, pr


def pillar_pair(m):
    top = ZB + .10; px = 300.; h = int(top * px); s = kept('pillar', lambda: pillar_slab(h)); pr = s.extra; r0 = .335
    def place(u, v, hh):
        a = u / 768 * 2 * math.pi + .2; q = pr[np.clip((v[:, :1] * K).astype(int), 0, len(pr) - 1)]; r = r0 + (hh + q) / px; foot = v > h - 90; c, d = np.cos(a), np.sin(a); sq = np.where(foot, .92 / np.maximum(np.abs(c), np.abs(d)), 1.); sq = np.minimum(sq, 1.24); return r * c * sq, r * d * sq, top - v / px
    x, y, z = place(s.x[::FINE, ::FINE], s.y[::FINE, ::FINE], s.H[::FINE, ::FINE])
    # close the seam
    x, y, z, c = (np.concatenate([q, q[:, :1]], 1) for q in (x, y, z, np.clip(s.C[::FINE, ::FINE] * s.expo * 1.5, 0, 1))); o = surface(x, y, z, m, c); o.location = (-PX, PY, 0); q = o.copy(); q.location = (PX, PY, 0); q.rotation_euler = (0, 0, 2.2); bpy.context.scene.collection.objects.link(q)


def foil(half, z0, z1, n=9, even=.80, swell=.30):
    """Edge of a cusped arch from left to right: half its width, springing height, crown height, number of lobes."""
    P = []; C = [];
    for k in range(n + 1): a = math.pi * (1 - k / n); e = .62; C.append((half * math.copysign(abs(math.cos(a)) ** even, math.cos(a)), z0 + (z1 - z0) * abs(math.sin(a)) ** e))
    for (x0, y0), (x1, y1) in zip(C, C[1:]):
        L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for t in np.linspace(0, 1, 15)[:-1]: b = math.sin(math.pi * t) ** .8 * L * swell; P.append((x0 + (x1 - x0) * t + nx * b, y0 + (y1 - y0) * t + ny * b))
    return P + [C[-1]]


def arch(m):
    """The screen between the pillars: one wide cusped arch, its shoulders filled with lotus scrolls, a raised rib along the edge."""
    px = 260.; half = PX - .22; low = ZB - (1.12 if not TALL else 1.05); w, h = int(2 * PX * px), int((ZB - low + .05) * px); E = foil(half, low + .10, ZB - .46, 9, 1.05, .25) if not TALL else foil(half, low + .10, ZB - .30, 7); q = [((x + PX) * px, (ZB + .05 - z) * px) for x, z in E]
    def make():
        s = Slab(w, h, seed=71, z=0.); hole = s.poly([(q[0][0], h + 9), *q, (q[-1][0], h + 9)]); s.A = ~hole; d = nd.distance_transform_edt(~hole) / K; s.lay((d < 15) & ~hole, 9, 6, 0); s.lay((d > 19) & (d < 25), 4, 3, 0)
        fr = (s.y < 12) & ~hole; s.lay(fr, 6, 5, 2); free = (d > 30) & ~hole & (s.y > 17) & (s.x > 24) & (s.x < w - 24); s.flat(free, -7); pack(s, free, -7, 44, 5, 5); chisel(s, .4); dress(s, 4, paint=.25, gild=0., amp=.4); return s
    s = kept('arch', make); y0 = PY - .16
    carve_on(s, lambda u, v, H_: (u / px - PX, y0 - H_ / px, ZB + .05 - v / px), m); T_ = np.array(E); n = len(T_); X = np.stack([T_[:, 0]] * 3); Z = np.stack([T_[:, 1]] * 3); Y = np.stack([np.full(n, y0 + e) for e in (-.040, .16, .34)]); surface(X, Y, Z, bpy.data.materials['near_plain'], np.full((3, n, 3), .8) * np.array(lin('#a08872')) * 1.3)
    X = np.stack([T_[:, 0]] * 2); Z = np.stack([T_[:, 1] + .002, np.full(n, ZB + .05)]); surface(X, np.full((2, n), y0 + .10), Z, bpy.data.materials['near_plain'], np.full((2, n, 3), .8) * np.array(lin('#a08872')))      # the core of the wall: without it the sky shows between the carved face and the underside
    for a in (-1, 1): box(.42, .30, ZB - low + .05, (a * (PX + .10), PY, (ZB + low) / 2), bpy.data.materials['near_plain'])


def beam(m):
    """The lintel that carries the name of the game: plain in the middle, mouldings along its edges, hanging petals below."""
    px = 260.; hb = 1.0 if not TALL else 1.35; L = PX + 2.2; w, h = int(2 * L * px), int(hb * px); 
    def make():
        s = Slab(w, h, seed=75, z=0.); y = s.y; drip(s, h - 44, h - 4, 34, 0); s.lay((y > h - 60) & (y < h - 46), 9, 6, 2)
        for i in range(int(w / 26) + 1): bead(s, i * 26 + 13, h - 72, 9, 8, 1)
        s.lay((y > h - 92) & (y < h - 84), 5, 4, 1); chisel(s, .7); dress(s, 4, paint=0, gild=0, amp=.6); return s
    s = kept('beam', make); y0 = PY - .40; carve_on(s, lambda u, v, H_: (u / px - L, y0 - H_ / px, ZB + hb - v / px), m, FINE * 2 if FINE > 2 else FINE)
    box(2 * L, .75, .02, (0, PY - .02, ZB + .005), bpy.data.materials['near_plain']); box(2 * L + 6, 9, .3, (0, PY - 4.4, ZB + hb + .3), bpy.data.materials['near_plain'])


def jali(w, h, px, seed=0):
    """Pierced stone lattice of eight-pointed stars in a plain frame."""
    s = Slab(w, h, seed=90 + seed, z=0.); f = 26; cell = 44; inn = s.rect(f, f, w - f, h - f); n, m = max(1, round((w - 2 * f) / cell)), max(1, round((h - 2 * f) / cell)); cx, cy = (w - 2 * f) / n, (h - 2 * f) / m; u, v = ((s.x - f) / cx) % 1 - .5, ((s.y - f) / cy) % 1 - .5
    r1, r2 = np.maximum(np.abs(u), np.abs(v)), (np.abs(u) + np.abs(v)) / 1.414; star = np.minimum(r1, r2); hole = inn & ((star < .27) | ((np.hypot(np.abs(u) - .5, np.abs(v) - .5) < .17))); s.A = ~hole; d = nd.distance_transform_edt(~hole) / K; s.lay(~hole & inn, 5, 3.2, -4); s.lay(~inn & s.rect(3, 3, w - 3, h - 3), 6, 5, 1); chisel(s, .3); dress(s, 4, paint=0, gild=0, amp=.3); return s


def rail(m):
    """Balustrade between the pillars: lattice panels, posts with bud finials."""
    px = 300.; h = .46; n = 5 if not TALL else 3; span = 2 * (PX - .36); wp = span / n - .16; s = kept('jali', lambda: jali(int(wp * px), int(h * px), px))
    for k in range(n):
        x0 = -span / 2 + span * (k + .5) / n - wp / 2; carve_on(s, lambda u, v, H_: (u / px + x0, PY + .10 - H_ / px, h + .06 - v / px), m); carve_on(s, lambda u, v, H_: (u / px + x0, PY + .17 + H_ / px, h + .06 - v / px), m)
    q = bpy.data.materials['near_plain']; bv = lambda o, w: (setattr(o.modifiers.new('b', 'BEVEL'), 'width', w), setattr(o.modifiers[-1], 'segments', 3))
    for k in range(n + 1): x = -span / 2 + span * k / n; bv(box(.15, .19, h + .10, (x, PY + .13, (h + .10) / 2), q), .015); loft([(0, .06, .06), (.03, .085, .085), (.06, .05, .05), (.12, .095, .095), (.19, .075, .075), (.26, .012, .012)], q, loc=(x, PY + .13, h + .10), seg=20)
    bv(box(span, .26, .07, (0, PY + .13, h + .10), q), .02); bv(box(span + 1, .5, .10, (0, PY + .13, .03), q), .02)


def floor(m):
    for j in range(9):
        for i in range(-7, 8): o = box(.99, .99, .1, (i + (j % 2) * .5, PY + .2 - j - .5, -.05 + g_.uniform(-.004, .004)), m); b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 2


def buff(m, sat, val, hue):
    """Draws the red of the game's carved stone towards buff and rose sandstone whose paint has faded."""
    n = Nodes(m.node_tree); a = next(q for q in n.N if q.type == 'ATTRIBUTE'); to = [l.to_socket for l in a.outputs[0].links]; h = n.N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; h.inputs['Hue'].default_value = hue; n.L.new(a.outputs[0], h.inputs['Color']); [n.L.new(h.outputs[0], q) for q in to]; return m


def frame():
    m = weathered('near', '#ffffff', '#1c0c08', '#e0a57e', .9, .82, .45, True, 0, .30); weathered('near_plain', '#927a66', '#241812', '#c9b29a', .9, .82, .6, False, 0, .35, 0, .5); f = weathered('near_floor', '#85705f', '#241a14', '#bca894', 1.4, .55, .35, False, 0, .3, .25)
    buff(m, .58, 1.35, .538)
    pillar_pair(m); arch(m); beam(m); rail(m); floor(f)


# ------------------------------------------------------------------ cloth, lamp
def cotton(name, ground, wide, tall, print_='#cdb287', second='#2c3f58', border='#a8873f'):
    """Hand-printed cotton: madder ground, rows of a small flower stamped by hand (never quite in line, the colour now full, now thin), a woven border. Attribute 'col' x: place across, y: place down."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); n.N.clear(); a = n.node('Attribute', 0, dict(attribute_name='col')); u, v, _ = n.xyz(a); M = n.math; X, Y = M('MULTIPLY', u, wide), M('MULTIPLY', v, tall); D = .145
    row = M('FLOOR', M('DIVIDE', Y, D)); xs = M('ADD', M('DIVIDE', X, D), M('MULTIPLY', M('MODULO', row, 2.), .5)); col_ = M('FLOOR', xs); rnd = lambda k: n.node('TexWhiteNoise', 0, dict(noise_dimensions='2D'), Vector=n.comb(M('ADD', col_, k), row, 0.)); fx = M('ADD', M('SUBTRACT', M('FRACT', xs), .5), M('MULTIPLY', M('SUBTRACT', rnd(3.), .5), .07)); fy = M('ADD', M('SUBTRACT', M('FRACT', M('DIVIDE', Y, D)), .42), M('MULTIPLY', M('SUBTRACT', rnd(9.), .5), .07))
    r_ = M('SQRT', M('ADD', M('MULTIPLY', fx, fx), M('MULTIPLY', fy, fy))); th = M('ARCTAN2', fx, fy); petal = M('ADD', .13, M('MULTIPLY', M('ABSOLUTE', M('COSINE', M('MULTIPLY', th, 3.5))), .10)); flower = M('MULTIPLY', n.step(1.04, .94, M('DIVIDE', r_, petal)), n.step(.050, .066, r_)); eye_ = n.step(.052, .040, r_)
    stem = M('MULTIPLY', n.step(.022, .012, M('ABSOLUTE', M('SUBTRACT', fx, M('MULTIPLY', M('SINE', M('MULTIPLY', fy, 9.)), .02)))), M('MULTIPLY', n.step(.16, .20, fy), n.step(.46, .42, fy))); lf = lambda e: n.step(1.05, .95, M('SQRT', M('ADD', M('POWER', M('DIVIDE', M('SUBTRACT', fx, e * .085), .080), 2.), M('POWER', M('DIVIDE', M('SUBTRACT', M('SUBTRACT', fy, .33), M('MULTIPLY', fx, -e * .7)), .034), 2.)))); leaves = M('MAXIMUM', stem, M('MAXIMUM', lf(1), lf(-1)))
    edge = M('MINIMUM', M('MINIMUM', X, M('SUBTRACT', wide, X)), M('SUBTRACT', tall, Y)); B = .115; inb = n.step(B + .002, B - .002, edge); line = lambda c, w: n.step(w + .0015, w - .0015, M('ABSOLUTE', M('SUBTRACT', edge, c))); along = M('ADD', X, Y); zig = M('ABSOLUTE', M('SUBTRACT', M('MULTIPLY', M('FRACT', M('DIVIDE', along, .062)), 2.), 1.)); dia = M('ADD', M('ABSOLUTE', M('DIVIDE', M('SUBTRACT', edge, .060), .026)), zig); weft = M('MAXIMUM', M('MAXIMUM', line(.012, .006), line(.108, .005)), M('MAXIMUM', line(.026, .0025), M('MAXIMUM', line(.095, .0025), M('MAXIMUM', n.step(.52, .46, dia), M('MULTIPLY', n.step(.80, .84, dia), n.step(1.04, 1.0, dia))))))
    thread = M('MAXIMUM', n.noise(n.comb(M('MULTIPLY', X, 45.), M('MULTIPLY', Y, 520.), 0.), 1., 3, .65), n.noise(n.comb(M('MULTIPLY', X, 520.), M('MULTIPLY', Y, 45.), 4.), 1., 3, .65)); cl = n.noise(n.comb(X, Y, 0.), 2.1, 5, .62); thin = M('ADD', .55, M('MULTIPLY', M('MULTIPLY', rnd(5.), n.step(.25, .6, n.noise(n.comb(X, Y, 7.), 60., 3))), .45)); out_ = M('SUBTRACT', 1., inb)
    c = n.mix(M('MULTIPLY', n.step(.40, .74, cl), .38), ground, '#a5745c'); c = n.mix(M('MULTIPLY', M('MULTIPLY', flower, thin), out_), c, print_); c = n.mix(M('MULTIPLY', M('MULTIPLY', M('MAXIMUM', eye_, leaves), thin), out_), c, second); c = n.mix(inb, c, second); c = n.mix(M('MULTIPLY', weft, inb), c, border); c = n.vec('SCALE', c, k=M('ADD', .62, M('ADD', M('MULTIPLY', thread, .38), M('MULTIPLY', cl, .30)))); b = n.N.new('ShaderNodeBsdfPrincipled'); n.put(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .88; b.inputs['Sheen Weight'].default_value = .15; bp = n.N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0008; bp.inputs['Strength'].default_value = .8; n.put(bp.inputs['Height'], M('ADD', thread, M('MULTIPLY', weft, inb))); n.L.new(bp.outputs[0], b.inputs['Normal'])
    mx = n.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .40; n.L.new(b.outputs[0], mx.inputs[1]); n.L.new(n.node('BsdfTranslucent', 0, None, Color=n.vec('SCALE', c, k=1.25)), mx.inputs[2]); o = n.N.new('ShaderNodeOutputMaterial'); n.L.new(mx.outputs[0], o.inputs[0]); return m


def curtain(side=1, wide=1.25, ground='#74261a', tie=.40, seed=2, yo=.55, name='r', loose=.12):
    """A hanging on its rod, drawn to the pillar by a cord: worked out as cloth in drape.py. MOMENT=k of a round of moments for the moving picture."""
    import drape; top = ZB - .085; zt = top * (1 - tie * (1 if not TALL else .9)); k = int(os.environ.get('MOMENTS', 0)); q = drape.hang(KEEP, name + ('_tall' if TALL else '') + ('_%d' % k if k else ''), top=top, wide=wide, tie_z=zt, tie_x=.12 + loose * .6, seed=seed, loose=loose, moments=k); P = q[0]; nv, nu = P.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); X0 = PX + .30
    o = surface(side * (X0 - P[..., 0]), PY - yo + P[..., 1], P[..., 2], cotton('printed_' + name, ground, wide * drape.FULL, top - .04), np.stack([1 - u, v, 0 * u], -1)); b = o.modifiers.new('f', 'SUBSURF'); b.levels = b.render_levels = 1; o.modifiers.new('s', 'SOLIDIFY').thickness = .003; o['moments'] = len(q); cord = brass('cord', '#a8793a', .6); r = P[int(round((top - zt) / (top - .04) * (nv - 1)))]; c, a, w = side * (X0 - r[:, 0].mean()), PY - yo + r[:, 1].mean(), (r[:, 0].max() - r[:, 0].min()) / 2 + .012; d = (r[:, 1].max() - r[:, 1].min()) / 2 + .012
    br = brass('brass', '#b98b45', .3); z_ = top + .045; rod((side * (X0 + .25), PY - yo, z_), (side * (X0 - wide - .10), PY - yo, z_), .016, br, seg=16); ball(.028, br, None, (side * (X0 - wide - .11), PY - yo, z_), seg=16)
    for x_ in drape.rings(wide): tube([(side * (X0 - x_) + .004 * math.sin(x_ * 30), PY - yo + .030 * math.cos(a_), z_ - .014 + .032 * math.sin(a_)) for a_ in np.linspace(0, 6.283, 25)[:-1]], .0035, br, closed=True, seg=7)
    for k in range(3):                                                 # a twisted cord, wound three times and a half
        for tw in (0, math.pi): tube([(c + (w + .006 * math.cos(9 * a_ + tw)) * math.cos(a_), a + (d + .006 * math.sin(9 * a_ + tw)) * math.sin(a_), zt - .02 + .019 * k + .05 * math.sin(a_ + .6) + .006 * math.sin(a_ * 2 + k)) for a_ in np.linspace(0, 6.283, 90)[:-1]], .0062, cord, closed=True, seg=7)
    for k in (0, 1):
        q0 = Vector((c - side * (.02 + .045 * k), a - d - .02, zt - .03)); e = q0 + Vector((side * .01 * k, -.012, -.16 - .09 * k)); tube([q0, q0.lerp(e, .5) + Vector((.006, 0, 0)), e], .0058, cord, seg=8); loft([(0, .009, .009), (-.012, .021, .021), (-.026, .024, .024), (-.040, .016, .016), (-.046, .019, .019)], cord, loc=e, seg=20); g = random.Random(k)
        for _ in range(110): t, f = g.uniform(0, 6.283), g.uniform(.2, 1) ** .5; tube([(e.x + .016 * f * math.cos(t), e.y + .016 * f * math.sin(t), e.z - .044), (e.x + .024 * f * math.cos(t), e.y + .024 * f * math.sin(t), e.z - .10), (e.x + .022 * f * math.cos(t + .1), e.y + .022 * f * math.sin(t + .1), e.z - .185 - g.uniform(0, .012))], .0011, cord, seg=4)
    return o


def drapes(): return curtain(1, 1.28 if not TALL else .95, tie=.42, name='right2', loose=.13), curtain(-1, 1.0 if not TALL else .72, tie=.56, seed=5, name='left2', loose=.17)      # tied at different heights, by hand


def wick(at, h, flame):
    v = []; [v.append((at[0] + math.cos(a) * h * .17 * math.sin(math.pi * t ** .62) ** .9, at[1] + math.sin(a) * h * .17 * math.sin(math.pi * t ** .62) ** .9, at[2] + h * t)) for t in np.linspace(0, 1, 12) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; o = mesh(v, [(i * 12 + k, i * 12 + (k + 1) % 12, i * 12 + 12 + (k + 1) % 12, i * 12 + 12 + k) for i in range(11) for k in range(12)], flame); o.visible_shadow = False; ANCHOR['flames'].append((*at, h)); WICKS.append((o, tuple(at), h)); return o


def lamp(at, k=1.):
    """One hanging lamp of brass, as in the halls of Kerala and Rajasthan: a chain, a turned stem, a shallow dish of oil drawn out into five lips with a cotton wick in each, a bud below."""
    import desk; m = desk.metal('brass_worn', '#b98b45', '#4a3a24', .27, 60.); x, y, z = at; q = lambda r: [(a * k, b * k, b * k) for a, b in r]; flame = bpy.data.materials.new('flame'); flame.use_nodes = True; n = Nodes(flame.node_tree); n.N.clear(); o = n.N.new('ShaderNodeOutputMaterial'); h = n.xyz(n.node('TexCoord', 'Generated'))[2]; n.L.new(n.node('Emission', 0, None, Color=n.ramp(h, [(0, '#5a6cff'), (.16, '#ff8a2a'), (.45, '#ffc060'), (1, '#ff9a38')]), Strength=n.math('ADD', 3., n.math('MULTIPLY', n.step(.05, .5, h), 15.))), o.inputs[0]); flame['aired'] = 1
    loft(q([(-.215, .003), (-.195, .012), (-.17, .026), (-.145, .014), (-.13, .030), (-.115, .018), (-.07, .022)]), m, loc=at, seg=32, sub=4); loft(q([(.02, .035), (.05, .022), (.09, .034), (.115, .018), (.20, .015), (.235, .040), (.25, .044), (.265, .020), (.36, .014), (.39, .030), (.41, .034), (.43, .016), (.46, .024), (.475, .008)]), m, loc=at, seg=32, sub=4)
    nu, R_ = 180, .185; lip = lambda a: max(0., math.cos(5 * (a - .35) / 2)) ** 14 if True else 0; V = []; P = [(-.075, .02, 0), (-.074, .10, .1), (-.055, .155, .5), (-.018, R_, 1.), (-.012, R_ + .005, 1.), (-.014, R_ - .006, .95), (-.040, .150, .45), (-.052, .09, .1), (-.053, .004, 0)]
    pt = lambda a: abs(math.cos(5 * (a - .35) / 2)) ** 26
    for zz, r_, c in P: V += [(x + k * (r_ + .105 * c * pt(a)) * math.cos(a), y + k * (r_ + .105 * c * pt(a)) * math.sin(a), z + k * (zz + .012 * c * pt(a))) for a in np.linspace(0, 2 * math.pi, nu + 1)[:-1]]
    mesh(V, [(i * nu + a, i * nu + (a + 1) % nu, i * nu + nu + (a + 1) % nu, i * nu + nu + a) for i in range(len(P) - 1) for a in range(nu)], m); oil, n, b = desk.principled('oil')
    if n: b.inputs['Base Color'].default_value = lin4('#6b4a12'); b.inputs['Roughness'].default_value = .04; b.inputs['Transmission Weight'].default_value = .6
    loft([(0, .165 * k, .165 * k), (.001, .001, .001)], oil, loc=(x, y, z - .024 * k), seg=48); g = random.Random(6); cot, n, b = desk.principled('wick_burnt')
    if n: b.inputs['Base Color'].default_value = lin4('#1a120c'); b.inputs['Roughness'].default_value = 1.
    for i in range(5):
        a = .35 + i * 2 * math.pi / 5; c, s_ = math.cos(a), math.sin(a); at_ = lambda r_, h: (x + k * r_ * c, y + k * r_ * s_, z + k * h); tube([at_(.08, -.022), at_(.20, -.012), at_(.272, .006), at_(.284, .016)], [.005 * k, .005 * k, .0055 * k, .003 * k], cot)
        if i != 3: wick(at_(.284, .012), k * g.uniform(.060, .088), flame); l = bpy.data.lights.new('lamp', 'POINT'); l.energy = 3.4 * k; l.color = lin('#ffa858'); l.shadow_soft_size = .015; o = bpy.data.objects.new('lamp', l); o.location = at_(.284, .06); bpy.context.scene.collection.objects.link(o)      # one has burnt out
    for i in range(3): a = 1.1 + i * 2.094; tube([(x + k * .17 * math.cos(a), y + k * .17 * math.sin(a), z - .012 * k), (x + k * .10 * math.cos(a), y + k * .10 * math.sin(a), z + .13 * k), (x + k * .035 * math.cos(a), y + k * .035 * math.sin(a), z + .245 * k)], .0045 * k, m, seg=8)
    top = ZB + .02; n_ = int((top - z - .475 * k) / (.050 * k))
    for i in range(n_): c = Vector((x, y, z + .475 * k + (i + .5) * .050 * k)); tube([c + (Vector((math.cos(a) * .017, 0, math.sin(a) * .033)) if i % 2 else Vector((0, math.cos(a) * .017, math.sin(a) * .033))) * k for a in np.linspace(0, 2 * math.pi, 15)[:-1]], .0048 * k, m, closed=True, seg=8)


def lamps(): lamp((1.80, PY - .75, 2.05), .64) if not TALL else lamp((.92, PY - .9, 2.78), 1.1)


# ------------------------------------------------------------------ the table with the map
COAST = [(56, 27), (58.5, 25.6), (61, 25.1), (64, 25.3), (66.6, 25.0), (67.3, 24.3), (68.2, 23.6), (70.2, 22.9), (69, 22.35), (69.6, 21.6), (70.9, 20.75), (72.1, 21.2), (72.4, 22.2), (72.7, 21.3), (72.8, 19.0), (73.3, 17.0), (73.8, 15.4), (74.4, 14.2), (74.8, 12.9), (75.6, 11.5), (76.2, 9.9), (76.9, 8.6), (77.55, 8.08), (78.1, 8.8), (79, 9.3), (79.2, 10.25), (79.85, 10.35), (79.8, 11.9), (80.3, 13.2), (80.1, 15), (80.8, 15.8), (81.8, 16.3), (82.4, 16.8), (83.4, 17.8), (85, 19.3), (86.6, 20.2), (87, 21.4), (88.2, 21.7), (89.5, 21.8), (90.6, 22.4), (91.8, 22.4), (92.3, 20.8), (93.5, 19.6), (94.4, 18), (94.3, 16), (95.5, 15.8), (97, 16.8), (98, 14), (99, 11)]
LANKA = [(80, 9.7), (81.3, 8.5), (81.85, 7.2), (81.2, 6.2), (80.3, 5.95), (79.85, 7.4)]
STREAMS = [[(79, 30.8), (78.2, 29.9), (78.2, 28), (80.3, 26.5), (82, 25.4), (83, 25.3), (85.1, 25.6), (87, 25.3), (88, 24.6), (89.4, 23.8), (90.5, 22.6)], [(78.4, 31), (77.2, 28.8), (78, 27.2), (79.5, 26.2), (81.9, 25.4)], [(79.5, 32.5), (76, 34.5), (74, 35.2), (72.4, 34), (71.4, 32.5), (70.6, 29.4), (68.6, 27.2), (68.3, 25.3), (67.5, 24.1)], [(81.7, 22.7), (79, 23), (76, 22.2), (72.8, 21.7)], [(73.6, 19.9), (76, 19.2), (79.5, 18.8), (81.8, 16.5)], [(73.8, 17.9), (76, 16.4), (78.5, 16.1), (80.9, 15.9)], [(75.5, 12.4), (77.5, 12.2), (79.8, 11.2)], [(94, 28.2), (91.2, 26.2), (89.8, 25.6), (89.8, 23.9)], [(76, 32.2), (74, 31), (71, 29.3)]]


def token(at, name, k, col, turn): o = bake(name, at, k, turn); o.data = o.data.copy(); [setattr(s, 'material', col) for s in o.material_slots]; return o


def apron(w, h):
    """Front of the stone table in the upright picture: hanging leaves, lotus medallions in square frames, a moulded foot."""
    s = Slab(w, h, seed=61, z=0.); y = s.y; s.H = np.where(y < 16, 30., s.H); s.lay((y > 18) & (y < 30), 10, 6, 14); n = max(3, round(w / (h * .62))); p = w / n; drip(s, 32, 62, p / 4, 10); a, b = 74, h - 46
    for i in range(n):
        x = (i + .5) * p; e = np.minimum(p / 2 - 8 - np.abs(s.x - x), np.minimum(y - a, b - y)); s.H = np.where((e > 0) & (e < 12), 14 + 5 * np.sqrt(np.clip(1 - ((e - 6) / 6) ** 2, 0, 1)), s.H); s.H = np.where(e >= 12, -9., s.H); c = (a + b) / 2; q = min(p / 2 - 26, (b - a) / 2 - 18); lotus(s, x, c, q, -6, 16, 13); lotus(s, x, c, q * .45, 4, 8, 9); [leafy(s, x + u * (p / 2 - 22), c + v * ((b - a) / 2 - 14), math.degrees(math.atan2(v, -u)), 26, 14, 8, -6) for u in (-1, 1) for v in (-1, 1)]
    s.lay((y > h - 42) & (y < h - 22), 16, 10, 8); s.H = np.where(y > h - 20, 28., s.H); chisel(s, .6); dress(s, 4, paint=.2, gild=0, amp=.7); return s


def table():
    """The low table: what lies on it is made in desk.py."""
    import desk; X, Y0, Y1, zt, wd = (.62, 2.02, 3.42, .80, 3.7) if not TALL else (.0, 1.75, 3.0, .62, 2.0); box(wd - .5, Y1 - Y0 - .4, zt, (X, (Y0 + Y1) / 2, zt / 2 - .1), bpy.data.materials['near_plain'])
    if TALL: px = 420.; hp = zt - .14; s = kept('apron', lambda: apron(int((wd - .5) * px), int(hp * px))); s.C = s.C * np.array((.62, .50, .43)); carve_on(s, lambda u, v, H_: (X - (wd - .5) / 2 + u / px, Y0 + .185 - H_ / px, zt - .13 - v / px), bpy.data.materials['near'])
    desk.place(noisy, sm, COAST, LANKA, STREAMS, spline, OUT, TALL, X, Y0, Y1, zt, wd, token)
    x0 = X - wd / 2 + (.28 if not TALL else .12)
    dx, dy = (x0 + .23, Y0 + .95) if not TALL else (x0 + .2, Y0 + .30); desk.lamp((dx, dy, zt + .008)); fl = bpy.data.materials.get('flame')
    if fl: wick((dx - .006, dy - .084, zt + .148), .062, fl)
    l = bpy.data.lights.new('diya', 'POINT'); l.energy = 4; l.color = lin('#ffa858'); l.shadow_soft_size = .02; o = bpy.data.objects.new('diya', l); o.location = (dx - .006, dy - .084, zt + .19); bpy.context.scene.collection.objects.link(o)


# ------------------------------------------------------------------ light, and all together
def slant(az, el):
    """The sun of the picture stands in the arch; its light is taken a little from the side, so that the city shows its forms."""
    d = Vector((math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def light():
    """What the open side of the pavilion behind us gives: a little cool sky, a little warmth from lamps out of sight."""
    s = bpy.context.scene
    for at, to, size, e, c in (((-2.2, -1.2, 3.0), (.6, 5, 1.4), 2.4, 60, '#eedcc8'), ((3.4, .4, 2.6), (0, 5, 2.4), 2., 125, '#a5b7d8')):
        l = bpy.data.lights.new('fill', 'AREA'); l.energy, l.size, l.color = e, size, lin(c); o = bpy.data.objects.new('fill', l); s.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False


ORDER = dict(land=land, city=city, road=road, frame=frame, cloth=drapes, lamp=lamps, table=table, menu=lambda: __import__('start_menu').build(), stand=lambda: __import__('start_menu').build('stand'), boards=lambda: __import__('start_menu').build('boards'), menurest=lambda: __import__('start_menu').build('rest'), shield0=lambda: __import__('start_menu').build('0'), shield1=lambda: __import__('start_menu').build('1'))


def view(only=None, build=None):
    t = __import__('time').time(); grand(W, H, int(os.environ.get('SAMPLES', 24)), exposure=float(os.environ.get('EXPOSE', 0)), clear=bool(os.environ.get('ALPHA'))); bpy.context.scene.cycles.max_bounces = int(os.environ.get('BOUNCES', 3)); bpy.context.scene.cycles.diffuse_bounces = 2; eye((0, 0, 1.75), HALF, RISE, W, H); sky(*SUN, 7., '#ffcb98', '#4a78a6', '#a9bac4', '#ecd6b4', '#ffbe78', .50, '#fbe6cc', '#8d99a6', 1., 1.2, 3.); slant(-46, 13)
    for k, f in ORDER.items():
        if not build or k in build: part(k, f); print(k, round(__import__('time').time() - t), 's', flush=True)
    light(); haze(4600., '#9fabbb', '#f0cda2', 220., RIVER, 16., .30, .66, focus=6.)
    if os.environ.get('STILL'): [setattr(o, 'visible_camera', False) for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'flame']      # flames are drawn by the game
    for k, o in PARTS.items():
        if only and k not in only: [setattr(q, 'visible_camera', False) for q in o]


def anchors(path):
    """Writes where on the picture things move, as shares of its width and height: flames (x, y, height), pennants, smoke (x, y, height), the sun and the places where its light lies on the river."""
    import json; asp = W / H; at = lambda x, y, z: (round(.5 + x / y / 2 / HALF, 4), round(RISE - (z - 1.75) / y / 2 / HALF * asp, 4)); a = math.tan(R(SUN[0])); G = []
    for y in np.geomspace(150, 1500, 90):
        d = float(KT.query((a * y, y))[0]); w = WIDE - 6 + 40 * sm(500, 2500, y)
        if d < w: G.append((*at(a * y, y, RIVER), round(math.sqrt(w * w - d * d) / y / 2 / HALF, 4)))
    json.dump(dict(flames=[(*at(*q[:3]), round(q[3] / q[1] / 2 / HALF * asp, 4)) for q in ANCHOR['flames']], pennants=[at(*q) for q in ANCHOR['pennants']], smoke=[(*at(*q[:3]), round(q[3] / q[1] / 2 / HALF * asp, 4)) for q in ANCHOR['smoke']], glitter=G, sun=(round(.5 + a / 2 / HALF, 4), round(RISE - math.tan(R(SUN[1])) / math.cos(R(SUN[0])) / 2 / HALF * asp, 4))), open(path, 'w'))


def chain(w=36):
    """Four links of the brass chain that carries the tablets; repeats from top to bottom. w: picture pixels across."""
    h = w * 2; grand(w, h, 64, clear=True); s = bpy.context.scene; m = brass('brass', '#c8923e', .24)
    for i in range(-1, 6): c = Vector((0, 0, .25 + i * .5)); tube([c + (Vector((math.cos(a) * .27, 0, math.sin(a) * .36)) if i % 2 else Vector((math.cos(a) * .07, math.cos(a) * .25, math.sin(a) * .36))) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .085, m, closed=True, seg=14)
    front(1., 2., h / 100. * 0 + 2.); return h


def front(w, h, span):
    """Level camera from the front on a flat piece w x h, with the warm key light of the menu pieces."""
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = span; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (0, -5, h / 2); o.rotation_euler = (R(90), 0, 0)
    for at, e, col in (((-.8, -1., 1.3), 4., '#ffd3a0'), ((.9, -.6, .2), 1., '#a9bce4')): l = bpy.data.lights.new('key', 'SUN'); l.energy, l.color, l.angle = e, lin(col), R(6); o = bpy.data.objects.new('key', l); s.collection.objects.link(o); o.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler()
    q = bpy.data.worlds.new('q'); s.world = q; q.use_nodes = True; g = next(g for g in q.node_tree.nodes if g.type == 'BACKGROUND'); g.inputs[0].default_value = lin4('#b9a6a0'); g.inputs[1].default_value = .6


DAY = dict(sun=(-84., 15.), power=7., warm='#ffd0a0', sky=('#4f79a8', '#a9bccb', '#dcd3c4', '#ffcf9a', .50, '#f3e6d6', '#8f97a6', .85, 1., 3.), haze=(3900., '#a9b4c0', '#e2cdb0', 60., 18., .35, .74))


DUSK = dict(sun=(-62., 1.5), power=.16, warm='#ffb48a', sky=('#1c2b49', '#56627c', '#b9917c', '#ff9a5c', .55, '#c79c92', '#474d62', .20, 5., 9., .25), haze=(3600., '#5b6478', '#a08478', 60., 14., .6, .20))      # a quarter of an hour after the sun has gone; the eye has opened (exposure)


def moon(az, el, power, colour='#a9bedd'):
    d = Vector((math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))); l = bpy.data.lights.new('moon', 'SUN'); l.energy, l.color, l.angle = power, lin(colour), R(.6); o = bpy.data.objects.new('moon', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def look(name, when, at=None):
    """The city alone, for study: from the place of the start screen with a longer lens, or from (x, y, z, half, rise, turn)."""
    x, y, z, half, rise, turn = at or (0, 0, 1.75, .30, .56, 13.); D = DAY if when == 'day' else DUSK; grand(W, H, int(os.environ.get('SAMPLES', 24)), exposure=0. if when == 'day' else 3.9); s = bpy.context.scene; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; eye((x, y, z), half, rise, W, H); s.camera.rotation_euler = (R(90), 0, R(-turn))
    sky(*D['sun'], D['power'], D['warm'], *D['sky']); when == 'day' or moon(118, 38, .05); land(); city(0. if when == 'day' else .13)
    for m in bpy.data.materials:
        if when != 'day' and m.name.startswith('smoke'): next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[1].default_value = .035
    q = D['haze']; haze(q[0], q[1], q[2], q[3], RIVER, q[4], q[5], q[6], focus=4.); moments(os.path.join(OUT, name)) if MOVE else snap(os.path.join(OUT, name + '.png'))


def tablet(w, h):
    """One plain stone tablet of the menu, w x h picture pixels: a round moulding and two eyes for the chain, nothing on its face."""
    grand(w, h, int(os.environ.get('SAMPLES', 32)), clear=True); s = bpy.context.scene; a, b = w / 2, h / 2; d = Slab(int(a), int(b), seed=77); M = d.rect(3, 3, a - 3, b - 3); e = np.minimum(np.minimum(d.x - 3, a - 3 - d.x), np.minimum(d.y - 3, b - 3 - d.y))
    d.H = 7 * np.sqrt(np.clip(1 - ((e - 4.2) / 4.2) ** 2, 0, 1)) * (e < 8.4) - 1.2 * ((e >= 8.4) & (e < 10)); d.H = np.where(e >= 10, 1.6 * np.clip((e - 10) / 1.5, 0, 1), d.H); d.H = np.where(e >= 10, 3.4 * np.clip((e - 10) / 1.6, 0, 1), d.H) + .30 * d.noise(16, seed=3) - 1.3 * np.clip(d.noise(4, seed=6) - 1.9, 0, 1)
    chisel(d, .4); face = (e >= 10); dress(d, 4, face=face, paint=0, gild=0, amp=.35, deep=(-24., 34.)); q = d.C[face]; d.C[face] = np.clip(q * 1.9 + np.array(lin('#3a1a12')) * .55, 0, 1); d.C[~face] = d.C[~face] * .8 + np.array(lin('#b98a5a')) * .2
    U = 100.; surface(d.x / U, -d.H / U * 1.3, (b - d.y) / U, weathered('tab', '#ffffff', '#1c0c08', '#e0a57e', 1.4, .7, .10, True, 0, .3), np.clip(d.C * 1.4, 0, 1), keep=M)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(a, b) / U; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (a / 2 / U, -5, b / 2 / U); o.rotation_euler = (R(90), 0, 0)
    l = bpy.data.lights.new('key', 'SUN'); l.energy, l.color, l.angle = 3.6, lin('#ffd3a0'), R(6); o = bpy.data.objects.new('key', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.8, -1., 1.3)).to_track_quat('Z', 'Y').to_euler()
    q = bpy.data.worlds.new('q'); s.world = q; q.use_nodes = True; g = next(g for g in q.node_tree.nodes if g.type == 'BACKGROUND'); g.inputs[0].default_value = lin4('#b9a6a0'); g.inputs[1].default_value = .5


if __name__ == '__main__' and WHAT == 'tablet': tablet(W, H); snap(os.path.join(OUT, 'tablet.png'))
elif __name__ == '__main__' and WHAT == 'chain': chain(); snap(os.path.join(OUT, 'chain.png'))
elif __name__ == '__main__':
    n, _, p = WHAT.partition(':'); o = os.environ.get('ONLY'); view(o and o.split(','), p and p.split(',')); anchors(os.path.join(OUT, 'anchors_%s%s.json' % (n, '_tall' if TALL else ''))); (__import__('start_march').march if os.environ.get('MARCH') else glide if os.environ.get('GLIDE') else moments)(os.path.join(OUT, n)) if MOVE else snap(os.path.join(OUT, n + '.png'))
    f = os.path.join(OUT, '_chart%d.png' % os.getpid()); os.path.exists(f) and os.remove(f)
