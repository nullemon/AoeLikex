"""The game's panel: carved teak and bronze borders, buttons and icons, modelled and lit like the soldiers and buildings.

    python3 tools/blender/panel.py assets/ui all          every picture
    python3 tools/blender/panel.py <outdir> frame         one of them (see PARTS and ICONS at the end)

Everything is drawn at 2 picture pixels per screen pixel. Borders are cut in nine by css/game.css: their straight runs repeat,
so each run holds a whole number of ornaments. Ornament of the period: lotus petals and rosettes, leaf vine, beads, cable, chequer.
"""
from core import *
from core import OUT, WHAT, TMP
import core as pa

PP = 90.                         # picture pixels per model unit on the carved boards
FACE = (60, 0, 45)               # turned to the camera
pa.INK = .5
V = Vector

TEAK, TEAK_D, TEAK_L = '#6e4022', '#4c2a15', '#94602f'
BRONZE, BRONZE_L, BRONZE_D = '#93632a', '#c08a3a', '#4a3014'
IVORY, LAC, JADE = '#d8c594', '#7c1e14', '#2f5c4a'
# On the boards one unit is one pixel, on the icons it is the size of the thing itself, so the grain differs.
wood = lambda c=TEAK: mat(c, .65, 0, .5, .12, 0, (.25, 2.2, 1))
bronze = lambda c=BRONZE: mat(c, .36, .4, .22, .16)
lac = lambda c=LAC: mat(c, .3, 0, .15, .1)
plain = lambda c, r=.7: mat(c, r, 0, .2, 12, .2)


def stage(w, h, ppu=PP, ay=None):
    g = scene(w, h, w / 2, h / 2 if ay is None else ay, ppu); g.hide_render = True; bpy.data.objects.remove(g)
    s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1


def board(w=0, h=0, rot=(0, 0, 0)):
    """A drawing board facing the camera. Children use picture pixels: x right, y up, z towards the viewer, from the lower left corner."""
    a = joint(); a.rotation_euler = [R(x) for x in FACE]
    b = link(bpy.data.objects.new('b', None), a, (-w / 2 / PP, -h / 2 / PP, 0), rot); b.scale = (1 / PP,) * 3
    return b


def picture(name, w, h, colours=72, crop=None, shadow=False, solid=False):
    a = deepen(shot(w, h), w, h); c = a[..., 3:] / 255
    red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(c); rgb = red(a[..., :3] * c) / np.maximum(cov, 1e-4); cov = cov[..., 0]
    if solid: s = np.ones(cov.shape, bool); f = rgb; b = sum(np.roll(rgb, d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0))) / 4; rgb = np.clip(f + .5 * (f - b), 0, 255)
    else: rgb, s = crisp(rgb, cov)
    if crop: x, y, cw, ch = crop; rgb, s = rgb[y:y + ch, x:x + cw], s[y:y + ch, x:x + cw]
    q = Image.fromarray(rgb.astype(np.uint8)); px = Image.fromarray(rgb[s].astype(np.uint8).reshape(1, -1, 3)).quantize(colours, method=Image.MEDIANCUT, kmeans=2)
    q = np.array(q.quantize(palette=px, dither=0).convert('RGB')); out = np.zeros((*s.shape, 4), np.uint8)
    if shadow:
        for dy, dx, al in ((3, 3, 70), (2, 2, 120), (1, 1, 150)): out[np.pad(s, ((dy, 0), (dx, 0)))[:s.shape[0], :s.shape[1]], 3] = al
    out[s, :3] = q[s]; out[s, 3] = 255; im = Image.fromarray(out); save_png(im, os.path.join(OUT, name + '.png')); print(name, im.size, os.path.getsize(os.path.join(OUT, name + '.png')))
    if os.path.exists(TMP): os.remove(TMP)
    if os.path.exists(TMP[:-3] + 'exr'): os.remove(TMP[:-3] + 'exr')
    return im


# ------------------------------------------------------------------ carving
def leaf(p, at, ang, l, w, m, h=2.5, z=0., rib=.35, tip=1.5, lift=0.):
    """A pointed, domed leaf or lotus petal lying on the board, its base at `at`."""
    n, k = 9, 6; v, f = [], []; c, s = math.cos(R(ang)), math.sin(R(ang))
    for i in range(n + 1):
        t = i / n; hw = w / 2 * (math.sin(math.pi * t ** .8) ** .75 if t < 1 else 0) + (.12 * w * (1 - t) if t < .3 else 0)
        for j in range(-k, k + 1):
            u = j / k; x, y = t * l, u * hw; q = h * (1 - u * u) ** .6 * math.sin(math.pi * min(1, t * .9 + .12)) ** .5 * (1 - rib * math.exp(-(u * 5) ** 2)) + lift * t
            v.append((at[0] + x * c - y * s, at[1] + x * s + y * c, z + q))
    r = 2 * k + 1
    for i in range(n):
        for j in range(2 * k): f.append((i * r + j, (i + 1) * r + j, (i + 1) * r + j + 1, i * r + j + 1))
    return mesh(v, f, m, p)


def slab(p, x0, y0, x1, y1, r, z, m, bev=3., bottom=-6., dish=0.):
    """Raised plate with round corners and a sloped edge; dish>0 hollows the middle."""
    def ringof(i, zz):
        q = []; rr = max(.5, r - i)
        for cx, cy, a in ((x1 - i - rr, y1 - i - rr, 0), (x0 + i + rr, y1 - i - rr, 90), (x0 + i + rr, y0 + i + rr, 180), (x1 - i - rr, y0 + i + rr, 270)):
            q += [(cx + rr * math.cos(R(a + b)), cy + rr * math.sin(R(a + b)), zz) for b in range(0, 91, 15)]
        return q
    rings = [ringof(0, bottom), ringof(0, z - bev), ringof(bev * .3, z - bev * .3), ringof(bev, z)]
    if dish: rings += [ringof(bev * 2, z), ringof(bev * 2.6, z - dish)]
    n = len(rings[0]); v = [q for g in rings for q in g]; f = []
    for i in range(len(rings) - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    f.append(tuple(range(len(v) - n, len(v)))); return mesh(v, f, m, p, smooth=False)


def rim(p, x0, y0, x1, y1, r, z, rad, m):
    q = []
    for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        q += [(cx + r * math.cos(R(a + b)), cy + r * math.sin(R(a + b)), z) for b in range(0, 91, 15)]
    return tube(q, rad, m, p, 8, True)


def beads(p, a, b, n, r, m, z=0., gap=0.):
    """n beads filling the run from a to b exactly, so the run repeats."""
    for i in range(n):
        t = (i + .5) / n; ball(r, m, p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z), (1, 1, .8), seg=10)


def rosette(p, x, y, r, z=0., n=8, m=None, m2=None, eye=None):
    m, m2, eye = m or bronze(BRONZE_L), m2 or bronze(BRONZE_D), eye or lac()
    for k in range(n): leaf(p, (x, y), 360 / n * (k + .5), r, r * 2.5 / n * 1.35, m2, r * .16, z)
    for k in range(n): leaf(p, (x, y), 360 / n * k, r * .92, r * 2.3 / n * 1.3, m, r * .22, z + r * .1)
    ball(r * .27, eye, p, (x, y, z + r * .28), (1, 1, .7)); tube(ringpts(r * .29, r * .29, z + r * .3, n=16, cx=x, cy=y), r * .055, m, p, 6, True)


def vine(p, x0, x1, y, amp, waves, z, m, ml, r=1.5, size=1.):
    """A creeper in waves with a leaf and a bud in each bend."""
    L = (x1 - x0) / waves; N = waves * 16 + 1; pt = lambda i: (x0 + L * i / 16, y + amp * math.sin(2 * math.pi * i / 16), z)
    tube([pt(i) for i in range(-2, N + 2)], r, m, p, 6)
    for w in range(waves):
        for half in (0, 1):
            sg = 1 if half == 0 else -1; bx = x0 + L * (w + .25 + .5 * half)
            q = [(bx - L * .16, y + sg * amp * .75, z), (bx - L * .02, y + sg * amp * .1, z + 1), (bx + L * .07, y - sg * amp * .45, z + 1)]
            tube([V(a) for a in q], r * .7, m, p, 5)
            leaf(p, q[2][:2], -sg * 70, amp * 1.25 * size, amp * .95 * size, ml, 2.6, z)
            leaf(p, (bx + L * .02, y - sg * amp * .05), -sg * 5, amp * 1.15 * size, amp * .75 * size, ml, 2.2, z)
            leaf(p, (bx - L * .03, y - sg * amp * .05), 180 + sg * 40, amp * 1.0 * size, amp * .7 * size, ml, 2.2, z)


# ------------------------------------------------------------------ the pieces
def teak():
    """Dark planks for the background; they repeat both ways."""
    W, H, PL, M = 512, 192, 64, 12; g = np.random.default_rng(5)
    def noise(w, h, fx, fy):    # smooth noise that wraps round
        a = np.fft.fft2(g.standard_normal((h, w))); x, y = np.abs(np.fft.fftfreq(w) * w), np.abs(np.fft.fftfreq(h) * h)
        a *= np.exp(-(x[None] / fx) ** 2 - (y[:, None] / fy) ** 2); b = np.real(np.fft.ifft2(a)); return b / b.std()
    hh, col = np.zeros((H, W)), np.zeros((H, W, 3))
    for k in range(H // PL):
        y = np.arange(PL)[:, None]; warp = noise(W, PL, 3, 2); ring = np.sin(y * .42 + warp * 2.6 + k * 2); fine = noise(W, PL, 9, 26); pore = np.clip(noise(W, PL, 26, 32) - 1.3, 0, 2)
        edge = np.minimum(y, PL - 1 - y); groove = np.exp(-(edge / 1.6) ** 2)
        hh[k * PL:(k + 1) * PL] = ring * .35 + fine * .28 - pore * .8 - groove * 5
        t = np.clip(.5 + .2 * ring + .13 * fine + .06 * noise(W, PL, 2, 1) - .25 * pore, 0, 1)[..., None] * (1 - .75 * groove[..., None])
        a, b = [np.array(lin(c)) for c in (('#24140b', '#4d2f1b'), ('#28170c', '#533420'), ('#21120a', '#48291a'))[k % 3]]; col[k * PL:(k + 1) * PL] = a + (b - a) * t
    hh = np.pad(hh, M, 'wrap'); col = np.pad(col, ((M, M), (M, M), (0, 0)), 'wrap'); h, w = hh.shape
    stage(w, h); b = board(w, h); yy, xx = np.mgrid[0:h, 0:w]
    v = np.stack([xx + .5, h - yy - .5, hh], -1).reshape(-1, 3); i = (yy * w + xx)[:-1, :-1].ravel()
    mesh(v.tolist(), [(int(q), int(q + w), int(q + w + 1), int(q + 1)) for q in i], mat('#ffffff', .6, vcol=True), b, cols=col.reshape(-1, 3).tolist())
    picture('teak', w, h, 40, (M, M, W, H), solid=True)


def run_of(p, L, T, kind):
    """One straight run of a border, L long, its outer edge at y=T and its inner edge at y=0."""
    if kind == 'frame':
        box(L + 4, T - 4, 6, (L / 2, T / 2, -3), wood(), p)
        rod((-1, T - 4, 1), (L + 1, T - 4, 1), 3.6, bronze(), p); rod((-1, T - 9.5, .5), (L + 1, T - 9.5, .5), 1.3, bronze(BRONZE_D), p)
        rod((-1, 9.5, .5), (L + 1, 9.5, .5), 1.3, bronze(BRONZE_D), p); beads(p, (0, 5.5), (L, 5.5), int(L // 8), 3.4, bronze(BRONZE_L), 1); rod((-1, 1.4, 0), (L + 1, 1.4, 0), 1.6, bronze(BRONZE_D), p)
        vine(p, 0, L, T / 2 + .2, 5.4, int(L // 48), .8, wood(TEAK_L), bronze(BRONZE_L))


def frame():
    """Border of the large sheets: 20 screen px wide, run of 48."""
    C, L = 40, 96; W = 2 * C + L; stage(W, W); b = board(W, W)
    for at, rot in (((C, W - C), 0), ((W - C, W - C), -90), ((W - C, C), 180), ((C, C), 90)):
        run_of(link(bpy.data.objects.new('r', None), b, (*at, 0), (0, 0, rot)), L, C, 'frame')
    for x in (0, W - C):
        for y in (0, W - C):
            slab(b, x + 1, y + 1, x + C - 1, y + C - 1, 5, 5, wood(TEAK_D), 3, -8); rim(b, x + 4, y + 4, x + C - 4, y + C - 4, 4, 5, 2.4, bronze()); rosette(b, x + C / 2, y + C / 2, 13.5, 5)
    picture('frame', W, W, 80)


def rail():
    """Frieze of lotus petals along the top of the panel: 12 screen px high, repeats every 48."""
    L, T, M = 96, 24, 24; W = L + 2 * M; stage(W, T); b = board(W, T); box(W + 9, T, 4, (W / 2, T / 2, -5), wood(TEAK_D), b)
    rod((-9, 21.2, 0), (W + 9, 21.2, 0), 3, bronze(), b); rod((-9, 1.6, -1), (W + 9, 1.6, -1), 1.8, bronze(), b)
    for i in range(-1, W // 16 + 2):
        x = i * 16 + 8; leaf(b, (x + 8, 18.5), -90, 14, 11, wood(TEAK_L), 2, -3); leaf(b, (x, 18.8), -90, 15.5, 13.5, bronze(BRONZE_L), 3.4, -2); ball(1.9, lac(), b, (x + 8, 5.2, -1), seg=8)
    picture('rail', W, T, 48, (M, 0, L, T), solid=True)


def moulding():
    """Beads between two rods, under the top bar: 7 screen px high, repeats every 32."""
    L, T, M = 64, 14, 16; W = L + 2 * M; stage(W, T); b = board(W, T); box(W + 9, T, 4, (W / 2, T / 2, -5), wood(TEAK_D), b)
    for y, r in ((12, 1.9), (1.8, 1.9)): rod((-9, y, 0), (W + 9, y, 0), r, bronze(), b)
    beads(b, (0, 7), (W, 7), W // 8, 3.1, bronze(BRONZE_L)); picture('moulding', W, T, 32, (M, 0, L, T), solid=True)


def slot():
    """Sunk frame round a picture: 5 screen px of bronze with nails in the corners; the middle is open."""
    W, C = 72, 14; stage(W, W); b = board(W, W)
    for at, rot in (((0, W), 0), ((W, W), -90), ((W, 0), 180), ((0, 0), 90)):
        p = link(bpy.data.objects.new('r', None), b, (*at, 0), (0, 0, rot)); box(W - 6, 8, 5, (W / 2, -5, -3), wood(TEAK_D), p)
        rod((5, -3, 0), (W - 5, -3, 0), 2.6, bronze(), p); rod((8, -9, -1.5), (W - 8, -9, -1.5), 1.2, bronze(BRONZE_D), p)
    for x in (6, W - 6):
        for y in (6, W - 6): slab(b, x - 5.5, y - 5.5, x + 5.5, y + 5.5, 3, 2.2, bronze(), 2, -6); ball(2.7, bronze(BRONZE_L), b, (x, y, 2.5), seg=10)
    picture('slot', W, W, 40)


def niche():
    """Frame of the large portrait: beads between two mouldings, small rosettes in the corners; 9 screen px."""
    W, C = 18 * 2 + 64, 18; stage(W, W); b = board(W, W); L = W - 2 * C
    for at, rot in (((C, W - C), 0), ((W - C, W - C), -90), ((W - C, C), 180), ((C, C), 90)):
        p = link(bpy.data.objects.new('r', None), b, (*at, 0), (0, 0, rot)); box(L + 4, C - 2, 5, (L / 2, C / 2, -4), wood(TEAK_D), p)
        rod((-1, C - 3.4, 0), (L + 1, C - 3.4, 0), 3.1, bronze(), p); beads(p, (0, 7.6), (L, 7.6), 8, 3.7, bronze(BRONZE_L), 0); rod((-1, 1.6, -1), (L + 1, 1.6, -1), 1.8, bronze(), p)
    for x in (C / 2, W - C / 2):
        for y in (C / 2, W - C / 2): slab(b, x - 8.6, y - 8.6, x + 8.6, y + 8.6, 4, 3, wood(TEAK_D), 2, -6); rosette(b, x, y, 8.3, 3, 8)
    picture('niche', W, W, 56)


def button(name, body, edge):
    """Raised plate for words: corners of 8 screen px, plain middle that stretches."""
    W = 64; stage(W, W); b = board(W, W); body, edge = body(), edge()
    slab(b, 1, 1, W - 1, W - 1, 8, 2, edge, 3); slab(b, 5.5, 5.5, W - 5.5, W - 5.5, 5, 1, mat('#1a0e07', .9), .5); slab(b, 7, 7, W - 7, W - 7, 5, 5, body, 3.4)
    picture(name, W, W, 40)


def medal():
    """Round button, 44 screen px."""
    W = 88; stage(W, W); b = board(W, W); c = W / 2
    loft([(-6, 42.5, 42.5, c, c), (0, 42.5, 42.5, c, c), (3, 40, 40, c, c)], bronze(BRONZE_D), b, seg=48, sub=3)
    tube(ringpts(39.5, 39.5, 2, n=48, cx=c, cy=c), 3, bronze(), b, 8, True)
    for k in range(28): a = 2 * math.pi * k / 28; ball(2.7, bronze(BRONZE_L), b, (c + 33.6 * math.cos(a), c + 33.6 * math.sin(a), 3), seg=8)
    tube(ringpts(29, 29, 2.6, n=40, cx=c, cy=c), 1.8, bronze(), b, 8, True); loft([(0, 28, 28, c, c), (3, 28, 28, c, c), (4.2, 25, 25, c, c)], wood(TEAK_D), b, seg=40, sub=2)
    picture('medal', W, W, 48)


def cable():
    """Twisted cord that parts the sections of the panel: 6 screen px wide, repeats every 16."""
    W, H, M = 12, 32, 16; T = H + 2 * M; stage(W, T); b = board(W, T); rod((6, -20, -3), (6, T + 20, -3), 3, bronze(BRONZE_D), b)
    for ph in (0, math.pi): tube([(6 + 2.7 * math.cos(ph + 2 * math.pi * y / 32), y, 2.4 * math.sin(ph + 2 * math.pi * y / 32)) for y in np.arange(-20, T + 20, 1.6)], 2.6, bronze(BRONZE_L if ph else BRONZE), b, 8)
    picture('cable', W, T, 32, (0, M, W, H))


def mini():
    """Frame round the map: a diamond opening in a carved board, 252 x 130 screen px. The opening is 240 x 120."""
    W, H = 504, 260; cx, cy, a, d = W / 2, H / 2, 240, 120; stage(W, H); b = board(W, H)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P = lambda x, y: (cx + sx * x, cy + sy * y)
            q = [P(cx - 1, 0), P(cx - 1, cy - 1), P(0, cy - 1), P(0, d), P(a, 0)]; q = q if sx * sy < 0 else q[::-1]
            mesh([(*c, z) for z in (0, -8) for c in q], [tuple(range(5))] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], wood(TEAK_D), b, smooth=False)
            e = V((a, -d)).normalized(); n = V((d, a)).normalized(); at = lambda t, o: P(*(V((0, d)) + e * t + n * o)); Lg = math.hypot(a, d)
            tube([(*at(-4, 2.2), 1), (*at(Lg + 4, 2.2), 1)], 2.8, bronze(), b)
            for i in range(27): ball(2.9, bronze(BRONZE_L), b, (*at((i + .5) * Lg / 27, 8.2), .6), (1, 1, .8), seg=10)
            tube([(*at(6, 13), .4), (*at(Lg - 6, 13), .4)], 1.2, bronze(BRONZE_D), b)
            X, Y = cx - 31, cy - 31; c0 = P(X, Y); rosette(b, *c0, 21, 1, 8); tube(ringpts(24, 24, 1, n=32, cx=c0[0], cy=c0[1]), 1.5, bronze(), b, 6, True)
            f = lambda g: math.degrees(math.atan2(sy * math.sin(R(g)), sx * math.cos(R(g))))
            for pts, lv in (([(X - 22, Y + 8), (X - 42, Y + 15), (X - 66, Y + 8), (X - 84, Y + 13), (X - 104, Y + 17), (X - 122, Y + 15)], ((0, 235, 20), (1, 210, 24), (1, 120, 15), (2, 230, 19), (3, 205, 17), (3, 130, 12), (4, 215, 13), (5, 180, 15))),
                            ([(X + 8, Y - 22), (X + 15, Y - 38), (X + 9, Y - 54), (X + 15, Y - 66)], ((0, 215, 17), (1, 235, 16), (2, 215, 14), (3, 265, 13)))):
                s = spline([(*P(*c), 1.2) for c in pts], 6); tube([V(c) for c in s], [1.9 - 1.1 * i / len(s) for i in range(len(s))], wood(TEAK_L), b, 6)
                for i, g, l in lv: leaf(b, P(*pts[i]), f(g), l, l * .58, bronze(BRONZE_L if i % 2 else BRONZE), 2.8, .6)
    for k in (0, 1):
        for i in (0, 1): rod((-2, 3 + i * (H - 6), 1) if k == 0 else (3 + i * (W - 6), -2, 1), (W + 2, 3 + i * (H - 6), 1) if k == 0 else (3 + i * (W - 6), H + 2, 1), 3, bronze(), b)
    picture('mini', W, H, 80)


def crest():
    """Lotus between two creepers, under the title of a sheet: 260 x 32 screen px."""
    W, H = 520, 64; stage(W, H); b = board(W, H); cx = W / 2
    for sx in (-1, 1):
        pts = [(cx + sx * x, 16 + 9 * math.sin(x / 19) * (1 - x / 330), 0) for x in range(24, 246, 6)]; tube([V(p) for p in pts], [2.4 - 1.5 * i / len(pts) for i in range(len(pts))], bronze(), b, 7)
        for i in range(2, len(pts) - 1, 3):
            up = 1 if (i // 3) % 2 else -1; a = 90 - sx * (90 - up * 58); l = 23 - i * .3; leaf(b, pts[i][:2], a, l, l * .52, bronze(BRONZE_L), 3, 0)
            if up > 0 and i < 26: q = pts[i]; e = (q[0] + sx * 5, q[1] + 15); tube([V(q), V((*e, 1))], 1.1, bronze(), b, 5); ball(3.2, lac(), b, (*e, 1), seg=10)
        ball(3.4, bronze(BRONZE_L), b, (pts[-1][0] + sx * 3, pts[-1][1], 0), seg=10)
    for r, l, m, z in ((84, 34, lac('#74201a'), 0), (62, 42, lac('#963227'), 2), (32, 47, lac('#b4543f'), 4), (0, 50, mat('#d49a76', .5), 6)):
        for s in ((-1, 1) if r else (1,)): leaf(b, (cx, 7), 90 + s * r, l, 17, m, 4.5, z, .3)
    for s in (-1, 1): leaf(b, (cx, 8), 90 + s * 104, 30, 13, bronze(JADE), 3, 1)
    ball(6.5, bronze(BRONZE_L), b, (cx, 9, 6), (1.4, .8, .8)); picture('crest', W, H, 72)


# ------------------------------------------------------------------ icons
def flat(tilt=(0, 0, 0)):
    b = joint(); b.rotation_euler = [R(x) for x in FACE]; return joint(b) if tilt == (0, 0, 0) else link(bpy.data.objects.new('t', None), b, (0, 0, 0), tilt)


def food():
    p = flat((-12, 10, 0)); g = random.Random(3); st, ear, leafm = plain('#b8902f'), plain('#ffca45', .5), plain('#8f9a3a')
    for i in range(26):
        t = (i / 25 - .5) * 2; z = g.uniform(-.12, .16); top = (t * .62, .42 - abs(t) * .16 + g.uniform(-.05, .05), z); bot = (t * -.26, -.78, z * .7); mid = (t * .07, -.22, z * .5)
        s = spline([bot, mid, (t * .36, .15, z), top, (top[0] + t * .22 + .02, top[1] + .02 - abs(t) * .16, z)], 4); tube([V(q) for q in s], .024, st if i % 4 else leafm, p, 5)
        for k in range(9):
            q = s[-1 - k]; ball(.075, ear, p, (q[0] + g.uniform(-.04, .04), q[1] + g.uniform(-.03, .03), q[2] + g.uniform(-.02, .05)), (.8, 1.2, .8), seg=6)
    for k in (-.05, .03): tube(ringpts(.17, .17, 0, n=14), .05, lac('#b03a24'), link(bpy.data.objects.new('r', None), p, (0, -.24 + k, 0), (90, 0, 0)), 6, True)


def wood_i():
    bark, end, core_ = mat('#7a4b2a', .85, 0, .45, 12, .9, (4, .6, 4)), plain('#e0ae6c'), plain('#a86e38')
    for x, z, y0, y1, r in ((-.42, .3, -.86, .8, .3), (.24, .3, -.95, .7, .31), (-.09, .84, -.88, .76, .29)):
        rod((x, y0, z), (x, y1, z), r, bark, seg=14); rod((x, y0 - .012, z), (x, y0, z), r * .88, end, seg=14)
        for q in (.62, .34): tube([V((x + r * q * math.cos(a), y0 - .018, z + r * q * math.sin(a))) for a in np.linspace(0, 6.283, 13)[:-1]], .016, core_, None, 5, True)


def stone_i():
    for w, d, h, loc, rz, c in ((.86, .7, .5, (-.1, .28, .25), 6, '#8c8578'), (.72, .66, .46, (.36, -.52, .23), -8, '#9e9686'), (.6, .56, .42, (.0, -.06, .71), 14, '#aea692'), (.4, .36, .28, (-.5, -.6, .14), 25, '#7f786c')):
        o = box(w, d, h, loc, mat(c, .9, 0, .25, 5, .8), rot=(0, 0, rz), jitter=.05); m = o.modifiers.new('b', 'BEVEL'); m.width = .06; m.segments = 2


def iron_i():
    st = [mat(c, .3, .3, .2, 7, .25) for c in ('#4e5c6a', '#6b7b8b', '#3c4853')]
    def bar(loc, rz, m, L=1.25):
        a, b, h = .25, .16, .28; v = [(s * L / 2 * k, t * w, z) for z, w, k in ((0, a, 1), (h, b, .9)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None, loc, (0, 0, rz), smooth=False); q = o.modifiers.new('b', 'BEVEL'); q.width = .03
    bar((0, -.42, 0), 4, st[0]); bar((.02, .24, 0), -3, st[2]); bar((.0, -.1, .285), 84, st[1], 1.15)


def head(p, x, y, s, skin='#9a5f38', cloth='#b02c22', turban='#d9caa2'):
    q = link(bpy.data.objects.new('h', None), p, (x, y, 0)); q.scale = (s,) * 3; sk, cl, tu = plain(skin, .6), mat(cloth, .8, 0, .2, 6, .3, (3, 1, 1)), mat(turban, .8, 0, .15, 8, .3)
    loft([(-.95, .62, .34), (-.6, .64, .36), (-.4, .5, .3), (-.3, .2, .2)], cl, q, rot=(-90, 0, 0), seg=24); ball(.17, sk, q, (0, -.3, .06), (1, 1.4, 1)); ball(.29, sk, q, (0, .02, .14), (.9, 1.1, .9))
    tube([V((.42 * math.cos(a), -.42 + .16 * math.sin(a) - .1, .34)) for a in np.linspace(3.4, 6.1, 10)], .05, bronze(BRONZE_L), q, 6)
    for k, (r, yy) in enumerate(((.33, .16), (.34, .27), (.27, .38))): tube([V((r * math.cos(a), yy + .05 * math.sin(a + k), .12 + r * .8 * math.sin(a))) for a in np.linspace(0, 6.283, 17)[:-1]], .085, tu, q, 7, True)
    ball(.26, tu, q, (0, .34, .1), (1, .75, 1)); ball(.09, tu, q, (.16, .5, .2))
    for e in (-.1, .1): ball(.035, plain('#1c0f08'), q, (e, .04, .4), seg=6)
    ball(.05, sk, q, (0, -.05, .42), (.8, 1.3, 1), seg=8); tube([V((-.09, -.13, .39)), V((0, -.105, .42)), V((.09, -.13, .39))], .022, plain('#24140b'), q, 5)


def people_i():
    p = flat((-8, 8, 0)); a = link(bpy.data.objects.new('k', None), p, (0, 0, -.6)); head(a, .42, .22, .74, '#84502e', '#c9a253', '#b02c22'); head(p, -.16, -.02, 1.06)


def stop_i():
    p = flat((-14, 12, 0)); loft([(-.1, .84, .84), (.02, .84, .84), (.1, .72, .72), (.13, .3, .3)], lac('#922317'), p, seg=36); tube(ringpts(.82, .82, .04, n=36), .085, bronze(), p, 8, True)
    for k in range(18): a = k * math.pi / 9; ball(.045, bronze(BRONZE_L), p, (.68 * math.cos(a), .68 * math.sin(a), .1), seg=8)
    o = box(.98, .3, .16, (0, 0, .16), plain(IVORY, .5), p); m = o.modifiers.new('b', 'BEVEL'); m.width = .05; m.segments = 2


def sword(p, s=1., rz=0, at=(0, 0, 0)):
    q = link(bpy.data.objects.new('s', None), p, at, (0, 0, rz)); q.scale = (s,) * 3; st = mat('#c9d3dc', .25, .3, .08, 6); w = .12
    v = [(-w, -.3, 0), (0, -.3, .06), (w, -.3, 0), (-w * 1.2, .7, 0), (0, .7, .06), (w * 1.2, .7, 0), (0, 1.0, 0), (0, -.3, -.05), (0, .7, -.05)]
    mesh(v, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 6), (4, 5, 6), (2, 0, 7), (0, 3, 8, 7), (3, 6, 8), (5, 2, 7, 8), (6, 5, 8)], st, q, smooth=False)
    rod((-.26, -.32, 0), (.26, -.32, 0), .06, bronze(BRONZE_L), q); rod((0, -.34, 0), (0, -.66, 0), .06, lac('#6e2417'), q); ball(.1, bronze(BRONZE_L), q, (0, -.72, 0)); return q


def amove_i():
    p = flat((-10, 14, 0))
    for k, c in ((0, '#a42a1a'), (1, '#c0562a')):
        x = -.62 + k * .52; q = [(x, .72), (x + .3, .72), (x + .78, 0), (x + .3, -.72), (x, -.72), (x + .46, 0)]
        mesh([(*a, z) for z in (-.02, -.16) for a in q], [(0, 5, 2, 1)[::1], (5, 4, 3, 2)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], lac(c), p, smooth=False)
    sword(p, .98, -45, (-.08, -.08, .16))


def build_i():
    p = flat((-12, 12, 0)); h = link(bpy.data.objects.new('m', None), p, (.05, .0, .2), (0, 0, 38)); rod((0, -.95, 0), (0, .5, 0), .075, plain('#c08a4c'), h)
    rod((-.42, .5, 0), (.42, .5, 0), .25, mat('#8a5229', .8, 0, .4, 9, .5, (.6, 4, 4)), h, seg=14)
    for x in (-.36, .36): rod((x - .05, .5, 0), (x + .05, .5, 0), .268, bronze(), h, seg=14)
    c = link(bpy.data.objects.new('c', None), p, (0, -.02, -.02), (0, 0, -40)); box(.2, .62, .06, (0, .6, 0), mat('#b9c5cf', .3, .3), c); box(.26, .12, .08, (0, .88, 0), mat('#e4ecf2', .25, .3), c); rod((0, .32, 0), (0, -.72, 0), .09, wood(TEAK_L), c); rod((0, .22, 0), (0, .36, 0), .115, bronze(), c); ball(.12, wood(TEAK_L), c, (0, -.74, 0))


def gather_i():
    g = plain('#8a6a3c'); loft([(0, .74, .74), (.08, .7, .7), (.2, .34, .34), (.24, .1, .1)], mat('#7f8a42', .9, 0, .4, 6, .5), None, seg=20)
    for k in range(9): a = k * 2 * math.pi / 9; ball(.12, mat('#b9b0a0', .9, 0, .3, 6), None, (.68 * math.cos(a), .68 * math.sin(a), .08), (1, 1, .7), seg=8)
    rod((0, 0, .1), (0, 0, 2.05), .05, plain('#a06a36')); ball(.09, bronze(BRONZE_L), None, (0, 0, 2.1)); v, f = [], []
    for i in range(13):
        for j in range(7): t = i / 12; x = t * 1.02; w = .1 * math.sin(t * 7) * t; v.append((.7071 * x + .7071 * w, .7071 * x - .7071 * w, 1.98 - j / 6 * .78 * (1 - .12 * t) - t * .1))
    for i in range(12):
        for j in range(6): f.append((i * 7 + j, i * 7 + 7 + j, i * 7 + 8 + j, i * 7 + 1 + j))
    mesh(v, f, mat('#b02c22', .8, 0, .15, 6))


def cross(p, s=1., m=None):
    ball(.16 * s, bronze(BRONZE_L), p, (0, 0, .2), (1, 1, .6))
    for a in (45, -45): o = box(.34 * s, 1.75 * s, .2, (0, 0, .1), m or lac('#a02818'), p, (0, 0, a)); q = o.modifiers.new('b', 'BEVEL'); q.width = .06; q.segments = 2


def cancel_i(): cross(flat((-14, 12, 0)))


def dismiss_i():
    p = flat((-8, 8, 0)); head(p, -.12, .06, 1.02, '#8a6a52', '#8d8371', '#c9bfa8'); cross(link(bpy.data.objects.new('x', None), p, (.42, -.42, .6)), .56)


def demolish_i():
    g = random.Random(2); br = [mat(c, .9, 0, .3, 8, .5) for c in ('#b4623a', '#a2522f', '#c4744a')]
    for r in range(5):
        for i in range(5):
            x = -.72 + i * .36 + (r % 2) * .18
            if x > .62 - r * .26 + (.1 if r % 2 else 0): continue
            box(.33, .32, .2, (x, .15, .11 + r * .22), g.choice(br), rot=(0, 0, g.uniform(-3, 3)))
    for loc, rot in (((.5, -.4, .1), (10, 0, 30)), ((.1, -.62, .1), (0, 8, -25)), ((.78, .05, .1), (0, 0, 70)), ((.42, -.1, .48), (35, 40, 20)), ((-.4, -.5, .1), (0, 0, 12))): box(.33, .3, .2, loc, g.choice(br), rot=rot)
    q = link(bpy.data.objects.new('m', None), flat((0, 0, 0)), (.36, .52, .9), (0, 0, -52)); rod((0, -.75, 0), (0, .45, 0), .06, plain('#c99a58'), q); rod((-.3, .48, 0), (.3, .48, 0), .19, mat('#8b98a6', .35, .3, .1), q, seg=12)


def box_i():
    p = flat((-8, 8, 0)); m = bronze(BRONZE_L)
    for x in (-1, 1):
        for y in (-1, 1): tube([V((x * .4, y * .86, 0)), V((x * .84, y * .86, 0)), V((x * .86, y * .84, 0)), V((x * .86, y * .4, 0))], .075, m, p, 8)
        ball(.06, m, p, (x * .86, .0, 0), seg=8); ball(.06, m, p, (0, x * .86, 0), seg=8)
    head(p, 0, .0, .8)


# name: (model, units across the cell, height of the ground in the cell)
ICONS = {'food': (food, 1.8, .5), 'wood': (wood_i, 2.15, .68), 'stone': (stone_i, 1.95, .68), 'iron': (iron_i, 1.75, .6), 'people': (people_i, 1.9, .54), 'stop': (stop_i, 2.05, .5), 'amove': (amove_i, 1.95, .5), 'build': (build_i, 2.0, .5),
         'gather': (gather_i, 2.75, .86), 'cancel': (cancel_i, 1.9, .5), 'dismiss': (dismiss_i, 1.95, .56), 'demolish': (demolish_i, 2.2, .7), 'box': (box_i, 2.05, .5)}


def icon(n):
    fn, across, gy = ICONS[n]; pa.INK = .4
    for size, tag in ((88, ''), (48, '_s')) if n in ('food', 'wood', 'stone', 'iron', 'people') else ((88, ''),):
        stage(size, size, size / across, size * gy); fn(); picture('i_' + n + tag, size, size, 56, shadow=True)


PARTS = {'teak': teak, 'frame': frame, 'rail': rail, 'moulding': moulding, 'slot': slot, 'niche': niche, 'medal': medal, 'cable': cable, 'mini': mini, 'crest': crest,
         'btn': lambda: button('btn', lambda: wood('#54301a'), bronze), 'btn_on': lambda: button('btn_on', lambda: bronze('#b5822f'), lambda: bronze(BRONZE_L)), 'btn_red': lambda: button('btn_red', lambda: lac('#8e2416'), lambda: bronze(BRONZE_L))}

if __name__ == '__main__':
    todo = list(PARTS) + list(ICONS) if WHAT == 'all' else WHAT.split(',')
    for n in todo:
        PARTS[n]() if n in PARTS else icon(n)
