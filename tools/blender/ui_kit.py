"""The gate of the first screen, and small pieces every age shares. The stone of the play screen is in hall.py.

    python3 tools/blender/ui_kit.py <outdir> all          everything
    python3 tools/blender/ui_kit.py <outdir> beam,badge   some of it (see PARTS at the end)

beam, post and capital are packed by hall.py ("pack"); plaque and gate are cut again there in the stone of each age.
2 picture pixels per screen pixel. Borders are cut in nine by css/game.css.
"""
from relief import *

# ground colour, dirt, rubbed edges, specks
STONE = {1: ('#4e2f1b', '#140904', '#825a36', None), 2: ('#937c60', '#2e1f14', '#dcc8a6', '#b69e7c'), 3: ('#5f5a55', '#131216', '#8d867c', '#7b7268'), 4: ('#8a4030', '#1c0907', '#ead2be', '#a95d45')}
COPPER, COPPER_L, VERD, LEAF = '#6f3a20', '#c98450', '#3d6152', '#b99a6c'


def stone(s, age, amp=None, up=None):
    """up: the parts that stand upright, where the grain of timber runs the other way."""
    c, d, l, sp = STONE[age]; grain = lambda a, b, q: s.noise(a, b, seed=q) if up is None else np.where(up, s.noise(b, a, seed=q), s.noise(a, b, seed=q))
    if age == 1:      # timber: the grain runs along the piece
        s.H += .5 * grain(60, 1.6, 11) + .25 * grain(90, .8, 12) - .9 * np.clip(grain(70, 1.1, 13) - 1.6, 0, 1); s.rough(.22, .7)
    else: s.rough(amp or (.24 if age == 2 else .3), .9)
    s.grade(c, d, l, .16 if age != 1 else .13, .72, .34, sp)
    if age == 1: s.C *= (1 + .13 * grain(80, 1.3, 14))[..., None]


# ------------------------------------------------------------------ figures in relief
def elephant(s, x, y, k, z=0., h=9., flip=False, trunk='down', keep=None):
    """Walking elephant, k picture pixels per hundredth of its length; x, y is the ground under its middle."""
    f = -1 if flip else 1; P = lambda pts: [(x + f * (a - 50) * k, y - b * k) for a, b in pts]; H = h
    def part(pts, hh, r, zz, sub=5): M = s.poly(P(pts), sub); M = M if keep is None else M & keep; s.lay(M, hh, r * k, z + zz); return M
    part([(24, 34), (36, 34), (35, 18), (37, 2), (27, 2), (26, 16)], H * .4, 5, 0); part([(60, 34), (71, 34), (71, 16), (74, 2), (63, 2), (61, 18)], H * .4, 5, 0)
    part([(10, 42), (12, 58), (24, 68), (40, 70), (56, 69), (68, 68), (74, 56), (72, 38), (58, 29), (40, 27), (22, 29)], H, 19, .5)
    part([(13, 44), (27, 48), (30, 30), (25, 16), (27, 1), (14, 1), (14, 14), (11, 30)], H * .8, 7, 2.2); part([(54, 40), (70, 42), (68, 22), (68, 1), (56, 1), (56, 20)], H * .8, 7, 2.2)
    q = [(12, 55), (7, 46), (6, 34), (8, 24)]; M = s.line(P(q), 2.6 * k); s.lay(M if keep is None else M & keep, 2, 1.2 * k, z + 1)
    q = {'down': [(88, 54), (95, 44), (95, 28), (92, 14), (95, 5), (100, 6)], 'up': [(88, 54), (97, 48), (104, 54), (106, 68), (102, 80), (97, 84)], 'curl': [(88, 54), (95, 42), (95, 24), (89, 13), (82, 15), (83, 21)]}[trunk]
    M = s.line(P(q), 11 * k, taper=.62); M = M if keep is None else M & keep; s.lay(M, H * .75, 5 * k, z + 2.4)
    for i in range(2, 38, 3): a = spline(q, 8)[min(i, 39)]; s.cut(s.disc(*P([tuple(a)])[0], 3.4 * k, .5 * k) & M, .8, .5)
    part([(66, 60), (70, 74), (80, 80), (89, 74), (94, 62), (92, 50), (84, 44), (74, 46)], H * 1.05, 13, 2.6)
    M = s.line(P([(88, 48), (95, 43), (102, 45)]), 3.2 * k, taper=.6); s.lay(M if keep is None else M & keep, 3, 1.5 * k, z + H * .8)
    part([(62, 70), (71, 74), (77, 66), (76, 52), (72, 40), (66, 42), (59, 54)], H * .55, 5, 2.6 + H * .72); s.cut(s.poly(P([(65, 67), (71, 69), (73, 62), (72, 52), (69, 46), (64, 55)]), 5), 1.5, 4 * k)
    s.cut(s.disc(*P([(85, 63)])[0], 1.7 * k), 2, 1)
    C = part([(28, 69), (50, 71), (52, 45), (50, 38), (32, 38), (27, 46)], 2, 2, H * .86); s.cut(s.line(P([(30, 42), (50, 42)]), 1.2 * k, 0) & C, 1.4, .7); s.cut(s.line(P([(30, 47), (51, 47)]), 1.2 * k, 0) & C, 1.4, .7)
    for i in range(4): s.lay(s.disc(*P([(33 + i * 5.4, 56)])[0], 1.9 * k), 1.6, 1, z + H * .86 + 1.6)


def goose(s, x, y, k, z=0., h=6., flip=False):
    """Wild goose in step, as in the friezes under the capitals."""
    f = -1 if flip else 1; P = lambda pts: [(x + f * (a - 50) * k, y - b * k) for a, b in pts]
    for q in ([(48, 22), (46, 10), (50, 2), (58, 1)], [(56, 22), (62, 11), (60, 2), (68, 2)]): s.lay(s.line(P(q), 4 * k), 2.5, 2 * k, z)
    s.lay(s.poly(P([(4, 46), (22, 28), (46, 19), (68, 24), (80, 38), (76, 50), (56, 52), (34, 48), (16, 54)]), 5), h, 14 * k, z)
    s.lay(s.line(P([(70, 38), (82, 50), (80, 66), (74, 80), (82, 90)]), 12 * k, taper=.35), h * .8, 6 * k, z + 1); s.lay(s.disc(*P([(83, 90)])[0], 8.5 * k, 7 * k), h * .8, 6 * k, z + 1.6); s.lay(s.poly(P([(88, 95), (102, 87), (89, 85)])), 2.5, 2 * k, z + 1.5)
    s.cut(s.disc(*P([(85, 91)])[0], 1.8 * k), 2, 1)
    for i in range(4): s.lay(s.poly(P([(60 - i * 3, 46 - i * 4), (40, 47 - i * 4), (10 + i * 3, 50 - i * 5), (34, 40 - i * 4), (56 - i * 3, 34 - i * 2)]), 4), 2.4, 4 * k, z + h * .82 - i * .5)


def beast(s, kind, x, y, k, z=0., h=9., flip=False):
    """Humped bull, trotting horse, deer or peacock in relief; x, y is the ground under its middle, k picture pixels per hundredth of its length."""
    f = -1 if flip else 1; P = lambda pts: [(x + f * (a - 50) * k, y - b * k) for a, b in pts]
    part = lambda pts, hh, r, zz, sub=5: s.lay(s.poly(P(pts), sub), h * hh, r * k, z + zz)
    limb = lambda pts, w, zz, hh=.5, taper=.45: s.lay(s.line(P(pts), w * k, taper=taper), h * hh, w * k * .5, z + zz)
    dot = lambda a, b, r: s.cut(s.disc(*P([(a, b)])[0], r * k), 1.8, 1)
    if kind == 'bull':
        for q in ([(24, 40), (22, 22), (25, 2)], [(68, 40), (72, 22), (70, 2)]): limb(q, 11, 0, .4, .35)
        part([(13, 38), (12, 56), (22, 63), (40, 60), (54, 63), (61, 77), (69, 66), (79, 60), (78, 44), (64, 31), (40, 30), (22, 32)], 1, 17, .5); limb([(18, 46), (17, 24), (15, 2)], 13, 2.4, .6, .4); limb([(61, 42), (60, 22), (61, 2)], 12, 2.4, .6, .4)
        part([(72, 50), (81, 46), (82, 32), (75, 25), (68, 36)], .5, 5, 2); part([(74, 62), (84, 68), (92, 62), (101, 49), (97, 43), (87, 47), (77, 45)], .95, 9, 2.6); limb([(84, 66), (80, 76), (86, 88)], 5, 5, .5, .7); limb([(88, 65), (91, 76), (98, 84)], 5, 4, .5, .7); limb([(80, 62), (72, 60), (67, 56)], 6, 6, .4, .3)
        limb([(13, 58), (7, 46), (8, 26)], 3, 1, .3, 0); part([(5, 27), (11, 27), (10, 13), (7, 13)], .4, 3, 1); dot(89, 60, 1.7)
        for a in (66, 70, 74, 78): s.lay(s.disc(*P([(a, 60 - (a - 66) * 1.5)])[0], 2.2 * k), 2, 1.5, z + h + 1)
    elif kind == 'horse':
        limb([(28, 46), (34, 28), (26, 14), (24, 2)], 9, 0, .4); limb([(66, 48), (74, 30), (70, 16), (72, 2)], 9, 0, .4)
        part([(15, 44), (14, 58), (26, 66), (44, 61), (60, 63), (72, 61), (74, 46), (62, 37), (42, 36), (26, 37)], 1, 14, .5); limb([(22, 50), (16, 30), (8, 18), (12, 3)], 11, 2.4, .6); limb([(66, 48), (84, 44), (84, 26)], 10, 2.4, .6)
        part([(60, 60), (72, 86), (81, 93), (90, 84), (84, 70), (75, 47)], .85, 10, 1.6); part([(78, 90), (83, 97), (91, 89), (101, 74), (96, 68), (87, 74), (80, 78)], .9, 7, 3.2); limb([(82, 95), (83, 103)], 4.5, 4, .4)
        for i in range(6): limb([(80 - i * 3.6, 95 - i * 6), (73 - i * 3.6, 90 - i * 6), (69 - i * 3.2, 82 - i * 6)], 5, 5, .4)
        for i in range(3): limb([(16, 60 - i * 2), (4 - i * 2, 56 - i * 3), (0 + i * 3, 34 - i * 3)], 6, 1 + i, .4, .5)
        part([(38, 64), (56, 65), (57, 44), (40, 42)], .3, 3, h * .85, 0); dot(89, 84, 1.7); s.cut(s.line(P([(98, 71), (84, 77), (80, 88)]), 1.2 * k, 0), 1.4, .7)
    elif kind == 'deer':
        for q in ([(26, 48), (32, 28), (28, 2)], [(62, 50), (68, 28), (64, 2)]): limb(q, 7, 0, .4, .55)
        part([(16, 46), (15, 58), (26, 65), (44, 62), (60, 65), (69, 60), (68, 50), (56, 44), (36, 42)], 1, 12, .5); limb([(21, 50), (14, 30), (18, 2)], 8, 2.2, .55, .6); limb([(63, 52), (60, 28), (58, 2)], 8, 2.2, .55, .6)
        limb([(63, 57), (71, 70), (75, 82)], 13, 1.6, .7, .4); part([(70, 82), (76, 90), (84, 88), (95, 79), (92, 75), (80, 76)], .8, 6, 3); limb([(75, 86), (65, 88)], 5, 4, .4, .5)
        for q in ([(77, 88), (70, 100), (74, 114)], [(80, 88), (84, 102), (80, 116)], [(72, 100), (64, 107)], [(84, 102), (92, 108)]): limb(q, 3.4, 3, .4, .5)
        part([(15, 60), (8, 62), (10, 52)], .4, 3, 1); dot(82, 84, 1.6); [s.cut(s.disc(*P([q])[0], 1.7 * k), 1.6, 1) for q in ((26, 57), (34, 54), (42, 57), (50, 54), (57, 57), (30, 49), (46, 49))]
    else:                 # peacock with its train down
        for i in range(7): t = i / 6; limb([(46, 42 - t * 8), (10, 40 - t * 22), (-30 - 8 * t, 26 - t * 24)], 7, .3 * i, .4, .1); s.lay(s.disc(*P([(-30 - 8 * t, 26 - t * 24)])[0], 5 * k), 4, 4 * k, z + 2); dot(-30 - 8 * t, 26 - t * 24, 2)
        for q in ([(56, 32), (54, 14), (56, 2), (66, 1)], [(62, 32), (66, 14), (66, 2), (76, 1)]): limb(q, 4, 0, .4, .2)
        part([(34, 46), (48, 26), (62, 24), (74, 38), (74, 52), (62, 56)], 1, 13, 1); limb([(68, 44), (80, 62), (77, 82), (82, 95)], 13, 1.6, .8, .5); s.lay(s.disc(*P([(83, 96)])[0], 7 * k, 6 * k), h * .7, 5 * k, z + 2.4); part([(88, 100), (100, 94), (89, 92)], .35, 2, 2, 0); dot(85, 97, 1.7)
        for a in (72, 80, 88): limb([(82, 100), (a, 116)], 1.8, 2, .3, 0); s.lay(s.disc(*P([(a, 117)])[0], 2.6 * k), 3, 2, z + 2)


# ------------------------------------------------------------------ the railing
# ------------------------------------------------------------------ copper: what can be pressed
STATES = ('', '_h', '_p', '_on', '_x')
def metal(s, c, l, d='#1d0d06', dent=.8, hollow=.7):
    """Hammered sheet: shallow round dents side by side, dark in the seams."""
    g = np.random.default_rng(3); n = int(s.w * s.h / 60); p = np.stack([g.uniform(0, s.w, n), g.uniform(0, s.h, n)], 1)
    if s.both: bx, by = s.both; p = p[: int(bx * by / 60)] % (bx, by); p = np.concatenate([p + (i * bx, j * by) for i in range(-1, 3) for j in range(-1, 4)])
    from_ = __import__('scipy.spatial', fromlist=['cKDTree']).cKDTree(p)
    r = from_.query(np.stack([s.x + s.m, s.y], -1))[0]; s.expo = .5; s.H += dent * np.clip(r / 5, 0, 1.4) ** 2 - dent * .5; s.H = nd.gaussian_filter(s.H, .7 * K) + .12 * s.noise(2, seed=2); s.grade(c, d, l, .2, hollow, .5)
    v = smooth((s.noise(10, 7, seed=15) - .9) * 1.3) * .35; low = smooth((nd.gaussian_filter(s.H, 3 * K) - s.H) * .7); s.C = s.C * (1 - (v * low)[..., None]) + np.array(lin(VERD)) * (v * low)[..., None]


def medal():
    """Round copper boss, 44 screen px, with plus or minus raised on it."""
    W = 88; c = 44
    for sign in ('in', 'out'):
        for st in ('', '_h', '_p'):
            s = Slab(W, W, seed=6, z=-10); r = np.hypot(s.x - c, s.y - c); M = r < 42.5; z = -2 if st == '_p' else 0; s.H = np.where(M, z + 5 * np.sqrt(np.clip(1 - (np.abs(r - 37.5) / 5.5) ** 2, 0, 1)), s.H); s.petals(c, c, 20, 34, 16, 4, z, 0, .96, keep=M); s.lay(s.disc(c, c, 23), 5, 6, z + 1)
            b = s.rect(c - 12, c - 3.6, c + 12, c + 3.6, 2) | (s.rect(c - 3.6, c - 12, c + 3.6, c + 12, 2) if sign == 'in' else False); s.lay(b, 4, 2.5, z + 5.5); s.A = M; metal(s, COPPER, COPPER_L, dent=.3); s.C[b] = np.array(lin('#f3cf86')); s.render('zoom_%s%s' % (sign, st), 56, .5, .25, light={'': 1, '_h': 1.4, '_p': .65}[st])


def badge():
    """Count on a shortcut: a punch-marked silver coin, or red lac when people stand idle. 20 screen px, borders 8."""
    for n, c, l in (('badge', '#8f8c84', '#e8e4d8'), ('badge_red', '#8e1f14', '#e2664a')):
        W = 40; s = Slab(W, W, seed=7, z=-8); M = s.rect(1.5, 1.5, W - 1.5, W - 1.5, 13); s.A = M; s.lay(M, 5, 5, 0); s.cut(s.rect(5, 5, W - 5, W - 5, 10), 1.8, 2); s.C[:] = lin(c); s.H += .3 * s.noise(3, seed=2); s.dirty('#1a120c', .4); s.render(n, 32, .5, .3)


def royal():
    """The mark of kings and lords on their card: the royal umbrella, crimson cloth between gilded ribs with a hanging fringe. 24 screen px."""
    W = 48; c = 24; s = Slab(W, W, seed=9, z=-9); GOLD, RED, DEEP = '#eab544', '#c02c1c', '#8e1a14'
    dome = s.poly([(c - 21, 25), (c - 18, 17), (c - 11, 10.5), (c, 8), (c + 11, 10.5), (c + 18, 17), (c + 21, 25)], 0); val = s.rect(c - 21, 24, c + 21, 31); pole = s.rect(c - 2.4, 26, c + 2.4, 45.5, 1); knob = s.disc(c, 5.5, 3.6); foot = s.disc(c, 43.5, 4, 2.6)
    figure = dome | val | pole | knob | foot; s.A = nd.binary_dilation(figure, iterations=int(2.2 * K)); s.C[:] = lin('#1a0c06')      # a dark edge, so that it is read on any picture
    s.lay(pole, 4, 2.2, -4, GOLD); s.lay(foot, 4, 2.4, -3.6, GOLD); s.lay(dome, 9, 17, -3, RED); s.lay(val, 4, 3, 0, DEEP)
    for x in (-12, 0, 12): s.lay(s.line([(c + x * .25, 9), (c + x * .8, 15), (c + x, 24)], 2.6) & dome, 1.6, 1.2, 4.5, GOLD)
    s.lay(s.rect(c - 21.5, 22.6, c + 21.5, 26.2, 1.6), 3.4, 1.7, 3, GOLD)
    for k in range(7): s.lay(s.disc(c - 18 + 6 * k, 30.6, 2.5, 3.1), 3, 2.2, 2, GOLD)
    s.lay(knob, 5, 3.4, 0, GOLD); s.expo = .9; s.render('royal', 48, .45, .3)


# ------------------------------------------------------------------ palm leaf: what is read
# ------------------------------------------------------------------ bars, focus, small things
def bars():
    """Trough of bronze, and what fills it: twisted silk in three colours. 12 screen px high."""
    W, H = 64, 24; s = Slab(W, H, seed=3, z=0); M = s.rect(0, 0, W, H, 8); s.A = M; s.lay(M, 5, 4, 0); s.cut(s.rect(4, 4, W - 4, H - 4, 5), 9, 3); s.C[:] = lin(COPPER); s.C[s.rect(5, 5, W - 5, H - 5, 5)] = lin('#120a06'); s.dirty('#120805'); s.render('trough', 32, .5, .3)
    for n, c in (('good', '#5f8f2c'), ('mid', '#d08a1e'), ('low', '#b02a18')):
        L, T, M = 32, 14, 16; s = Slab(L, T, L, M, seed=4); s.H = 6 * np.sqrt(np.clip(1 - ((s.y - T / 2) / (T / 2 + .3)) ** 2, 0, 1)) + 1.7 * np.abs(np.sin(math.pi * (s.x + s.y * .8) / 8)); s.C[:] = lin(c); s.dirty('#160a05', .55, 3); s.render('fill_' + n, 20, .5, solid=True)


def garland():
    """Mango leaves and marigolds on a cord, hung over a gate on a good day. 48 screen px a repeat, 40 high."""
    L, T, M = 192, 84, 30; s = Slab(L, T, L, M, seed=6, z=-20); s.A[:] = False; g = random.Random(4)
    cy = lambda x: 9 + 5 * abs(math.sin(math.pi * x / 96))
    for i in range(-3, 15):
        x = i * 16 + g.uniform(-1.5, 1.5) if 0 <= i < 12 else i * 16; j = i % 12; q = random.Random(j); x = i * 16 + q.uniform(-1.5, 1.5); a = -90 + q.uniform(-9, 9); l = q.uniform(44, 54); h0 = s.H.copy(); s.leafy(x, cy(x), a, l, 15, 4, 0 if j % 2 else 1.6, q.uniform(-3, 3)); m = s.H > h0; s.A |= m; s.paint(m, ('#3f6b22', '#55802a', '#36591f')[j % 3])
    for i in range(-3, 18):
        j = i % 16; x = i * 12; y = cy(x); D = s.disc(x, y, 7.4); s.A |= D; s.H = np.where(D, 5, s.H); s.petals(x, y, .5, 7.4, 9, 4, 6, j * .37, .95); s.petals(x, y, 0, 4.6, 6, 4, 8.5, j * .61, .95); s.paint(D, '#e4780c' if j % 4 < 2 else '#efb01a')
    for i in range(-1, 4):     # drops with a tassel
        x = 48 + i * 96
        for k in range(5): y = cy(x) + 13 + k * 11; D = s.disc(x, y, 6.6 - k * .35); s.A |= D; s.H = np.where(D, 7, s.H); s.petals(x, y, .5, 6.6 - k * .35, 9, 4, 8, k * .3, .95); s.petals(x, y, 0, 4, 6, 4, 10, k * .5, .95); s.paint(D, '#c4300f' if k % 2 else '#f0a818')
    s.dirty('#1c1204', .65, 4); s.render('garland', 72, .8, crop=(M, 0, L, T))


# ------------------------------------------------------------------ the gate on the title screen
def beam():
    """Cross-beam of the gate: a walk through the royal park, every animal with its own gait, between trees in their railings. 768 screen px a repeat, 76 high."""
    L, T, M = 1536, 152, 30; s = Slab(L, T, L, M, seed=21); y = s.y; s.H[:] = 3; s.flat((y > 14) & (y < 122), -7)
    s.lay((y > -9) & (y < 13), 5, 6, 2); s.lay((y > 122) & (y < 134), 5, 6, 2); s.lay((y > 136) & (y < 170), 3, 4, 0)
    for i in range(-3, L // 24 + 4): x = i * 24; s.leafy(x, 135, -90, 17, 19, 4, 2); s.leafy(x + 12, 136, -90, 12, 10, 3, 0); s.lay(s.disc(x, 6.5, 3.6), 4, 3.5, 5)
    def tree(x, kind):
        s.lay(s.line([(x, 118), (x - 1, 80), (x + 1, 62)], 7), 6, 3, -6)
        g = random.Random(kind)
        if kind == 1:     # round crown of big leaves
            for k in range(34): a, r = g.uniform(0, 6.28), 30 * math.sqrt(g.random()); s.leafy(x + r * math.cos(a), 46 + r * .8 * math.sin(a), g.uniform(0, 360), 13, 10, 4, -5 + g.uniform(0, 4))
        else:             # palm
            for a in (90, 60, 120, 32, 148, 8, 172, -20, 200): s.leafy(x, 58, a, 40, 11, 4.5, -5 + (a % 7) * .5, -7 if a < 90 else 7)
            for q in ((-5, 64), (5, 64), (0, 68)): s.lay(s.disc(x + q[0], q[1], 5), 5, 5, -2)
        for q in (-15, 0, 15): s.lay(s.rect(x + q - 3, 92, x + q + 3, 121), 3, 2.5, 0)
        for q in (98, 109): s.lay(s.rect(x - 20, q - 3, x + 20, q + 3), 2.5, 2.5, -1)
    for o in (-L, 0, L):
        tree(o + 26, 1); elephant(s, o + 132, 120, 1.2, -7, 13, trunk='down'); elephant(s, o + 236, 120, .62, -7, 9, trunk='up'); tree(o + 306, 2); beast(s, 'bull', o + 394, 120, .98, -7, 11); tree(o + 480, 1)
        beast(s, 'deer', o + 552, 120, .78, -7, 9, True); beast(s, 'deer', o + 636, 120, .84, -7, 9); tree(o + 712, 2); beast(s, 'horse', o + 806, 120, .94, -7, 11); tree(o + 900, 1); beast(s, 'peacock', o + 1010, 120, .84, -7, 9)
        elephant(s, o + 1150, 120, 1.12, -7, 13, trunk='up'); tree(o + 1246, 2); [goose(s, o + 1306 + i * 47, 120, (.6, .52, .56)[i], -7, 9) for i in range(3)]; tree(o + 1466, 1)
    stone(s, 2); s.C[s.H < -6.2] *= .5; s.render('beam', 64, solid=True)


def volute():
    """Rolled end of the beam. 76 x 76 screen px."""
    W = 152; s = Slab(W, W, seed=22, z=-20); c = 76; th = np.arctan2(s.y - c, s.x - c); r = np.hypot(s.x - c, s.y - c); M = r < 74; turns = (r / 74) ** .8 * 3.1; ph = (turns - th / (2 * math.pi)) % 1; s.A = M
    s.H = np.where(M, 1 + 7 * np.sqrt(np.clip(1 - (np.abs(ph - .5) * 2) ** 2, 0, 1)) + (74 - r) * .06, s.H); s.lotus(c, c, 24, 6, 12, 7); stone(s, 2); s.render('volute', 80)


def post():
    """Pillar of the gate: lotus discs and creeper between beaded edges. 72 screen px wide, 144 a repeat."""
    W, L, M = 144, 288, 30; s = Slab(L, W, L, M, seed=23)          # carved lying down, stood up afterwards
    y = s.y - 72; s.H = 4 - 8 * smooth((np.abs(y) - 60) / 12) ** 2; s.flat(np.abs(y) < 44, -4)
    for q in (-52, 52):
        for i in range(-3, L // 12 + 4): s.lay(s.disc(i * 12, 72 + q, 5), 5, 5, 2)
    s.lay(np.abs(np.abs(y) - 44) < 2.6, 3, 2.4, 2)
    for o in (-L, 0, L):
        for x, n in ((o + 72, 0), (o + 216, 1)):
            s.lay(s.disc(x, 72, 42), 5, 4, -4); s.lotus(x, 72, 37, .5, 14, 7) if n == 0 else (s.petals(x, 72, 14, 37, 10, 8, .5, 0, .95), s.lay(s.disc(x, 72, 15), 7, 8, 2), s.petals(x, 72, 2, 13, 8, 3, 6, 0, .95))
        for x in (o, o + 144):
            for a in (62, 118, -62, -118): s.leafy(x, 72, a, 36, 17, 5, -3.5, 4)
            s.lay(s.disc(x, 72, 9), 6, 7, -2)
    stone(s, 2); s.render('post', 88, solid=True); p = os.path.join(OUT, 'post.png'); save_png(Image.open(p).convert('RGBA').transpose(Image.ROTATE_270), p)


def capital():
    """Two elephants back to back carry the beam. 132 x 92 screen px."""
    W, H = 264, 184; s = Slab(W, H, seed=24, z=-24); ab = [s.rect(4, 2, W - 4, 22, 4), s.rect(30, 156, W - 30, 184, 6)]; s.lay(ab[0], 7, 6, -6); s.lay(ab[1], 9, 10, -8)
    for i in range(10): s.leafy(44 + i * 19.6, 182, 90, 22, 20, 4, 0)
    z0 = s.H.copy(); bell = s.poly([(70, 20), (194, 20), (186, 160), (78, 160)]); s.lay(bell, 8, 12, -16); elephant(s, 90, 158, 1.72, -14, 19, True, 'curl'); elephant(s, 174, 158, 1.72, -14, 19, False, 'curl'); s.lay(s.rect(122, 20, 142, 158), 5, 6, -2)
    s.A = nd.binary_opening(s.H > -23, iterations=2); stone(s, 2); s.render('capital', 92)


def base():
    """Foot of the pillar: a full pot with leaves over its rim, on a stepped slab. 132 x 92 screen px."""
    W, H = 264, 184; s = Slab(W, H, seed=26, z=-24); c = 132
    for i, (w, y0, y1) in enumerate(((262, 154, 184), (222, 128, 156), (182, 108, 130))): M = s.rect(c - w / 2, y0, c + w / 2, y1, 4); s.lay(M, 7, 6, -4 - i * 3)
    for i in range(12): s.lotus(11 + i * 22, 169, 9.5, 2, 8, 4) if i % 2 else s.lay(s.poly([(11 + i * 22 - 9, 169), (11 + i * 22, 160), (11 + i * 22 + 9, 169), (11 + i * 22, 178)]), 4, 4, 2)
    s.lay(s.poly([(c - 34, 34), (c + 34, 34), (c + 58, 50), (c + 80, 72), (c + 70, 98), (c + 44, 112), (c - 44, 112), (c - 70, 98), (c - 80, 72), (c - 58, 50)], 5), 24, 46, -10)
    s.lay(s.rect(c - 50, 26, c + 50, 40, 6), 9, 6, 2); s.lay(s.rect(c - 72, 0, c + 72, 28), 5, 5, -12)
    for i in range(16): s.lay(s.disc(c - 71 + i * 9.5, 73 + 5 * math.sin(math.pi * i / 15), 4), 5, 4, 8 if 2 < i < 13 else 1)
    for q in (-1, 1): s.leafy(c + q * 44, 36, -90 - q * -38, 52, 26, 6, 4, q * 5); s.leafy(c + q * 22, 38, -90 - q * -14, 32, 20, 5, 9, q * 2)
    s.leafy(c, 38, -90, 34, 20, 5, 11)
    s.A = nd.binary_opening(s.H > -23, iterations=2); stone(s, 2); s.render('base', 80)


def step():
    """Doorstep the gate stands on. 96 screen px a repeat, 22 high."""
    L, T, M = 192, 44, 24; s = Slab(L, T, L, M, seed=29); s.H = 5 - 8 * smooth((s.y - 12) / 3) ; s.lay(s.y < 13, 3, 4, 4)
    for i in range(-2, 11): s.leafy(i * 24, 42, 90, 26, 20, 5, -3); s.leafy(i * 24 + 12, 44, 90, 20, 12, 3, -4)
    stone(s, 2); s.render('step', 48, solid=True)


def plaque():
    """Panel let into the beam for the name of the game: smooth field, rope border. 9-slice, borders 14."""
    W, H = 160, 120; s = Slab(W, H, seed=25); M = s.rect(1, 1, W - 1, H - 1, 6); s.A = M; s.H = np.where(M, 2, -9); s.lay(M & ~s.rect(20, 20, W - 20, H - 20, 3), 8, 6, 2); s.flat(s.rect(22, 22, W - 22, H - 22, 2), -2)
    for i in range(-12, 13):
        for px, py, a in ((W / 2 + i * 12, 11, 0), (W / 2 + i * 12, H - 11, 0), (11, H / 2 + i * 12, 1), (W - 11, H / 2 + i * 12, 1)):
            if 8 < px < W - 8 and 8 < py < H - 8: s.lay(s.poly([(px - 7, py + 6), (px - 1, py - 6), (px + 7, py - 6), (px + 1, py + 6)] if not a else [(px + 6, py - 7), (px - 6, py - 1), (px - 6, py + 7), (px + 6, py + 1)]), 4, 3, 6)
    stone(s, 2); f = s.rect(22, 22, W - 22, H - 22, 2); s.C[f] = s.C[f] * .1 + np.array(lin('#1b1512')) * .75; s.render('plaque', 72)


# ------------------------------------------------------------------ the closed door of the pause screen
def gate():
    """Carved jamb round the door: 34 screen px of red stone. 9-slice, borders 34, runs of 96."""
    C, L = 68, 192; W = 2 * C + L; s = Slab(W, W, seed=28, z=-14); x, y = s.x, s.y; ed = np.minimum(np.minimum(x, W - x), np.minimum(y, W - y)); hole = s.rect(C, C, W - C, W - C); M = ~hole; s.A = M; s.H = np.where(M, 0, s.H)
    s.lay((ed < 9) & M, 5, 4, 0); s.lay((ed > 54) & (ed < 68) & M, 6, 6, 0); s.lay((ed > 46) & (ed < 51) & M, 3, 2.5, 0); xx = x; yy = y
    for sd in range(4):
        q = lambda t, d: ((C + t, d), (W - d, C + t), (W - C - t, W - d), (d, W - C - t))[sd]
        s.lay(s.line([q(t, 28 + 9 * math.sin(t * 2 * math.pi / 96)) for t in range(-6, L + 7, 6)], 5, 2), 5, 2.5, 0)
        for i in range(4):
            t = 24 + 48 * i; up = 1 if i % 2 == 0 else -1; b = {0: 0, 1: -90, 2: 180, 3: 90}[sd]
            if i % 2 == 0: s.lotus(*q(t, 28 - 6), 13, .5, 10, 5)
            else: [s.leafy(*q(t + dt, 38), b + a, 20, 10, 4, .5) for a, dt in ((90, 0), (125, -2), (55, 2))]
            for a, dt in ((-40 * up, 12), (-140 * up, -12)): s.leafy(*q(t + dt, 28 + 4 * up), b + a, 13, 9, 3.5, .5)
        for i in range(L // 12): s.lay(s.disc(*q(6 + i * 12, 61), 4.4), 4, 4, 4)
    for a in (34, W - 34):
        for b in (34, W - 34): s.flat(s.rect(a - 33, b - 33, a + 33, b + 33, 4), 0); s.lay(s.rect(a - 33, b - 33, a + 33, b + 33, 4), 7, 5, 0); s.lay(s.disc(a, b, 28), 4, 4, 6); s.lotus(a, b, 25, 8, 14, 7)
    stone(s, 2); s.render('gate', 96)


def shade():
    """The part of an order still to be done: every other point dark, as old screens did it."""
    a = np.zeros((4, 4, 4), np.uint8); a[..., :3] = (18, 9, 4); y, x = np.mgrid[0:4, 0:4]; a[..., 3] = np.where((x // 1 + y // 1) % 2, 235, 95); Image.fromarray(a).save(os.path.join(OUT, 'shade.png'))


def cursor(name):
    """What the pointer turns into: an arrowhead, a sword over an enemy, a sickle over goods, a mallet over a building site. 34 screen px."""
    W = 34; s = Slab(W, W, seed=4, z=-7); s.A[:] = False; D = lambda t, o: (3 + (t - o) * .7071, 3 + (t + o) * .7071)
    def put(M, h, r, c, z=0): s.A |= M; s.lay(M, h, r, z, c)
    P = lambda q: s.poly([D(*a) for a in q])
    if name == 'arrow':
        put(s.line([D(13, 0), D(31, 0)], 4, 0), 3, 2, '#7a4a22'); put(P([(0, 0), (14, 8), (19, 9), (15.5, 2.5), (15.5, -2.5), (19, -9), (14, -8)]), 4.5, 5, '#d9e0e6'); s.cut(s.line([D(3, 0), D(13, 0)], 1.4, 0), 1.4, .7); put(s.line([D(17, -3.2), D(17, 3.2)], 3.4, 0), 4.2, 1.7, '#b02a18', .6)
    elif name == 'attack':
        put(P([(0, 0), (6, 3.6), (25, 3.2), (25, -3.2), (6, -3.6)]), 4, 3.2, '#dfe6ec'); s.cut(s.line([D(5, 0), D(23, 0)], 1.2, 0), 1.2, .6); put(s.line([D(25, -7.5), D(25, 7.5)], 4, 0), 4.4, 2, '#d49a3c', .6); put(s.line([D(27, 0), D(34, 0)], 4.2, 0), 4, 2, '#8e1f14'); put(s.disc(*D(36, 0), 3.2), 4.4, 3, '#d49a3c')
    elif name == 'gather':
        q = [(6 + 13 * math.cos(a) + 9, 17 + 13 * math.sin(a) - 1) for a in np.linspace(3.5, 6.6, 12)]; put(s.line(q, 5.4, 0, .55) , 4, 2.6, '#dfe6ec'); put(s.line([(3.6, 13), (8, 21), (13, 31)], 5, 3), 4.6, 2.5, '#9a6230', .4); put(s.line([(3, 12), (6, 17)], 5.6, 0), 4.6, 2.6, '#d49a3c', .8)
    else:
        put(s.line([D(8, 0), D(36, 0)], 4.6, 0), 4, 2.3, '#a87038'); put(P([(0, -9), (0, 9), (13, 9), (13, -9)]), 6.5, 5, '#8a4f28', .4); [put(s.line([D(1, o), D(12, o)], 3, 0), 6.8, 1.6, '#d49a3c', .8) for o in (-6.5, 6.5)]
    s.dirty('#160c06', .5, 4); s.expo = .7; s.render('cur_' + name, 40, .5, .2)


def arrow():
    """Copper boss with a pipal leaf whose long tip points the way on. 46 screen px."""
    W = 92; s = Slab(W, W, seed=6, z=-10); c = 46; r = np.hypot(s.x - c, s.y - c); M = r < 44; s.H = np.where(M, 5 * np.sqrt(np.clip(1 - (np.abs(r - 38.5) / 5.5) ** 2, 0, 1)), s.H); s.A = M; h0 = s.H.copy(); B = s.poly([(26, c), (22, c - 9), (25, c - 18), (33, c - 21), (44, c - 17), (54, c - 8), (62, c - 3), (77, c), (62, c + 3), (54, c + 8), (44, c + 17), (33, c + 21), (25, c + 18), (22, c + 9)], 5); s.lay(B, 8, 9, 1); s.cut(s.line([(26, c), (70, c)], 1.6, 0) & B, 2.4, .9); [s.cut(s.line([(30 + i * 9, c), (36 + i * 9, c + q * (13 - i * 3))], 1.1, 0) & B, 1.6, .7) for i in range(3) for q in (-1, 1)]; b = (s.H > h0 + .4) & (r < 34); metal(s, COPPER, COPPER_L, dent=.3); s.C[b] = np.array(lin('#e0b060')); s.render('i_next', 56, .5, .25)


PARTS = {'cursors': lambda: [cursor(n) for n in ('arrow', 'attack', 'gather', 'build')], 'next': arrow, 'medal': medal, 'badge': badge, 'royal': royal, 'bars': bars, 'garland': garland, 'beam': beam, 'volute': volute, 'post': post, 'capital': capital, 'base': base, 'step': step, 'plaque': plaque, 'gate': gate, 'shade': shade}

if __name__ == '__main__':
    for n in (list(PARTS) if WHAT == 'all' else WHAT.split(',')): PARTS[n]()
