"""Step 4 of the fall of the great hall: makes the pictures that shot8.js lays over the land, 2 points to a map pixel, in the colours of the owner.

    python finish.py <the game> <work folder> <drawn folder> <out folder> [every]

What has not moved yet is taken from the game's own picture of the hall, so that there is no jump. On top: the crack that runs up, the hangings that go with their wall, and the brick
dust, which rises only where and when something has struck (blows.txt) and stands behind what is nearer to the eye."""
import sys, os, json, pickle, glob
GAME, WORK, SRC, OUT = [os.path.abspath(a) for a in sys.argv[1:5]]; EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 1; PART = [int(x) for x in os.environ.get('PART', '0/1').split('/')]
sys.path.insert(0, GAME + '/tools/blender'); sys.argv = ['x', OUT, 'fall8']; os.environ['DENS'] = '2'
import numpy as np; from PIL import Image; from scipy import ndimage as ND
import core
TEAMRGB = np.array([int(os.environ.get('TEAMCOLOUR', '2f6fb5')[i:i + 2], 16) for i in (0, 2, 4)], float)
AX, AY, PPU = 520, 500, 45.2548 * 2; RI, UPV, VI = np.array([.7071, .7071, 0]), np.array([-.35355, .35355, .86603]), np.array([-.61237, .61237, -.5])
px = lambda p: np.stack([AX + p @ RI * PPU, AY - p @ UPV * PPU], -1); dep = lambda p: 60 + p @ VI
D = pickle.load(open(WORK + '/pieces.pkl', 'rb')); N = len(D['V']); M = np.fromfile(WORK + '/moves.bin', np.float32).reshape(-1, N, 7); CEN = (D['lo'] + D['hi']) / 2
load = lambda k: np.load('%s/%04d.npz' % (SRC, k)); q0 = load(0); rgb0, z0 = q0['rgb'].astype(float), q0['z'].astype(float); H, W = z0.shape
m = json.load(open(GAME + '/assets/sprites/manifest.json'))
def lay(e): im = Image.new('RGBA', (W, H)); im.paste(Image.open(GAME + '/assets/sprites/' + e['file']).convert('RGBA'), (AX - e['ax'], AY - e['ay'])); return np.array(im)
GAMEPIC, CLOTH = lay(m['buildings']['sabha_a4']), lay(m['cloths']['sabha_a4'])


def dye(a):      # as js/sprites.js does it
    a = a.astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = np.maximum(r, b); t = (a[..., 3] >= 8) & (mx >= 24) & (g <= mx * .62) & (abs(r - b) <= mx * .45); L = np.minimum(1, mx / 255 * 1.12)[..., None]; gr = (g / np.maximum(mx, 1))[..., None]; a[..., :3] = np.where(t[..., None], (TEAMRGB * (1 - gr) + 255 * gr) * L, a[..., :3]); return a


def rot(T): w, x, y, z = T[3:]; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def ride(k, n, p): return rot(M[k, n]) @ (p - CEN[n]) + M[k, n, :3]      # where the point p of piece n is now
def nearest(p): d = np.maximum(0, np.maximum(D['lo'] - p, p - D['hi'])); return int(np.argmin((d ** 2).sum(1) + 1e-3 * ((CEN - p) ** 2).sum(1)))


# the hangings of the game, each on the piece it covers
lab, nlab = ND.label(CLOTH[..., 3] > 0, np.ones((3, 3))); HANG = []
for c in range(1, nlab + 1):
    Y, X = np.where(lab == c); top = Y <= Y.min() + max(2, (Y.max() - Y.min()) * .25); cx, cy = X[top].mean(), Y[top].mean(); z = np.median(z0[Y, X]); z = z if z < 900 else 60
    p = RI * (cx - AX) / PPU + UPV * (AY - cy) / PPU + VI * (z - 60); HANG.append((Y, X, nearest(p), p, z))
# the crack: lines on the gate, the wall of the marble storey and the eave, jagged, each point on its piece
RG = np.random.default_rng(8); CRACK = []
def line(a, b, t0, t1, n=26, j=.035):
    a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, n); P = a + (b - a) * u[:, None]; s = np.cross(b - a, VI); s /= np.linalg.norm(s); off = np.cumsum(RG.normal(0, 1, n)); off -= np.linspace(off[0], off[-1], n); P = P + s * (off * j * .16 + RG.choice([-1, 1], n) * RG.uniform(.2, 1, n) * j * .8)[:, None]
    return [(p, nearest(p), t0 + (t1 - t0) * v, 1 - .55 * v) for p, v in zip(P, u)]
for a in (((.49, -.05, .68), (.43, -.05, 1.45), .00, .07), ((.43, -.05, 1.45), (.27, -.05, 2.02), .06, .11), ((.27, -.05, 2.02), (.02, -.05, 2.50), .10, .16), ((.33, -.05, 1.85), (.52, -.05, 2.30), .09, .14),
          ((.62, .78, 3.14), (.25, .95, 3.20), .15, .21), ((.985, 1.28, 2.20), (.985, 1.22, 3.10), .11, .19), ((1.16, 1.20, 3.10), (.90, 1.34, 3.20), .18, .23), ((1.77, .35, .08), (1.77, .62, .62), .0, .05)): CRACK.append(line(*a))
# ------------------------------------------------------------------ the dust
B = np.loadtxt(WORK + '/blows.txt'); B = B[(B[:, 4] > .006) & (B[:, 3] < np.where(B[:, 0] < .9, .95, 1.6)) & (B[:, 0] > .28)]; w = np.minimum(B[:, 4], .25) ** .8; bins = (B[:, 0] * 12).astype(int); w = w / np.bincount(bins, w)[bins] ** .55;      # every moment has its dust, the great blow the most
ND_ = 760; RD = np.random.default_rng(21); pick = np.sort(RD.choice(len(B), min(ND_, len(B)), replace=False, p=w / w.sum())); E = B[pick]; n = len(E)
DT0 = E[:, 0] + .03 + RD.random(n) * .05; DP = E[:, 1:4] + RD.normal(0, .10, (n, 3)); DP[:, 2] = np.maximum(.05, DP[:, 2]); out = DP[:, :2] - np.array([.2, 1.3]); out /= np.maximum(.35, np.linalg.norm(out, axis=1))[:, None]; J = np.clip(E[:, 4] / .05, .25, 1.6)
DV = np.concatenate([out * (.55 + 1.3 * RD.random((n, 1))) * J[:, None] ** .5, (.30 + .85 * RD.random((n, 1)) ** 2) * J[:, None] ** .4], 1); DS = .16 + .16 * RD.random(n) * J; DA = (.15 + .13 * RD.random(n)) * np.minimum(1.15, .6 + .5 * J); DTx = RD.integers(0, 10, n); DF = RD.random(n) < .5; DC = RD.random(n)
def puff(seed, s=128):
    r = np.random.default_rng(seed); f = lambda k: np.array(Image.fromarray(r.random((k + 3, k + 3)).astype(np.float32)).resize((s, s), Image.BICUBIC)); noise = .5 * f(4) + .3 * f(8) + .2 * f(17); y, x = np.mgrid[-1:1:s * 1j, -1:1:s * 1j]; d = np.sqrt(x * x + y * y); a = np.clip((1.02 - d) * 1.5 + (noise - .5) * 2.0, 0, 1) * np.clip((1 - d) * 4, 0, 1); a = a * a * (3 - 2 * a)
    hgt = ND.gaussian_filter(a * (.5 + noise), 3); gy, gx = np.gradient(hgt); li = np.clip(.52 + (-gx * .5 - gy * .9) * -9 + (noise - .5) * .25, 0, 1); return a.astype(np.float32), li.astype(np.float32)
PUFF = [puff(100 + k) for k in range(10)]; LIT, MIDC, SHADE = np.array([240, 199, 152.]), np.array([211, 153, 112.]), np.array([150, 98, 72.])


def dust(t, z):
    """Seen from behind to the front; half as fine as the picture. Returns colour times cover, and cover."""
    h, w_ = H // 2, W // 2; C, A = np.zeros((h, w_, 3), np.float32), np.zeros((h, w_), np.float32); zz = z[::2, ::2]; age = t - DT0; on = np.where((age > 0) & (age < 1.7))[0]; a = age[on]; dr = (1 - np.exp(-a * 2.3)) / 2.3; P = DP[on] + DV[on] * dr[:, None]; P[:, 2] += .05 * a; Z = dep(P)
    for o in np.argsort(-Z):
        i, s = on[o], DS[on[o]] + .62 * (1 - np.exp(-a[o] * 1.5)); al = DA[i] * min(1, a[o] * 9) * max(0, 1 - a[o] / 1.7) ** 1.1; X = px(P[o]) / 2; r = int(s * PPU / 2); x0, y0 = int(X[0]) - r, int(X[1]) - r
        if r < 2 or x0 < 0 or y0 < 0 or x0 + 2 * r >= w_ or y0 + 2 * r >= h: continue
        ta, tl = PUFF[DTx[i]]; ta, tl = (np.array(Image.fromarray(q[:, ::-1] if DF[i] else q).resize((2 * r, 2 * r), Image.BILINEAR)) for q in (ta, tl)); sl = np.s_[y0:y0 + 2 * r, x0:x0 + 2 * r]; f = ta * al * np.clip((zz[sl] - Z[o]) / .5 + .55, 0, 1); k = tl[..., None]; col = np.where(k > .5, MIDC + (LIT - MIDC) * (k - .5) * 2, SHADE + (MIDC - SHADE) * k * 2) * (.92 + .14 * DC[i]); C[sl] = C[sl] * (1 - f[..., None]) + col * f[..., None]; A[sl] = A[sl] * (1 - f) + f
    up = lambda q: np.array(Image.fromarray(q).resize((W, H), Image.BILINEAR)); e = np.minimum.reduce([np.arange(W)[None] * np.ones((H, 1)), np.arange(W)[::-1][None] * np.ones((H, 1)), np.arange(H)[:, None] * np.ones((1, W)), np.arange(H)[::-1][:, None] * np.ones((1, W))]); e = np.clip(e / 60, 0, 1)
    return np.stack([up(C[..., c]) for c in range(3)], -1) * e[..., None], up(A) * e


# ------------------------------------------------------------------ the pictures
L = [k for k in range(0, 134, EVERY) if os.path.exists('%s/%04d.npz' % (SRC, k))]; PAL = None; smp = []
for k in sorted(set(min(L, key=lambda q: abs(q - w_)) for w_ in (0, 36, 64, 96, 128))): q = load(k); s = q['cov'] >= 128; smp.append((core.crisp(q['rgb'].astype(float), q['cov'] / 255)[0], s))
PAL = core.palette_of(smp, 200); os.makedirs(OUT, exist_ok=True)
for k in L[PART[0]::PART[1]]:
    if os.path.exists('%s/%04d.webp' % (OUT, k)): continue
    q = load(k); t = k / 60; rgb, cov, sh, z = q['rgb'].astype(float), q['cov'] / 255, q['sh'] / 150, q['z'].astype(float); c, s = core.crisp(rgb, cov); im = np.concatenate([np.array(core.sprite(c[y:y + 44], s[y:y + 44], sh[y:y + 44], PAL)) for y in range(0, H, 44)])      # in strips: as a whole it takes 5 GB
    still = (abs(rgb - rgb0).max(-1) < 7) & (abs(z - z0) < .012) & (abs(q['cov'].astype(int) - q0['cov']) < 12) & (abs(q['sh'].astype(int) - q0['sh']) < 14); still = ND.binary_opening(still, iterations=1) if k else np.ones_like(still); im = np.where(still[..., None], GAMEPIC, im)
    for Y, X, n, p, zc in HANG:      # a hanging goes down with its wall
        pn = ride(k, n, p) if k else p; d = np.round(px(pn) - px(p)).astype(int); y, x = Y + d[1], X + d[0]; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W); y, x, Y_, X_ = y[ok], x[ok], Y[ok], X[ok]; turn = np.arccos(np.clip(rot(M[k, n])[2, 2], -1, 1)) if k else 0
        if turn > 1.0 or np.linalg.norm(pn - p) > 1.5: continue
        see = z[y, x] > dep(pn) - .30 if np.linalg.norm(pn - p) > .01 else np.ones(len(y), bool); new, under = CLOTH[Y_[see], X_[see]].astype(float), im[y[see], x[see]].astype(float); f = new[:, 3:] / 255; fa = f + under[:, 3:] / 255 * (1 - f); im[y[see], x[see]] = np.concatenate([(new[:, :3] * f + under[:, :3] * under[:, 3:] / 255 * (1 - f)) / np.maximum(fa, 1e-4), fa * 255], 1)      # with its own soft shadow
    im = dye(im)
    if t > 0:      # the crack
        over = np.zeros((H * 2, W * 2), np.uint8); from PIL import ImageDraw; oi = Image.fromarray(over); dr = ImageDraw.Draw(oi)
        for C in CRACK:
            Q = [(ride(k, n, p), t1, wd) for p, n, t1, wd in C]
            for (a, ta, wa), (b, tb, _), (pa, *_), (pb, *_) in zip(Q, Q[1:], C, C[1:]):
                if tb > t or np.linalg.norm(a - b) > np.linalg.norm(pa - pb) * 1.6 + .01: continue
                c_ = px((a + b) / 2); y, x = int(c_[1]), int(c_[0])
                if not (0 <= y < H and 0 <= x < W) or z[y, x] < dep((a + b) / 2) - .13: continue
                dr.line([tuple(px(a) * 2), tuple(px(b) * 2)], fill=235, width=max(2, int(round((4.2 + 4.5 * min(1, (t - ta) * 5)) * wa))))
        cr = np.array(oi.resize((W, H), Image.BOX)).astype(float)[..., None] / 255; im[..., :3] = im[..., :3] * (1 - cr) + np.array([38, 20, 16]) * cr
    dc, da = dust(t, z); a = im[..., 3:] / 255; da = da[..., None]; A = da + a * (1 - da); col = (dc + im[..., :3] * a * (1 - da)) / np.maximum(A, 1e-4); o = np.concatenate([col, A * 255], -1); o[A[..., 0] < .004] = 0
    Image.fromarray(np.clip(o + .5, 0, 255).astype(np.uint8)).save('%s/%04d.webp' % (OUT, k), quality=90, alpha_quality=95, method=4); print('finished', k, flush=True)
