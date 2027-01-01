"""Draws the pictures of the fall with the game's own light, camera and grain.   FALL3=folder python draw.py 0,8,16 (or 0-155/4+1: every fourth from the second)
Each picture: f000.npz with colour, outline, shadow and how near to us each point lies (for who stands before and who behind)."""
import time; from parts import *
from scipy.ndimage import median_filter
import kit
from PIL import Image
import sim as SI
L, RR, U, D = 300, 330, 232, 190; core.SS = int(os.environ.get('SS', 3)); W, H, AX, AY = (L + RR) * 2, (U + D) * 2, L * 2, U * 2      # a piece of the land round the gate, in points of the sheet; the middle of the gate is at AX, AY


def merged(bodies, loose):
    """One mesh for each material; the grain of a stone stays with the stone."""
    by = {}
    for p in [p for b in bodies for p in b] + loose: by.setdefault(p.mat.name, []).append(p)
    out = []
    for n, L_ in by.items():
        mt = L_[0].mat; me = bpy.data.meshes.new('m'); V, F, sm, rest, col, k = [], [], [], [], [], 0
        for p in L_: p.at = (k, k + len(p.v)); V.append(p.v); rest.append(p.loc); col.append(p.col if p.col is not None else np.ones_like(p.v)); F += [tuple(i + k for i in q) for q in p.f]; sm += [p.smooth] * len(p.f); k += len(p.v)
        me.from_pydata(np.concatenate(V).tolist(), [], F); me.polygons.foreach_set('use_smooth', sm); me.materials.append(mt); a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(rest).astype(np.float32).ravel()); c = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.concatenate(col), np.ones(k)].astype(np.float32).ravel())
        me.update(); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); out.append((o, L_, np.concatenate(V).astype(np.float32)))
        N, K_ = mt.node_tree.nodes, mt.node_tree.links
        for t in [t for t in N if t.type == 'TEX_COORD']:
            a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rest'
            for l in list(t.outputs['Object'].links): K_.new(a.outputs['Vector'], l.to_socket)
    return out


def quat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def heart_goes(p):
    x, _, z = p.mid(); return SI.T_LEAN + .47 + .16 * (2.6 - z) / 2 if x > 1 else .50 + .22 * max(0, 2.5 - z) if x < -1 else .33 if p.v[:, 0].max() > .5 and p.v[:, 0].min() < -.5 else .50


def pose(M, S, t, frame):
    seen = []
    for b_, L_, V in M:
        v = V.copy()
        for p in L_:
            a, e = p.at
            if p.body is None:
                if p.kind == 'heart':
                    if t >= heart_goes(p): v[a:e] = (0, 0, -50)
                    elif p.mid()[0] > 1: A = SI.rot(SI.AXIS, SI.lean(t)); v[a:e] = SI.HINGE + (V[a:e] - SI.HINGE) @ A.T
                continue
            n = p.body_n
            if S['gone'][n] or (p.kind in ('chip', 'splinter') and t < S['T'][n] - 1 / 60): v[a:e] = (0, 0, -50); continue
            q = S['crack'][n]; o = q[:3] * (1 - (1 - min(1, max(0, (t - q[3]) / .05))) ** 3) * (1 if t < S['T'][n] else max(0, 1 - (t - S['T'][n]) / .25))
            v[a:e] = S['pos'][frame, n] + o + (V[a:e] - S['c'][n]) @ quat(S['q'][frame, n]).T
        b_.data.vertices.foreach_set('co', v.ravel()); b_.data.update(); w = v[v[:, 2] > -9]; seen.append(w); seen.append(np.c_[w[:, :2] + w[:, 2:] * (.28, .60), 0 * w[:, 2]])
    w = np.concatenate(seen); x, y = AX + (w[:, 0] + w[:, 1]) * .70711 * core.PPU, AY - ((w[:, 1] - w[:, 0]) * .35355 + w[:, 2] * .86603) * core.PPU; r = bpy.context.scene.render; r.use_border, r.use_crop_to_border = True, False      # only where something lies is drawn
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(0, x.min() - 12) / W, min(W, x.max() + 12) / W, 1 - min(H, y.max() + 12) / H, 1 - max(0, y.min() - 12) / H


def start():
    core.rnd.seed(4); g = core.scene(W, H, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 12)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; bodies, loose = build(); bodies, _ = settle(bodies)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('x'): bpy.data.objects.remove(o)
    for n, b in enumerate(bodies):
        for p in b: p.body_n = n
    Z = np.load(OUTDIR + '/sim.npz'); S = {k: Z[k] for k in Z}; assert len(bodies) == len(S['T']), 'the pieces are not those of sim.npz'
    hi = S['pos'][..., 2].max(0) > np.maximum(S['c'][:, 2] + .55, 1.0); far = np.abs(S['pos'][-1]).max(1) > 5.5; S['gone'] = (hi | far) & (S['T'] < 1e6) & np.array([b[0].kind not in ('chip', 'splinter') for b in bodies]); print('left out', S['gone'].sum(), flush=True)
    return g, merged(bodies, loose), S


def picture(g, M, S, f):
    t = f / 60; pose(M, S, t, f); z = {}; soft = min(1, max(0, (t - .15) / .9)); own, ink = core.relief, core.INK
    def relief(w, h): r, c = own(w, h); z['d'] = r[..., 1].copy(); r[..., 0] = np.clip(r[..., 0], 0, 1) ** (1 - .42 * soft); return r, c
    core.relief, core.INK = relief, ink * (1 - .45 * soft)
    try: rgb, cov, sh = core.render_layers(g, W, H)
    finally: core.relief, core.INK = own, ink
    rgb = np.clip(rgb * (1 + np.array((.17, .155, .13)) * soft), 0, 255); rgb, s = core.crisp(rgb, cov); sh = median_filter((sh > .25).astype(np.uint8), 5); n = core.SS; up = (AY - (np.arange(H * n) + .5) / n)[:, None] / core.PPU; d = np.where(z['d'] < 900, -.7071 * up - 1.2247 * (z['d'] - 60), -99); d = d.reshape(H, n, W, n).max((1, 3)); near = np.clip(np.round((d + 8) * 12), 0, 255).astype(np.uint8)
    np.savez_compressed(OUTDIR + '/f%03d.npz' % f, rgb=np.round(rgb).astype(np.uint8), s=s, sh=sh, near=near)


if __name__ == '__main__':
    T0 = time.time(); g, M, S = start(); w = os.environ['PICS']; a = [int(x) for x in w.split(',')] if '-' not in w else None
    if a is None: r, st = w.split('/'); lo, hi = r.split('-'); k, o = st.split('+'); a = range(int(lo) + int(o), int(hi) + 1, int(k))
    for f in a:
        if os.path.exists(OUTDIR + '/f%03d.npz' % f) and not os.environ.get('ANEW'): continue
        picture(g, M, S, f); print('picture', f, round(time.time() - T0), flush=True)
    if os.path.exists(core.TMP): os.remove(core.TMP)
