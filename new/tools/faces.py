"""The faces of the soldiers on the buttons and in the panel, in HD (docs/next-work-11-laptop.md): head and shoulders with his own weapon upright beside him,
his horse, his elephant or his machine. The men are made as the leaders are (portrait.py, busts.py), animals and machines are the game's own models.

    python3 tools/blender/faces.py <outdir> <type> [<type> ...]        <outdir>/<type>.png, 192 x 192, and <type>_big.png

Everything beside the man is placed in the picture itself: x to the right, y up, z towards us, in parts of the picture's side from its middle.
The game's magenta (the owner's colour) is red here."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT, JOBS = os.path.abspath(sys.argv[1]), sys.argv[2:]; os.makedirs(OUT, exist_ok=True)
MACHINES = ('ram', 'stonethrower', 'mahashila', 'rathamusala', 'siegegun'); sys.argv = [sys.argv[0], OUT, (JOBS[0] + ':0') if JOBS[0] in (*MACHINES, 'caravan') else 'supplycart:0']
import numpy as np, bpy
from mathutils import Matrix, Vector
import portrait as P, busts as B, core
from core import mat, rod, tube, ball, mesh, joint, box, loft
from busts import who, does, rings, torque, pearls, cloak, bare_head, tresses, knot, lathe, tubes, beads, headgear, plain_neck
R = math.radians; SIDE, BIG = .40, 768; AZ, EL = 40, 4
RED, IVORY, GOLD, STEEL, WOOD, DARKW = '#b3202a', '#efe6d0', '#e0a540', '#c3cad2', '#8a5a30', '#5a3820'


# ------------------------------------------------------------------ the stage
def stage():
    s = P.studio(dict(suns=[(AZ - 34, 40, 4.0, '#ffecd0', 4), (AZ + 150, 34, 2.6, '#dfe9ff', 6), (AZ + 60, 8, .9, '#c8d2ff', 20)], low='#8a8a96', high='#c8ccdc', fill=.60), BIG, BIG, 72, AZ)
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.cycles.use_denoising = True; s.render.image_settings.color_mode = 'RGBA'; s.render.threads_mode = 'FIXED'; s.render.threads = 6; core.MATS.clear()
    try:
        q = bpy.context.preferences.addons['cycles'].preferences; q.compute_device_type = 'OPTIX'; q.get_devices(); on = [setattr(d, 'use', d.type == 'OPTIX') or d.type == 'OPTIX' for d in q.devices]
        if any(on): s.cycles.device = 'GPU'
    except Exception as e: print('no card', e)
    a, e = R(AZ), R(EL); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); k = s.camera; k.data.type = 'ORTHO'; k.data.dof.use_dof = False; k.data.ortho_scale = SIDE; k.data.clip_end = 100; r = Vector((-math.sin(a), math.cos(a), 0)); u = d.cross(r); return s, k, r, u, d


class Picture:
    def __init__(s, x=.06, eye=.05, big=1.):
        """x, eye: where the eyes of the man are in the picture; big: his size."""
        global SIDE
        s.side = SIDE / big; s.scene, s.cam, s.r, s.u, s.d = stage(); s.cam.data.ortho_scale = s.side; e = Vector((.09, 0, 1.616)); s.mid = e - s.r * (x * s.side) - s.u * (eye * s.side); s.cam.location = s.mid + s.d * 20; s.cam.rotation_euler = (-s.d).to_track_quat('-Z', 'Y').to_euler(); s.root = {}
    def frame(s, z=0.):
        """An empty whose measure is the picture's: x right, y up, z to us."""
        j = joint(); M = Matrix((s.r, s.u, s.d)).transposed().to_4x4(); M.translation = s.mid + s.d * (z * s.side); j.matrix_world = M @ Matrix.Scale(s.side, 4); return j
    def set(s, objs, anchor, at, size, az, el, roll=0.):
        """A model of the game: its point anchor lies at at = (x, y, z) in the picture; size: how much of the picture one unit fills; az, el: the side from which we see it."""
        a, e = R(az), R(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); r = Vector((-math.sin(a), math.cos(a), 0)); V = Matrix((r, d.cross(r), d)).to_4x4(); j = s.frame(); W = j.matrix_world @ Matrix.Translation(at) @ Matrix.Rotation(R(roll), 4, 'Z') @ Matrix.Scale(size, 4) @ V @ Matrix.Translation(-Vector(anchor)); bpy.data.objects.remove(j)
        bpy.context.view_layer.update(); top = joint()
        for o in objs:
            if o.parent is None and o != top: w = o.matrix_world.copy(); o.parent = top; o.matrix_parent_inverse = Matrix(); o.matrix_world = w
        top.matrix_world = W; return top


def new(before): return [o for o in bpy.data.objects if o not in before]


# ------------------------------------------------------------------ hands and weapons, in the measure of the picture
def grip(pic, x, y, z, m, turn=0, sleeve=None, arm=(.20, -.30), size=.88, lean=0):
    """A closed hand round an upright thing at (x, y), the forearm goes down to the edge of the picture."""
    V, F = P.fist(1.5, .12); at = V.copy(); V = V * (.01 / pic.side) * size; c, s_ = math.cos(R(turn)), math.sin(R(turn)); X = np.array((-c, 0, s_)); Y = np.array((s_, 0, c)); q = V[:, :1] * X + V[:, 1:2] * -Y + V[:, 2:] * np.array((0, 1., 0)); N = P.normals(q, F); F = F if (N * (q - q.mean(0))).sum() > 0 else F[:, ::-1]
    zo = np.zeros_like(V); zo[:, 0] = .30; o = P.flat_mesh('hand', q, F, m['skin'], dict(at=at, zone=zo)); f = pic.frame(z); o.parent = f; o.location = (x, y, 0); o.rotation_euler = (0, 0, R(lean)); wr = V3(x, y, 0) + V3(*(np.array((-8.2, -.6, 0)) @ np.stack([X, -Y, (0, 1., 0)])) * (.01 / pic.side) * size); e = V3(wr.x + arm[0] * 1.9, y + arm[1] * 1.9, -.05)
    sk = mat('#a86c42', .6); d = (e - wr).normalized(); k = m['skin']; b0 = set(bpy.data.objects); rod(wr - d * .012, wr + d * .10, .047 * size, m['skin_plain'], f, .060 * size, 28); rod(wr + d * .10, e, .060 * size, m['skin_plain'], f, .082 * size, 28); ball(.047 * size, m['skin_plain'], f, wr - d * .012, seg=24); ball(.060 * size, m['skin_plain'], f, wr + d * .10, seg=24)
    if sleeve: rod(wr + d * .05, e, .072 * size, mat(sleeve, .85), f, .100 * size, 28); rod(wr + d * .045, wr + d * .062, .076 * size, mat(GOLD, .4, .5), f, .076 * size, 28)
    return o
V3 = lambda *a: Vector(a)


def blade(f, pts, m, thick=.010):
    """A flat blade with a ridge: pts = (y, half width, x of its middle)."""
    v, g = [], []
    for y, w, x in pts: v += [(x - w, y, 0), (x, y, thick), (x + w, y, 0), (x, y, -thick)]
    for i in range(len(pts) - 1): g += [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for k in range(4)]
    return mesh(v, g, m, f, smooth=False)


def metal(): return mat(STEEL, .30, .55)
def brass(): return mat('#e8b04a', .32, .6)


def spear(pic, x, z=.12, top=.44, tassel=RED, wood=WOOD, size=1., low=-.6, lean=0.):
    f = pic.frame(z); f.rotation_mode = 'QUATERNION'; k = joint(f, (x, 0, 0)); k.rotation_euler = (0, 0, R(lean)); L = .25 * size; w = .040 * size; b = top - L
    rod((0, low, 0), (0, b + .02, 0), .0165 * size, mat(wood, .6, noise=.25, scale=14, grain=(6, .6, 6)), k, seg=20); blade(k, [(b + L * t, w * q, 0) for t, q in ((0, .30), (.10, .62), (.25, .96), (.38, 1.), (.60, .78), (.82, .42), (1, .0))], metal(), .014 * size); rod((0, b - .045, 0), (0, b + .02, 0), .022 * size, brass(), k, .016 * size, 20)
    if tassel:
        for i in range(15): a = 2 * math.pi * i / 15; tube([(.018 * math.cos(a), b - .04, .018 * math.sin(a)), (.036 * math.cos(a), b - .075, .036 * math.sin(a)), (.030 * math.cos(a + .3), b - .135, .030 * math.sin(a + .3))], .009, mat(tassel, .85), k)
    return k


def sword(pic, x, y, z=.14, top=.44, w=.036, lean=0., curve=0., wide=1.25, guard='#e8b04a'):
    """The straight broad sword of old India, wider towards its tip; curve > 0: the bent sabre."""
    f = pic.frame(z); k = joint(f, (x, y, 0)); k.rotation_euler = (0, 0, R(lean)); L = top - y; T = (0, .15, .35, .55, .72, .85, .94, 1.); W = (.92, .86, .84, .92, 1.05 * wide / 1.1, wide, .80, .02) if not curve else (.9, .9, .88, .86, .84, .74, .5, .02)
    blade(k, [(.075 + (L - .075) * t, w * q, -curve * t * t) for t, q in zip(T, W)], metal(), .011); rod((-.066, .070, 0), (.066, .070, 0), .013, mat(guard, .32, .6), k); ball(.017, mat(guard, .32, .6), k, (-.068, .070, 0)); ball(.017, mat(guard, .32, .6), k, (.068, .070, 0)); rod((0, -.06, 0), (0, .07, 0), .016, mat('#5a1a1c', .7), k); ball(.030, mat(guard, .32, .6), k, (0, -.072, 0), (1, .6, 1)); return k


def bow(pic, x, y, z=.12, h=.45, bend=.115, string=True):
    """A bamboo longbow, its back to the left."""
    f = pic.frame(z); k = joint(f, (x, y, 0)); q = [(-bend * (1 - (t * 1.0) ** 2) + (.030 * max(0, abs(t) - .86) / .14), h * t, 0) for t in np.linspace(-1, 1, 41)]
    v = [Vector(p) for p in q]
    for i in range(40): t = abs(i - 19.5) / 20; rod(v[i], v[i + 1] + (v[i + 1] - v[i]) * .1, .0185 - .007 * t, mat('#c98f3e', .5, noise=.2, scale=16), k, .0185 - .007 * t, 14)
    for i in (3, 9, 14, 26, 31, 37): tube([v[i], v[i + 1]], .0205 - .004 * abs(i - 20) / 20, mat(RED, .7), k)
    tube([v[1], v[-2]], .0050, mat('#f3ead2', .8), k); return k


def arrows(pic, x, y, z=-.30, n=5):
    """The feathered ends of the arrows over his shoulder, and the mouth of the quiver."""
    f = pic.frame(z); k = joint(f, (x, y, 0)); k.rotation_euler = (0, 0, R(-20)); g = np.random.RandomState(3); rod((0, -.30, 0), (0, 0, 0), .050, mat('#7a4622', .7), k, .060, 24); rod((0, -.030, 0), (0, .0, 0), .064, mat(GOLD, .4, .5), k, .064, 24)
    for i in range(n):
        a = (i - (n - 1) / 2) * .022; o = Vector((a, 0, .012 * (i % 2))); t = Vector((a * 1.9, .15 + .018 * (i % 3), .02 * (i % 2))); rod(o, t, .0055, mat('#c9a05a', .7), k); d = (t - o).normalized(); c = mat((IVORY, RED)[i % 2], .8)
        for s in (-1, 1): n_ = Vector((d.y, -d.x, 0)) * s; mesh([t - d * .075, t - d * .065 + n_ * .017, t - d * .005 + n_ * .017, t], [(0, 1, 2, 3)], c, k, smooth=False).modifiers.new('t', 'SOLIDIFY').thickness = .004


def gun(pic, x, y, z=.14, top=.44, lean=0.):
    """A matchlock, muzzle up, stock down."""
    f = pic.frame(z); k = joint(f, (x, y, 0)); k.rotation_euler = (0, 0, R(lean)); L = top - y; st = mat('#7a4626', .5, noise=.25, scale=12, grain=(5, .6, 5)); ir = mat('#8d96a3', .32, .6)
    rod((0, -.12, .010), (0, L, .010), .0155, ir, k, .0135, 20); rod((0, L - .025, .010), (0, L, .010), .021, ir, k, .021, 20); rod((0, L - .003, .010), (0, L + .0015, .010), .0095, mat('#15110f', 1), k, .0095, 16)
    v = [(.012, -.44, .030), (.010, -.30, .025), (.006, -.16, .024), (.004, .0, .021), (.003, L * .55, .018), (.003, L * .82, .015)]
    for (a, b, r_), (c, d, q) in zip(v, v[1:]): rod((a + .012, b, -.004), (c + .012, d, -.004), r_, st, k, q, 18)
    for t in (.12, .40, .66, .80): rod((.004, L * t, .004), (.004, L * t + .014, .004), .024, brass(), k, .024, 20)
    tube([(-.01, -.10, .03), (-.045, -.07, .035), (-.050, -.03, .03), (-.03, -.005, .03)], .0075, ir, k); ball(.010, mat('#ff7a1e', .5), k, (-.026, .004, .03)); return k


# ------------------------------------------------------------------ the men
def band_cloth(f, col='turban', z=4.4):
    """A cloth bound round the brow, its ends behind."""
    lathe(f, 'cloth_brow', col, [(10.2, z), (10.9, z + .5), (10.9, z + 2.2), (10.2, z + 2.7)], tilt=2.4)


def plain(f):
    """No jewel, no gold thread, no gold collar: he is no lord. And no skin that looks through the shirt."""
    [f.solid.pop(q, None) for q in ('gold_leaf', 'pearl_leaf')]; f.strands.pop('plume', None)
    for q in ('cloth_turban', 'cloth_strap'):
        if q in f.solid: a = f.solid[q][3]; a.update(gold=np.zeros(len(f.solid[q][0]))) if 'gold' in a else 0
    if 'gold_edge' in f.solid: f.solid['gold_edge'] = (*f.solid['gold_edge'][:2], 'robe', {})
    for q, low in (('skin_chest', 147.5), ('skin_head', 147.)):
        if q in f.solid: V, F, mt, at = f.solid[q]; f.solid[q] = (V, F[(V[F][:, :, 2] > low).all(1)], mt, at)


def shawl(f, mat='robe', sd=1, start=6.5, out=1.5):
    """A cloth over one shoulder, its edge cut clean through the faces."""
    V, F, N = f.shell; T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; T = T[(V[T][:, :, 2] > 118).all(1) & (V[T][:, :, 1] * sd > start - 4).all(1)]
    g = np.minimum(V[:, 1] * sd - (start + .30 * np.clip(V[:, 0], -9, 9) + .14 * np.clip(152 - V[:, 2], 0, 40)), 1.6 * (np.hypot(V[:, 0], V[:, 1]) - 9.5))
    q = V + N * (out + .95 * np.sin(1.15 * V[:, 1] + .35 * V[:, 0]) + .3 * np.sin(2.7 * V[:, 1] - .8 * V[:, 0]))[:, None]; pts, tri, cut = [*q], [], {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cut: t = g[a] / (g[a] - g[b]); cut[k] = len(pts); pts.append(q[a] + (q[b] - q[a]) * t)
        return cut[k]
    for t in T:
        p = [int(i) for i in t]; on = [g[i] > 0 for i in p]; n = sum(on)
        if n == 3: tri.append(p)
        elif n == 1: i = on.index(True); a, b, c = p[i], p[i - 2], p[i - 1]; tri.append([a, mid(a, b), mid(a, c)])
        elif n == 2: i = on.index(False); a, b, c = p[i], p[i - 2], p[i - 1]; x, y = mid(b, a), mid(c, a); tri += [[x, b, c], [x, c, y]]
    W = np.array(pts); f.solid['cloth_cloak'] = (W, np.array(tri), mat, dict(at=W))


def small_knot(f):
    knot(f)
    for q in ('hair_knot', 'cloth_knot', 'gold_knot'):
        if q in f.solid: V, *w = f.solid[q]; lo = V.min(0) * (0, 0, 1) + V.mean(0) * (1, 1, 0); f.solid[q] = (lo + (V - lo) * .72 - (0, 0, .9), *w)


def feather(f):
    """A band round the brow and one tall feather in it."""
    lathe(f, 'cloth_brow', 'turban', [(10.0, 5.2), (10.9, 5.6), (10.9, 7.4), (10.0, 7.8)], tilt=3.4); B.plumes(f, 'white', at=((2.5, -7.6, 7.),), high=8.2, wide=2.4, lean=-.35)


def bare_chest(f):
    """Only a string of beads on the skin."""
    f.solid['cloth_body'] = (*f.solid['cloth_body'][:2], 'skin', dict(at=f.solid['cloth_body'][0], zone=f.solid['cloth_body'][0] * 0)); [f.solid.pop(q, None) for q in list(f.solid) if q.startswith('cloth_sleeve') or q in ('gold_edge', 'cloth_collar')]; pearls(f, 1, drop=5.)


def man(name, **k):
    k = {**dict(red='#c0232c', curl=.25), **k}; sh = k.pop('shawl', False); k['parts'] = (plain, *k.get('parts', ())); st = k.pop('strap', False); c = dict(who(**k), strap=st); worn = c['extra']
    def go(f, m): worn(f, m); f.solid.pop('cloth_cloak', None); shawl(f) if sh else None
    c['extra'] = go; B.CAST['x_' + name] = c; return 'x_' + name


def bust(name, turn=14, gaze=(1, .30, 0)):
    c = B.CAST[name]; P.PEOPLE[name] = {**P.PEOPLE['pratap'], 'hat': 'turban', 'dark': 1.6, 'white': '#f0e6d6', **{a: b for a, b in c.items() if a not in ('turn', 'nod', 'az', 'z', 'high', 'x', 'y', 'gaze')}}; B.own(P, name); b = P.Bust(name, turn=turn, nod=c.get('nod', 2), gaze=gaze, detail=1)
    m = {o.data.materials[0].name.split('.')[0]: o.data.materials[0] for o in b.objects if o.data.materials}; m['skin'] = m.get('skin'); m['skin_plain'] = mat(c['skin'], .6); return b, m


tq = does(torque, .55); lg = [does(rings, 1.5, .26)]
WHO = dict(
    villager=dict(hat='turban', face='soft', beard_='none', skin='#a4683c', age=38, cloth='#ecdcb4', red='#f0e6d0', robe='#b3202a', shawl=True, tache=.55, curl=0., brow=.7, lean=0.),
    spearman=dict(hat='turban', face='hard', beard_='short', skin='#8f5a34', age=30, cloth='#2f7f96', body='quilt', two='#1d4a5c', robe='#e0a540', parts=lg, curl=.1),
    swordsman=dict(hat='turban', face='broad', beard_='full', skin='#a4683c', age=36, cloth='#c98f34', body='scale', two='#7a4a16', robe='#8e1f16', curl=.8),
    archer=dict(hat='hair', face='young', beard_='none', skin='#96603a', age=22, cloth='#ecdcb4', robe='#b3202a', shawl=True, tache=.32, curl=0., brow=.75, parts=[small_knot] + lg),
    guardsman=dict(hat='helm', face='proud', beard_='full', skin='#b57c4c', age=40, cloth='#9aa3ad', mail=False, body='plates', two='#59626e', robe='#b3202a', metal='#aab4c0', curl=.4),
    horseman=dict(hat='turban', face='proud', beard_='full', skin='#a4683c', age=34, cloth='#c98f34', body='scale', two='#7a4a16', robe='#8e1f16', parts=lg, curl=.6),
    scout=dict(hat='turban', face='lean', beard_='none', skin='#a8703f', age=26, cloth='#efe4c8', red='#f0e6d0', robe='#b3202a', shawl=True, tache=.5, curl=.2),
    chariot=dict(hat='turban', face='young', beard_='none', skin='#96603a', age=28, cloth='#c98f34', body='scale', two='#7a4a16', robe='#e0932c', shawl=True, parts=lg, tache=.8),
    elephant=dict(hat='turban', face='broad', beard_='short', skin='#a4683c', age=32, cloth='#c98f34', body='scale', two='#7a4a16', robe='#8e1f16', shawl=True, parts=lg),
    warelephant=dict(hat='helm', face='hard', beard_='full', skin='#a8703f', age=38, cloth='#c98f34', body='scale', two='#7a4a16', robe='#8e1f16', shawl=True, metal='#aab4c0'),
    matchlockman=dict(hat='turban', face='lean', beard_='point', skin='#b57c4c', age=34, cloth='#b3202a', red='#f0e6d0', robe='#e0a540', tache=.8),
    cannon=dict(hat='turban', face='broad', beard_='short', skin='#96603a', age=38, cloth='#b3202a', red='#f0e6d0', robe='#e0a540', parts=lg),
    javelin=dict(hat='hair', face='young', beard_='none', skin='#7f4c2d', age=22, cloth='#7f4c2d', robe='#5a2a18', tache=.3, curl=0., brow=.8, parts=[feather, bare_chest]),
    vaidya=dict(hat='turban', face='soft', beard_='long', skin='#b57c4c', age=62, cloth='#f0eadc', red='#f3efe4', robe='#3f7a3a', shawl=True, grey='old', curl=0., brow=.7, lean=0.),
    caravan=dict(hat='turban', face='soft', beard_='short', skin='#96603a', age=44, cloth='#ecdcb4', red='#e0932c', robe='#8e1f16', shawl=True, curl=.2),
    ram=dict(hat='turban', face='broad', beard_='none', skin='#7f4c2d', age=32, cloth='#d9b777', robe='#8e1f16', parts=lg, tache=1.1),
    rathamusala=dict(hat='helm', face='hard', beard_='short', skin='#8f5a34', age=36, cloth='#8a5a30', body='plates', two='#4a2f1a', robe='#b3202a', metal='#c9973e'),
    mahashila=dict(hat='turban', face='lean', beard_='full', skin='#96603a', age=46, cloth='#e9dcbc', robe='#b3202a', shawl=True, grey='grey', curl=.2),
    siegegun=dict(hat='turban', face='proud', beard_='full', skin='#b57c4c', age=42, cloth='#b3202a', red='#f0e6d0', robe='#e0a540', curl=.7),
    stonethrower=dict(hat='turban', face='broad', beard_='full', skin='#a4683c', age=44, cloth='#b3202a', red='#f3ead2', robe='#e0a540', curl=.3),
)


# ------------------------------------------------------------------ the pictures
def game(kind, anim='idle', i=0, coat=None, bare=False):
    """An animal or a machine of the game as it stands there, without its men (and without cattle)."""
    b = set(bpy.data.objects); import people as pe, gunpowder
    if kind in MACHINES: import siege; J = siege.own.Unit(kind)
    elif kind == 'cannon': J = gunpowder.Cannon()
    elif kind == 'caravan': import newcarts; J = newcarts.caravan()(); J = J() if isinstance(J, type) else J
    else:
        import mounted, horse; H = horse.Beast
        if coat or bare:
            class Own(H):
                def __init__(q, k, c, *a, **b_): H.__init__(q, k, coat or c, *a, **b_)
            if bare: Own.collar = Own.crupper = lambda *a, **b_: None
            horse.Beast = Own
        J = mounted.Mounted(kind); horse.Beast = H
    J.pose(anim, i, 1, 0); bpy.context.view_layer.update(); o = new(b); gone = list(getattr(J, 'lines', ()))
    men = [q[0] for q in getattr(J, 'riders', ())] + list(getattr(J, 'men', {}).values() if isinstance(getattr(J, 'men', None), dict) else [q[0] if isinstance(q, (tuple, list)) else q for q in getattr(J, 'men', ()) or ()]) + list(getattr(J, 'crew', None) or ())
    for q in men:
        for t in ('root', 'loose', 'pool'):
            if isinstance(q, dict) and t in q: gone += [q[t], *q[t].children_recursive]
    x = getattr(J, 'oxen', None)
    if x: x = x if isinstance(x, (list, tuple)) else [x]; [gone.extend([getattr(c, 'root', c), *getattr(c, 'root', c).children_recursive]) for c in x if hasattr(getattr(c, 'root', c), 'children_recursive')]
    for q in gone: q.hide_render = True
    if os.environ.get('LIST'): print('ATTR', kind, {k: type(v).__name__ for k, v in vars(J).items()})
    return J, o


def solo(name, x=.07, **k): p = Picture(x=x, **k); return (p, *bust(man(name, **WHO[name])))


def do_villager():
    p, b, m = solo('villager'); f = p.frame(.14); k = joint(f, (-.33, 0, 0)); w = mat(WOOD, .6, noise=.25, scale=14, grain=(6, .6, 6)); rod((0, -.6, 0), (0, .40, 0), .019, w, k, seg=20)
    h = mesh([(.015, .43, .012), (.015, .345, .012), (.060, .325, .012), (.135, .235, .010), (.165, .285, .008), (.105, .400, .010), (.060, .435, .012)], [tuple(range(7))], metal(), k, smooth=False); h.modifiers.new('t', 'SOLIDIFY').thickness = .022; rod((0, .335, 0), (0, .445, 0), .030, mat('#6e7680', .4, .5), k, .030, 20); grip(p, -.33, -.20, .14, m, sleeve='#ecdcb4'); return p


def do_spearman(): p, b, m = solo('spearman'); spear(p, -.34, size=1.15); grip(p, -.34, -.20, .12, m, sleeve='#2f7f96'); return p
def do_swordsman(): p, b, m = solo('swordsman'); sword(p, -.335, -.145, w=.040); grip(p, -.335, -.185, .14, m, sleeve='#c98f34'); return p
def do_archer(): p, b, m = solo('archer', x=.085, eye=-.01, big=.90); bow(p, -.265, -.02, h=.45); grip(p, -.375, -.05, .12, m, arm=(.16, -.42)); arrows(p, .40, .08); return p


def do_guardsman():
    p, b, m = solo('guardsman', eye=.0, big=.92); sword(p, -.345, -.145, w=.036, wide=1.0); grip(p, -.345, -.185, .14, m, sleeve='#9aa3ad'); return p


def do_matchlockman(): p, b, m = solo('matchlockman'); gun(p, -.335, -.12); grip(p, -.335, -.24, .16, m, sleeve='#b3202a'); return p


def do_javelin():
    p, b, m = solo('javelin', eye=.02, big=.92); [spear(p, -.33 + q, z=z, size=.72, top=t, lean=a, tassel=None) for q, z, t, a in ((-.012, .11, .36, 9), (.0, .13, .43, 0), (.012, .10, .37, -9))]; grip(p, -.33, -.20, .13, m); return p


def do_vaidya():
    """The mortar with herbs in his hand."""
    p, b, m = solo('vaidya', x=.09); f = p.frame(.15); k = joint(f, (-.29, -.22, 0)); grip(p, -.29, -.235, .15, m, sleeve='#f0eadc'); br = mat('#c9803a', .35, .55)
    prof = [(0, 0), (.075, .0), (.078, .015), (.045, .035), (.050, .055), (.100, .095), (.118, .150), (.122, .190), (.134, .205), (.120, .210), (.105, .185), (.0, .17)]; n = 40; v = [(r_ * math.cos(2 * math.pi * i / n), y, r_ * math.sin(2 * math.pi * i / n)) for r_, y in prof for i in range(n)]; mesh(v, [(a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i) for a in range(len(prof) - 1) for i in range(n)], br, k)
    g = np.random.RandomState(5); rod((.055, .13, .0), (.115, .40, .02), .019, br, k, .026, 20); ball(.034, br, k, (.117, .41, .02))
    for i in range(9):
        a = R(g.uniform(-52, 30)); L = g.uniform(.20, .33); o = Vector((g.uniform(-.07, .04), .18, g.uniform(-.04, .06))); t = o + Vector((math.sin(a) * L, math.cos(a) * L, g.uniform(-.03, .05))); c = mat(('#3f8a34', '#59a83e', '#2f6e2c')[i % 3], .6); tube([o, o.lerp(t, .5) + Vector((.01, .01, 0)), t], .0065, c, k)
        for q in np.linspace(.35, 1, 5):
            e = o.lerp(t, q); d = (t - o).normalized(); nn = Vector((d.y, -d.x, 0))
            for s_ in (-1, 1): z = (d * .5 + nn * s_).normalized() * .062; w_ = Vector((-z.y, z.x, 0)).normalized() * .019; mesh([e, e + z * .5 + w_, e + z, e + z * .5 - w_], [(0, 1, 2, 3)], c, k, smooth=False).modifiers.new('t', 'SOLIDIFY').thickness = .004
    return p


def rider(name, kind, pic, anchor, at, size, az, el, roll=0., **k): p, b, m = solo(name, **pic); J, o = game(kind, **k); p.set(o, anchor, at, size, az, el, roll); return p, b, m
def do_horseman(): p, b, m = rider('horseman', 'horseman', dict(x=.14, eye=.09, big=.78), (.80, 0, 1.30), (-.22, -.03, .5), .86, -38, 5); spear(p, .425, z=-.3, size=.9, top=.45); return p
def do_scout(): return rider('scout', 'horseman', dict(x=.14, eye=.09, big=.78), (.80, 0, 1.30), (-.22, -.03, .5), .86, -38, 5, coat='#c8994f', bare=True)[0]
def do_chariot(): p, b, m = rider('chariot', 'chariot', dict(x=.20, eye=.17, big=.66), (.9, 0, 1.0), (-.25, -.06, .5), .46, -52, 8); return p
def do_elephant(): p, b, m = rider('elephant', 'elephant', dict(x=.17, eye=.22, big=.58), (.95, 0, 1.15), (-.12, -.12, .5), .50, -42, 6); spear(p, .43, z=-.3, size=.85, top=.46); return p
def do_warelephant(): p, b, m = rider('warelephant', 'warelephant', dict(x=.12, eye=.17, big=.58), (.95, 0, 1.15), (-.14, -.14, .5), .50, -42, 6); bow(p, .33, .18, z=-.2, h=.27, bend=-.11); return p
def do_cannon(): return rider('cannon', 'cannon', dict(x=.17, eye=.14, big=.72), (.3, 0, .45), (-.10, -.20, .6), .62, -35, 14)[0]
def do_caravan(): return rider('caravan', 'caravan', dict(x=.18, eye=.12, big=.74), (-.5, 0, .85), (-.17, -.06, .6), .50, -32, 12)[0]
def machine(n, anchor=(0, 0, .9), at=(-.16, -.08, .8), size=.21, az=-32, el=16, **k): return rider(n, n, dict(x=.25, eye=.10, big=.74), anchor, at, size, az, el, **k)[0]
def do_ram(): return machine('ram', at=(-.18, -.10, .8))
def do_rathamusala(): return machine('rathamusala', at=(-.21, -.12, .8), size=.18)
def do_mahashila(): return machine('mahashila', at=(-.18, -.12, .8), size=.19)
def do_siegegun(): return machine('siegegun', at=(-.13, -.12, .8), size=.235)
def do_stonethrower(): return machine('stonethrower', at=(-.24, -.14, .8), size=.165)


def finish(p, name):
    from PIL import Image, ImageFilter
    raw = os.path.join(OUT, name + '_raw.png'); p.scene.render.filepath = raw; bpy.ops.render.render(write_still=True); a = np.array(Image.open(raw).convert('RGBA')).astype(float); os.remove(raw)
    a[..., 2] -= np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, 255) * .88 * (a[..., 2] > a[..., 1] + 12); al = a[..., 3] / 255; k = np.clip(al * 1.0, 0, 1); lum = a[..., :3] @ (.3, .59, .11) / 255; c = np.clip(lum + .55 * lum * (1 - lum) * (2 * lum - .75), 0, 1); a[..., :3] = np.clip(a[..., :3] * (c / np.maximum(lum, 1e-3))[..., None], 0, 255)
    from scipy import ndimage as nd
    on = al > .5; lab, n = nd.label(on); sz = nd.sum(on, lab, range(1, n + 1)); on = np.isin(lab, [i + 1 for i, q in enumerate(sz) if q > 160]); al = al * nd.binary_dilation(on, iterations=2); r = 4.6 * BIG / 192; pad = 40; d = nd.distance_transform_edt(~np.pad(on, pad))[pad:-pad, pad:-pad]; rim = np.clip(r - d + .5, 0, 1); ink = np.array((30, 18, 12.)); A = np.maximum(al, rim); C = (a[..., :3] * al[..., None] + ink * (A - al)[..., None]) / np.maximum(A, 1e-3)[..., None]
    q = np.dstack([C * A[..., None], A * 255]); im = Image.merge('RGBA', [Image.fromarray(np.clip(q[..., i], 0, 255).astype(np.uint8)) for i in range(4)]); s = np.array(im.resize((192, 192), Image.LANCZOS)).astype(float); s[..., :3] = np.clip(s[..., :3] / np.maximum(s[..., 3:], 1) * 255, 0, 255); s = Image.fromarray(s.astype(np.uint8)); L = s.convert('RGB').filter(ImageFilter.UnsharpMask(1.0, 70, 0)); L.putalpha(s.getchannel('A')); L.save(os.path.join(OUT, name + '.png')); g = Image.new('RGB', (BIG, BIG), (74, 48, 28)); Image.fromarray(np.dstack([np.clip(C, 0, 255), A * 255]).astype(np.uint8)).save(os.path.join(OUT, name + '_big.png'))


if __name__ == '__main__':
    for n in JOBS: finish(globals()['do_' + n](), n); print('END', n, flush=True)
