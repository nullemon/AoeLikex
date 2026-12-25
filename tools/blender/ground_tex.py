"""Seamless ground textures, modelled in Blender and reduced to pixels: grass, dry grass, earth, forest floor, sand, river stones, rock. The water is in river.py.

    python3 tools/blender/ground_tex.py assets/ground <name>        one of the names in MAKE
Each picture covers 512 x 256 map pixels, twice as many of its own (DENS=2, like the people and houses), and repeats in both directions: everything is scattered on a patch that wraps round.
"""
from kit import *
import kit
W, H = fit(512, 256)
LU, LV = W / PPU, H / (PPU * .5)        # the patch in map units: across the screen, and away from the viewer
RT, FW = np.array([.70711, .70711, 0]), np.array([-.70711, .70711, 0])
rng = np.random.default_rng(11)


def world(u, v, z=0.):
    """Patch coordinates (across, away, height) to world points."""
    u, v, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(z, float))
    return u[..., None] * RT + v[..., None] * FW + z[..., None] * np.array([0, 0, 1.])


def smooth(n, size, seed=0):
    """Wrapping noise, 0..1, on an n x n grid; size = typical feature width in 384ths of the patch."""
    size = size * n / 384
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); s = n / size
    a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(k / s) ** 2)).real
    a = (a - a.mean()) / a.std(); return np.clip(.5 + a * .22, 0, 1)


N = 768
def look(f, u, v): return f[(np.floor(v / LV * N).astype(int)) % N, (np.floor(u / LU * N).astype(int)) % N]


def big_mesh(v, f, c, m, flat=True):
    v, f, c = np.asarray(v, np.float32), np.asarray(f, np.int32), np.asarray(c, np.float32)
    me = bpy.data.meshes.new('g'); k = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k)); me.polygons.foreach_set('use_smooth', np.full(len(f), not flat))
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[np.clip(c, 0, 4), np.ones(len(c))].astype(np.float32).ravel())
    me.materials.append(m); me.update(calc_edges=True); return link(bpy.data.objects.new('g', me), None)


def soil(height, col, rough=.95, metal=0.):
    """The bare surface: height field and colour field, laid out with a wrapped margin."""
    height = height - np.percentile(height, 80)      # so that scattered things lie on it, not under it
    M = 80; i = np.arange(-M, N + M + 1); U, V = np.meshgrid(i / N * LU, i / N * LV); q = i % N
    p = world(U, V, height[np.ix_(q, q)]).reshape(-1, 3); c = col[np.ix_(q, q)].reshape(-1, 3); n = len(i)
    a = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel()
    return big_mesh(p, np.c_[a, a + 1, a + n + 1, a + n], c, mat('#ffffff', rough, metal, vcol=True), flat=False)


def mix(cols, t):
    """Blend through a list of colours by t in 0..1."""
    C = np.array([lin(c) for c in cols]); t = np.clip(t, 0, .9999) * (len(C) - 1); i = t.astype(int); u = (t - i)[..., None]
    return C[i] * (1 - u) + C[i + 1] * u


def wrap(u, v, m=1.0):
    """Repeat points near the rim on the other side; returns coordinates and the index of the original."""
    us, vs, ids = [], [], []; k = np.arange(len(u))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            x, y = u + a * LU, v + b * LV; s = (x > -m) & (x < LU + m) & (y > -m) & (y < LV + m); us.append(x[s]); vs.append(y[s]); ids.append(k[s])
    return np.concatenate(us), np.concatenate(vs), np.concatenate(ids)


def blades(n, tall, wide, cols, clump, lean=.5, where=None, seed=1, z=0.):
    """Grass: every blade is a bent strip. clump: field that decides height and colour together."""
    r = np.random.default_rng(seed); u, v = r.random(n) * LU, r.random(n) * LV
    if where is not None: k = r.random(n) < look(where, u, v); u, v = u[k], v[k]
    n = len(u); c = look(clump, u, v); h = tall * (.45 + .9 * c) * r.uniform(.7, 1.25, n); a = r.uniform(0, 2 * math.pi, n); w = wide * r.uniform(.7, 1.2, n); b = h * lean * r.uniform(.3, 1.3, n)
    col = mix(cols, c * .55 + r.random(n) * .45); face = r.uniform(-.7, .7, n)
    u, v, k = wrap(u, v, .4); h, a, w, b, col, face = h[k], a[k], w[k], b[k], col[k], face[k]
    du, dv = np.cos(face) * w, np.sin(face) * w; bu, bv = np.cos(a) * b, np.sin(a) * b
    P = np.stack([world(u - du, v - dv, z), world(u + du, v + dv, z), world(u - du * .8 + bu * .35, v - dv * .8 + bv * .35, h * .6), world(u + du * .8 + bu * .35, v + dv * .8 + bv * .35, h * .6), world(u + bu, v + bv, h)], 1)
    C = np.stack([col * .30, col * .30, col * .88, col * .88, col * 1.34], 1); o = np.arange(len(u)) * 5
    F = np.concatenate([np.c_[o, o + 1, o + 3], np.c_[o, o + 3, o + 2], np.c_[o + 2, o + 3, o + 4]])
    return big_mesh(P.reshape(-1, 3), F, C.reshape(-1, 3), mat('#ffffff', .8, vcol=True))


def stones(n, lo, hi, cols, seed=2, sink=.35, flat=.6, where=None, apart=None):
    """Rounded, slightly angular stones. apart: keep this share of their size between them."""
    r = np.random.default_rng(seed); s = lo + (hi - lo) * r.random(n) ** 2.5; s = np.sort(s)[::-1]; u, v = r.random(n) * LU, r.random(n) * LV
    if where is not None: k = r.random(n) < look(where, u, v); u, v, s = u[k], v[k], s[k]
    if apart:
        keep = []; A = np.empty((0, 3))
        for i in range(len(u)):
            if len(A):
                dx = abs(A[:, 0] - u[i]); dx = np.minimum(dx, LU - dx); dy = abs(A[:, 1] - v[i]); dy = np.minimum(dy, LV - dy)
                if (np.hypot(dx, dy) < (A[:, 2] + s[i]) * apart).any(): continue
            keep.append(i); A = np.vstack([A, (u[i], v[i], s[i])])
        u, v, s = u[keep], v[keep], s[keep]
    t, g = np.meshgrid(np.linspace(0, math.pi, 7), np.linspace(0, 2 * math.pi, 9)[:-1], indexing='ij'); S = np.stack([np.sin(t) * np.cos(g), np.sin(t) * np.sin(g), np.cos(t)], -1).reshape(-1, 3)
    n = len(u); ax = np.stack([s * r.uniform(.8, 1.25, n), s * r.uniform(.7, 1.1, n), s * flat * r.uniform(.7, 1.2, n)], 1); an = r.uniform(0, math.pi, n); col = mix(cols, r.random(n)) * r.uniform(.8, 1.15, (n, 1)); bump = r.uniform(.86, 1.10, (n, len(S)))
    u, v, k = wrap(u, v, .4); ax, an, col, bump, s = ax[k], an[k], col[k], bump[k], s[k]
    q = S[None] * ax[:, None] * bump[..., None]; x = q[..., 0] * np.cos(an)[:, None] - q[..., 1] * np.sin(an)[:, None]; y = q[..., 0] * np.sin(an)[:, None] + q[..., 1] * np.cos(an)[:, None]
    P = world(u[:, None] + x, v[:, None] + y, q[..., 2] + (s * flat * (1 - 2 * sink))[:, None]); f = []
    for a in range(6):
        for b in range(8): f.append((a * 8 + b, a * 8 + 8 + b, a * 8 + 8 + (b + 1) % 8, a * 8 + (b + 1) % 8))
    F = (np.array(f)[None] + (np.arange(len(u)) * len(S))[:, None, None]).reshape(-1, 4)
    return big_mesh(P.reshape(-1, 3), F, np.repeat(col, len(S), 0), mat('#ffffff', .7, vcol=True), flat=True)


def leaves(n, lo, hi, cols, seed=3, lift=.03, where=None, thin=.45):
    """Fallen leaves: small folded diamonds lying at all angles."""
    r = np.random.default_rng(seed); u, v = r.random(n) * LU, r.random(n) * LV
    if where is not None: k = r.random(n) < look(where, u, v); u, v = u[k], v[k]
    n = len(u); s = r.uniform(lo, hi, n); a = r.uniform(0, 2 * math.pi, n); z = r.uniform(.004, lift, n); tilt = r.uniform(-.5, .5, (n, 2)); col = mix(cols, r.random(n)) * r.uniform(.75, 1.2, (n, 1))
    u, v, k = wrap(u, v, .3); s, a, z, tilt, col = s[k], a[k], z[k], tilt[k], col[k]
    L = np.array([(-1, 0, 0), (-.2, -thin, .22), (1, 0, .05), (-.2, thin, .22), (-.1, 0, 0)]); x = L[:, 0] * s[:, None]; y = L[:, 1] * s[:, None]
    P = world(u[:, None] + x * np.cos(a)[:, None] - y * np.sin(a)[:, None], v[:, None] + x * np.sin(a)[:, None] + y * np.cos(a)[:, None], np.maximum(.002, z[:, None] + L[:, 2] * s[:, None] + x * tilt[:, :1] * .5 + y * tilt[:, 1:] * .5))
    o = np.arange(len(u)) * 5; F = np.concatenate([np.c_[o, o + 1, o + 4], np.c_[o + 1, o + 2, o + 4], np.c_[o + 2, o + 3, o + 4], np.c_[o + 3, o, o + 4]])
    return big_mesh(P.reshape(-1, 3), F, np.repeat(col, 5, 0), mat('#ffffff', .8, vcol=True))


def sticks(n, lo, hi, r0, cols, seed=5):
    r = np.random.default_rng(seed)
    for k in range(n):
        u, v, a, L = r.random() * LU, r.random() * LV, r.uniform(0, 6.3), r.uniform(lo, hi); m = mat(cols[k % len(cols)], .9)
        for x, y, _ in zip(*wrap(np.array([u]), np.array([v]), 1.)):
            p = [world(x + math.cos(a) * L * t + .05 * L * math.sin(t * 5 + k), y + math.sin(a) * L * t, r0 * (1.2 + .5 * math.sin(t * 7 + k))) for t in (-.5, -.2, .1, .5)]; tube(p, [r0, r0, r0 * .8, r0 * .4], m, seg=5)


def cells(n, seed):
    """Distance to the borders of a wrapped cell pattern, for cracked mud: 0 on a crack."""
    r = np.random.default_rng(seed); p = r.random((n, 2)) * (LU, LV); g = (np.arange(N) + .5) / N; U, V = np.meshgrid(g * LU, g * LV); d = np.full((2, N, N), 99.)
    for x, y in p:
        dx = abs(U - x); dx = np.minimum(dx, LU - dx); dy = abs(V - y); dy = np.minimum(dy, LV - dy); e = np.hypot(dx, dy); far = e < d[0]; d[1] = np.where(far, d[0], np.minimum(d[1], e)); d[0] = np.where(far, e, d[0])
    return d[1] - d[0]


def grass():
    c = smooth(N, 34, 1); soil(smooth(N, 20, 2) * .05, mix(['#3a4a1c', '#4b5f26', '#54491f'], smooth(N, 12, 3)))
    blades(52000, .13, .017, ['#4c7a26', '#5c8f2c', '#6fa135', '#86b342', '#a3c258'], c); blades(5000, .19, .016, ['#6c9a34', '#8fb84a', '#b9c968'], c, .8, smooth(N, 26, 9) ** 3 * 1.6, 7)
    leaves(2600, .022, .042, ['#4f8a30', '#69a53c', '#3f7a2c'], 8, .07, smooth(N, 18, 12) ** 4 * 3)      # clover patches
    r = np.random.default_rng(6)
    for k in range(46):      # a few tiny flowers
        u, v = r.random() * LU, r.random() * LV; ball(.021, mat(['#fff4d0', '#f4d24a', '#fff4d0', '#e8e0ff'][k % 4], .7), None, tuple(world(u, v, .12)), seg=6)


def drygrass():
    c = smooth(N, 30, 21); soil(smooth(N, 14, 22) * .06, mix(['#5f4c2e', '#735d3a', '#876f48'], smooth(N, 9, 23) * .7 + rng.random((N, N)) * .3))
    blades(30000, .12, .016, ['#7f8a38', '#9a9c44', '#b5aa52', '#cdbd68', '#dccb84'], c, .7, np.clip(smooth(N, 16, 24) * 1.5 - .1, .2, 1), 25); blades(9000, .10, .016, ['#5f8a30', '#79a03a'], c, .5, smooth(N, 24, 26) ** 2 * 1.3, 27)
    stones(260, .012, .035, ['#b8a27a', '#8d7a5c'], 28)


def dirt():
    g = smooth(N, 40, 31); k = cells(230, 32); crack = np.clip(1 - k / .028, 0, 1) * np.clip((smooth(N, 46, 33) - .46) * 6, 0, 1)
    h = smooth(N, 26, 34) * .10 + smooth(N, 7, 35) * .035 + smooth(N, 3, 40) * .014 + smooth(N, 1.1, 140) * .010 - crack * .065
    soil(h, mix(['#6f5232', '#80623e', '#8f7049', '#9f8158'], g * .5 + smooth(N, 5, 36) * .28 + smooth(N, 1.2, 141) * .16 + rng.random((N, N)) * .14) * (1 - .68 * crack[..., None]))
    stones(5200, .007, .017, ['#9b7a50', '#7d5f3c', '#8a6a44', '#6b4f32'], 137, .3, .7, np.clip(smooth(N, 22, 138) * 1.4 - .15, .1, 1))      # crumbs of the same earth
    stones(2600, .010, .050, ['#a8977a', '#83735a', '#8f7c62', '#6a5a46'], 37, .4, .6, smooth(N, 30, 38) ** 2 * 2 + .1); leaves(420, .02, .05, ['#d8bf80', '#b89a5c', '#8d7038'], 39, .02, thin=.10)
    blades(1500, .09, .015, ['#8a9440', '#a7a850', '#6f8a34'], g, .6, smooth(N, 14, 41) ** 5 * 5, 42)


def rock():
    """Bare rock of the Aravalli hills: grey and buff quartzite in tilted beds that break into steps and blocks, earth and dry grass in the joints."""
    i = np.arange(N) / N; U, V = np.meshgrid(i, i); bend = (smooth(N, 60, 201) - .5) * 1.5 + (smooth(N, 16, 202) - .5) * .28
    bed = (U * 3 + V * 5 + bend) * 1.0; t = bed % 1; fine = (bed * 4 + smooth(N, 9, 203) * .5) % 1
    k = cells(300, 204); joint = np.clip(1 - k / .040, 0, 1); step = np.where(t < .90, t / .90, (1 - t) / .10)      # each bed rises slowly and breaks off short
    cover = np.clip((smooth(N, 34, 205) - .56) * 7, 0, 1)      # here earth lies over it
    h = step * .20 + np.where(fine < .85, fine, (1 - fine) * 5) * .030 + smooth(N, 8, 206) * .05 + smooth(N, 1.2, 207) * .014 - joint * .09
    tone = .36 + (smooth(N, 40, 215) - .5) * .9 + (smooth(N, 14, 208) - .5) * .7 + (rng.random((N, N)) - .5) * .16
    c = mix(['#5c574e', '#7a7365', '#93897a', '#a99a84', '#8f7d6c'], tone) * (1 - .55 * joint[..., None]) * (1 - .30 * (fine > .9))[..., None]; e = mix(['#6f5232', '#80623e', '#8f7049'], smooth(N, 7, 209))
    soil(h * (1 - cover) + cover * (.13 + smooth(N, 6, 210) * .03), c * (1 - cover[..., None]) + e * cover[..., None], .9)
    stones(1500, .010, .055, ['#8d8474', '#6f695d', '#a3967f'], 211, .3, .65, np.clip(cover + smooth(N, 20, 212) ** 3 * 2, .05, 1)); blades(5200, .11, .015, ['#8a8a3c', '#a79f50', '#6f8034', '#b3a25a'], smooth(N, 20, 213), .7, np.clip(cover * .8 + joint * .7, 0, 1), 214)


def basalt():
    """Rock of the Sahyadri: black basalt in level beds, one above the other, each broken off sheer and cracked upright; red earth and dry grass on the ledges."""
    i = np.arange(N) / N; U, V = np.meshgrid(i, i); bend = (smooth(N, 90, 301) - .5) * .45 + (smooth(N, 14, 302) - .5) * .16
    bed = V * 7 + bend; n = np.floor(bed) % 7; t = bed % 1; thick = np.array([.78, .60, .84, .70, .55, .80, .66])[n.astype(int)]      # beds of unequal strength, with a ledge on each
    face = np.clip((thick - t) / .06, 0, 1); k = cells(520, 304); joint = np.clip(1 - k / .035, 0, 1) * face; up = (U * 38 + n * 5.3 + (smooth(N, 7, 303) - .5) * .9) % 1; crack = np.clip(1 - np.abs(up - .5) / .07, 0, 1) * (smooth(N, 12, 305) > .5) * face
    h = np.where(t < thick, t / thick, 1 - (t - thick) / (1 - thick)) * .24 + smooth(N, 6, 306) * .06 + smooth(N, 1.2, 307) * .016 - joint * .08 - crack * .07
    tone = .40 + (smooth(N, 40, 315) - .5) * .8 + (smooth(N, 9, 308) - .5) * .7 + (rng.random((N, N)) - .5) * .18 + np.array([0, .14, -.10, .06, -.12, .10, -.04])[n.astype(int)]
    c = mix(['#2e2b29', '#3f3a36', '#514a43', '#655b50', '#776653'], tone) * (1 - .55 * np.maximum(joint, crack))[..., None]; e = mix(['#4a2d18', '#5c3a20', '#6d492a'], smooth(N, 7, 309)); cover = np.clip((1 - face) * 1.1 * (smooth(N, 16, 310) * 1.7) + np.clip((smooth(N, 34, 311) - .66) * 7, 0, 1), 0, 1)
    soil(h * (1 - cover * .4), c * (1 - cover[..., None]) + e * cover[..., None], .9)
    stones(1100, .010, .050, ['#4a443e', '#38332f', '#665a4c'], 311, .3, .65, np.clip(cover, .04, 1)); blades(5600, .11, .015, ['#7f8a38', '#9a964a', '#5f7a30', '#a8985a'], smooth(N, 20, 313), .7, np.clip(cover * .9, 0, 1), 314)


def forest():
    soil(smooth(N, 18, 51) * .09, mix(['#3b2a18', '#4d3820', '#5e4628'], smooth(N, 10, 52)))
    leaves(15000, .030, .065, ['#7a5426', '#94682e', '#6a4a22', '#a97c3a', '#5d5a26', '#86602c'], 53, .06); leaves(1600, .035, .065, ['#c28c3c', '#d3a24c', '#b5662c'], 54, .075); leaves(1500, .03, .055, ['#56782e', '#6d8c38'], 55, .075)
    blades(4200, .12, .017, ['#4a7028', '#5f8832', '#789c40'], smooth(N, 20, 56), .7, smooth(N, 20, 56) ** 3 * 2.2, 57); sticks(46, .2, .6, .015, ['#5a3f24', '#78583a', '#46301c'])
    stones(120, .02, .05, ['#7f7a68', '#5e5a4c'], 58)


def sand():
    a = smooth(N, 40, 61); g = (np.arange(N) + .5) / N; U, V = np.meshgrid(g, g); rip = .5 + .5 * np.sin(2 * math.pi * (V * 34 + a * 3.2))
    soil(rip * .009 + smooth(N, 24, 62) * .05 + smooth(N, 5, 67) * .02 + smooth(N, 1.1, 160) * .007, mix(['#84694a', '#967b58', '#a68c66', '#b59c76'], a * .45 + rip * .10 + smooth(N, 4, 63) * .22 + smooth(N, 1.2, 161) * .13 + rng.random((N, N)) * .16))
    stones(2600, .012, .060, ['#b9ab90', '#8f8674', '#a5785a', '#d8ccb2', '#6f6a60'], 64, .4, .6, smooth(N, 26, 65) ** 3 * 4); leaves(160, .02, .05, ['#8a7446', '#6f5a34'], 66, .02, thin=.12)


def quad_mesh(P, c, m):
    """Many separate four-sided faces: P is n x 4 x 3."""
    return big_mesh(P.reshape(-1, 3), np.arange(len(P) * 4).reshape(-1, 4), np.repeat(c, 4, 0), m)


def fallow():
    """Old furrows along one side of the tiles, crumbling, with stubble and weeds."""
    g = (np.arange(N) + .5) / N; U, V = np.meshgrid(g, g); f = 2 * math.pi * (U * 16 + V * 16); w = smooth(N, 30, 81); r = .5 + .5 * np.sin(f + (w - .5) * 1.6); r = r ** .8 * (.55 + .6 * smooth(N, 16, 82))      # 16 waves each way: the pattern closes, and lies along the tiles
    soil(r * .085 + smooth(N, 4, 83) * .02 + smooth(N, 1.2, 180) * .012, mix(['#4f3722', '#6b4b2e', '#84603c', '#9a744a'], r * .62 + smooth(N, 5, 84) * .30 + rng.random((N, N)) * .10))
    stones(1500, .012, .040, ['#8f6c46', '#76552f', '#a5835a'], 85, .4, .7); blades(2600, .11, .015, ['#b5a052', '#cdb868', '#9a8a40'], w, .8, np.clip(r * 1.1 - .2, 0, 1) * .8, 86); blades(1500, .10, .016, ['#6f8a34', '#84a044'], w, .6, smooth(N, 14, 87) ** 3 * 2.6, 88); leaves(500, .02, .05, ['#c8b070', '#a08850'], 89, .03, thin=.10)


def paving():
    """Brick laid flat in rows along the tiles, worn round and sunken, earth in the joints."""
    soil(smooth(N, 10, 91) * .012 - .02, mix(['#5a4530', '#6f563c'], smooth(N, 5, 92))); r = np.random.default_rng(93); P, C = [], []; n = 32; s = 4 * math.sqrt(2) * (LU / (4 * math.sqrt(2))) ; L = LU / math.sqrt(2) / n * 2; W_ = L / 2; sink = smooth(N, 36, 94); tones = mix(['#7b5140', '#8c6049', '#9a6d52', '#a47c60', '#75614f'], np.linspace(0, 1, 40))
    m = 2 * n; a, b = np.meshgrid(np.arange(-m, m * 2), np.arange(-m * 2, m * 3))
    a, b = a.ravel(), b.ravel(); x = (a + .5 * (b % 2)) * L; y = b * W_      # rows along one ground axis
    u, v = (x + y) / math.sqrt(2), (y - x) / math.sqrt(2); k = (u > -.4) & (u < LU + .4) & (v > -.4) & (v < LV + .4); u, v, x, y = u[k], v[k], x[k], y[k]
    iu, iv = np.round((u % LU) * 997).astype(np.int64), np.round((v % LV) * 991).astype(np.int64); h = ((iu * 7919 + iv * 104729) % 10007) / 10007; h2 = ((iu * 31337 + iv * 7727) % 10009) / 10009
    keep = (h2 > .06 + .25 * (look(sink, u, v) < .34)); u, v, h, h2 = u[keep], v[keep], h[keep], h2[keep]; col = tones[(h * 39.9).astype(int)] * (.82 + .32 * h2)[:, None]
    z = .012 + .016 * h2 - .012 * (look(sink, u, v) < .5); hx, hy = L * .47, W_ * .44; e = .012
    def pt(dx, dy, dz): q = (dx + dy) / math.sqrt(2), (dy - dx) / math.sqrt(2); return world(u + q[0], v + q[1], z + dz)
    A = [pt(sx * (hx - e), sy * (hy - e), 0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [pt(sx * hx, sy * hy, -.03) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M = mat('#ffffff', .95, noise=.35, scale=26, bump=.5, vcol=True)
    quad_mesh(np.stack(A, 1), col, M)
    for i in range(4): quad_mesh(np.stack([A[i], B[i], B[(i + 1) % 4], A[(i + 1) % 4]], 1), col * .7, M)
    stones(900, .010, .030, ['#8f7a5c', '#6f5a42'], 95, .3, .6, smooth(N, 20, 96) ** 2 * 2); blades(1300, .07, .014, ['#7f9040', '#6a8034'], sink, .6, smooth(N, 12, 97) ** 5 * 6, 98)


def riverbed():
    soil(smooth(N, 14, 71) * .05, mix(['#5a5a48', '#746f56', '#8a8264'], smooth(N, 8, 72)))
    stones(5200, .030, .150, ['#8f9186', '#a9a898', '#7a7f7c', '#a8977a', '#c4beaa', '#68706e'], 73, .42, .55, apart=.82)


MAKE = dict(grass=grass, drygrass=drygrass, dirt=dirt, forest=forest, sand=sand, riverbed=riverbed, fallow=fallow, paving=paving, rock=rock, basalt=basalt)


def go(name):
    g = scene(W, H, 0, H); g.hide_render = True; s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 16)); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 1))
    MAKE[name](); a = shot(W, H); rgb = a[..., :3].reshape(H, SS, W, SS, 3).mean((1, 3))
    print('covered', (a[..., 3] > 250).mean()); cov = np.ones((H, W), np.float32); m = float(os.environ.get('SHARP', .85))
    blur = sum(np.roll(rgb, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9; rgb = np.clip(rgb + m * (rgb - blur), 0, 255)
    im = Image.fromarray(rgb.astype(np.uint8)).quantize(56, method=Image.MEDIANCUT, kmeans=2, dither=0); im.save(os.path.join(OUT, name + '.png'), optimize=True)
    if os.path.exists(TMP): os.remove(TMP)
    print('done', name, rgb.mean((0, 1)).round())


if __name__ == '__main__': go(WHAT)
