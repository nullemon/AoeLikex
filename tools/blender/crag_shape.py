"""The shapes of the crags, without Blender: tilted beds of quartzite broken into large angular blocks. crags.py renders them;
    python3 tools/blender/crag_shape.py out.png        draws all of them at once, flat shaded, to judge the form in a second.
Axes: a runs across the screen, b away from the viewer, z up. One unit is one tile side."""
import math, sys
import numpy as np
R2 = math.sqrt(.5)
TILT = math.radians(34)                                  # the beds of all crags fall to the same side, as in one range of hills
#        half length, half depth, height, seed
CRAGS = dict(crag1=(1.75, .62, 1.12, 5), crag2=(1.95, .55, .92, 12), crag3=(1.60, .70, 1.02, 23), crag4=(1.15, .46, .74, 31), crag5=(1.25, .42, .60, 44), crag6=(1.05, .50, .68, 58), crag7=(.62, .30, .38, 61), crag8=(.72, .28, .32, 77))


def ridge(g, L, H):
    """The broken skyline: level stretches and sudden steps, low at both ends."""
    n = max(4, int(L * 5)); xs = np.sort(np.r_[-L, g.uniform(-L, L, n), L]); hs = g.uniform(.62, 1.0, len(xs)); hs[len(xs) // 3] = 1
    def h(a):
        k = int(np.clip(np.searchsorted(xs, a) - 1, 0, len(xs) - 1)); return H * hs[k] * min(1, max(0, (1.04 - abs(a) / L)) * 3.2) ** .6
    return h


def block(g, centre, size, rough=.13):
    """An angular block standing in its bed: eight corners pushed about, so that every face is flat but none is square."""
    c = np.array([[x, y, z] for z in (-.5, .5) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); c = (c + g.uniform(-rough, rough, c.shape)) * size
    return c, np.asarray(centre, float)


FACES = ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))


def shape(name):
    """A list of (eight corners, tone 0..1, 'rock' or 'scree')."""
    L, D, H, seed = CRAGS[name]; g = np.random.default_rng(seed); top = ridge(g, L, H); out = []; ct, st = math.cos(TILT), math.sin(TILT)
    turn = np.array([[ct, 0, st], [0, 1, 0], [-st, 0, ct]])                      # about the line of sight: the beds slant across the face
    rows = 3 if D > .4 else 2; reach = L + H
    for r in range(rows):                                                      # from the back forwards, each row lower than the one behind it
        b = D * (1 - 2 * (r + .5) / rows); share = (1.0, .74, .40)[r] if rows == 3 else (1.0, .55)[r]; deep = 2.3 * D / rows; t = -reach * .8
        while t < reach * .9:
            thick = g.uniform(.15, .30) * (.6 + .5 * H); tone = g.uniform(.15, .85); s = -reach * 1.3 + g.uniform(0, .3)
            while s < reach * 1.3:
                long = g.uniform(.24, .95) * (.5 + .55 * H); p = turn @ np.array([s + long / 2, 0, t + thick / 2])
                if p[2] > -.12 and abs(p[0]) < L and p[2] + thick * .30 < top(p[0]) * share * g.uniform(.86, 1.1) and g.random() > .05:
                    c, o = block(g, (0, 0, 0), (long * .99, deep * g.uniform(.8, 1.15), thick * .99), .15); w = c @ turn.T + p + np.array([0, b + g.uniform(-.09, .09), 0]); out.append((w, float(np.clip(tone + g.uniform(-.16, .16), 0, 1)), 'rock'))
                s += long
            t += thick
    for k in range(int(26 * L)):                                               # scree and fallen blocks, thickest in front
        a = g.uniform(-1.06, 1.06) * L; f = g.random() ** 1.6; b = -D * (.80 + .75 * f) if k % 5 else D * g.uniform(-.5, .9); s = (g.uniform(.05, .11) if k % 4 else g.uniform(.13, .24)) * (1.15 - .5 * f) * (.6 + .4 * min(1, H)); an = g.uniform(0, 6.28)
        c, _ = block(g, (0, 0, 0), (s * 1.3, s, s * .8), .2); q = np.array([[math.cos(an), -math.sin(an), 0], [math.sin(an), math.cos(an), 0], [0, 0, 1]]); lean = g.uniform(-.5, .5); e = np.array([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]]); out.append((c @ e.T @ q.T + np.array([a, b, s * .28]), float(g.random()), 'scree'))
    return out


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    U = 90.5; im = Image.new('RGB', (1500, 900), (112, 118, 66)); d = ImageDraw.Draw(im); light = np.array([-.55, -.45, .70]); light /= np.linalg.norm(light); cols = np.array([[92, 78, 62], [128, 109, 86], [158, 138, 110], [142, 117, 92]], float)
    at = [(240, 250), (700, 250), (1180, 250), (220, 520), (640, 520), (1060, 520), (200, 760), (520, 760)] + [(760, 800), (1060, 790), (1290, 800)]
    for (x, y), n in zip(at, list(CRAGS) + ['crag4', 'crag1', 'crag5']):
        polys = []
        for w, tone, _ in shape(n):
            t = tone * 2.999; c0 = cols[int(t)] * (1 - t % 1) + cols[int(t) + 1] * (t % 1); mid = w.mean(0)
            for f in FACES:
                p = w[list(f)]; m = np.cross(p[1] - p[0], p[3] - p[0]); m = m / (np.linalg.norm(m) + 1e-9); m = m if m @ (p.mean(0) - mid) > 0 else -m
                if -m[1] * .866 + m[2] * .5 > 0: polys.append((-p[:, 1].mean() * .866 + p[:, 2].mean() * .5, [(x + q[0] * U, y - (q[1] * .5 + q[2] * .866) * U) for q in p], c0 * (.42 + .80 * max(0, m @ light))))
        for _, q, c in sorted(polys, key=lambda o: o[0]): d.polygon(q, fill=tuple(int(min(255, v)) for v in c))
    im.save(sys.argv[1])
