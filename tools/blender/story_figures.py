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
    before = set(bpy.data.objects); people.WHAT = 'cannon'; c = gunpowder.Cannon(); c.pose('walk', i % 8, 8, 0)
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
