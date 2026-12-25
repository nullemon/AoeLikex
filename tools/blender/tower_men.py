"""The archers in the open top of the watchtower: one in the Gram Age, two in the Nagar and Kila Age, three in the Shahi Age, in the dress of their time.

    python3 tools/blender/tower_men.py <outdir> men:<age>:<dir>     one direction (0-7) of the archer of an age: resting, drawing, letting go, the next arrow
    python3 tools/blender/tower_men.py <outdir> front:<age>         what of the tower stands before each archer: whole, battered and broken tower
    python3 tools/blender/tower_men.py <outdir> look:<age>          preview of an age, enlarged
    python3 tools/blender/tower_men.py <outdir> age:<age>          everything of one age that is not there yet
    python3 tools/blender/tower_men.py <outdir> pack                everything into assets/sprites/towermen.png, towerfront.png, towermen.json

The people are those of people.py. The tower is not drawn again: "front" says which of its own pixels lie nearer than the place where the man
stands, and js/towermen.js leaves these out of him, so parapet, posts and roof hide him rightly.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); AGE = int(JOB[1]) if len(JOB) > 1 else 0
NAME = 'tower' + ('_a%d' % AGE if AGE > 1 else '')
if JOB[0] == 'front': sys.argv[2] = NAME       # hurt.py reads there what it shall break
import json, math
import numpy as np
from PIL import Image

ring = lambda r, a, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
# where they stand on the model of the tower: x, y, height of the floor. From left to right in the picture, as js/game.js shares out the enemies.
# In the Nagar Age the eaves are so low that nothing but a strip of the men would show: they lean out over the rail, and only the rail hides them, not the roof.
STAND = {1: [(.755, .05, 2.62)], 2: [(-.30, -.72, 2.47), (.72, .16, 2.47)], 3: [ring(.645, -100, 2.39), ring(.645, 10, 2.39)], 4: [ring(.675, -122, 2.56), ring(.675, -58, 2.56), ring(.675, 28, 2.56)]}
TALL = {1: .78, 2: .72, 3: .70, 4: .70}        # against the full-size figure of people.py
FRAMES = [('guard', 0), ('guard', 2), *(('attack', i) for i in range(7))]      # two at rest, then: arrow on the string, half drawn, full draw, loosed, and three for the next arrow
CELL = (150, 150, 74, 122)      # room for one figure in map pixels: width, height, foot


# ------------------------------------------------------------------ the men
def gear():
    """Dress of each age, from the same wardrobe as the soldiers. What is known and what is ours: docs/eras.md."""
    import people as pe, gunpowder as gu
    from people import edged, weave, GLD, MAD, SAF, CRM, TUR, IND, TEAM, MAIL
    G = pe.GEAR; w = '#f3ecd8'
    # white cotton, a cloth over the shoulders and one wound round the head: so Arrian (Indica 16) describes the dress of the Indians; bright against the wood of the tower
    G['tower1'] = dict(G['archer'], torso='tunic', coat=w, skirt=edged(w, (.012, MAD), (.022, TEAM)), sleeve=edged(w, (.018, TEAM)), dhoti=edged(w, (.012, MAD), (.026, TEAM), tooth=(20, .018, MAD)), pleat=(w, TEAM), hat='pagri', cloth=w, trim=TEAM, tache='up', hip=None)
    # cream between dark wood, red tiles and the banners; the team's colour on turban, sash and borders
    G['tower2'] = dict(G['archer'], torso='tunic', coat=CRM, skirt=edged(CRM, (.012, GLD), (.030, TEAM), (.008, GLD)), sleeve=edged(CRM, (.010, GLD), (.024, TEAM)), dhoti=edged(w, (.012, GLD), (.026, TEAM), (.010, GLD)), pleat=(w, TEAM), hat='turban', cloth=TEAM, tache='up', trim=GLD, shawl=True, hip=None)
    G['tower3'] = dict(G['rajput'], mail=MAIL, dhoti=edged(TEAM, (.012, GLD), (.024, SAF), (.008, GLD)), quiver=True, baldric=False, shins='boot')
    G['tower4'] = dict(G['matchlockman'], quiver=True, baldric=False, pouch=False)
    for k in (1, 2, 3, 4): pe.KIN['tower%d' % k] = 'archer'
    pe.OWN = (*pe.OWN, 'tower1', 'tower2', 'tower3', 'tower4'); pe.RIDERS3 = (*pe.RIDERS3, 'tower3', 'tower4')      # the short bow of horn from the Kila Age on


def men(d):
    import core, pixel_art as X, people as pe
    from core import OUT, TMP, scene, fit, render_layers, crisp, bpy
    gear(); X.SW, X.SH, X.SAX, X.SAY = W, H, ax, ay = fit(*CELL); kind = 'tower%d' % AGE; g = scene(W, H, ax, ay); s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 1
    J = pe.soldier(kind); fr = pe.frames_of('archer'); out, nock = {}, []; pe.CANT = {1: .55, 5: .55}.get(d, 0.)
    pick = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(len(FRAMES))
    for n in pick:
        f = next(q for q in fr if (q[0], q[1]) == FRAMES[n]); anim, i, m, item, keys = f
        pe.apply(J, pe.frame_pose('archer', anim, i, m, keys), d, anim, i, item); X.trim(g)
        if n == 4: b = J['items']['bow'].matrix_world.translation - J['root'].matrix_world.translation; nock = [round(v * TALL[AGE], 4) for v in b]
        rgb, cov, sh = render_layers(g, W, H); rgb, solid = crisp(rgb, cov); out[str(n)] = np.dstack([rgb, solid, sh]).astype(np.float32)
    np.savez_compressed(os.path.join(OUT, 'men%d_%d.npz' % (AGE, d)), nock=np.array(nock, np.float32), **out)
    for q in (TMP, TMP[:-3] + 'exr'): os.path.exists(q) and os.remove(q)
    print('done', kind, d)


# ------------------------------------------------------------------ what stands before them
def front():
    import hurt as U, core
    from core import OUT, SS, PPU, TMP, bpy, relief, scene, fit
    Q = U.Q; Q.spy(); t = U.THINGS[NAME]; n = t['size']; W = int(n * 64 + t.get('side', 90)); W += W % 2; up, down = t.get('up', 150), n * 16 + 40; H = int(up + down); H += H % 2; frame = fit(W, H, W // 2 - 14, int(up)); out = {}
    ahead = np.array([.70711, -.70711, 0])
    def look(g, w, h):
        g.hide_render = True; (a, cov) = relief(w, h); c = bpy.context.scene.camera; M = np.array(c.matrix_world); k = PPU * SS; j, i = np.mgrid[0:h * SS, 0:w * SS]
        P = M[:3, 3] + ((i + .5 - w * SS / 2) / k)[..., None] * M[:3, 0] + ((h * SS / 2 - j - .5) / k)[..., None] * M[:3, 1] - a[..., 1:2] * M[:3, 2]; f = P @ ahead; near = []
        for q in STAND[AGE]:
            m = f > np.dot(ahead, q) + .035
            if AGE < 3: m |= (P[..., 0] > q[0] + .03) if abs(q[0]) > abs(q[1]) else (P[..., 1] < q[1] - .03)      # a straight rail runs past him on both sides
            if AGE == 2: m &= P[..., 2] < q[2] + .55
            m &= (cov > .5) & (P[..., 2] > .5); near.append(m.reshape(h, SS, w, SS).mean((1, 3)) >= .5)
        return near
    for k in (0, 1, 2):
        if k == 0: g = U.setup(*frame); U.pa.rnd.seed(t.get('seed', 4)); t['fn'](); bpy.context.view_layer.update(); near = look(g, *frame[:2])
        else: near = U.draw(t['fn'], t.get('seed', 4), frame, k, n / 2, t.get('flat'), look)
        for i, m in enumerate(near): out['%d_%d' % (k, i)] = m
    np.savez_compressed(os.path.join(OUT, 'front%d.npz' % AGE), anchor=np.array(frame[2:]), **out); [os.path.exists(q) and os.remove(q) for q in (TMP, TMP[:-3] + 'exr')]; print('done front', AGE)


# ------------------------------------------------------------------ into the game
def spot(q):
    """Foot of a man on the picture of the tower, in sprite pixels from its anchor."""
    from core import PPU
    x, y, z = q; return round((x + y) * .70711 * PPU), round(-(-.35355 * x + .35355 * y + .86603 * z) * PPU)


def cells(out, age, dirs=range(8)):
    """Every frame of an age at its final size: {(dir, frame): (rgb, solid, foot x, foot y)}, and where the bow is."""
    import pixel_art as X
    from core import fit, unpink
    X.SIZE = TALL[age]; W, H, ax, ay = fit(*CELL); res, nock = {}, {}
    for d in dirs:
        p = os.path.join(out, 'men%d_%d.npz' % (age, d))
        if not os.path.exists(p): continue
        z = np.load(p); nock[d] = z['nock'].tolist()
        for k in z.files:
            if k == 'nock': continue
            v = z[k]; rgb, s, _ = X.settle(unpink(v[..., :3]), v[..., 3] > .5, v[..., 4] * 0, False); res[d, int(k)] = (rgb, s, round(ax * X.SIZE), round(ay * X.SIZE))
    return res, nock


def look():
    """Tower in its three states with the men in it, for every direction rendered so far."""
    from core import OUT, SPR, palette_of, sprite
    from kit import colours
    m = json.load(open(os.path.join(SPR, 'manifest.json'))); b = m['buildings'][NAME]; im = Image.open(os.path.join(SPR, b['file'])).convert('RGBA'); h = m['hurts'][NAME]; hs = Image.open(os.path.join(SPR, h['file'])).convert('RGBA'); T = [(im, b['ax'], b['ay'])]
    for x, y, w, q, ax, ay in h['frames']:
        f = np.array(hs.crop((x, y, x + w, y + q))); o = Image.new('RGBA', (w, q)); o.paste(im, (ax - b['ax'], ay - b['ay'])); f = np.where(f[..., 3:] == 2, np.array(o), f); T.append((Image.fromarray(f), ax, ay))
    C, _ = cells(OUT, AGE); pal = palette_of([v[:2] for v in C.values()], 60); F = np.load(os.path.join(OUT, 'front%d.npz' % AGE)); AX, AY = F['anchor']; rows = []
    for key in sorted(C):
        row = []
        for k, (t, ax, ay) in enumerate(T):
            v = Image.new('RGBA', (260, 330), (98, 128, 58, 255)); X0, Y0 = 130, 420 if AGE == 1 else 372 if AGE < 4 else 400; v.alpha_composite(t.crop((0, 0, t.width, min(t.height, Y0))), (max(0, X0 - ax), max(0, Y0 - ay)), (max(0, ax - X0), max(0, ay - Y0)))
            whole = np.zeros((330, 260, 4), np.uint8); tmp = Image.new('RGBA', (260, 330)); tmp.alpha_composite(t, (max(0, X0 - ax), max(0, Y0 - ay)), (max(0, ax - X0), max(0, ay - Y0))); whole = np.array(tmp)
            for i, q in sorted(enumerate(STAND[AGE]), key=lambda e: e[1][0] - e[1][1]):
                if AGE == 4 and i == 1 and k == 2: continue
                rgb, s, fx, fy = C[key]; x, y = spot(q); v.alpha_composite(sprite(rgb, s, s * 0., pal), (X0 + x - fx, Y0 + y - fy)); a = F['%d_%d' % (k, i)][AY - Y0:AY - Y0 + 330, AX - X0:AX - X0 + 260]; o = whole.copy(); o[..., 3] = np.where(a & (o[..., 3] == 255), 255, 0); v.alpha_composite(Image.fromarray(o))
            row.append(colours(v).crop((0, 0, 260, 250)))
        w = Image.new('RGBA', (780, 250)); [w.paste(r, (260 * i, 0)) for i, r in enumerate(row)]; rows.append(w)
    n = 2; v = Image.new('RGB', (780 * n, 250 * -(-len(rows) // n))); [v.paste(r.convert('RGB'), (780 * (i % n), 250 * (i // n))) for i, r in enumerate(rows)]; v.save(os.path.join(OUT, 'look%d.png' % AGE)); print(v.size)


def pack():
    from core import OUT, SPR, palette_of, sprite, save_png
    men, fronts, ages = [], [], {}
    for age in STAND:
        C, nock = cells(OUT, age)
        if len(C) < 8 * len(FRAMES): print('not complete, left out: age', age); continue
        pal = palette_of([v[:2] for v in C.values()], 56); spots = [spot(q) for q in STAND[age]]; box = [999, 999, -999, -999]
        for key in sorted(C):
            rgb, s, fx, fy = C[key]; im = sprite(rgb, s, s * 0., pal); b = im.getchannel('A').getbbox(); men.append((age, im.crop(b), fx - b[0], fy - b[1])); box = [min(box[0], b[0] - fx), min(box[1], b[1] - fy), max(box[2], b[2] - fx), max(box[3], b[3] - fy)]
        F = np.load(os.path.join(OUT, 'front%d.npz' % age)); ax, ay = F['anchor']
        for k in range(3):
            for i, (x, y) in enumerate(spots):      # only as much as any of his pictures can cover
                m = F['%d_%d' % (k, i)]; x0, y0, x1, y1 = [int(v) for v in (max(0, ax + x + box[0] - 2), max(0, ay + y + box[1] - 2), min(m.shape[1], ax + x + box[2] + 2), min(m.shape[0], ay + y + box[3] + 2))]
                c = m[y0:y1, x0:x1]; j, l = np.where(c)
                if len(j): u, v = l.min(), j.min(); c = c[v:j.max() + 1, u:l.max() + 1]; fronts.append((age, k, i, Image.fromarray((c * 255).astype(np.uint8)), int(x0 + u - ax), int(y0 + v - ay)))
                else: fronts.append((age, k, i, None, 0, 0))
        order = sorted(range(len(spots)), key=lambda i: STAND[age][i][0] - STAND[age][i][1])
        ages[age] = dict(stand=[[round(v, 3) for v in q] for q in STAND[age]], spot=spots, order=order, count=len(FRAMES), nock=[[round(v, 3) for v in nock[d]] for d in range(8)], frames=[], front=[[None] * len(spots) for _ in range(3)])
    def lay(ims, W=1024):
        x = y = row = 0; pos = [None] * len(ims)
        for n in sorted(range(len(ims)), key=lambda n: -ims[n].height if ims[n] else 0):
            if not ims[n]: pos[n] = (0, 0); continue
            if x + ims[n].width > W: x, y, row = 0, y + row + 1, 0
            pos[n] = (x, y); x += ims[n].width + 1; row = max(row, ims[n].height)
        a = Image.new('RGBA', (W, y + row)); return a, pos
    a, pos = lay([m[1] for m in men])
    for (age, im, ax, ay), p in zip(men, pos): a.paste(im, p); ages[age]['frames'].append([*p, *im.size, ax, ay])
    save_png(a, os.path.join(SPR, 'towermen.png')); b, pos = lay([m[3] for m in fronts])
    for (age, k, i, im, ox, oy), p in zip(fronts, pos):
        if im: b.paste((255, 255, 255, 255), (*p, p[0] + im.width, p[1] + im.height), im)
        ages[age]['front'][k][i] = [*p, *(im.size if im else (0, 0)), ox, oy]
    b.save(os.path.join(SPR, 'towerfront.png'), optimize=True); open(os.path.join(SPR, 'towermen.json'), 'w').write(json.dumps(dict(ages=ages), separators=(',', ':')) + '\n')
    print('packed', a.size, b.size, *(os.path.getsize(os.path.join(SPR, f)) for f in ('towermen.png', 'towerfront.png', 'towermen.json')))


if __name__ == '__main__':
    if JOB[0] == 'men': men(int(JOB[2]))
    elif JOB[0] == 'front': front()
    elif JOB[0] == 'look': look()
    elif JOB[0] == 'pack': pack()
    elif JOB[0] == 'age':      # all of one age, one after the other
        import subprocess
        for j, f in [*(('men:%d:%d' % (AGE, d), 'men%d_%d' % (AGE, d)) for d in range(8)), ('front:%d' % AGE, 'front%d' % AGE)]:
            if not os.path.exists(os.path.join(sys.argv[1], f + '.npz')): subprocess.run([sys.executable, os.path.abspath(__file__), sys.argv[1], j], check=True)
