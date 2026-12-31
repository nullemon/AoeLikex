"""The young rider's brown horse, whole: the galloping body of tools/blender/opening_horse.py and the fine head of scene 2 melted into one skin, with a coat of short hairs, mane, tail and tack.
    python horse5.py [fineness]      once, about three minutes: HERO_TMP/horse5.npz  (needs HERO_TMP/horse.blend: `python horse_full.py .0019` of scene 2)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
sys.path.insert(0, ST.S2)
import time, scipy.spatial as sp
import horse as H2, common
from opening_elephant import smin, trilinear, speck, Skin
KH = 1.5                                            # size of the head of scene 2 in the measure of this horse
HM = np.eye(4); HM[:3, :3] = np.stack([V3(.6, 0, -.8), V3(.8, 0, .6), V3(0, 1, 0)], 1) @ np.stack([H2.U, H2.F, H2.X], 1).T * (KH / H2.K); HM[:3, 3] = (1.004, 0, 1.861)      # from the head's own place to its place on this horse at rest
CAST = os.path.join(common.TMP, 'cast'); os.makedirs(CAST, exist_ok=True)
sm = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


def field(ax):
    P = np.meshgrid(*ax, indexing='ij', sparse=True); D = HO.fields(P, ax); b = smin(smin(D['ribs'], D['neck1'], .07), D['neck2'], .05); b = smin(b, D['arm'], .040)
    if ax[0][-1] > .84:
        X, Y, Z = np.broadcast_arrays(*P); s = ((X - 1.004) * .6 - (Z - 1.861) * .8) / KH; f = ((X - 1.004) * .8 + (Z - 1.861) * .6) / KH; h = np.full(X.shape, .3, np.float32); i = (s > -.13) & (s < .47) & (np.abs(f) < .20); h[i] = H2.head(np.stack([s[i], f[i], np.abs(Y[i])/KH], -1).astype('f')) * KH; b = smin(b, h, .035)
    return np.maximum(b, -P[2]).astype(np.float32)


def build(cell):
    import bpy; bpy.utils.expose_bundled_modules(); import openvdb as vdb
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time(); lo, hi = V3(-.90, 0, -.02), V3(1.44, .37, 2.0); n = np.ceil((hi - lo) / cell).astype(int); ax = [lo[i] + cell * np.arange(n[i]) for i in range(3)]; ax = [a.astype(np.float32) for a in ax]; D = np.zeros((n[0], 2 * n[1] - 1, n[2]), np.float32); c = n[1] - 1; bw = cell * 4
    def part(i): a, b = max(0, i - 2), min(n[0], i + 26); q = np.clip(field([ax[0][a:b], ax[1], ax[2]]), -bw, bw)[i - a:min(n[0], i + 24) - a]; D[i:i + 24, c:] = q; D[i:i + 24, :c] = q[:, :0:-1]
    with ThreadPoolExecutor(int(os.environ.get('HERO_THREADS', 4))) as p: list(p.map(part, range(0, n[0], 24)))
    g = vdb.FloatGrid(bw); g.copyFromArray(D); V, Q = g.convertToQuads(0.); V = np.array(V) * cell + [lo[0], -c * cell, lo[2]]; Q = np.array(Q)[:, ::-1]; del D; print('skin', len(V), round(time.time() - t0), flush=True)
    from scipy import sparse, ndimage
    k = len(V); e = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); M = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (k, k)).tocsr(); M = M + M.T; nc, lab = sparse.csgraph.connected_components(M); keep = lab == np.bincount(lab).argmax(); re = np.cumsum(keep) - 1; Q = re[Q[keep[Q[:, 0]]]]; V = V[keep]; k = len(V); print('pieces', nc, flush=True)
    e = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); M = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (k, k)).tocsr(); M = M + M.T; M = sparse.diags(1 / np.asarray(M.sum(1)).ravel()) @ M
    for _ in range(2): V = V + .5 * (M @ V - V)
    N = normals(V, Q); S = HO.shape(.010, CAST); d, i = sp.cKDTree(S['V'] + S['N'] * .02).query(V + N * .02, k=4); w = 1 / (d + 1e-3); w /= w.sum(1, keepdims=True); W = np.zeros((k, S['W'].shape[1]), np.float32)
    for j in range(4): W += w[:, j, None].astype(np.float32) * S['W'][i[:, j]]
    s = ((V[:, 0] - 1.004) * .6 - (V[:, 2] - 1.861) * .8) / KH; f = ((V[:, 0] - 1.004) * .8 + (V[:, 2] - 1.861) * .6) / KH; hd = sm(s, .0, .07) * sm(f, -.175, -.105) * sm(V[:, 0], .93, 1.01); jh = HO.J.index('head'); W *= (1 - hd)[:, None]; W[:, jh] += hd      # the whole face hangs on one bone
    np.savez(common.TMP + 'horse5.npz', V=V.astype('f'), Q=Q.astype('i'), N=N.astype('f'), W=W.astype('f'), near=i[:, :3].astype('i'), nw=(w[:, :3] / w[:, :3].sum(1, keepdims=True)).astype('f'), s=s.astype('f'), f=f.astype('f'), hd=hd.astype('f')); print('kept', round(time.time() - t0))


def normals(V, Q):
    n = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); N = np.stack([sum(np.bincount(Q[:, k], n[:, c], len(V)) for k in range(4)) for c in range(3)], 1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def hide():
    """scene 2's hide, laid on the skin at rest so that nothing swims when he gallops"""
    import bpy; from skin import NT
    N = NT(bpy.data.materials.new('hide5')); g = N.attr('tone').outputs['Fac']; w = N.attr('white').outputs['Fac']; P = N.attr('rest').outputs['Vector']; n = N.noise(P, 5, 6, .6); n2 = N.noise(P, 620, 3, .6); n3 = N.noise(P, 180, 5, .65); wet = N.attr('wet').outputs['Fac']
    st = N.noise(N.add('ShaderNodeVectorMath', {0: P, 1: N.scale(N.add('ShaderNodeTexNoise', {'Vector': P, 'Scale': 4., 'Detail': 2}).outputs[1], (.05, .05, .05))}, operation='ADD').outputs[0], 1, 2); s2 = N.noise(N.scale(P, (55, 420, 190)), 1, 4, .7); s3 = N.noise(N.scale(P, (16, 95, 48)), 1, 3, .6)      # the lie of the hair: long streaks
    c = N.mix(N.rng(n, .35, .65), (.062, .024, .011), (.118, .047, .020)); c = N.mix(N.rng(s3, .40, .66, 0, .55), c, (.165, .072, .032)); c = N.mix(N.rng(s2, .46, .70, 0, .55), c, (.030, .012, .007)); c = N.mix(g, c, (.014, .011, .010)); c = N.mix(w, c, (.55, .50, .44)); c = N.mix(N.math('MULTIPLY', N.rng(n3, .45, .7), .25), c, N.mix(.5, c, (.20, .15, .10))); c = N.mix(N.math('MULTIPLY', wet, .5), c, (.022, .010, .006))
    h = N.math('ADD', N.math('MULTIPLY', s2, .75), N.math('MULTIPLY', n3, .35)); N.out(N.add('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': N.math('SUBTRACT', N.math('ADD', .50, N.math('MULTIPLY', s2, .22)), N.math('MULTIPLY', wet, .17)), 'Normal': N.bump(h, .0016, .8), 'Sheen Weight': .10, 'Specular IOR Level': .38})); return N.m


class Horse:
    """In the scene: to(t) sets the picture; R is the rider of opening_army.py whose mane, tail, saddle and girths are used."""
    def __init__(s, R, M, OF, strands=1., seed=5):
        import bpy, hair
        s.OF = OF; s.R = R; s.D = D = dict(np.load(common.TMP + 'horse5.npz')); V, Q, N = D['V'], D['Q'], D['N']; s.co = HO.Body(R.S); s.sk = Skin(V, D['W']); rng = np.random.default_rng(seed); x, y, z = V.T; ay = np.abs(y); sn, f = D['s'], D['f']
        def tone(x, y, z, sn, f, hd):
            e = np.sqrt(((sn - H2.EYE['s']) / .030) ** 2 + ((f - H2.EYE['f']) / .022) ** 2); face = np.clip(sm(sn, .27, .375) + .85 * (1 - sm(e, .55, 1.25)) * (np.abs(y) > .045), 0, 1) * hd
            return np.clip(np.maximum(face, 1 - sm(z + .05 * np.sin(x * 31 + y * 17), .38, .72)), 0, 1)
        def white(x, y, z, sn, f, hd): return (1 - sm(np.sqrt((y / KH / .019) ** 2 + ((sn - .130 + .004 * np.sin(sn * 420 + 3 * np.sin(f * 300))) / .036) ** 2), .75, 1.)) * (f > .03) * hd + (1 - sm(z + .02 * np.sin(x * 60 + y * 90), .20, .25)) * (x < 0) * (y > 0)
        wet = np.exp(-((z - 1.10) / .16) ** 2) * sm(x, .30, .55) * (1 - sm(x, .75, .95)) * .8 + np.exp(-((x - .72) / .10) ** 2) * sm(z, 1.2, 1.35) * .5; hoof = z < .078; me_attr = dict(rest=V, tone=np.maximum(tone(x, y, z, sn, f, D['hd']), hoof), white=white(x, y, z, sn, f, D['hd']) * ~hoof, wet=wet)
        s.o = OF.flat_mesh('horse5', V, Q, hide(), me_attr); s.m = OF.Mover(s.o)
        # ---- coat
        n = int(float(os.environ.get('FUR', 420000)) * strands); T = np.r_[Q[:, :3], Q[:, [0, 2, 3]]]; er = np.hypot(sn - H2.EYE['s'], f - H2.EYE['f']); mask = np.where(D['hd'] > .5, (er > .0125) * np.where(sn > .35, .35, 1.) * 1.5, 1.) * (z > .085) * np.where(z < .5, .7, 1.) * np.where((x > -.24) & (x < .27) & (z > 1.06), .05, 1.) * np.where(y < 0, 1.5, .5)
        ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) * mask[T].mean(1); i = rng.choice(len(T), n, p=ar / ar.sum()); u = rng.random((n, 2)); q = u.sum(1) > 1; u[q] = 1 - u[q]; b = np.c_[1 - u.sum(1), u].astype('f'); s.t, s.b = T[i], b; g = lambda A: (A[s.t] * (b if A.ndim == 1 else b[..., None])).sum(1); r = g(V); nn = unit(g(N)); rx, ry, rz = r.T; rs, rf, rh = g(sn), g(f), g(D['hd'])
        leg = 1 - sm(rz, .75, 1.05); body = np.tile(V3(-.80, 0, -.60), (n, 1)); body[rx > .55] = V3(-.62, 0, -.78); fl = body * (1 - leg)[:, None] + V3(-.12, 0, -1) * leg[:, None]; k = (rh > .5)[:, None]; fl = np.where(k, V3(.6, 0, -.8) + np.c_[0 * rs, np.sign(ry) * .35 * sm(rs, .0, .10) * (1 - sm(rs, .16, .30)), 0 * rs], fl); fl = fl + .20 * np.c_[np.sin(ry * 21 + rz * 9), np.sin(rz * 13 + rx * 17), np.cos(rx * 15)]; fl = unit(fl - nn * (fl * nn).sum(1)[:, None]); ln = np.where(rh > .5, np.interp(rs, [-.05, .05, .25, .36, .40], [.0095, .0075, .0055, .0028, .0018]), .0092) * rng.uniform(.65, 1.25, n); P = hair.grow(r, nn, fl, ln, rng, 4, .22, .05); s.F0 = s.frame(V); s.off = np.einsum('nji,nkj->nki', s.F0, P - r[:, None]).astype('f')
        to = tone(rx, ry, rz, rs, rf, rh); wh = white(rx, ry, rz, rs, rf, rh) > rng.uniform(.3, .8, n); dk = ~wh & (rng.random(n) < to); mid = ~wh & ~dk & (rng.random(n) < .30); rad = rng.uniform(.000055, .000095, n) * np.sqrt(9e5 / max(n, 4e4)); s.fur = []
        for nm, sel, a in (('b', ~(wh | dk | mid), (.74, .70, .34, .12)), ('m', mid, (.86, .66, .34, .12)), ('d', dk, (.975, .4, .34, .05)), ('w', wh, (.05, .2, .35, .1))): j = np.flatnonzero(sel); len(j) and s.fur.append((j, Strands('fur_' + nm, P[j], rad[j], hair.hairmat('coat5_' + nm, *a), .2)))
        # ---- mane, forelock and tail: many hairs to every lock that has flown
        s.lk = []; g = np.random.RandomState(31); mt = hair.hairmat('mane5', .99, .3, .46, .04); k0 = 14; nh = 0
        for (r0, d0, L, bone, m_, hs, w) in R.locks:
            h = max(6, int((380 if bone == 'pelvis' else 330 if bone != 'head' else 420) * strands ** .7)); nh += h; s.lk.append((bone, m_, h, g.uniform(0, 6.28, h), w * (3.0 if bone == 'pelvis' else 1.15) * g.uniform(.03, 1, h) ** .7, g.uniform(.62, 1.08, h), g.uniform(-.5, .5, h), g.uniform(0, 6.28, h), g.uniform(.0, .055, h)))
        s.k0 = k0; s.mane = Strands('mane5', np.zeros((nh, k0, 3)), g.uniform(.00010, .00017, nh) / strands ** .35, mt, .35); s.neck = np.flatnonzero((R.S['V'][:, 0] > .25) & (R.S['V'][:, 0] < 1.2) & (R.S['V'][:, 2] > 1.0)); s.lift = np.concatenate([np.repeat((g.uniform(.002, .030, l[2]) if l[0] != 'pelvis' else np.full(l[2], -9.))[:, None], k0, 1) for l in s.lk]) * np.linspace(.2, 1, k0) ** .6
        # ---- head: ears, eyes, bridle of scene 2
        from mathutils import Matrix
        with bpy.data.libraries.load(common.TMP + 'horse.blend') as (a, b_): b_.collections = ['horse']
        s.head = []; s.ears = []
        for o in list(b_.collections[0].objects):
            nm = o.name.split('.')[0]
            if nm == 'horse' or nm.startswith(('mane', 'rein', 'fur_', 'feelers', 'throat')): bpy.data.objects.remove(o); continue
            bpy.context.scene.collection.objects.link(o); s.head.append((o, HM @ np.array(o.matrix_basis), (1 if nm in ('ear1', 'earfur0') else -1) if nm.startswith('ear') else 0))
        for m in bpy.data.materials:
            if m.name.startswith('horse_eye'): b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .12; b.inputs['Roughness'].default_value = .3      # else the sky lies white on it
        s.ring = [HM @ np.append(H2.hp(.340, -.024, sd * .0) + np.array([sd * .062, 0, 0]), 1) for sd in (1, -1)]
        # ---- saddle, cloth, girths, breast strap: parts that hang on the skin
        s.tack = []
        for p, k in zip(R.p, R.sk):
            if p['name'] in ('saddlecloth', 'saddle', 'girth', 'collar') or (p['name'] == 'tassel' and p['rest'][:, 0].mean() < .9): s.tack.append((k, OF.Mover(OF.flat_mesh('t_' + p['name'], p['rest'], p['F'], M[p['mat']], dict(rest=p['rest']), dict(c=p['col'])))))
        f0 = R.HO and None; le = __import__('gun').leather('rein5', (.135, .022, .013)); s.reins = [None, None]; s.le = le
        s.iron = [(sd, OF.Mover(OF.flat_mesh('iron', q[0], q[1], M[m_], dict(rest=q[0]), dict(c=np.repeat([[.10, .08, .06]], len(q[0]), 0))))) for sd in (1, -1) for q, m_ in R.iron]; s.lea = []

    def frame(s, V):
        a, b, c = V[s.t[:, 0]], V[s.t[:, 1]], V[s.t[:, 2]]; n = unit(np.cross(b - a, c - a)); x = unit(b - a); return np.stack([x, np.cross(n, x), n], 2).astype('f')      # columns
    def skin(s, B):
        Ms = [B[j] for j in HO.J]; P = s.sk(Ms); C = s.co(Ms); i, w = s.D['near'], s.D['nw']; return P + sum(s.co.d[i[:, k]] * w[:, k, None] for k in range(3)), C
    def coat(s, V): r = (V[s.t] * s.b[..., None]).sum(1); return r[:, None] + np.einsum('nij,nkj->nki', s.frame(V), s.off)
    def locks(s, k, B, C, x):
        out = []; q = np.linspace(0, 1, s.k0); H = s.R.hair[k]; ex, ey = B['loin'][:3, 0], B['loin'][:3, 1]
        for c, (bone, m_, h, a, w, ln, tw, ph, fr) in zip(H, s.lk):
            c = np.asarray(c, float) - [x, 0, 0]; e = w * (.30 + 1.3 * np.sin(np.minimum(q[:, None] * 2., 1.9)) * (1 + .5 * tw * q[:, None])) * (1 - .35 * q[:, None] ** 3); u = q[:, None] * ln; g = np.linspace(0, 1, m_); P = np.stack([np.interp(u, g, c[:, i]) for i in range(3)], -1); an = a + 2.2 * tw * q[:, None]; P = P + (np.cos(an) * e)[..., None] * ex - (q[:, None, None] ** 2 * V3(0, 0, .16) if bone == 'pelvis' else 0) + (np.sin(an) * e)[..., None] * ey + (fr * w * np.sin(q[:, None] * 9 + ph))[..., None] * V3(.4, .6, .7) * 8 * .5; out.append(P.transpose(1, 0, 2))
        P = np.concatenate(out); up = np.flatnonzero(s.lift[:, -1] > -1); Vn = C[s.neck]; Nn = normals(C, s.R.S['faces'])[s.neck]; W = P[up].reshape(-1, 3); d, i = sp.cKDTree(Vn).query(W, k=4, workers=-1); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); n = unit((Nn[i] * w[..., None]).sum(1)); h = (((W[:, None] - Vn[i]) * n[:, None]).sum(2) * w).sum(1); W = W + (np.clip(s.lift[up].ravel() - h, 0, .2) * (d[:, 0] < .12))[:, None] * n; P[up] = W.reshape(len(up), s.k0, 3); return P

    def to(s, t, k, dt=1 / 24):
        """t: seconds of the scene; k: its number in the kept hair. The horse stays on the spot: the scene moves the empty."""
        O = s.OF; A = [horse(t), horse(t + dt)]; S = [s.skin(B) for B in A]; s.B = A; v = S[0][0]; s.m.to(v, S[1][0]); a, b = s.coat(v), s.coat(S[1][0])
        for j, c in s.fur: c.to(a[j], b[j], dt)
        s.mane.to(s.locks(k, A[0], S[0][1], GAIT.v * t), s.locks(k + 1, A[1], S[1][1], GAIT.v * (t + dt)), dt)
        for o, X, e in s.head:
            r = [np.eye(4)] * 2
            if e:      # the ears lie a little back and play with the stride
                b0 = V3(*H2.hp(.012, .052, e * .030)); ax = unit(H2.F * .55 - H2.U * .83); r = []
                for q in (t, t + dt): c = .30 + .10 * math.sin(2 * math.pi * q / .5 + e) + .16 * math.sin(1.7 * q + 2 * e); r.append(move(b0) @ rot('x', -22 * c) @ turn(ax, e * 46 * c) @ move(-b0))
            O.rail(o, [B['head'] @ HM @ m @ np.linalg.inv(HM) @ X for B, m in zip(A, r)])
        Ms = [[B[j] for j in HO.J] for B in A]; [m.to(k_(Ms[0]), k_(Ms[1])) for k_, m in s.tack]; s.C = [q[1] for q in S]; return A


def turn(ax, deg): a = R(deg); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; return M


class Strands:
    """Hair whose points are given anew for every picture; the shutter sees them move."""
    def __init__(s, name, P, r, mat, taper): import hair; s.o = hair.curves(name, np.asarray(P), r, mat, taper); s.v = s.o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
    def to(s, a, b, dt): d = s.o.data; d.attributes['position'].data.foreach_set('vector', np.asarray(a, 'f').ravel()); d.attributes['velocity'].data.foreach_set('vector', np.asarray((b - a) / dt, 'f').ravel()); d.update_tag()
if __name__ == '__main__': build(float(sys.argv[1]) if len(sys.argv) > 1 else .0036)
