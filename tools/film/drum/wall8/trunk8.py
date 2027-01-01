"""gap between trunk and tusks, metres of the film, picture by picture (negative: one goes through the other). python trunk8.py [goal]"""
import sys, numpy as np, giant8, opening_elephant as EL
b = giant8.load(); J = b.J.index; n = EL.NT; BIG = giant8.BIG; U = np.linspace(0, 1, 41)
def gaps(pts):
    out = []
    for f, P in pts:
        H = b.rec[f + 12]['B'][J('head')]; Q = np.stack([np.interp(U, np.linspace(0, 1, n + 1), P[:, i]) for i in range(3)], 1); R = np.array([EL.TR(u) for u in U]); m = 9
        for sd in (1, -1):
            c, r = EL.tusk(sd); k = len(c) // 4; c = (np.c_[c, np.ones(len(c))] @ H.T)[:, :3]; d = np.linalg.norm(Q[:, None] - c[None, k:], axis=2) - R[:, None] - np.asarray(r)[None, k:]; m = min(m, d.min())
        out.append((f + 12, round(float(m * BIG), 2)))
    return out
def real(f):      # from the worked out movement
    B = b.rec[f + 12]['B']; N = b.nodes if hasattr(b, 'nodes') else np.linspace(EL.TB, EL.TIP, n + 1); return np.array([(B[J('t%d' % min(k, n - 1))] @ np.append(N[k], 1))[:3] for k in range(n + 1)])
def goal(f): return b.trunk_goal(b.rec[f + 12]['B'][J('head')], f / 24)
if __name__ == '__main__':
    F = range(50, 109, 3); print('real', gaps([(f, real(f)) for f in F]))
    base = dict(giant8.OUT); bt = dict(giant8.TRUNK); print('goal', gaps([(f, goal(f)) for f in F]))
    for nm, O, T in (('late swing', {-12: 0, 88: 0, 109: -30}, bt), ('no swing', {-12: 0, 109: 0}, bt), ('other way', {-12: 0, 70: 0, 109: 14}, bt), ('late small', {-12: 0, 92: 0, 109: -18}, bt), ('early up, late', {-12: 0, 84: 0, 104: -26, 109: -28}, {**bt, 76: (30, 40, 70, 110, 150), 90: (30, 42, 88, 140, 200)})):
        giant8.OUT, giant8.TRUNK = O, T; print(nm, gaps([(f, goal(f)) for f in F]))
