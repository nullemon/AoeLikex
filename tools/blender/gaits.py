"""A true walk (march) and a true run for men on foot: the standing foot stays on its place on the ground.

    python3 tools/blender/gaits.py <outdir> <kind>:<dir>        draws the 32 new pictures of one direction (0-7)
    python3 tools/blender/gaits.py <outdir> prove:<kind>        table: way of the body against way of the standing foot, picture by picture
    python3 tools/blender/gaits.py <outdir> join:<kind>         puts them into the game: a sheet of its own beside the finished one, which is not touched

march and run have 16 pictures a round (two steps), both begin as the left foot comes down, so the game may change from one to the other at any footfall.
While a foot stands it goes back under the body by exactly the way the man covers. manifest.json gets, for each kind, pace: {march, run}: pictures per tile.
Everything above the hips (weapon, shield, load) is taken from the kind's own old walk. idle, attack, hurt, die, rot and the old walk stay as they are.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) != 3: sys.exit(__doc__)
WHAT_ = sys.argv[2]; JOB = WHAT_.split(':')[0] if WHAT_.startswith(('prove:', 'join:')) else ''; KIND = WHAT_.split(':')[1 if JOB else 0]
import re, json, importlib
import numpy as np


def home(kind):
    """the file in which the kind is dressed: it readies picture, size and movements when it is loaded for that kind"""
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ('people', 'maratha', 'soldiers', 'newfolk', 'footheroes'):
        if re.search(r"GEAR\['%s'\]|GEAR\.update\([^\n]*\b%s=" % (kind, kind), open(os.path.join(here, f + '.py'), encoding='utf-8').read()): return f
    return {'robber': 'footheroes'}.get(kind, 'people')


sys.argv[2] = KIND + ':0'; HOME = home(KIND); HOME == 'people' or importlib.import_module(HOME)
import pixel_art as X, people as pe
from pixel_art import *
SETS, SIZE, SW, SH, SAX, SAY = pe.SETS, X.SIZE, X.SW, X.SH, X.SAX, X.SAY; frame_pose, frames_of = pe.frame_pose, pe.frames_of; OUT = os.path.abspath(sys.argv[1])

N = 16
# round: way of one whole round in the figure's own measure (hip .63 high); duty: how long a foot stands; x0: where it comes down; then the way through the air: share, ahead, lift, heel
GAIT = {'march': dict(round=1.05, duty=.60, x0=.225, air=[(0, None, 0, 44), (.22, -.36, .060, 60), (.50, -.06, .075, 26), (.78, .22, .050, -12), (1, None, 0, -17)], heel=(.30, 1.5)),
        'run': dict(round=1.70, duty=.31, x0=.165, air=[(0, None, 0, 46), (.18, -.41, .120, 82), (.42, -.17, .255, 92), (.64, .14, .190, 38), (.84, .275, .085, 0), (1, None, 0, -7)], heel=(.13, 1.3))}


def curve(u, pts, s0, s1):
    """smooth through points, with given slopes at both ends"""
    p = np.array(pts, float); n = len(p); h = np.diff(p[:, 0]); d = np.diff(p[:, 1]) / h; m = np.zeros(n); m[1:-1] = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]); m[0], m[-1] = s0, s1; i = min(max(int(np.searchsorted(p[:, 0], u, side='right')) - 1, 0), n - 2); t = (u - p[i, 0]) / h[i]
    return float((2 * t ** 3 - 3 * t * t + 1) * p[i, 1] + (t ** 3 - 2 * t * t + t) * m[i] * h[i] + (3 * t * t - 2 * t ** 3) * p[i + 1, 1] + (t ** 3 - t * t) * m[i + 1] * h[i])


def foot(g, q):
    """One foot through a round, q 0..1 from its coming down: (ahead, lift, heel angle)."""
    G = GAIT[g]; du, L, x0 = G['duty'], G['round'], G['x0']; A = G['air']
    if q < du:
        a, pw = G['heel']; return x0 - L * q, 0., A[-1][3] * max(0., 1 - q / .07) + A[0][3] * max(0., (q - a) / (du - a)) ** pw
    u = (q - du) / (1 - du); back = -L * (1 - du); x = curve(u, [(0, x0 - L * du)] + [(k[0], k[1]) for k in A[1:-1]] + [(1, x0)], back, back)
    return x, max(0., curve(u, [(k[0], k[2]) for k in A], .35, -.30)), curve(u, [(k[0], k[3]) for k in A], 120, -10)


def old_walk(kind, q):
    """the kind's own old walk at any moment of its round"""
    item, c, keys = next((it, c, k) for n, c, it, k in SETS[kind] if n == 'walk'); x = q * c; i = int(x) % c; u = x - int(x); a, b = (frame_pose(kind, 'walk', j % c, c, keys) for j in (i, i + 1)); mix = lambda r, s: r + (s - r) * u
    return {k: tuple(map(mix, a[k], b[k])) if isinstance(a[k], tuple) else mix(a[k], b[k]) for k in a}


def pose(kind, g, i, n):
    q = i / n; G = GAIT[g]; p = old_walk(kind, q); run = g == 'run'; s = math.cos(2 * math.pi * q); (lx, lz, lf), (rx, rz, rf) = foot(g, q), foot(g, (q + .5) % 1); mid = G['duty'] / 2; low = math.cos(4 * math.pi * (q - mid)); w = math.sin(2 * math.pi * (q - .03))
    dz = (.060 + .034 * low) if run else (.030 - .014 * low); bob = -(dz - (.060 if run else .030)); wide = .034 if run else .046
    p.update(foot=1, gL=(lx, wide, lz), gR=(rx, -wide, rz), fL=lf, fR=rf, tL=3 if run else 5, tR=3 if run else 5, dz=dz, y=(.008 if run else .014) * w, pr=(2 if run else 3) * w, sr=-(2 if run else 3) * w, py=(-11 if run else -8) * s, x=.0)
    p['sp'] = p['sp'] + (11 if run else 1.5) + (2 * low if run else 0); p['head'] = p['head'] + (-5 if run else 0); p['sy'] = p['sy'] * (1.25 if run else 1.05); p['hy'] = -p['sy'] * .45
    for sd in 'RL':
        if p['arm' + sd] > .5: o = p['o' + sd]; p['o' + sd] = (o[0] + (.045 if run else 0), o[1], o[2] + bob - (.015 if run else 0))
        else: a = p['a' + sd]; p['a' + sd] = (a[0] * (1.35 if run else 1.), *a[1:]); p['e' + sd] = p['e' + sd] + (38 if run and p['e' + sd] < 60 else 0)
    p['air'] = min(lz, rz); return p


def add(kind):
    """the two new movements at the end of the kind's list; returns the numbers of their pictures"""
    n = sum(c for _, c, _, _ in SETS[kind]); item = next(it for a, _, it, _ in SETS[kind] if a == 'walk'); SETS[kind] = [*SETS[kind], *((g, N, item, lambda i, n, g=g: pose(kind, g, i, n)) for g in ('march', 'run'))]; return list(range(n, n + 2 * N))


def manifest_(edit):
    """as manifest() in core.py, but every line that is not changed stays where it is"""
    import fcntl; k = os.open(SPR, os.O_RDONLY); fcntl.flock(k, fcntl.LOCK_EX); p = os.path.join(SPR, 'manifest.json'); m = json.load(open(p)); edit(m); t = '%s.%d' % (p, os.getpid())
    with open(t, 'w') as f: json.dump(m, f, indent=1)
    os.replace(t, p); os.close(k)


def tiles(kind, g): return GAIT[g]['round'] * pe.SCALE * SIZE          # one unit of a house is one tile; people are drawn SIZE of that


def lifted(J, p):
    """in the moment in the air nothing touches the ground: apply() has put the lowest foot on it"""
    if p['air'] > 0: J['root'].location.z += p['air'] * pe.SCALE; bpy.context.view_layer.update()


def draw(kind, d):
    new = add(kind); old = X.apply
    def apply_(J, p, *a, **k): old(J, p, *a, **k); 'air' in p and lifted(J, p)
    X.apply = apply_; os.environ['FR'] = os.environ.get('FR') or ','.join(map(str, new)); X.render_dir(kind, d)


def prove(kind):
    add(kind); scene(64, 64, 32, 32); J = X.soldier(kind); worst = {}
    for g in ('march', 'run'):
        way = GAIT[g]['round'] * pe.SCALE / N; rows = []; pts = {}
        for i in range(N):
            p = pose(kind, g, i, N); X.apply(J, p, 2, g, i, SETS[kind][-1][2]); lifted(J, p); fwd = Matrix.Rotation(R(-90), 3, 'Z') @ Vector((1, 0, 0))
            for sd in 'LR':
                q = (i / N + (.5 if sd == 'R' else 0)) % 1; M = J['an' + sd].matrix_world; f = p['f' + sd]; local = Vector((.095 if f > 0 else -.045, 0, -pe.SOLE)); pts[i, sd] = (q < GAIT[g]['duty'], f, *(((M @ Vector(k)).dot(fwd), (M @ Vector(k)).z) for k in ((.095, 0, -pe.SOLE), (-.045, 0, -pe.SOLE))))
        for i in range(N):
            for sd in 'LR':
                a, b = pts[i, sd], pts[(i + 1) % N, sd]
                if a[0] and b[0]: k = 2 if b[1] > 0 or a[1] > 0 else 3; back = a[k][0] - b[k][0]; rows.append((i, sd, back, abs(way - back) / way, a[k][1]))
        slip = [r[3] for r in rows]; worst[g] = max(slip); u = 90.51 * SIZE; print('%s %s: body %.1f points a picture (%.0f a round, %.2f tiles); standing foot %.1f to %.1f; slip mean %.1f %%, worst %.1f %%; sole at most %.1f points off the ground; %d pictures without a foot on it' % (kind, g, way * u, way * u * N, tiles(kind, g), min(r[2] for r in rows) * u, max(r[2] for r in rows) * u, 100 * np.mean(slip), 100 * max(slip), max(abs(r[4]) for r in rows) * u, sum(not (pts[i, 'L'][0] or pts[i, 'R'][0]) for i in range(N))), flush=True)
    return worst


def join(kind):
    """a sheet of its own, in the colours of the finished one"""
    new = add(kind); fr = frames_of(kind); pal = kept(kind); cut = {}; ax, ay, w_, h_ = round(SAX * SIZE), round(SAY * SIZE), round(SW * SIZE), round(SH * SIZE)
    for d in DIRS:
        z = np.load(os.path.join(OUT, '%s_%d.npz' % (kind, d)))
        for f in new:
            v = z[str(f)]; im = sprite(*X.settle(unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], False), pal); b = im.getchannel('A').getbbox(); cut[d, f] = (im.crop(b), ax - b[0], ay - b[1])
            if b[0] == 0 or b[1] == 0 or b[2] == w_ or b[3] == h_: print('CLIPPED', kind, d, f, b)
    W = 1024 if sum((v[0].width + 1) * (v[0].height + 1) for v in cut.values()) < 1024 * 1900 else 2048; x = y = row = 0; pos = {}
    for k in sorted(cut, key=lambda k: (k[1] >= new[N], -cut[k][0].height)):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row)); [sheet.paste(cut[k][0], p) for k, p in pos.items()]
    def put(man):
        m = man['units'][kind]; per = len(m['frames']) // 8; files = [f for f in (m.get('files') or [m['file']])]
        if 'run' in m['anims']:      # drawn before: only the new pictures are changed
            per = min(m['anims']['march'][0], m['anims']['run'][0]); full = len(m['frames']) // 8; m['frames'] = [f for d in range(8) for f in m['frames'][d * full:d * full + per]]; files = files[:-1]
        assert m['dirs'] == DIRS, kind; name = '%s_gait.png' % kind; files.append(name); part = len(files) - 1
        m['frames'] = [f for d in DIRS for f in [*m['frames'][d * per:d * per + per], *([*pos[d, k], *cut[d, k][0].size, *cut[d, k][1:], part] for k in new)]]; m['files'] = files; m['anims'].update(march=[per, N], run=[per + N, N]); m['pace'] = {g: round(N / tiles(kind, g), 3) for g in ('march', 'run')}
    manifest_(put); save_png(sheet, os.path.join(SPR, '%s_gait.png' % kind)); print(kind, sheet.size, os.path.getsize(os.path.join(SPR, '%s_gait.png' % kind)) // 1024, 'KB')


if __name__ == '__main__':
    k = WHAT_.split(':')
    if JOB == 'prove': prove(k[1])
    elif JOB == 'join': join(k[1])
    else: draw(k[0], int(k[1]))
    if os.path.exists(X.TMP): os.remove(X.TMP)
