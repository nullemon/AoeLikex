"""The Drum: real film transitions in place of the plain dissolves. Every scene is taken clean (no two pictures shine through each other).
python trans.py work all | T1 T2 ...   -> docs/trailers/drum/kit/between/<name>.mp4 ; run from the top folder of the repository; needs numpy, opencv-python-headless, ffmpeg"""
import cv2, numpy as np, subprocess, sys, zlib
cv2.setNumThreads(1); W, H = 1920, 1080
M = 'docs/film/intro-mend/'; WG = 'colorbalance=rs=.02:bs=-.03:rm=.03:bm=-.05:rh=.03:bh=-.06,'
# name: file, first picture in the file, number, place in the film, filter
SRC = dict(D=('docs/trailers/drum/kit/01.mp4', 0, 262, 0, ''), C=(M + 'gate-whole-clouds.mp4', 0, 204, 256, WG), E=('docs/trailers/drum/kit/E.mp4', 0, 96, 430, WG),
 N=(M + 'intro-new.mp4', 720, 132, 514, ''), S=(M + 'intro-new.mp4', 290, 124, 618, ''), A=('docs/trailers/drum/kit/03m.mp4', 0, 104, 734, ''), W=('docs/trailers/drum/kit/04w.mp4', 0, 48, 838, ''),
 G=('docs/trailers/drum/kit/05w.mp4', 0, 72, 886, ''), U=('docs/trailers/drum/kit/06.mp4', 0, 96, 958, ''), V=('docs/trailers/drum/kit/07n.mp4', 0, 72, 1054, ''), R=('docs/trailers/drum/kit/08m.mp4', 0, 44, 1126, ''),
 L=('docs/trailers/drum/kit/09.mp4', 0, 120, 1170, ''), Q=('docs/trailers/drum/kit/11m.mp4', 0, 36, 1294, ''), F=('docs/trailers/drum/kit/12.mp4', 0, 36, 1330, ''), T=('docs/trailers/drum/kit/13.mp4', 0, 168, 1366, ''))
LIN = (np.arange(256) / 255.).astype('f4') ** 2.2
cache = {}
def load(n, a, b):                          # film pictures a..b of a scene, linear light
    f, s, c, at, flt = SRC[n]; a = max(a, at); b = min(b, at + c - 1); i0 = s + a - at; i1 = s + b - at + 1
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"trim=start_frame={i0}:end_frame={i1},setpts=PTS-STARTPTS,{flt}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(p, 'u1').reshape(-1, H, W, 3)
    for k in range(len(x)): cache[n, a + k] = x[k]
def g(n, t):
    at, c = SRC[n][3], SRC[n][2]; t = min(max(t, at), at + c - 1)
    return LIN[cache[n, t]]
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); U, VV = xx / W, yy / H
lum = lambda x: x @ np.array([.2126, .7152, .0722], 'f4')
col = lambda *c: np.array(c, 'f4') / 255. if 0 else (np.array(c, 'f4') / 255.) ** 2.2
over = lambda bg, c, a: bg * (1 - a[..., None]) + c * a[..., None]
def zoom(x, z, cx=.5, cy=.5, dx=0., dy=0., border=cv2.BORDER_REFLECT_101):
    return cv2.warpAffine(x, np.float32([[z, 0, cx * W * (1 - z) + dx * W], [0, z, cy * H * (1 - z) + dy * H]]), (W, H), flags=cv2.INTER_CUBIC if z > 1.001 else cv2.INTER_LINEAR, borderMode=border)
def zoomblur(x, z0, z1, cx, cy, n=12):      # the shutter stays open while the camera rushes in
    return sum(zoom(x, z0 + (z1 - z0) * (k + .5) / n, cx, cy) for k in range(n)) / n
def panblur(x, d0, d1, n=None):             # a swift turn of the camera
    n = n or int(np.clip(abs(d1 - d0) * W / 9, 3, 48)); return sum(zoom(x, 1., dx=d0 + (d1 - d0) * (k + .5) / n) for k in range(n)) / n
def noise(seed, sx, sy, oct_=5, pad=2):      # large soft clouds; can be moved by reading another window
    r = np.random.default_rng(seed); o = np.zeros((H * 1, W * pad), 'f4'); a = 1.; tot = 0
    for k in range(oct_):
        n = r.random((int(sy * 2 ** k) + 2, int(sx * pad * 2 ** k) + 2)).astype('f4'); o += a * cv2.resize(n, (W * pad, H), interpolation=cv2.INTER_CUBIC); tot += a; a *= .52
    return o / tot
def grains(t, n, seed, t0, hue, size=1., g_=.0, spread=1.):   # sand that flies at the lens: near grains large and soft, far ones small and sharp; t in pictures since the blow
    r = np.random.default_rng(seed); cov = np.zeros((H, W), 'f4'); lay = [np.zeros((H, W), 'f4') for _ in range(4)]
    ang = r.uniform(0, 2 * np.pi, n); rad = np.sqrt(r.random(n)) * spread; z = r.uniform(.25, 5., n); v = r.uniform(.18, .34, n); br = r.uniform(.45, 1., n)
    run = lambda u: 15 * (1 - np.exp(-max(u, 0) / 12.)); D0, D1 = run(t - t0), run(t - t0 - .16)
    for i in range(n):
        d = z[i] - v[i] * D0
        if d < .07 or d > 4.4: continue
        x = .5 + .33 * np.cos(ang[i]) * rad[i] / d; y = .55 + .5 * np.sin(ang[i]) * rad[i] / d + g_ * (t - t0) ** 2
        R = size * 2.6 / d * (.6 + .8 * br[i])
        if x < -.1 or x > 1.1 or y < -.1 or y > 1.1: continue
        k = 0 if R < 4 else 1 if R < 9 else 2 if R < 20 else 3; d2 = z[i] - v[i] * D1
        p = (int(x * W * 8), int(y * H * 8)); q = (int((.5 + (x - .5) * d / d2) * W * 8), int((.55 + (y - .55) * d / d2) * H * 8))
        cv2.line(lay[k], q, p, float(br[i]), max(1, int(2 * min(R, 42))), cv2.LINE_AA, 3)
    for k, b in enumerate((1.2, 3.2, 8., 15.)): cov = 1 - (1 - cov) * (1 - np.clip(cv2.GaussianBlur(lay[k], (0, 0), b), 0, 1) * (.85, .8, .7, .5)[k])
    return cov
def glow(x0, y0, s, asp=W / H): return np.exp(-(((U - x0) * asp) ** 2 + (VV - y0) ** 2) / (2 * s * s))
def petals(t, n, seed, side=1):              # marigold and rose petals thrown before the lens
    r = np.random.default_rng(seed); A = np.zeros((H, W), 'f4'); Cc = np.zeros((H, W, 3), 'f4')
    P = [col(226, 112, 22), col(238, 150, 34), col(196, 40, 52), col(196, 62, 66), col(240, 168, 52)]
    o = sorted(((r.uniform(0, 1) ** 1.6, r.random(8)) for _ in range(n)), key=lambda q: q[0])
    for near, q in o:                         # near 0 far .. 1 close
        sz = 10 + 190 * near ** 1.8; sp = .035 + .085 * near; u = (t + 13 * (q[0] - .5)) * sp; x = .5 + side * u + (q[1] - .5) * .9; y = -.15 + 1.25 * q[2] + .25 * u + .03 * np.sin(q[3] * 6 + t * .5)
        if not (-.25 < x < 1.25): continue
        m = np.zeros((H // 2, W // 2), 'f4'); an = q[4] * 360 + t * (18 * q[5] + 5); fl = .35 + .6 * abs(np.sin(q[6] * 6 + t * .33)); c = (int(x * W / 2), int(y * H / 2)); ax = (max(2, int(sz / 2)), max(1, int(sz / 2 * .62 * fl)))
        cv2.ellipse(m, c, ax, an, 0, 360, 1., -1, cv2.LINE_AA); bl = .6 + 13 * near ** 1.8
        x0, x1 = max(0, c[0] - int(sz) - 50), min(W // 2, c[0] + int(sz) + 50); y0, y1 = max(0, c[1] - int(sz) - 50), min(H // 2, c[1] + int(sz) + 50)
        if x1 <= x0 or y1 <= y0: continue
        s = cv2.blur(cv2.GaussianBlur(m[y0:y1, x0:x1], (0, 0), bl), (max(1, int(sp * W / 2 * .5)), 1)); s = cv2.resize(s, ((x1 - x0) * 2, (y1 - y0) * 2), interpolation=cv2.INTER_LINEAR)
        sl = np.s_[y0 * 2:y1 * 2, x0 * 2:x1 * 2]; sh = (.55 + .4 * q[7]) * (.75 + .35 * fl); X_ = (xx[sl] - c[0] * 2) / sz; Y_ = (yy[sl] - c[1] * 2) / sz; a_ = np.deg2rad(an); lx = X_ * np.cos(a_) + Y_ * np.sin(a_); ly = (-X_ * np.sin(a_) + Y_ * np.cos(a_)) / (.62 * fl)
        form = np.clip(.95 - .42 * lx - .30 * ly + .35 * np.exp(-(ly * 3.2 + .3 * np.cos(lx * 2.2)) ** 2), .35, 1.5)[..., None]; s = s * (1 - .12 * near); Cc[sl] = over(Cc[sl], P[int(q[5] * 4.99)] * sh * form, s); A[sl] = A[sl] + s * (1 - A[sl])
    return Cc, A
# ---------------------------------------------------------------- the transitions
def T1(t):      # he strikes: the sand flies at the lens, closes the picture, and behind it stands the gate
    c = 262; x = g('D', t) if t < c else g('C', t); cov = grains(t, 6500, 3, 245, None, 1.5, .0005)
    n = noise(5, 5, 3)[:, int((t - 246) * 9):][:, :W]; k = ss(t, 250, 261) if t < c else 1 - ss(t, 260, 275)
    veil = np.clip(ss(n + k * 1.25, .78, 1.25), 0, 1) if k > 0 else 0 * U
    q = .55 if t < c else 1.; sand = over(np.broadcast_to(col(150, 104, 62), (H, W, 3)), col(214, 160, 100), np.clip((n - .3) * 1.5, 0, 1)) * (.62 + .25 * (1 - VV))[..., None]
    x = over(x, sand, veil); keep = ss(t, 247, 253) * (1 - ss(t, 268, 277)); return over(x, col(250, 205, 148) * .8, cov * keep * .9)
def T2(t):      # the camera rushes at the palace; the city throws flowers; it comes to rest before its festive elephant
    c = 442
    if t < c: e = lambda u: 1 + 1.15 * np.clip((u - 426) / 16, 0, 1) ** 3.2; x = zoomblur(g('C', t), e(t), e(t + .6), .5, .47)
    else: e = lambda u: 1 + .42 * np.clip(1 - (u - 442) / 15, 0, 1) ** 3; x = zoomblur(g('E', t), e(t), e(t + .6), .52, .5, 10)
    P, A = petals(t - c, 190, 11); return x * (1 - A[..., None]) + P * 1.12
def T3(t):      # the day goes: the sun leaves the wall, only blue is left, then the first fire
    k = ss(t, 494, 517); x = g('E', t); l = lum(x)[..., None]
    if t < 528:
        sweep = ss((1 - U) * .35 + (1 - VV) * .25 + k * 1.5, .55, 1.25)[..., None]; blue = (x * .35 + l * .65) * np.array([.30, .46, 1.], 'f4') * .5
        x = x * (1 - sweep) * np.array([1, 1 - .16 * k, 1 - .36 * k], 'f4') + blue * sweep; x = x * (1 - ss(t, 504, 521)) ** 1.4
    else: x = 0 * x
    return np.maximum(x, g('N', t)) if t < 527 else g('N', t)
def T4(t):      # a rider with a torch passes close to the lens; behind him the storm
    u = (t - 635.) / 15; e = -.42 + 1.85 * u; a, b = g('N', min(t, 639)), g('S', t)       # e: where he is, in picture widths
    wob = .035 * np.sin(VV * 5 + t * .7) + .05 * (VV - .5); d = U - e - wob; x = over(a, b, 1 - ss(d, -.10, .10))
    body = ss(d, -.30, -.10) * (1 - ss(d, .07, .24)) * (.0 + 1. * ss(VV, -.15, .22)); x = over(x, col(20, 11, 7), np.clip(body * 1.02, 0, 1))
    fl = .9 + .12 * np.sin(t * 2.3) + .07 * np.sin(t * 5.1); X, Y = e + .04, .20 + .02 * np.sin(t * 1.3)
    n = noise(8, 7, 9, 4)[:, int(900 - (t - 634) * 38):][:, :W]; fy = np.clip((Y + .10 - VV), 0, 1)
    flame = np.exp(-((U - X + fy * .28 + (n - .5) * .09) * W / H) ** 2 / (2 * (.055 - .04 * np.clip(fy * 2, 0, 1)) ** 2)) * ss(VV, -.14, .12) * (1 - ss(VV, Y + .06, Y + .17)) * (.55 + .9 * n)
    x = x + col(255, 150, 52) * (glow(X, Y, .34) * .30 * fl)[..., None] + col(255, 176, 78) * (glow(X, Y, .11) * .8 * fl)[..., None] + col(255, 214, 140) * (cv2.GaussianBlur(flame.astype('f4'), (0, 0), 7) * 2.4 * fl)[..., None]
    return x
def T5(t):      # the night closes round the last light; then the sun opens the land from the horizon
    c = 742
    if t < c: k = ss(t, 726, 742); d = np.hypot((U - .665) * W / H, VV - .5); return g('S', t) * (1 - ss(d, 1.45 * (1 - k) + .02, 1.45 * (1 - k) + .6))[..., None] * (1 - ss(t, 736, 742.5)) 
    x = g('A', t); p = (t - c + 1) / 19.; d = np.hypot((U - .17) * W / H * .62, (VV - .56) * 1.3); m = ss(p * 1.9 - d, .0, .75)[..., None]; e = ss(p, 0, 1)
    night = (x * .3 + lum(x)[..., None] * .7) * np.array([.20, .30, .62], 'f4') * .22 * ss(p, -.15, .35)
    y = night * (1 - m) + x * m * (1 + (1 - e) * np.array([.28, .0, -.30], 'f4'))
    return y + col(255, 184, 110) * (np.exp(-((U - .17) * 1.1 / (.10 + .6 * e)) ** 2 - ((VV - .565) / np.where(VV < .565, .035 + .30 * e, .02 + .10 * e)) ** 2) * .5 * np.sin(np.pi * min(p * .95 + .05, 1)))[..., None]
def bloom(x, k, x0, y0, c, s0=.08, s1=1.1):    # the light of the sun itself floods the lens; k 0..1
    a = np.clip(1.35 * k * np.exp(-(((U - x0) * W / H) ** 2 + (VV - y0) ** 2) / (2 * (s0 + s1 * k) ** 2)) + ss(k, .55, 1) * .55, 0, .985); b = cv2.GaussianBlur(x, (0, 0), 1 + 26 * k) if k > .03 else x
    return over(x * (1 - .6 * k) + b * (.6 * k) + b * .5 * k, c, a)
def T6(t):      # the light of the rising sun grows over the land and lies on the war elephant
    w = col(255, 218, 160)
    return bloom(g('A', t), (.93 * ss(t, 818, 839) ** 1.4), .25, .42, w, .06, .62) if t < 838 else bloom(g('W', t), (.93 * (1 - ss(t, 837, 856)) ** 1.4), .22, .36, w, .06, .62)
def whip(a, b, t, c, n0, n1, fb=lambda x: x):              # one swift turn of the camera from the first picture to the second, as if they stood side by side
    e = lambda u: float(ss(u, c - n0, c + n1)); P, Qq = g(a, min(t, c - 1)), fb(g(b, max(t, c))); s0, s1 = e(t - .1), e(t + .5); n = int(np.clip((s1 - s0) * W / 7, 1, 64)); o = 0
    if s1 - s0 < 1e-5: return P if t < c else Qq
    S_ = np.concatenate([P, Qq], 1); w = 220; m = np.linspace(0, 1, 2 * w, dtype='f4')[None, :, None]; m = m * m * (3 - 2 * m)      # a soft seam
    l, r_ = S_[:, W - w:W].copy(), S_[:, W:W + w].copy(); S_[:, W - w:W + w] = np.concatenate([l, l[:, ::-1]], 1) * (1 - m) + np.concatenate([r_[:, ::-1], r_], 1) * m
    for k in range(n):
        q = (s0 + (s1 - s0) * (k + .5) / n) * W; i = int(q); f = q - i; o = o + S_[:, i:i + W] * (1 - f) + S_[:, min(i + 1, W):min(i + 1, W) + W] * f
    return o / n
def warm(x, k, m): return x * (1 + k * (np.array(m, 'f4') - 1))
def T7(t): return whip('W', 'G', t, 886, 6, 6)
def T8(t): k = 1 - ss(t, 964, 984); return whip('G', 'U', t, 958, 7, 8, lambda x: warm(x, k, (1.03, 1.06, .88)))
def smoke(x, t, t0, k, seed, side=1):           # the smoke of the volley rolls over the lens, thick and soft
    n = noise(seed, 4, 2.6)[:, int(W * .9 - (t - t0) * 16):][:, :W]; n2 = noise(seed + 1, 9, 6, 4)[:, int(W * .95 - (t - t0) * 26):][:, :W]; n = .7 * n + .3 * n2
    a = ss(k * 1.55 + (n - .5) * .8 + (U - 1) * .55 * side - .02, .15, 1.0); sh = .90 + .16 * (n2 - .5) + .10 * (.5 - VV); return over(x, col(212, 198, 186) * sh[..., None], a)
def T9(t):
    if t < 1054: return smoke(g('U', t), t, 1036, ss(t, 1036, 1055), 21)
    return smoke(g('V', t), t, 1036, 1 - ss(t, 1052, 1068), 21)
def T10(t):     # he runs right at us: cut on the beat into the drum
    if t < 1126: e = lambda u: 1 + .20 * np.clip((u - 1117) / 9, 0, 1) ** 2.4; return zoomblur(g('V', t), e(t), e(t + .6), .50, .52, 8)
    x = g('R', t); k = (1 - ss(t, 1126, 1136)); x = warm(x, k, (.93, .95, 1.10)); return zoomblur(x, 1 + .07 * k, 1 + .07 * (1 - ss(t + .6, 1126, 1136)), .6, .6, 6)
def T11(t):     # the same warm light carries on from the drum to the wall
    if t < 1170: return zoomblur(g('R', t), 1 + .10 * np.clip((t - 1162) / 8, 0, 1) ** 2.2, 1 + .10 * np.clip((t + .6 - 1162) / 8, 0, 1) ** 2.2, .45, .55, 6)
    k = 1 - ss(t, 1170, 1184); return zoom(warm(g('L', t), k, (1.28, 1.22, 1.10)), 1 + .05 * k, .5, .5)
def T12(t):     # the light behind the giant floods everything; silence; out of the same light the quiet drum
    w = col(255, 240, 216)
    if t < 1294: return bloom(g('L', t), ss(t, 1274, 1293) ** 1.3, .52, .30, w, .10)
    return bloom(g('Q', t), (1 - ss(t, 1292, 1308)) ** 1.3, .33, .05, w, .10)
def T13(t):     # a breath of sunlight, very soft
    w = col(250, 240, 224)
    return bloom(g('Q', t), (.52 * ss(t, 1314, 1331)), .33, .03, w, .10) if t < 1330 else bloom(g('F', t), (.52 * (1 - ss(t, 1329, 1348))), .36, .10, w, .10)
def T14(t):     # the flag stays where it is, the world behind it opens
    u = ss(t, 1352, 1366) ** 1.4; x = g('F', t) if t < 1366 else None
    f1, f2, z = (.545, .155), (.365, .33), 1.5
    if t < 1366: x = cv2.warpAffine(x, np.float32([[1 + (z - 1) * u, 0, W * ((f1[0] + (f2[0] - f1[0]) * u) - f1[0] * (1 + (z - 1) * u))], [0, 1 + (z - 1) * u, H * ((f1[1] + (f2[1] - f1[1]) * u) - f1[1] * (1 + (z - 1) * u))]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    else: x = g('T', t)
    return x
TR = dict(T1=(T1, 246, 278, 'DC'), T2=(T2, 424, 462, 'CE'), T3=(T3, 492, 530, 'EN'), T4=(T4, 634, 654, 'NS'), T5=(T5, 724, 764, 'SA'), T6=(T6, 816, 858, 'AW'), T7=(T7, 879, 893, 'WG'), T8=(T8, 950, 984, 'GU'),
 T9=(T9, 1034, 1070, 'UV'), T10=(T10, 1116, 1138, 'VR'), T11=(T11, 1161, 1186, 'RL'), T12=(T12, 1272, 1311, 'LQ'), T13=(T13, 1314, 1329 + 19, 'QF'), T14=(T14, 1350, 1368, 'FT'))
def run(n):
    f, a, b, s = TR[n]
    for c in s: load(c, a, b)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f'docs/trailers/drum/kit/between/{n}.mp4'], stdin=subprocess.PIPE)
    r = np.random.default_rng(zlib.crc32(n.encode()))
    for t in range(a, b): p.stdin.write(np.clip(np.clip(f(t), 0, 1) ** (1 / 2.2) * 255 + r.uniform(0, 1, (H, W, 1)), 0, 255).astype('u1').tobytes())
    p.stdin.close(); p.wait(); print(n, b - a)
if __name__ == '__main__':
    for n in (TR if sys.argv[1] == 'all' else sys.argv[1:]): run(n)
