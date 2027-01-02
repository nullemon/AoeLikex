"""Version 3, the picture without letters.  python picture.py <work folder> changes | <first> <last> | join
changes: draws the five changes between scenes that are new; <first> <last>: a piece of the film; join: pieces -> clean.mp4"""
import os, subprocess, sys, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']; from plan import *
sys.argv, A = ['x', 'none'], sys.argv
import trans as X
WORK = A[1]; W, H = 1920, 1080; C_ = '-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv'.split(); ss = X.ss
def at(**k):      # where the scenes stand for a change that is drawn with the clock of version 1
    for n, a in k.items(): f, s, c, fl = SRC[n]; X.SRC[n] = (f, s, c, a, fl)
    X.cache.clear()
def T4(t, t0=604, n=16):      # the rider with the torch, as in trans.py, over moving pictures on both sides to the end
    u = (t - t0) / (n - 1.); e = -.42 + 1.85 * u; a, b = X.g('N', t), X.g('S', t); U, VV, H_ = X.U, X.VV, X.H; tt = 635 + 15 * u
    wob = .035 * np.sin(VV * 5 + tt * .7) + .05 * (VV - .5); d = U - e - wob; x = X.over(a, b, 1 - ss(d, -.10, .10))
    body = ss(d, -.30, -.10) * (1 - ss(d, .07, .24)) * ss(VV, -.15, .22); x = X.over(x, X.col(20, 11, 7), np.clip(body * 1.02, 0, 1))
    fl = .9 + .12 * np.sin(t * 2.3) + .07 * np.sin(t * 5.1); P, Y = e + .04, .20 + .02 * np.sin(t * 1.3); m = X.noise(8, 7, 9, 4)[:, int(900 - (tt - 634) * 38):][:, :W]; fy = np.clip((Y + .10 - VV), 0, 1)
    flame = np.exp(-((U - P + fy * .28 + (m - .5) * .09) * W / H) ** 2 / (2 * (.055 - .04 * np.clip(fy * 2, 0, 1)) ** 2)) * ss(VV, -.14, .12) * (1 - ss(VV, Y + .06, Y + .17)) * (.55 + .9 * m)
    return x + X.col(255, 150, 52) * (X.glow(P, Y, .34) * .30 * fl)[..., None] + X.col(255, 176, 78) * (X.glow(P, Y, .11) * .8 * fl)[..., None] + X.col(255, 214, 140) * (cv2.GaussianBlur(flame.astype('f4'), (0, 0), 7) * 2.4 * fl)[..., None]
def T12(t):     # the light behind the giant floods everything; out of the same light the quiet drum, which is soon clear
    w = X.col(255, 240, 216)
    if t < 1294: return X.bloom(X.g('L', t), ss(t, 1275, 1294) ** 1.5, .52, .30, w, .10)
    return X.bloom(X.g('Q', t), (1 - ss(t, 1287, 1303)) ** 1.5, .33, .05, w, .10)
# name: places in the clock of the function, clock = film + shift
DRAW = dict(T2=(X.T2, dict(C=240, E=442), 442 - 408), T4=(T4, dict(N=492, S=608), 0), T5=(X.T5, dict(S=626, A=742), 742 - 724), T9=(X.T9, dict(U=992, V=1054), 1054 - 996), T12=(T12, dict(L=1174, Q=1294), 1294 - 1232))
def enc(f, crf='7', preset='ultrafast'): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', preset, '-crf', crf, '-g', '48', *C_, f], stdin=subprocess.PIPE)
def changes(only):
    for n, (f, k, sh) in DRAW.items():
        if only and n not in only: continue
        a, b, _ = CHANGE[n]; at(**k)
        for s in k: X.load(s, a + sh - 2, b + sh + 2)
        p = enc(f'{WORK}/{n}.mp4'); r = np.random.default_rng(5)
        for t in range(a, b): p.stdin.write(np.clip(np.clip(f(t + sh), 0, 1) ** (1 / 2.2) * 255 + r.uniform(0, 1, (H, W, 1)), 0, 255).astype('u1').tobytes())
        p.stdin.close(); p.wait(); print(n, b - a, flush=True)
def read(f, s, n, fl=''):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={s}:end_frame={s + n},setpts=PTS-STARTPTS,{fl}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    for k in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: raise SystemExit(f'{f}: no picture {s + k}')
        yield np.frombuffer(b, 'u1').reshape(H, W, 3)
    p.stdout.close(); p.wait()
def clip(n, p, k): f, s, c, fl = SRC[n]; assert p + k <= c, (n, p, k); return read(f, s + p, k, fl)
def level(t):      # fades from and to black
    v = 1.
    if 78 <= t < 110: v = ss(t, 77, 106)
    if 1255 <= t < 1268: v = 1 - ss(t, 1254, 1267)
    if 1730 <= t < 1764: v = 1 - ss(t, 1730, 1763)
    return v
def pieces():      # the film as a row of pieces: (first, last, generator)
    ch = sorted((a, b, n, f) for n, (a, b, f) in CHANGE.items()); out = []
    for a, b, n, f in ch: out.append((a, b, (lambda f=f, n=n, a=a, b=b: read(f'{K}between/{f}.mp4' if f else f'{WORK}/{n}.mp4', 0, b - a))))
    for a, b, n, p in CUT:
        q = a
        for x, y, *_ in ch + [(b, b)]:
            x_ = min(max(x, q), b)
            if x_ > q: out.append((q, x_, (lambda n=n, p=p + q - a, k=x_ - q: clip(n, p, k) if n else (np.zeros((H, W, 3), 'u1') for _ in range(k)))))
            q = max(q, min(y, b))
    for k in range(len(NAMES)):      # the drum remembers: at each stroke its sand leaps, then the dark takes it
        a = N0 + k * NL; p, c = (5, 19) if k % 2 == 0 else (47, 11)
        def g(p=p, c=c):
            i = 0
            for x in clip('D', p, c): yield (x * max(0., float(1 - ss(i, 3, c - 1)) if c < 15 else float(1 - ss(i, 3, 17)))).astype('u1'); i += 1
            for _ in range(NL - c): yield np.zeros((H, W, 3), 'u1')
        out.append((a, a + NL, g))
    out.sort(key=lambda q: q[0]); t = 0
    for a, b, _ in out: assert a == t, (a, t); t = b
    assert t == END; return out
def film(a0, b0):
    p = enc(f'{WORK}/piece_{a0:04d}.mp4')
    for a, b, g in pieces():
        if b <= a0 or a >= b0: continue
        for t, x in enumerate(g(), a):
            if t >= b0: break
            if t < a0: continue
            v = level(t); p.stdin.write((x if v >= 1 else np.round(x * float(v)).astype('u1')).tobytes())
    p.stdin.close(); p.wait(); print('piece', a0, b0, flush=True)
if __name__ == '__main__':
    if A[2] == 'changes': changes(A[3:])
    elif A[2] == 'check': [print(a, b) for a, b, _ in pieces()]
    elif A[2] == 'join': f = sorted(glob.glob(WORK + '/piece_*.mp4')); open(WORK + '/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in f)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', WORK + '/list.txt', '-c', 'copy', WORK + '/clean.mp4'], check=True)
    else: film(int(A[2]), int(A[3]))
