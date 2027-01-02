"""Version 7, the pictures.   python film.py <work> one 60,300,... <prefix>  |  part <first> <last> <out.mp4>      (from the top folder of the repository)
<work> holds what version 6 holds (map/ ridge/ let/ steam.png) and nightF.mp4 (version 5, night.py), v1.mp4 (version 1, joint.py)."""
import sys, os, subprocess, numpy as np, cv2
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); ARG = sys.argv[:]; import cut7; sys.modules['cut6'] = cut7      # the tools of version 6, with the table of this film
import importlib.util; _s = importlib.util.spec_from_file_location('film6', H_ + '/../v6/film.py'); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F)
from cut7 import *; f1, pic, crop, zoom, shake, card, BL, X, col, embers, letter, U, VV, W, H = F.f1, F.pic, F.crop, F.zoom, F.shake, F.card, F.BL, F.X, F.col, F.embers, F.letter, F.U, F.VV, F.W, F.H; K = F.K; WK = ARG[1]
C = F.CLIP; C['night'] = (WK + '/nightF.mp4', 5, 96, ''); C['legends'] = (K + '01.mp4', 6, 40, ''); C['conch'] = (F.M + 'intro-new.mp4', 785, 60, ''); C['petals'] = (K + 'E.mp4', 34, 48, X.WG); C['dawn'] = (K + '03m.mp4', 38, 60, ''); C['ele'] = (K + '04w.mp4', 0, 24, ''); C['sticks'] = (K + '08m.mp4', 0, 24, '')
C['fa'] = (K + '05w.mp4', 40, 6, ''); C['fb'] = (K + '07n.mp4', 56, 6, ''); C['fc'] = (K + '04w.mp4', 40, 6, ''); C['fd'] = (K + '06.mp4', 25, 6, ''); C['one'] = (WK + '/v1.mp4', 1234, 264, '')
def legend(t):      # one name for one stroke: always the same rings of sand on the round skin, and they stay as long as the name
    k = max(j for j in range(6) if t >= HIT[j]); i = t - HIT[k]; x = pic('legends', min(i, 39)); x = zoom(np.ascontiguousarray(x), 1.06 + .03 * k + .006 * i + .05 * np.exp(-i / 1.8), .5, .5); dark = f1(i, 2, 9)
    x = x * (1 - .22 * dark) * (1 - .66 * dark * np.exp(-(((U - .5) / .52) ** 4 + ((VV - .53) / .165) ** 4)))[..., None]; x = x * (1.12 + 1.0 * np.exp(-i / 2.)); x = embers(x, t, .8, 70)
    hit = np.exp(-i / 3.); wd = (1060, 1300, 1260, 1480, 1700, 1420)[k]; x = letter(x, f'r{k + 1}', .485, wd, f1(i, -1, 2), 1 + .07 * np.exp(-i / 2.2) + .0016 * i, light=1.75 + 1.3 * hit, soft=34, dark=.9)
    return shake(letter(x, f'y{k + 1}', .655, 360, f1(i, 1, 4), 1 + .0016 * i, light=1.7, soft=24, dark=.9), t, HIT[k], 12 + 3 * k, .12)
def frame(t):
    n, a, b = next(s for s in SEG if s[1] <= t < s[2]); i = t - a; flash = lambda g, d=1.4: 1 + g * np.exp(-i / d)
    if n in ('black', 'end'): return BL()
    if n == 'wall': return shake(crop(pic(n, i), 1000 - i, 560, 1560 - 3 * i, .35), t, 20, 9, .12) * f1(i, -2, 4)
    if n == 'night': return shake(pic(n, i), t, 102, 7, .10) * f1(i, -2, 4)
    if n == 'gate': return pic(n, i) * f1(i, -3, 3)
    if n == 'storm': return shake(pic(n, i), t, 354, 8, .14)
    if n == 'ridge': return F.ridge(i)
    if n == 'card1': return shake(card(BL(), t, a, b, (('defend', .40, 1480, a), ('repel', .61, 1480, a + 12))), t, a + 12 * (i >= 12), 7, .2)
    if n == 'dawn': return X.bloom(pic(n, i), f1(t, b - 14, b) ** 1.4, .24, .30, col(255, 222, 170), .10)
    if n == 'map': return X.bloom(F.map_(round(i * 101 / 83)), (1 - f1(t, a - 2, a + 11)) ** 1.4, .24, .30, col(255, 222, 170), .10)
    if n == 'ele': return shake(pic(n, i), t, a, 7, .14) * flash(.35)
    if n == 'eye': return crop(pic(n, i * .9), 1330 + 1.2 * i, 560, 900 - 3 * i)
    if n == 'cav': return shake(pic(n, i), t, a, 9, .12)
    if n == 'gun': return crop(pic(n, i), 610 + .8 * i, 640, 900 - 4 * i)
    if n in ('drumA', 'drumB'): return shake(zoom(pic(n, i), (1.05 if n == 'drumA' else 1.35) + .008 * i, .30, .62), t, a, 9, .2)
    if n in ('card2', 'card3'): return shake(card(BL(), t, a, b, (('king', .5, 1640, a),) if n == 'card2' else (('field', .5, 1700, a),)), t, a, 8, .2)
    if n == 'volley': return shake(pic(n, i), t, a + 4, 14, .16)
    if n == 'smoke': return shake(pic(n, i), t, a + 2, 17, .18)
    if n in ('fa', 'fb', 'fc', 'fd'): return shake(zoom(pic(n, i), 1.08 + .012 * i, .5, .5), t, a, 12, .2)
    if n == 'legends': return legend(t)
    if n == 'sticks': return zoom(pic(n, i), 1.04 + .006 * i, .6, .35)
    if n == 'crack': return shake(crop(pic(n, i), 900, 560, 1400 - 9 * i, .4), t, a, 2.2, 9)
    if n == 'cta':
        x = embers(BL(), t, 1., 70) + np.exp(-(((U - .5) / .42) ** 2 + ((VV - .48) / .26) ** 2))[..., None] * np.array((.060, .024, .010), 'f4') * f1(i, -1, 3); z = 1 + .0009 * i; x = letter(x, 'soon', .34, 1060, f1(i, -1, 2), z, light=1.5 + 1.3 * np.exp(-i / 3.2), dark=0); x = letter(x, 'wish', .555, 1240, f1(i, 11, 14), z, light=1.5 + 1.1 * np.exp(-max(0, i - 12) / 4.), dark=0); return F.steam(x, .5, .755, 176, f1(i, 12, 16)) * (1 - f1(i, 54, 60))
    if n == 'studio': return pic(n, i) * (1 - f1(i, 27, 38))
    return pic(n, i)
if __name__ == '__main__':
    r = np.random.default_rng(5)
    def put(t): return np.clip(np.round(np.clip(frame(t), 0, 1) ** (1 / 2.2) * 255), 0, 255).astype('u1') if 1026 <= t < 1290 else F.out(frame(t), r)      # version 1 stays as it is, without new grain
    if ARG[2] == 'one':
        for t in map(int, ARG[3].split(',')): cv2.imwrite(f'{ARG[4]}{t:04d}.jpg', put(t)[..., ::-1], [1, 92])
    else:
        a, b = int(ARG[3]), int(ARG[4]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-threads', '1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', ARG[5]], stdin=subprocess.PIPE)
        for t in range(a, b): p.stdin.write(put(t).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('part', a, b, flush=True)
