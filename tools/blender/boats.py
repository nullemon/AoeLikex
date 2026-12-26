"""Boats of the rivers and the coast, with their crews. Sources and what is ours: docs/boats.md.

    python3 tools/blender/boats.py <outdir> <boat>:<dir>          one direction (0-7), every picture
    python3 tools/blender/boats.py <outdir> <boat>:<dir>:test     a few pictures only (or FR=0,8,..)
    python3 tools/blender/boats.py <outdir> sheet:<boat>          all eight directions into the game's sheet

bachari    the long war boat of the Ahoms: paddlers in pairs, a small gun in the bows, a steersman; the bow is one levelled plank (the Bengal kosa has two horns there)
rivferry   a plain river ferry: a broad flat boat, a ferryman with his pole, a mat hood, jars and bales

The prow points to +X, the water is z = 0; what lies below it is hidden. A boat that is lost fills and goes down on an even keel or by the bows;
its men jump and swim (sheet 'swimmer'). No blood, nobody drowns. `wake`: what a boat leaves behind on the water (painted, a second).
Paddlers are one or two figures put into every pose once and then set down in all places of the boat that share it.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); sys.argv[2] = 'savar:0'
import pixel_art as px, core, people as pe, gunpowder as gu
from core import *
from horse import DYE as D, Kit, CLOTH, METAL, TIMBER
from mathutils import noise as pn
PI2 = 2 * math.pi; ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t))); C = lambda h: np.array(lin(h))
WOODS = ('#6b4327', '#7a4e2d', '#5c3921', '#84583a', '#4f3120'); WET = C('#1d130c')
grain = lambda x, y, z: pn.noise(Vector((x * 1.3, y * 9, z * 9))) * .6 + pn.noise(Vector((x * 5, y * 30, z * 30))) * .4

# ---- the men
W = pe.weave; E_ = pe.edged
pe.GEAR['paddler'] = dict(skin='#a8683c', torso='bare', hip=E_(W('stripe', 11, .1, '#e9dcb6', '#9c3a22', '#e9dcb6'), (.014, '#8c2a18')), dhoti=E_('#d9cba4', (.012, '#8c2a18')), pleat=('#d9cba4', '#a08a60'), hem=.262, beard=None, tache='thin', hat='wrap', trim='#8c2a18', torque=False, shins='anklet')
pe.GEAR['paddlerb'] = {**pe.GEAR['paddler'], 'skin': '#94582f', 'hip': E_('#5d6b3a', (.014, '#d9cba4')), 'dhoti': E_('#b9a271', (.012, '#5d3a1c')), 'tache': 'droop', 'trim': '#d8b04a'}
pe.GEAR['steerer'] = {**pe.GEAR['paddler'], 'torso': 'tunic', 'coat': E_('#e8dcb8', (.012, '#8c2a18')), 'skirt': E_('#e8dcb8', (.014, '#8c2a18'), (.010, '#d8b04a')), 'sleeve': E_('#e8dcb8', (.012, '#8c2a18')), 'dhoti': E_('#c9b27a', (.012, '#5d3a1c')), 'beard': 'short'}
pe.GEAR['ferryman'] = {**pe.GEAR['paddler'], 'skin': '#8f5630', 'hip': E_('#efe6cc', (.012, '#4a6a8a')), 'dhoti': E_('#efe6cc', (.014, '#4a6a8a')), 'pleat': ('#efe6cc', '#b9ac8a'), 'hat': 'wrap', 'trim': '#efe6cc', 'grey': True, 'tache': 'droop'}
for k in ('paddler', 'paddlerb', 'steerer', 'ferryman'): pe.OWN = (*pe.OWN, k); pe.KIN[k] = 'villager'


class Crew:
    """A figure that is posed once and set down in many places."""
    def __init__(s, kind, crew=True): s.kind = kind; s.J = pe.soldier(kind, crew); s.mine = [o for o in bpy.data.objects if o.type == 'MESH' and any(q == s.J['root'] for q in up(o))]; s.old = []; s.hide()
    def hide(s): [setattr(o, 'hide_render', True) for o in (*s.mine, s.J['pool'], *s.J['pool'].children)]
    def clear(s): [bpy.data.objects.remove(o) for o in s.old]; s.old = []
    def seat(s, p, z=0., lean=0.):
        """Seated on a thwart at height z, the hips at the origin."""
        m = Matrix.Translation((0, 0, z - (pe.HIPZ - .045) * pe.SCALE)); pe.apply(s.J, p, 0, 'idle', 0, '', seat=m)
    def stand(s, p, anim='idle', i=0, item=''): pe.apply(s.J, p, 0, anim, i, item)
    def set(s, places, extra=()):
        """places: world matrices."""
        bpy.context.view_layer.update(); see = [(o.data, o.matrix_world.copy()) for o in s.mine if not o.hide_render]; pool = {o.name for o in (s.J['pool'], *s.J['pool'].children)}; see = [(o.data, o.matrix_world.copy()) for o in s.mine if not o.hide_render and o.name not in pool]
        for M in places:
            for d, w in see: o = bpy.data.objects.new('c', d); bpy.context.scene.collection.objects.link(o); o.matrix_world = M @ w; s.old.append(o)
        s.hide()


def up(o):
    while o: yield o; o = o.parent


# ---- the hull
def hull(par, L, beam, sheer, keel=-.34, n=6, seed=1, paint=(), full=2.6, flat=.0, floor=.10, tone=1., post=True, thick=.045):
    """A planked hull: strakes that overlap, a gunwale, an inner skin and a floor of split bamboo. beam and sheer: functions of u, -1 stern to 1 bow. paint: colours for the topmost strakes, from above."""
    g = random.Random(seed); K, N_ = Kit(), 60; U = [-1 + 2 * i / N_ for i in range(N_ + 1)]; X = lambda u: u * L / 2
    def side(u, e, o=0.):      # e: 0 keel to 1 rim
        a = e * math.pi / 2; b = beam(u); return b * (math.sin(a) ** (.75 - .35 * flat)) + o, keel * (1 - abs(u) ** 6) + (sheer(u) - keel * (1 - abs(u) ** 6)) * (1 - math.cos(a)) ** (1 - .25 * flat)
    for s in (1, -1):
        for k in range(n):
            col = C(g.choice(WOODS)) * tone * g.uniform(.82, 1.16); top = n - 1 - k; col = C(paint[top]) if top < len(paint) else col; cuts = sorted(g.uniform(-.9, .9) for _ in range(2)); rows, cols = [], []
            for e, o in ((k / n, .012 + .020), ((k + .5) / n, .012 + .012), ((k + 1.06) / n, .012)):
                r, c = [], []
                for u in U:
                    y, z = side(u, min(e, 1), o); r.append(Vector((X(u), s * y, z))); w = 1 + .34 * grain(u * L, s * k * 1.7 + seed, e * 2); w *= .45 if top >= len(paint) and any(abs(u - q) < .012 for q in cuts) else 1; damp = ease((.11 - z) / .16); c.append((col * w) * (1 - .72 * damp) + WET * .72 * damp)
                rows.append(r); cols.append(c)
            K.rows(rows if s > 0 else rows[::-1], cols if s > 0 else cols[::-1], closed=False)
        r0 = [[Vector((X(u), s * (max(.0, side(u, 1)[0]) + a), sheer(u) + b)) for u in U] for a, b in ((.030, -.030), (.034, .030), (-.040, .034), (-.044, -.030))]; cc = [[C('#8f6238') * tone * (1 + .4 * grain(u * L, 3 + s, seed)) for u in U]] * 4; K.rows(r0, cc, closed=False)
        inn = [[Vector((X(u), s * max(0, side(u, e)[0] - thick), side(u, e)[1] + (0 if e == 1 else .02))) for u in U] for e in (1, .8, .6, .35)]; K.rows(inn, [[C('#4a2f1c') * tone * (.9 + .3 * grain(u * L, e * 3, 1)) for u in U] for e in (1, .8, .6, .35)], closed=False)
    F = [u for u in U if abs(u) < .93]; K.rows([[Vector((X(u), t * max(0, beam(u) * .93 - thick), floor)) for u in F] for t in np.linspace(-1, 1, 25)], [[C('#a98a54') * tone * (.62 if i % 3 == 0 else 1) * (1 + .3 * grain(u * L, i, 2)) for u in F] for i in range(25)], closed=False)
    o = K.make(TIMBER, par); W_ = Kit()
    for u in np.arange(-.86, .9, .72 / L * 2): b = beam(u); y0 = b - thick - .01; W_.tube([(X(u), -y0, sheer(u) - .03), (X(u), -y0 * .86, floor + .05), (X(u), y0 * .86, floor + .05), (X(u), y0, sheer(u) - .03)], .020, C('#5a3a22') * tone, 5)
    for q, wide in ((1, .055), (-1, .050)) if post else ():      # stem and stern post close the ends
        W_.tube([(q * (L / 2 + .012 - .06 * (1 - e)), 0, keel * .1 + (sheer(q) + .05 - keel * .1) * e) for e in np.linspace(0, 1, 7)], [wide + max(0, beam(q) - .055)] * 7, C('#7a5030') * tone, 10)
    W_.make(TIMBER, par); return o


def plank(par, a, b, w, t, col, seed=0):
    a, b = Vector(a), Vector(b); d = b - a; q = d.normalized(); s = Vector((0, 0, 1)).cross(q).normalized(); n = q.cross(s); K = Kit(); m = 12; c = [C(col) * (1 + .45 * grain(i * .4, seed, 1)) for i in range(m + 1)]
    ring = [s * w / 2 + n * t / 2, -s * w / 2 + n * t / 2, -s * w / 2 - n * t / 2, s * w / 2 - n * t / 2]; K.rows([[a + d * (i / m) + r for r in ring] for i in range(m + 1)], [[x] * 4 for x in c]); K.f += [(0, 1, 2, 3), tuple(4 * m + i for i in (3, 2, 1, 0))]; return K.make(TIMBER, par)


def cannon_barrel(par, L, r, col=None):
    b, o, d = D['bronze'] * 1.05, D['gold'], D['dark'] * .1; K = Kit()
    K.lathe((0, 0, 0), (1, 0, 0), [(x * L, w * r, c) for x, w, c in ((-.42, .01, o), (-.41, .45, o), (-.37, .55, o), (-.35, .35, o), (-.32, 1., b), (-.30, 1.3, o), (-.26, 1.3, o), (-.25, 1.1, b), (0, 1., b), (.01, 1.2, o), (.05, 1.2, o), (.06, .95, b), (.50, .80, b), (.52, 1.05, o), (.57, 1.2, o), (.58, .6, d), (.52, .55, d), (.52, .01, d))], 18); return K.make(METAL, par)


def paddle(par, L=1.30):
    K = Kit(); w = C('#a9713c'); K.tube([(0, 0, 0), (L * .72, 0, 0)], .019, lambda u: w * (.8 + .4 * (int(u * 9) % 2 == 0)), 7); K.tube([(-.01, -.055, 0), (-.01, .055, 0)], .020, w * .8, 6)
    rows = [[Vector((x, s * b, t)) for s, t in ((1, 0), (0, .014), (-1, 0), (0, -.014))] for x, b in ((L * .68, .018), (L * .76, .070), (L * .88, .084), (L * .97, .062), (L, .004))]; K.rows(rows, [[C(c)] * 4 for c in ('#a9713c', '#8c2a18', '#8c2a18', '#d8b04a', '#d8b04a')]); g = joint(par); K.make(TIMBER, g); return g


def pennant(par, at, L, h, col=TEAM):
    """A long cloth on a staff; .wave(t, d) lets it stream."""
    g = joint(par, at); st = {}
    def wave(t, wind):      # wind: direction in the frame of the parent
        if 'o' in st: bpy.data.objects.remove(st['o'])
        K = Kit(); n = 22; w = Vector(wind).normalized(); s = Vector((-w.y, w.x, 0)); rows, cols = [], []
        for j in range(7):
            v = j / 6 * 2 - 1; r, c = [], []
            for i in range(n + 1):
                u = i / n; hh = h * (1 - .45 * u); r.append(w * (L * u * .96) + s * (.075 * L * u ** .7 * math.sin(PI2 * (1.1 * u - t))) + Vector((0, 0, v * hh / 2 - .16 * L * u * u + .03 * math.sin(PI2 * (u * 2 - t + .3)))))
                fork = u > 1 - .24 * (1 - abs(v)); c.append(D['cream'] if abs(v) > .92 or fork and u > .97 else D['team'])
            rows.append(r); cols.append(c)
        K.rows(rows, cols, closed=False); st['o'] = K.make(CLOTH, g)
    g['w'] = 0; return wave


def touch(ground):
    """In place of pixel_art.touch: dark only along the water line; what is under water darkens nothing."""
    sc = bpy.context.scene; m = np.array(sc.camera.matrix_world.inverted()); k = max(px.SW, px.SH) / sc.camera.data.ortho_scale; on = np.zeros((px.SH, px.SW), np.uint8)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o == ground or o.get('earth') or not len(o.data.vertices): continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); w = np.array(o.matrix_world); p = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; p = p[np.abs(p[:, 2]) < .022].copy(); p[:, 2] = 0; u = p @ m[:3, :3].T + m[:3, 3]
        on[np.clip((px.SH / 2 - u[:, 1] * k).astype(int), 0, px.SH - 1), np.clip((u[:, 0] * k + px.SW / 2).astype(int), 0, px.SW - 1)] = 255
    a = np.array(Image.fromarray(on).filter(ImageFilter.GaussianBlur((1.6, .8))), np.float32) / 255; return np.clip(a, 0, .5), np.zeros((px.SH, px.SW), np.float32)


px.touch = touch


def blobs(par, spots, col='#e8f0ea'):
    """Drops and foam: (place, size, flatness)."""
    g = random.Random(len(spots)); out = []
    for p, r, f in spots: o = ball(1, mat(g.choice((col, '#c6d8d2', '#a9c3c0')), .6), par, p, (r * g.uniform(1.2, 2.2), r * .7, r * f * .6), (0, 0, g.uniform(-22, 22)), seg=7); o['earth'] = 1; o.visible_shadow = False; out.append(o)
    return out


class Boat:
    """Common to all: rocks on the water, trims, fills, sinks."""
    def __init__(s, kind):
        core.INK = .62; s.kind = kind; s.root = joint(); s.hullj = joint(s.root); s.loose = []; s.t = 0; s.build()
        m = bpy.data.materials.new('hole'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); m.node_tree.links.new(N.new('ShaderNodeHoldout').outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
        h = mesh([(-9, -9, -.004), (9, -9, -.004), (9, 9, -.004), (-9, 9, -.004)], [(0, 1, 2, 3)], m); h.visible_shadow = h.visible_diffuse = False; h['earth'] = 1
    def tidy(s): [bpy.data.objects.remove(o) for o in s.loose]; s.loose = []; [c.clear() for c in s.crews]
    def rock(s, d, t, roll=1.2, pitch=.6, z=0., tip=0., heel=0.):
        s.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); s.hullj.matrix_basis = Matrix.Translation((0, 0, z + .012 * math.sin(PI2 * t + 1))) @ Matrix.Rotation(R(roll * math.sin(PI2 * t) + heel), 4, 'X') @ Matrix.Rotation(R(pitch * math.sin(PI2 * t + 1.7) + tip), 4, 'Y'); bpy.context.view_layer.update(); return s.hullj.matrix_world
    def rim(s, u): return s.beam(u), s.sheer(u)
    def foam(s, t, go=1., k=1.):
        """Along the water line: a curl at the bow and broken white along the side."""
        g = random.Random(int(t * 8) + 3); L = s.L / 2; P = []
        for q in (1, -1):
            for i in range(int(30 * k)):
                u = 1 - 1.9 * (i / (30 * k)) ** 1.1; near = max(0, u); 
                if g.random() > .35 + .6 * near * go: continue
                w = min(s.wl(u), s.beam(u)) + .03 + (.10 * go * (1 - u) if u > .4 else .02) * g.uniform(.4, 1.3); P.append(((u * L + g.uniform(-.05, .05), q * w, .004), g.uniform(.020, .045) * (1 + .7 * near * go), .35))
        s.loose += blobs(s.root, P)
    def wl(s, u): return s.beam(u) * .80


class Bachari(Boat):
    L = 6.3
    ROWS = [1.62, 1.00, .38, -.24, -.86, -1.48]; SEAT = .30
    def beam(s, u): return .46 * max(0., 1 - abs(u) ** 2.7) ** .72 + (.055 if u > 0 else .045) * (1 if abs(u) < .999 else .8)
    def sheer(s, u): return .36 + (.40 * max(0, u) ** 3.4 if u > 0 else .62 * max(0, -u) ** 3.1)
    def build(s):
        J = s.hullj; hull(J, s.L, s.beam, s.sheer, n=6, seed=3, paint=(TEAM, '#d8a83c'), tone=.95)
        s.crews = [Crew('paddler'), Crew('paddlerb'), Crew('steerer'), Crew('matchlockman', False)]; X = s.L / 2; g = random.Random(5)
        plank(J, (X - .62, 0, s.sheer(.8) + .02), (X + .42, 0, s.sheer(1) + .10), .30, .07, '#8c2f1c', 1)      # the one levelled plank of the bow
        plank(J, (X + .20, 0, s.sheer(1) + .125), (X + .43, 0, s.sheer(1) + .150), .33, .05, '#d8a83c', 2); [ball(.045, mat('#e0ab3e', .4, .4), J, (X - .1 + .0 * q, q * .155, s.sheer(1) + .07), (1, .5, 1), seg=10) for q in (1, -1)]
        for i, (a, w) in enumerate(((0, .16), (.13, .12), (.24, .09))): plank(J, (-X + .10 - a * .5, 0, s.sheer(-1) - .30 + a * 1.2), (-X - .22 - a * .2, 0, s.sheer(-1) + .10 + a * 1.4), w, .05, ('#8c2f1c', '#d8a83c', '#8c2f1c')[i], 3 + i)      # the high stern
        for x in s.ROWS: plank(J, (x, -s.beam(2 * x / s.L) + .02, s.SEAT - .03), (x, s.beam(2 * x / s.L) - .02, s.SEAT - .03), .17, .045, '#8a5c34', int(x * 9))      # thwarts
        K = Kit(); [K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .03), .33)) for t in np.linspace(-1, 1, 9)] for x in np.linspace(a, b, m)], [[C('#a88a58') * (.66 if j % 2 else 1.05) * g.uniform(.9, 1.1)] * 9 for j in range(m)], closed=False) for a, b, m in ((2.02, 2.86, 20), (-2.95, -1.92, 24))]; K.make(TIMBER, J)      # bamboo decks fore and aft
        s.gun = joint(J, (2.42, 0, .72)); cannon_barrel(s.gun, .98, .066); iron = mat('#4d5459', .5, .5); rod((2.42, 0, .30), (2.42, 0, .64), .035, iron, J); [tube([(2.42, 0, .62), (2.42, q * .10, .66), (2.42, q * .11, .76)], .022, iron, J) for q in (1, -1)]
        s.flash = gu.flash(s.gun, (.56, 0, 0), .95, .30, 5)
        # round shields of cane along the side, a jar, powder pots
        for i, x in enumerate((1.31, .69, .07, -.55, -1.17)):
            for q in (1, -1): b = s.beam(2 * x / s.L); K = Kit(); o = Vector((0, q, .22)); K.lathe((x, q * (b + .055), .31), o, [(0, .185, C('#5a3a1e')), (.012, .185, C('#c79a52')), (.022, .150, C('#a87a3c')), (.030, .145, C('#7a2a1a') if i % 2 else D['team']), (.045, .080, C('#7a2a1a') if i % 2 else D['team']), (.046, .075, D['gold']), (.075, .030, D['gold']), (.080, .001, D['gold'])], 18); K.make(CLOTH, J)
        for x, y, q in ((-2.02, .20, .10), (-2.02, -.18, .085), (2.02, .24, .075)): ball(q, mat('#8a452a', .8, noise=.2, scale=20), J, (x, y, .34 + q), seg=12); rod((x, y, .34 + 1.8 * q), (x, y, .34 + 2.25 * q), q * .5, mat('#6b3520', .8), J)
        rod((-2.78, -.16, .3), (-2.86, -.16, 2.25), .024, mat('#7a5230', .8), J, r2=.016); ball(.045, mat('#e0ab3e', .35, .5), J, (-2.86, -.16, 2.27), seg=10); s.flag = pennant(J, (-2.855, -.16, 2.05), 1.15, .36)
        s.pads = [[paddle(J) for _ in s.ROWS] for _ in (1, -1)]; s.steer = paddle(J, 2.3); s.stick = joint(J); rod((0, 0, 0), (.62, 0, 0), .016, mat('#7c4420', .7), s.stick); ball(.024, gu.glow('#ff8a1e', 2.0), s.stick, (.63, 0, 0), seg=8)

    def stroke(s, t, q, amp=1.):
        """Paddle at the share t of a stroke, on side q: the grip, the blade's end (both from the hips), how far he bends, how deep the blade is."""
        t %= 1; D_ = .52
        if t < D_: k = t / D_; x = .74 - 1.02 * k; z = -.40 - .10 * math.sin(math.pi * k); lean = 30 - 26 * k
        else: k = (t - D_) / (1 - D_); x = -.28 + 1.02 * ease(k); z = -.40 + .42 * math.sin(math.pi * k) ** .8; lean = 4 + 26 * ease(k)
        b = .60 + .10 * (t >= D_) * math.sin(math.pi * (t - D_) / (1 - D_)); x = .22 + (x - .22) * amp; return Vector((.30 + .34 * (x - .2), q * .10, .80 - .10 * (lean / 30))), Vector((x, q * b, z)), 6 + (lean - 6) * amp, t < D_

    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; row = None; amp = 1.; gun = shot = 0; z = tip = heel = 0.; go = 0; alive = 1.
        if anim == 'idle': amp = 0
        if anim == 'walk': row = t; go = 1
        if anim == 'attack': amp = 0; gun = i; shot = i == 2
        if anim == 'die': k = i / (n - 1); z = -.62 * ease(k * 1.05); tip = (3 * ease(k * 2) + 10 * k * k); heel = 11 * ease(k * 1.4); amp = 0; alive = 1 - k
        M = s.rock(d, t if anim in ('idle', 'walk') else 0, 1.6 if anim == 'idle' else .9, .5 if anim == 'idle' else .8, z + (.03 if shot else 0), tip, heel); s.steps(anim, i, n, t, row, amp, M)
        wind = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.flag(t * (1 if anim == 'idle' else 2) if anim in ('idle', 'walk') else i / 4, wind + Vector((-.5 if anim == 'walk' else 0, 0, 0))); kick = {2: -.12, 3: -.08, 4: -.03}.get(gun, 0); s.gun.location = (2.42 + kick, 0, .72); s.gun.rotation_euler = (0, R(-3), 0); [setattr(o, 'hide_render', not shot) for o in s.flash.children_recursive]
        s.foam(t if anim != 'die' else 0, go, 1. if anim != 'die' else 1.4); bpy.context.view_layer.update()

    def steps(s, anim, i, n, t, row, amp, M):
        up_ = lambda x, y, z=0.: M @ Matrix.Translation((x, y, z)); gone = lambda j: anim == 'die' and i >= 1 + (j * 5 % 7) // 4      # one after the other they are over the side
        F = M.to_3x3(); groups = {}
        for a, x in enumerate(s.ROWS):
            for b, q in enumerate((1, -1)):
                j = 2 * a + b; hide = gone(j); [setattr(o, 'hide_render', hide) for o in s.pads[b][a].children]
                if not hide: groups.setdefault((j * 3 // 2 % 2, q, (a * 2 + b) % 3), []).append((a, b, x))
        first = {}
        for (who, q, v), P in sorted(groups.items()):
            c = s.crews[who]; tt = row + (0, -.035, .03)[v] if row is not None else 0; g_, e_, lean, wet = s.stroke(tt, q, 1.) if row is not None else (Vector((.24, q * .12, .74 + .010 * math.sin(PI2 * (t + v / 3)))), Vector((.52, q * .66, .02 + .02 * v)), 9 + 1.5 * math.sin(PI2 * (t + v / 3)), False)
            p = pe.P(hL=(82, 16), hR=(82, 16), kL=74, kR=74, sp=lean, sy=-q * (14 if row is not None else 6), head=-lean * .5 + (0 if anim != 'attack' else 4), hy=(0, 9, -7)[v]); c.seat(p, 0); ax = (e_ - g_).normalized(); low = g_ + ax * .52; A, B = ('L', 'R') if q < 0 else ('R', 'L')
            pe.reach(c.J, A, g_, Vector((-.5, q * -.6, .1))); pe.reach(c.J, B, low, Vector((-.6, q, -.3))); spots = [M @ Matrix.Translation((x, q * (s.beam(2 * x / s.L) - .235), s.SEAT)) for a, b, x in P]; c.set(spots)
            for (a, b, x), S_ in zip(P, spots):
                Q = ax.to_track_quat('X', 'Z').to_matrix().to_4x4(); s.pads[b][a].matrix_basis = Matrix.Translation(Vector((x, q * (s.beam(2 * x / s.L) - .235), s.SEAT)) + g_) @ Q
                if wet and row is not None and a % 1 == 0:
                    w = s.root.matrix_world.inverted() @ (M @ (Vector((x, q * (s.beam(2 * x / s.L) - .235), s.SEAT)) + e_)); r = random.Random(a * 7 + i); s.loose += blobs(s.root, [((w.x + r.uniform(-.10, .06), w.y + r.uniform(-.06, .06), .01), r.uniform(.022, .045), .4) for _ in range(5)])
        s.men(anim, i, n, t, M, F)

    def men(s, anim, i, n, t, M, F):
        lost = anim == 'die'; st, mt = s.crews[2], s.crews[3]; sway = math.sin(PI2 * t)
        # the steersman, both hands on the long paddle over the quarter
        for o in s.steer.children: o.hide_render = lost and i > 1
        if not (lost and i > 1):
            p = pe.P(foot=1, gL=(.10, .10, 0), gR=(-.10, -.09, 0), tL=10, tR=24, sp=6 + 2 * sway, hy=4, y=0); st.stand(p); gr = Vector((.26, -.05, .98 + .02 * sway)); en = Vector((-.95, -.62 - .10 * sway, -.62)); ax = (en - gr).normalized(); pe.reach(st.J, 'L', gr, Vector((-.4, .8, -.3))); pe.reach(st.J, 'R', gr + ax * .50, Vector((-.7, -.6, -.2)))
            at = Vector((-2.36, .06, .335)); st.set([M @ Matrix.Translation(at)]); s.steer.matrix_basis = Matrix.Translation(at + gr) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
        # the gunner behind his piece: a matchlock man who shoots, too
        for o in s.stick.children: o.hide_render = True
        if not (lost and i > 1):
            fr = px.SETS['matchlockman']; a, c, it, keys = next(q for q in fr if q[0] == ('attack' if anim == 'attack' else 'idle')); k = min(c - 1, i * c // n) if anim == 'attack' else (i % c); mt.stand(pe.frame_pose('matchlockman', a, k, c, keys), a, k, it); mt.set([M @ Matrix.Translation((1.98 if False else 1.98, .02, .335)) @ Matrix.Rotation(R(0), 4, 'Z')])


class Ferry(Boat):
    L = 4.6
    def beam(s, u): return .62 * max(0., 1 - abs(u) ** 3.6) ** .6 + .16
    def sheer(s, u): return .30 + .30 * abs(u) ** 3
    def build(s):
        J = s.hullj; hull(J, s.L, s.beam, s.sheer, n=5, seed=11, flat=.6, tone=1.12, post=False); s.crews = [Crew('ferryman')]; X = s.L / 2; g = random.Random(4)
        for q in (1, -1): plank(J, (q * (X - .42), 0, s.sheer(.85) + .02), (q * (X + .06), 0, s.sheer(1) + .04), .36, .06, '#7a5030', q)
        [box(.07, 2 * s.beam(1) + .10, .62, (q * X, 0, s.sheer(1) - .27), mat('#6b4730', .8, noise=.35, scale=14), J, (0, q * 6, 0), .012) for q in (1, -1)]
        for x in (-1.25, .95, 1.45): plank(J, (x, -s.beam(2 * x / s.L) + .03, .30), (x, s.beam(2 * x / s.L) - .03, .30), .16, .05, '#8a5c34', int(x * 9))
        N_, M_ = 64, 72; a0, a1 = -.95, .45; K = Kit(); f = lambda i, k, e=0.: Vector((a0 + (a1 - a0) * i / N_, (.70 + e) * math.cos(math.pi * k / M_), .34 + (.92 + e + .015 * math.sin(i * .45)) * math.sin(math.pi * k / M_) ** .8)); K.rows([[f(i, k) for k in range(M_ + 1)] for i in range(N_ + 1)], [[C('#80693f') * (.52 if (i // 2 + k // 2) % 2 else 1.) * g.uniform(.75, 1.2) for k in range(M_ + 1)] for i in range(N_ + 1)], closed=False); [K.tube([f(i, k, .012) for k in range(M_ + 1)], .018, C('#7a5a30'), 6) for i in range(0, N_ + 1, 16)]; [K.tube([f(i, k, .02) for i in range(N_ + 1)], .013, C('#7a5a30'), 5) for k in (16, 36, 56)]; K.make(CLOTH, J)      # the mat hood
        for x, y, q in ((.78, .30, .15), (.76, -.08, .12), (-1.45, -.25, .13)): loft([(0, q * .5, q * .5), (q * .7, q, q), (q * 1.4, q * .8, q * .8), (q * 1.7, q * .42, q * .42), (q * 1.9, q * .58, q * .58)], mat('#8a452a', .8, noise=.25, scale=18), J, loc=(x, y, .10), seg=14)
        for x, y, a in ((1.18, .18, 10), (1.20, -.24, -14)): box(.36, .26, .24, (x, y, .24), mat('#9a8050', .95, noise=.3, scale=30), J, (0, 0, a), .02); [tube([(x + e, y - .14, .13), (x + e, y - .145, .37), (x + e, y + .145, .37), (x + e, y + .14, .13)], .010, mat('#5d4a28', .9), J) for e in (-.09, .09)]
        s.cloth = pennant(J, (-.95, 0, 1.36), .01, .01); s.pole = joint(J); K = Kit(); K.tube([(0, 0, 0), (3.6, 0, 0)], .024, lambda u: C('#b98d4c') * (.6 if (u * 9) % 1 < .08 else 1), 7); K.make(TIMBER, s.pole)
    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; go = anim == 'walk'; M = s.rock(d, t, 1.0, .5); k = (.5 - .5 * math.cos(PI2 * t)) if go else .12 + .02 * math.sin(PI2 * t); at = Vector((-1.62 - 0 * k, .08, .13)); c = s.crews[0]
        c.stand(pe.P(foot=1, gL=(.16, .10, 0), gR=(-.12, -.10, 0), tL=8, tR=26, sp=4 + 16 * k, sy=-14 * k, head=-6 * k, y=0)); hi = Vector((.26 + .06 * k, -.10, 1.24 - .20 * k)); foot = Vector((-.10 - .75 * k, -.78, -1.10)); ax = (foot - hi).normalized(); pe.reach(c.J, 'L', hi, Vector((-.3, .8, -.3))); pe.reach(c.J, 'R', hi + ax * .36, Vector((-.6, -.7, -.2))); c.set([M @ Matrix.Translation(at)]); s.pole.matrix_basis = Matrix.Translation(at + hi - ax * 1.0) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
        s.foam(t, .5 if go else 0, .8); bpy.context.view_layer.update()


class Swimmer(Boat):
    """One who has jumped and swims to the bank: head, shoulders and arms over the water."""
    L = 1.
    def beam(s, u): return .24
    def build(s): s.crews = [Crew('paddler')]
    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; M = s.rock(d, t, 4, 2, .03 * math.sin(PI2 * 2 * t)); c = s.crews[0]; J = c.J; J_ = Matrix.Translation((-.62, 0, -.41)) @ Matrix.Rotation(R(52), 4, 'Y') @ Matrix.Translation((0, 0, -.34)); pe.apply(J, pe.P(hL=(8 + 12 * math.sin(PI2 * t), 6), hR=(8 - 12 * math.sin(PI2 * t), 6), kL=20, kR=20, sp=0, head=-52, hy=0), 0, 'idle', 0, '', seat=J_)
        for sd, q, f in (('L', 1, 0), ('R', -1, .5)): k = (t + f) % 1; a = PI2 * k; pe.reach(J, sd, Vector((.10 + .44 * math.cos(a), q * (.22 + .10 * max(0, -math.sin(a))), .02 + .30 * max(0, math.sin(a)) - .10 * max(0, -math.sin(a)))), Vector((-.2, q, .5)))
        c.set([M]); g = random.Random(i); s.loose += blobs(s.root, [((.02 + .30 * math.cos(a) - .16 * (a > 3.1), .26 * math.sin(a), .006), g.uniform(.022, .040), .3) for a in np.arange(.4, 6.2, .5) if g.random() < .75] + [((-.45 - .12 * k, g.uniform(-.10, .10), .006), g.uniform(.03, .055), .4) for k in range(5)]); bpy.context.view_layer.update()


def wake(out):
    """What a boat leaves behind on the water, for eight directions and six pictures: two long arms from the bow and the churned strip astern. Painted, not rendered: seen straight on the water."""
    rs = np.random.default_rng(5); N = 6; per = 3.2      # after so many tiles of water the pattern comes again
    def noise(nx, ny):
        a = rs.random((ny, nx))
        def f(x, y):
            x = (x % 1) * nx; y = (y % 1) * ny; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda b, c: a[b % ny, c % nx]
            return (q(j, i) * (1 - u) + q(j, i + 1) * u) * (1 - v) + (q(j + 1, i) * (1 - u) + q(j + 1, i + 1) * u) * v
        return f
    A, B, F = noise(20, 40), noise(48, 90), []; W, H = 1000, 520; yy, xx = np.mgrid[0:H, 0:W]; r = (xx - W / 2 + .5) / PPU / .70711; up_ = (H / 2 - yy - .5) / PPU / .35355; X, Y = (r - up_) / 2, (r + up_) / 2; half = 6.3 * .75 / 2
    for d in range(8):
        c, s = math.cos(R(45 * d)), math.sin(R(45 * d)); x, y = X * c - Y * s, X * s + Y * c      # into the frame of the boat, prow to +x
        for i in range(N):
            ast = half - x; m = x + per * i / N; n1, n2 = A(m / per, (y + 4) / 8), B(m / per, (y + 4) / 8); n = .55 * n1 + .45 * n2
            arm = .22 + .20 * np.clip(ast, 0, 9) ** .90; wide = .045 + .050 * np.clip(ast, 0, 9); arms = np.exp(-((np.abs(y) - arm) / wide) ** 2) * np.clip(ast * 2, 0, 1) * np.clip(1.15 - ast / 6.6, 0, 1); behind = -half - x + .25; churn = np.exp(-(y / (.24 + .07 * np.clip(behind, 0, 9))) ** 2) * np.clip(behind * 3, 0, 1) * np.clip(1 - behind / 2.9, 0, 1) ** .8
            v = np.maximum(arms * (.74 - .05 * np.clip(ast, 0, 6)), churn * .86) * (.35 + 1.15 * n); im = np.zeros((H, W, 4), np.uint8); im[v > .40] = (150, 184, 184, 96); im[v > .54] = (188, 212, 208, 150); im[v > .70] = (226, 238, 232, 205); im[(v > .22) & (v <= .30) & (arms > churn)] = (16, 40, 44, 60); F.append(Image.fromarray(im))
    cut, x, y, row, pos = [], 0, 0, 0, []
    for im in F:
        b = im.getchannel('A').getbbox(); q = im.crop(b)
        if x + q.width > 2048: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, q.width, q.height, W // 2 - b[0], H // 2 - b[1]]); cut.append(q); x += q.width + 1; row = max(row, q.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); [a.paste(q, p[:2]) for q, p in zip(cut, pos)]; save_png(a, os.path.join(out, 'boatwake.png')); json.dump({'group': 'fx', 'entry': {'file': 'boatwake.png', 'pixel': DENS, 'dirs': 8, 'per': N, 'frames': pos}}, open(os.path.join(out, 'boatwake.json'), 'w')); print('boatwake', a.size)


BOATS = dict(bachari=Bachari, rivferry=Ferry, swimmer=Swimmer)
px.SETS['bachari'] = [('idle', 4, '', None), ('walk', 8, '', None), ('attack', 8, '', None), ('die', 8, '', None)]; px.SETS['swimmer'] = [('walk', 8, '', None)]; px.SETS['rivferry'] = [('idle', 4, '', None), ('walk', 8, '', None)]
TEST = dict(bachari='0,6,14,23', rivferry='0,6', swimmer='0,2,4,6'); FRAME = dict(bachari=(420, 330, 210, 215), rivferry=(330, 290, 165, 185), swimmer=(120, 100, 60, 60))
if __name__ == '__main__' and JOB[0] == 'wake': wake(OUT)
elif __name__ == '__main__':
    kind = JOB[1] if JOB[0] == 'sheet' else JOB[0]; px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = BOATS[kind]; px.SIZE = .75; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAME[kind])
    if JOB[0] == 'sheet': px.assemble(kind)
    else:
        if len(JOB) > 2: os.environ.setdefault('FR', TEST[kind])
        px.render_dir(kind, int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
