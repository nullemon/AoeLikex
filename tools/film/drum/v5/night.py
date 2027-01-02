"""Version 5: behind the night drummer only the empty plain in the mist and the castle of the sunrise (scene A), by night. No people, no torches, no other fort (the owner, 2 January).
python night.py <work folder> out.mp4 | <work folder> look out.jpg n n ...      work folder: nofort.npy (pictures 112..261 of scene 1 as it was drawn), cam.npz, plate.png, r.npy (prep.py)"""
import os, cv2, sys, subprocess, numpy as np
W, H = 1920, 1080; WK = sys.argv[1]; Z = np.load(WK + '/cam.npz'); cx, cy = Z['cx'].astype(float), Z['cy'].astype(float); X = np.load(WK + '/nofort.npy', mmap_mode='r'); K0 = 112
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda x: (x.astype('f4') / 255) ** 2.2; enc = lambda x: np.clip(x, 0, 1) ** (1 / 2.2) * 255
P = lin(cv2.imread(WK + '/plate.png')[:, :, ::-1]); R = np.load(WK + '/r.npy')
def bare():      # the old land without drum and man: where they stand, only dark mist, so that they always stand out
    y, x = np.mgrid[0:H, 0:W]; w = P[..., 0] > P[..., 2] * 1.12; m = np.zeros((H, W), bool); c = cv2.dilate((w & (y > 540)).astype('u1'), np.ones((3, 3))); n, l, t, _ = cv2.connectedComponentsWithStats(c)
    for i in range(1, n):
        if t[i, 4] > 20000: m |= l == i
    m |= (y > 840) | (w & (x < 140)) ; m = cv2.dilate(m.astype('u1'), np.ones((5, 5))) > 0; m = np.maximum.accumulate(m & (y > 560), 0) | m; q = P.copy()
    row = np.array([np.median(P[i, 200:1900][~m[i, 200:1900]], 0) if (~m[i, 200:1900]).sum() > 200 else (np.nan,) * 3 for i in range(H)]); ok = ~np.isnan(row[:, 0]); row = np.stack([np.interp(np.arange(H), np.flatnonzero(ok), row[ok, c]) for c in range(3)], -1); q[m] = np.broadcast_to(row[:, None], P.shape)[m]; return q
P = bare(); PAD = 260; w2, h2 = W + 2 * PAD, H + 2 * PAD
def night():      # the new land, larger than the picture, so that the camera can swing
    yy, xx = np.mgrid[-PAD:H + PAD, -PAD:W + PAD].astype('f4'); DX, DY, HZ = 185, 22, 436.
    top = np.median(P[:230, 1000:1880], 1); g = np.stack([np.polyval(np.polyfit(np.arange(230), top[:, c], 2), np.clip(np.arange(-PAD, H + PAD), 0, 250)) for c in range(3)], -1).clip(.0004)
    sky = np.repeat(g[:, None], w2, 1).astype('f4'); gl = np.exp(-((HZ - yy) / 190) ** 2) * (.55 + .45 * np.exp(-((xx - 1310) / 620) ** 2)); sky += gl[..., None] * np.array([.0125, .0215, .0410], 'f4')      # pale light along the horizon
    r = cv2.remap(R, xx - DX, np.minimum(yy - DY, 408), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); r = cv2.GaussianBlur(r, (0, 0), 1.3); a = ss(yy, HZ - 34, HZ - 2); r = r * (1 - a) + cv2.GaussianBlur(r, (0, 0), 60) * 0 + a
    rng = np.random.default_rng(7); st = np.zeros((h2, w2), 'f4')
    for _ in range(150): x, y, b = rng.integers(0, w2), rng.integers(0, int(PAD + 300)), rng.random() ** 3; st[y, x] = b * (1 - ss(y - PAD, 120, 300))
    sky += cv2.GaussianBlur(st, (0, 0), 1.5)[..., None] * np.array([.9, 1., 1.15], 'f4') * 1.5
    dark = (np.clip(r, 0, 1) ** 3.0)[..., None]; haze = np.array([.0058, .0094, .0185], 'f4') * (.35 + .9 * ss(yy, 190, HZ))[..., None]; o = sky * dark + haze * (1 - dark)
    # the plain: bands of mist under the moon, soft as the lens of the near drum sees them
    n = lambda s, a, b: cv2.resize(np.random.default_rng(s).normal(0, 1, (b, a)).astype('f4'), (w2, h2), interpolation=cv2.INTER_CUBIC)
    d = np.clip(yy - HZ, 0, None); wv = .5 * n(1, 7, 60) + .35 * n(2, 12, 110) + .25 * n(3, 4, 34); near = ss(d, 30, 330)
    mist = np.exp(-d / 62.) * .95 + .34 * np.exp(-((d - 105) / 42) ** 2); mist = np.clip(mist * (1 + .28 * wv), 0, 2)
    gr = np.array([.0052, .0080, .0150], 'f4') * (1 - .42 * near)[..., None] * (1 + .10 * wv)[..., None] + mist[..., None] * np.array([.0165, .0235, .0410], 'f4')
    k = ss(yy, HZ - 20, HZ + 10)[..., None]; o = o * (1 - k) + gr * k; return cv2.GaussianBlur(o, (0, 0), 1.1)
N = night()
if 'torch' in sys.argv:      # the camp of the night stays; only the great citadel of the sunrise rises behind it
    Q = cv2.copyMakeBorder(P, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE); y_ = np.mgrid[-PAD:H + PAD, 0:W + 2 * PAD][0].astype('f4'); row = np.median(np.where((cv2.copyMakeBorder((cv2.dilate((np.abs(enc(P) - cv2.medianBlur(np.clip(enc(P), 0, 255).astype('u1'), 151)).max(-1) > 9).astype('u1'), np.ones((9, 9)))), PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE) > 0)[..., None], np.nan, Q), 1) if 0 else np.median(Q[:, PAD + 1000:PAD + 1880], 1); tr = np.clip(Q / np.maximum(row[:, None], 1e-4), 0, 1.0).min(-1); add = np.maximum(Q - row[:, None] * 1.04, 0); k_ = ss(y_, 428, 446)[..., None]; N = (N * tr[..., None] + add) * (1 - k_) + Q * k_
N = N; PP = cv2.copyMakeBorder(P, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
def at(img, k):      # the far land as the camera sees it in picture k, with the blur of its own swing
    i = k - K0; t = np.arange(len(cx)); o = 0; v = np.hypot(np.gradient(cx)[i], np.gradient(cy)[i]); m = 1 if v < .8 else 5 if v < 8 else 9
    for q in ((np.arange(m) + .5) / m - .5) * .5: sx, sy = np.interp(i + q, t, cx), np.interp(i + q, t, cy); o = o + cv2.warpAffine(img, np.float32([[1, 0, sx - PAD], [0, 1, sy - PAD]]), (W, H), flags=cv2.INTER_LINEAR)
    return o / m
SM = cv2.medianBlur(np.clip(enc(P), 0, 255).astype('u1'), 151).astype('f4'); ZONE = cv2.dilate((np.abs(enc(P) - SM).max(-1) > 9).astype('u1'), np.ones((9, 9))).astype('f4')      # where torches and people stood
ZONE = np.repeat(cv2.copyMakeBorder(ZONE, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)[..., None], 3, 2)
_l = enc(P).max(-1); _t = (_l > 88) & (_l - SM.max(-1) > 30) & (np.mgrid[0:H, 0:W][0] < 470); TORCH = cv2.dilate(_t.astype('u1'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 27))).astype('f4'); TORCH = np.repeat(cv2.copyMakeBorder(TORCH, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT)[..., None], 3, 2)
_n, _, _s, _c = cv2.connectedComponentsWithStats(_t.astype('u1')); DISC = [(_c[i][0], _c[i][1], int(max(_s[i][2], _s[i][3]) / 2 + 13)) for i in range(1, _n) if _s[i][4] > 30]; LINES = []
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from outline import OUT, SMEAR; from outline2 import shapes
for g_ in (-28, -20, -12, -6, 0, 6):
    q_ = np.zeros((161, 161), 'u1'); c_, s_ = np.cos(np.deg2rad(g_)) * 78, np.sin(np.deg2rad(g_)) * 78; cv2.line(q_, (int(80 - c_), int(80 - s_)), (int(80 + c_), int(80 + s_)), 1, 3); LINES.append(q_)
def matte(x, b, z, tc, v, burst):
    eb = enc(b); d = np.abs(enc(x) - eb); d = cv2.GaussianBlur(d.max(-1), (0, 0), .8); l = eb.max(-1); rg = cv2.dilate(l, np.ones((9, 9))) - cv2.erode(l, np.ones((9, 9))); rg = np.clip(rg - 4, 0, 200) * z
    e = min(v / 6., 1.); lo, hi = 5 + .55 * e * rg, np.where(z > .5, 13 + 9 * e, 22) + .9 * e * rg; lo = np.where(tc > .02, 14, lo); hi = np.where(tc > .02, 30, hi)
    a = ss(d, lo, hi); s = (a > .5).astype('u1'); E_ = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))
    s = cv2.morphologyEx(s, cv2.MORPH_OPEN, E_(33 if burst else 9))
    if not burst:
        s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, E_(21)); n, lb, t, _ = cv2.connectedComponentsWithStats(s)
        for i in range(1, n):
            if t[i, 4] < 6000: s[lb == i] = 0
        up = s.copy(); up[int(.52 * H):] = 0; br_ = cv2.GaussianBlur(x, (0, 0), 1.5); brown = (br_[..., 0] > br_[..., 2] * 1.02) & (z > .5) & (enc(br_).max(-1) < 74) & (d > 4) & (np.arange(W)[None] > 300); c = 0      # a stick before an old torch or man: joined along its own line
        for q in LINES: c = c | cv2.morphologyEx(up, cv2.MORPH_CLOSE, q, borderType=cv2.BORDER_CONSTANT, borderValue=0)
        s = s | (c & brown); s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, E_(15)); n, lb, t, _ = cv2.connectedComponentsWithStats(1 - s, connectivity=4)
        for i in range(1, n):      # a hole in a stick or an arm
            if t[i, 4] < 9000 and (t[i, 4] < 1200 or z[lb == i].mean() > .5): s[lb == i] = 1
    if burst:      # flying sand: its light lies over the new land; only what is darker than the old night (the sticks) hides it
        ex = enc(x); lx = cv2.GaussianBlur(x.mean(-1), (0, 0), .6); lb_ = b.mean(-1); gr = np.clip((lx - lb_) / np.maximum(.40 - lb_, .12), 0, 1); dk = ss(cv2.GaussianBlur(eb[..., 2] - ex[..., 2], (0, 0), 1.2), 5, 17) * (1 - np.clip(tc, 0, 1) * (ex.max(-1) > 80)); y_ = np.arange(H)[:, None] > .56 * H
        up = cv2.GaussianBlur(cv2.erode(s, np.ones((5, 5), 'u1')).astype('f4'), (0, 0), 1.2); warm = ss(cv2.GaussianBlur(ex[..., 0] - ex[..., 2], (0, 0), 9), 24, 44); return np.maximum(np.maximum(gr, dk), up * np.where(y_ | (np.arange(W)[None] < 560), 1, warm * (lx < .12)))
    g = cv2.GaussianBlur(s.astype('f4'), (0, 0), 1.); near = cv2.dilate(s, np.ones((7, 7))); a = np.maximum(a * (1 - np.clip(tc * 2, 0, 1) * (1 - near)), cv2.GaussianBlur(cv2.erode(s, np.ones((5, 5), 'u1')).astype('f4'), (0, 0), 1.2))
    wide = cv2.GaussianBlur(cv2.dilate(s, np.ones((31, 31))).astype('f4'), (0, 0), 3); br = cv2.GaussianBlur(enc(x).max(-1) - l, (0, 0), .8); a = a * np.maximum(wide, ss(br, 10, 34))      # away from man, sticks and drum only the bright sand counts
    return np.where(tc > .02, np.minimum(a, np.maximum(g, ss(d, 60, 110))), a)
def level(x, b):      # the picture comes up out of the dark, left and right not quite alike
    r = [float(np.clip(np.percentile(x[q], 25) / np.percentile(b[q], 25), 0, 1)) for q in (np.s_[10:110:3, 620:980:3, 2], np.s_[20:240:3, 1150:1900:3, 2])]; return np.clip(r[0] + (r[1] - r[0]) * (np.arange(W, dtype='f4') - 800) / 725, 0, 1)[None, :, None]
def pic(k, full=False):
    x = lin(X[k - K0]); b = at(PP, k); n = at(N, k); i = k - K0; lv = level(x, b) if k < 142 else 1.; b = b * lv; n = n * lv; burst = k < 136 or 191 <= k < 202 or k >= 240; T_ = at(TORCH, k)
    a = matte(x, b, at(ZONE, k)[..., 0], T_[..., 0], float(np.hypot(np.gradient(cx)[i], np.gradient(cy)[i])), burst)[..., None]; x_, a_ = np.arange(W)[None], a[..., 0]
    keep = 1.
    if k in SMEAR:
        so, de, co, p = SMEAR[k]; m = np.zeros((H, W), 'u1'); cv2.fillPoly(m, [np.int32(p)], 1, cv2.LINE_AA); m = (cv2.GaussianBlur(m.astype('f4'), (0, 0), so) * de)[..., None]; n = n * (1 - m) + lin(np.uint8([[co]])) * m
        l0, l1 = cv2.GaussianBlur(x.mean(-1), (0, 0), .6), b.mean(-1); a_ = np.where((x_ > 560) & (np.arange(H)[:, None] < .56 * H), np.clip((l0 - l1) / np.maximum(.40 - l1, .12), 0, 1), a_)
    if burst and k > 136:
        l0 = x.mean(-1); e_ = np.ones((15, 15), 'u1'); th = np.maximum(l0 - cv2.GaussianBlur(cv2.morphologyEx(l0, cv2.MORPH_OPEN, e_), (0, 0), 3), 0); zone = np.maximum(cv2.GaussianBlur(cv2.dilate(T_[..., 0], np.ones((41, 41))), (0, 0), 8), (ss(x_, 226, 240) * (1 - ss(x_, 560, 760)) * ss(np.arange(H)[:, None], 200, 260) * (1 - ss(np.arange(H)[:, None], 400, 470))) if k in OUT else 0)
        keep = (1 - zone + zone * np.clip(1.25 * th / np.maximum(l0 - b.mean(-1), .004), 0, 1))[..., None]; keep = keep * (1 - (cv2.GaussianBlur(cv2.dilate(T_[..., 0], np.ones((31, 31))), (0, 0), 5) * (x_ < 440))[..., None]) if k in OUT else keep; a_ = np.where(x_ > 985, a_ * keep[..., 0], a_); a = a_[..., None] if k not in OUT else a
    if k in OUT:      # the traced hand, arm and sticks; round them only the bright sand counts
        g = np.zeros((H, W), 'f4')
        for soft, dense, p in OUT[k]: m = np.zeros((H, W), 'u1'); cv2.fillPoly(m, [np.int32(p)], 1, cv2.LINE_AA); g = np.maximum(g, cv2.GaussianBlur(m.astype('f4'), (0, 0), soft) * dense)
        l0, l1 = cv2.GaussianBlur(x.mean(-1), (0, 0), .6), b.mean(-1); sand = np.clip((l0 - l1) / np.maximum(.40 - l1, .12), 0, 1) * keep[..., 0]; box = ss(np.minimum(x_ - 226, 985 - x_), 0, 14) * ss(np.minimum(np.arange(H)[:, None] - 205, 590 - np.arange(H)[:, None]), 0, 14)
        a = (a_ * (1 - box) + np.maximum(sand, g) * box)[..., None]; glow = g[..., None] * box[..., None]; G_ = g[..., None]
    else: glow = 0
    q = ss(a, .03, .2) if not burst else 1.; o = (1 - a) * n + q * np.maximum(x - (1 - a) * b, 0) * keep + (1 - q) * a * x; o = o * (1 - glow) + (x * G_ + n * (1 - G_)) * glow if k in OUT else o
    if burst and k < 202:      # an old torch that still shines through the sand is painted over from its surroundings
        m = np.zeros((H, W), 'u1'); ex, eb = enc(x).max(-1), enc(b).max(-1)
        for px, py, r in DISC:
            u, v = int(px + cx[i]), int(py + cy[i])
            if not (0 < u < W and r < v < H - r) or (k > 136 and (u < 440 or 1080 < u < 1420)): continue      # the torch at 1230 is hidden by the sand
            w = np.s_[max(0, v - 9):v + 10, max(0, u - 9):u + 10]
            if k < 136 or k in OUT or (ex[w].max() > .62 * eb[w].max() and np.median(ex[w]) > .5 * np.median(eb[w])): cv2.circle(m, (u, v), r + (7 if k < 137 else 16), 1, -1)
        if m.any():
            q = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), 'u1')).astype('f4'), (0, 0), 3)[..., None]; j = np.where(np.arange(W) < W - 140, np.arange(W) + 78, np.arange(W) - 78); side = (o[:, j] - n[:, j]) * (np.arange(W) < 1200)[None, :, None]
            if k in OUT:      # the sand beside it, from the nearest place that is free of torches, hand and sticks
                w_ = cv2.GaussianBlur(cv2.dilate(g, np.ones((9, 9))), (0, 0), 2); bad = (cv2.dilate(m, np.ones((9, 9), 'u1')) > 0) | (w_ > .05); side = np.zeros_like(o); free = np.ones((H, W), bool); layer = o - n
                for s_ in (78, -78, 116, -116, 160, -160, 220, -220):
                    jj = np.clip(np.arange(W) + s_, 0, W - 1); ok = free & ~bad[:, jj] & (jj[None] > 440); side[ok] = layer[:, jj][ok]; free &= ~ok
                q = q * (1 - np.clip(w_ * 1.2, 0, 1))[..., None]
            p = np.maximum(n + side, 0); o = o * (1 - q) + p * q
    S_ = shapes(k)
    if S_:      # the slow pictures: traced hand, arm and sticks over the new land; from the old picture besides only grains of sand
        g = np.zeros((H, W), 'f4')
        for soft, p in S_ + [(1.4, None)]:
            if p is None: g = np.maximum(g, cv2.GaussianBlur(cv2.morphologyEx((g > .5).astype('f4'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), (0, 0), 1.2)); break      # no slit between arm and stick
            m = np.zeros((H * 2, W * 2), 'u1'); cv2.fillPoly(m, [np.int32(p * 2)], 255); g = np.maximum(g, cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype('f4') / 255, (0, 0), soft))
        y_ = np.arange(H)[:, None]; bx = (ss(np.minimum(x_ - np.where(y_ < 425, 212, 226), 985 - x_), 0, 14) * ss(np.minimum(y_ - 205, 590 - y_), 0, 14))[..., None]; g = g[..., None]; l0 = x.mean(-1); gr = 0
        if k >= 202: th = l0 - cv2.morphologyEx(l0, cv2.MORPH_OPEN, np.ones((21, 21), 'u1')); gr = (th * ss(th, .012, .05) / np.maximum(l0, .01))[..., None] * x * (1 - T_)
        ex = enc(x).max(-1); low = ((ex < 105) & (x_ > 196) & (x_ < 330) & (y_ > 470) & (y_ < 640) & (g[..., 0] < .1)).astype('u1')      # old red ground beside the cloth
        sm = cv2.erode(cv2.morphologyEx((a[..., 0] > .4).astype('u1'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))), np.ones((1, 1), 'u1')); low |= ((cv2.dilate(sm, np.ones((3, 3), 'u1')) == 0) & (x_ > 972) & (x_ < 1250) & (y_ > 200) & (y_ < 560)).astype('u1')      # crumbs round the head of the far stick
        q = cv2.GaussianBlur(cv2.morphologyEx(low, cv2.MORPH_OPEN, np.ones((3, 3), 'u1')).astype('f4'), (0, 0), 1)[..., None]; o = o * (1 - q) + (n + gr) * q
        o = o * (1 - bx) + (x * g + (n + gr) * (1 - g)) * bx
    return (o, a, b) if full else o
if __name__ == '__main__':
    if sys.argv[2] == 'look':
        r = []
        for k in map(int, sys.argv[4:]): o, a, b = pic(k, True); r.append(np.vstack([enc(o), np.repeat(a, 3, 2) * 255])[::2, ::2])
        cv2.imwrite(sys.argv[3], np.hstack(r)[:, :, ::-1]); sys.exit()
    a, b = int(sys.argv[3]), int(sys.argv[4]); rn = np.random.default_rng(a)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '11', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', sys.argv[2]], stdin=subprocess.PIPE)
    for k in range(a, b): p.stdin.write(np.clip(enc(pic(k)) + rn.uniform(0, 1, (H, W, 1)), 0, 255).astype('u1').tobytes())
    p.stdin.close(); p.wait()
