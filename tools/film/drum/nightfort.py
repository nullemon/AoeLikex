"""The great fort of the conch scene stands behind the night drummer, still dark, a few lamps on the stair (the owner, 2 January). python nightfort.py in.mp4 out.mp4 conch-film.mp4 [only,n,...]"""
import cv2, sys, subprocess, numpy as np
W, H = 1920, 1080; src, dst, film = sys.argv[1:4]; only = [int(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
def rd(f, a, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; return np.frombuffer(p, 'u1').reshape(-1, H, W, 3)
ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda x: (x.astype('f4') / 255) ** 2.2
X = rd(src, 0, 262); P = lin(rd(film, 806, 1)[0])                     # picture 86 of the conch scene: the fort dark, the first lamps on the stair
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VV = yy / H
# how the camera of the drummer moves: followed by the far torches on the right
far_ = lambda k: cv2.GaussianBlur(cv2.resize(X[k], (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype('f4') @ np.array((.6, 0, .4), 'f4'), (0, 0), 2)      # the far lamps and people on the right: the camera swings up with every stroke
def trk(k, R, tx0=.63, tx1=.965, ty0=.30, ty1=.49):
    a = far_(R)[int(ty0 * H / 2):int(ty1 * H / 2), int(tx0 * W / 2):int(tx1 * W / 2)]; r = cv2.matchTemplate(far_(k)[:int(.86 * H / 2), int((tx0 - .033) * W / 2):], a, cv2.TM_CCOEFF_NORMED); r = np.where(np.isfinite(r), r, -1); _, c, _, m = cv2.minMaxLoc(r)
    px = py = 0.
    if 0 < m[0] < r.shape[1] - 1 and 0 < m[1] < r.shape[0] - 1:
        f = lambda a_, b_, c_: .5 * (a_ - c_) / (a_ - 2 * b_ + c_ + 1e-9); x_, y_ = m; px, py = f(r[y_, x_ - 1], r[y_, x_], r[y_, x_ + 1]), f(r[y_ - 1, x_], r[y_, x_], r[y_ + 1, x_])
    return 2 * (m[0] + px - (int(tx0 * W / 2) - int((tx0 - .033) * W / 2))), 2 * (m[1] + py - int(ty0 * H / 2)), float(c)
b2 = np.array(trk(200, 150)); way = {}
for k in range(128, 262): a = trk(k, 150); b = trk(k, 200); way[k] = (a[0] - b2[0], a[1] - b2[1], a[2]) if a[2] >= b[2] else b
K = np.array(sorted(way)); dy = np.array([way[k][1] for k in K]); dx = np.array([way[k][0] for k in K]); c = np.array([way[k][2] for k in K]); ok = (c > .28) & (K < 260); REF = 200
if only: print('track', [(int(k), *[round(float(v), 1) for v in way[k][:2]], round(way[k][2], 2)) for k in K])
from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d as G1
def curve(v):      # exact while the lamps are seen; behind the flying sand, at the end, a calm line through the measured points; before the first and after the last one it goes on as it went
    u = v.copy(); q = (K >= 240) & (K < 260); u[q] = np.polyval(np.polyfit(K[q], v[q], 2), K[q]); t = np.arange(112, 262); f = np.interp(t, K[ok], u[ok]); f[t < 128] = u[0] + (t[t < 128] - 128) * (u[1] - u[0]); f[t > 259] = f[t == 259] + (t[t > 259] - 259) * (f[t == 259] - f[t == 258]); return f
cy, cx = curve(dy), curve(dx)
S = .80; HZ = .415                                                        # size of the fort, and where its foot stands in picture 200

def patch(x0, x1, y0, y1):      # the near torches are taken out of the hill
    a, b, c_, d = int(y0 * H), int(y1 * H), int(x0 * W), int(x1 * W); m = np.zeros((H, W), 'u1'); m[a:b, c_:d] = 1; q = cv2.inpaint(np.clip(P ** (1 / 2.2) * 255, 0, 255).astype('u1'), m, 9, cv2.INPAINT_TELEA); s_ = cv2.GaussianBlur(m.astype('f4'), (0, 0), 6)[..., None]; P[:] = P * (1 - s_) + lin(cv2.GaussianBlur(q, (0, 0), 3)) * s_
patch(.345, .445, .38, .62); patch(.064, .112, .0, .068); patch(.635, .70, .50, .62)
G = cv2.GaussianBlur(P, (0, 0), 2.2); far = np.array([.90, 1.0, 1.06], 'f4'); base = np.median(X[200][int(.06 * H):int(.16 * H), int(.5 * W):].reshape(-1, 3), 0); base = lin(base)
out = None if only else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', dst], stdin=subprocess.PIPE); rn = np.random.default_rng(2)
for k in range(262):
    if only and k not in only: continue
    if k < 112: o = X[k]
    else:
        x = lin(X[k]); sx, sy = cx[k - 112], cy[k - 112]; foot = HZ + sy / H
        u = .5 + (xx / W - .70 - sx / W) / S; v_ = .53 + (VV - foot) / S; lo = .5 + (0 - .74) / S; t_ = np.clip((.24 - u) / (.24 - lo), 0, 1); u = np.where(u < .24, .24 - .235 * (1 - (1 - t_) ** 2) * .62 - .235 * .38 * t_, u); u = np.where(u > .97, 1.94 - u, u); v_ = np.where(v_ < .13, .13 - .126 * np.clip((.13 - v_) / .37, 0, 1) ** .9 , v_)      # to the left the far ridge and the clouds run on, no second fort
        bg = cv2.remap(G, (u * W).astype('f4'), (v_ * H).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) * far
        d = x[..., 2] - x[..., 0]; top = np.percentile(d[:, int(.3 * W):], 88, axis=1); sel = d >= (top[:, None] - 1e-4); sel[:, :int(.3 * W)] = False
        sky = np.stack([(x[..., h] * sel).sum(1) / np.maximum(sel.sum(1), 1) for h in range(3)], 1); sky = np.stack([G1(sky[:, h], 14) for h in range(3)], 1)[:, None]; d0 = np.maximum(sky[..., 2] - sky[..., 0], .0035)
        ds = cv2.GaussianBlur(d, (0, 0), .7); free = np.clip((ds / (d0 * .86) - .06) / .94, 0, 1)      # how much night sky is seen in every point: man, sticks, sand and glow stand before it, with soft edges
        w = (free * (1 - ss(VV, foot - .085, foot + .002)))[..., None]; on = float(ss(k, 120, 136)); lvl = float(np.clip(sky[int(.05 * H):int(.15 * H)].mean() / base.mean(), .0, 1.1))
        o = np.maximum(x - w * sky * on, 0) + w * on * bg * 1.75 * max(.72, lvl) ; o = np.clip(np.clip(o, 0, 1) ** (1 / 2.2) * 255 + rn.uniform(0, 1, (H, W, 1)), 0, 255).astype('u1')
    if only: cv2.imwrite(f'nf_{k}.png', o[..., ::-1])
    else: out.stdin.write(o.tobytes())
if out: out.stdin.close(); out.wait()
