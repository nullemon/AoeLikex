"""Indian campaign tents and what stands among them. See kit.py for how to run.

Buildings (tents): tentsmall (a soldiers' ridge tent, 2 tiles), tentmess (long mess tent with its near side open, 2), tentlord (a commander's
tent with awning and carpet, 3). Scenery (decor): horseline (ropes and feed bags, no horses), cookplace (clay stoves), armsrack (spears, shields).
Each in two weathers of cloth: _white (white-grey) and _ochre. The owner's colour is only on the borders and the pennant, which carry no sign.
No people, no flames (the game adds them), no signs of any faith. The shapes are ours."""
from kit import *
import bpy, core, camp as CP
from horse import Kit, CLOTH, METAL
C, TEAMC, sheet, worn, peg, WOOD, ROPE, IRON, CLAY, GILT, fbm, soft = CP.C, CP.TEAMC, CP.sheet, CP.worn, CP.peg, CP.WOOD, CP.ROPE, CP.IRON, CP.CLAY, CP.GILT, CP.fbm, CP.soft
PI2 = 2 * math.pi; R = math.radians

OCHRE = WHAT.endswith('_ochre')
BODY = C('#806442') if OCHRE else C('#8b897f')
if OCHRE and WHAT.startswith('tentcourt'): BODY = C('#756049')
PATCH = C('#6e5a41') if OCHRE else C('#77725f')
INSIDE, MATT, RED, DARKRED, CREAM = C('#2a1a12'), C('#8a6c3e'), C('#7c251c'), C('#4a1712'), C('#c2b08a')

# ------------------------------------------------------------------ how a tent suffers and falls
# NOW is None (sound), ('hurt', 1 battered | 2 broken) or ('fall', 0..4; the last is what stays lying). Every sheet, pole and rope of the tent
# is built through sheet(), rod() and ball() below, which bend it to that state; what lies low on the ground stays as it was.
NOW = None
MIRROR = __import__('walls').mirrored
K_FALL = (.20, .46, .72, .92, 1.0)
WOUNDS = dict(tentsmall=((.22, -.36, .50), (-.34, -.26, .66), (.62, -.10, .40)), tentsmall2=((-.20, -.34, .52), (.34, -.24, .68), (-.62, -.10, .40)),
              tentmess=((.36, -.14, .90), (-.48, .00, 1.02), (.92, .10, .55)), tentlord=((.46, -.02, .96), (-.34, .02, 1.16), (.92, .46, .42)))
KIND = WHAT.split('_')[0]
SCALE = 3.1 if KIND == 'tentcourt' else 1.      # how much wider than a small tent
WOUNDS['tentcourt'] = ((.95, 1.35, 2.55), (-.60, 1.40, 3.15), (.90, -.50, 1.50), (-1.00, -.45, 1.48), (.10, 1.30, 2.10))
_sheet, _rod, _ball = CP.sheet, rod, ball


def falls_by(x, y):
    """How far the tent has come down at (x, y): 0 standing, 1 flat. The near end (+x) goes first."""
    if NOW is None: return 0.
    if NOW[0] == 'rise': return dict(((2, .48), (3, .0), (4, .0), (1, 1.)))[NOW[1]]
    what, k = NOW
    x, y = x / SCALE, y / SCALE
    if what == 'hurt':
        if k == 1: return .17 * math.exp(-((x - .35) / .40) ** 2 - ((y + .25) / .55) ** 2)
        return .06 + .52 * soft((x + .15) / .85)
    K = K_FALL[k]; return max(0., min(1., K * 1.32 - .34 * (1 - K) - .30 * (1 - K) * soft(.5 - x / 1.2)))


def down(p, add=0., cloth=False):
    """A point of the standing tent, where it is now."""
    x, y, z = p
    if NOW is None or (z < .04 and not cloth): return Vector((x, y, z))
    c = falls_by(x, y); last = NOW == ('fall', 4)
    flat = .030 * SCALE + .050 * max(0., fbm(x * 3.3, y * 3.3, 3.)) + .070 * max(0., math.sin(x * 9 + y * 13)) * min(1., z * 2) + add
    zz = z * (1 - c) + flat * c + .10 * c * (1 - c) * (1 + math.sin(x * 11) * math.cos(y * 9))
    spread = c * min(1., z); xx, yy = x * (1 + .12 * spread), .2 + (y - .2) * (1 + .22 * spread)
    if last: xx, yy = x * .80 + .05 * math.sin(y * 9), .2 + (y - .2) * .78 + .05 * math.sin(x * 11)
    return Vector((xx, yy, max(.008, zz)))


def harm(p, col):
    """Tears, frayed edges and scorching."""
    if NOW is None or p[2] < .04: return col
    what, k = NOW
    if what == 'rise': return col
    n = 2 if what == 'hurt' and k == 1 else len(WOUNDS[KIND]); r = (.13 if (what, k) == ('hurt', 1) else .21) * (1.7 if KIND == 'tentcourt' else 1)
    for i, w in enumerate(WOUNDS[KIND][:n]):
        d = math.dist(p, w) / r + .55 * fbm(p[0] * 9, p[1] * 9 + p[2] * 7, i)
        if d < .80: return INSIDE * (1.0 + .4 * fbm(p[0] * 20, p[2] * 20, 1))
        if d < 1.05: return col * .50
        if d < 1.9 and (what, k) != ('hurt', 1): col = col * (.45 + .55 * soft((d - 1.05) / .85))
    if what == 'fall' and k >= 1: col = col * (1 - .45 * soft(fbm(p[0] * 2.6, p[1] * 2.6 + p[2], 21) * 1.6))
    return col


LAYER = [0]


def sheet(f, c, nu, nv, parent=None, closed=False, look=CLOTH):
    if NOW is None: return _sheet(f, c, nu, nv, parent, closed, look)
    LAYER[0] += 1; add = .0022 * (LAYER[0] % 12)
    up = max(f(i / 4, j / 4)[2] for i in range(5) for j in range(5)) > .05      # a mat or carpet lies still
    return _sheet(lambda u, v: down(f(u, v), add, up), lambda u, v: harm(f(u, v), c(u, v)), nu, max(nv, 36), parent, closed, look)


def rod(a, b, r, m, parent=None, r2=None, seg=10):
    a, b = Vector(a), Vector(b)
    if NOW is None or NOW[0] == 'rise' or parent is not None or max(a.z, b.z) < .30: return _rod(a, b, r, m, parent, r2, seg)
    what, k = NOW; flat = math.hypot(b.x - a.x, b.y - a.y); upright = flat < .25 and abs(b.z - a.z) > .28
    mid = (a + b) / 2; c = falls_by(mid.x, mid.y)
    if r <= .009:      # a stay rope: it lies slack once its end of the tent gives way
        if a.z < b.z: a, b = b, a
        if c > .22: a = Vector((a.x + (b.x - a.x) * .25, a.y + (b.y - a.y) * .25, .012))
        return _rod(a, b, r, m, parent, r2, seg)
    if upright and min(a.z, b.z) < .2:      # a pole, a lance, a lamp stand
        if a.z > b.z: a, b = b, a
        L = (b - a).length; g = math.sin(a.x * 37.1 + a.y * 17.3) * PI2; d = (Vector((-a.x, -a.y, 0)) if (b - a).length > 1.2 else Vector((math.cos(g), math.sin(g) - .6, 0))).normalized()      # a long staff falls inward
        if what == 'fall':
            t = R(89) * min(1., c * 1.15) ** 1.6; top = a + d * (L * math.sin(t)) + Vector((0, 0, max(.03, L * math.cos(t)))); return _rod(Vector((a.x, a.y, .02)), top, r, m, parent, r2, seg)
        if k == 2 and a.x > .2 and L > .5:      # broken: a splintered stub, and the upper piece hanging from it
            q = a + (b - a) * .48; _rod(a, q, r, m, parent, r * .5, seg); e = q + Vector((d.x * L * .38, d.y * L * .38, -L * .20)); return _rod(q + Vector((0, 0, .04)), e, r * .9, m, parent, r2, seg)
        return _rod(a, b, r, m, parent, r2, seg)
    if upright:      # the short top of a pole over the roof: it goes down with the cloth
        off = down(a) - a; return _rod(a + off, b + off, r, m, parent, r2, seg)
    n = 8; P = [down(a.lerp(b, i / n), .03) for i in range(n + 1)]
    for i in range(n): _rod(P[i], P[i + 1], r, m, parent, r2, seg)


def ball(r, m, parent=None, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), seg=16):
    if NOW is not None and NOW[0] != 'rise' and parent is None and loc[2] > .45:
        if NOW[0] == 'fall' or (NOW[1] == 2 and loc[0] > .2): return
        loc = tuple(down(loc))
    return _ball(r, m, parent, loc, sc, rot, seg)


CP.rod = rod


def litter():
    """What the fight leaves round the tent."""
    if NOW is None: return
    what, k = NOW; q = pa.random.Random(17 + len(KIND)); wide = dict(tentlord=1.3, tentcourt=2.6).get(KIND, 1.)
    spot = lambda: (q.uniform(-.8, 1.0) * wide, q.uniform(-.95, -.55) * wide + (.2 if KIND == 'tentlord' else 0))
    for i in range(3 if (what, k) == ('hurt', 1) else 8):      # torn pieces
        x, y = spot(); g = q.uniform(0, PI2); w = q.uniform(.07, .15)
        _sheet(lambda u, v: (x + w * (u - .5) * math.cos(g) - w * .6 * (v - .5) * math.sin(g), y + w * (u - .5) * math.sin(g) + w * .6 * (v - .5) * math.cos(g), .012 + .02 * math.sin(u * 5) * v), lambda u, v: worn(BODY, u * 3, v * 3, .5, i) * .8, 8, 6)
    if what == 'hurt' and k == 1: return
    for i in range(3):      # snapped wood
        x, y = spot(); g = q.uniform(0, PI2); _rod((x, y, .025), (x + .26 * math.cos(g), y + .26 * math.sin(g), .03), .018, WOOD(), None, .006, 7)
    if what == 'fall':      # the pennant lies where it fell
        x, y = .74 * wide, -.66 * wide; _rod((x - .1, y - .06, .03), (x + .42, y + .10, .03), .011, WOOD(), None, .009, 7)
        _sheet(lambda u, v: (x + .42 - .06 * v + .30 * u, y + .10 - .17 * (v * (1 - u) + .5 * u) + .02 * math.sin(u * 8), .018), lambda u, v: TEAMC, 14, 5)
        n = (0, 0, 9, 7, 3)[k]
        for i in range(n):      # embers in the black
            x, y = q.uniform(-.7, .8) * SCALE, q.uniform(-.35, .55) * SCALE; z = down((x, y, .22)).z + .012
            _ball(q.uniform(.035, .055), mat('#1d1410', 1, noise=.6, scale=30), None, (x, y, z - .012), (1.4, 1.1, .22), seg=10)
            _ball(q.uniform(.014, .026), mat(q.choice(('#ff8a1e', '#ffb53c', '#e8531a')), .5), None, (x + .02, y - .01, z), seg=8)
        if k >= 3:
            for x, y in ((-.55, .10), (.30, .35), (.55, -.20)): hay(x, y, .24 if k == 4 else .17)
        if k == 4:      # folded and rolled cloth, the poles laid across it, a broken pot
            for x, y, g, L in ((-.34, -.12, (1, .25), .60), (.28, .48, (1, -.2), .52), (.46, -.02, (.3, 1), .40)):
                v = Vector((g[0], g[1], 0)).normalized() * L / 2; o = Vector((x, y, .17)); _rod(o - v, o + v, .082, mat('#806442' if OCHRE else '#a7a398', .95, noise=.35, scale=14, bump=.4), None, None, 14)
                for e in (-.55, .55): w = o + v * e; _rod(w - v * .05, w + v * .05, .089, ROPE(), None, None, 14)
            for a, b in (((-.75, -.30), (.55, .45)), ((-.62, .50), (.70, -.28))): _rod((a[0], a[1], .25), (b[0], b[1], .27), .022, WOOD(), None, .018, 8)
            for i in range(5): x, y = .72 + q.uniform(-.14, .14), -.36 + q.uniform(-.12, .12); _ball(q.uniform(.035, .065), CLAY(i), None, (x, y, .015), (1, .8, .32), seg=7)


def smoke_points():
    """Where the game sets its smoke and fire on a hurt tent: map pixels from the foot."""
    global NOW
    out = []
    for k in (1, 2):
        NOW = ('hurt', k); out.append([[round(32 * (p.x + p.y)), round(16 * (p.x - p.y) - 39.2 * p.z)] for p in (down(w) for w in WOUNDS[KIND][:2])])
    NOW = None; return out


def states(t, what):
    """STATE=hurt or fall: the pictures of that state in one sheet <name>_<what>.png with its manifest entry."""
    global NOW
    n = t.get('size', 1); W = int(n * 64 + t.get('side', 90)) + 40; W += W % 2; up = t.get('up', 150); H = int(up + n * 16 + 56); H += H % 2; W, H, AX, AY = fit(W, H, W // 2 - 14, int(up)); frames = []
    for k in dict(hurt=(1, 2), fall=range(5), rise=(1, 2, 3, 4))[what]:
        NOW = (what, k); LAYER[0] = 0; pa.rnd.seed(t.get('seed', 4)); g = scene(W, H, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
        t['fn']()
        if what != 'rise': (MIRROR(litter) if KIND == 'tentsmall2' else litter)()
        rgb, cov, sh = render_layers(g, W, H); rgb, solid = crisp(rgb, cov); frames.append((rgb, solid, sh))
    pal = palette_of([f[:2] for f in frames], t.get('colours', 112)); x = y = row = 0; pos, ims = [], []
    for f in frames:
        im = sprite(*f, pal); b = im.getchannel('A').getbbox()
        if b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H: print('CLIPPED', what, b, 'of', (W, H))
        im = im.crop(b)
        if x + im.width > 2048: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row))
    for p, im in zip(pos, ims): a.paste(im, p[:2])
    nm = WHAT + '_' + what; save_png(a, os.path.join(OUT, nm + '.png')); entry = {'file': nm + '.png', 'pixel': DENS, 'frames': pos}
    if what == 'hurt': entry['fires'] = smoke_points()
    json.dump({'group': what + 's', 'entry': entry}, open(os.path.join(OUT, nm + '.json'), 'w'))
    v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(colours(a)); v.convert('RGB').save(os.path.join(OUT, nm + '_view.png')); print('done', nm, a.size)
    if os.path.exists(TMP): os.remove(TMP)


def cloth(u, v, low=0., seed=0., w=.17, sun=0.):
    """A width of tent cloth: seams every w, weathered. sun: 1 at the ridge; dyed cloth bleaches there and is dirtier at the hem."""
    c = worn(BODY, u * 1.1, v, low, seed)
    if OCHRE: c = c.lerp(C('#a59a84' if WHAT.startswith('tentcourt') else '#b7a580'), max(0., min(1., .60 * sun + .12 * fbm(u * 3, v * 3, seed + 8)))) * (1 - .30 * low)
    return c * .66 if (u / w) % 1 < .07 else c


def pole(x, y, h, r=.022, knob=True):
    rod((x, y, 0), (x, y, h), r, WOOD(), r2=r * .8, seg=8)
    if knob: ball(r * 1.7, GILT(), None, (x, y, h + r), seg=10)


def pennant(x, y, z, L=.34, h=.17):
    """A plain forked pennant of the owner's colour on a thin staff."""
    if NOW is not None and NOW != ('hurt', 1): return      # it has come down (litter)
    if NOW is not None: L *= .6
    rod((x, y, z - .30), (x, y, z + h), .011, WOOD(), r2=.009, seg=7); ball(.022, GILT(), None, (x, y, z + h + .012), seg=8)
    sheet(lambda u, v: (x + .012 + L * u, y + .045 * math.sin(u * 7) * u, z + h - .012 - (h - .02) * (v * (1 - u) + .5 * u) - .04 * u * u),
          lambda u, v: TEAMC if .0 <= u else TEAMC, 20, 6)


def stay(x, y, z, dx, dy): peg(Vector((x, y, z)), (x + dx, y + dy, 0))


def slope(x0, x1, yr, ye, zr, ze, seed, sag=.05, border=True, patches=(), belly=()):
    """One slope of a roof from the ridge (y=yr, z=zr) to the eave (y=ye, z=ze), along x, with a border that hangs from the eave."""
    n = max(40, int((x1 - x0) * 90))
    def f(u, v):
        x = x0 + (x1 - x0) * u; y = yr + (ye - yr) * v
        z = zr + (ze - zr) * v - sag * math.sin(math.pi * v) * (.6 + .4 * math.sin(math.pi * u) ** 2) - .035 * math.sin(math.pi * u) * (1 - v) + .012 * fbm(x * 4, y * 4, seed) * v
        for at, deep in belly: z -= deep * math.exp(-((u - at) / .20) ** 2) * math.sin(math.pi * min(1, v * .92))      # a slack rope: the side hangs in
        return x, y, z
    def col(u, v):
        c = cloth((x1 - x0) * u, v, .06 * v + .5 * max(0, v - .72), seed, sun=(1 - v) ** 1.4) * (1.12 if v < .03 else 1)
        for a, b, w, h, k in patches:      # sewn on, darker or paler than the tent
            du, dv = abs(u - a) * (x1 - x0), abs(v - b)
            if du < w / 2 and dv < h / 2: c = (PATCH if k < 1 else cloth(u, v, 0, seed + 9, sun=.9) * k) * (.55 if du > w / 2 - .022 or dv > h / 2 - .04 else 1)
        return c
    sheet(f, col, n, 40 if patches else 20)
    if border:
        def g(u, v): x, y, z = f(u, 1); return x, y + (.006 if ye > yr else -.006), z + .004 - v * (.075 + .032 * abs(math.sin((x1 - x0) * u * 17)))
        sheet(g, lambda u, v: CREAM if v < .16 else TEAMC, n, 6)


def hem(x0, x1, y, h, seed, door=None, out=-1):
    """A low hanging wall along x."""
    def f(u, v): x = x0 + (x1 - x0) * u; return x, y + out * (.014 * math.sin(x * 31) * v + .05 * v * v), h * (1 - v)
    sheet(f, lambda u, v: cloth((x1 - x0) * u + .3, v * .4 + 3, .75 * v, seed) * (.9 if math.sin((x0 + (x1 - x0) * u) * 31) < -.3 else 1), int((x1 - x0) * 80) + 4, 7)


def gable(x, Y, H, T, seed, nx=1, open_=False, side=0.):
    """The end of a ridge tent: wall to H, triangle to T. open_: a doorway with both flaps tied back."""
    def top(y): return H + (T - H) * (1 - abs(y) / Y)
    def f(u, v):
        y = -Y + 2 * Y * u; z = top(y) * (1 - v)
        return x + nx * (.012 * math.sin(y * 29) * v + .025 * v * v), y, z
    def col(u, v):
        y = -Y + 2 * Y * u; z = top(y) * (1 - v)
        if open_ and abs(y) < .34 * Y * (1 - z / (T * .94)) + .10 * Y and z < T * .8: return INSIDE * (1 + .5 * v)
        c = cloth(2 * Y * u + 5 + side, v, .7 * v * v, seed)
        return c * .9
    sheet(f, col, 90, 40)
    if open_:
        for s in (-1, 1):      # the flap, folded back and tied
            def fl(u, v, s=s):
                z = T * .80 * (1 - v); w = .34 * Y * (1 - z / (T * .94)) + .10 * Y
                return x + nx * (.03 + .09 * u * (1 - abs(v - .55))), s * (w + .15 * u * (1 - .7 * math.sin(math.pi * min(1, v * 1.35)))), z
            sheet(fl, lambda u, v: TEAMC if u < .16 else cloth(u * .2 + s, v, .6 * v * v, seed + 2) * 1.08, 12, 30)
            y = s * (.34 * Y * .55 + .10 * Y + .06); rod((x + nx * .06, y - .04 * s, .34), (x + nx * .11, y + .07 * s, .34), .012, ROPE(), seg=6)


def mat_(x, y, w, d, z=.012, seed=0):
    sheet(lambda u, v: (x - w / 2 + w * u, y - d / 2 + d * v, z + .004 * math.sin(u * 50)), lambda u, v: MATT * (.74 if (int(u * w * 26) + int(v * d * 26)) % 2 else 1.08) if .05 < u < .95 and .06 < v < .94 else C('#8a3a24'), int(w * 60), int(d * 60))


def roll(x, y, z, along=(1, 0), r=.06, L=.30, col='#8a4a30'):
    a = Vector((along[0], along[1], 0)).normalized() * L / 2; p = Vector((x, y, z)); rod(p - a, p + a, r, mat(col, .95, noise=.3, scale=16), seg=12)
    for k in (-.55, .55): q = p + a * k; rod(q - a * .07, q + a * .07, r * 1.08, ROPE(), seg=12)


def plate(x, y, z, r=.075): loft([(0, r * .8, r * .8), (.012, r, r), (.02, r, r)], mat('#c99a45', .35, .6), None, (x, y, z), seg=18, sub=2)


def lota(x, y, z=0., s=1.): loft([(0, .035 * s, .035 * s), (.04 * s, .062 * s, .062 * s), (.085 * s, .05 * s, .05 * s), (.105 * s, .028 * s, .028 * s), (.135 * s, .044 * s, .044 * s)], mat('#b9853a', .35, .6), None, (x, y, z), seg=16, sub=3)


def shield(x, y, z, r, out):
    o = Vector(out).normalized(); T = Kit(); G = Kit(); f = C('#4a2a1a'); T.lathe(Vector((x, y, z)), o, [(-.01, r, f), (.008, r, C('#8a5a2a')), (.02, r * .84, f), (.05, r * .45, f * 1.3), (.058, .001, f * 1.3)], 26)
    q = o.to_track_quat('Z', 'Y').to_matrix(); [G.ball(Vector((x, y, z)) + q @ Vector((r * .42 * math.cos(g), r * .42 * math.sin(g), .055)), .018, CP.GOLD, 7) for g in (PI2 * i / 4 + .78 for i in range(4))]; G.make(METAL, joint()); T.make(CLOTH, joint())


def lance(x, y, lean=(0., .06), h=1.15):
    a, b = Vector((x, y, 0)), Vector((x + lean[0], y + lean[1], h)); rod(a, b, .012, mat('#8f6540', .8), seg=7); d = (b - a).normalized(); rod(b, b + d * .14, .026, mat('#c3cdd2', .3, .6), r2=.002, seg=8)


# ------------------------------------------------------------------ the soldiers' tent
def tentsmall(other=False):
    X, Y, H, T = .62, .54, .22, .96
    patches = ((.24, .62, .24, .20, .8), (.68, .30, .17, .15, 1.16)) if not other else ((.70, .66, .26, .18, .8), (.34, .44, .15, .22, .8), (.14, .24, .14, .12, 1.16))
    slope(-X - .06, X + .05, 0, -Y - .07, T, H, 8.0 if other else 1.0, sag=.07, patches=patches, belly=((.62, .11),) if not other else ((.33, .14),)); slope(-X - .06, X + .05, 0, Y + .07, T, H, 2.0)
    hem(-X, X, -Y, H + .02, 3.0); hem(-X, X, Y, H + .02, 4.0, out=1)
    gable(X, Y, H, T, 5.0, open_=True); gable(-X, Y, H, T, 6.0, nx=-1)
    rod((-X - .10, 0, T + .006), (X + .11, 0, T + .006), .022, WOOD(), seg=8)
    for x in (-X - .04, X + .04): pole(x, 0, T + .09, knob=False); ball(.034, GILT(), None, (x, 0, T + .11), seg=10)
    pennant(-X - .04, 0, T + .36, .34, .16)
    for x in (-X, 0., X):
        for s in (-1, 1): stay(x, s * (Y + .06), H - .005, x * .12, s * .27)
    for x, s in ((X, 1), (-X, -1)):
        for t in (-.3, .3): stay(x, t, H + .28, s * .34, t * .35)
    mat_(X + .26, 0, .36, .56); roll(X - .02, -.20, .08, (1, 0), .06, .24); roll(X - .03, .20, .08, (1, 0), .055, .24, '#3f5266')
    lance(X + .30, -.50, (-.05, .03)); shield(X + .29, -.56, .16, .15, (.45, -1, .4))
    CP.jar(-.30, -.92, .85); CP.jar(-.12, -.99, .62, 1); lota(.06, -.90, 0, 1.1)
    CP.sack(.52, -.92, 0, 15); CP.bale(-.72, -.84, 0, 8, .30)
    mat_(.98, .50, .30, .42); plate(.98, .42, .02); lota(.93, .60, .02)


# ------------------------------------------------------------------ the mess tent
def tentmess():
    X, H, T = .92, .84, 1.14; yf, yr, yb = -.36, .26, .74; B = .48      # B: the low back eave
    mat_(0, .17, 1.70, .98, .014)
    slope(-X - .07, X + .07, yr, yf - .04, T, H, 1.5, .04); slope(-X - .07, X + .07, yr, yb + .10, T, B, 2.5)
    hem(-X, X, yb, B + .02, 3.5, out=1)
    def end(x, nx, seed):      # an end wall under the two slopes
        def f(u, v):
            y = yf + (yb - yf) * u; top = H + (T - H) * (y - yf) / (yr - yf) if y < yr else T + (B - T) * (y - yr) / (yb - yr); z = top * (1 - v) - .02
            return x + nx * (.012 * math.sin(y * 29) * v), y, max(0., z)
        sheet(f, lambda u, v: cloth(u * 1.1 + 2, v, .7 * v * v, seed) * .92, 70, 34)
        if nx > 0:      # a window flap rolled up
            rod((x + .03, yr - .17, .60), (x + .03, yr + .23, .60), .038, mat('#8a6c3e', .95, noise=.3, scale=30), seg=10)
            sheet(lambda u, v: (x + .016, yr - .14 + .34 * u, .57 - .22 * v), lambda u, v: INSIDE * 1.2 if .06 < u < .94 and v < .9 else TEAMC, 20, 12)
    end(X, 1, 4.5); end(-X, -1, 5.5)
    rod((-X - .10, yr, T + .004), (X + .12, yr, T + .004), .022, WOOD(), seg=8)
    for x in (-X, -.31, .31, X): pole(x, yf - .06, H + .02, .024, False); stay(x, yf - .10, H - .01, x * .14, -.40)
    for x in (-X, X): pole(x, yr, T + .07, .024)
    for x in (-X, 0., X): stay(x, yb + .09, B - .01, x * .12, .30)
    pennant(-X, yr, T + .36, .36, .17)
    for x, s in ((X, 1), (-X, -1)):
        for y in (yf, yb - .08): stay(x, y, .44, s * .32, 0)
    # what the mess keeps under it
    if NOW is None or NOW[0] == 'hurt' or NOW[1] < 2: mess_things()
    CP.jar(-.98, -.66, .9); CP.bale(.86, -.70, 0, -12, .32); CP.bale(.62, -.80, 0, 20, .28, '#7f6742')


def mess_things():
    CP.jar(-.68, .46, 1.15, 0, True); CP.jar(-.42, .52, .9, 1); CP.sack(.62, .48, 0, 75); CP.sack(.60, .46, .15, 100, 1); CP.sack(.30, .54, 0, 10, 2)
    for k in range(5): plate(.0 + .004 * (k % 2), .22, .03 + k * .022, .085)
    for x, y in ((-.52, -.08), (-.22, -.12), (.10, -.10), (.44, -.06)): plate(x, y, .022); lota(x + .11, y + .06, .02, .8)
    loft([(0, .09, .09), (.05, .17, .17), (.14, .18, .18), (.19, .15, .15), (.20, .17, .17)], mat('#a0662e', .4, .5, noise=.15), None, (-.02, .45, .02), seg=20, sub=3)
    rod((.01, .45, .18), (.20, .30, .33), .012, WOOD(), seg=6)
    for x, c in ((-.78, '#8a4a30'), (.80, '#3f5266')): roll(x, .10, .08, (0, 1), .065, .34, c)


# ------------------------------------------------------------------ the commander's tent
def carpet(x, y, w, d, z=.016):
    def col(u, v):
        a, b = min(u, 1 - u) * w, min(v, 1 - v) * d; e = min(a, b)
        if e < .045: return DARKRED
        if e < .075: return CREAM * .9
        if e < .15: return C('#1e3357') if int((u * w + v * d) * 22) % 2 else C('#a87a30')
        if e < .175: return CREAM * .9
        dm = abs(u - .5) * w * 1.6 + abs(v - .5) * d * 2.6
        if dm < .16: return C('#a87a30')
        if dm < .26: return C('#1e3357')
        if (int(u * w * 11) + int(v * d * 11)) % 3 == 0 and (int(u * w * 11) - int(v * d * 11)) % 3 == 0: return C('#c29a52')
        return RED
    sheet(lambda u, v: (x - w / 2 + w * u, y - d / 2 + d * v, z + .003 * fbm(u * 9, v * 9)), col, int(w * 110), int(d * 110))
    for e in (-1, 1):
        for k in range(int(d * 22)): yy = y - d / 2 + (k + .5) / 22; rod((x + e * w / 2, yy, .014), (x + e * (w / 2 + .055), yy + .006, .012), .006, mat('#cdb27a', .9), seg=4)


def tentlord():
    X, Y, H, T, P = .92, .66, .62, 1.62, .38; cy = .46
    def outline(k, u):      # the four sides of the wall, from the near left corner going round
        a, b = ((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)); c, d = ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y)); (x0, y0), (x1, y1) = (a, b, c, d)[k]
        return x0 + (x1 - x0) * u, cy + y0 + (y1 - y0) * u
    for k in range(4):
        length = 2 * (X if k % 2 == 0 else Y); ridge = [(-P, 0), (P, 0)]; n = int(length * 90)
        ta, tb = [((-P, 0), (P, 0)), ((P, 0), (P, 0)), ((P, 0), (-P, 0)), ((-P, 0), (-P, 0))][k]
        def roof(u, v, k=k, ta=ta, tb=tb, length=length):
            ex, ey = outline(k, u); tx = ta[0] + (tb[0] - ta[0]) * u; q = v ** 1.0
            x = tx + (ex * 1.07 - tx) * q; y = cy + (ey - cy) * 1.09 * q
            z = T + (H - T) * q - .13 * math.sin(math.pi * q) - .012 * q * (1 - math.cos(u * length / .30 * PI2)) * .5
            return x, y, z
        sheet(roof, lambda u, v, k=k, length=length: cloth(u * length + k, v, .05 * v + .5 * max(0, v - .75), 7 + k, .19, sun=(1 - v) ** 1.6) * (1.14 if u < .012 or u > .988 else 1), n, 24)
        def valance(u, v, k=k, roof=roof, length=length): x, y, z = roof(u, 1); return x, y, z + .004 - v * (.10 + .04 * abs(math.sin(u * length / .15 * math.pi)))
        sheet(valance, lambda u, v: CREAM if v < .14 or .50 < v < .60 else TEAMC, n, 10)
        def wall(u, v, k=k):
            ex, ey = outline(k, u); r = 1 + .022 * v * v + .006 * math.sin(u * 40) * v
            return ex * r, cy + (ey - cy) * r, (H + .02) * (1 - v)
        def wc(u, v, k=k, length=length):
            if k == 0 and abs(u - .5) * length < .30 * (.55 + .45 * v) and v > .12: return INSIDE * (1 + .6 * v)
            c = cloth(u * length + 2 * k, v * .7, .8 * max(0, v - .7) * 3, 11 + k, .22)
            if .84 < v < .93: return TEAMC
            if .81 < v <= .84 or .93 <= v < .955: return CREAM
            q = (u * length / .22) % 1      # a plain pointed arch sewn on each width
            if .18 < v < .74 and (abs(q - .2) < .05 or abs(q - .87) < .05) and v > .34: return c * .74
            if .18 < v <= .36 and abs(abs(q - .535) - .335 * ((v - .18) / .18) ** .6) < .055: return c * .74
            return c
        sheet(wall, wc, int(length * 130), 60)
    for s in (-1, 1):      # the door curtains, drawn aside
        def fl(u, v, s=s): z = H * .88 * (1 - v); w = .17 + .13 * v; return s * (w + .17 * u * (1 - .65 * math.sin(math.pi * min(1, v * 1.3)))), cy - Y - .035 - .04 * u, z
        sheet(fl, lambda u, v, s=s: TEAMC if u < .14 else cloth(u * .2 + s, v, .5 * v * v, 3) * 1.1, 14, 30)
    for x in (-P, P):
        rod((x, cy, T - .05), (x, cy, T + .14), .024, WOOD(), seg=8)
        for z, r in ((.14, .05), (.20, .034), (.25, .022)): ball(r, GILT(), None, (x, cy, T + z), seg=12)
    rod((-P, cy, T - .005), (P, cy, T - .005), .02, WOOD(), seg=8)
    pennant(P, cy, T + .56, .42, .20)
    for x, y, dx, dy in ((X, -Y, .38, -.20), (X, Y, .38, .30), (-X, -Y, -.38, -.20), (-X, Y, -.38, .30), (0, Y, 0, .40), (X, 0, .42, 0), (-X, 0, -.42, 0)): stay(x * 1.07, cy + y * 1.09, H - .02, dx, dy)
    # the awning before the door, on two poles, and the carpet under it
    ya, yo = cy - Y - .09, cy - Y - .82; A = .66
    def aw(u, v): x = -A + 2 * A * u; return x, ya + (yo - ya) * v, H + .14 - .10 * v - .07 * math.sin(math.pi * v) - .03 * math.sin(math.pi * u)
    sheet(aw, lambda u, v: TEAMC if v > .90 or u < .055 or u > .945 else (CREAM if v > .855 or .055 <= u < .08 or .92 < u <= .945 else cloth(2 * A * u, v, 0, 13, .19, sun=.5 * (1 - v)) * 1.06), 110, 60)
    def fr(u, v): x, y, z = aw(u, 1); return x, y - .004, z + .004 - v * (.07 + .04 * abs(math.sin(u * 26)))
    sheet(fr, lambda u, v: CREAM if v < .18 else TEAMC, 110, 6)
    for s in (-1, 1): pole(s * (A - .02), yo + .02, H + .10, .024); stay(s * (A - .02), yo + .02, H + .06, s * .34, -.22)
    carpet(0, cy - Y - .48, 1.36, .84)
    box(.50, .30, .10, (0, cy - Y - .26, .07), mat('#6b452a', .7, noise=.2, scale=14)); box(.46, .27, .045, (0, cy - Y - .26, .14), mat('#8a2a20', .95, noise=.15, scale=30))
    rod((-.20, cy - Y - .16, .22), (.20, cy - Y - .16, .22), .068, mat('#c29a52', .9, noise=.2, scale=20), seg=14)
    for s in (-1, 1): rod((s * .21, cy - Y - .33, .20), (s * .21, cy - Y - .19, .20), .045, mat('#1e3357', .9), seg=12)
    lota(.46, cy - Y - .55, .02, 1.25); plate(-.45, cy - Y - .58, .022, .10); [ball(.028, mat('#b8641f', .7), None, (-.45 + .035 * math.cos(k * 2.1), cy - Y - .58 + .035 * math.sin(k * 2.1), .055), seg=8) for k in range(3)]
    for s in (-1, 1):      # two lamp stands, not lit
        x, y = s * .86, yo + .12; rod((x, y, 0), (x, y, .46), .014, mat('#b9853a', .35, .6), seg=8); loft([(0, .075, .075), (.02, .03, .03)], mat('#b9853a', .35, .6), None, (x, y, 0), seg=14, sub=2); plate(x, y, .46, .055)
    for s in (-1, 1): CP.bale(s * 1.34, cy + .28 * s, 0, 80 * s, .34, '#7f6742')


# ------------------------------------------------------------------ the horse line
def saddle(x, y, z, a):
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(a))
    loft([(0, .075, .17), (.05, .10, .19), (.11, .085, .16), (.14, .05, .09)], mat('#5a2f1c', .6, noise=.2, scale=20), j, sq=2.4, seg=20, sub=3)
    for u in (-.14, .14): ball(.05, mat('#3c2014', .6), j, (0, u, .14), (1.1, .55, 1.0), seg=10)
    sheet(lambda u, v: (-.14 + .28 * u, -.20 + .40 * v, .035 - .10 * (abs(u - .5) * 2) ** 2), lambda u, v: TEAMC if min(u, 1 - u) < .10 or min(v, 1 - v) < .08 else C('#8a2a20'), 16, 20, j)


def feedbag(x, y, z, a=0.):
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(a)); loft([(0, .05, .045), (.04, .085, .075), (.13, .078, .068), (.19, .072, .062)], mat('#8c6e44', .95, noise=.25, scale=18), j, seg=14, sub=3)
    ball(.065, mat('#c9a648', .95, noise=.4, scale=30), j, (0, 0, .185), (1, .85, .35), seg=10)
    tube([(.07 * math.cos(g), 0, .18 + .12 * math.sin(g)) for g in (math.pi * i / 10 for i in range(11))], .007, ROPE(), j, seg=5)


def hay(x, y, r=.2):
    for k in range(int(r * 700)):
        a = rnd.uniform(0, PI2); q = r * math.sqrt(rnd.random()); p = Vector((x + q * math.cos(a), y + .8 * q * math.sin(a), (r - q) * .55 * rnd.random())); b = rnd.uniform(0, PI2); l = rnd.uniform(.06, .12)
        rod(p, p + Vector((math.cos(b) * l, math.sin(b) * l, rnd.uniform(.0, .05))), .008, mat(rnd.choice(('#c9a648', '#b99236', '#dabb5e', '#9c8a3a')), .95), r2=.002, seg=4)


def horseline():
    L = 1.30
    for y in (-.46, .56):
        for x in (-L, 0, L): rod((x, y, 0), (x, y, .46), .034, WOOD(), r2=.026, seg=8); ball(.036, WOOD(), None, (x, y, .46), seg=8)
        P = lambda t, y=y: (-L + 2 * L * t, y, .40 - .05 * abs(math.sin(PI2 * t)))
        tube([P(k / 40) for k in range(41)], .012, ROPE(), seg=6)
        for k in range(6):
            t = .09 + .165 * k; x, yy, z = P(t)      # a halter rope to the ground, ready for its horse
            tube([(x, yy, z), (x + .05, yy - .08, .20), (x + .08, yy - .17, .025), (x + .17, yy - .21, .018)], .008, ROPE(), seg=5)
            tube([(x + .17 + .05 * math.cos(g), yy - .21 + .04 * math.sin(g), .018) for g in (PI2 * i / 12 for i in range(12))], .007, ROPE(), closed=True, seg=5)
        for x in (-L, L): stay(x, y, .40, .34 if x > 0 else -.34, 0)
    for x in (-.96, -.34, .40, 1.02): feedbag(x, -.50, .17, rnd.uniform(-25, 25))
    for x in (-.60, .70): feedbag(x, .52, .17, rnd.uniform(-25, 25))
    for x, y, r in ((-.82, .06, .24), (-.10, .14, .20), (.66, .02, .26)): hay(x, y, r)
    box(.66, .22, .14, (.10, -.96, .09), mat('#74502f', .85, noise=.3, scale=14)); box(.58, .15, .02, (.10, -.96, .165), mat('#2e4b55', .15))
    for x in (-.17, .37): box(.07, .26, .06, (x, -.96, .03), mat('#5a3d24', .9))
    CP.jar(-.48, -.98, 1.0); lota(-.30, -1.08, 0, 1.2)
    for x in (.86, 1.56): rod((x, -.92, 0), (x, -.92, .34), .022, WOOD(), seg=7)
    rod((.80, -.92, .33), (1.62, -.92, .33), .028, WOOD(), seg=8); saddle(1.04, -.92, .36, 90); saddle(1.40, -.92, .36, 90)
    CP.sack(-1.12, -.90, 0, 20); CP.sack(-1.30, -.74, 0, 75, 2); CP.bale(-1.30, .12, 0, 80, .36, '#9a8256')


# ------------------------------------------------------------------ the cooking place
def chulha(x, y, a=0., pot=1.0, copper=False):
    """A clay stove, open toward its mouth, with sticks in it and a pot on top. Cold: the game sets the flame."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(a)); clay = mat('#a9683c', .95, noise=.25, scale=14, bump=.6)
    for k in range(9):
        g = R(-45 + 33.75 * k)
        loft([(0, .075, .075), (.11, .066, .066), (.16, .045, .045)], clay, j, (.15 * math.cos(g), .15 * math.sin(g), 0), seg=12, sub=3)
    ball(.11, mat('#241c18', 1, noise=.5, scale=20), j, (0, 0, .005), (1.1, 1, .2), seg=12)
    for k, yy in enumerate((-.055, .01, .06)): rod((.01, yy * .4, .05), (.01 + .04 * k, -.34, .03 + yy * .3), .019, mat('#4a3222', .95), seg=7) if False else rod((0, yy * .4, .05), (.0 + yy * 1.6, -.36 - .03 * k, .022), .019, mat(('#5a3c24', '#3a281a', '#6d4a2c')[k], .95), j, seg=7)
    m = mat('#a0662e', .4, .5, noise=.15) if copper else mat('#3a3432', .55, .35, noise=.2, scale=14)
    loft([(0, .05 * pot, .05 * pot), (.04 * pot, .135 * pot, .135 * pot), (.11 * pot, .155 * pot, .155 * pot), (.17 * pot, .10 * pot, .10 * pot), (.20 * pot, .125 * pot, .125 * pot)], m, j, (0, 0, .17), seg=20, sub=3)
    ball(.10 * pot, mat('#d8cfae', .9) if copper else mat('#8a5a22', .8), j, (0, 0, .17 + .19 * pot), (1, 1, .22), seg=14)


def cookplace():
    mat_(.46, -.50, .46, .40)
    chulha(-.46, .22, 0, 1.15); chulha(.04, .30, -5, .95, True); chulha(.50, .24, 8, .85)
    for k, (x, z) in enumerate([(-.16 * i + .28, .045) for i in range(5)] + [(-.16 * i + .20, .115) for i in range(4)] + [(-.16 * i + .12, .185) for i in range(2)]):
        rod((x - .34, .62, z), (x - .34 + .02, 1.00, z + .01), .046, mat(('#7a5230', '#64421f', '#8f6540')[k % 3], .95, noise=.35, scale=20), seg=9)
        ball(.044, mat('#c9a06a', .9), None, (x - .34, .615, z), (1, .15, 1), seg=10)
    box(.32, .24, .06, (.46, -.50, .045), mat('#8d8a84', .9, noise=.3, scale=22, bump=.5), None, (0, 0, 12)); rod((.36, -.50, .11), (.56, -.47, .11), .036, mat('#77736c', .9, noise=.3, scale=22), seg=12)
    loft([(0, .08, .08), (.012, .15, .15), (.03, .165, .165)], mat('#c99a45', .35, .6), None, (-.02, -.44, 0), seg=20, sub=3); ball(.12, mat('#e6d9b0', .95, noise=.3, scale=40), None, (-.02, -.44, .025), (1, 1, .35), seg=14)
    CP.jar(-.66, -.36, 1.15); CP.jar(-.50, -.56, .95, 1); CP.jar(-.80, -.58, .75, 2, True); lota(-.32, -.66, 0, 1.2)
    CP.sack(.78, -.12, 0, 95); CP.sack(.74, -.14, .15, 70, 1); CP.sack(.84, .26, 0, 100, 2)
    for k in range(3): plate(.24, -.74, .004 + k * .022, .085)


# ------------------------------------------------------------------ the rack of arms
def armsrack():
    mat_(.02, -.20, 1.24, .46)
    for x in (-.60, .60):
        rod((x, .08, 0), (x, .08, .66), .030, WOOD(), r2=.024, seg=8); ball(.034, GILT(), None, (x, .08, .68), seg=10)
        rod((x, .30, 0), (x, .08, .46), .018, WOOD(), seg=7)
    for z in (.30, .60): rod((-.68, .08, z), (.68, .08, z), .022, WOOD(), seg=8)
    for k in range(8):
        x = -.47 + .134 * k; lance(x, -.05, (.012 * math.sin(k * 1.7), .14), 1.16 + .08 * math.sin(k * 2.3))
        if k % 3 == 1: T = Kit(); T.tassel(Vector((x + .012 * math.sin(k * 1.7) * .9, .075, 1.02 + .08 * math.sin(k * 2.3))), .12, .026, TEAMC, down=(0, 0, -1)); T.make(CLOTH, joint())
    for k, (x, r) in enumerate(((-.42, .19), (-.01, .17), (.40, .185))): shield(x, -.19, r * .95, r, (.10 * (k - 1) + .25, -1, .42))
    for x, lean in ((-.82, .05), (-.74, .02)):      # two swords in their sheaths
        rod((x, -.02, .02), (x + lean, .07, .50), .024, mat('#5a2420', .6), r2=.030, seg=8); rod((x + lean, .07, .50), (x + lean * 1.3, .09, .62), .014, mat('#d9ba86', .7), seg=8); ball(.026, GILT(), None, (x + lean * 1.3, .09, .63), seg=8); rod((x + lean - .06, .07, .50), (x + lean + .06, .07, .50), .011, GILT(), seg=6)
    a = Vector((.82, .04, .02))      # a bow and a quiver
    tube([(a.x + .10 * math.sin(math.pi * t), a.y, .03 + .86 * t) for t in (i / 14 for i in range(15))], .016, mat('#5a3a20', .7), seg=7); rod((.82, .04, .03), (.82, .04, .89), .004, ROPE(), seg=4)
    rod((.74, -.22, .02), (.82, -.08, .44), .058, mat('#7c251c', .7, noise=.2, scale=20), r2=.066, seg=12)
    for k in range(6): b = Vector((.82 + .03 * math.cos(k), -.08 + .03 * math.sin(k * 2), .43)); t = b + Vector((.025 + .015 * math.cos(k), .045, .17)); rod(b, t, .006, mat('#8f6540', .8), seg=5); ball(.020, mat('#e8e0c8', .8), None, tuple(t), (.6, .6, 1.4), seg=6)


# ------------------------------------------------------------------ the royal tent court, in place of the Royal Hall of an army in the field
# 4 x 4 tiles. _white: an imperial camp after what the Ain-i-Akbari describes: a screen wall of cloth, an open audience tent on poles, behind it
# a high tent on two poles, carpets, standards. _ochre: plain canvas and timber with a palisade side, for older armies too.
def standing():
    return NOW is None or NOW[0] == 'hurt' or (NOW[0] == 'fall' and NOW[1] < 2)


def built(stage):
    """While it is being raised (NOW = ('rise', 1..4)): is that stage reached?"""
    return NOW is None or NOW[0] != 'rise' or NOW[1] >= stage


def bigtent(cx, cy, X, Y, H, T, P, seed=7):
    def outline(k, u):
        a, b = ((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)); c, d = ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y)); (x0, y0), (x1, y1) = (a, b, c, d)[k]
        return cx + x0 + (x1 - x0) * u, cy + y0 + (y1 - y0) * u
    for k in range(4):
        length = 2 * (X if k % 2 == 0 else Y); n = int(length * 90)
        ta, tb = [((-P, 0), (P, 0)), ((P, 0), (P, 0)), ((P, 0), (-P, 0)), ((-P, 0), (-P, 0))][k]
        def roof(u, v, k=k, ta=ta, tb=tb, length=length):
            ex, ey = outline(k, u); tx = cx + ta[0] + (tb[0] - ta[0]) * u
            x = tx + (cx + (ex - cx) * 1.08 - tx) * v; y = cy + (ey - cy) * 1.10 * v
            return x, y, T + (H - T) * v - .22 * math.sin(math.pi * v) - .010 * v * (1 - math.cos(u * length / .34 * PI2))
        sheet(roof, lambda u, v, k=k, length=length: cloth(u * length + k, v, .05 * v + .5 * max(0, v - .75), seed + k, .24, sun=(1 - v) ** 1.6) * (1.14 if u < .010 or u > .990 else 1), n, 34)
        def valance(u, v, k=k, roof=roof, length=length): x, y, z = roof(u, 1); return x, y, z + .006 - v * (.15 + .06 * abs(math.sin(u * length / .21 * math.pi)))
        sheet(valance, lambda u, v: CREAM if v < .12 or .48 < v < .60 else TEAMC, n, 12)
        def wall(u, v, k=k):
            ex, ey = outline(k, u); r = 1 + .016 * v * v
            return cx + (ex - cx) * r + .008 * math.sin(u * 46) * v, cy + (ey - cy) * r, (H + .02) * (1 - v)
        def wc(u, v, k=k, length=length):
            if k == 0 and abs(u - .5) * length < .34 * (.6 + .4 * v) and v > .14: return INSIDE * (1 + .6 * v)
            c = cloth(u * length + 2 * k, v * .7, .8 * max(0, v - .7) * 3, seed + 4 + k, .30)
            if .86 < v < .94: return TEAMC if not OCHRE else c * .7
            if .83 < v <= .86 or .94 <= v < .965: return CREAM if not OCHRE else c * .6
            if not OCHRE:
                q = (u * length / .30) % 1
                if .20 < v < .76 and (abs(q - .2) < .045 or abs(q - .87) < .045) and v > .36: return c * .74
                if .20 < v <= .38 and abs(abs(q - .535) - .335 * ((v - .20) / .18) ** .6) < .05: return c * .74
            return c
        sheet(wall, wc, int(length * 100), 60)
    for s_ in (-1, 1):
        def fl(u, v, s_=s_): z = H * .90 * (1 - v); w = .19 + .15 * v; return cx + s_ * (w + .19 * u * (1 - .65 * math.sin(math.pi * min(1, v * 1.3)))), cy - Y - .04 - .045 * u, z
        sheet(fl, lambda u, v, s_=s_: TEAMC if u < .16 else cloth(u * .2 + s_, v, .5 * v * v, 3) * 1.1, 14, 30)
    for x in (-P, P):
        if NOW == ('rise', 2): _rod((cx + x, cy, 0), (cx + x, cy, T), .042, WOOD(), None, .036, 10)      # the cloth is still being hauled up them
        rod((cx + x, cy, T - .08), (cx + x, cy, T + .26), .038, WOOD(), seg=10)
        for z, r in ((.26, .09), (.36, .06), (.44, .038)): ball(r, GILT(), None, (cx + x, cy, T + z), seg=14)
    rod((cx - P, cy, T - .005), (cx + P, cy, T - .005), .03, WOOD(), seg=8)
    for x, y, dx, dy in ((X, -Y, .30, -.14), (X, Y, .22, .18), (-X, -Y, -.30, -.14), (-X, Y, -.22, .18), (X, 0, .34, 0), (-X, 0, -.34, 0), (0, Y, 0, .24)):
        stay(cx + x * 1.08, cy + y * 1.10, H - .02, dx, dy)


def standard(x, y, h=2.6, banner=True, tail=True):
    """A tall staff with gilt knobs, tufts of hair and a long hanging banner of the owner's colour; no sign on it."""
    rod((x, y, 0), (x, y, h), .030, WOOD(), r2=.022, seg=10)
    for z, r in ((h + .04, .065), (h + .13, .042), (h + .20, .024)): ball(r, GILT(), None, (x, y, z), seg=12)
    if tail and standing() and NOW is None: T = Kit(); T.tassel(Vector((x, y, h - .02)), .26, .085, C('#d8cfb8') if not OCHRE else C('#2e231a'), down=(0, 0, -1)); T.make(CLOTH, joint())
    if banner and built(4):
        a = h - .34; rod((x - .20, y - .045, a), (x + .20, y - .045, a), .016, GILT(), seg=8)
        sheet(lambda u, v: (x - .17 + .34 * u, y - .05 - .03 * math.sin(v * 5 + u * 2) * v, a - (.82 + .14 * abs(u - .5) * 2) * v), lambda u, v: CREAM if u < .07 or u > .93 or v > .95 else TEAMC, 18, 30)


def cresset(x, y, h=.78):
    """A lamp stand beside the gate: an iron bowl on a post. Cold: the game sets the light."""
    rod((x, y, 0), (x, y, h), .024, IRON(), r2=.018, seg=8)
    for a in range(3): g = PI2 * a / 3; rod((x + .11 * math.cos(g), y + .11 * math.sin(g), 0), (x, y, .20), .013, IRON(), seg=6)
    if standing():
        loft([(0, .035, .035), (.05, .10, .10), (.09, .118, .118)], mat('#4a4648', .5, .5), None, (x, y, h - .02), seg=18, sub=2)
        ball(.085, mat('#3a2418', 1, noise=.6, scale=30), None, (x, y, h + .07), (1, 1, .45), seg=10)


def screen(a, b, h=.54, seed=31):
    """A length of the screen wall of cloth, on posts with gilt knobs."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0)); L = (b - a).length; d = (b - a) / L; nrm = Vector((d.y, -d.x, 0)); n = max(1, round(L / .42))
    if built(3):
        def f(u, v): p = a + d * (L * u) + nrm * (.022 * math.sin(u * n * math.pi) ** 2 * (1 - v * .5)); return p.x, p.y, .045 + (h - .045) * (1 - v) - .025 * math.sin(u * n * math.pi) ** 2 * (1 - v)
        def col(u, v):
            c = cloth(u * L, v, .5 * max(0, v - .7) * 3, seed, .42)
            if v < .09: return CREAM * .9
            if v > .62: return DARKRED * 1.5 if v < .93 else CREAM * .8
            q = (u * n) % 1
            if .16 < v < .56 and abs(q - .5) < .30 and (v > .30 or abs(q - .5) < .30 * ((v - .16) / .14) ** .5): return c * .72 if abs(q - .5) > .22 or v < .22 else RED * .9
            return c
        sheet(f, col, int(L * 90), 36)
    for i in range(n + 1):
        p = a + d * (L * i / n); rod((p.x, p.y, 0), (p.x, p.y, h + .07), .017, WOOD(), r2=.013, seg=7); ball(.028, GILT(), None, (p.x, p.y, h + .09), seg=8)


def palisade(a, b, h=.72):
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0)); L = (b - a).length; n = int(L / .105)
    for i in range(n + 1):
        p = a.lerp(b, i / n); t = h * (.9 + .16 * rnd.random()); m = mat(('#7a5230', '#64421f', '#8f6540')[i % 3], .95, noise=.35, scale=18, bump=.5)
        rod((p.x, p.y, 0), (p.x + rnd.uniform(-.012, .012), p.y, t), .050, m, r2=.042, seg=8); rod((p.x, p.y, t), (p.x, p.y, t + .11), .042, mat('#c9a06a', .9), r2=.002, seg=8)
    for z in (h * .36, h * .72): rod((a.x, a.y, z), (b.x, b.y, z), .022, WOOD(), seg=7)


def audience(x0, x1, y0, y1, H, T, seed=23):
    """An open tent on poles: a low hipped roof with a deep border, no walls."""
    cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; P = X * .52
    def outline(k, u):
        c = ((-X, -Y), (X, -Y), (X, Y), (-X, Y)); (ax, ay), (bx, by) = c[k], c[(k + 1) % 4]; return cx + ax + (bx - ax) * u, cy + ay + (by - ay) * u
    for k in range(4):
        length = 2 * (X if k % 2 == 0 else Y); n = int(length * 90); ta, tb = [(-P, P), (P, P), (P, -P), (-P, -P)][k]
        def roof(u, v, k=k, ta=ta, tb=tb, length=length):
            ex, ey = outline(k, u); tx = cx + ta + (tb - ta) * u
            return tx + (cx + (ex - cx) * 1.06 - tx) * v, cy + (ey - cy) * 1.09 * v, T + (H - T) * v - .09 * math.sin(math.pi * v)
        sheet(roof, lambda u, v, k=k, length=length: cloth(u * length + k, v, .04 * v, seed + k, .22, sun=.7 * (1 - v)) * (1.12 if u < .012 or u > .988 else 1), n, 30)
        def valance(u, v, k=k, roof=roof, length=length): x, y, z = roof(u, 1); return x, y, z + .005 - v * (.11 + .05 * abs(math.sin(u * length / .17 * math.pi)))
        sheet(valance, lambda u, v: (CREAM if v < .15 else TEAMC) if not OCHRE else (C('#5a3a22') if v < .3 else cloth(u * 3, v, .3, 5) * .85), n, 10)
    for x in (x0, cx - X * .34, cx + X * .34, x1):
        for y in (y0, y1):
            rod((x, y, 0), (x, y, H + .02), .034, WOOD(), r2=.027, seg=10); ball(.05, GILT(), None, (x, y, H + .06), seg=10)
            if not OCHRE and built(4): rod((x, y, .12), (x, y, H - .1), .037, mat('#8a2a20', .7), seg=10)
    for x in (cx - P, cx + P): rod((x, cy, T - .03), (x, cy, T + .18), .022, WOOD(), seg=8); ball(.055, GILT(), None, (x, cy, T + .21), seg=12)
    for x, y, dx, dy in ((x0, y0, -.30, -.16), (x1, y0, .30, -.16), (x0, y1, -.30, .10), (x1, y1, .30, .10)): stay(x, y, H, dx, dy)


def chest(x, y, a=0., s_=1.):
    box(.34 * s_, .22 * s_, .17 * s_, (x, y, .09 * s_), mat('#6b452a', .7, noise=.25, scale=14), None, (0, 0, a)); box(.36 * s_, .24 * s_, .05 * s_, (x, y, .20 * s_), mat('#4a2f1c', .7), None, (0, 0, a))
    for e in (-.11, .11): box(.035 * s_, .25 * s_, .235 * s_, (x + e * s_ * math.cos(R(a)), y + e * s_ * math.sin(R(a)), .12 * s_), mat('#b9853a', .35, .6), None, (0, 0, a))


def part(tag, fn):
    """Marks what fn builds as standing before somebody in the court ('wing' the right side, 'stand' the front corners, 'head' the gate's beam)."""
    old = set(bpy.data.objects); fn()
    for o in bpy.data.objects:
        if o not in old: o['part'] = tag


def brazier_rack(x, y):
    for k in range(5): lance(x - .22 + .11 * k, y + .04, (0, .09), 1.05)
    _rod((x - .32, y + .10, .58), (x + .30, y + .10, .58), .018, WOOD(), None, None, 7); shield(x - .06, y - .12, .18, .18, (.25, -1, .4)); shield(x + .26, y - .10, .14, .14, (.45, -1, .4))


def side_awning(x, y0, y1):
    """A low open roof on four posts with stores under it: the wing of the court."""
    x0, x1 = x - .34, x + .34
    def f(u, v): return x0 - .06 + (x1 - x0 + .12) * u, y0 - .06 + (y1 - y0 + .12) * v, .86 + .16 * (1 - abs(2 * u - 1)) - .05 * math.sin(math.pi * v * 2) ** 2
    sheet(f, lambda u, v: TEAMC if (v < .06 or v > .94 or u < .08 or u > .92) and not OCHRE else cloth(v * (y1 - y0), u, .2 * abs(2 * u - 1), 61, .24, sun=1 - abs(2 * u - 1)) * (.8 if v < .04 else 1), 60, 40)
    for xx in (x0, x1):
        for yy in (y0, y1): rod((xx, yy, 0), (xx, yy, .90), .028, WOOD(), r2=.022, seg=8)
    mat_(x, (y0 + y1) / 2, .60, y1 - y0 - .1, .046, 5)


def tentcourt():
    imperial = not OCHRE; rise_stage = NOW[1] if NOW is not None and NOW[0] == 'rise' else 9
    earth = mat('#9a7a58', 1, noise=.34, scale=4)
    box(3.98, 2.0, .03, (0, 2.0, .012), earth); box(5.96, 3.98, .03, (0, -1.0, .0121), earth)      # the plot: the two back corners are not ours
    q = pa.random.Random(91); straws = [mat(c, .95) for c in ('#c2a95e', '#a8904c', '#8f7c48')]
    for i in range(520):      # straw trodden into the earth
        x, y = q.uniform(-2.9, 2.9), q.uniform(-2.9, 2.9)
        if abs(x) > 1.95 and y > 1.0: continue
        a, l = q.uniform(0, PI2), q.uniform(.06, .14); _rod((x, y, .030), (x + l * math.cos(a), y + l * math.sin(a), .032), .008, straws[i % 3], None, .003, 4)
    outline = ((-1.0, -2.93), (-2.93, -2.93), (-2.93, .98), (-1.98, .98), (-1.98, 2.95), (1.98, 2.95), (1.98, .98), (2.93, .98), (2.93, -2.93), (1.0, -2.93))
    if rise_stage == 1:      # the ground pegged out, ropes stretched, the bundles laid down
        for i, a in enumerate(outline):
            _rod((*a, 0), (*a, .24), .030, WOOD(), None, .018, 7)
            if i: _rod((*outline[i - 1], .18), (*a, .18), .009, ROPE(), None, None, 5)
        for x, y, g in ((-1.2, 1.6, 10), (.7, 2.0, -20), (.2, .1, 75), (-1.5, -.3, 40), (1.5, .4, 5)):
            v = Vector((math.cos(R(g)), math.sin(R(g)), 0)) * .55; o = Vector((x, y, .15))
            _rod(o - v, o + v, .14, mat('#a7a398' if imperial else '#806442', .95, noise=.35, scale=14), None, None, 14)
            for e in (-.55, .55): w = o + v * e; _rod(w - v * .05, w + v * .05, .148, ROPE(), None, None, 14)
        for k in range(7): _rod((-.6 + k * .09, -2.6, .05), (.9 + k * .09, -2.2, .05), .035, WOOD(), None, None, 8)
        CP.sack(1.9, .1, 0, 70); CP.sack(1.8, .35, 0, 100, 1); CP.bale(-2.2, -.8, 0, 40, .36); return
    # the wall round the whole plot: cloth; the plain camp has timber on its right hand and behind
    def left():
        screen((-2.93, -2.93), (-2.93, .98), .54 if imperial else .48); screen((-2.93, .98), (-1.98, .98), .54 if imperial else .48); screen((-1.98, .98), (-1.98, 2.95), .54 if imperial else .48)
    def right():
        if imperial: screen((2.93, -2.93), (2.93, .98)); screen((2.93, .98), (1.98, .98)); screen((1.98, .98), (1.98, 2.95))
        elif built(3): palisade((2.93, -2.75), (2.93, .98)); palisade((2.12, .98), (2.93, .98)); palisade((1.98, .98), (1.98, 2.95))
    left(); part('wing', right)
    if imperial: screen((-1.98, 2.95), (1.98, 2.95))
    elif built(3): palisade((-1.98, 2.95), (1.98, 2.95))
    def front_wall():
        h = .54 if imperial else .44
        screen((-2.93, -2.93), (-2.02, -2.93), h); screen((-2.02, -2.93), (-1.14, -2.93), h); screen((1.14, -2.93), (2.02, -2.93), h); screen((2.02, -2.93), (2.93 if imperial else 2.80, -2.93), h)
    part('stand', front_wall)
    # the gate: two tall posts, standards on them; the plain camp has a beam over it, high enough to walk under
    def gate():
        for x in (-1.10, 1.10):
            if imperial: standard(x, -2.90, 2.35)
            else:
                rod((x, -2.90, 0), (x, -2.90, 2.05), .080, WOOD(), r2=.064, seg=10); ball(.075, GILT(), None, (x, -2.90, 2.11), seg=12)
                if built(4): sheet(lambda u, v, x=x: (x - .16 + .32 * u, -3.0 - .02 * math.sin(v * 5) * v, 1.80 - (.90 + .14 * abs(u - .5) * 2) * v), lambda u, v: TEAMC, 14, 28)
    part('stand', gate)
    if not imperial: part('head', lambda: rod((-1.22, -2.90, 1.92), (1.22, -2.90, 1.92), .062, WOOD(), seg=10))
    # the high tent at the back
    if built(2):
        if imperial: bigtent(0, 1.95, 1.58, .84, 1.62, 3.95, .68)
        else: bigtent(-.05, 1.92, 1.50, .84, 1.26, 3.45, .62, 41)
    if (NOW is None or NOW[0] == 'hurt'): pennant(-.66 if imperial else -.65, 1.95 if imperial else 1.92, 4.72 if imperial else 4.16, .70, .34)
    # the audience tent before it, open, with what stands in it
    if built(3):
        if imperial: audience(-1.52, 1.52, -.72, .74, 1.34, 2.00)
        else: audience(-1.38, 1.38, -.66, .70, 1.18, 1.68, 47)
    # the carpet way from the entrance, and the floor under the audience tent (flat: people walk on it)
    if imperial:
        carpet(0, -.05, 2.80, 1.40, .050)
        for y, d in ((-1.30, 1.00), (-2.38, 1.10)): carpet(0, y, .92, d, .046)
    else: mat_(0, -.04, 2.56, 1.30, .048); mat_(0, -1.34, .84, 1.08, .046, 3); mat_(0, -2.42, .84, 1.00, .046, 4)
    if built(4) and standing():
        if imperial:      # the seat of state, a low rail beside it
            box(1.00, .62, .18, (0, .30, .14), mat('#6b452a', .7, noise=.2, scale=14)); box(.92, .54, .06, (0, .30, .26), mat('#8a2a20', .95, noise=.15, scale=30))
            _rod((-.38, .50, .38), (.38, .50, .38), .11, mat('#c29a52', .9, noise=.2, scale=20), None, None, 14)
            for s_ in (-1, 1): _rod((s_ * .42, .14, .34), (s_ * .42, .46, .34), .072, mat('#1e3357', .9), None, None, 12)
            for x in (-1.02, -.80, -.58, .58, .80, 1.02): _rod((x, -.28, 0), (x, -.28, .32), .017, GILT(), None, None, 7); _ball(.027, GILT(), None, (x, -.28, .34), seg=8)
            for s_ in (-1, 1): _rod((s_ * .55, -.28, .30), (s_ * 1.04, -.28, .30), .014, GILT(), None, None, 7)
            for x in (-1.22, 1.22): lota(x, -.20, .05, 2.3); plate(x * .80, -.02, .05, .14)
        else:
            box(1.10, .54, .16, (0, .30, .13), mat('#6b452a', .8, noise=.25, scale=14)); _rod((-.30, .46, .30), (.30, .46, .30), .09, mat('#7c251c', .9), None, None, 12)
            chest(-1.00, .26, 8, 1.2); chest(1.02, .18, -12, 1.2); CP.jar(1.10, -.30, 1.4); CP.jar(-1.12, -.30, 1.2, 1)
    # the two small tents at the sides
    if built(3):
        bigtent(-2.45, .22, .36, .46, .56, 1.38 if imperial else 1.22, .0, 71)
        part('wing', lambda: bigtent(2.45, .22, .36, .46, .56, 1.38 if imperial else 1.22, .0, 83))
    # the wings before them: a low open roof with stores on each side
    if built(4):
        def wing(q):
            side_awning(q * 2.45, -1.85, -.62)
            if standing():
                if q < 0: chest(-2.48, -.95, 85); chest(-2.42, -1.40, 95, .9); CP.jar(-2.60, -1.75, 1.1)
                else: CP.bale(2.45, -.90, 0, 85, .38); CP.sack(2.50, -1.35, 0, 80); CP.sack(2.48, -1.33, .15, 100, 1); CP.jar(2.40, -1.72, 1.1, 2)
        wing(-1); part('wing', lambda: wing(1))
    # the front corners: a brazier each side of the way in, arms, standards
    def corners():
        for x in (-1.42, 1.42): cresset(x, -2.55, .84)
        if built(4):
            if standing():
                for x in (-2.20, 2.20): brazier_rack(x, -2.45)
            standard(-2.72, -2.70, 1.90 if not imperial else 2.15, imperial); standard(2.72, -2.70, 1.90 if not imperial else 2.15, imperial)
    part('stand', corners)
    if built(4):
        for x, y in ((-1.82, 2.75), (-2.74, .75)): standard(x, y, 2.55 if imperial else 2.1)
        part('wing', lambda: standard(2.74, .75, 2.55 if imperial else 2.1))


LAMPS = ((-1.42, -2.55, .92), (1.42, -2.55, .92))      # where the lights at the gate belong, in tiles (z: height)


def front():
    """FRONT=1: what stands before somebody in the court, coloured as in hallcourt.py (red the right side, green the front corners, blue the beam)."""
    t = THINGS[WHAT]; pa.rnd.seed(t.get('seed', 4)); n = t['size']; W = int(n * 64 + t['side']); W += W % 2; up = t['up']; H = int(up + n * 16 + 40); H += H % 2; W, H, AX, AY = fit(W, H, W // 2 - 14, int(up))
    g = scene(W, H, AX, AY); s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 1; t['fn'](); g.hide_render = True; s.cycles.samples = 1; mats = {}
    for tag, c in dict(wing=(1, 0, 0), stand=(0, 1, 0), head=(0, 0, 1)).items():
        m = bpy.data.materials.new('part_' + tag); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); o, e = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); m.node_tree.links.new(e.outputs[0], o.inputs[0]); mats[tag] = m
    for o in bpy.data.objects:
        if o.type in ('LIGHT', 'CAMERA', 'EMPTY') or o == g: continue
        m = mats.get(o.get('part'))
        if m is None: o.is_holdout = True; continue
        if o.data.users > 1: o.data = o.data.copy()
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index = 0
    s.render.resolution_x, s.render.resolution_y = W * core.SS, H * core.SS; path = TMP[:-3] + 'front.png'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    a = np.array(Image.open(path).convert('RGBA')).astype(float); os.remove(path); SS = core.SS; a = a.reshape(H, SS, W, SS, 4).mean((1, 3)); on = a[..., 3] > 127; k = a[..., :3].argmax(-1); out = np.zeros((H, W, 4), np.uint8)
    for i in range(3): out[on & (k == i), i] = 255; out[on & (k == i), 3] = 255
    b = Image.fromarray(out).getchannel('A').getbbox(); im = Image.fromarray(out).crop(b); save_png(im, os.path.join(OUT, WHAT + '_front.png'))
    json.dump({'group': 'fronts', 'entry': {'file': WHAT + '_front.png', 'pixel': DENS, 'w': im.width, 'h': im.height, 'ax': AX - b[0], 'ay': AY - b[1]}}, open(os.path.join(OUT, WHAT + '_front.json'), 'w')); print('done', WHAT + '_front', im.size)

THINGS = {}
for w in ('white', 'ochre'):
    THINGS['tentsmall_' + w] = dict(fn=tentsmall, size=2, side=130, up=150, colours=112)
    THINGS['tentsmall2_' + w] = dict(fn=MIRROR(lambda: tentsmall(True)), size=2, side=130, up=150, colours=112, seed=9)
    THINGS['tentmess_' + w] = dict(fn=tentmess, size=2, side=150, up=160, colours=112)
    THINGS['tentlord_' + w] = dict(fn=tentlord, size=3, side=170, up=240, colours=128)
    THINGS['tentcourt_' + w] = dict(fn=tentcourt, size=6, side=340, up=350, colours=128)
    THINGS['horseline_' + w] = dict(fn=horseline, group='decor', size=3, side=130, up=120, colours=96)
    THINGS['cookplace_' + w] = dict(fn=cookplace, group='decor', size=2, side=100, up=100, colours=96)
    THINGS['armsrack_' + w] = dict(fn=armsrack, group='decor', size=1, side=140, up=130, colours=96)
HEARTH = dict(cookplace_white=(-.46, .22), cookplace_ochre=(-.46, .22))      # where the flame belongs, in tiles
if __name__ == '__main__':
    if os.environ.get('FRONT'): front()
    elif os.environ.get('STATE'): states(THINGS[WHAT], os.environ['STATE'])
    else: run(THINGS)
