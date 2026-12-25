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
    worn = mth('MULTIPLY', mth('MAXIMUM', mth('MULTIPLY', edge, rng(fine, .42, .58)), mth('MULTIPLY', spot, rng(fine, .50, .56))), wear)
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
    before = [K.make(horse.CLOTH, j)]; bpy.context.view_layer.update(); o = bake(before, WHITE, .5, .1, 'bird'); [bpy.data.objects.remove(q) for q in before]; bpy.data.objects.remove(j); return o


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
    T = J['items']; g = T['+' + n]; bpy.context.view_layer.update(); g.location = J['root'].matrix_world.inverted() @ mv.crown(J)
    for o in g.children: o.hide_render = False; o.visible_camera = True


def no_peg(J):      # the mason of the story sets stones, no tent pegs
    for o in J['items']['+peg'].children: o.hide_render = True
    h = J['handL'].matrix_world @ Vector((.05, 0, -.10)); box(.24, .20, .15, tuple(h), mat('#cbb294', .9))


def carved_flame(at, h=.34, r=.075):
    """A flame of painted wood that gives light."""
    j = joint(); j.location = at
    for k, (c, p, s) in enumerate((('#ff5a00', .60, 1.), ('#ff9a08', .95, .70), ('#ffd24a', 1.3, .42))):
        m = bpy.data.materials.new('flame'); m['wood'] = 1; m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = p
        loft([(-.10 * h, r * .35 * s, r * .35 * s), (.12 * h, r * s, r * s, .004), (.36 * h, r * .92 * s, r * .92 * s, .012), (.62 * h, r * .52 * s, r * .52 * s, -.012), (1.0 * h, .002, .002, .020)], m, j, (0, -.03 * k, 0), seg=14, sub=4)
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
