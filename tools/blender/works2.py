"""Field works of the later battles: a bamboo fence on an earth bank (Assam, 1669), a stockade of palm trunks with its gate (Travancore, 1739)
and an open ditch set with bamboo stakes. See kit.py for how to run; the pieces are laid out as those of walls.py and wallends.py.

    python3 tools/blender/works2.py <outdir> wall_a8 | wall_a9                  16 pictures, one for every way the neighbours can stand (1 west, 2 east, 4 north, 8 south)
    python3 tools/blender/works2.py <outdir> wall_a8_hurt | wall_a9_hurt        the same battered and broken, two of each (manifest group "hurts", per 2)
    python3 tools/blender/works2.py <outdir> wall_a8_fall | wall_a9_fall        the collapse, culm by culm and trunk by trunk, six pictures, the last one stays
    python3 tools/blender/works2.py <outdir> wall_end_a8 | wall_end_a9          where it stops in open ground: west, east, north, south, each whole, battered, broken
    python3 tools/blender/works2.py <outdir> gate_x_a9 | gate_x_open_a9 | gate_y_a9 | gate_y_open_a9 | gate_x_a9_hurt | gate_y_a9_hurt | gate_x_a9_fall | gate_y_a9_fall
    python3 tools/blender/works2.py <outdir> ditch_x | ditch_y | ditch_x_hurt | ditch_y_hurt | ditch_x_fall | ditch_y_fall      two tiles square; the last picture of the fall is the ditch trodden flat
    python3 tools/blender/works2.py <outdir> wall_a10 | wall_a10_hurt | wall_a10_fall | wall_end_a10 | gate_x_a10 ... as for 9: the rampart of rammed earth and its gate
    python3 tools/blender/works2.py <outdir> wall_a10_b_hurt | wall_a10_c_hurt | wall_a10_b_fall | wall_a10_c_fall      two more ways the rampart is hurt and lies fallen (hurts and falls only)
    python3 tools/blender/works2.py <outdir> wall_a11 | wall_end_a11 | wall_a11_hurt | wall_a11_fall ... and the same with 12: the bound hedge of a fortress and the field hedge (SAMPLES=14 is enough for leaves)
    python3 tools/blender/works2.py <outdir> proof <folder for the proof pictures> [wall_a8 wall_a9 ditch]      a run of the packed pieces as the game lays them (needs every sheet in <outdir>)
    python3 tools/blender/kit.py <outdir> install                               into assets/sprites and the manifest

In the game a wall or gate takes these pictures when its style is 8 to 12 (e.style, as 5 is basalt and 7 the barrier of felled trees). MASKS=.. draws only some pictures."""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ARG = sys.argv[2] if len(sys.argv) > 2 else ''
FALLS, HURT = ARG.endswith('_fall'), ARG.endswith('_hurt')
if FALLS or HURT: sys.argv[2] = ARG[:-5]
if FALLS and not ARG.startswith('ditch'): os.environ['FALL'] = '1'
from kit import *
from core import OUT, WHAT, SPR, TMP
import core as pa, ruin
from mathutils import noise as N3
import walls as W, bld_hall as H
PI2 = 2 * math.pi
ways = W.ways
OUTWARD = {1: (1, 0), 2: (-1, 0), 4: (0, -1), 8: (0, 1)}      # the free end of a wall lies opposite its one neighbour

GREEN = ['#b4b25c', '#c6bd6e', '#a3aa50', '#d3c783', '#97a348', '#c0ae60', '#ac9f52']      # culms cut not long ago: green going to straw
NODE = '#56642a'
CANE = lambda: mat('#6e4a26', .85)
SPLIT = lambda: mat('#8e9440', .7, noise=.2, scale=12)
PALM = ['#7f7061', '#6f6254', '#8b7b68', '#655a4e', '#93806a', '#776750']                  # weathered palm trunks
HEART = lambda: mat('#a38c69', .95, noise=.5, scale=40)
SCAR = lambda: mat('#473d33', 1)
COIR = ['#8c6c36', '#7a5c2c', '#98783f']
GRASS = ('#6d7c34', '#83903f', '#596a2c', '#8f9a45')


def tuft(x, y, z, own, k=7, h=.12):
    for _ in range(k): a = own.uniform(0, PI2); l = own.uniform(.5, 1) * h; p = Vector((x + own.uniform(-.04, .04), y + own.uniform(-.04, .04), z)); rod(p, p + Vector((math.cos(a) * l * .5, math.sin(a) * l * .5, l)), .0095, mat(own.choice(GRASS), .9), r2=.001, seg=4)


def bank(mask, top, half, slope, earth, green, turf=(.3, .6), cx=0, cy=0, n=30):
    """Earth along the middle of the tile, as walls.bank: what touches the next tile depends only on the place along the edge. turf: up to which part of the slope grass grows, and how thick."""
    Wy = ways(mask); V, C = [], []; e1, e2 = lin(earth[0]), lin(earth[1]); gr = [lin(c) for c in green]; own = random.Random(500 + mask)
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -.5 + i / n, -.5 + j / n; d = math.hypot(x, y)
            for a, b in Wy: t = max(0, x * a + y * b); d = min(d, math.hypot(x - a * t, y - b * t))
            w = .5 * math.sin(PI2 * x) * math.sin(PI2 * y + 1) + .3 * math.sin(PI2 * 2 * x + 2) + .3 * math.sin(PI2 * 2 * y + .7) + .25 * math.sin(PI2 * 5 * x) * math.sin(PI2 * 4 * y)
            q = min(1, max(0, (half + .02 * w - d) / slope)); h = top * q * q * (3 - 2 * q) + .014 * w * (q > 0); V.append((cx + x, cy + y, h if q > .02 else -.03))
            k = own.random(); c = [a + (b - a) * k for a, b in zip(e1, e2)]
            if q < turf[0] and own.random() < turf[1]: c = [v * own.uniform(.8, 1.1) for v in own.choice(gr)]
            C.append(c)
    F = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; F = [f for f in F if max(V[k][2] for k in f) > 0]
    for E in ([j for j in range(n + 1)], [n * (n + 1) + j for j in range(n + 1)], [i * (n + 1) for i in range(n + 1)], [i * (n + 1) + n for i in range(n + 1)]):      # the cut ends
        for p, q in zip(E, E[1:]):
            if max(V[p][2], V[q][2]) > .02: k = len(V); V += [(V[p][0], V[p][1], -.03), (V[q][0], V[q][1], -.03)]; C += [[v * .8 for v in e1]] * 2; F.append((p, q, k + 1, k))
    mesh(V, F, mat('#ffffff', 1, vcol=True, noise=.28, scale=9, bump=.5), cols=C)
    far = lambda x, y: min([math.hypot(x, y)] + [math.hypot(x - a * max(0, x * a + y * b), y - b * max(0, x * a + y * b)) for a, b in Wy])
    return far


# ------------------------------------------------------------------ style 8: a plaited fence of bamboo canes on a bank
def culm(a, b, r, col, own, tip=True, split=False):
    """A whole bamboo with its nodes, cut aslant to a point."""
    a, b = Vector(a), Vector(b); rod(a, b, r, mat(col, .55, noise=.14, scale=9, grain=(4, 4, .6)), seg=8); L = (b - a).length; d = (b - a) / max(L, 1e-4); z = own.uniform(.04, .13)
    while z < L - .03: p = a + d * z; rod(p - d * .007, p + d * .007, r * 1.17, mat(NODE, .9), seg=8); z += own.uniform(.13, .18)
    if tip: s = d.cross(Vector((.6, .8, .1))).normalized() * r * .85; rod(b, b + d * r * 3.4 + s, r, mat('#e2d79c', .9), r2=r * .10, seg=8)
    elif split:      # broken off: pale splinters
        for k in range(3): g = Vector((own.uniform(-1, 1), own.uniform(-1, 1), 0)) * r * .6; rod(b + g, b + g + d * own.uniform(.03, .08), r * .34, mat('#d9cf98', .9), r2=.002, seg=4)


BANK8 = dict(top=.44, half=.455, slope=.25, earth=('#75573c', '#8c6c4c'), green=('#62702f', '#55652a', '#74803a', '#5b6e2c'), turf=(.62, .62))
Z8, H8, N8, S8 = .40, .92, 13, .5      # where the canes leave the bank, how high the fence is above it, canes of each slant on one tile, how far a cane leans over its height
CANES8 = ('#8f9448', '#a09a52', '#7f8a40', '#aaa560', '#98a04c'); LEAF8 = ('#55702a', '#617c30', '#4a6324')


def lattice(cx, cy, axis, u0, u1, keep=None, own=None, lying=0):
    """A fence of thin canes plaited aslant, N8 leaning each way on every tile, so close that it is a mesh of small diamonds. It runs along x or y from u0 to u1 (measured from the
    middle of the tile); a cane that leaves the tile goes on in the next piece, for where the canes stand depends on nothing but the place along the run.
    keep(u, z): False where the fence is gone. Some canes keep a few leaves at the top."""
    M = [mat(c, .6) for c in CANES8]; ML = [mat(c, .8) for c in LEAF8]; at = (lambda u, z, o=0: Vector((cx + u, cy + o, Z8 + z))) if axis == 'x' else (lambda u, z, o=0: Vector((cx - o, cy + u, Z8 + z))); m = 12
    for f in (1, -1):
        for k in range(-N8, 2 * N8):
            kk = k % N8; rk = random.Random(8100 + kk * 2 + (f > 0)); Hk = H8 + rk.uniform(-.07, .05); ub = -.5 + (k + (.5 if f < 0 else 0)) / N8; r = rk.uniform(.0105, .013); leafy = rk.random() < .42; o = -.013 * f
            P = [(ub + f * S8 * q, q * Hk) for q in (i / m for i in range(m + 1))]; run = []
            def out():
                if len(run) > 1: rod(at(*run[0], o), at(*run[-1], o), r, M[(kk + (f > 0) * 2) % 5], seg=5)
                run.clear()
            for (ua, za), (ub_, zb) in zip(P, P[1:]):
                um, zm = (ua + ub_) / 2, (za + zb) / 2
                if u0 - 1e-6 <= um <= u1 + 1e-6 and (keep is None or keep(um, zm)):
                    if not run: run.append((ua, za - (.06 if za == 0 else 0)))
                    run.append((ub_, zb))
                else: out()
            top = bool(run) and run[-1] == P[-1]; out()
            if top and leafy:      # leaves left on the top
                t = at(*P[-1], o); d = Vector((f * S8, 0, Hk)) if axis == 'x' else Vector((0, f * S8, Hk)); d.normalize()
                for j in range(4): e = (d + Vector((rk.uniform(-.8, .8), rk.uniform(-.8, .8), rk.uniform(-.2, .5)))).normalized(); rod(t - d * .01 + e * .01, t + e * rk.uniform(.10, .16), .021, ML[(kk + j) % 3], r2=.002, seg=4)
    for i in range(lying):      # what was torn out lies along the foot, side by side
        sd = 1 if i % 2 else -1; u = own.uniform(u0 + .05, max(u0 + .06, u1 - .30)); L = own.uniform(.22, .34); off = sd * (.20 + .07 * (i // 2)); z = BANK8['top'] * max(0, (.455 - abs(off)) / .25) * .9 - Z8 + .02
        rod(at(u, z, off), at(u + L, z, off), .013, M[i % 5], seg=5)


def wall8(mask, s=0, cx=0, cy=0, bank_=True):
    """Thin canes plaited aslant into a close mesh on the top of a bank. s: 1 a hole torn in it, 2 a gap down to the bank (never at the edge of the tile, so the next piece joins)."""
    own = random.Random(800 + mask); bad = random.Random(830 + mask); far = bank(mask, cx=cx, cy=cy, **BANK8) if bank_ else None; A = ways(mask) or [(1, 0), (-1, 0)]; reach = .5 if mask else .27
    hit = bad.randrange(len(A))
    for n_, (a, b) in enumerate(A):
        sg = a + b; u0, u1 = (0, reach) if sg > 0 else (-reach, 0); keep = None
        if s and (n_ == hit or len(A) < 3):
            t0 = bad.uniform(.17, .27) * (reach / .5); zc = bad.uniform(.40, .58); w = bad.uniform(.085, .11); ph = bad.uniform(0, 6)
            if s == 1 or n_ != hit: keep = lambda u, z, t0=t0, zc=zc, w=w, sg=sg: ((abs(u) - t0) / w) ** 2 + ((z - zc) / .24) ** 2 > 1
            else: keep = lambda u, z, t0=t0, w=w, ph=ph: not (abs(abs(u) - t0) < w * (.8 + .45 * min(1, z / .5)) and z > .12 + .06 * math.sin(u * 60 + ph))
        lattice(cx, cy, 'x' if a else 'y', u0, u1, keep, bad, lying=(s * 2 if keep and n_ == hit else 0))
    if bank_:
        for _ in range(40):
            x, y = own.uniform(-.5, .5), own.uniform(-.5, .5); d = far(x, y)
            if .30 < d < .47: tuft(cx + x, cy + y, BANK8['top'] * max(0, (.455 - d) / .25) * .6, own, 5, own.uniform(.08, .15))


def end8(mask, state):
    """The fence runs out: it gets lower towards its free end, raggedly, and some canes lie on the bank."""
    own = random.Random(860 + mask + 40 * state); d = Vector((*OUTWARD[mask], 0)); p = Vector((-d.y, d.x, 0)); far = bank(mask, **{**BANK8, 'top': .42}); at = lambda u, v, z: Vector((d.x * u + p.x * v, d.y * u + p.y * v, z)); a, b = ways(mask)[0]
    stop = (.14, .0, -.16)[state]; sg = -(a + b); ph = own.uniform(0, 6)      # the free end is on the side away from the neighbour
    def keep(u, z): w = u * sg; q = min(1, max(0, (w + .34) / (stop + .34))); return w < stop and z < H8 * (1.08 - q ** 1.5) + .06 * math.sin(u * 50 + ph)
    lattice(0, 0, 'x' if a else 'y', -.5, .5, keep, own)
    for k in range((2, 3, 5)[state]):      # canes that have come down, all along the run
        u, v = stop + .04 + .07 * k, (1 if k % 2 else -1) * (.16 + .06 * (k // 2)); q = at(u, v, .10 if abs(v) > .26 else .17); rod(q, q + d * own.uniform(.20, .30), .013, mat(CANES8[k % 5], .6), seg=5)
    for k in range(9): u, v = own.uniform(.30, .62), own.uniform(-.45, .45); tuft(*at(u, v, 0).xy, .0, own, 7, own.uniform(.10, .17))


def fall8(t):
    """The fence comes down, t from 0 to 1: it burns from the top, unevenly, until short stubs stand in the bank; what falls lies along the foot."""
    own = random.Random(877); bank(3, **BANK8); ph = [own.uniform(0, 6) for _ in range(3)]
    def keep(u, z): g = .5 + .25 * math.sin(u * 9 + ph[0]) + .25 * math.sin(u * 23 + ph[1]); p = min(1, max(0, (t * 1.25 - .25 * g) / .8)); return z < H8 * 1.1 * (1 - p) ** 1.4 + .05 + .03 * math.sin(u * 70 + ph[2])
    lattice(0, 0, 'x', -.5, .5, keep, own, lying=int(t * 7))


# ------------------------------------------------------------------ style 9: stockade of palm trunks
BANK9 = dict(top=.15, half=.30, slope=.22, earth=('#74503a', '#855a42'), green=('#6f7f36', '#5c6d2c', '#87903f'), turf=(.34, .55))
H9, N9, R9 = 1.50, 5, .058      # the trunk on the edge of a tile, trunks on half a tile, how thick they are
BARK9 = ['#4a3a2c', '#54402f', '#42342a', '#5a4634', '#4e3c2a', '#463628']; RAIL9 = 1.02


def palm(x, y, h, r, own, col=None, lean=(0, 0), snapped=False, z0=-.04, flare=True, point=True):
    """A slender palm trunk set in the ground, dark with weather, a little bowed, hewn to a point above. Returns its top."""
    b = Vector((x + lean[0] * z0, y + lean[1] * z0, z0)); t = Vector((x + lean[0] * h + own.uniform(-.012, .012), y + lean[1] * h + own.uniform(-.012, .012), h)); rt = r * (1.08 - .16 * min(1.3, h / 1.5))
    m = mat(col or own.choice(BARK9), .95, noise=.5, scale=16, bump=.5, grain=(2, 2, 9)); rod(b, t, r * 1.08, m, r2=rt, seg=8)
    if flare: rod(b, b.lerp(t, .16 / max(.2, h)), r * 1.22, m, r2=r * 1.04, seg=8)
    if snapped:
        for k in range(5): a = PI2 * k / 5 + own.uniform(-.3, .3); g = Vector((math.cos(a), math.sin(a), 0)) * rt * .55; rod(t + g - Vector((0, 0, .02)), t + g * 1.1 + Vector((0, 0, own.uniform(.05, .14))), rt * .45, HEART(), r2=.004, seg=5)
    elif point: e = Vector((lean[0] + own.uniform(-.08, .08), lean[1] + own.uniform(-.08, .08), 1)).normalized(); rod(t - e * .01, t + e * rt * own.uniform(3.0, 4.2), rt * 1.0, mat('#6e5a40', .95, noise=.4, scale=30), r2=rt * .10, seg=5)      # hewn with the axe: five flat cuts
    else: rod(t - Vector((0, 0, .01)), t + Vector((0, 0, .015)), rt, mat('#6e5a40', .95), r2=rt * .9, seg=8)
    return t


def coil(x, y, z, r, own, n=3):
    for k in range(n): tube([(x + r * math.cos(a), y + r * math.sin(a), z + (k - (n - 1) / 2) * .027 + .008 * math.sin(a * 2)) for a in (PI2 * i / 10 for i in range(10))], .015, mat(COIR[k % 3], .95), closed=True, seg=5)


def log9(p, q, r, own, col=None):
    """A trunk lying on the ground."""
    p, q = Vector(p), Vector(q); tube([p.lerp(q, i / 4) for i in range(5)], r, mat(col or own.choice(BARK9), .95, noise=.42, scale=13, bump=.6, grain=(2, 2, 9)), seg=8)
    for e, f in ((p, -1), (q, 1)): d = (q - p).normalized() * f; rod(e - d * .01, e + d * .012, r * .96, HEART(), seg=8)


def rail9(p, q, o, zs=(.44, RAIL9), cut=None, ties=None):
    """The rails the trunks are lashed to, on the side one sees: two poles along the run, and at every trunk a slanting turn of coir. p, q: ends on the plan; cut: (from, to) along it where the upper rail is gone."""
    p, q, o = Vector((*p, 0)), Vector((*q, 0)), Vector((*o, 0)); L = (q - p).length; e = (q - p) / L; pole = mat('#3a2e24', .95, noise=.3, scale=20)
    for z in zs:
        P = lambda t, dz=0: p + e * t + o + Vector((0, 0, z + dz)); up = z > .7
        if cut and up:
            if cut[0] > .18: rod(P(0), P(cut[0]), .026, pole, seg=6)
            if cut[1] < L - .18: rod(P(cut[1]), P(L), .026, pole, seg=6)
        else: rod(P(0), P(L), .026, pole, seg=6)
        for t in (ties if ties is not None else [(k + .5) * L / max(1, round(L * 10)) for k in range(max(1, round(L * 10)))]):
            if cut and up and (cut[0] - .04 < t < cut[1] + .04 or (cut[0] <= .18 and t < cut[0]) or (cut[1] >= L - .18 and t > cut[1])): continue
            c = P(t) + o * .25; rod(c - e * .034 - Vector((0, 0, .050)), c + e * .034 + Vector((0, 0, .050)), .013, mat(COIR[int(t * 40) % 3], .95), seg=5)


def wall9(mask, s=0, cx=0, cy=0, bank_=True, skip=()):
    """Slender palm trunks of uneven height, hewn to points, close together in a low foot of red earth and lashed to two rails. s: 1 battered, 2 broken (the trunk on the edge always stands)."""
    own = random.Random(900 + mask); bad = random.Random(930 + mask); far = bank(mask, cx=cx, cy=cy, **BANK9) if bank_ else None; A = ways(mask); lone = not A; reach = .5 if A else .2; A = A or [(1, 0), (-1, 0)]; n = N9 if not lone else 2
    palm(cx, cy, H9 + .10, R9 * 1.08, own, col=BARK9[0])
    hitarm = bad.randrange(len(A))
    for n_, (a, b) in enumerate(A):
        if n_ in skip: continue
        g0 = bad.choice((1, 2)) if n > 2 else 1; deep = s == 2 and n_ == hitarm; gap = range(g0, g0 + (3 if deep else 2)) if (s and (n_ == hitarm or (s == 2 and len(A) < 3)) and n > 2) else (); lean = bad.choice(range(1, n)) if s else 0
        for k in range(1, n + 1):
            t = k * reach / n; edge = k == n and not lone; h = H9 if edge else H9 + own.uniform(-.24, .16); r = R9 if edge else own.uniform(.050, .064); j = (0, 0) if edge else (own.uniform(-.012, .012) * abs(b), own.uniform(-.012, .012) * abs(a)); x, y = cx + a * t + j[0], cy + b * t + j[1]; c = BARK9[2] if edge else None
            if k in gap and not edge: palm(x, y, bad.uniform(.14, .34) if deep else h * bad.uniform(.45, .62), r, own, c, snapped=True, lean=(bad.uniform(-.04, .04), bad.uniform(-.04, .04))); continue
            l = (.05 * (a + b), -.05) if (s and k == lean and not edge) else (0, 0); palm(x, y, h, r, own, c, lean=l)
        o = (0, -(R9 + .028)) if a else (R9 + .028, 0)
        rail9((cx, cy), (cx + a * reach, cy + b * reach), o, cut=(((g0 - .5) * reach / n, (g0 + 2.5) * reach / n) if deep else None), ties=[k * reach / n for k in range(1, n + 1)])
        if deep:      # two of them lie before the wall, along it
            for i in range(2): g = -1 if a else 1; u = (.30 + .11 * i) * g; q = Vector((cx + a * .25 + (0 if a else u), cy + b * .25 + (u if a else 0), .065)); e = Vector((a, b, 0)) * bad.uniform(.17, .21); log9(q - e, q + e, .052, bad)
    if bank_:
        for _ in range(30):
            x, y = own.uniform(-.5, .5), own.uniform(-.5, .5); d = far(x, y)
            if .22 < d < .36: tuft(cx + x, cy + y, .0, own, 5, own.uniform(.07, .14)) if own.random() < .6 else box(.07, .05, .04, (cx + x, cy + y, .035), mat(own.choice(('#9c5f44', '#8a5038', '#b0714e')), 1, noise=.3, scale=12), None, (own.uniform(-15, 15), own.uniform(-15, 15), own.uniform(0, 180)))


def end9(mask, state):
    """The stockade runs out: lower trunks, stumps, trunks lying in the grass along the line."""
    own = random.Random(960 + mask + 40 * state); d = Vector((*OUTWARD[mask], 0)); p = Vector((-d.y, d.x, 0)); bank(mask, **BANK9); at = lambda u, v, z=0: Vector((d.x * u + p.x * v, d.y * u + p.y * v, z)); a, b = ways(mask)[0]
    stop = (.22, .02, -.18)[state]; last = -.5
    for k in range(9):
        u = -.5 + k * .1
        if u > stop + 1e-6: break
        f = 1 if k == 0 else max(.16, 1 - .9 * ((u + .5) / (stop + .5)) ** 1.6) * own.uniform(.9, 1.08); sn = f < .62; q = at(u, own.uniform(-.012, .012) * (k > 0)); palm(q.x, q.y, H9 * f, R9 if k == 0 else own.uniform(.050, .064), own, BARK9[2] if k == 0 else None, snapped=sn, lean=(d.x * .02 * k, d.y * .02 * k))
        if H9 * f > RAIL9 + .12: last = u
    o = Vector((0, -(R9 + .028), 0)) if a else Vector((R9 + .028, 0, 0)); L = last + .5 + .05
    if L > .22: rail9(at(-.5, 0).xy, at(-.5 + L, 0).xy, o.xy, ties=[k * .1 for k in range(int(L / .1) + 1) if k * .1 < L - .02])
    else: rail9(at(-.5, 0).xy, at(-.18, 0).xy, o.xy, zs=(.44,), ties=[0, .1, .2, .3])
    for k in range((1, 2, 3)[state]): u, v = stop + .16 + .04 * k, (-.26, .26, -.38)[k]; q = at(u, v, .065); e = d * own.uniform(.17, .22); log9(q - e, q + e, .052, own)
    for k in range(8): u, v = own.uniform(.25, .6), own.uniform(-.42, .42); tuft(*at(u, v, 0).xy, 0, own, 7, own.uniform(.09, .16))


def fall9(t):
    """The stockade comes down, t from 0 to 1: each trunk snaps above the ground and comes to lie along the row beside the stumps, on one side or the other, a few slightly aslant; none lies through the row and none across another."""
    own = random.Random(977); bank(3, **BANK9)
    for i in range(11):
        x = -.5 + i / 10; h = H9 + own.uniform(-.24, .16); r = own.uniform(.050, .064); side = (-1, 1, -1, -1, 1, -1, 1, 1, -1, 1, -1)[i]; part = (1, 0, .8, 0, .9, 0, .7, 0, 0, 0, 0)[i]; p = min(1, max(0, (t - .30 * i / 10 - own.uniform(0, .04)) / .55)) ** 1.6; th = p * (math.pi / 2); stump = own.uniform(.12, .28); c = own.choice(BARK9)
        if p < .02: palm(x, 0, h, r, own, c); continue
        palm(x, 0, stump, r, own, c, snapped=True)
        lane = (.15, .27)[(i // 2) % 2]; along = 1; yaw = (0, .10, -.08, 0, .06)[i % 5] * side * p      # all fall the same way along the row, so that they are side by side in the air too; each has a lane on its side
        zl = BANK9['top'] * max(0, 1 - lane / .30) + r * .9; base = Vector((x + along * .04 * p, side * lane * min(1, p * 1.6), stump * (1 - p) + zl * p)); d = Vector((along * math.sin(th) * math.cos(yaw), math.sin(th) * math.sin(yaw), math.cos(th))); L = (h - stump) * .55 * (1 - (1 - part) * min(1, p * 1.3))      # some burn short, most burn away
        if L > .12: log9(base, base + d * L, r * .95, own, c)
    if t < .3: rail9((-.5, 0), (.5, 0), (0, -(R9 + .028)), ties=[k * .1 for k in range(11)])


# ------------------------------------------------------------------ the gate of the stockade, facing -Y
PLANK = ['#6e5846', '#5f4b3c', '#7a6450', '#665040', '#80694f']


def palm_door(s):
    """A leaf of palm planks on three ledgers, tied with coir."""
    def make(J, w, h, sd):
        n = 6; bad = random.Random(77 + (sd > 0))
        for k in range(n):
            hh = h - .035 * (k % 2) - .02 * (k % 3); m = mat(PLANK[(k * 2 + (sd > 0)) % 5], .85, noise=.4, scale=14, bump=.4, grain=(6, 6, .6))
            if s and k == (2 if sd > 0 else 4): hh = h * bad.uniform(.34, .5)
            if s == 2 and k in ((3, 5) if sd > 0 else (1, 3)):
                if k == 3: continue
                hh = h * bad.uniform(.5, .7)
            box(w / n * .93, .06, hh, ((k + .5) * w / n, 0, hh / 2), m, J)
        for f in (-1, 1):
            for z in (.20, h * .52, h - .22): box(w * .98, .03, .075, (w / 2, f * .045, z), mat('#54463a', .9, noise=.3, scale=12), J); [box(.022, .012, .10, ((k + .5) * w / n, f * .064, z), mat(COIR[0], .95), J, (0, 24, 0)) for k in range(n) if (k + f) % 2]
    return make


def cadjan(x0, x1, yh, ze, zr, own, miss=0.):
    """A ridged cover of plaited palm leaves over the lintel, to keep the rain off the door. miss: how much of it is gone."""
    ang = math.degrees(math.atan2(zr - ze, yh)); dry = [mat(c, .95, noise=.3, scale=18, grain=(1, 6, 1)) for c in ('#625c46', '#57513b', '#6d664e', '#4d4834', '#5c563e')]; bam = mat('#9b8644', .7)
    if miss < .5: mesh([(x, sg * (yh - .08), ze + .02) for x in (x0 + .05, x1 - .05) for sg in (-1, 1)] + [(x, 0, zr - .05) for x in (x0 + .05, x1 - .05)], [(0, 2, 5, 4), (3, 1, 4, 5), (0, 4, 1), (2, 3, 5)], mat('#4a3f2c', 1), smooth=False)
    n = round((x1 - x0) / .30)
    for k in range(n + 1): x = x0 + .04 + k * (x1 - x0 - .08) / n; [rod((x, sg * (yh + .02), ze - .01), (x, 0, zr - .02), .022, bam, seg=6) for sg in (-1, 1)]      # rafters of bamboo
    for sg in (-1, 1):
        for u in (.08, .52): rod((x0, sg * yh * (1 - u), ze + (zr - ze) * u + .012), (x1, sg * yh * (1 - u), ze + (zr - ze) * u + .012), .016, bam, seg=5)
    rows = 4; m = round((x1 - x0) / .085)
    for sg in (-1, 1):
        for i in range(rows):
            u = (i + .42) / rows * .98; hole = own.uniform(x0, x1)
            for k in range(m):
                x = x0 + (k + .5) * (x1 - x0) / m + own.uniform(-.012, .012); gone = own.random() < miss * (.5 if sg < 0 else 1.2) or (miss and abs(x - hole) < .16 * miss * 2)
                if gone: continue
                L = .27 + own.uniform(-.03, .03); box(.078, L, .016, (x, sg * (yh * (1 - u) + .035), ze + (zr - ze) * u + .030 + .005 * i - .012 * (i == 0)), dry[(k * 3 + i + (k * k) % 4) % 5], None, (-sg * (ang + own.uniform(-3, 3)), 0, own.uniform(-5, 5)))
    rod((x0 - .04, 0, zr + .045), (x1 + .04, 0, zr + .045), .038, mat('#5e5638', .9, noise=.3, scale=14), seg=8)


def gate9(open_, s=0):
    """Two pairs of tall trunks, a lintel of two trunks laid in their forked heads, a small ridge of palm leaf over it, and two leaves of palm planks. s: 1 battered, 2 broken."""
    own = random.Random(990); bad = random.Random(991 + s); T = 2.22
    for sd in (-1, 1):
        wall9(3, s, sd * 1.5)
        for k, y in enumerate((-.27, .27)):
            col = BARK9[(k + (sd > 0)) % 6]; t = palm(sd * 1.0, y, T, .092, own, col, point=False); coil(sd * 1.0, y, T - .14, .100, own, 3)
        rod((sd * 1.0, -.27, 1.62), (sd * 1.0, .27, 1.62), .04, mat(BARK9[1], .95, noise=.4, scale=13), seg=8)      # a tie between the two trunks of a pair
        if not (s == 2 and sd > 0): H.cloth(sd * 1.0, -.43, 1.80 if not (s and sd < 0) else 1.66, .26, .62 if not (s and sd < 0) else .40, tail=.12)
    drop = .12 if s == 2 else 0      # broken: the outer trunk of the lintel has come down at one end
    for k, y in enumerate((-.27, .27)):
        p, q = Vector((-1.30, y, T + .10)), Vector((1.30, y, T + .10))
        if k == 0 and drop: p, q = Vector((-1.28, y - .06, T + .10)), Vector((1.16, y - .20, T + .10 - drop * 2.2))
        log9(p, q, .085, own, BARK9[3 + k])
    for sd in (-1, 1):
        for y in (-.27, .27):
            if drop and y < 0 and sd > 0: continue
            tube([(sd * 1.0 + .105 * math.cos(a), y, T + .03 + .105 * math.sin(a) * 1.3) for a in (PI2 * i / 12 for i in range(12))], .015, mat(COIR[0], .95), closed=True, seg=5); tube([(sd * 1.0 + .04 + .105 * math.cos(a), y + .02, T + .03 + .105 * math.sin(a) * 1.3) for a in (PI2 * i / 12 for i in range(12))], .015, mat(COIR[2], .95), closed=True, seg=5)
    cadjan(-1.26, 1.26, .43, T + .20, T + .50, bad, (0, .22, .62)[s])
    if s == 2: log9((1.10, -.70, .065), (1.56, -.70, .065), .055, bad)
    for sd in (-1, 1): W.leaf(.84, 1.52, palm_door(s), open_, sd, -.10, .855)


ruin.KEEP.update({'wall_a8': [(-.62, .62, -.62, .62, .56)], 'wall_a9': [(-.62, .62, -.62, .62, .30)], 'gate_x_a9': [(-2.1, -.86, -.6, .6, .30), (.86, 2.1, -.6, .6, .30)]})
ruin.KEEP['gate_y_a9'] = [(-y1, -y0, -x1, -x0, z) for x0, x1, y0, y1, z in ruin.KEEP['gate_x_a9']]


# ------------------------------------------------------------------ style 10: a rampart of rammed earth
E1, E2, TROD, WETE, RAW = '#6a4e34', '#7a5c3e', '#8a7654', '#463222', '#5c4028'
TURF10 = ('#4f5e28', '#5b6a2e', '#465524', '#66703a')
TIMB = ['#5e4632', '#6b503a', '#54402e', '#735840']
H10, T10, B10 = 1.20, .24, .66      # height of the walk, half its width, half the width of the foot
sm = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, q)))


def per(x, y, k=1., o=0.):
    """Noise that comes round after one tile both ways, so that neighbours agree along their common edge."""
    a, b = PI2 * x, PI2 * y; return .6 * N3.noise(Vector((math.cos(a) * k + o, math.sin(a) * k, math.cos(b) * k))) + .6 * N3.noise(Vector((math.cos(b) * k + 7 + o, math.sin(b) * k, math.sin(a) * k)))


def earth10(mask, s=0, cx=0, cy=0, end=None, fall=0., v=0):
    """Earth rammed in layers between boards: steep sides that spread at the foot, turf and the gullies of the rain on them, a trodden walk on top between two worn lips.
    s: 1 a slump in the crest, 2 a breach with its earth run out at the foot. end: 0, 1, 2 the wall runs out towards its free side. fall: 0 to 1, it sinks to a low mound.
    v: 0, 1, 2 one of three ways it is hurt or lies fallen, so that neighbours need not look alike; at the edge of the tile all three are the same."""
    A = ways(mask); bad = random.Random(1030 + mask); own = random.Random(1040 + mask); n, X = 70, .70; Hh = H10 * (1 - .80 * fall); B = B10 + .07 * fall; T = T10 * (1 - .5 * fall)
    notch = [bad.uniform(.0, .10) if len(A) < 3 else bad.uniform(.16, .22) for _ in A]; hit = bad.randrange(len(A)) if A else 0; px, py = (A[hit][0] * notch[hit] * .6, A[hit][1] * notch[hit] * .6) if A else (.06, -.06)
    if v and A: w_ = A[(hit + v) % len(A)]; px, py = w_[0] * (.19, .23)[v - 1], w_[1] * (.19, .23)[v - 1]
    if not A: Hh *= .42; T = .05; B = .46      # a piece alone: a low long mound
    inner = lambda x, y: sm((.49 - max([x * a + y * b for a, b in A] + [0])) / .16)
    D = Vector(OUTWARD[mask]) if end is not None else None; u0 = (-.12, -.26, -.40)[end] if end is not None else 0
    def h(x, y):
        d, t, ax = math.hypot(x, y) if A else math.hypot(max(0, abs(x) - .22), y), 0., None
        for i, (a, b) in enumerate(A):
            tt = max(0, x * a + y * b); dd = math.hypot(x - a * tt, y - b * tt)
            if dd < d - 1e-9 or (ax is None and tt > 0 and dd <= d): d, t, ax = dd, tt, i
        if len(A) > 2: d -= .15 * sm((.36 - math.hypot(x, y)) / .3)      # where three or four meet the walk widens to a round place: seen from above it is no cross of two paths
        m = 1 - (.92, .97, .985)[end] * sm((x * D.x + y * D.y - u0) / .52) if D else 1.
        alongx = bool(A[ax][0]) if ax is not None else abs(x) > abs(y); gx, side = (x, 1 if y > 0 else -1) if alongx else (y, 1 if x > 0 else -1)
        g = min(1, max(0, N3.noise(Vector((math.cos(PI2 * gx) * 2.6, math.sin(PI2 * gx) * 2.6, 2.5 * side + (0 if alongx else 9)))) - .30) * 3.4)      # where the rain runs down
        u = min(1, max(0, (d - T) / (B - T))); z = Hh * m * (1 if d <= T else (1 - u) ** 1.25)
        z += .05 * m * (1 - fall) * bool(A) * math.exp(-((d - T + .025) / .035) ** 2) - .085 * g * 4 * u * (1 - u) ** .6 * m * (1 - fall) + (.012 + .05 * fall) * per(x, y, 2) * (z > .03)
        e = 0.
        if s:      # one slump in a piece, round and smooth; nothing changes where the next piece stands
            sg = ((.22, .27), (.16, .19), (.27, .33))[v][s - 1]; k = ((.25, .56), (.30, .66), (.20, .42))[v][s - 1]; e = math.exp(-((x - px) ** 2 + (y - py) ** 2) / sg ** 2) * inner(x, y)
            z = z * (1 - k * e * (1 - .5 * u)) - .05 * m * e * math.exp(-((d - T + .025) / .035) ** 2) + .13 * k * e * sm((.72 - d) / .20) * sm((d - .34) / .2)
        if fall: f_ = fall * inner(x, y); z *= 1 + f_ * ((0, .45, -.30)[v] + (.25, .22, .35)[v] * per(x + .31 * v, y, 1.2, 5 + 3 * v))
        return z, u, d, g, e
    V, C, Z = [], [], []; c = {k: lin(v) for k, v in dict(a=E1, b=E2, t=TROD, w=WETE, r=RAW).items()}; gr = [lin(v) for v in TURF10]; mix = lambda p, q, f: [a + (b - a) * f for a, b in zip(p, q)]
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -X + 2 * X * i / n, -X + 2 * X * j / n; z, u, d, g, e = h(x, y); V.append((cx + x, cy + y, z if z > .006 else -.03)); Z.append(z); p1, p2 = per(x, y, 3), per(x, y, 2.2, 4)
            col = mix(c['a'], c['b'], .5 + p1)
            if d < T - .03 and not fall and A: col = mix(c['t'], c['b'], .25 + .5 * p2)                              # the walk
            elif u < .8 and math.sin(PI2 * z / .16) > .60: col = [v * .76 for v in col]                         # the layers it was rammed in
            if u > .14 - .3 * fall and p2 * .6 + per(x, y, 5, 2) * .7 + .50 * u + .5 * fall > .20 and g < .22: col = [v * (.9 + .3 * p1) for v in gr[int((p1 + 1) * 7) % 4]]      # turf
            if g > .22 and 0 < u < 1: col = mix(col, c['w'], min(1, g * 1.6))
            if e > .25: col = mix(col, c['r'], min(1, e * 1.3))
            C.append(col)
    q = lambda i, j: i * (n + 1) + j; F = []; kept = set(); lo = round((X - .5) / (2 * X / n)); hi = n - lo
    for i in range(n):
        for j in range(n):
            f = (q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1))
            if max(Z[k] for k in f) <= .006 or (i >= hi and mask & 2) or (i < lo and mask & 1) or (j >= hi and mask & 4) or (j < lo and mask & 8): continue
            F.append(f); kept.add((i, j))
    for bit, line, inside in ((2, [q(hi, j) for j in range(n + 1)], lambda k: (hi - 1, k)), (1, [q(lo, j) for j in range(n + 1)], lambda k: (lo, k)), (4, [q(i, hi) for i in range(n + 1)], lambda k: (k, hi - 1)), (8, [q(i, lo) for i in range(n + 1)], lambda k: (k, lo))):      # the cut ends, where the next piece stands
        if not mask & bit: continue
        for o, (a, b) in enumerate(zip(line, line[1:])):
            if max(Z[a], Z[b]) > .02 and inside(o) in kept: k = len(V); V += [V[a], V[b], (V[a][0], V[a][1], -.03), (V[b][0], V[b][1], -.03)]; C += [[v * .8 for v in c['a']]] * 4; F.append((k, k + 1, k + 3, k + 2))
    mesh(V, F, mat('#ffffff', 1, vcol=True), cols=C)
    for _ in range(26):      # grass at the foot, clods where earth has come down
        x, y = own.uniform(-X, X), own.uniform(-X, X); z, u, d, g, e = h(x, y)
        if max(abs(x), abs(y)) > .5 and ((x > .5 and mask & 2) or (x < -.5 and mask & 1) or (y > .5 and mask & 4) or (y < -.5 and mask & 8)): continue
        if .86 < u < 1 and z < .12 and not (D and x * D.x + y * D.y > u0 - .1): tuft(cx + x, cy + y, max(0, z - .01), own, 5, own.uniform(.07, .13))
    for _ in range(60 if (s or fall or end) else 0):
        x, y = bad.uniform(-X, X), bad.uniform(-X, X); z, u, d, g, e = h(x, y)
        if max(abs(x), abs(y)) > .5 and ((x > .5 and mask & 2) or (x < -.5 and mask & 1) or (y > .5 and mask & 4) or (y < -.5 and mask & 8)): continue
        if (e > .3 or fall > .4 or (D and x * D.x + y * D.y > u0 + .1)) and .5 < u and z < .3 and bad.random() < .5: ball(bad.uniform(.02, .045), mat(bad.choice((E1, RAW, WETE)), 1), None, (cx + x, cy + y, z + .012), (1.2, 1, .7), seg=7)


def wall10(mask, s=0, cx=0, cy=0): earth10(mask, s, cx, cy)


def end10(mask, state): earth10(mask, state, end=state)


def heavy_leaf(s):
    """A leaf of thick planks under three iron straps with studs."""
    def make(J, w, h, sd):
        n = 5; bad = random.Random(71 + (sd > 0))
        for k in range(n):      # the straps are cut with the planks: no strap runs on alone over a gap or across a lone plank
            hh = h - .02 * (k % 2)
            if s and k == (0 if sd > 0 else 4): hh = h * bad.uniform(.45, .6)
            if s == 2 and k == (1 if sd > 0 else 3): hh = h * bad.uniform(.25, .35)
            box(w / n * .95, .085, hh, ((k + .5) * w / n, 0, hh / 2), mat(TIMB[(k + (sd > 0)) % 4], .85, noise=.4, scale=14, bump=.4, grain=(6, 6, .6)), J)
            for f in (-1, 1):
                for z in (.18, h * .50, h - .20):
                    if z < hh - .1 and hh > h * .9: box(w / n * 1.0, .022, .08, ((k + .5) * w / n, f * .052, z), mat('#3f3b3c', .5, .5), J); ball(.026, mat('#6a6668', .4, .6), J, ((k + .5) * w / n, f * .066, z), seg=7)
    return make


def gate10(open_, s=0, fall=0.):
    """The way through the rampart: two rows of posts with boards behind them hold back the earth, beams across carry a floor of logs, and earth lies on it so that the walk goes on over the gate.
    s: 1 battered, 2 broken. fall: 0 to 1, it sinks down to two low mounds with the stumps of the posts between them."""
    bad = random.Random(1091 + s); P = 1.44 * (1 - .80 * sm((fall - .15) / .7)); tim = lambda k: mat(TIMB[k % 4], .9, noise=.4, scale=14, bump=.4, grain=(5, 5, .7)); up = fall < .3
    for sd in (-1, 1):
        earth10(3, s, sd * 1.5, fall=fall); rows = 9; left = rows if not fall else round(rows * max(0, 1 - fall * 2.4))
        for k in range(left):      # boards against the cut end of the bank
            if s and k in ((5,), (3, 5, 6))[s - 1] and sd < 0: continue
            box(.05, .98, 1.40 / rows * .93, (sd * 1.005, 0, (k + .5) * 1.40 / rows), tim(k + (sd > 0)))
        for i, y in enumerate((-.46, 0, .46)): hh = P * (1 if up else (.7, 1, .5, .85, .6, 1)[i + 3 * (sd > 0)]) * (1 - .45 * sm((fall - .5) / .5)); box(.13, .13, hh, (sd * .93, y, hh / 2), tim(i + 1))
        if up and not (s == 2 and sd > 0): H.cloth(sd * .93, -.56, 1.40 if not (s and sd < 0) else 1.30, .24, .60 if not (s and sd < 0) else .40, tail=.12)
    drop = sm((fall - .2) / .3); zb = (P + .075) * (1 - drop) + .08 * drop
    for i, y in enumerate((-.46, 0, .46)):
        if fall > .3 and i == 1: continue
        yy = y * (1 - drop) + (.24 if y > 0 else -.24) * drop; L = 2.10 * (1 - drop) + 1.30 * drop; box(L, .14, .15, (0, yy, zb), tim(i))      # fallen, they lie between the stumps, along the way
    logs = 13; lm = mat('#6f5a44', .95, noise=.4, scale=12, bump=.5)
    for k in range(logs):
        if (s == 2 and k in (8, 9)) or drop > .5: continue
        x = -1.0 + k * 2.0 / (logs - 1); zl = zb + .14; rod((x, -.57, zl), (x, .57, zl), .066, lm, seg=9); [rod((x, f * .57, zl), (x, f * .575, zl), .060, mat('#a08460', .9), seg=9) for f in (-1, 1)]
    # the earth on top
    nx, ny = 44, 16; V, C = [], []; ca, cb, ct = lin(E1), lin(E2), lin(TROD); base = zb + .195 if drop < .5 else (zb + .195) * (1 - sm((drop - .5) / .5))
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -1.04 + 2.08 * i / nx, -.50 + 1.0 * j / ny; edge = min(1.04 - abs(x), .50 - abs(y)); z = .11 * sm(edge / .14) * (1 + .5 * per(x * .5, y, 2)) + .02 * per(x, y, 4)
            if s == 2: z *= 1 - .9 * math.exp(-((x - .42) / .22) ** 2)
            z = z * (1 - .2 * drop) + .10 * drop * sm(edge / .3) * (1 + per(x, y, 2)); p1 = per(x, y, 3); V.append((x * (1 - .12 * drop), y * (1 - .1 * drop), base + z - .02 * drop)); C.append([v * (.9 + .3 * p1) for v in lin(TURF10[int((p1 + 1) * 7) % 4])] if (abs(y) > .30 and per(x, y, 5, 2) > .0) else [a + (b - a) * (.5 + p1) for a, b in zip(ct if (abs(y) < .2 and not fall) else ca, cb)])
    mesh(V, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], mat('#ffffff', 1, vcol=True), cols=C)
    if drop < .05:
        for sd in (-1, 1): W.leaf(.84, 1.33, heavy_leaf(s), open_, sd, -.33, .86)


def fall10(t, v=0): earth10(3, fall=sm(t), v=v)


# ------------------------------------------------------------------ styles 11 and 12: hedges
class Bits:
    """Many small coloured parts in one mesh (as horse.Kit), so that a hedge of some hundred leaves and spikes stays one thing to draw."""
    def __init__(self): self.v, self.f, self.c = [], [], []; self.cut = lambda p: False      # cut(p): nothing may stand at p, it was hacked away

    def rows(self, rows, cols, closed=True):
        i0, n = len(self.v), len(rows[0])
        for r, c in zip(rows, cols): self.v += [tuple(p) for p in r]; self.c += [c] * n
        self.f += [(i0 + i * n + s, i0 + i * n + (s + 1) % n, i0 + (i + 1) * n + (s + 1) % n, i0 + (i + 1) * n + s) for i in range(len(rows) - 1) for s in range(n if closed else n - 1)]

    def tube(self, pts, r, col, seg=5):
        """Through the points; r and col may be one for each point. The last ring is closed to a point if its radius is small."""
        P = [Vector(p) for p in pts]; n = len(P); rows, cols = [], []
        for i in range(n):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); q = d.to_track_quat('Z', 'Y').to_matrix(); rr = r[i] if isinstance(r, (list, tuple)) else r
            rows.append([P[i] + q @ Vector((rr * math.cos(g), rr * math.sin(g), 0)) for g in (PI2 * s / seg for s in range(seg))]); cols.append(col[i] if isinstance(col[0], (list, tuple)) else col)
        self.rows(rows, cols)
        k = len(self.v); self.v += rows[0]; self.c += [cols[0]] * seg; self.f.append(tuple(range(k + seg - 1, k - 1, -1))); k = len(self.v); self.v += rows[-1]; self.c += [cols[-1]] * seg; self.f.append(tuple(range(k, k + seg)))

    def blob(self, p, ax, ay, az, top, low, rk, seg=7, lat=5):
        """A lump of leaves, a pad, a clod: an egg on three axes, a little uneven, lighter above."""
        p, ax, ay, az = Vector(p), Vector(ax), Vector(ay), Vector(az); rows, cols = [], []
        for i in range(lat + 1):
            a = -math.pi / 2 + math.pi * i / lat; c, s = max(.04, math.cos(a)), math.sin(a); k = (i / lat) ** .8; j = [rk.uniform(.86, 1.12) for _ in range(seg)]
            rows.append([p + ax * (c * math.cos(g) * j[q]) + ay * (c * math.sin(g) * j[q]) + az * s for q, g in enumerate(PI2 * (q_ + .5 * (i % 2)) / seg for q_ in range(seg))]); cols.append([lo + (hi - lo) * k for lo, hi in zip(low, top)])
        self.rows(rows, cols)

    def leaf(self, c, e, L, w, col, rk):
        """One small pointed leaf from c along e: a folded lozenge, darker at its foot. Leaves shade one another, so they need more light in their colour than a solid thing."""
        c, e = Vector(c), Vector(e).normalized(); s = e.cross(Vector((rk.uniform(-1, 1), rk.uniform(-1, 1), rk.uniform(-1, 1)))); s = s.normalized() * w if s.length > .05 else Vector((w, 0, 0)); k = len(self.v)
        self.v += [tuple(c), tuple(c + e * L * .45 + s), tuple(c + e * L), tuple(c + e * L * .45 - s)]; col = _k(col, 2.1); self.c += [_k(col, .6), col, _k(col, 1.2), col]; self.f.append((k, k + 1, k + 2, k + 3))

    def spray(self, c, s, col, rk, n=13, flat=1., L=1.):
        """A tuft of small leaves round a dark middle; those above catch the light."""
        c = Vector(c); self.blob(c, (s * .75, 0, 0), (0, s * .75, 0), (0, 0, s * .6 * flat), _k(col, .8), _k(col, .4), rk, seg=5, lat=3)
        for i in range(n):
            a = 2.4 * i + rk.uniform(-.5, .5); u = -.45 + 1.4 * (i + rk.random()) / n; h = math.sqrt(max(.05, 1 - min(1, u) ** 2)); e = Vector((h * math.cos(a), h * math.sin(a), u * flat)); self.leaf(c + e * s * .5, e + Vector((0, 0, rk.uniform(-.25, .25) * flat)), s * rk.uniform(.8, 1.2) * L, s * .27, _k(col, rk.uniform(.75, 1.25) * (.8 + .35 * max(0, u))), rk)

    def make(self, rough=.9): return mesh(self.v, self.f, mat('#ffffff', rough, vcol=True), cols=self.c) if self.f else None


_L = lambda *hexes: [lin(h) for h in hexes]; _k = lambda c, k: [v * k for v in c]
HEDGE = {11: dict(W=.44, core=.66, G=9, top=.0, leaf=_L('#52654a', '#5e7054', '#485b42', '#6a7a5a', '#566745', '#5d6e56'), dark=lin('#1a2418'), twig=lin('#8f7e66'), dry=_L('#3a3622', '#443d28', '#323020'),
                 cane=_L('#767c42', '#80814a', '#6b763c'), frond=_L('#3f4f30', '#475834', '#38472c'), pad=_L('#4c6448', '#546c4c', '#445a42'), spike=_L('#587064', '#64806e', '#4e665c'), fruit=lin('#9a4a2a'), wood=lin('#3c3026'), cut=lin('#6c5b40')),
         12: dict(W=.17, core=.26, G=13, top=.10, leaf=_L('#74804c', '#868a52', '#687244', '#949060', '#7a7a48', '#6e7a4c'), dark=lin('#34341f'), twig=lin('#93805f'), dry=_L('#443a25', '#50452c', '#3a3320'),
                 wood=lin('#3c3026'), cut=lin('#6c5b40'))}
BANK12 = dict(top=.10, half=.24, slope=.20, earth=('#4e4029', '#58472f'), green=('#46542a', '#404d27', '#4d592c'), turf=(.7, .75))


def thorn(B, p, rk, H, hs=1., big=1.):
    """A thorn bush: lumps of small grey leaves, bare thorny twigs standing out of it, all pointing away from its middle so that none lies across another."""
    x, y, z = p; R = rk.uniform(.12, .17) * big; h = rk.uniform(.60, .80) * hs * (.55 + .45 * big) if big >= 1 else rk.uniform(.30, .40) * hs
    for i in range(rk.randrange(16, 21)):
        a = rk.uniform(0, PI2); r = R * rk.uniform(0, .9); u = rk.uniform(.2, 1); c = Vector((x + r * math.cos(a), y + r * math.sin(a), z + h * u * (1 - .35 * r / R))); s = rk.uniform(.045, .075) * big ** .5; col = _k(rk.choice(H['leaf']), rk.uniform(.8, 1.2))
        if B.cut(c): continue
        B.spray(c, s, col, rk)
    for i in range(rk.randrange(5, 8) + (3 if big < 1 else 0)):
        a = PI2 * (i + rk.uniform(-.3, .3)) / 6; e = Vector((math.cos(a), math.sin(a), rk.uniform(.5, 1.5))).normalized(); c = Vector((x, y, z + h * .62)) + Vector((e.x, e.y, 0)) * R * .5; L = rk.uniform(.20, .34) * (hs if big >= 1 else .65)
        if B.cut(c) or B.cut(c + e * L): continue
        B.tube([c, c + e * L * .6 + Vector((0, 0, .01)), c + e * L], [.008, .006, .002], H['twig'], 4)


def clump(B, p, rk, H, hs=1.):
    """A clump of thin bamboo: canes fanning out of one root, a few leaves at the top of each."""
    x, y, z = p; n = rk.randrange(6, 9)
    for i in range(n):
        a = PI2 * (i + rk.uniform(-.25, .25)) / n; lean = rk.uniform(.08, .26); h = rk.uniform(.95, 1.30) * hs; b = Vector((x + .035 * math.cos(a), y + .035 * math.sin(a), z)); t = Vector((x + lean * math.cos(a), y + lean * math.sin(a), z + h)); col = rk.choice(H['cane'])
        if B.cut(t) or B.cut(b.lerp(t, .5)): continue
        out = Vector((math.cos(a), math.sin(a), 0)); tip = t + out * .10 + Vector((0, 0, -.01)); m1 = b.lerp(t, .5) + Vector((0, 0, .03)); B.tube([b, m1, t, tip], [.013, .011, .007, .002], col, 5)      # the tip nods outward
        for j in range(7):      # bunches of narrow leaves hanging from the upper half of the cane
            q = j / 6; c = tip.lerp(t, q * 3) if q < .333 else t.lerp(m1, (q - .333) * 1.35); f = rk.choice(H['frond'])
            for l in range(rk.randrange(4, 7)): g = a + rk.uniform(-1.9, 1.9); B.leaf(c, (math.cos(g), math.sin(g), rk.uniform(-1.3, .15)), rk.uniform(.075, .12), .013, _k(f, rk.uniform(.75, 1.3)), rk)


def pear(B, p, rk, H, hs=1.):
    """Prickly pear: flat pads growing one out of the edge of another."""
    x, y, z = p; yaw = rk.uniform(0, math.pi); at = Vector((x, y, z + .02)); up = Vector((0, 0, 1)); lev = 0
    for i in range(rk.randrange(3, 6)):
        w, h = rk.uniform(.058, .075), rk.uniform(.075, .10) * min(1, hs + .2); side = Vector((math.cos(yaw), math.sin(yaw), 0)); out = Vector((-math.sin(yaw), math.cos(yaw), 0)); c = at + up * h; col = rk.choice(H['pad'])
        if B.cut(c): break
        B.blob(c, side * w, out * .022, up * h, _k(col, 1.15), _k(col, .6), rk, seg=8, lat=5)
        if rk.random() < .2: B.blob(c + up * h + side * rk.uniform(-.03, .03), (.018, 0, 0), (0, .018, 0), (0, 0, .022), H['fruit'], _k(H['fruit'], .7), rk, seg=5, lat=3)
        lev += 1
        if lev < 2: at = c + up * h * .6 + side * rk.choice((-.045, .045)); up = (Vector((0, 0, 1)) + side * rk.choice((-1, 1)) * rk.uniform(.35, .7)).normalized(); yaw += rk.uniform(-.5, .5)
        else: at = Vector((x + rk.uniform(-.09, .09), y + rk.uniform(-.09, .09), z + .02)); up = Vector((0, 0, 1)); yaw = rk.uniform(0, math.pi); lev = 0


def aloe(B, p, rk, H, hs=1.):
    """A rosette of thick pointed leaves, the outer ones spread, the inner upright."""
    x, y, z = p; n = rk.randrange(9, 12); L0 = rk.uniform(.24, .34) * min(1, hs + .2)
    for i in range(n):
        a = PI2 * i / n + rk.uniform(-.15, .15); inner = i % 3 == 0; sp = rk.uniform(.25, .45) if inner else rk.uniform(.8, 1.3); e = Vector((math.cos(a) * sp, math.sin(a) * sp, 1)).normalized(); L = L0 * (1.1 if inner else rk.uniform(.8, 1)); b = Vector((x, y, z + .01)) + Vector((e.x, e.y, 0)) * .02; col = rk.choice(H['spike'])
        if B.cut(b + e * L): continue
        B.tube([b, b + e * L * .5 + Vector((0, 0, .015)), b + e * L], [.024, .019, .003], [_k(col, .7), col, _k(col, 1.25)], 5)


def stumps(B, p, rk, H, n=2):
    """What is left of a bush that was cut: a stub or two with pale tops, and its brushwood trodden flat."""
    x, y, z = p
    for i in range(n): a = rk.uniform(0, PI2); q = Vector((x + .04 * math.cos(a) * i, y + .04 * math.sin(a) * i, z)); h = rk.uniform(.05, .11); r = rk.uniform(.016, .026); B.tube([q - Vector((0, 0, .02)), q + Vector((0, 0, h))], [r * 1.2, r], [H['wood'], H['cut']], 6)
    for i in range(2): a = rk.uniform(0, PI2); d = rk.uniform(.03, .11); col = rk.choice(H['dry']); s = rk.uniform(.06, .09); B.spray((x + d * math.cos(a), y + d * math.sin(a), z + .015), s, col, rk, n=11, flat=.35)


def hedge(mask, s=0, cx=0, cy=0, end=None, fall=0., v=0, kind=11, ghost=False):
    """A hedge along the middle of the tile. 11: the bound hedge of a fortress, a planted belt a tile deep and higher than a man, thorn bushes and bamboo clumps within, prickly pear and
    spiked rosettes along both edges, dark inside. 12: a field hedge, chest high and thin, drier thorn on a low ridge of earth.
    Where each plant stands depends on its place in the tile only, never on the neighbours, so that pieces join. s: 1 gaps hacked into it, 2 a path cut through. end: 0, 1, 2 it runs out
    towards its free side. fall: 0 to 1, it is cut down to stumps and trodden brush. v: 0, 1, 2 another gap, another order of cutting."""
    H = HEDGE[kind]; A = ways(mask); W, G = H['W'], H['G']; bad = random.Random(1100 + kind * 37 + mask + 100 * v); B = Bits(); D = Vector(OUTWARD[mask]) if end is not None else None; u0 = .05
    if ghost: near = set(bpy.data.objects)
    if kind == 12 and not ghost: bank(mask, cx=cx, cy=cy, **BANK12)
    def dist(x, y):
        d = math.hypot(x, y)
        for a, b in A: t = max(0, x * a + y * b); d = min(d, math.hypot(x - a * t, y - b * t))
        return d
    inner = lambda x, y: sm((.47 - max([x * a + y * b for a, b in A] + [0])) / .12)
    hit = bad.randrange(len(A)) if A else 0; t0 = bad.uniform(.23, .27); gaps = []      # (x, y, radius) hacked from the side one sees, and the path: (arm, where along it, half its width)
    for n_, (a, b) in enumerate(A or [(0, 0)]):
        if s and not (s == 2 and n_ == hit and A): t = bad.uniform(.14, .30); o = W * bad.uniform(.55, .9); gaps.append((a * t + (0 if a else o), b * t + (-o if a or not b else 0), bad.uniform(.20, .25) if kind == 11 else bad.uniform(.13, .16)))
    path = (A[hit], t0, bad.uniform(.16, .19) if kind == 11 else bad.uniform(.12, .14)) if (s == 2 and A) else None
    order = random.Random(1190 + kind + v)
    def gone(x, y, rk):
        """How much of what stands here has been taken away, 0 to 1."""
        e = 0.
        for gx, gy, gr in gaps: e = max(e, sm((gr - math.hypot(x - gx, y - gy)) / .05 + .5))
        if path: (a, b), t, w = path; along = x * a + y * b; e = max(e, sm((w - abs(along - t)) / .04 + .5)) if along > 0 else e
        e *= inner(x, y) if (s and A) else 1
        if D: e = max(e, sm((x * D.x + y * D.y - u0) / .16))
        if fall and rk: e = max(e, 1. if rk.random() < fall * 1.45 - .10 else 0.)
        return e
    B.cut = lambda p: gone(p[0] - cx, p[1] - cy, None) > .5
    # the dark of the inside
    n = 26; X = .50; V, C, Z = [], [], []; dk = H['dark']; lf = H['leaf']; dry = H['dry']; frk = random.Random(5)
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -X + 2 * X * i / n, -X + 2 * X * j / n; d = dist(x, y); e = gone(x, y, frk) if not fall else 0; taper = (1 - .75 * sm((x * D.x + y * D.y - u0 + .3) / .3)) if D else 1
            z = H['core'] * taper * sm((W - .04 - d) / .13) * (.8 + .35 * per(x, y, 3)) * (1 - e) * max(0, 1 - fall * 1.5) + (.035 * sm((W - .05 + .09 * per(x, y, 6) - d) / .1) * (.6 + per(x, y, 4)) if (e > .5 or fall > .3) else 0)
            zb = H['top'] * max(0, 1 - d / .27); V.append((cx + x, cy + y, zb + z if z > .012 else -.02)); Z.append(z); k = min(1, z / max(.05, H['core'])); c0 = dry[(i * 7 + j * 3) % 3] if (e > .5 or fall > .6) else lf[(i * 5 + j * 3) % len(lf)]; C.append([a_ + (b_ * .55 - a_) * k * .5 for a_, b_ in zip(dk, c0)] if z > .06 else _k(c0, .42 + .2 * per(x, y, 5)))
    q = lambda i, j: i * (n + 1) + j; F = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(n) for j in range(n) if max(Z[q(i, j)], Z[q(i + 1, j)], Z[q(i + 1, j + 1)], Z[q(i, j + 1)]) > .012]
    if F: mesh(V, F, mat('#ffffff', 1, vcol=True), cols=C)
    # the plants, each in its own cell of the tile
    for i in range(G):
        for j in range(G):
            rk = random.Random(kind * 10000 + i * 100 + j); x = -.5 + (i + rk.uniform(.2, .8)) / G; y = -.5 + (j + rk.uniform(.2, .8)) / G; d = dist(x, y); pick = rk.random(); frk = random.Random(kind * 20000 + i * 100 + j + 7 * v)
            if d > W: continue
            zb = H['top'] * max(0, 1 - d / .27); p = (cx + x, cy + y, zb); e = gone(x, y, frk); hs = (1 - .6 * sm((x * D.x + y * D.y - u0 + .3) / .3)) if D else 1.
            if kind == 12:
                if d > W - .03 and pick < .5: continue
                if e > .5: stumps(B, p, rk, H, pick < .25) if pick < .7 else None
                else: thorn(B, p, rk, H, hs, big=.62)
                continue
            edge = d > W - .15      # along both edges the low prickly things, within them thorn and bamboo
            if e > .5:
                if not edge and pick < .7: stumps(B, p, rk, H, 2 if pick < .1 else pick < .3)
                elif edge and pick < .25: stumps(B, p, rk, H, 0)
                continue
            if edge: (pear if pick < .26 else aloe if pick < .62 else thorn)(B, p, rk, H, hs) if pick < .62 else thorn(B, p, rk, H, hs * .7)
            elif i % 3 == 1 and j % 3 == 1 and d < W - .2: clump(B, p, rk, H, hs * 1.32)
            else: thorn(B, p, rk, H, hs * 1.32, big=rk.uniform(1., 1.25))      # higher than a man (the clumps stand at even distances, or the top of a long hedge rises and falls with every tile)
            if edge and pick < .62: thorn(B, p, rk, H, hs * .42)      # low brush between the prickly things, no bare spot at the foot
    B.make()
    if ghost:
        for o in set(bpy.data.objects) - near: o.visible_camera = False
    elif not fall:      # the pieces beside it are there for the light only, or the sun would shine in at every joint
        for a, b in A: hedge(3 if a else 12, 0, cx + a, cy + b, kind=kind, ghost=True)


def wall11(mask, s=0, cx=0, cy=0): hedge(mask, s, cx, cy, kind=11)
def wall12(mask, s=0, cx=0, cy=0): hedge(mask, s, cx, cy, kind=12)


# ------------------------------------------------------------------ an open ditch set with bamboo stakes, two tiles square, running along X; the enemy comes from -Y
def ditch(s=0.):
    """s: 0 fresh; .3 and .55 trampled; towards 1 the spoil is kicked back in and the ground is flat, with splinters in it."""
    own = random.Random(1200); bad = random.Random(1210); vc = random.Random(1220); n = 90; X = 1.62; D = .44 * max(0, 1 - s * 1.15); B = .20 * (1 - .96 * s); V, C = [], []      # X: the hollow goes on beyond the plot, for one looks under its edge
    wob = lambda x, k: .5 * math.sin(math.pi * (k * x + .3 * k * k)) + .3 * math.sin(math.pi * ((k + 2) * x + k))      # the same at x = -1 and x = 1, so pieces join
    sm = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, q)))
    dark, wall_, fresh, pale, trod = lin('#3e2c1e'), lin('#6c4f35'), lin('#59422e'), lin('#6b5038'), lin('#5d4c34')
    def ground(x, y):
        pit = sm((.43 + .03 * wob(x, 1) - abs(y + .27 + .025 * wob(x, 2))) / .17); z = -D * pit
        hill = sm((.31 + .035 * wob(x, 3) - abs(y - .70 - .02 * wob(x, 1))) / .26); z += B * hill * (1 + .16 * wob(x * 2 + y * 3, 2))
        lip = sm((.09 - abs(y + .82)) / .09) * .05 * (1 - s); z += lip
        if s > .5 and z > -.012 and pit > .30 + .55 * abs(N3.noise(Vector((x * 6, y * 6, 3.3)))) + (.5 if N3.noise(Vector((x * 23, y * 23, 1.1))) > .25 else 0): z = max(z, .010)      # trodden earth, ragged at its edges, with grass coming through
        return z, pit, hill
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -X + 2 * X * i / n, -X + 2 * X * j / n; z, pit, hill = ground(x, y); V.append((x, y, z)); k = vc.random()
            c = [a + (b - a) * (.3 + .7 * k) for a, b in zip(fresh, pale)] if hill > .05 and z > .012 else [a + (b - a) * min(1, max(0, 1 + z / max(D, .01)) * (.6 + .4 * k)) for a, b in zip(dark, wall_)] if z < -.004 else [a * (.8 + .35 * k) for a in (trod if vc.random() < .8 else lin('#566628'))]
            C.append(c)
    Fq = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; earth, hold = [], []
    for f in Fq:
        cx_ = sum(V[k][0] for k in f) / 4; zs = [V[k][2] for k in f]; flat = max(abs(z) for z in zs) < .004
        if abs(cx_) > 1 and not (min(zs) < -.004 and max(zs) < .004): hold.append(f) if True else None; continue      # beyond the plot only the hollow goes on, under the grass of the next plot
        if abs(cx_) > 1: earth.append(f); hold.append(f); continue
        (hold if flat else earth).append(f)
    mesh(V, earth, mat('#ffffff', 1, vcol=True, noise=.30, scale=8, bump=.5), cols=C)
    # the cut ends of the spoil at the two edges of the plot
    Ve, Fe, Ce = [], [], []
    for xe in (-1, 1):
        ys = [-X + 2 * X * j / n for j in range(n + 1)]
        for y0, y1 in zip(ys, ys[1:]):
            z0, z1 = ground(xe, y0)[0], ground(xe, y1)[0]
            if max(z0, z1) > .012: k = len(Ve); Ve += [(xe, y0, max(z0, 0)), (xe, y1, max(z1, 0)), (xe, y1, 0), (xe, y0, 0)]; Fe.append((k, k + 1, k + 2, k + 3)); Ce += [[v * .8 for v in fresh]] * 4
    if Fe: mesh(Ve, Fe, mat('#ffffff', 1, vcol=True, noise=.3, scale=8), cols=Ce, smooth=False)
    # the grass around hides what lies under it: the near side of the hollow, and the hollow beyond the plot
    Vh = [(x, y, -.0015) for x, y, z in V] + [(sx * 3.2, sy * 3.2, -.0015) for sx in (-1, 1) for sy in (-1, 1)]; k = len(V)
    edge = lambda sx, sy: (n if sx > 0 else 0) * (n + 1) + (n if sy > 0 else 0)
    skirt = [(edge(-1, -1), edge(1, -1), k + 2, k), (edge(1, -1), edge(1, 1), k + 3, k + 2), (edge(1, 1), edge(-1, 1), k + 1, k + 3), (edge(-1, 1), edge(-1, -1), k, k + 1)]
    h = mesh(Vh, hold + skirt, mat('#000000', 1), smooth=False); h.is_holdout = True; h.visible_shadow = False
    # stakes: two rows in the bed, one on the lip before it, all leaning the same way
    lying = []; live = max(0, 1 - s * 1.25); straw = ['#c9bd6c', '#b8b45c', '#d6c987', '#a4aa4c', '#bfae62']
    for row, (y, z, L, lean) in enumerate(((-.44, -D + .02, .56, .66), (-.12, -D + .03, .60, .50), (-.84, .02, .38, .80))):
        m = 7
        for k in range(m):
            x = -1 + (k + .5 + (.25 if row == 1 else 0) + own.uniform(-.12, .12)) * 2 / m; x = max(-.95, min(.95, x)); yy = y + own.uniform(-.04, .04); a = lean + own.uniform(-.10, .10); L_ = L * own.uniform(.85, 1.1); dx = own.uniform(-.05, .05); q = bad.random()
            if q > live:      # trampled: a stump stays, or the stake is laid aside (below)
                if bad.random() < .55 and s < .9: culm((x, yy, z - .05), (x + dx * .3, yy - .08, z + .10), .022, own.choice(straw), own, tip=False, split=True)
                elif bad.random() < (.8 if s < .9 else .45): lying.append(own.choice(straw))
                continue
            culm((x, yy, z - .08), (x + dx, yy - math.sin(a) * L_, z + math.cos(a) * L_), .023, own.choice(straw), own)
    # what was trodden down or pulled out lies along the trench, each in a place of its own: on the strip between hollow and spoil, where no standing stake is seen before it or behind it,
    # and, once the hollow is filled and nothing stands any more, in the bed too. None lies across another, none across a standing one.
    lanes = [(.215, .022), (.325, .022)] + ([(-.14, .034), (-.42, .034)] if s >= .9 else [])
    for i, col in enumerate(lying[:(3 if s < .5 else 4) * len(lanes)]):
        y, z = lanes[i % len(lanes)]; x = -.90 + (i // len(lanes)) * .47 + (i % len(lanes) % 2) * .21; x += own.uniform(-.05, .05); culm((x, y, z), (x + own.uniform(.24, .36), y, z), .020, ('#5f5429', '#554c26', '#685a2c')[i % 3], own, tip=i % 2 == 0, split=True)
    for _ in range(int(22 * (1 - s * .7))):      # clods on the spoil
        x, y = own.uniform(-.97, .97), .70 + own.uniform(-.28, .28); z = ground(x, y)[0]; ball(own.uniform(.022, .045), mat(own.choice(('#6b4f36', '#5e452f', '#77593c')), 1), None, (x, y, z + .012), (1.2, 1, .7), seg=7)
    for _ in range(18):
        x, y = own.uniform(-.95, .95), own.choice((-.88, 1.02)) + own.uniform(-.04, .04); tuft(x, y, 0, own, 5, own.uniform(.07, .13))


# ------------------------------------------------------------------ sheets
def unrim(rgb, sol, rim, ax):
    """crisp() darkens the outline of every picture. Along the cut end of an earth bank that outline is a seam in the middle of the wall, so it is taken back: everywhere (rim False), or farther than rim pixels to the left and right of the foot."""
    if rim is True: return rgb
    r_ = sol & (~np.roll(sol, -1, 0) | ~np.roll(sol, -1, 1) | ~np.roll(sol, 1, 1))
    if rim is not False: r_ &= (np.abs(np.arange(sol.shape[1]) - ax) > rim)[None, :]
    rgb = rgb.copy(); rgb[r_] = np.clip(rgb[r_] / .76, 0, 255); return rgb


def draw(jobs, up, wide, colours_, down=40, shadow=False, soot=None, rim=True):
    """All pictures with one palette, close together on one sheet (as wallends.draw; shadow: keep the one in the picture)."""
    Wd, Hd, AX, AY = fit(wide, up + down, wide // 2 - (14 if shadow else 0), up); fr = []; only = os.environ.get('MASKS')
    for k, fn in enumerate(jobs):
        if only and str(k) not in only.split(','): continue
        rnd.seed(40 + k); g = scene(Wd, Hd, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; fn(); rgb, cov, sh = render_layers(g, Wd, Hd); rgb, sol = crisp(rgb, cov); rgb = unrim(rgb, sol, rim, AX); rgb = np.clip(ruin.char(rgb, sol, soot[k]), 0, 255) if soot else rgb; fr.append((rgb, sol, sh if shadow else sh * 0)); print('drawn', k, flush=True)
    pal = palette_of([f[:2] for f in fr], colours_); pos, cut, x, y, row = [], [], 0, 0, 0
    for f in fr:
        im = sprite(*f, pal); b = im.getchannel('A').getbbox(); im = im.crop(b)
        if b[0] == 0 or b[1] == 0 or b[2] == Wd or b[3] == Hd: print('CLIPPED', b, (Wd, Hd))
        if x + im.width > 1100: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); cut.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(q[0] + q[2] for q in pos), y + row)); [a.paste(im, q[:2]) for im, q in zip(cut, pos)]; os.path.exists(TMP) and os.remove(TMP); return a, pos


def write(name, a, pos, group, more):
    save_png(a, os.path.join(OUT, name + '.png')); e = {'file': name + '.png', 'pixel': DENS, 'frames': pos, **more}
    if group == 'buildings': e.update(w=pos[0][2], h=pos[0][3], ax=pos[0][4], ay=pos[0][5])
    if os.environ.get('MASKS'): name += '_some'
    else: json.dump({'group': group, 'entry': e}, open(os.path.join(OUT, name + '.json'), 'w'))
    v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(colours(a)); v.resize((a.width * 2, a.height * 2), 0).convert('RGB').save(os.path.join(OUT, name + '_view.png')); print('done', name, a.size)


def proof(to):
    """Runs of the packed pieces as js/render.js lays them, on grass, with a man for scale."""
    from PIL import ImageDraw
    J = lambda n: json.load(open(os.path.join(OUT, n + '.json')))['entry']; I = lambda n: Image.open(os.path.join(OUT, n + '.png')).convert('RGBA'); k = int(32 * DENS)
    man = Image.open(os.path.join(SPR, 'swordsman.png')).convert('RGBA'); f = json.load(open(os.path.join(SPR, 'manifest.json')))['units']['swordsman']; old = f['pixel']; f = f['frames'][30]; man = colours(man.crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))); mf = [round(x * DENS / old) for x in f]; man = man.resize((mf[2], mf[3]), 0)
    def lay(v, ox, oy, T, key, state=0, gates=(), fallen=()):
        """T: tiles of wall; gates: (i, j, 'x'|'y') first tile of a gate of four."""
        e, sheet = J(key), I(key); hurt = (J(key + '_hurt'), I(key + '_hurt')) if state else None; ends = (J(key.replace('wall', 'wall_end')), I(key.replace('wall', 'wall_end'))); G = set()
        for i, j, w in gates: G |= {(i + q, j) if w == 'x' else (i, j + q) for q in range(4)}
        things = [(i + j, 'w', i, j) for i, j in T] + [(i + j + 3, 'g', i, j, w) for i, j, w in gates] + [(i + j, 'f', i, j) for i, j in fallen]
        for t in sorted(things, key=lambda t: t[0]):
            if t[1] == 'g':
                i, j, w = t[2:]; cx, cy = (i + 2, j + .5) if w == 'x' else (i + .5, j + 2); name = 'gate_%s_%s' % (w, key.split('_')[1])
                if state: ge, gi = J(name + '_hurt'), I(name + '_hurt'); fr = ge['frames'][state - 1]
                else: ge, gi = J(name), I(name); fr = [0, 0, ge['w'], ge['h'], ge['ax'], ge['ay']]
                v.alpha_composite(colours(gi.crop((fr[0], fr[1], fr[0] + fr[2], fr[1] + fr[3]))), (int(ox + (cx - cy) * k - fr[4]), int(oy + (cx + cy) * k / 2 - fr[5]))); continue
            i, j = t[2:]; sx, sy = int(ox + (i - j) * k), int(oy + (i + j + 1) * k // 2)
            var = ['', '_b', '_c'][(i * 7 + j * 13) % 3] if os.path.exists(os.path.join(OUT, key + '_b_hurt.json')) else ''
            if t[1] == 'f': fe, fi = J(key + var + '_fall'), I(key + var + '_fall'); fr = fe['frames'][-1]; v.alpha_composite(colours(fi.crop((fr[0], fr[1], fr[0] + fr[2], fr[1] + fr[3]))), (sx - fr[4], sy - fr[5])); continue
            near = T | G; m = ((i - 1, j) in near) + 2 * ((i + 1, j) in near) + 4 * ((i, j - 1) in near) + 8 * ((i, j + 1) in near)
            if m in (1, 2, 4, 8) and (i, j) in getattr(lay, 'free', ()): fr = ends[0]['frames'][{1: 0, 2: 3, 4: 6, 8: 9}[m] + state]; im = ends[1]
            elif state: hv = (J(key + var + '_hurt'), I(key + var + '_hurt')) if var else hurt; fr = hv[0]['frames'][m * 2 + state - 1]; im = hv[1]
            else: fr = e['frames'][m]; im = sheet
            v.alpha_composite(colours(im.crop((fr[0], fr[1], fr[0] + fr[2], fr[1] + fr[3]))), (sx - fr[4], sy - fr[5]))
    for key, name in (('wall_a8', 'wall_a8'), ('wall_a9', 'wall_a9'), ('wall_a10', 'wall_a10'), ('wall_a11', 'wall_a11'), ('wall_a12', 'wall_a12')):
        if not os.path.exists(os.path.join(OUT, key + '.json')) or (sys.argv[4:] and key not in sys.argv[4:]): continue
        gate = os.path.exists(os.path.join(OUT, 'gate_x_%s.json' % key.split('_')[1])); v = Image.new("RGBA", (26 * k, int((23 if gate else 21.5) * k)), (98, 128, 58, 255)); d = ImageDraw.Draw(v)
        for row, state in enumerate((0, 1, 2)):
            T = {(i, 0) for i in range(7)} | {(0, j) for j in range(7)} | {(4, 1), (4, 2)}; gates = []
            if gate: T -= {(i, 0) for i in range(2, 6)} | {(0, j) for j in range(2, 6)} | {(4, 1), (4, 2)}; gates = [(2, 0, 'x'), (0, 2, 'y')]; T |= {(7, 0), (8, 0)}
            lay.free = {(8, 0) if gate else (6, 0), (0, 6), (4, 2)}; ox, oy = 7 * k + 40, 10 + 2 * k + row * 6.5 * k + (k if gate else 0)
            lay(v, ox, oy, T, key, state, gates, fallen=[(9, -2), (10, -2), (11, -2)])
            if os.path.exists(os.path.join(SPR, 'wall.png')):      # the old palisade beside it
                pe = json.load(open(os.path.join(SPR, 'manifest.json')))['buildings']['wall']; pi = Image.open(os.path.join(SPR, 'wall.png')).convert('RGBA')
                for q, (i, j, m) in enumerate(((10, -5, 2), (11, -5, 3), (12, -5, 1))): fr = pe['frames'][m]; v.alpha_composite(pi.crop((fr[0], fr[1], fr[0] + fr[2], fr[1] + fr[3])), (int(ox + (i - j) * k) - fr[4], int(oy + (i + j + 1) * k // 2) - fr[5]))
            v.alpha_composite(man, (int(ox + 5 * k), int(oy + 4.4 * k) - mf[5])); d.text((8, oy - 2 * k + 4), ('whole', 'battered', 'broken')[row] + ' (to the right: what stays when it has fallen, and the old palisade for comparison)', fill=(240, 240, 200, 255))
        if key in HEDGES:      # and all of it once more at the size of the game
            g_ = v.convert('RGB').resize((v.width // 2, v.height // 2), Image.LANCZOS); n_ = Image.new('RGB', (v.width + g_.width, v.height), (98, 128, 58)); n_.paste(v.convert('RGB'), (0, 0)); n_.paste(g_, (v.width, 0)); v = n_
        v.convert('RGB').save(os.path.join(to, name + '.png')); print('proof', name)
    if os.path.exists(os.path.join(OUT, 'ditch_x.json')) and (not sys.argv[4:] or 'ditch' in sys.argv[4:]):
        v = Image.new("RGBA", (30 * k, 21 * k), (98, 128, 58, 255)); d = ImageDraw.Draw(v)
        def put(name, n, i, j): e, im = J(name), I(name); fr = e['frames'][n] if 'frames' in e else [0, 0, e['w'], e['h'], e['ax'], e['ay']]; v.alpha_composite(colours(im.crop((fr[0], fr[1], fr[0] + fr[2], fr[1] + fr[3]))), (int(ox + (i - j) * k - fr[4]), int(oy + (i + j) * k / 2 - fr[5])))
        for row, (what, label) in enumerate(((None, 'whole'), (0, 'battered'), (1, 'broken'), (-1, 'trodden flat (the last picture of the fall)'))):
            ox, oy = 3 * k + (row % 2) * 15 * k, 2 * k + (row // 2) * 9.5 * k; end = '' if what is None else '_hurt' if what >= 0 else '_fall'; n_ = 0 if what is None else what
            for q in range(3): put('ditch_x' + end, n_, 1 + 2 * q, 0)
            for q in range(3): put('ditch_y' + end, n_, 9, 1 + 2 * q)
            v.alpha_composite(man, (int(ox + 7 * k), int(oy + 2.6 * k) - mf[5])); d.text((ox - 2 * k, oy - k), label + ': three pieces along each side of the map', fill=(240, 240, 200, 255))
        v.convert('RGB').save(os.path.join(to, 'ditch_x.png')); print('proof ditch')


GATE = dict(size=4, side=20, colours=88, flat=True)
THINGS = {'wall_a8': dict(fn=lambda: wall8(3), size=1, up=100, side=40, flat=True), 'wall_a9': dict(fn=lambda: wall9(3), size=1, up=104, side=40, flat=True),
          'ditch_x': dict(fn=ditch, size=2, up=70, side=60, colours=64), 'ditch_y': dict(fn=W.mirrored(ditch), size=2, up=70, side=60, colours=64)}
for op_ in (False, True):
    for way_ in 'xy': f_ = (lambda op_=op_: gate9(op_)); THINGS['gate_%s%s_a9' % (way_, '_open' if op_ else '')] = dict(fn=f_ if way_ == 'x' else W.mirrored(f_), up=166, **GATE)
WALLS = {'wall_a8': (wall8, end8, 92), 'wall_a9': (wall9, end9, 132), 'wall_a10': (wall10, end10, 92)}
RIM = lambda: WHAT != 'wall_a10' and WHAT != 'wall_end_a10'      # the earth rampart has no dark outline, or every piece would show its seam
HEDGES = {'wall_a11': (156, 190, 60), 'wall_a12': (84, 150, 48)}      # room above, width, room below
G10 = ('gate_x_a10', 'gate_y_a10', 'gate_x_open_a10', 'gate_y_open_a10'); VAR10 = {'wall_a10': 0, 'wall_a10_b': 1, 'wall_a10_c': 2}      # _b, _c: hurts and falls only, for the builder to choose from by the place of the tile
if __name__ == '__main__':
    if WHAT == 'proof': proof(sys.argv[3])
    elif WHAT.replace('_end', '')[:8] in HEDGES:      # the two hedges: whole, hurt, ends, falls (and two more falls, _b and _c)
        key = WHAT.replace('_end', ''); kind = int(key[6:8]); v_ = {'b': 1, 'c': 2}.get(key[-1], 0); up, wide, down = HEDGES[key[:8]]; hj = lambda **k: (lambda: hedge(kind=kind, **k))
        if FALLS: write(ARG, *draw([hj(mask=3, fall=q, v=v_) for q in ruin.TIMES], up, 200, 72, down=70, shadow=True, rim=False), 'falls', {})
        elif HURT: write(ARG, *draw([hj(mask=m, s=s_, v=v_) for m in range(16) for s_ in (1, 2)], up, wide, 72, down=down, rim=False), 'hurts', {'per': 2})
        elif '_end' in WHAT: write(WHAT, *draw([hj(mask=m, s=s_, end=0) for m in (1, 2, 4, 8) for s_ in range(3)], up, wide, 72, down=down, rim=False), 'buildings', {'per': 3})
        else: write(WHAT, *draw([hj(mask=m) for m in range(16)], up, wide, 72, down=down, rim=False), 'buildings', {})
    elif WHAT in WALLS and HURT: fn = WALLS[WHAT][0]; write(WHAT + '_hurt', *draw([lambda m=m, s=s: fn(m, s) for m in range(16) for s in (1, 2)], WALLS[WHAT][2], 124, 64, rim=RIM()), 'hurts', {'per': 2})
    elif WHAT in WALLS and not FALLS: fn = WALLS[WHAT][0]; write(WHAT, *draw([lambda m=m: fn(m) for m in range(16)], WALLS[WHAT][2], 124, 64, rim=RIM()), 'buildings', {})
    elif '_end' in WHAT and WHAT.replace('_end', '') in WALLS: fn = WALLS[WHAT.replace('_end', '')][1]; write(WHAT, *draw([lambda m=m, s=s: fn(m, s) for m in (1, 2, 4, 8) for s in range(3)], max(92, WALLS[WHAT.replace('_end', '')][2]), 124, 64, rim=RIM()), 'buildings', {'per': 3})
    elif WHAT in ('gate_x_a9', 'gate_y_a9') and HURT:
        jobs = [(lambda op=op, s=s: gate9(op, s)) for op in (False, True) for s in (1, 2)]; write(WHAT + '_hurt', *draw([j if 'x' in WHAT[:6] else W.mirrored(j) for j in jobs], 166, 300, 88, down=104), 'hurts', {})
    elif WHAT in ('wall_a10_b', 'wall_a10_c') and HURT: write(ARG, *draw([lambda m=m, s=s: earth10(m, s, v=VAR10[WHAT]) for m in range(16) for s in (1, 2)], 92, 124, 64, rim=False), 'hurts', {'per': 2})
    elif WHAT in VAR10 and FALLS: write(ARG, *draw([(lambda q=q: fall10(q, VAR10[WHAT])) for q in ruin.TIMES], 92, 200, 64, down=70, shadow=True), 'falls', {})
    elif WHAT in G10 and not (HURT or FALLS):      # one picture each, as kit.run makes them, but without the outline at the two ends, where the wall goes on
        f_ = lambda: gate10('open' in WHAT); a, pos = draw([f_ if '_x' in WHAT else W.mirrored(f_)], 150, 300, 88, down=104, rim=92); save_png(a, os.path.join(OUT, WHAT + '.png'))
        json.dump({'group': 'buildings', 'entry': {'file': WHAT + '.png', 'pixel': DENS, 'w': pos[0][2], 'h': pos[0][3], 'ax': pos[0][4], 'ay': pos[0][5]}}, open(os.path.join(OUT, WHAT + '.json'), 'w')); v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(colours(a)); v.resize((a.width * 2, a.height * 2), 0).convert('RGB').save(os.path.join(OUT, WHAT + '_view.png')); print('done', WHAT, a.size)
    elif WHAT in G10[:2] and HURT:
        jobs = [(lambda op=op, s=s: gate10(op, s)) for op in (False, True) for s in (1, 2)]; write(ARG, *draw([j if '_x' in WHAT else W.mirrored(j) for j in jobs], 150, 300, 88, down=104, rim=92), 'hurts', {})
    elif WHAT in G10[:2] and FALLS:
        jobs = [(lambda q=q: gate10(False, 2 if q < .3 else 0, q)) for q in ruin.TIMES]; write(ARG, *draw([j if '_x' in WHAT else W.mirrored(j) for j in jobs], 150, 300, 88, down=104, rim=92), 'falls', {})
    elif WHAT in WALLS and FALLS: fn = fall8 if WHAT == 'wall_a8' else fall9; write(ARG, *draw([(lambda q=q: fn(q)) for q in ruin.TIMES], 100 if WHAT == 'wall_a8' else 136, 200, 72, down=70, shadow=True, soot=[q * .8 for q in ruin.TIMES]), 'falls', {})
    elif WHAT in ('ditch_x', 'ditch_y') and (HURT or FALLS):
        S = (.3, .55) if HURT else (.62, .74, .84, .92, .97, 1.); jobs = [(lambda s=s: ditch(s)) for s in S]; write(ARG, *draw([j if WHAT == 'ditch_x' else W.mirrored(j) for j in jobs], 70, 190, 64, down=72, shadow=True), 'hurts' if HURT else 'falls', {})
    else: run(THINGS)
