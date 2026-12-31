"""A clay pot with a fire in it in each domed pavilion of the Royal Hall, lit while it rains (js/pots.js). Pot and flame are cut out by the building itself, so posts
and parapets stand before them; the building's own picture is not touched. The flame is the game's own simulated one (assets/sprites/fireC.png).

    python3 tools/blender/pots.py <outdir> sabha_a3 | sabha_a4     -> pots_town_a3.png / .json (group "pots"; the game draws the hall as town[_aN] with the sabha pictures)"""
import sys, os, json, math
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if sys.argv[1] == '--list':      # pots.py --list <dir>: copies the sheets into assets/sprites and enters them in the manifest
    import glob, shutil; p = os.path.join(ROOT, 'assets', 'sprites', 'manifest.json'); raw = open(p).read(); m = json.loads(raw)
    for j in sorted(glob.glob(os.path.join(sys.argv[2], 'pots_*.json'))): e = json.load(open(j)); m.setdefault('pots', {})[e.pop('name')] = e; shutil.copy(j[:-4] + 'png', os.path.dirname(p))
    open(p, 'w').write(json.dumps(m, indent=1) + ('\n' if raw.endswith('\n') else '')); sys.exit()
import hallcourt as HC
from kit import *
import core
from core import OUT, WHAT, TMP
from bpy_extras.object_utils import world_to_camera_view
import age3, age4
SPOTS = []
_p, _c = age3.pavilion, age4.chhatri
def pav(S, x, y, z, r=.22, h=.56, *a, **k): SPOTS.append((x, y, z, r)); return _p(S, x, y, z, r, h, *a, **k)
def cha(S, x, y, z, r=.20, h=.46, *a, **k):
    SPOTS.append((x, y, z, r))
    if PICK: k['rail'] = 0      # for the cut-out only: the low lattice of the Shahi pavilions would hide pot and flame
    return _c(S, x, y, z, r, h, *a, **k)
age3.pavilion, age4.chhatri = pav, cha
# world offsets: what is built by town() is moved after it is built, so the positions are read from the finished scene (see moved() in hallcourt.py)
_moved = HC.moved
def moved(fn, dx, dy):
    n = len(SPOTS); r = _moved(fn, dx, dy); SPOTS[n:] = [(x + dx, y + dy, z, q) for x, y, z, q in SPOTS[n:]]; return r
HC.moved = moved
FIRE = .85      # the flame's size beside that of the game's small fire
PICK = os.environ.get('NORAIL')


def main():
    t = HC.THINGS[WHAT]; core.rnd.seed(t.get('seed', 4)); n = t['size']; W = int(n * 64 + t['side']); W += W % 2; up = t['up']; Hh = int(up + n * 16 + 40); Hh += Hh % 2; W, Hh, AX, AY = fit(W, Hh, W // 2 - 14, int(up))
    g = scene(W, Hh, AX, AY); t['fn'](); s = bpy.context.scene; bpy.context.view_layer.update()
    cam = s.camera
    def px(p): q = world_to_camera_view(s, cam, Vector(p)); return q.x * W, (1 - q.y) * Hh
    lift = .05 if WHAT.endswith('a4') else .03      # above the floor of the pavilion
    spots = [(x, y, z + lift, r) for x, y, z, r in SPOTS if .12 <= r <= .34]
    print('pavilions', [(round(x, 2), round(y, 2), round(z, 2), r, [round(v) for v in px((x, y, z))]) for x, y, z, r in spots])
    keep = os.environ.get('KEEP')
    if keep: spots = [spots[int(i)] for i in keep.split(',')]
    old = set(bpy.data.objects)
    clay = mat('#a4512c', .85, noise=.2, scale=9); dark = mat('#2a160c', 1); ember = mat('#ff7a1c', 1)
    for x, y, z, r in spots:
        prof = [(.052, 0), (.088, .035), (.098, .075), (.080, .115), (.064, .130), (.082, .148)]
        seg = 16; v = [(x + a * math.cos(2 * math.pi * k / seg), y + a * math.sin(2 * math.pi * k / seg), z + b) for a, b in prof for k in range(seg)]
        mesh(v, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)] + [tuple((len(prof) - 1) * seg + i for i in range(seg))], clay)
    pots = [o for o in bpy.data.objects if o not in old]
    for o in bpy.data.objects:
        if o.type not in ('LIGHT', 'CAMERA') and o not in pots: o.is_holdout = True
    g.hide_render = True
    def render():
        a = shot(W, Hh); SS = core.SS; return a.reshape(Hh, SS, W, SS, 4).mean((1, 3))
    A = render()
    for o in pots: o.hide_render = True
    # where a flame over each pot can be seen: a card across the line of sight, cut out by the building
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); side = Vector((-fwd.y, fwd.x, 0)).normalized() * -.14
    white = bpy.data.materials.new('card'); white.use_nodes = True; T = white.node_tree.nodes; T.clear(); o_, e = T.new('ShaderNodeOutputMaterial'), T.new('ShaderNodeEmission'); white.node_tree.links.new(e.outputs[0], o_.inputs[0])
    for x, y, z, r in spots:
        c = Vector((x, y, z + .12)); mesh([tuple(c - side), tuple(c + side), tuple(c + side + Vector((0, 0, .46))), tuple(c - side + Vector((0, 0, .46)))], [(0, 1, 2, 3)], white)
    M = render()[..., 3] / 255
    if os.path.exists(TMP): os.remove(TMP)
    fx = json.load(open(os.path.join(ROOT, 'assets', 'sprites', 'manifest.json')))['effects']['fireC']; sheet = Image.open(os.path.join(ROOT, 'assets', 'sprites', fx['file'])).convert('RGBA')
    N = 15; TW, TH = 60, 68; MX, MY = 30, 54      # one tile for each pot; where the foot of the pot is in it
    out = Image.new('RGBA', (TW * (N + 1), TH * len(spots))); at = []
    full = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8), 'RGBA')
    for j, (x, y, z, r) in enumerate(spots):
        fx0, fy0 = px((x, y, z)); ox, oy = int(round(fx0)) - MX, int(round(fy0)) - MY
        pot = full.crop((ox, oy, ox + TW, oy + TH)); bx, by = px((x, y, z + .14))
        mask = M[oy:oy + TH, ox:ox + TW]
        out.paste(pot, (0, j * TH))
        for f in range(N):
            k = (2 * f + 11 * j) % fx['n']; fr = sheet.crop((k % fx['cols'] * fx['w'], k // fx['cols'] * fx['h'], (k % fx['cols'] + 1) * fx['w'], (k // fx['cols'] + 1) * fx['h']))
            fr = fr.resize((round(fx['w'] * FIRE), round(fx['h'] * FIRE)), Image.LANCZOS)
            layer = Image.new('RGBA', (TW, TH)); layer.paste(fr, (round(bx - ox - fx['ax'] * FIRE), round(by - oy - fx['ay'] * FIRE)), fr)
            a = np.array(layer).astype(float); a[..., 3] *= mask
            tile = pot.copy(); tile.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA')); out.paste(tile, ((f + 1) * TW, j * TH))
        at.append([int(round(fx0)) - AX, int(round(fy0)) - AY])      # the pot's foot, from the building's anchor, in sheet pixels
    name = 'town' + WHAT[len('sabha'):]
    out.save(os.path.join(OUT, 'pots_%s.png' % name), optimize=True)
    json.dump({'name': name, 'file': 'pots_%s.png' % name, 'pixel': DENS, 'n': N, 'w': TW, 'h': TH, 'ax': MX, 'ay': MY, 'at': at}, open(os.path.join(OUT, 'pots_%s.json' % name), 'w'))
    print('done', name, len(spots))


main()
