"""More ways to lie for the fallen horsemen, so that a field after a charge is not one picture many times over.

    python3 tools/blender/fallen.py <out> <unit>:<dir>[:<frames>]     both ways (a: flung out at the gallop, the rider thrown ahead; b: over on its other side, legs drawn up, the rider off over the tail) seen from one side
    python3 tools/blender/fallen.py <out> sheet:<unit>                packs all 8 directions into assets/sprites/<unit>_fallen.png and adds them to the unit in manifest.json
Units: savar, rajput, marathahorse. The first three moments of the fall are the old ones; then five of the fall and five of the dead for each way: the game chooses (js/sprites.js, FALLS).
The unit's own script draws, only the poses are other ones. If a unit is packed afresh by its own script, run sheet:<unit> here again afterwards."""
import os, runpy, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
OUT, JOB = sys.argv[1], sys.argv[2].split(':'); WAY = os.environ.get('WAY')
SCRIPT = lambda who: os.path.join(HERE, 'maratha.py' if who == 'marathahorse' else 'pixel_art.py')
FIRST = 3      # the first moment of the fall that differs

# How the horse lies: degrees as in horse.collapse; turn: the whole horse on the ground; bones: what changes when only bones are left.
# land: where the rider comes to rest (ahead, left); throw: his way there; lies: his pose; arm: his weapon (ahead, left, turned)
WAYS = {
    'a': dict(horse=dict(roll=94, neck=27, head=26, side=4, tail=30, y=.06, turn=15, legs=dict(FL=(44, 6, -16, -10), FR=(34, 34, -104, -40), RL=(-34, -4, 6, -16), RR=(26, -34, 22, -14)), spread=dict(FL=-12, FR=10, RL=-14, RR=8)),
              land=(.98, -.62), throw=((3, (.30, -.10, 1.10), (12, 48, 0)), (4, (.72, -.36, .82), (26, 80, -6)), (5, (.94, -.56, .24), (8, 96, -8))),
              lies=dict(sp=2, pitch=90, sy=6, roll=0, x=0, head=-4, hy=48, aR=(8, 142, 0), eR=38, aL=(4, 66, 0), eL=62, hL=(4, 26), kL=34, hR=(-2, 12), kR=8, tw=(-90, 90, 0, 0), loose=1), arm=(1.55, -1.02, 64)),
    'b': dict(horse=dict(roll=-86, neck=-22, head=10, side=24, tail=8, y=-.06, turn=-14, legs=dict(FL=(8, 26, -70, -30), FR=(30, 46, -128, -34), RL=(14, -34, 28, -14), RR=(34, -52, 40, -4)), spread=dict(FL=4, FR=13, RL=4, RR=12)),
              land=(-1.02, .30), throw=((3, (-.22, .02, 1.08), (0, -34, 0)), (4, (-.62, .16, .84), (0, -66, 8)), (5, (-.94, .28, .24), (4, -84, 14))), pool=(.12, .16),
              lies=dict(sp=4, pitch=-90, sy=0, roll=0, x=0, head=8, hy=-38, aR=(4, 72, 0), eR=62, aL=(-2, 128, 0), eL=20, hL=(20, 14), kL=70, hR=(2, 8), kR=14, tw=(70, -90, 40, 50), loose=1), arm=(-1.10, -.55, -24)),
}


def patch(way):
    """Puts the other poses in the place of the old ones, in every file that knows them."""
    import horse, moves_horse as mh, mounted as mo, people as pe
    w = WAYS[way]; new = w['horse']; keep = horse.collapse; now = {}; sm = lambda a, b, k: {n: sm(v, b[n], k) if isinstance(v, dict) else tuple(p + (q - p) * k for p, q in zip(v, b[n])) if isinstance(v, tuple) else v + (b[n] - v) * k for n, v in a.items()}
    old = keep('horse', 1.); final = {**old, 'pitch': 0, 'legs': new['legs'], 'spread': {**old['spread'], **new['spread']}, **{k: new[k] for k in ('roll', 'neck', 'head', 'side', 'tail', 'y')}}
    def collapse(kind, t, left=True): return {**final, **(w.get('bones', {}) if now.get('rot', 0) >= 3 else {})} if kind == 'horse' and t >= 1 else keep(kind, t, left)
    horse.collapse = collapse; part = (0, 0, 0, .30, .62, .90, 1.)
    flat = lambda p: mh.HO(**{k: p[k] for k in ('pitch', 'roll', 'neck', 'head', 'y', 'tail', 'side', 'spread')}, **p['legs']); a, b = flat(old), flat(final)
    def blend(h, k):
        h = dict(h)
        for n in ('roll', 'neck', 'head', 'side', 'tail', 'y'): h[n] = h[n] + (b[n] - a[n]) * k
        for n in ('FL', 'FR', 'RL', 'RR'): h[n] = tuple(q + (s - r) * k for q, r, s in zip(h[n], a[n], b[n]))
        h['spread'] = {n: v + (b['spread'][n] - a['spread'][n]) * k for n, v in h['spread'].items()}; return h
    mh.DOWN = tuple((i, h and (blend(h, part[i]) if i >= FIRST else h)) for i, h in mh.DOWN); mh.THROW = w['throw']; pe.DIE[-1] = (1, pe.P(**w['lies']))
    pose_, old_ = mo.Mounted.pose, horse.Beast.pose
    def beast(self, *q, **k):
        import bpy
        from mathutils import Matrix
        u = now.get('turn', 0)
        if u: self.root.matrix_basis = self.root.matrix_basis @ Matrix.Rotation(mh.R(new['turn'] * u), 4, 'Z')
        r = old_(self, *q, **k); bpy.context.view_layer.update(); return r
    horse.Beast.pose = beast
    def pose(self, anim, i, n, d):
        from mathutils import Matrix, Vector
        import bpy
        now.update(rot=i if anim == 'rot' else 0, turn=1 if anim == 'rot' else ((*part, 1)[i] if anim == 'die' else 0)); self.riders = [(j, it, seat, w['land']) for j, it, seat, _ in self.riders]; pose_(self, anim, i, n, d)
        if anim == 'rot' or i >= 5:      # his weapon beside him, not under the horse
            g = self.riders[0][0]['loose']; x, y, t = w['arm']; q = Matrix.Rotation(mh.R(-45 * d), 4, 'Z') @ Vector((x, y, .03)); g.location = q; g.rotation_euler = (mh.R(88), 0, mh.R(-45 * d + t)); bpy.context.view_layer.update()
        x, y = w.get('pool', (.05, -.25)); c = Matrix.Rotation(mh.R(-45 * d), 4, 'Z') @ Vector((x, y, 0)); pl = self.pool; pl.location = (c.x, c.y, .004); pl.scale = pl.scale * .72; bpy.context.view_layer.update()
    mo.Mounted.pose = pose


def pack(who):
    import json
    import numpy as np
    from PIL import Image
    sys.argv = ['x', OUT, 'sheet:' + who]; g = runpy.run_path(SCRIPT(who), run_name='fallen'); X = g.get('X') or __import__('types').SimpleNamespace(**g); import core, people as pe; X = X if hasattr(X, 'settle') else __import__('pixel_art')
    fr = pe.frames_of(who); die = next(n for n, f in enumerate(fr) if f[0] == 'die'); rot = next(n for n, f in enumerate(fr) if f[0] == 'rot'); mine = [die + i for i in range(FIRST, rot - die)] + [rot + i for i in range(5)]; raw, off = {}, {}
    for d in range(8):
        for way in WAYS:
            z = np.load(os.path.join(OUT, '%s_%s_%d.npz' % (who, way, d)))
            for k in mine:
                v = z[str(k)]; lie = fr[k][0] == 'rot' or fr[k][1] > 3; down = lie or fr[k][:2] == ('die', 3); calm = 0 if who not in X.BAY else {3: .88}.get(fr[k][1], .5) if fr[k][0] == 'die' else .5
                v = X.settle(core.unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], lie and 'horse', calm, (who in X.GREY and down) * 1, who in X.DARK and down and fr[k][:2] not in (('rot', 3), ('rot', 4))); ys, xs = np.where(v[1] | (v[2] > .09)); y, x = ys.min(), xs.min()
                raw[d, way, k] = [c[y:ys.max() + 1, x:xs.max() + 1].copy() for c in v]; off[d, way, k] = (int(x), int(y))
    ax, ay = round(X.SAX * X.SIZE), round(X.SAY * X.SIZE); pal = core.palette_of([v[:2] for v in raw.values()], 72); cut = {}
    for k, v in raw.items(): im = core.sprite(*v, pal); b = im.getchannel('A').getbbox(); x, y = off[k]; cut[k] = (im.crop(b), ax - b[0] - x, ay - b[1] - y)
    W, x, y, row, pos = 2048, 0, 0, 0, {}
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row)); [sheet.paste(cut[k][0], p) for k, p in pos.items()]; name = who + '_fallen.png'; core.save_png(sheet, os.path.join(core.SPR, name))
    def edit(m):
        u = m['units'][who]; n = len(u['frames']) // 8; files = u.get('files') or [u['file']]; n0 = min([u['anims'][a][0] for a in u['anims'] if a.endswith(('_a', '_b'))] or [n]); files = [f for f in files if f != name] + [name]; out = []
        for d in range(8):
            own = u['frames'][d * n:d * n + n0]; out += own
            for way in WAYS: out += own[die:die + FIRST] + [[*pos[d, way, k], *cut[d, way, k][0].size, *cut[d, way, k][1:], len(files) - 1] for k in mine]
        c = FIRST + len(mine); u.update(files=files, frames=out)
        for i, way in enumerate(WAYS): u['anims']['die_' + way] = [n0 + i * c, rot - die]; u['anims']['rot_' + way] = [n0 + i * c + rot - die, 5]
    core.manifest(edit); print(who, sheet.size, len(cut), 'pictures')


if __name__ == '__main__':
    if JOB[0] == 'sheet': pack(JOB[1])
    elif not WAY:
        for w in os.environ.get('WAYS', 'a b').split(): subprocess.run([sys.executable, os.path.abspath(__file__), *sys.argv[1:]], env={**os.environ, 'WAY': w}, check=True)
        print('done', sys.argv[2])
    else:
        who, d = JOB[:2]; tmp = os.path.join(OUT, 'way_%s' % WAY); os.makedirs(tmp, exist_ok=True); sys.argv = [SCRIPT(who), tmp, who + ':' + d]
        if who == 'marathahorse': sys.argv[2] = 'savar:' + d      # the room of the picture is taken from this name
        import people as pe, moves_horse; sys.argv[2] = who + ':' + d
        src = 'savar' if who == 'marathahorse' else who; fr = [f[0] for f in pe.frames_of(src)]; die, rot = fr.index('die'), fr.index('rot')
        os.environ['FR'] = JOB[2] if len(JOB) > 2 else ','.join(str(n) for n in [die + i for i in range(FIRST, rot - die)] + [rot + i for i in range(5)])
        patch(WAY); runpy.run_path(SCRIPT(who), run_name='__main__'); os.replace(os.path.join(tmp, '%s_%s.npz' % (who, d)), os.path.join(OUT, '%s_%s_%s.npz' % (who, WAY, d)))
