"""The egrets that cross the start screen: one whole flight of a flock in 3D, seen with the eye, the sun and the air of pavilion.py (the numbers below are its own), without anything behind it.

    THREADS=2 python3 tools/blender/start_flock.py <outdir> wide:0-95        pictures 0 to 95 of the flight (24 a second); `wide` alone: all; tall: the upright screen; wide:0,40,80: only these
    python3 tools/blender/start_flock.py <outdir> wide:places                 only flock_wide.json: where each window belongs. No rendering
Writes flock_wide-0000.png and on: a small window that goes along with the flock, transparent. tools/pack_flock.py makes sheets for js/startview.js out of them.

Eleven birds in an uneven line, wing beat and rest running from the first to the last. The down stroke is quick and with the wing at full length, on the way up the wrist leads and the hand hangs half closed;
the body is lifted by the down stroke; when a bird rests, its wings lie stretched out nearly flat. Every picture is the mean of moments within half a picture's time: that is the blur of the wings.
"""
import sys, os, math, json
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import numpy as np
TAU = 2 * math.pi; FPS = 24; MOMENTS = int(os.environ.get('MOMENTS', 4)); SPAN = 1.45 / 1.26      # makes the bird below 1.45 m from tip to tip
# half: how far one sees to each side at distance 1; rise: share above the horizon; sun: where it stands; way: (x, y, height above the eye) of the first bird; pic: size of the picture the windows belong to
VIEW = dict(wide=dict(half=.70, rise=.40, sun=(-12., 5.8), pic=(2560, 1440), way=((-42, 64, 5.3), (-15, 50, 4.2), (14, 45, 4.3), (48, 52, 6.4)), secs=9.),
            tall=dict(half=.42, rise=.37, sun=(-9.5, 6.5), pic=(1440, 2560), way=((-27, 62, 7.4), (-8, 50, 6.0), (10, 47, 5.7), (30, 56, 6.9)), secs=7.))
r_ = np.random.default_rng(11)
# how far behind the first and how far to the side each flies (metres): one long arm, one short, no two gaps alike
ARM = [(0, 0), (1.7, -1.1), (2.6, 1.5), (4.3, -2.0), (5.9, 2.6), (7.0, -3.3), (9.2, -4.0), (8.6, 3.9), (11.2, -5.2), (13.6, -5.8), (15.5, -7.2)]
LAG = [0, .17, .26, .43, .55, .66, .86, .80, 1.05, 1.27, 1.45]; BIRD = [dict(back=b, side=s, lag=l, f=2.62 + .10 * r_.uniform(-1, 1), q=r_.uniform(0, TAU, 8), k=r_.uniform(.94, 1.05), up=r_.uniform(-.45, .35)) for (b, s), l in zip(ARM, LAG)]
RESTS = [(2.5, 1.0, .0), (5.4, 1.2, .15), (8.2, 1.0, .1)]                      # when the first bird rests its wings, for how long; the others follow, some not at all

def egret(pose):
    """The egret of fowl.py with the longer wings it needs in the air, and legs that reach only a little past the tail."""
    import fowl; S = dict(fowl.BIRDS['egret']); S['wing'] = dict(S['wing'], len=.56, chord=.170, slim=.056); v, f, c = fowl.build('egret', S, pose).done(); v = [q.copy() for q in v]
    for q in v:
        if len(q): x = q[:, 0]; k = (x < -.20) & (abs(q[:, 1]) < .05); x[k] = -.20 + (x[k] + .20) * .62
    return v, f, c


ease = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
def spline(P, n=60):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*o, P[-1:]])


def bird(v, i, t):
    """Where bird i is at t seconds: (place, heading, pitch, roll) and the pose for fowl.build."""
    b = BIRD[i]; P = v['path']; S = v['dist']; q = b['q']; w = lambda k, T, a: a * math.sin(TAU * t / T + q[k]); far = b['back'] + w(0, 7.3, .22) + w(1, 4.1, .10); s = v['speed'] * t - far; at = np.array([np.interp(s, S, P[:, j]) if s > 0 else P[0, j] + (P[1, j] - P[0, j]) / (S[1]) * s for j in range(3)])
    s2 = s + 2.; a2 = np.array([np.interp(max(s2, .01), S, P[:, j]) for j in range(3)]); a1 = np.array([np.interp(max(s2 - 2, 0), S, P[:, j]) for j in range(3)]); d = (a2 - a1) / np.linalg.norm(a2 - a1); left = np.array((-d[1], d[0], 0.)); left /= np.linalg.norm(left)
    drift = w(2, 6.1, .20) + w(3, 3.7, .08); at = at + left * (b['side'] + drift) + np.array((0, 0, b['up'] + w(4, 5.3, .22) + w(5, 3.1, .07)))
    e = 1.; late = b['lag'] * .55
    for k, (t0, n, _) in enumerate(RESTS):
        if (i * 7 + k * 5) % 4 == 3: continue                             # this one beats on
        u0 = t0 + late + .12 * math.sin(q[6] + k); n = n * (1 + .25 * math.sin(q[7] + 2 * k)); e = min(e, 1 - ease((t - u0) / .28) * ease((u0 + n - t) / .34))
    p = (b['f'] * t - b['lag'] + .10 * math.sin(TAU * t / 8.7 + q[7])) % 1; D = .46; down = p < D; u = p / D if down else (p - D) / (1 - D); c = math.cos(math.pi * u) if down else -math.cos(math.pi * u); m = math.sin(math.pi * u)
    power = (1 + .10 * math.sin(TAU * t / 3.3 + q[1])) * e; arm = 7 + 31 * c; hand = 15 * m if down else -34 * m ** .8; back = 2 if down else 2 + 20 * m; shut = 0. if down else .70 * m
    pose = dict(flap=(6 * (1 - e) + arm * power if e < 1 else arm * power, -7 * (1 - e) + hand * power, 5 * (1 - e) + back * e), shut=shut * e, tilt=1.5 + 2.2 * math.sin(TAU * (p - .02)) * e, neck=[(.075, .014), (.118, -.010), (.118, .030), (.098, .052), (.118, .060), (.140, .052)], pitch=-3)
    lift = -.055 * math.cos(TAU * (p - .17)) * power - .05 * (1 - e); at = at + np.array((0, 0, lift)); a3 = np.array([np.interp(max(s2 + 4, .02), S, P[:, j]) for j in range(3)]) - a2; a0 = a1 - np.array([np.interp(max(s2 - 6, 0), S, P[:, j]) for j in range(3)]); om = (math.atan2(a3[1], a3[0]) - math.atan2(a0[1], a0[0])) / (6 / v['speed']) if s2 > 6 and np.linalg.norm(a3) > .1 else 0.; bank = math.degrees(math.atan(v['speed'] * om / 9.81)); roll = math.degrees(-.9 * (w(2, 6.1, .20) * .55)) + w(6, 4.7, 2.5) - 2.2 * bank; return at, math.degrees(math.atan2(d[1], d[0])), math.degrees(math.asin(d[2])), roll, pose      # a bird that turns leans into the turn


def ready(name):
    v = dict(VIEW[name]); P = spline(v['way']); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); last = max(b['back'] for b in BIRD); v.update(path=P, dist=S, speed=(S[-1] + last * .0) / v['secs'], name=name, n=round(v['secs'] * FPS)); W, H = v['pic']; v['f'] = W / 2 / v['half']; v['zero'] = v['rise'] * H
    px = lambda a: (W / 2 + a[0] / a[1] * v['f'], v['zero'] - a[2] / a[1] * v['f']); B = []
    for k in range(v['n']):
        q = np.array([(*px(a := bird(v, i, k / FPS)[0]), .9 / a[1] * v['f']) for i in range(len(BIRD))]); B.append(((q[:, 0] - q[:, 2]).min(), (q[:, 0] + q[:, 2]).max(), (q[:, 1] - q[:, 2]).min(), (q[:, 1] + q[:, 2]).max()))
    B = np.array(B); w, h = (int(math.ceil(q / 8) * 8) for q in ((B[:, 1] - B[:, 0]).max(), (B[:, 3] - B[:, 2]).max())); v['cell'] = (w, h); v['at'] = [(round((a + b) / 2 - w / 2), round((c + d) / 2 - h / 2)) for a, b, c, d in B]; return v


def turn(yaw, pitch, roll):
    y, p, r = (math.radians(q) for q in (yaw, -pitch, roll)); c, s = math.cos, math.sin; return np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]) @ np.array([[c(p), 0, s(p)], [0, 1, 0], [-s(p), 0, c(p)]]) @ np.array([[1, 0, 0], [0, c(r), -s(r)], [0, s(r), c(r)]])


def feathers():
    """White feathers: a little light comes through them, so a wing against the sun glows at its edge."""
    import bpy; m = bpy.data.materials.new('egret'); m.use_nodes = True; t = m.node_tree; L = t.links; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; g = t.nodes.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs['Scale'].default_value = float(os.environ.get('WHITE', .92)); L.new(a.outputs[0], g.inputs[0]); L.new(g.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8
    s = t.nodes.new('ShaderNodeBsdfTranslucent'); L.new(g.outputs[0], s.inputs[0]); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = float(os.environ.get('GLOW', .30)); o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], x.inputs[1]); L.new(s.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m


def scene(v):
    import scenery as Y; from scenery import grand, eye, sky, haze, R, Vector; import bpy
    W, H = v['pic']; grand(W, H, int(os.environ.get('SAMPLES', 32)), clear=True); s = bpy.context.scene; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 4; s.cycles.transmission_bounces = 3
    eye((0, 0, 1.75), v['half'], v['rise'], W, H); sky(*v['sun'], 7., '#ffcb98', '#4a78a6', '#a9bac4', '#ecd6b4', '#ffbe78', .50, '#fbe6cc', '#8d99a6', 1., 1.2, 3.); d = Vector((math.sin(R(-46)) * math.cos(R(13)), math.cos(R(-46)) * math.cos(R(13)), math.sin(R(13))))
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for nm, to, e, c in (('bounce', (0, 0, -1), float(os.environ.get('FILL', .8)), '#ffd9a8'), ('back', (.35, -.9, .25), float(os.environ.get('BACK', 1.4)), '#ffe2c0')):      # light thrown up by the bright sand and water below, and by the lit land behind the eye
        if e: l = bpy.data.lights.new(nm, 'SUN'); l.energy = e; l.color = Y.lin(c); l.angle = R(40); o = bpy.data.objects.new(nm, l); s.collection.objects.link(o); o.rotation_euler = Vector(to).to_track_quat('Z', 'Y').to_euler()
    m = feathers(); haze(4600., '#9fabbb', '#f0cda2', 60., -62., 16., .30, .66, focus=6.); return m


def draw(out, v, which):
    import bpy, time; from core import mesh; from PIL import Image
    m = scene(v); s = bpy.context.scene; W, H = v['pic']; w, h = v['cell']; r = s.render; r.use_border = r.use_crop_to_border = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; tmp = os.path.join(out, '_px%d.png' % os.getpid())
    for k in which:
        f = os.path.join(out, 'flock_%s-%04d.png' % (v['name'], k)); x, y = v['at'][k]
        if os.path.exists(f): continue
        t0 = time.time(); acc = np.zeros((h, w, 4))
        # the window may hang over the edge of the picture: what is outside stays empty
        a, b, c, d = max(0, x), min(W, x + w), max(0, y), min(H, y + h)
        if b - a > 2 and d - c > 2:
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (a + .01) / W, (b + .01) / W, 1 - (d - .01) / H, 1 - (c - .01) / H
            for j in range(MOMENTS):
                t = (k + (j + .5) / MOMENTS * .5) / FPS; new = []
                for i in range(len(BIRD)):
                    at, yaw, pitch, roll, pose = bird(v, i, t); u, F, C = egret(pose); T = turn(yaw, pitch, roll) * SPAN * BIRD[i]['k']; new += [mesh(u[q] @ T.T + at + (0, 0, 1.75), F[q], m, cols=C[q]) for q in range(len(u)) if len(F[q])]
                s.cycles.seed = 7 + k * MOMENTS + j; r.filepath = tmp; bpy.ops.render.render(write_still=True); q = np.asarray(Image.open(tmp).convert('RGBA'), float) / 255; hh, ww = min(d - c, q.shape[0]), min(b - a, q.shape[1]); q = q[:hh, :ww]; acc[c - y:c - y + hh, a - x:a - x + ww] += np.dstack([q[..., :3] * q[..., 3:], q[..., 3]]) / MOMENTS
                for o in new: e = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(e)
        al = acc[..., 3:]; Image.fromarray((np.dstack([np.where(al > 1e-4, acc[..., :3] / np.maximum(al, 1e-4), 0), al]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f); print('flock', k, round(time.time() - t0, 1), 's', flush=True)
    os.path.exists(tmp) and os.remove(tmp)


if __name__ == '__main__':
    out = sys.argv[1]; n, _, q = sys.argv[2].partition(':'); os.makedirs(out, exist_ok=True); v = ready(n); sys.argv = [sys.argv[0], out, 'egret']      # fowl.py reads these
    json.dump(dict(view=n, picture=v['pic'], cell=v['cell'], fps=FPS, count=v['n'], at=v['at']), open(os.path.join(out, 'flock_%s.json' % n), 'w')); print(n, 'cell', v['cell'], 'pictures', v['n'], 'speed', round(v['speed'], 1), 'm/s')
    if q != 'places': draw(out, v, range(v['n']) if not q else [int(a) for a in q.split(',')] if ',' in q or '-' not in q else range(int(q.split('-')[0]), min(v['n'], int(q.split('-')[1]) + 1)))
