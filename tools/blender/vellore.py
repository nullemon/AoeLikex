"""The people of the siege of Vellore (1677-78) and of the last ride of Chhatrapati Shivaji Maharaj from Jalna to Patta (November 1679); heroes.py and footheroes.py ask this file for their dress.

Known (docs/places/vellore.md and lastride.md give the books): Narahari Rudra led the siege; Abdullah Khan, of African descent, held the fort for Bijapur; Bahirji Naik, the chief scout, found the hidden way; Sidhoji
Nimbalkar held the rear and fell; Ranmast Khan, an officer of Padshah Aurangzeb, followed them. No likeness of any of them was found.
Ours: all colours and faces. The Marathas in quilted or plain cotton coats, tight trousers and wound turbans as elsewhere in this game; Abdullah Khan in the dress of the court of Bijapur, as the painted officers of
the Deccan wear it; Ranmast Khan in mail and helmet as the other Mughal officers here. The load from Jalna goes on a pack horse led by a man; no ox is used and no animal is ever harmed."""
from core import *
import people as pe
from people import edged, weave, C, CRM, GLD, MAD, TEAM

INDIGO, RAW, ASH = '#24427a', '#e9dcc0', '#a99a80'
def coat(c, line, edge, **k):
    return {**dict(skin='#9c6038', torso='quilt', coat=(c, line, edge), edge=edge, sleeve=edged(c, (.012, edge)), long=edged(c, (.012, edge)), dhoti=edged(RAW, (.012, edge)), nopleat=True, hem=.275, beard=None, tache='up', hat='pagri', plain=True, cloth='#b3241c', trim=GLD,
                   shins='boot', boot=('#5a3018', GLD, RAW), baldric=True), **k}
GREEN = '#1f5a48'
FOOT_GEAR = dict(
    narahari=coat('#2f6a86', '#17394e', '#f0c25c', skin='#a5683e', cloth='#e07a1c', torque=True, dagger=True),
    abdullahkhan=dict(skin='#4e2f1e', torso='lamellar', cols=('#6a7278', '#aab4b9'), sleeve=edged(GREEN, (.012, GLD)), long=edged(GREEN, (.016, GLD)), dhoti=edged(GREEN, (.014, GLD), (.012, CRM)), nopleat=True, hem=.285, beard='full', tache='up', grey=True, hat=None, trim=GLD,
                      shins='boot', boot=('#5a2a18', GLD, CRM), baldric=True, dagger=True, torque=True, belly=True),
    grainbearer=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#b99a72', (.012, '#6e4a2c')), pleat=('#c4a67e', '#8e7048'), hem=.190, beard='short', tache='droop', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins=None, barefoot=True))
GEAR = dict(
    bahirji=coat('#7a5a34', '#4e3820', '#d8b070', skin='#8a5230', cloth='#2f5a3a', trim='#d8b070', beard='short', cloak=True, cloakcloth=edged('#3f3a34', (.016, '#8a7a60')), cloakneck='#3f3a34', pouch=True),
    sidhoji=dict(coat('#e6a01e', '#a5601a', '#8e2418', skin='#a5683e', cloth='#f4ecd8', torque=True, dagger=True), torso='mail', mail=pe.MAIL),
    ranmastkhan=dict(coat('#5a2432', '#e0b45a', GLD, skin='#b98052', beard='full', torque=True, dagger=True, hat='helmet', metal='#c9d2d6', spire=True, boot=('#2a1a14', GLD, CRM)), torso='mail', mail=pe.MAILG),
    tiredrider=dict(coat('#c9b690', '#8f7650', '#7a4a30', skin='#8a5434', cloth=TEAM, trim='#c9b48c', beard='short', tache='droop', boot=('#5a4028', '#8a7a60', '#b9a888')), dhoti=edged('#b9a888', (.012, '#7a4a30'))),
    jalnaload=dict(FOOT_GEAR['grainbearer'], skin='#8a5530', torso='tunic', coat=edged('#e6d6ae', (.012, MAD)), skirt=edged('#e6d6ae', (.012, MAD)), sleeve='#e6d6ae', hem=.200, tache='up', beard=None))


# ------------------------------------------------------------------ the man with the sack
def sack(sp):
    """A sack of rice across his right shoulder and neck, tied at the mouth."""
    g = joint(sp, (-.040, -.120, .340)); g.rotation_euler = (R(-6), R(4), R(12)); jute, dark, rope = mat('#a88a54', .95), mat('#5f4824', .95), mat('#6a4a26', .9)
    loft([(-.265, .020, .020), (-.250, .070, .062), (-.200, .108, .092), (-.080, .122, .102), (.080, .124, .104), (.190, .104, .088), (.236, .050, .044), (.262, .030, .028), (.300, .062, .050), (.312, .020, .020)], jute, g, rot=(0, 90, 0), sub=4, seg=20)
    tube(pe.ringpts(.034, .032, 0, n=14), .011, rope, _ring(g), closed=True, seg=6)
    for x in (-.13, .02, .15): tube([(x + .006 * math.sin(3 * a), .126 * math.cos(a), .106 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(24))], .0045, dark, g, closed=True, seg=5)      # seams of the coarse cloth


def _ring(g): j = joint(g, (.256, 0, 0)); j.rotation_euler = (0, R(90), 0); return j


def carry(p):
    """Bent a little under the load, the right hand up at the sack, the left arm swinging."""
    p = dict(p); p.update(sp=p.get('sp', 0) + 9, head=p.get('head', 0) + 2, armR=1, oR=(.215, -.185, 1.02), vR=(.1, -1, -.9), item=''); return p


# ------------------------------------------------------------------ the load from Jalna: a pack horse led by a man
class Pack:
    """A strong bay country horse at a slow walk with two chests, two bales and a roll of cloth; a man walks at its head with the rope. 'left': it stands alone with its load, quite unharmed."""
    def __init__(self):
        import maratha as ma, horse
        self.man = pe.soldier('jalnaload', True); self.riders = [(self.man, '', None, None)]; b = self.b = ma.Nag('horse', '#6a4226'); H = horse.H; self.lines = []; T = b.touch; K, M = horse.Kit(), horse.Kit()
        cloth, red, wood, brass, rope = C('#d8c49a'), C('#9c2a20'), C('#7a4a26'), C('#d8a23a'), C('#8a6a3a')
        def pad(x, h, e, t): return horse.weave(e, t, ((.030, horse.DYE['team']), (.010, C('#d8a23a'))), horse.pick(abs((x / .07) % 1 - .5) > .40, C('#a5875a'), np.repeat(C('#c9b088')[None], len(x), 0)))
        ma._Beast.cloth(b, -.32, .30, 10, pad, .022, .12)
        def box_(c, l, w, h, col, soft=0.):
            q = lambda t, r: math.copysign(abs(t) ** (.34 + soft), t) * r; rows, cols = [], []
            for z, k in ((-.5, .02), (-.5, .92), (-.44, 1), (.0, 1 + .05 * soft), (.44, 1), (.5, .92), (.5, .02)): rows.append([Vector(c) + Vector((q(math.cos(a), l / 2 * k), q(math.sin(a), w / 2 * k), z * h)) for a in (2 * math.pi * s / 28 for s in range(28))]); cols.append(np.array(col) * (.8 if abs(z) == .5 else 1))
            K.rows(rows, cols)
        z = .80 * H; sides = [T((-.02, 0, .74 * H), (0, s, .10)).y for s in (1, -1)]
        for s, y in zip((1, -1), sides):
            y += s * .135; box_((.10, y, z - .02), .30, .22, .27, wood); box_((-.24, y, z), .30, .23, .30, cloth, .25)      # a chest in front, a bale behind
            for x in (.02, .18): M.tube([(x, y - s * .11, z + .125), (x, y + s * .116, z + .125), (x, y + s * .120, z - .15)], .010, brass, 6)
            M.ball((.10, y + s * .118, z + .03), .022, brass, 8)
            for x in (-.32, -.16): K.tube([(x, y - s * .11, z + .16), (x, y + s * .105, z + .155), (x, y + s * .125, z), (x, y + s * .105, z - .155)], .011, rope, 6)
        top = T((-.06, 0, .8 * H), (0, 0, 1)).z; box_((-.06, 0, top + .13), .52, .40, .22, red, .35)      # a big bale of red cloth on top, roped
        for x in (-.22, -.06, .10): K.tube([(x, -.16, top - .02), (x, -.215, top + .10), (x, -.15, top + .238), (x, 0, top + .250), (x, .15, top + .238), (x, .215, top + .10), (x, .16, top - .02)], .013, rope, 6)
        K.tube([(-.30, .02, top + .29), (.18, .02, top + .29)], .062, lambda t: C('#e6d6ae') if abs(t - .5) > .05 else rope, 14)
        for o in (K.make(horse.CLOTH, b.tr), M.make(horse.METAL, b.tr)): o['earth'] = 1; b.gear.append(o)
        for o in b.gear[-2:]: b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        self.walk = pe.walk(8)

    def pose(self, anim, i, n, d):
        import horse
        for o in self.lines: bpy.data.objects.remove(o)
        self.lines = []; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); go = anim == 'walk'; t = i / n if go else 0; b = self.b; J = self.man; alone = anim == 'left'; c = lambda k, a: math.cos(2 * math.pi * (k * t - a))
        b.root.matrix_basis = F @ Matrix.Translation((-.30, 0, 0)); b.show(-1)
        if go: b.pose(legs=horse.gait('horse', t, .50, (.25, .75, 0, .5)), neck=-7 + 3 * c(2, .1), head=-4 + 2 * c(2, .3), tail=4, swish=5 * c(1, 0), z=.008 * c(2, 0), roll=1.2 * c(1, .1), ears=(16, 22))
        else: b.pose(legs={'RR': (12, -20, 12, -18)}, neck=-12 if alone else -5, head=-2, tail=0, side=4 if alone else 0, ears=(20, 30))
        p = dict(self.walk[i % 8]) if go else pe.P(foot=1, gL=(.05, .055, 0), gR=(-.05, -.055, 0), tL=10, tR=12, dz=.004, sp=2, aL=(6, 12, -14), eL=24)
        p.update(sy=p['sy'] * .6, armR=0, aR=(-26, 16, -10), eR=34); pe.apply(J, p, d, 'idle', 0, ''); q = F @ Vector((1.12, .20, 0))      # he goes ahead on the left, the rope in the hand behind him
        for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
        tools = {o for t in J['items'].values() for o in (t, *t.children_recursive)}
        for o in [q_ for r in (J['root'], J['loose'], J['pool']) for q_ in (r, *r.children_recursive)]: o.hide_render = alone or o in tools or o is J['pool'] or o.parent is J['pool']
        bpy.context.view_layer.update()
        if not alone:
            a, e = b.head.matrix_world @ b.bit[1], J['handR'].matrix_world.translation.copy(); m = (a + e) / 2 - Vector((0, 0, .10)); self.lines.append(tube([tuple(a), tuple(m), tuple(e)], .010, mat('#b98a4a', .8), None, seg=6))
            bpy.context.view_layer.update()
