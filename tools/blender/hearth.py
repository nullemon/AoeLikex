"""Lantern light inside a lived-in building while it rains: only the light it adds, one still picture, to be laid over the usual sprite (js/hearth.js).
The building is made as ever and nothing of it changes; the sun and the sky are put out, the dark of its doorways and windows glows (some windows stay dark),
and warm light falls from the doorway over the steps and the ground. No flame, nothing that looks like fire.

    python3 tools/blender/hearth.py <outdir> <building> [hut] [name=value ...]     -> hearth_<building>.webp and hearth_<building>.json (about half a minute)
    python3 tools/blender/hearth.py --list <dir with those>                        -> copies them into assets/sprites and enters them in the manifest

<building> is a name of assets/sprites/manifest.json (house_a3, market, barracks_a2 ...). hut: a faint glow in the doorway only.
Options: power=1.0 (all the light), windows=1.0 (0: none), pool=1.0 (the light on the ground), door=x,y,z,face (a doorway the script does not find; face x or y)."""
import sys, os, json, glob, shutil, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)


def collect(d):
    p = os.path.join(ROOT, 'assets', 'sprites', 'manifest.json'); raw = open(p).read(); m = json.loads(raw)
    for j in sorted(glob.glob(os.path.join(d, 'hearth_*.json'))):
        e = json.load(open(j)); m.setdefault('hearths', {})[e.pop('name')] = e; shutil.copy(j[:-4] + 'webp', os.path.dirname(p))
    open(p, 'w').write(json.dumps(m, indent=1) + ('\n' if raw.endswith('\n') else '')); print(len(m['hearths']), 'buildings have light')


if __name__ == '__main__' and sys.argv[1] == '--list': collect(sys.argv[2]); sys.exit()
OPT = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a); HUT = 'hut' in sys.argv[3:]
POWER, WIN, POOL = float(OPT.get('power', 1.1)), float(OPT.get('windows', 0 if HUT else 1)), float(OPT.get('pool', 0 if HUT else 1))
sys.argv = sys.argv[:3]
import rise as Q
from kit import *
import core as pa
from core import OUT, WHAT, SPR, TMP
THINGS = dict(Q.THINGS)
if WHAT.startswith('fisherhut'):
    import coast; THINGS.update(coast.THINGS)
DARKS = [lin(c)[:3] for c in ('#1d120b', '#3f2b1c')]


def emit(name, strength, col, fade):
    """Light that comes out of an opening, strong near its foot and fading upwards."""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); e = T.nodes.new('ShaderNodeEmission')
    c = T.nodes.new('ShaderNodeTexCoord'); s = T.nodes.new('ShaderNodeSeparateXYZ'); r = T.nodes.new('ShaderNodeMapRange')
    T.links.new(c.outputs['Generated'], s.inputs[0]); T.links.new(s.outputs['Z'], r.inputs[0]); r.inputs[3].default_value = strength; r.inputs[4].default_value = strength * (1 - fade)
    T.links.new(r.outputs[0], e.inputs['Strength']); e.inputs['Color'].default_value = (*lin(col)[:3], 1); T.links.new(e.outputs[0], o.inputs[0]); return m


def base_of(m):
    b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
    return None if not b or b.inputs['Base Color'].is_linked else tuple(b.inputs['Base Color'].default_value)[:3]


def openings(o, dark):
    """The loose parts of an object's dark faces: (face numbers, low corner, high corner)."""
    me = o.data; polys = [p for p in me.polygons if p.material_index in dark]; up = {}
    def find(a):
        while up.setdefault(a, a) != a: up[a] = up[up[a]]; a = up[a]
        return a
    key = [tuple(round(c, 3) for c in v.co) for v in me.vertices]
    for p in polys:
        r = find(key[p.vertices[0]])
        for v in p.vertices[1:]: up[find(key[v])] = r
    parts = {}
    for p in polys: parts.setdefault(find(key[p.vertices[0]]), []).append(p.index)
    for faces in parts.values():
        pts = [o.matrix_world @ me.vertices[v].co for i in faces for v in me.polygons[i].vertices]
        yield faces, [min(q[k] for q in pts) for k in range(3)], [max(q[k] for q in pts) for k in range(3)]


def main():
    t = THINGS[WHAT]; pa.rnd.seed(t.get('seed', 4)); n = t['size']; W = int(n * 64 + t.get('side', 90)) + 120; W += W % 2; up = t.get('up', 150); Hh = int(up + n * 16 + 100); Hh += Hh % 2; W, Hh, AX, AY = fit(W, Hh, W // 2 - 14, int(up))
    g = scene(W, Hh, AX, AY); t['fn'](); s = bpy.context.scene; bpy.context.view_layer.update()
    for o in list(s.collection.all_objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    next(q for q in s.world.node_tree.nodes if q.type == 'BACKGROUND').inputs[1].default_value = 0; s.render.film_transparent = False
    g.is_shadow_catcher = False; earth = bpy.data.materials.new('earth'); earth.use_nodes = True; next(q for q in earth.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin('#7d6a4a')[:3], 1); g.data.materials.clear(); g.data.materials.append(earth)
    kinds = {k: emit(k, st * POWER, col, f) for k, st, col, f in (('door', .55 if HUT else 1.4, '#ff9636', .9), ('bright', 1.05 * WIN, '#ff9c3e', .8), ('mid', .72 * WIN, '#f8922e', .7), ('faint', .32 * WIN, '#e08028', .5), ('dark', 0, '#000000', 0))}
    plain = pa.mat('#7a3326', .8); doors = []; count = 0
    for o in list(s.collection.all_objects):
        if o.type != 'MESH' or o == g: continue
        dark = set()
        for i, m in enumerate(o.data.materials):
            c = base_of(m)
            if c is None: continue
            if c[0] > .9 and c[1] < .05 and c[2] > .9: o.data.materials[i] = plain      # the owner's cloth: an ordinary red for this, or it would give magenta light
            elif any(max(abs(a - b) for a, b in zip(c, d)) < .004 for d in DARKS): dark.add(i)
        if not dark: continue
        if o.data.users > 1: o.data = o.data.copy()
        parts = list(openings(o, dark)); slot = {}
        for faces, lo, hi in parts:
            dx, dy, dz = (hi[k] - lo[k] for k in range(3))
            if dz < .05 or max(dx, dy) < .05: continue      # the mouth of a pot, water, a gap
            h = int(hashlib.md5(('%.2f %.2f %.2f' % tuple(lo)).encode()).hexdigest()[:6], 16)
            if dz > .42 and lo[2] < .85 and max(dx, dy) > .16: kind = 'door'; doors.append((max(dx, dy) * dz, lo, hi))
            else: kind = ('bright', 'mid', 'mid', 'faint', 'dark')[h % 5] if lo[2] < 1.3 else ('mid', 'faint', 'dark', 'faint', 'dark')[h % 5]
            if kind not in slot: o.data.materials.append(kinds[kind]); slot[kind] = len(o.data.materials) - 1
            for i in faces: o.data.polygons[i].material_index = slot[kind]
            count += 1
    def light(at, power, col, size):
        l = bpy.data.lights.new('h', 'POINT'); l.energy, l.color, l.shadow_soft_size = power * POWER, lin(col)[:3], size; o = bpy.data.objects.new('h', l); s.collection.objects.link(o); o.location = at
    doors.sort(key=lambda d: -d[0]); spots = []
    for _, lo, hi in doors:      # one set of lamps to a doorway; a second face of the same doorway gets none
        face = 'x' if hi[0] - lo[0] < hi[1] - lo[1] else 'y'; at = (hi[0], (lo[1] + hi[1]) / 2, lo[2]) if face == 'x' else ((lo[0] + hi[0]) / 2, lo[1], lo[2])
        if all(math.dist(at, q) > .7 for q, _f in spots) and len(spots) < 3: spots.append((at, face))
    if 'door' in OPT: x, y, z, face = OPT['door'].split(','); spots = [((float(x), float(y), float(z)), face)]
    share = 1 / math.sqrt(max(1, len(spots)))
    for (x, y, z), face in spots:
        nx, ny = (1, 0) if face == 'x' else (0, -1)
        light((x + nx * .07, y + ny * .07, z + .28), (.7 if HUT else 2.0) * share, '#ff9a42', .05)      # just within the jambs
        if POOL:
            light((x + nx * .42, y + ny * .42, z + .40), 2.8 * share * POOL, '#ff9a48', .14)      # over the steps
            light((x + nx * 1.05, y + ny * 1.05, .55), 1.5 * share * POOL, '#ff9c4c', .25)      # and on the ground before them
    s.cycles.samples = 32; s.cycles.use_denoising = True; SS = 2; s.render.resolution_x, s.render.resolution_y = W * SS, Hh * SS; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
    s.render.filepath = TMP; bpy.ops.render.render(write_still=True)
    a = np.array(Image.open(TMP).convert('RGB')).astype(float).reshape(Hh, SS, W, SS, 3).mean((1, 3)); os.remove(TMP)
    a = np.clip(a - 9, 0, 255) * 1.04; top = a.max(-1, keepdims=True); a = a * np.where(top > 130, (130 + (top - 130) * .5) / np.maximum(top, 1), 1) * (1, .97, 1)      # no burnt doorway, not too yellow
    a = np.where(a.max(-1, keepdims=True) > 4, np.round(a / 5) * 5, 0)
    ys, xs = np.where(a.max(-1) > 6)
    if not len(xs): sys.exit('no light: no doorway or window found in ' + WHAT)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Image.fromarray(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8), 'RGB').save(os.path.join(OUT, 'hearth_%s.webp' % WHAT), quality=88, method=6)
    json.dump({'name': WHAT, 'file': 'hearth_%s.webp' % WHAT, 'pixel': DENS, 'w': int(x1 - x0), 'h': int(y1 - y0), 'ax': int(AX - x0), 'ay': int(AY - y0)}, open(os.path.join(OUT, 'hearth_%s.json' % WHAT), 'w'))
    print('done', WHAT, 'openings', count, 'doorways', len(spots), [tuple(round(v, 2) for v in q) for q, _f in spots])


main()
