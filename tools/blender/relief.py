"""Bas-relief for the interface: a slab of stone, wood, copper or palm leaf is cut as a field of heights, then lit and rendered in Blender.

A mason's order of work: outline, round the edges, cut the inner lines, then years of wear. Slab holds heights and colours at K samples
per picture pixel (x right, y down, in picture pixels, 2 per screen pixel); render() turns it into a real mesh under the scene's lights.
"""
from panel import *
from scipy import ndimage as nd
from PIL import ImageDraw

K = 2


def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Slab:
    def __init__(s, w, h, tile=0, margin=0, seed=1, z=0.):
        """tile: length after which the picture repeats sideways; margin: extra on both sides, cut away after the render."""
        s.w, s.h, s.tile, s.m = w + 2 * margin, h, tile, margin; s.nx, s.ny = s.w * K, h * K; s.g = np.random.default_rng(seed)
        s.y, s.x = np.mgrid[0:s.ny, 0:s.nx] / K; s.x = s.x - margin
        s.H = np.full((s.ny, s.nx), float(z)); s.A = np.ones((s.ny, s.nx), bool); s.C = np.zeros((s.ny, s.nx, 3)); s.both = None; s.expo = 1.    # expo: how much of the light the stuff takes

    # ---- outlines
    def draw(s, fn):
        im = Image.new('L', (s.nx, s.ny)); fn(ImageDraw.Draw(im), lambda p: [((x + s.m) * K, y * K) for x, y in p]); return np.array(im) > 127
    def poly(s, pts, sub=0):
        if sub: pts = [tuple(p) for p in spline(list(pts) + [pts[0]], sub)]
        return s.draw(lambda d, q: d.polygon(q(pts), fill=255))
    def line(s, pts, w, sub=8, taper=0.):
        q = spline(pts, sub) if sub else np.array(pts, float); M = np.zeros(s.A.shape, bool); d = np.full(s.A.shape, 1e9); lo = np.zeros(s.A.shape)
        n = len(q); im = np.zeros(s.A.shape, bool)
        def f(dr, T):
            for i in range(n):
                r = w / 2 * (1 - taper * i / n); x, y = T([q[i]])[0]; dr.ellipse((x - r * K, y - r * K, x + r * K, y + r * K), fill=255)
                if i: dr.line(T([q[i - 1], q[i]]), fill=255, width=max(1, int(2 * r * K)))
        return s.draw(f)
    def disc(s, cx, cy, r, ry=None): return ((s.x - cx) / r) ** 2 + ((s.y - cy) / (ry or r)) ** 2 < 1
    def rect(s, x0, y0, x1, y1, r=0.):
        if not r: return (s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1)
        dx = np.maximum(np.maximum(x0 + r - s.x, s.x - x1 + r), 0); dy = np.maximum(np.maximum(y0 + r - s.y, s.y - y1 + r), 0); return dx * dx + dy * dy < r * r

    # ---- cutting
    def puff(s, M, h, r):
        """Height of a rounded cushion on the outline M: r is how far in from the edge it goes on rising."""
        t = np.clip(nd.distance_transform_edt(np.pad(M, 1))[1:-1, 1:-1] / K / r, 0, 1); return h * np.sqrt(1 - (1 - t) ** 2)
    def lay(s, M, h, r, z=0., col=None):
        n = z + s.puff(M, h, r); up = M & (n > s.H); s.H = np.where(up, n, s.H)
        if col is not None: s.paint(up, col)
        return up
    def flat(s, M, z, col=None):
        s.H = np.where(M, z, s.H)
        if col is not None: s.paint(M, col)
    def cut(s, M, h, r=1.5): s.H = s.H - s.puff(M, h, r)
    def paint(s, M, col): s.C[M] = lin(col) if isinstance(col, str) else col

    # ---- texture
    def noise(s, fx, fy=None, seed=0):
        """Smooth unevenness with features about fx by fy picture pixels; repeats with the tile."""
        g = np.random.default_rng(seed + 77)
        if s.both:       # repeats both ways: for the middle of a plate
            bx, by = s.both; a = nd.gaussian_filter(g.standard_normal((by * K, bx * K)), ((fy or fx) * K / 2, fx * K / 2), mode='wrap'); a /= a.std(); return a[np.ix_(np.arange(s.ny) % (by * K), np.arange(s.nx) % (bx * K))]
        L = (s.tile or s.w) * K; a = nd.gaussian_filter(g.standard_normal((s.ny, L)), ((fy or fx) * K / 2, fx * K / 2), mode='wrap'); a /= a.std()
        return a if not s.tile else np.take(a, (np.arange(s.nx) - s.m * K) % L, 1)
    def rough(s, amp=.5, soft=.8):
        """Worn by weather and hands: edges rounded, faces uneven, a few chips and pits."""
        s.H = nd.gaussian_filter(s.H, soft * K / 2); low = nd.gaussian_filter(s.H, 5 * K); edge = np.clip((s.H - low - 1.) / 3, 0, 1)
        chip = np.clip(s.noise(5, seed=3) - 1.55, 0, 1) * edge * 3; pit = np.clip(s.noise(1.6, seed=4) - 2.3, 0, 1)
        s.H += amp * (.55 * s.noise(2, seed=1) + .8 * s.noise(9, seed=2)) - amp * 2 * chip - amp * 2.2 * pit
    def grade(s, col, dirt='#000000', lightc=None, vary=.12, hollow=.6, rub=.3, speck=None, only=None):
        """Colour of the stuff itself: blotches, dirt that stays in the hollows, ridges rubbed bright."""
        base = np.array(lin(col)); t = 1 + vary * (.6 * s.noise(14, seed=5) + .5 * s.noise(4, seed=6) + .35 * s.noise(1.2, seed=7)); c = base * t[..., None]
        if speck: k = smooth((s.noise(5, 3.4, seed=8) - 1.6) * 1.1)[..., None]; c = c * (1 - .55 * k) + np.array(lin(speck)) * .55 * k
        rel = s.H - nd.gaussian_filter(s.H, 4 * K); d = (hollow * smooth(-rel / 5))[..., None]; r = (rub * smooth((rel - .6) / 4))[..., None]
        c = c * (1 - d) + np.array(lin(dirt)) * d; c = c * (1 - r) + np.array(lin(lightc or col)) * 1.35 * r
        s.C = c if only is None else np.where(only[..., None], c, s.C)
    def dirty(s, dirt, amount=.6, reach=5.):
        """The same for a slab whose parts have colours of their own."""
        s.expo = .56; rel = s.H - nd.gaussian_filter(s.H, 4 * K); d = (amount * smooth(-rel / reach))[..., None]
        s.C = np.clip(s.C * (1 + .1 * s.noise(4, seed=6)[..., None] + .05 * s.noise(1.2, seed=7)[..., None] + .25 * smooth(rel / 5)[..., None]), 0, 1) * (1 - d) + np.array(lin(dirt)) * d

    # ---- ornament
    def petals(s, cx, cy, r0, r1, n, h, z, phase=0., fat=1., point=.5, rib=.2, dome=.5, keep=True):
        """A ring of lotus petals between two radii."""
        dx, dy = s.x - cx, s.y - cy; r = np.hypot(dx, dy); t = (r - r0) / (r1 - r0); a = (np.arctan2(dy, dx) / (2 * math.pi) * n + phase) % 1 * 2 - 1
        w = fat * np.clip(np.where(t < point, .62 + .38 * np.sin(np.clip(t / point, 0, 1) * math.pi / 2), np.sqrt(np.clip(1 - np.clip((t - point) / (1 - point), 0, 1) ** 1.7, 0, 1))), 0, 1.0)
        M = (t > 0) & (t < 1) & (np.abs(a) < w) & keep; u = np.where(w > 0, a / np.maximum(w, 1e-3), 1)
        f = h * np.sqrt(np.clip(1 - u * u * .96, 0, 1)) * (dome + (1 - dome) * np.sin(np.clip(t, 0, 1) * math.pi * .8 + .35)) - h * rib * np.exp(-(u * 4.5) ** 2) * (t < .82); n_ = z + f
        s.H = np.where(M & (n_ > s.H), n_, s.H); return M
    def lotus(s, cx, cy, r, z=0., n=12, h=6., keep=True):
        """Full lotus as on the railing uprights: back petals, front petals, seed head."""
        s.petals(cx, cy, r * .5, r, n, h * .8, z, .5, keep=keep); s.petals(cx, cy, r * .30, r * .82, n, h, z + h * .25, 0, keep=keep); s.petals(cx, cy, r * .2, r * .5, max(8, n - 4), h * .8, z + h * .55, .3, keep=keep)
        M = s.disc(cx, cy, r * .27) & keep; s.lay(M, h * .55, r * .12, z + h * .75)
        for k, (q, m) in enumerate(((0, 1), (.15, 7))):
            for i in range(m): a = 2 * math.pi * i / m; s.cut(s.disc(cx + r * q * math.cos(a), cy + r * q * math.sin(a), max(1.1, r * .04)) & keep, 2, 1)
    def leafy(s, x, y, ang, l, w, h=3., z=0., curl=0.):
        """A pointed leaf with a rib, its foot at x, y; ang in degrees, 0 to the right, 90 up."""
        c, d = math.cos(R(ang)), math.sin(R(ang)); T = lambda u, v: (x + u * c + (v + curl * (u / l) ** 2) * d, y - u * d + (v + curl * (u / l) ** 2) * c)
        side = [(l * t, w / 2 * math.sin(math.pi * t ** .75) ** .8) for t in np.linspace(0, 1, 9)]; M = s.poly([T(u, v) for u, v in side] + [T(u, -v) for u, v in side[::-1]])
        s.lay(M, h, w * .42, z); s.cut(s.line([T(l * t, 0) for t in np.linspace(.08, .8, 5)], 1.1, 3) & M, h * .4, .8)

    # ---- into Blender
    def render(s, name, colours=96, rough=.85, metal=0., crop=None, solid=False, light=1., shadow=False, soft=False):
        stage(s.w, s.h); b = board(s.w, s.h); n = s.nx * s.ny; H = np.clip(s.H, -40, 60); v = np.stack([s.x + s.m + .25, s.h - s.y - .25, H], -1).astype(np.float32)
        i = np.arange(n).reshape(s.ny, s.nx); ok = s.A[:-1, :-1] & s.A[1:, :-1] & s.A[:-1, 1:] & s.A[1:, 1:]; q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1)[ok]
        me = bpy.data.meshes.new('slab'); me.vertices.add(n); me.vertices.foreach_set('co', v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32))
        me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update(calc_edges=True)
        ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([np.clip(s.C, 0, 1) * light * s.expo, np.ones((s.ny, s.nx, 1))], -1).astype(np.float32).ravel())
        me.materials.append(mat('#ffffff', rough, metal, vcol=True)); link(bpy.data.objects.new('slab', me), b)
        return picture(name, s.w, s.h, colours, crop or ((s.m, 0, s.w - 2 * s.m, s.h) if s.m else None), solid=solid, shadow=shadow)
