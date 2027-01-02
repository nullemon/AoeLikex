"""The human figure, its clothes, tools and weapons, its skeleton, and every pose. Faces +X, stands about 1.2 tall before SCALE."""
from core import *


# ------------------------------------------------------------------ the figure (faces +X)
# Real adult proportions: about seven heads tall, legs half the height, fingertips at mid thigh.
SCALE = 1.10
HIPZ, THIGH, SHIN, SOLE = .632, .285, .262, .055      # pelvis height, bone lengths, ankle above the ground
UARM, FARM = .212, .200                                # shoulder to elbow, elbow to the middle of the fist
SHY, SHZ = .121, .243                                  # shoulder joints, in the chest's own frame
CANT = 0.                                              # how far the bow leans to the left: used where it would be seen edge-on
NOCK = .42                                             # how far the bow string comes back at full draw
LHOLD = -.125                                          # where the left hand holds a two-handed tool


_C = {}
def C(h):
    """Linear colour of a hex string; '*.8' behind it darkens."""
    if h not in _C: c, _, k = h.partition('*'); _C[h] = np.array(lin(c)) * float(k or 1)
    return _C[h]


# ------------------------------------------------------------------ woven and printed patterns: pattern(u round the body 0..1, d up from the hem) -> colour
def weave(kind, n, h, *cols):
    a, b = C(cols[0]), C(cols[1]); c = C(cols[2]) if len(cols) > 2 else b
    def f(u, d):
        x, y = (u * n) % 1, (d / h) % 1; X, Y = abs(x - .5), abs(y - .5)
        if kind == 'stripe': return b if x < .34 else c if .60 < x < .76 else a
        if kind == 'band': return b if y < .34 else a
        if kind == 'check': return c if x < .36 and y < .36 else b if x < .36 or y < .36 else a
        if kind == 'dot': k = (u * n + .5 * (int(d / h) % 2)) % 1; return b if (abs(k - .5) / .27) ** 2 + (Y / .30) ** 2 < 1 else a
        if kind == 'loz': return c if X + Y < .20 else b if .40 < X + Y < .60 else a
        if kind == 'zig': return b if (y + 2 * X) % 1 < .40 else a
        return a
    return f


def edged(body, *bands, tooth=None):
    """A cloth with borders: bands (height, colour) from the hem up, then the body. tooth: (count, height, colour) of a row of points above them."""
    top = sum(w for w, _ in bands)
    def f(u, d):
        z = 0
        for w, c in bands:
            z += w
            if d < z: return C(c)
        if tooth and d - top < tooth[1] * (1 - 2 * abs((u * tooth[0]) % 1 - .5)): return C(tooth[2])
        return body(u, d) if callable(body) else C(body)
    return f


def dyed(rings, col, parent, n=9, amp=.06, dark=.55, sub=None, seg=None, twist=.5, start=0., quilt=None, material=None, cx=0):
    """Draped cloth: a loft whose pleats deepen towards the hem and are darker in the hollows. col: a hex or a pattern. quilt: (count, height, thread, knot) for padded lozenges."""
    A = [list(r) + [0] * (5 - len(r)) for r in rings]; seg = seg or (84 if callable(col) or quilt else 54)
    sub = sub or max(2, math.ceil(abs(A[-1][0] - A[0][0]) / (.0095 if callable(col) or quilt else .02) / (len(A) - 1)))
    q = spline(A, sub); v, f, c = [], [], []; m = len(q)
    for i, (z, rx, ry, cx, cy) in enumerate(q):
        t = i / (m - 1); g = start + (1 - start) * t; d = abs(z - q[-1][0])
        for s in range(seg):
            u = s / seg; a = 2 * math.pi * u; w = math.sin(a * n + t * twist * 6 + .8 * math.sin(a * 2 + 1)); k = 1 + amp * w * g
            sh = 1 - dark * g * max(0, -w) ** 1.2 + .10 * g * max(0, w); base = col(u, d) if callable(col) else C(col); o = 0
            if quilt:
                p, r = (u * quilt[0] + d / quilt[1]) % 1, (u * quilt[0] - d / quilt[1]) % 1; e = 2 * min(p, 1 - p, r, 1 - r); o = .010 * math.sqrt(e); base = C(quilt[2]) if e < .20 else C(quilt[3]) if e > .72 and quilt[3] else base * (.72 + .5 * e)
            v.append((cx + (rx * k + o) * math.cos(a), cy + (ry * k + o) * math.sin(a), z)); c.append(base * sh)
    for i in range(m - 1):
        for s in range(seg): f.append((i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s))
    f += [tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))[::-1]]
    return mesh(v, [p[::-1] for p in f] if A[0][0] > A[-1][0] else f, material or mat('#ffffff', .9, vcol=True), parent, cols=c)


# trunk: waist, ribs, chest, sloping shoulders (z, half depth, half width, ahead), in the chest's frame
TRUNK = [(-.05, .070, .094), (.02, .066, .090), (.09, .074, .103), (.165, .084, .121, .003), (.215, .078, .124, .001), (.250, .062, .104, -.004), (.275, .046, .068, -.008), (.300, .036, .043, -.008)]
_T = [np.array(k) for k in zip(*[(*r, 0)[:4] for r in TRUNK])]


def on(a, z, g=0.):
    """A point on the trunk's skin at angle a (0 ahead, 90 left) and height z, lifted by g."""
    rx, ry, cx = (np.interp(z, _T[0], k) + (g if i < 2 else 0) for i, k in enumerate(_T[1:])); return Vector((cx + rx * math.cos(R(a)), ry * math.sin(R(a)), z))


def ribbon(path, w, pat, par, lift=.006, ripple=2, closed=False, sub=5, nx=9, metal=False):
    """A folded band of cloth or leather lying on the trunk along path. pat(across 0..1, along) -> colour."""
    P0 = [Vector(p) for p in path]
    if closed: P0 = P0[-2:] + P0 + P0[:3]
    q = [Vector(p) for p in spline(P0, sub)]
    if closed: q = q[2 * sub:-2 * sub]
    v, f, c = [], [], []; L = 0
    for i, p in enumerate(q):
        t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((p.x / .0064, p.y / .0144, max(0, p.z - .215) * 700)).normalized(); n = (n - t * n.dot(t)).normalized(); s = n.cross(t); L += (p - q[i - 1]).length if i else 0
        for k in range(nx):
            x = k / (nx - 1); r = math.cos((x - .5) * ripple * 2 * math.pi) if ripple else 1; e = 1 - (2 * abs(x - .5)) ** 6
            v.append(p + s * (x - .5) * w + n * (lift * (.55 + .45 * r) * e - .004 * (1 - e))); c.append(np.array(pat(x, L)) * (.70 + .32 * (r * .5 + .5) if ripple else 1))
    for i in range(len(q) - 1):
        for k in range(nx - 1): f.append((i * nx + k, i * nx + k + 1, (i + 1) * nx + k + 1, (i + 1) * nx + k))
    return mesh(v, f, mat('#ffffff', .4, .5, vcol=True) if metal else mat('#ffffff', .9, vcol=True), par, cols=c)


def beads(pts, r, cols, par, gap=.0165, seg=6):
    """A string of beads along pts, colours in turn."""
    q = [Vector(p) for p in spline(pts, 8)]; d = 0; k = 0; v, f, c = [], [], []
    for a, b in zip(q, q[1:]):
        d += (b - a).length
        if d < gap: continue
        d = 0; i0 = len(v); col = C(cols[k % len(cols)]); k += 1
        v += [b + Vector(o) * r for o in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.62, .62, .4), (-.62, .62, .4), (-.62, -.62, .4), (.62, -.62, .4))]; c += [col] * 10
        f += [tuple(i0 + j for j in t) for t in ((0, 6, 9), (0, 1, 6), (1, 7, 6), (1, 2, 7), (2, 8, 7), (2, 3, 8), (3, 9, 8), (3, 0, 9), (4, 6, 7), (4, 7, 8), (4, 8, 9), (4, 9, 6), (5, 1, 0), (5, 2, 1), (5, 3, 2), (5, 0, 3))]
    return mesh(v, f, mat('#ffffff', .35, vcol=True), par, cols=c)


def scales(par, prof, z0, rows, dz, nn, cols, w, h, lace='#5a1d12'):
    """Overlapping bronze plates in rows round a body, each embossed down the middle and laced at the top. prof: rings (z, rx, ry) from low to high."""
    v, f, c = [], [], []; zs, xs, ys, cs = (np.array(k) for k in zip(*[(*r, 0)[:4] for r in prof]))
    for row in range(rows):
        z = z0 - row * dz
        for k in range(nn):
            a = 2 * math.pi * (k + .5 * (row % 2)) / nn; rx, ry = np.interp(z, zs, xs), np.interp(z, zs, ys)
            p = Vector((np.interp(z, zs, cs) + rx * math.cos(a), ry * math.sin(a), z)); nrm = Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
            t = Vector((-nrm.y, nrm.x, 0)); base = C(cols[row % len(cols)]) * rnd.uniform(.92, 1.08); z2 = z - h
            out = Vector(((np.interp(z2, zs, xs) - rx) * math.cos(a), (np.interp(z2, zs, ys) - ry) * math.sin(a), 0)); at_ = lambda u, q, o: p + t * u * w + Vector((0, 0, q * h)) + nrm * o - out * q
            for s, sh in ((-1, 1.10), (1, .82)):      # a light and a dark half meet in a ridge
                i0 = len(v); v += [at_(0, 0, .004), at_(s * .5, 0, 0), at_(s * .52, -.62, .006), at_(s * .28, -.92, .010), at_(0, -1.02, .016)]; c += [base * sh] * 5; f.append(tuple(range(i0, i0 + 5))[::s])
            if row % 2 and lace: i0 = len(v); v += [at_(-.13, -.50, .0125), at_(.13, -.50, .0125), at_(.13, -.68, .0145), at_(-.13, -.68, .0145)]; c += [C(lace)] * 4; f.append((i0, i0 + 1, i0 + 2, i0 + 3))
    return mesh(v, f, mat('#ffffff', .38, .4, vcol=True), par, cols=c, smooth=False)


# ------------------------------------------------------------------ who wears what
IND, IND2, MAD, SAF, TUR, GRN, TEAL, CRM, GLD, BRZ, LEA = '#23407f', '#3f68b0', '#8c2b18', '#e27a1c', '#eab02c', '#2f7a36', '#12676b', '#f0dfb4', '#f2b93c', '#c98a3a', '#6b3c1c'
GEAR = {
    'swordsman': dict(skin='#bd7846', torso='scale', dhoti=edged(weave('dot', 12, .042, IND, CRM), (.012, GLD), (.026, MAD), (.010, CRM), tooth=(22, .018, GLD)), pleat=(IND2, CRM), hem=.262, beard='full', tache='up', hat='turban', trim=GLD, plume=True, guards=True, shins='greave', baldric=True, dagger=True, torque=True),
    'spearman': dict(skin='#b06c3c', torso='quilt', coat=(TEAL, '#2fa39c', TUR), edge=SAF, dhoti=edged(weave('stripe', 11, .1, CRM, MAD, SAF), (.014, MAD), (.012, TUR), (.012, MAD)), ptrim=SAF, pleat=(CRM, '#b5452a'), hem=.240, beard=None, tache='up', hat='turban', trim=TUR, shins='wrap', wrap=('#c9a063', MAD), pouch=True, torque=False, sidehair=True),
    'archer': dict(skin='#bf7a48', torso='bare', hip=edged(weave('loz', 12, .046, GRN, '#123f1c', TUR), (.012, TUR), (.016, MAD), (.008, TUR)), dhoti=edged(weave('dot', 11, .05, CRM, '#3a7a3c'), (.012, MAD), (.012, TUR), (.020, GRN), tooth=(20, .018, MAD)), pleat=(CRM, GRN), hem=.262, beard=None, tache='thin', hat='band', trim=TUR, shawl=True, quiver=True, beads=True, torque=True, shins='anklet'),
    'villager': dict(skin='#b57040', torso='tunic', coat=edged(weave('stripe', 12, .1, '#ead6a2', '#b0562c', '#cfa45c'), (.010, MAD)), skirt=edged(weave('stripe', 12, .1, '#ead6a2', '#b0562c', '#cfa45c'), (.010, MAD), (.012, TUR), (.010, MAD)), sleeve=edged('#dcc38a', (.012, MAD), (.010, TUR)), dhoti=edged(weave('check', 12, .044, '#d9951f', '#9c4a18', '#5f220f'), (.018, '#6b2412'), (.010, CRM)), ptrim=MAD, pleat=('#dc9a26', '#8a3a14'), hem=.225, beard=None, tache='droop', hat='wrap', trim='#2b3f8c', shawl=True, pouch=True, sickle=True, beads=True),
    'horseman': dict(skin='#b06c3c', torso='lamellar', cols=('#8a3a1c', '#b5642a'), sleeve=edged(weave('zig', 8, .034, IND2, CRM), (.014, TUR)), dhoti=edged(weave('stripe', 11, .1, CRM, IND, IND2), (.014, MAD), (.014, TUR), (.012, IND)), pleat=(CRM, IND2), hem=.255, beard='point', tache='up', hat='turban', trim=GLD, plume=True, shins='wrap', wrap=(LEA, '#a8743c'), torque=True, dagger=True, baldric=True),
    'elephant': dict(skin='#a86538', torso='scale', sleeve=edged(weave('dot', 8, .036, TEAL, TUR), (.014, GLD)), dhoti=edged(weave('loz', 11, .046, TEAL, '#0b3f44', TUR), (.014, GLD), (.020, MAD), (.010, GLD)), pleat=(TEAL, TUR), hem=.262, beard='full', tache='up', hat='turban', trim=GLD, plume=True, guards=True, shins='greave', baldric=True, torque=True),
    'mahout': dict(skin='#9c5c32', torso='bare', hip=edged(weave('zig', 10, .040, TUR, MAD), (.014, GRN), (.010, CRM)), dhoti=edged(weave('check', 11, .046, CRM, GRN, '#154a22'), (.016, MAD), (.012, TUR)), pleat=(CRM, GRN), hem=.240, beard=None, tache='droop', grey=True, hat='wrap', trim=TUR, shawl=True, beads=True, torque=False, shins='anklet'),
    'driver': dict(skin='#b57040', torso='tunic', coat=edged(weave('dot', 13, .042, SAF, '#fbe2a0'), (.010, MAD)), skirt=edged(weave('dot', 13, .042, SAF, '#fbe2a0'), (.012, GLD), (.020, MAD), (.010, GLD), tooth=(22, .016, MAD)), sleeve=edged(weave('dot', 8, .036, SAF, '#fbe2a0'), (.012, GLD), (.014, MAD)), dhoti=edged(weave('stripe', 11, .1, CRM, IND, IND2), (.016, IND), (.010, GLD)), pleat=(CRM, IND), hem=.262, beard=None, tache='thin', hat='turban', trim=TUR, torque=True, beads=True, shins='anklet'),
    'bowman': dict(skin='#b06c3c', torso='scale', sleeve=edged(weave('stripe', 7, .1, GRN, TUR, CRM), (.014, GLD)), dhoti=edged(weave('dot', 11, .046, MAD, TUR), (.012, GLD), (.020, IND), (.010, GLD)), pleat=(MAD, TUR), hem=.262, beard='short', tache='up', hat='turban', trim=TUR, quiver=True, torque=True, shins='greave'),
    # Alexander's men. Bare legs, short tunic, bronze and linen, so that nobody takes them for Indians.
    'phalangite': dict(skin='#d39a6c', torso='linen', sleeve=edged('#d8cfb8', (.012, MAD)), dhoti=edged('#d8cfb8', (.016, MAD)), hem=.185, beard='short', tache='up', hat='helmet', crest=True, trim=GLD, shins='greave', baldric=True),
    'companion': dict(skin='#d39a6c', torso='cuirass', sleeve=edged('#e6dcc4', (.012, MAD)), dhoti=edged('#e6dcc4', (.016, MAD)), hem=.185, beard=None, tache='thin', hat='brim', trim=GLD, shins='greave', cloak=True, dagger=True),
    'alexander': dict(skin='#dda479', torso='cuirass', rich=True, sleeve=edged('#7a2a6a', (.014, GLD)), dhoti=edged('#7a2a6a', (.018, GLD)), hem=.185, beard=None, tache='none', hat='helmet', crest=True, plumes=True, trim=GLD, shins='greave', cloak=True, dagger=True),
}
GEAR['guardsman'] = dict(skin='#a86538', torso='lamellar', cols=('#8f979c', '#b4bbbd'), sleeve=edged('#efe2c0', (.012, GLD), (.016, MAD)), dhoti=edged('#f3e8cc', (.012, GLD), (.030, TEAM), (.010, GLD)), pleat=('#f3e8cc', MAD), hem=.225, beard='full', tache='up', hat='helmet', metal='#aeb6ba', knob=True, trim=GLD, shins='greave', baldric=True, dagger=True, torque=True)
GEAR['ashoka'] = dict(skin='#a86538', torso='scale', sleeve=edged(weave('dot', 8, .036, '#f3e4bc', GLD), (.014, GLD)), dhoti=edged(weave('dot', 12, .044, '#f6ead0', GLD), (.016, GLD), (.030, MAD), (.012, GLD)), pleat=('#f6ead0', GLD), hem=.262, beard='full', tache='up', hat='turban', trim=GLD, plume=True, guards=True, shins='greave', cloak=True, torque=True, dagger=True)      # the emperor before his change of heart; his looks are not recorded
# Age 3. The horsemen of Rajasthan and Ghor and a foot soldier of the Chola royal regiments. What is known of their dress and what is our own: docs/eras.md.
def rings(a, b, n=30, h=.017):
    """Riveted mail seen from a distance: rows of small rings, each row half a ring aside."""
    def f(u, d):
        k = int(d / h); x = (u * n + .5 * (k % 2)) % 1 - .5; y = (d / h) % 1 - .5; r = math.hypot(x, y); return C(a) * (1.25 if y > 0 else 1.0) if .20 < r < .50 else C(b)
    return f


MAIL, MAILG = rings('#a9b3b8', '#3d4650'), rings('#d8b458', '#33302c')
FLAP = lambda c, edge=GLD: edged(c, (.014, edge), (.008, '#5a1d12'))
GEAR['rajput'] = dict(skin='#a86538', torso='mail', mail=MAIL, sleeve=edged(rings('#a9b3b8', '#3d4650', 12), (.014, GLD)), dhoti=edged('#f6ead0', (.012, GLD), (.024, SAF), (.008, GLD)), nopleat=True, hem=.268, beard='full', tache='up', hat='pagri', trim=GLD, shins='boot', boot=('#7a2a18', GLD, '#f6ead0'), torque=True, dagger=True, baldric=True)
GEAR['cholaguard'] = dict(skin='#8f5630', torso='bare', dhoti=edged(TEAM, (.012, GLD), (.016, CRM), (.010, GLD)), ptrim=GLD, pleat=(TEAM, CRM), hem=.180, beard=None, tache='thin', hat='knot', trim=GLD, torque=True, beads=True, straps=True, belly=True, shins='anklet', barefoot=True)
GEAR['ghuridarcher'] = dict(skin='#c48a5c', torso='tunic', coat=TEAM, skirt=FLAP(TEAM), sleeve=edged(TEAM, (.012, TEAM), (.026, GLD), (.006, '#5a1d12')), long=edged(TEAM, (.020, GLD), (.008, '#5a1d12')), dhoti=FLAP(TEAM), nopleat=True, lapel=True, hem=.272, beard='point', tache='droop', hat='furcap', trim=TUR, quiver=True, braids=True, shins='boot', boot=('#4a2514', '#c08a4a', '#cbb98f'), pouch=True)
GEAR['ghuridlancer'] = dict(skin='#c48a5c', torso='lamellar', cols=('#76828a', '#a8b3b8'), sleeve=edged(rings('#a9b3b8', '#3d4650', 12), (.014, '#c98a3a')), long='#5a4630', dhoti=edged(TEAM, (.014, GLD), (.020, '#5a1d12'), (.008, GLD)), nopleat=True, hem=.275, beard='full', tache='droop', hat='helmet', metal='#aab4b8', spire=True, trim=TUR, shins='boot', boot=('#33201a', '#8f979c', '#8f979c'), baldric=True)
GEAR['prithviraj'] = dict(skin='#b0703f', torso='mail', mail=MAILG, sleeve=edged(weave('dot', 8, .036, '#f6ead0', SAF), (.014, GLD), (.012, MAD)), dhoti=edged(weave('dot', 10, .046, TEAM, GLD), (.014, GLD), (.024, CRM), (.010, GLD)), nopleat=True, hem=.268, beard=None, tache='up', hat='pagri', cloth=SAF, crown=True, trim=GLD, guards=True, shins='boot', boot=('#8c2b18', GLD, '#f6ead0'), cloak=True, torque=True, beads=True, quiver=True, dagger=True)
# The woman of the village: a breast cloth, a shawl over one shoulder, a pleated lower cloth drawn between the legs and reaching the calf, a girdle,
# rows of bangles, great ear-rings and a knot of hair with flowers. What is known and what is ours: docs/eras.md.
GEAR['villagerw'] = dict(skin='#b8774a', torso='bodice', coat=edged(weave('dot', 10, .040, '#a3271c', GLD), (.012, GLD), (.010, '#5a1d12')), hip=edged(weave('loz', 11, .046, '#e0a02c', '#a8481a', '#f6dc9a'), (.012, GLD), (.016, MAD), (.008, GLD)), dhoti='#e9d5a6', drape=edged('#e9d5a6', (.014, GLD), (.030, MAD), (.010, GLD)), ptrim=MAD, pleat=('#f3e3bc', '#c9a566'), hem=.285, beard=None, tache='none', hat='bun', trim='#f6e7bf', shawl=True, beads=True, torque=True, shins='drape', barefoot=True, girdle=True)
# Naiki Devi, who led Gujarat for her small son in 1178, and the boy. No likeness of either is known: hair covered by a long pale veil with a gold border, a long-sleeved
# bodice, jewels of the time; the boy in a coat and the turban of the house.
GEAR['queen'] = dict(skin='#b8774a', torso='tunic', coat=edged(weave('dot', 13, .042, '#8e2418', GLD), (.010, GLD)), skirt=edged(weave('loz', 12, .046, '#8e2418', '#5a1410', GLD), (.012, GLD), (.020, CRM), (.010, GLD)), sleeve=edged(weave('dot', 8, .036, '#8e2418', GLD), (.012, GLD)), long=edged(weave('dot', 7, .036, '#8e2418', GLD), (.016, GLD)), dhoti='#e9d5a6', drape=edged('#e9d5a6', (.014, GLD), (.030, MAD), (.010, GLD)), ptrim=GLD, pleat=('#f3e3bc', '#c9a566'), hem=.285, beard=None, tache='none', hat='bun', trim='#f6e7bf', beads=True, torque=True, shins='drape', barefoot=True, girdle=True)
GEAR['boyking'] = dict(skin='#bd7c4e', torso='tunic', coat=edged(weave('dot', 13, .046, '#e8a32c', '#fbe9b8'), (.010, MAD)), skirt=edged(weave('dot', 13, .046, '#e8a32c', '#fbe9b8'), (.012, GLD), (.020, MAD), (.010, GLD)), sleeve=edged(weave('dot', 8, .040, '#e8a32c', '#fbe9b8'), (.012, GLD)), long=edged(weave('dot', 7, .040, '#e8a32c', '#fbe9b8'), (.016, GLD)), dhoti='#f6ead0', pleat=('#f6ead0', GLD), hem=.262, beard=None, tache='none', hat='pagri', trim=GLD, torque=True, beads=True, shins='anklet')
RIDERS3 = ('rajput', 'ghuridarcher', 'ghuridlancer', 'prithviraj', 'savar')
GREEKS = ('phalangite', 'companion', 'alexander')
LIKE = {}      # riders from other files -> the rider here whose weapon and hands they share (mewar.py)
OWN = (*GREEKS, 'villagerw', 'guardsman', 'ashoka', 'cholaguard', 'queen', 'boyking', *RIDERS3)      # units with an outfit of their own on borrowed movements
KIN = {'villagerw': 'villager', 'phalangite': 'spearman', 'companion': 'horseman', 'alexander': 'horseman', 'guardsman': 'swordsman', 'ashoka': 'horseman', 'warelephant': 'elephant', 'naiki': 'elephant', 'queen': 'villager', 'boyking': 'villager', 'cholaguard': 'spearman', **{k: 'horseman' for k in RIDERS3}}      # whose movements and weapon they share
import gunpowder      # the soldiers of Age 4
GEAR.update(gunpowder.OUTFITS); OWN = (*OWN, *gunpowder.FOLK)


def soldier(kind='swordsman', crew=False):
    """crew: a rider or driver, without shield; what he wears depends on the mount he belongs to."""
    before = set(bpy.data.objects); mount = WHAT.split(':')[0]; who = kind; kind = KIN.get(kind, kind)
    role = who if who in OWN else mount if crew and mount in OWN else kind if not crew else {'spearman': 'elephant' if KIN.get(mount, mount) == 'elephant' else 'horseman', 'villager': 'mahout' if KIN.get(mount, mount) == 'elephant' else 'driver', 'archer': 'bowman'}.get(kind, kind)
    G = GEAR[role]; has = G.get; torso = G['torso']; bare = torso == 'bare'; armoured = torso in ('scale', 'lamellar', 'linen', 'cuirass', 'mail'); greek = role in GREEKS; slim_ = bare or torso == 'tunic'
    skin = mat(G['skin'], .55, noise=.07, scale=9); face = mat('#%02x%02x%02x' % tuple(min(255, int(int(G['skin'][i:i + 2], 16) * k)) for i, k in ((1, 1.12), (3, 1.13), (5, 1.14))), .55)     # faintly glowing, so the turban's shade does not swallow it
    fb = next(n for n in face.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Emission Color'].default_value = (*lin('#d08550'), 1); fb.inputs['Emission Strength'].default_value = .12
    foot = mat(G['boot'][0], .6) if has('boot') else mat('#%02x%02x%02x' % tuple(int(int(G['skin'][i:i + 2], 16) * .80) for i in (1, 3, 5)), .8)
    shade = mat('#7c4526', .8); T = TEAM; TD = TEAM + '*.45'
    team = mat(TEAM, .8); teamd = mat('#9c009c', .9); gold = mat('#f0b030', .3, .6); bronze = mat('#c4843a', .35, .5); steel = mat('#d2e4cc', .4, .15); red = mat('#a5281a', .4); gem = mat('#1fa39a', .2)
    leather = mat(LEA, .7); tan = mat('#a56a35', .7); dark = mat('#32190c', .8); hair = mat(G['grey'] if isinstance(G.get('grey'), str) else '#8d867c' if has('grey') else '#1a110d', .6); cream = mat(CRM, .85); trim = mat(G['trim'], .7)
    J = {}; rags = []
    root = J['root'] = joint(); body = J['body'] = joint(root)
    pel = J['pel'] = joint(body, (0, 0, HIPZ)); sp = J['spine'] = joint(pel, (0, 0, .05))
    grow = lambda rings, g: [(z, x + g, y + g, *r) for z, x, y, *r in rings]
    loop = lambda depth, g, top=.268, n=12: [on(a, top - depth * ((1 + math.cos(R(a))) / 2) ** 1.6, g) for a in (360 * k / n for k in range(n + 1))]     # a string round the neck, hanging in front
    fem = bool(has('girdle')); TR = [(z, x * a, y * b, *r) for (z, x, y, *r), a, b in zip(TRUNK, (1, .93, .86, .90, .92, .90, .90, .92), (1.03, .92, .80, .84, .85, .84, .84, .90))] if fem else TRUNK; slim = (lambda rr: [(z, x * .84, y * .84, *r) for z, x, y, *r in rr]) if fem else (lambda rr: rr)
    loft(TR, skin, sp, seg=28)
    if bare:      # chest and belly muscles, breastbone, shoulder blades, spine
        for y in (1, -1):
            ball(.052, skin, sp, (.047, y * .053, .172), (.76, 1.02, .72), (0, 12, y * 14)); ball(.045, skin, sp, (-.050, y * .058, .165), (.60, .9, 1.2))
            tube([(.079, y * .014, .137), (.081, y * .050, .133), (.068, y * .090, .148)], .0055, shade, sp, seg=6); ball(.0055, shade, sp, (.087, y * .056, .160), seg=6)
            for z in (.030, .062, .094): ball(.020, skin, sp, (.053 + z * .10, y * .020, z), (.7, 1, .78), seg=10)
            tube([(-.082, y * .022, .20), (-.090, y * .050, .155), (-.078, y * .075, .120)], .004, shade, sp, seg=5)
        tube([(.0855, 0, .185), (.080, 0, .13), (.0755, 0, .08), (.070, 0, .02)], .004, shade, sp, seg=6); tube([(-.066, 0, .02), (-.076, 0, .10), (-.080, 0, .20)], .005, shade, sp, seg=6); ball(.006, shade, sp, (.073, 0, .030), seg=6)
    coat = [(-.125, .112, .130), (-.08, .104, .124), (-.04, .092, .114), (0, .076, .100), (.05, .073, .098)]      # what hangs below the belt, in the pelvis frame
    if torso == 'scale':
        scales(sp, sorted(grow(TRUNK[:-1], .007)), .258, 7, .046, 13, ('#e3a54e', '#a8552a'), .066, .062, None)
        loft(grow(TRUNK[2:7], .004), mat('#8f2f1a', .85), sp, sub=3); scales(pel, grow(coat, .006), .016, 3, .036, 16, ('#e3a54e', '#a8552a'), .062, .056)
        loft([(.05, .070, .094), (-.06, .092, .112), (-.108, .102, .120)], dark, pel)
        rags.append(dyed([(-.085, .112, .130), (-.115, .120, .138), (-.140, .124, .142)], lambda u, d: C(GLD) if d > .038 else C(T) if (u * 26) % 1 < .62 else C(TD), pel, n=13, amp=.02, dark=.2))      # team fringe under the scales
        beads(loop(.030, .017, .262), .0075, (MAD, GLD), sp, .014)
    elif torso == 'lamellar':     # hide plates laced in upright rows
        a, b = G['cols']; pat = lambda u, d: C('#2c1208') if (u * 18) % 1 < .16 else C(TUR) if (d / .036) % 1 < .22 and .40 < (u * 18) % 1 < .76 else C(a if int(d / .036) % 2 else b) * (1.25 - .5 * ((u * 18) % 1))
        dyed(grow(TRUNK[:-1], .012)[::-1], pat, sp, n=1, amp=0, dark=0, seg=108, material=mat('#ffffff', .45, .15, vcol=True)); dyed(grow(coat[::-1], .006), pat, pel, n=9, amp=.02, dark=.35, seg=108)
        for z in (.055, .125, .195): tube([on(a, z, .015) for a in range(0, 360, 15)], .0055, bronze, sp, closed=True, seg=6)
    elif torso == 'mail':     # an iron shirt to the thigh, slit for riding, with gilt discs on the breast
        dyed(grow(TRUNK[:-1], .010)[::-1], G['mail'], sp, n=1, amp=0, dark=0, seg=150, material=mat('#ffffff', .4, .3, vcol=True)); dyed(grow(coat[::-1], .007), edged(G['mail'], (.012, GLD)), pel, n=8, amp=.04, dark=.45, seg=150, material=mat('#ffffff', .4, .3, vcol=True))
        tube(ringpts(.054, .068, .270, .010, cx=-.004), .010, gold, sp, closed=True, seg=6)
        for a, z in ((-27, .165), (27, .165), (0, .105)): p = on(a, z, .016); ball(.026, gold, sp, p, (.45, 1, 1), (0, 0, a), seg=12); ball(.010, red, sp, on(a, z, .028), (.6, 1, 1), seg=8)
    elif torso in ('linen', 'cuirass'):      # glued linen with tied shoulder flaps, or bronze shaped like the chest beneath; hanging strips below both
        if torso == 'linen':
            pat = lambda u, d: C(GLD) if .118 < d < .126 or .158 < d < .166 else C(T) if .126 < d < .158 else C(MAD) if d < .010 else C('#efe6d0')
            dyed(grow(TRUNK[:-1], .013)[::-1], pat, sp, n=1, amp=0, dark=0, seg=96)
            for y in (1, -1): ribbon([on(y * a, z, .024) for a, z in ((168, .19), (140, .245), (80, .268), (40, .225), (18, .165))], .046, lambda x, d: C(GLD) if x < .14 or x > .86 else C('#fbf4e2'), sp, .006, 0); ball(.009, gold, sp, on(y * 18, .165, .032), seg=8)
        else:
            m = mat('#f2bd4a' if has('rich') else '#d0913f', .3, .5); loft(grow(TRUNK[:-1], .014), m, sp, seg=28)
            for y in (1, -1):
                ball(.050, m, sp, (.058, y * .050, .175), (.72, 1.02, .74), (0, 12, y * 14)); tube([(.092, y * .012, .140), (.093, y * .050, .136), (.080, y * .092, .150)], .0045, dark, sp, seg=5)
                for z in (.045, .078, .108): ball(.021, m, sp, (.066 + z * .08, y * .021, z), (.7, 1, .7), seg=10)
            ribbon([on(a, .150, .024) for a in range(0, 360, 20)], .016, lambda x, d: C(T), sp, .003, 0, closed=True); ball(.013, red, sp, on(0, .235, .022), (.6, 1, 1), seg=8)
        tube(ringpts(.052, .066, .272, .010, cx=-.004), .008, gold, sp, closed=True)
        strip = lambda u, d: C('#3c1c10') if (u * 24) % 1 < .14 else C(GLD) if d > .100 or d % .05 < .006 else C(T) if int(u * 24) % 2 else C('#f3ead0')
        rags.append(dyed([(.03, .082, .106), (-.03, .100, .122), (-.085, .114, .134)], strip, pel, n=12, amp=.03, dark=.3, seg=96)); rags.append(dyed([(-.02, .092, .114), (-.10, .110, .130), (-.135, .118, .138)], strip, pel, n=12, amp=.04, dark=.45, seg=96))
    elif torso == 'quilt':
        base, thread, knot = G['coat']; dyed(grow(TRUNK[:-1], .007)[::-1], base, sp, n=1, amp=0, dark=0, quilt=(9, .078, thread, knot), seg=120)
        dyed(grow([coat[4], coat[2], coat[1], coat[0]], .006), edged(base, (.012, TUR), (.016, MAD), (.008, TUR)), pel, n=10, amp=.05, dark=.45, quilt=None)
        ribbon([(on(0, z, .020)) for z in (-.02, .06, .14, .20, .245)], .030, lambda x, d: C(TUR) if (d / .034) % 1 < .30 else C(G['edge']) if .2 < x < .8 else C(MAD), sp, .004, 0)      # button band
        tube(ringpts(.052, .062, .278, .010, cx=-.004), .012, mat(G['edge'], .8), sp, closed=True); tube(ringpts(.054, .066, .266, .010, cx=-.004), .006, gold, sp, closed=True)
    elif torso == 'tunic':
        dyed(grow(TRUNK[:-1], .009)[::-1], G['coat'], sp, n=7, amp=.035, dark=.50, twist=.8)
        dyed([(.05, .080, .104), (-.03, .098, .120), (-.10, .114, .134)], G['skirt'], pel, n=8, amp=.07, dark=.55, start=.4)
        tube(ringpts(.050, .070, .274, .012, cx=-.006), .009, mat(MAD, .8), sp, closed=True)
    elif torso == 'bodice':
        for y in (1, -1): ball(.043, mat('#a3271c', .8), sp, (.050, y * .041, .168), (.92, 1, .94))
        dyed([(.240, .068, .098, -.002), (.212, .082, .110, .004), (.170, .099, .110, .012), (.130, .082, .097, .006), (.108, .074, .090, .002)], G['coat'], sp, n=7, amp=.03, dark=.45, twist=.6)
    if has('hip'): rags.append(dyed([(.05, .078, .102), (-.03, .094, .118), (-.125, .108, .132)], G['hip'], pel, n=9, amp=.07, dark=.55, start=.4))
    if armoured or torso == 'quilt':
        for a0 in (1, -1):     # edging round the arm holes
            tube([(-.004 + .040 * math.cos(R(q)), a0 * (.096 + .008 * math.sin(R(q))), .220 + .046 * math.sin(R(q))) for q in range(0, 360, 30)], .007, gold if armoured else mat(G['edge'], .8), sp, closed=True, seg=6)
    lift = .018 if armoured else .014 if torso == 'tunic' else .012
    if has('shawl'):   # a long cloth over the left shoulder, in the team's colour
        path = [on(a, z, lift) for a, z in ((-58, .032), (-26, .080), (10, .135), (40, .195), (66, .240), (92, .262), (122, .235), (152, .175), (185, .110), (222, .055), (262, .020))]
        ribbon(path, .066 if bare else .074, lambda x, d: C(G['trim']) if x < .13 or x > .87 else C(T) if (d / .052) % 1 > .26 or .32 < x < .68 else C(G['trim']), sp, .012, 3, closed=True, nx=15)
        rags.append(dyed([(.02, .010, .020, -.082, -.070), (-.06, .009, .028, -.108, -.074), (-.17, .008, .034, -.122, -.078)], edged(T, (.012, G['trim']), (.012, T), (.010, G['trim'])), pel, n=3, amp=.12, dark=.5, seg=30))
    if has('cloak'):     # a short riding cloak pinned at the right shoulder, falling down the back
        edge = G.get('cloakcloth') or edged(T, (.016, GLD), (.010, T), (.008, GLD))      # cloakcloth: a cloak of a fixed colour, not the owner's
        rags.append(dyed([(.272, .020, .070, -.050), (.225, .022, .118, -.088), (.10, .024, .138, -.118), (-.06, .026, .160, -.150), (-.20, .028, .180, -.175)], edge, sp, n=7, amp=.16, dark=.55, seg=60))
        tube([on(a, z, .024) for a, z in ((-120, .245), (-70, .262), (-30, .235), (20, .238), (70, .262), (120, .245))], .016, mat(G['cloakneck'], .85) if G.get('cloakneck') else team, sp); ball(.016, gold, sp, on(-42, .238, .036), (.7, 1, 1), seg=10)
    if has('baldric'): ribbon([on(-a, z, lift + .006) for a, z in ((-62, .035), (-28, .085), (10, .140), (40, .200), (68, .245), (92, .266), (122, .240), (152, .180), (190, .105), (232, .040))], .026, lambda x, d: C('#d8923c') if abs(x - .5) < .17 and (d / .030) % 1 < .5 else C('#4a1408') if x < .16 or x > .84 else C('#a5301a'), sp, .005, 0, nx=9)
    if has('straps'):     # two leather bands crossed over the chest, a gilt disc where they meet
        for m in (1, -1): ribbon([on(-a * m, z, .014) for a, z in ((-62, .050), (-28, .100), (0, .140), (30, .185), (62, .235), (92, .262), (122, .240), (150, .190), (180, .140), (212, .095), (250, .060))], .024, lambda x, d: C(GLD) if abs(x - .5) < .18 and (d / .034) % 1 < .35 else C('#3a1a0e') if .12 < x < .88 else C('#8a4a24'), sp, .005, 0, nx=7)
        ball(.022, gold, sp, on(0, .140, .022), (.5, 1, 1), seg=10); ball(.010, red, sp, on(0, .140, .034), (.5, 1, 1), seg=8)
    if has('girdle'): beads([on(a, -.004, .030) for a in range(0, 361, 15)], .0095, (GLD, '#b5301c', GLD), sp, .017)      # strings of beads round the hips
    if has('belly'): ribbon([on(a, .050, .008) for a in range(0, 360, 20)], .020, lambda x, d: C('#8a2412') if (d / .030) % 1 < .3 else C(GLD), sp, .005, 0, closed=True)      # the stomach band of Chola bronzes
    if has('lapel'):     # the coat crosses over the breast, one side on the other
        ribbon([on(a, z, .016) for a, z in ((112, .268), (72, .262), (38, .225), (12, .160), (-14, .100), (-34, .040), (-44, -.010))], .034, lambda x, d: C(GLD) if .22 < x < .78 and (d / .030) % 1 > .22 else C('#5a1d12'), sp, .005, 0, nx=9)
        ribbon([on(-a, z, .013) for a, z in ((112, .268), (72, .262), (42, .230), (22, .185))], .030, lambda x, d: C(GLD) if .22 < x < .78 else C('#5a1d12'), sp, .004, 0, nx=9)
    if has('beads'):
        beads(loop(.070 if bare else .055, .015), .0085, ('#b5301c', GLD, '#b5301c', '#f3ead0'), sp)
        if bare: ball(.013, gold, sp, on(0, .190, .018), (.7, 1, 1.2), seg=8)
    if has('torque'):
        q = loop(.026, .012 if not armoured else .020, .272); tube(q[1:-1], .0085, gold, sp, seg=6); ball(.012, red, sp, q[0] + Vector((0, 0, -.004)), (.8, 1, 1.2), seg=8)
        for k in (1, -2): ball(.010, gold, sp, q[k], seg=6)
    if has('quiver'):   # tooled leather, a team-coloured band, bronze rims, fletchings in four colours
        a, b = Vector((-.112, .058, .00)), Vector((-.138, -.088, .27)); a.x -= .012 * armoured; b.x -= .012 * armoured; g = joint(sp, a); g.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); L_ = (b - a).length
        lz = weave('loz', 8, .050, '#7a4420', '#2f150a', TUR); dyed([(L_, .042, .042), (L_ * .5, .037, .037), (0, .032, .032)], lambda u, d: C(T) if .115 < d < .185 else C(GLD) if .100 < d < .200 else lz(u, d), g, n=1, amp=0, dark=0, seg=48)
        for z, r in ((L_, .044), (L_ - .022, .043), (.004, .034)): tube(ringpts(r, r, z, n=16), .007, gold, g, closed=True, seg=6)
        for k in range(7):
            x, y = .024 * math.cos(k * .9) * (k > 0), .024 * math.sin(k * .9) * (k > 0); fm = mat(('#f6efdc', '#d8341c', TUR, '#f6efdc', '#2f8a3c', '#d8341c', '#f6efdc')[k], .8); h = L_ + .060 + .012 * (k % 3)
            rod((x, y, L_ - .02), (x * 1.5, y * 1.5, h), .004, tan, g, seg=5); loft([(h - .048, .004, .004), (h - .038, .014, .008), (h - .006, .013, .007), (h, .003, .003)], fm, g, loc=(x * 1.4, y * 1.4, 0), rot=(0, 0, k * 50), sub=2, seg=8)
        if bare: ribbon([on(-a_, z, .016) for a_, z in ((-62, .030), (-28, .085), (10, .145), (40, .205), (68, .245), (92, .262), (122, .235))], .020, lambda x, d: C(TUR) if (d / .036) % 1 < .3 and .3 < x < .7 else C(LEA), sp, .004, 0, nx=7)
    # sash: twisted folds with a trim cord between, knotted at the left hip, ends with bands and fringe; a broad belt with a buckle on fighting men
    sr = .012 if slim_ else .020
    for dz, rr, m in ((.020, .013, team), (.038, .0145, team), (.055, .012, team), (.029, .008, trim), (.047, .008, trim)): tube(ringpts(.076 + sr * .8 + (.003 if m == trim else 0), .098 + sr + (.003 if m == trim else 0), dz, .005), rr, m, pel, closed=True)
    if not slim_:
        ribbon([(( .081 + sr) * math.cos(R(q)), (.103 + sr) * math.sin(R(q)), .036) for q in range(0, 360, 24)], .024, lambda x, d: C(GLD) if abs(x - .5) < .2 and (d / .040) % 1 < .4 else C('#4a2712'), pel, .012, 0, closed=True, sub=4, nx=7)
        ball(.021, gold, pel, (.112, -.012, .036), (.45, 1, 1)); ball(.010, red, pel, (.120, -.012, .036), (.6, 1, 1), seg=8)
    ball(.022, team, pel, (.092 + sr * .5, .052, .034), (.8, 1.2, 1)); tube(ringpts(.012, .020, .034, n=10, cx=.100 + sr * .5, cy=.052), .005, trim, pel, closed=True, seg=5)
    fl = J['flap'] = joint(pel, (.0, 0, -.01)); fx = .104 if slim_ else .114
    for y, w, l in ((.044, .017, .170), (.070, .015, .125)):
        rags.append(dyed([(.045, .009, w * .6, fx - .012, y), (-.04, .008, w, fx + .002, y), (-l, .007, w * 1.35, fx + .004, y + .004)], edged(T, (.010, G['trim']), (.012, T), (.008, G['trim'])), fl, n=3, amp=.14, dark=.5, seg=28))
        for k in range(4): rod((fx + .004, y + .004 + w * (k - 1.5) * .72, -l + .002), (fx + .006, y + .004 + w * (k - 1.5) * .85, -l - .026), .0048, trim, fl, .003, seg=5)
    if has('pouch'):   # belt pouch with a flap, stitched
        g = joint(pel, (.072, -.102, -.036)); g.rotation_euler = (0, 0, R(-48)); loft([(.026, .018, .024), (.010, .025, .031), (-.022, .026, .033), (-.036, .014, .022)], mat('#5a2f14', .8), g, sq=3, sub=3, seg=16); loft([(.030, .020, .026), (.012, .028, .034), (-.004, .029, .026), (-.012, .024, .010)], mat('#82491f', .8), g, sq=3, sub=3, seg=16); ball(.008, gold, g, (.030, 0, -.008), seg=6)
    if has('dagger') or has('sickle'):      # thrust through the sash
        g = joint(pel, (.094 + sr * .6, -.050, .045)); g.rotation_euler = (R(28), R(-6), R(-30))
        if has('dagger'):
            rod((0, 0, .012), (0, 0, .058), .0085, dark, g); ball(.012, gold, g, (0, 0, .064), seg=8); box(.016, .040, .010, (0, 0, .010), gold, g); loft([(.004, .009, .015), (-.090, .007, .011), (-.125, .003, .004)], red, g, sub=2, seg=10)
            for z in (-.01, -.06, -.105): tube(ringpts(.009, .0145 + z * .05, z, n=10), .004, gold, g, closed=True, seg=5)
        else: g.location = (-.03, -.112, .03); g.rotation_euler = (0, 0, R(-90)); rod((0, 0, -.03), (0, 0, .055), .008, mat('#8a5a30', .8), g); tube([(0, .045 - .060 * math.cos(R(q)), -.03 - .062 * math.sin(R(q))) for q in range(0, 170, 24)], [.007, .008, .008, .0075, .007, .006, .005, .003], steel, g, seg=6)
    dh, hem = G['dhoti'], G['hem']; c1, c2 = G.get('pleat', (CRM, CRM)); v, f, c = [], [], []; hh = min(hem + .02, .275)      # the fan of pleats between the knees
    for i in range(13):
        t = i / 12
        for j, u in enumerate(np.linspace(-1, 1, 15)):
            z = math.cos(j * math.pi); v.append((fx - .022 + .004 * t + .009 * z * t, u * (.020 + .026 * t) - .012, .01 - hh * t - .012 * abs(u) * t))
            c.append((C(G.get('ptrim', G['trim'])) if i == 12 or i == 9 else C(c2) if i > 9 or j % 4 == 0 else C(c1)) * (1.12 if j % 2 == 0 else .62))
            if i and j: k = len(v) - 1; f.append((k - 16, k - 15, k, k - 1))
    if not greek and not has('nopleat'): rags.append(mesh(v, f, mat('#ffffff', .95, vcol=True), fl, cols=c, smooth=False))
    # neck and head: brow, nose, cheekbones, eyes, jaw, ears
    nk = J['neck'] = joint(sp, (-.006, 0, .292))
    loft([(-.040, .044, .050), (-.012, .036, .037), (.030, .033, .034, .004), (.070, .034, .034, .006)], skin, nk)
    hd = J['head'] = joint(nk, (.012, 0, .088))
    loft([(-.066, .014, .016, .042), (-.056, .032, .031, .030), (-.032, .050, .043, .016), (.004, .064, .052, .005), (.040, .070, .056, -.002), (.072, .060, .050, -.005), (.094, .034, .030, -.006), (.100, .010, .010, -.006)], face, hd, sub=4, seg=24)
    loft([(-.017, .010, .014, .071), (-.009, .016, .013, .069), (.012, .010, .008, .067), (.026, .006, .007, .064)], face, hd, sub=3, seg=10)       # nose
    tube([(.057, .016, -.042), (.061, 0, -.041), (.057, -.016, -.042)], .0055, mat('#8e3f2a', .6), hd, seg=6)      # lips
    tip = {'none': (), 'up': ((.066, .021, -.030), (.054, .040, -.026), (.046, .050, -.008)), 'thin': ((.065, .020, -.029), (.056, .034, -.031), (.052, .038, -.032)), 'droop': ((.065, .022, -.032), (.054, .036, -.044), (.049, .040, -.060))}[G['tache']]
    rr = [.0055, .0062, .0045, .002] if G['tache'] == 'thin' else [.0085, .0095, .0065, .003]
    for y in (1, -1) if tip else (): tube([(.069, 0, -.026)] + [(a, y * b, z) for a, b, z in tip], rr, hair, hd)
    if G['beard']:
        full = G['beard'] == 'full'; low = {'full': -.104, 'point': -.108, 'short': -.082}[G['beard']]
        loft([(low, .008 if G['beard'] == 'point' else .018, .008 if G['beard'] == 'point' else .020, .050), (-.066, .036, .034, .034), (-.046, .036, .046, .021), (-.022, .012, .049, .003)], hair, hd, sub=4)
        if full:
            for y in (-.016, 0, .016): tube([(.070 - abs(y) * .4, y, -.052), (.070 - abs(y) * .5, y, -.078), (.058, y * .7, -.102)], .0045, mat('#4a3220', .6), hd, seg=5)     # combed locks
    for y in (1, -1):
        ball(.0105, mat('#fff8ea', .4), hd, (.0585, y * .0225, .0065), (.62, 1.25, .72), seg=10)
        ball(.0062, mat('#150c08', .3), hd, (.0640, y * .0215, .0065), (.7, 1.0, 1.05), seg=8)
        tube([(.0665, y * .010, .0125), (.0660, y * .023, .0155), (.0555, y * .037, .0105)], .0032, mat('#3a1c10', .8), hd, seg=5)      # upper lid
        tube([(.0675, y * .009, .0235), (.0665, y * .024, .0285), (.053, y * .042, .0215)], .0052, hair, hd, seg=6)
        ball(.015, face, hd, (.050, y * .029, -.012), (.7, .8, .7), seg=8)
        ball(.015, face, hd, (-.002, y * .054, -.002), (.75, .45, 1.2), seg=8)
        tube([(.002 + .011 * math.cos(q), y * .061, -.027 + .011 * math.sin(q)) for q in (2 * math.pi * k / 8 for k in range(8))], .0045, gold, hd, closed=True, seg=5); ball(.0055, red if armoured else gold, hd, (.002, y * .063, -.041), seg=6)      # big ear-rings
        tube([(.030, y * .052, .034), (.026, y * .053, .008), (.022, y * .051, -.014)], .006, hair, hd, seg=6)      # sideburn
    ball(.058, hair, hd, (-.022, 0, .010), (.95, .98, 1.0))
    if not armoured: loft([(.02, .030, .046, -.040), (-.03, .026, .044, -.044), (-.062, .014, .034, -.046)], hair, hd, sub=3, seg=16)      # hair at the nape
    # headgear in team cloth: low wraps wound with a band of a second colour, each unit with its own shape
    n = 28; wrap = lambda z, rx, ry, r, tl, sd, m=team: tube([(-.004 + rx * math.cos(a), ry * math.sin(a), z + tl * math.cos(a) + sd * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], r, m, hd, closed=True)
    tail = lambda y, l, w: dyed([(.055, .008, w * .7, -.072, y), (.0, .008, w, -.088, y), (-l, .007, w * 1.25, -.094, y * 1.3)], edged(T, (.008, G['trim']), (.010, T), (.007, G['trim'])), hd, n=3, amp=.12, dark=.45, seg=24)
    if has('braids'):      # the long plaits of the steppe
        for y in (1, -1): tube([(-.020, y * .058, -.010), (-.016, y * .078, -.060), (-.024, y * .092, -.115), (-.030, y * .094, -.175), (-.034, y * .092, -.225)], [.012, .013, .012, .011, .005], hair, hd, seg=6); ball(.010, gold, hd, (-.033, y * .093, -.215), seg=6)
    if G['hat'] == 'knot':     # oiled hair drawn up into a high side knot, tied with the owner's cloth
        jet = mat('#120c0a', .95); ball(.066, jet, hd, (-.008, 0, .046), (1.06, .93, .92)); wrap(.034, .071, .059, .0065, .020, 0, trim)
        for y in (-.034, -.012, .012, .034): tube([(.054, y, .066), (.014, y * .9 + .006, .106), (-.022, .014, .122)], .0045, mat('#33221a', .9), hd, seg=5)
        ball(.047, jet, hd, (-.030, .022, .152), (1.05, 1.1, .95)); ball(.030, jet, hd, (-.052, .044, .176), (1, 1.1, .8)); tube(ringpts(.034, .034, .112, .008, n=16, cx=-.022, cy=.014), .0125, team, hd, closed=True)
        tube([(-.030 + .047 * math.cos(a), .022 + .050 * math.sin(a), .150 + .020 * math.cos(a)) for a in (R(q) for q in range(120, 300, 20))], .0085, mat('#fbf4e2', .8), hd, seg=6)      # a string of jasmine behind
    elif G['hat'] == 'pagri':     # a big turban wound in many turns, a loose end down the back
        cl = mat(G['cloth'], .8) if has('cloth') else team; tl = G.get('cloth', T); ball(.066, mat(G['cloth'] , .9) if has('cloth') else teamd, hd, (-.010, 0, .068), (1.08, .98, .78))
        for z, rx, ry, r, t, sd, *m in ((.040, .074, .064, .0165, .016, .010), (.056, .079, .069, .0170, .012, -.014), (.073, .078, .068, .0070, .020, .012, trim), (.074, .076, .066, .0170, -.004, .018), (.090, .066, .056, .0165, .006, -.018), (.104, .050, .042, .0070, .004, .014, trim), (.106, .046, .038, .0160, -.004, .010), (.118, .024, .020, .0140, 0, 0)): wrap(z, rx, ry, r, t, sd, *(m or [cl]))
        ball(.030, cl, hd, (-.004, .052, .100), (1.1, .9, .9)); w = .017
        rags.append(dyed([(.070, .009, .013, -.080, -.020), (.0, .009, w, -.102, -.022), (-.09, .008, w * 1.3, -.118, -.026), (-.160, .007, w * 1.5, -.120, -.030)], edged(tl, (.012, GLD), (.008, tl), (.006, GLD)), hd, n=3, amp=.12, dark=.45, seg=26))
        if has('crown'):      # a gold circlet with leaf-shaped points and pearls
            tube(ringpts(.084, .074, .046, .014, n=26, cx=-.004), .0085, gold, hd, closed=True, seg=6)
            for k in range(-3, 4):
                a = R(k * 24); x, y = .088 * math.cos(a) - .004, .078 * math.sin(a); h = .056 - .008 * abs(k)
                loft([(0, .004, .013), (h * .5, .004, .014), (h, .002, .002)], gold, hd, loc=(x, y, .054 + .014 * math.cos(a)), rot=(0, 0, k * 24), sub=3, seg=10); ball(.0065, gem if k % 2 else red, hd, (x + .006 * math.cos(a), y + .006 * math.sin(a), .070 + .014 * math.cos(a)), seg=6)
            for k, (dy, h) in enumerate(((-.014, .060), (.014, .060), (0, .085))): loft([(0, .004, .004, .062), (h * .45, .007, .010, .062, dy * .6), (h * .8, .009, .015, .050, dy), (h + .010, .003, .003, .030, dy * 1.2)], mat('#fdf8ea', .7), hd, loc=(0, 0, .108), sub=3, seg=8)
        elif not has('plain'):
            ball(.015, gold, hd, (.082, 0, .076), (.55, 1, 1.15), seg=10); ball(.009, gem, hd, (.090, 0, .076), (.7, 1, 1.1), seg=8)
            for k, (dy, h) in enumerate(((-.010, .040), (.010, .040), (0, .060))): loft([(0, .003, .003, .078), (h * .5, .005, .008, .076, dy), (h, .003, .003, .058, dy * 1.4)], mat('#fdf8ea', .7), hd, loc=(0, 0, .088), sub=3, seg=8)
    elif G['hat'] == 'bun':      # parted hair combed back into a heavy knot at the nape, tied with the owner's cloth, jasmine round it
        jet = mat('#120b09', 1); ball(.080, jet, hd, (-.016, 0, .036), (.98, .84, .95)); tube([(.062, 0, .060), (.030, 0, .104), (-.030, 0, .113)], .0045, mat('#b5301c', .8), hd, seg=6)
        for y in (1, -1):
            for q in (.3, .65, 1.): tube([(.066 - .006 * q, y * .014 * q, .064 - .012 * q), (.034, y * .062 * q, .098 - .058 * q), (-.030, y * .070 * q, .102 - .066 * q), (-.084, y * .022 * q, .022)], .0105, mat('#1d120e', 1), hd, seg=6)
        ball(.048, jet, hd, (-.098, 0, .000), (.92, 1.08, 1.0)); tube([(-.082 + .010 * math.cos(a), .046 * math.sin(a), .004 + .046 * math.cos(a)) for a in (2 * math.pi * i / 18 for i in range(18))], .011, team, hd, closed=True, seg=7)
        for i in range(14): a = 2 * math.pi * i / 14; ball(.0085, mat('#fffaf0', .8), hd, (-.104 + .008 * math.cos(a), .048 * math.sin(a), .004 + .046 * math.cos(a)), seg=6)
        ball(.010, gold, hd, (.066, 0, .046), (.55, 1, 1.2), seg=8); ball(.0045, red, hd, (.070, 0, .026), (.6, 1, 1), seg=6)
        for y in (1, -1): ball(.0145, gold, hd, (.002, y * .064, -.036), (.8, .6, 1.1), seg=8)
    elif G['hat'] == 'furcap':     # pointed felt cap with a broad band of fur
        fur = mat('#4a2c18', 1, noise=.5, scale=60); felt = mat('#efe2c4', .9)
        loft([(.040, .066, .056, -.006), (.075, .060, .051, -.008), (.110, .042, .036, -.010), (.145, .020, .018, -.014), (.168, .006, .006, -.018)], felt, hd, sub=4, seg=22)
        for k in range(4): a = R(45 + 90 * k); tube([(-.006 + .066 * math.cos(a), .056 * math.sin(a), .062), (-.009 + .052 * math.cos(a), .044 * math.sin(a), .100), (-.016, 0, .164)], .0045, mat('#a5281a', .8), hd, seg=5)
        for z, r in ((.036, .020), (.054, .017)): tube(ringpts(.074, .063, z, .012, n=24, cx=-.004), r, fur, hd, closed=True)
        ball(.012, team, hd, (-.018, 0, .172), seg=8); tail(.0, .045, .012)
    elif G['hat'] == 'band':     # headband with a jewel, and a hair knot bound with gold
        wrap(.044, .069, .057, .0125, .012, 0); wrap(.057, .068, .055, .0075, .006, .002, trim); ball(.060, hair, hd, (-.008, 0, .050), (1.10, .95, .95))
        for y in (-.028, 0, .028): tube([(.048, y, .080), (.010, y * 1.1, .108), (-.034, y * .4, .112)], .004, mat('#3d2a20', .5), hd, seg=5)     # combed strands
        ball(.031, hair, hd, (-.042, 0, .110), (1.05, 1, .95)); tube(ringpts(.022, .022, .094, .010, n=12, cx=-.038), .008, gold, hd, closed=True); ball(.007, red, hd, (-.012, 0, .110), seg=6); tail(.016, .085, .012); tail(-.012, .06, .010)
        ball(.011, gold, hd, (.071, 0, .055), (.6, 1, 1), seg=8); ball(.007, gem, hd, (.077, 0, .055), seg=6)
    elif G['hat'] in ('helmet', 'brim'):      # bronze: a tall cap with cheek pieces and horsehair, or the horseman's wide folded brim
        m = mat('#f4c456' if has('rich') else G.get('metal', '#cf923f'), .3, .55)
        loft([(.030, .076, .063, -.006), (.058, .073, .061, -.008), (.086, .058, .049, -.008), (.106, .034, .029, .000), (.118, .012, .012, .010)], m, hd, sub=4, seg=24)
        if G['hat'] == 'brim':
            n = 24; ring = [(-.010 + (.112 + .012 * math.cos(a)) * math.cos(a), .092 * math.sin(a), .026 - .020 * math.sin(a) ** 2 + .006 * math.cos(a)) for a in (2 * math.pi * i / n for i in range(n))]; inner = [(-.006 + .070 * math.cos(a), .058 * math.sin(a), .042) for a in (2 * math.pi * i / n for i in range(n))]
            mesh(ring + inner, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, hd); tube(ring, .0055, gold, hd, closed=True, seg=6); tube(ringpts(.074, .062, .050, n=20, cx=-.007), .010, team, hd, closed=True)
        else:
            tube(ringpts(.077, .064, .032, n=20, cx=-.006), .006, gold, hd, closed=True, seg=6); tube([(-.058, y * .052, .030 - .036 * (1 - abs(y))) for y in (-1, -.5, 0, .5, 1)], .018, m, hd)
            if has('spire'):      # drawn up to a point; mail hangs from the rim round neck and cheeks, the face stays open
                loft([(.076, .064, .053, -.008), (.106, .048, .041, -.008), (.136, .026, .023, -.006), (.162, .012, .011, -.004), (.200, .003, .003, -.004)], m, hd, sub=4, seg=22); ball(.012, gold, hd, (-.004, 0, .166), seg=8)
                for q in (.040, .054): tube(ringpts(.080 - (q - .036) * .3, .067 - (q - .036) * .3, q, .006, n=22, cx=-.006), .0105, team, hd, closed=True)
                v, f, c = [], [], []; na, nz = 60, 20; pat = rings('#a9b3b8', '#3d4650', 26, .016)
                for i in range(nz + 1):
                    t = i / nz
                    for k in range(na + 1): a = R(52 + 256 * k / na); g = 1 + .32 * t ** 1.5; v.append((-.008 + .076 * g * math.cos(a), .066 * g * math.sin(a), .030 - .135 * t)); c.append(C('#c98a3a') if i > nz - 2 else pat(k / na * .71, .135 * t))
                f = [(i * (na + 1) + k, i * (na + 1) + k + 1, (i + 1) * (na + 1) + k + 1, (i + 1) * (na + 1) + k) for i in range(nz) for k in range(na)]; mesh(v, f, mat('#ffffff', .45, .2, vcol=True), hd, cols=c); tail(.0, .07, .015)
            else:
              for y in (1, -1): loft([(.034, .022, .006, .030, y * .058), (-.010, .020, .006, .034, y * .055), (-.042, .009, .005, .044, y * .044)], m, hd, sub=3, seg=10)
        if has('knob'):      # wound with the owner's cloth, a gilded knob and a short tassel on top
            for q in (.036, .049): tube(ringpts(.079 - (q - .036) * .3, .066 - (q - .036) * .3, q, n=22, cx=-.006), .010, team, hd, closed=True)
            ball(.016, gold, hd, (.010, 0, .124), (1, 1, 1.4), seg=10); tube([(.010, 0, .138), (-.012, 0, .160), (-.045, 0, .150), (-.062, 0, .118)], [.007, .015, .017, .005], team, hd, seg=8)
        if has('crest'):      # a ridge of horsehair from brow to nape
            q = [(.066, 0, .088), (.040, 0, .118), (.004, 0, .134), (-.036, 0, .126), (-.074, 0, .096), (-.098, 0, .050), (-.104, 0, .004)]; tube(q, .009, gold, hd, seg=6)
            for k in range(26):
                t = k / 25 * 5.999; a, b = Vector(q[int(t)]), Vector(q[int(t) + 1]); p = a.lerp(b, t % 1); o = Vector((p.x + .010, 0, p.z - .030)).normalized(); rod(p, p + o * (.040 if k > 1 else .028), .010, team if k % 3 else teamd, hd, .006, seg=6)
        if has('plumes'):
            for y in (1, -1): tube([(.010, y * .062, .056), (-.002, y * .078, .108), (-.026, y * .086, .148), (-.058, y * .084, .160)], [.007, .013, .014, .005], mat('#fdf8ea', .7), hd, seg=8)
    else:
        ball(.056, teamd, hd, (-.008, 0, .060), (1.08, .93, .76))
        for q in ((.044, .070, .060, .0135, .014, .008), (.057, .068, .058, .0070, .006, -.004, trim), (.065, .060, .050, .0135, -.004, -.012), (.077, .049, .039, .0065, -.004, -.006, trim), (.083, .035, .027, .0130, -.002, .006), (.093, .012, .010, .009, 0, 0)): wrap(*q)
        if armoured or role == 'driver':
            ball(.024, team, hd, (.022, .046, .078), (1.05, .90, 1.0)); tube(ringpts(.018, .012, .066, .008, n=12, cx=.020, cy=.042), .006, trim, hd, closed=True); tail(.012, .07, .015)
            ball(.0135, gold, hd, (.069, 0, .070), (.55, 1, 1.15), seg=10); ball(.008, gem if role != 'elephant' else red, hd, (.076, 0, .070), (.7, 1, 1.1), seg=8)
        elif role in ('villager', 'mahout'): ball(.024, team, hd, (-.030, -.048, .062), (1.2, .85, .9)); ball(.018, team, hd, (-.066, .012, .064)); tail(.018, .095, .014)
        else: ball(.027, team, hd, (.012, .054, .066), (1.1, .9, 1)); tail(.030, .06, .014); tube(ringpts(.021, .012, .070, n=10, cx=.012, cy=.069), .0050, trim, hd, closed=True, seg=5)
        if has('plume'):     # a short feather plume set in the jewel
            for k, (dy, h, m) in enumerate(((-.012, .050, '#1b7f78'), (.012, .050, '#1b7f78'), (0, .068, '#2aa58c'))):
                loft([(0, .003, .003, .062), (h * .45, .005, .008, .060, dy * .6), (h * .8, .006, .0115, .050, dy), (h + .008, .003, .003, .040, dy * 1.2)], mat(m, .6), hd, loc=(0, 0, .078), sub=3, seg=8); ball(.006, gold, hd, (.056, dy, .078 + h * .80), (.6, 1, 1), seg=6)
    # arms
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = J['arm' + sd] = joint(sp, (-.004, s * (SHY - .018 * fem), SHZ))
        loft(slim([(.036, .016, .016, 0, -s * .008), (.024, .034, .032, 0, -s * .002), (-.008, .041, .037), (-.045, .040, .036, .001), (-.095, .034, .031, .004), (-.135, .033, .029, .004), (-.180, .027, .026, .001), (-.225, .025, .025)]), skin, sh, sub=4)
        if has('sleeve'): dyed([(.044, .022, .022), (.022, .039, .037), (-.02, .0455, .042), (-.080, .047, .043)], G['sleeve'], sh, n=6, amp=.05, dark=.45, seg=48)
        if has('guards'):   # shoulder guards: three lames, engraved, gold rims
            for k in range(3):
                z0 = .046 - k * .027; r0, r1 = .024 + k * .013, .050 + k * .0025; zz = weave('zig', 9, .030, '#c98a3a', '#7a4314')
                dyed([(z0, r0, r0 - .001, 0, 0), (z0 - .012, (r0 + r1) / 2 + .004, (r0 + r1) / 2 + .002, 0, s * .001), (z0 - .034, r1, r1 - .003, 0, s * .002)], zz, sh, n=1, amp=0, dark=0, seg=48, sub=2, material=mat('#ffffff', .35, .4, vcol=True))
                tube(ringpts(r1 + .001, r1 - .002, z0 - .034, n=20, cy=s * .002), .005, gold, sh, closed=True, seg=6)
        if not has('sleeve'):      # armlet with a stone, and a cord
            z = -.105 if has('guards') else -.085; tube(ringpts(.038, .035, z, n=16, cx=.003), .0075, gold, sh, closed=True, seg=6); ball(.011, gold, sh, (.034, s * .022, z), seg=8); ball(.007, red, sh, (.040, s * .026, z), seg=6); tube(ringpts(.036, .033, z - .018, n=14, cx=.004), .0045, mat(MAD, .8), sh, closed=True, seg=5)
        el = J['el' + sd] = joint(sh, (0, 0, -UARM))
        loft(slim([(.022, .020, .020), (.006, .0265, .0265), (-.030, .0315, .030, .003), (-.065, .0295, .0275, .003), (-.115, .021, .020), (-.150, .0165, .016), (-.175, .016, .016)]), skin, el, sub=4)
        if has('long'):      # a narrow sleeve down to the wrist
            dyed([(-.070, .042, .039, .003), (-.135, .037, .034, .004), (-.190, .0325, .031, .002), (-.222, .031, .030)], G['long'] if not callable(G['long']) else TEAM, sh, n=5, amp=.04, dark=.45, seg=40)
            dyed([(.024, .026, .026), (.0, .0325, .0325, .001), (-.045, .0345, .0330, .003), (-.100, .0275, .0265, .002), (-.158, .0225, .0215)], G['long'], el, n=5, amp=.04, dark=.45, seg=44)
        elif has('girdle'):      # bangles
            for k in range(6): tube(ringpts(.0205 + k * .0014, .0195 + k * .0014, -.150 + k * .0125, n=12), .0058, (gold, red, gold, mat('#fbf4e2', .5), gold, red)[k], el, closed=True, seg=5)
        elif role in ('villager', 'mahout', 'driver'):
            for k in range(3 if role != 'villager' else 1): tube(ringpts(.0205 + k * .001, .0195 + k * .001, -.140 + k * .013, n=12), .0050, (gold, red, gold)[k] if role != 'villager' else mat('#b8763a', .5, .3), el, closed=True, seg=5)
        else:      # bracers, laced and rimmed
            dyed([(-.076, .0325, .0305, .002), (-.115, .0285, .0270, .001), (-.150, .0240, .0230)], weave('loz', 5, .036, '#7a4420', '#32190c', '#d8923c'), el, n=1, amp=0, dark=0, seg=40)
            for z, r in ((-.076, .0325), (-.150, .0240)): tube(ringpts(r, r - .001, z, n=14, cx=.001), .0050, gold if armoured else tan, el, closed=True, seg=5)
        ha = J['hand' + sd] = joint(el, (0, 0, -FARM))
        loft([(.040, .016, .014), (.020, .023, .017), (-.004, .029, .020), (-.026, .028, .021), (-.042, .018, .016)], skin, ha, sub=3, seg=14)
        tube([(.014, -s * .012, .024), (.028, -s * .018, .006), (.026, -s * .014, -.014)], [.009, .010, .008], skin, ha, seg=6)
        for k in range(4): tube([(.020 - k * .013, s * .013, -.018), (.020 - k * .013, s * .004, -.043), (.020 - k * .013, -s * .012, -.040)], .0075, skin, ha, seg=6)
    # shield on the left forearm, facing outwards: round and bossed for the swordsman, long painted hide for the spearman
    if kind in ('swordsman', 'spearman') and (not crew or role in ('rajput', 'shivajirides')):
        sh = J['shield'] = joint(J['elL'], (.0, .038, -.105)); rnd_ = (kind == 'swordsman' or greek or role == 'cholaguard') and role != 'guardsman'; W, H = (.170, .170) if role == 'cholaguard' else (.265, .125) if role == 'guardsman' else (.140, .140) if greek else (.154, .154) if rnd_ else (.215, .112)       # x runs up the body when the arm is bent
        v, f, c = [(0, .045, 0)], [], [C(GLD)]; ns, nr = 72, 16
        def paint(q, k):
            a = k / ns
            if greek:      # a sun with sixteen rays on bronze, a rim in the team's colour
                if q > .84: return C(T)
                if q > .78: return C('#5a1d12')
                return C('#fff0b8') if q < .72 * (1 - 1.7 * abs((a * 16) % 1 - .5)) or q < .2 else C('#b9772f')
            if role == 'cholaguard':      # coiled cane, with a painted ring and a zigzag
                if q > .93: return C('#3a1a0e')
                if q > .52: return C(CRM) if abs((q - .72) / .13 - (2 * abs((a * 14) % 1 - .5) - .5) * 1.1) < .28 else C(T)
                return C(GLD) if q > .46 else C('#c08a4a') if (q * 9 + a) % 1 < .55 else C('#6a3a1c')
            if role == 'rajput':      # black hide, gilt rim, a ring in the owner's colour
                if q > .90: return C(GLD)
                if q > .50: return C(T)
                return C(GLD) if q > .44 or q < .34 * (1 - 1.6 * abs((a * 12) % 1 - .5)) else C('#241510')
            if rnd_:      # rays out of the boss, a dark ring, a border of points
                if q > .90: return C('#5a1d12')
                if q > .76: return C(CRM) if (q - .76) / .14 < 1 - abs((a * 16) % 1 - .5) * 2 else C(IND)
                if q > .70: return C(GLD)
                return C(TUR) if q < .60 * (1 - 2.6 * abs((a * 8) % 1 - .5)) else C(T)
            x, z = q * math.cos(2 * math.pi * a), q * math.sin(2 * math.pi * a)
            if role == 'guardsman':      # ox hide, narrow and nearly as tall as the man, with a painted field
                if q > .88: return C('#f0dcae') if (a * 30) % 1 < .5 else C('#3a1c10')
                if q > .80: return C(GLD)
                if abs(x) + abs(z) * .9 < .30: return C(GLD) if abs(x) + abs(z) * .9 > .22 else C(MAD)
                return C(T) if abs(x) < .56 else C('#6b4024') if math.sin(x * 21 + 3 * math.sin(z * 9)) + math.sin(z * 17) > .3 else C('#ecdcb8')
            if q > .87: return C('#e8d3a0') if (a * 24) % 1 < .5 else C('#4a2410')
            if abs(z) < .16: return C('#e8d3a0') if abs(z) > .09 else C('#4a2410')
            k_ = (abs(x) * 2.1 + abs(z) * .9) % 1; return C(TUR) if k_ < .20 and abs(x) > .2 else C(IND) if .20 <= k_ < .32 and abs(x) > .2 else C(T)
        for r in range(1, nr + 1):
            for k in range(ns): a, q = 2 * math.pi * k / ns, r / nr; v.append((W * q * math.cos(a), .045 * (1 - q * q), H * q * math.sin(a))); c.append(paint(q, k))
        for k in range(ns):
            f.append((0, 1 + (k + 1) % ns, 1 + k))
            for r in range(nr - 1): a, b = 1 + r * ns + k, 1 + r * ns + (k + 1) % ns; f.append((a, b, b + ns, a + ns))
        mesh(v, f, mat('#ffffff', .6, vcol=True), sh, cols=c); wk = weave('stripe', 14, .1, '#6b3c1c', '#4a2612', '#7d4a26'); mesh([(x, y - .012, z) for x, y, z in v], [q[::-1] for q in f], mat('#ffffff', .8, vcol=True), sh, cols=[C('#4a2612')] + [wk(k / ns, 0) for r in range(nr) for k in range(ns)])
        tube([(.10, .012, -.02), (.05, -.012, -.02), (0, .0, -.02)], .008, tan, sh, seg=6)
        tube([(W * math.cos(a), 0, H * math.sin(a)) for a in (2 * math.pi * i / 40 for i in range(40))], .012, gold if rnd_ else tan, sh, closed=True)
        if rnd_:
            ball(.034, gold, sh, (0, .042, 0), (1, .7, 1)); tube([(.040 * math.cos(a), .044, .040 * math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(20))], .006, bronze, sh, closed=True, seg=6); ball(.011, red, sh, (0, .066, 0), seg=8)
            for k in range(8): a = R(k * 45); ball(.012, gold, sh, (W * .69 * math.cos(a), .028, W * .69 * math.sin(a)), (1, .7, 1), seg=8)
        else:
            tube([(x * W, .052 - .045 * x * x, 0) for x in np.linspace(-.96, .96, 9)], .009, bronze, sh)
            for x in (-.55, 0, .55): ball(.020 if x else .027, gold, sh, (x * W, .048 - .045 * x * x, 0), (1.2, .7, 1), seg=10)
            for k in range(10): a = R(k * 36 + 18); ball(.008, gold, sh, (W * .80 * math.cos(a), .022, H * .80 * math.sin(a)), seg=6)
    def bind(g, a, b, r, cols, n):      # cord or painted rings along a shaft
        for k in range(n): x = a + (b - a) * k / n; rod((x, 0, 0), (x + (b - a) / n, 0, 0), r, mat(cols[k % len(cols)], .7), g, seg=8)
    def khanda(par):   # straight and broad, widening to a blunt end; a wide guard and a flat disc on the grip
        g = joint(par, (0, 0, -.018)); bind(g, -.050, .036, .0115, ('#5a1d12', GLD, '#5a1d12'), 7); rod((-.066, 0, 0), (-.052, 0, 0), .026, gold, g, seg=12); ball(.010, gold, g, (-.074, 0, 0), seg=6)
        box(.016, .024, .100, (.044, 0, 0), gold, g); loft([(.0, .030, .010), (.05, .018, .009), (.07, .004, .006)], gold, g, loc=(.046, 0, 0), rot=(0, 90, 0), sub=2, seg=8); v = []
        for x, w, t in ((.05, .022, .009), (.30, .024, .008), (.46, .030, .007), (.525, .031, .006), (.560, .010, .004)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
        mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(4) for i in range(4)] + [(16, 17, 18, 19)], steel, g, smooth=False); box(.40, .0190, .013, (.26, 0, 0), mat('#5d6c74', .4, .3), g); box(.036, .0200, .040, (.072, 0, 0), gold, g)
        return g
    def sword(par):   # straight broad blade with a dark fuller and gold inlay, points forward from the fist
        g = joint(par, (0, 0, -.018))
        bind(g, -.055, .036, .0115, ('#5a1d12', GLD, '#5a1d12'), 7); ball(.019, gold, g, (-.064, 0, 0)); ball(.009, red, g, (-.082, 0, 0), seg=6); box(.017, .022, .092, (.044, 0, 0), gold, g)
        for z in (-.046, .046): ball(.011, gold, g, (.046, 0, z), seg=8)
        w, t = .030, .008; L_ = .47
        v = [(.05, 0, w), (.05, t, 0), (.05, 0, -w), (.05, -t, 0), (L_ - .08, 0, w * 1.05), (L_ - .08, t, 0), (L_ - .08, 0, -w * 1.05), (L_ - .08, -t, 0), (L_, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False)
        box(.24, .0185, .009, (.18, 0, 0), mat('#76868c', .4, .3), g); box(.035, .0175, .036, (.070, 0, 0), gold, g)
        return g
    bamboo = mat('#dfa035', .6)
    def pole(g, a, b, r):   # bamboo with darker joints
        rod((a, 0, 0), (b, 0, 0), r, bamboo, g)
        for k in range(1, 8): x = a + (b - a) * k / 8; rod((x - .006, 0, 0), (x + .006, 0, 0), r * 1.35, mat('#8f5c18', .7), g)
    def spear(par):
        g = joint(par, (0, 0, -.018))
        if who == 'phalangite':     # the sarissa, two hands long and more
            rod((-.54, 0, 0), (1.42, 0, 0), .0125, mat('#a8743a', .7), g, seg=8); rod((-.61, 0, 0), (-.52, 0, 0), .006, bronze, g, .018); rod((.40, 0, 0), (.47, 0, 0), .019, bronze, g, seg=8); bind(g, -.07, .07, .0155, (LEA, '#a56a35'), 6); rod((1.36, 0, 0), (1.44, 0, 0), .018, bronze, g, .014)
            v = [(1.42, 0, .012), (1.42, .010, 0), (1.42, 0, -.012), (1.42, -.010, 0), (1.47, 0, .034), (1.47, .012, 0), (1.47, 0, -.034), (1.47, -.012, 0), (1.62, 0, 0)]
            mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False); return g
        if role == 'ghuridlancer':     # a long lance
            rod((-.62, 0, 0), (1.02, 0, 0), .0155, mat('#a8743a', .7), g, seg=8); rod((-.68, 0, 0), (-.60, 0, 0), .006, bronze, g, .018); bind(g, -.07, .07, .0180, (LEA, '#a56a35'), 6); bind(g, .55, 1.0, .0165, ('#7a2a18', '#e8d3a0'), 9); rod((.98, 0, 0), (1.04, 0, 0), .018, steel, g, .012)
            v = [(1.02, 0, .010), (1.02, .009, 0), (1.02, 0, -.010), (1.02, -.009, 0), (1.07, 0, .026), (1.07, .012, 0), (1.07, 0, -.026), (1.07, -.012, 0), (1.24, 0, 0)]
            mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False); v, c = [], []
            if not os.environ.get('PENNON'): return g      # the owner's order: nobody carries a flag
            for i in range(15):
                u = i / 14
                for j in range(9): w = j / 8 - .5; L = .26 * (1 - .40 * (1 - 2 * abs(w))); v.append((.90 + w * .15 * (1 - .25 * u) - .10 * u * u, .022 * math.sin(u * 7) * u, -.010 - L * u)); c.append(C(GLD) if abs(w) > .40 or u > .93 else C(T))
            mesh(v, [(i * 9 + j, i * 9 + j + 1, i * 9 + 10 + j, i * 9 + 9 + j) for i in range(14) for j in range(8)], mat('#ffffff', .9, vcol=True), g, cols=c); return g
        if role == 'cholaguard':     # taller than the man, with a broad leaf blade
            rod((-.66, 0, 0), (.70, 0, 0), .0155, mat('#8a5028', .7), g, seg=8); rod((-.72, 0, 0), (-.65, 0, 0), .006, bronze, g, .016); bind(g, -.06, .06, .0180, (LEA, '#c08a4a'), 6); bind(g, .52, .68, .0170, (GLD, MAD), 6); rod((.68, 0, 0), (.74, 0, 0), .020, gold, g, .014); v = []
            for x, w, t in ((.73, .010, .009), (.79, .040, .011), (.84, .044, .010), (.91, .028, .007), (1.0, .002, .001)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
            mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(4) for i in range(4)], steel, g, smooth=False); return g
        pole(g, -.60, .58, .0115); rod((-.63, 0, 0), (-.57, 0, 0), .010, bronze, g, .016); bind(g, -.05, .05, .0145, (LEA, '#a56a35'), 6)
        bind(g, .47, .56, .0155, (MAD, GLD), 6); rod((.56, 0, 0), (.61, 0, 0), .020, gold, g, .015)
        for k in range(9): a = k * 40; rod((.555, .014 * math.cos(R(a)), .014 * math.sin(R(a))), (.475 - .012 * (k % 2), .040 * math.cos(R(a)), .040 * math.sin(R(a))), .0085, team if k % 3 else trim, g, .005, seg=5)      # tassel
        v = [(.60, 0, .012), (.60, .010, 0), (.60, 0, -.012), (.60, -.010, 0), (.650, 0, .036), (.650, .013, 0), (.650, 0, -.036), (.650, -.013, 0), (.79, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False); rod((.61, 0, 0), (.76, 0, 0), .0135, mat('#8d9ba0', .4, .3), g, .003, seg=4)
        return g
    def haft(par, a=-.16, b=.36):
        g = joint(par, (0, 0, -.018)); rod((a, 0, 0), (b, 0, 0), .0125, mat('#8a5a30', .8), g); bind(g, -.05, .04, .0145, ('#5b371d', '#a56a35'), 6); return g
    def axe(par):
        g = haft(par); v = [(x, y, z) for y in (-.010, .010) for x, z in ((.290, .03), (.345, .03), (.345, -.03), (.375, -.100), (.262, -.100), (.290, -.03))]
        mesh(v, [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], mat('#a9b6b4', .4, .3), g, smooth=False); box(.106, .023, .018, (.319, 0, -.092), mat('#f2f7ee', .3, .2), g); bind(g, .28, .355, .018, ('#5b371d', '#c08a4a'), 4); return g
    def pick(par):
        g = haft(par); tube([(.29, 0, -.15), (.33, 0, -.075), (.345, 0, 0), (.33, 0, .075), (.29, 0, .15)], [.006, .016, .021, .016, .006], steel, g); bind(g, .29, .335, .020, ('#5b371d', '#c08a4a'), 3); return g
    def hammer(par):
        g = haft(par, -.06, .26); box(.070, .065, .135, (.235, 0, 0), mat('#b07e48', .8), g)
        for z in (-.050, .050): box(.076, .071, .016, (.235, 0, z), mat('#5b371d', .7), g)
        return g
    J['strings'] = []
    def bow(par, held=True):      # painted limbs, wrapped grip, horn tips; the horsemen of Age 3 have the short one of horn and sinew, its ends bent forward
        horn_ = role in RIDERS3; BL, BZ = (.43, .100) if horn_ else (.54, .126); g = joint(par, (0, 0, -.018)); xs = [k / 24 for k in range(-24, 25)]; q = [Vector((x * BL, 0, (.150 * math.sin(math.pi * min(1, abs(x) * .77)) ** 1.3 if horn_ else .13 * abs(x) ** 1.8) - .004)) for x in xs]
        cols = {0: '#8c2b18', 1: '#8c2b18', 2: GLD, 3: '#8c2b18'}
        v, f, c = [], [], []
        for i, (x, p) in enumerate(zip(xs, q)):
            d = (q[min(i + 1, 48)] - q[max(i - 1, 0)]).normalized(); m = Vector((-d.z, 0, d.x)); r = (.0200 if horn_ else .0165) - .008 * abs(x); k = int(abs(x) * 24)
            c += [C('#2a160c') if k > 22 else C(GLD) if k in (4, 9, 10, 15, 20) else C('#8c2b18') if k in (5, 8, 16, 19) else C(GRN) if 5 < k < 8 or 16 < k < 19 else C('#dfa035')] * 8
            v += [p + m * r * math.cos(R(45 * j)) + Vector((0, 1, 0)) * r * math.sin(R(45 * j)) for j in range(8)]
        for i in range(48): f += [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for j in range(8)]
        mesh(v, f, mat('#ffffff', .5, vcol=True), g, cols=c); bind(g, -.055, .055, .0205, (LEA, TUR, LEA), 7)
        cord = mat('#f3ead2', .9)
        for q, z in enumerate((BZ, .24, NOCK) if held else (BZ,)):
            o = [rod((e * BL, 0, BZ), (0, 0, z), .0055, cord, g, seg=5) for e in (-1, 1)]
            if q:
                o += [rod((0, 0, z), (0, 0, z - .46), .0065, tan, g, seg=6), rod((0, 0, z - .46), (0, 0, z - .51), .013, steel, g, .001, seg=6),
                      rod((0, 0, z - .01), (0, 0, z - .045), .012, mat('#f6efdc', .9), g, seg=5), rod((0, 0, z - .045), (0, 0, z - .08), .012, red, g, seg=5)]
            if held: J['strings'].append(o)
        return g
    make = gunpowder.ARMS.get(role) or {'swordsman': {'sword': khanda if role == 'rajput' else sword}, 'spearman': {'spear': spear}, 'archer': {'bow': bow}, 'villager': {'axe': axe, 'pick': pick, 'hammer': hammer}}[kind]
    J['items'] = {n: fn(J['handL' if n == 'bow' else 'handR']) for n, fn in make.items()}
    J['loose'] = joint() if kind == 'villager' else bow(None, False) if kind == 'archer' else list(make.values())[0](None)
    if kind == 'archer' and not crew:      # the next arrow, on its way from the quiver to the string
        g = J['arrow'] = joint(J['handR'], (.012, 0, -.030)); rod((-.10, 0, 0), (.36, 0, 0), .0065, tan, g, seg=6); rod((.36, 0, 0), (.41, 0, 0), .013, steel, g, .001, seg=6); rod((-.09, 0, 0), (-.055, 0, 0), .012, mat('#f6efdc', .9), g, seg=5); rod((-.055, 0, 0), (-.02, 0, 0), .012, red, g, seg=5)
    if kind == 'villager' and not crew: import moves_villager; moves_villager.tools(J)
    # legs: draped thigh, knee, calf, a foot of real length
    for s, sd in ((1, 'L'), (-1, 'R')):
        hp = J['hip' + sd] = joint(pel, (0, s * .054, -.03)); sk_ = has('shins')
        rags.append(dyed([(.055, .056, .056), (.01, .070, .068), (-.06, .080, .074, .001), (-.14, .080, .074, .001), (-hem + .02, .076, .070, .002), (-hem, .076, .070, .002)] if sk_ == 'drape' else [(.055, .050, .050), (.01, .060, .056), (-.06, .068, .061, .001), (-.14, .065, .059, .001), (-hem + .02, .057, .055, .002), (-hem, .059, .057, .002)], dh, hp, n=8, amp=.07, dark=.58, start=.25))
        loft([(-.12, .056, .052), (-.18, .050, .046, .001), (-.24, .040, .038, .002), (-.27, .037, .035, .003), (-.300, .034, .033, .001)], skin, hp, sub=3)
        ball(.021, skin, J.setdefault('kn' + sd, joint(hp, (0, 0, -THIGH))), (.020, 0, .002), (.8, 1, 1.1), seg=10); kn = J['kn' + sd]
        loft([(.026, .030, .030), (.006, .0355, .034, .001), (-.025, .034, .032, .000), (-.070, .042, .037, -.009), (-.110, .038, .034, -.009), (-.165, .026, .025, -.004), (-.215, .0195, .019, -.001), (-.245, .0195, .019), (-.268, .022, .021)], skin, kn, sub=4)
        sk = has('shins')
        if sk == 'boot':      # trousers at the knee, a soft boot below it
            a, b, c_ = G['boot']; dyed([(.035, .044, .043), (.0, .046, .044, .001), (-.050, .042, .040, -.002)], c_, kn, n=6, amp=.05, dark=.45, seg=30)
            dyed([(-.034, .046, .042, -.003), (-.072, .048, .043, -.009), (-.115, .043, .039, -.009), (-.165, .032, .030, -.004), (-.215, .027, .026, -.001), (-.262, .030, .028)], a, kn, n=4, amp=.03, dark=.40, seg=30); tube(ringpts(.047, .043, -.036, n=16, cx=-.003), .0065, mat(b, .4, .3), kn, closed=True, seg=6)
        if sk == 'drape': rags.append(dyed([(.050, .070, .066), (.0, .076, .070, .001), (-.060, .078, .073, -.003), (-.120, .081, .076, -.005), (-.185, .084, .079, -.004)], G['drape'], kn, n=8, amp=.08, dark=.55, seg=40, start=.25))
        if sk == 'greave':      # bronze, engraved, strapped behind
            zz = weave('zig', 4, .052, '#d39a48', '#8a4f1c'); dyed([(-.022, .040, .038, .001), (-.070, .047, .042, -.008), (-.110, .043, .039, -.008), (-.165, .031, .030, -.003), (-.208, .0255, .025, -.001)], zz, kn, n=1, amp=0, dark=0, seg=44, material=mat('#ffffff', .35, .4, vcol=True))
            for z, r, x in ((-.022, .040, .001), (-.120, .043, -.007), (-.208, .0255, -.001)): tube(ringpts(r, r - .002, z, n=18, cx=x), .0055, gold if z != -.120 else leather, kn, closed=True, seg=6)
        elif sk == 'wrap':
            a, b = G['wrap']; pat = lambda u, d: C(b) if (d / .040 + u) % 1 < .36 else C(a) * (1.1 - .5 * ((d / .040 + u) % 1)); dyed([(-.045, .043, .038, -.004), (-.075, .046, .041, -.009), (-.115, .042, .038, -.009), (-.165, .030, .029, -.004), (-.220, .0235, .023, -.001)], pat, kn, n=1, amp=0, dark=0, seg=44)
            tube(ringpts(.043, .039, -.050, n=16, cx=-.004), .006, mat(MAD, .8), kn, closed=True, seg=5); rod((.036, s * .02, -.050), (.040, s * .026, -.085), .006, mat(MAD, .8), kn, seg=5)
        an = J['an' + sd] = joint(kn, (0, 0, -SHIN)); tq = joint(an); tq.rotation_euler = (0, 0, R(s * 5)); tq.scale = (.93, .95, 1)
        sweep([(-.046, -.030, .012, .011), (-.036, -.026, .022, .020), (-.008, -.014, .023, .029), (.030, -.020, .026, .022), (.072, -.031, .032, .014), (.104, -.036, .032, .0095), (.128, -.038, .024, .007), (.136, -.039, .012, .004)], foot, tq, sub=3, seg=14)
        if sk == 'boot': tube(ringpts(.031, .028, -.236, n=14), .0055, mat(G['boot'][1], .4, .3), kn, closed=True, seg=6)
        if has('barefoot') or sk == 'boot':
            if sk in ('anklet', 'drape'): tube(ringpts(.025, .024, .004, n=14), .008, gold, tq, closed=True, seg=6); tube(ringpts(.026, .025, .018, n=14), .006, gold, tq, closed=True, seg=6)
            continue
        sweep([(-.050, -.047, .014, .006), (-.036, -.047, .025, .008), (.030, -.047, .029, .008), (.090, -.047, .037, .008), (.130, -.047, .028, .008), (.144, -.047, .014, .006)], leather, tq, sub=2, seg=10)
        tube([(.070, y * .034, -.044 + .032 * (1 - y * y)) for y in (-1, -.5, 0, .5, 1)], .0065, leather, tq, seg=6); tube([(.070, 0, -.014), (.104, 0, -.030)], .0055, leather, tq, seg=6)
        tube([(-.030, y * .024, -.030 + .026 * (1 - y * y)) if abs(y) < 1 else (.0, y * .027, -.040) for y in (-1, -.5, 0, .5, 1)], .005, leather, tq, seg=5); ball(.007, gold, tq, (.070, 0, -.008), seg=6)
        if sk: tube(ringpts(.025, .024, .004, n=14), .007, gold, tq, closed=True, seg=6)
        if sk == 'anklet': beads([(.027 * math.cos(R(q)), .026 * math.sin(R(q)), -.008) for q in range(0, 361, 45)], .006, (GLD, MAD), tq, .013)
    gunpowder.dress(J, role, sp, pel, hd); bones(J)
    root.scale = (SCALE * (.95 if has('girdle') else 1),) * 3
    J['loose'].scale = (SCALE,) * 3
    J['meshes'] = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    J['co'] = {}
    for o in J['meshes']:
        a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a)
        J['co'][o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
    def under(o, anc):
        while o:
            if o == anc: return True
            o = o.parent
    J['skipz'] = {o.name for o in J['meshes'] if under(o, J['loose']) or any(under(o, g) for g in J['items'].values())}
    J['rags'] = {o.name for o in rags} | {o.name for o in J['meshes'] if o.data.materials[0] == team and under(o, pel) and not under(o, sp)}
    J['pool'] = pool(); J['kind'] = kind
    return J


def bones(J):
    """The skeleton that a fallen body decays to, hung on the same joints as the flesh. Thick, so it reads at this size."""
    before = set(bpy.data.objects)
    bone = mat('#f1e6c8', .8); dark = mat('#2a1d12', 1)
    pel, sp, hd = J['pel'], J['spine'], J['head']
    for y in (1, -1):
        ball(.046, bone, pel, (-.01, y * .046, .0), (.55, 1, 1.0), (y * 25, 0, 0), seg=12)
    tube([(-.040, 0, -.05), (-.040, 0, .10), (-.045, 0, .20), (-.022, 0, .36)], .018, bone, sp)
    for k in range(6):   # ribs, open at the front
        z = .238 - k * .034; rx, ry = .064 + .005 * k - .0022 * k * k, .084 + .009 * k - .0030 * k * k
        for y in (1, -1):
            tube([(-.040 + rx * (1 - math.cos(a)), y * ry * math.sin(a), z - .010 * a) for a in (R(q) for q in (0, 30, 60, 90, 120, 148))], .0095, bone, sp)
    loft([(.03, .044, .066), (.14, .054, .078), (.23, .038, .058)], dark, sp, sub=2)     # the hollow behind the ribs
    rod((.075, 0, .230), (.082, 0, .085), .012, bone, sp)
    for y in (1, -1): rod((.05, y * .018, .245), (-.005, y * SHY, .240), .011, bone, sp)
    ball(.057, bone, hd, (-.004, 0, .040), (1.15, .95, 1.0)); box(.052, .054, .046, (.032, 0, -.018), bone, hd); box(.044, .048, .018, (.032, 0, -.054), bone, hd)
    box(.012, .042, .007, (.056, 0, -.042), dark, hd)
    for y in (1, -1): ball(.017, dark, hd, (.052, y * .023, .018), (.7, 1, 1), seg=10)
    ball(.008, dark, hd, (.060, 0, -.006), seg=8)
    def long(par, z, r):
        rod((0, 0, 0), (0, 0, z), r, bone, par); ball(r * 1.7, bone, par, (0, 0, 0), seg=10); ball(r * 1.6, bone, par, (0, 0, z), seg=10)
    for sd in 'LR':
        long(J['arm' + sd], -UARM + .012, .0125); long(J['el' + sd], -FARM + .045, .0110)
        for k in (-1, 0, 1): rod((0, 0, .035), (.012, k * .018, -.045), .0065, bone, J['hand' + sd])
        long(J['hip' + sd], -THIGH + .012, .0155); long(J['kn' + sd], -SHIN + .012, .0135)
        for k in (-1, 0, 1): rod((-.02, k * .006, -.020), (.115, k * .022, -.042), .0080, bone, J['an' + sd])
    J['bones'] = {o.name for o in bpy.data.objects if o not in before}


def pool():
    red = mat('#860c08', 1); next(x for x in red.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0      # no shine: lying flat, it would mirror the back light
    n = 40; v = [(0, 0, 0)]
    for k in range(n):
        a = 2 * math.pi * k / n; r = 1 + .16 * math.sin(a * 3 + 1) + .10 * math.sin(a * 5 + 2) + .08 * math.sin(a * 8)
        v.append((r * math.cos(a), r * math.sin(a), 0))
    o = mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], red, smooth=False)
    for x, y, r in ((1.35, .3, .13), (-1.2, .75, .10), (.4, -1.35, .12), (1.15, -.8, .08), (-.9, -1.05, .07)):   # drops round the edge
        ball(r, red, o, (x, y, 0), (1, 1, .01), seg=10)
    return o


# A pose: body lean/turn plus joint angles in degrees. Arms: (swing forward, away from body, turn across body).
# foot=1 plants the feet instead: gL/gR are ankle positions (ahead, left, lift), tL/tR toes-out, fL/fR heel raised (+) or toes raised (-).
# sl: how far the right hand has slid up the handle of a villager's tool, ed: which way its edge faces.
# sf: which way the shield on the left forearm faces (0,0,0: as strapped), su: where its upper end points (0,0,0: along the forearm). lh: how far along a two-handed thing the left hand holds it (ikL). vQ: where the elbow points while the right hand is on the bow string (ikR). lw: a dropped weapon on its way down: how far from its resting place, and tumble in degrees. aa: an arrow in the right hand, pointing this way.
# armR/armL=1 put the fist on a point oR/oL (ahead, left, height) with the elbow towards vR/vL. pr/py tip and turn the pelvis.
BASE = dict(pitch=0, roll=0, yaw=0, x=0, y=0, dz=0, sp=4, sy=0, sr=0, pr=0, py=0, head=0, hy=0, hr=0, aR=(14, 20, -30), eR=62, wR=-14, aL=(18, 14, -34), eL=74, wL=0, draw=0, ikR=0, ikL=0, ax=(0, 0, 0), tw=(0, 0, 0, 0),
            hL=(4, 5), hR=(-4, 5), kL=4, kR=6, loose=0, foot=0, gL=(.02, .07, 0), gR=(-.02, -.07, 0), tL=6, tR=6, fL=0, fR=0,
            sf=(0, 0, 0), su=(0, 0, 0), sl=0, ed=(0, 0, 0), lh=LHOLD, lw=(0, 0, 0, 0), vQ=(-1, -.8, .35), aa=(0, 0, 0), armR=0, armL=0, oR=(.2, -.2, .8), oL=(.2, .1, .8), vR=(-.5, -.5, -1), vL=(-.2, .5, -1))


def P(**k):
    d = dict(BASE); d.update(k); return d


STAND = dict(foot=1, y=-.022, pr=-4, sr=5, py=6, sy=-8, sp=3, dz=.001, gR=(-.030, -.066, 0), gL=(.060, .078, 0), tR=10, tL=22, head=0, hy=4, hr=2)     # weight on the right leg, left knee eased


def step(q):
    """One foot through a stride, q 0..1 from heel strike: (ahead, lift, heel angle)."""
    S, st = .185, .60
    if q < st:
        x = S - 2 * S * q / st; f = -16 * max(0, 1 - q / .10) + 30 * max(0, (q - .40) / (st - .40)) ** 1.4; return x, 0, f
    u = (q - st) / (1 - st); e = u * u * (3 - 2 * u)
    return -S + 2 * S * e, .060 * math.sin(math.pi * u) ** 1.2 * (1 - .3 * u), 30 + (52 * u if u < .3 else 15.6 - (u - .3) / .7 * 61.6)


def walk(n):
    out = []
    for i in range(n):
        q = i / n; s, c = math.cos(2 * math.pi * q), math.sin(2 * math.pi * q)     # s: +1 as the left heel strikes
        (lx, lz, lf), (rx, rz, rf) = step(q), step((q + .5) % 1)
        w = math.sin(2 * math.pi * (q - .05))                                      # weight: over the left foot first
        out.append(P(foot=1, sp=6, dz=.003, y=.016 * w, pr=3 * w, sr=-3 * w, py=-7 * s, sy=14 * s, hy=-6 * s, head=-3, gL=(lx, .048, lz), fL=lf, gR=(rx, -.048, rz), fR=rf, tL=5, tR=5,
                     aR=(8 + 22 * s, 12, -14), eR=30 + 10 * s, aL=(6 - 22 * s, 12, -14), eL=30 - 10 * s))
    return out


_G = dict(foot=1, armR=1, armL=1)
_U = dict(vL=(-.1, .5, -1), vR=(-.4, -.7, -.7))
ATTACK = [(0, P(**_G, **_U, sp=6, sy=-10, hy=8, dz=.03, gL=(.13, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=34, oR=(.17, -.22, .78), ax=(.60, -.10, .85), oL=(.17, -.03, .80))),
          (.28, P(**_G, **_U, sp=-5, sy=-36, hy=28, head=4, x=-.05, dz=.05, gL=(.16, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=40, fL=-4, oR=(-.08, -.25, 1.14), ax=(-.45, -.20, .88), oL=(.21, .00, .86))),
          (.42, P(**_G, **_U, sp=-9, sy=-42, hy=32, head=6, x=-.06, dz=.05, gL=(.20, .07, .03), gR=(-.13, -.08, 0), tL=4, tR=40, fL=-10, oR=(-.09, -.23, 1.22), ax=(-.72, -.18, .66), oL=(.23, .02, .88))),
          (.60, P(**_G, **_U, sp=17, sy=26, hy=-18, head=-8, x=.09, dz=.09, gL=(.30, .07, 0), gR=(-.13, -.08, 0), tL=2, tR=36, fR=22, oR=(.44, -.07, .88), ax=(.96, .05, .22), oL=(.06, .20, .74))),
          (.74, P(**_G, **_U, sp=24, sy=36, hy=-24, head=-12, x=.11, dz=.11, gL=(.30, .07, 0), gR=(-.13, -.08, 0), tL=2, tR=36, fR=30, oR=(.40, .03, .66), ax=(.84, .22, -.46), oL=(.02, .24, .72))),
          (1, P(**_G, **_U, sp=9, sy=4, hy=-2, x=.03, dz=.05, gL=(.18, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=34, fR=6, oR=(.26, -.17, .74), ax=(.80, -.05, .55), oL=(.15, .04, .78)))]

# tw turns each limb (right arm, left arm, right leg, left leg) about its own length, so that bent knees and elbows lie on the ground instead of pointing at the sky.
DIE = [(0, P(sp=6)),
       (.16, P(sp=-22, pitch=-6, sy=14, head=-22, aR=(50, 60, 0), eR=40, aL=(30, 58, 0), eL=40, hL=(16, 8), kL=20, hR=(-12, 8), kR=30)),
       (.36, P(sp=-14, pitch=-16, sy=18, roll=6, head=-26, aR=(70, 72, 0), eR=36, wR=30, aL=(44, 60, 0), eL=34, hL=(52, 12), kL=82, hR=(34, 14), kR=94, tw=(0, -10, 5, 10))),
       (.58, P(sp=-4, pitch=-58, sy=10, roll=6, x=.22, head=-10, aR=(50, 96, 0), eR=34, aL=(36, 54, 0), eL=32, hL=(40, 16), kL=72, hR=(22, 12), kR=46, tw=(40, -50, 25, 45), loose=1)),
       (.78, P(sp=1, pitch=-90, sy=0, roll=0, x=.42, head=-6, aR=(4, 116, -3), eR=40, aL=(3, 46, 3), eL=30, hL=(7, 20), kL=58, hR=(2, 10), kR=12, tw=(80, -80, 45, 80), loose=1)),
       (1, P(sp=0, pitch=-90, sy=0, roll=0, x=.46, head=2, hy=34, aR=(0, 122, -9), eR=46, aL=(-4, 40, 5), eL=34, hL=(-2, 24), kL=62, hR=(-2, 9), kR=10, tw=(90, -90, 50, 88), loose=1))]


def at(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); mix = lambda p, q: p + (q - p) * u
            return {k: tuple(map(mix, a[k], b[k])) if isinstance(a[k], tuple) else mix(a[k], b[k]) for k in a}
    return keys[-1][1]


SPEAR_UP, BOW_UP = (.06, -.05, 1), (.03, .05, 1)     # which way a carried spear or bow points (ahead, left, up)
SHIELD = dict(aL=(20, 12, -30), eL=72)


def spear_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armR=1, oR=(.19 + .05 * s, -.20, .76), vR=(-.6, -.5, -1), sy=p['sy'] * .5, **SHIELD); p['ax'] = (.16, -.06, 1); out.append(p)
    return out


def sword_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armR=1, oR=(.13 + .10 * s, -.235, .68 + .03 * s), vR=(-.8, -.4, -.8), ax=(.62, -.22, .75 + .1 * s), **SHIELD); out.append(p)
    return out


def bow_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armL=1, oL=(.12 - .07 * s, .215, .66), vL=(-.8, .5, -.8)); p['ax'] = (.30, .06, .95); out.append(p)
    return out


def thrust(t, up, o, **k):
    return t, P(foot=1, armR=1, ax=up, oR=o, gR=(-.15, -.08, 0), tL=4, tR=38, **k)


_S = dict(aL=(30, 14, -26), eL=78)
SPEAR_ATTACK = [thrust(0, (.75, -.06, .60), (.14, -.21, .76), sp=6, sy=-14, hy=10, dz=.03, gL=(.14, .07, 0), vR=(-1, -.5, -.6), **_S),
                thrust(.30, (1, .06, .02), (-.16, -.25, .74), sp=2, sy=-44, hy=36, x=-.05, dz=.06, gL=(.18, .07, 0), fL=-5, vR=(-.7, -1, -.6), **_S),
                thrust(.42, (1, .06, -.01), (-.20, -.26, .75), sp=0, sy=-50, hy=42, x=-.07, dz=.06, gL=(.22, .07, .03), fL=-10, vR=(-.7, -1, -.6), **_S),
                thrust(.62, (1, .03, -.06), (.50, -.09, .81), sp=18, sy=34, hy=-24, head=-8, x=.10, dz=.10, gL=(.34, .07, 0), fR=24, vR=(-.3, -.8, -.6), **_S),
                thrust(.76, (1, .03, -.08), (.49, -.09, .79), sp=19, sy=34, hy=-24, head=-8, x=.11, dz=.105, gL=(.34, .07, 0), fR=26, vR=(-.3, -.8, -.6), **_S),
                thrust(1, (.85, -.02, .42), (.20, -.20, .78), sp=8, sy=-4, hy=2, x=.02, dz=.05, gL=(.20, .07, 0), vR=(-1, -.5, -.6), **_S)]

_B = dict(foot=1, armL=1, armR=1, gL=(.14, .05, 0), gR=(-.14, -.05, 0), tL=14, tR=72, py=-30, vL=(-.1, .5, -1), vR=(-1, -.8, .35), dz=.018)
ARCHER_ATTACK = [(0, P(**_B, sp=3, sy=-14, hy=30, ax=(.12, .06, 1), oL=(.26, .10, .74), oR=(.12, -.14, .72))),
                 (.20, P(**_B, sp=2, sy=-38, hy=58, ax=(.06, .10, 1), oL=(.42, .03, .90), oR=(.10, -.08, .86), draw=.5, ikR=1)),
                 (.52, P(**_B, sp=-3, sy=-48, hy=70, ax=(0, .10, 1), oL=(.52, -.02, .965), oR=(.05, -.05, .96), draw=1, ikR=1)),
                 (.60, P(**_B, sp=-3, sy=-48, hy=70, ax=(0, .10, 1), oL=(.52, -.02, .965), oR=(.05, -.05, .96), draw=1, ikR=1)),
                 (.64, P(**_B, sp=-3, sy=-50, hy=72, ax=(.10, .10, 1), oL=(.52, -.02, .955), oR=(-.05, -.13, .97))),
                 (.80, P(**_B, sp=0, sy=-40, hy=60, ax=(.14, .10, 1), oL=(.46, .02, .90), oR=(-.02, -.17, .90))),
                 (1, P(**_B, sp=3, sy=-16, hy=32, ax=(.12, .06, 1), oL=(.28, .10, .76), oR=(.12, -.14, .74)))]

_L = dict(foot=1, armR=1, ikL=1, gR=(-.12, -.09, 0), tL=8, tR=32, vR=(-.4, -.8, -.6), vL=(.5, .6, -1))
CHOP = [(0, P(**_L, sp=12, sy=-4, dz=.05, gL=(.15, .08, 0), oR=(.27, -.08, .76), ax=(.80, .02, .55))),
        (.36, P(**_L, sp=-5, sy=-32, hy=24, x=-.04, dz=.04, gL=(.15, .08, 0), oR=(.06, -.19, 1.09), ax=(-.36, -.30, .90))),
        (.50, P(**_L, sp=-8, sy=-36, hy=28, x=-.05, dz=.04, gL=(.15, .08, 0), fL=-4, oR=(.05, -.18, 1.15), ax=(-.55, -.34, .78))),
        (.66, P(**_L, sp=30, sy=14, hy=-8, head=-10, x=.03, dz=.13, gL=(.15, .08, 0), fR=14, oR=(.40, -.03, .54), ax=(.90, .06, -.30))),
        (.80, P(**_L, sp=31, sy=14, hy=-8, head=-10, x=.03, dz=.13, gL=(.15, .08, 0), fR=14, oR=(.39, -.03, .51), ax=(.90, .06, -.32))),
        (1, P(**_L, sp=14, sy=-2, dz=.06, gL=(.15, .08, 0), oR=(.28, -.08, .74), ax=(.84, .02, .48)))]
_F = dict(foot=1, armR=1, armL=1, x=-.10, dz=.36, gL=(.09, .10, 0), gR=(-.10, -.09, 0), tL=16, tR=22, fR=38, head=-14, vR=(-.3, -1, .1), vL=(-.3, 1, .1))
FORAGE = [(0, P(**_F, sp=46, sy=12, oR=(.44, -.03, .10), oL=(.24, .10, .34))),
          (.5, P(**_F, sp=38, sy=-12, oR=(.20, -.08, .38), oL=(.44, .06, .10))),
          (1, P(**_F, sp=46, sy=12, oR=(.44, -.03, .10), oL=(.24, .10, .34)))]
_H = dict(foot=1, armR=1, armL=1, gL=(.20, .09, 0), gR=(-.16, -.08, 0), tL=10, tR=24, fR=26, vR=(-.7, -.8, -.4), vL=(-.3, .8, -.6))      # left hand steadies the work
BUILD = [(0, P(**_H, sp=20, dz=.16, sy=-4, oR=(.26, -.16, .72), ax=(.75, .10, .60), oL=(.38, .10, .50))),
         (.45, P(**_H, sp=10, dz=.13, sy=-24, hy=16, oR=(.08, -.24, .98), ax=(-.40, -.10, .90), oL=(.36, .11, .52))),
         (.62, P(**_H, sp=27, dz=.17, sy=12, hy=-6, oR=(.40, -.06, .60), ax=(.93, .12, -.24), oL=(.38, .12, .47))),
         (1, P(**_H, sp=20, dz=.16, sy=-4, oR=(.26, -.16, .72), ax=(.75, .10, .60), oL=(.38, .10, .50)))]


NW, NA, ND, NR = 8, 8, 8, 5
# unit: animations in sheet order as (name, frames, item in hand, key poses)
SETS = {
    'swordsman': [('idle', 1, 'sword', None), ('walk', NW, 'sword', None), ('attack', NA, 'sword', ATTACK)],
    'spearman': [('idle', 1, 'spear', None), ('walk', NW, 'spear', None), ('attack', NA, 'spear', SPEAR_ATTACK)],
    'archer': [('idle', 1, 'bow', None), ('walk', NW, 'bow', None), ('attack', NA, 'bow', ARCHER_ATTACK)],
    'villager': [('idle', 1, '', None), ('walk', NW, '', None), ('attack', NA, 'axe', CHOP), ('mine', NA, 'pick', CHOP), ('forage', 6, '', FORAGE), ('build', 6, 'hammer', BUILD)],
}
for _k, _n in (('horseman', NW), ('chariot', NW), ('elephant', NW)): SETS[_k] = [('idle', 1, '', None), ('walk', _n, '', None), ('attack', NA, '', None)]
for _k, _b in KIN.items(): SETS[_k] = list(SETS[_b])
for _k in SETS: SETS[_k] += [('die', ND, None, DIE), ('rot', NR, None, None)]
for _k in SETS: SETS[_k] = [(n, c, it if it is not None else SETS[_k][0][2], q) for n, c, it, q in SETS[_k]]


TIMES = {}      # unit: length in seconds of an animation that differs from the game's usual one, as {'attack': .8, 'guard': 1.2}
TWIN = {}       # unit: {frame: an earlier frame with the very same picture}; it is rendered and stored once, so holds and back-and-forth loops cost nothing


def frames_of(kind): return [(n, i, c, it, q) for n, c, it, q in SETS[kind] for i in range(c)]


def frame_pose(kind, anim, i, n, keys):
    if callable(keys): return keys(i, n)      # movements of the unit's own, see moves_*.py
    kind = KIN.get(kind, kind)
    if anim == 'idle':
        if kind == 'spearman': return P(**STAND, armR=1, oR=(.13, -.235, .655), vR=(-.5, -.5, -1), ax=SPEAR_UP, **SHIELD)
        if kind == 'archer': return P(**STAND, armL=1, oL=(.10, .225, .575), vL=(-.7, .5, -.6), aR=(4, 10, -12), eR=22, ax=BOW_UP)
        if kind == 'villager': return P(**STAND, aR=(2, 9, -12), eR=16, aL=(6, 11, -14), eL=24)
        return P(**STAND, armR=1, oR=(.15, -.235, .635), vR=(-.7, -.5, -.8), ax=(.60, -.26, .78), **SHIELD)
    if anim == 'walk':
        return {'spearman': spear_walk, 'archer': bow_walk, 'swordsman': sword_walk}.get(kind, lambda: walk(NW))()[i]
    if anim == 'rot': return DIE[-1][1]
    if anim in ('forage', 'build'): return at(keys, i / n)      # loops, so the last frame leads back to the first
    p = dict(at(keys, i / (n - 1)))
    if anim == 'attack' and kind == 'archer':       # string and drawing hand snap between states
        p['ikR'] = 1. if p['ikR'] > .9 else 0.; p['draw'] = p['draw'] if p['ikR'] else 0
    return p


def reach(J, sd, target, pole):
    """Two-bone reach: put hand `sd` on a world point, elbow towards `pole`."""
    bpy.context.view_layer.update()
    up, el = J['arm' + sd], J['el' + sd]
    M = up.parent.matrix_world.inverted(); T = M @ target - up.location; pd = (M.to_3x3() @ pole).normalized()
    a, b = UARM, FARM + .012; d = min(max(T.length, .08), a + b - .004)
    e = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
    h = Vector((b * math.sin(e), 0, -a - b * math.cos(e))).normalized(); x0 = Vector((0, 1, 0)); z0 = h.cross(x0)   # hand direction, bend axis; z0 points along the elbow side
    if Vector((0, 0, -a)).dot(z0) < 0: z0, x0 = -z0, -x0
    t = T.normalized(); z1 = (pd - t * pd.dot(t)).normalized(); x1 = z1.cross(t) if z0.cross(h).dot(x0) > 0 else -z1.cross(t)
    A = Matrix((h, x0, z0)).transposed(); B = Matrix((t, x1, z1)).transposed()
    up.rotation_euler = (B @ A.inverted()).to_euler(); el.rotation_euler = (0, -e, 0)
    bpy.context.view_layer.update()


def plant(J, p):
    """Two-bone legs onto planted feet, all in the figure's own frame. The pelvis sinks when a stride is too long for the legs."""
    I = J['root'].matrix_world.inverted(); feet = {}; sink = 0; L = THIGH + SHIN - .003
    for s, sd in ((1, 'L'), (-1, 'R')):
        x, y, z = p['g' + sd]; f = R(p['f' + sd]); q = Matrix.Rotation(R(s * p['t' + sd]), 3, 'Z'); r = q @ Matrix.Rotation(f, 3, 'Y')
        piv = Vector((.095 if f > 0 else -.045, 0, -SOLE)); A = Vector((x, y, SOLE + z)) + q @ piv - r @ piv     # roll over the ball of the foot, or the heel
        H = (I @ J['hip' + sd].matrix_world).translation; flat = (A - H).xy.length
        feet[sd] = (A, r, q @ Vector((1, 0, 0))); sink = max(sink, H.z - A.z - math.sqrt(max(L * L - flat * flat, .01)))
    J['pel'].location.z -= sink; bpy.context.view_layer.update()
    ahead = 0
    for sd, (A, r, pole) in feet.items():
        M = (I @ J['hip' + sd].matrix_world); H = M.translation; D = A - H; d = min(D.length, L); t = D.normalized()
        ca = (THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d); n = (pole - t * pole.dot(t)).normalized()
        u = t * ca + n * math.sqrt(max(0, 1 - ca * ca)); z = -u; x = (n - z * n.dot(z)).normalized(); y = z.cross(x)
        B = Matrix((x, y, z)).transposed(); par = (I @ J['pel'].matrix_world).to_3x3().normalized(); J['hip' + sd].rotation_euler = (par.inverted() @ B).to_euler()
        k = math.pi - math.acos(max(-1, min(1, (THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN)))); J['kn' + sd].rotation_euler = (0, k, 0)
        J['an' + sd].rotation_euler = ((B @ Matrix.Rotation(k, 3, 'Y')).inverted() @ r).to_euler(); ahead = max(ahead, math.degrees(math.atan2(u.x, -u.z)))
    return ahead


POOL = {('die', 5): .16, ('die', 6): .26, ('die', 7): .34, ('rot', 0): .42, ('rot', 1): .46, ('rot', 2): .46, ('rot', 3): .44, ('rot', 4): .34}


def apply(J, p, d, anim='idle', i=0, item='', seat=None, at=None):
    """Pose a figure. seat: world matrix to ride on. at: (ahead, left, lift) when lying or falling away from the origin."""
    e = lambda o, x=0, y=0, z=0: setattr(o, 'rotation_euler', (R(x), R(y), R(z)))
    J['root'].rotation_euler = (0, 0, R(-45 * d)); J['root'].location = (0, 0, 0); J['root'].scale = (SCALE,) * 3
    if seat: J['root'].matrix_basis = seat @ Matrix.Diagonal((SCALE, SCALE, SCALE, 1))
    stand = p['foot'] > .5 and not seat and not at
    J['body'].location = (p['x'], p['y'] if stand else 0, .605 - HIPZ if seat and p['hL'][0] > 40 else 0); e(J['body'], p['roll'], p['pitch'], p['yaw'])     # riders keep the saddle height mounted.py expects
    J['pel'].location.z = HIPZ - (p['dz'] if stand else 0); e(J['pel'], p['pr'] if stand else 0, 0, p['py'] if stand else 0)
    e(J['spine'], p['sr'], p['sp'], p['sy'] + (0 if stand else p['py'])); e(J['neck'], 0, p['head'] * .5 - p['sp'] * .25, p['hy'] * .5); e(J['head'], p['hr'], p['head'] * .5 - 7, p['hy'] * .5)
    for s, sd in ((1, 'L'), (-1, 'R')):
        a = p['a' + sd]; e(J['arm' + sd], s * a[1], -a[0], s * a[2] if stand else a[2]); e(J['el' + sd], 0, -p['e' + sd], 0)
        h = p['h' + sd]; e(J['hip' + sd], s * h[1], -h[0], 0); e(J['kn' + sd], 0, p['k' + sd], 0)
        e(J['an' + sd], 0, max(-35, min(35, h[0] - p['k' + sd])) * (1 if p['pitch'] > -40 else .2), 0)
    for k, (s, o) in enumerate(((-1, 'armR'), (1, 'armL'), (-1, 'hipR'), (1, 'hipL'))):
        if p['tw'][k]: J[o].rotation_euler = (J[o].rotation_euler.to_matrix() @ Matrix.Rotation(R(s * p['tw'][k]), 3, 'Z')).to_euler()
    e(J['handR'], 0, p['wR'], 0); e(J['handL'], 0, p['wL'], 0)
    bpy.context.view_layer.update()
    ahead = plant(J, p) if stand else max(p['hL'][0], p['hR'][0]) if p['pitch'] > -40 else 4
    e(J['flap'], 0, -max(0, ahead - 4) * .85)
    face = (seat.to_3x3().normalized() if seat else Matrix.Rotation(R(-45 * d), 3, 'Z'))
    for sd in 'RL':
        if p['arm' + sd] > .5: bpy.context.view_layer.update(); reach(J, sd, J['body'].matrix_world @ Vector(p['o' + sd]), face @ Vector(p['v' + sd]))
    if p['ax'] != (0, 0, 0) and p['loose'] < .5:      # point the weapon or tool exactly, whatever the arm does
        bpy.context.view_layer.update()
        hunter = J['kind'] == 'villager' and item == 'bow'; bowman = J['kind'] == 'archer' or hunter
        ha = J['handL' if bowman else 'handR']; x = (Vector(p['ax']) + Vector((0, (.55 if d in (1, 5) else 0) if hunter else CANT if bowman else 0, 0))).normalized()
        if bowman: z = Vector((-1, 0, 0))
        else: z = face.inverted() @ (ha.parent.matrix_world.to_3x3().normalized() @ Vector((0, 0, 1)))       # the fist stays in line with the forearm
        if abs(z.dot(x)) > .9: z = Vector((-x.z, 0, x.x)) if x.x > 0 else Vector((x.z, 0, -x.x))
        if J['kind'] == 'villager' and not hunter: z = -Vector(p['ed']) if any(p['ed']) else Vector((-x.z, 0, x.x))                   # the cutting edge leads the swing
        if J['kind'] == 'villager' and item: J['items'][item].location.x = -p['sl']
        y = z.cross(x).normalized(); z = x.cross(y)
        ha.rotation_euler = (ha.parent.matrix_world.to_3x3().normalized().inverted() @ face @ Matrix((x, y, z)).transposed()).to_euler()
    if p['ikR'] > .5:
        bpy.context.view_layer.update()
        z = NOCK if p['draw'] > .75 else .24
        reach(J, 'R', J['items']['bow'].matrix_world @ Vector((0, 0, z)), face @ Vector(p['vQ']))
    if p['ikL'] > .5 and item:
        bpy.context.view_layer.update()
        reach(J, 'L', J['items'][item].matrix_world @ Vector((p['lh'], 0, 0)), face @ Vector(p['vL']))
    if J.get('shield'):      # the forearm turns under the shield, up to a point
        bpy.context.view_layer.update(); q = Matrix.Identity(3)
        if any(p['sf']): v = J['elL'].matrix_world.to_3x3().normalized().inverted() @ face @ Vector(p['sf']); q = Matrix.Rotation(max(-R(100), min(R(100), math.atan2(-v.x, v.y))), 3, 'Z')
        if any(p['su']): y = Vector(p['sf']).normalized(); u = Vector(p['su']); x = (u - y * u.dot(y)).normalized(); q = J['elL'].matrix_world.to_3x3().normalized().inverted() @ face @ Matrix((x, y, x.cross(y))).transposed()
        J['shield'].location = Vector((0, 0, -.105)) + q @ Vector((0, .038, 0)); J['shield'].rotation_euler = q.to_euler()
    if J.get('arrow') and any(p['aa']): bpy.context.view_layer.update(); J['arrow'].rotation_euler = (J['handR'].matrix_world.to_3x3().normalized().inverted() @ face @ Vector(p['aa']).to_track_quat('X', 'Z').to_matrix()).to_euler()
    # what shows: flesh or bones, item in the hand or on the ground
    rot = i if anim == 'rot' else -1; loose = p['loose'] > .5
    for o in J['meshes']: o.hide_render = (o.name in J['bones']) != (rot >= 3) and not (rot == 3 and o.name in J['rags'])
    for o in J['arrow'].children if J.get('arrow') else (): o.hide_render = not any(p['aa']) or rot >= 3
    for n, g in J['items'].items():
        for o in g.children: o.hide_render = loose or n != item or rot >= 3
    if J['strings'] and not loose and (J['kind'] != 'villager' or item == 'bow'):
        q = 0 if p['draw'] < .25 else 1 if p['draw'] < .75 else 2
        for k, st in enumerate(J['strings']):
            for o in st: o.hide_render = k != q
    if J.get('after'): J['after'](J, p, d, anim, i, item)
    for o in J['loose'].children: o.hide_render = not loose or rot == 4
    q = Matrix.Rotation(R(-45 * d), 4, 'Z')
    off = q @ Vector((*at[:2], 0)) if at else Vector()
    if at: J['root'].location = off
    J['loose'].location = off + q @ (Vector((.20, -.58, .03)) + Vector(p['lw'][:3])); J['loose'].rotation_euler = (Matrix.Rotation(R(-45 * d + 28), 3, 'Z') @ Matrix.Rotation(R(p['lw'][3]), 3, 'Y') @ Matrix.Rotation(R(88), 3, 'X')).to_euler()
    bpy.context.view_layer.update()
    low = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'] and not o.hide_render)
    if not seat and p['pitch'] < -75: low = max(low, J['spine'].matrix_world.translation.z - .105)     # a fallen body lies on its back, not propped up on its quiver or pouch
    if not seat: J['root'].location.z += -low + (at[2] if at else 0)
    r = 0 if seat or at else POOL.get((anim, i), 0); pl = J['pool']
    bpy.context.view_layer.update()
    c = J['spine'].matrix_world @ Vector((0, 0, .10))
    pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
    for o in [pl, *pl.children]: o.hide_render = not r


# ------------------------------------------------------------------ movements of each unit's own
import moves_foot
import moves_villager
import moves_gun
