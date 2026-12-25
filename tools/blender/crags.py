"""Crags for the steep parts of real hills, where nobody can walk: tilted beds of ochre-grey quartzite, broken into large angular blocks.
The shapes are in crag_shape.py (try them there first). See kit.py for how to run. js/flora.js sets them on the tiles of map.steep:
crag1-3 are about three to four tiles wide, crag4-6 two, crag7-8 one; side by side they join into one line of cliffs."""
from kit import *
import numpy as np
from ground_tex import big_mesh, mix
from decor import tufts, shrub, DRY
from crag_shape import CRAGS, FACES, shape
RT, FW, UP = np.array([.70711, .70711, 0]), np.array([-.70711, .70711, 0]), np.array([0, 0, 1.])
STONE = ['#5b4c3b', '#7a6750', '#998466', '#ab9676', '#8c735a']


def waves(p, seed):
    """Smooth random numbers from the place alone, so that neighbouring faces fit together."""
    g = np.random.default_rng(seed); out = np.zeros(p.shape[:-1])
    for f, a in ((5, .5), (11, .32), (23, .2), (47, .13)):
        for _ in range(3): d = g.normal(size=3); out += a * np.sin(p @ (d / np.linalg.norm(d)) * f + g.uniform(0, 6.28)) / 1.7
    return out


def crag(name):
    L, D, H, seed = CRAGS[name]; g = np.random.default_rng(seed + 500); V, F, C = [], [], []; n = 0
    for corners, tone, what in shape(name):
        m = 9 if what == 'rock' else 4; u = np.linspace(0, 1, m); A, B = np.meshgrid(u, u); mid = corners.mean(0); size = np.ptp(corners, 0).max(); off = g.uniform(0, 50, 3)
        for f in FACES:
            a, b, c, d = corners[list(f)]; P = a + (b - a) * A[..., None] * (1 - B[..., None]) + (c - d) * A[..., None] * B[..., None] + (d - a) * B[..., None]
            k = waves(P * 1.0 + off, seed); edge = np.minimum(np.minimum(A, 1 - A), np.minimum(B, 1 - B)); out = P - mid; out /= np.linalg.norm(out, axis=-1, keepdims=True) + 1e-6
            P = P + out * (k * .05 - .035 * np.exp(-edge * 14))[..., None] * min(1, size * 1.6)      # chipped faces, worn edges
            t = np.clip(tone * .75 + .12 + k * .16 + g.normal(0, .05, k.shape), 0, 1); col = mix(STONE, t) * (1 + .16 * np.exp(-edge * 16) * (f[0] == 4) - .10 * (waves(P + 9, seed + 3) > .55))[..., None]
            col = col * np.clip(.62 + P[..., 2:3] * 1.1, .62, 1)      # earth and damp at the foot
            i = np.arange(m * m).reshape(m, m) + n; V.append((P[..., :1] * RT + P[..., 1:2] * FW + P[..., 2:] * UP).reshape(-1, 3)); C.append(col.reshape(-1, 3)); F.append(np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)); n += m * m
    big_mesh(np.concatenate(V), np.concatenate(F), np.concatenate(C), mat('#ffffff', .95, vcol=True), flat=True)
    at = lambda a, b: tuple((a * RT + b * FW)[:2])
    for k in range(int(5 + 6 * L)):                                 # dry grass and a little green between the fallen stones
        a, b = g.uniform(-1.02, 1.02) * L, -D * g.uniform(.95, 1.5); tufts(DRY if k % 3 else ['#76803c', '#667234'], (16, float(g.uniform(.12, .22)), .13, at(a, b)))
    for k in range(int(L * 2.2)):                                   # and in the cracks, where earth has gathered
        a, z = g.uniform(-.75, .75) * L, H * g.uniform(.30, .62); from mathutils import Vector as Vec
        o = len(bpy.data.objects); before = set(bpy.data.objects); tufts(DRY if k % 2 else ['#6f7a38', '#5c6a30'], (18, float(g.uniform(.13, .22)), .11, at(a, -D * .45)))
        for ob in set(bpy.data.objects) - before: ob.location.z += z


SIZE = lambda n: dict(group='decor', side=int(CRAGS[n][0] * 150 + 60), up=int(CRAGS[n][2] * 40 + 60), colours=40, fn=lambda: crag(n))
if __name__ == '__main__': run({n: SIZE(n) for n in CRAGS})
