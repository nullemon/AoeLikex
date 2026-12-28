"""Hands for people who are seen near (the two in the boat of the opening film): a palm, four fingers of three bones and a thumb that stands against them, each bone its own
rigid piece of opening_army.Things, so that a hand can lie open over an edge, close round a pole or rest on the rim of a pot.

    add(things, 'herL', colour, size)                       the sixteen pieces, bound to places 'herL.palm', 'herL.0.0' ... 'herL.4.2'
    places('herL', H, pose)  -> {place: 4x4}                 H: 4x4 at the wrist; x out of the palm, y towards the thumb, z along the fingers
    frame(wrist, fingers, palm, sd)                          that H: fingers and palm are directions; sd 1 a left hand, -1 a right one
    POSE['rest' | 'drape' | 'rim' | 'grip']                  bends of the three joints of the fingers, spread, and the thumb
In metres, for a man of size 1."""
import math
import numpy as np
from opening_elephant import rot, move
from opening_army import tube

#        y at the knuckle, z of the knuckle, lengths of the three bones, thickness
FING = ((.029, .090, (.040, .024, .021), .0098), (.0095, .095, (.044, .028, .022), .0100), (-.010, .091, (.040, .026, .021), .0096), (-.028, .082, (.032, .020, .019), .0085))
THUMB = ((.005, .032, .020), (.036, .029, .024), .0105)
POSE = dict(rest=dict(f=((14, 22, 12), (18, 26, 14), (22, 30, 16), (26, 34, 18)), spread=(5, 1, -3, -8), thumb=(34, 22, 30, 10, 16)),
            drape=dict(f=((22, 34, 18), (30, 40, 22), (36, 44, 24), (40, 46, 26)), spread=(7, 2, -3, -9), thumb=(36, 14, 20, 8, 14)),
            rim=dict(f=((38, 48, 26), (44, 52, 30), (48, 54, 30), (50, 56, 32)), spread=(8, 2, -4, -10), thumb=(40, 40, 50, 16, 28)),
            grip=dict(f=((62, 84, 46), (66, 88, 50), (70, 90, 52), (74, 92, 54)), spread=(3, 1, -1, -3), thumb=(28, 62, 80, 34, 46)))


def cap(L, r0, r1, seg=9, flat=1.):
    """One bone of a finger along z, round at both ends, a little thicker at the joints."""
    n = 5; a = np.linspace(0, math.pi / 2, n); z = list(-r0 * np.cos(a) * .9) + [L * .12, L * .5, L * .88] + list(L + r1 * np.sin(a) * .9); r = list(np.maximum(r0 * np.sin(a), .0004)) + [r0 * 1.05, .5 * (r0 + r1) * .90, r1 * 1.04] + list(np.maximum(r1 * np.cos(a), .0004)); V, F = tube([(0, 0, q) for q in z], r, seg); V[:, 0] *= flat; return V, F


def palm():
    """Broad and flat, thicker at the heel and at the ball of the thumb, the knuckles a low ridge."""
    z = np.array([-.012, -.004, .012, .035, .060, .082, .094, .101]); w = np.array([.020, .027, .034, .040, .043, .043, .038, .022]); V, F = tube([(0, 0, q) for q in z], w, 14); t = np.interp(V[:, 2], z, [.90, .78, .62, .46, .40, .40, .42, .50]); V[:, 0] *= t; V[:, 0] += .004 * np.clip(V[:, 1] / .04, 0, 1) * np.clip(1 - abs(V[:, 2] - .03) / .04, 0, 1); V[:, 1] += .001; return V, F


def add(T, name, col, size=1., mat='skin', dust=.04, nail='#c9a58c'):
    V, F = palm(); T.add(name + 'palm', V * size, F, mat, col, name + '.palm', dust=dust)
    for i, (y, z, L, r) in enumerate(FING):
        for j in range(3): V, F = cap(L[j], r * (1, .93, .86)[j], r * (.93, .86, .74)[j], flat=.92); T.add('%sf%d%d' % (name, i, j), V * size, F, mat, col, '%s.%d.%d' % (name, i, j), dust=dust)
    for i in range(5):      # nails: a pale small shield on the back of each last bone
        L, r = (FING[i][2][2], FING[i][3] * .74) if i < 4 else (THUMB[1][2], THUMB[2] * .80); V, F = cap(L * .42, r * .72, r * .66, 8, .30); V[:, 0] -= r * .78; V[:, 2] += L * .50; T.add('%sn%d' % (name, i), V * size, F, mat, nail, '%s.%d.2' % (name, i), dust=0.)
    for j in range(3): r = THUMB[2]; V, F = cap(THUMB[1][j], r * (1.25, 1., .92)[j], r * (1., .92, .80)[j], flat=(1.1, .95, .9)[j]); T.add('%sf4%d' % (name, j), V * size, F, mat, col, '%s.4.%d' % (name, j), dust=dust)


def frame(wrist, fingers, palmward, sd):
    """The place of a hand: z along the fingers, x out of the palm (as near to palmward as may be), y towards the thumb."""
    z = np.asarray(fingers, float); z = z / np.linalg.norm(z); x = np.asarray(palmward, float); x = x - z * (x @ z); x = x / np.linalg.norm(x); y = np.cross(z, x) * (-sd); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, wrist; return M


def places(name, H, pose, size=1., more=0., seed=0.):
    """Where each piece is. pose: a name of POSE or such a dict; more: degrees added to every finger joint (a hand that breathes or tightens)."""
    p = POSE[pose] if isinstance(pose, str) else pose; P = {name + '.palm': H}
    for i, (y, z, L, r) in enumerate(FING):
        a = p['f'][i]; M = H @ move((.001, y * size, z * size)) @ rot('x', -p['spread'][i]) @ rot('y', a[0] + more * .6); P['%s.%d.0' % (name, i)] = M
        for j in (1, 2): M = M @ move((0, 0, L[j - 1] * size)) @ rot('y', a[j] + more); P['%s.%d.%d' % (name, i, j)] = M
    out, opp, turn, b1, b2 = p['thumb']; M = H @ move(np.array(THUMB[0]) * size) @ rot('x', -out) @ rot('y', opp) @ rot('z', -turn); P[name + '.4.0'] = M
    for j, b in ((1, b1), (2, b2)): M = M @ move((0, 0, THUMB[1][j - 1] * size)) @ rot('y', b + more * .5); P['%s.4.%d' % (name, j)] = M
    return P


def tip(name, P, i=1, size=1.):
    """World place of the pad of finger i's last bone (to check a hold)."""
    L = (FING[i][2] if i < 4 else THUMB[1])[2]; M = P['%s.%d.2' % (name, i)]; return (M @ np.array((0, 0, L * size, 1)))[:3]
