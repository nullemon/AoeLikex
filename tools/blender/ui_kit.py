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
STONE = {1: ('#6a4426', '#180b05', '#9c7044', None), 2: ('#74402f', '#1d0b08', '#a8705a', '#a88468'), 3: ('#5f5a55', '#131216', '#8d867c', '#7b7268')}
COPPER, COPPER_L, VERD, LEAF, INKY = '#8f4a24', '#d98a4c', '#3f6a58', '#d9bd86', '#4a2a14'


def stone(s, age, amp=None):
    c, d, l, sp = STONE[age]
    if age == 1:      # timber: the grain runs along the piece
        s.H += .5 * s.noise(60, 1.6, seed=11) + .25 * s.noise(90, .8, seed=12) - .9 * np.clip(s.noise(70, 1.1, seed=13) - 1.6, 0, 1); s.rough(.22, .7)
    else: s.rough(amp or (.24 if age == 2 else .3), .9)
    s.grade(c, d, l, .16 if age != 1 else .13, .72, .34, sp)
    if age == 1: s.C *= (1 + .13 * s.noise(80, 1.3, seed=14))[..., None]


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
    L, T, M = 576, 288, 30; s = Slab(L, T, L, M, seed=10 + age, z=-34); PO = 74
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
        cy = 146; r = 49; s.lay(s.disc(x, cy, r), 6, 5, 0); s.cut(s.disc(x, cy, r - 5) & ~s.disc(x, cy, r - 8), 2.6, 1.2)
        for i in range(30): a = 2 * math.pi * i / 30; s.lay(s.disc(x + (r - 11) * math.cos(a), cy + (r - 11) * math.sin(a), 2.5), 2.6, 2.4, 4.8)
        if n == 0: s.lotus(x, cy, r - 15, 4.5, 16, 7)
        else: D = s.disc(x, cy, r - 15); s.H = np.where(D, .5, s.H); elephant(s, x - 2, cy + 23, .56, .8, 9, trunk='curl', keep=D); s.lay(s.line([(x - 30, cy + 24), (x + 30, cy + 24)], 3, 0) & D, 3, 1.5, 1)
        for top, sg in ((12, 1), (280, -1)):     # half discs at head and foot
            D = (s.disc(x, top, 33)) & B & ((s.y - top) * sg > 0); s.lay(D | (s.disc(x, top, 33) & B), 4, 4, 0); s.petals(x, top, 12, 30, 16 if n else 12, 5, 3, .5 * n, .95); s.lay(s.disc(x, top, 12), 5, 7, 3)
        for y in (72, 220): [s.leafy(x + q * 2, y, a if q > 0 else 180 - a, 21, 12, 3.6, 1.4, q * 3) for q in (-1, 1) for a in ((62, 12) if y < 100 else (-62, -12))]; s.lay(s.disc(x, y, 5.5), 4.5, 4, 2.6)
    s.H = np.where(s.H < -32, -34, s.H); gap = nd.gaussian_filter((s.H < -30).astype(float), K); stone(s, age); s.C *= (1 - .88 * smooth(gap * 1.2))[..., None]; deep = np.clip((-9 - s.H) / 22, 0, 1); s.C *= (1 - .45 * deep)[..., None]
    s.render('railing%d' % age, 96, solid=True)


PARTS = {}
for a_ in (1, 2, 3): PARTS['coping%d' % a_] = lambda a=a_: coping(a); PARTS['railing%d' % a_] = lambda a=a_: railing(a)

if __name__ == '__main__':
    for n in (list(PARTS) if WHAT == 'all' else WHAT.split(',')): PARTS[n]()
