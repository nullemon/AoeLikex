"""What time does to a building: algae below ledges and at the damp foot, moss in the joints and on the roof, tufts, ferns, a creeper, at last a
peepal seedling in a crack. Four steps, each the one before grown on. Everything sits on the real surface: rays from the game's camera tell for every
pixel of the finished picture which place, slope and piece of the model it shows. Stains colour that very pixel, plants are modelled and rendered.

    python3 tools/blender/grow.py <outdir> <name>        writes <name>_grow.png, .json and an enlarged <name>_grow_view.png
    python3 tools/blender/grow.py <outdir> <name>_fall   the ruin swallowed by green in two steps: <name>_wild.png
    python3 tools/blender/kit.py <outdir> install        copies them into the game: manifest groups "grows" and "wilds"

PAINT=1: a quick look at the stains alone, nothing is rendered. MASKS=3,19: only these pieces of a wall.
Names: every building of every age; gate_x and gate_y serve for shut and open leaves alike. The sheet holds only what differs from the usual picture,
to be laid over it (js/weathering.js). Frames: the four steps; for a wall the four steps of each way its neighbours can stand, and then
VARIANTS more for a straight piece (3 and 12), so that a long wall does not repeat itself. The wall of age 2 has one picture for all ways: its sheet holds four growths of it."""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import hurt as U
from hurt import *
from core import OUT, WHAT, SPR, TMP
from scipy import ndimage as nd

STEPS = (.25, .5, .75, 1.)
VARIANTS = 2
WALL = WHAT in SHEETS or WHAT == 'wall_a2'
GATE = WHAT.startswith('gate')
WILD = U.FALLS          # the ruin, which nobody cares for
FORT = WILD or WALL or GATE or WHAT.startswith('tower') or WHAT.startswith('lookout')          # others are lived in and cared for: they grow less
CARE = 1.15 if WILD else 1. if FORT else .62
C8 = lambda *h: np.array([[int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in h], float)
MOSS = C8('#26341a', '#38491f', '#4f6326', '#6b7f2f', '#8b9c3d', '#a9b552')
ALGA = C8('#1a2118', '#28311f', '#3b4628', '#525c35', '#6b7347', '#868b5e')
GREY = C8('#262822', '#3a3c34', '#55574b', '#747567', '#939385', '#b4b3a4')
DRYM = C8('#33291a', '#4d3f22', '#6b5a2c', '#877339', '#a38f4b', '#bdab66')          # moss that the sun has browned
SOOT = C8('#121310', '#1b1c18', '#272823', '#34352e', '#434439', '#565648')          # black streaks of many rains
TROD = {'door', 'stairs', 'steps', 'lamp', 'lamps', 'plank_leaf', 'bamboo_leaf'}          # swept and used every day
lum = lambda a: a @ np.array([.3, .59, .11])
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


class Look:
    """Place, slope and sort of piece for every pixel of a picture."""
    def __init__(s, ts, frame, pic):
        W, H, AX, AY = frame; s.frame = frame; s.dg = bpy.context.evaluated_depsgraph_get(); s.sc = bpy.context.scene; s.by = {t.o.name: t for t in ts or []}
        s.rgb = np.zeros((H, W, 3)); s.on = np.zeros((H, W), bool); im, ax, ay = pic; a = np.array(im); y, x = AY - ay, AX - ax
        s.rgb[y:y + a.shape[0], x:x + a.shape[1]] = a[..., :3]; s.on[y:y + a.shape[0], x:x + a.shape[1]] = a[..., 3] == 255; s.old = np.zeros((H, W, 4), np.uint8); s.old[y:y + a.shape[0], x:x + a.shape[1]] = a
        s.p = np.full((H, W, 3), 99.); s.n = np.zeros((H, W, 3)); s.cl = np.full((H, W), '', object); s.col = np.full((H, W), '', object); s.isl = np.full((H, W), -1); ids = {}
        for j, i in zip(*np.where(s.on)):
            r = s.ray(RIGHT * ((i + .5 - AX) / PPU) + UP * ((AY - j - .5) / PPU) - VIEW * 40, VIEW)
            if r: s.p[j, i], s.n[j, i], s.cl[j, i], s.col[j, i] = r[:4]; s.isl[j, i] = ids.setdefault(r[4], len(ids))
        s.team = pa.team_of(s.rgb); s.hit = s.p[..., 0] < 50

    def ray(s, a, d):
        ok, p, n, f, o, _ = s.sc.ray_cast(s.dg, Vector(a), Vector(d))
        if not ok or o.is_shadow_catcher: return None
        n = np.array(n); n = n if n @ np.asarray(d) < 0 else -n; t = s.by.get(o.name)
        if not t: return np.array(p), n, 'body', '', o.name
        i = t.seen[1][t.seen[0][f][0]]; return np.array(p), n, 'late' if set(t.tag[i].split()) & TROD else t.cl[i], t.col, (o.name, i)

    def near(s, p, off=.3): return s.ray(np.asarray(p) - VIEW * off, VIEW)


def field(p, f, seed=0.):
    """Smooth noise at every pixel, spread evenly over 0 to 1."""
    q = noise(p.reshape(-1, 3) + 60 + seed * 7.13, f).reshape(p.shape[:2]); return np.clip((q - .5) * 1.9 + .5, 0, 1)


def ramp(cols, v):
    """Colour steps by brightness 0 to 1, hard edged as in the pictures."""
    return cols[np.clip((v * len(cols)).astype(int), 0, len(cols) - 1)]


class Damp:
    """Where stains and moss begin and how they spread."""
    def __init__(s, e, seed):
        s.e, s.seed = e, seed; H, W = e.on.shape; p, n = e.p, e.n; z = p[..., 2]; cl = e.cl; s.L = lum(e.rgb) / 255
        body, roof = np.isin(cl, ['body', 'skin', 'core', 'gable']), cl == 'roof'
        if WALL and not WILD: body &= cl != 'core'
        ok = e.on & e.hit & ~e.team
        if GATE: q = np.abs(p[..., 1 if '_y' in WHAT else 0]) < .80; ok &= ~(q & (z < 1.45))          # the way through and its leaves
        hsv = np.array(Image.fromarray(e.rgb.astype(np.uint8)).convert('HSV')).astype(float) / 255; gold = (hsv[..., 0] > .08) & (hsv[..., 0] < .17) & (hsv[..., 1] > .68) & (hsv[..., 2] > .6)
        e.cloth = (nd.uniform_filter(e.team.astype(float), 13) > .22) & (s.L > .5) & (hsv[..., 1] < .22); e.cloth = nd.binary_dilation(e.cloth, np.ones((3, 3))) & (hsv[..., 1] < .4) & (s.L > .35); ok &= ~e.cloth          # the white stripes of an awning
        s.body, s.roof = body & ok & ~gold, roof & ok & ~gold; s.floor = (cl == 'floor') & ok; s.live = s.body | s.roof
        k = e.isl.max() + 1; lab = np.where(e.isl >= 0, e.isl, k); cnt = np.bincount(lab.ravel(), minlength=k + 1); mean = lambda a: (np.bincount(lab.ravel(), a.ravel(), k + 1) / np.maximum(cnt, 1))[lab]
        s.white = s.live & (AGEN in (2, 4)) & (mean(hsv[..., 1]) < np.where(s.roof, .45, .24)) & (mean(hsv[..., 2]) > .62)
        s.wood = s.body & (AGEN == 1) if WHAT.split('_a')[0] in ('gate_x', 'gate_y', 'tower', 'lookout', 'wall', 'elephantpen', 'siegeyard', 'storehouse') else s.body & (hsv[..., 0] < .13) & (hsv[..., 1] > .5) & (mean(hsv[..., 2]) < .5)
        s.V = e.hit & (np.abs(n[..., 2]) < .5); s.UPW = e.hit & (n[..., 2] > .6); s.shade = np.clip(n[..., 0], 0, 1)          # the side away from the sun
        s.runs(); near = nd.uniform_filter(np.where(s.live, s.L, 0), 7) / np.maximum(nd.uniform_filter(s.live.astype(float), 7), .05); s.joint = s.live & (s.L < near * .74)
        s.z = z; s.n1, s.n2, s.n3 = field(p, 1.5, seed), field(p, 4.2, seed + 1), field(p, 10., seed + 2); s.clump = .5 * s.n1 + .33 * s.n2 + .17 * s.n3

    def runs(s):
        """For every upright surface: how far below its ledge, how high above its foot."""
        e = s.e; H, W = e.on.shape; p, n, V = e.p.copy(), e.n, s.V & s.live; d = np.zeros((H, W)); s.top = np.zeros((H, W)); s.run = np.zeros((H, W)); s.base = np.full((H, W), 9.); s.foot = np.zeros((H, W), bool)
        for gap in (1, 2, 3):          # a ray that falls into a joint does not end the wall: what is flush above and below goes through
            a, b = slice(None, -gap - 1), slice(gap + 1, None); flush = V[a] & V[b] & (np.abs(((p[b] - p[a]) * n[b]).sum(-1)) < .045)
            for q in range(1, gap + 1):
                m = slice(q, q - gap - 1); k = flush & ~(V[m] & (np.abs(((p[m] - p[a]) * n[b]).sum(-1)) < .045)) & e.on[m] & (e.cl[m] != 'late') & ~e.team[m]; t = q / (gap + 1); p[m] = np.where(k[..., None], p[a] * (1 - t) + p[b] * t, p[m]); V[m] = V[m] | k
        same = np.zeros((H, W), bool); same[1:] = V[1:] & V[:-1] & (np.abs(((p[1:] - p[:-1]) * np.where(np.abs(n[1:, :, 2:]) < .5, n[1:], n[:-1])).sum(-1)) < .045)
        for j in range(1, H): k = same[j]; d[j] = np.where(k, d[j - 1] + p[j - 1, :, 2] - p[j, :, 2], 0); s.top[j] = np.where(k, s.top[j - 1], p[j, :, 2])
        for j in range(H - 2, -1, -1):
            k = same[j + 1]; end = V[j] & ~k; low = end & (~e.on[j + 1] | (e.n[j + 1, :, 2] > .6)) & (p[j, :, 2] < .62); s.foot[j] = low
            s.run[j] = np.where(k, s.run[j + 1], d[j]); s.base[j] = np.where(k, s.base[j + 1] + p[j, :, 2] - p[j + 1, :, 2], np.where(low, 0, 9))
        d = np.where(V, nd.maximum_filter(np.where(V, d, 0), (1, 5)), 0); s.top = p[..., 2] + d; s.base = np.where(V, nd.minimum_filter(np.where(V, s.base, 9.), (1, 5)), s.base); s.d, s.V2 = d, V          # one tongue of water is wider than a joint
        t = np.stack([-n[..., 1], n[..., 0]], -1); t = t / np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-6); s.u = (p[..., :2] * t).sum(-1)          # place along the wall or the ridge

    def paint(s, g):
        """The picture at growth g (0 to 1), and which pixels are moss."""
        e = s.e; H, W = e.on.shape; c = e.rgb.copy(); G = (g if FORT else g * 1.35 - .35) * CARE; L = s.L; i = np.arange(W)[None] + 5 * (s.n2 - .5) + 2.5 * (s.n3 - .5); q = lambda a, b: np.stack([i / a, s.top * 6.3, np.full((H, W), b + s.seed * 3.1)], -1)
        # water that runs from the ledges: narrow tongues, longest where most comes down
        S = .42 * field(q(5.6, 1.), 1.) + .58 * field(q(15., 5.), 1.); damp = .22 * s.shade + .16 * (s.white) + .25 * (s.n1 - .5)
        reach = (.10 + .75 * np.clip(S - .30, 0, 1)) * (.45 + .9 * G) * (1.25 if FORT else 1); on = s.V2 & s.live & (s.run > .13)
        m = on * sm((S + damp - (1.0 - .42 * G)) / .20) * sm(1.25 * (1 - s.d / np.maximum(reach * (.55 + .9 * s.n3), .01)))
        S2 = .50 * field(q(4.3, 9.), 1.) + .50 * field(q(17., 13.), 1.); rain = on * (~s.wood | s.white) * sm((S2 + .10 * s.white - (1.0 - .32 * G)) / .08) * sm(1.3 * (1 - s.d / np.maximum(reach * 1.25 * (.6 + .8 * s.n3), .01)))
        # spray and rising damp at the foot
        f = np.clip(1 - s.base / (((.09 + .55 * G) if FORT else (.05 + .34 * G)) * (.45 + 1.1 * s.n2) + .001), 0, 1) * (s.base < 5) * s.body; f = sm(f * 1.5) * sm((G + .24 * s.shade + .75 * (.6 * s.n1 + .4 * s.n2) - .62) / .3) * (.62 + .38 * (s.n3 > .45) + .3 * s.joint)
        # grey weather on roofs
        rt = np.stack([s.u * 9, s.z * 1.7, np.full((H, W), 3. + s.seed)], -1)
        r = s.roof * sm((.40 * s.n1 + .40 * field(rt, 1.) + .20 * s.n3 + .10 * s.shade - ((.70 if AGEN == 1 else .74) - .30 * G)) / .10); K = 1.
        if AGEN > 2:          # smooth stone and plaster: thin runs of water down the slope, no patches
            ft = np.stack([s.u * 21, s.z * 1.1, np.full((H, W), 8. + s.seed)], -1); r = s.roof * sm((.16 * s.n1 + .22 * field(rt, 1.) + .52 * field(ft, 1.) + .10 * s.n3 + .10 * s.shade + .16 * s.joint - (.76 - .27 * G)) / .22); K = .72
        lev = lambda x, k=3: np.round(np.clip(x, 0, 1) * k) / k
        v = np.clip(L * 1.02, 0, .999)
        def mix(m, cols, k, dark=1., steps=3):
            nonlocal c; m = (lev(m, steps) * k)[..., None]; t = ramp(cols, np.clip(v * dark, 0, .999)); c = c * (1 - m) + (.72 * t + .28 * c * t / 150) * m
        mix(np.where(s.white, m, 0), GREY, .70, .62); mix(np.where(s.white, 0, m), ALGA, .74, .60); mix(np.where(s.white, f * .7, f), ALGA, .72, .78)
        mix(rain * (G > .3), SOOT, .88, .62)
        mix(r * (AGEN == 1), GREY, .52, .92); mix(np.where(s.white, r, 0), GREY, .66 * K, .62, 3 if K == 1 else 6); mix(np.where(s.white, 0, r) * (AGEN != 1), ALGA if K == 1 else SOOT * .5 + ALGA * .5, .60 * K, .66 if K == 1 else .8, 3 if K == 1 else 6)
        # moss: in the joints first, then cushions on whatever lies flat, on the roof along its courses
        j_ = s.body & s.joint & (s.clump + .34 * np.exp(-np.minimum(s.base, 5) / .35) + .14 * s.shade - .10 * s.white + .10 * np.exp(-s.d / .12) * s.V > .93 - .46 * G)
        if g > .4: j_ |= np.roll(j_, 1, 0) & s.body & (s.n3 > .62 - .2 * G)
        t = (s.UPW & s.body | s.floor & (s.base > 5)) & (.45 * s.n2 + .35 * s.n3 + .20 * s.n1 + .12 * s.joint - .25 * s.floor - (0 if FORT else .30) * (s.z < .8) > .86 - .33 * G)
        w = s.roof & (.42 * s.n1 + .30 * s.n2 + .28 * s.n3 + (.16 if AGEN < 3 else .30) * s.joint + .08 * s.shade > (.93 if AGEN == 1 else .97 if AGEN == 2 else 1.07) - .32 * G)
        green = j_ | t | w; h = .5 * s.n2 + .5 * s.n3; bump = np.clip((h - np.roll(h, 2, 0)) * 2.2, -.2, .25)          # cushions catch the light above and are dark below
        edge = green & ~np.roll(green, 1, 0); under = green & ~np.roll(green, -1, 0)
        t_ = np.clip(.16 + .62 * L + bump + .10 * edge - .16 * under + .10 * (h - .5), 0, .999); brown = (field(e.p, 2.6, s.seed + 5) + .25 * (s.n3 - .5) > 1.02 - .52 * G) | (green & (s.n2 > .80) & (G > .45)); c = np.where(green[..., None], np.where(brown[..., None], ramp(DRYM, t_), ramp(MOSS, t_)) * .86 + c * .14, c); return c, green


# ------------------------------------------------------------------ plants
class Plants:
    def __init__(s): s.V, s.F, s.C = [], [], []
    def poly(s, pts, col):
        n = len(s.V); s.V += [tuple(p) for p in pts]; s.C += [lin(col) if isinstance(col, str) else list(col)] * len(pts); s.F.append(tuple(range(n, n + len(pts))))
    def blade(s, p, d, L, w, col, droop=.5):
        """A leaf of grass or a frond's rib: three pieces, bending over."""
        d = np.asarray(d, float); side = np.cross(d, VIEW); side = side / max(1e-6, np.linalg.norm(side)) * w / 2; P = []; q = np.array(p, float); v = d / np.linalg.norm(d); st = L / 3; c = np.array(lin(col))
        for k in range(4): P.append(q.copy()); q = q + v * st; v = v + np.array([0, 0, -droop * .55]) + np.array([d[0], d[1], 0]) * .25; v = v / np.linalg.norm(v)
        for k in range(3): a, b = 1 - k / 3.4, 1 - (k + 1) / 3.4; s.poly((P[k] - side * a, P[k] + side * a, P[k + 1] + side * b, P[k + 1] - side * b), (c * (.62 + .22 * k)).tolist())
        return P
    def tuft(s, p, out, size, rg, dry=0.):
        for _ in range(rg.integers(6, 10)):
            a = rg.uniform(0, 6.28); d = np.array([math.cos(a) * .55 + out[0] * .45, math.sin(a) * .55 + out[1] * .45, rg.uniform(.9, 1.7)]); s.blade(np.array(p) + d * [.03, .03, 0], d, size * rg.uniform(.6, 1.15), .020, str(rg.choice(['#7f9a38', '#94a846', '#68852f', '#b0b65a'] if rg.uniform() > dry else ['#c0ab62', '#a8954e'])), rg.uniform(.2, .8))
    def fern(s, p, out, size, rg):
        for k in range(rg.integers(5, 8)):
            a = math.atan2(out[1], out[0]) + rg.uniform(-1.5, 1.5); d = np.array([math.cos(a), math.sin(a), rg.uniform(.7, 1.5)]); col = str(rg.choice(['#5d8c34', '#74a040', '#4b7a2e'])); P = s.blade(p, d, size * rg.uniform(.7, 1.1), .014, col, .9); side = np.cross(P[1] - P[0], [0, 0, 1.]); side = side / max(1e-6, np.linalg.norm(side))
            for i in range(1, 7):
                t = i / 7 * 2.99; b = int(t); q = P[b] + (P[b + 1] - P[b]) * (t - b); l = size * .26 * (1 - i / 9); c = (np.array(lin(col)) * (.8 + .08 * i)).tolist(); u = (P[b + 1] - P[b]) * .16
                for g in (-1, 1): s.poly((q - u, q + side * g * l + u, q + u), c)
    def leaf(s, p, n, size, col, rg, heart=False):
        n = np.asarray(n) + rg.normal(0, .38, 3) + [0, 0, .25]; n = n / np.linalg.norm(n); d = np.array([rg.uniform(-.6, .6), rg.uniform(-.6, .6), -1.]); d = d - n * (d @ n); d = d / np.linalg.norm(d); w = np.cross(n, d); o = np.asarray(p, float); k = size
        s.poly((o - d * k * .35, o + w * k * .48 - d * k * .2, o + w * k * .42 + d * k * .2, o + d * k * (.95 if heart else .62), o - w * k * .42 + d * k * .2, o - w * k * .48 - d * k * .2), (np.array(lin(str(col))) * rg.uniform(.75, 1.2)).tolist())
    def stem(s, pts, w, col):
        for a, b in zip(pts, pts[1:]): a, b = np.asarray(a), np.asarray(b); q = np.cross(b - a, VIEW); q = q / max(1e-6, np.linalg.norm(q)) * w / 2; s.poly((a - q, a + q, b + q, b - q), col)
    def done(s): return mesh(s.V, s.F, mat('#ffffff', .85, vcol=True), cols=s.C, smooth=False) if s.V else None


class Garden:
    """Which plants stand where on this building; each has the growth at which it is born."""
    def __init__(s, e, w, seed, creeper=None):
        s.e, s.w = e, w; rg = s.rg = np.random.default_rng(700 + seed); s.items = []
        # keep clear of doors, windows near the ground, things of the household
        shut = nd.binary_dilation(np.isin(e.cl, ['dark']) & (e.p[..., 2] < .75) & e.hit, np.ones((9, 15))) | nd.binary_dilation((e.cl == 'late') | e.team | e.cloth, np.ones((3, 5)))
        def pick(mask, n, gap):
            P = np.argwhere(mask & ~shut); out = []
            if not len(P): return out
            for j, i in P[rg.permutation(len(P))][:4000]:
                if len(out) >= n: break
                if all(abs(j - a) + abs(i - b) > gap for a, b in out): out.append((j, i))
            return out
        wide = e.on.any(0).sum(); foot = w.foot.copy() | (w.body & (w.z < .05) & (WHAT == 'wall')); rim = e.on & e.hit & ~np.roll(e.on, -1, 0) & (w.z < .09) & np.isin(e.cl, ['body', 'floor', 'skin', 'core'])          # the outer edge of the plot
        if GATE: foot &= np.abs(e.p[..., 1 if '_y' in WHAT else 0]) > .95
        if GATE: rim &= np.abs(e.p[..., 1 if '_y' in WHAT else 0]) > .95
        F = pick(foot, int(wide / (17 if FORT else 38)), 13) + ([] if WALL else pick(rim, int(wide / 34), 16))
        for k, (j, i) in enumerate(F): s.items.append(('fern' if k % 3 == 1 else 'tuft', e.p[j, i], e.n[j, i], rg.uniform(.05, .80), rg.uniform(.11, .20) * (1 if FORT else .9)))
        ledge = w.UPW & w.body & (w.z > .35) if WHAT != 'wall' else w.body & (w.z > .2) & (w.z < .4)
        for j, i in pick(ledge, int(np.sqrt(ledge.sum()) / (5 if FORT else 13)), 14): s.items.append(('tuft', e.p[j, i], e.n[j, i], rg.uniform(.3, .92), rg.uniform(.08, .14)))
        if WILD:          # weeds all over the heap
            for k, (j, i) in enumerate(pick(w.live & (w.z < 1.2) & (e.n[..., 2] > .1), int(np.sqrt(w.live.sum()) / 5), 12)): s.items.append((('tuft', 'fern', 'tuft', 'fern')[k % 4], e.p[j, i], e.n[j, i], rg.uniform(.05, .8), rg.uniform(.10, .19)))
        crack = w.V & w.body & w.joint & (w.z > .3) & ~w.wood
        for j, i in pick(crack, int(np.sqrt(crack.sum()) / (8 if FORT else 22)), 16): s.items.append(('fern', e.p[j, i], e.n[j, i], rg.uniform(.4, .95), rg.uniform(.08, .12)))
        if AGEN == 1 and not GATE and not WALL:
            for j, i in pick(w.roof, int(np.sqrt(w.roof.sum()) / 15), 18): s.items.append(('tuft', e.p[j, i], e.n[j, i], rg.uniform(.35, .95), rg.uniform(.08, .13)))
        # a creeper climbs from the foot, a peepal finds a crack high up
        n = creeper if creeper is not None else 3 if WILD and not WALL else 0 if WALL else 2 if GATE or WHAT.startswith('wonder') else 1
        for j, i in pick(foot & (w.run > (.45 if FORT else .22)), n, 60): s.items.append(('creeper', e.p[j, i], e.n[j, i], .30 if FORT else .45, s.climb(e.p[j, i], e.n[j, i])))
        high = crack & (w.d < .30) & (w.run > .4) & (w.z > (.5 if WALL else 1.))
        if AGEN > 1 and (not WALL or creeper == 0):
            wide_ = nd.binary_dilation(e.team | (e.cl == 'late') | (e.cl == 'dark'), np.ones((27, 27)))          # not in front of a banner or a window
            for j, i in pick(high & ~wide_, 1, 1): s.items.append(('peepal', e.p[j, i], e.n[j, i], .62, .17))

    def climb(s, p, n):
        """Stems that feel their way up the wall: lists of (place, slope, distance along the stem)."""
        rg, e = s.rg, s.e; out = []; tips = [(np.array(p), np.array(n), rg.uniform(-.25, .25), 0., 0)]; Hmax = 1.25 if FORT else 1.0
        while tips and len(out) < 26:
            q, m, a, far, gen = tips.pop(0); path = [(q, m, far)]
            while far < Hmax:
                a += rg.normal(0, .28); a = np.clip(a, -1.2, 1.2) * .96; t = np.cross([0, 0, 1.], m); t = t / max(1e-6, np.linalg.norm(t)); r = e.near(q + (np.array([0, 0, 1.]) * math.cos(a) + t * math.sin(a)) * .05)
                if r is None or np.linalg.norm(r[0] - q) > .13 or r[2] in ('late', 'dark', 'roof') + (('core',) if WALL else ()) or abs(r[1][2]) > .7: break
                q, m = r[0], r[1]; far += .05; path.append((q, m, far))
                if rg.uniform() < .30 and gen < 3: tips.append((q, m, a + rg.choice([-1, 1]) * rg.uniform(.5, 1.0), far + .08, gen + 1))
            if len(path) > 2: out.append(path)
        return out

    def grown(s, g):
        """The plants as they are at growth g."""
        P = Plants(); G = g if FORT else g * .85
        for k, (what, p, n, born, size) in enumerate(s.items):
            if G <= born: continue
            rg = np.random.default_rng(k * 97 + 5); a = min(1, (G - born) / max(.25, .9 - born * .5)); z = .45 + .55 * a ** .7; q = p + n * .012
            if what == 'tuft': P.tuft(q, n, size * z, rg, .25)
            elif what == 'fern': P.fern(q, n, size * z, rg)
            elif what == 'peepal':
                h = size * (.55 + 1.0 * a); tip = q + np.array([n[0] * .10, n[1] * .10, h]); bow = q + n * .09 + [0, 0, h * .35]; P.stem([q, bow, tip], .018, lin('#8a7458')); P.stem([bow, bow + RIGHT * h * .45 + [0, 0, h * .4]], .013, lin('#8a7458'))
                for i in range(int(6 + 14 * a)): t = rg.uniform(.25, 1); c = (bow + (tip - bow) * t if i % 3 else bow + (RIGHT * h * .45 + [0, 0, h * .4]) * t) + rg.normal(0, .032, 3); P.leaf(c, -VIEW, .062 + .02 * a, rg.choice(['#7fae3e', '#96bf4c', '#5f9235', '#b98a52' if t > .85 else '#a3c45a']), rg, True)
            else:
                far = .12 + 1.25 * a
                for path in size:
                    w = [x for x in path if x[2] <= far]
                    if len(w) < 2: continue
                    P.stem([x[0] + x[1] * .008 for x in w], .013, lin('#5a4a30'))
                    for b in w[1:]:
                        young = b[2] > far - .15
                        for _ in range(1 if young else 2 + (a > .6)): t = np.cross([0, 0, 1.], b[1]); c = b[0] + b[1] * rg.uniform(.012, .035) + t * rg.normal(0, .030) + [0, 0, rg.normal(0, .024)]; P.leaf(c, b[1], rg.uniform(.034, .052) * (.8 if young else 1), rg.choice(['#8fb045', '#a4bf55'] if young else ['#4c7a2c', '#5f8f34', '#3e6726', '#76a03e']), rg)
        return P.done()


def pictures(e, seed, creeper=None, steps=STEPS):
    """For every step the whole new picture and which pixels are new."""
    w = Damp(e, seed); G_ = Garden(e, w, seed, creeper); W, H, AX, AY = e.frame; out = []; ground = next(o for o in bpy.data.objects if o.is_shadow_catcher)
    rest = [o for o in bpy.data.objects if o.type == 'MESH' and o != ground]; ground.hide_render = True
    for o in rest: o.is_holdout = True          # the building hides and shades the plants but is not drawn itself
    for g in steps:
        c, moss = w.paint(g); o = None if os.environ.get('PAINT') else G_.grown(g); s = np.zeros((H, W), bool)
        if o:
            a = pa.deepen(pa.shot(W, H), W, H); solid = a[..., 3:] / 255; red = lambda x: x.reshape(H, SS, W, SS, -1).mean((1, 3)); cov = red(solid); rgb = red(a[..., :3] * solid) / np.maximum(cov, 1e-4); rgb, s = crisp(rgb, cov[..., 0] * 1.35); bpy.data.objects.remove(o)
            near = np.zeros_like(s)
            for dy, dx in ((1, 0), (1, 1), (0, 1), (2, 1)): near |= np.roll(s, (dy, dx), (0, 1))
            c = np.where((near & ~s & e.on)[..., None], c * .70, c); c[s] = np.clip(rgb[s] * .96, 0, 255)
        out.append((np.clip(c, 0, 255), s | (e.on & (np.abs(c - e.rgb).max(-1) > 9) & ~e.team)))
    return out


def sheet_of(frames, name, group, per, frame, wholes, suffix, of):
    """One indexed sheet: steps side by side, so that what stays the same from step to step costs next to nothing. of: size and foot of the picture it
    was made for; the game leaves the growth away when that picture has changed since."""
    W, H, AX, AY = frame; pal = palette_of(frames, 60 if len(frames) < 9 else 72); pos, ims = [], []; x = y = row = 0; view = []
    for k, (c, n) in enumerate(frames):
        im = np.zeros((H, W, 4), np.uint8); d = ((c[n][:, None] - pal[None]) ** 2 * np.array([.9, 1.3, .8])).sum(-1); im[n, :3] = pal[d.argmin(-1)]; im[n, 3] = 255; im[team_of(im[..., :3].astype(float)) & n] = 0
        im = Image.fromarray(im); b = im.getchannel('A').getbbox() or (AX, AY, AX + 1, AY + 1); v = Image.fromarray(wholes[k // per]); v.alpha_composite(im); view.append(v); im = im.crop(b)
        if k % (per if len(frames) < 9 else per * 2) == 0 and k: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); [a.paste(im, p[:2]) for im, p in zip(ims, pos)]; nm = name + suffix; save_png(a, os.path.join(OUT, nm + '.png'))
    json.dump({'group': group, 'entry': {'file': nm + '.png', 'pixel': DENS, 'per': per, 'of': of, 'frames': pos}}, open(os.path.join(OUT, nm + '.json'), 'w'))
    n = len(wholes); q = Image.new('RGBA', (W * (per + 1), H * n), (98, 128, 58, 255))
    for r in range(n):
        q.alpha_composite(colours(Image.fromarray(wholes[r])), (0, H * r)); [q.alpha_composite(colours(view[r * per + c]), (W * (c + 1), H * r)) for c in range(per)]
    q.convert('RGB').save(os.path.join(OUT, nm + '_view.png')); print('done', nm, a.size, os.path.getsize(os.path.join(OUT, nm + '.png')), 'bytes'); os.path.exists(TMP) and os.remove(TMP); os.path.exists(TMP[:-3] + 'exr') and os.remove(TMP[:-3] + 'exr')


def run_wild():
    """The last picture of the fall. Sheets with five pictures were made by hurt.py, those with six by kit.py; the heap is built again in the same way."""
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['falls'].get(WHAT); t = THINGS[WHAT]
    if not m: sys.exit('no ruin of ' + WHAT + ' in the game yet')
    n = t.get('size', 1); W_ = int(n * 64 + t.get('side', 90)); W_ += W_ % 2; up, down = t.get('up', 150), n * 16 + 40; H0 = int(up + down); H0 += H0 % 2; frame = fit(W_, H0, W_ // 2 - 14, int(up)); x, y, w, h, ax, ay = m['frames'][-1]
    pic = (Image.open(os.path.join(SPR, m['file'])).convert('RGBA').crop((x, y, x + w, y + h)), ax, ay)
    def heap(g, *_): ruin.Ruin(g).pose(1.); return g
    if len(m['frames']) == 5: draw(t['fn'], t.get('seed', 4), frame, 2, n / 2, t.get('flat'), heap)
    else: g = setup(*frame); pa.rnd.seed(t.get('seed', 4)); t['fn'](); heap(g)
    e = Look(None, frame, pic); fit_ = (e.hit & e.on).sum() / e.on.sum(); print('the heap covers %.2f of the picture' % fit_)
    if fit_ < .9: print('WARNING: the ruin in the game is not the one built here')
    sheet_of(pictures(e, sum(map(ord, WHAT)) % 90, steps=(.55, 1.)), WHAT, 'wilds', 2, frame, [e.old], '_wild', [w, h, ax, ay])


def run_grow():
    Q.spy(); u = usual(WHAT); fr, wh = [], []
    if not u: sys.exit('no picture of ' + WHAT + ' in the game yet')
    if WILD: return run_wild()
    if WHAT in SHEETS and len(u) == 16:
        f, up = SHEETS[WHAT]; frame = fit(84, up + 26, 42, up); jobs = [(m, m) for m in range(16)] + [(m, 16 + m + v * 16) for v in range(VARIANTS) for m in (3, 12)]
        if os.environ.get('MASKS'): jobs = [(int(x) % 16, int(x)) for x in os.environ['MASKS'].split(',')]
        for m, seed in jobs:
            g = setup(*frame); ts = model(lambda: f(m), g, 40 + m); e = Look(ts, frame, u[m]); fr += pictures(e, seed, creeper=1 if seed in (35, 28, 10, 5) else 0 if seed in (19, 44, 9) else None); wh.append(e.old)
        return sheet_of(fr, WHAT, 'grows', 4, frame, wh, '_grow', [*u[0][0].size, *u[0][1:]])
    t = THINGS[WHAT]; n = t.get('size', 1); W_ = int(n * 64 + t.get('side', 90)); W_ += W_ % 2; up, down = t.get('up', 150), n * 16 + 40; H0 = int(up + down); H0 += H0 % 2; frame = fit(W_, H0, W_ // 2 - 14, int(up))
    g = setup(*frame); ts = model(t['fn'], g, t.get('seed', 4)); e = Look(ts, frame, u[0]); sd = sum(map(ord, WHAT)) % 90; ways_ = 4 if WHAT == 'wall_a2' else 1          # one picture for every place in the wall: four ways to grow
    for k in range(ways_): fr += pictures(e, sd + k, creeper={1: 0, 2: 1}.get(k) if ways_ > 1 else None)
    sheet_of(fr, WHAT, 'grows', 4, frame, [e.old] * ways_, '_grow', [*u[0][0].size, *u[0][1:]])


if __name__ == '__main__': run_grow()
