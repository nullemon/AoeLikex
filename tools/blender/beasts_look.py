"""Quick look at the animals of beasts.py without rendering: the bent skin drawn point by point, frame beside frame, over a moving ground line; and measurements."""
import math
import numpy as np
from PIL import Image, ImageDraw
import moves_beasts as mb
from moves_beasts import LEGS
VIEWS = {'side': ((1, 0, 0), (0, 0, 1)), 'left': ((-1, 0, 0), (0, 0, 1)), 'front': ((0, 1, 0), (0, 0, 1))}
def game_view(d): a = -d * math.pi / 4; c, s = math.cos(a), math.sin(a); r = lambda v: (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]); return r((.7071, .7071, 0)), r((-.35355, .35355, .86603))


def splat(B, v, view, k, W, H, ax, ay, lift=0):
    from beasts import normals
    r, u = (np.array(q, float) for q in (VIEWS[view] if isinstance(view, str) else game_view(view))); d = np.cross(r, u); f = np.array([(q[0], q[1], q[2]) for q in B.f]); g = np.array([(q[0], q[2], q[-1]) for q in B.f if len(q) > 3]); f = np.vstack([f, g]); nn = normals(v, B.f)
    b = np.array([[1/3, 1/3, 1/3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]); p = np.concatenate([(v[f] * w[None, :, None]).sum(1) for w in b]); c = np.concatenate([(B.c[f] * w[None, :, None]).sum(1) for w in b]); n = np.concatenate([(nn[f] * w[None, :, None]).sum(1) for w in b])
    L = u * .75 + d * .55 - r * .35; L /= np.linalg.norm(L); sh = .34 + .80 * np.clip(n @ L, 0, 1); z = p @ d; o = np.argsort(z); x = (p @ r * k + ax)[o].astype(int); y = (ay - (p @ u + lift) * k)[o].astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    im = np.zeros((H, W, 4), np.uint8); col = np.clip(np.power(np.clip(c * sh[:, None], 0, 1), 1 / 2.2) * 255, 0, 255)[o]; im[y[ok], x[ok], :3] = col[ok]; im[y[ok], x[ok], 3] = 255; return Image.fromarray(im)


def shape(B, item, side=-1, log=None):
    """Bent points of one frame; for a gait also which hooves are down."""
    down = {}
    if isinstance(item, tuple): p, down = item[0].frame(B, item[1])
    elif isinstance(item, str): p = mb.fall(side)[int(item[4:])]
    else: p = item
    l = []; T, M, a = mb.solve(B, p, l); v, _ = B.posed(T, M)
    from beasts import ground, eased, tailed
    v = tailed(B, eased(B, v), p)
    v = ground(B, v, p.get('limp')) if B.S.get('moves') else v
    if log is not None: log.append((down, l, a, p))
    return v, down, p, a


def strip(B, items, view='side', k=150, w=1.75, h=1.95, per=6, line=True):
    W, H = int(w * k), int(h * k); n = len(items); out = Image.new('RGB', (W * min(per, n), H * ((n + per - 1) // per)), (108, 134, 78)); dr = ImageDraw.Draw(out)
    for i, it in enumerate(items):
        v, down, p, a = shape(B, it); ax, ay = int(W * .50), int(H * .93); X, Y = i % per * W, i // per * H; g = 0
        if isinstance(it, str): g = -v[:, 2].min(); v = v + (0, 0, g)
        im = splat(B, v, view, k, W, H, ax, ay); 
        if line and view == 'side':
            dr.line((X, Y + ay, X + W, Y + ay), fill=(60, 80, 40))
            if isinstance(it, tuple):
                s = it[0].stride * it[1]
                for j in range(-4, 10): x = X + ax + int((j * .25 - s % .25) * k); X <= x < X + W and dr.line((x, Y + ay, x, Y + ay + 8), fill=(30, 50, 20))
        out.paste(im, (X, Y), im); dr.text((X + 4, Y + 3), '%d %s' % (i, ' '.join(n for n in LEGS if down.get(n, (0,))[0])), fill=(255, 255, 255))
    return out


def measure(B, name, G, px):
    """Numbers for one gait: slip of planted hooves, joints, smoothness of the body. px: sprite pixels per unit."""
    N = 48; foot = {n: [] for n in LEGS}; miss = 0; ang = {n: [] for n in LEGS}; zs = []; low = []
    for i in range(N):
        t = i / N; p, down = G.frame(B, t); T, M, a = mb.solve(B, p); MM = B.matrices(T, M); zs.append((M @ np.r_[.0, 0, .8, 1])[2]); air = True
        for n in LEGS:
            q = (B.S['fore'] if n[0] == 'F' else B.S['hind'])[-1]; w = MM[n + str(len(B.rest[n[0]]) - 1)] @ np.array((q[0], (B.S['fy'] if n[0] == 'F' else B.S['hy']) * (1 if n[1] == 'L' else -1), q[1], 1)); foot[n].append((t, w[0] + G.stride * t, w[1], w[2], down[n][0])); miss = max(miss, down[n][1]) if down[n][0] else miss; ang[n].append(a[n])
    print('== %s: stride %.2f, worst miss of a planted hoof %.2f px' % (name, G.stride, miss * px))
    for n in LEGS:
        f = np.array(foot[n]); land = G.land[n]; d = f[f[:, 4] > 0]; t = d[:, 0]; x = np.where(t < land - 1e-9, d[:, 1] + G.stride, d[:, 1]); y = d[:, 2]; a = np.array(ang[n]); s = 'slip along %.2f px, sideways %.2f px, lift %.2f px' % (np.ptp(x) * px, np.ptp(y) * px, np.ptp(d[:, 3]) * px)
        nx = np.abs(np.diff(np.vstack([a, a[:1]]), axis=0)).max(0) * N / G.n
        if n[0] == 'F': s += ' | shoulder %.0f..%.0f elbow %.0f..%.0f knee %.0f..%.0f' % (*mm(180 - (a[:, 0] - a[:, 1])), *mm(180 - (a[:, 2] - a[:, 1])), *mm(180 + (a[:, 3] - a[:, 2])))
        else: s += ' | stifle %.0f..%.0f hock %.0f..%.0f' % (*mm(180 - (a[:, 0] - a[:, 1])), *mm(180 - (a[:, 2] - a[:, 1])))
        print(n, s, '| fastest turn per frame', np.round(nx).astype(int))
    z = np.array(zs) * px; print('body height %.1f..%.1f px, greatest change of its speed %.2f px a frame^2' % (z.min(), z.max(), np.abs(np.roll(z, -(N // G.n)) - 2 * z + np.roll(z, N // G.n)).max())); print('off the ground:', ''.join('.' if not any(foot[n][i][4] for n in LEGS) else '#' for i in range(0, N)))
mm = lambda a: (a.min(), a.max())


def animate(B, items, views, k, ms, path=None, w=2.1, h=1.7, bg=(98, 128, 58)):
    """Frames of a gait side by side in several views, over a ground that moves under it."""
    out = []; W, H = int(w * k), int(h * k)
    for i, it in enumerate(items):
        im = Image.new('RGB', (W * len(views), H), bg); dr = ImageDraw.Draw(im); v, *_ = shape(B, it); s = it[0].stride * it[1]
        for j, vw in enumerate(views):
            r, u = (np.array(q) for q in (VIEWS[vw] if isinstance(vw, str) else game_view(vw))); ax, ay = W * j + W // 2, int(H * .86)
            for a in range(-12, 13):
                for b in (-3, -2, -1, 0, 1, 2): q = np.array((a * .29 - s % .29, b * .29, 0)); x, y = ax + q @ r * k, ay - q @ u * k; W * j <= x < W * (j + 1) and dr.line((x, y, x + 3, y), fill=(66, 92, 40))
            p = splat(B, v, vw, k, W, H, W // 2, int(H * .86)); im.paste(p, (W * j, 0), p)
        out.append(im)
    if path: out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0)
    return out


def body(name, OUT):
    """The finished body, kept between two looks as long as beasts.py has not changed."""
    import os, pickle, hashlib, beasts
    p = os.path.join(OUT, name + '.body'); key = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beasts.py'), 'rb').read()).hexdigest()
    if os.path.exists(p):
        k, d = pickle.load(open(p, 'rb'))
        if k == key: B = beasts.Body.__new__(beasts.Body); B.__dict__.update(d); return B
    B = beasts.Body(beasts.KINDS[name]); pickle.dump((key, {k: v for k, v in B.__dict__.items() if k not in ('HU', 'HN')}), open(p, 'wb')); return B


def look(name, OUT, what=None):
    from beasts import KINDS
    import os
    B = body(name, OUT); px = KINDS[name]['tall'] * 90.51; print('points', len(B.v), flush=True); M, _ = mb.moves(name); what = what.split(',') if what else ['rest', *M]
    for w in what:
        if w == 'rest':
            im = [splat(B, B.v, q, 330, 620, 640, 290, 600) for q in ('side', 'front', 1, 7)]; o = Image.new('RGB', (620 * 4, 640), (108, 134, 78))
            for i, q in enumerate(im): o.paste(q, (620 * i, 0), q)
            o.save(os.path.join(OUT, name + '_rest.png')); continue
        for q in os.environ.get('VIEW', 'side').split(','): strip(B, M[w], int(q) if q.isdigit() else q).save(os.path.join(OUT, '%s_%s%s.png' % (name, w, '' if q == 'side' else '_' + q)))      # VIEW=0,3,7: as the game sees that direction
        if isinstance(M[w][0], tuple): measure(B, w, M[w][0][0], px)
