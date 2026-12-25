"""Palms, bamboo, banana, the conifers of the hills, and everything low: ferns, bushes, saplings, tall grass, dead and fallen wood. See kit.py for how to run.

    python3 tools/blender/palms.py <outdir> palmyra_1        one finished picture; the names are at the end of this file
The big broad-leaved trees are in trees.py; bark, skeleton and leaf masses come from there. No two of a kind share a build: one stands alone, one leans,
one is a pair or a family of different ages. No foot is a claw: palms stand on a boss of thin roots, everything else goes down into grass.
"""
from kit import *
import trees as tr
from trees import NP, U, unit, at, skin, join, masses, grow, wood, leaves, twigs, litter, snakes, branching, bloom, dome, egg, table, SUNN, EYEN
from scenery import LEAVES, FRUIT, bark
Z = NP([0, 0, 1.])


class Blades:
    """Many flat pieces of leaf, gathered and made into one mesh."""
    def __init__(s): s.V, s.C = [], []
    def add(s, q, c): s.V.append(np.asarray(q, float).reshape(-1, 4, 3)); s.C.append(np.asarray(c, float).reshape(-1, 4, 3))
    def done(s, rough=.6):
        if not s.V: return
        V = np.concatenate(s.V); C = np.concatenate(s.C); k = V[:, :, 2].max(1) > .01; V, C = V[k].reshape(-1, 3), np.clip(C[k].reshape(-1, 3), 0, 1.4); V[:, 2] = np.maximum(V[:, 2], .004)
        o = mesh(V, [(i, i + 1, i + 2, i + 3) for i in range(0, len(V), 4)], mat('#ffffff', rough, vcol=True), cols=C, smooth=False); LEAVES[o.name] = None


col = lambda c: NP(lin(c)) if isinstance(c, str) else NP(c)
mix = lambda a, b, k: col(a) * (1 - k) + col(b) * k
def light(n, base=.56, sun=.52):
    """How bright a blade lies: from both faces, for the sun shines through a leaf."""
    n = np.where(n[..., 2:] < 0, -n, n); s = n @ SUNN; return base + sun * np.maximum(0, s) + .16 * np.maximum(0, -s)
def arc(p, az, el, L, bend, curl=0., n=14, power=1.25):
    """A stalk that starts at the angle el and sinks by bend (degrees) towards its end."""
    t = np.linspace(0, 1, n); e = np.radians(el - bend * t ** power); a = np.radians(az + curl * t); d = np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], 1); return np.asarray(p, float) + np.concatenate([[(0, 0, 0)], np.cumsum(d[:-1], 0) * L / (n - 1)]), d


def feather(B, p, az, el, L, leaf, n, tone, bend=80, curl=0., vee=20, hang=.35, fwd=.45, wide=.022, stalk='#9c9a4c', thick=.018, bare=.14, lit=1., thin=0., power=1.25, tip='#b4b85a'):
    """A feather leaf: two rows of leaflets on an arching stalk, each of them bent in the middle. thin: share of leaflets that are lost."""
    X, D = arc(p, az, el, L, bend, curl, 16, power); tube([tuple(x) for x in X], [thick * (1 - .85 * i / 15) for i in range(16)], mat(stalk, .7), seg=5); u = np.linspace(0, 1, 16); T = np.linspace(bare, .99, n); T = np.repeat(T, 2); s = np.tile([1., -1.], n); m = len(T)
    if thin: k = NP([rnd.random() > thin for _ in T]); T, s = T[k], s[k]; m = len(T)
    P = np.stack([np.interp(T, u, X[:, i]) for i in range(3)], 1); F = unit(np.stack([np.interp(T, u, D[:, i]) for i in range(3)], 1)); S = unit(np.cross(F, Z + 1e-4)); O = np.cross(S, F); O = np.where(O[:, 2:] < 0, -O, O); r = NP([U(.86, 1.1) for _ in range(m)])[:, None]
    w = leaf * (np.sin(np.pi * np.minimum(1, .16 + .82 * T)) ** .65)[:, None] * r; v = np.radians(vee + NP([U(-9, 9) for _ in range(m)]))[:, None]; d = unit(S * s[:, None] * np.cos(v) + O * np.sin(v) + F * fwd * (1 + T[:, None] * .8) - Z * hang * .45); d2 = unit(d - Z * hang * 1.5); b = F * wide * .5; M = P + d * w * .5; E = M + d2 * w * .55
    nr = unit(np.cross(F, d)); l1 = (light(nr) * lit * r[:, 0])[:, None]; nr = unit(np.cross(F, d2)); l2 = (light(nr) * lit * r[:, 0])[:, None]; c = col(tone); e = mix(c, tip, .35)
    B.add(np.stack([P - b * .7, P + b * .7, M + b, M - b], 1), np.stack([c * l1 * .62, c * l1 * .62, c * l1, c * l1 * 1.12], 1)); B.add(np.stack([M - b, M + b, E + b * .15, E - b * .15], 1), np.stack([c * l2 * 1.05, c * l2 * .95, e * l2 * 1.1, e * l2 * 1.1], 1)); return X


def fan(B, b, o, rad, span, n, tone, lit=1., cup=.10, flop=.05, split=.55):
    """The stiff folded fan of the palmyra: spikes that are joined up to half their length."""
    f = float(o @ EYEN)
    if f > .45: o = unit(o - EYEN * f * .72); b = b - o * rad * .55 * min(1, (f - .45) / .3)      # a fan that points at the viewer hangs over and lies across the heart of the crown: else one sees only its edge, and a dark hole
    side = np.cross(o, Z); side = unit(side) if np.linalg.norm(side) > .05 else NP([1., 0, 0]); nm = np.cross(side, o)
    for _ in range(8):      # turned by chance, but never edge on to the viewer
        a = U(-.9, .9); s_, n_ = side * math.cos(a) + nm * math.sin(a), nm * math.cos(a) - side * math.sin(a)
        if abs(n_ @ EYEN) > .5: break
    g = np.radians(np.linspace(-span, span, n))[:, None]; u = o * np.cos(g) + s_ * np.sin(g); w = s_ * np.cos(g) - o * np.sin(g); hw = rad * math.radians(span) / n; r = rad * (1 - .16 * (np.abs(g) / math.radians(span)) ** 2) * NP([U(.93, 1.06) for _ in range(n)])[:, None]
    m = b + u * r * split + n_ * cup * rad; e = b + u * r + n_ * cup * rad * .8 - Z * flop * NP([U(.3, 1.6) for _ in range(n)])[:, None]; rid = n_ * hw * .55; c = col(tone); B0 = np.repeat(b[None], n, 0)
    for sg in (-1, 1):
        nr = unit(np.cross(u, w * hw + rid * sg * -1)); l = (light(nr, .60, .50) * lit)[:, None] * NP([U(.86, 1.12) for _ in range(n)])[:, None]
        B.add(np.stack([B0, m + rid, m + w * hw * sg, B0], 1), np.stack([c * l * .84, c * l, c * l * .84, c * l * .84], 1)); B.add(np.stack([m + rid, e, e, m + w * hw * sg], 1), np.stack([c * l, c * l * 1.02, c * l * 1.02, c * l * .85], 1))


def blades(B, P, D, n, L, wide, tones, droop=.5, open_=1., mid=None, warm='#b8b04c', lit=1., jitter=.03, under=.45, vary=.16):
    """n narrow leaves from every point P, opening round its direction D. mid: centre of the crown, for the light on its outside."""
    N = len(P); rs = np.random.RandomState(rnd.randrange(1 << 30)); P = np.repeat(P, n, 0) + rs.normal(0, jitter, (N * n, 3)); D = np.repeat(unit(D), n, 0); own = np.repeat(rs.uniform(1 - vary, 1 + vary, N), n); o = unit(D + unit(rs.normal(0, 1, D.shape)) * open_ - Z * droop * rs.uniform(.4, 1.3, (N * n, 1))); l = L * rs.uniform(.65, 1.2, (N * n, 1))
    s = unit(np.cross(o, EYEN + rs.normal(0, .5, o.shape))) * l * wide * .5; m = P + o * l * .45; e = P + o * l - Z * l * droop * .3; mid = P.mean(0) if mid is None else NP(mid); out = unit((P - mid) / (np.abs(P - mid).max(0) + .05) + Z * .35); z = (P[:, 2] - P[:, 2].min()) / (np.ptp(P[:, 2]) + .01)
    k = np.asarray(lit) * own * (under + .85 * np.maximum(0, .45 + .55 * out @ SUNN) ** 1.4) * (.80 + .26 * z) * rs.uniform(.84, 1.16, N * n); T = NP([col(t) for t in tones])[rs.randint(0, len(tones), N * n)]; g = np.clip((k - .95) * .6, 0, .4)[:, None]; c = (T * (1 - g) + col(warm) * g) * k[:, None]
    B.add(np.stack([P, m - s, e, m + s], 1), np.stack([c * .7, c, c * 1.2, c], 1))


def stem(P, r, m, rings=0, ringc='#5e5344', seg=16, boss=0., rough=.06, every=1, rw=.0055):
    """Trunk of a palm along the points P, with leaf scars; boss: how far the foot swells."""
    P = NP(P); n = len(P); r = NP(r) if np.ndim(r) else np.full(n, r); v = skin(P, r, m, seg, (boss, .10, 9, 1.2) if boss else None, None, rough); o = mesh(v[0], v[1], m); d = mat(ringc, .95)
    if rings:
        s = np.linspace(0, n - 1, rings + 2)[1:-1:every]
        for x in s: i = int(x); f = x - i; j = min(i + 1, n - 1); c = P[i] * (1 - f) + P[j] * f; q = r[i] * (1 - f) + r[j] * f; D = Vector(P[j] - P[i - 1 if i else 0]).normalized(); a = D.orthogonal().normalized(); b = D.cross(a); tube([tuple(Vector(c) + (a * math.cos(g) + b * math.sin(g)) * q * 1.015) for g in (.45 * k for k in range(14))], rw * U(.8, 1.2), d, closed=True, seg=4)
    return o
def boss(r, n=40, reach=2., c=(0, 0), tone='#7f664b', up=.14):
    """The heap of thin roots on which a palm stands."""
    m = mat(tone, .95, noise=.3)
    for _ in range(n): a = U(0, 6.283); w = r * U(1.25, reach); b = a + U(-.25, .25); rod((c[0] + r * .95 * math.cos(a), c[1] + r * .95 * math.sin(a), U(.03, up)), (c[0] + w * math.cos(b), c[1] + w * math.sin(b), -.012), U(.009, .015), m, r2=.007, seg=5)
def curve(pts, n=34): q = spline([tuple(p) for p in pts], 12); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(NP(q), axis=0), axis=1))]); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, NP(q)[:, k]) for k in range(3)], 1)
def grass(n, *a, **k): tr.grass(int(n * 2.2), *a, **k)      # the foot of a palm is narrow: it needs the tufts closer
EARTH = ('#7c8a3e', '#96994a', '#667f36', '#a49a54')


# ------------------------------------------------------------------ palms
def palmyra1(base, h, lean=(0, 0), r=.115, heads=30, skirt=9, fruit=8, belly=.0, stubs=0., rad=.50, bend=(0, 0), full=1., wind=None, broken=3):
    """Borassus flabellifer: black rough column, a ball of stiff grey-green fans, dead fans hanging below."""
    x, y = base; P = curve([(x, y, -.03), (x + bend[0], y + bend[1], h * .35), (x + lean[0] * .6 + bend[0], y + lean[1] * .6 + bend[1], h * .7), (x + lean[0], y + lean[1], h)]); u = np.linspace(0, 1, len(P)); R_ = r * (.80 + .45 * np.exp(-u * 9) + belly * np.exp(-((u - .62) / .16) ** 2)); m = mat('#5f564b', .95, noise=.5, scale=15, bump=1., grain=(1, 1, 3)); stem(P, R_, m, int(h * 11), '#3b342c', boss=.35, rough=.08); boss(r, 34, 1.75, base, '#5c4c3a')
    if stubs:        # a younger tree keeps the split feet of its old leaves
        ms = [mat(c, .95) for c in ('#6d5a40', '#84704f', '#54462f')]; z = h * (1 - stubs); k = 0
        while z < h * .97: a = k * 2.39996; i = z / h * (len(P) - 1); c = NP([np.interp(i, range(len(P)), P[:, j]) for j in range(3)]); d = NP([math.cos(a), math.sin(a), 0]); q = np.interp(i, range(len(P)), R_); [rod(tuple(c + d * q * .9 + s), tuple(c + d * (q + .10) + s * 2.4 + Z * .13), .022, ms[k % 3], r2=.010, seg=5) for s in (NP([-d[1], d[0], 0]) * .018, NP([d[1], -d[0], 0]) * .018)]; z += .028; k += 1
    top = P[-1]; B = Blades(); st, od = mat('#8b9052', .75), mat('#7d6540', .9); G = ('#5e7a44', '#526c3d', '#6d8650', '#7b9160'); Dr = ('#9c8054', '#876b46', '#a88d60', '#725838')
    # The crown is laid out as the viewer sees it. Few flat half-round fans on stalks one can see, all pointing outwards from one centre, uneven in size and tilt; none lies face-on in the middle: many overlapping ones curl into a snail.
    rt = unit(np.cross(Z, EYEN)); up = np.cross(EYEN, rt); mid = top + up * .10; blow = 0 if wind is None else (1 if math.cos(R(wind - 45)) > 0 else -1); back = heads - heads // 2
    def leaf(g_, stalk, q, tone, lit, depth, span, n, stk, fl):
        o = rt * math.cos(R(g_)) + up * math.sin(R(g_)); b = mid + o * stalk + EYEN * depth; tilt = U(-32, 32); s_ = np.cross(o, EYEN); s_ = unit(s_ * math.cos(R(tilt)) + EYEN * math.sin(R(tilt))); g = np.radians(np.linspace(-span, span, n))[:, None]
        rod(tuple(top + EYEN * depth * .4), tuple(b), .017, stk, r2=.013, seg=5); u = o * np.cos(g) + s_ * np.sin(g); w = s_ * np.cos(g) - o * np.sin(g); nm_ = unit(np.cross(o, s_)); nm_ = nm_ * (1 if nm_ @ EYEN > 0 else -1); r = q * NP([U(.90, 1.05) for _ in range(n)])[:, None]; hw = q * math.radians(span) / n
        m = b + u * r * .56; e = b + u * r - Z * fl * NP([U(.3, 1.5) for _ in range(n)])[:, None]; B0 = np.repeat(b[None], n, 0); c = col(tone)
        for sg in (-1, 1):      # folded: one flank of every fold is a little darker
            l = (lit * (1.06 if sg > 0 else .86) * NP([U(.92, 1.06) for _ in range(n)]))[:, None]; rid = nm_ * hw * .3
            B.add(np.stack([B0, m + rid, m + w * hw * sg, B0], 1), np.stack([c * l * .80, c * l * .95, c * l * .90, c * l * .80], 1)); B.add(np.stack([m + rid, e, e, m + w * hw * sg], 1), np.stack([c * l * .97, c * l * 1.05, c * l * 1.05, c * l * .92], 1))
    for k in range(skirt): leaf(U(222, 318), U(.10, .24), rad * U(.62, .92), rnd.choice(Dr), U(.48, .68), U(-.12, .10), U(26, 40), 9, od, .10)      # the dead ones hang straw brown under it
    for ring, n_ in ((0, back), (1, heads - back)):      # those behind reach further out and are darker, those before are shorter
        turn = U(0, 360)
        for k in range(n_):
            g_ = (-62 + 304 * (k + .5) / n_ + U(-9, 9)) if ring == 0 else (-50 + 280 * (k + .5) / n_ + U(-12, 12)); high = math.sin(R(g_)); g_ += blow * 7 * math.cos(R(g_ - 90)); left_ = math.cos(R(g_ - 125)); torn = rnd.random() < broken * .035; q = rad * U(.60, 1.14) * (.72 if torn else 1) * (1 if ring == 0 else .86)
            leaf(g_, min(U(.20, .56), .56 if rad > .5 else .37) if ring == 0 else U(.10, .20), q, mix(rnd.choice(G), '#9c8a58', .5) if high < -.3 and rnd.random() < .5 else rnd.choice(G), (.70 if ring == 0 else .96) + .20 * left_ + U(-.09, .07), -.16 if ring == 0 else .16, U(66, 88) * full * (.7 if torn else 1), 15, st, .04)
    B.done(); nm = [mat(c, .4) for c in ('#35261a', '#4a3420', '#2c1f18')]
    for k in range(fruit): a = k * 1.1 + U(-.2, .2); q = U(.13, .21); o = ball(.062 * U(.9, 1.1), nm[k % 3], None, (top[0] + q * math.cos(a), top[1] + q * math.sin(a), top[2] - U(.06, .24)), (1, 1, .92), seg=10); FRUIT.append(o.name)
    return P


def palmyra_1(): palmyra1((0, 0), 4.2, (.10, .05), .112, 17, 9, 11, .10, rad=.52, wind=30, broken=4); grass(12, .20, .45, EARTH)
def palmyra_2():
    """A young one that still wears its leaf feet and a thick dead skirt, with a seedling beside it."""
    palmyra1((0, 0), 2.35, (-.05, .02), .15, 16, 14, 0, 0, .86, .56, wind=200, broken=2); B = Blades(); p = at(-20, .62)
    for k in range(6): a = k * 63 + U(-12, 12); el = U(38, 80); o = NP([math.cos(R(a)) * math.cos(R(el)), math.sin(R(a)) * math.cos(R(el)), math.sin(R(el))]); b = p + o * U(.18, .32); rod(tuple(p), tuple(b), .010, mat('#8b9052', .7), r2=.007, seg=5); fan(B, b, o, U(.24, .32), 75, 13, rnd.choice(('#6b8a44', '#7d9a50')), 1.05, .1)
    B.done(); grass(16, .24, .6, EARTH)
def palmyra_3():
    """Two from one field edge: a tall one the wind has bent, a shorter one with its crown half gone."""
    a, b = at(228, .30), at(40, .34); palmyra1(a[:2], 4.7, tuple(at(222, .55)[:2]), .105, 15, 5, 7, 0, 0, .48, tuple(at(222, .10)[:2]), wind=222, broken=5); palmyra1(b[:2], 3.15, tuple(at(30, .22)[:2]), .12, 12, 10, 0, .12, 0, .48); grass(9, .16, .34, EARTH, c=a[:2]); grass(9, .16, .34, EARTH, c=b[:2])


def date1(base, h, lean=(0, 0), r=.10, heads=40, L=1.0, fruit=4, cuts=0, dead=7, sway=(0, 0), stubs=True):
    """Phoenix sylvestris: trunk rough with the feet of old leaves, a dense blue-green globe of stiff feathers, hanging orange fruit; cuts: notches of the toddy tapper."""
    x, y = base; P = curve([(x, y, -.03), (x + sway[0], y + sway[1], h * .4), (x + lean[0], y + lean[1], h)]); u = np.linspace(0, 1, len(P)); R_ = r * (.95 + .35 * np.exp(-u * 10)); m = mat('#66543d', .95, noise=.45, scale=16, bump=.9); stem(P, R_, m, 0, boss=.25); boss(r, 26, 1.7, base, '#6d5539'); ms = [mat(c, .95) for c in ('#6e5a40', '#604e37', '#4f3f2c', '#79644a')]; z, k = .08, 0
    while stubs and z < h * .985:
        a = k * 2.39996 + U(-.15, .15); i = z / h * (len(P) - 1); c = NP([np.interp(i, range(len(P)), P[:, j]) for j in range(3)]); d = NP([math.cos(a), math.sin(a), 0]); q = np.interp(i, range(len(P)), R_); worn = .55 + .45 * z / h; rod(tuple(c + d * q * .8 - Z * .02), tuple(c + d * (q + .046 * worn) + Z * .085 * worn), .036, ms[k % 4], r2=.012, seg=5); z += .0165 * (r / .10); k += 1
    top = P[-1]
    for c_ in range(cuts):      # each year on the other side: the trunk goes in zigzag
        i = len(P) - 4 - c_ * 4; a = -45 + (62 if c_ % 2 else -48); d = at(a, 1); p = P[i] + d * R_[i] * 1.0; box(.13, .05, .10, tuple(p + Z * .01), mat('#c79a62', .8), rot=(0, 0, a + 90), jitter=.008)
    if cuts:
        d = at(-83, .19); p = P[-7] + d; rod(tuple(p + Z * .20 - d * .4), tuple(p + Z * .1), .006, mat('#8a6f48', .9), seg=4); ball(.070, mat('#8a5236', .85), None, tuple(p), (1, 1, .95), seg=14); rod(tuple(p + Z * .06), tuple(p + Z * .115), .042, mat('#774530', .85), r2=.052, seg=12)
    B = Blades(); G = ('#6a8a54', '#7a9a62', '#5c7c4a', '#8aa872')
    for k in range(heads + dead):
        old = k >= heads; e = U(-62, -34) if old else 86 - 112 * ((k + .5) / heads) ** .92; feather(B, top + Z * .02, k * 137.5 + U(-12, 12), e + U(-6, 6), L * U(.88, 1.1) * (.7 if old else 1 - .15 * (e > 70)), .19 if old else .215, 34, rnd.choice(('#a68a56', '#8f7448', '#b79d68')) if old else rnd.choice(G), 26 if old else 46 + U(-8, 18), U(-16, 16), 38, .12, .75, .024, '#8c8f58' if not old else '#84693f', .016, .10, (.68 if old else .80 + .30 * max(0, math.sin(R(e)))), .10 if old else 0., tip='#a6b478' if not old else '#c4ac78')
    B.done(); nut = [mat(c, .5) for c in ('#d08a30', '#c07428', '#dda244')]
    for f in range(fruit):
        d = at(-45 + (f - (fruit - 1) / 2) * 50 + U(-10, 10), 1); q = curve([top + d * .05, top + d * .22 + Z * .05, top + d * .34 - Z * .16], 8); tube([tuple(p) for p in q], .010, mat('#d09a40', .7), seg=5)
        for j in range(30): o = ball(.020, nut[j % 3], None, tuple(q[-1] + NP([U(-.075, .075), U(-.075, .075), -U(-.06, .24)])), (1, 1, 1.4), seg=6); FRUIT.append(o.name)
    return P
def datepalm_1(): date1((0, 0), 2.7, tuple(at(210, .16)[:2]), .105, 44, 1.02, 5, sway=tuple(at(30, .05)[:2])); grass(13, .18, .45, EARTH)
def datepalm_2():
    """Tapped for its sap every winter: the trunk steps left and right, the crown is cut thin, a clay pot hangs at the wound."""
    date1((0, 0), 3.35, tuple(at(48, .30)[:2]), .092, 32, .98, 0, 6, 3, tuple(at(225, .16)[:2])); grass(12, .16, .42, EARTH)
def datepalm_3():
    """A family on the river bank: the mother bent over, a middle one, a thorny young bush at the foot."""
    a, b, c = at(215, .22), at(55, .40), at(-30, .62); date1(a[:2], 1.95, tuple(at(222, .82)[:2]), .11, 36, .92, 3, sway=tuple(at(222, .24)[:2])); date1(b[:2], 1.25, tuple(at(60, .12)[:2]), .10, 28, .80, 0, dead=5); date1(c[:2], .14, (0, 0), .07, 17, .62, 0, dead=2, stubs=False); grass(16, .3, .8, EARTH)


def coconut1(base, h, lean, r=.105, heads=22, L=1.42, nuts=10, dead=2, k0=0., wind=0., curl_=20, thin=0., bow=.5):
    """Cocos nucifera: a grey ringed stem that is never quite straight, long hanging feathers, the new spear upright in the middle."""
    x, y = base; e = NP([*lean, 0.]); P = curve([(x, y, -.03), NP([x, y, h * .14]) + e * .16 * bow / .5, NP([x, y, h * .42]) + e * .55 * (.6 + .4 * bow / .5), NP([x, y, h * .74]) + e * .90, NP([x, y, h]) + e], 40); u = np.linspace(0, 1, 40); R_ = r * (.66 + .30 * np.exp(-u * 6) + .55 * np.exp(-u * 26)); m = mat('#95887a', .95, noise=.4, scale=13, bump=.6, grain=(1, 1, 3)); stem(P, R_, m, int(h * 9), '#6c6154', boss=.2); boss(r, 44, 2.1, base, '#83684c'); top = P[-1] + Z * .02; B = Blades(); G = ('#5c8234', '#6a903e', '#4f752e', '#7c9a48')
    for k in range(heads + dead):
        old = k >= heads; e_ = -58 + U(-8, 8) if old else 80 - 118 * ((k + .5) / heads) ** .95; a = k0 + k * 137.5 + U(-13, 13); away = wind * math.sin(R(a - 135))
        feather(B, top, a + away, e_ + U(-6, 6), L * U(.9, 1.1) * (.8 if e_ > 62 or old else 1), .34 if not old else .28, 44, rnd.choice(('#a88850', '#927040')) if old else mix(rnd.choice(G), '#b8b04a', .35 if e_ < -22 else 0), 22 if old else 74 + U(-12, 16) + max(0, e_) * .25, U(-curl_, curl_), 2 if e_ > 0 else -8, .62, .42, .021, '#a7a552' if not old else '#8f7040', .021, .12, (.66 if old else .78 + .34 * max(0, math.sin(R(max(e_, 0))))), thin + (.18 if old else .02), 1.15)
    rod(tuple(top), tuple(top + NP([U(-.06, .06), U(-.06, .06), .62])), .022, mat('#a5b05a', .6), r2=.004, seg=6); B.done(); mn = [mat(c, .45) for c in ('#87993a', '#b48e38', '#76892f', '#9a7a3a')]
    for k in range(nuts): a = k * .83 + U(-.2, .2); o = ball(.074 * U(.88, 1.08), mn[k % 4], None, tuple(top + NP([.16 * math.cos(a), .16 * math.sin(a), -.09 - .12 * (k % 2) - U(0, .03)])), (1, 1, 1.18), seg=10); FRUIT.append(o.name)
    return P
def coconut_1(): coconut1((0, 0), 3.95, tuple(at(226, 1.25)[:2]), .11, 23, 1.42, 11, 2, 0, 14); grass(9, .22, .45, EARTH)
def coconut_2(): coconut1((0, 0), 4.65, tuple(at(40, .22)[:2]), .10, 21, 1.30, 13, 4, 60, 0, 28, 0, .2); grass(10, .20, .42, EARTH); m = mat('#7a5c38', .9); [ball(.07, m, None, tuple(at(a, q, .05)), (1, 1, 1.15), seg=10) for a, q in ((-70, .5), (-15, .62))]
def coconut_3():
    """Two that grew away from each other for light."""
    a, b = at(205, .16), at(20, .16); coconut1(a[:2], 3.35, tuple(at(218, .78)[:2]), .10, 19, 1.24, 8, 2, 20); coconut1(b[:2], 4.3, tuple(at(44, .60)[:2]), .095, 20, 1.26, 9, 2, 95, 10); grass(12, .3, .55, EARTH)


def areca1(base, h, lean=(0, 0), r=.048, k0=0., nuts=True, L=.86, heads=9):
    """Areca catechu: thin as an arrow, white rings on green, a smooth green sleeve under few short feathers with broad ends."""
    x, y = base; P = curve([(x, y, -.03), (x + lean[0] * .3, y + lean[1] * .3, h * .5), (x + lean[0], y + lean[1], h)], 36); u = np.linspace(0, 1, 36); m = mat('#8d8b70', .8, noise=.3, scale=12); stem(P, r * (.92 + .35 * np.exp(-u * 14)), m, int(h * 13), '#d0ccb4', 12, .25, .03, rw=.0045); boss(r, 16, 2.4, base, '#7d6748', .08); sl = mat('#7f9c46', .5); top = P[-1] + Z * .34; q = curve([P[-1] - Z * .02, P[-1] + Z * .16, top], 8); v = skin(q, NP([.060, .066, .064, .058, .050, .042, .034, .026]) * r / .048, sl, 12); mesh(v[0], v[1], sl); B = Blades()
    for k in range(heads): e = 82 - 92 * (k + .5) / heads; feather(B, top - Z * .02, k0 + k * 137.5 + U(-12, 12), e + U(-6, 6), L * U(.88, 1.08), .27, 19, rnd.choice(('#587f3c', '#648c46', '#4c7236')), 84 + U(-10, 18), U(-14, 14), 16, .40, .62, .040, '#8c9c54', .015, .14, .80 + .22 * max(0, math.sin(R(e))))
    rod(tuple(top), tuple(top + Z * .40), .014, mat('#a4b85c', .6), r2=.003, seg=6); B.done(); mn = [mat(c, .5) for c in ('#e08a28', '#d0741e', '#8f9c3a')]
    if nuts:
        for f in range(3):
            d = at(-45 + (f - 1) * 80, 1); 
            for j in range(20): s = U(0, 1); o = ball(.019, mn[j % 3 if f else 2], None, tuple(P[-1] - Z * (.02 + .20 * s) + d * (.07 + .10 * s) + NP([U(-.03, .03), U(-.03, .03), 0])), (1, 1, 1.35), seg=6); FRUIT.append(o.name)
def areca_1(): areca1(at(215, .14)[:2], 3.55, at(200, .10)[:2], .050); areca1(at(35, .20)[:2], 2.5, at(60, .12)[:2], .046, 50, False); grass(12, .15, .42)
def areca_2():
    for a, q, h, l, k in ((225, .42, 3.0, .10, 0), (90, .30, 3.95, .06, 40), (30, .46, 3.4, .20, 95), (-60, .34, 2.1, .08, 150), (-10, .10, 1.2, .04, 200)): areca1(at(a, q)[:2], h, at(a + U(-30, 30), l)[:2], .046, k, h > 2.3, .78 if h > 2 else .62)
    grass(20, .2, .75)
def areca_3(): areca1((0, 0), 4.25, at(230, .34)[:2], .048, 30); B = Blades(); [feather(B, at(-30, .32, .02), k * 60 + U(-10, 10), U(50, 78), .66, .22, 14, rnd.choice(('#6a9c44', '#79a84e')), 74, 0, 14, .3, .6, .036, '#8fa652', .011) for k in range(6)]; B.done(); grass(12, .1, .5)


# ------------------------------------------------------------------ bamboo and banana
def bamboo(n=34, tall=3.3, foot=.26, spill=1.0, tones=('#8f9f46', '#a2a64e', '#74893c', '#b3a455'), greens=('#7a983f', '#87a24a', '#688437', '#98ac58'), leafy=1., snapped=0, shoots=6, side=None, from_=.30, w=.030, L=.15):
    """Bambusa: a crowd of jointed canes from one narrow foot; they rise straight and hang over at the end like plumes."""
    ms = [mat(c, .5, noise=.3, scale=14, grain=(1, 1, .4)) for c in tones]; kn = mat('#54512a', .8); B = Blades(); LP, LD = [], []
    for k in range(n):
        q = math.sqrt((k + .5) / n); a = k * 137.5 + U(-14, 14); 
        if side is not None and rnd.random() < .45: a = side + U(-50, 50)
        h = tall * (1.08 - .34 * q) * U(.80, 1.08); b = at(a, foot * q); broken = k >= n - snapped; t = np.linspace(0, 1, 15); e = np.radians(88 - 10 * q - (58 + 44 * q) * spill * U(.7, 1.2) * t ** (2.6 if not broken else 5)); d = at(a + U(-12, 12), 1); D = np.stack([d[0] * np.cos(e), d[1] * np.cos(e), np.sin(e)], 1); P = b + np.concatenate([[(0, 0, -.02)], np.cumsum(D[:-1], 0) * h / 14]); m = ms[k % 4]; r = w * U(.8, 1.15); cut = 15
        if broken: cut = rnd.randint(5, 9); P = P[:cut]; f = P[-1] + unit(at(a + 40, 1, -.35)) * h * .35; tube([tuple(P[-1]), tuple((P[-1] + f) / 2), tuple(f)], [r * .7, r * .6, r * .3], m, seg=6)
        tube([tuple(p) for p in P], [r * (1 - .78 * (i / 14) ** 1.3) for i in range(cut)], m, seg=7)
        for i in range(1, min(cut - 1, 11)): x = unit(P[i + 1] - P[i]) * .008; s = r * (1 - .78 * (i / 14) ** 1.3) * 1.25; rod(tuple(P[i] - x), tuple(P[i] + x), s, kn, seg=7)
        if broken: continue
        for i in range(int(15 * from_), 15):
            for _ in range(2 if i > 7 else 1):
                if rnd.random() < leafy * (.55 if i < 7 else .95):
                    g = U(0, 6.283); o = unit(NP([math.cos(g), math.sin(g), U(-.1, .5)]) + D[i] * .7); l = U(.10, .34) * (1 - .4 * i / 14); f = P[i] + o * l - Z * l * .15; rod(tuple(P[i]), tuple(f), .005, m, r2=.002, seg=3); LP += [P[i] + (f - P[i]) * s for s in (.45, .75, 1)]; LD += [o] * 3
    blades(B, NP(LP), NP(LD), 6, L, .17, greens, .85, .75, None, '#c4bc5c', 1.05, .025, .42); B.done(); sh = [mat(c, .8) for c in ('#a08450', '#8a6e42')]
    for k in range(shoots): p = at(-45 + U(-100, 100), foot + U(.03, .20)); h = U(.18, .62); rod(tuple(p), tuple(p + NP([U(-.03, .03), U(-.03, .03), h])), .034, sh[k % 2], r2=.006, seg=8)
def bamboo_1(): bamboo(38, 3.9, .30, 1.0, side=200); litter(60, .7, ('#b8a868', '#a08c50', '#c8b880'), .09, narrow=.22); grass(22, .22, .52, ('#7c8a3e', '#96994a', '#667f36'), h=(.06, .17))
def bamboo_2():
    """Young: thin bright canes, leaves almost from the ground."""
    bamboo(26, 2.35, .34, .72, ('#7f9f3c', '#92b04a', '#6f9038', '#a8bc5c'), ('#86ac3e', '#98ba4c', '#749a36', '#acc65e'), 1.0, 0, 9, None, .16, .019, .13); grass(16, .36, .6)
def bamboo_3():
    """After flowering the whole clump dies: straw yellow, half bare, canes snapped."""
    bamboo(30, 3.5, .28, .8, ('#b39a58', '#a08a50', '#c2ac6c', '#8c7848'), ('#b8a058', '#a48c4c', '#c8b470', '#94863f'), .42, 8, 2, 20, .4, .028, .13); litter(130, .85, ('#c0aa68', '#a89050', '#d0bc84', '#8f7a44'), .10, narrow=.22); grass(9, .36, .6, ('#b0a058', '#988a48', '#c4b46c'))


def paddle(B, p, az, el, L, wide, tone, bend=90, curl=0., torn=.5, lit=1., stalk=.18, roll=0., dead=False):
    """The great leaf of the banana: a thick rib, a wide blade the wind has torn into strips."""
    X, D = arc(p, az, el, L, bend, curl, 22, 1.4); tube([tuple(x) for x in X], [.024 * (1 - .8 * i / 21) for i in range(22)], mat('#b8c070' if not dead else '#8a6c42', .55), seg=6); m = 46; t = np.linspace(stalk, 1, m + 1); u = np.linspace(0, 1, 22); P = np.stack([np.interp(t, u, X[:, i]) for i in range(3)], 1); F = unit(np.stack([np.interp(t, u, D[:, i]) for i in range(3)], 1)); S = unit(np.cross(F, Z + 1e-4)); O = np.cross(S, F); O = np.where(O[:, 2:] < 0, -O, O); s_ = (t - stalk) / (1 - stalk); w = wide * np.sin(np.pi * np.clip(.05 + s_ * .93, 0, 1)) ** .55 * (1 - .25 * s_); c = col(tone)
    for s in (-1, 1):
        fall = U(.05, .25); shift = 0.; long = 1.
        for i in range(m):
            if rnd.random() < torn * .30: fall = U(.02, .30 + .8 * torn); shift = U(-.02, .03); long = U(.82, 1.05)
            r = R(24 + roll * s); d = S[i] * s * math.cos(r) + O[i] * math.sin(r) + F[i] * .22; d2 = unit(d - Z * fall * 2.2); a, b = P[i], P[i + 1]; g = F[i] * shift; hw = w[i] * .5 * long; hw2 = w[i + 1] * .5 * long; q1, q2 = a + d * hw * .55, b + d * hw2 * .55; e1, e2 = q1 + d2 * hw * .5 + g, q2 + d2 * hw2 * .5 + g; stripe = 1.06 if i % 2 else .94; l1 = float(light(unit(np.cross(F[i], d)), .55, .46)) * lit * stripe; l2 = float(light(unit(np.cross(F[i], d2)), .55, .46)) * lit * stripe
            B.add([a, b, q2, q1], [c * l1 * .85, c * l1 * .85, c * l1, c * l1]); ed = mix(c, '#b89a50', .30 if rnd.random() < .35 else .05); B.add([q1, q2, e2, e1], [c * l2, c * l2, ed * l2 * 1.05, ed * l2 * 1.05])
def banana1(p, h, k0=0., n=8, L=1.0, wide=.36, fruit=False, dead=4, lean=(0, 0), torn=.5):
    """A stem of rolled leaf sheaths, green, purple and dry brown at the foot."""
    p = NP([*p[:2], 0.]); P = curve([p - Z * .02, p + NP([lean[0] * .4, lean[1] * .4, h * .5]), p + NP([*lean, h])], 12); m = mat('#8f9650', .6, noise=.5, scale=9, grain=(1.6, 1.6, .25), bump=.4); r = .085 * (h / 1.1) ** .6; v = skin(P, r * np.linspace(1.15, .62, 12), m, 14, None, (4, .12, .8, 9.), .05); mesh(v[0], v[1], m); br = [mat(c, .95) for c in ('#8c6e44', '#6f5434', '#a5875a')]; top = P[-1]; B = Blades(); G = ('#64903a', '#729c44', '#578234', '#84a850')
    for k in range(9): a = U(0, 360); z = U(.05, h * .5); i = z / h * 11; c = P[int(i)]; q = c + at(a, r * 1.0); rod(tuple(q + Z * .22), tuple(q + at(a, U(.01, .06)) - Z * z * U(.3, .8)), .020, br[k % 3], r2=.008, seg=4)
    for k in range(n): e = 80 - 62 * k / max(1, n - 1); paddle(B, top - Z * .02, k0 + k * 137.5 + U(-15, 15), e + U(-6, 6), L * U(.88, 1.1), wide * U(.9, 1.08), rnd.choice(G), 82 + U(-16, 26), U(-25, 25), torn * (.25 if k < 2 else 1), .84 + .26 * max(0, math.sin(R(e))))
    for k in range(dead): paddle(B, top - Z * .10, U(0, 360), U(-52, -20), L * U(.5, .72), wide * .62, rnd.choice(('#a5854c', '#8a6c3e', '#b89a5e')), 46, U(-20, 20), .9, .74, .1, 35, True)
    rod(tuple(top), tuple(top + NP([U(-.05, .05), U(-.05, .05), .52])), .022, mat('#a8c464', .5), r2=.005, seg=6); B.done()
    if fruit:      # the bunch bends over; hands of bananas in rings, below them the dark red bud
        d = at(fruit, 1); q = curve([top, top + d * .20 + Z * .10, top + d * .36 - Z * .10, top + d * .38 - Z * .58], 16); tube([tuple(x) for x in q], .020, mat('#9aa850', .6), seg=6); ms = [mat(c, .45) for c in ('#a5b03c', '#c4b838', '#8ca038')]
        for j in range(5):
            c = q[7 + j]
            for g in range(11): a = g * .571 + j * .3; o = NP([math.cos(a), math.sin(a), 0]); s = 1 - .1 * j; x = [c + o * .02, c + o * .085 * s + Z * .015, c + o * .105 * s + Z * .085 * s]; tube([tuple(y) for y in x], [.013, .019, .008], ms[(g + j) % 3 if j < 3 else 0], seg=6)
        ball(.055, mat('#6e2438', .5), None, tuple(q[-1] - Z * .06), (1, 1, 1.75), seg=12)
def bananas_1():
    banana1(at(200, .16), 1.35, 0, 9, 1.05, .38, fruit=-60, lean=at(210, .14)[:2]); banana1(at(40, .34), .95, 60, 7, .86, .33, lean=at(40, .10)[:2]); banana1(at(-40, .50), .32, 20, 5, .52, .19, dead=0, torn=.1); grass(14, .3, .7)
def bananas_2(): banana1((0, 0), 1.75, 30, 10, 1.15, .40, fruit=-15, dead=7, lean=at(225, .20)[:2], torn=.8); banana1(at(-70, .34), .26, 0, 5, .42, .15, dead=0, torn=.05); grass(12, .2, .55)
def bananas_3():
    for a, q, h, k in ((225, .50, 1.05, 0), (130, .42, 1.45, 40), (35, .46, 1.2, 90), (-45, .42, .62, 10), (-95, .62, .28, 60)): banana1(at(a, q), h, k, 7 if h > .7 else 5, .62 + .30 * h, .20 + .13 * h, fruit=-50 if h > 1.3 else False, dead=3 if h > 1 else 0, lean=at(a, .12)[:2], torn=.5 if h > .7 else .1)
    grass(22, .3, .95)


# ------------------------------------------------------------------ the hills
def chir(h=4.7, seed_lean=(0, 0), start=.42, tiers=9, wide=1.0, r0=.13, flat=False, gap=None, bow=.0):
    """Pinus roxburghii, the chir: thick orange-grey plates of bark, a long bare bole, limbs that turn up at the ends into tufts of very long needles."""
    m = mat('#8a6650', .95, noise=.6, scale=11, bump=1., grain=(1.6, 1.6, .4)); m2 = bark('#7d5f49', .4); lx, ly = seed_lean; P = curve([(0, 0, -.03), (bow, 0, h * .3), (lx * .5, ly * .5, h * .65), (lx, ly, h * .97)], 40); u = np.linspace(0, 1, 40); rad = r0 * (1.02 - .90 * u ** 1.1); v = skin(P, rad, m, 26, (.45, .16, 5, 1.6), None, .16); mesh(v[0], v[1], m); LP, LD, parts = [], [], []; a = U(0, 360)
    pl = [mat(c, .95) for c in ('#9a7055', '#745341', '#8f6950')]
    for _ in range(75): z = U(.05, h * .55); g = -45 + U(-95, 95); i = z / h * 39; c = P[int(i)]; q = rad[int(i)]; p = c + at(g, q * .98); box(U(.025, .05), .014, U(.07, .20), tuple(p), rnd.choice(pl), rot=(U(-8, 8), U(-14, 14), g + 90), jitter=.014)
    for k in range(tiers):
        t = k / max(1, tiers - 1); z = h * (start + (.95 - start) * t); a += 41; w = wide * ((.62 + .5 * math.sin(math.pi * min(1, .25 + t * .9))) if flat else (1.02 - .72 * t))
        for j in range(rnd.randint(3, 5)):
            b = a + j * 82 + U(-22, 22)
            if gap and abs((b - gap[0] + 180) % 360 - 180) < gap[1] and t < .75: continue
            l = w * U(.62, 1.12); c = P[min(39, int(z / h * 39))] + Z * U(-.10, .10); q = curve([c, c + at(b, l * .4, .02 - .06 * (1 - t)), c + at(b + U(-12, 12), l * .78, .08), c + at(b + U(-16, 16), l, .24 + .10 * t)], 12); r = np.linspace(.032 * (1.25 - .7 * t), .008, 12); parts.append(skin(q, r, m2, 7))
            for s in (.45, .58, .70, .82, .93, 1):
                i = int(s * 11); x = q[i]; LP.append(x + Z * .03); LD.append(unit(q[min(i + 1, 11)] - q[i - 1] + Z * .9))
                if s < 1:
                    for sg in (-1, 1): e = x + at(b + sg * U(45, 75), l * U(.16, .30), U(.06, .18)); parts.append(skin(NP([x, (x + e) / 2 - Z * .01, e]), NP([.010, .008, .005]), m2, 4)); LP.append(e); LD.append(unit(e - x + Z * .8))
    LP.append(P[-1] + Z * .05); LD.append(Z); join(parts, m2); B = Blades(); P_ = NP(LP); blades(B, P_, NP(LD), 34, .22, .055, ('#5f8040', '#6f9048', '#50702f', '#7f9c54'), .22, .85, (lx * .7, ly * .7, h * .68), '#b8bc60', 1.10, .018, .40, .20); B.done(); cn = mat('#6a4a30', .9)
    for i in rnd.sample(range(len(P_)), min(16, len(P_))): ball(.034, cn, None, tuple(P_[i] - Z * .06), (1, 1, 1.4), seg=7)
    litter(120, .8, ('#a8713e', '#8f5c30', '#bd8850'), .11, narrow=.10); grass(8, .18, .5, ('#8c9448', '#a59c54', '#74803c'))
def chir_1(): chir(4.9, at(220, .18)[:2])
def chir_2(): chir(4.1, at(35, .55)[:2], .50, 7, 1.15, .15, True, (40, 60), .06)
def chir_3(): chir(2.7, (0, .03), .12, 9, .72, .075)


def deodar(h=5.0, wide=1.15, start=.10, r0=.13, tiers=15, topless=False, sparse=0., droop=.22, flat=0., tones=('#628a58', '#719a66', '#527a4c', '#86a878')):
    """Cedrus deodara: a dark spire of level shelves, the ends hanging, silver-blue where the light lies on top."""
    m = bark('#6b6054', .55); P = curve([(0, 0, -.03), (.02, 0, h * .4), (0, .02, h * .8), (.03, 0, h)], 40); u = np.linspace(0, 1, 40); rad = r0 * (1.02 - .95 * u); v = skin(P, rad, m, 24, (.6, .2, 6, 1.8), None, .14); mesh(v[0], v[1], m); parts, LP, LD, K = [], [], [], []; a = U(0, 360)
    for k in range(tiers):
        t = k / (tiers - 1); z = h * (start + (.965 - start) * t); a += 67; z += U(-.05, .05) * (1 - t); prof = (1 - t) ** .85 * (1 if t > .12 else .72 + t * 2.3); prof = prof * (1 - flat) + flat * (.85 - .35 * abs(t - .55)); w = wide * (prof + .05); n_ = max(3, int(7 - 3 * t))
        for j in range(n_):
            if rnd.random() < sparse: continue
            b = a + j * 360 / n_ + U(-16, 16); l = w * U(.68, 1.14); c = P[min(39, int(z / h * 39))]; q = curve([c, c + at(b, l * .4, .07 * (1 - t)), c + at(b, l * .8, .03), c + at(b, l, -droop * l)], 12); parts.append(skin(q, np.linspace(.026 * (1.15 - .85 * t) + .004, .005, 12), m, 6)); ns = max(3, int(l * 12))
            for i in range(ns):
                s = .22 + .78 * (i + .5) / ns; x = NP([np.interp(s * 11, range(12), q[:, d]) for d in range(3)])
                for sg in (-1, 1):
                    y = l * .36 * (1 - .72 * s) * U(.7, 1.2) + .03; e = x + at(b + sg * U(48, 68), y, -droop * y * .9); M_ = max(2, int(y / .045)); LP += [x + (e - x) * g for g in np.linspace(.15, 1, M_)]; LD += [unit(e - x + Z * .7)] * M_; K += [s] * M_
    join(parts, m); B = Blades(); LP = NP(LP); K = NP(K); blades(B, LP, NP(LD), 10, .078, .24, tones, .30, .9, (0, 0, h * .30), '#c4cc98', NP(np.repeat(.50 + .92 * K ** 1.2, 10)), .012, .55, .08)
    for i in range(3): blades(B, NP([P[-1] - Z * .05 * i]), NP([Z]), 40, .10, .10, tones, .1, .8, (0, 0, h * .3), lit=1.1)
    B.done(); cn = mat('#8a7458', .8)
    for i in rnd.sample(range(len(LP)), 14): ball(.030, cn, None, tuple(LP[i] + Z * .035), (1, 1, 1.4), seg=7)
    litter(70, .7, ('#7d6844', '#94794c', '#68563a'), .07, narrow=.2); grass(10, .18, .5, ('#6f8f4a', '#86a052', '#587a3c'))
def deodar_1(): deodar()
def deodar_2(): deodar(4.6, 1.35, .30, .17, 9, True, .25, .16, .75)      # old: flat topped, open, great level arms
def deodar_3(): deodar(2.9, .86, .05, .06, 12, False, 0, .34, 0, ('#6f9c68', '#82ae7a', '#5e8a58', '#98be8e'))


# ------------------------------------------------------------------ everything low
def ferns(spots):
    B = Blades(); G = ('#5f9038', '#70a244', '#4f7f30', '#84b050')
    for x, y, n, L in spots:
        for k in range(n): e = U(38, 78); feather(B, (x + U(-.02, .02), y + U(-.02, .02), .0), k * 137.5 + U(-15, 15), e, L * U(.8, 1.1), L * .26, 22, rnd.choice(G), U(70, 105), U(-22, 22), 10, .22, .35, L * .050, '#6d7a34', .007, .10, U(.85, 1.1), tip='#a8c860')
        blades(B, NP([(x, y, .06)]), NP([Z]), 5, L * .3, .12, ('#96bc58',), 0, .4)
    B.done()
def ferns_1(): ferns([(0, 0, 13, .62)])
def ferns_2(): ferns([(-.14, .10, 11, .50), (.22, -.10, 9, .40), (.02, -.34, 7, .28)])
def ferns_3(): ferns([(-.25, -.10, 8, .36), (.16, .18, 12, .56), (.34, -.22, 6, .26), (-.02, -.36, 5, .22)]); grass(10, .1, .5)


def shrub(lb, look, stems, tone='#7a6450', reach=.10):
    m = bark(tone); parts = []
    for c, r, f in lb:
        for _ in range(stems): b = at(U(0, 360), U(.02, reach)); b = b + NP([c[0], c[1], 0]) * .35; e = c + NP([U(-r, r), U(-r, r), U(-.3, .5) * r]) * .8; parts.append(skin(curve([b - Z * .02, b * .6 + e * .4 + Z * .04, e], 7), np.linspace(.018, .006, 7), m, 5))
    join(parts, m); P, D = [], []
    for c, r, f in lb:
        for _ in range(int(240 * (r / .3) ** 2)): d = unit(NP([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.25, 1)])); P.append(c + d * r * U(.45, 1) * (1, 1, f)); D.append(d)
    leaves(NP(P), NP(D), lb, **look); return NP(P)
def lobes_(*a): return [(NP(x[:3], float), x[3], x[4] if len(x) > 4 else .8) for x in a]
def bush_1():      # karonda: dark, round, white stars
    lb = lobes_((-.20, .10, .36, .30), (.18, .14, .42, .32), (.02, -.20, .30, .30), (.40, -.10, .22, .20), (-.42, -.12, .20, .19)); shrub(lb, dict(greens=['#4f7e34', '#5e8e3c', '#42702c'], L=.080, wide=.62, blades=5, n=1, spread=.03, warm='#98b048'), 4); bloom(lb, ('#f2ecdc', '#e8dfc8'), 11, .012); grass(12, .3, .6)
def bush_2():      # ber: loose, grey-green, arching
    lb = lobes_((-.30, .0, .55, .24, .6), (.05, .16, .78, .25, .6), (.34, .0, .56, .24, .6), (.05, -.28, .36, .24, .6), (.62, .12, .34, .17, .6), (-.58, -.06, .32, .16, .6)); P = shrub(lb, dict(greens=['#7d9c44', '#8dac52', '#6a8a3a'], L=.075, wide=.60, blades=4, n=1, spread=.05, warm='#bcbc6c', droop=.6), 5, '#6b5846', .06); bloom(lb, ('#c8882c', '#a8542a', '#b8a03c'), 5, .018, low=-.6); grass(14, .2, .7, EARTH)
def bush_3():      # oleander by the water: upright wands, long leaves, pink heads
    m = bark('#8a8068'); B = Blades(); LP, LD, tops = [], [], []; parts = []
    for k in range(17): a = k * 137.5; q = math.sqrt((k + .5) / 17); b = at(a, .12 * q); e = at(a, .16 + .52 * q, U(.75, 1.22) * (1.05 - .35 * q)); P = curve([b, b * .6 + e * .4 + Z * .12, e], 12); parts.append(skin(P, np.linspace(.015, .006, 12), m, 5)); LP += list(P[3:]); LD += [unit(P[i] - P[i - 1]) for i in range(3, 12)]; tops.append(P[-1])
    join(parts, m); blades(B, NP(LP), NP(LD), 9, .19, .17, ('#74a058', '#84b066', '#64904a'), .15, .85, (0, 0, .4), '#b8c878', 1.30, .012, .62); B.done(); fl = [mat(c, .6) for c in ('#d87888', '#e494a0', '#c85e74')]
    for t in rnd.sample(tops, 10):
        for j in range(9): ball(.020, fl[j % 3], None, tuple(t + NP([U(-.06, .06), U(-.06, .06), U(0, .06)])), (1, 1, .6), seg=6)
    grass(12, .15, .45)
def bush_4():      # dry thorn: bare twigs, few leaves, for poor ground
    lb = lobes_((-.16, .08, .42, .30, .7), (.24, .05, .36, .30, .7), (.02, -.22, .28, .26, .7)); m = bark('#8c7860', .4); parts = []; tip = []
    for c, r, f in lb:
        for _ in range(26):
            b = at(U(0, 360), U(.01, .07)); e = c + unit(NP([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.5, 1)])) * r * (1, 1, f); k = curve([b, b * .5 + e * .5 + NP([U(-.07, .07), U(-.07, .07), .08]), e], 7); parts.append(skin(k, np.linspace(.013, .003, 7), m, 4)); tip.append(e)
            for _ in range(3): i = rnd.randint(3, 6); e2 = k[i] + unit(NP([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.3, 1)])) * U(.06, .14); parts.append(skin(NP([k[i], e2]), NP([.005, .002]), m, 3)); tip.append(e2)
    join(parts, m); B = Blades(); T = NP(tip); k = NP([rnd.random() < .5 for _ in tip]); blades(B, T[k], np.tile(Z, (k.sum(), 1)), 4, .055, .5, ('#a39a58', '#8f9450', '#b8a868'), .2, 1.2); B.done(.8); grass(14, .15, .55, ('#b8a868', '#a89858', '#c8b87c'))


def sapling(h, tone, greens, L, wide, lb, stake=False, r=.022, bend=(0, 0)):
    m = bark(tone, .4); P = curve([(0, 0, -.02), (bend[0], bend[1], h * .5), (0, 0, h)], 14); parts = [skin(P, np.linspace(r, r * .35, 14), m, 8)]
    for c, q, f in lb: i = min(12, int(max(.25, (c[2] - q * .8) / h) * 13)); parts.append(skin(curve([P[i], (P[i] + c) / 2 + Z * .02, c], 6), np.linspace(r * .5, .004, 6), m, 5))
    join(parts, m); P_, D = [], []
    for c, q, f in lb:
        for _ in range(int(110 * (q / .2) ** 2)): d = unit(NP([rnd.gauss(0, 1) for _ in range(3)])); P_.append(c + d * q * U(.3, 1) * (1, 1, f)); D.append(d)
    leaves(NP(P_), NP(D), lb, greens=greens, L=L, wide=wide, blades=4, n=1, spread=.03, droop=.5)
def sapling_1(): sapling(1.25, '#8a7860', ['#7fa840', '#90b84c', '#6e9838'], .105, .55, lobes_((0, 0, 1.24, .15), (.15, .05, .95, .15), (-.16, -.03, .82, .15), (.03, -.17, .66, .13))); grass(14, .05, .35)
def sapling_2(): sapling(1.75, '#7b6a55', ['#6d9a3c', '#7daa48', '#5c8832'], .080, .5, lobes_((.04, 0, 1.72, .18, 1), (-.13, .06, 1.45, .17), (.18, -.06, 1.30, .17), (-.05, -.16, 1.12, .14)), r=.028, bend=(.06, .02)); grass(16, .05, .4)
def sapling_3():      # three seedlings of one old tree
    for x, y, h, q in ((-.24, .10, .82, .13), (.20, .16, 1.05, .15), (.08, -.26, .52, .11)):
        had = set(bpy.data.objects); sapling(h, '#8a7860', ['#88b046', '#9cc054', '#74a03c'], .10, .6, lobes_((0, 0, h, q), (q * .9, 0, h * .74, q * .8), (-q * .8, q * .4, h * .62, q * .8)), r=.016)
        for o in set(bpy.data.objects) - had: o.location.x += x; o.location.y += y
    grass(20, .1, .5)


def sheaf(n, L, foot, tones, bend=70, plume=None, per=0, wide=.030, dry=.1, c=(0, 0), lit=1.):
    """A clump of tall grass: hundreds of long blades from one foot, each its own curve; plume: colour of the flower heads."""
    B = Blades()
    for k in range(n):
        q = math.sqrt(rnd.random()); a = U(0, 360); p = at(a, foot * q) + NP([*c, 0]); P, D = arc(p, a + U(-25, 25), 88 - 26 * q + U(-6, 6), L * U(.6, 1.08), bend * U(.5, 1.4), U(-20, 20), 8, 1.8); t = col('#c0aa68') if rnd.random() < dry else col(rnd.choice(tones)); w = wide * U(.7, 1.1) * NP([.6, .9, 1, .95, .8, .6, .35, .05]); s = unit(np.cross(D, EYEN + NP([U(-.5, .5) for _ in range(3)]))) * w[:, None] * .5; g = lit * U(.8, 1.12) * (.62 + .5 * np.linspace(0, 1, 8)) * light(unit(np.cross(s, D)), .5, .55); C = t * g[:, None]
        B.add(np.stack([P[:-1] - s[:-1], P[:-1] + s[:-1], P[1:] + s[1:], P[1:] - s[1:]], 1), np.stack([C[:-1], C[:-1] * .92, C[1:] * .92, C[1:]], 1))
    st = mat('#b0a866', .7)
    for k in range(per):
        a = U(0, 360); P, D = arc(at(a, foot * U(0, .7)) + NP([*c, 0]), a, U(72, 88), L * U(1.05, 1.4), U(12, 38), 0, 9, 2.); tube([tuple(p) for p in P], [.006] * 9, st, seg=4); H_ = np.concatenate([P[6:7] * (1 - f) + P[8:9] * f for f in np.linspace(0, 1.15, 16)]); blades(B, H_, np.repeat(D[-1:], 16, 0), 11, .075 * L, .10, plume, .12, .42, lit=1.15, jitter=.006, under=.62, warm='#fff6e0')
    B.done(.75)
def tallgrass_1(): sheaf(210, .85, .17, ('#7a9840', '#8aa84a', '#6a8838', '#98b058'), 78)
def tallgrass_2(): sheaf(190, .95, .16, ('#93a050', '#a3aa5c', '#7f9044'), 66, ('#fff4dc', '#f4e8ca', '#fffaf0'), 20, .022, .25)      # kans, white after the rains
def tallgrass_3(): sheaf(150, .62, .14, ('#b8a45c', '#c8b470', '#a08e4a', '#98984e'), 84, ('#a8845a', '#94704a'), 9, .024, .5, (-.16, .05)); sheaf(90, .44, .10, ('#a8a058', '#c0ac68'), 84, None, 0, .022, .5, (.24, -.12))


def deadtree(h=3.4, r0=.14, lean=(0, 0), tone='#9a9184', arms=6, snag=False, side=0):
    """Dead for years: grey, barkless, the thin twigs long fallen; only the elbows of the limbs are left."""
    m = mat(tone, .9, noise=.5, scale=15, bump=.9, grain=(1.8, 1.8, .18)); P = curve([(0, 0, -.04), (lean[0] * .1 + .05, lean[1] * .1, h * .3), (lean[0] * .6 - .04, lean[1] * .6, h * .65), (*lean, h)], 40); u = np.linspace(0, 1, 40); rad = r0 * (1 - (.45 if snag else .85) * u); v = skin(P, rad, m, 30, (.7, .18, 5, 2.), (6, .26, 1.8, h), .10); mesh(v[0], v[1], m); parts = []
    if snag:
        for k in range(15): a = k * 24 + U(-8, 8); p = P[-1] + at(a, rad[-1] * .80); t = .06 + .40 * max(0, math.cos(R(a - 160))) ** 2 + U(0, .07); parts.append(skin(NP([p - Z * .22, p + Z * t * .5, p + Z * t + at(a, U(-.02, .05))]), NP([.034, .026, .004]), m, 5))      # broken in a storm: high on one side, low on the other
    def branch(p, a, e, l, r, depth):
        q = [NP(p)]; n = 5
        for i in range(n): a += U(-26, 26); e += U(-16, 20) - (4 if depth else 0); q.append(q[-1] + at(a, math.cos(R(e)) * l / n, math.sin(R(e)) * l / n))
        parts.append(skin(NP(q), np.linspace(r, r * (.34 if depth < 2 else .15), n + 1), m, 8 if r > .02 else 5, rough=.1))
        if depth < 2:
            for i in range(2, n + 1):
                if rnd.random() < .85: branch(q[i], a + rnd.choice((-1, 1)) * U(35, 70), e + U(-10, 35), l * U(.35, .6), r * .52, depth + 1)
    for k in range(arms): s = .42 + .55 * (k + .3) / arms; i = int(s * 39); branch(P[i], side + k * 137.5 + U(-20, 20), U(15, 50), h * U(.24, .40) * (1.2 - s * .6), rad[i] * .62, 0)
    join(parts, m); return P, rad
def deadtree_1(): deadtree(3.5, .15, at(215, .35)[:2]); grass(16, .16, .5, ('#a8a058', '#8f9448', '#bcae68')); litter(20, .7, ('#8a7a62', '#a0907a'), .12, narrow=.2)
def deadtree_2(): deadtree(1.9, .17, at(40, .15)[:2], '#87796a', 3, True, 200); grass(16, .18, .5); m = mat('#8c8073', .9, noise=.4); mesh(*skin(NP([at(100, .42, .04), at(60, .62, .07), at(38, 1.05, .05)]), NP([.050, .045, .02]), m, 9, rough=.12))


def moss_on(P, rad, n, up=.35, tones=('#6f9438', '#82a844', '#5a7e2e')):
    """Cushions of moss on the upper side of lying or leaning wood."""
    B = Blades(); Q, D = [], []
    for _ in range(n):
        i = rnd.randrange(len(P) - 1); f = rnd.random(); c = P[i] * (1 - f) + P[i + 1] * f; r = rad[i] * (1 - f) + rad[i + 1] * f; t = unit(P[i + 1] - P[i]); s = unit(np.cross(t, Z + 1e-3)); o = np.cross(s, t); o = o if o[2] > 0 else -o; a = rnd.gauss(0, .75); d = o * math.cos(a) + s * math.sin(a)
        if d[2] > up and pn(c) > -.30: Q.append(c + d * r * 1.0); D.append(d)
    blades(B, NP(Q), NP(D), 6, .035, .5, tones, 0, 1.2, NP(Q).mean(0) - Z * .3, jitter=.012); B.done(.95)
pn = lambda p: tr.pn.noise(Vector([float(x) * 3.2 for x in p]))
def shelves(P, rad, spots, a0):
    ms = [mat(c, .7) for c in ('#c89a5c', '#a87840', '#d8b47c')]
    for k, s in enumerate(spots): i = int(s * (len(P) - 1)); d = at(a0 + U(-25, 25), 1); ball(U(.05, .085), ms[k % 3], None, tuple(P[i] + d * rad[i] * 1.0), (1, 1, .28), seg=12)


def hollowtree_1():
    """An old giant broken off at twice a man's height: black hollow towards the viewer, one living branch left."""
    m = bark('#7d6b56', .6); h = 1.95; n = 26; seg = 64; r0 = .40; V = []; g = np.arange(seg) * 2 * math.pi / seg; top = NP([1.0 + .16 * math.sin(3 * a + 1) + .10 * math.sin(7 * a) + U(-.05, .05) - .22 * math.exp(-((a - R(315)) / .7) ** 2) for a in g]); q = U(0, 6)
    def shell(k, sg): return [[(r0 * k * (1 + .55 * math.exp(-(i / n * h) / .22) * (.3 + .7 * abs(math.cos(3.5 * a + 1)) ** 2)) * (1 - .30 * (i / n) ** .8) * (1 + .13 * math.sin(6 * a + q) * (1 - .5 * i / n) + .05 * math.sin(13 * a)) * math.cos(a), r0 * k * (1 + .55 * math.exp(-(i / n * h) / .22) * (.3 + .7 * abs(math.cos(3.5 * a + 1)) ** 2)) * (1 - .30 * (i / n) ** .8) * (1 + .13 * math.sin(6 * a + q) * (1 - .5 * i / n) + .05 * math.sin(13 * a)) * math.sin(a), h * i / n * top[j]) for j, a in enumerate(g)] for i in range(n + 1)]
    A, I = shell(1, 1), shell(.76, -1); V = [p for row in A for p in row]; dark = mat('#1f1610', 1); inner = mat('#5a4430', 1, noise=.6, scale=9)
    gone = lambda i, j: abs((math.degrees(g[j]) - 312 + 180) % 360 - 180) < 27 * math.sin(math.pi * min(1, .20 + (i / n) / .52)) ** .7 and i / n < .42
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n) for j in range(seg) if not gone(i, j)]; mesh(V, F, m); V2 = [p for row in I for p in row]; mesh(V2, [tuple(reversed((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))) for i in range(n) for j in range(seg) if not gone(i, j)], inner); k = n * seg; both = V[k:] + V2[k:]; mesh(both, [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)], mat('#a08a68', .9, noise=.4)); mesh([(p[0] * .97, p[1] * .97, p[2]) for p in V2[:seg]] + [(0, 0, .02)], [(j, (j + 1) % seg, seg) for j in range(seg)], dark)
    rim = [((i, j), V[i * seg + j], V2[i * seg + j]) for i in range(n) for j in range(seg) if gone(i, j) != gone(i, (j + 1) % seg)]; [rod(a, b, .017, m, r2=.017, seg=5) for _, a, b in rim]; tube([tuple(a) for (_, a, _) in sorted(rim, key=lambda q: math.atan2(q[1][2] - .32, (q[1][0] + q[1][1])))], .022, m, closed=False, seg=6) if rim else None
    p = NP([-.22, -.10, 1.45]); lb = lobes_((-.62, -.30, 2.05, .30), (-.95, -.42, 1.88, .26), (-.55, -.02, 2.32, .24), (-.98, -.16, 2.18, .22)); P, par, n0 = grow([[tuple(p), (-.45, -.22, 1.68), (-.68, -.30, 1.88)]], lb, step=.08, kill=.15, first=0.); rad, kids = wood(P, par, n0, .060, m, flare=None); x, d = twigs(P, par, rad, lb, .014, 1.12, n0); leaves(x, d, lb, ['#6a9438', '#7aa444', '#5a8230'], L=.085, wide=.6, blades=5, n=3)
    C = NP([(0, 0, .1), (0, 0, 1.9)]); snakes(m, 7, r0 * 1.2, .8, .06); shelves(NP([(0, 0, z) for z in np.linspace(0, 1.9, 20)]), np.linspace(.44, .30, 20), (.42, .5, .57), -88); grass(34, .48, .85); ferns([(*at(-88, .66)[:2], 7, .26), (*at(20, .62)[:2], 6, .24)])
def fallen(L=2.6, r=.17, az=20, plate=True, moss=2600, tone='#6f6250', arms=3):
    """A trunk that fell long ago: root plate in the air, moss on its back, ferns in its shade."""
    m = bark(tone, .6); d = at(az, 1); a = -d * L * .46 + Z * r * 1.15; b = d * L * .54 + Z * r * .55; P = curve([a, (a + b) / 2 + Z * .02 + at(az + 90, .06), b], 30); rad = np.linspace(r * 1.12, r * .62, 30); v = skin(P, rad, m, 26, None, (7, .20, .6, 9.), .14); mesh(v[0], v[1], m); e = P[-1]; mesh(*skin(NP([e - d * .02, e + d * .015]), NP([rad[-1] * .97, rad[-1] * .93]), mat('#b39468', .9, noise=.4), 22))
    if plate:
        parts = []; c = P[0]; s = at(az + 90, 1)
        for k in range(26): g = k * 13.8 + U(-12, 12); o = s * math.cos(R(g)) + Z * math.sin(R(g)); l = r * rnd.choice((U(1.2, 1.7), U(1.5, 2.1), U(2.2, 3.0))); q = curve([c + o * r * .4, c + o * l * .5 - d * U(.02, .10), c + o * l - d * U(-.05, .22)], 7); q[:, 2] = np.maximum(q[:, 2], -.02); parts.append(skin(q, np.linspace(r * .30, .008, 7), m, 6, rough=.15))
        join(parts, m); ball(r * 1.15, mat('#6b5138', 1, noise=.5, scale=8, bump=1), None, tuple(c - d * .02), (.5, 1.05, 1.1), rot=(0, 0, az), seg=18)
    parts = []
    for k in range(arms): i = 10 + k * 6; g = az + rnd.choice((-1, 1)) * U(50, 90); q = curve([P[i], P[i] + at(g, .20, .18), P[i] + at(g + 15, U(.30, .55), U(.22, .48))], 7); parts.append(skin(q[:5], np.linspace(rad[i] * .50, rad[i] * .34, 5), m, 9, rough=.16)); e = q[4]; parts.append(skin(NP([e, e + at(g + 60, .07, .10), e + at(g + 80, .20, .16)]), NP([rad[i] * .20, .014, .004]), m, 5))
    if parts: join(parts, m)
    moss_on(P, rad, moss); shelves(P, rad, (.35, .42, .62), az - 90 if math.sin(R(az - 90) + R(45)) else az + 90)
    for k in range(3): i = rnd.randint(4, 26); q = P[i] + at(-45 + U(-30, 30), rad[i] + .10); ferns([(q[0], q[1], 7, U(.20, .30))])
    for k in range(5): i = rnd.randint(0, 29); grass(5, .02, .16, c=(P[i] + at(-45, rad[i] * 1.1))[:2])
def fallentree_1(): fallen(2.7, .18, 25)
def fallentree_2(): fallen(1.9, .13, 118, False, 1900, '#7b6c58', 1)


def climber(h=3.6, r0=.14, tone='#75665a', cover=.75, liana=True, crown=True, greens=('#4f8434', '#5f963e', '#42742c')):
    """A trunk that climbers have taken: heart leaves up the bark, ropes of liana hanging from the limbs."""
    m = bark(tone, .5); t = [(0, 0, -.03), (.05, -.02, h * .3), (-.02, .02, h * .55), (.05, 0, h * .72)]; lb = masses(15, h * .62, h * .98, 1.05, .38, dome, flat=.7, gap=.85)
    P, par, rad, kids, n0 = branching(t, lb, r0, m, dict(greens=['#648a38', '#749a44', '#557a30'], L=.085, wide=.5, blades=5, n=2, droop=.5), flare=(.5, .16, 5, 2), first=h * .5)
    Q, D = [], []; T = [p for p in P[:n0]]; H = h * .72 * cover
    for _ in range(620):
        z = H * rnd.random() ** .8; i = min(range(len(T)), key=lambda k: abs(T[k][2] - z)); a = U(0, 360)
        if math.sin(R(a) * 2 + z * 3) + U(-.6, .6) < -.35: continue
        d = at(a, 1); Q.append(T[i] + d * (r0 * (1.02 - .4 * z / h) + U(.02, .06)) + Z * (z - T[i][2])); D.append(unit(d + Z * .3))
    Q = NP(Q); LB = [(NP([T[min(range(len(T)), key=lambda k: abs(T[k][2] - z))][0], 0, z]), .26, 1.) for z in np.arange(.1, H + .2, .26)]; leaves(Q, NP(D), LB, greens=list(greens), L=.125, wide=.85, blades=2, n=1, droop=.8, spread=.02, heart=True, warm='#a8c050', shadow=.2)
    parts = []; hm = bark('#8a7450', .4)
    for k in range(3): a0 = k * 120; parts.append(skin(NP([T[min(len(T) - 1, int(s * (len(T) - 1)))] + at(a0 + s * 300, r0 * (1.12 - .35 * s)) for s in np.linspace(0, .95, 24)]), np.full(24, .017), hm, 6))
    if liana:
        ends = [P[i] for i in range(n0, len(P)) if .015 < rad[i] < .07 and np.linalg.norm(P[i][:2]) > .28]; rnd.shuffle(ends)
        for p in ends[:7]:
            z = U(.05, 1.1); f = NP([p[0] + U(-.15, .15), p[1] + U(-.15, .15), z]); parts.append(skin(curve([p, (p + f) / 2 + NP([U(-.12, .12), U(-.12, .12), 0]), f], 12), np.full(12, .012), hm, 5))
        if len(ends) > 9: p, f = ends[7], ends[8]; parts.append(skin(curve([p, (p + f) / 2 - Z * .75, f], 14), np.full(14, .015), hm, 5))
    join(parts, hm); snakes(m, 5, r0 * 1.1, .55, .04); grass(18, .18, .5); ferns([(*at(-70, .34)[:2], 7, .26)])
def climber_1(): climber()
def climber_2():      # a dead pole that only the climber keeps green
    m = mat('#8f8475', .9, noise=.5, scale=15, bump=.8, grain=(1.8, 1.8, .2)); h = 2.3; P = curve([(0, 0, -.03), (.04, 0, h * .5), at(215, .16, h)], 30); mesh(*skin(P, np.linspace(.13, .075, 30), m, 22, (.5, .15, 5, 2), None, .12)); lb = [(P[i] + at(U(0, 360), .06), U(.17, .27), 1.0) for i in range(4, 30, 3)] + [(P[-1] + NP([U(-.18, .18), U(-.18, .18), U(0, .14)]), .24, .8) for _ in range(4)]; Q, D = [], []
    for c, r, f in lb:
        for _ in range(int(95 * (r / .22) ** 2)): d = unit(NP([rnd.gauss(0, 1) for _ in range(3)])); Q.append(c + d * r * U(.5, 1)); D.append(d)
    leaves(NP(Q), NP(D), lb, ['#5c923a', '#6ea446', '#4c7e30'], L=.105, wide=.85, blades=3, n=1, droop=.8, heart=True); bloom(lb, ('#8a78c0', '#a294d0', '#7564ac'), 6, .024)
    for k in range(9): a = U(0, 360); p = P[-1] + at(a, .22, -.05); parts = skin(curve([p, p + at(a, .10, -.25), p + at(a, .06, -U(.5, 1.0))], 10), np.full(10, .007), bark('#7a8a48', .3), 4); mesh(*parts); Q = parts[0][::7]; leaves(Q, np.tile(-Z, (len(Q), 1)), lb, ['#6ea446', '#5c923a'], L=.08, wide=.85, blades=2, n=1, heart=True, spread=.02)
    grass(18, .16, .5)


# ------------------------------------------------------------------ all by name
N_ = dict(node=True, colours=64); LOW = dict(node=True, colours=56)      # js/trees.js says what can be walked through
def small(fn, k):
    """The same model k times as large: soldiers must be seen above whatever grows low."""
    def go():
        fn(); bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type == 'MESH' and not o.parent: o.matrix_world = Matrix.Scale(k, 4) @ o.matrix_world
        bpy.context.view_layer.update()
    return go
SHRINK = dict(bush=.66, ferns=.75, tallgrass=.62)
SIZES = dict(palmyra=(262, 350), datepalm=(230, 310), coconut=(290, 390), areca=(250, 330), bamboo=(230, 300), bananas=(150, 240), chir=(270, 350), deodar=(270, 350), sapling=(120, 130), deadtree=(215, 250), hollowtree=(170, 250), climber=(225, 240), fallentree=(110, 260))
UP_ = {'datepalm_3': (175, 270), 'deodar_3': (180, 200), 'chir_3': (170, 190), 'bamboo_2': (170, 240), 'deadtree_2': (150, 200)}; SEED = {}
KINDS = {}
for n_, f_ in list(globals().items()):
    k_ = n_.split('_')
    if len(k_) == 2 and k_[1].isdigit() and callable(f_) and k_[0] != 'tree':
        if k_[0] in SIZES: u_, s_ = UP_.get(n_, SIZES[k_[0]]); KINDS[n_] = dict(N_, fn=f_, up=u_, side=s_, seed=SEED.get(n_, 7 + int(k_[1])))
        else: KINDS[n_] = dict(LOW, fn=small(f_, SHRINK.get(k_[0], 1)), up=110, side=170, seed=SEED.get(n_, 7 + int(k_[1])))


# ------------------------------------------------------------------ the last step: as the game gets them
# The ground of the game is browner and duller than a lawn. (light, strength of colour) of the leaves, measured against the older trees: there greens have a strength of about .5 and a light of 65 to 105.
CALM = dict(bananas=(.74, .92), ferns=(.66, .90), areca=(.84, .93), coconut=(.88, .93), palmyra=(.80, 1.22), datepalm=(.92, 1.05), sapling=(.88, .92), bamboo=(.92, .86), chir=(1.28, .92), tallgrass=(1.05, .86), climber=(1.08, 1.), bush=(1., .95), deodar=(1., 1.05), hollowtree=(.92, .95), fallentree=(.95, .85))
STAY = ('ferns', 'bush', 'tallgrass', 'sapling', 'fallentree')      # small enough: all others are shrunk as the trees of trees.py are


def fit(n): return 1 if n.split('_')[0] in STAY else tr.FIT
def settled(rgb, n, solid):
    """The last colour step; the same for a whole plant and for its felling sheet. Only leaves change, not bark, fruit and dry leaves."""
    x = rgb.astype(np.float32); light_, strong = CALM.get(n.split('_')[0], (1, 1)); leaf = np.clip((x[..., 1] - x[..., 0] * .96) / 8, 0, 1) * np.clip((x[..., 1] - x[..., 2]) / 8, 0, 1)
    y = x * light_; m = (y @ NP([.3, .59, .11]))[..., None]; y = m + (y - m) * strong; w = (leaf * solid)[..., None]; return np.clip(x * (1 - w) + y * w, 0, 255)
def finish(j):
    """Name, group, entry and picture of a finished plant."""
    d = json.load(open(j)); n = os.path.basename(j)[:-5]; e = dict(d['entry']); a = np.array(Image.open(j[:-4] + 'png').convert('RGBA')); s = a[..., 3] == 255; a[s, :3] = np.round(settled(a[..., :3], n, s))[s]
    if fit(n) != 1: a, e['ax'], e['ay'] = tr.fitted(a, e['ax'], e['ay'], fit(n)); e['h'], e['w'] = a.shape[:2]; a = tr.few(a)
    return n, 'nodes', e, Image.fromarray(a)
def install():
    from kit import manifest, plant_file
    done = []
    def edit(m):
        got = []
        for n in KINDS:
            j = os.path.join(OUT, n + '.json')
            if os.path.exists(j): got.append(finish(j))
        names = [plant_file(m, g, n) for n, g, _, _ in got]      # every name is looked at before the first file is written
        for (n, g, e, im), f in zip(got, names): e['file'] = f; save_png(im, os.path.join(SPR, f)); m.setdefault(g, {})[n] = e; done.append(n)
    manifest(edit); print('installed', len(done), 'missing', [n for n in KINDS if n not in done])


if __name__ == '__main__': install() if WHAT == 'install' else run(KINDS)
