"""Field works, stores and boats for the campaigns of Mysore, 1780 to 1792. Units: 1 = one tile; a man is 1.35 tall.

    python3 tools/blender/mysore2.py <outdir> <name>          the whole picture: <name>.png, .json and an enlarged <name>_view.png
    python3 tools/blender/mysore2.py <outdir> <name>_hurt     battered and broken;  <name>_fall  the fall;  <name>_rise  the building of it;  <name>_grow  left alone
    python3 tools/blender/kit.py <outdir> install             into assets/sprites and the manifest (the whole picture first: hurt and grow are stored as what differs from it)
    python3 tools/blender/mysore2.py <outdir> burns           where the flames of the game stand, written into the manifest ('hurts')
    python3 tools/blender/mysore2.py <outdir> proofs          docs/figures/<name>.png for each of them
    python3 tools/blender/mysore2.py <outdir> <boat>:<dir>    a boat, one direction (0-7), every picture (<boat>:<dir>:0,5 a few); sheet:<boat> packs all eight
    python3 tools/blender/mysore2.py <outdir> look:<boat>     what is rendered so far, enlarged;  proof:<boat>  docs/figures/<boat>.png from the installed sheet

rocketstore   1 by 1: a canvas awning on four poles, rockets in tied bundles on a rack below (an iron tube on a long bamboo), a pennon. Hurt, fall.
redoubt       4 by 4: a square earth work, a dry ditch round it, baskets of earth on the bank, two gun openings (towards -Y and +X),
              a narrow way in at the back (+Y), a tall staff with the flag in the middle. Hurt, fall. Taken: the flag changes, nothing else.
battery       2 by 1 (battery_y 1 by 2): a low bank with baskets of earth, one opening, boards for the gun behind. No gun. Hurt, fall.
rainhut       2 by 2: a low roof of palm leaves on posts, open on all sides; sleeping boards, a hearth, pots. Rise, hurt, fall, grow.
powdercart    1 by 1: a two-wheeled cart under a hooped cover, standing unyoked on its prop, kegs seen at the back. Nothing draws it. Whole and fall only.
basketboat    the round ferry of the southern rivers: bamboo and hide. A boatman with a paddle, four soldiers of Mysore sitting. Eight ways, idle and walk.
raft          logs lashed over earthen pots, one gun on it, two men with poles. Eight ways, idle and walk.

What is known and what is ours: docs/figures/NOTES.md. In short: that such things were there is known; how each one looked is ours.
Nothing is made of crossed bars: posts and stakes stand upright side by side, ropes run slanting from a pole to a peg and meet nothing, lashings go round and
round. No writing and no sign on any cloth. No beast at the cart or the gun.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ASK = sys.argv[2]; BOATS = ('basketboat', 'raft'); AFLOAT = ':' in ASK

def aloft(kind):
    """The rocket in the air ('rocket') and skipping along the ground ('rocket_bound'): 8 ways as the unit sheets have them (way d flies towards -45 d degrees
    from +x, as boats and carts turn), 4 pictures each that can be played round and round. One sheet of equal cells in the manifest group 'effects': cell
    number = way * 4 + picture. 'rocket_shadow': the bare rocket once for each way, dark, to be laid on the ground below it."""
    sys.argv[2] = 'savar:0'
    import math, random, numpy as np, bpy
    import pixel_art as px, core, gunpowder as gu, mysore as my
    from core import joint, ball, mat, lin, save_png, manifest, SPR, OUT, R
    from mathutils import Matrix, Vector
    from PIL import Image
    px.SIZE = .73; SW, SH, SAX, SAY = core.fit(240, 170, 120, 100); g = px.scene(SW, SH, SAX, SAY); bound = kind == 'rocket_bound'
    root = joint(); body = joint(root); rk = my.rocket(body, False); rk.scale = (1.2, 1.5, 1.5); rk.location = (-.84, 0, -.013); soft = []; bpy.context.view_layer.update()
    def clear():
        for o in soft: bpy.data.objects.remove(o)
        soft.clear()
    def fire(i, power=1.):
        """Behind the tube: a white heart, yellow round it, orange at the end, a few sparks. It is never twice the same."""
        q = random.Random(i * 7 + 3); L = (.30 + .14 * q.random()) * power
        for x, hl, r, c, e in ((.30, .045, .040, '#fff4d0', 3.0), (.30 - L * .38, L * .30, .036, '#ffc030', 1.5), (.30 - L * .80, L * .32, .026, '#f0661a', 1.4)): soft.append(ball(1, gu.glow(c, e), body, (x, 0, .026), (hl, r, r), seg=8))
        for k in range(6): soft.append(ball(.013, gu.glow(('#ffb040', '#ffe080')[k % 2], 6), body, (.26 - L - q.uniform(.02, .45), q.uniform(-.07, .07), .026 + q.uniform(-.07, .07)), seg=5))
    def smoke(i, far=1.95, n=30, start=.08, shaft=.80):
        """White smoke: wisps along the shaft, so that the bamboo is seen, the body of it behind. Every puff moves back by one place in four pictures, and what it looks like depends only on where it is: so the four go round."""
        sp = far / n; m = [mat(c, 1) for c in ('#f6f4ee', '#e6e3da', '#d2cfc6')]; lit = gu.glow('#fbfaf5', .95); h = lambda v: math.sin(v * 12.9898) * 43758.5453 % 1
        for k in range(n + 1):
            u = (k + i / 4) * sp; x = start - u; f = u / far; cellk = math.floor(u * 2.6)      # the look hangs on the place, in steps, so it does not swim
            if f > 1: continue
            b = max(0, (u - shaft) / (far - shaft))
            if u < shaft and h(cellk + 11) > .45: continue
            r = (.021 + .105 * b ** .55) * (.75 + .5 * h(cellk)) * (1 - .6 * max(0, (f - .78) / .22)); wob = .07 * f * math.sin(u * 7.0) + .035 * f * math.sin(u * 19); up = .028 + .12 * f * f + .05 * f * math.sin(u * 11 + 1)
            soft.append(ball(1, m[int(h(cellk + 3) * 3)], body, (x, wob, up), (r * 1.35, r, r * .9), seg=8)); soft.append(ball(1, lit, body, (x + r * .15, wob - r * .25, up + r * .28), (r * 1.0, r * .75, r * .66), seg=7))
    def dust(x, big):
        m = [mat(c, 1) for c in ('#c4a884', '#b89c78', '#d2bb98')]; q = random.Random(int(big * 10))
        for k in range(int(26 * big)):      # many small puffs, thick in the middle, thrown low and wide: not a heap of stones
            a = q.uniform(0, 6.3); e = q.random() ** .7; r = q.uniform(.018, .042) * (1.25 - .6 * e); soft.append(ball(1, m[k % 3], root, (x + .24 * big * e * math.cos(a), .19 * big * e * math.sin(a), r * .7 + .10 * big * (1 - e) * q.random()), (r * 1.4, r * 1.3, r), seg=6))
    def pose(d, i):
        clear(); root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z')
        if bound:      # one bound in four pictures: it strikes nose down, leaps, tumbles level, comes down again
            z, tip, roll = ((.10, 20, 0), (.34, -16, 50), (.52, -2, 110), (.32, 14, 170))[i]; body.matrix_basis = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(R(tip), 4, 'Y') @ Matrix.Rotation(R(roll), 4, 'X')
            fire(i, .7 if i != 2 else 1.); smoke(i, 1.35, 20, .08, .62)
            if i == 0: dust(.55, 1.)
            if i == 1: dust(.05, .6)
        else: body.matrix_basis = Matrix.Rotation(R((-1.5, 1, 1.5, -1)[i]), 4, 'Y'); fire(i); smoke(i)
        bpy.context.view_layer.update()
    def shot_():
        px.trim(g); rgb, cov, sh = px.render_layers(g, SW, SH); rgb, s = px.crisp(rgb, cov); rgb, s, _ = px.settle(rgb, s, sh * 0, True); return rgb, s
    got = {}
    for d in range(8):
        for i in range(4): pose(d, i); got[d, i] = shot_(); print('picture', d, i, flush=True)
    bare = {}
    if not bound:
        for d in range(8): pose(d, 0); clear(); bpy.context.view_layer.update(); bare[d] = shot_()[1]
    ax, ay = round(SAX * px.SIZE), round(SAY * px.SIZE); ys, xs = np.where(np.any([s for _, s in got.values()], 0)); x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2; w, h = int(x1 - x0), int(y1 - y0)
    pal = core.palette_of(list(got.values()), 40); sheet = Image.new('RGBA', (w * 4, h * 8)); none = np.zeros((h, w), np.float32)
    for (d, i), (rgb, s) in got.items(): sheet.paste(core.sprite(rgb[y0:y1, x0:x1], s[y0:y1, x0:x1], none, pal), (i * w, d * h))
    save_png(sheet, os.path.join(SPR, kind + '.png')); sheet.save(os.path.join(OUT, kind + '.png')); e = {kind: dict(file=kind + '.png', w=w, h=h, cols=4, n=32, pixel=2, ax=float(ax - x0), ay=float(ay - y0), ways=8, each=4)}
    if bare:
        sh = Image.new('RGBA', (w * 8, h))
        for d, s in bare.items(): c = np.zeros((h, w, 4), np.uint8); c[s[y0:y1, x0:x1]] = (12, 16, 10, 112); sh.paste(Image.fromarray(c), (d * w, 0))
        save_png(sh, os.path.join(SPR, 'rocket_shadow.png')); e['rocket_shadow'] = dict(file='rocket_shadow.png', w=w, h=h, cols=8, n=8, pixel=2, ax=float(ax - x0), ay=float(ay - y0), ways=8, each=1)
    manifest(lambda m: m['effects'].update(e)); print('done', kind, sheet.size, e)
    if os.path.exists(px.TMP): os.remove(px.TMP)


def rocketproof():
    """docs/figures/rocket.png: both sheets four times enlarged, and below at the size of the game beside a swordsman, each over its shadow."""
    import json, numpy as np
    from PIL import Image, ImageDraw
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); spr = os.path.join(root, 'assets', 'sprites'); M = json.load(open(os.path.join(spr, 'manifest.json'))); G = (98, 128, 58, 255)
    E = M['effects']; a = E['rocket']; b = E.get('rocket_bound'); A = Image.open(os.path.join(spr, a['file'])).convert('RGBA'); rows = [A] + ([Image.open(os.path.join(spr, b['file'])).convert('RGBA')] if b else [])
    big = [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for im in rows]      # the sheet has two pixels to one of the map: twice more is four times the size of the game
    u = M['units']['swordsman']; f = u['frames'][30]; man = np.array(Image.open(os.path.join(spr, u['file'])).convert('RGBA').crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))).astype(int); mm = np.maximum(man[..., 0], man[..., 2]); tm = (mm >= 24) & (man[..., 1] <= .62 * mm) & (abs(man[..., 0] - man[..., 2]) <= .45 * mm) & (man[..., 3] > 0)
    man[tm, 1] = (mm[tm] * .22).astype(int); man[tm, 2] = (mm[tm] * .18).astype(int); man = Image.fromarray(man.astype(np.uint8))      # the cloth of his side, red
    low = Image.new('RGBA', (max(im.width for im in big), 150), G); S = Image.open(os.path.join(spr, E['rocket_shadow']['file'])).convert('RGBA'); x = 20
    for d in range(8):
        cell = lambda im, e, n: im.crop(((n % e['cols']) * e['w'], (n // e['cols']) * e['h'], (n % e['cols']) * e['w'] + e['w'], (n // e['cols']) * e['h'] + e['h']))
        gx, gy = x + 60, 120; z = 36      # the ground point; a man's height up is about 36 pixels of the map, 72 of the sheet
        low.alpha_composite(cell(S, E['rocket_shadow'], d), (int(gx - a['ax'] + .28 * 1.0 * 0), int(gy - a['ay']))); low.alpha_composite(cell(A, a, d * 4 + d % 4), (int(gx - a['ax']), int(gy - a['ay'] - 2 * z)))
        if d == 3: low.alpha_composite(man, (gx + 30 - f[4], gy - f[5]))
        x += (low.width - 40) // 8
    low = low.resize((low.width // 2, low.height // 2), Image.BOX)
    v = Image.new('RGBA', (max(im.width for im in big), sum(im.height for im in big) + low.height + 60), G); y = 16; dr = ImageDraw.Draw(v)
    for im, lab in zip(big, ('rocket: 8 ways down, 4 pictures across (x4)', 'rocket_bound (x4)')): dr.text((4, y - 14), lab, fill=(240, 240, 220, 255)); v.alpha_composite(im, (0, y)); y += im.height + 18
    dr.text((4, y - 14), 'at the size of the game, a man\'s height up, over rocket_shadow; a swordsman', fill=(240, 240, 220, 255)); v.alpha_composite(low, (0, y)); v.convert('RGB').save(os.path.join(root, 'docs', 'figures', 'rocket.png')); print('proof rocket', v.size)


if __name__ == '__main__' and ASK in ('rocket', 'rocket_bound'): aloft(ASK); sys.exit()
if __name__ == '__main__' and ASK == 'rocketproof': rocketproof(); sys.exit()
if __name__ == '__main__' and AFLOAT:      # ------------------------------------------------------------------ the two boats (as tools/blender/boats.py makes its own)
    JOB = ASK.split(':'); sys.argv[2] = 'savar:0'
    import boats as bo
    import pixel_art as px, core, people as pe, gunpowder as gu, mysore as my
    from core import *
    PI2 = 2 * math.pi; ease = bo.ease
    foot = lambda coat, skin, tache: {**my.kushun(skin, coat, tache=tache), 'hat': 'wrap', 'trim': TEAM}      # the foot of Mysore as mysore.py dresses it; the turban in the colour of his side
    pe.GEAR['boatfoot'] = foot(my.PURPLE, '#8a5230', 'up'); pe.GEAR['boatfootb'] = foot('#34406a', '#94582f', 'thin')
    for k in ('boatfoot', 'boatfootb'): pe.OWN = (*pe.OWN, k); pe.KIN[k] = 'villager'

    def musket(par, at, lean=(.10, 0)):
        """A musket stood on its butt, the muzzle up."""
        x, y, z = at; a = Vector(at); b = a + Vector((lean[0], lean[1], 1.30)); rod(a, a + (b - a) * .28, .030, mat('#5a3420', .7), par, r2=.022, seg=6); rod(a + (b - a) * .26, a + (b - a) * .62, .020, mat('#6a3e24', .7), par, seg=6); rod(a + (b - a) * .30, b, .011, mat('#5c6066', .4, .6), par, seg=6)

    class Basket(bo.Boat):
        """Round as a bowl: split bamboo coiled and bound, hides sewn over it outside. No keel, no bow: the boatman kneels at the edge that goes first and draws
        the water towards him. Four soldiers sit on the floor, their muskets upright."""
        L = 3.0; RIM = .44; FLOOR = .05
        def beam(s, u): return 1.5 * math.sqrt(max(0., 1 - u * u))
        def sheer(s, u): return s.RIM
        def wl(s, u): return s.beam(u) * .905
        def build(s):
            J = s.hullj; g = random.Random(6); n = 44; out = [(0, -.26), (1.02, -.26), (1.30, -.08), (1.45, .20), (1.50, s.RIM)]; inn = [(1.45, s.RIM), (1.41, .24), (1.30, .11)] + [(1.20 * (1 - k / 14), s.FLOOR) for k in range(15)]
            V, F, Cc = [], [], []; hide = [np.array(lin(c)) for c in ('#3a2a20', '#463226', '#2e211a', '#4e3a2a')]; cane = [np.array(lin(c)) for c in ('#9a7640', '#80602f', '#a8844a', '#735528')]; patch = [g.randrange(4) for _ in range(12)]
            for j, (r, z) in enumerate(out + inn):
                for k in range(n): a = PI2 * k / n; V.append((r * math.cos(a), r * math.sin(a), z)); Cc.append(hide[patch[(k * 12 // n + j // 2) % 12]] * g.uniform(.85, 1.15) if j < len(out) else cane[(j * 2 + (k // 2 + j) % 2) % 4] * (.55 if (j - len(out)) % 3 == 2 else 1.) * g.uniform(.9, 1.1))
            m = len(out) + len(inn)
            for j in range(m - 1):
                for k in range(n): F.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
            mesh(V, F, mat('#ffffff', .8, vcol=True), J, cols=Cc, smooth=False)
            tube(ringpts(1.475, 1.475, s.RIM + .01, n=44), .040, mat('#a98445', .7, noise=.2, scale=8), J, closed=True, seg=7)      # the rim: a bundle of cane
            for z_, r_ in ((s.FLOOR + .006, .30), (s.FLOOR + .006, .55), (s.FLOOR + .006, .80), (s.FLOOR + .006, 1.05), (.115, 1.285), (.18, 1.345), (.25, 1.395), (.34, 1.415)): tube(ringpts(r_, r_, z_, n=44), .013, mat('#5c4322', .8), J, closed=True, seg=4)      # the coils of the basket
            for k in range(22): a = PI2 * k / 22; o = tube(ringpts(.052, .052, 0, n=8), .012, mat('#d2c49a', .9), joint(J, (1.475 * math.cos(a), 1.475 * math.sin(a), s.RIM + .01)), closed=True, seg=4); o.parent.rotation_euler = (R(90), 0, a)      # bound round and round
            s.crews = [bo.Crew('paddler'), bo.Crew('boatfoot'), bo.Crew('boatfootb')]; s.pad = bo.paddle(J, 1.25)
            s.seats = [((.20, .70), -58, 1), ((.10, -.72), 62, 2), ((-.78, .34), -24, 2), ((-.80, -.40), 22, 1)]      # where the soldiers sit, which way each looks, who he is
            for (x, y), an, w in s.seats: c, q = math.cos(R(an)), math.sin(R(an)); musket(J, (x + .30 * c + .16 * q, y + .30 * q - .16 * c, s.FLOOR), (-.10 * c, -.10 * q))
            for x, y, r in ((-.25, .02, .13), (-.42, -.12, .10)): ball(r, mat('#9a8050', .95, noise=.3, scale=30), J, (x, y, s.FLOOR + r * .7), (1.2, 1, .7), seg=10)      # their bundles
            rod((-1.36, .30, s.RIM), (-1.40, .31, 1.55), .016, mat('#b9924e', .7), J, seg=6); s.flag = bo.pennant(J, (-1.40, .31, 1.42), .62, .22)
        def pose(s, anim, i, n, d):
            s.tidy(); t = i / n; go = anim == 'walk'; M = s.rock(d, t, 1.6 if not go else 1.1, 1.2 if not go else .8); c = s.crews[0]; fl = s.FLOOR
            # the boatman kneels at the leading edge and draws the paddle towards him, now on one side, now on the other
            q = 1; u = t / .55; pull = go and u < 1; b = (u if pull else 1 - (t - .55) / .45) if go else .35; lift = 0 if not go or pull else .24 * math.sin(math.pi * (t - .55) / .45); wet = pull and .1 < u
            grip = Vector((.26 - .08 * b, .05, .66 + lift * .4)) + (Vector() if go else Vector((0, 0, .010 * math.sin(PI2 * t)))); blade = Vector((1.14 - .24 * b, .30 - .34 * b, -.40 + lift)); lean = 16 - 12 * b if go else 8 + 1.5 * math.sin(PI2 * t)
            p = pe.P(hL=(96, 14), hR=(96, 14), kL=128, kR=128, sp=lean, sy=-q * (12 if go else 5), head=-lean * .5); c.seat(p, 0); ax = (blade - grip).normalized(); A, B = ('R', 'L')
            pe.reach(c.J, A, grip, Vector((-.5, -.6, .1))); pe.reach(c.J, B, grip + ax * .50, Vector((-.6, 1, -.3))); at = Vector((.94, -.05, fl + .30)); c.set([M @ Matrix.Translation(at)]); s.pad.matrix_basis = Matrix.Translation(at + grip) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
            if wet and go: w = s.root.matrix_world.inverted() @ (M @ (at + blade)); r = random.Random(i); s.loose += bo.blobs(s.root, [((w.x + r.uniform(-.10, .06), w.y + r.uniform(-.06, .06), .01), r.uniform(.022, .045), .4) for _ in range(5)])
            for who in (1, 2):      # the soldiers: knees drawn up, hands on them; they sway a little with the boat
                c = s.crews[who]; sw = math.sin(PI2 * t + who); p = pe.P(hL=(104, 12), hR=(100, 14), kL=118, kR=112, sp=10 + 2 * sw, head=-4 + 2 * sw, hy=(8, -10)[who - 1]); c.seat(p, 0)
                pe.reach(c.J, 'L', Vector((.30, .15, .10)), Vector((-.2, 1, -.5))); pe.reach(c.J, 'R', Vector((.30, -.14, .12)), Vector((-.2, -1, -.5)))
                c.set([M @ Matrix.Translation((x, y, fl + .13)) @ Matrix.Rotation(R(an), 4, 'Z') for (x, y), an, w in s.seats if w == who])
            wind = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.flag(t * (2 if go else 1), wind + Vector((-.5 if go else 0, 0, 0))); s.foam(t, .45 if go else 0, .9); bpy.context.view_layer.update()

    class Raft(bo.Boat):
        """Logs laid side by side and bound each to the next, on earthen pots that keep them up. A field gun stands on it, its wheels wedged; two men pole."""
        L = 3.5; HB = 1.12; DECK = .30
        def beam(s, u): return s.HB + .12
        def sheer(s, u): return s.DECK
        def wl(s, u): return s.HB + .10
        def build(s):
            J = s.hullj; g = random.Random(8); X = s.L / 2; ys = np.linspace(-s.HB + .12, s.HB - .12, 9); s.crews = [bo.Crew('paddler'), bo.Crew('paddlerb')]
            for k, y in enumerate(ys):
                r = g.uniform(.105, .125); a, b = -X + g.uniform(0, .16), X - g.uniform(0, .16); rod((a, y, s.DECK - r), (b, y, s.DECK - r), r, mat(bo.WOODS[k % 5], .9, noise=.4, scale=10, grain=(.3, 4, 4)), J, r2=r * g.uniform(.86, 1.), seg=9)
                for x in (-X + .42, 0, X - .42): o = tube(ringpts(r + .012, r + .012, 0, n=9), .014, mat('#cdbf9a', .9), joint(J, (x + g.uniform(-.02, .02), y, s.DECK - r)), closed=True, seg=4); o.parent.rotation_euler = (0, R(90), 0)      # a turn of rope round every log
            for x in (-X + .42, 0, X - .42): tube([(x, y, s.DECK + .012 * (-1) ** k) for k, y in enumerate(ys)], .012, mat('#cdbf9a', .9), J, seg=4)      # and the same rope on from log to log
            pot = [mat(c, .8, noise=.25, scale=18) for c in ('#8a452a', '#96502e', '#7a3c26')]
            def neck(x, y, m): rod((x, y, .16), (x, y, .32), .070, m, J, seg=10); tube([(x + a, y + b, c) for a, b, c in ringpts(.082, .082, .33, n=12)], .022, m, J, closed=True, seg=5); ball(.075, mat('#cbb68a', .95), J, (x, y, .335), (1, 1, .45), seg=10)      # the pots stand upright: a neck with its rim, stopped with a rag
            for k, x in enumerate(np.linspace(-X + .35, X - .35, 6)):
                for q in (1, -1): ball(.27, pot[(k + (q > 0)) % 3], J, (x, q * (s.HB + .02), .0), (1, 1, .92), seg=12); neck(x, q * (s.HB + .13), pot[k % 3])
            for k, y in enumerate((-.62, 0, .62)):
                for q in (1, -1): ball(.25, pot[k % 3], J, (q * (X - .02), y, -.01), seg=12); neck(q * (X + .13), y, pot[k % 3])
            # the gun: a bronze piece on a field carriage, the trail on the logs, a wedge before and behind each wheel
            z0 = s.DECK; rw = .46; wood = mat('#6a4428', .85, noise=.35, scale=12); gx = -.02
            for q in (1, -1):
                y = q * .50; tube([(gx + rw * math.cos(PI2 * k / 24), y, z0 + rw + rw * math.sin(PI2 * k / 24)) for k in range(24)], .040, mat('#5a3c24', .85, noise=.3, scale=12), J, closed=True, seg=6)
                for k in range(10): a = PI2 * (k + .3) / 10; rod((gx + .07 * math.cos(a), y, z0 + rw + .07 * math.sin(a)), (gx + (rw - .03) * math.cos(a), y, z0 + rw + (rw - .03) * math.sin(a)), .020, wood, J, seg=5)
                rod((gx, y - .07, z0 + rw), (gx, y + .07, z0 + rw), .075, mat('#4a3020', .85), J, seg=10)
                for e in (1, -1): box(.16, .12, .08, (gx + e * .30, y, z0 + .04), wood, J, (0, e * 18, 0))
                box(1.30, .07, .15, (gx - .52, q * .15, z0 + rw - .20), mat('#74502f', .85, noise=.3, scale=14), J, (0, -19, q * 4))      # the two cheeks of the trail
            rod((gx, -.56, z0 + rw), (gx, .56, z0 + rw), .040, wood, J, seg=8); box(.14, .30, .10, (gx - 1.12, 0, z0 + .06), wood, J)
            s.gun = joint(J, (gx + .18, 0, z0 + rw + .17)); bo.cannon_barrel(s.gun, 1.45, .085); s.gun.rotation_euler = (0, R(-2), 0)
            s.poles = []
            for _ in (0, 1): j = joint(J); rod((0, 0, 0), (3.0, 0, 0), .022, mat('#b98d4c', .7, noise=.2, scale=6), j, seg=7); s.poles.append(j)
            rod((-X + .30, .86, z0), (-X + .30, .86, 1.72), .018, mat('#b9924e', .7), J, seg=6); s.flag = bo.pennant(J, (-X + .30, .86, 1.58), .70, .24)
        def pose(s, anim, i, n, d):
            s.tidy(); t = i / n; go = anim == 'walk'; M = s.rock(d, t, .8, .5); z0 = s.DECK
            for w, (at, turn, ph) in enumerate(((Vector((1.34, -.80, z0)), 0, 0.), (Vector((-1.05, .80, z0)), 180, .5))):
                k = (.5 - .5 * math.cos(PI2 * (t + ph))) if go else .12 + .02 * math.sin(PI2 * (t + ph)); c = s.crews[w]; fw = 1 if turn else -1      # the man at the stern looks back and thrusts the pole away before him
                c.stand(pe.P(foot=1, gL=(.16, .10, 0), gR=(-.12, -.10, 0), tL=8, tR=26, sp=4 + 16 * k * (-fw), sy=-14 * k, head=-6 * k, y=0)); hi = Vector((.26 + .06 * k, -.10, 1.24 - .20 * k)); ft = Vector((fw * (.10 + .75 * k), -1.00, -1.10)); ax = (ft - hi).normalized()
                pe.reach(c.J, 'L', hi, Vector((-.3, .8, -.3))); pe.reach(c.J, 'R', hi + ax * .36, Vector((-.6, -.7, -.2))); T = Matrix.Translation(at) @ Matrix.Rotation(R(turn), 4, 'Z'); c.set([M @ T]); s.poles[w].matrix_basis = T @ Matrix.Translation(hi - ax * .42) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
            wind = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.flag(t * (2 if go else 1), wind + Vector((-.5 if go else 0, 0, 0))); s.foam(t, .4 if go else 0, .9); bpy.context.view_layer.update()

    MADE = dict(basketboat=Basket, raft=Raft); FRAME = dict(basketboat=(270, 250, 135, 165), raft=(310, 280, 155, 185)); TEST = dict(basketboat='0,6', raft='0,6')
    for k in MADE: px.SETS[k] = [('idle', 4, '', None), ('walk', 8, '', None)]
    kind = JOB[1] if JOB[0] in ('sheet', 'look', 'proof') else JOB[0]
    if kind not in MADE: sys.exit(kind + ' is not a boat of this file: ' + ', '.join(MADE))
    if JOB[0] in ('look', 'proof'):
        from PIL import ImageDraw
        G = (58, 96, 110, 255)
        if JOB[0] == 'look':      # what is rendered so far, as it comes from the renderer
            got = []
            for d in range(8):
                f = os.path.join(core.OUT, '%s_%d.npz' % (kind, d))
                if os.path.exists(f):
                    z = np.load(f)
                    for k in sorted(z.files, key=int)[:3]: v = z[k]; a = np.dstack([np.clip(v[..., :3], 0, 255), (v[..., 3] > .5) * 255]).astype(np.uint8); got.append(Image.fromarray(a, 'RGBA'))
            v = Image.new('RGBA', (sum(im.width for im in got[:6]), got[0].height * ((len(got) + 5) // 6)), G)
            for k, im in enumerate(got): v.alpha_composite(im, ((k % 6) * im.width, (k // 6) * im.height))
            v.convert('RGB').save(os.path.join(core.OUT, 'look_%s.png' % kind)); print('look', kind, v.size)
        else:      # docs/figures/<boat>.png from the installed sheet: the eight ways at rest twice enlarged, one way under way, and at the size of the game beside a swordsman
            M_ = json.load(open(os.path.join(core.SPR, 'manifest.json'))); u = M_['units'][kind]; sh = Image.open(os.path.join(core.SPR, u['file'])).convert('RGBA'); per = len(u['frames']) // 8
            def cell(d, f): x, y, w, h, ax, ay = u['frames'][d * per + f]; return sh.crop((x, y, x + w, y + h)), ax, ay
            def line(cells, k, gap=150):
                v = Image.new('RGBA', (gap * len(cells) + 40, 150), G)
                for j, (im, ax, ay) in enumerate(cells): v.alpha_composite(colours(im), (int(20 + gap * j + gap / 2 - ax), int(100 - ay)))
                return v.resize((int(v.width * k), int(v.height * k)), Image.NEAREST if k >= 1 else Image.BOX)
            sw = M_['units']['swordsman']; f = sw['frames'][30]; man = (Image.open(os.path.join(core.SPR, sw['file'])).convert('RGBA').crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), f[4], f[5])
            rows = [line([cell(d, 0) for d in range(4)], 2), line([cell(d, 0) for d in range(4, 8)], 2), line([cell(1, u['anims']['walk'][0] + k) for k in (0, 2, 4, 6)], 2), line([cell(0, 0), man, cell(3, 0), cell(6, u['anims']['walk'][0] + 2)], .5 * 2 / 2)]
            v = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows) + 8 * len(rows)), G); y = 0; dr = ImageDraw.Draw(v)
            for r, lab in zip(rows, ('at rest, ways 0 to 3 (enlarged)', 'ways 4 to 7', 'under way, way 1', 'as packed; the game shows it at half this size')): v.alpha_composite(r, (0, y)); dr.text((4, y + 2), lab, fill=(240, 240, 220, 255)); y += r.height + 8
            small = rows[0].resize((rows[0].width // 4, rows[0].height // 4), Image.BOX); v.alpha_composite(small, (v.width - small.width, v.height - small.height))
            v.convert('RGB').save(os.path.join(core.ROOT, 'docs', 'figures', kind + '.png')); print('proof', kind, v.size)
        sys.exit()
    px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = MADE[kind]; px.SIZE = .75; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAME[kind])
    if JOB[0] == 'sheet': px.assemble(kind)
    else:
        if len(JOB) > 2: os.environ.setdefault('FR', JOB[2] if JOB[2] != 'test' else TEST[kind])
        px.render_dir(kind, int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
    sys.exit()
PART = next((k for k in ('_hurt', '_fall', '_rise', '_grow') if ASK.endswith(k)), ''); NAME = ASK[:len(ASK) - len(PART)] if PART else ASK; sys.argv[2] = NAME
from kit import *
import core as pa
from mathutils import noise as mnoise
import houses as D, bld_hall as H, bld_military as M, walls as W, coast2 as C, chola2 as CH

tau = 2 * math.pi
UPZ = Vector((0, 0, 1))
SOIL = ['#80583c', '#906848', '#5c3e2c', '#a07a56']      # the red earth of the table land, fresh dug
def U(a, b): return rnd.uniform(a, b)
timber, bamboo = C.timber, C.bamboo
sheet = CH.sheet


# ------------------------------------------------------------------ parts
def earth(f, x0, x1, y0, y1, step=.04, dark=None, seed=0):
    """Dug earth as a field of heights f(x, y) over a rectangle: edges rounded as thrown earth lies, lumpy, darker where it is steep or damp.
    dark(x, y): 0..1, where it is wet and trodden (the ditch). One body: when the work is lost it slumps."""
    nx, ny = round((x1 - x0) / step), round((y1 - y0) / step); X = np.linspace(x0, x1, nx + 1); Y = np.linspace(y0, y1, ny + 1); a, b, c, d = (np.array(lin(k)) for k in SOIL)
    Z = np.array([[max(0., f(x, y)) for x in X] for y in Y]); on = Z > .0005
    for _ in range(2): q = np.pad(Z, 1, mode='edge'); Z = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 4 * Z) / 8
    N = np.array([[.030 * mnoise.noise((x * 2.6, y * 2.6, seed)) + .016 * mnoise.noise((x * 9, y * 9, seed + 1)) + .007 * mnoise.noise((x * 27, y * 27, seed + 2)) for x in X] for y in Y]); Zn = np.where(on, np.maximum(.004, Z + N * np.clip(Z * 6, 0, 1)), 0)
    gy, gx = np.gradient(Z, step); steep = np.clip(np.hypot(gx, gy) / 2.0, 0, 1); V, Cc, F = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = X[i], Y[j]; n = mnoise.noise((x * 2.3, y * 2.3, seed + 5)); g = mnoise.noise((x * 19, y * 19, seed + 7)); t = min(1, max(0, .5 + n * 1.1)); k = steep[j, i]
            col = (a * t + b * (1 - t)) * (1 - .34 * k) + (d - a) * .6 * max(0, .4 - k * 2) * min(1, Z[j, i] * 3); col = col * (1 + .22 * g) * (.86 if (g > .25 and k > .3) else 1)
            if dark: w = dark(x, y); col = col * (1 - .62 * w) + c * .22 * w
            V.append((x, y, float(Zn[j, i]))); Cc.append(col)
    for j in range(ny):
        for i in range(nx):
            if on[j:j + 2, i:i + 2].any(): F.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i))
    mesh(V, F, mat('#ffffff', 1, vcol=True), cols=Cc)


def lifted(fn, z, *a, **k):
    """A part that is made standing on the ground, set down at height z."""
    old = set(o.name for o in bpy.data.objects); fn(*a, **k); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in old and not o.parent: o.location.z += z
    bpy.context.view_layer.update()


def gabion(x, y, z, r=.105, h=.32, k=0):
    """A wicker basket filled with earth (coast2.gabion), a little out of true, with red earth in it."""
    lifted(C.gabion, z, x, y, r * U(.94, 1.06), h * U(.92, 1.08), (U(-4, 4), U(-4, 4)), k * 37 % 360)
    ball(r * 1.0, mat(SOIL[k % 2], .95, noise=.3, scale=30, bump=.6), None, (x, y, z + h * 1.06), (1, 1, .40), seg=12)


def planks(x, y, L, Wd, n, z=.02, an=0., t=.035):
    """Boards laid side by side on the ground."""
    B = H.Blocks(); ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an))
    for k in range(n): o = (k + .5) / n * Wd - Wd / 2; B.add(x - sa * o, y + ca * o, z + t / 2, L + U(-.03, .03), Wd / n - .012, t, ['#8a6a44', '#7a5c3a', '#96744c', '#84623c'], an)
    B.done()


def shot(x, y, z=.0, r=.045):
    """A heap of round shot: four, and one on top."""
    m = mat('#34363a', .45, .6)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): ball(r, m, None, (x + a * r, y + b * r, z + r), seg=10)
    ball(r, m, None, (x, y, z + r * 2.35), seg=10)


def rocket(a, d, L=.92, k=0, par=None):
    """One rocket: a long bamboo, and bound to its fore end an iron tube closed in front. a: the tail end, d: the way it points."""
    a, d = Vector(a), Vector(d).normalized(); rod(a, a + d * L, .0125, bamboo(k), par, seg=5); s = d.cross(UPZ); s = (s if s.length > .1 else Vector((0, 1, 0))).normalized()
    p = a + d * (L - .19) + s * .024; rod(p, p + d * .18, .026, mat(('#3a3c40', '#2e3034', '#46474a')[k % 3], .5, .5), par, seg=8); rod(p + d * .18, p + d * .20, .026, mat('#2a2b2e', .5, .5), par, r2=.012, seg=8)
    for q in (.03, .15): rod(p - s * .012 + d * (q - .008), p - s * .012 + d * (q + .008), .034, mat('#c9b88a', .9), par, seg=8)      # the binding


def bundle(a, d, n=6, L=.92, seed=0):
    """Rockets tied together with two turns of cord."""
    a, d = Vector(a), Vector(d).normalized(); s = d.cross(UPZ).normalized(); u = s.cross(d); g = random.Random(seed)
    for k in range(n):
        an = tau * k / max(1, n - 1) if k else 0; o = (s * math.cos(an) + u * math.sin(an)) * (.040 if k else 0); rocket(a + o + d * g.uniform(-.03, .03), d + Vector((g.uniform(-.01, .01), g.uniform(-.01, .01), g.uniform(-.006, .006))), L, k + seed)
    for q in (.22, .62): rod(a + d * (q * L - .012), a + d * (q * L + .012), .062, mat('#d2c49a', .9), None, seg=10)


def wheel(x, y, r, n=10):
    """A spoked cart wheel standing in the plane of x and z."""
    wood = timber(1); rim = [(x + r * math.cos(tau * k / 28), y, r + r * math.sin(tau * k / 28)) for k in range(28)]; tube(rim, .034, timber(), closed=True, seg=6); tube([(p[0], p[1] + (.0 if True else 0), p[2]) for p in [(x + (r + .022) * math.cos(tau * k / 28), y, r + (r + .022) * math.sin(tau * k / 28)) for k in range(28)]], .018, mat('#3c3e42', .5, .5), closed=True, seg=5)
    for k in range(n): a = tau * (k + .3) / n; rod((x + .05 * math.cos(a), y, r + .05 * math.sin(a)), (x + (r - .02) * math.cos(a), y, r + (r - .02) * math.sin(a)), .017, wood, seg=5)
    rod((x, y - .05, r), (x, y + .05, r), .058, timber(2), seg=10)


# ------------------------------------------------------------------ the rocket store
def rocketstore():
    """Canvas on four poles, higher towards us; under it a low rack with bundles of rockets, two bundles standing at a rail, a keg of priming powder."""
    D.ground(.52, .50, .0, -.01, .04); wd = timber(); P = {(-1, -1): 1.10, (1, -1): 1.16, (1, 1): .92, (-1, 1): .86}; px_, py_ = .38, .36
    for (a, b), h in P.items(): rod((a * px_, b * py_, 0), (a * px_, b * py_, h + .05), .026, timber(a + b), r2=.020, seg=7)
    cot = np.array(lin('#cfc3a2')); big = D.fbm(*np.meshgrid(np.linspace(0, 3, 48), np.linspace(0, 3, 48)), 2.2, 4)
    def f(u, v):
        x = (2 * u - 1) * (px_ + .05); y = (2 * v - 1) * (py_ + .05); h0 = P[-1, -1] * (1 - u) + P[1, -1] * u; h1 = P[-1, 1] * (1 - u) + P[1, 1] * u; z = h0 * (1 - v) + h1 * v
        return (x, y, z + .03 - .10 * math.sin(math.pi * u) * math.sin(math.pi * v) - .035 * (math.sin(math.pi * u) * (abs(2 * v - 1) ** 6) + math.sin(math.pi * v) * (abs(2 * u - 1) ** 6)) + .006 * math.sin(u * 19 + v * 7))
    def c(u, v):
        q = cot * (1 + .22 * big[int(v * 47), int(u * 47)]) * (1 - .22 * max(0, (max(abs(2 * u - 1), abs(2 * v - 1)) - .8) / .2))
        if (u * 3 + .02) % 1 < .035: q = q * .70      # the seams
        return q
    sheet(f, c, 18, 18)
    for (a, b), h in P.items(): rod((a * px_, b * py_, h + .03), (a * (px_ + .12), b * (py_ + .13), .0), .007, mat('#c9b88a', .9), seg=4); rod((a * (px_ + .12), b * (py_ + .13), 0), (a * (px_ + .12), b * (py_ + .13), .07), .014, wd, seg=5)      # a rope from each pole to its peg
    # the rack: two low trestles of posts with a bar, the bundles across them
    for x in (-.22, .22):
        for y in (-.20, .14): rod((x, y, 0), (x, y, .20), .020, wd, seg=6)
        rod((x, -.24, .20), (x, .18, .20), .020, timber(1), seg=6)
    for i, y in enumerate((-.17, -.03, .11)): bundle((-.42, y, .285), (1, 0, 0), 6, .86, i)
    for i, y in enumerate((-.10, .04)): bundle((-.40, y, .40), (1, 0, .0), 6, .86, i + 5)
    rod((-.30, .30, 0), (-.30, .30, .62), .018, wd, seg=6); rod((.12, .30, 0), (.12, .30, .62), .018, wd, seg=6); rod((-.33, .30, .60), (.15, .30, .60), .016, bamboo(), seg=6)
    for i, x in enumerate((-.22, -.08, .05)): bundle((x, .22, .02), (.02 * (i - 1), .09, 1), 5, .86, i + 9)
    C.keg(.33, -.30, .85, .01, None, 1); C.keg(-.37, -.36, .8, .01, 30, 2)
    D.flag(px_, py_, 1.72, .36, .20)


# ------------------------------------------------------------------ the redoubt
def prof(d):
    """The earth of the redoubt along a line from its middle outwards."""
    P = ((0, .03), (.86, .03), (.91, .24), (1.02, .24), (1.07, .62), (1.30, .62), (1.53, .012), (1.86, .012), (1.91, .05), (1.95, .045), (2.0, .0), (9, 0))
    for (a, za), (b, zb) in zip(P, P[1:]):
        if d <= b: return za + (zb - za) * (d - a) / (b - a)


EX, EY, GX = .10, -.10, -.05      # where the two gun openings and the way in lie along their sides
def redoubt_f(x, y):
    d = max(abs(x), abs(y)); z = prof(d)
    if y < -.95 and -y >= abs(x):      # the opening towards -Y: narrow within, wide without, its floor falling a little outwards
        w = .15 + .34 * max(0, -y - 1.06); z = min(z, max(.012, .26 - .16 * max(0, -y - 1.20)) + 3 * max(0, abs(x - EX) - w)) if -y < 1.60 else z
    if x > .95 and x >= abs(y):
        w = .15 + .34 * max(0, x - 1.06); z = min(z, max(.012, .26 - .16 * max(0, x - 1.20)) + 3 * max(0, abs(y - EY) - w)) if x < 1.60 else z
    if y > .80 and y >= abs(x): z = min(z, .03 + 3.2 * max(0, abs(x - GX) - .15)) if abs(x - GX) < .5 and y < 1.60 else max(z, .05 - 2.5 * max(0, abs(x - GX) - .16)) if y < 1.93 else z      # the way in: through the bank and over the ditch, which is not dug there
    return z


def redoubt():
    """A square of banked earth with a ditch before it. Baskets of earth stand on the bank; guns fire through two gaps; the way in is at the back."""
    ditch = lambda x, y: (lambda d: 1. if 1.50 < d < 1.89 and not (y > 0 and y >= abs(x) and abs(x - GX) < .20) else .30 if d < .86 else 0.)(max(abs(x), abs(y)))
    earth(redoubt_f, -2, 2, -2, 2, .04, ditch, 3); n = 40; g = [(-1.96 + 3.92 * i / n) for i in range(n + 1)]; c = np.array(lin(SOIL[2]))      # and bare ground under it, seen only where a corner of the work is shot away
    mesh([(x, y, .003) for y in g for x in g], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat('#ffffff', 1, vcol=True), cols=[c * (1.25 + .3 * mnoise.noise((x * 5, y * 5, 2))) for y in g for x in g])
    k = 0; R_ = 1.19
    planks(EX, -1.17, .30, .30, 3, .265, 90); planks(1.17, EY, .30, .30, 3, .265, 0)      # boards on the floor of each opening
    for side in range(4):
        for i in range(12):
            t = -R_ + 2 * R_ * i / 11
            if side == 0 and abs(t - EX) < .24 or side == 1 and abs(t - EY) < .24 or side == 2 and abs(t - GX) < .24: continue
            if side in (1, 3) and i in (0, 11): continue      # the corners belong to the other two sides
            x, y = ((t, -R_), (R_, t), (t, R_), (-R_, t))[side]; k += 1; gabion(x, y, .60, .105, .32, k)
    # within: boards under each gun, shot, powder kept low at the back, the staff
    planks(EX, -.52, .62, .52, 5, .03, 90); planks(.52, EY, .62, .52, 5, .03, 0); shot(EX + .40, -.66, .02); shot(.66, EY - .42, .02); shot(.62, EY + .40, .02)
    for i, (x, y) in enumerate(((-.62, .50), (-.40, .58), (-.60, .26))): C.keg(x, y, 1., .02, None, i)
    C.sack(-.30, -.60, .02, 20, .95, 0); C.sack(-.52, -.52, .02, -30, .95, 1); C.sack(-.40, -.56, .14, 5, .9, 2)
    rod((-.70, -.20, .02), (-.70, -.20, .50), .016, timber(), seg=6); rod((-.70, .0, .02), (-.70, .0, .50), .016, timber(), seg=6); rod((-.70, -.24, .48), (-.70, .04, .48), .014, timber(1), seg=6)      # a rail with the rammers leaning on it
    for i, y in enumerate((-.16, -.08, -.01)): rod((-.58, y, .02), (-.70, y, .92 + .05 * i), .012, bamboo(i), seg=5); ball(.030, mat('#d8d0b8', .9), None, (-.705, y, .95 + .05 * i), (1, 1, 1.5), seg=8)
    box(.22, .22, .10, (.0, .10, .07), mat('#8f887c', .9, noise=.2, scale=9)); D.flag(.0, .10, 2.55, .62, .40, .1)


# ------------------------------------------------------------------ the battery
def battery_f(x, y):
    e = max(0., min(1., (.98 - abs(x)) / .16)); z = 0.
    for (a, za), (b, zb) in zip(((-.50, 0), (-.47, 0), (-.20, .46), (.02, .46), (.10, .02), (.16, .0)), ((-.47, 0), (-.20, .46), (.02, .46), (.10, .02), (.16, .0), (9, 0))):
        if a <= y <= b: z = za + (zb - za) * (y - a) / (b - a)
    z *= e ** .7
    if y < .12: w = .11 + .34 * max(0, -.02 - y); z = min(z, .20 - .12 * max(0, -.02 - y) + 3 * max(0, abs(x) - w))
    return max(0, z)


def battery():
    """A bank thrown up in a night: earth towards the enemy (-Y), baskets on it, a gap for one gun, boards behind for its wheels."""
    D.ground(.98, .30, .0, .22, .04); earth(battery_f, -1, 1, -.5, .2, .03, None, 5)
    for i, x in enumerate((-.86, -.64, -.42, -.21, .21, .42, .64, .86)): gabion(x, -.09, .44 if abs(x) < .8 else .40, .105, .32, i + 2)
    planks(0, .30, .56, .36, 4, .02, 90); shot(.42, .36); C.sack(-.44, .34, .01, 80, .9, 1); C.sack(-.58, .30, .01, 100, .9, 0)
    rod((-.30, .22, 0), (-.20, .08, .72), .012, bamboo(), seg=5); ball(.030, mat('#d8d0b8', .9), None, (-.198, .077, .74), (1, 1, 1.5), seg=8)      # a rammer against the baskets
    D.flag(.90, .34, 1.45, .34, .22)


# ------------------------------------------------------------------ the rain hut
def rainhut():
    """Shelter for the months of rain before a town that will not yield: a low roof of plaited palm leaves down to the height of a man's waist, the ridge
    along y, open all round; boards to sleep on above the wet, a hearth under the lee end, pots, a jar that catches the water of the roof."""
    cx = -.04; hy, hx, ze, zr = .80, .52, .80, 1.30; ey, ex = hy + .12, hx + .28; zl = ze - (zr - ze) * (ex - hx) / hx
    D.ground(1.06, 1.06, .0, -.02, .04)
    PY = np.linspace(-hy, hy, 4)
    for y in PY:
        for s in (-1, 1): rod((cx + s * hx, y, 0), (cx + s * hx, y, ze - .03), .040, timber(int(y * 7)), r2=.034, seg=8)
    for s in (-1, 1): rod((cx + s * hx, -hy - .06, ze), (cx + s * hx, hy + .06, ze), .034, timber(1), seg=8)
    for y in (-hy, hy): rod((cx, y, 0), (cx, y, zr - .04), .040, timber(2), r2=.032, seg=8)      # a tall post under each end of the ridge
    for y in np.linspace(-hy, hy, 7):
        for s in (-1, 1): rod((cx + s * (ex - .03), y, zl), (cx, y, zr - .03), .024, bamboo(1), seg=6)
    rod((cx, -ey + .04, zr - .02), (cx, ey - .04, zr - .02), .032, timber(), seg=8)
    def slope(s): return lambda q, t: Vector((cx + s * ex * (1 - q), (-ey + 2 * ey * t) * s, zl + .045 + (zr + .03 - zl) * q - .03 * math.sin(math.pi * q)))
    C.cadjan(slope(1), 7, seed=3); C.cadjan(slope(-1), 7, seed=4)
    C.ridge([(cx, -ey - .02 + (2 * ey + .04) * i / 10, zr + .075 + .008 * math.sin(i * 2.3)) for i in range(11)], .050, mat('#8a7648', .95, noise=.35, scale=26, grain=(.4, 4, 4)))
    # under it: two sleeping boards on short legs, rolled mats, a hearth, pots
    for i, y in enumerate((.36, -.10)):
        B = H.Blocks()
        for k in range(5): B.add(cx - .30 + .15 * k, y, .20, .14, .40, .03, ['#b9924e', '#a98445', '#c4a05c'])
        B.done()
        for a in (-.32, .32):
            for b in (-.16, .16): rod((cx + a, y + b, 0), (cx + a, y + b, .19), .020, timber(), seg=6)
        rod((cx - .30, y - .12, .245), (cx + .12, y - .12, .245), .045, mat(('#c9ad6c', '#b89a58')[i], .9, noise=.3, scale=30), seg=8)      # a rolled mat
        box(.26, .20, .05, (cx + .16, y + .06, .24), mat(('#8a5a3c', '#6f6a4a')[i], .95, noise=.2, scale=20), None, (0, 0, 8 * i - 4), .01)      # a folded blanket
    CH.hearth(cx + .02, -.60)
    D.pot(cx + .36, -.70, .9, '#8a452a', .01, False); D.pot(cx - .34, -.66, .7, '#7a3c26', .01, False)
    D.pot(cx + ex + .06, -.52, 1.25, '#96502e', .01, False); ball(.10, mat('#3d5a66', .25), None, (cx + ex + .06, -.52, .30), (1, 1, .08), seg=10)      # the jar under the eaves
    C.bamboos(-.78, .82, .8, 4, 80)
    D.flag(.90, .88, 1.85, .44, .28)


# ------------------------------------------------------------------ the powder cart
def powdercart():
    """A cart on two wheels, its bed roofed with cloth over four hoops and open at both ends, where the kegs are seen. The shafts lie on a prop of two short legs
    side by side. Nothing is yoked to it and nobody is near."""
    D.ground(.50, .44, .0, .0, .04); r = .255; wy = .285; zb = r + .04; x0, x1 = -.44, .26; wood = timber()
    for y in (-wy, wy): wheel(-.10, y, r)
    rod((-.10, -wy - .07, r), (-.10, wy + .07, r), .030, timber(2), seg=8)
    B = H.Blocks()
    for k in range(4): B.add((x0 + x1) / 2, -.165 + .11 * k, zb + .02, x1 - x0, .10, .035, ['#8a6a44', '#7a5c3a', '#96744c'])
    B.done()
    for y in (-.215, .215):
        box(x1 - x0 + .02, .03, .17, ((x0 + x1) / 2, y, zb + .12), mat(('#74502f', '#6a4829')[y > 0], .85, noise=.3, scale=14, grain=(3, .5, .5)))      # the side boards
        tube([(x0, y * .9, zb - .01), (x1, y * .9, zb - .01), (x1 + .28, y * .72, zb - .02), (x1 + .52, y * .60, zb - .03)], .022, wood, seg=6)      # frame and shaft in one pole
    box(.03, .43, .17, (x1, 0, zb + .12), timber(1))
    rod((x1 + .50, -.20, zb - .03), (x1 + .50, .20, zb - .03), .018, timber(1), seg=6)      # the bar across the ends of the shafts
    for y in (-.10, .10): rod((x1 + .40, y, 0), (x1 + .40, y, zb - .05), .020, timber(2), seg=6)      # the prop: two legs
    rod((x1 + .40, -.13, zb - .055), (x1 + .40, .13, zb - .055), .016, timber(), seg=6)
    hz = .36; nh = 4
    arch = lambda x, e=0.: [(x, (.225 + e) * math.cos(math.pi * k / 12), zb + .20 + (hz + e) * math.sin(math.pi * k / 12) ** .8) for k in range(13)]
    for i in range(nh): tube(arch(x0 + .02 + (x1 - x0 - .04) * i / (nh - 1)), .011, bamboo(i), seg=5)
    cot = np.array(lin('#bfb18c')); big = D.fbm(*np.meshgrid(np.linspace(0, 3, 40), np.linspace(0, 3, 40)), 2.2, 9)
    def f(u, v): x = x0 - .03 + (x1 - x0 + .06) * u; a = math.pi * v; return (x, .245 * math.cos(a) * (1 + .02 * math.sin(u * 3 * math.pi * 1.0)), zb + .19 + (hz + .022 - .018 * abs(math.sin(u * 3 * math.pi))) * math.sin(a) ** .8)
    def c(u, v):
        return cot * (1 + .24 * big[int(v * 39), int(u * 39)]) * (1 - .25 * max(0, (abs(2 * v - 1) - .8) / .2)) * (.72 if (v * 4 + .5) % 1 < .04 else 1)
    sheet(f, c, 16, 16)
    for xk in (x0 + .12, x1 - .13):      # kegs at both open ends
        for i, y in enumerate((-.10, .10)): C.keg(xk, y, .78, zb + .04, None, i)
        C.keg(xk, .0, .74, zb + .04 + .21, None, 2)
    C.keg(-.36, -.40, .8, .01, None, 1)
    D.flag(x0 - .02, .26, 1.12, .26, .15, zb + .02)      # a small pennon on a stick at the tail board


# ------------------------------------------------------------------ all by name
THINGS = {'rocketstore': dict(fn=rocketstore, size=1, up=150, side=90, colours=72), 'redoubt': dict(fn=redoubt, size=4, up=240, side=220, colours=88),
          'battery': dict(fn=battery, size=2, up=130, side=110, colours=72), 'battery_y': dict(fn=W.mirrored(battery), size=2, up=130, side=110, colours=72),
          'rainhut': dict(fn=rainhut, size=2, up=170, side=140), 'powdercart': dict(fn=powdercart, size=1, up=100, side=90, colours=72)}
SUFFER = ('rocketstore', 'redoubt', 'battery', 'battery_y', 'rainhut', 'powdercart')
ONLYFALL = ('powdercart',)                       # it does not suffer: it is whole, and then it is gone
RISES = ('rainhut',)                             # the others are thrown up or pitched: no scaffold stands round an earth bank or an awning
# what outlives the fire (ruin.KEEP): boxes x0, x1, y0, y1, top
KEEP = {'rocketstore': [(-.6, .6, -.6, .6, .06)], 'redoubt': [(-2.1, 2.1, -2.1, 2.1, .33)], 'battery': [(-1.1, 1.1, -.6, .6, .18)], 'battery_y': [(-.6, .6, -1.1, 1.1, .18)],
        'rainhut': [(-1.1, 1.1, -1.1, 1.1, .10), (-.5, .5, -.9, -.3, .34)], 'powdercart': [(-.6, .6, -.6, .6, .05)]}
FLAGS = {'rainhut': (.90, .88)}
NEAR = {'rocketstore': ('gabions', 'house'), 'redoubt': ('town_a4', 'barracks'), 'battery': ('gabions', 'house_a4'), 'battery_y': ('gabions', 'house_a4'), 'rainhut': ('house', 'powderhouse'), 'powdercart': ('gabions', 'house')}
PLOT = {'battery': (2, 1), 'battery_y': (1, 2)}


calmed = CH.calmed


def burns(names):
    """As tools/fireplaces.py does it, for these alone and through the lock."""
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    got = {k: FP.places(k) for k in names if k in FP.M['hurts']}
    def edit(m):
        for k, v in got.items(): m['hurts'][k]['burns'] = v
    pa.manifest(edit); print(got)


def proofs():
    """docs/figures/<name>.png: the picture as packed (two sprite pixels to one of the map) on its plot, its damaged states and what is left; below, at the size of the game, between two buildings the game has already, each on its plot, and a swordsman."""
    from PIL import ImageDraw
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    Mf = FP.M; G = (98, 128, 58, 255); out = os.path.join(pa.ROOT, 'docs', 'figures'); cut = lambda f, r: (Image.open(os.path.join(SPR, f)).convert('RGBA').crop((r[0], r[1], r[0] + r[2], r[1] + r[3])), r[4], r[5])
    def whole(k): e = Mf['buildings'].get(k) or Mf['decor'][k]; return cut(e['file'], [0, 0, e['w'], e['h'], e['ax'], e['ay']])
    def plot(k):      # tiles along x and along y
        if k in PLOT: return PLOT[k]
        n = THINGS[k]['size'] if k in THINGS else {'house': 2, 'town': 4, 'barracks': 3, 'powderhouse': 2, 'gabions': 1}[k.split('_a')[0]]; return (n, n)
    u = Mf['units']['swordsman']; man = cut(u['file'], u['frames'][30])
    def row(items, k, gap=14):
        """items: (image, ax, ay, plot or None, label); k: enlargement. All stand on one line."""
        up = max(ay for _, _, ay, _, _ in items); down = max(im.height - ay for im, _, ay, _, _ in items); Wd = sum(im.width for im, *_ in items) + gap * (len(items) + 1); v = Image.new('RGBA', (Wd, up + down + 30), G); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items:
            if n: a, b = n[0] * 2, n[1] * 2; cx, cy = x + ax, up + 14; d.polygon([(cx + (a - b) * 16, cy - (a + b) * 8), (cx + (a + b) * 16, cy + (a - b) * 8), (cx - (a - b) * 16, cy + (a + b) * 8), (cx - (a + b) * 16, cy - (a - b) * 8)], outline=(170, 190, 110, 255))
            v.alpha_composite(colours(im), (x, up + 14 - ay)); x += im.width + gap
        v = v.resize((int(v.width * k), int(v.height * k)), Image.NEAREST if k >= 1 else Image.BOX); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items: d.text((int(x * k) + 2, 2), label, fill=(240, 240, 220, 255)); x += im.width + gap
        return v
    for k, t in THINGS.items():
        if k not in Mf['buildings'] and k not in Mf.get('decor', {}): continue
        top = [(*whole(k), plot(k), k)]
        if k in Mf.get('hurts', {}):
            for i, lab in enumerate(('battered', 'broken')): a, ax, ay, _ = FP.whole(k, i); top.append((Image.fromarray(a.astype(np.uint8)), ax, ay, None, lab))
        if k in Mf.get('falls', {}): e = Mf['falls'][k]; top.append((*cut(e['file'], e['frames'][-1]), None, 'what is left'))
        if k in Mf.get('rises', {}): e = Mf['rises'][k]; top += [(*cut(e['file'], f), None, 'rising %d' % (i + 1)) for i, f in enumerate(e['frames'])][1::2]
        near = NEAR[k]; low = [(*whole(near[0]), plot(near[0]), near[0]), (*whole(k), plot(k), k + ', as in the game'), (*man, None, ''), (*whole(near[1]), plot(near[1]), near[1])]
        a, b = row(top, 2 if t.get('group') == 'decor' else 1), row(low, .5); v = Image.new('RGBA', (max(a.width, b.width), a.height + b.height + 6), G); v.alpha_composite(a); v.alpha_composite(b, (0, a.height + 6)); v.convert('RGB').save(os.path.join(out, k + '.png')); print('proof', k, v.size)


if __name__ == '__main__':
    if NAME == 'burns': burns(SUFFER)
    elif NAME == 'proofs': proofs()
    elif PART:
        if NAME not in SUFFER: sys.exit(NAME + ' is not one of these')
        if PART in ('_rise', '_grow') and NAME not in RISES: sys.exit(NAME + ' has no rising and no mossy picture: it is thrown up or pitched in a day (rise.py would put a scaffold round it)')
        if PART == '_hurt' and NAME in ONLYFALL: sys.exit(NAME + ' has no damaged picture: it is whole, and then it blows up')
        import rise as Q
        Q.THINGS.update(THINGS); Q.LATE |= set('hearth planks shot bundle rocket gabion'.split()); Q.ROOFT |= {'cadjan'}; sys.argv[2] = ASK if PART == '_fall' else NAME
        if PART == '_rise': Q.SPEC[NAME] = dict(flag=FLAGS[NAME], wall='wattle'); Q.run_rise(); sys.exit()
        import hurt as HU, ruin
        ruin.KEEP.update(KEEP); HU.WOOD = True; HU.DUST[1] = '#8a5c3a'      # poles, baskets, cloth and earth: no bricks to fall
        HU.render_layers = calmed(HU.render_layers)
        if NAME in ('redoubt', 'battery', 'battery_y'): HU.cracks = lambda *a, **k: None      # earth slumps, it does not crack like a wall
        if PART == '_grow': import grow; grow.render_layers = calmed(grow.render_layers); grow.run_grow()
        else: HU.run_hurt()
    else:
        import kit; kit.render_layers = calmed(kit.render_layers); run(THINGS)
