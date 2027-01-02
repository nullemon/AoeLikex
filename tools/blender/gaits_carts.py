"""True steps for the camel gun, the ox carts, the cart drawn by men and the stone thrower, with wheels that turn by exactly the ground they cover. Like gaits_mounted.py, which does horses, elephants and chariots.

    python3 tools/blender/gaits_carts.py <outdir> <kind>:<dir>        draws the new pictures of one direction (0-7)
    python3 tools/blender/gaits_carts.py <outdir> prove:<kind>        way of every standing foot and of every wheel, measured on the model, against the way of the body
    python3 tools/blender/gaits_carts.py <outdir> join:<kind>         puts them into the game: a sheet of its own, <kind>_gait.png, beside the finished ones

A round covers so much of a turn of the wheels that they look the same again at its end (`turn`, in parts of a whole turn), and it has so many pictures that a wheel goes less than half the way to its next spoke in each.
Each figure is posed by its own recipe; only its steps are new. `march` is the walk, `run` the trot or pace, from PACE_AT tiles a second on.
"""
import sys, os, math, importlib
if len(sys.argv) != 3: sys.exit(__doc__)
WHAT_ = sys.argv[2]; JOB = WHAT_.split(':')[0] if WHAT_.startswith(('prove:', 'join:')) else ''; KIND, DIR = (WHAT_.split(':')[1], 0) if JOB else (WHAT_.split(':')[0], int(WHAT_.split(':')[1])); OUTDIR = os.path.abspath(sys.argv[1])
PI2 = 2 * math.pi
# home: the recipe. wheel: how far its tyre is from its axle. moves: name, pictures in a round, strides in a round, way of a round (ground units of the model) or part of a turn of the wheels
# at: tiles a second from which he trots, well below his own full speed (1.36 caravan and trader, 1.2 packload, 1.28 jinjicart): else some of a group would trot and some walk
KINDS = dict(
    camelgun=dict(home='camelgun', at=1.5, moves=dict(march=dict(n=24, strides=1, way=2.00 * .65), run=dict(n=20, strides=1, way=3.10 * .65))),
    supplycart=dict(home='pratap', wheel=.50, moves=dict(march=dict(n=36, strides=3, turn=1))),      # four dark joints in the tyre, every third spoke coloured: only a whole turn looks the same
    caravan=dict(home='newcarts', wheel=.49, at=1.1, moves=dict(march=dict(n=16, strides=1, turn=1 / 3), run=dict(n=28, strides=2, turn=1))),
    jinjicart=dict(home='carts2', wheel=.40, at=1.05, moves=dict(march=dict(n=16, strides=1, turn=1 / 2), run=dict(n=16, strides=1, turn=1 / 2))),
    stonethrower=dict(home='siege', wheel=.364 * 1.36, moves=dict(march=dict(n=16, strides=1, turn=1 / 4))),
    packload=dict(home='packox', at=1.0, moves=dict(march=dict(n=24, strides=1, way=1.15), run=dict(n=20, strides=1, way=1.50))),
    jalnaload=dict(home='wayfolk', moves=dict(march=dict(n=32, strides=1, way=1.00))),      # .36 tiles a second, and never faster: short heavy steps, a round in two seconds
    trader=dict(home='wayfolk', at=1.1, moves=dict(march=dict(n=24, strides=1, way=1.15), run=dict(n=20, strides=1, way=1.50))))      # he walks with long steps and runs at a light trot, each as long as a stride of his ox
K = KINDS[KIND]; MOVES = K['moves']; WAY = {m: v.get('way') or v['turn'] * PI2 * K['wheel'] for m, v in MOVES.items()}
sys.argv[2] = ('sheet:%s' if K['home'] == 'carts2' else '%s:0') % KIND; HOME = importlib.import_module(K['home'])
import pixel_art as X, people as pe, core, beasts
from pixel_art import *
if KIND == 'supplycart': X.SETS[KIND] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None)]; X.TIMES[KIND] = {}; X.TWIN[KIND] = {}; X.MOUNTED = (*X.MOUNTED, KIND); X.Mounted = lambda kind: HOME.cartmaker()(); X.SIZE = .78; X.SW, X.SH, X.SAX, X.SAY = core.fit(330, 280, 158, 176)
if KIND == 'jinjicart': HOME.ready(KIND)
sys.argv[2] = KIND + ':0'; import gaits
SETS = X.SETS; OLD = X.Mounted; WALK = pe.walk


# ------------------------------------------------------------------ men: the steps of gaits.py, as long as the wheels ask for
def man(m, t, way):
    """A man at t (0..1) of his round, left foot first. way: of his round, on the ground."""
    g = 'trot' if m == 'run' else 'march'; old = gaits.GAIT[g]; L = way / pe.SCALE; k = L / old['round']
    gaits.GAIT['own'] = dict(old, round=L, x0=old['x0'] * k, air=[(a, b if b is None else b * k, c * min(1, .25 + .75 * k), h * min(1, .35 + .65 * k)) for a, b, c, h in old['air']])
    q = t % 1; (lx, lz, lf), (rx, rz, rf) = gaits.foot('own', q), gaits.foot('own', (q + .5) % 1); mid = old['duty'] / 2; low = math.cos(2 * PI2 * (q - mid)); w = math.sin(PI2 * (q - .03)); s = math.cos(PI2 * q); p = WALK(8)[0]; u = min(1, k)
    dz = .055 + .018 * low if g == 'trot' else (.030 - .014 * low) * k * k; wide = .036 if g == 'trot' else .048
    p.update(gL=(lx, wide, lz), gR=(rx, -wide, rz), fL=lf, fR=rf, tL=5, tR=5, dz=dz, y=.014 * w, pr=3 * w, sr=-3 * w, py=-7 * s * u, sy=14 * s * u, hy=-6 * s * u, aR=(8 + 22 * s * u, 12, -14), eR=30 + 10 * s + (25 if g == 'trot' else 0), aL=(6 - 22 * s * u, 12, -14), eL=30 - 10 * s + (25 if g == 'trot' else 0)); p['own'] = {k_: p[k_] for k_ in ('gL', 'gR', 'dz')}; p['air'] = min(lz, rz); return p


class Steps:
    """in place of the list walk(8): asked for its picture k (also in between), it gives the man at k / 8 of a round"""
    def __init__(self, m, way): self.m, self.way = m, way
    def __getitem__(self, k): return man(self.m, k / 8, self.way)


def men(mod):
    old = pe.apply
    def apply_(J, p, d, anim='idle', i=0, *a, **k):
        q = p.get('own')
        if q: p = {**p, **q}      # the recipe may lean him and lay his hands on the cart, but his feet are ours
        old(J, p, d, anim, int(i), *a, **k)
        if q: gaits.lifted(J, p)
    pe.apply = apply_


# ------------------------------------------------------------------ each figure: picture i of n of movement m
def made(kind):
    M = OLD(kind); was = M.pose
    if KIND == 'camelgun':      # a camel moves both legs of a side nearly together: in its quick pace quite together
        def pose(m, i, n, d): M.stride = dict(march=(.60, 2.00, .17, .16, .085, .022, .05), run=(.43, 3.10, .24, .04, .115, .030, .215))[m]; was(m, i, n, d)
    elif KIND in ('packload', 'trader'):
        import moves_beasts as mb; KIND == 'trader' and men(HOME); S = lambda m: Steps(m, WAY[m])
        if KIND == 'trader':
            arms, hers = M.man, {}
            def man_(p, anim, i, d): arms({**S(hers['m'])[i], 'hy': 0}, 'walk', i, d)
        def pose(m, i, n, d):
            M.gait = mb.cattle_gait('walk' if m == 'march' else 'trot'); M.gait.stride = WAY[m]; M.gait.body = M.gait.body if m == 'march' else lambda t: yoked(t, 0)
            if KIND == 'trader': hers['m'] = m; M.man = man_; frame, pe.frame_pose = pe.frame_pose, lambda *a: {}
            was('walk', 8 * i / n, 8, d)
            if KIND == 'trader': M.man = arms; pe.frame_pose = frame
    elif KIND == 'jalnaload':      # the four-beat walk of gaits_mounted.py with a shorter stride; neck, head and tail as in the old walk
        import re, moves_horse as mh; men(HOME); G = dict(mh=mh, gaits=gaits, math=math); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gaits_mounted.py'), encoding='utf-8').read(); exec(re.search(r'^def amble\(.*?(?=^\S)', src, re.M | re.S).group(), G); b = M.b; G.update(STEP=WAY['march'] / b.scale, REST_=.66); steps, M.walk_ = Steps('march', WAY['march']), M.walk
        def pose(m, i, n, d):
            bp = b.pose; M.walk = type('W', (), {'__getitem__': lambda _, k: steps[k]})()
            def horse_(**k): h = {**G['amble'](i / n), **{q: k[q] for q in ('neck', 'head', 'tail', 'swish', 'ears')}}; bp(**mh.planted(h)); bpy.context.view_layer.update(); b.root.location.z -= b.low(); bpy.context.view_layer.update()
            b.pose = horse_; was('walk', 8 * i / n, 8, d); b.pose = bp; M.walk = M.walk_
    elif KIND in ('supplycart', 'caravan'):
        import moves_beasts as mb
        def pose(m, i, n, d):
            if not M.oxen: M.herd()
            k = MOVES[m]['strides']; M.gait = mb.cattle_gait('pull' if m == 'march' else 'trot'); M.gait.stride = WAY[m] / k; M.gait.body = M.gait.body if m == 'march' else yoked; was('walk', 8 * k * i / n, 8, d); rolled(M, m, i / n)
    elif KIND == 'jinjicart':
        men(HOME); M.pace = HOME.STRIDE; keep = HOME.walk
        def pose(m, i, n, d): HOME.walk = lambda _: Steps(m, WAY[m]); was('walk', 8 * i / n, 8, d); HOME.walk = keep; rolled(M, m, i / n)
    elif KIND == 'stonethrower':
        own = HOME.own; men(own)
        def pose(m, i, n, d):
            S = Steps(m, WAY[m]); keep, walk_ = own.push, pe.walk; own.push = lambda i_, late=0, sp=24: {**S[i_ + late], 'sp': sp, 'head': -14, **HOME.ELB}; pe.walk = lambda _: S; was('walk', 8 * i / n, 8, d); own.push, pe.walk = keep, walk_; rolled(M, m, i / n)
    folk = (M.men if KIND == 'stonethrower' else M.J if KIND == 'jinjicart' else {'man': M.J} if KIND == 'trader' else {'man': M.man} if KIND == 'jalnaload' else {}).values()

    def pose_(anim, i, n, d):
        (pose if anim in MOVES else was)(anim, i, n, d)
        for o in bpy.data.objects:      # nobody bleeds: the empty stain under each man would be a red point
            if anim in MOVES and any(o in (J['pool'], *J['pool'].children) for J in folk): o.hide_render = True
        bpy.context.view_layer.update()
    M.pose = pose_; return M


def yoked(t, pull=1):
    """The trunk of an ox that trots under the yoke: the spring of the trot, but neck and back as it pulls, so that the cloth lies as in the walk; the tail hangs, clear of the cart."""
    import moves_beasts as mb; a, b = mb.cow_walk(0, pull), mb.cow_trot(t); return {**b, **{k: a[k] for k in ('neck', 'arch', 'bend', 'chest') if k in a}, 'head': a['head'] + 2 * math.cos(2 * PI2 * (t - .34)), 'tail': 8 + 4 * math.cos(2 * PI2 * (t - .3)), 'x': a['x'], 'z': a['z'] - .004 - .010 * (1 - pull) + .012 * math.cos(2 * PI2 * (t - .22)), 'pitch': a['pitch'] + .5 * math.cos(2 * PI2 * (t - .1)), 'roll': b['roll'] * .65, 'yaw': 0, 'flick': b['flick'] * .4, 'swish': b['swish'] * .5}


def rolled(M, m, t):
    for w in M.wheels: w.rotation_euler = (0, MOVES[m]['turn'] * PI2 * t - M.car.rotation_euler.y, 0)      # the car nods on its axle; the wheel does not nod with it


X.Mounted = made


def add():
    n = sum(c for _, c, _, _ in SETS[KIND]); SETS[KIND] = [*SETS[KIND], *((m, v['n'], '', None) for m, v in MOVES.items())]; return list(range(n, n + sum(v['n'] for v in MOVES.values())))


def tiles(m): return WAY[m] * X.SIZE


def prove():
    """Every foot that stands and every wheel: the way it goes back from picture to picture, against the way of the body."""
    scene(64, 64, 32, 32); M = X.Mounted(KIND); wheels = getattr(M, 'wheels', []); on_wheel = {o for w in wheels for o in w.children_recursive}
    for m, v in MOVES.items():
        n = v['n']; way = WAY[m] / n; P, turns, low = [], [], []
        for i in range(n + 1):
            M.pose(m, i, n, 2); Q = []; turns.append([w.matrix_world.to_3x3().normalized().copy() for w in wheels]); dg = bpy.context.evaluated_depsgraph_get()
            for o in bpy.data.objects:
                if o.type != 'MESH' or o.hide_render or o in on_wheel or KIND == 'jalnaload' and o not in M.b.meshes or o.name.startswith(('ground', 'Plane')): continue
                e = o.evaluated_get(dg); me_ = e.to_mesh(); c = np.empty(len(me_.vertices) * 3, np.float32); me_.vertices.foreach_get('co', c); w = np.array(o.matrix_world); c = c.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; e.to_mesh_clear(); c = c[c[:, 2] < .045]
                if len(c) and np.ptp(c[:, 0]) < 1 and np.ptp(c[:, 1]) < 4: Q.append(c)
            P.append(np.concatenate(Q))
            for w in wheels:
                c = np.concatenate([np.array([o.matrix_world @ q.co for q in o.data.vertices]) for o in w.children_recursive if o.type == 'MESH']); low.append(c[:, 2].min())
        G = [feet(p) for p in P]; back = []; crew = getattr(M, 'men', None) if KIND == 'stonethrower' else getattr(M, 'J', None) if KIND == 'jinjicart' else {'man': M.J} if KIND == 'trader' else {'man': M.man} if KIND == 'jalnaload' and not os.environ.get('HOOVES') else None      # HOOVES=1: the horse of the jalnaload instead of its man
        if crew:      # men roll over their soles: heel and ball of the foot are followed each by itself, as in gaits.py
            G = []
            for i in range(n + 1):
                M.pose(m, i, n, 2); G.append({(k, sd, e): (lambda q: (-q.y, q.z))(J['an' + sd].matrix_world @ Vector((e, 0, -pe.SOLE))) for k, J in crew.items() for sd in 'LR' for e in (.095, -.045)})
            back = [a[k][0] - b[k][0] for a, b in zip(G, G[1:]) for k in a if max(a[k][1], b[k][1]) < .010]; G = []
        for a_, b_ in zip(G, G[1:]):
            for a in a_:
                if a[2] > FLAT: continue
                q = [(a[0] - b[0], a[3] - b[3], a[4] - b[4]) for b in b_ if abs(a[1] - b[1]) < .05 and b[2] <= FLAT and abs(a[0] - b[0] - way) < max(way, .03)]
                if q: back.append(min((z for r in q for z in r), key=lambda z: abs(z - way)))      # by its middle, its toe or its heel: a foot rolls
        back = np.array(back); print('%s %s: %d pictures, %.3f tiles a round; body %.2f points a picture, standing feet %.2f in the middle (slip %.1f %%), nine of ten within %.1f %%; %d steps measured; lowest %.3f' % (KIND, m, n, tiles(m), way * 90.51 * X.SIZE, np.median(back) * 90.51 * X.SIZE, 100 * abs(np.median(back) - way) / way, 100 * np.quantile(abs(back - way), .9) / way, len(back), min(p[:, 2].min() for p in P)), flush=True)
        if os.environ.get('ALL'): print(np.round(np.sort(back / way), 2).tolist())
        if wheels:
            step = [(b.inverted() @ a).to_quaternion().angle * K['wheel'] for s, t in zip(turns, turns[1:]) for a, b in zip(s, t)]; print('%s %s: wheels roll %.4f to %.4f a picture, body goes %.4f: slip %.2f %%; %.1f degrees a picture; tyre %.3f to %.3f above the ground' % (KIND, m, min(step), max(step), way, 100 * max(abs(s - way) for s in step) / way, math.degrees(way / K['wheel']), min(low), max(low)), flush=True)


FLAT = .030
def feet(Q):
    out = []; Q = Q[np.argsort(Q[:, 2])]
    while len(Q):
        d = np.hypot(*(Q - Q[0])[:, :2].T) < .17; f = Q[d]; Q = Q[~d]; z = f[:, 2].min(); g = f[f[:, 2] < z + .012]
        if len(f) > 4: out.append((-f[:, 1].mean(), f[:, 0].mean(), z, -g[:, 1].min(), -g[:, 1].max()))
    return out


def join():
    new = add(); pal = X.kept(KIND); cut = {}; ax, ay, w_, h_ = (round(v * X.SIZE) for v in (X.SAX, X.SAY, X.SW, X.SH)); un = HOME.keep_plum(X.unpink) if KIND in getattr(HOME, 'PLUM', ()) else X.unpink; calm = .5 if KIND in X.BAY else 0; count = [v['n'] for v in MOVES.values()]; starts = [sum(count[:j]) for j in range(len(count))]
    for d in DIRS:
        z = np.load(os.path.join(OUTDIR, '%s_%d.npz' % (KIND, d)))
        for f in new:
            v = z[str(f)]; im = sprite(*X.settle(un(v[..., :3]), v[..., 3] > .5, v[..., 4], False, calm), pal); b = im.getchannel('A').getbbox(); cut[d, f] = (im.crop(b), ax - b[0], ay - b[1])
            if b[0] == 0 or b[1] == 0 or b[2] == w_ or b[3] == h_: print('CLIPPED', KIND, d, f, b)
    W = 2048; x = y = row = 0; pos = {}
    for k in sorted(cut, key=lambda k: (sum(k[1] - new[0] >= v for v in starts), -cut[k][0].height)):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row)); [sheet.paste(cut[k][0], p) for k, p in pos.items()]; name = '%s_gait.png' % KIND; pace = {m: round(v['n'] / tiles(m), 3) for m, v in MOVES.items()}
    def put(man_):
        m = man_['units'][KIND]; files = [f for f in (m.get('files') or [m['file']]) if f != name]; full = per = len(m['frames']) // 8
        if 'march' in m['anims']: per = m['anims']['march'][0]
        assert m['dirs'] == DIRS; old = [m['frames'][d * full:d * full + per] for d in range(8)]; files.append(name)
        m['frames'] = [f for d in DIRS for f in [*old[d], *([*pos[d, k], *cut[d, k][0].size, *cut[d, k][1:], len(files) - 1] for k in new)]]; m['files'] = files; m['anims'].update({a: [per + s, c] for a, s, c in zip(MOVES, starts, count)})
        m['pace'] = {**pace, **({'at': K['at']} if 'run' in pace else {}), **({'once': 1} if 'wheel' in K and 'run' in pace else {})}
    gaits.manifest_(put); save_png(sheet, os.path.join(SPR, name)); print(KIND, sheet.size, os.path.getsize(os.path.join(SPR, name)) // 1024, 'KB', pace)


if JOB == 'prove': prove()
elif JOB == 'join': join()
else:
    new = add(); os.environ['FR'] = os.environ.get('FR') or ','.join(map(str, new)); X.OUT = OUTDIR
    if os.environ.get('QUICK'):      # half the light samples: quick() of gaits_mounted.py
        import re; exec(re.search(r'^def quick\(\):.*?(?=^\S)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gaits_mounted.py'), encoding='utf-8').read(), re.M | re.S).group()); quick()
    X.render_dir(KIND, DIR)
if os.path.exists(X.TMP): os.remove(X.TMP)
