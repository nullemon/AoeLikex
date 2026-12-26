"""Stone figures and signs for the page of battle statistics, cut on the bench of carve.py with the people and beasts of frieze.py (after the railings of Bharhut and the gateways of Sanchi, 2nd to 1st century BCE; nothing sacred).

    python3 tools/blender/account_signs.py <outdir> draft                 a quick sheet without Blender: draft.png
    SAMPLES=32 python3 tools/blender/account_signs.py <outdir> cut:<name,name>|all      Blender's pictures, <name>.png and <name>.webp, clear ground
    python3 tools/blender/account_signs.py <outdir> leaves[:name]         leaf, leaf_low and leaf_button with its three states; leafsheet: all of them on stone
    python3 tools/blender/account_signs.py <outdir> sheet                 all finished pictures on stone and on leaf, also small: sheet.png

man_a horse_a elephant_a   raised from the stone, rubbed with red ochre; man_b horse_b elephant_b with lapis blue. They look to the right and stand on the lower edge of their picture; one scale for all, elephant 160 high.
sign_<name>, 104 x 104     sunk into the ground, the colour lies in the hollows, thin ridges of bare stone stay between the parts.
"""
import sys
import carve, frieze as fr
from frieze import *
from frieze import FIG as OLD
from PIL import ImageDraw, ImageFont

def rider(c):
    """The swordsman on horseback without the horse's plume, which reads as a hammer when it is small; the horse itself in the colour of its army."""
    old = fr.horse; fr.horse = lambda c, *a, **k: old(c, *a, plume=False, **k)
    try: horseman(c, 'sword', BODY, 1, COL, PALE)
    finally: fr.horse = old
OLD['rider'] = (rider, 112, 134, 18, 126, .84)
FIGURES = {'man': ('shield', .475), 'horse': ('rider', .53), 'elephant': ('war', .623)}      # the figure in frieze.py, px per unit
#            ground     groove     raised     colour     bodies     second     soft gr.   rock       word       far
STONE[6] = ('#c9a06c', '#38100a', '#e6a679', '#98230f', '#c0532e', '#7c1d10', '#8a3a20', '#c98a5c', '#38100a', '#a0583a')
STONE[7] = ('#c9a06c', '#0b1630', '#c3d0e4', '#1f4590', '#5479b4', '#16316e', '#2c4a80', '#8fa6c8', '#0b1630', '#4a6694')
# pigments of the signs: PALE yellow ochre, COL red ochre, BODY green earth, SEC lapis, SHADE white of lime, ROCK light stone colour, FAR umber; the grooves of the bench become ridges of bare stone
STONE[8] = ('#cfa873', '#d8b483', '#d18a1e', '#a02d17', '#5f7032', '#234c92', '#f4e9d0', '#857b70', '#4a2412', '#6a3a1e')
OCHRE, REDS, GREEN, LAPIS, LIME, CLAY, UMBER = PALE, COL, BODY, SEC, SHADE, ROCK, FAR
_colours = carve.colours


def colours(H, P, age, wear=None):
    if age != 8: return _colours(H, P, age, .55 if wear is None else wear)
    C = np.array([lin(c) for c in STONE[8]], np.float32)[P]; g = np.array(lin(STONE[8][0]), np.float32); pig = (P != INK) & (P != GROUND_); n1, n2, n3 = noise(H.shape, 7, 21), noise(H.shape, 1.8, 22), noise(H.shape, .7, 23)
    w = np.clip(.10 + .10 * n1 + .10 * n2 - .10, 0, .42) * pig; C = C * (1 - w[..., None]) + g * w[..., None]; return np.clip(C * (1 + .07 * n1 + .05 * n2 + .05 * n3)[..., None], 0, 1)      # the colour is rubbed in by hand: thin in places
carve.colours = colours


# ------------------------------------------------------------------ palm leaves
LEAVES = dict(leaf=(880, 52, '#d8b878', 1, 1.), leaf_low=(880, 42, '#e2cd9c', 2, .75), leaf_button=(280, 56, '#d5ae66', 3, 1.))      # width and height px (half of the file), colour, seed, how dark the edge is worn
HOLE = 30      # px from the left end to the middle of the cord hole


def leaf(name):
    """A dry leaf of the talipot palm, smoothed for writing: fine veins along it, fibres, edges browned by hands; one hole for the cord. The button has red lines cut round its edge and a cord at each end."""
    w, h, col, seed, dark = LEAVES[name]; ny, nx = h * K, w * K; y, x = np.mgrid[0:ny, 0:nx].astype(np.float32) / K; g = np.random.default_rng(seed); butt = name == 'leaf_button'
    def wave(n, f, a): v = nd.gaussian_filter1d(g.standard_normal(n + 80 * K), f * K, mode='wrap')[40 * K:40 * K + n]; return (v / v.std() * a).astype(np.float32)
    t = 1.8 + np.abs(wave(nx, 34, .55)) + np.abs(wave(nx, 1.6, .16)); b = h - 1.8 - np.abs(wave(nx, 40, .55)) - np.abs(wave(nx, 1.6, .16)); l = 1.6 + np.abs(wave(ny, 5, .5)) + np.abs(wave(ny, .8, .22)); r = w - 1.6 - np.abs(wave(ny, 5, .5)) - np.abs(wave(ny, .8, .22))
    for _ in range(3 if not butt else 1): q = g.uniform(.12, .95) * w; k = g.uniform(1., 1.9); e = np.exp(-((x[0] - q) / g.uniform(.7, 1.6)) ** 2) * k; t, b = (t + e, b) if g.random() < .5 else (t, b - e)      # small tears
    R0 = 5.; dx = np.minimum(x - l[:, None], r[:, None] - x); dy = np.minimum(y - t[None], b[None] - y); d = np.where((dx < R0) & (dy < R0), R0 - np.hypot(R0 - dx, R0 - dy), np.minimum(dx, dy))
    holes = [HOLE] if not butt else [17, w - 17]; hd = np.min([np.hypot(x - q, y - h / 2) for q in holes], 0); d = np.minimum(d, hd - 2.7)
    drift = nd.gaussian_filter1d(g.standard_normal(nx), 60 * K); drift = drift / drift.std() * .8; u = (y + drift[None]) / 2.35; vein = np.exp(-((((u + .5) % 1) - .5) / .13) ** 2); tone = g.uniform(.25, 1., 64)[np.round(u).astype(int) % 64]; n = lambda fx, fy, k: _n(ny, nx, fx, fy, seed * 10 + k); vein = vein * tone * np.clip(.72 + .3 * n(26, 2, 1), .1, 1.2)
    fib = n(34, .35, 2); cloud = n(60, 16, 3); fine = n(1.2, 1.2, 4); H = 1.5 * np.sqrt(np.clip(1 - (1 - np.clip(d / 2.6, 0, 1)) ** 2, 0, 1)) + .16 * vein + .05 * fib + .32 * n(70, 13, 5) + .03 * fine
    C = np.broadcast_to(np.array(lin(col), np.float32), (ny, nx, 3)).copy(); mx = lambda C, a, to: C * (1 - np.clip(a, 0, 1)[..., None]) + np.array(lin(to), np.float32) * np.clip(a, 0, 1)[..., None]
    C = C * (1 + .06 * cloud + .05 * fib + .025 * fine)[..., None]; C = mx(C, .20 * vein, '#a5803f'); C = mx(C, .30 * np.clip(n(40, 1.1, 6) - 1.3, 0, 1), '#8d6430'); C = mx(C, .5 * np.clip(n(3.2, 2.2, 7) - 2.75, 0, 1), '#7a5024')
    C = mx(C, dark * .62 * np.clip(1 - (d + 1.6 * n(9, 3, 8)) / 7.5, 0, 1) ** 1.5, '#7a4a1e'); C = mx(C, dark * .6 * np.clip(1 - (d + .5 * n(3, 1.4, 9)) / 1.9, 0, 1), '#4a2a10'); A = np.clip(d / .5 + .5, 0, 1)
    if butt:
        for a, z in ((5.6, .85), (8.0, .38)): i = (np.abs(np.maximum(np.abs(x - w / 2) - (w / 2 - 29), np.abs(y - h / 2) - (h / 2 - 1.6)) + a) < z); e = nd.gaussian_filter(i.astype(np.float32), .16 * K); H -= .7 * e; C = mx(C, .92 * e, '#8f2413')
        for q, sg in zip(holes, (-1, 1)):      # the cord lies from the hole over the end of the leaf
            along_ = (x - q) * sg; on = (along_ > -1.2) & (along_ < 14.5) & (np.abs(y - h / 2) < 2.5); v = np.clip((y - h / 2) / 2.5, -1, 1); tw = .5 + .5 * np.sin((along_ * 1.5 + v * 1.9) * 1.5); z = 1.7 + 2.3 * np.sqrt(np.clip(1 - v * v, 0, 1)) - .5 * tw; H = np.where(on, z, H); C = np.where(on[..., None], np.array(lin('#a32a18'), np.float32) * (.62 + .5 * tw)[..., None], C); A = np.where(on, np.clip((2.5 - np.abs(y - h / 2)) / .4, 0, 1), A)
    return H.astype(np.float32), np.clip(C, 0, 1).astype(np.float32), A.astype(np.float32)


def _n(ny, nx, fx, fy, seed):
    """Unevenness, features fx by fy px, spread one."""
    g = np.random.default_rng(seed + 500); q = 4 if min(fx, fy) > 2 else 1; a = nd.gaussian_filter(g.standard_normal((ny // q + 2, nx // q + 2)), (fy * K / 2.4 / q, fx * K / 2.4 / q)); a = nd.zoom(a, q, order=1)[:ny, :nx] if q > 1 else a[:ny, :nx]; return (a / a.std()).astype(np.float32)


def leaves(name, out):
    H, C, A = leaf(name); wt = carve.weather; carve.colours, carve.weather = (lambda *a: C), (lambda H: nd.gaussian_filter(H, .1 * K))
    try: L = blender(np.where(A > 0, H, -.5), None, 0, name, out, sun=2.7, sky=.62)
    finally: carve.colours, carve.weather = colours, wt
    im = clear(L, A, 2, name, .25, .6, False); st = {'': im}
    if name == 'leaf_button':      # lighter and warmer under the hand; pressed: darker, and one step down
        v = np.asarray(im).astype(np.float32); f = lambda m, up: Image.fromarray(np.concatenate([np.clip(255 * np.clip(v[..., :3] / 255, 0, 1) ** up * np.array(m), 0, 255), v[..., 3:]], -1).astype(np.uint8)); st['_hover'] = f((1.05, 1.03, .96), .84); q = f((.86, .82, .76), 1.12); st['_down'] = Image.new('RGBA', q.size); st['_down'].paste(q, (0, 2))
    for k, i in st.items(): i.save(os.path.join(out, name + k + '.png')); i.save(os.path.join(out, name + k + '.webp'), quality=84, method=6); print(name + k, i.size, flush=True)


# ------------------------------------------------------------------ the signs, 100 units wide and high, foot at 0
def food(c):
    """A sheaf of rice, tied."""
    for a, l in ((152, 40), (28, 40)): c.leaf(50, 30, a, l, 13, GREEN, None, 3, curl=-10 if a > 90 else 10)
    for tx, ty, b in ((14, 74, -14), (86, 74, 14), (50, 92, 0)):
        c.limb([(50, 12), (50 + b * .5, 44), (tx - b * .2, ty - 20)], [5, 4.4], GREEN, 3)
        d = unit((50 + b * .9, 44), (tx, ty)); n = (-d[1], d[0]); a = math.degrees(math.atan2(d[1], d[0]))
        for i in range(4):
            for e in (-1, 1): p = add(add((tx, ty), d, -30 + i * 9), n, e * 3.2); c.leaf(p[0], p[1], a + e * 26, 15, 10, OCHRE, None, 3)
        c.leaf(tx + d[0] * 2, ty + d[1] * 2, a, 15, 10, OCHRE, None, 3)
    c.poly([(34, 2, 1), (43, 27), (57, 27), (66, 2, 1), (50, 6)], GREEN, 3, 4); c.limb([(39, 27), (61, 27)], [11], REDS, 4)


def wood(c):
    """Three felled logs."""
    for x, y in ((25, 24), (62, 24), (43, 56)):
        c.poly([(x - 2, y + 18), (x + 26, y + 29), (x + 38, y + 14), (x + 32, y - 4), (x + 4, y - 18)], UMBER, 4, 6); c.cut([(x + 17, y + 14), (x + 32, y + 20)], 1.1); c.cut([(x + 20, y + 3), (x + 35, y + 9)], 1.1)
        e = c.disc(x, y, 17.5, 18.5, OCHRE, 3, 3); [c.cut([(x + r * cos(t), y + r * 1.05 * sin(t)) for t in np.linspace(.4, 6.0, 14)], 1.3, e) for r in (10.5, 4.6)]


def stone(c):
    """Three dressed blocks."""
    for x, y in ((4, 6), (51, 6), (27, 41)):
        w, h, d = 40, 27, 9; c.poly([(x, y + h, 1), (x + d, y + h + d, 1), (x + w + 5, y + h + d, 1), (x + w, y + h, 1)], LIME, 3, 3); c.poly([(x + w, y, 1), (x + w + 5, y + 7, 1), (x + w + 5, y + h + d, 1), (x + w, y + h, 1)], UMBER, 3, 3)
        f = c.poly([(x, y, 1), (x + w, y, 1), (x + w, y + h, 1), (x, y + h, 1)], CLAY, 3, 4)
        for i in range(3): c.cut([(x + 8 + i * 10, y + 7), (x + 14 + i * 10, y + 19)], 1.2, f, sub=False)


def coins(c, x, y, n, r=19):
    for i in range(n): e = c.disc(x, y + i * 8.5, r, r * .42, OCHRE, 3, 3)
    c.on(c.shape(('disc', x, y + (n - 1) * 8.5, r * .55, r * .2)), REDS, e, .5, 1)


def gold(c):
    """Stacks of coins and one that stands before them, a flower struck on it."""
    coins(c, 24, 12, 5); coins(c, 74, 12, 8); e = c.disc(47, 27, 25, 25, OCHRE, 4, 4, ink=1.5); c.on(c.shape(('disc', 47, 27, 18.5)), REDS, e, .5, 1); c.flower(47, 27, 15.5, 8, OCHRE, OCHRE, e, .8, inner=.34)


def bust(c, x, y, k, cloth, robe, hat='turban', **kw):
    with c.at(x, y, 0, k): c.poly([(-21, -22, 1), (-19, -8), (-8, -1), (5, -1), (15, -8), (18, -22, 1)], robe, 4, 6); c.limb([(-1, -3), (-1, 5)], [9], OCHRE, 3, ink=0); head(c, hat, cloth, OCHRE, small=True, **kw)


def people(c):
    """Two men and a woman."""
    bust(c, 23, 50, 1.55, REDS, GREEN); bust(c, 80, 50, 1.55, LAPIS, REDS); bust(c, 51, 25, 2.1, OCHRE, REDS, 'hair', woman=True, moustache=False)


def spear(c, x, y0, y1, col=UMBER, w=5):
    c.limb([(x, y0), (x, y1 - 18)], [w], col, 3); c.poly([(x, y1, 1), (x + 7, y1 - 14), (x + 3, y1 - 22, 1), (x - 3, y1 - 22, 1), (x - 7, y1 - 14)], LAPIS, 3, 3)


def shield(c, x, y, r, col=REDS):
    e = c.disc(x, y, r, r, col, 4, 5, ink=1.5); c.rib([(x + r * .84 * cos(t), y + r * .84 * sin(t)) for t in np.linspace(0, 2 * pi, 30)], 1.8, OCHRE, e, 1, .6); c.on(c.shape(('disc', x, y, r * .26)), OCHRE, e, 1, 2, 1.2)
    for i in range(5): a = pi / 2 + i * 2 * pi / 5; c.on(c.shape(('disc', x + r * .54 * cos(a), y + r * .54 * sin(a), r * .11)), OCHRE, e, 1, 1, .8)
    return e


def army(c):
    """A shield before a stand of three spears."""
    spear(c, 22, 2, 90); spear(c, 78, 2, 90); spear(c, 50, 2, 100); shield(c, 50, 38, 34)


def trained(c):
    """A young soldier swings his practice sword at the post bound with straw."""
    c.limb([(83, 8), (83, 84)], [10], UMBER, 4); c.poly([(73, 2, 1), (93, 2, 1), (90, 9, 1), (76, 9, 1)], CLAY, 3, 3)
    for y in (32, 49, 66): f = c.poly([(74, y - 7), (74, y + 7), (92, y + 7), (92, y - 7)], OCHRE, 4, 5); c.cut([(74, y - 2), (83, y - 4), (92, y - 2)], 1.2, f)
    with c.at(38, 0, 0, .81): man(c, far=((21, 62), (33, 70)), near=((-23, 84), (-13, 102)), fl=((10, 30), (17, 6), 0), nl=((-6, 28), (-15, 5), 0), hat='crownless', cloth=REDS, trim=LAPIS, kn=REDS, coat=LAPIS, moustache=False, small=True, turns=(20, 60)); head_cap(c)
    c.limb([(28, 78), (5, 97)], [6.6], UMBER, 4, ink=1.3); c.limb([(20, 79), (27, 87)], [4], OCHRE, 3); c.disc(27.6, 78.6, 4.6, 4.6, OCHRE, 3)


def head_cap(c):
    """A cap close to the skull: he is young and has no turban of rank yet."""
    with c.at(1.6, 81.5, 0, 1.36):
        c.poly([(-10.5, 15), (-3, 16), (-3, 8), (-5, 3), (-10, 3), (-12, 8)], UMBER, 3, 3)
        f = c.poly([(-6, 4), (-2, 1.6, 1), (4.6, .2), (6.4, 3.4, 1), (7.4, 5.4, 1), (10.6, 8), (8.6, 13), (8, 18), (-4, 18), (-5, 10)], OCHRE, 4, 5); c.cut([(3.2, 5), (7, 5)], .9, f); c.pit(5, 11, .9, f, WORD)
        c.poly([(-11, 14.6, 1), (-10.6, 20), (-3, 25.6), (6, 23.6), (10.4, 16, 1), (10, 14.6, 1)], REDS, 4, 5); c.limb([(-11, 15), (10.4, 15)], [3.2], OCHRE, 3)


def lost(c):
    """A banner whose staff is broken; it sinks to the ground."""
    c.limb([(9, 2), (13, 50)], [8], UMBER, 3); c.poly([(6, 47, 1), (10, 64, 1), (14, 54, 1), (20, 60, 1), (18, 45, 1)], UMBER, 3, 3)
    c.limb([(22, 76), (92, 38)], [8], UMBER, 3); c.poly([(88, 48, 1), (100, 34, 1), (82, 34, 1)], LAPIS, 3, 3)
    f = c.poly([(26, 73, 1), (74, 47, 1), (79, 26), (73, 4, 1), (60, 14), (50, 2, 1), (38, 15), (28, 3, 1), (23, 30)], REDS, 4, 6); c.cut([(41, 62), (39, 38), (41, 19)], 1.4, f); c.cut([(58, 53), (58, 34), (62, 17)], 1.4, f); c.rib([(27, 66), (50, 53), (75, 40)], 2.6, OCHRE, f, 1, .5)


def beat(c):
    """A sabre has split a shield."""
    x, y, r = 50, 44, 40; e = 4.5; L = [(x + r * cos(t) - e, y + r * sin(t) + 3) for t in np.linspace(math.radians(110), math.radians(262), 14)]; R_ = [(x + r * cos(t) + e, y + r * sin(t) - 3) for t in np.linspace(math.radians(-76), math.radians(76), 14)]
    a = c.poly([(*L[0], 1), *L[1:-1], (*L[-1], 1), (48, 22, 1), (40, 30, 1), (47, 46, 1), (37, 58, 1), (43, 70, 1)], REDS, 4, 5, ink=1.4); b = c.poly([(*R_[0], 1), *R_[1:-1], (*R_[-1], 1), (54, 64, 1), (48, 54, 1), (58, 40, 1), (51, 26, 1), (58, 16, 1)], REDS, 4, 5, ink=1.4)
    for f, s, d in ((a, -1, 3), (b, 1, -3)): c.rib([(x + s * e + r * .82 * cos(t), y + d + r * .82 * sin(t)) for t in (np.linspace(1.95, 4.4, 20) if s < 0 else np.linspace(-1.15, 1.15, 20))], 1.8, OCHRE, f, 1, .6); [c.on(c.shape(('disc', x + s * (e + 21), y + d + q, 4.2)), OCHRE, f, 1, 1.4, .8) for q in (-11, 11)]
    c.poly([(97, 98, 1), (84, 97), (62, 80), (45, 56), (37, 38, 1), (44, 35, 1), (55, 51), (71, 73), (90, 90)], LAPIS, 4, 3, ink=1.6); c.limb([(31, 42), (50, 31)], [6], OCHRE, 4, ink=1.4); c.limb([(39, 35), (33, 23)], [7], UMBER, 4, ink=1.2); c.disc(31.6, 20, 6, 6, OCHRE, 4, ink=1.2)


def house(c, whole=True, ox=0, k=1.):
    with c.at(ox, 0, 0, k):
        c.poly([(4, 2, 1), (96, 2, 1), (96, 12, 1), (4, 12, 1)], CLAY, 3, 3)
        if whole:
            c.poly([(14, 12, 1), (86, 12, 1), (86, 52, 1), (14, 52, 1)], OCHRE, 3, 4); [c.disc(x, 88, 3.6, 7, UMBER, 3) for x in (32, 50, 68)]
            f = c.poly([(4, 50, 1), (8, 66), (24, 82), (50, 86), (76, 82), (92, 66), (96, 50, 1)], REDS, 4, 6); [c.cut([(50 + q * 13, 53), (50 + q * 11, 80)], 1.2, f) for q in (-3, -2, -1, 0, 1, 2, 3)]; c.limb([(5, 50), (95, 50)], [5], UMBER, 3)
            for x in (26, 74): c.poly([(x - 6, 26, 1), (x + 6, 26, 1), (x + 6, 40, 1), (x - 6, 40, 1)], WORD, 1, 2)
        else:
            c.poly([(12, 12, 1), (14, 60, 1), (20, 54, 1), (26, 63, 1), (31, 50, 1), (38, 46, 1), (42, 34, 1), (58, 30, 1), (63, 38, 1), (69, 30, 1), (75, 33, 1), (86, 22, 1), (86, 12, 1)], OCHRE, 3, 4); c.poly([(20, 26, 1), (32, 26, 1), (32, 40, 1), (20, 40, 1)], WORD, 1, 2)
        c.poly([(42, 12, 1), (58, 12, 1), (58, 30 if whole else 24, 1), (50, 37 if whole else 28), (42, 30 if whole else 24, 1)], WORD, 1, 3)


def raised(c): house(c)


def gone(c):
    """The same house without its roof: high broken walls, tiles and stones between them."""
    c.poly([(5, 2, 1), (6, 70, 1), (13, 64, 1), (19, 82, 1), (28, 74, 1), (31, 58, 1), (39, 54, 1), (41, 36, 1), (48, 30, 1), (50, 2, 1)], OCHRE, 4, 4, ink=1.3); c.poly([(15, 30, 1), (30, 30, 1), (30, 49, 1), (15, 49, 1)], WORD, 1, 2)
    c.poly([(64, 2, 1), (62, 28, 1), (70, 34, 1), (72, 48, 1), (80, 44, 1), (85, 60, 1), (94, 52, 1), (95, 2, 1)], OCHRE, 4, 4, ink=1.3)
    f = c.poly([(24, 2, 1), (34, 15), (48, 27), (58, 25), (72, 13), (82, 2, 1)], REDS, 4, 6, ink=1.3); [c.cut([(x, 5), (x + d, 19)], 1.2, f, sub=False) for x, d in ((40, 4), (52, 1), (64, -3))]
    for x, y, r in ((13, 6, 9), (90, 6, 9), (74, 6, 6)): c.poly([(x - r, y - r * .6, 1), (x - r * .7, y + r * .5), (x + r * .1, y + r * .8), (x + r, y + r * .1), (x + r * .8, y - r * .7, 1)], CLAY, 3, 4)


def razed(c):
    """And the same in flames: they stand up behind what is left of the walls."""
    for x, y, q in ((26, 32, .72), (77, 22, .80), (52, 26, 1.0)):
        with c.at(x, y, 0, q): c.poly([(-15, 0), (-20, 16), (-12, 32), (-13, 46, 1), (-3, 39), (2, 56), (-1, 74, 1), (12, 58), (12, 42), (18, 48, 1), (20, 28), (17, 8), (8, -3), (-6, -3)], REDS, 4, 6, ink=1.3); c.poly([(-7, 1), (-10, 17), (-3, 31), (-1, 46, 1), (6, 32), (11, 18), (7, 1), (0, -2)], OCHRE, 3, 4, ink=.9)
    c.poly([(8, 2, 1), (8, 50, 1), (16, 44, 1), (24, 52, 1), (30, 40, 1), (40, 36, 1), (48, 28, 1), (60, 32, 1), (66, 24, 1), (78, 34, 1), (84, 28, 1), (92, 36, 1), (92, 2, 1)], CLAY, 4, 4, ink=1.4); c.poly([(42, 2, 1), (58, 2, 1), (58, 17, 1), (50, 22), (42, 17, 1)], WORD, 1, 2); c.poly([(16, 18, 1), (28, 18, 1), (28, 31, 1), (16, 31, 1)], WORD, 1, 2)


def learned(c):
    """Written palm leaves on their cord, and the iron pen."""
    for i, y in enumerate((14, 34, 54)):
        x = (4, 0, 5)[i]; f = c.poly([(x, y - 8, 1), (x + 90, y - 8, 1), (x + 94, y), (x + 90, y + 8, 1), (x, y + 8, 1), (x - 3, y)], OCHRE, 3, 4)
        for q in (3, -3): [c.cut([(x + a, y + q), (x + b, y + q)], 1.5, f, d=1, sub=False, taper=False) for a, b in ((7, 20), (24, 38), (56, 68), (72, 86))]
    c.limb([(47, 2), (47, 66)], [4.6], REDS, 3); c.disc(47, 34, 5.4, 5.4, REDS, 3)
    c.limb([(56, 72), (90, 95)], [7.4, 6], LAPIS, 4); c.poly([(58, 77, 1), (43, 64, 1), (62, 70, 1)], UMBER, 3, 2)


def age(c):
    """Steps that go up, a pennant on the highest."""
    for i in range(4): c.poly([(3 + i * 23, 2, 1), (3 + i * 23 + 25, 2, 1), (3 + i * 23 + 25, 16 + i * 13, 1), (3 + i * 23, 16 + i * 13, 1)], (CLAY, OCHRE, CLAY, OCHRE)[i], 3, 4)
    c.limb([(84, 55), (84, 98)], [4.6], UMBER, 3); c.poly([(82, 97, 1), (46, 90, 1), (56, 83, 1), (46, 74, 1), (82, 72, 1)], REDS, 4, 4)


SIGNS = dict(food=food, wood=wood, stone=stone, gold=gold, people=people, army=army, trained=trained, lost=lost, beat=beat, raised=raised, gone=gone, razed=razed, learned=learned, age=age)
NAMES = [f + '_' + s for s in 'ab' for f in FIGURES] + ['sign_' + k for k in SIGNS]


def work(name):
    """The heights, the colours by number, the cover and the palette of one piece; 8 samples to a px, 2 pixels of the file to a px."""
    if name.startswith('sign_'):
        c = Cut(52, 52, 1.8, 50.4, .484); SIGNS[name[5:]](c); m = c.M; d = nd.distance_transform_edt(~m) / K
        H = np.where(m, -1.2 - .62 * np.clip(c.H, -1, 9), 0.); ink = m & (c.P == INK); t = max(2, int(.75 * K)); wide = nd.distance_transform_edt(~(nd.distance_transform_edt(ink) > t)) < t + 1; wide &= ink; c.P[wide] = WORD; H = np.where(ink & ~wide, -.5, H); P = np.where(m, c.P, GROUND_).astype(np.uint8); A = np.clip((1.15 - d) / .5, 0, 1)      # a lip of bare stone round the hollow, running out to nothing
        return H.astype(np.float32), P, A, 8
    f, s = name.split('_'); w = block(OLD_NAME[f], FIGURES[f][1]); m = w.M; e = nd.distance_transform_edt(~m) / K; H = np.where(m, w.H, -4.); return H.astype(np.float32), np.where(m, w.P, INK).astype(np.uint8), (e < .75) * 1., 6 if s == 'a' else 7
OLD_NAME = {k: v[0] for k, v in FIGURES.items()}


def crop(name, im):
    """A figure is cut close at the sides and above; below it ends where the feet stand."""
    if name.startswith('sign_'): return im
    a = np.asarray(im)[..., 3] > 20; xs, ys = np.where(a.any(0))[0], np.where(a.any(1))[0]; return im.crop((int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1))


def clear(L, A, f, name, sharp, r, close=True):
    al = Image.fromarray(A.astype(np.float32), 'F').resize((round(A.shape[1] * 2 / K), round(A.shape[0] * 2 / K)), Image.BOX); im = shrink(L, f, sharp, r) if f > 1 else Image.fromarray(to8(L)); im.putalpha(Image.fromarray((np.clip(np.asarray(al), 0, 1) * 255 + .5).astype(np.uint8))); return crop(name, im) if close else im


def one(name, out, quick=False):
    H, P, A, pal = work(name)
    if quick: L = (preview(H, P, pal) / 255.) ** 2.2; im = clear(L.astype(np.float32), A, K / 2, name, .3, .6); im.save(os.path.join(out, 'q_%s.png' % name)); return im
    im = clear(blender(H, P, pal, name, out, sun=3.3, sky=.42), A, 2, name, .30, .6); im.save(os.path.join(out, name + '.png')); im.save(os.path.join(out, name + '.webp'), quality=84, method=6); print(name, im.size, flush=True); return im


def ground(w, h, col, seed):
    g = np.random.default_rng(seed); n = nd.gaussian_filter(g.standard_normal((h, w)), 1.) * 9 + nd.gaussian_filter(g.standard_normal((h, w)), 14) * 150; return Image.fromarray(np.clip(np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)]) + n[..., None], 0, 255).astype(np.uint8))


def sheet(out, q=''):
    I = {n: Image.open(os.path.join(out, q + n + '.png')) for n in NAMES if os.path.exists(os.path.join(out, q + n + '.png'))}; W = 1720; o = Image.new('RGB', (W, 1230)); o.paste(ground(W, 480, '#c9a06c', 1), (0, 0)); o.paste(ground(W, 375, '#c9a06c', 2), (0, 480)); o.paste(ground(W, 375, '#e3cb94', 3), (0, 855)); d = ImageDraw.Draw(o); T = lambda x, y, t: d.text((x, y), t, fill='#3a1c10')
    def row(ns, x, y, k, gap):
        for n in ns:
            if n in I: i = I[n]; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS) if k != 1 else i; o.paste(i, (int(x), int(y - i.height)), i); x += i.width + gap
        return x
    T(16, 8, 'figures, full size (elephant 160 high)'); x = row(['man_a', 'horse_a', 'elephant_a'], 20, 195, 1, 18); row(['man_b', 'horse_b', 'elephant_b'], x + 60, 195, 1, 18)
    army = ['man_%s'] * 5 + ['horse_%s'] * 4 + ['elephant_%s'] * 3
    for j, s in enumerate('ab'): T(16, 212 + j * 128, 'twelve at 60 %'); row([a % s for a in army], 20, 330 + j * 128, .6, 6); T(1010, 212 + j * 128, 'and at 35 %'); row([a % s for a in army], 1010, 330 + j * 128, .35, 4)
    S = ['sign_' + k for k in SIGNS]
    for y in (480, 855):
        T(16, y + 6, 'signs, 104 x 104, on ' + ('stone' if y == 480 else 'leaf'))
        for i, n in enumerate(S):
            if n in I: o.paste(I[n], (20 + i * 121, y + 28), I[n])
            T(24 + i * 121, y + 136, n[5:])
        T(16, y + 160, '52'); row(S, 50, y + 225, .5, 30); T(16, y + 250, '40'); row(S, 50, y + 292, 40 / 104, 30); T(16, y + 315, '26'); row(S, 50, y + 350, .25, 30)
    o.save(os.path.join(out, q + 'sheet.png')); print(o.size)


def leafsheet(out):
    I = lambda n: Image.open(os.path.join(out, n + '.png')); o = ground(1820, 640, '#c9a06c', 5); o = o.convert('RGB'); d = ImageDraw.Draw(o); S = ['sign_' + k for k in SIGNS]
    def lay(n, x, y, k=1):
        i = I(n); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS) if k != 1 else i; o.paste(i, (x, y), i)
    lay('leaf', 30, 20); lay('leaf_low', 30, 140); lay('leaf', 30, 250); lay('leaf_low', 30, 362)
    f = lambda z: __import__('PIL.ImageFont', fromlist=['x']).load_default(z); lay('sign_food', 130, 262, .77); d.text((260, 280), 'Food gathered', fill='#3a1c10', font=f(38)); d.text((900, 280), '12 450', fill='#8a2412', font=f(42)); d.text((1300, 280), '9 870', fill='#1f3f86', font=f(42)); lay('sign_gone', 130, 372, .62); d.text((260, 384), 'Buildings lost', fill='#3a1c10', font=f(34))
    for j, n in enumerate(('leaf_button', 'leaf_button_hover', 'leaf_button_down')): lay(n, 30 + j * 600, 480); d.text((240 + j * 600, 512 + 2 * (j == 2)), 'Play again', fill='#3a1c10', font=f(38))
    o.save(os.path.join(out, 'leafsheet.png'))


if __name__ == '__main__':
    out, what = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); n, _, a = what.partition(':')
    if n == 'draft': [one(k, out, True) for k in (a.split(',') if a and a != 'all' else NAMES)]; sheet(out, 'q_')
    if n == 'cut': [one(k, out) for k in (NAMES if a in ('', 'all') else a.split(','))]
    if n == 'leaves': [leaves(k, out) for k in (a.split(',') if a else LEAVES)]
    if n == 'sheet': sheet(out)
    if n == 'leafsheet': leafsheet(out)
