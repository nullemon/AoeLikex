"""A pack ox with bales, for the Road from Surat (October 1670): it only stands and walks. Nobody strikes at it and nobody harms it, so there are no other pictures.

    python3 tools/blender/packox.py <outdir> packload:<dir>      one direction (0-7)
    python3 tools/blender/packox.py <outdir> sheet:packload      all eight directions into the game's sheet

Known: oxen carried loads all over India, whole caravans of them (the Banjara carriers). How the goods from Surat were carried is not told; oxen are our choice.
Ours: the pad, a bale on either side and one across the back, the net of rope, the small bronze bell. The cloth over the load has the owner's colour.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
TASK = sys.argv[2]; sys.argv[2] = 'savar:0'
import pixel_art as px, core, beasts
from core import *
from moves_gun import OX
from horse import DYE as D, Kit, CLOTH, METAL
K_ = 1.0; PI2 = 2 * math.pi


class Pack:
    def __init__(self, kind='packload'):
        core.INK = .62; self.root = joint(); self.ox = beasts.Beast('ox'); self.ox.root.parent = self.root; self.gait = beasts.moves_beasts.cattle_gait('walk'); self.load = joint(self.root)
        self.step(None); v = self.ox.shape; v = v[(v[:, 2] > .5) & (abs(v[:, 1]) < .34)]; turn, far = np.arctan2(v[:, 1], v[:, 2] - .72), np.hypot(v[:, 1], v[:, 2] - .72); rows, cols = [], []
        for a in range(17):      # the pad: a thick cloth as wide as the ox at each place
            x = -.40 + .50 * a / 16; near = abs(v[:, 0] - x) < .035; r = []
            for b in range(23): q = R(-88 + 176 * b / 22); m = far[near & (abs(turn - q) < .10)]; m = (m.max() if len(m) else .24) + .030; r.append((x, m * math.sin(q), .72 + m * math.cos(q)))
            r = np.array(r); r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4; rows.append(r)
            cols.append([D['gold'] if min(a, 16 - a, b, 22 - b) == 0 else D['madder'] if min(a, 16 - a, b, 22 - b) < 3 else D['cream'] for b in range(23)])
        rows = np.array(rows); rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4; K = Kit(); K.rows([[Vector(p) for p in r] for r in rows], cols, closed=False); K.make(CLOTH, self.load)
        side = float(abs(rows[4:13, 3:20, 1]).max()); top = float(rows[4:13, 11, 2].max()); self.top = top; hemp = mat('#7d6236', .95)
        for y, tone, tilt in ((1, '#cdaa74', 7), (-1, '#bd975f', -7)): self.bale((-.15, y * (side + .100), .735), (.300, .135, .215), tone, hemp, (tilt, 0, 0))
        self.bale((-.15, 0, top + .100), (.235, .200, .110), '#d9ba86', hemp, (0, 0, 4))
        half = [(0, top + .226), (.10, top + .226), (.180, top + .212), (.222, top + .150), (.232, top + .040), (max(.262, side + .06), .986), (side + .170, .984), (side + .246, .926), (side + .268, .800), (side + .270, .690)]      # over the upper bale and down on the side ones
        w = [(-y, z) for y, z in half[:0:-1]] + half; line = [np.array(q) for q in w]; far = np.cumsum([0] + [np.linalg.norm(line[k + 1] - line[k]) for k in range(len(line) - 1)]); at = lambda s, up=0: tuple(np.interp(s * far[-1], far, [q[k] for q in line]) + (up if k else 0) for k in (0, 1))
        rows, cols = [], []      # a cloth of the owner's colour
        for a in range(9): rows.append([Vector((-.28 + .26 * a / 8, *at(b / 40, .003 * math.cos(b * 1.3 + a)))) for b in range(41)]); cols.append([D['gold'] if a in (0, 8) or b in (0, 1, 39, 40) else D['team'] for b in range(41)])
        K = Kit(); K.rows(rows, cols, closed=False); K.make(CLOTH, self.load)
        for x in (-.35, .05): tube([(x, *at(k / 30, .004)) for k in range(31)], .0125, hemp, self.load, seg=6)
        self.bell = joint(self.root); br = mat('#c98a2a', .3, .6); loft([(0, .040, .040), (.030, .036, .036), (.060, .020, .020), (.068, .006, .006)], br, self.bell, sub=3, seg=14); ball(.012, br, self.bell, (0, 0, -.006), seg=8)
        self.cord = None; self.step(None)

    def bale(self, at, size, tone, rope, turn):
        j = joint(self.load, at); j.rotation_euler = tuple(R(q) for q in turn); a, b, c = size; m = mat(tone, .95, noise=.18, scale=11)
        loft([(-c, a * .80, b * .78), (-c * .72, a * .98, b * .98), (0, a, b * 1.05), (c * .72, a * .98, b * .98), (c, a * .80, b * .78)], m, j, sq=3.4, seg=28, sub=4)
        for x in (-.5, .5): tube([(a * x, b * 1.10 * math.cos(q) * (1 + .10 * abs(math.sin(2 * q))), c * 1.04 * math.sin(q) * (1 + .10 * abs(math.sin(2 * q)))) for q in (PI2 * k / 20 for k in range(20))], .0115, rope, j, closed=True, seg=6)

    def step(self, i, rest=0):
        p = beasts.moves_beasts.COW_STAND[(0, 1, 2, 1)[rest]] if i is None else (self.gait, i / 8); self.ox.pose(beasts.pose_of(self.ox.B, p, 0), 0, K_); v = self.ox.shape; b = v[(abs(v[:, 0] + .15) < .06) & (abs(v[:, 1]) < .06)][:, 2].max()
        if not hasattr(self, 'rest'): self.rest = b
        self.load.location = (0, 0, b - self.rest); s = 0 if i is None else math.sin(PI2 * 2 * i / 8); self.load.rotation_euler = (R(1.6) * (0 if i is None else math.sin(PI2 * i / 8)), R(1.0) * s, 0)
        if hasattr(self, 'cord'):      # a cord round the neck, laid anew at each step, with the bell under it
            if self.cord: bpy.data.objects.remove(self.cord)
            q = v[(abs(v[:, 0] - (.60 + .22 * (v[:, 2] - .80))) < .030) & (v[:, 2] > .52) & (abs(v[:, 1]) < .17)]; c = np.median(q, 0); a = np.arctan2(q[:, 1] - 0, q[:, 2] - c[2]); far = np.hypot(q[:, 1], q[:, 2] - c[2]); pts = []
            for g in (PI2 * k / 22 - math.pi for k in range(22)): d = abs((a - g + math.pi) % PI2 - math.pi); m = far[d < .25]; m = (m.max() if len(m) else .15) + .012; z = c[2] + m * math.cos(g); pts.append((.60 + .22 * (z - .80), m * math.sin(g), z))
            self.cord = tube(pts, .0110, mat('#a5281a', .8), self.root, closed=True, seg=6); low = min(pts, key=lambda p: p[2]); self.bell.location = (low[0] + .008, low[1], low[2] - .075)

    def pose(self, anim, i, n, d):
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.step(i if anim == 'walk' else None, i % 4); bpy.context.view_layer.update()


px.SETS['packload'] = [('idle', 4, '', None), ('walk', 8, '', None)]; px.TIMES['packload'] = {}; px.TWIN['packload'] = {}; px.MOUNTED = (*px.MOUNTED, 'packload'); px.Mounted = Pack; px.SIZE = .78; px.SW, px.SH, px.SAX, px.SAY = core.fit(250, 230, 122, 150)
if __name__ == '__main__':
    if TASK.startswith('sheet:'): px.assemble('packload')
    else: px.render_dir('packload', int(TASK.split(':')[1]))
    print('done', TASK)
    if os.path.exists(px.TMP): os.remove(px.TMP)
