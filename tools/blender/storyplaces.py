"""Places and things of the story drawings, in the hand of storykit.py: forts, gates, hills, halls, tents.
Every function takes the Scene first. What stands in front is drawn first; far things with s.pale = .4.
    import storykit as kit, storyplaces as pl; s = kit.Scene('x'); pl.gate(s, 800, 1200, 700); ...
    python3 tools/blender/storyplaces.py <folder> fort|hall|tents      a sheet with the parts of one group"""
import math, os, sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
from storykit import Scene, sp, tassel, thick, unit, V3, press
import hand
from ink import f4, g1, soft


# ---------------------------------------------------------------- the hand
def b(s, p, w, tone=.93, dry=.4, **k): s.P.b(p, w, tone=tone * s.pale, dry=dry, **k)
def f(s, p, w=1., **k): s.P.f(p, w, **k)
def lay(s, tone=.93): s.P.ink(tone=tone * s.pale)
def ball(s, c, r):
    """A plain turned ball on a pole."""
    a = np.linspace(0, 5.6, 9); s.part([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in a], .7, 1.4, (), 0, 0)
def band(H, p, w, stud=9., r=1.7, m='stud', lw=1.1):
    """The borders of hand.band; 'flower' is here a row of lozenge leaves with a dot between them."""
    if m != 'flower': return hand.band(H, p, w, stud, r, m, lw)
    q = sp(p, 160) if len(p) < 60 else np.asarray(p, float); hand.band(H, q, w, 1e9, r, 'none', lw); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = max(1, int(round(d[-1] / stud))); x = (np.arange(n) + .5) / n * d[-1]
    for i, z in enumerate(x):
        j = min(int(np.searchsorted(d, z)), len(q) - 1); c, T = q[j], t[j]
        if i % 2: H.f([c - T * .4, c + T * .4], w * .20, n=4)
        else: N = V3(-T[1], T[0]); [H.f([c - T * stud * .62, c + N * e * w * .52, c + T * stud * .62], [.4, 1.3, .4], n=9, wob=.03) for e in (-1, 1)]; H.f([c - T * stud * .22, c + T * stud * .22], [.4, w * .16, .4], n=5)
def shaky(s, pts, amp=2.2, step=120):
    """Corners joined by lines that a hand has drawn: every long side gets points a little beside the straight way."""
    o = []; n = len(pts)
    for i, p in enumerate(pts):
        q = V3(*pts[(i + 1) % n][:2]); a = V3(*p[:2]); d = q - a; l = np.linalg.norm(d); o.append(tuple(p)); m = int(l / step)
        if m and len(p) > 2 and len(pts[(i + 1) % n]) > 2: t = V3(-d[1], d[0]) / l; o += [tuple(a + d * (j + 1) / (m + 1) + t * s.g.normal() * amp) for j in range(m)]
    return o
def box(x0, y0, x1, y1): return [(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)]
def mask(s, polys):
    """Many small outlines at once."""
    m = Image.new('L', (s.B.W, s.B.H)); d = ImageDraw.Draw(m)
    for q in polys: len(q) > 2 and d.polygon([tuple(p) for p in np.asarray(q, float)[:, :2] * s.u], fill=255)
    return np.asarray(m) > 127
def arch(c, y, w, h, kind='point', n=5):
    """The line of an arch from left to right; c, y: middle of the springing line, w: half width. kind: point, round, cusp."""
    if kind == 'round': a = np.linspace(math.pi, 0, 40); return np.stack([c + w * np.cos(a), y - h * np.sin(a)], 1)
    t = np.linspace(0, 1, 40); q = np.stack([-w * (1 - t ** 1.9 * .98) - 0 * t, -h * (np.sin(t * 1.35) / math.sin(1.35)) ** .92], 1); q[-1, 0] = 0
    if kind == 'cusp':
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = n * 14; u = np.linspace(0, d[-1], m); q = np.stack([np.interp(u, d, q[:, i]) for i in (0, 1)], 1); g = np.gradient(q, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); o = np.stack([g[:, 1], -g[:, 0]], 1); k = np.abs(np.sin(np.linspace(0, n * math.pi, m))); q = q + o * (k[:, None] - .55) * w * .15; q[-1, 0] = 0; q[0] = (-w, 0)
    r = q[::-1][1:] * (-1, 1); return np.concatenate([q, r]) + (c, y)


class Face:
    """The surface of a wall: at(u, v), u along it, v from the top down, both 0 to 1."""
    def __init__(f, a, c, d, e, bow=0.): f.c = [V3(*p[:2]) for p in (a, c, d, e)]; f.bow = bow      # top left, top right, bottom right, bottom left
    def at(f, u, v): a, c, d, e = f.c; u, v = np.asarray(u, float)[..., None], np.asarray(v, float)[..., None]; return (a * (1 - u) + c * u) * (1 - v) + (e * (1 - u) + d * u) * v + V3(0, f.bow) * np.sin(u * math.pi)
    def dark(f, u, v): return .5 + 0 * u
class Round(Face):
    """A round tower. r0, r1: half width above and below; e: how much its rings bend (seen from below they arch up, from above they sag)."""
    def __init__(f, x, y0, y1, r0, r1, e=.12, foot=.18): f.x, f.y0, f.y1, f.r0, f.r1, f.e, f.foot = x, y0, y1, r0, r1, e, foot
    def at(f, u, v): u, v = np.asarray(u, float), np.asarray(v, float); r = f.r0 + (f.r1 - f.r0) * np.maximum(v, 0) ** 1.35; a = (u - .5) * math.pi; return np.stack([f.x + r * np.sin(a), f.y0 + (f.y1 - f.y0) * v + (np.cos(a)) * r * (f.e + (f.foot - f.e) * v)], -1)
    def dark(f, u, v): return np.clip(1.05 - 1.15 * u, .1, 1)


def stones(s, F, rows, long=2.1, keep=.55, seed=0, tone=.8, fill=.16, hole=(), lw=1.):
    """The courses of a wall: only some stones are drawn, in patches, more on the side of the shadow; a few get a wash of their own."""
    g = np.random.RandomState(seed + 91); q = g1(g.normal(size=(rows + 8, 60)), (1.6, 4.)); q /= q.std(); h = 1 / rows; dark, darker = [], []; L0 = np.linalg.norm(F.at(1., .5) - F.at(0., .5)) if not isinstance(F, Round) else F.r0 * 3.1; H0 = np.linalg.norm(F.at(.5, 1.) - F.at(.5, 0.)); wd = H0 / rows * long / L0
    out = lambda p: any(a <= p[0] <= c and d <= p[1] <= e for a, d, c, e in hole)
    for i in range(rows):
        v0, v1 = i * h + g.normal() * h * .05, (i + 1) * h + g.normal() * h * .05; u = -g.uniform(0, wd)
        while u < 1:
            w = wd * g.uniform(.6, 1.5); a, c = max(u, .004), min(u + w, .996); u += w
            if c - a < wd * .2: continue
            m = F.at((a + c) / 2, (v0 + v1) / 2)
            if out(m): continue
            d = float(F.dark((a + c) / 2, 0)); z = q[i, int((a + c) / 2 * 59)] * .30 + keep * (.55 + .75 * d); j = h * .10
            if g.rand() < z: t = np.linspace(a + .06 * w, c - .04 * w, 7); P = F.at(t, v1 + g.normal(size=7) * j * .5); s.P.f(P, np.array([.5, 1.5, 1.2, .3]) * lw * g.uniform(.6, 1.5), n=10, wob=.4)
            if g.rand() < z * .85: x = c + g.normal(size=4) * wd * .025; s.P.f(F.at(x, np.linspace(v0 + h * .12, v1 - h * .1, 4)), np.array([.4, 1.3, .3]) * lw * g.uniform(.6, 1.4), n=8, wob=.4)
            if g.rand() < fill * (.5 + d): e = h * .08; (dark if g.rand() < .65 else darker).append(np.concatenate([F.at(np.linspace(a + g.uniform(0, .1) * w, c - g.uniform(0, .06) * w, 5) + .003, v0 + e + g.normal(size=5) * h * .035), F.at(np.linspace(c - g.uniform(0, .08) * w, a + g.uniform(0, .05) * w, 5) - .003, v1 - e + g.normal(size=5) * h * .035)]))
            if g.rand() < .05 * z: p = F.at(g.uniform(a, c), g.uniform(v0, v1)); [s.P.f([p + g.normal(size=2) * 6, p + g.normal(size=2) * 6 + (3, 2)], .9 * lw, n=4) for _ in range(3)]
    lay(s, tone)
    for p, t in ((dark, .10), (darker, .20)): p and s.wash(mask(s, p), None, .1, t * s.pale, .55)
def merlons(q, w, h, kind='leaf', gap=.12, old=.5):
    """The outline of a parapet over the line q (left to right): row of merlons. leaf: Rajput, round: Maratha hill forts, step: Mughal, square: broad. No two are alike; old: how much time has worked on them, some are chipped or worn."""
    q = np.asarray(q, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(round(d[-1] / w))); at = lambda t: V3(np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])); w = d[-1] / n; o = []; mid = []; g = np.random.RandomState(int(abs(q[0, 0] * 7 + q[0, 1] * 13 + n)) % 99991); e_ = np.r_[0, np.arange(1, n) * w + g.uniform(-.09, .09, n - 1) * w * old * 2, d[-1]]
    if kind == 'step': old = old * .4
    for i in range(n):
        l = e_[i + 1] - e_[i]; A, E = at(e_[i] + l * gap * g.uniform(.3, .8)), at(e_[i + 1] - l * gap * g.uniform(.3, .8)); C = (A + E) / 2; H = h * (1 + g.uniform(-.17, .10) * old * 2); U = V3(w * g.uniform(-.13, .13) * old * 2, -H); P = lambda x, y: tuple(A * (1 - x) + E * x + U * y); c = g.rand(); mid.append((A + E) / 2)
        if kind == 'square': s_ = [P(0, 0) + (1,), P(.02, 1) + (1,), P(.98, 1) + (1,), P(1, 0) + (1,)]
        elif kind == 'round': s_ = [P(0, 0) + (1,), P(-.015, .42), P(.13, .74), P(.36, .95), P(.5, 1.04) + (1,), P(.64, .95), P(.87, .74), P(1.015, .42), P(1, 0) + (1,)]
        else: s_ = [P(0, 0) + (1,), P(-.02, .38), P(.25, .74), P(.5, 1.) + (1,), P(.75, .74), P(1.02, .38), P(1, 0) + (1,)]
        if kind != 'square' and c < .15 * old * 2:          # the point is gone
            v = g.uniform(.62, .82); s_ = [P(0, 0) + (1,), P(-.015, .40), P(.14, v - .04) + (1,), P(.38, v + .05), P(.56, v - .06) + (1,), P(.74, v + .02), P(.90, v - .10) + (1,), P(1.01, .40), P(1, 0) + (1,)]
        elif kind != 'square' and c < .28 * old * 2: k = len(s_) - 3; s_[k] = (*(V3(*s_[k][:2]) + (-w * .10, H * .10)), 1); s_[k + 1] = P(1.0, .40)      # a corner broken off
        o += s_
    return o, mid
def parapet(s, q, w, h, kind='leaf', tone=.1, line=2.4, under=10, shade=.2, slits=True):
    """Merlons with their loopholes and the moulding below them."""
    q = np.asarray(sp(q, 60) if len(q) < 20 else q, float); o, c = merlons(q, w, h, kind); k = line / 2.4
    if slits:
        for p in c: s.P.f([p + (0, -h * .50), p + (0, -h * .26)], [1., 2.2 * k, 1.6 * k], n=6, wob=.05)
    lay(s); s.part(o + [(*(q[-1] + (0, under)), 1), *[tuple(p + (0, under)) for p in q[-10:9:-10]], (*(q[0] + (0, under)), 1)], tone, line, (), shade, w * .16)
    for y in (under * .25, under * 1.7): s.P.f(q + (0, y), [1.2 * k, 1.7 * k, .9 * k], n=60, wob=.5)
    lay(s)


# ---------------------------------------------------------------- forts
def banner(s, foot, top, l=90, tone=.12, saffron=0., wind=1., kind='fork'):
    """A flag in the wind, folds running from the pole. fork: the forked flag of the Marathas (and saffron); long: a pointed streamer."""
    T = V3(*top); h = l * (.62 if kind == 'fork' else .42); g = s.g; W = lambda t, v: T + (l * t, h * v + l * .07 * math.sin(t * 5.2 + v) * wind + l * .10 * t); up = [W(t, .0) for t in (0, .25, .5, .75)]; lo = [W(t, 1.) for t in (.75, .5, .25, 0)]; lo = [p - (0, 0) for p in lo]
    tip = [(*W(1.06, .06), 1), (*W(.70, .52), 1), (*W(1.0, .98), 1)] if kind == 'fork' else [(*W(1.35, .5), 1)]; k = l / 100
    F = [([W(.02, v), W(.25, v + .05), W(.52, v + z)], np.array([.8, 1.9, .3]) * k ** .5) for v, z in ((.25, .02), (.55, .1), (.8, .02))] + [([W(t, .10), W(t + .04, .5), W(t - .02, .9)], np.array([.4, 1.8, .4]) * k ** .5) for t in (.36, .62)]
    s.part([(*up[0], 1), *map(tuple, up[1:]), *tip, *map(tuple, lo[:-1]), (*lo[-1], 1)], tone, max(1.6, 2.6 * k ** .5), F, .22, 9 * k, saffron); b(s, [tuple(foot), tuple(T + (0, -l * .16))], [3.0 * k ** .5, 2.6 * k ** .5, 2.2 * k ** .5], dry=.15); b(s, [tuple(T + (0, -l * .15)), tuple(T + (0, -l * .24)), tuple(T + (0, -l * .36))], [1.2, 4. * k ** .5, .4], dry=0); lay(s)
def bastion(s, x, y, h, r, rows=None, tone=.26, top='round', line=4., seed=1, e=.17, flare=1.16, mw=None, keep=.55, slit=True, flag=None, moss=True):
    """A round tower on the ground at (x, y): h high to the walk, r half its width there."""
    k = h / 600; F = Round(x, y - h, y - r * flare * .22, r, r * flare, e, .22); u = np.linspace(0, 1, 30); T, B_ = F.at(u, 0 * u), F.at(u, 0 * u + 1); mw = mw or max(22, r * .42); mh = mw * (1.05 if top == 'round' else 1.2)
    if flag: banner(s, (x, y - h - mh * .3), (x, y - h - mh - flag * 1.5), flag, .2, .55 if s.pale > .9 else 0)
    # merlons at the edge get narrow
    q = F.at(.5 + .5 * np.sin(np.linspace(-1.35, 1.35, 40)) / math.sin(1.35) * .97, np.zeros(40)); parapet(s, q, mw, mh, top, tone * .55, line * .62, mw * .22)
    if slit:
        for a in (.26, .5, .74):
            p = F.at(a, .22 + .02 * s.g.normal()); s.P.b([p, p + (0, h * .055)], [2.2 * k + 1, 3.4 * k + 1, 1.6], tone=.95 * s.pale, dry=0)
    rows = rows or max(5, int(h / 34)); stones(s, F, rows, keep=keep, seed=seed, lw=max(.7, min(1.6, k * 1.6)))
    if moss: tufts(s, [F.at(s.g.uniform(.08, .9), s.g.uniform(.1, .85)) for _ in range(int(3 + 5 * k))], 16 * k + 6)
    L, R = [tuple(F.at(0, v)) for v in (.25, .5, .75)], [tuple(F.at(1, v)) for v in (.75, .5, .25)]
    m = s.part([(*T[0], 1), *map(tuple, T[5:-4:5]), (*T[-1], 1), *R[::-1], (*B_[-1], 1), *map(tuple, B_[-6:4:-5]), (*B_[0], 1), *L[::-1]], tone, line, (), 0, 0, keep=False)
    D = np.clip(.62 - .62 * (s.x - x) / (r * (1 + (flare - 1) * .5)) , 0, 1); D = np.maximum(D, .52 * (s.x > x + r * .93)); s.wash(m, D, .46, .16 * s.pale, .62, soften=8); s.wash(m, D, .74, .22 * s.pale, .68, soften=8); s.wash(m, D, .95, .24 * s.pale, .72, soften=6)
    s.done(m); return F
def tufts(s, ps, l=14, tone=.75):
    """Grass and small ferns that grow in the joints."""
    for p in ps:
        for a in np.linspace(-1.1, 1.1, 5) + s.g.normal(size=5) * .15: d = V3(math.sin(a), -math.cos(a) * .7) * l * s.g.uniform(.6, 1.2); s.P.b([p, p + d * .6, p + d + (0, l * .25)], [.7, 1.7, .3], tone=tone * s.pale, dry=.5, n=10)
def wall(s, a, c, h0, h1, rows=None, tone=.2, top='round', mw=54, line=3.4, seed=2, keep=.45, batter=0., shade=.22, moss=True, slits=True):
    """A curtain wall from the ground point a to c (left to right), h0 and h1 high: with unequal heights it runs into the distance."""
    a, c = V3(*a), V3(*c); F = Face(a - (0, h0), c - (0, h1), c + (batter, 0), a - (batter, 0)); q = F.at(np.linspace(0, 1, 40), np.zeros(40)); q[:, 1] += nd.gaussian_filter1d(s.g.normal(size=40), 4) * 4
    k = (h0 + h1) / 2
    if abs(h0 - h1) < .12 * k: parapet(s, q, mw, mw * 1.05, top, tone * .55, line * .7, mw * .2, slits=slits)
    else:      # merlons get smaller with the distance: in three pieces
        d = np.linspace(0, 39, 4).astype(int)
        for i, j in zip(d, d[1:]): z = np.interp((i + j) / 2, (0, 39), (h0, h1)) / max(h0, h1); parapet(s, q[i:j + 1][:: 1], mw * z, mw * 1.05 * z, top, tone * .55, line * .7 * z, mw * .2 * z, slits=slits)
    stones(s, F, rows or max(4, int(k / 34)), keep=keep, seed=seed, lw=min(1.5, k / 260 + .5)); L = np.linalg.norm(c - a)
    if moss: tufts(s, [F.at(s.g.uniform(.03, .97), s.g.uniform(.15, .95)) for _ in range(int(L / 130))], 14)
    m = s.part([(*q[0], 1), *map(tuple, q[8:-4:8]), (*q[-1], 1), (*F.at(1., 1.), 1), *[tuple(p + (0, s.g.normal() * 5)) for p in F.at(np.linspace(.85, .15, 5), np.ones(5))], (*F.at(0., 1.), 1)], tone, line, (), 0, 0, keep=False)
    v = np.clip((s.y - np.interp(s.x[0], q[:, 0], q[:, 1])[None]) / k, 0, 1); s.wash(m, .25 + .75 * v ** 1.5 + .16 * s.N[2], .62, shade * .9 * s.pale, .62, soften=10, wet=.2); s.wash(m, np.exp(-(v / .09) ** 2), .4, shade * .7 * s.pale, .66, soften=3); s.done(m); return F
def leaves(s, c, y, w, h, line=None, open=0., spikes=True, tone=.62):
    """A gate of two wooden leaves in an arch outline (an array of points down to the ground y). open: 0 shut, 1 wide open: one sees through, dark."""
    line = np.asarray(line, float); x0, x1 = line[:, 0].min(), line[:, 0].max(); full = [tuple(p) for p in line[::3]] + [(x1, y, 1), (x0, y, 1)]; full[0] = (*full[0], 1); k = w / 120
    if open < 1:
        for d in (-1, 1):
            X = lambda t: c + d * w * (open + (1 - open) * t)          # t: 0 at the middle, 1 at the hinge
            for t in np.linspace(.12, .88, 5): b(s, [(X(t), y - h * .86), (X(t) + s.g.normal() * 2, y - h * .45), (X(t), y - 3)], [.6 * k, 1.5 * k, .5], dry=.7)
            for v in (.10, .30, .50, .70):
                for z in (-1, 1): s.P.f([(X(.03), y - h * v + z * 7 * k), (X(.97), y - h * v + z * 7 * k)], 1.3 * k, n=10)
                if spikes: [s.P.b([(X(t), y - h * v - 7 * k), (X(t) + 1.5 * k, y - h * v + 1 * k), (X(t) + 3 * k, y - h * v + 13 * k)], [4.6 * k, 4.2 * k, .5], tone=.95 * s.pale, dry=0, n=8, ends=(.02, .3)) for t in np.linspace(.14, .88, 5)]
        lay(s); b(s, [(c, y - h * .98), (c + 1, y - h * .5), (c, y)], [1.6, 3.2 * k + 1, 2.], dry=.2)
        # the small door in one leaf
        d = 1; X = lambda t: c + w * t; s.P.f([(X(.22), y - 2), (X(.22), y - h * .33), (X(.45), y - h * .39), (X(.68), y - h * .33), (X(.68), y - 2)], 1.8 * k, raw=True)
        lay(s)
    s.part(full, tone if open < 1 else .92, 3. * k + 1, (), .3, 16 * k, open=(1,))
def gate(s, x, y, h, kind='maratha', open=0., half=None, tone=.26, seed=5, line=4., flag=None):
    """A gate with its two towers; (x, y): the middle of the threshold, h: the height of the towers to the walk.
    maratha: black stone, round towers close together, pointed arch, plain; rajput: ochre stone, brackets with a small balcony over the arch, domed kiosks; mughal: a tall dressed front with a cusped arch in a frame."""
    k = h / 600; W = half or h * .23; r = h * .235
    if kind == 'mughal':
        w, t = h * .42, h * 1.12; A = arch(x, y - h * .52, W, h * .30, 'cusp', 5); leaves(s, x, y, W * .74, h * .62, arch(x, y - h * .40, W * .72, h * .22), open)
        inner = [(*A[0], 1), *map(tuple, A[2:-1:2]), (*A[-1], 1), (x + W, y, 1), (x + W * .72, y, 1), (x + W * .72, y - h * .40, 1), *map(tuple, arch(x, y - h * .40, W * .72, h * .22)[-5:3:-4]), (x - W * .72, y - h * .40, 1), (x - W * .72, y, 1), (x - W, y, 1)]
        s.part(inner, tone * 1.5, line * .7, [([(x + d * W * .74, y - h * .44), (x + d * W * .98, y - h * .5)], 1.2) for d in (-1, 1)], .3, 14 * k)
        fr = [(x - W * 1.22, y - 6), (x - W * 1.22, y - h * .93), (x + W * 1.22, y - h * .93), (x + W * 1.22, y - 6)]; [band(s.P, np.linspace(V3(*p), V3(*q), 60), 7 * k + 2, 14 * k + 4, m='leaf', lw=1.2) for p, q in zip(fr, fr[1:])]
        for d in (-1, 1): flower(s, (x + d * W * .78, y - h * .80), 17 * k); [panel(s, x + d * h * .345, y - h * (.12 + .27 * i), h * .036, h * .17) for i in range(3)]
        lay(s); o, _ = merlons([(x - w, y - h), (x + w, y - h)], 46 * k, 54 * k, 'step'); band(s.P, np.linspace(V3(x - w + 6, y - h + 14 * k), V3(x + w - 6, y - h + 14 * k), 60), 8 * k, 18 * k, m='flower', lw=1.2); lay(s)
        s.part(o + [(x + w, y, 1), (x + W, y, 1), (x + W, y - h * .5, 1), (x - W, y - h * .5, 1), (x - W, y, 1), (x - w, y, 1)], tone * .45, line, (), .22, 26 * k)
        for d in (-1, 1): X = x + d * (w + h * .10); kiosk(s, X, y - h * 1.02, h * .10, tone=.1); octagon(s, X, y, h * 1.02, h * .10, tone * .7, line)
        return
    # the bridge between the towers: arch, leaves, parapet
    A = arch(x, y - h * .36, W, h * .20); leaves(s, x, y, W * .80, h * .47, arch(x, y - h * .31, W * .80, h * .16), open)
    I = arch(x, y - h * .31, W * .80, h * .16)[::-4]; s.part([(*A[0], 1), *map(tuple, A[3:-2:4]), (*A[-1], 1), (x + W, y, 1), (x + W * .8, y, 1), *map(tuple, I), (x - W * .8, y, 1), (x - W, y, 1)], tone * 1.7, line * .75, (), .32, 12 * k)
    ring = arch(x, y - h * .36, W * 1.17, h * .235); ring = ring[np.abs(ring[:, 0] - x) < W * 1.03]
    for i in range(1, len(ring) - 1, 5): j = int(np.argmin(np.hypot(*(A - ring[i]).T))); s.P.f([A[j], ring[i]], [1.2, 1.5, .8], n=6)
    s.P.f(ring, 1.5, raw=True); lay(s)
    if kind == 'maratha':
        for d in (-1, 1): flower(s, (x + d * W * .70, y - h * .60), 13 * k)
    R = r * 1.14; F = Face((x - W * 1.5, y - h * .94), (x + W * 1.5, y - h * .94), (x + W * 1.5, y), (x - W * 1.5, y)); th = y - h * .94
    front = lambda: (stones(s, Face((x - W * 1.4, th), (x + W * 1.4, th), (x + W * 1.4, y - h * .5), (x - W * 1.4, y - h * .5)), 11, keep=.4, seed=seed + 3, hole=[(x - W * 1.1, y - h * .62, x + W * 1.1, y)] + ([(x - W * .8, y - h * .84, x + W * .8, y - h * .62)] if kind == 'rajput' else []), lw=max(.7, 1.4 * k)))
    for d in (-1, 1):
        X = x + d * (W + r * 1.10)
        if kind == 'rajput': kiosk(s, X, y - h - r * .30, r * .62, tone=.08)
        bastion(s, X, y + 8 * k, h, r, tone=tone, top='round' if kind == 'maratha' else 'leaf', line=line, seed=seed + d, flag=flag if d > 0 else None)
    if kind == 'rajput': balcony(s, x, y - h * .62, W * .72, h * .20)
    parapet(s, [(x - W * 1.4, th), (x + W * 1.4, th)], 44 * k, 54 * k, 'round' if kind == 'maratha' else 'leaf', tone * .5, line * .6, 10 * k); front()
    s.part(shaky(s, [(x - W * 1.4, th, 1), (x + W * 1.4, th, 1), (x + W * 1.4, y, 1), (x + W, y, 1), (x + W, y - h * .4, 1), (x - W, y - h * .4, 1), (x - W, y, 1), (x - W * 1.4, y, 1)]), tone * .8, line * .6, (), .3, 20 * k, open=(2, 6))
def flower(s, c, r, n=8):
    """A round flower cut in stone."""
    c = V3(*c); a = np.linspace(0, 6.3, 24); s.P.f(c + np.stack([np.cos(a), np.sin(a)], 1) * r, 1.4, raw=True); s.P.f(c + np.stack([np.cos(a), np.sin(a)], 1) * r * .25, 1.2, raw=True)
    for i in range(n): t = i * 6.283 / n + .2; u, v = V3(math.cos(t), math.sin(t)), V3(-math.sin(t), math.cos(t)); s.P.f([c + u * r * .3, c + u * r * .62 + v * r * .20, c + u * r * .88, c + u * r * .62 - v * r * .20, c + u * r * .3], [.5, 1.1, 1.3, 1.1, .5], n=12, wob=.05)
def panel(s, x, y, w, h):
    """A blind niche with a small arch."""
    A = arch(x, y - h * .62, w * .7, h * .26, 'cusp', 3); s.P.f([(x - w, y), (x - w, y - h), (x + w, y - h), (x + w, y), (x - w, y)], 1.3, raw=True); s.P.f(np.concatenate([[(x - w * .7, y - h * .06)], A, [(x + w * .7, y - h * .06), (x - w * .7, y - h * .06)]]), 1.5, raw=True); lay(s); s.wash(s.P.inside(np.concatenate([[(x - w * .7, y - h * .06)], A, [(x + w * .7, y - h * .06)]])), None, .1, .22 * s.pale)
def dome(s, x, y, r, tone=.08, line=3., ribs=5):
    """A ribbed dome on its slab, with a plain knob: a palace kiosk."""
    q = [(x - r, y, 1), (x - r * 1.05, y - r * .35), (x - r * .72, y - r * .86), (x, y - r * 1.16), (x + r * .72, y - r * .86), (x + r * 1.05, y - r * .35), (x + r, y, 1)]
    F = [([(x + r * t, y - 2), (x + r * t * 1.05, y - r * .45), (x + r * t * .55, y - r * .98), (x, y - r * 1.14)], [.5, 1.5, .8, .3]) for t in np.linspace(-.62, .62, ribs)]
    b(s, [(x, y - r * 1.14), (x, y - r * 1.52)], [3.2, 2.4, .8], dry=0); ball(s, (x, y - r * 1.26), r * .085)
    s.part(q, tone, line, F, .24, r * .3)
def kiosk(s, x, y, r, tone=.08, line=3.):
    """An open chhatri: dome, deep eave, slender pillars, low rail. y: the floor."""
    h = r * 1.7; dome(s, x, y - h - r * .16, r * .86, tone, line); s.part([(x - r * 1.34, y - h + r * .10, 1), (x - r * .9, y - h - r * .16, 1), (x + r * .9, y - h - r * .16, 1), (x + r * 1.34, y - h + r * .10, 1), (x, y - h + r * .16)], tone * 1.4, line * .8, (), .3, 6)
    for t in (-.86, -.3, .3, .86): X = x + t * r; w = r * .085; s.part([(X - w, y - h + r * .10, 1), (X + w, y - h + r * .10, 1), (X + w * .8, y - h * .5), (X + w, y, 1), (X - w, y, 1), (X - w * .8, y - h * .5)], tone, line * .5, (), .3, 4)
    s.part(box(x - r * 1.02, y - r * .34, x + r * 1.02, y), tone, line * .7, [([(x + r * t, y - r * .30), (x + r * t, y - 2)], 1.2) for t in np.linspace(-.8, .8, 9)], .2, 5)
    s.wash(mask(s, [[(x - r * .82, y - h + r * .1), (x + r * .82, y - h + r * .1), (x + r * .82, y - r * .3), (x - r * .82, y - r * .3)]]), None, .1, .20 * s.pale)
def octagon(s, x, y, h, r, tone, line):
    F = Face((x - r, y - h), (x + r, y - h), (x + r, y), (x - r, y)); [panel(s, x, y - h * (.12 + .27 * i), r * .40, h * .17) for i in range(3)]; s.part(shaky(s, box(x - r, y - h, x + r, y)), tone, line * .9, [([(x + r * t, y - h + 4), (x + r * t + 1, y - h * .5), (x + r * t, y - 4)], [.8, 1.6, .8]) for t in (-.55, .55)], .3, r * .5)
def balcony(s, x, y, w, h):
    """A jharokha: bent roof, three small arches, a rail, brackets below. y: its floor."""
    s.part([(x - w * 1.12, y - h * .84, 1), (x - w * .5, y - h * 1.02), (x, y - h * 1.12), (x + w * .5, y - h * 1.02), (x + w * 1.12, y - h * .84, 1), (x, y - h * .93)], .12, 2.6, [([(x + w * t, y - h * .92), (x + w * t * .8, y - h * 1.02)], 1.2) for t in np.linspace(-.8, .8, 9)], .24, 8)
    s.part(box(x - w, y - h * .34, x + w, y), .06, 2.4, [([(x + w * t, y - h * .30), (x + w * t, y - 3)], [1., 2., 1.]) for t in np.linspace(-.86, .86, 13)], .2, 8)
    for t in (-.66, 0, .66): A = arch(x + t * w, y - h * .62, w * .26, h * .17, 'cusp', 3); s.part([(*A[0], 1), *map(tuple, A[2:-1:3]), (*A[-1], 1), (x + t * w + w * .26, y - h * .34, 1), (x + t * w - w * .26, y - h * .34, 1)], .82, 1.6, (), 0, 0)
    s.part(box(x - w, y - h * .92, x + w, y - h * .34), .10, 2.2, (), .2, 8)
    for t in (-.8, -.27, .27, .8): s.part([(x + w * t - w * .09, y, 1), (x + w * t + w * .09, y, 1), (x + w * t + w * .06, y + h * .14), (x + w * t, y + h * .30, 1), (x + w * t - w * .06, y + h * .14)], .2, 1.8, (), .3, 5)


# ---------------------------------------------------------------- the hills of the Sahyadri: flat tops, black bands of basalt, green steps between
def tableland(s, top, base, y0, y1, steps=((0, .30), (.52, .20)), tone=.10, line=3.2, seed=0, trees=0, cliff=.26, spurs=3, notch=()):
    """A hill of the Deccan: a flat top from top[0] to top[1] at the height y0, wide at its foot from base[0] to base[1] at y1. steps: bands of black rock (where, how high; parts of the whole height): they lie level all round the hill; between them it falls in green slopes.
    Gives back at(x), the height of the upper line."""
    lay(s); A0 = s.B.A.copy(); g = np.random.RandomState(seed + 7); H = y1 - y0; tone, cliff = tone * s.pale, cliff * s.pale
    v = [0.]; r = [0.]; soft_ = 1 - sum(h for _, h in steps); z = 0.
    for a, h in steps: r.append(r[-1] + max(0, a - z)); v.append(a); r.append(r[-1] + h * .10); v.append(a + h); z = a + h
    r.append(r[-1] + max(0, 1 - z) * 1.25); v.append(1.); r = np.array(r) / r[-1]; v = np.array(v); vv = np.linspace(0, 1, 40); rr = np.interp(vv, v, r)
    side = lambda a, c, sd: np.stack([a + (c - a) * rr ** 1.15 + nd.gaussian_filter1d(np.random.RandomState(seed + sd).normal(size=40), 2.4) * H * .020 * np.minimum(1, vv * 6), y0 + H * vv], 1)
    L_, R_ = side(top[0], base[0], 1), side(top[1], base[1], 2); n = max(8, int((top[1] - top[0]) / 34)); tx = np.linspace(top[0], top[1], n); ty = y0 + nd.gaussian_filter1d(g.normal(size=n), 1.2) * H * .030
    for a, w, d in notch: ty += d * np.exp(-((tx - a) / w) ** 2)
    P = np.concatenate([L_[::-1], np.stack([tx, ty], 1)[1:-1], R_]); o = np.argsort(P[:, 0], kind='stable'); at = lambda x: np.interp(x, P[o, 0], P[o, 1]); xl = lambda y: np.interp(y, L_[:, 1], L_[:, 0]); xr = lambda y: np.interp(y, R_[:, 1], R_[:, 0]); m = s.P.inside(P); M = []
    ph = g.uniform(0, 6.3, 4); wave = lambda x, a: a * (np.sin(x / H * 5.1 + ph[0]) + .6 * np.sin(x / H * 11.3 + ph[1]) + .4 * np.sin(x / H * 23 + ph[2]))
    for i, (a, h) in enumerate(steps):
        x0, x1 = xl(y0 + H * (a + h)) + 3, xr(y0 + H * (a + h)) - 3; X = np.linspace(x0, x1, 200); up = (np.maximum(y0 + H * a + wave(X, H * .014), at(X) + 2) if a else at(X) + 1); lo = y0 + H * (a + h) + wave(X, H * .016) + nd.gaussian_filter1d(g.normal(size=200), 7) * .55 * H * h; hh = np.maximum(lo - up, 4); lo = up + hh; M.append(np.concatenate([np.stack([X, up], 1), np.stack([X, lo], 1)[::-1]])); hb = H * h; x = x0
        # the rock lies in level storeys, as in the Sahyadri: long broken ledges, and between them the walls stand in upright columns, close here, wide and quiet there
        cuts = [0.]
        while cuts[-1] < .72: cuts.append(cuts[-1] + g.uniform(.26, .46))
        cuts = [*cuts[:-1], 1.] if cuts[-1] > .86 else [*cuts, 1.]
        for ca, cb in zip(cuts, cuts[1:]):
            row = lambda c, i0, i1: np.stack([X[i0:i1], (up + np.median(lo - up) * c + wave(X * .45 + c * 900, hb * .010))[i0:i1]], 1)
            if ca:
                i0 = int(g.uniform(0, 14))
                while i0 < 190:
                    n_ = int(g.uniform(22, 75)); i1 = min(200, i0 + n_)
                    if i1 - i0 > 8: s.P.b(row(ca, i0, i1)[::4], [.4, line * g.uniform(.6, 1.1), line * .5, .3], tone=g.uniform(.6, .9) * s.pale, dry=g.uniform(.5, .9), n=20)
                    i0 = i1 + int(g.uniform(3, 26))
            v_ = g.uniform(0, 5)
            while v_ < 196:
                i_ = int(v_); a_, b_ = up[i_] + hh[i_] * ca, up[i_] + hh[i_] * cb; d_ = b_ - a_; s0 = .07 if ca else 0.; s1 = g.choice([.45, .7, .86], p=[.25, .3, .45]); w = hb * g.choice([.005, .008, .015], p=[.45, .4, .15]) + .6; lean_ = (X[i_] - (x0 + x1) / 2) / (x1 - x0) * d_ * .16
                if d_ > 6: s.P.b([(X[i_] + lean_ * s0, a_ + d_ * s0), (X[i_] + lean_ * (s0 + s1) / 2 + g.normal() * d_ * .012, a_ + d_ * (s0 + s1) / 2), (X[i_] + lean_ * s1, a_ + d_ * s1)], [w, w * .85, .3], tone=g.uniform(.55, .9) * s.pale, dry=g.uniform(.2, .6), n=20, dt=.0004, ends=(.06, .6))
                v_ += 200 * hb / (x1 - x0) * g.choice([.07, .12, .34, .70], p=[.3, .25, .25, .2]) * g.uniform(.8, 1.3) + .6
        k = np.linspace(0, 199, 9).astype(int)
        for p, q in zip(k, k[1:]):          # the edge from which the rock breaks
            if a and g.rand() < .8: s.P.b(np.stack([X[p:q], up[p:q]], 1)[::4], [.6, line * .7, .5], tone=.85 * s.pale, dry=.7)
    # ravines: they fall from the notches of the rock and part the slopes
    T = np.zeros_like(s.B.A); W = top[1] - top[0]
    for j in range(spurs):
        u = (j + .5 + g.uniform(-.2, .2)) / spurs; y = np.linspace(y0 + H * (steps[0][0] + steps[0][1] * .96 if steps else .02), y1, 14); x = np.array([xl(q) + (xr(q) - xl(q)) * u for q in y]) + nd.gaussian_filter1d(g.normal(size=14), 3.5) * H * .07 * np.linspace(0, 1, 14); q = np.stack([x, y], 1); wd = H * (.04 + .10 * np.linspace(0, 1, 14)); z = np.concatenate([q, (q - np.stack([wd, 0 * wd], 1))[::-1]]); np.maximum(T, g1(s.P.inside(z).astype(f4), 5 * s.u) * .9, out=T); s.P.b(q[1:-2], np.array([.6, 2.6, 1.4, .4]) * line / 3, tone=.75 * s.pale, dry=.9)
    for _ in range(int((base[1] - base[0]) / 70)):
        y = y0 + H * g.uniform(.15, .97); x = g.uniform(xl(y) + 4, xr(y) - 4)
        if mask_at(M, x, y): continue
        q = (x - (xl(y) + xr(y)) / 2) / (xr(y) - xl(y)) * 2 + g.normal() * .3; l = H * g.uniform(.10, .22); s.P.b([(x, y), (x + q * l * .5, y + l * .5), (x + q * l * 1.05, y + l * .8)], [.5, g.uniform(1.6, 3.6), .4], tone=g.uniform(.25, .5) * s.pale, dry=.95, n=12, dt=.0003)
    for _ in range(trees):
        y = y0 + H * (1 - g.uniform(.03, .6) ** 1.3); x = g.uniform(xl(y) + 6, xr(y) - 6)
        if mask_at(M, x, y): continue
        z = H * g.uniform(.012, .030) + 2; z *= g.uniform(.8, 1.5); [s.P.b([(x + q * z - z * .34, y - v * z + g.normal() * z * .06), (x + q * z, y - v * z - z * .12), (x + q * z + z * .34, y - v * z + z * .02)], [z * .10, z * .30, z * .08], tone=g_ * s.pale, dry=.1, n=14, dt=.0002, ends=(.35, .35)) for q, v, g_ in ((-.45, .05, .62), (.40, .0, .66), (-.15, .34, .46), (.32, .36, .40), (.05, .68, .34), (.0, .02, .70))]; s.P.b([(x, y), (x + 1, y + z * .5)], [1.2, .6], tone=.6 * s.pale, n=5)
    s.part([(*P[0], 1), *map(tuple, P[2:37:3]), (*P[39], 1), *map(tuple, P[42:-42:2]), (*P[-40], 1), *map(tuple, P[-38:-2:3]), (*P[-1], 1)], 0, line, (), 0, 0, keep=False, open=(3,))
    fall = np.clip((y1 - s.y) / (H * .30), 0, 1); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(m * (.25 + .75 * fall) * tone * (1 + .30 * s.N[2]), 0, 1).astype(f4), .9)
    K = mask(s, M) & m; fade = np.zeros_like(s.B.A); px = np.arange(s.B.W) / s.u
    for i, q in enumerate(M):          # the wash of each band goes to the very edge of the hill and dries out below
        a_, b_ = np.interp(px, q[:200, 0], q[:200, 1]), np.interp(px, q[:199:-1, 0], q[:199:-1, 1]); a_ = np.full_like(a_, y0 - H * .1) if steps[i][0] == 0 else a_; f = (s.y - np.maximum(a_, y0)[None]) / np.maximum(b_ - np.maximum(a_, y0), 1)[None]; z = m & (s.y >= a_[None]) & (s.y <= b_[None]); K |= z; np.maximum(fade, np.where(z, soft(np.clip((1.02 - f) / .42 + .22 * s.N[1], 0, 1)), 0), out=fade)
    D_ = soft(np.clip((s.x - xl(y0)) / max(xr(y0) - xl(y0), 1) - .45, 0, 1)); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(K * fade * cliff * (1.15 + .10 * s.N[2] + .5 * D_), 0, 1).astype(f4), .7);  s.wash(m & ~K, T, .35, .13 * s.pale, .7, wet=.25); D = s.dark(m, H * .12); s.wash(m & (s.y < y1 - H * .06), D, .42, .13 * s.pale, .72, wet=.2); lay(s); e = soft(np.clip((y1 - s.y) / (H * .34) + .10 * s.N[2], 0, 1)); s.B.A[:] = A0 + (s.B.A - A0) * e; s.done(m & (s.y < y1 - H * .30)); return at          # the foot of the hill goes off in mist
def mask_at(ms, x, y):
    for m in ms:
        a, c = m, np.roll(m, -1, 0); k = (a[:, 1] > y) != (c[:, 1] > y); z = a[k, 0] + (y - a[k, 1]) * (c[k, 0] - a[k, 0]) / (c[k, 1] - a[k, 1])
        if (z > x).sum() % 2: return True
    return False
def farfort(s, at, x0, x1, h=26, kind='round', towers=4, tone=.3, line=1.6, house=0, seed=0):
    """A small fort along the top line at(x) of a hill far away: a thin wall with towers, a few roofs behind."""
    g = np.random.RandomState(seed + 3); xs = np.linspace(x0, x1, max(4, int((x1 - x0) / 30))); T = np.linspace(x0, x1, towers)
    for x in T: r = h * g.uniform(.42, .56); y = at(x); hh = h * g.uniform(1.25, 1.5); o, _ = merlons([(x - r, y - hh), (x + r, y - hh)], r * .66, h * .22, kind); s.part(o + [(x + r * 1.15, y + 5, 1), (x - r * 1.15, y + 5, 1)], tone * 1.1, line, (), .3, h * .16)
    q = np.array([(x, at(x) - h * .8) for x in xs]); o, _ = merlons(q, h * .42, h * .2, kind); s.part(o + [(x1, at(x1) + 5, 1), *[(x, at(x) + 6) for x in xs[-2:1:-2]], (x0, at(x0) + 5, 1)], tone * .7, line * .9, (), .2, h * .12)
    for i in range(house): x = g.uniform(x0 + h, x1 - h); w = h * g.uniform(.7, 1.3); y = at(x) - h * .9; s.part([(x - w, y - h * .35, 1), (x - w * .5, y - h * .85, 1), (x + w * .5, y - h * .85, 1), (x + w, y - h * .35, 1)], tone, line, [([(x + w * t, y - h * .8), (x + w * t * 1.3, y - h * .4)], .8) for t in (-.3, 0, .3)], .2, 5); s.part(box(x - w * .8, y - h * .35, x + w * .8, y + h * .1), tone * .4, line, (), .2, 5)


# ---------------------------------------------------------------- halls
def pillar(s, x, y0, y1, w=30, kind='wada', tone=.16, line=3.2, bracket=1.):
    """From the beam y0 to the floor y1. wada: a wooden pillar of a Maratha house, swelling like a cypress, on a stone foot; mughal: fluted, with a cup of leaves above and below; stone: eight-sided, plain, for hill forts and older halls."""
    H = y1 - y0; k = w / 30; P = s.P
    if bracket:
        t, l = y0 + w * 2.5, w * 2.7 * bracket
        for d in (-1, 1): s.part([(x + d * w * .72, t, 1), (x + d * w * .95, t - w * .9), (x + d * l * .62, t - w * 1.15), (x + d * l * .70, t - w * 1.7), (x + d * l, t - w * 1.95), (x + d * l * 1.02, y0, 1), (x, y0, 1), (x, t, 1)], tone, line * .85, [([(x + d * w * .5, t - w * .2), (x + d * w * .8, t - w * 1.2), (x + d * l * .8, t - w * 2.1)], [.5, 1.6, .5]), ([(x + d * w * .3, t - w * .8), (x + d * w * .6, t - w * 1.7), (x + d * l * .45, t - w * 2.3)], [.4, 1.3, .3])], .28, 9 * k)
        top = t
    else: top = y0
    bs = y1 - w * 2.2; s.part([(x - w * 1.25, bs + w * .5, 1), (x + w * 1.25, bs + w * .5, 1), (x + w * 1.5, y1, 1), (x - w * 1.5, y1, 1)], tone * .8, line, [([(x - w * 1.3, y1 - w * .5), (x + w * 1.3, y1 - w * .5)], 1.4)], .3, 10 * k); s.part([(x - w * 1.02, bs, 1), (x + w * 1.02, bs, 1), (x + w * 1.24, bs + w * .5, 1), (x - w * 1.24, bs + w * .5, 1)], tone, line * .8, (), .24, 6 * k)
    cap = top + w * 1.15; s.part([(x - w * 1.16, top, 1), (x + w * 1.16, top, 1), (x + w * 1.1, top + w * .36, 1), (x + w * .74, cap, 1), (x - w * .74, cap, 1), (x - w * 1.1, top + w * .36, 1)], tone, line * .85, [([(x - w * 1.1, top + w * .36), (x + w * 1.1, top + w * .36)], 1.4)] + [([(x + w * z, top + w * .42), (x + w * z * .72, cap - 3)], [1.5, .5]) for z in (-.7, -.25, .25, .7)], .28, 8 * k)
    if kind == 'wada': pr = ((0, .70), (.10, .78), (.45, .66), (.72, .86), (.88, 1.0), (.96, .80), (1, .92))
    elif kind == 'mughal': pr = ((0, .74), (.06, .80), (.5, .72), (.80, .84), (.93, 1.05), (1, .78))
    else: pr = ((0, .86), (.5, .88), (1, .92))
    h = bs - cap; L = [(x - w * r, cap + h * t) for t, r in pr]; R = [(x + w * r, cap + h * t) for t, r in pr]; F = [([(x + w * z * r * .8, cap + h * t) for t, r in pr], [.8, 1.7, 1.2, .8]) for z in ((-.55, 0, .55) if kind != 'stone' else (-.42, .42))]
    for t in ((.05, .60) if kind != 'stone' else (.30, .34, .66, .70)):
        r = np.interp(t, *zip(*pr)) * w
        if kind == 'stone': s.P.f([(x - r, cap + h * t), (x, cap + h * t + 3), (x + r, cap + h * t)], 1.5)
        else: band(P, [(x - r + 2, cap + h * t), (x, cap + h * t + 5 * k), (x + r - 2, cap + h * t)], 6 * k, 13 * k, m='leaf', lw=1.1)
    if kind != 'stone':      # leaves that hold the foot
        for z in (-.7, -.24, .24, .7): c = V3(x + z * w, bs); s.P.f([c + (-w * .24, 0), c + (-w * .16, -w * .8), c + (0, -w * 1.25), c + (w * .16, -w * .8), c + (w * .24, 0)], 1.4, n=14)
    lay(s); s.part([(*L[0], 1), (*R[0], 1), *R[1:-1], (*R[-1], 1), (*L[-1], 1), *L[-2:0:-1]], tone, line, F, .30, w * .55)
def arcade(s, xs, y0, w=30, drop=150, tone=.12, line=3., kind='cusp', n=5, high=46):
    """Cusped arches between the pillars at xs, under the beam y0: spandrels with a flower, the beam with its carving above."""
    W = s.W
    for a, c in zip(xs, xs[1:]):
        m, h = (a + c) / 2, (c - a) / 2 - w * .7; A = arch(m, y0 + drop, h, drop * .82, kind, n)
        for z in (-1, 1): r = min(17, h * .1); flower(s, (m + z * h * .72, y0 + drop * .24), r)
        s.P.f(A + (0, -9), 1.2, raw=True); lay(s); s.part([(a + w * .3, y0, 1), (c - w * .3, y0, 1), (c - w * .3, y0 + drop, 1), (*A[-1], 1), *map(tuple, A[-3:1:-2]), (*A[0], 1), (a + w * .3, y0 + drop, 1)], tone, line, (), .24, 12)
    x0, x1 = xs[0] - w * 3, xs[-1] + w * 3; q = np.linspace(V3(x0 + 4, y0 - high * .5), V3(x1 - 4, y0 - high * .5), 200); band(s.P, q, high * .26, high * .55, m='flower', lw=1.2); lay(s); s.part(shaky(s, box(x0, y0 - high, x1, y0), 1.6, 200), tone, line, (), .22, 12)
def curtain(s, x0, x1, y0, y1, side=0, tone=.14, pattern=(50, 1.), tie=.62, saffron=0., line=3.2):
    """A hanging cloth from the rod y0 to y1. side: -1 gathered to the left, 1 to the right, 0 hangs open; tie: where it is bound."""
    n = max(5, int((x1 - x0) / 26)); g = s.g
    if side:
        xs, xo = (x0, x1) if side < 0 else (x1, x0); W = xo - xs; ty = y0 + (y1 - y0) * tie; o = [(xs, y0, 1), (xo, y0, 1), (xo - W * .10, y0 + (ty - y0) * .45), (xs + W * .62, y0 + (ty - y0) * .85), (xs + W * .32, ty, 1), (xs + W * .42, ty + (y1 - ty) * .4), (xs + W * .52, y1, 1), (xs + W * .25, y1 + 8), (xs, y1, 1), (xs, ty, 1)]
        F = [([(xs + W * t, y0 + 4), (xs + W * t * .92, y0 + (ty - y0) * .5), (xs + W * (.05 + .25 * t), ty)], np.array([.6, 2.4, 1.6, .5]) * g.uniform(.5, 1.2)) for t in np.linspace(.08, .94, n)] + [([(xs + W * (.05 + .25 * t), ty + 12), (xs + W * .42 * t, (ty + y1) / 2), (xs + W * .50 * t, y1 - 4)], np.array([1.2, 2.2, .5]) * g.uniform(.5, 1.2)) for t in np.linspace(.1, .9, max(4, n // 2))]
        tb = [(xs - W * .02, ty - 6), (xs + W * .17, ty + 6), (xs + W * .34, ty - 6)]; tassel(s.P, (xs + W * .24, ty + 8), 54, 17); band(s.P, tb, 9, 13, m='flower', lw=1.3); lay(s); s.part([(tb[0][0], tb[0][1] - 9, 1), (tb[1][0], tb[1][1] - 9), (tb[2][0], tb[2][1] - 9, 1), (tb[2][0], tb[2][1] + 9, 1), (tb[1][0], tb[1][1] + 9), (tb[0][0], tb[0][1] + 9, 1)], .05, 2., (), .1, 4, saffron)
        hem = [(xs + W * .02, y1 - 12), (xs + W * .25, y1 - 5), (xs + W * .50, y1 - 12)]
    else:
        lo = [(x0 + (x1 - x0) * i / n, y1 + 7 * math.sin(i * 1.9) + g.normal() * 2) for i in range(n + 1)]; o = [(x0, y0, 1), (x1, y0, 1), (*lo[-1], 1), *lo[-2:0:-1], (*lo[0], 1)]; F = [([(x0 + (x1 - x0) * t, y0 + 4), (x0 + (x1 - x0) * t + g.normal() * 9, (y0 + y1) / 2), (x0 + (x1 - x0) * t + g.normal() * 6, y1 - 20)], np.array([.8, 2.4, 1.4, .4]) * g.uniform(.4, 1.3)) for t in np.linspace(.05, .95, n)]; hem = [(x, y - 14) for x, y in lo]
    s.part(o, tone, line, F, .26, 26, saffron, pattern=pattern, deco=lambda: band(s.P, hem, 8, 14, m='leaf')); return o
def rolled(s, x0, x1, y0, h=54, tone=.12):
    """A curtain rolled up under the beam, held by ribbons."""
    n = max(2, int((x1 - x0) / 130)); lo = []; hi = [(x0, y0, 1), (x1, y0, 1)]
    for i in range(n + 1): lo += [(x0 + (x1 - x0) * i / n, y0 + h * .72, 1)] + ([(x0 + (x1 - x0) * (i + .5) / n, y0 + h * 1.12)] if i < n else [])
    for i in range(1, n): tassel(s.P, (x0 + (x1 - x0) * i / n, y0 + h * .7), 40, 13); lay(s)
    s.part(hi + lo[::-1], tone, 3., [([(x0 + (x1 - x0) * (i + a) / n, y0 + h * z), (x0 + (x1 - x0) * (i + .5) / n, y0 + h * (z + .26)), (x0 + (x1 - x0) * (i + 1 - a) / n, y0 + h * z)], [.4, 1.9, .4]) for i in range(n) for a, z in ((.04, .15), (.08, .42), (.14, .66))], .26, 12)
def bolster(s, x, y, w, h, tone=.1, pattern=(38, .8), saffron=0.):
    """A long round cushion, its end seen: a gathered rosette."""
    a = np.linspace(0, 6.3, 20); c = V3(x + w - h * .32, y - h / 2); [s.P.f([c + V3(math.cos(t) * .30, math.sin(t)) * h * .08, c + V3(math.cos(t) * .55, math.sin(t)) * h * .40], [1.2, .4], n=6) for t in a[::1]]; lay(s); s.part([tuple(c + V3(math.cos(t) * .56, math.sin(t)) * h * .47) for t in a[:-1:2]], tone * .6, 2.2, (), .2, 6, saffron); s.part([(x - w, y - h * .5), (x - w + h * .15, y - h), (x, y - h * 1.03), (x + w - h * .3, y - h * .98), (x + w - h * .05, y - h * .5), (x + w - h * .3, y, 1), (x - w + h * .15, y, 1)], tone, 3., [([(x - w + h * .5, y - h * .95), (x - w + h * .34, y - h * .5), (x - w + h * .5, y - h * .06)], [.6, 1.8, .5]), ([(x + w - h * .75, y - h * .95), (x + w - h * .58, y - h * .5), (x + w - h * .75, y - h * .06)], [.6, 1.6, .5])], .24, h * .24, saffron, pattern=pattern)
def seat(s, x, y, w, h=120, tone=.36, back=True, canopy=False, saffron=0., steps=0):
    """A low throne on lion-less, turned legs: cloth on the seat, bolster, and for a king a high back with a leaf crest. y: the floor; the seat is at y - h. People on it are drawn before."""
    t = y - h
    if steps: s.part(shaky(s, box(x - w * .55, y - 40, x + w * .55, y)), .12, 2.8, [([(x - w * .53, y - 20), (x + w * .53, y - 20)], 1.4)], .24, 10)
    s.part([(x - w, t, 1), (x + w, t, 1), (x + w + 5, t + h * .27, 1), (x, t + h * .30), (x - w - 5, t + h * .27, 1)], .05, 3., (), .2, 10, saffron, deco=lambda: band(s.P, [(x - w + 6, t + h * .13), (x, t + h * .15), (x + w - 6, t + h * .13)], h * .085, h * .19, m='flower'))
    n = int(w / 26); s.part(box(x - w * .97, t + h * .27, x + w * .97, t + h * .62), tone, 2.8, [([(x - w * .93 + i * w * 1.86 / n, t + h * .31), (x - w * .93 + (i + .5) * w * 1.86 / n, t + h * .56), (x - w * .93 + (i + 1) * w * 1.86 / n, t + h * .31)], [.6, 1.7, .6]) for i in range(n)], .26, 10)
    for X in (x - w * .88, x, x + w * .88): z = h * .10; s.part([(X - z, t + h * .62, 1), (X + z, t + h * .62, 1), (X + z * .6, t + h * .72), (X + z * 1.15, t + h * .84), (X + z * .6, t + h * .93), (X + z * 1.1, y, 1), (X - z * 1.1, y, 1), (X - z * .6, t + h * .93), (X - z * 1.15, t + h * .84), (X - z * .6, t + h * .72)], tone * 1.4, 2.4, (), .3, 6)
    if back: B_ = [(x - w * .98, t, 1), (x - w * 1.02, t - w * .42), (x - w * .80, t - w * .74), (x - w * .40, t - w * .80), (x, t - w * 1.06, 1), (x + w * .40, t - w * .80), (x + w * .80, t - w * .74), (x + w * 1.02, t - w * .42), (x + w * .98, t, 1)]; e = [(p[0] * .90 + x * .10, p[1] * .90 + (t - w * .12) * .10) for p in B_]; s.part(B_, .10, 3.4, (), .24, 18, pattern=(46, 1.), deco=lambda: (band(s.P, e[:5], 8, 14, m='leaf'), band(s.P, e[4:], 8, 14, m='leaf')))
def umbrella(s, x, y0, y1, r=120, saffron=0., tone=.1):
    """The royal umbrella on its pole (y0 the top, y1 the foot)."""
    c = y0 + r * .46; n = 9; lo = []
    for i in range(n + 1): lo += [(x - r + 2 * r * i / n, c + r * .04 * math.sin(i / n * 3.14), 1)] + ([(x - r + 2 * r * (i + .5) / n, c + r * .15)] if i < n else [])
    b(s, [(x, y0 + 4), (x + 1, y0 - r * .22)], [3.4, 2.6, .7], dry=0)
    for i in range(1, 2 * n, 2): s.P.b([lo[i], (lo[i][0], lo[i][1] + r * .06)], [1.6, 2.8, .8], tone=.9 * s.pale, dry=.1, n=6)
    band(s.P, [(x - r * .95, c - r * .06), (x, c - r * .02), (x + r * .95, c - r * .06)], 7, 13, m='leaf'); lay(s)
    s.part([(x - r, c, 1), (x - r * .82, c - r * .26), (x - r * .42, y0 + r * .08), (x, y0, 1), (x + r * .42, y0 + r * .08), (x + r * .82, c - r * .26), (x + r, c, 1), *lo[-2:0:-1]], tone, 3., [([(x, y0 + 3), (x + r * t * .7, y0 + r * .16), (x + r * t, c - r * .1)], [.5, 1.7, .6]) for t in (-.72, -.40, .0, .40, .72)], .24, 18, saffron); stick(s, (x, c), (x, y1), 5)
def stick(s, a, c, w, tone=.4, line=2.):
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]) * w; m = (a + c) / 2 + n / w * s.g.normal() * 1.5; return s.part([(*(a - n), 1), tuple(m - n), (*(c - n), 1), (*(c + n), 1), tuple(m + n), (*(a + n), 1)], tone, line, (), .3, w * .8)
def lamp(s, x, y, h=300, lit=True):
    """A brass lamp on a turned stand, with one flame at its spout."""
    k = h / 300
    if lit: flame(s, (x + 33 * k, y - h - 4 * k), 46 * k)
    s.part([(x - 34 * k, y - h, 1), (x + 26 * k, y - h - 3 * k, 1), (x + 38 * k, y - h - 6 * k), (x + 20 * k, y - h + 16 * k), (x, y - h + 22 * k), (x - 22 * k, y - h + 16 * k)], .3, 2.4 * k + .4, (), .3, 6)
    pr = ((0, 5), (.10, 5), (.12, 11), (.135, 13.5), (.15, 11), (.17, 5), (.30, 6), (.335, 13), (.36, 16), (.385, 13), (.42, 6), (.62, 7), (.655, 15), (.68, 18), (.705, 15), (.74, 8), (.86, 12), (.93, 34), (.97, 46), (1, 50)); t0 = y - h + 20 * k; H = y - t0; s.part([(x - pr[0][1] * k, t0, 1), (x + pr[0][1] * k, t0, 1), *[(x + r * k, t0 + H * t) for t, r in pr[1:-1]], (x + 50 * k, y, 1), (x - 50 * k, y, 1), *[(x - r * k, t0 + H * t) for t, r in pr[-2:0:-1]]], .26, 2.6 * k + .4, [([(x - r * k * .9, t0 + H * t), (x + r * k * .9, t0 + H * t)], 1.3) for t, r in pr if r in (13.5, 16, 18, 34)], .32, 8 * k)
def flame(s, c, h):
    c = V3(*c); q = [c + p * h for p in np.array([(-.20, -.02), (-.24, -.30), (-.08, -.68), (.04, -1.05), (.14, -.62), (.24, -.28), (.16, 0)])]; b(s, sp(q, 40)[::4], np.array([.5, 1.3, .5, 1.3, .5]) * min(1, h / 45), tone=.6, dry=.4); s.wash(s.P.inside(sp(q, 60)), None, .1, .75, .9, colour=True, rim=.1)
def glow(s, c, r, night=.0):
    """Light of a flame on the air around: a very light breath of saffron."""
    d = np.hypot(s.x - c[0], s.y - c[1]) / r; a = np.clip(1 - d, 0, 1) ** 2 * .22 * (1 - s.B.cover * .5); s.B.Y[:] = np.maximum(s.B.Y, a.astype(f4))
def carpet(s, x0, x1, y0, y1, skew=.12, tone=.1, saffron=0.):
    """A carpet on the floor, seen flat from in front: field with flowers, border."""
    d = (x1 - x0) * skew; o = [(x0 + d, y0, 1), (x1 - d, y0, 1), (x1, y1, 1), (x0, y1, 1)]; e = lambda t: [V3(x0 + d + (-d) * (y - y0) / (y1 - y0) + 0, y) for y in ()]
    c = V3((x0 + x1) / 2, (y0 + y1) / 2); I = [c + (V3(*p[:2]) - c) * (.93, .72) for p in o]; bw = (y1 - y0) * .055 + 2; deco = lambda: [band(s.P, np.linspace(p, q, 80), bw * (.8 if i % 2 == 0 else 1.2), bw * 2.3, m='flower', lw=1.1) for i, (p, q) in enumerate(zip(I, I[1:] + I[:1]))]
    for i in range(int((x1 - x0) / 13)): x = x0 + (i + .5) * 13; s.P.f([(x, y1), (x + s.g.normal() * 3, y1 + 12)], [1.1, .3], n=5)
    lay(s); s.part(shaky(s, o, 1.6, 200), tone, 2.8, (), .14, 12, saffron, pattern=(64, 1.1), deco=deco)
def window(s, x, y, w, h, kind='cusp', bars=0, view=None, tone=.12, sill=True, line=3.):
    """An opening in a wall: x the middle, y the sill, w half width. view(): draws what is seen through it, before the frame is drawn. bars: how many upright bars. The land behind keeps free paper."""
    A = arch(x, y - h * .72, w, h * .28, kind, 5)
    if bars: [stick(s, (x + w * t, y - h * .98 + abs(t) * h * .2), (x + w * t, y), 4.) for t in np.linspace(-1, 1, bars + 2)[1:-1]]
    q = np.concatenate([[(x - w, y)], A, [(x + w, y)]]); O = [(x - w * 1.24, y + 6, 1), (x - w * 1.24, y - h * 1.12, 1), (x + w * 1.24, y - h * 1.12, 1), (x + w * 1.24, y + 6, 1), (x + w, y, 1), (*A[-1], 1), *map(tuple, A[-3:1:-2]), (*A[0], 1), (x - w, y, 1)]
    if sill: s.part(shaky(s, box(x - w * 1.36, y, x + w * 1.36, y + h * .07)), tone, line, (), .3, 7)
    keep = s.B.cover.copy(); [flower(s, (x + z * w * .80, y - h * .97), w * .11) for z in (-1, 1)]; lay(s); s.part(O, tone, line, (), .26, 10); m = s.P.inside(q); return m
def door(s, x, y, w, h, open=True, tone=.3, line=3., kind='square'):
    """A wooden door in its carved frame; open: one leaf turned inward, dark behind."""
    if open: s.part([(x - w, y - h, 1), (x - w * .52, y - h * .93, 1), (x - w * .52, y - h * .03, 1), (x - w, y, 1)], tone, line * .8, [([(x - w * .90, y - h * .8), (x - w * .62, y - h * .77)], 1.4), ([(x - w * .90, y - h * .45), (x - w * .62, y - h * .45)], 1.4), ([(x - w * .90, y - h * .12), (x - w * .62, y - h * .14)], 1.4)], .3, 8)
    else:
        for d in (-1, 1): [s.P.f([(x + d * w * .14, y - h * (v + .20)), (x + d * w * .86, y - h * (v + .20)), (x + d * w * .86, y - h * v), (x + d * w * .14, y - h * v), (x + d * w * .14, y - h * (v + .20))], 1.5, raw=True) for v in (.06, .30, .54, .76)]
        a = np.linspace(0, 6.3, 16); [s.P.f(np.stack([x + d * w * .12 + 7 * np.cos(a), y - h * .5 + 8 * np.sin(a)], 1), 1.8, raw=True) for d in (-1, 1)]; lay(s); b(s, [(x, y - h), (x + 1, y - h * .5), (x, y)], [1.6, 3., 1.8]); s.part(box(x - w, y - h, x + w, y), tone, line * .8, (), .3, 14)
    f0 = w * .26; band(s.P, [(x - w - f0 * .5, y - 4), (x - w - f0 * .5, y - h - f0 * .4)], f0 * .24, f0 * .6, m='flower'); band(s.P, [(x + w + f0 * .5, y - 4), (x + w + f0 * .5, y - h - f0 * .4)], f0 * .24, f0 * .6, m='flower'); band(s.P, [(x - w - f0 * .4, y - h - f0 * .5), (x + w + f0 * .4, y - h - f0 * .5)], f0 * .24, f0 * .6, m='leaf'); lay(s)
    s.part([(x - w - f0, y, 1), (x - w - f0, y - h - f0, 1), (x + w + f0, y - h - f0, 1), (x + w + f0, y, 1), (x + w, y, 1), (x + w, y - h, 1), (x - w, y - h, 1), (x - w, y, 1)], tone * .5, line, (), .26, 8)
    if open: s.part(box(x - w, y - h, x + w, y), .86, 2., (), 0, 0)
def boards(s, y, x0=30, x1=1610, n=5, step=34, tone=.4):
    """The floor of a hall: long thin joints, broken off."""
    for i in range(n):
        z = y + step * i * (1 + .25 * i)
        for x in np.arange(x0, x1 - 100, 300): l = s.g.uniform(120, 330); a = x + s.g.uniform(0, 80); b(s, [(a, z), (a + l * .5, z + s.g.normal() * 2), (min(a + l, x1), z + s.g.normal() * 2)], [.5, s.g.uniform(1.2, 2.6), .3], tone=tone * s.g.uniform(.6, 1.1), dry=.9)


# ---------------------------------------------------------------- tents and camp
def valance(s, x0, x1, y, h, n=None, tone=.05, bow=0., line=2.4, saffron=0.):
    """The hanging border under a tent roof: a row of tongues with a tassel each."""
    n = n or max(4, int((x1 - x0) / (h * 1.1))); w = (x1 - x0) / n; Y = lambda t: y + bow * math.sin(t * math.pi); o = [(x0, y, 1)] + [(x0 + (x1 - x0) * t, Y(t)) for t in (.25, .5, .75)] + [(x1, y, 1)]
    for i in range(n)[::-1]: a, c = x0 + w * (i + 1), x0 + w * i; t0, t1 = (i + 1) / n, i / n; o += [(a, Y(t0) + h * .55, 1), ((a * .7 + c * .3), Y(t0) + h * .95), ((a + c) / 2, Y((t0 + t1) / 2) + h * 1.12, 1), ((a * .3 + c * .7), Y(t1) + h * .95)]
    o += [(x0, y + h * .55, 1)]
    for i in range(n): t = (i + .5) / n; p = V3(x0 + w * (i + .5), Y(t) + h * .56); [s.P.f([p + (0, -h * .26), p + (z * w * .20, h * .02), p + (0, h * .32)], [.6, 1.5, .5], n=10) for z in (-1, 1)]; s.P.f([p + (0, -h * .12), p + (0, h * .16)], [1.2, 2.6, .6], n=6); a = np.linspace(0, 6.3, 10); s.P.f(p + (w * .5, -h * .28) + np.stack([np.cos(a), np.sin(a)], 1) * h * .05, 1.3, raw=True) if i < n - 1 else None
    lay(s); s.part(o, tone, line, (), .16, 8, saffron)
def pavilion(s, x, y, w, h, tone=.06, stripes=True, door=True, line=3.4, flag=60, saffron=0., inside=.72, ropes=True):
    """A great Mughal tent: ridge between two poles, high roof with stripes, tongued border, cloth walls with arches, the front drawn aside. y: the ground, w: half width, h: height to the ridge."""
    e, r = y - h * .50, w * .46; R = lambda t: V3(x + r * t, y - h + h * .02 * math.cos(t * 1.5)); g = s.g
    if ropes:
        for d in (-1, 1):
            for t, l in ((1., 1.32), (.98, 1.20)): p, q = V3(x + d * w * t, e + 6), V3(x + d * w * l, y + 8); b(s, [p, (p + q) / 2 + (0, 7), q], [1., 1.6, 1.], dry=.3); b(s, [q + (d * 5, -14), q + (-d * 3, 7)], [2.8, 2., 1.2], dry=.1)
    for d in (-1, 1):
        p = V3(x + d * r, y - h); b(s, [p + (0, 4), p + (0, -h * .10)], [3., 2.4, 1.2], dry=.1); ball(s, p + (0, -h * .05), h * .013); flag and banner(s, tuple(p), tuple(p + (0, -h * .10 - flag * .7)), flag, .1, saffron)
    lay(s); valance(s, x - w * 1.02, x + w * 1.02, e - 4, h * .085, tone=tone, bow=h * .02, line=line * .75, saffron=saffron)
    if door:      # the dark inside with the cloth of the door gathered at both sides
        dw, dt = w * .24, e + h * .06
        for d in (-1, 1): s.part([(x + d * dw * .45, dt, 1), (x + d * dw * 1.25, dt, 1), (x + d * dw * 1.32, y - h * .22), (x + d * dw * 1.45, y, 1), (x + d * dw * .98, y, 1), (x + d * dw * 1.02, y - h * .20), (x + d * dw * .86, y - h * .34)], tone, line * .75, [([(x + d * dw * z, dt + 6), (x + d * dw * (1.0 + (z - .8) * .3), y - h * .23), (x + d * dw * (z * .5 + .72), y - 6)], [.6, 1.7, .5]) for z in (.7, .9, 1.1)], .24, 9); band(s.P, [(x + d * dw * .98, y - h * .22), (x + d * dw * 1.34, y - h * .225)], 4, 9, m='leaf')
        s.part(box(x - dw * 1.05, dt, x + dw * 1.05, y - 2), inside, 2., (), 0, 0, lines=False)
    # cloth walls: panels with an arch each
    n = 4
    for d in (-1, 1):
        for i in range(n):
            a, c = x + d * w * (.36 + .62 * i / n), x + d * w * (.36 + .62 * (i + 1) / n); m, z = (a + c) / 2, abs(c - a) / 2 * .70; A = arch(m, y - h * .27, z, h * .10, 'cusp', 3); s.P.f(np.concatenate([[(m - z, y - h * .06)], A, [(m + z, y - h * .06)]]), 1.3, raw=True); [s.P.f([(m, y - h * v), (m + q * z * .42, y - h * (v + .03)), (m + q * z * .26, y - h * (v + .055))], [.6, 1.6, .3], n=8) for v in (.10, .16, .22) for q in (-1, 1)]; s.P.f([(m, y - h * .07), (m, y - h * .30)], 1., n=8); s.P.f([(c, e + h * .07), (c + d * 2, y - h * .2), (c + d * 3, y - 3)], [.8, 1.7, .7])
        lay(s); s.part([(x + d * w * .30, e, 1), (x + d * w * .98, e, 1), (x + d * w * 1.0, y - h * .2), (x + d * w * 1.02, y, 1), (x + d * w * .34, y, 1)], tone, line * .85, (), .24, w * .08)
        band(s.P, [(x + d * w * .36, y - 9), (x + d * w * 1.0, y - 9)], 5, 11, m='leaf') if False else None
    # roof: it hangs in between poles and edge
    lo = [(x + w * 1.04 * t, e + h * .012 * math.sin(abs(t) * 9)) for t in np.linspace(1, -1, 9)]; roof = [(*R(-1), 1), tuple(R(-.5) + (0, h * .022)), tuple(R(0) + (0, h * .03)), tuple(R(.5) + (0, h * .022)), (*R(1), 1), (x + w * .70, y - h * .74), (*lo[0], 1), *lo[1:-1], (*lo[-1], 1), (x - w * .70, y - h * .74)]
    line_ = lambda t: [R(t), V3(x + (r * t * .62 + w * 1.04 * t * .38), y - h * .74), V3(x + w * 1.04 * t, e)]; T = np.linspace(-.9, .9, 13); F = [(line_(t), np.array([.8, 1.7, .8]) * g.uniform(.7, 1.2)) for t in T]
    if stripes:
        for a, c in zip(T[::2], T[1::2]): q = np.concatenate([sp(line_(a), 20), sp(line_(c), 20)[::-1]]); s.wash(mask(s, [q]) & (s.B.cover < .5), None, .1, .30 * s.pale, .6)
    s.part(roof, tone, line, F, .22, w * .10)
def belltent(s, x, y, w, h, tone=.05, line=2.8, open=True, flag=0, patch=True):
    """A soldier's tent: one pole, cloth pulled down to pegs, a flap turned back."""
    g = s.g; lean = g.normal() * w * .04; T = V3(x + lean, y - h)
    if flag: banner(s, tuple(T), tuple(T + (0, -flag * 1.2)), flag, .2)
    b(s, [T + (0, 5), T + (0, -h * .10)], [2.6, 2., 1.], dry=.1)
    if open: s.part([(*(T + (-w * .03, h * .24)), 1), (x + w * .10, y, 1), (x - w * .30, y, 1)], .74, 2., (), 0, 0); s.part([(*(T + (-w * .03, h * .24)), 1), (x + w * .16, y - h * .34), (x + w * .34, y - h * .08, 1), (x + w * .10, y, 1)], tone, line * .8, [([(x + w * .04, y - h * .5), (x + w * .17, y - h * .16)], [.5, 1.5, .4])], .2, 6)
    n = 8; lo = [(x + w * math.cos(a), y + w * .07 * math.sin(a), 1) for a in np.linspace(0, math.pi, n)]; o = [(*T, 1), (x + w * .46, y - h * .44)]
    for i, p in enumerate(lo): o += [p] + ([((p[0] + lo[i + 1][0]) / 2, (p[1] + lo[i + 1][1]) / 2 - h * .025)] if i < n - 1 else [])
    for p in (lo[0], lo[1], lo[-2], lo[-1]): d = np.sign(p[0] - x); b(s, [p[:2], (p[0] + d * w * .16, p[1] + h * .05)], 1.2, dry=.3); b(s, [(p[0] + d * w * .18, p[1] + h * .01), (p[0] + d * w * .15, p[1] + h * .075)], [2.2, 1.], dry=0)
    F = [([T + (0, 6), T * .5 + V3(*p[:2]) * .5 + (0, h * .04), V3(*p[:2])], np.array([.5, 1.8, .6]) * g.uniform(.6, 1.2)) for p in lo[1:-1]]; o += [(x - w * .46, y - h * .44)]
    if patch: c = V3(x - w * .38, y - h * .26); s.P.f([c, c + (w * .13, -4), c + (w * .15, h * .10), c + (w * .02, h * .11), c], 1.2, raw=True); lay(s)
    s.part(o, tone, line, F, .24, w * .16)
def awning(s, x, y, w, h, tone=.06, posts=4, saffron=0., line=3.):
    """A shamiana: a flat cloth on posts, with a tongued border, open below."""
    e = y - h; valance(s, x - w, x + w, e, h * .13, tone=tone, bow=h * .02, line=line * .75, saffron=saffron)
    for i, t in enumerate(np.linspace(-.97, .97, posts)): X = x + w * t; band_ = [(X - 8, v) for v in ()]; s.part([(X - 6, e, 1), (X + 6, e, 1), (X + 7, y, 1), (X - 7, y, 1)], .2, 2., [([(X - 7, y - h * v), (X + 7, y - h * v - 9)], 1.8) for v in np.linspace(.1, .85, 8)], .3, 5)
    s.part([(x - w * .84, e - h * .24, 1), (x, e - h * .21), (x + w * .84, e - h * .24, 1), (x + w * 1.02, e, 1), (x, e + h * .02), (x - w * 1.02, e, 1)], tone, line, [([(x + w * .84 * t, e - h * .22), (x + w * 1.0 * t, e - 2)], [.7, 1.6, .7]) for t in np.linspace(-.8, .8, 9)], .2, 12, pattern=(56, 1.))
    for d in (-1, 1): p, q = V3(x + d * w * 1.0, e), V3(x + d * w * 1.26, y + 6); b(s, [p, (p + q) / 2 + (0, 8), q], [1., 1.6, 1.], dry=.3)
def screen(s, x0, x1, y, h, tone=.08, n=None, line=2.6, saffron=0.):
    """The cloth wall that shuts off a great man's camp: arch beside arch, a flowering plant in each, poles between."""
    n = n or max(2, int((x1 - x0) / (h * .56))); w = (x1 - x0) / n
    for i in range(n + 1): X = x0 + w * i; stick(s, (X, y - h * 1.10), (X, y), 3.4)
    for i in range(n):
        m = x0 + w * (i + .5); z = w * .34; A = arch(m, y - h * .60, z, h * .24, 'cusp', 5); s.P.f(np.concatenate([[(m - z, y - h * .12)], A, [(m + z, y - h * .12), (m - z, y - h * .12)]]), 1.4, raw=True); s.P.f([(m, y - h * .14), (m + 2, y - h * .4), (m, y - h * .60)], [1.8, 1.4, .8])
        for v in (.20, .30, .40, .50):
            for q in (-1, 1): p = V3(m, y - h * v); s.P.f([p, p + (q * z * .30, -h * .05), p + (q * z * .52, -h * .035)], [.6, 1.3, .3], n=10); c = p + (q * z * .56, -h * .045); [s.P.f([c, c + V3(math.cos(a), math.sin(a)) * h * .022], [.6, 1.5, .4], n=5) for a in np.linspace(0, 5.2, 5)]
    c = V3(0, 0); lay(s); up = [(x0 + (x1 - x0) * t, y - h + 5 * abs(math.sin(t * n * 3.14))) for t in np.linspace(0, 1, 2 * n + 1)]; band(s.P, [(p[0], p[1] + h * .045) for p in up], h * .018 + 1, h * .05, m='leaf', lw=1.1); lay(s)
    s.part([(*up[0], 1), *up[1:-1], (*up[-1], 1), (x1, y, 1), *[(x0 + (x1 - x0) * t, y + s.g.normal() * 3) for t in (.75, .5, .25)], (x0, y, 1)], tone, line, [([(x0 + w * (i + .5 * (j % 2)) + 6 * j, y - h * .93), (x0 + w * i + 6 * j + 4, y - 5)], [.4, 1.2, .3]) for i in range(n) for j in (0,)], .2, 14, saffron)
def fire(s, at, k=1., tone=.62):
    """An open fire: crossed branches, tongues of flame, sparks."""
    c = V3(*at); g = s.g
    for a, d in (((-78, 4), (54, -16)), ((-50, -18), (76, 6)), ((-26, 10), (36, 2))): stick(s, c + V3(*a) * k, c + V3(*d) * k, 6 * k, .5, 2.2 * k ** .5)
    T = [(-30, 70, -8), (0, 128, 10), (28, 84, 2), (-12, 100, -20), (14, 60, 16)]; q = [c + V3(x, y) * k for x, y in ((-46, -8), (-50, -36), (-36, -78), (-30, -46), (-16, -84), (6, -140), (12, -88), (26, -62), (38, -96), (46, -40), (42, -8))]
    s.P.b(sp([q[i] for i in (0, 1, 2)], 20), [.6, 1.8 * k, .4], tone=tone * s.pale, dry=.6); s.P.b(sp([q[i] for i in (3, 4, 5)], 20), [.4, 1.9 * k, .4], tone=tone * s.pale, dry=.6); s.P.b(sp([q[i] for i in (5, 6, 7)], 20), [.4, 2. * k, .5], tone=tone * s.pale, dry=.6); s.P.b(sp([q[i] for i in (8, 9, 10)], 20), [.4, 2.1 * k, .6], tone=tone * s.pale, dry=.6)
    o = [(*q[0], 1), tuple(q[1]), (*q[2], 1), (*q[3], 1), tuple(q[4]), (*q[5], 1), tuple(q[6]), (*q[7], 1), (*q[8], 1), tuple(q[9]), (*q[10], 1)]; s.part(o, 0, 1., (), 0, 0, .75, lines=False)
    for _ in range(7): p = c + V3(g.normal() * 34, -g.uniform(120, 210)) * k; s.wash(mask(s, [[p, p + (4 * k, -3 * k), p + (2 * k, 5 * k)]]), None, .1, .7, .95, colour=True)
def camp(s, y, x0, x1, n, h=60, tone=.10, seed=0, smoke=2, flags=2):
    """A far camp: small tents of several kinds in uneven rows, thin smoke."""
    g = np.random.RandomState(seed + 21); xs = np.linspace(x0, x1, n) + g.normal(size=n) * (x1 - x0) / n * .22; yz = y + g.uniform(-.28, .20, n) * h; o = np.argsort(-yz)
    for i in o:
        k = h * g.uniform(.75, 1.15) * (1 + (yz[i] - y) / h * .5); z = xs[i]; q = g.rand(); w = k * (.62 if q < .6 else 1.05); Y = yz[i]
        if q < .6: s.part([(z, Y - k, 1), (z + w * .42, Y - k * .45), (z + w, Y, 1), (z, Y + 2), (z - w, Y, 1), (z - w * .42, Y - k * .45)], tone, 1.9, [([(z, Y - k), (z + w * t, Y - 2)], [.5, 1.2, .4]) for t in (-.4, .35)], .28, k * .12); s.P.b([(z, Y - k), (z, Y - k * 1.12)], 1.4, tone=.8 * s.pale, n=5)
        else: s.part([(z - w * .5, Y - k, 1), (z + w * .5, Y - k, 1), (z + w, Y - k * .45, 1), (z - w, Y - k * .45, 1)], tone, 1.9, [([(z + w * .5 * t, Y - k), (z + w * t, Y - k * .47)], [.6, 1.3, .5]) for t in (-.5, 0, .5)], .26, k * .12); s.part([(z - w * .9, Y - k * .45, 1), (z + w * .9, Y - k * .45, 1), (z + w * .92, Y, 1), (z - w * .92, Y, 1)], tone * .8, 1.7, [([(z - w * .1, Y - k * .4), (z - w * .16, Y)], [2., 5., 3.])], .28, k * .1)
    for i in range(flags): x = g.uniform(x0, x1); s.P.b([(x, y - h * .5), (x, y - h * 1.9)], 1.2, tone=.7 * s.pale); s.P.b([(x, y - h * 1.85), (x + h * .3, y - h * 1.75), (x + h * .55, y - h * 1.72)], np.array([.12, .10, .02]) * h, tone=.6 * s.pale, dry=.5)
    for i in range(smoke): smoke_(s, (g.uniform(x0, x1), y - h * .8), h * 2.6, seed + i)
def smoke_(s, at, h, seed=0, tone=.20, w=.16):
    """Smoke that rises and leans: a few long strokes of a broad pale brush that run dry. Wide (w from .4): dust, level strokes heaped one over the other."""
    g = np.random.RandomState(seed + 5); x, y = at; q = np.linspace(0, 1, 9); T = min(tone, .30) * s.pale
    if w >= .4:
        for i in range(max(3, int(h / 34))): v = (i + .5) / max(3, int(h / 34)); L = h * w * (1.5 - .9 * v) * g.uniform(.7, 1.1); c = x + g.normal() * h * .10 + h * .16 * v; s.B.stroke(np.stack([c - L + 2 * L * q, y - h * .72 * v - h * .05 * np.sin(q * 3.1) + g.normal(size=9) * 1.2], 1)[::g.choice((-1, 1))] * s.u, h * .030 * np.interp(q, (0, .3, .7, 1), (.6, 1., .9, .4)), T * (.75 - .45 * v), dry=.75, wet=.12, ends=(.12, .5))
        return
    for i in range(4):
        o = (i - 1.5) / 1.5; top = h * g.uniform(.72, 1.); f = g.uniform(0, 1.5); c = x + h * (.05 * np.sin(q * 5 + f) + .24 * q ** 1.6) + o * h * w * .62 * q ** .8; s.B.stroke(np.stack([c, y - top * q], 1) * s.u, h * w * np.interp(q, (0, .35, .8, 1), (.05, .16, .22, .12)), T * g.uniform(.6, .95), dry=.72, wet=.12, ends=(.08, .6))


def puffs_(s, at, h, w, seed=0, tone=.16):
    """Dust thrown up by stones or hooves: soft round puffs heaped on each other, wide and denser at the ground, open and pale at the top. at: middle of the foot; h, w: height and width."""
    g = np.random.RandomState(seed + 9); x, y = at; a = np.zeros_like(s.x)
    for i in range(46):
        v = g.rand() ** 1.15; r = h * g.uniform(.12, .20) * (1.1 - .4 * v); cx = x + g.uniform(-.5, .5) * w * (1 - .55 * v); cy = y - r * .6 - v * h * .85; d = np.hypot(s.x - cx, (s.y - cy) * 1.12) / r + .16 * s.N[1] + .08 * s.N[2]
        lit = np.clip(.55 + .45 * ((s.x - cx) + (s.y - cy)) / r, .12, 1); a = a * (1 - .55 * soft(np.clip((1.05 - d) / .5, 0, 1))) + soft(np.clip((1.05 - d) / .5, 0, 1)) * lit * (1 - .45 * v) * .8
    a *= tone * soft(np.clip((y + 26 - s.y) / 40, 0, 1)); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a * s.pale, 0, 1).astype(f4), .92)


# ---------------------------------------------------------------- water, boats, the sea
def water(s, y0, y1, x0=20, x1=1620, tone=.16, n=60, calm=1., bank=True):
    """A river or a lake seen flat: broken strokes that lengthen towards us, a pale wash, some paper left for the light."""
    g = s.g; m = (s.y > y0) & (s.y < y1) & (s.x > x0) & (s.x < x1); v = np.clip((s.y - y0) / (y1 - y0), 0, 1); rx, ry = np.clip(np.minimum(s.x - x0, x1 - s.x) / 140, 0, 1), np.clip((y1 - s.y) / min(60, .45 * (y1 - y0)), 0, 1); e = soft(np.clip(rx + 1.3 * s.N[1] * rx * (1 - rx), 0, 1)) * soft(np.clip(ry + s.N[1] * ry * (1 - ry), 0, 1)); a = m * e * tone * (.35 + .65 * soft(s.N[1] * .5 + .5) * (1 - .4 * v)) * (1 + .2 * np.sin(s.y / 9 + 2 * s.N[2])); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a * s.pale, 0, 1).astype(f4), .92)
    for _ in range(n):
        q = g.rand() ** 1.3; y = y0 + (y1 - y0) * q; l = (40 + 200 * q) * g.uniform(.5, 1.3); x = g.uniform(x0, x1 - l); w = (.7 + 3.4 * q) * g.uniform(.5, 1.2); k = (2 + 7 * q) / calm; P = [(x, y), (x + l * .25, y - k * g.uniform(.3, 1)), (x + l * .5, y + k * .3), (x + l * .75, y - k * g.uniform(.2, .8)), (x + l, y)]; s.P.b(P, [.3, w, w * .6, w * .9, .3], tone=g.uniform(.3, .75) * s.pale, dry=.92, ends=(.2, .5), n=30, dt=.0006)
    if bank: [s.P.b([(x, y0 + g.normal() * 3), (x + 60, y0 + g.normal() * 4), (x + 150, y0 + g.normal() * 3)], [.5, 2.4, .5], tone=.6 * s.pale, dry=.8) for x in np.arange(x0, x1 - 120, 130)]
def waves(s, y, x0=30, x1=1610, h=26, rows=3, step=60, tone=.8):
    """The open sea: crests that lean over, combed with a dry brush, foam as white paper. y: the nearest row is lowest."""
    g = s.g
    for r in range(rows):
        k = 1 - .26 * (rows - 1 - r); Y = y - step * (rows - 1 - r) * .9; x = x0 + g.uniform(0, 90)
        while x < x1 - 60:
            l = h * g.uniform(4, 8) * k; H = h * k * g.uniform(.7, 1.3); l = min(l, x1 - x); c = [(x, Y), (x + l * .3, Y - H * .5), (x + l * .55, Y - H), (x + l * .72, Y - H * .82), (x + l * .80, Y - H * .45)]; s.P.b(c, [.4, 2.2 * k, 3.4 * k, 1.6, .3], tone=tone * s.pale, dry=.6, n=30)
            for i in range(5): u = .15 + .14 * i; q = V3(np.interp(u, (0, .55, 1), (x, x + l * .55, x + l)), Y - H * np.interp(u, (0, .55, 1), (0, .9, .2))); s.P.b([q + (0, 5 * k), q + (l * .10, H * .42), q + (l * .24, H * .62)], [.4, 1.7 * k, .3], tone=tone * .6 * s.pale, dry=.92, n=14)
            for _ in range(3): q = (x + l * g.uniform(.6, .95), Y - H * g.uniform(.5, 1.2)); s.P.b([q, (q[0] + 4, q[1] + 1)], 1.3 * k, tone=.6 * s.pale, n=4)
            x += l * g.uniform(.8, 1.15)
    m = (s.y > y - step * rows) & (s.y < y + 20); e = soft(np.clip(np.minimum(s.x - x0, x1 - s.x) / 170 + .3 * s.N[1], 0, 1)) * soft(np.clip(np.minimum(s.y - y + step * rows, y + 30 - s.y) / 60 + .3 * s.N[2], 0, 1)); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(m * e * .17 * s.pale * (.6 + .4 * s.N[1] + .25 * np.sin(s.y / 11 + s.N[2])), 0, 1).astype(f4), .95)
def hull(s, x, y, L, h, prow=.5, stern=.35, tone=.3, planks=3, line=3.2, flip=False):
    """The side of a wooden boat on the water line y; the prow to the right. Gives back rim(t): a point on its edge."""
    d = -1 if flip else 1; X = lambda t: x + d * L * (t - .5); up = [(X(0), y - h * (1 + stern)), (X(.16), y - h * (1 + stern * .35)), (X(.45), y - h * .86), (X(.75), y - h * 1.04), (X(.92), y - h * (1 + prow * .55)), (X(1.04), y - h * (1 + prow * 1.25))]; U = sp(up, 60); rim = lambda t: U[int(np.clip(t, 0, 1) * 59)]
    lo = sp([(X(.97), y), (X(.5), y + h * .05), (X(.05), y)], 20); F = []
    for i in range(1, planks + 1): v = i / (planks + 1); a = sp([tuple(U[2] * (1 - v) + V3(X(.05), y) * v), tuple(U[28] * (1 - v) + V3(X(.5), y) * v), tuple(U[56] * (1 - v) + V3(X(.94), y) * v)], 30); F.append((a[::4], np.array([.6, 1.8, 1.1, .5]) * s.g.uniform(.7, 1.2)))
    for t in np.linspace(.14, .9, max(4, int(L / 60))): p = rim(t); F.append(([p + (0, h * .10), p * .5 + V3(X(.06 + .89 * t), y) * .5, V3(X(.06 + .89 * t), y - h * .06)], np.array([.4, 1.1, .3])))
    q = U + (0, h * .10); s.P.f(q[::3], [1.4, 2., 1.4], n=60); lay(s)
    s.part([(*U[0], 1), *map(tuple, U[8:-4:8]), (*U[-1], 1), (X(1.0), y - h * .5), (*lo[0], 1), *map(tuple, lo[4:-3:4]), (*lo[-1], 1), (X(.005), y - h * .7)], tone, line, F, .3, h * .30); return rim
def sail(s, pts, tone=.05, seams=6, line=2.6, saffron=0., belly=.12):
    """A sail full of wind: corners pts (3 or 4), its seams following the belly."""
    P = [V3(*p) for p in pts]; c = sum(P) / len(P); o = []
    for i, p in enumerate(P): q = P[(i + 1) % len(P)]; m = (p + q) / 2; o += [(*p, 1), tuple(m + (m - c) * belly * (1 if i % 2 == 0 else -.25))]
    a, z = (P[0], P[-1]) if len(P) == 4 else (P[0], P[0]); e, w = P[1], P[2]; F = [([a * (1 - v) + z * v, ((a + e) / 2) * (1 - v) + ((z + w) / 2) * v + (0, np.linalg.norm(e - a) * .05), e * (1 - v) + w * v], [.4, 1.3, .4]) for v in np.linspace(.12, .88, seams)]
    return s.part(o, tone, line, F, .2, 18, saffron)
def galley(s, x, y, L=420, flip=False, tone=.3, sails=1, oars=8, saffron=0., flag=True):
    """A Maratha gallivat: low, sharp, oars and one or two leaning masts with three-cornered sails."""
    d = -1 if flip else 1; h = L * .15; k = L / 420; X = lambda t: x + d * L * (t - .5)
    for t in np.linspace(.20, .78, oars): p = V3(X(t), y - h * .62); q = p + (-d * L * .075, h * .82); stick(s, p, q, 1.8 * k, .5, 1.3 * k); s.P.b([q, q + (-d * 9 * k, 7 * k)], [4.4 * k, 3.2 * k, .6], tone=.85 * s.pale, dry=.2, n=6)
    hull(s, x, y, L, h, .9, .5, tone, 2, 3. * k ** .5, flip)
    for i in range(sails):
        t = .42 + .30 * i; H = L * (.80 - .16 * i); m0, m1 = V3(X(t), y - h * .85), V3(X(t + .05), y - h - H * .72); a, e = V3(X(t + .34 - .06 * i), y - h * 1.25), V3(X(t - .24), y - h - H * 1.05); c = V3(X(t - .30), y - h * 1.35)
        b(s, [a, (a + e) / 2 + (d * 5, 3), e + (e - a) * .04], [2.2 * k, 3.4 * k, 1.2], dry=.2); sail(s, (e, a + (0, -3), c), .04, 5, 2.2 * k ** .5, saffron, .10); stick(s, m1, m0, 3.4 * k, .4, 1.8 * k)
        if flag and i == 0: banner(s, m1 + (0, 4), m1 + (0, -L * .05), L * .10, .1, .5 if s.pale > .8 else 0)
def ship(s, x, y, L=560, flip=False, tone=.26, guns=7, flag=True, furled=False):
    """A ship of Europe about 1680: three masts with square sails, high carved stern, a row of gun ports."""
    d = -1 if flip else 1; h = L * .15; k = L / 560; X = lambda t: x + d * L * (t - .5)
    for i, (t, H, w) in enumerate(((.80, .62, .15), (.50, .74, .18), (.20, .50, .12))):
        base = y - h * .9
        for j, (a, c, z) in enumerate(((.12, .52, 1.), (.55, .80, .72), (.83, .97, .48))):
            if i == 2 and j == 2: continue
            yb, yt = base - L * H * a, base - L * H * c; W = L * w * z; q = d * L * .014; [b(s, [(X(t) - W * 1.05, yy), (X(t) + W * 1.05, yy)], [1.4 * k, 2.6 * k, 1.4 * k], dry=.1) for yy in (yt,)]
            if furled: s.part([(X(t) - W, yt - 2, 1), (X(t) + W, yt - 2, 1), (X(t) + W * .9, yt + 15 * k), (X(t), yt + 20 * k), (X(t) - W * .9, yt + 15 * k)], .1, 2., [([(X(t) + W * u, yt), (X(t) + W * u + 4, yt + 14 * k)], 1.3) for u in np.linspace(-.8, .8, 6)], .2, 5)
            else: s.part([(X(t) - W * .92, yt + 2, 1), (X(t), yt + 5), (X(t) + W * .92, yt + 2, 1), (X(t) + W * 1.05 + q, (yb + yt) / 2), (X(t) + W + q, yb, 1), (X(t) + q, yb - L * .022), (X(t) - W + q, yb, 1), (X(t) - W * .96 + q * 1.4, (yb + yt) / 2)], .04, 2.4 * k ** .5, [([(X(t) + W * u, yt + 6), (X(t) + W * u * 1.06 + q, (yb + yt) / 2), (X(t) + W * u + q, yb - 5)], [.4, 1.2, .4]) for u in (-.5, 0, .5)], .22, 12 * k)
        for z in (-1, 1): p = V3(X(t), base - L * H * .55); [b(s, [p, V3(X(t) + z * L * r, y - h * 1.0)], .9, tone=.7, dry=.2) for r in (.04, .065, .09)]
        stick(s, (X(t), base - L * H * 1.04), (X(t), base + 6), 3.2 * k, .4, 1.7 * k)
        if flag: banner(s, (X(t), base - L * H), (X(t), base - L * H * 1.09), 34 * k, .2, 0., 1., 'long')
    b(s, [(X(.97), y - h * 1.2), (X(1.20), y - h * 1.95)], [4 * k, 3 * k, 1.4], dry=.1); sail(s, ((X(.84), y - h * .9 - L * .44), (X(1.17), y - h * 1.9), (X(.90), y - h * 1.35)), .04, 4, 2.)
    for i in range(guns): px = X(.20 + .62 * i / max(1, guns - 1)); s.part(box(px - 7 * k, y - h * .60, px + 7 * k, y - h * .38), .85, 1.4, (), 0, 0); s.P.f([(px - 9 * k, y - h * .63), (px + 9 * k, y - h * .63)], 1.6)
    lay(s); [s.P.f([(X(-.02), y - h * v), (X(.4), y - h * (v - .22)), (X(.96), y - h * (v - .10))], 1.6 * k, n=50) for v in (.98, .52)]
    for i in range(4): px = X(.02 + .04 * i); s.P.f([(px - 5 * k, y - h * 1.18), (px - 5 * k, y - h * 1.42), (px + 5 * k, y - h * 1.42), (px + 5 * k, y - h * 1.18), (px - 5 * k, y - h * 1.18)], 1.5, raw=True)
    lay(s); s.part([(X(-.04), y - h * 1.75, 1), (X(.20), y - h * 1.52, 1), (X(.21), y - h * 1.12, 1), (X(.45), y - h * .92), (X(.78), y - h * .98, 1), (X(.79), y - h * 1.22, 1), (X(1.0), y - h * 1.38, 1), (X(1.02), y - h * .9), (X(.93), y, 1), (X(.5), y + h * .05), (X(.03), y, 1), (X(-.02), y - h * .8)], tone, 3. * k ** .5, [([(X(.02), y - h * v), (X(.5), y - h * (v - .03)), (X(.95), y - h * v)], [.4, 1.2, .4]) for v in (.15, .28)], .3, h * .3)


# ---------------------------------------------------------------- village and field
def thatch(s, x, y, w, h, over=.16, line=3.2, tone=.12, hip=.42):
    """A roof of straw: y the eaves, h high; its lower edge ragged."""
    g = s.g; n = int(w / 7); lo = [(x + w * (1 + over) * t, y + h * .05 * math.cos(t * 1.5) + g.normal() * h * .018) for t in np.linspace(1, -1, 22)]; T = [(x - w * hip, y - h, 1), (x, y - h * 1.03), (x + w * hip, y - h, 1), (x + w * .78, y - h * .52), (*lo[0], 1), *lo[1:-1], (*lo[-1], 1), (x - w * .78, y - h * .52)]
    for i in range(n):
        t = g.uniform(-1, 1); a = V3(x + w * hip * t, y - h * g.uniform(.9, 1.)); c = V3(x + w * (1 + over) * t, y); u, v = sorted(g.uniform(0, 1.06, 2)); v = min(v, u + .45); m = V3(x + w * (hip * .45 + .78 * .62) * t, y - h * .5); q = sp([a, m, c], 30); s.P.b(q[int(u * 27):int(v * 27) + 3], [.4, g.uniform(.8, 2.4), .3], tone=g.uniform(.4, .9) * s.pale, dry=.85, n=14, dt=.0004)
    for p in lo[::1]: [s.P.b([(p[0] + g.normal() * 9, p[1] - 6), (p[0] + g.normal() * 9, p[1] + g.uniform(4, 13))], [1.3, .3], tone=.8 * s.pale, dry=.4, n=5) for _ in range(3)]
    s.P.b([(x - w * hip * 1.1, y - h * .985), (x, y - h * 1.05), (x + w * hip * 1.1, y - h * .985)], [1.5, h * .035, 1.5], tone=.8 * s.pale, dry=.7); [s.P.b([(x + w * hip * t, y - h * 1.10), (x + w * hip * t + 9, y - h * .93)], [2., 1.], tone=.85 * s.pale, n=6) for t in np.linspace(-.9, .9, 7)]
    return s.part(T, tone, line, (), .24, w * .16)
def tiles(s, x, y, w, h, over=.12, line=3., tone=.16, hip=.80, rows=7):
    """A roof of round tiles, in rows."""
    g = s.g; X = lambda t, v: x + w * (hip + (1 + over - hip) * v) * t
    for i in range(rows):
        v = (i + 1) / rows; n = int(w / 11)
        for j in range(n):
            if g.rand() < .45 + .2 * math.sin(i * 2 + j * .3): t = (j + .5) / n * 2 - 1; c = V3(X(t, v), y - h * (1 - v)); z = w / n * .8; s.P.f([c + (-z, -2), c + (0, 3), c + (z, -2)], [.5, 1.5, .4], n=7, wob=.05)
    for t in np.linspace(-.95, .95, int(w / 12)): g.rand() < .6 and s.P.f([(X(t, .1), y - h * .9), (X(t, .5), y - h * .5), (X(t, .95), y - h * .04)], [.4, 1.2, .4], n=14)
    lay(s); s.P.b([(X(-1, 0) - 6, y - h), (x, y - h * 1.02), (X(1, 0) + 6, y - h)], [2., 5., 2.], tone=.85 * s.pale, dry=.4)
    return s.part(shaky(s, [(X(-1, 0), y - h, 1), (X(1, 0), y - h, 1), (X(1, 1), y, 1), (X(-1, 1), y, 1)]), tone, line, (), .24, w * .12)
def hut(s, x, y, w, h, roof='thatch', tone=.10, line=3., seed=1, things=True):
    """A house of the hills: mud wall, wooden door, porch post, straw or tiles. (x, y): the middle of its foot."""
    e = y - h * .46; g = s.g
    for d in (-1, 1): stick(s, (x + d * w * 1.02, e + 4), (x + d * w * 1.02, y + 6), 5, .35, 2.)
    if roof == 'thatch': thatch(s, x, e, w, h * .56)
    else: tiles(s, x, e, w, h * .40)
    if things: pot(s, x + w * .72, y + 4, w * .13); pot(s, x + w * .50, y + 6, w * .10)
    dw = w * .17; s.part(box(x - w * .22 - dw, y - h * .37, x - w * .22 + dw, y), .78, 2.4, (), .1, 5); [s.P.f([(x + w * .30 + q, y - h * .33), (x + w * .30 + q, y - h * .21)], 1.6) for q in np.linspace(-w * .08, w * .08, 4)]; s.P.f([(x + w * .20, y - h * .34), (x + w * .40, y - h * .34), (x + w * .40, y - h * .20), (x + w * .20, y - h * .20), (x + w * .20, y - h * .34)], 1.7, raw=True); lay(s)
    s.part(shaky(s, [(x - w * .92, e, 1), (x + w * .92, e, 1), (x + w * .94, y, 1), (x - w * .94, y, 1)]), tone, line, [([(x - w * .6, y - h * .12), (x - w * .5, y - h * .20), (x - w * .46, y - h * .16)], [.4, 1.3, .3]), ([(x + w * .1, y - h * .10), (x + w * .2, y - h * .13)], [1.2, .3])], .26, w * .10)
    s.part([(x - w * 1.12, y - 2, 1), (x + w * 1.12, y - 2, 1), (x + w * 1.15, y + h * .05, 1), (x - w * 1.15, y + h * .05, 1)], tone * 1.4, line * .8, (), .2, 6)
def pot(s, x, y, r, tone=.3, line=2.):
    s.part([(x - r * .45, y - r * 1.75, 1), (x + r * .45, y - r * 1.75, 1), (x + r * .34, y - r * 1.5), (x + r * .95, y - r * .85), (x + r * .55, y, 1), (x - r * .55, y, 1), (x - r * .95, y - r * .85), (x - r * .34, y - r * 1.5)], tone, line, [([(x - r * .8, y - r * 1.05), (x, y - r * .96), (x + r * .8, y - r * 1.05)], 1.1)], .34, r * .4)
def wada(s, x, y, w, h, tone=.14, line=3.2, lit=False, bays=5, saffron=0.):
    """A great house of Pune, as the red house was: stone plinth, two floors of brick with wooden pillars, a carved balcony with cusped arches, tiled roof."""
    e = y - h * .80; m = y - h * .40; bw = 2 * w * .92 / bays; tiles(s, x, e, w, h * .20, .10, line, tone * 1.1); C = [x - w * .92 + bw * (i + .5) for i in range(bays)]
    # upper floor: gallery
    for i, c in enumerate(C):
        A = arch(c, m - h * .19, bw * .36, h * .10, 'cusp', 5); q = [(*A[0], 1), *map(tuple, A[2:-1:3]), (*A[-1], 1), (c + bw * .36, m - h * .10, 1), (c - bw * .36, m - h * .10, 1)]; L_ = lit and i == bays - 2
        s.part(q, .10 if L_ else .80, 1.8, (), 0, 0, .5 if L_ else 0)
    for X in [x - w * .92 + bw * i for i in range(bays + 1)]: s.part([(X - w * .026, e + 2, 1), (X + w * .026, e + 2, 1), (X + w * .018, m - h * .22), (X + w * .024, m - h * .10, 1), (X - w * .024, m - h * .10, 1), (X - w * .018, m - h * .22)], .4, 1.8, (), .3, 4)
    for i in range(int(w / 9)): X = x - w * .94 + 1.88 * w * (i + .5) / int(w / 9); s.P.f([(X, m - h * .095), (X + 2.4, m - h * .06), (X - 1, m - h * .025), (X, m - h * .004)], [1., 2.3, 1., 1.6], n=10)
    lay(s); s.part(box(x - w * .97, m - h * .105, x + w * .97, m), tone * .6, line * .8, (), .22, 6); s.part(box(x - w * .92, e, x + w * .92, m - h * .1), tone, line * .8, (), .26, 12)
    for X in np.linspace(x - w * .9, x + w * .9, bays * 2 + 1): s.part([(X - 7, m, 1), (X + 7, m, 1), (X + 5, m + h * .045), (X, m + h * .075, 1), (X - 5, m + h * .045)], .4, 1.7, (), .3, 3)
    # lower floor: door in the middle, plain windows
    door(s, x, y - h * .06, w * .15, h * .27, True, .35, 2.4)
    for z in (-.66, -.40, .40, .66): c = x + w * z; s.part(box(c - w * .065, y - h * .28, c + w * .065, y - h * .13), .6, 2., [([(c + q * w * .065, y - h * .28), (c + q * w * .065, y - h * .13)], 1.6) for q in (-.5, 0, .5)], 0, 0); s.P.f([(c - w * .09, y - h * .29), (c + w * .09, y - h * .29)], 2.4)
    stones(s, Face((x - w * .94, m), (x + w * .94, m), (x + w * .94, y - h * .06), (x - w * .94, y - h * .06)), 12, 2.6, .32, 5, .55, .10); s.part(shaky(s, box(x - w * .94, m, x + w * .94, y - h * .06)), tone * 1.1, line, (), .26, 18)
    stones(s, Face((x - w, y - h * .06), (x + w, y - h * .06), (x + w * 1.01, y), (x - w * 1.01, y)), 2, 3., .7, 6); s.part([(x - w, y - h * .06, 1), (x + w, y - h * .06, 1), (x + w * 1.01, y, 1), (x - w * 1.01, y, 1)], tone * 1.6, line, (), .26, 8)
def well(s, x, y, r, tone=.16, frame=True):
    """A village well: ring of stones, two posts with a roller, rope and bucket."""
    if frame:
        for d in (-1, 1): stick(s, (x + d * r * .92, y - r * 2.1), (x + d * r * .96, y - r * .1), r * .055, .4)
        stick(s, (x - r * 1.05, y - r * 2.0), (x + r * 1.05, y - r * 2.04), r * .06, .4); b(s, [(x + r * .1, y - r * 2.0), (x + r * .12, y - r * 1.25)], 1.6, dry=.1); pot(s, x + r * .12, y - r * .86, r * .22, .4)
    F = Round(x, y - r * .75, y - r * .2, r, r * 1.05, .22, .24); stones(s, F, 4, 1.6, .8, 3); u = np.linspace(0, 1, 20); T, B_ = F.at(u, 0 * u), F.at(u, 0 * u + 1); a = np.linspace(math.pi, 2 * math.pi, 20); back = np.stack([x + r * np.cos(a), y - r * .75 + r * .22 * np.sin(a)], 1)
    s.part([(*back[0], 1), *map(tuple, back[4:-3:4]), (*back[-1], 1), *map(tuple, T[-5:3:-4])], .80, 2.6, (), 0, 0) if False else None
    s.part([(*T[0], 1), *map(tuple, T[4:-3:4]), (*T[-1], 1), (*B_[-1], 1), *map(tuple, B_[-5:3:-4]), (*B_[0], 1)], tone, 3.2, (), .3, r * .3); s.part([(*back[0], 1), *map(tuple, back[4:-3:4]), (*back[-1], 1), *map(tuple, T[-5:3:-4])], .74, 2.6, (), .1, 5)
def field(s, y0, y1, x0=40, x1=1600, vx=820, rows=17, tone=.6, crop=True):
    """A ploughed or planted field: furrows that run together at the horizon."""
    g = s.g
    for i in range(rows):
        t = i / (rows - 1); a, c = V3(vx + (x0 + (x1 - x0) * t - vx) * .34, y0), V3(x0 + (x1 - x0) * t, y1); m = (a + c) / 2 + (g.normal() * 5, 0); q = sp([a, m, c], 40); b(s, q[::5], np.array([.5, 1.3, 2.6, .5]) * g.uniform(.6, 1.3), tone=tone, dry=.94)
        if crop:
            for v in np.sort(g.uniform(.03, 1, 16)): p = q[int(v * 39)]; k = .25 + .95 * v; [s.P.b([p, p + (z * 5 * k, -13 * k), p + (z * 11 * k, -17 * k)], [.5, 1.7 * k, .3], tone=g.uniform(.4, .9) * s.pale, dry=.5, n=8, dt=.0002) for z in g.uniform(-1, 1, 3)]
def path(s, pts, w0=8, w1=60, tone=.34, stonesn=14):
    """A path that winds: two dry edges that part towards us, a few stones."""
    q = sp(pts, 160); g = s.g; t = np.linspace(0, 1, 160); w = (w0 + (w1 - w0) * t ** 1.4)[:, None]; d = np.gradient(q, axis=0); n = np.stack([np.ones(160), .15 * np.sign(d[:, 0])], 1)
    for z in (-1, 1):
        e = q + n * w * z * .5; i = 0
        while i < 150: j = min(i + int(g.uniform(20, 46)), 159); b(s, e[i:j][::4], np.array([.4, 2.6, 1.6, .4]) * (.5 + w[i, 0] / w1), tone=tone * g.uniform(.8, 1.5), dry=.9); i = j + int(g.uniform(0, 8))
    m = s.P.inside(np.concatenate([q - n * w * .5, (q + n * w * .5)[::-1]])); s.wash(m, None, .1, tone * .16 * s.pale, .8, wet=.3)
    for _ in range(stonesn): i = int(g.uniform(30, 159)); p = q[i] + (g.uniform(-.5, .5) * w[i, 0], g.normal() * 3); k = .3 + t[i]; b(s, [p, p + (5 * k, -4 * k), p + (12 * k, -1 * k)], [.6, 1.8 * k, .4], tone=.7, dry=.3, n=8)


# ---------------------------------------------------------------- trees of the land: every kind has its own hand
def clump(s, c, rx, ry, leaf, tone=.8, kind='broad', dark=.5, open_=0.):
    """One clump of leaves, as it stands on its bough: leaf over leaf in rows that hang down like tiles, few and pale in the light, close and wet below. What lies behind is hidden."""
    g = s.g; c = V3(*c); n = 46; a = np.linspace(0, 2 * math.pi, n, endpoint=False); q = 1 + .09 * np.sin(a * 3 + g.uniform(0, 6)) + .06 * np.sin(a * 5 + g.uniform(0, 6)) + .06 * np.where(np.arange(n) % 2, 1, -1) * g.uniform(.3, 1.3, n); O = c + np.stack([np.cos(a) * rx * q, np.sin(a) * ry * q], 1); m = mask(s, [O]); dn = V3(-.30, .95)
    def one(p, d, w, t): s.P.b([p - d * .5, p + V3(-d[1], d[0]) * .12, p + d * .5], [w * .35, w, .4], tone=t * s.pale, dry=g.uniform(.1, .5), n=8, dt=.0002, ends=(.08, .3))
    for i in range(n):          # the edge: leaves that stick out all round
        u = V3(math.cos(a[i]), math.sin(a[i])); low = .5 + .5 * float(u @ dn)
        if g.rand() < .55 + .5 * low: d = unit(u + V3(0, .55) + g.normal(size=2) * .35) * leaf * g.uniform(.7, 1.3); one(O[i], d, leaf * (.12 + .17 * low), tone * (.5 + .5 * low))
    for j, y in enumerate(np.arange(-.9, .98, leaf * .50 / ry)):          # rows, each turned a little to the outside
        h_ = math.sqrt(max(0, 1 - y * y))
        for x in np.arange(-h_, h_, leaf * .46 / rx) + g.uniform(0, leaf * .4 / rx):
            sh = np.clip(.42 + .48 * y - .20 * x + .28 * math.sin(x * 5.1 + y * 3 + c[0]), 0, 1)          # 0 light, 1 shade
            if abs(x) > h_ or g.rand() > .42 + .75 * sh: continue
            z = 1.57 - x * 1.0 + g.normal() * .38; p = c + (x * rx, y * ry) + g.normal(size=2) * leaf * .10; one(p, V3(math.cos(z), math.sin(z)) * leaf * g.uniform(.75, 1.15), leaf * (.09 + .17 * sh) * g.uniform(.8, 1.2), tone * (.38 + .66 * sh))
    T = .5 + .62 * (s.y - c[1]) / ry - .22 * (s.x - c[0]) / rx + .13 * s.N[0]; s.wash(m, None, .1, .15 * s.pale, .6); s.wash(m, T, .42, .24 * dark * 2 * s.pale, .66, soften=3); s.wash(m, T, .78, .28 * dark * 2 * s.pale, .7, soften=3); s.done(m)
def crown(s, c, rx, ry, n, leaf, tone=.8, dark=.5, gaps=.0):
    """A crown out of n clumps: the front ones low, the others behind and above, with gaps through which one sees boughs and sky."""
    g = s.g; c = V3(*c); P = []; r = 1.42 / n ** .5 * (1 - gaps)
    for i in range(n):          # evenly spread over the oval, each a little moved
        a = i * 2.39996 + .7; q = math.sqrt((i + .5) / n) * .78; P.append((c + (math.cos(a) * q * rx + g.normal() * rx * .04, math.sin(a) * q * ry + g.normal() * ry * .04), r * g.uniform(.80, 1.16)))
    for p, k in sorted(P, key=lambda z: -z[0][1]): clump(s, p, rx * k * 1.06, max(leaf * 1.2, ry * k * .92), leaf, tone, dark=dark)
def leafage(s, c, rx, ry, h, kind='broad', n=90, tone=.8, dark=.5):
    """Light leaves without clumps: fine (thorn trees) or hanging (teak)."""
    g = s.g; c = V3(*c)
    for _ in range(n):
        a = g.uniform(0, 6.283); q = math.sqrt(g.rand()) if g.rand() < .55 else g.uniform(.82, 1.04); p = c + (math.cos(a) * q * rx, math.sin(a) * q * ry); lit = (p[0] - c[0]) / rx * .6 - (p[1] - c[1]) / ry * .8
        if g.rand() < .30 + .35 * lit: continue
        t = tone * g.uniform(.45, 1.05) * (1 - .30 * lit)
        if kind == 'fine': z = g.uniform(0, 6.3); d = V3(math.cos(z), math.sin(z)) * h * g.uniform(.3, .6); s.P.b([p, p + d], [h * .14, .3], tone=t * s.pale, dry=.5, n=4, dt=.0001)
        else: z = 1.57 + g.normal() * .45; d = V3(math.cos(z), math.sin(z)) * h * g.uniform(.8, 1.5); s.P.b([p, p + d * .5, p + d], [.6, h * .20, .3], tone=t * s.pale, dry=.45, n=8, dt=.0002)
    d = np.hypot((s.x - c[0]) / rx, (s.y - c[1]) / ry); m = d + .16 * s.N[0] < .98; s.wash(m, None, .1, .07 * s.pale, .6, wet=.4, rim=0.); s.wash(m, .5 - .30 * (s.x - c[0]) / rx + .42 * (s.y - c[1]) / ry + .12 * s.N[0], .55, .17 * dark * 2 * s.pale, .7, rim=.1); np.maximum(s.B.cover, m * .5, out=s.B.cover)
def trunk(s, q, w, tone=.3, line=2.8, bark=8):
    """A trunk or bough along q with half widths w: outline, bark in dry strokes."""
    q = sp(q, 50); a, c = thick(q, w); g = s.g
    for _ in range(bark): i = int(g.uniform(1, 34)); j = i + int(g.uniform(6, 15)); u = g.uniform(.12, .88); p = a[i:j] * (1 - u) + c[i:j] * u; s.P.b(p[::3], [.4, 1.7, .3], tone=.8 * s.pale, dry=.8, n=14)
    return s.part([(*a[0], 1), *map(tuple, a[7:-4:7]), (*a[-1], 1), (*c[-1], 1), *map(tuple, c[-8:4:-7]), (*c[0], 1)], tone, line, (), .3, max(4, np.max(w) * .7), open=(3,))
def mango(s, x, y, h, tone=.85, seed=0):
    """Round, dense, dark: mango, jackfruit. Clumps on short boughs."""
    k = h / 400; w = .4 + .6 * k; crown(s, (x, y - h * .66), h * .37, h * .30, 11 if h > 200 else 7, 15 * k + 4, tone, .62)
    for a, e in (((-.20, -.62), (0, -.36)), ((.22, -.66), (3, -.36)), ((-.04, -.74), (0, -.38)), ((.33, -.52), (6, -.33)), ((-.32, -.52), (-5, -.33))): trunk(s, [(x + a[0] * h, y + a[1] * h), (x + a[0] * h * .5, y + (a[1] + e[1]) / 2 * h + 4), (x + e[0] * k, y + e[1] * h)], [1.5 * w, 4 * w, 7 * w], .42, 2., 3)
    trunk(s, [(x + 2 * k, y - h * .40), (x - 4 * k, y - h * .2), (x + 2, y)], [12 * w, 13 * w, 21 * w], .34, 2.6 * k + .6, 10); roots(s, x, y, 20 * k + 3)
def roots(s, x, y, w):
    for z in (-1.5, -.8, .7, 1.5): b(s, [(x + z * w * .5, y - w * .8), (x + z * w * 1.0, y - w * .1), (x + z * w * 1.8, y + w * .10)], [.6, w * .14, .4], tone=.85, dry=.6, n=14)
def banyan(s, x, y, h, w=None, tone=.85):
    """A wide crown on many legs: roots hang from the boughs, thin ones like hair, some have reached the ground and grown thick."""
    w = w or h * .85; k = h / 460; g = s.g; m = .4 + .6 * k
    for t, u, a, c in ((-.70, .60, .30, .13), (-.36, .66, .30, .15), (.02, .64, .30, .14), (.38, .67, .30, .15), (.72, .60, .28, .12), (-.52, .76, .30, .13), (-.14, .82, .32, .14), (.22, .83, .32, .14), (.56, .77, .28, .12)): crown(s, (x + w * t, y - h * u), w * a * .86, h * c * 1.05, 4, 14 * k + 4, tone, .66)
    for t, reach, th in ((-.78, .5, 1.1), (-.63, 1, 5.), (-.57, .35, .9), (-.42, .72, 1.6), (-.36, 1, 9.), (-.25, .3, .8), (.21, .45, 1.2), (.30, 1, 7.5), (.35, .55, 1.), (.50, .28, .8), (.55, 1, 3.4), (.69, .62, 1.6), (.80, .4, .9)):
        X = x + w * t; top = y - h * .52; e = y + g.uniform(-6, 8) if reach == 1 else top + h * .5 * reach; bend = g.normal() * 9 * k
        if th > 4: trunk(s, [(X + bend, top), (X - bend * .5, (top + e) / 2), (X, e)], [th * .55 * m, th * .7 * m, th * 1.25 * m], .32, 2., 5); roots(s, X, e, th * 1.2 * m)
        else: [b(s, [(X + z, top), (X + z * 1.4 + bend, (top + e) / 2), (X + z * .5 + bend * .4, e - abs(z) * 4)], np.array([1., 1.2, .5]) * th * (k + .3), tone=.85, dry=.5) for z in ((0,) if th > 1.5 else (-3, 0, 4))]
    for d in (-1, 1): trunk(s, [(x + d * w * .82, y - h * .58), (x + d * w * .42, y - h * .53), (x + d * 12 * k, y - h * .36)], [3 * m, 8 * m, 15 * m], .36, 2.2, 6); trunk(s, [(x + d * w * .34, y - h * .74), (x + d * w * .16, y - h * .60), (x + d * 4 * k, y - h * .42)], [3 * m, 7 * m, 11 * m], .42, 2., 4)
    trunk(s, [(x, y - h * .48), (x - 4, y - h * .22), (x, y)], [25 * k, 23 * k, 42 * k], .34, 3.2, 18); roots(s, x, y, 38 * k)
def coconut(s, x, y, h, lean=.12, tone=.85, n=13):
    """The palm of the coast: a thin bent trunk with rings, long combed leaves."""
    k = h / 460; g = s.g; T = V3(x + lean * h, y - h)
    for i in range(n):
        a = -1.57 + (i - (n - 1) / 2) * .47 + g.normal() * .07; l = h * g.uniform(.27, .36); d = V3(math.cos(a), math.sin(a)); q = sp([T, T + d * l * .55 + (0, -l * .10), T + d * l + (0, l * (.24 + .30 * abs(math.cos(a))))], 40); b(s, q[::5], [2.2 * k + .4, 1.6 * k + .3, .4], tone=tone, dry=.2); u = np.gradient(q, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True)
        for j in range(5, 39, 1 if k > .6 else 2):
            for z in (-1, 1): e = l * .19 * math.sin(3.14 * (.12 + .84 * j / 39)); p = q[j]; v = u[j] * .75 + V3(-u[j][1], u[j][0]) * z * .55 + V3(0, .55); s.P.b([p, p + v * e * .55, p + v * e + (0, e * .1)], [.5, 1.5 * k + .4, .2], tone=tone * g.uniform(.55, 1.) * s.pale, dry=.45, n=7, dt=.0001)
    for z in (-1, 0, 1): p = T + (z * 9 * k, 13 * k); a = np.linspace(0, 6.3, 12); s.part([tuple(p + V3(math.cos(t), math.sin(t) * 1.15) * 8 * k) for t in a[:-1:2]], .5, 1.6, (), .3, 4 * k)
    q = sp([T, V3(x + lean * h * .72, y - h * .55), V3(x + lean * h * .22, y - h * .22), V3(x, y)], 60); A, C = thick(q, [5 * k + 1, 6 * k + 1, 7 * k + 1, 12 * k + 1]); [s.P.f([A[j], (A[j] + C[j]) / 2 + (0, 3 * k), C[j]], [.5, 1.3, .5], n=6) for j in range(3, 58, 3)]; lay(s); s.part([(*A[0], 1), *map(tuple, A[8:-4:8]), (*A[-1], 1), (*C[-1], 1), *map(tuple, C[-8:4:-8]), (*C[0], 1)], .24, 2.2 * k + .5, (), .3, 6 * k); roots(s, x, y, 11 * k)
def teak(s, x, y, h, tone=.75, bare=False):
    """Straight and tall, big leaves in loose storeys: teak and its kin of the hill forest."""
    k = h / 460; g = s.g
    for i in range(6):
        v = .98 - .105 * i; r = h * (.09 + .030 * i) * (1 if i < 5 else .8)
        for d in (-1, 1): c = (x + d * r * .82, y - h * v + g.normal() * 7); bare or leafage(s, c, r * .72, h * .058, 17 * k + 3, 'hang', int(24 * k + 12), tone, .5); b(s, [(x, y - h * (v - .09)), (x + d * r * .5, y - h * (v - .03)), c], [2.6 * k, 1.8 * k, .5], tone=.85, dry=.4)
    trunk(s, [(x + 3, y - h * .97), (x - 2, y - h * .5), (x, y)], [2 * k, 7 * k + 1, 13 * k + 1], .26, 2.2 * k + .6, 8); roots(s, x, y, 13 * k)
def bamboo(s, x, y, h, n=9, tone=.8, spread=.5):
    """A clump of bamboo: jointed canes that bow outwards, narrow leaves."""
    k = h / 460; g = s.g
    for i in g.permutation(n):
        t = (i + .5) / n * 2 - 1; l = h * g.uniform(.72, 1.05); q = sp([(x + t * 26 * k, y), (x + t * 60 * k * (1 + spread), y - l * .55), (x + t * h * spread * .85 + g.normal() * 10, y - l * (1 - .13 * abs(t)))], 60)
        for j in range(26, 59, 4):
            for z in (-1, 1): p = q[j]; a = z * g.uniform(.2, 1.1); [s.P.b([p, p + V3(math.sin(a + e), .35 + math.cos(a + e) * .5) * 24 * k, p + V3(math.sin(a + e) * 1.1, .55 + math.cos(a + e) * .5) * 44 * k], [.4, 2.6 * k + .3, .2], tone=tone * g.uniform(.45, 1.) * s.pale, dry=.4, n=8, dt=.0002) for e in g.normal(size=2) * .5]
        s.P.b(q[::6], [3.6 * k + .4, 2.8 * k + .3, .7], tone=.34 * s.pale, dry=.1); A, C = thick(q, [4 * k + .5, 3 * k + .4, .8]); s.P.b(C[::6] if t > 0 else A[::6], [1.6 * k + .3, 1.1, .4], tone=.9 * s.pale, dry=.4); s.P.f(A[::4] if t > 0 else C[::4], [.9, .7, .4]); [s.P.f([A[j] + (-1, 0), C[j] + (1, 0)], 1.8 * k + .3, n=4) for j in range(4, 50, 7)]; lay(s)
def babul(s, x, y, h, lean=.2, tone=.75):
    """The thorn tree of the dry plain: crooked, a flat thin crown like smoke."""
    k = h / 360; g = s.g
    for dx, dy, q in ((-.42, .0, .26), (.02, -.10, .32), (.44, -.02, .28), (.20, .09, .22)): leafage(s, (x + lean * h * .6 + h * dx, y - h * .80 + h * dy), h * q, h * .085, 9 * k + 4, 'fine', int(120 * k + 60), tone, .35)
    j = V3(x + lean * h * .32, y - h * .40)
    for dx, dy in ((-.44, -.36), (-.12, -.44), (.26, -.42), (.56, -.32)): trunk(s, [tuple(V3(x + lean * h * .6 + h * dx, y - h * .42 + h * dy)), tuple(j + (h * dx * .45, h * dy * .45)), tuple(j + (0, 6))], [1.2, 3 * k, 6 * k], .4, 1.8, 2)
    trunk(s, [tuple(j), (x + lean * h * .06, y - h * .2), (x, y)], [8 * k, 9 * k, 14 * k], .4, 2.4, 7); roots(s, x, y, 13 * k)
def fern(s, x, y, h, n=7, tone=.85):
    """Fern and undergrowth of the wet hills: bent fronds, combed on both sides."""
    g = s.g
    for a in np.linspace(-1.15, 1.15, n) + g.normal(size=n) * .1:
        l = h * g.uniform(.75, 1.1); q = sp([(x, y), (x + math.sin(a) * l * .55, y - math.cos(a) * l * .72), (x + math.sin(a) * l * 1.05, y - math.cos(a) * l * .74 + l * .10 * abs(a))], 30); b(s, q[::4], [1.6, 1.3, .4], tone=tone, dry=.2); u = np.gradient(q, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True)
        for j in range(5, 30, 2):
            for z in (-1, 1): e = l * .17 * (1 - j / 34) ** .7; v = u[j] * .6 + V3(-u[j][1], u[j][0]) * z; s.P.b([q[j], q[j] + v * e * .5, q[j] + v * e], [.4, max(1., h * .012), .2], tone=tone * g.uniform(.6, 1.) * s.pale, dry=.3, n=6, dt=.0001)
def bush(s, x, y, w, h, tone=.8): crown(s, (x, y - h * .5), w, h * .55, max(3, int(w / h * 2.4)), max(8, h * .16), tone, .6)
def forest(s, y, x0, x1, h, n=0, tone=.5, seed=0):
    """A far wood: one soft wash whose upper edge breaks into leaves and gaps, darker hollows below, here and there a trunk."""
    g = np.random.RandomState(seed + 31); X = np.arange(s.B.W) / s.u; K = lambda q: (lambda a: a / a.std())(nd.gaussian_filter1d(g.normal(size=s.B.W), q * s.u)); top = y - h * np.clip(.62 + .17 * K(h * .55) + .10 * K(h * .17) + .05 * K(h * .05), .22, 1.25); e = soft(np.clip(np.minimum(X - x0, x1 - X) / (h * 1.6) + .25 * K(h), 0, 1)); top = y - (y - top) * e
    d = s.y - top[None] + 5 * s.N[0]; v = np.clip((s.y - y) / (h * .5) + 1, 0, 1); a = np.clip(d / 3 + .5, 0, 1) * (1 - soft(v)) * e[None] * tone * .42 * (1 + .30 * s.N[0] + .22 * s.N[2]); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a * s.pale, 0, 1).astype(f4), .94)
    a = np.clip((d - h * .16) / (h * .3), 0, 1) * (1 - soft(v)) * e[None] * tone * .5 * np.clip(.25 + .8 * s.N[0], 0, 1); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a * s.pale, 0, 1).astype(f4), .95)
    for _ in range(int((x1 - x0) / h * 7)):
        x = g.uniform(x0, x1); i = int(np.clip(x * s.u, 0, s.B.W - 1))
        if e[i] < .3: continue
        p = V3(x, top[i] + g.exponential(h * .10) - h * .02); z = g.uniform(-.9, .9) + (3.14 if g.rand() < .5 else 0); l = h * g.uniform(.04, .11); s.P.b([p, p + V3(math.cos(z), math.sin(z) * .6 - .1) * l], [l * .18, l * .32, .4], tone=tone * g.uniform(.5, 1.5) * e[i] * s.pale, dry=.8, n=6, dt=.0001)
    for _ in range(int((x1 - x0) / h * .8)): x = g.uniform(x0, x1); i = int(np.clip(x * s.u, 0, s.B.W - 1)); e[i] > .5 and s.P.b([(x, y - h * .30), (x + g.normal() * 3, y - h * .02)], [1.2, 2.2, .8], tone=tone * s.pale, dry=.7, n=8)


def stone(s, foot, top, y1, tone, line, w, seed=1, dark=1.):
    """One block of black rock with three faces: the top in the light, the front, and the side away from the light, which the dry brush crosses in a few long strokes, all the same way. foot (x0, x1) at y1, top: its upper corners from left to right."""
    g = np.random.RandomState(seed); top = [V3(*p[:2]) for p in top]; H, Wd = y1 - min(p[1] for p in top), foot[1] - foot[0]; k = np.clip(H / 220, .5, 1.5); mix = lambda a, c, f, n=0.: a + (c - a) * f + V3(-(c - a)[1], (c - a)[0]) * n
    fl, fr = V3(foot[0], y1), V3(foot[1], y1); ml, mr = mix(top[0], fl, g.uniform(.45, .7), g.uniform(-.07, .03)), mix(top[-1], fr, g.uniform(.35, .6), g.uniform(-.03, .07)); T_ = []
    for p, q in zip(top, top[1:]): T_ += [(*p, 1), tuple(mix(p, q, g.uniform(.3, .7), g.uniform(-.05, .05)))]
    o = [(*fl, 1), (*ml, 1), *T_, (*top[-1], 1), (*mr, 1), (*fr, 1)]; f = g.uniform(.55, .72); L_, R_ = mix(top[0], fl, g.uniform(.04, .10)), mix(top[-1], fr, g.uniform(.05, .14)); depth = H * g.uniform(.10, .20)
    e = V3(L_[0] + (R_[0] - L_[0]) * f, max(np.interp(L_[0] + (R_[0] - L_[0]) * f, [p[0] for p in top], [p[1] for p in top]), min(L_[1], R_[1])) + depth); d = V3(Wd * g.uniform(-.06, .10), y1 - e[1]); E = [e, mix(e, e + d, .3, g.uniform(-.05, .05)), mix(e, e + d, .62, g.uniform(-.06, .06)), e + d]
    F = [([L_, mix(L_, e, .5, g.uniform(-.01, .05)), e], np.array([.5, 2.2, 2.6]) * k), ([mix(e, R_, .10), mix(e, R_, .55, g.uniform(-.05, .03)), mix(e, R_, .9)], np.array([1.6, 1.5, .3]) * k), (E[:3], np.array([2.8, 2.6, 1.3]) * k), ([mix(E[2], E[3], .12), mix(E[2], E[3], .75)], np.array([1.4, .3]) * k)]
    u = unit(V3(-.45, 1.)); n_ = 3 + int(Wd > 200) + int(H > 200)          # the axe strokes on the dark side
    for i in range(n_): c = mix(e, R_, (i + .6) / n_) + (0, H * g.uniform(.05, .20)); l = (y1 - c[1]) * g.uniform(.35, .75); F.append(([c, c + u * l * .5 + (g.normal() * 3, 0), c + u * l], np.array([.8, 2.4, .3]) * k * g.uniform(.6, 1.2)))
    for i in range(1 + (Wd > 180)): c = mix(L_, e, g.uniform(.15, .75)) + (0, H * g.uniform(.04, .3)); l = (y1 - c[1]) * g.uniform(.3, .6); F.append(([c, c + (g.normal() * 5 - l * .06, l * .5), c + (-l * .14, l)], np.array([.6, 1.6, .3]) * k))
    lay(s); A0 = s.B.A.copy(); m = s.part(o, tone, line, F, .12, w, keep=False, open=(len([p for p in o if len(p) > 2]) - 1,)); D = g1(s.P.inside(np.array([*E, (foot[1] + 60, y1), (foot[1] + 60, R_[1]), R_, mix(e, R_, .5)])).astype(f4), 2. * s.u); s.wash(m, D, .3, .22 * s.pale * dark, .7, soften=3); s.wash(m, D * (.55 + .5 * s.N[0]) + .3 * (s.y - e[1]) / H, .62, .16 * s.pale * dark, .75, soften=6); up_ = g1(s.P.inside(np.array([fl, L_, mix(L_, e, .5), e, E[1], E[2], E[3]])).astype(f4), 2. * s.u); s.wash(m, up_, .4, .07 * s.pale, .7, soften=3)
    a_ = soft(np.clip((y1 - s.y) / (H * .14) + .28 * s.N[0], 0, 1)); s.B.A[:] = np.where(m, A0 + (s.B.A - A0) * a_, s.B.A); s.done(m); s.B.cover[(s.y > y1 - H * .05) & m] = .3; return m
def boulder(s, o, tone=.2, line=3.6, n=5, w=40):
    """A pile of rock that fills the shape o: blocks of different width, one before the other, their tops in steps; a low one lies in front."""
    q = np.array([p[:2] for p in o], float); y0, y1, x0, x1 = q[:, 1].min(), q[:, 1].max(), q[:, 0].min(), q[:, 0].max(); H, Wd = y1 - y0, x1 - x0; up = q[np.argsort(q[:, 0], kind='stable')]; up = up[up[:, 1] < y1 - H * .12]; M = np.zeros(s.B.A.shape, bool); sd = int(abs(x0 * 7 + y0 * 3)) % 9973; g = np.random.RandomState(sd)
    if len(up) < 2: up = np.array([(x0 + Wd * .3, y0), (x0 + Wd * .7, y0 + H * .1)])
    at = lambda x: float(np.interp(x, up[:, 0], up[:, 1])); m_ = int(np.clip(round(Wd / max(H * 1.15, 90)), 1, 4)); c = np.cumsum(g.permutation([1., .55, 1.5, .8][:m_])); c = np.r_[0, c / c[-1]]; low = y1 - H * g.uniform(.26, .40); a = x0 + Wd * (g.uniform(-.04, .10) if g.rand() < .5 else g.uniform(.62, .76)); l = min(Wd * .34, H * 1.1)
    if m_ > 1 or Wd > 160: M |= stone(s, (a, a + l), [(a + l * .10, low + H * .07), (a + l * .46, low), (a + l * .86, low + H * .10)], y1 + 7, tone * .9, line * .85, w * .6, sd + 9)
    for i in g.permutation(m_):
        a, e = x0 + Wd * c[i] - (Wd * .05 if i else 0), x0 + Wd * c[i + 1] + (Wd * .05 if i < m_ - 1 else 0); l = e - a; X_ = np.linspace(a + l * .1, e - l * .1, 9); busy = any(s.B.cover[int(np.clip((at(x) - 8) * s.u, 0, s.B.H - 1)), int(np.clip(x * s.u, 0, s.B.W - 1))] > .5 for x in X_); j = 0 if busy else H * g.uniform(-.06, .20) if m_ > 1 else 0; tl = 0 if busy else H * g.uniform(-.10, .16); xs = [a + l * g.uniform(.05, .14), a + l * g.uniform(.38, .62), a + l * g.uniform(.86, .95)]; M |= stone(s, (a, e), [(x, min(at(x) + j + d, y1 - H * .15)) for x, d in zip(xs, (H * g.uniform(.0, .05) + max(tl, 0), 0, H * g.uniform(0, .06) + max(-tl, 0)))], y1, tone, line, w, sd + i + 20)
    tufts(s, [(x0 + Wd * v, y1 + 2 + g.normal() * 4) for v in g.uniform(-.02, 1.02, max(3, int(Wd / 70)))], min(26, 8 + H * .09), .85); return M


# ---------------------------------------------------------------- guns and gear
def wheel(s, c, r, tone=.36, spokes=10, squash=1.):
    c = V3(*c); a = np.linspace(0, 6.283, 40); R = lambda q: c + np.stack([np.cos(a) * squash, np.sin(a)], 1) * r * q
    s.part([tuple(p) for p in R(.17)[:-1:5]], .5, 2.2, (), .3, 4)
    for i in range(spokes): t = i * 6.283 / spokes + .15; d = V3(math.cos(t) * squash, math.sin(t)); stick(s, c + d * r * .17, c + d * r * .80, r * .035, .4, 1.7)
    m = s.P.inside(R(1.)) & ~s.P.inside(R(.80)); s.P.b(R(1.)[::3], [r * .035, r * .05, r * .02, r * .035], tone=.93 * s.pale, dry=.2, n=120, ends=(.02, .02)); s.P.b(R(.80)[::3], [1.3, 1.9, 1.3], tone=.93 * s.pale, dry=.2, n=100, ends=(.02, .02)); s.wash(m, None, .1, tone * s.pale); s.done(m)
def cannon(s, x, y, k=1., flip=False, up=.10, tone=.5, wheels=True, block=False):
    """A bronze gun of the time on its cart, the mouth to the right. (x, y): the ground under the wheel. block: without wheels, on a wooden bed, for forts."""
    H = s.at(x, y, k, 0, flip); Q = lambda p: tuple(H.to(p[:2]) / s.u) + tuple(p[2:]); R = 92; c, z = math.cos(up), math.sin(up); G = lambda a, v: Q((a * c + v * z, -R * 1.38 - a * z + v * c)); P = lambda o, *a, **w: s.part([Q(p) for p in o], *a, **w)
    if wheels: wheel(s, Q((0, -R)), R * k)
    # barrel: swelling rings, a leaf pattern at the breech
    for a, h_ in ((-128, 37), (-60, 35), (30, 32), (120, 28), (206, 30)): s.part([(*G(a - 7, -h_), 1), (*G(a + 7, -h_), 1), G(a + 9, 0), (*G(a + 7, h_), 1), (*G(a - 7, h_), 1), G(a - 5, 0)], tone * .8, 2. * k ** .5, (), .3, 5 * k)
    s.part([(*G(228, -16), 1), G(233, 0), (*G(228, 16), 1), G(222, 0)], .95, 1.6, (), 0, 0); [s.P.f([G(-104 + 18 * i, -4), G(-96 + 18 * i, -18), G(-88 + 18 * i, -4), G(-96 + 18 * i, 12), G(-104 + 18 * i, -4)], 1.2, raw=True) for i in range(2)]; lay(s)
    s.part([(*G(-140, -33), 1), G(0, -29), (*G(214, -23), 1), G(222, -30), (*G(232, -27), 1), G(236, 0), (*G(232, 27), 1), G(222, 30), (*G(214, 23), 1), G(0, 29), (*G(-140, 33), 1), G(-154, 12), G(-172, 9), G(-178, 0), G(-172, -9), G(-154, -12)], tone, 3.2 * k ** .5, [([G(-120, -14), G(20, -13), G(200, -9)], [.4, 1.5, .4])], .34, 14 * k)
    if block:
        for d in (-60, 90): P([(d - 26, -96, 1), (d + 26, -96, 1), (d + 34, 0, 1), (d - 34, 0, 1)], .3, 2.6 * k ** .5, [([Q((d - 10, -90)), Q((d - 14, -6))], 1.4)], .3, 9 * k)
        P([(-150, -30, 1), (170, -30, 1), (176, 2, 1), (-156, 2, 1)], .34, 2.8 * k ** .5, [([Q((-140, -14)), Q((160, -12))], 1.4)], .3, 7 * k)
    else: P([(-30, -R - 22, 1), (56, -R - 30, 1), (60, -R + 4, 1), (-60, -R + 22), (-300, -8, 1), (-318, 2, 1), (-316, -22, 1), (-150, -R + 10)], .34, 2.8 * k ** .5, [([Q((-290, -14)), Q((-120, -R + 22)), Q((30, -R - 8))], [.5, 1.6, .5])], .3, 10 * k)
    if wheels: s.pale *= .8; wheel(s, Q((26, -R - 4)), R * k * .96, .5); s.pale /= .8
def balls(s, x, y, r=16):
    for dx, dy in ((0, -1.72), (-1, 0), (1, 0), (-2, 0) if False else (0, .0)): c = V3(x + dx * r, y - r + dy * r); s.part([tuple(c + V3(math.cos(a), math.sin(a)) * r) for a in np.linspace(0, 5.6, 9)], .62, 2., (), .3, r * .5)
def gabion(s, x, y, w, h, tone=.14):
    """A great basket filled with earth, cover for gunners."""
    g = s.g; F = Round(x, y - h, y - w * .16, w, w * .96, .16, .18)
    for i in range(9): v = (i + .5) / 9; q = F.at(np.linspace(0, 1, 14), np.full(14, v)); s.P.f(q + np.stack([np.zeros(14), 3.4 * np.sin(np.arange(14) * 3.14 + i * 3.14)], 1), [1., 1.9, 1.], n=60)
    for u in np.linspace(.08, .92, 7): s.P.f(F.at(np.full(4, u), np.linspace(-.05, 1, 4)), 2.2)
    lay(s); u = np.linspace(0, 1, 16); T, B_ = F.at(u, 0 * u), F.at(u, 0 * u + 1); s.part([(*T[0], 1), *map(tuple, T[3:-2:3]), (*T[-1], 1), (*B_[-1], 1), *map(tuple, B_[-4:2:-3]), (*B_[0], 1)], tone, 2.8, (), .3, w * .4); s.part([(x - w, y - h, 1), (x - w * .5, y - h - w * .32), (x, y - h - w * .42), (x + w * .5, y - h - w * .30), (x + w, y - h, 1), *map(tuple, T[-4:2:-3])], .4, 2.6, [([(x - w * .3, y - h - w * .1), (x, y - h - w * .2)], 1.4)], .2, 6)
def sack(s, x, y, w, h, tone=.10, lean=0.):
    s.part([(x - w * .30 + lean, y - h, 1), (x - w * .14 + lean, y - h * .86), (x - w * .50, y - h * .50), (x - w * .46, y, 1), (x, y + 3), (x + w * .46, y, 1), (x + w * .52, y - h * .48), (x + w * .16 + lean, y - h * .86), (x + w * .32 + lean, y - h * 1.02, 1), (x + lean, y - h * .95)], tone, 2.6, [([(x - w * .1 + lean, y - h * .84), (x - w * .24, y - h * .5), (x - w * .2, y - h * .2)], [1.4, 1.8, .3]), ([(x + w * .1 + lean, y - h * .84), (x + w * .28, y - h * .55)], [1.4, .3]), ([(x - w * .16 + lean, y - h * .86), (x + w * .16 + lean, y - h * .85)], 2.4)], .26, w * .2)
def basket(s, x, y, w, h, tone=.14):
    for i in range(5): v = (i + .5) / 5; s.P.f([(x - w * (.8 + .2 * (1 - v)), y - h * (1 - v)), (x, y - h * (1 - v) + h * .1), (x + w * (.8 + .2 * (1 - v)), y - h * (1 - v))], [1., 1.7, 1.], n=20)
    [s.P.f([(x + w * t, y - h), (x + w * t * .8, y)], 1.4) for t in np.linspace(-.8, .8, 9)]; lay(s); s.part([(x - w, y - h, 1), (x, y - h * .90), (x + w, y - h, 1), (x + w * .8, y, 1), (x - w * .8, y, 1)], tone, 2.6, (), .28, w * .3)
def chest(s, x, y, w, h, open=False, tone=.34):
    if open: s.part([(x - w, y - h, 1), (x - w * .96, y - h * 1.62, 1), (x, y - h * 1.78), (x + w * .96, y - h * 1.62, 1), (x + w, y - h, 1)], tone, 2.8, [([(x - w * .8, y - h * 1.35), (x + w * .8, y - h * 1.35)], 1.5)], .3, 10)
    for t in (-.72, 0, .72): X = x + w * t; [s.P.f([(X + d * w * .06, y - h), (X + d * w * .06, y)], 1.6) for d in (-1, 1)]; [s.P.f([(X - 1, y - h * v), (X + 1, y - h * v)], 2.6, n=4) for v in (.2, .5, .8)]
    lay(s); open or s.part([(x - w * .08, y - h * .78, 1), (x + w * .08, y - h * .78, 1), (x + w * .06, y - h * .48, 1), (x - w * .06, y - h * .48, 1)], .7, 1.8, (), 0, 0); s.part(shaky(s, box(x - w, y - h, x + w, y)), tone, 3., (), .3, 12)
def heap(s, x, y, w, h, n=14, tone=.22):
    """Stones piled by hand, big ones below."""
    g = s.g; L_ = []
    rows = 4
    for r_ in range(rows)[::-1]:
        m = max(1, int(round(n / 10 * (rows - r_)))); W = w * (1 - r_ / rows * .92)
        for i in range(m): L_.append((x + W * ((i + .5) / m * 2 - 1) * .86 + g.normal() * 3, y - h * (r_ + .42) / rows + g.normal() * 3, w / 3.1 * g.uniform(.72, 1.05) * (1 - .12 * r_)))
    for X, Y, r in L_[::1]:
        a = np.sort(g.uniform(0, 6.283, 7)); a = np.linspace(0, 5.5, 7) + g.normal(size=7) * .18; q = [(X + r * math.cos(t) * g.uniform(.82, 1.08), Y + r * .66 * math.sin(t) * g.uniform(.82, 1.08)) + ((1,) if i % 2 else ()) for i, t in enumerate(a)]; s.part(q, tone * g.uniform(.5, 1.3), 2.8, [([(X - r * .3, Y - r * .1), (X + r * .1, Y + r * .1), (X + r * .2, Y + r * .4)], [1.4, 1.6, .3])] if g.rand() < .6 else (), .3, r * .5)
def ladder(s, a, c, w=26, n=12, bamboo_=True):
    """From the foot a to the top c."""
    a, c = V3(*a), V3(*c); d = c - a; p = unit(V3(-d[1], d[0])); 
    for z in (-1, 1): stick(s, c + p * w * .8 * z, a + p * w * z, 4.6, .24, 2.2)
    for i in range(n): t = (i + .6) / n; q = a + d * t; e = w * (1 - .2 * t); stick(s, q - p * e * 1.12, q + p * e * 1.12, 3.2, .2, 1.7)
def rope(s, pts, w=3.4, tone=.12):
    """A twisted rope."""
    q = sp(pts, 200); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); A, C = thick(q, [w]); m = int(L_ / (w * 2.6))
    for i in range(m): j = int(i / m * 192); k = min(j + max(2, int(200 / m * 1.4)), 199); s.P.f([A[j], (A[j] + C[k]) / 2, C[k]], [.5, 1.4, .5], n=5)
    lay(s); s.part([(*A[0], 1), *map(tuple, A[12:-8:12]), (*A[-1], 1), (*C[-1], 1), *map(tuple, C[-12:8:-12]), (*C[0], 1)], tone, 1.7, (), .24, w * .8)
def torch(s, x, y, h=90, k=1., lean=0.):
    """A stick with burning cloth; (x, y): the hand."""
    T = V3(x + lean * h, y - h); fl = V3(T[0] + 1, T[1] - 4); q = [fl + V3(*p) * k for p in ((-15, 4), (-17, -20), (-8, -42), (2, -74), (9, -40), (19, -26), (14, 4))]; b(s, sp(q[:4], 20), [.5, 1.6 * k, .3], tone=.6, dry=.5); b(s, sp(q[3:], 20), [.3, 1.6 * k, .5], tone=.6, dry=.5); s.part([(*q[0], 1), *q[1:3], (*q[3], 1), *q[4:6], (*q[6], 1)], 0, 1, (), 0, 0, .8, lines=False)
    s.part([(*(T + V3(-12, 14) * k), 1), tuple(T + V3(-13, -2) * k), (*(T + V3(12, -2) * k), 1), tuple(T + V3(12, 14) * k)], .7, 2., [([T + V3(-11, 5) * k, T + V3(11, 8) * k], 1.5)], .2, 4); stick(s, T + (0, 10 * k), (x, y + 26 * k), 4.6 * k, .4, 2.)
def litter(s, x, y, k=1., tone=.10, saffron=0., inside=None, curtains=True):
    """A palanquin: bent pole, roof with a border, open side with curtains, low box. (x, y): the ground under its middle when carried; the pole lies on the shoulders at y - 560 k. inside(s): draws the one who sits in it, seat at y - 250 k."""
    X = lambda p: (x + p[0] * k, y + p[1] * k) + tuple(p[2:]); g = s.g
    pole = [X(p) for p in ((-640, -545), (-330, -555), (-180, -640), (0, -690), (180, -640), (330, -555), (640, -545))]
    for d in (-1, 1): [stick(s, X((d * 205, -590 if False else -625)), X((d * 215, -222)), 5 * k, .4, 2.2 * k ** .5)]
    if inside: inside(s)
    if curtains:
        for d in (-1, 1): s.part([X(p) for p in ((d * 208, -560, 1), (d * 112, -560, 1), (d * 128, -470), (d * 176, -410, 1), (d * 166, -330), (d * 160, -262, 1), (d * 210, -262, 1))], tone, 2.4 * k ** .5, [([X((d * (112 + 24 * i), -556)), X((d * (134 + 18 * i), -470)), X((d * (178 + 7 * i), -412))], [.5, 1.6, .4]) for i in range(4)] + [([X((d * (178 + 7 * i), -400)), X((d * (166 + 13 * i), -268))], [.5, 1.4, .4]) for i in range(4)], .24, 9 * k, saffron)
    valance(s, x - 232 * k, x + 232 * k, y - 588 * k, 42 * k, tone=tone, bow=-8 * k, line=2.2 * k ** .5, saffron=saffron)
    s.part([X(p) for p in ((-236, -586, 1), (-190, -640), (-90, -676), (0, -686), (90, -676), (190, -640), (236, -586, 1), (0, -600))], tone, 3. * k ** .5, [([X((190 * t, -644 - 30 * (1 - abs(t)))), X((226 * t, -592))], [.5, 1.5, .5]) for t in np.linspace(-.8, .8, 7)], .24, 12 * k, saffron)
    band(s.P, [X((-216, -236)), X((0, -230)), X((216, -236))], 9 * k, 19 * k, m='flower', lw=1.2); lay(s); s.part([X(p) for p in ((-226, -262, 1), (226, -262, 1), (218, -196, 1), (0, -188), (-218, -196, 1))], .3, 3. * k ** .5, (), .3, 11 * k)
    for d in (-1, 1): s.part([X(p) for p in ((d * 196, -196, 1), (d * 214, -196, 1), (d * 212, -150), (d * 222, -136, 1), (d * 192, -136, 1), (d * 200, -152))], .5, 2. * k ** .5, (), .3, 4)
    q = sp(pole, 120); A, C = thick(q, [8 * k, 10 * k, 8 * k]); [s.P.f([A[j], C[j]], 1.6) for j in (6, 9, 26, 29, 91, 94, 111, 114)]; lay(s); s.part([(*A[0], 1), *map(tuple, A[8:-6:8]), (*A[-1], 1), (*C[-1], 1), *map(tuple, C[-8:6:-8]), (*C[0], 1)], .36, 2.6 * k ** .5, (), .3, 7 * k); return A, C
def drum(s, x, y, r, tone=.2, kind='nagara'):
    """nagara: a kettle drum on the ground; dhol: a barrel drum with cords."""
    if kind == 'nagara':
        s.part([(x - r, y - r * 1.3, 1), (x, y - r * 1.52), (x + r, y - r * 1.3, 1), (x, y - r * 1.08)], .03, 2.6, (), .1, 5)
        F = [([(x + r * t, y - r * 1.2), (x + r * (t + .16), y - r * .7), (x + r * t * .5, y - r * .15)], [.8, 1.6, .5]) for t in np.linspace(-.8, .7, 7)] + [([(x + r * (t + .2), y - r * 1.2), (x + r * t * .9, y - r * .7), (x + r * t * .6, y - r * .15)], [.8, 1.6, .5]) for t in np.linspace(-.8, .7, 7)]
        s.part([(x - r, y - r * 1.3, 1), (x, y - r * 1.08), (x + r, y - r * 1.3, 1), (x + r * .88, y - r * .6), (x + r * .40, y, 1), (x - r * .40, y, 1), (x - r * .88, y - r * .6)], tone, 3., F, .3, r * .3)
    else:
        l = r * 1.6; s.part([(x + l, y - r, 1), (x + l + r * .30, y), (x + l, y + r, 1), (x + l - r * .30, y)], .03, 2.4, (), .1, 5); n = 6; F = [([(x - l * .95, y + r * t), (x, y + r * (t + .13) * 1.1), (x + l * .9, y + r * (t + .0))], [.6, 1.5, .6]) for t in np.linspace(-.8, .7, n)] + [([(x - l * .95, y + r * (t + .2)), (x + l * .9, y + r * (t - .05))], 1.2) for t in np.linspace(-.8, .7, n)]
        s.part([(x - l, y - r * .86, 1), (x, y - r * 1.14), (x + l, y - r, 1), (x + l - r * .30, y), (x + l, y + r, 1), (x, y + r * 1.14), (x - l, y + r * .86, 1), (x - l - r * .2, y)], tone, 2.8, F, .3, r * .4)
def horn(s, a, c, w=16, tone=.3):
    """A long straight war trumpet from the mouth a to its bell c; or bent, when c has a middle point."""
    a, c = V3(*a), V3(*c); q = sp([a, (a + c) / 2 + (0, 4), c], 50); A, C = thick(q, [3, 3.6, 4.4, 6, w]); s.part([(*A[0], 1), *map(tuple, A[7:-4:7]), (*A[-1], 1), tuple(c + unit(c - a) * w * .3), (*C[-1], 1), *map(tuple, C[-8:4:-7]), (*C[0], 1)], tone, 2., [([A[j], C[j]], 1.8) for j in (12, 14, 28, 30)], .3, 5)


# ---------------------------------------------------------------- weather and light
def rain(s, n=260, slant=.24, y0=20, y1=1380, tone=.5, l=70):
    """Slanting rain, drawn last but above everything pale: thin broken strokes with much air between."""
    g = s.g; keep = s.B.cover.copy(); s.B.cover *= .55
    for _ in range(n): x, y = g.uniform(30, s.W), g.uniform(y0, y1); z = l * g.uniform(.5, 1.5); s.P.b([(x, y), (x - z * slant, y + z)], [.3, g.uniform(.8, 1.9), .3], tone=tone * g.uniform(.35, 1.) * (.4 + .6 * min(1, min(x, s.W - x) / 220)), dry=.6, n=10, dt=.0001)
    s.B.cover[:] = keep
def splashes(s, y, x0, x1, n=26, tone=.7):
    for _ in range(n): x = s.g.uniform(x0, x1); Y = y + s.g.uniform(-14, 22); [s.P.b([(x + d * 3, Y), (x + d * 9, Y - 8), (x + d * 14, Y - 5)], [.4, 1.1, .3], tone=tone * s.pale, dry=.3, n=6, dt=.0002) for d in (-1, 1)]; s.P.b([(x - 12, Y + 3), (x, Y + 5), (x + 12, Y + 3)], [.3, 1., .3], tone=tone * .7 * s.pale, dry=.4, n=8, dt=.0002)
def night(s, tone=.42, y1=1100, moon=None, stars=40, light=(), clouds=False):
    """The sky of the night, call it last: the level strokes of storykit's night, and the rim of the moon."""
    if moon: q = np.linspace(0, 6.3, 60); r = moon[2]; b(s, np.stack([moon[0] + r * np.cos(q), moon[1] + r * np.sin(q)], 1)[::3], [.6, 1.6, .8, 1.8, .6], tone=.5, dry=.6)
    s.night(tone, y1, moon, stars, light)
def sun(s, x, y, r=60, a=.45):
    """The sun, the only colour in the sky."""
    e = np.linspace(0, 6.3, 60); b(s, np.stack([x + r * np.cos(e), y + r * np.sin(e)], 1), [1., 2.2, 1.2, 2.6, 1.], tone=.5, dry=.7, n=120); s.wash(np.hypot(s.x - x, s.y - y) < r - 2, None, .1, a, .92, colour=True)


# ---------------------------------------------------------------- sheets to look at
def sheet_fort(folder):
    s = Scene('pl_fort', 21); gate(s, 520, 1330, 640, flag=70); s.ground(1350, 40, 1600, 12, .4); [s.grass(x, 1380, k, 11) for x, k in ((60, 1.), (330, .8), (780, .9), (1300, 1.1), (1560, .9))]
    wall(s, (830, 1322), (1640, 1240), 420, 300, tone=.2, mw=60, seed=4); s.pale = .55
    at = tableland(s, (880, 1420), (620, 1760), 500, 1040, trees=40, seed=3); farfort(s, at, 900, 1400, 30, towers=5, house=3); s.pale = .3
    tableland(s, (240, 520), (-80, 900), 540, 940, trees=20, seed=8); s.pale = 1.; s.dust(960, 1240, .14); s.save(folder, 1404, 1438)
def sheet_gates(folder):
    s = Scene('pl_gates', 22); gate(s, 420, 1330, 560, 'rajput', open=0., tone=.12); gate(s, 1230, 1330, 640, 'mughal', open=1., tone=.2); s.ground(1350, 40, 1600, 14, .4); s.save(folder, 1404, 1438)
def sheet_hall(folder):
    s = Scene('pl_hall', 23); lamp(s, 1130, 1300, 330); seat(s, 640, 1290, 300, 130); bolster(s, 560, 1160, 170, 92); carpet(s, 120, 1500, 1270, 1370); s.B.cover[:] = s.B.cover
    s.pale = .6; X = (90, 640, 1190, 1560); [pillar(s, x, 236, 1240, 30, 'wada') for x in X]; curtain(s, 676, 900, 240, 1120, -1); rolled(s, 1240, 1520, 236, 60); arcade(s, X, 236, 30, 170); s.pale = .5; window(s, 1370, 860, 80, 300); door(s, 330, 1230, 92, 560); s.pale = 1.; boards(s, 1246); s.save(folder, 1404, 1438)
def sheet_tents(folder):
    s = Scene('pl_tents', 24); pavilion(s, 560, 1310, 430, 640, saffron=.5); belltent(s, 1290, 1330, 170, 300); fire(s, (1040, 1360), .8); s.ground(1340, 40, 1600, 12, .4); s.pale = .7; screen(s, 1010, 1640, 1190, 230); s.pale = .5; awning(s, 1330, 900, 190, 200); camp(s, 860, 60, 1600, 13, 80); s.pale = 1.; s.ridge(np.linspace(0, 1640, 7), np.array([700, 660, 690, 640, 600, 650, 690.]), .09, 70, 2); s.save(folder, 1404, 1438)

def sheet_sea(folder):
    s = Scene('pl_sea', 25); galley(s, 470, 1210, 640, sails=2, saffron=.5); s.pale = .55; ship(s, 1180, 1010, 600); s.pale = .35; tableland(s, (120, 330), (20, 460), 820, 960, seed=5); s.pale = 1.; waves(s, 1300, rows=4); s.save(folder, 1404, 1438)
def sheet_village(folder):
    s = Scene('pl_village', 26); hut(s, 340, 1300, 250, 430); well(s, 820, 1330, 90); s.pale = .8; wada(s, 1230, 1190, 330, 560, lit=True); s.pale = 1.; path(s, [(900, 1200), (960, 1240), (900, 1290), (1040, 1390)], 30, 110); s.ground(1350, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def sheet_trees(folder):
    s = Scene('pl_trees', 27); fern(s, 120, 1380, 150); fern(s, 1500, 1390, 130); mango(s, 270, 1290, 430); banyan(s, 800, 1330, 560, 420); coconut(s, 1290, 1330, 700); bamboo(s, 1480, 1310, 520); s.pale = .6; babul(s, 560, 1000, 300); teak(s, 1130, 990, 420); teak(s, 1040, 980, 380); s.pale = .5; forest(s, 960, 40, 1600, 90, 22); s.pale = 1.; s.save(folder, 1404, 1438)
def sheet_gear(folder):
    s = Scene('pl_gear', 28); cannon(s, 380, 1330, 1.2); gabion(s, 760, 1340, 74, 170); gabion(s, 910, 1346, 74, 160); balls(s, 1040, 1350, 20); sack(s, 1140, 1350, 90, 120); basket(s, 1270, 1350, 60, 70); drum(s, 1430, 1350, 66); torch(s, 1560, 1250); litter(s, 520, 990, .9, saffron=.5); chest(s, 1290, 1000, 110, 110, True); heap(s, 1500, 1000, 90, 110); ladder(s, (1040, 1010), (1130, 330)); rope(s, [(980, 250), (990, 500), (960, 800), (1000, 980)]); horn(s, (1230, 700), (1560, 620)); drum(s, 1330, 500, 60, kind='dhol'); night(s, .4, 700, (300, 180, 60)); s.save(folder, 1404, 1438)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()['sheet_' + n](sys.argv[1]); print(n, 'done', flush=True)
