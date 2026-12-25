"""Living birds, in the manner of beasts.py: every flight feather is its own, the feet stay where they are planted, the head is held still in the air while the body walks on.

    python3 tools/blender/fowl.py <outdir> <name>:<d> | <name>:pack | <name> | install       as beasts.py, whose rendering and packing it uses
    python3 tools/blender/fowl.py <outdir> <name> look                                      quick pictures without rendering (VIEW=side or 0..7, ANIM=...)

Sizes in metres; `tall` is how many tiles a metre is (birds stand a little larger than life, or nobody would see them). The bird looks along +X, +Y is its left, Z is up.
A pose: neck [(x, z)...] from the breast to the head, yaw and pitch of the head, tilt of the body, feet [(x, z)] left and right, up, tail (degrees), flap (arm, hand, back).
"""
from beasts import *
import beasts, moves_beasts
from core import OUT, WHAT

A_ = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
ease = lambda t: t * t * (3 - 2 * t)
col = lambda h: C_(h) if isinstance(h, str) else np.asarray(h, float)
def blend(a, b, w): w = np.asarray(w, float)[..., None]; return a * (1 - w) + b * w


# ------------------------------------------------------------------ what a bird is made of
class Pile:
    """Collects surfaces with a colour at every corner. Two kinds: feathers and skin, and what shines (eyes, beak)."""
    def __init__(self): self.v, self.f, self.c, self.n = [[], []], [[], []], [[], []], [0, 0]

    def add(self, v, f, c, shine=0):
        v = np.asarray(v, float).reshape(-1, 3); c = np.broadcast_to(np.asarray(c, float), v.shape); n = self.n[shine]
        self.v[shine].append(v); self.c[shine].append(c); self.f[shine] += [tuple(i + n for i in q) for q in f]; self.n[shine] += len(v)

    def sheet(self, P, c, shine=0, closed=False):
        """A grid of points (rows, columns, 3)."""
        a, b = P.shape[:2]; m = b if closed else b - 1; f = [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(m)]
        self.add(P.reshape(-1, 3), f, c if np.ndim(c) == 1 else np.asarray(c).reshape(-1, 3), shine)

    def loft(self, path, w, h, c, side=(0, 1, 0), seg=18, shine=0, twist=None):
        """A round body along a path; w, h: half width and half depth at each point. c: a colour, or a function of (how far along 0..1, angle: 90 degrees is the top, points)."""
        p = np.asarray(path, float); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; s = np.asarray(side, float); g = np.arange(seg) * 2 * math.pi / seg; rows, S_ = [], []
        for i, t in enumerate(T):
            s = unit(s - t * (s @ t))
            if twist is not None: s = unit(s + twist[0] * twist[1][i]); s = unit(s - t * (s @ t))
            u = np.cross(t, s); rows.append(p[i] + np.outer(np.cos(g) * w[i], s) + np.outer(np.sin(g) * h[i], u)); S_.append(s)
        P = np.array(rows); k = np.linspace(0, 1, len(p))[:, None].repeat(seg, 1); self.sheet(P, c(k, np.broadcast_to(g, k.shape), P) if callable(c) else c, shine, True); return P

    def egg(self, p, size, c, m=np.eye(3), shine=0, seg=10):
        n = seg // 2 + 2; a = np.linspace(.001, math.pi - .001, n)[:, None]; g = np.arange(seg)[None] * 2 * math.pi / seg; q = np.stack([np.cos(a) * np.ones_like(g), np.sin(a) * np.cos(g), np.sin(a) * np.sin(g)], -1) * size; self.sheet(np.asarray(p) + q @ np.asarray(m), c, shine, True)

    def rod(self, pts, r, c, seg=6, shine=0): r = np.broadcast_to(r, len(pts)); self.loft(pts, r, r, c, (0, 1, .01) if abs(unit(np.subtract(pts[-1], pts[0]))[1]) < .9 else (1, 0, 0), seg, shine)

    def blade(self, p, d, long, wide, up, c, edge=None, tip=None, bend=0., shape=(.55, 1., .72), n=9, tint=1.):
        """One feather from p along d: bend lets its end sink (against `up`); shape: how wide at the quill, two thirds out and at the end; edge, tip: other colours there."""
        d, up = unit(d), np.asarray(up, float); up = unit(up - d * (up @ d)); s = np.cross(up, d); t = np.linspace(0, 1, n); w = np.interp(t, (0, .62, .90, .97, 1), (shape[0], shape[1], shape[1] * .5 + shape[2] * .5, shape[2] * .72, .12)) * wide / 2
        x = np.array([-1, -.62, 0, .62, 1.]); P = np.asarray(p) + d * (t * long)[:, None, None] + s * (w[:, None] * x)[..., None] + up * ((-.18 * w[:, None] * x * x) - bend * (t * t * long)[:, None])[..., None]
        c = col(c) * tint; C = np.broadcast_to(c, P.shape).copy()
        if tip is not None: C = blend(C, col(tip) * tint, np.broadcast_to(np.clip((t - .74) / .16, 0, 1)[:, None], P.shape[:2]))
        if edge is not None: C = blend(C, col(edge) * tint, np.broadcast_to((abs(x) > .9) * 1., P.shape[:2]))
        C[:, 2] *= .80; self.sheet(P, C); return P[-1, 2]

    def eye_spot(self, p, n, up, r, rings, long=1.):
        """Rings of colour, one within the other."""
        n = unit(n); up = unit(np.asarray(up) - n * (np.asarray(up) @ n)); s = np.cross(up, n); g = np.arange(12) * 2 * math.pi / 12; e = np.outer(np.cos(g) * long, up) + np.outer(np.sin(g), s)
        for k, (q, c, dx) in enumerate(rings): o = np.asarray(p) + n * .0022 * (k + 1) + up * dx * r; self.add(np.vstack([o, o + e * r * q]), [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], col(c))

    def done(self): return [np.vstack(q) if q else np.zeros((0, 3)) for q in self.v], self.f, [np.vstack(q) if q else np.zeros((0, 3)) for q in self.c]


def scales(k, a, rows, round_, dark=.72, soft=.25):
    """Small feathers lying over each other like tiles: a factor for the colour, dark along every rounded edge."""
    r = k * rows; row = np.floor(r); y = r - row; x = (a / (2 * math.pi) * round_ + .5 * (row % 2)) % 1 - .5; e = y - (1 - 2.2 * x * x) * .5; e = np.where(e < 0, e + 1, e); return 1 - (1 - dark) * np.clip((e - (1 - soft)) / soft, 0, 1) + .10 * (1 - e) - .05


# ------------------------------------------------------------------ the kinds
# body: from the tail to the breast (x, z, half width, half depth), before tilting; its origin is `z` above the ground. neck: from the breast to the head (x, z, radius).
HEN = dict(tall=.86, z=.205, tilt=8, body=[(-.150, .062, .010, .012), (-.125, .046, .036, .036), (-.085, .022, .060, .062), (-.03, .000, .074, .078), (.03, -.008, .076, .082), (.075, .002, .064, .072), (.105, .022, .045, .052)],
    neck=[(.070, .018, .060), (.098, .075, .043), (.108, .128, .030), (.112, .166, .0245)], hr=.0265, beak=(.026, .011, .25), beakcol='#b98d42', eye=(.0066, '#1a0c06'), legs=(.036, .0082, .046), legcol='#b08a3a', hip=(-.004, -.03), thigh=(.034, .052),
    wing=dict(at=(.074, .012), to=(-.150, .030), deep=.058, out=.012), stride=.24, lift=.045, bob=.016, px=(72, 60, 24, 40), colours=40)
COCK = dict(HEN, tall=.86, z=.275, tilt=17, body=[(-.150, .060, .012, .014), (-.120, .046, .040, .040), (-.08, .022, .062, .064), (-.02, .000, .074, .080), (.04, -.004, .076, .084), (.085, .008, .062, .070), (.115, .030, .042, .050)],
    neck=[(.080, .030, .064), (.112, .110, .050), (.122, .180, .035), (.128, .232, .0265)], hr=.0285, beak=(.028, .012, .3), legs=(.040, .0095, .052), legcol='#b5963f', thigh=(.038, .066), wing=dict(at=(.080, .014), to=(-.150, .026), deep=.058, out=.012), stride=.30, lift=.055, bob=.018, px=(88, 70, 30, 46), colours=48)
PEACOCK = dict(tall=.64, z=.44, tilt=6, body=[(-.27, .070, .020, .024), (-.22, .058, .072, .062), (-.14, .030, .108, .102), (-.03, .004, .124, .124), (.07, -.004, .118, .126), (.145, .020, .088, .100), (.185, .050, .060, .072)],
    neck=[(.135, .045, .090), (.190, .135, .062), (.196, .245, .043), (.200, .345, .034), (.206, .420, .0295)], hr=.0345, beak=(.044, .012, .35), beakcol='#8f8676', eye=(.0085, '#120a06'), legs=(.056, .0115, .080), legcol='#857a66', hip=(-.03, -.06), thigh=(.052, .090),
    wing=dict(at=(.105, .030), to=(-.290, .034), deep=.088, out=.016), stride=.42, lift=.085, bob=.026, px=(166, 114, 66, 80), colours=72)
PEAHEN = dict(PEACOCK, tall=.62, z=.40, tilt=8, px=(92, 72, 30, 48), colours=52)
EGRET = dict(tall=.80, z=.285, tilt=20, body=[(-.150, .020, .010, .012), (-.125, .014, .030, .032), (-.07, .004, .050, .054), (.00, .000, .058, .064), (.06, .002, .048, .054), (.10, .014, .030, .036)],
    neck=[(.075, .020, .040), (.120, .040, .027), (.122, .095, .0190), (.092, .150, .0165), (.100, .205, .0160), (.126, .236, .0175)], hr=.0232, beak=(.062, .0100, .05), beakcol='#c08a2c', eye=(.0052, '#2a200c'), legs=(.026, .0072, .058), legcol='#1f1c17', hip=(-.01, -.03), thigh=(.024, .050),
    wing=dict(at=(.066, .012), to=(-.165, .012), deep=.046, out=.009, len=.47, chord=.175, n=(9, 10), slim=.050), stride=.30, lift=.075, bob=.022, px=(84, 64, 34, 36), flyz=.0, trail=1, colours=36)
CROW = dict(tall=.80, z=.150, tilt=16, body=[(-.150, .026, .010, .012), (-.120, .020, .032, .032), (-.06, .006, .052, .054), (.00, .000, .058, .062), (.05, .002, .050, .056), (.088, .014, .036, .042)],
    neck=[(.066, .016, .043), (.094, .052, .034), (.112, .086, .0275)], hr=.0275, beak=(.052, .0150, .30), beakcol='#17161a', eye=(.0058, '#2c241c'), legs=(.028, .0068, .036), legcol='#17151a', hip=(-.004, -.02), thigh=(.026, .042),
    wing=dict(at=(.064, .012), to=(-.215, .020), deep=.044, out=.009, len=.42, chord=.165, n=(9, 10), slim=.050), stride=.20, lift=.035, bob=.012, px=(76, 58, 30, 32), flyz=.0, colours=36)
PARAKEET = dict(tall=.88, z=.10, tilt=3, body=[(-.105, .006, .008, .009), (-.080, .004, .022, .022), (-.035, .000, .035, .035), (.015, -.002, .038, .039), (.055, .002, .031, .032), (.075, .005, .025, .026)],
    neck=[(.050, .003, .029), (.078, .008, .0245), (.098, .012, .0225)], hr=.0235, beak=(.017, .0125, .9), beakcol='#a02a1c', eye=(.0045, '#1a0c06'), legs=(.02, .004, .02), legcol='#6a665c', wing=dict(at=(.045, .010), to=(-.12, .01), deep=.03, out=.006, len=.245, chord=.090, n=(8, 10), slim=.027), px=(44, 44, 22, 24), flyz=0, colours=36)
KITE = dict(tall=.62, z=.10, tilt=1, body=[(-.215, .010, .014, .014), (-.175, .008, .036, .034), (-.09, .002, .058, .054), (.00, .000, .070, .064), (.08, .002, .062, .058), (.125, .008, .046, .045)],
    neck=[(.090, .004, .052), (.140, .010, .043), (.178, .013, .0365)], hr=.0375, beak=(.030, .014, 1.), beakcol='#2b2622', eye=(.0070, '#1c1008'), legs=(.03, .006, .03), legcol='#a88a3c', wing=dict(at=(.085, .014), to=(-.2, .02), deep=.05, out=.01, len=.74, chord=.245, n=(11, 10), slim=.066), px=(80, 66, 40, 38), flyz=0, colours=44)

INK, STEEL = '#0d0d12', '#23283a'
TRAIN = ('#2c5a2e', '#48702f', '#2a5a4a', '#5d7434')


# ------------------------------------------------------------------ their colours: along the body k 0 (tail) .. 1 (breast), angle a (90 degrees is the back)
def coat(name, k, a, P):
    top = np.sin(a); one = np.ones(k.shape + (3,)); hue = lambda h: one * C_(h)
    if name == 'hen': c = blend(hue('#5e3a1d'), hue('#8a5e36'), np.clip(-top * .9 + (k - .7), 0, 1)); return c * scales(k, a, 13, 13, .55)[..., None]
    if name == 'cock': c = blend(hue('#6a2413'), hue('#17191c'), np.clip(.5 - 1.6 * top, 0, 1)); c = blend(c, hue('#b0702a'), np.clip((.34 - k) * 6, 0, 1) * np.clip(top + .5, 0, 1)); return c * scales(k, a, 12, 13, .62)[..., None]
    if name == 'peacock': c = blend(hue('#123a72'), hue('#0f2a3a'), np.clip(.2 - top, 0, 1)); c = blend(c, hue('#15503e'), np.clip((.35 - k) * 5, 0, 1)); g = blend(hue('#7c8a34'), hue('#2f6a34'), np.clip(k * 1.5, 0, 1)); c = blend(c, g, np.clip(top * 3 - .9, 0, 1) * np.clip((.80 - k) * 7, 0, 1)); return c * scales(k, a, 17, 17, .50)[..., None]
    if name == 'peahen': c = blend(hue('#6a5238'), hue('#b7a582'), np.clip(-top * 1.3 + .1 - np.clip(k - .85, 0, 1) * 3, 0, 1)); return c * scales(k, a, 15, 15, .70)[..., None]
    if name == 'egret': return hue('#cfcabb') * scales(k, a, 9, 9, .88)[..., None]
    if name == 'crow': c = blend(hue('#0b0b10'), hue('#15151b'), np.clip((k - .74) * 6, 0, 1)); return c * scales(k, a, 9, 10, .75)[..., None]
    if name == 'parakeet': return blend(hue('#4f8a2c'), hue('#8aa646'), np.clip(-top, 0, 1)) * scales(k, a, 9, 9, .82)[..., None]
    return blend(hue('#4a3524'), hue('#6b4d33'), np.clip(-top, 0, 1)) * scales(k, a, 13, 12, .62)[..., None]


def collar(name, k, a, P):
    """The neck, k 0 at the breast, 1 at the head."""
    one = np.ones(k.shape + (3,)); hue = lambda h: one * C_(h); strands = 1 - .24 * (np.sin(a * 7 + k * 5) > .35); top = np.sin(a)
    if name == 'hen': return blend(hue('#744822'), hue('#a4702c'), np.clip(k * 1.5, 0, 1)) * (strands * scales(k, a, 7, 9, .60))[..., None]
    if name == 'cock': return blend(hue('#8a3412'), hue('#cf9234'), np.clip(k * 1.3, 0, 1)) * (1 - .34 * (np.sin(a * 8 + k * 3) > .25))[..., None]
    if name == 'peacock': c = blend(hue('#123f82'), hue('#1c57a6'), np.clip(k * 1.6, 0, 1)); c = blend(c, hue('#177684'), .55 * np.clip(np.sin(k * 7 + a) - .2, 0, 1)); return c * scales(k, a, 13, 9, .72)[..., None]
    if name == 'peahen': c = blend(hue('#2f5a40'), hue('#6a5a40'), np.clip((k - .55) * 4, 0, 1)); c = blend(c, hue('#6a5238'), np.clip((.22 - k) * 5, 0, 1)); c = blend(c, hue('#c0b296'), np.clip((k - .55) * 5, 0, 1) * np.clip(-top * 2.2, 0, 1)); return c * scales(k, a, 10, 9, .66)[..., None]
    if name == 'egret': return hue('#d2cdbf')
    if name == 'crow': return blend(hue('#15151b'), hue('#0b0b10'), k) * scales(k, a, 5, 8, .85)[..., None]
    if name == 'parakeet': return hue('#5e9a34')
    return blend(hue('#4e3826'), hue('#6d543c'), k) * strands[..., None]


FACE = dict(hen='#9a642a', cock='#c8862f', peacock='#1c57a6', peahen='#6b4a30', egret='#d2cdbf', crow='#0a0a0e', parakeet='#62a038', kite='#735a42')
WINGS = dict(     # upper side: coverts, their edges, flight feathers, their edges, end; then the under side
    hen=('#583418', '#96683a', '#452812', '#70492a', '#20130b', '#6a4c30'), cock=('#6e2411', '#8a3a18', '#8a4a1e', '#b87a38', '#22130c', '#4a3020'), peacock=('#a3906a', '#1c1710', '#70452a', '#8d6242', '#2e2018', '#6a5a44'), peahen=('#6b5338', '#a08a66', '#5c452f', '#7d6648', '#30241a', '#8a7658'),
    egret=('#cdc8b9', '#a9a698', '#d2cdbf', '#aaa79b', '#cfcabc', '#b9b5a8'), crow=('#0c0c12', '#1e2030', '#09090d', '#1a1c2a', '#07070a', '#101016'), parakeet=('#5b9632', '#3f7226', '#3a6e34', '#7f9a3c', '#26402a', '#6f8a5a'), kite=('#5a4129', '#8a6a46', '#33251a', '#57422d', '#15100c', '#6e543a'))


def comb(q, name, e, d, s, u, r):
    """The red of the fowl: comb, wattles, face."""
    big = name == 'cock'; red, deep = C_('#ad2416'), C_('#8a1c12'); n = 5 if big else 4; h = r * (1.25 if big else .80); m = np.stack([d, s, u])
    for k in range(n): t = k / (n - 1); b = e + d * r * (.95 - 1.75 * t) + u * r * (.72 + .22 * math.sin(math.pi * t)); up = unit(u - d * (.18 + .55 * t)); q.loft([b - up * h * .2, b + up * h * .25, b + up * h * (.62 + .38 * math.sin(math.pi * (t * .8 + .15)))], [r * .20, r * .17, r * .05], [r * .36, r * .27, r * .06], red, s, 8)
    if big: q.egg(e + u * r * .86 - d * r * .10, (r * 1.05, r * .20, r * .42), red, m)
    for y in (1, -1): q.egg(e + d * r * .62 + s * y * r * .22 - u * r * (1.25 if big else .92), (r * .30, r * .15, r * (.72 if big else .46)), deep, m, seg=8); q.egg(e + d * r * .42 + s * y * r * .62, (r * .52, r * .34, r * .46), C_('#a83a26'), m, seg=8)


def head(q, name, S, e, d, s, u, call=0.):
    r = S['hr']; m = np.stack([d, s, u]); c = C_(FACE[name]); L, w, hook = S['beak']; bc = C_(S['beakcol'])
    def skull(k, a, P):
        one = np.ones(k.shape + (3,)); C = one * c; f = np.sin(a)
        if name == 'peahen': C = blend(C, one * C_('#c4b698'), np.clip(-f * 3, 0, 1)); C = blend(C, one * C_('#c4b698'), ((f > .15) & (f < .55) & (k > .35)) * .8)
        if name == 'peacock': C = blend(C, one * C_('#0b1420'), ((abs(f) < .22) & (k > .30)) * 1.); C = blend(C, one * C_('#c9c5b8'), ((((f > .22) & (f < .62)) | ((f < -.22) & (f > -.72))) & (k > .42)) * 1.)
        if name == 'kite': C = blend(C, one * C_('#2a1c12'), ((f > -.25) & (f < .35) & (k < .75)) * .75)
        if name == 'parakeet': C = blend(C, one * C_('#15180f'), ((k < .16) & (f < .2)) * 1.); C = blend(C, one * C_('#b0485a'), ((k < .16) & (f >= .2) & (f < .8)) * .8); C = blend(C, one * C_('#15180f'), ((k > .72) & (f < -.3)) * 1.)
        return C
    t = np.linspace(-1, 1, 15); q.loft(e + d * (t * r * 1.18)[:, None], r * .90 * np.sqrt(np.clip(1 - np.abs(t) ** 2.3, .004, 1)), r * .98 * np.sqrt(np.clip(1 - np.abs(t) ** 2.4, .004, 1)), skull, s, 24)
    gape = R(26) * call
    for j, (turn, k) in enumerate(((gape * .5, 1.), (-gape, .86))):
        b = d * math.cos(turn) + u * math.sin(turn); v = u * math.cos(turn) - d * math.sin(turn); o = e + d * r * .84 - u * r * (.10 + .13 * j); t = np.linspace(0, 1, 7)
        q.loft(o + np.outer(t * (L + r * .3) * k, b) - np.outer(t ** 2.6 * L * hook * (.42 if j == 0 else .1), v), w * (1 - .93 * t ** 1.4) * .82, w * (1 - .93 * t ** 1.5) * (.62 if j else .85), bc * (1. if j == 0 else .8), s, 8, 1)
    if name == 'kite': q.egg(e + d * r * 1.0 - u * r * .02, (r * .30, r * .32, r * .26), C_('#b0923e'), m, seg=8)
    er, ec = S['eye']
    for y in (1, -1):
        p = e + d * r * .40 + s * y * r * .80 + u * r * .20
        if name in ('parakeet', 'egret'): q.egg(p - s * y * er * .5, (er * 1.7, er, er * 1.6), C_('#b06a3a' if name == 'parakeet' else '#a99a4c'), m, seg=8)
        q.egg(p, (er, er * .8, er), C_(ec), m, 1, 8)
    if name in ('hen', 'cock'): comb(q, name, e, d, s, u, r)
    if name in ('peacock', 'peahen'):
        for k in range(6): a = (k / 5 - .62) * 1.25; b = e + u * r * .82 - d * r * .15; t = b + unit(u * math.cos(a) + d * math.sin(a)) * r * 2.05; q.rod([b, (b + t) / 2, t], r * .075, C_('#26382f'), 4); q.egg(t, (r * .26, r * .13, r * .30), C_('#1d5f86' if name == 'peacock' else '#3f6a4a'), m, seg=6)


# ------------------------------------------------------------------ wings, tails, trains
def folded(q, name, S, B, prof):
    """The closed wing: small feathers in rows over the shoulder, then the long ones, their ends crossing above the tail."""
    W = S['wing']; cov, ce, fl, fe, tip, _ = (C_(h) for h in WINGS[name]); (x0, z0), (x1, z1) = W['at'], W['to']; nt, nv = 34, 17; t = np.linspace(0, 1, nt)[:, None] * np.ones(nv); v = np.linspace(-1, 1, nv)[None] * np.ones((nt, 1))
    deep = W['deep'] * np.interp(t, (0, .10, .30, .62, .86, 1), (.18, .66, 1., .78, .36, .04)); x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t + deep * v - .10 * W['deep'] * np.sin(math.pi * t); b = np.interp(x, prof[:, 0], prof[:, 2]); bz = np.interp(x, prof[:, 0], prof[:, 1]); bh = np.interp(x, prof[:, 0], prof[:, 3])
    y = np.maximum(b, .022) * np.sqrt(np.clip(1 - ((z - bz) / np.maximum(bh * 1.12, .03)) ** 2, .06, 1)); y = np.maximum(y, np.interp(t, (0, .75, 1), (0, .62, .20)) * b.max()) + W['out'] * np.sqrt(np.clip(1 - v * v, 0, 1)) * np.interp(t, (0, .2, .8, 1), (.3, 1, .8, .3))
    row = np.clip(1 - (t - .50 + .10 * v) * 14, 0, 1); C = np.broadcast_to(cov, x.shape + (3,)); sc = scales(t * .52, v * 1.9, 11, 7, 0., .34); C = blend(C, ce, np.clip((.93 - sc) * 1.15, 0, .85))
    if name == 'peacock': C = blend(np.broadcast_to(cov, C.shape), ce, (np.sin(t * 46 + 2.2 * np.sin(v * 5 + t * 9)) > .25) * .88)
    if name == 'cock': C = blend(C, C_('#141a10'), np.clip(1 - abs(t - .40 + .10 * v) * 14, 0, 1))
    line = (v * 4.6 + 1.2 * t) % 1; F = blend(np.broadcast_to(fl, C.shape), fe, (line > .72) * .9); F = F * (1 - .45 * (line < .16))[..., None]; F = blend(F, tip, np.clip((t - .80) * 6, 0, 1)); C = blend(F, C, row); C = C * (1 - .30 * np.clip((-v - .72) * 4, 0, 1))[..., None]
    for s in (1, -1): q.sheet(B(np.stack([x, s * y, z], -1)), C)


def spread(q, name, S, P, root, s, Rm):
    """The open wing. flap: the arm's rise, the hand's rise beside it, how far the hand is swept back (degrees); shut 0..1: how far the hand is drawn in."""
    W = S['wing']; L, ch, (ns, np_) = W['len'], W['chord'], W.get('n', (8, 9)); slim = W.get('slim', .05); a1, a2, sw = (R(k) for k in P['flap']); shut = P.get('shut', 0.); cov, ce, fl, fe, tip, under = (C_(h) for h in WINGS[name])
    arm = unit(A_(.30, s * math.cos(a1), math.sin(a1))); ahead = L * .40; E = root + arm * ahead; hs = R(12) + sw + R(38) * shut; h = unit(A_(-math.sin(hs), s * math.cos(hs) * math.cos(a1 + a2), math.cos(hs) * math.sin(a1 + a2))); T = E + h * L * .24
    n1 = unit(np.cross(A_(1, 0, 0), arm) * s); n2 = unit(np.cross(A_(1, 0, 0), h) * s); back = unit(A_(-1, 0, 0) + .10 * arm); fan = R(W.get('fan', 74)) * (1 - .55 * shut); Q = lambda p: p @ Rm.T if Rm is not None else p
    def quill(p, d, long, w, up, i, c, e, t_, low=0): q.blade(Q(p + up * (.0011 * (i % 2) - .0035 * low)), Q(d), long, w, Q(up), c, e, t_, bend=.05, shape=(.6, 1., .8), tint=1 - .07 * (i % 2))
    for i in range(ns):                                        # on the arm: broad, all pointing back
        t = i / (ns - 1); p = root * (1 - t) + E * t; long = ch * (1.0 + .04 * math.sin(math.pi * t)); d = back + arm * .12 * t; quill(p, d, long, L * .40 / ns * 2.1, n1, i, fl, fe, tip); quill(p, d, long * .97, L * .40 / ns * 2.0, n1, i, under, None, None, 1)
    for i in range(np_):                                       # on the hand: from pointing back to pointing out
        t = i / (np_ - 1); p = E * (1 - t) + T * t; a = fan * t ** .92; d = back * math.cos(a) + h * math.sin(a); d = d + n2 * .05 * t; far = L * .60; long = ch * 1.03 * (1 - t) + far * t + .16 * far * math.sin(math.pi * t); long *= 1 - .10 * (t > .95); w = slim * (1.25 - .35 * t)
        quill(p, d, long, w, n2, i, fl, fe, tip); quill(p, d, long * .97, w * .96, n2, i, under if not (name == 'kite' and .25 < t < .95) else C_('#a08a68'), None, None if name != 'kite' else tip, 1)
    for layer, (k, n) in enumerate(((.66, 11), (.44, 10), (.24, 9))):      # three rows of small feathers over the quills
        for i in range(n):
            t = i / (n - 1); on = t < .60; g = t / .6 if on else (t - .6) / .4; p = root * (1 - g) + E * g if on else E * (1 - g) + T * g; up = n1 if on else n2; a = 0 if on else fan * .80 * g; d = back * math.cos(a) + h * math.sin(a); q.blade(Q(p + up * (.004 + .004 * layer)), Q(d), ch * k * (1 - .25 * t), L * .064 / n * 11 * 1.25, Q(up), cov * (1 + .10 * layer), ce, None, bend=.03, shape=(.8, 1, .9), n=6)
            if layer == 0: q.blade(Q(p - up * .007), Q(d), ch * k * (1 - .25 * t), L * .08, Q(up), under * .82, None, None, bend=-.02, shape=(.8, 1, .9), n=5)
    q.rod([Q(root - arm * .02), Q(root * .5 + E * .5 + A_(.012, 0, 0)), Q(E + A_(.006, 0, 0)), Q(T)], np.array([.030, .024, .018, .006]) * L / .47, cov, 8)


def tail(q, name, S, P, B, a0, sway=0.):
    """The tail feathers, spread like a fan of cards: how many, how long, how wide, half the spread, how steep (degrees)."""
    n, L, w, wide, rise, c, e, t_ = dict(hen=(12, .155, .040, 20, 44, '#4a2c18', '#2a190f', '#1a110c'), peahen=(12, .33, .058, 9, -7, '#5b452e', '#3a2b1d', '#a89470'), egret=(8, .095, .032, 11, -2, '#cfcabb', '#aaa79b', None), crow=(11, .185, .038, 9, -5, '#09090d', '#1a1c2a', None), parakeet=(8, .27, .018, 4, 1, '#4c8a34', '#38708a', '#5a8f9a'), kite=(12, .29, .046, 17, 0, '#5f452c', '#3c2b1c', '#1f160f'))[name]
    wide = P.get('spread', wide); rise = P.get('tail', 0) + rise
    if 'flap' in P: wide = P.get('spread', wide * (1.6 if name != 'parakeet' else 1.5))
    for i in range(n):
        x = 2 * i / (n - 1) - 1; a = R(wide) * x + sway; t = R(rise - 5 * abs(x)); k = {'kite': .80 + .20 * abs(x), 'parakeet': 1 - .58 * abs(x)}.get(name, 1 - .10 * abs(x) ** 2)
        d = A_(-math.cos(a) * math.cos(t), math.sin(a) + x * .01, math.sin(t) * math.cos(a)); up = A_(math.sin(t), -x * .35, math.cos(t)); tw = R(P.get('twist', 0)); up = up * math.cos(tw) + np.cross(d, up) * math.sin(tw)
        q.blade(B(a0 + A_(0, x * .016, -abs(x) * .010 - .0012 * (i % 2))), B(d, 1), L * k, w, B(up, 1), c, e, t_, bend=.06, shape=(.5, .9, .85), tint=1 - .10 * (i % 2))


def sickles(q, S, P, B, a0, sway=0.):
    """The cock's tail: short stiff feathers within, then long ones that rise and fall over in a curve."""
    lift = P.get('tail', 0)
    for i in range(10): x = i / 9 * 2 - 1; t = R(56 + lift); q.blade(B(a0), B(A_(-math.cos(t), x * .20 + sway, math.sin(t)), 1), .17, .042, B(A_(math.sin(t), x * .5, math.cos(t)), 1), '#141a1c', '#24443e', None, bend=.12)
    for i in range(18):
        x = ((i * 7) % 18) / 17 * 2 - 1; h = 1 - .42 * (i / 17); a = np.linspace(0, 1, 11); th = R(94 + lift) - a * R(150 - 28 * (1 - h)); step_ = .400 * h / 10; X = np.cumsum(-np.cos(th) * step_) ; Z = np.cumsum(np.sin(th) * step_); y = x * (.012 + .085 * a) + sway * a * .3
        C = C_(('#12382f', '#0f2c3c', '#16463a')[i % 3]); w = .034 * np.interp(a, (0, .35, .8, 1), (.4, 1, .8, .08)); T = np.stack([-np.cos(th), 0 * a, np.sin(th)], 1); N_ = np.stack([np.sin(th), 0 * a, np.cos(th)], 1); s_ = np.tile(A_(0, 1, 0), (11, 1)) * .80 + N_ * -.6 * np.sign(x + .01)
        mid = a0 + np.stack([X, y, Z], 1); g = np.array([-1, -.5, 0, .5, 1.]) / 2; Pn = mid[:, None] + s_[:, None] * (w[:, None] * g)[..., None]; col_ = np.broadcast_to(C, Pn.shape).copy(); col_[:, 0] *= .45; col_[:, 1] = C * 1.7 + .012; q.sheet(B(Pn), col_)


OCELLUS = [(1.0, '#8a6a2c', 0), (.80, '#b98a3a', .02), (.60, '#1f8f92', .02), (.36, '#141c56', -.06)]
def train(q, S, P, B, a0, sway=0.):
    """The peacock's train: 150 long feathers. open 0: a mantle trailing behind him; 1: a wheel that leans over him. Behind it the plain tail that holds it up."""
    o = P.get('open', 0.); up_ = ease(min(1, o * 1.25)); wide = ease(max(0, min(1, (o - .12) / .88))); shiver = P.get('shiver', 0.); lean = P.get('lean', 12); lit = .42 + 1.10 * up_; rng = np.random.default_rng(4)
    rings = ((30, 1.20), (27, 1.05), (25, .89), (22, .73), (18, .57), (14, .42)); el = R(-9 + P.get('tail', 0)) * (1 - up_) + R(90 + lean) * up_; axis = A_(-math.cos(el), 0, math.sin(el)); face = A_(math.sin(el), 0, math.cos(el)); Y = A_(0, 1, 0)      # axis: the way the middle feather points; face: the side with the eyes
    for ring, (n, L) in enumerate(rings):
        for i in range(n):
            u = 2 * (i + .5 * (ring % 2) + .25) / n - 1; j = rng.random(3); a = u * R(4.0 + 114 * wide) * (1 + (1 - wide) * .5 * (j[2] - .5)) + sway * (1 - wide); L_ = L * (1 + (.035 + .20 * (1 - wide)) * (j[0] - .5)) * (1 - .22 * (1 - wide) * abs(u) ** 1.5); d = unit(axis * math.cos(a) + Y * math.sin(a) + face * (.10 * wide * abs(math.sin(a)) + .02 * shiver * math.sin(i * 2.4 + ring)))
            side = u * (.062 + .012 * ring) * (1 - wide); drape = -(u * u) * .075 * (1 - wide); p = a0 + Y * side + face * (.006 * ring + drape + .010) + d * .02; long = L_ - .02; c = blend(C_(TRAIN[(i * 3 + ring) % 4]) * lit, C_(('#a59a35', '#7f9a34', '#b39a3c', '#5f9440')[(i * 3 + ring) % 4]) * 1.5, .75 * up_) * (.80 + .45 * j[1]); nrm = unit(face + Y * u * .7 * (1 - wide) - axis * .0)
            tip = p + d * long; w = .050 + .050 * wide * (L / 1.2) + .012 * (1 - wide)
            low = B(tip)[2]
            if low < .035: d = unit(d + A_(0, 0, (.035 - low) / long)); tip = p + d * long
            q.blade(B(p), B(d, 1), long, w, B(nrm, 1), c * .62, c * 1.35, None, bend=0, shape=(.30, .80, 1.0), n=10)
            if wide > .3: q.blade(B(p - face * .010), B(d, 1), long * .985, w * .95, B(-nrm, 1), '#7d6f55', '#5d513d', None, shape=(.3, .8, 1.), n=6)
            r = (.030 + .016 * L) * (1 + .12 * wide); e = tip - d * r * 1.15
            q.eye_spot(B(e + nrm * .004), B(nrm, 1), B(d, 1), r, [(q_, (C_(h) * .60 if up_ < .3 else C_(g_) * (.9 + .75 * up_)), x_) for (q_, h, x_), g_ in zip(OCELLUS, ('#8f8430', '#b06a24', '#1fb0ac', '#101a6a'))], 1.12)
    for row in range(4):                                                 # the green scales of the back run out over it
        for i in range(9): u = i / 4 - 1 + .125 * (row % 2); a = u * (R(16) + R(96) * wide); d = unit(axis * math.cos(a) + Y * math.sin(a) + face * .06); q.blade(B(a0 + Y * u * .070 * (1 - .8 * wide) + face * (.052 - .040 * u * u * (1 - wide) + .004 * row) - axis * (.10 - .02 * row) * (1 - wide)), B(d, 1), .34 - .055 * row, .062, B(face + Y * u * .6, 1), C_(('#6d7c30', '#52722c', '#7d8636', '#3f6a34')[row]) * lit, C_('#1f3a1c') * lit, C_('#8a8f3c') * lit, bend=.04 * (1 - wide), shape=(.7, 1., .9), n=6)
    for i in range(16 if o < .3 else 26):                                # the outermost have no eye but a forked end
        u = 2 * i / (15 if o < .3 else 25) - 1; a = u * R(5 + 116 * wide) + sway * (1 - wide); d = unit(axis * math.cos(a) + Y * math.sin(a)); p = a0 + Y * u * .07 * (1 - wide) - face * .004
        if B(p + d * 1.25)[2] < .03: d = unit(d + A_(0, 0, (.03 - B(p + d * 1.25)[2]) / 1.25))
        q.blade(B(p), B(d, 1), 1.25, .050, B(face, 1), C_('#3f6a34') * lit, C_('#6f8440') * lit, C_('#8a8a48') * lit, shape=(.3, .5, 1.1), n=8)
    if o > .25:
        for i in range(18): u = i / 17 * 2 - 1; a = u * R(66) * o; d = unit(axis * math.cos(a) + Y * math.sin(a)); q.blade(B(a0 - face * .030), B(d, 1), .46, .070, B(-face, 1), '#8a7a60', '#5a4c3a', '#c0b294', n=6)
        for s in (1, -1):                                              # the red-brown quills of the wings hang and tremble beside it
            for i in range(8): a = R(20 + i * 11 + 4 * shiver); q.blade(B(A_(-.06, s * .115, .03)), B(A_(-math.cos(a) * .8, s * (.35 + .30 * i / 8), -math.sin(a)), 1), .30, .050, B(A_(.2, s, .3), 1), '#7e4a2a', '#9a6440', None, n=6)


# ------------------------------------------------------------------ the whole bird
def build(name, S, P):
    q = Pile(); fly = 'flap' in P and not P.get('stands'); tilt = R(P.get('tilt', S['tilt'] if not fly else S.get('flytilt', 2))); z0 = (S['z'] if not fly else S.get('flyz', S['z'])) + P.get('up', 0); roll = R(P.get('roll', 0)); ct, st = math.cos(tilt), math.sin(tilt)
    Rm = np.array([[ct, 0, -st], [0, 1, 0], [st, 0, ct]]) @ np.array([[1, 0, 0], [0, math.cos(roll), -math.sin(roll)], [0, math.sin(roll), math.cos(roll)]]); o = A_(P.get('x', 0), 0, z0); B = lambda p, way=0: np.asarray(p, float) @ Rm.T + (0 if way else o)
    k = np.array(S['body'], float); prof = spline(k, 6); prof[:, 2:] = np.maximum(prof[:, 2:], .003); prof[:, 3] *= 1 + P.get('breath', 0); prof[:, 2] *= 1 + P.get('fluff', 0); prof[:, 3] *= 1 + P.get('fluff', 0) * .7
    nose = prof[-1]; more = np.array([[nose[0] + nose[3] * .55 * math.sin(a), nose[1], nose[2] * math.cos(a), nose[3] * math.cos(a)] for a in (.5, 1., 1.35, 1.55)]); whole = np.vstack([prof, more]); q.loft(B(np.stack([whole[:, 0], 0 * whole[:, 0], whole[:, 1]], 1)), whole[:, 2], whole[:, 3], lambda k, a, p: coat(name, k, a, p), B((0, 1, 0), 1), 34)
    # the neck: its foot moves with the body, its upper end is where the pose wants it
    nk = P.get('neck', [(x, z) for x, z, _ in S['neck']]); rad = [r for *_, r in S['neck']]; yaw = R(P.get('yaw', 0)); pts = []; n = len(nk); foot = B(A_(nk[0][0], 0, nk[0][1]))
    for i, (x, z) in enumerate(nk):
        t = i / (n - 1); turn = yaw * max(0, t - .35) / .65 * .55; bx = nk[0][0]; dx = x - bx; p = A_(bx + dx * math.cos(turn), dx * math.sin(turn) + P.get('aside', 0) * t * t, z) + o; pts.append(foot if i == 0 else p)
    pts.insert(0, foot - B((rad[0] * .75, 0, rad[0] * .10), 1)); rad.insert(0, rad[0] * .84)      # it begins inside the breast, or its edge would stand up when he bends
    path = spline(np.array(pts), 7); r = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(rad)), rad) * (1 + P.get('ruff', 0) * np.sin(math.pi * np.linspace(0, 1, len(path))) ** 2)
    pt = R(P.get('pitch', S.get('pitch', -6))); d = A_(math.cos(pt) * math.cos(yaw), math.cos(pt) * math.sin(yaw), math.sin(pt)); s = A_(-math.sin(yaw), math.cos(yaw), 0); ro = R(P.get('cock', 0)); u = np.cross(d, s); s, u = s * math.cos(ro) + u * math.sin(ro), u * math.cos(ro) - s * math.sin(ro)
    tw = np.linspace(0, 1, len(path)); q.loft(path, r, r, lambda k, a, p: collar(name, k, a, p), (0, 1, 0), 26, twist=(s, tw * .5)); head(q, name, S, path[-1] + d * S['hr'] * .30 + u * S['hr'] * .12, d, s, u, P.get('call', 0))
    if fly or 'flap' in P:
        W = S['wing']; x, z = W['at']; b = np.interp(x, prof[:, 0], prof[:, 2])
        for y in (1, -1): spread_at(q, name, S, P, A_(x, y * b * .72, z + .016), y, B)
    else: folded(q, name, S, B, prof)
    a0 = A_(k[0][0] + .035, 0, k[0][1] - .004); sway = P.get('swish', 0.)
    if name == 'peacock': train(q, S, P, B, a0 + A_(.03, 0, .02), sway)
    elif name == 'cock': sickles(q, S, P, B, a0, sway)
    else: tail(q, name, S, P, B, a0, sway)
    legs(q, name, S, P, B, fly, o); return q


def spread_at(q, name, S, P, root, y, B):
    """The wing is built as if the body lay level, then turned with it."""
    w = Pile(); spread(w, name, S, P, root, y, None); v, f, c = w.done(); q.add(B(v[0]), f[0], c[0])


def legs(q, name, S, P, B, fly, o):
    wide, r, toe = S['legs']; lc = C_(S['legcol']); hx, hz = S.get('hip', (0, -.02)); tw, tl = S.get('thigh', (.02, .03)); down = C_(dict(hen='#80532f', cock='#1b1c20', peacock='#5a4630', peahen='#a8946e', egret='#c9c4b5', crow='#15151b').get(name, '#6a4c32'))
    if fly and not S.get('trail'): return
    for i, y in enumerate((1, -1)):
        hip = B(A_(hx, y * wide, hz))
        if fly:
            q.rod([hip - A_(.06, 0, 0), hip - A_(.20, 0, .012), hip - A_(.33, 0, .020)], r * .9, lc, 6); e = hip - A_(.33, 0, .020)
            for a in (-.12, 0, .12): q.rod([e, e + A_(-toe, a * toe, -.004)], [r * .7, r * .4], lc, 5)
            continue
        fx, fz = P['feet'][i] if 'feet' in P else (0, 0); f = A_(fx + hx + .012, y * wide * .82, fz + r * .9); D = f - hip; L = np.linalg.norm(D); a = S['z'] * .52; b = S['z'] * .56; L = min(L, (a + b) * .995); c = (a * a + L * L - b * b) / (2 * L); h = math.sqrt(max(0, a * a - c * c)); e = unit(D); side = unit(np.cross(e, A_(0, 1, 0))); side = side if side[0] < 0 else -side; j = hip + e * c + side * h      # the joint above the foot bends backwards
        t = np.linspace(0, 1, 7); q.loft(hip + np.outer(t, j - hip) * .92 + A_(.0, 0, .012), tw * np.array([.7, .95, 1, .82, .56, .36, .22]), tl * np.array([.8, 1, .95, .72, .48, .30, .18]), lambda k, a, p: down * scales(k, a, 5, 8, .7)[..., None], (0, 1, 0), 12)
        q.rod([hip * .3 + j * .7, j, f], [r * 1.25, r * 1.15, r], lc, 7); up = np.clip(fz / .05, 0, 1); drop = -.75 * up
        for a, k in ((-34, .86), (0, 1.), (34, .86), (180, .5)):
            a = R(a * (1 - .75 * up) if k > .6 else a); g = A_(math.cos(a), math.sin(a), 0); m = f + g * toe * k * .5 + A_(0, 0, drop * toe * k * .4 + r * .25 * (1 - up)); q.rod([f, m, f + g * toe * k + A_(0, 0, drop * toe * k - r * .5 * (1 - up))], [r * .95, r * .75, r * .38], lc, 5)
        if name == 'cock': q.rod([f * .72 + j * .28, f * .72 + j * .28 + A_(-.026, 0, .006)], [r * .7, r * .2], lc * 1.1, 5)


# ------------------------------------------------------------------ how they move
def turnto(S, x, z, k=1.):
    """The neck brought so that the head is at (x, z): the foot stays, the curve in between follows. k: how much of its bend it keeps."""
    n = S['neck']; m = len(n); (x0, z0), (x1, z1) = n[0][:2], n[-1][:2]; out = []
    for i, (a, b, _) in enumerate(n): t = i / (m - 1); sx, sz = a - (x0 + (x1 - x0) * t), b - (z0 + (z1 - z0) * t); out.append((x0 + (x - x0) * t + sx * k, z0 + (z - z0) * t + sz * k))
    return out
def between(a, b, t):
    """A pose on the way from one to another."""
    t = ease(t); out = {}
    for k in {**a, **b}:
        if k in ('neck', 'feet'): u, w = a.get(k), b.get(k); out[k] = [(x + (X - x) * t, z + (Z - z) * t) for (x, z), (X, Z) in zip(u, w)] if u and w else (u or w)
        else: u, w = a.get(k, 0 if k not in HOME else HOME[k]), b.get(k, 0 if k not in HOME else HOME[k]); out[k] = u + (w - u) * t
    return out
HOME = {}


class Stroll:
    """The walk. Planted, a foot goes back exactly as the body goes on; twice in a round the head stays where it is in the air and is then thrown forward."""
    def __init__(self, S, neck=None, **k): self.S, self.stride, self.neck, self.k = S, S['stride'], neck or [p[:2] for p in S['neck']], k
    def foot(self, t):
        t %= 1; D = .60; L = self.stride
        if t < D: return L * D * (.5 - t / D), 0.
        u = (t - D) / (1 - D); return L * D * (-.5 + ease(u)), self.S['lift'] * math.sin(math.pi * u ** .85)
    def frame(self, B, t):
        S = self.S; b = (t * 2) % 1; hold = .56; v = self.stride / 2; back = -v * b if b < hold else -v * hold + v * hold * ease((b - hold) / (1 - hold)); back = (back + v * hold / 2) * self.k.get('nod', 1.); up = .010 * S['z'] / .3 * math.cos(4 * math.pi * t); n = len(self.neck)
        nk = [(x + back * (i / (n - 1)) ** 1.5, z - up * (i / (n - 1))) for i, (x, z) in enumerate(self.neck)]; p = dict(neck=nk, feet=[self.foot(t), self.foot(t + .5)], up=up, swish=.10 * math.sin(2 * math.pi * t), **{k: q for k, q in self.k.items() if k != 'nod'}); return p, {}


class Beat:
    """The wing beat: down with the hand bent up by the air and widely spread; up with the wrist leading, the hand drooping and half closed."""
    def __init__(self, up, down, hand, back, lift, stride=1., **k): self.a, self.stride, self.k = (up, down, hand, back, lift), stride, k
    def frame(self, B, t):
        up, down, hand, back, lift = self.a; w = 2 * math.pi * t; c = math.cos(w); a = (up - down) / 2 * c + (up + down) / 2; rise = max(0, -math.sin(w)) ** .8
        return dict(flap=(a, hand * (math.sin(w - .35) if math.sin(w) > 0 else 1.5 * math.sin(w - .1)), back * rise), shut=.75 * rise, up=lift * -math.sin(w - .5), tilt=2 + 3 * math.sin(w), **self.k), {}


def round_(G, n): return [(G, i / n) for i in range(n)]
def rows(*r):
    assert all(len(q) == 16 for q in r), [len(q) for q in r]; return [i for q in r for i in q]
class Moves(dict):
    def __missing__(self, k): return [(Beat(0, 0, 0, 0, 0), 0)]


def looks(S, **k):
    """Standing: 0 at rest, 1 2 the head half and all the way to the left, 3 4 to the right, 5 head on one side, 6 7 the way to the preening, 8 9 preening."""
    x, z = S['neck'][-1][:2]; n0, h = [p[:2] for p in S['neck']], S['neck'][-1][1] - S['neck'][0][1]; g = S['neck'][0]; back = turnto(S, g[0] + .10 * h, g[1] + h * .62, 1.1); low = turnto(S, g[0] - .10 * h, g[1] + h * .42, 1.3); q = [dict(neck=n0, yaw=0), dict(neck=turnto(S, x, z + .02 * h), yaw=32), dict(neck=turnto(S, x - .02 * h, z + .05 * h), yaw=66), dict(neck=turnto(S, x, z + .02 * h), yaw=-32), dict(neck=turnto(S, x - .02 * h, z + .05 * h), yaw=-66),
        dict(neck=turnto(S, x + .03 * h, z + .02 * h), yaw=16, cock=24, pitch=4), dict(neck=back, yaw=95, pitch=-16, aside=.04 * h), dict(neck=low, yaw=140, pitch=-42, aside=.20 * h, fluff=.05), dict(neck=[(a - .03 * h, b - .05 * h) if i > 1 else (a, b) for i, (a, b) in enumerate(low)], yaw=150, pitch=-58, aside=.24 * h, fluff=.07), dict(neck=[(a - .05 * h, b + .01 * h) if i > 1 else (a, b) for i, (a, b) in enumerate(low)], yaw=156, pitch=-46, aside=.24 * h, fluff=.07)]
    return [dict(p, **k) for p in q]
STAND = rows([0] * 5 + [1, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0], [0, 0, 3, 4, 4, 4, 4, 4, 3, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 5, 5, 5, 5, 0, 0, 1, 1, 1, 0, 0, 0, 0], [0] * 8 + [3, 3, 3, 0, 0, 5, 5, 0], [0, 1, 6, 7, 8, 9, 8, 9, 8, 7, 8, 9, 8, 7, 6, 0])


def pecks(S, floor, reach, tilt, first, **k):
    """Feeding: 0 upright, 1 half way down, 2 searching just above the ground, 3 at the ground, 4 searching a little to the side."""
    x = S['neck'][0][0]; Z0 = -S['z']; low = floor + Z0; h = S['neck'][-1][1]; a = dict(first, **k); d = dict(neck=turnto(S, x + reach, low, .55), pitch=-62, tilt=tilt, tail=-tilt * .4, **k); m = between(dict(a, tilt=S['tilt'], pitch=-6), d, .5); s = dict(d, neck=turnto(S, x + reach * .96, low + .05 * (h - low) + .012, .6), pitch=-48); t = dict(s, yaw=24, neck=turnto(S, x + reach * .93, low + .04 * (h - low) + .010, .6)); return [a, m, s, d, t]
PECK = rows([0, 1, 2, 3, 2, 3, 2, 2, 4, 4, 3, 4, 2, 3, 2, 1], [1, 2, 2, 3, 2, 3, 3, 2, 1, 0, 0, 0, 0, 1, 2, 1], [1, 2, 4, 4, 4, 3, 4, 3, 4, 2, 2, 3, 2, 2, 1, 0], [0, 0, 1, 2, 3, 2, 3, 2, 3, 2, 2, 2, 4, 3, 4, 1])


def moves(name):
    S = BIRDS[name]; k = {}; M, play = Moves(), dict(stand=STAND, peck=PECK)
    if name in ('hen', 'cock', 'peacock', 'peahen', 'egret', 'crow'):
        M['stand'] = looks(S, **k); f, r, t = dict(hen=(.040, .105, -14), cock=(.045, .125, -16), peacock=(.060, .20, -12), peahen=(.060, .20, -12), egret=(.045, .150, 4), crow=(.045, .100, -12))[name]; M['peck'] = pecks(S, f, r, t, M['stand'][0]); M['walk'] = round_(Stroll(S), 12)
    if name == 'hen': S['wing'].update(len=.24, chord=.12, n=(7, 8), slim=.045); M['scare'] = [(Beat(46, -14, 16, 10, .02, stands=0), i / 6) for i in range(6)]; S['flyz'] = .225
    if name == 'cock':
        x, z = S['neck'][-1][:2]; a = dict(neck=turnto(S, x, z), pitch=-6); b = dict(neck=turnto(S, x + .035, z + .035, .4), pitch=30, tilt=26, ruff=.10); c = dict(neck=turnto(S, x + .050, z + .050, .2), pitch=44, tilt=31, call=1., ruff=.22, tail=-8)
        d = dict(c, neck=turnto(S, x + .072, z + .030, .15), pitch=30, ruff=.30); M['crow'] = [a, between(dict(a, tilt=17), b, .5), b, c, d, dict(d, call=.5, ruff=.18), dict(neck=turnto(S, x + .02, z + .01, .7), pitch=5, tilt=22, ruff=.05)]; play['crow'] = rows([0, 1, 2, 2, 3, 4, 3, 4, 4, 4, 5, 6, 6, 0, 0, 0])
    if name == 'peacock':
        x, z = S['neck'][-1][:2]; f = dict(neck=turnto(S, x - .055, z - .010, 1.5), pitch=-14, tilt=10); n = lambda **q: dict(f, open=1., **q)
        M['fan'] = [dict(f, open=.18, tail=6), dict(f, open=.40), dict(f, open=.62), dict(f, open=.84)] + [n(lean=10), n(lean=13, yaw=14), n(lean=16, yaw=26, feet=[(.03, 0), (-.02, 0)]), n(lean=13, yaw=10, up=.004), n(lean=15, shiver=1., feet=[(.01, 0), (-.01, 0)]), n(lean=15, shiver=-1., feet=[(.01, 0), (-.01, 0)]), n(lean=9, yaw=-14), n(lean=8, yaw=-28, feet=[(-.02, 0), (.03, 0)])]      # four pictures to open, four of turning about, two of trembling, two more
    if name == 'egret':
        st = [(.075, .020), (.125, .035), (.150, .085), (.150, .145), (.176, .190), (.215, .205)]; M['walk'] = round_(Stroll(S, st, tilt=10, pitch=-12), 12); hunt = dict(neck=st, tilt=8, pitch=-24); lean = dict(neck=[(.080, .015), (.135, .015), (.180, .035), (.205, .045), (.225, .020), (.248, -.010)], tilt=2, pitch=-44); hit = dict(neck=[(.080, .010), (.140, -.010), (.190, -.050), (.225, -.100), (.245, -.150), (.262, -.192)], tilt=-6, pitch=-64, tail=4)
        M['peck'] = [hunt, between(hunt, lean, .5), lean, hit, between(lean, hit, .4)]; play['peck'] = rows([0, 0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 3, 4, 1, 0, 0], [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 1, 0, 0])
        tuck = [(.075, .014), (.118, -.010), (.118, .030), (.098, .052), (.118, .060), (.140, .052)]; M['stand'] += [dict(neck=[(.075, .018), (.112, .020), (.112, .060), (.090, .090), (.092, .118), (.112, .136)], pitch=-10, fluff=.05)]; play['stand'] = STAND + rows([10] * 16, [0, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 0]); M['fly'] = [(Beat(42, -30, 22, 16, .020, neck=tuck, pitch=-3), i / 10) for i in range(10)]
    if name == 'crow':
        x, z = S['neck'][-1][:2]; caw = [dict(neck=turnto(S, x + .02, z - .010), pitch=-8, tilt=8, call=.4, ruff=.08), dict(neck=turnto(S, x + .045, z - .022, .5), pitch=2, tilt=0, call=1., ruff=.16, tail=-6, spread=13)]; M['stand'] += caw; play['stand'] = STAND + rows([0, 0, 10, 11, 11, 10, 0, 10, 11, 11, 10, 0, 0, 0, 0, 0]); M['fly'] = [(Beat(44, -28, 20, 18, .014, pitch=-4, neck=[(.066, .010), (.098, .018), (.124, .022)]), i / 10) for i in range(10)]
    if name == 'parakeet': M['fly'] = [(Beat(56, -46, 22, 26, .010, pitch=-2), i / 8) for i in range(8)]
    if name == 'kite':
        g = lambda **q: dict(flap=(9, -9, 9), pitch=-8, tilt=1, **q); M['glide'] = [g(), g(twist=9, yaw=12), g(twist=-8, yaw=-6), dict(g(), flap=(13, -7, 5), up=.006, spread=24)]; M['fly'] = [(Beat(34, -20, 18, 12, .018, pitch=-8), i / 10) for i in range(10)]
    return M, {a: p for a, p in play.items() if a in M}


BIRDS = dict(hen=HEN, cock=COCK, peacock=PEACOCK, peahen=PEAHEN, egret=EGRET, crow=CROW, parakeet=PARAKEET, kite=KITE)
DEEP = dict(hen=.92, cock=.62, peacock=.80, peahen=.62, egret=.86, crow=.30, parakeet=.46, kite=.90)
def muted(name, c):
    """In the light of the game colours come out brighter and stronger than they are written here: taken back for each bird, all but the red of combs and beaks."""
    red = (c[:, 0] > 12 * np.maximum(c[:, 1], c[:, 2])) & (c[:, 0] > .15); g = c @ np.array((.3, .5, .2)); return np.where(red[:, None], c, blend(c, np.repeat(g[:, None], 3, 1), np.full(len(c), .08 if name == 'cock' else .26)) * DEEP[name])


class Bird:
    """The same handle for beasts.render as a Beast: takes a pose, puts it into the scene."""
    B = None; aloft = False
    def __init__(self, name): self.name, self.S = name, BIRDS[name]; self.root = joint(); self.o = []; self.mats = [mat('#ffffff', .72, 0., .06, 40, vcol=True), mat('#ffffff', .22, vcol=True)]; next(n for n in self.mats[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .30 if name == 'peacock' else .08      # feathers are dull, or black ones would look grey

    def pose(self, p, d, scale):
        for o in self.o: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        v, f, c = build(self.name, self.S, p).done(); c[0] = muted(self.name, c[0]); self.o = [mesh(v[i], f[i], self.mats[i], self.root, cols=c[i]) for i in (0, 1) if len(v[i])]; Bird.aloft = 'flap' in p and self.name != 'hen'; self.shape = v[0]; self.root.rotation_euler = (0, 0, R(45 * d)); self.root.scale = (scale,) * 3; bpy.context.view_layer.update()


def look(name, anims):
    import beasts_look as bl; from types import SimpleNamespace as N; S = BIRDS[name]; M, _ = moves(name); view = os.environ.get('VIEW', 'side'); view = view if view == 'side' else int(view); k = float(os.environ.get('K', 420 if name not in ('peacock', 'peahen', 'kite') else 230))
    for an in (anims or ','.join(M)).split(','):
        t = []; W = int(k * (.80 if name not in ('peacock', 'kite') else 2.5 if name == 'peacock' else 1.7)); H = int(k * (.70 if name not in ('peacock', 'kite') else 1.85 if name == 'peacock' else .9))
        for it in M[an]:
            p = it[0].frame(None, it[1])[0] if isinstance(it, tuple) else it; v, f, c = build(name, S, p).done(); n = len(v[0]); B = N(f=f[0] + [tuple(i + n for i in q) for q in f[1]], c=np.vstack(c)); im = bl.splat(B, np.vstack(v), view, k, W, H, int(W * (.5 if name != 'peacock' else .62)), int(H * (.93 if 'flap' not in p else .55))); b = Image.new('RGB', im.size, (108, 134, 78)); b.paste(im, (0, 0), im); t.append(b)
        per = max(1, 1900 // W); out = Image.new('RGB', (W * min(per, len(t)), H * ((len(t) + per - 1) // per)), (108, 134, 78)); [out.paste(b, (i % per * W, i // per * H)) for i, b in enumerate(t)]; out.save(os.path.join(OUT, '%s_%s.png' % (name, an))); print(name, an, len(t), out.size, flush=True)


if __name__ == '__main__':
    beasts.KINDS.update(BIRDS); beasts.Beast = Bird; moves_beasts.moves = moves; plain = beasts.picture
    def picture(g): rgb, s, sh = plain(g); return rgb, s, sh * 0 if Bird.aloft else sh
    beasts.picture = picture; many = [int(d) for d in os.environ.get('DIRS', '0,1,2,3,4,5,6,7').split(',')]
    if WHAT == 'install': beasts.install()
    elif len(sys.argv) > 3 and sys.argv[3] == 'look': look(WHAT, os.environ.get('ANIM'))
    elif WHAT.endswith(':pack'): beasts.finish(WHAT[:-5], dirs=many)
    elif ':' in WHAT: beasts.save(WHAT[:-2], int(WHAT[-1]))
    else: beasts.finish(WHAT, beasts.render(WHAT, many), many)
