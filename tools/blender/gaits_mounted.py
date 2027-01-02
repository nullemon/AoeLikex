"""A slow true walk for elephants, a gallop and a trot of 16 pictures for horses: like gaits.py, which does the same for men on foot.

    python3 tools/blender/gaits_mounted.py <outdir> <kind>:<dir>        draws the new pictures of one direction (0-7)
                                                                        with ONLY=amble (or march, run): only that movement
    python3 tools/blender/gaits_mounted.py <outdir> prove:<kind>        way of the hooves and feet that stand, measured on the model
    python3 tools/blender/gaits_mounted.py <outdir> join:<kind>         puts them into the game: a sheet of its own, <kind>_gait.png, beside the finished ones
    python3 tools/blender/gaits_mounted.py <outdir> dye:<kind>          the same for a rider who is the Afghan one in another coat (DYES in mewar.py); join lodihorse first

Elephants get `march` only: longer steps than their old walk, so that they put down their feet more slowly at the same speed. Horses get `march` (a trot, below PACE_AT), `run` (the gallop) and `amble`
(a true walk in four beats, below SLOW_AT; `walk` is the name of the old pictures). Riders drawn before there was an `amble` have none and trot at every slow speed. `join` takes what is drawn. Chariots have all three too, with turning wheels: gaits_wheels.py.
The last steps of a charge (`lift`, `rush`: js/charge.js) stay the 8 pictures they are; `rush` in `pace` says how many of those go to a tile.
"""
import sys, os, re, math
if len(sys.argv) != 3: sys.exit(__doc__)
WHAT_ = sys.argv[2]; JOB = WHAT_.split(':')[0] if WHAT_.startswith(('prove:', 'join:', 'dye:')) else ''; KIND = WHAT_.split(':')[1 if JOB else 0]; HERE = os.path.dirname(os.path.abspath(__file__)); OUTDIR = os.path.abspath(sys.argv[1])
import importlib, json
def home(kind):
    for f in ('scoutrider', 'heroes', 'mewar', 'maratha'):
        if any(re.search(r"\b%s='|[' ]%s[ '][a-z ]*'?\.split\(" % (kind, kind), t) for t in re.findall(r'^KIN(?: = dict|\.update)\((.*?)\)\s', open(os.path.join(HERE, f + '.py'), encoding='utf-8').read(), re.M | re.S)): return f
    return 'pixel_art'
sys.argv[2] = KIND + ':0'; HOME = importlib.import_module(home(KIND))
import pixel_art as X, people as pe, mounted as mo, moves_horse as mh, moves_elephant as me, elephant, horse, gaits
from pixel_art import *
SETS = pe.SETS; N = 16; PACE_AT = 2.2; SLOW_AT = 1.5      # tiles a second

elephant_old = elephant.CYCLE
WALK, STAND = 1.60, .65        # the elephant: ground covered in one round (it was 1.27), and the part of it a foot stands
TROT, DOWN_ = 1.62, .46        # the horse's trot; opposite legs go together
STEP, REST_ = 1.34, .62         # the horse's walk: ground covered in one round, and the part of it a hoof stands: so two or three are always on the ground
def beast(kind): return 'elephant' if mo.KIN.get(kind, kind) == 'elephant' or pe.KIN.get(kind) == 'elephant' else 'chariot' if mo.KIN.get(kind, kind) == 'chariot' else 'horse'
WHICH = beast(KIND)
def moves(): return ['march'] if WHICH == 'elephant' else ['march', 'run', 'amble']
if WHICH == 'chariot': import gaits_wheels as gw
def count(m): return gw.COUNT[m] if WHICH == 'chariot' else N      # pictures in a round


def trot(t, neck=0):
    """Two beats: left fore with right hind, right fore with left hind; a small spring between them. The head stays quiet."""
    c = lambda a, k=2: math.cos(2 * math.pi * k * (t - a)); p = mh.HO(z=-.030 + .012 * c(.0), pitch=.5 * c(.1), neck=2 + neck + 1.5 * c(.1), head=-6 - 1.5 * c(.1), tail=20 + 4 * c(.2), swish=4 * c(.3, 1), ears=(14, 14), roll=.8 * c(.2, 1)); r = TROT * DOWN_ / 2
    for n, o in (('FL', 0), ('RR', .02), ('FR', .5), ('RL', .52)):
        q = (t - o) % 1; mid = mh.REACH[n[0]] * .5
        if q < DOWN_: p[n] = (mid + r - TROT * q, 0, 26 * max(0, q / DOWN_ - .62) / .38 - 6 * max(0, 1 - q / .08)); continue
        u = (q - DOWN_) / (1 - DOWN_); e = gaits.curve(u, [(0, -r), (.30, -r * .62), (.70, r * .78), (1, r)], -TROT * (1 - DOWN_) * .5, -TROT * (1 - DOWN_) * .5); p[n] = (mid + e, (.24 if n[0] == 'F' else .17) * math.sin(math.pi * u) ** 1.15, 26 + 34 * math.sin(math.pi * min(1, u * 1.3)) - 32 * u)
    return p


def amble(t, neck=0):
    """Four beats, each hoof by itself: left hind, left fore, right hind, right fore. No spring; the head nods a little with each forefoot. The forefeet come an eighth before, the hind feet an eighth after the beat of the trot, so that the change from one to the other is small."""
    c = lambda a, k=2: math.cos(2 * math.pi * k * (t - a)); p = mh.HO(z=-.030 + .005 * c(.0), pitch=.4 * c(.12), neck=-4 + neck + 2.6 * c(.10), head=-5 - 1.2 * c(.16), tail=6 + 1.5 * c(.2), swish=5 * c(.3, 1), ears=(16, 18), roll=1.1 * c(.2, 1)); r = STEP * REST_ / 2
    for n, o in (('FL', .875), ('RR', .125), ('FR', .375), ('RL', .625)):
        q = (t - o) % 1; mid = mh.REACH[n[0]] * .5
        if q < REST_: p[n] = (mid + r - STEP * q, 0, 24 * max(0, q / REST_ - .74) / .26 - 5 * max(0, 1 - q / .08)); continue
        u = (q - REST_) / (1 - REST_); e = gaits.curve(u, [(0, -r), (.28, -r * .58), (.70, r * .74), (1, r)], -STEP * (1 - REST_) * .5, -STEP * (1 - REST_) * .5); p[n] = (mid + e, (.125 if n[0] == 'F' else .095) * math.sin(math.pi * u) ** 1.1, 24 + 20 * math.sin(math.pi * min(1, u * 1.3)) - 29 * u)
    return p


def sitting(who, t):
    """He sits deep and quiet and only goes with the back of the horse."""
    r = mh.between(mh.ride(who, .20), mh.ride(who, .70), .5); c = lambda a, k=2: math.cos(2 * math.pi * k * (t - a)); r['sp'] = r['sp'] * .25 + .8 * c(.12); r['sz'] = .004 + .003 * c(.1); r['sx'] = r['sx'] * .4; r['pull'] = (.012 * c(.10), 0, -.004 * c(.10)); return r


def rider(who, t):
    """He sits up in the trot and rises a little at every second beat."""
    r, s = mh.ride(who, .20), mh.ride(who, .70); r = mh.between(r, s, .5); c = lambda a, k=2: math.cos(2 * math.pi * k * (t - a)); r['sp'] = r['sp'] * .45 + 1.2 * c(.1); r['sz'] = .012 + .016 * c(.12, 1) + .006 * c(.1); r['pull'] = (.008 * c(.1), 0, 0); return r


def patched():
    if WHICH == 'elephant':
        elephant.CYCLE, elephant.DUTY = WALK, STAND; old = me.pose
        def pose_(M, anim, i, n, d):
            if anim != 'march': return old(M, anim, i, n, d)
            who = M.who if M.who in me.SCORE else M.kind; keep = me.SCORE[who]; me.SCORE[who] = {**keep, 'walk': [k * 8 / N for k in range(N)]}; old(M, 'walk', i, n, d); me.SCORE[who] = keep
        me.pose = pose_
    elif WHICH == 'chariot': gw.ready(globals())
    else:
        old_, was = mh.moment, mh.pose
        def moment(who, anim, i, n):
            if anim == 'march': k = 5 if who == 'alexander' else -4 if who == 'ghuridlancer' else 0; return trot(i / n, k), rider(who, i / n)
            if anim == 'amble': return amble(i / n, 5 if who == 'alexander' else -4 if who == 'ghuridlancer' else 0), sitting(who, i / n)
            return old_(who, 'walk' if anim == 'run' else anim, i, n)
        def pose_(M, anim, i, n, d): was(M, 'walk' if anim == 'run' else anim, i, n, d); M.riders[0][0]['gait'] = 'walk'
        mh.moment = moment; mh.pose = pose_


def add():
    n = sum(c for _, c, _, _ in SETS[KIND]); item = next(it for a, _, it, _ in SETS[KIND] if a == 'walk'); SETS[KIND] = [*SETS[KIND], *((m, count(m), item, None) for m in moves())]; return list(range(n, n + sum(map(count, moves()))))


def tiles(m, old=False):
    if WHICH == 'chariot': return X.SIZE * gw.FIFTH * gw.FIFTHS[m]
    M = X.Mounted(KIND) if not hasattr(tiles, 'M') else tiles.M; tiles.M = M; s = M.beasts[0][0].scale * X.SIZE
    return s * ((elephant_old if old else WALK) if WHICH == 'elephant' else {'march': TROT, 'amble': STEP}.get(m, mh.STRIDE))


def prove():
    """the way every standing foot goes back from picture to picture, against the way of the body"""
    add(); patched(); scene(64, 64, 32, 32); J = tiles.M = X.Mounted(KIND)
    for m in moves():
        P = []; N = count(m)
        for i in range(N):
            J.pose(m, i, N, 2); bpy.context.view_layer.update(); Q = []
            for o in (o for b, _ in J.beasts for o in b.meshes):
                if o.hide_render: continue
                v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); w = np.array(o.matrix_world); Q.append(v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
            Q = np.concatenate(Q); P.append(Q[Q[:, 2] < (.020 if WHICH == 'elephant' else .030)])
        def feet(Q):
            out = []
            while len(Q): d = np.hypot(*(Q - Q[0])[:, :2].T) < .16; out.append((-Q[d][:, 1].mean(), Q[d][:, 0].mean(), len(Q[d]))); Q = Q[~d]
            return [f for f in out if f[2] > 4]
        way = tiles(m) / X.SIZE / N; back = [min((a[0] - b[0] for b in feet(P[(i + 1) % N]) if abs(a[1] - b[1]) < .07 and abs(a[0] - b[0] - way) < way), key=lambda v: abs(v - way), default=None) for i in range(N) for a in feet(P[i])]; back = [b for b in back if b]
        print('%s %s: %.2f tiles a round; body %.1f points a picture, feet %.1f in the middle; slip %.1f %% (%d steps measured)' % (KIND, m, tiles(m), way * 90.51 * X.SIZE, np.median(back) * 90.51 * X.SIZE, 100 * abs(np.median(back) - way) / way, len(back)), flush=True)
        if WHICH == 'chariot': step, low = gw.rolled(J, m, lambda a, i: J.pose(a, i, N, 2)); print('%s %s: wheel rolls %.4f to %.4f a picture, body goes %.4f; slip %.2f %%; %.1f degrees a picture, spokes 36 apart; tyre %.3f to %.3f above the ground' % (KIND, m, min(step), max(step), way, 100 * max(abs(v - way) for v in step) / way, math.degrees(way / gw.RIM), min(low), max(low)), flush=True)


def join():
    new = add(); drawn = np.load(os.path.join(OUTDIR, KIND + '_0.npz')).files; new = [f for f in new if str(f) in drawn]; has = [m for j, m in enumerate(moves()) if sum(map(count, moves()[:j + 1])) <= len(new)]; starts = [sum(map(count, has[:j])) for j in range(len(has))]; pal = X.kept(KIND); cut = {}; ax, ay, w_, h_ = (round(v * X.SIZE) for v in (X.SAX, X.SAY, X.SW, X.SH)); un = HOME.keep_plum(X.unpink) if KIND in getattr(HOME, 'PLUM', ()) else X.unpink; calm = .5 if KIND in X.BAY else 0; pace = {m: round(count(m) / tiles(m), 3) for m in has}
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
    sheet = Image.new('RGBA', (W, y + row)); [sheet.paste(cut[k][0], p) for k, p in pos.items()]; name = '%s_gait.png' % KIND
    def put(man):
        m = man['units'][KIND]; files = [f for f in (m.get('files') or [m['file']]) if f != name]; full = per = len(m['frames']) // 8
        if 'march' in m['anims']: per = m['anims']['march'][0]
        assert m['dirs'] == DIRS; old = [m['frames'][d * full:d * full + per] for d in range(8)]; files.append(name)
        m['frames'] = [f for d in DIRS for f in [*old[d], *([*pos[d, k], *cut[d, k][0].size, *cut[d, k][1:], len(files) - 1] for k in new)]]; m['files'] = files; m['anims'].update({a: [per + starts[j], count(a)] for j, a in enumerate(has)})
        m['pace'] = {**pace, **({'at': PACE_AT} if 'run' in pace else {}), **({'once': 1} if WHICH == 'chariot' else {}), **({'slow': SLOW_AT} if 'amble' in pace else {}), **({'rush': round(8 / tiles('run', True), 3)} if 'rush' in m['anims'] else {})}
    gaits.manifest_(put); save_png(sheet, os.path.join(SPR, name)); print(KIND, sheet.size, os.path.getsize(os.path.join(SPR, name)) // 1024, 'KB', pace)


def dye():
    import colorsys; sys.argv[2] = 'lodihorse:0'; import mewar
    hue, sat, light = mewar.DYES[KIND]; name = '%s_gait.png' % KIND; im = Image.open(os.path.join(SPR, 'lodihorse_gait.png')); pal = im.mode == 'P'; a = np.array(im.getpalette(), int).reshape(-1, 3) if pal else np.array(im.convert('RGBA')); flat = a.reshape(-1, a.shape[-1]); was = flat[:, :3].copy(); n = 0
    for c in np.unique(was, axis=0):
        h, s, v = colorsys.rgb_to_hsv(*(c / 255))
        if 195 < h * 360 < 240 and s > .38: flat[(was == c).all(1), :3] = [round(min(1, x) * 255) for x in colorsys.hsv_to_rgb(hue / 360, min(1, s * sat / .73), min(1, v * light))]; n += 1
    def put(man):
        m, o = man['units'][KIND], man['units']['lodihorse']; files = [f for f in m['files'] if f != name]; full = len(m['frames']) // 8; per = m['anims'].get('march', [full])[0]; first, all_ = o['anims']['march'][0], len(o['frames']) // 8; assert m['dirs'] == o['dirs']
        m['frames'] = [f for d in range(8) for f in [*m['frames'][d * full:d * full + per], *([*q[:-1], len(files)] for q in o['frames'][d * all_ + first:(d + 1) * all_])]]
        m['files'] = [*files, name]; m['anims'].update({g: [per + o['anims'][g][0] - first, N] for g in ('march', 'run')}); m['pace'] = {k: v for k, v in o['pace'].items() if k != 'rush' or 'rush' in m['anims']}
    gaits.manifest_(put)
    if pal: im.putpalette(a.astype(np.uint8).flatten().tolist()); im.save(os.path.join(SPR, name), optimize=True, **({'transparency': im.info['transparency']} if 'transparency' in im.info else {}))
    else: Image.fromarray(a.astype(np.uint8)).save(os.path.join(SPR, name), optimize=True)
    print(KIND, n, 'colours turned', os.path.getsize(os.path.join(SPR, name)) // 1024, 'KB')


def quick():
    """QUICK=1: half the light samples. At this size nobody sees it (a different throw of the dice changes the picture as much), and it is done sooner."""
    import core, inspect; old = X.scene; src = inspect.getsource(core.relief); assert src.count('c.samples = 5') == 1; exec(src.replace('c.samples = 5', 'c.samples = 3'), core.__dict__)
    def scene(*a, **k): g = old(*a, **k); bpy.context.scene.cycles.samples = 4; return g
    X.scene = scene; deep, rel = core.deepen, core.relief
    def deepen(a, w, h):      # only where the figure is; the empty rest stays empty
        g, cov = rel(w, h); on = (a[..., 3] > 0) | (np.asarray(cov).reshape(a.shape[:2]) > 0); y, x = np.where(on.any(1))[0], np.where(on.any(0))[0]; b = (slice(max(0, y[0] - 8), y[-1] + 9), slice(max(0, x[0] - 8), x[-1] + 9))
        core.relief = lambda *_: (g[b], cov[b]); out = np.zeros_like(a); out[b] = deep(a[b], w, h); return out
    core.deepen = deepen


if JOB == 'prove': prove()
elif JOB == 'dye': dye()
elif JOB == 'join': join()
else: new = add(); new = [f for f, m in zip(new, [m for m in moves() for _ in range(count(m))]) if m in os.environ.get('ONLY', m).split(',')]; patched(); os.environ.get('QUICK') and quick(); os.environ['FR'] = os.environ.get('FR') or ','.join(map(str, new)); X.OUT = OUTDIR; X.render_dir(KIND, int(WHAT_.split(':')[1]))
if os.path.exists(X.TMP): os.remove(X.TMP)
