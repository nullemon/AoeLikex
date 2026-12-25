"""The box itself: lintel, foot, jambs, the two leaves of the door outside and inside, the table it stands on and the brass lamps beside it."""
import json, os
from story_carve import *

RED, DEEP, YEL, CRE, GRN, BLU, INK = '#96210f', '#5c120a', '#e6ab2c', '#ecd9ae', '#24563a', '#22416e', '#1c0c07'
RES0 = 60


def petals(b, x0, x1, y, h, n, up=True, c=(YEL, RED), z=None):
    """A row of lotus petals, each with a heart of another colour."""
    w = (x1 - x0) / n; s = -1 if up else 1
    for k in range(n):
        x = x0 + (k + .5) * w
        for a, q, col, hh in ((1, 1, c[0], .055), (.62, .66, c[1], .05), (.30, .36, c[0], .04)): b.form(curve([(x - w * .46 * a, y), (x - w * .47 * a, y + s * h * .45 * q), (x - w * .20 * a, y + s * h * .82 * q), (x, y + s * h * q), (x + w * .20 * a, y + s * h * .82 * q), (x + w * .47 * a, y + s * h * .45 * q), (x + w * .46 * a, y)], 4), col, hh, .05, line=.010)


def rosette(b, x, y, r, n=12, c=(YEL, RED, CRE, GRN), z=.05):
    b.blob(x, y, r, c[1], .03, z=z, line=.014)
    for ring, (q0, q1, col, m) in enumerate(((.18, .93, c[0], n), (.15, .60, c[2], n), (.1, .34, c[0], 8))):
        for k in range(m): b.leaf(x + r * q0 * math.cos(a), y + r * q0 * math.sin(a), a, r * (q1 - q0), r * (q1 - q0) * 2.9 / m * (1.5 if ring else 1.9), c[1] if ring != 1 else c[3], col, .05, z + .03 + .03 * ring) if (a := 6.2832 * (k + .5 * (ring % 2)) / m) or k == 0 else None
    b.blob(x, y, r * .14, c[0], .07, z=z + .14, line=.01, gold=.7)


def vine(b, x0, x1, y, h, n, c=(GRN, '#8fae4e'), flower=(CRE, RED), stalk='#d8a83a', z=None):
    """A winding stalk with leaves on both sides and a flower in every bend."""
    xs = np.linspace(x0, x1, n * 12 + 1); amp = h * .30; f = lambda x: y + amp * math.sin((x - x0) / (x1 - x0) * n * math.pi)
    b.cord([(x, f(x)) for x in xs], h * .075, stalk, .03, sub=0)
    for k in range(n):
        x = x0 + (k + .5) * (x1 - x0) / n; s = 1 if k % 2 == 0 else -1; yy = y - s * h * .13
        for q in range(7): a = 6.2832 * q / 7 + .3; b.leaf(x + h * .05 * math.cos(a), yy + h * .05 * math.sin(a), a, h * .27, h * .17, flower[1], flower[0], .04)
        b.blob(x, yy, h * .075, YEL, .05, gold=.6)
        for u, t in ((-.34, .8), (.34, 2.3), (-.18, -2.2), (.20, -.9)): X = x + u * (x1 - x0) / n * 1.15; b.leaf(X, f(X), t * s, h * .34, h * .15, c[0], c[1], .035)


def band(b, x0, y0, x1, y1, col, h=.04, r=.03, z=None, line=.012, rim=None, gold=0.): b.form([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, h, r, z, line=line, rim=rim, gold=gold)


def lintel(res):
    b = Board(-7.8, -5.5, 7.8, -2.9, res); n = 13; w = 14.4 / n
    # the valance: cusps that hang into the opening
    pts = [(-7.55, -5.35), (7.55, -5.35), (7.55, -3.72)]
    for k in range(n):
        x = 7.2 - (k + .5) * w; pts += [(x + w * .5 * math.cos(a), -3.80 + .46 * (1 - abs(math.sin(a)) ** .8) * 1.0) for a in np.linspace(0, math.pi, 13)]
    b.form(pts + [(-7.55, -3.72)], RED, .10, .05, 0, line=.02, rim=(.045, YEL))
    for k in range(n + 1): x = -7.2 + k * w; b.blob(x, -3.66, .085, YEL, .08, .11, line=.012, gold=.75) if 0 < k < n else None
    for k in range(n):
        x = -7.2 + (k + .5) * w
        for a in (-.95, -.5, 0, .5, .95): b.leaf(x, -4.02, -math.pi / 2 + a, .30 - .06 * abs(a), .10, YEL, CRE if a else YEL, .035)
        b.blob(x, -4.03, .055, GRN, .05)
    band(b, -7.6, -4.44, 7.6, -4.36, YEL, .05, .03, .10, gold=.5); band(b, -7.6, -4.98, 7.6, -4.44, BLU, .02, .03, .07); vine(b, -7.5, 7.5, -4.71, .50, 22)
    band(b, -7.68, -5.08, 7.68, -4.98, YEL, .08, .04, .10, gold=.5); petals(b, -7.7, 7.7, -5.06, .34, 44, True)
    return b


def foot(res):
    """The front of the drawer below the stage: left plain, because words stand on it."""
    b = Board(-8.1, 3.8, 8.1, 6.75, res); band(b, -7.75, 3.9, 7.75, 6.7, lambda X, Y, d: lin('#6e170c') * (1 - .25 * smooth((Y - 4.4) / 2.2))[..., None], .08, .05, 0, rim=(.05, YEL)); band(b, -7.85, 3.86, 7.85, 3.98, YEL, .13, .05, .12, gold=.5); band(b, -7.8, 3.98, 7.8, 4.16, GRN, .05, .04, .10)
    for k in range(52): x = -7.65 + 15.3 * (k + .5) / 52; b.form([(x - .10, 4.07), (x, 4.005), (x + .10, 4.07), (x, 4.135)], YEL if k % 2 else CRE, .03, .04, line=.007)
    band(b, -7.5, 4.36, 7.5, 6.46, lambda X, Y, d: lin('#54110a') * (1.05 - .3 * smooth((Y - 4.6) / 1.8))[..., None], -.03, .06, .10, line=.018, rim=(.022, '#b8801f'))
    for sx in (-1, 1):
        for y in (4.55, 6.27): rosette(b, sx * 7.28, y, .13, 8, z=.12)
    return b


def leaf_out(side):
    """A closed leaf: one great field with a rosette, trees in vases, and borders."""
    def f(res):
        b = Board(-3.75, -4., 3.75, 4., res); band(b, -3.58, -3.88, 3.58, 3.88, RED, .06, .04, 0, rim=(.05, YEL)); 
        band(b, -3.40, -3.70, 3.40, 3.70, GRN, .015, .03, .05); vine_box(b, 3.18, 3.48, .40)
        band(b, -2.95, -3.25, 2.95, 3.25, YEL, .06, .04, .07, gold=.4); band(b, -2.86, -3.16, 2.86, 3.16, '#7e1a0e', -.02, .05, .07, rim=(.02, INK))
        rosette(b, 0, -.0, 1.30, 16, z=.07); b.form(curve([(1.5 * math.cos(a) * (1 + .05 * math.cos(8 * a)), 1.5 * math.sin(a) * (1 + .05 * math.cos(8 * a))) for a in np.linspace(0, 6.2832, 65)[:-1]], 1, True), YEL, .02, .03, .05, line=.012) if False else None
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * 2.72, sy * 3.02      # a quarter of a flower in every corner
                for k in range(5): a = math.atan2(-sy, -sx) + (k - 2) * .36; b.leaf(x + .1 * math.cos(a), y + .1 * math.sin(a), a, .95 - .10 * abs(k - 2), .24, GRN, YEL if k % 2 == 0 else CRE, .05)
                b.blob(x, y, .16, YEL, .07, gold=.6)
        for sy in (-1, 1):
            for k in range(5): a = sy * math.pi / 2 + (k - 2) * .42; b.leaf(0, sy * 1.55, a, .62 - .07 * abs(k - 2), .16, GRN, '#9dbb5a', .045)
            b.blob(0, sy * 1.52, .10, YEL, .06, gold=.6)
        x = -side * 3.28; [b.blob(x, y, .11, '#d9a53a', .10, z=.10, gold=.9) for y in (-2.2, 0, 2.2)]      # nails on the free edge
        return b
    return f


def vine_box(b, X, Y, h):
    for y in (-Y, Y): vine(b, -X, X, y, h, 9)
    for sx in (-1, 1):      # upright vine: leaves in pairs on a straight stalk
        x = sx * X; b.cord([(x, -Y + .3), (x, Y - .3)], .035, '#d8a83a', .03, sub=0)
        for k in range(15):
            y = -Y + .45 + (2 * Y - .9) * k / 14
            for s in (-1, 1): b.leaf(x, y, -math.pi / 2 + s * .95, .27, .11, GRN, '#8fae4e', .035)
            if k % 2: [b.leaf(x, y - .06, a, .10, .07, RED, CRE, .035) for a in np.linspace(0, 6.28, 7)[:-1]]


ROWS = (-2.62, -.80, 1.05, 2.90)      # where the figures of the four picture rows stand


def leaf_in(res):
    """The inside of a leaf: four rows of a procession, one under the other, as on the storytellers' boxes. The figures are set on it by box()."""
    b = Board(-3.75, -4., 3.75, 4., res); band(b, -3.58, -3.88, 3.58, 3.88, RED, .06, .04, 0, rim=(.05, YEL)); fields = ('#c08a1e', '#2a5a3e', '#a8361a', '#23456f'); y0 = -3.72
    for k, y in enumerate(ROWS):
        y1 = y + .10; band(b, -3.40, y0, 3.40, y1, (lambda c, a, q: lambda X, Y, d: lin(c) * (.75 + .45 * np.clip((Y - a) / (q - a), 0, 1))[..., None])(fields[k], y0, y1), .0, .04, .03, line=.016); band(b, -3.40, y + .10, 3.40, y + .19, YEL, .06, .03, .05, gold=.4)
        band(b, -3.40, y - .02, 3.40, y + .10, ('#7a4a18', '#8f7a2c', '#5a2412', '#7a5a2a')[k], .05, .04, .03, line=.01); y0 = y + .24
    band(b, -3.40, 3.14, 3.40, 3.72, GRN, .02, .04, .04); vine(b, -3.3, 3.3, 3.43, .52, 9)
    for x, k in ((-2.9, 0), (2.7, 0), (-.05, 1), (3.0, 1), (-3.05, 2), (.4, 2), (3.0, 3), (-1.0, 3)): b.tree(x, ROWS[k], 1.36 if k else 1.0, .42 if k else .34, seed=k + int(x * 3), z=.05, kind='round' if k % 2 else 'mango')
    return b


# ------------------------------------------------------------------ in Blender
FRAME = (-13., -5.75, 13., 6.95)      # the piece of the room that the picture of the frame shows
DOOR = (-3.6, -3.9, 3.6, 3.9)


def oil_lamp(B, x, y, k=1.):
    """A brass standing lamp of five wicks: a turned foot, a stem with rings, a dish with lips."""
    from core import mat, loft, ball
    import math as m
    brass = mat('#c8912e', .28, .9); S = B.bpy.context.scene
    prof = [(0, .62), (.05, .64), (.10, .60), (.16, .42), (.24, .24), (.34, .16), (.42, .20), (.48, .27), (.54, .20), (.60, .11), (.95, .10), (1.02, .17), (1.09, .19), (1.16, .12), (1.24, .09), (1.70, .085), (1.76, .15), (1.84, .18), (1.92, .12), (1.98, .10), (2.06, .20), (2.14, .46), (2.22, .60), (2.30, .64), (2.33, .60), (2.28, .52), (2.24, .30), (2.30, .10), (2.44, .07), (2.52, .12), (2.60, .13), (2.68, .07), (2.78, .02)]
    o = loft([(z * k, r * k, r * k) for z, r in prof], brass, None, (x, 0, -y), seg=40, sub=3); fl = []
    glow = B.bpy.data.materials.new('flame'); glow.use_nodes = True; N, L = glow.node_tree.nodes, glow.node_tree.links; N.clear(); e, out = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (1, .42, .09, 1); e.inputs[1].default_value = 16; L.new(e.outputs[0], out.inputs[0])
    for a in (-90, -162, -18, 126, 54):
        c, s_ = m.cos(m.radians(a)), m.sin(m.radians(a)); X, Y = x + .60 * k * c, .60 * k * s_; loft([(2.18 * k, .07 * k, .07 * k), (2.26 * k, .11 * k, .11 * k), (2.31 * k, .10 * k, .10 * k)], brass, None, (X, Y, -y), seg=14, sub=3)
        loft([(2.29 * k, .012 * k, .012 * k), (2.35 * k, .046 * k, .046 * k), (2.42 * k, .044 * k, .044 * k), (2.54 * k, .020 * k, .020 * k), (2.66 * k, .003 * k, .003 * k)], glow, None, (X, Y, -y), seg=12, sub=3)
    l = B.bpy.data.lights.new('wick', 'POINT'); l.energy = 120 * k; l.color = (1, .55, .22); l.shadow_soft_size = .18; q = B.bpy.data.objects.new('wick', l); S.collection.objects.link(q); q.location = (x, -.45, -y + 2.55 * k)


def room(B):
    """What stands round the box: a table of dark wood under a dyed cloth, and the plain wall of a house."""
    from core import mat, box
    box(40, 14, .4, (0, 4.2, -6.42), B.wood_nodes(mat('#4a2412', .5, noise=.14, scale=1.2, grain=(.2, 3, 3)), .10, .35)); box(44, .3, 26, (0, 5.5, 2), mat('#59402c', .95, noise=.22, scale=.9, bump=.5))


def figures(B, place_on):
    """The procession on the inside of the doors: elephants, riders, a chariot, in small half relief. One mesh of each kind is used again and again."""
    F = B; kinds = {'ele': lambda: F.cast('elephant', 'walk', 3, 16, '#a8301c', None, .3), 'raj': lambda: F.cast('rajput', 'walk', 3, 16, '#c4391e', None, .3), 'jha': lambda: F.cast('rajput', 'walk', 9, 16, '#2f6a4c', 'jhala', .3), 'war': lambda: F.cast('warelephant', 'walk', 7, 16, '#c98a22', None, .3)}
    plan = [(0, 'raj', -1.6, .44), (0, 'jha', -.1, .44), (0, 'raj', 1.4, .44), (1, 'ele', -2.2, .50), (1, 'ele', 1.35, .50), (2, 'jha', -1.75, .62), (2, 'raj', -.65 + .05, .62), (2, 'raj', 1.75, .62), (2, 'jha', 2.95, .56), (3, 'war', -2.55, .42), (3, 'raj', .15, .62), (3, 'jha', 1.65, .62)]
    done = {}
    for row, k, x, size in plan:
        if k not in done: done[k] = kinds[k](); o = done[k]
        else: o = B.bpy.data.objects.new(k, done[k].data); B.bpy.context.scene.collection.objects.link(o)
        B.place(o, x, ROWS[row] + .03, -.10, size, press=.55)


def build(B):
    """python3 story_box.py <outdir> box frame | left | right | inner | pack | whole"""
    job, out = B.JOB, f'{B.OUTDIR}/box'; res = B.RES
    if job == 'pack':
        dst = os.path.join(B.ROOT_, 'assets', 'story', 'box'); os.makedirs(dst + '/s', exist_ok=True)
        for n in ('frame', 'left', 'right', 'inner'):
            im = Image.open(f'{out}/{n}.png').convert('RGBA'); im = im if n == 'frame' else im.convert('RGB'); [q.save(f'{dst}/{d}{n}.webp', quality=82, method=6) for d, q in (('', im), ('s/', im.resize((im.width // 2, im.height // 2), Image.LANCZOS)))]
        json.dump(dict(D=B.D, open=list(B.OPEN), keep=[-8.2, -5.35, 8.2, 6.6], frameAt=list(FRAME), swing=172, room='#0b0705', lamps=[[-9.05, 4.15, 3.6, 0], [9.05, 4.15, 3.6, 0]]), open(dst + '/scene.json', 'w')); print('box', sum(os.path.getsize(f'{dst}/{n}.webp') for n in ('frame', 'left', 'right', 'inner')) // 1024, 'KB'); return
    view = FRAME if job == 'frame' else DOOR; w = B.W; h = int(round(w * (view[3] - view[1]) / (view[2] - view[0])))
    s = B.studio(w, h, view, key=.8 if job == 'frame' else .85, fill=.35 if job == 'frame' else .8, foot=0 if job == 'frame' else .5)
    if job == 'frame':
        B.board_mesh(lintel(res), 0, 'lintel', half=70); B.board_mesh(foot(res), -.12, 'foot', half=60); room(B); [oil_lamp(B, x, 6.3, .86) for x in (-9.05, 9.05)]
        from core import mat, box
        for sx in (-1, 1): box(.30, 4.2, 7.9, (sx * 7.36, 2.1, 0), B.wood_nodes(mat('#8a1c0e', .5), .12, .5))
        hold = box(14.42, .1, 7.9, (0, .35, 0), mat('#000000', 1)); hold.is_holdout = True      # the opening stays clear: the stage is drawn behind it
    else: B.board_mesh(leaf_in(res) if job == 'inner' else leaf_out(-1 if job == 'left' else 1)(res), 0, job)
    if job == 'inner': figures(B, None)
    B.shoot(f'{out}/{job}.png')
