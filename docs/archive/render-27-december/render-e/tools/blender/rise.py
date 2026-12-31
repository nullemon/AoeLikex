"""How a building goes up: the opposite of ruin.py. Every stage is made of the finished model itself (its plinth, posts, bricks, blocks,
roof surfaces) plus what a building site has and a finished house has not: pegs and cords, heaps of material, raw walls, lashed bamboo
scaffolding, ladders, ramps, rafters. Nothing is drawn by hand for a single house; SPEC only corrects what the general rules get wrong.

    python3 tools/blender/rise.py <outdir> <name>       writes <name>_rise.png, .json and an enlarged <name>_rise_view.png  (STAGE=1,3: only those)
    python3 tools/blender/kit.py <outdir> install       copies them into the game: manifest group "rises"

Stages: 1 the plot, pegged out with cords, material brought up; 2 plinth, posts and the first courses; 3 walls half up, scaffolding;
4 walls up, roof timbers, the first third of the roof laid. The two wonders have six. The finished building is the usual picture.
How each age built (sources in docs/eras.md): 1 posts, wattle daubed with mud or sun-dried brick, bamboo rafters and thatch laid from the
eaves up; 2 burnt brick in level courses raised from the corners, bamboo scaffolds tied with cord, tiles on battens; 3 squared stone laid dry,
dragged up ramps of earth on rollers, roofs of slabs.
"""
import sys, os
from kit import *
from core import OUT, WHAT, SPR, TMP
import core as pa, kit
from ruin import islands
import houses as D, bld_hall as H, bld_military as M, bld_animals as A, age2 as T2, age3 as T3, walls as W, wonders as O, age4 as T4
import hallcourt as HC

THINGS = {**HC.THINGS, 'house': dict(fn=D.house, size=2, up=170, side=120), 'house2': dict(fn=D.house2, size=2, up=170, side=110), 'house3': dict(fn=D.house3, size=2, up=170, side=130),
          'town': dict(fn=H.town, size=H.HALLTILES, up=260, side=300, colours=88), 'tower': dict(fn=H.tower, size=2, up=240, side=230), 'barracks': dict(fn=M.barracks, size=3, up=200), 'range': dict(fn=M.archery, size=3, up=180),
          'storehouse': dict(fn=M.storehouse, size=2, up=180), 'stable': dict(fn=A.stable, size=3, up=200), 'elephantpen': dict(fn=A.elephantpen, size=4, up=240), **T2.THINGS, **T3.THINGS, **W.THINGS, **O.THINGS, **T4.THINGS}
if '_a4' in WHAT:
    import age4_war as T5
    THINGS.update(T5.THINGS)
if WHAT.startswith('market'):
    import bazaar as BZ
    THINGS.update(BZ.THINGS)
if WHAT.startswith('lookout'):
    import lookout as LK
    THINGS.update(LK.THINGS)
if WHAT.startswith('vidya'):      # the seat of learning (vidya.py)
    import vidya as VD
    THINGS.update(VD.THINGS)
if WHAT.startswith('mill'):      # the mill with its quern and its granary (mill.py)
    import mill as ML
    THINGS.update(ML.THINGS)
if WHAT.startswith('siegeyard'):      # where engines and guns are made (siegeyard.py)
    import siegeyard as SG
    THINGS.update(SG.THINGS)
AGE_OF = lambda n: 3 if '_a3' in n or '_a4' in n else 2 if '_a2' in n else 1
AGEN = AGE_OF(WHAT); A3 = '_a3' in WHAT

CUR, INST = [None], []      # Age III: which single wall, roof, dome ... a piece belongs to, and how that one was called
# ------------------------------------------------------------------ who made which piece: the chain of helper functions, for every object and every block
CHAIN = {}
def chain():
    f, k = sys._getframe(2), []
    while f and f.f_code.co_name != 'build_model': k.append(f.f_code); f = f.f_back
    k = tuple(k)
    if k not in CHAIN: CHAIN[k] = ' '.join(c.co_name for c in k if c.co_name[0] != '<') + ' ' + ' '.join({os.path.basename(c.co_filename)[:-3] for c in k} & {'horse', 'elephant'})
    return CHAIN[k] + (' @%d' % CUR[0] if CUR[0] is not None else '')


class Noted(list):
    """Vertex list that remembers which helper added each vertex."""
    def __init__(s): super().__init__(); s.who = []
    def note(s): s.who += [chain_of()] * (len(s) - len(s.who))
    def append(s, x): super().append(x); s.who.append(chain())
    def extend(s, x): super().extend(x); s.who += [chain()] * (len(s) - len(s.who))
    def __iadd__(s, x): super().extend(x); s.who += [chain()] * (len(s) - len(s.who)); return s
    def __delitem__(s, k): super().__delitem__(k); del s.who[k]


TAG, ROOFS, LAST = {}, [], [None]
def spy():
    init = H.Blocks.__init__
    def new(self): init(self); self.v = Noted()
    H.Blocks.__init__ = new; done = H.Blocks.done
    def fin(self, m=None): o = done(self, m); TAG[o.name] = list(getattr(self.v, 'who', [])) or 'blocks'; return o
    H.Blocks.done = fin; link = pa.link
    def tagged(o, *a, **k):
        r = link(o, *a, **k)
        if o.type == 'MESH': TAG[o.name] = chain()
        return r
    pa.link = tagged
    def roof(mod, name, par):
        f = getattr(mod, name)
        def g(at, *a, **k):
            n = len(bpy.data.objects); r = f(at, *a, **k); p = k.get('parent', a[1] if par and len(a) > 1 else None); ROOFS.append([at, p, r, k.get('closed', None)]); return r
        g.__name__ = name; setattr(mod, name, g)
    roof(D, 'thatch', False); roof(M, 'straw', False); roof(H, 'straw', True); roof(T2, 'tiles', True)
    th = A.thatch
    def g(cx, cy, z0, ex, ey, z1, tx, ty=0., *a, **k):
        r = th(cx, cy, z0, ex, ey, z1, tx, ty, *a, **k); at = D.hip(cx, cy, ex, ey, tx, z0, z1, .05, 5); ROOFS.append([at, None, r, True]); return r
    A.thatch = g
    if WHAT in L3: spy3()


def spy3():
    """Age III is built wall by wall and roof by roof, so every one of these gets a number and its measures are kept."""
    import inspect
    def wrap(own, name):
        f = getattr(own, name); sig = inspect.signature(f)
        def g(*a, **k):
            if CUR[0] is not None: return f(*a, **k)
            b = sig.bind(*a, **k); b.apply_defaults(); CUR[0] = len(INST); INST.append((name, dict(b.arguments)))
            try: return f(*a, **k)
            finally: CUR[0] = None
        g.__name__ = name; setattr(own, name, g)
    wrap(T3.Stone, 'wall'); [wrap(T3, n) for n in 'shell slabs barrel tiers dome pavilion'.split()]


def build_model(t): t['fn']()


# ------------------------------------------------------------------ the finished model, taken to pieces
LATE = set('pot jar flag pennant banner cloth basket sack heap cot creeper logs quern mat_on_ground spear spear_rack dummy target trestle bow arrow shield hay litter trough lamp awning peacock elephant horse finial bud swags '
           'planks lattice weave wisps lion_pillar small_stupa disc stakes'.split())
ROOFT = set('straw thatch tiles ridge crest batten hood tiers slabs dome barrel pavilion merlons kudu wingroof'.split())      # wingroof: the stone roofs of the wings and the stone gate head of the Royal Hall's court (hallcourt.py)
FRAMET = set('vault canopy hip'.split())
PLAST = set('plaster shell'.split())
FLOOR = set('ground earth yard kerb pave flat pebbles'.split())
if '_a4' in WHAT: LATE |= set('garden cypress basin channel chute hanging scales vat wares wet_cloth grainbin'.split()); ROOFT |= set('chhatri bangla parapet eaves8'.split())
if '_a4' in WHAT: LATE |= set('drums saddle howdah gunrack matchlock keg board nag spiked_leaf'.split()); ROOFT |= set('chhajja kangura roundmerl'.split())
if WHAT.startswith('market'): LATE |= set('heap_of spices rolls folded vessel brassware crockery fruit bale scales changer rug sunshade leafshade shade cart dairy curtain basin'.split())
if WHAT.startswith('vidya'): LATE |= set('scholar circle_of leaves bookstand bookpile sandboard herbs mortar butt bowrack gnomon waterclock globe rug shade curtain basin takhti'.split()); FLOOR |= {'shade_tree'}
if WHAT.startswith('mill'): LATE |= set('quern miller millers heap sheaf tray kothi spill scoop sack rug hanging'.split()); ROOFT |= {'lean'}
if WHAT.startswith('siegeyard'): LATE |= {'work'}      # the engine, the stores and the forge come when the roof stands
DARKC = {'#1d120b', '#2a1c12', '#33241a', '#2a1d12'}


MIRROR = np.array([[0, -1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])


class Parts:
    def __init__(s, ground):
        bpy.context.view_layer.update(); s.P = []; col = {m.name: k[0] for k, m in pa.MATS.items()}; roofs = {}
        for i, r in enumerate(ROOFS):
            if r[2] is not None and hasattr(r[2], 'name'): roofs[r[2].name] = i
        s.roofs = [(r[0], (MIRROR if '_y' in WHAT else np.eye(4)) @ (np.array(r[1].matrix_world) if r[1] else np.eye(4)), r[3]) for r in ROOFS]
        for o in [o for o in bpy.data.objects if o.type == 'MESH' and o != ground and len(o.data.vertices)]:
            me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            F = [tuple(f.vertices) for f in me.polygons]; lab = islands(len(v), F); k = lab.max() + 1; lo, hi = np.full((k, 3), 9e9), np.full((k, 3), -9e9); np.minimum.at(lo, lab, v); np.maximum.at(hi, lab, v)
            first = np.zeros(k, int); first[lab[::-1]] = np.arange(len(v))[::-1]; w = TAG.get(o.name, ''); tag = [w[first[i]] if i < k and isinstance(w, list) else w for i in range(k)]; mn_ = me.materials[0].name if me.materials else ''
            cols = None
            if me.color_attributes: cols = np.empty(len(v) * 4, np.float32); me.color_attributes[0].data.foreach_get('color', cols); cols = cols.reshape(-1, 4)
            cl = [s.kind(set(t.split()), lo[i], hi[i], col.get(mn_, ''), int((lab == i).sum()) if k < 40 else 8) for i, t in enumerate(tag)]
            s.P.append(dict(v=v, F=F, lab=lab, lo=lo, hi=hi, cl=np.array(cl), mat=me.materials[0], cols=cols, smooth=bool(me.polygons[0].use_smooth) if len(me.polygons) else False, roof=roofs.get(o.name), col=col.get(mn_, ''), tag=tag, fc=lab[[f[0] for f in F]] if F else np.zeros(0, int)))
            bpy.data.objects.remove(o)
        for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
        s.cores = [(p['lo'][i], p['hi'][i], p['tag'][i], p['col']) for p in s.P for i in np.where(p['cl'] == 'core')[0]]; s.dark = [(p['lo'][i], p['hi'][i]) for p in s.P for i in np.where(p['cl'] == 'dark')[0]]
        for i, p in enumerate(s.P): p['n'] = i
        s.top = max(p['hi'][:, 2].max() for p in s.P)

    def kind(s, t, lo, hi, col, n):
        e = hi - lo
        if 'game_tree' in t: return 'floor'      # the living tree of the Vidyapitha (vidya.py) stands there from the first day to the last
        if t & LATE: return 'late'
        if t & PLAST or ('wall' in t and WHAT in ('barracks', 'range', 'storehouse') and n > 8): return 'skin'
        if t & ROOFT: return 'roof'
        if n in (8, 80, 82) and min(e[0], e[1]) > .42 and e[2] > .30 and 'mesh' in t: return 'core'      # the dark block inside every wall
        if col in DARKC and e[2] > .1: return 'dark'
        if t & FRAMET: return 'gable'
        if hi[2] < .075 or (t & FLOOR and hi[2] < .3): return 'floor'
        return 'body'

    def show(s, keep, face=None, top=None):
        """keep(p) -> mask of the pieces that stay; top(p, vertices) -> height nothing may pass (walls and posts that are still growing); face(p) -> mask of faces."""
        out = []
        for p in s.P:
            k = keep(p)
            if not k.any(): continue
            fm = k[p['fc']]
            if face is not None: fm &= face(p)
            if not fm.any(): continue
            F = [f for f, q in zip(p['F'], fm) if q]; u = np.unique(np.concatenate([np.array(f) for f in F])); new = np.full(len(p['v']), -1); new[u] = np.arange(len(u)); v = p['v'][u].copy()
            if top is not None: cap = np.maximum(top(p, p['lab'][u], v), p['lo'][p['lab'][u], 2]); v[:, 2] = np.where(v[:, 2] > cap, cap + .025 * (1 - np.exp(cap - v[:, 2])), v[:, 2])      # squeezed, not cut: rings at one height would come out black
            v[:, 2] -= .001 + .007 * ((p['lab'][u] * .618 + .382 * p['n']) % 1)      # no two stones at exactly one height: where they overlap, that would come out black
            o = mesh(v, [tuple(new[list(f)]) for f in F], p['mat'], smooth=p['smooth'], cols=p['cols'][u, :3] if p['cols'] is not None else None); out.append(o)
        return out


# ------------------------------------------------------------------ things of the building site
BAM = ['#d9b566', '#caa352', '#e2c47c', '#bd9648']
bam = lambda k=0: mat(BAM[k % 4], .6, noise=.2, scale=8, grain=(3, 3, .6))
cord = lambda: mat('#f2e2b4', .9)
coir = lambda: mat('#6b4422', .95)
pole = lambda: mat(('#7d5230', '#6d4526', '#8a5a32')[rnd.randrange(3)], .9, noise=.3, scale=12, grain=(3, 3, .5))
cutw = lambda: mat('#e2bf86', .9)
MUDB, FIREDB = H.BRICK, ['#a9573a', '#9b4c32', '#b5654a', '#8c4129', '#a85f42']
STONEB = ['#cfa77a', '#c09868', '#d8b48a', '#b79a78', '#a99a86']
if '_a4' in WHAT: STONEB = T4.RED; crisp = T5.tidy(crisp)      # shaded sandstone must not pass for the player's colour
RAW = {1: MUDB, 2: FIREDB, 3: STONEB}
jit = lambda a: rnd.uniform(-a, a)


def knot(p, r=.036):
    ball(r, coir(), None, p, (1, 1, .9), seg=8)


def bamboo(a, b, r=.024, k=None):
    k = rnd.randrange(4) if k is None else k; a, b = Vector(a), Vector(b); L = (b - a).length; rod(a, b, r, bam(k), r2=r * .85, seg=8)
    for i in range(1, int(L / .28) + 1): p = a.lerp(b, i * .28 / L) if i * .28 < L else None; p and rod(p - (b - a) / L * .008, p + (b - a) / L * .008, r * 1.22, mat('#94753a', .8), seg=8)


def ladder(a, b, w=.17, n=None):
    """Two bamboo poles with rungs tied on, from a up to b."""
    a, b = Vector(a), Vector(b); s = Vector((b.y - a.y, a.x - b.x, 0)); s = s.normalized() * w / 2 if s.length > .02 else Vector((w / 2, 0, 0)); n = n or max(3, int((b - a).length / .17)); e = (b - a).normalized() * .12
    for q in (-1, 1): rod(a + s * q, b + s * q + e, .024, bam(2), seg=8)
    for i in range(1, n + 1): p = a.lerp(b, (i - .3) / n); rod(p - s * 1.35, p + s * 1.35, .017, bam(1), seg=6)


def basket(x, y, z, cols, s=1.):
    loft([(0, .075 * s, .075 * s), (.09 * s, .125 * s, .125 * s), (.105 * s, .12 * s, .12 * s)], mat('#c08a45', .9, noise=.35, scale=40), None, (x, y, z), seg=12, sub=2); B = H.Blocks()
    if cols is None: ball(.105 * s, mat('#7a4f2c', 1, noise=.2, scale=20), None, (x, y, z + .10 * s), (1, 1, .5), seg=10); return
    for k in range(6): B.add(x + jit(.06) * s, y + jit(.06) * s, z + (.10 + .025 * (k % 3)) * s, .10 * s, .06 * s, .05 * s, cols, rnd.uniform(0, 180))
    B.done()


def bricks_heap(x, y, w, d, c, cols, bl=.20, bd=.115, bh=.085, rot=0.):
    B = H.Blocks(); a, s = math.cos(R(rot)), math.sin(R(rot))
    for q in range(c):
        for i in range(w):
            for e in range(d):
                if q == c - 1 and (i * 7 + e * 3 + w) % 5 < 2: continue
                u, v = (i - w / 2 + .5) * (bl + .012), (e - d / 2 + .5) * (bd + .012); B.add(x + u * a - v * s, y + u * s + v * a, .02 + (q + .5) * bh, bl, bd, bh - .010, cols, rot + jit(2))
    B.done()


def poles_heap(x, y, L, n, rows, rot=0., r=.036, bamb=False):
    """Long poles on two bearers, a layer less wide each time."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(rot))
    for s in (-.3, .3): rod((s * L, -n * r * 1.1 - .03, .03), (s * L, n * r * 1.1 + .03, .03), .03, pole(), j, seg=7)
    for q in range(rows):
        for i in range(n - q):
            v = (i - (n - q - 1) / 2) * r * 2.08; z = .06 + r + q * r * 1.75; e = L / 2 + jit(.05); m = bam(rnd.randrange(4)) if bamb else pole(); rod((-L / 2 + jit(.05), v, z), (e, v, z), r, m, j, seg=9); ball(r * .8, cutw() if not bamb else mat('#5b4320', 1), j, (e, v, z), (.15, 1, 1), seg=8)


def straw_heap(x, y, n=4, rot=0.):
    """Sheaves of thatching grass, tied in the middle."""
    B = []; j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(rot))
    for k in range(n):
        u, v, z = 0., (k % 3 - 1) * .17 if k < 3 else (k - 3.5) * .17, .085 if k < 3 else .22
        for i in range(46): a = rnd.uniform(0, 6.283); q = .075 * rnd.random() ** .5; e = 1.35; c = Vector((0, v + q * math.cos(a), z + q * math.sin(a) * .8)); rod(c + Vector((-.27 + jit(.04), (q * math.cos(a)) * (e - 1), 0)), c + Vector((.27 + jit(.04), (q * math.cos(a)) * (e - 1), jit(.02))), .011, mat(('#e0bd62', '#d3aa4c', '#c49a42', '#ead07e')[i % 4], .95), j, seg=4)
        tube([(0, v + .088 * math.cos(b), z + .075 * math.sin(b)) for b in (.785 * i for i in range(8))], .014, coir(), j, closed=True, seg=5)


def mortar(x, y, s=1., col='#7e5530', wet='#5f3c20'):
    """Trodden mud (or lime) in a ring, with a hoe standing in it."""
    ball(.25 * s, mat(col, .9, noise=.2, scale=8), None, (x, y, .0), (1.15, 1, .36), seg=20); ball(.15 * s, mat(wet, .35, noise=.1, scale=8), None, (x, y, .075 * s), (1.15, 1, .22), seg=16)
    rod((x + .03, y - .02, .06), (x - .20 * s, y + .12, .62), .020, mat('#cfa060', .8), seg=6); box(.03, .11, .09, (x + .035, y - .02, .09), mat('#54483f', .5, .3), rot=(0, 20, 30))


def tile_heap(x, y, n=3):
    """Curved roof tiles standing on edge in rows."""
    for r in range(n):
        for k in range(9): c = ('#b26643', '#a65c3a', '#bd764f', '#9a5233')[(k + r) % 4]; tube([(x - .20 + k * .048, y + r * .17 + .065 * math.cos(a), .02 + .13 * math.sin(a)) for a in (.2 + .55 * i for i in range(6))], .017, mat(c, .85), seg=5)


def block_heap(x, y, a, b, c, cols=None, w=.27, d=.19, t=.15):
    S = H.Blocks()
    for k in range(c):
        for i in range(a - (k == c - 1 and a > 1)):
            for j in range(b): S.add(x + (i - a / 2 + .5) * (w + .03) + jit(.015), y + (j - b / 2 + .5) * (d + .03), .02 + (k + .5) * t, w, d, t - .012, cols or STONEB, jit(4))
    for k in range(9): S.add(x + jit(a * .22), y - b * .13 - rnd.uniform(.05, .14), .025, rnd.uniform(.03, .07), .04, .035, cols or STONEB, rnd.uniform(0, 90))
    S.done()


def pegs(h, inner=None):
    """The plot marked out: pegs at the corners, a cord round them, and a cord along the line of each wall."""
    def line(c4, z, r):
        for i, (x, y) in enumerate(c4):
            rod((x, y, 0), (x, y, z + .06), .028, cutw(), seg=8); a, b = Vector((x, y, z)), Vector((*c4[(i + 1) % 4], z)); tube([a.lerp(b, t / 8) - Vector((0, 0, .035 * math.sin(math.pi * t / 8))) for t in range(9)], r, cord(), seg=5)
    S = h - .08; line([(-S, -S), (S, -S), (S, S), (-S, S)], .18, .013)


def soil(h, X0, X1, Y0, Y1, dug=True):
    """Cleared ground with a ragged edge; a trench where the walls will stand."""
    m = 40 * int(2 * h); v = [(0, 0, .010)]
    for k in range(m): a = 2 * math.pi * k / m; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), 1.34) * (h - .03 - rnd.uniform(0, .08)); v.append((q * math.cos(a), q * math.sin(a), .004))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)], mat('#98764c', 1, noise=.24, scale=5), smooth=False)
    if not dug: return
    box(X1 - X0 + .16, Y1 - Y0 + .16, .012, ((X0 + X1) / 2, (Y0 + Y1) / 2, .012), mat('#4d3019', 1, noise=.3, scale=9)); box(X1 - X0 - .12, Y1 - Y0 - .12, .016, ((X0 + X1) / 2, (Y0 + Y1) / 2, .014), mat('#a98a62', 1, noise=.2, scale=5))
    for k in range(int(26 * h)):      # clods along the trench
        t = rnd.random(); e = rnd.randrange(2); x, y = (X0 + (X1 - X0) * t, Y0 - .15 - jit(.03)) if e else (X1 + .15 + jit(.03), Y0 + (Y1 - Y0) * t); ball(rnd.uniform(.025, .05), mat(('#8a5f38', '#744c2a', '#9c7044')[k % 3], 1), None, (x, y, .012), (1.2, 1, .6), seg=7)


def flagpole(x, y, h=1.35): D.flag(x, y, h, .50, .34)


def scaffold(X0, X1, Y0, Y1, top, sides='SE', gap=.17, lift=.56, planks=True, step=.48, climb=True, off=.2, load=None):
    """Bamboo poles tied with coir cord along the walls: uprights, rails at each lift, cross bars resting in the wall, a braced diagonal, a walkway of planks."""
    n = max(1, round((top - .12) / lift)); zs = [(k + 1) * (top - .12) / n for k in range(n)]
    for s in sides:
        L0, L1 = (X0, X1) if s == 'S' else (Y0, Y1); f = Y0 - gap if s == 'S' else X1 + gap; m = max(2, round((L1 - L0 + .2) / step)); us = [L0 - .08 + (L1 - L0 + .16) * k / m for k in range(m + 1)]
        P = lambda u, o, z: (u, f - o, z) if s == 'S' else (f + o, u, z); inw = -gap - .05
        for k, u in enumerate(us): bamboo(P(u + jit(.015), 0, 0), P(u + jit(.02), jit(.02), top + rnd.uniform(.10, .30)), .026)
        for z in zs:
            bamboo(P(us[0] - .12, .028, z), P(us[-1] + .12, .028, z + jit(.02)), .021)
            for u in us: knot(P(u, .022, z), .036); bamboo(P(u + .03, .07, z + .02), P(u + .03, inw, z + .02), .017)
        if planks:
            z = zs[-1] + .045; w = gap - .02; q = L0
            for r in range(2):
                q = us[0] + .02
                while q < us[-1] - .05: l = min(rnd.uniform(.5, .8), us[-1] - q); box(*((l - .015, w * .5 - .012, .022) if s == 'S' else (w * .5 - .012, l - .015, .022)), P(q + l / 2, -.015 - w * (r + .5) * .52, z + jit(.004)), mat(('#b98a50', '#a97a42', '#c79a5e')[rnd.randrange(3)], .85, noise=.2, scale=12)); q += l
            if load: load(*P(us[1] - .16, -w * .5, z + .01))
        bamboo(P(us[0] + .02, .05, .05), P(us[min(2, m)], .05, zs[min(1, n - 1)] + .1), .019)
        if climb and s == sides[-1]: a = P(us[-1] - .28, .42 if off is None else off + .14, 0); b = P(us[-1] - .28, .03, zs[-1] + .02); ladder(a, b)


def ramp(x, y0, y1, h, w=.42, block=True, axis='y'):
    """Earth ramp held by a bank of logs, blocks dragged up on rollers. Rises from y0 to y1."""
    n = 14; V, C = [], []; g = np.random.RandomState(3)
    P = (lambda u, v, z: (x + u, v, z)) if axis == 'y' else (lambda u, v, z: (v, x + u, z))
    for i in range(n + 1):
        t = i / n; z = h * t; y = y0 + (y1 - y0) * t; e = .08 + .16 * z
        for u, zz in ((-w / 2 - .02, 0), (-w / 2, z), (-w / 6, z + .01), (w / 6, z + .012), (w / 2, z), (w / 2 + e, 0)): V.append(P(u + g.uniform(-.012, .012), y, max(0, zz + g.uniform(-.01, .01)))); k = g.uniform(.85, 1.1) * (1.12 if zz > .02 else .8); C.append([q * k for q in lin('#a87c4e' if zz > .02 else '#8a6238')])
    F = [(i * 6 + j, i * 6 + j + 1, i * 6 + 7 + j, i * 6 + 6 + j)[::1 if (y1 > y0) == (axis == 'y') else -1] for i in range(n) for j in range(5)] + [tuple(range(n * 6, n * 6 + 6))]; mesh(V, F, mat('#ffffff', 1, noise=.25, scale=9, vcol=True), cols=C, smooth=False)
    m = max(2, int(abs(y1 - y0) / .24))
    for k in range(1, m):
        t = (k + .3) / m; y = y0 + (y1 - y0) * t; z = h * t; rod(P(-w / 2, y, z + .025), P(w / 2, y, z + .025), .022, pole(), seg=7)
        if h * t > .25: rod(P(w / 2 + .03 + .10 * z, y, 0), P(w / 2 + .01, y, z + .06), .024, pole(), seg=7)
    if block:
        S = H.Blocks(); t = .45; y = y0 + (y1 - y0) * t; z = h * t; S.add(*P(0, y, z + .14), *((.24, .32) if axis == 'y' else (.32, .24)), .17, STONEB, 2); S.done(); d = 1 if y1 > y0 else -1
        for q in (-.07, .07): tube([P(q, y + d * .17, z + .14), P(q, y + d * .45, z + .10 + h * .12), P(q, y + d * .8, z + .16 + .8 * h / abs(y1 - y0))], .010, cord(), seg=5)


def tripod(x, y, h, reach=.35, block=True):
    """Three poles tied at the top, with a rope and a stone hanging in it."""
    t = Vector((x, y, h))
    for a in (100, 220, 340): rod((x + reach * math.cos(R(a)), y + reach * math.sin(R(a)), 0), t + Vector((jit(.03), jit(.03), .08)), .030, pole(), seg=8)
    knot(t, .06); rod(t, (x, y, .42), .010, cord(), seg=5)
    if block: S = H.Blocks(); S.add(x, y, .32, .24, .18, .15, STONEB, 15); S.done(); tube([(x - .13, y, .32), (x - .1, y, .41), (x, y, .46), (x + .1, y, .41), (x + .13, y, .32)], .010, cord(), seg=5)


# ------------------------------------------------------------------ raw walls in place of the solid block inside the finished house
def leads(u, L, h, c):
    """Height of a wall that is being laid, u from its corner: masons raise the corners first and fill in between."""
    d = min(u, L - u); return h + c * (3 if d < .17 else 2 if d < .33 else 1 if d < .50 else 0) + c * round(.9 * math.sin(u * 4.1 + L * 7 + h * 3))


def join(P):
    """Stretches laid without a gap, from the bricks of one course."""
    out = []
    for p, q in sorted(P):
        if out and p < out[-1][1] + .01: out[-1] = (out[-1][0], q)
        else: out.append((p, q))
    return out


def courses(B, lo, hi, z0, h, cap, dark, cols, bl, bh, t=.11, faces='SENW', rnd_=False):
    """Walls round the box lo-hi from z0, about h high and never above cap, open where the finished house has a door or window."""
    x0, y0, x1, y1 = lo[0], lo[1], hi[0], hi[1]; n = max(1, round((cap - z0) / bh)); bh = (cap - z0) / n
    def hole(x, y, z): return any(a[0] - (.16 if b[0] - a[0] < .25 else .02) < x < b[0] + (.16 if b[0] - a[0] < .25 else .02) and a[1] - (.16 if b[1] - a[1] < .25 else .02) < y < b[1] + (.16 if b[1] - a[1] < .25 else .02) and a[2] - .02 < z < b[2] for a, b in dark)
    if rnd_:
        r = (x1 - x0) / 2 - t / 2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; m = max(8, round(2 * math.pi * r / bl))
        for c in range(n):
            for k in range(m):
                a = 2 * math.pi * (k + .5 * (c % 2)) / m; x, y, z = cx + r * math.cos(a), cy + r * math.sin(a), z0 + (c + .5) * bh
                if z < h + bh * round(1.6 * math.sin(2 * a + 1)) and not hole(x, y, z): B.add(x, y, z, t, 2 * math.pi * r / m - .012, bh - .010, cols, math.degrees(a), .006)
        return
    for s in faces:
        a = {'S': (x0, y0 + t / 2, x1, y0 + t / 2), 'E': (x1 - t / 2, y0 + t, x1 - t / 2, y1 - t), 'N': (x1, y1 - t / 2, x0, y1 - t / 2), 'W': (x0 + t / 2, y1 - t, x0 + t / 2, y0 + t)}[s]; L = math.hypot(a[2] - a[0], a[3] - a[1]); m = max(1, round(L / bl)); w = L / m; an = math.degrees(math.atan2(a[3] - a[1], a[2] - a[0])); up = {'S': 0, 'E': 0, 'N': 2 * bh, 'W': 2 * bh}[s]
        laid = []
        for c in range(n):
            below, laid = join(laid), []
            for k in range(m + c % 2):
                p, q = max(0, (k - .5 * (c % 2)) * w), min(L, (k + 1 - .5 * (c % 2)) * w); u = (p + q) / 2; x, y, z = a[0] + (a[2] - a[0]) * u / L, a[1] + (a[3] - a[1]) * u / L, z0 + (c + .5) * bh
                if z < leads(u, L, h, bh) + up and not hole(x, y, z) and (z < h or c == 0 or any(a_ + .2 * w < u < b_ - .2 * w for a_, b_ in below)): B.add(x, y, z, q - p - .012, t, bh - .010, cols, an, .003); laid.append((p, q))


def wattle(lo, hi, z0, h, dark, daub=0., faces='SENW'):
    """Split bamboo woven between stakes; the lower part, up to daub, already smeared with mud."""
    x0, y0, x1, y1 = lo[0] + .02, lo[1] + .02, hi[0] - .02, hi[1] - .02; tw = [mat(c, .9, noise=.2, scale=14) for c in ('#c99c56', '#b18345', '#d8b06a', '#9c7038')]
    for s in faces:
        a = {'S': (x0, y0, x1, y0), 'E': (x1, y0, x1, y1), 'N': (x1, y1, x0, y1), 'W': (x0, y1, x0, y0)}[s]; A_, Z = Vector((a[0], a[1], 0)), Vector((a[2], a[3], 0)); L = (Z - A_).length; d = (Z - A_) / L; o = Vector((d.y, -d.x, 0)); m = round(L / .15)
        gaps = [(min((b[0] - A_).dot(d), (b[1] - A_).dot(d)), max((b[0] - A_).dot(d), (b[1] - A_).dot(d)), b[0].z, b[1].z) for b in ((Vector(p), Vector(q)) for p, q in dark) if abs(((b[0] + b[1]) / 2 - A_).dot(o)) < .12]
        inside = lambda u, z: any(g0 - .02 < u < g1 + .02 and z_0 - .03 < z < z_1 + .03 for g0, g1, z_0, z_1 in gaps)
        for k in range(m + 1): u = L * k / m; inside(u, z0 + .3) or rod(A_ + d * u + UZ * z0, A_ + d * u + UZ * (h + rnd.uniform(.04, .16)), .017, tw[k % 4], seg=6)
        for r in range(int((h - z0) / .042)):
            z = z0 + .02 + r * .042; run_ = []
            for i in range(2 * m + 1):
                u = L * i / (2 * m)
                if inside(u, z): len(run_) > 1 and tube(run_, .017, tw[(r * 3) % 4], seg=5); run_ = []; continue
                run_.append(A_ + d * u + o * .020 * (0 if i % 2 else (-1) ** (i // 2 + r)) + UZ * (z + jit(.004)))
            len(run_) > 1 and tube(run_, .017, tw[(r * 3) % 4], seg=5)
        if daub and s in 'SE':
            top = lambda u: daub + .10 * math.sin(u * 5 + len(s)) + .05 * math.sin(u * 13); n, k = max(6, int(L / .03)), 26; V, C = [], []; c0, c1 = lin('#9c6c3e'), lin('#7d512c')
            for i in range(n + 1):
                for j in range(k + 1): u = L * i / n; z = z0 + (max(.02, top(u) - z0)) * j / k; g_ = D.mnoise.noise((u * 7, z * 7, 3)); V.append(A_ + d * u + o * (.030 + .012 * g_ - .012 * (j == k)) + UZ * z); C.append([(p + (q - p) * (.5 + .5 * g_)) for p, q in zip(c0, c1)])
            F = [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k) if not inside(L * (i + .5) / n, V[i * (k + 1) + j].z)]; mesh(V, F, mat('#ffffff', .9, noise=.2, scale=9, vcol=True), cols=C)


UZ = Vector((0, 0, 1))


# ------------------------------------------------------------------ roof timbers under the very surface of the finished roof
def rafters(at, M_, closed=None, r=.021, gap=.21, back=True, small=False):
    f = lambda q, t: Vector(M_[:3, :3] @ np.array(at(q, t)) + M_[:3, 3]); n = 40; E = [f(0, k / n) for k in range(n + 1)]; S = np.cumsum([0] + [(b - a).length for a, b in zip(E, E[1:])]); L = S[-1]
    if L < .7: small = True
    if small: r *= .7; gap *= .8
    m = max(2, round(L / gap)); shut = (E[0] - E[-1]).length < .02; dn = Vector((0, 0, .02))
    for k in range(m if shut else m + 1):
        t = float(np.interp(L * k / m, S, np.linspace(0, 1, n + 1))); P = [f(q, t) - dn for q in np.linspace(0, 1, 7)]; tube(P, r, bam(k) if AGEN == 1 else mat(('#8f5a36', '#7d4c2c', '#9c6842')[k % 3], .85, noise=.2, scale=12), seg=6)
    H_ = (f(.5, .5) - f(0, .5)).length * 2; b = max(2, round(H_ / (.24 if AGEN == 1 else .17)))
    for i in range(b + 1):
        q = min(.985, i / b); P = [f(q, k / 24) - dn * .2 for k in range(25)]
        if (P[0] - P[12]).length > .06 or not shut: tube(P, r * .62, bam(i + 1) if AGEN == 1 else mat('#b98a56', .85), seg=5)
    if not shut and AGEN: P = [f(1, 0) - dn, f(1, 1) - dn]; (P[0] - P[1]).length > .1 and rod(*P, r * 1.6, pole(), seg=8)


# ------------------------------------------------------------------ what differs from building to building
# room: (x0, x1, y0, y1) the walls as scaffolding goes round them; sides: faces with scaffolding; wall: how raw walls are made
# lv: for the stages 2, 3, 4 the height of (masonry, timber); put: function of the stage, placing heaps in the free part of the plot
SPEC = {'house': dict(wall='wattle', sides='E', flag=(-1.12, -1.24), spots=[(-.78, -1.13), (.16, -1.12), (.80, -1.10)]),
        'house_a4': dict(roofcut=2.3, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
        'house2_a4': dict(roofcut=2.48, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
        'house3_a4': dict(roofcut=2.15, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
        'storehouse_a4': dict(roofcut=1.75, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
        'town_a4': dict(roofcut=3.42, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
        'wonder_a4': dict(roofcut=3.2, keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch'} & set(t.split()) or (k == 3 and 'jali' not in t.split()) for t in p['tag']])),
}

SPEC.update({'market': dict(room=(-1.20, 1.00, .52, 1.32)), 'market_a2': dict(room=(-1.40, 1.40, .55, 1.40)), 'market_a3': dict(room=(-1.36, 1.36, .52, 1.40), sides='E'), 'market_a4': dict(room=(-1.36, 1.36, .52, 1.40), sides='E', keep=SPEC['house_a4']['keep'])})
for n_ in ('market', 'market_a2', 'market_a3', 'market_a4'): SPEC[n_]['spots'] = [(.45, -.95), (-.40, -1.15), (1.0, -.10)]      # in the open yard
SPEC.update({'vidya': dict(room=(-.30, 1.42, .50, 1.38)), 'vidya_a2': dict(room=(-1.40, 1.40, .55, 1.40)), 'vidya_a3': dict(room=(-1.36, 1.36, .52, 1.40), sides='E'), 'vidya_a4': dict(room=(-1.36, 1.36, .52, 1.40), sides='E', keep=SPEC['house_a4']['keep'])})
for n_ in ('vidya', 'vidya_a2', 'vidya_a3', 'vidya_a4'): SPEC[n_]['spots'] = [(.45, -.95), (-.40, -1.15), (1.0, -.10)]      # in the open court
SPEC.update({'mill': dict(room=(-.22, .90, .10, .88)), 'mill_a2': dict(room=(-.92, .90, .12, .88)), 'mill_a3': dict(room=(-.93, .92, .18, .88), sides='E'), 'mill_a4': dict(room=(-.86, .90, .16, .88), sides='E', keep=lambda k, p, s, *_: s & np.array([k > 3 or not {'jali', 'arch', 'airhole'} & set(t.split()) or (k == 3 and not {'jali', 'airhole'} & set(t.split())) for t in p['tag']]))})
for n_ in ('mill', 'mill_a2', 'mill_a3', 'mill_a4'): SPEC[n_]['spots'] = [(-.55, -.60), (.15, -.70), (.72, -.45)]      # on the threshing floor
SPEC.update({n_: dict(room=(-1.56, 1.52, .56, 1.70), spots=[(-.85, -1.05), (.05, -.70), (.90, -1.10)]) for n_ in ('siegeyard', 'siegeyard_a2', 'siegeyard_a3', 'siegeyard_a4')})
SPEC.update({'elephantpen_a4': dict(room=(-1.84, 1.84, .56, 1.84)), 'range_a4': dict(room=(-1.36, .10, .32, 1.36)), 'stable_a4': dict(room=(-1.36, 1.32, .20, 1.36))})


# Age III. For each building: the height of the stonework in stage 2, in stage 3, the height below which everything is finished in stage 4,
# and how high the next storey has been raised by then (0: no next storey).
SPEC['lookout'] = dict(lv={2: (.30, 1.20), 3: (.80, 2.36), 4: (1.20, 9)})      # the machan (lookout.py): poles half up, then the whole frame with its floor, then the screen and the roof
L3 = {'house_a3': (.46, .86, 1.42, 1.72), 'house2_a3': (.50, .92, 1.70, 1.84), 'house3_a3': (.44, .88, 1.31, 1.86), 'storehouse_a3': (.56, .86, 1.24, 0), 'tower_a3': (.60, 1.35, 2.42, 0),
      'barracks_a3': (.50, .92, 1.76, 1.82), 'range_a3': (.46, .84, 1.41, 0), 'stable_a3': (.46, .98, 1.63, 0), 'elephantpen_a3': (.50, 1.10, 2.39, 0), 'gate_x_a3': (.90, 1.50, 1.72 + W.E3, 1.98 + W.E3), 'gate_y_a3': (.90, 1.50, 1.72 + W.E3, 1.98 + W.E3),
      'town_a3': (.90, 1.36, 2.32, 2.72), 'wonder_a3': (.80, 1.04, 2.88, 3.02), 'market_a3': (.50, .88, 1.49, 1.80), 'vidya_a3': (.50, .88, 1.49, 1.80), 'mill_a3': (.50, .86, 1.16, 0)}
L3['siegeyard_a3'] = (.50, .98, 1.74, 0)
L3['sabha_a3'] = L3['town_a3']; SPEC['sabha_a4'] = dict(SPEC['town_a4'])      # the compound of the Royal Hall (hallcourt.py)
SPEC.update({'range_a3': dict(room=(-1.36, .16, .30, 1.36), spots=[(-.90, -.95), (-.15, -.40), (.95, -.45)]), 'stable_a3': dict(room=(-1.36, 1.30, .22, 1.36), spots=[(-1.05, -1.16), (.05, -1.10), (.88, -.72)]),
             'elephantpen_a3': dict(room=(-1.26, 1.74, .20, 1.80), spots=[(-.85, -1.05), (-.20, -.62), (.10, -1.30)]), 'barracks_a3': dict(room=(-1.30, 1.30, .02, 1.34), spots=[(-.92, -.98), (-.42, -.62), (-.10, -1.05)]),
             'tower_a3': dict(up={4: 1.50}), 'wonder_a3': dict(up={4: 1.95})})

for n_ in ('gate_x', 'gate_y', 'gate_x_a2', 'gate_y_a2', 'gate_x_a3', 'gate_y_a3'): SPEC.setdefault(n_, {})['flag'] = (-1.72, -1.72)      # further out, the picture's edge cuts the pole off


def walls3():
    """All walls and plastered storeys: centre, half sizes, foot, top, colours, height and length of a block, faces."""
    out = {}
    for i, (n, a) in enumerate(INST):
        if n not in ('wall', 'shell'): continue
        cx, cy, X, Y = a['cx'], a['cy'], a['X'], a['Y']
        if '_y' in WHAT: cx, cy, X, Y = -cy, -cx, Y, X
        out[i] = (cx, cy, X, Y, a['z0'], a['z1'], a.get('cols', T3.SAND), a.get('bh', .13), a.get('bl', .30))
    return out


def raw3(B, w, h, dark, down=0.):
    """One wall that is being laid: level courses, the corners first, open where a door or window will be. A thin wall is one block thick."""
    cx, cy, X, Y, z0, z1, cols, bh, bl = w; n = max(1, round((z1 - z0) / bh)); bh = (z1 - z0) / n; t = .13; thin = min(X, Y) < .15
    hole = lambda x, y, z: any(a[0] - .07 < x < b[0] + .07 and a[1] - .12 < y < b[1] + .12 and a[2] - .03 < z < b[2] + .01 for a, b in dark)
    if thin: L = [((cx - X, cy, cx + X, cy) if X > Y else (cx, cy - Y, cx, cy + Y), 2 * min(X, Y), 0)]
    else:
        box(2 * X - .1, 2 * Y - .1, .03, (cx, cy, z0 + .012), mat('#a5855c' if z0 < .7 else '#8d7c6a', 1, noise=.16, scale=6))
        L = [((cx - X, cy - Y + t / 2, cx + X, cy - Y + t / 2), t, 0), ((cx + X - t / 2, cy - Y + t, cx + X - t / 2, cy + Y - t), t, 0), ((cx + X, cy + Y - t / 2, cx - X, cy + Y - t / 2), t, 2), ((cx - X + t / 2, cy + Y - t, cx - X + t / 2, cy - Y + t), t, 2)]
    for (ax, ay, bx, by), t_, up in L:
        l = math.hypot(bx - ax, by - ay); m = max(1, round(l / bl)); w_ = l / m; an = math.degrees(math.atan2(by - ay, bx - ax)); stop = None
        for c in range(n):
            for k in range(m + c % 2):
                p, q = max(0, (k - .5 * (c % 2)) * w_), min(l, (k + 1 - .5 * (c % 2)) * w_); u = (p + q) / 2; x, y, z = ax + (bx - ax) * u / l, ay + (by - ay) * u / l, z0 + (c + .5) * bh
                if c == 0 or z < min(leads(u, l, h, bh), h + 2.2 * bh) + up * bh * (h < z1 - .3): hole(x, y, z) or B.add(x, y, z - down, q - p - .010, t_, bh - .008, cols, an, .003)


def held(boxes, extra, e=.022):
    """Which pieces are held up: joined, piece by piece, to something that stands on the ground."""
    lo, hi = boxes; a, b = np.array([e[0] for e in extra]).reshape(-1, 3), np.array([e[1] for e in extra]).reshape(-1, 3); L, H_ = np.concatenate([lo, a]), np.concatenate([hi, b]); ok = L[:, 2] < .06; new = list(np.where(ok)[0])
    while new:
        i = new.pop(); t = ~ok & (L <= H_[i] + e).all(1) & (H_ >= L[i] - e).all(1); ok |= t; new += list(np.where(t)[0])
    return ok[:len(lo)]


def show3(k, P):
    """Age III in stage k. A wall is either finished, or being laid, or not begun; a roof is finished, or its timber frame stands with the lowest stones on it,
    or it is not there; carved work and windows come only with the finished wall; and nothing stays that is not held up."""
    Z = L3[WHAT][k - 2]; R_ = L3[WHAT][3] if k == 4 else Z; W_ = walls3(); num = lambda t: next((int(q[1:]) for q in t.split() if q[0] == '@'), -1); top_ = {}
    for p in P.P:
        p['no'] = np.array([num(t) for t in p['tag']])
        for i in np.unique(p['no']): m = p['no'] == i; top_.setdefault(i, []).append((p['lo'][m, 2].min(), p['hi'][m & (p['cl'] != 'late'), 2].max(initial=-9)))
    top_ = {i: (min(a for a, _ in v), max(b for _, b in v)) for i, v in top_.items()}; going, frames, state = {}, [], {}; GOLD_ = H.GOLD()
    for i, (n, a) in enumerate(INST):
        lo, hi = top_.get(i, (9, 9))
        if n in ('wall', 'shell'): state[i] = 'done' if W_[i][5] <= Z + .01 else 'raw' if W_[i][4] < (Z + .02 if k == 4 and R_ else Z - .06) and (k < 4 or R_) else 'no'; state[i] == 'raw' and going.update({i: W_[i]})
        else: state[i] = 'done' if hi <= Z + .03 else 'frame' if k == 4 and n in ('slabs', 'barrel') and lo < Z else 'no'
        if state[i] == 'frame': frames.append((i, n, a, lo, hi))
    laid = {i: (lo, hi) for i, n, a, lo, hi in frames}
    gold = next(c[0] for c, m in list(pa.MATS.items()) if m == GOLD_)
    def keep(p):
        lo, hi, cl = p['lo'], p['hi'], p['cl']; e = hi - lo; mid = (lo + hi) / 2; words = [set(t.split()) for t in p['tag']]; few = np.bincount(p['lab'], minlength=len(lo)) <= 34; early = k < 4 and p['col'] in ('#6a3f27', '#f6e9cf', '#a8462c', gold) or WHAT == 'house3_a3' and p['col'] in (TEAM, '#e4d3a8', '#3d7f86')      # door leaves, plaster, brass and goods come last
        s = (hi[:, 2] <= Z + .02) & (cl != 'late') & (cl != 'dark' if k < 4 else True); s |= (k < 4) & few & (e[:, 2] > .16) & (np.maximum(e[:, 0], e[:, 1]) < .9) & (lo[:, 2] < Z - .08) & (cl == 'body')
        if early: s[:] = False
        if WHAT == 'range_a3' and k < 4: s &= ~((abs(mid[:, 0] - .43) < .28) & (abs(mid[:, 1] + .76) < .16) & (hi[:, 2] > .06))      # quivers
        if p['col'] == '#a8462c': s &= lo[:, 2] < Z - .35      # the painted foot of a storey that is still bare
        fine = np.array([bool(w & {'screen', 'pilaster', 'band', 'kudu', 'eave', 'leaf', 'plank_leaf'}) for w in words]); s &= ~(fine & (hi[:, 2] > Z - .10) & (k < 4)); s &= ~((cl == 'dark') & (lo[:, 2] > Z - .12))
        if k < 4: s &= ~np.array([bool(w & {'leaf', 'plank_leaf', 'merlons'}) for w in words])
        if k == 4: mer = np.array(['merlons' in w for w in words]); s |= mer & (lo[:, 2] < Z) & (mid[:, 0] + mid[:, 1] < .25)
        for i in np.unique(p['no']):
            if i < 0: continue
            m = p['no'] == i; q = state[i]
            if q == 'done': s[m] = cl[m] != 'late'
            elif q == 'frame':
                a, b = laid[i]; u = (mid[:, 2] - a) / (b - a); g = .30 + .22 * (mid[:, 0] - mid[:, 1] < .1) + .05 * np.sin(mid[:, 0] * 9 + mid[:, 1] * 7); s[m] = ((u < g) & (e[:, 2] < .45 * (b - a) + .12) & few & (np.minimum(e[:, 0], e[:, 1]) < .5))[m] & (p['cols'] is not None)
            else: s[m] = False
        return s
    K = [keep(p) for p in P.P]; dark = [d for d in P.dark if max(d[1][:2] - d[0][:2]) < 1.2]; ex = []
    for cx, cy, X, Y, z0, z1, *_ in going.values(): a, b = [(-X, -Y, X, -Y + .13), (X - .13, -Y, X, Y), (-X, Y - .13, X, Y), (-X, -Y, -X + .13, Y)], min(z1, R_) - .05; ex += [((cx + q[0], cy + q[1], z0 - .03), (cx + q[2], cy + q[3], b)) for q in a]
    hi = [np.minimum(p['hi'], [9, 9, Z if k < 4 else 9]) for p in P.P]; ok = held((np.concatenate([p['lo'][q] for p, q in zip(P.P, K)]), np.concatenate([h_[q] for h_, q in zip(hi, K)])), ex, .022 if k < 4 else np.array([.06, .06, .16])); n = 0
    for p, q in zip(P.P, K): c = int(q.sum()); q[np.where(q)[0][~ok[n:n + c]]] = False; n += c
    if os.environ.get('DUMP'): print('stage', k, 'not held', int((~ok).sum()), 'raw', len(going), 'frames', [f[1] for f in frames])
    by = {id(p): q for p, q in zip(P.P, K)}; P.show(lambda p: by[id(p)], None, lambda p, lab, v: np.where(p['cl'][lab] == 'body', Z - (.10 if 'loft' in p['tag'][0] and WHAT == 'tower_a3' else 0) + .02 * np.sin(p['lo'][lab][:, 0] * 31), 99) if k < 4 else 99)
    if WHAT == 'tower_a3' and k < 4: r = .74 - .20 * min(1, Z / 1.5) ** .7; loft([(0, r - .05, r - .05), (Z - .19, r - .05, r - .05)], mat('#8f7a62', 1, noise=.3, scale=16), None, (0, 0, .05), seg=24, sub=1)
    if WHAT == 'tower_a3' and k == 4:      # the platform is paved in rings, stones for the battlements lie ready on it
        B = T3.Stone(); [T3.ring(B, 2.385, q, q, .022, T3.GRAN, .24, d, k=j) for j, (q, d) in enumerate(((.70, .19), (.50, .19), (.30, .28)))]
        for x, y, z, a in ((.34, -.02, 0, 12), (.40, .22, 0, 70), (.36, .08, .11, 35), (.08, -.44, 0, -20)): B.add(x, y, 2.46 + z, .24, .15, .11, T3.SAND, a)
        B.done(); basket(-.05, .12, 2.41, None, .8)
    B = T3.Stone(); [raw3(B, w, R_, dark, .007 * j) for j, w in enumerate(going.values())]; B.done(); wood = lambda i: mat(('#8f5a36', '#7d4c2c', '#9c6842')[i % 3], .85, noise=.2, scale=12)
    for i, n, a, lo, hi in frames:
        cx, cy = a['cx'], a['cy']
        if n == 'slabs':
            ex_, ey, rx, ry, z0, z1 = [a[q] for q in ('ex', 'ey', 'rx', 'ry', 'z0', 'z1')]; f = lambda x, y, q: (cx + x, cy + y, z0 + (z1 - z0) * q + .03)
            for q in (.45, .72, 1): X, Y = ex_ + (rx - ex_) * q, ey + (ry - ey) * q; [rod(f(*c, q), f(*d, q), .034 if q == 1 else .022, wood(j), seg=7) for j, (c, d) in enumerate((((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))))]
            for w, r, g in ((ex_, rx, 0), (ey, ry, 1)):
                m = max(3, round(2 * w / .22))
                for j in range(m + 1):
                    u = -w + 2 * w * j / m; v = max(-r, min(r, u)); q = 1 if abs(u) <= r else (w - abs(u)) / (w - r); E, Rr = (ey, ry) if g == 0 else (ex_, rx); o = E + (Rr - E) * q
                    if q > .1: [rod(f(*((u, sg * E * .97) if g == 0 else (sg * E * .97, u)), .02), f(*((u, sg * o) if g == 0 else (sg * o, u)), q), .026, wood(j), seg=7) for sg in (-1, 1)]
            [rod(f(sx * ex_ * .97, sy * ey * .97, .02), f(sx * rx, sy * ry, 1), .032, wood(1), seg=7) for sx in (-1, 1) for sy in (-1, 1)]
        else:
            L, W, T, z = a['L'], a['W'], a['T'], a['z']; at = (lambda u, b, v: (cx + u, cy + b, z + v)) if a['axis'] == 'x' else (lambda u, b, v: (cx - b, cy - u, z + v)); Q = [(b * W * .90, v * T * .93) for b, v in T3.BARREL]; Q += [(-b, v) for b, v in Q[::-1]]; m = max(3, round(2 * L / .24))
            for j in range(m + 1): u = -L + .04 + (2 * L - .08) * j / m; tube([at(u, *q) for q in Q], .026, wood(j), seg=6); rod(at(u, Q[0][0], .03), at(u, -Q[0][0], .03), .024, wood(j + 1), seg=6)
            for q in Q[2:-2]: rod(at(-L, *q), at(L, *q), .018, wood(2), seg=6)


def stages(name, ground, t):
    n = t.get('size', 1); h = n / 2; P = Parts(ground); sp = SPEC.get(name, {}); st = rnd.getstate(); objs = []
    if os.environ.get('DUMP'):
        for lo, hi, tag, col in P.cores: print('core', lo.round(2), hi.round(2), tag[:70], col)
        for p in P.P:
            if len(p['lo']) < 3 and p['cl'][0] in ('body', 'gable'): print(p['cl'][0], p['lo'][0].round(2), p['hi'][0].round(2), p['col'], p['tag'][0][:60])
        print('late', sorted({x for p in P.P for i, x in enumerate(p['tag']) if p['cl'][i] == 'late'})[:0]); print('ROOMS')
        print('roofs', [(np.array(r[0](0, 0)).round(2), np.array(r[0](1, 0)).round(2)) for r in P.roofs])
    G = [(lo, hi, tag, col) for lo, hi, tag, col in P.cores if not set(tag.split()) & (ROOFT | FRAMET)]; rooms = [c for c in G if c[1][2] - c[0][2] > .45 and c[1][2] > .7]
    X0, X1, Y0, Y1 = sp.get('room') or ((min(c[0][0] for c in rooms), max(c[1][0] for c in rooms), min(c[0][1] for c in rooms), max(c[1][1] for c in rooms)) if rooms else (-h + .3, h - .3, -h + .3, h - .3))
    z0 = min(c[0][2] for c in rooms) if rooms else .1; g1 = min(c[1][2] for c in rooms if c[0][2] < z0 + .1) if rooms else 1.2; wt = max(c[1][2] for c in rooms) if rooms else g1
    two = wt > g1 + .3; lv = sp.get('lv') or {2: (z0 + .20, 1.75 if AGEN < 3 else z0 + .34), 3: ((g1 + .02 if two else z0 + .60 * (g1 - z0)), (g1 + (.45 if two else .35)) if AGEN < 3 else (g1 + .02 if two else z0 + .74 * (g1 - z0))), 4: (wt, 9 if AGEN < 3 else wt + .16)}
    cols, wall = RAW[AGEN], sp.get('wall', {1: 'mud', 2: 'brick', 3: 'stone'}[AGEN]); bl, bh, th = {1: (.19, .092, .13), 2: (.165, .068, .11), 3: (.27, .13, .13)}[AGEN]; zr0 = [min(f_z(r, 0), f_z(r, 1)) for r in P.roofs]; zr1 = [max(f_z(r, 0), f_z(r, 1)) for r in P.roofs]
    ctx = dict(h=h, X0=X0, X1=X1, Y0=Y0, Y1=Y1, z0=z0, g1=g1, wt=wt, P=P, two=two, cols=cols, top=P.top)
    if os.environ.get('DUMP') == '2': print('SUM', name, 'room', np.round((X0, X1, Y0, Y1), 2), 'z0', round(float(z0), 2), 'g1', round(float(g1), 2), 'wt', round(float(wt), 2), 'top', round(float(P.top), 2), 'n', len(rooms)); os._exit(0)
    def one(k):
        before = set(bpy.data.objects); rnd.setstate(st); [rnd.random() for _ in range(k)]; hw, hf = lv.get(k, (0, 0)); late = sp.get('late', ()); keepx = sp.get('keep')
        if k == 1:
            soil(h, X0, X1, Y0, Y1); pegs(h)
            if WHAT == 'vidya': VD.game_tree(*VD.TREE)
        else:
            def keep(p):
                lo, hi, cl = p['lo'], p['hi'], p['cl']; e = hi - lo; wide = np.maximum(e[:, 0], e[:, 1]); thin = np.minimum(e[:, 0], e[:, 1]); post = (wide < .30) & (e[:, 2] > .5); beam = (wide > .5) & (np.sort(e, 1)[:, 1] < .17); mid = (lo + hi) / 2
                near = np.minimum(np.minimum(abs(mid[:, 0] - X0), abs(mid[:, 0] - X1)), np.minimum(abs(mid[:, 1] - Y0), abs(mid[:, 1] - Y1))); cu = np.minimum(np.minimum(abs(mid[:, 0] - X0), abs(mid[:, 0] - X1)) + 9 * (abs(mid[:, 1] - Y0) > .14) * (abs(mid[:, 1] - Y1) > .14), np.minimum(abs(mid[:, 1] - Y0), abs(mid[:, 1] - Y1)) + 9 * (abs(mid[:, 0] - X1) > .14) * (abs(mid[:, 0] - X0) > .14))
                H_ = hw + bh * (cu < .17) + bh * (cu < .33) + bh * (cu < .5) if k < 4 else np.full(len(cu), hw); s = np.zeros(len(lo), bool); tim = AGEN < 3
                s |= cl == 'floor'
                b = cl == 'body'; s |= b & (hi[:, 2] <= H_ + .02); s |= b & post & (lo[:, 2] < (hw if k < 4 else 9) + .05) & (hi[:, 2] < hf + .9) & tim & (hi[:, 2] < hf + .05); s |= b & beam & (hi[:, 2] <= hf) & tim & (k > 2); s |= b & (lo[:, 2] < H_ - .06) & (e[:, 2] > .28)
                if k == 4: s |= b & (hi[:, 2] <= wt + .25); s |= (cl == 'gable'); s |= (cl == 'dark') | (cl == 'skin') if not raw4 else False
                if AGEN == 3 and k == 4: z = sp.get('roofcut', wt + .45 * (P.top - wt)); s |= (cl == 'roof') & (hi[:, 2] < z + .15 * np.sin(lo[:, 0] * 3)); s |= (cl == 'gable') & (hi[:, 2] < z)
                if AGEN < 3 and k == 4: s |= cl == 'roof'
                if p['roof'] is None and AGEN < 3: s &= cl != 'roof'
                low = (cl == 'core') & (hi[:, 2] < .75) & (hi[:, 2] - lo[:, 2] < .46) & (hi[:, 2] < H_ + .1); s |= low
                if keepx: s = keepx(k, p, s, lo, hi, cl)
                return s
            def face(p):
                q = np.ones(len(p['F']), bool)
                if p['roof'] is not None:
                    i = p['roof']; mid = np.array([p['v'][list(f)].mean(0) for f in p['F']]); il = p['lab'][[f[0] for f in p['F']]]; ce = (p['lo'] + p['hi']) / 2; big = (p['hi'] - p['lo']).max(1) > .6; c = np.where(big[il][:, None], mid, ce[il]); u = (c[:, 2] - zr0[i]) / max(.05, zr1[i] - zr0[i])
                    a = (c[:, 0] - X0) / (X1 - X0) - .4 * (c[:, 1] - Y0) / (Y1 - Y0); q = u < sp.get('cover', .34) + .26 * (a < .32) - .14 * (a > .75) + .04 * np.sin(c[:, 0] * 9 + c[:, 1] * 7)
                return q
            def top(p, lab, v): cl = p['cl'][lab]; e = (p['hi'] - p['lo'])[lab]; pst = (np.maximum(e[:, 0], e[:, 1]) < .30) & (AGEN < 3); lie = p['lo'][lab][:, 2] > hw - .1; return np.where((cl == 'body') & ~pst & ~lie & (k < 4), hw + .02, np.where((cl == 'body') & pst, hf, 99))
            def rest(keep):
                """Beams lie on posts: the heads of the posts come with them, and a beam that would lie on nothing is not there yet."""
                K, at, heads = {}, [], {}
                for p in P.P: e = p['hi'] - p['lo']; q = (p['cl'] == 'body') & (np.maximum(e[:, 0], e[:, 1]) < .30) & (e[:, 2] > .5) & (p['lo'][:, 2] < hw + .05); at += [(*c[:2], z) for c, z in zip(((p['lo'] + p['hi']) / 2)[q], p['hi'][q, 2])]
                at = np.array(at).reshape(-1, 3); high, at = at[:, 2], at[:, :2]
                for p in P.P:
                    lo, hi = p['lo'], p['hi']; e = hi - lo; m = ((lo + hi) / 2)[:, :2]; q = keep(p); head = (p['cl'] == 'body') & (hi[:, 2] <= hf + .02) & (lo[:, 2] > hw) & (np.maximum(e[:, 0], e[:, 1]) < .7) & (e[:, 2] < .5)
                    heads[p['n']] = head & (np.abs(m[:, None] - at[None]).max(-1).min(1) < .06) if len(at) else head & False; q |= heads[p['n']]
                    for i in np.where(q & (np.maximum(e[:, 0], e[:, 1]) > 1.2) & (np.sort(e, 1)[:, 1] < .2) & (lo[:, 2] > hw - .2) & (p['cl'] == 'body'))[0]:      # a long beam needs something under both ends
                        a = int(e[i, 1] > e[i, 0])
                        for z in (lo[i, a] + .1, hi[i, a] - .1):
                            c = m[i].copy(); c[a] = z; q[i] &= bool((np.abs(at - c).max(-1)[high > lo[i, 2] - .4] < .45).any() or any((c > lo_[:2] - .25).all() and (c < hi_[:2] + .25).all() for lo_, hi_, *_ in rooms))
                    K[p['n']] = q
                ex = [((lo[0] + q[0], lo[1] + q[1], lo[2]), (hi[0] + q[2], hi[1] + q[3], min(hw, hi[2]))) for lo, hi, *_ in rooms for q in ((0, 0, 0, lo[1] - hi[1] + .13), (0, 0, lo[0] - hi[0] + .13, 0), (hi[0] - lo[0] - .13, 0, 0, 0), (0, hi[1] - lo[1] - .13, 0, 0))]
                ok = held((np.concatenate([p['lo'][K[p['n']]] for p in P.P]), np.concatenate([np.minimum(p['hi'], [9, 9, hf + .03])[K[p['n']]] for p in P.P])), ex, .05); n = 0
                for p in P.P:
                    q = K[p['n']]; w = np.where(q)[0]; e = (p['hi'] - p['lo'])[w]; q[w[~ok[n:n + len(w)] & ((np.maximum(e[:, 0], e[:, 1]) > .5) | heads[p['n']][w]) & (p['lo'][w, 2] > .4)]] = False; n += len(w)
                os.environ.get('DUMP') and print('stage 3 hw', round(float(hw), 2), 'hf', round(float(hf), 2), 'posts', len(at), 'not held', int((~ok).sum()))
                return lambda p: K[p['n']]
            raw4 = AGEN == 1 and wall in ('wattle', 'mud') and not sp.get('done4')
            soil(h, X0, X1, Y0, Y1, False); show3(k, P) if name in L3 else P.show(rest(keep) if AGEN < 3 and k == 3 else keep, face, top)
            if name in L3: hw = L3[name][k - 2]
            elif k < 4 or raw4:
                B = H.Blocks()
                for lo, hi, tag, col in rooms:
                    if lo[2] > hw - .05 and k < 4: continue
                    box(hi[0] - lo[0] - .04, hi[1] - lo[1] - .04, .03, ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + .012), mat('#b98e5c', 1, noise=.16, scale=6)); cap = hi[2]
                    if wall == 'wattle' and 'box' in tag: k > 2 and wattle(lo, hi, lo[2], min(hw, cap), P.dark, lo[2] + (.42 if k == 3 else .80) * (hw - lo[2]))
                    else: courses(B, lo, hi, lo[2], min(hw, cap), cap, P.dark, cols, bl, bh, th, rnd_='loft' in tag)
                B.done()
            if k == 4 and not raw4 and name not in L3:
                for lo, hi, tag, col in rooms: box(*(hi - lo), (lo + hi) / 2, mat(col if col[0] == '#' else '#8d6a50', 1))
            if k == 4 and AGEN < 3:
                for r in P.roofs: rafters(r[0], r[1], r[2])
            sides = sp.get('sides', 'SE')
            if k > 2 and sides: scaffold(X0, X1, Y0, Y1, sp.get('up', {}).get(k, (hw + .30) if k == 3 else (L3[name][3] or hw) - .04 if name in L3 else wt + .12), sides, load=lambda x, y, z: basket(x, y, z, cols if AGEN < 3 else None, .75), **sp.get('scaf', {}))
        put = sp.get('put') or put_default; put(k, ctx)
        return [o for o in bpy.data.objects if o not in before]
    return [(k, one) for k in range(1, sp.get('stages', 4) + 1)]


def f_z(r, q): return float((r[1][:3, :3] @ np.array(r[0](q, .3)) + r[1][:3, 3])[2])


def mend(n, way=''):
    """What stands against the near corner of a building that is being mended."""
    def go():
        h = n / 2 - .12
        if way == 'x': scaffold(-1.1, 1.1, -.42, .42, 1.55, 'S', step=.55)
        elif way == 'y': scaffold(-.42, .42, -1.1, 1.1, 1.55, 'E', step=.55, off=.12)
        else: scaffold(h - .34 * n, h, -h, -h + .34 * n, .95 + .16 * n, 'SE', off=.12); basket(h - .42 * n, -h - .06, .01, RAW[2]); mortar(h + .02, -h + .42 * n, .7)
    return go


for n_ in (2, 3, 4): THINGS['mend%d' % n_] = dict(fn=mend(n_), size=n_, up=150, only=True)
for w_ in 'xy': THINGS['mend' + w_] = dict(fn=mend(4, w_), size=4, up=150, only=True)


def put_default(k, c):
    """Heaps of material: on the plot itself before work begins, then in front of the walls, dwindling."""
    h, Y0, X0, X1 = c['h'], c['Y0'], c['X0'], c['X1']; yf = max(-h - .02, min(Y0 - .34, (Y0 - .2 - h) / 2)); big = h > 1.2; sp = SPEC.get(WHAT, {}).get('spots') or [(-h * .62, yf), (-h * .05, yf - .04), (h * .62, yf)]; a, b, e = sp
    flagpole(*SPEC.get(WHAT, {}).get('flag', (-h - .02, -h - .06)), 1.65 + .2 * h)
    if k == 1:
        q = h * .42
        if AGEN == 1: poles_heap(-q * .6, q * .9, h * 1.05, 5, 2, 2); poles_heap(q * 1.3, q * .2, h * .95, 5, 2, 90, .026, True); straw_heap(-q * 1.0, -q * .7, 5, 8); mortar(q * .35, -q * .9, 1.0); big and straw_heap(-q * .1, q * .1, 4, -20)
        if AGEN == 2: bricks_heap(-q, q * .7, 3 + big, 3, 4 + big, FIREDB); bricks_heap(q * .3, q * 1.0, 3, 2 + big, 3, FIREDB, rot=8); poles_heap(q * 1.35, -.1 * q, h * .9, 4, 2, 90); mortar(-q * .7, -q * .9, 1.1, '#d8ccb2', '#b8a98c'); basket(q * .25, -q * .8, .02, FIREDB, 1.1)
        if AGEN == 3: block_heap(-q, q * .7, 3, 2, 2 + big); block_heap(q * .8, q * 1.0, 2, 2, 2); block_heap(-q * .9, -q * .8, 2, 1, 1); tripod(q * .75, -q * .55, .95 + .2 * big, .30 + .08 * big); poles_heap(-q * .1, -q * .1, h * .7, 4, 1, 90)
        return
    if AGEN == 1:
        if k == 2: poles_heap(*a, h * .62, 5, 2, 0, .026, True); mortar(*e, .85); basket(*b, .02, None)
        if k == 3: mortar(*a, .95); basket(b[0], b[1], .02, None, 1.05); poles_heap(*e, h * .5, 4, 1, 0, .026, True)
        if k == 4: straw_heap(*a, 5, 6); basket(e[0], e[1], .02, None)
    if AGEN == 2:
        if k == 2: bricks_heap(*a, 2 + big, 2 + big, 3 + big, FIREDB); mortar(*e, .85, '#d8ccb2', '#b8a98c'); basket(*b, .02, FIREDB)
        if k == 3: bricks_heap(*a, 2 + big, 2, 2 + big, FIREDB); mortar(*b, .85, '#d8ccb2', '#b8a98c'); basket(*e, .02, FIREDB, 1.1)
        if k == 4: tile_heap(*a, 2 + big); basket(*b, .02, ['#b26643', '#a65c3a']); bricks_heap(*e, 1 + big, 1, 2, FIREDB)
    if AGEN == 3:
        if k == 2: block_heap(*a, 2 + big, 1 + big, 2); tripod(e[0], e[1], 1.0, .28)
        if k == 3: block_heap(*a, 2, 1 + big, 1 + big); basket(*b, .02, None)
        if k == 4: block_heap(*a, 1 + big, 1, 1); basket(*b, .02, STONEB)


def calm(sh):
    """A shadow without loose specks: a pixel keeps to what most of its neighbours are."""
    a = np.array(Image.fromarray(((sh > .25) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
    return a.astype(np.float32)


def pack_sheet(fr, W_, H0, AX, AY, colours_, wide, more):
    pal = palette_of([f[:2] for f in fr], colours_); x = y = row = 0; pos, ims = [], []
    for f in fr:
        im = sprite(*f, pal); b = im.getchannel('A').getbbox(); im = im.crop(b)
        if b[0] == 0 or b[1] == 0 or b[2] == W_ or b[3] == H0: print('CLIPPED', b, 'of', (W_, H0))
        if x + im.width > wide: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row))
    for p, im in zip(pos, ims): a.paste(im, p[:2])
    nm = WHAT + '_rise'
    if more is not None: save_png(a, os.path.join(OUT, nm + '.png')); json.dump({'group': 'rises', 'entry': {'file': nm + '.png', 'pixel': DENS, 'frames': pos, **more}}, open(os.path.join(OUT, nm + '.json'), 'w'))
    v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(colours(a)); v.convert('RGB').save(os.path.join(OUT, nm + '_view.png')); print('done', nm, a.size)
    [os.path.exists(q) and os.remove(q) for q in (TMP, TMP[:-3] + 'exr')]


def run_rise():
    t = THINGS[WHAT]; pa.rnd.seed(t.get('seed', 4)); n = t.get('size', 1); extra = 24
    W_ = int(n * 64 + t.get('side', 90)); W_ += W_ % 2; up, down = t.get('up', 150) + extra, n * 16 + 46; H0 = int(up + down); H0 += H0 % 2; AX, AY = W_ // 2 - 14, int(up); W_, H0, AX, AY = fit(W_, H0, AX, AY)
    g = scene(W_, H0, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 20)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
    spy(); t.get('only') or build_model(t); job = [(1, lambda k: (lambda b: (t['fn'](), [o for o in bpy.data.objects if o not in b])[1])(set(bpy.data.objects)))] if t.get('only') else stages(WHAT, g, t); only = [int(x) for x in os.environ['STAGE'].split(',')] if os.environ.get('STAGE') else None; fr = []
    for k, make in job:
        if only and k not in only: continue
        obs = make(k); bpy.context.view_layer.update(); rgb, cov, sh = render_layers(g, W_, H0); rgb, sol = crisp(rgb, cov); fr.append((unpink(np.clip(rgb, 0, 255)), sol, calm(sh)))
        for o in obs: bpy.data.objects.remove(o)
    if only: pack_sheet(fr, W_, H0, AX, AY, 64, 2048, None)
    else: pack_sheet(fr, W_, H0, AX, AY, t.get('rise_colours', 64), 2048, {})


# ------------------------------------------------------------------ walls: two stages for each of the 16 ways a piece can join its neighbours
def wall_piece(mask, k):
    if AGEN == 1:
        W.bank(0, 0, mask, .15 if k == 1 else .34)
        if k == 1:
            for i, (x, y) in enumerate(((-.1, -.14), (.16, .1), (-.2, .2))): ball(.09, mat(('#8a5f38', '#7a5232', '#9c7044')[i], 1, noise=.2, scale=12), None, (x, y, .15), (1.2, 1, .6), seg=10)
            rod((.0, 0, 0), (.02, .0, .72), .066, pole(), seg=12); rod((.12, -.2, .14), (.30, -.05, .66), .017, mat('#cfa060', .8), seg=6); box(.09, .03, .09, (.12, -.2, .16), mat('#54483f', .5, .3), rot=(20, 0, 30))
        else:
            W.fence(0, 0, mask); P = Parts(GROUND[0]); g = np.random.RandomState(mask)
            P.show(lambda p: np.array([c == 'body' and not (e[2] > .5 and max(abs(m[0]), abs(m[1])) > .06 and max(abs(m[0]), abs(m[1])) < .42 and int(max(abs(m[0]), abs(m[1])) / .125 + .5) % 2 == 0) or 'bank' in t.split() for c, e, m, t in zip(p['cl'], p['hi'] - p['lo'], (p['hi'] + p['lo']) / 2, p['tag'])]) | (p['hi'][:, 2] < .4))
            basket(.24, -.26, .06, None, .8)
        return
    (T2.wall if AGEN == 2 else (lambda: T5.wall4(mask)) if '_a4' in WHAT else lambda: W.wall3(mask))(); P = Parts(GROUND[0]); H_, c = {2: (.34, .72), 3: (.3925, .775)}[AGEN][k - 1], {2: .07, 3: .1275}[AGEN]      # the top of a course, a little over
    if '_a4' in WHAT: H_, c = (.3350, .8225)[k - 1], .1625
    def keep(p):
        lo, hi, cl = p['lo'], p['hi'], p['cl']; m = (lo + hi) / 2; e = hi - lo; drop = c * np.round(.75 + .75 * np.sin(m[:, 0] * 6.3 + 2 * mask + 1) * np.cos(m[:, 1] * 6.3 + mask)); small = e[:, 2] < .25
        return np.where(cl == 'core', True, np.where(small, hi[:, 2] < H_ + .03 - drop * (hi[:, 2] > H_ - 2.5 * c) + (0 if AGEN == 2 else .02), False))
    P.show(keep, None, lambda p, lab, v: np.where(p['cl'][lab] == 'core', H_ - 1.6 * c - .012 * next(i for i, q in enumerate(P.P) if q is p), np.where((p['hi'] - p['lo'])[lab][:, 1] > (p['hi'] - p['lo'])[lab][:, 0], p['hi'][lab][:, 2] - .008, 99) if '_a4' in WHAT else 99)); B = H.Blocks(); g = random.Random(mask * 3 + k)
    for i in range(7 if AGEN == 2 else 3):
        s_ = (.16, .10, .07) if AGEN == 2 else (.24, .17, .13); B.add(g.uniform(-.28, .28), g.uniform(-.28, .28), H_ - 1.6 * c + s_[2] / 2 + (.07 * (i % 2) if AGEN == 2 else .014 * i if AGEN == 3 else 0), *s_, FIREDB if AGEN == 2 else STONEB if '_a4' in WHAT else T3.GRAN, g.uniform(0, 180))
    B.done(); k == 2 and basket(g.uniform(-.1, .2), g.uniform(-.2, .1), H_ - 1.6 * c, FIREDB if AGEN == 2 else None, .85)


GROUND = [None]


def run_walls():
    up = 90 if AGEN != 2 else 96; W_, H0, AX, AY = fit(84, up + 26, 42, up); fr = []; spy(); masks = range(16) if AGEN != 2 else [0]
    if os.environ.get('MASKS'): masks = [int(x) for x in os.environ['MASKS'].split(',')]
    for m in masks:
        for k in (1, 2):
            pa.rnd.seed(40 + m); TAG.clear(); g = GROUND[0] = scene(W_, H0, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 20)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
            wall_piece(m, k); rgb, cov, sh = render_layers(g, W_, H0); fr.append((*crisp(rgb, cov), sh * 0))
    pack_sheet(fr, W_, H0, AX, AY, 56, 1100, {'per': 2} if len(masks) == 16 else {})


if __name__ == '__main__': run_walls() if WHAT.startswith('wall') else run_rise()
