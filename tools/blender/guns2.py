"""Three more guns and a load of powder: the Gun of Itakhuli, the small gun of the wooden fort of Travancore, a field gun of the Dutch company, and the powder of the fort on a hand-cart.

    python3 tools/blender/guns2.py <outdir> <unit>:<dir>            one direction (0-7), every picture; <unit> is fortgun, stockadegun, dutchgun, travgun or powderload
    python3 tools/blender/guns2.py <outdir> <unit>:<dir>:test       a few pictures only (or <unit>:<dir>:0,9,24, or FR=0,9,24)
    python3 tools/blender/guns2.py <outdir> sheet:<unit>            all eight directions into the game's sheet and its list (assets/sprites)
    python3 tools/blender/guns2.py <outdir> look:<unit>[:<pictures>] what is rendered so far, enlarged and at the size of the game (<outdir>/look_<unit>.png)

No gun here is drawn by oxen: the men move it by hand. Two haul on ropes made fast to the ring of the trail, the third pushes at a wheel or follows with the rammer.
The guns are gunpowder.Cannon with another carriage, barrel and crew; they stand, fire, load and break as the field gun does (moves_gun.py), so the game can treat them like it.
attack2 shows the pictures of attack: the high shot of the field gun is not drawn again.

What is known and what is ours. We could not open any book or page while this was made: everything about looks is ours.
fortgun: Itakhuli is the hill fort at Guwahati which the Ahoms took from its Mughal garrison in 1667. Known: no more than that there were guns in it. Ours: a long barrel of dark iron
  with three rings of brass, a heavy carriage of unpainted timber bound with iron, three men in long coats.
stockadegun: Ours altogether: a short brass gun bound with iron on a low block of jackwood with two solid wheels, three bare-chested men in white waist cloths, their hair in a knot.
dutchgun: The company had field guns of bronze in India about 1740 (it lost its guns at Colachel in 1741). Ours: the carriage painted red-brown with black iron, the men in dark blue coats
  to the knee, black three-cornered hats, white breeches and gaiters; the cuffs, the hubs and one panel of the carriage carry the owner's colour.
travgun: Travancore beat the Dutch at Colachel in 1741 and brought guns against their post there. Ours: a long heavy barrel of dark bronze with bright rings on a stout carriage of plain teak,
  the hubs in the owner's colour, three Nairs with bare chests, white cloths to the calf, the hair in a knot, barefoot.
powderload: Ours altogether: kegs lashed on a two-wheeled hand-cart, one man between the shafts, one pushing behind. 'left' and 'die' show the cart alone, standing on its prop. Nobody and nothing is hurt.
"""
import sys, os, json
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); UNIT = JOB[1] if JOB[0] in ('sheet', 'look') else JOB[0]; sys.argv[2] = 'cannon:0'
import pixel_art as px, core, people as pe, gunpowder as gu, moves_gun as mg, horse, bury
from core import *
from horse import DYE as D, Kit, METAL, TIMBER, CLOTH, fine
from people import edged, P, walk, NW, NR, GLD, CRM, MAD

PI2 = 2 * math.pi; CREW = ('gunner', 'rammer', 'loader'); K_ = lambda h, k=1.: np.array(lin(h)) * k
WHITE, NAVY, BLACK = '#f3ecd8', '#1e2b4e', '#17161a'
STRIDE = 4 * .185 * pe.SCALE      # the ground a man covers in one round of people.walk()

# ------------------------------------------------------------------ what the men wear
_kerala = lambda skin, hip, **k: {**dict(skin=skin, torso='bare', hip=hip, dhoti=edged(WHITE, (.010, '#c9b27a')), pleat=(WHITE, '#cdbf9e'), hem=.262, beard=None, tache='up', hat='knot', trim='#c9b27a', barefoot=True), **k}
_nair = lambda skin, hip, **k: _kerala(skin, hip, shins='drape', drape=edged(WHITE, (.012, '#c9b27a')), hem=.285, **k)      # the cloth let down to the calf
_dutch = lambda skin, **k: {**dict(skin=skin, torso='tunic', coat=NAVY, skirt=edged(NAVY, (.010, '#c9b27a')), sleeve=NAVY, long=edged(NAVY, (.030, TEAM), (.006, '#c9b27a')), dhoti=edged(NAVY, (.010, '#c9b27a')), nopleat=True, lapel=True, hem=.262,
                                   beard=None, tache='none', hat=None, trim='#c9b27a', shins='boot', boot=('#ece6d6', '#3a3a3e', '#ece6d6')), **k}
WEAR = dict(
    # long coats of the garrison, each of another cloth, the turbans in the owner's colour
    fortgun=dict(gunner=gu._crew('#a9693c', '#2c5a3c', beard='full', tache='up', hat='pagri', trim=GLD, baldric=True, shins='boot', boot=('#40261a', GLD, WHITE)),
                 rammer=gu._crew('#8f5630', '#b9762a', beard='short', tache='droop', hat='turban', trim=GLD, shins='boot', boot=('#40261a', GLD, WHITE)),
                 loader=gu._crew('#a5663a', '#e9dfc6', beard=None, tache='droop', hat='turban', trim=GLD, pouch=True, shins='boot', boot=('#5a3018', GLD, WHITE))),
    stockadegun=dict(gunner=_kerala('#7e4a2a', edged(TEAM, (.012, '#c9b27a')), torque=True), rammer=_kerala('#70411f', edged(WHITE, (.016, TEAM))), loader=_kerala('#8a5530', edged(WHITE, (.016, TEAM)), tache='thin')),
    travgun=dict(gunner=_nair('#7e4a2a', edged(TEAM, (.012, '#c9b27a')), torque=True), rammer=_nair('#70411f', edged(WHITE, (.016, TEAM))), loader=_nair('#8a5530', edged(WHITE, (.016, TEAM)), tache='thin')),
    dutchgun=dict(gunner=_dutch('#dca882', baldric=True), rammer=_dutch('#d39c76', grey=True), loader=_dutch('#e0ae8a', pouch=True)),
    powderload=dict(front=_kerala('#7e4a2a', edged(TEAM, (.012, '#c9b27a'))), back=_kerala('#70411f', edged(WHITE, (.016, TEAM)), tache='thin')))
for _u, _w in WEAR.items():
    for _k, _g in _w.items(): pe.GEAR[_u + '_' + _k] = _g; pe.KIN[_u + '_' + _k] = _k if _k in CREW else 'loader'; pe.OWN = (*pe.OWN, _u + '_' + _k); gu.ARMS[_u + '_' + _k] = gu.ARMS[pe.KIN[_u + '_' + _k]]


def tricorne(hd, hair):
    """A black felt hat cocked on three sides, one corner over the brow; its edge bound with pale tape. The hair is tied in a queue."""
    felt, tape = mat(BLACK, .9), mat('#d9cfae', .8); n = 48; loft([(.034, .071, .062, -.006), (.066, .068, .059, -.008), (.092, .054, .047, -.008), (.100, .012, .012, -.008)], felt, hd, sub=4, seg=22)
    inner = [(-.006 + .070 * math.cos(a), .061 * math.sin(a), .040) for a in (PI2 * k / n for k in range(n))]; outer = []
    for k in range(n): a = PI2 * k / n; c = ((1 + math.cos(3 * a)) / 2) ** 1.4; r = .088 + .058 * c; outer.append((-.010 + r * math.cos(a), r * .96 * math.sin(a), .046 + .050 * (1 - c)))
    mesh(inner + outer, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], felt, hd); tube(outer, .0048, tape, hd, closed=True, seg=5)
    tube([(-.070, 0, -.012), (-.092, 0, -.050), (-.094, 0, -.100)], [.016, .013, .007], hair, hd, seg=7); ball(.016, felt, hd, (-.082, 0, -.030), (.6, 1.3, .8), seg=8)


def dutch(J, hd, role):
    """Takes turban and ear-rings from a man of the company and gives him his hat and black shoes."""
    cloth = (mat(TEAM, .8), mat('#9c009c', .9), mat(GLD, .7), mat(CRM, .7), mat('#c9b27a', .7)); gold = mat('#f0b030', .3, .6)
    for o in list(hd.children):
        if o.type == 'MESH' and o.data.materials and len(o.data.vertices):
            m = sum((o.matrix_basis @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices); q = o.data.materials[0]
            if (q in cloth and m.z > .02) or (o.data.color_attributes and m.x < -.066) or (q == gold and abs(m.y) > .045 and m.z < 0): bpy.data.objects.remove(o)
    tricorne(hd, mat('#8d867c' if pe.GEAR[role].get('grey') else '#5a3a22', .7))
    for sd in 'LR': ball(1, mat(BLACK, .5), J['an' + sd], (.040, 0, -.030), (.100, .040, .028), seg=12); ball(.012, mat('#c9c9c4', .3, .5), J['an' + sd], (.050, 0, -.004), (1, 1.2, .5), seg=6)


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role.startswith('dutchgun_'): dutch(J, hd, role)
gu.dress = dress


# ------------------------------------------------------------------ parts of a gun. Everything in the frame of the carriage: the axle is the origin, +X the muzzle
def cheeks(W, B, side, paint, half, apart, th, studs=None):
    """Two heavy planks along `side`. paint(i, n) -> (face, edge) of the plank at point i; half(t), apart(t): half its height and how far from the middle it lies."""
    n = len(side) - 1
    for y in (1, -1):
        rows, cols = [], []
        for i, p in enumerate(side):
            t = i / n; h = half(t); yy = y * apart(t); col, edge = paint(i, n); rows.append([p + Vector((0, yy + a * th, b * h)) for a, b in ((-1, -1), (1, -1), (1, -.72), (1, .72), (1, 1), (-1, 1), (-1, .72), (-1, -.72))]); cols.append([edge, edge, col, col, edge, edge, col, col])
        rows = [[side[0] + Vector((0, y * apart(0), 0))] * 8] + rows + [[side[-1] + Vector((0, y * apart(1), 0))] * 8]; cols = [cols[0]] + cols + [cols[-1]]; W.rows(rows, cols)
        for k in range(1, 13) if studs is not None else (): p = side[int(k * n / 13)]; B.ball(p + Vector((0, y * (apart(k / 13) + th + .002), 0)), .017, studs, 7)


def spoked(c, y, wy, RW, nsp, felloe, tyre, spoke, hub, cap, stud=None, fat=1.):
    """A wheel of nsp spokes. felloe(k of 72) and spoke(k) give the paint; what repeats in it decides how far the wheel may turn in one round of the walk."""
    w = joint(c, (0, y * wy, 0)); W, B = Kit(), Kit(); r = RW - .042; N = 72; ang = [PI2 * k / N for k in range(N + 1)]; u = r / .458
    sec = [(a * fat, b * fat) for a, b in ((-.055, -.030), (-.055, .030), (-.020, .036), (.020, .036), (.020, -.036), (-.020, -.036))]
    W.rows([[((r + a) * math.cos(q), b_, (r + a) * math.sin(q)) for a, b_ in sec] for q in ang], [[felloe(k % N)] * 6 for k in range(N + 1)])
    B.rows([[((r + a) * math.cos(q), b_ * fat, (r + a) * math.sin(q)) for a, b_ in ((.016, -.040), (.042, -.036), (.042, .036), (.016, .040))] for q in ang], [tyre] * (N + 1))
    for k in range(24) if stud is not None else (): q = PI2 * k / 24; [B.ball((r * math.cos(q), s * .036 * fat, r * math.sin(q)), .0125, stud, 6) for s in (1, -1)]
    for k in range(nsp): q = PI2 * (k + .5) / nsp; h = spoke(k); W.lathe((0, 0, 0), (math.cos(q), 0, math.sin(q)), [(.06, .030 * fat, h), (.15 * u, .022 * fat, h), (.40 * u, .021 * fat, h), (.44 * u + .012, .026 * fat, h)], 7)
    W.lathe((0, -y * .075, 0), (0, y, 0), [(0, .001, hub), (0, .075 * fat, hub), (.05, .092 * fat, hub), (.13, .080 * fat, hub), (.17, .064 * fat, hub)], 14)
    B.lathe((0, 0, 0), (0, y, 0), [(.120, .064 * fat, cap), (.135, .058 * fat, cap), (.150, .034, cap), (.165, .001, cap)], 14); W.make(TIMBER, w); B.make(METAL, w); return w


def solid(c, y, wy, r, wood, iron, th=.085):
    """A wheel cut from three planks, an iron tyre round it. The seams all run one way, so half a turn brings it back to its first picture."""
    w = joint(c, (0, y * wy, 0)); W, B = Kit(), Kit()
    for s in (1, -1):
        rows, cols = [], []
        for z in np.linspace(-r, r, 31):
            x = math.sqrt(max(r * r - z * z, 1e-8)); u = (z + r) / (2 * r) * 3; tone = (1.0, .74, .98)[min(2, int(u))] * (.45 if .5 < u < 2.5 and abs(u - round(u)) < .07 else 1); rows.append([Vector((q, s * th / 2, z)) for q in np.linspace(-x, x, 15)]); cols.append([wood * tone] * 15)
        W.rows(rows, cols, closed=False)
    B.lathe((0, -th / 2 - .004, 0), (0, 1, 0), [(0, r - .03, iron), (0, r + .012, iron), (th + .008, r + .012, iron), (th + .008, r - .03, iron)], 36)
    for k in range(6): q = PI2 * (k + .5) / 6; B.ball((.60 * r * math.cos(q), y * (th / 2 + .004), .60 * r * math.sin(q)), .020, iron * 1.5, 6)
    W.lathe((0, 0, 0), (0, y, 0), [(th / 2, .095, wood * .8), (th / 2 + .05, .080, wood * .8), (th / 2 + .07, .050, wood * .7)], 12); B.lathe((0, 0, 0), (0, y, 0), [(th / 2 + .07, .050, iron), (th / 2 + .10, .036, iron), (th / 2 + .105, .001, iron)], 10); W.make(TIMBER, w); B.make(METAL, w); return w


# the barrel of the field gun: (along, radius, paint). o0..o6: its seven rings from the breech to the muzzle; c: the knob behind; b: the body; d: the shade behind a ring; k: the bore
PROF = [(-.66, .001, 'c'), (-.655, .032, 'c'), (-.62, .045, 'c'), (-.585, .032, 'c'), (-.565, .024, 'b'), (-.54, .055, 'b'), (-.51, .125, 'o0'), (-.49, .148, 'o0'), (-.455, .148, 'o0'), (-.45, .132, 'd'), (-.44, .130, 'b'), (-.33, .128, 'b'), (-.325, .140, 'o1'), (-.295, .140, 'o1'), (-.29, .124, 'd'),
        (-.10, .116, 'b'), (-.095, .128, 'o2'), (-.065, .128, 'o2'), (-.06, .112, 'd'), (.14, .104, 'b'), (.145, .117, 'o3'), (.175, .117, 'o3'), (.18, .100, 'd'), (.42, .090, 'b'), (.425, .101, 'o4'), (.445, .101, 'o4'), (.45, .088, 'd'), (.66, .082, 'b'), (.665, .094, 'o5'), (.685, .094, 'o5'), (.69, .086, 'd'),
        (.76, .100, 'b'), (.785, .116, 'o6'), (.82, .112, 'o6'), (.824, .066, 'd'), (.82, .062, 'k'), (.76, .058, 'k'), (.76, .0004, 'k')]


def barrel(g, v):
    """kx, kb, kr: how much longer before and behind the trunnions and how much thicker than the field gun's. bright: the rings that shine; plain: those of the metal of the body; the others are left out."""
    B = Kit(); kx, kb, kr = v['kx'], v['kb'], v['kr']; m = v['metal']; bore = gu.BORE * kx; prof = []; black = D['dark'] * .1
    for x, r, k in PROF:
        X = bore + (x - gu.BORE) if x > .70 else x * (kx if x > 0 else kb)
        if k[0] == 'o': n = int(k[1]); col = m['o'] if n in v['bright'] else m['i'] if n in v['plain'] else m['b']; r = r if n in v['bright'] or n in v['plain'] else r - .012
        else: col = dict(c=m['o'] if v.get('knob') else m['i'], b=m['b'], d=m['d'], k=black)[k]
        prof.append((X, r * (kr if k != 'k' else min(kr, 1.05)), col))
    B.lathe((0, 0, 0), (1, 0, 0), prof, 22)
    for y in (1, -1) if v.get('handles') else (): B.tube(fine([(-.06, y * .050, .100 * kr), (-.03, y * .056, .160 * kr), (.05, y * .056, .172 * kr), (.12, y * .050, .150 * kr), (.14, y * .046, .096 * kr)], 4), .0165, m['i'], 6)
    B.lathe((gu.VENT * kb, 0, .115 * kr), (0, 0, 1), [(0, .030, m['i']), (.022, .030, m['i']), (.022, .010, black), (.022, .0004, black)], 10); B.make(METAL, g); return bore


def keg(K, p, axis, wood, hoop, k=1.):
    K.lathe(p, axis, [(z * k, r * k, c) for z, r, c in [(0, .001, wood), (0, .105, wood), (.05, .118, wood), (.055, .123, hoop), (.085, .125, hoop), (.09, .124, wood), (.15, .127, wood), (.21, .124, wood), (.215, .125, hoop), (.245, .123, hoop), (.25, .118, wood), (.30, .105, wood), (.30, .100, wood * 1.4), (.285, .092, wood), (.285, .001, wood)]], 14)


def line(col=None, r=.011):
    """A rope of length one along +X; taut() lays it between two points."""
    K = Kit(); K.tube([(0, 0, 0), (.5, 0, 0), (1, 0, 0)], r, D['cream'] * .8 if col is None else col, 6); return K.make(CLOTH, None)
def taut(o, a, b): d = Vector(b) - Vector(a); o.matrix_world = Matrix.Translation(a) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((d.length, 1, 1, 1))


# ------------------------------------------------------------------ the three guns
IRON, RUST = K_('#3d4247'), K_('#4a4f55')
V = dict(
    fortgun=dict(S=1.10, RW=.50, wy=.385, gz=.285, kx=1.36, kb=1.06, kr=1.14, bright=(0, 2, 6), plain=(1, 3, 5), handles=True, metal=dict(b=K_('#31353b'), o=K_('#c9973a'), i=K_('#3d4248'), d=K_('#17191c')), flash=(1.10, .31), ring=(-1.27, 0, -.42), cx=-.50, rope=.72, push=True,
                 cheek=K_('#4d3423'), strap=K_('#34383d'), stud=K_('#5d6369'), wood=K_('#5a3d27'), wide=1.13, th=.042, tall=1.15, spokes=12, turn=60, fat=1.25, room=(400, 350, 186, 226)),
    dutchgun=dict(S=1.0, RW=.50, wy=.34, gz=.275, kx=1.0, kb=1.0, kr=1.0, bright=(0, 6), plain=(1, 2, 3, 4, 5), handles=True, knob=True, metal=dict(b=D['bronze'] * 1.2, o=D['gold'] * .95, i=D['bronze'] * 1.45, d=D['bronze'] * .65), flash=(.95, .26), ring=(-1.27, 0, -.42), cx=-.58, rope=.72, push=True,
                  cheek=K_('#7c3626'), strap=K_('#25272a'), stud=K_('#3a3d41'), wood=K_('#75321f'), wide=1., th=.030, tall=1., spokes=12, turn=60, fat=1., room=(340, 310, 162, 200)),
    travgun=dict(S=1.10, RW=.50, wy=.375, gz=.280, kx=1.30, kb=1.04, kr=1.10, bright=(0, 1, 2, 4, 6), plain=(3, 5), handles=True, knob=True, metal=dict(b=K_('#9c6a26'), o=K_('#e8b440'), i=K_('#b98230'), d=K_('#5a3c14')), flash=(1.08, .30), ring=(-1.27, 0, -.42), cx=-.50, rope=.72, push=True,
                 cheek=K_('#a87844'), strap=K_('#3d4247'), stud=K_('#5d6369'), wood=K_('#94663a'), wide=1.10, th=.040, tall=1.12, spokes=12, turn=60, fat=1.2, band=False, room=(400, 350, 186, 226)),
    stockadegun=dict(S=.92, RW=.30, wy=.31, gz=.225, kx=.60, kb=.80, kr=.80, bright=(0, 2, 6), plain=(4,), handles=False, knob=True, metal=dict(b=K_('#d2a23e'), o=K_('#4a4f55'), i=K_('#4a4f55'), d=K_('#8a6420')), flash=(.72, .21), ring=(-.90, 0, -.205), cx=-.40, rope=.62, push=False,
                     cheek=K_('#9a6a3a'), strap=K_('#3d4247'), stud=None, wood=K_('#8a5c30'), turn=180, room=(330, 300, 158, 196)))
for _v in V.values(): _v['bore'] = gu.BORE * _v['kx']; _v['vent'] = gu.VENT * _v['kb']; _v['pace'] = PI2 * _v['RW'] * _v['S'] * _v['turn'] / 360; _v['drop'] = .923 - (_v['RW'] + _v['gz'] + .148 * _v['kr']) * _v['S']


def stoop(p, drop):
    """The same work at a gun that lies lower (or higher): the hands go down with it and the back bends."""
    if abs(drop) < .04: return p
    q = dict(p); k = drop / pe.SCALE
    for sd in 'RL':
        if q['arm' + sd] > .5: o = q['o' + sd]; q['o' + sd] = (o[0], o[1], o[2] - k)
    if k > 0: q['sp'] += 62 * k; q['dz'] += .30 * k; q['head'] = q['head'] - 20 * k
    return q


def haul(v):
    """The walk: the trail leads. Two men before it, each with a rope in the hand next to the other; the third pushes at the left wheel, or, behind a small gun, carries the rammer."""
    out = []; S, cx = v['S'], v['cx']; k = v['pace'] / STRIDE; front = cx - v['ring'][0] * S + v['rope']; r = v['RW'] * S
    for i in range(NW):
        def man(j, **kw): q = dict(walk(NW)[(i + j) % NW]); q.update(gL=(q['gL'][0] * k, .055, q['gL'][2] * .8), gR=(q['gR'][0] * k, -.055, q['gR'][2] * .8), sy=q['sy'] * .5, py=q['py'] * .6); q.update(kw); return q
        s = math.sin(4 * math.pi * i / NW); a = man(0, sp=19, dz=.02, head=-8, armR=1, oR=(-.15, -.20, .69), vR=(-.5, -1, .4)); b = man(4, sp=21, dz=.02, head=-8, armL=1, oL=(-.15, .20, .69), vL=(-.5, 1, .4))
        if v['push']: c = (cx - .74 * r - .44, v['wy'] * S + .02, 0, man(2, sp=30, dz=.05, head=-14, armR=1, armL=1, oR=(.37, -.09, (r * 1.66 - .02 * s) / pe.SCALE), oL=(.37, .09, (r * 1.70 + .02 * s) / pe.SCALE), vR=(-.3, -1, -.5), vL=(-.3, 1, -.5)), 'rammer'); rod_ = ('car', (.26, -.215 * v['wide'], .16), (-1, .055, -.33))
        else: c = (cx - .55, -.74, 0, man(3), 'rammer'); rod_ = ('held', (.36, -.17, .66), (-.86, .02, .50), .22, None)
        out.append(mg.shot_at(x=cx, tip=2.5 + .4 * s, el=4, spun=-v['turn'] * i / NW, gunner=(front, .30, 0, a, ''), loader=(front + .06, -.30, 0, b, ''), rammer=c, rod=rod_))
    return out


def table(v):
    """The pictures of the field gun, the men moved to where muzzle and touch hole of this gun are. Returns them by animation, and what pixel_art wants to know."""
    S = v['S']; dx = v['bore'] * S - gu.BORE; vx = v['vent'] * S - gu.VENT; drop = v['drop']
    def at(f, *low):
        g = dict(f)
        for who in CREW: x, y, turn, p, item = g[who]; g[who] = (x + (dx if x > .5 else vx if who == 'gunner' and -.9 < x < 0 else 0), y, turn, stoop(p, drop) if who in low else p, item)
        return g
    low = {**{k: ('gunner',) for k in range(6)}, **{k: ('rammer',) for k in (7, 8, 9, 12, 13, 14)}, 11: ('loader',), 15: ('rammer', 'loader'), 16: ('rammer', 'loader')}
    idle, guard, hurt, die = ([at(f) for f in q] for q in (mg.c_idle, mg.c_guard, mg.c_hurt, mg._d)); A = [at(f, *low.get(k, ())) for k, f in enumerate(mg._all['attack'])]; order = mg.FIRE + mg.LOAD + [('guard', 0)] * 6; go = haul(v)
    T = dict(idle=[idle[k] for k in (0, 0, 1, 1, 0, 2, 0, 3)], walk=go, guard=guard, hurt=hurt, die=die, rot=[die[-1]] * NR); T['attack'] = T['attack2'] = [guard[0] if isinstance(k, tuple) else A[k] for k in order]
    return T, mg.played([('idle', '', idle, [0, 0, 1, 1, 0, 2, 0, 3]), ('walk', '', go, mg.EIGHT), ('guard', '', guard, [0, 1]), ('attack', '', A, order), ('attack2', '', A, [('attack', k) for k in mg.FIRE + mg.LOAD] + [('guard', 0)] * 6), ('hurt', '', hurt, [0, 1]), ('die', '', die, mg.EIGHT), ('rot', '', die, list(range(NR)))], idle=6.4, attack=4.8, attack2=4.8, guard=2.0)


class Gun(gu.Cannon):
    def __init__(self, kind):
        self.kind = kind; self.v = v = V[kind]; self.men = {k: pe.soldier(kind + '_' + k, True) for k in CREW}; self.root = joint(); self.oxen = None; self.S = v['S']; self.T = table(v)[0]; self.build()
        self.ropes = [line(), line()]

    def herd(self): raise RuntimeError('no beast draws these guns')

    def build(self):
        v = self.v; self.car = c = joint(self.root, (0, 0, v['RW'] * v['S'])); c.scale = (v['S'],) * 3; W, B = Kit(), Kit(); wood, strap = v['wood'], v['strap']; gz = v['gz']; block = self.kind == 'stockadegun'
        if block:      # a low bed: two short thick cheeks stepped down to a tail that rests on the ground, a plank between them
            side = fine([(.38, 0, .075), (.16, 0, .095), (-.10, 0, .070), (-.38, 0, -.020), (-.62, 0, -.125), (-.84, 0, -.205)], 6); n = len(side) - 1
            paint = lambda i, n: (strap, strap) if i in (0, 1, n - 1, n) or i == 21 else (D['team'], D['team'] * .55) if 5 <= i <= 8 else (v['cheek'] * (1 if (i // 5) % 2 else .88),) * 2
            cheeks(W, B, side, paint, lambda t: .112 - .030 * t, lambda t: .150 - .040 * t, .042); W.rows([[Vector((x, y, z)) for y, z in ((-.12, -.03), (.12, -.03), (.12, .0), (-.12, .0))] for x in (.34, -.30)], [[wood * .8] * 4] * 2)
            W.lathe((0, -.36, 0), (0, 1, 0), [(0, .045, wood * .8), (.72, .045, wood * .8)], 10); W.tube([(-.30, 0, .04), (-.30, 0, .135)], .040, wood * 1.2, 6); self.wheels = [solid(c, y, v['wy'], v['RW'], v['cheek'] * 1.1, v['strap']) for y in (1, -1)]; ya = .150
        else:      # the carriage of the field gun, its planks left as they are or painted one colour, bound with iron
            wide, tall, th = v['wide'], v['tall'], v['th']; side = fine([(.40, 0, .115), (.18, 0, .165), (-.06, 0, .150), (-.45, 0, -.010), (-.90, 0, -.270), (-1.16, 0, -.400)], 6); ya = .135 * wide
            paint = lambda i, n: (strap, strap) if i in (0, 1, n - 1, n) or i % 7 == 3 else (D['team'], D['team'] * .55) if 4 <= i <= 9 and v.get('band', True) else (v['cheek'] * (1 if (i // 4) % 2 else .88), v['cheek'] * .6)
            cheeks(W, B, side, paint, lambda t: (.125 - .045 * t) * tall, lambda t: ya - .070 * t, th, v['stud'])
            for x, z in ((.30, .10), (-.42, .03), (-.80, -.20)): W.lathe((x, -.13 * wide, z), (0, 1, 0), [(0, .036 * tall, wood), (.26 * wide, .036 * tall, wood)], 8)
            W.lathe((0, -(v['wy'] + .08), 0), (0, 1, 0), [(0, .050 * tall, wood), (2 * v['wy'] + .16, .050 * tall, wood)], 10); W.tube([(-.30, 0, .10), (-.30, 0, .185)], .045, wood * 1.3, 6)
            hubcol = D['team'] if self.kind in ('dutchgun', 'travgun') else wood * .9; tone = (lambda k: wood * (1.12 if k % 2 else .92)) if self.kind in ('fortgun', 'travgun') else (lambda k: v['cheek'] * (1.1 if k % 2 else .95))
            self.wheels = [spoked(c, y, v['wy'], v['RW'], v['spokes'], lambda k: tone(k // 6), K_('#4a4e52'), tone, hubcol, strap * 1.3, v['stud'], v['fat']) for y in (1, -1)]
        for y in (1, -1):      # trunnions under their cap squares
            B.lathe((0, y * (ya - .035), gz), (0, y, 0), [(0, .052 * v['kr'], v['metal']['b']), (.085, .052 * v['kr'], v['metal']['i']), (.085, .0004, v['metal']['i'])], 12)
            B.tube([(-.085, y * (ya + .002), gz - .04), (-.055, y * (ya + .002), gz + .05), (0, y * (ya + .002), gz + .07), (.055, y * (ya + .002), gz + .05), (.085, y * (ya + .002), gz - .04)], .017, strap * 1.3, 6)
        r = Vector(v['ring']); W.tube([r + Vector((.15, 0, .02)), r + Vector((.03, 0, 0))], .033, strap, 8); B.tube([r + Vector((.055 * math.cos(a), .055 * math.sin(a), 0)) for a in np.linspace(0, 6.283, 13)[:-1]], .015, strap * 1.5, 6, closed=True); W.make(TIMBER, c); B.make(METAL, c)
        g = self.gun = joint(c, (0, 0, gz)); self.bore = barrel(g, v); self.deep = min(1, v['kx']) / v['S']; L, w = v['flash']
        self.fire, self.jet = gu.flash(g, (self.bore + .01, 0, 0), L, w, 5), gu.flash(g, (v['vent'], 0, .13 * v['kr']), .26, .09, 2); self.jet.rotation_euler = (0, R(-90), 0)
        self.heap = joint(self.root); iron = mat('#3a3f44', .5, .3); k = {'fortgun': 1.15, 'travgun': 1.15, 'stockadegun': .72}.get(self.kind, 1.)      # shot and a powder keg, set down beside the gun
        for p in ((0, 0), (.13, .02), (.06, .115), (-.07, .11)): ball(.066 * k, iron, self.heap, (p[0] * k, p[1] * k, .064 * k), seg=12)
        ball(.066 * k, iron, self.heap, (.045 * k, .070 * k, .165 * k), seg=12); K = Kit(); keg(K, (-.32, .10, 0), (0, 0, 1), D['wood'], K_('#b98a4a') if block else D['gold'] if self.kind == 'fortgun' else IRON * 1.4); K.make(TIMBER, self.heap)
        self.carmesh = [o for o in self.car.children_recursive if o.type == 'MESH' and o.parent not in (self.fire, self.jet)]

    def pose(self, anim, i, n, d):
        from people import apply
        v = self.v; f = self.T[anim][i]; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; show = lambda g, on_: [setattr(o, 'hide_render', not on_) for o in g.children_recursive]; march = anim == 'walk'; S = self.S
        self.car.location = (f['x'], 0, v['RW'] * S + f['lift']); self.car.rotation_euler = (R(f['roll']), R(f['tip']), R(180 if march else f['turn'])); self.gun.rotation_euler = (R(f['spin']), -R(f['el']), 0); self.gun.location = Vector((0, 0, v['gz'])) + Vector(f['off'])
        for w, y, q in zip(self.wheels, (1, -1), f['wheels']): w.location, w.rotation_euler = ((0, y * v['wy'], 0), (0, R(f['spun']), 0)) if q is None else ((q[0], y * (v['wy'] + abs(q[1]) - .34), q[2]), [R(a) for a in q[3:]])
        show(self.fire, f['fl'] == 1); show(self.jet, f['fl'] in (1, 2)); self.jet.scale = (1,) * 3 if f['fl'] == 1 else (.55,) * 3; show(self.heap, not march); self.heap.matrix_basis = Matrix.Translation(mg.HEAP)
        for o in self.ropes: o.hide_render = not march
        bpy.context.view_layer.update()
        if anim in ('die', 'rot'):      # whatever is lowest rests on the ground
            low = min((np.c_[self._co(o), np.ones(len(o.data.vertices))] @ np.array(o.matrix_world)[2]).min() for o in self.carmesh); self.car.location.z -= low; bpy.context.view_layer.update()
        for who, J in self.men.items():
            x, y, turn, p, item = f[who]; q = F @ Vector((x, y, 0)); apply(J, p, d - turn / 45, anim, i, item)
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
            bpy.context.view_layer.update()
            if who == 'rammer' and p['loose'] < .5: self.serve(J, f['rod'], p)
            if who == 'rammer': [setattr(o, 'hide_render', not (p['loose'] < .5)) for o in J['items']['rammer'].children]
        if march:
            bpy.context.view_layer.update(); a = self.car.matrix_world @ Vector(v['ring'])
            for o, (who, sd) in zip(self.ropes, (('gunner', 'R'), ('loader', 'L'))): taut(o, a, self.men[who]['hand' + sd].matrix_world.translation)
            bpy.context.view_layer.update()

    def serve(self, J, r, p):
        if r[0] == 'car':      # lashed along the carriage for the road
            inv = J['root'].matrix_world.inverted(); m = self.car.matrix_world; gu.aim_at(J['items']['rammer'], inv @ (m @ Vector(r[1])), inv.to_3x3() @ (m.to_3x3() @ Vector(r[2])), (0, 0, 1)); return
        if r[0] == 'bore': keep, gu.BORE = gu.BORE, self.bore; r = ('bore', r[1] * self.deep, *r[2:])
        try: super().serve(J, r, p)
        finally:
            if r[0] == 'bore': gu.BORE = keep


# ------------------------------------------------------------------ the powder of the fort
CART = dict(RW=.36, wy=.37, turn=120, room=(300, 250, 142, 168)); CART['pace'] = PI2 * CART['RW'] * CART['turn'] / 360


class PowderCart:
    """Kegs on a hand-cart. One man walks between the shafts with his hands on the bar across their ends, the other pushes at the rail behind."""
    def __init__(self, kind='powderload'):
        self.men = {k: pe.soldier('powderload_' + k, True) for k in ('front', 'back')}; self.root = joint(); self.build()

    def build(self):
        RW, wy = CART['RW'], CART['wy']; c = self.car = joint(self.root, (0, 0, RW)); W, B, Cc = Kit(), Kit(), Kit(); wood, pale, iron = K_('#7c4a26'), K_('#a8733f'), IRON
        self.wheels = [spoked(c, y, wy, RW, 9, lambda k: wood * (1.1 if (k // 8) % 2 else .9), K_('#4a4e52'), lambda k: D['team'] if k % 3 == 0 else pale, wood * .9, iron * 1.3) for y in (1, -1)]
        W.lathe((0, -(wy + .06), 0), (0, 1, 0), [(0, .034, wood), (2 * wy + .12, .034, wood)], 8)
        for k in range(5): y = -.24 + .12 * k; W.rows([[Vector((x, y + a * .056, .075 + b * .018)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x in (-.56, .56)], [[(pale, pale * .85, pale * 1.1)[k % 3]] * 4] * 2)      # the bed
        for y in (1, -1):
            W.tube([(-.56, y * .25, .045), (.56, y * .25, .045), (.95, y * .235, .22), (1.26, y * .235, .385)], .026, wood, 7)      # frame and shaft in one pole
            for x in (-.50, 0, .50): W.tube([(x, y * .27, .06), (x, y * .30, .26)], .018, wood, 6)
            W.tube([(-.54, y * .30, .25), (.54, y * .30, .25)], .017, pale, 6); W.tube([(-.56, y * .22, .06), (-.60, y * .22, .46)], .020, wood, 6)
        self.bar = [(1.24, y, .385) for y in (.285, -.285)]; W.tube(self.bar, .022, pale, 7); self.rail = [(-.60, y, .45) for y in (.26, -.26)]; W.tube(self.rail, .021, pale, 7); W.make(TIMBER, c)
        K = Kit(); keg_, hoop = K_('#8a5a30'), K_('#c9a063'); z0 = .095      # six kegs on end, two laid along on top of them; hoops of split cane, for iron strikes sparks
        for x in (-.34, -.02, .30):
            for y in (.125, -.125): keg(K, (x, y, z0), (0, 0, 1), keg_ * (1.08 if (x > 0) == (y > 0) else .94), hoop, .98)
        for x, y in ((-.335, .0), (.005, .0)): keg(K, (x, y, z0 + .30 + .105), (1, 0, 0), keg_ * 1.05, hoop, .98)
        K.make(TIMBER, c); rope = D['cream'] * .85
        for x in (-.20, .12):      # lashed down to the rails
            Cc.tube([(x, .30, .25), (x, .19, .40), (x, .10, .52), (x, 0, .625), (x, -.10, .52), (x, -.19, .40), (x, -.30, .25)], .011, rope, 5)
        Cc.tube([(-.54, .30, .25), (-.36, .14, .40), (-.20, .02, .615), (.12, -.02, .615), (.30, -.14, .40), (.54, -.30, .25)], .011, rope, 5); rows, cols = [], []
        for i in range(7):      # a strip of cloth in the owner's colour tied over the kegs on top: whose powder this is
            x = -.10 + .14 * i / 6; rows.append([Vector((x, .132 * math.sin(a), z0 + .405 + .132 * math.cos(a))) for a in np.linspace(-2.0, 2.0, 15)]); cols.append([D['gold'] if i in (0, 6) else D['team']] * 15)
        Cc.rows(rows, cols, closed=False); Cc.make(CLOTH, c); self.prop = joint(c); Q = Kit()
        for y in (1, -1): Q.tube([(1.02, y * .235, .25), (1.08, y * .25, -RW)], .020, wood, 6)
        Q.make(TIMBER, self.prop)

    def pose(self, anim, i, n, d):
        F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; alone = anim in ('left', 'die'); go = anim == 'walk'; s = math.sin(4 * math.pi * i / 8) if go else 0; k = CART['pace'] / STRIDE; face = F.to_3x3()
        self.car.rotation_euler = (0, R(.8 * s), 0)
        for w in self.wheels: w.rotation_euler = (0, R(CART['turn'] * i / 8) if go else R(10), 0)
        for o in self.prop.children_recursive: o.hide_render = not alone
        bpy.context.view_layer.update(); M = self.car.matrix_world
        for (who, J), (x, y), late, lean, grip in zip(self.men.items(), ((.93, 0), (-.97, 0)), (0, 4), (15, 24), (self.bar, self.rail)):
            if go: p = dict(walk(NW)[(i + late) % NW]); p.update(gL=(p['gL'][0] * k, .060, p['gL'][2] * .8), gR=(p['gR'][0] * k, -.060, p['gR'][2] * .8), sy=p['sy'] * .4, py=p['py'] * .6, sp=lean, dz=.02, head=-6 - lean * .3)
            else: p = mg.C_(sp=lean * .45, hy=18 if who == 'front' else -24, head=-2)
            pe.apply(J, p, d, anim, i, ''); q = F @ Vector((x, y, 0))
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
            bpy.context.view_layer.update()
            for sd, g in zip('LR', grip): pe.reach(J, sd, M @ (Vector(g) * Vector((1, .52 if who == 'front' else .55, 1)) + Vector((0, 0, .03))), face @ Vector((-.5, 1 if sd == 'L' else -1, -.5)))
            if alone:
                for o in (*J['meshes'], *J['loose'].children, J['pool'], *J['pool'].children, *(o for g in J['items'].values() for o in g.children)): o.hide_render = True
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ through the works of the units
def ready(unit):
    if unit == 'powderload': px.SETS[unit] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None), ('die', 1, '', None)]; px.TIMES[unit] = {}; px.TWIN[unit] = {10: 9}; px.Mounted = PowderCart; room = CART['room']
    else: px.SETS[unit], px.TWIN[unit], px.TIMES[unit] = table(V[unit])[1]; px.Mounted = Gun; room = V[unit]['room']; bury.SINK[unit] = bury.SINK['cannon']
    px.MOUNTED = (*px.MOUNTED, unit); px.SIZE = .76; px.SW, px.SH, px.SAX, px.SAY = core.fit(*room)


def look(unit, pick=None):
    """What is rendered so far on grass: each direction enlarged, then at the size of the game."""
    import glob; ready(unit); fr = pe.frames_of(unit); rows = []; grass = np.array((98, 128, 58), np.float32)
    for path in sorted(glob.glob(os.path.join(core.OUT, unit + '_[0-7].npz'))):
        z = np.load(path); keys = sorted(z.files, key=int); keys = [k for k in keys if pick is None or int(k) in pick][:10]; cells = []
        for k in keys:
            v = z[k]; rgb, solid_, sh = px.settle(unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], False); t = team_of(rgb) & solid_; rgb = np.where(t[..., None], rgb[..., :1] / 255 * np.array((205, 50, 40)), rgb)
            a = grass * (1 - .42 * np.clip(sh, 0, 1))[..., None]; a = np.where(solid_[..., None], rgb, a); ys, xs = np.where(solid_ | (sh > .09)); cells.append(Image.fromarray(a.astype(np.uint8)).crop((max(0, xs.min() - 4), max(0, ys.min() - 4), xs.max() + 5, ys.max() + 5)))
        if cells: rows.append(cells)
    if not rows: sys.exit('nothing rendered of ' + unit)
    def strip(cells, k): cells = [c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.NEAREST if k >= 1 else Image.LANCZOS) for c in cells]; im = Image.new('RGB', (sum(c.width for c in cells), max(c.height for c in cells)), (98, 128, 58)); x = 0; [(im.paste(c, (x, im.height - c.height)), x := x + c.width) for c in cells]; return im
    big = float(os.environ.get('BIG', 1.5)); parts = [strip(r, big) for r in rows] + [strip([c for r in rows for c in r][:24], .5)]; out = Image.new('RGB', (max(p.width for p in parts), sum(p.height for p in parts)), (98, 128, 58)); y = 0
    for p in parts: out.paste(p, (0, y)); y += p.height
    out.save(os.path.join(core.OUT, 'look_%s.png' % unit)); print('look', unit, out.size)


TEST = dict(powderload='0,3,9', default='0,5,8,12,21,28,38,54,114,120,123,127')
if __name__ == '__main__':
    if UNIT not in (*V, 'powderload'): sys.exit(__doc__)
    if JOB[0] == 'look': look(UNIT, [int(k) for k in JOB[2].split(',')] if len(JOB) > 2 else None)
    elif JOB[0] == 'sheet': ready(UNIT); px.assemble(UNIT)
    else:
        if len(JOB) > 2: os.environ['FR'] = TEST.get(UNIT, TEST['default']) if JOB[2] == 'test' else JOB[2]
        ready(UNIT); px.render_dir(UNIT, int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
