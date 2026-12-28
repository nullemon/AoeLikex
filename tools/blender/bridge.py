"""The pieces of the bridges of wood and of stone (docs/buildings/bridge.md). The whole bridge is rendered at once, far end, three middles, near end; then each pixel goes to the piece whose stone or plank it shows:
so the pieces join without a seam. a: along the bridge, c: across it (+: the near side), z: up from the bank, all in tiles.
    python3 tools/blender/bridge.py <outdir> stone_x|stone_y|wood_x|wood_y      renders one bridge and keeps its layers
    python3 tools/blender/bridge.py <outdir> pack:stone                         one palette for both ways, twelve pictures and entries_<kind>.json
"""
import sys, os
WHAT_ = sys.argv[2]
from core import *
PX = PPU * .866025; W, H_, AX, AY = 1080, 680, 540, 330; END = 5.
hue = lambda h: np.array(lin(h)); rn = np.random.RandomState


class Kit:
    """Many small faces in one mesh, each with its own colour."""
    def __init__(s, gain=1.): s.v, s.f, s.c, s.g = [], [], [], gain
    def quad(s, p, col): n = len(s.v); s.v += [tuple(q) for q in p]; s.f.append(tuple(range(n, n + len(p)))); s.c += [tuple(np.clip(np.asarray(col) * s.g, 0, 1))] * len(p)
    def hexa(s, P, col, top=1.12, side=1.):
        """P: four corners below, the four above them."""
        for q, k in (((0, 1, 2, 3), .7), ((4, 5, 6, 7), top), ((0, 1, 5, 4), side), ((1, 2, 6, 5), side), ((2, 3, 7, 6), side), ((3, 0, 4, 7), side)): s.quad([P[i] for i in q], np.asarray(col) * k)
    def rod(s, a, b, r, col, r2=None, seg=10, caps=True):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); y = d.cross(x); r2 = r if r2 is None else r2; ring = lambda p, r: [p + x * r * math.cos(2 * math.pi * k / seg) + y * r * math.sin(2 * math.pi * k / seg) for k in range(seg)]; A, B = ring(a, r), ring(b, r2)
        for k in range(seg): j = (k + 1) % seg; s.quad([A[k], A[j], B[j], B[k]], np.asarray(col) * (1 + .10 * ((k * 7) % 3 - 1)))
        if caps: s.quad(A, np.asarray(col) * 1.5); s.quad(B, np.asarray(col) * 1.5)
    def done(s, m, place):
        o = mesh([place(p) for p in s.v], s.f, m, None, cols=s.c, smooth=False); return o


def build(kind, way):
    """Returns the bridge without its near railing, and the near railing."""
    place = (lambda p: (p[0], -p[1], p[2])) if way == 'x' else (lambda p: (p[1], -p[0], p[2])); LIFT = (28 if kind == 'stone' else 16) / PX; high = lambda a: LIFT * max(0, min(1, (a + END) / 2, (END - a) / 2))
    gain = .50 if kind == 'stone' else .62; D_, N_ = Kit(gain), Kit(gain)
    def slab(K, a0, a1, c0, c1, z0, z1, col, rel=True, **k): h = [high(a) if rel else 0 for a in (a0, a1, a1, a0)]; q = ((a0, c0), (a1, c0), (a1, c1), (a0, c1)); K.hexa([(a, c, z0 + e) for (a, c), e in zip(q, h)] + [(a, c, z1 + e) for (a, c), e in zip(q, h)], col, **k)
    cells = lambda lo, n: [(p, k) for p in range(5) for k in range(n)]      # five pieces, the same dice in each
    if kind == 'stone':
        BUFF, PALE, DEEP, MOSS = hue('#a98f68'), hue('#c6ae84'), hue('#4b3c2b'), hue('#5d5a3a'); tone = lambda r, col=BUFF, by=.13: col * r.uniform(1 - by, 1 + by) * np.array([1, r.uniform(.96, 1.03), r.uniform(.90, 1.06)])
        def deck():
            for p in range(5):
                A0 = -END + 2 * p; slab(D_, A0, A0 + 2, -2.45, 2.45, -.10, -.014, DEEP)
                for k in range(8):
                    r = rn(40 + k); c = -2.36; a0 = A0 + .25 * k
                    while c < 2.35:
                        c1 = min(2.36, c + r.uniform(.42, .78)); c1 = 2.36 if 2.36 - c1 < .25 else c1; m_ = (c + c1) / 2; worn = math.exp(-(m_ / 1.1) ** 2); side = max(0, abs(m_) - 1.55); col = tone(r, PALE * (.58 + .16 * worn), .17); col = col * (1 - .55 * side) + MOSS * (.55 * side * (r.rand() < .75)); col = col * (.74 if r.rand() < .12 else 1); slab(D_, a0 + .008, a0 + .242, c + .008, c1 - .008, -.02, r.uniform(-.005, .005), col, top=1.); c = c1
        def parapet(K, e):
            """e: +1 the near side, -1 the far one. Panels between square posts; no post in the middle of a piece."""
            near = lambda q: 2.44 + q if e > 0 else -2.44 - q; two = lambda a0, a1, t, z0, z1, col, **k: slab(K, a0, a1, *sorted((near(-t), near(t))), z0, z1, col, **k)
            for p in range(5):
                A0 = -END + 2 * p
                for k, (x0, x1) in enumerate(((0, .42), (.58, 1.0), (1.0, 1.42), (1.58, 2.0))): r = rn(70 + k); x0, x1 = (x0 + .04 if p == 0 and k == 0 else x0), (x1 - .04 if p == 4 and k == 3 else x1); two(A0 + x0, A0 + x1, .040, 0, .20, tone(r, BUFF, .07)); two(A0 + x0, A0 + x1, .050, 0, .045, tone(r, PALE, .05)); two(A0 + x0, A0 + x1, .060, .198, .250, tone(r, PALE, .06))
                for x in (.5, 1.5): r = rn(80 + int(x)); two(A0 + x - .085, A0 + x + .085, .058, 0, .262, tone(r, PALE * .95, .04)); two(A0 + x - .10, A0 + x + .10, .062, .250, .281, PALE * 1.08)
            for a in (-END + .09, END - .09): two(a - .09, a + .09, .062, 0, .285, PALE); two(a - .10, a + .10, .066, .262, .300, PALE * 1.08)
        for e in (-1, 1):      # the threshold on the bank
            for k in range(8): slab(D_, *sorted((e * (END - .10), e * (END + .015))), -2.36 + .59 * k + .006, -2.36 + .59 * (k + 1) - .006, -.05, .008, tone(rn(30 + k), PALE * .75, .10), rel=False, top=1.)
        deck(); parapet(D_, -1); parapet(N_, 1); F, WA, ZS, AH = 2.40, .72, -.27, .43; foot = -.505
        def arch(a): u = min(1, abs(a) / WA); return ZS + AH * (.72 * math.sqrt(1 - u * u) + .28 * (1 - u))
        def low(a):
            """The lower edge of the wall: open under an arch, on the bank at the ends, and down into the water between."""
            if abs(a) < 3: b = (a + 1) % 2 - 1; return arch(b) if abs(b) < WA else foot
            t = (END - abs(a)); return -.035 - .02 * (int(t * 9) % 2) if t < .92 else foot if t > 1.32 else -.035 + (foot + .035) * (int((t - .92) / .1) + 1) / 4
        stain = lambda z: 1 - .45 * max(0, min(1, (-.24 - z) / .22))
        n = 500
        for i in range(n):      # what lies behind the joints
            a0, a1 = -END + i * .02, -END + (i + 1) * .02; m = (a0 + a1) / 2; D_.quad([(a0, F - .012, low(m)), (a1, F - .012, low(m)), (a1, F - .012, high(a1)), (a0, F - .012, high(a0))], DEEP * .8)
        for p in range(5):
            A0 = -END + 2 * p
            for j in range(8):      # the courses of the wall
                z0 = foot + .11 * j; r = rn(100 + j); x = -.0 if j % 2 else -.20; ends = p in (0, 4)
                while x < 2:
                    x1 = min(2.0 if j % 2 else 1.8, x + r.uniform(.24, .42)); x1 = (2.0 if j % 2 else 1.8) if (2.0 if j % 2 else 1.8) - x1 < .14 else x1; col = tone(r); col = col * .55 + MOSS * .45 if z0 < -.38 and r.rand() < .6 else col; m = max(1, round((x1 - x) / .02))
                    for i in range(m):
                        u0, u1 = x + .008 + (x1 - x - .016) * i / m, x + .008 + (x1 - x - .016) * (i + 1) / m; q = A0 + (u0 + u1) / 2
                        if abs(q) > END: continue
                        a0, a1 = A0 + u0, A0 + u1; b = max(z0 + .007, low(q)); t0, t1 = min(z0 + .103, high(a0) - .05), min(z0 + .103, high(a1) - .05)
                        if min(t0, t1) - b > .004: D_.quad([(a0, F, b), (a1, F, b), (a1, F, t1), (a0, F, t0)], col * stain(z0 + .05))
                    x = x1
                    if x >= (2.0 if j % 2 else 1.8) - 1e-6: break
            r = rn(9)
            for k in range(8): slab(D_, A0 + .25 * k + .004, A0 + .25 * k + .246, 2.36, 2.50, -.055, .004, tone(r, PALE, .06))      # the edge under the railing
            slab(D_, A0, A0 + 2, 2.38, 2.455, -.085, -.055, BUFF * .8)
        for k in (-1, 0, 1):      # the arches
            M = 2 * k; m = 40; q = [(-WA, foot)] + [(-WA + 2 * WA * i / m, arch(-WA + 2 * WA * i / m)) for i in range(m + 1)] + [(WA, foot)]; r = rn(5)
            for i in range(len(q) - 1):
                (x0, z0), (x1, z1) = q[i], q[i + 1]
                for j in range(9): r2 = rn(300 + (i // 4) * 11 + j); c0, c1 = -2.3 + (F + 2.3) * j / 9, -2.3 + (F + 2.3) * (j + 1) / 9; D_.quad([(M + x0, c0, z0), (M + x1, c0, z1), (M + x1, c1 - .01, z1), (M + x0, c1 - .01, z0)], tone(r2, BUFF * .80, .10) * stain((z0 + z1) / 2))
            pts = [(WA * -math.cos(math.pi * i / 44), 0) for i in range(45)]; pts = [(x, arch(x)) for x, _ in pts]; dist = [0]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]): dist.append(dist[-1] + math.hypot(x1 - x0, z1 - z0))
            at = lambda s: next(((x0 + (x1 - x0) * (s - d0) / max(1e-9, d1 - d0), z0 + (z1 - z0) * (s - d0) / max(1e-9, d1 - d0)) for (x0, z0), (x1, z1), d0, d1 in zip(pts, pts[1:], dist, dist[1:]) if s <= d1 + 1e-9), pts[-1]); nv = 15
            def out(s, w): (x0, z0), (x1, z1) = at(max(0, s - .02)), at(min(dist[-1], s + .02)); l = math.hypot(x1 - x0, z1 - z0); x, z = at(s); return x - (z1 - z0) / l * w, z + (x1 - x0) / l * w
            for i in range(nv):      # the wedge stones round the opening
                s0, s1 = dist[-1] * (i + .04) / nv, dist[-1] * (i + .96) / nv; w = .105 if i != nv // 2 else .125; e = [at(s0), at(s1), out(s1, w), out(s0, w)]; col = tone(r, PALE * (1.0 if i % 2 else .84), .05) * stain((e[0][1] + e[1][1]) / 2); D_.hexa([(M + x, F - .02, z) for x, z in e] + [(M + x, F + .035, z) for x, z in e], col, top=1.)
        for a in (-3, -1, 1, 3):      # the noses of the piers, which part the water
            r = rn(12); w = .25
            for j in range(4):
                z0 = foot + .105 * j; t = [(-w, F), (0, F + .21), (w, F)]
                for (x0, c0), (x1, c1) in zip(t, t[1:]): D_.quad([(a + x0, c0, z0 + .006), (a + x1, c1, z0 + .006), (a + x1, c1, z0 + .099), (a + x0, c0, z0 + .099)], tone(r, BUFF, .10) * stain(z0 + .05)); D_.quad([(a + x0 * .97, c0 - .006, z0), (a + x1 * .97, c1 - .006, z0), (a + x1 * .97, c1 - .006, z0 + .11), (a + x0 * .97, c0 - .006, z0 + .11)], DEEP)
            z = foot + .42; D_.quad([(a - w, F, z), (a, F + .21, z), (a, F, z + .15)], PALE * .95); D_.quad([(a + w, F, z), (a, F + .21, z), (a, F, z + .15)], PALE * .95)
            K = 14; ring = lambda R_, c: [(a + R_ * math.cos(2 * math.pi * k / K), c, .19 + R_ * math.sin(2 * math.pi * k / K)) for k in range(K)]; A_, B_ = ring(.085, F + .02), ring(.055, F + .02); [D_.quad([A_[k], A_[(k + 1) % K], B_[(k + 1) % K], B_[k]], PALE * 1.05) for k in range(K)]; D_.quad(ring(.055, F + .008), BUFF * .7)
    else:
        LOG, BARK, PLANK, GREY, ROPE, CANE = hue('#6f4a2c'), hue('#523620'), hue('#93683f'), hue('#8a765a'), hue('#c2a266'), hue('#a98247'); up = lambda a, c, z: (a, c, z + high(a)); tone = lambda r, col, by=.14: col * r.uniform(1 - by, 1 + by)
        def bind(K, a, c, z, r, ax, n=3):      # a few turns of rope
            for i in range(n): d = (i - (n - 1) / 2) * .022; p = [a, c, z + high(a)]; q0, q1 = list(p), list(p); q0[ax] += d - .010; q1[ax] += d + .010; K.rod(q0, q1, r, ROPE * (1 - .12 * (i % 2)), seg=10)
        for p in range(5):
            A0 = -END + 2 * p; m = 13
            for k in range(m):      # the planks, laid across
                r = rn(20 + k); a0, a1 = A0 + 2 * k / m + .007, A0 + 2 * (k + 1) / m - .007; t_ = r.uniform(.15, .75); col = tone(r, PLANK * (1 - t_) + GREY * t_, .20) * (.66 if r.rand() < .16 else .86); c0, c1 = -2.50 + r.uniform(0, .05), 2.50 - r.uniform(0, .06); cut_ = r.uniform(-1.2, 1.2); z = r.uniform(-.006, .006)
                for u0, u1, f in ((c0, -1.9, .78), (-1.9, cut_ - .006, 1.), (cut_ + .006, 1.9, r.uniform(.84, 1.12)), (1.9, c1, .80)): slab(D_, a0, a1, u0, u1, -.045, z, col * f, top=1.)
                for c in (-1.62, 1.62): slab(D_, (a0 + a1) / 2 - .010, (a0 + a1) / 2 + .010, c - .010, c + .010, z, z + .006, BARK * .5)
            for c in (-2.2, -1.1, 0, 1.1, 2.36):      # the long logs under them
                for x in (0, 1):
                    if abs(A0 + x + .5) < 4: D_.rod(up(A0 + x, c, -.115), up(A0 + x + 1, c, -.115), .070, LOG * (1.05 if c > 0 else .85), caps=False)
        slab(D_, -END, END, -2.42, 2.30, -.060, -.046, BARK * .35)
        rows = [(-2, 0), (0, 0), (2, 0), (-3.55, 1), (3.55, 1)]
        for a, short in rows:      # a row of posts, its cap beam, struts to both sides
            h = high(a); D_.rod((a, -2.52, h - .245), (a, 2.56, h - .245), .072, LOG * 1.1)
            for j, c in enumerate((-2.2, -1.1, 0, 1.1, 2.36)):
                r = rn(60 + j); q = r.uniform(-.02, .02); D_.rod((a + q, c, -.505), (a, c, h - .20), .088, tone(r, LOG, .10) * .95, .076, seg=12); D_.rod((a + q, c, -.51), (a + q, c, -.40), .091, BARK * .8 + hue('#4c5230') * .25, .090, seg=12)
                if j < 4: c1 = (-2.2, -1.1, 0, 1.1, 2.36)[j + 1]; D_.rod((a - .06, c, -.44), (a - .06, c1, h - .30), .030, CANE * .7, seg=7)
            c = 2.42
            for e in (-1, 1):
                if not short: D_.rod((a + .04 * e, c, -.36), (a + .60 * e, c, high(a + .6 * e) - .13), .040, LOG * 1.25, seg=8)
            for i in range(4): D_.rod((a - .09 + .001 * i, 2.36, h - .245 + (i - 1.5) * .024), (a + .09, 2.36, h - .245 + (i - 1.5) * .024 + .012), .014, ROPE * .9, seg=6)
        for e in (-1, 1):      # the sill on the bank, held by stones
            D_.rod((e * 4.93, -2.5, -.012), (e * 4.93, 2.5, -.012), .055, LOG); r = rn(3)
            for k in range(7): x = e * (4.05 + .13 * k); D_.hexa([(x + dx, 2.36 + dy + .06, -.05) for dx, dy in ((-.07, -.06), (.07, -.06), (.07, .06), (-.07, .06))] + [(x + dx * .7, 2.36 + dy * .7 + .05, r.uniform(.01, .045)) for dx, dy in ((-.07, -.06), (.07, -.06), (.07, .06), (-.07, .06))], tone(r, hue('#8d8068')))
        def railing(K, c):
            for p in range(5):
                A0 = -END + 2 * p
                for x in (.5, 1.5): r = rn(int(x * 4)); K.rod(up(A0 + x, c, -.16), up(A0 + x, c, .232), .037, tone(r, LOG * 1.25, .06), .032); bind(K, A0 + x, c, .192, .044, 2); bind(K, A0 + x, c, .098, .044, 2, 2)
                for x in (0, .5, 1, 1.5):
                    for z, rr, col in ((.192, .025, CANE), (.098, .020, CANE * .85)): K.rod(up(A0 + x, c, z), up(A0 + x + .5, c, z), rr, col, caps=False, seg=8); [K.rod(up(A0 + x + w - .007, c, z), up(A0 + x + w + .007, c, z), rr * 1.14, col * .62, seg=8) for w in (.18, .40)]
            for a in (-END + .07, END - .07): K.rod((a, c, -.10), (a, c, .27), .052, LOG * 1.2, .046, seg=12); bind(K, a, c, .192, .058, 2, 4)
        railing(D_, -2.45); railing(N_, 2.45)
    m = mat('#ffffff', .92, noise=.05, scale=11, vcol=True); return D_.done(m, place), N_.done(m, place)


def where():
    """Which place of the bridge each pixel shows: its position in the world."""
    s = bpy.context.scene; m = bpy.data.materials.new('where'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, e, g = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'), N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    vl, f = s.view_layers[0], s.render.image_settings; n = s.cycles.samples; p = TMP[:-3] + 'exr'; vl.material_override = m; s.cycles.samples = 1; f.file_format = 'OPEN_EXR'; f.color_depth = '32'; s.render.filepath = p; s.view_settings.view_transform = 'Raw'
    bpy.ops.render.render(write_still=True); vl.material_override = None; s.cycles.samples = n; f.file_format = 'PNG'; f.color_depth = '8'; s.view_settings.view_transform = 'Standard'
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(p); a = a.reshape(H_ * SS, W * SS, 4)[::-1]; return a[..., :3] / np.maximum(a[..., 3:], 1e-3), a[..., 3]


def render(kind, way):
    g = scene(W, H_, AX, AY); bpy.data.objects.remove(g); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 2; bpy.context.scene.cycles.samples = 12; low_, near = build(kind, way); out = {}
    for name, seen, not_ in (('deck', low_, near), ('front', near, low_)):      # the other part throws its shadow, but is not seen
        seen.visible_camera, not_.visible_camera = True, False; a = deepen(shot(W, H_), W, H_); P, cov = where(); s = a[..., 3:] / 255; red = lambda x: x.reshape(H_, SS, W, SS, -1).mean((1, 3)); c = red(s); rgb = red(a[..., :3] * s) / np.maximum(c, 1e-4)
        q = np.where(cov > .3, P[..., 0] if way == 'x' else -P[..., 1], -99).reshape(H_, SS, W, SS).transpose(0, 2, 1, 3).reshape(H_, W, SS * SS); mid = q[..., SS * SS // 2]; along = np.where(mid > -50, mid, q.max(-1)); out[name] = np.concatenate([rgb, c, along[..., None]], -1)
    np.savez_compressed(os.path.join(OUT, 'bridge_%s_%s.npz' % (kind, way)), **{k: v.astype(np.float32) for k, v in out.items()}); os.path.exists(TMP) and os.remove(TMP)


def pack(kind):
    parts = {(w, l): np.load(os.path.join(OUT, 'bridge_%s_%s.npz' % (kind, w)))[l] for w in 'xy' for l in ('deck', 'front')}; done = {}
    for k, v in parts.items():
        s = v[..., 3] >= .5; w = s.astype(np.float32); blur, tot = np.zeros_like(v[..., :3]), np.zeros(s.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): blur += np.roll(v[..., :3] * w[..., None], (dy, dx), (0, 1)); tot += np.roll(w, (dy, dx), (0, 1))
        rgb = v[..., :3] + .6 * (v[..., :3] - blur / np.maximum(tot, 1)[..., None]); rim = s & (~np.roll(s, -1, 0) | ~np.roll(s, 1, 0) | ~np.roll(s, -1, 1) | ~np.roll(s, 1, 1)); rgb[rim] *= .80; done[k] = np.clip(rgb, 0, 255), s
    pal = palette_of(list(done.values()), 96); entries = {}
    for (w, l), (rgb, s) in done.items():
        im = np.asarray(sprite(rgb, s, np.zeros(s.shape), pal)); piece = np.clip(np.floor((parts[w, l][..., 4] + END + 1e-4) / 2), 0, 4)
        for name, k in (('far', 0), ('mid', 2), ('near', 4)):
            m = s & (piece == k); a = im * m[..., None].astype(np.uint8); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2; n = '%s_%s_%s%s' % (kind, w, name, '_front' if l == 'front' else ''); f = 'bridge_%s.png' % n
            save_png(Image.fromarray(a[y0:y1, x0:x1]), os.path.join(OUT, f)); cx, cy = AX + (128 if w == 'x' else -128) * (k - 2), AY + 64 * (k - 2); entries[n] = dict(file=f, w=int(x1 - x0), h=int(y1 - y0), ax=int(cx - x0), ay=int(cy - y0), pixel=2)
            if l == 'deck': print(n, entries[n], 'hangs below the plot by', int(ys.max() - cy - 111))
            else: print(n, entries[n], 'height of the railing', int(max((np.ptp(np.where(m[:, x])[0]) + 1 for x in range(x0 + 2, x1 - 2) if m[:, x].any()))))
    json.dump(entries, open(os.path.join(OUT, 'entries_%s.json' % kind), 'w'), indent=1)


if __name__ == '__main__':
    k, w = (WHAT_.split(':') if ':' in WHAT_ else WHAT_.split('_'))
    pack(w) if k == 'pack' else render(k, w); print('done', WHAT_)
