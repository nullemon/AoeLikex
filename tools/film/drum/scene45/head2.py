"""The head of the commander's elephant for scene4b.py: softer domes with a shallow groove, and an embroidered forehead cloth under the chain of beads. Import it before act and scene4."""
import sys, os, types; _h = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(_h, '..', '..', '..', 'blender'); sys.path.insert(0, BL)
import numpy as np
def elephant():
    """opening_elephant.py with the finer trunk of opening2/act.py and this forehead (its shape is kept in <HERO_TMP>/cast: use a folder of its own)"""
    assert 'opening_elephant' not in sys.modules; f = os.path.join(BL, 'opening_elephant.py'); n = open(f).read()
    for a, b in (('TR = lambda t: .220 * (1 - t) ** 1.25 + .058 + .012 * t', 'TR = lambda t: .222 * (1 - t) ** 1.12 + .044 + .006 * t'), ('D_ -= .012 * crease(step', 'D_ -= .015 * crease(step'), ("egg(M_, (1.64, .138, 2.735), (.240, .168, .215), -8), .085)", "egg(M_, (1.645, .098, 2.715), (.245, .190, .205), -8), .15)"), ("'elephant2_%d.npz'", "'elephant3_%d.npz'")): assert n.count(a) == 1, a; n = n.replace(a, b)
    m = types.ModuleType('opening_elephant'); m.__file__ = f; sys.modules['opening_elephant'] = m; exec(compile(n, f, 'exec'), m.__dict__)
elephant()
def art(path, w=640, h=1000):
    """madder cotton, indigo border between gold lines, a running stem, one great flower"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGB', (w, h), '#7a1c15'); D = ImageDraw.Draw(im); g = np.random.RandomState(3); gold, blue, white, green = '#c9973c', '#1d2c52', '#d9c9a4', '#4c6a3c'
    def flower(x, y, r, c, m, n=8):
        for k in range(n): a = k * 2 * np.pi / n; u, v = x + np.cos(a) * r * .62, y + np.sin(a) * r * .62; D.polygon([(u + r * .42 * np.cos(t) * np.cos(a) - r * .22 * np.sin(t) * np.sin(a), v + r * .42 * np.cos(t) * np.sin(a) + r * .22 * np.sin(t) * np.cos(a)) for t in np.linspace(0, 6.28, 20)], fill=c)
        D.ellipse([x - r * .25, y - r * .25, x + r * .25, y + r * .25], fill=m)
    for a, c in ((0, gold), (16, blue), (92, gold), (104, '#7a1c15')): D.rectangle([a, 0, w - a, h - a], fill=c)
    for y in range(40, h - 60, 74): [flower(x, y, 25, white if (y // 74) % 2 else '#c8743a', gold, 5) for x in (54, w - 54)]
    for x in range(120, w - 90, 74): flower(x, h - 54, 25, white, gold, 5)
    flower(w / 2, 400, 120, gold, white, 10); flower(w / 2, 400, 70, white, '#a63a22', 8); flower(w / 2, 690, 62, gold, white, 8)
    for y, x in [(y, x) for y in range(60, h - 130, 80) for x in range(150, w - 130, 76)]:
        if min(np.hypot(x - w / 2, y - 400) - 130, np.hypot(x - w / 2, y - 690) - 74) > 18: flower(x + (y // 80 % 2) * 20, y, 15, gold, white, 5)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.))).astype(float); a *= (1 + .10 * (g.rand(h // 20, w // 20).repeat(20, 0).repeat(20, 1)[..., None] - .5)) if h % 20 == 0 and w % 20 == 0 else 1; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path); return path
def cloth(T, OF):
    """over the crown, down the brow, its point between the eyes; it goes with the head"""
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; import opening_elephant as EL, opening_cloth as OC
    S = T.bull.S; V = S['V']; hp = EL.hp; c = hp(1.66, 0, 2.40); k = (S['head'] > .4) & (V[:, 2] > 1.9); D = V[k] - c; r = np.linalg.norm(D, axis=1); tr = cKDTree(D / r[:, None]); nu, nv = 90, 61
    u = np.linspace(0, 1, nu); K = np.array([0, .25, .5, .72, .88, 1.]); I = lambda q: np.interp(u, K, q); X, Z, Wd = gaussian_filter(I([1.46, 1.72, 1.92, 2.02, 2.07, 2.10]), 4, mode='nearest'), gaussian_filter(I([2.93, 2.93, 2.78, 2.60, 2.46, 2.36]), 4, mode='nearest'), I([.245, .255, .235, .185, .10, .012]); s = np.linspace(-1, 1, nv); P = np.stack([(X[:, None] - .09 * np.abs(s) ** 2), Wd[:, None] * s, Z[:, None] - .05 * np.abs(s) ** 2 * (1 - u[:, None])], -1)
    Q = np.array([hp(*p) for p in P.reshape(-1, 3)]) - c; Q /= np.linalg.norm(Q, axis=1, keepdims=True); d, i = tr.query(Q, k=10); w = np.exp(-(d / .05) ** 2); R_ = gaussian_filter((r[i] * w).sum(1) / w.sum(1), 0).reshape(nu, nv); R_ = np.maximum(gaussian_filter(R_, 2.2, mode='nearest'), R_ - .002); R_ = R_ + .009 + .004 * np.sin(s * 9 + 2 * u[:, None]) * u[:, None]; P = c + Q * R_.reshape(-1)[:, None]
    f = os.path.join(OF.CAST, 'brow_cloth.png'); os.path.exists(f) or art(f); U, W_ = np.meshgrid(u, s, indexing='ij'); uv = np.stack([.5 + .5 * W_, 1 - U, 0 * U], -1).reshape(-1, 3); F = OC.grid_faces(nu, nv); o = OF.flat_mesh('browcloth', P, F, OF.cloth_mat(f, 300., quilt=0., through='#7a2a18'), dict(at=uv, metre=uv * [.55, .9, 0])); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .006; m.offset = 0
    T.rigid(o, 'head'); return o
