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
    elif kind == 'camelgun': import camelgun; J = camelgun.CamelGun(); J.men = [J.J]
    elif kind == 'caravan': sys.argv[2:] = ['caravan:0']; import newcarts; J = newcarts.caravan()(); J = J() if isinstance(J, type) else J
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
def no_javelins(J, objs):
    import bmesh
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        z = [(o.matrix_world @ v.co).z for v in o.data.vertices]
        if z and max(z) > 1.95: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z > 1.72 and (o.matrix_world @ v.co).x < .3], context='VERTS'); bm.to_mesh(o.data); bm.free()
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


# ------------------------------------------------------------------ all other kinds
def F_(p, x, y, z=.14, lean=0): f = p.frame(z); k = joint(f, (x, y, 0)); k.rotation_euler = (0, 0, R(lean)); return k
def wood_(c=WOOD): return mat(c, .6, noise=.25, scale=14, grain=(6, .6, 6))
def slab(k, pts, t, m, z=0.): o = mesh([(x, y, z) for x, y in pts], [tuple(range(len(pts)))], m, k, smooth=False); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = t; q.offset = 0; return o


def pennant(p, x, y, z, side=1, c=RED, w=.17, h=.085):
    f = p.frame(z); n = 14; v = [(x + side * w * i / n, y + h * (.5 - .32 * i / n) * s_ - .02 * i / n, .018 * math.sin(5 * i / n)) for i in range(n + 1) for s_ in (1, -1)]; mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat(c, .8), f).modifiers.new('t', 'SOLIDIFY').thickness = .006


def axe(p, x, y=0):
    k = F_(p, x, 0); rod((0, -.6, 0), (0, .41, 0), .019, wood_(), k, seg=20); slab(k, [(-.02, .39), (.05, .385), (.135, .43), (.155, .34), (.135, .245), (.05, .30), (-.02, .30)], .026, metal()); return k
def hammer(p, x):
    k = F_(p, x, 0); rod((0, -.6, 0), (0, .38, 0), .019, wood_(), k, seg=20); box(.20, .095, .09, (.01, .37, 0), mat('#7d8794', .4, .5), k); return k
def club(p, x): k = F_(p, x, 0); rod((0, -.6, 0), (0, .10, 0), .020, wood_(DARKW), k, .030, 20); rod((0, .10, 0), (0, .38, 0), .030, wood_(DARKW), k, .050, 20); ball(.050, wood_(DARKW), k, (0, .38, 0)); [ball(.012, mat('#8d96a3', .4, .5), k, (.047 * math.cos(a), y, .047 * math.sin(a))) for y in (.22, .29, .36) for a in np.linspace(.3, 6.5, 7)]
def oar(p, x): k = F_(p, x, 0); rod((0, -.6, 0), (0, .20, 0), .018, wood_(), k, seg=20); slab(k, [(-.02, .16), (.02, .16), (.055, .22), (.060, .36), (.035, .43), (-.035, .43), (-.060, .36), (-.055, .22)], .022, wood_('#c08a4a')); rod((-.058, .33, 0), (.058, .33, 0), .013, mat(RED, .7), k)
def sickle(p, x):
    k = F_(p, x, 0); a = np.linspace(R(-60), R(165), 16); rod((0, -.30, 0), (0, .07, 0), .020, wood_(), k, seg=20); c = Vector((.085, .245, 0)); out = [(c.x - .155 * math.sin(R(35) + t) , c.y - .155 * math.cos(R(35) + t)) for t in np.linspace(0, R(215), 18)]; inn = [(c.x - q * math.sin(R(35) + t), c.y - q * math.cos(R(35) + t)) for t, q in zip(np.linspace(0, R(215), 18), np.linspace(.110, .152, 18))]
    for i in range(17): slab(k, [out[i], out[i + 1], inn[i + 1], inn[i]], .018, metal())
    rod((0, .05, 0), (.0, .11, 0), .024, brass(), k)
def staff(p, x, bundle=None):
    k = F_(p, x, 0); rod((0, -.6, 0), (0, .42, 0), .018, wood_(), k, .022, 20)
    if bundle: ball(.105, mat(bundle, .85, noise=.15), k, (.0, .27, .05), (1.05, .95, .8)); ball(.030, mat(bundle, .85), k, (0, .372, .07)); [ball(.026, mat(bundle, .85), k, (a, .372, .06), (1.7, .7, .7), (0, 0, R(b))) for a, b in ((-.055, 18), (.055, -18))]; tube([(-.095, .30, .10), (-.05, .24, .135), (0, .22, .142), (.05, .24, .135), (.095, .30, .10)], .009, mat(GOLD, .7), k)
def horn(p, x):
    """The curved brass horn."""
    k = F_(p, x, 0); q = [(.17, -.06, .02), (.08, -.12, .02), (-.02, -.05, .02), (-.05, .08, .02), (-.02, .22, .02), (.02, .32, .02)]; v = [Vector(a) for a in core.spline(q, 8)] if hasattr(core, 'spline') else q; n = len(v)
    for i in range(n - 1): t = i / (n - 1); rod(v[i], v[i + 1] + (v[i + 1] - v[i]) * .15, .012 + .018 * t, brass(), k, .012 + .018 * (t + 1 / n), 20)
    d = (v[-1] - v[-2]).normalized(); rod(v[-1], v[-1] + d * .09, .030, brass(), k, .092, 32); rod(v[-1] + d * .088, v[-1] + d * .092, .078, mat('#5a3410', 1), k, .078, 32); [rod(v[i], v[i] + (v[i + 1] - v[i]) * .8, .034 - .004 * (i < 20), mat(RED, .7), k) for i in (n // 3, 2 * n // 3)]; return k
def pot(p, x, y, r_=.13, c='#b5623a', z=.10):
    k = F_(p, x, y, z); prof = [(0, -.95), (.45, -.92), (.85, -.55), (1., -.05), (.86, .45), (.50, .74), (.42, .86), (.60, 1.0), (.62, 1.06), (.50, 1.08), (.40, .98), (0, .95)]; n = 40; mesh([(a * r_ * math.cos(2 * math.pi * i / n), b * r_, a * r_ * math.sin(2 * math.pi * i / n)) for a, b in prof for i in range(n)], [(a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i) for a in range(len(prof) - 1) for i in range(n)], mat(c, .6, noise=.15, scale=6), k); [tube([(r_ * q * math.cos(t), h * r_, r_ * q * math.sin(t)) for t in np.linspace(0, 6.28, 40)], .007, mat(IVORY, .8), k, closed=True) for h, q in ((.18, .99), (.05, 1.02))]; return k
def sack(k, at, sc=(1, 1, 1), rot=0, c='#d8bf8a', r_=.13):
    """A tied sack of grain, the neck to one side."""
    j = joint(k, at); j.rotation_euler = (0, 0, R(rot)); n = 40; prof = [(-1.55, 0), (-1.5, .45), (-1.25, .86), (-.6, 1.06), (.2, 1.08), (.8, .92), (1.2, .52), (1.32, .26), (1.42, .28), (1.68, .52), (1.64, .1)]; f = lambda a, i: 1 + .05 * math.sin(5 * i * 2 * math.pi / n + 3 * a)
    mesh([(a * r_ * sc[0], b * r_ * f(a, i) * math.cos(2 * math.pi * i / n), b * r_ * f(a, i) * math.sin(2 * math.pi * i / n)) for a, b in prof for i in range(n)], [(a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i) for a in range(len(prof) - 1) for i in range(n)], mat(c, .9, noise=.2, scale=10), j).modifiers.new('s', 'SUBSURF').render_levels = 2; tube([(1.32 * r_, .29 * r_ * math.cos(t), .29 * r_ * math.sin(t)) for t in np.linspace(0, 6.28, 24)], .012, mat('#8a5a2a', .8), j, closed=True); return j
def bales(p, x=-.24, y=-.16, z=.12, cs=('#a8342c', '#2f7f96', '#d08a2c')):
    k = F_(p, x, y, z)
    for (a, b, w, h), c in zip(((-.02, -.16, .40, .16), (.01, .02, .33, .15), (-.02, .175, .25, .125)), cs):
        box(w, h, .22, (a, b, 0), mat(c, .85, noise=.15, scale=8), k).modifiers.new('b', 'BEVEL'); q = k.children[-1].modifiers[-1]; q.width = .030; q.segments = 5; q.harden_normals = False; [setattr(f, 'use_smooth', True) for f in k.children[-1].data.polygons]
        for t in (-.3, .3): box(.022, h + .012, .232, (a + w * t, b, 0), mat('#e6cf9a', .8), k)
    return k
def chest(p, x=-.21, y=-.16, z=.14):
    """The open pay chest full of gold."""
    k = F_(p, x, y, z); k.rotation_euler = (R(18), R(18), 0); w = wood_('#7a4626'); box(.40, .20, .24, (0, -.08, 0), w, k); box(.40, .19, .03, (0, .115, -.13), w, k, (R(-12), 0, 0)); g = np.random.RandomState(2)
    for a in (-.19, 0, .19): box(.030, .21, .25, (a, -.08, 0), brass(), k); box(.030, .19, .04, (a, .115, -.127), brass(), k, (R(-12), 0, 0))
    box(.07, .07, .02, (0, -.03, .13), brass(), k); ball(.10, brass(), k, (0, .0, .0), (1.75, .75, 1.0))
    for i in range(70): a, b = g.uniform(-.165, .165), g.uniform(-.09, .10); q = joint(k, (a, .035 + .055 * (1 - (a / .17) ** 2) * (1 - (b / .12) ** 2), b)); q.rotation_euler = (g.uniform(-.7, .9), 0, g.uniform(-.6, .6)); rod((0, -.004, 0), (0, .004, 0), .026, mat('#f2bd3c', .28, .55), q, seg=20)
def shield(p, x, y, z, r_=.17, c='#8e1f16'):
    k = F_(p, x, y, z); n = 40; prof = [(0, .30), (.35, .27), (.75, .15), (1., 0), (1.0, -.04), (0, -.02)]; mesh([(a * r_ * math.cos(2 * math.pi * i / n), a * r_ * math.sin(2 * math.pi * i / n), b * r_) for a, b in prof for i in range(n)], [(a * n + i, a * n + (i + 1) % n, a * n + n + (i + 1) % n, a * n + n + i) for a in range(5) for i in range(n)], mat(c, .5), k); tube([(r_ * math.cos(t), r_ * math.sin(t), 0) for t in np.linspace(0, 6.28, 48)], .012, brass(), k, closed=True); [ball(.020, brass(), k, (.45 * r_ * a, .45 * r_ * b, .25 * r_)) for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))]; ball(.030, brass(), k, (0, 0, .30 * r_))
LONG = .60
def palanquin(p, x=-.20, y=-.19, z=.10, c='#b3202a', roof='#e2c98e'):
    k = F_(p, x, y, z); k.rotation_euler = (R(10), R(24), 0); w = wood_('#8a5228'); box(.44, .035, .26, (0, -.20, 0), w, k); [rod((a, -.21, b), (a, .10, b), .012, brass(), k) for a in (-.205, .205) for b in (-.115, .115)]
    n = 36; [mesh([(-.205 + .41 * i / n, h, b + .012 * math.sin(i * 1.75)) for h in (-.185, .10) for i in range(n + 1)], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], mat(c, .85), k) for b in (.115, -.115)]; mesh([(.205 + .010 * math.sin(i * 1.75), h, -.115 + .23 * i / 20) for h in (-.185, .10) for i in range(21)], [(i, i + 1, 22 + i, 21 + i) for i in range(20)], mat(c, .85), k); [box(.43, .030, .012, (0, h, .128), mat(GOLD, .5, .4), k) for h in (-.175, .090)]
    m = 14; mesh([(a, .10 + .085 * math.sin(math.pi * i / m), -.145 * math.cos(math.pi * i / m)) for a in (-.24, .24) for i in range(m + 1)], [(i, i + 1, m + 2 + i, m + 1 + i) for i in range(m)] + [tuple(range(m + 1)), tuple(range(m + 1, 2 * m + 2))], mat(roof, .85, noise=.2), k); tube([(-LONG, .215, 0), (-.25, .245, 0), (0, .255, 0), (.25, .245, 0), (min(LONG, .42), .215, 0)], .020, w, k, seg=14); [rod((a, .17, 0), (a, .26, 0), .012, brass(), k) for a in (-.18, .18)]


def woman_face(f):
    """A red cloth over the hair, no veil before the face."""
    veil = B.veil(f, False, 'robe', 'gold')


SK = ('#a4683c', '#8f5a34', '#b57c4c', '#96603a', '#a8703f', '#7f4c2d'); hg = lambda n, **k: (n, k)
def T(skin=0, hat='turban', face='soft', beard_='short', cloth='#ecdcb4', **k): return dict(hat=hat, face=face, beard_=beard_, skin=SK[skin], cloth=cloth, **{**dict(age=34, robe='#8e1f16', curl=.25), **k})
SC = dict(cloth='#c98f34', body='scale', two='#7a4a16'); PL = dict(cloth='#9aa3ad', body='plates', two='#59626e'); HE = dict(hat='helm', metal='#aab4c0'); BR = dict(face='young', beard_='none', tache=.3, curl=0., brow=.8)
FOOT = {      # name: (the man, what he holds, how he stands in the picture, sleeve)
    'robber': (T(1, 'hair', 'hard', 'short', '#6f6248', red='#8a8060', robe='#4a3a28', parts=[lambda f: lathe(f, 'cloth_brow', 'turban', [(10.0, 5.2), (10.9, 5.6), (10.9, 7.4), (10.0, 7.8)], tilt=3.4)]), club, {}, '#6f6248'),
    'cholaguard': (T(5, 'hair', 'proud', 'none', SK[5], robe='#e0932c', tache=.7, parts=[small_knot, bare_chest] + lg), lambda p, x: (spear(p, x, size=1.1), shield(p, .40, -.36, .10)), dict(eye=.0, big=.90), None),
    'phalangite': (T(2, 'steel', 'lean', 'short', '#ecdcb4', metal='#d9a53a', robe='#b3202a', shawl=True, age=30, parts=[lambda f: B.plumes(f, 'crest', at=[(q, 0, 13.6 - .035 * (q + 1) ** 2) for q in (5, 3, 1, -1, -3, -5)], high=5.5, wide=2.2, lean=-.3)], paints=dict(crest='#b3202a')), lambda p, x: spear(p, x, size=.75, tassel=None), dict(eye=-.04, big=.80), None),
    'ferryman': (T(1, 'turban', 'soft', 'full', '#d9cfae', red='#4f86a0', robe='#2f5f78', grey='grey', age=50), oar, {}, None),
    'stonecutter': (T(5, 'turban', 'broad', 'none', SK[5], red='#f0e6d0', tache=.9, parts=[bare_chest]), hammer, {}, None),
    'forestking': (T(5, 'hair', 'proud', 'none', SK[5], tache=.8, red='#c0232c', parts=[feather, bare_chest, does(rings, 1.8, .32)]), lambda p, x: (bow(p, -.265, -.02), arrows(p, .40, .08)), dict(eye=-.01, big=.90, gx=-.375), None),
    'puriking': (T(0, 'turban', 'proud', 'full', '#2f8a8a', red='#f0e6d0', robe='#5b2a78', shawl=True, parts=[tq] + lg), lambda p, x: sword(p, x, -.145), {}, '#2f8a8a'),
    'countryfolk': (T(3, 'turban', 'soft', 'none', '#e2d2a4', red='#d9722c', tache=.6, curl=0., brow=.7, age=40), sickle, {}, '#e2d2a4'),
    'traveller': (T(4, 'turban', 'lean', 'short', '#cfd8c4', red='#7f9a58', robe='#5a6f3a', shawl=True), lambda p, x: staff(p, x, '#c9722c'), {}, '#cfd8c4'),
    'hunter': (T(5, 'hair', 'young', 'short', SK[5], red='#6d7a3a', age=30, parts=[small_knot, bare_chest]), lambda p, x: (bow(p, -.265, -.02), arrows(p, .40, .08)), dict(eye=-.01, big=.90, gx=-.375), None),
    'mastersmith': (T(1, 'turban', 'soft', 'full', SK[1], red='#f0e6d0', grey='old', age=66, curl=0., brow=.7, parts=[bare_chest]), hammer, {}, None),
    'watercarrier': (T(3, 'turban', 'soft', 'none', '#e9dcbc', red='#3f86a8', robe='#2f6f8f', tache=.6, curl=0.), None, {}, None),
    'gondarcher': (T(5, 'turban', 'young', 'none', SK[5], red='#5f7a34', tache=.5, parts=[bare_chest]), lambda p, x: (bow(p, -.265, -.02), arrows(p, .40, .08)), dict(eye=.0, big=.92, gx=-.375), None),
    'bhil': (T(1, 'turban', 'lean', 'short', '#ecdcb4', red='#e0932c', robe='#8e1f16', shawl=True), lambda p, x: (bow(p, -.265, -.02), arrows(p, .40, .08)), dict(eye=.0, big=.92, gx=-.375), None),
    'trumpeter': (T(0, 'turban', 'soft', 'none', '#e0882c', red='#c0232c', tache=.8, curl=.6), horn, dict(gy=.0), '#e0882c'),
    'killedar': (T(2, 'helm', 'proud', 'full', red='#c0232c', robe='#f0eadc', shawl=True, hat_=hg('cone'), cap='#c0232c', metal_='#e0a83c', **PL), lambda p, x: sword(p, x, -.145, curve=.05), dict(eye=-.03, big=.84), '#f0eadc'),
    'axeman': (T(3, 'turban', 'broad', 'short', '#8f8a4a', robe='#5a5a2a'), axe, {}, '#8f8a4a'),
    'narahari': (T(4, 'turban', 'lean', 'none', '#3f7fae', red='#e0932c', body='dots', two='#e8d9a0', robe='#b3202a', tache=.9, hat_=hg('maratha')), lambda p, x: sword(p, x, -.145), {}, '#3f7fae'),
    'abdullahkhan': (T(2, 'turban', 'hard', 'full', '#2f7a68', red='#f0e6d0', robe='#1d4f44', hat_=hg('ball', h=.85, w=.95), age=50), lambda p, x: sword(p, x, -.145, curve=.05), dict(eye=.02, big=.92), '#2f7a68'),
    'grainbearer': (T(1, 'turban', 'soft', 'short', SK[1], parts=[bare_chest]), None, {}, None),
    'miner': (T(5, 'turban', 'broad', 'none', SK[5], tache=.8, parts=[bare_chest]), lambda p, x: do_hoe(p, x), {}, None),
    'mavala': (T(0, 'turban', 'lean', 'none', '#efe6d0', hat_=hg('maratha'), tache=1., robe='#8e1f16', strap=True, age=26), lambda p, x: (sword(p, x, -.145), shield(p, .40, -.36, .10, c='#3a2a22')), {}, '#efe6d0'),
    'longbowman': (T(4, 'turban', 'lean', 'short', '#f0eadc', red='#f0e6d0', robe='#b3202a', shawl=True, age=30), lambda p, x: (bow(p, -.265, -.02, h=.44), arrows(p, .40, .08)), dict(eye=.0, big=.92, gx=-.375), '#f0eadc'),
    'khandait': (T(2, 'turban', 'proud', 'full', red='#e8b02c', robe='#2f7f96', shawl=True, curl=.9, **PL), lambda p, x: sword(p, x, -.145, w=.050, wide=1.3), {}, '#9aa3ad'),
    'pattabaz': (T(0, 'turban', 'hard', 'none', '#8a2f6e', red='#e8b02c', robe='#e0a540', tache=1.), lambda p, x: patta(p, x), {}, 'none'),
    'carter': (T(1, 'turban', 'soft', 'short', '#e2d2a4', red='#8a9a4a', robe='#5a5a2a', shawl=True), lambda p, x: staff(p, x), {}, '#e2d2a4'),
}
RIDE = {      # name: (the man, the horse of the game, its coat, weapon, plain harness)
    'rajput': (T(2, 'turban', 'proud', 'full', '#f0eadc', red='#e8821e', robe='#b3202a', shawl=True, curl=.9), 'rajput', None, 'sword', 0),
    'savar': (T(2, 'helm', 'hard', 'full', red='#c0232c', metal='#aab4c0', **PL), 'savar', None, 'lance', 0),
    'companion': (T(2, 'steel', 'young', 'none', '#ecdcb4', metal='#d9a53a', robe='#5b2a78', shawl=True, tache=.05), 'horseman', '#8a5a34', 'spear', 0),
    'ghuridarcher': (T(2, 'turban', 'steppe', 'point', '#a8242c', red='#e9dcbc', cap='#7a4a24', robe='#e0a540', hat_=hg('timur')), 'ghuridarcher', None, 'bow', 0),
    'ghuridlancer': (T(2, 'helm', 'hard', 'full', red='#c0232c', hat_=hg('cone'), metal_='#aab4c0', robe='#e0a540', **PL), 'ghuridlancer', None, 'lance', 0),
    'ugrasena': (T(3, 'turban', 'proud', 'full', red='#e8a82c', robe='#b3202a', parts=[tq] + lg, **SC), 'horseman', '#2f2624', 'sword', 0),
    'bangash': (T(2, 'turban', 'lean', 'full', '#8a4a24', red='#f0e6d0', cap='#8e1f16', robe='#e0a540', grey='grey', age=60, hat_=hg('afghan')), 'ghuridarcher', None, 'bow', 0),
    'qaimkhan': (T(2, 'helm', 'young', 'short', '#c98f34', red='#f0e6d0', body='scale', two='#7a4a16', robe='#2f6f8f', shawl=True, hat_=hg('fluted'), metal_='#c3cad2', age=26), 'horseman', '#a85a2a', 'lance', 0),
    'mirhasankhan': (T(4, 'turban', 'young', 'short', '#a8443c', red='#e8c02c', body='dots', two='#f0d080', robe='#e0a540', age=24), 'horseman', '#cfc8bc', 'lance', 0),
    'shivsingh': (T(0, 'turban', 'hard', 'full', '#f0eadc', red='#b8322c', robe='#6d7480', shawl=True, grey='old', age=60, curl=.9), 'rajput', '#3a302c', 'sword', 0),
    'nizamhorse': (T(2, 'helm', 'broad', 'full', red='#2f7a4a', metal='#c9973e', **PL), 'savar', None, 'lance', 0),
    'malwarider': (T(4, 'helm', 'lean', 'short', '#6a4a8a', body='quilt', two='#452f60', red='#e9dcbc', metal='#aab4c0'), 'ghuridlancer', None, 'lance', 0),
    'mughalhorse': (T(2, 'helm', 'proud', 'full', '#2f7a4a', body='scale', two='#184a2a', red='#f0e6d0', robe='#e0a540', hat_=hg('fluted'), metal_='#d9a53a'), 'savar', None, 'lance', 0),
    'mughalbow': (T(2, 'turban', 'steppe', 'short', '#2f7a4a', red='#f0e6d0', cap='#2f7a4a', robe='#e0a540', hat_=hg('kulah', h=.8)), 'ghuridarcher', None, 'bow', 0),
    'mewarhorse': (T(0, 'turban', 'proud', 'full', '#f0eadc', red='#e8821e', robe='#e8821e', curl=1.), 'horseman', '#8a4a2a', 'spear', 0),
    'bahirji': (T(1, 'turban', 'lean', 'short', '#8a7a52', red='#3f6f4a', robe='#4a3a28', shawl=True, hat_=hg('maratha')), 'horseman', '#7a4a2a', 'sword', 1),
    'tiredrider': (T(1, 'turban', 'lean', 'short', '#cfc4a4', red='#b0605a', robe='#8a8060', hat_=hg('maratha'), curl=0.), 'horseman', '#8a6240', 'none', 1),
    'sidhoji': (T(0, 'turban', 'hard', 'full', '#e8c04c', body='quilt', two='#a8782c', red='#f0e6d0', robe='#b3202a', hat_=hg('maratha')), 'horseman', '#cfc8bc', 'sword', 0),
    'ranmastkhan': (T(2, 'helm', 'broad', 'full', '#2f7a4a', body='plates', two='#184a2a', red='#f0e6d0', hat_=hg('cone'), metal_='#aab4c0'), 'savar', None, 'lance', 0),
    'marathahorse': (T(0, 'turban', 'young', 'none', '#efe6d0', robe='#8e1f16', tache=1., hat_=hg('maratha'), strap=True, age=26), 'horseman', '#8a5a34', 'lance', 1),
    'bijapurhorse': (T(2, 'helm', 'hard', 'full', '#3f6f5a', body='plates', two='#20402f', red='#e0c060', metal='#aab4c0'), 'savar', None, 'lance', 0),
    'delhihorse': (T(2, 'helm', 'lean', 'full', '#4a4038', body='scale', two='#241c18', red='#8e1f2c', metal='#8d96a3', robe='#e0a540'), 'ghuridlancer', None, 'lance', 0),
    'delhibow': (T(4, 'turban', 'steppe', 'full', '#5a3a6a', red='#f0e6d0', cap='#8e1f2c', robe='#e0a540', hat_=hg('timur')), 'ghuridarcher', None, 'bow', 0),
    'mongolguest': (T(2, 'turban', 'steppe', 'none', '#3a5f86', red='#6a4526', cap='#b3202a', robe='#e0a540', tache=.45, curl=0., hat_=hg('timur', h=.9)), 'horseman', '#b08a58', 'bow', 1),
    'lodihorse': (T(2, 'turban', 'broad', 'full', '#2f62a8', red='#f0e6d0', cap='#2f62a8', robe='#e0a540', hat_=hg('afghan')), 'horseman', '#7c4a2a', 'spear', 0),
    'malwaguard': (T(4, 'helm', 'proud', 'full', '#7a4a96', body='plates', two='#452860', red='#e8c04c', metal='#d9a53a'), 'savar', None, 'lance', 0),
    'malwahorse': (T(4, 'turban', 'lean', 'short', '#7a4a96', red='#f0e6d0', cap='#7a4a96', robe='#e0a540', hat_=hg('afghan')), 'horseman', '#6a4028', 'spear', 0),
    'gujarathorse': (T(0, 'turban', 'soft', 'full', '#e0a02c', red='#f0e6d0', robe='#8e1f16', body='quilt', two='#a06a14'), 'horseman', '#8a4a2a', 'spear', 0),
    'mewatihorse': (T(3, 'turban', 'hard', 'short', '#4f9a4a', red='#f0e6d0', cap='#2f6a2f', robe='#e0a540', hat_=hg('afghan')), 'horseman', '#4a3024', 'spear', 0),
    'shivajiraider': ('shivaji', 'rajput', '#e6e0d4', 'sword', 0), 'sangascars': ('sanga', 'rajput', None, 'sword', 0),
}
LEAD = {      # upon elephants
    'valleyking': (T(5, 'hair', 'proud', 'full', SK[5], red='#5f7a34', robe='#4f6a2c', shawl=True, grey='grey', age=56, parts=[feather, bare_chest, does(rings, 1.8, .32)]), 'elephant', 'bow'),
    'hastivarman': (T(1, 'turban', 'broad', 'full', red='#e8821e', robe='#8e1f16', shawl=True, parts=[tq] + lg, **SC), 'elephant', 'spear'),
    'vishnugopa': (T(3, 'turban', 'young', 'none', '#3f6fae', body='dots', two='#f0d080', red='#e0a82c', robe='#b3202a', shawl=True, tache=.6, age=24, parts=[tq] + lg), 'elephant', 'bow'),
}
CARTS = dict(tradecart=T(2, 'turban', 'soft', 'full', '#e9dcbc', red='#3f86a8', robe='#2f6f8f', shawl=True), supplycart=T(1, 'turban', 'hard', 'none', '#cfc09a', red='#8a3a4a', robe='#5a2a38', tache=.9), jinjicart=T(3, 'turban', 'soft', 'none', '#e2d2a4', red='#f0e6d0', robe='#4f7a3a', shawl=True, tache=.7))
SAME = dict(thrower='stonethrower', ownmavala='mavala', ownmaratha='marathahorse', ownafghan='lodihorse', ownmalwa='malwahorse', owngujarat='gujarathorse', ownmewati='mewatihorse', owncamelgun='camelgun', ledelephant='elephant')


def do_hoe(p, x):
    k = F_(p, x, 0); rod((0, -.6, 0), (0, .40, 0), .019, wood_(), k, seg=20); q = mat('#7d8794', .4, .5); rod((-.02, .385, 0), (.15, .355, 0), .020, q, k, .004, 14); rod((.02, .385, 0), (-.13, .350, 0), .020, q, k, .006, 14); return k
def patta(p, x):
    """The gauntlet sword: the blade grows out of a gilt sleeve."""
    k = F_(p, x, -.10); blade(k, [(.06 + .47 * t, w, 0 * t) for t, w in ((0, .036), (.5, .036), (.9, .032), (1, .001))], metal(), .008); rod((.0, -.10, 0), (0, .06, 0), .062, brass(), k, .046, 28); [rod((0, y, 0), (0, y + .016, 0), .064, mat(RED, .6), k, seg=28) for y in (-.09, -.03)]; e = Vector((.36, -.62, -.1)); rod((0, -.09, 0), e, .058, brass(), k, .085, 28)


def held(p, what, x, z, top):
    if what in ('spear', 'lance'): spear(p, x, z=z, size=.9, top=top, tassel=None if what == 'lance' else RED)
    if what == 'lance': pennant(p, x, top - .27, z + .01, -1 if x > 0 else 1, w=.12)
    if what == 'sword': sword(p, x - .01, .02, z=z, top=top, w=.030)
    if what == 'bow': bow(p, x - .06, .16, z=z, h=.27, bend=-.10)


def other(n):
    if n in SAME: return globals()['do_' + SAME[n]]() if 'do_' + SAME[n] in globals() else other(SAME[n])
    face = lambda who_, n=n: bust(who_ if isinstance(who_, str) else man(n, **who_)); hat = lambda w: 0 if isinstance(w, str) else dict(cone=.10, fluted=.07, kulah=.07, timur=.05, afghan=.05).get(w.get('hat_', ('',))[0], 0)
    if n in FOOT:
        w, tool, q, sleeve = FOOT[n]; q = dict(q); gx, gy = q.pop('gx', -.335), q.pop('gy', -.185); p = Picture(x=.07 if gx > -.37 else .085, **q); b, m = face(w)
        if tool: tool(p, -.335)
        if n == 'watercarrier': pot(p, -.27, -.09, .16); grip(p, -.29, -.30, .20, m)
        elif n == 'grainbearer': k = F_(p, -.275, .10, .10); sack(k, (0, 0, 0), rot=84, r_=.145); grip(p, -.29, -.235, .20, m)
        elif sleeve != 'none': grip(p, gx, gy if gx > -.37 else -.05, .14, m, sleeve=sleeve, **({} if gx > -.37 else dict(arm=(.16, -.42))))
        return p
    if n in RIDE:
        w, kind, coat, arm, bare = RIDE[n]; h = hat(w); p = Picture(x=.14, eye=.09 - h * .8, big=.78 - h * .8); b, m = face(w); J, o = game(kind, coat=coat, bare=bool(bare)); p.set(o, (.80, 0, 1.30), (-.22, -.03, .5), .86, -38, 5); held(p, arm, .425, -.3, .44); return p
    if n in LEAD: w, kind, arm = LEAD[n]; exec('import elephant; elephant.BROAD = True') if kind in ('elephant', 'warelephant') else None; p = Picture(x=.29, eye=.27, big=.46); b, m = face(w); J, o = game(kind); no_javelins(J, o); top = p.set(o, (.95, 0, 1.15), (0, 0, 1.6), .5, -24, 5); T = np.array(top.matrix_world.inverted() @ p.frame().matrix_world); fit(p, [top, *top.children_recursive], lambda q: (lambda a: (a[:, 0] > .50) & (a[:, 2] > .72))(np.c_[q, np.ones(len(q))] @ T.T), (-.47, .20, -.47, .30), 1.6); held(p, arm, .41, -.2, .45); return p
    if n in CARTS: p = Picture(x=.18, eye=.12, big=.74); b, m = face(CARTS[n]); J, o = game('caravan'); p.set(o, (-.5, 0, .85), (-.17, -.06, .6), .50, -32, 12); [sack(F_(p, x, y, .9), (0, 0, 0), rot=q, r_=.075) for x, y, q in {'supplycart': ((-.36, -.36, 5), (-.13, -.38, 8), (-.25, -.27, 3)), 'jinjicart': ((-.33, -.36, 84),)}.get(n, ())]; return p
    if n == 'camelgun': p = Picture(x=.15, eye=.13, big=.72); b, m = face(T(2, 'turban', 'lean', 'full', '#2f62a8', red='#f0e6d0', robe='#e0a540', shawl=True)); J, o = game('camelgun'); p.set(o, (1.15, 0, 1.95), (-.08, .13, .5), .66, -38, 6); return p
    if n in ('litter', 'maharajlitter', 'kashidlitter'): p = Picture(x=.21, eye=.10, big=.80); b, m = face('shivaji' if n == 'maharajlitter' else T(1, 'turban', 'lean', 'none', '#efe6d0', tache=.9) if n == 'litter' else T(4, 'turban', 'lean', 'short', '#f0eadc', red='#e8821e', robe='#8e1f16', shawl=True, hat_=hg('maratha'), parts=[tq])); palanquin(p); return p
    if n == 'paychest': p = Picture(x=.17, eye=.08, big=.82); b, m = face(T(3, 'turban', 'broad', 'short', '#ecdcb4', robe='#2f5f78', shawl=True)); chest(p); return p
    if n in ('trader', 'packload', 'jalnaload'):
        p = Picture(x=.17, eye=.08, big=.82); b, m = face(dict(trader=T(2, 'turban', 'soft', 'full', '#efe6d0', red='#d9622c', robe='#8e1f16', shawl=True, age=48), packload=T(1, 'turban', 'broad', 'none', '#e2d2a4', red='#c0232c', robe='#5a3a28', tache=.8), jalnaload=T(3, 'turban', 'young', 'none', '#efe6d0', red='#c0232c', robe='#5a3a28', tache=.6))[n])
        if n == 'jalnaload': J, o = game('horseman', coat='#7a4a2a', bare=True); p.set(o, (.80, 0, 1.30), (-.22, .02, .5), .80, -38, 5); k = F_(p, -.34, -.30, .7); box(.22, .16, .12, (0, 0, 0), mat('#a8342c', .85), k).modifiers.new('b', 'BEVEL').width = .025; [box(.02, .172, .132, (a, 0, 0), mat('#e6cf9a', .8), k) for a in (-.06, .06)]
        else: bales(p, cs=('#a8342c', '#2f7f96', '#d08a2c') if n == 'trader' else ('#d8bf8a', '#b3202a', '#c9a45a'))
        return p
    if n == 'villagerw':
        w = dict(hat='hair', face='young', beard_='none', skin=SK[0], age=26, cloth='#e9dcbc', robe='#b3202a', beard=0., tache=0., brow=.62, wide=.90, jaw=.62, chin=.74, cheek=.95, nose=.81, hook=.08, nosew=.81, lip=1.25, lips='#b0343a', lipred=1., woman=1., lean=.03, full=0., parts=[woman_face, B.tikka, does(rings, 1.6, .28)]); p = Picture(x=.08); b, m = face(w); sickle(p, -.335); grip(p, -.335, -.185, .14, m, sleeve='#e0932c', size=.78); return p
    raise SystemExit('no such kind: ' + n)


# ------------------------------------------------------------------ animals and machines alone, as large as the square allows
def fit(p, objs, part=None, box=(-.445, .445, -.445, .445), deep=0.):
    """Moves and scales objs so that they fill box; part(points of the world before) -> which points count, the rest may go over the edge."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); I = np.array(p.frame().matrix_world.inverted()); L = []
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)] @ np.array(o.matrix_world).T; e.to_mesh_clear(); L.append(a @ I.T)
    q = np.vstack(L)[:, :3]; q = q[part(q)] if part else q; lo, hi = q.min(0), q.max(0); k = min((box[1] - box[0]) / (hi[0] - lo[0]), (box[3] - box[2]) / (hi[1] - lo[1])); c = (lo + hi) / 2; f = p.frame(); W = f.matrix_world
    M = W @ Matrix.Translation(((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, deep)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(c)) @ W.inverted()
    for o in [o for o in objs if o.parent is None or o.parent not in objs]: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update(); return k


def alone(kind, az, el, part=None, box=(-.445, .445, -.445, .445), change=None, **k):
    """part: ((x0, x1), (y0, y1), (z0, z1)) in the measure of the model: this piece fills the picture."""
    p = Picture(); J, o = game(kind, **k); b = set(bpy.data.objects)
    if change: change(J, o)
    o = o + new(b); top = p.set(o, (0, 0, 0), (0, 0, 0), .1, az, el); T = np.array((top.matrix_world.inverted() @ p.frame().matrix_world))
    test = None if part is None else lambda q: np.all([(a >= u) & (a <= v) for a, (u, v) in zip((np.c_[q, np.ones(len(q))] @ T.T)[:, :3].T, part)], axis=0)
    fit(p, [top, *top.children_recursive], test, box); return p


def plates(W, H):
    """Rows of steel plates with gold rims, for the elephant of war."""
    import elephant as E; a = E.Art(W, H, '#39424e'); n = max(2, round(W / .115)); w = W / n; h = .085; m = int(H / h) + 2
    for j in reversed(range(m)):
        for i in range(-1, n + 1): x, y = (i + .5 * (j % 2)) * w, j * h; a.poly([(x + .006, y + h * 1.2), (x + .006, y + .022), (x + w / 2, y + .002), (x + w - .006, y + .022), (x + w - .006, y + h * 1.2)], '#2a313b'); a.poly([(x + .012, y + h * 1.2), (x + .012, y + .028), (x + w / 2, y + .010), (x + w - .012, y + .028), (x + w - .012, y + h * 1.2)], '#a9b7c6'); a.disc(x + w / 2, y + .034, .010, '#e2aa3a')
    for q in ((0, 0, W, .030), (0, H - .030, W, H), (0, 0, .022, H), (W - .022, 0, W, H)): a.rect(*q, '#e2aa3a')
    return a


def open_cart(load):
    def go(J, objs):
        c = J.car; bpy.context.view_layer.update(); I = c.matrix_world.inverted(); import bmesh
        for o in objs:
            if o.type != 'MESH': continue
            up = o; chain = []
            while up is not None and up != c: chain.append(up); up = up.parent
            if up is None: continue
            if o.parent == c and len(o.data.vertices) > 600:
                M = I @ o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (lambda q: q.x < .12 and ((abs(q.y) > .30 and q.z > .355) or q.z > .77) or (q.z > .33 and abs(q.y) < .42 and q.x > -.80))(M @ v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free()
            elif (I @ chain[-1].matrix_world.translation).z > .15 and abs((I @ chain[-1].matrix_world.translation).y) < .2 and -.6 < (I @ chain[-1].matrix_world.translation).x < .3: o.hide_render = True
        load(c)
    return go
def sacks(c, at): [setattr(sack(joint(c, (x, y, z)), (0, 0, 0), rot=0, r_=.150, c=q), 'rotation_euler', (0, R(t), R(a))) for x, y, z, a, t, q in at]
def grain(c): sacks(c, [(-.52, -.19, .20, 80, 0, '#dcc48e'), (-.52, .17, .20, 100, 0, '#d0b57c'), (-.17, -.19, .20, 84, 0, '#d0b57c'), (-.17, .17, .20, 95, 0, '#dcc48e'), (.20, -.17, .20, 82, 0, '#dcc48e'), (.20, .17, .20, 96, 0, '#d0b57c'), (-.36, -.10, .44, 85, 0, '#e4cd98'), (-.36, .16, .44, 95, 0, '#dcc48e'), (.02, -.10, .44, 88, 0, '#dcc48e'), (.02, .16, .44, 95, 0, '#e4cd98'), (-.17, .02, .67, 90, 0, '#e4cd98')])
def timber(c):
    for x, y, z, l in ((-.24, -.22, .17, 1.14), (-.24, -.02, .17, 1.14), (-.24, .18, .17, 1.14), (-.25, -.12, .335, 1.1), (-.25, .08, .335, 1.1)): rod((x - l / 2, y, z), (x + l / 2, y, z), .088, wood_('#7a4a28'), c, .088, 28); [rod((x + e * l / 2 - .004, y, z), (x + e * l / 2 + .004, y, z), .072, mat('#e8c98e', .8), c, .072, 28) for e in (-1, 1)]
    g = np.random.RandomState(4); [ball(.105, mat('#9aa0a6', .85, noise=.2), c, (x, y, z), (1.15, 1, .85), (0, 0, R(g.uniform(0, 90)))) for x, y, z in ((-.60, -.12, .50), (-.60, .08, .50), (-.44, -.02, .51), (-.53, -.02, .64))]; sacks(c, [(.02, -.10, .52, 85, 0, '#e4cd98'), (.02, .12, .52, 95, 0, '#dcc48e')])
def loaded(J, o):
    top = joint()
    for y in (-1, 1):
        for z, c, w in ((1.02, '#a8342c', .50), (1.25, '#d8bf8a', .42)):
            k = joint(top, (-.02, y * .36, z)); q = box(w, .20, .22, (0, 0, 0), mat(c, .85, noise=.15, scale=8), k); m = q.modifiers.new('b', 'BEVEL'); m.width = .05; m.segments = 5; [box(.03, .212, .232, (a * w, 0, 0), mat('#e6cf9a', .8), k).modifiers.new('b', 'BEVEL') for a in (-.28, .28)]
    k = joint(top, (-.06, 0, 1.375)); rod((0, -.40, 0), (0, .40, 0), .115, mat('#2f7f96', .85), k, .115, 32); [rod((0, a - .02, 0), (0, a + .02, 0), .120, mat('#e6cf9a', .8), k, .120, 32) for a in (-.24, .24)]


HEAD_E = ((.42, 3), (-9, 9), (.55, 9)); HORSE_E = -34
def do_elephant():
    import elephant as E; E.BROAD = True; return alone('elephant', -26, 5, ((.72, 3), (-9, 9), (.52, 9)), (-.36, .455, -.455, .43), change=no_javelins)
def do_warelephant():
    import elephant as E; E.BROAD = True; E.forehead = E.caparison = plates; return alone('warelephant', -34, 8, ((-.75, 3), (-9, 9), (.75, 9)))
def low_pole(J, objs):
    """The standard of the car ends above the rail, so that car and horses are large."""
    import bmesh
    for o in objs:
        if o.type != 'MESH' or o.hide_render or max((o.matrix_world @ v.co).z for v in o.data.vertices) < 1.95: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z > 1.62 and (o.matrix_world @ v.co).x < -.2], context='VERTS'); bm.to_mesh(o.data); bm.free()
def do_chariot(): return alone('chariot', -30, 14, change=low_pole)
def bare_gun(J, objs):
    """The gun alone: barrels, balls and tools that stand on the ground beside it are left out (loose pieces wholly outside the wheels)."""
    import bmesh
    for o in objs:
        if o.type != 'MESH' or o.hide_render or not len(o.data.vertices): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen, gone = set(), []
        for v in bm.verts:
            if v.index in seen: continue
            isle, st = [], [v]; seen.add(v.index)
            while st:
                a = st.pop(); isle.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b.index not in seen: seen.add(b.index); st.append(b)
            q = np.array([o.matrix_world @ a.co for a in isle]); lo, hi = q.min(0), q.max(0)
            if lo[1] > SIDEY or hi[1] < -SIDEY: gone += isle
        bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(o.data); bm.free()
SIDEY = .55 if 'cannon' in JOBS else .92
def do_cannon(): return alone('cannon', -28, 14, change=bare_gun)
def do_caravan(): return alone('caravan', -36, 14)
def do_ram(): return alone('ram', -36, 16)
def do_rathamusala(): return alone('rathamusala', -36, 16)
def do_mahashila(): return alone('mahashila', -36, 14)
def do_siegegun(): return alone('siegegun', -24, 14, change=bare_gun)
def do_stonethrower(): return alone('stonethrower', -36, 14)
def no_stick(J, objs):
    """The match stick is the gunner's: without him it would hang in the air."""
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); pass
        if q[:, 2].min() > 1.5 and q[:, 1].max() < -.15: o.hide_render = True
def do_camelgun(): return alone('camelgun', -38, 8, ((-9, 9), (-9, 9), (.72, 9)), change=no_stick)
def do_tradecart(): return alone('caravan', 36, 14)
def do_supplycart(): return alone('caravan', -36, 16, change=open_cart(grain))
def do_jinjicart(): return alone('caravan', -36, 16, change=open_cart(timber))
def do_jalnaload(): return alone('horseman', -40, 10, coat='#7a4a2a', bare=True, change=loaded, part=((-9, 9), (-9, 9), (.60, 9)))
def thing(f):
    def go(): p = Picture(); b = set(bpy.data.objects); f(p); fit(p, new(b)); return p
    return go
def short(p, **k): global LONG; LONG = .32; palanquin(p, **k)
do_maharajlitter, do_kashidlitter = thing(lambda p: short(p, c='#e88a1c', roof='#b3202a')), thing(lambda p: short(p, c='#e88a1c'))
do_litter, do_paychest, do_packload = thing(short), thing(chest), thing(lambda p: bales(p, cs=('#c9a45a', '#b3202a', '#2f7f96')))


def finish(p, name):
    from PIL import Image, ImageFilter
    raw = os.path.join(OUT, name + '_raw.png'); p.scene.render.filepath = raw; bpy.ops.render.render(write_still=True); a = np.array(Image.open(raw).convert('RGBA')).astype(float); os.remove(raw)
    a[..., 2] -= np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, 255) * .88 * (a[..., 2] > a[..., 1] + 12); al = a[..., 3] / 255; k = np.clip(al * 1.0, 0, 1); lum = a[..., :3] @ (.3, .59, .11) / 255; c = np.clip(lum + .55 * lum * (1 - lum) * (2 * lum - .75), 0, 1); a[..., :3] = np.clip(a[..., :3] * (c / np.maximum(lum, 1e-3))[..., None], 0, 255)
    from scipy import ndimage as nd
    on = al > .5; lab, n = nd.label(on); sz = nd.sum(on, lab, range(1, n + 1)); on = np.isin(lab, [i + 1 for i, q in enumerate(sz) if q > 160]); al = al * nd.binary_dilation(on, iterations=2); r = 4.6 * BIG / 192; pad = 40; d = nd.distance_transform_edt(~np.pad(on, pad))[pad:-pad, pad:-pad]; rim = np.clip(r - d + .5, 0, 1); ink = np.array((30, 18, 12.)); A = np.maximum(al, rim); C = (a[..., :3] * al[..., None] + ink * (A - al)[..., None]) / np.maximum(A, 1e-3)[..., None]
    q = np.dstack([C * A[..., None], A * 255]); im = Image.merge('RGBA', [Image.fromarray(np.clip(q[..., i], 0, 255).astype(np.uint8)) for i in range(4)]); s = np.array(im.resize((192, 192), Image.LANCZOS)).astype(float); s[..., :3] = np.clip(s[..., :3] / np.maximum(s[..., 3:], 1) * 255, 0, 255); s = Image.fromarray(s.astype(np.uint8)); L = s.convert('RGB').filter(ImageFilter.UnsharpMask(1.0, 70, 0)); L.putalpha(s.getchannel('A')); L.save(os.path.join(OUT, name + '.png')); g = Image.new('RGB', (BIG, BIG), (74, 48, 28)); Image.fromarray(np.dstack([np.clip(C, 0, 255), A * 255]).astype(np.uint8)).save(os.path.join(OUT, name + '_big.png'))


if __name__ == '__main__':
    for n in JOBS: finish(globals()['do_' + n]() if 'do_' + n in globals() else other(n), n); print('END', n, flush=True)
