"""Age 4, the great courts (1200-1707): the buildings of war in red sandstone with white marble. See kit.py for how to run; the names end in _a4.

    python3 tools/blender/age4_war.py <outdir> <name>     (FALL=1: the collapse; wall_a4 without FALL: all 16 joinings on one sheet)

After forts and palaces, not after houses of prayer: the round bastions and spiked doors of Golconda and Daulatabad, the gates of Purana Qila with
their two half-round towers and marble inlay, the domed elephant stables of Vijayanagara. Sources and guesses are listed in docs/eras.md."""
from kit import *
import kit, bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3, age4 as T4, walls as W
from bld_hall import finial, bud, PI2
from age3 import P3, Stone

RED, MARB, ROSE, CREAM, GREY = T4.RED, T4.MARB, T4.ROSE, T4.CREAM, T4.GREY
DEEP = ['#80463a', '#763f34', '#8a4e41']                            # red stone in recesses, and the foot courses
IRON = lambda: mat('#4b4a50', .45, .55)
WOODD = ['#5a3425', '#63392a', '#512e20']
DARK, GOLD = H.DARK, H.GOLD


# ------------------------------------------------------------------ cut stone
def prism(S, p, poly, o0, o1, cols, k=1.): T4.prism(S, p, o0, o1, poly, cols, k)


def curve_of(w, hs, ha, cusps=0, deep=.0, n=36):
    """Outline of a pointed four-centred arch from left foot to right: half width w, springing at hs, top at ha. cusps: how many small lobes cut into it."""
    P = []
    for k in range(n + 1):
        t = k / n; a = 1 - abs(2 * t - 1); x = w * (1 - a ** 1.75); y = hs + (ha - hs) * (math.sin(a * math.pi / 2) ** .92 * .90 + .10 * a ** 5); P.append([-x if t < .5 else x, y])
    if cusps:
        Q = []
        for k, (x, y) in enumerate(P):
            a, b = P[max(0, k - 1)], P[min(n, k + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; q = deep * (1 - abs(math.sin(math.pi * cusps * k / n))); Q.append([x + (b[1] - a[1]) / L * q, y - (b[0] - a[0]) / L * q])
        P = Q
    return P


def arch(S, p, u0, z0, w, hs, ha, X0, X1, top, o0=-.06, o1=.0, cols=RED, rim=MARB, cusps=0, deep=.03, r=.026, bl=.27, bh=.15, jamb=True, frame=True, back=None):
    """Wall with an arched opening: stones are cut to the curve, so that they fall one by one. u0: middle of the arch; the wall runs from X0 to X1 (both from u0) and up to top.
    rim: marble roll along the edge. back: depth of a dark sheet that closes the opening, or None to leave it open."""
    C = curve_of(w, hs, ha, cusps, deep); xs = [x for x, _ in C]; f = lambda u: float(np.interp(u, *zip(*sorted((a, b) for a, b in C)))) if abs(u) < w - 1e-4 else 0.
    q = lambda u, o, v: p(u0 + u, o, z0 + v); lo = hs * .8; c = max(1, round((top - lo) / bh)); h = (top - lo) / c; m = max(2, round(2 * w / bl))
    for j in range(c):      # stones over the arch, laid in courses and cut to the curve
        v0, v1 = lo + j * h, lo + (j + 1) * h; e = [-w + 2 * w * max(0, min(m, i - .5 * (j % 2))) / m for i in range(m + 1 + j % 2)]
        for a, b in zip(e, e[1:]):
            us = [a + (b - a) * i / 8 for i in range(9)]; run_ = []
            for u in us + [None]:
                g = max(v0, f(max(-w + 2e-3, min(w - 2e-3, u)))) if u is not None else 9
                if g < v1 - .012: run_.append((u, g))
                else:
                    if len(run_) > 1: k0, k1 = run_[0][0], run_[-1][0]; prism(S, q, [(x + (.004 if x == k0 else -.004 if x == k1 else 0), y) for x, y in run_] + [(k1 - .004, v1 - .008), (k0 + .004, v1 - .008)], o0, o1, cols)
                    run_ = []
    if jamb:
        for a, b in ((X0, -w), (w, X1)):
            if b - a < .02: continue
            c = max(1, round(top / bh)); h = top / c; m2 = max(1, round((b - a) / .26))
            for j in range(c):
                e = [a + (b - a) * max(0, min(m2, i - .5 * (j % 2))) / m2 for i in range(m2 + 1 + j % 2)]
                for g, d in zip(e, e[1:]):
                    if d - g > .02: prism(S, q, [(g + .004, j * h), (d - .004, j * h), (d - .004, j * h + h - .008), (g + .004, j * h + h - .008)], o0, o1, cols)
    if rim:
        E = [(-w, 0)] * (1 if jamb else 0) + [tuple(c) for c in C] + [(w, 0)] * (1 if jamb else 0)
        for a, b in zip(E, E[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); g = max(1, round(L / .22))
            for i in range(g): S.rod(q(a[0] + (b[0] - a[0]) * i / g, o1 + .004, a[1] + (b[1] - a[1]) * i / g), q(a[0] + (b[0] - a[0]) * (i + 1) / g, o1 + .004, a[1] + (b[1] - a[1]) * (i + 1) / g), r, rim, 6)
    if back is not None: mesh([q(0, back, 0)] + [q(x, back, y) for x, y in [(-w, 0), *C, (w, 0)]], [(0, i + 1, i + 2) for i in range(len(C) + 1)], DARK(), smooth=False)


def inlay(S, p, u0, u1, v0, v1, o=.004, t=.022, cols=MARB, base=True):
    """Thin marble frame let into a wall."""
    for a, b, c, d in ((u0, v1, u1, v1), (u0, v0, u0, v1), (u1, v0, u1, v1), (u0, v0, u1, v0))[:4 if base else 3]:
        n = max(1, round(math.hypot(c - a, d - b) / .3))
        for i in range(n):
            x0, y0, x1, y1 = (a + (c - a) * i / n, b + (d - b) * i / n, a + (c - a) * (i + 1) / n, b + (d - b) * (i + 1) / n)
            prism(S, p, [(x0 - t / 2, y0 - t / 2), (x1 + t / 2, y0 - t / 2), (x1 + t / 2, y1 + t / 2), (x0 - t / 2, y1 + t / 2)], -.01, o, cols)


def rosette(S, p, u, v, r=.06, o=.0, cols=MARB):
    """Round flower boss in the corner over an arch: a building's ornament, no sign."""
    prism(S, p, [(u + r * (1 + .14 * math.cos(8 * a)) * math.cos(a), v + r * (1 + .14 * math.cos(8 * a)) * math.sin(a)) for a in (PI2 * k / 32 for k in range(32))], o - .01, o + .022, cols)
    prism(S, p, [(u + r * .45 * math.cos(PI2 * k / 10), v + r * .45 * math.sin(PI2 * k / 10)) for k in range(10)], o, o + .040, RED)


MERL = [(-.5, 0), (.5, 0), (.5, .42), (.47, .60), (.36, .76), (.20, .88), (.07, .97), (0, 1.10), (-.07, .97), (-.20, .88), (-.36, .76), (-.47, .60), (-.5, .42)]      # pointed battlement


def kangura(S, a, b, z, w=.25, h=.32, t=.12, cols=RED, slit=True, edge=None, only=None):
    """A row of pointed battlements from a to b, seen from outside on the right hand of the way: broad pointed stones, each with a loophole."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, round(L / w)); d = (b - a) / L; o = Vector((d.y, -d.x)); ww = L / n * .93
    for k in range(n):
        if only and k not in only(n): continue
        c = a + d * (k + .5) * L / n; p = lambda u, q, v, c=c: (c.x + d.x * u + o.x * q, c.y + d.y * u + o.y * q, z + v); prism(S, p, [(u * ww, v * h) for u, v in MERL], -t / 2, t / 2, cols)
        if edge: prism(S, p, [(u * ww * .74, .05 * h + v * h * .74) for u, v in MERL], t / 2 - .02, t / 2 + .010, edge); prism(S, p, [(u * ww * .54, .10 * h + v * h * .56) for u, v in MERL], t / 2 - .02, t / 2 + .016, cols, .92)
        if slit: prism(S, p, [(-.028, .14 * h), (.028, .14 * h), (.028, .52 * h), (0, .60 * h), (-.028, .52 * h)], t / 2 - .02, t / 2 + .018, ['#2a1510'])


def roundmerl(S, cx, cy, r, z, n, h=.32, t=.10, cols=RED, a0=0., a1=360., **k):
    """Pointed battlements on a round tower."""
    for i in range(n):
        g0, g1 = R(a0 + (a1 - a0) * i / n), R(a0 + (a1 - a0) * (i + 1) / n); P = [(cx + r * math.cos(g), cy + r * math.sin(g)) for g in (g0, g1)]; kangura(S, *P, z, w=9, h=h, t=t, cols=cols, **k)


# ------------------------------------------------------------------ wall and gates
def curtain4(S, p, q, out, G, bh=.17, bl=.32, foot=.07):
    """One stretch of outer face from p to q: big red ashlar on a spreading foot of darker stone."""
    p, q, o = Vector(p), Vector(q), Vector(out); n = max(1, round(G / bh)); h = G / n; L = (q - p).length; an = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); d = (q - p) / L; m = max(1, round(L / bl)); w = L / m
    for c in range(n):
        lean = foot * max(0, 1 - c / 2.5) ** 1.4
        for k in range(m + c % 2):
            lo, hi = max(0, (k - .5 * (c % 2)) * w), min(L, (k + 1 - .5 * (c % 2)) * w); lo, hi = lo + (.005 if lo else -.012), hi - (.005 if hi < L - 1e-6 else -.012); t = (lo + hi) / 2; e = p + d * t + o * (lean - .05); S.add(e.x, e.y, (c + .5) * h, hi - lo, .13 + rnd.uniform(-.008, .008), h - .009, DEEP if c == 0 else RED, an)


G4, E4 = 1.30, .64      # the wall walk (was 1.04), and how much higher the way through the gate is than it was (26 December: all walls a little bigger)


def wall4(mask):
    """Curtain of red sandstone: a spreading foot, a string course of white marble, pointed battlements with loopholes round the wall walk."""
    S = Stone(); a, G = .43, G4; J = {b: bool(mask & b) for b in (1, 2, 4, 8)}; x0, x1, y0, y1 = (-.5 if J[1] else -a), (.5 if J[2] else a), (-.5 if J[8] else -a), (.5 if J[4] else a); dark = mat('#6b3626', 1)
    box(x1 - x0 - .06, 2 * a - .06, G - .02, ((x0 + x1) / 2, 0, G / 2), dark); box(2 * a - .06, y1 - y0 - .06, G - .06, (0, (y0 + y1) / 2, G / 2 - .02), dark)      # never at the same height: two faces in one plane come out black
    ends = {(1, 0): 2, (-1, 0): 1, (0, 1): 4, (0, -1): 8}
    for bit, out, along in ((8, (0, -1), (1, 0)), (2, (1, 0), (0, 1)), (4, (0, 1), (-1, 0)), (1, (-1, 0), (0, -1))):
        if J[bit]: continue
        o, l = Vector(out), Vector(along); lo = .5 if J[ends[(-along[0], -along[1])]] else a; hi = .5 if J[ends[along]] else a; p, q = o * a - l * lo, o * a + l * hi; curtain4(S, p, q, out, G); m = max(1, round((lo + hi) / .25)); d = (q - p) / m
        for z, r, c, e in ((G - .20, .030, MARB, .034), (G + .01, .040, RED, .024)):
            for i in range(m): u, v = p + d * i + o * e, p + d * (i + 1) + o * e - d * .02; S.rod((*u, z), (*v, z), r, c, 8)
        kangura(S, p - o * .055, q - o * .055, G + .03, .25, .33, .13)
    T3.flat(S, x0 + .02, x1 - .02, -a + .05, a - .05, G + .01, DEEP, .25)
    if J[4] or J[8]: T3.flat(S, -a + .05, a - .05, y0 + .02, y1 - .02, G + .012, DEEP, .25)
    S.done()


def drum(S, cx, cy, r, z0, z1, bh=.16, cols=RED, foot=2, bl=.27):
    """Round tower of big stones; r(z) is its radius."""
    n = round((z1 - z0) / bh); h = (z1 - z0) / n; loft([(z0, r(z0) - .09, r(z0) - .09), (z1 - .01, r(z1) - .09, r(z1) - .09)], mat('#6b3626', 1), None, (cx, cy, 0), seg=20, sub=3)      # 82 points: rise.py knows it as the core of a wall by that
    for c in range(n):
        z = z0 + c * h; m = round(PI2 * r(z0 + .5) / bl); 
        for i in range(m):
            g0, g1 = PI2 * (i + .5 * (c % 2) + .02) / m, PI2 * (i + .5 * (c % 2) + .98) / m; g = (g0 + g1) / 2
            q, col = len(S.v), S.col(DEEP if c < foot else cols); r0, r1 = r(z), r(z + h); S.v += [(cx + (s - e) * math.cos(a), cy + (s - e) * math.sin(a), zz) for e in (0, .10) for s, zz in ((r0, z), (r1, z + h - .008)) for a in (g0, g, g1)]; S.c += [col] * 12
            S.f += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4), (q + 3, q + 4, q + 10, q + 9), (q + 4, q + 5, q + 11, q + 10), (q, q + 3, q + 9, q + 6), (q + 2, q + 8, q + 11, q + 5), (q, q + 6, q + 7, q + 1), (q + 1, q + 7, q + 8, q + 2)]


def hoop(S, cx, cy, z, r, h, cols=MARB, seg=24, o=.02):
    """Raised band round a tower, in pieces."""
    for i in range(seg // 2):
        k, c = len(S.v), S.col(cols); A_ = [PI2 * (2 * i + j) / seg for j in range(3)]; S.v += [(cx + q * math.cos(a), cy + q * math.sin(a), zz) for q, zz in ((r - .05, z), (r + o, z), (r + o, z + h), (r - .05, z + h)) for a in A_]; S.c += [c] * 12
        S.f += [(k + 3 * a + b, k + 3 * a + b + 1, k + 3 * a + b + 4, k + 3 * a + b + 3) for a in range(3) for b in range(2)]


def slab(S, x, y, prof, cols, n=8, k=1.):
    """Round or eight-sided floor or step cut like a cake, so that it falls in pieces. prof: (z, r) from the bottom up."""
    for i in range(n):
        a = [PI2 * (i + j) / n + math.pi / n for j in (0, .5, 1)] if n > 8 else [PI2 * (i + j) / n + math.pi / n for j in (0, 1)]; m = len(a); q, c = len(S.v), [v * k for v in S.col(cols)]; L = len(prof)
        S.v += [(x + r * math.cos(b), y + r * math.sin(b), z) for z, r in prof for b in a] + [(x, y, prof[0][0]), (x, y, prof[-1][0])]; S.c += [c] * (L * m + 2); e0, e1 = q + L * m, q + L * m + 1
        S.f += [(q + j * m + b, q + j * m + b + 1, q + j * m + m + b + 1, q + j * m + m + b) for j in range(L - 1) for b in range(m - 1)] + [(e1, *(q + (L - 1) * m + b for b in range(m))), (e0, *[q + b for b in range(m)][::-1]), (e0, *[q + j * m for j in range(L)], e1), (e1, *[q + j * m + m - 1 for j in range(L)][::-1], e0)]


def niche(S, cx, cy, r, ang, z, w=.11, h=.40, cols=MARB, dark=True):
    """Pointed blind window or gun loop on a round tower, in a marble edge."""
    c, s = math.cos(R(ang)), math.sin(R(ang)); p = lambda u, o, v: (cx + c * (r + o) - s * u, cy + s * (r + o) + c * u, z + v); out = [(-w, 0), (w, 0), (w, h * .62), (w * .7, h * .82), (0, h), (-w * .7, h * .82), (-w, h * .62)]
    prism(S, p, out, -.04, .022, cols); prism(S, p, [(u * .66, .035 + v * .86) for u, v in out], -.03, .030, ['#2a1510'] if dark else RED)


def spiked_leaf(J, w, h, s):
    """Leaf of heavy planks plated with iron, set with rows of long spikes at the height of an elephant's brow."""
    n = 5; wm = lambda k: mat(WOODD[k % 3], .75, noise=.3, scale=12, grain=(3, 3, .5)); steel = mat('#c9ccd2', .35, .55)
    for k in range(n): box(w / n * .95, .08, h - .02 * (k % 2), ((k + .5) * w / n, 0, h / 2), wm(k), J)
    for f in (-1, 1):
        for z in (.10, h * .34, h * .60, h * .86): box(w * .98, .02, .07, (w / 2, f * .048, z), IRON(), J)
        for i, z in enumerate((h * .22, h * .47, h * .73)):
            for k in range(4): x = (k + .5 + .25 * (i % 2) - .12) * w / 4; ball(.040, IRON(), J, (x, f * .045, z), (1, .5, 1), seg=8); rod((x, f * .045, z), (x, f * .20, z + .01), .024, steel, J, r2=.003, seg=7)
    ball(.05, GOLD(), J, (w - .10, -.07, h * .40), seg=8); ball(.05, GOLD(), J, (w - .10, .07, h * .40), seg=8)


def gate4(open_):
    """Fort gate: two half-round towers under domed kiosks, a tall pointed arch framed in marble between them, doors set with spikes against elephants."""
    S = Stone(); E = E4; T, TW = 1.92 + E, 1.74 + E; cy = -.06; r = lambda z: .47 - .035 * min(1, z / .5) ** .7 - .012 * z
    for s in (-1, 1):
        x = s * 1.5; box(.80, .44, TW - .02, (x, .20, TW / 2), mat('#6b3626', 1))       # square body behind the round front
        S.wall(x, .22, .46, .22, 0, TW, RED, .16, .30, 'ENW')
        drum(S, x, cy, r, 0, TW, .16)
        for z, h_, c in ((.32, .05, MARB), (1.00, .045, MARB), (1.12 + E, .045, MARB), (1.40 + E, .045, MARB)): hoop(S, x, cy, z, r(z), h_, c)
        for a in (-90, -38): niche(S, x, cy, r(1.37), a, 1.18, .085, .40)
        for k in range(12): g = -180 + k * 30; rosette(S, lambda u, o, v, g=g: (x + (r(1.28 + E) + o) * math.cos(R(g)) - u * math.sin(R(g)), cy + (r(1.28 + E) + o) * math.sin(R(g)) + u * math.cos(R(g)), v), 0, 1.285 + E, .045)
        for k in range(18): g = PI2 * k / 18; S.add(x + (r(TW) + .02) * math.cos(g), cy + (r(TW) + .02) * math.sin(g), TW - .06, .13, .06, .12, RED, math.degrees(g))
        slab(S, x, cy, [(TW, .50), (TW + .03, .53), (TW + .07, .53)], RED, 12, 1.05); S.add(x, .24, TW + .035, .96, .44, .07, RED); slab(S, x, cy, [(TW + .05, .48), (TW + .085, .48)], DEEP, 12)
        roundmerl(S, x, cy, .475, TW + .07, 8, .30, .09, a0=180, a1=360); kangura(S, (x + .45, cy), (x + .45, .44), TW + .07, .25, .30, .09); kangura(S, (x + .45, .43), (x - .45, .43), TW + .07, .23, .30, .09); kangura(S, (x - .45, .44), (x - .45, cy), TW + .07, .25, .30, .09)
        slab(S, x, .02, [(TW + .08, .36), (TW + .28, .35), (TW + .30, .37), (TW + .33, .37)], RED); T4.chhatri(S, x, .02, TW + .31, .27, .44, .32, n=8, pr=.032, base=False)
    # the arch: a tall frame standing a little higher than the curtain, marble lines round it, flower bosses in the corners
    for y, sd in ((-.30, 'S'), (.40, 'N')):
        p = P3('S', 0, y) if sd == 'S' else (lambda u, o, v: (-u, .40 + o, v)); arch(S, p, 0, 0, .84, .92 + E, 1.54 + E, -1.06, 1.06, 1.86 + E, -.14, 0, RED, MARB, cusps=9 if sd == 'S' else 0, deep=.035, r=.030)
    p = P3('S', 0, -.30); inlay(S, p, -.96, .96, .02, 1.72 + E, .008, .035, base=False); [rosette(S, p, q * .74, 1.50 + E, .085) for q in (-1, 1)]
    for b in (-1, 1): box(.10, .60, 1.50 + E, (b * .95, .05, .75 + E / 2), mat('#7a3f2e', 1))
    C = curve_of(.84, .92 + E, 1.54 + E, 0); m = len(C); mesh([(a, y, b + .01) for y in (-.18, .30) for a, b in C], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], mat('#7a3f2e', 1), smooth=False)
    # over the arch: a row of windows behind a balcony, battlements, three small kiosks
    z = 1.86 + E; S.course(0, .05, 1.06, .37, [(0, z), (.05, z + .02), (.05, z + .06), (0, z + .08)], MARB, .30); S.add(0, .05, z + .06, 2.06, .70, .08, DEEP); z += .10
    kangura(S, (-1.03, -.30), (1.03, -.30), z, .23, .30, .09, edge=MARB, slit=False); kangura(S, (1.03, .38), (-1.03, .38), z, .23, .30, .09)
    S.wall(0, .08, .80, .20, z, z + .34, RED, .12, .26, 'SEWN')
    T4.chhajja(S, 0, .08, .80, .20, z + .38, .12, .05, br=0); S.add(0, .08, z + .38, 1.60, .40, .07, DEEP)
    for u, a, b in ((-.54, .15, .20), (0, .18, .25), (.54, .15, .20)): T4.chhatri(S, u, .08, z + .41, a, .32 + .08 * (u == 0), b, n=4, pr=.024, base=False)
    for s in (-1, 1): H.cloth(s * 1.5, cy - .53, 1.36 + E, .32, .92, tail=.18); leaf(s, open_)
    S.done()


def leaf(s, open_): return W.leaf(.84, 1.50 + E4, spiked_leaf, open_, s, -.02, .84)


# ------------------------------------------------------------------ things that tell the trade
def bollard(S, x, y, h=.42, r=.085, cap=MARB):
    """Yard post: eight-sided red shaft, ring and bud of marble."""
    S.lathe(x, y, .03, [(0, r * 1.25), (.05, r * 1.25), (.06, r), (h - .10, r * .92)], RED, 8); S.lathe(x, y, h - .07, [(0, r * 1.2), (.03, r * 1.25), (.05, r * .7), (.09, r * 1.0), (.14, r * .75), (.20, .006)], cap, 10)


def posts(S, P, z=.24, h=.42, gaps=()):
    """Posts with a red rail between them."""
    for q in P: bollard(S, *q, h)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if i not in gaps: S.rod((*a, z), (*b, z), .034, ROSE, 8)


def cheek(S, x, y0, y1, z0, z1, w=.12, faces='SEW'): S.wall(x, (y0 + y1) / 2, w / 2, (y1 - y0) / 2, z0, z1, RED, .15, .28, faces)


def portal(S, y, W, z0, w, hs, ha, top, depth, cusps=9, seats=True):
    """Tall framed gateway of the age standing out of a long front: deep arch, marble lines, flower bosses, battlements. y: its front, W: half width. Returns the height of its roof."""
    p = T4.P4('S', 0, y); arch(S, p, 0, z0, w, hs - z0, ha - z0, -W, W, top - z0, -.12, 0, RED, MARB, cusps=cusps, deep=.03, r=.024)
    for q in (-1, 1): cheek(S, q * (W - .05), y + .02, y + depth, z0, top, .10, 'EW'); rosette(S, p, q * (W - .17), top - .24, .06)
    inlay(S, p, -W + .05, W - .05, z0 + .02, top - .07, .006, .026, base=False); box(2 * W - .16, .04, top - z0 - .04, (0, y + depth - .06, (z0 + top) / 2), mat('#8a5040', 1, noise=.1)); box(2 * W - .1, depth - .1, .05, (0, y + depth / 2, top - .05), mat('#5b2f24', 1))
    S.course(0, y + depth / 2, W, depth / 2, [(0, top), (.04, top + .02), (.04, top + .055), (0, top + .07)], MARB, .3); S.add(0, y + depth / 2, top + .05, 2 * W, depth, .04, ROSE); z = top + .07
    T4.merlons(S, (-W, y + .04), (W, y + .04), z, foot=None, w=.19, h=.24); T4.merlons(S, (W - .04, y), (W - .04, y + depth), z, foot=None, w=.19, h=.24); T4.merlons(S, (-W + .04, y + depth), (-W + .04, y), z, foot=None, w=.19, h=.24, mark=None); return z


def matchlock(x, y, z, L, J=None, lean=(0, .16)):
    """Long matchlock standing on its butt: dark curved stock, iron barrel, brass bands."""
    a = Vector((x, y, z)); d = Vector((lean[0], lean[1], (L * L - lean[0] ** 2 - lean[1] ** 2) ** .5)) / L; st = mat('#5a2f1c', .55, noise=.15, scale=14); f = Vector((0, -1, 0)); at = lambda q, o=0.: a + d * q * L + f * o
    tube([at(0, .015), at(.10, .012), at(.22, .0), at(.34, .0)], [.050, .042, .026, .027], st, J, seg=7); rod(at(.34), at(.84), .024, st, J, seg=7); rod(at(.26, .020), at(1.0, .020), .019, mat('#5f646d', .35, .6), J, seg=8); rod(at(.985, .020), at(1.01, .020), .026, mat('#5f646d', .35, .6), J, seg=8)
    for q in (.40, .58, .76): rod(at(q - .012, .008), at(q + .012, .008), .036, GOLD(), J, seg=8)
    tube([at(.27, .045), at(.31, .075), at(.35, .055)], .009, GOLD(), J, seg=5); ball(.012, mat('#ff9a3c', .5), J, at(.355, .055), seg=6)


def gunrack(x, y, rot=0, n=6, L=1.12):
    J = M.turned((x, y, 0), (0, 0, rot)); w = n * .15 + .08; M.trestle(w, .74, J, (.20, .64)); [matchlock((k - (n - 1) / 2) * .15, -.17, .02, L, J, (0, .20)) for k in range(n)]


def keg(x, y, s=1., z=.03):
    """Powder keg with copper hoops."""
    loft([(0, .10, .10), (.10, .125, .125), (.24, .10, .10)], mat('#7a4a2a', .8, noise=.25, scale=16, grain=(4, 4, .5)), None, (x, y, z), seg=14, sub=4).scale = (s, s, s)
    for q, r in ((.03, .110), (.09, .126), (.15, .126), (.21, .110)): tube(ringpts(r * s, r * s, z + q * s, n=16, cx=x, cy=y), .010, mat('#c07a3c', .4, .6), closed=True)
    ball(.095 * s, mat('#4e2f1c', .9), None, (x, y, z + .235 * s), (1, 1, .12), seg=12)


def board(x, y, r=.34, h=.66, rot=0, holes=5):
    """Painted plank target for the guns: white with black rings and a dark centre, splintered by balls, on a stout frame."""
    J = M.turned((x, y, 0), (0, 0, rot)); wd = M.wood
    for s in (-1, 1): rod((s * r * .82, .02, 0), (s * r * .82, .02, h + r + .10), .036, wd(1), J, seg=8); rod((s * r * .82, .42, 0), (s * r * .82, .04, h + .10), .026, wd(), J, seg=7)
    for z in (h - r * .5, h + r * .5): rod((-r * .95, .035, z), (r * .95, .035, z), .028, wd(2), J, seg=7)
    D_ = M.turned((0, -.03, h), (90, 0, 0), J)
    for q, c, z in ((1., '#6b4428', 0), (.94, '#f4ecda', .018), (.74, '#2e2622', .024), (.60, '#f4ecda', .030), (.42, '#2e2622', .036), (.27, '#f0c23e', .042)): loft([(z - .03, r * q, r * q), (z, r * q, r * q)], mat(c, .85), D_, seg=32, sub=1)
    for k in range(holes): a, q = k * 2.4 + 1, r * (.15 + .14 * k); ball(.022, mat('#140d09', 1), D_, (q * math.cos(a), q * math.sin(a), .040), (1, 1, .5), seg=7)


def drums(x, y, rot=0):
    """Pair of great kettle drums on a stand, which called the guard."""
    J = M.turned((x, y, .03), (0, 0, rot)); br = mat('#c98a3a', .35, .6)
    for q, r in ((-.17, .16), (.15, .13)):
        loft([(0, r * .25, r * .25), (.05, r * .7, r * .7), (.13, r * .98, r * .98), (.22, r, r)], br, J, (q, 0, .08), seg=18, sub=3); loft([(0, r * 1.03, r * 1.03), (.03, r * 1.03, r * 1.03)], mat('#f3e4c4', .8), J, (q, 0, .285), seg=18, sub=1); tube(ringpts(r * 1.04, r * 1.04, .285, n=18, cx=q), .014, mat(TEAM, .8), J, closed=True)
        for k in range(3): a = PI2 * k / 3 + .5; rod((q + r * .9 * math.cos(a), r * .9 * math.sin(a), 0), (q + r * .6 * math.cos(a), r * .6 * math.sin(a), .14), .018, M.wood(2), J, seg=6)


def saddle(x, y, rot=0):
    """Saddle and saddle cloth over a trestle."""
    J = M.turned((x, y, 0), (0, 0, rot)); [rod((s * .20, q * .15, 0), (s * .18, 0, .46), .022, M.wood(1), J, seg=7) for s in (-1, 1) for q in (-1, 1)]; rod((-.28, 0, .46), (.28, 0, .46), .040, M.wood(2), J, seg=8)
    mesh([(a, .30 * math.sin(b), .50 - .34 * (1 - math.cos(b))) for a in (-.22, .22) for b in (R(-88 + 176 * k / 10) for k in range(11))], [(k, k + 1, k + 12, k + 11) for k in range(10)], mat(TEAM, .8), J); ball(.15, mat('#8a4322', .5), J, (0, 0, .50), (1.0, .72, .42), seg=12); [ball(.045, GOLD(), J, (q * .14, 0, .57), seg=8) for q in (-1, 1)]


def howdah(x, y, rot=0, s=1.):
    """Riding seat for an elephant, waiting on a trestle: padded cloth, railing, gilded posts."""
    J = M.turned((x, y, .03), (0, 0, rot)); J.scale = (s,) * 3; g, wd = GOLD(), mat('#8a4a28', .6)
    for a in (-.26, .26):
        for b in (-.18, .18): rod((a, b, 0), (a * .85, b * .8, .30), .024, M.wood(2), J, seg=7)
    box(.66, .50, .07, (0, 0, .32), mat(TEAM, .8), J)
    for a, b, sx, sy in ((0, -.255, .60, .02), (.335, 0, .02, .46)): box(sx, sy, .17, (a, b, .25), mat(TEAM, .8), J)
    box(.56, .42, .05, (0, 0, .38), wd, J)
    for a, b, sx, sy in ((0, -.20, .54, .03), (0, .20, .54, .03), (.265, 0, .03, .42), (-.265, 0, .03, .42)): box(sx, sy, .14, (a, b, .47), wd, J); box(sx + .02, sy + .02, .025, (a, b, .55), g, J)
    for a in (-.265, .265):
        for b in (-.20, .20): ball(.035, g, J, (a, b, .59), seg=8)


# ------------------------------------------------------------------ the army
def tower():
    """Round bastion of red sandstone: spreading foot, marble bands, gun loops, a gallery on brackets with pointed battlements, and an eight-sided domed kiosk for the lookout."""
    S = T4.yard(.88, .88); T = 2.46; r = lambda z: .625 + .185 * max(0, 1 - z / 1.5) ** 1.5; drum(S, 0, 0, r, .05, T, .165, foot=3, bl=.29); hoop(S, 0, 0, .04, .80, .10, GREY, 28)
    for z, h, o in ((.60, .05, .025), (1.38, .04, .02), (1.64, .04, .02)): hoop(S, 0, 0, z, r(z), h, MARB, 28, o)
    for k in range(14): g = PI2 * k / 14; q = r(1.52); rosette(S, lambda u, o, v, g=g: ((q + o) * math.cos(g) - u * math.sin(g), (q + o) * math.sin(g) + u * math.cos(g), v), 0, 1.53, .062)
    p = T4.P4('S', 0, -.86); S.wall(0, -.58, .29, .26, .05, .98, RED, .15, .26, 'EW'); arch(S, p, 0, .05, .18, .54, .80, -.30, .30, .95, -.05, 0, RED, MARB, 5, .02, .018, back=-.012); S.course(0, -.58, .30, .28, [(0, .98), (.05, 1.0), (.05, 1.03), (0, 1.05)], MARB, .3, .3); S.add(0, -.54, 1.03, .56, .44, .03, ROSE)
    for a, z in ((-2, .86), (-46, 1.02), (-90, 1.80), (-45, 1.80), (0, 1.80)): niche(S, 0, 0, r(z + .15), a, z, .085, .32)
    for k in range(26):       # brackets under the gallery
        a = PI2 * k / 26; c, s = math.cos(a), math.sin(a)
        for j, q in enumerate((.65, .70, .75)): S.add(q * c, q * s, T - .24 + j * .08, .14, .07, .075, RED, math.degrees(a))
    slab(S, 0, 0, [(T, .80), (T + .03, .84), (T + .09, .82)], MARB, 16); slab(S, 0, 0, [(T + .06, .77), (T + .10, .77)], ROSE, 14); z = T + .09; roundmerl(S, 0, 0, .775, z, 16, .32, .10, only=None)
    slab(S, 0, 0, [(z, .56), (z + .10, .55), (z + .12, .58), (z + .16, .58)], RED); T4.chhatri(S, 0, 0, z + .16, .40, .62, .34, n=8, pr=.042, base=False)
    g = mat('#b98838', .35, .6)       # a small gun looks out between the battlements
    for a in (-29,): c, s = math.cos(R(a)), math.sin(R(a)); rod((.50 * c, .50 * s, z + .20), (1.02 * c, 1.02 * s, z + .15), .060, g, r2=.046, seg=12); rod((.99 * c, .99 * s, z + .153), (1.05 * c, 1.05 * s, z + .147), .062, g, seg=12); rod((1.045 * c, 1.045 * s, z + .148), (1.056 * c, 1.056 * s, z + .147), .034, DARK(), seg=10)
    H.pennant(-.56, .40, z, z + 1.62, L=.62, h=.30, dx=.71, dy=.70)
    M.shield((-.30, -.83, z + .06), .15); M.shield((.30, -.83, z + .06), .15); H.cloth(-.02, -.90, T - .02, .42, .98, tail=.18); H.cloth(.90, .0, T - .02, .42, .98, 'y', tail=.18)
    for k in range(3): matchlock(.80 - .02 * k, .36 - k * .13, .05, .96, None, (-.12, 0))
    keg(.76, -.62); keg(.60, -.76, .85); D.pot(-.76, -.72, .8, '#a8502c'); S.done()


def barracks():
    """Guard hall: a long arcade under a deep eave, a tall framed portal, roof kiosks, and a drill yard with spears, straw men and the kettle drums of the guard."""
    S = T4.yard(1.45, 1.45); flat = T3.flat; flat(S, -1.42, 1.42, -1.42, .10, .035, GREY, .30); F, G = .30, 1.38; x, y, X, Y = 0, .76, 1.30, .60; T4.mplinth(S, x, y, X, Y, .02, F); T4.mplinth(S, 0, .10, .52, .26, .02, F, faces='SEW')
    S.wall(0, .98, X - .08, .34, F, G, RED, .15, .30, 'SE'); p = T4.P4('S', 0, .64)
    for u in (-1.02, .62, 1.02, -.62): T4.arch(S, p, u, F, .26, .74, .38, .92, d=.05, back='dark' if abs(u) > .8 else 'jali')
    for a, b in ((-1.25, -.50), (.50, 1.25)): T4.arcade(S, (a, .21), (b, .21), 2, F, G, r=.048, d=.10)
    T4.arcade(S, (1.25, .21), (1.25, .64), 1, F, G, r=.048, d=.10, ends=(False, False)); p = T4.P4('E', X - .08, .98); T4.jali(S, p, 0, .86, .34, .46); T4.panel(S, p, 0, .86, .54, .76, mid=False)
    z = T4.chhajja(S, x, y, X, Y - .02, G + .10, .20, .08, br=.29); box(2 * X - .1, 2 * Y - .1, .10, (x, y, G + .05), mat('#5b2f24', 1)); flat(S, -X, X, y - Y, y + Y, z - .01, ROSE, .28); T4.parapet(S, x, y, X - .04, Y - .06, z, h=.20)
    zp = portal(S, -.12, .50, F, .33, 1.02, 1.46, 1.96, .46); T4.arch(S, T4.P4('S', 0, .28), 0, F, .34, .84, d=.03, back='dark'); [H.cloth(q * .125, .20, F + .80, .17, .50, tail=.08) for q in (-1, 1)]
    # the upper room behind the portal, and the kiosks
    S.wall(0, .84, .62, .36, z, z + .56, RED, .14, .28, 'SEW'); p = T4.P4('E', .62, .84); [T4.jali(S, p, u, z + .28, .20, .28) for u in (-.16, .16)]; zz = T4.chhajja(S, 0, .84, .62, .36, z + .62, .14, .06, br=0); S.add(0, .84, zz - .02, 1.24, .72, .05, ROSE); T4.bangla(S, 0, .84, zz - .01, .72, .44, .40, pots=3, ps=.055)
    for a, b in ((-1.04, .44), (1.04, .44), (1.04, 1.12)): T4.chhatri(S, a, b, z, .17, .38, .23, n=4, pr=.028)
    for q in (-1, 1): M.shield((q * .87, .13, 1.20), .125); H.cloth(q * .415, -.16, 1.60, .14, .80, tail=.10)
    # drill yard
    S.course(.78, -.76, .52, .44, [(.05, .03), (.05, .10), (0, .12)], MARB, .28, .10); box(1.02, .86, .04, (.78, -.76, .07), mat('#8a5238', 1, noise=.35, scale=7, bump=.6)); M.spear_rack(-.90, -.62, 0, 7); M.dummy(1.08, -.56, 14); M.dummy(.50, -.90, 8); drums(-.26, -.92, 12)
    J = M.turned((-.86, -1.12, 0), (0, 0, 0)); M.trestle(.74, .40, J, (.34,)); [M.shield((-1.08 + k * .22, -1.21, .28), .115) for k in range(3)]
    posts(S, [(1.38, -.40), (1.38, -1.38), (.46, -1.38)]); posts(S, [(-.46, -1.38), (-1.38, -1.38)]); M.banner(-1.26, -.98, 1.95, .42, .80); S.done()


def archery():
    """Shooting ground for bow and matchlock: a domed arcade for the marksmen, a rack of long guns and one of bows, powder kegs, and three targets before a battlemented wall."""
    S = T4.yard(1.45, 1.45); X0, X1, Y0, Y1, F, G = -1.36, .10, .32, 1.36, .24, 1.26; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2; T4.mplinth(S, cx, cy, X, Y, .02, F, niche=0)
    S.wall(cx, Y1 - .06, X, .08, F, G, RED, .15, .30, 'S'); T4.arcade(S, (X0 + .06, Y0 + .06), (X1 - .06, Y0 + .06), 3, F, G, r=.048, d=.10); T4.arcade(S, (X1 - .06, Y0 + .06), (X1 - .06, Y1 - .04), 2, F, G, r=.048, d=.10, ends=(False, True), rail=.24)
    z = T4.chhajja(S, cx, cy, X, Y, G + .10, .19, .08, br=.27); box(2 * X - .1, 2 * Y - .1, .08, (cx, cy, G + .06), mat('#5b2f24', 1)); T3.flat(S, X0, X1, Y0, Y1, z - .01, ROSE, .28); T4.parapet(S, cx, cy, X - .04, Y - .04, z, h=.19)
    slab(S, cx, cy, [(z, .44), (z + .12, .43), (z + .14, .46), (z + .18, .46)], RED); T4.chhatri(S, cx, cy, z + .18, .31, .46, .34, n=8, pr=.034, base=False); [M.bow(X0 + .30 + k * .22, F + .22, .74, None, Y1 - .18) for k in range(5)]
    # wall that stops the shot
    S.wall(.78, 1.36, .60, .08, .04, 1.02, RED, .15, .30, 'S'); S.wall(1.37, .97, .08, .45, .04, 1.02, RED, .15, .30, 'SEW'); S.course(.78, 1.36, .60, .08, [(.03, 1.02), (.03, 1.07)], MARB, .3); S.course(1.37, .97, .08, .45, [(.03, 1.02), (.03, 1.07)], MARB, .3); kangura(S, (.20, 1.36), (1.29, 1.36), 1.07, .21, .28); kangura(S, (1.37, .52), (1.37, 1.44), 1.07, .21, .28)
    p = T4.P4('E', 1.45, .97); T4.panel(S, p, 0, .56, .62, .62)
    M.target(.54, .98, .36, .66, 0, ((.1, .1, .1, .06), (-.3, -.1, -.05, .1), (.2, -.4, .08, .02), (-.1, .4, .02, .05))); M.target(1.06, .28, .36, .64, 10, ((0, .2, .1, .1), (.3, -.2, .1, 0))); board(.76, -.26, .37, .64, 10)
    # the firing line
    gunrack(-.68, -.50, 0, 6); J = M.turned((-.74, -1.02, 0), (0, 0, 0)); M.trestle(.86, .62, J, (.20, .54)); [M.bow(-.34 + k * .15, .04, .84, J, -.14) for k in range(5)]
    for a, b, s in ((.10, -.40, 1), (.33, -.34, .9), (.22, -.60, .95)): keg(a, b, s)
    S.add(.32, -1.02, .30, .74, .24, .06, ROSE); [S.add(.32 + q * .28, -1.02, .16, .10, .20, .26, RED) for q in (-1, 1)]; [M.sack(.32 + q * .17, -1.02, .33, 8 * q, .62, tone=1) for q in (-1, 1)]; g = joint(None, (.30, -1.04, .45)); g.rotation_euler = (R(-78), 0, R(-6)); matchlock(0, 0, -.45, 1.0, g, (0, 0))
    for q in (.86,): S.lathe(q, -.82, .03, [(0, .10), (.05, .10), (.06, .075), (.26, .095), (.34, .10)], MARB, 12); [rod((q + .04 * math.cos(a), -.82 + .04 * math.sin(a), .3), (q + .07 * math.cos(a), -.82 + .07 * math.sin(a), .62), .012, mat('#f3ead4', .8), seg=5) for a in range(6)]
    posts(S, [(1.38, -.42), (1.38, -1.38), (.46, -1.38)]); posts(S, [(-.46, -1.38), (-1.38, -1.38)]); M.banner(-1.24, -.96, 1.95, .42, .80); [H.cloth(X0 + .06 + (k + .5) * (2 * X - .12) / 3, Y0 - .02, G - .06, .24, .40, tail=.10) for k in (0, 2)]; S.done()


def stable():
    """Royal stables: a row of cusped stalls with horses looking out, deep eave, battlements and kiosks on the roof; before it a marble trough, hay and a saddle."""
    S = T4.yard(1.45, 1.45); X0, X1, Y0, Y1, G = -1.36, 1.32, .20, 1.36, 1.56; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2; n = 4; W_ = 2 * X / n; F = .10; mid = [X0 + (k + .5) * W_ for k in range(n)]
    S.course(cx, cy, X, Y, [(.05, .02), (.05, F - .02), (0, F)], GREY, .36, .12); T3.flat(S, X0, X1, Y0, Y1, F - .02, ROSE, .28); S.wall(cx, Y1 - .06, X, .08, F, G, RED, .15, .32, 'S'); S.wall(X1 - .07, cy, .07, Y, F, G, RED, .15, .32, 'EW'); S.wall(X0 + .05, cy, .05, Y, F, G, RED, .15, .32, 'E')
    p = T4.P4('E', X1, cy); [T4.arch(S, p, u, F + .30, .34, .84, .48, 1.0, d=.04, back='jali') for u in (-.27, .27)]
    T4.arcade(S, (X0, Y0 + .07), (X1, Y0 + .07), n, F, G, r=.075, d=.14, spring=.56)
    for k in range(1, n): S.wall(X0 + k * W_, cy + .10, .05, Y - .14, F, .86, RED, .15, .30, 'SE'); S.add(X0 + k * W_, cy + .10, .88, .14, 2 * Y - .24, .05, MARB)
    for m in mid: S.add(m, Y1 - .26, .44, W_ - .14, .24, .10, MARB)
    nag('#6b3519', mid[0] + .04, Y0 + .16, -100, .88); nag('#e2dad0', mid[2] + .04, Y0 + .12, -98, .87, 6); A.hay(mid[1], Y0 + .62, .24, .30, .66, 420, F); A.hay(mid[3], Y0 + .62, .24, .26, .56, 360, F); H.cloth(X0 + 3 * W_, Y0 - .03, G - .06, .26, .66, tail=.12)
    T4.inlay(S, cx, cy, X, Y, G, .10); z = T4.chhajja(S, cx, cy, X, Y, G + .25, .19, .08, br=.335, bh=.14); box(2 * X - .1, 2 * Y - .1, .20, (cx, cy, G + .11), mat('#5b2f24', 1)); T3.flat(S, X0, X1, Y0, Y1, z - .01, ROSE, .28); T4.parapet(S, cx, cy, X - .04, Y - .04, z, h=.20)
    for a, b in ((X0 + .26, Y0 + .26), (X1 - .26, Y0 + .26), (X1 - .26, Y1 - .26)): T4.chhatri(S, a, b, z, .17, .38, .22, n=4, pr=.028)
    S.wall(cx, cy + .06, .42, .24, z, z + .16, RED, .08, .24, 'SE'); q = [(cx - .38, cy - .14), (cx + .38, cy - .14), (cx + .38, cy + .26), (cx - .38, cy + .26)]; T4.arcade(S, q[0], q[1], 3, z + .16, z + .62, r=.026, d=.05); T4.arcade(S, q[1], q[2], 2, z + .16, z + .62, r=.026, d=.05, ends=(False, True)); T4.arcade(S, q[3], q[0], 2, z + .16, z + .62, r=.026, d=.05, ends=(True, False)); S.add(cx, cy + .06, z + .64, .86, .50, .06, RED); T4.bangla(S, cx, cy + .06, z + .66, .54, .34, .30, pots=3, ps=.045)
    # yard
    S.course(-.62, -.56, .52, .22, [(.03, .02), (.03, .10), (0, .13), (0, .32), (-.015, .335)], MARB, .28, .07); box(.94, .34, .03, (-.62, -.56, .27), mat('#3f8795', .9, noise=.15, scale=9)); T4.panel(S, T4.P4('S', -.62, -.78), 0, .20, .84, .12, RED, .018, mid=False)
    A.hay(.94, -.98, .30, .32, .46, 700); A.litter(-1.0, 1.0, -1.2, 0, 140)
    saddle(.28, -.86, 14)
    posts(S, [(.46, -1.38), (1.38, -1.38), (1.38, -.60), (1.38, .02)]); [bollard(S, u, -.30, .36, .06) for u in (.16, .62)]; [H.ring(u, -.37, .22, .045, .010, GOLD(), 'x') for u in (.16, .62)]
    bollard(S, -1.38, -1.38); D.pot(-1.18, -.24, .9, '#a8502c'); M.banner(-1.20, -1.02, 1.95, .42, .80); S.done()


def nag(col, x, y, turn, k=.88, head=0): T3.nag(col, x, y, turn, k, head)


def elephantpen():
    """Elephant stables after those of Vijayanagara: three chambers in a row with arches as high as a tusker, fluted and plain domes by turns, a pavilion over the middle; in the yard a tank, fodder and a riding seat."""
    S = T4.yard(1.95, 1.95); X, Y0, Y1, G, F = 1.84, .56, 1.84, 2.16, .08; cy, Y = (Y0 + Y1) / 2, (Y1 - Y0) / 2; n = 3; W_ = 2 * X / n; mid = [-X + (k + .5) * W_ for k in range(n)]; box(2 * X, 2 * Y, .05, (0, cy, .04), mat('#8a6a50', 1, noise=.15))
    S.wall(0, Y1 - .06, X, .08, F, G, RED, .17, .36, 'S'); S.wall(X - .09, cy, .09, Y, F, G, RED, .17, .36, 'EW')
    for k in range(n): S.wall(-X + .08 if k == 0 else -X + k * W_, cy + .08, .08, Y - .10, F, G, RED, .17, .36, 'EW')
    p = T4.P4('S', 0, Y0)
    for k, m in enumerate(mid):
        arch(S, p, m, F, .47, 1.12, 1.78, -W_ / 2, W_ / 2, G - F, -.16, 0, RED, MARB, 9, .035, .030, bh=.17); inlay(S, p, m - W_ / 2 + .06, m + W_ / 2 - .06, F + .02, G - .10, .006, .028, base=False); [rosette(S, p, m + q * .42, 1.86, .07) for q in (-1, 1)]
    p = T4.P4('E', X, cy); T4.arch(S, p, 0, .50, .46, 1.10, .66, 1.30, d=.05, back='jali'); [T4.panel(S, p, q * .50, 1.15, .18, 1.26, mid=True) for q in (-1, 1)]
    T4.inlay(S, 0, cy, X, Y, G, .10); z = T4.chhajja(S, 0, cy, X, Y, G + .24, .22, .09, br=.306, bh=.18); box(2 * X - .1, 2 * Y - .1, .18, (0, cy, G + .10), mat('#5b2f24', 1)); T3.flat(S, -X, X, Y0, Y1, z - .01, ROSE, .32); T4.parapet(S, 0, cy, X - .04, Y - .04, z, w=.21, h=.22)
    for k in (0, 2): slab(S, mid[k], cy, [(z, .54), (z + .10, .54), (z + .12, .50), (z + .18, .50)], RED, 12); T4.dome(S, mid[k], cy, z + .18, .47, .42, CREAM, 16, neck=.07, crown=RED, line=MARB)
    S.wall(0, cy, .46, .42, z, z + .34, RED, .115, .24, 'SEW'); T4.panel(S, T4.P4('S', 0, cy - .42), 0, z + .17, .70, .20); T4.chhajja(S, 0, cy, .46, .42, z + .40, .10, .05, br=0); S.add(0, cy, z + .37, .92, .84, .06, ROSE); T4.chhatri(S, 0, cy, z + .42, .31, .46, .38, n=4, pr=.036, rail=.14)
    e = A.elephant.Beast('elephant', '#625a51'); e.show(-1); e.pose({'FL': (8, -4), 'RR': (-6, 0)}, neck=-4, tail=6, ear=10); e.root.rotation_euler = (0, 0, R(-100)); e.root.location = (mid[1] + .06, Y0 - .12, .02); A.flee(e)
    e = A.elephant.Beast('elephant', '#5a5148'); e.show(-1); e.pose({'FR': (6, -4)}, neck=2, tail=-4, ear=4); e.root.rotation_euler = (0, 0, R(-94)); e.root.location = (mid[2], Y0 + .52, .02); e.root.scale = (.92,) * 3; A.flee(e)
    A.hay(mid[0], cy, .40, .42, .70, 700, F)
    # yard: gate posts with banners, rails, tank, fodder, riding seat
    for x in (-1.72, -.40): S.wall(x, -1.72, .13, .13, .03, 1.50, RED, .16, .26, 'SE'); S.course(x, -1.72, .13, .13, [(0, 1.50), (.05, 1.52), (.05, 1.56), (0, 1.59)], MARB, .3); S.course(x, -1.72, .13, .13, [(.03, .03), (.03, .14), (0, .16)], MARB, .3); T4.dome(S, x, -1.72, 1.59, .12, .16, MARB, 12, neck=.03); H.cloth(x, -1.90, 1.40, .36, .92, tail=.16)
    posts(S, [(.20, -1.84), (1.02, -1.84), (1.84, -1.84), (1.84, -.98), (1.84, -.12)], .34, .62)
    S.course(1.14, -1.12, .52, .42, [(.04, .02), (.04, .12), (0, .15), (0, .30), (-.015, .315)], MARB, .28, .08); box(.92, .72, .03, (1.14, -1.12, .24), mat('#3f8795', .9, noise=.15, scale=9)); T4.panel(S, T4.P4('S', 1.14, -1.54), 0, .22, .86, .10, RED, .018, mid=False); T4.panel(S, T4.P4('E', 1.66, -1.12), 0, .22, .66, .10, RED, .018, mid=False)
    green = ['#6d8f34', '#829f42', '#557629', '#98ad50']; A.hay(1.42, .02, .28, .32, .46, 600, .01, green + ['#c9b04e'], '#43581f'); A.litter(.3, 1.6, -.7, .3, 110, .03, green + A.HAY); howdah(-.62, -1.02, 10, 1.1); D.pot(-1.62, -.20, 1.2, '#a8502c'); D.pot(-1.40, -.10, 1.0, '#8f4526')
    S.done()


# ------------------------------------------------------------------ running it
def tidy(f):
    """Red sandstone in the shade is nearly the player's magenta to core.team_of and to the game: keep such stone out of its reach."""
    def go(rgb, cov):
        rgb, s = f(rgb, cov); m = np.maximum(rgb[..., 0], rgb[..., 2]); k = kit.pa.team_of(rgb) & (rgb[..., 1] > m * .3); out = rgb.copy(); out[k] = (m[..., None] * np.array([1, .57, .5]))[k]; return out, s
    return go


def sooty(f):
    """The same after soot has been laid over it."""
    def go(rgb, s, t, *a):
        out = f(rgb, s, t, *a); k = kit.pa.team_of(out) & ~kit.pa.team_of(rgb); m = np.maximum(out[..., 0], out[..., 2]); out[k] = (m[..., None] * np.array([1, .64, .54]))[k]; return out
    return go


def calm(f):
    """The shadow without loose specks: a pixel keeps to what most of its neighbours are."""
    def go(ground, w, h):
        rgb, cov, sh = f(ground, w, h); a = np.array(Image.fromarray(((sh > .25) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127; left = a | (cov >= .5); seen = np.zeros_like(a); go_on = [tuple(p) for p in np.argwhere(cov >= .5)[::7]]
        while go_on:      # what does not touch the building, such as the shadow of a flag, goes
            y, x = go_on.pop()
            if not (0 <= y < h and 0 <= x < w) or seen[y, x] or not left[y, x]: continue
            seen[y, x] = True; go_on += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
        return rgb, cov, (a & seen).astype(np.float32)
    return go


def beside(f):
    """The gate that lies along Y throws its shadow towards the wall behind it, which is already drawn: leave that wall free of it."""
    from PIL import ImageDraw
    def go(ground, w, h):
        rgb, cov, sh = f(ground, w, h); im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); up, down = GATE['up'], GATE['size'] * 16 + 40; W_ = GATE['size'] * 64 + GATE['side']; _, _, ax, ay = fit(W_ + W_ % 2, 0, (W_ + W_ % 2) // 2 - 14, up)
        scr = lambda x, y, z: (ax + (x + y) * .70711 * PPU, ay + (x - y) * .35355 * PPU - z * .86603 * PPU)
        for y in (0, 1, 2):
            q = [scr(a, b, z) for a in (-.5, .5) for b in (2 + y, 3 + y) for z in (0, 1.38)]
            for i in range(8):
                for j in range(i): [d.polygon([q[i], q[j], q[k]], fill=1) for k in range(j)]
        return rgb, cov, np.where(np.array(im) > 0, 0, sh)
    return go


GATE = dict(size=4, side=170, up=215, colours=96)
THINGS = {'wall_a4': dict(fn=lambda: wall4(3), size=1, up=114, side=40, flat=True), 'tower_a4': dict(fn=tower, size=2, up=290, side=280, colours=88), 'barracks_a4': dict(fn=barracks, size=3, up=250, side=180, colours=96),
          'range_a4': dict(fn=archery, size=3, up=230, side=160, colours=96), 'stable_a4': dict(fn=stable, size=3, up=230, side=160, colours=96), 'elephantpen_a4': dict(fn=elephantpen, size=4, up=310, side=200, colours=104)}
for op in (False, True):
    for way in 'xy': THINGS['gate_%s%s_a4' % (way, '_open' if op else '')] = dict(fn=(lambda op=op: gate4(op)) if way == 'x' else W.mirrored(lambda op=op: gate4(op)), **GATE)
if __name__ == '__main__':
    import ruin; kit.render_layers = calm(kit.render_layers); ruin.render_layers = calm(ruin.render_layers); kit.crisp, W.crisp, ruin.crisp = tidy(kit.crisp), tidy(W.crisp), tidy(ruin.crisp); ruin.char = sooty(ruin.char)
    if WHAT.startswith('gate_y') and not os.environ.get('FALL'): kit.render_layers = beside(kit.render_layers)
    if WHAT == 'wall_a4' and not os.environ.get('FALL'): W.sheet(wall4, 94)
    else: run(THINGS)
