# The lands of the open match: eight real regions, cut from measured heights. python3 tools/geo/regions.py [name ...]
# Reads tools/geo/regions.json (the same recipes as tools/geo/README.md describes, but rivers and roads are kept as lines, so that the game can lay them on land of any size)
# and writes js/lands/regions.js (the land of 25 December, still needed for saved games) and js/lands/regions_wide.js (the same places and the same scale, with the country farther out), and pictures <cache>/region-<name>.png. Sources and what is guessed: docs/places/regions.md.
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening, gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from heights import CACHE
from land import HERE, ROOT, SHIFT, Land

W, H, STEP = 84, 98, 4  # the size the land is cut at (that of the widest), and how many steps lie between two kept heights
CODE = [chr(c) for c in range(35, 127) if c not in (92, 96, 39)]

WIDE = 1.46 # how much farther out the wide cut reaches, to each side

def onward(L, line, water, others=()):
    """The rivers and roads of the recipes end at the old edge. From there they go on to the new one: a river along the lowest ground, a road where walking is easiest."""
    n = L.N; idx = np.arange(n * n).reshape(n, n); Z = L.Z; low = gaussian_filter(Z, 3); s, d = L.X + L.Y - 2 * L.mid, L.X - L.Y; w, h = L.W / WIDE, L.H / WIDE; rows, cols, cost = [], [], []
    inner = (np.abs(d) < w * 0.985) & (np.abs(s) < h * 0.985)
    for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, n - dj), slice(max(0, -di), n - max(0, di))); b = (slice(dj, n), slice(max(0, di), n - max(0, -di))); q = math.hypot(di, dj); ok = L.kept[a] & L.kept[b] & ~(inner[a] & inner[b])
        c = q * (1 + np.maximum(0, low[a] - np.percentile(low, 2)) / 6 + 40 * np.abs(Z[a] - Z[b]) / L.per) if water else q * (1 + (np.abs(Z[a] - Z[b]) / L.per * 25) ** 2 + (L.steep0[a] | L.steep0[b]) * 8); rows.append(idx[a][ok]); cols.append(idx[b][ok]); cost.append(c[ok])
    G = coo_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), (n * n, n * n)).tocsr(); edge = L.kept & ((np.abs(d) > L.W + 1) | (np.abs(s) > L.H + 1))
    def go(p, before):
        x, y = p[0] - p[1], p[0] + p[1] - 2 * L.mid
        if abs(x) < w * 0.955 and abs(y) < h * 0.955: return [] # it ends inside
        if any(L.near(o)[min(n - 1, max(0, int(p[1] + SHIFT))), min(n - 1, max(0, int(p[0] + SHIFT)))] < 5 for o in others): return [] # it flows into another river
        side = (d * np.sign(x) > L.W * 0.9) if abs(x) / w > abs(y) / h else (s * np.sign(y) > L.H * 0.9); a = int(np.argmin(np.hypot(L.X - p[0], L.Y - p[1]))); far, back = dijkstra(G, directed=False, indices=a, return_predecessors=True); goal = np.where((edge & side).ravel(), far, np.inf)
        if not np.isfinite(goal).any(): return []
        k = int(np.argmin(goal)); way = [k]
        while way[-1] != a and back[way[-1]] >= 0: way.append(int(back[way[-1]]))
        P = np.array([(L.X.flat[k], L.Y.flat[k]) for k in way[::-1]]); P = np.stack([gaussian_filter(P[:, c], 2.2, mode='nearest') for c in (0, 1)], 1)[4::5]; return [tuple(q) for q in P]
    return go(line[0], True)[::-1] + list(line) + go(line[-1], False)

def cut(name, R, k=1):
    if k > 1: R = {**R, **R.get('wide', {}), 'km': [v * k for v in R['km']]}
    W0, H0 = W, H; return cut_(name, R, W0 if k == 1 else round(W0 * k), H0 if k == 1 else round(H0 * k), k)

def cut_(name, R, W, H, k):
    wide = k > 1; R = {**R, 'name': name, 'size': [W, H]}; rivers, roads = R.pop('river', []), R.pop('road', [])
    L = Land({**R, 'river': [], 'road': []}); L.measure(); hold, scrub = R.get('steep', 15), R.get('slope', 8); n = L.N
    steep = binary_opening(L.steep0, np.ones((2, 2))); K = np.full((n, n), '.')
    K[(L.T > scrub) | (L.up > R.get('above', 1e9) * 0.5)] = '^'
    for key, c in (('forest', 'f'), ('field', 'a'), ('earth', 'd')):
        for o in R.get(key, []): K[L.shape(o) & (K == '.')] = c
    for o in R.get('shut', []): steep |= L.shape(o)
    for o in R.get('open', []): steep &= ~L.shape(o)
    K[steep] = '#'
    for o in R.get('sea', []): K[L.shape(o)] = '~'
    if 'level_of_sea' in R: K[(L.Z < R['level_of_sea']) & L.shape(R['shore'])] = '~'
    for o in R.get('lake', []): K[L.shape(o)] = str(o.get('age', 1)) # water from this age on
    W1, H1 = (W / WIDE, H / WIDE) if wide else (W, H); run = (lambda o, water: onward(L, L.line(o), water, [L.line(q) for q in rivers if q is not o and q.get('width', 4) > o.get('width', 4)] if water else [])) if wide else (lambda o, water: L.line(o))
    row = lambda pts: [[round((x - y) / W1, 4), round((x + y - 2 * L.mid) / H1, 4)] for x, y in pts] # -1 to 1 (the wide cut: -1.46 to 1.46, the same numbers for the same places), to the right and down on the screen
    ruled = [{'name': o['name'], 'width': o.get('width', 4), **({'dry': True} if o.get('bed') == 'dry' else {}), 'line': row(run(o, True)), 'ford': row([L.tile(p) for p in o.get('ford', [])])} for o in rivers]
    ways = [{'name': o.get('name', ''), 'line': row(run(o, False))} for o in roads]
    # one sign for each place of a grid of 2W by 2H halves: every second one lies on a tile
    s, d = np.meshgrid(np.arange(-H, H + 1, 2), np.arange(-W, W + 1, 2), indexing='ij'); I, J = np.clip((s + d + n) // 2, 0, n - 1), np.clip((s - d + n) // 2, 0, n - 1)
    sign = K[J, I]; high = gaussian_filter(L.Z, 1)[J, I][::STEP // 2, ::STEP // 2]; lo, hi = float(high.min()), float(high.max()); c = len(CODE); q = np.round((high - lo) / (hi - lo) * (c * c - 1)).astype(int)
    text = ''.join(sign.ravel()); out = []; m = k = 0
    while k < len(text): # runs: the sign and how many
        m = k
        while m < len(text) and text[m] == text[k] and m - k < 1295: m += 1
        out.append(text[k] + (np.base_repr(m - k, 36).lower() if m - k > 1 else '') + ' '); k = m
    data = {'name': name, **({'reach': WIDE} if wide else {}), 'centre': R['centre'], 'km': R['km'], 'north': 0, 'grid': list(sign.shape[::-1]), 'ground': ''.join(out).strip(), 'hills': list(high.shape[::-1]), 'low': round(lo, 1), 'step': round((hi - lo) / (c * c - 1), 5), 'high': ''.join(CODE[v // c] + CODE[v % c] for v in q.ravel()),
            'starts': row([L.tile(p) for p in R['starts']]), 'marks': {k: row([v])[0] for k, v in L.marks.items()}, 'rivers': ruled, 'roads': ways}
    L.K = np.where(np.isin(K, list('1234')), '~', K); L.steep = K == '#'; tiles = lambda l: [((v * H1 + u * W1) / 2 + L.mid, (v * H1 - u * W1) / 2 + L.mid) for u, v in l]; L.roads = [{'name': o['name'], 'line': tiles(o['line'])} for o in ways]; L.rivers = [{'name': o['name'], 'line': tiles(o['line']), 'width': 1} for o in ruled]
    L.marks = {**L.marks, 'YOU': L.tile(R['starts'][0]), 'FOE': L.tile(R['starts'][1])}; L.picture(f"{CACHE}/region-{name}{'-wide' if wide else ''}.png")
    print(f"{name}: {L.per:.0f} m to a tile on the widest land, heights {lo:.0f} to {hi:.0f} m, steep {100 * (K == '#')[L.ins].mean():.0f} %, water {100 * (K == '~')[L.ins].mean():.0f} %, {len(json.dumps(data)) / 1024:.0f} KB")
    return data

def write(got, file, head):
    with open(f'{ROOT}/js/lands/{file}', 'w') as f: f.write(head + ' How it is read: js/regions.js.\n// Heights: Terrain Tiles on AWS (SRTM and others), see docs/licences.md.\nexport const GROUND = {\n' + ''.join(f'  {k}: {json.dumps(v, ensure_ascii=False)},\n' for k, v in got.items()) + '};\n')

if __name__ == '__main__': # python3 tools/geo/regions.py [name ...]: the wide cut. With --old first: the narrow one, which changes the ground under old saved games
    old = '--old' in sys.argv; names = [a for a in sys.argv[1:] if a != '--old']
    with open(f'{HERE}/regions.json') as f: every = json.load(f)
    path = f"{CACHE}/regions-cut{'' if old else '-wide'}.json"; got = json.load(open(path)) if os.path.exists(path) else {}
    for name in names or every: got[name] = cut(name, every[name], 1 if old else WIDE); json.dump(got, open(path, 'w'))
    if all(k in got for k in every):
        got = {k: got[k] for k in every}
        if old: write(got, 'regions.js', "// The real ground of the open match's regions. Made by `python3 tools/geo/regions.py --old` from tools/geo/regions.json: change that, not this.")
        else: write(got, 'regions_wide.js', "// The real ground of the open match's regions, with the country farther out. Made by `python3 tools/geo/regions.py` from tools/geo/regions.json: change that, not this.")
