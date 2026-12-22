"""Builds animated unit sprites from the hand-supplied turnaround sheets in art/source/Units.

Each figure is made in Blender from its own drawing: the front view is inflated into a rounded 3D body,
the front and rear drawings are projected onto it as its texture, a skeleton is fitted, and the figure is
posed and rendered from the game camera in every direction.

    python tools/blender/art_units.py assets/sprites swordsman spearman ...   (or: all)
    PREVIEW=3 python tools/blender/art_units.py /tmp/out swordsman           (close-up check sheet)
Needs bpy, pillow, numpy and scipy.
"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT, WHAT = os.path.abspath(ARGS[0]), ARGS[1:] or ['all']
sys.argv = [sys.argv[0], OUT, '_none_']  # the shared scene code reads its output folder from argv
import render_sprites as RS
from artviews import views

SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'art', 'source', 'Units')
R = math.radians
N_WALK, N_ATK, N_DIE = RS.N_WALK, RS.N_ATK, RS.N_DIE


def Ry(deg):
    return Matrix.Rotation(R(deg), 3, 'Y')


def Rx(deg):
    return Matrix.Rotation(R(deg), 3, 'X')


def Rz(deg):
    return Matrix.Rotation(R(deg), 3, 'Z')


def fwd(deg):
    """Swing a hanging limb forward (the figure faces +X)."""
    return Ry(-deg)


# ---------------------------------------------------------------- mesh from a drawing
def inflate(mask, depth=0.8):
    """Rounded thickness for a flat silhouette. mask: cells. Returns thickness at the cell corners, in cells."""
    H, W = mask.shape
    inner = np.zeros((H + 1, W + 1), bool)
    inner[1:H, 1:W] = mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]
    idx = -np.ones((H + 1, W + 1), int)
    ys, xs = np.where(inner)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    rows, cols, vals = [np.arange(n)], [np.arange(n)], [np.full(n, 4.0)]
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        j = idx[ys + dy, xs + dx]
        ok = j >= 0
        rows.append(np.arange(n)[ok]); cols.append(j[ok]); vals.append(np.full(ok.sum(), -1.0))
    A = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    h = spsolve(A, np.full(n, 4.0))
    out = np.zeros((H + 1, W + 1))
    out[ys, xs] = np.sqrt(np.maximum(h, 0)) * depth
    return out, inner


def geodesic(mask, seeds):
    """Distance inside the mask from the seed cells (8-connected chamfer)."""
    d = np.where(seeds & mask, 0.0, np.inf)
    big = np.pad(d, 1, constant_values=np.inf)
    for _ in range(mask.shape[0] + mask.shape[1]):
        best = big[1:-1, 1:-1].copy()
        for dy, dx, c in ((0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            best = np.minimum(best, big[1 + dy:big.shape[0] - 1 + dy, 1 + dx:big.shape[1] - 1 + dx] + c)
        best[~mask] = np.inf
        if np.array_equal(best, big[1:-1, 1:-1]):
            break
        big[1:-1, 1:-1] = best
    return big[1:-1, 1:-1]


def segment_cells(shape, a, b):
    H, W = shape
    out = np.zeros(shape, bool)
    n = int(max(abs(b[0] - a[0]) * W, abs(b[1] - a[1]) * H) * 2) + 2
    for t in np.linspace(0, 1, n):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        out[min(H - 1, max(0, int(y * H))), min(W - 1, max(0, int(x * W)))] = True
    return out


def fill_outside(rgb, mask):
    """Spread the edge colours outward so texture filtering never picks up the backdrop."""
    _, (iy, ix) = ndi.distance_transform_edt(~mask, return_indices=True)
    return rgb[iy, ix]


class Figure:
    """One drawn piece turned into a textured, rigged mesh.

    front/back: (rgb, mask) crops. bones: {name: (parent, head(u, v), tail(u, v), [extra seed segments])} in
    fractions of the front crop. rigid: [(bone, (u0, v0, u1, v1))] areas that follow one bone without bending.
    """

    def __init__(self, name, front, back, bones, rigid=(), height=1.0, cells=250, depth=0.72, centre=0.5, depth_cap=0.125, thick=None,
                 side=None, side_mid=0.5):
        frgb, fmask = front
        ph, pw = fmask.shape
        H = cells
        W = max(8, round(pw * H / ph))
        m = np.array(Image.fromarray((fmask * 255).astype(np.uint8)).resize((W, H), Image.BOX)) > 127
        m = ndi.binary_opening(m, iterations=1)
        lab, n = ndi.label(m)
        if n > 1:
            sizes = ndi.sum(m, lab, range(1, n + 1))
            m = lab == (np.argmax(sizes) + 1)
        self.mask, self.H, self.W = m, H, W
        self.s = s = height / H
        self.height, self.centre = height, centre
        th, inner = inflate(m, depth)
        th = np.minimum(th, depth_cap / s)
        if thick:  # per-area thickness scale: [((u0, v0, u1, v1), factor)]
            for (u0, v0, u1, v1), k in thick:
                th[int(v0 * H):int(v1 * H) + 1, int(u0 * W):int(u1 * W) + 1] *= k
        # texture atlas: front on the left half, mirrored rear view on the right half
        TW, TH = 512, round(512 * ph / pw)
        f = Image.fromarray(fill_outside(frgb, fmask)).resize((TW, TH), Image.LANCZOS)
        brgb, bmask = back if back is not None else front
        b = Image.fromarray(fill_outside(brgb, bmask)).resize((TW, TH), Image.LANCZOS)
        if back is not None:
            b = b.transpose(Image.FLIP_LEFT_RIGHT)
        atlas = Image.new('RGB', (TW * 3, TH))
        atlas.paste(f, (0, 0)); atlas.paste(b, (TW, 0))
        if side is not None:  # the profile drawing covers the flanks
            srgb, smask = side
            atlas.paste(Image.fromarray(fill_outside(srgb, smask)).resize((TW, TH), Image.LANCZOS), (TW * 2, 0))
            side_w = smask.shape[1] * height / smask.shape[0]  # width of the profile drawing in scene units
        tex_path = os.path.join(OUT, '_tex_%s_%d.png' % (name, os.getpid()))
        atlas.save(tex_path)
        self.tex_path = tex_path
        # vertices
        used = np.zeros((H + 1, W + 1), bool)
        cy, cx = np.where(m)
        for dy in (0, 1):
            for dx in (0, 1):
                used[cy + dy, cx + dx] = True
        vy, vx = np.where(used)
        fi = -np.ones((H + 1, W + 1), int)
        fi[vy, vx] = np.arange(len(vy))
        iy, ix = np.where(inner)
        bi = fi.copy()
        bi[iy, ix] = len(vy) + np.arange(len(iy))
        co = lambda y, x, sign: np.stack([sign * th[y, x] * s, (x - centre * W) * s, (H - y) * s], axis=1)
        verts = np.concatenate([co(vy, vx, 1), co(iy, ix, -1)])
        faces = np.concatenate([
            np.stack([fi[cy, cx], fi[cy + 1, cx], fi[cy + 1, cx + 1], fi[cy, cx + 1]], axis=1),
            np.stack([bi[cy, cx], bi[cy, cx + 1], bi[cy + 1, cx + 1], bi[cy + 1, cx]], axis=1)])
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts.tolist(), [], faces.tolist())
        uvl = me.uv_layers.new(name='uv')
        vgy = np.concatenate([vy, iy]); vgx = np.concatenate([vx, ix])
        nf = len(cy)
        uv = np.zeros((len(me.loops), 2))
        li = np.array([l.vertex_index for l in me.loops])
        side = np.repeat(np.arange(len(faces)) >= nf, 4)
        third = 1 / 3
        rear = np.repeat(np.arange(len(faces)) >= nf, 4)
        uv[:, 0] = np.clip(vgx[li] / W, 0.004, 0.996) * third + np.where(rear, third, 0.0)
        uv[:, 1] = 1 - vgy[li] / H
        uvl.data.foreach_set('uv', uv.ravel())
        for p in me.polygons:
            p.use_smooth = True
        me.update()
        if side is not None:
            uv2 = me.uv_layers.new(name='uvs')
            sv = np.zeros((len(me.loops), 2))
            sv[:, 0] = (np.clip(side_mid + verts[li, 0] / side_w, 0.004, 0.996) + 2) * third
            sv[:, 1] = uv[:, 1]
            uv2.data.foreach_set('uv', sv.ravel())
            nrm = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get('normal', nrm)
            ny = np.abs(nrm.reshape(-1, 3)[:, 1])
            wgt = np.clip((ny - 0.45) / 0.3, 0, 1)
            self.side_w = wgt * wgt * (3 - 2 * wgt)
        self.has_side = side is not None
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        sm = ob.modifiers.new('smooth', 'SMOOTH')
        sm.factor, sm.iterations = 0.5, 4
        self.ob = ob
        self.vy, self.vx = vgy, vgx
        ob.data.materials.append(self.material(tex_path))
        self.rig(name, bones, rigid)
        if side is not None:  # only the head and trunk take the profile drawing; limbs keep their own colours
            core = sum(self.vw.get(b, 0) for b in ('head', 'chest', 'pelvis', 'body'))
            ca = me.color_attributes.new('side', 'FLOAT_COLOR', 'POINT')
            ca.data.foreach_set('color', np.repeat(self.side_w * np.clip(core * 1.5 - 0.25, 0, 1), 4))

    def material(self, path):
        m = bpy.data.materials.new('art')
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(path)
        tex.interpolation = 'Cubic'
        tex.extension = 'EXTEND'
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Strength'].default_value = 1.0
        bs = nt.nodes.new('ShaderNodeBsdfDiffuse')
        mix = nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = 0.42  # share of scene lighting; the rest is the drawing's own shading
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        col = tex.outputs['Color']
        if self.has_side:
            uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'uv'
            nt.links.new(uvn.outputs[0], tex.inputs['Vector'])
            t2 = nt.nodes.new('ShaderNodeTexImage')
            t2.image, t2.interpolation, t2.extension = tex.image, 'Cubic', 'EXTEND'
            uv2 = nt.nodes.new('ShaderNodeUVMap'); uv2.uv_map = 'uvs'
            nt.links.new(uv2.outputs[0], t2.inputs['Vector'])
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'side'
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            nt.links.new(at.outputs['Fac'], mx.inputs[0])
            nt.links.new(tex.outputs['Color'], mx.inputs[6]); nt.links.new(t2.outputs['Color'], mx.inputs[7])
            col = mx.outputs[2]
        nt.links.new(col, em.inputs['Color'])
        nt.links.new(col, bs.inputs['Color'])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(bs.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs['Surface'])
        return m

    def P(self, uv, x=0.0):
        return Vector((x, (uv[0] - self.centre) * self.W * self.s, (1 - uv[1]) * self.H * self.s))

    def rig(self, name, bones, rigid):
        arm = bpy.data.armatures.new(name + '_rig')
        rig = bpy.data.objects.new(name + '_rig', arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        for bn, (parent, head, tail, *_) in bones.items():
            eb = arm.edit_bones.new(bn)
            eb.head, eb.tail = self.P(head), self.P(tail)
            if (eb.tail - eb.head).length < 1e-4:
                eb.tail = eb.head + Vector((0, 0, 0.05))
            if parent:
                eb.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        # weights: nearest bone measured inside the silhouette, softened at the joints
        names = list(bones)
        dist = []
        for bn in names:
            _, head, tail, *extra = bones[bn]
            seeds = segment_cells(self.mask.shape, head, tail)
            for a, b in (extra[0] if extra else []):
                seeds |= segment_cells(self.mask.shape, a, b)
            seeds = ndi.binary_dilation(seeds, iterations=2) & self.mask
            dist.append(geodesic(self.mask, seeds))
        dist = np.array(dist)
        label = np.argmin(dist, axis=0)
        w = np.zeros((len(names),) + self.mask.shape)
        for k in range(len(names)):
            w[k] = (label == k) & self.mask
        fixed = np.zeros(self.mask.shape, bool)
        H, W = self.mask.shape
        for bn, (u0, v0, u1, v1) in rigid:
            sl = (slice(int(v0 * H), int(v1 * H) + 1), slice(int(u0 * W), int(u1 * W) + 1))
            w[:, sl[0], sl[1]] = 0
            w[names.index(bn)][sl] = self.mask[sl]
            fixed[sl] = True
        norm = ndi.gaussian_filter(self.mask.astype(float), 2.5) + 1e-6
        soft = np.array([ndi.gaussian_filter(w[k], 2.5) / norm for k in range(len(names))])
        soft[:, fixed] = w[:, fixed]
        soft /= soft.sum(axis=0, keepdims=True) + 1e-9
        # corners take the weights of the nearest inside cell
        _, (ny, nx) = ndi.distance_transform_edt(~self.mask, return_indices=True)
        cy = np.clip(self.vy, 0, H - 1); cx = np.clip(self.vx, 0, W - 1)
        sy, sx = ny[cy, cx], nx[cy, cx]
        ob = self.ob
        self.vw = {}
        for k, bn in enumerate(names):
            vg = ob.vertex_groups.new(name=bn)
            wk = soft[k][sy, sx]
            self.vw[bn] = wk
            for v in np.where(wk > 0.02)[0]:
                vg.add([int(v)], float(wk[v]), 'REPLACE')
        ob.parent = rig
        mod = ob.modifiers.new('rig', 'ARMATURE')
        mod.object = rig
        self.rigob = rig

    def set(self, bone, rot):
        b = self.rigob.data.bones[bone]
        h = Matrix.Translation(b.head_local)
        self.rigob.pose.bones[bone].matrix_basis = b.matrix_local.inverted() @ h @ rot.to_4x4() @ h.inverted() @ b.matrix_local

    def clear(self):
        for pb in self.rigob.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)


# ---------------------------------------------------------------- foot soldiers
def J(sh_r, el_r, ha_r, sh_l, el_l, ha_l, hip_r, kn_r, an_r, hip_l, kn_l, an_l, neck, top, mid):
    """Standard two-legged skeleton from joint positions in the front view (the figure's right is on the left)."""
    pel = (mid, (hip_r[1] + hip_l[1]) / 2)
    chest = (mid, (sh_r[1] + pel[1]) / 2)
    toe = lambda a: (a[0], a[1] + 0.04)
    ext = lambda a, b, k=0.5: (b[0] + (b[0] - a[0]) * k, b[1] + (b[1] - a[1]) * k)
    return {
        'pelvis': (None, (mid, pel[1] + 0.03), chest, [[hip_r, hip_l]]),
        'chest': ('pelvis', chest, neck, [[sh_r, sh_l]]),
        'head': ('chest', neck, top),
        'armR': ('chest', sh_r, el_r), 'foreR': ('armR', el_r, ha_r), 'handR': ('foreR', ha_r, ext(el_r, ha_r)),
        'armL': ('chest', sh_l, el_l), 'foreL': ('armL', el_l, ha_l), 'handL': ('foreL', ha_l, ext(el_l, ha_l)),
        'thighR': ('pelvis', hip_r, kn_r), 'shinR': ('thighR', kn_r, an_r), 'footR': ('shinR', an_r, toe(an_r)),
        'thighL': ('pelvis', hip_l, kn_l), 'shinL': ('thighL', kn_l, an_l), 'footL': ('shinL', an_l, toe(an_l)),
    }


FOOT = {
    'swordsman': dict(
        file='Swordsman', mid=0.47, height=0.98,
        bones=J((0.22, 0.27), (0.12, 0.43), (0.08, 0.57), (0.72, 0.27), (0.80, 0.42), (0.86, 0.55),
                (0.36, 0.63), (0.33, 0.80), (0.30, 0.93), (0.58, 0.63), (0.62, 0.80), (0.66, 0.93), (0.50, 0.21), (0.50, 0.02), 0.47),
        rigid=[('handR', (0.0, 0.615, 0.17, 1.0)), ('foreL', (0.685, 0.34, 1.0, 0.67))],
        thick=[((0.0, 0.63, 0.17, 1.0), 0.45), ((0.70, 0.36, 1.0, 0.66), 0.5)],
        weapon='sword'),
}


def walk_pose(fig, i, armR=1.0, armL=1.0, amp=30):
    ph = 2 * math.pi * i / N_WALK
    s, c = math.sin(ph), math.cos(ph)
    fig.set('thighL', fwd(amp * s)); fig.set('thighR', fwd(-amp * s))
    fig.set('shinL', fwd(-48 * max(0, -c))); fig.set('shinR', fwd(-48 * max(0, c)))
    fig.set('armL', fwd(-22 * s * armL)); fig.set('armR', fwd(22 * s * armR))
    fig.set('foreL', fwd(10 * armL)); fig.set('foreR', fwd(10 * armR))
    fig.set('chest', Rz(5 * s))
    return 0.016 * abs(c)


def attack_pose(fig, weapon, i):
    t = i / (N_ATK - 1)
    if weapon == 'sword':
        arm = [-25, 150, 165, 70, 35][i]
        fig.set('armR', fwd(arm)); fig.set('foreR', fwd([20, 40, 30, 10, 5][i])); fig.set('handR', fwd([0, -35, -20, 25, 30][i]))
        fig.set('chest', Ry([-4, -8, -6, 12, 16][i]) @ Rz([10, 18, 12, -14, -18][i]))
        fig.set('armL', fwd([10, 20, 20, 5, 0][i]))
        fig.set('thighL', fwd([0, 8, 14, 22, 24][i])); fig.set('thighR', fwd([0, -6, -10, -16, -18][i]))
    elif weapon == 'spear':
        fig.set('armR', fwd([-15, -40, -30, 35, 45][i])); fig.set('foreR', fwd([20, 60, 50, 10, 5][i]))
        fig.set('handR', Ry([40, 80, 86, 88, 88][i]) @ fwd(-[-15, -40, -30, 35, 45][i] - [20, 60, 50, 10, 5][i]))
        fig.set('chest', Ry([-2, -8, -6, 12, 14][i]) @ Rz([8, 20, 16, -12, -16][i]))
        fig.set('thighL', fwd([0, 6, 12, 22, 24][i])); fig.set('thighR', fwd([0, -6, -10, -16, -18][i]))
    elif weapon == 'bow':
        fig.set('armL', fwd([20, 50, 60, 60, 55][i])); fig.set('foreL', fwd([-10, -30, -40, -40, -35][i]))
        fig.set('handL', fwd(-[20, 50, 60, 60, 55][i] - [-10, -30, -40, -40, -35][i]))
        fig.set('armR', fwd([30, 70, 60, 45, 60][i])); fig.set('foreR', fwd([40, 50, 95, 120, 60][i]))
        fig.set('chest', Rz([0, 6, 12, 14, 8][i]))
    else:  # tool swing
        fig.set('armR', fwd([-20, 110, 130, 60, 30][i])); fig.set('foreR', fwd([20, 50, 40, 15, 10][i]))
        fig.set('chest', Ry([-3, -8, -6, 12, 16][i]))
    return 0.0


def make_foot(kind):
    cfg = FOOT[kind]
    vs = views(os.path.join(SRC, cfg['file'] + '.png'))
    fig = Figure(kind, vs[0], vs[2], cfg['bones'], cfg.get('rigid', ()), height=cfg['height'], centre=cfg['mid'],
                 thick=cfg.get('thick'), side=vs[1], side_mid=cfg.get('side_mid', 0.5))
    root = RS.empty()
    fig.rigob.parent = root
    armR = 0.25 if cfg['weapon'] in ('spear',) else 1.0
    armL = 0.3 if cfg['weapon'] in ('bow', 'sword', 'spear') else 1.0

    def set_pose(anim, i):
        fig.clear()
        fig.rigob.location = (0, 0, 0)
        fig.rigob.rotation_euler = (0, 0, 0)
        if anim == 'walk':
            fig.rigob.location.z = walk_pose(fig, i, armR, armL)
        elif anim == 'attack':
            attack_pose(fig, cfg['weapon'], i)
        elif anim == 'die':
            a = RS.FALL[i]
            fig.rigob.rotation_euler = (0, R(-a), 0)
            fig.rigob.location = (-0.1 * a / 90, 0, 0.08 * a / 90)
            fig.set('armR', fwd(-30 * a / 90)); fig.set('armL', fwd(-30 * a / 90)); fig.set('thighL', fwd(20 * a / 90))
    return root, set_pose, [fig]


UNITS = {
    'swordsman': (144, 72, 110, lambda: make_foot('swordsman')),
}


def render_unit(name):
    size, ax, ay, builder = UNITS[name]
    zoom = int(os.environ.get('PREVIEW', 0))
    k = zoom or 1
    RS.PPU *= k
    RS.reset(size * k, size * k, ax * k, ay * k)
    root, set_pose, figs = builder()
    spin = RS.empty()
    root.parent = spin
    tmp = RS.TMP
    try:
        if zoom:
            shots = [(1, 0), (2, 2), (3, 4), (4, 0), (5, 3), (2, 8), (2, 9), (2, 10), (3, 11), (3, 13)]
            sheet = Image.new('RGBA', (size * k * 5, size * k * 2), (96, 128, 62, 255))
            for n, (d, f) in enumerate(shots):
                spin.rotation_euler = (0, 0, R(-45 * d)); set_pose(*RS.FRAMES[f]); RS.render(tmp)
                sheet.alpha_composite(Image.open(tmp), ((n % 5) * size * k, (n // 5) * size * k))
            sheet.convert('RGB').save(os.path.join(OUT, 'preview_' + name + '.png'))
            return None
        sheet = Image.new('RGBA', (size * len(RS.FRAMES), size * len(RS.DIRS)))
        for row, d in enumerate(RS.DIRS):
            spin.rotation_euler = (0, 0, R(-45 * d))
            for col, (anim, i) in enumerate(RS.FRAMES):
                set_pose(anim, i)
                RS.render(tmp)
                sheet.paste(Image.open(tmp), (col * size, row * size))
        sheet.save(os.path.join(OUT, name + '.png'), optimize=True)
        return dict(file=name + '.png', fw=size, fh=size, ax=ax, ay=ay, dirs=RS.DIRS,
                    anims=dict(idle=[0, 1], walk=[1, N_WALK], attack=[1 + N_WALK, N_ATK], die=[1 + N_WALK + N_ATK, N_DIE]))
    finally:
        RS.PPU /= k
        for f in figs:
            if os.path.exists(f.tex_path):
                os.remove(f.tex_path)
        if os.path.exists(tmp):
            os.remove(tmp)


def main():
    mpath = os.path.join(OUT, 'manifest.json')
    for name in UNITS:
        if 'all' in WHAT or name in WHAT:
            entry = render_unit(name)
            print('rendered', name, flush=True)
            if entry:
                man = json.load(open(mpath)) if os.path.exists(mpath) else {}
                man.setdefault('units', {})[name] = entry
                json.dump(man, open(mpath, 'w'), indent=1, sort_keys=True)


main()
