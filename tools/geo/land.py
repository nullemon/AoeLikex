# Cuts a real piece of country for a battle: python3 tools/geo/land.py <name>
# Reads tools/geo/places/<name>.json (how to write one: tools/geo/README.md), writes js/lands/<name>.js and a picture <cache>/land-<name>.png.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_opening, distance_transform_edt, gaussian_filter, label, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from heights import CACHE, Plan, grid, sample
from draw import arrow, font, flow, lie, nice, relief_picture, shade, streams_of, tint

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SHIFT = 29  # O in js/missions/kit.js: places are counted on the 72-tile square, whose corner lies 29 tiles inside the grid
RIM = 3     # tiles beyond the edge of the land whose height is kept

class Axis:
    """km on one axis of the screen <-> steps of the map (-n..n), with some strips given more or less room."""
    def __init__(self, half, n, strips):
        cuts = sorted({-half, half, *[max(-half, min(half, c)) for a, b, _ in strips for c in (a, b)]}); room = []
        for a, b in zip(cuts, cuts[1:]):
            m = (a + b) / 2; r = 1
            for p, q, k in strips:
                if p <= m <= q: r *= k
            room.append((b - a) * r)
        self.km = np.array(cuts); self.at = np.concatenate([[0], np.cumsum(room)]); self.at = (self.at / self.at[-1] * 2 - 1) * n
    def _go(self, x, a, b):
        x = np.asarray(x, float); y = np.interp(x, a, b); lo, hi = (b[1] - b[0]) / (a[1] - a[0]), (b[-1] - b[-2]) / (a[-1] - a[-2])
        return np.where(x < a[0], b[0] + (x - a[0]) * lo, np.where(x > a[-1], b[-1] + (x - a[-1]) * hi, y))
    def steps(self, km): return self._go(km, self.km, self.at)
    def back(self, s): return self._go(s, self.at, self.km)
    def metres(self): return [round(float((b - a) / (q - p) * 1000 * math.sqrt(2)), 1) for a, b, p, q in zip(self.km, self.km[1:], self.at, self.at[1:])] # to a tile

class Land:
    def __init__(self, R):
        self.R = R; self.W, self.H = R.get('size', [60, 70]); self.N = self.W + self.H; self.mid = self.N / 2 - SHIFT
        self.plan = Plan(R['centre'], R.get('north', 0), R.get('stretch', [1, 1])); self.hu, self.hv = R['km'][0] / 2, R['km'][1] / 2
        self.right, self.down = Axis(self.hu, self.W, R.get('across', [])), Axis(self.hv, self.H, R.get('down', []))
        self.marks = {k: self.tile(v) for k, v in R.get('marks', {}).items()}
        n = self.N; J, I = np.mgrid[0:n, 0:n]; self.X, self.Y = I + 0.5 - SHIFT, J + 0.5 - SHIFT
        s, d = I + J + 1 - n, I - J; self.ins = (np.abs(s) <= self.H) & (np.abs(d) <= self.W); self.kept = (np.abs(s) <= self.H + RIM) & (np.abs(d) <= self.W + RIM)
        self.S, self.D = np.clip(s, -self.H - RIM, self.H + RIM), np.clip(d, -self.W - RIM, self.W + RIM)
    # tiles [x, y] on the 72-tile square <-> lat, lon
    def from_ll(self, lat, lon):
        u, v = self.plan.uv(lat, lon); d, s = float(self.right.steps(u)), float(self.down.steps(v)); return ((s + d) / 2 + self.mid, (s - d) / 2 + self.mid)
    def to_ll(self, x, y): return self.plan.ll(float(self.right.back(x - y)), float(self.down.back(x + y - 2 * self.mid)))
    def tile(self, p):
        """A place in a recipe: [lat, lon], "x, y" in tiles, the name of a mark, or a mark and a way from it: ["Khamnor", tiles right, tiles down] as on the screen."""
        if isinstance(p, str):
            if p in getattr(self, 'marks', {}): return self.marks[p]
            try: x, y = p.split(','); return (float(x), float(y))
            except ValueError: raise SystemExit(f'unknown place "{p}"')
        if isinstance(p[0], str): x, y = self.tile(p[0]); r, q = p[1] / math.sqrt(2), p[2] / math.sqrt(2); return (x + r + q, y - r + q)
        if not (-90 <= p[0] <= 90): raise SystemExit(f'{p}: write lat first, then lon')
        return self.from_ll(*p)
    def near(self, line): # distance in tiles of every tile from a row of points
        best = np.full(self.X.shape, 1e9)
        for (a, b), (c, e) in zip(line, line[1:]) if len(line) > 1 else [(line[0], line[0])]:
            q = (c - a) ** 2 + (e - b) ** 2 or 1; t = np.clip(((self.X - a) * (c - a) + (self.Y - b) * (e - b)) / q, 0, 1); best = np.minimum(best, np.hypot(self.X - a - (c - a) * t, self.Y - b - (e - b) * t))
        return best
    def shape(self, o): # {"line": [...], "width": 5} or {"area": [...]} or {"at": place, "r": 6}
        if 'area' in o:
            im = Image.new('L', (self.N * 4, self.N * 4)); ImageDraw.Draw(im).polygon([((x + SHIFT) * 4, (y + SHIFT) * 4) for x, y in map(self.tile, o['area'])], fill=255)
            return np.asarray(im.resize((self.N, self.N), Image.BOX)) > 127
        if 'at' in o: return self.near([self.tile(o['at'])]) <= o.get('r', 5)
        return self.near(self.line(o)) <= o.get('width', 4) / 2
    def line(self, o):
        pts = [self.tile(p) for p in o['line']]
        return self.follow(pts, o['follow']) if o.get('follow') else pts
    def follow(self, pts, how):
        """Between the points given, "valley" runs along the lowest ground (a river), "easy" where walking is easiest (a road)."""
        n = self.N; Z = self.Z; idx = np.arange(n * n).reshape(n, n); rows, cols, cost = [], [], []; low = np.maximum(0, lie(Z, 1, 9)) if how == 'valley' else None
        for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = (slice(0, n - dj), slice(max(0, -di), n - max(0, di))); b = (slice(dj, n), slice(max(0, di), n - max(0, -di)))
            L = math.hypot(di, dj); dz = np.abs(Z[a] - Z[b]); rise = dz / (self.per * L); ok = self.kept[a] & self.kept[b]
            c = L * (1 + (rise * 25) ** 2 + (self.steep0[a] | self.steep0[b]) * 8) if how != 'valley' else L * (1 + 60 * rise) * (1 + (low[a] + low[b]) / 4) * np.exp((Z[a] + Z[b] - 2 * self.floor[a]) / 24)
            rows.append(idx[a][ok]); cols.append(idx[b][ok]); cost.append(c[ok])
        G = coo_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), (n * n, n * n)).tocsr(); out = []
        at = lambda p: int(np.argmin(np.where(self.kept, np.hypot(self.X - p[0], self.Y - p[1]), 1e9)))
        for p, q in zip(pts, pts[1:]):
            a, b = at(p), at(q); _, back = dijkstra(G, directed=False, indices=a, return_predecessors=True); way = [b]
            while way[-1] != a and back[way[-1]] >= 0: way.append(int(back[way[-1]]))
            out += [(self.X.flat[k], self.Y.flat[k]) for k in way[::-1]][1 if out else 0:]
        P = np.array(out); P = np.stack([gaussian_filter(P[:, c], 1.6, mode='nearest') for c in (0, 1)], 1) # tiles make steps: smooth them away
        keep = [0]
        for k in range(1, len(P) - 1): # drop points that lie on a straight line
            a, b = P[keep[-1]], P[k + 1]; t = np.linalg.norm(b - a) or 1
            if max(abs((b - a)[0] * (P[m] - a)[1] - (b - a)[1] * (P[m] - a)[0]) / t for m in range(keep[-1] + 1, k + 1)) > 0.35: keep.append(k)
        return [tuple(P[k]) for k in keep] + [tuple(P[-1])]

    def measure(self):
        R = self.R; U, V = self.right.back(self.D), self.down.back(self.S); per = self.per = 1000 * math.sqrt(2) * math.sqrt(self.hu * self.hv / (self.W * self.H)) # metres to a tile, on average
        fine = max(12, per / 3); hu, hv = max(self.hu, float(np.abs(U).max())), max(self.hv, float(np.abs(V).max())); A = grid(self.plan, hu, hv, fine); A = gaussian_filter(A, R.get('smooth', 25) / fine)
        for o in R.get('level', []): # ground that is not what it was: a reservoir, a dam, a mine
            m = self.real(o['area'], A.shape, hu, hv); A = np.where(m, np.minimum(A, o['to']) if o.get('cut') else o['to'], A); A = gaussian_filter(A, 1.5)
        gy, gx = np.gradient(A, fine); c, s, (se, sn) = math.cos(self.plan.a), math.sin(self.plan.a), self.plan.stretch
        T = np.degrees(np.arctan(np.hypot((gx * c + gy * s) * se, (gx * s - gy * c) * sn))) # as steep as it really is, whatever was stretched
        q = per / fine * 0.4
        pick = lambda M: map_coordinates(M, [(V + hv) * 1000 / fine * (A.shape[0] - 1) / (hv * 2000 / fine), (U + hu) * 1000 / fine * (A.shape[1] - 1) / (hu * 2000 / fine)], order=1, mode='nearest')
        self.Z = pick(gaussian_filter(A, q)); self.T = pick(gaussian_filter(T, q)); self.fine = (A, T, fine, hu, hv); self.floor = np.minimum.reduce([np.roll(self.Z, (a, b), (0, 1)) for a in (-4, 0, 4) for b in (-4, 0, 4)])
        g = max(1, int(round(max(A.shape) / 450))); C = A[::g, ::g]; acc, to = flow(C); low = C.ravel().copy(); near = R.get('valley', 0.25) / (fine * g / 1000) ** 2 * se * sn # catchment in square km from which a hollow counts as a valley
        for k in self.uphill(to):
            if to[k] >= 0 and acc.flat[k] < near: low[k] = low[to[k]]
        self.up = map_coordinates(gaussian_filter(C - low.reshape(C.shape), 0.8), [(V + hv) / (2 * hv) * (C.shape[0] - 1), (U + hu) / (2 * hu) * (C.shape[1] - 1)], order=1, mode='nearest') # height above the valley it drains to
        self.steep0 = self.T > R.get('steep', 15)
        if R.get('above'): self.steep0 |= self.up > R['above']
    def uphill(self, to): # every cell after the one it drains to
        kids = [[] for _ in to]; go = []
        for k, t in enumerate(to): (kids[t] if t >= 0 else go).append(k)
        for k in go: go.extend(kids[k])
        return go
    def real(self, area, shape, hu, hv):
        im = Image.new('L', (shape[1], shape[0])); pts = [self.plan.uv(*(p if not isinstance(p, str) else self.to_ll(*self.tile(p)))) for p in area]
        ImageDraw.Draw(im).polygon([((u + hu) / (2 * hu) * shape[1], (v + hv) / (2 * hv) * shape[0]) for u, v in pts], fill=1); return np.asarray(im) > 0

    def build(self):
        R = self.R; self.measure(); hold, scrub = R.get('steep', 15), R.get('slope', 8); K = np.full((self.N, self.N), '.'); steep = self.steep0.copy()
        for o in R.get('shut', []): steep |= self.shape(o)
        opened = np.zeros_like(steep)
        for o in R.get('open', []): opened |= self.shape(o)
        roads = [{'name': o.get('name', ''), 'line': self.line(o)} for o in R.get('road', [])]
        for r, o in zip(roads, R.get('road', [])): opened |= self.near(r['line']) <= o.get('clear', 3) / 2
        water, ford, bank, rivers = [np.zeros_like(steep) for _ in range(3)] + [[]]
        for o in R.get('river', []):
            line = self.line(o); w = o.get('width', 4); dist = self.near(line); bed = dist <= w / 2; dry = o.get('bed') == 'dry'; bank |= dist <= w / 2 + o.get('bank', 1.2)
            if dry: bank |= bed
            else:
                water |= bed
                for f in o.get('ford', []): ford |= bed & (np.hypot(self.X - self.tile(f)[0], self.Y - self.tile(f)[1]) <= max(o.get('fordwide', 7) / 2, w / 2 + 1))
            rivers.append({'name': o.get('name', ''), 'width': w, 'dry': dry, 'line': line})
        self.plots = []
        for o in R.get('lake', []): water |= self.shape(o)
        water &= ~ford; wet = water | ford; steep &= ~(opened | wet | bank)
        n = R.get('narrow', 3); walk = self.ins & ~steep & ~water # gullies narrower than this are no way for an army
        if n > 1: walk = (binary_opening(walk, np.ones((n, n))) | opened | ford | bank) & self.ins & ~water
        parts, count = label(walk); sizes = np.bincount(parts.ravel()); big = [k for k in range(1, count + 1) if sizes[k] >= R.get('pocket', 250)]; main = max(range(1, count + 1), key=lambda k: sizes[k]); self.parts = []
        for k in range(1, count + 1):
            if k not in big and k != main: walk[parts == k] = False # shelves and tops that nobody can reach
            elif k != main: self.parts.append(k); y, x = np.argwhere(parts == k).mean(0); print(f'  ! ground of {sizes[k]} tiles near tile {x - SHIFT + .5:.0f}, {y - SHIFT + .5:.0f} cannot be reached from the rest: open a way, or shut it')
        steep = ~walk & ~water
        K[(self.T > scrub) | (self.up > R.get('above', 1e9) * 0.5)] = '^'; K[opened & (self.T <= hold)] = '.'
        for key, c in (('field', 'a'), ('forest', 'f'), ('town', 't')):
            for o in R.get(key, []): K[self.shape(o) & (K != ('^' if c == 'a' else '')) ] = c
        K[bank] = 'd'; K[steep] = '#'; K[water] = '~'; K[ford] = '='
        # fields: plots of about 5 by 4 tiles with paths between them, wherever a whole one fits
        for j in range(0, self.N - 4, 5):
            for i in range((j // 5 % 2) * 3, self.N - 5, 6):
                if (K[j:j + 4, i:i + 5] == 'a').all(): self.plots.append([i - SHIFT, j - SHIFT, 5, 4])
        self.K = K; self.steep = steep; self.roads = roads; self.rivers = rivers; self.walk = walk
        for k, (x, y) in self.marks.items():
            i, j = int(math.floor(x + SHIFT)), int(math.floor(y + SHIFT)); inside = 0 <= i < self.N and 0 <= j < self.N and self.ins[j, i]
            print(f'  {k}: tile {x:.1f}, {y:.1f}' + ('' if inside else ' (outside the land)') + (' on steep ground' if inside and steep[j, i] else ' in the water' if inside and water[j, i] else ''))

    def under(self, up, at, band): # two places far apart on one land: above the line `at` (steps down the screen, 0 is the middle) lies the other one, with a closed strip of `band` steps between them
        self.own = (self.marks, self.roads, self.rivers); self.up_ = up; bend = at + 2.5 * np.sin(self.D / 11) + 1.5 * np.sin(self.D / 4.3 + 1); top = self.S < bend; strip = np.abs(self.S - bend) <= band; near = np.abs(self.S - at) < 3; lift = float(self.Z[near].mean() - up.Z[near].mean()); w = np.clip((at + band - self.S) / (2 * band), 0, 1); w = w * w * (3 - 2 * w)
        self.Z = self.Z * (1 - w) + (up.Z + lift) * w; self.K = np.where(top, up.K, self.K); self.K[strip] = '#'; parts, _ = label((self.K != '#') & (self.K != '~') & self.ins); self.K[(parts > 0) & (np.bincount(parts.ravel())[parts] < 250)] = '#'; here = lambda p, t: (p[0] + p[1] - 2 * self.mid < at) == t
        self.marks = {**{k: p for k, p in self.marks.items() if here(p, False)}, **{k: p for k, p in up.marks.items() if here(p, True)}}; self.plots = [p for p in self.plots if here((p[0], p[1]), False)] + [p for p in up.plots if here((p[0] + 5, p[1] + 4), True)]
        cut = lambda rows, t: [{**r, 'line': q} for r in rows for q in [[p for p in r['line'] if (p[0] + p[1] - 2 * self.mid < at - band) == t and abs(p[0] + p[1] - 2 * self.mid - at) > band]] if len(q) > 1]
        self.roads = cut(self.roads, False) + cut(up.roads, True); self.rivers = cut(self.rivers, False) + cut(up.rivers, True); self.upper = {'name': up.R['name'], 'at': at, 'centre': up.R['centre'], 'lift': round(lift, 1)}; print(f"  above step {at}: {up.R['name']}, its heights moved by {lift:.0f} m")

    def fort(self, plan): # the outline and the gates of a fort in whole tiles, for the mission that builds it
        t = lambda p: [int(math.floor(c)) for c in self.tile(p)]
        return {'wall': [t(p) for p in plan['wall']], 'gates': {k: {'at': t(g['at']), 'side': g['side']} for k, g in plan.get('gates', {}).items()}}

    def write(self):
        R = self.R; r1 = lambda pts: [[round(float(x), 1), round(float(y), 1)] for x, y in pts]; Z = self.Z; lo, hi = float(Z[self.kept].min()), float(Z[self.kept].max()); step = (hi - lo) / 8463 or 1
        code = [chr(c) for c in range(35, 127) if c != 92 and c != 96 and c != 39] # 89 signs that need no care in a text
        n = len(code); q = np.round((Z - lo) / (hi - lo or 1) * (n * n - 1)).astype(int); steps = (hi - lo) / (n * n - 1)
        rows = [''.join(self.K[j, i] for i in range(self.N) if self.kept[j, i]) for j in range(self.N)]; high = ''.join(code[q[j, i] // n] + code[q[j, i] % n] for j in range(self.N) for i in range(self.N) if self.kept[j, i])
        data = {'name': R['name'], 'title': R.get('title', R['name']), 'W': self.W, 'H': self.H, 'centre': R['centre'], 'north': R.get('north', 0), 'stretch': R.get('stretch', [1, 1]), 'metres': round(self.per, 1),
                'across': {'km': [round(float(v), 3) for v in self.right.km], 'at': [round(float(v), 2) for v in self.right.at], 'metres': self.right.metres()}, 'down': {'km': [round(float(v), 3) for v in self.down.km], 'at': [round(float(v), 2) for v in self.down.at], 'metres': self.down.metres()},
                'marks': {k: [round(float(c), 1) for c in v] for k, v in self.marks.items()}, 'roads': [{'name': r['name'], 'line': r1(r['line'])} for r in self.roads], 'rivers': [{**r, 'line': r1(r['line'])} for r in self.rivers],
                'plots': self.plots, **{k: R[k] for k in ('woods', 'trees', 'soil', 'crag') if k in R}, **({'plan': self.fort(R['plan'])} if 'plan' in R else {}), 'low': round(lo, 1), 'step': round(steps, 5), **({'upper': self.upper} if hasattr(self, 'upper') else {})}
        stamp = 0
        for ch in json.dumps(data) + ''.join(rows): stamp = (stamp * 31 + ord(ch)) & 0xffffffff
        data['stamp'] = stamp
        text = f"""// {data['title']}: the real ground, about {self.per:.0f} m to a tile. Made by `python3 tools/geo/land.py {R['name']}` from tools/geo/places/{R['name']}.json: change that, not this.
// ground: one sign for each tile, line by line. . open, ^ slope with scrub, # too steep to walk, ~ water, = ford, d bank or dry bed, f forest, a fields, t town
// Heights: Terrain Tiles on AWS (SRTM and others), see docs/licences.md.
import {{ real }} from '../lands.js';
export default real({{
"""
        for k, v in data.items(): text += f'  {k}: {json.dumps(v, ensure_ascii=False)},\n'
        text += "  ground: '" + '|'.join(rows) + "',\n  high: '" + high + "',\n})" + (f".with({{ starts: {json.dumps([[round(c, 1) for c in self.tile(p)] for p in R['starts']])} }})" if 'starts' in R else '') + ";\n"
        path = f"{ROOT}/js/lands/{R['name']}.js"
        with open(path + '.new', 'w') as f: f.write(text)
        os.replace(path + '.new', path); return path

    def picture(self, out, only=False):
        """Left: the measured ground with km. Right: the land of the game, both as they lie on the screen, with the numbers of the tiles."""
        A, T, fine, hu, hv = self.fine; w = 860; h = round(w * self.H / self.W); nu, nv = np.linspace(-self.hu, self.hu, w), np.linspace(-self.hv, self.hv, round(w * self.hv / self.hu))
        U, V = np.meshgrid(nu, nv); B = sample(self.plan, U, V, 2000 * self.hu / w); st = 2000 * self.hu / w; B = gaussian_filter(B, 1); left = relief_picture(B, st, streams_of(B, st, self.R.get('streams', 4 * self.hu * self.hv / 120))); d = ImageDraw.Draw(left, 'RGBA'); f = font(13); k = nice(self.hu / 4)
        lx, ly = lambda u: (u + self.hu) / (2 * self.hu) * w, lambda v: (v + self.hv) / (2 * self.hv) * left.height
        for n in range(-12, 13):
            u = n * k
            if abs(u) < self.hu: d.line([lx(u), 0, lx(u), left.height], fill=(0, 0, 0, 60)); d.text((lx(u) + 2, left.height - 3), f'{self.plan.ll(u, 0)[1]:.3f}E' if not self.R.get('north', 0) else f'{u:g} km', fill='#111', font=f, anchor='ls')
            if abs(u) < self.hv: d.line([0, ly(u), w, ly(u)], fill=(0, 0, 0, 60)); d.text((3, ly(u) - 2), f'{self.plan.ll(0, u)[0]:.3f}N' if not self.R.get('north', 0) else f'{u:g} km', fill='#111', font=f, anchor='ls')
        # the game's land
        col = {'.': (170, 178, 104), '^': (172, 156, 98), '#': (128, 112, 98), '~': (46, 104, 140), '=': (140, 176, 168), 'd': (214, 188, 130), 'f': (70, 108, 54), 'a': (206, 190, 96), 't': (206, 150, 118)}
        dd, ss = np.meshgrid(np.linspace(-self.W, self.W, w), np.linspace(-self.H, self.H, h)); x, y = (ss + dd) / 2 + self.N / 2, (ss - dd) / 2 + self.N / 2; I, J = np.clip(x.astype(int), 0, self.N - 1), np.clip(y.astype(int), 0, self.N - 1)
        P = np.array([[col[c] for c in row] for row in self.K], float)[J, I]; zz = map_coordinates(self.Z, [y - .5, x - .5], order=1, mode='nearest'); sh = shade(zz, self.per * math.sqrt(2) * 2 * self.W / w / 1.0); right = Image.fromarray(np.clip(P * (0.35 + 0.65 * sh[..., None]), 0, 255).astype('uint8')); e = ImageDraw.Draw(right, 'RGBA')
        sx, sy = lambda X, Y: ((X - Y) / self.W + 1) * w / 2, lambda X, Y: ((X + Y - 2 * self.mid) / self.H + 1) * h / 2
        lo, hi = -SHIFT, self.N - SHIFT; c = font(13)
        for n in range(lo + (-lo) % 10, hi, 10):
            for a, b, t in (((n, lo), (n, hi), f'x{n}'), ((lo, n), (hi, n), f'y{n}')):
                e.line([sx(*a), sy(*a), sx(*b), sy(*b)], fill=(0, 0, 0, 70 if n % 20 else 130))
                pts = [(a[0] + (b[0] - a[0]) * q / 400, a[1] + (b[1] - a[1]) * q / 400) for q in range(401)]; ins = [p for p in pts if 10 < sx(*p) < w - 30 and 14 < sy(*p) < h - 6]
                if ins:
                    for p in (ins[4], ins[-4]) if len(ins) > 8 else ins[:1]: e.text((sx(*p), sy(*p)), t, fill='#000' if t[0] == 'x' else '#5a1010', font=c, anchor='mm', stroke_width=2, stroke_fill=(255, 250, 235, 200))
        for r in self.roads: e.line([(sx(*p), sy(*p)) for p in r['line']], fill=(120, 60, 20, 230), width=3)
        for side, X, Y in ((d, None, None), (e, sx, sy)):
            marks, roads, rivers = (self.marks, self.roads, self.rivers) if X else getattr(self, 'own', (self.marks, self.roads, self.rivers))
            for name, p in marks.items():
                if X: a, b = X(*p), Y(*p)
                else: u, v = self.plan.uv(*self.to_ll(*p)); a, b = lx(u), ly(v)
                side.ellipse([a - 5, b - 5, a + 5, b + 5], fill='#c01818', outline='#fff'); side.text((a + 9, b), name, fill='#200', font=font(16), anchor='lm', stroke_width=3, stroke_fill='#fff')
            for r in roads + rivers:
                if not X: side.line([(lx(u), ly(v)) for u, v in (self.plan.uv(*self.to_ll(*p)) for p in r['line'])], fill=(120, 60, 20, 200) if 'width' not in r else (20, 60, 200, 200), width=3)
        if only: return left
        if hasattr(self, 'upper'): # above the line the ground of the other place
            y = int((self.upper['at'] / self.H + 1) / 2 * left.height); left.paste(self.up_.picture(None, True).crop((0, 0, w, y)), (0, 0)); d.line([0, y, w, y], fill='#fff', width=6)
        north = self.R.get('north', 0); arrow(d, w - 44, 70, north); arrow(e, w - 44, 70, north)
        km = nice(self.hu / 3); d.rectangle([20, 20, 20 + km / (2 * self.hu) * w, 26], fill='#111', outline='#fff'); d.text((20, 32), f'{km:g} km', fill='#111', font=font(15), stroke_width=2, stroke_fill='#fff')
        e.rectangle([20, 20, 20 + 10 * math.sqrt(2) * w / (2 * self.W), 26], fill='#111', outline='#fff'); e.text((20, 32), f'10 tiles, about {self.per * 10:.0f} m', fill='#111', font=font(15), stroke_width=2, stroke_fill='#fff')
        tall = max(left.height, h) + 40; im = Image.new('RGB', (2 * w + 30, tall), '#f4efe2'); im.paste(left, (0, 40)); im.paste(right, (w + 30, 40)); t = ImageDraw.Draw(im)
        t.text((6, 10), f"{self.R.get('title', self.R['name'])}: measured heights {A.min():.0f} to {A.max():.0f} m", fill='#111', font=font(17)); t.text((w + 36, 10), 'The land in the game: grey = too steep, ochre = slope with scrub. Lines: tiles x (black), y (red)', fill='#111', font=font(17)); im.save(out)

if __name__ == '__main__':
    name = sys.argv[1]; path = f'{HERE}/places/{name}.json'
    with open(path) as f: R = json.load(f)
    R['name'] = name; L = Land(R); print(R.get('title', name)); L.build(); up = R.get('upper')
    if up:
        with open(f"{HERE}/places/{up['of']}.json") as f: Q = json.load(f)
        Q['name'] = up['of']; U = Land(Q); print(Q['title']); U.build(); L.under(U, up['at'], up['band'])
    js = L.write(); out = sys.argv[2] if len(sys.argv) > 2 else f'{CACHE}/land-{name}.png'; L.picture(out)
    tiles = L.ins.sum(); print(f"  {L.per:.0f} m to a tile on average (across {L.right.metres()}, down {L.down.metres()}); steep {100 * (L.steep & L.ins).sum() / tiles:.0f} %, slope {100 * (L.K[L.ins] == '^').mean():.0f} %, water {100 * (L.K[L.ins] == '~').mean():.0f} %")
    print(f'  {js} ({os.path.getsize(js) / 1024:.0f} KB)\n  {out}')
