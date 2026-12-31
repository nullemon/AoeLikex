"""The army of scenes 4 and 5 of "The Drum": riders at the gallop, elephants at a fast walk, spearmen who run. Bodies, clothes and gaits are those of tools/blender/opening_*.py; here they
get other places, other speeds and warm colours (red, saffron, ochre, white: ours), no flags and no dust. What takes long is worked out once and kept in HERO_TMP."""
import sys, os, math, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
TMP = os.path.abspath(os.environ.get('HERO_TMP') or os.path.join(tempfile.gettempdir(), 'drum45')); os.makedirs(TMP, exist_ok=True)
_a = sys.argv; sys.argv = ['opening_film.py', 'lib', TMP, '-', '-']; sys.path.insert(0, os.path.join(ROOT, 'tools', 'blender'))
import numpy as np
import opening_film as OF, opening_army as OA, opening_land as LA, opening_dress as OD, opening_cloth as OC, opening_horse as HO, opening_elephant as EL
sys.argv = _a; os.makedirs(OF.CAST, exist_ok=True); V3, R = EL.V3, EL.R
flat = lambda x, y: 0.
PEAK = [0]
def stats(bpy):
    """what Cycles itself says that it holds: this must fit on the card"""
    if bpy.app.handlers.render_stats: return
    import re
    def on(*a):
        for q in a:
            m = re.search(r'Mem: *([\d.,]+) ?([MG])', q) if isinstance(q, str) else None
            if m: PEAK[0] = max(PEAK[0], round(float(m[1].replace(',', '')) * (1024 if m[2] == 'G' else 1)))
    bpy.app.handlers.render_stats.append(on)
class Memory:
    """The points of the next picture are needed again when that picture is drawn: kept, so that a film takes half the time."""
    def __init__(s, f): s.f, s.k = f, {}
    def __call__(s, k):
        if k not in s.k: s.k = {q: v for q, v in s.k.items() if q == k - 1}; s.k[k] = s.f(k)
        return s.k[k]
def ahead(troupes, k):
    """all of them at once, each on its own core: the points of this picture and of the next"""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(min(len(troupes) or 1, os.cpu_count() or 4)) as p: list(p.map(lambda T: (T.e.at(k), T.e.at(k + 1)), troupes))
_troupe = LA.Troupe.__init__
def _init(s, member, M, name='man'): _troupe(s, member, M, name); member.at = Memory(member.at)
LA.Troupe.__init__ = _init


def warm(bpy, tint):
    """the morning's own colour laid over the clear sky"""
    t = bpy.context.scene.world.node_tree; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); l = b.inputs[0].links[0].from_socket; m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(g.outputs[0], x.inputs[0]); t.links.new(x.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = 0., .75; e[0].color, e[1].color = (*tint[0], 1), (*tint[1], 1); t.links.new(l, m.inputs[6]); t.links.new(r.outputs[0], m.inputs[7]); t.links.new(m.outputs[2], b.inputs[0])


class Fast(EL.Walk):
    """The quickest walk of an elephant: long steps, every foot carries for little more than half of the time (Hutchinson 2006), still never a moment without a foot on the ground."""
    DUTY = .54
    def foot(s, leg, t):
        fore = leg[0] == 'F'; sd = 1 if leg[1] == 'L' else -1; rest = (EL.FORE if fore else EL.HIND)[3]; duty = s.DUTY + (.01 if fore else -.01); p = (t - s.t0) / s.T - EL.LAND[leg]; n = math.floor(p); u = p - n; ahead = .47 if fore else .49; k = {'HL': 0, 'FL': 1, 'HR': 2, 'FR': 3}[leg]; smooth = EL.smooth
        def spot(m): j = s.jit[m % 64, k]; X = s.x0 + rest[0] + (m + EL.LAND[leg]) * s.L + ahead * duty * s.L + .035 * j; Y = sd * (rest[1] - .055) + .02 * s.jit[(m * 7 + 3) % 64, k]; return V3(X, Y, s.ground(X, Y))
        toe, heel = .165, -.145; a = spot(n); e_ = 34 if fore else 26
        if u < duty: w = u / duty; pitch = -8 * (1 - smooth(w / .08)) + e_ * smooth((w - .72) / .28) ** 1.3; load = smooth(w / .14) * (1 - smooth((w - .80) / .20)); base, lift, sw = a, 0., -1
        else:
            w = (u - duty) / (1 - duty); b = spot(n + 1); q = smooth(w ** .92 * .97 + .03 * w); base = a + (b - a) * q; lift = (.12 if fore else .09) * math.sin(math.pi * w ** .85) ** 1.3; load = 0.; sw = w; top = 52 if fore else 34; pitch = e_ + (top - e_) * smooth(w / .38) if w < .38 else top + (-8 - top) * smooth((w - .38) / .58)
        c, d = math.cos(R(pitch)), math.sin(R(pitch)); low = toe if pitch > 0 else heel; g = lambda x: V3(x * c, 0, -x * d); c_ = base + V3(low, 0, 0) - g(low) + V3(0, 0, lift)
        if u >= duty: h = .58 if fore else .30; off = lambda an, lo_: lo_ - lo_ * math.cos(R(an)) + h * math.sin(R(an)); x0, x1 = a[0] + off(e_, toe), b[0] + off(-8, heel); c_[0] = x0 + (x1 - x0) * q - h * math.sin(R(pitch))
        return c_, pitch, load, sw


def bull(name, walk, n, seed, wind, t0=0., kind=EL.Bull, warm=3.):
    """A war elephant that has gone through its n pictures: kept as HERO_TMP/<name>.npz"""
    b = kind(walk, .02, OF.CAST, EL.Dress(), OC.Wind(wind, .35, seed), seed); f = os.path.join(TMP, name + '.npz')
    if not os.path.exists(f):
        rec = OF.ears_clear(b, b.run(t0, n + 1, 24, warm=warm)); np.savez_compressed(f + '.part.npz', t=[r['t'] for r in rec], B=np.array([r['B'] for r in rec]), load=np.array([[r['load'][k] for k in EL.LAND] for r in rec]), ears=np.array([r['ears'] for r in rec], np.float32), tail=np.array([r['tail'] for r in rec]), dress=np.array([r['dress'] for r in rec], np.float32), J=np.array(b.J)); os.replace(f + '.part.npz', f)
    D = np.load(f); D = {k: D[k] for k in D.files}; b.rec = [dict(t=float(D['t'][k]), B=D['B'][k].astype(float), load=dict(zip(EL.LAND, D['load'][k])), ears=list(D['ears'][k].astype(float)), tail=D['tail'][k].astype(float), dress=D['dress'][k].astype(float)) for k in range(len(D['t']))]; return b


class Shown:
    """One elephant with its crew in the scene: at(k, place) sets picture k; all of it hangs on one empty, so that several elephants can stand anywhere."""
    def __init__(s, b, M, seed, crew=True, fine=.0085, near=True):
        import bpy
        rug, art = os.path.join(OF.CAST, 'rug.png'), os.path.join(OF.CAST, 'brow.png')
        if not os.path.exists(rug): OF.rug_art(rug)
        if not os.path.exists(art): OF.brow_art(art)
        d = b.dress; d.c = None; d.state = lambda: b.rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, d.nu), np.linspace(0, 1, d.nv), indexing='ij'); d.uv = np.stack([u.ravel(), w.ravel()], 1); old = set(bpy.data.objects); s.b = b; s.T = OF.Tusker(b, rug, art); s.crew = LA.Troupe(OA.Howdah([r['B'] for r in b.rec], b.J, seed, dress=fine), M, 'crew%d' % seed) if crew else None
        s.e = bpy.data.objects.new('elephant%d' % seed, None); bpy.context.scene.collection.objects.link(s.e); s.ob = [o for o in bpy.data.objects if o not in old and o is not s.e]
        for o in s.ob:
            o.parent = s.e
            if not near: [o.modifiers.remove(m) for m in list(o.modifiers) if m.type == 'SUBSURF']      # each hide drawn twice as fine costs 2 GB on the card
    def to(s, k): s.T.to(s.b.rec[k], s.b.rec[k + 1]); s.crew and s.crew.to(k)


def rider(seed, x, y, T, v, ph, lead, way, man, dress, n, t0=0., fine=.009, lance=True, ground=flat):
    """A rider whose horse stands at x, y at the moment t0; mane and tail have flown for n pictures (kept)."""
    f = os.path.join(TMP, 'rider_%d_%g_%g_%d.npz' % (seed, T * 1000, ph * 100, n)); kept = np.load(f)['hair'].astype(float) if os.path.exists(f) else None
    q = OA.Rider(seed, x - v * ph * T, y, T, v * T, t0=-ph * T, cache=OF.CAST, n=n, wind=OC.Wind((-1., .5, 0), .35, 40 + seed), lance=lance, kept=None if kept is None else kept + [x, y, 0], ground=ground, lead=lead, horse=way, man=man, dress=(dress, fine) if fine else None)
    if kept is None: np.savez_compressed(f + '.part.npz', hair=(np.array([np.concatenate(h) for h in q.hair]) - [x, y, 0]).astype(np.float32)); os.replace(f + '.part.npz', f)
    return q
