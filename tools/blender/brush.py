"""Our Blender figures painted with brush and ink: few large strokes that follow outline, fold and lock of hair, washes in three greys for the shadow, face and hands with a fine brush.
Nothing is rendered or filtered: ink.py takes the form from the models, here it is painted stroke by stroke. Indian painters worked like this too (nim qalam: fine drawing with light wash).
    import brush; brush.PICTURES['haldighati_1'](folder)      figures: <folder>/<figure>.npz of story_ink.py
Beside every picture <name>_order.png tells when each spot is painted: 0 first, 255 last."""
import math, os
import numpy as np
from scipy import ndimage as nd
from PIL import Image
import ink
from ink import f4, g1, soft, V3, View, Sheet, Pen, load, eyes, strands, form
SUN = (.75, -.55, .75)
INK = V3(.085, .078, .075); SAFFRON = V3(.86, .43, .10)


class Board:
    """The sheet of paper. A: ink (0 paper, 1 black), Y: saffron, T: time at which a spot is painted (0 to 1)."""
    def __init__(s, W, H, u, seed=1):
        s.W, s.H, s.u = W, H, u; s.A = np.zeros((H, W), f4); s.Y = np.zeros((H, W), f4); s.T = np.full((H, W), 2., f4); s.g = g = np.random.RandomState(seed); s.t = 0.; s.grain = g1(g.normal(size=(H, W)).astype(f4), .8 * u); s.grain /= s.grain.std()
        s.hair = np.stack([nd.zoom(g1(g.normal(size=(64, 40)), (.75, 1.6), mode='wrap'), (8, 12), order=1) for _ in range(6)]); s.hair /= s.hair.std()      # marks of the hairs of the brush: across, along
    cover = None      # what stands in front and is finished: nothing is painted over it
    def field(s, size, seed): g = np.random.RandomState(seed); a = g1(g.normal(size=(s.H // 8 + 2, s.W // 8 + 2)), size * s.u / 8); a /= a.std(); return nd.zoom(a, 8, order=1)[:s.H, :s.W].astype(f4)
    def ink(s, box, a, t):
        y0, y1, x0, x1 = box; a = a if s.cover is None else a * (1 - s.cover[y0:y1, x0:x1]); q = s.A[y0:y1, x0:x1]; T = s.T[y0:y1, x0:x1]; T[:] = np.where((a > .06) & (T > 1.5), t, T); q[:] = 1 - (1 - q) * (1 - a)
    def stroke(s, P, w, tone=.92, dry=.5, wet=.0, dt=.004, ends=(.10, .30), hairs=1.):
        """One stroke. P: path n x 2, w: half width there (points of the picture), dry: how soon the brush runs out of ink, wet: soft edges."""
        u = s.u; g = s.g; P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]
        if L < 3: return
        n = max(int(L / 1.0), 4); q = np.linspace(0, L, n); C = np.stack([np.interp(q, d, P[:, i]) for i in (0, 1)], 1); C = nd.gaussian_filter1d(C, 2.5 * u, axis=0, mode='nearest'); w = np.interp(q, d, np.broadcast_to(w, len(d))) * u; l = q / L; w = w * np.clip(l / ends[0], .12, 1) ** .55 * np.clip((1 - l) / ends[1], .04, 1) ** .75 * (1 + .10 * nd.gaussian_filter1d(g.normal(size=n), 18 * u, mode='nearest') * 6)
        r = int(w.max() * 1.25 + 4); x0, y0 = np.maximum(np.floor(C.min(0)).astype(int) - r, 0); x1, y1 = np.ceil(C.max(0)).astype(int) + r; x1, y1 = min(x1, s.W), min(y1, s.H)
        if x1 - x0 < 3 or y1 - y0 < 3: return
        lab = np.full((y1 - y0, x1 - x0), -1, np.int32); i, j = np.round(C[:, 0]).astype(int) - x0, np.round(C[:, 1]).astype(int) - y0; ok = (i >= 0) & (j >= 0) & (i < x1 - x0) & (j < y1 - y0)
        if ok.sum() < 3: return
        lab[j[ok], i[ok]] = np.flatnonzero(ok); D, I = nd.distance_transform_edt(lab < 0, return_indices=True); k = lab[I[0], I[1]]; near = D < r; Y, X = np.mgrid[y0:y1, x0:x1]; t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; v = (X - C[k, 0]) * -t[k, 1] + (Y - C[k, 1]) * t[k, 0]; ww = w[k] + .3; e = np.abs(v) / ww; H = s.hair[g.randint(6)]; hv = ((v / ww * .5 + .5) * min(ww.max() / u * 7 + 26, 500) + g.randint(500)).astype(int) % H.shape[0]; hu = (k / u * .55 + g.randint(400)).astype(int) % H.shape[1]; h = H[hv, hu]
        edge = np.clip((1 - e) * ww / (1.0 + wet * ww) + .5, 0, 1); run = np.clip((l[k] - (1 - dry)) / max(dry, .05), 0, 1) if dry > 0 else 0 * D; need = -2.3 + 3.6 * run ** 1.15 + .9 * run * e + .35 * e ** 2; a = np.clip((h * hairs - need) * 1.6 + .5, 0, 1); a *= np.clip((.35 * s.grain[y0:y1, x0:x1] - (2.4 * run - 2.1)) * 1.5 + .5, 0, 1); a = a * edge * near * tone * (1 - .14 * run) * (1 + .05 * h); s.ink((y0, y1, x0, x1), np.clip(a, 0, 1).astype(f4), s.t + dt * l[k]); s.t += dt
    def wash(s, dark, on, lo, tone, soften=9., seed=1, t=(.6, .1), rim=.45, loose=.35, colour=False, bleed=1.5):
        """A wash of thin ink where dark > lo: its edge partly hard with a darker rim where it dried, partly wet and soft; uneven inside."""
        u = s.u; N, M = s.field(22, seed), s.field(70, seed + 50); q = g1(np.where(on, dark, 0).astype(f4), soften * u) / (g1(on.astype(f4), soften * u) + .02); q = .55 * q + .45 * g1(np.where(on, dark, q).astype(f4), 2.2 * u); q = q - lo + .035 * N + .02 * M; inside = np.clip(.5 - nd.distance_transform_edt(~on) / (bleed * u + .01) + .5, 0, 1); hard = np.clip(q * 90 / u + .5, 0, 1); wetly = soft(q / .20 + .5); m = np.clip(.5 + .9 * s.field(48, seed + 9), 0, 1); a = (hard * (1 - m) + wetly * m) * inside; b = (hard * inside > .5); de = nd.distance_transform_edt(b); r = np.exp(-(de / (2.0 * u)) ** 1.4) * b * (1 - .75 * m); a = a * tone * (1 + rim * r + .13 * M + .07 * N) * (1 + .045 * s.grain); a = np.clip(a, 0, 1).astype(f4)
        if colour: a = a if s.cover is None else a * (1 - s.cover); s.Y = np.maximum(s.Y, a); T = s.T; T[:] = np.where((a > .04) & (T > 1.5), t[0], T); return
        s.ink((0, s.H, 0, s.W), a, (t[0] + t[1] * np.clip(de / (60 * u), 0, 1)).astype(f4))
    def drop(s, x, y, r, tone=.9):
        u = s.u; g = s.g; R_ = int(r * u * 2 + 4); x, y = int(x * u), int(y * u)
        if not (R_ < x < s.W - R_ and R_ < y < s.H - R_): return
        Y, X = np.mgrid[-R_:R_, -R_:R_]; a = np.arctan2(Y, X); k = r * u * (1 + .16 * np.sin(3 * a + g.uniform(0, 6)) + .09 * np.sin(5 * a + g.uniform(0, 6))); s.ink((y - R_, y + R_, x - R_, x + R_), (np.clip(k - np.hypot(X, Y) + .5, 0, 1) * tone).astype(f4), s.t)
    def save(s, size, path, paper=(.957, .930, .872)):
        k = np.clip(s.A * (1 + .025 * s.grain), 0, 1)
        for nm, y in (('', 0 * s.Y), ('_saffron', np.clip(s.Y, 0, 1))):
            for tag, p in (('', V3(1, 1, 1)), ('_paper', np.array(paper))): c = p * (1 - y[..., None] * (1 - SAFFRON)); c = c * (1 - k[..., None]) + INK * k[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS); im.save(path + nm + tag + ('.jpg' if tag else '.png'), **(dict(quality=93) if tag else {}))
        T = np.clip(s.T, 0, 1); T = np.where(s.T > 1.5, 1, T); Image.fromarray((nd.minimum_filter(T, 3) * 255).astype(np.uint8)).resize(size, Image.BILINEAR).save(path + '_order.png')


def bundles(D, name, per):
    """Mean path of every lock of hair."""
    o = np.r_[0, np.cumsum(D['R'])]; i = np.flatnonzero(D['HG'] == name)
    if not len(i): return []
    m = D['R'][i[0]]; H = np.stack([D['H'][o[j]:o[j] + m] for j in i]); H = H[:len(H) // per * per].reshape(-1, per, m, 3); return [(h.mean(0), h) for h in H]


def whiskers(D):
    """Clean chin: of the short hairs only those at the side of the face stay (Ravi Varma's picture)."""
    n = list(D['names']); c = [D['V'][np.unique(D['T'][D['G'] == n.index(k)])].mean(0) for k in ('eye_ball1|eye', 'eye_ball-1|eye')]; a = c[0] - c[1]; a /= np.linalg.norm(a); o = np.r_[0, np.cumsum(D['R'])]; P = D['H'][o[:-1]]; lat = np.abs((P - (c[0] + c[1]) / 2) @ a); L = np.linalg.norm(D['H'][o[1:] - 1] - P, axis=1); b = np.char.startswith(D['HG'].astype(str), 'hair_beard'); D['HG'] = np.where(b & (lat < .052) & (L < .014), 'none', D['HG'])


FINE = ('heroeye', 'herobrass', 'skin_', 'eye_ball', 'gold_', 'pearl_', 'steel_', 'cloth_turban', 'cloth_hang', 'cloth_strap', 'cloth_sash', 'cloth_edge', 'cloth_collar')
# own depth of the parts: added to the shadow, times the shadow
TONE = [('herohair', (.75, .3)), ('cloth_turban', (-.06, .9)), ('cloth_sash', (.12, .9)), ('cloth_hang', (.30, .8)), ('cloth_strap', (.42, .7)), ('cloth_grey', (.20, .85)), ('steel', (.05, .95)), ('gold', (-.05, .8)), ('pearl', (-.2, .8)), ('skin_', (-.10, .85)), ('lance|iron', (.1, .9)), ('lance|hair', (.4, .8)), ('lance', (.25, .8)), ('jama', (-.14, .92)), ('cloth_', (-.10, .85)), ('herocloth', (-.08, .85)), ('herocoat', (-.10, .92, .5)), ('heroeye', (.96, .04)), ('housing', (.24, .85)), ('heroleather', (.62, .5)), ('heroiron', (.35, .7)), ('herobrass', (.1, .8)), ('heroskin', (.0, .9))]


def figure(D, v, B, sun, gaze=None, wash=1., line=1., fine=True, sheet=None):
    u = B.u; S = Sheet(D, v, sun, TONE); names = list(D['names']); has = lambda *k: np.isin(S.part, [i for i, n in enumerate(names) if any(q in n for q in k)]); hairy = has('|hair')
    if gaze: eyes(S, D, gaze)
    ok = S.ok; dark = g1(S.dark, 1.2 * u); sh = g1(np.where(ok, S.dark, 0), 5 * u) / (g1(ok.astype(f4), 5 * u) + 1e-3); at = lambda A, x, y: A[np.clip(y, 0, B.H - 1).astype(int), np.clip(x, 0, B.W - 1).astype(int)]; muzzle = has('herocoat', 'heroleather') & (S.X[..., 0] > .93) & (S.X[..., 2] > 1.40); small = (has(*FINE) | muzzle & (sheet is None)) & ok; pen = Pen(B.W, B.H, u); g = B.g
    # which edges are worth a large stroke: against the paper, and where a form lies well before another
    G = np.zeros_like(S.part); order = [('jama', 'cloth_coat'), ('cloth_', 'steel_'), ('skin_', 'eye'), ('lance', 'gold_knob'), ('herocoat', 'heroeye', 'herobrass', 'heroleather', 'heroiron'), ('housing',), ('heroskin', 'herocloth'), ('gold', 'pearl')]
    for i, k in enumerate(order): G[has(*k) & (G == 0)] = i + 1
    shield = has('heroleather') & (np.abs(S.X[..., 2] - 1.9) < .5) & (S.X[..., 0] < -.05); G[shield] = 20; G[~ok] = 0; E = np.zeros_like(ok); O = E.copy(); F = E.copy()
    for ax in (0, 1): a = (slice(0, -1), slice(None)) if ax == 0 else (slice(None), slice(0, -1)); dz = np.abs(np.diff(S.Z, axis=ax)); dg = np.diff(G, axis=ax) != 0; E[a] |= (dz > .06) | (dg & (dz > .004)); O[a] |= dz > .3; F[a] |= (dz > .008) | (np.diff(S.part, axis=ax) != 0)
    nv = g1(np.where(ok, S.nv, 1), 2.6 * u); xx, yy, xy = (g1(nv, 3. * u, order=o) for o in ((0, 2), (2, 0), (1, 1))); K = ((xx + yy) / 2 + np.sqrt((xx - yy) ** 2 / 4 + xy ** 2)) * u * u; far_ = ~nd.binary_dilation(E, iterations=int(5 * u)); th = (K > .0042) & ok & far_ & ~hairy & ~small; O2 = nd.binary_dilation(O, iterations=4)
    big = E & ~nd.binary_dilation(small & ~muzzle & ~has('cloth_grey', 'cloth_sash', 'cloth_hang'), iterations=2); chains = sorted(pen.trace(big, 26 * u), key=lambda q: -len(q)); print('large strokes', len(chains))
    # shield first: a few broad black strokes round the disc
    if shield.any():
        y, x = np.nonzero(shield); c = V3(np.median(x), np.median(y)); r = np.hypot(x - c[0], y - c[1]); m = shield & ok; B.wash(np.where(m, .9, 0), m, .5, .80, 2., 31, (.02, .05), .2, bleed=1.)
    def path(q):
        k = nd.gaussian_filter1d(q, 4.5 * u, axis=0, mode='nearest'); return k
    pole = nd.binary_dilation(has('lance'), iterations=3)
    for q in chains:
        # long outlines are painted in several goes of the brush
        n = len(q); cut = [q] if n < 420 * u else np.array_split(q, int(np.ceil(n / (g.uniform(300, 460) * u))))
        for c in cut:
            if len(c) < 20 * u: continue
            c = path(c)[::2]; x, y = c.T; s_ = nd.gaussian_filter1d(at(sh, x, y), 12, mode='nearest'); o = nd.gaussian_filter1d(at(O2, x, y).astype(float), 8, mode='nearest'); rod = at(pole, x, y); w = line * (1.0 + 4.6 * np.clip(s_ - .18, 0, 1) ** 1.2 + o * (1.2 + 4.2 * s_)) * np.where(rod, .42, 1.) * (g.uniform(.8, 1.35) if o.mean() > .5 else 1); lit = s_.mean() < .30
            if lit and g.rand() < .22 and o.mean() < .5: continue
            if s_[0] < s_[-1]: c, w = c[::-1], w[::-1]
            B.stroke(c, w, .93 if not lit else .80, dry=g.uniform(.25, .75) if not lit else g.uniform(.4, .9), dt=.003)
    folds = pen.trace(nd.binary_opening(th) & True, 26 * u)
    for q in folds:
        c = path(q)[::2]; x, y = c.T; s_ = at(sh, x, y); k = nd.gaussian_filter1d(at(K, x, y), 10, mode='nearest'); c, k, s_ = (c, k, s_) if k[0] > k[-1] else (c[::-1], k[::-1], s_[::-1]); B.stroke(c, line * np.clip(.4 + 190 * (k - .003), .5, 3.8) * (.6 + .7 * s_), .80, dry=.65, dt=.002, ends=(.08, .6))
    # mane, forelock and tail: every lock one stroke of a full brush, single hairs over it
    for nm, per, w0, no in (('tail', 46, 11., 3), ('mane', 42, 8., 4), ('forelock', 30, 5., 4)):
        L = bundles(D, nm, per)
        for i in g.permutation(len(L)):
            c, h = L[i]; P = v(c); x, y = P[:, 0], P[:, 1]; vis = P[:, 2] < at(nd.maximum_filter(S.Z, 5), x, y) + .06
            if vis.mean() < .5 or (nm == 'mane' and g.rand() < .35): continue
            m = len(P); B.stroke(P[:, :2], w0 * line * np.interp(np.linspace(0, 1, m), (0, .35, 1), (.55, 1, .45)) * g.uniform(.6, 1.25), .94, dry=g.uniform(.6, .95), dt=.0015, ends=(.06, .5))
            for j in g.randint(len(h), size=no): q = v(h[j]); B.stroke(q[:, :2], g.uniform(.5, 1.3) * line, .9, dry=.6, dt=.0003, ends=(.1, .7))
    # the marks of the painter on the skin, and the hem
    o = np.r_[0, np.cumsum(D['R'])]
    for i in np.flatnonzero(np.char.startswith(D['HG'].astype(str), 'mark')):
        P = v(D['H'][o[i]:o[i + 1]]); x, y = P[:, 0], P[:, 1]; vis = P[:, 2] < at(nd.maximum_filter(S.Z, 3), x, y) + .012; c = np.flatnonzero(np.diff(np.r_[0, vis.astype(int), 0]))
        for a, b in zip(c[::2], c[1::2]):
            if b - a > 4: B.stroke(P[a:b, :2], float(D['HG'][i].split('|')[-1]) * line, .9, dry=.55, dt=.001, ends=(.15, .5))
    # washes: three greys
    flat = ok & ~hairy & ~shield; B.wash(S.dark, flat, .36, .20 * wash, 9., 1, (.55, .12)); B.wash(S.dark, flat, .60, .30 * wash, 6., 2, (.68, .10)); B.wash(S.dark, flat & ~has('skin_'), .84, .46 * wash, 4., 3, (.80, .08), rim=.25)
    if fine:      # face, hands, jewels, turban and sash: a thin brush
        pen.free = nd.binary_dilation(small, iterations=2).astype(f4); f2 = F & nd.binary_dilation(small, iterations=1) & ~nd.binary_erosion(hairy, iterations=2); face = nd.binary_dilation(has('skin_head', 'eye_ball', 'pearl_', 'skin_hand'), iterations=2); ks = np.where(face, .62, 1.); wid = lambda x, y, a, b: u * at(ks, x, y) * (.40 + .85 * at(sh, x, y) + .45 * at(O2, x, y)); pen.lay(pen.contour(pen.trace(nd.binary_closing(f2), 8 * u), wid, sm=1.3, wob=.2)); n2 = g1(np.where(ok, S.nv, 1), .9 * u); xx, yy, xy = (g1(n2, 1.1 * u, order=o) for o in ((0, 2), (2, 0), (1, 1))); K2 = ((xx + yy) / 2 + np.sqrt((xx - yy) ** 2 / 4 + xy ** 2)) * u * u; t2 = (K2 > .022) & small & ~nd.binary_dilation(F, iterations=int(1.6 * u)) & ~has('pearl_', 'eye_ball'); pen.lay(pen.contour(pen.trace(nd.binary_opening(t2), 7 * u), lambda x, y, a, b: u * at(ks, x, y) * np.clip(.12 + 11 * at(K2, x, y), 0, 1.), sm=1.4, over=.5, wob=.15))
        whiskers(D); pen.lay(strands(S, D, pen, v, {'hair_brow': (.8, .62), 'hair_lash': (1., .6), 'hair_beard': (.30, .50), 'hair_head': (.5, .55), 'tassel': (.9, .6)})); e = has('eye_ball'); pen.A = np.maximum(pen.A, np.where(e, g1(np.where(e, soft((S.dark - .5) / .3), 0).astype(f4), .4), 0)); B.ink((0, B.H, 0, B.W), np.clip(pen.A * .95, 0, 1), .45)
    B.wash(np.where(has('cloth_turban'), .62 + .3 * (S.dark - .5), 0), has('cloth_turban'), .3, .62, 3., 7, (.9, .1), .35, colour=True); B.wash(np.where(has('cloth_sash'), .62 + .3 * (S.dark - .5), 0), has('cloth_sash'), .3, .50, 3., 8, (.9, .1), .35, colour=True); return S


def fade(B, y0, y1, seed=6):
    """Below y0 the painting runs out, dry and uneven."""
    Y = np.mgrid[0:B.H, 0:B.W][0] / B.u; k = np.clip((y1 - Y + 12 * B.field(40, seed)) / (y1 - y0), 0, 1); B.A *= soft(k)


def dust(B, x0, x1, y, seed=4):
    """Loose dry strokes of the ground under the hooves, and a few drops that fell from the brush."""
    g = np.random.RandomState(seed); u = B.u
    for k in range(5): a, b = sorted(g.uniform(x0, x1, 2)); b = max(b, a + .35 * (x1 - x0)); q = np.linspace(0, 1, 30); h = y + g.uniform(-14, 26); B.stroke(np.stack([a + (b - a) * q, h + 9 * np.sin(q * 3 + g.uniform(0, 3)) - 14 * q * g.rand()], 1) * u, g.uniform(4, 15), g.uniform(.35, .75), dry=.97, dt=.006, ends=(.05, .3))
    for k in range(16): B.drop(g.uniform(x0 - 40, x1 + 60), y + g.normal() * 34 - 10, g.uniform(.8, 1.4) if g.rand() < .8 else g.uniform(2.5, 4.5), g.uniform(.5, .9))


def haldighati_1(folder, W=1640, H=1440, over=float(os.environ.get('OVER', 1.5))):
    """Maharana Pratap on Chetak before the battle; behind him, pale, his riders and the hills."""
    w, h = int(W * over), int(H * over); B = Board(w, h, over); v = View((6.0, -5.6, 1.05), (.10, .0, 1.62), 96, w, h, (-.02, 0)); D = load(folder, os.environ.get('HERO', 'hero')); gc = np.flatnonzero(D['names'] == 'gold_cords|gold'); k = ~(np.isin(D['G'], gc) & (D['V'][D['T'][:, 0], 2] > 2.03)); D['T'], D['G'] = D['T'][k], D['G'][k]
    figure(D, v, B, SUN, gaze=(1, -.10, -.05)); fade(B, 1270, 1400); front = nd.binary_dilation(Sheet(D, v, SUN, []).ok, iterations=int(5 * over))
    if os.path.exists(os.path.join(folder, 'riders.npz')):
        C = Board(w, h, over, 7); figure(load(folder, 'riders'), v, C, SUN, wash=.9, line=.55, fine=False, sheet=1); fade(C, 1050, 1250, 9); m = ~front & (B.A < .3); a = C.A * .40 * m; B.T = np.where((a > .02) & (B.T > 1.5), .9 + .05 * C.T, B.T); B.A = 1 - (1 - B.A) * (1 - a)
    # two ranges of hills, hardly more than breath
    Y, X = np.mgrid[0:h, 0:w] / over
    for k, (y0, amp, tone) in enumerate(((620, 120, .10), (760, 90, .13))): f = B.field(120, 60 + k)[int(300 * over)]; f = g1(f, 10 * over) * amp * .6 + 26 * np.sin(np.arange(w) / over / 97. + k) + 9 * B.field(24, 70 + k)[int(200 * over)]; d = (Y - y0 - f[None]); a = np.clip(d / 2 + .5, 0, 1) * np.exp(-np.maximum(d, 0) / 130) * tone * (1 + .3 * B.field(60, 80 + k)) * soft(np.clip(np.minimum(X - 60, W - 60 - X) / 260 + .3 * B.field(80, 90 + k), 0, 1)) * ~front; a = np.clip(a, 0, 1).astype(f4); B.T = np.where((a > .012) & (B.T > 1.5), .95, B.T); B.A = 1 - (1 - B.A) * (1 - a)
    dust(B, 330, 1330, 1378); B.save((W, H), os.path.join(folder, 'haldighati_1_brush'))
PICTURES = dict(haldighati_1=haldighati_1)
