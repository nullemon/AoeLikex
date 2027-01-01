"""The palace of Pataliputra for opening 6 (about 300 BCE), its canal and its park. No people.

KNOWN (looked up 28 December 2026)
- Kumhrar in Patna, dug by D. B. Spooner 1912-13 and again 1951-55 (en.wikipedia.org/wiki/Kumhrar): 80 pillars, 8 rows of 10, 4.57 m from pillar to pillar; monoliths of
  black spotted buff sandstone, 9.75 m long, 2.74 m of it in the ground: 7.01 m to be seen. No other stone work was found: a roof of timber is assumed, and no walls round it.
  South of the hall seven platforms of timber, thought to have carried a stairway to a canal, to welcome guests. Whether Chandragupta or Ashoka built the hall is disputed.
- Curtius Rufus, History of Alexander 8.9 (philipharland.com, Indians: Curtius Rufus): the king's palace has gilded pillars; over all of them runs a vine carved in gold, and
  silver figures of birds adorn the building. He speaks of Indian kings in general, not of this house.
- Aelian, On Animals 13.18 (attalus.org/translate/animals13.html): neither Susa nor Ecbatana can be compared with the residence of the greatest Indian king; tame peacocks and
  pheasants in the parks, tended shrubs, shady groves with interwoven boughs, evergreen trees.
- Lomas Rishi cave, Barabar hills (en.wikipedia.org/wiki/Lomas_Rishi_Cave): a front of stone that copies timber: curved gable, lattice, a line of elephants along the arch. There
  they walk towards small stupas: these are left out here, nothing sacred is shown. Vaulted roofs, galleries with railings and pots on the ridge: town scenes of Bharhut and Sanchi.
MEASURED BY what was really built in that age: Persepolis (about 200 years older), hall with 72 stone columns, 18 to 25 m high; Karla (some centuries younger, cut in rock after timber halls),
  vault with teak ribs about 14 m wide and up to 14 m high, 38 to 45 m long, horseshoe window in front (figures as given in CITY.md, 28 December). So the palace itself stays under 32 m above its terrace.
OURS (not known): that a storey and a vaulted hall stood on the pillars, the side halls and galleries (about 160 m broad), towers, colours, lattice, the high stone terrace (the find is timber platforms; Persepolis has the stone one), that the canal runs straight
  to the town (the real one lay south of the hall), pillars seen 10 m instead of 7, that the gilding of Curtius belongs to this hall.

    from palace6 import build, free, X_TOWN, land          build(mats) puts everything into the scene; free(x, y): no house of the town may stand there
"""
import math, os, sys
import numpy as np
from opening_film import Mat, flat_mesh, lin
from opening_elephant import speck
import opening_cloth as OC, opening_land as LA
V3 = lambda x, y, z: np.array((x, y, z), float); R = math.radians
def sm(x, a, b): q = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
X_TOWN = 112.                                    # the last house of the great street ends here; then come the quay, the canal and the park
CANAL, WATER, BROAD = (122., 262.), .2, 23.     # where the canal begins and ends, height of the water, half its breadth
LOW, TERR, FLOOR, STEP = 3.6, 11.6, 13.8, 4.57              # height of the ground at the canal, of the king's terrace (8 m of dressed stone in two steps, as at Persepolis), of the floor of the great hall, from pillar to pillar
FX, SEEN = 284., 10.                             # the front row of pillars; how much of a pillar is seen (Kumhrar: about 7 m; the 10 m are the owner's wish, Persepolis had 18 m and more)
TOP = FLOOR + SEEN
SUN_AT = TOP + 5.9 + 5.1                         # the heart of the lattice: here the sun stands, seen from the last place of the camera
OAK, DARK, PALE, TEAK = '#5f4029', '#422c1c', '#7c5a3a', '#6e4526'
def rise(x): x = np.asarray(x, float); q = np.clip((x - 60) / 420, 0, 1); p = np.clip((x - 200) / 190, 0, 1); return 15. * q * q * (3 - 2 * q) * (1 - .84 * p * p * (3 - 2 * p))      # as in the town up to x = 230; behind the palace the land falls to the Ganga (the river is known, its distance here is ours)
RIVER = (640., 1290., 1.1)
def park(x): return np.interp(x, (108, 122, 200, 262), (float(rise(108)), .85, 1.5, LOW))
EDGE = (263.4, 268.6, 7.7, 352., 97.)            # front of the lower and of the upper step, height of the lower one, back, half the breadth
def ground(x, y): return (float(park(x)) if abs(y) < 77 else float(rise(x))) if x < 262 else (EDGE[2] if x < EDGE[1] else TERR) if x < EDGE[3] and abs(y) < EDGE[4] else LOW if x < 330 else float(rise(x))
def side(x): return float(np.interp(x, (250, 262), (74., 104.)))          # half the breadth of the king's park; beyond it stands the town
def free(x, y): return (X_TOWN - 5 < x < 440 and abs(y) < side(x) + 4) or RIVER[0] - 25 < x < RIVER[1] + 40 or (x > 318 and abs(y) < .33 * x)          # behind the palace meadows run down to the bank, the town goes on left and right


# ------------------------------------------------------------------ stuffs
DAWN, RIPPLES = [], []
def stuffs():
    m = {}
    n = Mat('polished'); g = n.attr('g'); a, s = n.noise(g, 1.3, 4), n.noise(g, 34., 2, .5); spot = n.map(s, .60, .66); n.set(Base_Color=n.mix(n.f('MULTIPLY', spot, .75), n.mix(n.map(a, .3, .7), '#cda678', '#e4c8a2'), '#3b2f27'), Roughness=.09, Specular_IOR_Level=.6, Coat_Weight=1., Coat_Roughness=.03); m['stone'] = n.m
    n = Mat('gilded'); g = n.attr('g'); a, b, c = n.noise(g, 1.8, 5, .65), n.noise(g, 26., 3), n.noise(g, 5.5, 5, .7); ao = n.N.new('ShaderNodeAmbientOcclusion'); ao.samples = 4; ao.inputs['Distance'].default_value = .35; deep = n.map(ao.outputs['AO'], .25, .85, 1., 0.); worn = n.f('MAXIMUM', n.map(c, .56, .70, 0., .5), n.f('MULTIPLY', deep, .6)); base = n.mix(n.map(a, .35, .7), '#e2a04a', '#b06c2a'); n.set(Base_Color=n.mix(worn, base, '#3a2212'), Metallic=n.map(worn, 0., 1., 1., .55), Roughness=n.map(worn, 0., 1., .20, .60), Normal=n.bump(b, .0015)); m['gold'] = n.m
    n = Mat('lamplit6'); g = n.attr('g'); n.L.new(n.node('Emission', n.mix(n.map(n.noise(g, .9, 3), .3, .7), '#ffae5a', '#a8541c'), 1.0), n.o.inputs[0]); m['lamp'] = n.m
    n = Mat('leafgold6'); n.set(Base_Color='#ffb02a', Metallic=.45, Roughness=.25); m['leafgold'] = n.m
    n = Mat('silvern'); g = n.attr('g'); n.set(Base_Color='#dcdad2', Metallic=1., Roughness=.24); m['silver'] = n.m
    n = Mat('floor6'); g = n.node('NewGeometry', out=0); q = n.v('MULTIPLY', g, (.55, 7., 1.)); a, b = n.noise(q, 1., 5, .6), n.noise(g, .35, 4); n.set(Base_Color=n.mix(n.map(a, .3, .7), '#3e2514', '#70482a'), Roughness=n.map(b, .3, .7, .10, .24), Coat_Weight=.6, Coat_Roughness=.08, Normal=n.bump(a, .0016)); m['floor'] = n.m
    n = Mat('canal6'); g0 = n.node('NewGeometry', out=0); flow = n.N.new('ShaderNodeCombineXYZ'); RIPPLES[:] = [flow]; g = n.v('ADD', g0, flow.outputs[0]); a, b = n.noise(n.v('MULTIPLY', g, (1.6, .42, 1.)), 1.5, 5, .60), n.noise(g, .05, 3); n.set(Base_Color='#0d1712', Roughness=.035, Specular_IOR_Level=.75, IOR=1.33, Normal=n.bump(a, .0125)); m['water'] = n.m
    # the sun's path: glints on the ripples, close together in the middle, single ones at the sides, broader towards us; only for the eye
    p = n.node('SeparateXYZ', g0).node.outputs; u = n.f('DIVIDE', n.f('ABSOLUTE', p[1]), n.map(p[0], 122., 241., 4.6, 1.5)); tall = n.noise(n.v('MULTIPLY', g, (1.15, .36, 1.)), 1., 5, .62); low = n.map(u, 0., 2., .43, .74); spark = n.map(tall, low, n.f('ADD', low, .075), 0., 1., 'SMOOTHSTEP'); soft = n.f('MULTIPLY', n.f('EXPONENT', n.f('MULTIPLY', n.f('MULTIPLY', u, u), -1.3)), .07); k = n.f('MULTIPLY', n.f('MULTIPLY', n.f('ADD', n.f('MULTIPLY', spark, n.map(u, 1.2, 2.2, 1., 0.)), soft), n.map(p[0], 234., 241., 1., 0.)), n.node('LightPath')); k = n.f('MULTIPLY', k, 1.); DAWN.append((k.node.inputs[1], .12, 3.2))
    e = n.node('Emission', n.mix(n.map(u, 0., 1.4), '#ffc868', '#ff9a35'), k); j = n.N.new('ShaderNodeAddShader'); n.L.new(n.b.outputs[0], j.inputs[0]); n.L.new(e, j.inputs[1]); n.L.new(j.outputs[0], n.o.inputs[0])
    n = Mat('park6'); g, c = n.node('NewGeometry', out=0), n.col('c'); a, b, f = n.noise(g, .16, 5, .6), n.noise(g, 2.2, 5, .7), n.noise(g, 16., 3, .7); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .72, 1.22), n.map(b, .3, .7, .72, 1.25))), Roughness=.95, Normal=n.bump(n.f('ADD', b, n.f('MULTIPLY', f, .5)), .05)); m['park'] = n.m
    n = Mat('thatch6'); g, c = n.attr('g'), n.col('c'); q = n.v('MULTIPLY', g, (1., 26., 26.)); a, f, lay = n.noise(q, 1., 4, .65), n.noise(g, .35, 4), n.f('FRACT', n.f('DIVIDE', n.node('SeparateXYZ', n.v('ADD', g, n.v('SCALE', n.noise(g, 1.4, 3, out=1), .22))).node.outputs[0], .95)); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.f('MULTIPLY', n.map(a, .3, .7, .6, 1.3), n.map(f, .3, .7, .8, 1.15)), n.map(lay, 0., .14, .5, 1.))), Roughness=.8, Sheen_Weight=.4, Sheen_Roughness=.4, Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', n.map(lay, 0, .12), 1.6)), .05)); m['thatch'] = n.m
    n = Mat('lotus6'); g = n.attr('g'); a = n.noise(g, 2.2, 4); n.set(Base_Color=n.mix(n.map(a, .35, .7), '#f6bd4e', '#c98430'), Metallic=1., Roughness=.24); t = n.node('BsdfTranslucent', lin("#ffb347").tolist()); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .45; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); m['lotus'] = n.m
    n = Mat('fall6'); n.set(Base_Color='#e8eef0', Roughness=.15, Specular_IOR_Level=.8); t = n.node('BsdfTranslucent', (.95, .97, 1., 1.)[:3]); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .6; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); m['fall'] = n.m
    n = Mat('hanging6'); g, c = n.attr('g'), n.col('c'); n.set(Base_Color=n.v('SCALE', c, n.map(n.noise(g, 2.5, 4), .3, .7, .75, 1.15)), Roughness=.85, Sheen_Weight=.3); m['cloth'] = n.m
    return m


def ball(b, p, r, col, mat, seg=12, tilt=None):
    """An egg with the half axes r round p."""
    u, v = np.meshgrid(np.linspace(.02, math.pi - .02, 8), np.arange(seg) * 2 * math.pi / seg, indexing='ij'); P = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3) * r; P = P if tilt is None else P @ np.asarray(tilt).T
    i, j = np.meshgrid(np.arange(7), np.arange(seg), indexing='ij'); q = (j + 1) % seg; b.add(P + p, np.stack([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + q, i * seg + q], -1), col, mat, vary=.05)
def tube(b, P, r, col, mat, seg=7):
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; r = np.broadcast_to(r, len(P)); x = np.cross(d, (0, 0, 1.)); k = np.linalg.norm(x, axis=1) < 1e-3; x[k] = (1, 0, 0); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(d, x); a = np.arange(seg) * 2 * math.pi / seg
    V = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(seg), indexing='ij'); q = (j + 1) % seg; b.add(V, np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1), col, mat, vary=.04)


POSE = np.random.RandomState(99)
def elephant(b, o, ux, uz, k, col, mat=0):
    """A walking elephant as a carved relief: o its feet, ux where it walks, uz up, k its height in metres."""
    G_ = POSE; sw, tr, hd, bt = G_.uniform(-.09, .09, 4), G_.randint(4), G_.uniform(-.04, .06), G_.uniform(.88, 1.10); ux, uz = np.asarray(ux, float), np.asarray(uz, float); n = np.cross(ux, uz); M = np.stack([ux, n, uz], 1); at = lambda x, z, d=0.: o + (ux * x + uz * z + n * d) * k
    def egg(x, z, a, c, t=0.): q = np.array([(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))]).T; ball(b, at(x, z), np.array((a, .16, c)) * k, col, mat, 10, M @ q)
    egg(-.05, .64, .50, .30 * bt); egg(.44, .74 + hd, .22, .23); egg(.33, .68 + hd, .15 * bt, .22)
    for i, (x, q) in enumerate(((-.40, .07), (-.24, -.08), (.16, -.06), (.31, .10))): e = q + sw[i]; lift = max(0., sw[i] - .05) * 1.6; tube(b, [at(x, .55), at(x + e * .5, .28 + lift), at(x + e, lift)], np.array((.115, .09, .095)) * k, col, mat, 7)
    tube(b, [at(x, z + hd * (1 - i / 4)) for i, (x, z) in enumerate((((.58, .74), (.70, .58), (.73, .36), (.79, .18), (.90, .16)), ((.58, .74), (.70, .56), (.70, .34), (.62, .18), (.52, .16)), ((.58, .74), (.74, .66), (.88, .72), (.94, .88), (.86, 1.0)), ((.58, .74), (.69, .55), (.71, .33), (.70, .15), (.72, .02)))[tr])], np.array((.10, .075, .055, .042, .03)) * k, col, mat, 7); tube(b, [at(.56, .58, .10), at(.72, .50, .12), at(.86, .56, .12)], np.array((.03, .026, .01)) * k, PALE, mat, 6); tube(b, [at(-.54, .72), at(-.62, .5), at(-.60, .3)], .018 * k, col, mat, 5)


def bird(b, p, turn, k, mat=2):
    """A small bird that sits: body, head, bill, long tail."""
    c, s = math.cos(turn), math.sin(turn); M = np.array([(c, -s, 0), (s, c, 0), (0, 0, 1.)]); at = lambda *q: p + M @ np.array(q, float) * k; t = R(28); T = M @ np.array([(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))]).T
    ball(b, at(0, 0, .42), np.array((.42, .24, .24)) * k, '#ffffff', mat, 10, T); ball(b, at(.36, 0, .76), np.array((.18, .15, .16)) * k, '#ffffff', mat, 8); tube(b, [at(.48, 0, .76), at(.68, 0, .72)], np.array((.06, .01)) * k, '#ffffff', mat, 5); tube(b, [at(-.25, 0, .32), at(-.7, 0, .12), at(-1.15, 0, -.02)], np.array((.13, .11, .07)) * k, '#ffffff', mat, 6)


# ------------------------------------------------------------------ the houses of the king
def prof(half, rise_, q, e):
    """The bow of a roof as Works.vault draws it: e from -1 to 1 along the bow; sideways and up."""
    if half > 2.6 or half < 1.3:      # great arches and windows: a broad round horseshoe with a small point, as at Lomas Rishi, not a tall pointed one
        a = np.asarray(e) * R(128.); k = -math.cos(R(128.)); return np.sin(a) * (half + q), (np.cos(a) + k) / (1 + k) * (rise_ + q * 1.55) - q * .55 * (np.abs(np.asarray(e)) ** 3) + .085 * rise_ * np.exp(-np.abs(np.asarray(e) / .085) ** 1.25)
    a = np.asarray(e) * R(108.); return np.sin(a) * (half + q), (np.cos(a) + .31) / 1.31 * (rise_ + q) + .10 * rise_ * np.exp(-(np.asarray(e) / .10) ** 2)


def blossom(b, p, r, petals=10, mat=11, X=(-1., 0, 0), turn=0., col='#ffffff'):
    """An open lotus, flat in the plane across X: two rings of petals round a boss."""
    X = np.asarray(X, float); up = np.array((0, 0, 1.)); sd = np.cross(up, X)
    for ring, (k, r0, r1, w, lift) in enumerate(((petals, .26, 1., .27, 0.), (petals, .18, .70, .20, .10))):
        for i in range(k):
            a = turn + (i + .5 * ring) * 2 * math.pi / k; d = sd * math.cos(a) + up * math.sin(a); e = sd * -math.sin(a) + up * math.cos(a); t = np.linspace(0, 1, 6); wd = w * r * np.array((.35, .8, 1., .86, .5, .02)) * 10 / k; mid = p + d * (r * (r0 + (r1 - r0) * t))[:, None] + X * (r * (lift + .10 * np.sin(math.pi * t)))[:, None]
            b.add(np.stack([mid - e * wd[:, None], mid + X * r * .05, mid + e * wd[:, None]], 1), OC.grid_faces(6, 3), col, mat, vary=0)
    b.post(p - X * .04 * r, p + X * .18 * r, 1, 1, col, 9 if mat != 1 else 1, 14, [(0, .24 * r), (.6, .24 * r), (.85, .17 * r), (1., .01)])


def bow(half, rise_, q, x, y, z, n=61): e = np.linspace(-1, 1, n); u, v = prof(half, rise_, q, e); return np.stack([np.full(n, float(x)), y + u, z + v], 1)
def rib(b, half, rise_, q0, q1, x, y, z, deep, col, mat=0, n=61):
    """One bent timber: a band between two bows, deep metres thick towards +x, all four faces."""
    c = np.arange(n - 1); A, B, C, D = bow(half, rise_, q0, x, y, z, n), bow(half, rise_, q1, x, y, z, n), bow(half, rise_, q1, x + deep, y, z, n), bow(half, rise_, q0, x + deep, y, z, n); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; pl = lambda o: np.stack([0 * arc + o, 0 * arc + .5 * o, arc], 1)
    for k, (P, Q) in enumerate(((A, B), (B, C), (C, D), (D, A))): b.add(np.concatenate([P, Q]), np.stack([c, c + n, c + n + 1, c + 1], 1), col, mat, vary=.05, place=np.concatenate([pl(k), pl(k + .6)]))


def lattice(b, x, y, z, half, rise_, rows, r, eye_, eye_r):
    """Golden lotus and vines in the mouth of an arch: rows that follow the bow, a great flower in the heart, stems that run to it."""
    P0 = np.array((x, y, z + eye_)); blossom(b, P0, eye_r, 16)
    for a in np.linspace(0, 2 * math.pi, 41): pass
    a = np.linspace(0, 2 * math.pi, 73); [tube(b, np.stack([0 * a + x, y + R_ * np.cos(a), z + eye_ + R_ * np.sin(a)], 1), .10 * r, '#ffffff', 11, 7) for R_ in (eye_r * 1.12, eye_r * 1.30)]
    nodes = []
    for k, q in enumerate(rows):
        P = bow(half, rise_, q, x, y, z, 241); P = P[P[:, 2] > z + .06 * rise_]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(arc[-1] / (3.0 * r))); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([0 * arc, -T[:, 2], T[:, 1]], 1); at = np.linspace(0, arc[-1], n + 1); w = np.pi * arc / arc[-1] * n
        for sg in (1, -1): tube(b, P + N * (sg * .62 * r * np.sin(w))[:, None], (.055 if half > 5 else .085) * r, '#ffffff', 11, 6)          # two stems wind round each other and leave eyes for the flowers
        for i in range(n):
            u = (at[i] + at[i + 1]) / 2; p = np.array([np.interp(u, arc, P[:, j]) for j in range(3)])
            if np.linalg.norm(p[1:] - P0[1:]) > eye_r * 1.3 + r: blossom(b, p, r, 8, turn=.3 * i); nodes.append((k, p))
    g = np.random.RandomState(5); fr = bow(half, rise_, rows[0], x, y, z, 241); hz, hy = fr[120:, 2][::-1], np.abs(fr[120:, 1] - y)[::-1]
    for j, zz in enumerate(np.arange(z + 1.5 * r, z + rise_, 1.55 * r)):          # smaller flowers wherever a hole is left
        for yy in np.arange(-half, half + .1, 1.8 * r) + (j % 2) * .9 * r:
            p = np.array((x, y + yy, zz)); inside = abs(yy) < np.interp(zz, hz, hy) - r
            if inside and np.linalg.norm(p[1:] - P0[1:]) > eye_r * 1.3 + .9 * r and all(np.linalg.norm(p[1:] - o[1:]) > 1.95 * r for _k, o in nodes): blossom(b, p, .72 * r, 8, turn=.4 * j); nodes.append((9, p))
    for k, p in nodes:          # tendrils that curl away from every flower, with a leaf at the end
        d = p - P0; th0 = math.atan2(d[2], d[1])
        for sg in (1, -1):
            t = np.linspace(0, 1, 22); an = th0 + math.pi / 2 * sg + sg * 4.4 * t ** 1.3; st = r * (.16 - .11 * t); path = p + np.concatenate([np.zeros((1, 3)), np.cumsum(np.stack([0 * t, np.cos(an) * st, np.sin(an) * st], 1), 0)[:-1]]) * 1.45; tube(b, path, .06 * r * (1.1 - .5 * t), '#ffffff', 11, 6); ball(b, path[-1], (.05 * r, .16 * r, .16 * r), '#ffffff', 11, 7)


def eyes(b, x, y, z, half, rise_, depth):
    """A small gable of a wing: bent ribs, ends of the purlins, one great flower in a ring, like the eye in a peacock's feather."""
    rib(b, half, rise_, .30, .75, x - 1.0, y, z, .5, TEAK, 0, 41); rib(b, half, rise_, -.15, .30, x - .7, y, z, .5, OAK, 0, 41); rib(b, half, rise_, .75, .93, x - 1.05, y, z, .3, '#ffffff', 9, 41); c = np.arange(40); I, O = bow(half, rise_, .55, x - .6, y, z, 41), bow(half, rise_, .55, x + depth, y, z, 41); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(I, axis=0), axis=1))]; b.add(np.concatenate([I, O]), np.stack([c, c + 1, c + 42, c + 41], 1), '#b08443', 8, place=np.concatenate([np.stack([arc, 0 * arc + u, 0 * arc], 1) for u in (0, depth)]))
    for e in np.linspace(-.9, .9, 13): u, v = prof(half, rise_, .0, e); b.beam((x - 1.35, y + u, z + v), (x + .3, y + u, z + v), .16, .16, PALE, 0)
    m = bow(half, rise_, -.15, x + .9, y, z, 41); q = m.copy(); q[:, 2] = z; b.add(np.concatenate([q, m]), np.stack([c, c + 41, c + 42, c + 1], 1), '#1a0f08', 4); lattice(b, x - .35, y, z, half - .2, rise_ - .2, (-.16 * half - .3,), .15 * half, .50 * rise_, .36 * half)


def rail2(b, p, q, h=1.15, col=PALE, step=1.3):
    """The old railing: thick upright posts, three rounded bars let into them, a rounded coping."""
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); n = max(1, int(round(L / step))); [b.post(p + (q - p) * i / n, p + (q - p) * i / n + [0, 0, h], .13, .13, col, 0, 6) for i in range(n + 1)]; [b.post(p + [0, 0, u * h], q + [0, 0, u * h], .085, .085, col, 0, 6) for u in (.25, .52, .79)]; b.post(p + [0, 0, h + .04], q + [0, 0, h + .04], .14, .14, col, 0, 7)


GARDEN = []


def column(b, x, y, z0, z1, r=.40, col='#8a4a2c'):
    """A thick carved pillar of timber with a bell-shaped head and a square block, as on the reliefs."""
    h = z1 - z0; q = lambda m: 1 - m / h; b.post((x, y, z0), (x, y, z1), 1, 1, col, 7, 14, [(0, r * 1.5), (.35 / h, r * 1.5), (.45 / h, r * 1.12), (.75 / h, r * 1.2), (.85 / h, r), (.5, r * .93), (q(1.9), r * .84), (q(1.82), r * 1.08), (q(1.72), r * .86), (q(1.55), r * .95), (q(1.25), r * 1.42), (q(1.02), r * 1.62), (q(.95), r * 1.0), (q(.80), r * 1.0), (q(.76), r * 1.7), (q(.52), r * 1.7), (q(.5), r * 1.1), (1., r * 1.1)])
    b.post((x, y, z1 - 1.12), (x, y, z1 - 1.0), r * 1.66, r * 1.66, '#ffffff', 9, 14); b.post((x, y, z0 + 1.5), (x, y, z0 + 1.66), r * 1.05, r * 1.05, '#ffffff', 9, 14); b.beam((x, y - 1.05, z1 - .12), (x, y + 1.05, z1 - .12), .5, .26, OAK, 0)


def window(b, x, y, z, half, h, lit, wall):
    """A horseshoe window: bent frame, slanting lattice, a low railing, lamp light or shade behind."""
    k = 25; c = np.arange(k - 1); O = bow(half, h, 0., x - .06, y, z, k); q = O.copy(); q[:, 2] = z; b.add(np.concatenate([q, O]), np.stack([c, c + k, c + k + 1, c + 1], 1), '#120a06' if not lit else '#ffffff', 13 if lit else 4)
    rib(b, half, h, 0., .22, x - .26, y, z, .28, TEAK, 0, k); rib(b, half, h, .22, .30, x - .30, y, z, .3, '#ffffff', 9, k); fr = O[k // 2:]; hz, hy = fr[:, 2][::-1], (fr[:, 1] - y)[::-1]
    for sg in (1, -1):
        for o in np.arange(-half - h, half + h, .36):
            Z = np.linspace(z + .02, z + h * 1.05, 24); Y = o + sg * (Z - z) * .8; ok = np.flatnonzero(np.abs(Y) < np.interp(Z, hz, hy)); len(ok) > 2 and b.post((x - .12, y + Y[ok[0]], Z[ok[0]]), (x - .12, y + Y[ok[-1]], Z[ok[-1]]), .025, .025, PALE, 0, 4)
    rail2(b, (x - .34, y - half * .95, z), (x - .34, y + half * .95, z), .75, PALE, .55)


def goose(b, p, ux, k, col='#ffffff', mat=9):
    """A goose that walks or swims: ux its way."""
    ux = np.asarray(ux, float); up = np.array((0, 0, 1.)); n = np.cross(ux, up); M = np.stack([ux, n, up], 1); at = lambda x, y, z: p + (ux * x + n * y + up * z) * k; a, c = POSE.uniform(-.10, .12), POSE.uniform(-.16, .08); k = k * POSE.uniform(.92, 1.08); ball(b, at(0, 0, .22), np.array((.40, .20, .20)) * k, col, mat, 10, M); tube(b, [at(-.30, 0, .26), at(-.56, 0, .40)], np.array((.13, .02)) * k, col, mat, 6); tube(b, [at(.26, 0, .30), at(.42 + a * .4, 0, .50 + c * .4), at(.40 + a, 0, .74 + c), at(.46 + a, 0, .84 + c)], np.array((.12, .07, .055, .075)) * k, col, mat, 7); tube(b, [at(.50 + a, 0, .83 + c), at(.66 + a, 0, .78 + c)], np.array((.04, .012)) * k, '#c8702a', 7, 5)


def hanging(b, x, y, z, w, h, col, g):
    """A long cloth from a railing, in soft folds, with a border."""
    U, S_ = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 9), indexing='ij'); ph = g.uniform(0, 6); P = lambda a, c_: np.stack([x - .05 - .07 * np.sin(U * 15 + ph) * (.3 + S_), y + (U - .5) * w, z - (a + (c_ - a) * S_) * h], -1).reshape(-1, 3); b.add(P(0, .88), OC.grid_faces(15, 9), col, 7, vary=.03); b.add(P(.88, 1.), OC.grid_faces(15, 9), '#d8a040', 7, vary=.03); b.post((x, y - w / 2 - .1, z), (x, y + w / 2 + .1, z), .04, .04, PALE, 0, 5)


# ------------------------------------------------------------------ the palace by the measures of the age
# (owner's word of 28 December: believable for 300 BCE, great by breadth, depth, work and mirror, not by height)
NAVE = (TOP + 5.9, 6.4, 10.6, 26.)               # the middle hall, like Karla in timber: height of the feet of the arch, half its breadth, its rise, its length; its top stays under 32 m above the ground
SIDE = ((42., 9.2, FX + 1., TERR + 9.6, 4.1, 7.0, 26., 9.8), (67.5, 7.6, FX + 2.5, TERR + 6.0, 2.75, 4.7, 20., 7.2))          # the two halls on each side: middle, half the breadth of the house, front, feet, half the arch, rise, length, ...
LINK = ((22.6, 33.0, 2), (51.0, 60.1, 1), (74.9, 82., 1))          # open pillared walks between: from, to, storeys


def walk(b, s, y0, y1, tiers, g):
    """An open walk: two rows of carved pillars, one looks through; on top a flat garden with a low railing."""
    x0, x1, z = FX + 3.2, FX + 9.4, TERR + 1.; b.block(x0 - 1.4, x1 + 1.4, *sorted((s * y0, s * y1)), TERR - 1, z, '#9b7a5a', 1); n = max(2, int(round((y1 - y0) / 3.1))); Y = np.linspace(y0 + .5, y1 - .5, n + 1)
    for t in range(tiers):
        top = z + 4.2
        for y in Y:
            for x in (x0, x1): column(b, x, s * y, z, top - .3, (.34 if t == 0 else .27) * g.uniform(.95, 1.05), ('#8a4a2c', '#824429', '#93522f')[g.randint(3)])
            b.beam((x0 - 1., s * y, top - .14), (x1 + 1., s * y, top - .14), .3, .3, OAK, 0)
        b.block(x0 - 1.1, x1 + 1.1, *sorted((s * y0, s * y1)), top, top + .28, '#6c4a2e', 0); band(b, x0 - 1.12, s * y0, s * y1, top - .74, .7, g)
        rail2(b, (x0 - 1., s * y0, top + .28), (x0 - 1., s * y1, top + .28), .95, PALE, 1.0); z = top + .28
    b.block(x0 - .7, x1 + .7, *sorted((s * (y0 + .2), s * (y1 - .2))), z, z + .22, '#4a3a22', 1); GARDEN.extend((x, s * y, z + .15, g.uniform(.35, .8)) for x in (x0 - .1, x0 + 2.2, x1 - .4) for y in np.arange(y0 + .8, y1 - .5, 1.9) + g.uniform(-.4, .4)); [vine(b, V3(x0 - 1.12, s * y, z + .5), g.uniform(.6, 1.9), g) for y in np.arange(y0 + .6, y1 - .4, 1.1) if g.rand() < .6]


LAMPS = []
def chain(b, P, r, col, mat, seg=12):
    """A limb of closed eggs that overlap: only closed bodies can be melted into one stone."""
    P, r = np.array(P, float), np.broadcast_to(np.asarray(r, float), (len(P),)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = 0.
    while u <= d[-1]: q = float(np.interp(u, d, r)); ball(b, np.array([np.interp(u, d, P[:, c]) for c in range(3)]), (q, q, q), col, mat, seg); u += max(q * .28, .02)


TRUNKS = {}
def statue(b, p, k, s):
    """A great stone elephant seen from the side, the head towards the water: calm, unharmed; the two are not alike. Raw parts, guards() melts them into one stone."""
    c1 = '#c8b18c'; at = lambda x, y, z: p + np.array((-y, -x * s, z)) * k; q = lambda c, r_, tilt=None: ball(b, at(*c), np.array((r_[1], r_[0], r_[2])) * k, c1, 0, 20)
    q((-.08, 0, .63), (.47, .25, .27)); q((-.34, 0, .62), (.27, .235, .265)); q((.17, 0, .66), (.28, .24, .27)); q((-.10, 0, .74), (.36, .17, .19)); q((.36, 0, .74), (.20, .16, .19)); q((.50, 0, .82), (.175, .155, .195)); [q((.52, e * .062, .955), (.095, .075, .085)) for e in (1, -1)]
    step = .07 if s > 0 else -.02
    for x, y, d in ((-.42, .14, step), (-.36, -.14, -step), (.22, .14, -.06 * s), (.20, -.14, .05 * s)): chain(b, [at(x, y, .58), at(x + d * .3 + (.03 if x < 0 else 0), y, .34), at(x + d, y, .13), at(x + d, y, .04), at(x + d, y, 0)], np.array((.135, .098, .080, .098, .102)) * k, c1, 0, 14)
    T = TRUNKS[s] = [(.61, .82), (.71, .69), (.755, .52), (.75, .34), (.77, .19), (.85, .11), (.93, .15), (.945, .22)] if s > 0 else [(.61, .82), (.71, .70), (.77, .54), (.78, .38), (.74, .24), (.66, .17), (.60, .22), (.61, .29)]
    chain(b, [at(x, 0, z) for x, z in T], np.array((.125, .098, .076, .062, .051, .043, .036, .030)) * k, c1, 0, 14); q((.60, 0, .665), (.07, .055, .05))
    for e in (1, -1):
        chain(b, [at(.62, e * .085, .70), at(.70, e * .118, .635), at(.765, e * .128, .61), at(.815, e * .126, .615)], np.array((.034, .031, .027, .020)) * k, c1, 0, 9)
        q((.375, e * .175, .77), (.135, .026, .165)); q((.335, e * .185, .67), (.085, .024, .13))
    chain(b, [at(-.58, 0, .76), at(-.655, 0, .62), at(-.665, .01, .44), at(-.64, .02, .33)], np.array((.034, .024, .020, .030)) * k, c1, 0, 8)


def guards(Works):
    """The two elephants at the foot of the stairs, carved like the old polished sandstone of Dhauli: the raw parts melted into one body, folds cut into trunk and knees, then eye, ear edge, nails and harness laid on the surface; dark in the hollows, worn on the ridges."""
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    n = Mat('guard6'); geo = n.node('NewGeometry', out=0); pt = n.node('NewGeometry', out=7); fold = n.attr('fold', False); a, fine = n.noise(geo, .55, 5, .6), n.noise(geo, 3.2, 6, .65); wet = n.noise(n.v('MULTIPLY', geo, (1.6, 1.6, .22)), 1., 4, .6); c = n.mix(a, '#a88d63', '#d6c099'); c = n.mix(n.map(wet, .52, .74, 0., .38), c, '#6f6048'); c = n.mix(n.f('MULTIPLY', fold, .42), c, '#6a573b'); c = n.mix(n.map(pt, .497, .470, 0., .7), c, '#4d3e2b'); c = n.mix(n.map(pt, .510, .545, 0., .45), c, '#ead9b8')
    pits = n.map(n.noise(geo, 7., 3, .6), .60, .74, 0., -.6); n.set(Base_Color=c, Roughness=n.map(fine, .35, .7, .30, .52), Normal=n.bump(n.f('ADD', fine, pits), .016))
    def melt(name, b, voxel, its):
        old = set(bpy.data.objects); b.mesh(name, [n.m]); o = next(iter(set(bpy.data.objects) - old)); e = o.modifiers.new('melt', 'REMESH'); e.mode = 'VOXEL'; e.voxel_size = voxel; e.use_smooth_shade = True; e = o.modifiers.new('polish', 'SMOOTH'); e.factor = .5; e.iterations = its; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; len(me.materials) or me.materials.append(n.m); return o, me
    for s, k in ((1, 7.6), (-1, 7.3)):
        p = V3(245.2, s * 25.9, 1.68); g = np.random.RandomState(50 + s); b = Works(9); statue(b, p, k, s); o, me = melt('guard%d' % s, b, .048, 70); N = len(me.vertices); P = np.empty(N * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); nm = np.empty(N * 3, np.float32); me.vertices.foreach_get('normal', nm); nm = nm.reshape(-1, 3)
        y, x, z = -(P[:, 0] - p[0]) / k, -(P[:, 1] - p[1]) / (k * s), (P[:, 2] - p[2]) / k; T = np.array(TRUNKS[s]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(T, axis=0).T))]; q = np.linspace(0, d[-1], 160); L = np.stack([np.interp(q, d, T[:, i]) for i in (0, 1)], 1); D = np.hypot(x[:, None] - L[None, :, 0], z[:, None] - L[None, :, 1]); near = D.argmin(1); far = D.min(1); u = q[near]
        wob = speck(P, .9) - .5; cut = lambda v, w: np.clip(1 - abs(np.mod(v + .5, 1) - .5) / w, 0, 1) ** 1.5          # narrow grooves between broad folds
        trunk = np.clip((.15 - far) / .03, 0, 1) * np.clip((u - .10) / .05, 0, 1) * (abs(y) < .115) * np.clip((x - .575) / .02, 0, 1); f1 = cut(u / (.052 - .040 * u) + .7 * wob + 1.2 * abs(y), .20) * trunk
        leg = np.clip((.52 - z) / .04, 0, 1) * (x < .45) * np.clip((far - .10) / .03, 0, 1); knee = np.exp(-((z - .30) / .055) ** 2) + .7 * np.exp(-((z - .13) / .035) ** 2); f2 = cut(z / .030 + 1.1 * wob + 3. * y, .20) * leg * np.clip(knee, 0, 1)
        F = np.clip(f1 + f2, 0, 1); P = P - nm * (F * .0062 * k)[:, None] + nm * ((speck(P, .5) - .5) * .05)[:, None]
        me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.attributes.new('fold', 'FLOAT', 'POINT').data.foreach_set('value', F.astype(np.float32)); me.update(); quads = [tuple(f.vertices) for f in me.polygons]; tree = BVHTree.FromPolygons([tuple(v) for v in P], quads)
        at = lambda x_, y_, z_: p + np.array((-y_, -x_ * s, z_)) * k
        def hit(A, B): A, B = np.asarray(A, float), np.asarray(B, float); w = tree.ray_cast(Vector(A), Vector((B - A) / np.linalg.norm(B - A)), float(np.linalg.norm(B - A))); return None if w[0] is None else np.array(w[0])
        e_ = Works(9)
        def cord(pairs, rad):
            Q = [hit(A, B) for A, B in pairs]; Q = [w for w in Q if w is not None]; len(Q) > 1 and chain(e_, Q, rad * k, '#c8b18c', 0, 10)
        for c_, tilt in ((.045, .0), (.085, .0)): cord([(at(c_ + tilt * math.sin(t), .6 * math.cos(t), .64 + .6 * math.sin(t)), at(c_, 0, .64)) for t in np.linspace(0, 2 * math.pi, 73)], .0075)          # the girth, two ropes
        cord([(at(.03 - v * .55, .10 * math.sin(v * 0) + e, .72 - .02 * math.sin(v * 9)), at(.03 - v * .55, 0, .70)) for e in (.6,) for v in np.linspace(0, 1, 30)], .0065); cord([(at(.03 - v * .55, -.6, .72 - .02 * math.sin(v * 9)), at(.03 - v * .55, 0, .70)) for v in np.linspace(0, 1, 30)], .0065)          # the line back to the tail
        for e in (1, -1):
            c_ = [hit(at(.066, e * .6, h), at(.066, 0, h)) for h in (.62,)][0]; c_ is not None and ball(e_, c_, np.array((.022, .022, .026)) * k, '#c8b18c', 0, 14)          # a bell on the girth
            w = hit(at(.575, e * .6, .845), at(.555, 0, .845))
            if w is not None:          # the eye: long lids round a calm ball
                ball(e_, w, np.array((.010, .017, .011)) * k, '#c8b18c', 0, 14); cord([(at(.575 + .030 * math.cos(t), e * .6, .845 + .017 * math.sin(t)), at(.555 + .030 * math.cos(t), 0, .845 + .017 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 25)], .0042); cord([(at(.575 + .042 * math.cos(t), e * .6, .850 + .030 * math.sin(t)), at(.555 + .042 * math.cos(t), 0, .850 + .030 * math.sin(t))) for t in np.linspace(.35, math.pi - .2, 14)], .0036)
            rim = [(.43, .92), (.36, .935), (.285, .905), (.245, .84), (.24, .76), (.262, .68), (.292, .615), (.322, .572)]; R_ = np.array(rim); dd = np.r_[0, np.cumsum(np.hypot(*np.diff(R_, axis=0).T))]; v = np.linspace(0, dd[-1], 60); cord([(at(np.interp(i, dd, R_[:, 0]) + .008, e * .6, np.interp(i, dd, R_[:, 1])), at(np.interp(i, dd, R_[:, 0]) + .008, 0, np.interp(i, dd, R_[:, 1]))) for i in v], .0085)
        step = .07 if s > 0 else -.02
        for x_, y_, d_ in ((-.42, .14, step), (-.36, -.14, -step), (.22, .14, -.06 * s), (.20, -.14, .05 * s)):
            for t in np.linspace(-1.15, 1.15, 5): cx_, cy_ = x_ + d_, y_; w = hit(at(cx_ + .4 * math.cos(t), cy_ + .4 * math.sin(t), .034), at(cx_, cy_, .034)); w is not None and ball(e_, w, np.array((.017, .017, .024)) * k, '#c8b18c', 0, 12)          # nails
        o2, m2 = melt('guardwork%d' % s, e_, .022, 3); m2.attributes.new('fold', 'FLOAT', 'POINT'); print('elephant', N, len(m2.vertices), 'points', flush=True)


def band(b, x, ya, yb, z, h, g, stone=False):
    """A carved band: elephants, geese and lotus by turns, no two alike."""
    a, c = sorted((ya, yb)); s = 1 if a + c > 0 else -1; k = h * .70; col, mt = ('#c6ad87', 1) if stone else ('#ffffff', 9); b.block(x, x + .14, a, c, z, z + h, '#957b59' if stone else '#6b2a1b', 1 if stone else 7); [b.beam((x - .03, a, h_), (x - .03, c, h_), .10 * h, .09 * h, '#c4aa84' if stone else '#ffffff', mt) for h_ in (z + .04 * h, z + .97 * h)]; y = a + k * .9
    while y < c - k * .6:
        q = g.rand(); d = -s if abs(a + c) > 8 else (-1 if y > 0 else 1)
        if q < .62: elephant(b, V3(x - .02, y, z + .08 * h), (0, d, 0), (0, 0, 1.), k * g.uniform(.80, 1.18), col, mt); y += k * g.uniform(1.9, 2.8)
        elif q < .86: goose(b, V3(x - .06, y, z + .08 * h), (0, d, 0), k * g.uniform(.85, 1.02), col, mt); y += k * g.uniform(1.3, 1.6)
        else: blossom(b, V3(x - .02, y, z + .5 * h), h * g.uniform(.26, .34), g.randint(7, 12), mt, col=col); y += k * g.uniform(1.2, 1.5)


def vine(b, p, L, g):
    """Green that falls over a railing."""
    for _ in range(3):
        n = 8; t = np.linspace(0, 1, n); P = p + np.stack([-.3 * np.sin(2.2 * t) - .15 * g.rand(), g.uniform(-.5, .5) * t + .10 * np.sin(9 * t + g.uniform(0, 6)), -L * g.uniform(.5, 1.) * t], 1)
        for q in range(1, n):
            for _k in range(4): o = P[q] + g.normal(size=3) * [.12, .16, .14]; w = g.uniform(.08, .16); d = g.normal(size=(2, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; b.add([o - d[0] * w, o - d[1] * w * .5, o + d[0] * w, o + d[1] * w * .5], [(0, 1, 2, 3)], '#c0506a' if g.rand() < .08 else ('#587a32', '#6d8f3c', '#47682a')[g.randint(3)], 7, vary=.2)


def swoop(b, x0, x1, cy, e, y0, z0, y1, z1, zb, wall):
    """The roof of a side aisle: it leans on the high hall and swings out and down; below it the painted gable wall."""
    t = np.linspace(0, 1.07, 19); y, z = cy + e * (y0 + (y1 - y0) * t), z1 + (z0 - z1) * np.cos(np.clip(t, 0, 1) * math.pi / 2) ** .85 - .5 * np.clip(t - 1, 0, 1); n = len(t); arc = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; X = np.linspace(x0, x1, 9); i, j = np.meshgrid(np.arange(8), np.arange(n - 1), indexing='ij'); F = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1)
    for q, col, m_ in ((.42, '#a8804a', 8), (0., '#3a2718', 0)): b.add(np.concatenate([np.stack([0 * y + x, y, z + q], 1) for x in X]), F, col, m_, place=np.concatenate([np.stack([arc, 0 * arc + x, 0 * arc], 1) for x in X]))
    c = np.arange(n - 1); band = lambda xa, qa, xb, qb, col, m_: b.add(np.concatenate([np.stack([0 * y + xa, y, z + qa], 1), np.stack([0 * y + xb, y, z + qb], 1)]), np.stack([c, c + 1, c + n + 1, c + n], 1), col, m_, vary=.03)
    for q0, q1, d, col, m_ in ((-.42, -.10, .16, TEAK, 0), (-.06, .36, .26, OAK, 0), (.36, .52, .32, '#ffffff', 9)): band(x0 - d, q0, x0 - d, q1, col, m_); band(x0 - d, q1, x0 + .1, q1, col, m_); band(x0 - d, q0, x0 + .1, q0, col, m_)
    band(x0 + .5, -.2, x0 + .5, 0, wall, 1); w = np.stack([0 * y + x0 + .5, y, z - .1], 1); w2 = w.copy(); w2[:, 2] = zb; ok = c[(z[1:] - .1 > zb)]; b.add(np.concatenate([w2, w]), np.stack([ok, ok + 1, ok + n + 1, ok + n], 1), '#4a2f1c', 0); [b.post((x0 + .42, y[k], zb), (x0 + .42, y[k], z[k] - .2), 1, 1, ('#7a4e2e', '#6b4226', '#86583a')[k % 3], 0, 7, [(0, .13), (.12, .10), (.45, .15), (.55, .08), (.9, .13), (1., .13)]) for k in range(1, n - 2) if z[k] - zb > .5]; [b.beam((x0 + .34, y[0], q), (x0 + .34, float(y[ok[-1]]), q), .10, .12, PALE, 0) for q in np.arange(zb + .9, z[0] - .8, 1.5)[:1] if len(ok)]
    for x in np.arange(x0 + 1.6, x1, 2.4): b.add(np.concatenate([np.stack([0 * y + x - .06, y, z + .50], 1), np.stack([0 * y + x + .06, y, z + .50], 1)]), np.stack([c, c + 1, c + n + 1, c + n], 1), PALE, 0)
    for k in range(2, n - 2, 2): b.beam((x0 - .45, y[k], z[k] - .26), (x0 + .5, y[k], z[k] - .26), .16, .18, PALE, 0)          # ends of the purlins


def nave(b, s, x, cy, z, h, r, long_, main=False):
    """A vaulted hall like those of the caves near Karla and Lomas Rishi, but in timber: each great rib is glued and pegged from three bent planks, none longer than ten metres."""
    f = h / 17.5; lam = lambda q0, q1, x_, d, cols: [rib(b, h, r, q0 + (q1 - q0) * i / 3 + .012, q0 + (q1 - q0) * (i + 1) / 3 - .012, x_ + .03 * (i % 2), cy, z, d, cols[i % 2], 0, 81) for i in range(3)]
    lam(1.2 * f, 2.7 * f, x - 1.6 * f, 1.5 * f, (TEAK, '#7c4f2e')); rib(b, h, r, 2.7 * f, 3.1 * f, x - 1.75 * f, cy, z, 1.8 * f, '#ffffff', 9, 81); lam(-.4 * f, .9 * f, x + .3 * f, 1.4 * f, (OAK, '#6a4a30')); rib(b, h, r, .9 * f, 1.2 * f, x - .3 * f, cy, z, 2.0 * f, '#7d2f1e', 7, 81)
    e = np.linspace(-1, 1, 601); u, v = prof(h, r, 1.42 * f, e); arc = np.r_[0, np.cumsum(np.hypot(np.diff(u), np.diff(v)))]; half = arc[-1] / 2; k_ = 1.18 * f
    for q in (1, -1):
        for d in np.arange(3.2 * f, half - 1.2 * f, 2.2 * f):          # elephants walk up to the flower at the point
            t = half + q * d; p = np.array((x - 1.64 * f, cy + np.interp(t, arc, u), z + np.interp(t, arc, v))); p2 = np.array((x - 1.64 * f, cy + np.interp(t - q * .05, arc, u), z + np.interp(t - q * .05, arc, v))); ux = (p2 - p) / np.linalg.norm(p2 - p); n = np.array((0, -ux[2], ux[1])); n = n if np.dot(n[1:], p[1:] - np.array((cy, z + .3 * r))) > 0 else -n; elephant(b, p - ux * .1, ux, n, k_, '#ffffff', 9)
    blossom(b, np.array((x - 1.9 * f, cy, z + prof(h, r, 2.0 * f, 0.)[1])), 1.6 * f, 12, 9)
    for w in np.linspace(-.985, .985, 31): uu, vv = prof(h, r, .3 * f, w); b.beam((x - 2.1 * f, cy + uu, z + vv), (x + .6, cy + uu, z + vv), .17, .17, PALE, 0)
    X = np.arange(x + 1.6, x + long_, 1.55)
    for k, q in enumerate(X): rib(b, h, r, -1.1 * f - .1, -.4 * f, q, cy, z, .30, TEAK if k % 2 else OAK, 0, 61); k % 2 or rib(b, h, r, .62, .74, q, cy, z, .14, PALE, 0, 61)
    for w in np.linspace(-.97, .97, 21): uu, vv = prof(h, r, -.3 * f, w); b.beam((x + .5, cy + uu, z + vv), (x + long_, cy + uu, z + vv), .15, .15, PALE, 0)
    c = np.arange(120); us = np.linspace(x + .5, x + long_ + .4, 12)
    for q, col, mat in ((.60, '#a8804a', 8), (.02, '#8a5c34', 0)): B = [bow(h, r, q, u_, cy, z, 121) for u_ in us]; ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B[0], axis=0), axis=1))]; i, j = np.meshgrid(np.arange(11), c, indexing='ij'); b.add(np.concatenate(B), np.stack([i * 121 + j, i * 121 + j + 1, (i + 1) * 121 + j + 1, (i + 1) * 121 + j], -1), col, mat, place=np.concatenate([np.stack([ar, 0 * ar + u_, 0 * ar], 1) for u_ in us]))
    zz = z + r * 1.085 + .6 * 1.55 + .02
    for i, q in enumerate(np.arange(x + 1.2, x + long_, 2.2)): b.pot(q, cy, zz, .30, '#7d4a2c') if i % 2 else bird(b, V3(q, cy, zz), math.pi + .4, .8, 10)
    lattice(b, x + 1.5 * f, cy, z, h - .5 * f, r - .5 * f, tuple(q * f for q in (-.8, -3.7, -6.5, -9.1, -11.5)) if main else (-1.1 * f, -5.4 * f), (1.12 if main else 1.7) * f, SUN_AT - z if main else .47 * r, (3.4 if main else 3.7) * f); rail2(b, (x - .9, cy - h * .82, z), (x - .9, cy + h * .82, z), 1.0, PALE, .8)
    if not main: m = bow(h, r, 0., x + 3.2, cy, z, 61); q = m.copy(); q[:, 2] = z; k = np.arange(60); b.add(np.concatenate([q, m]), np.stack([k, k + 61, k + 62, k + 1], 1), '#ffffff', 13)          # lamps burn inside


def front(b, s, X0, ya, yb, lv, top, k, g, step=3.9, high=4.15, base=True):
    """The face of a house of the palace, storey over storey: thick carved pillars with bell heads, a painted band with elephants and geese, horseshoe windows, railings, cloth."""
    n = max(1, int(round((yb - ya) / step))); Y = np.linspace(ya + .3, yb - .3, n + 1)
    if base: b.block(X0 - 1.6, X0 + 12, *sorted((s * ya, s * yb)), TERR - 1, TERR + 1., '#8a5a3a', 1); [b.beam((X0 - 1.64, s * ya, h_), (X0 - 1.64, s * yb, h_), .14, .12, '#8a3b22', 7) for h_ in (TERR + .15, TERR + .92)]; [blossom(b, V3(X0 - 1.62, s * y, TERR + .54), .26, 8, 9) for y in np.arange(ya + .6, yb - .3, 1.1)]
    for y in Y:
        for j, z in enumerate(lv): column(b, X0 - (.3 if j == 0 else 0), s * y, z, min(z + high - .3, top), .36 if j == 0 else .27, '#8a4a2c' if j == 0 else '#7a4128')
    for q, (y, y_) in enumerate(zip(Y, Y[1:])):
        m = (y + y_) / 2; a_, c_ = sorted((s * y, s * y_)); b.add(np.array([(X0 + 2.3, a_, lv[0]), (X0 + 2.3, c_, lv[0]), (X0 + 2.3, c_, top + .4), (X0 + 2.3, a_, top + .4)]), [(0, 1, 2, 3)], ('#dcc7a2', '#c98f5a', '#e3d3b4')[(k + q) % 3], 1, vary=.03)
        for j, z in enumerate(list(lv) + [top + .35]):
            if j:
                last = j == len(lv); b.block(X0 - 1.0, X0 + 2.4, a_, c_, z - .3, z, OAK, 0); last or rail2(b, (X0 - .9, a_, z), (X0 - .9, c_, z), 1.0, PALE, 1.0); band(b, X0 - 1.0, a_, c_, z - .92, .62, g)
                not last and g.rand() < .38 and hanging(b, X0 - 1.12, s * m + g.uniform(-.5, .5), z + 1.02, g.uniform(1.0, 1.6), g.uniform(2.0, 2.9), ('#a83226', '#c9772c', '#c4852f', '#34506e', '#7c2f4c')[g.randint(5)], g)
                if last: break
            t_ = min(z + 3.0, top - .3); w_ = min(1.15, (c_ - a_) / 2 - .5); w_ > .5 and window(b, X0 + 2.26, s * m, z + .15, w_, min(2.35, (t_ - z) * .80), g.rand() < .32, None); [blossom(b, V3(X0 + 2.24, s * m + e * (w_ + .36), z + 1.9), .24, 8, 9) for e in (1, -1)]


def palace(seed=77, Works=None):
    """All timber of the palace, in the measures of the world: it looks to -x, towards the town. Below the hall as it is known, above it ours."""
    b = Works(seed); g = b.g; T9, D7 = 9 * STEP / 2, 7 * STEP; X1 = FX + D7; GARDEN.clear()
    # ---------------- the great hall: platform, what lies on the pillars
    b.block(FX - 3.4, X1 + 3.2, -T9 - 3.6, T9 + 3.6, TERR - 1, FLOOR - .06, '#8a5a3a', 1); b.beam((FX - 3.45, -T9 - 3.7, FLOOR - .16), (FX - 3.45, T9 + 3.7, FLOOR - .16), .34, .36, OAK, 0)
    for z in (TERR + .3, TERR + 1.0): b.beam((FX - 3.44, -T9 - 3.6, z), (FX - 3.44, T9 + 3.6, z), .16, .16, DARK, 0)
    for y in np.arange(-T9 - 3.4, T9 + 3.5, 1.13): b.beam((FX - 3.48, y, TERR), (FX - 3.48, y, FLOOR - .3), .20, .16, OAK, 0, up=(1, 0, 0))
    ys, xs = (np.arange(10) - 4.5) * STEP, FX + np.arange(8) * STEP
    for y in ys:          # a bracket of three timbers on every pillar, beams from front to back
        b.beam((FX - 2.6, y, TOP + .92), (X1 + 2.4, y, TOP + .92), .46, .52, OAK, 0)
        for x in xs: b.beam((x, y - .55, TOP + .13), (x, y + .55, TOP + .13), .62, .26, PALE, 0); b.beam((x, y - 1.15, TOP + .43), (x, y + 1.15, TOP + .43), .44, .32, OAK, 0)
    for x in xs: b.beam((x, -T9 - 1.4, TOP + 1.40), (x, T9 + 1.4, TOP + 1.40), .42, .44, OAK, 0)
    for y in np.arange(-T9 - 1.2, T9 + 1.3, .62): b.beam((FX - 2.9, y, TOP + 1.74), (X1 + 2.6, y, TOP + 1.74), .18, .24, PALE, 0)          # joists: their ends show
    b.block(FX - 2.9, X1 + 2.5, -T9 - 1.6, T9 + 1.6, TOP + 1.84, TOP + 2.1, OAK, 0); rail2(b, (FX - 2.7, -T9 - 1.5, TOP + 2.1), (FX - 2.7, T9 + 1.5, TOP + 2.1)); b.beam((FX - 2.72, -T9 - 1.6, TOP + 1.36), (FX - 2.72, T9 + 1.6, TOP + 1.36), .12, .50, '#7d3320', 0)
    [blossom(b, V3(FX - 2.82, y, TOP + 1.36), .24, 8, 9) for y in np.arange(-T9 - 1.1, T9 + 1.2, .914)]
    # ---------------- one storey over the hall, the aisles, the high hall in the middle
    up = TOP + 2.1; z, h, r, long_ = NAVE; front(b, 1, FX - .2, -T9 - 1.0, T9 + 1.0, [up], z - .42, 0, g, STEP, 3.75, False); b.block(FX - 1.3, X1 + 2, -T9 - 1.6, T9 + 1.6, z - .3, z, OAK, 0)
    for s in (1, -1):
        z, h = NAVE[:2]; swoop(b, FX - 1.0, X1 + 1.8, 0, s, h + .7, z + 5.6, 13.6, z + 3.1, z, OAK); swoop(b, FX - 1.4, X1 + 2.2, 0, s, 12.2, z + 2.5, T9 + 2.7, z + .3, z, OAK)
        # ---------------- galleries and side halls: the outline swings down to both sides
        b.block(FX - .55, FX + 1.2, *sorted((s * 4.7, s * 7.4)), z, z + 3.0, '#4a2f1c', 0); [walk(b, s, *q, g) for q in LINK]
        for k, (cy, w, X0, zf, h2, r2, l2, _) in enumerate(SIDE):
            lv = [TERR + 1., TERR + 5.15][:2 - k]; front(b, s, X0, cy - w, cy + w, lv, zf - .45, k + 1, g, 3.7 if k == 0 else 3.6, 4.15 if k == 0 else 4.6); b.block(X0 - 1.3, X0 + l2, *sorted((s * (cy - w), s * (cy + w))), zf - .3, zf, OAK, 0); nave(b, s, X0 - .4, s * cy, zf, h2, r2, l2); [swoop(b, X0 - .9, X0 + l2, s * cy, e, h2 + .4, zf + r2 * .52, w + .5, zf + .25, zf, OAK) for e in (1, -1)]
        # ---------------- watch tower: a slender frame of timber
        cx, cy, z = FX - 6., s * 90., TERR
        def ring(r, h, f): [f(cx + u * r, cy + v * r, u, v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        for k_, (r0, r1, h) in enumerate(((2.7, 2.35, 7.2), (2.05, 1.9, 3.9), (1.6, 1.55, 2.6))):
            c4 = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float); lowr = np.c_[c4 * r0 + [cx, cy], np.full(4, z)]; up_ = np.c_[c4 * r1 + [cx, cy], np.full(4, z + h)]
            if k_ < 2:
                b.add(np.concatenate([lowr, up_]), [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], ('#b5613a', '#c98f5a')[k_], 1); [b.beam(p, q, .42, .42, TEAK, 0, up=(0, 1, 0)) for p, q in zip(lowr, up_)]
                for h_ in np.arange(2.1, h - .5, 2.1): w = r0 + (r1 - r0) * h_ / h + .04; [b.beam((cx + a[0] * w, cy + a[1] * w, z + h_), (cx + c_[0] * w, cy + c_[1] * w, z + h_), .16, .22, PALE, 0) for a, c_ in zip(c4, np.roll(c4, -1, 0))]
                window(b, cx - r1 - (.30 if k_ == 0 else .16), cy, z + h * .52, .75, 1.9, True, None); w = r0 + .06; [blossom(b, V3(cx - w + .02, cy + e * 1.15, z + 1.1), .42, 8, 9) for e in (-1, 1)]
            else: [column(b, cx + u * r0, cy + v * r0, z, z + h, .20) for u in (1, -1) for v in (1, 0, -1)]
            z += h; w = r1 + 1.0; b.block(cx - w, cx + w, cy - w, cy + w, z, z + .24, OAK, 0)
            if k_ < 2: q = [V3(cx + a[0] * (w - .1), cy + a[1] * (w - .1), z + .24) for a in c4]; [rail2(b, a, c_, 1.0, PALE, .9) for a, c_ in zip(q, q[1:] + q[:1])]; [b.beam((cx + a[0] * r1, cy + a[1] * r1, z - 1.1), (cx + a[0] * w, cy + a[1] * w, z), .18, .2, PALE, 0) for a in c4]
            z += .24
        eyes(b, cx - 2.3, cy, z, 2.1, 2.9, 4.6)
    nave(b, 1, FX - .7, 0, *NAVE, True)
    # ---------------- the stairway to the water: pale dressed stone, steps 18 cm high and 40 cm deep, four flights, each broader than the one above, three landings (the excavators found one of timber)
    GARDEN.clear(); LAMPS.clear(); n, m_ = 4, 19; dz = (FLOOR - .1 - (WATER - .25)) / n; x = FX - 3.4; z = FLOOR - .08; tone = ('#d6c4a4', '#cdb995', '#decdae', '#c9b48e', '#d8c6a4'); shade = ('#8d785a', '#82704f', '#968263', '#7b6849', '#8a7657')
    for k in range(n):
        xa, za = x, z; w = (15., 15.8, 16.6, 17.4)[k]
        for i in range(m_):
            z -= dz / m_; y = -w - g.uniform(0, 1.5); quiet = i >= m_ - 2 and k < n - 1          # the last courses before a landing are plain: from the front they are what is seen of it
            while y < w:
                l_ = g.uniform(1.6, 3.4); a_, c_ = max(y, -w), min(y + l_, w); y += l_
                if c_ - a_ < .05: continue
                worn = math.exp(-((a_ + c_) / 2 / 5.) ** 2); t = g.uniform(-.008, .004) - .022 * worn; mul = 1 - .20 * worn; dim = lambda h: '#%02x%02x%02x' % tuple(int(int(h[j:j + 2], 16) * mul) for j in (1, 3, 5)); q = g.randint(5)
                b.block(x - .34, x + .25, a_ + .005, c_ - .005, z - .30, z - .055 + t, dim(tone[q] if quiet else shade[q]), 1); b.block(x - .40 - g.uniform(0, .015), x + .05, a_ + .004, c_ - .004, z - .055 + t, z + t, dim(tone[q]), 1)          # the tread stands 6 cm over the riser: a light edge over a shaded face
            x -= .40
        x1 = x - (2.6 if k < n - 1 else .6)
        for y in np.arange(-w, w - .1, 2.5): b.block(x1, x + .2, y + .008, min(y + 2.492, w), z - .5, z - .004, tone[g.randint(5)], 1)
        for s in (1, -1):          # low side walls; at every landing a pier with a stone vase that carries a light
            b.beam((xa, s * (w + .45), za - .35), (x, s * (w + .45), z - .35), .9, 2.2, '#c2ac8a', 1); b.beam((xa, s * (w + .45), za + .82), (x, s * (w + .45), z + .82), 1.1, .22, '#d2c09f', 1); b.block(x1, x, *sorted((s * w, s * (w + 1.7))), z - 2.4, z + 1.15, '#c2ac8a', 1); b.block(x1 - .1, x + .1, *sorted((s * (w - .1), s * (w + 1.8))), z + 1.15, z + 1.4, '#d6c4a4', 1)
            if k < n - 1: xm, ym = (x1 + x) / 2, s * (w + .85); b.post((xm, ym, z + 1.4), (xm, ym, z + 2.7), 1, 1, '#d2bf9c', 1, 16, [(0, .42), (.06, .44), (.12, .26), (.22, .22), (.42, .50), (.62, .62), (.78, .52), (.86, .40), (.92, .56), (1., .60), (1., .48), (.92, .02)]); ball(b, V3(xm, ym, z + 2.92), (.20, .20, .36), '#ffffff', 13, 10); LAMPS.append((xm - .5, ym, z + 3.3))
        b.block(x1 + .1, xa, -w, w, z - 4., z - .32, '#9b8666', 1); x = x1
    for s in (1, -1): y0, y1 = s * 19.6, s * 33.; b.block(242.6, 247.8, *sorted((y0, y1)), -1.4, 1.3, '#bfa988', 1); b.block(242.3, 248.1, *sorted((y0 - s * .3, y1 + s * .3)), 1.3, 1.7, '#d2c09f', 1)          # the plinths of the two great elephants (guards())
    w = 15.
    # ---------------- the terrace: two steps of dressed stone, each with a carved band of elephants and geese
    e0, e1, zl, xb, hw = EDGE; gs = np.random.RandomState(44)
    def stones(x, ya, yb, z0, z1, tone):
        for i, z_ in enumerate(np.arange(z0, z1 - .01, .62)):
            y = min(ya, yb) - gs.uniform(0, .8)
            while y < max(ya, yb): l_ = gs.uniform(1.1, 2.3); a_, c_ = max(y, min(ya, yb)), min(y + l_, max(ya, yb)); c_ - a_ > .06 and b.block(x + gs.uniform(0, .035), x + .5, a_ + .008, c_ - .008, z_, min(z_ + .605, z1), tone[gs.randint(len(tone))], 1); y += l_
    T = ('#b59c78', '#bfa682', '#a98f6c', '#c7af8c', '#b0966f')
    for s in (1, -1):
        b.block(e0 + .4, e1 + 1, *sorted((s * (w + .8), s * hw)), LOW - 1, zl - .02, '#a58c6a', 1); b.block(e1 + .4, FX - 3.3, *sorted((s * (w + .8), s * (hw - 3))), LOW, TERR - .02, '#a58c6a', 1)
        stones(e0, s * (w + .8), s * hw, LOW - .4, zl - 1.7, T); band(b, e0 + .02, s * (w + .9), s * hw, zl - 1.7, 1.4, gs, True); b.beam((e0 + .1, s * (w + .7), zl - .1), (e0 + .1, s * (hw + .2), zl - .1), .6, .34, '#cdb693', 1)
        stones(e1, s * (w + .8), s * (hw - 3), zl - .1, TERR - 1.7, T); band(b, e1 + .02, s * (w + .9), s * (hw - 3), TERR - 1.7, 1.4, gs, True); b.beam((e1 + .1, s * (w + .7), TERR - .1), (e1 + .1, s * (hw - 2.8), TERR - .1), .6, .34, '#cdb693', 1)
        rail2(b, (e1 + .3, s * (w + .9), TERR), (e1 + .3, s * (hw - 3.2), TERR), 1.15, PALE, 1.5); b.block(e0 + .4, FX - 3.4, *sorted((s * (w + .5), s * (w + .9))), LOW, zl, '#a58c6a', 1)
    b.block(FX - 3.4, xb, -hw + 3, hw - 3, LOW, TERR - .02, '#a58c6a', 1); b.block(e1 + 2, xb, -hw, hw, LOW - 1, zl, '#a58c6a', 1) if 0 else None
    # ---------------- banks of the canal, the quay before the town, the railing of the park
    def bank(p, q):
        p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; top = lambda c: float(park(c[0]))
        for i, u in enumerate(np.arange(0, L, .8)): c = p + d * u; b.beam((*c, -.9), (*c, top(c) + .22 + .05 * math.sin(7 * u)), .36, .36, (OAK, DARK, PALE)[i * 7 % 3], 0, up=(1, 0, 0))
        m = max(2, int(L / 8)); C = [p + (q - p) * i / m for i in range(m + 1)]; [b.beam((*a, top(a) + .2), (*c, top(c) + .2), .42, .2, PALE, 0) for a, c in zip(C, C[1:])]
    c0, c1 = CANAL; W2 = 60.
    for s in (1, -1): bank((c0, s * BROAD), (236., s * BROAD)); bank((236., s * BROAD), (236., s * W2)); bank((236., s * W2), (c1, s * W2)); bank((c1, s * W2), (c1, s * (w + 1)))
    bank((c0, -BROAD), (c0, BROAD)); X = X_TOWN + 4
    for i in range(5): b.block(c0 + i * .34 - .1, c0 + (i + 1) * .34, -7, 7, -.8, .78 - .17 * (i + 1), '#8f6a48', 0)
    for s in (1, -1): rail2(b, (X, s * 9, .6), (X, s * 110, .6), 1.5, OAK, 1.6); [b.post((X, s * y, 0), (X, s * y, 3.4), .34, .30, TEAK, 0, 10, [(0, .5), (.08, .5), (.10, .34), (.80, .30), (.82, .46), (.88, .50), (.92, .34), (1., .36)]) for y in (8.2, 60.)]; [b.pot(X, s * y, 3.4, .26, '#ffffff') or b.M[-1].fill(9) for y in (8.2, 60.)]
    return b


# ------------------------------------------------------------------ what is not timber
def pillars(m):
    """Eighty polished monoliths; those of the front carry the golden vine and the silver birds."""
    seg = 28; z = np.linspace(0, SEEN, 26); r = .54 - .10 * (z / SEEN) ** 1.15; a = np.arange(seg) * 2 * math.pi / seg; V = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(z[:, None], seg, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(25), np.arange(seg), indexing='ij'); q = (j + 1) % seg; F = np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1).reshape(-1, 4)
    for gold in (0, 1):
        at = [(FX + k * STEP, (c - 4.5) * STEP) for k in range(8) for c in range(10) if (k == 0) == bool(gold)]; g = np.random.RandomState(4 + gold); P = np.concatenate([V + [x, y, FLOOR] for x, y in at]); G = np.concatenate([V + g.uniform(0, 50, 3) for _ in at]); flat_mesh('pillars%d' % gold, P, np.concatenate([F + len(V) * k for k in range(len(at))]), m['stone'], dict(g=G))
def vines(b):
    g = np.random.RandomState(8)
    for c in range(10):
        p = V3(FX, (c - 4.5) * STEP, FLOOR); s = 1 if c % 2 else -1; t = np.linspace(.02, .985, 130); a = s * t * 2 * math.pi * 3.1 + c; rr = .54 - .10 * t ** 1.15 + .035; P = np.stack([rr * np.cos(a), rr * np.sin(a), t * SEEN], 1) + p; tube(b, P, .045, '#ffd070', 4, 7)
        for k in range(6, 128, 5):          # leaves and grapes by turns
            d = np.array((math.cos(a[k]), math.sin(a[k]), 0)); u = np.array((0, 0, 1.)); e = np.cross(u, d); w = P[k] + d * .02 + u * (.13 if k % 2 else -.13); M = np.stack([d, e, u], 1); ball(b, w, (.02, .075, .11), '#ffd070', 4, 8, M); tube(b, [P[k], w], .016, '#ffd070', 4, 5)
            if 0: [ball(b, w + d * .05 + e * (q - 1) * .06 + u * (-.10 - .07 * h), (.045,) * 3, '#ffd070', 4, 7) for h, n_ in ((0, 3), (1, 2), (2, 1)) for q in np.linspace(1 - (n_ - 1) / 2, 1 + (n_ - 1) / 2, n_)]
        for k in (38 + 7 * (c % 3), 92 - 6 * (c % 2)): d = np.array((-1, .25 * s, 0)); bird(b, V3(P[k][0], P[k][1], P[k][2]) if P[k][0] < p[0] else p + [-.5, 0, P[k][2] - p[2]], math.pi / 2 * s, .42, 2)
        b.post(p + [0, 0, SEEN - .20], p + [0, 0, SEEN], 1, 1, '#ffd070', 4, 20, [(0, .46), (.2, .52), (.5, .53), (.8, .52), (1., .46)])
    for k in range(8):          # the heads: a bell of hanging lotus petals under a round and a square stone
        for c in range(10):
            p = V3(FX + k * STEP, (c - 4.5) * STEP, FLOOR + SEEN); b.post(p - [0, 0, 1.55], p, 1, 1, '#ffffff', 3, 20, [(0, .46), (.06, .53), (.10, .47), (.16, .55), (.40, .74), (.52, .70), (.56, .52), (.66, .52), (.70, .66), (.80, .68), (.82, .60), (1., .60)]); b.beam(p - [0, .72, .06], p + [0, .72, -.06], 1.44, .22, '#ffffff', 3)
            if k < 3:
                for q in range(14): a = q * 2 * math.pi / 14; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); t = np.linspace(0, 1, 6); rr = np.interp(t, (0, .7, 1.), (.72, .80, .56)); w_ = .15 * np.array((.8, 1., 1., .85, .5, .05)); M_ = p - [0, 0, .72] + d * rr[:, None] - np.array((0, 0, .66)) * t[:, None]; b.add(np.stack([M_ - e * w_[:, None], M_ + d * .035, M_ + e * w_[:, None]], 1), OC.grid_faces(6, 3), '#ffffff', 3)


def boat(b, x, y, L=15., s=1):
    """A royal boat along y: planked hull with rising ends, a canopy of cloth on slim posts, a gilded rim."""
    n, k = 41, 11; u = np.linspace(-1, 1, n); t = np.linspace(-1, 1, k); half = 1.45 * np.clip(1 - np.abs(u) ** 2.6, 0, 1) ** .7 + .03; keel = -.45 + 1.9 * np.abs(u) ** 5; gun = .55 + 1.75 * np.abs(u) ** 4.; Y = y + s * u * L / 2 * (1 + .03 * np.abs(u) ** 6)
    P = np.stack([x + half[:, None] * np.sign(t) * np.abs(t) ** .7, np.repeat(Y[:, None], k, 1), keel[:, None] + (gun - keel)[:, None] * np.abs(t) ** 2.3], -1) + [0, 0, WATER]; b.add(P, OC.grid_faces(n, k), '#6a3a20', 0, vary=.02)
    for e in (0, -1): tube(b, P[:, e], .075, '#e9b04a', 7, 7)
    b.block(x - 1.1, x + 1.1, y - L * .34, y + L * .34, WATER + .05, WATER + .16, '#7a5637', 0)
    for v in np.linspace(-.26, .16, 5): [b.post((x + e * 1.05, y + s * v * L, WATER + .1), (x + e * 1.05, y + s * v * L, WATER + 2.6), .05, .045, '#e9b04a', 7, 7) for e in (1, -1)]
    U, S = np.meshgrid(np.linspace(-.29, .19, 21), np.linspace(-1, 1, 13), indexing='ij'); C = np.stack([x + 1.3 * S, y + s * U * L, WATER + 3.15 - .55 * S ** 2 - .07 * np.cos((U + .26) / .105 * 2 * math.pi) * .5], -1); b.add(C, OC.grid_faces(21, 13), '#b23a22', 6); 
    for e in (0, 12): D = C[:, e]; E = np.stack([D, D - [0, 0, .30]], 1); b.add(E, OC.grid_faces(21, 2), '#e2b25a', 6)
    for e in (1, -1): tip = V3(x, y + e * L / 2 * 1.03, WATER + 2.2); tube(b, [tip, tip + [0, e * .35, .5], tip + [0, e * .25, 1.0], tip + [0, -e * .05, 1.15]], (.11, .09, .07, .05), '#e9b04a', 7, 7); ball(b, tip + [0, -e * .1, 1.1], (.12, .12, .12), '#e9b04a', 7, 8)


def peacock(b, p, turn, k=1.):
    c, s = math.cos(turn), math.sin(turn); M = np.array([(c, -s, 0), (s, c, 0), (0, 0, 1.)]); at = lambda *q: p + M @ np.array(q, float) * k
    ball(b, at(0, 0, .52), np.array((.27, .15, .17)) * k, '#12507a', 7, 9, M); tube(b, [at(.18, 0, .58), at(.30, 0, .78), at(.29, 0, .98), at(.36, 0, 1.06)], np.array((.10, .055, .04, .045)) * k, '#0f58a0', 7, 7); tube(b, [at(.36, 0, 1.06), at(.46, 0, 1.03)], np.array((.03, .005)) * k, '#cfc6b0', 7, 5); [tube(b, [at(.34, 0, 1.1), at(.30 + .05 * j, .02 * j, 1.22)], .008 * k, '#1d6aa0', 7, 4) for j in (-1, 0, 1)]
    [tube(b, [at(.02, e * .06, .42), at(.0, e * .06, .0)], .014 * k, '#8a7a62', 7, 4) for e in (1, -1)]; U, S = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 7), indexing='ij'); w = .10 + .17 * U ** .8; P = np.stack([-.12 - 1.35 * U, w * S, .60 - .50 * U ** .7 + .05 * (1 - S ** 2)], -1).reshape(-1, 3); b.add(at(0, 0, 0) + P @ M.T * k, OC.grid_faces(9, 7), '#2f6a3a', 7)


def land(m):
    """Everything on the ground from the end of the street on: quay, lawns, walks, ponds, the bed of the canal, the king's ground, the country behind."""
    xs = np.r_[np.arange(108, 290, .5), np.arange(290, 400, 1.), np.linspace(401, 636, 40), 646, 1284, np.linspace(1294, 3400, 24)]; ys = np.r_[-2600, -1200, -600, -300, -170, -140, np.arange(-126, 126.1, .5), 140, 170, 300, 600, 1200, 2600]; X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = rise(X); W2 = 60.
    own = (1 - sm(X, 330, 400)) * (1 - sm(abs(Y) - np.interp(X, (250, 262), (74., 104.)), 0, 5)); Z = Z * (1 - own) + np.where(X < 262, park(X), LOW) * own; bed = ((X > CANAL[0]) & (X < CANAL[1]) & (abs(Y) < BROAD)) | ((X > 236) & (X < CANAL[1]) & (abs(Y) < W2)); Z = np.where(bed | ((X >= 261) & (X < FX - 3.6) & (abs(Y) < 15.2)), -1.2, Z)
    grass, sand, brown = [np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]) for h in ('#7a7236', '#c2a174', '#8f6d48')]; wob = 1.1 * (speck(np.stack([X, Y, 0 * X], -1), .35) - .5); green = (X > X_TOWN + 4) & (own > .5); C = np.where(green[..., None], grass, brown); A = abs(Y) + wob
    way = green & ((X + wob < CANAL[0] + 1) | ((A > BROAD) & (A < BROAD + 4.5) & (X < 236)) | (abs(A - 60) < 1.5) & (X < 232) | (abs(X + wob - 178) < 1.6) & (A > BROAD) | (abs(X + wob - 233) < 2) & (A > BROAD) & (A < 66) | (X > CANAL[1] - 1) & (X < FX + 2) & (A < 95) | (abs(A - 64) < 3.) & (X > 232) & (X < CANAL[1] + 4)); edge = ((X > CANAL[0] - 1) & (X < 237.2) & (abs(Y) < BROAD + 1.3)) | ((X > 234.8) & (X < CANAL[1] + 1) & (abs(Y) < W2 + 1.3)); C = C * (.62 + .76 * speck(np.stack([X, Y, 0 * X], -1), .16))[..., None]; C = np.where((way | edge)[..., None], sand, C)
    for x0, x1 in ((138., 170.), (188., 222.)): pond = (X > x0) & (X < x1) & (abs(abs(Y) - 43) < 9); ring = (X > x0 - 1.4) & (X < x1 + 1.4) & (abs(abs(Y) - 43) < 10.4); lv = float(park(x0)); Z = np.where(pond, lv - 1.6, np.where(ring, lv + .12, Z)); C = np.where((ring & ~pond)[..., None], brown * 1.25, C)
    C = np.where(bed[..., None], brown * .4, C); Z = np.where((X > 640) & (X < 1290), -1., Z); flat_mesh('park', np.stack([X, Y, Z], -1).reshape(-1, 3), OC.grid_faces(len(xs), len(ys)), m['park'], {}, dict(c=C.reshape(-1, 3)))
    def sheet(x0, x1, y0, y1, z): flat_mesh('water', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m['water'], smooth=False)
    sheet(RIVER[0], RIVER[1], -2600, 2600, RIVER[2]); sheet(CANAL[0] - .2, 236, -BROAD - .2, BROAD + .2, WATER); sheet(236, CANAL[1] + .2, -W2 - .2, W2 + .2, WATER); [sheet(x0, x1, s * 43 - 9, s * 43 + 9, float(park(x0)) - .22) for x0, x1 in ((138., 170.), (188., 222.)) for s in (1, -1)]


def crown(G, name, seed, tall, wide, deep, pal, leaf, n, flower=None, many=0., trunk=.30):
    """A real crown: boughs that carry clumps, each clump a shell of leaves, dark within, lit without; flowers sit on the outside."""
    import bpy
    g = np.random.RandomState(seed); P, F, off = [], [], 0
    def pipe(c, r):
        nonlocal off; v, f = LA.OA.tube(c, r, 7); P.append(v); F.append(f + off); off += len(v)
    base = tall - deep; c0 = np.array((g.normal() * .3, g.normal() * .3, base + .1 * deep)); pipe([(0, 0, -.3), (c0[0] * .3, c0[1] * .3, base * .5), c0], np.array((1.35, 1., .8)) * trunk); k = 34; a = np.arange(k) * 2.39996 + g.uniform(0, 6); e = np.linspace(-.35, 1., k); rr = np.sqrt(np.clip(1 - np.clip(e, 0, 1) ** 2, .04, 1)) * g.uniform(.72, 1., k); C = np.stack([wide * rr * np.cos(a), wide * rr * np.sin(a), base + deep * (.32 + .62 * e) * g.uniform(.9, 1.06, k)], 1); C += g.normal(size=(k, 3)) * [.13 * wide, .13 * wide, .07 * deep] + np.stack([wide * .22 * np.sin(2 * a + seed), wide * .18 * np.cos(3 * a + seed), 0 * a], 1); C[:, 2] = np.maximum(C[:, 2], base * .55)
    for q in C[::2]: m_ = (c0 + q) / 2 + [0, 0, -.10 * deep]; pipe([c0, m_, q], np.array((.42, .26, .08)) * trunk)
    i = g.randint(k, size=n); d = g.normal(size=(n, 3)); d[:, 2] = d[:, 2] * .8 + .25; d /= np.linalg.norm(d, axis=1)[:, None]; sz = wide * .36 * g.uniform(.75, 1.15, k)[i]; q = g.rand(n) ** .33; c = C[i] + d * (sz * q)[:, None] * [1, 1, .72]; u = d * .5 + g.normal(size=(n, 3)) * .5 + [0, 0, -.55]; u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, g.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1)[:, None]; L_ = leaf * g.uniform(.7, 1.25, n)[:, None]; col = np.array([lin(h) for h in pal])[:, :3][g.randint(len(pal), size=n)] * (g.uniform(.75, 1.2, n) * (.35 + .75 * q ** 2) * (.8 + .3 * np.clip(d[:, 2], -.5, 1)))[:, None]
    if flower: w = (g.rand(n) < many) & (q > .72); col[w] = np.array(lin(flower))[:3] * g.uniform(.8, 1.2, (w.sum(), 1)); L_[w] *= 1.15
    L = np.stack([c - u * L_, c - v * L_ * .30, c + u * L_, c + v * L_ * .30], 1).reshape(-1, 3); w = flat_mesh('wood6', np.concatenate(P), np.concatenate(F), G.bark); l = flat_mesh('leaves6', L, np.arange(4 * n).reshape(-1, 4), G.leaf, cols=dict(c=np.repeat(col, 4, 0)), smooth=False); G.k.setdefault(name, []).append((w.data, l.data)); [bpy.data.objects.remove(o) for o in (w, l)]


def palms(G, seed):
    """A tall palm with a crown of long bent feathers (toddy and coconut palms stood in every garden of the plain and the coast)."""
    import bpy
    g = np.random.RandomState(seed); h = g.uniform(9, 12.5); z = np.linspace(0, 1, 24); cv = np.stack([1.1 * z * z * g.normal(), 1.1 * z * z * g.normal(), h * z], 1); v, f = LA.OA.tube(cv, .19 * (1 - .35 * z) * (1 + .06 * (np.arange(24) % 2)), 9); L, C = [], []
    for i in range(30):
        a = i * 2.39996; el = R(np.interp(i, (0, 10, 22, 29), (75, 35, -5, -50))); ln = g.uniform(3., 3.9); u = np.linspace(0, 1, 34)[:, None]; d = np.array((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); q = cv[-1] + d * ln * u - np.array((0, 0, 1.6)) * u ** 2.2; T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, (0, 0, 1.)); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-6
        for j in range(3, 34):
            for sd in (1, -1): w = .75 * math.sin(math.pi * min(j / 34 + .15, 1)) ** .6; e = S[j] * sd * .72 + T[j] * .5 + np.array((0, 0, -.45)); o = T[j] * .03; L += [q[j] - o, q[j] + o, q[j] + e * w + o * .1, q[j] + e * w]; C += [np.array(lin(('#55682f', '#647a38', '#48592a')[g.randint(3)]))[:3] * g.uniform(.7, 1.2)] * 4
    w = flat_mesh('wood6', v, f, G.bark); l = flat_mesh('leaves6', np.array(L), np.arange(len(L)).reshape(-1, 4), G.leaf, cols=dict(c=np.array(C)), smooth=False); G.k.setdefault('palm', []).append((w.data, l.data)); [bpy.data.objects.remove(o) for o in (w, l)]


def grass(G, seed):
    """Two metres by two of lawn: blades, clover, small white and yellow flowers."""
    import bpy
    g = np.random.RandomState(seed); n = 5200; p = np.c_[g.uniform(-1.05, 1.05, (n, 2)), np.zeros(n)]; a = g.uniform(0, 6.28, n); e = np.stack([np.cos(a), np.sin(a), 0 * a], 1); h = g.gamma(6, .016, n)[:, None]; lean = np.c_[g.normal(size=(n, 2)) * .5, np.ones(n)] * h; w = g.uniform(.006, .012, n)[:, None]; L = np.stack([p - e * w, p + e * w, p + e * w * .3 + lean, p - e * w * .3 + lean], 1); C = np.array([lin(h_) for h_ in ('#66782f', '#7b8a3a', '#56682a', '#928f4a')])[:, :3][g.randint(4, size=n)] * g.uniform(.7, 1.2, (n, 1)); k = g.rand(n) < .012; L[k] = (p[k] + [0, 0, .07])[:, None] + np.array([(-.018, 0, 0), (0, -.018, 0), (.018, 0, 0), (0, .018, 0)]); C[k] = (.8, .78, .6); l = flat_mesh('grass6', L.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4), G.leaf, cols=dict(c=np.repeat(C, 4, 0)), smooth=False); G.k.setdefault('grass', []).append((l.data,)); bpy.data.objects.remove(l)


def lotuses(b):
    """Round leaves and flowers at the edges of the canal and in the ponds, a few white geese on the water."""
    g = np.random.RandomState(31); spots = [(g.uniform(150, 258), s * (BROAD - .5 - abs(g.normal()) * 1.9), WATER) for s in (1, -1) for _ in range(330)]
    for x0, x1 in ((138., 170.), (188., 222.)): spots += [(g.uniform(x0 + 1, x1 - 1), s * (43 + g.choice((-1, 1)) * (8.2 - abs(g.normal()) * 2.2)), float(park(x0)) - .22) for s in (1, -1) for _ in range(110)]
    keep = []; cl = np.random.RandomState(5).uniform(150, 258, 11)
    for i, (x, y, z) in enumerate(spots):
        if abs(abs(y) - BROAD) < 9 and np.min(np.abs(cl - x)) > 4.6: continue
        rr = g.uniform(.20, .42); a = np.linspace(.12, 6.16, 15) + g.uniform(0, 6); P = np.r_[[(x, y, z + .02)], np.stack([x + rr * np.cos(a), y + rr * np.sin(a), z + .035 + .03 * np.sin(3 * a)], 1)]; b.add(P, [(0, q, q + 1) for q in range(1, 15)] if False else [(0, q, q + 1, q + 1) for q in range(0)] or [(0, q, q + 1, q + 2) for q in range(1, 14, 2)], ('#4f6b35', '#5f7a3c', '#44602f')[g.randint(3)], 7, vary=.15)
        if g.rand() < .22:          # a flower on its stem, petals half open
            h = g.uniform(.18, .42); c = V3(x + .3, y, z + h); tube(b, [(x + .3, y, z - .1), c], .015, '#5a7038', 7, 4); col = ('#e8a0b0', '#e27f9a', '#f0d6d8')[g.randint(3)]
            for ring, (m, r_, up) in enumerate(((8, .23, .10), (6, .17, .17))):
                for q in range(m): a = (q + .5 * ring) * 2 * math.pi / m; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); b.add([c, c + d * r_ * .6 + e * r_ * .30 + [0, 0, up * .45], c + d * r_ + [0, 0, up], c + d * r_ * .6 - e * r_ * .30 + [0, 0, up * .45]], [(0, 1, 2, 3)], col, 7, vary=.08)
    for x, y, a in ((206, 9, .4), (208, 10.6, .7), (204.6, 11.4, .2), (214, -12, 2.6), (216, -13.3, 2.9), (243, 34, 1.), (232, -4, 3.4), (233.5, -5.6, 3.1)): goose(b, V3(x, y, WATER - .06), (math.cos(a), math.sin(a), 0), 1.0, '#ece8dc', 7)


def trees():
    """Shady rows along the walks, groves at the sides and behind, bushes and little trees on the hanging gardens; the middle stays open."""
    G = LA.Grove(21); g = np.random.RandomState(12); L = []; [crown(G, 'mango', 60 + i, *((8.6, 4.3, 6.6), (7.6, 4.9, 5.4), (9.8, 3.8, 7.6), (8.0, 4.2, 6.2), (9.2, 4.8, 6.6), (7.2, 3.9, 5.6), (10.4, 4.4, 7.4))[i], ('#557534', '#64843a', '#48682c', '#7a9444'), .20, 21000) for i in range(7)]; [crown(G, 'flame', 70 + i, *((6.0, 4.3, 4.4), (4.9, 4.6, 3.7), (6.9, 3.7, 5.2), (5.3, 4.9, 4.2), (6.2, 4.0, 5.0), (4.4, 4.2, 3.5))[i], ('#5a7034', '#4c6330', '#6b7d3e'), .15, 13000, ('#d8632a', '#e8a8b4', '#e2b23a', '#efe4d8', '#c94a3a', '#d98fa6')[i], (.5, .5, .4, .45, .3, .35)[i], .2) for i in range(6)]; [palms(G, 80 + i) for i in range(6)]; [grass(G, 90 + i) for i in range(3)]
    for s in (1, -1):
        for i, x in enumerate(np.arange(128, 234, 8.6)): L += [('flame' if i % 2 else 'palm', x + g.uniform(-.6, .6), s * 30.2 + g.uniform(-.5, .5), g.uniform(.72, .92) if i % 2 else g.uniform(.6, .8)), ('mango', x + g.uniform(-.8, .8), s * 57. + g.uniform(-1.6, 1.6), g.uniform(.6, 1.25)), ('mango', x + 4, s * g.uniform(64, 71), g.uniform(.6, 1.4))]
        for k in range(34): L.append((('mango', 'neem', 'palm', 'mango', 'flame')[k % 5], g.uniform(118, 262), s * g.uniform(62, 76), g.uniform(.6, 1.35)))
        for k in range(26): L.append((('palm', 'mango')[k % 2], g.uniform(262, 340), s * g.uniform(101, 124), g.uniform(.9, 1.2)))
        for y in (19., 40., 57., 79., 83.): L.append(('flame', g.uniform(271.5, 274), s * y, g.uniform(.50, .72)))
        for y in np.arange(18.5, 92, 2.1): L.append(('bush', g.uniform(265.2, 266.8), s * y, g.uniform(.5, .8)))
        for x in np.arange(162, 236, 1.9): L += [('grass', x, s * y, 1.) for y in np.arange(BROAD + 6., 33.5, 1.9)]          # lawn along the walk, only where a near camera sees it
        for x in np.arange(124, 235, 1.5): L.append(('bush', x, s * (BROAD + 5.1), g.uniform(.38, .55)))          # a low hedge between walk and lawn
    for k in range(70): L.append(('bush', g.uniform(322, 345), g.uniform(-60, 60), g.uniform(.6, 1.2)))          # a dark grove behind the open hall: the depth between the pillars
    for k in range(170): L.append((('mango', 'neem', 'palm')[k % 3], g.uniform(362, 430), g.uniform(-150, 150), g.uniform(.62, .95)))
    for k in range(260): x, y = g.uniform(124, 234), g.uniform(28, 112) * g.choice((-1, 1)); not (130 < x < 226 and 31 < abs(y) < 55) and L.append(('bush', x, y, g.uniform(.4, .8)))
    for k in range(1500):          # trees between the houses of the far town and on the bank of the river
        x = g.uniform(300, 612) if k < 1000 else g.uniform(1335, 1520); y = g.uniform(-1, 1) * (130 + x * .95)
        if not (x < 392 and abs(y) < 128) and not (x < 625 and abs(y) < .33 * x and k % 9): L.append((('mango', 'neem', 'palm', 'mango')[k % 4], x, y, g.uniform(.75, 1.1) if x < 700 else g.uniform(1.2, 2.)))
    Q, C6 = [], []; hue = [np.array(lin(h))[:3] for h in ('#d8632a', '#e8a8b4', '#e2b23a', '#efe4d8', '#c94a3a', '#d98fa6')]
    for k, x, y, z_ in L:
        i = g.randint(60); G.put(k, x, y, z_, g.uniform(0, 6.3), i, ground(x, y))
        if k == 'flame' and x < 262:          # fallen petals
            for _ in range(260): a, d = g.uniform(0, 6.3), abs(g.normal()) * 2.6 * z_; c = np.array((x + d * math.cos(a), y + d * math.sin(a), 0)); c[2] = float(park(c[0])) + .06; e = g.normal(size=(2, 3)) * [1, 1, .25]; e *= g.uniform(.05, .10) / np.linalg.norm(e, axis=1)[:, None]; Q += [c - e[0], c - e[1], c + e[0], c + e[1]]; C6 += [hue[i % 6] * g.uniform(.7, 1.1)] * 4
    flat_mesh('petals', np.array(Q), np.arange(len(Q)).reshape(-1, 4), G.leaf, cols=dict(c=np.array(C6)), smooth=False)
    for i, (x, y, z, k) in enumerate(GARDEN): G.put('flame' if i % 4 == 1 else 'bush', x, y, k * (.62 if i % 4 == 1 else 1.5), g.uniform(0, 6.3), g.randint(60), z)


def sky(disc=None):
    """What the eye sees of the sky (the light itself still comes from the real sky): deep blue above, rose and gold low down, long lit clouds, and the round sun.
    disc: its bearing and height in degrees; as a rule exactly behind the great lotus, seen from the last place of the camera."""
    import bpy
    disc = disc or tuple(float(q) for q in os.environ.get('DISC', '0,2.7').split(',')); w = bpy.context.scene.world; n = Mat.__new__(Mat); n.m, n.N, n.L = w, w.node_tree.nodes, w.node_tree.links; o = next(k for k in n.N if k.type == 'OUTPUT_WORLD'); src = o.inputs[0].links[0].from_socket
    a, e = R(disc[0]), R(disc[1]); D = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); d = n.node('TexCoord', out=0); q = n.node('SeparateXYZ', d).node.outputs; dot = n.f('ADD', n.f('ADD', n.f('MULTIPLY', q[0], D[0]), n.f('MULTIPLY', q[1], D[1])), n.f('MULTIPLY', q[2], D[2])); ang = n.f('MULTIPLY', n.f('ARCCOSINE', n.f('MINIMUM', dot, .9999999)), 180 / math.pi); el = n.f('MULTIPLY', n.f('ARCSINE', q[2]), 180 / math.pi)
    c = n.mix(n.map(el, 0., 3.5, kind='SMOOTHSTEP'), '#fbc06a', '#f0b88e'); c = n.mix(n.map(el, 2.5, 8., kind='SMOOTHSTEP'), c, '#b9b3c6'); c = n.mix(n.map(el, 6., 15., kind='SMOOTHSTEP'), c, '#5a89c2'); c = n.mix(n.map(el, 13., 42., kind='SMOOTHSTEP'), c, '#244f94')
    z = n.f('ADD', n.f('MAXIMUM', q[2], 0.), .10); p = n.node('CombineXYZ', n.f('DIVIDE', q[0], z), n.f('MULTIPLY', n.f('DIVIDE', q[1], z), .30), 0.); f = n.noise(n.v('ADD', p, n.v('SCALE', n.noise(p, .8, 3, out=1), .5)), 1.15, 7, .62); cl = n.f('MULTIPLY', n.map(f, .50, .68, kind='SMOOTHSTEP'), n.map(el, 1.5, 7.)); lit = n.mix(n.map(el, 3., 24.), '#ffc27a', '#f0b3a4'); c = n.mix(n.f('MULTIPLY', cl, .55), c, lit)
    wide, near = n.f('EXPONENT', n.f('DIVIDE', ang, -11.)), n.f('EXPONENT', n.f('DIVIDE', ang, -3.2)); g = lambda v, col, k: n.v('SCALE', n.mix(1., (0, 0, 0), col), n.f('MULTIPLY', v, k)); c = n.v('ADD', n.v('SCALE', c, float(os.environ.get('SKYPOWER', .58))), g(wide, (1., .50, .16), .75)); c = n.v('ADD', c, g(near, (1., .40, .07), 2.6)); rim = n.map(ang, .92, .80, kind='SMOOTHSTEP'); c = n.mix(rim, c, (7., 4.1, 1.15))
    lp = n.N.new('ShaderNodeLightPath'); bg = n.N.new('ShaderNodeBackground'); n.L.new(c, bg.inputs[0]); bg.inputs[1].default_value = 1.; x = n.N.new('ShaderNodeMixShader'); see = n.f('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']); n.L.new(see, x.inputs[0]); n.L.new(src, x.inputs[1]); n.L.new(bg.outputs[0], x.inputs[2]); n.L.new(x.outputs[0], o.inputs[0])


def clear_air(near=250., far=5200., deep=3800.):
    """No veil: only what is far away becomes a little paler and bluer, as on a clear morning. In place of opening_land.haze()."""
    import bpy
    for m in list(bpy.data.materials):
        if not m.node_tree or m.name.startswith(('dust', 'smoke')): continue
        n = Mat.__new__(Mat); n.m, n.N, n.L = m, m.node_tree.nodes, m.node_tree.links; o = next((k for k in n.N if k.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        fire = any(k.type == 'EMISSION' for k in n.N) and not m.name.startswith(('lamplit6', 'window6', 'path6', 'canal6'))
        if not fire and hasattr(m, 'cycles'): m.cycles.emission_sampling = 'NONE'          # else every leaf counts as a lamp and each picture takes four times as long (found by the rain clip thread)
        src = o.inputs[0].links[0].from_socket; d = n.node('CameraData').node.outputs['View Distance']; fac = n.f('MULTIPLY', n.f('SUBTRACT', 1., n.f('EXPONENT', n.f('DIVIDE', n.f('MAXIMUM', n.f('SUBTRACT', d, near), 0.), -1. * (far / 4)))), n.node('LightPath')); e = n.node('Emission', n.mix(n.map(d, 300., deep), '#7d93ad', '#b9b4b4'), .55); x = n.N.new('ShaderNodeMixShader'); n.L.new(fac, x.inputs[0]); n.L.new(src, x.inputs[1]); n.L.new(e, x.inputs[2]); n.L.new(x.outputs[0], o.inputs[0])


def glow():
    """What the great moment needs: the mouth of the arch filled with gold light, and a path of light on the water. Both seen only by the eye and by the water, they light nothing."""
    import bpy
    z, h, r_, _ = NAVE; x = FX + 1.6; n = Mat('window6'); t = n.node('BsdfTransparent', (1., .60, .20)); e = n.node('Emission', (1., .42, .07)); a = n.N.new('ShaderNodeAddShader'); n.L.new(t, a.inputs[0]); n.L.new(e, a.inputs[1]); n.L.new(a.outputs[0], n.o.inputs[0]); DAWN.append((e.node.inputs[1], .10, .55))
    P = bow(h, r_, -.2, x, 0, z, 61); q = P.copy(); q[:, 2] = z; c = np.arange(60); o = flat_mesh('goldlight', np.concatenate([q, P]), np.stack([c, c + 61, c + 62, c + 1], 1), n.m, smooth=False); o.visible_diffuse = o.visible_shadow = False
    n = Mat('path6'); g = n.node('NewGeometry', out=0); p = n.node('SeparateXYZ', g).node.outputs; wide = n.f('ADD', .9, n.f('MULTIPLY', p[2], .05)); f = n.f('EXPONENT', n.f('MULTIPLY', n.f('POWER', n.f('DIVIDE', n.f('ABSOLUTE', p[1]), wide), 2.), -1.)); f = n.f('MULTIPLY', f, n.map(p[2], 1., 30., 1., .25)); e = n.node('Emission', (1., .44, .09)); m_ = n.f('MULTIPLY', f, 1.); n.L.new(m_, e.node.inputs[1]); DAWN.append((m_.node.inputs[1], .1, 1.3)); t = n.node('BsdfTransparent', (1., 1., 1.)); a = n.N.new('ShaderNodeAddShader'); n.L.new(t, a.inputs[0]); n.L.new(e, a.inputs[1]); n.L.new(a.outputs[0], n.o.inputs[0])
    o = flat_mesh('sunpath', [(263.2, -9, .6), (263.2, 9, .6), (263.2, 9, 34), (263.2, -9, 34)], [(0, 1, 2, 3)], n.m, smooth=False); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; dawn(float(os.environ.get('DAWNLIGHT', 1.)))


def dawn(k):
    """How far the great light has come up: 0 quiet, 1 the last great note. For the film: dawn(ease(t, 5.6, 6.5)) before every picture."""
    import bpy
    for s_, a, b_ in DAWN: setattr(s_, 'energy' if hasattr(s_, 'energy') else 'default_value', a + (b_ - a) * k)
    l = bpy.data.lights.get('sun')
    if l: l['full'] = l.get('full', l.energy); l.energy = l['full'] * (.35 + .65 * k)


def ripple(t):
    """The water moves: t in seconds, before every picture."""
    for n in RIPPLES: n.inputs[0].default_value, n.inputs[1].default_value, n.inputs[2].default_value = .22 * t, .05 * t, .30 * t


def lights():
    """The sky before us lifts the shade; sunlight caught between the ribs and in the hall glows back out of them."""
    import bpy
    from mathutils import Matrix
    from opening_film import look
    def lamp(name, kind, power, col, M, **k): l = bpy.data.lights.new(name, kind); l.energy = power; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix(np.asarray(M).tolist()); o.visible_camera = o.visible_glossy = False; return o
    q = float(os.environ.get('FILL', 1.)); lamp('skyfill', 'SUN', float(os.environ.get('SKY', 1.2)), (.66, .62, 1.), look((-60, -45, 60), (0, 0, 0)), angle=R(70))
    for i, p in enumerate(LAMPS): lamp('oil%d' % i, 'POINT', 700., (1., .55, .22), Matrix.Translation(p), shadow_soft_size=.15)
    glow(); l = lamp('edge', 'SUN', 9., (1., .56, .20), look((60, -3, 60 * math.tan(R(12.5))), (0, 0, 0)), angle=R(1.2)); DAWN.append((l.data, .8, float(os.environ.get('RIM', 12.))))          # gold on every ridge, long shadows towards us
    dawn(float(os.environ.get('DAWNLIGHT', 1.)))
    z, h, r, _ = NAVE; lamp('glow', 'AREA', 2600 * q, (1., .58, .24), look((FX + 20, 0, z + 1.5), (FX + 6, 0, z + 9)), size=5.); [lamp('hallglow', 'AREA', 420 * q, (1., .80, .60), look((FX + (k + .5) * STEP, y, TOP - .3), (FX + (k + .5) * STEP + 1.5, y, FLOOR)), size=1.6) for k in (0, 2, 4, 6) for y in (-4 * STEP, -2 * STEP, 0, 2 * STEP, 4 * STEP)]


def build(mats, Works):
    """Everything of this file. mats: the list of materials of the town (timber, plaster, roof, clay, dark, iron, cloth)."""
    m = stuffs(); n = Mat('painted6'); n.set(Base_Color=n.col('c'), Roughness=.42, Coat_Weight=.3); paint = n.m; b = palace(77, Works); g = np.random.RandomState(3)
    boat(b, 249., 44.5, 15.5); boat(b, 249.5, -46.5, 14., -1); guards(Works)
    for k, (x, y) in enumerate(((126, 27), (131, -26.5), (150, 26.5), (163, -27), (139, 58), (186, 26), (201, -26.5), (271.5, 23), (272, -26), (265.6, 48))): peacock(b, V3(x, y, ground(x, y)), g.uniform(0, 6.3), g.uniform(.95, 1.15))
    b.mesh('palace', list(mats)[:7] + [paint, m['thatch'], m['gold'], m['silver'], m['lotus'], m['fall'], m['lamp']]); print('faces of the palace', sum(len(f) for f in b.F), flush=True)
    lotuses_ = Works(6); lotuses(lotuses_); lotuses_.mesh('lotuses', list(mats)[:7] + [paint]); v = Works(5); vines(v); v.mesh('vines', [mats[0], m['gold'], m['silver'], m['stone'], m['leafgold']]); pillars(m); T9 = 9 * STEP / 2; flat_mesh('hallfloor', [(FX - 3.3, -T9 - 3.5, FLOOR), (FX + 7 * STEP + 3.1, -T9 - 3.5, FLOOR), (FX + 7 * STEP + 3.1, T9 + 3.5, FLOOR), (FX - 3.3, T9 + 3.5, FLOOR)], [(0, 1, 2, 3)], m['floor'], smooth=False); land(m); trees(); lights(); sky(); return m


def rays(src, dst, at, power=.55, reach=.85, tint=(1., .70, .34), steps=96, scale=1.):
    """The light that breaks through the lattice: the bright parts of the arch and of the water are drawn outwards from the sun (at: its place in the picture, 0 to 1 from the upper left).
    Works on the finished picture, has no chance in it, so nothing can flicker; power 0 to 1 lets it grow with the last great note."""
    from PIL import Image
    def blur(a, sg): n = int(3 * sg) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / sg) ** 2); k /= k.sum(); [a := np.moveaxis(np.apply_along_axis(np.convolve, 0, np.pad(a, ((n, n), (0, 0)), 'edge'), k, 'valid'), 0, 1) for _ in range(2)]; return Image.fromarray(a.astype(np.float32))
    im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; h, w = im.shape[:2]; q = 2; sm_ = im[::q, ::q]; hh, ww = sm_.shape[:2]; lum = sm_.min(-1); cx, cy = at[0] * ww, at[1] * hh; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32); near = np.exp(-(((X - cx) / (.030 * scale * ww)) ** 2 + ((Y - cy) / (.040 * scale * hh)) ** 2) ** 3); lum = sm_.mean(-1); hall = (abs(X - cx) < .100 * scale * ww) & (Y > cy + .085 * scale * hh) & (Y < cy + .165 * scale * hh); m = np.clip((lum - .52) / .3, 0, 1) * np.maximum(near, .25 * hall); out = np.zeros_like(m); tot = 0
    for i in range(steps):
        k = 1 - reach * i / steps; a = (1 - i / steps) ** 1.3; x, y = cx + (X - cx) * k, cy + (Y - cy) * k; x0, y0 = np.clip(x.astype(int), 0, ww - 2), np.clip(y.astype(int), 0, hh - 2); fx, fy = x - x0, y - y0; out += a * ((m[y0, x0] * (1 - fx) + m[y0, x0 + 1] * fx) * (1 - fy) + (m[y0 + 1, x0] * (1 - fx) + m[y0 + 1, x0 + 1] * fx) * fy); tot += a
    out /= tot
    big = np.asarray(blur(out, 1.5).resize((w, h), Image.BICUBIC)); soft = np.asarray(blur(np.asarray(Image.fromarray(m.astype(np.float32)).resize((ww // 4, hh // 4), Image.BOX)), ww / 60).resize((w, h), Image.BICUBIC)); g = np.clip(big * 1.9 + soft * .16, 0, 1)[..., None] * power * np.asarray(tint, np.float32); Image.fromarray((np.clip(1 - (1 - im) * (1 - g), 0, 1) * 255 + .5).astype(np.uint8)).save(dst)
