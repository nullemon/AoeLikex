"""Step 3 of the fall of the great hall: draws the pieces where fall.cpp has put them, with the game's own camera, light and picture style (tools/blender/core.py).

    python draw.py <tools/blender of the game> <work folder> <out folder> 0,1,2 | 0-133 | 0-133/4     [QUICK=1: small and rough, for looking at the movement]

Writes <out>/0000.npz ...: colour, cover, shadow and distance of every point of the picture, 2 to a map pixel; finish.py makes the pictures of them."""
import sys, os
GAME, WORK, DEST, WHICH = [os.path.abspath(a) for a in sys.argv[1:4]] + [sys.argv[4]]; QUICK = bool(os.environ.get('QUICK'))
if QUICK: os.environ['DENS'] = '1'
sys.path.insert(0, GAME); sys.argv = ['x', DEST, 'fall8']
import pickle
from core import *
import core, hallcourt  # noqa: hallcourt sets what core draws with
core.INK = .34; core.SS = int(os.environ.get('SS', 1 if QUICK else 2)); SS = core.SS
D = pickle.load(open(os.path.join(WORK, 'pieces.pkl'), 'rb')); N = len(D['V']); M = np.fromfile(os.path.join(WORK, 'moves.bin'), np.float32).reshape(-1, N, 7); RG = np.random.default_rng(3)
K = []; [K.extend(range(*(lambda a, b: (int(a), int(b.split('/')[0]) + 1, int((b.split('/') + ['1'])[1])))(*w.split('-'))) if '-' in w else [int(w)]) for w in WHICH.split(',')]
LEFT, UP, RIGHT, DOWN = 260, 250, 320, 190      # map pixels round the middle of the plot
W, H, AX, AY = int((LEFT + RIGHT) * DENS), int((UP + DOWN) * DENS), int(LEFT * DENS), int(UP * DENS)
g = scene(W, H, AX, AY, 45.2548 * DENS); s = bpy.context.scene; s.cycles.samples = 2 if QUICK else int(os.environ.get('SAMPLES', 8)); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 1))
BRICK = [lin(c) for c in ('#b05a40', '#a04e38', '#bd6a4e', '#93452f', '#c07a58')]; RUBBLE = [lin(c) for c in ('#d8c0a0', '#cdb291', '#e0ccae', '#c49a7c', '#b97a5e')]; DARKC = lin('#5b4a3a')


def rest_coords(m):
    """The grain of the stone travels with the stone."""
    nt = m.node_tree
    for l in list(nt.links):
        if l.from_node.type == 'TEX_COORD': a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rest'; nt.links.new(a.outputs['Vector'], l.to_socket); nt.links.remove(l) if l.is_valid and l.from_node.type == 'TEX_COORD' else None
    return m


groups = {}
for n in range(N): groups.setdefault(D['M'][n] if D['FM'][n] is None else 'cells', []).append(n)
OBS = []; moved = np.zeros(N)
for key, ids in groups.items():
    v, f, c, own, inner = [], [], [], [], []; at = 0
    for n in ids:
        V_, F_ = D['V'][n], D['F'][n]
        if key == 'cells':      # every face has its own corners, so that the broken faces have another colour than the outside
            pal = RUBBLE if D['mid'][n][2] > 2.15 else BRICK; c0 = np.array(pal[RG.integers(len(pal))]) * RG.uniform(.9, 1.1)
            for q, fm in zip(F_, D['FM'][n]): v.append(V_[list(q)]); f.append(tuple(range(at, at + len(q)))); at += len(q); c += [c0 * (1 if fm else .92)] * len(q); inner += [fm] * len(q); own += [n] * len(q)
        else:
            v.append(V_); f += [tuple(i + at for i in q) for q in F_]; at += len(V_); own += [n] * len(V_)
            if D['C'][n] is not None: c += list(D['C'][n])
    v = np.concatenate(v); own = np.array(own); m = mat('#ffffff', .95, vcol=True, noise=.18, scale=14) if key == 'cells' else mat(*key[0]); rest_coords(m)
    o = mesh(v, f, m, cols=c if len(c) else None, smooth=False if key == 'cells' else key[1]); a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.astype(np.float32).ravel())
    OBS.append((o, v - ((D['lo'] + D['hi']) / 2)[own], own, np.array(c) if key == 'cells' else None, np.array(inner)))
CEN = (D['lo'] + D['hi']) / 2


def pose(k):
    T = M[k]; w, x, y, z = T[:, 3], T[:, 4], T[:, 5], T[:, 6]; Rm = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
    go = np.maximum(np.clip((np.linalg.norm(T[:, :3] - M[0][:, :3], axis=1) - .02) / .10, 0, 1), np.clip((k - 20) / 24, 0, 1))      # the dark behind the facing becomes brick before one sees it
    for o, d, own, c, inner in OBS:
        o.data.vertices.foreach_set('co', (np.einsum('nij,nj->ni', Rm[own], d) + T[own, :3]).astype(np.float32).ravel())
        if c is not None: q = np.where(inner[:, None] > 0, 1., go[own][:, None]); cc = np.array(DARKC) * (1 - q) + c * q; o.data.color_attributes['col'].data.foreach_set('color', np.concatenate([cc, np.ones((len(cc), 1))], 1).astype(np.float32).ravel())
        o.data.update()


import stages      # its trim(): only what is covered is drawn
stages.SS = SS; keep = {}; old = core.relief
def relief(w, h): r = old(w, h); z = r[0][..., 1]; keep['z'] = z.reshape(h, SS, w, SS).min((1, 3)).astype(np.float32); return r
core.relief = relief
for k in K:
    p = os.path.join(DEST, '%04d.npz' % k)
    if os.path.exists(p): continue
    pose(k); stages.trim(g); rgb, cov, sh = render_layers(g, W, H); np.savez_compressed(p, rgb=np.clip(rgb, 0, 255).astype(np.uint8), cov=(cov * 255).astype(np.uint8), sh=(np.clip(sh, 0, 1.5) * 150).astype(np.uint8), z=keep['z'].astype(np.float16)); print('drawn', k, flush=True)
