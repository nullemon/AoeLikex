"""The wall, 4 seconds and 12 pictures more on both sides (-12..107).   BL= CAST= HERO_TMP=   python film_wall.py draw <out> wall 13,40,95      W=1920 SAMPLES=96
As in opening_cinema.py (camera, light, elephant); new: stones.npz (own bodies, real falling), the men of tools/film/men in motion, dust born where stones break and strike."""
import sys, os, math, time, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[0:0] = [os.environ['BL'], HERE]; sys.path.append(os.environ.get('MEN8') or os.path.join(HERE, '..', 'men', 'scripts'))
from opening_cinema import *
import opening_stone as OS, opening_cinema as OCi, men8
BLOW = (8, 30, 50); XF = lambda b, pel: pel(78) + 1.35
Alive = next(v for v in vars(OS).values() if isinstance(v, type) and issubclass(v, FI.Tusker) and v is not FI.Tusker)
GIANT = os.environ.get('GIANT', '1') == '1'      # the giant of 2 January 2027 (giant8.py)
if GIANT: import giant8
HZ = float(np.load(os.path.join(HERE, 'giant_way.npz'))['brow'][42][2]) - .12 if GIANT else 2.2      # where the blows sit
ST = dict(np.load(os.path.join(HERE, os.environ.get('STONES') or ('stones8n.npz' if GIANT else 'stones.npz')), allow_pickle=False)); TT = ST['T'].astype(float)
def calm(T, f0=90, k=.80):
    """what lies in the heap comes to rest before the end (each step a little shorter than the last); what still falls goes on falling"""
    hh_ = np.concatenate([np.ptp(ST[k_ + '_V'], axis=1).min(1) / 2 for k_ in ('fr', 'core', 'spl')]); T = T.copy(); S = T.copy(); g_ = np.ones(T.shape[1])
    for f in range(f0, len(T)):
        d = S[f] - S[f - 1]; v = np.linalg.norm(d[:, :3], axis=1) * FPS; low = ((S[f][:, 2] - hh_ < .30) & (v < 5.)) & (d[:, 2] * FPS > -3.) & (np.array(ST['rel']) < f - 6); g_ = np.where(low | (g_ < 1), g_ * k, 1.); q = S[f].copy(); sg = np.sign((S[f][:, 3:] * S[f - 1][:, 3:]).sum(1)); sg[sg == 0] = 1; dq = q[:, 3:] * sg[:, None] - S[f - 1][:, 3:]; T[f, :, :3] = T[f - 1, :, :3] + d[:, :3] * g_[:, None]; r = T[f - 1, :, 3:] + dq * g_[:, None]; T[f, :, 3:] = r / np.linalg.norm(r, axis=1)[:, None]
    return T
TT = calm(TT)


def stone_mat():
    """Old dressed stone; where it is broken lighter, rougher, without the skin of age."""
    n = Mat('oldstone'); r = n.attr('rest'); w = n.attr('wp'); br = n.attr('br', False); ed = n.attr('ed', False); c = n.col('c'); a, b, k = n.noise(r, 1.6, 5, .62), n.noise(r, 9., 6, .68), n.noise(r, 140., 3, .7)
    base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .66, 1.24), n.map(k, .3, .7, .76, 1.24))); base = n.mix(n.map(b, .54, .74, 0, .6), base, '#3b2f27'); base = n.mix(n.map(n.noise(r, 5., 6, .72), .60, .72, 0, .55), base, '#8c8a68')
    st = n.noise(n.v('MULTIPLY', w, (1., 2.6, .10)), 1.5, 5, .62); z = n.node('SeparateXYZ', w).node.outputs[2]; base = n.mix(n.f('MULTIPLY', n.map(st, .50, .68, 0, .62), n.map(z, 2.0, 7.5, .35, 1.)), base, '#33291f')      # rain has run down here
    moss = n.f('MULTIPLY', n.f('MULTIPLY', ed, n.map(n.noise(w, 1.1, 4, .6), .52, .66)), n.map(z, .3, 5., 1., .35)); base = n.mix(moss, base, '#5a5f35')
    if os.environ.get('GRASS', '1') == '1': import green8, stone8; base, more = stone8.wear(n, base, r, w, br, ed, c); base = green8.algae(n, base, w, ed)
    else: more = 0.
    fresh = n.mix(n.map(n.noise(r, 30., 5, .7), .3, .7), '#a98d68', '#d9c4a0'); fresh = n.mix(n.map(n.noise(r, 3., 4, .6), .5, .75, 0, .5), fresh, '#9a7753'); base = n.mix(br, base, fresh); g_ = n.node('NewGeometry', out=1); up = n.node('SeparateXYZ', g_).node.outputs[2]; base = n.mix(n.f('MULTIPLY', n.map(up, .45, .95, 0, .7), n.map(n.noise(w, 7., 4, .6), .35, .6)), base, '#c0a57f')
    pit = n.node('TexVoronoi', Vector=n.v('ADD', r, n.v('SCALE', n.noise(r, 8., 2, out=1), .05)), Scale=30.); gr = n.noise(r, 55., 5, .72); h = n.f('ADD', n.f('MULTIPLY', b, .012), n.f('ADD', n.f('MULTIPLY', k, .0018), n.f('ADD', n.f('MULTIPLY', n.map(pit, 0, .3), .004), n.f('MULTIPLY', n.f('MULTIPLY', gr, br), .020)))); h = n.f('ADD', h, more); return n.set(Base_Color=base, Roughness=.92, Specular_IOR_Level=.22, Normal=n.bump(h, 1., 1.))
def quat(q): w, x, y, z = q.T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], 1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], 1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1)], 1)
def heap(name, k, mat, xw, sel=None):
    V, F, c = ST[k + '_V'].astype(float), ST[k + '_F'], ST[k + '_c'].astype(float); n, m = V.shape[:2]; i = np.arange(n) if sel is None else sel; W_ = V[i] + c[i][:, None]; FF = np.concatenate([F + m * j for j in range(len(i))]); col = np.repeat(ST[k + '_col'][i], m, 0); o = flat_mesh(name, (W_ + [xw, 0, 0]).reshape(-1, 3), FF, mat, dict(rest=(W_ + ST[k + '_off'][i][:, None]).reshape(-1, 3), wp=W_.reshape(-1, 3), br=ST[k + '_br'][i].ravel(), ed=ST[k + '_ed'][i].ravel()), dict(c=col), smooth=True); return o, V[i]
def eye_way(f, xw):
    """the camera of the giant: lower and nearer with every picture after the second blow"""
    sh = float(sm(f, BLOW[1], f1_ := 118)); return V3(xw + 11.2 - 1.75 * sh, -2.3 - .10 * sh, 1.15 - .33 * sh), V3(xw - .2, .10 + .10 * sh, 3.0 + .10 * sh)
def _odd():
    """splinters not drawn: those that would touch somebody (hits8.py), and those that come to rest high on an edge and look as if they hung in the air"""
    import json
    n = int(ST['nfr']) + int(ST['ncore']); q = np.arange(len(ST['rel'])); e = (q >= n) & (ST['rel'] < 100) & (TT[108, :, 2] > .45) & (np.linalg.norm(TT[108, :, :3] - TT[105, :, :3], axis=1) < .05); p = os.path.join(HERE, 'odd8n.json'); return np.r_[q[e], np.array(json.load(open(p)) if os.path.exists(p) else [], int)]
ODD = _odd() if GIANT else np.array([], int)
def track(f): u = float(np.clip(f, 0, 110)); a = int(u); return TT[a]


def far_hill(xw):
    """one soft range far behind the opening"""
    import bpy
    old = set(bpy.data.objects); LA.ridge(0., 90., 62., -420., 420., 4, n=(360, 60))
    for o in set(bpy.data.objects) - old: o.rotation_euler = (0, 0, math.pi / 2); o.location = (xw - 420., 0, 0)
    m = bpy.data.materials.new('dusthill'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.80, .50, .30, 1); e.inputs[1].default_value = float(os.environ.get('HILL', .55)); L.new(e.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0])      # so far away it is only a tone in the air; the name keeps the haze from wiping it out
    for o in set(bpy.data.objects) - old: o.data.materials.clear(); o.data.materials.append(m)
def edge_light(s, xw):
    """the low sun behind the opening: it catches the torn edges and the outline of the giant, not the dust"""
    import bpy, mathutils
    for y in (-3.4, 3.6): l = bpy.data.lights.new('edge', 'AREA'); l.size = 2.2; l.energy = 1500; l.color = (1., .78, .48); o = bpy.data.objects.new('edge', l); s.collection.objects.link(o); o.matrix_world = mathutils.Matrix(look(V3(xw - 7.5, y, 8.5), V3(xw + 1.2, -y * .35, 2.2)).tolist()); o.visible_camera = False; o.visible_volume_scatter = False
def crumbs(f, xw, n=240):
    """grains and small splinters that run down from the torn edges after the third blow; they lie still where they land"""
    if f < BLOW[2] + 3: return
    h = np.random.RandomState(77); t0 = BLOW[2] + 2 + 50 * h.rand(n) ** 1.3; sd = h.choice([-1, 1], n); z0 = h.uniform(2.2, 8.4, n); y0 = .1 + sd * (2.45 + .055 * z0); x0 = h.uniform(-.7, .05, n); v = np.stack([h.uniform(.1, .7, n), -sd * h.uniform(.05, .5, n), h.uniform(-.4, .3, n)], 1); r = np.minimum(.007 * h.gamma(1.6, 1., n) + .006, .038); R_ = OS.rocks(); k = h.randint(12, size=n)
    def at(f_):
        t = np.maximum(f_ - t0, 0) / FPS; land = (v[:, 2] + np.sqrt(v[:, 2] ** 2 + 19.62 * z0)) / 9.81; t = np.minimum(t, land); c = np.stack([xw + x0, y0, z0], 1) + v * t[:, None]; c[:, 2] = np.maximum(c[:, 2] - 4.905 * t * t, .006); c[f_ < t0] = (xw - 30., 0, -5.); return (np.stack([R_[i][0] for i in k]) * r[:, None, None] + c[:, None]).reshape(-1, 3)
    o = flat_mesh('crumbs', at(f), np.concatenate([R_[0][1] + 8 * i for i in range(n)]), plain('crumb', '#a98a60', .95), {}, smooth=False)
    started = np.repeat(f >= t0, 8); a, b = at(f), at(f + 1); b[~started] = a[~started]; mv = Mover(o); mv.to(a, b)


def scene_wall(frames, tmp):
    import bpy, newmen, watch
    f = frames[0]; t = f / FPS; sun = (172., 15.); s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', .15)), clouds=.6, cloudseed=4., power=30.); gpu(s); back(s, .11); s.view_settings.white_balance_temperature = 9000; c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_bounces, c_.volume_biased, c_.volume_step_rate = 6, 3, 10, 4, True, 1.4; c_.use_light_tree = True; s.cycles_curves.shape = 'RIBBONS'; g = np.random.RandomState(8); M = LA.stuffs(); OD.stuffs(M)
    rec = unpack_bull('elephant'); b = bull_for('elephant'); pel = lambda k: float((rec[k]['B'][b.J.index('pelvis')][:3] @ np.append(HIND[0], 1))[0]); k = int(np.clip(f - 12, 0, 94)); xw = pel(78) + 1.35; cl = []
    if os.environ.get('SAY'): print('elephant: pelvis from the wall at', [(q, round(pel(q - 12) - xw, 2)) for q in (56, 70, 90, 106)])
    # ---- the wall
    sm_ = stone_mat(); dq = lambda k: np.hypot(ST[k + '_c'][:, 1] - .1, ST[k + '_c'][:, 2] - HZ); od = dq('orig'); brk = np.where(od < 1.9, BLOW[0], np.where(od < 4.2, BLOW[1], BLOW[2])); po = ST['orig_pid']; when = np.full(int(max(po)) + 1, -99.); when[po] = brk; whole = lambda k: np.array([p_ >= 0 and p_ < len(when) and f < when[p_] for p_ in ST[k + '_pid']])
    if (f < brk).any(): heap('whole', 'orig', sm_, xw, np.flatnonzero(f < brk))
    heap('skin', 'in', sm_, xw, np.flatnonzero(~whole('in'))); heap('outer', 'out', sm_, xw); heap('corestay', 'stc', sm_, xw); n1, n2 = int(ST['nfr']), int(ST['ncore']); A, B = track(f), track(f + 1)
    for nm, kk, a, z in (('fall', 'fr', 0, n1), ('core', 'core', n1, n1 + n2), ('splinter', 'spl', n1 + n2, len(A))):
        i_ = np.flatnonzero(~whole(kk) & ((kk != 'spl') | (f >= ST['rel'][a:z] - 2))); i_ = i_[~np.isin(i_ + a, ODD)]; i_ = i_ if len(i_) else np.array([0]); o, V = heap(nm, kk, sm_, 0., i_); mv = Mover(o); at = lambda q: (np.einsum('nij,nmj->nmi', quat(q[a:z, 3:][i_]), V) + q[a:z][i_, None, :3] + [xw, 0, 0]).reshape(-1, 3); mv.to(at(A), at(B))
    mo = plain('mortar', '#6d5a42', .95, .02, 22); E_ = lambda y, z: np.abs(y - .1) - 2.55 - .055 * z; dark = plain('dark', '#0b0806', 1.)
    for x_, sgn in ((-.055, 1),):      # old mortar deep in the joints of what stands
        y, z = np.arange(-11, 11.01, .10), np.arange(0, 9.3, .10); Y, Z = np.meshgrid(y, z, indexing='ij'); q = np.stack([0 * Y + xw + x_, Y, Z], -1); q[..., 0] += .035 * (speck(q.reshape(-1, 3), 6.).reshape(Y.shape) - .5); F = OC.grid_faces(len(y), len(z)); mid = q.reshape(-1, 3)[F].mean(1); hl = (mid[:, 2] > HZ - 2.75) & (mid[:, 2] < HZ + 1.0) & (np.abs(mid[:, 1] - .1) < 1.15); F = F[((E_(mid[:, 1], mid[:, 2]) > .25) | (f < BLOW[1] + 1) | (GIANT & ~hl & (f < BLOW[2] + 3))) & ~((np.abs(mid[:, 1:2] - np.array([[-6.4, -4.05, 4.35, 6.7]])).min(1) < .14) & (mid[:, 2] > 5.2) & (mid[:, 2] < 6.7))]; flat_mesh('mortar', q, F, mo)
    for y in (-6.4, -4.05, 4.35, 6.7): bx = np.array([(X_, Y_, Z_) for X_ in (xw - .62, xw - .08) for Y_ in (y - .16, y + .16) for Z_ in (5.2, 6.7)]); flat_mesh('slit', bx, np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), dark, smooth=False)
    # ---- the court
    n = Mat('dustcourt'); p = n.node('NewGeometry'); a_, b_ = n.noise(p, .8, 5, .62), n.noise(p, 24., 4, .6); n.set(Base_Color=n.mix(n.map(b_, .4, .7, 0, .5), n.mix(n.map(a_, .35, .65), '#9a7448', '#7d5a36'), '#b9966a'), Roughness=.95, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', a_, .05), n.f('MULTIPLY', b_, .008)), 1., 1.)); x, y = np.arange(-60, 40, .12), np.arange(-26, 26, .12); X, Y = np.meshgrid(x, y, indexing='ij'); p_ = np.stack([X, Y, 0 * X], -1); CF = OC.grid_faces(len(x), len(y)); new = os.environ.get('GRASS', '1') == '1'
    if new: import grass8; mx, my = X.ravel()[CF].mean(1) - xw, Y.ravel()[CF].mean(1); CF = CF[~((mx > .02) & (mx < grass8.X1 - .14) & (my > grass8.Y0 + .14) & (my < grass8.Y1 - .14))]
    flat_mesh('court', np.stack([X, Y, .03 * (speck(p_, .7) - .5) + .014 * (speck(p_, 5.) - .5)], -1), CF, n.m)
    if new: grass8.ground(f, xw, TT, np.r_[np.abs(ST['fr_V']).max(1).mean(1), np.abs(ST['core_V']).max(1).mean(1), np.zeros(len(ST['spl_c']))], BLOW, ST)      # the ground of 1 January 2027; its own random numbers
    R_ = OS.rocks(); k_ = 900; c = np.stack([xw + g.uniform(.1, 9., k_), g.uniform(-8, 8, k_), 0 * g.rand(k_)], 1); z = np.minimum(.010 * g.gamma(1.2, 1., k_) + .004, .05); V = (np.stack([R_[i][0] for i in g.randint(12, size=k_)]) * z[:, None, None] + c[:, None]).reshape(-1, 3); flat_mesh('pebbles', V, np.concatenate([R_[0][1] + 8 * i for i in range(k_)]), plain('peb', '#8d7452', .95), {}, smooth=False)
    # ---- dust: small jets out of the joints at each blow, then from every stone where it breaks loose and where it strikes
    cc = np.concatenate([ST['fr_c'], ST['in_c']]); hh = np.concatenate([np.abs(ST['fr_V']).max(1), np.abs(ST['in_V']).max(1)]); face = cc[:, 0] > -.45; cc, hh = cc[face], hh[face]; dd = np.hypot(cc[:, 1] - .1, cc[:, 2] - HZ)
    def jets(tb, nj, per, reach, sp, m_):
        w = np.exp(-(dd / reach) ** 2); i = g.choice(len(cc), nj, p=w / w.sum()); e = g.rand(nj) < .5; q = cc[i] + np.stack([0 * w[i], np.where(e, g.uniform(-1, 1, nj), g.choice([-1, 1], nj)) * hh[i, 1], np.where(e, g.choice([-1, 1], nj), g.uniform(-1, 1, nj)) * hh[i, 2]], 1); q[:, 0] = xw + .02; v = np.stack([g.gamma(3., sp / 3, nj), g.normal(size=nj) * .35, g.normal(size=nj) * .3], 1); j = np.repeat(np.arange(nj), per); u = g.rand(len(j)) ** 1.4; al = g.uniform(-1, 1, len(j)) * g.uniform(.10, .42, nj)[j]; el = e[i * 0 + np.arange(nj)][j]; q2 = q[j] + g.normal(size=(len(j), 3)) * .012; q2[:, 1] += np.where(el, al, 0); q2[:, 2] += np.where(el, 0, al); nz_ = np.clip(1.6 * speck(np.c_[al * 9, j * 3.7, 0 * al], 1.) - .3, .05, 1.5); st = g.gamma(1.5, .7, nj)[j]; return tb + .035 * dd[i][j] + g.exponential(.07, len(j)), q2, np.stack([v[j, 0] * u * .8, v[j, 1] * .4 + g.normal(size=len(j)) * .10, -g.gamma(2., .32, len(j)) + .1], 1), m_ * nz_ * st * (1.2 - u)
    L = [jets(BLOW[0] / FPS, 150, 110, 1.6, 1.6, .075), jets(BLOW[1] / FPS, 330, 90, 2.1, 2.2, .070)]
    rel, vol = ST['rel'], np.r_[np.prod(np.abs(ST['fr_V']).max(1) * 2, 1), np.prod(np.abs(ST['core_V']).max(1) * 2, 1), np.zeros(len(ST['spl_c']))]; big = np.flatnonzero(vol > .004); vz = np.diff(TT[:, :, :3], axis=0) * FPS; acc = np.linalg.norm(np.diff(vz, axis=0), axis=2)
    if f >= BLOW[1]:
        q, tq, vq, mq = [], [], [], []
        for i in big:
            hits = [int(rel[i]) - 2] + [int(h) + 1 for h in np.flatnonzero(acc[:, i] > 1.6) if h > rel[i] + 1][:5]
            for j, h in enumerate(hits): nn = int(4 + 46 * vol[i] ** .67 * (1.6 if j == 0 else 1.)); w0 = min(1., acc[min(h, 107), i] / 6) if j else 1.; p0 = TT[min(h, 110), i, :3]; r0 = vol[i] ** (1 / 3) * .55; q.append(p0 + [xw, 0, 0] + g.normal(size=(nn, 3)) * r0); tq.append(h / FPS + g.exponential(.09 if j == 0 else .03, nn)); d_ = g.normal(size=(nn, 3)) * [1., 1., .5] * (1.3 * w0) + [0, 0, .35]; vq.append(vz[min(h, 109), i] * .30 + d_); mq.append(np.full(nn, 2.3 * w0))
        L.append(tuple(np.concatenate(e) for e in (tq, q, vq, mq)))
    q = [np.concatenate([e[i] for e in L]) for i in range(4)]; q[1][:, 2] = np.abs(q[1][:, 2]); thin = float(sm(f, 64, 94)); early = f < BLOW[2]; cl.append(Puffs(*q, ((xw - .25, -4.2, -.1), (xw + 3.4, 4.4, 7.2)) if early else ((xw - 5., -7.5, -.15), (xw + 9.5, 7.5, 9.8)), cell=.036 if early else .075, fall=.62, brake=2.6, wind=(.42, -.15, 0), dens=float(os.environ.get('DUST', 1.0)) * (7. if f < BLOW[2] else 7. + (2.5 - 7.) * float(sm(f, 50, 58)) - 1.55 * thin), grow=1.0 if f < BLOW[2] else 1. + .6 * float(sm(f, 50, 58)), tint='#f6e8d2', seed=9)); nt = cl[-1].mat.node_tree; v_ = next(q_ for q_ in nt.nodes if q_.type == 'PRINCIPLED_VOLUME'); at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'density'; m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .060 + (.012 - .060) * float(sm(f, 50, 58)); nt.links.new(at_.outputs[2], m2.inputs[0]); nt.links.new(m2.outputs[0], v_.inputs['Emission Strength']); v_.inputs['Emission Color'].default_value = (1., .80, .56, 1.)
    l = bpy.data.lights.new('rake', 'AREA'); l.size = 5.; l.energy = 5200; l.color = (1., .74, .46); o = bpy.data.objects.new('rake', l); s.collection.objects.link(o); o.matrix_world = __import__('mathutils').Matrix(look(V3(xw + 2.6, -15., 9.5), V3(xw, 1., 2.2)).tolist())
    l = bpy.data.lights.new('fill', 'AREA'); l.size = 6.; l.energy = float(os.environ.get('FILL', 420)); l.color = (1., .84, .66); o = bpy.data.objects.new('fill', l); s.collection.objects.link(o); o.matrix_world = __import__('mathutils').Matrix(look(V3(xw + 12., 3., 6.5), V3(xw, 0., 1.5)).tolist())
    # ---- the men
    only = os.environ.get('MEN'); have = lambda w_: os.path.exists(newmen.TMP + w_ + '.npz') and (not only or w_ in only.split(','))
    for w_, C in watch.MEN.items():
        a = C['act']; x_, y_, phi = a['place'][:3]
        if not have(w_) or (a['kind'] == 'watch') != (f < 67) and not (a['kind'] == 'come' and f >= 53): continue
        if GIANT and w_ in ('a1', 'a3'): continue      # their way at the left lies under the fallen blocks
        if a['kind'] == 'come': x_, y_ = a['place'][0] - a['v'] * 57 / FPS, a['place'][1]
        if GIANT and a['kind'] == 'come': y_ += .32 if y_ > 0 else -.32; y_ += .16 * (y_ > 0) - .3; x_ -= 3.2      # further behind him: the stones are down before they come
        P = np.array(move((xw + x_, y_, .012)) @ rot('z', phi + 90)); mn = newmen.Moving(w_, P); men8.mend(mn, w_); mn.to(f)
        for o in mn.c.all_objects: o.visible_volume_scatter = False if o.type == 'CURVES' else True
    if GIANT and f >= 31: he = giant8.Shown(OS, M, xw); he.to(f); xe_ = xw + giant8.way(he.b)[int(f) + 12][0] - 4.6
    if f > BLOW[2] + 1:      # who comes through
        if not GIANT: rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = Alive(b, rug, art); crew = LA.Troupe(OA.Howdah([r['B'] for r in rec], b.J, dress=.0085), M, 'crew'); blink = lambda q: 1.05 - 1.0 * math.exp(-((q - 88.5) / 1.9) ** 2); T.open = (blink(f), blink(f + 1)); T.to(rec[k], rec[k + 1]); crew.to(min(k, 95))
        A_ = unpack('army'); cloth = [A_['flag%d' % i].astype(float) for i in range(8)]; old = set(bpy.data.collections); col = LA.Column([], cloth, M, men=9); men = sorted((c for c in bpy.data.collections if c not in old), key=lambda c: int((c.name + '.000').split('.')[1])); col.to(min(f, 90)); xe = xe_ if GIANT else pel(k)
        for x in np.arange(xw - 26, xw - 9.5, 1.25):
            for y in np.arange(-5.6, 5.7, 1.0):
                if abs(y) < (1.7 if GIANT else 1.0) and x > xe - 5.5 or 1.4 < abs(y) < 3.6 and x > xw - 13.5 or g.rand() < .08: continue
                q = g.randint(9) if g.rand() > .07 else 9 + g.randint(8); o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = men[q]; o.location = (x + g.normal() * .15 - LA.Column.OWN[q] * f / FPS, y + g.normal() * .12, 0); bpy.context.scene.collection.objects.link(o)
        Kq = unpack('horses'); rd = riders(Kq, dressed=False)
        for i, (x, y) in enumerate(((-5.0, 3.55), (-6.6, -1.75), (-7.9, 4.45), (-9.8, -1.35))): r = rd[i + 1]; e = min(f, 90); tr = LA.Troupe(r, M, 'rd%d' % i); tr.to(e); hx = r.gait.x0 + r.gait.v * (e / FPS - r.gait.t0); [o.__setattr__('location', (xw + x - hx + .9 * (f - 95) / FPS, y - r.gait.y0, 0)) for o in tr.ob]
    G_ = LA.Grove(); [G_.put(('khejri', 'neem')[i % 2], -g.uniform(50, 260), g.uniform(-90, 90), g.uniform(.9, 1.3), g.uniform(0, 6.28), i % 9, 0) for i in range(40)]; (far_hill(xw), edge_light(s, xw), crumbs(f, xw)) if GIANT else None; LA.haze(sun, clear=60. if GIANT else 24., low=420. if GIANT else 70., far=1500. if GIANT else 500.)
    q = f / N; sh = float(sm(f, BLOW[1], N + 10)); at = V3(xw + 11.2 - 1.2 * sh, -2.3 + .6 * sh, 1.15 - .15 * sh); to = V3(xw - .2, .10, 3.0 - .25 * sh); cam.data.lens = 28; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 11. - 2.8 * sh; 
    if GIANT:      # lower, and up to him, so that he fills the picture
        at, to = eye_way(f, xw); cam.data.dof.focus_distance = 11. - 3.9 * sh
        if f >= 60:      # a small warm light only for the living eye
            p = he.eye(f); d = at - p; d /= np.linalg.norm(d); l = bpy.data.lights.new('glint', 'AREA'); l.size = .05; l.energy = .35; l.diffuse_factor = 0.; l.color = (1., .90, .72); l.spread = math.radians(40); o = bpy.data.objects.new('glint', l); s.collection.objects.link(o); o.matrix_world = __import__('mathutils').Matrix(look(p + d * 1.2 + V3(0, 0, .5), p).tolist())
    return s, cam, look(at, to), cl


def card(job):
    """only one picture at a time on the graphics card (two together filled its 8 GB and hung the driver)"""
    if os.environ.get('CPU'): return job()
    import msvcrt
    with open(os.environ.get('CARDLOCK') or os.path.join(OUT, 'card.lock'), 'a+') as h:
        while True:
            try: h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1); break
            except OSError: time.sleep(.5)
        try: job()
        finally: h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)


def part(s):
    """PART=x0,x1,y0,y1 (0..1, y from below) draws only that part"""
    if os.environ.get('PART'): r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['PART'].split(','))
    if os.environ.get('CPU'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['CPU'])


def draw(what, frames):
    d = os.path.join(OUT, what); os.makedirs(d, exist_ok=True)
    for f in frames:
        png = os.path.join(d, '%04d.png' % (f + 12))
        if os.path.exists(png): continue
        t0 = time.time(); tmp = tempfile.mkdtemp(); s, cam, eye, cl = scene_wall([f], tmp); files = []; t1 = time.time()
        for i, c in enumerate(cl): vd = os.path.join(tmp, 'c%d.vdb' % i); c.to(f / FPS, vd); files.append(vd)
        rail(cam, (eye, eye)); s.frame_set(1); s.cycles.seed = f + 50; s.render.motion_blur_shutter = .5; s.render.filepath = png + '.part.png'; part(s); card(lambda: shoot(png)); [os.remove(v) for v in files]; print('picture', f, 'built', round(t1 - t0), 's, all', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    L = []
    for q in sys.argv[4].split(','): a, _, z = q.partition(':'); L += range(int(a), int(z or a) + 1)
    draw(sys.argv[3], L)
