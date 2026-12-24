"""The display face, for the game's name, headings and the names of battles: letters as a mason cuts them.

Capitals only; the small letters are smaller capitals. Every stem swells towards its ends and stands on a drawn-out foot, round letters are
heavy at the sides and thin at top and bottom, and no edge is dead straight. The letters are our own drawing, not a copy of any font.

    python3 tools/blender/glyphs_title.py        writes assets/fonts/bharat-title.woff2
"""
import math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from glyphs import build, optical, path
import glyphs_text as gt

CH, SC, O = 700, .775, 11                                # capitals, small capitals against them, overshoot of round letters


class Cap:
    """One letter. All measures are in units of a full capital; k makes the small capital, whose strokes stay nearly as heavy."""
    def __init__(g, k=1.):
        g.k, g.q, g.lsb, g.rsb, g.adv = k, [], 22, 22, None; f = k ** -.42
        g.v, g.h, g.t = 106 * f, 47 * f, 60 * f          # heavy stroke, thin stroke, light stem
        g.s, g.b = 40, 92                                # how far a foot reaches out, how far up the stem it starts

    def add(g, *q): g.q += q
    def cut(g, q): g.q = [unary_union(g.q).difference(q)]
    def shape(g): return affinity.scale(unary_union(g.q).buffer(3, join_style=1).buffer(-3, join_style=1), g.k, g.k, origin=(0, 0))

    def limb(g, a, b, w, s0=(1, 1), s1=(1, 1), lo=0, hi=CH):
        """A straight stroke from a (below) to b, width w measured level, with feet reaching (left, right) at either end; None: no foot, runs on."""
        (x0, y0), (x1, y1) = a, b; n = 46; L, R_ = [], []
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n; x = x0 + (x1 - x0) * i / n; half = w / 2 * (1 - .075 * math.sin(math.pi * i / n)); l = r = half
            for s, d in ((s0, y - y0), (s1, y1 - y)):
                if s and d < g.b: e = (1 - d / g.b) ** 2.7; l += g.s * s[0] * e; r += g.s * s[1] * e
            L.append((x - l, y)); R_.append((x + r, y))
        q = Polygon(L + R_[::-1])
        for s, x, y, up in ((s0, x0, y0, 1), (s1, x1, y1, -1)):      # the foot is very slightly hollow underneath
            if s and (s[0] + s[1]) > .8 and up * (y - (lo if up == 1 else hi)) < 1: q = q.difference(affinity.scale(Point(x + (s[1] - s[0]) * g.s / 2, y).buffer(1, 48), w / 2 + g.s * (s[0] + s[1]) / 2 - 6, 5))
        g.add(q)

    def stem(g, x, w=None, s0=(1, 1), s1=(1, 1), y0=0, y1=CH): g.limb((x, y0), (x, y1), w or g.v, s0, s1)

    def arm(g, x0, x1, y, up=0, down=0, h=None, side=1):
        """A thin level stroke that ends in a wedge reaching up and down. side -1: it runs to the left."""
        h = h or g.h; n = 30; T, B = [], []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; d = abs(x1 - x); e = max(0, 1 - d / 78) ** 1.7; T.append((x + side * 10 * e * (up > 0), y + h / 2 + up * e)); B.append((x + side * 10 * e * (down > 0), y - h / 2 - down * e))
        g.add(Polygon(T + B[::-1]))

    def ring(g, cx, cy, rx, ry, v=None, h=None, sq=2.12, x0=None, tilt=0):
        """A round, heavy at the sides. x0: only what lies right of it (bowls)."""
        v, h = v or g.v * 1.06, h or g.h
        def oval(a, b, n):
            p = []
            for i in range(160): t = 2 * math.pi * i / 160; c, s = math.cos(t), math.sin(t); p.append((cx + a * math.copysign(abs(c) ** (2 / n), c), cy + b * math.copysign(abs(s) ** (2 / n), s)))
            return Polygon(p)
        q = oval(rx, ry, sq).difference(affinity.rotate(oval(rx - v, ry - h, sq), tilt)); g.add(q if x0 is None else q.intersection(box(x0, -200, 2000, 1000)))

    def bowl(g, x, y0, y1, right, v=None, h=None):
        """The round of B, D, P, R: level at the stem, then turning."""
        v, h = v or g.v * 1.04, h or g.h; r = (y1 - y0) / 2; cy = (y0 + y1) / 2; cx = right - r * (.94 if right - x > r * 1.0 else (right - x) / r * .9)
        def half(rx, ry, n=2.1): return [(cx + rx * math.sin(t) ** (2 / n) if t < math.pi else cx, cy + ry * math.copysign(abs(math.cos(t)) ** (2 / n), math.cos(t))) for t in np.linspace(1e-6, math.pi - 1e-6, 90)]
        out = Polygon([(x, y1)] + half(right - cx, r) + [(x, y0)]); g.add(out.difference(Polygon([(x, y1 - h)] + half(right - cx - v, r - h) + [(x, y0 + h)])))

    def swath(g, pts):
        """A bent stroke through (x, y, width[, direction])."""
        z, t, w = path([(p[0], p[1], p[3] if len(p) > 3 else None, p[2]) for p in pts]); a, b = z + 1j * t * w / 2, z - 1j * t * w / 2
        g.add(*[Polygon([(c.real, c.imag) for c in (a[i], a[i + 1], b[i + 1], b[i])]).buffer(.4) for i in range(len(z) - 1) if abs(z[i + 1] - z[i]) > .01])

    def bead(g, x, y, r): g.add(Polygon([(x + r * 1.18 * math.copysign(abs(math.cos(t)) ** 1.25, math.cos(t)), y + r * 1.18 * math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)]))
    def sb(g, l, r): g.lsb, g.rsb = l, r


FREE, ROUND = 28, 46                                     # white beside a foot, beside a round

def A(g):
    w = 640; ap = w * .5 - 6; f = lambda y: 66 + (ap - 58) * y / CH; r = lambda y: w - 88 - (w - 88 - ap) * y / CH
    g.limb((w - 88, 0), (ap - 14, CH + 22), g.v * 1.06, (.85, 1), None); g.q = [g.q[0].intersection(Polygon([(f(0), -20), (f(CH) - g.t * .5, CH + 30), (2000, CH + 30), (2000, -20)]))]
    g.limb((66, 0), (ap + 8, CH + 22), g.t, (1.05, .8), None); g.q = [unary_union(g.q).intersection(box(-200, -10, 1000, CH + 4))]
    g.add(Polygon([(f(222), 222), (r(222), 222), (r(222), 222 + g.h), (f(222), 222 + g.h)])); g.sb(10, 10)
def B(g): g.stem(96, s0=(1, 0), s1=(1, 0)); g.bowl(100, 366 - g.h / 2, CH, 438, g.v * .96); g.bowl(100, 0, 366 + g.h / 2, 486); g.sb(FREE, ROUND)
def C(g, low=1):
    rx, ry, cx, cy = 320, CH / 2 + O, 320, CH / 2; xe = cx + 212; g.ring(cx, cy, rx, ry); g.cut(box(xe, -200, 900, 900).union(box(cx + 90, cy - 120, 900, cy + 120)))
    g.beak(xe, cy + ry - 74, 1)
    if low: g.beak(xe + 8, cy - ry + 78, -1, 150, .5)
    g.sb(ROUND, 18)
def D(g): g.stem(96, s0=(1, 0), s1=(1, 0)); g.bowl(100, 0, CH, 630, g.v * 1.06); g.sb(FREE, ROUND)
def E(g, foot=1):
    g.stem(96, s0=(1, .2 if foot else 1), s1=(1, .2)); g.arm(100, 424, CH - g.h / 2, 0, 88); g.arm(100, 366, 364, 48, 48)
    if foot: g.arm(100, 452, g.h / 2, 108, 0)
    g.sb(FREE, 22)
def F(g): E(g, 0); g.sb(FREE, 6)
def G(g): C(g, 0); g.q = [unary_union(g.q)]; g.stem(500, s0=(0, 0), s1=(1, .8), y0=44, y1=318); g.sb(ROUND, 14)
def H(g): g.stem(96); g.stem(574); g.arm(100, 570, 362); g.sb(FREE, FREE)
def I(g): g.stem(96); g.sb(FREE + 2, FREE + 2)
def J(g): g.stem(170, s0=(0, 0), y0=70); g.swath([(170, 130, g.v * .95, -90), (120, 0, g.v * .72, -125), (14, -78, 26, 200)]); g.bead(26, -62, 30); g.sb(-6, FREE)
def K(g):
    g.stem(96); g.limb((150, 292), (496, CH), g.t, None, (1.1, .9)); g.limb((566, 0), (250, 406), g.v * 1.04, (.8, 1), None); g.q = [unary_union(g.q[:2] + [g.q[2].intersection(Polygon([(150 - g.t / 2, 292), (496 - g.t / 2, CH), (900, CH), (900, -20), (150 - g.t / 2, -20)]))])]; g.sb(FREE, 0)
def L(g): g.stem(96, s0=(1, .2)); g.arm(100, 448, g.h / 2, 122, 0); g.sb(FREE, 8)
def M(g):
    g.limb((84, 0), (118, CH), g.t, (1, 1), (.9, 0)); g.limb((704, 0), (670, CH), g.v, (1, 1), (0, .9)); g.limb((394, 40), (130, CH), g.v * 1.04, None, (.8, 0)); g.limb((394, 40), (656, CH), g.t, None, (0, .6))
    g.add(Polygon([(394 - g.v * .52, 40), (394 + g.v * .5, 40), (396, -6)])); g.sb(FREE, FREE)
def N(g):
    g.stem(88, g.t); g.stem(590, g.t, s0=(0, 0)); g.limb((590, 0), (94, CH), g.v * 1.12, None, (1, 0)); q = unary_union(g.q); g.q = [q.intersection(box(-200, -10, 590 + g.t / 2, 390).union(box(-200, 390, 900, 900)))]; g.sb(FREE, FREE)
def O_(g): g.ring(350, CH / 2, 350, CH / 2 + O, g.v * 1.1); g.sb(ROUND, ROUND)
def P(g): g.stem(96, s1=(1, 0)); g.bowl(100, 300, CH, 466); g.sb(FREE, 22)
def Q(g): O_(g); g.swath([(330, 40, 60, -30), (520, -84, g.v * .86, -28), (720, -128, 22, 8)]); g.sb(ROUND, -20)
def R_(g): g.stem(96, s1=(1, 0)); g.bowl(100, 322, CH, 462); g.limb((562, 0), (292, 350), g.v * 1.04, (.6, 1), None); g.sb(FREE, 0)
def S(g):
    g.swath([(388, 640, g.h * 1.1, 158), (232, CH + O - g.h / 2, g.h, 180), (78, 532, g.v * .90, -90), (232, 362, g.v * 1.14, -28), (404, 176, g.v * .95, -90), (222, -O + g.h / 2, g.h, 180), (44, 66, g.h * 1.1, 156)])
    g.beak(394, 664, 1, 172); g.beak(36, 38, -1, 172, side=-1); g.sb(ROUND - 4, ROUND - 4)
def T(g): g.stem(290, s1=(0, 0)); g.arm(290, 566, CH - g.h / 2, 0, 116); g.arm(290, 14, CH - g.h / 2, 0, 116, side=-1); g.sb(8, 8)
def U(g):
    g.stem(96, s0=None, y0=230); g.stem(556, g.t, s0=None, y0=230); cx = (96 - g.v / 2 + 556 + g.t / 2) / 2; rx = cx - 96 + g.v / 2; a = [(cx - rx * math.cos(t), 240 - (240 + O) * math.sin(t)) for t in np.linspace(0, math.pi, 90)]
    b = [(cx + (g.v - g.t) / 2 * 1 - (rx - (g.v + g.t) / 2) * math.cos(t), 240 - (240 + O - g.h * 1.1) * math.sin(t)) for t in np.linspace(0, math.pi, 90)]; g.add(Polygon(a + b[::-1])); g.sb(FREE, FREE)
def V(g): vee(g, 76, 322, 556); g.sb(8, 8)
def vee(g, x0, m, x1):
    q0 = g.q; g.q = []; g.limb((m + 8, -16), (x0, CH), g.v * 1.06, None, (1, .85)); g.limb((m - 10, -16), (x1, CH), g.t, None, (.8, 1)); g.q = q0 + [unary_union(g.q).intersection(box(-300, -10, 1500, 900))]
def W(g): vee(g, 76, 290, 480); vee(g, 480, 694, 900); g.sb(8, 8)
def X(g): g.limb((548, 0), (92, CH), g.v * 1.06, (.85, 1), (1, .85)); g.limb((72, 0), (534, CH), g.t, (1, .9), (.9, 1)); g.sb(10, 10)
def Y(g): g.stem(306, s1=(0, 0), y1=330); g.limb((306, 290), (76, CH), g.v * 1.02, None, (1, .85)); g.limb((306, 290), (532, CH), g.t, None, (.85, 1)); g.sb(0, 0)
def Z(g):
    q = Polygon([(20, 0), (20 + g.v * 1.16, 0), (524, CH), (524 - g.v * 1.16, CH)]); g.add(q); g.arm(300, 26, CH - g.h / 2, 0, 104, side=-1); g.arm(300, 552, g.h / 2, 112, 0); g.arm(300, 524, CH - g.h / 2); g.arm(200, 20, g.h / 2, side=-1); g.sb(20, 20)

def beak(g, x, y, up, l=176, out=1., side=1):
    """The drawn-down end of C, G and S: an upright edge at x, starting at y, hollowed out towards the stroke. up 1 hangs from the top, -1 rises from below."""
    c = np.linspace(0, 1, 30); q = [(x, y + up * 6), (x + side * 9 * out, y - up * l * .5), (x + side * 12 * out, y - up * l)] + [(x + side * (4 * out - 128 * t ** 1.9), y - up * (l - (l - g.h * .4) * t ** .62)) for t in c] + [(x - side * 128, y + up * 26)]
    g.add(Polygon(q).buffer(0)); g.q = [unary_union(g.q).buffer(24, 24).buffer(-24, 24)]
Cap.beak = beak


# ------------------------------------------------------------------ numbers, as tall as the capitals and all of one width
def fig(g, w=500): g.adv = w; g.lsb = 0
def zero(g): g.ring(220, CH / 2, 220, CH / 2 + O, g.v); fig(g)
def one(g): g.stem(150, s1=(0, 0)); g.swath([(140, CH - 26, 52, 205), (20, CH - 122, 22, 214)]); g.add(box(150 - g.v * .5, CH - 60, 150 + g.v * .5, CH)); fig(g, 420)
def two(g): g.swath([(30, 520, 40, 80), (204, CH + O - g.h * .55, g.h * 1.1, 0), (362, 510, g.v, -90), (238, 256, g.v * .8, -126), (56, 30, 58, -132)]); g.arm(34, 424, g.h * .72, 120, 0, g.h * 1.44); g.bead(44, 536, 36); fig(g)
def three(g):
    g.swath([(36, 576, 40, 70), (190, CH + O - g.h * .5, g.h, 0), (336, 538, g.v * .94, -90), (150, 374, g.h, 184)]); g.swath([(150, 374, g.h, 0), (376, 192, g.v, -90), (180, -O + g.h * .5, g.h, 180), (20, 112, 40, 116)]); g.bead(50, 588, 34); g.bead(38, 112, 36); fig(g)
def four(g): g.stem(322, s1=(0, 0)); g.limb((36, 176), (322 - 8, CH), g.t, None, None); g.arm(18, 468, 178, h=g.h * 1.1); g.cut(box(-100, -50, 200, 178 - g.h * .55)); g.cut(box(322 + g.v * .5, 400, 500, 800)); fig(g)
def five(g):
    g.arm(88, 388, CH - g.h * .75, 18, 0, g.h * 1.5); g.limb((66, 380), (94, CH - 8), g.t * .9, None, None); g.swath([(62, 392, 44, 30), (196, 432, g.h * 1.1, 0), (382, 218, g.v, -90), (190, -O + g.h * .5, g.h, 180), (18, 104, 40, 118)]); g.bead(36, 104, 36); fig(g)
def six(g): g.ring(224, 214, 214, 214 + O, g.v * .98); g.swath([(392, CH - 14, 30, 196), (150, 540, g.v * .8, -128), (10 + g.v * .5, 220, g.v * .98, -90)]); fig(g)
def nine(g): six(g); g.q = [affinity.rotate(unary_union(g.q), 180, origin=(216, CH / 2))]; fig(g)
def seven(g): g.arm(410, 24, CH - g.h * .75, 0, 110, g.h * 1.5, -1); g.swath([(392, CH - 20, 58, -118), (252, 340, g.v * .84, -112), (178, 0, g.v * 1.08, -92)]); g.cut(box(-50, -80, 500, 0)); fig(g, 470)
def eight(g): g.ring(218, 528, 176, 172 + O, g.v * .86); g.ring(218, 196, 214, 196 + O, g.v * 1.0); fig(g)


# ------------------------------------------------------------------ marks
def period(g): g.bead(50, 54, 54); g.sb(34, 34)
def tail_(g, x, y): g.bead(x, y, 52); g.swath([(x + 34, y - 4, 50, -84), (x - 26, y - 128, 12, -140)])
def comma(g): tail_(g, 50, 54); g.sb(34, 34)
def colon(g): g.bead(50, 54, 54); g.bead(50, 420, 54); g.sb(46, 46)
def semicolon(g): tail_(g, 50, 54); g.bead(50, 420, 54); g.sb(46, 46)
def quote(g): tail_(g, 50, CH - 40); g.sb(26, 26)
def quotes(g): tail_(g, 50, CH - 40); tail_(g, 212, CH - 40); g.sb(26, 26)
def unquote(g): quote(g); g.q = [affinity.rotate(unary_union(g.q), 180, origin=(40, CH - 90))]
def unquotes(g): quotes(g); g.q = [affinity.rotate(unary_union(g.q), 180, origin=(120, CH - 90))]
def exclam(g): g.bead(60, 54, 56); g.add(Polygon([(6, CH), (114, CH), (76, 190), (44, 190)])); g.sb(44, 44)
def question(g): g.swath([(26, 560, 40, 76), (176, CH + O - g.h * .5, g.h, 0), (326, 530, g.v * .96, -90), (186, 330, g.h * 1.2, -122), (166, 190, 34, -90)]); g.bead(166, 54, 56); g.bead(38, 566, 34); g.sb(24, 26)
def bars(g, w, *y):
    for v in y: g.add(box(0, v - g.h * .6, w, v + g.h * .6))
def hyphen(g): bars(g, 220, 300); g.sb(34, 34)
def endash(g): bars(g, 440, 300); g.sb(26, 26)
def emdash(g): bars(g, 760, 300); g.sb(26, 26)
def slash(g): g.add(Polygon([(0, -90), (66, -90), (336, 780), (270, 780)])); g.sb(10, 10)
def plus(g): bars(g, 400, 340); g.add(box(200 - g.h * .6, 140, 200 + g.h * .6, 540)); fig(g)
def equal(g): bars(g, 400, 260, 420); fig(g)
def multiply(g): plus(g); g.q = [affinity.rotate(unary_union(g.q), 45, origin=(200, 340))]; fig(g)
def percent(g): g.ring(120, 556, 120, 150, 62, 40); g.ring(560, 144, 120, 150, 62, 40); g.add(Polygon([(120, 0), (176, 0), (566, CH), (510, CH)])); g.sb(26, 26)
def paren(g): g.swath([(170, 800, 24, 232), (44, 320, g.v * .8, -90), (170, -160, 24, -52)]); g.sb(30, 10)
def unparen(g): paren(g); g.q = [affinity.scale(unary_union(g.q), -1, 1, origin=(100, 0))]; g.sb(10, 30)
def dot(g): g.bead(50, 320, 50); g.sb(50, 50)
def ellipsis(g):
    for i in range(3): g.bead(50 + 190 * i, 54, 52)
    g.sb(34, 34)
def ampersand(g): g.swath([(600, 400, 26, -104), (470, 130, g.t, -128), (230, -O + g.h * .5, g.h * 1.1, 180), (56, 180, g.v * .94, 90), (216, 390, g.h * 1.3, 32), (366, 560, g.v * .7, 90), (258, CH + O - g.h * .5, g.h, 180), (150, 546, g.v * .8, -90), (300, 300, g.v * 1.0, -52), (640, 4, 40, -34)]); g.arm(500, 700, 400); g.sb(30, 12)


MARKS = {'.': period, ',': comma, ':': colon, ';': semicolon, '!': exclam, '?': question, "'": quote, '’': quote, '‘': unquote, '"': quotes, '”': quotes, '“': unquotes, '-': hyphen, '–': endash, '—': emdash,
         '/': slash, '+': plus, '=': equal, '×': multiply, '%': percent, '(': paren, ')': unparen, '·': dot, '…': ellipsis, '&': ampersand}
FIGS = dict(zip('0123456789', (zero, one, two, three, four, five, six, seven, eight, nine)))


def over(fn, what):
    def f(g):
        fn(g); b = unary_union(g.q).bounds; m = (b[0] + b[2]) / 2
        g.add(box(m - 130, CH + 74, m + 130, CH + 74 + g.h * 1.25) if what == 'bar' else Polygon([(m - 34, CH + 50), (m + 26, CH + 50), (m + 136, CH + 186), (m + 14, CH + 186)]))
    return f


def letters():
    d = {c: globals()[c + '_' if c in 'OR' else c] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}; d.update({'Ā': over(A, 'bar'), 'Ī': over(I, 'bar'), 'Ū': over(U, 'bar'), 'É': over(E, 'acute')})
    return {**{c: (f, 1.) for c, f in d.items()}, **{c.lower(): (f, SC) for c, f in d.items()}, **{c: (f, 1.) for c, f in {**FIGS, **MARKS}.items()}}


def design():
    """Every letter drawn, with its place on the line and the kerning."""
    glyphs, chars, sh = {}, {}, {}
    for c, (fn, k) in letters().items(): n = c if c.isascii() and c.isalpha() else 'u%04X' % ord(c); g = Cap(k); fn(g); glyphs[n] = g; chars[c] = n
    for n, g in glyphs.items(): q = g.shape(); x0, _, x1, _ = q.bounds; sh[n] = (q, g.lsb - x0 if g.adv is None else (g.adv - x1 + x0) / 2 - x0 + g.lsb, g.adv or x1 - x0 + g.lsb + g.rsb)
    return glyphs, chars, sh, optical(sh, gt.pairs(chars), -60, 720, 150, most=-110)


def write():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out = os.path.join(root, 'assets', 'fonts'); os.makedirs(out, exist_ok=True)
    glyphs, chars, _, kern = design(); glyphs['_space'] = 250
    build('Bharat Title', 'Regular', 400, glyphs, chars, os.path.join(out, 'bharat-title.woff2'), 900, -240, CH, int(CH * SC), kern, hint=False)


if __name__ == '__main__': write()
