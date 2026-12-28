"""What is pressed on the map of the campaigns: the copper charter plate on its ring, with the royal seal of an elephant, that says Begin, and the leather tag of the ways back.
python3 tools/blender/camptools.py <folder> plate|tag   W=pixels SAMPLES=n -> begin_rest, begin_lit (the lamp is held over it), begin_blank (for any other word), tag .webp
Grants of land were cut into such plates for more than a thousand years: raised rims to save the writing, a hole, a ring, and the seal soldered to the ring."""
import os, sys, math
import numpy as np
import scipy.ndimage as nd
from PIL import Image, ImageDraw
folder, *want = sys.argv[1:]; sys.argv = [sys.argv[0], folder, 'camptools']
import bpy, desk, glyphs_title
from core import loft
from scenery import Nodes, surface, grand
from pavilion import noisy
from mathutils import Vector
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

lin = lambda c: np.array(desk.lin(c)[:3], np.float32); R = 620                       # points of the drawings to one unit


def paint(name, rough, soft=.0007):
    """Metal or leather by the painted colour of every point; the fourth channel of `at`: x metal, y rough, z how high."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.xyz(n.node('Attribute', 1, dict(attribute_name='at')))
    p = n.node('TexCoord', 3); n.put(b.inputs['Base Color'], n.node('Attribute', 0, dict(attribute_name='col'))); n.put(b.inputs['Metallic'], at[0]); n.put(b.inputs['Roughness'], n.math('ADD', at[1], n.math('MULTIPLY', n.math('SUBTRACT', n.noise(p, 9., 5), .5), rough))); desk.bump(n, b, n.noise(p, 60., 4), soft); return m


def sheet(X, Y, Z, col, metal, rough, m):
    o = surface(X, Y, Z, m, col); o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([metal, rough, Z], -1).astype(np.float32).ravel()); return o


def raster(shape, x0, y0, w, h):
    im = Image.new('L', (int(w * R), int(h * R))); d = ImageDraw.Draw(im); at = lambda q: [((a - x0) * R, (y0 + h - b) * R) for a, b in q]
    for p in (shape.geoms if hasattr(shape, 'geoms') else [shape]): d.polygon(at(p.exterior.coords), fill=255); [d.polygon(at(i.coords), fill=0) for i in p.interiors]
    return np.asarray(im) > 127


def pick(img, X, Y, x0, y0, h): return nd.map_coordinates(img, [(y0 + h - Y) * R, (X - x0) * R], order=1, mode='constant')


def word(text, high, gap):
    """The game's letters, cut as a scribe in copper cuts them: every upright begins with a nail-shaped stroke of the chisel."""
    _, chars, sh, kern = glyphs_title.design(); x, out, last = 0., [], None; stems = dict(B=(96,), E=(96,), I=(96,), N=(96, 574), G=())
    for ch in text:
        n = chars[ch]; q, d, adv = sh[n]; x += kern.get((last, n), 0); lo, _, hi, top = q.bounds; g = [q]
        for s in stems.get(ch, ()):
            s = min(s, hi - 60); g.append(Polygon([(s - 118, top + 52), (s - 20, top + 40), (s + 92, top + 58), (s + 40, top - 70), (s, top - 150), (s - 44, top - 64)]))
        out.append(affinity.translate(unary_union(g), x + d, 0)); x += adv + gap; last = n
    q = unary_union(out); k = high / 700; q = affinity.scale(q, k, k, origin=(0, 0)); a, b, c, d = q.bounds; return affinity.translate(q, -(a + c) / 2, -(b + d) / 2)


def elephant():
    """The beast of the seal, walking: the elephant of the old map, inflated to a relief."""
    from oldmap import curve
    A = lambda q: curve([(a, -b) for a, b in q], step=.03); back = A([(-1.0, -.25), (-1.02, -.72), (-.78, -1.12), (-.3, -1.24), (.18, -1.14), (.4, -1.05), (.58, -1.28), (.82, -1.3), (1.0, -1.08), (1.06, -.78), (1.12, -.42), (1.1, -.1), (1.2, .06), (1.36, .02)]); belly = A([(1.36, .12), (1.14, .20), (.94, .02), (.90, -.36), (.84, -.56), (.70, -.52), (.56, -.42)])
    legs = [A(q) for q in ([(.56, -.42), (.58, .0), (.66, .44), (.36, .46), (.28, .1), (.16, -.2)], [(.16, -.2), (-.1, -.12), (-.42, -.18)], [(-.42, -.18), (-.36, .12), (-.30, .46), (-.62, .46), (-.72, .14), (-.92, -.08), (-1.0, -.25)])]
    far = [Polygon([(.12, .3), (-.02, -.1), (-.10, -.46), (.14, -.46), (.24, -.1), (.34, .3)]), Polygon([(-.95, .3), (-.98, -.1), (-1.1, -.46), (-.86, -.46), (-.74, -.1), (-.6, .3)])]
    ear = Polygon(A([(.40, -1.02), (.18, -.86), (.14, -.5), (.32, -.30), (.52, -.48), (.58, -.84), (.40, -1.02)])); return Polygon([*back, *belly, *legs[0], *legs[1], *legs[2]]).buffer(0), unary_union(far), ear


def tube(path, r, m, seg=14):
    path = np.asarray(path, float); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, (0, 0, 1.)); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; v = np.cross(u, t); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); r = np.broadcast_to(r, len(path)); q = path[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); return surface(q[..., 0], q[..., 1], q[..., 2], m, closed=True)


def slab(A, B, r, seed, nx, ny, wob):
    """A plate beaten by hand: half sizes A, B, corners r; the net follows its soft edge. Returns X, Y and the distance from the edge."""
    s = np.sin(np.linspace(-1, 1, ny) * math.pi / 2) * .35 + np.linspace(-1, 1, ny) * .65; u, v = np.meshgrid(np.linspace(-1, 1, nx), s); y = v * B; k = np.clip((np.abs(y) - (B - r)) / r, 0, 1); half = A - r * (1 - np.sqrt(1 - k ** 2 * .985))
    X = u * (half + wob * noisy(v * 2.2 + 5 + (u > 0) * 7, u * 0 + 3, 1., seed, 3)); Y = y + v * wob * noisy(X * 1.5 + 9, u * 0 + (v > 0) * 5 + 2, 1., seed + 1, 3); e = np.minimum((1 - np.abs(u)) * half, (1 - np.abs(v)) * B); return X, Y, e


def scene(w, h, wide, samples):
    s = grand(w, h, samples, 'AgX - Medium High Contrast', .30, True); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = (0, 0, 6); c.data.type = 'ORTHO'; c.data.ortho_scale = wide; s.camera = c
    q = bpy.data.worlds.new('w'); s.world = q; q.use_nodes = True; n = Nodes(q.node_tree); b = next(i for i in n.N if i.type == 'BACKGROUND'); d = n.xyz(n.node('TexCoord', 0)); up = n.step(-.2, .9, n.math('ADD', n.math('MULTIPLY', d[1], .7), n.math('MULTIPLY', d[0], -.5))); n.put(b.inputs[0], n.mix(up, '#4a2c18', '#ffe2b8')); b.inputs[1].default_value = 1.25; return s


def lamp(s, at, power, c, size, kind='AREA'):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = desk.lin(c)[:3]; setattr(l, 'size' if kind == 'AREA' else 'shadow_soft_size', size); q = bpy.data.objects.new('l', l); s.collection.objects.link(q); q.location = at; q.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return l


def shoot(s, name, size):
    f = os.path.join(folder, '_' + name + '.png'); s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA'); im.save(os.path.join(folder, name + '.webp'), quality=88, method=6); os.remove(f); print(name, im.size, os.path.getsize(os.path.join(folder, name + '.webp')) // 1024, 'KB', flush=True)


def plate(text, w, samples):
    wide, high = 5.6, 1.72; s = scene(w, round(w * high / wide), wide, samples); fine = w / 1440; nx, ny = int(2300 * min(1, fine + .25)), int(720 * min(1, fine + .25)); mid = .42
    X, Y, e = slab(2.17, .70, .20, 3, nx, ny, .022); hole = np.hypot(X + 1.86, Y); beat = noisy(X * 2.9 + Y * 1.7 + 9, Y * 2.9 - X * 1.7 + 19, 1., 11, 3); dents = noisy(X * 4.1 - Y * 5.3 + 13, Y * 4.1 + X * 5.3 + 33, 1., 12, 2); warp = noisy(X * .8 + 4, Y * .8 + 4, 1., 13, 2)
    Z = .075 * np.sqrt(np.clip(1 - (1 - np.clip(e / .045, 0, 1)) ** 2, 0, 1)) + .050 * np.exp(-((e - .062) / .034) ** 2) + .0045 * beat + .0045 * np.maximum(0, dents) ** 1.5 + .03 * warp
    gold = np.zeros_like(Z); near = np.zeros_like(Z)
    if text:
        q = affinity.translate(word(text, .60, 74), .30, -.01); m = raster(q, -2.4, -.9, 4.8, 1.8); d = nd.distance_transform_edt(m) / R; o = nd.distance_transform_edt(~m) / R; d = nd.gaussian_filter(d, 1.2); cut = pick(d, X, Y, -2.4, -.9, 1.8); out = pick(o, X, Y, -2.4, -.9, 1.8)
        Z -= np.minimum(cut * 1.25, .078); Z += .012 * np.exp(-(out / .018) ** 2) * (cut < .002); gold = np.clip(cut / .006, 0, 1); near = np.exp(-out / .05) * (1 - gold)      # the chisel throws up a small burr
    Z -= .09 * (hole < .085); r_ = np.exp(-((hole - .105) / .02) ** 2); Z += .016 * r_
    n1, n2, n3 = noisy(X * 2.2 + 1, Y * 2.2 + 1, 1., 21, 5), noisy(X * 14 + 1, Y * 14 + 1, 1., 22, 4), noisy(X * 1.1 + 7, Y * 1.1 + 7, 1., 23, 3); high_ = np.clip((Z - nd.gaussian_filter(Z, 14)) * 26, -1, 1)
    col = lin('#c0744c')[None, None] * np.ones((*X.shape, 1), np.float32); mix = lambda a, c, k: a + (lin(c) - a) * np.clip(k, 0, 1)[..., None]
    col = mix(col, '#7d402a', .30 + 1.0 * n1); col = mix(col, '#f0b088', .30 * n2 + .75 * np.clip(high_, 0, 1)); green = np.clip(1.6 * n3 + .7 * n2 - .35, 0, 1) * np.clip(1.1 - e / .30, 0, 1) + .25 * near + .5 * np.exp(-hole / .12); col = mix(col, '#5d8f7a', .62 * green); col = mix(col, '#2e150c', 1.1 * np.clip(-high_, 0, 1) * (1 - gold)); col = mix(col, '#3a1a0e', .75 * near ** 2.2); col = mix(col, '#2e150c', (hole < .088) * 1.); col = mix(col, '#ffd884', gold)
    metal_ = np.clip(1 - .75 * green - .3 * np.clip(-high_, 0, 1), 0, 1) * (1 - gold) + .45 * gold; rough = (.43 + .25 * green + .10 * n1) * (1 - gold) + .30 * gold; cu = paint('copper', .22); o_ = sheet(X + mid, Y, Z, col, metal_, rough, cu)
    # the ring, through the hole and through the back of the seal
    ringm = desk.metal('ring', '#c98055', '#5c2b1a', .30, 24.); a = np.linspace(0, 2 * math.pi, 120, endpoint=False); rr = .40; cx = mid - 1.86 - rr; P = np.stack([cx + rr * np.cos(a), rr * .92 * np.sin(a) + .01, .13 - .16 * np.clip((np.cos(a) - .82) / .18, 0, 1) * (np.sin(a) < 0) + .03 * np.sin(a)], -1); P = np.vstack([P, P[:2]]); tube(P, .050, ringm)
    # the seal
    t, r = np.meshgrid(np.linspace(0, 2 * math.pi, 620), np.linspace(0, 1, 300)); SR = .56; edge = 1 + .012 * noisy(np.cos(t) * 2 + 5, np.sin(t) * 2 + 5, 1., 31, 2); x, y = r * SR * np.cos(t) * edge, r * SR * np.sin(t) * edge; near_, far, ear = elephant(); k = .275; put = lambda g: affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), -.03, -.10)
    def dome(g, top, soft): m = raster(put(g), -.7, -.7, 1.4, 1.4); return pick(nd.gaussian_filter(top * np.sqrt(np.clip(1 - (1 - np.clip(nd.distance_transform_edt(m) / R / soft, 0, 1)) ** 2, 0, 1)), 3.), x, y, -.7, -.7, 1.4)
    body = dome(near_, .060, .075); back_ = dome(far, .030, .035); er = dome(ear, .022, .03); mE = raster(put(ear), -.7, -.7, 1.4, 1.4); rim_ = pick(nd.gaussian_filter(np.exp(-((nd.distance_transform_edt(~mE)) / R / .010) ** 2), 1.5), x, y, -.7, -.7, 1.4) * (er < .004)
    h = .10 + .035 * np.exp(-((r - .95) / .035) ** 2) - .10 * np.clip((r - .972) / .028, 0, 1) ** 2; bead = np.maximum(0, 1 - ((((t * 44 / (2 * math.pi)) % 1 - .5) * 2 * math.pi * .80 * SR / 44) ** 2 + ((r - .80) * SR) ** 2) / .0165 ** 2); h += .024 * np.sqrt(bead); ground = np.exp(-((y + .245) / .010) ** 2) * (np.abs(x) < .34); h += .016 * ground
    h += np.maximum(body, back_) + er * (body > .01) - .016 * rim_ * (body > .01); eye_ = np.exp(-(((x + .03 - .83 * k) ** 2 + (y + .10 - .92 * k) ** 2) / .010 ** 2)); h -= .012 * eye_; h += .004 * noisy(x * 9 + 5, y * 9 + 5, 1., 33, 3)
    hi = np.clip((h - nd.gaussian_filter(h, 9)) * 30, -1, 1); c2 = lin('#b86c45')[None, None] * np.ones((*x.shape, 1), np.float32); sn = noisy(x * 5 + 2, y * 5 + 2, 1., 34, 4); c2 = mix(c2, '#8a4a2b', .3 + .7 * sn); c2 = mix(c2, '#eaa070', np.clip(hi, 0, 1) * .9 + 4 * np.clip(body - .02, 0, .1)); c2 = mix(c2, '#241008', np.clip(-hi, 0, 1) * 1.0); gr = np.clip(1.4 * sn - .1, 0, 1) * (body < .01) * (r > .5); c2 = mix(c2, '#5d8f7a', .5 * gr)
    sheet(x + cx - .30, y, h + .13, c2, np.clip(1 - .7 * gr - .3 * np.clip(-hi, 0, 1), 0, 1), .40 + .25 * gr, cu)
    lamp(s, (-3.2, 3.0, 3.4), 170., '#ffe0b4', 1.6); lamp(s, (3.6, 1.6, 2.2), 26., '#ffd9b0', 1.2); hot = lamp(s, (.6, 1.1, 1.5), 0., '#ffd089', .35)
    size = (1440, round(1440 * high / wide))
    if not text: shoot(s, 'begin_blank', size); return
    shoot(s, 'begin_rest', size); hot.energy = 40.; shoot(s, 'begin_lit', size)


def tag(w, samples):
    wide, high = 3.2, .62; s = scene(w, round(w * high / wide), wide, samples); X, Y, e = slab(1.36, .225, .07, 41, 1500, 280, .010); mid = .17; tip = np.clip((-X - 1.10) / .26, 0, 1); Y = Y * (1 - .62 * tip ** 1.3); e = e * (1 - .4 * tip); hole = np.hypot(X + 1.16, Y)
    grain = noisy(X * 26, Y * 26 + 9, 1., 42, 4); big = noisy(X * 3, Y * 3 + 9, 1., 43, 4); Z = .05 * np.sqrt(np.clip(1 - (1 - np.clip(e / .03, 0, 1)) ** 2, 0, 1)) + .006 * grain + .010 * big - .012 * np.exp(-((e - .048) / .010) ** 2) - .06 * (hole < .035)
    st = ((X * 15) % 1); sew = np.exp(-((e - .048) / .011) ** 4) * (np.abs(st - .5) < .33) * (np.abs(Y) > .10) * (X > -1.05); Z += .017 * sew; mix = lambda a, c, k: a + (lin(c) - a) * np.clip(k, 0, 1)[..., None]
    col = lin('#a4683e')[None, None] * np.ones((*X.shape, 1), np.float32); col = mix(col, '#7a4425', .30 + .8 * big); col = mix(col, '#b67a4c', .35 * grain + .10); col = mix(col, '#3c1c0e', 1.1 * np.exp(-e / .020)); col = mix(col, '#e6cf9f', sew); le = paint('leather', .15, .0016); sheet(X + mid, Y, Z, col, 0 * X, .52 + 0 * X + .1 * big, le)
    br = desk.metal('eyelet', '#d3a04e', '#6a4a22', .25, 60.); a = np.linspace(0, 2 * math.pi, 48); tube(np.stack([mid - 1.16 + .050 * np.cos(a), .050 * np.sin(a), .055 + 0 * a], -1), .016, br)
    c = bpy.data.materials.new('cord'); c.use_nodes = True; next(q for q in c.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin('#7e1c0e'), 1); t = np.linspace(0, 1, 90); mx = mid - 1.16
    for side in (-1, 1): core_ = np.stack([mx - .40 * np.sin(t * math.pi / 2), side * (.012 + .095 * np.sin(t * math.pi) ** .8 * (1 - .25 * t)) , .075 + .02 * np.sin(t * math.pi)], -1); [tube(core_ + .011 * np.stack([0 * t, np.cos(t * 46 + q), np.sin(t * 46 + q)], -1), .012, c, 8) for q in (0, 2.1, 4.2)]
    lamp(s, (-2.2, 2.4, 2.4), 95., '#ffe0b4', 1.2); shoot(s, 'tag', (800, 155))


W, S = int(os.environ.get('W', 1440)), int(os.environ.get('SAMPLES', 32))
if 'plate' in want: plate('BEGIN', W, S)
if 'blank' in want: plate('', W, S)
if 'tag' in want: tag(min(W, 1200), S)
