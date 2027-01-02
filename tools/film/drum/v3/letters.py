"""Version 3, the letters on the film.  python letters.py <work folder> <out.mp4> <sound.wav> [first last]    or:  look <jpg> picture picture ...
clean.mp4 (picture.py) + gold letters -> the film. TEXTS: (first picture, last, lines, height of the capitals, place from above 0..1). Every text comes and goes in 6 pictures."""
import os, subprocess, sys, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from plan import *; import gold as GO
W, H = 1920, 1080
TEXTS = [(36, 84, ['TWO THOUSAND YEARS', 'OF HISTORY'], 98, .47), (324, 378, ['KINGDOMS ROSE'], 128, .155), (424, 468, ['EMPIRES WERE FORGED'], 92, .885), (624, 678, ['POWER WAS', 'CHALLENGED'], 112, .18), (1644, 1740, ['NOW, HISTORY IS', 'YOURS TO COMMAND'], 100, .17)]
NCAP, YCAP = 112, 74
def name(s, n, y):
    a = stack(GO.gold([(n, NCAP)], cy=.46, track=.10), GO.gold([(y, YCAP)], cy=.632, track=.12)); return stack(a, GO.gold([(s, 56)], cy=.335, track=.30)) if s else a
def stack(a, b): k = b[..., 3:]; o = k + a[..., 3:] * (1 - k); return np.concatenate([(b[..., :3] * k + a[..., :3] * a[..., 3:] * (1 - k)) / np.maximum(o, 1e-4), o], -1)
ss = lambda x, a, b: float((lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)))
def push(l, z): return l if abs(z - 1) < 1e-4 else cv2.warpAffine(l, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .48 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR if z < 1 else cv2.INTER_CUBIC)
_c = {}
def once(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def ground():      # behind the name: the dark skin of the drum with the rings of its sand, as if engraved; hardly seen
    y, x = np.mgrid[0:H, 0:W].astype('f4'); r = np.hypot(x - W / 2, (y - H * .46)) / H; a = np.arctan2(y - H * .46, x - W / 2); h = np.zeros((H, W), 'f4')
    for i, R in enumerate((.30, .335, .50, .535, .72, .755)): h += np.exp(-((r - R) / .0032) ** 2)
    for R, n in ((.418, 48), (.628, 72), (.845, 96)): h += .9 * np.exp(-((np.hypot((r - R) / .045, np.sin(a * n / 2) * .9) - .62) / .10) ** 2) * (abs(r - R) < .07)
    for R, n in ((.318, 120), (.518, 180), (.738, 260)): h += .7 * np.exp(-((r - R) / .006) ** 2) * (np.cos(a * n) > .2)
    h = cv2.GaussianBlur(h, (0, 0), 1.3); gy, gx = np.gradient(h); e = (-gx * .7 - gy) * 1.0; f = np.exp(-(r / .62) ** 2); z = np.random.default_rng(2).normal(0, 1, (H, W)).astype('f4'); z = cv2.GaussianBlur(z, (0, 0), 2.2) * 2.2
    b = np.array([30, 17, 9], 'f4') * (.25 + 1. * f)[..., None]; return np.clip(b * (1 + .07 * z[..., None]) + (e * 62 * (.22 + f))[..., None] * np.array([1, .68, .36], 'f4'), 0, 255)
def dust(x, t):      # a few grains of gold in the light
    r = np.random.default_rng(8); o = x
    for i in range(16):
        q = r.random(6); k = ss(t, 6 + 10 * q[4], 40 + 30 * q[4]) * (.45 + .55 * np.sin(q[3] * 6 + t * (.03 + .03 * q[5])) ** 2); px = (.12 + .76 * q[0] + .00022 * t * (q[2] - .5)) * W; py = (.20 + .62 * q[1] - .00042 * t * (.4 + q[5])) * H; s = 1.5 + 1.6 * q[2]; i0, j0 = int(py), int(px); m = 14
        if not (m < i0 < H - m and m < j0 < W - m): continue
        yy, xx = np.mgrid[i0 - m:i0 + m, j0 - m:j0 + m]; g = np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * s * s)) * 105 * k; o[i0 - m:i0 + m, j0 - m:j0 + m] += g[..., None] * np.array([1, .74, .36], 'f4')
    return o
def title(t):      # t: pictures since the last stroke
    x = once('ground', ground) * (.12 + .88 * ss(t, 0, 46)); x = dust(x.copy(), t); z = 1.035 - .035 * (1 - np.exp(-t / 38.))
    l = once('logo', lambda: GO.logo(1560, .40, .8)); k = ss(t, -2, 12); l = push(l, z)
    if 14 < t < 62: u = np.linspace(0, W, W, dtype='f4')[None]; c = -200 + (t - 14) * 50; l = l.copy(); l[..., :3] += (1 - l[..., :3]) * (np.exp(-((u + .35 * np.arange(H)[:, None] - c) / 95) ** 2) * (l[..., :3].max(-1) > .35))[..., None] * .55
    x = GO.over(x, l, k)
    a = ss(t, 24, 36); b = ss(t, 42, 54)
    if a > 0: x = GO.over(x, once('l1', lambda: GO.gold([('TWO MILLENNIA. YOUR COMMAND.', 59)], cy=.570, track=.10)), a)
    if b > 0: x = GO.over(x, once('l2', lambda: GO.gold([('A STRATEGY GAME BY KANG WAY GAMES', 47)], cy=.70, track=.10)), b)
    return np.round(x.astype('f4') * (1 - ss(t, 142, 165))).astype('u1')
def frame(t, x):
    for a, b, lines, cap, cy in TEXTS:
        if a <= t < b: k = ss(t, a - 1, a + 6) * (1 - ss(t, b - 7, b)); l = once(lines[0], lambda: GO.gold([(q, cap) for q in lines], cy=cy)); x = GO.over(x, push(l, 1 + .00028 * (t - a)), k)
    if N0 <= t < N0 + NL * len(NAMES): i, j = divmod(t - N0, NL); l = once(('n', i), lambda: name(*NAMES[i])); x = GO.over(x, push(l, 1 + .0011 * j), ss(j, 0, 7) * (1 - .0 * j))
    if t >= STROKE['title']: x = title(t - STROKE['title'])
    return x
def read(f, a=0, n=None):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={a}' + (f':end_frame={a + n}' if n else '') + ',setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, 'u1').reshape(H, W, 3)
ENC = '-c:v libx264 -profile:v high -preset slow -bf 2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv'.split()
def clip_of(work, t):
    return next(read(work + '/clean.mp4', t, 1))
if __name__ == '__main__':
    if sys.argv[1] == 'look':
        work, out = sys.argv[2:4]; r = [cv2.resize(frame(int(t), clip_of(work, int(t))), (960, 540), interpolation=cv2.INTER_AREA)[:, :, ::-1] for t in sys.argv[4:]]; r += [r[0] * 0] * (len(r) % 2); cv2.imwrite(out, np.vstack([np.hstack(r[i:i + 2]) for i in range(0, len(r), 2)]), [1, 90]); sys.exit()
    work, out, wav = sys.argv[1:4]; crf = os.environ.get('CRF', '21')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', *ENC, '-crf', crf, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for t, x in enumerate(read(work + '/clean.mp4')): p.stdin.write(frame(t, x).tobytes())
    p.stdin.close(); p.wait(); print(t + 1, 'pictures')
