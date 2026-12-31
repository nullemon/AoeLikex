"""Buildings in the rain: the wet film on each one, and where the water runs off it. From the finished model itself.

    python3 tools/blender/soak.py <outdir> <name>       writes <name>_wet.png (laid over the dry picture of the same size), <name>_wet.json, a view
    python3 tools/blender/soak.py <outdir> <name> eaves  only <name>_wet.json, much faster
    python3 tools/blender/soak.py <outdir> pack         all of <outdir> -> assets/sprites/wet_<name>.png and assets/sprites/wet.json

The film: dark where stone, thatch and earth have soaked, darkest on what faces the sky; a soft dull sheen where the wet surface mirrors the sky, never paler than dry.
wet.json: name -> { w, h, runs: [[x, y, long]...] } in sprite pixels from the foot: places along the eaves where drops leave, and how far they fall.
js/weather.js draws all this. Run it again for a building whose picture has changed.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import importlib
from kit import *
from core import OUT, WHAT, SPR, TMP
import core as pa, glob
Z = PPU * .86603          # sprite pixels for one tile of height


def emit(name, w, h, sockets, samples=1):
    """The model with every surface shining with three numbers of its own instead of its colour."""
    s = bpy.context.scene; m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    o, e, c, g = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'), N.new('ShaderNodeCombineXYZ'), N.new('ShaderNodeNewGeometry'); L.new(e.outputs[0], o.inputs[0]); L.new(c.outputs[0], e.inputs[0])
    x = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], x.inputs[0]); n = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], n.inputs[0]); cam = N.new('ShaderNodeCameraData')
    for k, (what, i) in enumerate(sockets): L.new({'p': x, 'n': n}[what].outputs[i] if what != 'd' else cam.outputs['View Z Depth'], c.inputs[k])
    return expose(m, w, h, samples)


def expose(m, w, h, samples):
    s = bpy.context.scene; f = s.render.image_settings; p = TMP[:-3] + 'exr'; s.view_layers[0].material_override = m; s.cycles.samples = samples
    f.file_format = 'OPEN_EXR'; f.color_depth = '32'; s.render.filepath = p; bpy.ops.render.render(write_still=True); f.file_format = 'PNG'; f.color_depth = '8'; s.view_layers[0].material_override = None
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); W, H = im.size; bpy.data.images.remove(im)
    return a.reshape(H, W, 4)[::-1].copy()


def film():
    """Water on every surface: it mirrors the sky only, the more the flatter one looks along it, and streaks where it runs down."""
    s = bpy.context.scene; wd = s.world.node_tree; N, L = wd.nodes, wd.links; bg = next(n for n in N if n.type == 'BACKGROUND'); bg.inputs[1].default_value = 1
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': o.hide_render = True
    tc = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.3; t.inputs['Detail'].default_value = 3; r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .38, .66, .25, 1.
    x = N.new('ShaderNodeSeparateXYZ'); up = N.new('ShaderNodeMapRange'); up.inputs[1].default_value, up.inputs[2].default_value = -.05, .35; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L.new(tc.outputs['Generated'], t.inputs['Vector']); L.new(t.outputs[0], r.inputs[0]); L.new(tc.outputs['Generated'], x.inputs[0]); L.new(x.outputs[2], up.inputs[0]); L.new(r.outputs[0], mu.inputs[0]); L.new(up.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], bg.inputs[0])
    m = bpy.data.materials.new('film'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); gl = N.new('ShaderNodeBsdfAnisotropic') if hasattr(bpy.types, 'ShaderNodeBsdfAnisotropic') else N.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = .16; gl.inputs['Color'].default_value = (1, 1, 1, 1); L.new(gl.outputs[0], o.inputs[0])
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 1.6); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.2; t.inputs['Detail'].default_value = 3; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .05
    L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs['Vector']); L.new(t.outputs[0], b.inputs['Height']); L.new(b.outputs[0], gl.inputs['Normal'])
    return m


def runs(pz, nz, hit):
    """Where water leaves an edge: the surface seen just below lies much lower than the edge. Many places along every eave, shuffled, so that any part of the list is spread over the building."""
    H, W = pz.shape; rng = random.Random(len(WHAT) * 7 + 3); at = {}
    top = np.where(hit, pz, 0.)
    for x in range(2, W - 2):
        y = 1
        while y < H - 3:
            z = top[y, x]
            if hit[y, x] and z > .45 and top[y + 2, x] < z - .11 and (nz[max(0, y - (80 if WHAT == 'house3' else 9)):y + 1, x] > .12).any():      # the straw of house3 hangs upright at its edge: the slope is higher up
                long = 0                       # the drop falls straight down until it strikes something that stands out below
                while y + 2 + long < H and long < z * Z and not (hit[y + 2 + long, x] and top[y + 2 + long, x] > z - (long + 2) / Z + .03 and nz[y + 2 + long, x] > .3): long += 1
                if long > 22: at[x, y + 1] = long
                y += 6
            y += 1
    reach = 20 if WHAT == 'house3' else 8; eaves, left = [], dict(at)                 # neighbouring columns belong to one eave; what is only a few columns wide is a pole, a finial or a cloth
    while left:
        row = [left.popitem()[0]]
        for x, y in row:
            for q in [(x + a, y + b) for a in (-2, -1, 1, 2) for b in range(-reach, reach + 1)]:
                if q in left: del left[q]; row.append(q)
        if max(q[0] for q in row) - min(q[0] for q in row) >= 14: eaves += row
    rng.shuffle(eaves); out = []
    for x, y in eaves:
        if len(out) >= 72: break
        if all(abs(x - a) > 4 or abs(y - b) > 12 for a, b, _ in out): out.append((x, y, at[x, y]))
    return sorted(out[:14], key=lambda q: -q[2]) + out[14:]      # the first two may carry a thread in heavy rain: high ones


def satin(dry, dark, gl):
    """Wet thatch: soaked dark and warm, with a broad soft sheen in a few steps that stays below the dry straw. Single pale points looked like frost."""
    from scipy import ndimage as nd; on = dry[..., 3] > 200; f = lambda a: nd.gaussian_filter(a.astype(np.float32), (1.6, 2.4)); s = np.clip(np.round(f(np.where(on, gl, 0)) / np.maximum(f(on), .05) * 9), 0, 4) / 4
    L = dry[..., :3] @ np.array([.3, .59, .11]); al = np.round(np.clip(dark + .10, 0, .62) * 12) / 12; col = np.array([30, 24, 20]) + np.array([44, 42, 40]) * s[..., None]
    pale = L * (1 - al) + (col @ np.array([.3, .59, .11])) * al > .80 * L; col[pale] = (30, 24, 20); al[L < 26] = 0; return col, al


def tone(dry, dark, gl, age):
    """The colour and strength of the film. Thatch: see satin. Stone, tile and plaster only get darker: a dull blue sheen where the sky lies on them, and a few glints no lighter than the dry stone (a pale shine there looks like frost)."""
    h, w = dark.shape
    if age == 1: return satin(dry, dark, np.clip(gl * 1.6, 0, .67))
    L = dry[..., :3] @ np.array([.3, .59, .11]); al = np.round(np.clip(dark + .06, 0, .58) * 10) / 10; g = gl * 1.6; soft = g.copy()
    for ax in (0, 1) * 4: soft = (np.roll(soft, 1, ax) + 2 * soft + np.roll(soft, -1, ax)) / 4
    step = np.clip(np.round(soft * 5), 0, 2) / 2; col = np.array([21, 22, 30]) + np.array([42, 45, 50]) * step[..., None]
    pale = L * (1 - al) + col @ np.array([.3, .59, .11]) * al > .80 * L; col[pale] = (21, 22, 30); al[L < 26] = 0      # joints and shadows stay as they are
    rng = np.random.default_rng(h * 7 + w); soft = soft + rng.random((h, w)) * .02; near = soft.copy()      # one highest place even where the shine is level
    for dy in range(-4, 5):
        for dx in range(-5, 6): near = np.maximum(near, np.roll(soft, (dy, dx), (0, 1)))
    spot = (soft >= near) & (soft > .26) & (L > 70) & (rng.random((h, w)) < .40); spot |= np.roll(spot, 1, 1) & (L > 70)      # two pixels side by side, few and unevenly strewn
    col[spot] = np.minimum(L * .86, 180)[spot, None] * np.array([.96, 1., 1.10]); al[spot] = .7
    return col, al


def make():
    import walls, wonders, houses, bld_hall, bld_military, bld_animals, age2, age3
    T = {'house': dict(fn=houses.house, size=2, up=170, side=120), 'house2': dict(fn=houses.house2, size=2, up=170, side=110), 'house3': dict(fn=houses.house3, size=2, up=170, side=130), 'town': dict(fn=bld_hall.town, size=bld_hall.HALLTILES, up=260, side=300), 'tower': dict(fn=bld_hall.tower, size=2, up=240, side=230),
         'barracks': dict(fn=bld_military.barracks, size=3, up=200), 'range': dict(fn=bld_military.archery, size=3, up=180), 'storehouse': dict(fn=bld_military.storehouse, size=2, up=180), 'stable': dict(fn=bld_animals.stable, size=3, up=200), 'elephantpen': dict(fn=bld_animals.elephantpen, size=4, up=240), **age2.THINGS, **age3.THINGS, **walls.THINGS, **wonders.THINGS}
    for n in ('hallcourt', 'age4', 'age4_war', 'bazaar', 'lookout', 'vidya', 'mill', 'siegeyard', 'tents'):
        if WHAT not in T:
            m = importlib.import_module(n); T.update({k: v for k, v in m.THINGS.items() if k not in T})
    t = T[WHAT]; e = json.load(open(os.path.join(SPR, 'manifest.json')))['buildings'][WHAT]; dry = np.array(Image.open(os.path.join(SPR, e['file'])).convert('RGBA')); age = int(WHAT[-1]) if WHAT[-3:-1] == '_a' else 1
    pa.rnd.seed(t.get('seed', 4)); n = t.get('size', 1); W = int(n * 64 + t.get('side', 90)); W += W % 2; up = t.get('up', 150); H = int(up + n * 16 + 40); H += H % 2; W, H, AX, AY = fit(W, H, W // 2 - 14, int(up))      # as in kit.run
    g = scene(W, H, AX, AY); s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 1; t['fn'](); g.hide_render = True
    s.render.resolution_x, s.render.resolution_y = W, H; a = emit('place', W, H, (('p', 2), ('n', 2), ('d', 0)), 1)
    x0, y0, w, h = AX - e['ax'], AY - e['ay'], e['w'], e['h']
    def cut(a):
        out = np.zeros((h, w, a.shape[2]), np.float32); b = a[max(0, y0):y0 + h, max(0, x0):x0 + w]; out[max(0, -y0):max(0, -y0) + b.shape[0], max(0, -x0):max(0, -x0) + b.shape[1]] = b; return out
    c = cut(a); hit = (dry[..., 3] > 250) & (c[..., 3] > .5); k = np.maximum(c[..., 3], .01); pz, nz = c[..., 0] / k, c[..., 1] / k
    match = hit.sum() / max(1, (dry[..., 3] > 250).sum()); print('fits its picture', round(float(match), 3))
    def drips():
        r = runs(pz, nz, hit & ~team_of(dry[..., :3].astype(float))) if match > .6 else []
        json.dump({'w': w, 'h': h, 'runs': [[x - e['ax'], y - e['ay'], l] for x, y, l in r]}, open(os.path.join(OUT, WHAT + '_wet.json'), 'w'), separators=(',', ':')); return r
    if sys.argv[3:] == ['eaves']: return print('done', WHAT, len(drips()))
    m = film(); s.cycles.max_bounces = 1; s.cycles.glossy_bounces = 1; G = cut(expose(m, W, H, int(os.environ.get('SAMPLES', 12)))); shine = G[..., 0]
    solid = dry[..., 3] > 250; L = dry[..., :3] @ np.array([.3, .59, .11]) / 255
    sky = np.clip((nz - .15) / .6, 0, 1); dark = .30 + .20 * sky; gl = (.62 if age == 1 else .85 if age == 2 else 1) * np.clip(shine - .36, 0, 1) * (.35 + .65 * sky) * (.40 + 1.5 * L)      # what is dark in the picture lies in a hollow
    col, al = tone(dry, dark, gl, 2 if WHAT.startswith('gate') else age)
    out = np.zeros((h, w, 4), np.uint8); out[solid, :3] = np.round(col[solid] / 8) * 8; out[solid, 3] = np.round(al[solid] * 255); team = team_of(dry[..., :3].astype(float)) & solid; out[team] = (20, 24, 34, 56)
    im = Image.fromarray(out); save_png(im, os.path.join(OUT, WHAT + '_wet.png'))
    R_ = drips()
    v = Image.new('RGBA', (w * 2, h), (88, 104, 56, 255)); D = colours(Image.fromarray(dry)); v.alpha_composite(D, (0, 0)); v.alpha_composite(D, (w, 0)); v.alpha_composite(im, (w, 0)); from PIL import ImageDraw; q = ImageDraw.Draw(v)
    for x, y, long in R_: q.point([(w + x, y + k) for k in range(0, long, 7)], fill=(150, 190, 220, 255))
    v.convert('RGB').save(os.path.join(OUT, WHAT + '_wetview.png')); print('done', WHAT, len(R_), os.path.getsize(os.path.join(OUT, WHAT + '_wet.png')))


def pack():
    p = os.path.join(SPR, 'wet.json'); all_ = json.load(open(p)) if os.path.exists(p) else {}
    for j in sorted(glob.glob(os.path.join(OUT, '*_wet.json'))): n = os.path.basename(j)[:-9]; all_[n] = json.load(open(j)); os.path.exists(j[:-4] + 'png') and shutil.copy(j[:-4] + 'png', os.path.join(SPR, 'wet_%s.png' % n))
    open(p, 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(all_[n], separators=(',', ':'))) for n in sorted(all_)) + '\n}\n'); print(len(all_), 'buildings')


if __name__ == '__main__':
    pack() if WHAT == 'pack' else make()
    for q in (TMP, TMP[:-3] + 'exr'):
        if os.path.exists(q): os.remove(q)
