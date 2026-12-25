"""The elephant of the film (opening_elephant.py), standing in its walk and seen exactly from the side: its outlines and its light, as a guide for the brush of storykit.elephant().
    python3 tools/blender/story_elephant.py        writes tools/blender/story_elephant.npz        (some minutes, no Blender window)
Points of the drawing: x = 610 + 300 X, y = 995 - 300 Z (X, Z in metres)."""
import os
import numpy as np
from opening_elephant import *
from story_trace import see, outline, shade
HERE = os.path.dirname(os.path.abspath(__file__)); SC, X0, Y0, SIZE = 300, 610, 995, (1640, 1060); keep = {}
w = Walk(); bull = Bull(w, .02, None); S = bull.S; F = S['faces'] if 'faces' in S else S['F']; J = bull.J; W = S['W']
rec = bull.run(0., 30, 24, 2., 8); far = W[:, [i for i, j in enumerate(J) if j.endswith('L') and j[:-1] in ('fore', 'hand', 'shank', 'pes', 'arm', 'thigh')]].sum(1); V0 = S['V']
for name, k in (('walk', 12), ('stand', 28)):
    r = rec[k]; V = bull.body(r).astype(float); off = np.array([w.v * (r['t'] - w.t0), 0, 0]); V -= off; f_ = far > .5; fore = V0[:, 0] > 0
    for part, on in (('near', ~f_), ('farfore', f_ & fore), ('farhind', f_ & ~fore)): m, im = see(V, F, on, SC, X0, Y0, SIZE); keep[f'{name}_{part}'] = outline(m); keep[f'{name}_{part}_light'] = shade(m, im); print(name, part, len(keep[f'{name}_{part}']), flush=True)
    e = r['ears'][1] - off; q = np.arange(EU * EV).reshape(EU, EV); Q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); m, im = see(e, Q, np.ones(len(e), bool), SC, X0, Y0, SIZE, 40); keep[name + '_ear'] = outline(m); keep[name + '_ear_light'] = shade(m, im)
    H = r['B'][J.index('head')]; to = lambda P: np.asarray(P) @ H[:3, :3].T + H[:3, 3] - off; flat = lambda P: np.stack([X0 + SC * P[:, 0], Y0 - SC * P[:, 2]], 1).astype(np.float32)
    for sd, n in ((-1, 'tusk'), (1, 'tusk_far')): c, r_ = tusk(sd); keep[f'{name}_{n}'] = np.c_[flat(to(c)), r_ * SC].astype(np.float32)
    keep[name + '_tail'] = flat(r['tail'] - off)
np.savez_compressed(os.path.join(HERE, 'story_elephant.npz'), **keep)
