"""The seals of the legends for the campaign map: round seals of wax or struck metal, one emblem each, seen from straight above.

    python3 tools/blender/seals.py <outdir> draft            quick grey-light pictures of all without Blender, and sheet.png
    python3 tools/blender/seals.py <outdir> porus,ashoka     the modelled seals, 512 x 512, seal_<name>.png    (all: every one)
    python3 tools/blender/seals.py <outdir> sheet            the sheet of what lies in <outdir>, large and at 72 pixels

An emblem is drawn as a carver would cut it: parts laid over each other with their own height (relief.py, flags.py). The height field becomes
the face of the seal, a real mesh with rim, edge and thickness. No god, no sacred sign, no sun, moon or wheel, nothing cross-like, no letters.
What each emblem rests on: docs/figures/SEALS.md.
"""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
import relief as RL
RL.K = 8 if sys.argv[2] not in ('draft',) else 4
import flags as F
from flags import Art, R, elephant, peacock, boar, lancer, hillfort, ship, palm, blade
from relief import Slab, lin, smooth
import numpy as np, math
import scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont
import sealforms as SF

OUT_, WHAT_ = sys.argv[1], sys.argv[2]
N = 128                       # the seal is 128 units across, the emblem about 80
INK, DARK = '#ffffff', '#000000'
RIM = {'metal': (57.2, 61.2), 'wax': (50.5, 56)}
FORM = {'pulakeshin': 'boar', 'pratap': 'pratap', 'shivaji': 'shivaji'}          # the emblems already cut in the second way


class Seal(Art):
    """Colours of the flag drawings do not exist here: a line of another colour becomes a cut."""
    def __init__(s): Slab.__init__(s, N, N, z=-99); s.o = (0, 100, 1, 1); s.ink = INK; s.fine = True; s.fit = (0, 0, .5)
    def at(s, cx, cy, k, flip=False): x, y, f = s.fit; return Art.at(s, 64 + (cx - 64 + x) * f, 64 + (cy - 64 + y) * f, k * f, flip)
    def on(s, M, h, r, z, c):
        if h <= 2 and z >= 8: up = M & (s.H > -90); s.H = s.H - s.puff(up, 3.2, 1.5) if up.any() else s.H; return up
        return s.lay(M, h, max(r, .6), z, INK)
    def mark(s, pts, w, c=None, on=None, sub=5, deep=2.4): M = s.line(s.P(pts), max(w * s.o[2], 1.3), sub) & (s.H > -90); s.H = s.H - s.puff(M, deep, 1.); return M
    def dot(s, a, b, r, c=None): x, y = s.P([(a, b)])[0]; M = s.disc(x, y, max(r * s.o[2], 1.1)) & (s.H > -90); s.H = s.H - s.puff(M, 2.8, 1.)


# ------------------------------------------------------------------ the emblems; each works in a field 0..100, b upward
def porus(s):
    s.at(62, 73, .74); elephant(s, INK, None, trunk='up')
    s.part([(30, 70), (62, 73), (60, 52), (45, 47), (31, 52)], 3, 3, 9, INK, 3); s.mark([(34, 66), (34, 55), (45, 51), (56, 55), (57, 68)], 2)
    s.limb([(50, 74), (60, 66), (64, 54)], 9, 5, 12, INK, .3); s.part([(37, 72), (36, 90), (42, 100), (54, 100), (58, 90), (56, 72)], 6, 7, 11, INK, 4)
    s.ball(48, 109, 8.5, 6, 13); s.part([(38, 110), (40, 120), (49, 125), (58, 119), (58, 111)], 5, 4, 15, INK, 4)
    s.limb([(28, 96), (92, 118)], 3.6, 4, 12, INK, 0, 0); s.part([(89, 123), (108, 124), (93, 112)], 5, 4, 13, INK, 0); s.limb([(52, 95), (62, 93), (68, 108)], 7, 5, 17, INK, .2)

def chandragupta(s): s.at(64, 74, .78); peacock(s, INK, INK, INK)

def sitcat(s, mane=False, stripes=False, slim=1.):
    """A great cat sitting upright, looking to the right."""
    s.limb([(24, 8), (8, 6), (-4, 14), (-2, 28), (8, 34)], 7, 4, 0, INK, .1); s.ball(8, 35, 5, 4, 1)
    s.part([(20, 6), (14, 22), (20, 44), (34, 66), (50, 80), (68, 74), (70, 54), (62, 34), (56, 16), (52, 4)], 9, 16, 1)
    s.part([(18, 4), (13, 20), (20, 34), (36, 36), (47, 24), (46, 10), (56, 8), (60, 2), (30, 1)], 7, 9, 5)
    s.limb([(62, 58), (66, 36), (64, 14), (67, 4), (76, 3)], 13, 6, 4, INK, .3); s.limb([(56, 52), (56, 30), (54, 12), (57, 4), (64, 3)], 11, 5, 3, INK, .3)
    if mane:
        s.ball(58, 78, 23, 8, 4)
        for ring, (r0, r1, n) in enumerate(((14, 29, 11), (8, 21, 9))):
            for i in range(n): a = 62 + i * 236 / (n - 1); s.limb([(60 + r0 * math.cos(R(a)), 80 + r0 * math.sin(R(a))), (58 + r1 * math.cos(R(a + 8)), 77 + r1 * 1.05 * math.sin(R(a + 8)))], 8, 4, 6 + ring * 3, INK, .7)
    if not mane: s.part([(42, 72), (44, 92), (56, 104), (70, 98), (72, 74), (62, 60)], 9, 10, 5, INK, 4)
    s.ball(66, 88, 18, 9, 8); s.part([(70, 98), (82, 95), (90, 89), (91, 82), (86, 77), (74, 77), (68, 84)], 8, 7, 11, INK, 3); s.part([(64, 80), (74, 77), (84, 75), (83, 68), (72, 66), (60, 72)], 6, 4, 10, INK, 3)
    s.ball(53, 103, 7, 6, 10); s.dot(53, 103, 2.8); s.ball(68, 106, 5, 5, 6); s.mark([(90, 79), (82, 76), (74, 78)], 2.8); s.dot(76, 93, 2.8); s.mark([(72, 97), (80, 96)], 2); s.mark([(86, 93), (91, 88)], 2.2); s.mark([(66, 7), (76, 7)], 1.6)
    if stripes:
        for q in ([(24, 48), (36, 44), (40, 36)], [(31, 60), (44, 55), (48, 46)], [(41, 71), (52, 64), (56, 54)], [(16, 26), (28, 27), (34, 22)], [(16, 14), (28, 17), (36, 13)], [(60, 46), (71, 45)], [(60, 34), (71, 33)], [(59, 22), (70, 21)],
                  [(-6, 20), (2, 22)], [(4, 4), (8, 11)], [(50, 92), (61, 90)], [(48, 83), (60, 82)], [(50, 74), (62, 74)], [(60, 104), (65, 96)]): s.mark(q, 3.6, deep=3.2)

def ashoka(s):
    s.at(66, 50, .60); sitcat(s, mane=True); s.at(64, 64, 1.)
    s.part([(26, 38), (74, 38), (74, 31), (26, 31)], 5, 2, 2, INK, 0); s.part([(31, 30), (69, 30), (72, 20), (66, 13), (58, 8), (42, 8), (34, 13), (28, 20)], 8, 9, 1, INK, 3)
    for x in (-3, -2, -1, 0, 1, 2, 3): s.mark([(50 + x * 5.6, 29), (50 + x * 6., 20), (50 + x * 3.6, 9)], 1.4)
    s.part([(41, 8), (59, 8), (60, -2), (40, -2)], 6, 6, 1, INK, 0)

def samudragupta(s):
    """The bow-shaped veena of his coins: a boat-like body, a neck that curves up, strings between."""
    s.at(62, 66, .86); s.part([(-2, 26), (6, 12), (26, 3), (54, 2), (78, 10), (90, 24), (80, 30), (56, 27), (30, 27), (10, 32)], 10, 11, 2)
    s.limb([(80, 20), (98, 36), (104, 60), (96, 84), (80, 102)], 10, 7, 3, INK, .25); s.ball(79, 103, 7, 6, 5); s.limb([(8, 25), (40, 21), (80, 25)], 4, 3, 10, INK, 0)
    for i, (a, b, x) in enumerate(((84, 97, 10), (91, 88, 23), (97, 76, 36), (99, 63, 49), (99, 50, 62))): s.limb([(a, b), (x, 25)], 2.5, 3, 1, INK, 0, 0); s.ball(a + 2, b + 1, 4.6, 4, 9)
    for x in (24, 42, 60): s.ball(x, 12, 3, 2.6, 11)

def pulakeshin(s): s.at(62, 70, .80); boar(s, INK, DARK, INK)

def sword(s, cx, cy, ang, l, curve=10., w=10.):
    """A talwar without cross-guard: only the disc pommel, the grip and a small collar."""
    T = lambda pts: s.turn(cx, cy, ang, pts); n = 12; mid = [(l * i / n, curve * (i / n) ** 2) for i in range(n + 1)]; half = lambda i: w / 2 * (1. if i < n - 3 else (n - i) / 3.2)
    s.part(T([(x, y + half(i)) for i, (x, y) in enumerate(mid)] + [(x, y - half(i)) for i, (x, y) in reversed(list(enumerate(mid)))]), 6, w * .5, 12, INK, 0); s.mark(T([(6, 0), (l * .5, curve * .22), (l * .8, curve * .62)]), 1.5)
    s.limb(T([(-20, 0), (-10, 0), (2, 0)]), 8, 6, 13, INK, 0, 0); s.ball(*T([(1, 0)])[0], 6.6, 6, 14); s.ball(*T([(-22, 0)])[0], 8, 6, 14); s.dot(*T([(-22, 0)])[0], 2.6)

def naiki(s):
    """The pass at Kasahrada below Mount Abu, and a talwar standing in it."""
    s.at(64, 64, .86)
    for pts, z in (([(-14, 6), (-2, 34), (8, 60), (13, 62), (22, 88), (28, 80), (34, 58), (41, 44), (50, 24), (54, 6)], 0), ([(46, 6), (52, 26), (62, 46), (68, 62), (74, 66), (82, 96), (88, 86), (96, 58), (104, 40), (116, 6)], 0)): s.part(pts, 9, 15, z, INK, 0)
    for pts in ([(22, 88), (28, 80), (34, 58), (41, 44), (50, 24), (54, 6), (30, 6), (26, 30), (20, 44), (24, 62)], [(82, 96), (88, 86), (96, 58), (104, 40), (116, 6), (92, 6), (88, 28), (80, 44), (85, 66)]): s.part(pts, 5, 10, 5, INK, 0)
    for l in ([(8, 52), (12, 38), (6, 20)], [(14, 26), (16, 10)], [(32, 50), (34, 30), (42, 14)], [(70, 54), (72, 38), (66, 22)], [(74, 26), (74, 10)], [(94, 52), (96, 34), (104, 16)]): s.mark(l, 2.2)
    s.part([(-16, 8), (118, 8), (110, -6), (70, -16), (30, -16), (-6, -6)], 6, 6, 3, INK, 0); sword(s, 41, 18, 71, 84, 8, 12)

def bowarrow(s):
    c = lambda pts: s.turn(50, 50, -45, pts)
    s.limb(c([(-48, -22), (-44, -6), (-26, 12), (-10, 18), (0, 15), (10, 18), (26, 12), (44, -6), (48, -22)]), 9, 7, 3, INK, 0); s.ball(*c([(-49, -23)])[0], 5.5, 5, 4); s.ball(*c([(49, -23)])[0], 5.5, 5, 4); s.limb(c([(-8, 17), (0, 15), (8, 17)]), 12, 7, 5, INK, 0)
    for f in (-1, 1): s.limb(c([(f * 48, -22), (0, -46)]), 2.8, 3, 1, INK, 0, 0)
    s.limb(c([(0, -48), (0, 42)]), 5, 5, 9, INK, 0, 0); s.part(c([(0, 64), (10, 38), (0, 43), (-10, 38)]), 7, 5, 10, INK, 0)
    for i in range(4): [s.limb(c([(0, -34 + i * 6), (f * 9, -43 + i * 6)]), 4.2, 4, 8, INK, 0, 0) for f in (-1, 1)]
def prithviraj(s): s.at(64, 64, .88); bowarrow(s)

def crenels(s, x0, x1, y, n, w=.62, h=10, z=4, t=5):
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; d = (x1 - x0) / n * w / 2; s.part([(x - d, y - 1), (x + d, y - 1), (x + d, y + h * .6), (x, y + h), (x - d, y + h * .6)], t, 2, z, INK, 0)
def courses(s, x0, x1, y0, y1, n, st, w=1.5):
    for j in range(n + 1):
        y = y0 + (y1 - y0) * j / n
        if 0 < j < n: s.mark([(x0, y), (x1, y)], w, sub=0)
        if j < n:
            m = max(1, round((x1 - x0) / st))
            for i in range(m + 1): x = x0 + (i + .5 * (j % 2)) * st; s.mark([(x, y + .8), (x, y + (y1 - y0) / n - .8)], w, sub=0) if x0 < x < x1 else None

def hammir(s):
    s.at(64, 61, .84); s.part([(20, 0), (80, 0), (80, 74), (20, 74)], 6, 3, 0, INK, 0); crenels(s, 20, 80, 74, 5, h=12, z=1); courses(s, 24, 76, 50, 74, 3, 12)
    for f in (-1, 1): s.part([(50 + f * a, b) for a, b in ((26, 0), (58, 0), (53, 78), (31, 78))], 10, 17, 4, INK, 0); s.part([(50 + f * a, b) for a, b in ((28, 76), (56, 76), (56, 82), (28, 82))], 8, 3, 6, INK, 0); crenels(s, 50 + f * 42 - 14, 50 + f * 42 + 14, 82, 3, h=12, z=6, t=7); [s.mark([(50 + f * 27, y), (50 + f * 57, y)], 1.8, sub=0) for y in (18, 36, 54)]
    arch = [(33, 0), (33, 34), (38, 46), (50, 55), (62, 46), (67, 34), (67, 0)]; s.limb(arch, 6, 5, 6, INK, 0, 0); M = s.poly(s.P(arch), 0) & (s.H < 13); s.H = np.where(M, 0., s.H)
    for x in (41.5, 58.5): s.part([(x - 7.4, 0), (x + 7.4, 0), (x + 7.4, 37 if x < 50 else 41), (x + 1, 47), (x - 7.4, 41 if x < 50 else 37)], 3, 1.5, .5, INK, 0); [s.ball(x + dx, y, 2.1, 3, 3) for dx in (-3.4, 3.4) for y in (8, 19, 30)]

def krishnadevaraya(s):
    s.at(64, 80, .74); boar(s, INK, DARK, INK); s.at(64, 64, 1.); sword(s, 27, 77, 6, 62, 7, 9)

def sanga(s):
    """A round hide shield slashed in many battles, a broken talwar across it."""
    s.at(64, 64, 1.); s.ball(50, 50, 42, 10, 0); s.limb([(50 + 38.5 * math.cos(R(i * 10)), 50 + 38.5 * math.sin(R(i * 10))) for i in range(37)], 7, 5, 6, INK, 0, 0)
    s.ball(50, 50, 15, 5, 8); s.ball(50, 50, 8, 7, 12)
    for q, w in (([(24, 74), (40, 86)], 4.6), ([(58, 80), (74, 70)], 5), ([(30, 66), (46, 72)], 4.4), ([(16, 50), (28, 46)], 4), ([(76, 52), (86, 44)], 4), ([(34, 14), (52, 20)], 4.4), ([(62, 14), (72, 24)], 4)): s.mark(q, w, sub=0, deep=6)
    T = lambda pts: s.turn(24, 22, 24, pts); s.part(T([(0, -7), (34, -5.5), (41, -8), (45, -1), (51, 1), (46, 8), (38, 5), (34, 9), (0, 7)]), 8, 4, 17, INK, 0); s.mark(T([(6, 0), (36, 1)]), 1.8, sub=0); s.limb(T([(0, 0), (-20, 0)]), 9, 8, 18, INK, 0, 0); s.ball(*T([(0, 0)])[0], 8, 8, 20); s.ball(*T([(-22, 0)])[0], 9, 8, 20)

def durgavati(s):
    """The head of her war elephant with raised trunk, and the two daggers she wore."""
    s.at(64, 64, .8)
    s.limb([(78, 50), (94, 36), (112, 40), (120, 58), (114, 76), (102, 78)], 20, 9, 3, INK, .62); s.part([(24, 54), (30, 84), (48, 98), (66, 93), (80, 76), (88, 56), (80, 40), (62, 32), (36, 34)], 11, 17, 4)
    s.limb([(76, 40), (90, 22), (108, 20), (120, 28)], 9, 7, 12, INK, .65); s.part([(20, 88), (44, 86), (54, 66), (48, 40), (32, 20), (16, 30), (6, 54), (6, 76)], 7, 8, 12); s.mark([(20, 83), (41, 81), (48, 66), (43, 42), (31, 27)], 2.2); s.mark([(18, 72), (30, 60), (28, 40)], 2.4)
    s.dot(69, 66, 3.6); s.mark([(61, 73), (70, 75), (77, 69)], 2.2); [s.mark(q, 2) for q in ([(88, 54), (82, 40)], [(97, 49), (94, 35)], [(106, 50), (110, 39)], [(110, 58), (121, 54)], [(108, 66), (120, 68)])]
    s.part([(48, 97), (68, 94), (82, 78), (72, 72), (58, 79), (48, 87)], 4, 3, 14); s.mark([(54, 92), (67, 90), (76, 78)], 2)
    for y in (6, -14): x = 26; s.part([(x, y - 7), (x + 30, y - 6), (x + 62, y + 1), (x + 30, y + 7), (x, y + 7)], 8, 5, 14, INK, 0); s.mark([(x + 6, y), (x + 50, y + .6)], 1.8, sub=0); s.limb([(x - 1, y), (x - 20, y)], 8, 7, 15, INK, 0, 0); s.ball(x - 22, y, 7, 7, 16); s.ball(x, y, 6, 6, 17, ry=7.5)

def pratap(s):
    """Chetak: the head and neck of a war horse with its bridle."""
    s.at(62, 63, .90)
    s.part([(4, 0), (8, 30), (18, 58), (32, 80), (48, 92), (64, 88), (70, 70), (62, 56), (62, 34), (72, 14), (76, 0)], 11, 18, 0)
    s.part([(44, 90), (58, 96), (70, 88), (84, 70), (98, 52), (101, 42), (95, 33), (85, 34), (76, 44), (62, 52), (50, 62), (42, 76)], 10, 13, 5); s.ball(58, 68, 14, 6, 9)
    s.part([(46, 90), (46, 112), (58, 96)], 6, 4, 12, INK, 3); s.part([(56, 94), (62, 110), (68, 90)], 5, 4, 7, INK, 3)
    for i in range(9): t = i / 8; x, y = 47 - 43 * t ** 1.05, 97 - 84 * t ** 1.35; s.limb([(x, y), (x - 9, y - 1), (x - 13 + t * 3, y - 15)], 9, 5, 7 + (i % 2), INK, .7)
    s.limb([(52, 98), (64, 96), (70, 86)], 7, 5, 13, INK, .7); s.dot(72, 78, 3.2); s.mark([(66, 84), (73, 84), (78, 78)], 2); s.dot(94, 45, 2.6); s.mark([(98, 40), (88, 41), (83, 45)], 2.2)
    s.limb([(86, 68), (76, 46)], 4, 4, 14, INK, 0, 0); s.limb([(52, 92), (52, 74), (62, 54)], 4, 4, 15, INK, 0); s.limb([(62, 72), (82, 58)], 3.6, 4, 14, INK, 0, 0); s.ball(80, 52, 4, 5, 15); s.ball(62, 72, 4, 5, 16); s.limb([(80, 50), (62, 32), (38, 22), (16, 24)], 3.6, 4, 13, INK, 0)
    s.limb([(8, 8), (36, 4), (74, 10)], 7, 4, 12, INK, 0); [s.ball(14 + i * 11, 6.4 - 1.2 * math.sin(i * .9), 2.4, 3, 15) for i in range(6)]

def shivaji(s):
    """A fort of the Sahyadri: a table mountain with its black scarp, a wall with round bastions along the edge, a stair to the gate."""
    s.at(64, 64, .86)
    s.part([(-12, 0), (2, 16), (14, 28), (18, 44), (24, 48), (76, 48), (82, 42), (86, 28), (100, 14), (114, 0)], 9, 20, 0, INK, 0); s.part([(17, 38), (20, 60), (80, 60), (84, 38), (74, 43), (66, 36), (57, 42), (48, 35), (39, 42), (30, 36)], 8, 5, 3, INK, 0)
    for l in ([(28, 57), (27, 42)], [(39, 57), (39, 45)], [(66, 57), (66, 41)], [(75, 57), (75, 45)], [(24, 32), (14, 14), (8, 2)], [(38, 34), (30, 18), (28, 2)], [(66, 32), (74, 16), (76, 2)], [(80, 30), (92, 14), (98, 2)]): s.mark(l, 2.2)
    s.limb([(52, 58), (54, 42), (46, 30), (54, 18), (48, 0)], 6, 4, 10, INK, -.4)
    s.part([(18, 58), (82, 58), (82, 74), (18, 74)], 5, 3, 7, INK, 0); crenels(s, 18, 82, 74, 7, h=9, z=7)
    for x in (18, 82): s.part([(x - 10, 55), (x + 10, 55), (x + 8.5, 80), (x - 8.5, 80)], 9, 9, 8, INK, 0); crenels(s, x - 9, x + 9, 80, 2, h=9, z=9, w=.72)
    s.part([(38, 56), (62, 56), (61, 90), (39, 90)], 8, 4, 9, INK, 0); crenels(s, 38, 62, 90, 3, h=10, z=10, w=.7); s.part([(44, 57), (56, 57), (56, 68), (50, 76), (44, 68)], 2, 1.5, 20, INK, 0)

def gallop(s):
    """A horse at full stretch with its rider, lance levelled."""
    for q in ([(24, 46), (8, 38), (-8, 26), (-18, 22)], [(74, 44), (92, 34), (106, 36), (112, 30)]): s.limb(q, 12, 4, -1, INK, .55)
    s.limb([(12, 56), (-4, 64), (-18, 58), (-28, 62)], 9, 4, 0, INK, .5); s.part([(8, 42), (10, 58), (26, 64), (50, 60), (72, 66), (86, 58), (84, 44), (70, 37), (46, 40), (26, 36)], 9, 13, 1)
    s.limb([(20, 48), (12, 30), (-4, 18), (-12, 10)], 14, 6, 3, INK, .62); s.limb([(76, 48), (92, 48), (98, 34), (110, 38)], 12, 6, 3, INK, .55)
    s.part([(66, 58), (82, 86), (94, 92), (98, 80), (90, 66), (84, 50)], 8, 9, 3, INK, 3); s.part([(84, 90), (96, 95), (110, 84), (118, 74), (112, 68), (100, 72), (88, 78)], 8, 7, 5, INK, 3); s.part([(86, 91), (86, 101), (94, 95)], 5, 3, 7, INK, 3); s.dot(101, 85, 2.2)
    for i in range(6): s.limb([(87 - i * 3.4, 92 - i * 5.6), (77 - i * 3.4, 92 - i * 5), (69 - i * 3, 88 - i * 5)], 6, 4, 7, INK, .5)
    s.part([(34, 60), (56, 60), (56, 42), (36, 42)], 3, 3, 8, INK, 3); s.limb([(48, 62), (60, 50), (54, 34), (62, 32)], 10, 6, 11, INK, .35)
    s.part([(36, 60), (40, 80), (50, 92), (62, 88), (62, 74), (54, 58)], 7, 8, 11, INK, 4); s.ball(64, 97, 8, 6, 13); s.part([(54, 98), (56, 109), (66, 112), (74, 105), (73, 99)], 5, 4, 15, INK, 4); s.limb([(55, 104), (42, 102), (32, 94)], 5, 4, 12, INK, .5)
    s.limb([(4, 74), (124, 92)], 3.8, 5, 17, INK, 0, 0); s.part([(121, 97), (142, 95), (123, 86)], 6, 4, 18, INK, 0); s.limb([(52, 85), (60, 78), (72, 84)], 7.5, 5, 19, INK, .2)
def bajirao(s): s.at(60.5, 66, .67); gallop(s)

def chandbibi(s):
    """A fort wall; the gap in it closed again with rough stones."""
    s.at(64, 60, .86); s.part([(-2, 0), (102, 0), (100, 68), (0, 68)], 5, 3, 0, INK, 0); crenels(s, 0, 30, 68, 2, h=16, z=1, w=.7); crenels(s, 70, 100, 68, 2, h=16, z=1, w=.7); courses(s, 0, 100, 0, 68, 5, 17, 1.8)
    M = s.poly(s.P([(24, 84), (28, 68), (25, 54), (33, 40), (31, 27), (40, 14), (43, 4), (58, 5), (62, 16), (70, 29), (68, 42), (75, 55), (73, 68), (77, 84)])); s.H = np.where(M, -2.2, s.H); g = np.random.default_rng(11)
    for y, h, x0, xs in ((6, 11, 43, (15,)), (18.5, 11.5, 36, (14, 13)), (31.5, 12, 33.5, (13, 20)), (45, 12.5, 28.5, (19, 11, 13)), (59, 13, 28, (12, 17, 15)), (73.5, 12, 30, (20, 18))):
        x = x0
        for w in xs: j = lambda: g.uniform(-1.6, 1.6); s.part([(x + .8 + j(), y + j()), (x + w * .5, y - .6 + j()), (x + w - .8 + j(), y + 1 + j()), (x + w - .6 + j() * .6, y + h * .6), (x + w - 2 + j(), y + h - 1), (x + w * .45, y + h + j() * .6), (x + 2 + j(), y + h - 1.4)], 9, 4, 3 + g.uniform(-.5, 1.5), INK, 0); x += w + .6

def akbar(s):
    """A hunting cheetah with its collar; Akbar kept hundreds of them."""
    s.at(61, 67, .78)
    s.limb([(16, 60), (0, 66), (-14, 54), (-20, 36), (-10, 24), (0, 28)], 7, 5, 0, INK, .1)
    for q in ([(26, 56), (30, 36), (22, 20), (28, 3), (37, 2)], [(76, 54), (72, 30), (74, 4), (83, 3)]): s.limb(q, 12, 4, -1, INK, .5)
    s.part([(8, 54), (12, 68), (28, 72), (50, 68), (72, 74), (90, 70), (92, 54), (80, 42), (60, 44), (40, 50), (22, 46)], 9, 13, 1)
    s.limb([(18, 58), (20, 38), (10, 22), (14, 3), (24, 2)], 15, 6, 4, INK, .6); s.limb([(84, 60), (88, 34), (88, 4), (98, 3)], 13, 6, 4, INK, .5); s.limb([(80, 64), (92, 76), (98, 86)], 21, 8, 3, INK, .15)
    s.ball(101, 92, 14.5, 9, 7); s.part([(104, 100), (114, 97), (121, 90), (119, 83), (108, 80), (100, 84)], 7, 6, 10, INK, 3); s.ball(91, 104, 6, 6, 10); s.ball(104, 107, 4.6, 5, 6); s.dot(108, 96, 2.8); s.mark([(107, 93), (109, 87), (106, 80)], 2.8); s.mark([(119, 86), (112, 85)], 2.2)
    s.limb([(82, 80), (92, 72), (102, 74)], 5.5, 5, 14, INK, 0); g = np.random.default_rng(2)
    for x, y in ((18, 63), (28, 65), (38, 63), (48, 62), (58, 62), (67, 66), (77, 67), (24, 56), (34, 57), (44, 56), (54, 54), (63, 56), (72, 58), (82, 60), (16, 50), (20, 42), (70, 49), (85, 50), (88, 41), (14, 32), (88, 70), (-13, 50), (-17, 40), (6, 63)): s.dot(x + g.uniform(-1, 1), y + g.uniform(-1, 1), 2.7)

def rajaraja(s): s.at(68, 66, .86); sitcat(s, stripes=True)

def rajendra(s):
    s.at(64, 66, .80); ship(s, INK, INK, DARK, 2)
    for j, y in enumerate((-6, -15)): s.limb([(-14 + i * 16 + 8 * j, y + 4 * (-1) ** i) for i in range(9 - j)], 5, 4, 3, INK, 0)

def rudrama(s): s.at(61, 63, .74); F.cat(s, INK)

def person(s, legs, body, head, turban=True):
    for q in legs: s.limb(q, 11, 6, 3, INK, .4)
    s.part(body, 8, 9, 5, INK, 4); x, y = head; s.ball(x, y, 8, 7, 8)
    if turban: s.part([(x - 10, y + 1), (x - 8, y + 11), (x + 1, y + 15), (x + 10, y + 9), (x + 9, y + 2)], 6, 5, 10, INK, 4); s.mark([(x - 8, y + 5), (x + 8, y + 6)], 1.8)
def skandagupta(s):
    """The archer of his coins, at full draw."""
    s.at(60, 64, .94); person(s, ([(46, 44), (62, 28), (62, 6), (74, 3)], [(42, 44), (30, 26), (18, 6), (28, 2)]), [(36, 40), (32, 62), (34, 76), (54, 77), (57, 60), (54, 40)], (47, 87))
    s.part([(34, 48), (55, 48), (63, 28), (48, 32), (34, 24), (28, 30)], 6, 5, 7, INK, 3); [s.mark([(40 + i * 6, 45), (38 + i * 8, 32)], 1.6) for i in range(3)]; s.limb([(33, 47), (56, 47)], 5, 4, 12, INK, 0, 0)
    s.limb([(52, 71), (70, 71), (88, 71)], 8, 6, 12, INK, .3); s.limb([(37, 72), (22, 66), (38, 70), (50, 73)], 8, 6, 12, INK, .25)
    s.limb([(78, 108), (90, 96), (95, 80), (93, 71), (95, 62), (90, 46), (78, 32)], 6.5, 6, 11, INK, 0); s.limb([(78, 107), (50, 72.5)], 2.3, 3, 9, INK, 0, 0); s.limb([(78, 33), (50, 72.5)], 2.3, 3, 9, INK, 0, 0)
    s.limb([(46, 73), (110, 72)], 3.4, 4, 17, INK, 0, 0); s.part([(107, 78), (122, 72), (107, 66)], 6, 4, 17, INK, 0); s.limb([(36, 52), (24, 78)], 10, 5, 2, INK, 0, 0); s.mark([(20, 72), (29, 76)], 2); s.ball(22, 82, 5.5, 4, 1); s.dot(51, 88, 1.9); s.ball(55, 86, 2.6, 3, 11)

def yashodharman(s):
    s.at(64, 62, .86); s.part([(41, 6), (59, 6), (56.5, 70), (43.5, 70)], 9, 9, 1, INK, 0); s.part([(20, -8), (80, -8), (80, 0), (20, 0)], 5, 3, 1, INK, 0); s.part([(30, 0), (70, 0), (70, 9), (30, 9)], 6, 3, 2, INK, 0)
    s.part([(42, 69), (58, 69), (72, 78), (70, 88), (30, 88), (28, 78)], 9, 8, 3, INK, 3); [s.mark([(50 + i * 7.4, 86), (50 + i * 3, 70)], 1.8) for i in (-2, -1, 0, 1, 2)]; s.part([(26, 88), (74, 88), (74, 97), (26, 97)], 6, 3, 5, INK, 0); s.part([(32, 97), (68, 97), (68, 110), (32, 110)], 7, 4, 4, INK, 0)
    for x in (47, 53): s.mark([(x, 12), (x, 66)], 1.8, sub=0)

def lachit(s):
    """A long Ahom war boat with its rowers on the Brahmaputra."""
    s.at(64, 63, .82)
    for i in range(5): x = 16 + i * 15; s.part([(x - 6, 36), (x - 5, 53), (x + 1, 60), (x + 8, 52), (x + 6, 36)], 6, 5, 2, INK, 3); s.ball(x + 3, 66, 6, 6, 4); s.limb([(x + 2, 54), (x + 11, 47)], 5, 4, 8, INK, 0, 0)
    s.part([(90, 38), (89, 62), (94, 74), (102, 72), (103, 40)], 6, 5, 2, INK, 3); s.ball(97, 81, 6.6, 6, 4); s.limb([(97, 68), (110, 84), (122, 88)], 5, 5, 6, INK, .1)
    s.part([(-24, 62), (-14, 44), (4, 34), (40, 31), (80, 32), (106, 40), (122, 62), (112, 32), (92, 17), (50, 12), (10, 16), (-12, 32)], 9, 9, 7, INK, 3); s.mark([(-14, 38), (6, 27), (50, 23), (92, 27), (112, 42)], 2.4)
    for i in range(5): x = 27 + i * 15; s.limb([(x, 48), (x - 15, 3)], 3.4, 5, 14, INK, 0, 0); s.part([(x - 12, 9), (x - 17, 10), (x - 21, -5), (x - 15, -7)], 4, 2, 13, INK, 0)
    for j, y in enumerate((4, -8)): s.limb([(-12 + i * 15.5 + 8 * j, y + 3.4 * (-1) ** i) for i in range(9 - j)], 4.4, 4, 1, INK, 0)

def marthanda(s):
    s.at(82, 53, .80); s.limb([(50, -30), (42, 0), (46, 36), (56, 68)], 8.5, 7, 6, INK, .3); [s.mark([(37, -20 + i * 11), (56, -18 + i * 11)], 1.6) for i in range(8)]
    for a in (-32, -6, 22, 50, 78, 104, 130, 158, 186, 212):
        e = lambda t, d=0: (56 + t * math.cos(R(a)) - d * math.sin(R(a)), 70 + t * math.sin(R(a)) + d * math.cos(R(a)) - 30 * (t / 44) ** 2); top = [e(t, 6.6 * math.sin(math.pi * min(1, t / 46 + .12))) for t in (4, 14, 26, 36)]; bot = [e(t, -6.6 * math.sin(math.pi * min(1, t / 46 + .12))) for t in (36, 26, 14, 4)]
        s.part(top + [e(48)] + bot, 6, 4, 8 + (a % 4), INK, 3); s.mark([e(6), e(24), e(42)], 1.7); [s.mark([e(t, 1), e(t + 5, f * 7)], 1.3, sub=0) for t in (14, 22, 30) for f in (-1, 1)]
    for x, y in ((50, 62), (58, 60), (65, 65)): s.ball(x, y, 5.6, 6, 15)
    s.at(48, 82, .70); s.part([(-4, 0), (92, 0), (90, 34), (0, 34)], 6, 3, 0, INK, 0); crenels(s, 16, 92, 34, 5, h=11, z=1); s.part([(-14, 0), (24, 0), (20, 56), (-10, 56)], 9, 14, 4, INK, 0); crenels(s, -12, 22, 56, 3, h=12, z=5, t=7); [s.mark([(-14, y), (24, y)], 2, sub=0) for y in (18, 38)]; s.mark([(24, 17), (92, 17)], 2, sub=0)

def tipu(s):
    """The head of a tiger, as on the finials of his throne, his guns and his cloths."""
    s.at(64, 65, .92)
    for f in (-1, 1): s.ball(50 + f * 32, 82, 13, 7, 0); s.H = s.H - s.puff(s.disc(*s.P([(50 + f * 32, 82)])[0], 7) & (s.H > -90), 4, 4)
    s.part([(50, 94), (72, 90), (88, 72), (92, 50), (84, 30), (68, 14), (50, 8), (32, 14), (16, 30), (8, 50), (12, 72), (28, 90)], 11, 20, 2)
    for f in (-1, 1):
        q = lambda pts: [(50 + f * a, b) for a, b in pts]
        s.part(q([(30, 44), (44, 40), (48, 26), (38, 14), (24, 16)]), 5, 6, 8, INK, 3); s.ball(50 + f * 11, 31, 12.5, 8, 11, ry=10); s.part(q([(8, 60), (18, 66), (29, 65), (31, 58), (20, 53)]), 4, 3, 13, INK, 3); s.dot(50 + f * 20, 59.6, 4.2)
        for l, w in (([(0, 90), (9, 80), (4, 73)], 3.4), ([(12, 90), (22, 82), (16, 75)], 3.8), ([(27, 86), (32, 77), (26, 71)], 3.8), ([(43, 66), (35, 62)], 3.8), ([(43, 53), (31, 49)], 4.2), ([(42, 39), (30, 38)], 4.), ([(36, 25), (26, 26)], 3.6), ([(6, 66), (9, 54), (7, 44)], 2.4)): s.mark(q(l), w, deep=4)
        [s.dot(50 + f * x, y, 1.4) for x, y in ((9, 34), (15, 32), (11, 28))]
    s.part([(38, 47), (62, 47), (57, 39), (50, 35), (43, 39)], 6, 4, 18, INK, 3); s.mark([(50, 36), (50, 27)], 2.6); s.mark([(34, 21), (42, 20), (50, 27), (58, 20), (66, 21)], 3.2, deep=4)


# name: emblem, what the seal is of. Neighbours on the map differ.
ALL = {'porus': 'silver', 'chandragupta': 'indigo', 'ashoka': 'stone', 'samudragupta': 'gold', 'pulakeshin': 'copper', 'naiki': 'red', 'prithviraj': 'bronze', 'hammir': 'ochre', 'krishnadevaraya': 'gold', 'sanga': 'iron', 'durgavati': 'green', 'pratap': 'red', 'shivaji': 'copper',
       'bajirao': 'silver', 'chandbibi': 'indigo', 'akbar': 'green', 'rajaraja': 'red', 'rajendra': 'indigo', 'rudrama': 'bronze', 'skandagupta': 'silver', 'yashodharman': 'ochre', 'lachit': 'green', 'marthanda': 'copper', 'tipu': 'gold'}
KIND = {k: 'wax' if k in ('red', 'indigo', 'green') else 'metal' for k in ('silver', 'gold', 'copper', 'bronze', 'iron', 'stone', 'red', 'indigo', 'green')}
# hollows, field, what stands out, metal or not, roughness
STUFF = {'silver': ('#0e0f10', '#5b5d5c', '#dcdbd2', 1, .40, '#4b4a3c'), 'gold': ('#1e1204', '#87601c', '#ecc468', 1, .36, '#6a3f14'), 'copper': ('#140805', '#5c2f1c', '#d08a62', 1, .42, '#3b4a3c'), 'bronze': ('#0d0a04', '#4a3e1e', '#c2a45e', 1, .42, '#3f5a48'), 'iron': ('#070708', '#2b2d30', '#9fa3a4', 1, .48, '#4a2c1a'), 'stone': ('#1c1811', '#7d715b', '#d9ccaa', 0, .62, '#5c5340'),
         'red': ('#120101', '#470806', '#c4513c', 0, .38, '#2e0504'), 'indigo': ('#03050f', '#101a38', '#7488b8', 0, .40, '#0b1026'), 'green': ('#020a05', '#0d2a18', '#71a077', 0, .40, '#081a10')}
ALL.update(hammir='bronze', yashodharman='stone')          # wax only deep red, indigo and bottle green


def fitted(name, ri):
    """The form of sealforms.py, turned to our grid and brought into the round."""
    d = SF.FORMS[FORM[name]](); K, k0 = RL.K, SF.K; q = np.argwhere(d.m & ~nd.binary_erosion(d.m))[::4].astype(float); c = q.mean(0)
    for i in range(500): e = q - c; j = np.argmax((e ** 2).sum(1)); c = c + e[j] / (i + 2)
    far = np.sqrt(((q - c) ** 2).sum(1).max()) / k0; f = (ri - 2.6) / far
    if hasattr(d, 'round'): c, f = np.array([(d.H - d.round[1]) * k0, d.round[0] * k0]), ri / d.round[2]
    yy, xx = np.mgrid[0:N * K, 0:N * K]; at = [(yy / K - 64) / f * k0 + c[0], (xx / K - 64) / f * k0 + c[1]]; sg = max(k0 / f / K / 2 - .3, 0); m = nd.map_coordinates(nd.gaussian_filter(d.m.astype(np.float32), .5 + sg), at, order=1); h = nd.map_coordinates(nd.gaussian_filter(np.where(d.m, d.h, 0), sg), at, order=1); rr = np.hypot(xx / K - 64, yy / K - 64); in_ = smooth((ri - .4 - rr) / .8); s_ = getattr(d, 'dark', None); return np.clip(h, -.3, None) * f * in_, m * in_, 0 if s_ is None else nd.map_coordinates(s_, at, order=1) * in_


def face(name):
    """The whole height field, in units of the seal, its outline and how much each spot belongs to the emblem."""
    kind = KIND[ALL[name]]; s = Seal(); K = RL.K; r = np.hypot(s.x - 64, s.y - 64); ri, ro = RIM[kind]; seed = sum(map(ord, name)); an = np.arctan2(s.y - 64, s.x - 64); g = np.random.default_rng(seed); wob = lambda a, b: sum(g.uniform(.3, 1) / n ** .8 * np.cos(n * an + g.uniform(0, 6.3)) for n in range(a, b)); soft = lambda a, b: smooth((r - a) / (b - a))
    s.dark = 0
    if name in FORM: E, body, s.dark = fitted(name, ri); over = 0
    else:
        globals()[name](s); q = np.argwhere(s.H > -90)[::3] / K - 64; c = q.mean(0)
        for i in range(400): e = q - c; j = np.argmax((e ** 2).sum(1)); c = c + e[j] / (i + 2)          # the smallest circle round the emblem
        far = np.sqrt(((q - c) ** 2).sum(1).max()) / .5; s = Seal(); s.dark = 0; s.fit = (-c[1] / .5, -c[0] / .5, (ri - 2.8) / far); globals()[name](s); up = s.H > -90; E = np.where(up, np.clip(s.H, -1, 26) + 3.0, 0); E = 5.4 * (E / E.max()) ** .8; E = nd.gaussian_filter(E, .30 * K); over = (up & (r > ri - 1.5)).sum() / K / K; body = smooth(E / 1.6)
    if kind == 'metal':
        edge = 62.2 + .42 * wob(2, 9) + .10 * wob(9, 30); mid = ri + .6 * wob(1, 4) * .5; H = 3.1 * soft(mid - .5, mid + 1.1) * (1 - .30 * soft(edge - 1.6, edge)); n = s.noise(20, seed=seed) * .20 + s.noise(5, seed=seed + 1) * .07 + s.noise(1.1, seed=seed + 2) * .030
        n -= 1.0 * np.clip(s.noise(2.4, seed=seed + 3) - 2.45, 0, 1); n += np.where(H > 1.5, .16 * wob(8, 26), 0)          # pits of age, the uneven blow of the hammer on the rim
    else:
        edge = 60.2 + 1.9 * wob(2, 7) + .5 * wob(7, 16); mid = ri + .5 * wob(1, 5); H = 5.2 * soft(mid, mid + 3.2) * (1 - soft(edge - 6., edge) ** 2 * .96) + soft(mid + 1.5, mid + 5) * (.95 * s.noise(13, seed=seed) + .35 * s.noise(5, seed=seed + 4)); n = s.noise(16, seed=seed) * .20 + s.noise(5, seed=seed + 1) * .06 + s.noise(.9, seed=seed + 2) * .025
    H = np.maximum(H, E) + n; M = r < edge; H = np.where(M, H * smooth((edge - r) / 1.2) ** .5, 0); return s, H, M, np.clip(body, 0, 1), over


def colour(name, s, H, body):
    """Dark in the depths, worn bright on the high places, and stains of age between."""
    d, f, l, met, ro = STUFF[ALL[name]][:5]; stain = STUFF[ALL[name]][5]; d, f, l, st = (np.array(lin(c)) for c in (d, f, l, stain)); K = RL.K; w = lambda a: nd.gaussian_filter(H, a * K); rel, mid, fine = H - w(5), H - w(1.8), H - w(.55); hi = np.percentile(H[H > 0], 99); seed = sum(map(ord, name)) + 9
    wear = np.clip(.10 + .34 * smooth(H / hi) + .42 * smooth((rel - .2) / 2.2) + .40 * smooth((mid - .05) / .9) + .5 * np.clip(fine * 2.2, 0, .5), 0, 1); wear *= 1 + .16 * s.noise(10, seed=seed) + .08 * s.noise(2.5, seed=seed + 1); wear = np.clip(wear * (1 - .62 * s.dark), 0, 1)[..., None]
    low = np.clip(.70 * smooth((-rel - .2) / 2.) + .55 * smooth((-mid - .12) / .8) + .75 * smooth((-fine - .05) / .35), 0, .96)[..., None]; spot = (smooth((s.noise(7, seed=seed + 2) - .3) / 1.2) * (1 - wear[..., 0]) * .55)[..., None]
    c = f * (1 - wear) + l * wear; c = c * (1 - spot) + st * spot; c = c * (1 - low) + d * low; return np.clip(c * (1 + .05 * s.noise(1.4, seed=seed + 3))[..., None], 0, 1)


def quick(name, px=256):
    s, H, M, body, over = face(name); C = colour(name, s, H, body); K = RL.K; gy, gx = np.gradient(H * 1.1, 1 / K); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); L = np.array((-.52, -.56, .645)); dif = np.clip((-gx * L[0] - gy * L[1] + L[2]) * nz, 0, 1); hv = np.array((-.29, -.31, .905)); sp = np.clip((-gx * hv[0] - gy * hv[1] + hv[2]) * nz, 0, 1) ** 40
    a = C * (.28 + 1.25 * dif[..., None]) + .22 * sp[..., None]; a = np.clip(a, 0, 1) ** (1 / 2.2); im = Image.fromarray((np.dstack([a, M]) * 255).astype('uint8'), 'RGBA').resize((px, px), Image.LANCZOS); print(name, 'emblem over the rim: %.0f' % over, flush=True); return im


def model(name):
    import bpy
    s, H, M, body, over = face(name); C = colour(name, s, H, body); d, f, l, met, ro = STUFF[ALL[name]][:5]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    ny, nx = H.shape; Z = np.where(M, H + 4., 0.); X = s.x / 64 - 1; Y = 1 - s.y / 64; co = np.stack([X, Y, Z / 64], -1).reshape(-1, 3).astype('f4'); idx = np.arange(ny * nx).reshape(ny, nx); keep = nd.binary_dilation(M, iterations=1); q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[M[:-1, :-1] & M[1:, 1:] & M[1:, :-1] & M[:-1, 1:]]
    me = bpy.data.meshes.new('seal'); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(q), 4, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([C.reshape(-1, 3), np.ones((ny * nx, 1))], 1).astype('f4').ravel()); o = bpy.data.objects.new('seal', me); sc.collection.objects.link(o)
    m = bpy.data.materials.new('stuff'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; v = m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'c'; m.node_tree.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Metallic'].default_value = .82 * met; b.inputs['Roughness'].default_value = ro
    if not met: b.inputs['Coat Weight'].default_value = .30 if KIND[ALL[name]] == 'wax' else 0; b.inputs['Coat Roughness'].default_value = .22
    me.materials.append(m)
    def light(kind, p, e, size, col=(1, 1, 1)):
        L = bpy.data.lights.new(kind, kind); L.energy = e; L.color = col
        if kind == 'AREA': L.size = size
        else: L.angle = size
        q = bpy.data.objects.new(kind, L); sc.collection.objects.link(q); from mathutils import Vector; q.location = p; q.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    light('SUN', (-2.2, 2.4, 2.35), 3.3, .10, (1, .97, .91)); light('AREA', (-1.7, 1.9, 3.2), 70 if met else 38, 2.0, (1, .97, .92)); light('AREA', (2.4, -2.2, 2.2), 13, 2.6, (.80, .88, 1))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2.02; k = bpy.data.objects.new('c', cam); k.location = (0, 0, 6); sc.collection.objects.link(k); sc.camera = k
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.cycles.seed = 3; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; t = os.path.join(OUT_, '_%s.png' % name); sc.render.filepath = os.path.abspath(t); bpy.ops.render.render(write_still=True)
    im = Image.open(t).convert('RGBA').resize((512, 512), Image.LANCZOS); os.remove(t); im.save(os.path.join(OUT_, 'seal_%s.png' % name), optimize=True); print('seal', name, 'over the rim: %.0f' % over, flush=True)


def sheet(ims, path, big=256):
    W = 6; bg = (201, 178, 132); f = ImageFont.load_default(15); im = Image.new('RGB', (W * (big + 14) + 14, 4 * (big + 34) + 14 + 2 * 86), bg); d = ImageDraw.Draw(im)
    for i, (n, a) in enumerate(ims):
        x, y = 14 + i % W * (big + 14), 10 + i // W * (big + 34); b = a.resize((big, big), Image.LANCZOS); im.paste(b, (x, y), b); d.text((x + big / 2, y + big + 12), n, (50, 34, 18), f, 'mm'); b = a.resize((72, 72), Image.LANCZOS); im.paste(b, (30 + i % 12 * 132, 4 * (big + 34) + 12 + i // 12 * 84), b)
    im.save(path, optimize=True); print(path, im.size)


if __name__ == '__main__':
    os.makedirs(OUT_, exist_ok=True); names = list(ALL)
    if WHAT_ == 'draft':
        from multiprocessing import Pool
        with Pool(4) as pool: ims = pool.map(quick, names)
        sheet(list(zip(names, ims)), os.path.join(OUT_, 'sheet.png'))
    elif WHAT_ == 'sheet': sheet([(n, Image.open(os.path.join(OUT_, 'seal_%s.png' % n))) for n in names], os.path.join(OUT_, 'sheet.png'))
    else: [model(n) for n in (names if WHAT_ == 'all' else WHAT_.split(','))]
