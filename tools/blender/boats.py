"""Boats of the rivers and the coast, with their crews. Sources and what is ours: docs/boats.md.

    python3 tools/blender/boats.py <outdir> <boat>:<dir>          one direction (0-7), every picture
    python3 tools/blender/boats.py <outdir> <boat>:<dir>:test     a few pictures only (or FR=0,8,..)
    python3 tools/blender/boats.py <outdir> sheet:<boat>          all eight directions into the game's sheet

kosa, galbat, ghurab, rivghurab (Mughal, on the rivers), englishship: see their classes
bachari    the long war boat of the Ahoms: paddlers in pairs, a small gun in the bows, a steersman; the bow is one levelled plank (the Bengal kosa has two horns there)
rivferry   a plain river ferry: a broad flat boat, a ferryman with his pole, a mat hood, jars and bales

The prow points to +X, the water is z = 0; what lies below it is hidden. A boat that is lost fills and goes down on an even keel or by the bows;
its men jump and swim (sheet 'swimmer'). No blood, nobody drowns. `boatwake`: what a boat leaves behind on the water (class Wake).
Paddlers are one or two figures put into every pose once and then set down in all places of the boat that share it.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':')
if __name__ == '__main__': sys.argv[2] = 'savar:0'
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
sailor = lambda skin, cloth_, sash, hat: {**pe.GEAR['paddler'], 'skin': skin, 'torso': 'tunic', 'coat': E_(cloth_, (.012, sash)), 'skirt': E_(cloth_, (.012, sash)), 'sleeve': E_(cloth_, (.010, sash)), 'dhoti': E_('#b7a884', (.012, '#5d3a1c')), 'pleat': ('#b7a884', '#8f8060'), 'trim': hat}
pe.GEAR['sailor'] = sailor('#8f5630', '#c9bc98', '#6a2015', '#a5502a'); pe.GEAR['sailorb'] = {**pe.GEAR['paddler'], 'skin': '#80492a', 'hip': E_('#8a7a56', (.014, '#5d3a1c')), 'dhoti': E_('#8a7a56', (.012, '#5d3a1c')), 'trim': '#b9ac8a'}
pe.GEAR['sailorm'] = sailor('#a8683c', '#4a5f62', '#c9bc98', '#c9bc98'); pe.GEAR['sailormb'] = sailor('#94582f', '#a89a78', '#33424a', '#4a5f62'); pe.GEAR['steererm'] = {**sailor('#a8683c', '#d5cbb0', '#33424a', '#6d2a1e'), 'beard': 'full'}
pe.GEAR['dutch'] = {**sailor('#c9966c', '#6a5a3c', '#c9bc98', '#2a2420'), 'dhoti': E_('#5c5444', (.012, '#33291f')), 'tache': 'thin'}; pe.GEAR['dutchb'] = {**sailor('#c58f64', '#3f4f58', '#b7a884', '#5c3a22'), 'dhoti': E_('#8d8468', (.012, '#5c4a30')), 'beard': 'full'}
pe.GEAR['english'] = {**sailor('#c9966c', '#5c6468', '#c9bc98', '#33291f'), 'dhoti': E_('#a89a78', (.012, '#5c4a30')), 'tache': 'none'}; pe.GEAR['englishb'] = {**sailor('#c58f64', '#7a4a34', '#c9bc98', '#33291f'), 'dhoti': E_('#8d8468', (.012, '#5c4a30')), 'beard': 'short'}
for k in ('paddler', 'paddlerb', 'steerer', 'ferryman', 'sailor', 'sailorb', 'sailorm', 'sailormb', 'steererm', 'english', 'englishb', 'dutch', 'dutchb'): pe.OWN = (*pe.OWN, k); pe.KIN[k] = 'villager'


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
                    y, z = side(u, min(e, 1), o); r.append(Vector((X(u), s * y, z))); w = 1 + .34 * grain(u * L, s * k * 1.7 + seed, e * 2); w *= .45 if top >= len(paint) and any(abs(u - q) < .012 for q in cuts) else 1; damp = ease((.15 - z) / .20); q = col * w
                    if top < len(paint):      # old lacquer: rubbed off in patches along the grain, most at the rail and the ends, darkened by smoke and hands
                        a = pn.noise(Vector((u * L * 1.1, s * 5 + k, 3. + seed))) + .7 * pn.noise(Vector((u * L * 5, s * 5 + e * 14, 9. + seed))) + .5 * pn.noise(Vector((u * L * 17, e * 40, s * 3.))); bare = ease((a + .06 + (.34 if top == 0 and e * n > k + .8 else 0) + .30 * max(0, abs(u) - .8) * 5 - .12) / .28); q = col * (1 + .35 * a) * (1 - bare) + C(WOODS[k % 5]) * tone * .85 * w * bare
                    q = q * (1 - .78 * damp) + WET * .78 * damp; weed = ease((.10 - z) / .07) * ease((pn.noise(Vector((u * L * 2.3, s * 9., 1.))) + .5 * pn.noise(Vector((u * L * 9, s * 9., z * 20))) + .12) / .3); c.append(q * (1 - .62 * weed) + C('#3f4a22') * .62 * weed)
                rows.append(r); cols.append(c)
            K.rows(rows if s > 0 else rows[::-1], cols if s > 0 else cols[::-1], closed=False)
        r0 = [[Vector((X(u), s * (max(.0, side(u, 1)[0]) + a), sheer(u) + b)) for u in U] for a, b in ((.030, -.030), (.034, .030), (-.040, .034), (-.044, -.030))]; cc = [[C('#7d5a3a') * tone * (1 + .5 * grain(u * L, 3 + s, seed)) * (1 + .25 * pn.noise(Vector((u * L * 3, s, 4.)))) for u in U]] * 4; K.rows(r0, cc, closed=False)
        inn = [[Vector((X(u), s * max(0, side(u, e)[0] - thick), side(u, e)[1] + (0 if e == 1 else .02))) for u in U] for e in (1, .8, .6, .35)]; K.rows(inn, [[C('#4a2f1c') * tone * (.9 + .3 * grain(u * L, e * 3, 1)) for u in U] for e in (1, .8, .6, .35)], closed=False)
    F = [u for u in U if abs(u) < .93]; K.rows([[Vector((X(u), t * max(0, beam(u) * .93 - thick), floor)) for u in F] for t in np.linspace(-1, 1, 25)], [[C('#a98a54') * tone * (.62 if i % 3 == 0 else 1) * (1 + .3 * grain(u * L, i, 2)) for u in F] for i in range(25)], closed=False)
    o = K.make(TIMBER, par); W_ = Kit()
    for u in np.arange(-.86, .9, .72 / L * 2): b = beam(u); y0 = b - thick - .01; W_.tube([(X(u), -y0, sheer(u) - .03), (X(u), -y0 * .86, floor + .05), (X(u), y0 * .86, floor + .05), (X(u), y0, sheer(u) - .03)], .020, C('#5a3a22') * tone, 5)
    for q, wide in ((1, .055), (-1, .050)) if post else ():      # stem and stern post close the ends
        W_.tube([(q * (L / 2 + .012 - .06 * (1 - e)), 0, keel * .1 + (sheer(q) + .05 - keel * .1) * e) for e in np.linspace(0, 1, 7)], [wide + (max(0, beam(q) - .055) if beam(q) < .16 else 0)] * 7, C('#7a5030') * tone, 10)
    hull.inner = W_.make(TIMBER, par); return o


def transom(par, x, beam, sheer, keel=-.34, col='#6b4327', tone=1., flat=0., low=0.):
    """The flat end of a hull at x: boards laid across."""
    K = Kit(); n = 9; g = random.Random(int(x * 10) + 77)
    for k in range(n):
        rows = []
        for e in (k / n + .004, (k + 1) / n - .004): a = e * math.pi / 2; rows.append([Vector((x, t * beam * math.sin(a) ** (.75 - .35 * flat), low + (sheer - low) * (1 - math.cos(a)) ** (1 - .25 * flat))) for t in np.linspace(-1, 1, 9)])
        c = C(col) * tone * g.uniform(.8, 1.15); K.rows(rows, [[c * (1 + .4 * grain(t * 2, k, 3)) for t in range(9)]] * 2, closed=False)
    return K.make(TIMBER, par)


def ropes(par, L, r=.011, col='#6b5a3c'):
    K = Kit(); [K.tube([a, b], r, C(col), 4) for a, b in L]; return K.make(CLOTH, par)


def cloth(par, f, nu, nv, tone='#cdbf9f', seams=6, edge='#8d7c5a', band=None, seed=0):
    """A sail of old cotton: f(u, v) gives the place; widths sewn together, patched, stained by rain."""
    K = Kit(); g = random.Random(seed); T_ = [g.uniform(.82, 1.05) for _ in range(seams + 1)]; rows, cols = [], []
    for j in range(nv + 1):
        v = j / nv; r, c = [], []
        for i in range(nu + 1):
            u = i / nu; r.append(Vector(f(u, v))); q = u * seams; k = T_[min(seams, int(q))] * (1 + .22 * pn.noise(Vector((u * 5, v * 6, seed))) + .10 * pn.noise(Vector((u * 21, v * 19, seed)))); k *= .72 if min(q % 1, 1 - q % 1) < .055 and 0 < i < nu else 1
            c.append(C(edge) if min(u, 1 - u, v, 1 - v) < .012 else C(band) * k if band and .10 < v < .17 else C(tone) * k)
        rows.append(r); cols.append(c)
    K.rows(rows, cols, closed=False); return K.make(CLOTH, par)


def plank(par, a, b, w, t, col, seed=0):
    a, b = Vector(a), Vector(b); d = b - a; q = d.normalized(); s = Vector((0, 0, 1)).cross(q).normalized(); n = q.cross(s); K = Kit(); m = 12; c = [C(col) * (1 + .45 * grain(i * .4, seed, 1)) for i in range(m + 1)]
    ring = [s * w / 2 + n * t / 2, -s * w / 2 + n * t / 2, -s * w / 2 - n * t / 2, s * w / 2 - n * t / 2]; K.rows([[a + d * (i / m) + r for r in ring] for i in range(m + 1)], [[x] * 4 for x in c]); K.f += [(0, 1, 2, 3), tuple(4 * m + i for i in (3, 2, 1, 0))]; return K.make(TIMBER, par)


def cannon_barrel(par, L, r, col=None):
    b, o, d = C('#7c5e30'), C('#957239'), D['dark'] * .1; K = Kit()
    K.lathe((0, 0, 0), (1, 0, 0), [(x * L, w * r, c) for x, w, c in ((-.42, .01, o), (-.41, .45, o), (-.37, .55, o), (-.35, .35, o), (-.32, 1., b), (-.30, 1.3, o), (-.26, 1.3, o), (-.25, 1.1, b), (0, 1., b), (.01, 1.2, o), (.05, 1.2, o), (.06, .95, b), (.50, .80, b), (.52, 1.05, o), (.57, 1.2, o), (.58, .6, d), (.52, .55, d), (.52, .01, d))], 18); return K.make(METAL, par)


def paddle(par, L=1.30):
    K = Kit(); w = C('#8d6440'); K.tube([(0, 0, 0), (L * .72, 0, 0)], .019, lambda u: w * (.8 + .4 * (int(u * 9) % 2 == 0)), 7); K.tube([(-.01, -.055, 0), (-.01, .055, 0)], .020, w * .8, 6)
    rows = [[Vector((x, s * b, t)) for s, t in ((1, 0), (0, .014), (-1, 0), (0, -.014))] for x, b in ((L * .68, .018), (L * .76, .070), (L * .88, .084), (L * .97, .062), (L, .004))]; K.rows(rows, [[C(c)] * 4 for c in ('#8d6440', '#6e3222', '#7a4a34', '#86643a', '#6b5136')]); g = joint(par); K.make(TIMBER, g); return g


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
    L = 6.3; PAINT = ('#6a2015', '#86622a'); MEN = ('paddler', 'paddlerb', 'steerer', 'matchlockman')
    ROWS = [1.62, 1.00, .38, -.24, -.86, -1.48]; SEAT = .30
    def beam(s, u): return .46 * max(0., 1 - abs(u) ** 2.7) ** .72 + (.055 if u > 0 else .045) * (1 if abs(u) < .999 else .8)
    def sheer(s, u): return .36 + (.40 * max(0, u) ** 3.4 if u > 0 else .62 * max(0, -u) ** 3.1)
    def build(s):
        J = s.hullj; hull(J, s.L, s.beam, s.sheer, n=6, seed=3, paint=s.PAINT, tone=.86)
        s.crews = [Crew(k, k != 'matchlockman') for k in s.MEN]; X = s.L / 2; g = random.Random(5); s.ends(J, X)
        for x in s.ROWS: plank(J, (x, -s.beam(2 * x / s.L) + .02, s.SEAT - .03), (x, s.beam(2 * x / s.L) - .02, s.SEAT - .03), .17, .045, '#8a5c34', int(x * 9))      # thwarts
        K = Kit(); [K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .03), .33)) for t in np.linspace(-1, 1, 9)] for x in np.linspace(a, b, m)], [[C('#a88a58') * (.66 if j % 2 else 1.05) * g.uniform(.9, 1.1)] * 9 for j in range(m)], closed=False) for a, b, m in ((2.02, 2.86, 20), (-2.95, -1.92, 24))]; K.make(TIMBER, J)      # bamboo decks fore and aft
        s.gun = joint(J, (2.42, 0, .72)); cannon_barrel(s.gun, .98, .066); iron = mat('#4d5459', .5, .5); rod((2.42, 0, .30), (2.42, 0, .64), .035, iron, J); [tube([(2.42, 0, .62), (2.42, q * .10, .66), (2.42, q * .11, .76)], .022, iron, J) for q in (1, -1)]
        s.flash = gu.flash(s.gun, (.56, 0, 0), .95, .30, 5)
        # round shields of cane along the side, a jar, powder pots
        for i, x in enumerate((1.31, .69, .07, -.55, -1.17)):
            for q in (1, -1): b = s.beam(2 * x / s.L); K = Kit(); o = Vector((0, q, .22)); K.lathe((x, q * (b + .055), .31), o, [(0, .185, C('#5a3a1e')), (.012, .185, C('#97763f')), (.022, .150, C('#7d6034')), (.030, .145, C('#6a2a1c') if i % 2 else C('#3e3222')), (.045, .080, C('#6a2a1c') if i % 2 else C('#3e3222')), (.046, .075, C('#8a6a34')), (.075, .030, C('#8a6a34')), (.080, .001, C('#8a6a34'))], 18); K.make(CLOTH, J)
        for x, y, q in ((-2.02, .20, .10), (-2.02, -.18, .085), (2.02, .24, .075)): ball(q, mat('#8a452a', .8, noise=.2, scale=20), J, (x, y, .34 + q), seg=12); rod((x, y, .34 + 1.8 * q), (x, y, .34 + 2.25 * q), q * .5, mat('#6b3520', .8), J)
        rod((-2.78, -.16, .3), (-2.86, -.16, 2.25), .024, mat('#7a5230', .8), J, r2=.016); ball(.045, mat('#8a6a34', .45, .5), J, (-2.86, -.16, 2.27), seg=10); s.flag = pennant(J, (-2.855, -.16, 2.05), 1.15, .36)
        s.pads = [[paddle(J) for _ in s.ROWS] for _ in (1, -1)]; s.steer = paddle(J, 2.3); s.stick = joint(J); rod((0, 0, 0), (.62, 0, 0), .016, mat('#7c4420', .7), s.stick); ball(.024, gu.glow('#ff8a1e', 2.0), s.stick, (.63, 0, 0), seg=8)

    def ends(s, J, X):
        plank(J, (X - .62, 0, s.sheer(.8) + .02), (X + .42, 0, s.sheer(1) + .10), .30, .07, '#64241a', 1)      # the one levelled plank of the bow
        plank(J, (X + .20, 0, s.sheer(1) + .125), (X + .43, 0, s.sheer(1) + .150), .33, .05, '#86622a', 2)
        for i, (a, w) in enumerate(((0, .16), (.13, .12), (.24, .09))): plank(J, (-X + .10 - a * .5, 0, s.sheer(-1) - .30 + a * 1.2), (-X - .22 - a * .2, 0, s.sheer(-1) + .10 + a * 1.4), w, .05, ('#64241a', '#86622a', '#64241a')[i], 3 + i)      # the high stern

    def stroke(s, t, q, amp=1.):
        """Paddle at the share t of a stroke, on side q: the grip, the blade's end (both from the hips), how far he bends, how deep the blade is."""
        t %= 1; D_ = .52
        if t < D_: k = t / D_; x = .74 - 1.02 * k; z = -.40 - .10 * math.sin(math.pi * k); lean = 30 - 26 * k
        else: k = (t - D_) / (1 - D_); x = -.28 + 1.02 * ease(k); z = -.40 + .42 * max(0., math.sin(math.pi * k)) ** .8; lean = 4 + 26 * ease(k)
        b = .60 + .10 * (t >= D_) * math.sin(math.pi * (t - D_) / (1 - D_)); x = .22 + (x - .22) * amp; return Vector((.30 + .34 * (x - .2), q * .10, .80 - .10 * (lean / 30))), Vector((x, q * b, z)), 6 + (lean - 6) * amp, t < D_

    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; row = None; amp = 1.; gun = shot = 0; z = tip = heel = 0.; go = 0; alive = 1.
        if anim == 'idle': amp = 0
        if anim == 'walk': row = t; go = 1
        if anim == 'attack': amp = 0; gun = i; shot = i == 2
        if anim == 'die': k = i / (n - 1); z = -.62 * ease(k * 1.05); tip = (3 * ease(k * 2) + 10 * k * k); heel = 11 * ease(k * 1.4); amp = 0; alive = 1 - k
        M = s.rock(d, t if anim in ('idle', 'walk') else 0, 1.6 if anim == 'idle' else .9, .5 if anim == 'idle' else .8, z + (.03 if shot else 0), tip, heel); s.steps(anim, i, n, t, row, amp, M)
        wind = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.flag(t * (1 if anim == 'idle' else 2) if anim in ('idle', 'walk') else i / 4, wind + Vector((-.5 if anim == 'walk' else 0, 0, 0))); kick = {2: -.12, 3: -.08, 4: -.03}.get(gun, 0); s.gun.location = (2.42 + kick, 0, .72); s.gun.rotation_euler = (0, R(-3), 0); [setattr(o, 'hide_render', anim == 'die' and i > 1) for o in s.gun.children]; [setattr(o, 'hide_render', not shot) for o in s.flash.children_recursive]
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
        N_, M_ = 64, 72; a0, a1 = -.95, .45; K = Kit(); f = lambda i, k, e=0.: Vector((a0 + (a1 - a0) * i / N_, (.70 + e) * math.cos(math.pi * k / M_), .34 + (.92 + e + .015 * math.sin(i * .45)) * max(0., math.sin(math.pi * k / M_)) ** .8)); K.rows([[f(i, k) for k in range(M_ + 1)] for i in range(N_ + 1)], [[C('#80693f') * (.52 if (i // 2 + k // 2) % 2 else 1.) * g.uniform(.75, 1.2) for k in range(M_ + 1)] for i in range(N_ + 1)], closed=False); [K.tube([f(i, k, .012) for k in range(M_ + 1)], .018, C('#7a5a30'), 6) for i in range(0, N_ + 1, 16)]; [K.tube([f(i, k, .02) for i in range(N_ + 1)], .013, C('#7a5a30'), 5) for k in (16, 36, 56)]; K.make(CLOTH, J)      # the mat hood
        for x, y, q in ((.78, .30, .15), (.76, -.08, .12), (-1.45, -.25, .13)): loft([(0, q * .5, q * .5), (q * .7, q, q), (q * 1.4, q * .8, q * .8), (q * 1.7, q * .42, q * .42), (q * 1.9, q * .58, q * .58)], mat('#8a452a', .8, noise=.25, scale=18), J, loc=(x, y, .10), seg=14)
        for x, y, a in ((1.18, .18, 10), (1.20, -.24, -14)): box(.36, .26, .24, (x, y, .24), mat('#9a8050', .95, noise=.3, scale=30), J, (0, 0, a), .02); [tube([(x + e, y - .14, .13), (x + e, y - .145, .37), (x + e, y + .145, .37), (x + e, y + .14, .13)], .010, mat('#5d4a28', .9), J) for e in (-.09, .09)]
        s.cloth = pennant(J, (-.95, 0, 1.36), .01, .01); s.pole = joint(J); K = Kit(); K.tube([(0, 0, 0), (3.6, 0, 0)], .024, lambda u: C('#b98d4c') * (.6 if (u * 9) % 1 < .08 else 1), 7); K.make(TIMBER, s.pole)
    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; go = anim == 'walk'; M = s.rock(d, t, 1.0, .5); k = (.5 - .5 * math.cos(PI2 * t)) if go else .12 + .02 * math.sin(PI2 * t); at = Vector((-1.62 - 0 * k, .08, .13)); c = s.crews[0]
        c.stand(pe.P(foot=1, gL=(.16, .10, 0), gR=(-.12, -.10, 0), tL=8, tR=26, sp=4 + 16 * k, sy=-14 * k, head=-6 * k, y=0)); hi = Vector((.26 + .06 * k, -.10, 1.24 - .20 * k)); foot = Vector((-.10 - .75 * k, -.78, -1.10)); ax = (foot - hi).normalized(); pe.reach(c.J, 'L', hi, Vector((-.3, .8, -.3))); pe.reach(c.J, 'R', hi + ax * .36, Vector((-.6, -.7, -.2))); c.set([M @ Matrix.Translation(at)]); s.pole.matrix_basis = Matrix.Translation(at + hi - ax * 1.0) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
        s.foam(t, .5 if go else 0, .8); bpy.context.view_layer.update()


class Laden(Bachari):
    """The same boat carrying soldiers over the water: seven men sit close on the bottom boards between the paddlers, their shields beside them."""
    def build(s):
        Bachari.build(s); c = Crew('swordsman'); s.crews.append(c); arms = [o for j in c.J.get('items', {}).values() for o in (j, *j.children_recursive)]; c.mine = [o for o in c.mine if o not in arms]; [setattr(o, 'hide_render', True) for o in arms]      # the swords stay in their sheaths
    def men(s, anim, i, n, t, M, F):
        Bachari.men(s, anim, i, n, t, M, F); c = s.crews[4]; w = math.sin(PI2 * t)
        c.seat(pe.P(hL=(74, 10), hR=(74, -10), kL=96, kR=96, sp=10 + 2 * w, head=-4, hy=6 * w, aL=(30, 8, 0), aR=(30, 8, 0), eL=58, eR=58), 0)
        c.set([M @ Matrix.Translation((x, .03 * (-1) ** k, .19)) @ Matrix.Rotation(R((7, -9, 4, -6, 10, -5, 6)[k]), 4, 'Z') for k, x in enumerate((1.34, .86, .38, -.10, -.58, -1.06, -1.50))])


class Swimmer(Boat):
    """One who has jumped and swims to the bank: head, shoulders and arms over the water."""
    L = 1.; DEEP, OUT = -.64, -.16
    def beam(s, u): return .24
    def build(s): s.crews = [Crew('paddler')]
    def pose(s, anim, i, n, d):
        if anim == 'idle':      # treading water: upright, the water at his shoulders, the hands sculling
            s.tidy(); t = i / n; M = s.rock(d, t, 2, 1, .025 * math.sin(PI2 * t)); c = s.crews[0]; J = c.J; w = math.sin(PI2 * t); J_ = Matrix.Translation((0, 0, s.DEEP)) @ Matrix.Rotation(R(10), 4, 'Y') @ Matrix.Translation((0, 0, -.34))
            pe.apply(J, pe.P(hL=(10 + 14 * w, 8), hR=(10 - 14 * w, 8), kL=30 - 12 * w, kR=30 + 12 * w, sp=4, head=-8, hy=0), 0, 'idle', 0, '', seat=J_)
            for sd, q in (('L', 1), ('R', -1)): pe.reach(J, sd, Vector((.20 + .07 * w * q, q * (.30 + .06 * w), .0)), Vector((-.3, q, -.5)))
            c.set([M]); g = random.Random(i); s.loose += blobs(s.root, [((.30 * math.cos(a), .32 * math.sin(a), .006), g.uniform(.020, .034), .3) for a in np.arange(.2, 6.2, .7) if g.random() < .6]); bpy.context.view_layer.update(); return
        if anim == 'land':      # he finds the ground and wades out: rising out of the water step by step
            s.tidy(); t = i / (n - 1); M = s.rock(d, 0, 0, 0, 0); c = s.crews[0]; J = c.J; w = math.sin(PI2 * i / 4); J_ = Matrix.Translation((-.30 * (1 - t), 0, s.DEEP + (s.OUT - s.DEEP) * t)) @ Matrix.Rotation(R(34 * (1 - t) ** 1.5 + 6), 4, 'Y') @ Matrix.Translation((0, 0, -.34))
            pe.apply(J, pe.P(hL=(6 + 26 * w, 4), hR=(6 - 26 * w, 4), kL=14 + 22 * max(0, w), kR=14 + 22 * max(0, -w), sp=6, head=-6 - 20 * (1 - t), hy=0, aL=(-22 * w, 10, 0), aR=(22 * w, 10, 0), eL=24, eR=24), 0, 'idle', 0, '', seat=J_)
            c.set([M]); g = random.Random(i); s.loose += blobs(s.root, [((.10 + .26 * math.cos(a), .24 * math.sin(a), .006), g.uniform(.022, .040), .3) for a in np.arange(.3, 6.2, .6) if g.random() < .7] + [((-.30 - .10 * k, g.uniform(-.08, .08), .006), g.uniform(.02, .04), .4) for k in range(3)]); bpy.context.view_layer.update(); return
        s.tidy(); t = i / n; M = s.rock(d, t, 4, 2, .03 * math.sin(PI2 * 2 * t)); c = s.crews[0]; J = c.J; J_ = Matrix.Translation((-.62, 0, -.41)) @ Matrix.Rotation(R(52), 4, 'Y') @ Matrix.Translation((0, 0, -.34)); pe.apply(J, pe.P(hL=(8 + 12 * math.sin(PI2 * t), 6), hR=(8 - 12 * math.sin(PI2 * t), 6), kL=20, kR=20, sp=0, head=-52, hy=0), 0, 'idle', 0, '', seat=J_)
        for sd, q, f in (('L', 1, 0), ('R', -1, .5)): k = (t + f) % 1; a = PI2 * k; pe.reach(J, sd, Vector((.10 + .44 * math.cos(a), q * (.22 + .10 * max(0, -math.sin(a))), .02 + .30 * max(0, math.sin(a)) - .10 * max(0, -math.sin(a)))), Vector((-.2, q, .5)))
        c.set([M]); g = random.Random(i); s.loose += blobs(s.root, [((.02 + .30 * math.cos(a) - .16 * (a > 3.1), .26 * math.sin(a), .006), g.uniform(.022, .040), .3) for a in np.arange(.4, 6.2, .5) if g.random() < .75] + [((-.45 - .12 * k, g.uniform(-.10, .10), .006), g.uniform(.03, .055), .4) for k in range(5)]); bpy.context.view_layer.update()


class Flotsam(Boat):
    """What drifts where a boat was lost, in four kinds (the four pictures of 'idle'): planks, a mat, a paddle, cane shields, a jar. Nobody in the water."""
    L = 2.
    def beam(s, u): return .5
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); s.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); g = random.Random(11 + i); J = s.root; out = s.loose.append; P = []
        def lay(o, x, y, a, tip=0): o.location = (x, y, .012); o.rotation_euler = (R(tip), R(g.uniform(-4, 4)), R(a)); P.extend(((x + g.uniform(-.2, .2), y + g.uniform(-.2, .2), .005), g.uniform(.018, .034), .3) for _ in range(3))
        for k in range(g.randint(3, 5)): j = joint(J); out(j); out(plank(j, (-g.uniform(.22, .50), 0, 0), (g.uniform(.22, .50), 0, 0), g.uniform(.09, .14), .03, g.choice(('#6a2015', '#7a5636', '#5a4026', '#86622a')), k + 7 * i)); lay(j, g.uniform(-.75, .75), g.uniform(-.55, .55), g.uniform(0, 180))
        if i % 2 == 0:      # a mat of the awning, half under water
            j = joint(J); out(j); out(cloth(j, lambda u, v: Vector(((u - .5) * .62, (v - .5) * .44, .010 * math.sin(u * 9) - .016 * v)), 8, 6, '#8f8262', 5, edge='#5c4c2a', seed=i)); lay(j, g.uniform(-.4, .4), g.uniform(-.3, .3), g.uniform(0, 180))
        for k in range((2, 1, 3, 1)[i]):      # round shields of cane, bottom up or top up
            j = joint(J); out(j); cane = mat(('#b48a4a', '#9a7038')[k % 2], .8, noise=.3, scale=30); out(ball(.16, cane, j, (0, 0, 0), (1, 1, .22), seg=16)); [out(tube(pe.ringpts(r, r, .030 - r * .06, n=20), .010, mat('#6e4a22', .8), j, closed=True, seg=5)) for r in (.06, .11, .155)]; out(ball(.03, mat('#3a2a1e', .5), j, (0, 0, .034), seg=8)); lay(j, g.uniform(-.8, .8), g.uniform(-.6, .6), 0)
        if i in (1, 3): j = joint(J); out(j); out(rod((-.55, 0, 0), (.30, 0, 0), .016, mat('#7a5636', .7), j, seg=7)); out(plank(j, (.28, 0, 0), (.62, 0, 0), .12, .016, '#6a2015', 3)); lay(j, g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, 180))      # a paddle
        if i == 2: j = joint(J); out(j); out(ball(.11, mat('#8a452a', .7), j, (0, 0, 0), (1, 1, 1.1), seg=14)); out(tube(pe.ringpts(.05, .05, .10, n=14), .014, mat('#8a452a', .7), j, closed=True, seg=6)); lay(j, g.uniform(-.6, .6), g.uniform(-.4, .4), 0, 62)      # a jar, afloat on its side
        s.loose += blobs(s.root, P); bpy.context.view_layer.update()


class Splash(Boat):
    """A ball falls into the water: a column goes up, breaks and falls; a ring runs outward (eight pictures of 'attack')."""
    L = 1.
    def beam(s, u): return .3
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); s.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); g = random.Random(5 + i); t = i / (n - 1); up = math.sin(math.pi * min(1, t / .62)) ** .8; H = 1.25 * up; P = []
        for k in range(int(46 * up) + 2):      # the column: thick below, torn above
            z = H * g.random() ** .8; r = (.16 - .10 * z / max(H, .01)) * (1 + .5 * t); a = g.uniform(0, PI2); q = g.uniform(0, r); P.append(((q * math.cos(a), q * math.sin(a), z + .02), g.uniform(.035, .075) * (1.15 - .5 * z / max(H, .01)), 1.6))
        for k in range(int(26 * min(1, t * 2.2) * (1.15 - t))):      # drops thrown out and falling
            a = g.uniform(0, PI2); q = (.15 + .55 * g.random()) * min(1, t * 1.6); z = max(.01, (.9 * g.random()) * math.sin(math.pi * min(1, t * 1.25))); P.append(((q * math.cos(a), q * math.sin(a), z), g.uniform(.014, .030), 1.3))
        R_ = .12 + .78 * t
        for k in range(34):      # the ring
            a = PI2 * k / 34 + g.uniform(-.05, .05)
            if g.random() < 1.05 - .55 * t: P.append(((R_ * math.cos(a), R_ * math.sin(a), .006), g.uniform(.020, .040) * (1.2 - .5 * t), .3))
        s.loose += blobs(s.root, P); bpy.context.view_layer.update()


class Wake(Boat):
    """What a boat leaves on the water, modelled and rendered like everything else: flecks of foam lying on the surface. A short curl at the stem, two arms that
    open from the bow and are gone before the stern, a puddle where each paddle has dipped, a little broken water astern. Six pictures that go round: every fleck
    is born at the hull, falls astern and outward, grows small and is gone. The game lays the picture under the boat (js/boatview.js)."""
    L = 6.3; OARS = Bachari.ROWS; OUT = .98; HALF = .50
    def beam(s, u): return s.HALF * max(0., 1 - abs(u) ** 2.7) ** .72 + .05
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); s.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z') @ Matrix.Scale(.75, 4); t = i / n; g = random.Random(17); X = s.L / 2; P = []      # at the size boats have in the game: effects are not reduced afterwards
        age = lambda born: (t - born) % 1
        for q in (1, -1):
            for k in range(170):      # the arms: shed along the forward third of the water line
                u = 1 - .62 * g.random() ** 1.5; x0 = u * X; y0 = s.wl(u) + .03; a = age(g.random()); far = s.L * g.uniform(.45, .92); r = g.uniform(.055, .115) * (1 - a) ** .8 * (.7 + .6 * u); out = g.uniform(.26, .44)
                if r > .02: P.append(((x0 - a * far, q * (y0 + out * a * far * (1 - .25 * a)), .004), r, .35))
            for k in range(16):      # the curl at the stem
                a = age(g.random()); r = g.uniform(.065, .11) * (1 - .6 * a); P.append(((X - .04 - a * .34 + g.uniform(-.03, .03), q * (.03 + a * .16 + g.uniform(0, .03)), .005), r, .45))
            for x in s.OARS:      # where the blades went in: a ring that opens and is left behind
                for born in (.0, .5):
                    a = age(born + .37 * ((x * 7.3) % 1) * 0); cx = x + .22 - a * 1.7; cy = q * (s.beam(2 * x / s.L) + s.OUT - s.HALF); rad = .05 + .17 * a
                    for m in range(9):
                        w = PI2 * (m + g.random() * .6) / 9; r = g.uniform(.05, .085) * (1 - a) ** 1.1
                        if r > .018 and g.random() < .85: P.append(((cx + rad * math.cos(w) * 1.3, cy + rad * math.sin(w), .004), r, .35))
        for k in range(120):      # astern: the water closes behind the hull
            a = age(g.random()); y = g.uniform(-1, 1); r = g.uniform(.05, .10) * (1 - a) ** .9
            if r > .02: P.append(((-X + .10 - a * s.L * g.uniform(.25, .52), y * (.12 + .42 * a), .004), r, .35))
        s.loose += blobs(s.root, P); bpy.context.view_layer.update()


class BigWake(Wake):
    """The same for galbat and ghurab: longer, broader, with fewer and heavier oars."""
    L = 7.9; OARS = [1.9, .9, -.1, -1.1, -2.1]; OUT = 1.25; HALF = .74


def half(base):
    """The same boat turned half a step further (22.5 degrees): the pictures between the eight directions, so that a boat comes round without a jump. Only lying and moving."""
    class Half(base):
        def rock(s, d, *a, **k): return base.rock(s, d + .5, *a, **k)
        def wind(s, d): return base.wind(s, d + .5)
    return Half


def effects(out, name):
    """<name>_<dir>.npz of an effect (wake, splash, flotsam) into one picture and its entry for the game, written to <out>/<name>.png and .json; kit.py installs them.
    The wake keeps eight directions and is laid on the water half transparent: the brighter the foam, the more of it is seen. Splash and flotsam are rows of pictures."""
    turn = name.startswith('boatwake'); fr = {}
    for d in range(8 if turn else 1):
        z = np.load(os.path.join(out, '%s_%d.npz' % (name, d))); fr[d] = [z[k] for k in sorted(z.files, key=int)]
    every = [a for d in sorted(fr) for a in fr[d]]
    for a in every: c = a[..., :3]; c[core.team_of(c)] = (110, 36, 26)      # nobody's colour in the water
    pal = core.palette_of([(a[..., :3], a[..., 3] >= .5) for a in every], 40 if not turn else 12); ims = [core.sprite(core.unpink(a[..., :3].copy()), a[..., 3] >= .5, a[..., 4] * 0, pal) for a in every]
    AX, AY = px.SAX, px.SAY; C = float(os.environ.get('COARSE', 1))
    if turn:
        pos, cut, x, y, row = [], [], 0, 0, 0
        for im in ims:
            v = np.array(im); L = v[..., :3].astype(float) @ np.array([.3, .59, .11]); v[..., 3] = np.where(v[..., 3] > 0, np.where(L > 205, 215, np.where(L > 170, 165, 110)), 0); im = Image.fromarray(v)
            if C > 1: im = im.resize((round(im.width / C), round(im.height / C)), Image.LANCZOS)      # foam is soft: half the sharpness is enough, and a quarter of the memory
            b = im.getchannel('A').getbbox() or (0, 0, 1, 1); q = im.crop(b)
            if x + q.width > 2048: x, y, row = 0, y + row + 1, 0
            pos.append([x, y, q.width, q.height, round(AX / C) - b[0], round(AY / C) - b[1]]); cut.append(q); x += q.width + 1; row = max(row, q.height)
        o = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); [o.paste(q, p[:2]) for q, p in zip(cut, pos)]; entry = {'file': name + '.png', 'pixel': DENS / C, 'dirs': 8, 'per': len(fr[0]), 'frames': pos}
    else:
        al = np.max([np.array(i)[..., 3] for i in ims], 0); ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = x1 - x0, y1 - y0
        o = Image.new('RGBA', (w * len(ims), h)); [o.paste(i.crop((x0, y0, x1, y1)), (k * w, 0)) for k, i in enumerate(ims)]; entry = dict(file=name + '.png', pixel=DENS, cols=len(ims), n=len(ims), w=int(w), h=int(h), ax=int(AX - x0), ay=int(AY - y0))
    save_png(o, os.path.join(out, name + '.png')); json.dump({'group': 'effects', 'entry': entry}, open(os.path.join(out, name + '.json'), 'w')); print(name, o.size)


def light(kind, coarse, keep):
    """Packs a boat lighter for the browser: at 1/coarse of the sharpness, and of some movements only the pictures named in keep ({'die': [0, 2, 4, 6, 7]}).
    A boat is many times the size of a man; at full sharpness one kind fills a hundred megabytes and more."""
    import tempfile; sets = px.SETS[kind]; old, new, n0 = {}, [], 0
    for name, c, a, b in sets:
        pick = keep.get(name, list(range(c)))
        for j, f in enumerate(pick): old[n0 + f] = sum(x[1] for x in new) + j
        new.append((name, len(pick), a, b)); n0 += c
    tmp = tempfile.mkdtemp(dir=OUT)
    for d in range(8):
        z = np.load(os.path.join(OUT, '%s_%d.npz' % (kind, d))); np.savez(os.path.join(tmp, '%s_%d.npz' % (kind, d)), **{str(old[int(k)]): z[k] for k in z.files if int(k) in old})
    was = px.OUT, px.SIZE; px.OUT = tmp; px.SETS[kind] = new; px.SIZE = was[1] / coarse; px.assemble(kind); px.OUT, px.SIZE = was
    def mend(m): e = m['units'][kind]; e['pixel'] = DENS / coarse; e['top'] = min(e['frames'][d * (len(e['frames']) // 8)][5] for d in range(8)) / e['pixel'] + 4  # the bar over a boat: as high as the boat seen from the side, not as its length seen end on
    core.manifest(mend); import shutil; shutil.rmtree(tmp)


class Kosa(Bachari):
    """War boat of Bengal in the river fleet of the Mughals: like the bachari, but the bow has two projecting horns; no curved stern piece, a small awning over the helmsman."""
    PAINT = ('#33424a', '#7c6a48'); MEN = ('sailorm', 'sailormb', 'steererm', 'matchlockman')
    def sheer(s, u): return .38 + (.30 * max(0, u) ** 3 if u > 0 else .42 * max(0, -u) ** 2.6)
    def ends(s, J, X):
        for q in (1, -1): tube([(X - .55, q * .13, s.sheer(.85) - .02), (X - .05, q * .13, s.sheer(1) + .02), (X + .30, q * .17, s.sheer(1) + .20), (X + .52, q * .22, s.sheer(1) + .50), (X + .58, q * .25, s.sheer(1) + .74)], [.062, .060, .050, .036, .014], mat('#4c3322', .7, noise=.3, scale=14), J, seg=10); [tube(ringpts(.056, .056, 0, n=10), .010, mat('#8a6a34', .5, .4), J, closed=True).__setattr__('location', p) for p in ((X + .30, q * .17, s.sheer(1) + .20),)]
        plank(J, (X - .60, 0, s.sheer(.82) + .02), (X + .02, 0, s.sheer(1) + .03), .22, .05, '#5c4026', 1); K = Kit(); g = random.Random(8); w = .34
        for x in (-2.86, -1.98): [K.tube([(x, q * w, .3), (x, q * w, 1.86)], .022, C('#6b4a2c'), 6) for q in (1, -1)]
        K.rows([[Vector((x, y, 1.86 + .20 * (1 - (y / .42) ** 2) - .03 * math.sin((x + 2.96) * 3.1) )) for y in np.linspace(-.42, .42, 25)] for x in np.linspace(-2.96, -1.88, 25)], [[C('#a08d66') * (.72 if (a // 3) % 2 else 1) * g.uniform(.9, 1.08) for a in range(25)] for b in range(25)], closed=False); K.make(CLOTH, J)


class Ship(Boat):
    """What the ships under sail have in common. The wind of the picture blows from the left."""
    SINK, HEEL = 2.4, 58
    def wind(s, d):
        w = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.lee = 1 if w.y >= 0 else -1; s.run = max(0, w.x); return w
    def lateen(s, J, x, h, L_, furl, t, seed=1, z0=.3, rake=8, tone='#c9ba98'):
        """A mast that leans forward, a long yard and its three-cornered sail."""
        top = Vector((x + h * math.sin(R(rake)), 0, z0 + h)); wood = mat('#6b4a2e', .75, noise=.3, scale=12); rod((x, 0, z0), top, .075, wood, J, r2=.045, seg=12); q = s.lee; a = R(q * (16 + 44 * s.run)); D_ = Vector((-math.cos(a), math.sin(a), 0)); hang = top - Vector((0, 0, .35)) + Vector((0, q * .07, 0)); up_ = Vector((0, 0, 1)); A = hang - D_ * L_ * .40 - up_ * L_ * .30; B = hang + D_ * L_ * .50 + up_ * L_ * .42
        rod(A, hang, .036, wood, J, r2=.050, seg=9); rod(hang, B, .050, wood, J, r2=.022, seg=9); side = Vector((-D_.y, D_.x, 0)); side = side if side.y * q > 0 else -side
        if furl: n = 26; s.loose.append(tube([A.lerp(B, .06 + .90 * i / n) + up_ * (-.085 - .02 * math.sin(i * 1.9)) for i in range(n + 1)], [.04 + .075 * max(0., math.sin(math.pi * i / n)) ** .6 * (1 + .22 * math.sin(i * 2.4)) for i in range(n + 1)], mat('#b3a482', .95, noise=.25, scale=20), J, seg=10))
        else:
            F = hang + D_ * L_ * .46 - up_ * (h * .78 - .25); deep = L_ * (.13 + .012 * math.sin(PI2 * t))
            def f(u, v):      # u along the yard from its foot, v down to the loose corner
                e = A.lerp(B, .03 + .94 * u); f_ = A.lerp(F, .03 + .94 * u * 1.0) if True else F; p = e.lerp(f_ if u < 1 else F, v); return p + side * deep * max(0., math.sin(math.pi * v)) ** .8 * max(0., math.sin(math.pi * min(1, u * 1.04))) ** .7 + up_ * .02 * math.sin(PI2 * (3 * v - t)) * u
            s.loose.append(cloth(J, f, 40, 34, tone, 7, seed=seed)); s.loose.append(ropes(J, [(F, F * .55 + Vector((x - 1.6, 0, z0)) * .45)]))
        return top, hang, B
    def port(s, J, x, q, y, z, r=.055, L_=.62, big=.17):
        box(big, .03, big, (x, q * (y + .005), z), mat('#120c08', 1), J); box(big * 1.15, .035, big * .95, (x, q * (y + .05), z + big * .98), mat('#4a2418', .8, noise=.2), J, (q * 62, 0, 0)); g = joint(J, (x, q * (y - .10), z)); g.rotation_euler = (0, 0, R(90 * q)); cannon_barrel(g, L_, r); fl = gu.flash(g, (L_ * .60, 0, 0), .8, .26, int(x * 7) % 9); s.guns.append((g, fl, q, x)); return g
    def fire(s, now):
        for k, (g, fl, q, x) in enumerate(s.guns): [setattr(o, 'hide_render', not now(k, q, x)) for o in fl.children_recursive]
    def under_way(s, d, anim, i, n, t):
        """Rocking and going down; returns the matrix of the hull and whether she is lost."""
        s.tidy(); w = s.wind(d); k = i / (n - 1) if anim == 'die' else 0
        if anim == 'die': return s.rock(d, 0, 0, 0, -s.SINK * ease(k) ** 1.2, 7 * ease(k * 1.5), s.lee * -s.HEEL * ease(k * 1.05) ** 1.3), w, k
        return s.rock(d, t, 1.1, .7, 0, 0, -s.lee * (2.5 if anim == 'walk' else .8)), w, 0
    def stand(s, M, who, spots, pose=None):
        """spots: (x, y, z, turned)."""
        c = s.crews[who]; c.stand(pose or pe.P(foot=1, gL=(.08, .08, 0), gR=(-.06, -.08, 0), tL=14, tR=16, sp=5, aL=(24, 16, -20), eL=40, aR=(10, 14, -16), eR=30)); c.set([M @ Matrix.Translation(q[:3]) @ Matrix.Rotation(R(q[3]), 4, 'Z') for q in spots])
    def helm(s, M, who, at):
        c = s.crews[who]; c.stand(pe.P(foot=1, gL=(.10, .09, 0), gR=(-.10, -.09, 0), tL=10, tR=24, sp=6, armL=1, oL=(.10, .30, .62), armR=1, oR=(.16, -.02, .64))); c.set([M @ Matrix.Translation(at)])


class Galbat(Ship):
    """The fast galbat of the coast: long and low, oars on both sides, one mast that leans forward, a prow like a small ghurab, two small guns ahead."""
    L = 7.4; ROWS = [1.75, 1.13, .51, -.11, -.73, -1.35]; SINK, HEEL = 1.7, 50
    def beam(s, u): return (.66 * (1 - abs(u) ** 2.8) ** .75 if u > -.9 else .66 * (1 - .9 ** 2.8) ** .75) * 1. + (.07 if u > 0 else .12)
    def sheer(s, u): return .50 + (.26 * max(0, u) ** 2.4 if u > 0 else .66 * max(0, -u) ** 2.4)
    def build(s):
        J = s.hullj; X = s.L / 2; s.guns = []; hull(J, s.L, s.beam, s.sheer, n=7, seed=21, floor=.16, paint=('#5c2a1a',), tone=.86); transom(J, -X, s.beam(-1), s.sheer(-1), tone=.8); s.crews = [Crew('sailor'), Crew('sailorb'), Crew('steerer'), Crew('matchlockman', False)]
        plank(J, (X - .55, 0, s.sheer(.85) + .02), (X + 1.05, 0, s.sheer(1) + .26), .15, .10, '#5a3a24', 1); plank(J, (X + 1.0, 0, s.sheer(1) + .25), (X + 1.10, 0, s.sheer(1) + .27), .19, .13, '#86622a', 2)      # the long prow
        K = Kit(); g = random.Random(5); [K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .04), z)) for t in np.linspace(-1, 1, 9)] for x in np.linspace(a, b, m)], [[C('#80633e') * (.7 if j % 3 == 0 else 1) * g.uniform(.9, 1.1)] * 9 for j in range(m)], closed=False) for a, b, m, z in ((2.35, 3.30, 22, .46), (-3.62, -1.95, 36, .52))]; K.make(TIMBER, J); box(.05, 1.10, .36, (-1.95, 0, .36), mat('#5c3f28', .8, noise=.3), J)
        for x in s.ROWS: plank(J, (x, -s.beam(2 * x / s.L) + .03, .34), (x, s.beam(2 * x / s.L) - .03, .34), .18, .05, '#7a5636', int(x * 9))
        for q in (1, -1): g_ = joint(J, (2.95, q * .22, .82)); cannon_barrel(g_, .95, .060); s.guns.append((g_, gu.flash(g_, (.56, 0, 0), .85, .27, 4 + q), 0, 0)); box(.34, .17, .16, (2.82, q * .22, .62), mat('#5a3a22', .8, noise=.3), J)
        s.oars = [[s.oar(J) for _ in s.ROWS] for _ in (1, -1)]; s.flag = pennant(J, (-3.52, 0, 2.55), 1.35, .40); rod((-3.50, 0, .5), (-3.52, 0, 2.80), .026, mat('#6b4a2e', .8), J, r2=.015); s.mastj = joint(J)
        for x, y in ((-2.2, .34), (-2.35, -.36), (2.45, 0)): ball(.10, mat('#6e3a26', .85, noise=.3, scale=18), J, (x, y, .62 if x < 0 else .55), seg=12)
        b = plank(J, (-X - .03, 0, -.3), (-X - .26, 0, 1.05), .05, .30, '#5c3f28', 6)
    def oar(s, J): g = joint(J); K = Kit(); w = C('#94704a'); K.tube([(-.52, 0, 0), (1.45, 0, 0)], .024, w, 7); K.rows([[Vector((x, 0, b)), Vector((x, .013, 0)), Vector((x, 0, -b)), Vector((x, -.013, 0))] for x, b in ((1.38, .024), (1.50, .060), (1.90, .068), (1.94, .02))], [[w * .85] * 4] * 4); K.make(TIMBER, g); return g
    def rowers(s, M, row, idle=0.):
        groups = {}; [groups.setdefault((a + b) % 2, []) for a in range(2) for b in range(2)]
        for b, q in enumerate((1, -1)):
            for v in (0, 1):
                P = [(a, x) for a, x in enumerate(s.ROWS) if a % 2 == v]; k = (row + .025 * v) % 1 if row is not None else 0; dr = k / .5 if k < .5 else 1 - ease((k - .5) / .5); wet = row is not None and k < .5
                a_ = R(32 - 62 * dr) if row is not None else R(6 + 3 * math.sin(PI2 * (idle + v / 2))); dip = -.30 if wet else -.02 if row is None else .02 - .30 * (1 - math.sin(math.pi * min(1, (k - .5) / .5))) * 1.; lean = -14 + 34 * (1 - dr) if row is not None else 6
                y = s.beam(0) - .02; piv = Vector((-.46, q * .34, .20)); D_ = Vector((math.sin(a_), q * math.cos(a_), 0)); D_.z = (dip - .20 - .34) / 1.94; D_.normalize(); h1 = piv - D_ * .48; h2 = piv - D_ * .30; c = s.crews[(v + b) % 2]; T = Matrix.Rotation(math.pi, 4, 'Z'); Ti = T.inverted()
                c.seat(pe.P(hL=(78, 10), hR=(78, 10), kL=50, kR=50, sp=lean, head=-lean * .4), 0); A, B = ('R', 'L') if q > 0 else ('L', 'R'); pe.reach(c.J, A, Ti @ h1, Vector((-.4, (-1 if A == 'R' else 1) * .7, -.4))); pe.reach(c.J, B, Ti @ h2, Vector((-.4, (-1 if B == 'R' else 1) * .7, -.4)))
                c.set([M @ Matrix.Translation((x, q * (s.beam(2 * x / s.L) - .36), .37)) @ T for a, x in P])
                for a, x in P:
                    at = Vector((x, q * (s.beam(2 * x / s.L) - .36), .37)) + piv; s.oars[b][a].matrix_basis = Matrix.Translation(at) @ D_.to_track_quat('X', 'Z').to_matrix().to_4x4(); [setattr(o, 'hide_render', False) for o in s.oars[b][a].children]
                    if wet:      # the splash is where the oar enters the water, not over its blade
                        p0, p1 = s.root.matrix_world.inverted() @ (M @ (at - D_ * .5)), s.root.matrix_world.inverted() @ (M @ (at + D_ * 1.9)); g = random.Random(a * 5 + int(k * 9))
                        if p0.z > 0 > p1.z: w = p0.lerp(p1, p0.z / (p0.z - p1.z)); s.loose += blobs(s.root, [((w.x + g.uniform(-.10, .10), w.y + g.uniform(-.08, .08), .01), g.uniform(.03, .05), .4) for _ in range(5)])
    def pose(s, anim, i, n, d):
        t = i / n; M, w, k = s.under_way(d, anim, i, n, t); lost = anim == 'die' and i > 1; before = set(bpy.data.objects); s.lateen(s.mastj, .35, 3.9, 4.9, anim != 'walk' and anim != 'die', t, 3, z0=.2, rake=9); s.loose += [o for o in bpy.data.objects if o not in before and o not in s.loose]
        s.flag(t * (2 if anim == 'walk' else 1), w + Vector((-.45 if anim == 'walk' else 0, 0, 0))); s.fire(lambda k_, q, x: anim == 'attack' and i == 2 + (k_ % 2)); go = anim == 'walk'
        if not lost:
            s.rowers(M, t if go else None, t); s.helm(M, 2, (-3.05, 0, .53)); s.shooter(M, anim, i, n, [(-2.45, .22, .53, 0), (2.42, -.02, .47, 0)])
        else: [setattr(o, 'hide_render', True) for r_ in s.oars for g in r_ for o in g.children]
        s.foam(t, 1 if go else 0, 1.2); bpy.context.view_layer.update()
    def shooter(s, M, anim, i, n, spots):
        who = getattr(s, 'SHOT', 'matchlockman'); a, c, it, keys = next(q for q in px.SETS[who] if q[0] == ('attack' if anim == 'attack' else 'idle')); k = min(c - 1, i * c // n) if anim == 'attack' else i % c; m = s.crews[3]; m.stand(pe.frame_pose(who, a, k, c, keys), a, k, it); m.set([M @ Matrix.Translation(q[:3]) @ Matrix.Rotation(R(q[3]), 4, 'Z') for q in spots])


class Ghurab(Galbat):
    """A ghurab of two masts: broad and shallow; a low pointed prow like a galley's before a bulkhead, through which two guns fire ahead; guns along the sides; a raised deck aft.
    MOGUL: as used on the rivers, with an awning on the after deck; the other one is of the Maratha fleet."""
    L = 8.4; SINK, HEEL = 2.5, 56; PAINT = ('#5c2a1a', '#3b2a1e', '#84662f'); MOGUL = False
    def beam(s, u): return .98 * (1 - max(0, abs(u) - .25) ** 2.2 * (.62 if u > 0 else .42)) if abs(u) <= 1 else .5
    def sheer(s, u): return .98 + (.10 * max(0, u) ** 2 if u > 0 else .62 * max(0, -u) ** 3)
    def wl(s, u): return s.beam(u) * .86
    def build(s):
        J = s.hullj; X = s.L / 2; s.guns = []; hull(J, s.L, s.beam, s.sheer, keel=-.5, n=9, seed=31, floor=.58, flat=.5, paint=s.PAINT, tone=.84, post=False); transom(J, -X, s.beam(-1), s.sheer(-1), flat=.5, tone=.8); transom(J, X, s.beam(1), s.sheer(1), flat=.5, tone=.9, col='#7a5030'); s.crews = [Crew('sailor'), Crew('sailorb'), Crew('steerer'), Crew('matchlockman', False)]; dark = mat('#4c3322', .8, noise=.3, scale=12)
        f = joint(J, (X + .72, 0, 0)); hull(f, 2.6, lambda u: .03 + .60 * max(0, (1 - u) / 2) ** .8, lambda u: .52 + .22 * max(0, u) ** 1.5, keel=-.3, n=5, seed=8, floor=.44, tone=.86, paint=('#5c2a1a',), post=False); plank(J, (X + 1.7, 0, .68), (X + 2.95, 0, 1.02), .11, .11, '#5a3a24', 4); ball(.09, mat('#86622a', .6, .3), J, (X + 2.98, 0, 1.03), (1.4, 1, 1), seg=10)
        for q in (1, -1):
            box(.03, .21, .21, (X + .012, q * .30, .86), mat('#120c08', 1), J); g = joint(J, (X + .02, q * .30, .86)); cannon_barrel(g, 1.0, .075); s.guns.append((g, gu.flash(g, (.60, 0, 0), 1.0, .32, 6 + q), 0, 9))
            for x in (2.15, .95, -.25, -1.45): s.port(J, x, q, s.beam(2 * x / s.L) * .985, .66)
            for u0, z in ((0, .43),): K = Kit(); K.tube([(u * X, q * (s.beam(u) * .955 + .03), .45 + .42 * max(0, -u) ** 3) for u in np.linspace(-1, 1, 40)], .036, C('#33241a'), 6); K.make(TIMBER, J)      # the wale
        K = Kit(); g_ = random.Random(3); K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .05), 1.05)) for t in np.linspace(-1, 1, 15)] for x in np.linspace(-X + .02, -2.15, 46)], [[C('#80633e') * (.62 if j % 4 == 0 else 1) * g_.uniform(.88, 1.1)] * 15 for j in range(46)], closed=False); K.make(TIMBER, J); box(.05, 1.72, .52, (-2.15, 0, .80), dark, J); box(.03, .34, .40, (-2.12, 0, .77), mat('#1a110b', 1), J)      # the after deck and the cabin door
        for q in (1, -1): [rod((x, q * (s.beam(2 * x / s.L) - .06), s.sheer(2 * x / s.L) - .1), (x, q * (s.beam(2 * x / s.L) - .06), s.sheer(2 * x / s.L) + .24), .024, dark, J, seg=6) for x in (-2.3, -2.9, -3.5, -4.08)]; tube([(x, q * (s.beam(2 * x / s.L) - .06), s.sheer(2 * x / s.L) + .24) for x in np.linspace(-4.1, -2.3, 12)], .026, dark, J)
        box(.62, .50, .10, (1.5, 0, .62), dark, J); [rod((1.24 + .13 * k, -.24, .685), (1.24 + .13 * k, .24, .685), .012, mat('#2a1c12', .9), J, seg=5) for k in range(5)]; box(.40, .34, .26, (-.6, .34, .70), mat('#75543a', .85, noise=.3), J); [ball(.12, mat('#6e3a26', .85, noise=.3, scale=18), J, (-1.0, .42 - .25 * k, .70), seg=12) for k in range(3)]; tube([(.20 + .11 * math.cos(a), -.42 + .11 * math.sin(a), .61 + .006 * a) for a in np.linspace(0, 18, 60)], .020, mat('#8f7a4c', .95), J, seg=5)
        plank(J, (-X - .03, 0, -.3), (-X - .20, 0, 1.40), .06, .40, '#5c3f28', 6)
        if s.MOGUL:
            K = Kit(); [K.tube([(x, q * .62, 1.05), (x, q * .62, 2.42)], .028, C('#7a5a30'), 7) for x in (-3.95, -2.75) for q in (1, -1)]; K.rows([[Vector((x, y, 2.42 + .30 * (1 - (abs(y) / .74) ** 1.6) - .04 * math.sin((x + 4.08) * 2.35))) for y in np.linspace(-.74, .74, 41)] for x in np.linspace(-4.08, -2.62, 30)], [[C('#7c6a48') if e in (0, 1, 28, 29) or a in (0, 1, 39, 40) else C('#6d2a1e') * (.8 if a % 5 == 0 else 1) for a in range(41)] for e in range(30)], closed=False); K.make(CLOTH, J)
        s.flag = pennant(J, (-X + .06, .0, 3.55 if s.MOGUL else 3.0), 1.7, .50); rod((-X + .10, 0, 1.0), (-X + .06, 0, 3.8 if s.MOGUL else 3.25), .030, dark, J, r2=.016); s.top = pennant(J, (.70 + .62, 0, 6.65), 1.5, .26); s.mastj = joint(J)
    def pose(s, anim, i, n, d):
        t = i / n; M, w, k = s.under_way(d, anim, i, n, t); lost = anim == 'die' and i > 1; furl = anim in ('idle', 'attack') and False; before = set(bpy.data.objects); a = s.lateen(s.mastj, .70, 5.6, 6.4, anim in ('idle',), t, 5, z0=.5, rake=6); b = s.lateen(s.mastj, -2.0, 4.1, 4.3, anim in ('idle',), t + .3, 9, z0=.5, rake=5)
        ropes(s.mastj, [(a[0], (x, q * (s.beam(2 * x / s.L) - .03), s.sheer(2 * x / s.L))) for x in (.05, .45, .9) for q in (1, -1)] + [(b[0], (x, q * (s.beam(2 * x / s.L) - .03), s.sheer(2 * x / s.L))) for x in (-2.7, -2.3) for q in (1, -1)] + [(a[0], (s.L / 2 + 2.2, 0, .80)), (b[0], (.2, 0, .6))]); s.loose += [o for o in bpy.data.objects if o not in before and o not in s.loose]
        tt = t * (2 if anim == 'walk' else 1); s.flag(tt, w); s.top(tt + .3, w); s.fire(lambda k_, q, x: anim == 'attack' and (i == 1 if x == 9 else i == 2 + (k_ // 2) % 3))
        if not lost:
            s.helm(M, 2, (-3.55, 0, 1.06)); s.stand(M, 0, [(1.9, .45, .59, 80), (-.9, -.40, .59, 170), (.0, .5, .59, 95)]); s.stand(M, 1, [(3.2, -.2, .59, 10), (.95, -.45, .59, -85), (-1.5, .45, .59, 20)]); s.shooter(M, anim, i, n, [(-2.55, -.45, 1.06, -40), (-2.60, .48, 1.06, 40)])
        s.foam(t, .8 if anim == 'walk' else 0, 1.6); bpy.context.view_layer.update()


class Nawab(Ghurab): PAINT = ('#33424a', '#3b2a1e', '#7c6a48'); MOGUL = True


class English(Ghurab):
    """An English ship of about 1679, of the kind the Company sent before Khanderi: three masts, square sails on two of them, a lateen aft; a high stern with windows, one row of guns. The ensign is plain stripes."""
    L = 11.6; SINK, HEEL = 4.2, 64; PAINT = ('#2a2420', '#8a6a34', '#2a2420', '#8a6a34', '#33291f'); MEN = ('english', 'englishb'); SAIL = '#c9bfa6'
    def beam(s, u): return 1.42 * (1 - (max(0, u - .30) / .70) ** 2.6 * .93) if u > 0 else 1.42 * (1 - .30 * (-u) ** 2.2)
    def sheer(s, u): return 1.62 + (.42 * u ** 2 if u > 0 else 0) + (.55 if u > .62 else .95 if u < -.72 else .50 if u < -.38 else 0)
    def wl(s, u): return s.beam(u) * .90
    def build(s):
        J = s.hullj; X = s.L / 2; s.guns = []; hull(J, s.L, s.beam, s.sheer, keel=-.7, n=13, seed=41, floor=1.18, flat=.6, paint=s.PAINT, tone=.8); transom(J, -X, s.beam(-1), s.sheer(-1), flat=.6, tone=.8); s.crews = [Crew(s.MEN[0]), Crew(s.MEN[1]), Crew(s.MEN[0]), Crew('matchlockman', False)]; dark = mat('#3d2a1c', .8, noise=.3, scale=12); och = mat('#8a6a34', .6, .2, noise=.2)
        for z in (.52, 1.40):
            for q in (1, -1): K = Kit(); K.tube([(u * X, q * (s.beam(u) * (.93 if z < 1 else .995) + .035), z + .30 * u * u) for u in np.linspace(-1, .97, 50)], .045, C('#1f1814'), 6); K.make(TIMBER, J)
        for q in (1, -1):
            for x in (3.3, 2.25, 1.2, .15, -.9, -1.95, -3.0, -4.1): s.port(J, x, q, s.beam(2 * x / s.L) * .97, .98 + .30 * (2 * x / s.L) ** 2, .070, .78, .24)
        K = Kit(); g_ = random.Random(3)
        for a, b, z in ((-X + .03, -.72 * X, 2.18), (-.72 * X, -.38 * X, 1.72), (.62 * X, X - .5, 1.78)): m = int((b - a) * 24); K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .06), z)) for t in np.linspace(-1, 1, 21)] for x in np.linspace(a, b, m)], [[C('#8a6c48') * (.62 if j % 4 == 0 else 1) * g_.uniform(.88, 1.1)] * 21 for j in range(m)], closed=False)
        K.make(TIMBER, J); [box(.05, 2 * s.beam(u) - .1, z1 - z0, (u * X, 0, (z0 + z1) / 2), dark, J) for u, z0, z1 in ((-.72, 1.7, 2.2), (-.38, 1.18, 1.73), (.62, 1.18, 1.79))]; [box(.03, .30, .44, (-.38 * X + .03, y, 1.43), mat('#140d09', 1), J) for y in (-.45, .45)]
        b = s.beam(-1); [box(.03, .22, .30, (-X - .015, y, 1.78), mat('#33505a', .3), J) for y in np.linspace(-.72, .72, 5)]; [box(.04, .035, .34, (-X - .03, y, 1.78), och, J) for y in np.linspace(-.90, .90, 6)]; [box(.05, 1.90, .05, (-X - .03, 0, z), och, J) for z in (1.58, 1.98, 2.30)]; tube([(-X - .03, .95 * math.cos(a), 2.30 + .34 * math.sin(a)) for a in np.linspace(0, math.pi, 20)], .045, och, J); [box(.46, .10, .40, (-X + .30, q * (b + .10), 1.80), dark, J) for q in (1, -1)]; [box(.12, .02, .26, (-X + x, q * (b + .155), 1.82), mat('#33505a', .3), J) for q in (1, -1) for x in (.18, .40)]; [loft([(0, .03, .03), (.05, .09, .09), (.20, .11, .11), (.26, .05, .05), (.32, .01, .01)], mat('#a98a4a', .4, .4), J, loc=(-X - .08, y, 2.62), seg=8) for y in (-.6, 0, .6)]      # windows, side galleries, three lanterns
        plank(J, (-X - .05, 0, -.6), (-X - .10, 0, 1.3), .08, .50, '#3d2a1c', 6); rod((X - .7, 0, 1.75), (X + 2.7, 0, 3.05), .085, dark, J, r2=.045, seg=10); plank(J, (X - .3, 0, 1.30), (X + 1.05, 0, 1.62), .26, .10, '#5a3a24', 3); [tube([(X - .55, q * .42, 1.75), (X + .3, q * .26, 1.55), (X + 1.0, q * .08, 1.72)], .035, och, J) for q in (1, -1)]
        for q in (1, -1): [rod((x, q * (s.beam(2 * x / s.L) - .05), s.sheer(2 * x / s.L) - .1), (x, q * (s.beam(2 * x / s.L) - .05), s.sheer(2 * x / s.L) + .22), .024, dark, J, seg=6) for x in np.linspace(-5.7, -4.25, 5)]; tube([(x, q * (s.beam(2 * x / s.L) - .05), s.sheer(2 * x / s.L) + .22) for x in np.linspace(-5.75, -4.22, 8)], .028, dark, J)
        box(.80, .70, .12, (1.2, 0, 1.24), dark, J); [rod((.86 + .14 * k, -.33, 1.31), (.86 + .14 * k, .33, 1.31), .014, mat('#1c130c', .9), J, seg=5) for k in range(6)]; box(1.5, .42, .24, (-.75, .0, 1.36), mat('#75543a', .85, noise=.3), J); [tube([(q * .0 + 2.4 + .13 * math.cos(a), q * .7 + .13 * math.sin(a), 1.20 + .006 * a) for a in np.linspace(0, 18, 60)], .022, mat('#8f7a4c', .95), J, seg=5) for q in (1, -1)]
        s.flag = pennant(J, (-X + .02, 0, 4.15), 1.9, .85); rod((-X + .10, 0, 2.2), (-X + .02, 0, 4.62), .034, dark, J, r2=.02); s.top = pennant(J, (.1, 0, 9.55), 2.1, .26); s.mastj = joint(J)
    def square(s, J, x, z0, H, spars, t, furl, seed):
        """A mast in two lengths with a round top, and a sail on each spar: (height of the spar, half its length, height of the foot, half the foot)."""
        wood = mat('#6b4a2e', .75, noise=.3, scale=12); w = wood; rod((x, 0, z0), (x, 0, H * .60), .115, w, J, r2=.09, seg=12); rod((x + .07, 0, H * .55), (x + .07, 0, H), .070, w, J, r2=.035, seg=10); loft([(0, .16, .16), (.10, .34, .34), (.14, .36, .36), (.30, .37, .37)], mat('#4c3322', .8, noise=.3), J, loc=(x, 0, H * .57), seg=18); a = R(s.lee * (52 - 42 * s.run)); D_ = Vector((math.sin(a), math.cos(a), 0)); ahead = Vector((math.cos(a), -math.sin(a), 0)); up_ = Vector((0, 0, 1)); L = []
        for k, (h, l, h0, l0) in enumerate(spars):
            c = Vector((x + .14, 0, h)); rod(c - D_ * l, c, .025, w, J, r2=.050, seg=8); rod(c, c + D_ * l, .050, w, J, r2=.025, seg=8); L += [(c + D_ * l * q, Vector((x + .05, 0, h + .75 * (1 if k else .9)))) for q in (1, -1)]
            if furl: n = 24; tube([c + D_ * l * (-.92 + 1.84 * i / n) + ahead * .06 + up_ * (.03 - .015 * math.sin(i * 2)) for i in range(n + 1)], [.05 + .075 * max(0., math.sin(math.pi * i / n)) ** .5 * (1 + .2 * math.sin(i * 2.7)) for i in range(n + 1)], mat('#b8ab8c', .95, noise=.25, scale=20), J, seg=10); continue
            f = lambda u, v, c=c, l=l, h=h, h0=h0, l0=l0: c + D_ * ((u * 2 - 1) * (l * .94 * (1 - v) + l0 * v)) - up_ * ((h - h0) * v - .10 * (h - h0) * v * (1 - (2 * u - 1) ** 2)) + ahead * (.06 + (h - h0) * (.26 + .02 * math.sin(PI2 * t)) * math.sin(math.pi * min(1, v * .86 + .02)) * (1 - .55 * (2 * u - 1) ** 2)); cloth(J, f, 44, 30, s.SAIL, 8, seed=seed + k)
        return Vector((x + .07, 0, H)), Vector((x, 0, H * .58)), L
    def pose(s, anim, i, n, d):
        t = i / n; M, w, k = s.under_way(d, anim, i, n, t); lost = anim == 'die' and i > 1; furl = anim == 'idle'; before = set(bpy.data.objects); J = s.mastj; X = s.L / 2; R_ = []
        m = s.square(J, .1, 1.2, 9.3, ((5.0, 2.15, 2.25, 2.0), (7.9, 1.45, 5.25, 2.0)), t, furl, 3); f = s.square(J, 3.85, 1.7, 8.1, ((4.6, 1.8, 2.65, 1.65), (7.0, 1.2, 4.8, 1.7)), t + .3, furl, 13); z = s.lateen(J, -3.9, 4.2, 4.4, furl, t, 21, z0=1.8, rake=0)
        for (top, mid, L), x in ((m, .1), (f, 3.85)):
            R_ += L + [(top, mid + Vector((0, q * .34, .1))) for q in (1, -1)]
            for q in (1, -1):
                feet = [Vector((x - .75 + .28 * j, q * (s.beam(2 * (x - .75 + .28 * j) / s.L) + .02), s.sheer(2 * (x - .75 + .28 * j) / s.L))) for j in range(5)]; hi = mid + Vector((0, q * .30, 0)); R_ += [(p, hi) for p in feet]; R_ += [(feet[0].lerp(hi, v), feet[4].lerp(hi, v)) for v in np.linspace(.08, .92, 13)]
        R_ += [(m[0], f[1]), (f[0], (X + 2.6, 0, 3.0)), (f[1], (X + 1.4, 0, 2.55)), (m[1], (3.7, 0, 1.9)), (z[0], (.1, 0, 5.2))]; ropes(J, R_, .013); s.loose += [o for o in bpy.data.objects if o not in before and o not in s.loose]
        tt = t * (2 if anim == 'walk' else 1); s.flag(tt, w); s.top(tt + .4, w); s.fire(lambda k_, q, x: anim == 'attack' and i == 1 + (k_ % 8) * 4 // 8)
        if not lost:
            s.helm(M, 2, (-3.3, 0, 1.73)); s.stand(M, 0, [(1.9, .75, 1.19, 80), (-.6, -.75, 1.19, 170), (4.2, .3, 1.79, 15), (-4.9, .5, 2.19, 60)]); s.stand(M, 1, [(2.7, -.6, 1.19, -60), (.6, .85, 1.19, 90), (-1.6, -.8, 1.19, -95), (-4.6, -.6, 2.19, -30)])
        s.foam(t, .7 if anim == 'walk' else 0, 2.); bpy.context.view_layer.update()


class Dutch(English):
    """A ship of the Dutch company, as lay off Colachel in 1741: the sister of the English one, shorter and fuller in the bows, the upper works green over ochre, sails of browner cloth. The ensign is plain stripes."""
    L = 10.4; PAINT = ('#2f4a3a', '#8a6a34', '#2f4a3a', '#2a2420', '#33291f'); MEN = ('dutch', 'dutchb'); SAIL = '#b9a888'
    def beam(s, u): return 1.46 * (1 - (max(0, u - .46) / .54) ** 3.0 * .90) if u > 0 else 1.46 * (1 - .34 * (-u) ** 2.2)


class Chola(Galbat):
    """A sea-going ship of the Coromandel coast in the time of the Cholas (kalam). Nothing of their ships is left in pictures: ours has what is known of the coast before and after them:
    planks sewn with coir and no iron, both ends alike and high, no deck but a stage at each end, two masts with tall square sails (coins of the coast, the painting at Ajanta), an oar on each quarter to steer, archers and no guns."""
    L = 8.0; ROWS = [1.55, .95, -.55, -1.15, -1.75]; SINK, HEEL = 2.0, 52; SHOT = 'archer'
    def beam(s, u): return .92 * max(0., 1 - abs(u) ** 2.5) ** .70 + .05
    def sheer(s, u): return .74 + .78 * abs(u) ** 3.2
    def wl(s, u): return s.beam(u) * .84
    def build(s): s.crews = [Crew('paddler'), Crew('paddlerb'), Crew('steerer'), Crew('archer', False)]; s.fit(); s.oars = [[s.oar(s.hullj) for _ in s.ROWS] for _ in (1, -1)]
    def fit(s, flag=True):
        """The hull and all that is fast to it (also for the ship drawn up on the sand: tools/blender/coast.py)."""
        J = s.hullj; X = s.L / 2; s.guns = []; keel = -.45; s.shell = hull(J, s.L, s.beam, s.sheer, keel=keel, n=8, seed=51, floor=.30, paint=('#5a2418',), tone=.92); s.lining = hull.inner; dark = mat('#4c3322', .8, noise=.3, scale=12)
        K = Kit(); n = 8      # the seams: coir cord over a wadding, light against the oiled planks
        for q in (1, -1):
            for k in (3, 4, 5, 6, 7):
                e = k / n; a = e * math.pi / 2; pts = [(u * X, q * (s.beam(u) * math.sin(a) ** .75 + .036), keel * (1 - abs(u) ** 6) + (s.sheer(u) - keel * (1 - abs(u) ** 6)) * (1 - math.cos(a))) for u in np.linspace(-.97, .97, 150)]
                [K.tube(pts[j:j + 2], .014, C('#c4ae78') * (.8 + .3 * (j % 4 == 0)), 4) for j in range(0, 148, 2)]
        s.seams = K.make(CLOTH, J)
        for q in (1, -1):      # stem and stern alike: a high post that curls a little inboard
            tube([(q * (X - .25), 0, s.sheer(.93) - .30), (q * (X + .02), 0, s.sheer(1) - .02), (q * (X + .10), 0, s.sheer(1) + .42), (q * (X + .02), 0, s.sheer(1) + .78), (q * (X - .10), 0, s.sheer(1) + .92)], [.085, .080, .066, .050, .034], mat('#5a3a24', .75, noise=.3, scale=14), J, seg=10); ball(.062, mat('#86622a', .55, .3), J, (q * (X - .13), 0, s.sheer(1) + .95), seg=10)
        K = Kit(); g = random.Random(5)      # a stage of split bamboo at each end, the hold open between them
        for a, b, m, z in ((2.25, 3.62, 30, .92), (-3.62, -2.35, 28, .98)): K.rows([[Vector((x, t * (s.beam(2 * x / s.L) - .05), z)) for t in np.linspace(-1, 1, 11)] for x in np.linspace(a, b, m)], [[C('#a88a58') * (.66 if j % 2 else 1.05) * g.uniform(.9, 1.1)] * 11 for j in range(m)], closed=False)
        K.make(TIMBER, J); [box(.05, 2 * s.beam(2 * x / s.L) - .10, .62, (x, 0, z - .31), dark, J) for x, z in ((2.25, .92), (-2.35, .98))]
        for x in s.ROWS: plank(J, (x, -s.beam(2 * x / s.L) + .03, .58), (x, s.beam(2 * x / s.L) - .03, .58), .18, .05, '#7a5636', int(x * 9))
        for x in (.25, -2.30, 2.20): plank(J, (x, -s.beam(2 * x / s.L) - .10, s.sheer(2 * x / s.L) + .02), (x, s.beam(2 * x / s.L) + .10, s.sheer(2 * x / s.L) + .02), .14, .09, '#5c3f28', int(x * 7))      # beams that come through the sides
        s.mastj = joint(J)
        for q in (1, -1):      # the two oars that steer, lashed to the quarters
            o = paddle(J, 2.9); a = Vector((-2.55, q * (s.beam(-.64) + .10), 1.30)); b = Vector((-3.75, q * (s.beam(-.9) + .42), -.55)); o.matrix_basis = Matrix.Translation(a) @ (b - a).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        for x, y, r in ((.75, .42, .17), (.80, -.30, .15), (.42, .05, .16), (-.20, .40, .14)): loft([(0, r * .5, r * .5), (r * .7, r, r), (r * 1.4, r * .8, r * .8), (r * 1.7, r * .42, r * .42), (r * 1.9, r * .58, r * .58)], mat('#8a452a', .8, noise=.25, scale=18), J, loc=(x, y, .30), seg=14)      # jars of water and oil
        for x, y, a in ((-.05, -.36, 10), (.30, -.42, -14)): box(.42, .30, .26, (x, y, .45), mat('#9a8050', .95, noise=.3, scale=30), J, (0, 0, a), .03)
        if flag: s.flag = pennant(J, (-X + .25, 0, 3.10), 1.5, .44); rod((-X + .30, 0, 1.0), (-X + .25, 0, 3.34), .028, dark, J, r2=.016)
    def sail(s, J, x, h, half, z0, t, furl, seed):
        """A pole mast and one tall sail of matting on a yard."""
        wood = mat('#6b4a2e', .75, noise=.3, scale=12); top = Vector((x, 0, z0 + h)); rod((x, 0, z0), top, .085, wood, J, r2=.050, seg=12); a = R(s.lee * (52 - 42 * s.run)); D_ = Vector((math.sin(a), math.cos(a), 0)); ahead = Vector((math.cos(a), -math.sin(a), 0)); up_ = Vector((0, 0, 1)); c = top - up_ * .30 + ahead * .09
        rod(c - D_ * half, c, .026, wood, J, r2=.046, seg=8); rod(c, c + D_ * half, .046, wood, J, r2=.026, seg=8); foot = z0 + .95; drop = c.z - foot
        if furl: n = 24; tube([c + D_ * half * (-.92 + 1.84 * i / n) + ahead * .06 - up_ * (.06 + .015 * math.sin(i * 2)) for i in range(n + 1)], [.05 + .07 * max(0., math.sin(math.pi * i / n)) ** .5 * (1 + .2 * math.sin(i * 2.7)) for i in range(n + 1)], mat('#a8935e', .95, noise=.25, scale=20), J, seg=10)
        else:
            f = lambda u, v: c + D_ * ((u * 2 - 1) * half * (.95 - .04 * v)) - up_ * (drop * v - .06 * drop * v * (1 - (2 * u - 1) ** 2)) + ahead * (.06 + drop * (.17 + .015 * math.sin(PI2 * t)) * math.sin(math.pi * min(1, v * .9 + .02)) * (1 - .5 * (2 * u - 1) ** 2))
            cloth(J, f, 36, 40, '#b3a27a', 11, edge='#7c6638', band='#46506c', seed=seed); rod(f(0, 1), f(1, 1), .030, wood, J, seg=6)
        return top, c, [(c + D_ * half * q, Vector((x - 1.5, q * .5, z0 + .5))) for q in (1, -1)]
    def pose(s, anim, i, n, d):
        t = i / n; M, w, k = s.under_way(d, anim, i, n, t); lost = anim == 'die' and i > 1; go = anim == 'walk'; furl = anim == 'idle'; before = set(bpy.data.objects); a = s.sail(s.mastj, .95, 4.7, 1.25, .3, t, furl, 3); b = s.sail(s.mastj, -1.55 + .9, 3.7, 1.0, .3, t + .3, furl, 9) if False else s.sail(s.mastj, -2.05, 3.6, 1.0, .9, t + .3, furl, 9)
        ropes(s.mastj, [(m[0], (x + e, q * (s.beam(2 * (x + e) / s.L) - .03), s.sheer(2 * (x + e) / s.L))) for m, x in ((a, .95), (b, -2.05)) for e in (-.3, .45) for q in (1, -1)] + a[2] + b[2] + [(a[0], (s.L / 2 - .1, 0, s.sheer(1) + .3)), (b[0], (.9, 0, 3.4))], .010); s.loose += [o for o in bpy.data.objects if o not in before and o not in s.loose]
        s.flag(t * (2 if go else 1), w + Vector((-.45 if go else 0, 0, 0)))
        if not lost:
            s.rowers(M, t if go else None, t); s.helm(M, 2, (-2.85, 0, .99)); s.shooter(M, anim, i, n, [(2.75, .22, .93, 0), (3.15, -.20, .93, 0), (-3.2, .05, .99, 0)])
        else: [setattr(o, 'hide_render', True) for r_ in s.oars for g in r_ for o in g.children]
        s.foam(t, 1 if go else 0, 1.5); bpy.context.view_layer.update()


BOATS = dict(boatwake=Wake, boatwake_big=BigWake, bachari_laden=Laden, flotsam=Flotsam, watersplash=Splash, dutchship=Dutch, cholaship=Chola, bachari=Bachari, rivferry=Ferry, swimmer=Swimmer, kosa=Kosa, galbat=Galbat, ghurab=Ghurab, rivghurab=Nawab, englishship=English)
px.SETS['bachari'] = px.SETS['kosa'] = [('idle', 4, '', None), ('walk', 8, '', None), ('attack', 8, '', None), ('die', 8, '', None)]; px.SETS['swimmer'] = [('walk', 8, '', None), ('idle', 4, '', None), ('land', 6, '', None)]; px.SETS['flotsam'] = [('idle', 4, '', None)]; px.SETS['bachari_laden'] = [('idle', 4, '', None), ('walk', 8, '', None)]; px.SETS['watersplash'] = [('attack', 8, '', None)]; px.SETS['rivferry'] = [('idle', 4, '', None), ('walk', 8, '', None)]; px.SETS['galbat'] = [('idle', 4, '', None), ('walk', 8, '', None), ('attack', 6, '', None), ('die', 8, '', None)]
px.SETS['boatwake'] = px.SETS['boatwake_big'] = [('walk', 6, '', None)]
for k_ in ('bachari', 'kosa', 'galbat'): BOATS[k_ + '_h'] = half(BOATS[k_]); px.SETS[k_ + '_h'] = [('idle', 4, '', None), ('walk', 8, '', None)]      # the sixteen directions of the three boats most used
px.SETS['cholaship'] = [('idle', 2, '', None), ('walk', 8, '', None), ('attack', 6, '', None), ('die', 8, '', None)]
px.SETS['ghurab'] = px.SETS['rivghurab'] = px.SETS['englishship'] = px.SETS['dutchship'] = [('idle', 2, '', None), ('walk', 4, '', None), ('attack', 6, '', None), ('die', 8, '', None)]
TEST = dict(boatwake='0,3', boatwake_big='0,3', bachari_h='0,4', kosa_h='0,4', galbat_h='0,4', bachari_laden='0,6', flotsam='0,1,2,3', watersplash='1,3,5,7', cholaship='0,2,12,21', dutchship='0,2', bachari='0,6,14,23', rivferry='0,6', swimmer='8,10,12,15,17', kosa='0,8', galbat='0,6', ghurab='0,2', rivghurab='0,2', englishship='0,2'); FRAME = dict(boatwake=(460, 300, 230, 160), boatwake_big=(570, 360, 285, 190), bachari_laden=(420, 330, 210, 215), flotsam=(260, 180, 130, 100), watersplash=(240, 260, 120, 190), cholaship=(760, 640, 380, 440), dutchship=(1120, 860, 560, 610), bachari=(420, 330, 210, 215), rivferry=(330, 290, 165, 185), swimmer=(120, 100, 60, 60), kosa=(420, 330, 210, 215), galbat=(540, 460, 270, 310), ghurab=(760, 640, 380, 440), rivghurab=(760, 640, 380, 440), englishship=(1120, 860, 560, 610))
for k_ in ('bachari', 'kosa', 'galbat'): FRAME[k_ + '_h'] = FRAME[k_]; TEST[k_ + '_h'] = '0,6'
LIGHT = dict(galbat={'idle': [0, 2], 'attack': [0, 1, 2, 4], 'die': [0, 2, 4, 6, 7]}, galbat_h={'idle': [0], 'walk': [0, 2, 4, 6]}, bachari_h={'idle': [0, 2]}, kosa_h={'idle': [0, 2]}, ghurab={'die': [0, 2, 4, 6, 7]}, rivghurab={'die': [0, 2, 4, 6, 7]})      # what a boat can do without (COARSE=2 packs)
if __name__ == '__main__':
    kind = JOB[1] if JOB[0] in ('sheet', 'fx') else JOB[0]; px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = BOATS[kind]; px.SIZE = .75; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAME[kind])
    if JOB[0] == 'fx': px.SIZE = 1.; effects(OUT, kind)      # python3 tools/blender/boats.py <dir> fx:boatwake | fx:watersplash | fx:flotsam
    elif JOB[0] == 'sheet' and os.environ.get('COARSE'): light(kind, float(os.environ['COARSE']), LIGHT.get(kind, {}))      # COARSE=2 python3 tools/blender/boats.py <dir> sheet:<boat>
    elif JOB[0] == 'sheet': px.assemble(kind)
    else:
        if len(JOB) > 2: os.environ.setdefault('FR', TEST[kind])
        px.render_dir(kind, int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
