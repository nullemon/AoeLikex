"""The land of scenes 3 and 11 (ground.py, fort.py, field.Air) laid under scenes 4 and 5, which look the other way (towards +Y) and keep their scene from picture to picture.
    L = Land(seed, level=(y0, y1), fort=(x, y, yaw), lanes=[y ...], eye=y of the camera's way, box=(x0, x1, y0, y1))
    L.build(air, t, centre, groves, ...)     once: earth, grass, trees, stones, hills, castle        L.near(n)  tufts that bend in the wind and give way to hooves
    L.go(t, tracks)                          every picture                                          L.high(x, y) height of the ground; level between y0 and y1, where hooves must meet it"""
import meadow; from meadow import *      # first: scene 2 has another file of this name
sys.path.insert(0, os.path.join(HERE, '..')); import field, ground, fort; from field import common, NT
sm = ground.sm; RISE = 3.4


class Far(fort.Fort):
    """the same castle from 800 m: its hill needs a third of the points (3 GB less while drawing)"""
    def cliffs(s, m): return super().cliffs(m, 1150, 90)
    def slope(s, m): return super().slope(m, 850, 170)


class Land(ground.Ground, meadow.Meadow):
    def __init__(s, seed, level, castle, lanes=(), eye=None, box=(-40, 40, -5, 40), wind=(-2.4, .8, 0), fore=.10, lush=.70):
        import bpy; s.bpy = bpy; s.level, s.fore, s.lanes, s.eye, s.box = level, fore, list(lanes), eye, box; s.wind = OC.Wind(wind, .42, 2); s.o, s.at = [], np.zeros((0, 5)); s.blow = tuple(np.array(wind[:2]) / np.hypot(*wind[:2])); s.hill = Far((castle[0], castle[1], RISE - 7.), castle[2], 1.15, RISE) if castle else None
        ground.Ground.__init__(s, s.bare, seed, path=s.trod, lush=lush)
    def bare(s, x, y):
        """level where the near ones go; beyond it the plain rises very gently, so that a low eye sees it lie there"""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); b = s.level[1]; far = sm(b + 2, b + 40, y); z = RISE * sm(b, 270, y) + far * (1.1 * (ground.rough(x, y, 70, s.seed + 70, 2) - .5) + .5 * (ground.rough(x, y, 22, s.seed + 74, 2) - .5)); z = z + 9 * sm(900, 2400, y) * (.6 + .8 * ground.rough(x, y, 500, s.seed + 78, 2)); return z + (s.hill.land(x, y) if s.hill else 0)
    def trod(s, x, y):
        """the lanes where horses and feet of the near ones go are trodden, unevenly"""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        if not s.lanes: return 0. * x
        n = ground.noise(x, y, 3.1, s.seed + 80); return np.max([np.exp(-((y - q - .5 * (ground.noise(x, 0 * x + q, 9, s.seed + 81) - .5)) / .34) ** 2) for q in s.lanes], 0) * sm(.25, .65, n) * .8
    def height(s, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); a = s.level[0]; return s.bare(x, y) - .030 * ground.rough(x, y, .8, s.seed, 2) - .03 * s.path(x, y) + sm(-a, -a + 1.5, -y) * s.fore * (.25 + 1.5 * np.clip(ground.noise(x, y, 3, s.seed + 3) - .3, 0, 1))
    high = height
    def near(s, air, n, t=0., whip=None):
        """tufts of the same making, each an object of its own; tall ones in patches, low where the eye and the near ones go"""
        g = np.random.RandomState(s.seed + 9); m = ground.leafy('near', air); K = {}; x0, x1, y0, y1 = s.box; link = s.bpy.context.scene.collection.objects.link
        for k in ('turf', 'mid', 'tall', 'gold', 'flower', 'flat'): K[k] = [field.mesh('near', *(lambda q: (q[0], q[1]))(q), [m], False, c=q[2]) for q in (ground.tuft(k, 700 + i, t, 1.9 * i, 0, s.blow) for i in range(5))]
        x = g.uniform(x0, x1, n * 3); y = y0 + (y1 - y0) * g.rand(n * 3) ** 1.35; c = s.cover(x, y); p = s.trod(x, y); keep = g.rand(n * 3) < .30 + .75 * c; x, y, p = (q[keep][:n] for q in (x, y, p)); e = ground.rough(x, y, 7, s.seed + 40, 3) + g.normal(size=len(x)) * .06; dry = ground.rough(x, y, 15, s.seed + 44, 2) + g.normal(size=len(x)) * .07; fl = ground.noise(x, y, 5, s.seed + 48); k = np.where(e < .40, 0, np.where(e < .55, 1, np.where(dry > .56, 3, 2))); k = np.where((fl > .72) & (k < 2), 4, k); k = np.where(p > .35, 5, np.where((p > .15) & (k > 1), 1, k)); names = ('turf', 'mid', 'tall', 'gold', 'flower', 'flat')
        size = g.uniform(.75, 1.25, len(x)) * np.where((k == 2) | (k == 3), .72, 1)      # not higher than the eye
        if s.eye is not None: d = np.abs(y - s.eye); k[d < 1.1] = 0; k[(y < -.75) & (k > 1)] = 1; size *= np.where(d < 1.1, .7, 1)
        if whip: w = (y > whip[0]) & (y < whip[1]) & (g.rand(len(x)) < whip[2]) & (ground.noise(x, 0 * x, 2.3, s.seed + 60) > .38); k[w] = np.where(dry[w] > .5, 3, 2); size[w] *= .74      # before the near ones: tall grass in patches, it whips past the eye
        z = s.height(x, y); at = []
        for i in range(len(x)): o = s.bpy.data.objects.new('tuft', K[names[k[i]]][g.randint(5)]); link(o); s.o.append(o); at.append((x[i], y[i], z[i] - .01, g.normal() * .35, size[i]))      # they lean with the wind already: turned only a little
        s.at = np.array(at); return len(x)
    def go(s, t, tracks=()):
        if len(s.at): meadow.Meadow.go(s, t, tracks)
        for o, a in s.sway:      # the standing grass in its five moments of the wind
            V = ground.tuft(a[0], a[1], t, a[2], a[3], s.blow)[0]; o.data.vertices.foreach_set('co', V.astype('f').ravel()); o.data.update()
    sway = ()
    def build(s, air, t, centre, groves, grassy, rings, view=(math.pi - 1.25, math.pi + 1.25), rocks=1., avoid=None, near=80, ranges=130., live=True, each=2):
        bpy = s.bpy; old = set(bpy.data.objects); s.mesh(air, centre, *view, near=near, nr=440, na=640); q = set(bpy.data.objects); s.grass(air, t, centre, grassy, wind=s.blow, rings=rings)
        if live:
            O = sorted((o for o in bpy.data.objects if o.name.startswith('grass_')), key=lambda o: o.name); L = [(k, 10 * i + v, -2 * math.pi * p / 5, lod) for _, _, _, lod in rings for i, k in enumerate(('turf', 'mid', 'tall', 'gold', 'flower', 'flat')) for v in range(2) for p in range(5)]; assert len(O) == len(L), (len(O), len(L)); s.sway = list(zip(O, L))
        s.stones(air, centre, grassy, far=120, much=rocks); s.trees(air, groves, seed=s.seed + 2, each=each, avoid=avoid)
        if s.hill: s.hill.build(air, t)
        if ranges is not None:
            a = set(bpy.data.objects); h = s.hill or fort.Fort((0, 9999, RISE - 7.), 0, 1.15, RISE); h.ranges(air)
            for o in set(bpy.data.objects) - a: o.rotation_euler = (0, 0, R(ranges - 270))      # fort.py builds them towards -Y; ranges: the bearing they stand at
        new = set(bpy.data.objects) - old
        for o in new: o.cycles.use_motion_blur = o.cycles.use_deform_motion = False      # all of this stands; only the eye moves (saves memory and time)
        return new


def banks(air, places, t, seed):
    """banks of mist; the veil must not be laid over them a second time, or their sheets show an edge"""
    import bpy; old = set(bpy.data.materials); field.wisps(air, places, t, seed, True)
    for m in set(bpy.data.materials) - old: m['air'] = 1


def light(s, air, OF, sun, power, colour, expo, angle=.6):
    """our sky, our sun, the picture as in scenes 3 and 11, in place of the sky of the older films"""
    air.world(); l = next(o for o in s.s.objects if o.type == 'LIGHT' and o.data.type == 'SUN'); l.data.energy, l.data.color, l.data.angle = power, colour, R(angle); l.matrix_world = __import__('mathutils').Matrix(OF.look(V3(*air.sun), (0, 0, 0)).tolist()); v = s.s.view_settings; v.use_white_balance = False; v.look = 'AgX - Medium High Contrast'; v.exposure = expo; c = s.s.cycles; s.s.render.use_persistent_data = False; c.debug_use_compact_bvh = True; c.transparent_max_bounces = 24; c.sample_clamp_direct = 12.; c.sample_clamp_indirect = 4.
def sunway(bearing, high): return np.array([math.cos(R(bearing)) * math.cos(R(high)), math.sin(R(bearing)) * math.cos(R(high)), math.sin(R(high))])
def tame(objs, crease=1.6, deep=.5):
    """the hide of the elephants seen from near: creases finer and half as deep, or it looks like dry mud"""
    for o in objs:
        for m in (o.data.materials if o.type == 'MESH' else ()):
            if m and m.node_tree and not m.get('near') and (v := [n for n in m.node_tree.nodes if n.type == 'TEX_VORONOI']):
                m['near'] = 1
                for n in v: n.inputs['Scale'].default_value *= crease
                for n in m.node_tree.nodes:
                    if n.type == 'BUMP': n.inputs['Strength'].default_value *= deep
def soft(OA):
    """foot soldiers in soft coats, as in scenes 3 and 11"""
    import host; M = host.calm(OA); return M
class Ranks(field.Host):
    """beasts of the host of scene 3 that stand in the mist and breathe"""
    def go(s, dk):
        import bpy; now = dict(s.have)
        for (name, k), me in now.items():
            s.have = {}; q = s.at(name, k + dk); V = np.zeros(len(q.vertices) * 3, 'f'); q.vertices.foreach_get('co', V); me.vertices.foreach_set('co', V); me.update(); bpy.data.meshes.remove(q)
        s.have = now


def spare(s):
    """gives back what the building needed, so that the drawing has room: 2 GB here"""
    import gc; gc.collect()
    try: import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0)
    except OSError: pass
def film(Scene):
    if len(sys.argv) < 6: sys.exit(sys.modules['__main__'].__doc__)
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); T = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if T:
        S = Scene(w, spp); spare(S)
        for i in T: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
