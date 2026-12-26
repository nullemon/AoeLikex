"""The gate of the Maratha hill forts, in the dark basalt of the Deccan (style 5, js/missions/shivaji_land.js; the wall beside it: tools/basalt.py). Names end in _a5.

    python3 tools/blender/basalt_gate.py <outdir> gate_x_a5      (gate_x_open_a5, gate_y_a5, gate_y_open_a5)
    python3 tools/blender/hurt.py <outdir> gate_x_a5             the damage, shut and open; gate_x_a5_fall: the fall

After the gates of Raigad, Pratapgad and the other forts of the Sahyadri: two round bastions close together, a plain pointed arch between them, doors of
heavy planks with iron spikes against elephants, broad battlements with a soft tip, plain slits. No ornament. The measures are ours; the flag is drawn by the game (js/flags.js)."""
from kit import *
import kit, walls as W, age3 as T3, age4 as T4, age4_war as B
from age3 import P3, Stone
from bld_hall import PI2

STONE = ['#4d4c4c', '#474646', '#545251', '#494745', '#56514d']; LOW = ['#3b3a39', '#353334', '#413f3e']; RIM = ['#5c5c5a', '#565653', '#625f5d']; PIT = '#191716'
B.DEEP = LOW; LEAF = [(-.5, 0), (.5, 0), (.5, .46), (.47, .60), (.38, .73), (.24, .84), (.10, .93), (0, 1.0), (-.10, .93), (-.24, .84), (-.38, .73), (-.47, .60), (-.5, .46)]
IRON = lambda: mat('#3a3a40', .5, .6, noise=.15, scale=14)


def pointed(w, hs, ha, cusps=0, deep=.0, n=36):
    """Outline of a clearly pointed arch, two arcs that meet in a tip, from the left foot to the right."""
    c = .75 * w; H = math.sqrt((w + c) ** 2 - c * c); L = [(c - (w + c) * math.cos(g), hs + (w + c) * math.sin(g) * (ha - hs) / H) for g in (math.acos(c / (w + c)) * k / (n // 2) for k in range(n // 2 + 1))]
    return [list(q) for q in L] + [[-x, y] for x, y in L[-2::-1]]


B.curve_of = pointed; _mat = B.mat; B.mat = lambda c, *a, **k: _mat('#383634' if c == '#6b3626' else c, *a, **k)      # inside the bastions dark rubble, not red stone


def merlons(S, a, b, z, w=.26, h=.29, t=.13):
    """Battlements like broad leaves with a soft tip, a loophole in each, seen from outside on the right hand of the way."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, round(L / w)); d = (b - a) / L; o = Vector((d.y, -d.x)); ww = L / n * .90
    for k in range(n):
        n0 = len(S.v); c = a + d * (k + .5) * L / n; p = lambda u, q, v, c=c: (c.x + d.x * u + o.x * q, c.y + d.y * u + o.y * q, z + v); B.prism(S, p, [(u * ww, v * h) for u, v in LEAF], -t / 2, t / 2, STONE)
        B.prism(S, p, [(-.020, .20 * h), (.020, .20 * h), (.020, .56 * h), (-.020, .56 * h)], t / 2 - .02, t / 2 + .014, [PIT]); n1 = len(S.v)
        S.f.append((n0, n1 - 1, n1 - 2))      # one piece with its stone: they fall together


def slit(S, cx, cy, r, ang, z, w=.022, h=.26):
    """Plain narrow slit in a round wall."""
    c, s = math.cos(R(ang)), math.sin(R(ang)); p = lambda u, o, v: (cx + c * (r + o) - s * u, cy + s * (r + o) + c * u, z + v); B.prism(S, p, [(-w, 0), (w, 0), (w, h), (-w, h)], -.05, .012, [PIT])


def spiked(J, w, h, s):
    """Leaf of thick planks under bands of iron, with four rows of long spikes."""
    n = 4; steel = mat('#8f929b', .4, .6)
    for k in range(n): box(w / n * .95, .09, h - .015 * (k % 2), ((k + .5) * w / n, 0, h / 2), mat(('#4c3524', '#432e20', '#553c28')[k % 3], .8, noise=.32, scale=12, grain=(3, 3, .5)), J)
    for f in (-1, 1):
        for z in (.10, h * .36, h * .62, h * .88): box(w * .98, .02, .06, (w / 2, f * .052, z), IRON(), J)
        for i, z in enumerate((h * .23, h * .49, h * .75)):
            for k in range(3 + i % 2): x = (k + .5) * w / (3 + i % 2); ball(.036, IRON(), J, (x, f * .05, z), (1, .5, 1), seg=8); rod((x, f * .05, z), (x, f * .22, z + .012), .026, steel, J, r2=.003, seg=7)
    tube([(w - .12 + .05 * math.cos(g), -.085, h * .42 + .06 * math.sin(g)) for g in np.linspace(0, PI2, 13)[:-1]], .013, IRON(), J, 6, True)      # a ring to pull it by


E5 = .68      # how much higher the way through is than it was: four courses (26 December: all walls and gates a little bigger)


def gate5(open_):
    S = Stone(); U = E5; T, TW = 1.68 + U, 1.82 + U; X, cy = 1.46, -.10; r = lambda z: .475 + .085 * max(0, 1 - z / .85) ** 1.3 - .012 * z
    for s in (-1, 1):
        x = s * X; box(.84, .46, TW - .02, (x, .17, TW / 2), mat(PIT, 1)); S.wall(x, .20, .48, .24, 0, TW, STONE, .17, .31, 'ENW')      # square behind the round front
        B.drum(S, x, cy, r, 0, TW, .17, STONE, foot=2, bl=.30)
        for z, h in ((1.28 + U, .05), (TW - .07, .06)): B.hoop(S, x, cy, z, r(z), h, RIM, o=.028)
        for a, z in ((-90, .74 + U / 2), (-28, .74 + U / 2), (-60, 1.42 + U)): slit(S, x, cy, r(z + .13), a, z, h=.26 if z < 1 else .18)
        B.slab(S, x, cy, [(TW, .47), (TW + .03, .52), (TW + .06, .52)], STONE, 12); S.add(x, .24, TW + .03, .98, .46, .06, STONE); B.slab(S, x, cy, [(TW + .04, .46), (TW + .075, .46)], LOW, 12); T3.flat(S, x - .42, x + .42, -.02, .40, TW + .07, LOW, .22)
        for i in range(6): g0, g1 = R(180 + 30 * i), R(210 + 30 * i); merlons(S, (x + .465 * math.cos(g0), cy + .465 * math.sin(g0)), (x + .465 * math.cos(g1), cy + .465 * math.sin(g1)), TW + .06, w=9)
        merlons(S, (x + .465, cy), (x + .465, .44), TW + .06); merlons(S, (x + .465, .42), (x - .465, .42), TW + .06); merlons(S, (x - .465, .44), (x - .465, cy), TW + .06)
    # the arch: a deep plain frame, a second arch set back in it, corbels under the parapet
    front, back = P3('S', 0, -.26), (lambda u, o, v: (-u, .40 + o, v))
    B.arch(S, front, 0, 0, .70, .56 + U, 1.42 + U, -1.06, 1.06, T, -.14, 0, STONE, None, r=.03); B.arch(S, back, 0, 0, .70, .56 + U, 1.42 + U, -1.06, 1.06, T, -.14, 0, STONE, None)
    C = B.curve_of(.70, .56 + U, 1.42 + U, 0, n=16); jn = round((.56 + U) / .28); E = [*[(-.70, (.56 + U) * i / jn) for i in range(jn)], *C, *[(.70, (.56 + U) * i / jn) for i in range(jn - 1, -1, -1)]]
    for a, b in zip(E, E[1:]):      # the ring of cut stones round it
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; g = .003; q = .115; dx, dy = (b[0] - a[0]) / L * g, (b[1] - a[1]) / L * g
        B.prism(S, front, [(a[0] + dx, a[1] + dy), (b[0] - dx, b[1] - dy), (b[0] - dx + nx * q, b[1] - dy + ny * q), (a[0] + dx + nx * q, a[1] + dy + ny * q)], -.05, .030, RIM)
    for b in (-1, 1): box(.24, .56, 1.30 + U, (b * .85, .07, .65 + U / 2), mat('#2c2a28', 1))
    m = len(C); mesh([(a, y, b + .01) for y in (-.16, .30) for a, b in C], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], mat('#2c2a28', 1), smooth=False)
    S.course(0, .07, 1.04, .35, [(0, T), (.05, T + .02), (.05, T + .07), (0, T + .08)], RIM, .32); T3.flat(S, -1.0, 1.0, -.24, .38, T + .09, LOW, .26)
    merlons(S, (-1.0, -.27), (1.0, -.27), T + .09); merlons(S, (1.0, .40), (-1.0, .40), T + .09)
    S.done()
    for s in (-1, 1): W.leaf(.70, 1.36 + U, spiked, open_, s, .0, .70)


THINGS = {}
for op in (False, True):
    for way in 'xy': THINGS['gate_%s%s_a5' % (way, '_open' if op else '')] = dict(fn=(lambda op=op: gate5(op)) if way == 'x' else W.mirrored(lambda op=op: gate5(op)), **{**B.GATE, 'colours': 80})
calm, beside = B.calm, B.beside      # hurt.py asks for them
if __name__ == '__main__':
    kit.render_layers = calm(kit.render_layers)
    if WHAT.startswith('gate_y'): kit.render_layers = beside(kit.render_layers)
    run(THINGS)
