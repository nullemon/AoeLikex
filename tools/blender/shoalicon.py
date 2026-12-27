"""The picture of a shoal for the panel and the buttons: assets/ui/i_shoal.png, 120 x 120, plain fish in plain water.

    python3 tools/blender/shoalicon.py <outdir>        writes <outdir>/i_shoal.png
"""
import sys, os
if len(sys.argv) < 2: sys.exit(__doc__)
sys.argv[1:] = [sys.argv[1], 'fisher:0']
import fisher
from boats import *
from PIL import Image
S_ = 120


EAST = Vector((1, 1, 0)).normalized(); FRONT = Vector((math.cos(R(30)) / 2 ** .5, -math.cos(R(30)) / 2 ** .5, .5)); UP = FRONT.cross(EAST).normalized()      # across the picture, towards the eye, up the picture
BODY = ((.50, .010, -.01), (.46, .055, -.008), (.38, .105, .0), (.26, .150, .004), (.10, .172, .006), (-.06, .155, .006), (-.20, .112, .004), (-.31, .066, .002), (-.385, .040, .0), (-.42, .042, .0))      # along the fish, half its height, how the middle line bends


def carp(K, at, L, a, tone=1.):
    """A river fish from the side: dark back, silver flank, white belly, forked tail, fins, an eye."""
    x = EAST * math.cos(R(a)) + UP * math.sin(R(a)); z = UP * math.cos(R(a)) - EAST * math.sin(R(a)); p = EAST * at[0] + UP * at[1] + FRONT * at[2]; f = FRONT; q = lambda u, v, w=0.: p + (x * u + z * v + f * w) * L
    back, flank, belly, fin = C('#34493f') * tone, C('#93a8a2') * tone, C('#cfd2c0') * tone, C('#8a5038') * tone; n = 20; rows, cols = [], []
    for u, h, m in BODY:
        rows.append([q(u, m + h * math.sin(PI2 * k / n), h * .55 * math.cos(PI2 * k / n)) for k in range(n)])
        cols.append([(back if v > .55 else back * .4 + flank * .6 if v > .25 else flank * (1.06 if (k + int(u * 40)) % 2 else .94) if v > -.45 else belly) * (.86 if u > .33 else 1) for k in range(n) for v in (math.sin(PI2 * k / n),)])
    K.rows(rows, cols)
    def leaf(P, c): i = len(K.v); K.v += [q(*e) for e in P]; K.c += [c] * len(P); K.f += [tuple(range(i, i + len(P)))]
    leaf(((-.39, .035), (-.50, .115), (-.62, .175), (-.55, .06), (-.505, .0)), fin); leaf(((-.39, -.035), (-.505, .0), (-.55, -.06), (-.62, -.175), (-.50, -.115)), fin * .85)      # tail
    leaf(((.12, .165), (.02, .265), (-.10, .235), (-.13, .13)), fin * .8); leaf(((.14, -.155), (.02, -.245), (.0, -.155)), fin); leaf(((-.17, -.115), (-.27, -.185), (-.27, -.085)), fin); leaf(((.24, -.03, .10), (.10, -.10, .13), (.12, -.01, .11)), fin * 1.1)
    for r, c, w in ((.034, '#e8dca6', .060), (.020, '#0e0e0e', .070)): leaf([(.375 + r * math.cos(e), .030 + r * math.sin(e), w) for e in np.linspace(0, PI2, 13)[:-1]], C(c))
    tube([q(.29, .085 - .17 * e - .02, .085) + x * L * (.018 * math.sin(math.pi * e)) for e in np.linspace(0, 1, 6)], .008 * L, mat('#4c5c54', .8), s_root[0], seg=5)


s_root = [None]
class School(Boat):
    L = 2.
    def beam(s, u): return .5
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); s.root.matrix_basis = Matrix.Identity(4); s_root[0] = s.root; K = Kit()
        for x, y, z, L, a, t in ((.62, .98, -.6, 1.15, 20, .72), (-.78, .74, -.5, 1.25, 24, .80), (.30, .10, .4, 1.75, 22, 1.08), (-.72, -.62, .1, 1.40, 18, .95), (.78, -.86, -.1, 1.30, 25, .90)): carp(K, (x, y + 1.2, z + 1.5), L, a, t * .74)
        s.loose.append(K.make(CLOTH, s.root)); bpy.context.view_layer.update()


if __name__ == '__main__':
    px.SETS['school'] = [('idle', 1, '', None)]; px.MOUNTED = (*px.MOUNTED, 'school'); px.Mounted = School; px.SIZE = 1.; px.SW, px.SH, px.SAX, px.SAY = core.fit(420, 480, 210, 400); px.render_dir('school', 0)
    z = np.load(os.path.join(OUT, 'school_0.npz'))['0']; v = core.sprite(z[..., :3].copy(), z[..., 3] >= .5, z[..., 4] * 0, core.palette_of([(z[..., :3], z[..., 3] >= .5)], 32)); b = v.getchannel('A').getbbox(); v = v.crop(b); print('fish', v.size)
    y, x = np.mgrid[0:S_, 0:S_] + .5; r = np.hypot(x - S_ * .45, y - S_ * .42) / (S_ * .80); W = np.stack([np.interp(r, [0, .55, 1], c) for c in ((104, 48, 16), (166, 100, 38), (178, 116, 50))], -1); g = np.random.default_rng(4); soft = np.array(Image.fromarray((g.random((9, 7)) * 255).astype(np.uint8)).resize((S_, S_), Image.BICUBIC)).astype(float) / 255 - .5; W = W * (1 + .22 * soft[..., None])
    o = Image.fromarray(np.clip(W, 0, 255).astype(np.uint8)).convert('RGBA'); k = min(1., (S_ - 6) / max(v.size)); v = v.resize((round(v.width * k), round(v.height * k)), Image.LANCZOS) if k < 1 else v; at = ((S_ - v.width) // 2, (S_ - v.height) // 2)
    sh = Image.new('RGBA', v.size, (6, 26, 36, 0)); sh.putalpha(v.getchannel('A').point(lambda q: q * 110 // 255)); o.alpha_composite(sh, (at[0] + 5 if at[0] + 5 + v.width <= S_ else at[0], at[1] + 6 if at[1] + 6 + v.height <= S_ else at[1])); o.alpha_composite(v, at); o.convert('RGB').save(os.path.join(OUT, 'i_shoal.png')); print('done i_shoal', o.size)
    if os.path.exists(px.TMP): os.remove(px.TMP)
