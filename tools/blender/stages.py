"""Resources being used up: every tree cut, falling and lying; rock broken down; fruit picked; the rice field through its season.

    python3 tools/blender/stages.py <outdir> tree0        tree0 ... tree14, stone, iron, berry, farm
    python3 tools/blender/kit.py <outdir> install         as for all other scenery
Each makes one sheet <name>_s.png with an entry in the manifest's `stages` (frames: x, y, w, h, ax, ay). The order of the frames is what
js/sprites.js counts on: see TREE below for trees; rock and fruit: `looks` rows of `n` stages, the last one being what is left at the end;
farm: ploughed, sprouting, green, turning, ripe, seven steps of reaping, spent, burnt.
ONLY=0,7 renders just some frames, for testing.
"""
from kit import *
from core import OUT, WHAT, SPR, TMP
import core as pa, bmesh
UP = Vector((0, 0, 1)); NP = np.array
ONLY = [int(x) for x in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None


def setup(up, down, left, right):
    W, H, AX, AY = fit(left + right, up + down, left, up); g = scene(W, H, AX, AY); s = bpy.context.scene
    s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
    return g, W, H, AX, AY


def trim(ground):
    """Render only what the model and its shadow cover."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); P = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render and o != ground and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); m = NP(o.matrix_world); P.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    P = np.concatenate(P); Q = P + np.maximum(P[:, 2:], 0) * NP([.28, .60, -1.]); m = NP(sc.camera.matrix_world.inverted()); W, H = sc.render.resolution_x, sc.render.resolution_y; u = np.concatenate([P, Q]) @ m[:3, :3].T + m[:3, 3]
    k = max(W, H) / sc.camera.data.ortho_scale; x, y = u[:, 0] * k + W / 2, u[:, 1] * k + H / 2; r, pad = sc.render, 8 * SS
    r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x = max(0, (x.min() - pad) / W), min(1, (x.max() + pad) / W); r.border_min_y, r.border_max_y = max(0, (y.min() - pad) / H), min(1, (y.max() + pad) / H)


def take(ground, W, H): trim(ground); rgb, cov, sh = render_layers(ground, W, H); rgb, s = crisp(rgb, cov); return rgb, s, sh


def base_colours(n):
    """The colours of the picture that is in the game already, so that nothing changes its hue when a stage takes over."""
    a = NP(Image.open(os.path.join(SPR, n + '.png')).convert('RGBA')).reshape(-1, 4); c, k = np.unique(a[a[:, 3] == 255][:, :3], axis=0, return_counts=True); return c.astype(np.float32)


def pack(fr, AX, AY, pal, extra, cut={}, width=2048):
    """cut: frame -> first row to keep. A frame of None is left empty."""
    ims, pos, at = {}, {}, {}
    for n, f in enumerate(fr):
        if f is None: continue
        im = sprite(*f, pal)
        if n in cut: a = NP(im); a[:cut[n]] = 0; im = Image.fromarray(a)
        b = im.getchannel('A').getbbox()
        if b[0] == 0 or b[1] == 0 or b[2] == im.width or b[3] == im.height: print('CLIPPED', WHAT, n, b, im.size)
        ims[n] = im.crop(b); at[n] = [AX - b[0], AY - b[1]]
    x = y = row = 0
    for n in sorted(ims, key=lambda n: -ims[n].height):
        w, h = ims[n].size
        if x + w > width: x, y, row = 0, y + row + 1, 0
        pos[n] = [x, y, w, h]; x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (max(p[0] + p[2] for p in pos.values()), max(p[1] + p[3] for p in pos.values())))
    for n, p in pos.items(): sheet.paste(ims[n], p[:2])
    name = WHAT + '_s'; save_png(sheet, os.path.join(OUT, name + '.png'))
    json.dump({'group': 'stages', 'entry': dict(extra, file=name + '.png', pixel=DENS, frames=[pos[n] + at[n] if n in pos else [0] * 6 for n in range(len(fr))])}, open(os.path.join(OUT, name + '.json'), 'w'))
    # preview: every frame on one line of ground
    v = Image.new('RGBA', (sum(i.width + 14 for i in ims.values()), max(a[1] for a in at.values()) + max(ims[n].height - at[n][1] for n in ims) + 10), (98, 128, 58, 255)); x = 0; top = max(a[1] for a in at.values())
    for n in sorted(ims): v.alpha_composite(colours(ims[n]), (x, top - at[n][1])); x += ims[n].width + 14
    v.convert('RGB').save(os.path.join(OUT, name + '_view.png')); print('done', name, sheet.size, os.path.getsize(os.path.join(OUT, name + '.png')))


# ------------------------------------------------------------------ trees
# frames of a tree: 0-1 the foot of the standing tree with a growing notch (drawn over the lower rows of the ordinary picture), 2-7 the fall,
# 8 lying whole, 9 lopped, 10 half the trunk, 11 the last length, 12 fresh stump, 13 weathered stump
LEAN = (5, 13, 27, 47, 71, 90)       # degrees, for each picture of the fall
HIGH = {'tree1': .34, 'tree5': .34, 'tree8': .52, 'tree6': .24, 'tree7': .24, 'tree3': .30}      # where it is cut
LONG = {'tree0': (2.15, 1.30, .62), 'tree4': (2.15, 1.30, .62), 'tree1': (1.45, 1.0, .55), 'tree5': (1.45, 1.0, .55), 'tree2': (2.45, 1.45, .68), 'tree12': (2.5, 1.5, .70), 'tree11': (1.75, 1.15, .58), 'tree6': (2.0, 1.25, .62), 'tree7': (1.75, 1.1, .58), 'tree8': (1.35, .95, .55)}
# The trees of trees.py and palms.py (teak_1 ...): the fall itself is not drawn beforehand, js/using.js tips the picture over; so frames 2-7 stay empty.
CUT = dict(banyan=.42, peepal=.42, tamarind=.42, semal=.58, arjuna=.44, mango=.32, bamboo=.24, bananas=.26, banana=.26)
WOOD = dict(palmyra='#d0a068', coconut='#dcb27c', datepalm='#d0a068', date='#d0a068', areca='#d8b884', bamboo='#d8cf8e', bananas='#dfe0b4', banana='#dfe0b4', mango='#e8bd80', palash='#ecc89a', teak='#c99a5a', sal='#c88a5c', babul='#c0764c', shisham='#b07a4a', jackfruit='#e0b84e', tamarind='#dcb488', arjuna='#c9a080', semal='#ecdcc0', deodar='#e4bc84', chir='#e8c088')
PALMS = ('palmyra', 'coconut', 'datepalm', 'date', 'areca', 'bananas', 'banana')
LEFT = ('tree3', 'tree4', 'tree5', 'tree7', 'tree9', 'tree13', 'tree14')      # so that a wood does not fall all one way
PALE = {'tree2': '#d0a068', 'tree12': '#dcb27c', 'tree11': '#d0a068', 'tree6': '#d8cf8e', 'tree7': '#d8cf8e', 'tree3': '#e8bd80', 'tree10': '#ecc89a', 'tree14': '#ecc89a'}


def clipped(o, planes, cap, limit=None):
    """A copy of the object, cut by planes (point, normal of the side taken away); the cuts show the wood inside."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts[:])
    for co, no in planes:
        no = Vector(no).normalized(); g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        if not g: break
        e = [x for x in bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector(co), plane_no=no, clear_outer=True)['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        left = set(e)
        while left:         # one lid for each stem
            loop, todo = set(), [left.pop()]
            while todo:
                x = todo.pop(); loop.add(x)
                for v in x.verts:
                    for y in v.link_edges:
                        if y in left: left.discard(y); todo.append(y)
            for f in bmesh.ops.contextual_create(bm, geom=list(loop))['faces']: f.material_index = 1; f.smooth = False
    if not bm.faces: bm.free(); return None
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(o.data.materials[0]); me.materials.append(cap)
    return link(bpy.data.objects.new('cut', me), None)


class Piece:
    """Something that moves with the falling tree: rests where it stood, posed for each picture."""
    def __init__(self, o, leaf=False, normals=None):
        self.o, self.leaf = o, leaf; n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', v); m = NP(o.matrix_world); self.v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; o.matrix_world = Matrix()
        self.n = None if normals is None else NP(normals, dtype=np.float32); self.c = None
        if 'col' in o.data.color_attributes: c = np.empty(n * 4, np.float32); o.data.color_attributes['col'].data.foreach_get('color', c); self.c = c.reshape(-1, 4)
        bm = bmesh.new(); bm.from_mesh(o.data); a = sum(f.calc_area() for f in bm.faces); self.thick = 2 * abs(bm.calc_volume()) / max(a, 1e-6); bm.free()

    def put(self, v, n=None, c=None):
        self.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
        if c is not None: self.o.data.color_attributes['col'].data.foreach_set('color', c.astype(np.float32).ravel())
        self.o.data.update()
        if n is not None: self.o.data.normals_split_custom_set_from_vertices(n.tolist())


def glow(col):
    """Fresh wood inside a notch: it would lie in its own shadow and look like a hole, so it gives a little light."""
    m = mat(col, .71, noise=.22, scale=31); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = .85; return m


def falls_left(name): return sum(map(ord, name)) % 2 == 1      # also in js/trees.js (left)


def lit(n):
    s = NP((-.233, -.50, .833)); return .42 + .92 * np.maximum(0, .5 + .5 * n @ s) ** 1.7


def tree():
    import scenery as sc
    kind = WHAT.split('_')[0]; new_ = '_' in WHAT
    if new_:
        import trees
        kinds = dict(trees.KINDS); globals()['sprite'] = trees.clean
        if WHAT not in kinds or os.path.exists(os.path.join(os.path.dirname(trees.__file__), 'palms.py')):
            import palms
            kinds.update(palms.KINDS)
        t = kinds[WHAT]; left = falls_left(WHAT); wide_ = t.get('side', 170) // 2
    else: t = sc.KINDS[WHAT]; left = WHAT in LEFT
    pa.rnd.seed(t.get('seed', 4)); up = t.get('up', 150) + 12; long_, near_ = (int(up * 1.15 + 60), max(130, wide_)) if new_ else (260, 130)
    g, W, H, AX, AY = setup(up, max(130, int(wide_ * .8)) if new_ else 130, *((long_, near_ + 40 if new_ else near_) if left else (near_, long_ + (40 if new_ else 0)))); t['fn']()
    src = [o for o in bpy.data.objects if o.type == 'MESH' and o != g]; r = random.Random(t.get('seed', 4) + 77); U = r.uniform
    h = CUT.get(kind, .30) if new_ and not t.get('seat') else .52 if new_ else HIGH.get(WHAT, .28); PALE_ = WOOD.get(kind, '#f0cc92') if new_ else PALE.get(WHAT, '#f0cc92'); fig = WHAT in ('tree1', 'tree5') or kind == 'banyan'; a = R(243 if left else 27); D = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-D.y, D.x, 0)); cane = WHAT in ('tree6', 'tree7') or kind == 'bamboo'; palm = WHAT in ('tree2', 'tree11', 'tree12') or kind in PALMS; tall_ = (up - 50) / 39.2; LONG_ = (tall_ * .52, tall_ * .34, .62) if new_ else LONG.get(WHAT, (1.65, 1.05, .55))
    pale = mat(PALE_, .7, noise=.22, scale=30, grain=(1, 1, 1)); open_ = glow(PALE_); grey = mat('#8f8472', .95, noise=.45, scale=24); hold = {}
    zs = {o: [(o.matrix_world @ v.co) for v in o.data.vertices] for o in src}; low = {o: min(p.z for p in P) for o, P in zs.items()}; high = {o: max(p.z for p in P) for o, P in zs.items()}
    bpy.context.view_layer.update()
    trunk = [o for o in src if low[o] < h - .02 and high[o] > .62 and o.name not in sc.LEAVES]
    mid = lambda o: sum((p for p in zs[o] if p.z < h + .12), Vector()) / max(1, sum(p.z < h + .12 for p in zs[o]))
    hang = [o for o in trunk if Vector(mid(o)[:2]).length > .42 and fig]; trunk = [o for o in trunk if o not in hang]
    if new_ and not fig and len(trunk) > 1 and max((mid(o) - mid(trunk[0])).length for o in trunk) > .12: cane = True      # several stems from one foot are cut one after the other
    foot = [o for o in src if high[o] <= .62 and o not in trunk]; crown = [o for o in src if o not in trunk and o not in foot]
    ring = [clipped(o, [((0, 0, h), UP), ((0, 0, h - .05), -UP)], pale) for o in trunk]; Q = [v.co.copy() for o in ring for v in o.data.vertices]
    for o in ring: bpy.data.objects.remove(o)
    C = sum(Q, Vector()) / len(Q); C.z = 0; rad = max((q - C).dot(D) for q in Q); wide = max(abs((q - C).dot(side)) for q in Q); P0 = Vector((C.x, C.y, h))
    # chips of wood on the ground, more of them at every stage, and trodden leaves
    litter = []
    def strew(n, reach, stage, m=None, s=1., at=(0, 0)):
        for _ in range(n):
            b, q = U(0, 6.283), rad + U(.04, reach); p = C + Vector((q * math.cos(b) + at[0], q * math.sin(b) + at[1], 0)); o = box(U(.03, .075) * s, U(.02, .035) * s, .012 * s, (p.x, p.y, .012), m or r.choice(chips), rot=(U(-14, 14), U(-14, 14), U(0, 180))); litter.append((o, stage))
    chips = [mat(c, .9) for c in ('#e3c494', '#cfa86f', '#b98f5c', '#8f7350')]; leafm = [mat(c, .9) for c in (('#c4602a', '#8a4420', '#96702e') if WHAT in ('tree10', 'tree14') or kind == 'palash' and t.get('flower', True) else ('#b8ad5c', '#8d8a44', '#a39a56') if cane else ('#58702e', '#6f6c34', '#46602a', '#745c30'))]
    strew(14, .20, 0); strew(20, .32, 1); strew(26, .42, 9); strew(22, .5, 10); strew(18, .5, 11)
    for k in range(70): q = U(.35, 1.0) * LONG_[0]; w = r.gauss(0, .26); p = C + D * q + side * w; litter.append((box(U(.04, .07), U(.02, .035), .008, (p.x, p.y, .010), r.choice(leafm), rot=(U(-20, 20), U(-20, 20), U(0, 180))), 9))
    old = []
    for k in range(26 if WHAT != 'tree8' and not t.get('seat') else 12):      # grass comes up round an old stump, and it sprouts again
        b = U(0, 6.283); p = C + Vector((math.cos(b), math.sin(b), 0)) * (rad + U(.03, .16)); old.append(rod(p, p + Vector((U(-.05, .05), U(-.05, .05), U(.07, .17))), .012, mat(r.choice(('#6f8f3a', '#86a046', '#587a30')), .8), r2=.002, seg=4))
    n0 = len(bpy.data.objects); V = P0 + (D * .4 + Vector((.7071, -.7071, 0))) * rad * 1.0
    if not palm:
        shoots = [(V.x + U(-.04, .04), V.y + U(-.04, .04), h * U(.35, .95), U(.035, .055), .8) for _ in range(5)]; f = sc.foliage(shoots, ['#7fa03c', '#93b048'], L=.055, wide=.6, blades=5, core=0, warm='#b4c050', cool='#2c5a20'); old.append(f)
    ALL = lambda: [o for o in bpy.data.objects if o.type == 'MESH' and o != g]
    def show(objs, stage, weathered=False):
        S = set(objs) | {o for o, s in litter if s <= stage and not weathered} | (set(old) if weathered else set())
        for o in ALL(): o.hide_render = o not in S
    N = 14; fr = [None] * N; want = lambda n: (ONLY is None or n in ONLY) and not (new_ and 1 < n < 8); cutrow = {}
    nd = (D * .75 + Vector((.7071, -.7071, 0)) * .8).normalized()       # the notch opens towards the fall, turned a little to the viewer
    for n, deep in ((0, .42), (1, .72)):
        if not want(n): continue
        co = P0 + nd * (rad - 2 * rad * deep); new = []; slope = 1.25 if n else 1.1
        for o in trunk:
            for q in ([(P0, UP)], [(P0, -UP), (co, Vector((nd.x, nd.y, -1 / slope * 1.0)))]):
                x = clipped(o, q, open_)
                if x: new.append(x)
        if WHAT == 'palmyra_3':      # a notch for each trunk, the nearer one first
            for o in new: bpy.data.objects.remove(o)
            new = []
            for o in trunk:
                c_ = mid(o); c_.z = h; w_ = [q for q in zs[o] if q.z < h + .15]; r_ = (max(q.x for q in w_) - min(q.x for q in w_)) / 2; e_ = deep if (c_ - C).dot(nd) > 0 else deep - .40; e_ = max(e_, .04)
                for q in ([(c_, UP)], [(c_, -UP), (c_ + nd * (r_ - 2 * r_ * e_), Vector((nd.x, nd.y, -1 / slope)))]):
                    x = clipped(o, q, open_)
                    if x: new.append(x)
        elif cane:            # some canes are through and gone, not one great notch
            gone = {o for o in trunk if (mid(o) - C).dot(nd) > rad * (1 - 1.1 * deep)}
            for o in new: bpy.data.objects.remove(o)
            new = [o for o in trunk if o not in gone] + [x for x in (clipped(o, [((0, 0, h + U(-.05, .05)), UP)], pale) for o in gone) if x] + [x for x in (clipped(o, [((0, 0, .62), -UP)], pale) for o in gone) if x]
        if fig: new.append(rod(C + UP * .1, P0 + UP * -.01, rad * .62, mat('#8a6a40', 1), seg=14)); new[-1].data.materials[0] = open_
        show(new + foot + crown + hang, n); fr[n] = take(g, W, H)
        cutrow[n] = max(0, round(AY - (h + (.62 if cane else .60)) * .866 * PPU)); hold[n] = [o for o in new if o not in src]
    for k in hold.values():
        for o in k: bpy.data.objects.remove(o)
    # what stays and what goes
    stay = [x for x in (clipped(o, [(P0, UP)], pale) for o in trunk + foot) if x]; dead = [x for x in (clipped(o, [(P0, UP)], grey) for o in trunk + foot) if x]
    if fig:      # fused stems: solid wood between them; hanging roots snap and leave their feet standing
        for x, m in ((stay, pale), (dead, grey)): x.append(rod(C + UP * .05, P0 - UP * .012, rad * .66, m, seg=16))
        for o in hang: k = U(.12, .42); stay.append(clipped(o, [((0, 0, k), UP)], pale)); dead.append(clipped(o, [((0, 0, k * .7), UP)], grey))
        hang = [x for x in (clipped(o, [((0, 0, U(.80, 1.05)), -UP)], pale) for o in hang) if x]
    elif not cane:
        for k in (.34, .66): stay.append(tube(ringpts(rad * k * 1.05, rad * k * 1.05, h + .002, cx=C.x, cy=C.y, n=14), .0045, mat('#a8763e', .9), seg=4, closed=True))
    if not cane:
        for _ in range(9): p = P0 + D * rad * U(.45, .85) + side * wide * U(-.6, .6); stay.append(rod(p - UP * .03, p + UP * U(.03, .10) + D * .02, U(.012, .022), pale, r2=.003, seg=5))     # the hinge tears
    move = [Piece(x) for x in (clipped(o, [(P0, -UP)], pale) for o in trunk) if x]
    core_ = set(id(p) for p in move)
    for o in crown + hang: move.append(Piece(o, o.name in sc.LEAVES, sc.LEAVES.get(o.name)))
    top = max(p.v[:, 2].max() for p in move) - h; d, s_ = NP(D), NP(side); hinge = NP(P0) + d * rad * .6; rng = np.random.default_rng(3)
    for p in move: p.at, p.ring, p.more = (hinge, d, s_, rad), False, None
    if WHAT == 'palmyra_3':      # two trunks that stand apart: each breaks over its own foot, and the one behind falls past the other's stump
        cs = []
        for p in move:
            if id(p) in core_: q = p.v[p.v[:, 2] < h + .15]; cs.append((p.v, NP([q[:, 0].mean(), q[:, 1].mean(), h]), float(np.ptp(q[:, 0])) / 2))
        far = min(range(len(cs)), key=lambda k: cs[k][1] @ d); ahead = max((c[1] - cs[far][1]) @ s_ for c in cs); own = []
        for k, (v_, c_, r_) in enumerate(cs):
            b_ = a + (R(-24 if ahead > 0 else 24) if k == far else 0); d_ = NP([math.cos(b_), math.sin(b_), 0.]); own.append((c_ + d_ * r_ * .6, d_, NP([-d_[1], d_[0], 0.]), r_))
        for p in move:
            m_ = p.v.mean(0); k = min(range(len(cs)), key=lambda k: np.linalg.norm(cs[k][0] - m_, axis=1).min()); p.at = own[k]; V_ = cs[k][0]; e_ = V_[V_[:, 2] > V_[:, 2].max() - .06].mean(0) - own[k][0]
            f_ = math.degrees(math.atan2(e_ @ own[k][1], e_[2])); p.ring = m_[2] < V_[:, 2].max() - .12 and np.ptp(p.v[:, 2]) < .12; p.more = (90 - f_ + math.degrees(math.asin(min(1, (h - .14) / np.linalg.norm(e_)))), 90 - f_)      # the leaning trunk comes to rest with its top on the ground; lopped, it lies flat
    if WHAT == 'coconut_1':      # its bent trunk would sink into the ground: it comes to rest where it touches
        V_ = np.concatenate([p.v for p in move if id(p) in core_ and len(p.v)]) - hinge
        def flat_(drop, far):
            x, z = V_ @ d, V_[:, 2]; k = (z > .25) & (z < far)
            for g_ in np.arange(112, 55, -.5):
                if (z * np.cos(np.radians(g_)) - x * np.sin(np.radians(g_)) + hinge[2] - drop)[k].min() > .02: return g_
            return 60.
        both = (flat_(0, 99), flat_(max(0, h - rad * .95), LONG_[0] + .1)); print('rest', both)
        for p in move: p.more = both
    def pose(p, deg, fast=0., squash=0., lie=0., wilt=0., thin=None):
        """Tip over the hinge. fast: how far the crown trails behind; squash: the crown giving way on the ground; lie: slid off the stump."""
        hinge, d, s_, rad = p.at; deg = deg if not p.more or deg < 90 else p.more[1 if lie else 0]; v = p.v - hinge; L = np.linalg.norm(v, axis=1); th = np.radians(deg - fast * (L / top) ** 1.5 * (1 if p.leaf or p.thick < .03 else .25)); x, z, y = v @ d, v[:, 2], v @ s_
        ca, sa = np.cos(th), np.sin(th); X, Z = x * ca + z * sa, z * ca - x * sa; Z += hinge[2]; X += lie * .16; Z -= lie * max(0, h - rad * .95)
        if squash and not p.ring and (p.leaf or p.thick < .035): Z = np.where(Z > .15, .15 + (Z - .15) * (1 - squash), Z)
        c = .13; under = Z < c; dep = np.where(under, c - Z, 0); Z = np.where(under, c * np.exp(-dep / .20), Z); Z = np.maximum(Z, .012 + (.05 * rng.random(len(Z)) if p.leaf and len(Z) > 300 else 0))      # what would be under the ground is pressed flat and spread
        y = y + np.sign(y) * np.minimum(dep, .8) * .30; w = hinge * (1, 1, 0) + np.outer(X, d) + np.outer(y, s_) + np.outer(Z, (0, 0, 1)); nn = cc = None
        if p.n is not None:
            a_, b_, z_ = p.n @ d, p.n @ s_, p.n[:, 2]; nn = np.outer(a_ * ca + z_ * sa, d) + np.outer(b_, s_) + np.outer(z_ * ca - a_ * sa, (0, 0, 1)); nn[:, 2] += .15; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            cc = p.c.copy(); cc[:, :3] *= (np.clip(lit(nn) / lit(p.n), .72, 1.9) * (1 + .22 * min(1, deg / 90)))[:, None] * (.74 + .26 * np.clip(w[:, 2:] / .5, 0, 1))
            q = w.reshape(-1, 4, 3); back = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]) @ NP([.612, -.612, .5]) < 0; nn[np.repeat(back, 4)] *= -1      # a leaf seen from behind catches the same light
        elif p.leaf and p.c is not None: cc = p.c.copy()
        if cc is not None and wilt: L_ = cc[:, :3].mean(1, keepdims=True); cc[:, :3] = cc[:, :3] * (1 - wilt) + L_ * NP([1.45, 1.10, .50]) * wilt
        if thin is not None and len(w) > 300:          # most leaves have gone with the branches
            k = len(p.o.data.polygons[0].vertices) if new_ else 4 if p.n is not None else 5; off = np.repeat(rng.random(len(w) // k + 1) > thin, k)[:len(w)]; w[off] = (0, 0, -.6)
            if p.n is None and not palm: pass
        p.put(w, nn, cc); return w
    objs = [p.o for p in move]
    rest = 90 + math.degrees(math.atan2(h * .9, top * .75))
    for n, deg in enumerate(LEAN, 2):
        if not want(n): continue
        end = n == 7
        for p in move: pose(p, rest if end else deg, (0, 1.5, 4, 7, 9, -6)[n - 2], 0 if end else .12 if n == 6 else 0)
        show(objs + stay, 1); fr[n] = take(g, W, H)
    if want(8):
        for p in move: pose(p, rest, 0, .42)
        show(objs + stay, 1); fr[8] = take(g, W, H)
    # lopped, then shorter and shorter
    J = LONG_
    for n, ln in zip((9, 10, 11), J):
        if not want(n): continue
        logs = []; g_ = 1 if n > 9 else .6
        for p in move:
            main = id(p) in core_
            if p.leaf:
                if n == 9 and not palm:
                    if len(p.v) > 300: w = pose(p, 90, 0, .72, g_, .45, .16); logs.append(p.o)
                elif n == 9: w = pose(p, 90, 0, .7, g_, .55); logs.append(p.o) if WHAT != 'tree2' else None
                continue
            if not main and (p.thick < .032 or n > 9): continue
            pose(p, 90, 0, 0, g_); P_, D_ = (P0, D) if WHAT != 'palmyra_3' else (Vector(p.at[0]), Vector(p.at[1])); q = P_ + D_ * (ln if main else ln * .8 + U(-.15, .1)); logs.append(clipped(p.o, [(q + D_ * (U(-.12, .12) if cane else 0), D_ + UP * (.12 if not cane else 0))], pale))
        logs = [o for o in logs if o]
        if palm and n == 9:         # only a few dead leaves of a palm stay
            for o in [o for o in logs if o.name in sc.LEAVES]: logs.remove(o)
        show(logs + stay, n); fr[n] = take(g, W, H)
        for o in logs:
            if o not in objs: bpy.data.objects.remove(o)
    if want(12): show(stay, 11); fr[12] = take(g, W, H)
    if want(13):
        show(dead, 0, True); fr[13] = take(g, W, H); x = fr[13][0]; L = x.mean(-1, keepdims=True); k = L * NP([1.0, .97, .88]); fr[13] = (np.where(x[..., 1:2] > x[..., :1] * 1.03, x, x * .55 + k * .40), *fr[13][1:])      # rain and sun take the colour
    have = [f for f in fr if f is not None]; pal = palette_of([f[:2] for f in have], 60); pal = np.concatenate([base_colours(WHAT), pal]) if not new_ else pal      # (the new trees are freshened together with their pictures: trees.py install)
    extra = {'foot': {str(n): AY - c for n, c in cutrow.items()}}
    if new_: extra['tip'] = [round((C @ Vector((.7071, .7071, 0))) * PPU), round((h * .866 + C @ Vector((-.35355, .35355, 0))) * PPU)]      # where it breaks: right of and above the anchor
    pack(fr, AX, AY, pal, extra, cutrow)


# ------------------------------------------------------------------ rock, ore and fruit
# five pictures: four of less and less, then what is left on the ground when all is gone
SPARED = {'stone': ((.66, 1, 1, .8, 1, 1, 1), (.42, .55, .9, .55, .8, 1, 1), (.20, .34, .40, .34, .5, .7, .6), (.09, .16, .10, .16, .22, .3, 0), (0, 0, .05, 0, .07, .16, 0)),
          'iron': ((.66, 1, 1, .8, 1, 1, 1), (.42, .56, .9, .55, .8, 1, 1), (.20, .32, .40, .36, .5, .7, .6), (.09, .14, .12, .16, .22, .3, 0), (0, 0, .05, 0, .07, .16, 0))}


def heaps():
    import scenery as sc
    fr = []; up = 110; what = WHAT.rstrip('23')      # stone2, stone3 ...: other looks of the same thing
    for n in range(5):
        if ONLY is not None and n not in ONLY: fr.append(None); continue
        pa.rnd.seed(sc.KINDS[WHAT].get('seed', 4)); sc.FRUIT.clear(); sc.LEAVES.clear() if hasattr(sc.LEAVES, 'clear') else None; g, W, H, AX, AY = setup(up, 70, 100, 110); r = random.Random(9)
        if what == 'berry':
            sc.bush(); keep = (.62, .32, .12, 0, 0)[n]
            for i, f in enumerate(list(sc.FRUIT)):
                if r.random() > keep: bpy.data.objects.remove(bpy.data.objects[f])
            if n == 4:       # stripped: most leaves gone, twigs bare
                for o in [o for o in bpy.data.objects if o.name in sc.LEAVES]:
                    k = 4 if len(o.data.vertices) % 4 == 0 else 5; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); off = np.repeat(np.random.default_rng(2).random(len(v) // k + 1) > .22, k)[:len(v)]; v[off] = (0, 0, -.6); o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
        else:
            sc.KINDS[WHAT]['fn'](SPARED[what][n]); fresh = {'stone': ('#d9cfb6', '#c8bb9c', '#e6dec9'), 'iron': ('#efeadf', '#ffcf2e', '#7b6a58', '#f5b51c')}[what]      # gold rock: quartz, gold, brown rock
            for i in range((14, 26, 36, 40, 34)[n]):       # broken pieces round about
                b, q = r.uniform(0, 6.283), r.uniform(.12 if n > 2 else .40, .72); s = r.uniform(.022, .060) * (1 if n < 4 else .75); c = lin(r.choice(fresh)); sc.rock((s, s * r.uniform(.6, .95), s * r.uniform(.7, 1.1)), (q * math.cos(b), q * math.sin(b)), lambda p, nn, c=c: sc.shade(c, .66 + .28 * max(0, nn.z)), 6, b)
        fr.append(take(g, W, H))
    have = [f for f in fr if f is not None]; pal = np.concatenate([base_colours(WHAT), palette_of([f[:2] for f in have], 40)]); pack(fr, AX, AY, pal, {})


# ------------------------------------------------------------------ the rice field through its season
# mud, sprouting, green, turning, ripe, reaped by a quarter, half, three quarters, stubble, burnt
SEASON = ((0, 0, 0), (.16, 0, 0), (.42, 0, 0), (.72, 0, 0), (1, 0, 0), (1, .25, 0), (1, .50, 0), (1, .75, 0), (1, 1, 0), (1, 1, 1))


def farm():
    import bld_animals as A
    fr = []; n_ = 3; pa.INK = .34
    for n, crop in enumerate(SEASON):
        if ONLY is not None and n not in ONLY: fr.append(None); continue
        pa.rnd.seed(4); g, W, H, AX, AY = setup(110, 88, 126, 150); A.farm(crop); f = take(g, W, H)
        if crop[2]: x = f[0]; k = ~team_of(x); L = x.mean(-1, keepdims=True); x[k] = (x * .30 + L * NP([.30, .26, .22]))[k]
        fr.append(f)
    have = [f for f in fr if f is not None]; pack(fr, AX, AY, palette_of([f[:2] for f in have], 96), {})


if __name__ == '__main__':
    if WHAT.startswith('tree') or '_' in WHAT: tree()
    elif WHAT == 'farm': farm()
    else: heaps()
    for e in ('png', 'exr'):
        if os.path.exists(TMP[:-3] + e): os.remove(TMP[:-3] + e)
