"""Version 5 of "The Drum" (version 1, mended): the pictures.   python film.py <work folder> changes | part <first> <last> | one 130,700 <prefix> | join
Work folder: nightF.mp4 (night.py, pictures 137..239 of the drummer) and lt/ (letters.py). Run from the top folder of the repository. 24 pictures a second; a beat is 12 pictures."""
import os, sys, glob, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..'); K = ROOT + '/docs/trailers/drum/kit/'
os.environ.setdefault('CLEAN13', K + '13-without-letters.mp4'); WORK = os.path.abspath(sys.argv[1]); A = sys.argv[:]
def module(path, name, argv):      # the old scripts stay as they are; only their functions are used
    import importlib.util; sys.argv = argv; s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.path[:0] = [HERE + '/../v3', HERE + '/..']; P3 = module(HERE + '/../v3/picture.py', 'picture', ['x', WORK, 'none']); F2 = module(HERE + '/../version2/film_v2.py', 'film_v2', ['x', 'none']); ss, H, W = F2.ss, F2.H, F2.W; cv2.setNumThreads(1)
END = 1896
# (first picture, one after the last, what): a number = the film of version 3 (without letters), moved by this many pictures
ROW = [(0, 120, 'D0'), (120, 216, 'night'), (216, 252, None), (252, 636, 36), (636, 672, None), (672, 888, 60), (888, 924, None), (924, 1164, 96), (1164, 1188, 'R0'), (1188, 1266, 'L42'), (1266, 1284, None)]
NAMES = [(1284, 48, 'king', 'porus', 'y326'), (1332, 48, 'samrat', 'ashoka', 'y261'), (1380, 48, 'rani', 'naiki', 'y1178'), (1428, 36, 'maharana', 'pratap', 'y1576'), (1464, 36, None, 'shivaji+maharaj', 'y1659'), (1500, 36, 'peshwa', 'bajirao', 'y1737')]
ROW += [(a, a + n, 'name%d' % k) for k, (a, n, *_) in enumerate(NAMES)] + [(1536, 1776, -24), (1776, END, None)]
CARD = {216: (('c1', .5, 1560, 216),), 636: (('c2', .5, 1480, 636),), 888: (('c4', .5, 1640, 888),), 1776: (('soon', .41, 900, 1776), ('wish', .60, 1180, 1800))}
TITLE = 1656; P3.CHANGE.pop('T1'); P3.CHANGE.pop('T4'); P3.CHANGE.pop('T10'); P3.END = 1956
def old(a, b):      # pictures a..b-1 of version 3, without the changes T1, T4, T10
    out = []; ch = sorted((x, y, n, f) for n, (x, y, f) in P3.CHANGE.items())
    for x, y, n, f in ch:
        p, q = max(a, x), min(b, y)
        if p < q: out.append((p, q, lambda f=f, n=n, o=p - x, c=q - p: P3.read(f'{K}between/{f}.mp4' if f else f'{WORK}/{n}.mp4', o, c)))
    for c0, c1, n, p0 in P3.CUT:
        t = max(a, c0)
        for x, y, *_ in ch + [(min(b, c1),) * 2]:
            e = min(max(x, t), b, c1)
            if e > t: out.append((t, e, lambda n=n, p=p0 + t - c0, c=e - t: P3.clip(n, p, c)))
            t = max(t, min(y, c1))
    out.sort(key=lambda q: q[0]); t = a
    for x, y, g in out:
        assert x == t, (x, t); t = y; yield from g()
    assert t >= b or a == 1560, (t, b)
def source(a, b, what):
    n = b - a
    if what is None: yield from (np.zeros((H, W, 3), 'u1') for _ in range(n))
    elif what == 'night': yield from P3.read(WORK + '/nightF.mp4', 3, n)
    elif what == 'D0': yield from P3.clip('D', 0, n)
    elif what == 'R0': yield from P3.clip('R', 0, n)
    elif what == 'L42': yield from P3.clip('L', 42, n)
    elif isinstance(what, str):      # the sand leaps on the drum, then the dark takes it
        k = int(what[4:]); p, c = ((5, 19), (47, 11))[k % 2]; yield from P3.clip('D', p, c); yield from (np.zeros((H, W, 3), 'u1') for _ in range(n - c))
    elif what == -24: yield from P3.clip('F', 0, 20); yield from P3.read(K + 'between/T14.mp4', 0, 18); yield from P3.clip('T', 2, 166); yield from (np.zeros((H, W, 3), 'u1') for _ in range(n - 204))
    else: yield from old(a - what, b - what)
cap = {}
def height(n):      # height of the first letter in pixels for a width of 1, so that all names stand in one size
    if n not in cap:
        z = cv2.imread(f'{WORK}/lt/{n}.png', -1); al = z[..., 3] > 60; x0 = np.flatnonzero(al.any(0))[0]; col = al[:, x0:x0 + int(.5 * np.ptp(np.flatnonzero(al.any(1))))]; r = np.flatnonzero(col.any(1)); r0 = np.flatnonzero(al.any(1))[0]; cap[n] = ((r[-1] - r[0]) / z.shape[1], z.shape[0] / z.shape[1], ((r[0] + r[-1]) / 2 - z.shape[0] / 2) / z.shape[1])
        F2._png[n] = cv2.cvtColor(z, cv2.COLOR_BGRA2RGBA).astype('f4') / 255
    return cap[n]
def line(x, n, cy, h, a, z, light):      # one line of letters, h pixels high, standing on its middle; "a+b" = two words
    g = n.split('+'); w = [h / height(q)[0] for q in g]; gap = h * .16; L = sum(w) + gap * (len(g) - 1); k = -L / 2
    for q, b in zip(g, w): x = F2.letter(x, q, .5 + (cy - .5) * z - height(q)[2] * b * z / H, b, a, z, .5 + (k + b / 2) * z / W, light, dark=.0); k += b + gap
    return x
LIN, U, VV = F2.LIN, F2.U, F2.VV
def frame(t, x8):
    """letters and light on picture t; None = leave it as it is"""
    for c in CARD:
        e = next(b for a, b, w in ROW if a == c)
        if c <= t < e:
            x = F2.card(LIN[x8], t, c, e, CARD[c])
            return x * (1 - float(ss(t, e - 22, e - 3))) if c == 1776 else x
    if 108 <= t < 120: return LIN[x8] * (1 - float(ss(t, 106, 119)))
    if 120 <= t < 132: return LIN[x8] * float(ss(t, 119, 132))
    for k, (a, n, small, name, year) in enumerate(NAMES):
        if a <= t < a + n:
            d = t - a; x = LIN[x8]; c = 19 if k % 2 == 0 else 11; x = x * max(0., 1 - float(ss(d, 3, 17 if c > 15 else 10))) if d < c else x
            x = F2.embers(x, t, .8 * float(ss(d, 6, 14)) * (1 - float(ss(d, n - 4, n - 1))), 60); gl = np.exp(-(((U - .5) / .40) ** 2 + ((VV - .5) / .26) ** 2))[..., None] * np.array((.055, .022, .009), 'f4'); out = 1 - float(ss(d, n - 7, n - 1)); x = x + gl * float(ss(d, 0, 6)) * out
            z = 1.02 + .0011 * d; li = 1.45 + 1.6 * np.exp(-d / 4.); up = -.035 if small is None else 0.
            if small: x = line(x, small, .338, 74, float(ss(d, 2, 8)) * out, z, li * .9)
            x = line(x, name, .50 + up, 168 if small else 132, float(ss(d, -1, 3)) * out, z, li); return line(x, year, .662 + up, 62, float(ss(d, 5, 12)) * out, z, li * .85)
    if 1536 <= t < 1776:
        if t < TITLE - 12: return None
        x = LIN[x8]; d = float(ss(t, TITLE - 10, TITLE + 14)); v = (1 - .36 * np.exp(-1.15 * (((U - .5) / .62) ** 2 + ((VV - .42) / .62) ** 2)))[..., None]; x = x * (1 - d * v) * (1 - d * np.array((-.06, .02, .12), 'f4')) * (1 - float(ss(t, 1712, 1738)))
        x = F2.embers(x, t, d * .9 * (1 - float(ss(t, 1758, 1772)))); z = 1 + .035 * float(1 - np.exp(-max(0, t - TITLE) / 40.)); g = lambda a: 1.45 + 1.3 * np.exp(-max(0, t - a) / 7.); off = 1 - float(ss(t, 1760, 1774))
        x = F2.letter(x, 'sun', .245, 330, float(ss(t, TITLE - 2, TITLE + 10)) * off, z, light=g(TITLE)); x = F2.letter(x, 'name', .50, 1500, float(ss(t, TITLE - 1, TITLE + 6)) * off, z, light=g(TITLE + 1), soft=40, dark=.8); return F2.letter(x, 'sub', .645, 860, float(ss(t, TITLE + 24, TITLE + 38)) * off, z, light=1.25)
    return None
def part(a0, b0, put):
    r = np.random.default_rng(5 + a0)
    for a, b, w in ROW:
        if b <= a0 or a >= b0: continue
        for t, x in enumerate(source(a, b, w), a):
            if t >= b0: break
            if t >= a0: y = frame(t, x); put(t, x if y is None else F2.out(y, r))
if __name__ == '__main__':
    for n in ('soon',): height(n)
    for a, b in zip(ROW, ROW[1:]): assert a[1] == b[0]
    assert ROW[-1][1] == END
    if A[2] == 'changes': P3.changes(['T2', 'T5', 'T9'])
    elif A[2] == 'part':
        p = P3.enc(f'{WORK}/part_{int(A[3]):04d}.mp4', '12', 'veryfast'); part(int(A[3]), int(A[4]), lambda t, x: p.stdin.write(x.tobytes())); p.stdin.close(); p.wait(); print('part', A[3], A[4])
    elif A[2] == 'one':
        for t in map(int, A[3].split(',')): part(t, t + 1, lambda t, x: cv2.imwrite(f'{A[4]}{t:04d}.jpg', x[..., ::-1]))
    else: f = sorted(glob.glob(WORK + '/part_*.mp4')); open(WORK + '/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in f)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', WORK + '/list.txt', '-c', 'copy', WORK + '/clean.mp4'], check=True)
