"""The credits: a long carved wall in lamplight, words between reliefs of the four ages, and at its end the river by night. Full-resolution pictures, not sprites.

    W=1440 SAMPLES=24 python3 tools/blender/credits.py <outdir> wall[:from-to]    the wall, W picture pixels for each 1440 of its length; from-to: only this stretch
    W=640 H=360 python3 tools/blender/credits.py <outdir> name                           the owner's name alone, on a clear ground
    W=640 H=360 python3 tools/blender/credits.py <outdir> night                    the river by night (H greater than W: upright); words are laid over it by the game
Who and what is named stands in CREDITS. OWNER is the only personal name in the game; it was given by the owner on 24 December.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import pavilion as PV
from pavilion import *
from pavilion import Kept
import hall, letters
from shapely import affinity, contains_xy

OWNER = 'Juke'
# (heading, lines, lines ...): what the repository shows to have been used. An empty string leaves a gap.
CREDITS = [('A game by', OWNER),
           ('Pictures', 'Modelled and lit', 'in Blender', '', 'Python', 'NumPy and SciPy', 'Pillow, Shapely'),
           ('Music and voices', 'All music written', 'for this game', 'and played by its code', '', 'Speech model Kokoro', 'ONNX Runtime', 'WORLD vocoder, FFmpeg'),
           ('History', 'Wikipedia', 'and the works it cites', '', 'Reliefs of Sanchi', 'and Bharhut', 'Old coins and seals'),
           ('Made with', 'JavaScript and canvas', 'without a game engine', '', 'Letters cut', 'for this game', '', 'Tested with Node', 'and Playwright')]
HT, PIL, REL, TXT = 810, 58, 566, 452                 # screen pixels: height of the wall, width of a pilaster, of a relief, of a slab of words
UP, LOW = 104, 648                                     # upper and lower edge of the panels
PLAN = ['t0', 'gram', 't1', 'nagar', 't2', 'kila', 't3', 'shahi', 't4']


# ------------------------------------------------------------------ figures for the reliefs; 2 slab pixels for a screen pixel
def deep(f, k): f.H = np.where(f.H > -90, f.H * k, f.H); return f


def man(k, tool=None, seed=0, flip=False, head='turban'):
    """People at work: hoe, block (on the head), mallet, rope, pot, plough."""
    s = Fig(int(130 * k), int(175 * k), 62 * k, 168 * k, k, flip, seed); c = (RED, BLUE)[seed % 2]; j = seed % 3 * 3
    if tool == 'hoe': body(s, legs='walk', near=(20, 92 + j), far=(27, 80), head=head, seed=seed, cloth=c, lean=5); s.limb([(4, 118), (34, 66), (48, 40)], 3, 5, 12, 0, 0); s.part([(46, 44), (57, 40), (52, 26), (44, 32)], 6, 3, 12, 0, GILD)
    elif tool == 'block': body(s, legs='walk', near=(-17, 114), far=(17, 114), head=head, seed=seed, cloth=c); M = s.part([(-22, 118), (-22, 138), (22, 138), (22, 118)], 14, 3, 6, 0); s.nick([(-18, 128), (18, 128)], 1, 1.5, M, 0)
    elif tool == 'mallet': body(s, legs='step', near=(-26, 104 + j), far=(28, 76), head=head, seed=seed, cloth=c, lean=3); s.limb([(-26, 96), (-29, 122)], 3, 5, 14, 0, 0); s.part([(-40, 120), (-40, 131), (-18, 131), (-18, 120)], 9, 3, 14, 0); s.limb([(27, 70), (31, 92)], 2.6, 4, 6, 0, 0, GILD)
    elif tool == 'rope': body(s, legs='walk', near=(-22, 72), far=(-26, 80), head=head, seed=seed, cloth=c, lean=9); s.limb([(12, 86), (-10, 78), (-58, 62)], 3, 5, 15, 0, 0)
    elif tool == 'pot': body(s, legs='step' if seed % 2 else 'walk', near=(-10, 60), far=(12, 112), head='hair', seed=seed, cloth=c); [s.ball(1, y, r, 13, 6, r * .78) for y, r in ((122, 13), (140, 9.5))]; s.limb([(-8, 132), (10, 132)], 3, 5, 12, 0, 0); s.limb([(-6, 148), (8, 148)], 3, 5, 10, 0, 0)
    elif tool == 'plough': body(s, legs='walk', near=(22, 62), far=(26, 72), head=head, seed=seed, cloth=c, lean=4); s.limb([(22, 70), (30, 40), (44, 8)], 4, 6, 10, 0); s.part([(36, 12), (62, 0), (44, -3), (34, 4)], 6, 3, 9, 0, GILD); s.limb([(36, 26), (62, 40)], 4, 5, 6, 0, 0)
    return s


def hut(k, seed=0):
    """Round-gabled house of the villages, reed walls, a jar at the door."""
    s = Fig(int(170 * k), int(150 * k), 85 * k, 146 * k, k, False, seed); w = s.part([(-52, 0), (-54, 58), (54, 58), (52, 0)], 10, 5, -8, 0); [s.nick([(-50 + i * 7.6, 2), (-51 + i * 7.8, 56)], 1.1, 2.6, w, 0) for i in range(14)]; [s.nick([(-53, y), (53, y)], 1.8, 2.6, w, 0) for y in (20, 40)]
    d = s.poly(s.P([(-13, 0), (-14, 34), (0, 46), (14, 34), (13, 0)]), 0); s.flat(d, -20); s.limb([(-15, 0), (-16, 35), (0, 49), (16, 35), (15, 0)], 4, 6, 4, 0, 0)
    r = s.part([(-76, 50), (-62, 82), (-34, 106), (0, 118), (34, 106), (62, 82), (76, 50), (40, 58), (-40, 58)], 20, 16, 0, 5); [s.nick([(-72 + i * 12, 54), (-48 + i * 8, 86 + 9 * math.sin(i / 12 * math.pi)), (-16 + i * 2.7, 114)], 1.2, 3, r) for i in range(13)]; s.limb([(-20, 116), (0, 121), (20, 116)], 6, 8, 14, 0, 6, GILD); [s.ball(x, 124, 4, 7, 14, 6, GILD) for x in (-14, 0, 14)]
    s.ball(-34, 9, 9, 10, 4); s.limb([(-39, 19), (-29, 19)], 3, 4, 8, 0, 0); return s


def animal(k, kind, flip=False):
    s = Fig(int(170 * k), int(140 * k), 80 * k, 134 * k, k, flip, 3); UK.beast(s, kind, *s.P([(0, 0)])[0], k, 0, 10, flip); return s


def ox(k, seed=0, flip=False):
    """A humped plough ox, walking: deep chest, dewlap, lyre horns, legs with knee, hock and split hoof, beads round the neck."""
    s = Fig(int(180 * k), int(130 * k), 84 * k, 124 * k, k, flip, 20 + seed); leg = lambda P, w, z: [s.limb(P[i:i + 2], a, 8, z, .12) for i, a in enumerate(w)]
    def hoof(x, y, z): s.part([(x - 5, y), (x - 4, y + 6), (x + 3.5, y + 6), (x + 6, y)], 8, 2.4, z, 0, GILD); s.nick([(x + 2.4, y), (x + 1.4, y + 5)], .7, 1.4)
    leg([(-40, 48), (-31, 29), (-37, 6)], (13, 6.6), -7); hoof(-36, 0, -6); leg([(34, 44), (44, 27), (40, 7)], (10, 6), -7); hoof(41, 1, -6)
    b = s.part([(-57, 58), (-53, 74), (-38, 80), (-12, 77), (10, 78), (20, 95), (32, 91), (39, 79), (47, 66), (46, 50), (36, 37), (20, 35), (-8, 33), (-28, 38), (-48, 40)], 24, 17, -2, 5)
    s.nick([(-36, 74), (-30, 56), (-34, 42)], 1.4, 2.4, b); s.nick([(26, 82), (22, 62), (28, 44)], 1.4, 2.4, b); [s.nick([(-14 + i * 8, 71 - i), (-17 + i * 8, 56), (-13 + i * 8, 43)], .8, 1.1, b) for i in range(4)]
    leg([(-46, 56), (-42, 30), (-53, 6)], (19, 8), 5); hoof(-53, 0, 6); leg([(31, 52), (30, 27), (24, 6)], (14, 7), 5); hoof(25, 0, 6)
    for x, y in ((-42, 29), (30, 27)): s.ball(x, y, 4.6, 6, 8)
    s.part([(38, 74), (52, 70), (54, 50), (47, 36), (39, 34), (37, 50)], 13, 5, 3); [s.nick([(43 + i * 3.6, 66), (42 + i * 3, 42)], .7, 1.4) for i in range(3)]
    s.limb([(56, 91), (54, 106), (62, 118)], 5, 7, 2, .6, 6); h = s.part([(44, 78), (47, 91), (58, 94), (66, 86), (78, 72), (76, 63), (68, 62), (58, 68), (48, 68)], 20, 8, 5); s.limb([(51, 92), (44, 108), (50, 122)], 5.6, 9, 14, .6, 6); s.part([(48, 87), (37, 90), (33, 84), (41, 81)], 8, 3, 13, 5)
    s.nick([(60, 84), (63, 85.5), (66, 83.5)], 1.1, 2.6, h); s.ball(62.6, 82.4, 1.7, 4, 20); s.nick([(71, 67), (77, 67)], .8, 1.8, h); s.nick([(74, 72), (75.5, 71)], .9, 2, h)
    for t in np.linspace(0, 1, 9): s.ball(39 + 9 * t - 6 * math.sin(t * 3.14), 84 - 38 * t, 2.7, 6, 17, tint=GILD if round(t * 8) % 2 else RED)
    s.limb([(-55, 70), (-63, 54), (-60, 32)], 3.2, 6, 6, 0, 6); s.part([(-64, 34), (-57, 34), (-57, 20), (-61, 14), (-65, 21)], 9, 3, 6, 5); s.part([(10, 90), (22, 100), (40, 88), (38, 82), (22, 91)], 8, 3, 15, 5, RED); return s


def scaffold(k):
    """A pillared hall going up: finished bays, bare pillars, bamboo stages tied with rope."""
    s = Fig(int(230 * k), int(230 * k), 115 * k, 224 * k, k, False, 4)
    for x, top in ((-92, 150), (-50, 150), (-8, 150), (34, 118), (76, 84)):
        M = s.part([(x - 9, 10), (x - 8, top), (x + 8, top), (x + 9, 10)], 14, 6, -10, 0); s.part([(x - 14, 0), (x - 14, 10), (x + 14, 10), (x + 14, 0)], 12, 4, -8, 0); [s.limb([(x - 10, y), (x + 10, y)], 4, 5, 2, 0, 0) for y in (24, top * .5, top - 10)]; X, Y = s.P([(x, top * .72)])[0]; s.lotus(X, Y, 8 * k, 3, 10, 5) if top > 90 else None
        if top == 150: s.part([(x - 20, 162), (x - 9, 146), (x + 9, 146), (x + 20, 162)], 14, 5, -6, 0)
    s.part([(-116, 162), (-116, 176), (20, 176), (20, 162)], 14, 4, -4, 0); s.part([(-116, 178), (-116, 190), (-10, 190), (-10, 178)], 12, 4, -6, 0)
    for i in range(6): s.part([(-114 + i * 17, 190), (-114 + i * 17, 203), (-107 + i * 17, 209), (-100 + i * 17, 203), (-100 + i * 17, 190)], 10, 3, -8, 0) if i < 5 else None
    for x in (14, 56, 98): s.limb([(x, 0), (x + 2, 214)], 3.6, 6, 6, 0, 0)
    for y in (62, 122, 176): s.limb([(6, y), (108, y + 3)], 3.4, 6, 9, 0, 0); [s.ball(x, y + 1, 3.6, 5, 13, tint=RED) for x in (14, 56, 98)]
    return s


def big(make, k, *a):
    """A figure cut at half size and then enlarged, for the large ones: four times quicker, and still finer than the picture."""
    f = make(k / 2, *a); f.H, f.A = f.H.repeat(2, 0).repeat(2, 1), f.A.repeat(2, 0).repeat(2, 1); f.C = f.C.repeat(2, 0).repeat(2, 1); M = f.H > -90; q = nd.gaussian_filter(np.where(M, f.H, 0), .9); n = nd.gaussian_filter(M.astype(float), .9); f.H = np.where(M, q / np.maximum(n, 1e-3), -99.)
    f.ny, f.nx = f.H.shape; f.o = (f.o[0] * 2, f.o[1] * 2, k, f.o[3]); return f


def castle(k):
    """A fort of the last age: merlons, round towers, a tall gate with a cusped arch, open kiosks on top."""
    s = Fig(int(220 * k), int(176 * k), 110 * k, 170 * k, k, False, 6); w = s.part([(-108, 0), (-108, 78), (108, 78), (108, 0)], 8, 3, -12, 0); [s.nick([(-108, y), (108, y)], 1., 1.6, w, 0) for y in range(12, 78, 13)]
    mer = lambda x, y, z: s.part([(x - 5, y), (x - 5, y + 9), (x, y + 15), (x + 5, y + 9), (x + 5, y)], 9, 3, z, 0)
    for i in range(16): mer(-101 + i * 13.5, 78, -10)
    for a in (-1, 1):
        t = s.part([(a * 78 - 17, 0), (a * 78 - 14, 96), (a * 78 + 14, 96), (a * 78 + 17, 0)], 22, 14, -8, 0); [s.nick([(a * 78 - 17, y), (a * 78, y - 3), (a * 78 + 17, y)], 1.2, 2.2, t, 0) for y in (30, 62)]; s.limb([(a * 78 - 17, 97), (a * 78 + 17, 97)], 3, 6, 6, 0, 0)
    g = s.part([(-40, 0), (-40, 112), (40, 112), (40, 0)], 18, 4, -4, 0); s.limb([(-42, 112), (42, 112)], 5, 9, 4, 0, 0); arch_ = lambda f: [(-24 * f, 0)] + [(q * -24 * f * math.cos(t), 44 * f + q * 36 * f * math.sin(t)) for t in np.linspace(0, math.pi, 61) for q in [.86 + .14 * abs(math.sin(2.5 * t)) ** .7]] + [(24 * f, 0)]
    s.limb(arch_(1.22), 3, 5, 10, 0, 0, GILD); d = s.poly(s.P(arch_(1.)), 0); s.flat(d, -22); [s.lotus(*s.P([(a * 32, 92)])[0], 5 * k, 14, 8, 4) for a in (-1, 1)]
    for x, y, q in ((-78, 98, .95), (78, 98, .95)):      # a kiosk on each tower: slim posts, a wide eave, a ribbed dome with a finial
        [s.limb([(x + e * 9 * q, y), (x + e * 9 * q, y + 15 * q)], 2, 4, 2, 0, 0) for e in (-1, 0, 1)]; s.part([(x - 16 * q, y + 14 * q), (x - 11 * q, y + 20 * q), (x + 11 * q, y + 20 * q), (x + 16 * q, y + 14 * q)], 8, 3, 4, 0); m = s.part([(x - 11 * q, y + 20 * q), (x - 12 * q, y + 27 * q), (x - 7 * q, y + 34 * q), (x, y + 38 * q), (x + 7 * q, y + 34 * q), (x + 12 * q, y + 27 * q), (x + 11 * q, y + 20 * q)], 14, 8, 2, 2); [s.nick([(x + e * 6 * q, y + 21 * q), (x + e * 6 * q, y + 29 * q), (x, y + 37 * q)], .8, 1.6, m) for e in (-1, 0, 1)]; s.limb([(x, y + 37 * q), (x, y + 44 * q)], 1.6, 4, 8, 0, 0, GILD)
    [s.limb([(x, 114), (x, 131)], 2.2, 5, 2, 0, 0) for x in (-34, -20, -7, 7, 20, 34)]; top = lambda x: 146 - 14 * (x / 42) ** 2; xs = np.linspace(-42, 42, 25)      # over the gate a pillared hall under a long curved roof, as on the palaces of the time
    m = s.part([(x, top(x) - 13) for x in xs] + [(x * .8, top(x) + 4) for x in xs[::-1]], 13, 6, 2, 0); [s.nick([(x, top(x) - 12), (x * .82, top(x) + 3)], .8, 1.8, m) for x in np.linspace(-37, 37, 14)]; s.limb([(x * .8, top(x) + 5) for x in xs], 2.4, 6, 9, 0, 0, GILD); [s.ball(x, top(x * 1.25) + 9, 2.6, 6, 9, 3.6, GILD) for x in (-18, 0, 18)]
    return s


def cannon(k):
    """A bronze gun with ring bands on a carriage with a spoked wheel."""
    s = Fig(int(150 * k), int(100 * k), 70 * k, 94 * k, k, False, 8); s.limb([(-62, 6), (-30, 26), (6, 34)], 7, 8, -4, 0, 0); b = s.part([(-44, 28), (-46, 40), (-42, 50), (56, 66), (62, 66), (64, 50), (58, 48)], 22, 12, 0, 1)
    for x in (-34, -8, 20, 54): y = 41 + (x + 44) * .155; s.limb([(x + 2, y - 11), (x - 2, y + 11)], 3, 6, 14, 0, 0, GILD)
    s.ball(-50, 39, 5, 8, 6, tint=GILD); cx, cy, r = 2, 22, 22; s.limb([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0, 6.283, 40)], 4, 7, 16, 0, 0); [s.limb([(cx, cy), (cx + r * math.cos(t), cy + r * math.sin(t))], 2, 4, 15, 0, 0) for t in np.arange(0, 6.2, 6.2832 / 8)]; s.ball(cx, cy, 6, 8, 20, tint=GILD); return s


def scene_of(name):
    """One relief, REL x (LOW - UP) screen pixels."""
    w, h = REL * 2, (LOW - UP) * 2; s = Slab(w, h, seed=len(name) * 7, z=-37.); G = h - 74; put = lambda f, x, y, k, z=0., dig=12.: setin(s, deep(f, max(1., k / 2.1)), x, y, z, dig, 9)
    if name == 'gram':
        put(big(tree, 6.2, 0, 3), 230, G - 60, 4, -26, 0); put(big(tree, 5.2, 1, 8), 930, G - 90, 4, -28, 0); put(big(hut, 3.7, 1), 800, G - 120, 3.7, -16); put(big(hut, 3.0, 2), 430, G - 210, 3., -26); put(big(animal, 2.3, 'deer', True), 150, G - 270, 2.3, -26)
        put(big(man, 3.7, 'pot', 1), 1030, G + 8, 3.4, 6); put(big(man, 3.6, 'pot', 2), 880, G, 3.4, 2); put(big(ox, 3.5, 1), 560, G - 30, 3.4, -13); put(big(ox, 3.6), 500, G + 4, 3.4, 2); put(big(man, 3.9, 'plough', 2), 168, G, 3.6, 4)
    if name == 'nagar':
        put(big(hall.tree, 6.0, 1, 5), 170, G - 110, 4, -30, 0); put(big(hall.tree, 6.0, 0, 6), 960, G - 120, 4, -30, 0); [put(big(hall.soldier, 3.0, i, ('banner', 'shield', 'horn', 'shield', 'banner')[i % 5]), 130 + i * 205, G - 170 - i % 2 * 16, 3., -26) for i in range(5)]
        put(big(hall.tusker, 4.1, 3, 'war', 'up'), 905, G - 74, 3.6, -14); put(big(hall.tusker, 5.3, 1, 'king', 'curl'), 395, G + 4, 4.2, 4); put(big(hall.soldier, 3.5, 2, 'drum'), 1010, G + 8, 3.4, 8)
    if name == 'kila':
        put(big(scaffold, 4.3), 620, G - 60, 4., -22); put(big(man, 2.5, 'mallet', 1), 800, G - 60 - 4.3 * 62, 2.6, 6); put(big(man, 2.4, 'mallet', 3, True), 960, G - 60 - 4.3 * 122, 2.6, 6)
        put(big(hall.tusker, 3.9, 4, 'one', 'up'), 250, G + 4, 3.6, 6); put(big(man, 3.5, 'rope', 5), 640, G + 6, 3.4, 8); put(big(man, 3.5, 'rope', 6), 780, G + 8, 3.4, 8); put(big(man, 3.6, 'block', 3), 960, G + 6, 3.4, 8)
    if name == 'shahi':
        put(big(castle, 4.9), 566, G - 170, 4.4, -22, 0); [put(big(hall.soldier, 2.9, i, ('archer', 'shield', 'banner', 'archer', 'shield', 'banner', 'horn')[i]), 80 + i * 160, G - 170 - i % 2 * 22, 3., -22) for i in range(7)]
        put(big(hall.horseman, 4.0, 1, 'banner'), 860, G - 60, 3.6, -8); put(big(hall.horseman, 4.5, 2, 'lance'), 640, G + 4, 4., 6); put(big(cannon, 3.6), 190, G + 8, 3.6, 8); put(big(man, 3.6, 'rope', 8), 420, G + 8, 3.6, 7); put(big(hall.soldier, 3.7, 9, 'shield'), 1020, G + 10, 3.6, 8)
    g = random.Random(name); foot = G + 10 + 3 * s.noise(24, seed=60); s.H = np.where(s.y > foot, np.maximum(s.H, 10 - 34 * smoothstep(G + 14, G + 60, s.y)), s.H)
    for i in range(w // 26): leafy(s, i * 26 + g.uniform(-8, 8), G + 34, 90 + g.uniform(-34, 34), g.uniform(20, 40), 10, 8, 2)
    e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.H = np.where(e < 26, 30 - 8 * np.abs(e - 13) / 13, s.H); s.H = np.where((e >= 26) & (e < 34), np.maximum(s.H, 12), s.H)
    for x in np.arange(13, w, 26.): [bead(s, x, y, 8, 9, 24) for y in (13, h - 13)]
    for y in np.arange(39, h - 26, 26.): [bead(s, x, y, 8, 9, 24) for x in (13, w - 13)]
    chisel(s, .6); back = (s.H < -27)[..., None] * smoothstep(20, 60, e)[..., None]; dress(s, 4, paint=.95, gild=.95, amp=.7, deep=(-24., 34.)); s.C = s.C * (1 - .55 * back) + np.array(lin('#33506b')) * .55 * back; return s      # the ground was once painted blue


# ------------------------------------------------------------------ words
def line(s, t, z, y):
    """One line of letters of size z in the middle of the slab, foot at y: raised, with a ridge along every stroke. Returns where they are."""
    w = s.nx / K; mask = np.zeros(s.A.shape, bool); L = letters.lay(t, z, 16); x0, x1 = min(q.bounds[0] for _, q in L), max(q.bounds[2] for _, q in L); f = min(1., (w - 120) / (x1 - x0))
    for ch, q in L:
        q = affinity.scale(affinity.translate(q, w / 2 - (x0 + x1) / 2, 0), f, -f, origin=(w / 2, 0)); q = affinity.translate(q, 0, y); q = (q.buffer(z * .10).buffer(-z * .10) if ch in 'Jj' else q).buffer(z * .012); a, b, c, d = q.bounds
        sl = (slice(max(0, int((b - 4) * K)), int((d + 4) * K)), slice(max(0, int((a - 4) * K)), int((c + 4) * K))); m = contains_xy(q, s.x[sl], s.y[sl]); e = nd.gaussian_filter(nd.distance_transform_edt(m), 1.) / K; s.H[sl] = np.where(m, np.maximum(s.H[sl], z * .10 * np.clip(e / (z * .075), 0, 1) + 1.), s.H[sl]); s.C[sl][m] = 0; s.C[sl][m, GILD] = 1; mask[sl] |= m
    return mask


def name(w):
    """The owner's name in gilt stone letters on a clear ground, to be laid over the river by night; w picture pixels wide."""
    h = w * 44 // 100; grand(w, h, int(os.environ.get('SAMPLES', 32)), clear=True); s = bpy.context.scene; d = Slab(900, 396, seed=9); m = line(d, OWNER, 400, 300); n1 = .5 + .5 * np.clip(d.noise(4, seed=9), -1, 1); d.H = d.H + .15 * d.noise(4, seed=5) * m; g = np.zeros(m.shape + (3,)) + np.array(lin('#e6ae45')) * (.72 + .4 * n1)[..., None]
    surface(d.x / 100, -d.H / 100, (396 - d.y) / 100, weathered('gilt', '#ffffff', '#3a1c0c', '#ffe0a0', 1.2, .42, .2, True, 0, .2), g, keep=m); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 9; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (4.5, -9, 1.98); o.rotation_euler = (R(90), 0, 0)
    for at, e, col in (((-.5, -1., 1.), 5.5, '#ffd9a0'), ((.9, -.6, .3), 1.5, '#a9bce4')): l = bpy.data.lights.new('k', 'SUN'); l.energy, l.color, l.angle = e, lin(col), R(5); o = bpy.data.objects.new('k', l); s.collection.objects.link(o); o.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler()


def words(n):
    """A slab of words: smooth dark stone, letters standing off it with a ridge along every stroke."""
    w, h = TXT * 2, (LOW - UP) * 2; s = Slab(w, h, seed=120 + n, z=0.); head, *rest = CREDITS[n]; first = n == 0; rows = [(head, 96 if not first else 92)] + ([(rest[0], 330)] if first else [(t, 64) for t in rest]); gap = lambda t, z: z * (.55 if not t else 1.36 if z < 300 else 1.)
    face = s.rect(34, 34, w - 34, h - 34); lines = []; total = sum(gap(t, z) for t, z in rows) + (40 if not first else 0); y = (h - total) / 2 + rows[0][1] * .9; mask = np.zeros(s.A.shape, bool)
    for i, (t, z) in enumerate(rows):
        if t:
            lines.append(y); mask |= line(s, t, z, y)
        y += gap(t, z) + (40 if i == 0 and not first else 170 if first else 0)
        if i == 0 and not first:                    # a short line of leaves under the heading
            yy = y - 40 - z * .55; [leafy(s, w / 2 + e * 14, yy, 90 - e * 90, 92, 13, 6, 1) for e in (-1, 1)]; lotus(s, w / 2, yy, 13, 0, 8, 7)
    if first:                                       # a lotus above the name and one below, with leaves to both sides
        for yy, k in ((lines[0] - 215, 1.), (lines[1] + 190, .8)): lotus(s, w / 2, yy, 74 * k, 2, 16, 12); lotus(s, w / 2, yy, 34 * k, 10, 8, 8); [leafy(s, w / 2 + e * (92 + 78 * j) * k, yy + (14 + 7 * j) * k, 90 - e * (78 - 8 * j), (104 - 16 * j) * k, 30 * k, 11, 2, e * -10) for e in (-1, 1) for j in range(3)]
    dark = face & ~mask & (s.H < 1.5); e = np.minimum(np.minimum(s.x, w - s.x), np.minimum(s.y, h - s.y)); s.H = np.where(e < 30, 26 - 6 * np.abs(e - 15) / 15, s.H); s.H = np.where((e >= 30) & (e < 34), 12, s.H); C0 = s.C.copy(); dress(s, 4, face=dark, paint=.3, gild=1.5, amp=.4, deep=(-24., 34.))
    n1 = .5 + .5 * np.clip(s.noise(3, seed=9), -1, 1); low_ = s.y[mask] > lines[0] + 30; gold = np.where((low_ & (not first))[:, None], np.array(lin('#e9d3a8'))[None], np.array(lin('#ffc65c'))[None]) * (.72 + .4 * n1[mask])[:, None]; s.C[mask] = gold; s.C[dark] *= 1.25; return s


# ------------------------------------------------------------------ the wall
def pilaster():
    w, h = PIL * 2, (LOW - UP) * 2; s = Slab(w, h, seed=140, z=16.); u = np.abs(s.x - w / 2) / (w / 2); s.H += 26 * np.sqrt(np.clip(1 - (u * .96) ** 2, 0, 1)); m = 6; s.H = np.where((s.y > 180) & (s.y < h - 200), s.H - 5 * np.abs(np.sin(s.x / w * math.pi * 6)) ** .5 * -1 - 5, s.H)
    for y in (h * .5, 128, h - 150): s.H = np.where(np.abs(s.y - y) < 48, 34 + 9 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), s.H); lotus(s, w / 2, y, 42, 40, 12, 12); [s.lay(np.abs(s.y - y - e * 54) < 8, 10, 7, 36) for e in (-1, 1)]
    for i in range(5): leafy(s, i * w / 4, 10, -90, 62, 34, 14, 34 + i % 2 * 5); leafy(s, i * w / 4, h - 8, 90, 80, 36, 14, 32 + i % 2 * 5)
    chisel(s, .6); dress(s, 4, paint=.2, gild=0, amp=.7); return s


def cornice_():
    """Repeats every 480 screen pixels: petals, a rope of beads, a row of walking geese."""
    w, h = 960, UP * 2; s = Slab(w, h, w, 0, 150, 0.); y = s.y; s.H = np.where(y < 40, 60, s.H); s.lay((y > 6) & (y < 34), 14, 10, 56); s.H = np.where((y >= 40) & (y < 128), 24., s.H)
    for i in range(-1, 11):
        x, j = (i + .5) * 96, i % 10; stamp(s, x, 84, 78, lambda q, a, b: hall.swan(q, a, b + 34, .72, 24, (0, 3, 1, 5, 4, 2, 0, 5, 3, 4)[j], (1, 0, 2, 0, 1, 2, 0, 1, 1, 2)[j], False))
    s.lay((y > 128) & (y < 142), 12, 6, 34); drip(s, 144, 204, 40, 34); chisel(s, .5); H0 = s.H.copy(); dress(s, 4, paint=.25, gild=0, amp=.6); row = (y > 44) & (y < 126); k = (row * smoothstep(25.5, 28, H0))[..., None]; g = (row * smoothstep(27, 25, H0))[..., None]; s.C = s.C * (1 - .85 * k - .8 * g) + np.array(lin('#f2e2c4')) * .85 * k + np.array(lin('#4a1712')) * .8 * g; return s      # white geese on a red ground


def base_():
    """Below the panels: a ledge for the lamps, a round moulding, a row of rising petals, the foot."""
    w, h = 960, (HT - LOW) * 2; s = Slab(w, h, w, 0, 160, 0.); y = s.y; s.H = np.where(y < 40, 92., s.H); s.lay((y > 2) & (y < 38), 8, 10, 90); s.lay((y > 44) & (y < 84), 34, 20, 26)
    for i in range(-1, 21): leafy(s, i * 48 + 24, 190, 90, 98, 46, 20, 18); leafy(s, i * 48, 194, 90, 84, 48, 20, 24)
    s.H = np.where(y > 192, 58., s.H); s.lay((y > 194) & (y < 214), 10, 8, 56); s.H = np.where(y > 236, 70., s.H); chisel(s, .7); dress(s, 4, paint=.1, gild=0, amp=.8); return s


def length(): return sum({'t': TXT}.get(p[0] if p[1:].isdigit() else '', REL) + PIL for p in PLAN) + PIL


def wall_():
    m = weathered('near', '#ffffff', '#1c0c08', '#e0a57e', .9, .80, .35, True, 0, .28); pl = weathered('near_plain', '#8c4833', '#1f0e09', '#d89a74', .9, .82, .6, False, 0, .35, 0, .5); L = length(); U = 100.
    def on(s, x, y, step=2, flip=1):
        X, Y, Z = s.x[::step, ::step] / 2, s.y[::step, ::step] / 2, s.H[::step, ::step] / 2; return surface((x + X) / U, -Z / U * 1.15, (HT - y - Y) / U, m, PV.sand(s.C[::step, ::step] * 1.6, .16))
    def seen(a, b): return b > RANGE[0] - 60 and a < RANGE[1] + 60
    x = 0; ledge = []; pi, co, ba = kept('pilaster', pilaster), kept('cornice', cornice_), kept('base', base_)
    for p in PLAN + ['end']:
        if seen(x, x + PIL): on(pi, x, UP)
        ledge.append(x + PIL / 2); x += PIL
        if p == 'end': break
        t = p[1:].isdigit(); w = TXT if t else REL
        if seen(x, x + w): on(kept(p, (lambda: words(int(p[1:]))) if t else (lambda: scene_of(p))), x, UP); print(p, flush=True)
        x += w
    for i in range(int(L / 480) + 1):
        if seen(i * 480, i * 480 + 480): on(co, i * 480, 0); on(ba, i * 480, LOW)
    box(L / U + 6, 1, HT / U + 1, (L / U / 2, .95, HT / U / 2), pl); br = brass(); flame = simple('flame', '#ffb347'); n = Nodes(flame.node_tree); n.L.new(n.node('Emission', 0, None, Color=lin4('#ffb347'), Strength=30.), next(q for q in n.N if q.type == 'OUTPUT_MATERIAL').inputs[0])
    for i, x in enumerate(ledge):              # an oil lamp at the foot of every pilaster
        if not seen(x - 700, x + 700): continue
        at = (x / U, -.46, (HT - LOW) / U); loft([(0, .16, .16), (.05, .17, .17), (.07, .06, .06), (.20, .045, .045), (.23, .16, .16), (.31, .25, .25), (.32, .24, .24), (.27, .1, .1)], br, loc=at, seg=36, sub=3); wick((at[0], at[1] - .16, at[2] + .32), .30, flame)
        l = bpy.data.lights.new('l', 'POINT'); l.energy = 330 * (1, .8, 1.1, .9)[i % 4]; l.color = lin('#ffca94'); l.shadow_soft_size = .10; o = bpy.data.objects.new('l', l); o.location = (at[0], at[1] - 1.25, at[2] + 1.1); bpy.context.scene.collection.objects.link(o)
    return L


RANGE = [0, 1e9]


def wall_picture(a, b):
    w = int(os.environ.get('W', 1440)) / 1440; RANGE[:] = [a, b]; grand(int(round((b - a) * w)), int(round(HT * w)), int(os.environ.get('SAMPLES', 24))); s = bpy.context.scene; s.cycles.max_bounces = 3; wall_()
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(b - a, HT) / 100; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = ((a + b) / 200, -20, HT / 200); o.rotation_euler = (R(90), 0, 0)
    l = bpy.data.lights.new('row', 'AREA'); l.energy, l.color, l.shape, l.size, l.size_y = 34. * (b - a) / 100, lin('#ffd9ae'), 'RECTANGLE', (b - a) / 100 + 4, .3; o = bpy.data.objects.new('row', l); s.collection.objects.link(o); o.location = ((a + b) / 200, -2.4, HT / 100 + .2); o.rotation_euler = Vector((0, -2.4, .75)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False
    w_ = bpy.data.worlds.new('dark'); s.world = w_; w_.use_nodes = True; q = next(q for q in w_.node_tree.nodes if q.type == 'BACKGROUND'); q.inputs[0].default_value = lin4('#5a6c9c'); q.inputs[1].default_value = .22
    l = bpy.data.lights.new('moon', 'SUN'); l.energy, l.color, l.angle = 1.1, lin('#8fa8dc'), R(4); o = bpy.data.objects.new('moon', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.7, -.8, 1.)).to_track_quat('Z', 'Y').to_euler()


# ------------------------------------------------------------------ the river by night
def crag():
    """The bare rock below the fort, worked out finely: ledges, clefts and fallen blocks. Lies over the coarse land."""
    a, q = np.meshgrid(np.linspace(PV.ROCK - .42, PV.ROCK + .42, 520), np.linspace(.40, .93, 460)); x, y = CITY[0] + PV.CR * 1.12 * q * np.cos(a), CITY[1] + PV.CR * .95 * q * np.sin(a); z = PV.height(x, y, False); N = PV.noisy; sm = PV.sm; u = (a - PV.ROCK) * PV.CR * .7
    edge = sm(.42, .30, np.abs(a - PV.ROCK)) * sm(.40, .47, q) * sm(.93, .86, q); warp = 5 * N(u, z, 22, 71); bed = z + warp + .22 * u; step = 5.2; f = (bed / step) % 1; ledge = (sm(.0, .30, f) - f) * step * .75
    cleft = -5.5 * np.exp(-(N(u, z * .35, 17, 72, 3) / .07) ** 2); rough = 2.6 * (1 - np.abs(N(u, z, 9, 73, 5)) * 2) + .9 * N(u, z, 2.2, 74, 3); z2 = z + edge * (1.6 + ledge + cleft + rough) - 2.5 * (1 - edge); out = edge * (ledge * .5 + rough * .4); d = np.stack([np.cos(a), np.sin(a)], -1)
    t = np.clip(.5 + .5 * N(u, bed, 7, 75, 4), 0, 1)[..., None]; C = np.array(lin('#8a6b52')) * (1 - t) + np.array(lin('#b8997a')) * t; C = C * (1 - .55 * sm(-1., -4., cleft))[..., None]; g = (sm(.30, .55, N(x, y, 11, 76)) * sm(.35, .75, f))[..., None]; C = C * (1 - g) + np.array(lin('#4c5a30')) * g
    surface(x + d[..., 0] * out, y + d[..., 1] * out, z2, weathered('crag', '#ffffff', '#2c1f18', '#cbb091', 5., .95, .8, True, 0, .3), C)


def night():
    """The same river and city as on the start screen, seen from the water stairs: moon, stars, a thousand lamps and their light in the water."""
    grand(PV.W, PV.H, int(os.environ.get('SAMPLES', 24)), look='AgX - Medium High Contrast', exposure=1.0); s = bpy.context.scene; s.cycles.max_bounces = 3; s.cycles.sample_clamp_indirect = 8; tall = PV.H > PV.W; eye((-30, 262, -48), .80 if not tall else .36, .47 if not tall else .47, PV.W, PV.H); s.camera.rotation_euler = (R(90), 0, R(-26 if not tall else -31))
    sky(-60, 34, .95, '#9fb6e6', '#070d20', '#16264a', '#33405e', '#5a6f9c', .55, '#4a5f8c', '#0c1428', .55, .8, 7., 3.); land(); city(); crag()
    for m in bpy.data.materials:
        if m.name == 'city_lamps': next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[1].default_value = 16.
        if m.name == 'smoke': next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[0].default_value = lin4('#2a2f42')
    g = random.Random(4); f = simple('spark', '#ffb050'); n = Nodes(f.node_tree); n.L.new(n.node('Emission', 0, None, Color=lin4('#ffa038'), Strength=55.), next(q for q in n.N if q.type == 'OUTPUT_MATERIAL').inputs[0])
    S_ = COURSE[(COURSE[:, 1] > 330) & (COURSE[:, 1] < 560)]
    for i in range(0, len(S_) - 1, 2):                    # lamps along the water stairs, and small lights set afloat
        p, q = S_[i], S_[i + 1]; d = np.array(q[:2] - p[:2]); d /= np.hypot(*d); e = np.array((d[1], -d[0])); ball(.42, f, None, (*(p[:2] + e * 45), RIVER + 3.4), seg=6)
        if g.random() < .8: u = g.uniform(-30, 34); ball(.17, f, None, (*(p[:2] + e * u + d * g.uniform(-6, 6)), RIVER + .3), seg=6)
    for x, y in ((-52, 356), (-138, 456), (-232, 520), (-330, 640)): ball(.3, f, None, (x, y, RIVER + 2.2), seg=6)
    cx, cy = CITY; me = f
    for _ in range(420):                                  # lamps at doors and on roofs all over the hill
        a, q = g.uniform(3.3, 6.1), g.uniform(.42, .90) * PV.CR; x, y = cx + q * math.cos(a) * 1.12, cy + q * math.sin(a) * .95
        if math.cos(a - PV.ROCK) > .93 and q < .86 * PV.CR: continue
        ball(g.uniform(.16, .34), me, None, (x, y, float(PV.height(np.array([x]), np.array([y]))[0]) + g.uniform(3, 11)), seg=5)
    for k in range(26): a = k / 26 * 6.283; ball(.6, f, None, (cx + 47 * math.cos(a) * 1.05, cy - 40 + 3 * math.sin(a * 3), RIVER + 78 + 3 * math.sin(a)), seg=6)
    haze(1500., '#0f1a34', '#1c2a4a', 60., RIVER, 16., 1.2, .62)


if __name__ == '__main__':
    n, _, p = WHAT.partition(':')
    if n == 'night': night()
    elif n == 'name': name(PV.W)
    else: a, b = (float(q) for q in p.split('-')) if p else (0, length()); print('length', length()); wall_picture(a, b)
    snap(os.path.join(OUT, n + ('_' + p if p else '') + ('_tall' if n == 'night' and PV.TALL else '') + '.png'))
