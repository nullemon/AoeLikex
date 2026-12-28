"""Paints what burns and shines into the pictures of film3.py: the flames, the glow round them, sparks, smoke, mist, the night sky; then exposure and grain.
    python3 post3.py <indir> <outdir> 0-159"""
import sys, os
A = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, math, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom, minimum_filter
from scipy.fft import rfft2, irfft2, next_fast_len
import film3 as FI
from film3 import eye, e5, HERO, LENS, FPS_, R, V3
from world import FLOOR, noisy
F32 = np.float32; Lp = np.load('world.npz')['lamps']; FIRE = np.load('fire.npz')['f'].astype(F32)[:, 0]; VOX = .0036
def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def fire_at(k):
    """The light of the flame at step k (72 a second); after the simulated part it runs on in a circle."""
    n = len(FIRE); k = k + 6
    if k < n - 1: a = int(max(k, 0)); f = k - a if k > 0 else 0; return FIRE[a] * (1 - f) + FIRE[min(a + 1, n - 1)] * f
    m = n - 130; q = (k - (n - 1)) % 110; g = min(1, q / 30); a = 130 + int(q) + (n - 130 - 110) - 1; return FIRE[min(a, n - 1)] * g + FIRE[min(n - 1, a + 0) if g >= 1 else n - 1 - int(30 * (1 - g)) * 0] * (1 - g)
def burning(k):
    """A lamp that burns on and on: the end of the round is laid softly over its beginning."""
    k = k % 140; a = int(k); f = k - a; at = lambda q: FIRE[min(int(q), len(FIRE) - 2)] * (1 - f) + FIRE[min(int(q) + 1, len(FIRE) - 1)] * f; o = at(168 + a)
    if a >= 110: g = (k - 110) / 30; o = o * (1 - g) + at(168 + a - 140) * g
    return o
def col_fire(v): v = np.maximum(v, 0)[..., None]; return v ** 1.15 * np.array([3.9, 1.12, .12]) + v ** 2.6 * np.array([3.6, 2.1, .62])
def col_near(v): v = np.maximum(v, 0)[..., None]; v = 1.05 * (1 - np.exp(-v / 1.05)); return v ** 1.25 * np.array([3.5, 1.02, .075]) + v ** 3.0 * np.array([1.5, 1.45, .26])      # a big flame keeps its yellow and orange
NOISE = None
def tile():
    global NOISE
    if NOISE is None: x, y = np.meshgrid(np.arange(1024), np.arange(1024)); g = np.random.RandomState(5); o = 0; a = 1.; F = np.fft.rfft2(g.normal(size=(1024, 1024))); kx, ky = np.fft.rfftfreq(1024)[None], np.fft.fftfreq(1024)[:, None]; k = np.hypot(kx, ky); k[0, 0] = 1; NOISE = np.fft.irfft2(F * (k > .002) / (k + .004) ** 1.75, (1024, 1024)); NOISE = ((NOISE - NOISE.mean()) / NOISE.std()).astype(F32)
    return NOISE
def tex(u, v): return map_coordinates(tile(), [np.asarray(v) % 1024, np.asarray(u) % 1024], order=1, mode='grid-wrap')
def blur(I, s):
    k = max(1, int(s / 4)); h, w = I.shape[:2]
    if k > 1: h2, w2 = -(-h // k) * k, -(-w // k) * k; J = np.pad(I, ((0, h2 - h), (0, w2 - w), (0, 0)), mode='edge').reshape(h2 // k, k, w2 // k, k, 3).mean((1, 3)); J = gaussian_filter(J, (s / k, s / k, 0), mode='constant'); yy, xx = np.meshgrid((np.arange(h) + .5) / k - .5, (np.arange(w) + .5) / k - .5, indexing='ij'); return np.stack([map_coordinates(J[..., c], [yy, xx], order=1, mode='nearest') for c in range(3)], -1)
    return gaussian_filter(I, (s, s, 0), mode='constant')
def disk(I, r):
    """Out of focus: every point becomes a small bright disc."""
    if r < .6: return I
    n = int(math.ceil(r)) + 1; y, x = np.mgrid[-n:n + 1, -n:n + 1]; K = np.clip(r + .5 - np.hypot(x, y), 0, 1) * (1 + .35 * np.clip(np.hypot(x, y) / r, 0, 1) ** 4); K /= K.sum(); h, w = I.shape[:2]; s = (next_fast_len(h + 2 * n), next_fast_len(w + 2 * n)); KF = rfft2(K, s); return np.maximum(np.stack([irfft2(rfft2(I[..., c], s) * KF, s)[n:n + h, n:n + w] for c in range(3)], -1), 0)
_g = np.random.RandomState(9); STAR = _g.normal(size=(5200, 3)); STAR /= np.linalg.norm(STAR, axis=1)[:, None]; STAR = STAR[(STAR[:, 2] > .02) & (STAR[:, 0] > .3)]; SB = np.minimum(_g.pareto(1.5, len(STAR)) * .16 + .05, 2.2); SC = _g.uniform(0, 1, len(STAR))
_h = np.nonzero(Lp[:, 6] == 3)[0]; _r = np.random.RandomState(23); PLUME = []      # few smokes, every one its own: height, breadth, thickness, colour, speed, how it curls
for _i in list(_h[::6]) + list(np.nonzero(Lp[:, 6] == 1)[0][[20, 95, 160]]): PLUME.append((Lp[_i, :3], Lp[_i, 5], dict(tall=_r.uniform(16, 52), wide=_r.uniform(.16, .40), much=_r.uniform(.10, .30), lean=_r.uniform(.7, 1.7), curl=_r.uniform(.2, .9), wave=_r.uniform(2.6, 7.), speed=_r.uniform(.6, 1.5), fade=_r.uniform(.30, .60), col=np.array([.017, .022, .036]) * _r.uniform(.7, 1.5) * np.array([_r.uniform(.8, 1.5), 1., _r.uniform(.7, 1.15)]), seed=_r.uniform(0, 900))))
def filmic(x): x = np.maximum(x, 0); l = x @ np.array([.27, .60, .13]); x = x * .86 + l[..., None] * .14; return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
def picture(src, f):
    I = OpenEXR.File(os.path.join(src, '%04d.exr' % f)).channels()['RGBA'].pixels.astype(F32); D = np.load(os.path.join(src, '%04d.npy' % f)).astype(F32); al0 = I[..., 3]; D = np.where((al0 < .995) & (al0 > .02), minimum_filter(D, 3), D); h, w = D.shape; t = f / FPS_; S = w / 960.; M, dist = eye(t); eyeP = M[:3, 3]; Ri = M[:3, :3].T; fp = LENS / 36. * w; up = e5(t, 1.0, 3.6); rgb, al = np.nan_to_num(I[..., :3]), np.clip(I[..., 3:], 0, 1)
    proj = lambda P, m=None: (lambda q: np.stack([w / 2 + fp * q[..., 0] / -q[..., 2], h / 2 - fp * q[..., 1] / -q[..., 2], -q[..., 2]], -1))((np.asarray(P) - (eyeP if m is None else m[:3, 3])) @ (Ri.T if m is None else m[:3, :3]))
    yy, xx = np.mgrid[0:h, 0:w].astype(F32); d = np.stack([(xx + .5 - w / 2) / fp, -(yy + .5 - h / 2) / fp, -np.ones_like(xx)], -1) @ Ri; ln = np.linalg.norm(d, axis=-1); d /= ln[..., None]; el = d[..., 2]; az = np.arctan2(d[..., 1], d[..., 0])
    lum = lambda T, r: float(sm(T, T + r, t))
    glowup = float(sm(3.7, 5.25, t))
    # sky: deep blue, a little lighter over the land, thin cloud, stars; the smoke over the fort takes the light of the lamps
    e = np.clip(el, 0, 1)[..., None]; sky = np.array([.0045, .0095, .030]) * (1 - e) + np.array([.0016, .0034, .0145]) * e + np.array([.016, .027, .060]) * np.exp(-e * 9); k = 1 / (np.clip(el, 0, 1) + .12); cu = az * 260 * 1. + t * 1.2; c1 = tex(cu + 60 * tex(cu * .5, el * 700) * .2, el * 1500 + 300); c2 = tex(cu * 2.3 + 90, el * 3600); cl = np.clip(.42 + .30 * c1 + .12 * c2, 0, 1) ** 1.6 * sm(0, .10, el); sky = sky * (1 - .5 * cl[..., None]) + cl[..., None] * np.array([.018, .027, .050]) * np.exp(-e * 2.2); fz = np.exp(-((az - R(5.5)) / .30) ** 2 - ((el - .10) / .11) ** 2); sky = sky + glowup * fz[..., None] * np.array([.060, .026, .009]) * (.6 + .6 * cl[..., None]); sky = sky * (.05 + .95 * up)
    st = proj(eyeP + STAR * 1e4); on = (st[:, 2] > 0) & (st[:, 0] > 1) & (st[:, 0] < w - 2) & (st[:, 1] > 1) & (st[:, 1] < h - 2); SL = np.zeros((h, w, 3), F32)
    for (x, y, _), b, c, z in zip(st[on], SB[on], SC[on], STAR[on][:, 2]):
        i, j = int(y - .5), int(x - .5); a, b_ = y - .5 - i, x - .5 - j; q = b * min(1, z * 7) * (.8 + .2 * math.sin(9 * t + 40 * c)) * np.array([.75 + .3 * c, .85, 1.1 - .25 * c]) * .55 * S ** 1.2
        for di, dj, k_ in ((0, 0, (1 - a) * (1 - b_)), (0, 1, (1 - a) * b_), (1, 0, a * (1 - b_)), (1, 1, a * b_)): SL[i + di, j + dj] += q * k_
    sky = sky + SL * (1 - .8 * cl[..., None]) * up
    md = V3(math.cos(R(36.2)) * math.cos(R(15.4)), math.sin(R(36.2)) * math.cos(R(15.4)), math.sin(R(15.4))); c = proj(eyeP + md * 1e4)
    if c[2] > 0:
        rm = 14.5 * S / 2; X_, Y_ = (xx + .5 - c[0]) / rm, (yy + .5 - c[1]) / rm; lx, ly = math.cos(R(52)), math.sin(R(52)); al_, ac_ = X_ * lx + Y_ * ly, -X_ * ly + Y_ * lx; rr_ = np.hypot(X_, Y_); edge_ = .9 / rm; inside = np.clip((1 - rr_) / edge_ + .5, 0, 1); term = np.sqrt(np.clip(1 - ac_ ** 2, 0, 1)) * .74; cres = inside * np.clip((al_ - term) / edge_ / 1.4 + .5, 0, 1); veil = (1 - .55 * cl); mo = (cres * 1.5 + inside * .004) * veil + .040 * np.exp(-rr_ / 2.6) + .016 * np.exp(-rr_ / 9.) * (.6 + .9 * cl); sky = sky + mo[..., None] * np.array([.98, .95, .86]) * up
    # the flames of the lamps
    G = np.zeros((h, w, 3), F32); far = proj(Lp[:, :3]); B = [eye(t + q / FPS_)[0] for q in (0., .21, .42)]; soft = {}
    for i, (x, y, z, size, power, T, kind) in enumerate(Lp):
        u = t - T
        if u <= 0 or far[i, 2] < .5: continue
        q = far[i]
        if not (-60 * S < q[0] < w + 60 * S and -60 * S < q[1] < h + 60 * S): continue
        hi = size * 1.05 * (1 + 1.1 * math.exp(-((u - .16) / .12) ** 2)) * min(1, u / .10); px = hi * fp / q[2]; ix, iy = int(np.clip(q[0], 0, w - 1)), int(np.clip(q[1] - px * .4, 0, h - 1)); dn = D[max(iy - 1, 0):iy + 2, max(ix - 1, 0):ix + 2]
        if not (dn > q[2] - 1.2 - .004 * q[2]).any(): continue
        ctr = [proj(np.array([x, y, z]), m) for m in B]; img = burning(i * 37 + (t - T) * 72).T[::-1] / 9.; img = img[:, ::-1] if i % 2 else img; flick = 1 + .07 * math.sin(10 * t + i) + .04 * math.sin(17 * t + 2.2 * i)
        if px < 5.: # few points: a soft drop of the right brightness
            sx, sy = max(px * .13, .50), max(px * .27, .72); en = 5.2 * (px * .17) * (px * .36) / (sx * sy) * flick * min(1, u / .1) * (.7 + .45 * power); en = max(en, .50 * min(1, u / .1) * flick); lean = .5 * sx * math.sin(5.1 * t + i * 2.4)
            for c in ctr:
                cx, cy = c[0] - .5, c[1] - .5 - px * .36; x0, x1, y0, y1 = max(int(cx - 4 * sx) - 2, 0), min(int(cx + 4 * sx) + 3, w), max(int(cy - 4 * sy) - 1, 0), min(int(cy + 4 * sy) + 2, h)
                if x1 <= x0 or y1 <= y0: continue
                v = (cy - yy[y0:y1, x0:x1]) / sy; wd_ = sx * np.clip(1.12 - .24 * v, .55, 1.35); g = np.exp(-.5 * ((xx[y0:y1, x0:x1] - cx - lean * np.clip(v, 0, 2)) / wd_) ** 2 - .5 * np.where(v < 0, v * 1.5, v) ** 2)[..., None]; G[y0:y1, x0:x1] += (en / 3 * (g * np.array([1.25, .47, .11]) + g ** 3 * np.array([.6, .45, .20]))).astype(F32)
        else:
            H_, W_ = img.shape; s = px / 118.; tgt = np.zeros((h, w, 3), F32); r = fp / 1000 * LENS * LENS / (2.6 + 3 * (dist - 1)) / 1000 * abs(q[2] - dist) / q[2] / max(dist, .75) * 1000 / LENS / 2 * 1.
            for c in ctr:
                x0, x1, y0, y1 = max(int(c[0] - W_ * s / 2) - 1, 0), min(int(c[0] + W_ * s / 2) + 2, w), max(int(c[1] - H_ * s) - 1, 0), min(int(c[1] + 3), h)
                if x1 <= x0 or y1 <= y0: continue
                im = gaussian_filter(img, max(0, .42 / s)); v = map_coordinates(im, [(yy[y0:y1, x0:x1] - c[1]) / s + H_ - 1, (xx[y0:y1, x0:x1] - c[0]) / s + W_ / 2], order=1, cval=0); tgt[y0:y1, x0:x1] += ((lambda k_, v_: k_ * col_near(v_) + (1 - k_) * col_fire(v_))(sm(20 * S, 105 * S, px), v * flick) / 3).astype(F32)
            key = round(r * 2) / 2; soft.setdefault(key, np.zeros((h, w, 3), F32)); soft[key] += tgt
    for r, L in soft.items(): G += disk(L, r)
    # the watchman's own fire
    P = np.zeros((h, w, 3), F32); zc = proj(HERO + V3(0, 0, .02))[2]; cut = sm(-.05, .05, D - zc) if dist < 4 else (D > zc - .6)
    for j, m in enumerate((B[0], B[1], B[2])):
        c = proj(HERO + V3(0, 0, .015), m); s = VOX * fp / c[2]; im = fire_at((t + (j * .21) / FPS_) * 72) / 9. * e5(t, -.10, .30); im = im.T[::-1]; im = gaussian_filter(im, max(.5, .42 / s)); H_, W_ = im.shape; v = map_coordinates(im, [(yy - c[1]) / s + H_ - 1, (xx - c[0]) / s + W_ / 2], order=3 if s > 1.5 else 1, cval=0); P += (col_near(v * 1.15) / 3).astype(F32)
    r = fp * (LENS / (2.6 + 3 * (dist - 1)) / 1000) * abs(zc - max(.75, dist - .1)) / (zc * max(.75, dist - .1)) / 2; P = disk(P * cut[..., None], r)
    # sparks from its bowl
    g = np.random.RandomState(4); X = np.zeros((h, w, 3), F32)
    for i in range(150):
        b = (g.uniform(.05, .45) if i < 60 else g.uniform(.4, 6.6)); life = g.uniform(.5, 1.5); v0, a0, ph, off = g.uniform(.5, 1.5), g.normal(0, .16, 2), g.uniform(0, 6, 3), g.normal(0, .05, 2); u = t - b
        if not 0 < u < life: continue
        at = lambda u: HERO + V3(off[0] + a0[0] * u * 1.3 + .05 * math.sin(7 * u + ph[0]) * u - .25 * u * u * (t > FI.BO.BLOW), off[1] + a0[1] * u * 1.3 + .05 * math.sin(9 * u + ph[1]) * u - .22 * u * u, .12 + v0 * u - .15 * u * u); p, q = proj(at(u)), proj(at(u + .45 / 24), B[2])
        if p[2] < .15 or q[2] < .15: continue
        n = max(2, int(np.hypot(*(q - p)[:2]) * 1.5) + 1); br = (1 - u / life) ** .7 * 2.6 * (.7 + .6 * math.sin(40 * u + ph[2])) * min(1., .9 / p[2]) ** .8
        for s in np.linspace(0, 1, n):
            c = p + (q - p) * s; i_, j_ = int(c[1]), int(c[0])
            if 1 < i_ < h - 2 and 1 < j_ < w - 2: X[i_:i_ + 2, j_:j_ + 2] += np.maximum(br, 0) * 3.2 / n * np.array([[(1 - c[1] % 1) * (1 - c[0] % 1), (1 - c[1] % 1) * (c[0] % 1)], [(c[1] % 1) * (1 - c[0] % 1), (c[1] % 1) * (c[0] % 1)]])[..., None] * np.array([1.2, .45, .08])
    P = P + disk(X, r * .8)
    # air: blue distance, mist in the valley that takes the colour of the fires, smoke
    dep = np.where(al[..., 0] > .02, D, 9e3) * ln; dep = np.minimum(dep, 9e3); hal1, hal2, hal3 = blur(G, 7 * S), blur(G, 26 * S), blur(G, 90 * S); ez = eyeP[2]; z1 = ez + el * dep; Hm = 13.; q_ = np.clip(el * dep / Hm, -30, 60); q_ = np.where(np.abs(q_) < 1e-3, 1e-3, q_); k = dep * math.exp(-(min(ez, 60) - FLOOR) / Hm) * (1 - np.exp(-q_)) / q_; fog = 1 - np.exp(-dep / 1500.); mn = np.clip(1 + .38 * tex(az * 420 + t * 2, el * 900) , .3, 2); mist = 1 - np.exp(-k * .0042 * mn); a = al[..., 0]
    I2 = rgb * ((1 - fog) * (1 - mist))[..., None] + (a * fog)[..., None] * np.array([.013, .022, .048]) * up + (a * mist * (1 - fog))[..., None] * (np.array([.012, .020, .040]) * up + (hal2 * .55 + hal3 * 1.1)); I2 = I2 + sky * (1 - al)
    for q, T, big in PLUME:
        u = t - T
        if u <= 0: continue
        c = proj(q); tall = big['tall'] * fp / c[2]; wd = tall * big['wide']; tt_ = t * big['speed']; rise = min(1, .35 + u / 2.2)
        x0, x1, y0, y1 = max(int(c[0] - wd * 3.2), 0), min(int(c[0] + wd * 3.2 + tall * .6), w), max(int(c[1] - tall), 0), min(int(c[1]), h)
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        v = (c[1] - yy[y0:y1, x0:x1]) / tall; sd = big['seed']; cx = c[0] + tall * .30 * big['lean'] * v ** 1.6 + wd * big['curl'] * np.sin(big['wave'] * v - 1.1 * tt_ + sd) * v; cx = cx + wd * .55 * v * tex(v * 60 - tt_ * 9 + sd * 5, 0 * v + sd * 11); wv = wd * (.12 + .42 * v ** .6) * (1 + .25 * tex(v * 90 - tt_ * 12, 0 * v + sd * 3)); r_ = (xx[y0:y1, x0:x1] - cx) / wv; n_ = tex(r_ * 30 + sd * 31, v * 170 - tt_ * 16 + sd * 17) * .8 + .5 * tex(r_ * 70 + sd * 13, v * 420 - tt_ * 34); den = np.exp(-r_ ** 2 * 1.4) * np.clip(.45 + .55 * n_, 0, 1.6) * (1 - sm(big['fade'], 1., v)) * sm(0, .05, v) * sm(rise + .1, rise - .25, v) * (D[y0:y1, x0:x1] > c[2] - 4) * big['much']; warm = np.exp(-v * 7.)[..., None] * np.array([.30, .125, .042]) * (1 + .2 * math.sin(20 * t + sd)) + big['col'] + hal3[y0:y1, x0:x1] * .5; I2[y0:y1, x0:x1] = I2[y0:y1, x0:x1] * (1 - den[..., None]) + den[..., None] * warm
    k_ = np.arange(-24, 25) / 10.; wg = np.exp(-.5 * k_ ** 2); now = [max(float(fire_at((t + .21 / FPS_) * 72 + a).sum()), 1.) for a in range(-24, 25)]; calm = min(1.6, float((wg * now).sum() / wg.sum()) / now[24]) if t > .45 else 1.      # the glow in the air follows the mean of the fire, not each lick of flame
    G = G * (1 - .25 * fog)[..., None]; hp = calm * (blur(P, 16 * S) * .026 + blur(P, 60 * S) * .022 + blur(P, 190 * S) * .017); I2 = I2 + G + hal1 * .10 + hal2 * .16 + hal3 * .20 + P + hp; I2 = I2 + .035 * (blur(np.minimum(I2, 6), 3.2 * S)) 
    ev = 1.22 + .10 * up; I2 = I2 * ev; rr = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)); I2 = I2 * (1 - .22 * np.clip(rr - .45, 0, 1) ** 1.6)[..., None]; o = filmic(I2); lm = o.mean(-1, keepdims=True); o = o + np.random.RandomState(f).normal(0, .0085, (h, w, 1)) * (1 - .6 * lm); return Image.fromarray((np.clip(o, 0, 1) * 255 + np.random.RandomState(f + 999).rand(h, w, 3)).clip(0, 255).astype(np.uint8))
if __name__ == '__main__':
    os.makedirs(A[1], exist_ok=True)
    for q in A[2].split(','):
        a, _, z = q.partition('-'); r = (z or a).split('/')
        for f in range(int(a), int(r[0]) + 1, int(r[1]) if len(r) > 1 else 1):
            if os.path.exists(os.path.join(A[0], '%04d.npy' % f)): picture(A[0], f).save(os.path.join(A[1], '%04d.png' % f))
