"""Version 6, the pictures.   python film.py <work> one 60,300,... <prefix>  |  part <first> <last> <out.mp4>      (run from the top folder of the repository)
<work> holds: n14/ (nightland.py), ridge/ (ridge.py), map/ (mapfilm.cjs), night6.mp4 (night6.py), let/ (letters.py), steam.png"""
import sys, os, subprocess, numpy as np, cv2; ARG = sys.argv[:]; sys.argv = ['x', 'none']; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, '..'), os.path.join(H_, '../version2')]
import film_v2 as V2; X = V2.X; from film_v2 import W, H, ss, U, VV, zoom, embers, shake, LIN, letter, card; from cut6 import *; from exr import exr
cv2.setNumThreads(2); WK = ARG[1]; V2.LT = WK + '/let/'; K = 'docs/trailers/drum/kit/'; M = 'docs/film/intro-mend/'
f1 = lambda x, a, b: float(ss(x, a, b)); col = X.col; BL = lambda: np.zeros((H, W, 3), 'f4')
# ---------------------------------------------------------------- finished pictures
CLIP = dict(wall=(K + '09.mp4', 0, 42, ''), drummer=(WK + '/night6.mp4', 148 - 112, 108, ''), gate=(M + 'gate-whole-clouds.mp4', 14, 66, X.WG), petals=(K + 'E.mp4', 34, 60, X.WG), conch=(M + 'intro-new.mp4', 767, 78, ''), storm=(M + 'intro-new.mp4', 336, 42, ''), dawn=(K + '03m.mp4', 38, 66, ''), ele=(K + '04w.mp4', 0, 24, ''), eye=(K + '04w.mp4', 24, 20, ''), cav=(K + '05w.mp4', 7, 24, ''),
 gun=(K + '06.mp4', 4, 18, ''), volley=(K + '06.mp4', 22, 24, ''), smoke=(K + '07n.mp4', 10, 36, ''), drumA=(K + '08m.mp4', 23, 12, ''), drumB=(K + '08m.mp4', 23, 12, ''), guards=(K + '09.mp4', 20, 24, ''), sticks=(K + '08m.mp4', 0, 24, ''), crack=(K + '09.mp4', 46, 18, ''), breach=(K + '09.mp4', 64, 56, ''),
 legends=(K + '01.mp4', 46, 18, ''), banner=(K + '12.mp4', 0, 30, ''), army=(K + '13-without-letters.mp4', 24, 36, ''), title=(K + '13-without-letters.mp4', 60, 78, ''), studio=(K + '01.mp4', 47, 38, ''))
_c = {}
def clip(n):
    if n not in _c:
        for q in list(_c):
            if q in CLIP: del _c[q]
        f, s, k, fl = CLIP[n]; b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={s}:end_frame={s + k},setpts=PTS-STARTPTS,{fl}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; _c[n] = np.frombuffer(b, 'u1').reshape(-1, H, W, 3); assert len(_c[n]) >= k, (n, len(_c[n]))
    return _c[n]
def pic(n, i):
    c = clip(n); i = min(max(i, 0), len(c) - 1); a = int(i); k = i - a
    if k < .02 or a + 1 >= len(c): return LIN[c[a]]
    return between(c[a], c[a + 1], k)
def between(A, B, k):      # a picture between two pictures, along the movement; where the movement cannot be followed the two are laid over each other
    g = lambda z: cv2.resize(cv2.cvtColor(z, cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); big = lambda f: cv2.resize(cv2.GaussianBlur(cv2.medianBlur(f, 5), (0, 0), 3), (W, H)) * 2
    f, b = big(D.calc(g(A), g(B), None)), big(D.calc(g(B), g(A), None)); gx, gy = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4')); w = lambda z, v, s: cv2.remap(LIN[z], gx - v[..., 0] * s, gy - v[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    fb = cv2.remap(b, gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR); bad = cv2.GaussianBlur((np.linalg.norm(f + fb, axis=-1) > 4).astype('f4'), (0, 0), 6)[..., None]; flow = w(A, f, k) * (1 - k) + w(B, b, 1 - k) * k; return flow * (1 - bad) + (LIN[A] * (1 - k) + LIN[B] * k) * bad
def crop(x, cx, cy, w, sharp=.55):      # nearer: only for pictures that are sharp enough
    s = W / w; y = cv2.warpAffine(x, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); y = np.clip(y, 0, None); return np.clip(y + sharp * (y - cv2.GaussianBlur(y, (0, 0), 1.6)), 0, None)
def tone(x, e): x = np.maximum(x, 0) * e; return x * (1 + x / 2.2) / (1 + x)      # light to picture, soft in the bright
# ---------------------------------------------------------------- noise for clouds and mist
def fbm(seed, w, h, gx, gy, n=5, fall=.55):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4'); a = 1.; t = 0
    for i in range(n): g = r.normal(0, 1, (max(3, int(gy * 2 ** i)) + 3, max(3, int(gx * 2 ** i)) + 3)).astype('f4'); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); t += a * a; a *= fall
    return o / np.sqrt(t)
def once(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def slide(n, dx, dy=0.): return cv2.warpAffine(n, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
def cloth(t, n=46, m=18):      # the flag on the highest tower: a small cloth in the wind
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); ph = 2 * np.pi * 1.1 * t; return u, v, u ** .8 * (.11 * np.sin(6.5 * u - ph + .7 * v) + .05 * np.sin(13 * u - 1.8 * ph)) - .10 * u
def grass(d, i, n='g%03d.exr', fig=False):      # the grass is drawn for every second picture; those between are made from both neighbours along their movement
    n = d + n
    if os.path.exists(n % i): return exr(n % i)
    a, b = exr(n % (i - 1)), exr(n % (i + 1)); ya, yb = (np.clip((np.maximum(q[..., :3].mean(-1), 0) ** .5) * 420 + (fig and q[..., 3] * 90), 0, 255).astype('u1') for q in (a, b)); h, w = ya.shape; gx, gy = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); dis = cv2.DISOpticalFlow_create(1); f = dis.calc(ya, yb, None); r = dis.calc(yb, ya, None)
    return .5 * cv2.remap(a, gx - f[..., 0] / 2, gy - f[..., 1] / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + .5 * cv2.remap(b, gx - r[..., 0] / 2, gy - r[..., 1] / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def wide(i, n=54, pure=False):
    """the night land: real light of nightland.py (moon, fire), before it moving sky, mist, flicker, flag and grass"""
    d = WK + '/n14/'; mo, fi, de = (once('n' + q, lambda q=q: exr(d + q + '.exr')) for q in ('moon', 'fire', 'deep')); t = i / 24.
    def sky0():
        e = (np.arange(H, dtype='f4')[:, None] - 410) / 410; g = np.stack([.010 + .030 * np.exp(e * 2.6), .020 + .047 * np.exp(e * 2.5), .050 + .085 * np.exp(e * 2.3)], -1) * np.ones((1, W, 1), 'f4'); return g.astype('f4') * (1.0 + .55 * np.exp(-((U - .05) / .42) ** 2))[..., None]
    def stars():
        r = np.random.default_rng(5); s = np.zeros((H, W), 'f4')
        for _ in range(420): x, y, b = r.integers(4, W - 4), int(r.random() ** 1.3 * 380) + 2, r.random() ** 4; s[y, x] += b * (1 - y / 420) * 7
        return cv2.GaussianBlur(s, (0, 0), .75)
    S = once('sky', sky0) + 0; c1 = slide(once('c1', lambda: fbm(21, W + 80, H, 5, 9, 6)), 6 + 1.1 * i * .6); c2 = slide(once('c2', lambda: fbm(22, W + 80, H, 9, 16, 5)), 4 + 1.1 * i * .9); c = ss(c1 + .45 * c2, .05, 1.5) * ss(VV, .40, .10); edge = cv2.GaussianBlur(ss(c, 0, .6) * (1 - ss(c, .3, 1.)), (0, 0), 9)
    st = once('stars', stars) * (1 - c) * (1 + .25 * np.sin(U * 400 + t * 7)); S = S * (1 - .28 * c[..., None]) + edge[..., None] * np.array([.022, .032, .052], 'f4') + st[..., None] * np.array([.8, .9, 1.], 'f4') * .05
    a = mo[..., 3:]; fl = once('tor', lambda: np.load(d + 'torches.npy')); flick = 1 + .10 * np.sin(t * 11 + U * 60) + .07 * np.sin(t * 17.3 + U * 131 + 1); fire = fi[..., :3] * flick[..., None]; fire = fire / (1 + fire.max(-1, keepdims=True) * .9)
    x = mo[..., :3] * np.array([.92, .98, 1.10], 'f4') + S * (1 - a) + fire * .62
    hal = once('hal', lambda: cv2.GaussianBlur(np.minimum(fi[..., :3], 4.), (0, 0), 16) * 1.5 + cv2.GaussianBlur(np.minimum(fi[..., :3], 4.), (0, 0), 50) * .9); x = x + .42 * hal * (1 + .06 * np.sin(t * 9.1) + .05 * np.sin(t * 14.7))
    # thin mist: sheets at several distances, what is nearer stands before them
    z = de[..., 0] / np.maximum(de[..., 3], 1e-3); z = np.where(de[..., 3] < .5, 1e5, z)
    for j, (D, foot, hi, k, v) in enumerate(((640, 402, 46, .46, .5), (430, 412, 40, .40, -.8), (260, 428, 38, .34, 1.2), (150, 455, 50, .26, -1.7), (80, 520, 80, .17, 2.6))):
        y = (foot - VV * H) / hi; m = np.exp(-np.maximum(y, 0) ** 1.4) * np.exp(-(np.maximum(-y, 0) / .9) ** 2); q = slide(once(f'm{j}', lambda j=j: fbm(40 + j, W + 320, H, 4 + j, 26, 5)), 160 + v * i); b = np.clip(.55 + .42 * q, 0, 1.4) * m * k * ss(z, D * .9, D * 1.1); x = x * (1 - b[..., None]) + b[..., None] * np.array([.105, .150, .235], 'f4')
    # flag
    u, v, wv = once('flag%d' % i, lambda: cloth(t)); px, py = 1186.5, 165.5; x0 = px + 1.2; A = np.zeros((H, W), 'f4'); pts = np.stack([x0 + u * 27 * .96, py - 29 + v * 14 * (1 - .35 * u) + wv * 20 + 2.5 * u], -1); sh = np.clip(.75 + 1.5 * np.gradient(wv, axis=0) * 8, .35, 1.6); Cc = np.zeros((H, W), 'f4'); big = 4
    oa = np.zeros((70 * big, 60 * big), 'f4'); oc = oa + 0; ox, oy = 1176, 126
    for p in range(u.shape[0] - 1):
        for q in range(u.shape[1] - 1): w = (pts[[p, p + 1, p + 1, p], [q, q, q + 1, q + 1]] - [ox, oy]) * big; cv2.fillConvexPoly(oa, np.round(w).astype('i4'), 1.); cv2.fillConvexPoly(oc, np.round(w).astype('i4'), float(sh[p, q]))
    oa = cv2.resize(oa, (60, 70), interpolation=cv2.INTER_AREA); oc = cv2.resize(oc, (60, 70), interpolation=cv2.INTER_AREA); pole = np.zeros((70 * big, 60 * big), 'f4'); cv2.line(pole, (int((px - ox) * big), int(6 * big)), (int((px - ox) * big), int((py - oy + 4) * big)), 1., 5); pole = cv2.resize(pole, (60, 70), interpolation=cv2.INTER_AREA)[..., None]
    w = x[oy:oy + 70, ox:ox + 60]; w[:] = w * (1 - pole) + np.array([.05, .045, .05]) * pole; w[:] = w * (1 - oa[..., None]) + oc[..., None] * np.array([.30, .040, .022])
    # the near grass lies below the part that is shown
    if os.environ.get('GRASS'): g = grass(d, i); ga = np.zeros((H, W, 4), 'f4'); ga[H - len(g):] = g; x = x * (1 - ga[..., 3:]) + ga[..., :3] * np.array([.75, .95, 1.15], 'f4')
    if pure: return x
    x = zoom(x, 1.48 + .09 * i / (n - 1.), .60, .10); x = np.clip(x + .35 * (x - cv2.GaussianBlur(x, (0, 0), 1.7)), 0, None); y = tone(x, 2.0); y = y * (y / (y + .035)) * 1.12; v = np.exp(-(((U - .58) / .95) ** 2 + ((VV - .40) / .85) ** 2)); y = y * ((.55 + .55 * v) * (1 - .45 * ss(VV, .62, 1.05)))[..., None]; return y * float(ss(i, -1, 7))
def map_(i, n=102):
    """the campaign map of the game, seen from a camera that comes nearer over the table"""
    im = cv2.imread(f'{WK}/map/m{min(i, 103):03d}.jpg')[..., ::-1]; red = im.astype('f4'); im = LIN[im]; e = f1(i, -6, n + 14); e2 = f1(i, 20, 66)
    way = np.clip((red[..., 0] - red[..., 1] * 1.55 - 18) / 40, 0, 1) * (red[..., 0] < 205) * (f1(i, 50, 58)); k = im.shape[1] / 1920
    if way.max() > 0: way[:, :int(300 * k)] = 0; s = cv2.resize(way, (960, 540), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(s, (0, 0), 2.2) * 2.6 + cv2.GaussianBlur(s, (0, 0), 9) * 3.2, (im.shape[1], im.shape[0])); im = im * (1 - .25 * way[..., None]) + gl[..., None] * np.array([1., .36, .05], 'f4') * 1.0 + way[..., None] * np.array([1., .30, .05], 'f4') * .30
    lx, ly = 800 + (765 - 800) * e2 - 20 * e, 470 + (560 - 470) * e2 + 10 * e; wd = 1560 - 250 * e + 70 * e2; th = np.radians(34 - 17 * e); ro = np.radians(-3.2 + 4.2 * e); F = W * 1.15; dist = F * wd / W
    R = np.array([[np.cos(ro), -np.sin(ro), 0], [np.sin(ro), np.cos(ro), 0], [0, 0, 1]]); T = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]])      # picture y goes down: the upper edge lies farther away
    P = np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]], float); q = np.c_[P - [lx, ly], np.zeros(4)] @ R.T @ np.array([[1, 0, 0], [0, np.cos(th), 0], [0, -np.sin(th), 1]]).T; zc = dist + q[:, 2]; S = np.c_[W / 2 + F * q[:, 0] / zc, H / 2 + F * q[:, 1] / zc]
    G = cv2.getPerspectiveTransform((P * k).astype('f4'), S.astype('f4')); x = cv2.warpPerspective(im, G, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(.012, .007, .004)); x = np.clip(x, 0, None)
    bl = cv2.GaussianBlur(x, (0, 0), 5); a = np.clip(np.abs(VV - .55) * 2.1 - .55, 0, 1)[..., None] * .9; x = x * (1 - a) + bl * a      # only the middle of the table is quite sharp
    lit = .42 + .78 * np.exp(-(((U - .22 - .25 * e) / .55) ** 2 + ((VV - .42) / .60) ** 2)); x = x * lit[..., None] * np.array([1.10, .95, .74], 'f4') + np.exp(-(((U + .02) / .5) ** 2 + ((VV + .05) / .6) ** 2))[..., None] * np.array([.14, .066, .018], 'f4')
    return x
def ridge(i):
    """the other army comes over the ridge: figures of ridge.py before a storm sky, lightning at picture 7"""
    f = grass(f'{WK}/ridge/', i, 'f%03d.exr', True); f = f if f.shape[1] == W else np.maximum(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC), 0); m = f[..., :3].max(-1, keepdims=True); f = np.concatenate([f[..., :3] / (1 + m / .035) * np.array([.80, .95, 1.05], 'f4') * 1.15, np.clip(f[..., 3:], 0, 1)], -1); L = np.exp(-max(i - 7, 0) / 3.2) * (i >= 7) * (1 - .55 * (i == 9)) + .5 * np.exp(-max(i - 24, 0) / 2.5) * (i >= 24)
    a, b = slide(once('s1', lambda: fbm(61, W + 200, H, 4, 5, 7, .58)), 60 + 1.3 * i), slide(once('s2', lambda: fbm(62, W + 200, H, 7, 8, 6)), 40 + 2.1 * i); c = ss(a + .5 * b, -1.2, 1.6); gl = np.exp(-(((U - .62) / .45) ** 2 + ((VV - .55) / .40) ** 2))
    x = np.array([.013, .018, .030], 'f4') * (.5 + 1.1 * c[..., None]) + np.array([.055, .070, .100], 'f4') * (gl * (.35 + .8 * c))[..., None] + L * np.array([.42, .52, .78], 'f4') * (gl * (.25 + 1.0 * c) + .10 * c)[..., None]
    if L > .25 and i < 20:      # the lightning itself
        def bolt():
            r = np.random.default_rng(4); m = np.zeros((H, W), 'f4')
            def go(p, q, w, d):
                if d == 0: cv2.line(m, tuple(np.int32(p * 4)), tuple(np.int32(q * 4)), 1., w, cv2.LINE_AA, 2); return
                n = (p + q) / 2 + r.normal(0, .11, 2) * np.linalg.norm(q - p); go(p, n, w, d - 1); go(n, q, w, d - 1)
                if d > 3 and r.random() < .5: go(n, n + (q - p) * r.uniform(.25, .5) + r.normal(0, 40, 2), 1, d - 2)
            go(np.array([1330., -10.]), np.array([1215., 560.]), 3, 7); return m + 2.2 * cv2.GaussianBlur(m, (0, 0), 7) + 2. * cv2.GaussianBlur(m, (0, 0), 30)
        x = x + (once('bolt', bolt) * L)[..., None] * np.array([.75, .85, 1.], 'f4')
    al = f[..., 3:]; x = x * (1 - al) + f[..., :3] * (.55 + 2.0 * L); fog = ss(VV, .58, .95) * (.45 + .25 * b); x = x + np.clip(fog, 0, 1)[..., None] * np.array([.020, .027, .040], 'f4') * (1 + 4 * L)
    r = np.random.default_rng(900 + i)
    for n, ln, w, g in ((1500, 50, 1, .055), (110, 130, 2, .045)):
        e = np.zeros((H, W), 'f4'); xs, ys = r.uniform(-100, W, n), r.uniform(-120, H, n)
        for p, q, s in zip(xs, ys, r.uniform(.6, 1.3, n)): cv2.line(e, (int(p * 4), int(q * 4)), (int((p + ln * .22 * s) * 4), int((q + ln * s) * 4)), float(r.uniform(.4, 1)), w, cv2.LINE_AA, 2)
        x = x + cv2.GaussianBlur(e, (0, 0), .8 * w)[..., None] * np.array([.55, .66, .85], 'f4') * g * (1 + 3.0 * L)
    return zoom(x * (1 - .55 * ss(VV, .60, 1.0))[..., None], 1.02 + .0012 * i, .55, .55)
# ---------------------------------------------------------------- the cards
def steam(x, cx, cy, size, a):
    p = once('steam', lambda: cv2.cvtColor(cv2.imread(WK + '/steam.png', -1), cv2.COLOR_BGRA2RGBA).astype('f4') / 255); q = cv2.resize(p, (size, size), interpolation=cv2.INTER_AREA); y0, x0 = int(cy * H - size / 2), int(cx * W - size / 2); w = x[y0:y0 + size, x0:x0 + size]; k = q[..., 3:] * a; w[:] = w * (1 - k) + np.clip(q[..., :3], 0, 1) ** 2.2 * k; return x
def legend(t):
    k = max(j for j in range(6) if t >= HIT[j]); i = t - HIT[k]; n = LEN[k]; s = 1 + (i if i < 7 else 7 + (i - 7) * .42); x = pic('legends', min(s, 16.9)); z = (1.10, 1.30, 1.16, 1.42, 1.22, 1.55)[k] + .010 * i
    if k % 2: x = x[:, ::-1]
    x = zoom(np.ascontiguousarray(x), z, .5, .5); dark = f1(i, 2, 9); x = x * (1 - .70 * dark) * (1 - .55 * dark * np.exp(-(((U - .5) / .55) ** 2 + ((VV - .52) / .20) ** 2)))[..., None]; x = x * (1 + .9 * np.exp(-i / 2.)); x = embers(x, t, .8, 70)
    a = f1(i, 0, 3); hit = np.exp(-i / 3.); nm = f'r{k + 1}'; wd = (1060, 1300, 1260, 1480, 1700, 1420)[k]; x = letter(x, nm, .485, wd, a, 1 + .05 * np.exp(-i / 2.2) + .0016 * i, light=1.55 + 1.3 * hit, soft=34, dark=.85); return shake(letter(x, f'y{k + 1}', .655, 360, f1(i, 2, 6), 1 + .0016 * i, light=1.5, soft=24, dark=.85), t, HIT[k], 9 + 2 * k, .10)
SPEED = np.cumsum(np.r_[0, [1.55 if u < 6 else .46 if u < 42 else 1.0 for u in range(80)]])
def frame(t):
    n, a, b = next(s for s in SEG if s[1] <= t < s[2]); i = t - a
    if n in ('black', 'end'): return BL()
    if n == 'wall': return shake(crop(pic(n, i), 1000 - 2. * i * .5, 560, 1560 - 3 * i, .35), t, 20, 7, .12) * f1(i, -2, 4)
    if n == 'wide': return wide(i)
    if n == 'drummer': return shake(pic(n, i), t, 198, 5, .10)
    if n == 'gate': return pic(n, i) * f1(i, -3, 3)
    if n == 'conch': return pic(n, i)
    if n == 'card1': return card(BL(), t, a, b, (('defend', .40, 1480, a), ('repel', .61, 1480, a + 12)))
    if n == 'ridge': return ridge(i)
    if n == 'dawn':
        x = pic(n, i); return X.bloom(x, f1(t, 608, 624) ** 1.4, .24, .30, col(255, 222, 170), .10)
    if n == 'map': return X.bloom(map_(i), (1 - f1(t, 622, 638)) ** 1.4, .24, .30, col(255, 222, 170), .10)
    if n == 'eye': return crop(pic(n, i * .9), 1330 + 1.2 * i, 560, 900 - 3 * i)
    if n == 'gun': return crop(pic(n, i), 610 + .8 * i, 640, 900 - 4 * i)
    if n in ('drumA', 'drumB'): return zoom(pic(n, i), (1.05 if n == 'drumA' else 1.35) + .005 * i, .30, .62)
    if n == 'card2': return card(BL(), t, a, b, (('king', .5, 1640, a),))
    if n == 'volley': return shake(pic(n, i), t, 856, 11, .16)
    if n == 'smoke': return shake(pic(n, i), t, 878, 14, .18)
    if n == 'card3': return card(BL(), t, a, b, (('field', .5, 1700, a),))
    if n == 'guards': return shake(crop(pic(n, i), 960, 560, 1840 - 3 * i, .2), t, 976, 12, .14)
    if n == 'sticks': return zoom(pic(n, i), 1.04 + .004 * i, .6, .35)
    if n == 'crack': return shake(crop(pic(n, i), 900, 560, 1400 - 9 * i, .4), t, a, 2.2, 9)
    if n == 'breach':
        x = pic(n, float(SPEED[i])); x = shake(shake(x, t, 1020, 32, .26), t, 1026, 8, .5); return X.bloom(x, f1(t, 1084, 1092) ** 1.5 * .8, .52, .35, col(255, 214, 160), .12) * (1 + 1.1 * np.exp(-i / 1.5))
    if n == 'legends': return legend(t)
    if n == 'banner': return shake(pic(n, i), t, a, 10, .14)
    if n == 'card4': return card(BL(), t, a, b, (('n16', .40, 1000, a), ('n69', .61, 1000, a + 12)))
    if n == 'title':
        x = pic(n, i); d = .94; v = (1 - .30 * np.exp(-1.15 * (((U - .5) / .62) ** 2 + ((VV - .42) / .62) ** 2)))[..., None]; x = x * (1 - d * v) * (1 - d * np.array((-.06, .06, .16), 'f4')) * (.25 + .75 * np.exp(-(((U - .5) / .75) ** 2 + ((VV - .45) / .7) ** 2)))[..., None]; x = embers(x, t, .95); z = 1 + .03 * (1 - np.exp(-i / 40.)); gl = lambda s: 1.5 + 1.3 * np.exp(-max(0, i - s) / 7.)
        x = letter(x, 'sun', .245, 330, f1(i, -1, 5), z, light=gl(0)); x = letter(x, 'name', .50, 1500, f1(i, -1, 4), z, light=gl(1), soft=40, dark=.8); return letter(x, 'sub', .645, 1010, f1(i, 10, 20), z, light=1.4)
    if n == 'cta':
        x = embers(BL(), t, 1., 70) + np.exp(-(((U - .5) / .42) ** 2 + ((VV - .48) / .26) ** 2))[..., None] * np.array((.060, .024, .010), 'f4') * f1(i, -1, 3); z = 1 + .0009 * i; x = letter(x, 'soon', .34, 1060, f1(i, -1, 2), z, light=1.5 + 1.3 * np.exp(-i / 3.2), dark=0); x = letter(x, 'wish', .555, 1240, f1(i, 5, 9), z, light=1.5 + 1.1 * np.exp(-max(0, i - 7) / 4.), dark=0); return steam(x, .5, .755, 176, f1(i, 7, 12)) * (1 - f1(i, 43, 48))
    if n == 'studio': return pic(n, i) * (1 - f1(i, 27, 38))
    return pic(n, i)
def out(x, r): return np.clip(np.clip(x, 0, 1) ** (1 / 2.2) * 255 + r.uniform(0, 1, (H, W, 1)) * (x.max() > 0), 0, 255).astype('u1')
if __name__ == '__main__':
    r = np.random.default_rng(5)
    if ARG[2] == 'one':
        for t in map(int, ARG[3].split(',')): cv2.imwrite(f'{ARG[4]}{t:04d}.jpg', out(frame(t), r)[..., ::-1], [1, 94])
    else:
        a, b = int(ARG[3]), int(ARG[4]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-threads', '2', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', ARG[5]], stdin=subprocess.PIPE)
        for t in range(a, b): p.stdin.write(out(frame(t), r).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('part', a, b, flush=True)
