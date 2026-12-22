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
                 side=None, side_mid=0.5, assign=()):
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
        small = np.array(Image.fromarray(frgb).resize((W, H), Image.BOX)).astype(np.float32) / 255
        mx, mn = small.max(axis=2), small.min(axis=2)
        self.metal = ((mx - mn) / (mx + 1e-6) < 0.3) & (mx > 0.2)  # grey, unsaturated cells: blades and spearheads
        self.s = s = height / H
        self.height, self.centre = height, centre
        # rigid props (blades, shields): cut loose from the body so they never stretch it when they move
        self.areas = []
        for bn, (u0, v0, u1, v1), *key in rigid:
            area = np.zeros(m.shape, bool)
            area[int(v0 * H):int(v1 * H) + 1, int(u0 * W):int(u1 * W) + 1] = True
            if key and key[0] == 'metal':  # only the blade inside the box, not the limb it overlaps
                blade = ndi.binary_opening(self.metal & area & m, iterations=1)
                lab, n = ndi.label(blade)
                if n > 1:
                    blade = lab == (np.argmax(ndi.sum(blade, lab, range(1, n + 1))) + 1)
                area &= ndi.binary_dilation(blade, iterations=2)
            self.areas.append((bn, area & m))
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
        vgy = np.concatenate([vy, iy]); vgx = np.concatenate([vx, ix])
        nf = len(cy)
        # cut the skin wherever two unrelated parts touch in the drawing (a sword over a leg, an arm over the hip)
        self.label(name, bones, assign)
        lab, rel, nb = self.lab, self.rel, len(bones)
        L = np.pad(lab, 1, constant_values=-1)
        cellface = -np.ones((H + 2, W + 2), int)
        cellface[cy + 1, cx + 1] = np.arange(nf)
        diff = np.zeros((H + 1, W + 1), bool)
        quad = [L[0:H + 1, 0:W + 1], L[0:H + 1, 1:W + 2], L[1:H + 2, 0:W + 1], L[1:H + 2, 1:W + 2]]  # TL TR BL BR cells of a corner
        for i in range(4):
            for j in range(i + 1, 4):
                diff |= (quad[i] >= 0) & (quad[j] >= 0) & ~rel[quad[i], quad[j]]
        owner = -np.ones((len(verts), 2), int)
        extra_v, extra_y, extra_x, extra_o = [], [], [], []
        nv = len(verts)
        # corner slot inside a face, for the cell at (dy, dx) from the corner: front faces TL BL BR TR, back faces TL TR BR BL
        slot = {(-1, -1): (2, 2), (-1, 0): (1, 3), (0, -1): (3, 1), (0, 0): (0, 0)}
        links = [((-1, -1), (-1, 0)), ((-1, -1), (0, -1)), ((-1, 0), (0, 0)), ((0, -1), (0, 0))]
        for y, x in zip(*np.where(diff)):
            cells = [c for c in slot if L[y + c[0] + 1, x + c[1] + 1] >= 0]
            group = {c: n for n, c in enumerate(cells)}
            for c1, c2 in links:
                if c1 in group and c2 in group and rel[L[y + c1[0] + 1, x + c1[1] + 1], L[y + c2[0] + 1, x + c2[1] + 1]]:
                    g1, g2 = group[c1], group[c2]
                    for c in group:
                        if group[c] == g2:
                            group[c] = g1
            for gnum, g in enumerate(sorted(set(group.values()))):
                members = [c for c in cells if group[c] == g]
                oc = (y + members[0][0], x + members[0][1])
                for sheet, table in ((0, fi), (1, bi)):
                    v0 = table[y, x]
                    if sheet == 1 and v0 == fi[y, x]:
                        continue  # rim corner shared by both sheets: handled with the front sheet
                    if gnum == 0:
                        owner[v0] = oc
                        continue
                    extra_v.append(verts[v0]); extra_y.append(y); extra_x.append(x); extra_o.append(oc)
                    for c in members:
                        f = cellface[y + c[0] + 1, x + c[1] + 1]
                        faces[f + (nf if sheet else 0), slot[c][sheet]] = nv
                        if sheet == 0 and bi[y, x] == fi[y, x]:
                            faces[f + nf, slot[c][1]] = nv
                    nv += 1
        if extra_v:
            verts = np.concatenate([verts, np.array(extra_v)])
            vgy = np.concatenate([vgy, extra_y]); vgx = np.concatenate([vgx, extra_x])
            owner = np.concatenate([owner, np.array(extra_o)])
        self.owner = owner
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts.tolist(), [], faces.tolist())
        uvl = me.uv_layers.new(name='uv')
        uv = np.zeros((len(me.loops), 2))
        li = np.array([l.vertex_index for l in me.loops])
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

    def label(self, name, bones, assign):
        """Decide which bone every cell follows: the nearest one measured inside the silhouette."""
        names = list(bones)
        H, W = self.mask.shape
        dist = []
        for bn in names:
            _, head, tail, *extra = bones[bn]
            seeds = segment_cells(self.mask.shape, head, tail)
            for a, b in (extra[0] if extra else []):
                seeds |= segment_cells(self.mask.shape, a, b)
            seeds = ndi.binary_dilation(seeds, iterations=2) & self.mask
            dist.append(geodesic(self.mask, seeds))
        lab = np.argmin(np.array(dist), axis=0)
        for bn, (u0, v0, u1, v1) in assign:  # drawn areas given to a bone by hand
            lab[int(v0 * H):int(v1 * H) + 1, int(u0 * W):int(u1 * W) + 1] = names.index(bn)
        for hand in ('handR', 'handL'):  # without arm bones a hand bone carries only its weapon, never skin
            if hand in names and bones[hand][0] == 'chest':
                lab[lab == names.index(hand)] = names.index('chest')
        fixed = np.zeros(self.mask.shape, bool)
        for bn, area in self.areas:
            lab[area] = names.index(bn)
            fixed |= area
        lab[~self.mask] = -1
        parent = [names.index(bones[bn][0]) if bones[bn][0] else -1 for bn in names]
        n = len(names)
        rel = np.eye(n + 1, dtype=bool)  # bones that may share skin: a bone and its parent
        for k, pk in enumerate(parent):
            if pk >= 0:
                rel[k, pk] = rel[pk, k] = True
        rel[n, :] = rel[:, n] = False
        w = np.array([(lab == k).astype(float) for k in range(n)])
        norm = ndi.gaussian_filter(self.mask.astype(float), 2.5) + 1e-6
        soft = np.array([ndi.gaussian_filter(w[k], 2.5) / norm for k in range(n)])
        soft *= rel[np.where(lab < 0, n, lab)][..., :n].transpose(2, 0, 1)  # no bleeding between unrelated parts
        soft[:, fixed] = w[:, fixed]
        soft /= soft.sum(axis=0, keepdims=True) + 1e-9
        self.lab, self.rel, self.soft, self.fixed = lab, rel, soft, fixed
        if os.environ.get('DEBUG'):
            pal = np.array([[230, 60, 60], [60, 200, 80], [70, 110, 240], [240, 200, 40], [220, 80, 220], [60, 220, 220], [250, 140, 30], [150, 90, 220],
                            [120, 200, 30], [30, 140, 140], [200, 120, 120], [120, 120, 200], [240, 240, 240], [140, 100, 60], [90, 90, 90], [255, 0, 120]])
            img = np.zeros(self.mask.shape + (3,), np.uint8)
            img[self.mask] = pal[lab[self.mask] % len(pal)]
            Image.fromarray(img).resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(OUT, 'labels_%s.png' % name))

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
        soft, H, W, names = self.soft, self.H, self.W, list(bones)
        # corners take the weights of the nearest inside cell
        _, (ny, nx) = ndi.distance_transform_edt(~self.mask, return_indices=True)
        cy = np.clip(self.vy, 0, H - 1); cx = np.clip(self.vx, 0, W - 1)
        sy, sx = ny[cy, cx], nx[cy, cx]
        own = self.owner[:, 0] >= 0  # corners on a cut follow the part they were cut for
        sy[own], sx[own] = self.owner[own, 0], self.owner[own, 1]
        fixed = self.fixed
        ob = self.ob
        self.vw = {}
        for k, bn in enumerate(names):
            vg = ob.vertex_groups.new(name=bn)
            wk = soft[k][sy, sx].copy()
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
        'chest': ('pelvis', chest, neck, [[sh_r, sh_l], [(sh_r[0] + 0.3 * (mid - sh_r[0]), sh_r[1]), (hip_r[0], pel[1] - 0.06)],
                                         [(sh_l[0] + 0.3 * (mid - sh_l[0]), sh_l[1]), (hip_l[0], pel[1] - 0.06)]]),
        'head': ('chest', neck, top),
        'armR': ('chest', sh_r, el_r), 'foreR': ('armR', el_r, ha_r), 'handR': ('foreR', ha_r, ext(el_r, ha_r)),
        'armL': ('chest', sh_l, el_l), 'foreL': ('armL', el_l, ha_l), 'handL': ('foreL', ha_l, ext(el_l, ha_l)),
        'thighR': ('pelvis', hip_r, kn_r), 'shinR': ('thighR', kn_r, an_r), 'footR': ('shinR', an_r, toe(an_r)),
        'thighL': ('pelvis', hip_l, kn_l), 'shinL': ('thighL', kn_l, an_l), 'footL': ('shinL', an_l, toe(an_l)),
    }


def side_bones(hip, hand, neck, top, front):
    """Skeleton for a profile drawing, where limbs overlap: trunk, head, two legs that scissor, and the weapon hand."""
    chest = (front, (neck[1] + hip[1]) / 2)
    return {
        'pelvis': (None, (front, hip[1] + 0.03), chest),
        'chest': ('pelvis', chest, neck),
        'head': ('chest', neck, top),
        'handR': ('chest', hand, (hand[0], hand[1] + 0.06)),
        'thighR': ('pelvis', (hip[0] - 0.08, hip[1]), (hip[0] - 0.08, 0.95)),
        'thighL': ('pelvis', (hip[0] + 0.08, hip[1]), (hip[0] + 0.08, 0.95)),
    }


# Joint positions of the standard figure: sideways offset from the body's centre line in figure heights, and height
# from the top of the drawing. All four soldiers share one build, so one table serves them.
T_FRONT = dict(sh_r=(-0.130, 0.27), el_r=(-0.182, 0.43), ha_r=(-0.203, 0.57), sh_l=(0.130, 0.27), el_l=(0.172, 0.42), ha_l=(0.203, 0.55),
               hip_r=(-0.057, 0.63), kn_r=(-0.073, 0.80), an_r=(-0.089, 0.93), hip_l=(0.057, 0.63), kn_l=(0.078, 0.80), an_l=(0.099, 0.93),
               neck=(0.0, 0.21), top=(0.0, 0.02))
T_QUARTER = dict(sh_r=(-0.105, 0.27), el_r=(-0.152, 0.44), ha_r=(-0.162, 0.57), sh_l=(0.095, 0.27), el_l=(0.133, 0.42), ha_l=(0.171, 0.52),
                 hip_r=(-0.043, 0.63), kn_r=(-0.043, 0.80), an_r=(-0.057, 0.93), hip_l=(0.062, 0.63), kn_l=(0.086, 0.80), an_l=(0.095, 0.93),
                 neck=(-0.01, 0.21), top=(0.014, 0.02))
ORDER = ('sh_r', 'el_r', 'ha_r', 'sh_l', 'el_l', 'ha_l', 'hip_r', 'kn_r', 'an_r', 'hip_l', 'kn_l', 'an_l', 'neck', 'top')


def view_bones(kind, shape, mid, fix=None):
    """Skeleton for one drawing. kind: front, quarter, side or rear. mid: where the body's centre line is in the crop.
    fix: joints placed by hand, as fractions of the crop (for an arm bent around a spear or bow)."""
    H, W = shape
    k = H / W
    if kind == 'side':
        return side_bones((mid, 0.66), (fix or {}).get('hand', (mid + 0.06, 0.60)), (mid - 0.013 * k, 0.21), (mid, 0.02), mid)
    t = T_QUARTER if kind == 'quarter' else T_FRONT
    sign = -1 if kind == 'rear' else 1
    j = {n: (mid + sign * dx * k, v) for n, (dx, v) in t.items()}
    j.update(fix or {})
    b = J(*[j[n] for n in ORDER], mid)
    if kind == 'quarter':  # the arms overlap the trunk in this drawing: keep them still and let only the weapon move
        for n in ('armR', 'foreR', 'armL', 'foreL'):
            del b[n]
        b['handR'] = ('chest',) + b['handR'][1:]
        b['handL'] = ('chest',) + b['handL'][1:]
    return b


# One entry per drawing: the sheet view it uses (0 front, 1 profile, 2 rear, 3 three-quarter), the game directions it
# serves, where the figure is heading relative to facing the camera, and its props.
def soldier(file, weapon, front, quarter, side, rear, height=0.98):
    mk = lambda kind, view, dirs, yaw, c, flip=False: dict(kind=kind, view=view, dirs=dirs, yaw=yaw, flip=flip, **c)
    return dict(file=file, weapon=weapon, height=height, views=[
        mk('front', 0, [1], 0, front), mk('quarter', 3, [2], -45, quarter),
        mk('side', 1, [3], -90, side, True), mk('rear', 2, [5, 4], 180, rear)])


FOOT = {
    'swordsman': soldier('Swordsman', 'sword',
        dict(mid=0.47, rigid=[('handR', (0.0, 0.60, 0.17, 1.0), 'metal'), ('foreL', (0.685, 0.34, 1.0, 0.67))],
             thick=[((0.0, 0.63, 0.17, 1.0), 0.45), ((0.70, 0.36, 1.0, 0.66), 0.5)]),
        dict(mid=0.42, rigid=[('handR', (0.0, 0.60, 0.19, 1.0), 'metal'), ('chest', (0.58, 0.34, 1.0, 0.66))],
             thick=[((0.0, 0.62, 0.19, 1.0), 0.45), ((0.60, 0.36, 1.0, 0.66), 0.5)]),
        dict(mid=0.52, fix=dict(hand=(0.58, 0.60)), assign=[('thighR', (0.0, 0.70, 0.52, 1.0)), ('thighL', (0.52, 0.70, 1.0, 1.0))],
             rigid=[('handR', (0.44, 0.60, 0.74, 1.0), 'metal'), ('chest', (0.0, 0.34, 0.14, 0.64))], thick=[((0.44, 0.63, 0.74, 1.0), 0.6)]),
        dict(mid=0.54, rigid=[('handR', (0.83, 0.60, 1.0, 1.0), 'metal'), ('foreL', (0.0, 0.33, 0.14, 0.67))],
             thick=[((0.83, 0.62, 1.0, 1.0), 0.45), ((0.0, 0.35, 0.14, 0.66), 0.5)])),
    'spearman': soldier('Patti_Spearman', 'spear',
        dict(mid=0.46, fix=dict(el_r=(0.17, 0.36), ha_r=(0.11, 0.38)), rigid=[('handR', (0.0, 0.0, 0.14, 1.0)), ('foreL', (0.70, 0.38, 1.0, 0.66))],
             thick=[((0.70, 0.38, 1.0, 0.66), 0.5)]),
        dict(mid=0.42, fix=dict(el_r=(0.15, 0.36), ha_r=(0.10, 0.38)), rigid=[('handR', (0.0, 0.0, 0.115, 1.0)), ('chest', (0.60, 0.38, 1.0, 0.66))],
             thick=[((0.60, 0.38, 1.0, 0.66), 0.5)]),
        dict(mid=0.58, fix=dict(hand=(0.14, 0.40)), assign=[('thighR', (0.21, 0.70, 0.58, 1.0)), ('thighL', (0.58, 0.70, 1.0, 1.0))],
             rigid=[('handR', (0.09, 0.0, 0.21, 1.0))]),
        dict(mid=0.50, fix=dict(el_r=(0.86, 0.38), ha_r=(0.90, 0.42)), rigid=[('handR', (0.86, 0.0, 1.0, 1.0)), ('foreL', (0.0, 0.38, 0.20, 0.66))],
             thick=[((0.0, 0.38, 0.20, 0.66), 0.5)])),
    'archer': soldier('Longbowman', 'bow',
        dict(mid=0.36, fix=dict(el_l=(0.60, 0.45), ha_l=(0.70, 0.40)), rigid=[('handL', (0.76, 0.0, 1.0, 1.0)), ('chest', (0.03, 0.14, 0.26, 0.27))]),
        dict(mid=0.40, fix=dict(el_l=(0.62, 0.46), ha_l=(0.69, 0.42)), rigid=[('handL', (0.73, 0.0, 1.0, 1.0)), ('chest', (0.10, 0.14, 0.30, 0.27))]),
        dict(mid=0.50, fix=dict(hand=(0.12, 0.42)), assign=[('thighR', (0.17, 0.70, 0.50, 1.0)), ('thighL', (0.50, 0.70, 1.0, 1.0))],
             rigid=[('handR', (0.0, 0.0, 0.16, 1.0))]),
        dict(mid=0.55, fix=dict(el_l=(0.20, 0.44), ha_l=(0.12, 0.42)), rigid=[('handL', (0.0, 0.0, 0.17, 1.0))])),
    'villager': soldier('Villager', 'tool',
        dict(mid=0.37), dict(mid=0.40),
        dict(mid=0.50, assign=[('thighR', (0.0, 0.70, 0.50, 1.0)), ('thighL', (0.50, 0.70, 1.0, 1.0))]),
        dict(mid=0.50)),
}


class Posed:
    """A figure plus the heading of the character drawn on it, so one set of poses serves every view."""

    def __init__(self, fig, yaw):
        self.fig, self.yaw = fig, yaw
        self.axis = Rz(yaw) @ Vector((0, 1, 0))  # the character's left
        self.ahead = Rz(yaw) @ Vector((1, 0, 0))

    def fwd(self, deg):
        return Matrix.Rotation(R(-deg), 3, self.axis)

    def turn(self, deg):
        return Rz(deg)

    def set(self, bone, rot):
        if bone in self.fig.rigob.data.bones:
            self.fig.set(bone, rot)


def walk_pose(p, i, armR=1.0, armL=1.0, amp=30):
    ph = 2 * math.pi * i / N_WALK
    s, c = math.sin(ph), math.cos(ph)
    p.set('thighL', p.fwd(amp * s)); p.set('thighR', p.fwd(-amp * s))
    p.set('shinL', p.fwd(-48 * max(0, -c))); p.set('shinR', p.fwd(-48 * max(0, c)))
    p.set('armL', p.fwd(-22 * s * armL)); p.set('armR', p.fwd(22 * s * armR))
    p.set('foreL', p.fwd(10 * armL)); p.set('foreR', p.fwd(10 * armR))
    p.set('chest', p.turn(5 * s))
    return 0.016 * abs(c)


def attack_pose(p, weapon, i):
    simple = 'armR' not in p.fig.rigob.data.bones  # profile drawing: the weapon swings from the hand
    if weapon == 'sword':
        p.set('armR', p.fwd([-25, 150, 165, 70, 35][i])); p.set('foreR', p.fwd([20, 40, 30, 10, 5][i]))
        p.set('handR', p.fwd([-20, 140, 160, 80, 55][i] if simple else [0, -35, -20, 25, 30][i]))
        p.set('chest', p.fwd([-4, -8, -6, 12, 16][i]) @ p.turn([10, 18, 12, -14, -18][i]))
        p.set('armL', p.fwd([10, 20, 20, 5, 0][i]))
        p.set('thighL', p.fwd([0, 8, 14, 22, 24][i])); p.set('thighR', p.fwd([0, -6, -10, -16, -18][i]))
    elif weapon == 'spear':
        arm, fore = [-15, -40, -30, 35, 45][i], [20, 60, 50, 10, 5][i]
        p.set('armR', p.fwd(arm)); p.set('foreR', p.fwd(fore))
        p.set('handR', p.fwd([-40, -80, -86, -88, -88][i] - (0 if simple else arm + fore)))
        p.set('chest', p.fwd([-2, -8, -6, 12, 14][i]) @ p.turn([8, 20, 16, -12, -16][i]))
        p.set('thighL', p.fwd([0, 6, 12, 22, 24][i])); p.set('thighR', p.fwd([0, -6, -10, -16, -18][i]))
    elif weapon == 'bow':
        arm, fore = [20, 50, 60, 60, 55][i], [-10, -30, -40, -40, -35][i]
        p.set('armL', p.fwd(arm)); p.set('foreL', p.fwd(fore)); p.set('handL', p.fwd(-arm - fore))
        p.set('armR', p.fwd([30, 70, 60, 45, 60][i])); p.set('foreR', p.fwd([40, 50, 95, 120, 60][i]))
        p.set('chest', p.turn([0, 6, 12, 14, 8][i]))
    else:  # tool swing
        p.set('armR', p.fwd([-20, 110, 130, 60, 30][i])); p.set('foreR', p.fwd([20, 50, 40, 15, 10][i]))
        p.set('chest', p.fwd([-3, -8, -6, 12, 16][i]))


def make_foot(kind):
    cfg = FOOT[kind]
    vs = views(os.path.join(SRC, cfg['file'] + '.png'))
    root = RS.empty()
    figs, by_dir = [], {}
    for n, v in enumerate(cfg['views']):
        rgb, mask = vs[v['view']]
        if v.get('flip'):
            rgb, mask = np.ascontiguousarray(rgb[:, ::-1]), np.ascontiguousarray(mask[:, ::-1])
        scale = mask.shape[0] / vs[0][1].shape[0]
        bones = view_bones(v['kind'], mask.shape, v['mid'], v.get('fix'))
        fig = Figure('%s%d' % (kind, n), (rgb, mask), None, bones, v.get('rigid', ()), height=cfg['height'] * scale,
                     centre=v['mid'], thick=v.get('thick'), assign=v.get('assign', ()))
        fig.rigob.parent = root
        figs.append(fig)
        for k, d in enumerate(v['dirs']):
            by_dir[d] = (fig, Posed(fig, v['yaw']), 45 * k)  # a second direction shows the same figure turned
    w = cfg['weapon']
    armR = 0.25 if w == 'spear' else 1.0
    armL = 0.3 if w in ('bow', 'sword', 'spear') else 1.0

    def set_pose(anim, i, d):
        fig, p, turn = by_dir[d]
        for f in figs:
            f.ob.hide_render = f is not fig
        fig.clear()
        rig = fig.rigob
        rig.location = (0, 0, 0)
        rig.rotation_euler = (0, 0, 0)
        if anim == 'walk':
            rig.location.z = walk_pose(p, i, armR, armL)
        elif anim == 'attack':
            attack_pose(p, w, i)
        elif anim == 'die':
            a = RS.FALL[i]
            # fall away from the camera so the drawing stays visible; a profile figure falls onto its back
            rig.rotation_euler = (R(-a), 0, 0)  # topple sideways across the screen so the fall reads from every direction
            rig.location = (0, 0, 0.05 * a / 90)
            p.set('armR', p.fwd(-30 * a / 90)); p.set('armL', p.fwd(-30 * a / 90)); p.set('thighL', p.fwd(20 * a / 90))
        return -45 + turn  # spin that turns this drawing toward the camera
    return root, set_pose, figs


UNITS = {k: (144, 72, 110, (lambda k=k: make_foot(k))) for k in FOOT}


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
            shots = [(d, f) for f in (0, 2, 5, 8, 10, 13) for d in (1, 2, 3, 4, 5)]
            sheet = Image.new('RGBA', (size * k * 5, size * k * 6), (96, 128, 62, 255))
            for n, (d, f) in enumerate(shots):
                spin.rotation_euler = (0, 0, R(set_pose(*RS.FRAMES[f], d))); RS.render(tmp)
                sheet.alpha_composite(Image.open(tmp), ((n % 5) * size * k, (n // 5) * size * k))
            sheet.convert('RGB').save(os.path.join(OUT, 'preview_' + name + '.png'))
            return None
        sheet = Image.new('RGBA', (size * len(RS.FRAMES), size * len(RS.DIRS)))
        for row, d in enumerate(RS.DIRS):
            for col, (anim, i) in enumerate(RS.FRAMES):
                spin.rotation_euler = (0, 0, R(set_pose(anim, i, d)))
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
