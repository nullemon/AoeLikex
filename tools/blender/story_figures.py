"""Figures for the story screen: people, riders and elephants of the game, set in a pose and turned into carved and painted wood in half relief.

    cast(kind, anim, i, n, team)      one figure, facing +X, seen from -Y: a single mesh whose depth is pressed together like a carving (FLAT)
    paint_wood(m)                     any material becomes old paint on wood: grain, chisel marks, dark wash in the hollows, bare wood on worn edges
Used by story_box.py.
"""
import sys, os
from core import *
import people, mounted, horse
from people import soldier, apply, P, GEAR, C, edged, weave, GLD, CRM, MAD, SAF, HIPZ
from mathutils import noise as pn

FLAT = .42
WOOD, WASH = '#9a6236', '#20100a'
SAFFRON, WHITE, RED, BLUE, GREEN = '#e07a1a', '#efe4c8', '#a5241a', '#23406e', '#2e6a4a'

# What a man of rank wore in Mewar about 1600: the Shri Raga picture painted at Chawand in 1605 shows a red turban and a white four-pointed coat (docs/story-scenes.md)
GEAR['pratap'] = dict(GEAR['rajput'], dhoti=edged('#f3ead2', (.012, GLD), (.020, RED), (.008, GLD)), cloth='#b3261a', beard=None, tache='up', cloak=False, beads=True, plume=True)
GEAR['jhala'] = dict(GEAR['rajput'], cloth='#d98a1e', dhoti=edged('#e9dcbc', (.012, GLD), (.020, GREEN), (.008, GLD)))


def is_team(c): return min(c[0], c[2]) > .02 and c[1] < min(c[0], c[2]) * .45 and abs(c[0] - c[2]) < max(c[0], c[2]) * .4


CLEAN = False      # True: no worn spots in the middle of a surface and none on dark paint, where they look like a fault. story_box.py sets it; the first four stories were painted without it


def wood_nodes(m, wear=.5, size=1., gloss=.42):
    """Puts the painter's and the years' work between a material's own colour and its surface."""
    if not any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): return m      # pure light, such as the flash of a gun
    if m.get('wood') or os.environ.get('QUICK'): return m      # QUICK: to look at poses only
    m['wood'] = 1; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    inp = b.inputs['Base Color']; src = inp.links[0].from_socket if inp.links else None; base = tuple(inp.default_value); metal = b.inputs['Metallic'].default_value
    b.inputs['Emission Strength'].default_value = 0.
    new = N.new; tc = new('ShaderNodeTexCoord')
    def noise(scale, detail=4, stretch=None):
        t = new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale * size; t.inputs['Detail'].default_value = detail
        if stretch: mp = new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs['Vector'])
        else: L.new(tc.outputs['Object'], t.inputs['Vector'])
        return t.outputs[0]
    def rng(s, a, b_, c=0., d=1.): r = new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, b_, c, d; L.new(s, r.inputs[0]); return r.outputs[0]
    def mth(op, a, b_): q = new('ShaderNodeMath'); q.operation = op; [L.new(v, q.inputs[k]) if hasattr(v, 'links') else setattr(q.inputs[k], 'default_value', v) for k, v in ((0, a), (1, b_))]; return q.outputs[0]
    def mix(f, a, b_, how='MIX'):
        q = new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = how; q.inputs[0].default_value = f if not hasattr(f, 'links') else 0
        if hasattr(f, 'links'): L.new(f, q.inputs[0])
        for k, v in ((6, a), (7, b_)):
            if hasattr(v, 'links'): L.new(v, q.inputs[k])
            else: q.inputs[k].default_value = v
        return q.outputs[2]
    grain = noise(9, 6, (1, 1, 9)); blot = noise(5, 5); fine = noise(46, 4)
    col = src if src else base
    col = mix(rng(blot, .3, .7, 0, .22), col, (*lin('#caa36a'), 1), 'MULTIPLY')      # varnish yellowed in patches
    ao = new('ShaderNodeAmbientOcclusion'); ao.samples = 3; ao.inputs['Distance'].default_value = .055 / size; hollow = rng(ao.outputs['AO'], .35, .92, .88, 0)
    col = mix(hollow, col, (*lin(WASH), 1))
    geo = new('ShaderNodeNewGeometry'); edge = rng(geo.outputs['Pointiness'], .54, .62); spot = rng(blot, .60, .66)
    worn = mth('MULTIPLY', mth('MAXIMUM', mth('MULTIPLY', edge, rng(fine, .42, .58)), mth('MULTIPLY', spot, rng(fine, .50, .56) if not CLEAN else 0.)), wear)
    if CLEAN: bw = new('ShaderNodeRGBToBW'); L.new(col, bw.inputs[0]); worn = mth('MULTIPLY', worn, rng(bw.outputs[0], .05, .16))
    bare = mix(rng(grain, .35, .65), (*lin('#6e4022'), 1), (*lin('#b98450'), 1))
    col = mix(worn, col, bare); L.new(col, inp)
    b.inputs['Metallic'].default_value = 0.
    if metal > .1: L.new(rng(worn, 0, .5, min(metal, .85), 0), b.inputs['Metallic']); b.inputs['Roughness'].default_value = .36
    else: L.new(rng(blot, .3, .7, gloss, gloss + .24), b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .30
    v = new('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = 26 * size; L.new(tc.outputs['Object'], v.inputs['Vector'])      # the shallow facets left by the gouge
    h = mth('ADD', mth('MULTIPLY', v.outputs['Distance'], 1.3), mth('ADD', mth('MULTIPLY', grain, .35), mth('MULTIPLY', worn, -.5)))
    bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .32; bp.inputs['Distance'].default_value = .012 / size; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m


def dye(m, tl):
    """The marking magenta of the game becomes the colour of the house, in every node and every painted picture of a material."""
    of = lambda c: (*[v * min(max(c[0], c[2]), 1) for v in tl], 1)
    for n in m.node_tree.nodes:
        for i in n.inputs:
            if i.type == 'RGBA' and is_team(i.default_value): i.default_value = of(i.default_value)
            if i.type == 'VECTOR' and is_team(i.default_value): i.default_value = of(i.default_value)[:3]
        if n.type == 'VALTORGB':
            for e in n.color_ramp.elements:
                if is_team(e.color): e.color = of(e.color)
        if n.type == 'TEX_IMAGE' and n.image:
            im = n.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); r, g, b = a[:, 0], a[:, 1], a[:, 2]; mx = np.maximum(r, b); k = (np.minimum(r, b) > .04) & (g < np.minimum(r, b) * .6) & (abs(r - b) < mx * .45)
            if not k.any(): continue
            c = np.array(tl, np.float32); c = c if im.colorspace_settings.name != 'sRGB' or im.is_float else np.where(c < .0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
            q = im.copy(); a[k, :3] = np.outer(np.minimum(mx[k], 1), c); q.pixels.foreach_set(a.ravel()); q.update(); n.image = q


def bake(objs, team, flat=FLAT, wear=.5, name='fig'):
    """Everything in one piece, in its place, in the colours of its house."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V, F, S, MI, CO, mats = [], [], [], [], [], []; more = {}; base = 0; tl = lin(team)
    for o in objs:
        if o.type != 'MESH' or o.hide_render or any(q.hide_render for q in up(o)): continue
        me = o.evaluated_get(dg).to_mesh(); n = len(me.vertices)
        if not n or not len(me.polygons): continue
        a = np.empty(n * 3); me.vertices.foreach_get('co', a); M = np.array(o.matrix_world); V.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        col = np.ones((n, 4), np.float32); at = me.attributes.get('col')
        if at and at.domain == 'POINT':
            q = np.empty(n * 4, np.float32); at.data.foreach_get('color', q); col = q.reshape(-1, 4)
            r, g, b = col[:, 0], col[:, 1], col[:, 2]; mx = np.maximum(r, b); k = (mx > .01) & (g < mx * .5) & (abs(r - b) < mx * .45); col[k, :3] = np.outer(np.minimum(mx[k], 1.25), tl)
        CO.append(col)
        for t in me.attributes:      # where the painted cloths and the face paint of the elephants lie
            if t.domain == 'POINT' and t.data_type in ('FLOAT', 'FLOAT_VECTOR') and t.name != 'position' and not t.name.startswith('.'): d = 1 if t.data_type == 'FLOAT' else 3; q = np.empty(n * d, np.float32); t.data.foreach_get('value' if d == 1 else 'vector', q); more.setdefault((t.name, t.data_type), []).append((base, q.reshape(n, d)))
        ms = [s.material for s in o.material_slots] or [mat('#888888')]
        for m in ms:
            if m not in mats: mats.append(m)
        flip = np.linalg.det(M[:3, :3]) < 0
        for p in me.polygons: vs = [base + i for i in p.vertices]; F.append(vs[::-1] if flip else vs); MI.append(mats.index(ms[min(p.material_index, len(ms) - 1)])); S.append(p.use_smooth)
        base += n; o.evaluated_get(dg).to_mesh_clear()
    V = np.concatenate(V); V[:, 1] *= flat; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.materials.clear(); out = bpy.data.objects.new(name, me)
    for m in mats:
        q = m.copy(); b = next((x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if b and not b.inputs['Base Color'].links and is_team(b.inputs['Base Color'].default_value): k = max(b.inputs['Base Color'].default_value[0], b.inputs['Base Color'].default_value[2]); b.inputs['Base Color'].default_value = (*[c * min(k, 1) for c in tl], 1)
        dye(q, tl); me.materials.append(wood_nodes(q, wear))
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', S); ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate(CO).ravel())
    for (nm, ty), bits in more.items():
        d = 1 if ty == 'FLOAT' else 3; a = np.zeros((len(V), d), np.float32)
        for b0, q in bits: a[b0:b0 + len(q)] = q
        me.attributes.new(nm, ty, 'POINT').data.foreach_set('value' if d == 1 else 'vector', a.ravel())
    me.update()
    bpy.context.scene.collection.objects.link(out); return out


def up(o):
    while o.parent: o = o.parent; yield o


def everything(before): return [o for o in bpy.data.objects if o not in before]


def cast(kind, anim='idle', i=0, n=1, team=SAFFRON, gear=None, wear=.5, flat=FLAT, also=None):
    """A rider, elephant or chariot of mounted.py. gear: whose clothes (people.GEAR); also(M): adds things before the figure is cut."""
    before = set(bpy.data.objects); people.WHAT = mounted.WHAT = kind; keep = GEAR.get(kind)
    if gear: GEAR[kind] = GEAR[gear]
    M = mounted.Mounted(kind); M.pose(anim, i, n, 0); M.pool.hide_render = True
    for o in M.pool.children: o.hide_render = True
    if also: also(M); bpy.context.view_layer.update()
    if gear and keep: GEAR[kind] = keep
    new = everything(before); f = bake(new, team, flat, wear, kind)
    for o in new: bpy.data.objects.remove(o)
    return f


def man(kind, pose, team=SAFFRON, gear=None, item='', wear=.5, flat=FLAT, anim='idle', i=0, turn=0, also=None):
    before = set(bpy.data.objects); people.WHAT = kind; keep = GEAR.get(kind)
    if gear: GEAR[kind] = GEAR[gear]
    J = soldier(kind); apply(J, pose, 0, anim, i, item); J['root'].rotation_euler = (0, 0, J['root'].rotation_euler.z + R(turn)); bpy.context.view_layer.update()
    if also: also(J); bpy.context.view_layer.update()
    if gear and keep: GEAR[kind] = keep
    new = everything(before); f = bake(new, team, flat, wear, kind)
    for o in new: bpy.data.objects.remove(o)
    return f


# ------------------------------------------------------------------ people who are only in the stories
GEAR['bearer'] = dict(GEAR['villager'], coat=edged('#efe4c8', (.012, RED)), skirt=edged('#efe4c8', (.012, GLD), (.020, RED), (.010, GLD)), sleeve=edged('#efe4c8', (.012, RED), (.010, GLD)), dhoti='#f3ead2', pleat=('#f3ead2', RED), hat='pagri', cloth='#b3261a', trim=GLD, sickle=False, pouch=False, tache='up')
GEAR['bhil'] = dict(GEAR['archer'], skin='#7c4a2a', hip='#a8481a', dhoti=edged('#e6d6ae', (.012, RED)), pleat=('#e6d6ae', RED), hem=.170, hat='wrap', trim='#e9dcbc', shawl=False, tache='droop')


def canopy(at, H=1.30, r=.62, slant=.10):
    """The umbrella of a king: crimson cloth with gold rims and a deep valance on a long gilded pole. at: where the fist holds the pole."""
    D = horse.DYE; j = joint(); K, B, T = horse.Kit(), horse.Kit(), horse.Kit(); n = 72; rows, cols = [], []; red, deep = np.array(lin('#b01f14')), np.array(lin('#8a140d'))
    for q in np.linspace(0, 1, 17): rows.append([Vector((r * q * math.cos(a), r * q * math.sin(a), H - .27 * q ** 1.9)) for a in (2 * math.pi * k / n for k in range(n))]); cols.append([D['gold'] if q < .14 or .60 < q < .67 or q > .95 else red if (k // 6) % 2 else deep for k in range(n)])
    rows.append([p + Vector((0, 0, -.11)) for p in rows[-1]]); cols.append([red] * n); rows.append([p + Vector((0, 0, -.07 if k % 6 in (1, 2, 3, 4) else -.02)) for k, p in enumerate(rows[-1])]); cols.append([D['gold']] * n)
    K.rows(rows, cols); B.tube([(0, 0, -.55), (0, 0, H * .5), (0, 0, H + .07)], .020, D['gold'], 9); B.ball((0, 0, H + .10), .060, D['gold']); B.ball((0, 0, H + .19), .034, D['gold'])
    for k in range(12): a = 2 * math.pi * k / 12; T.tassel((r * math.cos(a), r * math.sin(a), H - .42), .10, .020, D['gold'], D['white'])
    K.make(horse.CLOTH, j); B.make(horse.METAL, j); T.make(horse.CLOTH, j); j.location = at; j.rotation_euler = (0, slant, 0); return j


def bearer(i=0, slant=.16, H=1.52, reach_=(.20, -.12, 1.02)):
    """The man who walks beside the Rana's horse and holds the umbrella over it."""
    pose = P(foot=1, sp=2, gL=(.13, .06, 0), gR=(-.13, -.06, 0), fR=24, tL=5, tR=8, head=6, armR=1, oR=reach_, vR=(-.4, -.6, -1), armL=1, oL=(reach_[0] - .02, reach_[1] + .05, reach_[2] - .30), vL=(-.3, .4, -1))
    return man('villager', pose, gear='bearer', also=lambda J: canopy((J['handR'].matrix_world @ Vector((0, 0, -.03))), H, slant=slant))


def bowman(i=0):
    """A Bhil bowman of the hills, standing, with a long bow of bamboo."""
    poses = [P(foot=1, sp=3, gL=(.07, .07, 0), gR=(-.05, -.07, 0), tL=10, tR=20, armL=1, oL=(.21, .16, .74), vL=(-.6, .5, -.8), ax=(.10, .05, 1), hy=4, head=2), P(foot=1, sp=8, gL=(.14, .07, .0), gR=(-.10, -.07, 0), tL=6, tR=16, armL=1, oL=(.25, .16, .70), vL=(-.6, .5, -.8), ax=(.16, .05, 1), head=-4)]
    return man('archer', poses[i % 2], gear='bhil', item='bow')


def drums(M):
    """A pair of kettledrums over the withers, their copper bowls in cloth covers."""
    D = horse.DYE; j = joint(); K, B = horse.Kit(), horse.Kit()
    for s in (1, -1):
        c = Vector((.30, s * .34, .98)); K.lathe(c, (0, 0, 1), [(-.20, .001, D['madder']), (-.19, .08, D['madder']), (-.12, .17, D['madder']), (-.02, .215, D['madder']), (-.02, .22, D['gold']), (.03, .22, D['gold']), (.03, .20, D['white']), (.034, .001, D['cream'])], 26)
        for k in range(14): a = 2 * math.pi * k / 14; B.tube([c + Vector((.219 * math.cos(a), .219 * math.sin(a), .0)), c + Vector((.13 * math.cos(a + .2), .13 * math.sin(a + .2), -.155))], .007, D['gold'], 4)
    K.make(horse.CLOTH, j); B.make(horse.METAL, j)


def flag(phase=0., L=1., col='#a81d14', rim='#f0b93c', sun=False, pole=1.9, stripes=None, team='#c4391e'):
    """A three-cornered flag in the wind on its pole, the pole's foot at the origin, the cloth towards +X. phase 0..1 runs once through the wave."""
    D = horse.DYE; j = joint(); K, B, W = horse.Kit(), horse.Kit(), horse.Kit(); hh = L * .60; nx, ny = 110, 64; c0, cr, gold = np.array(lin(col)), np.array(lin(rim)), np.array(lin('#f6c23e')); rows, cols = [], []; w = 2 * math.pi
    for i in range(nx + 1):
        u = i / nx; amp = .085 * L * u ** .8; a = w * (1.35 * u - phase); r, c = [], []
        for k in range(ny + 1):
            v = k / ny; top, low = pole - .06 - hh * .44 * u, pole - .06 - hh * (1 - .47 * u); z = top + (low - top) * v; e = min(v, 1 - v) * (top - low); r.append(Vector((L * u, amp * 1.5 * math.sin(a), z + amp * .55 * math.sin(a + .9)))); q = c0
            if stripes: q = np.array(lin(stripes[min(int(v * len(stripes)), len(stripes) - 1)]))
            if e < .040 * L or u < .03 or u > .955: q = cr
            if sun: X, Z = L * u - .26 * L, z - (pole - .06 - hh * .5); d, t = math.hypot(X, Z) / (hh * .5), math.atan2(Z, X); q = gold if d < .27 else c0 * .5 if d < .31 else gold if d < .36 + .26 * abs(((t / w * 12) % 1) * 2 - 1) else q
            c.append(q)
        rows.append(r); cols.append(c)
    K.rows(rows, cols, closed=False); K.rows([[p + Vector((0, .012, 0)) for p in r] for r in rows], cols, closed=False); W.tube([(0, 0, 0), (0, 0, pole * .5), (0, 0, pole)], .026, lambda t: D['madder'] if int(t * 12) % 2 else D['wood'], 8); B.lathe((0, 0, pole), (0, 0, 1), [(-.02, .034, D['gold']), (.02, .034, D['gold']), (.04, .018, D['gold']), (.08, .046, D['gold']), (.13, .018, D['gold']), (.24, .001, D['gold'])], 12)
    before = [o for o in (K.make(horse.CLOTH, j), W.make(horse.TIMBER, j), B.make(horse.METAL, j))]; bpy.context.view_layer.update(); f = bake(before, team, .8, .15, 'flag'); [bpy.data.objects.remove(o) for o in before]; bpy.data.objects.remove(j); return f


def visitor(i=0):
    """Somebody of today or of long ago, who has set down a small lamp at the steps and stands before it with folded hands at rest."""
    pose = P(foot=1, sp=10, gL=(.05, .06, 0), gR=(-.05, -.07, 0), tL=8, tR=16, head=16, armR=1, oR=(.17, -.03, .70), vR=(-.4, -.8, -.6), armL=1, oL=(.18, .02, .70), vL=(-.4, .8, -.6))
    def lamp(J):
        D = horse.DYE; j = joint(); K, B = horse.Kit(), horse.Kit(); K.lathe((.50, 0, .30), (0, 0, 1), [(0, .001, D['madder']), (0, .05, D['madder']), (.035, .085, D['madder']), (.05, .085, D['madder']), (.045, .07, D['madder'] * .4), (.03, .001, D['madder'] * .4)], 18); K.make(horse.CLOTH, j)
        m = bpy.data.materials.new('wick'); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (1, .62, .16, 1); loft([(.34, .010, .010), (.38, .026, .026), (.43, .018, .018), (.49, .002, .002)], m, None, (.56, 0, 0), seg=10, sub=3)
        box(.34, .30, .26, (.50, 0, .15), mat('#b99f72', .9))
    return man('villager', pose, gear='bearer', also=lamp)


def bird(i=0, n=8):
    """A crane going home, long neck, slow wings."""
    a = 2 * math.pi * i / n; f = .55 * math.sin(a); white, grey, dark = np.array(lin('#e9e2d0')), np.array(lin('#9aa2ac')), np.array(lin('#2c3038')); D = horse.DYE; j = joint(); K = horse.Kit()
    K.tube([(-.42, 0, 0), (-.20, 0, .01), (.05, 0, .02), (.24, 0, .03), (.42, 0, .07), (.60, 0, .09), (.66, 0, .09)], [.018, .055, .085, .070, .028, .022, .034], lambda t: white if t < .86 else np.array(lin('#b8321c')), 10); K.tube([(.68, 0, .09), (.80, 0, .08)], [.018, .004], dark, 6); K.tube([(-.38, 0, 0), (-.80, 0, -.03)], .010, dark, 5)
    for s, dim in ((1, .8), (-1, 1.)):
        rows, cols = [], []
        for u in np.linspace(0, 1, 15):
            up = .95 * (math.sin(f) * u + .22 * math.sin(a - .9) * u * u); w = .22 * (1 - u) ** .5 + .05 * (1 - u); back = -.10 * u - .16 * u * u; rows.append([Vector((.12 + back + w * .35 - w * v, s * .12 * u, .05 + up + .02 * math.sin(v * 3))) for v in np.linspace(0, 1, 7)]); cols.append([(white if u < .62 else dark) * dim] * 7)
        K.rows(rows, cols, closed=False)
    before = [K.make(horse.CLOTH, j)]; bpy.context.view_layer.update(); o = bake(before, WHITE, .5, .1, 'bird'); [bpy.data.objects.remove(q) for q in before]; bpy.data.objects.remove(j); o.visible_shadow = False; return o      # no shadow: it would stay on the sky while the bird flies on


# ------------------------------------------------------------------ Chittor, 1567 and 1568
def nails(c='#7e1c16', n=20, h=.021):
    """The 'coat of a thousand nails' (hazar mikhi) in which Akbar's chronicle describes Jaimal: cloth set with rows of gilt studs. The colour is ours."""
    def f(u, d):
        k = int(d / h); x = (u * n + .5 * (k % 2)) % 1 - .5; y = (d / h) % 1 - .5; r = math.hypot(x, y); return C('#ffd774') if r < .20 else C('#c98a2e') if r < .33 else C(c) * (.55 if r < .42 else 1.)
    return f


GEAR['jaimal'] = dict(GEAR['rajput'], mail=nails(), sleeve=edged(nails(n=8), (.014, GLD)), dhoti=edged('#f3ead2', (.012, GLD), (.020, RED), (.008, GLD)), cloth='#e4a02c', beard='full', grey=True, tache='up', cloak=False, beads=True)
GEAR['akbar'] = dict(GEAR['ghuridarcher'], torso='tunic', skin='#bd8455', coat=edged(weave('dot', 13, .040, '#f1e6c8', GLD), (.012, GLD)), skirt=edged(weave('dot', 13, .040, '#f1e6c8', GLD), (.012, GLD), (.016, GREEN), (.008, GLD)), sleeve=edged('#f1e6c8', (.012, GLD), (.014, GREEN)), long=edged('#f1e6c8', (.020, GLD), (.008, GREEN)), dhoti=edged('#f1e6c8', (.012, GLD)), hat='pagri', cloth='#d98a1e', beard=None, tache='droop', quiver=False, braids=False, pouch=False, plume=True, trim=GLD)
GEAR['mason'] = dict(GEAR['villager'], coat=edged('#d9c496', (.010, RED)), skirt=edged('#d9c496', (.012, RED)), sleeve=edged('#d9c496', (.012, RED)), dhoti=edged('#efe4c8', (.012, RED)), hat='pagri', cloth='#efe4c8', sickle=False, pouch=False)


def afoot(kind, anim, i=0, gear=None, team=RED, item=None, also=None, **more):
    """One picture out of the movements a foot soldier or villager has in the game. more: changes to the pose."""
    q = next(a for a in people.SETS[kind] if a[0] == anim); pose = dict(people.frame_pose(kind, anim, i % q[1], q[1], q[3])); pose.update(more); return man(kind, pose, team, gear, q[2] if item is None else item, anim=anim, i=i % q[1], also=also)


def loaded(J, n='stone', peg=False):
    """A basket on the head of a carrier: earth, stones or what they own. In the game it is a picture of its own."""
    import moves_villager as mv
    if n == 'bundle':      # what one can carry away: a cloth with four corners tied over it
        bpy.context.view_layer.update(); at = mv.crown(J); j = joint(); K = horse.Kit(); a, d, r = (np.array(lin(c)) for c in ('#b9924e', '#80602e', '#7e2a1a')); K.lathe(at, (0, 0, 1), [(-.01, .04, d), (.0, .11, d), (.025, .155, r), (.04, .165, r), (.045, .167, a), (.09, .172, a), (.095, .172, r), (.11, .168, r), (.115, .166, a), (.145, .135, a), (.17, .085, a), (.185, .045, d), (.20, .030, r), (.212, .040, a)], 26)
        for k in range(4): t = k * math.pi / 2 + .5; p = Vector(at) + Vector((0, 0, .20)); K.tube([p, p + Vector((.06 * math.cos(t), .06 * math.sin(t), .055)), p + Vector((.13 * math.cos(t), .13 * math.sin(t), .035))], [.022, .030, .004], a, 8)
        K.make(horse.CLOTH, j); return
    T = J['items']; g = T['+' + n]; bpy.context.view_layer.update(); g.location = J['root'].matrix_world.inverted() @ mv.crown(J)
    for o in g.children: o.hide_render = False; o.visible_camera = True


def no_peg(J):      # the mason of the story sets stones, no tent pegs
    for o in J['items']['+peg'].children: o.hide_render = True
    h = J['handL'].matrix_world @ Vector((.05, 0, -.10)); box(.24, .20, .15, tuple(h), mat('#cbb294', .9))


def carved_flame(at, h=.34, r=.075):
    """A flame of painted wood that gives light: three tongues, orange outside, yellow within."""
    j = joint(); j.location = at; col = []
    for c, p in (('#ff3c00', .62), ('#ff7a00', .95), ('#ffc414', 1.35)):
        m = bpy.data.materials.new('flame'); m['wood'] = 1; m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.01, .004, 0, 1); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = p; b.inputs['Specular IOR Level'].default_value = 0; col.append(m)
    def tongue(m, x, H, R_, bend, y): loft([(-.06 * h, R_ * .35, R_ * .35, x * .4), (.10 * h, R_, R_, x * .8), (.34 * H, R_ * .95, R_ * .95, x + bend * .15), (.60 * H, R_ * .55, R_ * .55, x + bend * .45), (.82 * H, R_ * .24, R_ * .24, x + bend * .85), (H, .002, .002, x + bend * 1.25)], m, j, (0, y, 0), seg=14, sub=4)
    for x, H, R_, bend in ((0, 1.08 * h, .80 * r, .030), (-.62 * r, .74 * h, .52 * r, -.045), (.66 * r, .62 * h, .50 * r, .055)):
        for m, k, y in ((col[0], 1., 0), (col[1], .70, -.040), (col[2], .42, -.075)): tongue(m, x * (.55 + .45 * k), H * (.30 + .70 * k), R_ * k, bend * k * h / .34, y * h / .34)
    return j


def torchman(i=0):
    """He lights the masons: a long torch of wood wound with oiled cloth."""
    pose = P(foot=1, sp=2, gL=(.07, .07, 0), gR=(-.06, -.07, 0), tL=10, tR=22, hy=6, head=-4, armR=1, oR=(.22, -.17, .92), vR=(-.4, -.8, -.6), aL=(4, 12, -12), eL=24)
    def torch(J):
        D = horse.DYE; h = J['handR'].matrix_world @ Vector((0, 0, -.03)); j = joint(); K = horse.Kit(); K.tube([h + Vector((-.06, 0, -.42)), h, h + Vector((.10, 0, .56))], .019, D['wood'], 8); K.lathe(h + Vector((.10, 0, .54)), (.17, 0, 1), [(-.02, .02, D['madder']), (.0, .040, D['madder']), (.10, .046, D['dark']), (.12, .02, D['dark'])], 12); K.make(horse.TIMBER, j); carved_flame(h + Vector((.115, 0, .68)))
    return man('villager', pose, gear='mason', also=torch)


def jaimal(i=0):
    """He stands at the gap and shows the masons where the next stone goes; his sword is sheathed."""
    pose = [P(foot=1, sp=2, gL=(.11, .07, 0), gR=(-.08, -.08, 0), tL=8, tR=24, armR=1, oR=(.46, -.12, 1.02), vR=(-.2, -.9, -.5), aL=(6, 16, -12), eL=60, head=6), P(foot=1, sp=5, gL=(.11, .07, 0), gR=(-.08, -.08, 0), tL=8, tR=24, armR=1, oR=(.47, -.12, .94), vR=(-.2, -.9, -.5), aL=(6, 16, -12), eL=60, head=10)][i % 2]
    return man('swordsman', pose, SAFFRON, 'jaimal')


def gun_team(i=0, team='#2f6a4c'):
    """A heavy gun on the road, drawn by two oxen under a painted yoke, its men beside it."""
    import gunpowder
    before = set(bpy.data.objects); people.WHAT = 'cannon'; c = gunpowder.Cannon(); c.pose('walk', i % 8, 8, 0)
    for J in c.men.values():
        for o in J['pool'].children_recursive: o.hide_render = True
    bpy.context.view_layer.update(); new = everything(before); f = bake(new, team, .5, .35, 'gun')
    for o in new: bpy.data.objects.remove(o)
    return f


# ------------------------------------------------------------------ Kumbhalgarh, 1577 and 1578
CLAY, BRASS = '#9c4a28', '#d9a033'


def pot(at, r=.13, c=CLAY, axis=(0, 0, 1)):
    """A round water pot with a narrow neck and a wide lip; at: the middle of its belly."""
    j = joint(); K = horse.Kit(); q = np.array(lin(c)); rim = q * 1.25; dark = q * .25; a = Vector(axis).normalized()
    K.lathe(Vector(at) - a * r * .92, a, [(0, .001, q * .7), (r * .06, r * .42, q * .7), (r * .35, r * .84, q), (r * .80, r, q), (r * .86, r * 1.005, rim), (r * .98, r * 1.005, rim), (r * 1.04, r * .99, q), (r * 1.40, r * .80, q), (r * 1.68, r * .48, q), (r * 1.80, r * .40, q), (r * 1.98, r * .42, rim), (r * 2.12, r * .62, rim), (r * 2.18, r * .60, rim), (r * 2.02, r * .36, dark), (r * 1.7, r * .30, dark), (r * 1.6, .001, dark)], 28); K.make(horse.CLOTH, j); return j


def drawer(i=0):
    """She squats on the lowest step and dips her pot into what is left: tilted, one hand at the neck, one below."""
    k = (0, .012, .026, .012)[i % 4]
    pose = P(foot=1, x=-.10, dz=.36, gL=(.09, .10, 0), gR=(-.10, -.09, 0), tL=16, tR=22, fR=38, sp=34, sy=4, head=10, hy=6, armR=1, armL=1, oR=(.40, -.09, .20 - k), vR=(-.3, -1, .1), oL=(.42, .10, .12 - k), vL=(-.3, 1, .1))
    return man('villagerw', pose, also=lambda J: pot((.50, .0, .06 - k), .135, CLAY, (.62, 0, .78)))


def waiting(i=0, kind='villager', gear=None, c=CLAY, team=SAFFRON, head=14, r=.13):
    """Somebody who waits with an empty pot held before the body."""
    pose = P(foot=1, sp=5, gL=(.05, .08, 0), gR=(-.05, -.07, 0), tL=12, tR=18, head=head, hy=6, armR=1, oR=(.25, -.14, .60), vR=(-.6, -.9, -.4), armL=1, oL=(.25, .14, .60), vL=(-.6, .9, -.4))
    return man(kind, pose, team, gear, also=lambda J: pot((.27, 0, .60), r, c))


def waiting_hip(i=0):
    """A woman who has waited long: her weight on one leg, the empty pot on her hip, her head turned to the one at the water."""
    pose = P(foot=1, y=-.03, pr=-7, sr=8, py=10, sy=-10, sp=2, dz=.004, gR=(-.03, -.07, 0), gL=(.11, .09, 0), tR=10, tL=30, head=20, hy=-26, hr=4, armR=1, oR=(.15, -.27, .57), vR=(-.9, -.8, -.2), aL=(8, 14, -14), eL=30)
    return man('villagerw', pose, also=lambda J: pot((.03, -.235, .62), .125, CLAY, (.12, -.20, .97)))


def sitting(i=0, kind='villager', gear=None, team=SAFFRON):
    """An old man who sits on a step beside his empty pot, his hands on his knees."""
    pose = P(foot=1, x=-.12, dz=.33, gL=(.20, .10, 0), gR=(.16, -.10, 0), tL=14, tR=16, sp=16, head=12, armR=1, armL=1, oR=(.20, -.12, .36), vR=(-.6, -.9, -.1), oL=(.24, .12, .36), vL=(-.6, .9, -.1))
    def also(J): pot((.46, -.02, .115), .125, BRASS); box(.34, .44, .19, (-.17, 0, .095), mat('#b99a74', .9))
    return man(kind, pose, team, gear, also=also)


GEAR['shahbaz'] = dict(GEAR['akbar'], coat=edged(weave('dot', 13, .040, '#2f6a4c', GLD), (.012, GLD)), skirt=edged(weave('dot', 13, .040, '#2f6a4c', GLD), (.012, GLD), (.016, '#efe4c8'), (.008, GLD)), sleeve=edged('#2f6a4c', (.012, GLD)), long=edged('#efe4c8', (.020, GLD)), cloth='#efe4c8', beard='full', tache='up', plume=False)
GEAR['elder'] = dict(GEAR['villager'], coat=edged('#d9c8a0', (.010, RED)), skirt=edged('#d9c8a0', (.012, RED)), sleeve=edged('#d9c8a0', (.012, RED)), dhoti=edged('#efe4c8', (.012, RED)), hat='pagri', cloth='#c98a2c', beard='full', grey=True, sickle=False, pouch=False)
GEAR['bhamashah'] = dict(GEAR['bearer'], coat=edged(weave('dot', 13, .040, '#f3ead2', GLD), (.012, GLD)), cloth='#d98a1e', beads=True)


def looking_back(i=0):
    """The Rana on foot. He has stopped and looks up at the fort once more, one hand on the hilt."""
    pose = P(foot=1, sp=-3, gL=(.08, .07, 0), gR=(-.10, -.08, 0), tL=8, tR=26, head=-14, armR=1, oR=(.13, -.17, .70), vR=(-.8, -.7, -.5), aL=(4, 12, -12), eL=20)
    return man('swordsman', pose, SAFFRON, 'pratap')


def lamplighter(i=0):
    """A Bhil of the hills with a small covered lamp, held low, so that it shows only the path."""
    pose = P(foot=1, sp=8, gL=(.13, .07, 0), gR=(-.11, -.07, 0), tL=8, tR=18, head=-2, armR=1, oR=(.30, -.14, .56), vR=(-.6, -.8, -.5), aL=(6, 12, -12), eL=26)
    def lamp(J):
        for g in J['items'].values():      # his bow stays at home
            for o in g.children_recursive: o.hide_render = True
        h = J['handR'].matrix_world @ Vector((0, 0, -.03)); j = joint(); K = horse.Kit(); D = horse.DYE; c = np.array(lin('#8a4a24')); K.tube([h, h + Vector((.02, 0, -.07))], .008, D['wood'], 6); p = h + Vector((.02, 0, -.27))
        K.lathe(p, (0, 0, 1), [(0, .001, c), (.0, .06, c), (.03, .075, c), (.035, .03, c)], 16); K.lathe(p, (0, 0, 1), [(.13, .078, c), (.15, .080, c), (.20, .02, c), (.205, .001, c)], 16)
        for a in range(4): t = math.pi / 4 + a * math.pi / 2; K.tube([p + Vector((.064 * math.cos(t), .064 * math.sin(t), .02)), p + Vector((.066 * math.cos(t), .066 * math.sin(t), .14))], .008, c, 5)
        K.make(horse.CLOTH, j); carved_flame(p + Vector((0, 0, .045)), .085, .030)
    return man('archer', pose, gear='bhil', also=lamp)


def giver(i=0):
    """Bhamashah on one knee behind the chest whose lid he has just opened."""
    pose = P(foot=1, x=-.06, dz=.27, gL=(.16, .10, 0), gR=(-.22, -.09, 0), tL=8, tR=10, fR=52, sp=12, head=-16, armL=1, oL=(.52, .13, .62), vL=(-.4, .9, -.3), armR=1, oR=(.36, -.16, .46), vR=(-.5, -.9, -.4))
    def chest(J):
        w = mat('#7a3a1a', .6); g = mat('#e3a934', .3, .85); box(.52, .40, .30, (.72, 0, .16), w); [box(.03, .42, .31, (.72 + s * .20, 0, .16), g) for s in (-1, 0, 1)]; box(.54, .42, .03, (.72, 0, .305), g)
        l = box(.05, .42, .40, (.455, .02, .50), w); l.rotation_euler = (0, -.22, 0); q = box(.02, .36, .33, (.488, .02, .50), mat('#a8301c', .9)); q.rotation_euler = (0, -.22, 0)
        g_ = random.Random(4); D = horse.DYE; j = joint(); K = horse.Kit()
        for k in range(150): x, y = g_.uniform(-.22, .22), g_.uniform(-.17, .17); z = .32 + .10 * max(0, 1 - (x / .24) ** 2 - (y / .20) ** 2) * g_.uniform(.7, 1); K.lathe((.72 + x, y, z), (g_.uniform(-.5, .5), g_.uniform(-.9, .1), 1), [(0, .001, D['gold']), (0, .026, D['gold']), (.008, .026, D['gold']), (.008, .001, D['gold'])], 12)
        K.make(horse.METAL, j)
    return man('villager', pose, gear='bhamashah', also=chest)


def receiver(i=0):
    """The Rana before the chest: no triumph, an open hand."""
    pose = P(foot=1, sp=5, gL=(.10, .07, 0), gR=(-.08, -.08, 0), tL=8, tR=24, head=12, armR=1, oR=(.36, -.14, .78), vR=(-.4, -.9, -.5), aL=(4, 12, -12), eL=22)
    return man('swordsman', pose, SAFFRON, 'pratap')


# ------------------------------------------------------------------ Dewair, autumn 1582
def ploughman(i=0):
    """A farmer behind his plough: two oxen, a beam of wood with a small share; the walking picture of the gun's team without the gun."""
    import gunpowder
    from moves_gun import OX
    import beasts
    before = set(bpy.data.objects); people.WHAT = 'cannon'; c = gunpowder.Cannon(); keep = beasts.KINDS['ox']; T = beasts.kind(beasts.CATTLE, .095, tall=keep['tall'], px=keep['px'], antler=dict(beasts.LYRE, size=.80), coat='white'); T['folds'] = [*T['folds'][:-1], [(x + (.055 if .0 < x < .40 else .03), y, w, h) for x, y, w, h in T['folds'][-1]]]
    beasts.KINDS['ox'] = T; c.pose('walk', i % 8, 8, 0); beasts.KINDS['ox'] = keep      # a small hump right over the shoulder, a smooth back
    for J in c.men.values():
        for g in (J['root'], J['loose'], J['pool']):
            for o in g.children_recursive: o.hide_render = True
    for b in c.team: b.root.children[-1].hide_render = True      # no festive cloth at the plough
    for o in [*c.car.children_recursive, *c.heap.children_recursive]: o.hide_render = True
    D = horse.DYE; j = joint(); K = horse.Kit(); w = np.array(lin('#6b4526')); hx, hy, hz = OX['hitch']; x = hx - .95      # the beam runs from the yoke's pole back to the sole
    K.tube([(hx, 0, hz), (hx - .45, 0, hz - .06), (x - .02, 0, .15), (x - .15, 0, .09)], [.030, .034, .042, .046], w, 10); K.tube([(x + .34, 0, -.03), (x + .10, 0, .03), (x - .16, 0, .10)], [.012, .050, .060], w, 10); K.tube([(x - .12, 0, .08), (x - .26, 0, .46), (x - .40, 0, .86), (x - .47, 0, .90)], [.036, .030, .024, .022], w, 10); K.make(horse.TIMBER, j)
    a = 2 * math.pi * (i % 8) / 8; st = .16 * math.sin(a); pose = P(foot=1, sp=12, head=2, gL=(st, .08, max(0, .05 * math.cos(a))), gR=(-st, -.08, max(0, -.05 * math.cos(a))), tL=8, tR=10, armR=1, oR=(.36, -.05, .84), vR=(-.5, -.9, -.5), aL=(10, 14, -12), eL=30)
    keep = GEAR['villager']; GEAR['villager'] = GEAR['elder']; J = soldier('villager'); apply(J, pose, 0, 'walk', i % 8, ''); GEAR['villager'] = keep; J['root'].location.x += x - .84; bpy.context.view_layer.update()
    new = everything(before); f = bake(new, '#2f6a4c', .5, .35, 'plough')
    for o in new: bpy.data.objects.remove(o)
    return f


def pointing(M):
    """The rider has halted and points up the valley with an open hand; the sword stays in its sheath."""
    J = M.riders[0][0]
    for o in J['items']['sword'].children_recursive: o.hide_render = True
    J['armR'].rotation_euler = [math.radians(v) for v in (4, -112, 4)]; J['elR'].rotation_euler = (0, math.radians(-4), 0)      # the arm above the horse's head


def leaving(i=0, who=0):
    """A soldier of the garrison who goes home: no weapon, a small bundle on the shoulder, head up."""
    a = 2 * math.pi * ((i + 3 * who) % 8) / 8; st = .17 * math.sin(a)
    pose = P(foot=1, sp=4, head=(0, -3, 4)[who % 3], gL=(st, .07, max(0, .05 * math.cos(a))), gR=(-st, -.07, max(0, -.05 * math.cos(a))), tL=8, tR=10, aL=(10 + 14 * math.sin(a), 10, -12), eL=22, **(dict(aR=(10 - 14 * math.sin(a), 10, -12), eR=20) if who % 2 else dict(armR=1, oR=(.12, -.15, 1.02), vR=(-.2, -.9, -.9))))
    def also(J):
        if who % 2: return
        h = J['handR'].matrix_world.translation; j = joint(); K = horse.Kit(); w = np.array(lin('#7a5230')); c = np.array(lin(('#d9c9a2', '#c98a2c', '#b8a070')[who % 3])); K.tube([h + Vector((.16, 0, -.02)), h + Vector((-.42, 0, .12))], .014, w, 8); K.lathe(h + Vector((-.36, 0, -.20)), (0, 0, 1), [(0, .001, c), (.02, .09, c), (.10, .135, c), (.19, .11, c), (.26, .04, c), (.31, .05, c), (.32, .001, c)], 18); K.make(horse.CLOTH, j)
    return man('villager', pose, ('#2f6a4c', '#23406e', '#a8301c')[who % 3], 'home', also=also)


GEAR['home'] = dict(GEAR['akbar'], coat=edged('#e6d8b4', (.012, GREEN)), skirt=edged('#e6d8b4', (.012, GREEN)), sleeve=edged('#e6d8b4', (.012, GREEN)), long=edged('#e6d8b4', (.018, GREEN)), dhoti=edged('#e6d8b4', (.012, GREEN)), cloth='#efe4c8', beard='short', tache='up', plume=False)


def lance(M):
    """The rider holds a long lance level instead of the sword."""
    J = M.riders[0][0]
    for o in J['items']['sword'].children_recursive: o.hide_render = True
    J['armR'].rotation_euler = [math.radians(v) for v in (6, -28, -8)]; J['elR'].rotation_euler = (0, math.radians(-52), 0); bpy.context.view_layer.update()
    h = J['handR'].matrix_world @ Vector((0, 0, -.03)); d = Vector((1, .02, -.10)).normalized(); j = joint(); K, B = horse.Kit(), horse.Kit(); D = horse.DYE; K.tube([h - d * .62, h, h + d * 1.25], .017, D['wood'], 8); B.lathe(h + d * 1.22, d, [(0, .022, D['gold']), (.04, .026, D['gold']), (.05, .016, D['steel'] if 'steel' in D else D['pale']), (.11, .034, D['pale']), (.30, .001, D['pale'])], 10); K.tube([h + d * 1.16, h + d * 1.08 + Vector((0, 0, -.13))], [.030, .004], D['madder'], 6); K.make(horse.TIMBER, j); B.make(horse.METAL, j)


def escort(i=0):
    """A captain of Mewar shows the garrison the open road; his sword is sheathed."""
    pose = P(foot=1, sp=3, gL=(.09, .07, 0), gR=(-.09, -.08, 0), tL=8, tR=24, head=4, armR=1, oR=(.45, -.14, .84), vR=(-.2, -.9, -.6), aL=(4, 12, -12), eL=22)
    return man('swordsman', pose, SAFFRON, 'jhala')


# ------------------------------------------------------------------ Gudapura, about 1180. Clothes of that time in the north: cloth wrapped round the hips, a shawl, much jewellery, no sewn coat at court (ours after sculpture, docs/story-scenes.md)
GEAR['boyking'] = dict(GEAR['mahout'], skin='#b0703f', hip=edged(weave('dot', 10, .040, '#d9a033', '#f6e2a8'), (.014, GLD), (.010, RED)), dhoti=edged('#f6ead0', (.012, GLD), (.024, SAF), (.008, GLD)), pleat=('#f6ead0', GLD), beard=None, tache='none', grey=False, hat='pagri', cloth='#d9861e', crown=True, trim=GLD, shawl=False, beads=True, torque=True)
GEAR['minister'] = dict(GEAR['mahout'], skin='#a86538', hip=edged(weave('dot', 10, .040, '#7a2418', GLD), (.014, GLD)), dhoti=edged('#efe4c8', (.012, RED), (.020, GLD)), pleat=('#efe4c8', RED), beard='full', tache='up', grey=True, hat='pagri', cloth='#efe4c8', trim=GLD, shawl=True, beads=True, torque=True)
GEAR['chauhan'] = dict(GEAR['spearman'], dhoti=edged('#e9d9b0', (.014, RED), (.012, GLD)), pleat=('#e9d9b0', RED), hat='pagri', cloth='#c8501e', trim=GLD)
GEAR['queen'] = dict(GEAR['villagerw'], skin='#b8774a', coat=edged(weave('dot', 10, .040, '#1f5a52', GLD), (.012, GLD)), hip=edged(weave('dot', 11, .046, '#f0e2c0', GLD), (.012, GLD), (.016, RED), (.008, GLD)), dhoti='#8e1f2c', drape=edged(weave('dot', 11, .05, '#8e1f2c', GLD), (.016, GLD), (.020, '#1f5a52'), (.010, GLD)), pleat=('#a83040', GLD))
GEAR['ladyold'] = dict(GEAR['villagerw'], grey=True, coat=edged('#d8cdb0', (.012, RED)), hip=edged('#e9dfc4', (.012, RED), (.016, GLD)), dhoti='#ece2c8', drape=edged('#ece2c8', (.014, RED), (.012, GLD)), pleat=('#f3ead2', RED))
GEAR['lady'] = dict(GEAR['villagerw'], coat=edged(weave('dot', 10, .040, '#d9861e', GLD), (.012, GLD)), hip=edged(weave('dot', 11, .046, '#23406e', GLD), (.012, GLD), (.016, RED)), dhoti='#2c5a86', drape=edged('#2c5a86', (.016, GLD), (.020, RED), (.010, GLD)), pleat=('#3a6c98', GLD))


def young(J, body=1., head=1.16):
    """A child's measure: the head is larger against the body, shoulders and chest are slighter."""
    J['spine'].scale = (.90 * body, .88 * body, .97 * body); J['neck'].scale = (.92, .92, .80); J['head'].scale = (head / .90, head / .88, head / .97); bpy.context.view_layer.update()


def throne(i=0):
    """The seat of the kings of Ajmer, made for a grown man: a broad low throne of gilded wood with a high back and cushions; the boy sits on its edge and his feet do not reach the ground."""
    pose = P(foot=1, x=-.02, dz=.02, gL=(.30, .08, .16), gR=(.30, -.08, .16), tL=6, tR=6, sp=2, head=0, armR=1, oR=(.20, -.20, .60), vR=(-.6, -.9, -.4), armL=1, oL=(.20, .20, .60), vL=(-.6, .9, -.4))
    def seat(J):
        young(J, head=1.08); J['root'].scale = (1.02,) * 3; J['root'].location.z += .338; J['root'].location.x -= .01; bpy.context.view_layer.update(); D = horse.DYE; g, r, w = mat('#dba23a', .35, .7), mat('#a5241a', .9), mat('#7a3f1c', .6)
        box(.98, .98, .10, (-.20, 0, .50), g); box(.90, .90, .24, (-.20, 0, .36), w); box(1.06, 1.06, .07, (-.20, 0, .23), g)
        for x in (-.62, .22): box(.13, .13, .24, (x, -.42, .10), g)
        for k in range(5): box(.05, .02, .17, (-.54 + .17 * k, -.46, .36), g)
        j = joint(); K, B = horse.Kit(), horse.Kit(); red, gold, white = np.array(lin('#a5241a')), D['gold'], np.array(lin('#efe4c8'))
        K.lathe((-.20, 0, .53), (0, 0, 1), [(0, .001, red), (0, .43, red), (.03, .47, red), (.06, .47, gold), (.10, .44, red), (.115, .001, red)], 30)      # the seat cushion
        K.lathe((-.50, -.42, .74), (0, 1, 0), [(0, .001, gold), (0, .05, gold), (.02, .11, white), (.10, .135, white), (.74, .135, white), (.82, .11, white), (.84, .05, gold), (.84, .001, gold)], 22)      # the bolster behind him
        K.make(horse.CLOTH, j)
        back = [(-.70, .50), (-.76, 1.10), (-.80, 1.62), (-.79, 1.70), (-.72, 1.72), (-.68, 1.62), (-.64, 1.10), (-.58, .50)]; v = [(x, y, z) for y in (-.44, .44) for x, z in back]; n = len(back); mesh(v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1], *[(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)]], g, smooth=False)
        for y in (-.44, .44): B.ball((-.76, y, 1.80), .075, gold)
        for q in range(6): B.ball((-.70 + .012 * q - .10 * q / 5, -.45, .64 + .18 * q), .030, np.array(lin('#b3261a')))
        B.make(horse.METAL, j)
    return man('villager', pose, SAFFRON, 'boyking', also=seat)


def regent(i=0):
    """Karpuradevi, his mother, stands beside the seat; one hand rests on its back, with the other she gives the order."""
    pose = P(foot=1, sp=2, gL=(.08, .07, 0), gR=(-.06, -.07, 0), tL=10, tR=20, head=4, armR=1, oR=(.40, -.16, (.86, .88, .90, .88)[i % 4]), vR=(-.3, -.9, -.5), aL=(6, 22, -12), eL=40)
    return man('villagerw', pose, gear='queen')


def counsel(i=0, gear='minister', bow=16):
    """A minister who reports, his head a little bent, his hands before him."""
    pose = P(foot=1, sp=bow, gL=(.07, .07, 0), gR=(-.05, -.07, 0), tL=10, tR=18, head=-4, armR=1, oR=(.27, -.09, .72), vR=(-.5, -.9, -.4), armL=1, oL=(.27, .07, .70), vL=(-.5, .9, -.4))
    return man('villager', pose, SAFFRON, gear)


def upright(i=0, gear='lady', phase=0, hold=False, hand=None):
    """A woman of Nagarjuna's house walks out of the gate: slowly, her head up, nobody holds her."""
    a = 2 * math.pi * ((i + phase) % 8) / 8; st = .11 * math.sin(a)
    pose = P(foot=1, sp=-1, head=-3, gL=(st, .06, max(0, .035 * math.cos(a))), gR=(-st, -.06, max(0, -.035 * math.cos(a))), tL=8, tR=10, armR=1, oR=(.19, -.08, .74) if hold else (.10 + .05 * math.sin(a), -.17, .58), vR=(-.6, -.9, -.4), aL=(6 + 10 * math.sin(a), 10, -12), eL=22)
    if hand: pose = dict(pose, armR=1, oR=(-.33, -.17, .60) if hand == 'back' else (.36, -.13, .60), vR=(-.4, -.9, -.6), head=6 if hand == 'ahead' else -3)      # the younger one reaches back, the older one takes her hand
    return man('villagerw', pose, gear=gear)


def follower(i=0):
    """An old servant of the house walks behind them with bare hands."""
    a = 2 * math.pi * ((i + 5) % 8) / 8; st = .11 * math.sin(a)
    return man('villager', P(foot=1, sp=8, head=4, gL=(st, .07, max(0, .035 * math.cos(a))), gR=(-st, -.07, max(0, -.035 * math.cos(a))), tL=8, tR=12, aR=(6, 10, -12), eR=26, aL=(6, 10, -12), eL=26), '#b0562c', 'elder')


def aside(i=0, gear='chauhan', kind='spearman'):
    """A soldier who has stepped out of the way and looks down before the women; the point of his spear is up."""
    pose = P(foot=1, sp=3, gL=(.06, .07, 0), gR=(-.05, -.07, 0), tL=10, tR=20, head=24, armR=1, oR=(.13, -.235, .655), vR=(-.5, -.5, -1), ax=people.SPEAR_UP, aL=(6, 14, -12), eL=30)
    def also(J):
        for n, k in J.items():
            if n == 'shield' and hasattr(k, 'children_recursive'):
                for o in k.children_recursive: o.hide_render = True
    return man(kind, pose, SAFFRON, gear, 'spear', also=also)


def alone(i=0):
    """The boy after the victory, on foot, seen from the side: he looks up at the gate, one hand at his chest. Nobody is near him."""
    pose = P(foot=1, sp=-5, gL=(.12, .08, 0), gR=(-.10, -.08, 0), tL=8, tR=26, head=-24, armR=1, oR=(.20, -.10, .80), vR=(-.5, -.9, -.4), aL=(-8, 14, -12), eL=22)
    return man('villager', pose, SAFFRON, 'boyking', also=lambda J: young(J, head=1.06))


CAMEL = dict(      # in metres, looking along +X; the lines after photographs of the one-humped camel of Rajasthan
    trunk=[(-.98, 1.52, .06, .10), (-.92, 1.50, .17, .19), (-.74, 1.46, .25, .26), (-.48, 1.45, .29, .27), (-.16, 1.42, .33, .31), (.16, 1.38, .34, .35), (.44, 1.36, .30, .36), (.64, 1.38, .22, .28), (.76, 1.40, .13, .17), (.80, 1.40, .05, .07)],
    hump=[(-.52, 1.66, .10, .06), (-.36, 1.78, .15, .15), (-.16, 1.86, .17, .22), (.06, 1.82, .17, .20), (.26, 1.72, .14, .12), (.38, 1.64, .08, .06)],
    neck=[(.42, 1.46, .16, .25), (.64, 1.36, .15, .22), (.86, 1.27, .12, .165), (1.06, 1.29, .10, .135), (1.22, 1.43, .088, .115), (1.31, 1.62, .078, .100), (1.35, 1.82, .070, .090), (1.37, 1.98, .068, .085), (1.38, 2.07, .060, .070)],
    head=[(1.30, 2.09, .055, .055), (1.36, 2.12, .088, .098), (1.46, 2.11, .090, .102), (1.58, 2.06, .070, .082), (1.70, 2.00, .058, .066), (1.80, 1.955, .060, .066), (1.87, 1.92, .050, .052), (1.90, 1.90, .02, .025)])


def camel(i=0, sit=False, load='bales', cloth='#a5241a', scale=.70):
    """The dromedary of Rajasthan: a long bowed neck, one hump, long legs with knees like cushions; standing or lying on its folded legs. load: bales | saddle."""
    from horse import solid, lump
    from mathutils import noise as pn
    dz = -.80 if sit else 0; S = CAMEL; up_ = lambda q: [(x, z + dz, w, h) for x, z, w, h in q]; P_ = [solid(up_(S['trunk']), seg=30), solid(up_(S['hump']), seg=24), solid(up_(S['neck']), seg=22), solid(up_(S['head']), seg=20)]
    P_ += [lump(1.42, y, 2.155 + dz, .055, .030, .028, -20) for y in (.062, -.062)] + [lump(1.76, y, 1.905 + dz, .085, .028, .030, -26) for y in (.022, -.022)] + [lump(.40, 0, 1.05 + dz, .16, .13, .07, 6)]      # brow, lips, the pad under the breast
    for y in (.19, -.19):
        P_ += [lump(.50, y * .95, 1.46 + dz, .26, .10, .15, 64), lump(.44, y * 1.0, 1.24 + dz, .20, .09, .12, 80), lump(-.66, y * .95, 1.44 + dz, .27, .11, .22, 70), lump(-.56, y * 1.0, 1.22 + dz, .24, .10, .16, 58)]
        if not sit:
            f = .10 if y > 0 else -.02; b = -.12 if y > 0 else .03
            P_ += [solid([(.46, 1.28, .10, .15), (.42, 1.10, .085, .11), (.43 + f * .3, .90, .066, .078), (.45 + f * .6, .70, .055, .060), (.46 + f * .7, .60, .066, .072), (.455 + f * .75, .54, .056, .062), (.455 + f * .85, .36, .040, .043), (.46 + f, .18, .042, .047), (.475 + f, .10, .052, .056), (.50 + f, .045, .075, .062)], y, seg=16), lump(.525 + f, y, .030, .125, .088, .034, 0),
                   solid([(-.68, 1.30, .11, .20), (-.56, 1.10, .098, .155), (-.62 + b * .3, .92, .072, .098), (-.76 + b * .5, .76, .052, .064), (-.83 + b * .6, .66, .054, .070), (-.82 + b * .7, .56, .044, .052), (-.80 + b * .85, .36, .040, .043), (-.79 + b, .18, .042, .046), (-.77 + b, .10, .050, .054), (-.745 + b, .045, .070, .060)], y, seg=16), lump(-.72 + b, y, .030, .115, .080, .034, 0)]
        else:
            yy = y * 1.25; P_ += [solid([(.46, .52, .10, .15), (.40, .36, .09, .11), (.52, .22, .074, .080), (.72, .13, .066, .066), (.84, .10, .070, .072), (.86, .07, .055, .055), (.70, .055, .044, .044), (.50, .055, .050, .048), (.38, .06, .066, .050)], yy, seg=16), solid([(-.66, .54, .12, .20), (-.40, .38, .11, .16), (-.18, .24, .090, .110), (-.12, .16, .075, .080), (-.34, .12, .056, .060), (-.62, .10, .056, .060), (-.80, .08, .060, .058), (-.62, .055, .048, .046), (-.42, .055, .060, .050)], yy * 1.08, seg=16)]
    v, f = [], []
    for a, b in P_: f += [tuple(q + len(v) for q in t) for t in b]; v += a
    before = set(bpy.data.objects); o = mesh(v, f, mat('#808080')); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .018; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = [tuple(p.vertices) for p in e.polygons]; ed = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); bpy.data.objects.remove(o); deg = np.bincount(ed.ravel(), minlength=n)[:, None]
    for _ in range(4):
        s = np.stack([np.bincount(ed[:, 0], v[ed[:, 1], c], n) + np.bincount(ed[:, 1], v[ed[:, 0], c], n) for c in range(3)], 1); v = v * .4 + .6 * s / np.maximum(deg, 1)
    sand, pale, dark = (np.array(lin(c)) for c in ('#c08a50', '#dcb27a', '#7a4c28')); x, z = v[:, 0], v[:, 2] - dz; wool = np.array([pn.noise(Vector(p) * 9) for p in v]); st = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, 1)
    k = np.clip(st(z, 1.70, 1.95) * (x < .5) + st(.30 - (z - np.interp(x, [.4, .9, 1.1, 1.3], [1.36, 1.27, 1.29, 1.6])), .28, .42) * (x > .45) * (x < 1.36) * (z > 1.0), 0, 1) * (.75 + .5 * wool); p = st(1.15 - z, 0, .5) * .8 if not sit else 0 * x; c = sand * (1 - np.clip(k, 0, 1))[:, None] + dark * np.clip(k, 0, 1)[:, None]; c = c * (1 - np.asarray(p))[:, None] + pale * np.asarray(p)[:, None]; c = c * (1 + .16 * wool)[:, None]; j = joint(); mesh(v, f, mat('#ffffff', .75, vcol=True), j, cols=c)
    D = horse.DYE; K, B, T, W = horse.Kit(), horse.Kit(), horse.Kit(), horse.Kit(); black = np.array(lin('#140c08')); red, cream, blue, gold = np.array(lin(cloth)), np.array(lin('#efe0b8')), np.array(lin('#23406e')), D['gold']
    for y in (1, -1):      # eye, nostril, mouth, ear
        B.ball((1.475, y * .083, 2.125 + dz), .021, black); K.tube([(1.38, y * .066, 2.17 + dz), (1.345, y * .10, 2.215 + dz), (1.335, y * .115, 2.255 + dz)], [.030, .032, .006], sand, 8); K.tube([(1.885, y * .036, 1.945 + dz), (1.855, y * .050, 1.955 + dz)], .009, black, 5); K.tube([(1.905, y * .016, 1.895 + dz), (1.84, y * .056, 1.90 + dz), (1.74, y * .062, 1.935 + dz)], .006, black, 5)
    t0 = (-.985, 0, 1.55 + dz); K.tube([t0, (-1.04, -.02, 1.38 + dz), (-1.03, -.02, 1.16 + dz + .1 * sit), (-1.02, -.02, 1.02 + dz + .14 * sit)], [.034, .024, .020, .034], lambda t: sand if t < .72 else dark, 8)
    band = [(1.62, y * a, 2.045 + dz + b) for y, a, b in ((1, .02, .075), (-1, .02, .075), (-1, .072, .0), (-1, .055, -.075), (1, .055, -.075), (1, .072, 0), (1, .02, .075))]; W.tube(band, .012, red, 6)
    for y in (-1, 1): W.tube([(1.62, y * .075, 2.045 + dz), (1.50, y * .092, 2.08 + dz), (1.39, y * .092, 2.14 + dz), (1.345, y * .04, 2.20 + dz)], .012, red, 6); T.tassel((1.62, y * .085, 2.04 + dz), .11, .020, gold, red)
    W.tube([(1.86, -.045, 1.95 + dz), (1.60, -.13, 1.62 + dz), (1.10, -.17, 1.50 + dz), (.52, -.26, 1.68 + dz)], .010, cream, 6)      # the rein from the peg in the nose
    for u in np.linspace(0, 1, 9): x_ = 1.03 + .20 * u; T.tassel((x_, -.115 - .02 * math.sin(u * 3.1), 1.36 + .22 * u + dz), .10, .017, gold, (red, blue)[int(u * 8) % 2])
    top = lambda x: np.interp(x, [q[0] for q in S['hump']], [q[1] + q[3] for q in S['hump']]); rows, cols = [], []; X = np.linspace(-.62, .44, 34)
    for a, x_ in enumerate(X):      # the cloth over hump and flanks
        h = max(top(x_), 1.70) + .025; w = np.interp(x_, [-.62, .44], [.31, .345]) + (.14 if sit else 0); r, q = [], []
        for u in np.linspace(-1, 1, 45):
            au = abs(u); yy = math.copysign(w * (1 - (1 - min(1, au * 1.7)) ** 2.2) ** .5 if au < .59 else w + .012 * math.sin(a * .9), u); zz = h - (h - 1.42) * min(1, au * 1.7) ** 2.1 if au < .59 else 1.42 - (au - .59) / .41 * .44; r.append(Vector((x_, yy, zz + dz))); e = min(a, 33 - a); edge = 1 - au
            q.append(gold if e < 1 or edge < .035 else blue if e < 3 or edge < .11 else gold if edge < .135 else cream if (a % 8 in (3, 4)) and int(au * 22) % 4 == 1 else red)
        rows.append(r); cols.append(q)
    K.rows(rows, cols, closed=False)
    for x_ in X[1::2]: T.tassel((x_, -(np.interp(x_, [-.62, .44], [.31, .345]) + .012 + (.14 if sit else 0)), .985 + dz), .09, .018, gold, cream)
    if load == 'water':      # skins full of water, two on each side, tied at the neck
        for x_, r_ in ((-.34, .24), (.18, .23)):
            hide_, dk = np.array(lin('#6b3f22')), np.array(lin('#3c2212')); K.lathe((x_, -.50, 1.86 + dz), (.10, -.05, -1), [(0, .001, dk), (.0, .045, dk), (.05, .055, dk), (.10, .11, hide_), (.22, r_ * .92, hide_), (.40, r_ * 1.08, hide_ * 1.15), (.56, r_ * .98, hide_), (.68, r_ * .62, hide_ * .8), (.73, .001, dk)], 24)
            W.tube([(x_, -.50, 1.82 + dz), (x_ + .02, -.28, 1.98 + dz), (x_, 0, 2.12 + dz)], .016, cream, 6)
        W.tube([(-.50, -.24, 1.90 + dz), (.34, -.24, 1.90 + dz)], .022, D['wood'], 8)
    if load == 'bales':      # two bales of cloth and grain on each side, roped to a wooden frame
        for x_, c1, c2, r_ in ((-.36, '#d8c296', '#a88a56', .20), (.16, '#b9924e', '#80602e', .22)):
            a, d = np.array(lin(c1)), np.array(lin(c2)); K.lathe((x_ - .25, -.52, 1.42 + dz), (1, 0, 0), [(0, .001, d), (.0, r_ * .55, d), (.03, r_ * .9, a), (.10, r_ * 1.02, a), (.15, r_ * .94, d), (.17, r_ * .94, d), (.22, r_ * 1.04, a), (.29, r_ * 1.04, a), (.34, r_ * .94, d), (.36, r_ * .94, d), (.41, r_ * 1.02, a), (.48, r_ * .9, a), (.51, r_ * .55, d), (.51, .001, d)], 24)
            W.tube([(x_, -.52 - r_ * .9, 1.42 + dz - .02), (x_ + .02, -.50 - r_ * .6, 1.42 + r_ * .85 + dz), (x_ + .02, -.25, 1.86 + dz), (x_, 0, 2.10 + dz)], .013, cream, 6)
        for x_ in (-.40, .20): W.tube([(x_ - .06, -.34, 1.60 + dz), (x_ + .06, -.02, 2.16 + dz), (x_ + .10, .10, 2.26 + dz)], .024, D['wood'], 8); W.tube([(x_ - .06, .34, 1.60 + dz), (x_ + .06, .02, 2.16 + dz), (x_ + .10, -.10, 2.26 + dz)], .024, D['wood'], 8)
        W.tube([(-.46, -.20, 1.88 + dz), (.30, -.20, 1.88 + dz)], .020, D['wood'], 8)
    K.make(horse.CLOTH, j); B.make(horse.METAL, j); T.make(horse.CLOTH, j); W.make(horse.TIMBER, j); j.scale = (scale,) * 3; bpy.context.view_layer.update(); new = everything(before); fg = bake(new, '#a5241a', .5, .35, 'camel')
    for q in new: bpy.data.objects.remove(q)
    return fg


def cameleer(i=0):
    """He sits on his heels beside the resting camel and holds its rope."""
    pose = P(foot=1, x=-.10, dz=.36, gL=(.10, .09, 0), gR=(-.08, -.09, 0), tL=14, tR=20, fR=34, sp=22, head=-8, armR=1, armL=1, oR=(.30, -.10, .38), vR=(-.4, -.9, -.2), oL=(.26, .10, .30), vL=(-.4, .9, -.2))
    return man('villager', pose, SAFFRON, 'mason')


# ------------------------------------------------------------------ Mahoba, about 1182
GEAR['singer'] = dict(GEAR['mahout'], skin='#8f5630', hip=edged('#c8501e', (.012, GLD), (.010, RED)), dhoti=edged('#efe4c8', (.012, RED), (.020, SAF)), pleat=('#efe4c8', RED), beard='short', tache='up', grey=False, hat='pagri', cloth='#c8501e', shawl=True, beads=True, torque=False)
GEAR['paramardi'] = dict(GEAR['minister'], skin='#a86538', hip=edged(weave('dot', 10, .040, '#1f5a52', GLD), (.014, GLD)), dhoti=edged('#f3ead2', (.012, GLD), (.024, '#1f5a52'), (.008, GLD)), cloth='#1f6a5a', grey=False, crown=True, beard='full')
GEAR['farmhand'] = dict(GEAR['mahout'], hip=edged('#a88a5c', (.012, RED)), dhoti=edged('#e6d6ae', (.012, RED)), pleat=('#e6d6ae', RED), beard=None, tache='droop', hat='wrap', trim='#e9dcbc', shawl=False, beads=False, torque=False)


def seated(i=0, gear='farmhand', kind='villager', sp=8, head=-6, hy=0, hands=None, team=SAFFRON, also=None, size=1.):
    """Somebody who sits on the ground with crossed legs."""
    l, r_ = hands or ((.23, .13, .27), (.24, -.12, .27)); pose = P(foot=1, x=-.06, dz=.43, gL=(.30, .02, .05), gR=(.25, -.03, .04), tL=70, tR=-70, sp=sp, head=head, hy=hy, armR=1, armL=1, oR=r_, vR=(-.6, -.9, -.1), oL=l, vL=(-.6, .9, -.1))
    def more(J):
        if size != 1: young(J); J['root'].scale = (size,) * 3; bpy.context.view_layer.update()
        if also: also(J)
    return man(kind, pose, team, gear, also=more)


def singer(i=0):
    """The singer of the ballad with a barrel drum across his knees; one hand strikes, then the other, his head goes with it."""
    a = 2 * math.pi * (i % 6) / 6; u, v = max(0, math.sin(a)) * .12, max(0, -math.sin(a)) * .10
    def drum(J):
        D = horse.DYE; j = joint(); K, W = horse.Kit(), horse.Kit(); w, sk, dk = np.array(lin('#9a4a22')), np.array(lin('#ead8b0')), np.array(lin('#2a1a12')); c = Vector((.30, 0, .245)); ax = Vector((.62, -.78, .0)).normalized(); f = lambda t: c + ax * t
        K.lathe(f(-.27), ax, [(0, .001, dk), (.0, .05, dk), (.001, .055, sk), (.0, .108, sk), (.02, .118, RED_), (.04, .118, RED_), (.05, .122, w), (.18, .155, w), (.27, .165, D['gold']), (.29, .165, D['gold']), (.38, .153, w), (.49, .125, w), (.50, .122, RED_), (.52, .122, RED_), (.54, .112, sk), (.54, .055, sk), (.541, .05, dk), (.541, .001, dk)], 28)
        for k in range(12): t = 2 * math.pi * k / 12; n = ax.cross(Vector((0, 0, 1))).normalized(); m = n.cross(ax); p = lambda q, r, o=0: f(q) + (n * math.cos(t + o) + m * math.sin(t + o)) * r; W.tube([p(-.235, .124), p(-.02, .168, .12), p(.25, .124, .26)], .006, D['cream'], 5)
        K.make(horse.CLOTH, j); W.make(horse.TIMBER, j)
    return seated(i, 'singer', sp=6 + 2 * math.sin(a), head=-14 + 4 * math.sin(a * 2), hands=((.20, .27, .29 + u), (.44, -.21, .30 + v)), also=drum)


RED_ = np.array(lin('#8a2418'))


def village_dog():
    """The village dog of the game seen from near by: a shorter, stronger neck and muzzle, small pricked ears and a tail that stands in a ring, so that nobody takes him for a deer."""
    import beasts
    d = beasts.DOG; nearer = lambda x, z: (x if x < .27 else .27 + (x - .27) * .82, z if x < .27 else .87 + (z - .87) * .90); q = .78
    T = dict(d, curl=1.30, headlen=d['headlen'] * q, poll=nearer(*d['poll']), neck=tuple(nearer(*p) for p in d['neck']), throat=[(*nearer(a, b), w * 1.10, h * 1.10) for a, b, w, h in d['throat']],
             skull=[(a * (q if a > 0 else 1), b, c * (1. if a < .12 else 1.12), e * (1. if a < .12 else 1.22)) for a, b, c, e in d['skull']], eye=(d['eye'][0] * q + .012, *d['eye'][1:]), nostril=(d['nostril'][0] * q, *d['nostril'][1:]), ear=dict(d['ear'], long=.115, wide=.046, to=(-.06, .50, .84)))
    beasts.KINDS['dog_near'] = T; return 'dog_near'


def beast(i=0, what='dog', move='sit', scale=.62, n=8, wear=.3, frame=None):
    """One of the animals of the game (beasts.py) in a pose or a step of its own."""
    import beasts, moves_beasts
    if what == 'dog': what = village_dog()
    before = set(bpy.data.objects); b = beasts.Beast(what)
    pose = {'sit': lambda: moves_beasts.dog_moves()[0]['sit'][(0, 1, 0, 3)[i % 4]], 'stand': lambda: moves_beasts.COW_STAND[(0, 7, 0, 3)[i % 4]], 'look': lambda: moves_beasts.STAND[0]}[move](); b.pose(pose, 0, scale); bpy.context.view_layer.update(); new = everything(before); f = bake(new, SAFFRON, .42, wear, what)
    for o in new: bpy.data.objects.remove(o)
    return f


def carrying(i=0, gear=None, c=CLAY):
    """A woman who walks home with a full pot on her head, one hand at its rim."""
    import moves_villager as mv
    a = 2 * math.pi * (i % 8) / 8; st = .13 * math.sin(a); pose = P(foot=1, sp=0, head=0, gL=(st, .06, max(0, .04 * math.cos(a))), gR=(-st, -.06, max(0, -.04 * math.cos(a))), tL=8, tR=10, armR=1, oR=(.10, -.19, 1.37), vR=(.3, -1, -.2), aL=(8 + 14 * math.sin(a), 10, -12), eL=18)
    def also(J): bpy.context.view_layer.update(); at = Vector(mv.crown(J)); pot(at + Vector((0, 0, .155)), .15, c)
    return man('villagerw', pose, gear=gear, also=also)


def gazing(i=0, gear='paramardi'):
    """King Paramardi at the parapet of his roof; one hand lies on the stone, he looks into the distance."""
    pose = P(foot=1, sp=5, gL=(.07, .07, 0), gR=(-.09, -.08, 0), tL=10, tR=24, head=(-4, -5, -4, -3)[i % 4], armL=1, oL=(.34, .13, .70), vL=(-.5, .9, -.3), aR=(4, 12, -12), eR=24)
    return man('villager', pose, SAFFRON, gear)


# ------------------------------------------------------------------ Tarain, 1191 and 1192
GEAR['muizz'] = dict(GEAR['ghuridlancer'], cols=('#8e979c', '#d8b25a'), long='#3a2230', metal='#c9a24a', trim='#d8ae48', beard='full')
GEAR['govind'] = dict(GEAR['elephant'], cloth='#f0e2c0', crown=True, beard='full', cloak=True)
GEAR['khalji'] = dict(GEAR['ghuridarcher'], beard=None, tache='none', braids=True, quiver=False)
GEAR['rajputfoot'] = dict(GEAR['bearer'], cloth='#b3261a', coat=edged('#a87a3c', (.012, RED)), skirt=edged('#a87a3c', (.012, GLD), (.020, RED)), sleeve=edged('#a87a3c', (.012, RED)), shawl=True)


def hidden(o):
    for q in [o, *o.children_recursive]: q.hide_render = True


def unarmed(M, spine=0, head=0, twist=0):
    """The weapon is out of his hand; the body tips by so many degrees."""
    J = M.riders[0][0]
    for k in J['items'].values(): hidden(k)
    J['spine'].rotation_euler.y += math.radians(spine); J['head'].rotation_euler.y += math.radians(head); J['spine'].rotation_euler.z += math.radians(twist)


def two_on_a_horse(M):
    """The wounded ruler hangs forward; the young soldier has jumped up behind him, holds him with one arm and rides."""
    from mounted import sit_astride
    import moves_horse as mh; SCALE = people.SCALE
    unarmed(M, 16, 24); J, _, seat, _ = M.riders[0]; b = M.beasts[0][0]; bpy.context.view_layer.update(); keep, people.WHAT = people.WHAT, 'ghuridarcher'; was = GEAR['ghuridarcher']; GEAR['ghuridarcher'] = GEAR['khalji']
    K = soldier('archer', True); hip = Vector((0, 0, .605 * SCALE)); r = mh.RI(rein=1, sp=10, head=-4); S = b.tr.matrix_world @ Matrix.Translation(Vector(seat) + Vector((-.235, 0, .035)) + hip) @ Matrix.Translation(-hip)
    r = dict(r, hL=(56, 38), hR=(56, 38), kL=78, kR=78, armL=1, armR=1, oL=(.40, .10, .80), vL=(.1, 1, -.4), oR=(.40, -.10, .78), vR=(.1, -1, -.4)); apply(K, r, 0, 'idle', 0, '', seat=S); sit_astride(K)
    for k in K['items'].values(): hidden(k)
    GEAR['ghuridarcher'] = was; people.WHAT = keep


def turned_back(M):
    """The rider shoots over the tail of his horse."""
    J = M.riders[0][0]; J['spine'].rotation_euler.z += math.radians(152); J['spine'].rotation_euler.y += math.radians(-6)


def nobody(M):
    """An elephant whose riders are gone."""
    for r in M.riders:
        J = r[0]; hidden(J['root'])
        for o in J['meshes']: o.hide_render = True
        for k in J['items'].values(): hidden(k)


def trunk_down(M, i=0):
    """The elephant that was left alone lets its trunk hang to the ground, where the tip feels about in the dust."""
    import moves_elephant as me
    b = M.beasts[0][0]; p = me.idle(i % 6); b.nose[0].scale = (1, 1, 1.13); p['nose'] = (-1, 0, 0, 3, 9 + 2 * i, 16 + 5 * i); p['swing'] *= .4; b.pose(**p); bpy.context.view_layer.update()


def warming(i=0, side=0, gear='rajputfoot'):
    """A soldier of the long siege crouches by the fire and holds his palms to it."""
    q = .02 * math.sin(2 * math.pi * i / 4)
    pose = P(foot=1, x=-.10, dz=.36, sp=22, head=-12, gL=(.10, .10, 0), gR=(-.02, -.10, 0), tL=14, tR=20, armR=1, oR=(.42, -.10, .50 + q), vR=(-.3, -.9, -.7), armL=1, oL=(.40, .12, .52 - q), vL=(-.3, .9, -.7))
    return man('villager', pose, ('#b0562c', '#2f5a6c')[side], gear)


def besieger(i=0, gear='prithviraj', bow=0):
    """Prithviraj on foot before the fort that does not open: arms behind him, weight on one leg."""
    pose = P(foot=1, sp=-2 + bow * .3, gL=(.10, .08, 0), gR=(-.05, -.07, 0), tL=14, tR=22, head=(-6, -7, -5, -6)[i % 4] + bow, armR=1, oR=(-.14, -.05, .60), vR=(-1, -.8, 0), armL=1, oL=(-.14, .03, .62), vL=(-1, .8, 0))
    return man('archer', pose, SAFFRON, gear, also=lambda J: [hidden(k) for k in J['items'].values()])


# ------------------------------------------------------------------ the Hydaspes, 326 BCE, and Kalinga, about 261 BCE
GEAR['porus'] = dict(GEAR['elephant'], skin='#9c5c32', cloth='#e9d6a8', crown=True, beard='full', cloak=True)
GEAR['meroes'] = dict(GEAR['bhamashah'], beard='full', skin='#a5663a')
GEAR['scribe'] = dict(GEAR['minister'], beard=None, grey=True, crown=False)


def bare(M):
    """The elephant alone: no riders, no cloth, no straps."""
    nobody(M)
    for o in M.beasts[0][0].gear: hidden(o)


def of_stone(o, c='#857b6d'):
    """Turns a figure into one piece of weathered rock."""
    import bmesh
    q = mat(c, .95); me = o.data; ivory = []      # no thin tusks: stone would not carry them
    for k, m in enumerate(me.materials):
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); v = p.inputs['Base Color'].default_value if p and not p.inputs['Base Color'].links else (0, 0, 0)
        if min(v[0], v[1]) > .75: ivory.append(k)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in ivory and sum(u.co.z for u in f.verts) / len(f.verts) > .5], context='FACES'); b.to_mesh(me); b.free()
    me.materials.clear(); me.materials.append(wood_nodes(q, .9)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); return o


def rock_elephant(i=0):
    """The elephant of Dhauli: only its forepart comes out of the rock."""
    return of_stone(cast('elephant', 'idle', 0, 8, also=bare, wear=.9, flat=.6))


def cupbearer(i=0):
    """The friend of Porus holds a bowl of water out to him with both hands."""
    q = (0, .006, .010, .004)[i % 4]; pose = P(foot=1, sp=14, head=-6, gL=(.12, .07, 0), gR=(-.10, -.07, 0), tL=8, tR=20, armL=1, oL=(.38, .08, .74 + q), vL=(-.4, .9, -.5), armR=1, oR=(.38, -.08, .74 + q), vR=(-.4, -.9, -.5))
    def bowl(J): j = joint(); B = horse.Kit(); D = horse.DYE; p = Vector((.45, 0, .74 + q)); w = np.array(lin('#5a8a94')); B.lathe(p, (0, 0, 1), [(-.02, .001, D['gold']), (-.02, .030, D['gold']), (.0, .050, D['gold']), (.045, .068, D['gold']), (.075, .072, D['gold']), (.078, .066, D['gold']), (.066, .060, w), (.066, .001, w)], 22); B.make(horse.METAL, j)
    return man('villager', pose, gear='meroes', also=bowl)


def thirsty(i=0):
    """Porus, down from his elephant, wounded in the right shoulder; he sits on a stone and reaches for the water. Even so he is a big man."""
    q = (0, -.004, -.008, -.003)[i % 4]; pose = P(foot=1, x=-.02, dz=.30, sp=10 + 40 * q, head=2, gL=(.26, .10, 0), gR=(.20, -.12, 0), tL=8, tR=-6, armL=1, oL=(.42, .10, .66), vL=(-.3, .9, -.6), aR=(6, 14, -20), eR=52)
    def more(J):
        j0 = joint(); K0 = horse.Kit(); g0 = np.array(lin('#857a6c')); K0.lathe((-.05, 0, 0), (.06, 0, 1), [(0, .25, g0 * .7), (.06, .275, g0 * .85), (.16, .270, g0), (.25, .235, g0 * 1.1), (.295, .17, g0 * 1.15), (.31, .001, g0 * 1.15)], 9); K0.make(horse.TIMBER, j0); bpy.context.view_layer.update()
        for k in [*J['items'].values(), J['shield']]: hidden(k)      # his arms lie elsewhere: only the bowl is between the two men
        a, b = J['armR'].matrix_world.translation, J['spine'].matrix_world.translation; j = joint(); K = horse.Kit(); c = np.array(lin('#efe6d0')); r = np.array(lin('#a8322a')); K.tube([a + Vector((.02, -.075, -.05)), a + Vector((.075, .0, -.03)), a + Vector((.01, .06, .0)), a + Vector((-.07, .0, -.03)), a + Vector((.02, -.075, -.05))], .032, c, 8); K.ball(a + Vector((.03, -.105, -.05)), .022, r); K.make(horse.CLOTH, j)      # a bandage
    return man('swordsman', pose, SAFFRON, 'porus', also=more)


def reading(i=0):
    """A scribe with a strip of palm leaf from which he reads the words to the mason."""
    pose = P(foot=1, sp=6, head=14, gL=(.06, .07, 0), gR=(-.06, -.07, 0), tL=8, tR=20, armL=1, oL=(.30, .12, .84), vL=(-.3, .9, -.7), armR=1, oR=(.30, -.12, .84), vR=(-.3, -.9, -.7))
    def leaf(J): q = box(.36, .05, .055, (.36, -.10, .875), mat('#dcc58a', .9)); q.rotation_euler = (0, -.22, 0)
    return man('villager', pose, gear='scribe', also=leaf)


def chiseling(i=0):
    """A mason cuts letters into the rock before him: the chisel stands still, the mallet swings."""
    u = (.0, .55, 1., .45)[i % 4]; pose = P(foot=1, sp=4, head=-8, gL=(.12, .08, 0), gR=(-.10, -.08, 0), tL=8, tR=18, armL=1, oL=(.40, .08, .96), vL=(-.3, .9, -.6), armR=1, oR=(.32 - .22 * u, -.13, .98 + .14 * u), vR=(-.5, -.9, -.3))
    def tools(J):
        j = joint(); K = horse.Kit(); D = horse.DYE; h = J['handL'].matrix_world.translation; K.tube([Vector((h.x - .05, h.y - .05, h.z)), Vector((h.x + .17, h.y - .05, h.z + .01))], .014, np.array(lin('#5a5a60')), 7); r = J['handR'].matrix_world.translation; a = Vector((math.sin(.9 - 1.1 * u), 0, math.cos(.9 - 1.1 * u))); K.tube([r - a * .05, r + a * .16], .013, D['wood'], 7); n = Vector((a.z, 0, -a.x)); K.lathe(r + a * .17 - n * .06, n, [(0, .001, D['wood']), (0, .045, D['wood']), (.12, .045, D['wood']), (.12, .001, D['wood'])], 14); K.make(horse.TIMBER, j)
    return man('villager', pose, gear='mason', also=lambda J: (no_peg(J), tools(J)))


# ------------------------------------------------------------------ Hammira of Ranthambore, 1291 to 1301
# No picture of these men from their own time is known. Hammira's side: bare or lightly clad men with tied hair, after memorial stones in general; Delhi: long coats and small turbans, guessed after the Jami al-tawarikh.
GEAR['hammira'] = dict(GEAR['mahout'], skin='#a86538', hip=edged(weave('dot', 10, .040, '#f3ead2', GLD), (.014, GLD), (.010, RED)), dhoti=edged('#f6ead0', (.012, GLD), (.020, RED), (.008, GLD)), pleat=('#f6ead0', GLD), beard=None, tache='up', grey=False, hat='band', trim=GLD, shawl=True, beads=True, torque=True)
GEAR['hammira2'] = dict(GEAR['hammira'], hip=edged(weave('dot', 10, .040, '#e08a24', '#f6d48a'), (.014, GLD)), dhoti=edged('#e8942c', (.012, GLD), (.020, '#a8401a'), (.008, GLD)), pleat=('#e8942c', GLD))      # the last morning: saffron
GEAR['virama'] = dict(GEAR['hammira'], hip=edged('#2c5a86', (.014, GLD)), dhoti=edged('#e9d9b0', (.012, GLD), (.020, '#2c5a86'), (.008, GLD)), pleat=('#e9d9b0', '#2c5a86'), hat='knot', shawl=False, tache='droop')
GEAR['jaja'] = dict(GEAR['minister'], hip=edged('#8a4a24', (.014, GLD)), hat='wrap', trim='#e9dcbc', torque=False)
GEAR['ranfoot'] = dict(GEAR['spearman'], dhoti=edged('#e9d9b0', (.014, RED), (.012, GLD)), pleat=('#e9d9b0', RED), hat='knot', trim=GLD)
GEAR['jalal'] = dict(GEAR['home'], coat=edged('#f1e8d2', (.012, '#8a6a3a')), skirt=edged('#f1e8d2', (.012, '#8a6a3a')), sleeve=edged('#f1e8d2', (.012, '#8a6a3a')), long=edged('#f1e8d2', (.018, '#8a6a3a')), dhoti=edged('#f1e8d2', (.012, '#8a6a3a')), cloth='#f6f0e0', beard='full', grey=True, tache='droop')
def robed(c, trim_, wound='#efe4c8', **q): return dict(GEAR['home'], **{**dict(coat=edged(c, (.012, trim_)), skirt=edged(c, (.012, trim_)), sleeve=edged(c, (.012, trim_), (.014, GLD)), long=edged(c, (.018, trim_)), dhoti=edged(c, (.012, trim_)), cloth=wound), **q})
GEAR['poet'] = robed('#2f6a5c', GLD, beard='short'); GEAR['officer'] = robed('#7a2a3a', GLD, beard='full'); GEAR['envoy'] = robed('#3c5486', GLD, '#f6f0e0', beard='full'); GEAR['porter'] = robed('#b08a58', '#6a4a2a', '#d9c49a', beard='short')
GEAR['alauddin'] = robed(weave('loz', 12, .046, '#7e2320', '#5a1410', GLD), GLD, '#f2e2b4', beard='full', tache='up'); GEAR['nusrat'] = dict(GEAR['muizz'], long='#4a3a22', metal='#aab4b8')
GEAR['guest'] = dict(GEAR['khalji'], tache='droop', beard='point', pouch=True)      # Muhammad Shah the Mongol: felt cap with fur, coat closed at the side

STAND = dict(gL=(.08, .07, 0), gR=(-.06, -.07, 0), tL=10, tR=20)
ARMS = dict(
    rest=dict(aR=(6, 12, -12), eR=26, aL=(6, 12, -12), eL=26),
    show=dict(armR=1, oR=(.34, -.16, .84), vR=(-.4, -.9, -.5), aL=(6, 14, -12), eL=30),      # one hand says: this is so
    stop=dict(armR=1, oR=(.32, -.14, 1.00), vR=(-.4, -.9, -.6), aL=(4, 14, -12), eL=24),      # a raised hand ends the talk
    touch=dict(armR=1, oR=(.42, -.10, .98), vR=(-.4, -.9, -.6), aL=(6, 12, -12), eL=24),
    fold=dict(armR=1, armL=1, oR=(.20, .05, .76), vR=(-.4, -1, -.3), oL=(.20, -.05, .72), vL=(-.4, 1, -.3)),
    heart=dict(armR=1, oR=(.17, -.02, .84), vR=(-.4, -1, -.4), aL=(6, 12, -12), eL=24),
    before=dict(armR=1, oR=(.27, -.09, .72), vR=(-.5, -.9, -.4), armL=1, oL=(.27, .07, .70), vL=(-.5, .9, -.4)),
    behind=dict(armR=1, oR=(-.14, -.05, .60), vR=(-1, -.8, 0), armL=1, oL=(-.14, .03, .62), vL=(-1, .8, 0)),
    stone=dict(armL=1, oL=(.34, .13, .70), vL=(-.5, .9, -.3), aR=(4, 12, -12), eR=24),      # a hand on the wall
    ahead=dict(armR=1, oR=(.44, -.12, .92), vR=(-.4, -.9, -.6), aL=(6, 12, -12), eL=24),
    shield=dict(armR=1, armL=1, oR=(.36, -.10, .80), vR=(-.4, -.9, -.5), oL=(.36, .10, .80), vL=(-.4, .9, -.5)),
    wide=dict(armR=1, armL=1, oR=(.20, -.42, .86), vR=(-.3, -.9, -.4), oL=(.20, .42, .86), vL=(-.3, .9, -.4)))


def stands(i=0, gear='hammira', arms='rest', kind='villager', sp=2, head=0, team='#a5241a', breath=0., holds=None, step=None, **more):
    """Somebody who stands and does one plain thing with his arms (ARMS). holds(J) puts something into his hands; nobody carries weapons here unless he is an archer or a spearman of the game."""
    q = breath * math.sin(2 * math.pi * i / 4); pose = P(foot=1, sp=sp + q, head=head - q, **{**STAND, **(step or {}), **ARMS[arms], **more})
    def also(J):
        for n, k in J['items'].items(): hidden(k)
        if J.get('shield') and hasattr(J['shield'], 'children_recursive'): hidden(J['shield'])
        if holds: bpy.context.view_layer.update(); globals()['hold_' + holds](J)
    return man(kind, pose, team, gear, also=also)


def hand(J, n='R'): return J['hand' + n].matrix_world.translation
def hold_letter(J): h = hand(J); q = box(.030, .16, .26, h + Vector((.05, .0, .05)), mat('#efe2bc', .9)); q.rotation_euler = (0, -.35, 0)
def hold_roll(J): h = hand(J); j = joint(); K = horse.Kit(); a = h + Vector((.0, -.11, .02)); c = np.array(lin('#efe2bc')); K.tube([a, a + Vector((.10, .20, .06))], .030, c, 10); K.tube([a + Vector((.045, .09, .027)), a + Vector((.055, .11, .033))], .034, np.array(lin('#a5241a')), 10); K.make(horse.CLOTH, j)
def hold_tablet(J): h = hand(J, 'L'); q = box(.20, .28, .022, h + Vector((.10, -.05, .03)), mat('#e6d2a0', .9)); q.rotation_euler = (0, -.5, 0); r = hand(J); j = joint(); K = horse.Kit(); K.tube([r + Vector((.02, 0, -.03)), r + Vector((.0, -.02, .12))], .007, np.array(lin('#3a2414')), 6); K.make(horse.TIMBER, j)
def hold_keys(J):
    j = joint(); K = horse.Kit(); h = hand(J) + Vector((.045, -.03, -.02)); c = np.array(lin('#b9b4a4')); K.tube([h + Vector((0, .045 * math.cos(t), .045 * math.sin(t))) for t in np.linspace(0, 6.28, 14)], .009, c, 6)
    for k in range(4): a = h + Vector((.004 * k, -.03 + .02 * k, -.045)); K.tube([a, a + Vector((0, -.02 + .015 * k, -.13))], .009, c, 6); K.tube([a + Vector((0, -.02 + .015 * k, -.13)), a + Vector((0, .015 + .015 * k, -.125))], .009, c, 6)
    K.make(horse.METAL, j)
def hold_lamp(J):
    j = joint(); B, K = horse.Kit(), horse.Kit(); D = horse.DYE; p = hand(J) + Vector((.06, 0, .02)); B.lathe(p, (0, 0, 1), [(-.02, .001, D['gold']), (-.02, .025, D['gold']), (.0, .055, D['gold']), (.035, .070, D['gold']), (.040, .062, D['gold']), (.02, .001, D['gold'])], 20); B.make(horse.METAL, j); carved_flame(p + Vector((.04, 0, .04)), .15, .030)
def hold_stool(J):
    """A round stool of cane held up like a shield; one arrow sticks in its seat."""
    j = joint(); K, W = horse.Kit(), horse.Kit(); D = horse.DYE; p = hand(J) + Vector((.10, .10, .10)); c, d = np.array(lin('#b98a4c')), np.array(lin('#7a5228')); K.lathe(p, (1, 0, .10), [(-.03, .001, d), (-.03, .24, d), (.0, .265, c), (.05, .265, c), (.07, .24, c), (.072, .12, np.array(lin('#d8b276'))), (.074, .001, np.array(lin('#d8b276')))], 26); K.make(horse.CLOTH, j)
    for y, z in ((.16, .16), (-.16, .16), (.16, -.16), (-.16, -.16)): W.tube([p + Vector((-.02, y, z)), p + Vector((-.36, y * 1.15, z * 1.15))], .020, d, 7)
    W.tube([p + Vector((.05, .0, .06)), p + Vector((.52, -.02, .13))], .011, np.array(lin('#8a5a30')), 6); W.make(horse.TIMBER, j)
    for a in (0, 2.1, 4.2): q = p + Vector((.44, -.02, .118)); K2 = horse.Kit(); K2.tube([q, q + Vector((.03, .045 * math.cos(a), .045 * math.sin(a))), q + Vector((.10, .04 * math.cos(a), .04 * math.sin(a)))], .010, np.array(lin('#e8dcc0')), 5); K2.make(horse.CLOTH, j)
def hold_whip(J): h = hand(J); j = joint(); K = horse.Kit(); K.tube([h - Vector((.05, 0, .03)), h + Vector((.20, 0, .10)), h + Vector((.46, 0, .16))], .010, np.array(lin('#4a2a16')), 6); K.make(horse.TIMBER, j)
def hold_bag(J): h = (hand(J) + hand(J, 'L')) / 2; ball(.17, mat('#c8ac7a', .95), None, h + Vector((.06, 0, .06)), (1.15, .9, .75), seg=14); ball(.045, mat('#8a6a40', .95), None, h + Vector((.20, -.04, .14)), seg=8)
def hold_basket(J):
    h = (hand(J) + hand(J, 'L')) / 2; j = joint(); K = horse.Kit(); c, d = np.array(lin('#a8783c')), np.array(lin('#6b4722')); e = np.array(lin('#8a6238')); K.lathe(h + Vector((.05, 0, -.05)), (0, 0, 1), [(0, .001, d), (0, .11, d), (.05, .145, c), (.09, .155, d), (.13, .175, c), (.15, .18, d), (.16, .165, d), (.20, .11, e), (.23, .001, e)], 20); K.make(horse.CLOTH, j)
def hold_board(J): h = hand(J); q = box(.03, .34, .24, h + Vector((.04, .05, .04)), mat('#e2cf9e', .9)); q.rotation_euler = (0, -.5, 0)


def engine(i=0, anim='idle', at=0, team='#8a1a22'):
    """The stone thrower of the game seen from its side (stonethrower.py): a guess at how such machines looked about 1300."""
    import stonethrower
    before = set(bpy.data.objects); people.WHAT = 'cannon'; t = stonethrower.machine()(); t.pose(anim, at, 1, 0); bpy.context.view_layer.update(); new = everything(before); f = bake(new, team, .5, .45, 'engine')
    for o in new: bpy.data.objects.remove(o)
    return f


def heron(i=0, c='#eef0ea'):
    """A white heron on one leg at the water."""
    before = set(bpy.data.objects); j = joint(); K = horse.Kit(); w, y, d = np.array(lin(c)), np.array(lin('#d8a030')), np.array(lin('#4a4a40')); K.tube([(-.22, 0, .52), (-.06, 0, .58), (.08, 0, .62), (.13, 0, .68)], [.010, .085, .075, .035], w, 12); K.tube([(.12, 0, .66), (.16, 0, .78), (.09, 0, .88), (.13, 0, .98), (.17, 0, 1.00)], [.034, .024, .020, .024, .028], w, 10); K.tube([(.18, 0, 1.0), (.34, 0, .975)], [.018, .003], y, 7)
    K.tube([(-.02, 0, .52), (.0, 0, .27), (-.01, 0, .02), (.07, 0, .0)], .009, d, 6); K.tube([(-.04, -.03, .52), (.08, -.03, .38), (-.02, -.03, .30)], .009, d, 6); K.make(horse.CLOTH, j); bpy.context.view_layer.update(); new = everything(before); f = bake(new, '#ffffff', .6, .2, 'heron')
    for o in new: bpy.data.objects.remove(o)
    return f


def dismounted(M):
    """A rider who carries no weapon in his hand and only looks."""
    unarmed(M, -3, -8)
