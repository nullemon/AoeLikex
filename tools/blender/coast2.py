"""Houses and works of the coast of Travancore (Colachel, 1741) and one hall of Assam (Itakhuli, 1667).

    python3 tools/blender/coast2.py <outdir> <name>          writes <name>.png, .json and a preview <name>_view.png
    python3 tools/blender/coast2.py <outdir> <name>_hurt     the two damaged states (tools/blender/hurt.py does it; manifest group "hurts")
    python3 tools/blender/coast2.py <outdir> <name>_fall     burning down to what is left (manifest group "falls")
    python3 tools/blender/coast2.py <outdir> <name>_rise     the stages of building, <name>_grow the moss of the years (rise.py, grow.py), if wanted
    python3 tools/blender/kit.py <outdir> install            copies them into the game
    python3 tools/blender/coast2.py <outdir> burns           where the hurt ones burn (as tools/fireplaces.py finds it), written through the lock
    python3 tools/blender/coast2.py <outdir> proofs          docs/figures/<name>.png from the installed pictures

keralahouse   a house of the Malabar coast, 2 by 2: a plinth of laterite, low whitewashed walls, a deep veranda on plain wooden posts, a steep
              hipped roof of small clay tiles that comes down low, with a small gablet at each end of the ridge
keralahouse2  the same house under palm-leaf thatch: the common roof; tiles were for the few
ahomhall      a modest timber hall of the Ahoms, 4 by 4 with its yard: a floor on short posts, whole timber posts with mats of split bamboo
              between them, one long thatched roof whose ends are bowed out and lifted over an open porch, steps of bamboo. No carving
powderhouse   "The Long Roof", 2 by 2: one long low ridge of plaited palm leaves from end to end of the plot, eaves chest high, kegs and sacks seen below
fisherchurch  the chapel of the fishermen, 2 by 2: whitewashed, tiled, a small bell in a plain arched opening over the gable. Scenery only:
              it has no damaged and no fallen picture, and no colour of a side. NO CROSS ANYWHERE, by the owner's rule: openings are plain arches
gabions       scenery: three wicker baskets filled with sand, a battery on the beach
fishnets      scenery: nets drying on a row of poles, floats, a coil of rope

Known and guessed: the kinds of building are well known of these lands until our days (the hipped, gableted, low-eaved house of Kerala; the
house of posts, bamboo mats and thatch of Assam; sheds under plaited coconut leaves; small whitewashed chapels of the fishing villages), but no
picture or measure of any of these very buildings exists. All of it is ours. No sign of any faith on anything; nothing is made of crossed bars: windows have
upright bars only, door leaves no battens, ladders are steps between two cheeks, posts end under their beams.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ASK = sys.argv[2]; PART = next((k for k in ('_hurt', '_fall', '_rise', '_grow') if ASK.endswith(k)), ''); NAME = ASK[:len(ASK) - len(PART)] if PART else ASK; sys.argv[2] = NAME
from kit import *
import core as pa
import houses as D, bld_hall as H, age2 as T2, bld_military as M

tau = 2 * math.pi
UPZ = Vector((0, 0, 1))
LATERITE = ['#9a4a2e', '#8a3f28', '#a8573a', '#7c3a26', '#b06444', '#935238']
WHITEW = '#f3eee0'
def U(a, b): return rnd.uniform(a, b)
def timber(k=0): return mat(['#6a4428', '#77502f', '#5c3a22'][k % 3], .85, noise=.35, scale=12, bump=.5, grain=(3, 3, .5))
def bamboo(k=0): return mat(['#b9924e', '#a98445', '#c4a05c'][k % 3], .6, noise=.2, scale=6)
def gloom(): return mat('#1d120b', 1)


# ------------------------------------------------------------------ parts
def plinth(x0, x1, y0, y1, z, cols=LATERITE, bl=.21):
    """A low platform of cut blocks; only the two sides that are seen are laid block by block."""
    B = H.Blocks(); n = max(1, round(z / .095)); box(x1 - x0 - .12, y1 - y0 - .12, z - .01, ((x0 + x1) / 2, (y0 + y1) / 2, (z - .01) / 2), mat(cols[3], .95, noise=.2, scale=8))
    H.bricks(B, x0, y0 + .055, x1 - .11, y0 + .055, 0, n, bl, z / n, .11, cols); H.bricks(B, x1 - .055, y0, x1 - .055, y1, 0, n, bl, z / n, .11, cols)      # no two rows share a corner
    H.bricks(B, x0 + .055, y0 + .11, x0 + .055, y1 - .11, 0, 1, bl * 2, z, .11, cols); H.bricks(B, x0, y1 - .055, x1 - .11, y1 - .055, 0, 1, bl * 2, z, .11, cols); B.done()


def limewash(at, L, Hh, holes=None, seed=1, foot=.24, base=WHITEW):
    """A smooth whitewashed wall as a fine grid: a little uneven, grey where rain runs down, damp at the foot. at and holes as in houses.plaster."""
    nu, nz = int(L / .015), int(Hh / .015); u, z = np.meshgrid(np.linspace(0, L, nu + 1), np.linspace(0, Hh, nz + 1)); big, fine = D.fbm(u, z, 1.6, seed), D.fbm(u, z, 9, seed + 1)
    C = np.ones((*u.shape, 3)) * lin(base) * (1 + .05 * big + .03 * fine)[..., None]; C *= 1 - .12 * np.clip(D.fbm(u * 9, z * .5, 2, seed + 3), 0, 1)[..., None]
    t = np.clip((foot * (1 + .5 * D.fbm(u, z, 4, seed + 7)) - z) / foot, 0, 1)[..., None]; C *= 1 - t * np.array((.30, .33, .40))
    P = at(u.ravel(), z.ravel(), (.002 * fine).ravel()); w = nu + 1
    return mesh(P, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nz) for i in range(nu) if holes is None or not holes(u[j, i], z[j, i])], mat('#ffffff', .95, vcol=True), cols=C.reshape(-1, 3))


def upright(x, y, z0, z1, r=.042, m=None):
    """A plain squared post on a stone pad, with a block under the beam. It ends where the beam begins."""
    w = m or timber(); box(r * 3.2, r * 3.2, .05, (x, y, z0 + .025), mat('#8f887c', .9, noise=.2, scale=9)); box(r * 2, r * 2, z1 - z0 - .10, (x, y, (z0 + z1) / 2 - .01), w); box(r * 3.0, r * 3.0, .06, (x, y, z1 - .03), timber(1))


def opening(c, ax, out, w, h, bars=3, arch=False):
    """A window: a dark hole in a plain frame, upright bars only. c: middle; ax: the way the wall runs; out: sign of the side it looks to."""
    c = Vector(c); d, o = (Vector((1, 0, 0)), Vector((0, out, 0))) if ax == 'x' else (Vector((0, 1, 0)), Vector((out, 0, 0))); S = lambda a, b, e: (a, e, b) if ax == 'x' else (e, a, b); wd = timber(1)
    box(*S(w, h, .03), c + o * .004, gloom())
    for s in (-1, 1): box(*S(.05, h, .07), c + d * s * (w / 2 + .025) + o * .012, wd)
    for s in (-1, 1): box(*S(w + .10, .05, .08), c + UPZ * s * (h / 2 + .025) + o * .014, wd)
    for k in range(bars): u = (k + 1) / (bars + 1) * w - w / 2; rod(c + d * u + o * .03 - UPZ * h / 2, c + d * u + o * .03 + UPZ * h / 2, .013, mat('#8d6035', .8), seg=6)


def doorway(c, ax, out, w, h, ajar=28):
    """A door: the dark way in, two jambs and a lintel no wider than they are, one leaf of upright planks standing ajar (no battens)."""
    c = Vector(c); d, o = (Vector((1, 0, 0)), Vector((0, out, 0))) if ax == 'x' else (Vector((0, 1, 0)), Vector((out, 0, 0))); S = lambda a, b, e: (a, e, b) if ax == 'x' else (e, a, b); wd = timber()
    box(*S(w, h, .04), c + UPZ * h / 2 + o * .006, gloom())
    for s in (-1, 1): box(*S(.07, h, .10), c + d * s * (w / 2 + .035) + UPZ * h / 2 + o * .02, wd)
    box(*S(w + .14, .08, .11), c + UPZ * (h + .04) + o * .022, wd)
    if ajar:
        j = joint(None, tuple(c - d * w / 2 + o * .05)); j.rotation_euler = (0, 0, R((0 if ax == 'x' else 90) + (-ajar if (ax == 'x') == (out < 0) else ajar))); n = 4; pw = w * .92 / n
        for k in range(n): box(pw - .006, .028, h - .03 - U(0, .015), (pw * (k + .5), 0, h / 2), mat(['#8d6035', '#7b5230', '#98693c', '#835833'][k % 4], .8, noise=.25, scale=12, grain=(3, 3, .4)), j)


def steps(x, y, ax, out, w, n, z, tread=.14, cols=('#a99a80', '#b8a98e')):
    """Stone steps up to a floor at height z; (x, y) is the middle of the edge they lead to."""
    for k in range(n):
        h = z * (n - k) / (n + 1); o = tread * (k + .5) * out; s = (w + .08 * k, tread + .02, h) if ax == 'x' else (tread + .02, w + .08 * k, h)
        box(*s, (x, y + o, h / 2) if ax == 'x' else (x + o, y, h / 2), mat(cols[k % 2], .9, noise=.2, scale=8, bump=.5), jitter=.008)


def keg(x, y, s=1., z=.02, lying=None, tone=0):
    """A powder keg bound with withies; lying: the angle it lies at."""
    j = joint(None, (x, y, z)); wd = mat(['#7a4a2a', '#6b4226', '#86552f'][tone % 3], .8, noise=.25, scale=16, grain=(4, 4, .5)); hoop = mat('#c8a468', .8)
    if lying is not None: j.rotation_euler = (R(90), 0, R(lying)); j.location = (x, y, z + .125 * s)
    k = joint(j); k.scale = (s, s, s); k.location = (0, 0, 0 if lying is None else -.13 * s)
    loft([(0, .10, .10), (.065, .122, .122), (.13, .128, .128), (.195, .122, .122), (.26, .10, .10)], wd, k, seg=14, sub=3)
    for q, r in ((.025, .108), (.065, .124), (.195, .124), (.235, .108)): tube(ringpts(r, r, q, n=14), .011, hoop, k, closed=True, seg=5)
    for q in (.004, .256): ball(.094, mat('#583620', .9), k, (0, 0, q), (1, 1, .10), seg=12)


def sack(x, y, z, rot=0, s=1., tone=0): M.sack(x, y, z, rot, s, True, tone)
def pot(x, y, s, col='#a8502c', band=False): D.pot(x, y, s, col, band=band)
def basket(x, y, r, h, fill): D.basket(x, y, r, h, fill)
def flag(x, y, h, L=.46, w=.30): D.flag(x, y, h, L, w)


def coil(x, y, r=.13, n=4, z=.02, col='#c4ae78'):
    """A coiled rope lying on the ground."""
    hemp = mat(col, .95)
    for i in range(n): q = r - .012 * i; tube([(x + q * math.cos(a), y + q * math.sin(a), z + .024 * i) for a in np.linspace(0, tau, 18, endpoint=False)], .017, hemp, closed=True, seg=5)
    tube([(x + r, y, z), (x + r + .06, y - .09, z - .005), (x + r + .02, y - .20, z - .008)], .015, hemp, seg=5)


def cadjan(at, rows, cols=None, w=.22, seed=0):
    """A roof of plaited palm leaves: mats laid in rows from the eaves up, each lapping the one below; at(q, t) as for thatch (one slope)."""
    cols = cols or [lin(c) for c in ('#9c8a5a', '#8a7648', '#a8966a', '#7c6a40', '#b3a070', '#6f6a48')]; n = 20; P = [at(i / 8, k / n) for i in range(9) for k in range(n + 1)]; k_ = n + 1
    mesh(P, [(i * k_ + k, i * k_ + k + 1, i * k_ + k + k_ + 1, i * k_ + k + k_) for i in range(8) for k in range(n)], mat('#4a3a24', 1), smooth=False)
    V, F, C = [], [], []; g = random.Random(seed + 5)
    for r in range(rows):
        q0, q1 = r / rows, min(1, (r + 1.7) / rows); ln = (at(q0, 1) - at(q0, 0)).length; m = max(1, round(ln / w)); off = g.uniform(0, 1)
        for k in range(-1, m + 1):
            t0, t1 = max(0, (k + off) / m), min(1, (k + 1 + off) / m)
            if t1 - t0 < .2 / m: continue
            base = cols[g.randrange(len(cols))]; dry = g.uniform(.82, 1.12); lift = .030 + g.uniform(0, .014); dq = g.uniform(-.18, .18) / rows
            lo0, lo1, hi0, hi1 = at(max(0, q0 + dq) if r else 0, t0), at(max(0, q0 + dq) if r else 0, t1), at(q1, t0), at(q1, t1); s = lo1 - lo0; up = s.cross(hi0 - lo0).normalized(); dn = (lo0 - hi0).normalized()
            if r == 0: lo0, lo1 = lo0 + dn * .05, lo1 + dn * .05
            for j in range(6):      # the plait: narrow strips, light and dark by turns, their ends ragged
                e0, e1 = j / 6, (j + 1) / 6; rag = dn * g.uniform(0, .035); c = [x * dry * (1.10 if j % 2 else .78) for x in base]; i = len(V)
                V += [lo0.lerp(lo1, e0) + up * lift + rag, lo0.lerp(lo1, e1) + up * lift + rag, hi0.lerp(hi1, e1) + up * .004, hi0.lerp(hi1, e0) + up * .004]; F.append((i, i + 1, i + 2, i + 3)); C += [c, c, [x * .7 for x in c], [x * .7 for x in c]]
    return mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)


def net(pts, sag, n=22, m=8, col='#5e5138', r=.0075, floats=3):
    """A fishing net hung over a line of points: knotted cord, floats of wood along the head rope."""
    c = mat(col, .95); P = [Vector(p) for p in pts]; N = len(P) - 1
    def L(t): k = min(N - 1, int(t * N)); return P[k].lerp(P[k + 1], t * N - k)
    f = lambda t, v: L(t) - Vector((0, 0, sag * v * (1 + .10 * math.sin(t * 23)) + .05 * math.sin(math.pi * ((t * N) % 1)) * (1 - v))) + Vector((.022 * math.sin(t * 40 + v * 9), .030 * math.cos(t * 31 + v * 4), 0)) * v
    for i in range(n + 1): tube([f(i / n, j / m) for j in range(m + 1)], r, c, seg=4)
    for j in range(m + 1): tube([f(i / n, j / m) for i in range(n + 1)], r * (1.5 if j == 0 else 1), c, seg=4)
    for i in range(1, n, floats): ball(.022, mat('#c9a66a', .8), None, tuple(f(i / n, 0) + Vector((0, 0, .004))), (1.3, 1.3, 1), seg=6)


def ridge(pts, r, m):
    """A roll along a ridge or a hip; it belongs to the roof and goes with it."""
    return tube([Vector(p) for p in pts], r, m)


# ------------------------------------------------------------------ the house of the Malabar coast
def keralaroof(cx, cy, ex, ey, rl, z0, z1, qg=.68, sag=.05, thatched=False):
    """A steep hipped roof whose ridge ends in two small gablets: the hips at the ends stop at qg of the height, a little upright gable closes the rest."""
    over = .07; half = lambda q: ex + (rl - ex) * min(q, qg) / qg + (over * min(1, (q - qg) / .06) if q > qg else 0); Z = lambda q: z0 + (z1 - z0) * q - sag * math.sin(math.pi * q)
    def long(s):      # s = -1 the slope that looks to -Y, 1 the other
        return lambda q, t: Vector((cx + s * half(q) * (1 - 2 * t), cy + s * ey * (1 - q), Z(q)))
    def end(s):
        return lambda q, t: Vector((cx + s * (ex + (rl - ex) * q), cy - s * ey * (1 - q * qg) * (1 - 2 * t), Z(q * qg)))
    for at, wide in ((long(-1), True), (end(1), False), (long(1), True), (end(-1), False)):
        if thatched: D.thatch(at, 5 if wide else 4, .10, seed=3 if wide else 7, grey=.85, rows=5, eave=.08)
        else: T2.tiles(at, 9 if wide else 6, thick=.04)
    m = mat('#8f4f3a', .85, noise=.2, scale=20) if not thatched else mat('#a58a50', .95, noise=.3, scale=26)
    if not thatched:
        for sx in (-1, 1):
            for sy in (-1, 1): ridge([Vector((cx + sx * (ex + (rl - ex) * i / 8), cy + sy * ey * (1 - qg * i / 8), Z(qg * i / 8) + .028)) for i in range(9)], .032, m)
        ridge([Vector((cx - rl - over, cy, z1 + .03)), Vector((cx + rl + over, cy, z1 + .03))], .042, m)
    else: D.ridge([Vector((cx + (rl + over) * (k / 4 - 1), cy, z1 + .05)) for k in range(9)], .07, 4)
    wy, zg = ey * (1 - qg), Z(qg)
    for s in (-1, 1):      # the gablets: dark boards, upright slats
        x = cx + s * rl; mesh([(x, cy - wy, zg), (x, cy + wy, zg), (x, cy, z1 - .02)], [(0, 1, 2)], mat('#3a2618', .9), smooth=False); box(.05, 2 * wy + .04, .045, (x + s * .01, cy, zg + .02), timber(1))
        for u in (-.5, 0, .5): rod((x + s * .016, cy + u * wy, zg + .03), (x + s * .016, cy + u * wy, zg + (z1 - zg) * (1 - abs(u)) - .05), .014, mat('#a5733f', .8), seg=6)


def keralahouse(thatched=False):
    """Low whitewashed walls on a laterite plinth, a deep veranda on posts along the front, a steep hipped roof with gablets."""
    x0, x1, y0, y1, zf, zt = -.66, .62, -.30, .66, .20, 1.48; L, Dp = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; yp = -.82
    D.ground(1.10, 1.08, .0, -.03); plinth(x0 - .08, x1 + .08, yp - .09, y1 + .06, zf)
    box(L + .10, y0 - yp + .12, .014, (cx, (yp + y0) / 2 - .01, zf + .005), mat('#5f5048', .8, noise=.15, scale=6))      # the smooth dark floor of the veranda
    box(L - .03, Dp - .03, zt - zf, (cx, cy, (zf + zt) / 2), mat('#8a4a32', 1, noise=.25, scale=9))      # the laterite under the whitewash: seen only where the wall is broken
    red = LATERITE[0]
    D.plaster(D.flat((x0, y0, zf), (1, 0, 0), (0, -1, 0)), L, zt - zf, WHITEW, D.line(0, L, .19, red), [D.crack(.30, .9, 7)], foot=.22, dado=(.17, red), seed=3, shade=.16, tex=.7)
    D.plaster(D.flat((x1, y0, zf), (0, 1, 0), (1, 0, 0)), Dp, zt - zf, WHITEW, D.line(0, Dp, .19, red), [D.crack(.72, .95, 6)], foot=.22, dado=(.17, red), seed=8, shade=.22, tex=.7)
    box(.04, Dp, zt - zf, (x0, cy, (zf + zt) / 2), mat(WHITEW, .95, noise=.08, scale=5)); box(L, .04, zt - zf, (cx, y1, (zf + zt) / 2), mat(WHITEW, .95, noise=.08, scale=5))
    doorway((0, y0, zf), 'x', -1, .40, 1.04); opening((-.42, y0, zf + .52), 'x', -1, .22, .28, 2); opening((x1, .30, zf + .44), 'y', 1, .30, .30, 3); opening((x1, -.12, zf + .44), 'y', 1, .18, .30, 2)
    # the veranda: four posts, the beam they carry, a low seat of laterite between two of them
    zb = 1.40
    for x in (x0 - .02, -.24, .24, x1 + .02): upright(x, yp, zf, zb - .035)
    box(L + .12, .075, .07, (cx, yp, zb), timber()); box(.075, y0 - yp, .07, (x1 + .02, (yp + y0) / 2 + .03, zb), timber()); box(.075, y0 - yp, .07, (x0 - .02, (yp + y0) / 2 + .03, zb), timber())
    box(.36, .10, .24, (-.45, yp, zf + .12), mat(WHITEW, .95, noise=.08, scale=5)); box(.40, .14, .035, (-.45, yp, zf + .255), timber(1))
    steps(0, yp - .10, 'x', -1, .46, 2, zf)
    keralaroof(cx, -.06, L / 2 + .33, .98, .44, 1.20, 2.46, thatched=thatched)
    # in the yard: water jars, a basket of coconuts, a wooden mortar with its pestle
    pot(.84, -.56, 1.05, '#9a4a2a'); pot(.90, -.80, .8, '#7f3d24'); basket(.50, -.98, .13, .13, '#6b4a2c')
    loft([(0, .085, .085), (.10, .07, .07), (.22, .10, .10), (.26, .095, .095)], timber(2), None, (-.86, -.98, .01), seg=12, sub=2); rod((-.80, -.98, .24), (-.66, -.90, .86), .020, timber(1), seg=6)
    flag(.96, .84, 1.95, .44, .28)


def keralahouse2(): keralahouse(True)


# ------------------------------------------------------------------ the hall of the Ahoms
def bowroof(cx, cy, hx, hy, bow, rl, z0, z1, hump=.10, lift=.75, sag=.07):
    """One long roof of two slopes whose ends are bowed out in a half round and lifted, so that one looks in under them (closed surface for thatch)."""
    L1, L2 = 2 * hx, math.pi * (hy + bow) / 2; tot = 2 * (L1 + L2)
    def at(q, t):
        s = (t % 1) * tot; up = 0.
        if s < L1: x, y = -hx + s, -hy
        elif s < L1 + L2: a = -math.pi / 2 + math.pi * (s - L1) / L2; x, y = hx + bow * math.cos(a), hy * math.sin(a); up = lift * math.cos(a) ** 1.4
        elif s < 2 * L1 + L2: x, y = hx - (s - L1 - L2), hy
        else: a = math.pi / 2 + math.pi * (s - 2 * L1 - L2) / L2; x, y = -hx + bow * math.cos(a), hy * math.sin(a); up = lift * abs(math.cos(a)) ** 1.4
        xr = max(-rl, min(rl, x)); top = Vector((cx + xr, cy, z1 + hump * (1 - (xr / rl) ** 2))); e = Vector((cx + x, cy + y, z0 + up + .03 * math.sin(tau * t * 3 + 1)))
        return e.lerp(top, q) - UPZ * sag * math.sin(math.pi * q) * (1 - up / max(lift, 1e-6) * .7)
    return at


def matting(B, a, b, z0, z1, cell=.074, skip=None, cols=('#c9ad6c', '#b89a58', '#d3ba7c', '#a88a4c')):
    """A wall of split bamboo woven flat: strips over and under, light and dark."""
    a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a) / L; n = max(2, round(L / cell)); m = max(2, round((z1 - z0) / cell)); o = Vector((d.y, -d.x, 0)); an = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        for j in range(m):
            u, z = L * (i + .5) / n, z0 + (z1 - z0) * (j + .5) / m
            if skip and skip(u, z): continue
            w = (i + j) % 2; p = a + d * u + o * (.010 if w else 0.); B.add(p.x, p.y, z, L / n + .004, .016, (z1 - z0) / m + .004, cols[:2] if w else cols[2:], an)


def flap(c, ax, out, w, h):
    """A window with no bars: a dark hole, and its mat of bamboo pushed out on a stick."""
    c = Vector(c); d, o = (Vector((1, 0, 0)), Vector((0, out, 0))) if ax == 'x' else (Vector((0, 1, 0)), Vector((out, 0, 0))); S = lambda a, b, e: (a, e, b) if ax == 'x' else (e, a, b)
    box(*S(w, h, .03), c + o * .016, gloom()); top = c + UPZ * (h / 2 + .01) + o * .03; far = top + o * .24 - UPZ * .17
    mesh([top - d * w * .55, top + d * w * .55, far + d * w * .55, far - d * w * .55], [(0, 1, 2, 3)], mat('#b89a58', .9, noise=.35, scale=40), smooth=False); rod(c - UPZ * h / 2 + o * .03 + d * w * .3, far + d * w * .3, .011, bamboo(1), seg=5)


def stair(x, y, z, run, w=.50, n=4):
    """Steps of bamboo towards +X: two cheeks, the treads between them (none reaches past a cheek)."""
    bam = bamboo()
    for s in (-1, 1): rod((x + run, y + s * w / 2, 0), (x - .02, y + s * w / 2, z + .02), .034, bam, seg=8)
    for k in range(n): f = (k + .6) / (n + .3); box(.13, w - .075, .035, (x + run * (1 - f), y, z * f + .01), mat(['#c4a05c', '#b08c4a'][k % 2], .7, noise=.2, scale=8))


def bamboos(x, y, L, n, an=0.):
    """Cut bamboo laid by for mending."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(an))
    for k in range(n): q = k % 4; r = k // 4; rod((-L / 2 + U(-.05, .05), (q - 1.5 + .5 * r) * .062, .032 + r * .055), (L / 2 + U(-.05, .05), (q - 1.5 + .5 * r) * .062, .032 + r * .055), .028, bamboo(k), j, seg=7)


def ahomhall():
    """A plain hall on short posts: timber posts, mats of split bamboo, a long thatched roof with bowed ends, an open porch and steps at the end we see."""
    wood = timber(); X0, X1, Y0, Y1, zp, hx = -1.56, 1.42, -.58, .98, .42, .60; cy = (Y0 + Y1) / 2; wy0, wy1 = Y0 + .09, Y1 - .09; wx0 = X0 + .09; zt = zp + 1.20
    D.ground(2.08, 2.04, .0, -.02, .035)
    # the floor: short posts, bearers along, a deck of split bamboo
    for x in np.linspace(X0 + .08, X1 - .08, 8):
        for y in (Y0 + .07, cy, Y1 - .07): rod((x, y, 0), (x, y, zp - .10), .055, timber(int(x * 7)), r2=.048, seg=9)
    for y in (Y0 + .07, cy, Y1 - .07): box(X1 - X0, .09, .07, ((X0 + X1) / 2, y, zp - .085), wood)
    B = H.Blocks()
    for k in range(28): w = (X1 - X0) / 28; B.add(X0 + w * (k + .5), cy, zp - .025, w - .008, Y1 - Y0, .05, ['#b89a5a', '#a88a4c', '#c4a868', '#9c8046'])
    # the room: a dark inside, timber posts, mats between them on the two sides we see, plain walls behind
    box(hx - wx0 - .03, wy1 - wy0 - .03, zt - zp, ((wx0 + hx) / 2, cy, (zp + zt) / 2), mat('#2a1d12', 1))
    PX = list(np.linspace(wx0, hx, 5)); PY = list(np.linspace(wy0, wy1, 4)); wins = [(PX[1] + PX[2]) / 2 - wx0, (PX[3] + PX[4]) / 2 - wx0]; dy = (PY[1] + PY[2]) / 2 - wy0
    matting(B, (wx0, wy0, 0), (hx, wy0, 0), zp, zt, skip=lambda u, z: any(abs(u - c) < .15 and abs(z - zp - .66) < .16 for c in wins))
    matting(B, (hx, wy0, 0), (hx, wy1, 0), zp, zt, skip=lambda u, z: abs(u - dy) < .21 and z < zp + 1.02)
    B.done()
    box(.04, wy1 - wy0, zt - zp, (wx0, cy, (zp + zt) / 2), mat('#b89a58', .9, noise=.3, scale=30)); box(hx - wx0, .04, zt - zp, ((wx0 + hx) / 2, wy1, (zp + zt) / 2), mat('#b89a58', .9, noise=.3, scale=30))
    for x in PX: rod((x, wy0 - .02, zp), (x, wy0 - .02, zt - .04), .050, timber(1), r2=.045, seg=9)
    for y in PY[1:]: rod((hx + .02, y, zp), (hx + .02, y, zt - .04), .050, timber(1), r2=.045, seg=9)
    box(hx - wx0 + .14, .09, .08, ((wx0 + hx) / 2 + .02, wy0 - .02, zt), wood); box(.09, wy1 - wy0 + .05, .08, (hx + .02, cy - .02, zt), wood)
    for c in wins: flap((wx0 + c, wy0, zp + .66), 'x', -1, .28, .30)
    box(.04, .40, 1.02, (hx + .012, wy0 + dy, zp + .51), gloom())
    for s in (-1, 1): box(.08, .06, 1.02, (hx + .03, wy0 + dy + s * .235, zp + .51), timber(2))
    # the porch: open, two posts at its end, a low mat towards the yard
    B = H.Blocks(); matting(B, (hx + .08, wy0, 0), (X1 - .13, wy0, 0), zp, zp + .34); B.done()
    stair(X1, wy0 + dy, zp, .62)
    # the roof
    rcx, rhx, rhy, bow, rl, z0, z1 = (X0 + X1) / 2, (X1 - X0) / 2 - .02, (Y1 - Y0) / 2 + .30, .40, 1.12, zt - .20, zt + 1.14
    at = bowroof(rcx, cy, rhx, rhy, bow, rl, z0, z1)
    S = [at(q, t) for q in np.linspace(0, .6, 25) for t in np.linspace(.25, .55, 160)]
    for y in (wy0, wy1): p = min(S, key=lambda p: (p.x - X1 + .07) ** 2 + (p.y - y) ** 2); rod((X1 - .07, y, zp), (X1 - .07, y, p.z - .03), .050, timber(1), r2=.045, seg=9)      # the two posts of the porch reach the roof where it is lifted
    D.thatch(at, 5, .11, closed=True, seed=5, grey=.42, patches=[(.40, .12, .12, .03), (.66, .30, .10, .025)])
    D.ridge([Vector((rcx + rl * 1.04 * (k / 5 - 1), cy, z1 + .10 * (1 - (k / 5 - 1) ** 2) + .05)) for k in range(11)], .075, 6)
    # the gable under the lifted end: matting up to the roof, set back
    zr = lambda y: z0 + (z1 + .08 - z0) * (1 - abs(y - cy) / rhy) - .10
    for x in (hx, wx0): mesh([(x, wy0, zt), (x, wy1, zt), (x, wy1, zr(wy1)), (x, cy, zr(cy)), (x, wy0, zr(wy0))], [(0, 1, 2, 3, 4)], mat('#a88a4c', .9, noise=.4, scale=44), smooth=False)
    # the yard: jars of water, baskets, bamboo laid by, paddy drying on a mat, the banner of the side
    pot(1.70, -.52, 1.25, '#8a452a'); pot(1.50, -.72, 1.0, '#7a3c26'); pot(1.74, -.82, .8, '#96502e'); basket(1.05, -1.30, .16, .16, '#d9b866'); basket(.74, -1.42, .13, .13, '#8a6a3c')
    bamboos(-.70, -1.30, 1.5, 9, 4); D.mat_on_ground(.05, -1.38, .62, .40, 8); D.heap(.05, -1.38, .20, .035, ['#d9b866', '#c9a650', '#e0c478'], 90, .016, .03)
    flag(1.86, 1.30, 2.5, .58, .38)


# ------------------------------------------------------------------ the Long Roof
def powderhouse():
    """A long low store: one ridge from end to end of the plot, the eaves at the height of a man's chest, kegs and sacks on boards below."""
    wood = timber(); cy = .06; hx, hy, ze, zr = .92, .40, .78, 1.08; ex, ey = hx + .09, hy + .21; zl = ze - (zr - ze) * (ey - hy) / hy      # eaves below the beam
    D.ground(1.08, 1.04, .0, -.02, .04)
    B = H.Blocks()
    for k in range(9): B.add(-.86 + .215 * k, cy, .035, .195, 2 * hy - .10, .05, ['#8a6a44', '#7a5c3a', '#96744c'])      # boards to keep the powder off the ground
    B.done()
    PX = np.linspace(-hx, hx, 7)
    for x in PX:
        for s in (-1, 1): rod((x, cy + s * hy, 0), (x, cy + s * hy, ze - .035), .040, timber(int(x * 9)), r2=.034, seg=8)
    for s in (-1, 1): box(2 * hx + .08, .07, .07, (0, cy + s * hy, ze), wood)
    for x in PX:      # rafters, a pair to each pair of posts, meeting at the ridge pole
        for s in (-1, 1): rod((x, cy + s * (ey - .03), zl + .0), (x, cy, zr - .03), .026, bamboo(1), seg=6)
    for x in (-hx, hx): rod((x, cy, ze + .02), (x, cy, zr - .04), .030, wood, seg=6)      # a short post under each end of the ridge
    rod((-ex + .04, cy, zr - .02), (ex - .04, cy, zr - .02), .034, wood, seg=8)
    def slope(s): return lambda q, t: Vector(((-ex + 2 * ex * t) * -s, cy + s * ey * (1 - q), zl + .045 + (zr + .03 - zl) * q - .025 * math.sin(math.pi * q)))
    cadjan(slope(-1), 6, seed=1); cadjan(slope(1), 6, seed=2)
    ridge([(-ex - .02 + (2 * ex + .04) * i / 12, cy, zr + .07 + .008 * math.sin(i * 2.3)) for i in range(13)], .048, mat('#8a7648', .95, noise=.35, scale=26, grain=(.4, 4, 4)))
    # the powder: kegs standing in two rows the length of the store, some two high, kegs lying two high at the open end, sacks between
    for i, x in enumerate((-.78, -.51, -.24, .03)):
        for j, y in enumerate((-.20, .18)): keg(x + U(-.01, .01), cy + y + U(-.01, .01), 1.05, .06, None, i + j)
    keg(-.64, cy + .17, 1., .06 + .275, None, 1); keg(-.37, cy + .19, 1., .06 + .275, None, 2)
    for i, y in enumerate((-.16, .16)): keg(.70, cy + y, 1.1, .06, 90, i)
    keg(.70, cy, 1.1, .06 + .245, 90, 2)
    sack(.34, cy - .17, .06, 12, .95, 0); sack(.36, cy + .13, .06, -8, .95, 1); sack(.35, cy - .03, .17, 30, .9, 2)
    keg(.52, -.84, 1.15, .012, None, 2); keg(.80, -.74, 1.15, .012, 20, 0); sack(.16, -.82, .01, -20, .95, 2)
    loft([(0, .13, .13), (.17, .15, .15)], mat('#6b4a2e', .8, noise=.3, scale=12), None, (-.84, -.80, .01), seg=14, sub=1); ball(.135, mat('#3d5a66', .25), None, (-.84, -.80, .165), (1, 1, .06), seg=12)
    flag(1.0, .86, 1.9, .44, .28)


# ------------------------------------------------------------------ the chapel of the fishermen
def fisherchurch():
    """A small whitewashed chapel: a tiled roof, a gable front with a plain arched door, a round opening and a small bell in an arched opening above. No cross anywhere."""
    x0, x1, y0, y1, zf, zt, zr = -.80, .52, -.40, .48, .10, 1.26, 1.86; L, W = x1 - x0, y1 - y0; cy = (y0 + y1) / 2; white = mat(WHITEW, .95, noise=.08, scale=5)
    D.ground(1.06, 1.02, .0, -.02, .04); plinth(x0 - .06, x1 + .20, y0 - .13, y1 + .13, zf, ['#b8a98e', '#a99a80', '#c4b69c', '#9c8e76'], .26)
    box(L - .03, W - .03, zt - zf, ((x0 + x1) / 2, cy, (zf + zt) / 2), mat('#2a1d12', 1))
    # the long wall we see: two plain arched windows
    def holes(u, z): return any(abs(u - c) < .10 and (.46 < z < .80 or (z >= .80 and (u - c) ** 2 + (z - .80) ** 2 < .01)) for c in (.36, .92))
    limewash(D.flat((x0, y0, zf), (1, 0, 0), (0, -1, 0)), L, zt - zf, holes, 4)
    for c in (.36, .92): box(.26, .06, .035, (x0 + c, y0 - .02, zf + .445), mat('#d9d2c0', .9))
    box(.04, W, zt - zf, (x0, cy, (zf + zt) / 2), white); box(L, .04, zt - zf, ((x0 + x1) / 2, y1, (zf + zt) / 2), white)
    # the roof of tiles; it ends behind the front
    hy = W / 2 + .10; ze = zt - .08
    def slope(s): return lambda q, t: Vector((x0 - .10 + (L + .08) * (t if s < 0 else 1 - t), cy + s * hy * (1 - q), ze + (zr - ze) * q))
    T2.tiles(slope(-1), 7, thick=.04); T2.tiles(slope(1), 7, thick=.04); ridge([(x0 - .11, cy, zr + .025), (x1 - .03, cy, zr + .025)], .036, mat('#8f4f3a', .85, noise=.2, scale=20))
    mesh([(x0 - .02, y0, zt - .02), (x0 - .02, y1, zt - .02), (x0 - .02, cy, zr - .03)], [(0, 1, 2)], white, smooth=False)
    # the front: one sheet of plaster, cut to its gable and its openings
    F0, FW, c = y0 - .12, W + .24, (W + .24) / 2; sh, pk, pr = 1.34 - zf, 2.00 - zf, .16; bz = 2.36 - zf      # shoulder, peak, half width of the bell pier, middle of its round head
    def top(u):
        d = abs(u - c)
        return bz + math.sqrt(pr * pr - d * d) if d < pr else sh + (pk - sh) * (1 - (d - pr) / (c - pr)) ** 1.25
    def cut(u, z):
        d = abs(u - c)
        if z > top(u): return True
        if d < .17 and (z < .86 or d * d + (z - .86) ** 2 < .17 ** 2): return True      # the door
        if d * d + (z - (1.50 - zf)) ** 2 < .085 ** 2: return True                         # a round opening over it
        return d < .085 and (bz - .14 < z < bz or (z >= bz and d * d + (z - bz) ** 2 < .085 ** 2))      # where the bell hangs
    for dx in (0, -.09): limewash(D.flat((x1 + dx, F0, zf), (0, 1, 0), (1, 0, 0)), FW, bz + pr + .02, cut, 6 if not dx else 15)
    yc = F0 + c
    edge = [(x1 - .045, F0 + u, zf + top(u) + .004) for u in np.linspace(.0, FW, 60)]; tube(edge, .050, white, seg=6)      # the thickness of the front, as a rounded coping
    for u in (0, FW): box(.09, .012, sh + .004, (x1 - .045, F0 + u, zf + sh / 2), white)
    tube([(x1 - .045, yc + .085 * math.cos(a), zf + bz + .085 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .020, white, seg=6)
    box(.02, .40, 1.06, (x1 - .10, yc, zf + .53), gloom()); mesh([(x1 - .10, yc + .09 * math.cos(a), 1.50 + .09 * math.sin(a)) for a in np.linspace(0, tau, 12, endpoint=False)], [tuple(range(12))], gloom(), smooth=False)
    for s in (-1, 1):      # two door leaves of upright boards, one a little open
        j = joint(None, (x1 - .03, yc + s * .17, zf + .005)); j.rotation_euler = (0, 0, R(-90 * s + (24 if s > 0 else -6)))
        for k in range(2): box(.082, .024, .84, (.043 + .084 * k, 0, .42), mat(['#6f4a2a', '#7d5632'][k], .8, noise=.25, scale=12, grain=(3, 3, .4)), j)
    bronze = mat('#b98a3c', .45, .6); loft([(0, .058, .058), (.03, .050, .050), (.075, .036, .036), (.10, .020, .020)], bronze, None, (x1 - .045, yc, zf + bz - .115), seg=10, sub=3); rod((x1 - .045, yc, zf + bz - .02), (x1 - .045, yc, zf + bz + .06), .008, gloom(), seg=5)
    steps(x1 + .20, yc, 'y', 1, .46, 2, zf)
    # by the wall: a bench, a jar of water
    box(.62, .13, .03, (-.20, y0 - .34, .23), timber(1)); box(.07, .11, .22, (-.44, y0 - .34, .11), timber()); box(.07, .11, .22, (.04, y0 - .34, .11), timber())
    pot(.34, y0 - .30, .95, '#9a4a2a')


# ------------------------------------------------------------------ scenery
def gabion(x, y, r, h, lean=(0, 0), turn=0.):
    """A wicker basket without a bottom, set on end and filled with sand."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (R(lean[0]), R(lean[1]), R(turn)); ns = 9; stake = mat('#5a4028', .9, noise=.3, scale=14); tw = [mat(c, .9, noise=.25, scale=20) for c in ('#a8874e', '#8f6f3c', '#b8975a', '#7c5e32')]
    loft([(0, r * .94, r * .94), (h, r * .97, r * .97)], mat('#4a3824', 1), j, seg=18, sub=1)
    for k in range(ns): a = tau * k / ns; rod((r * math.cos(a), r * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), h + U(.03, .09)), .016, stake, j, seg=5)
    m = int(h / .034)
    for i in range(m): z = .02 + (h - .03) * i / (m - 1); tube([((r + .016 * (-1) ** (q + i)) * math.cos(tau * q / (2 * ns) + .17), (r + .016 * (-1) ** (q + i)) * math.sin(tau * q / (2 * ns) + .17), z + U(-.004, .004)) for q in range(2 * ns)], .0165, tw[(i * 3 + int(U(0, 2))) % 4], j, closed=True, seg=5)
    ball(r * .93, mat('#d9c493', .95, noise=.2, scale=30, bump=.6), j, (0, 0, h - .03), (1, 1, .34), seg=14)


def gabions():
    sand = mat('#d2bc8a', .95, noise=.2, scale=24, bump=.5)
    for x, y, rx, ry in ((0, -.02, .58, .30), (.30, -.20, .20, .13), (-.34, .16, .22, .12)): ball(1, sand, None, (x, y, .0), (rx, ry, .035), seg=18)
    gabion(-.33, .03, .155, .50, (2, -3), 10); gabion(0, .0, .16, .54, (-2, 1), 50); gabion(.33, -.02, .155, .49, (1, 4), 90)
    ball(.07, sand, None, (.16, -.24, .01), (1.5, 1, .5), seg=10); box(.34, .05, .03, (-.12, -.30, .02), timber(1), None, (0, 0, 14))      # spilt sand, a rammer's board


def fishnets():
    bam = bamboo()
    tops = []
    for x, y, h, lx in ((-.44, .06, .98, -.03), (0, .02, 1.04, .01), (.44, .05, .96, .04)): rod((x, y, 0), (x + lx, y, h), .024, bamboo(int(h * 50)), r2=.017, seg=7); tops.append((x + lx, y, h - .03))
    mid = lambda a, b, d: tuple((Vector(a) + Vector(b)) / 2 - Vector((0, 0, d)))
    line = [tops[0], mid(tops[0], tops[1], .07), tops[1], mid(tops[1], tops[2], .08), tops[2]]; tube(line, .011, mat('#c4ae78', .95), seg=5)
    net([Vector(p) + Vector((0, -.012, -.01)) for p in line], .74, 26, 9)
    coil(.20, -.30, .12, 4); ball(.06, mat('#6f6a60', .95, noise=.3, scale=9, bump=.6), None, (-.30, -.26, .03), (1.2, 1, .7), seg=10)
    for i in range(5): ball(.026, mat('#c9a66a', .8), None, (-.52 + .05 * i, -.20 - .02 * (i % 2), .02), (1.3, 1.3, 1), seg=6)      # spare floats


SCN = dict(group='decor', size=1, side=80, colours=40)
THINGS = {'keralahouse': dict(fn=keralahouse, size=2, up=170, side=130), 'keralahouse2': dict(fn=keralahouse2, size=2, up=170, side=130),
          'ahomhall': dict(fn=ahomhall, size=4, up=230, side=200, colours=80), 'powderhouse': dict(fn=powderhouse, size=2, up=150, side=130),
          'fisherchurch': dict(fn=fisherchurch, size=2, up=190, side=130), 'gabions': dict(SCN, fn=gabions, up=70), 'fishnets': dict(SCN, fn=fishnets, up=90)}
SUFFER = ('keralahouse', 'keralahouse2', 'ahomhall', 'powderhouse')        # the chapel is never harmed
# what outlives the fire (ruin.KEEP): boxes x0, x1, y0, y1, top
KEEP = {'keralahouse': [(-1, 1, -1, 1, .30), (.3, 1.1, -1.15, -.4, .45), (-1, -.5, -1.1, -.8, .5)], 'keralahouse2': [(-1, 1, -1, 1, .30), (.3, 1.1, -1.15, -.4, .45), (-1, -.5, -1.1, -.8, .5)],
        'ahomhall': [(-2.1, 2.1, -2.1, 2.1, .47)], 'powderhouse': [(-1.1, 1.1, -1.1, 1.1, .12), (-1, 1, -1, -.6, .45), (-1, -.5, -.5, .5, .42)]}


def burns(names):
    """As tools/fireplaces.py does it, for these alone and through the lock."""
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    got = {k: FP.places(k) for k in names if k in FP.M['hurts']}
    def edit(m):
        for k, v in got.items(): m['hurts'][k]['burns'] = v
    pa.manifest(edit); print(got)


def proofs():
    """docs/figures/<name>.png: the picture as packed (two sprite pixels to one of the map), its damaged states and what is left; below, at the size of the game, beside a house, a hall and a swordsman."""
    from PIL import ImageDraw
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    Mf = FP.M; G = (98, 128, 58, 255); out = os.path.join(pa.ROOT, 'docs', 'figures'); cut = lambda f, r: (Image.open(os.path.join(SPR, f)).convert('RGBA').crop((r[0], r[1], r[0] + r[2], r[1] + r[3])), r[4], r[5])
    def whole(k): e = Mf['buildings'].get(k) or Mf['decor'][k]; return cut(e['file'], [0, 0, e['w'], e['h'], e['ax'], e['ay']])
    u = Mf['units']['swordsman']; man = cut(u['file'], u['frames'][30])
    def row(items, k, gap=14):
        """items: (image, ax, ay, tiles or 0, label); k: enlargement. All stand on one line."""
        up = max(ay for _, _, ay, _, _ in items); down = max(im.height - ay for im, _, ay, _, _ in items); W = sum(im.width for im, *_ in items) + gap * (len(items) + 1); v = Image.new('RGBA', (W, up + down + 30), G); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items:
            if n: n *= 2; d.polygon([(x + ax, up + 14 - 16 * n), (x + ax + 32 * n, up + 14), (x + ax, up + 14 + 16 * n), (x + ax - 32 * n, up + 14)], outline=(170, 190, 110, 255))
            v.alpha_composite(colours(im), (x, up + 14 - ay)); x += im.width + gap
        v = v.resize((int(v.width * k), int(v.height * k)), Image.NEAREST if k >= 1 else Image.BOX); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items: d.text((int(x * k) + 2, 2), label, fill=(240, 240, 220, 255)); x += im.width + gap
        return v
    for k, t in THINGS.items():
        if k not in Mf['buildings'] and k not in Mf.get('decor', {}): continue
        n = t.get('size', 1); top = [(*whole(k), n, k)]
        if k in Mf.get('hurts', {}):
            for i, lab in enumerate(('battered', 'broken')): a, ax, ay, _ = FP.whole(k, i); top.append((Image.fromarray(a.astype(np.uint8)), ax, ay, 0, lab))
        if k in Mf.get('falls', {}): e = Mf['falls'][k]; top.append((*cut(e['file'], e['frames'][-1]), 0, 'what is left'))
        near = ('house', 'town') if k == 'ahomhall' else ('house_a4', 'town_a4'); low = [(*whole(near[0]), 0, near[0]), (*whole(k), n, k + ', as in the game'), (*man, 0, ''), (*whole(near[1]), 0, near[1])]
        a, b = row(top, 2 if t.get('group') == 'decor' else 1), row(low, .5); v = Image.new('RGBA', (max(a.width, b.width), a.height + b.height + 6), G); v.alpha_composite(a); v.alpha_composite(b, (0, a.height + 6)); v.convert('RGB').save(os.path.join(out, k + '.png')); print('proof', k, v.size)


if __name__ == '__main__':
    if NAME == 'burns': burns(SUFFER)
    elif NAME == 'proofs': proofs()
    elif PART:
        if NAME not in SUFFER: sys.exit(NAME + ' has no damaged or fallen picture')
        import rise as Q
        Q.THINGS.update(THINGS); Q.LATE |= set('keg coil bamboos stair flap steps'.split()); Q.ROOFT |= {'cadjan'}; Q.PLAST |= {'limewash'}; sys.argv[2] = ASK if PART == '_fall' else NAME
        if PART == '_rise':      # the flag stands where the finished house has it; laterite for the raw walls of the house, wattle and poles for the others
            Q.SPEC[NAME] = dict(flag={'ahomhall': (1.86, 1.30), 'powderhouse': (1.0, .86)}.get(NAME, (.96, .84)), **({} if NAME.startswith('kerala') else dict(wall='wattle')))
            if NAME.startswith('kerala'): Q.RAW[1] = LATERITE
            Q.run_rise(); sys.exit()
        import hurt as HU, ruin
        ruin.KEEP.update(KEEP)
        if NAME in ('ahomhall', 'powderhouse'): HU.WOOD = True      # posts, mats and boards: no bricks to fall
        else: HU.RAWS[1] = LATERITE + [WHITEW, '#d9d2c0']; HU.DUST[1] = '#8a5a44'
        if PART == '_grow': import grow; grow.run_grow()
        else: HU.run_hurt()
    else: run(THINGS)
