"""Every box, button, bar and border of the interface, each carved for its own place.

    python3 tools/blender/ui_kit.py <outdir> all          everything
    python3 tools/blender/ui_kit.py <outdir> rail1,leaf   some of it (see PARTS at the end)

The idea: you sit on the palace terrace behind a carved railing. Stone holds things, copper is pressed, palm leaf is read.
- The railing (vedika) is the one round the great mounds of Bharhut and Sanchi: uprights with lotus discs, three lens-shaped cross-bars, and a
  coping with a creeper above a net of bells. In the first age it is timber, in the second red sandstone, in the third granite.
- Copper plates are cut and hammered like the plates of royal grants; the one that starts a match is lacquered red.
- Palm-leaf strips with cord holes carry the words.
2 picture pixels per screen pixel. Borders are cut in nine by css/game.css.
"""
from relief import *

# ground colour, dirt, rubbed edges, specks
STONE = {1: ('#4e2f1b', '#140904', '#825a36', None), 2: ('#5c2c1e', '#170806', '#92583f', '#8e6a4e'), 3: ('#5f5a55', '#131216', '#8d867c', '#7b7268')}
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
def coping(age):
    """Top beam of the railing: merlons, a creeper whose bends hold different things, and the net of bells. 32 screen px high, 192 long."""
    L, T, M = 384, 64, 24; s = Slab(L, T, L, M, seed=age); s.flat(s.rect(-99, 0, 999, T), 0)
    s.H = 5.5 - 3.2 * smooth((s.y - 7) / 3) * (1 - smooth((s.y - 39) / 3)); s.flat(s.y > 45, -5); s.flat(s.y > 43, 1); s.flat((s.y > 43) & (s.y < 46.5), 4.5); s.flat(s.y > 46.5, -5)
    mid, amp, wl = 24.5, 7.5, 128
    pts = [(x, mid + amp * math.sin(2 * math.pi * x / wl)) for x in range(-48, L + 49, 6)]; s.lay(s.line(pts, 4.6, 2), 4.4, 2.4, 2.4)
    for i in range(-1, L * 2 // wl + 2):
        x = (i + .5) * wl / 2; up = 1 if i % 2 == 0 else -1; cy = mid - up * 3.6; k = i % 6
        # a side shoot leaves the stem and holds something new in every bend
        s.lay(s.line([(x - 27, mid + up * 6.5), (x - 14, mid + up * 1), (x - 6, cy + up * 3)], 2.6), 3, 1.4, 2.4)
        for a, l, w, dx in ((68, 17, 9, -25), (112, 13, 7, -30), (35, 15, 8, 17), (150, 14, 7, 27)): s.leafy(x + dx, mid + up * (5.5 if dx < 0 else 3), a * up, l, w, 3.2, 2.3, 1.5 * up)
        if k == 0: s.lotus(x, cy, 12.5, 2.2, 10, 4)
        elif k == 1: [s.lay(s.disc(x + dx, cy + dy, 5.2, 6), 5, 5, 2.4) for dx, dy in ((-7, 1), (0, -3), (7, 1), (-3.5, 5), (4, 5.5))]
        elif k == 2: goose(s, x, cy + 11, .235, 2.4, 5)
        elif k == 3:      # a lotus bud from the side
            for a, z in ((150, 0), (30, 0), (122, 1), (58, 1), (90, 2)): s.leafy(x, cy - 8 * up, -a * up, 20, 10, 4, 2.2 + z)
        elif k == 4: elephant(s, x + 1, cy + 11, .25, 2.4, 5, trunk='curl')
        else:             # mango with its two leaves
            s.lay(s.poly([(x - 9, cy + 2), (x - 6, cy - 8), (x + 3, cy - 9), (x + 9, cy - 1), (x + 5, cy + 8), (x - 4, cy + 9)], 5), 6, 8, 2.4); s.cut(s.line([(x - 5, cy - 4), (x + 1, cy - 1), (x + 1, cy + 5)], 1.2), 1.5, .8)
    s.flat(s.y < 7, -4)
    for i in range(-2, L // 8 + 3):      # stepped merlons along the top edge
        x = i * 16
        for j, w in enumerate((15, 9.5, 4.5)): s.flat(s.rect(x - w / 2, 5.4 - 2.7 * j, x + w / 2, 9), 6.6)
    s.cut((s.y > 9) & (s.y < 10.6), 1.5, .7)
    for i in range(-2, L // 16 + 3):     # bells on their net
        x = i * 16
        s.lay(s.line([(x - 8, 47), (x - 4, 51), (x, 52.5), (x + 4, 51), (x + 8, 47)], 1.8, 3), 2.4, 1, -4.4); s.lay(s.poly([(x - 1.8, 51), (x + 1.8, 51), (x + 4.4, 60), (x - 4.4, 60)]), 5.5, 3.6, -4.4); s.lay(s.disc(x, 61.2, 2), 3, 1.6, -4)
        s.lay(s.disc(x + 8, 48, 2.6), 3.5, 2.4, -3)
    stone(s, age); s.C[((s.y > 47) & (s.H < -3)) | ((s.y < 7) & (s.H < 0))] *= .3; s.render('coping%d' % age, 88, solid=True, crop=(M, 0, L, T))


def railing(age):
    """Uprights and cross-bars. One repeat is 288 x 144 screen px and holds two uprights, no two discs alike."""
    L, T, M = 576, 288, 30; s = Slab(L, T, L, M, seed=10 + age, z=-34); PO = 74; up = np.zeros(s.A.shape, bool)
    for x in range(-L // 2, 2 * L, L // 2):      # lens-shaped bars behind the uprights
        n = (x // (L // 2)) % 2
        for j, y in enumerate((52, 144, 236)):
            u = (s.y - y) / 37; D = (np.abs(u) < 1) & (s.x > x) & (s.x < x + L // 2); s.H = np.where(D, np.maximum(s.H, -30 + 19 * np.sqrt(np.clip(1 - u * u, 0, 1))), s.H); cx = x + L // 4
            if (j + n) % 2 == 0: s.lay(s.disc(cx, y, 29), 3, 3, -12); s.lotus(cx, y, 26, -10, 12, 6)
            else: s.lay(s.disc(cx, y, 27), 3, 3, -12.5); s.petals(cx, y, 9, 25, 8, 6, -10, .2, .95); s.lay(s.disc(cx, y, 9), 5, 6, -9)
            for sg in (-1, 1):
                s.cut(np.abs(s.x - (cx + sg * 44)) < 1.4, 2 * (np.abs(u) < .9), 1)
                s.leafy(cx + sg * 36, y, 90 - sg * 90, 12, 12, 3, -12.6)
    for x in (-L // 2, 0, L // 2, L, 3 * L // 2):
        n = (x // (L // 2)) % 2; B = np.abs(s.x - x) < PO / 2; e = np.clip((PO / 2 - np.abs(s.x - x)) / 9, 0, 1); s.H = np.where(B, -7 + 9 * e, s.H); s.cut(B & (np.abs(np.abs(s.x - x) - 25) < 1), 1.4, .9)
        up |= B; cy = 146; r = 49; s.lay(s.disc(x, cy, r), 6, 5, 0); s.cut(s.disc(x, cy, r - 5) & ~s.disc(x, cy, r - 8), 2.6, 1.2)
        for i in range(30): a = 2 * math.pi * i / 30; s.lay(s.disc(x + (r - 11) * math.cos(a), cy + (r - 11) * math.sin(a), 2.5), 2.6, 2.4, 4.8)
        if n == 0: s.lotus(x, cy, r - 15, 4.5, 16, 7)
        else: D = s.disc(x, cy, r - 15); s.H = np.where(D, .5, s.H); elephant(s, x - 2, cy + 23, .56, .8, 9, trunk='curl', keep=D); s.lay(s.line([(x - 30, cy + 24), (x + 30, cy + 24)], 3, 0) & D, 3, 1.5, 1)
        for top, sg in ((12, 1), (280, -1)):     # half discs at head and foot
            D = (s.disc(x, top, 33)) & B & ((s.y - top) * sg > 0); s.lay(D | (s.disc(x, top, 33) & B), 4, 4, 0); s.petals(x, top, 12, 30, 16 if n else 12, 5, 3, .5 * n, .95); s.lay(s.disc(x, top, 12), 5, 7, 3)
        for y in (72, 220): [s.leafy(x + q * 2, y, a if q > 0 else 180 - a, 21, 12, 3.6, 1.4, q * 3) for q in (-1, 1) for a in ((62, 12) if y < 100 else (-62, -12))]; s.lay(s.disc(x, y, 5.5), 4.5, 4, 2.6)
    s.H = np.where(s.H < -32, -34, s.H); gap = nd.gaussian_filter((s.H < -30).astype(float), K); stone(s, age, up=up); s.C *= (1 - .88 * smooth(gap * 1.2))[..., None]; deep = np.clip((-9 - s.H) / 22, 0, 1); s.C *= (1 - .45 * deep)[..., None]
    s.expo = .74; s.render('railing%d' % age, 56, solid=True)     # it lies in the shade of the coping


def niche(age):
    """Window for the portrait: the horseshoe arch of the period with its rafter ends, on a railing sill. 124 x 150 screen px."""
    W, H = 248, 300; s = Slab(W, H, seed=30 + age, z=-30); cx, cy = 124, 156
    def arch(r, tip, foot):      # outline: circle that draws in at the foot and runs to a point at the top
        q = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in np.linspace(R(26), R(180 - foot), 30)]; L_ = [(2 * cx - x, y) for x, y in q[::-1]]
        return [(cx, cy - r - tip)] + [(cx + r * .2, cy - r - tip * .28)] + q + [(cx + r * .8, H + 9), (cx - r * .8, H + 9)] + L_ + [(cx - r * .2, cy - r - tip * .28)]
    Z = s.poly(arch(120, 26, 38)); hole = s.poly(arch(91, 10, 38)); s.lay(Z, 6, 6, 0); s.flat(s.poly(arch(110, 18, 38)), 2.4); s.lay(s.poly(arch(105, 15, 38)) & ~s.poly(arch(98, 12, 38)), 6, 3.5, 3)
    for i in range(27):
        a = R(-140 + 280 * i / 26); x, y = cx + 113.5 * math.sin(a), cy - 113.5 * math.cos(a)
        if abs(math.degrees(a)) > 9: s.lay(s.disc(x, y, 5.6), 5, 5, 3); s.cut(s.disc(x, y, 2), 2, 1.5)
    for sg in (-1, 1): s.leafy(cx, 26, 90 - sg * 58, 26, 12, 4, 5, sg * 3)
    s.lay(s.poly([(cx, 0), (cx + 9, 11), (cx + 5, 22), (cx - 5, 22), (cx - 9, 11)], 4), 8, 7, 4)
    B = s.rect(4, 262, W - 4, H); s.flat(B, 4); s.lay(s.rect(2, 260, W - 2, 270), 5, 4, 4)
    for i in range(9): x = 16 + i * 27; s.lotus(x, 284, 11.5, 4, 8, 4.5) if i % 2 == 0 else s.lay(s.rect(x - 7, 272, x + 7, 298), 4, 4, 4)
    s.A = (Z | B | s.disc(cx, 12, 10, 13)) & ~(hole & ~B); s.A[:2] = False; stone(s, age); s.render('niche%d' % age, 88)


def mapframe(age):
    """Diamond of stone round the map: 296 x 150 screen px, opening 240 x 120."""
    W, H = 592, 300; s = Slab(W, H, seed=40 + age, z=-20); cx, cy, a, b = W / 2, H / 2, 240, 120; d = (np.abs(s.x - cx) / a + np.abs(s.y - cy) / b - 1) * a * b / math.hypot(a, b); ring = (d > 0) & (d < 23)
    s.H = np.where(ring, 1.5, s.H); s.lay((d > -1) & (d < 5), 6, 2.6, 0); s.lay((d > 18) & (d < 23.5), 5, 2.6, 1)
    e = V((a, -b)).normalized(); n = V((b, a)).normalized(); Lg = math.hypot(a, b)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P = lambda t, o: (cx + sx * (t * e.x + o * n.x), cy + sy * (b + t * e.y + o * n.y)); N = 11
            for i in range(N):
                t = 24 + (i + .5) * (Lg - 48) / N; x, y = P(t, 11.5)
                if i % 2 == 0: s.lotus(x, y, 7.6, 1.5, 8, 4)
                else: q = [P(t - 9, 11.5), P(t, 6), P(t + 9, 11.5), P(t, 17)]; s.lay(s.poly(q), 4, 4, 1.5)
    ok = ring | (d <= 0) & (d > -1)
    for x, y, r in ((cx, 18, 17.5), (cx, H - 18, 17.5), (24, cy, 23.5), (W - 24, cy, 23.5)): D = s.disc(x, y, r); ok |= D; s.H = np.where(D, 1, s.H); s.lay(D, 6, 4, 1); s.lotus(x, y, r - 4, 6, 12 if r > 20 else 10, 5)
    s.A = ok & (d > -.5); stone(s, age); s.render('mini%d' % age, 88)


# ------------------------------------------------------------------ copper: what can be pressed
STATES = ('', '_h', '_p', '_on', '_x')
def metal(s, c, l, d='#1d0d06', dent=.8, hollow=.7):
    """Hammered sheet: shallow round dents side by side, dark in the seams."""
    g = np.random.default_rng(3); n = int(s.w * s.h / 60); p = np.stack([g.uniform(0, s.w, n), g.uniform(0, s.h, n)], 1)
    if s.both: bx, by = s.both; p = p[: int(bx * by / 60)] % (bx, by); p = np.concatenate([p + (i * bx, j * by) for i in range(-1, 3) for j in range(-1, 4)])
    from_ = __import__('scipy.spatial', fromlist=['cKDTree']).cKDTree(p)
    r = from_.query(np.stack([s.x + s.m, s.y], -1))[0]; s.expo = .5; s.H += dent * np.clip(r / 5, 0, 1.4) ** 2 - dent * .5; s.H = nd.gaussian_filter(s.H, .7 * K) + .12 * s.noise(2, seed=2); s.grade(c, d, l, .2, hollow, .5)
    v = smooth((s.noise(10, 7, seed=15) - .9) * 1.3) * .35; low = smooth((nd.gaussian_filter(s.H, 3 * K) - s.H) * .7); s.C = s.C * (1 - (v * low)[..., None]) + np.array(lin(VERD)) * (v * low)[..., None]


def plate(name, body, edge, w=112, h=88):
    """Copper plate for words. Cut a little out of true, a raised rim, punched dots, a rivet at each end; it sinks when pressed."""
    for st in STATES:
        s = Slab(w, h, seed=5, z=-9); s.both = (w - 44, h - 44); wob = lambda v, k: .5 * np.sin(2 * math.pi * (v - 22) / (w - 44) + k) + .4 * np.sin(4 * math.pi * (v - 22) / (h - 44) + 2 * k); x, y = s.x, s.y; z = {'_p': -3.5, '_on': 1.5}.get(st, 0)
        ed = np.minimum(np.minimum(x - 2 + wob(y, 1), w - 2 - x + wob(y, 2)), np.minimum(y - 2 + wob(x, 3), h - 2 - y + wob(x, 4))); cut = np.minimum(np.minimum(x + y, w - x + y), np.minimum(x + h - y, w - x + h - y)) - 13; ed = np.minimum(ed, cut * .75); M = ed > 0
        s.H = np.where(M, z + 4 * np.sqrt(1 - (1 - np.clip(ed / 4, 0, 1)) ** 2) - 2.6 * smooth((ed - 5) / 2.4) * (1 if st != '_on' else -.3), s.H); s.A = M
        for i in range(-20, 21):
            for px, py in ((w / 2 + i * 7, 11), (w / 2 + i * 7, h - 11), (11, h / 2 + i * 7), (w - 11, h / 2 + i * 7)):
                if 13 < px < w - 13 or 13 < py < h - 13: s.lay(s.disc(px, py, 1.9) & (ed > 8), 1.7, 1.6, z + 1.2)
        for px in (17, w - 17):
            for py in (17, h - 17): s.lay(s.disc(px, py, 4.6), 4, 4, z + 1)
        c, l, f = {'': (body, edge, 1), '_h': (body, edge, 1.45), '_p': (body, edge, .62), '_on': ('#a87428', '#ffdc92', 1.2), '_x': ('#5b5a48', '#7f8a74', .72)}[st]
        metal(s, c, l, dent=.55); rim = (1 - smooth((ed - 5) / 2))[..., None] * M[..., None]
        if body != COPPER and st != '_x': s.C = s.C * (1 - rim) + np.array(lin(COPPER_L if st != '_on' else '#ffd98c')) * .55 * rim
        s.render(name + st, 56, .5, .25, light=f)


def seal():
    """Frame of a picture button: copper bezel, picture open in the middle, a slip of palm leaf below for name and price. 76 x 76 screen px; borders 6, 6, 32, 6."""
    W, H, LB = 152, 152, 64
    for st in STATES:
        s = Slab(W, H, seed=8, z=-10); x, y = s.x, s.y; ed = np.minimum(np.minimum(x - 1, W - 1 - x), np.minimum(y - 1, H - 1 - y)); ed = np.minimum(ed, (np.minimum(np.minimum(x + y, W - x + y), np.minimum(x + H - y, W - x + H - y)) - 9) * .75); hole = s.rect(12, 12, W - 12, H - LB, 5)
        z = -2.5 if st == '_p' else 0; dist = nd.distance_transform_edt(~hole) / K; M = (ed > 0) & ~hole; s.H = np.where(M, z + 4.5 * np.sqrt(1 - (1 - np.clip(np.minimum(ed, dist) / 4, 0, 1)) ** 2), s.H)
        for px in (7, W - 7):
            for py in (7, H - LB + 2): s.lay(s.disc(px, py, 4.4), 4, 4, z + 3.5)
        LF = s.rect(8, H - LB + 5, W - 8, H - 8, 3); s.flat(LF, z + 1.2); s.cut(s.rect(6, H - LB + 3, W - 6, H - 6, 4) & ~LF, 2.5, 1.2)
        c, l, f = {'': (COPPER, COPPER_L, 1), '_h': ('#8a4c26', '#f0b478', 1.3), '_p': (COPPER, COPPER_L, .6), '_on': ('#c08a34', '#ffe09a', 1.3), '_x': ('#4d4a3e', '#747a68', .75)}[st]
        s.A = M; metal(s, c, l, dent=.4); fib = 1 + .06 * s.noise(60, 1.2, seed=3) + .05 * s.noise(12, seed=4); leafc = {'_x': '#8f836c', '_on': '#d3b577', '_h': '#cdae7c', '_p': '#9c8258'}.get(st, LEAF)
        s.C = np.where(nd.binary_erosion(LF, iterations=K)[..., None], np.array(lin(leafc)) / f * fib[..., None] * .8, s.C); s.render('seal' + st, 72, .55, .2, light=f)


def slot():
    """Small copper bezel, open in the middle: 48 screen px, borders 5."""
    W = 72
    for st in ('', '_h', '_p'):
        s = Slab(W, W, seed=9, z=-10); ed = np.minimum(np.minimum(s.x - 1, W - 1 - s.x), np.minimum(s.y - 1, W - 1 - s.y)); hole = s.rect(10, 10, W - 10, W - 10, 3); dist = nd.distance_transform_edt(~hole) / K; M = (ed > 0) & ~hole
        s.H = np.where(M, 4 * np.sqrt(1 - (1 - np.clip(np.minimum(ed, dist) / 3.6, 0, 1)) ** 2), s.H)
        for px in (7, W - 7):
            for py in (7, W - 7): s.lay(s.disc(px, py, 4.4), 4, 4, 3)
        s.A = M; metal(s, COPPER if not st else '#96552a' if st == '_h' else '#532b17', COPPER_L, dent=.4); s.render('slot' + st, 48, .55, .2)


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


# ------------------------------------------------------------------ palm leaf: what is read
def fibre(s): s.expo = .56; return 1 + .02 * s.noise(90, 1.6, seed=3) + .03 * s.noise(140, 3, seed=9) + .06 * s.noise(26, 14, seed=4)


def leaf_ground():
    """Surface of the leaf, 256 x 96 screen px, repeats both ways."""
    L, T, M = 512, 192, 24; s = Slab(L, T + 2 * M, L, M, seed=2); s.H = .1 * s.noise(110, 2.2, seed=3)
    a = np.array(lin(LEAF)) * fibre(s)[..., None]; spot = smooth((s.noise(3, seed=20) - 2.4) * 2)[..., None]; a = a * (1 - .5 * spot); s.H -= .5 * np.exp(-((s.y - M - 96) / 1.6) ** 2)
    b = np.roll(a, -T * K, 0); f = np.clip((s.y - T) / (2 * M), 0, 1)[..., None]; s.C = a * (1 - f) + np.roll(a, T * K, 0) * f * 0 + a * f; s.render('leafbg', 32, .75, crop=(M, M, L, T), solid=True)


def leaf(name, c, ends, cord='#8a2418', hole=True):
    """A strip cut from the leaf: torn, darkened edge, and at each end a hole with its cord. 120 x 40 screen px, borders 8, 22."""
    W, H = 240, 80; s = Slab(W, H, seed=12, z=-8); x, y = s.x, s.y; t = lambda v, k: .9 * np.sin(v / 13 + k) + .6 * np.sin(v / 5.1 + 2.3 * k); g = s.noise(2.4, seed=21) * .55
    ed = np.minimum(np.minimum(x - 3 + g + t(y, 1), W - 3 - x + g + t(y, 2)), np.minimum(y - 2.5 + g * .7 + t(x, 3) * .7, H - 2.5 - y + g * .7 + t(x, 4) * .7)); ed = np.minimum(ed, (np.minimum(np.minimum(x + y, W - x + y), np.minimum(x + H - y, W - x + H - y)) - 9) * .8); s.A = ed > 0
    s.H = np.where(s.A, 2.4 * smooth(ed / 3) + .16 * s.noise(110, 1.8, seed=3), s.H); s.C = np.array(lin(c)) * fibre(s)[..., None]; burn = np.clip(1 - ed / 7, 0, 1)[..., None] ** 1.6; s.C = s.C * (1 - .7 * burn) + np.array(lin('#3d200c')) * .7 * burn
    if ends: q = smooth((26 + g * 2 - np.minimum(x, W - x)) / 2)[..., None]; s.C = s.C * (1 - q) + np.array(lin(ends)) * fibre(s)[..., None] * q
    if hole:
        for px in (24, W - 24):
            s.flat(s.disc(px, 40, 7.5), 3, '#7d5426'); s.lay(s.disc(px, 40, 8) & ~s.disc(px, 40, 5.2), 2, 1.3, 2.4, '#8d6230'); s.flat(s.disc(px, 40, 5.2), -2, '#160a04'); sg = -1 if px < W / 2 else 1
            M = s.line([(px, 40), (px + sg * 9, 39), (px + sg * 26, 41)], 4.4); s.lay(M, 4.4, 2.2, 1.6, cord); s.A |= M
            for i in range(9): s.cut(s.line([(px + sg * (i * 3 + 1), 36), (px + sg * (i * 3 + 3), 44)], .9, 0) & M, 1.4, .6)
    s.render(name, 56, .75)


def cover(name='cover'):
    """Painted board that covers a bundle of leaves: lotus creeper in lampblack, red and yellow on wood. 96 screen px a repeat, 22 high."""
    L, T, M = 192, 44, 20; s = Slab(L, T, L, M, seed=3); s.H = 6 * np.sqrt(np.clip(1 - ((s.y - T / 2) / (T / 2 + .5)) ** 4, 0, 1)) + .3 * s.noise(60, 1.5, seed=1); s.C = np.array(lin('#7e1f14')) * (1 + .12 * s.noise(50, 1.6, seed=2))[..., None]
    s.paint((s.y < 6) | (s.y > T - 6), '#c98d2a'); s.paint(((s.y > 6) & (s.y < 7.6)) | ((s.y < T - 6) & (s.y > T - 7.6)), '#1a0d08'); y0 = T / 2
    s.paint(s.line([(x, y0 + 6 * math.sin(x * 2 * math.pi / 96)) for x in range(-48, L + 49, 4)], 2.4, 2), '#d9b45a')
    for i in range(-1, 6):
        x = 24 + i * 48; up = 1 if i % 2 else -1; h0 = s.H.copy(); s.H[:] = 0
        m = s.petals(x, y0 - up * 3, 2, 10.5, 8, 1, 1, .5); s.paint(m, '#e8d3a0' if i % 2 else '#d9762a'); s.paint(s.disc(x, y0 - up * 3, 3), '#1f3f3a')
        for a, dx in ((60, -20), (120, 20), (-60, -13), (-120, 13)):
            k = s.H.copy(); s.H[:] = 0; s.leafy(x + dx, y0 + up * 4, a, 10, 7, 2, 1); s.paint(s.H > .5, '#2f6a4c'); s.H = k
        s.H = h0
    worn = smooth((s.noise(6, seed=30) - 1.5) * 2)[..., None]; s.C = s.C * (1 - worn * .7) + np.array(lin('#4a2a16')) * worn * .7; s.H = nd.gaussian_filter(s.H, K); s.dirty('#160a05', .4); s.render(name, 64, .5, solid=True)


# ------------------------------------------------------------------ bars, focus, small things
def bars():
    """Trough of bronze, and what fills it: twisted silk in three colours. 12 screen px high."""
    W, H = 64, 24; s = Slab(W, H, seed=3, z=0); M = s.rect(0, 0, W, H, 8); s.A = M; s.lay(M, 5, 4, 0); s.cut(s.rect(4, 4, W - 4, H - 4, 5), 9, 3); s.C[:] = lin(COPPER); s.C[s.rect(5, 5, W - 5, H - 5, 5)] = lin('#120a06'); s.dirty('#120805'); s.render('trough', 32, .5, .3)
    for n, c in (('good', '#5f8f2c'), ('mid', '#d08a1e'), ('low', '#b02a18')):
        L, T, M = 32, 14, 16; s = Slab(L, T, L, M, seed=4); s.H = 6 * np.sqrt(np.clip(1 - ((s.y - T / 2) / (T / 2 + .3)) ** 2, 0, 1)) + 1.7 * np.abs(np.sin(math.pi * (s.x + s.y * .8) / 8)); s.C[:] = lin(c); s.dirty('#160a05', .55, 3); s.render('fill_' + n, 20, .5, solid=True)


def focus():
    """Marigolds strung round the button the keyboard is on: 7 screen px, middle open."""
    W = 112; s = Slab(W, W, seed=2, z=-9); s.A[:] = False; n = 7; g = np.random.default_rng(5)
    for i in range(n + 1):
        for x, y in ((7 + i * 14, 7), (7 + i * 14, W - 7), (7, 7 + i * 14), (W - 7, 7 + i * 14)):
            D = s.disc(x, y, 6.7); s.A |= D; s.H = np.where(D, -4, s.H); s.petals(x, y, .5, 6.7, 9, 3, 0, g.uniform(), .95); s.petals(x, y, 0, 4.2, 6, 3, 2, g.uniform(), .95); s.paint(D, ('#e8820e', '#f2b41c')[(i + (x > y)) % 2])
    s.dirty('#6a2405', .7, 3); s.render('focus', 32, .8)


def cord_down():
    """Two-ply cord by which a bundle of leaves hangs from the beam. 6 screen px wide."""
    T, W = 48, 12; s = Slab(T, W, T, 16, seed=2, z=-6); s.A = np.abs(s.y - 6) < 4.6; s.H = 4.6 * np.sqrt(np.clip(1 - ((s.y - 6) / 4.8) ** 2, 0, 1)) + 1.6 * np.abs(np.sin(math.pi * (s.x + s.y * 1.1) / 8)); s.C[:] = lin('#8a6a3c'); s.dirty('#1a0e05', .7, 3); s.render('cordv', 24, .8, crop=(16, 0, T, W)); p = os.path.join(OUT, 'cordv.png'); save_png(Image.open(p).convert('RGBA').transpose(Image.ROTATE_270), p)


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
def door():
    """Teak planks with bronze bosses, 192 x 96 screen px, repeats both ways."""
    L, T, M = 384, 192, 24; s = Slab(L, T + 2 * M, L, M, seed=27); Y = s.y - M; p = s.x % 96; e = np.minimum(p, 96 - p); s.H = 4 * smooth(e / 5) + .7 * s.noise(1.4, 90, seed=1) + .4 * s.noise(3, 60, seed=2)
    k = (s.x // 96).astype(int) % 4; s.C = np.array(lin('#4a2a17')) * ((1 + np.array([0, .16, -.1, .06])[k]) * (1 + .22 * s.noise(1.5, 100, seed=3) + .1 * s.noise(8, 60, seed=4)))[..., None]; s.C *= (.25 + .75 * smooth(e / 3))[..., None]; H0 = s.H.copy(); s.H = nd.gaussian_filter(s.H, .5 * K); BR = np.zeros(s.A.shape, bool)
    for yy in (M + 48 - T, M + 48, M + 48 + T):
        b = np.abs(s.y - yy) < 13; s.H = np.where(b, 6, s.H); s.lay(b, 3, 3, 5); BR |= b
        for i in range(-1, 9): x = 48 * i + 24; s.lay(s.disc(x, yy, 11), 9, 10, 7); s.petals(x, yy, 10.5, 15, 10, 2, 7, 0, .9); BR |= s.disc(x, yy, 15)
    s.C[BR] = np.array(lin('#6b4422')); s.H += BR * .3 * s.noise(3, seed=5); s.dirty('#0d0603', .75, 6); s.render('door', 64, .6, crop=(M, M, L, T), solid=True)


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


def tablet():
    """Recess in the timber of an empty slot: dark, for pictures without a ground of their own. 64 screen px, repeats."""
    W = 128; s = Slab(W, W, seed=2); s.H = .7 * s.noise(3, seed=1); s.C = np.array(lin('#3b2114')) * (1 + .2 * s.noise(20, seed=2) + .1 * s.noise(2, seed=3))[..., None]; metal(s, '#5a3018', '#8a5228', dent=1.1); s.render('sheet', 32, .6, .2, solid=True)


def shade():
    """The part of an order still to be done: every other point dark, as old screens did it."""
    a = np.zeros((4, 4, 4), np.uint8); a[..., :3] = (18, 9, 4); y, x = np.mgrid[0:4, 0:4]; a[..., 3] = np.where((x // 1 + y // 1) % 2, 235, 95); Image.fromarray(a).save(os.path.join(OUT, 'shade.png'))


def cord():
    """Twisted madder cord on which the goods hang. 24 x 6 screen px a repeat."""
    L, T, M = 48, 12, 16; s = Slab(L, T, L, M, seed=2, z=-6); s.A = np.abs(s.y - 6) < 4.6; s.H = 4.6 * np.sqrt(np.clip(1 - ((s.y - 6) / 4.8) ** 2, 0, 1)) + 1.6 * np.abs(np.sin(math.pi * (s.x + s.y * 1.1) / 8)); s.C[:] = lin('#7c2014'); s.dirty('#160505', .7, 3); s.render('cord', 24, .8, crop=(M, 0, L, T))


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


PARTS = {'chosen': lambda: leaf('leaf_on', '#8a2012', None, hole=False), 'cord': cord, 'cordv': cord_down, 'cursors': lambda: [cursor(n) for n in ('arrow', 'attack', 'gather', 'build')], 'next': arrow, 'plate': lambda: plate('btn', COPPER, COPPER_L), 'prime': lambda: plate('prime', '#96190c', COPPER_L), 'seal': seal, 'slot': slot, 'medal': medal, 'badge': badge, 'leafbg': leaf_ground,
         'leaf': lambda: leaf('leaf', LEAF, None), 'alarm': lambda: leaf('leaf_red', LEAF, '#8e1f12'), 'slip': lambda: leaf('slip', LEAF, None, hole=False), 'cover': cover, 'bars': bars, 'focus': focus, 'garland': garland,
         'beam': beam, 'volute': volute, 'post': post, 'capital': capital, 'base': base, 'step': step, 'plaque': plaque, 'door': door, 'gate': gate, 'sheet': tablet, 'shade': shade}
for a_ in (1, 2, 3):
    for n_, f_ in (('coping', coping), ('railing', railing), ('niche', niche), ('mini', mapframe)): PARTS['%s%d' % (n_, a_)] = lambda a=a_, f=f_: f(a)

if __name__ == '__main__':
    for n in (list(PARTS) if WHAT == 'all' else WHAT.split(',')): PARTS[n]()
