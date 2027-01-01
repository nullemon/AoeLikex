"""The head of the opening elephant with one broad forehead instead of two domes with a cleft between them.

    from opening_head import forehead, everywhere
    b = Bull(...); forehead(b)          one animal: call it after the Bull is made and before it is dressed or given to Blender (Tusker, FarBull)
    everywhere()                        every Bull made after this in this run, near or far, gets the new forehead; scripts that do not call it stay as they were

Movement (bones, ears, tail, cloth) is not touched, so the kept movements of tools/film fit as before.
"""
import numpy as np
from opening_elephant import V3


def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def again(b, U, near):
    """New points for the hide; the directions of the skin are worked out anew where something has moved."""
    S = b.S; F = np.asarray(S['faces']); N0 = np.asarray(S['N']); e = np.cross(U[F[:, 2]] - U[F[:, 0]], U[F[:, 3]] - U[F[:, 1]]); Q = np.zeros_like(U); [np.add.at(Q, F[:, k], e) for k in range(4)]; Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-12
    Q *= np.sign((Q * N0).sum()); S['V'] = U.astype(np.float32); S['N'] = np.where(near[:, None], Q, N0).astype(np.float32); b.skin = type(b.skin)(S['V'], S['W'])


def forehead(b, rounds=None):
    """One broad calm forehead instead of two balls with a cleft between them. Seen from the middle of the skull, the distance of the skin is replaced by the nearest simple curved surface, which can hold no cleft; below the brow the old face goes on."""
    S = b.S; E_ = np.asarray(S['faces'])[::50]; edge = np.linalg.norm(np.asarray(S['V'])[E_[:, 0]] - np.asarray(S['V'])[E_[:, 1]], axis=1).mean(); rounds = rounds or max(2, round(25 * (.0107 / edge) ** 2))      # a coarse net is smoothed as widely as a fine one
    b.S = S = {k: S[k] for k in (S.files if hasattr(S, 'files') else S)}; U = np.array(S['V'], float); hd = np.asarray(S['head'], float) * (1 - np.clip(np.asarray(S['trunk'], float), 0, 1)); c = V3(1.70, 0, 2.42); D = U - c; r = np.linalg.norm(D, axis=1); u = D / r[:, None]; on = (hd > .6) & (U[:, 2] > 2.44) & (np.abs(u[:, 1]) < .97)
    basis = lambda u: np.stack([np.ones(len(u)), u[:, 0], u[:, 2], u[:, 1] ** 2, u[:, 0] * u[:, 2], u[:, 2] ** 2, u[:, 0] * u[:, 1] ** 2], 1); k = np.linalg.lstsq(basis(u[on]), r[on], rcond=None)[0]; new = basis(u) @ k; w = np.clip(hd * 1.5, 0, 1) * sm(2.44, 2.66, U[:, 2]); g = lambda q, m, s_: np.exp(-((q - m) / s_) ** 2)
    top = np.clip(u[:, 2], 0, 1); side = np.abs(u[:, 1]); new = new - .068 * top ** 5 + .030 * g(side, .66, .20) * g(u[:, 2], .68, .22)          # flat and broad on top, with full corners, not an egg
    U = c + u * (r + (new - r) * w)[:, None]; x, y, z = U.T; a = np.abs(y)
    # the forehead runs down into the trunk in one line: the old dent between the eyes is filled
    from scipy.interpolate import LinearNDInterpolator
    tr = np.clip(np.asarray(S['trunk'], float), 0, 1); near = np.clip((hd + tr) * sm(2.2, 2.3, z), 0, 1); f = (x > 1.80) & (z > 2.10) & (z < 2.96) & (np.asarray(S['N'])[:, 0] > .15) & ((hd > .3) | (tr > .3)); face = LinearNDInterpolator(np.c_[y, z][f], x[f]); lo, hi = 2.26, 2.80; i = np.flatnonzero((x > 1.60) & (near > .2) & (z > lo) & (z < hi) & (a < .26)); q = (z[i] - lo) / (hi - lo); x0, x1 = face(y[i], 0 * i + lo), face(y[i], 0 * i + hi); line = x0 + (x1 - x0) * q + .022 * np.sin(np.pi * q); gap = np.nan_to_num(line - x[i]); x[i] += np.clip(gap, 0, .40) * sm(.24, .15, a[i])
    U = np.stack([x, y, z], 1); s_ = np.sign(y)
    U[:, 1] -= s_ * hd * .038 * g(z, 2.64, .085) * g(x, 1.80, .13) * sm(.14, .24, a)          # hollow temples
    U[:, 1] += s_ * hd * .018 * g(z, 2.505, .038) * g(x, 1.90, .11) * sm(.14, .22, a); U[:, 0] += hd * .020 * g(z, 2.51, .042) * g(a, .215, .06) * sm(1.8, 1.9, x)          # the brow over the eye
    F = np.asarray(S['faces']); from scipy.sparse import coo_matrix, diags
    ii, jj = np.r_[F[:, 0], F[:, 1], F[:, 2], F[:, 3]], np.r_[F[:, 1], F[:, 2], F[:, 3], F[:, 0]]; A = coo_matrix((np.ones(2 * len(ii)), (np.r_[ii, jj], np.r_[jj, ii])), (len(U),) * 2).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; k = near * np.maximum(sm(2.52, 2.62, z), sm(.20, .14, a) * sm(2.36, 2.46, z))
    for _ in range(rounds): U += .5 * k[:, None] * (A @ U - U)
    again(b, U, (hd > 0) | (near > 0)); print('forehead: middle %.3f, beside it %.3f' % tuple(U[(hd > .5) & (np.abs(np.abs(U[:, 1]) - y_) < .02), 2].max() for y_ in (0, .165)))


def everywhere():
    import opening_elephant as OE, sys
    if getattr(OE.Bull, 'broad', False): return
    class Bull(OE.Bull):
        broad = True
        def __init__(s, *a, **k): super().__init__(*a, **k); forehead(s)
    OE.Bull = Bull
    for m in ('opening_film', 'opening_land'):
        if m in sys.modules and hasattr(sys.modules[m], 'Bull'): sys.modules[m].Bull = Bull
