"""Fire, smoke and dust. Real burning gas: a small 3D simulation (hot gas rises, swirls, burns out and leaves smoke), seen by the
same camera and lit by the same sun as every other sprite, then reduced to sprite pixels. (The gas simulator inside the pip version
of Blender does not work, so this one stands alone and needs only numpy and pillow.)

    python3 tools/blender/flames.py <outdir> sim:<name>      run one simulation of SIMS and keep it as numbers
    python3 tools/blender/flames.py <outdir> draw:<name>     draw it as a looping sheet: <name>.png and .json, group `effects`
    (then: kit.py <outdir> install)
"""
import sys, os, json, math
import numpy as np
from PIL import Image

OUT, WHAT = os.path.abspath(sys.argv[1]), sys.argv[2]
DENS = 2; PPU = 45.2548 * DENS          # sprite pixels per tile side
# n: voxels across, across, up. h: size of a voxel in tiles. warm: steps before the first kept one. keep: frames. fade: frames blended so that the loop closes.
FIRE = dict(n=(64, 48, 112), h=.0165, warm=40, keep=30, fade=8, every=1, fuel=1, burn=.036, lift=.19, swirl=.42, stir=.11)
SIMS = {
    'fireA': dict(FIRE, src=[(0, .02, .10), (-.15, .06, .075), (.15, -.04, .085), (.07, .13, .06), (-.07, -.12, .065), (-.27, -.02, .05), (.27, .06, .05)], seed=1),
    'fireB': dict(FIRE, src=[(-.12, .02, .09), (.10, .06, .095), (.0, -.12, .07), (-.24, .08, .055), (.23, -.07, .06), (-.02, .16, .05)], seed=2),
    'fireC': dict(FIRE, h=.0150, src=[(0, 0, .095), (.13, .04, .06), (-.12, -.03, .065), (.03, -.10, .055)], burn=.046, seed=3),
    'smokeA': dict(n=(80, 64, 160), h=.0215, warm=120, keep=44, fade=14, every=2, fuel=0, src=[(0, 0, .13), (-.12, .05, .09), (.12, -.05, .10)], lift=.060, swirl=.26, stir=.035, wind=.006, thin=.010, seed=4),
    'dustA': dict(n=(80, 64, 72), h=.0215, warm=2, keep=26, fade=0, every=2, fuel=0, stop=16, src=[(0, 0, .17), (-.20, .05, .13), (.20, -.05, .14), (.05, .2, .12), (-.05, -.18, .13)], lift=.050, swirl=.34, stir=.09, wind=.004, thin=.040, seed=5),
    # what a falling house throws up: a wide low cloud that runs outwards over the ground and thins. dustB: a building four tiles wide (js/fx.js makes it smaller); dustC: a piece of wall, a tree, a beam
    'dustB': dict(n=(152, 152, 54), h=.040, warm=5, keep=14, fade=0, every=4, fuel=0, stop=16, foot=1.62, tall=.95, push=1.7, lift=.014, swirl=.42, stir=.075, thin=.007, still=.965, rough=.40, seed=11),
    'dustC': dict(n=(112, 112, 48), h=.026, warm=5, keep=12, fade=0, every=4, fuel=0, stop=12, foot=.52, tall=.55, push=1.35, lift=.016, swirl=.42, stir=.075, thin=.010, still=.965, rough=.40, seed=12),
}


def cloudlets(P, seed, k=3):
    """Soft lumps of several sizes at the places P: they eat into the cloud, so that its edge is torn and its face is folded."""
    r = np.random.default_rng(seed); G = r.random((32, 32, 32)).astype(np.float32); o = 0; w = .5
    for i in range(k):
        q = P * 2 ** i; j = np.floor(q).astype(int); f = q - j; f = f * f * (3 - 2 * f); v = 0
        for d in range(8): b = [(d >> e) & 1 for e in range(3)]; v = v + G[(j[0] + b[0]) % 32, (j[1] + b[1]) % 32, (j[2] + b[2]) % 32] * np.prod([f[e] if b[e] else 1 - f[e] for e in range(3)], 0)
        o = o + w * v; w *= .55
    return o


def blend(F, P):
    """Values of the fields F (k, x, y, z) at the fractional places P (3, ...). The sides are open, the floor is closed."""
    n = np.array(F.shape[1:]); i = []; w = []
    for a in range(3):
        p = np.clip(P[a], 0, n[a] - 1.001); q = p.astype(np.int32); i.append(q); w.append((p - q).astype(np.float32))
    base = (i[0] * n[1] + i[1]) * n[2] + i[2]; G = F.reshape(F.shape[0], -1); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            wxy = (w[0] if dx else 1 - w[0]) * (w[1] if dy else 1 - w[1])
            for dz in (0, 1): out = out + G[:, base + (dx * n[1] + dy) * n[2] + dz] * (wxy * (w[2] if dz else 1 - w[2]))
    return out


def sim(name):
    c = SIMS[name]; n = c['n']; h = c['h']; r = np.random.default_rng(c['seed'])
    X = np.stack(np.meshgrid(*[np.arange(k, dtype=np.float32) for k in n], indexing='ij'))
    U = np.zeros((3, *n), np.float32); Q = np.zeros((3, *n), np.float32)          # gas speed (voxels a step); fuel, heat, smoke
    k = np.stack(np.meshgrid(np.fft.fftfreq(n[0]), np.fft.fftfreq(n[1]), np.fft.rfftfreq(n[2]), indexing='ij')) * 2 * np.pi
    k2 = (k ** 2).sum(0); k2[0, 0, 0] = 1; edge = np.ones(n, np.float32)
    for a in range(3):
        d = np.minimum(X[a], n[a] - 1 - X[a]) if a < 2 else n[2] - 1 - X[a]; edge *= np.clip(d / 6, 0, 1)
    soft = np.exp(-k2 * 14)
    flow = [r.normal(size=(3, *n)).astype(np.float32) for _ in range(2)]
    eddy = [np.stack([np.fft.irfftn(np.fft.rfftn(f) * soft, n, (0, 1, 2)) for f in g]) for g in flow]; eddy = [(g / g.std()).astype(np.float32) for g in eddy]
    dens, flame = [], []; H = 'foot' in c; mid_ = [(n[a] - 1) / 2 for a in (0, 1)]; R_ = np.stack([X[0] - mid_[0], X[1] - mid_[1]]); far = np.sqrt((R_ ** 2).sum(0)) + 1e-3
    for t in range(c['warm'] + c['keep'] * c['every'] + c['fade'] * c['every']):
        back = X - U; mid = X - .5 * (U + blend(U, back)); both = blend(np.concatenate([U, Q]), mid); U, Q = both[:3], both[3:]
        for s, (x, y, rad) in enumerate(c.get('src', ()) if t < c.get('stop', 9999) else ()):      # the sources breathe and wander
            a = t * .21 + s * 2.1; q = rad * (1 + .28 * math.sin(a * 1.7 + s) + .15 * math.sin(a * 3.1)); px, py = x + .03 * math.sin(a), y + .02 * math.cos(a * 1.3)
            d = np.sqrt((X[0] * h - n[0] * h / 2 - px) ** 2 + (X[1] * h - n[1] * h / 2 - py) ** 2 + ((X[2] - 3) * h * 1.6) ** 2) / q
            on = np.clip((1 - d) * 4, 0, 1); Q[0] = np.maximum(Q[0], on * c['fuel']); Q[1] = np.maximum(Q[1], on); Q[2] = np.maximum(Q[2], on * (1 - c['fuel'] * .8))
        if H and t < c['stop']:          # one torn layer over the whole ground plan; where it is thick changes from step to step
            q = cloudlets(np.stack([X[0] * h, X[1] * h, X[2] * h * 1.3 + t * .05]) * 2.6 / c['foot'] ** .5 + 9, c['seed'] + 5); top = c['tall'] * (.25 + 1.1 * q) * np.sqrt(np.clip(1.1 - (far * h / c['foot'] * (.75 + .5 * q)) ** 2, 0, 1))
            on = np.clip((top - X[2] * h) * 9, 0, 1) * np.clip(q * 2.6 - .75, 0, 1); Q[2] = np.maximum(Q[2], on); Q[1] = np.maximum(Q[1], on * .7)
        if H and t < c['stop'] + 6: U[:2] += c['push'] * .32 * (.5 + 1.1 * np.clip(.5 + .5 * eddy[1][0], 0, 1)) * R_ / far * np.clip(far * h / c['foot'], 0, 1) * np.exp(-X[2] * h * 3) * np.clip(Q[2], 0, 1)      # the air pressed out from under what falls
        if H: U *= c['still']
        burning = (Q[0] > .02); Q[0] = np.maximum(0, Q[0] - c.get('burn', 0) * (.75 + .25 * np.clip(eddy[0][0], -1, 1))); Q[1] = np.where(burning, np.maximum(Q[1], .55 + .45 * Q[0]), Q[1] * .965)
        Q[2] = Q[2] * (1 - c.get('thin', .02)) + burning * (Q[0] < .2) * .05
        U[2] += c['lift'] * Q[1]; U[0] += c.get('wind', 0) * np.clip(X[2] / n[2] * 2, 0, 1)
        e = np.roll(eddy[t % 40 // 20], (t * 2) % n[2], 3); U += c['stir'] * e * np.clip(Q[1] + Q[2], 0, 1)
        W = np.stack([np.gradient(U[2], axis=1) - np.gradient(U[1], axis=2), np.gradient(U[0], axis=2) - np.gradient(U[2], axis=0), np.gradient(U[1], axis=0) - np.gradient(U[0], axis=1)])
        m = np.sqrt((W ** 2).sum(0)); g = np.stack(np.gradient(m)); g /= np.sqrt((g ** 2).sum(0)) + 1e-4        # keep the small swirls alive
        U += c['swirl'] * np.stack([g[1] * W[2] - g[2] * W[1], g[2] * W[0] - g[0] * W[2], g[0] * W[1] - g[1] * W[0]])
        U *= edge * .992; U[2, :, :, :2] = np.maximum(0, U[2, :, :, :2]); f = [np.fft.rfftn(u) for u in U]; p = sum(k[a] * f[a] for a in range(3)) / k2
        U = np.stack([np.fft.irfftn(f[a] - k[a] * p, n, (0, 1, 2)) for a in range(3)]).astype(np.float32); Q *= np.clip(edge * 1.5, 0, 1)
        if t >= c['warm'] and (t - c['warm']) % c['every'] == 0: dens.append(Q[2].astype(np.float16)); flame.append(Q[0].astype(np.float16) if c['fuel'] else np.zeros(1, np.float16))
    np.savez_compressed(os.path.join(OUT, name + '.npz'), dens=np.array(dens), flame=np.array(flame)); print(name, len(dens), 'rise', round(float(U[2].max()), 2))


# ------------------------------------------------------------------ picture
HOT = np.array([(0, (70, 14, 6)), (.14, (142, 30, 8)), (.30, (214, 66, 12)), (.48, (246, 122, 20)), (.66, (255, 180, 42)), (.82, (255, 224, 104)), (1, (255, 250, 206))], dtype=object)


def ramp(v):
    x = [a for a, _ in HOT]; return np.stack([np.interp(v, x, [b[i] for _, b in HOT]) for i in range(3)], -1)


DARK = {'smoke': (22, 20, 20), 'dust': (74, 54, 34), 'grey': (84, 84, 84)}; LIT = {'smoke': (112, 105, 98), 'dust': (150, 130, 98), 'grey': (215, 215, 215)}      # grey: coloured in the game after what fell (js/fx.js)


def look(D, F, h, W, H, AX, AY, kind, soft=False):
    """One picture: rays through the gas from the game's camera (30 degrees above the ground)."""
    n = np.array(D.shape); step = .9; px, py = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5)
    X = (px - AX) / PPU / h + n[0] / 2; up = (AY - py) / PPU / h                     # screen up = .5 * depth + .866 * height
    L = int((n[1] * .87 + n[2] * .5) / step) + 2; T = np.ones((H, W), np.float32); col = np.zeros((H, W, 3), np.float32); glow = np.zeros((H, W), np.float32); peak = np.zeros((H, W), np.float32)
    if kind != 'fire':       # how much sun reaches each voxel, from the upper left front
        lit = np.zeros_like(D); s = np.zeros(D.shape[:2], np.float32)
        for z in range(n[2] - 1, -1, -1):
            lit[..., z] = s; s = s * (.93 if soft else .985) + D[..., z]; s = np.roll(.38 * s + .62 * np.roll(s, 1, 0), 0, 0); s = .78 * s + .22 * np.roll(s, 1, 1)
        V = np.stack([D, np.exp(-lit * (.34 if kind == 'dust' else .20))])
    else: V = np.stack([D, F])
    for i in range(L):
        a = (i - L / 2) * step; Y = up * .5 + a * .866 + n[1] / 2; Z = up * .866 - a * .5 + 2
        ok = (Y > 0) & (Y < n[1] - 1) & (Z > 0) & (Z < n[2] - 1) & (X > 0) & (X < n[0] - 1)
        if not ok.any(): continue
        v = np.zeros((2, H, W), np.float32); v[:, ok] = blend(V, np.stack([X[ok], Y[ok], Z[ok]]))
        if kind != 'fire':
            q = 1 - np.exp(-np.maximum(v[0] - .035, 0) * (.17 if soft else .55) * step); c = np.array(DARK['grey' if soft else kind]) + v[1][..., None] * np.array(LIT['grey' if soft else kind]); col += (T * q)[..., None] * c; T *= 1 - q
        else: glow += np.where(v[1] > .02, .25 + v[1] ** 1.3, 0) * step * h / .0165; peak = np.maximum(peak, v[1])
    if kind != 'fire': al = 1 - T; return np.dstack([col / np.maximum(al, .02)[..., None], al])
    e = 1 - np.exp(-glow * .10); v = np.clip(e * (.50 + .98 * peak), 0, 1)
    return np.dstack([ramp(v), np.clip((v - .07) * 4.2, 0, 1)])


def draw(name):
    c = SIMS[name]; z = np.load(os.path.join(OUT, name + '.npz')); D, F = z['dens'].astype(np.float32), z['flame'].astype(np.float32); h = c['h'] * (1.22 if c['fuel'] else 1.35 if name[0] == 's' else 1); kind = 'fire' if c['fuel'] else name[:-1]
    if c['fuel']: F[..., :9] *= np.linspace(.0, 1, 9) ** .8       # no round glowing blobs where the gas comes out
    W = int(c['n'][0] * h * PPU); H = int((c['n'][2] * .866 + c['n'][1] * .5) * h * PPU); AX, AY = W / 2, H - c['n'][1] * h * PPU * .25; K, B = c['keep'], c['fade']
    soft = 'foot' in c
    if soft:
        G = np.stack(np.meshgrid(*[np.arange(k_, dtype=np.float32) for k_ in D.shape[1:]], indexing='ij')); G[0] -= D.shape[1] / 2; G[1] -= D.shape[2] / 2
        for i in range(K): u = i / (K - 1); D[i] = np.clip(D[i] * (1.25 + .5 * u) - c['rough'] * (.6 + 1.0 * u) * cloudlets(np.stack([G[0] / (1 + .5 * u), G[1] / (1 + .5 * u), G[2] - 6 * u]) * c['h'] * (3.4 if c['foot'] > 1 else 6) + 40, c['seed']), 0, 1)
    raw = [look(D[i], F[i] if c['fuel'] else None, h, W, H, AX, AY, kind, soft) for i in range(K + B)]; pre = [np.dstack([r[..., :3] * r[..., 3:], r[..., 3]]) for r in raw]
    out = []
    for i in range(K):       # the end runs into the beginning
        p = pre[i + B] if i + B < K else pre[i + B] * (1 - (i + B - K + 1) / (B + 1)) + pre[i + B - K] * (i + B - K + 1) / (B + 1); al = p[..., 3]
        out.append(np.dstack([p[..., :3] / np.maximum(al, .02)[..., None], al]))
    A = np.array(out); al = A[..., 3]; bayer = (np.indices(al.shape[1:]).sum(0) % 2 - .5) * .5; LV = 5
    if soft: al = al * np.interp(np.linspace(0, 1, K), [0, .35, 1], [1, .95, .22])[:, None, None]      # it thins to nothing
    al = np.clip(np.round(al * LV + bayer * (al > .04) * .6), 0, LV) / LV if kind == 'fire' else np.clip(np.round(al * (.86 * 12 if soft else .94 * 8) + bayer * .5), 0, 12 if soft else 8) / (12 if soft else 8)
    on = al > 0; pix = A[..., :3][on]; im = Image.fromarray(np.clip(pix, 0, 255).astype(np.uint8)[None]); pal = im.quantize(28 if kind == 'fire' or soft else 12, method=0, dither=0)
    q = np.zeros(A.shape, np.uint8); q[..., :3][on] = np.array(pal.convert('RGB'))[0]; q[..., 3] = al * 255
    ys, xs = np.where(on.any(0)); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; q = q[:, y0:y1, x0:x1]; w, hh = int(x1 - x0), int(y1 - y0)
    if y0 == 0 or x0 == 0 or x1 == W: print('CLIPPED', name, x0, x1, W, y0)
    cols = max(1, 2048 // w); rows = -(-K // cols); sheet = np.zeros((rows * hh, cols * w, 4), np.uint8)
    for i in range(K): r, s = divmod(i, cols); sheet[r * hh:(r + 1) * hh, s * w:(s + 1) * w] = q[i]
    Image.fromarray(sheet).save(os.path.join(OUT, name + '.png'), optimize=True)
    json.dump({'group': 'effects', 'entry': {'file': name + '.png', 'pixel': DENS, 'w': int(w), 'h': int(hh), 'ax': float(AX - x0), 'ay': float(AY - y0), 'n': K, 'cols': cols}}, open(os.path.join(OUT, name + '.json'), 'w')); print(name, w, hh, K, sheet.shape)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a, b = WHAT.split(':'); {'sim': sim, 'draw': draw}[a](b)
