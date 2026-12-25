"""The hangings of the start screen as true cloth: a wide piece gathered on its rod, drawn aside by a cord and left to fall, moved by the air from the river. Worked out by Blender's cloth simulation and kept as points.

    python3 tools/blender/drape.py <outdir> <name> [wide|tall] [side]        works one out alone and prints how far it still moves; <outdir>/drape_*.npz

hang(...) gives the points of the settled cloth, or a round of moments whose end runs into its beginning.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math
import numpy as np
import bpy


FULL = 2.1                                          # metres of cloth for each metre of rod


def rings(wide): n = max(5, round(wide / .16)); return [wide * (i + .02 + .06 * math.sin(i * 2.3)) / (n - .96) if 0 < i < n - 1 else wide * i / (n - 1) for i in range(n)]


def simulate(top, wide, tie_z, tie_x, low=.04, nu=150, nv=170, seed=0, loose=.085, settle=130, moments=0, step=2, gust=1.):
    """x runs from the pillar (0) into the opening; the cloth is `wide` metres of stuff per metre of rod covered (fullness 2.3). Returns an array (moments or 1, nv, nu, 3)."""
    s = bpy.context.scene; old = (s.frame_start, s.frame_end, s.frame_current); g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); L = top - low
    ph = np.cumsum(1 + .55 * np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 12), g.normal(0, 1, 12)).clip(-.8, 1.4)); ph = ph / ph[-1]; n = len(rings(wide)) - 1; fold = .085; x = u * wide; y = fold * np.sin(ph * 2 * math.pi * n)[None] * np.minimum(1, .25 + v * 6); z = top - v * L
    me = bpy.data.meshes.new('drape'); idx = np.arange(nu * nv).reshape(nv, nu); F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], F.tolist()); o = bpy.data.objects.new('drape', me); s.collection.objects.link(o); pin = o.vertex_groups.new(name='pin'); [pin.add([int(np.clip(round(q_ / wide * (nu - 1)) + e, 0, nu - 1)) for e in (-1, 0, 1)], 1., 'REPLACE') for q_ in rings(wide)]; k = int(round((top - tie_z) / L * (nv - 1))); band = idx[k - 2:k + 3].ravel().tolist(); pin.add(band, 1., 'REPLACE')
    # the cord: the band of cloth at the tie is drawn together to a hand's breadth beside the pillar in the first second
    o.shape_key_add(name='Basis'); key = o.shape_key_add(name='tied'); q = np.stack([x, y, z], -1)
    for r in range(k - 2, k + 3): t = np.linspace(0, 1, nu); w = loose * (1 + .25 * abs(r - k) / 2); q[r, :, 0] = tie_x + w * (t - .5) * 1.9 + .012 * np.sin(ph * 40); q[r, :, 1] = .045 * np.sin(ph * 2 * math.pi * n) + .035 * np.cos((t - .5) * math.pi) ; q[r, :, 2] = tie_z + (k - r) * L / (nv - 1) + .05 * (t - .5)
    key.data.foreach_set('co', q.reshape(-1, 3).astype(np.float32).ravel()); key.value = 0.; key.keyframe_insert('value', frame=1); key.value = 1.; key.keyframe_insert('value', frame=45); m = o.modifiers.new('c', 'CLOTH'); c = m.settings; c.quality = 6; c.mass = .28; c.tension_stiffness = c.compression_stiffness = 18; c.shear_stiffness = 6; c.bending_stiffness = .22; c.bending_model = 'ANGULAR'; c.air_damping = 1.6; c.vertex_group_mass = 'pin'; c.pin_stiffness = 1.; m.collision_settings.use_self_collision = False; m.collision_settings.use_collision = False
    end = settle + moments * step; m.point_cache.frame_start = 1; m.point_cache.frame_end = end + 2; s.frame_start, s.frame_end = 1, end + 2; bpy.ops.object.effector_add(type='WIND'); f = bpy.context.object; f.rotation_euler = (math.radians(90), 0, 0); f.location = (wide / 2, 3, top / 2); f.field.strength = 26 * gust; f.field.noise = 1.2 * gust; f.field.flow = .4; bpy.ops.object.effector_add(type='TURBULENCE'); t = bpy.context.object; t.field.strength = 9 * gust; t.field.size = .9; t.field.flow = .3; out = []; dg = bpy.context.evaluated_depsgraph_get(); P = np.empty(nu * nv * 3, np.float32)
    if moments:                                                        # the air comes and goes with the round
        for i in range(0, end + 3, 6): f.field.strength = (26 + 20 * math.sin(2 * math.pi * i / (moments * step))) * gust; f.field.keyframe_insert('strength', frame=i)
    for i in range(1, end + 1):
        s.frame_set(i)
        if i == end if not moments else (i >= settle and (i - settle) % step == 0 and len(out) < moments + max(4, moments // 4)): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.vertices.foreach_get('co', P); out.append(P.reshape(nv, nu, 3).copy()); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    for q in (o, f, t): bpy.data.objects.remove(q)
    s.frame_start, s.frame_end = old[:2]; s.frame_set(old[2]); return np.array(out)


def hang(folder, name, **kw):
    """The points, from the folder if they were worked out before."""
    f = os.path.join(folder, 'drape_%s.npz' % name); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): t = '%s.%d.npz' % (f, os.getpid()); np.savez_compressed(t, p=simulate(**kw)); os.replace(t, f)
    return np.load(f)['p']


if __name__ == '__main__':
    import time; t = time.time(); p = hang(sys.argv[1], sys.argv[2], top=2.64, wide=1.45, tie_z=1.55, tie_x=.16, seed=2); print('shape', p.shape, 'x', p[..., 0].min(), p[..., 0].max(), 'y', p[..., 1].min(), p[..., 1].max(), 'z', p[..., 2].min(), p[..., 2].max(), round(time.time() - t), 's')
