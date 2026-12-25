"""Crags for the steep parts of real hills, where nobody can walk: masses of the same broken quartzite as the bare rock in ground_tex.py.
See kit.py for how to run. js/flora.js sets them on the tiles of map.steep: crag1-3 are about three tiles wide, crag4-6 two, crag7-8 one."""
from kit import *
import numpy as np
from ground_tex import smooth, mix, big_mesh
from decor import tufts, brown, shrub, DRY
from scenery import rock

M = 300


def sample(f, x, y): n = len(f); return f[np.mod(np.floor(y * 60).astype(int), n), np.mod(np.floor(x * 60).astype(int), n)]


def mass(rx, ry, tall, seed, dip=(.34, .16), peaks=3):
    """One outcrop: beds of rock that rise to one side and break off in ledges, split into blocks by upright joints."""
    g = np.random.default_rng(seed); n = 512; big, mid, small, grit = smooth(n, 90, seed), smooth(n, 34, seed + 1), smooth(n, 11, seed + 2), smooth(n, 2.2, seed + 3)
    a = np.linspace(-1.25, 1.25, M); X, Y = np.meshgrid(a * rx, a * ry); r = np.hypot(X / rx, Y / ry) + (sample(mid, X * .9, Y * .9) - .5) * .75
    env = np.zeros_like(X)
    for k in range(peaks):                                         # a few heads of unequal height, not one dome
        q = 0 if k == 0 else 1; px, py, h, w = q * g.uniform(-.55, .55) * rx, q * g.uniform(-.40, .40) * ry, 1 - .28 * k * g.uniform(.6, 1.2), g.uniform(.55, .75) * (1 - .10 * k); env = np.maximum(env, h * np.clip(1.25 - np.hypot((X - px) / rx, (Y - py) / ry) / w * .95 + (sample(small, X, Y) - .5) * .4, 0, 1) ** .7)
    env = env * np.clip((1.0 - r) * 3.2, 0, 1); z = env * tall
    c, s = math.cos(.5), math.sin(.5); along, over = X * c + Y * s, -X * s + Y * c      # two sets of joints
    wob = (sample(mid, X * 1.4 + 3, Y * 1.4) - .5) * .30; ja, jb = (along + wob) / .30, (over - wob) / .23; fa, fb = ja % 1, jb % 1; joint = np.clip(1 - np.minimum(np.minimum(fa, 1 - fa) * .30, np.minimum(fb, 1 - fb) * .23) / .018, 0, 1)
    pick = np.random.default_rng(seed + 9).random((64, 64)); block = pick[np.floor(ja).astype(int) % 64, np.floor(jb).astype(int) % 64]
    tilt = X * dip[0] + Y * dip[1]; bed = .115; lift = z + (block - .5) * .16 * np.clip(env * 2, 0, 1); q = (lift - tilt) / bed; e = q - np.floor(q); step = np.floor(q) + np.clip((e - .62) / .38, 0, 1) ** 2      # flat on top, steep in front
    h = np.where(env > .015, np.maximum(step * bed + tilt, 0), 0) + (sample(small, X * 2, Y * 2) - .5) * .05 * (env > .01) + (sample(grit, X * 2, Y * 2) - .5) * .022 - joint * .07 * (env > .05); h = np.maximum(h, 0) * np.clip(env * 9, 0, 1)
    layer = pick[(np.floor(q).astype(int) + 7) % 64, 5]; tone = .40 + (layer - .5) * .42 + (block - .5) * .30 + (sample(mid, X * 2, Y * 2) - .5) * .7
    C = mix(['#5c574e', '#7a7365', '#93897a', '#a99a84', '#8f7d6c'], tone) * (1 - .50 * joint[..., None]) * (.80 + .20 * np.clip(h / tall * 2.2, 0, 1))[..., None] * (1 - .22 * (e < .10))[..., None]
    rust = np.clip((sample(big, X * 3, Y * 3 + 4) - .58) * 5, 0, 1)[..., None]; C = C * (1 - .45 * rust) + mix(['#7d5a3a', '#94704a'], block) * .45 * rust
    idx = np.arange(M * M).reshape(M, M); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); keep = (h.ravel()[f] > .004).any(1); f = f[keep]
    big_mesh(np.stack([X, Y, h - .01], -1).reshape(-1, 3), f, C.reshape(-1, 3), mat('#ffffff', .92, vcol=True), flat=True)
    return lambda x, y: float(h[int(np.clip((y / ry + 1.25) / 2.5 * M, 0, M - 1)), int(np.clip((x / rx + 1.25) / 2.5 * M, 0, M - 1))])


def crag(rx, ry, tall, seed, peaks=3):
    top = mass(rx, ry, tall, seed, peaks=peaks)
    for k in range(int(5 + 7 * rx)):                                # blocks that have come down lie at its foot, towards us above all
        a = rnd.uniform(-2.9, 1.0); q = rnd.uniform(.86, 1.08); s = rnd.uniform(.045, .13); rock((s, s * .8, s * .8), (math.cos(a) * rx * q, math.sin(a) * ry * q), brown, 8, k * 1.3)
    for k in range(int(4 + 6 * rx)):                                # dry grass at the foot
        a = rnd.uniform(0, 6.28); q = rnd.uniform(.80, 1.05); x, y = math.cos(a) * rx * q, math.sin(a) * ry * q
        if top(x, y) < .10: tufts(DRY if k % 3 else ['#7f8a42', '#6f7a38'], (22, rnd.uniform(.16, .26), .15, (x, y)))


def crag1(): crag(1.45, 1.15, 2.4, 21)
def crag2(): crag(1.55, 1.05, 1.9, 34, 4)
def crag3(): crag(1.25, 1.35, 2.2, 47, 4)
def crag4(): crag(.95, .85, 1.5, 52, 2)
def crag5(): crag(1.05, .75, 1.15, 63, 3)
def crag6(): crag(.85, .95, 1.3, 78, 2)
def crag7(): crag(.55, .50, .7, 85, 2)
def crag8(): crag(.62, .45, .42, 91, 2)


BIG, MIDDLE = dict(group='decor', side=170, up=190, colours=48), dict(group='decor', side=120, up=130, colours=48)
if __name__ == '__main__': run({k: dict(BIG if k in ('crag1', 'crag2', 'crag3') else MIDDLE, fn=globals()[k]) for k in ['crag%d' % n for n in range(1, 9)]})
