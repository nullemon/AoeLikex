"""Version 2 of "The Drum", the pictures. python film_v2.py part out.mp4 | python film_v2.py one 1210,1250 prefix        run from the top folder of the repository; twelve parts, join them with ffmpeg concat"""
import sys, subprocess, numpy as np, cv2; ARG = sys.argv[:]; sys.argv = ['x', 'none']; sys.path.insert(0, 'tools/film/drum')
import trans as X; from trans import W, H, LIN, ss, U, VV, zoom, load, cache, col
LT = 'docs/trailers/drum/kit/letters/'; cv2.setNumThreads(1)
PIECE = {}
def film(name, f, s, n, flt=''): PIECE[name] = (f, s, n, flt)
film('v1', 'docs/trailers/drum/version-1.mp4', 0, 1534); film('C', X.M + 'gate-whole-clouds.mp4', 0, 204, X.WG); film('E', 'docs/trailers/drum/kit/E.mp4', 0, 96, X.WG); film('S', X.M + 'intro-new.mp4', 290, 124); film('D', 'docs/trailers/drum/kit/01.mp4', 0, 262); film('N', X.M + 'intro-new.mp4', 720, 132); film('R', 'docs/trailers/drum/kit/08m.mp4', 0, 44); film('U', 'docs/trailers/drum/kit/06.mp4', 0, 96); film('V', 'docs/trailers/drum/kit/07n.mp4', 0, 72); film('L', 'docs/trailers/drum/kit/09.mp4', 0, 120); film('F', 'docs/trailers/drum/kit/12.mp4', 0, 36); film('Q', 'docs/trailers/drum/kit/11m.mp4', 0, 36); film('T', 'docs/trailers/drum/kit/13-without-letters.mp4', 0, 168)
# first picture, last + 1, piece, picture of the piece at the start
CUT = [(0, 140, 'C', 6), (140, 200, 'v1', 402), (200, 252, 'E', 32), (252, 276, None, 0), (276, 348, 'D', 141), (348, 468, 'N', 8), (468, 504, None, 0), (504, 606, 'S', 4), (606, 816, 'v1', 724), (816, 828, 'R', 23), (828, 852, None, 0), (852, 900, 'U', 14), (900, 912, 'R', 23), (912, 936, None, 0), (936, 984, 'V', 0), (984, 1104, 'L', 4), (1104, 1140, 'F', 0), (1140, 1176, 'Q', 0), (1176, 1344, 'T', 0), (1344, 1392, None, 0), (1392, 1464, 'D', 60)]
PARTS = [(0, 110), (110, 252), (252, 348), (348, 504), (504, 660), (660, 852), (852, 984), (984, 1104), (1104, 1200), (1200, 1290), (1290, 1392), (1392, 1464)]
def where(t): return next(c for c in CUT if c[0] <= t < c[1])
def src(t):
    a, b, p, s = where(t)
    if p is None: return None
    i = s + t - a
    if p == 'L' and i > 84: i = 84 + (i - 84) * .5      # the giant comes through the wall at half speed
    return p, i
def fetch(ts):
    need = {}
    for t in ts:
        q = src(t)
        if q: p, i = q; need.setdefault(p, set()).update((int(np.floor(i)), int(np.ceil(i))))
    for p, k in need.items():
        for lo, hi in runs(sorted(k)):
            f, s, n, flt = PIECE[p]; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"trim=start_frame={s + lo}:end_frame={s + hi + 1},setpts=PTS-STARTPTS,{flt}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", '-vsync', '0', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(raw, 'u1').reshape(-1, H, W, 3)
            for j in range(len(x)): cache[p, lo + j] = x[j]
def runs(k):
    o = [[k[0], k[0]]]
    for q in k[1:]:
        if q - o[-1][1] <= 3: o[-1][1] = q
        else: o.append([q, q])
    return o
def pic(t):
    q = src(t)
    if q is None: return np.zeros((H, W, 3), 'f4')
    p, i = q; a = int(np.floor(i)); k = i - a
    if k < .01: return LIN[cache[p, a]]
    A, B = cache[p, a], cache[p, a + 1]; g = lambda z: cv2.resize(cv2.cvtColor(z, cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); big = lambda f: cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.5), (W, H)) * 2
    f, b = big(D.calc(g(A), g(B), None)), big(D.calc(g(B), g(A), None)); gx, gy = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4')); w = lambda z, v, s: cv2.remap(LIN[z], gx - v[..., 0] * s, gy - v[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return w(A, f, k) * (1 - k) + w(B, b, 1 - k) * k
_png = {}
def letter(x, name, cy, width, a, z=1., cx=.5, light=1., soft=26, dark=.75, show=1.):      # the letters lie on the picture with a soft dark air around them
    if a <= 0: return x
    if name not in _png: _png[name] = cv2.cvtColor(cv2.imread(LT + name + '.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype('f4') / 255
    p = _png[name]; s = width * z / p.shape[1]; M = np.float32([[s, 0, cx * W - s * p.shape[1] / 2], [0, s, cy * H - s * p.shape[0] / 2]]); q = cv2.warpAffine(np.dstack([p[..., :3] * p[..., 3:], p[..., 3]]), M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC); q = np.clip(q, 0, 1); al = q[..., 3:]
    if dark: sh = np.clip(cv2.GaussianBlur(al[..., 0], (0, 0), soft) * 1.7 + cv2.GaussianBlur(al[..., 0], (0, 0), 5) * .8, 0, 1)[..., None]; x = x * (1 - sh * dark * a)
    c = np.where(al > .004, q[..., :3] / np.maximum(al, .004), 0) ** 2.2 * light; return x * (1 - al * a) + c * al * a
_r = np.random.default_rng(12); EM = np.c_[_r.uniform(0, 1, 90), _r.uniform(0, 1.2, 90), _r.uniform(.05, .16, 90), _r.uniform(0, 6.3, 90), _r.uniform(.8, 2.6, 90), _r.uniform(.5, 1.4, 90)]
def embers(x, t, a, n=90):      # glowing sparks that rise slowly
    if a <= 0: return x
    e = np.zeros((H // 2, W // 2), 'f4'); s = t / 24.
    for px, py, v, ph, r, sp in EM[:n]:
        y = (py - v * s) % 1.2 - .1; xx_ = px + .018 * np.sin(ph + s * 1.7 * sp) + .006 * np.sin(ph * 3 + s * 4.1); b = (.5 + .5 * np.sin(ph * 5 + s * 6 * sp)) * .7 + .3; cv2.line(e, (int(xx_ * W * 2), int(y * H * 2)), (int((xx_ + .002 * np.cos(ph + s * 3)) * W * 2), int((y + .006) * H * 2)), float(b * r), max(1, int(r * .7)), cv2.LINE_AA, 2)
    e = cv2.resize(cv2.GaussianBlur(e, (0, 0), .7) + 1.6 * cv2.GaussianBlur(e, (0, 0), 5), (W, H)); return x + e[..., None] * np.array((1., .36, .08), 'f4') * a * .55
def card(x, t, t0, t1, rows):      # black card: the letters stand there with the drum, and come slowly nearer
    x = embers(x, t, 1. * float(ss(t, t0, t0 + 3)) * (1 - float(ss(t, t1 - 3, t1))), 60); glow = np.exp(-(((U - .5) / .42) ** 2 + ((VV - .5) / .24) ** 2))[..., None] * np.array((.060, .024, .010), 'f4'); x = x + glow * float(ss(t, t0, t0 + 2))
    for name, cy, w, at in rows:
        if t >= at: hit = np.exp(-(t - at) / 3.2); x = letter(x, name, cy, w, min(1, (t - at + 1) / 2.), 1 + .0011 * (t - t0), light=1.5 + 1.3 * hit, dark=0)
    return x
def shake(x, t, t0, amp, d):
    if t < t0: return x
    u = (t - t0) / 24.; k = amp * np.exp(-u / d)
    if k < .4: return x
    return zoom(x, 1 + 2.6 * k / W, dx=k * (np.sin(u * 61) + .6 * np.sin(u * 97 + 1)) / 1.6 / W, dy=k * (np.cos(u * 73 + .5) + .6 * np.sin(u * 109)) / 1.6 / H)
def frame(t):
    x = pic(t)
    if t < 252:
        x = x * float(ss(t, -2, 16)); a = float(ss(t, 104, 118)) * (1 - float(ss(t, 156, 168)))
        if a > 0: x = letter(x * (1 - a * .55 * ss(VV, .55, .80)[..., None]), 'c1', .80, 1540, a, 1 + .0006 * (t - 104), dark=.8, soft=34, light=1.9)
    elif 348 <= t < 354: x = x * float(ss(t, 346, 354))
    elif 468 <= t < 504: x = card(x, t, 468, 504, (('c2', .40, 1480, 468), ('c3', .61, 1480, 480)))
    elif 816 <= t < 828: x = zoom(x, 1.05 + .004 * (t - 816), .35, .6)
    elif 828 <= t < 852: x = card(x, t, 828, 852, (('c4', .5, 1640, 828),))
    elif 852 <= t < 900: x = shake(x, t, 864, 11, .16)
    elif 900 <= t < 912: x = zoom(x, 1.42 + .006 * (t - 900), .18, .62)
    elif 912 <= t < 936: x = card(x, t, 912, 936, (('c5', .5, 1700, 912),))
    elif 936 <= t < 984: x = shake(x, t, 948, 15, .18)
    elif 984 <= t < 1104:
        for a, b, d in ((1000, 7, .12), (1022, 11, .13), (1044, 30, .34)): x = shake(x, t, a, b, d)
        x = X.bloom(x, ss(t, 1086, 1103) ** 1.3, .52, .30, col(255, 240, 216), .10)
    elif 1104 <= t < 1140: x = X.bloom(x, (1 - ss(t, 1102, 1120)) ** 1.3, .50, .30, col(255, 240, 216), .10)
    elif 1176 <= t < 1344:
        d = float(ss(t, 1190, 1214)); v = (1 - .36 * np.exp(-1.15 * (((U - .5) / .62) ** 2 + ((VV - .42) / .62) ** 2)))[..., None]; x = x * (1 - d * v) * (1 - d * np.array((-.06, .02, .12), 'f4'))      # evening falls round the name
        x = embers(x, t, d * .9); z = 1 + .035 * float(1 - np.exp(-(t - 1200) / 40.)) if t >= 1200 else 1
        gl = lambda a: 1.45 + 1.3 * np.exp(-max(0, t - a) / 7.)
        x = letter(x, 'sun', .245, 330, float(ss(t, 1198, 1212)), z, light=gl(1200)); x = letter(x, 'name', .50, 1500, float(ss(t, 1200, 1210)), z, light=gl(1201), soft=40, dark=.8); x = letter(x, 'sub', .645, 860, float(ss(t, 1226, 1242)), z, light=1.25)
        x = x * (1 - float(ss(t, 1330, 1343)))
    elif 1344 <= t < 1392: x = card(x, t, 1344, 1392, (('wish', .5, 1440, 1344),)) * (1 - float(ss(t, 1384, 1392)))
    elif t >= 1392: x = x * float(ss(t, 1390, 1400)) * (1 - float(ss(t, 1430, 1447)))
    return x
def out(x, r): return np.clip(np.clip(x, 0, 1) ** (1 / 2.2) * 255 + r.uniform(0, 1, (H, W, 1)) * (x.max() > 0), 0, 255).astype('u1')
if __name__ == '__main__':
    r = np.random.default_rng(5)
    if ARG[1] == 'one':
        ts = [int(q) for q in ARG[2].split(',')]; fetch(ts)
        for t in ts: cv2.imwrite(f'{ARG[3]}{t}.png', out(frame(t), r)[..., ::-1])
    else:
        a, b = PARTS[int(ARG[1])]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', ARG[2]], stdin=subprocess.PIPE)
        for c in range(a, b, 32):
            ts = range(c, min(b, c + 32)); cache.clear(); fetch(ts)
            for t in ts: p.stdin.write(out(frame(t), r).tobytes())
        p.stdin.close(); p.wait(); print('part', ARG[1], a, b)
