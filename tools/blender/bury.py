"""Old bones settle into the ground: the figure sinks, loose earth heaps over it and grass starts to grow through."""
from core import *
SINK = {'elephant': (.07, .12), 'horseman': (.05, .085), 'chariot': (.05, .085), 'warelephant': (.07, .12), 'ashoka': (.05, .085), **{k: (.05, .085) for k in ('rajput', 'ghuridarcher', 'ghuridlancer', 'prithviraj', 'savar', 'cannon')}}      # how deep, for the last two stages; people: below


def soft(n, seed):
    """Smooth random field of n x n in 0..1."""
    r = np.random.default_rng(seed); out = np.zeros((n, n))
    for cells, w in ((7, .5), (17, .3), (41, .2)): out += w * np.array(Image.fromarray(r.random((cells, cells)).astype(np.float32)).resize((n, n), Image.BICUBIC))
    return (out - out.min()) / (out.max() - out.min())


def bury(kind, stage, ground):
    """stage 0 or 1. Returns a function that puts everything back."""
    D = SINK.get(kind, (.035, .07))[stage]; cam = bpy.context.scene.camera; bpy.context.view_layer.update(); P = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render and o != ground and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); m = np.array(o.matrix_world); P.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    P = np.concatenate(P); P = P[P[:, 2] > .012]; lo, hi = P[:, :2].min(0) - .5, P[:, :2].max(0) + .5; step = .014 if kind not in SINK else .022
    n = int(max(hi - lo) / step) + 1; g = np.zeros((n, n), np.float32); ij = ((P[:, :2] - lo) / step).astype(int); g[ij[:, 1], ij[:, 0]] = 255; tall = np.zeros((n, n), np.float32); np.maximum.at(tall, (ij[:, 1], ij[:, 0]), P[:, 2])
    heap = np.array(Image.fromarray(np.clip(tall * 170, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.10 / step)), float) / 170      # big carcasses gather more earth
    fat = lambda r: np.array(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(r / step)), float) / 255
    near = np.minimum(1, fat(.05) * 1.6 + fat(.11) * 1.5); bump, patch = soft(n, 5 + stage), soft(n, 11)
    h = D + (.012 + .045 * (1 + stage) * (1 if kind not in SINK else 1.7)) * near * bump ** 1.3 + (.30, .52)[stage] * np.clip(heap - .16, 0, .10 if kind == 'chariot' else .5) * (.6 + .8 * bump); keep = near + .35 * fat(.2) > .20 + .55 * patch + .10 * (soft(n, 23) - .5)
    r = np.random.default_rng(3); fine = r.random((n, n)); damp = np.clip(patch * 1.2 - .1, 0, 1)
    A, B, C = (np.array(lin(c)) for c in ('#3a2a1c', '#5f4730', '#85694a')); col = A + (B - A) * damp[..., None] + (C - B) * (np.clip(bump - .35, 0, 1) * 1.2 * fine)[..., None]
    v = [(lo[0] + x * step, lo[1] + y * step, h[y, x] + (fine[y, x] - .5) * step * .5) for y in range(n) for x in range(n)]
    f = [(y * n + x, y * n + x + 1, (y + 1) * n + x + 1, (y + 1) * n + x) for y in range(n - 1) for x in range(n - 1) if keep[y:y + 2, x:x + 2].all()]
    new = [mesh(v, f, mat('#ffffff', 1, vcol=True), cols=col.reshape(-1, 3))]
    spots = np.argwhere(keep & (near > .3)); rim = np.argwhere(~keep & (near > .10)); at = lambda q: Vector((lo[0] + q[1] * step, lo[1] + q[0] * step, h[q[0], q[1]]))
    for q in spots[r.choice(len(spots), 26)]: s = r.uniform(.010, .026); new.append(ball(s, mat('#54402b' if r.random() < .7 else '#8d8272', 1), None, at(q), (1, 1.2, .7), seg=6))      # clods and pebbles
    v, f, c = [], [], []
    for q in np.concatenate([rim[r.choice(len(rim), 10 + 12 * stage)], spots[r.choice(len(spots), 14 * stage)]]).astype(int):      # tufts, more of them later on
        o = at(q)
        for _ in range(5):
            a = r.uniform(0, 6.28); L = r.uniform(.05, .11) * (1.3 if kind in SINK else 1); lean = Vector((math.cos(a), math.sin(a), 0)) * L * .55; w = Vector((-math.sin(a), math.cos(a), 0)) * .009; b = o + Vector((r.uniform(-.02, .02), r.uniform(-.02, .02), -.01)); k = len(v)
            v += [b - w, b + w, b + lean * .4 + w * .8 + Vector((0, 0, L * .7)), b + lean * .4 - w * .8 + Vector((0, 0, L * .7)), b + lean + Vector((0, 0, L))]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
            t = r.random(); c += [mixed(lin('#3f6a22'), lin('#a3a548'), t)] * 5
    new.append(mesh(v, f, mat('#ffffff', .9, vcol=True), cols=c, smooth=False))
    m = bpy.data.materials.get('hole')
    if not m:
        m = bpy.data.materials.new('hole'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); m.node_tree.links.new(N.new('ShaderNodeHoldout').outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    new.append(mesh([(-9, -9, D - .004), (9, -9, D - .004), (9, 9, D - .004), (-9, 9, D - .004)], [(0, 1, 2, 3)], m)); new[-1].visible_shadow = new[-1].visible_diffuse = False       # hides all that lies below the earth
    for o in new: o['earth'] = 1      # the heap casts no contact shadow of its own (pixel_art.touch)
    cam.location.z += D; ground.location.z = D

    def undo():
        cam.location.z -= D; ground.location.z = 0
        for o in new: bpy.data.objects.remove(o)
    return undo
