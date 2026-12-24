"""Bharat Text: the game's reading face, drawn letter by letter for 12 to 18 pixels on phones and monitors.

What makes it ours: every upright starts with a nail head, the wedge that scribes of the Gupta and Kadamba courts set on top of each stem, and
ends in a plain foot, so words hang from their upper edge as they do in Indian writing, without any bar across them. Weight sits at the
upper left and lower right of round letters, as the reed for Nagari leaves it. Wide bowls, open mouths, big lower case.

    python3 tools/blender/glyphs_text.py          writes assets/fonts/bharat-text.woff2 and bharat-text-bold.woff2
"""
import os, sys
from glyphs import Pen, build, optical

XH, CH, AS, DS, O = 520, 690, 752, -208, 11       # heights: small letters, capitals, tall stems, tails; O is how far rounds pass the line


class Text(Pen):
    def __init__(g, bold):
        g.B = bold; Pen.__init__(g, 132 if bold else 104, 98 if bold else 80, 70)
        g.v = 130 if bold else 103; g.h = 102 if bold else 84; g.x = 1.07 if bold else 1.     # upright, level stroke, breadth
        g.cv = g.v + (6 if bold else 5)                                                     # capital uprights are a touch heavier
        g.top, g.bot = XH + O - g.h / 2, -O + g.h / 2; g.ctop = CH + O - g.h / 2; g.j = .5 if bold else .56      # j: how thin arches leave the stem

    def stem(g, x, y0, y1, head=1, w=None, taper=.05):
        """An upright centred on x, a little broader at the top. head: length of the nail head to the left, in parts of its normal size."""
        w = w or g.v; a, b = w / 2, w / 2 * (1 - taper); g.p((x - a, y1), (x + a, y1), (x + b, y0), (x - b, y0))
        if head: g.head(x - a, y1, head)
        return g

    def head(g, x, y, k=1.):
        """Nail head: a wedge pointing left from the upper left corner of a stem."""
        n, t = (47 + g.v * .06) * k, g.h * .80
        g.f([(x + 8, y), (x - n, y)], [(x - n, y), (x - n + 9, y - t * .9)], [(x - n + 9, y - t * .9, -6), (x, y - t * 1.95, -72)], [(x, y - t * 1.95), (x + 8, y - t * 1.95)], [(x + 8, y - t * 1.95), (x + 8, y)]); return g

    def bar(g, x0, x1, y, t=None, sl=0, sr=0):
        """A level stroke whose top is at y. sl, sr slant its ends."""
        t = t or g.h; g.p((x0, y), (x1, y), (x1 - sr, y - t), (x0 + sl, y - t)); return g


# ------------------------------------------------------------------ small letters
def a(g):
    x, s = g.x, 338 * g.x
    g.s([(46, 418, 48, .92), (188 * x, g.top, 0, 1), (s, 340, -90, 1.0), (s, 200, -90, 1.02)], a=118)
    g.stem(s, 0, 260, 0, taper=.03)
    g.s([(s - 6, 300, 184, .72), (175 * x, 288, 186, .86), (50, 150, -90, 1), (166 * x, g.bot, 0, .98), (s, 128, 47, g.j)]); g.sb(36, 58)

def b(g):
    x = g.x; g.stem(0, 0, AS); g.s([(8, 385, 52, g.j), (208 * x, g.top, 0, .95), (388 * x, 262, -90, 1.03), (200 * x, g.bot, 180, 1), (0, 88, 140, .8)]); g.sb(22, 40)

def c(g):
    x = g.x; g.s([(398 * x, 408, 128, .95), (238 * x, g.top, 180, 1), (48, 258, -90, 1.03), (244 * x, g.bot, 0, 1), (406 * x, 104, 47, .9)], a=78, b=100); g.sb(40, 26)

def d(g):
    x, s = g.x, 388 * g.x; g.stem(s, 0, AS); g.s([(s - 4, 398, 135, .74), (196 * x, g.top, 180, 1), (0, 256, -90, 1.03), (186 * x, g.bot, 0, .95), (s - 6, 138, 52, g.j)]); g.sb(40, 58)

def e(g):
    x = g.x; y = 246; g.s([(20, y + g.h * .46, 0), (400 * x, y + g.h * .46, 0)], w=g.h * .92)
    g.s([(406 * x, y + 8, 90, .95), (400 * x, 300, 94, .95), (228 * x, g.top, 180, 1), (46, 258, -90, 1.03), (246 * x, g.bot, 0, 1), (412 * x, 92, 40, .88)], a=0, b=104); g.sb(40, 36)

def f(g):
    x = g.x; g.s([(286 * x, AS - 58, 140, .82), (196 * x, AS + 4 - g.h / 2, 180, .98), (86, 590, -90, 1.0), (86, 400, -90, 1)], a=84); g.stem(86, 0, 470, 0, taper=.05); g.bar(-10, 250 * x, XH, g.h * .96, 10); g.sb(18, 4)

def g_(g):
    x, s = g.x, 384 * g.x; g.stem(s, 60, XH, .0); g.head(s + g.v / 2 - 8, XH, 0)
    g.s([(s, 120, -90, 1), (s, -20, -90, 1), (186 * x, DS - 2 + g.h / 2, 180, 1), (36, -112, 140, .86)], b=68)
    g.s([(s - 4, 402, 135, .74), (194 * x, g.top, 180, 1), (0, 268, -90, 1.03), (184 * x, 30 + g.h / 2, 0, .95), (s - 6, 164, 50, g.j)]); g.p((s, XH), (s + g.v / 2 + 34, XH), (s + g.v / 2 + 28, XH - g.h * .74), (s, XH - g.h * .8)); g.sb(40, 24)

def h(g):
    x, s = g.x, 366 * g.x; g.stem(0, 0, AS); g.s([(8, 372, 56, g.j), (204 * x, g.top, 0, .97), (s, 334, -90, 1), (s, 180, -90, 1)]); g.stem(s, 0, 240, 0, taper=.04); g.sb(22, 52)

def i(g):
    g.stem(0, 0, XH, .95); r = g.v * .60; dot(g, 0, 666, r); g.sb(20, 52)

def j(g):
    g.stem(0, 60, XH, .95); g.s([(0, 120, -90, 1), (0, -40, -90, 1), (-104, DS + 4 + g.h / 2, 180, .98), (-168, -146, 148, .86)], b=80); dot(g, 0, 666, g.v * .6); g.sb(-62, 54)

def dot(g, x, y, r):
    """The reed set down once: a lozenge with soft sides, as the full stop and the dots are."""
    k = r * 1.12; g.f([(x, y + k, -36), (x + k, y, -54)], [(x + k, y, -126), (x, y - k, -144)], [(x, y - k, 144), (x - k, y, 126)], [(x - k, y, 54), (x, y + k, 36)]); return g

def k(g):
    x = g.x; g.stem(0, 0, AS); g.s([(20, 214, 49), (330 * x, XH + 20, 49)], b=0, w=g.h * 1.08); g.s([(134 * x, 308, -54), (372 * x, -20, -54)], a=49, b=0, w=g.v * 1.02); g.sb(22, 14)

def l(g):
    g.stem(0, 150, AS); g.s([(0, 260, -90, .97), (0, 146, -90, .98), (94 * g.x, g.bot, 0, .95), (152 * g.x, 46, 28, .86)], b=86); g.sb(22, 22)

def m(g):
    x = g.x; s, t = 306 * x, 612 * x; g.stem(0, 0, XH)
    for q in (0, s): g.s([(q + 8, 372, 57, g.j), (q + 172 * x, g.top, 0, .96), (q + s, 340, -90, .96), (q + s, 180, -90, .96)]); g.stem(q + s, 0, 240, 0, g.v * .96, .04)
    g.sb(22, 52)

def n(g):
    x, s = g.x, 364 * g.x; g.stem(0, 0, XH); g.s([(8, 372, 56, g.j), (203 * x, g.top, 0, .97), (s, 334, -90, 1), (s, 180, -90, 1)]); g.stem(s, 0, 240, 0, taper=.04); g.sb(22, 52)

def o(g):
    x = g.x; g.s([(222 * x, g.top, 180), (0, 260, -90, 1.03), (222 * x, g.bot, 0), (444 * x, 260, 90, 1.03)], closed=True); g.sb(40, 40)

def p(g):
    x = g.x; g.stem(0, DS, XH); g.s([(8, 385, 52, g.j), (208 * x, g.top, 0, .95), (390 * x, 262, -90, 1.03), (200 * x, g.bot, 180, 1), (0, 98, 140, .72)]); g.sb(22, 40)

def q(g):
    x, s = g.x, 388 * g.x; g.stem(s, DS, XH, 0); g.s([(s - 4, 398, 135, .74), (196 * x, g.top, 180, 1), (0, 256, -90, 1.03), (186 * x, g.bot, 0, .95), (s - 6, 138, 52, g.j)]); g.sb(40, 56)

def r(g):
    x = g.x; g.stem(0, 0, XH); g.s([(8, 356, 60, g.j), (150 * x, g.top - 4, 14, .98), (246 * x, g.top - 4, -10, 1.1)], b=80); g.sb(22, 4)

def s(g):
    x = g.x; g.s([(352 * x, 426, 135, .92), (206 * x, g.top, 180, 1), (50, 386, -90, .98), (200 * x, 268, -20, 1.12), (368 * x, 140, -90, .98), (200 * x, g.bot, 180, 1), (32, 96, 136, .92)], a=70, b=72); g.sb(36, 36)

def t(g):
    x = g.x; k = 0; g.p((k - g.v / 2, XH - 20), (k - g.v / 2, 642), (k + g.v / 2, 668), (k + g.v / 2, 140), (k - g.v / 2 * .97, 140))
    g.s([(k, 260, -90, 1), (k, 150, -90, .98), (122 * x, g.bot, 0, .96), (224 * x, 50, 32, .84)], b=88); g.bar(-104, 214 * x, XH, g.h * .96, 10); g.sb(16, 22)

def u(g):
    x, s = g.x, 360 * g.x; g.stem(0, 200, XH, .9, taper=0); g.s([(0, 300, -90, 1), (0, 190, -90, 1), (160 * x, g.bot, 0, .97), (s - 8, 148, 56, g.j)]); g.stem(s, 0, XH, .9); g.sb(20, 56)

def v(g):
    x, m = g.x, 210 * g.x; W = 424 * x; w = g.v; g.p((0 - 2, XH), (w * 1.04, XH), (m + w * .50, 0), (m - w * .5, 0)); g.p((W - w * .98, XH), (W, XH), (m + w * .50, 0), (m - w * .46, 0)); g.head(10, XH, .5); g.sb(12, 10)

def w(g):
    x = g.x; w = g.v * .97; b1, b2, W = 172 * x, 464 * x, 640 * x; m = (b1 + b2) / 2
    g.p((0, XH), (w * 1.04, XH), (b1 + w * .5, 0), (b1 - w * .5, 0)); g.p((m - w * .5, XH), (m + w * .46, XH), (b1 + w * .5, 0), (b1 - w * .46, 0))
    g.p((m - w * .46, XH), (m + w * .5, XH), (b2 + w * .5, 0), (b2 - w * .5, 0)); g.p((W - w * .98, XH), (W, XH), (b2 + w * .5, 0), (b2 - w * .46, 0)); g.head(10, XH, .5); g.sb(12, 10)

def x_(g):
    x = g.x; w = g.v * 1.12; W = 420 * x; g.p((6, XH), (6 + w, XH), (W + 4, 0), (W + 4 - w, 0)); w = g.v * 1.02; g.p((W - 14 - w, XH), (W - 14, XH), (w, 0), (0, 0)); g.head(16, XH, .36); g.sb(12, 10)

def y(g):
    x, m = g.x, 214 * g.x; W = 428 * x; w = g.v; g.p((-2, XH), (w * 1.04, XH), (m + w * .5, 8), (m - w * .30, -24)); g.head(10, XH, .5)
    g.s([(W - w * .49, XH + 20, -111.5), (m + 26, 40, -111.5), (m - 74 * x, -140, -128, .95), (m - 176 * x, DS + 6 + g.h / 2, 180, .86)], a=0, b=90, w=w * .93); g.sb(12, 10)

def z(g):
    x = g.x; W = 372 * x; h = g.h; g.bar(8, W, XH, h, 4); g.bar(0, W + 10, h, h, 0, 0); g.p((W - g.v * 1.28, XH - h + 1), (W, XH - h + 1), (W, XH - h - 8), (g.v * 1.26, h - 1), (0, h - 1), (0, h + 8)); g.sb(32, 28)


# ------------------------------------------------------------------ capitals
def A(g):
    x = g.x; m, W, w = 292 * x, 584 * x, g.cv; t = w * .62
    g.p((m - t, CH), (m + t * .8, CH), (w * .98, 0), (0, 0)); g.p((m - t * .8, CH), (m + t, CH), (W, 0), (W - w * 1.02, 0)); g.head(m - t + 8, CH, .62); g.bar(120 * x, W - 120 * x, 246, g.h * .95); g.sb(10, 10)

def B(g):
    x = g.x; g.stem(0, 0, CH, .9, g.cv); h = g.h; c = 372
    g.s([(0, CH - h / 2, 0, .98), (150 * x, CH - h / 2, 0, .98), (322 * x, 532, -90, 1), (160 * x, c, 180, .9), (0, c, 180, .9)]); g.s([(0, c, 0, .9), (180 * x, c, 0, .92), (364 * x, 192, -90, 1.05), (176 * x, h / 2, 180, 1), (0, h / 2, 180, 1)]); g.sb(24, 38)

def C(g):
    x = g.x; g.s([(528 * x, 562, 130, .96), (322 * x, g.ctop, 180, 1), (52, 344, -90, 1.07), (326 * x, g.bot, 0, 1), (538 * x, 134, 50, .92)], a=80, b=100); g.sb(40, 24)

def D(g):
    x = g.x; h = g.h; g.stem(0, 0, CH, .9, g.cv); g.s([(0, CH - h / 2, 0), (170 * x, CH - h / 2, 0), (474 * x, 346, -90, 1.07), (166 * x, h / 2, 180), (0, h / 2, 180)]); g.sb(24, 40)

def E(g):
    x = g.x; h = g.h; g.stem(0, 0, CH, .9, g.cv, 0); g.bar(0, 352 * x, CH, h, 0, 8); g.bar(0, 322 * x, 392, h * .96, 0, 0); g.bar(0, 366 * x, h, h, 0, -0); g.sb(24, 30)

def F(g):
    x = g.x; h = g.h; g.stem(0, 0, CH, .9, g.cv); g.bar(0, 352 * x, CH, h, 0, 8); g.bar(0, 316 * x, 374, h * .96); g.sb(24, 16)

def G(g):
    x = g.x; s = 522 * x; g.s([(520 * x, 572, 134, .96), (322 * x, g.ctop, 180, 1), (52, 344, -90, 1.07), (318 * x, g.bot, 0, 1), (s, 108, 38, .7)], a=80); g.stem(s, 46, 346, 0, g.cv, 0); g.bar(330 * x, s + g.cv / 2, 356, g.h * .96, 0, 0); g.sb(40, 46)

def H(g):
    s = 456 * g.x; g.stem(0, 0, CH, .9, g.cv); g.stem(s, 0, CH, .9, g.cv); g.bar(0, s, 388, g.h * .98); g.sb(24, 54)

def I(g):
    w = g.cv; k = 66 * g.x; g.stem(0, 0, CH, 0, w, 0); t = g.h * .84
    g.p((-w / 2 - k, CH), (w / 2 + k, CH), (w / 2 + k - 6, CH - t), (-w / 2 - k + 6, CH - t)); g.p((-w / 2 - k, 0), (w / 2 + k, 0), (w / 2 + k - 6, t), (-w / 2 - k + 6, t)); g.sb(34, 34)

def J(g):
    x = g.x; s = 262 * x; g.stem(s, 180, CH, .95, g.cv, 0); g.s([(s, 300, -90, 1.05), (s, 196, -90, 1.05), (122 * x, g.bot, 180, 1), (0, 96, 132, .92)], b=70); g.sb(28, 50)

def K(g):
    x = g.x; g.stem(0, 0, CH, .9, g.cv); g.s([(20, 258, 48.5), (424 * x, CH + 26, 48.5)], b=0, w=g.v * .9); g.s([(168 * x, 404, -53), (470 * x, -24, -53)], a=48.5, b=0, w=g.cv * 1.03); g.sb(24, 10)

def L(g):
    x = g.x; g.stem(0, 0, CH, .9, g.cv, 0); g.bar(0, 350 * x, g.h, g.h); g.sb(24, 18)

def M(g):
    x = g.x; s, m, w = 590 * x, 295 * x, g.cv; g.stem(0, 0, CH, .9, w, .02); g.stem(s, 0, CH, 0, w, .02)
    g.p((-w * .2, CH), (w * .66, CH), (m + w * .44, 170), (m - w * .44, 170)); g.p((s + w * .2, CH), (s - w * .66, CH), (m - w * .44, 170), (m + w * .44, 170)); g.sb(24, 54)

def N(g):
    x = g.x; s, w = 470 * x, g.cv; g.stem(0, 0, CH, .9, w * .97, .02); g.stem(s, 0, CH, .9, w * .97, .0); g.p((-w * .3, CH), (w * .70, CH), (s + w * .3, 0), (s - w * .66, 0)); g.sb(24, 54)

def O_(g):
    x = g.x; g.s([(308 * x, g.ctop, 180), (0, 345, -90, 1.07), (308 * x, g.bot, 0), (616 * x, 345, 90, 1.07)], closed=True); g.sb(40, 40)

def P(g):
    x = g.x; h = g.h; g.stem(0, 0, CH, .9, g.cv); g.s([(0, CH - h / 2, 0), (166 * x, CH - h / 2, 0), (356 * x, 482, -90, 1.04), (166 * x, 276, 180, .98), (0, 276, 180, .98)]); g.sb(24, 26)

def Q(g):
    x = g.x; O_(g); g.s([(344 * x, 176, -44, .9), (478 * x, 10, -50, 1), (572 * x, -92, -44, .92)], a=46, b=46, w=g.v); g.sb(40, 34)

def R_(g):
    x = g.x; h = g.h; g.stem(0, 0, CH, .9, g.cv); g.s([(0, CH - h / 2, 0), (160 * x, CH - h / 2, 0), (340 * x, 496, -90, 1.03), (164 * x, 306, 180, .96), (0, 306, 180, .96)]); g.s([(178 * x, 330, -57), (418 * x, -20, -57)], b=0, w=g.cv * 1.03); g.sb(24, 14)

def S(g):
    x = g.x; g.s([(426 * x, 580, 136, .94), (250 * x, g.ctop, 180, 1), (56, 514, -90, 1.0), (244 * x, 356, -20, 1.14), (450 * x, 186, -90, 1.0), (240 * x, g.bot, 180, 1), (34, 116, 134, .94)], a=70, b=72); g.sb(38, 38)

def T(g):
    x = g.x; k = 262 * x; g.stem(k, 0, CH - 10, 0, g.cv); g.bar(0, 2 * k, CH, g.h, 10, 10); g.sb(16, 16)

def U(g):
    x = g.x; s = 442 * x; g.stem(0, 230, CH, .9, g.cv, 0); g.stem(s, 230, CH, 0, g.cv, 0); g.s([(0, 330, -90, 1.05), (0, 236, -90, 1.05), (s / 2, g.bot, 0, 1.02), (s, 236, 90, 1.05), (s, 330, 90, 1.05)]); g.sb(24, 50)

def V(g):
    x = g.x; m, W, w = 276 * x, 552 * x, g.cv; g.p((0, CH), (w * 1.04, CH), (m + w * .52, 0), (m - w * .52, 0)); g.p((W - w * 1.0, CH), (W, CH), (m + w * .52, 0), (m - w * .48, 0)); g.head(10, CH, .6); g.sb(10, 6)

def W(g):
    x = g.x; w = g.cv * .97; b1, b2, W = 212 * x, 590 * x, 806 * x; m = (b1 + b2) / 2
    g.p((0, CH), (w * 1.04, CH), (b1 + w * .5, 0), (b1 - w * .5, 0)); g.p((m - w * .5, CH), (m + w * .46, CH), (b1 + w * .5, 0), (b1 - w * .46, 0)); g.p((m - w * .46, CH), (m + w * .5, CH), (b2 + w * .5, 0), (b2 - w * .5, 0)); g.p((W - w, CH), (W, CH), (b2 + w * .5, 0), (b2 - w * .46, 0)); g.head(10, CH, .6); g.sb(10, 6)

def X(g):
    x = g.x; W, w = 530 * x, g.cv * 1.14; g.p((12, CH), (12 + w, CH), (W, 0), (W - w, 0)); w = g.cv * 1.05; g.p((W - 18 - w, CH), (W - 18, CH), (w, 0), (0, 0)); g.head(22, CH, .5); g.sb(12, 10)

def Y(g):
    x = g.x; m, w = 258 * x, g.cv; g.stem(m, 0, 320, 0, w, .02); g.p((0, CH), (w * 1.1, CH), (m + w * .5, 296), (m - w * .5, 270)); g.p((2 * m - w * 1.06, CH), (2 * m, CH), (m + w * .5, 270), (m - w * .46, 296)); g.head(10, CH, .6); g.sb(8, 4)

def Z(g):
    x = g.x; W, h, w = 470 * x, g.h, g.cv * 1.28; g.bar(10, W, CH, h, 4); g.bar(0, W + 10, h, h); g.p((W - w, CH - h + 1), (W, CH - h + 1), (W, CH - h - 8), (w, h - 1), (0, h - 1), (0, h + 8)); g.sb(32, 28)


# ------------------------------------------------------------------ numbers: one width, as tall as capitals
TAB = 556
def fig(g): g.adv = TAB if not g.B else 590; g.lsb = 0

def zero(g):
    x = g.x; g.s([(196 * x, g.ctop, 180), (0, 345, -90, 1.05), (196 * x, g.bot, 0), (392 * x, 345, 90, 1.05)], closed=True, ten=1.06); fig(g)

def one(g):
    w = g.cv; g.stem(0, 0, CH, 0, w, 0); g.f([(-w / 2 + 8, CH), (0, CH)], [(0, CH), (0, CH - 150)], [(0, CH - 150), (-w / 2, CH - 150)], [(-w / 2, CH - 142, 205), (-w / 2 - 116, CH - 186, 190)], [(-w / 2 - 116, CH - 186), (-w / 2 - 116, CH - 108)], [(-w / 2 - 116, CH - 108, 20), (-w / 2 + 8, CH, 52)]); t = g.h * .92; g.p((-w / 2 - 112, 0), (w / 2 + 104, 0), (w / 2 + 104, t), (-w / 2 - 112, t)); fig(g); g.lsb = -6

def two(g):
    x = g.x; W = 384 * x; g.s([(24, 556, 58, .92), (188 * x, g.ctop, 0, 1), (350 * x, 510, -90, 1.02), (268 * x, 300, -128, 1.0), (40, 50, -133, 1)], a=108, b=0); g.bar(0, W, g.h, g.h); g.p((0, 0), (0, 74), (60, 90), (120, 40), (120, 0)); fig(g)

def three(g):
    x = g.x; h = g.h; g.bar(16, 372 * x, CH, h, 4); g.p((372 * x, CH - h), (372 * x - g.v * 1.26, CH - h), (150 * x, 398), (150 * x + 30, 440), (222 * x + 20, 440))
    g.s([(150 * x, 392, 4, .9), (212 * x, 392, 0, 1), (354 * x, 212, -90, 1.06), (182 * x, g.bot, 180, 1), (14, 98, 140, .92)], a=66, b=70); fig(g)

def four(g):
    x = g.x; W = 424 * x; s = 300 * x; w = g.cv; h = g.h; g.stem(s, 0, CH, 0, w, 0); g.bar(0, W, 150 + h, h); g.p((s - w * .60, CH), (s + w / 2, CH), (s + w / 2, CH - 100), (w * 1.12, 150 + h - 1), (0, 150 + h - 1), (0, 150 + h + 12)); g.p((s - w / 2 + 1, 150 + h), (s - w / 2 + 1, CH - 205), (s, 300), cut=False); fig(g); g.lsb = -4

def five(g):
    x = g.x; h = g.h; g.bar(46, 356 * x, CH, h, 0, 8); g.p((46, CH), (46 + g.v * .98, CH), (30 + g.v * .98, 372), (30, 340)); g.s([(34, 372, 24, .84), (196 * x, 424, 0, 1.02), (366 * x, 222, -90, 1.07), (184 * x, g.bot, 180, 1), (12, 98, 142, .92)], b=70); fig(g)

def six(g):
    x = g.x; g.s([(324 * x, CH - 26, 207, .92), (96 * x, 470, -112, 1.0), (0, 240, -90, 1.05), (194 * x, g.bot, 0, 1), (384 * x, 224, 90, 1.05), (204 * x, 416, 180, .96), (14, 290, 232, .56)], a=104); fig(g)

def seven(g):
    x = g.x; W = 390 * x; h = g.h; g.bar(0, W, CH, h, 0, 0); g.s([(W - g.v * .52, CH - 30, -112), (232 * x, 300, -108), (168 * x, -20, -95)], b=0, w=g.v * 1.03); g.p((W, CH), (W, CH - h - 10), (W - 60, CH - h - 60), (W - 120, CH - h)); fig(g); g.lsb = 4

def eight(g):
    x = g.x; m = 194 * x; g.s([(m, g.ctop, 180, 1), (m - 156 * x, 530, -90, .98), (m, 372, 0, .92), (m + 156 * x, 530, 90, .98)], closed=True); g.s([(m, 372, 180, .92), (m - 190 * x, 194, -90, 1.05), (m, g.bot, 0, 1), (m + 190 * x, 194, 90, 1.05)], closed=True); fig(g)

def nine(g):
    six(g); g.flip(192 * g.x, CH / 2); fig(g)


# ------------------------------------------------------------------ marks
def period(g): dot(g, 0, 54, g.v * .62); g.sb(44, 44)
def colon(g): dot(g, 0, 54, g.v * .62); dot(g, 0, 426, g.v * .62); g.sb(50, 50)
def comma_(g, x, y):
    r = g.v * .62 * 1.12; g.f([(x - r, y, 54), (x, y + r, 36)], [(x, y + r, -36), (x + r, y, -62)], [(x + r, y, -88), (x - r * .5, y - r * 2.7, -140)], [(x - r * .5, y - r * 2.7), (x - r * .98, y - r * 2.2)], [(x - r * .98, y - r * 2.2, 42), (x - r * .02, y - r * .92, 82)], [(x - r * .02, y - r * .92), (x - r, y)])
def comma(g): comma_(g, 0, 54); g.sb(36, 40)
def semicolon(g): comma_(g, 0, 54); dot(g, 0, 426, g.v * .62); g.sb(40, 50)
def quoteright(g): comma_(g, 0, CH - 26); g.sb(28, 26)
def quoteleft(g): comma_(g, 0, 0); g.flip(0, CH / 2 - 46); g.sb(26, 28)
def quotedblright(g): k = 172 * g.x; comma_(g, 0, CH - 26); comma_(g, k, CH - 26); g.sb(28, 26)
def quotedblleft(g): k = 172 * g.x; comma_(g, 0, 0); comma_(g, k, 0); g.flip(k / 2, CH / 2 - 46); g.sb(26, 28)
def quotesingle(g): w = g.v; g.p((-w * .54, CH + 24), (w * .54, CH + 24), (w * .30, 452), (-w * .30, 452)); g.sb(48, 48)
def quotedbl(g):
    w = g.v
    for k in (0, 170 * g.x): g.p((k - w * .54, CH + 24), (k + w * .54, CH + 24), (k + w * .3, 452), (k - w * .3, 452))
    g.sb(48, 48)
def exclam(g): w = g.cv; dot(g, 0, 54, g.v * .62); g.p((-w * .56, CH), (w * .56, CH), (w * .31, 196), (-w * .31, 196)); g.sb(60, 60)
def question(g):
    x = g.x; g.s([(22, 574, 52, .92), (172 * x, g.ctop, 0, 1), (324 * x, 530, -90, 1.02), (236 * x, 366, -138, .98), (164 * x, 196, -90, .95)], a=108, b=0); dot(g, 164 * x, 54, g.v * .62); g.sb(26, 28)
def parenleft(g): g.s([(150, 786, 228, .84), (0, 294, -90, 1.0), (150, -198, -48, .84)], a=0, b=0); g.sb(44, 18)
def parenright(g): parenleft(g); g.flip(75); g.sb(18, 44)
def hyphen(g): g.bar(0, 226 * g.x, 292, g.h); g.sb(40, 40)
def endash(g): g.bar(0, 470 * g.x, 290, g.h * .94); g.sb(34, 34)
def emdash(g): g.bar(0, 800 * g.x, 290, g.h * .94); g.sb(34, 34)
def slash(g): w = g.v * .86; g.p((250, 760), (250 + w, 760), (w, -90), (0, -90)); g.sb(14, 14)
def plus(g): m = 210 * g.x; h = g.h; g.bar(0, 2 * m, 345 + h / 2, h); g.p((m - h / 2, 345 + m), (m + h / 2, 345 + m), (m + h / 2, 345 - m), (m - h / 2, 345 - m)); fig(g)
def equal(g): m = 210 * g.x; h = g.h; g.bar(0, 2 * m, 345 + 74 + h / 2, h); g.bar(0, 2 * m, 345 - 74 + h / 2, h); fig(g)
def multiply(g):
    from math import sqrt
    m, c, h = 160 * g.x, 330, g.h / sqrt(2)
    for k in (1, -1): g.p((m - m * k, c + m + h * 0), (m - m * k + h * k, c + m + 0) if 0 else (m - m * k + h * k * .5, c + m + h * .5), (m + m * k + h * k * .5, c - m + h * .5), (m + m * k - h * k * .5, c - m - h * .5), (m - m * k - h * k * .5, c + m - h * .5))
    fig(g)
def less(g): W, h = 390 * g.x, g.h; g.p((0, 345 + h * .52), (W, 545), (W, 545 - h * 1.12), (h * 1.5, 345), (W, 145 + h * 1.12), (W, 145), (0, 345 - h * .52)); fig(g)
def greater(g): less(g); g.flip(195 * g.x); fig(g)
def percent(g):
    x = g.x; k = .84
    for cx, cy in ((0, 508), (430 * x, 182)): g.s([(cx, cy + 158, 180, k), (cx - 122 * x, cy, -90, k), (cx, cy - 158, 0, k), (cx + 122 * x, cy, 90, k)], closed=True)
    w = g.v * .78; g.p((344 * x, CH), (344 * x + w, CH), (86 * x + w * .1, 0), (86 * x - w * .9, 0)); g.sb(32, 32)
def ampersand(g):
    x = g.x; g.s([(556 * x, 398, -100, .92), (470 * x, 150, -128, .95), (214 * x, g.bot, 180, 1), (0, 182, 90, 1.04), (150 * x, 366, 38, .96), (322 * x, 540, 90, .98), (214 * x, g.ctop, 180, 1), (98 * x, 548, -90, .98), (220 * x, 340, -52, 1.02), (520 * x, -16, -46, 1.04)], a=0, b=0); g.sb(40, 18)
def asterisk(g):
    from math import cos, sin, pi
    for k in range(5): a = pi / 2 + 2 * pi * k / 5; c, s, r, w = cos(a), sin(a), 176, g.v * .44; g.p((0 - s * w * .4, 530 + c * w * .4), (c * r - s * w, 530 + s * r + c * w), (c * r + s * w, 530 + s * r - c * w), (s * w * .4, 530 - c * w * .4))
    g.sb(34, 34)
def periodcentered(g): dot(g, 0, 300, g.v * .62); g.sb(60, 60)
def ellipsis(g):
    for k in range(3): dot(g, k * 212, 54, g.v * .62)
    g.sb(54, 54)
def macron(base, w, y, dx=0):
    """Long vowels of Indian names: the letter with a level stroke above."""
    def f(g):
        base(g); q = g.shape(); a, _, b, _ = q.bounds; m = (a + b) / 2 + dx; g.p((m - w, y), (m + w, y), (m + w, y - g.h * .8), (m - w, y - g.h * .8))
    return f
def imacron(g): g.stem(0, 0, XH, .95); g.p((-112, 668), (112, 668), (112, 668 - g.h * .8), (-112, 668 - g.h * .8)); g.sb(0, 20)
def eacute(g): e(g); g.p((210, 584), (292, 584), (402, 742), (276, 742))


MARKS = {'.': period, ',': comma, ':': colon, ';': semicolon, '!': exclam, '?': question, "'": quotesingle, '"': quotedbl, '’': quoteright, '‘': quoteleft, '“': quotedblleft, '”': quotedblright,
         '(': parenleft, ')': parenright, '-': hyphen, '–': endash, '—': emdash, '/': slash, '&': ampersand, '%': percent, '+': plus, '*': asterisk, '<': less, '>': greater, '=': equal, '×': multiply, '·': periodcentered, '…': ellipsis}
FIGS = dict(zip('0123456789', (zero, one, two, three, four, five, six, seven, eight, nine)))
ODD = {'g': g_, 'x': x_, 'O': O_, 'R': R_}
LONG = {'ā': macron(a, 128, 668, 6), 'ī': imacron, 'ū': macron(u, 128, 668), 'é': eacute, 'Ā': macron(A, 150, 838), 'Ī': macron(I, 110, 838), 'Ū': macron(U, 150, 838)}


def letters():
    d = {c: globals()[c] for c in 'abcdefhijklmnopqrstuvwyzABCDEFGHIJKLMNPQSTUVWXYZ'}; d.update(ODD); d.update(FIGS); d.update(MARKS); d.update(LONG); return d


def make(cls, table, *a):
    glyphs, chars = {}, {}
    for c, fn in table.items():
        n = c if c.isascii() and c.isalpha() else 'u%04X' % ord(c); g = cls(*a); fn(g); glyphs[n] = g; chars[c] = n
    return glyphs, chars


def pairs(chars):
    lo, up = 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; P = [(a, b) for a in up for b in lo + up + '.,’-'] + [(a, b) for a in 'rftvwykxceo' for b in lo + '.,’-'] + [(a, b) for a in 'abdghijlmnpqsuz' for b in 'tvwy’'] + [(a, b) for a in '“‘(' for b in up + lo] + [(a, b) for a in '’' for b in 'sdtrlvAJ'] + [(a, b) for a in '.,' for b in '”’']
    return [(chars[a], chars[b]) for a, b in P]


def write():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out = os.path.join(root, 'assets', 'fonts'); os.makedirs(out, exist_ok=True)
    for bold, style, wt, name in ((0, 'Regular', 500, 'bharat-text'), (1, 'Bold', 700, 'bharat-text-bold')):
        if len(sys.argv) > 1 and str(bold) not in sys.argv[1]: continue
        glyphs, chars = make(Text, letters(), bold); glyphs['_space'] = 236
        sh = {n: None for n in glyphs if n != '_space'}
        for n in sh: g = glyphs[n]; q = g.shape(); x0, _, x1, _ = q.bounds; sh[n] = (q, g.lsb - x0 if g.adv is None else (g.adv - x1 + x0) / 2 - x0 + g.lsb, g.adv or x1 - x0 + g.lsb + g.rsb)
        k = optical(sh, pairs(chars), -200, 760, 186 if not bold else 176)
        build('Bharat Text', style, wt, glyphs, chars, os.path.join(out, name + '.woff2'), 900, -240, CH, XH, k)


if __name__ == '__main__': write()
