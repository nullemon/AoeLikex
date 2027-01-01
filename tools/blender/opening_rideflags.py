"""The two sun flags of the gallop (riders 3 and 7) as real cloth on their true, leaning poles. Cloth, painting and building come from tools/film/introflag (class Show of drawflag.py); here they are kept small and can be put into any scene with the riders of opening_film.draw_horses.

    python3 tools/blender/opening_rideflags.py keep <folder with flag3.npz, flag7.npz, redflag.png, redflag_a.png of introflag>      -> tools/film/rideflags.npz, rideflag.png, rideflag_a.png
    import opening_rideflags as RF; A = RF.both(riders)      call before the riders are given to Blender; then x.to(k) for x in A before every picture, k from 0 at the start of the gallop
"""
import os, sys
import numpy as np
if __name__ == '__main__': ARGS = sys.argv[1:]; sys.argv = ['x']
import opening_film as OF, opening_cloth as OC
NU, NV, TOPGAP = 67, 45, .06; DOWN = {3: .66, 7: .25}; SPEED = {3: 8.06, 7: 8.04}; SIZE = {3: (1.64, 1.06), 7: (2.20, 1.34)}; FILM = OF.MOVES      # numbers of introflag/bake.py


def keep(src):
    """Cloth to a fifth of a millimetre; in the painting large dark patches are evened out, threads and seams stay."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter as gf
    Z = {i: np.load(os.path.join(src, 'flag%d.npz' % i)) for i in (3, 7)}; OF.pack('rideflags', {**{'P%d' % i: z['P'] for i, z in Z.items()}, **{k + str(i): z[k] for i, z in Z.items() for k in ('uv', 'rest')}})
    a = np.asarray(Image.open(os.path.join(src, 'redflag.png'))).astype(float); rgb = a[..., :3]; lum = rgb.mean(-1); gold = rgb[..., 1] > .48 * rgb[..., 0]; edge = np.arange(a.shape[1]) < a.shape[1] * .055; even = np.ones(lum.shape)
    for m in (gold & ~edge, ~gold & ~edge): mean = np.median(lum[m]); w = gf(m.astype(float), 55) + 1e-3; low = gf(lum * m, 55) / w; even[m] = np.clip(mean / np.maximum(low[m], 1), .6, 2.4) ** .85
    even = gf(even, 2.); a[..., :3] = np.clip(rgb * even[..., None], 0, 255); Image.fromarray(a.round().astype(np.uint8), 'RGBA').save(os.path.join(FILM, 'rideflag.png'), optimize=True); Image.open(os.path.join(src, 'redflag_a.png')).save(os.path.join(FILM, 'rideflag_a.png'), optimize=True)


class Show:
    def __init__(s, i, r, Z, M, wood, brass):
        s.r, s.i = r, i; s.P = Z['P%d' % i].astype(float); s.full = r.pole; s.L = r.pole - DOWN[i]; a, b = (NU - 1) * 3 + 1, (NV - 1) * 3 + 1; fine = lambda q: OC.finer(np.asarray(q, float), NU, NV, 3).reshape(-1, 3); uv = fine(np.c_[Z['uv%d' % i], 0 * Z['uv%d' % i][:, :1]]); met = fine(Z['rest%d' % i])[:, [0, 2, 1]]
        s.cloth = OF.Mover(OF.flat_mesh('sunflag', s.sheet(0), OC.grid_faces(a, b), M, dict(at=np.c_[uv[:, 0], 1 - uv[:, 1], 0 * uv[:, 0]], metre=met)))
        n, k = 120, 20; H = SIZE[i][1]; z = np.linspace(-TOPGAP + .012, -TOPGAP - H * .992 - .012, n); w = np.arange(k + 1) * 2 * np.pi / k; ties = np.linspace(z[0] - .03, z[-1] + .03, 6); near = np.exp(-((z[:, None] - ties) / .03) ** 2).max(1); rr = (.0235 - .004 * near)[:, None] + .0015 * np.sin(w * 5 + z[:, None] * 11) * (1 - near)[:, None]; V = np.stack([rr * np.cos(w), rr * np.sin(w), np.broadcast_to(z[:, None], rr.shape)], -1).reshape(-1, 3); v = np.broadcast_to(((-TOPGAP - z) / H)[:, None], rr.shape).ravel(); u = np.broadcast_to(.006 + .012 * np.abs(np.sin(w)), rr.shape).ravel()
        s.st = [OF.flat_mesh('sleeve', V, OC.grid_faces(n, k + 1), M, dict(at=np.c_[u, 1 - np.clip(v, 0, 1), 0 * u], metre=np.c_[np.broadcast_to(w * .02, rr.shape).ravel(), V[:, 2], 0 * u]))]
        z = np.linspace(-.9 - s.L, .01, 90); P, F, _ = OF.pipe(np.c_[0 * z, 0 * z, z], np.interp(z + s.L, np.linspace(-.9, s.full, 24), np.linspace(.020, .014, 24)), 16); s.st.append(OF.flat_mesh('flagpole', P, F, wood, dict(rest=P)))      # one pole from butt to top: nothing is joined, nothing can break
        h = np.array((0, .02, .035, .05, .075, .10, .125, .14, .155, .19, .25, .32, .40, .45)) * .38; q = np.array((.030, .034, .027, .030, .052, .058, .048, .026, .020, .040, .052, .036, .014, .002)) * .50; P, F, _ = OF.pipe(np.c_[0 * h, 0 * h, h], q, 20); s.st.append(OF.flat_mesh('flagknob', P, F, brass, dict(rest=P)))
    def sheet(s, k): return OC.finer(s.P[k + 1], NU, NV, 3).reshape(-1, 3) + [SPEED[s.i] * k / OF.FPS, 0, 0]
    def to(s, k): s.cloth.to(s.sheet(k), s.sheet(k + 1)); T = np.eye(4); T[2, 3] = s.L; [OF.rail(o, [s.r.places(j)[2]['spear'] @ T for j in (k, k + 1)]) for o in s.st]


def both(riders):
    """Takes the old poles of riders 3 and 7 away and gives the new flags."""
    Z = OF.unpack('rideflags'); M = OF.flag_mat(os.path.join(FILM, 'rideflag.png')); T = M.node_tree; im = next(n for n in T.nodes if n.type == 'TEX_IMAGE' and n.image.name.startswith('rideflag.png')); to = [l.to_socket for l in im.outputs[0].links]; mx = T.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.95, .85, .8, 1); T.links.new(im.outputs[0], mx.inputs[6]); [T.links.new(mx.outputs[2], q) for q in to]; wood = OF.plain('flagwood', '#5a2a1c', .6, .002, 60)
    N = OF.Mat('flagbrass'); q = N.attr('rest'); g = N.noise(q, 34., 5, .65); N.set(Base_Color=N.mix(N.map(g, .42, .66), '#c79a45', '#6b4a1e'), Metallic=.9, Roughness=N.map(g, .35, .7, .3, .55)); return [Show(i, riders[i], Z, M, wood, N.m) for i in (3, 7)]


if __name__ == '__main__': keep(ARGS[1])
