# The lands of the open match: eight real regions, cut from measured heights. python3 tools/geo/regions.py [name ...]
# Reads tools/geo/regions.json (the same recipes as tools/geo/README.md describes, but rivers and roads are kept as lines, so that the game can lay them on land of any size)
# and writes js/lands/regions.js, and pictures <cache>/region-<name>.png. Sources and what is guessed: docs/places/regions.md.
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening, gaussian_filter
from heights import CACHE
from land import HERE, ROOT, SHIFT, Land

W, H, STEP = 84, 98, 4  # the size the land is cut at (that of the widest), and how many steps lie between two kept heights
CODE = [chr(c) for c in range(35, 127) if c not in (92, 96, 39)]

def cut(name, R):
    R = {**R, 'name': name, 'size': [W, H]}; rivers, roads = R.pop('river', []), R.pop('road', [])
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
    row = lambda pts: [[round((x - y) / W, 4), round((x + y - 2 * L.mid) / H, 4)] for x, y in pts] # -1 to 1, to the right and down on the screen
    ruled = [{'name': o['name'], 'width': o.get('width', 4), **({'dry': True} if o.get('bed') == 'dry' else {}), 'line': row(L.line(o)), 'ford': [q[0] for q in ([row([L.tile(p)])] for p in o.get('ford', []))]} for o in rivers]
    ways = [{'name': o.get('name', ''), 'line': row(L.line(o))} for o in roads]
    # one sign for each place of a grid of 2W by 2H halves: every second one lies on a tile
    s, d = np.meshgrid(np.arange(-H, H + 1, 2), np.arange(-W, W + 1, 2), indexing='ij'); I, J = np.clip((s + d + n) // 2, 0, n - 1), np.clip((s - d + n) // 2, 0, n - 1)
    sign = K[J, I]; high = gaussian_filter(L.Z, 1)[J, I][::STEP // 2, ::STEP // 2]; lo, hi = float(high.min()), float(high.max()); c = len(CODE); q = np.round((high - lo) / (hi - lo) * (c * c - 1)).astype(int)
    text = ''.join(sign.ravel()); out = []; k = 0
    while k < len(text): # runs: the sign and how many
        m = k
        while m < len(text) and text[m] == text[k] and m - k < 1295: m += 1
        out.append(text[k] + (np.base_repr(m - k, 36).lower() if m - k > 1 else '') + ' '); k = m
    data = {'name': name, 'centre': R['centre'], 'km': R['km'], 'north': 0, 'grid': list(sign.shape[::-1]), 'ground': ''.join(out).strip(), 'hills': list(high.shape[::-1]), 'low': round(lo, 1), 'step': round((hi - lo) / (c * c - 1), 5), 'high': ''.join(CODE[v // c] + CODE[v % c] for v in q.ravel()),
            'starts': row([L.tile(p) for p in R['starts']]), 'marks': {k: row([v])[0] for k, v in L.marks.items()}, 'rivers': ruled, 'roads': ways}
    L.K = np.where(np.isin(K, list('1234')), '~', K); L.steep = K == '#'; L.roads = [{'name': o.get('name', ''), 'line': L.line(o)} for o in roads]; L.rivers = [{'name': o['name'], 'line': L.line(o), 'width': 1} for o in rivers]
    L.marks = {**L.marks, 'YOU': L.tile(R['starts'][0]), 'FOE': L.tile(R['starts'][1])}; L.picture(f'{CACHE}/region-{name}.png')
    print(f"{name}: {L.per:.0f} m to a tile on the widest land, heights {lo:.0f} to {hi:.0f} m, steep {100 * (K == '#')[L.ins].mean():.0f} %, water {100 * (K == '~')[L.ins].mean():.0f} %, {len(json.dumps(data)) / 1024:.0f} KB")
    return data

if __name__ == '__main__':
    with open(f'{HERE}/regions.json') as f: every = json.load(f)
    path = f'{CACHE}/regions-cut.json'; got = json.load(open(path)) if os.path.exists(path) else {}
    for name in sys.argv[1:] or every: got[name] = cut(name, every[name])
    json.dump(got, open(path, 'w'))
    if all(k in got for k in every):
        with open(f'{ROOT}/js/lands/regions.js', 'w') as f:
            f.write('// The real ground of the open match\'s regions. Made by `python3 tools/geo/regions.py` from tools/geo/regions.json: change that, not this. How it is read: js/regions.js.\n// Heights: Terrain Tiles on AWS (SRTM and others), see docs/licences.md.\nexport const GROUND = {\n' + ''.join(f'  {k}: {json.dumps(got[k], ensure_ascii=False)},\n' for k in every) + '};\n')
