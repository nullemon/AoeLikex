"""The play screen carved in stone: the lintel over the field, the terrace wall below it, and the great procession in that wall.

    python3 tools/blender/hall.py <outdir> <part>[:age],...       parts are at the end; age 1 buff sandstone, 2 red sandstone, 3 dark granite

The procession is modelled on the crowded marches of the gateway beams at Sanchi: riders on elephants, a chariot with a pair of horses, foot
soldiers with long shields, drummers, people with gifts under trees, a town gate. Every figure is carved on a block of its own (Slab), then
set into the wall behind or before its neighbours, with the ground dug away round it, as a mason undercuts a deep relief.
2 picture pixels per screen pixel.
"""
import ui_kit as UK
from ui_kit import *

# stone, its dirt, its rubbed edges, its specks, the smooth dark face that carries words
HALL = {1: ('#8a6a3e', '#1a1407', '#e0bd80', '#a08250', '#2a2212'), 2: ('#652a1c', '#130404', '#c07a58', '#8a6048', '#2a0f0a'), 3: ('#46494f', '#06080e', '#a9aaa8', '#74736e', '#141a20')}
GILD, RED, BLUE = 0, 1, 2
GOLD = {1: ('#4f2a12', '#a4683a'), 2: ('#6b4216', '#bd8a3c'), 3: ('#4d4a2c', '#b9ac6a')}          # copper leaf, old gold, pale gold gone green in the folds
PAINT = {1: ('#8e3a14', '#4a5230'), 2: ('#a3281a', '#2c4a63'), 3: ('#7a1f1c', '#1d5058')}      # red ochre and green earth; madder and indigo; lac and verdigris
GROUND = {1: '#7a4a24', 2: '#5a3a2c', 3: '#3c4650'}


HALL_LIGHT = {1: .7, 2: .76, 3: .85}


def smoothstep(a, b, v): return smooth((v - a) / (b - a))


class Fig(Slab):
    """A block for one figure. Unit coordinates: a to the right, b up, k picture pixels each, origin on the ground at (ox, oy)."""
    def __init__(s, w, h, ox, oy, k, flip=False, seed=1): Slab.__init__(s, w, h, seed=seed, z=-99); s.o = (ox, oy, k, -1 if flip else 1)
    def P(s, pts): ox, oy, k, f = s.o; return [(ox + f * a * k, oy - b * k) for a, b in pts]
    def part(s, pts, h, r, z, sub=5, tint=None): M = s.poly(s.P(pts), sub); s.lay(M, h, r * s.o[2], z); s.tint(M, tint); return M
    def limb(s, pts, w, h, z, taper=.35, sub=8, tint=None): M = s.line(s.P(pts), w * s.o[2], sub, taper); s.lay(M, h, w * s.o[2] * .5, z); s.tint(M, tint); return M
    def ball(s, a, b, r, h, z, ry=None, tint=None): x, y = s.P([(a, b)])[0]; M = s.disc(x, y, r * s.o[2], (ry or r) * s.o[2]); s.lay(M, h, r * s.o[2], z); s.tint(M, tint); return M
    def nick(s, pts, w, d, on=None, sub=5): M = s.line(s.P(pts), w * s.o[2], sub); s.cut(M if on is None else M & on, d, max(.7, w * s.o[2] * .5))
    def dot(s, a, b, r, d): x, y = s.P([(a, b)])[0]; s.cut(s.disc(x, y, r * s.o[2]), d, max(.8, r * s.o[2] * .7))
    def tint(s, M, t):
        if t is not None: s.C[M] = 0; s.C[M, t] = 1


def setin(d, f, x, y, z=0., dig=7., reach=5):
    """Set a carved block into the wall: its origin goes to x, y; the wall round it is dug away."""
    X, Y = int((x + d.m - f.o[0]) * K), int((y - f.o[1]) * K); a0, b0 = max(0, -X), max(0, -Y); a1, b1 = min(f.nx, d.nx - X), min(f.ny, d.ny - Y)
    if a1 <= a0 or b1 <= b0: return
    S = (slice(Y + b0, Y + b1), slice(X + a0, X + a1)); H = f.H[b0:b1, a0:a1]; M = H > -90; e = nd.distance_transform_edt(~M) / K
    if dig: d.H[S] = np.where(M, d.H[S], np.maximum(d.H[S] - dig * np.clip(1 - e / reach, 0, 1) ** .7, -39))
    d.H[S] = np.where(M, H + z, d.H[S]); d.C[S] = np.where(M[..., None], f.C[b0:b1, a0:a1], d.C[S])


# ------------------------------------------------------------------ people
def elbow(a, b, up, low, side):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), up + low - .1) or .1; m = (up * up - low * low + d * d) / (2 * d); q = math.sqrt(max(0, up * up - m * m)); ux, uy = dx / d, dy / d
    return (a[0] + ux * m - uy * q * side, a[1] + uy * m + ux * q * side)


def body(s, a=0., b=0., legs='walk', near=(22, 62), far=(24, 70), head='turban', z=0., cloth=RED, lean=0., look=0., seed=0):
    """A man 100 units tall, going right: chest towards us, head in profile, heavy cloth, big ear rings and the knotted turban of the reliefs."""
    g = random.Random(seed); T = lambda pts, l=1.: [(a + u + lean * (v - 50) / 50 * l, b + v) for u, v in pts]
    if legs in ('walk', 'step'):
        d = 1 if legs == 'walk' else -.55
        s.limb(T([(-3, 50), (-7 * d - 2, 29), (-15 * d - 1, 12), (-17 * d, 3)]), 12, 8, z - 5, .42); s.limb(T([(-19 * d, 2.4), (-8 * d + 2, 1.6)]), 5, 5, z - 5, .3)
        s.limb(T([(4, 50), (10 * d + 1, 30), (9 * d, 13), (9 * d, 3)]), 12.5, 9, z, .42); s.limb(T([(7 * d, 2.6), (19 * d if d > 0 else 2, 1.6)]), 5.4, 6, z, .3); s.nick(T([(9 * d - 4, 9), (9 * d + 4, 9)]), 1.6, 1.8)
        M = s.part(T([(-11, 54), (11, 54), (14 + 4 * d, 34), (10 + 3 * d, 25), (2, 29), (-9 * d, 23), (-13 - 2 * d, 33)]), 9, 9, z + 2.4, tint=cloth)
        for i in range(5): u = -8 + i * 4.4; s.nick(T([(u, 51), (u * 1.25 + 1, 40), (u * 1.4 + 2 * d, 27)]), 1.1, 2.4, M)
        q = s.part(T([(-2, 53), (4, 53), (7, 34), (5, 15), (0, 13), (1, 32)]), 4, 3, z + 8); [s.nick(T([(u, 50), (u + 2.6, 30), (u + 2, 15)]), .9, 2, q) for u in (0, 2.4)]
    elif legs == 'sit':
        s.limb(T([(-2, 50), (14, 47), (19, 41)]), 14, 9, z + 3, .1, tint=cloth); s.limb(T([(19, 43), (15, 28), (17, 18)]), 9, 7, z + 2.4, .35); s.limb(T([(15, 17), (25, 15)]), 5, 5, z + 2.4, .3)
        for u in (4, 9, 14): s.nick(T([(u, 53), (u + 1.6, 42)]), 1.1, 2)
        s.part(T([(-11, 54), (9, 54), (8, 42), (-12, 42)]), 7, 7, z + 1.4, tint=cloth)
    sh_f, sh_n = T([(12, 77)])[0], T([(-13, 77)])[0]; hf, hn = T([far])[0], T([near])[0]
    e = elbow(sh_f, hf, 19, 19, -1); s.limb([sh_f, e], 8.4, 7, z - 3, .15, 0); s.limb([e, hf], 6.8, 6, z - 2.6, .3, 0); s.ball(*hf, 3.7, 6, z - 1.6)
    s.part(T([(-10, 51), (-10.5, 62), (-15, 74), (-13, 81), (-5, 84), (6, 84), (14, 81), (15, 74), (9.5, 62), (10, 51)]), 12, 11, z + .6)                    # chest
    s.nick(T([(-1, 80), (0, 66), (0, 58)]), 1.2, 1.5); s.nick(T([(-11, 70), (-5, 67.5), (0, 69.5), (6, 67.5), (11, 70)]), 1.1, 1.3); s.dot(*T([(0, 58.5)])[0], 1.1, 2)
    s.limb(T([(-10.5, 53), (0, 50.6), (10.5, 53)]), 4.6, 4, z + 8.4, 0, tint=GILD); s.limb(T([(-3, 51), (-8, 42), (-6, 33)]), 3.4, 3, z + 9, .3)
    for i in range(7): t = (i - 3) / 3; s.ball(*T([(8.4 * t, 76.5 + 5.5 * abs(t) ** 1.6)])[0], 1.75, 3, z + 10.4, tint=GILD)                                 # necklace
    e = elbow(sh_n, hn, 19, 19, -1 if near[0] > -13 else 1); s.limb([sh_n, e], 9, 8, z + 7, .12, 0); s.limb([e, hn], 7.2, 7, z + 8.6, .3, 0); s.ball(*hn, 4, 7, z + 9.6)
    for c, d_, t in ((e, hn, .72), (e, hn, .84), (sh_n, e, .45)):
        x, y = c[0] + (d_[0] - c[0]) * t, c[1] + (d_[1] - c[1]) * t; L = math.hypot(d_[0] - c[0], d_[1] - c[1]) or 1; ux, uy = (d_[1] - c[1]) / L * 4, -(d_[0] - c[0]) / L * 4; s.limb([(x - ux, y - uy), (x + ux, y + uy)], 2.3, 3, z + 13.5, 0, 0, tint=GILD)
    q = lambda pts: T([(u + 1 + look, v) for u, v in pts], 1.1)
    s.limb(T([(0, 82), (1 + look, 90)]), 9, 8, z + 1.6, 0); s.part(q([(-7, 89), (-8, 97), (-5, 105), (4, 106), (8.6, 101), (8.8, 97.6), (11.6, 94.4), (9, 93), (9.6, 91), (8.4, 90), (8, 86.6), (3, 84.6), (-3, 86)]), 11, 8, z + 3, 4)
    s.nick(q([(4, 98.2), (8, 98.4)]), 1.2, 2); s.nick(q([(3.6, 100.6), (8.6, 100.8)]), 1, 1.4); s.nick(q([(6, 90.4), (9.4, 90.6)]), 1, 1.8); s.ball(*q([(-3.2, 95.4)])[0], 2.7, 3, z + 11, 3.8); s.ball(*q([(-3.4, 89.6)])[0], 3.1, 4, z + 11, tint=GILD); s.dot(*q([(-3.4, 89.6)])[0], 1, 2)
    if head == 'turban':
        M = s.part(q([(-9.6, 100), (-11, 107), (-6, 114), (3, 115), (9, 110), (9.6, 103), (3, 102)]), 12, 9, z + 5, tint=cloth); [s.nick(q([(-10 + i, 102 + i * 2.7), (-1, 105.4 + i * 2.6), (9 - i * .4, 103 + i * 2.6)]), 1.1, 2.2, M) for i in range(4)]
        M = s.ball(*q([(5.6, 113.5)])[0], 6.4, 11, z + 9); s.tint(M, cloth); s.nick(q([(1.6, 111), (6, 108.8), (10, 112.4), (7.6, 117), (3.6, 115.6), (5, 112.6), (7, 113.4)]), 1.1, 2.2, M)
    elif head == 'crown':
        M = s.part(q([(-9, 101), (-10, 108), (-6, 114), (0, 124), (6, 114), (9.6, 109), (9.4, 102)]), 12, 8, z + 5, tint=GILD); [s.nick(q([(-9, 103 + i * 5), (0, 105 + i * 5), (9, 104 + i * 5)]), 1.2, 2.4, M) for i in range(3)]; [s.ball(*q([(-6 + 4 * i, 104)])[0], 1.5, 3, z + 15) for i in range(4)]
    elif head == 'hair':                                                                                                                                      # a woman's plaits and flowers
        M = s.part(q([(-9, 99), (-13, 92), (-15, 100), (-12, 109), (-4, 112), (5, 110), (9, 104), (2, 103)]), 11, 8, z + 4.4); [s.nick(q([(-12 + i * 3, 95 + i * 3), (-6 + i * 3, 109 - i)]), 1, 1.8, M) for i in range(4)]; [s.ball(*q([(-10 + 4.4 * i, 107 + 3 * math.sin(i * .8))])[0], 2.2, 3, z + 13, tint=RED) for i in range(5)]
    return hn, hf


def spear(s, x, z, lo=-4, hi=138, t=0.): s.limb([(x - t, lo), (x + t, hi)], 2.4, 4, z, 0, 0); s.part([(x + t, hi + 13), (x + t + 4, hi + 4), (x + t, hi - 3), (x + t - 4, hi + 4)], 5, 3, z, 0, GILD)
def parasol(s, x, z, top, r=26):
    s.limb([(x, top - 40), (x, top + 2)], 2.4, 4, z - 3, 0, 0); M = s.part([(x - r, top - 6), (x - r * .8, top + 5), (x - r * .36, top + 12), (x + r * .36, top + 12), (x + r * .8, top + 5), (x + r, top - 6), (x, top - 3)], 12, 12, z, tint=RED)
    for i in range(7): t = (i - 3) / 3; s.nick([(x + t * 5, top + 11), (x + t * r * .7, top + 4), (x + t * r * .92, top - 5)], 1.1, 2.4, M)
    for i in range(11): t = (i - 5) / 5; s.ball(x + t * r, top - 6.5 + 2.6 * (1 - t * t), 2, 4, z + 5, tint=GILD)
    s.ball(x, top + 14, 3, 6, z + 5, tint=GILD)


def soldier(k, seed=0, kind='shield', flip=False):
    s = Fig(int(100 * k), int(160 * k), 48 * k, 156 * k, k, flip, seed)
    if kind == 'shield':
        spear(s, 27, -9, 0, 128, -2); body(s, legs='walk' if seed % 2 else 'step', far=(26, 78), near=(10, 60), seed=seed, cloth=(RED, BLUE)[seed % 2])
        M = s.part([(-15, 26), (-16, 60), (-10, 71), (1, 74), (12, 71), (18, 60), (17, 26), (1, 20)], 7, 5, 13); s.nick([(-12, 29), (-13, 59), (-8, 67), (1, 70), (10, 67), (15, 59), (14, 29), (1, 24), (-12, 29)], 1.4, 2.2, M)      # tall shield with a lotus
        X, Y = s.P([(1, 47)])[0]; s.lay(s.disc(X, Y, 13.5 * k), 3, 2.4, 17); s.petals(X, Y, 2 * k, 13 * k, 10, 4, 18, 0, .95); s.lay(s.disc(X, Y, 4 * k), 5, 3, 20); s.tint(s.disc(X, Y, 4 * k), GILD)
        for i in range(8): a = i * math.pi / 4 + .4; s.ball(1 + 14.5 * math.cos(a) * .95, 47 + 21 * math.sin(a), 1.7, 3, 17, tint=GILD)
    elif kind == 'archer':
        body(s, legs='step' if seed % 2 else 'walk', far=(27, 80), near=(8, 76), seed=seed, cloth=BLUE); s.limb([(24, 122), (36, 104), (31, 82), (36, 58), (22, 40)], 3.4, 5, 5, 0, 8, GILD); s.limb([(24, 122), (22, 40)], 1, 2, 3, 0, 0); s.limb([(-26, 64), (-12, 96)], 8, 8, -4, 0, 0); [s.limb([(-14 + i * 3, 92), (-11 + i * 3, 103)], 2, 4, -3, 0, 0) for i in range(3)]
    elif kind == 'drum':
        body(s, legs='walk', far=(22, 66), near=(-2, 70), seed=seed); M = s.part([(-16, 44), (-18, 53), (-15, 62), (4, 66), (24, 62), (27, 53), (24, 44), (4, 40)], 16, 11, 7, tint=RED); [s.nick([(-13 + i * 7, 63), (-9 + i * 7, 43)], 1, 2.2, M) for i in range(6)]; [s.nick([(-9 + i * 7, 63), (-13 + i * 7, 43)], 1, 2.2, M) for i in range(6)]
        s.ball(25, 53, 4.4, 5, 15, 9.5); s.limb([(-12, 80), (4, 70), (20, 62)], 3, 4, 13, 0); s.ball(0, 69, 4.2, 7, 21)
    elif kind == 'horn':
        body(s, legs='step', far=(17, 90), near=(14, 84), seed=seed, cloth=BLUE); s.limb([(11, 91), (24, 95), (36, 104), (40, 118)], 8, 8, 8, -.9, 8, GILD); s.ball(41, 120, 7, 7, 9, 4)
    elif kind == 'gift':
        body(s, legs='step' if seed % 2 else 'walk', far=(18, 112), near=(-20, 112), head='hair', seed=seed); M = s.part([(-24, 122), (-19, 113), (15, 113), (21, 122)], 9, 6, 12); [s.nick([(-21 + i * 6, 121), (-18 + i * 5.4, 114)], 1, 2, M) for i in range(8)]
        for i in range(9): s.ball(-19 + i * 4.6, 125 + 4 * math.sin(math.pi * (i + .5) / 9), 4, 7, 12, tint=(GILD, RED)[i % 2])
    elif kind == 'banner':
        s.limb([(22, 8), (24, 146)], 2.6, 5, -3, 0, 0); body(s, legs='walk', far=(23, 84), near=(22, 62), seed=seed); M = s.part([(24, 146), (6, 143), (-14, 147), (-32, 141), (-24, 134), (-34, 127), (-12, 131), (6, 127), (24, 130)], 6, 4, 0, 4, RED); [s.nick([(16 - i * 11, 145), (12 - i * 11, 137), (16 - i * 11, 130)], 1.2, 2.4, M) for i in range(4)]
    return s


# ------------------------------------------------------------------ beasts
def tusker(k, seed=0, riders='king', trunk='down', flip=False):
    """War elephant with bell rope, fringed cloth and riders. k: picture pixels per hundredth of its length."""
    s = Fig(int(130 * k), int(172 * k), 58 * k, 168 * k, k, flip, seed); A = lambda pts: [(u - 50, v) for u, v in pts]
    for p_ in ([(24, 36), (37, 36), (36, 18), (38, 1), (26, 1), (26, 17)], [(60, 36), (72, 36), (73, 17), (77, 1), (64, 1), (61, 18)]): s.part(A(p_), 12, 5, -10)
    s.part(A([(9, 44), (11, 60), (22, 71), (38, 73), (56, 71), (69, 71), (76, 58), (73, 38), (58, 29), (40, 27), (21, 30)]), 24, 22, -5)
    for p_ in ([(12, 48), (28, 50), (31, 32), (26, 17), (28, 1), (13, 1), (13, 16), (10, 32)], [(53, 43), (71, 45), (70, 24), (70, 1), (56, 1), (56, 20)]):
        M = s.part(A(p_), 15, 8, 5); x0 = p_[4][0]; [s.ball(*A([(p_[5][0] + 2.4 + i * 3.6, 3)])[0], 1.9, 4, 16, 2.4) for i in range(4)]; [s.nick(A([(p_[5][0], 9 + i * 7), (p_[5][0] + 7, 7.6 + i * 7), (x0, 9 + i * 7)]), .8, 1.4, M) for i in range(3)]
    s.limb(A([(11, 58), (6, 48), (5, 34), (8, 22)]), 3, 4, 3, .2); s.ball(*A([(8.4, 20)])[0], 2.4, 4, 4, 4)
    q = {'down': [(88, 57), (97, 45), (98, 29), (94, 14), (97, 5), (104, 6)], 'up': [(88, 57), (100, 50), (109, 57), (111, 72), (106, 84), (98, 88)], 'curl': [(88, 57), (98, 44), (98, 26), (91, 13), (82, 14), (82, 22)]}[trunk]
    s.limb(A(q), 13, 14, 6, .62); T_ = spline(q, 8)
    for i in range(3, len(T_) - 3, 2):
        u, v = T_[i]; du, dv = T_[i + 1][0] - T_[i - 1][0], T_[i + 1][1] - T_[i - 1][1]; L = math.hypot(du, dv); w = 5.4 * (1 - .6 * i / len(T_)); s.nick(A([(u - dv / L * w, v + du / L * w), (u + dv / L * w, v - du / L * w)]), .9, 1.8, None, 0)
    s.part(A([(65, 62), (69, 77), (79, 84), (89, 78), (95, 65), (93, 51), (85, 44), (74, 46)]), 20, 14, 6); s.limb(A([(89, 50), (97, 44), (106, 47)]), 4.6, 6, 14, .55, tint=GILD)
    M = s.part(A([(61, 72), (71, 78), (78, 70), (77, 55), (74, 40), (68, 38), (62, 46), (57, 58)]), 8, 6, 21); s.cut(s.poly(s.P(A([(64, 69), (71, 73), (74, 65), (73, 54), (71, 44), (66, 52)])), 5), 3, 4 * k); [s.nick(A([(66, 66 - i * 5), (72, 64 - i * 6)]), .7, 1.4, M) for i in range(4)]
    s.nick(A([(83, 65), (86, 66.4), (89, 64.6)]), 1.2, 3); s.dot(*A([(86, 64.6)])[0], 1.2, 2.4); s.nick(A([(83, 69), (87, 69.6)]), .8, 1.4)
    s.limb(A([(75, 82), (83, 78), (92, 72)]), 3.4, 4, 24, 0, tint=GILD); [s.ball(*A([(77 + i * 4.6, 80.4 - i * 2.4)])[0], 2.1, 4, 26, tint=GILD) for i in range(4)]; s.ball(*A([(88, 71)])[0], 3.4, 4, 25, tint=RED)
    C = s.part(A([(27, 72), (40, 75), (55, 73), (57, 55), (56, 39), (42, 36), (26, 39), (26, 56)]), 5, 4, 17.4, tint=RED); s.nick(A([(28, 43), (42, 40), (55, 43)]), 1.2, 2.6, C); s.nick(A([(28, 48), (42, 45), (56, 48)]), 1.2, 2.6, C)      # the cloth
    for i in range(4):
        for j in range(3): s.ball(*A([(31 + i * 7 + (j % 2) * 2, 52 + j * 6.4)])[0], 1.7, 3, 21.4, tint=GILD)
    for i in range(9): u = 27.4 + i * 3.6; s.limb(A([(u, 39 - 2.6 * math.sin(math.pi * i / 8)), (u, 33 - 2.6 * math.sin(math.pi * i / 8))]), 2.2, 4, 18, -.3, 0, GILD)
    s.limb(A([(24, 66), (18, 58), (12, 57)]), 2, 3, 20, 0); s.limb(A([(56, 47), (66, 43), (75, 47)]), 2.4, 4, 21, 0); [s.ball(*A([(58 + i * 4, 44.6 - 1.6 * math.sin(math.pi * i / 4))])[0], 2.3, 4, 23, 3, GILD) for i in range(5)]
    f = .46       # riders: the size of men beside the beast
    def rider(x, y, kind):
        r = Fig(int(110 * k * f), int(190 * k * f), 50 * k * f, 150 * k * f, k * f, flip, seed)
        if kind == 'mahout': body(r, legs='sit', near=(26, 72), far=(28, 66), seed=1); r.limb([(18, 70), (38, 90)], 3, 5, 20, 0, 0, GILD); r.limb([(38, 90), (44, 86), (42, 80)], 3, 5, 20, .4, tint=GILD)
        if kind == 'king': body(r, legs='sit', near=(20, 84), far=(26, 60), head='crown', seed=2, cloth=GILD); r.ball(21, 90, 5, 6, 20, tint=RED)
        if kind == 'man': body(r, legs='sit', near=(4, 100), far=(24, 70), seed=3, cloth=BLUE); r.limb([(4, 100), (-10, 128), (-20, 134)], 6, 6, 12, -.6)
        if kind == 'guard': r.limb([(24, 30), (32, 150)], 2.8, 5, 4, 0, 0); body(r, legs='sit', near=(26, 72), far=(30, 90), seed=4); r.part([(24, 162), (36, 158), (34, 146), (28, 146)], 6, 3, 5, 0, GILD)
        n = Fig(s.w, s.h, *s.o[:2], k, flip); setin(n, r, *s.P([(x - 50, y)])[0], 0, 0); M = n.H > -90; H = n.H + 16; s.H = np.where(M, H, s.H); s.C = np.where(M[..., None], n.C, s.C)
    if riders == 'king':
        back = Fig(s.w, s.h, *s.o[:2], k, flip); parasol(back, -19, 0, 141, 21); back.limb([(-19, 74), (-19, 141)], 2, 4, 2, 0, 0); M = (back.H > -90); s.H = np.where(M & (s.H < 10), back.H, s.H); s.C = np.where((M & (s.H == back.H))[..., None], back.C, s.C)
        rider(30, 48, 'man'); rider(45, 51, 'king'); rider(64, 54, 'mahout')
    elif riders == 'war': rider(33, 49, 'guard'); rider(48, 51, 'guard'); rider(65, 54, 'mahout')
    elif riders == 'one': rider(64, 54, 'mahout')
    return s


def horseman(k, seed=0, rider='lance', flip=False, near=True):
    s = Fig(int(150 * k), int(170 * k), 64 * k, 164 * k, k, flip, seed); A = lambda pts: [(u - 50, v) for u, v in pts]
    s.limb(A([(28, 46), (35, 28), (27, 14), (25, 2)]), 9.5, 9, -7, .42); s.limb(A([(66, 48), (75, 31), (71, 16), (73, 2)]), 9.5, 9, -7, .42)
    s.part(A([(14, 44), (13, 58), (25, 68), (44, 62), (60, 65), (73, 62), (75, 46), (62, 36), (42, 35), (25, 36)]), 20, 16, -2); s.limb(A([(22, 50), (15, 30), (7, 18), (11, 3)]), 12, 11, 5, .55); s.limb(A([(66, 49), (86, 47), (86, 28)]), 11, 11, 5, .5)
    for u, v in ((25, 2), (73, 2), (11, 3), (86, 27)): s.ball(*A([(u + 1.6, v)])[0], 3.6, 5, 6 if u in (11, 86) else -5, 3)
    s.part(A([(59, 60), (71, 88), (81, 97), (91, 86), (85, 70), (76, 46)]), 16, 11, 4); s.part(A([(77, 92), (83, 101), (91, 93), (102, 77), (98, 69), (88, 74), (79, 82)]), 15, 8, 7); s.limb(A([(82, 97), (84, 108)]), 4.6, 6, 10, .5)
    s.nick(A([(86, 89), (89, 89.6)]), 1.6, 3); s.dot(*A([(99, 75)])[0], 1.1, 2); s.nick(A([(95, 71.6), (100, 73)]), .8, 1.6)
    for i in range(9): u, v = 80 - i * 2.6, 98 - i * 4.4; s.limb(A([(u, v), (u - 5, v - 1), (u - 9, v - 7), (u - 8, v - 11)]), 4.6, 5, 15, .5)
    s.limb(A([(83, 99), (81, 112), (86, 120)]), 5, 6, 12, .3, tint=RED)
    for i in range(4): s.limb(A([(16, 62 - i * 2), (4 - i * 2.4, 60 - i * 3), (-3 + i * 2, 40 - i * 2), (2 + i * 2, 24)]), 5, 5, 2 + i, .5)
    for q in ([(101, 74), (87, 78), (82, 92)], [(97, 82), (90, 72)], [(90, 76), (74, 74), (60, 72)]): s.limb(A(q), 1.8, 3, 21, 0, tint=GILD)
    s.limb(A([(66, 40), (73, 50), (76, 60)]), 2.6, 3, 17, 0, tint=GILD); [s.ball(*A([(66 + i * 2.6, 40 + i * 5)])[0], 1.9, 3, 19, tint=GILD) for i in range(5)]
    C = s.part(A([(33, 64), (45, 66), (58, 64), (58, 42), (45, 38), (32, 42)]), 4, 3, 15.4, tint=(RED, BLUE)[seed % 2]); s.nick(A([(33, 46), (45, 42), (57, 46)]), 1.1, 2, C); [s.limb(A([(33.5 + i * 3.4, 42), (33.5 + i * 3.4, 37)]), 1.8, 3, 16, -.3, 0, GILD) for i in range(8)]
    if rider:
        f = .72; r = Fig(int(120 * k * f), int(190 * k * f), 56 * k * f, 150 * k * f, k * f, flip, seed)
        if rider == 'lance': r.limb([(-30, 60), (54, 116)], 3, 5, 3, 0, 0); r.part([(50, 118), (66, 125), (57, 110)], 5, 3, 3, 0, GILD); body(r, legs='sit', near=(14, 88), far=(26, 70), seed=seed, cloth=(BLUE, RED)[seed % 2], lean=2)
        elif rider == 'banner': r.limb([(26, 44), (30, 160)], 3, 5, 3, 0, 0); M = r.part([(30, 160), (12, 156), (-8, 160), (-30, 152), (-22, 146), (-30, 138), (-8, 143), (12, 138), (29, 142)], 6, 4, 2, 4, RED); body(r, legs='sit', near=(26, 76), far=(28, 92), seed=seed)
        n = Fig(s.w, s.h, *s.o[:2], k, flip); setin(n, r, *s.P([(-6, 26)])[0], 0, 0); M = n.H > -90; H = n.H + 13; s.H = np.where(M, H, s.H); s.C = np.where(M[..., None], n.C, s.C)
    return s


def chariot(k, flip=False):
    """Two-wheeled car, king's archer and driver; its pair of horses goes in separately."""
    s = Fig(int(150 * k), int(190 * k), 66 * k, 184 * k, k, flip, 7); f = .8
    back = Fig(s.w, s.h, *s.o[:2], k, flip); parasol(back, -14, 2, 156, 24)
    M = back.H > -90; s.H = np.where(M, back.H - 12, s.H); s.C = np.where(M[..., None], back.C, s.C)
    for x, y, kw, extra in ((8, 28, dict(near=(36, 66), far=(38, 58), seed=5, cloth=BLUE), None), (-22, 30, dict(near=(16, 92), far=(26, 84), head='crown', seed=6, cloth=GILD), 'bow')):
        r = Fig(int(110 * k * f), int(140 * k * f), 50 * k * f, 134 * k * f, k * f, flip); body(r, legs='walk', **kw)
        if extra: r.limb([(24, 126), (37, 106), (32, 84), (37, 62), (22, 44)], 3.4, 5, 5, 0, 8, GILD); r.limb([(24, 126), (22, 44)], 1, 2, 3, 0, 0)
        n = Fig(s.w, s.h, *s.o[:2], k, flip); setin(n, r, *s.P([(x, y)])[0], 0, 0); M = n.H > -90; s.H = np.where(M, n.H - 4, s.H); s.C = np.where(M[..., None], n.C, s.C)
    M = s.part([(-44, 32), (-44, 62), (-36, 70), (-22, 66), (4, 66), (24, 72), (30, 60), (28, 32)], 9, 6, 9, 3); s.nick([(-41, 60), (-34, 65), (4, 61), (24, 67)], 1.4, 2.4, M); s.nick([(-41, 38), (27, 38)], 1.4, 2.4, M, 0)
    for i in range(6): x, y = s.P([(-34 + i * 11, 50)])[0]; s.lotus(x, y, 5 * k, 16, 8, 5) if i % 2 == 0 else s.lay(s.poly(s.P([(-34 + i * 11 - 4, 50), (-34 + i * 11, 59), (-34 + i * 11 + 4, 50), (-34 + i * 11, 41)])), 5, 3 * k, 16)
    s.limb([(26, 40), (52, 44), (80, 58)], 5, 7, 6, .3); cx, cy = s.P([(-8, 30)])[0]; r = 31 * k
    hole = s.disc(cx, cy, r) ; s.lay(hole & ~s.disc(cx, cy, r * .82), 10, 5, 17); s.cut(s.disc(cx, cy, r * .93) & ~s.disc(cx, cy, r * .88), 2.4, 1.2)
    for i in range(16): a = i * math.pi / 8 + .1; s.limb([(-8 + 5 * math.cos(a), 30 + 5 * math.sin(a)), (-8 + 26 * math.cos(a), 30 + 26 * math.sin(a))], 2.8, 6, 17, 0, 0)
    s.lotus(cx, cy, 9 * k, 22, 10, 6); s.tint(s.disc(cx, cy, 5 * k), GILD)
    return s


def tree(k, kind=0, seed=0):
    """Tree with a leaning trunk and a full head of leaves, each one cut."""
    s = Fig(int(130 * k), int(170 * k), 65 * k, 166 * k, k, False, seed); g = random.Random(seed); s.limb([(0, 0), (3, 30), (-2, 60), (2, 95)], 11, 12, -6, .3)
    for q in ([(-1, 58), (-16, 82), (-28, 100)], [(0, 66), (16, 88), (30, 102)]): s.limb(q, 6, 7, -6, .3)
    for i in range(5): s.nick([(-3 + i * 1.6, 4 + i * 6), (0 + i * 1.2, 40 + i * 5)], .9, 1.6)
    s.part([(-50, 104), (-44, 128), (-24, 146), (2, 153), (28, 145), (48, 126), (50, 104), (30, 88), (-28, 88)], 9, 14, -17)
    spots = sorted([(g.gauss(0, 27), 116 + g.gauss(0, 17)) for _ in range(44)], key=lambda q: -abs(q[0]) - abs(q[1] - 112))
    for n, (u, v) in enumerate(spots):
        x, y = s.P([(max(-48, min(48, u)), max(88, min(148, v)))])[0]; z = -10 + 16 * n / 44
        for i in range(7): a = i * 360 / 7 + n * 23; s.leafy(x, y, a, (13 if kind else 11) * k, (4.4 if kind else 6.6) * k, 5, z, 1.2)
        s.lay(s.disc(x, y, 3 * k), 6, 3 * k, z + 1); s.tint(s.disc(x, y, 3 * k), GILD if n % 3 == 0 else RED if n % 3 == 1 else None)
    return s


def towngate(k):
    """A town: battlements, a barrel roof with its horseshoe gable, a balcony with people looking out."""
    s = Fig(int(150 * k), int(170 * k), 75 * k, 168 * k, k)
    M = s.part([(-70, 0), (-70, 84), (66, 84), (66, 0)], 10, 4, -14, 0)
    for j in range(11):
        y = j * 7.6; s.nick([(-70, y), (66, y)], 1, 2.2, M, 0); [s.nick([(-70 + i * 13 + (j % 2) * 6.5, y), (-70 + i * 13 + (j % 2) * 6.5, y + 7.6)], .9, 2, M, 0) for i in range(12)]
    for i in range(9): x = -64 + i * 15.6; s.part([(x - 6, 82), (x - 6, 91), (x - 2.4, 91), (x - 2.4, 97), (x + 2.4, 97), (x + 2.4, 91), (x + 6, 91), (x + 6, 82)], 7, 2.4, -8, 0)
    s.part([(-26, 0), (-26, 100), (26, 100), (26, 0)], 14, 5, -8, 0); door = s.poly(s.P([(-14, 0), (-14, 44), (-9, 56), (0, 62), (9, 56), (14, 44), (14, 0)]), 0); s.flat(door, -24)
    s.limb([(-16, 0), (-16, 45), (-10, 59), (0, 66), (10, 59), (16, 45), (16, 0)], 4, 6, 4, 0, 5)
    s.part([(-32, 70), (32, 70), (32, 76), (-32, 76)], 10, 3, 4, 0); 
    R_ = s.part([(-36, 104), (-32, 122), (-18, 134), (0, 144), (18, 134), (32, 122), (36, 104), (24, 100), (-24, 100)], 16, 12, 2, 5); [s.nick([(-34 + i * 8.5, 102), (-26 + i * 6.5, 122 + 8 * math.sin(i / 8 * math.pi)), (-12 + i * 3, 138)], 1, 2.2, R_) for i in range(9)]
    s.limb([(-15, 103), (-16, 114), (-9, 125), (0, 133), (9, 125), (16, 114), (15, 103)], 4.6, 7, 16, 0, 6, GILD); s.flat(s.poly(s.P([(-11, 104), (-12, 114), (-6, 121), (0, 126), (6, 121), (12, 114), (11, 104)]), 5), 2); s.ball(0, 146, 3.6, 7, 12, 5, GILD)
    for x, h_ in ((-7, 'hair'), (6, 'turban')):
        r = Fig(int(90 * k * .34), int(130 * k * .34), 45 * k * .34, 126 * k * .34, k * .34); body(r, legs='', near=(16, 88), far=(20, 60), head=h_); n = Fig(s.w, s.h, *s.o[:2], k); setin(n, r, *s.P([(x, 60)])[0], 0, 0); M = n.H > -90; s.H = np.where(M & (s.y < s.P([(0, 76)])[0][1]), n.H + 4, s.H)
    return s


# ------------------------------------------------------------------ the finish
def dress(s, age, face=None, paint=.55, gild=.8, expo=None, amp=None, deep=(-6., 26.)):
    """Weather the carving, colour the stone, leave paint in the folds and gold on the ornaments; face: smooth dark parts that carry words."""
    c, d, l, sp, dark = HALL[age]; mark = s.C.copy(); far = np.clip((deep[0] - s.H) / deep[1], 0, 1)
    f = np.zeros(s.A.shape, bool) if face is None else face; H0 = s.H.copy(); s.rough(amp or .3, .8); s.H = np.where(f, nd.gaussian_filter(H0, .8) + .08 * s.noise(3, seed=40), s.H)
    s.grade(c, d, l, .17, .78, .5, sp); s.C *= (1 + .16 * s.noise(70, 50, seed=41) + .06 * s.noise(18, 5, seed=42))[..., None]
    n = .6 * s.noise(9, seed=43) + .6 * s.noise(2.6, seed=44); hollow = smooth(-(s.H - nd.gaussian_filter(s.H, 3 * K)) / 3)
    for ch, col, amt in ((RED, PAINT[age][0], paint), (BLUE, PAINT[age][1], paint)):
        w = (mark[..., ch] * np.clip(amt * (.55 + .7 * hollow) + .22 * n, 0, .85))[..., None]; s.C = s.C * (1 - w) + np.array(lin(col)) * w
    w = (mark[..., GILD] * smooth((gild - .42 + .5 * n) * 1.5))[..., None]; rub = smooth((s.H - nd.gaussian_filter(s.H, 2.5 * K) - .2) / 2.2)[..., None]; s.C = s.C * (1 - w * .85) + (np.array(lin(GOLD[age][0])) * (1 - rub) + np.array(lin(GOLD[age][1])) * rub) * w * .85
    sun = (.42 * smooth((s.H - nd.gaussian_filter(s.H, 5 * K) - 1.2) / 3.4))[..., None]; s.C = s.C * (1 - sun) + np.maximum(s.C, np.array(lin(l))) * sun      # edges the sun has bleached
    s.C *= (1 - .82 * smooth(far))[..., None]
    if f.any(): s.C = np.where(f[..., None], np.array(lin(dark)) * (1 + .10 * s.noise(30, 9, seed=45) + .05 * s.noise(2, seed=46))[..., None], s.C)
    s.C = np.clip(s.C, 0, 1); s.expo = expo or HALL_LIGHT[age]


def procession(age=2, cutout=None):
    """The march across the terrace wall, 1100 x 160 screen px, nothing in it twice. The right end is what narrow screens show."""
    W, H = 2200, 332; x0, x1 = cutout or (0, W); s = Slab(x1 - x0, H, seed=50, z=-30); g = random.Random(4); G = 303
    def put(f, x, y, z=0., dig=8.):
        if -400 < x - x0 < x1 - x0 + 400: setin(s, f(), x - x0, y, z, dig)
    # far row: trees, banners and spears of those behind
    for x, k, q in ((2168, 1.75, 0), (1880, 1.6, 1), (1530, 1.7, 0), (1180, 1.65, 1), (905, 1.9, 0), (560, 1.6, 1), (300, 1.65, 0)): put(lambda: tree(k, q, int(x)), x, G - 18, -16, 5)
    for i, x in enumerate((1995, 1835, 1655, 1585, 1440, 1370, 1290, 1110, 1040, 800, 745, 680, 480, 420)): put(lambda: soldier(1.32, i, ('archer', 'banner', 'shield', 'horn')[i % 4]), x, G - 46 - (i % 3) * 5, -17, 6)
    # near row
    put(lambda: tusker(2.02, 1, 'king', 'curl'), 2090, G, -2); put(lambda: soldier(1.62, 3, 'shield'), 1968, G + 1, 0)
    put(lambda: chariot(1.62), 1800, G, -4); put(lambda: horseman(1.55, 1, None), 1896, G - 8, -8); put(lambda: horseman(1.6, 0, None), 1916, G, -1)
    for i, (x, t) in enumerate(((1690, 'shield'), (1636, 'drum'), (1572, 'horn'), (1520, 'shield'))): put(lambda: soldier(1.64, i + 5, t), x, G + (i % 2) * 2, i % 2 * 3)
    put(lambda: horseman(1.5, 2, 'banner'), 1440, G - 6, -7); put(lambda: horseman(1.6, 3, 'lance'), 1380, G + 2, 1)
    put(lambda: tusker(1.95, 5, 'war', 'up'), 1190, G, -2); put(lambda: soldier(1.6, 8, 'archer'), 1060, G + 2, 2)
    for i, (x, t) in enumerate(((1000, 'gift'), (944, 'gift'), (880, 'drum'), (822, 'gift'))): put(lambda: soldier(1.6 - .04 * (i % 2), i + 11, t), x, G + (i % 2) * 3, i % 2 * 3)
    put(lambda: horseman(1.58, 4, 'lance'), 712, G, 0); put(lambda: tusker(1.9, 9, 'war', 'down'), 520, G, -2); put(lambda: tusker(.95, 10, 'one', 'up'), 400, G + 4, 6)
    for i, (x, t) in enumerate(((330, 'horn'), (272, 'drum'), (222, 'gift'))): put(lambda: soldier(1.6, i + 20, t), x, G + (i % 2) * 2, i % 2 * 3)
    put(lambda: towngate(1.75), 96, G, -6)
    # rope of lotuses along the top in uneven swags, and the grass at their feet: cut on narrow strips, laid on afterwards
    top = Slab(x1 - x0, 56, z=-99); foot = Slab(x1 - x0, 40, z=-99)
    for i in range(-1, int((x1 - x0) / 92) + 2):
        a = i * 92 - x0 % 92; q = [(a, 3), (a + 22, 17), (a + 46, 22 + (i % 3) * 3), (a + 70, 17), (a + 92, 3)]; top.lay(top.line(q, 7, 6), 6, 3.5, -20)
        for u in range(1, 5): x, y = spline(q, 6)[u * 4 + 2]; top.petals(x, y, 1, 7, 7, 4, -17, 0, .95); top.lay(top.disc(x, y, 2.2), 4, 2, -15)
        top.leafy(a + 46, 24 + (i % 3) * 3, -90, 16, 9, 5, -18); top.petals(a, 6, 2, 11, 9, 5, -16, 0, .95); top.lay(top.disc(a, 6, 3.4), 5, 3, -13)
    for i in range(int((x1 - x0) / 13)):
        if g.random() < .5: foot.leafy(i * 13 + g.uniform(-3, 3), 24, 90 + g.uniform(-28, 28), g.uniform(8, 15), 5, 4, -2)
    s.H[:top.ny] = np.maximum(s.H[:top.ny], top.H); yy = s.y + 1.6 * s.noise(24, seed=60); s.H = np.where(yy > G - 3, np.maximum(s.H, 2 - 10 * smoothstep(G + 6, G + 20, yy)), s.H)       # the ground they walk on
    o = (G - 12) * K; s.H[o:o + foot.ny] = np.maximum(s.H[o:o + foot.ny], foot.H)
    dress(s, age, deep=(-14., 20.)); s.render('march%d' % age if not cutout else 'march_t', 120, solid=True)


# ------------------------------------------------------------------ the wall and the lintel; sizes in screen px
def edge(s, r=0): return np.minimum(np.minimum(s.x, s.w - s.x), np.minimum(s.y, s.h - s.y))
def chisel(s, amp=.5):
    """Dressed with the point: short slanting pecks, denser in some places than in others."""
    s.H -= amp * 1.3 * np.clip(s.noise(2.2, 1.5, seed=31) - .9, 0, 1) * smooth(s.noise(26, 18, seed=32) + .5)


def drip(s, y0, y1, step=16, z=0.):
    """Row of lotus petals hanging with their tips down, a smaller one between each pair; as on the bell of the great pillars."""
    for i in range(int(-s.m / step) - 1, int((s.w) / step) + 2): x = (i + .5) * step; s.leafy(x + step / 2, y0 - 2, -90, (y1 - y0) * .92, step * .7, 3, z - 3)
    for i in range(int(-s.m / step) - 1, int((s.w) / step) + 2):
        x = (i + .5) * step; P = s.poly([(x - step * .46, y0 - 3), (x + step * .46, y0 - 3), (x + step * .47, y0 + (y1 - y0) * .5), (x + step * .2, y1 - 3), (x, y1), (x - step * .2, y1 - 3), (x - step * .47, y0 + (y1 - y0) * .5)])
        s.lay(P, 5, 5, z - 1); s.cut(s.poly([(x - step * .22, y0), (x + step * .22, y0), (x + step * .2, y0 + (y1 - y0) * .42), (x, y1 - 6), (x - step * .2, y0 + (y1 - y0) * .42)]), 2, 2)


def pack(s, free, z, rmax=15, rmin=4.5, seed=1, tile=0):
    """Leave no bare ground: lotuses where there is room, buds and leaves in what is left, as on every good gate."""
    g = random.Random(seed); d = nd.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1] / K; n = 0
    while n < 900:
        j, i = np.unravel_index(np.argmax(d), d.shape); r = min(float(d[j, i]), rmax)
        if r < rmin: break
        x, y = s.x[j, i], s.y[j, i]; f = g.random(); n += 1
        for ox in ((-tile, 0, tile) if tile else (0,)):
            X = x + ox; k = random.Random(n)
            if r > 8 and f < .6: s.lotus(X, y, r * .98, z, 9 + n % 4, 6)
            elif r > 6.5 and f < .85: [s.leafy(X, y + r * .8, 90 + a, r * 1.9, r * .9, 4.5, z + q, .1 * a) for a, q in ((52, 0), (-52, 0), (26, 1), (-26, 1), (0, 2))]
            else: a = k.uniform(0, 360); L_ = r * 2.5; s.leafy(X - math.cos(R(a)) * L_ / 2, y + math.sin(R(a)) * L_ / 2, a, L_, r * 1.25, 4.5, z, k.uniform(-3, 3))
            d = np.minimum(d, np.maximum(0, np.hypot(s.x - X, s.y - y) - r * .97))


NECKS = [[(72, 40), (88, 50), (90, 68), (84, 82), (94, 92)], [(72, 40), (92, 44), (106, 52), (120, 60)], [(72, 40), (82, 54), (72, 68), (58, 78), (48, 84)], [(72, 40), (90, 44), (98, 30), (96, 14), (104, 8)], [(70, 42), (76, 58), (74, 76), (80, 92)], [(72, 40), (92, 50), (84, 64), (68, 58), (62, 48)]]
def swan(s, x, y, k, z, neck, wing, flip):
    """The wild goose of the friezes. neck: alert, stretched out, looking back, feeding, upright, preening; wing: folded, half lifted, both thrown up."""
    f = -1 if flip else 1; P = lambda pts: [(x + f * (a - 50) * k, y - b * k) for a, b in pts]; L = lambda pts, w, h, zz, tp=.4: s.lay(s.line(P(pts), w * k, 6, tp), h, w * k * .5, z + zz)
    st = 8 if (neck + wing) % 2 else 0
    for q in ([(46, 24), (44 - st, 10), (40 - st, 2), (52 - st, 1)], [(56, 24), (62 + st, 12), (62 + st, 2), (74 + st, 1)]): L(q, 5, 4, 0, .1)
    if wing == 2:
        for i in range(5): L([(56, 40), (62 - i * 7, 66), (66 - i * 13, 88 - i * 4)], 9, 4, .5, .3)
    if wing != 1:       # the tail runs out into a scroll of leaves
        for i, (a, b) in enumerate(((-8, 64), (-24, 46), (-22, 26))): L([(24, 40), (6, 44 - i * 4), (a, b), (a + 12, b + (12 if i < 2 else -8))], 11, 6, 1 + i % 2, .5)
    else: [L([(26, 40), (4, 42 - i * 6), (-20, 46 - i * 11)], 10, 5, 1 + i % 2, .3) for i in range(4)]
    s.lay(s.poly(P([(14, 44), (24, 26), (46, 18), (68, 24), (82, 38), (76, 52), (56, 54), (34, 50)]), 5), 11, 15 * k, z + 1)
    if wing == 0: [L([(68 - i * 3, 44 - i * 5), (44 - i * 2, 46 - i * 5), (16 + i * 5, 42 - i * 4)], 9, 5, 9 - i * .8, .3) for i in range(4)]
    else: [L([(66 - i * 2, 40 - i * 2), (46 - i * 4, 54 - i * 3), ((26 if wing == 1 else 40) - i * (6 if wing == 1 else 10), (74 if wing == 1 else 92) - i * 10)], 10, 5, 9 - i * .8, .3) for i in range(5)]
    c = NECKS[neck]; L(c, 14, 9, 3, .35); hx, hy = c[-1]; b = -1 if neck in (2, 5) else 1; dn = 8 if neck in (3, 5) else 0
    s.lay(s.disc(*P([(hx, hy)])[0], 9 * k, 7.6 * k), 9, 6 * k, z + 5); s.lay(s.poly(P([(hx + b * 5, hy + 6 - dn / 2), (hx + b * 22, hy - 4 - dn), (hx + b * 5, hy - 5 - dn / 2)])), 5, 2.5 * k, z + 4); s.cut(s.disc(*P([(hx + b * 2, hy + 1)])[0], 2 * k), 3, 1)
    if neck == 1: s.lotus(*P([(hx + 25, hy - 2)])[0], 8 * k, z + 4, 7, 4)      # a bud in its beak


def lintel(age, geese=True):
    """The beam along the top edge, 46 high. Plain stretch: 96 long. Carved stretch: wild geese among lotuses, 768 long, every bird doing something else."""
    L, T, M = (1536 if geese else 192), 92, 40; s = Slab(L, T, L, M, seed=60 + geese, z=-24); y = s.y; s.H = np.where(y < 72, 0., s.H); s.lay((y > -9) & (y < 7), 5, 4, 0); s.lay((y > 61) & (y < 70), 5, 4, 1); s.cut((y > 7) & (y < 9), 2.4, 1); s.cut((y > 58.6) & (y < 61), 2.4, 1); drip(s, 70, 92, 16)
    if geese:
        F = (y > 9) & (y < 59); s.flat(F, -13)
        for i in range(-1, 13):
            j = i % 12; q = random.Random(50 + j); swan(s, 62 + i * 128 + q.uniform(-9, 9), 58, .5 + q.uniform(-.02, .02), -7, (0, 3, 1, 5, 4, 2, 0, 5, 3, 4, 1, 2)[j], (1, 0, 2, 0, 1, 2, 0, 1, 1, 2, 0, 1)[j], j in (3, 6, 7, 11))
        pack(s, ~nd.binary_dilation(s.H > -12.5, iterations=3) & s.rect(0, 10, L, 58), -14, 13, 3.6, 5, L)
    s.A = s.H > -20; chisel(s, .35); dress(s, age, deep=(-8., 7.) if geese else (-4., 18.), gild=.5, expo=(HALL_LIGHT[age] * 1.25) if geese else None); s.render('lintel%s%d' % ('' if geese else 'p', age), 72, crop=(M, 0, L, T))


def cornice(age):
    """Upper edge of the wall below, 24 high, 96 long: beads, a roll, petals."""
    L, T, M = 192, 48, 40; s = Slab(L, T, L, M, seed=64, z=-24); y = s.y; s.H = np.where(y < 26, 0., s.H); s.lay((y > -9) & (y < 9), 5, 4, 0); s.cut((y > 9) & (y < 20), 6, 2)
    for i in range(-5, 24): s.lay(s.disc(i * 12 + 6, 14.5, 4.6), 5, 4.6, -3) if i % 3 else s.lay(s.rect(i * 12 - 0, 10.5, i * 12 + 12, 18.5, 3), 4, 3, -3)
    s.lay((y > 20) & (y < 28), 4, 4, 1); drip(s, 28, 48, 16); s.A = s.H > -20; chisel(s, .3); dress(s, age, deep=(-4., 18.)); s.render('cornice%d' % age, 64, crop=(M, 0, L, T))


def wall(age):
    """Dressed stone between the bays, 128 x 83, repeats both ways."""
    L, T, M = 256, 166, 24; s = Slab(L, T + 2 * M, L, M, seed=65); s.both = (L, T); chisel(s, .7); s.H += .4 * s.noise(9, seed=3); s.rough = lambda *a: None; dress(s, age, expo={1: .3, 2: .34, 3: .38}[age]); s.render('wall%d' % age, 40, crop=(M, M, L, T), solid=True)


def pilaster(age):
    """Half pillar between two bays, 20 x 166: lotus base, fluted shaft with a half and a whole lotus disc, bell capital."""
    W, H = 40, 332; s = Slab(W, H, seed=66, z=-22); c = 20; e = np.abs(s.x - c)
    s.H = np.where(e < 15, 6 * np.sqrt(np.clip(1 - (e / 15.5) ** 2, 0, 1)) - 1, s.H); [s.cut(np.abs(s.x - c - q) < 1.2, 2, 1) for q in (-9.5, -4, 4, 9.5)]
    for y0, y1, w, h in ((0, 12, 20, 9), (14, 21, 17, 8), (52, 58, 16, 8), (276, 283, 17, 8), (286, 300, 19, 9), (302, 332, 20, 9)): s.lay((s.y >= y0) & (s.y < y1) & (e < w), h, 4, 0)
    B = s.poly([(c - 17, 22), (c + 17, 22), (c + 18, 34), (c + 13, 46), (c + 14, 52), (c - 14, 52), (c - 13, 46), (c - 18, 34)]); s.lay(B, 9, 12, 0); [s.cut(s.line([(c + q * 5, 23), (c + q * 5.6, 36), (c + q * 4, 51)], 1.5, 4) & B, 2.6, 1) for q in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]
    for cy, r in ((166, 18), (96, 11), (236, 11)): s.lay(s.disc(c, cy, r), 5, 5, 3); s.lotus(c, cy, r - 2.6, 6, 12 if r > 12 else 8, 5)
    for y, a in ((122, 90), (126, -90), (206, 90), (210, -90)): s.leafy(c, y, a, 15, 10, 4, 5)
    s.petals(c, 334, 6, 30, 14, 5, 9); s.A = s.H > -20; chisel(s, .2); dress(s, age, deep=(-3., 18.)); s.render('pil%d' % age, 64)


def arch(age):
    """Niche of the portrait, 134 x 166: horseshoe gable of the cave fronts, parrots in the corners, railing for a sill."""
    W, H = 268, 332; s = Slab(W, H, seed=67, z=0); cx, cy = 134, 160
    def out(r, tip, foot):
        q = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in np.linspace(R(26), R(180 - foot), 30)]; L_ = [(2 * cx - x, y) for x, y in q[::-1]]
        return [(cx, cy - r - tip)] + [(cx + r * .2, cy - r - tip * .28)] + q + [(cx + r * .82, H + 9), (cx - r * .82, H + 9)] + L_ + [(cx - r * .2, cy - r - tip * .28)]
    s.flat(s.rect(6, 6, W - 6, H), -9); s.lay(~s.rect(6, 6, W - 6, H + 9), 5, 3, 0)
    F = s.rect(8, 8, W - 8, 290); s.flat(F, -12)
    Z = s.poly(out(123, 24, 36)); hole = s.poly(out(93, 9, 36)); s.lay(Z, 8, 6, 0); s.lay(s.poly(out(107, 14, 36)) & ~s.poly(out(99, 11, 36)), 5, 3.5, 6)
    for i in range(29):
        a = R(-142 + 284 * i / 28); x, y = cx + 115.5 * math.sin(a), cy - 115.5 * math.cos(a)
        if abs(math.degrees(a)) > 9: s.lay(s.disc(x, y, 5.6), 5, 5, 6); s.cut(s.disc(x, y, 2), 2.4, 1.5)
    pack(s, F & ~nd.binary_dilation(Z, iterations=3), -12, 24, 4, 8)
    s.lay(s.poly([(cx, 6), (cx + 10, 17), (cx + 6, 30), (cx - 6, 30), (cx - 10, 17)], 4), 8, 7, 8)
    B = s.rect(5, 292, W - 5, H); s.flat(B, 7); s.lay(s.rect(3, 288, W - 3, 299), 6, 4, 7)
    for i in range(9): x = 18 + i * 29; s.lotus(x, 316, 12.5, 7, 9, 5) if i % 2 == 0 else s.lay(s.rect(x - 7, 301, x + 7, 331), 4, 4, 7)
    s.C[s.poly(out(107, 14, 36)) & ~s.poly(out(99, 11, 36)), GILD] = 1; s.A = ~(hole & ~B); chisel(s, .25); dress(s, age, deep=(-9., 6.), gild=.6); s.render('arch%d' % age, 88)


def mapbay(age):
    """Bay of the map, 332 x 166: a diamond window 304 x 152, a bull and an elephant in the left corners, seats for the two zoom bosses in the right ones."""
    W, H = 664, 332; s = Slab(W, H, seed=68, z=-9); cx, cy, a, b = 332, 166, 300, 150; q = math.hypot(a, b); d = (np.abs(s.x - cx) / a + np.abs(s.y - cy) / b - 1) * a * b / q
    s.lay(~s.rect(6, 6, W - 6, H - 6), 6, 3, 0); s.lay((d > -1) & (d < 13), 9, 5, -3); s.lay((d > 15) & (d < 19), 5, 2, -6)
    e = (a / q, b / q)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(27):
                t = (i + .5) / 27; x, y = cx + sx * a * t, cy + sy * b * (1 - t); x += sx * b / q * 6; y += sy * a / q * 6; s.lay(s.disc(x, y, 3.2), 3, 3, 5)
    ok = (d > 20) & s.rect(8, 8, W - 8, H - 8); s.flat(ok, -13); F0 = s.H.copy()
    for y in (46, H - 46): s.lay(s.disc(W - 46, y, 43), 9, 5, -8)
    seat = s.disc(W - 46, 46, 44) | s.disc(W - 46, H - 46, 44)
    for f, x, y in ((tree(.56, 0, 4), 128, 84), (horseman(.68, 2, 'lance'), 62, 122), (tree(.5, 1, 7), 150, 322), (tusker(.72, 6, 'one', 'up'), 66, 322)):
        setin(s, f, x, y, 0, 0)
    s.H = np.where(ok | (d <= 20) | ~s.rect(8, 8, W - 8, H - 8), s.H, F0); s.H = np.where((d <= 20) | ~s.rect(8, 8, W - 8, H - 8), F0, s.H)
    pack(s, ok & (s.H < -12.5) & ~seat, -13, 17, 4, 3)
    for y in (46, H - 46): s.flat(s.disc(W - 46, y, 36), -9)
    s.A = d > -.5; chisel(s, .25); dress(s, age, deep=(-10., 6.)); s.render('mapbay%d' % age, 88)


def mapbay_s(age):
    """The same bay for phones, 176 x 88: lotuses only in the corners, larger for its size."""
    W, H = 352, 176; s = Slab(W, H, seed=68, z=-9); cx, cy, a, b = 176, 88, 159, 79.5; q = math.hypot(a, b); d = (np.abs(s.x - cx) / a + np.abs(s.y - cy) / b - 1) * a * b / q
    s.lay(~s.rect(4, 4, W - 4, H - 4), 6, 3, 0); s.lay((d > -1) & (d < 8), 7, 4, -3); ok = (d > 11) & s.rect(6, 6, W - 6, H - 6); s.flat(ok, -12); seat = s.disc(W - 24, 24, 23) | s.disc(W - 24, H - 24, 23)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(21): t_ = (i + .5) / 21; s.lay(s.disc(cx + sx * (a * t_ + b / q * 3.6), cy + sy * (b * (1 - t_) + a / q * 3.6), 2.5), 3, 2.4, 3)
    for y in (24, H - 24): s.lay(s.disc(W - 24, y, 22.5), 7, 4, -8); s.flat(s.disc(W - 24, y, 18.5), -9)
    pack(s, ok & ~seat, -12, 16, 4, 3); s.A = d > -.5; dress(s, age, deep=(-9., 6.)); s.render('mapbays%d' % age, 72)


def sunk(age):
    """Smooth sunk slab for words, 9-slice, border 8. As a tablet it has a raised frame with cut corners, border 11."""
    W = 112; s = Slab(W, W, seed=69); f = s.rect(11, 11, W - 11, W - 11, 4); s.H = np.where(f, -7, 0) + 0.; s.lay(s.rect(3, 3, W - 3, W - 3, 5) & ~s.rect(9, 9, W - 9, W - 9, 4), 4, 3, 0); dress(s, age, face=nd.binary_erosion(f, iterations=2), deep=(-90., 1.)); s.render('sunk%d' % age, 40, solid=True)
    W = 152; s = Slab(W, W, seed=70, z=-20); wob = .5 * np.sin(s.x / 7.3 + 1) + .5 * np.sin(s.y / 6.1); ed = np.minimum(edge(s) + wob * .8, (np.minimum(np.minimum(s.x + s.y, W - s.x + s.y), np.minimum(s.x + W - s.y, 2 * W - s.x - s.y)) - 13) * .75); M = ed > 1.5; f = s.rect(26, 26, W - 26, W - 26, 2)
    s.lay(M, 6, 4, 0); e = edge(s); s.cut((e > 5.5) & (e < 19), 5, 2); petalframe(s, W, W, 26, 19, 5.5, 10, 1.5); s.H = np.where(f, 1, s.H); s.lay((e > 20) & (e < 25), 4, 2, 2.5); s.A = M
    for x in (14, W - 14):
        for y in (14, W - 14): s.lay(s.disc(x, y, 12), 5, 4, 3); s.lotus(x, y, 11, 6, 9, 5); s.C[s.disc(x, y, 3), GILD] = 1
    dress(s, age, face=nd.binary_erosion(f, iterations=2), deep=(-90., 1.)); s.render('tablet%d' % age, 56)


def petalframe(s, W, H, m, y0, y1, step, z):
    """Lotus petals round a frame, tips outward: from y0 in to y1 at the rim, between the corners m."""
    for L, at in ((W, lambda a, b: (a, b)), (W, lambda a, b: (a, H - b)), (H, lambda a, b: (b, a)), (H, lambda a, b: (W - b, a))):
        n = max(1, round((L - 2 * m) / step)); d = (L - 2 * m) / n
        for i in range(n):
            c = m + (i + .5) * d; M = s.poly([at(c - d * .47, y0), at(c + d * .47, y0), at(c + d * .45, y0 + (y1 - y0) * .55), at(c, y1), at(c - d * .45, y0 + (y1 - y0) * .55)]); s.lay(M, 4.5, d * .42, z)
            s.cut(s.line([at(c, y0 + (y1 - y0) * .15), at(c, y0 + (y1 - y0) * .7)], 1.2, 0), 1.6, .7)


def beadline(s, a, b, n, z, r=2.7):
    """Bead and reel from a to b."""
    for i in range(n):
        t_ = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t_, a[1] + (b[1] - a[1]) * t_; u, v = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        if i % 3 == 1: [s.lay(s.disc(x + u * q, y + v * q, 1.1 if u else r, r if u else 1.1), 3, 1.1, z) for q in (-.28, .28)]
        else: s.lay(s.disc(x, y, r + (.5 if u else 0), r + (0 if u else .5)), 4, r, z)


HOT = {'': 1, '_h': 1.2, '_p': .62, '_on': 1.1, '_x': .8}
def tile(age, W=156, H=160, foot=68, name='tile'):
    """Stone tile set in a socket of its own: the picture fills the window behind bead and reel, name and price stand on the slab below a row of
    petals. Borders 9 9 foot/2 9 screen px. Under the pointer the beads show gold, pressed it sinks, chosen it is gilded, too dear it goes grey."""
    for st in HOT:
        s = Slab(W, H, seed=71, z=0); d = -5 if st == '_p' else 0; wob = .45 * np.sin(s.x / 6.3 + 2) + .45 * np.sin(s.y / 7.7); e = edge(s) + wob
        s.flat(e > 2.5, -11); B = (e > 4.5) & (np.minimum(np.minimum(s.x + s.y, W - s.x + s.y), np.minimum(s.x + H - s.y, W + H - s.x - s.y)) > 14); hole = s.rect(18, 18, W - 18, H - foot, 2); f = s.rect(10, H - foot + 12, W - 10, H - 8, 3)
        s.lay(B, 7, 3.5, -6 + d); s.cut(s.rect(7.5, 7.5, W - 7.5, H - foot + 9, 3) & ~s.rect(16, 16, W - 16, H - foot, 2), 4, 1.5); s.H = np.where(f, -2 + d, s.H); G = s.H.copy(); zz = -2 + d; nx, ny = 3 * round((W - 40) / 19), 3 * round((H - foot - 40) / 19)
        beadline(s, (20, 12), (W - 20, 12), nx, zz); beadline(s, (12, 20), (12, H - foot - 5), ny, zz); beadline(s, (W - 12, 20), (W - 12, H - foot - 5), ny, zz); bead = s.H > G + .4
        n = round((W - 30) / 9); u = (W - 30) / n
        for i in range(n): c = 15 + (i + .5) * u; s.lay(s.poly([(c - u * .47, H - foot + 1), (c + u * .47, H - foot + 1), (c + u * .44, H - foot + 6), (c, H - foot + 11), (c - u * .44, H - foot + 6)]), 4, 3, -1 + d); s.cut(s.disc(c, H - foot + 4, 1, 3), 1.5, .7)
        for x, y in ((12, 12), (W - 12, 12), (12, H - foot + 5), (W - 12, H - foot + 5)): s.lay(s.disc(x, y, 7.6), 4, 3, -1 + d); s.petals(x, y, 1.5, 7.2, 8, 3.5, 1.5 + d, 0, .95); s.lay(s.disc(x, y, 2.3), 4, 2, 2 + d); bead |= s.disc(x, y, 7)
        s.A = ~hole
        if st == '_h': s.C[bead, GILD] = 1
        if st == '_on': s.C[B & ~f, GILD] = 1
        face = nd.binary_erosion(f, iterations=2); dress(s, age, face=face, deep=(-90., 1.), gild={'_h': .75, '_on': 1.6}.get(st, .8)); s.C[~B & (s.H < -4)] *= .22
        if st == '_x': g = s.C @ np.array([.3, .59, .11]); s.C = s.C * .3 + g[..., None] * .7
        if st == '_on': s.C[face] = lin('#4a2f0e')
        s.C = np.clip(s.C * HOT[st], 0, 1); s.render(name + str(age) + st, 64)


def chip(age):
    """Small frame for one kind of unit, 60 square, border 9: bead and reel, a flower at each corner."""
    W = 120
    for st in ('', '_h', '_p'):
        s = Slab(W, W, seed=76, z=0); d = -4 if st == '_p' else 0; e = edge(s) + .4 * np.sin(s.x / 6.3) + .4 * np.sin(s.y / 7.7); s.flat(e > 0, -11); B = e > 2.5; hole = s.rect(18, 18, W - 18, W - 18, 2); s.lay(B, 7, 3.5, -6 + d); s.cut(s.rect(6.5, 6.5, W - 6.5, W - 6.5, 3) & ~s.rect(16, 16, W - 16, W - 16, 2), 4, 1.5); G = s.H.copy()
        for a, b in (((20, 11), (W - 20, 11)), ((20, W - 11), (W - 20, W - 11)), ((11, 20), (11, W - 20)), ((W - 11, 20), (W - 11, W - 20))): beadline(s, a, b, 12, -2 + d)
        bead = s.H > G + .4
        for x in (11, W - 11):
            for y in (11, W - 11): s.lay(s.disc(x, y, 7.6), 4, 3, -1 + d); s.petals(x, y, 1.5, 7.2, 8, 3.5, 1.5 + d, 0, .95); s.lay(s.disc(x, y, 2.3), 4, 2, 2 + d); bead |= s.disc(x, y, 7)
        s.A = ~hole & B
        if st == '_h': s.C[bead, GILD] = 1
        dress(s, age, deep=(-90., 1.), gild=.75); s.C = np.clip(s.C * HOT[st], 0, 1); s.render('chip%d%s' % (age, st), 56)


def face(age):
    """The smooth dark stone words stand on, 96 x 48, repeats both ways."""
    L, T, M = 192, 96, 24; s = Slab(L, T + 2 * M, L, M, seed=77); s.both = (L, T); s.rough = lambda *a: None; dress(s, age, face=np.ones(s.A.shape, bool), deep=(-90., 1.)); s.render('face%d' % age, 32, crop=(M, M, L, T), solid=True)


def small(age): tile(age, 126, 156, 48, 'qtile')


def plate(age, name='plate', red=False):
    """Raised plate for a word to press, 9-slice, border 9."""
    W, H = 108, 76
    for st in HOT:
        s = Slab(W, H, seed=74, z=0); down = -4 if st == '_p' else 0; B = np.minimum(edge(s), (np.minimum(np.minimum(s.x + s.y, W - s.x + s.y), np.minimum(s.x + H - s.y, W + H - s.x - s.y)) - 9) * .75) > 2; f = s.rect(13, 13, W - 13, H - 13, 3); s.H[:] = -20
        s.lay(B, 8, 5, -5 + down); s.cut(s.rect(6, 6, W - 6, H - 6, 6) & ~s.rect(10, 10, W - 10, H - 10, 4), 3, 1.4); beadline(s, (18, 8), (W - 18, 8), 12, down - 1, 1.9); beadline(s, (18, H - 8), (W - 18, H - 8), 12, down - 1, 1.9); beadline(s, (8, 18), (8, H - 18), 6, down - 1, 1.9); beadline(s, (W - 8, 18), (W - 8, H - 18), 6, down - 1, 1.9); s.H = np.where(f, .5 + down, s.H); lip = s.rect(10, 10, W - 10, H - 10, 4) & ~f; s.lay(lip, 2.4, 1.4, 2.4 + down); s.A = B
        if st in ('_h', '_on'): s.C[lip, GILD] = 1
        dress(s, age, face=nd.binary_erosion(f, iterations=2), deep=(-90., 1.), gild=1.5); s.C = np.clip(s.C * HOT[st], 0, 1); 
        if red: M = nd.binary_erosion(f, iterations=1) & (s.H > -2 + down - 1); s.C[M] = np.array(lin({'': '#66140a', '_h': '#7e1d0d', '_p': '#470d06', '_on': '#66140a', '_x': '#3a332d'}[st])) * (1 + .06 * s.noise(2, seed=6))[M][:, None]
        s.render('%s%d%s' % (name, age, st), 40)


def prime(age): plate(age, 'prime', True)


def old(fn):
    """A piece of the first set (ui_kit.py) cut again in the stone of an age."""
    def make(age):
        UK.stone = lambda s, a, **kw: dress(s, age, gild=0, deep=(-6., 26.)); getattr(UK, fn)(); os.replace(os.path.join(OUT, fn + '.png'), os.path.join(OUT, '%s%d.png' % (fn, age)))
    return make


def beads(_):
    """What shows the button the keyboard is on: a string of gold beads, large and small, 9-slice, 7 across."""
    W = 112; s = Slab(W, W, seed=2, z=-9); s.A[:] = False; n = 7
    for i in range(n * 2 + 1):
        for x, y in ((7 + i * 7, 7), (7 + i * 7, W - 7), (7, 7 + i * 7), (W - 7, 7 + i * 7)): D = s.disc(x, y, 6.4 if i % 2 == 0 else 3.2); s.A |= D; s.lay(D, 7 if i % 2 == 0 else 4, 5, -4); s.paint(D, '#ffc84a' if i % 2 == 0 else '#c86a1c')
    s.dirty('#4a1c05', .7, 3); s.expo = .8; s.render('focus', 32, .4, .2)


def joint(age):
    """Block that ends a carved stretch of the lintel, 16 x 46, with a lotus on it."""
    W, H = 32, 92; s = Slab(W, H, seed=75, z=-24); s.lay(s.rect(1, -9, W - 1, 78), 9, 5, 0); s.lay(s.rect(4, 72, W - 4, 84), 8, 5, 0); s.cut(s.rect(5, 8, W - 5, 66) & ~s.rect(7, 10, W - 7, 64), 2, 1)
    s.lotus(16, 37, 12.5, 7, 10, 6); s.leafy(16, 24, 90, 13, 9, 4, 7); s.leafy(16, 50, -90, 13, 9, 4, 7); s.C[s.disc(16, 37, 4), GILD] = 1; s.A = s.H > -20; dress(s, age); s.render('joint%d' % age, 48)


def boss(age):
    """Zoom: a stone boss in its seat, 38 across."""
    W = 76; c = 38
    for sign in ('in', 'out'):
        for st in ('', '_h', '_p'):
            s = Slab(W, W, seed=72, z=-12); r = np.hypot(s.x - c, s.y - c); M = r < 35; z = -3 if st == '_p' else 0; s.lay(M, 5, 5, z); s.petals(c, c, 18, 35, 14, 6, z + 2.4, .5, .98, keep=M); s.petals(c, c, 18, 31, 14, 6, z + 5, 0, .85, keep=M); s.H = np.where(r < 21, z + 2, s.H); s.lay((r > 19) & (r < 23), 4, 2, z + 5)
            b = s.rect(c - 11, c - 3.4, c + 11, c + 3.4, 2) | (s.rect(c - 3.4, c - 11, c + 3.4, c + 11, 2) if sign == 'in' else False); s.lay(b, 5, 2.5, z + 3); s.A = M; s.C[b, GILD] = 1; dress(s, age, face=(r < 18.5) & ~nd.binary_dilation(b, iterations=2), gild=1.6); s.C = np.clip(s.C * HOT[st], 0, 1); s.render('z%s%d%s' % (sign, age, st), 40)


def ring(age):
    """Seat of a goods picture on the lintel, 42 across: an open lotus whose heart is hollowed out and painted plain, a rope of beads round it."""
    W = 84; c = 42; s = Slab(W, W, seed=73, z=-20); r = np.hypot(s.x - c, s.y - c); s.lay(r < 38, 5, 4, -3); s.petals(c, c, 30, 41.5, 18, 6, -1, .5, .98); s.petals(c, c, 30, 39.5, 18, 7, 1.5, 0, .86); s.lay((r > 30) & (r < 35.5), 6, 2.6, 3); s.H = np.where(r < 31.5, -4 + 2 * np.clip((r - 20) / 11, 0, 1) ** 2, s.H)
    s.C[(r > 30.5) & (r < 35.5), GILD] = 1; s.A = s.H > -19; dress(s, age, face=r < 30, deep=(-90., 1.), gild=1.0); s.C[r < 30.5] = np.array(lin(GROUND[age])); s.C *= np.where(r < 30.5, 1 + .06 * s.noise(9, seed=5), 1)[..., None]; s.render('ring%d' % age, 48)


# ------------------------------------------------------------------ goods: few large shapes, one clear colour each, made to be read at 30 screen px
def g_food():
    """A full sheaf with a red band."""
    q = flat((-14, 8, 0)); g = random.Random(3); st, ear, hi = plain('#a8741c'), plain('#e0a02a', .5), plain('#ffd45c', .5)
    for i in range(13):
        t = (i / 12 - .5) * 2; z = .1 * math.cos(t * 1.5) + g.uniform(-.05, .05); top = V((t * .62, .52 - abs(t) ** 1.6 * .3, z)); tube([V((t * -.34, -.86, z * .6)), V((t * .1, -.2, z)), top], .055, st, q, 6)
        for k in range(5): e = top + V((t * .055, .03, .02)) * (k - 1.6) * 1.9; ball(.125 - .012 * abs(k - 2), hi if (i + k) % 3 == 0 else ear, q, e, (.9, 1.15, .9), seg=8)
    for k in (-.05, .06): tube(ringpts(.2, .2, 0, n=14), .07, lac('#b8301c'), link(bpy.data.objects.new('r', None), q, (0, -.22 + k, 0), (90, 0, 0)), 6, True)


def g_wood():
    """Three logs, their pale sawn ends towards us."""
    bark, end, core_ = mat('#7c4320', .85, 0, .5, 7, .7, (4, .5, 4)), plain('#f0c684'), plain('#a8662c')
    for x, z, y0, y1, r in ((-.42, .4, -.8, .72, .4), (.42, .4, -.88, .66, .4), (0, 1.1, -.84, .7, .4)):
        rod((x, y0, z), (x, y1, z), r, bark, seg=16); rod((x, y0 - .02, z), (x, y0, z), r * .84, end, seg=16); tube([V((x + r * .46 * math.cos(a), y0 - .03, z + r * .46 * math.sin(a))) for a in np.linspace(0, 6.283, 13)[:-1]], .03, core_, None, 5, True); ball(.05, core_, None, (x, y0 - .03, z), seg=8)


def g_stone():
    """One great dressed block and a small one."""
    for w, d, h, loc, rz, c in ((1.15, .95, .84, (.06, .16, .42), 0, '#cbbd9f'), (.52, .46, .4, (-.44, -.66, .2), 14, '#b5a88c')):
        o = box(w, d, h, loc, mat(c, .9, 0, .16, 5, .5), rot=(0, 0, rz), jitter=.03); m = o.modifiers.new('b', 'BEVEL'); m.width = .07; m.segments = 2


def g_iron():
    """Two bars of iron and a third across them, the upper edges bright."""
    st = [mat(c, .3, .25, .1, 7, .2) for c in ('#46647f', '#6485a3')]; lit = mat('#cfe2f2', .3, .1, .05, 7, .1)
    for (x, y, z), rz, L, m in (((0, -.4, 0), 0, 1.5, st[0]), ((0, .38, 0), 0, 1.5, st[0]), ((0, 0, .42), 90, 1.4, st[1])):
        a, b, h = .34, .2, .42; o = mesh([(s * L / 2 * k, q * w, zz) for zz, w, k in ((0, a, 1), (h, b, .88)) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None, (x, y, z), (0, 0, rz), smooth=False)
        c, d = math.cos(R(rz)), math.sin(R(rz)); P = lambda u, v: (x + u * c - v * d, y + u * d + v * c, z + h); u = L / 2 * .88; [rod(P(*q0), P(*q1), .035, lit, seg=6) for q0, q1 in (((-u, -b), (u, -b)), ((-u, -b), (-u, b)), ((u, -b), (u, b)))]


GOODS = {'food': (g_food, 1.82, .5), 'wood': (g_wood, 1.95, .72), 'stone': (g_stone, 1.72, .62), 'iron': (g_iron, 1.95, .62)}
def good(name):
    def make(_):
        fn, across, gy = GOODS[name]; pa.INK = .5
        for size, tag in ((60, ''), (104, '_l'), (30, '_s')): stage(size, size, size / across, size * gy); fn(); picture('g_' + name + tag, size, size, 48, shadow=size > 60)
    return make


def face_of(s, k, cx, y0, cloth='#c02a16', skin='#b56d3e'):
    """A head in profile like those of the march, its turban wound high and knotted; k pixels per hundredth of a man, y0 the line of the shoulders."""
    f = Fig(s.w, s.h, cx, y0 + 74 * k, k); body(f, 0, 0, legs='', near=(6, 56), far=(20, 56), head='turban', seed=3); m = f.C.copy(); up = f.H > -90; low = np.percentile(f.H[up], 2); f.C[up] = lin(skin); f.C[m[..., RED] > 0] = lin(cloth); f.C[m[..., GILD] > 0] = lin('#f0b83a')
    f.H[up] = (f.H[up] - low) * k * .62; M = up & (np.hypot(s.x - s.w / 2, s.y - s.h / 2) < s.w / 2 - 1) if s.w < 80 else up; s.H = np.where(M & (f.H > s.H), f.H, s.H); s.C = np.where(M[..., None], f.C, s.C); return M


def painted(s, name, expo=.95, colours=56):
    s.A = s.H > -80; s.H = np.where(s.A, s.H, -30); s.dirty('#1a0a06', .7, 5); s.expo = expo; s.C = np.clip(s.C, 0, 1); s.render(name, colours, .6, shadow=s.w > 60)


def folk(_):
    for W, tag in ((60, ''), (104, '_l')): s = Slab(W, W, z=-99); face_of(s, W * .0192, W * .46, W * .985); painted(s, 'g_people' + tag)


def pick(_):
    """Select: the same head between the four corners of a drawn box. Dismiss: a man without turban colours, behind crossed staves."""
    W = 104; s = Slab(W, W, z=-99); face_of(s, W * .0148, W * .47, W * .84)
    for x in (-1, 1):
        for y in (-1, 1): c = 52; M = s.line([(c + x * 22, c + y * 45), (c + x * 45, c + y * 45), (c + x * 45, c + y * 22)], 8, 0); s.lay(M, 8, 4, 0, '#e0a23a')
    painted(s, 'g_box'); s = Slab(W, W, z=-99); face_of(s, W * .0185, W * .42, W * .97, '#d8c9a4', '#9a5a34')
    for a in (-1, 1): M = s.line([(66, 60 + a * 18), (100, 60 - a * 18)] if a > 0 else [(66, 60 - 18), (100, 60 + 18)], 9, 0); s.lay(M, 9, 4.5, 30, '#c02a16')
    painted(s, 'g_dismiss')


HP = {'march': procession, 'test': lambda a: procession(a, (1300, 2200)), 'lintel': lintel, 'lintelp': lambda a: lintel(a, False), 'cornice': cornice, 'wall': wall, 'pil': pilaster, 'arch': arch, 'mapbay': mapbay, 'sunk': sunk, 'tile': tile, 'qtile': small, 'chip': chip, 'face': face, 'boss': boss, 'plate': plate, 'prime': prime, 'gate': old('gate'), 'plaque': old('plaque'), 'focus': beads, 'mapbays': mapbay_s, 'joint': joint, 'ring': ring}
HP.update({n: good(n) for n in GOODS}); HP.update(people=folk, pick=pick)


def pack_up(src, dst):
    """Everything the game loads, as small files: the great carvings a little compressed, small pieces without loss."""
    n = 0
    for f in sorted(os.listdir(src)):
        k, x = os.path.splitext(f)
        if x != '.png' or k.startswith('_') or not (k.startswith('g_') or k in ('focus', 'beam', 'post', 'capital') or k.split('_')[0][-1:] in '123' or k[-1:] in '123'): continue
        im = Image.open(os.path.join(src, f)).convert('RGBA'); o = os.path.join(dst, k + '.webp'); big = any(k.startswith(g) for g in ('lintel', 'arch', 'mapbay', 'march', 'gate', 'wall', 'face', 'beam', 'post', 'capital'))
        im.save(o, method=6, exact=False, **(dict(quality=72 if k.startswith('march') else 84, alpha_quality=100) if big else dict(lossless=True, quality=100))); n += os.path.getsize(o)
    print('packed', n)


if __name__ == '__main__':
    if WHAT == 'pack': pack_up(OUT, sys.argv[3]); sys.exit()
    for q in WHAT.split(','): n, _, a = q.partition(':'); HP[n](int(a or 2))
