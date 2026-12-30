"""Powder smoke and stone dust over the rendered pictures, then the film. smoke.py <npy folder> <out folder> [one picture]"""
import sys, os, numpy as np; from PIL import Image; from scipy import ndimage as nd
I, O = sys.argv[1:3]; ONE = int(sys.argv[3]) if len(sys.argv) > 3 else None; W, H, FPS = 960, 540, 24; TF, TI = 1.75, 47 / 24; PPU = 90.5096 * .76; K = 1 / .76; DW = 5.3 * K; ZH = .72 * K; MY = .92
RT, UP = np.array([.7071, .7071, 0]), np.array([-.35355, .35355, .86603]); pos = lambda p: (292 + p @ RT * PPU, 372 - p @ UP * PPU)
g = np.random.default_rng(3)
def cloud(seed):      # one ragged ball of smoke: how thick, and how it catches the light
    r = np.random.default_rng(seed); n = sum(nd.zoom(r.standard_normal((2 ** i + 2,) * 2), 128 / (2 ** i + 2), order=3)[:128, :128] / 1.75 ** i for i in range(1, 6)); y, x = np.mgrid[-1:1:128j, -1:1:128j]; q = np.hypot(x, y); a = np.clip((1 - q) * 2.1 + n * .30 - .25, 0, 1) ** 1.3 * (q < 1); h = nd.gaussian_filter(np.sqrt(np.clip(1 - q ** 2, 0, 1)) * 26 + n * 5, 2); gy, gx = np.gradient(h); l = np.clip(.72 - .20 * gx * -1 * -1 + .26 * -gy * -1, .30, 1.12); return a, l
CL = [cloud(k) for k in range(8)]; PUFF = []
def puff(t0, p, v, r0, r1, life, a, col, drag=2.2, rise=.12): PUFF.append(dict(t0=t0, p=np.array(p, float), v=np.array(v, float), r0=r0, r1=r1, life=life, a=a, col=np.array(col, float), drag=drag, rise=rise, k=int(g.integers(8)), rot=g.uniform(0, 360), w=g.uniform(-14, 14)))
pw, dk, st = (226, 220, 208), (150, 143, 132), (196, 180, 158)
for i in range(64):
    s = g.uniform(.05, 1); puff(TF + .02 + .05 * g.random(), (g.normal(0, .06), MY + .1 + .5 * s, .86 + g.normal(0, .05)), (g.normal(0, 1.5) * (1.15 - .4 * s), .6 + 11.5 * s * g.uniform(.45, 1), g.normal(.5, .85)), .12, g.uniform(.34, .80), g.uniform(1.6, 4.3), g.uniform(.40, .75), pw if i % 5 else dk, 3.1)
for i in range(7): puff(TF - .30 + .045 * i, (0, -.42, 1.25), (g.normal(0, .12), g.normal(-.1, .1), .8), .03, .14, .8, .35, pw)       # from the vent
for i in range(6): puff(TF + .02, (0, -.42, 1.25), (g.normal(0, .25), g.normal(-.1, .2), 1.1), .05, .28, 1.4, .4, pw)
for i in range(16): a = g.uniform(-1.2, 1.2); puff(TF + .05 + .06 * g.random(), (.5 * np.sin(a), MY + .7 + .4 * np.cos(a), .10), (2.4 * np.sin(a), 2.6 * np.cos(a), .15), .10, g.uniform(.3, .5), g.uniform(.7, 1.3), .26, (176, 150, 112), 3.0, .05)      # dust pressed out along the ground
for i in range(30): puff(TI + .03 * g.random(), (g.normal(0, .22), DW - .1, ZH + g.normal(0, .2)), (g.normal(0, 2.2), -g.uniform(.4, 4.8), g.normal(.35, 1.1)), .10, g.uniform(.28, .62), g.uniform(1.0, 2.7), g.uniform(.35, .65), st if i % 3 else (150, 136, 120), 3.2, .02)
for i in range(16): puff(TI + .35 + .13 * i, (g.normal(0, .12), DW - .05, ZH - .1), (g.normal(0, .08), -.22, -.05), .05, .24, 1.3, .30, st, 1.0, -.12)      # the hole goes on breathing dust
for i in range(12): puff(TI + .45 + .1 * g.random(), (g.normal(0, .7), DW - 1.0 + g.normal(0, .3), .08), (g.normal(0, .8), g.normal(-.2, .5), .1), .08, .34, 1.1, .28, (176, 150, 112), 3., .02)     # where the stones come down
for i in range(14): puff(TF + .5 + .2 * i, (g.normal(0, .3), MY + .5 + .8 * g.random(), .05), (.05, .05, .35), .04, .20, 1.7, .20, (170, 166, 160), .6, .1)      # the burnt ground smokes
SPARK = [(TI, np.array([0, DW - .12, ZH]), np.array([g.normal(0, 2.4), -g.uniform(.5, 5), g.normal(1.2, 2.2)]), g.uniform(.18, .5)) for _ in range(46)] + [(TF, np.array([0, MY + .3, .85]), np.array([g.normal(0, .9), g.uniform(3, 11), g.normal(.5, .9)]), g.uniform(.12, .45)) for _ in range(40)]
seq = lambda t, t0, s: s[n] if 0 <= (n := round((t - t0) * FPS)) < len(s) else 0.
def over(im, n):
    t = n / FPS; f = im.astype(np.float32); la, lb = seq(t, TF, (1, .85, .42, .16, .06, .02)), seq(t, TI, (1, .55, .22, .08)); ma, mb = np.array([0, MY + .5, .9]), np.array([0, DW - .5, ZH]); vent = float(TF - .33 < t < TF); C_, A_, T_ = np.zeros_like(f), np.zeros((H, W, 1), np.float32), np.zeros((H, W), np.float32)
    for q in sorted((q for q in PUFF if 0 <= t - q['t0'] < q['life']), key=lambda q: -(q['p'][1] - q['p'][0])):
        s = t - q['t0']; u = s / q['life']; p = q['p'] + q['v'] * (1 - np.exp(-q['drag'] * s)) / q['drag'] + np.array([.10, .16, q['rise']]) * s; p[2] = max(p[2], .05); r = q['r0'] + (q['r1'] - q['r0']) * (1 - np.exp(-3.2 * s)) + .10 * u; x, y = pos(p); d = max(4, int(2 * r * PPU)); al = q['a'] * min(1, s / .05) * (1 - u) ** 1.25
        c, l = CL[q['k']]; c = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).rotate(q['rot'] + q['w'] * s, 2).resize((d, d), 2), np.float32) / 255 * al; l = np.asarray(Image.fromarray(l.astype(np.float32)).resize((d, d), 2)); x0, y0 = int(x - d / 2), int(y - d / 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + d), min(H, y0 + d)
        if X1 <= X0 or Y1 <= Y0: continue
        c, l = c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None], l[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; glow = la * 2.6 / (.25 + ((p - ma) ** 2).sum()) + lb * 1.8 / (.3 + ((p - mb) ** 2).sum()); col = q['col'] * (.80 + .25 * l) + np.array([255, 150, 58]) * min(glow, 2.2) * (.55 + .45 * l); C_[Y0:Y1, X0:X1] = C_[Y0:Y1, X0:X1] * (1 - c) + np.minimum(col, 262) * c; A_[Y0:Y1, X0:X1] = A_[Y0:Y1, X0:X1] * (1 - c) + c; T_[Y0:Y1, X0:X1] += c[..., 0]
    hgt = np.sqrt(T_) * 15; h1, h2 = nd.gaussian_filter(hgt, 1.6), nd.gaussian_filter(hgt, 7); gy, gx = np.gradient(h1 * .55 + h2 * 1.1); lit = np.clip(1.0 + .34 * gx + .40 * gy, .56, 1.16)[..., None]      # the whole cloud is lit from the upper left, like everything on the map
    f = f * (1 - A_) + C_ * lit
    for t0, p, v, life in SPARK:
        s = t - t0
        if 0 <= s < life:
            for j in range(5):
                q = s - j * .006
                if q > 0: z = p + v * q + np.array([0, 0, -4.5 * q * q]); x, y = pos(np.maximum(z, [-99, -99, .02])); x, y = int(x), int(y); k = (1 - s / life) * (1 - j * .17); (0 <= x < W and 0 <= y < H) and f.__setitem__((y, x), f[y, x] * (1 - k) + np.array([255, 214 - 90 * s / life, 110]) * k)
    if la or lb or vent:      # the air itself glows a little round the flash
        yy, xx = np.mgrid[0:H, 0:W]
        for a, m, R_ in ((la, ma, 105), (lb, mb, 62), (vent * .22, np.array([0, -.42, 1.3]), 20)):
            if a: x, y = pos(m); f += (np.array([255, 150, 60]) * .55 * a) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * R_ ** 2))[..., None]
    return np.where(f > 205, 205 + 50 * (1 - np.exp(-(f - 205) / 50)), f).clip(0, 255).astype(np.uint8)
def unpink(a): b = a.astype(int); k = (b[..., 2] > b[..., 1] + 35) & (b[..., 0] > b[..., 1] + 60); L = b[k].mean(1) / 150; a = a.copy(); a[k] = np.clip(np.array([214, 78, 30]) * L[:, None].clip(.5, 1.15), 0, 255); return a
def base(n): m = n - (n % 2 if (n < 30 or n >= 78) else 0); return unpink(np.load(f'{I}/f{min(m, 146):03d}.npy'))
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    for n in ([ONE] if ONE is not None else range(0, 156)): Image.fromarray(over(base(n), n)).save(f'{O}/{n:03d}.png', compress_level=1)
