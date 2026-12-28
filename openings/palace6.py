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
OURS (not known, in the forms of the time; the owner wishes something never seen before): everything above the pillars. The great sun arch, a horseshoe gable of bent teak as at Lomas
  Rishi but more than 40 m high; the three swept halls on each side that open like a bird's wings; the hanging gardens, threads of water, bridges, towers; the canal that runs straight to
  the town (the real one lay south of the hall, its length and breadth are not known here); boats, colours, the thickness of the pillars; that the gilding of Curtius belongs to this hall.
  The pillared hall itself has the size in which it was dug up.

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
TERR, FLOOR, STEP = 3.6, 5.8, 4.57              # height of the king's ground, of the floor of the great hall, from pillar to pillar
FX, SEEN = 276., 7.01                            # the front row of pillars; how much of a pillar is seen
TOP = FLOOR + SEEN
ARCH = (TOP + 2.1, 22.5, 36.5)                   # the sun arch: height of its feet, half its breadth, its rise (the point stands a tenth higher)
SUN_AT = ARCH[0] + 16.0                          # the heart of the lattice: here the sun stands, seen from the last place of the camera
OAK, DARK, PALE, TEAK = '#5f4029', '#422c1c', '#7c5a3a', '#6e4526'
def rise(x): q = np.clip((np.asarray(x, float) - 60) / 420, 0, 1); return 15. * q * q * (3 - 2 * q)      # the same as in the town
def park(x): return np.interp(x, (108, 122, 200, 262), (float(rise(108)), .85, 1.5, TERR))
def free(x, y): return X_TOWN - 5 < x < 385 and abs(y) < 126


# ------------------------------------------------------------------ stuffs
def stuffs():
    m = {}
    n = Mat('polished'); g = n.attr('g'); a, s = n.noise(g, 1.3, 4), n.noise(g, 34., 2, .5); spot = n.map(s, .60, .66); n.set(Base_Color=n.mix(n.f('MULTIPLY', spot, .75), n.mix(n.map(a, .3, .7), '#c39a6b', '#d8b88c'), '#3b2f27'), Roughness=.07, Specular_IOR_Level=.6, Coat_Weight=1., Coat_Roughness=.03); m['stone'] = n.m
    n = Mat('gilded'); g = n.attr('g'); a, b = n.noise(g, 1.8, 5, .65), n.noise(g, 26., 3); n.set(Base_Color=n.mix(n.map(a, .35, .7), '#f0b545', '#b9782a'), Metallic=1., Roughness=n.map(a, .3, .75, .17, .36), Normal=n.bump(b, .0012)); m['gold'] = n.m
    n = Mat('silvern'); g = n.attr('g'); n.set(Base_Color='#dcdad2', Metallic=1., Roughness=.24); m['silver'] = n.m
    n = Mat('floor6'); g = n.node('NewGeometry', out=0); q = n.v('MULTIPLY', g, (.55, 7., 1.)); a, b = n.noise(q, 1., 5, .6), n.noise(g, .35, 4); n.set(Base_Color=n.mix(n.map(a, .3, .7), '#3e2514', '#70482a'), Roughness=n.map(b, .3, .7, .10, .24), Coat_Weight=.6, Coat_Roughness=.08, Normal=n.bump(a, .0016)); m['floor'] = n.m
    n = Mat('canal6'); g = n.node('NewGeometry', out=0); a, b = n.noise(n.v('MULTIPLY', g, (1., .45, 1.)), .9, 3, .5), n.noise(g, .05, 3); n.set(Base_Color='#0d1712', Roughness=.035, Specular_IOR_Level=.75, IOR=1.33, Normal=n.bump(a, .010)); m['water'] = n.m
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


def elephant(b, o, ux, uz, k, col, mat=0):
    """A walking elephant as a carved relief: o its feet, ux where it walks, uz up, k its height in metres."""
    ux, uz = np.asarray(ux, float), np.asarray(uz, float); n = np.cross(ux, uz); M = np.stack([ux, n, uz], 1); at = lambda x, z, d=0.: o + (ux * x + uz * z + n * d) * k
    def egg(x, z, a, c, t=0.): q = np.array([(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))]).T; ball(b, at(x, z), np.array((a, .16, c)) * k, col, mat, 10, M @ q)
    egg(-.05, .64, .50, .30); egg(.44, .74, .22, .23); egg(.33, .68, .15, .22)
    for x, s in ((-.40, .07), (-.24, -.08), (.16, -.06), (.31, .10)): tube(b, [at(x, .55), at(x + s * .5, .28), at(x + s, .0)], np.array((.115, .09, .095)) * k, col, mat, 7)
    tube(b, [at(.58, .74), at(.70, .58), at(.73, .36), at(.79, .18), at(.90, .16)], np.array((.10, .075, .055, .042, .03)) * k, col, mat, 7); tube(b, [at(.56, .58, .10), at(.72, .50, .12), at(.86, .56, .12)], np.array((.03, .026, .01)) * k, PALE, mat, 6); tube(b, [at(-.54, .72), at(-.62, .5), at(-.60, .3)], .018 * k, col, mat, 5)


def bird(b, p, turn, k, mat=2):
    """A small bird that sits: body, head, bill, long tail."""
    c, s = math.cos(turn), math.sin(turn); M = np.array([(c, -s, 0), (s, c, 0), (0, 0, 1.)]); at = lambda *q: p + M @ np.array(q, float) * k; t = R(28); T = M @ np.array([(math.cos(t), 0, -math.sin(t)), (0, 1, 0), (math.sin(t), 0, math.cos(t))]).T
    ball(b, at(0, 0, .42), np.array((.42, .24, .24)) * k, '#ffffff', mat, 10, T); ball(b, at(.36, 0, .76), np.array((.18, .15, .16)) * k, '#ffffff', mat, 8); tube(b, [at(.48, 0, .76), at(.68, 0, .72)], np.array((.06, .01)) * k, '#ffffff', mat, 5); tube(b, [at(-.25, 0, .32), at(-.7, 0, .12), at(-1.15, 0, -.02)], np.array((.13, .11, .07)) * k, '#ffffff', mat, 6)


# ------------------------------------------------------------------ the houses of the king
def prof(half, rise_, q, e):
    """The bow of a roof as Works.vault draws it: e from -1 to 1 along the bow; sideways and up."""
    if rise_ > 25:      # the great arch: a broad round horseshoe with a small point, as at Lomas Rishi, not a tall pointed one
        a = np.asarray(e) * R(128.); k = -math.cos(R(128.)); return np.sin(a) * (half + q), (np.cos(a) + k) / (1 + k) * (rise_ + q * 1.55) - q * .55 * (np.abs(np.asarray(e)) ** 3) + .085 * rise_ * np.exp(-np.abs(np.asarray(e) / .085) ** 1.25)
    a = np.asarray(e) * R(108.); return np.sin(a) * (half + q), (np.cos(a) + .31) / 1.31 * (rise_ + q) + .10 * rise_ * np.exp(-(np.asarray(e) / .10) ** 2)


def blossom(b, p, r, petals=10, mat=11, X=(-1., 0, 0), turn=0.):
    """An open lotus, flat in the plane across X: two rings of petals round a boss."""
    X = np.asarray(X, float); up = np.array((0, 0, 1.)); sd = np.cross(up, X)
    for ring, (k, r0, r1, w, lift) in enumerate(((petals, .26, 1., .27, 0.), (petals, .18, .70, .20, .10))):
        for i in range(k):
            a = turn + (i + .5 * ring) * 2 * math.pi / k; d = sd * math.cos(a) + up * math.sin(a); e = sd * -math.sin(a) + up * math.cos(a); t = np.linspace(0, 1, 6); wd = w * r * np.array((.35, .8, 1., .86, .5, .02)) * 10 / k; mid = p + d * (r * (r0 + (r1 - r0) * t))[:, None] + X * (r * (lift + .10 * np.sin(math.pi * t)))[:, None]
            b.add(np.stack([mid - e * wd[:, None], mid + X * r * .05, mid + e * wd[:, None]], 1), OC.grid_faces(6, 3), '#ffffff', mat, vary=0)
    b.post(p - X * .04 * r, p + X * .18 * r, 1, 1, '#ffffff', 9, 14, [(0, .24 * r), (.6, .24 * r), (.85, .17 * r), (1., .01)])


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
        for sg in (1, -1): tube(b, P + N * (sg * .62 * r * np.sin(w))[:, None], .085 * r, '#ffffff', 11, 6)          # two stems wind round each other and leave eyes for the flowers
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


def storey(b, x0, x1, y0, y1, z, h, deep=2.4, sides='fblr', win=2.3, wall='#c79a63', rail=1.05):
    """One storey of timber: rooms set back behind a gallery with slender posts, brackets and a railing."""
    b.block(x0, x1, y0, y1, z - .55, z, OAK, 0); b.block(x0 + deep, x1 - deep, y0 + deep, y1 - deep, z, z + h, wall, 1); ed = []
    if 'f' in sides: ed.append((V3(x0 + .35, y0 + .35, z), V3(x0 + .35, y1 - .35, z), V3(1, 0, 0)))
    if 'b' in sides: ed.append((V3(x1 - .35, y0 + .35, z), V3(x1 - .35, y1 - .35, z), V3(-1, 0, 0)))
    if 'l' in sides: ed.append((V3(x0 + .35, y0 + .35, z), V3(x1 - .35, y0 + .35, z), V3(0, 1, 0)))
    if 'r' in sides: ed.append((V3(x0 + .35, y1 - .35, z), V3(x1 - .35, y1 - .35, z), V3(0, -1, 0)))
    for p, q, inn in ed:
        L = np.linalg.norm(q - p); d = (q - p) / L; n = max(2, int(round(L / win))); b.rail(p, q, rail, PALE, .55); b.beam(p + [0, 0, h - .16], q + [0, 0, h - .16], .30, .32, OAK, 0)
        for i in np.arange(0, L, .62): b.beam(p + d * i - inn * .75 + [0, 0, -.30], p + d * i + inn * .1 + [0, 0, -.30], .16, .20, PALE, 0)          # ends of the joists under the gallery
        for i in range(n + 1):
            c = p + d * L * i / n; b.post(c, c + [0, 0, h - .3], .11, .10, '#8a3b22', 0, 8, [(0, .16), (.10, .16), (.12, .11), (.70, .095), (.74, .15), (.78, .10), (1., .11)])
            for s in (1, -1): b.beam(c + [0, 0, h - .95] + d * s * .08, c + [0, 0, h - .34] + d * s * .62, .11, .13, OAK, 0)
        for i in range(n):          # doors and lattice windows between them
            c = p + d * L * (i + .5) / n + inn * (deep - .37); lo, hi, w = (.05, 2.3, .52) if i % 3 == 1 else (.95, 2.25, .62)
            if not deep < L * (i + .5) / n < L - deep: continue
            C = lambda s, u, v: c + d * s + inn * v + [0, 0, u]; b.beam(C(0, lo, .02), C(0, hi, .02), 2 * w, .06, '#120c08', 4, up=np.cross((0, 0, 1), d)); [b.beam(C(s * (w + .07), lo - .06, -.05), C(s * (w + .07), hi + .06, -.05), .15, .15, OAK, 0, up=d) for s in (1, -1)]; b.beam(C(-w - .25, hi + .08, -.06), C(w + .25, hi + .08, -.06), .16, .17, OAK, 0)
            if i % 3 != 1: [b.beam(C(s, lo, -.03), C(s, hi, -.03), .045, .045, PALE, 0, up=d) for s in np.linspace(-w, w, 7)[1:-1]]; [b.beam(C(-w, u, -.02), C(w, u, -.02), .045, .045, PALE, 0) for u in np.linspace(lo, hi, 6)[1:-1]]


Y0, Y1, XC = 17.5, 76., FX + 15.                 # the wings: from where to where, the line of their ridges
def crest(y):
    """The one line in which all ridges sweep down and outwards, with a lifted end like the tip of a feather."""
    u = np.clip((np.asarray(y, float) - Y0) / (Y1 - Y0), 0, 1); return 13.0 + 31.0 * (1 - u) ** 1.55 + 3.0 * u ** 7
HALLS = ((17.5, 37., 8.6, 9.6), (37., 57., 7.6, 7.8), (57., 76., 6.6, 6.2))          # from, to, half the depth, height of the roof
def under(y): y = abs(y); k = 0 if y < 37 else 1 if y < 57 else 2; return float(crest(y)) - 1.3 * k - HALLS[k][3]      # height of the eaves


def swept(b, s, k):
    """The roof of one hall of a wing: a thick bow of thatch whose ridge follows the great line; bent ribs lie on it, the outer end is a lifted frame."""
    y0, y1, hx, rs = HALLS[k]; ys = np.linspace(y0 - .5, y1 + .9, 23); e = np.linspace(-1, 1, 33); u, v = prof(1., 1., 0., e); arc = np.r_[0, np.cumsum(np.hypot(np.diff(u * hx), np.diff(v * rs)))]
    def bent(y, q): z = float(crest(y)) - 1.3 * k + .9 * max(0, (y - y1 + 3) / 3.9) ** 2; return np.stack([XC + u * (hx + q), np.full(33, s * y), z - rs + v * (rs + q)], 1)
    for q, c_ in ((.55, '#b98d48'), (0., '#3a2718')):
        P = np.concatenate([bent(y, q) for y in ys]); i, j = np.meshgrid(np.arange(22), np.arange(32), indexing='ij'); F = np.stack([i * 33 + j, i * 33 + j + 1, (i + 1) * 33 + j + 1, (i + 1) * 33 + j], -1); b.add(P, F, c_, 8 if q else 0, place=np.concatenate([np.stack([arc, 0 * arc + y, 0 * arc], 1) for y in ys]))
    c = np.arange(32); L = [(y, .12, .50) for y in np.arange(y0 + 1.6, y1 - 1, 2.4)] + [(y0 - .4, .55, .8), (y1 + .5, .75, 1.0)]
    for y, h, w in L:          # ribs on the thatch, frames at the ends
        for q0, q1, o in ((.5, .5 + h, 0.),) + (((-.6, .55 + h, w),) if w > .6 else ()):
            A, B, C_, D = bent(y - w / 2, .5), bent(y - w / 2, .5 + h), bent(y + w / 2, .5 + h), bent(y + w / 2, .5); [b.add(np.concatenate([P, Q]), np.stack([c, c + 33, c + 34, c + 1], 1), TEAK if w > .6 else PALE, 0, vary=.04) for P, Q in ((A, B), (B, C_), (C_, D))]
    E, G = bent(y1 + .95, -.8), bent(y1 + .95, 1.25); b.add(np.concatenate([E, G]), np.stack([c, c + 33, c + 34, c + 1], 1), TEAK, 0); E, G = bent(y1 + .98, 1.0), bent(y1 + .98, 1.3); b.add(np.concatenate([E, G]), np.stack([c, c + 33, c + 34, c + 1], 1), '#ffffff', 9)
    for i, y in enumerate(np.arange(y0 + 1.4, y1, 2.4)):          # gilded pots and silver birds by turns along the ridge
        z = float(crest(y)) - 1.3 * k + .55 + .10 * rs
        if i % 2: b.pot(XC, s * y, z, .42, '#ffffff'); b.M[-1][:] = 9
        else: b.post((XC, s * y, z - .2), (XC, s * y, z + .35), .16, .10, '#ffffff', 9, 8); bird(b, V3(XC, s * y, z + .25), math.pi / 2 * s + .5, .95, 10)


def rail2(b, p, q, h=1.15, col=PALE, step=1.3):
    """The old railing: thick upright posts, three rounded bars let into them, a rounded coping."""
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); n = max(1, int(round(L / step))); [b.post(p + (q - p) * i / n, p + (q - p) * i / n + [0, 0, h], .13, .13, col, 0, 6) for i in range(n + 1)]; [b.post(p + [0, 0, u * h], q + [0, 0, u * h], .085, .085, col, 0, 6) for u in (.25, .52, .79)]; b.post(p + [0, 0, h + .04], q + [0, 0, h + .04], .14, .14, col, 0, 7)


def vine(b, p, L, g):
    """Green that falls over a railing: a few strands with leaves, some flowers."""
    for _ in range(3):
        n = 9; t = np.linspace(0, 1, n); P = p + np.stack([-.35 * np.sin(2.2 * t) - .2 * g.rand(), g.uniform(-.5, .5) * t + .10 * np.sin(9 * t + g.uniform(0, 6)), -L * g.uniform(.6, 1.) * t], 1); tube(b, P, .03, '#4a5a2a', 7, 4)
        for q in range(1, n):
            for _k in range(4): o = P[q] + g.normal(size=3) * [.12, .16, .14]; w = g.uniform(.09, .17); d = g.normal(size=(2, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; b.add([o - d[0] * w, o - d[1] * w * .5, o + d[0] * w, o + d[1] * w * .5], [(0, 1, 2, 3)], '#c0506a' if g.rand() < .12 else ('#587a32', '#6d8f3c', '#47682a')[g.randint(3)], 7, vary=.2)


def terrace(b, s, y0, y1, z, g, x0=FX - 1.5, x1=FX + 6.4):
    """A hanging garden: a broad deck on posts with struts, beds along the edge, vines that fall."""
    for y in np.linspace(y0 + .5, y1 - .5, max(3, int((y1 - y0) / 3.6) + 1)):
        for x in (x0 + .6, x1 - 1.2): b.post((x, s * y, TERR), (x, s * y, z - .5), .27, .21, TEAK, 0, 9); [b.beam((x, s * y, z - 2.2), (x + o[0] * 1.5, s * y + o[1] * 1.5, z - .5), .18, .2, PALE, 0) for o in ((0, 1), (0, -1), (-1, 0))]
        b.beam((x0 - .3, s * y, z - .42), (x1, s * y, z - .42), .34, .36, OAK, 0)
    b.block(x0, x1, *sorted((s * y0, s * y1)), z - .26, z, '#7a5637', 0); b.block(x0 + .25, x0 + 1.35, *sorted((s * (y0 + .4), s * (y1 - .4))), z, z + .5, OAK, 0); b.block(x0 + .33, x0 + 1.27, *sorted((s * (y0 + .5), s * (y1 - .5))), z + .4, z + .53, '#4a3a22', 1); rail2(b, (x0 + .1, s * y0, z), (x0 + .1, s * y1, z)); [rail2(b, (x0 + .1, s * y, z), (x1 - 3, s * y, z)) for y in (y0, y1)]
    [vine(b, V3(x0 - .05, s * y, z + .5), g.uniform(2.0, 4.6), g) for y in np.arange(y0 + .6, y1 - .3, .85) if g.rand() < .85]; GARDEN.extend(((x0 + .8, s * y, z + .4, g.uniform(.45, .8)) for y in np.arange(y0 + 1., y1 - .5, 1.7)))
GARDEN = []


def bridge(b, p, q, wide=2.0, arch=1.2):
    """A carved bridge of timber, bent like a bow, with the old railing."""
    p, q = np.asarray(p, float), np.asarray(q, float); n = 15; t = np.linspace(0, 1, n); P = p + (q - p) * t[:, None] + np.stack([0 * t, 0 * t, 4 * arch * t * (1 - t)], 1); d = (q - p) * [1, 1, 0]; d /= np.linalg.norm(d); sd = np.array((-d[1], d[0], 0)) * wide / 2
    for a, c in zip(P, P[1:]): b.beam(a, c, wide, .14, '#7a5637', 0); [b.beam(a + e * sd - [0, 0, .3], c + e * sd - [0, 0, .3], .24, .5, TEAK, 0) for e in (1, -1)]; [b.post(a + e * sd + [0, 0, h], c + e * sd + [0, 0, h], .06, .06, PALE, 0, 6) for e in (1, -1) for h in (.35, .65, 1.0)]
    [b.post(a + e * sd, a + e * sd + [0, 0, 1.1], .10, .10, PALE, 0, 6) for a in P[::2] for e in (1, -1)]


def sun_arch(b):
    """Ours: the enormous gable over the hall. Ribs of bent teak stand one behind the other like those of a boat turned over; sunlight comes through from behind."""
    z, h, r = ARCH; x = FX - 3.2
    rib(b, h, r, 1.3, 2.7, x - 1.6, 0, z, 1.5, TEAK, 0, 121); rib(b, h, r, 2.7, 3.15, x - 1.7, 0, z, 1.7, '#ffffff', 9, 121); rib(b, h, r, -.2, .95, x + .4, 0, z, 1.3, OAK, 0, 121); rib(b, h, r, .95, 1.3, x - .4, 0, z, 2.1, '#ffffff', 9, 121); rib(b, h, r, -1.7, -.6, x + 2.2, 0, z, 1.2, TEAK, 0, 121)
    c = np.arange(120); I, O = bow(h, r, -.6, x + 1.9, 0, z, 121), bow(h, r, -.2, x + 1.0, 0, z, 121); b.add(np.concatenate([I, O]), np.stack([c, c + 121, c + 122, c + 1], 1), '#7d3320', 0, vary=.02)
    # the frieze: elephants of carved wood, gilded, walk up on both sides on the outermost rib and meet a flower
    e = np.linspace(-1, 1, 601); u, v = prof(h, r, 1.42, e); arc = np.r_[0, np.cumsum(np.hypot(np.diff(u), np.diff(v)))]; half = arc[-1] / 2
    for s in (1, -1):
        for d in np.arange(3.4, half - 1.5, 2.3):
            t = half + s * d; p = np.array((x - 1.62, np.interp(t, arc, u), z + np.interp(t, arc, v))); p2 = np.array((x - 1.62, np.interp(t - s * .05, arc, u), z + np.interp(t - s * .05, arc, v))); ux = (p2 - p) / np.linalg.norm(p2 - p); n = np.array((0, -ux[2], ux[1])); n = n if np.dot(n[1:], p[1:] - np.array((0, z + .25 * r))) > 0 else -n; elephant(b, p - ux * .1, ux, n, 1.22, '#ffffff', 9)
    p = np.array((x - .1, 0, z + prof(h, r, 2.1, 0.)[1])); blossom(b, p + [-1.7, 0, 0], 1.7, 12)
    # ribs, purlins and the skin of the great roof
    X = np.arange(x + 4.6, FX + 31, 2.5)
    for k, q in enumerate(X): rib(b, h, r, -1.9, -.75, q, 0, z, .75, TEAK if k % 2 else OAK, 0, 81); rib(b, h, r, .55, .95, q, 0, z, .6, PALE, 0, 81)
    for w in np.linspace(-.97, .97, 27): uu, vv = prof(h, r, -.55, w); b.beam((x + 1.5, uu, z + vv), (X[-1] + 1, uu, z + vv), .34, .34, PALE, 0)
    c = np.arange(120); us = np.linspace(x + 1.2, X[-1] + 1.2, 14)
    for q, col, mat in ((.62, '#b98d48', 8), (-.40, '#9a6a3a', 0)): B = [bow(h, r, q, u_, 0, z, 121) for u_ in us]; ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B[0], axis=0), axis=1))]; i, j = np.meshgrid(np.arange(13), c, indexing='ij'); b.add(np.concatenate(B), np.stack([i * 121 + j, i * 121 + j + 1, (i + 1) * 121 + j + 1, (i + 1) * 121 + j], -1), col, mat, place=np.concatenate([np.stack([ar, 0 * ar + u_, 0 * ar], 1) for u_ in us]))
    for e_ in np.linspace(-.985, .985, 45): uu, vv = prof(h, r, .30, e_); b.beam((x - 2.2, uu, z + vv), (x + 1.4, uu, z + vv), .34, .34, PALE, 0)          # ends of the purlins
    lattice(b, x + 2.8, 0, z, h - 1.7, r - 1.9, (-1.9, -5.6, -9.2, -12.6, -15.6), 1.45, SUN_AT - z, 3.6)
    for i, y in enumerate(np.arange(FX - 2, X[-1], 2.9)): zz = z + r * 1.10 + .95 + .1; (b.pot(y, 0, zz, .6, '#ffffff'), b.M[-1].fill(9)) if i % 2 else bird(b, V3(y, 0, zz), math.pi + .4, 1.3, 10)
    # the balcony in the mouth of the arch
    b.block(x + .2, x + 5.2, -h + 1.2, h - 1.2, z + 1.4, z + 1.7, OAK, 0); rail2(b, (x + .3, -h + 1.6, z + 1.7), (x + .3, h - 1.6, z + 1.7), 1.3, PALE, 1.5); [b.beam((x + .5, y, z), (x + .5, y, z + 1.5), .3, .3, TEAK, 0, up=(0, 1, 0)) for y in np.linspace(-h + 1.8, h - 1.8, 15)]; g = np.random.RandomState(9); [vine(b, V3(x + .1, y, z + 2.3), g.uniform(1.5, 3.), g) for y in np.arange(-h + 2, h - 1.8, 1.05) if g.rand() < .7]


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
    sun_arch(b)
    # ---------------- the wings
    for s in (1, -1):
        for k, (y0, y1, hx, rs) in enumerate(HALLS):
            swept(b, s, k); X0 = XC - hx + 1.5; n = int(round((y1 - y0) / 2.4)); Y = np.linspace(y0 + .4, y1 - .3, n + 1); lv = [TERR + 1.0 + 4.15 * i for i in range(9)]
            b.block(X0 - 1.6, XC + hx, *sorted((s * y0, s * y1)), TERR - 1, TERR + 1., '#8a5a3a', 1)
            for i, y in enumerate(Y):          # posts up to the eaves, struts under the thatch
                e_ = under(y); b.post((X0, s * y, TERR + 1), (X0, s * y, e_ + .8), .24, .19, TEAK, 0, 9); b.beam((X0, s * y, e_ - 1.6), (X0 - 1.7, s * y, e_ + .15), .18, .22, PALE, 0)
            for y, y_ in zip(Y, Y[1:]):
                m = (y + y_) / 2; e_ = under(m); a_, c_ = sorted((s * y, s * y_)); f = lambda q: (X0 + 2.4, q, 0); lo = TERR + 1.; P = np.array([(X0 + 2.3, s * y, lo), (X0 + 2.3, s * y_, lo), (X0 + 2.3, s * y_, under(y_) + 1.5), (X0 + 2.3, s * y, under(y) + 1.5)]); b.add(P, [(0, 1, 2, 3)], ('#c79a63', '#b8854f', '#c9a06c')[k], 1, vary=.03)
                for j, z in enumerate(lv):
                    if z > e_ - 2.: break
                    j and (b.block(X0 - 1.0, X0 + 2.4, a_, c_, z - .3, z, OAK, 0), rail2(b, (X0 - .9, a_, z), (X0 - .9, c_, z), 1.0, PALE, 1.2), [b.beam((X0 - 1.5, a_ + (c_ - a_) * w, z - .42), (X0 + .5, a_ + (c_ - a_) * w, z - .42), .16, .2, PALE, 0) for w in (.2, .6)])
                    top = min(z + 2.6, e_ + .4); b.beam((X0 + 2.24, s * m, z + (.1 if (int(m) + j) % 2 else .9)), (X0 + 2.24, s * m, top), 1.3, .06, '#1a0f08', 4, up=(1, 0, 0)); [b.beam((X0 + 2.18, s * (m + w), z + .1), (X0 + 2.18, s * (m + w), top + .1), .16 if abs(w) > .6 else .05, .14 if abs(w) > .6 else .05, OAK, 0, up=(0, 1, 0)) for w in (-.72, -.4, -.13, .13, .4, .72)]; [b.beam((X0 + 2.16, s * (m - .7), h_), (X0 + 2.16, s * (m + .7), h_), .05, .05, PALE, 0) for h_ in np.arange(z + 1.3, top, .4)]
            ym = (y0 + y1) / 2 + (.6, .2, -.2)[k]; hg, rg = (5.4, 4.7, 4.0)[k], (10.2, 8.2, 6.6)[k]; zg = under(ym) - (2.4, 1.9, 1.3)[k]; eyes(b, X0 - 1.9, s * ym, zg, hg, rg, 6.); b.block(X0 - 2.2, X0 + 2, s * ym - hg, s * ym + hg, zg - .35, zg, OAK, 0); [b.post((X0 - 1.7, s * ym + w * hg, TERR + 1), (X0 - 1.7, s * ym + w * hg, zg - .3), .26, .22, TEAK, 0, 9) for w in (-.92, -.3, .3, .92)]
        T = ((25.5, 38.5, 16.0), (42.5, 56., 11.4), (60., 74., 7.8)); [terrace(b, s, *t, g) for t in T]
        bridge(b, (FX + 1.4, s * 22.0, TOP + 2.1), (FX + 1.4, s * 25.6, 16.), 2.0, .35); bridge(b, (FX + 1.4, s * 38.3, 16.), (FX + 1.4, s * 42.7, 11.4), 1.9, .5); bridge(b, (FX + 1.4, s * 55.8, 11.4), (FX + 1.4, s * 60.2, 7.8), 1.9, .4); bridge(b, (FX + 1., s * 73.8, 7.8), (FX - 3.5, s * 87.4, TERR + 5.1), 1.8, 1.6)
        for y, z in ((30., 16.), (47., 11.4), (52.5, 11.4), (66., 7.8)):          # threads of water: over a spout of copper, down into a basin, on to the canal
            x = FX - 2.6; b.beam((FX - 1.3, s * y, z - .05), (x - .1, s * y, z - .12), .34, .14, '#ffffff', 9); t = np.linspace(0, 1, 26)
            for q in range(7): w = g.uniform(.012, .03) * (1 + t) * (.5 + .5 * abs(np.sin(9 * t + q * 1.7))); o = (q - 3) * (.035 + .045 * t) + .03 * np.sin(5 * t + q); P = np.stack([np.stack([x - .15 - (.62 + .05 * (q % 3)) * np.sqrt(t), s * y + o + e * w, z - .1 - (z - TERR - .5) * t], 1) for e in (-1, 1)], 1); b.add(P, OC.grid_faces(26, 2), '#ffffff', 12)
            b.post((x - .85, s * y, TERR - .1), (x - .85, s * y, TERR + .55), 1, 1, '#9a7a58', 1, 14, [(0, 1.1), (1., 1.25), (1., 1.0), (.8, .95), (.8, .01)])
        # ---------------- watch tower: a slender frame of timber
        cx, cy, z = FX - 6., s * 90., TERR
        for k in range(5):
            r, h = 2.7 - .22 * k, 4.9 - .1 * k; [b.beam((cx + u * r, cy + v * r, z), (cx + u * (r - .2), cy + v * (r - .2), z + h), .34, .34, OAK, 0, up=(0, 1, 0)) for u in (1, -1) for v in (1, -1)]
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p, q = V3(cx + u * r + v * r, cy + v * r + u * r, z), V3(cx + u * r - v * r, cy + v * r - u * r, z); k < 4 and (b.beam(p, q + [0, 0, h], .16, .2, PALE, 0), b.beam(q, p + [0, 0, h], .16, .2, PALE, 0)); w = V3(u, v, 0) * .75; o = (p - q) / np.linalg.norm(p - q) * .75; rail2(b, p + w + o + [0, 0, h + .2], q + w - o + [0, 0, h + .2], 1.0)
            b.block(cx - r - .9, cx + r + .9, cy - r - .9, cy + r + .9, z + h, z + h + .22, OAK, 0); z += h + .22
        r = 1.75; [b.post((cx + u * r, cy + v * r, z), (cx + u * r, cy + v * r, z + 3.0), .14, .12, '#8a3b22', 0, 8) for u in (1, 0, -1) for v in (1, 0, -1) if u or v]; b.block(cx - 2.3, cx + 2.3, cy - 2.3, cy + 2.3, z + 3.0, z + 3.2, OAK, 0); eyes(b, cx - 2.2, cy, z + 3.2, 2.5, 3.6, 4.6)
    # ---------------- the stairway to the water: seven stages of timber
    n = 7; dz = (FLOOR - .1 - (WATER - .25)) / n; x = FX - 3.6; z = FLOOR - .08; w = 15.
    for k in range(n):
        for i in range(5): z -= dz / 5; b.block(x - .36, x + .1, -w, w, z - .16, z, ('#7a5637', '#6c4a2e', '#80603f')[(i + k) % 3], 0); x -= .36
        b.block(x - .62, x + .1, -w - .5, w + .5, z - .2, z, '#8a6644', 0); [b.beam((x - .3, y, z - 3.2), (x - .3, y, z - .1), .26, .26, DARK, 0, up=(0, 1, 0)) for y in np.linspace(-w, w, 11)]
        for s in (1, -1): b.beam((x - .3, s * (w + .3), z - 3), (x - .3, s * (w + .3), z + 1.15), .24, .24, PALE, 0, up=(0, 1, 0)); b.pot(x - .3, s * (w + .3), z + 1.15, .13, '#ffffff'); b.M[-1][:] = 9; k < n - 1 and [b.beam((x - .3, s * (w + .3), z + h), (x - .3 - .62 - 1.8, s * (w + .3), z - dz + h), .10, .16, PALE, 0) for h in (.35, .7, 1.05)]
        x -= .62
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
    """Eighty polished monoliths; those of the front are gilded, with the golden vine and the silver birds."""
    seg = 28; z = np.linspace(0, SEEN, 26); r = .46 - .09 * (z / SEEN) ** 1.15; a = np.arange(seg) * 2 * math.pi / seg; V = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(z[:, None], seg, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(25), np.arange(seg), indexing='ij'); q = (j + 1) % seg; F = np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1).reshape(-1, 4)
    for gold in (0, 1):
        at = [(FX + k * STEP, (c - 4.5) * STEP) for k in range(8) for c in range(10) if (k == 0) == bool(gold)]; g = np.random.RandomState(4 + gold); P = np.concatenate([V + [x, y, FLOOR] for x, y in at]); G = np.concatenate([V + g.uniform(0, 50, 3) for _ in at]); flat_mesh('pillars%d' % gold, P, np.concatenate([F + len(V) * k for k in range(len(at))]), m['gold' if gold else 'stone'], dict(g=G))
def vines(b):
    g = np.random.RandomState(8)
    for c in range(10):
        p = V3(FX, (c - 4.5) * STEP, FLOOR); s = 1 if c % 2 else -1; t = np.linspace(.02, .985, 130); a = s * t * 2 * math.pi * 3.1 + c; rr = .46 - .09 * t ** 1.15 + .035; P = np.stack([rr * np.cos(a), rr * np.sin(a), t * SEEN], 1) + p; tube(b, P, .042, '#ffd070', 1, 7)
        for k in range(6, 128, 5):          # leaves and grapes by turns
            d = np.array((math.cos(a[k]), math.sin(a[k]), 0)); u = np.array((0, 0, 1.)); e = np.cross(u, d); w = P[k] + d * .02 + u * (.17 if k % 2 else -.17); M = np.stack([d, e, u], 1); ball(b, w, (.022, .13, .16), '#ffd070', 1, 8, M); tube(b, [P[k], w], .016, '#ffd070', 1, 5)
            if k % 15 == 6: [ball(b, w + d * .05 + e * (q - 1) * .06 + u * (-.10 - .07 * h), (.045,) * 3, '#ffd070', 1, 7) for h, n_ in ((0, 3), (1, 2), (2, 1)) for q in np.linspace(1 - (n_ - 1) / 2, 1 + (n_ - 1) / 2, n_)]
        for k in (38 + 7 * (c % 3), 92 - 6 * (c % 2)): d = np.array((-1, .25 * s, 0)); bird(b, V3(P[k][0], P[k][1], P[k][2]) if P[k][0] < p[0] else p + [-.5, 0, P[k][2] - p[2]], math.pi / 2 * s, .30, 2)
        b.post(p + [0, 0, SEEN - .20], p + [0, 0, SEEN], 1, 1, '#ffd070', 1, 20, [(0, .385), (.2, .44), (.5, .45), (.8, .44), (1., .385)])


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
    xs = np.r_[np.arange(108, 290, .5), np.arange(290, 400, 1.), np.linspace(401, 1400, 60)]; ys = np.r_[-1200, -600, -300, -170, -140, np.arange(-126, 126.1, .5), 140, 170, 300, 600, 1200]; X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = rise(X); W2 = 60.
    own = (1 - sm(X, 330, 400)) * (1 - sm(abs(Y), 108, 125)); Z = Z * (1 - own) + np.where(X < 262, park(X), TERR) * own; bed = ((X > CANAL[0]) & (X < CANAL[1]) & (abs(Y) < BROAD)) | ((X > 236) & (X < CANAL[1]) & (abs(Y) < W2)); Z = np.where(bed | ((X >= 261) & (X < FX - 3.6) & (abs(Y) < 15.2)), -1.2, Z)
    grass, sand, brown = [np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]) for h in ('#7a7236', '#c2a174', '#8f6d48')]; wob = 1.1 * (speck(np.stack([X, Y, 0 * X], -1), .35) - .5); green = (X > X_TOWN + 4) & (own > .5); C = np.where(green[..., None], grass, brown); A = abs(Y) + wob
    way = green & ((X + wob < CANAL[0] + 1) | ((A > BROAD) & (A < BROAD + 4.5) & (X < 236)) | (abs(A - 60) < 1.5) & (X < 232) | (abs(X + wob - 178) < 1.6) & (A > BROAD) | (abs(X + wob - 233) < 2) & (A > BROAD) & (A < 66) | (X > CANAL[1] - 1) & (X < FX + 2) & (A < 95) | (abs(A - 64) < 3.) & (X > 232) & (X < CANAL[1] + 4)); edge = ((X > CANAL[0] - 1) & (X < 237.2) & (abs(Y) < BROAD + 1.3)) | ((X > 234.8) & (X < CANAL[1] + 1) & (abs(Y) < W2 + 1.3)); C = C * (.62 + .76 * speck(np.stack([X, Y, 0 * X], -1), .16))[..., None]; C = np.where((way | edge)[..., None], sand, C)
    for x0, x1 in ((138., 170.), (188., 222.)): pond = (X > x0) & (X < x1) & (abs(abs(Y) - 43) < 9); ring = (X > x0 - 1.4) & (X < x1 + 1.4) & (abs(abs(Y) - 43) < 10.4); lv = float(park(x0)); Z = np.where(pond, lv - 1.6, np.where(ring, lv + .12, Z)); C = np.where((ring & ~pond)[..., None], brown * 1.25, C)
    C = np.where(bed[..., None], brown * .4, C); flat_mesh('park', np.stack([X, Y, Z], -1).reshape(-1, 3), OC.grid_faces(len(xs), len(ys)), m['park'], {}, dict(c=C.reshape(-1, 3)))
    def sheet(x0, x1, y0, y1, z): flat_mesh('water', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m['water'], smooth=False)
    sheet(CANAL[0] - .2, 236, -BROAD - .2, BROAD + .2, WATER); sheet(236, CANAL[1] + .2, -W2 - .2, W2 + .2, WATER); [sheet(x0, x1, s * 43 - 9, s * 43 + 9, float(park(x0)) - .22) for x0, x1 in ((138., 170.), (188., 222.)) for s in (1, -1)]


def trees():
    """Shady rows along the walks, groves at the sides and behind, bushes and little trees on the hanging gardens; the middle stays open."""
    G = LA.Grove(21); g = np.random.RandomState(12); L = []
    for s in (1, -1):
        for x in np.arange(128, 234, 8.2): L += [('neem', x + g.uniform(-.6, .6), s * 30. + g.uniform(-.5, .5), g.uniform(.50, .64)), ('neem', x + g.uniform(-.6, .6), s * 56. + g.uniform(-.5, .5), g.uniform(.62, .80)), ('neem', x + 4, s * 66., g.uniform(.7, .9))]
        for k in range(70): L.append((('neem', 'neem', 'date')[k % 3], g.uniform(118, 262), s * g.uniform(72, 118), g.uniform(.75, 1.15)))
        for k in range(24): L.append((('date', 'neem')[k % 2], g.uniform(262, 300), s * g.uniform(97, 122), g.uniform(.8, 1.1)))
        for y in (19., 40., 57., 79., 83.): L.append(('neem', g.uniform(265, 270), s * y, g.uniform(.42, .55)))
        for y in np.arange(17.5, 84, 2.6): L.append(('bush', 264.6, s * y, g.uniform(.5, .8)))
    for k in range(70): L.append(('neem', g.uniform(314, 322), g.uniform(-30, 30), g.uniform(.8, 1.1)))          # a dark grove behind the open hall: the depth between the pillars
    for k in range(170): L.append((('neem', 'neem', 'date')[k % 3], g.uniform(322, 384), g.uniform(-120, 120), g.uniform(1.0, 1.6)))
    for k in range(260): x, y = g.uniform(124, 234), g.uniform(28, 112) * g.choice((-1, 1)); not (130 < x < 226 and 31 < abs(y) < 55) and L.append(('bush', x, y, g.uniform(.4, .8)))
    L += [(k, x + g.uniform(-.3, .3), y + g.uniform(-.3, .3), z_ * g.uniform(.86, 1.0)) for k, x, y, z_ in L if k == 'neem' and x < 275 for _ in (0, 1)]          # three crowns in one: thick shade
    for i, (k, x, y, z_) in enumerate(L): G.put(k, x, y, z_, g.uniform(0, 6.3), i % 3 if k == 'bush' else i % 2, float(park(x)) if x < 262 else TERR if x < 330 else float(rise(x)) - 2)
    for i, (x, y, z, k) in enumerate(GARDEN): G.put('neem' if i % 4 == 1 else 'bush', x, y, k * (.62 if i % 4 == 1 else 1.5), g.uniform(0, 6.3), i % 2, z)


def lights():
    """The sky before us lifts the shade; sunlight caught between the ribs and in the hall glows back out of them."""
    import bpy
    from mathutils import Matrix
    from opening_film import look
    def lamp(name, kind, power, col, M, **k): l = bpy.data.lights.new(name, kind); l.energy = power; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix(np.asarray(M).tolist()); o.visible_camera = o.visible_glossy = False; return o
    q = float(os.environ.get('FILL', 1.)); lamp('skyfill', 'SUN', float(os.environ.get('SKY', 2.2)), (1., .82, .68), look((-60, -45, 60), (0, 0, 0)), angle=R(70))
    z, h, r = ARCH; [lamp('glow', 'AREA', 26000 * q, (1., .58, .24), look((FX + 27, y, z + 9), (FX + 2, y * 1.8, z + 26)), size=14.) for y in (-9, 9)]; [lamp('hallglow', 'AREA', 1500 * q, (1., .62, .30), look((FX + 30, y, FLOOR + 5.5), (FX, y, FLOOR + 1.)), size=9.) for y in (-13, 0, 13)]


def build(mats, Works):
    """Everything of this file. mats: the list of materials of the town (timber, plaster, roof, clay, dark, iron, cloth)."""
    m = stuffs(); n = Mat('painted6'); n.set(Base_Color=n.col('c'), Roughness=.42, Coat_Weight=.3); paint = n.m; b = palace(77, Works); g = np.random.RandomState(3)
    boat(b, 249., 24.5, 15.5); boat(b, 249.5, -26., 14., -1)
    for k, (x, y) in enumerate(((126, 27), (131, -26.5), (150, 26.5), (163, -27), (139, 58), (186, 26), (201, -26.5), (265.5, 23), (266, -26))): peacock(b, V3(x, y, TERR if x > 262 else float(park(x))), g.uniform(0, 6.3), g.uniform(.95, 1.15))
    b.mesh('palace', list(mats)[:7] + [paint, m['thatch'], m['gold'], m['silver'], m['lotus'], m['fall']]); print('faces of the palace', sum(len(f) for f in b.F), flush=True)
    v = Works(5); vines(v); v.mesh('vines', [mats[0], m['gold'], m['silver']]); pillars(m); T9 = 9 * STEP / 2; flat_mesh('hallfloor', [(FX - 3.3, -T9 - 3.5, FLOOR), (FX + 7 * STEP + 3.1, -T9 - 3.5, FLOOR), (FX + 7 * STEP + 3.1, T9 + 3.5, FLOOR), (FX - 3.3, T9 + 3.5, FLOOR)], [(0, 1, 2, 3)], m['floor'], smooth=False); land(m); trees(); lights(); return m


def rays(src, dst, at, power=.55, reach=.85, tint=(1., .74, .42), steps=96):
    """The light that breaks through the lattice: the bright parts of the arch and of the water are drawn outwards from the sun (at: its place in the picture, 0 to 1 from the upper left).
    Works on the finished picture, has no chance in it, so nothing can flicker; power 0 to 1 lets it grow with the last great note."""
    from PIL import Image
    def blur(a, sg): n = int(3 * sg) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / sg) ** 2); k /= k.sum(); [a := np.moveaxis(np.apply_along_axis(np.convolve, 0, np.pad(a, ((n, n), (0, 0)), 'edge'), k, 'valid'), 0, 1) for _ in range(2)]; return Image.fromarray(a.astype(np.float32))
    im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; h, w = im.shape[:2]; q = 2; sm_ = im[::q, ::q]; hh, ww = sm_.shape[:2]; lum = sm_.min(-1); cx, cy = at[0] * ww, at[1] * hh; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32); near = np.exp(-(((X - cx) / (.085 * ww)) ** 2 + ((Y - cy) / (.16 * hh)) ** 2) ** 2); m = np.clip((lum - .80) / .2, 0, 1) * near; out = np.zeros_like(m); tot = 0
    for i in range(steps):
        k = 1 - reach * i / steps; a = (1 - i / steps) ** 1.3; x, y = cx + (X - cx) * k, cy + (Y - cy) * k; x0, y0 = np.clip(x.astype(int), 0, ww - 2), np.clip(y.astype(int), 0, hh - 2); fx, fy = x - x0, y - y0; out += a * ((m[y0, x0] * (1 - fx) + m[y0, x0 + 1] * fx) * (1 - fy) + (m[y0 + 1, x0] * (1 - fx) + m[y0 + 1, x0 + 1] * fx) * fy); tot += a
    out /= tot; big = np.asarray(blur(out, 1.5).resize((w, h), Image.BICUBIC)); soft = np.asarray(blur(np.asarray(Image.fromarray(m.astype(np.float32)).resize((ww // 4, hh // 4), Image.BOX)), ww / 60).resize((w, h), Image.BICUBIC)); g = np.clip(big * 1.9 + soft * .35, 0, 1)[..., None] * power * np.asarray(tint, np.float32); Image.fromarray((np.clip(1 - (1 - im) * (1 - g), 0, 1) * 255 + .5).astype(np.uint8)).save(dst)
