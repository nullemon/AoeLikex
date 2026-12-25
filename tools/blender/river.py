"""Things that move or lie on the ground, each as one sheet of equal cells: the living water, stones in the fords with the
current breaking on them, and loose bits (grass, leaves, pebbles) that ragged the edges between two kinds of ground.

    DENS=2 python3 tools/blender/river.py <workdir> <what> [first] [last]      water | rapids | bits | plants, a range of cells at a time
    DENS=2 python3 tools/blender/river.py <workdir> pack                       joins the finished cells into assets/ground/*.png
The number and size of the cells are also written in js/water.js and js/ground.js. The current runs to the right on the screen.
"""
from ground_tex import *
from ground_tex import OUT, WHAT, SS
import ground_tex as gt
from scenery import rock, paint_stone

FRAMES = 12                      # the water repeats after this many pictures
WW, WH = fit(512, 128)           # one picture of water
RW, RH, RN, RF = *fit(108, 64), 12, 8        # stones: cell size, kinds, pictures of each. 0-3: the stream runs to the right; then two each with it turned (TURN, degrees on the ground, down the screen first)
TURN = (45, 90, -45, -90)
BW, BH, BN = *fit(64, 36), 8                # bits: cell size, how many of each kind
BITS = 'grass dry leaf pebble'.split()


def begin(w, h, samples):
    g = scene(w, h, 0, h); g.hide_render = True; s = bpy.context.scene; s.cycles.samples = samples; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 2))
    gt.W, gt.H, gt.LU, gt.LV = w, h, w / PPU, h / (PPU * .5)


def reduced(w, h):
    a = shot(w, h); k = a[..., 3:] / 255; red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(k)
    rgb = red(a[..., :3] * k) / np.maximum(cov, 1e-4)
    if os.path.exists(TMP): os.remove(TMP)
    return rgb, cov


def sharpen(rgb, m):
    blur = sum(np.roll(rgb, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9; return np.clip(rgb + m * (rgb - blur), 0, 255)


# ------------------------------------------------------------------ water
def river_skin():
    """Silty river water: the colour of its body, a mirror over it, and a sky for the mirror: pale low down, blue above, and the dark far bank at its foot."""
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['IOR'].default_value = 1.55
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.25
    e = r.color_ramp.elements; e[0].position, e[0].color = .0, (*lin('#1d2a18'), 1); e[1].position, e[1].color = 1., (*lin('#5f86a6'), 1)
    for q, c in ((.15, '#3a4a30'), (.31, '#8f9a86'), (.46, '#c9d3cc'), (.62, '#a3bccb')): k = e.new(q); k.color = (*lin(c), 1)
    return m


def water_frame(f):
    """Waves of many lengths. Most run down the stream with their crests across it, in gusts with glassy water between; long smooth
    streaks lie along the current. Each wave makes whole turns in the loop, so the loop closes."""
    gt.N = n = 800; begin(WW, WH, int(os.environ.get('SAMPLES', 5))); bpy.data.objects.remove(bpy.data.objects['rim']); r = np.random.default_rng(5); g = np.arange(n) / n; U, V = np.meshgrid(g, g); h = np.zeros((n, n)); LU, LV = gt.LU, gt.LV
    def field(wide, deep, seed):         # soft wrapped noise, wide along the stream and deep across it, in map units
        q = np.random.default_rng(seed); fu, fv = np.meshgrid(np.fft.fftfreq(n) * n / LU, np.fft.fftfreq(n) * n / LV); a = np.fft.ifft2(np.fft.fft2(q.normal(size=(n, n))) * np.exp(-(fu * wide) ** 2 - (fv * deep) ** 2)).real; return np.clip(.5 + (a - a.mean()) / a.std() * .24, 0, 1)
    gust = np.clip((field(2.2, .9, 90) - .36) * 2.6, .06, 1); streak = field(3.4, .22, 91); bend = field(1.6, 1.0, 92) * 5
    for i in range(90):
        big = i < 14; k = r.uniform(.35, .9) if big else 1.1 * (8.5 / 1.1) ** r.random(); a = r.normal(0, .42 if not big else .7); fu, fv = round(k * math.cos(a) * LU), round(k * math.sin(a) * LV); q = math.hypot(fu / LU, fv / LV)
        if q < .3: continue
        amp = (.0052 if big else .0054) * q ** -1.05; turns = max(1, round(1.15 * math.sqrt(q))); ph = 2 * math.pi * (U * fu + V * fv - turns * f / FRAMES + r.random()) + bend * r.uniform(-1, 1)
        s = np.sin(ph); s = s + .22 * np.cos(2 * ph) if big else s; h += amp * s * (.55 + .45 * gust if big else gust * (1.15 - .6 * streak))
    body = mix(['#16241f', '#1e2f27', '#293828', '#37402a'], field(3.0, .55, 93) * .75 + streak * .25)
    o = soil(h, body, .2); o.data.materials.clear(); o.data.materials.append(river_skin()); rgb, _ = reduced(WW, WH); return sharpen(rgb, .8)


# ------------------------------------------------------------------ stones in the fords
def wet(p, n):
    c = paint_stone(p, n); k = .13 if p[2] < .06 else .34; return (c[0] * k * 1.02, c[1] * k * .97, c[2] * k * .82)


# per kind: stones as (across, away, size)
KINDS = [[(.62, .72, .21), (.95, 1.02, .11), (.80, .34, .09)], [(.55, 1.0, .13), (.86, .56, .17), (1.12, .95, .07)], [(.50, .42, .10), (.62, .78, .12), (.74, 1.14, .09), (1.0, .60, .06)], [(.45, .80, .24), (.74, 1.08, .08)]]


STONES = {}


def rapid(kind, f):
    """Foam in torn patches: it gathers where the stream strikes a stone, slips round both shoulders and is carried off, spreading and thinning until nothing is left."""
    import core
    turn = math.radians(TURN[(kind - 4) // 2]) if kind > 3 else 0; kind = kind if kind < 4 else kind % 2
    if kind not in STONES:                       # the stones themselves never change
        begin(RW, RH, 16); core.rnd.seed(8 + kind)
        for i, (u, v, s) in enumerate(KINDS[kind]): x, y, _ = world(u, v); rock((s, s * .8, s * .95), (x, y), wet, 9, i * 1.3 + kind)
        STONES[kind] = reduced(RW, RH)
    begin(RW, RH, 10); t = f / RF; P = []
    for i, (u, v, s) in enumerate(KINDS[kind]):
        m, k = int(84 * s ** .6), 15; q = np.random.default_rng(int(1e4 * (u + v)) + kind); side = np.sign(q.random(m) - .5); born, off, far, drift = q.random(m), q.beta(1.6, 1.8, m), q.uniform(.55, 1.25, m), q.normal(0, .05, m); gu, gv, size, last = q.normal(0, 1, (m, k)), q.normal(0, 1, (m, k)), q.uniform(.5, 1.35, (m, k)), q.random((m, k))
        for lap in (0, 1):                      # every patch lives for two rounds of the loop
            age = ((born + t + lap) % 2 / 2); near = np.clip(age * 4.2, 0, 1); go = np.clip(age - .14, 0, 1)
            uu = u - s * 1.06 * np.cos(near * 1.75) + go * (2.4 * s + .50) * far; vv = v + side * (s * 1.0 * np.sin(np.clip(near * 1.75, .10, 1.57)) * (.72 + .42 * off) + go * .55 * (off - .55) * (s * 3 + .4)) + drift * go + .025 * np.sin(uu * 11 + 2 * math.pi * t + i)
            fu = uu[:, None] + gu * (.022 + .085 * age[:, None]); fv = vv[:, None] + gv * (.020 + .040 * age[:, None]); du, dv = fu - u, fv - v; fu, fv = u + du * math.cos(turn) + dv * math.sin(turn), v - du * math.sin(turn) + dv * math.cos(turn); r = (.0150 * (1 - age[:, None]) + .0045) * size * (.75 + 1.3 * s); keep = last < (1 - age[:, None]) ** 1.5
            P.append(np.c_[fu[keep], fv[keep], r[keep], (.010 + .020 * (1 - age[:, None]) * size)[keep]])
    P = np.concatenate(P); a = np.linspace(0, 2 * math.pi, 7)[:-1]; n = len(P); q = np.random.default_rng(3)
    ring = np.stack([np.cos(a), np.sin(a)], -1); w = q.uniform(.7, 1.3, (n, 6)); uv = P[:, None, :2] + ring[None] * P[:, None, 2:3] * w[..., None] * (1.4, 1.)
    rim = world(uv[..., 0], uv[..., 1], .004); top = world(P[:, 0], P[:, 1], .004 + P[:, 3]); Vv = np.concatenate([rim, top[:, None]], 1).reshape(-1, 3); o = np.arange(n)[:, None] * 7; F = np.concatenate([np.concatenate([o + k, o + (k + 1) % 6, o + 6], 1) for k in range(6)])
    big_mesh(Vv, F, np.repeat(mix(['#66756a', '#8b998c', '#b4bdb0'], q.random(n)), 7, 0), mat('#ffffff', .8, vcol=True), flat=False); rgb, cov = reduced(RW, RH)
    soft = sum(np.roll(cov, (y, x), (0, 1)) * g for y, x, g in ((0, 0, .60), (0, 1, .12), (0, -1, .12), (1, 0, .08), (-1, 0, .08))); tone = sum(np.roll(rgb * cov, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)) / np.maximum(sum(np.roll(cov, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)), 1e-3); foam = np.round(np.clip(soft * 1.05, 0, .72) * 9) / 9
    srgb, sc = STONES[kind]; hard = sc > .5
    return np.concatenate([np.where(hard, sharpen(srgb, .5), np.where(cov > .3, rgb, tone)), np.where(hard, 1, foam) * 255], -1).clip(0, 255)


# ------------------------------------------------------------------ loose bits along the edges
def bits(kind):
    w = BW * BN; begin(w, BH, 24); n = np.random.default_rng(40 + kind); g = (np.arange(N) + .5) / N; U, V = np.meshgrid(g * BN, g); x = (U % 1 - .5) * 2; y = (V - .5) * 2
    cell = np.floor(U).astype(int); sq = np.array([.62, .30, .72, .20, .46, .70, .36, .25])[cell]; tall = np.array([.50, .26, .42, .20, .46, .34, .32, .20])[cell]
    blob = 1 - np.hypot((x + .1 * np.sin(y * 4 + cell)) / sq, (y + .12) / tall); m = np.clip(blob * 1.7 + (smooth(N, 7, 44 + kind) - .5) * 2.0, 0, 1) ** 2.1      # ever fewer towards the rim
    c = np.clip(smooth(N, 30, 1) * .55 + np.clip(blob * 1.5, 0, 1) * .5 - .08, 0, 1)      # and shorter
    if BITS[kind] == 'grass': blades(26000, .125, .017, ['#4c7a26', '#5c8f2c', '#6fa135', '#86b342', '#a3c258'], c, .6, m, 7)
    elif BITS[kind] == 'dry': blades(20000, .125, .016, ['#6d7a36', '#828a42', '#978f4c', '#a89c5c', '#b5a872'], c, .7, m, 8)
    elif BITS[kind] == 'leaf': leaves(2600, .030, .058, ['#7a5426', '#94682e', '#6a4a22', '#a97c3a', '#b5762f', '#86602c', '#6d7a34'], 9, .05, m * .8)
    else: stones(1100, .014, .060, ['#968970', '#6f6858', '#80604a', '#a3967c', '#565249'], 10, .4, .62, m * .8, apart=.7)
    rgb, cov = reduced(w, BH); L = (rgb @ np.array([.3, .59, .11]))[..., None]; q, k = [(.26, (.87, .84, .73)), (.14, .84), (.10, .75), (.05, .85)][kind]; rgb = (rgb * (1 - q) + L * q) * np.array(k)      # as quiet as the ground they stand on
    return np.concatenate([sharpen(rgb, .55), np.where(cov > .42, 255, 0)], -1)


# ------------------------------------------------------------------ plants and other small things that stand or lie on the land
PW, PH, PN, PV = *fit(64, 56), 8, .707       # one picture, how many of each kind, and how far its middle lies above the lower edge (map units)
PLANTS = 'kans straw meadow herb reed dung clod pads twig'.split()


def tuft(u, v, n, rad, tall, wide, cols, seed, droop=.5, splay=.6, heads=None, flat_=.6):
    """One clump: blades that start close together, each bent three times by its own weight and a little by the wind. heads: (colours, share, length) of feathery plumes."""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * math.pi, n); q = np.sqrt(r.random(n)); bu, bv = np.cos(a) * q, np.sin(a) * q; h = tall * r.uniform(.45, 1.1, n) * (1.08 - .45 * q); plume = r.random(n) < (heads[1] if heads else 0); h = np.where(plume, tall * r.uniform(1.0, 1.35, n), h)
    out = np.stack([bu * splay + r.normal(0, .22, n) + .16, bv * splay + r.normal(0, .22, n)], 1) * (h * np.where(plume, .28, 1.))[:, None]; col = mix(cols, r.random(n)) * r.uniform(.8, 1.15, (n, 1)); w = wide * r.uniform(.7, 1.25, n); f = r.uniform(-.8, .8, n); P, C, T = [], [], np.array([0, .35, .68, 1.])
    for t in T:
        x = u + bu * rad + out[:, 0] * t ** 1.7; y = v + bv * rad * flat_ * 1.5 + out[:, 1] * t ** 1.7; z = h * (t - np.where(plume, .06, droop) * q * t ** 3); k = w * (1 - t ** 2 * .88)
        P += [world(x - np.cos(f) * k, y - np.sin(f) * k, z), world(x + np.cos(f) * k, y + np.sin(f) * k, z)]; C += [col * (.42 + .80 * t)] * 2
    P, C = np.stack(P, 1).reshape(-1, 3), np.stack(C, 1).reshape(-1, 3); o = np.arange(n)[:, None] * 8; big_mesh(P, np.concatenate([np.concatenate([o + i, o + i + 1, o + i + 3, o + i + 2], 1) for i in (0, 2, 4)]), C, mat('#ffffff', .8, vcol=True))
    if heads:                                     # each plume: many short silky hairs round the end of its stalk
        k = np.where(plume)[0]; m = 26; t = r.random((len(k), m)); L = heads[2]; tip = np.stack([u + bu * rad + out[:, 0], v + bv * rad * flat_ * 1.5 + out[:, 1], h * (1 - .06 * q)], 1)[k][:, None]; d = np.stack([out[k, 0] * .5 + .10, out[k, 1] * .5, h[k] * .8], 1); d = (d / np.linalg.norm(d, axis=1, keepdims=True))[:, None]
        c = tip + d * (t[..., None] - .25) * L; e = r.normal(0, 1, (len(k), m, 3)) * (.030 * np.sin(np.clip(t + .1, 0, 1) * math.pi) + .006)[..., None]; e += d * .035; c, e = c.reshape(-1, 3), e.reshape(-1, 3); s = r.normal(0, .006, c.shape)
        Q = np.stack([c - s, c + s, c + e], 1).reshape(-1, 3); cc = np.repeat(mix(heads[0], r.random(len(c))), 3, 0); big_mesh(world(Q[:, 0], Q[:, 1], Q[:, 2]), np.arange(len(Q)).reshape(-1, 3), cc, mat('#ffffff', .9, vcol=True))


def lump(u, v, s, col, seed, flat_=.5, z=0., dent=.12):
    r = np.random.default_rng(seed); t, g = np.meshgrid(np.linspace(0, math.pi * .62, 6), np.linspace(0, 2 * math.pi, 12)[:-1], indexing='ij'); q = 1 + r.normal(0, dent, t.shape); q[0] = 1
    P = world(u + np.sin(t) * np.cos(g) * s * q, v + np.sin(t) * np.sin(g) * s * q * .9, z + np.maximum(0, np.cos(t) + .12) * s * flat_ * q); n = 11; f = [(a * n + b, (a + 1) * n + b, (a + 1) * n + (b + 1) % n, a * n + (b + 1) % n) for a in range(5) for b in range(n)]
    big_mesh(P.reshape(-1, 3), f, np.repeat(np.array(lin(col))[None], P.size // 3, 0) * r.uniform(.85, 1.1, (P.size // 3, 1)), mat('#ffffff', .9, vcol=True), flat=dent > .1)


def scale_(cols, k): return ['#%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * k) for i in (1, 3, 5)) for c in cols]
GREENS = scale_(['#5d7230', '#70853a', '#839647', '#9aa658'], .84); STRAW = scale_(['#857e52', '#9c9666', '#b2aa7c', '#868a58'], .90); RUSH = scale_(['#55692f', '#6a7a3a', '#7d8644', '#93894c'], .82)


def plants(kind):
    w = PW * PN; begin(w, PH, 20); bpy.context.scene.objects['Plane'].hide_render = False; bpy.data.objects['rim'].data.use_shadow = False; name = PLANTS[kind]; r = np.random.default_rng(300 + kind); cw = PW / PPU
    for k in range(PN):
        U, V = (k + .47) * cw, PV; sd = kind * 1000 + k * 40; spot = lambda a, b: (U + r.normal(0, a), V + np.clip(r.normal(0, b), -2 * b, 2 * b))
        if name == 'kans':
            for j in range(2 + k % 3): u, v = (U, V) if j == 0 else spot(.22, .16); tuft(u, v, 90 - 20 * j, .085, (.62 - .09 * j) * r.uniform(.85, 1.1), .0095, RUSH, sd + j, .75, .75, (['#a49a80', '#c9c0a6', '#ded8c4'], .09 + .02 * (k % 3), .20))
        elif name == 'straw':
            for j in range(4 + k % 4): u, v = spot(.19, .15); tuft(u, v, 34, .055, r.uniform(.22, .42), .0080, STRAW, sd + j, .75, .62)
        elif name == 'meadow':
            for j in range(9 + 2 * (k % 4)): u, v = spot(.21, .20); tuft(u, v, 30, .075, r.uniform(.10, .19), .010, GREENS, sd + j, .5, .7)
        elif name == 'herb':
            for j in range(5 + k % 4):
                u, v = spot(.19, .18); n = 9; a = np.linspace(0, 6.28, n + 1)[:-1] + r.random(); L = r.uniform(.05, .085); c = mix(scale_(['#4c6a34', '#5d7a3e', '#6f8448'], .8), r.random(n)); P = np.stack([world(u + np.cos(a + da) * L * q, v + np.sin(a + da) * L * q, z) for da, q, z in ((0, .1, .02), (-.33, .6, .055), (0, 1, .035), (.33, .6, .055))], 1); quad_mesh(P, c, mat('#ffffff', .7, vcol=True))
                if k >= 3 and j < 4:
                    for _ in range(3): q = spot(.02, .02); fu, fv = u + r.normal(0, .05), v + r.normal(0, .05); z = r.uniform(.07, .12); rod(tuple(world(u, v)), tuple(world(fu, fv, z)), .004, mat('#5a6a34', .8), seg=4); ball(.0135, mat('#c9a23a' if k % 2 else '#cfcab8', .7), None, tuple(world(fu, fv, z)), (1, 1, .6), seg=6)
            tuft(U, V, 40, .2, .10, .009, GREENS, sd + 30, .5, .6)
        elif name == 'reed':
            for j in range(3 + k % 3): u, v = spot(.20, .13); tuft(u, v, 26, .075, r.uniform(.42, .68), .0115, scale_(['#5b7338', '#6d8242', '#7e8a4a', '#8f8450'], .8), sd + j, .55, .45)
        elif name == 'dung':
            if k < 5:
                for j in range(1 + k % 3): u, v = spot(.12, .12); s = r.uniform(.045, .07); [lump(u + r.normal(0, .015), v + r.normal(0, .015), s * (1 - .28 * i), ['#40301e', '#4c3a26', '#5a4a34'][(k + i) % 3], sd + j * 5 + i, .28, i * .012, .06) for i in range(3)]
            else:                                 # hoof prints: small twin hollows pressed into the ground, two by two
                for j in range(6):
                    u, v = U - .36 + j * .14, V + (.07 if j % 2 else -.07) + r.normal(0, .02)
                    for e in (-1, 1): a = np.linspace(0, 6.28, 9)[:-1]; P = world(u + np.cos(a) * .030, v + e * .017 + np.sin(a) * .013, .003); big_mesh(np.concatenate([P, world(u, v + e * .017, .003)[None]]), [(i, (i + 1) % 8, 8) for i in range(8)], np.tile(np.array(lin('#3a2a1a')), (9, 1)), mat('#ffffff', 1., vcol=True))
        elif name == 'clod':
            for j in range(12 + 3 * (k % 4)): u, v = spot(.20, .20); lump(u, v, .010 + .040 * r.random() ** 2.6, ['#6e5437', '#7c6040', '#6a6152', '#7d7464', '#5c4a35'][int(r.integers(5))], sd + j, .7)
        elif name == 'pads':
            n = 7 + 2 * (k % 4); R0 = []
            for j in range(60):
                if len(R0) >= n: break
                u, v = spot(.20, .24); s = r.uniform(.028, .072)
                if any(math.hypot(u - a, v - b) < (s + c) * .93 for a, b, c in R0): continue
                R0.append((u, v, s)); a0 = r.uniform(0, 6.28); a = a0 + np.linspace(.18, 6.10, 18); c = np.array(lin(scale_(['#5a7442', '#4d683a', '#6d7a42', '#7c7340'], .72)[int(r.choice(4, p=[.4, .35, .17, .08]))])); P = np.concatenate([world(u, v, .008)[None], world(u + np.cos(a) * s * .9, v + np.sin(a) * s * .9, .008), world(u + np.cos(a) * s, v + np.sin(a) * s, .017)]); f = [(0, i + 1, i + 2) for i in range(17)]
                big_mesh(P[:19], f, np.concatenate([c[None] * .7, np.tile(c, (18, 1)) * np.where(np.arange(18) % 3, 1, 1.16)[:, None]]), mat('#ffffff', .95, vcol=True)); quad_mesh(np.stack([P[1:18], P[2:19], P[20:37], P[19:36]], 1), np.tile(c * 1.3, (17, 1)), mat('#ffffff', .95, vcol=True))
            if k % 4 == 1:
                for a, b, c in R0[:2]:
                    for j in range(14): e = j * 2.4; t = .35 + .8 * (j / 14); ball(.018, mat(['#d2cbb8', '#c9b3ae'][j % 5 == 0], .6), None, tuple(world(a + math.cos(e) * .03 * (1.2 - t), b + math.sin(e) * .03 * (1.2 - t), .02 + .030 * t)), (.5, .5, 1.1), seg=6)
        else:
            for j in range(7 + k % 4):
                u, v = spot(.20, .18); a, L = r.uniform(0, 6.28), r.uniform(.06, .22); tube([tuple(world(u + math.cos(a) * L * t, v + math.sin(a) * L * t, .012 + .012 * math.sin(t * 7 + j))) for t in (-.5, -.15, .2, .5)], [.007, .007, .006, .003], mat(['#5a4632', '#6e5a42', '#4a3a2a'][j % 3], .9), seg=5)
            m = 46; a = r.uniform(0, 6.28, m); u, v = U + r.normal(0, .2, m), V + r.normal(0, .2, m); s = r.uniform(.018, .034, m); P = np.stack([world(u + np.cos(a + e) * s * q, v + np.sin(a + e) * s * q, z) for e, q, z in ((0, 1, .006), (1.57, .42, .016), (3.14, 1, .008), (4.71, .42, .014))], 1); quad_mesh(P, mix(scale_(['#7a5426', '#94682e', '#6a4a22', '#8c7a3c', '#a07a40'], .72), r.random(m)), mat('#ffffff', .8, vcol=True))
    rgb, cov = reduced(w, PH); c = cov[..., 0]; solid = c > .80; lum = rgb.mean(-1); solid |= (c > .5) & (lum > 26); shade_ = np.clip(np.round(c * 6) / 6 * .8, 0, .5) * (c > .12)
    if name in ('dung',): solid &= c > .5
    out = np.where(solid[..., None], sharpen(rgb, .7), 0); out = np.where(solid[..., None], out, np.array([14, 18, 8.])); return np.concatenate([out, np.where(solid, 255, shade_ * 255)[..., None]], -1)


def flat(im, n):
    """n colours for the whole sheet, so nothing flickers between two pictures."""
    a = np.array(im); vis = a[a[..., 3] > 0] if a.shape[-1] == 4 else a.reshape(-1, 3); step = max(1, len(vis) // 400000)
    pal = Image.fromarray(vis[::step, :3][None].copy()).quantize(n, method=Image.MEDIANCUT, kmeans=2); q = Image.fromarray(a[..., :3].copy()).quantize(palette=pal, dither=0)
    if a.shape[-1] == 3: return q
    return Image.fromarray(np.dstack([np.array(q.convert('RGB')), a[..., 3]]))


def pack():
    def seam(a):         # the very edge of the patch catches a stray light: blend it away where the water repeats
        if a.shape[-1] == 3: a[0] = (a[1] + a[-2]) / 2; a[-1] = (a[0] + a[-2]) / 2
        return a
    cell = lambda n: seam(np.load(os.path.join(OUT, n + '.npy'))).clip(0, 255).astype(np.uint8); to = os.environ.get('TO') or os.path.join(ROOT, 'assets', 'ground')
    def silver(a):       # the sky glints in drifting patches, elsewhere the water stays dark and calm
        h, w = a.shape[1] if a.ndim == 4 else a.shape[0] // FRAMES, a.shape[-2]; z = np.random.default_rng(12).normal(size=(h, w)); fy, fx = np.fft.fftfreq(h)[:, None] * h, np.fft.fftfreq(w)[None] * w
        g = np.real(np.fft.ifft2(np.fft.fft2(z) * np.exp(-(fx / 9) ** 2 - (fy / 7) ** 2))); g = np.clip(g / g.std() - .15, 0, 1.6); g = np.tile(g, (FRAMES, 1))[..., None]
        m = a.mean((0, 1)); d = (a - m) * 1.35; L = a.mean(-1, keepdims=True) - m.mean(); return np.clip(m * (.90, 1.02, 1.03) + d + np.clip(L - 3, 0, 60) * (1.7, 2.1, 2.2) * (.5 + 1.35 * g), 0, 255)
    have = lambda n: os.path.exists(os.path.join(OUT, n + '.npy'))
    if have('water_%d' % (FRAMES - 1)): flat(Image.fromarray(silver(np.concatenate([cell('water_%d' % f) for f in range(FRAMES)]).astype(np.float32)).astype(np.uint8)), 28).save(os.path.join(to, 'water.png'), optimize=True)
    if have('rapids_%d' % (RN * RF - 1)): save_png(flat(Image.fromarray(np.concatenate([np.concatenate([cell('rapids_%d' % (k * RF + f)) for f in range(RF)], 1) for k in range(RN)])), 48), os.path.join(to, 'rapids.png'))
    if have('bits_%d' % (len(BITS) - 1)): save_png(flat(Image.fromarray(np.concatenate([cell('bits_%d' % k) for k in range(len(BITS))])), 90), os.path.join(to, 'bits.png'))
    if have('plants_%d' % (len(PLANTS) - 1)): save_png(flat(Image.fromarray(np.concatenate([(np.load(os.path.join(OUT, 'plants_%d.npy' % k)) * ((.95, .95, .76, 1) if k == 1 else 1)).clip(0, 255).astype(np.uint8) for k in range(len(PLANTS))])), 120), os.path.join(to, 'plants.png'))


if __name__ == '__main__':
    if WHAT == 'pack': pack()
    else:
        make = dict(water=(water_frame, FRAMES), rapids=(lambda k: rapid(k // RF, k % RF), RN * RF), bits=(bits, len(BITS)), plants=(plants, len(PLANTS)))[WHAT]; a, b = (int(x) for x in (sys.argv[3:] + ['0', str(make[1] - 1)][len(sys.argv) - 3:])[:2])
        for k in range(a, b + 1): im = make[0](k); np.save(os.path.join(OUT, '%s_%d.npy' % (WHAT, k)), im.astype(np.float32)); print('done', WHAT, k, im.shape)
