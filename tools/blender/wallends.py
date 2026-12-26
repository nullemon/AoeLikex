"""Where a wall stops in open ground, and the barrier of felled trees at Umberkhind. See kit.py for how to run.

    python3 tools/blender/wallends.py <outdir> wall_end | wall_end_a2 | wall_end_a3 | wall_end_a4      12 pictures: for a neighbour in the west, east, north, south
                                                                                              (as the bits 1, 2, 4, 8 of walls.py) three each: whole, battered, broken
    python3 tools/blender/wallends.py <outdir> wall_a7 | wall_a7_hurt | wall_a7_fall          the barrier: its 16 joinings, three of each, the same battered and broken, its collapse
wall_end_a3 also writes wall_end_a5, the same in basalt (tools/basalt.py). The end is made from the very model of the wall: what stands above a line that goes down in
steps is taken away, the core shows as rubble, and loose stones lie at the foot. MASKS=.. draws only some pictures, for a look."""
from kit import *
import bpy, bmesh
import walls as W, age2 as T2, age3 as T3, age4_war as W4
from mathutils import noise as N3
PI2 = 2 * math.pi; R = math.radians
OUTWARD = {1: (1, 0), 2: (-1, 0), 4: (0, -1), 8: (0, 1)}      # the free end lies opposite the neighbour
STYLE = dict(      # model, height of the walk, half width, course, stones, core
    wall_end_a2=(lambda m: T2.wall(), T2.WALK + .02, .50, .11, ('#9a5a40', '#8b4f39', '#a5664a', '#7f4734', '#b98a62'), '#6f4c38'),
    wall_end_a3=(W.wall3, W.G3, .43, .1275, W.GRAN, '#6b6358'), wall_end_a4=(W4.wall4, W4.G4, .43, .1625, (*W4.RED, *W4.DEEP), '#6b3e2f'))
GRASS = ('#6d7c34', '#83903f', '#596a2c', '#a09a50')


def tuft(x, y, z=0., k=8, h=.12):
    for _ in range(k): a = rnd.uniform(0, PI2); l = rnd.uniform(.5, 1) * h; p = Vector((x + rnd.uniform(-.04, .04), y + rnd.uniform(-.04, .04), z)); rod(p, p + Vector((math.cos(a) * l * .5, math.sin(a) * l * .5, l)), .0095, mat(rnd.choice(GRASS), .9), r2=.001, seg=4)


def parts(o):
    """The loose pieces of a mesh, as lists of point numbers."""
    n = len(o.data.vertices); up = list(range(n))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for f in o.data.polygons:
        v = list(f.vertices); a = root(v[0])
        for q in v[1:]: up[root(q)] = a
    out = {}
    for i in range(n): out.setdefault(root(i), []).append(i)
    return list(out.values())


def stone_end(name, mask, state):
    fn, G, half, ch, cols, core = STYLE[name]; fn(mask); bpy.context.view_layer.update(); d = Vector((*OUTWARD[mask], 0)); p = Vector((-d.y, d.x, 0)); own = random.Random(mask * 7 + 3)
    slope = {k: own.uniform(-.10, .10) for k in range(-3, 4)}; u0 = (-.26, -.40, -.62)[state]; low = (.20, .16, .12)[state]
    def line(u, v):      # how high the wall still stands; uneven across, down in whole courses
        u += slope[max(-3, min(3, round(v * 5)))]
        if u < u0: return 9.
        q = min(1, (u - u0) / (.40 - u0)); return max(low, round(((G + .02) * (1 - q ** .85) + low * q) / ch) * ch)
    core_boxes = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher and o.name != 'rim']:
        P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); gone = []
        for c in parts(o):
            q = P[c]; us, vs = q @ np.array(d), q @ np.array(p); z0, z1 = q[:, 2].min(), q[:, 2].max(); wide = max(np.ptp(us), np.ptp(vs))
            if wide > .6 and z1 > .2: gone += c; core_boxes.append((us.min(), us.max(), vs.min(), vs.max(), z0, z1, o.data.materials[0])); continue      # the core and long slabs are built again in pieces
            if z1 > line(us.mean(), vs.mean()) + .035: gone += c
        if gone:
            b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in gone], context='VERTS'); b.to_mesh(o.data); b.free()
    place = lambda u, v: (d.x * u + p.x * v, d.y * u + p.y * v); ang = math.degrees(math.atan2(d.y, d.x)); tops = {}
    for a, b, c, e, z0, z1, m in core_boxes:
        nu, nv = max(1, round((b - a) / .10)), max(1, round((e - c) / .12))
        for i in range(nu):
            for j in range(nv):
                u, v = a + (i + .5) * (b - a) / nu, c + (j + .5) * (e - c) / nv; h = line(u, v); t = min(z1, h - .05)
                if (z1 - z0 < .15 and z1 > h) or t - z0 < .02: continue
                box((b - a) / nu + .002, (e - c) / nv + .002, t - z0, (*place(u, v), (z0 + t) / 2), m, None, (0, 0, ang))
                if h < 5: tops[(round(u, 2), round(v, 2))] = max(tops.get((round(u, 2), round(v, 2)), 0), t)
    mats = [mat(c, .95, noise=.28, scale=12, bump=.5) for c in cols]; rough = lambda s, at, flat=.7: box(s * own.uniform(.9, 1.5), s * own.uniform(.7, 1.1), s * flat, at, own.choice(mats), None, (own.uniform(-16, 16), own.uniform(-16, 16), own.uniform(0, 180)), s * .10)
    for (u, v), t in tops.items():      # the filling: broken stones in earth
        x, y = place(u, v)
        if own.random() < .72: rough(own.uniform(.08, .135), (x + own.uniform(-.03, .03), y + own.uniform(-.03, .03), t + .015))
        if own.random() < .5: ball(own.uniform(.05, .08), mat(core, 1, noise=.4, scale=14), None, (x, y, t), (1.2, 1.1, .45), seg=8)
        if own.random() < .10: tuft(x, y, t + .02, 6, .11)
    for k in range((13, 19, 26)[state]):      # what has come down lies at the foot
        u, v = own.gauss(.50, .12), own.uniform(-.56, .56); u = max(.30, min(.74, u)); s = own.uniform(.06, .15) * (1.15 if u < .5 else .85); rough(s, (*place(u, v), s * .30))
    for k in range(9): v = own.uniform(-.55, .55); tuft(*place(own.uniform(.44, .66), v), 0, 9, own.uniform(.09, .17))
    for k in range(16): u, v = own.uniform(.34, .72), own.uniform(-.6, .6); ball(own.uniform(.02, .045), mats[k % len(mats)], None, (*place(u, v), .012), (1.2, 1, .7), seg=7)


def bamboo_end(mask, state):
    """The palisade: the stakes get fewer and shorter, some lie on the bank, which runs out into the grass."""
    own = random.Random(mask + 40 * state); d = Vector((*OUTWARD[mask], 0)); p = Vector((-d.y, d.x, 0)); W.bank(0, 0, mask, top=.32); at = lambda u, v, z: Vector((d.x * u + p.x * v, d.y * u + p.y * v, z)); z0 = .30; log = mat('#7a5230', .9, noise=.35, scale=12, bump=.5, grain=(3, 3, .5)); keep = (1, .8, .5)[state]
    for k in range(8):
        u = -.5 + .125 * k; q = max(0, (u + .30) / .62); h = W.FENCE * (1 - .85 * q) * (keep if k else 1) * own.uniform(.86, 1.06); lean = own.uniform(-.05, .05) + .12 * q
        if (k in (5, 7) and state < 2) or (state == 2 and k in (2, 4, 5, 7)): continue
        a, b = at(u, 0, z0 - .12 - .10 * q), at(u + lean, own.uniform(-.06, .06) * (k > 0), z0 + h - .06 - .08 * q)
        if k == 4: rod(a, b, .070, log, r2=.066, seg=12); ball(.066, W.CUT(), None, b, (1, 1, .3), seg=10)
        else: W.pole(a, b, .059, own.choice(W.BAMBOO), tip=q < .5)
    o = -.075 if p.y > 0 or p.x < 0 else .075
    rod(at(-.5, -o if p.y < 0 else o, z0 + W.RAILS[0]), at(.02, o, z0 + W.RAILS[0] - .03), .026, mat('#a5803e', .7, noise=.2, scale=12), seg=7); rod(at(-.5, o, z0 + W.RAILS[1]), at(-.16 - .1 * state, o, z0 + W.RAILS[1] - .04), .026, mat('#a5803e', .7, noise=.2, scale=12), seg=7)
    for k in range((3, 5, 7)[state]): u, v, a = own.uniform(.12, .46), own.uniform(-.42, .42), own.uniform(-.7, .7); q = at(u, v, .10 if abs(v) > .3 else .16); e = at(math.cos(a) * .26, math.sin(a) * .26, own.uniform(-.03, .05)); W.pole(q - e, q + e, .048, own.choice(W.BAMBOO), tip=k % 2 == 0)      # stakes that have fallen over
    for k in range(5): ball(own.uniform(.03, .07), mat(own.choice(('#8d8172', '#7a6a55', '#9a6c42')), 1, noise=.3), None, at(own.uniform(.35, .6), own.uniform(-.4, .4), .02), (1.2, 1, .7), seg=8)
    for k in range(8): tuft(*at(own.uniform(.34, .6), own.uniform(-.45, .45), 0).xy, 0, 8, own.uniform(.10, .17))


# ------------------------------------------------------------------ the barrier: felled trees with their thorns, earth at the foot
def lines(mask):
    """The way of the barrier over its tile. Round a corner it goes straight from edge to edge, so that a slanting row is one line and no staircase."""
    E = {1: (-.5, 0), 2: (.5, 0), 4: (0, .5), 8: (0, -.5)}; on = [E[b] for b in E if mask & b]
    if mask == 0: return [((-.26, .10), (.26, -.10))]
    if len(on) == 1: return [(on[0], (-on[0][0] * .30, -on[0][1] * .30))]
    if len(on) == 2: return [(on[0], on[1])]
    return [(a, (0, 0)) for a in on] if len(on) == 4 else [(a, (-a[0], -a[1])) if (-a[0], -a[1]) in on else (a, (0, 0)) for a in on if a not in ((.5, 0), (0, .5)) or (-a[0], -a[1]) not in on]


def felled(mask, s=0., L=None, look=0):
    """s: 0 whole, 1 battered, 2 broken, 2.6 a heap of old wood. look: 0 most stakes, 1 trunks across and brushwood, 2 a leaning tree and boulders, so that a row is not one picture again and again."""
    own = random.Random(90 + mask + 100 * look); steep = mask in (6, 9); L = L or lines(mask); up, wide = 1 - .29 * s, 1 + .20 * s; fall = lambda q: own.random() < q * s
    n = 34; V, C, F = [], [], []; e1, e2, gr = lin('#5f4630'), lin('#7c5f42'), (lin('#6f7f36'), lin('#5c6d2c'), lin('#77743a'))
    far = lambda x, y: min(math.hypot(x - a[0] - (b[0] - a[0]) * t, y - a[1] - (b[1] - a[1]) * t) for a, b in L for t in (max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2))),))
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -.62 + 1.24 * i / n, -.62 + 1.24 * j / n; w = N3.noise(Vector((x * 6, y * 6, mask))); q = min(1, max(0, (.36 + .07 * w - far(x, y)) / .26)); V.append((x, y, .20 * q * q * (3 - 2 * q) + .02 * w * (q > 0) if q > .02 else -.03)); c = [a + (b - a) * own.random() for a, b in zip(e1, e2)]; C.append([v * own.uniform(.8, 1.1) for v in own.choice(gr)] if q < .3 and own.random() < .5 else c)
    F = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; mesh(V, [f for f in F if max(V[k][2] for k in f) > 0], mat('#ffffff', 1, vcol=True, noise=.35, scale=9, bump=.6), cols=C)
    bark = [mat(c, .95, noise=.45, scale=10, bump=.7, grain=(3, 3, .5)) for c in ('#6e5440', '#7d614a', '#5e4938', '#876c50')]; cut = [mat(c, .9, noise=.2, scale=20) for c in ('#a98558', '#97744a')]; twig = [mat(c, .95) for c in ('#64503c', '#776048', '#8a7253', '#544334')]; leaf = [mat(c, .95) for c in ('#5f6130', '#75683a', '#4d5529', '#7d6238')]
    def trunk(a, b, r, k): rod(a, b, r, bark[k % 4], r2=r * .86, seg=11); e = (b - a).normalized(); [rod(q, q + e * o, r * f, cut[k % 2], r2=r * f * .97, seg=11) for q, o, f in ((a, -.012, .97), (b, .012, .84))]; t = own.uniform(.25, .7); q = a.lerp(b, t); rod(q, q + Vector((own.uniform(-.1, .1), own.uniform(-.1, .1), .13)), r * .35, bark[k % 4], r2=r * .28, seg=7)      # with the stump of a branch
    def thorn(q, dirn, l, k):
        P = [q]; e = Vector(dirn).normalized()
        for i in range(4): e = (e + Vector((own.uniform(-.35, .35), own.uniform(-.35, .35), own.uniform(-.22, .30)))).normalized(); P.append(P[-1] + e * l / 4)
        for z in P: z.z = max(z.z, .03)
        tube(P, [.017, .015, .012, .008, .004], twig[k % 4], seg=5)
        for i in range(1, 5):
            for _ in range(2): v = Vector((own.uniform(-1, 1), own.uniform(-1, 1), own.uniform(-.4, 1))).normalized() * l * own.uniform(.16, .34); rod(P[i], P[i] + v, .0085, twig[(k + i) % 4], r2=.0015, seg=4)
        if k % 3 == 0: [ball(own.uniform(.022, .04), leaf[(k + i) % 4], None, P[i] + Vector((own.uniform(-.04, .04), own.uniform(-.04, .04), .01)), (1.3, 1, .5), seg=6) for i in (2, 3, 4)]
    for a, b in L:
        a, b = Vector((*a, 0)), Vector((*b, 0)); e = (b - a).normalized(); l = (b - a).length; o = Vector((-e.y, e.x, 0)); at = lambda t, v, z: a + e * (l * t) + o * v + Vector((0, 0, z)); f = l / 1.0
        for k, (v, z, r) in enumerate(((-.17, .24, .085), (.16, .24, .080), (-.02, .38, .075), (.09, .56, .055))):      # trunks one on the other, along the line
            low = fall(.34) or (s > 1 and k > 1); y0, y1 = own.uniform(-.05, .05), own.uniform(-.05, .05); zz = .15 + r * .5 if low else z; v2 = v + own.choice((-1, 1)) * .20 * low; w = own.uniform(-.16, .16) * low; m = (own.uniform(.25, .7) if s > 1.5 and own.random() < .7 else 1); trunk(at(-.04, v2 + y0 - w, zz), at((1.04) * m, v2 + y1 + w, zz + own.uniform(-.03, .05)), r, k + mask)
        for k in range((0, 2, 1)[look] + (steep and s == 0)):      # trunks thrown across, the leaning tree with its crown
            t, g = own.uniform(.2, .8), own.choice((-1, 1)); z = own.uniform(.34, .60) * up; q0, q1 = at(t, -g * own.uniform(.40, .50), z - .16), at(t + own.uniform(-.35, .35), g * own.uniform(.42, .56), z + (.12 if look < 2 else .34) * up); trunk(q0, q1, own.uniform(.058, .085), k + 2)
            for i in range(9 if look == 2 else 5): thorn(q0.lerp(q1, own.uniform(.55, 1)), o * g * .8 + Vector((own.uniform(-.8, .8), own.uniform(-.8, .8), own.uniform(-.1, .7))), own.uniform(.24, .42), 3 * i)
        if look == 2:
            for k in range(5): g = own.choice((-1, 1)); q = at(own.random(), g * own.uniform(.24, .42), .05); c = own.uniform(.07, .13); box(c * 1.3, c, c * .9, q, mat(own.choice(('#8d8172', '#7b7062', '#9b8e7c')), .95, noise=.3, scale=10, bump=.6), None, [own.uniform(-25, 25) for _ in 'xyz'], c * .18)
        many = max(2, round((8, 5, 4)[look] * f * (.75 if steep else 1)))
        for k in range(many):      # pointed stakes, crossed, that lean out to both sides
            t = (k + .5) / many + own.uniform(-.06, .06); g = -1 if k % 2 else 1; h = own.uniform(.42, 1.0) * up; lie = fall(.36); j = own.uniform(-.05, .05); q0, q1 = at(t, -g * .20, .08), at(t + j / max(l, .3), g * (.24 + .05 * k % .07) * wide, .10 + h)
            if lie: a_ = own.uniform(0, PI2); q0 = at(t, g * own.uniform(.05, .34), .13); q1 = q0 + Vector((math.cos(a_) * .42, math.sin(a_) * .42, own.uniform(-.06, .10))); q1.z = max(q1.z, .06)
            r = own.uniform(.030, .042); rod(q0, q1, r, bark[(k + 1) % 4], r2=r * .9, seg=8); e_ = (q1 - q0).normalized()
            if not (s > 0 and k % 3 == 1): rod(q1, q1 + e_ * .10, r * .9, cut[k % 2], r2=.003, seg=8)
        for k in range(round(40 * f * (1 - .20 * s))):
            t = own.random(); g = own.choice((-1, 1)); thorn(at(t, g * own.uniform(0, .20), own.uniform(.14, .72) * up), o * g * own.uniform(.4, 1.2) + e * own.uniform(-.8, .8) + Vector((0, 0, own.uniform(-.1, .75) * up)), own.uniform(.26, .46), k)
        for k in range(round(14 * f)): t, g = own.random(), own.choice((-1, 1)); q = at(t, g * own.uniform(.28, .42), 0); tuft(q.x, q.y, .02, 6, own.uniform(.08, .15)) if k % 2 else ball(own.uniform(.02, .05), mat(own.choice(('#6b5038', '#7f6246', '#8d8172')), 1, noise=.3), None, (q.x, q.y, .03), (1.2, 1, .7), seg=7)


# ------------------------------------------------------------------ sheets
def draw(jobs, up, wide, colours_, green=False):
    """jobs: functions. All pictures with one palette, close together on one sheet."""
    Wd, Hd, AX, AY = fit(wide, up + 40, wide // 2, up); fr = []; only = os.environ.get('MASKS')
    for k, fn in enumerate(jobs):
        if only and str(k) not in only.split(','): continue
        rnd.seed(40 + k); g = scene(Wd, Hd, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; fn(); rgb, cov, sh = render_layers(g, Wd, Hd); fr.append((*crisp(rgb, cov), sh * 0)); print('drawn', k, flush=True)
    pal = palette_of([f[:2] for f in fr], colours_); pos, cut, x, y, row = [], [], 0, 0, 0
    for f in fr:
        im = sprite(*f, pal); b = im.getchannel('A').getbbox(); im = im.crop(b)
        if b[0] == 0 or b[1] == 0 or b[2] == Wd or b[3] == Hd: print('CLIPPED', b, (Wd, Hd))
        if x + im.width > 1100: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); cut.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(q[0] + q[2] for q in pos), y + row)); [a.paste(im, q[:2]) for im, q in zip(cut, pos)]; os.path.exists(TMP) and os.remove(TMP); return a, pos


def write(name, a, pos, group, more):
    save_png(a, os.path.join(OUT, name + '.png')); e = {'file': name + '.png', 'pixel': DENS, 'frames': pos, **more}
    if group == 'buildings': e.update(w=pos[0][2], h=pos[0][3], ax=pos[0][4], ay=pos[0][5])
    json.dump({'group': group, 'entry': e}, open(os.path.join(OUT, name + '.json'), 'w')); v = Image.new('RGBA', a.size, (112, 100, 62, 255)); v.alpha_composite(colours(a)); v.resize((a.width * 2, a.height * 2), 0).convert('RGB').save(os.path.join(OUT, name + '_view.png')); print('done', name, a.size)


if __name__ == '__main__':
    if WHAT.startswith('wall_end'):
        one = bamboo_end if WHAT == 'wall_end' else lambda m, s: stone_end(WHAT, m, s); a, pos = draw([lambda m=m, s=s: one(m, s) for m in (1, 2, 4, 8) for s in range(3)], 104, 116, 72); write(WHAT, a, pos, 'buildings', {'per': 3})
        if WHAT.endswith('a3'):
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); from basalt import dark
            q = np.array(a); c, i = np.unique(q.reshape(-1, 4), axis=0, return_inverse=True); c = np.array([v if v[3] < 200 or (v[1] >= .96 * v[0] and v[2] < .74 * v[1]) else (*dark(*map(int, v[:3])), v[3]) for v in c], np.uint8); write('wall_end_a5', Image.fromarray(c[i.reshape(-1)].reshape(q.shape)), pos, 'buildings', {'per': 3})      # the grass stays green
    elif WHAT == 'wall_a7': write(WHAT, *draw([lambda m=m, v=v: felled(m, look=v) for v in range(3) for m in range(16)], 80, 116, 64), 'buildings', {})
    elif WHAT == 'wall_a7_hurt': write(WHAT, *draw([lambda m=m, s=s: felled(m, s) for m in range(16) for s in (1, 2)], 80, 116, 64), 'hurts', {'per': 2})
    elif WHAT == 'wall_a7_fall': write(WHAT, *draw([lambda s=s: felled(9, s, [((-.40, .40), (.40, -.40))]) for s in (1.4, 1.7, 2., 2.3, 2.5, 2.7)], 80, 150, 64), 'falls', {})
    else: sys.exit(__doc__)
