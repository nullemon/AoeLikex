"""The flags of the royal houses, peoples and outside powers. What is known of each, and what is our own design: docs/flags.md.

    SAMPLES=6 python3 tools/blender/flags.py <outdir> chola,mewar        the waving loop <name>.webp and the large still <name>_big.webp of each
    LOOP=0 or STILL=0                                                    leaves one of the two out
    python3 tools/blender/flags.py <outdir> pole,staff                   the mast at the Royal Hall, the staff beside a hero
    python3 tools/blender/flags.py <outdir> install                      into assets/flags with their list, flags.json

A flag is a real cloth: a sheet with a front, a back and an edge, that hangs from its pole and carries waves which run from the pole to the
loose end. Hem, stitches, fringe and emblem are raised on the sheet. The emblems are drawn like the carvings of the interface (relief.py),
in a field 100 high; figures use their own scale: a to the right, b up, 0 to 100, standing on the ground line.
No god, holy figure, sacred sign or scripture is on any of them, also where the real flag had one.
"""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
import relief as RL
from relief import *
from core import OUT, WHAT, TMP
import core as pa, glob, shutil

DEST = os.path.join(ROOT, 'assets', 'flags')
FRAMES = 8
MAPK, BIGK = 2, 3                                 # samples per unit of cloth: map size, large still
CLOTH = .62                                       # height of the cloth in tiles
RIGHT, OUTW = Vector((.7071, .7071, 0)), Vector((.7071, -.7071, 0))      # along the screen, towards the viewer

GOLD, GOLD_D, WHITE, CREAM, BLACK, INKY = '#e8b02c', '#a86a14', '#efe6d2', '#e6d3a2', '#1c1a18', '#22130c'
RED, CRIMSON, MAROON, SAFFRON, OCHRE, YELLOW = '#c4261a', '#a3161a', '#701712', '#e8731a', '#c98a28', '#ecb81e'
GREEN, DGREEN, TEAL, BLUE, NAVY, SKY, BROWN, SILVER, GREY, BUFF = '#2f7d32', '#174f2c', '#157a74', '#2358a8', '#152c58', '#4f9bcf', '#6b4022', '#cfd2d0', '#8a8a86', '#cfa56a'


# ------------------------------------------------------------------ the drawing on the cloth
class Art(Slab):
    """An emblem on a cloth w wide and 100 high. Each part has a colour of its own; what stands out farther covers the rest."""
    def __init__(s, w, fine): Slab.__init__(s, int(w), 100, z=-99); s.o = (0, 100, 1, 1); s.ink = GOLD; s.fine = fine
    def at(s, cx, cy, k, flip=False): s.o = (cx - (-50 if flip else 50) * k, cy + 50 * k, k, -1 if flip else 1); return s       # the middle of the figure, 50, 50, comes to cx, cy
    def P(s, pts): ox, oy, k, f = s.o; return [(ox + f * a * k, oy - b * k) for a, b in pts]
    def on(s, M, h, r, z, c): return s.lay(M, h, max(r, .6), z, c or s.ink)
    def part(s, pts, h=5, r=9, z=0, c=None, sub=5): return s.on(s.poly(s.P(pts), sub), h, r * s.o[2], z, c)
    def limb(s, pts, w, h=4, z=0, c=None, taper=.3, sub=8): return s.on(s.line(s.P(pts), w * s.o[2], sub, taper), h, w * s.o[2] * .5, z, c)
    def ball(s, a, b, r, h=4, z=0, c=None, ry=None): x, y = s.P([(a, b)])[0]; return s.on(s.disc(x, y, r * s.o[2], (ry or r) * s.o[2]), h, r * s.o[2], z, c)
    def mark(s, pts, w, c, on=None, sub=5):
        """A line of another colour on what is there already."""
        M = s.line(s.P(pts), max(w * s.o[2], 1.5 if s.fine else 2.6), sub) & (s.H > -90); M = M if on is None else M & on; s.paint(M, c); s.H = s.H - .5 * M
    def dot(s, a, b, r, c): x, y = s.P([(a, b)])[0]; M = s.disc(x, y, max(r * s.o[2], .7 if s.fine else 1.2)) & (s.H > -90); s.paint(M, c)
    def turn(s, cx, cy, ang, pts): c, d = math.cos(R(ang)), math.sin(R(ang)); return [(cx + a * c - b * d, cy + a * d + b * c) for a, b in pts]


def cat(s, c, mane=None, stripes=None, belly=None):
    """Lion or tiger on the prowl, one paw raised."""
    d = stripes or mane or c
    s.limb([(24, 52), (36, 34), (30, 18), (33, 5), (42, 4)], 15, 4, -1, c); s.limb([(72, 50), (62, 30), (61, 15), (58, 5), (67, 4)], 14, 4, -1, c)
    s.part([(5, 48), (6, 66), (20, 76), (40, 70), (60, 74), (80, 82), (94, 64), (84, 42), (64, 35), (42, 40), (22, 34)], 8, 16, 0, c)
    s.part([(6, 58), (10, 70), (24, 72), (33, 58), (28, 42), (17, 30), (20, 14), (30, 10), (31, 1), (10, 1), (6, 14), (4, 32), (12, 44)], 6, 8, 2, c); s.limb([(82, 56), (96, 42), (102, 28), (112, 30)], 16, 6, 2, c, .25)
    s.limb([(8, 64), (-10, 62), (-19, 78), (-10, 96), (5, 94)], 8, 4, 1, c, 0); s.ball(6, 94, 7.5, 4, 2, d)
    if mane:
        s.ball(88, 76, 25, 8, 3, mane)
        for i in range(11): a = 50 + i * 24; s.limb([(88 + 18 * math.cos(R(a)), 76 + 18 * math.sin(R(a))), (88 + 31 * math.cos(R(a + 8)), 76 + 31 * math.sin(R(a + 8)))], 10, 4, 3, mane, .75)
    s.ball(94, 82, 16, 8, 6, c); s.part([(94, 96), (106, 95), (118, 87), (123, 80), (121, 73), (108, 71), (96, 72)], 9, 8, 7, c, 3); s.part([(94, 74), (106, 69), (115, 63), (112, 56), (100, 57), (90, 64)], 7, 5, 6, c, 3); s.part([(80, 90), (80, 103), (91, 100)], 5, 4, 8, c, 3)
    s.part([(121, 73), (103, 73), (101, 67), (114, 64)], 1, 2, 15, '#7a1512', 0); s.part([(118, 74), (113, 74), (115, 67)], 2, 1, 16, WHITE, 0); s.mark([(98, 90), (107, 87)], 3.4, INKY, None, 0); s.part([(116, 88), (124, 82), (119, 78)], 3, 2, 15, INKY, 0)
    for x, y in ((112, 29), (30, 2), (67, 4)): [s.limb([(x - 1, y + 3 - i * 4), (x + 6, y - i * 4)], 2.6, 2, 5, WHITE, .5, 0) for i in range(2 if y > 9 else 1)] if s.fine else None
    if stripes:
        for a, b, l in ((14, 74, -3), (26, 74, -3), (38, 71, 0), (50, 72, 2), (62, 75, 4), (74, 80, 5)): s.mark([(a, b + 1), (a + l * .4 + 2, b - 11), (a + l, b - 24)], 5, stripes)
        for q in ([(5, 36), (18, 38)], [(5, 22), (17, 23)], [(88, 40), (102, 46)], [(-20, 74), (-9, 78)], [(-18, 90), (-7, 85)], [(88, 90), (95, 95)], [(80, 78), (90, 82)], [(82, 68), (92, 73)]): s.mark(q, 4.4, stripes, None, 3)


def lion(s, c=GOLD, m=GOLD_D): cat(s, c, m)
def tiger(s, c='#e88a1c', d=BLACK): cat(s, c, None, d)


def rampant(s, c=GOLD, m=GOLD_D, crown=None):
    """Lion standing up to strike."""
    s.limb([(38, 34), (24, 28), (18, 14), (10, 6), (18, 3)], 13, 4, -1, c); s.limb([(62, 74), (76, 82), (86, 94), (94, 92)], 11, 4, -1, c)
    s.part([(34, 26), (28, 42), (38, 58), (42, 78), (56, 88), (70, 78), (64, 60), (58, 42), (50, 28)], 7, 12, 0, c); s.limb([(44, 36), (60, 26), (52, 13), (58, 3), (68, 3)], 15, 5, 2, c); s.limb([(62, 68), (80, 66), (92, 74), (99, 70)], 12, 5, 2, c)
    s.limb([(32, 32), (12, 36), (6, 54), (18, 66), (12, 82)], 6, 4, 1, c, 0); s.ball(12, 84, 7, 4, 2, m)
    s.ball(56, 88, 19, 7, 2, m)
    for i in range(9): a = 70 + i * 26; s.limb([(56 + 13 * math.cos(R(a)), 88 + 13 * math.sin(R(a))), (56 + 23 * math.cos(R(a + 8)), 88 + 23 * math.sin(R(a + 8)))], 8, 4, 3, m, .7)
    s.ball(61, 95, 12.5, 7, 5, c); s.part([(60, 107), (70, 106), (80, 100), (84, 95), (82, 89), (72, 87), (62, 88)], 7, 6, 6, c, 3); s.part([(60, 90), (70, 86), (77, 81), (74, 76), (64, 77), (57, 83)], 5, 4, 5, c, 3); s.part([(49, 101), (49, 113), (59, 109)], 4, 3, 7, c, 3); s.part([(82, 89), (69, 89), (67, 85), (77, 81)], 1, 1, 13, '#7a1512', 0); s.mark([(64, 102), (71, 100)], 3, INKY, None, 0); s.part([(78, 101), (85, 96), (81, 92)], 2, 2, 13, INKY, 0)
    if crown: s.part([(50, 106), (47, 120), (55, 113), (60, 122), (65, 113), (73, 118), (70, 105)], 4, 3, 9, crown, 0)


def boar(s, c='#d9d2c4', d=INKY, tusk=WHITE):
    for q in ([(30, 38), (34, 20), (30, 4), (37, 3)], [(72, 38), (68, 20), (66, 4), (73, 3)]): s.limb(q, 10, 4, -1, c)
    for i in range(12): a = 14 + i * 6.2; b = 62 + 15 * math.sin(math.pi * min(1, (i + 1) / 11) ** .9); s.limb([(a, b), (a - 7, b + 14)], 6, 3, -1, d if s.fine or i % 2 else c, .8)
    s.part([(4, 40), (6, 58), (22, 69), (44, 76), (66, 77), (84, 66), (98, 50), (110, 40), (111, 31), (102, 28), (86, 31), (72, 29), (50, 28), (26, 29), (12, 32)], 9, 16, 0, c)
    s.limb([(16, 48), (14, 28), (20, 16), (16, 4), (24, 3)], 13, 5, 2, c); s.limb([(76, 44), (82, 26), (78, 4), (86, 3)], 12, 5, 2, c); s.limb([(5, 54), (-6, 58), (-8, 48), (-2, 46)], 4, 3, 0, c, .2)
    s.part([(74, 66), (72, 84), (84, 74), (86, 64)], 5, 5, 8, c); s.limb([(97, 34), (104, 41), (102, 53)], 6, 5, 8, tusk, .55); s.dot(90, 54, 2.8, d); s.mark([(110, 32), (98, 34)], 2.6, d); s.mark([(66, 74), (62, 58), (68, 40)], 2.6, d)


def elephant(s, c='#e9e2d0', cloth=RED, trim=GOLD, trunk='up', tower=False):
    s.part([(24, 40), (37, 40), (37, 18), (39, 2), (26, 2), (26, 18)], 4, 5, -1, c); s.part([(60, 40), (73, 40), (73, 18), (77, 2), (63, 2), (61, 18)], 4, 5, -1, c)
    s.part([(8, 44), (10, 62), (24, 74), (42, 77), (58, 75), (72, 74), (78, 58), (73, 38), (58, 30), (40, 28), (20, 31)], 8, 18, 0, c)
    s.part([(10, 50), (28, 52), (31, 32), (26, 18), (28, 1), (12, 1), (13, 16), (9, 32)], 6, 7, 2, c); s.part([(53, 46), (72, 48), (71, 24), (72, 1), (55, 1), (56, 20)], 6, 7, 2, c)
    s.limb([(10, 58), (2, 46), (3, 28)], 4.5, 3, 1, c, 0)
    s.limb({'up': [(88, 58), (101, 50), (112, 58), (114, 76), (107, 90), (98, 94)], 'down': [(88, 58), (99, 46), (100, 28), (95, 12), (100, 3), (108, 6)]}[trunk], 15, 6, 3, c, .55)
    s.part([(64, 62), (69, 80), (80, 88), (91, 81), (98, 66), (94, 50), (84, 44), (73, 46)], 9, 12, 3, c); s.limb([(89, 50), (98, 41), (110, 44)], 6.5, 5, 8, WHITE if c != WHITE else CREAM, .55)
    M = s.part([(61, 74), (71, 81), (79, 70), (77, 52), (70, 38), (62, 46), (57, 60)], 5, 5, 11, c); s.mark([(61, 74), (71, 81), (79, 70), (77, 52), (70, 38), (62, 46), (57, 60), (61, 74)], 2.2, INKY); s.dot(87, 69, 2.6, INKY)
    if cloth:
        s.part([(25, 76), (41, 79), (56, 76), (58, 56), (57, 41), (41, 38), (25, 41), (25, 58)], 3, 3, 9, trim, 3); s.part([(29, 73), (41, 75), (52, 73), (54, 56), (53, 46), (41, 43), (29, 46), (29, 58)], 3, 3, 10, cloth, 3)
    if tower:
        s.part([(26, 78), (56, 78), (59, 97), (23, 97)], 5, 3, 6, trim, 0); [s.part([(23 + i * 13, 96), (32 + i * 13, 96), (32 + i * 13, 104), (23 + i * 13, 104)], 5, 2, 6, trim, 0) for i in range(3)]


def from_ui(s, c, fn):
    """A figure of the interface, cast in one colour."""
    import ui_kit as UK
    ox, oy, k, f = s.o; H0 = s.H.copy(); s.H[:] = -99; fn(UK, ox + f * 50 * k, oy, k, f < 0); M = s.H > -90; low = nd.gaussian_filter(s.H, RL.K) - s.H; s.paint(M, c); s.H = np.where(M, s.H, H0); return M


def bull(s, c='#efe6d2', d=INKY):
    from_ui(s, c, lambda U, x, y, k, f: U.beast(s, 'bull', x, y, k, 0, 7, f)); s.dot(89, 60, 2.6, d); s.mark([(100, 47), (94, 48)], 2.4, d)
    for q in ([(84, 66), (77, 78), (84, 92)], [(88, 65), (95, 78), (106, 86)]): s.limb(q, 6.5, 4, 9, d if s.fine else c, .6)
    s.limb([(13, 58), (3, 46), (5, 26)], 5, 3, 1, c, 0); s.ball(5, 20, 4.5, 3, 1, d)


def horse(s, c='#efe6d2', m=INKY, rider=None, skin='#8a4f2a'):
    from_ui(s, c, lambda U, x, y, k, f: U.beast(s, 'horse', x, y, k, 0, 7, f))
    for i in range(6): s.limb([(82 - i * 3.6, 96 - i * 6), (74 - i * 3.6, 91 - i * 6), (69 - i * 3.2, 81 - i * 6)], 7, 3, 7, m, .4)
    for i in range(3): s.limb([(16, 60 - i * 2), (2 - i * 2, 58 - i * 3), (-3 + i * 3, 32 - i * 3)], 8, 3, 1 + i, m, .5)
    s.dot(89, 84, 2.4, INKY)
    if rider:
        s.limb([(4, 66), (126, 108)], 3.6, 3, 12, WHITE, 0, 0); s.part([(120, 113), (140, 113), (126, 101)], 4, 3, 12, WHITE, 0); s.part([(36, 66), (58, 67), (58, 48), (40, 46)], 3, 3, 9, GOLD)
        s.limb([(47, 66), (58, 50), (54, 32), (62, 29)], 11, 5, 12, rider, .3); s.part([(38, 62), (36, 84), (44, 98), (56, 96), (60, 82), (56, 62)], 6, 8, 11, rider); s.limb([(50, 90), (62, 80), (72, 89)], 9, 4, 16, rider, .3); s.ball(50, 106, 9, 6, 14, skin); s.part([(39, 106), (42, 118), (53, 121), (62, 113), (60, 108)], 5, 5, 17, rider); s.limb([(40, 110), (28, 108), (20, 100)], 6, 3, 12, rider, .4)


def peacock(s, body=BLUE, fan=GREEN, eye=GOLD):
    """In full display, seen from the front."""
    n = 11
    for ring, m, r in ((0, n, 58), (1, n - 1, 42)):
        for i in range(m):
            a = 180 * (i + .5 * ring) / (n - 1) if ring else 180 * i / (n - 1); a = -8 + a * 196 / 180; q = lambda t: (50 + t * math.cos(R(a)), 30 + t * math.sin(R(a)))
            s.limb([q(8), q(r)], 6, 2, ring * 1.5, fan, -.6); s.ball(*q(r), 8.6, 4, 1 + ring * 1.5, eye); s.ball(*q(r), 5, 3, 4 + ring * 1.5, body)
    s.limb([(44, 12), (43, 0), (36, -3)], 4, 3, 2, eye, 0); s.limb([(56, 12), (57, 0), (64, -3)], 4, 3, 2, eye, 0)
    s.part([(50, 6), (36, 16), (34, 34), (44, 50), (45, 64), (55, 64), (56, 50), (66, 34), (64, 16)], 9, 12, 8, body); s.ball(50, 69, 8.5, 6, 12, body); s.part([(46, 69), (54, 69), (50, 59)], 4, 3, 18, eye, 0)
    for a in (-6, 0, 6): s.limb([(50 + a * .4, 76), (50 + a, 86)], 2.6, 2, 14, eye, -.5)
    s.dot(46.5, 71, 1.4, WHITE); s.dot(53.5, 71, 1.4, WHITE)


def fish(s, cx, c, d=INKY, flip=1, cy=50, k=1.):
    q = lambda pts: [(cx + flip * a * k, cy + b * k) for a, b in pts]
    s.part(q([(0, 50), (13, 36), (17, 14), (12, -12), (4, -28), (-4, -28), (-12, -12), (-17, 14), (-13, 36)]), 8, 14 * k, 0, c); s.part(q([(0, -22), (18, -50), (6, -44), (0, -48), (-6, -44), (-18, -50)]), 5, 5, 1, c, 2)
    s.part(q([(14, 18), (26, 4), (24, -6), (11, 0)]), 4, 4, 0, c, 0); s.part(q([(-14, 18), (-26, 4), (-24, -6), (-11, 0)]), 4, 4, 0, c, 0); s.mark(q([(-13, 26), (0, 20), (13, 26)]), 3, d)
    for i in range(3): s.mark(q([(-12 + i * 2, 8 - i * 11), (0, 1 - i * 11), (12 - i * 2, 8 - i * 11)]), 2.4, d)
    s.dot(cx - 6 * k, cy + 35 * k, 2.6 * k, d); s.dot(cx + 6 * k, cy + 35 * k, 2.6 * k, d)
def fishes(s, c=GOLD): fish(s, 24, c, flip=1); fish(s, 76, c, flip=-1)


def bow(s, c=GOLD, a=WHITE):
    """A drawn bow with the arrow on the string, pointing up."""
    s.limb([(-2, 40), (6, 54), (24, 72), (50, 80), (76, 72), (94, 54), (102, 40)], 10, 6, 2, c, 0); s.ball(-3, 39, 6, 5, 3, c); s.ball(103, 39, 6, 5, 3, c)
    s.limb([(-2, 40), (50, 10)], 3.4, 2, 0, a, 0, 0); s.limb([(102, 40), (50, 10)], 3.4, 2, 0, a, 0, 0); s.limb([(50, 6), (50, 98)], 5.4, 4, 5, a, 0, 0); s.part([(50, 116), (62, 94), (50, 99), (38, 94)], 6, 5, 6, a, 0)
    for i in range(3): s.limb([(50, 12 + i * 7), (40, 4 + i * 7)], 5, 3, 4, a, 0, 0); s.limb([(50, 12 + i * 7), (60, 4 + i * 7)], 5, 3, 4, a, 0, 0)


def blade(s, cx, cy, ang, l, c=SILVER, hilt=GOLD, curve=0., w=9.):
    """A talwar: curved blade, short swelling grip, disc for a pommel, a guard no wider than the hand."""
    T = lambda pts: s.turn(cx, cy, ang, pts); n = 10; sg = -1 if curve < 0 else 1; mid = [(l * i / n, curve * (i / n) ** 2) for i in range(n + 1)]; half = lambda i: w / 2 * (1. if i < n - 3 else (n - i) / 3.2)
    s.part(T([(x, y + half(i)) for i, (x, y) in enumerate(mid)] + [(x, y - half(i)) for i, (x, y) in reversed(list(enumerate(mid)))]), 5, w * .4, 4, c, 0)
    s.limb(T([(-16, 0), (-8, 0), (0, 0)]), 8, 5, 6, hilt, 0, 0); s.part(T([(-1, -8), (5, -8), (7, 0), (5, 8), (-1, 8)]), 5, 3, 7, hilt, 0); s.limb(T([(0, 8 * sg), (-9, 10 * sg), (-17, 5 * sg)]), 3.4, 4, 5, hilt, 0); s.ball(*T([(-18, 0)])[0], 7.5, 5, 7, hilt); s.ball(*T([(-18, 0)])[0], 3, 3, 11, RED)
def sword(s, c=SILVER, h=GOLD): blade(s, 20, 18, 34, 92, c, h, 20, 14)
def swords(s, c=SILVER, h=GOLD, curve=16): blade(s, 14, 14, 42, 104, c, h, curve, 11); blade(s, 86, 14, 138, 104, c, h, -curve, 11)


def axe(s, c=SILVER, h=GOLD):
    s.limb([(40, -6), (48, 106)], 7, 5, 2, h, 0, 0); s.part([(44, 90), (58, 94), (76, 108), (92, 88), (94, 62), (80, 42), (62, 58), (42, 62)], 7, 9, 4, c, 3); s.mark([(74, 104), (88, 86), (89, 64), (78, 47)], 3, GREY); s.part([(46, 86), (30, 92), (22, 76), (42, 68)], 5, 5, 4, c, 0); s.ball(49, 108, 6, 5, 4, h); s.ball(39, -7, 6, 5, 4, h)


def sun(s, c=GOLD, rays=16, r=26, R_=52, wavy=False, core=None):
    for i in range(rays):
        a = 360 * i / rays; w = 180 / rays * .8; l = R_ * (1 if i % 2 == 0 or not wavy else .84); q = lambda t, b: (50 + t * math.cos(R(a + b)), 50 + t * math.sin(R(a + b)))
        s.part([q(r - 3, -w), q(l, 0), q(r - 3, w)], 4, 3, 0, c, 0)
    s.ball(50, 50, r, 8, 2, c)
    if core: s.ball(50, 50, r * .62, 5, 9, core)


def star(s, c=GOLD, n=16, r0=12, r1=50):
    """Rays that run to points from a flower in the middle."""
    for i in range(n):
        a = 360 * i / n; l = r1 if i % 2 == 0 else r1 * .72; q = lambda t, b: (50 + t * math.cos(R(a + b)), 50 + t * math.sin(R(a + b))); s.part([q(r0, -10), q(l * .55, -180 / n * .62), q(l, 0), q(l * .55, 180 / n * .62), q(r0, 10)], 5, 3, 0, c, 0)
    for i in range(8): s.ball(50 + 7.4 * math.cos(R(45 * i)), 50 + 7.4 * math.sin(R(45 * i)), 4, 4, 3, c)
    s.ball(50, 50, 4.6, 5, 5, c)


def anchor(s, c=GOLD):
    s.limb([(50, 8), (50, 86)], 9, 5, 2, c, 0, 0); s.limb([(12, 38), (18, 18), (34, 5), (50, 2), (66, 5), (82, 18), (88, 38)], 9.5, 6, 3, c, 0); s.part([(2, 30), (13, 52), (24, 30)], 5, 4, 4, c, 0); s.part([(76, 30), (87, 52), (98, 30)], 5, 4, 4, c, 0); s.limb([(24, 76), (76, 76)], 8, 5, 3, c, 0, 0)
    s.ball(24, 76, 6, 4, 4, c); s.ball(76, 76, 6, 4, 4, c); s.limb([(50 + 10 * math.cos(R(i * 30)), 96 + 10 * math.sin(R(i * 30))) for i in range(13)], 6, 4, 3, c, 0, 2)


def ship(s, hull=GOLD, sail=WHITE, d=INKY, masts=2):
    s.part([(-8, 44), (2, 26), (20, 14), (50, 10), (80, 14), (98, 26), (110, 48), (92, 38), (50, 34), (10, 37)], 9, 10, 4, hull, 3); s.mark([(2, 32), (22, 23), (50, 20), (78, 23), (100, 34)], 3, d)
    for i, x in enumerate((32, 68) if masts == 2 else (50,)):
        s.limb([(x, 30), (x, 104)], 5, 4, 3, hull, 0, 0); s.part([(x - 17, 92), (x + 15, 92), (x + 20, 68), (x + 14, 44), (x - 16, 44), (x - 11, 68)], 7, 10, 5, sail, 2); s.mark([(x - 13, 68), (x + 19, 68)], 2.2, GREY); s.limb([(x, 104), (x + 13, 101), (x + 22, 105)], 5, 3, 3, RED, .4)
    for i in range(4): s.limb([(20 + i * 18, 20), (12 + i * 18, 0)], 4.4, 3, 2, hull, 0, 0)


def hills(s, c=GOLD, d=INKY):
    """Three arched hills over a river, from the silver coins of the Satraps."""
    for x, y, z in ((25, 22, 0), (75, 22, 0), (50, 58, 5)): s.part([(x - 25, y), (x - 23, y + 24), (x - 10, y + 42), (x + 10, y + 42), (x + 23, y + 24), (x + 25, y)], 8, 9, z, c, 3); s.part([(x - 13, y), (x - 12, y + 17), (x, y + 28), (x + 12, y + 17), (x + 13, y)], 1, 2, z + 9, d, 3)
    s.limb([(-8, 8), (8, 14), (25, 5), (42, 13), (58, 5), (75, 13), (92, 6), (108, 11)], 7, 3, 4, c, 0)


def fort(s, c='#a8763a', d=INKY, flag=RED):
    """Low, broad earthen bastions with a gate between them."""
    s.part([(-6, 8), (106, 8), (104, 44), (-4, 44)], 5, 4, 0, c, 0)
    for x in (4, 96): s.part([(x - 24, 4), (x + 24, 4), (x + 18, 62), (x - 18, 62)], 9, 14, 3, c, 0); [s.part([(x - 19 + i * 13.5, 60), (x - 9 + i * 13.5, 60), (x - 9 + i * 13.5, 70), (x - 19 + i * 13.5, 70)], 7, 3, 4, c, 0) for i in range(3)]; s.mark([(x - 21, 34), (x + 21, 34)], 2.6, d, None, 0)
    for i in range(4): s.part([(27 + i * 13, 42), (35 + i * 13, 42), (35 + i * 13, 52), (27 + i * 13, 52)], 5, 2, 0, c, 0)
    s.part([(37, 4), (63, 4), (63, 26), (50, 38), (37, 26)], 1, 1, 8, d, 0); s.limb([(50, 50), (50, 100)], 4, 3, 1, WHITE, 0, 0); s.part([(50, 100), (82, 90), (50, 78)], 4, 4, 2, flag, 0)


def hillfort(s, c=GOLD, d=INKY, wall=WHITE):
    """A steep hill with a wall round its foot and a tower on its head: Devagiri."""
    s.part([(4, 6), (20, 34), (34, 66), (42, 78), (60, 78), (68, 62), (82, 34), (98, 6)], 9, 18, 0, c, 3)
    for q in ([(30, 48), (42, 40), (36, 26)], [(60, 60), (56, 44), (66, 30)], [(74, 34), (80, 20)]): s.mark(q, 3, d)
    s.part([(38, 76), (62, 76), (62, 98), (56, 98), (56, 92), (53, 92), (53, 98), (47, 98), (47, 92), (44, 92), (44, 98), (38, 98)], 6, 3, 6, wall, 0); s.part([(46, 76), (54, 76), (54, 84), (50, 88), (46, 84)], 1, 1, 12, d, 0)
    s.part([(-4, 2), (104, 2), (104, 18), (-4, 18)], 5, 3, 8, wall, 0)
    for i in range(9): s.part([(-4 + i * 12.6, 17), (4 + i * 12.6, 17), (4 + i * 12.6, 25), (-4 + i * 12.6, 25)], 5, 2, 8, wall, 0)
    s.part([(42, 2), (58, 2), (58, 14), (50, 21), (42, 14)], 1, 1, 14, d, 0)


def crocus(s, petal='#9a86d8', stamen='#e8501a', leaf=GREEN):
    for a, l in ((-34, 52), (34, 52), (-18, 40), (18, 40)): s.limb([(50, 2), (50 + a * .5, l * .6), (50 + a * 1.15, l)], 5, 3, 0, leaf, .5)
    s.limb([(50, 0), (50, 40)], 7, 4, 1, WHITE, 0, 0)
    for a, z in ((-46, 1), (46, 1), (-24, 3), (24, 3), (0, 5)): s.part(s.turn(50, 36, a, [(0, 0), (-12, 20), (-14, 44), (0, 70), (14, 44), (12, 20)]), 7, 9, z, petal); s.mark(s.turn(50, 36, a, [(0, 14), (0, 60)]), 2, WHITE if s.fine else petal, None, 0)
    for a in (-20, 0, 20): s.limb(s.turn(50, 46, a, [(0, 0), (0, 36), (a * .1, 48)]), 6, 4, 13, stamen, -.5)


def sixarm(s, c=GOLD, b=None):
    """The six-armed mark of the silver coins of Magadha: arrows and ovals in turn round a disc."""
    b = b or c
    for i in range(6):
        T = lambda pts: s.turn(50, 50, 60 * i, pts)
        s.limb(T([(0, 8), (0, 34)]), 6, 4, 1, c, 0, 0)
        if i % 2: s.ball(*T([(0, 42)])[0], 10.5, 5, 2, b); s.ball(*T([(0, 42)])[0], 4.6, 2, 7, INKY)
        else: s.part(T([(-13, 32), (0, 54), (13, 32), (0, 38)]), 5, 4, 2, c, 0)
    s.ball(50, 50, 12, 6, 3, c); s.ball(50, 50, 5, 3, 9, INKY)


def tamgha_kushan(s, c=GOLD):
    """The mark of Kanishka: four prongs on a ring, on a foot."""
    s.limb([(50, 4), (50, 40)], 9, 5, 1, c, 0, 0); s.limb([(28, 4), (72, 4)], 9, 5, 1, c, 0, 0); s.limb([(50 + 16 * math.cos(R(i * 30)), 36 + 13 * math.sin(R(i * 30))) for i in range(13)], 8, 5, 2, c, 0, 2); s.limb([(12, 60), (50, 54), (88, 60)], 9, 5, 2, c, 0)
    for x, b in ((13, -5), (38, -1), (62, 1), (87, 5)): s.limb([(x, 60), (x + b * .4, 78), (x + b, 98)], 9, 5, 2, c, 0)


def tamgha_alchon(s, c=GOLD):
    """The mark on the coins of the Alchon Huns."""
    s.limb([(50 + 17 * math.cos(R(i * 30)), 78 + 17 * math.sin(R(i * 30))) for i in range(13)], 9, 5, 2, c, 0, 2); s.limb([(50, 62), (50, 24)], 9, 5, 2, c, 0, 0); s.limb([(10, 52), (16, 32), (34, 22), (50, 20), (66, 22), (84, 32), (90, 52)], 9, 5, 2, c, 0); s.limb([(24, 2), (50, 20), (76, 2)], 9, 5, 1, c, 0, 0)


def rings3(s, c=RED):
    for x, y in ((50, 76), (24, 30), (76, 30)): s.limb([(x + 17 * math.cos(R(i * 30)), y + 17 * math.sin(R(i * 30))) for i in range(13)], 11, 6, 2, c, 0, 2)


def tamgha_chagatai(s, c=RED):
    """A simple cattle brand: ring and two horns on a stem."""
    s.limb([(50 + 15 * math.cos(R(i * 30)), 22 + 15 * math.sin(R(i * 30))) for i in range(13)], 10, 5, 2, c, 0, 2); s.limb([(50, 38), (50, 74)], 10, 5, 2, c, 0, 0); s.limb([(14, 96), (18, 78), (34, 68), (50, 66), (66, 68), (82, 78), (86, 96)], 10, 5, 2, c, 0)


def tree(s, c=GREEN, trunk=BROWN, bloom=None):
    s.limb([(50, 0), (49, 50)], 11, 6, 0, trunk, .3); s.limb([(50, 30), (30, 52)], 6, 4, 0, trunk, .3); s.limb([(50, 34), (70, 54)], 6, 4, 0, trunk, .3); s.limb([(36, 1), (64, 1)], 6, 4, 0, trunk, 0, 0)
    for x, y, r in ((22, 58, 17), (78, 58, 17), (36, 78, 18), (64, 78, 18), (50, 60, 20), (50, 92, 15)): s.ball(x, y, r, 7, 3, c)
    if bloom: [s.ball(x, y, 5, 3, 10, bloom) for x, y in ((18, 60), (36, 82), (50, 64), (64, 82), (82, 60), (50, 96), (34, 60), (66, 60))]


def leafmark(s, c=GOLD, d=GOLD_D):
    s.part([(50, 104), (64, 94), (86, 78), (92, 52), (74, 30), (52, 26), (48, 26), (26, 30), (8, 52), (14, 78), (36, 94)], 8, 16, 1, c); s.limb([(50, 34), (50, 8), (60, -6)], 7, 5, 2, c, 0); s.mark([(50, 100), (50, 28)], 3, d, None, 0)
    for i in range(3): [s.mark([(50, 40 + i * 17), (50 + f * (28 - i * 5), 58 + i * 13)], 2.6, d, None, 0) for f in (-1, 1)]


def lys(s, c=GOLD):
    s.part([(50, 108), (66, 82), (64, 58), (57, 36), (43, 36), (36, 58), (34, 82)], 7, 9, 3, c, 3)
    for f in (-1, 1): s.part([(50 + f * a, b) for a, b in ((6, 34), (12, 56), (26, 74), (42, 74), (50, 58), (46, 42), (36, 44), (38, 56), (30, 58), (22, 46), (16, 34))], 6, 6, 2, c, 3); s.part([(50 + f * a, b) for a, b in ((4, 32), (22, 20), (28, 8), (16, 12), (8, 4), (4, 0))], 5, 5, 2, c, 2)
    s.part([(50, 32), (58, 14), (50, -4), (42, 14)], 5, 5, 3, c, 0); s.part([(26, 28), (74, 28), (74, 38), (26, 38)], 5, 3, 9, c, 0)
def lilies(s, c=GOLD):
    ox, oy, k, f = s.o
    for x, y in ((-34, 27), (34, 27), (0, -27)): s.at(ox + 50 * k + x * k * 1.25, oy - 50 * k - y * k * 1.25, k * .56); lys(s, c)


def sphere(s, c=GOLD, band=RED):
    """A globe of rings, the device of King Manuel."""
    for i in range(2): s.limb([(50 + 38 * math.cos(R(j * 15)), 54 + 38 * math.sin(R(j * 15))) for j in range(25)], 6.5, 5, 2, c, 0, 1)
    s.limb([(50 + 15 * math.cos(R(j * 15)), 54 + 38 * math.sin(R(j * 15))) for j in range(25)], 4.6, 3, 1, c, 0, 1); s.limb([(12, 54), (50, 46), (88, 54)], 4.6, 3, 1, c, 0); s.limb([(18, 74), (50, 68), (82, 74)], 4.2, 3, 1, c, 0); s.limb([(18, 34), (50, 27), (82, 34)], 4.2, 3, 1, c, 0)
    s.limb([(20, 32), (80, 78)], 12, 4, 5, c, 0, 0); s.limb([(22, 33.6), (78, 76.4)], 5.6, 2, 9, band, 0, 0); s.limb([(50, 92), (50, 104)], 6, 4, 3, c, 0, 0); s.ball(50, 106, 6, 4, 4, c); s.limb([(50, 16), (50, 2)], 7, 4, 3, c, 0, 0); s.limb([(34, 0), (66, 0)], 8, 4, 3, c, 0, 0)


def dragonlion(s, c=GOLD, wing=RED, m=GREEN):
    """The winged lion-dragon of the Ahom kings, walking, tail and tongue of flame."""
    cat(s, c, m, None); s.part([(30, 66), (22, 86), (10, 104), (30, 100), (34, 110), (46, 98), (54, 104), (60, 86), (62, 66), (46, 58)], 6, 9, 9, wing, 3)
    for q in ([(34, 66), (28, 92)], [(44, 66), (42, 98)], [(54, 68), (54, 94)]): s.mark(q, 3, GOLD, None, 0)
    s.limb([(88, 94), (80, 108), (68, 112)], 6, 4, 9, c, .6); s.limb([(97, 94), (100, 108), (92, 118)], 6, 4, 9, c, .6); s.limb([(108, 70), (118, 66), (122, 74), (130, 70)], 5, 3, 8, wing, .5)
    for i in range(5): s.ball(22 + i * 10, 50, 3, 2, 8, m)


def disc(s, c=WHITE, r=44, inner=None):
    s.ball(50, 50, r, 7, 1, c)
    if inner: s.ball(50, 50, r * .66, 4, 6, inner)


def lionsun(s, c=GOLD, m=GOLD_D, sunc=YELLOW):
    """The sun rising behind the back of a lion."""
    ox, oy, k, f = s.o; H0, C0 = s.H.copy(), s.C.copy(); s.H[:] = -99; s.at(ox + f * 40 * k, oy - 76 * k, k * .86); sun(s, sunc, 16, 25, 50); M = s.H > -90; back = np.where(M, s.H - 14, -99), s.C.copy()
    s.H[:] = -99; s.o = (ox, oy, k, f); lion(s, c, m); N = s.H > -90; s.H = np.where(N, s.H, back[0]); s.C = np.where(N[..., None], s.C, back[1])


def lancer(s, c='#efe6d2', rider=RED): horse(s, c, INKY, rider)


def arrows7(s, c=GOLD):
    """The lion of the States with a sword and a sheaf of arrows."""
    rampant(s, c, GOLD_D, c); s.limb([(94, 92), (108, 120)], 6, 4, 3, SILVER, 0, 0); s.limb([(86, 100), (102, 90)], 5, 4, 4, c, 0, 0)
    for a in (-14, 0, 14): s.limb(s.turn(98, 66, -52 + a, [(-16, 0), (22, 0)]), 4, 3, 5, WHITE, 0, 0)


def crownmark(s, c=GOLD, j=RED):
    s.part([(8, 20), (92, 20), (94, 38), (6, 38)], 6, 4, 4, c, 0); s.part([(8, 36), (0, 84), (26, 58), (34, 96), (50, 62), (66, 96), (74, 58), (100, 84), (92, 36)], 6, 6, 2, c, 0)
    for x, y in ((0, 88), (34, 100), (66, 100), (100, 88)): s.ball(x, y, 7, 5, 4, c)
    for x in (24, 50, 76): s.ball(x, 29, 6, 3, 10, j)


def pillar(s, c=GOLD):
    """A stone pillar with a bell and a slab, as Yashodharman set up at Sondani."""
    s.part([(41, 6), (59, 6), (57, 70), (43, 70)], 7, 8, 1, c, 0); s.part([(26, -2), (74, -2), (74, 8), (26, 8)], 5, 3, 3, c, 0); s.part([(43, 68), (57, 68), (68, 84), (32, 84)], 7, 6, 3, c, 3); s.part([(28, 84), (72, 84), (72, 94), (28, 94)], 5, 3, 5, c, 0)
    s.part([(34, 94), (66, 94), (66, 112), (34, 112)], 6, 4, 4, c, 0); s.mark([(34, 103), (66, 103)], 3, INKY, None, 0); [s.mark([(47 + i * 6, 10), (47 + i * 6, 66)], 2, GOLD_D, None, 0) for i in range(2)]


def palm(s, c=GREEN, t=BROWN):
    s.limb([(46, 0), (48, 40), (51, 70)], 9, 5, 0, t, .3); [s.mark([(40, 8 + i * 11), (58, 10 + i * 11)], 2.4, INKY, None, 0) for i in range(5)]
    for a in (-20, 10, 40, 70, 90, 110, 140, 170, 200): e = (51 + 42 * math.cos(R(a)), 72 + 34 * math.sin(R(a))); s.part([(51 - 6 * math.sin(R(a)), 72 + 6 * math.cos(R(a))), (51 + 30 * math.cos(R(a + 14)), 72 + 28 * math.sin(R(a + 14))), e, (51 + 30 * math.cos(R(a - 14)), 72 + 28 * math.sin(R(a - 14))), (51 + 6 * math.sin(R(a)), 72 - 6 * math.cos(R(a)))], 5, 5, 3, c, 0)


def goose(s, c=WHITE, d=RED):
    from_ui(s, c, lambda U, x, y, k, f: U.goose(s, x, y, k, 0, 6, f)); s.part([(88, 96), (106, 87), (89, 84)], 4, 3, 9, d, 0); s.dot(85, 91, 2, INKY)
    for i in range(3): s.mark([(56 - i * 3, 45 - i * 5), (36, 45 - i * 5), (12 + i * 3, 48 - i * 6)], 2.4, d if s.fine else GREY)


def chariot(s, c=GOLD, d=RED):
    s.limb([(50 + 27 * math.cos(R(j * 30)), 28 + 27 * math.sin(R(j * 30))) for j in range(13)], 7, 5, 4, c, 0, 2); [s.limb([(50 - 26 * math.cos(R(a)), 28 - 26 * math.sin(R(a))), (50 + 26 * math.cos(R(a)), 28 + 26 * math.sin(R(a)))], 4.4, 3, 3, c, 0, 0) for a in (0, 45, 90, 135)]; s.ball(50, 28, 7, 6, 6, c)
    s.part([(14, 52), (80, 52), (92, 86), (78, 86), (66, 70), (24, 70), (10, 86), (4, 80)], 6, 6, 2, d, 0); s.limb([(76, 54), (104, 44), (118, 56)], 7, 4, 2, c, .2); s.limb([(24, 68), (24, 112)], 4, 3, 1, c, 0, 0); s.part([(24, 112), (62, 104), (24, 92)], 4, 4, 2, d, 0)


def stripes_tiger(s, c=BLACK): pass


# ------------------------------------------------------------------ cloths: outline of the loose side, x from 0 to the width, y from 0 (top) to 100
SHAPES = {
    'rect': (140, lambda w: [(0, 0), (w, 0), (w, 100), (0, 100)], 0), 'square': (104, lambda w: [(0, 0), (w, 0), (w, 100), (0, 100)], 0), 'wide': (156, lambda w: [(0, 6), (w, 6), (w, 94), (0, 94)], 0),
    'swallow': (164, lambda w: [(0, 0), (w, 4), (w * .66, 50), (w, 96), (0, 100)], 0), 'triangle': (164, lambda w: [(0, 0), (w, 50), (0, 100)], 0),
    'pennon': (212, lambda w: [(0, 4), (w * .5, 17), (w, 30), (w * .76, 50), (w, 70), (w * .5, 83), (0, 96)], 0), 'long': (212, lambda w: [(0, 4), (w * .5, 20), (w, 46), (w, 54), (w * .5, 80), (0, 96)], 0),
    'tails3': (176, lambda w: [(0, 2), (w * .62, 5), (w, 14), (w * .68, 33), (w * 1., 50), (w * .68, 67), (w, 86), (w * .62, 95), (0, 98)], 0),
    'flame': (170, lambda w: flame(w), 0), 'round': (146, lambda w: [(0, 2), (w * .6, 2), (w * .82, 10), (w * .96, 28), (w, 50), (w * .96, 72), (w * .82, 90), (w * .6, 98), (0, 98)], 0),
    'slant': (150, lambda w: [(0, 0), (w, 14), (w * .74, 100), (0, 100)], 0), 'streamer': (236, lambda w: [(0, 14), (w * .4, 18), (w, 24), (w * .6, 50), (w, 76), (w * .4, 82), (0, 86)], 0)}


def flame(w):
    """A pennon whose long edges run out in tongues of cloth."""
    top = [(0, 0)]
    for a, b in ((0, .42), (.36, .7), (.64, .92)): y = lambda t: 1 + 40 * t ** 1.15; top += [(w * (a + (b - a) * t), y(a) + (6 if a else 0) + (y(b) - 5 - y(a) - (6 if a else 0)) * t ** .7 - 2.5 * math.sin(math.pi * t)) for t in np.linspace(.12, 1, 6)] + [(w * (b - .05), y(b) + 9)]
    return top + [(w, 50)] + [(x, 100 - y) for x, y in top[::-1]]


def cloth(spec, fine):
    """Heights and colours of the flat cloth, its outline, and where tassels hang."""
    RL.K = BIGK if fine else MAPK; name = spec.get('shape', 'rect'); w, out, _ = SHAPES[name]; w = spec.get('w', w); fr = 7 if spec.get('fringe') else 0; s = Art(w + 8, fine); q = out(w - 0)
    A = s.poly([(x, y) for x, y in q]); base = spec['cloth']; bands = base if isinstance(base, (list, tuple)) else [base]; n = len(bands); C = np.zeros((*A.shape, 3))
    how = spec.get('split', 'h'); t = {'h': s.y / 100, 'v': s.x / w, 'd': (s.x / w + s.y / 100) / 2, 'v3': np.where(s.x < w * .3, 0, .99)}[how]
    for i, c in enumerate(bands): C[(t * n >= i) & (t * n < i + 1 if i < n - 1 else True)] = lin(c)
    H = np.zeros(A.shape); d = nd.distance_transform_edt(np.pad(A, 1))[1:-1, 1:-1] / RL.K; d = np.where(s.x < d, np.maximum(d, 0), d); hoist = s.x < 1.5
    for i in range(1, n):          # seams between the bands
        e = np.abs(t * n - i) * {'h': 100, 'v': w, 'd': 110, 'v3': 1e3}[how] / n; H -= .9 * np.exp(-(e / 1.1) ** 2)
    b = spec.get('border', 6 if spec.get('hem') else 3.2); hem = spec.get('hem'); M = A & (d < b); H = np.where(M, 1.5 * np.sqrt(np.clip(1 - np.abs(d / b * 2 - 1) ** 3, 0, 1)), H)
    if hem: C[M] = lin(hem)
    else: C[M] = C[M] * .8
    if fine: st = np.abs(d - b * .82) < .42; H = np.where(A & st & ((s.x + s.y) % 4.4 < 2.6), H - .8, H); C[A & st & ((s.x + s.y) % 4.4 < 2.6)] *= .6
    if spec.get('line'): M = A & (np.abs(d - b - 5) < (1.1 if fine else 1.5)); C[M] = lin(spec['line']); H = H + .7 * M      # a thin line inside the hem
    if spec.get('deco'): spec['deco'](s, A, C, H, w)
    for fn, cx, cy, k, flip, *kw in spec.get('art', []):
        s.H[:] = -99; s.C[:] = 0; s.at(cx * w if cx <= 1 else cx, cy, k, flip); fn(s, **(kw[0] if kw else {})); E = (s.H > -90) & A; rim = nd.binary_dilation(E, iterations=int(round((1.3 if fine else 1.7) * RL.K))) & A & ~E; o = spec.get('ink', INKY)
        if o: C[rim] = lin(o); H = np.where(rim, .4, H)
        C[E] = s.C[E]; H = np.where(E, 2 + .34 * np.clip(s.H, 0, 26), H); rel = s.H - nd.gaussian_filter(np.where(E, s.H, 0), 1.6 * RL.K); C[E] *= np.clip(1 + .05 * rel[E], .55, 1.18)[:, None]
    A = A & (s.x < w)
    if fr:         # a fringe of cords along the loose edges, sewn on under the hem
        far = nd.binary_dilation(A, iterations=int(fr * RL.K)) & ~A & (s.x > 2); far &= s.y % (3 if fine else 5) < (2 if fine else 3.4); C[far] = lin(spec['fringe']); H[far] = -.4; A = A | far
    weave = .06 * np.sin(s.x * 5.2) * np.sin(s.y * 5.2) if fine else 0
    return s, A, H + weave, C, q, w


# ------------------------------------------------------------------ the wind
def wind(x, y, w, p, k):
    """Where a point of the flat cloth hangs at the moment p (0 to 1) of the loop: along, down, out, in the units of the cloth."""
    u = np.clip(x / w, 0, 1.1); a = 13 * k * (1 - np.exp(-3.4 * u)) * (1 + .35 * u); L = 88.; ph = 2 * np.pi * (x / L - p) + .012 * y
    out = a * np.sin(ph) + 2.8 * k * u * np.sin(2 * np.pi * (2 * x / L - 2 * p) + 1 + .02 * y); along = x * (1 - .055 * k) - 2.2 * k * u * np.sin(2 * ph) * .5
    return along, y + 7 * k * u ** 1.6 + 2.4 * k * u * np.sin(ph + 1.2), out


def put(x, y, z, top): return RIGHT * x + OUTW * z + Vector((0, 0, top - y))


def sheet(s, A, H, C, w, p, k, scale, top):
    """The cloth as a mesh with a front, a back and an edge between."""
    X, Y = s.x + .25 / RL.K, s.y; a, d, o = wind(X, Y, w, p, k); e = .6
    ax, dx, ox = wind(X + e, Y, w, p, k); ay, dy, oy = wind(X, Y + e, w, p, k); t1 = np.stack([ax - a, -(dx - d), ox - o], -1); t2 = np.stack([ay - a, -(dy - d), oy - o], -1); nr = np.cross(t2, t1); nr /= np.linalg.norm(nr, axis=-1, keepdims=True); nr *= np.sign(nr[..., 2:]) + (nr[..., 2:] == 0)
    p0 = np.stack([a, -d, o], -1); fr, bk = p0 + nr * (.8 + H)[..., None], p0 - nr * .8; B = np.array([RIGHT, (0, 0, 1), OUTW]); f = lambda q: (q @ B) * scale + np.array([0, 0, top])
    n = s.nx * s.ny; i = np.arange(n).reshape(s.ny, s.nx); ok = A[:-1, :-1] & A[1:, :-1] & A[:-1, 1:] & A[1:, 1:]; q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1); front = q[ok]; back = front[:, ::-1] + n; edge = []
    pad = np.pad(ok, 1)
    for sh, c0, c1 in (((0, -1), 0, 3), ((0, 1), 2, 1), ((-1, 0), 3, 2), ((1, 0), 1, 0)):      # neighbours to the left, right, above, below that are not cloth
        nb = pad[1 + sh[0]:ok.shape[0] + 1 + sh[0], 1 + sh[1]:ok.shape[1] + 1 + sh[1]]; g = q[ok & ~nb]; edge.append(np.stack([g[:, c0], g[:, c1], g[:, c1] + n, g[:, c0] + n], -1))
    F = np.concatenate([front] + ([back] if s.fine else []) + edge); v = np.concatenate([f(fr).reshape(-1, 3), f(bk).reshape(-1, 3)]); used = np.unique(F); new = np.full(2 * n, -1); new[used] = np.arange(len(used)); F = new[F].astype(np.int32); v = v[used].astype(np.float32); col = np.concatenate([C.reshape(-1, 3), C.reshape(-1, 3) * .8])[used]
    me = bpy.data.meshes.new('flag'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    sm = np.ones(len(F), bool); sm[(2 if s.fine else 1) * len(front):] = False; me.polygons.foreach_set('use_smooth', sm); me.update(calc_edges=True)
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], -1).astype(np.float32).ravel()); me.materials.append(mat('#ffffff', .85, vcol=True)); return link(bpy.data.objects.new('flag', me), None)


def tassel(at, r, c):
    m, g = mat(c, .7), mat(GOLD, .4, .3); o = [ball(r, g, None, at), loft([(-3.6 * r, r * 1.15, r * 1.15), (-2 * r, r * 1.0, r * 1.0), (-.5 * r, r * .5, r * .5)], m, None, at, seg=10)]; return o


# ------------------------------------------------------------------ pole heads
def finial(kind, z, r, wood):
    """What stands on top of the pole; r: half the width of the pole, z: where the pole ends."""
    g, st, d = mat(GOLD, .35, .35), mat('#aeb6bc', .35, .5), mat(GOLD_D, .5, .3)
    if kind == 'pot': loft([(z - r, r * 1.5, r * 1.5), (z + r * .6, r * 1.6, r * 1.6), (z + r * 2.2, r * 3, r * 3), (z + r * 4, r * 2.6, r * 2.6), (z + r * 5, r * 1, r * 1), (z + r * 6.2, r * 1.7, r * 1.7), (z + r * 7.4, r * .8, r * .8), (z + r * 9.6, r * .15, r * .15)], g)
    elif kind == 'spear':
        loft([(z - r * 2, r * 1.6, r * 1.6), (z + r, r * 1.5, r * 1.5)], g); loft([(z + r, r * 1, r * 1), (z + r * 2.4, r * 1, r * 1), (z + r * 5, r * 3, r * 1), (z + r * 8, r * 2, r * .8), (z + r * 12, r * .1, r * .1)], st, None, (0, 0, 0), (0, 0, 45), seg=8)
    elif kind == 'ball': loft([(z - r, r * 1.6, r * 1.6), (z + r, r * 1.3, r * 1.3)], g); ball(r * 2.9, g, None, (0, 0, z + r * 3.4))
    elif kind == 'leaf': loft([(z - r, r * 1.6, r * 1.6), (z + r * .8, r * 1.8, r * 1.8), (z + r * 1.6, r * .8, r * .8), (z + r * 4.4, r * 3.2, r * 1), (z + r * 6.6, r * 2.2, r * .8), (z + r * 9.5, r * .1, r * .1)], g, None, (0, 0, 0), (0, 0, 45), seg=12)
    elif kind == 'tug':              # a ring of dark horsehair under a spear point
        loft([(z - r * 7, r * 3.8, r * 3.8), (z - r * 3, r * 3.4, r * 3.4), (z, r * 1.6, r * 1.6), (z + r, r * .8, r * .8)], mat('#2a2220', .9, 0, .5, 60, .4), None, seg=16, fold=.16, nfold=8); loft([(z, r * 1.7, r * 1.7), (z + r * 1.2, r * 1.7, r * 1.7)], g); loft([(z + r, r, r), (z + r * 3, r * 2.2, r * 1), (z + r * 7.5, r * .1, r * .1)], st, None, (0, 0, 0), (0, 0, 45), seg=8)
    elif kind == 'sun':
        loft([(z - r, r * 1.6, r * 1.6), (z + r * 1.4, r * 1.2, r * 1.2)], g); c = OUTW * 0 + Vector((0, 0, z + r * 5)); b = Matrix.Rotation(R(45), 4, 'Z'); rod(c - OUTW * r * .8, c + OUTW * r * .8, r * 2.7, g, None, seg=18)
        for i in range(12): a = 2 * math.pi * i / 12; q = RIGHT * math.cos(a) + Vector((0, 0, math.sin(a))); rod(c + q * r * 2.4, c + q * r * 4.6, r * .8, g, None, r * .1, 6)


def staff(z0, z1, r, wood='#6b4022', head='pot', bands=True):
    rod((0, 0, z0), (0, 0, z1), r, mat(wood, .7, 0, .3, 14)); finial(head, z1, r, wood)


# ------------------------------------------------------------------ into pictures
def shape_only():
    """The pass that shows depth and slope (core.relief), without the costly search for hollows: a cloth has none."""
    m = bpy.data.materials.new('relief'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, e, c, cam, geo, dot = (N.new('ShaderNode' + t) for t in ('OutputMaterial', 'Emission', 'CombineColor', 'CameraData', 'NewGeometry', 'VectorMath'))
    dot.operation = 'DOT_PRODUCT'; c.inputs[0].default_value = 1; L.new(geo.outputs['Normal'], dot.inputs[0]); L.new(geo.outputs['Incoming'], dot.inputs[1]); L.new(cam.outputs['View Z Depth'], c.inputs[1]); L.new(dot.outputs['Value'], c.inputs[2]); L.new(c.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])


def expose(W, H):
    shape_only()
    a = deepen(shot(W, H), W, H); solid = a[..., 3:] / 255; red = lambda x: x.reshape(H, SS, W, SS, -1).mean((1, 3)); cov = red(solid); rgb = red(a[..., :3] * solid) / np.maximum(cov, 1e-4); return crisp(rgb, cov[..., 0])


def compose(spec, fine, phases, wood, head):
    """All pictures of one flag at one size, side by side in one render. Anchor: the pole, at the upper edge of the cloth."""
    s, A, H, C, q, w = cloth(spec, fine); size = 2.2 if fine else 1.; ppu = PPU * size; unit = CLOTH / 100; k = spec.get('wind', 1); n = len(phases); r = .021
    W = int((w + 24) * unit * ppu * 1.04 + 30 * size); W += W % 2; ax = int(16 * size); up = int(26 * size); Ht = int(up + 132 * unit * ppu * .866 + 6 * size); Ht += Ht % 2; low = 126 * unit
    g = scene(W * n, Ht, ax, up, ppu); g.hide_render = True; bpy.data.objects.remove(g); sc = bpy.context.scene; sc.cycles.samples = int(os.environ.get('SAMPLES', 16)); sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; pa.INK = .3; gold = mat(GOLD, .4, .3)
    old = set(bpy.data.objects); staff(-low - .4, 3 * unit, r, wood, head)
    for f in (.05, .5, .93): z = -100 * unit * f; rod((0, 0, z - .012), (0, 0, z + .012), r * 1.7, gold)
    if spec.get('cords'):
        for i in (0, 1): c = [RIGHT * (.02 + .03 * i) + OUTW * .03, RIGHT * (.05 + .04 * i) + OUTW * .05 + Vector((0, 0, -.12)), RIGHT * (.03 + .05 * i) + OUTW * .05 + Vector((0, 0, -.24 - .05 * i))]; tube([tuple(x) for x in spline(c, 5)], .009, mat(spec['cords'])); tassel(c[-1], .022, spec['cords'])
    pole = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update()
    for i, p in enumerate(phases):
        off = RIGHT * (i * W / ppu)
        for o in pole if i else ():
            c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = o.location + off
        sheet(s, A, H, C, w, p, k, unit, 0).location = off
        if spec.get('tassels'):
            for x, y in tips(q, w): a, d, o = wind(np.array(float(x)), np.array(float(y)), w, p, k); tassel(off + (RIGHT * float(a) + OUTW * float(o) + Vector((0, 0, -float(d)))) * unit, .022, spec['tassels'])
    rgb, sol = expose(W * n, Ht); return [(rgb[:, i * W:(i + 1) * W], sol[:, i * W:(i + 1) * W]) for i in range(n)], ax, up, up + int(round(low * ppu * .866))


def tips(q, w): return [p for i, p in enumerate(q) if p[0] > w * .8 and p[0] >= q[i - 1][0] and p[0] >= q[(i + 1) % len(q)][0]]


def pack(name, fr, ax, up, base, colours, pixel, path):
    pal = Image.fromarray(np.concatenate([x[m] for x, m in fr]).astype(np.uint8).reshape(1, -1, 3)).quantize(colours, method=Image.MEDIANCUT, kmeans=2); pal = np.array(pal.getpalette()[:colours * 3]).reshape(-1, 3).astype(np.float32); x = 0; ims = []; pos = []
    for rgb, sol in fr:
        sol = sol.copy(); sol[base:, :ax + 12] = False; o = np.zeros((*sol.shape, 4), np.uint8); o[sol, :3] = pal[((rgb[sol][:, None] - pal[None]) ** 2 * np.array([.9, 1.3, .8])).sum(-1).argmin(-1)]; o[sol, 3] = 255; im = Image.fromarray(o); b = im.getchannel('A').getbbox(); ims.append(im.crop(b)); pos.append([x, 0, b[2] - b[0], b[3] - b[1], ax - b[0], up - b[1]]); x += b[2] - b[0] + 1
        if b[2] == im.width or b[1] == 0: print('CLIPPED', name, b, im.size)
    a = Image.new('RGBA', (x - 1, max(i.height for i in ims)))
    for i, p in zip(ims, pos): a.paste(i, p[:2])
    a.save(path, lossless=True, quality=100, method=6); return pos


def flat(name):
    """A quick look at the drawing, without Blender."""
    s, A, H, C, q, w = cloth(FLAGS[name], bool(int(os.environ.get('FINE', 1)))); gx, gy = np.gradient(H)[1], np.gradient(H)[0]; L = np.clip(1 + .35 * (gx + gy), .5, 1.6)[..., None]; c = np.clip(C * L, 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    a = np.where(A[..., None], c * 255, 96).astype(np.uint8); Image.fromarray(a).save(os.path.join(OUT, name + '_flat.png'))


def make(name):
    if os.environ.get('FLAT'): return flat(name)
    spec = FLAGS[name]; wood, head = spec.get('pole', '#6b4022'), spec.get('head', 'pot'); e = {}
    p = os.path.join(OUT, name + '.json')
    if os.path.exists(p): e = json.load(open(p))
    if os.environ.get('LOOP', '1') != '0':
        fr, ax, up, base = compose(spec, False, [i / FRAMES for i in range(FRAMES)], wood, head); e['frames'] = pack(name, fr, ax, up, base, 18, 2, os.path.join(OUT, name + '.webp')); e['foot'] = base - up; e['wood'] = wood
    if os.environ.get('STILL', '1') != '0':
        fr, ax, up, base = compose(spec, True, [.12], wood, head); e['big'] = pack(name, fr, ax, up, base, 20, 2, os.path.join(OUT, name + '_big.webp'))[0]
    json.dump(e, open(p, 'w')); print('done', name, [os.path.getsize(f) for f in (os.path.join(OUT, name + x) for x in ('.webp', '_big.webp')) if os.path.exists(f)], flush=True)


def mast(name):
    """The mast on its stone foot beside the Royal Hall (pole) or the staff a bearer would hold beside his lord (staff): from the ground up to where the flag begins."""
    tall = name == 'pole'; W, H, ax, ay = (180, 330, 40, 290) if tall else (120, 270, 30, 240); g = scene(W, H, ax, ay); sc = bpy.context.scene; sc.cycles.samples = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; pa.INK = .34; w = mat('#6b4022', .7, 0, .3, 14); z = 2.9 if tall else 2.6; gold = mat(GOLD, .4, .3)
    rod((0, 0, 0), (0, 0, z), .034 if tall else .021, w, None, .021)
    if tall:
        st = mat('#a89a84', .9, 0, .25, 9, .3); box(.52, .52, .1, (0, 0, .05), st, jitter=.006); box(.38, .38, .12, (0, 0, .16), st, jitter=.006); loft([(.2, .13, .13), (.27, .15, .15), (.34, .09, .09), (.42, .055, .055)], st)
        for q in (.5, 1.15, 1.8): loft([(q - .03, .045, .045), (q, .06, .06), (q + .03, .045, .045)], gold)
    rgb, cov, sh = render_layers(g, W, H); rgb, s = crisp(rgb, cov); sh = sh if tall else sh * 0; im = sprite(rgb, s, sh, palette_of([(rgb, s)], 32)); b = im.getchannel('A').getbbox(); im = im.crop(b); im.save(os.path.join(OUT, name + '.webp'), lossless=True, quality=100, method=6)
    json.dump({'frames': [[0, 0, im.width, im.height, ax - b[0], ay - b[1]]], 'top': int(round(z * PPU * .866))}, open(os.path.join(OUT, name + '.json'), 'w')); print('done', name, im.size)


def install():
    os.makedirs(DEST, exist_ok=True); p = os.path.join(DEST, 'flags.json'); m = json.load(open(p)) if os.path.exists(p) else {}
    for j in sorted(glob.glob(os.path.join(OUT, '*.json'))):
        n = os.path.basename(j)[:-5]; m[n] = json.load(open(j)); m[n].update({k: FLAGS[n][k] for k in ('name', 'mark', 'age')} if n in FLAGS else {}); [shutil.copy(f, DEST) for f in (os.path.join(OUT, n + x) for x in ('.webp', '_big.webp')) if os.path.exists(f)]
    t = p + '.%d' % os.getpid(); open(t, 'w').write('{\n' + ',\n'.join('"%s": %s' % (k, json.dumps(m[k], separators=(',', ':'))) for k in sorted(m)) + '\n}\n'); os.replace(t, p); print('installed', len(m), 'in all', sum(os.path.getsize(f) for f in glob.glob(DEST + '/*')))


from flags_list import FLAGS_OF
FLAGS = FLAGS_OF(globals())

if __name__ == '__main__':
    if WHAT == 'install': install()
    else:
        for n in (FLAGS if WHAT == 'all' else WHAT.split(',')):
            if n.startswith('chart:'): continue
            mast(n) if n in ('pole', 'staff') else make(n)
        for f in (TMP, TMP[:-3] + 'exr'): os.path.exists(f) and os.remove(f)
