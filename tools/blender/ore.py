"""Gold and stone to be dug: low heaps of worn boulders, as they lie where a hill has weathered away.
iron, iron2, iron3 (the key of old; for the player it is gold): warm brown ore that is full of gold: lumps of it stand out of the rock and lie loose at its foot.
stone, stone2, stone3: cool grey granite, clean broken faces, nothing yellow in it, so that the two are told apart at one glance.
    python3 tools/blender/ore.py <outdir> <name>          see kit.py
    python3 tools/blender/ore.py <outdir> <name>_u1 to _u5   the same heap while it is dug away, the least of it last
    python3 tools/blender/ore.py <outdir> pack            the five of each side by side: <name>_s.png and <name>_s.json"""
import sys, os, json
if __name__ == '__main__' and sys.argv[2:3] == ['pack']:
    from PIL import Image
    for n in ('iron', 'iron2', 'iron3', 'stone', 'stone2', 'stone3'):
        x, fr, ims = 0, [], []
        for u in range(1, 6): e = json.load(open('%s/%s_u%d.json' % (sys.argv[1], n, u)))['entry']; i = Image.open('%s/%s_u%d.png' % (sys.argv[1], n, u)).convert('RGBA'); fr.append([x, 0, i.width, i.height, e['ax'], e['ay']]); ims.append(i); x += i.width + 1
        a = Image.new('RGBA', (x, max(i.height for i in ims)));
        for f, i in zip(fr, ims): a.paste(i, (f[0], 0))
        a.quantize(255, method=Image.Quantize.FASTOCTREE).save('%s/%s_s.png' % (sys.argv[1], n), optimize=True); json.dump({'group': 'stages', 'entry': {'file': n + '_s.png', 'frames': fr, 'pixel': 2.0}}, open('%s/%s_s.json' % (sys.argv[1], n), 'w'))
    sys.exit()
from kit import *
import numpy as np
from ground_tex import big_mesh, mix
RT, FW, UP = np.array([.70711, .70711, 0]), np.array([-.70711, .70711, 0]), np.array([0, 0, 1.])
ORE = ['#3d3022', '#594632', '#746048', '#8d775a', '#6e5a42']; GOLD = ['#8a5a0a', '#b9820c', '#e0ac18', '#f3c838', '#ffe88c']; GREY = ['#4a4f56', '#60666d', '#767c83', '#8d9298', '#6a7077']
#            across, away, height of the middle, radius
HEAPS = {1: [(-.33, .16, .17, .25), (.02, .24, .20, .29), (.36, .12, .16, .23), (-.13, -.02, .24, .25), (.20, .02, .30, .22), (-.42, -.12, .11, .17), (-.20, -.26, .13, .20), (.12, -.24, .14, .22), (.42, -.14, .12, .18), (.02, .10, .46, .18), (.30, -.36, .07, .11), (-.05, -.42, .06, .10), (-.36, -.34, .06, .09)],
         2: [(-.20, .24, .18, .26), (.18, .22, .17, .25), (-.38, .02, .15, .22), (0, .03, .27, .27), (.36, 0, .15, .22), (-.20, -.17, .15, .22), (.16, -.18, .17, .24), (-.06, .16, .47, .16), (.40, -.26, .08, .13), (-.40, -.26, .08, .12), (0, -.38, .08, .13), (.24, -.42, .05, .08)],
         3: [(-.40, .12, .14, .21), (-.08, .20, .22, .30), (.28, .20, .18, .25), (.08, -.02, .23, .24), (-.24, -.07, .22, .23), (.44, -.02, .12, .18), (.30, -.18, .15, .21), (-.04, -.28, .13, .20), (-.36, -.27, .09, .14), (.10, .12, .45, .17), (.14, -.44, .05, .09), (.47, -.30, .05, .08)]}


def waves(p, g, freqs):
    out = np.zeros(p.shape[:-1])
    for f, a in freqs:
        for _ in range(3): d = g.normal(size=3); out += a * np.sin(p @ (d / np.linalg.norm(d)) * f + g.uniform(0, 6.28)) / 1.7
    return out


def ball(n):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 2 * n), np.linspace(0, np.pi, n)); P = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1); i = np.arange(2 * n * n).reshape(n, 2 * n)
    return P, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)


def boulder(g, at, r, cols, cut, lumps, put):
    """A ball with some twenty flat faces knocked off it and their edges worn round. lumps: how much of it is gold."""
    n = 44 if r > .14 else 26; P, F = ball(n); far = np.full(P.shape[:-1], 1.); lit = np.zeros(P.shape[:-1])
    for _ in range(24 if cut else 20):                           # every blow takes away what lies beyond a plane
        d = g.normal(size=3); d /= np.linalg.norm(d); h = g.uniform(.72, .93) if cut else g.uniform(.75, .95); c = P @ d; t = np.where(c > .05, h / np.maximum(c, .05), 9); far = -np.log(np.exp(-far * 26) + np.exp(-np.minimum(t, 3) * 26)) / 26
    Q = P * far[..., None]; size = np.array([g.uniform(1.0, 1.22), g.uniform(.92, 1.1), g.uniform(.74, .90)]) * r; an = g.uniform(0, 6.28); off = g.uniform(0, 50, 3)
    k = waves(P + off, g, ((4, .5), (9, .3), (19, .22))); fine = waves(P + off, g, ((31, .5), (57, .5)))
    tone = np.clip(g.uniform(.30, .70) + k * .20 + fine * .07 + g.normal(0, .035, k.shape), 0, 1); col = mix(cols, tone)
    crack = np.exp(-np.abs(waves(P + off * 2, g, ((3.1, .6), (6.3, .4)))) * 22) * (fine > -.35); Q = Q * (1 + .022 * k + .008 * fine - .035 * crack)[..., None]; col = col * (1 - .42 * crack)[..., None]
    gold = np.zeros(k.shape, bool)
    if lumps:                                                    # lumps that stand out of the rock, most of them where the light falls
        for _ in range(int(lumps * 11) + 3):
            d = g.normal(size=3) + np.array([0, -.5, .8]); d /= np.linalg.norm(d); w = g.uniform(.13, .34) * (1 if r > .14 else 1.6); a = np.arccos(np.clip(P @ d, -1, 1)) * (1 + .13 * fine + .24 * k); m = a < w; dome = np.sqrt(np.clip(1 - (a / w) ** 2, 0, 1))
            Q = Q * (1 + .115 * dome * (w / .2))[..., None]; gold |= m; s = np.clip(.38 + .45 * dome + .16 * fine, 0, 1); col = np.where(m[..., None], mix(GOLD, s), col)
        ring = ~gold & (np.roll(gold, 1, 0) | np.roll(gold, -1, 0) | np.roll(gold, 1, 1) | np.roll(gold, -1, 1)); col = np.where(ring[..., None], col * .62, col)
    Q = Q * size; ca, sa = np.cos(an), np.sin(an); Q = np.stack([Q[..., 0] * ca - Q[..., 1] * sa, Q[..., 0] * sa + Q[..., 1] * ca, Q[..., 2]], -1); W = Q + np.array(at); W = np.where(W[..., 2:3] < -.03, np.concatenate([W[..., :2], np.full(W[..., 2:3].shape, -.03)], -1), W)
    col = col * np.clip(.70 + W[..., 2:3] * 1.5, .70, 1); V = (W[..., :1] * RT + W[..., 1:2] * FW + W[..., 2:] * UP).reshape(-1, 3); G = gold.reshape(-1)[F].sum(1) >= 2; put(V, F, (col ** (1.25 if lumps else 1.15)).reshape(-1, 3), G)


def heap(k, ore, used=0):
    g = np.random.default_rng(70 + k + (10 if ore else 0)); parts = {0: [[], [], [], 0], 1: [[], [], [], 0]}
    def put(V, F, C, G):
        for q in (0, 1):
            f = F[G == bool(q)]
            if len(f): p = parts[q]; p[0].append(V); p[1].append(f + p[3]); p[2].append(C); p[3] += len(V)
    left = sorted(HEAPS[k], key=lambda h: h[2]); left = left[:round(len(left) * (1, .92, .77, .60, .42, .24)[used])]; low = 1 - .07 * used   # the top goes first, and what stays lies lower
    for q, (a, b, z, r) in enumerate(left):
        z *= low; r *= low; g = np.random.default_rng((70 + k) * 100 + q + (50 if ore else 0))   # a boulder looks the same as long as it lies there
        if ore: boulder(g, (a, b, z * .92), r * .98, ORE, False, g.uniform(.6, 1.0), put)
        else: boulder(g, (a * .98, b, z), r * 1.03, GREY, True, 0, put)
    for n in range(26 + 5 * used):                                          # what has broken off
        an, d = g.uniform(0, 6.28), g.uniform(.46 - .07 * used, .66); s = g.uniform(.018, .045); a, b = np.cos(an) * d, np.sin(an) * d * .86 - .04
        if ore and n % 2: boulder(g, (a, b, s * .5), s * .9, GOLD[1:4], False, 0, lambda V, F, C, G: put(V, F, C * 1.05, np.ones(len(F), bool)))
        else: boulder(g, (a, b, s * .5), s * 1.2, ORE if ore else GREY, True, 0, put)
    for q, m in ((0, mat('#ffffff', .92, vcol=True)), (1, mat('#fffffe', .30, .35, vcol=True))):
        if parts[q][0]: big_mesh(np.concatenate(parts[q][0]), np.concatenate(parts[q][1]), np.concatenate(parts[q][2]), m, flat=False)


THINGS = {('iron' if ore else 'stone') + ('' if k == 1 else str(k)): dict(fn=lambda k=k, ore=ore: heap(k, ore), node=True, side=90, up=80, colours=64) for ore in (1, 0) for k in (1, 2, 3)}
THINGS.update({n + '_u%d' % u: dict(q, fn=lambda n=n, u=u: heap(int(n[-1]) if n[-1].isdigit() else 1, n[0] == 'i', u)) for n, q in list(THINGS.items()) for u in range(1, 6)})
if __name__ == '__main__': run(THINGS)
