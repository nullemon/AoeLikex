"""Trailers 9 and 10, the pictures.   python film9.py <cut9 | cut10> <work> one 60,300,... <prefix>  |  part <first> <last> <out.mp4>  |  sheet <step> <out.jpg>     (from the top folder)
<work>: map/ ridge/ n14/ (version 6), night9.mp4 (night9.py), let/ (version 6 and letters9.py), gp/g1.mp4 g4.mp4 g8.mp4 (real game, docs/trailers/gameplay2/parts at 24 pictures a second), steam.png"""
import sys, os, subprocess, importlib, importlib.util, numpy as np, cv2
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); CUT, WK = sys.argv[1:3]; ARG = sys.argv[3:]; T = importlib.import_module(CUT); sys.path.insert(0, H_ + '/../v7'); import cut7; sys.modules['cut6'] = cut7; sys.argv = ['film', WK, 'none']
_s = importlib.util.spec_from_file_location('film6', H_ + '/../v6/film.py'); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F); import wide9; wide9.make(F)
f1, pic, crop, zoom, shake, card, BL, X, col, embers, letter, U, VV, W, H, K, M, LIN, ss, once = (getattr(F, n) for n in 'f1 pic crop zoom shake card BL X col embers letter U VV W H K M LIN ss once'.split())
C = F.CLIP; IN = M + 'intro-new.mp4'; L8 = K + '13-without-letters.mp4'; G = WK + '/gp/'
C.update(justme=(WK + '/v8/a11_justme.mp4', 28, 210, ''), play=(WK + '/v8/a10_order.mp4', 28, 180, ''), drummer=(WK + '/night9.mp4', 36, 90, ''), conch=(IN, 767, 78, ''), gate=(M + 'gate-whole-clouds.mp4', 14, 70, X.WG), petals=(K + 'E.mp4', 34, 60, X.WG), dawn=(K + '03m.mp4', 10, 94, ''), storm=(IN, 296, 110, ''), ele=(K + '04w.mp4', 0, 48, ''), cav=(K + '05w.mp4', 0, 72, ''), gun=(K + '06.mp4', 0, 22, ''), volley=(K + '06.mp4', 22, 40, ''), smoke=(K + '07n.mp4', 10, 50, ''), day=(K + '08m.mp4', 0, 44, ''), wall=(K + '09.mp4', 0, 120, ''), legends=(K + '01.mp4', 6, 40, ''), banner=(K + '12.mp4', 0, 36, ''), army=(L8, 18, 150, ''), studio=(K + '01.mp4', 47, 38, ''), g1=(G + 'g1.mp4', 0, 124, ''), g4=(G + 'g4.mp4', 0, 96, ''), g8=(G + 'g8.mp4', 0, 180, ''))
# ---------------------------------------------------------------- the map of the game, and a hand that draws on it with ink
SC = 2; RED, INK = (.055, .075, .42), (.05, .06, .085)      # blue, green, red: what the ink leaves of the light
def curve(P, n=260):      # a soft line through points
    P = np.array(P, float); t = np.linspace(0, 1, len(P)); from_ = np.linspace(0, 1, n); from scipy.interpolate import PchipInterpolator as Q; c = np.stack([Q(t, P[:, k])(from_) for k in (0, 1)], -1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L = np.arange(0, s[-1], 1.); return np.stack([np.interp(L, s, c[:, k]) for k in (0, 1)], -1)
class Sheet:
    def __init__(s): s.a = np.zeros((H * SC, W * SC), 'u1'); s.b = np.zeros_like(s.a)
    def line(s, P, red=False, w=3.): cv2.polylines(s.b if red else s.a, [np.round(np.array(P) * SC * 16).astype('i4')], False, 255, max(1, round(w * SC)), cv2.LINE_AA, 4)
    def way(s, P, p, red=True, w=3.4, dash=15, gap=9, head=True, fade=1., p0=0.):
        c = curve(P); n = int(len(c) * np.clip(p, 0, 1)); t = Sheet() if fade < 1 else s
        for a in range(int(len(c) * p0), n, dash + gap):
            if min(a + dash, n) - a > 2: t.line(c[a:min(a + dash, n)], red, w)
        if head and n > 16: d = c[n - 1] - c[n - 14]; d /= np.linalg.norm(d); q = np.array([-d[1], d[0]]); e = c[n - 1] + d * 7; t.line([e - d * 17 + q * 10, e, e - d * 17 - q * 10], red, w)
        if fade < 1: s.a = np.maximum(s.a, (t.a * fade).astype('u1')); s.b = np.maximum(s.b, (t.b * fade).astype('u1'))
    def fort(s, x, y, k=1.):
        R = lambda *q: s.line([(x + a * k, y + b * k) for a, b in q], False, 2.6)
        for a in (-34, 18): R((a, 20), (a, -20), (a - 3, -20), (a - 3, -28), (a + 2, -28), (a + 2, -24), (a + 6, -24), (a + 6, -28), (a + 11, -28), (a + 11, -24), (a + 15, -24), (a + 15, -28), (a + 19, -28), (a + 19, -20), (a + 16, -20), (a + 16, 20))
        R((-18, -8), (-12, -8), (-12, -13), (-5, -13), (-5, -8), (5, -8), (5, -13), (12, -13), (12, -8), (18, -8)); R((-40, 20), (40, 20)); R((-7, 20), (-7, 8), (-4, 3), (0, 1), (4, 3), (7, 8), (7, 20)); R((26, -28), (26, -46), (41, -41), (26, -36))
    def tent(s, x, y, k=1.): s.line([(x - 15 * k, y + 10 * k), (x, y - 13 * k), (x + 15 * k, y + 10 * k), (x - 15 * k, y + 10 * k)], False, 2.6); s.line([(x, y - 13 * k), (x, y + 10 * k)], False, 1.8)
    def lay(s, im):
        r = np.ascontiguousarray(im.copy())
        for m, c in ((s.a, INK), (s.b, RED)):
            ys, xs = np.nonzero(m)
            if len(ys): y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; k = (cv2.GaussianBlur(m[y0:y1, x0:x1], (0, 0), 1.1).astype('f4') / 255 * .88)[..., None]; r[y0:y1, x0:x1] = r[y0:y1, x0:x1] * (1 - k) + r[y0:y1, x0:x1] * np.array(c[::-1], 'f4') * k
        return r
def table(im, lx, ly, wd, th, ro, warm=.35):      # a camera over the table, see map_ in version 6
    th, ro = np.radians(th), np.radians(ro); FF = W * 1.15; dist = FF * wd / W; R = np.array([[np.cos(ro), -np.sin(ro), 0], [np.sin(ro), np.cos(ro), 0], [0, 0, 1]]); P = np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]], float); q = np.c_[P - [lx, ly], np.zeros(4)] @ R.T @ np.array([[1, 0, 0], [0, np.cos(th), 0], [0, -np.sin(th), 1]]).T; zc = dist + q[:, 2]; S = np.c_[W / 2 + FF * q[:, 0] / zc, H / 2 + FF * q[:, 1] / zc]
    x = np.clip(cv2.warpPerspective(im, cv2.getPerspectiveTransform((P * SC).astype('f4'), S.astype('f4')), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(.012, .007, .004)), 0, None); bl = cv2.GaussianBlur(x, (0, 0), 5); a = np.clip(np.abs(VV - .52) * 2.1 - .62, 0, 1)[..., None] * .9; x = x * (1 - a) + bl * a
    lit = .40 + .82 * np.exp(-(((U - .40) / .55) ** 2 + ((VV - .45) / .60) ** 2)); return x * lit[..., None] * np.array([1.10, .95, .74], 'f4') + np.exp(-(((U + .02) / .5) ** 2 + ((VV + .05) / .6) ** 2))[..., None] * np.array([.14, .066, .018], 'f4') * warm
PAPER = lambda: once('paper', lambda: cv2.resize(LIN[cv2.imread(WK + '/map/m052.jpg')[..., ::-1]], (W * SC, H * SC), interpolation=cv2.INTER_AREA))
FX, FY = 880, 560; ease = lambda x, a, b: f1(x, a, b)
SOUTH = [(470, 880), (590, 800), (700, 700), (800, 640), (862, 604)]; STOP = .74; TURN = [(742, 672), (700, 590), (712, 480), (780, 420), (850, 440), (876, 498)]; EAST = [(1290, 770), (1180, 720), (1090, 640), (1000, 590), (938, 566)]
def map9(t, second):
    s = Sheet(); s.fort(FX, FY)
    if not second:
        i = t - 396; cl = T.CLICK[1] - 396; go = ease(i, 30, cl + 6) ** .9 * STOP; s.way(SOUTH, min(go, STOP), fade=1. - .72 * ease(i, cl + 2, cl + 12))
        if i >= cl: s.way(TURN, ease(i, cl + 2, cl + 32) * .62)
        x = table(s.lay(PAPER()), 760 + .22 * i, 640 - .28 * i, 1120 - 1.1 * i, 30 - .05 * i, -3 + .014 * i)
        return x
    i = t - 642; cl = T.CLICK[3] - 642; s.way(SOUTH, STOP, fade=.28); s.way(TURN, .62 + .38 * ease(i, 0, 20)); s.way(EAST, ease(i, 20, cl + 6)); return table(s.lay(PAPER()), 905 + .3 * i, 575, 900 - 1.6 * i, 24, 2.2 - .02 * i)
def ring(t):
    i = t - 552; s = Sheet(); cx, cy = 880, 560
    for a, b, k in ((-26, 4, .9), (4, -12, 1.), (30, 8, .85), (2, 18, .8)): s.tent(cx + a, cy + b, k)
    cut = ease(i, 20, 26); s.way([(430, 470), (560, 520), (700, 515), (826, 550)], 1., red=False, w=3., head=False, fade=1 - .55 * cut)
    if i >= 18: k = ease(i, 17, 21); k2 = ease(i, 20, 24); s.line([(634 - 20, 520 - 20), (634 - 20 + 40 * k, 520 - 20 + 40 * k)], True, 6); s.line([(634 + 20, 520 - 20), (634 + 20 - 40 * k2, 520 - 20 + 40 * k2)], True, 6) if k2 > 0 else 0
    p = ease(i, 26, 56)
    if p > 0:
        for sg in (1, -1): a = np.linspace(np.radians(90), np.radians(90 + sg * 176), 40); s.way(np.c_[cx + 128 * np.cos(a), cy + 92 * np.sin(a)], p, w=4.2, head=p < .99)
    hit = np.exp(-max(i - 56, 0) / 4.) * (i >= 56); x = table(s.lay(PAPER()), 800 + 1.2 * min(i, 60), 545 + .2 * min(i, 60), 1000 - 3.6 * i, 27, -2 + .03 * i); return shake(x * (1 + .5 * hit), t, 608, 8, .18)
# ---------------------------------------------------------------- pictures
def legend(t):
    k = max(j for j in range(len(T.HIT)) if t >= T.HIT[j]); i = t - T.HIT[k]; r, y, wd = T.NAMES[k]; x = pic('legends', min(i, 39)); x = zoom(np.ascontiguousarray(x), 1.06 + .04 * k + .0045 * i + .05 * np.exp(-i / 1.8), .5, .5); dark = f1(i, 2, 9)
    x = x * (1 - .22 * dark) * (1 - .66 * dark * np.exp(-(((U - .5) / .52) ** 4 + ((VV - .53) / .165) ** 4)))[..., None]; x = x * (1.05 + .8 * np.exp(-i / 2.)); hit = np.exp(-i / 3.)
    x = letter(x, r, .485, wd, f1(i, -1, 2), 1 + .07 * np.exp(-i / 2.2) + .0014 * i, light=1.75 + 1.3 * hit, soft=34, dark=.9); return shake(letter(x, y, .655, 360, f1(i, 1, 4), 1 + .0014 * i, light=1.7, soft=24, dark=.9), t, T.HIT[k], 12 + 3 * k, .12)
def frame(t):
    n, a, b = next(s for s in T.SEG if s[1] <= t < s[2]); i = t - a; L = b - a; fl = lambda g, d=1.4: 1 + g * np.exp(-i / d); nine = CUT == 'cut9'
    if n in ('black', 'end', 'end2'): return BL()
    if n == 'justme': return pic(n, i) * f1(i, -2, 5) * (1 - f1(i, 205, 209))      # after the end: one villager against an army (helper A, a11_justme)
    if n == 'wide': x = F.wide9(i, L); return x if nine else shake(x / max(float(ss(i, -1, 7)), 1e-3), t, a, 8, .2)
    if n == 'drummer': return shake(pic(n, i), t, a + 42, 9, .14) * (f1(i, -2, 5) if nine else 1)
    if n == 'conch': return pic(n, i if L > 70 else 12 + i)
    if n == 'gate': return pic(n, i * 65 / (L - 1)) * f1(i, -3, 4)
    if n == 'petals': return pic(n, i)
    if n == 'dawn': return pic(n, (93 if nine else 90) * i / (L - 1))
    if n == 'map1': return map9(t, False) * f1(i, -2, 4)
    if n == 'map2': return map9(t, True)
    if n == 'ring': return ring(t)
    if n == 'storm': return shake(pic(n, 12 + i if nine else 40 + i), t, a, 7, .14)
    if n == 'ridge': y = i * .6; q = int(y); k = y - q; return F.ridge(q) if k < .05 or q + 1 > 35 else F.ridge(q) * (1 - k) + F.ridge(min(q + 1, 35)) * k
    if n in ('ele', 'eleB'): return shake(pic('ele', i * (.8 if L > 30 else 1) + (30 if n == 'eleB' else 0)), t, a, 7, .14) * fl(.25)
    if n == 'eye': return crop(pic('ele', 24 + i * .75), 1330 + 1.1 * i, 560, 900 - 3 * i)
    if n in ('cav', 'cavB'): return shake(pic('cav', i + (7 if n == 'cav' else 50)), t, a, 8, .12)
    if n == 'gun': return crop(pic(n, i * 20 / (L - 1)), 610 + .5 * i, 640, 900 - 2.4 * i)
    if n == 'drumA': return shake(zoom(pic('day', min(22 + i, 43)), 1.05 + .006 * i, .30, .62), t, a, 9, .2)
    if n == 'drumB': return shake(zoom(pic('day', 22 + i), 1.35 + .008 * i, .30, .62), t, a, 9, .2)
    if n == 'sticks': return pic('day', min(i, 21))
    if n == 'ranks': return shake(pic('army', 0 + i), t, a, 9, .2)
    if n == 'volley': return shake(pic(n, i), t, a + 4, 14, .16)
    if n == 'smoke': return shake(pic(n, i), t, a + 2, 15, .18)
    if n == 'guards': return pic('wall', 18 + i * .6)
    if n == 'crack': return shake(pic('wall', 46 + i), t, a, 6, .3)
    if n == 'breach': return shake(pic('wall', 64 + (i if i < 8 else 8 + (i - 8) * (46 / (L - 9)))), t, a, 20, .30)
    if n == 'banner': return pic(n, i * .85)
    if n == 'play': return shake(pic(n, i), t, 1224, 8, .16)      # a player gives the order (helper A, a10_order): box 1178, order 1208, shots 1212, the wall falls 1223
    if n in ('king', 'field'): x = pic('g1' if n == 'king' else 'g8', (56 if n == 'king' else 92) + i); d = f1(i, 1, 6); hit = np.exp(-i / 3.2); return shake(letter(x * (1 - .55 * d * np.exp(-((VV - .5) / .17) ** 4))[..., None], n, .5, 1640 if n == 'king' else 1700, f1(i, -1, 2), 1 + .0011 * i, light=1.6 + 1.3 * hit, soft=30, dark=.9), t, a, 8, .2)
    if n == 'legends': return legend(t)
    if n == 'army': return pic(n, i * .5 if nine else 6 + i)
    if n == 'title':
        x = pic('army', 72 + .6 * i if nine else 54 + i); d = f1(i, 0, 8); hit = np.exp(-i / 4.); y = x * (1 - .42 * d); y = letter(y, 'sun', .245, 150, f1(i, 2, 8), 1, light=1.5, dark=.6); y = letter(y, 'name', .51, 1500, f1(i, -1, 3), 1 + .05 * np.exp(-i / 2.5) + .0006 * i, light=1.7 + 1.4 * hit, soft=36, dark=.9); return shake(letter(y, 'subrt', .655, 880, f1(i, 12, 20), 1 + .0006 * i, light=1.8, soft=24, dark=.9), t, a, 14, .25)
    if n == 'tag': return card(BL(), t, a, b, (('like', .43, 1560, a), ('until', .60, 620, a + 42))) * (1 - f1(t, b - 5, b))
    if n == 'card4': return shake(card(BL(), t, a, b, (('n16', .41, 860, a), ('n69', .58, 900, a + 24))), t, a + 24 * (i >= 24), 8, .2)
    if n == 'cta': return F.steam(card(BL(), t, a, b, (('soon', .35, 760, a), ('wish', .54, 1180, a + 12))), .5, .72, 150, f1(i, 12, 18)) * (1 - f1(t, b - 5, b))
    if n == 'studio': return shake(pic(n, i) * f1(i, -2, 3) * (1 - f1(t, b - 8, b)), t, a, 7, .2)
    raise KeyError(n)
def final(t):
    x = frame(t); r = np.random.default_rng(t); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('f4'), (0, 0), .8); y = np.clip(np.nan_to_num(x), 0, 1) ** (1 / 2.2); y = y + g[..., None] * .0065 * (.4 + y.mean(-1, keepdims=True)) + r.uniform(-.5, .5, (H, W, 1)) / 255; return (np.clip(y, 0, 1) * 255 + .5).astype('u1')
if __name__ == '__main__' and ARG:
    if ARG[0] == 'one':
        for t in map(int, ARG[1].split(',')): cv2.imwrite(f'{ARG[2]}{t:04d}.jpg', final(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if ARG[0] == 'part':
        a, b, o = int(ARG[1]), int(ARG[2]), ARG[3]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-bf', '2', '-g', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', o], stdin=subprocess.PIPE)
        for t in range(a, b): p.stdin.write(final(t).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('part', a, b, flush=True)
