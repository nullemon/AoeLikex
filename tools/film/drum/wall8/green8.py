"""What grows on the wall of scene 8 (the owner's wish of 1 January 2027): algae from the ground up, vines climbing over the stones, small fig shoots in the joints.
Every leaf and every piece of stem belongs to one stone; when the stone falls they fall with it, so a vine tears at the joints. Own random numbers."""
import math, numpy as np
from scipy import ndimage
from opening_film import *
import grass8
from grass8 import shake, joint_plant

def algae(n, base, w, ed):
    """n: the stone's material; base: its colour; w: the place in the wall"""
    z = n.node('SeparateXYZ', w).node.outputs[2]; tall = n.noise(n.v('MULTIPLY', w, (1., 1.05, .22)), 1.0, 4, .6); fine = n.noise(w, 7., 6, .72); run = n.noise(n.v('MULTIPLY', w, (1., 6., .30)), 1.2, 4, .6)
    v = n.f('ADD', n.f('SUBTRACT', n.f('MULTIPLY', n.map(tall, .30, .70), 2.25), n.f('MULTIPLY', z, .52)), n.f('ADD', n.f('MULTIPLY', n.f('SUBTRACT', fine, .5), 1.1), n.f('ADD', n.f('MULTIPLY', n.f('SUBTRACT', run, .5), .9), n.f('MULTIPLY', ed, .28)))); a = n.map(v, .22, .78)
    col = n.mix(n.map(n.noise(w, 3.3, 5, .65), .36, .64), '#2b3419', '#566233'); col = n.mix(n.map(n.noise(w, 16., 4, .7), .52, .72, 0, .7), col, '#1b1d12'); base = n.mix(n.f('MULTIPLY', a, .80), base, col)
    edge = n.f('MULTIPLY', n.map(v, .02, .30), n.map(v, .34, .70, 1, 0)); base = n.mix(n.f('MULTIPLY', edge, .45), base, '#2b271c')      # the black rim where it dries
    j = n.f('MULTIPLY', n.f('MULTIPLY', ed, n.map(n.noise(w, .8, 4, .6), .44, .60)), n.map(z, 1., 6., .9, .35)); return n.mix(j, base, '#4b5c28')

class Front:
    """the height of the wall's face, and which stone a place belongs to"""
    def __init__(s, ST):
        s.d = .04; s.y0, s.ny, s.nz = -9., 450, 180; m = np.full((s.ny, s.nz), -9.)
        for k in ('in', 'orig'):
            W = (ST[k + '_V'] + ST[k + '_c'][:, None]).reshape(-1, 3).astype(float); i, j = np.floor((W[:, 1] - s.y0) / s.d).astype(int), np.floor(W[:, 2] / s.d).astype(int); ok = (i >= 0) & (i < s.ny) & (j >= 0) & (j < s.nz) & (W[:, 0] > -.2); np.maximum.at(m, (i[ok], j[ok]), W[ok, 0])
        s.m = ndimage.gaussian_filter(np.maximum(ndimage.grey_dilation(m, 3), -.06), .8); s.c = np.concatenate([ST['in_c'], ST['fr_c']]).astype(float); s.h = np.concatenate([np.abs(ST['in_V']).max(1), np.abs(ST['fr_V']).max(1)]).astype(float); s.n = len(ST['in_c'])
        from scipy.spatial import cKDTree; P, O = [], []
        for k, off in (('in', -s.n), ('fr', 0)):
            W = (ST[k + '_V'] + ST[k + '_c'][:, None]).astype(float); o = np.repeat(np.arange(len(W)) + off, W.shape[1]); W = W.reshape(-1, 3); ok = (W[:, 0] > -.12) & (ST[k + '_br'].ravel() < .5); P.append(W[ok]); O.append(o[ok])
        s.tree, s.own = cKDTree(np.concatenate(P)), np.concatenate(O)
    def x(s, y, z): return s.m[np.clip(((np.asarray(y) - s.y0) / s.d).astype(int), 0, s.ny - 1), np.clip((np.asarray(z) / s.d).astype(int), 0, s.nz - 1)]
    def owner(s, P):
        """the stone whose real surface is nearest; below 0: a stone that stays; 9999: no stone near enough, nothing grows there"""
        d, i = s.tree.query(P); o = s.own[i]; return np.where(d > .11, 9999, o)

VINES = ((-6.75, 4.6, 1), (-5.35, 2.3, 2), (-3.95, 5.9, 3), (-2.2, 1.9, 4), (-.6, 1.0, 9), (1.55, 2.4, 5), (3.55, 3.2, 6), (5.55, 5.6, 7), (6.9, 3.1, 8))
HEART = np.array([(0, 0), (.16, .34), (.46, .46), (.78, .24), (1.06, 0), (.78, -.24), (.46, -.46), (.16, -.34), (.50, 0)]); HF = [(8, i, (i + 1) % 8) for i in range(8)]
def climb(r, y0, top):
    """the stems of one vine: lists of (y, z, thickness)"""
    todo = [(y0, .0, r.normal(0, .15), top * 1.25, .019)]; out = []
    while todo and len(out) < 130:
        y, z, a, left, th = todo.pop(0); P = [(y, z, th)]; n = max(3, int(left / .05)); lean = r.normal(0, .25)
        for i in range(n):
            a += r.normal(0, .20) - .10 * (a - lean); y += .05 * math.sin(a); z += .05 * math.cos(a)
            if z < .02 or z > top: break
            P.append((y, z, max(.006, th * (1 - .7 * i / n))))
            if r.random() < .105 and left > .35: todo.append((y, z, a + r.choice([-1, 1]) * r.uniform(.5, 1.25), left * (1 - i / n) * r.uniform(.35, .75), max(.007, th * (1 - .8 * i / n) * .7)))
        out.append(np.array(P))
    return out

def vines(f, xw, TT, ST, blows, mat):
    F0 = Front(ST); SV, SO, LV, LO, LC, LB = [], [], [], [], [], []
    for y0, top, seed in VINES:
        r = np.random.default_rng(900 + seed); g0 = np.array((.055, .105, .026)) * r.uniform(.85, 1.2)
        for P in climb(r, y0, top):
            y, z, th = P.T; X = np.c_[F0.x(y, z) + .006, y, z]
            d = np.diff(X, axis=0); s = np.stack([0 * d[:, 0], -d[:, 2], d[:, 1]], 1); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; w = th[:-1, None] * .5
            for k in range(len(d)): p, q = X[k], X[k + 1] + d[k] * .08; SV.append([p - s[k] * w[k], p + [w[k, 0] * 1.3, 0, 0], p + s[k] * w[k], q - s[k] * w[k], q + [w[k, 0] * 1.3, 0, 0], q + s[k] * w[k]]); SO.append((p + q) / 2)
            full = .35 + 1.5 * float(grass8.nz(np.array([y0]), np.array([z.mean()]), 1.3, seed)[0]); m = r.poisson(2.2 * full * (1 - .45 * np.exp(-((y + 3.35) / .55) ** 2 - ((z - 1.2) / .9) ** 2)), len(X)); k = np.repeat(np.arange(len(X)), m)
            for i in k:
                size = r.uniform(.034, .104) * (1 - .45 * i / max(8, len(X))); c = X[i] + [r.uniform(.006, .035), r.normal(0, .030), r.normal(0, .030)]; a = r.normal(0, .55); down = np.array([.28 + .25 * r.random(), math.sin(a), -math.cos(a)]); down /= np.linalg.norm(down); nrm = np.array([1., r.normal(0, .35), r.uniform(.1, .7)]); side = np.cross(nrm, down); side /= np.linalg.norm(side); nrm = np.cross(down, side)
                V = c + size * (HEART[:, :1] * down + HEART[:, 1:] * side * .95 + (np.abs(HEART[:, 1:]) * .32 - .10 * HEART[:, :1] ** 2) * nrm); u = r.random(); col = np.array((.30, .20, .055)) if u < .05 else np.array((.24, .22, .045)) if u < .14 else g0 * r.uniform(.60, 1.5) + np.array((.035, .03, 0)) * r.random() ** 2; LV.append(V); LO.append(X[i]); LC.append(np.repeat(col[None], 9, 0) * np.r_[np.ones(8), 1.25][:, None]); LB.append(c)
    SV, SO, LV, LO, LC, LB = (np.array(q, float) for q in (SV, SO, LV, LO, LC, LB)); so, lo = F0.owner(SO), F0.owner(LO); k = so < 9999; SV, so = SV[k], so[k]; k = lo < 9999; LV, LC, LB, lo = LV[k], LC[k], LB[k], lo[k]
    from film_wall_q import quat
    def at(V, own, f_):
        u = TT[int(np.clip(f_, 0, 110))]; out = V + 0.; k = np.flatnonzero(own >= 0); R_ = quat(u[own[k], 3:].astype(float)); c = F0.c[F0.n + own[k]]; out[k] = np.einsum('nij,nmj->nmi', R_, V[k] - c[:, None]) + u[own[k], None, :3]; out[..., 0] += xw; return out
    def leaves(f_):
        V = LV + 0.; p = shake(0 * LB[:, 0], LB[:, 1], f_, blows); q = np.linalg.norm(V - LB[:, None], axis=2); near = np.exp(-LB[:, 2] / 4.); V[..., 0] += np.abs(p[0] * near)[:, None] * q * .9; V[..., 1] += (p[1] * near)[:, None] * q * .9; return at(V, lo, f_).reshape(-1, 3)
    ns, nl = len(SV), len(LV); SF = np.concatenate([np.array(t) + 6 * np.arange(ns)[:, None] for t in ((0, 1, 4, 3), (1, 2, 5, 4))]); bark = np.repeat(np.array([(.190, .135, .075)]) * np.random.default_rng(9).uniform(.7, 1.3, ns)[:, None], 6, 0)
    o = flat_mesh('vine', at(SV, so, f).reshape(-1, 3), SF, mat, {}, dict(c=bark)); Mover(o).to(at(SV, so, f).reshape(-1, 3), at(SV, so, f + 1).reshape(-1, 3))
    a = leaves(f); o = flat_mesh('vineleaves', a, np.concatenate([np.array(t) + 9 * np.arange(nl)[:, None] for t in HF]), mat, {}, dict(c=LC.reshape(-1, 3)), smooth=False); Mover(o).to(a, leaves(f + 1))
    r = np.random.default_rng(84)      # fig shoots in joints of stones that stay
    for y_, z_, size in ((-5.9, 2.9, 1.2), (-4.9, 4.6, .9), (4.75, 3.4, 1.15), (6.3, 5.0, 1.0), (-6.5, 1.1, .8)):
        i = int(np.argmin(np.abs(ST['in_c'][:, 1] - y_) + np.abs(ST['in_c'][:, 2] + np.abs(ST['in_V'][:, :, 2]).max(1) - z_) + 9 * (np.abs(ST['in_c'][:, 1]) < 3.7) + 9 * (ST['in_c'][:, 0] < -.9))); zj = float(ST['in_c'][i, 2] + np.abs(ST['in_V'][i, :, 2]).max()); P, Q, C = joint_plant(r, (xw + float(F0.x(y_, zj)) - .01, y_, zj), size); flat_mesh('fig', P, Q, mat, {}, dict(c=C), smooth=False)
    print('vine: stems', ns, 'leaves', nl, 'on falling stones', int((lo >= 0).sum()), flush=True)
