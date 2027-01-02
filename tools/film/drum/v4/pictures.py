"""python3 tools/film/drum/v4/pictures.py trans <work> [T2 ...] | film <work> <land without letters> out.mp4 [small] [from to]     from the top folder of the repository
trans: the changes between scenes that stand nearer to each other than in version 1 (functions of trans.py, other places). film: cuts, letters, one encoding."""
import os, sys, subprocess, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.dirname(H_)]
from cut import *
W, H = 1920, 1080
def trans(work, names):
    import trans as T
    for n in names or TRANS:
        src = dict(T.SRC); T.cache.clear()
        for s, p in TRANS[n][0].items(): q = list(T.SRC[s]); q[3] = p; T.SRC[s] = tuple(q)
        _p = subprocess.Popen
        class P(_p):
            def __init__(s, a, **k): super().__init__(a[:-1] + [f'{work}/{n}.mp4'] if a[-1].endswith(f'between/{n}.mp4') else a, **k)
        subprocess.Popen = P; T.run(n); subprocess.Popen = _p; T.SRC.clear(); T.SRC.update(src)
def frames(f, a, n, flt):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS,{flt}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); k = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        k += 1; yield np.frombuffer(b, 'u1').reshape(H, W, 3)
    assert k == n, (f, a, n, k)
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0.), 1.))
def texts():
    from gold import gold, logo
    sh = lambda l, dx, dy=0: np.roll(l, (int(dy * H), int(dx * W)), (0, 1))
    # layer, first picture, pictures it takes to come, last picture + 1, pictures it takes to go (0: with the cut)
    return [(gold([('BUILD YOUR CITY', 120)], .125), 294, 8, 342, 6), (gold([('RAISE YOUR ARMY', 120)], .125), 630, 8, 678, 0), (sh(gold([('LEAD THEM', 88), ('TO WAR', 88)], .20), .275), 678, 6, 719, 2),
            (gold([('16 LEGENDS', 104)], .11), 1050, 8, 1106, 6), (gold([('69 BATTLES', 104)], .248), 1062, 8, 1106, 6)], (logo(1560, .115), gold([('A STRATEGY GAME', 66)], .24)), gold([('KANG WAY GAMES', 66)], .645)
def film(work, land, out, small=False, a=0, b=END):
    from gold import over, reveal
    T_, TI, KW = texts(); C = '-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv'.split(); rng = np.random.default_rng(4)
    vf = 'scale=' + ('854:480:' if small else '') + 'out_color_matrix=bt709:out_range=tv,format=yuv420p'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', vf, '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast' if small else 'slow', '-crf', '23' if small else os.environ.get('CRF', '15'), '-threads', '2', *C, '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    black = np.zeros((H, W, 3), 'u1')
    for p, q, f, s, flt in SEG:
        if q <= a or p >= b: continue
        s += max(0, a - p); p = max(p, a); q = min(q, b)
        if f and f[0] == '@': f = land if f == '@LAND' else f'{work}/{f[1:]}.mp4'
        for t, x in zip(range(p, q), frames(f, s, q - p, flt) if f else (black for _ in range(q - p))):
            if 1182 <= t < 1206: x = np.clip(x * (1 - ss(t + 1, 1182, 1206)) + rng.uniform(0, 1, (H, W, 1)) * .8, 0, 255).astype('u1')      # the land goes dark under the name
            for l, t0, c, t1, o in T_:
                if t0 <= t < t1: x = over(x, reveal(l, (t - t0 + 1) / c) if t - t0 < c else l, min(1, (t1 - t) / (o + 1)) if o else 1)
            if t >= 1110:
                dy = int(round(ss(t, 1182, 1224) * .235 * H))      # the name comes down into the middle of the dark
                for l, t0, c in ((TI[0], 1110, 22), (TI[1], 1134, 12)):
                    if t >= t0: l = reveal(l, (t - t0 + 1) / c) if t - t0 < c else l; x = over(x, np.roll(l, dy, 0) if dy else l)
                if t >= 1206: x = over(x, reveal(KW, (t - 1205) / 12) if t < 1217 else KW)
            if t >= 1272: x = np.clip(x * (1 - ss(t + 1, 1272, END)) + .5, 0, 255).astype('u1')      # the last half second goes to black
            enc.stdin.write(x.tobytes())
    enc.stdin.close(); assert enc.wait() == 0
if __name__ == '__main__':
    A = sys.argv
    if A[1] == 'trans': trans(A[2], A[3:])
    else: film(A[2], A[3], A[4], 'small' in A, *([int(v) for v in A[-2:]] if A[-1].isdigit() else []))
