"""The young rider anew for shot6.py: he lies forward over the horse's neck, head pushed out, teeth bared, the wind tears at his clothes. Into a folder of its own that also holds the other files of scene 5 (links will do):
    python act6.py ; python act6.py finish          POSES: python act6.py look out.png seconds...   his pose in clay (seconds since the scene began)"""
import sys, os, math; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..', 'drum', 'scene45'), os.path.join(_h, '..', 'drum')]
import seat as ST; import numpy as np
import lean
import ride1, hero, inspect
ride1.right = ST.right; src = inspect.getsource(ride1.main)
for a, b in (("(.475, .015, 1.715, 1)", "(*%r, 1)" % (lean.REIN,)), ("(13 + 1.8 * k * p(.50) + 3 * q) * f", "(30 + 2.4 * k * p(.50) + 4 * q) * f"), ("nod, turn = -17 - 1.6 * k * p(.55) - 3 * q, -7 - 9 * q", "nod, turn = -41 - 1.8 * k * p(.55) - 4 * q, -5 - 6 * q"), ("P.axis(n, X, nod * f); P.axis(n, Z, turn * f)", "P.axis(n, X, nod * f + {'neck01': 13, 'neck02': 4, 'head': -17}[n]); P.axis(n, Z, turn * f)"), ("'WIND', 5.", "'WIND', 15."), ("wd.field.noise = 1.6", "wd.field.noise = 5.")): assert a in src, a; src = src.replace(a, b)
hero.LOOK['ride5'] = {'eyebrows-left-down': .9, 'eyebrows-right-down': .9, 'nose-compression': .9, 'nose-left-dilatation': .8, 'nose-right-dilatation': .8, 'eye-left-slit': .45, 'eye-right-slit': .42, 'mouth-open': .30, 'mouth-upward-retraction': .55, 'mouth-depression': .8, 'mouth-depression-retraction': .5, 'mouth-eversion': .4, 'nose-left-elevation': .5, 'nose-right-elevation': .5, 'neck-platysma': .7}      # he shouts
def brows(k=float(os.environ.get('BROW', .75))):
    """the inner ends of his brows pulled down and together, the outer ends up, the lids under them pressed: no ready target does it"""
    import mh; old = mh.shape
    def shape(*a, **b):
        v = old(*a, **b)
        for sd, g in ((1, 'l'), (-1, 'r')):
            e = v[mh.group('helper-%s-eye' % g)].mean(0); n = v[:13380]; w = lambda x, z, sx, sz: np.exp(-((n[:, 0] - e[0] + sd * x) / sx) ** 2 - ((n[:, 2] - e[2] - z) / sz) ** 2) * (n[:, 1] < e[1] + .012)
            i, m, o = w(.020, .021, .012, .012), w(.0, .024, .014, .010), w(-.024, .020, .013, .011); n[:, 2] += k * (-.0105 * i - .0055 * m + .0045 * o); n[:, 0] -= k * sd * .0035 * i; n[:, 1] -= k * .0030 * i
        return v
    mh.shape = shape
if 'finish' in sys.argv: brows()
if 'LOOKS' in os.environ: hero.LOOK['ride5'] = eval(os.environ['LOOKS'])
def teeth():
    """the two rows of teeth of the same human base behind the parted lips; the head carries them like his eyes"""
    import bpy, common, mh, men; f = common.TMP + 'ride5.blend'; T = men.MEN['ride5']['shape']; T = dict(T, targets={**T['targets'], **{hero.EX + k: v for k, v in hero.LOOK['ride5'].items()}}); v = mh.shape(**T); D = np.load(common.TMP + 'ride5.npz'); M = D['bones'][0][[str(q) for q in D['names']].index('head')].astype(float); _, _, F, _, G = mh.load_obj(); bpy.ops.wm.open_mainfile(filepath=f)
    m = bpy.data.materials.new('teeth'); m.use_nodes = True; n = m.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (.36, .30, .21, 1); n.inputs['Roughness'].default_value = .28; n.inputs['Subsurface Weight'].default_value = .15; n.inputs['Subsurface Scale'].default_value = .002
    for nm in ('upper', 'lower'):
        q = [x for x, g in zip(F, G) if g == 'helper-%s-teeth' % nm]; i = sorted({k for x in q for k in x}); at = {k: j for j, k in enumerate(i)}; P = (v[i] + [0, 0, -.0008 if nm == 'lower' else -.0008]) @ M[:3, :3].T + M[:3, 3]; me = bpy.data.meshes.new('eye_teeth'); me.from_pydata(P.tolist(), [], [[at[k] for k in x] for x in q]); me.materials.append(m); me.shade_smooth(); bpy.context.scene.collection.objects.link(bpy.data.objects.new('eye_teeth_' + nm, me)); print('teeth', nm, len(i), P.mean(0).round(3), flush=True)
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('baldric', 'Sphere', 'hem', 'hs'))]      # no strap across his chest: bent forward it stood off like a stick; no sewn hem: the flying cloth came through it
    for o in bpy.data.objects:      # the hairs of the brows go with the skin under them, a little farther
        if o.type == 'CURVES' and o.name.startswith('brow'):
            A = o.data.attributes['position'].data; q = np.zeros(len(A) * 3, 'f'); A.foreach_get('vector', q); W = M @ np.eye(4); W = np.linalg.inv(M) @ np.array(o.matrix_world); P = q.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
            for sd, g in ((1, 'l'), (-1, 'r')): e = v[mh.group('helper-%s-eye' % g)].mean(0); x = (P[:, 0] - e[0]) * sd; k = (P[:, 0] * sd > 0); t = np.clip((x + .024) / .052, 0, 1); P[:, 2] += k * np.interp(t, [0, .25, .5, .75, 1], [-.0125, -.0115, -.0065, -.0005, .0015]); P[:, 0] -= k * sd * .003 * (1 - t); P[:, 1] -= k * .0022 * (1 - t)
            I = np.linalg.inv(W); A.foreach_set('vector', (P @ I[:3, :3].T + I[:3, 3]).astype('f').ravel()); o.data.update_tag()
    bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
def face(out):
    import bpy, common, json; bpy.ops.wm.open_mainfile(filepath=common.TMP + 'ride5.blend'); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in ('CAMERA', 'LIGHT')]; c = np.array([np.array(o.matrix_world.translation) if np.linalg.norm(o.matrix_world.translation) > .1 else np.mean([o.matrix_world @ q.co for q in o.data.vertices], 0) for o in sc.objects if o.name in ('eye_l0', 'eye_r0')]).mean(0); i = json.loads(sc['info'])['G'] if 'info' in sc else {}; fw = np.array(i.get('face', (0, -1, 0)), float); sd = np.cross(fw, (0, 0, 1)); sd /= np.linalg.norm(sd); print('eye', c, fw)
    common.light('AREA', 90, (1, .8, .55), tuple(c + fw * 1.5 + sd * 1.4 + np.array([0, 0, .5])), tuple(c), .6); common.light('AREA', 30, (.6, .75, 1), tuple(c + fw - sd * 1.5), tuple(c), 1.); common.shot(out, tuple(c + fw * .95 + sd * .3 + np.array([0, 0, -.05])), tuple(c + [0, 0, -.03]), 120, (480, 480), spp=14)
if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else ''
    if w == 'finish':
        import bpy, json, common; f = common.TMP + 'ride5_1.blend'; bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; I = json.loads(sc['info']); g = I['G']; d = np.array(g['gaze'], float) - g['eye']; print('GAZE', d.round(2), 'face', g['face']); d /= np.linalg.norm(d)
        if not I.get('low'): d = np.array(g['face'], float); d[2] -= float(os.environ.get('LOW', .30)); d /= np.linalg.norm(d); g['gaze'] = list(np.array(g['eye']) + d * 40); I['low'] = 1; sc['info'] = json.dumps(I); bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)      # his eyes on the enemy, not on the sky
        hero.finish('ride5'); teeth()
    elif w == 'teeth': teeth()
    elif w == 'face': face(sys.argv[2])
    elif w == 'look':
        cut = src[:src.index("    F0, F1, F2 = 1, 24,")].replace("if os.environ.get('PROBE'):", "if 0:") + "    LOOKER(take, arm, b, P)\n"
        def LOOKER(take, arm, b, P):
            import common, bpy; from PIL import Image; common.testlight(); T = [float(x) for x in sys.argv[3:]]; A = Image.new('RGB', (420 * len(T), 1040))
            for i, t in enumerate(T):
                I = take(t, 1); print(t, 'miss mm', np.array(I['miss'][:2]) * 1000); c = np.array(P.head('spine01'))
                for j, e in enumerate(((2.2, -3.0, .1), (-3.4, -.3, .2))): n = 'look%d%d.png' % (i, j); common.shot(n, tuple(c + e), tuple(c + [0, -.1, .05]), 60, (420, 520), spp=8); A.paste(Image.open(common.TMP + n).convert('RGB'), (i * 420, j * 520)); os.remove(common.TMP + n)
            A.save(sys.argv[2])
        ride1.LOOKER = LOOKER; exec(cut, ride1.__dict__); ride1.main()
    else: exec(src, ride1.__dict__); ride1.main()
