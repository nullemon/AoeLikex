"""The two-horse chariot for gaits_mounted.py (which loads this; it is not run by itself): a walk, a trot and a gallop for both horses, and wheels that turn by exactly the ground they cover.

The wheel looks the same again after a fifth of a turn (ten spokes of two colours, five pairs of painted panels). So a round of steps covers whole fifths of its rim: two in the walk, three in the trot, four in the gallop.
The spokes stand 36 degrees apart. From picture to picture they go on by 13.5 degrees in the trot (16 pictures) and by 12 in the gallop (24 pictures): well under half the gap, so that no spoke seems to stand still or to go back. With 16 pictures the gallop would have 18 degrees, just half the gap.
"""
import math
import numpy as np
import moves_horse as mh, moves_elephant as me
from core import *
from people import P

RIM = .470; FIFTH = 2 * math.pi * RIM / 5      # radius over the tyre, which is also the height of the axle; the way of a fifth of a turn
FIFTHS = {'march': 3, 'run': 4, 'amble': 2}; COUNT = {'march': 16, 'run': 24, 'amble': 16}
STEP = {'march': .06, 'run': .10, 'amble': .09}              # the right horse is this part of a round ahead: a pair, but not one horse twice
YOKE = (1.80 - .66, .845)                      # where the yoke lies on a neck, from the middle of the horse; and how far ahead of the axle it is:
POLE = 1.88


def ready(G):
    """strides of the horses to fit the wheels; G: the names of gaits_mounted.py"""
    G['TROT'], G['STEP'] = FIFTHS['march'] * FIFTH, FIFTHS['amble'] * FIFTH; mh.STRIDE = FIFTHS['run'] * FIFTH; old = me.pose; oldcar, oldreins = me.car, me.reins; now = {}
    def horses(M, anim, t, F):      # in the gallop the traces are tight and the tails low: otherwise hind hooves and tails would strike the front of the car
        up = []
        for n, (b, (x, y)) in enumerate(M.beasts):
            assert abs(b.scale - 1) < 1e-6; q = (t + STEP[anim] * n) % 1; p = G['trot' if anim == 'march' else 'amble'](q, (1, -2)[n]) if anim != 'run' else mh.gallop(q, (1, -3)[n], .85); p['tail'] = p['tail'] if anim != 'run' else 20 + 5 * math.cos(2 * math.pi * (q - .55)); p.update(side=(3, -4)[n] + 2 * math.sin(2 * math.pi * (q + .3 * n))); b.root.matrix_basis = F @ Matrix.Translation((x + (.025 if anim == 'run' else 0), y, 0)); b.show(-1)
            b.pose(**mh.planted(p)); bpy.context.view_layer.update(); low = b.low()
            if anim != 'run' or low < 0 or q < .74 or q > .99: b.root.location.z -= low; bpy.context.view_layer.update()
            up.append((b.tr.matrix_world @ Vector((YOKE[0], 0, YOKE[1]))).z - YOKE[1])
        return up
    def car(M, anim, k, step_, rot, dead, F):
        if not now: return oldcar(M, anim, k, step_, rot, dead, F)
        g, t = now['g'], now['t']; l, r = horses(M, g, t, F)
        pitch = -math.degrees(math.asin(((l + r) / 2 + .020) / POLE)); roll = math.degrees(math.atan((l - r) / .55)) * .25 + .9 * math.sin(2 * math.pi * t); M.croot.matrix_basis = F      # the pole rises and sinks with the necks, and the floor tips with it
        M.cbody.rotation_euler = (R(roll), R(pitch), 0); M.cbody.location = (-.80, 0, .47 + .004 * math.sin(4 * math.pi * t)); inv = Euler(M.cbody.rotation_euler).to_matrix().inverted(); turn = FIFTHS[g] * FIFTH * t / RIM
        for w, y in zip(M.wheels, (1, -1)): w.location = inv @ (Vector((-.88, y * .45, RIM)) - M.cbody.location); w.rotation_euler = (inv @ Matrix.Rotation(turn, 3, 'Y')).to_euler()
        for o in M.car: o.hide_render = False
        bpy.context.view_layer.update(); return pitch
    def reins(anim, k, tilt):
        if not now or now['g'] != 'run': return oldreins(anim, k, tilt)
        c = lambda a: math.cos(2 * math.pi * (now['t'] - a)); return P(sp=17 + 4 * c(.95) - tilt, head=-4, aL=(64 + 7 * c(.55), 4, -14), eL=14 - 6 * c(.55), aR=(62 + 7 * c(.60), 4, -14), eR=14 - 6 * c(.60), hL=(20, 6), hR=(0, 6), kL=22 + 5 * c(.45), kR=16 + 5 * c(.45))
    def pose(M, anim, i, n, d):
        if anim not in FIFTHS: return old(M, anim, i, n, d)
        who = M.who if M.who in me.SCORE else M.kind; keep = me.SCORE[who]; now.update(g=anim, t=i / n); me.SCORE[who] = {**keep, 'walk': [k * 8 / n for k in range(n)]}
        try: old(M, 'walk', i, n, d)
        finally: me.SCORE[who] = keep; now.clear()
    me.car, me.reins, me.pose = car, reins, pose


def rolled(M, m, pose):
    """how far each wheel has really turned from picture to picture, seen from outside on a point of its rim, as way along the ground; and how low the tyre is"""
    at, low, n = [], [], COUNT[m]
    for i in range(n + 1):
        pose(m, i % n); w = M.wheels[0].matrix_world; a = w.to_3x3() @ Vector((1, 0, 0)); f = M.croot.matrix_world.to_3x3().inverted() @ a; at.append(math.atan2(-f.z, f.x)); tyre = [o for o in M.wheels[0].children if o.type == 'MESH']; low.append(min((M.carco[o.name] @ np.array(o.matrix_world)[2]).min() for o in tyre))
    step = [((b - a) + math.pi) % (2 * math.pi) - math.pi for a, b in zip(at[:-1], at[1:-1])]; last = (at[0] + FIFTHS[m] * 2 * math.pi / 5 - at[n - 1] + math.pi) % (2 * math.pi) - math.pi; return [s * RIM for s in [*step, last]], low
