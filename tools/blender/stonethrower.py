"""The stone thrower of a siege about 1300: a long beam on two trestles, a box of stones at its short end, a sling at its long one, on four low wheels.
Barani writes that the Sultan had such machines made before Ranthambore and calls them "western" ones; how they looked in India nobody drew. Form after the general build of the time, ours.

    python3 tools/blender/stonethrower.py <outdir> stonethrower:<dir>     one direction (0-7); FR=0,5 renders only some pictures
    python3 tools/blender/stonethrower.py <outdir> sheet:stonethrower     packs the eight directions into <outdir>; 'kit.py <outdir> install' copies them into the game
"""
import os
from kit import *
from core import OUT, WHAT
import core
R = math.radians; PI2 = 2 * math.pi
PIVOT = 1.34; LONG, SHORT = 1.62, .66      # the axle of the beam above the ground; its two arms
REST = 218      # the beam lies back, tied down
SHOT = [214, 186, 140, 96, 62, 74]      # the throw: falling box, rising beam, the last ones swing out
WIND = [78, 104, 132, 160, 188, 210]      # it is hauled down again

def machine():
    import gunpowder as gp
    from horse import DYE as D, Kit, TIMBER, METAL, CLOTH
    V = Vector
    class Thrower(gp.Cannon):
        def __init__(self): self.root = joint(); self.build()
        def build(self):
            hue = lambda h: V(core.lin(h)[:3]); wood, pale, dark, iron = hue('#7d5b3c'), hue('#9c7852'), hue('#57402c'), hue('#4c4f54'); c = self.car = joint(self.root); W, B = Kit(), Kit()
            beam = lambda a, b, r, col, n=8: W.tube([V(a), V(b)], r, col, n)
            for y in (1, -1):
                beam((-1.02, y * .42, .24), (.98, y * .42, .24), .062, wood)      # the two long sills
                for x in (-.56, .60): beam((x, y * .43, .26), (x * .10, y * .33, PIVOT + .02), .050, pale)
                beam((.02, y * .42, .26), (.0, y * .33, PIVOT + .02), .044, wood)
                beam((-.33, y * .39, .72), (.36, y * .39, .72), .034, dark)
                for x in (-1.02, .98): B.lathe((x, y * .42, .24), (1 if x > 0 else -1, 0, 0), [(-.03, .068, iron), (.02, .068, iron), (.02, .001, iron)], 8)
                for x, z in ((-.54, .32), (.58, .32), (-.06, PIVOT - .08), (.06, PIVOT - .08)): B.tube([(x - .05, y * .44, z), (x + .05, y * .44, z)], .062, hue('#b99a5e'), 8)      # rope bindings
                beam((-.80, y * .42, .27), (-.50, y * .40, .80), .026, dark, 6)
            for x in (-.98, -.50, .52, .94): beam((x, -.50, .24), (x, .50, .24), .048, dark)
            for k in range(5): W.rows([[V((-.94 + a * .055 + .10 * k, y, .305 + b * .012)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for y in (-.40, .40)], [[(pale, wood, pale * .85)[k % 3]] * 5] * 2)      # the floor under the sling
            beam((-.70, -.40, .47), (-.70, .40, .47), .050, pale)      # the drum by which the beam is hauled down, with its bars
            for y in (-.44, .44):
                for a in (20, 110): q = V((math.cos(R(a)), 0, math.sin(R(a)))) * .20; beam(V((-.70, y, .47)) - q, V((-.70, y, .47)) + q, .018, dark, 6)
            B.tube([(-.70, -.10, .47), (-.70, .10, .47)], .068, hue('#c8ab70'), 8); beam((0, -.42, PIVOT), (0, .42, PIVOT), .050, dark)
            # bands of the owner's colour on the sills, and a strip of cloth on each trestle
            for y in (1, -1):
                for x in (-.24, .26): B.tube([(x - .10, y * .42, .24), (x + .10, y * .42, .24)], .069, D['team'], 8)
            W.make(TIMBER, c); B.make(CLOTH, c); self.wheels = []
            for x in (-.74, .74):
                for y in (1, -1):
                    w = joint(c, (x, y * .53, .20)); self.wheels.append(w); G = Kit(); G.lathe((0, -y * .035, 0), (0, y, 0), [(0, .001, wood), (0, .185, wood), (.004, .20, dark), (.066, .20, dark), (.07, .185, pale), (.07, .05, pale), (.10, .045, iron), (.10, .001, iron)], 18)
                    for k in range(3): a = PI2 * k / 3; G.tube([(.06 * math.cos(a), y * .04, .06 * math.sin(a)), (.17 * math.cos(a), y * .04, .17 * math.sin(a))], .014, dark, 5)
                    G.make(TIMBER, w)
            a = self.arm = joint(c, (0, 0, PIVOT)); W, B = Kit(), Kit(); W.tube([(-SHORT, 0, 0), (0, 0, 0)], .085, wood, 9); W.tube([(0, 0, 0), (LONG * .5, 0, 0)], .078, wood, 9); W.tube([(LONG * .5, 0, 0), (LONG, 0, 0)], .056, pale, 9)
            for x in (-.40, -.10, .12, .46, .82, 1.16): B.tube([(x - .035, 0, 0), (x + .035, 0, 0)], .098 - .022 * max(0, x) / 1.2 - (.012 if x > .7 else 0), D['team'] if x in (.46, 1.16) else hue('#c8ab70'), 8)
            B.tube([(LONG - .02, 0, 0), (LONG + .07, 0, .035)], .020, iron, 6); W.make(TIMBER, a); B.make(CLOTH, a)
            h = self.box = joint(c); W, B = Kit(), Kit()      # the box of stones hangs from the short end and stays upright
            slab = lambda x0, x1, y0, y1, z0, z1, col: W.rows([[V((x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1), (y0, z0))] for x in (x0, x0, x1, x1)], [[col] * 5] * 4)
            for k in range(4): z = -.62 + .10 * k; col = (wood, pale, wood * .85, pale * .9)[k]; slab(-.24, .24, -.235, -.20, z, z + .094, col); slab(-.24, .24, .20, .235, z, z + .094, col); slab(-.24, -.205, -.20, .20, z, z + .094, col); slab(.205, .24, -.20, .20, z, z + .094, col)
            slab(-.22, .22, -.21, .21, -.63, -.60, dark)
            for y in (-1, 1): W.tube([(0, y * .22, -.30), (0, y * .12, 0)], .026, dark, 6)
            for x in (-.25, .25):
                for y in (-.24, .24): W.tube([(x, y, -.64), (x, y, -.20)], .022, dark, 6)
            W.make(TIMBER, h); rn = core.rnd
            for k in range(15): ball(.075 + .02 * (k % 3), mat(('#8d8478', '#a39a8a', '#776f64')[k % 3], .95, noise=.2, scale=10), h, (-.14 + .07 * (k % 5), -.13 + .13 * (k // 5), -.235 + .02 * (k % 2)), (1, 1, .8), seg=8)
            self.sling = {}
            for f in range(-1, len(SHOT) + len(WIND)): j = joint(c); self.sling[f] = j; self.rope(j, f, hue)
        def tip(self, a): a = R(a); return Vector((math.cos(a), 0, math.sin(a))) * LONG + Vector((0, 0, PIVOT))
        def angle(self, f): return REST if f < 0 else SHOT[f] if f < len(SHOT) else WIND[f - len(SHOT)]
        def rope(self, j, f, hue):
            """The sling in this picture: under the beam while it is loaded, trailing while it rises, open and empty afterwards."""
            from horse import Kit, CLOTH
            t = self.tip(self.angle(f)); K = Kit(); col = hue('#d2b67c'); hide = hue('#6e4a2c')
            if f <= 0: pouch = Vector((-.62, 0, .40))
            elif f == 1: pouch = t + Vector((-.30, 0, -.52))
            elif f == 2: pouch = t + Vector((-.62, 0, .02))
            elif f == 3: pouch = t + Vector((-.15, 0, .60))
            else: pouch = None
            if pouch:
                for y in (-1, 1): m = (t + pouch) / 2 + Vector((0, y * .05, -.05 if f <= 0 else 0)); K.tube([t, m, pouch + Vector((0, y * .09, .02))], .012, col, 5)
                K.tube([pouch + Vector((0, -.10, .02)), pouch + Vector((0, 0, -.09)), pouch + Vector((0, .10, .02))], .045, hide, 7); ball(.095, mat('#a39a8a', .95, noise=.2, scale=9), j, pouch + Vector((0, 0, .02)), seg=12)
            else:
                sway = {4: (.34, -.36), 5: (.12, -.48)}.get(f, (-.05, -.5)); low = t + Vector((sway[0], 0, sway[1])); low.z = max(low.z, .10)
                K.tube([t, (t + low) / 2 + Vector((.03, .03, 0)), low], .012, col, 5); K.tube([t, (t + low) / 2 + Vector((-.03, -.03, .04)), low + Vector((-.03, -.05, .08))], .012, col, 5); K.tube([low + Vector((0, 0, .03)), low + Vector((0, 0, -.07))], .035, hide, 7)
            if f < 0 or f >= len(SHOT):      # hauled by a rope to the drum; when it is loaded a hook holds it
                a = R(self.angle(f)); q = Vector((math.cos(a), 0, math.sin(a))) * LONG * .72 + Vector((0, 0, PIVOT)); K.tube([q, Vector((-.70, 0, .50))], .014, col, 5)
            K.make(CLOTH, j)
        def pose(self, anim, i, n, d):
            f = -1 if anim in ('idle', 'walk') else i if anim == 'attack' else len(SHOT) + i; a = self.angle(f)
            self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.arm.rotation_euler = (0, -R(a), 0); s = R(a + 180); self.box.location = (SHORT * math.cos(s), 0, PIVOT + SHORT * math.sin(s)); self.box.rotation_euler = (0, R({1: 10, 2: 16, 3: 10, 4: -14, 5: 8}.get(f, 0)), 0)
            for w in self.wheels: w.rotation_euler = (0, R(120 * i / 4) if anim == 'walk' else 0, 0)
            for k, j in self.sling.items():
                for o in j.children_recursive: o.hide_render = k != f
            bpy.context.view_layer.update()
    return Thrower

def job():
    import pixel_art as px
    K = 'stonethrower'; px.SETS[K] = [('idle', 1, '', None), ('walk', 4, '', None), ('attack', len(SHOT), '', None), ('wind', len(WIND), '', None)]; px.TIMES[K] = {'attack': .75, 'wind': 5.2}; px.TWIN[K] = {}
    px.MOUNTED = (*px.MOUNTED, K); px.Mounted = lambda kind: machine()(); px.SIZE = .86; px.SW, px.SH, px.SAX, px.SAY = core.fit(400, 420, 200, 290)
    if WHAT.startswith('sheet:'):
        entry = {}; px.SPR = OUT; px.manifest = lambda edit: edit({'units': entry}); import sheets; sheets.SPR = OUT
        px.assemble(K); json.dump({'group': 'units', 'entry': entry[K]}, open(os.path.join(OUT, K + '.json'), 'w'))
    else: px.render_dir(K, int(WHAT.split(':')[1]))

if __name__ == '__main__': job(); print('done', WHAT)
