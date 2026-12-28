"""The royal gate of opening 6: a wall of dressed sandstone, two towers, teak leaves with our golden elephant.

What is known: the wall of Pataliputra was of timber (Megasthenes; the beams of Bulandi Bagh). Stone is the owner's wish; Rajgir, the
old capital of the same kingdom, had a great wall of stone. The round sign on the leaves is the sign of our game, the walking elephant:
no sign of Samrat Chandragupta himself is known for certain. The small peacocks of the frame: a tradition ties the name Maurya to
mayura, the peacock (docs/flags.md). Lotus, vine and elephants are the ornaments of the reliefs of Bharhut and Sanchi.
Ours: this gate, its measures, the bronze work.
"""
import math
import numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, zoom
from PIL import Image, ImageDraw
from opening_film import *
from opening_people import lin3
import opening_cloth as OC
V3 = lambda x, y, z: np.array((x, y, z), float)
WIDE, TALL, DEEP = 3.3, 7.2, 5.4          # half the way through the gate, its height, its depth
FRONT, TOWER, TIN = -.25, -1.7, 4.95          # x of the portal, x of the towers, y where a tower begins
SAND = ('#c2a77f', '#bfa47c', '#c6ac85', '#bda179', '#c4a880', '#c8ae88', '#c0a57e')          # one stone for the whole gate (the owner: "the color of all this looks different")


# ------------------------------------------------------------------ carving: heights drawn on a sheet
class Relief:
    """A sheet w by h metres; shapes are laid on it and swell like carved work. X to the right, Z up."""
    def __init__(s, w, h, res): s.w, s.h, s.r = w, h, res; s.nx, s.nz = int(round(w / res)) + 1, int(round(h / res)) + 1; s.X, s.Z = np.meshgrid(np.linspace(0, w, s.nx), np.linspace(0, h, s.nz)); s.H = np.zeros((s.nz, s.nx)); s.T = np.zeros((s.nz, s.nx))          # T: 1 worn gold, 2 green
    def poly(s, P): im = Image.new('L', (s.nx * 2, s.nz * 2)); ImageDraw.Draw(im).polygon([(float(x) / s.r * 2, float(z) / s.r * 2) for x, z in P], fill=1); return np.asarray(im)[::2, ::2] > 0
    def path(s, P, wide):
        im = Image.new('L', (s.nx * 2, s.nz * 2)); d = ImageDraw.Draw(im); wide = np.atleast_1d(wide); wide = np.r_[wide, np.full(max(0, len(P) - len(wide)), wide[-1])]; q = [(float(x) / s.r * 2, float(z) / s.r * 2) for x, z in P]
        for (a, b), w in zip(zip(q, q[1:]), wide): k = w / s.r; d.line([a, b], fill=1, width=max(1, int(2 * k))); d.ellipse([b[0] - k, b[1] - k, b[0] + k, b[1] + k], fill=1)
        return np.asarray(im)[::2, ::2] > 0
    def puff(s, m, amp, soft, base=0., tag=None, add=False):
        if not m.any(): return
        a, b = np.where(m.any(1))[0][[0, -1]]; c, d = np.where(m.any(0))[0][[0, -1]]; q = (slice(max(a - 1, 0), b + 2), slice(max(c - 1, 0), d + 2)); m_ = m[q]; e = np.minimum(edt(np.pad(m_, 1))[1:-1, 1:-1] * s.r / soft, 1.); h = base + amp * np.sqrt(np.maximum(0, 1 - (1 - e) ** 2)); s.H[q] = np.where(m_, (s.H[q] + h) if add else h, s.H[q])
        if tag is not None: s.T[q] = np.where(m_, tag, s.T[q])
    def oval(s, x, z, a, b, turn=0.): dx, dz = s.X - x, s.Z - z; c, q = math.cos(turn), math.sin(turn); return ((dx * c + dz * q) / a) ** 2 + ((-dx * q + dz * c) / b) ** 2 < 1
    def lotus(s, x, z, r, amp, base=0., n=12):
        """An open lotus from above: two rings of pointed petals round a seed head."""
        q = np.hypot(s.X - x, s.Z - z) / r; m = q < 1; an = np.arctan2(s.Z - z, s.X - x); h = np.where(q > .93, 1. - ((q - .965) / .035) ** 2 * .6, .12)
        for r0, r1, k, off, top in ((.40, .90, n, 0., .75), (.24, .66, n, .5, .95)):
            u = np.mod(an * k / 2 / math.pi + off, 1.) - .5; e = np.clip((q - r0) / (r1 - r0), 0, 1); w = .47 * np.sqrt(np.maximum(0, 1 - np.clip((e - .35) / .65, 0, 1) ** 2.2)); p = np.abs(u) < w; v = np.abs(u) / np.maximum(w, 1e-3); h = np.where(p & (q > r0) & (q < r1), top * (1 - .55 * v ** 2) - .16 * np.exp(-(u / .035) ** 2), h)
        h = np.where(q < .27, .75 + .30 * np.sqrt(np.maximum(0, 1 - (q / .27) ** 2)), h)
        for k, rr in ((1, 0.), (6, .11), (11, .20)):
            for j in range(k): a = j * 2 * math.pi / k; d = np.hypot(s.X - x - rr * r * math.cos(a), s.Z - z - rr * r * math.sin(a)) / r; h = np.where(d < .034, h - .22, h)
        s.H = np.where(m, base + amp * h, s.H); s.T = np.where(m & (h > .6), 1, s.T)
    def vine(s, amp, base=0., wave=None, thick=None, up=False, seed=0):
        """A creeper that swings along the sheet; in every bend a curl with a bud, leaves outside."""
        L, h = (s.h, s.w) if up else (s.w, s.h); wave = wave or h * 2.1; n = max(1, round(L / wave)); wave = L / n; thick = thick or h * .055; F = (lambda P: [(z, x) for x, z in P]) if up else (lambda P: P); x = np.linspace(0, L, 60 * n); y = h / 2 + .25 * h * np.sin(2 * math.pi * x / wave); g = np.random.RandomState(seed)
        for i in range(2 * n):
            cx = (i + .5) * wave / 2; sg = 1 if i % 2 == 0 else -1; cz = h / 2 - sg * .13 * h; t = np.linspace(0, 1, 40); a = sg * math.pi * .5 + (1 if sg > 0 else -1) * t * 4.1 * 1.35; r = .33 * h * (1 - .62 * t); P = [(cx + q * math.cos(b), cz + q * math.sin(b) * .95) for q, b in zip(r, a)]; s.puff(s.path(F(P), thick * (1 - .35 * t)), amp * .85, thick, base)
            u, v = F([(cx, cz)])[0]; s.lotus(u, v, .155 * h, amp * 1.1, base, 6)
            for e, rot, k in ((.98, .5, 1.), (.62, 1.5, .8), (1.30, -.5, .8)):
                px = cx + (e - .98) * wave * .55; pz = h / 2 + sg * (.33 * h if e == .98 else .30 * h); b = sg * (math.pi / 2 - rot + .5) ; l = .17 * h * k; tt = np.linspace(0, 1, 12); w = l * .36 * np.sin(math.pi * tt ** .8); ax = np.array((math.cos(b), math.sin(b))); no = np.array((-ax[1], ax[0])); c = np.array((px, pz)) + np.outer(tt - .3, ax) * l * 1.4; Q = np.concatenate([c + no * w[:, None], (c - no * w[:, None])[::-1]]); s.puff(s.poly(F([tuple(q) for q in Q])), amp * .8, l * .25, base)
        s.puff(s.path(F(list(zip(x, y))), thick), amp, thick, base)
    TRUNK = ([(.36, .74), (.25, .66), (.19, .50), (.16, .34), (.10, .20), (.02, .18), (-.02, .26), (.04, .30)], [(.36, .76), (.24, .70), (.15, .60), (.06, .58), (-.01, .67), (.02, .80), (.10, .86)], [(.36, .74), (.27, .62), (.24, .46), (.25, .30), (.22, .16), (.14, .08), (.07, .10)], [(.36, .75), (.25, .68), (.17, .56), (.10, .42), (.01, .38), (-.07, .44), (-.06, .54), (.0, .56)])
    STEP = ((-.08, .07, .09, -.07), (.03, -.07, -.04, .10), (-.13, .02, .04, -.12), (.05, .09, -.09, .02))
    def elephant(s, x, z, k, amp, base=0., flip=False, kind=0):
        """An elephant that walks to the left (flip: to the right), k metres high; kind 0..3: another trunk, other steps, another cloth."""
        f = lambda P: [(x + (1.42 - u if flip else u) * k, z + v * k) for u, v in P]; st = s.STEP[kind % 4]; kn = lambda d: .06 + .5 * max(0., -d)
        def leg(hx, d, w, h0, far): P = [(hx, .50), (hx + d * .45 - .015, .27), (hx + d, .045 + (.05 if d < -.10 else 0))]; q = np.array(P); t = np.linspace(0, 1, 9); L = np.stack([np.interp(t, [0, .5, 1], q[:, 0]), np.interp(t, [0, .5, 1], q[:, 1])], 1); s.puff(s.path(f(L), np.interp(t, [0, .5, .85, 1], [w * 1.55, w * 1.25, w * 1.12, w * 1.30]) * k), amp * h0, w * k * .9, base + far); [s.puff(s.oval(*f([(hx + d - w * .55 + e * w * .5, .022 + (.05 if d < -.10 else 0))])[0], .016 * k, .018 * k), amp * .16, .012 * k, base + far + amp * h0 * .85) for e in (0, 1, 2)]
        leg(.55, st[0], .062, .50, 0.); leg(1.18, st[2], .066, .50, 0.)
        body = [(1.40, .62), (1.42, .75), (1.34, .885), (1.17, .955), (.95, .955), (.77, .925), (.66, .90), (.60, .82), (.52, .60), (.52, .44), (.66, .37), (.90, .34), (1.10, .37), (1.28, .40)]; s.puff(s.poly(f(smooth_ring(body))), amp, .22 * k, base)
        leg(.62, st[1], .070, .92, amp * .10); leg(1.27, st[3], .074, .92, amp * .10); s.puff(s.path(f([(1.405, .74), (1.47, .60), (1.465, .40)]), [.018 * k, .012 * k]), amp * .5, .016 * k, base); s.puff(s.oval(*f([(1.465, .36)])[0], .022 * k, .045 * k), amp * .5, .02 * k, base)
        head = [(.66, .88), (.58, .985), (.50, 1.01), (.45, .975), (.40, 1.0), (.33, .955), (.285, .84), (.29, .70), (.35, .585), (.45, .52), (.56, .55), (.63, .68)]; s.puff(s.poly(f(smooth_ring(head))), amp * .85, .16 * k, base + amp * .28)
        T = np.array(s.TRUNK[kind % 4]); c = smooth_ring(list(T) + [T[-1]], 6)[:6 * (len(T) - 1)]; w = np.linspace(.082, .026, len(c)); s.puff(s.path(f(c), w * k), amp * .80, .075 * k, base + amp * .22)
        for i in range(5, len(c) - 3, 3): d = np.array(c[i + 1]) - c[i - 1]; d /= np.linalg.norm(d) + 1e-9; e = np.array((-d[1], d[0])) * w[i] * .8; m = s.path(f([tuple(c[i] - e), tuple(c[i] + e)]), .0055 * k); s.H = np.where(m, s.H - amp * .10, s.H)
        ear = [[(.50, .87), (.60, .90), (.70, .82), (.725, .67), (.67, .50), (.60, .43), (.555, .53), (.50, .68)], [(.50, .87), (.62, .92), (.76, .86), (.80, .72), (.71, .58), (.62, .50), (.56, .56), (.50, .70)], [(.50, .86), (.58, .88), (.65, .79), (.655, .62), (.61, .47), (.57, .42), (.53, .54), (.49, .70)]][kind % 3]; s.puff(s.poly(f(smooth_ring(ear))), amp * .32, .035 * k, base + amp * 1.02); [s.puff(s.path(f([(.525, .83 - .02 * j), (.58 + .035 * j, .72 - .03 * j), (.60 + .02 * j, .56)]), .006 * k), amp * .07, .006 * k, base + amp * 1.32) for j in (0, 1, 2)]
        s.puff(s.path(f([(.345, .60), (.27, .535), (.17, .53), (.095, .60)]), np.array([.026, .022, .015]) * k), amp * .5, .022 * k, base + amp * .85); s.puff(s.oval(*f([(.385, .775)])[0], .024 * k, .017 * k), amp * .22, .014 * k, base + amp * 1.08)
        s.puff(s.path(f([(.40, .99), (.375, .89), (.33, .80)]), .012 * k), amp * .14, .012 * k, base + amp * 1.08); [s.puff(s.oval(*f([q])[0], .016 * k, .016 * k), amp * .18, .014 * k, base + amp * 1.10) for q in ((.40, .93), (.365, .86), (.335, .795))]
        cl = [(.80, .945), (.96, .975), (1.17, .965), (1.20, .56), (1.0, .50), (.78, .55)]; m = s.poly(f(cl)); e = np.minimum(edt(np.pad(m, 1))[1:-1, 1:-1] * s.r / k, .06); u, v = (s.X - x) / k, (s.Z - z) / k; w1, w2 = np.mod((u + .8 * v) / .13, 1.) - .5, np.mod((u - .8 * v) / .13, 1.) - .5; c1, c2 = np.mod(u / .118, 1.) - .5, np.mod(v / .118, 1.) - .5; q = np.hypot(c1, c2); pat = (np.maximum(np.exp(-((np.abs(w1) - .5) / .09) ** 2), np.exp(-((np.abs(w2) - .5) / .09) ** 2)) + .9 * (np.hypot(w1, w2) < .20)) if kind % 2 == 0 else .95 * (q < .38 * (.72 + .28 * np.cos(6 * np.arctan2(c2, c1)))) - .5 * (q < .10)
        s.H = np.where(m, np.maximum(s.H, base + amp * .90) + amp * (.12 + np.where(e < .035, .13 * (np.abs(e - .017) < .010), .11 * np.clip(pat, 0, 1))), s.H)
        for q in np.linspace(.80, 1.18, 9): s.puff(s.path(f([(q, .55 - .05 * math.sin((q - .8) / .38 * math.pi)), (q, .485 - .05 * math.sin((q - .8) / .38 * math.pi))]), .011 * k), amp * .12, .010 * k, base + amp * .98)
    def beads(s, z, r, amp, base=0., x0=0., x1=None):
        x1 = s.w if x1 is None else x1; n = max(1, int((x1 - x0) / (2.25 * r))); st = (x1 - x0) / n; u = np.mod(s.X - x0, st) - st / 2; d = np.hypot(u, s.Z - z) / r; m = (d < 1) & (s.X >= x0) & (s.X <= x1); s.H = np.where(m, base + amp * np.sqrt(np.maximum(0, 1 - d * d)), s.H); s.T = np.where(m, 1, s.T)
    def band(s, z0, z1, h): s.H = np.where((s.Z >= z0) & (s.Z <= z1), h, s.H)
    def mesh(s, name, put, mat, tone, deep=.35, only=False, tint=None):
        """put(X, Z, H) gives the points. Hollows are darker, raised edges lighter. only: just the shapes, no ground."""
        import bpy
        P = put(s.X, s.Z, s.H).reshape(-1, 3); F = OC.grid_faces(s.nz, s.nx)
        c = np.asarray(lin3(tone) if isinstance(tone, str) else tone); k = (s.H - blur(s.H, .03 / s.r)) / max(s.H.max(), .01); C = c * np.clip(1 + deep * 4.5 * k, .28, 1.65)[..., None]
        if tint is not None: C = tint(s, C, k)
        C = C.reshape(-1, 3)
        if only: m = (blur((s.H > .002).astype(float), .7) > .25).ravel(); F = np.asarray(F); F = F[m[F].all(1)]
        return flat_mesh(name, P, F, mat, dict(g=P + V3(3., 7., 1.)), dict(c=C), smooth=True)


def smooth_ring(P, n=4):
    """A closed line through the points, rounded."""
    P = np.array(P, float); out = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out]


def peacock(res=.009):
    """A peacock in display, 5.1 m across, as on the flag of the Mauryas. The hub of the fan stands at x 2.6, z 1.85 of the sheet."""
    s = Relief(5.2, 4.55, res); cx, cz = 2.6, 1.90; dx, dz = s.X - cx, s.Z - cz; q = np.hypot(dx, dz); an = np.arctan2(dx, dz); lim = math.radians(116); fan = (np.abs(an) < lim) & (q < 2.20)
    n = 46; u = np.mod(an * n / (2 * lim) + .5, 1.) - .5; barb = np.sin((q * 1.0 - np.abs(u) * .30) * 2 * math.pi / .052); s.H = np.where(fan, .045 + .006 * barb + .020 * np.exp(-(u / .07) ** 2) - .012 * np.exp(-((np.abs(u) - .5) / .05) ** 2), s.H)
    for rr, k, a_, off in ((2.24, 23, .185, 0.), (1.86, 22, .172, 0.), (1.49, 19, .155, 0.), (1.14, 16, .135, 0.)):          # the eyes of the feathers, ring in ring
        for i in range(k):
            b = (i - (k - 1) / 2) * 2 * lim / k * (1 if k % 2 else 1); ex, ez = cx + rr * math.sin(b), cz + rr * math.cos(b); o = -b + math.pi / 2
            ux, uz = math.sin(b), math.cos(b); L_, W_ = (s.X - ex) * ux + (s.Z - ez) * uz, (s.X - ex) * uz - (s.Z - ez) * ux; w = W_ / (a_ * .84 * np.clip(1 + .20 * L_ / a_, .5, 1.3)); e = np.hypot(L_ / (a_ * 1.12), w)
            h = np.where(e > .80, .085 + .022 * np.sqrt(np.maximum(0, 1 - ((e - .90) / .10) ** 2)), np.where(e > .52, .070 + .010 * np.cos((e - .52) / .28 * 2 * math.pi), .078 + .040 * np.sqrt(np.maximum(0, 1 - (e / .52) ** 2)))); m = e < 1; s.H = np.where(m, h, s.H); s.T = np.where(m, np.where(e > .78, 1, np.where(e > .52, 0, 2)), s.T)
            st = (np.abs(W_) < .011) & (L_ < -a_ * 1.0) & (L_ > -.34); s.H = np.where(st, np.maximum(s.H, .078), s.H); s.T = np.where(st, 1, s.T)
    for sg in (-1, 1):          # wings, let down at the sides
        w = [(cx + sg * a, cz + b) for a, b in ((.16, .12), (.40, .10), (.60, -.10), (.76, -.44), (.84, -.86), (.72, -.92), (.52, -.74), (.34, -.52), (.18, -.30))]; m = s.poly(smooth_ring(w)); s.puff(m, .075, .10, .09); r = np.sin(((s.X - cx) * sg * .86 + (s.Z - cz) * .50) * 2 * math.pi / .075); s.H = np.where(m, s.H + .012 * r, s.H); s.T = np.where(m & (r > .5), 1, s.T)
    for sg in (-1, 1):          # legs
        s.puff(s.path([(cx + sg * .13, cz - .80), (cx + sg * .16, cz - 1.05), (cx + sg * .15, cz - 1.32)], [.052, .036, .036]), .07, .035, .05, 1)
        for e in (-.13, -.02, .10): s.puff(s.path([(cx + sg * .15, cz - 1.30), (cx + sg * .15 + e, cz - 1.40)], [.026, .018]), .05, .026, .05, 1)
    body = [(.0, .80), (.10, .78), (.135, .62), (.125, .46), (.17, .28), (.29, .08), (.375, -.18), (.375, -.45), (.30, -.70), (.17, -.86), (.0, -.92)]; B = [(cx + a, cz + b) for a, b in body] + [(cx - a, cz + b) for a, b in body[-2:0:-1]]; m = s.poly(smooth_ring(B)); s.puff(m, .20, .30, .11, 0)
    v = dz / .085; k = np.floor(v); uu = np.mod(dx / .098 + .5 * np.mod(k, 2), 1.) - .5; f = v - k; sc = np.hypot(uu * 1.9, 1 - f); s.H = np.where(m & (dz < .66), s.H + .016 * np.clip(1.05 - sc, 0, 1) - .008, s.H); s.T = np.where(m & (dz < .66) & (sc > .82) & (sc < 1.0), 1, s.T)          # scales of the breast
    hd = smooth_ring([(cx - .14, cz + .80), (cx - .11, cz + .92), (cx + .0, cz + .965), (cx + .11, cz + .91), (cx + .14, cz + .79), (cx + .08, cz + .68), (cx - .06, cz + .68)]); s.puff(s.poly(hd), .16, .13, .15, 0); s.puff(s.poly([(cx - .115, cz + .86), (cx - .30, cz + .775), (cx - .285, cz + .755), (cx - .12, cz + .765)]), .07, .04, .17, 1); s.puff(s.oval(cx - .035, cz + .845, .030, .024), .03, .02, .295, 1); s.puff(s.path([(cx - .10, cz + .80), (cx - .02, cz + .795), (cx + .06, cz + .83)], .010), .012, .01, .285, 1)
    for i in range(7):          # the crest
        b = (i - 3) * .20; P = [(cx + .02 + .10 * math.sin(b) * .5, cz + .94), (cx + .02 + .26 * math.sin(b), cz + .94 + .24 * math.cos(b))]; s.puff(s.path(P, .010), .05, .012, .11, 1); s.puff(s.oval(P[1][0], P[1][1] + .02, .034, .042), .06, .03, .11, 1)
    m = (np.abs(dx) < 1.02) & (dz < -1.38) & (dz > -1.80); u = np.mod(dx / .255 + .5, 1.) - .5; e = np.clip((-1.38 - dz) / .42, 0, 1); w = .48 * np.sqrt(np.maximum(0, 1 - e ** 3)); p = m & (np.abs(u) < w); s.H = np.where(p, .09 + .07 * (1 - (u / np.maximum(w, .01)) ** 2) - .02 * np.exp(-(u / .05) ** 2), s.H); s.T = np.where(p & (np.abs(u) > w * .72), 1, s.T); r = (np.abs(dx) < 1.10) & (np.abs(dz + 1.415) < .035); s.H = np.where(r, .15, s.H); s.T = np.where(r, 1, s.T)          # the seat: a band of lotus petals
    return s


def bronze_tint(s, C, k):
    gold, green, dark = lin3('#d8953a'), lin3('#3f7a6b'), lin3('#3a2416'); w = np.clip(.5 + 7. * k, 0, 1)[..., None]; base = np.asarray(dark) * (1 - w) + np.asarray(lin3('#8f5c34')) * w; g = np.clip(.45 + 5 * k, 0, 1)[..., None]
    c = np.where((s.T == 1)[..., None], np.asarray(gold) * (.35 + .75 * g), base); return np.where((s.T == 2)[..., None], np.asarray(green) * (.5 + .8 * g), c)


# ------------------------------------------------------------------ stuffs
def stone(name='stone6', fine=1.):
    """Sandstone: grain, beds, pits, chisel strokes, rain streaks; green where the colour c of the points says so."""
    n = Mat(name); c, g = n.col('c'), n.attr('g'); a, b = n.noise(g, .7, 5, .6), n.noise(g, 5., 6, .68); bed = n.noise(n.v('MULTIPLY', g, (.5, .5, 9.)), 1., 4, .55); pits = n.noise(g, 38., 4, .7); ch = n.noise(n.v('MULTIPLY', n.v('ADD', g, n.v('SCALE', n.noise(g, 2.3, 2, out=1), .25)), (26., 26., 5.)), 1., 2, .5)
    k = n.f('MULTIPLY', n.f('MULTIPLY', n.map(a, .3, .7, .88, 1.12), n.map(b, .3, .7, .88, 1.12)), n.map(bed, .3, .7, .94, 1.06)); base = n.v('SCALE', c, k); base = n.mix(n.map(pits, .60, .74, 0., .28), base, '#8a6f52'); st = n.noise(n.v('MULTIPLY', g, (2.6, 2.6, .16)), 1., 4, .6); base = n.mix(n.map(st, .52, .76, 0., .26), base, '#7d6a52'); big = n.noise(g, .28, 5, .62); base = n.mix(n.map(big, .46, .70, 0., .16), base, '#9c8260'); base = n.mix(n.map(n.noise(n.v('ADD', g, (9., 3., 1.)), .55, 5, .7), .56, .74, 0., .16), base, '#d2ba94')
    e = n.attr('e', False); near = n.map(e, .004, .045, 1., 0.); bite = n.f('MULTIPLY', near, n.map(n.noise(g, 17., 4, .65), .52, .62)); base = n.mix(n.f('MULTIPLY', bite, .45), base, '#8a7355')          # small chips along the edges
    wv = n.v('ADD', g, n.v('SCALE', n.noise(g, 1.9, 2, out=1), .05)); q = n.node('SeparateXYZ', wv).node.outputs; row = n.f('SINE', n.f('MULTIPLY', n.f('ADD', n.f('ADD', q[0], q[1]), n.f('MULTIPLY', q[2], .62)), 300.)); cut = n.f('MULTIPLY', row, n.map(n.noise(g, 3.2, 4, .65), .44, .58))          # rows of the chisel
    h = n.f('ADD', n.f('ADD', n.f('ADD', n.f('MULTIPLY', b, .24), n.f('MULTIPLY', pits, -.55)), n.f('MULTIPLY', n.noise(g, 95., 3, .6), .16)), n.f('ADD', n.f('MULTIPLY', cut, .050), n.f('MULTIPLY', bite, -.9))); n.set(Base_Color=base, Roughness=.9, Specular_IOR_Level=.28, Normal=n.bump(h, .022 * fine)); return n.m


def fine_stone():
    """The frame of the gate: a paler, finer stone, rubbed smooth."""
    n = Mat('fine6'); c, g = n.col('c'), n.attr('g'); a, b, f = n.noise(g, .8, 5, .6), n.noise(g, 7., 5, .6), n.noise(g, 60., 3, .6); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .86, 1.10), n.map(b, .3, .7, .92, 1.08))); base = n.mix(n.map(f, .62, .72, 0., .30), base, '#8a6f52'); st = n.noise(n.v('MULTIPLY', g, (3., 3., .2)), 1., 4, .6); base = n.mix(n.map(st, .55, .75, 0., .30), base, '#7d6a52'); n.set(Base_Color=base, Roughness=n.map(b, .3, .7, .58, .74), Specular_IOR_Level=.32, Normal=n.bump(b, .003)); return n.m


def bronze():
    n = Mat('bronze6'); c, g = n.col('c'), n.attr('g'); a, b = n.noise(g, 2.4, 5, .65), n.noise(g, 26., 4, .6); base = n.v('SCALE', c, n.map(a, .3, .7, .72, 1.25)); base = n.mix(n.f('MULTIPLY', n.map(a, .52, .66, 0., .75), n.map(b, .35, .6)), base, '#3f6a56'); n.set(Base_Color=base, Metallic=n.map(a, .50, .72, .95, .55), Roughness=n.f('ADD', n.map(a, .3, .7, .34, .58), n.map(b, .3, .7, -.05, .08)), Normal=n.bump(b, .003)); return n.m


def teak():
    n = Mat('teak6'); c, g = n.col('c'), n.attr('g'); a, f = n.noise(n.v('MULTIPLY', g, (9., 9., .55)), 1., 6, .62), n.noise(n.v('MULTIPLY', g, (70., 70., 2.)), 1., 3); b = n.noise(g, .9, 4); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .72, .50, 1.35), n.map(f, .3, .7, .8, 1.12))); base = n.mix(n.map(b, .56, .78, 0., .22), base, '#6b5038'); z = n.node('SeparateXYZ', g).node.outputs[2]; base = n.mix(n.f('MULTIPLY', n.map(z, .1, 1.3, .55, 0.), n.map(n.noise(g, 3., 5), .4, .65)), base, '#7a5c40'); n.set(Base_Color=base, Roughness=n.map(a, .3, .7, .38, .62), Specular_IOR_Level=.5, Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', f, .4)), .008)); return n.m


# ------------------------------------------------------------------ blocks
def waves(P, seed=0, size=1., n=7):
    g = np.random.RandomState(seed); K = g.normal(size=(n, 3)) * 2 * math.pi / size * .5; return (np.sin(P @ K.T + g.uniform(0, 6.28, n))).mean(1) * 1.6


class Ashlar:
    """Dressed blocks, each with worn edges, its own tone, its own small depth. put(s, z, out) gives the points of the wall."""
    def __init__(s, seed=0): s.V, s.F, s.C, s.E, s.n, s.g = [], [], [], [], 0, np.random.RandomState(seed); s.tufts = []; s.faces = []; s.drips = []          # drips: (s0, s1, z, strength) an edge from which rain has run down the wall
    def patch(s, S, Z, D, C, put, E=None):
        s.E.append(np.full(S.size, .3) if E is None else E.ravel()); P = put(S, Z, D); a, b = S.shape; s.V.append(P.reshape(-1, 3)); s.F.append(np.asarray(OC.grid_faces(a, b)) + s.n); s.C.append(C.reshape(-1, 3)); s.n += a * b
    def block(s, s0, s1, z0, z1, put, rough=0., tone=None, damp=.0, worn=1.):
        g = s.g; gap = .0025 + .002 * g.rand(); s0, s1, z0, z1 = s0 + gap, s1 - gap, z0 + gap, z1 - gap
        if s1 - s0 < .05 or z1 - z0 < .05: return
        edge = [0, .003, .009, .022, .06]
        def ax(L): m = max(2, int((L - .12) / (.09 if rough else .17))); return np.r_[edge, np.linspace(.06, L - .06, m + 1)[1:-1], [L - e for e in edge[::-1]]] if L > .30 else np.r_[0, .003, .009, L / 2, L - .009, L - .003, L]
        a, b = ax(s1 - s0), ax(z1 - z0); S, Z = np.meshgrid(s0 + a, z0 + b, indexing='ij'); e = np.minimum(np.minimum(S - s0, s1 - S), np.minimum(Z - z0, z1 - Z)); q = np.stack([S, Z, 0 * S + g.uniform(0, 50)], -1).reshape(-1, 3); w = waves(q, g.randint(9999), .5).reshape(S.shape); w2 = waves(q, g.randint(9999), .16).reshape(S.shape); chip = np.maximum(0, w2 - .35) * .10 * np.exp(-e / .045)
        D = g.uniform(-.008, .008) * (1 + 3 * rough) - .035 * worn * np.exp(-e / (.0035 + .006 * rough)) - chip * worn + (.0008 + .035 * rough) * w * (1 - np.exp(-e / .03)) + (.0008 + .022 * rough) * w2
        if rough: D += .055 * rough * np.clip(e / .05, 0, 1)
        c = np.asarray(lin3(tone or SAND[g.randint(len(SAND))])) * g.uniform(.90, 1.07); C = np.repeat(np.repeat(c[None, None], S.shape[0], 0), S.shape[1], 1) * (1 - .72 * np.exp(-e / .0045))[..., None] * (1 + .10 * w)[..., None]
        for a_, b_, z_, k_ in s.drips:
            if s1 > a_ - .1 and s0 < b_ + .1 and z0 < z_ and z1 > z_ - 3.2: v = waves(np.stack([S, 0 * S, 0 * S + z_], -1).reshape(-1, 3), 77, .34).reshape(S.shape); inn = np.clip((S - a_) / .08, 0, 1) * np.clip((b_ - S) / .08, 0, 1); C = C * (1 - k_ * inn * np.clip(.35 + v, 0, 1) * np.exp(-np.maximum(z_ - Z, 0) / (.5 + 1.1 * np.clip(v + .5, 0, 1))) * (Z < z_ + .02))[..., None]
        moss = np.clip(1.2 * np.exp(-e / .035) * (.3 + w2) * damp + 1.0 * damp * np.maximum(0, w2 + .5 * w + .10) * np.exp(-np.maximum(Z - .1, 0) / .65), 0, .85)[..., None]; C = C * (1 - moss) + np.asarray(lin3('#66643a')) * moss; s.patch(S, Z, D, C, put, e); s.faces.append(((s0 + s1) / 2, (z0 + z1) / 2, s1 - s0, z1 - z0, put))
    def courses(s, s0, s1, z0, z1, put, high=(.40, .56), long=(.75, 1.5), rough=0., damp=lambda z: 0., tone=None):
        g = s.g; z = z0
        while z < z1 - .02:
            h = g.uniform(*high); h = z1 - z if z1 - z < h * 1.45 else h; x = s0 - (g.uniform(0, long[0]) if s1 - s0 > 2 * long[1] else 0)
            while x < s1 - .02:
                l = g.uniform(*long); l = s1 - x if s1 - x < l * 1.35 else l; s.block(max(x, s0), x + l, z, z + h, put, rough * g.uniform(.6, 1.2) if rough else 0., tone, damp(z)); x += l
            if g.rand() < .8 and damp(z) > .15: s.tufts += [(g.uniform(s0, s1), z + .01, put) for _ in range(g.randint(1, 4))]
            z += h
        S, Z = np.meshgrid(np.linspace(s0, s1, 2), np.linspace(z0, z1, 12), indexing='ij'); s.patch(S, Z, 0 * S - .055, np.zeros(S.shape + (3,)) + np.asarray(lin3('#1d1610')), put)
    def slab(s, P, F, tone, k=1.): s.V.append(np.asarray(P, float)); s.F.append(np.asarray(F) + s.n); s.C.append(np.repeat((np.asarray(lin3(tone)) * k)[None], len(P), 0)); s.E.append(np.full(len(P), .3)); s.n += len(P)
    def mesh(s, name, mat): V, F, C = np.concatenate(s.V), np.concatenate(s.F), np.concatenate(s.C); return flat_mesh(name, V, F, mat, dict(g=V + V3(20, 20, 3), e=np.concatenate(s.E)), dict(c=C), smooth=True)


def plane(o, d, n, lean=0., top=0., foot=None):
    """Maps (s, z, out) to space: along d from o, outwards along n. lean: how much the wall comes forward for each metre down from top."""
    o, d, n = (np.array(q, float) for q in (o, d, n)); f = foot or (lambda z: 0. * z); return lambda S, Z, D: o + S[..., None] * d + (D + lean * (top - Z) + f(Z))[..., None] * n + Z[..., None] * V3(0, 0, 1)


def merlon(A, put, s, z, w=1.0, h=1.05, thick=.34, tone=None):
    """A tooth of the battlement in three steps."""
    g = A.g; col = tone or SAND[g.randint(len(SAND))]
    for k, (ww, a, b) in enumerate(((1., 0., .36), (.66, .36, .70), (.32, .70, 1.))):
        A.block(s - ww * w / 2, s + ww * w / 2, z + a * h, z + b * h, put, 0., col, .05); P = np.array([(-ww * w / 2, a * h), (ww * w / 2, a * h), (ww * w / 2, b * h), (-ww * w / 2, b * h)]); f = lambda d: put(s + P[:, 0], z + P[:, 1], np.full(4, d)); A.slab(np.concatenate([f(-.03), f(-thick)]), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (7, 6, 5, 4)], col, .9)


def wall(mats, W):
    """Everything of stone. W: a Works for the timber of the galleries. mats: the list of materials() with stone, bronze, teak, fine stone at 9 to 12 (7 and 8 are thatch and tiles of roofs6.py)."""
    A = Ashlar(11); g = A.g; damp = lambda z: .42 * math.exp(-max(z, 0) / .9) + .03; T0, T1 = 11.3, 9.45
    foot = lambda z: .36 * np.clip((2.05 - z) / 2.05, 0, 1) ** 1.15
    for sy in (1, -1):
        A.drips = [(TIN, 15., 8.95, .62), (TIN, 15., T0, .6)] + [(s_ - .5, s_ + .5, z_ - .34, .62) for s_ in (6.55, 9., 11.6) for z_ in (4.3, 7.6)]; p = plane((TOWER, 0, 0), (0, sy, 0), (-1, 0, 0), .035, T0, foot); A.courses(TIN, 15., -.15, 2.05, p, (.68, .78), (.9, 1.7), 1., damp); A.courses(TIN, 15., 2.05, T0, p, (.58, .66), (1.0, 1.9), 0., damp)
        A.drips = [(-2., 2., T0, .5)]; q = plane((TOWER, sy * TIN, 0), (1, 0, 0), (0, -sy, 0), 0., T0, lambda z: .22 * np.clip((2.05 - z) / 2.05, 0, 1)); A.courses(-1.1, 1.45, -.15, 2.05, q, (.55, .85), (.7, 1.3), .7, damp); A.courses(-.42, 1.45, 2.05, T0, q, (.58, .66), (.8, 1.87), 0., damp)
        A.drips = []
        for s_ in (6.55, 9.0, 11.6):          # loopholes in their frames, two rows
            for z in (4.3, 7.6):
                A.courses(s_ - .40, s_ - .13, z - .1, z + 1.35, lambda S, Z, D, p=p: p(S, Z, D + .07), (.45, .5), (.3, .3)); A.courses(s_ + .13, s_ + .40, z - .1, z + 1.35, lambda S, Z, D, p=p: p(S, Z, D + .07), (.45, .5), (.3, .3)); A.block(s_ - .55, s_ + .55, z + 1.35, z + 1.68, lambda S, Z, D, p=p: p(S, Z, D + .12)); A.block(s_ - .50, s_ + .50, z - .34, z - .10, lambda S, Z, D, p=p: p(S, Z, D + .14))
                S, Z = np.meshgrid([s_ - .13, s_ + .13], [z - .1, z + 1.35], indexing='ij'); A.patch(S, Z, 0 * S + .02, np.zeros((2, 2, 3)) + .004, p)
        pc = lambda S, Z, D, p=p: p(S, Z, D + .16)
        for z0, z1 in ((8.95, 9.2), (T0, T0 + .34)): A.courses(TIN - .1, 15., z0, z1, pc, (.2, .4), (1.0, 1.9))
        for z0, z1 in ((T0, T0 + .34),): A.courses(-.1, 7., z0, z1, lambda S, Z, D, q=q: q(S, Z, D + .16), (.2, .4), (1., 1.6))
        for k in range(9): merlon(A, pc, TIN + .45 + k * 1.16, T0 + .34)
        # timber gallery behind the battlement
        z = T0 + .3; c = sy * (TIN + 3.4)
        for x in (-.6, 1.8, 4.2):
            for e in (-3., -1., 1., 3.): W.beam((x, c + e, z), (x, c + e, z + 2.9), .22, .22, '#5d3f28', 0, up=(0, 1, 0))
        W.vault((-1., c, z + 2.8), (5., c, z + 2.8), 3.4, 2.3, '#8c4f36')
        # the portal: jamb, passage
        j = plane((FRONT, 0, 0), (0, sy, 0), (-1, 0, 0)); A.courses(WIDE, TIN, -.15, .95, lambda S, Z, D, j=j: j(S, Z, D + .10), (.5, .6), (.8, .9), .15, damp)
        r = plane((FRONT, sy * WIDE, 0), (1, 0, 0), (0, -sy, 0)); A.courses(-.02, .55, -.15, TALL, r, (.5, .7), (.5, .6), 0., damp)
        i = plane((.3, sy * (WIDE + .42), 0), (1, 0, 0), (0, -sy, 0)); A.courses(0., DEEP, -.15, TALL + .3, i, (.42, .58), (.8, 1.5), 0., damp)
        e = plane((DEEP, 0, 0), (0, sy, 0), (1, 0, 0)); A.courses(WIDE - .1, 15., -.15, T1, e, (.42, .58), (.8, 1.6), 0., damp); k = plane((DEEP - .7, sy * (WIDE - .1), 0), (1, 0, 0), (0, -sy, 0)); A.courses(0., .7, -.15, TALL, k, (.5, .7), (.6, .7), 0., damp)
        # carved jamb: a creeper, lotus roundels between beads
        w = TIN - WIDE; s = Relief(w, TALL - .95, .011); s.band(-1, 99, .02); a = Relief(.46, TALL - .95, .011); a.vine(.055, .01, up=True, seed=3); m = a.H; s.H[:, 5:5 + m.shape[1]] = m
        for q0 in (.0, .50, 1.50): s.H = np.where(np.abs(s.X - q0 - .025) < .028, .075, s.H)
        for h in range(5):
            if h % 2 == 0: s.lotus(1.01, .72 + h * 1.215, .43, .085, .015, 14); continue
            b = bird(); m = zoom(b.H, 1.02 / b.w * b.r / s.r, order=1); a0, c0 = int((.72 + h * 1.215 - .45) / s.r), int((1.01 - .51) / s.r); m = m[:, :s.nx - c0]; q = s.H[a0:a0 + m.shape[0], c0:c0 + m.shape[1]]; q[:] = np.maximum(q, m * .42)
        for h in range(6): z0 = .10 + h * 1.215; s.H = np.where((np.abs(s.Z - z0) < .035) & (s.X > .55) & (s.X < 1.5), .07, s.H)
        s.H[:3] = s.H[-3:] = 0; s.mesh('jamb', lambda X, Z, H, sy=sy: np.stack([FRONT - .03 - H, sy * (WIDE + .02 + X), Z + .95], -1), mats[12], '#c3a880')
    # lintel: lotus band, elephants that walk towards the middle, creeper, cornice, battlement
    for SG in (0, 1):
      half = Relief(TIN, 2.25, .0105)
      for q in range(12): half.lotus(.24 + q * .425, .22, .185, .06, .012, 10)
      half.H = np.where(np.abs(half.Z - .44) < .022, .085, half.H)
      for q in range(3): half.elephant(.86 + q * 1.36, .50, .90 + .03 * (q % 2), .17, .0, kind=q + SG)
      for q in ():  half.puff(half.path([(.42 + q * 1.47, .5), (.45 + q * 1.47, .95), (.40 + q * 1.47, 1.25)], [.022, .016, .012]), .04, .02); half.lotus(.40 + q * 1.47, 1.30, .10, .06, 0., 7)
      half.H = np.where(np.abs(half.Z - 1.535) < .022, .085, half.H); v = Relief(TIN, .58, .0105); v.vine(.055, .01, wave=1.22, seed=5 + SG); k = int(round(1.58 / .0105)); half.H[k:k + v.nz, :v.nx] = v.H; half.beads(2.20, .030, .07, .02); half.H[:2] = half.H[-2:] = 0
      half.lotus(0., .985, .50, .15, .0, 16); sg = 1 - 2 * SG; half.mesh('lintel', lambda X, Z, H, sg=sg: np.stack([FRONT - .10 - H, sg * X, TALL + Z], -1), mats[12], '#c3a880')
    c = plane((FRONT, 0, 0), (0, 1, 0), (-1, 0, 0)); out = lambda d: (lambda S, Z, D: c(S, Z, D + d)); u = TALL + 2.25
    A.courses(-TIN, TIN, u, u + .20, out(.24), (.2, .3), (1.0, 1.7)); A.courses(-TIN, TIN, u + .20, u + .36, out(.34), (.2, .3), (1.0, 1.7))
    band_ = Relief(2 * TIN, .30, .0105); u_ = np.mod(band_.X / .165, 1.) - .5; e_ = band_.Z / .30; w_ = .48 * np.sqrt(np.clip(1 - np.clip((.92 - e_ - .30) / .62, 0, 1) ** 2.4, 0, 1)); m_ = (np.abs(u_) < w_) & (e_ < .92) & (e_ > .04); band_.H = np.where(m_, .055 * (1 - .6 * (u_ / np.maximum(w_, .01)) ** 2) - .015 * np.exp(-(u_ / .06) ** 2), .004); band_.H = np.where(e_ > .90, .06, band_.H); band_.mesh('petals', lambda X, Z, H: np.stack([FRONT - .365 - H, X - TIN, u + .02 + Z], -1), mats[12], '#c3a880')
    for q in range(8): merlon(A, out(.16), (q - 3.5) * 1.22, u + .36)
    A.slab([(FRONT - .1, -TIN, TALL), (FRONT - .1, TIN, TALL), (.55, TIN, TALL), (.55, -TIN, TALL)], [(0, 1, 2, 3)], '#b58a5a'); A.slab([(.55, -TIN, TALL), (.55, TIN, TALL), (.55, TIN, TALL + 2.), (.55, -TIN, TALL + 2.)], [(0, 1, 2, 3)], '#b58a5a'); A.slab([(FRONT, -TIN, u + .3), (FRONT, TIN, u + .3), (DEEP, TIN, u + .3), (DEEP, -TIN, u + .3)], [(0, 1, 2, 3)], '#b58a5a')
    A.slab([(FRONT + .02, -TIN, TALL + 1.9), (FRONT + .02, TIN, TALL + 1.9), (FRONT + .02, TIN, u + .42), (FRONT + .02, -TIN, u + .42)], [(0, 1, 2, 3)], '#8a7355'); A.slab([(FRONT - .36, -TIN, u + .355), (FRONT - .36, TIN, u + .355), (FRONT + .6, TIN, u + .355), (FRONT + .6, -TIN, u + .355)], [(0, 1, 2, 3)], '#a08a6a')          # nothing shines through under the battlement
    for x in np.arange(.8, DEEP, .62): W.beam((x, -WIDE - .5, TALL + .26), (x, WIDE + .5, TALL + .26), .30, .36, ('#4d3524', '#5d3f28', '#54391f')[g.randint(3)], 0)
    for y in np.arange(-WIDE - .4, WIDE + .5, .36): W.beam((.55, y, TALL + .49), (DEEP, y, TALL + .49), .345, .08, ('#4d3524', '#5d3f28', '#6b4a30')[g.randint(3)], 0)
    bk = plane((DEEP, 0, 0), (0, 1, 0), (1, 0, 0)); A.courses(-WIDE, WIDE, TALL, 9.45, bk)
    S, Z = np.meshgrid(np.linspace(-TIN + .1, TIN - .1, 90), np.linspace(-.42, .62, 26), indexing='ij'); q = .044 - .022 * np.exp(-((np.abs(S) - 1.1) / .55) ** 2) * np.clip((.12 - Z) / .2, 0, 1) - .09 * np.clip((np.abs(Z - .10) - .47) / .05, 0, 1) ** 2; A.patch(S, Z, q, np.zeros(S.shape + (3,)) + np.asarray(lin3('#a8977c')), lambda a, b, d: np.stack([b, a, d], -1))          # the threshold, hollow where the wheels go
    for sy in (1, -1): A.courses(.02, TALL, 3.262, 3.32, lambda S, Z, D, sy=sy: np.stack([.17 - .16 * (D < -.045) - D * 0, sy * Z, S], -1), (.2, .3), (.7, 1.1)); A.slab([(.17, sy * 3.262, 0), (.17, sy * 3.262, TALL), (.26, sy * 3.262, TALL), (.26, sy * 3.262, 0)], [(0, 1, 2, 3)], '#a08a6a')
    # marks of the masons: small strokes cut into a few stones
    pool = [f for f in A.faces if f[2] > .7 and 2.2 < f[1] < 8.5 and f[3] > .38]
    for f in [pool[i] for i in g.choice(len(pool), 26, replace=False)][:11]:
        kind = (0, 2, 3)[g.randint(3)]; s0, z0 = f[0] + g.uniform(-.15, .15), f[1]; k = .045; lines = ([((-1, -1), (0, 1)), ((0, 1), (1, -1))], [((-1, -1), (-1, 1)), ((0, -1), (0, 1)), ((1, -1), (1, 1))], [((-1, .6), (0, -.6)), ((0, -.6), (1, .6)), ((-1, 1.1), (0, -.1)), ((0, -.1), (1, 1.1))], [((-.5 * math.cos(a) * 2, math.sin(a)), (-.5 * math.cos(a + .52) * 2, math.sin(a + .52))) for a in np.arange(0, 6.2, .5236)], [((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((1, 1), (1, -1))])[kind]
        for a, b in lines:
            a, b = np.array(a) * k, np.array(b) * k; d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0])) * .006; Q = np.array([a - n, a + n, b + n, b - n]); A.slab(f[4](s0 + Q[:, 0], z0 + Q[:, 1], np.full(4, .016)), [(0, 1, 2, 3)], '#5a4128')
    A.mesh('wall', mats[9])
    # grass in the joints and along the foot
    V, F, C = [], [], []
    for s_, z, put in A.tufts + [(g.uniform(TIN, 14), g.uniform(-.02, .05), plane((TOWER, 0, 0), (0, sg, 0), (-1, 0, 0), .035, T0, foot)) for sg in (1, -1) for _ in range(230)]:
        for _ in range(g.randint(4, 12)):
            a = put(np.array(s_ + g.uniform(-.09, .09)), np.array(z), np.array(.0)); l = g.uniform(.06, .20) * (1.5 if z < .1 else 1.); d = put(np.array(s_ + g.uniform(-.5, .5)), np.array(z), np.array(.55)) - a; d = d / np.linalg.norm(d) + V3(0, 0, g.uniform(.3, 1.6)); d /= np.linalg.norm(d); sd = np.cross(d, (0, 0, 1)); sd = sd / (np.linalg.norm(sd) + 1e-6) * .0035; b = a + d * l * .6; e = a + d * l + V3(0, 0, -.35 * l); q = len(V); V += [a - sd, a + sd, b + sd * .8, b - sd * .8, e + sd * .1, e - sd * .1]; F += [(q, q + 1, q + 2, q + 3), (q + 3, q + 2, q + 4, q + 5)]; C += [np.asarray(lin3(('#6d7a3a', '#8a8446', '#59682f', '#a39352')[g.randint(4)]))] * 6
    n = Mat('blade6'); c_ = n.col('c'); n.set(Base_Color=c_, Roughness=.7); flat_mesh('joints', np.array(V), np.array(F), n.m, {}, dict(c=np.array(C)), smooth=False)


# ------------------------------------------------------------------ the leaves
_bird = []
def bird():
    if not _bird: _bird.append(peacock())
    return _bird[0]
SIGN = (4.00, 1.80)          # height of the middle of the round sign, its half breadth


BARE = True          # the golden elephant brings its own rays: no petals of ours, and no studs beneath it (0.58 of the breadth from the middle)
def mount(res=.008):
    """The bronze ring for the sign: a wreath of lotus petals and beads; inside a plain shield until the elephant hangs there."""
    R_ = 2.22; s = Relief(2 * R_, 2 * R_, res); dx, dz = s.X - R_, s.Z - R_; q = np.hypot(dx, dz); an = np.arctan2(dz, dx); n = 52
    for off, r0, r1, top in () if BARE else ((.5, 1.78, 2.09, .055), (0., 1.78, 2.03, .085)):
        u = np.mod(an * n / 2 / math.pi + off, 1.) - .5; e = np.clip((q - r0) / (r1 - r0), 0, 1); w = .47 * np.sqrt(np.maximum(0, 1 - np.clip((e - .45) / .55, 0, 1) ** 2)); m = (q > r0) & (q < r1) & (np.abs(u) < w); v = np.abs(u) / np.maximum(w, 1e-3); s.H = np.where(m, top * (1 - .5 * v ** 2) - .015 * np.exp(-(u / .05) ** 2), s.H); s.T = np.where(m & (v > .70), 1, s.T)
    ring = lambda a, b, h: np.where((q > a) & (q < b), h * np.sqrt(np.maximum(0, 1 - ((q - (a + b) / 2) / ((b - a) / 2)) ** 2 * .8)), 0)
    h = np.maximum(ring(1.70, 1.82, .13), ring(1.655, 1.695, .10)); s.H = np.where(h > 0, h, s.H); s.T = np.where(h > 0, 1, s.T); k = 150; u = (np.mod(an * k / 2 / math.pi, 1.) - .5) * 2 * math.pi * 1.76 / k; d = np.hypot(u, q - 1.76) / .030; s.H = np.where(d < 1, .125 + .030 * np.sqrt(np.maximum(0, 1 - d * d)), s.H)
    m = q < 1.66; s.H = np.where(m & (s.H < .05), .050 + .02 * np.sqrt(np.maximum(0, 1 - (q / 1.66) ** 2)), s.H); return s


HALVES = {}          # the golden elephant: (leaf, shut) -> object; the shut pair is perfectly closed, the other has its cut leaning back so that the halves pass each other
def sign(sy, mats):
    """Half of the golden elephant (emblem.py and emblem.npz of the cloud, EMBLEM.md), set into the wood of its leaf."""
    import bpy, emblem
    from mathutils import Matrix
    if not HALVES:
        first = None
        for shut in (True, False):
            pair = emblem.build(diameter=3.6, bevel=0. if shut else WIDE)
            if first is None: first = [m for m in pair[0].data.materials]
            else:          # one set of materials and maps is enough
                spare = [m for m in pair[0].data.materials]; [o.data.materials.__setitem__(k, m) for o in pair for k, m in enumerate(first)]; [bpy.data.materials.remove(m) for m in spare]
            for side_, o in zip((1, -1), pair): o.data.transform(Matrix.Translation((side_ * (WIDE - .002), -.055, SIGN[0]))); HALVES[side_, shut] = o
    return [HALVES[sy, True], HALVES[sy, False]]


class Swap:
    """Shows the closed pair of the sign as long as the gate is shut."""
    def __init__(s, angle): s.angle = angle
    def to(s, f):
        shut = s.angle((f + 1) / 24) < .01
        for (_, k), o in HALVES.items(): o.hide_render = o.hide_viewport = k != shut


def leaf(sy, mats, Works):
    """One leaf in its own room: x from the hinge (0) to the middle (sy * WIDE), the front looks to -y. Returns its meshes."""
    w = Works(3 + sy); g = w.g; W_ = WIDE - .012; X = lambda x: sy * x; dark, mid = ('#2f1b0f', '#382113', '#29170c'), '#3b2314'; T, B = 11, 10; H_ = TALL - .06; out = []
    x = 0.
    while x < W_ - .02: d = min(g.uniform(.30, .42), W_ - x); d = W_ - x if W_ - x - d < .12 else d; w.beam((X(x + d / 2), .02, .05), (X(x + d / 2), .02, H_), d - .006, .14, dark[g.randint(3)], T, up=(0, 1, 0)); x += d
    w.beam((X(W_ / 2), .13, .05), (X(W_ / 2), .13, H_), W_, .08, dark[0], T, up=(0, 1, 0))
    w.beam((X(-.075), .03, .05), (X(-.075), .03, H_), .14, .15, dark[1], T, up=(0, 1, 0))          # the turning post: no light leaks past the hinges
    def frame(a, b, wide, y=-.095, th=.09): w.beam((X(a[0]), y, a[1]), (X(b[0]), y, b[1]), *((wide, th) if a[0] == b[0] else (th, wide)), mid, T, up=(0, 1, 0) if a[0] == b[0] else (0, 0, 1))
    ROWS = (.05, 1.62, 6.42, H_)
    frame((.17, .05), (.17, H_), .30); [frame((W_ - .14, a), (W_ - .14, b), .30) for a, b in ((.05, 2.16), (6.12, H_))]          # the middle post leaves room for the elephant
    for z in (.20, 1.72, 6.32, H_ - .15): frame((.0, z), (W_, z), .28, -.10)
    # bronze bands with bosses over the rails, straps at the hinges
    for z in (.20, 1.72, 6.32, H_ - .15):
        w.beam((X(0.), -.152, z), (X(W_), -.152, z), .016, .17, '#7a4c2a', B); [w.beam((X(0.), -.160, z + e), (X(W_), -.160, z + e), .020, .018, '#b27c42', B) for e in (-.08, .08)]
        for q in np.linspace(.17, W_ - .14, 9): w.post((X(q), -.155, z), (X(q), -.24, z), 1, 1, '#a9713c', B, 14, [(0, .068), (.12, .068), (.22, .055), (.55, .048), (.85, .028), (1., .002)])
    for z in (.62, 2.75, 5.3, 6.75): w.post((X(-.10), .02, z - .19), (X(-.10), .02, z + .19), .125, .125, '#875630', B, 16, [(0, .10), (.04, .135), (.12, .135), (.16, .115), (.84, .115), (.88, .135), (.96, .135), (1., .10), (1.002, .001)])
    # forged spikes: one row under the peacock's field, one above, and up the hinge side
    P = [(.17, z) for z in np.arange(2.18, 6.1, .52)] + [(q, 6.68) for q in np.linspace(.45, W_ - .42, 6)] + [(q, 1.36) for q in ()]
    for q, z in P: e = g.uniform(-.012, .012, 2); w.post((X(q), -.13, z), (X(q + e[0]), -.47, z + e[1]), 1, 1, '#333333', 5, 12, [(0, .098), (.03, .098), (.05, .075), (.09, .070), (.12, .046), (.18, .050), (.24, .040), (.70, .022), (1., .002)])
    # ring handle on a lotus plate
    p = V3(X(W_ - .52), -.165, 1.72); out_ = Relief(.52, .52, .009); out_.lotus(.26, .26, .255, .05, .01, 12); out.append(out_.mesh('plate', lambda A, Z, H: np.stack([p[0] - .26 + A, p[1] - H, p[2] - .26 + Z], -1), mats[B], '#9a6a34', only=True, tint=bronze_tint)); a = np.linspace(0, 2 * math.pi, 29); R_ = [p + [.235 * math.sin(q), -.095 - .02 * math.cos(q), -.235 + .235 * math.cos(q)] for q in a]; [w.post(u, v, (.036 + .012 * abs(math.sin(i * math.pi / 28))), (.036 + .012 * abs(math.sin(i * math.pi / 28))), '#e0a452', B, 12) for i, (u, v) in enumerate(zip(R_, R_[1:]))]; w.post(p + [0, -.03, .0], p + [0, -.16, .0], .06, .045, '#b27a42', B, 12)
    # carved panels below: elephants; above: creeper
    s = Relief(W_ - .62, 1.18, .0095); s.band(-1, 9, .006); s.H = np.where((s.X < .05) | (s.X > s.w - .05) | (s.Z < .05) | (s.Z > s.h - .05), .055, s.H); s.elephant(.42, .13, .86, .12, .0, flip=sy > 0, kind=1 if sy > 0 else 3); [s.lotus(q, .60, .27, .06, .0, 12) for q in ((2.24,) if s.w > 2.5 else ())]; s.H = np.maximum(s.H, 0); out.append(s.mesh('panel', lambda A, Z, H: np.stack([X(.33) + sy * A if sy > 0 else -(W_ - .30) + A, -.055 - H, .37 + Z], -1), mats[T], '#4a2d1a', .5))
    s = Relief(W_ - .62, .46, .0095); s.vine(.05, .008, wave=.92, seed=8); out.append(s.mesh('panel', lambda A, Z, H: np.stack([X(.33) + A if sy > 0 else -(W_ - .30) + A, -.055 - H, 6.47 + Z - .02], -1), mats[T], '#4a2d1a', .5)) if 0 else None
    # quiet diaper of small lotus studs behind the sign
    for i, zz in enumerate(np.arange(2.06, 6.12, .33)):
        for q in np.arange(.50 + .165 * (i % 2), W_ - .10, .33): (BARE and math.hypot(q - W_, zz - SIGN[0]) < 2.08) or w.post((X(q), -.05, zz), (X(q), -.082, zz), 1, 1, '#3d2414', T, 8, [(0, .075), (.5, .070), (.8, .045), (1., .002)])
    # half of the ring with the sign: the line between the leaves cuts it exactly in the middle
    out += sign(sy, mats)
    [w.beam((X(W_ - .03), -.115, a), (X(W_ - .03), -.115, b), .06, .05, '#875630', B, up=(0, 1, 0)) for a, b in ((.05, 2.16), (6.12, H_))]          # the bronze edge where the leaves meet
    if sy > 0: w.beam((X(W_ + .004), .10, 1.86), (X(W_ + .004), .10, 6.2), .075, .05, dark[1], T, up=(0, 1, 0))          # a lath behind the gap: no scratch of light through the elephant
    out.append(w.mesh('leaf', mats)); return out


# ------------------------------------------------------------------ the ground
def tracks(X, Y):
    """Height and wetness of the street: swept sand, two carts' ruts, prints of oxen and one elephant, the arcs the leaves have dragged."""
    g = np.random.RandomState(21); P = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); H = .022 * waves(P, 1, 6.).reshape(X.shape) + .008 * waves(P, 2, 1.3).reshape(X.shape) + .0035 * waves(P, 3, .35).reshape(X.shape); D = np.zeros(X.shape); H += -.05 * np.clip(np.abs(Y) - 5.2, 0, 1)
    for k, (y0, a, f, dep) in enumerate(((.95, .30, .11, .021), (-1.15, .38, .085, .024), (-.25, .45, .06, .012))):
        mid = y0 * np.clip(1 - np.exp(-np.maximum(X + 4, 0) / 9), .55, 1) + a * np.sin(f * X + k * 2.1)
        for e in (-.70, .70): v = waves(P, 30 + k, 2.2).reshape(X.shape); d = Y - mid - e + .035 * waves(P, 40 + k, 1.6).reshape(X.shape); w = .055; dep_ = dep; dep = dep_ * np.clip(.62 + .75 * v, .10, 1.25) * (.12 + .60 * np.clip((X - 5.) / 5., 0, 1)); H += -dep * np.exp(-(d / w) ** 2) + .38 * dep * (np.exp(-((d - .12) / .05) ** 2) + np.exp(-((d + .12) / .05) ** 2)); D = np.maximum(D, .24 * np.exp(-(d / .035) ** 2) * dep / dep_); dep = dep_
    def stamp(x, y, r, dep, split=False, a=0.):
        i = np.abs(X[:, 0] - x) < r * 2.2; j = np.abs(Y[0] - y) < r * 2.2
        if not i.any() or not j.any(): return
        q = np.ix_(i, j); dx, dy = X[q] - x, Y[q] - y; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); e = np.hypot(u, v * (1.15 if split else 1.)) / r; h = -dep / (1 + np.exp((e - .92) * 14)) + .35 * dep * np.exp(-((e - 1.18) / .16) ** 2)
        if split: h += .8 * dep * np.exp(-(v / (.13 * r)) ** 2) * (e < 1)
        H[q] += h; D[q] = np.maximum(D[q], .035 * (e < 1))
    for t in range(3):          # oxen before the carts
        y0 = (.95, -1.15, -.25)[t]; n = 95
        for i in range(n):
            if g.rand() < .62: continue
            x = -17 + i * .68 + g.uniform(-.1, .1); y = y0 * min(1, max(.55, 1 - math.exp(-max(x + 4, 0) / 9))) + (.30, .38, .45)[t] * math.sin((.11, .085, .06)[t] * x + t * 2.1); [stamp(x + g.uniform(-.12, .12), y + e + g.uniform(-.07, .07), .052, .006, True, g.uniform(-.25, .25)) for e in (-.22, .20)]
    for i in range(34): x = -16 + i * 1.02; stamp(x, 2.35 - .5 * math.exp(-max(x + 3, 0) / 8.) * 0 - .9 * math.exp(-((x - 2) / 7.) ** 2) + (.24 if i % 2 else -.24), .20, .008, False)          # the elephant that went out last evening
    for sy in (1, -1):          # what the leaves have scraped in many years
        q = np.hypot(X - .42, Y - sy * WIDE); m = (X > .40) & (np.abs(Y) < WIDE + .05)
        for rr, dep in ((3.24, .020), (3.12, .012), (2.86, .008), (2.2, .006)): H -= np.where(m, dep * np.exp(-((q - rr) / .035) ** 2), 0); H += np.where(m, .4 * dep * np.exp(-((q - rr - .08) / .04) ** 2), 0)
    H -= .03 * np.exp(-((X - .10) / .75) ** 2) * (np.abs(Y) < 5); k_ = np.clip((X - .2) / .3, 0, 1) * np.clip((4.6 - X) / 1.2, 0, 1); H = H * (1 - .85 * k_) + .022 * k_
    q = np.minimum(np.hypot((X - 15.2) / 1.05, (Y + 2.9) / .55), np.hypot((X + 7.3) / .62, (Y - 2.1) / .95)) + .22 * waves(P, 9, .9).reshape(X.shape); H = np.where(q < 1, np.minimum(H, H - .02 * (1 - q)), H); D = np.maximum(D, np.clip(1.7 - q, 0, 1)); return H, np.clip(D, 0, 1), q


def ground():
    """The street from before the gate to 48 m behind it, in points 4 cm apart, with pebbles, straw and the water of a spilled jar."""
    g = np.random.RandomState(5); x, y = np.arange(-21, 48, .045), np.arange(-7.6, 7.61, .045); X, Y = np.meshgrid(x, y, indexing='ij'); H, D, pud = tracks(X, Y); pud = np.where(X > 5, 9., pud)
    for px, py, a, b, turn_ in ():          # puddles (x, y, half length, half breadth, turn): tried twice, both times they looked like holes in the ground, so none
        dx, dy = X - px, Y - py; u, v = dx * math.cos(turn_) + dy * math.sin(turn_), dy * math.cos(turn_) - dx * math.sin(turn_); an = np.arctan2(v / b, u / a); q = np.hypot(u / a, v / b) * (1 + .13 * np.sin(2 * an + px) + .09 * np.sin(3 * an + 1.7 * px) + .04 * np.sin(7 * an)); w = 1 - np.clip((q - 1.15) / .8, 0, 1); w = w * w * (3 - 2 * w); H = H * (1 - w) + w * .034 * (q - 1); pud = np.minimum(pud, q); D = np.maximum(D, .30 * np.clip(1.5 - q, 0, .5) * 2)
    fade = np.clip((48 - X) / 4, 0, 1); H = H * fade + .012
    n = Mat('ground6'); c, d = n.col('c'), n.attr('d', 'Fac') if 0 else None; p = n.node('NewGeometry', out=0); a, b, f = n.noise(p, .45, 5, .6), n.noise(p, 9., 6, .7), n.noise(p, 70., 3, .6); arcs = n.noise(n.v('ADD', n.v('MULTIPLY', p, (7., 16., 1.)), n.v('SCALE', n.noise(p, .5, 2, out=1), 14.)), 1., 3, .6)
    base = n.v('SCALE', c, n.f('MULTIPLY', n.f('MULTIPLY', n.map(a, .3, .7, .82, 1.16), n.map(b, .3, .7, .82, 1.14)), n.map(f, .3, .7, .88, 1.10))); n.set(Base_Color=base, Roughness=.95, Specular_IOR_Level=.25, Normal=n.bump(n.f('ADD', n.f('ADD', n.f('MULTIPLY', b, 1.), n.f('MULTIPLY', f, .35)), n.f('MULTIPLY', arcs, .22)), .022))
    dry, wet = np.asarray(lin3('#a07c58')), np.asarray(lin3('#5a432e')); C = dry * (1 - D[..., None]) + wet * D[..., None]; C *= (1 + 5. * np.clip(H - blur(H, 6), -.03, .03))[..., None]
    flat_mesh('ground', np.stack([X, Y, H], -1).reshape(-1, 3), OC.grid_faces(len(x), len(y)), n.m, {}, dict(c=C.reshape(-1, 3)))
    n = Mat('water6'); n.set(Base_Color='#3a2c1e', Roughness=.04, Specular_IOR_Level=.6); lev, lv2 = [H[(pud < 1) & (pud > .85) & m_].mean() - .003 if ((pud < 1) & (pud > .85) & m_).any() else 0. for m_ in (X > 5, X < 5)]; X2, Y2 = X[::2, ::2], Y[::2, ::2]; F_ = np.asarray(OC.grid_faces(*X2.shape)); F_ = F_[(pud[::2, ::2].ravel()[F_] < 1.12).all(1)]; flat_mesh('puddle', np.stack([X2, Y2, np.where(X2 > 5, lev, lv2)], -1).reshape(-1, 3), F_, n.m, smooth=False)
    hz = lambda u, v: H[np.clip(((u + 21) / .045).astype(int), 0, len(x) - 1), np.clip(((v + 7.6) / .045).astype(int), 0, len(y) - 1)]
    m = 2600; u = -17 + 58 * g.rand(m) ** 1.25; v = g.uniform(-1, 1, m); v = np.sign(v) * np.abs(v) ** .6 * 5.8; r = .006 + .022 * g.rand(m) ** 4; ico = np.array([(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) for b in (-.9, 0., .9) for a in np.arange(6) * math.pi / 3]); V = (ico[None] * (r[:, None, None] * g.uniform(.6, 1.25, (m, 1, 3)))) * [1, 1, .7] + np.stack([u, v, hz(u, v) + r * .25], -1)[:, None]; q = np.arange(6); f0 = np.concatenate([np.stack([k * 6 + q, k * 6 + (q + 1) % 6, k * 6 + 6 + (q + 1) % 6, k * 6 + 6 + q], 1) for k in (0, 1)] + [[(12, 13, 14, 15), (12, 15, 16, 17)]])
    n = Mat('pebble6'); c = n.col('c'); n.set(Base_Color=c, Roughness=.85); col = np.array([lin3(c) for c in ('#9a8468', '#8a6f52', '#a89478', '#7a6450')])[g.randint(4, size=m)] * g.uniform(.7, 1.15, (m, 1)); flat_mesh('pebbles', V.reshape(-1, 3), (f0[None] + (np.arange(m) * 18)[:, None, None]).reshape(-1, 4), n.m, {}, dict(c=np.repeat(col, 18, 0)))
    m = 2400; u = 2 + 42 * g.rand(m); v = np.sign(g.uniform(-1, 1, m)) * (2.0 + 3.6 * g.rand(m) ** .5); a = g.uniform(0, math.pi, m); l = g.uniform(.03, .13, m); d = np.stack([np.cos(a), np.sin(a), g.uniform(-.1, .1, m)], -1) * l[:, None]; s_ = np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * .0022; o = np.stack([u, v, hz(u, v) + .006], -1); V = np.stack([o - d - s_, o - d + s_, o + d + s_, o + d - s_], 1).reshape(-1, 3); n = Mat('straw6'); c = n.col('c'); n.set(Base_Color=c, Roughness=.7); flat_mesh('straw', V, np.arange(4 * m).reshape(m, 4), n.m, {}, dict(c=np.repeat(np.array([lin3(c) for c in ('#d8bd7a', '#c2a35e', '#e0cb94')])[g.randint(3, size=m)], 4, 0)), smooth=False)
    m = 420; u = np.r_[g.uniform(-16, 40, 260), g.uniform(-13, -1.5, 160)]; v = np.r_[np.sign(g.uniform(-1, 1, 260)) * g.uniform(2.2, 6, 260), np.sign(g.uniform(-1, 1, 160)) * g.uniform(3., 7.2, 160)]; a = g.uniform(0, 6.28, m); l = g.uniform(.03, .065, m); o = np.stack([u, v, hz(u, v) + .008], -1); d = np.stack([np.cos(a), np.sin(a), 0 * a], -1); e = np.stack([-np.sin(a), np.cos(a), 0 * a], -1); up = g.uniform(.0, .025, (m, 1)) * V3(0, 0, 1)[None]; l = l[:, None]; V = np.stack([o - d * l, o - d * .2 * l + e * .42 * l + up, o + d * l + up * .5, o - d * .2 * l - e * .42 * l + up * .6], 1).reshape(-1, 3); n = Mat('leaf6'); c = n.col('c'); n.set(Base_Color=c, Roughness=.6); flat_mesh('leaves', V, np.arange(4 * m).reshape(m, 4), n.m, {}, dict(c=np.repeat(np.array([lin3(c) for c in ('#8a5a2a', '#a37a35', '#6b6a30', '#7a4424')])[g.randint(4, size=m)], 4, 0)), smooth=False)          # fallen leaves of the neem


def more(mats): return list(mats) + [stone(), bronze(), teak(), fine_stone()]


# ------------------------------------------------------------------ two fire bowls
FIRE = [(-3.25, 5.65), (-3.25, -5.65)]
def fires(mats, Works):
    """A bronze bowl on a carved stone stand on each side of the gate. The flames only lean slowly: nothing flickers. Returns something with .to(frame)."""
    import bpy
    w = Works(41); g = w.g; L = []
    for x, y in FIRE:
        w.post((x, y, -.1), (x, y, .9), 1, 1, '#b89d76', 12, 72, [(0, .43), (.13, .43), (.15, .40), (.17, .37), (.20, .385), (.23, .37), (.27, .27), (.33, .215), (.45, .195), (.60, .195), (.66, .215), (.68, .235), (.70, .215), (.75, .27), (.80, .335), (.85, .365), (.97, .37), (1., .355), (1.001, .01)]); [w.post((x + .37 * math.cos(a), y + .37 * math.sin(a), .70), (x + .355 * math.cos(a), y + .355 * math.sin(a), .85), 1, 1, '#c0a57e', 12, 8, [(0, .01), (.2, .035), (.6, .055), (1., .03)]) for a in np.arange(18) * math.pi / 9]
        w.post((x, y, .88), (x, y, 1.42), 1, 1, '#8a5a30', 10, 72, [(0, .15), (.10, .20), (.18, .16), (.35, .30), (.62, .47), (.86, .55), (.94, .585), (1., .575), (.97, .52), (.80, .46), (.72, .01)])
        for k in range(22): a = k * 2 * math.pi / 22; w.post((x + .53 * math.cos(a), y + .53 * math.sin(a), 1.30), (x + .60 * math.cos(a), y + .60 * math.sin(a), 1.30), .032, .018, '#e0a452', 10, 8)
        for k in range(9): a = k * 2.4 + g.uniform(-.3, .3); b_ = V3(math.cos(a), math.sin(a), 0); p = V3(x, y, 0) + b_ * .40 + [0, 0, 1.40]; e = V3(x, y, 0) - b_ * g.uniform(.0, .10) + [0, 0, 1.58 + g.uniform(-.05, .08)]; rr = g.uniform(.042, .060); w.post(p, e, 1, 1, ('#3a2617', '#2a1a10', '#4a3220')[k % 3], 0, 9, [(0, .01), (.0, rr), (.5, rr * 1.06), (1., rr * .9), (1.001, .01)])
        l = bpy.data.lights.new('fire', 'POINT'); L.append((l, None)); l.energy = 400 * float(__import__('os').environ.get('FIRE', 1.)); l.color = (1., .50, .17); l.shadow_soft_size = .34; o = bpy.data.objects.new('fire', l); bpy.context.scene.collection.objects.link(o); o.location = (x - .30, y * .965, 2.12); o.visible_camera = False
    w.mesh('bowls', mats); n = Mat('flame6'); h = n.attr('h', False); lw = n.node('LayerWeight', .35, out=1); em = n.node('Emission', n.mix(n.map(n.f('ADD', lw, n.f('MULTIPLY', h, .55)), .02, .62), (1., .62, .085), (1., .30, .004)), n.f('MULTIPLY', n.map(h, .0, .9, 1.9, .85), n.map(lw, .1, .7, 1.25, .7))); tr = n.node('BsdfTransparent'); x_ = n.N.new('ShaderNodeMixShader'); n.L.new(n.f('MULTIPLY', n.f('POWER', n.f('SUBTRACT', 1., lw), .50), n.f('MULTIPLY', n.map(h, .50, 1., .97, 0.), n.map(h, .0, .10, .2, 1.))), x_.inputs[0]); n.L.new(tr, x_.inputs[1]); n.L.new(em, x_.inputs[2]); n.L.new(x_.outputs[0], n.o.inputs[0])
    T = [(x + g.uniform(-.24, .24), y + g.uniform(-.24, .24), g.uniform(.45, 1.0) * (1 - .35 * (k > 8)), g.uniform(.055, .12), g.uniform(0, 6.28), g.uniform(.7, 1.15)) for x, y in FIRE for k in range(15)]; nz, na = 15, 12; v = np.linspace(0, 1, nz); a = np.arange(na) * 2 * math.pi / na; r_ = np.sqrt(np.clip(v * 3.2, 0, 1)) * (1 - v) ** .75 * 1.25
    def at(t):
        P = []
        for x, y, H_, R_, p, f in T: s_ = 1 + .10 * math.sin(f * 2.2 * t + p); lx, ly = .16 * v ** 1.6 * np.sin(f * 2.6 * t + p - 2.4 * v), .16 * v ** 1.6 * np.sin(f * 2.1 * t + 2 * p - 2.1 * v); P.append(np.stack([x + (lx * H_)[:, None] * 1.6 + R_ * r_[:, None] * np.cos(a), y + (ly * H_)[:, None] * 1.6 + R_ * r_[:, None] * np.sin(a), np.repeat((1.36 + v * H_ * s_)[:, None], na, 1)], -1))
        return np.concatenate([q.reshape(-1, 3) for q in P])
    i, j = np.meshgrid(np.arange(nz - 1), np.arange(na), indexing='ij'); q = (j + 1) % na; F = np.stack([i * na + j, i * na + q, (i + 1) * na + q, (i + 1) * na + j], -1).reshape(-1, 4); o = flat_mesh('flames', at(0), np.concatenate([F + k * nz * na for k in range(len(T))]), n.m, dict(h=np.tile(np.repeat(v, na), len(T)))); o.visible_shadow = False; m = Mover(o)
    n = Mat('spark6'); n.L.new(n.node('Emission', (1., .42, .04), 7.), n.o.inputs[0]); K = [(x, y, g.uniform(0, 1), g.uniform(.45, .8), g.uniform(-.25, .25), g.uniform(-.25, .25), g.uniform(0, 6.28), g.uniform(.005, .010)) for x, y in FIRE for _ in range(9)]; T4 = np.array([(1, 0, -.7), (-1, 0, -.7), (0, 1, .7), (0, -1, .7)], float)
    def sparks(t):          # a few, slow, each fades in and out by its size
        P = []
        for x, y, p, v, a, b, q, r in K: u = (p + v * t) % 1.; P.append(np.array((x + a * (.4 + u) + .07 * math.sin(5 * u + q), y + b * (.4 + u) + .07 * math.cos(4 * u + q), 1.75 + 1.5 * u)) + T4 * r * math.sin(math.pi * u))
        return np.concatenate(P)
    o2 = flat_mesh('sparks', sparks(0), np.concatenate([np.array([(0, 1, 2, 2), (0, 1, 3, 3), (0, 2, 3, 3), (1, 2, 3, 3)])[:, [0, 1, 2]] + 4 * k for k in range(len(K))]), n.m, smooth=False); o2.visible_shadow = o2.visible_diffuse = False; m2 = Mover(o2)
    class Fire:
        def to(s, f):          # by day the fire counts less
            m.to(at(f / 24), at((f + 1) / 24)); m2.to(sparks(f / 24), sparks(f / 24 + .012))
            for l, _ in L: l.energy = 400 * float(__import__('os').environ.get('FIRE', 1.)) * (.55 + .45 * ease(f / 24, -.4, 1.2)) * (1 - .55 * ease(f / 24, 1.4, 2.8))
    return Fire()


def lamps(street):
    """Small clay lamps that still burn by some doors: a little warm light on the shady walls of the street."""
    import bpy
    for k, (x, sy) in enumerate(((13.5, 1), (19., -1), (26., 1), (33., -1), (42., 1), (51., -1), (62., 1), (74., -1))):
        l = bpy.data.lights.new('lamp', 'POINT'); l.energy = 15.; l.color = (1., .62, .32); l.shadow_soft_size = .12; o = bpy.data.objects.new('lamp', l); bpy.context.scene.collection.objects.link(o); o.location = (x, sy * (street + .9), 2.35); o.visible_camera = False
