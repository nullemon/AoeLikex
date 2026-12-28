# Lays wide country round the field of a battle: python3 tools/geo/bigland.py <name ...>
# The field in js/lands/<name>.js stays tile for tile as it is. Round it comes the real country from the same recipe (tools/geo/places/<name>.json), the same measured heights
# and the same scale, cut small, medium or large (SIZES): rivers, roads and the coast run on, and there are woods, fields, small villages, stone, gold, fruit, and level room for a base.
# Writes the part `far` of js/lands/<name>.js and a picture <cache>/big-<name>.png. Run it again after land.py. How it is used: js/bigland.js, docs/places/bigland.md
# In a recipe, all of it optional: "far": { "size": "small" | "medium" | "large" | "huge" | "vast" (medium when it is not said; battles: huge, Chittor vast), "base": place, "base2": place, "hall": [x, y] (where the village of the battle stands, for the camp), "half": 6 (a smaller square for them), "shore": 4 (the straight sides of a drawn sea or lake become a shore), "course": {"river:start": [places]} (its way out there drawn by hand), "bend": 7 (softer bends of a river where it leaves the field), "woods": 0.16, "villages": 6, "sea": true, "ends": ["river:start"], "steep": 18, "open": [shapes], "shut": [shapes], "nofords": true, "note": "..." }
import heapq, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion, binary_opening, distance_transform_edt, gaussian_filter, label, map_coordinates, uniform_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import land as L0
from land import Land, HERE, ROOT
from heights import CACHE
from draw import font

SMALL, MOVE, GRID = 29, 91, 350         # the corner of the 72-tile square in the old grid; how far the old grid lies inside the new one (js/map.js)
O = SMALL + MOVE
SIZES = {'small': (106, 122), 'medium': (124, 142), 'large': (144, 166), 'huge': (152, 174), 'vast': (162, 188)} # 25,864, 35,216, 47,808, 52,896 and 60,912 tiles, all in one grid of 350
RIM, CELL = 3, 4              # tiles beyond the edge whose ground is kept; steps between two heights that are kept
CODE = [chr(c) for c in range(35, 127) if c not in (92, 96, 39)]
AROUND = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]

class Big(Land):
    def __init__(self, R, C):
        L0.SHIFT = SMALL; old = Land(R); far = self.far = R.get('far', {}); self.C = C; self.R = R
        self.right, self.down, self.plan, self.hu, self.hv, self.mid = old.right, old.down, old.plan, old.hu, old.hv, old.mid; self.per = 1000 * math.sqrt(2) * math.sqrt(old.hu * old.hv / (old.W * old.H)); self.oldmid = old.mid
        self.marks = {k: tuple(v) for k, v in C['marks'].items()}
        for k, v in old.marks.items(): self.marks.setdefault(k, v)
        L0.SHIFT = O; self.W, self.H = SIZES[far.get('size', 'medium')]; n = self.N = GRID; J, I = np.mgrid[0:n, 0:n]; self.I, self.J = I, J; self.X, self.Y = I + 0.5 - O, J + 0.5 - O
        s, d = I + J + 1 - n, I - J; self.s, self.d = s, d; self.ins = (np.abs(s) <= self.H) & (np.abs(d) <= self.W); self.kept = (np.abs(s) <= self.H + RIM) & (np.abs(d) <= self.W + RIM)
        lim = np.clip(s, -self.H - RIM, self.H + RIM) + n - 1; self.S = lim + 1 - 2 * O - 2 * self.mid; self.D = np.clip(d, -self.W - RIM, self.W + RIM) # steps from the middle of the old field
        so, do = self.X + self.Y - 2 * self.mid, self.D; self.so = so; self.core = (np.abs(so) <= C['H']) & (np.abs(d) <= C['W']) & (np.abs(so) + np.abs(d) <= C['H'] + C['W'] - 6) # the field of the battle, without its four outermost corners, which land.py closes
        m = C['N']; K = np.array(list(C['kind'])).reshape(m, m); Z = np.array(C['high'], float).reshape(m, m); self.CK = np.full((n, n), '#'); self.CZ = np.zeros((n, n))
        a = slice(max(0, MOVE), min(n, MOVE + m)); b = slice(0, a.stop - a.start); self.CK[a, a] = K[b, b]; self.CZ[a, a] = Z[b, b]; self.edge = self.core & binary_dilation(~self.core)
        self.outer = self.ins & ~self.core; self.gap, (q, k) = distance_transform_edt(~self.core, return_indices=True); self.gap_at = (q, k); self.last = self.CK[q, k] # what lies on the field where it is nearest
    def spot(self, p): return int(math.floor(p[1] + O)), int(math.floor(p[0] + O)) # place -> j, i
    def place(self, k): return (float(self.X.flat[k]), float(self.Y.flat[k]))

    # -------------------------------------------------------------- the ground
    def heights(self):
        R = self.R; hu0, hv0, W0, H0 = self.hu, self.hv, self.W, self.H; U, V = self.right.back(self.D), self.down.back(self.S)
        # measure() of land.py with the scale of the old field
        from heights import grid
        from draw import flow
        per = self.per; fine = max(12, per / 3); hu, hv = float(np.abs(U).max()) + 0.01, float(np.abs(V).max()) + 0.01; A = grid(self.plan, hu, hv, fine); A = gaussian_filter(A, R.get('smooth', 25) / fine)
        for o in R.get('level', []) + self.far.get('level', []):
            m = self.real(o['area'], A.shape, hu, hv); A = np.where(m, np.minimum(A, o['to']) if o.get('cut') else o['to'], A); A = gaussian_filter(A, 1.5)
        gy, gx = np.gradient(A, fine); c, s, (se, sn) = math.cos(self.plan.a), math.sin(self.plan.a), self.plan.stretch
        T = np.degrees(np.arctan(np.hypot((gx * c + gy * s) * se, (gx * s - gy * c) * sn))); q = per / fine * 0.4
        pick = lambda M: map_coordinates(M, [(V + hv) / (2 * hv) * (M.shape[0] - 1), (U + hu) / (2 * hu) * (M.shape[1] - 1)], order=1, mode='nearest')
        self.Z = pick(gaussian_filter(A, q)); self.T = pick(gaussian_filter(T, q)); self.fine = (A, T, fine, hu, hv); self.floor = np.minimum.reduce([np.roll(self.Z, (a, b), (0, 1)) for a in (-4, 0, 4) for b in (-4, 0, 4)])
        g = max(1, int(round(max(A.shape) / 600))); C = A[::g, ::g]; acc, to = flow(C); low = C.ravel().copy(); near = R.get('valley', 0.25) / (fine * g / 1000) ** 2 * se * sn
        for k in self.uphill(to):
            if to[k] >= 0 and acc.flat[k] < near: low[k] = low[to[k]]
        self.up = pick(gaussian_filter(C - low.reshape(C.shape), 0.8)); self.steep0 = self.T > self.far.get('steep', R.get('steep', 15))
        if R.get('above'): self.steep0 |= self.up > self.far.get('above', R['above'])
        o = self.ins & ~self.core; most = self.far.get('closed', 0.5) # a recipe that opens a fort in a wall of rock closes everything else: there the country is judged by its slope alone, so that at least half of it is open
        if self.steep0[o].mean() > most: s = max(12.0, float(np.quantile(self.T[o], 1 - most))); self.steep0 = self.T > s; self.notes = [f'open up to {s:.0f} degrees']; self.gentle = s * 0.6
        off = float(np.median((self.Z - self.CZ)[self.edge])); self.Z = self.Z - off if abs(off) > 0.05 and abs(off) < 30 else self.Z; self.seam = np.abs(self.Z - self.CZ)[self.edge]

    # -------------------------------------------------------------- water runs on
    def spill(self, seeds, block, sink=None): # sink: a way that goes up may not go down again by more than this many metres
        """From the seeds outwards over the ground, always the lowest next: for each tile where it came from, and the height one has to pass at the most."""
        n = self.N; Z = self.wind; to = np.full(n * n, -1); level = np.full(n * n, np.inf); q = []; order = []
        for k in seeds: level[k] = Z.flat[k]; heapq.heappush(q, (Z.flat[k], 0, k))
        done = np.zeros(n * n, bool); free = (self.kept & ~block).ravel()
        while q:
            z, l, k = heapq.heappop(q)
            if done[k]: continue
            done[k] = True; order.append(k); j, i = divmod(k, n)
            for a, b in AROUND:
                y, x = j + b, i + a
                if 0 <= x < n and 0 <= y < n:
                    m = y * n + x; v = max(z, Z.flat[m]); 
                    if free[m] and not done[m] and v < level[m] - 1e-9 and (sink is None or Z.flat[m] > z - sink): level[m] = v; to[m] = k; heapq.heappush(q, (v, l + 1, m))
        return to, level, order
    def rim(self): return self.kept & ((np.abs(self.s) >= self.H + 2) | (np.abs(self.d) >= self.W + 2))
    def smooth(self, P, hold, wide=2.2, ramp=5):
        P = np.array(P, float); Q = np.stack([gaussian_filter(P[:, c], wide, mode='nearest') for c in (0, 1)], 1); t = np.clip(np.arange(len(P)) / ramp, 0, 1)[:, None]; Q = P * (1 - t) + Q * t if hold else Q; keep = [0] # it leaves the old end without a jump
        for k in range(1, len(Q) - 1):
            a, b = Q[keep[-1]], Q[k + 1]; t = np.linalg.norm(b - a) or 1
            if max(abs((b - a)[0] * (Q[m] - a)[1] - (b - a)[1] * (Q[m] - a)[0]) / t for m in range(keep[-1] + 1, k + 1)) > 0.35: keep.append(k)
        return [tuple(Q[k]) for k in keep] + [tuple(Q[-1])]
    def melt(self, mine, inner, seed, grow=(6, 10), cut=(2, 4), sigma=4, allow=None, flat=(3, 4)): # allow: where it may grow its full depth; elsewhere only flat[0] to flat[0] + flat[1] tiles
        """Where field and country meet, no straight line. Ground of one kind on the field (`inner`) goes on into the country in broad lobes, grow[0] to grow[0] + grow[1] tiles deep,
        but only in front of that kind on the field; the same kind in the country (`mine`) stops short of the field where the field is not of it, in a thin uneven rim (cut).
        Farther out the country stays exactly as it was. Gives (what there is now, what was added, what was taken away)."""
        n = self.N; rnd = np.random.default_rng(seed); u = gaussian_filter(rnd.standard_normal((n, n)), 8); u = 1 / (1 + np.exp(-1.6 * u / u.std())) # 0 to 1, slowly along the edge
        reach = lambda r: np.exp(-(self.gap / (r[0] + r[1] * u)) ** 2) # 1 on the first tile outside, nothing beyond
        cnt = gaussian_filter(self.core.astype(float), sigma); share = gaussian_filter((inner & self.core).astype(float), sigma) / np.maximum(cnt, 1e-6) # how much of the field nearby is of that kind
        g = gaussian_filter(rnd.standard_normal((n, n)), 1.6); g = 0.12 * g / g.std(); front = inner[self.gap_at] # the nearest tile of the field is of that kind
        add = self.outer & front & (reach(grow) * share > 0.35 + g) & ~mine & ((True if allow is None else allow) | ((reach(flat) * share > 0.35 + g) if sum(flat) else False)); take = self.outer & ~front & (reach(cut) * (1 - share) > 0.45 + g) & mine
        return (mine | add) & ~take, add, take
    def leaves(self, p, near=8): # does a line that ends here go on beyond the old field? (steps to its edge)
        so, d = p[0] + p[1] - 2 * self.mid, p[0] - p[1]; return min(self.C['H'] - abs(so), self.C['W'] - abs(d)) < near
    def trim(self, line): # where the line last lies on the old field, and where it goes on
        return [p for p in line]
    def clip(self, line): # what the recipe drew beyond the old field is left out, up to a step past its edge: from there the ground itself leads on
        out = lambda p: float(self.gap[self.spot(p)]); line = list(line)
        while len(line) > 2 and out(line[-1]) > 1.5 and out(line[-2]) > 1.5: line.pop()
        if out(line[-1]) > 1.5:
            a, b = np.array(line[-2]), np.array(line[-1]); t = next((t for t in np.linspace(0, 1, 200) if out(tuple(a + (b - a) * t)) > 1.5), 1.0); line[-1] = tuple(a + (b - a) * t)
        return line
    def rivers_on(self):
        rnd = np.random.default_rng(11); f = gaussian_filter(rnd.standard_normal((self.N, self.N)), 3.5); self.wind = self.Z + f / f.std() * 1.1 # on dead level ground (the heights over a modern reservoir) a river still winds
        self.runs = []; taken = np.zeros((self.N, self.N), bool); n = self.N; no = set(self.far.get('ends', []))
        for r in sorted(range(len(self.C['rivers'])), key=lambda k: -self.C['rivers'][k]['width']):
            o = self.C['rivers'][r]; line = [tuple(p) for p in o['line']]; w = o['width']; run = {'of': r, 'before': [], 'after': []}
            if 'bend' in self.far: line = run['cut'] = self.clip(self.clip(line)[::-1])[::-1]
            for end in ('after', 'before'):
                if f"{o['name']}:{'end' if end == 'after' else 'start'}" in no: continue
                p = line[-1] if end == 'after' else line[0]
                if not self.leaves(p): continue
                # points of the recipe that already lie outside the old field are kept; from the last of them the ground leads on
                key = f"{o['name']}:{'end' if end == 'after' else 'start'}"
                if key in self.far.get('course', {}): # the way of the river drawn by hand, from the old edge outward
                    Q = [np.array(p, float)] + [np.array(self.tile(q), float) for q in self.far['course'][key]]; turn = np.random.default_rng(5).standard_normal(2000)
                    fine = [a + (b - a) * t for a, b in zip(Q, Q[1:]) for t in np.arange(0, 1, 1 / max(1, np.linalg.norm(b - a)))] + [Q[-1]]; bow = gaussian_filter(turn[:len(fine)], 5) * 5; fine = [tuple(v + np.array([1, -1]) * bow[k] * min(1, k / 8)) for k, v in enumerate(fine)]
                    pts = self.smooth(fine, True, 3)[1:]; run[end] = pts if end == 'after' else pts[::-1]; taken |= self.near([p] + pts) <= 1.2; continue
                j, i = self.spot(p)
                if not (0 <= i < n and 0 <= j < n) or not self.kept[j, i]: continue
                block = binary_dilation(self.core, np.ones((3, 3)), int(w / 2 + 1.5))
                reach = np.hypot(self.X - p[0], self.Y - p[1]); block &= ~((reach < w + 7) & ~self.core); k0 = int(np.argmin(np.where(self.core | ~self.kept, 1e9, reach))); block.flat[k0] = False # it goes on from the first tile outside
                back = line[-4:] if end == 'after' else line[:4][::-1]; v = np.array(p, float) - np.mean(np.array(back[:-1], float), 0) if len(back) > 1 else np.zeros(2); lead = [] # first on in its own direction, then where the ground leads: no hook at the edge
                if np.linalg.norm(v) > 0.5:
                    v = v / np.linalg.norm(v); goal = 7 + 2 * w
                    for t in np.arange(0.5, 24, 0.5):
                        q = (p[0] + v[0] * t, p[1] + v[1] * t); jj, ii = self.spot(q)
                        if not (0 <= ii < n and 0 <= jj < n) or not self.kept[jj, ii]: lead = []; break
                        if not self.core[jj, ii]: lead.append(q)
                        if self.gap[jj, ii] >= goal: break
                    else: lead = []
                    if lead: kl = self.spot(lead[-1]); k0 = kl[0] * n + kl[1]; along = self.near([p] + lead) <= w / 2 + 1; block = (block | (self.gap < goal - 1)) & ~along; block.flat[k0] = False # and once out, it does not come back towards the field
                rim = np.flatnonzero((self.rim() & ~block).ravel())
                if end == 'after':
                    goals = np.concatenate([rim, np.flatnonzero((taken & ~self.core & ~block).ravel())]); to, level, _ = self.spill(goals, block); k = k0; way = [k]
                    while to[k] >= 0 and len(way) < 900: k = int(to[k]); way.append(k)
                else:
                    to, level, order = self.spill([k0], block, self.far.get('sink', 5)); acc = np.ones(n * n)
                    for k in reversed(order):
                        if to[k] >= 0: acc[to[k]] += acc[k]
                    ok = [k for k in rim if np.isfinite(level[k])]
                    base = float(self.Z.flat[k0]); ok = ok or [k0]; dist = lambda k: math.hypot(self.X.flat[k] - p[0], self.Y.flat[k] - p[1]); best = min(ok, key=lambda k: level[k] + 0.02 * dist(k)); climb = level[best] - base
                    if best == k0 or climb > self.far.get('climb', max(12, self.per * dist(best) * 0.035)): # no valley comes from beyond the edge: up the main stream to its spring
                        k = k0; way = [k]; kids = {}
                        for m in order:
                            if to[m] >= 0: kids.setdefault(int(to[m]), []).append(m)
                        while k in kids and acc[k] > 60: k = max(kids[k], key=lambda m: acc[m]); way.append(int(k))
                        run['spring'] = True
                    else:
                        k = int(best); way = [k]
                        while to[k] >= 0: k = int(to[k]); way.append(k)
                        way = way[::-1]
                if len(way) < 4: continue
                pts = self.smooth([p] + lead[::2] + [self.place(k) for k in way[1:]], True, max(4.5, self.far.get('bend', 2.2 + w / 3)), 3); pts = pts[1:] # soft bends: the new stretch leaves the old end gently and is smoothed over a longer run
                run[end] = pts if end == 'after' else pts[::-1]
                taken |= self.near([p] + pts) <= 1.2
            full = run['before'] + line + run['after']; run['line'] = full; run['width'] = w; run['dry'] = bool(o.get('dry')); run['name'] = o.get('name', ''); self.runs.append(run)
        self.runs.sort(key=lambda r: r['of'])

    # -------------------------------------------------------------- roads run on
    def graph(self, walk, water):
        f = gaussian_filter(np.random.default_rng(31).standard_normal((self.N, self.N)), 6); self.rough = np.clip(0.5 + 0.35 * f / f.std(), 0, 2) + 1.2 * ((self.gap < 9) & (self.gap > 0)) # a track wanders a little, and does not run along the edge of the field
        n = self.N; idx = np.arange(n * n).reshape(n, n); rows, cols, cost = [], [], []
        for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = (slice(0, n - dj), slice(max(0, -di), n - max(0, di))); b = (slice(dj, n), slice(max(0, di), n - max(0, -di))); Ln = math.hypot(di, dj); rise = np.abs(self.Z[a] - self.Z[b]) / (self.per * Ln); ok = self.kept[a] & self.kept[b]
            c = Ln * (1 + self.rough[a] + (rise * 25) ** 2 + (~walk[a] | ~walk[b]) * 30 + ((~walk[a] & self.core[a]) | (~walk[b] & self.core[b])) * 400 + (water[a] | water[b]) * 14 + (self.core[a] | self.core[b]) * 3); rows.append(idx[a][ok]); cols.append(idx[b][ok]); cost.append(c[ok])
        return coo_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), (n * n, n * n)).tocsr()
    def walkto(self, G, p, goals):
        j, i = self.spot(p); dist, back = dijkstra(G, directed=False, indices=j * self.N + i, return_predecessors=True); k = min(goals, key=lambda g: dist[g]); way = [int(k)]
        while back[way[-1]] >= 0: way.append(int(back[way[-1]]))
        return way[::-1], float(dist[k])

    # -------------------------------------------------------------- all of it
    def make(self):
        R, far, C, n = self.R, self.far, self.C, self.N; self.notes = []; self.gentle = None; self.heights(); self.rivers_on(); notes = self.notes
        steep = self.steep0.copy()
        old = np.zeros_like(steep)
        for o in R.get('shut', []): old |= self.shape(o)
        if old[self.outer].mean() > 0.4: # the recipe closes everything but its fort: the country is judged by its slope instead
            s = max(12.0, float(np.quantile(self.T[self.outer], 0.62))); steep = self.T > s; self.gentle = s * 0.6; notes.append(f'open up to {s:.0f} degrees'); old &= self.gap < 3
        f = gaussian_filter(np.random.default_rng(23).standard_normal((n, n)), 2.5); old &= self.gap < 6 + 3 * f / f.std() # what a recipe closed was meant for the field; it does not end like a cut cake
        steep |= old; shut = np.zeros_like(steep)
        for o in far.get('shut', []): shut |= self.shape(o)
        steep |= shut
        opened = np.zeros_like(steep)
        for o in R.get('open', []) + far.get('open', []): opened |= self.shape(o)
        water, ford, bank = [np.zeros_like(steep) for _ in range(3)]
        for r in self.runs:
            o = next((q for q in R.get('river', []) if q.get('name', '') == r['name']), {}); dist = self.near(r['line']); w = r['width']; bed = dist <= w / 2; bank |= dist <= w / 2 + o.get('bank', 1.2); r['dist'] = dist; r['bed'] = bed
            if not r['dry']: water |= bed
            else: bank |= bed
        for o in R.get('lake', []) + far.get('lake', []):
            m = self.shape(o)
            sh = far.get('shore', 4 if (m & self.outer).sum() > 30 else 0) # a lake that reaches out of the field gets a shore out there unless the recipe says otherwise
            if sh: m &= self.core | (distance_transform_edt(m) > np.clip(self.gap / 4, 0, 1) * np.clip(sh * (1 + 0.8 * f / f.std()), 0, 3 * sh)) # the straight side of a polygon, drawn for the field, becomes a shore
            water |= m
        sea = far.get('sea'); wetrim = self.edge & (self.CK == '~') & (self.CZ < 3)
        if sea is None: sea = wetrim.sum() > 25 and (self.Z[self.rim()] < 0.4).sum() > 60
        if sea:
            low = gaussian_filter(self.Z, 0.7) < far.get('sealevel', 0.4); parts, c = label(low & self.kept & ~self.core); size = np.bincount(parts.ravel()); beach = binary_dilation(wetrim, np.ones((3, 3)), 2)
            for k in range(1, c + 1):
                if size[k] > 60 and ((parts == k) & (self.rim() | beach)).any(): water |= parts == k
            self.sea = water & low; bank |= binary_dilation(self.sea, np.ones((3, 3)), 1) & ~water; notes.append('sea')
        # still water that leaves the old field and is no river of the recipe goes on for a little and ends as a bay
        loose = self.edge & (self.CK == '~') & ~binary_dilation(water & ~self.core, np.ones((3, 3)))
        if loose.any():
            parts, c = label(loose, np.ones((3, 3)))
            for k in range(1, c + 1):
                m = parts == k; r = max(1.5, m.sum() * 0.5); y, x = np.argwhere(m).mean(0); water |= (np.hypot(self.J - y, self.I - x) <= r) & ~self.core; notes.append(f'water ends as a bay at {x - O:.0f}, {y - O:.0f} ({m.sum()} tiles)')
            bank |= binary_dilation(water, np.ones((3, 3)), 1) & ~water & ~self.core
        water = np.where(self.core, self.CK == '~', water); fords0 = {r['of']: bool(((self.CK == '=') & self.core & r['bed']).any()) for r in self.runs}
        # rock that the recipe drew on the field for the sake of the battle does not stop at its edge like a cut cake
        free = self.outer & self.kept & ~steep & ~water; lab, c = label(free); big = np.isin(lab, np.flatnonzero(np.bincount(lab.ravel()) >= 4000)) & (lab > 0) # open country in large pieces: a small one is never made smaller, so that none falls under the size at which joined() shuts it
        rock, _, take = self.melt(steep, self.CK == '#', 41, grow=(3, 4), allow=big, flat=(0, 0)) # rock of the field goes on 3 to 7 tiles in lobes: enough that its edge is no line, little enough that it closes no country that was open # rock of the field goes on into the country, and rock of the country stops short of open field, both with an uneven edge
        lab, c = label(take, np.ones((3, 3))) # but no way is made by it: a pocket of rock taken away that would join the field to open country is shut again
        if c: bad = np.unique(lab[binary_dilation(self.outer & self.kept & ~steep & ~water, np.ones((3, 3))) & (lab > 0)]); rock |= np.isin(lab, bad[bad > 0])
        steep = rock | shut | (self.outer & (self.last == '#') & (self.gap < np.clip(5.5 + 3 * f / f.std(), 1, 14))) # what was shut before stays shut: no new way anywhere
        steep &= ~(opened | water | bank); narrow = R.get('narrow', 3)
        walk = np.where(self.core, ~np.isin(self.CK, ['#', '~']), self.kept & ~steep & ~water)
        open3 = binary_opening(walk, np.ones((narrow, narrow))) if narrow > 1 else walk; walk = np.where(self.core, walk, open3 | (walk & (opened | bank)))
        if far.get('apart'): # two places of the battle that no way joins: the country belongs to the side where the player begins, the other keeps its old edge
            parts, c = label(walk & self.core); j, i = self.spot((C['battles'] or [C])[0]['starts'][0]); own = parts[np.unravel_index(np.argmin(np.where(walk & self.core, np.hypot(self.J - j, self.I - i), 1e9)), walk.shape)]
            f = gaussian_filter(np.random.default_rng(29).standard_normal((n, n)), 1.8); u = gaussian_filter(np.random.default_rng(31).standard_normal((n, n)), 8); u = 1 / (1 + np.exp(-1.6 * u / u.std())) # broad lobes, so that the ring is rock country round the other place and not a band along its edge
            away = distance_transform_edt(~((parts > 0) & (parts != own))); mine_ = distance_transform_edt(~(parts == own)); v = gaussian_filter(np.random.default_rng(37).standard_normal((n, n)), 7); v = 1 / (1 + np.exp(-1.6 * v / v.std()))
            inner = np.minimum(2 + 14 * v, np.maximum(0, (mine_ - 8) / 3)) # the ground of the other place runs out a few tiles before the rock begins, so that its edge is no line of rock; where the two places come near each other the ring starts at the field, and stays shut
            whole = (away < inner + np.clip(5 + 9 * u + 2.2 * f / f.std(), 3, 18)) & ~self.core; deep = distance_transform_edt(whole | ((parts > 0) & (parts != own))) # the ground that the ring holds in, and how far each tile lies from beyond it
            strip = (away < inner) & (deep > 2.5) & ~self.core; ring = whole & ~strip; self.foreign = (away < 2) | strip # the open strip lies at least two tiles inside the rock all round: the ring cannot leak
            old = (away < np.clip(5 + 2.2 * f / f.std(), 2.5, 12)) & ~self.core; k0 = np.unravel_index(np.argmin(np.where(walk & self.core, np.hypot(self.J - j, self.I - i), 1e9)), walk.shape)
            reach = lambda r: (lambda p: int((p == p[k0]).sum()))(label(walk & ~r & self.ins)[0]) # how much ground the player can reach from where he begins
            room = lambda r: int((walk & ~r & self.outer).sum()) # open country left
            if reach(ring) > reach(old) * 1.005 or (room(old) < 6000 and room(ring) < room(old) * 0.97): ring = old; self.foreign = away < 2; self.notes.append('apart: the old ring kept') # the softer ring is taken only where it opens nothing to the player and closes little of the country
            walk &= ~ring; steep |= ring; self.ring = old # the cutting of ways (joined) sees the same ring as before, so that it opens nothing new
        # ---- roads: every road that leaves the old field goes on to the edge
        self.roads = []; rim = self.rim(); G = self.graph(walk, water); used = []
        for name, line in zip([''] * 99, C['roads']):
            for p, q in ((line[0], line[min(3, len(line) - 1)]), (line[-1], line[-min(4, len(line))])):
                if hasattr(self, 'foreign') and self.foreign[tuple(np.clip(self.spot(p), 0, n - 1))]: continue
                if not self.leaves(p, 16) or any(math.dist(p, u) < 9 for u in used): continue
                a = math.atan2(p[1] - self.mid, p[0] - self.mid); out = np.flatnonzero((rim & (np.cos(np.arctan2(self.Y - self.mid, self.X - self.mid) - a) > 0.95) & walk & ~water).ravel())
                if not len(out): continue
                way, dist = self.walkto(G, p, out); used.append(p); self.roads.append(self.smooth([tuple(p)] + [self.place(k) for k in way[1:]], True))
        # ---- fords: where a road crosses, and otherwise now and then, if the river has fords on the old field
        def allow(r): return not r['dry'] and not far.get('nofords') and (fords0[r['of']] or r['width'] <= 3) and r['width'] < 9
        def cross(p, r):
            nonlocal ford; w = r['width']; ford |= r['bed'] & ~self.core & (np.hypot(self.X - p[0], self.Y - p[1]) <= max(3.5, w / 2 + 1.6))
        for r in self.runs:
            if not allow(r): continue
            for part in (r['before'][::-1], r['after']):
                run = 0; last = None
                for a, b in zip(part, part[1:]):
                    for t in np.linspace(0, 1, 6)[1:]:
                        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); run += math.dist(a, b) / 5; j, i = self.spot(p)
                        if not (0 <= i < n and 0 <= j < n) or not self.ins[j, i] or self.core[j, i]: continue
                        byroad = any(np.min(np.hypot(*(np.array(l) - p).T)) < 1.5 for l in map(dense, self.roads))
                        if (byroad and (last is None or math.dist(last, p) > 9)) or run > 34: cross(p, r); run = 0; last = p
        water &= ~ford | self.core; walk |= ford & ~self.core
        self.water, self.ford, self.bank = water, ford, bank
        self.level = (self.T < (self.gentle or R.get('slope', 8))) & (True if self.gentle else ~(self.up > R.get('above', 1e9) * 0.5))
        # ---- what cannot be reached from the field is closed; a part that is large gets a way
        main = self.joined(walk, opened, notes); o = self.outer & main
        if o.any() and self.level[o].mean() < 0.3: s = float(np.quantile(self.T[o], 0.45)); self.level = self.T < s; notes.append(f'hill country: up to {s:.0f} degrees counts as level')
        self.settle(main, walk)
        self.paint(walk)

    def joined(self, walk, opened, notes):
        left = np.zeros_like(walk)
        for turn in range(12):
            parts, c = label(walk & self.ins & ~left); size = np.bincount(parts.ravel()); inner = np.bincount(parts[self.core], minlength=c + 1); inner[0] = 0; mainpart = int(inner.argmax()); mine = {k for k in range(1, c + 1) if inner[k] > 200} | {mainpart}
            rest = sorted([k for k in range(1, c + 1) if k not in mine and inner[k] == 0 and size[k] >= (120 if turn > 5 else 350)], key=lambda k: -size[k])
            if not rest: break
            k = rest[0]; m = parts == k; dry = ~self.water; G = self.graph(walk, self.water); a = int(np.flatnonzero(m.ravel())[np.argmin(self.gap[m])]); goal = np.flatnonzero(np.isin(parts, list(mine)).ravel()); way, _ = self.walkto(G, self.place(a), goal); line = [self.place(q) for q in way]; near = self.near(line) <= 2.2
            if (near & self.water).sum() > 60 or turn == 11 or (hasattr(self, 'ring') and (near & self.ring).any()):
                if size[k] >= 2000 or self.level[m].mean() > 0.6: left |= m; notes.append(f'{size[k]} tiles stay open, but no way leads there') # to be looked at, and nothing more
                else: walk[m] = False; notes.append(f'{size[k]} tiles beyond water or rock are closed')
                continue
            cut = near & ~walk & ~self.core; self.ford |= cut & self.water; self.water &= ~cut; walk |= cut; opened |= cut
        parts, c = label(walk & self.ins); size = np.bincount(parts.ravel()); inner = np.bincount(parts[self.core], minlength=c + 1)
        for k in range(1, c + 1):
            if inner[k] == 0 and not left[parts == k].any(): walk[parts == k] = False
        j, i = self.spot((self.C['battles'] or [self.C])[0]['starts'][0]); j2, i2 = np.unravel_index(np.argmin(np.where(walk & self.core, np.hypot(self.J - j, self.I - i), 1e9)), walk.shape); parts, c = label(walk & self.ins); main = parts == parts[j2, i2]; size = np.bincount(parts[self.outer], minlength=c + 1); size[0] = 0; self.cut = False
        if (main & self.outer).sum() < 2000: self.cut = True; notes.append(f'THE START ({int(main.sum())} tiles) IS CUT OFF from the country ({int(size.max())})'); main = parts == int(size.argmax())
        return main

    # -------------------------------------------------------------- people: base, villages, ore, woods
    def settle(self, main, walk):
        R, far, C, n = self.R, self.far, self.C, self.N; rnd = np.random.default_rng(int.from_bytes(C['name'].encode()[:6], 'big')); out = self.outer & main & ~self.water & ~self.ford & ~self.bank
        self.wood_kept = np.zeros((n, n), bool); good = out & self.level; self.wood = np.zeros((n, n), bool); self.bare = np.zeros((n, n), bool); self.town = np.zeros((n, n), bool); self.plots, self.huts, self.sights, self.ore, self.villages, self.bases, self.lakes, self.herds = [], [], [], [], [], [], [], []
        self.foes = []
        road = np.full((n, n), 1e9)
        for l in self.roads + [r for r in C['roads']]: road = np.minimum(road, self.near(l))
        wet = distance_transform_edt(~(self.water | (self.core & (self.CK == '~')))); inland = np.minimum(self.W - np.abs(self.d), self.H - np.abs(self.s))
        cost = np.where(walk & self.ins, 1.0, np.inf); idx = np.arange(n * n).reshape(n, n); rows, cols, w = [], [], []
        for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = (slice(0, n - dj), slice(max(0, -di), n - max(0, di))); b = (slice(dj, n), slice(max(0, di), n - max(0, -di))); ok = walk[a] & walk[b] & self.ins[a] & self.ins[b]; rows.append(idx[a][ok]); cols.append(idx[b][ok]); w.append(np.full(ok.sum(), math.hypot(di, dj)))
        G = coo_matrix((np.concatenate(w), (np.concatenate(rows), np.concatenate(cols))), (n * n, n * n)).tocsr()
        def steps(p):
            j, i = self.spot(p); free = walk & self.ins & main; k = int(np.argmin(np.where(free, np.hypot(self.J - j, self.I - i), 1e9))); return dijkstra(G, directed=False, indices=k).reshape(n, n)
        # ---- the base: 24 by 24 tiles, level, open, outside the old field
        share = lambda M, q: uniform_filter(M.astype(float), q, mode='constant')
        sides = []
        for b in C['battles'] or [{'id': '', 'starts': C['starts']}]:
            if all(math.dist(b['starts'][0], s[1][0]) > 14 for s in sides): sides.append((b['id'], b['starts']))
        for q, (bid, (own, foe)) in enumerate(sides):
            if self.cut or far.get('base') is False: break
            a, b = steps(own), steps(foe); fix = far.get('base' if q == 0 else 'base2')
            clash = np.zeros((n, n))
            for p in self.bases: clash += (np.hypot(self.X - p['at'][0], self.Y - p['at'][1]) < 40) * 1e4
            a, b = np.where(np.isfinite(a), a, 1e6), np.where(np.isfinite(b), b, 1e6); why = ''
            for need, most, lead, half in ((0.97, 80, 8, 12), (0.9, 90, 8, 12), (0.8, 90, 4, 12), (0.6, 90, 0, 12), (0.9, 90, 0, 8), (0.6, 90, 0, 8)): # more than 90 steps away, or nearer to the enemy, a village is of no use
                q_ = 2 * half + 1; fits = share(good & (inland > 2), q_); ok = (share(self.outer & (inland > 2) & ~self.water & ~self.ford, q_) > 0.985) & (fits >= need) & (a < most) & (b - a > lead)
                if ok.any(): break
            value = np.where(ok, np.maximum(a, 28) + np.maximum(0, 40 + a - b) * 0.8 + np.maximum(0, wet - 26) * 0.5 + (1 - fits) * 60 + clash, np.inf)
            if fix: half = far.get('half', 12); x, y = self.tile(fix); j, i = self.spot((x, y))
            elif np.isfinite(value).any(): j, i = np.unravel_index(np.argmin(value), value.shape)
            else: self.notes.append(f'no place for a base within 90 steps ({bid})'); continue
            p = (float(i - O), float(j - O)); sq = (np.abs(self.I - i) <= half) & (np.abs(self.J - j) <= half); share_ = float((good & sq).sum() / sq.sum()); made = sq & ~walk & ~self.water & ~self.core
            walk[made] = True; main |= made; good |= sq & self.outer & ~self.water; self.bare |= sq; self.bases.append({'at': p, 'half': half, 'slot': q, 'way': round(float(a[j, i])), 'foe': round(float(b[j, i])), 'level': round(share_, 2), 'made': int(made.sum()), 'water': round(float(wet[j, i])), 'for': bid})
        # ---- the enemy's camp: a level open square of 24 by 24 outside the field, on his side, 60 to 110 steps on foot from the player's hall (his base, or else where he begins)
        for q, (bid, (own, foe)) in enumerate(sides):
            if self.cut: break
            hall = (q == 0 and far.get('hall')) or next((B['at'] for B in self.bases if B['slot'] == q), own); h, a, b = steps(hall), steps(own), steps(foe) # hall: where the battle really builds its village, if that is not the base
            h, a, b = [np.where(np.isfinite(v), v, 1e6) for v in (h, a, b)]; apart_ = np.ones((n, n), bool)
            for u in [x['at'] for x in self.bases + self.foes]: apart_ &= np.hypot(self.X - u[0], self.Y - u[1]) > 36
            apart_ &= np.hypot(self.X - hall[0], self.Y - hall[1]) > 56 # and never nearer the hall than that in a straight line
            for need, side, both, lo, hi in ((0.97, True, True, 62, 108), (0.9, True, True, 62, 108), (0.9, True, False, 62, 108), (0.8, False, True, 60, 110), (0.8, False, False, 60, 110), (0.6, False, False, 56, 100), (0.35, False, False, 56, 100), (0.2, False, False, 56, 100), (0.0, False, False, 56, 110), (0.6, False, False, 56, 170), (0.2, False, False, 56, 170), (0.0, False, False, 56, 170), (0.6, False, False, 56, 150), (0.35, False, False, 56, 220)):
                fits = share(good & (inland > 2), 25); ok = (share(self.outer & (inland > 2) & ~self.water & ~self.ford, 25) > 0.985) & (fits >= need) & (h >= lo) & (h <= hi) & apart_ & main
                if side: ok &= b < a
                if hi not in (150, 220): ok &= np.hypot(self.X - hall[0], self.Y - hall[1]) <= 100 # never far off in a straight line, though the way may wind
                if both: ok &= (a >= 60) & (a <= 110)
                if ok.any(): break
            if not ok.any(): self.notes.append(f'NO PLACE FOR THE ENEMY CAMP ({bid})'); continue
            value = np.where(ok, np.abs(h - 80) * 0.5 + np.minimum(b, 400) * 0.4 + (1 - fits) * 80 + np.maximum(0, wet - 26) * 0.3, np.inf); j, i = np.unravel_index(np.argmin(value), value.shape)
            p = (float(i - O), float(j - O)); sq = (np.abs(self.I - i) <= 12) & (np.abs(self.J - j) <= 12); share_ = float((good & sq).sum() / sq.sum()); made = sq & ~walk & ~self.water & ~self.core
            walk[made] = True; main |= made; good |= sq & self.outer & ~self.water; self.bare |= sq; self.foes.append({'at': p, 'slot': q, 'hall': round(float(h[j, i])), 'start': round(float(a[j, i])), 'level': round(share_, 2), 'made': int(made.sum()), 'for': bid})
        for q, B in enumerate(self.bases): self.supply(B, good & ~self.bare, main, rnd, wet, 2 if q else 1)
        # ---- small villages of the time, by a road or water, well apart
        want = far.get('villages', {'small': 4, 'medium': 5, 'large': 7, 'huge': 8, 'vast': 9}[far.get('size', 'medium')]); flat = share(good, 15); taken = np.zeros((n, n)); starts = [p for _, s in sides for p in s]
        for v in range(want * 3):
            if len(self.villages) >= want: break
            val = np.where((flat > 0.9 if v < want else flat > 0.7) & (inland > 12) & (self.gap > 9), np.minimum(road, 20) * 0.5 + np.minimum(wet, 24) * 0.25 + rnd.random((n, n)) * 9, np.inf)
            for u in [x['at'] for x in self.villages]: val += np.where(np.hypot(self.X - u[0], self.Y - u[1]) < 34, np.inf, 0)
            for u in [x['at'] for x in self.bases + self.foes]: val += np.where(np.hypot(self.X - u[0], self.Y - u[1]) < 27, np.inf, 0)
            if not np.isfinite(val).any(): break
            j, i = np.unravel_index(np.argmin(val), val.shape); self.village((float(i - O) + 0.5, float(j - O) + 0.5), good & ~self.bare, rnd, wet[j, i])
        # ---- a track from every village and base to the nearest road or to the field
        have = [q for l in self.roads for q in dense(l)] + [tuple(q) for l in C['roads'] for q in dense(l)]; W2 = self.graph(walk, self.water); self.tracks = []
        for p in [b['at'] for b in self.bases + self.foes] + [v['at'] for v in self.villages]:
            ks = {self.spot(q)[0] * n + self.spot(q)[1] for q in have if 0 <= self.spot(q)[0] < n and 0 <= self.spot(q)[1] < n and main[self.spot(q)]} or {int(k) for k in np.flatnonzero((self.edge & main).ravel())}
            if not ks: continue
            way, _ = self.walkto(W2, p, list(ks))
            if len(way) > 6 and not any(self.core.flat[k] and not walk.flat[k] for k in way): l = self.smooth([self.place(k) for k in way], False); l = [q for k, q in enumerate(l) if math.dist(q, p) > 3 or k > 1]; self.tracks.append(l); have += dense(l)
        self.roads += self.tracks; road = np.full((n, n), 1e9)
        for l in self.roads: road = np.minimum(road, self.near(l))
        self.roaddist = road
        # ---- stone, gold and fruit over the country
        busy = self.bare | self.town | (road < 3)
        more = {'huge': 4, 'vast': 6}.get(far.get('size'), 0)
        for kind, count in (('stone', 7 + more), ('iron', 7 + more), ('berry', 9 + more)):
            for _ in range(count):
                ok = out & (inland > 6) & (self.gap > 3) & ~binary_dilation(busy, np.ones((3, 3)), 2) & (self.near_ore() > 13); ks = np.flatnonzero(ok.ravel())
                if not len(ks): break
                k = int(rnd.choice(ks)); self.ore.append([kind, round(float(self.X.flat[k]) - 0.5), round(float(self.Y.flat[k]) - 0.5), 5 if kind != 'berry' else 7])
        # ---- woods in drifts
        share_ = far.get('woods', {'plains': 0.12, 'aravalli': 0.16, 'hills': 0.2, 'coast': 0.2, 'sahyadri': 0.26, 'south': 0.18, 'ganga': 0.16}.get(R.get('woods'), 0.17)); f = gaussian_filter(rnd.standard_normal((n, n)), 5); f = f / f.std() + 0.6 * (lambda g: g / g.std())(gaussian_filter(rnd.standard_normal((n, n)), 2.2))
        land_ = self.outer & walk & ~self.water & ~self.ford & ~self.bank; ok = land_ & ~binary_dilation(busy, np.ones((3, 3)), 1) & (self.near_ore() > 3); f = np.where(ok, f - 0.8 * np.clip(1 - self.gap / 6, 0, 1), -9)
        if ok.any(): self.wood |= f > np.quantile(f[land_], 1 - share_)
        self.wood &= ok | self.wood_kept
        # the woods of the field go on into the country, up to a track but not over it, and country woods thin out before open field: no straight line where they meet
        may = land_ & ~binary_dilation(self.bare | self.town, np.ones((3, 3)), 1) & (road >= 1.5) & (self.near_ore() > 3)
        self.wood = (self.melt(self.wood, self.CK == 'f', 43)[0] & (may | ~self.outer)) | self.wood_kept
        self.main = main; self.way(main, good, wet, road, W2, have, sides, steps)
    # -------------------------------------------------------------- life on the way
    def way(self, main, good, wet, road, W2, have, sides, steps):
        """The wide country between the village and the camp gets places to find: hamlets, halts, water tanks, grazing, an old broken post, a ferry, and stone, gold and fruit a third and two thirds
        of the way. Only for the eye and the stores; nothing of it fights, and it keeps off the roads. Own row of chance, after everything else: the rest of the land stays as it was. "way": false in a recipe: none."""
        far, n = self.far, self.N; self.places = []
        if far.get('way') is False or self.cut or not self.foes: return
        rnd = np.random.default_rng(int.from_bytes(self.C['name'].encode()[:8], 'big') + 977); kind = self.R.get('woods')
        (bid, (own, foe)) = sides[0]; hall = far.get('hall') or next((B['at'] for B in self.bases if B['slot'] == 0), own); h = steps(hall); f = steps(self.foes[0]['at'])
        total = float(h[self.spot(self.foes[0]['at'])]); h, f = [np.where(np.isfinite(v), v, 1e4) for v in (h, f)]; detour = h + f - total
        free = good & ~self.bare & ~self.town; room = uniform_filter(free.astype(float), 9, mode='constant'); small = uniform_filter(free.astype(float), 5, mode='constant'); inland = np.minimum(self.W - np.abs(self.d), self.H - np.abs(self.s))
        seen = np.full((n, n), 1e9); near = lambda x, y: np.hypot(self.X - x, self.Y - y)
        for u in [v['at'] for v in self.villages]: seen = np.minimum(seen, near(*u))
        for u in [b['at'] for b in self.bases + self.foes]: seen = np.minimum(seen, near(*u) - 8)
        def spot(ok, want=1.0, gap=17): # the emptiest good place, the nearer the way from hall to camp the better
            ok = ok & (seen > gap) & (inland > 7) & (self.gap > 5) & (road > 3) & (self.near_ore() > 5)
            if not ok.any(): return None
            val = np.where(ok, np.minimum(seen, 36) - want * 0.45 * np.clip(detour, 0, 70) + rnd.random((n, n)) * 5, -1e9); j, i = np.unravel_index(np.argmax(val), val.shape); return int(i - O), int(j - O), j, i
        def take(x, y, r=4.5):
            nonlocal seen; seen = np.minimum(seen, near(x, y)); self.wood &= ~(near(x, y) < r) | self.wood_kept
        def thing(name, x, y, a, b): self.sights.append([name, x + a + 0.5, y + b + 0.5])
        def lay(x, y, parts):
            for name, a, b in parts:
                j, i = y + b + O, x + a + O
                if free[j, i]: thing(name, x, y, a, b)
        dry = kind in ('hills', 'aravalli', 'plains', 'deccan', 'dry', None); tank = 'pond'
        def hamlet():
            p = spot(room > 0.93, 1.0, 19)
            if not p: return False
            x, y, j, i = p; huts = []
            for a, b in ((-4, -3), (0, -5), (4, -3), (-5, 2), (4, 3)):
                if len(huts) < 3 + int(rnd.integers(0, 2)) and free[y + b + O - 1:y + b + O + 3, x + a + O - 1:x + a + O + 3].all(): huts.append([x + a, y + b, int(rnd.integers(0, 24))])
            if len(huts) < 2: take(x, y); return True
            self.huts += huts; self.villages.append({'at': (x + 0.5, y + 0.5), 'huts': len(huts)}); self.town |= near(x, y) < 6.5; lay(x, y, [('well', 0, 0), ('haystack', 2, 5), ('cart', -2, 5)]); k = 0
            for a, b in ((8, -2), (-12, -2), (-2, 8), (-2, -12), (7, 6), (-11, 6), (7, -9), (-11, -9)):
                if k < 2 and free[y + b + O - 1:y + b + O + 5, x + a + O - 1:x + a + O + 6].all(): self.plots.append([x + a, y + b, 5, 4]); k += 1; self.wood[y + b + O - 1:y + b + O + 5, x + a + O - 1:x + a + O + 6] = False
            ks = {self.spot(q)[0] * n + self.spot(q)[1] for q in have if 0 <= self.spot(q)[0] < n and 0 <= self.spot(q)[1] < n and main[self.spot(q)]}
            if ks:
                way, _ = self.walkto(W2, (x, y + 2), list(ks))
                if 6 < len(way) < 70 and not any(self.core.flat[k_] and not good.flat[k_] for k_ in way[:3]): l = self.smooth([self.place(k_) for k_ in way], False); self.roads.append(l)
            take(x, y, 7); return True
        def halt(): # where carts stop for the night
            p = spot(room > 0.9, 2.0)
            if not p: return False
            x, y = p[:2]; lay(x, y, [('pavilion', 0, 0), ('well', -4, 1), ('cart', 3, 2), ('cart', 4, -1), ('campfire', -1, 3), ('wares3', 1, 2), ('campbales', 2, -2), ('pots', -2, 1)]); take(x, y); return True
        def water(): # a stepped stone tank with lotus (the kunds would have to be shut to feet by the game, as on the field; a recipe cannot)
            p = spot(room > 0.95)
            if not p: return False
            x, y = p[:2]; lay(x, y, [(tank, 0, 0), ('pavilion', -5, -1), ('pots', 3, 1), ('holy', 1, -5), ('buffalo' if not dry else 'peafan', 4, 4)]); take(x, y, 6); return True
        def tree(): # a great old tree with a seat under it
            p = spot(small > 0.9)
            if not p: return False
            x, y = p[:2]; lay(x, y, [('holy', 0, 0), ('pots', 2, 1), ('well', -3, 3), ('cow', 3, 3), ('peacocks', -3, -3)]); take(x, y, 6); return True
        def graze(): # cattle on the grass (nobody's to take) and a herd of deer and sheep near by
            p = spot(room > 0.9)
            if not p: return False
            x, y = p[:2]; lay(x, y, [('cow', 0, 0), ('cow3', 3, 1), ('cow2', -2, 3), ('cow', 1, -3), ('cow3', -3, -2), ('haystack', 5, -3)]); self.herds.append([x + 9.5, y - 5.5]); take(x, y); return True
        def post(): # where a watch once stood: tumbled stone and timber, and a memorial stone
            p = spot(small > 0.9, 0.6)
            if not p: return False
            x, y = p[:2]; lay(x, y, [('stoneheap_rolled', 0, 0), ('rocks2', 2, 0), ('rocks1', -1, 2), ('log1', 1, 2), ('rocks1', -2, -1), ('herostone', 3, -2), ('shrub', -3, 1)]); take(x, y); return True
        def ferry(): # a boat drawn up where one crosses
            parts, c = label(self.water, np.ones((3, 3))); size = np.bincount(parts.ravel()); size[0] = 0; big = (size[parts] >= 120) # a river or a lake, no village tank
            bank = self.bank & self.outer & main & ~self.water & ~self.ford & binary_dilation(big, np.ones((3, 3)), 2)
            ok = bank & (seen > 14) & (inland > 7)
            if not ok.any(): return False
            val = np.where(ok, -0.3 * np.clip(detour, 0, 150) - 0.5 * np.minimum(np.abs(road - 4), 30) + rnd.random((n, n)) * 4, -1e9); j, i = np.unravel_index(np.argmax(val), val.shape); x, y = int(i - O), int(j - O)
            thing('fishingboat', x, y, 0, 0)
            for name, rr in (('campbales', 3), ('pots', 2), ('campfire', 4), ('log1', 3)):
                c = np.argwhere(free & (np.abs(near(x, y) - rr) < 0.8))
                if len(c): b_, a_ = c[int(rnd.integers(len(c)))]; thing(name, int(a_ - O), int(b_ - O), 0, 0)
            take(x, y); return True
        # stone, gold and fruit a third and two thirds of the way, a little to one side: a scout who goes there finds them
        for share, kinds in ((0.33, ('berry', 'stone')), (0.66, ('iron', 'berry'))):
            for kind_ in kinds:
                p = spot(free & (np.abs(h - share * total) < 9) & (detour > 4) & (detour < 45) & (small > 0.8), 0.6, 9)
                if not p: p = spot(free & (np.abs(h - share * total) < 18) & (detour < 80) & (small > 0.7), 0.6, 6)
                if not p: p = spot(free & (np.abs(h - share * total) < 30) & (detour < 200) & (small > 0.6), 0.2, 3) if total < 1e4 else None
                if not p: p = spot(free & (np.abs(h - share * total) < 60) & (small > 0.6), 0.2, 3)
                if p: self.ore.append([kind_, p[0], p[1], 7 if kind_ == 'berry' else 5]); self.places.append(kind_); take(p[0], p[1], 2.5)
        count = {'small': 5, 'medium': 7, 'large': 9, 'huge': 10, 'vast': 12}[far.get('size', 'medium')]; kinds = [hamlet, water, halt, graze, tree, post, hamlet, graze, water, halt, hamlet, tree]
        if self.runs: kinds.insert(2, ferry)
        for make in kinds[:count]:
            if make(): self.places.append(make.__name__)
        road2 = np.full((n, n), 1e9)
        for l in self.roads: road2 = np.minimum(road2, self.near(l))
        self.roaddist = road2
    def near_ore(self):
        d = np.full((self.N, self.N), 1e9)
        for _, x, y, _n in self.ore: d = np.minimum(d, np.hypot(self.X - x - 0.5, self.Y - y - 0.5))
        return d
    def supply(self, B, good, main, rnd, wet, turn): # what a base lives from, round its open square
        x, y = B['at']; n = self.N; r = np.hypot(self.X - x, self.Y - y); a = np.arctan2(self.Y - y, self.X - x); room = self.outer & main & ~self.water & ~self.bank; self.wood_kept = getattr(self, 'wood_kept', np.zeros((n, n), bool)); taken = []; less = 12 - B['half']
        def find(lo, hi, size):
            for wide in (0, 3, 7):
                ok = room & (np.maximum(np.abs(self.X - x), np.abs(self.Y - y)) > lo - less) & (r < hi - less + wide) & (uniform_filter(room.astype(float), size) > 0.8)
                for u, v in taken: ok &= np.hypot(self.X - u, self.Y - v) > 7
                ks = np.flatnonzero(ok.ravel())
                if len(ks): k = int(rnd.choice(ks)); p = (float(self.X.flat[k]), float(self.Y.flat[k])); taken.append(p); return p
            return None
        got = {}
        for kind, lo, hi, m in (('berry', 15, 19, 12), ('stone', 15, 21, 7), ('iron', 15, 21, 7), ('berry', 15, 22, 8)):
            p = find(lo, hi, 3)
            if p: self.ore.append([kind, round(p[0] - 0.5), round(p[1] - 0.5), m]); got[kind] = 1
        for _ in range(3):
            p = find(16, 24, 7)
            if p: self.wood_kept |= (np.hypot(self.X - p[0], self.Y - p[1]) < 5.2) & room & ~self.bare; got['wood'] = got.get('wood', 0) + 1
        self.wood |= self.wood_kept; B['has'] = got
        if B['water'] > 22: # a village tank
            p = find(15, 22, 7)
            if p: m = (np.hypot((self.X - p[0]) / 1.35, self.Y - p[1]) < 2.4) & self.outer; self.water |= m; self.bank |= binary_dilation(m, np.ones((3, 3))) & ~m & self.outer; self.wood_kept &= ~binary_dilation(m, np.ones((3, 3)), 2); self.wood &= ~binary_dilation(m, np.ones((3, 3)), 2); B['tank'] = [round(c, 1) for c in p]; B['water'] = round(math.dist(p, B['at']))
        self.herds.append([round(x + 0.5 + 17 * math.cos(1.0 * turn), 1), round(y + 0.5 + 17 * math.sin(1.0 * turn), 1)])
    def village(self, c, good, rnd, wet):
        spots = []; busy = lambda x, y, m: any(abs(x - a) < m and abs(y - b) < m for a, b in spots); want = int(rnd.integers(6, 10)); at = lambda x, y: 0 <= int(x + O) < self.N and 0 <= int(y + O) < self.N and good[int(y + O), int(x + O)] and not self.bare[int(y + O), int(x + O)]
        for t in range(400):
            if len(spots) >= want: break
            r, a = 4.2 + 5.6 * math.sqrt(rnd.random()) * (0.6 + 0.4 * t / 400), rnd.random() * 6.283; x, y = round(c[0] + r * math.cos(a)), round(c[1] + r * math.sin(a))
            if busy(x, y, 3.6) or not all(at(x + u, y + v) for u in (-1, 0, 1, 2) for v in (-1, 0, 1, 2)): continue
            if any(-4.2 < (x - a_) - (y - b_) < 4.2 and 0 < (a_ + b_) - (x + y) < 5 for a_, b_ in spots) and t < 250: continue # not right behind another roof
            spots.append((x, y))
        if len(spots) < 4: self.villages.append({'at': c, 'huts': 0}); return
        self.huts += [[x, y, int(rnd.integers(0, 24))] for x, y in spots]; r = np.hypot(self.X - c[0], self.Y - c[1]); self.town |= r < 9.5; self.villages.append({'at': c, 'huts': len(spots)})
        self.sights += [['well', round(c[0]) + 0.5, round(c[1]) + 0.5]]
        for name in ('cart', 'haystack', 'haystack', 'holy'):
            for t in range(60):
                q, a = 3 + 7 * rnd.random(), rnd.random() * 6.283; x, y = math.floor(c[0] + q * math.cos(a)) + 0.5, math.floor(c[1] + q * math.sin(a)) + 0.5
                if at(x, y) and not busy(x - 0.5, y - 0.5, 2.9) and all(math.dist((x, y), s[1:]) > 2.6 for s in self.sights): self.sights.append([name, x, y]); break
        k = 0
        for t in range(200):
            if k >= 5: break
            q, a = 11 + 5 * rnd.random(), rnd.random() * 6.283; x, y = round(c[0] + q * math.cos(a) - 2.5), round(c[1] + q * math.sin(a) - 2)
            if all(at(x + u, y + v) for u in range(-1, 6) for v in range(-1, 5)) and all(abs(x - p[0]) >= 6 or abs(y - p[1]) >= 5 for p in self.plots): self.plots.append([x, y, 5, 4]); k += 1; self.town[y + O - 1:y + O + 5, x + O - 1:x + O + 6] = True

    # -------------------------------------------------------------- one sign for each tile
    def paint(self, walk):
        R = self.R; K = np.full((self.N, self.N), '.'); scrub = R.get('slope', 8); K[~self.level] = '^'; K[self.bare] = '.'
        K[self.wood & (K != '#')] = 'f'
        for x, y, w, h in self.plots: K[y + O:y + O + h, x + O:x + O + w] = 'a'
        for v in self.villages:
            if v['huts']: K[(np.hypot(self.X - v['at'][0], self.Y - v['at'][1]) + gaussian_filter(np.random.default_rng(5).standard_normal(K.shape), 1) * 5 < 6.5) & (K != 'a')] = 't'
        K[self.roaddist < 0.8] = np.where(K[self.roaddist < 0.8] == 'f', '.', K[self.roaddist < 0.8]); K[self.bank] = 'd'; K[~walk & ~self.water & ~self.ford] = '#'; K[self.water] = '~'; K[self.ford] = '='; self.K = np.where(self.core, self.CK, K)
        self.mend_roads()

    def mend_roads(self):
        """No road is drawn over open water or over rock outside the field: it is led round, and where no short way round is, it ends before the bank or the foot of the rock."""
        shut = np.isin(self.K, ['#', '~']) & ~self.core & self.kept; walk = ~np.isin(self.K, ['#', '~']) & self.kept
        n = self.N; out = []; mended = cut = 0; idx = np.arange(n * n).reshape(n, n); rows, cols, cost = [], [], [] # open tiles only, and no step past a corner of rock
        for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = (slice(0, n - dj), slice(max(0, -di), n - max(0, di))); b = (slice(dj, n), slice(max(0, di), n - max(0, -di))); ok = walk[a] & walk[b]
            if di and dj: ok &= walk[(a[0], b[1])] & walk[(b[0], a[1])]
            rows.append(idx[a][ok]); cols.append(idx[b][ok]); cost.append(np.full(int(ok.sum()), math.hypot(di, dj)))
        G = coo_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), (n * n, n * n)).tocsr()
        tile = lambda p: (min(n - 1, max(0, int(math.floor(p[1] + O)))), min(n - 1, max(0, int(math.floor(p[0] + O)))))
        for line in self.roads:
            P = [tuple(line[0])]
            for a, b in zip(line, line[1:]):
                m = max(1, int(math.ceil(math.dist(a, b) * 2))); P += [(a[0] + (b[0] - a[0]) * s / m, a[1] + (b[1] - a[1]) * s / m) for s in range(1, m + 1)]
            bad = [bool(shut[tile(p)]) for p in P]
            if not any(bad): out.append(line); continue
            part = []; k = 0
            while k < len(P):
                if not bad[k]: part.append(P[k]); k += 1; continue
                e = k
                while e < len(P) and bad[e]: e += 1
                if part and e < len(P):
                    j, i = tile(P[e]); way, dist = self.walkto(G, part[-1], [j * n + i])
                    straight = math.dist(part[-1], P[e])
                    if np.isfinite(dist) and len(way) <= 3 * straight + 40:
                        part += [self.place(q) for q in way[1:-1]]; k = e; mended += 1; continue
                if len(part) > 4: out.append(part[::2] + ([part[-1]] if (len(part) - 1) % 2 else []))
                part = []; k = e; cut += 1
            if len(part) > 4: out.append(part[::2] + ([part[-1]] if (len(part) - 1) % 2 else []))
        self.roads = out
        for l in out:
            for p in l: j, i = tile(p); self.K[j, i] = '.' if self.K[j, i] == 'f' and not self.core[j, i] else self.K[j, i]
        if mended or cut: self.notes.append(f'roads led round water or rock {mended} times, ended there {cut} times')

    # -------------------------------------------------------------- the part `far` of the land file
    def text(self):
        r1 = lambda pts: [[round(float(x), 1), round(float(y), 1)] for x, y in pts]; far = self.far; keep = self.kept & ~self.core; out = []; was = None; m = 0
        for c in self.K[keep]:
            if c == was: m += 1
            else:
                if was: out.append((was, m))
                was, m = c, 1
        out.append((was, m)); D36 = '0123456789abcdefghijklmnopqrstuvwxyz'; SIGNS = {'.': 'A', '^': 'B', '#': 'C', '~': 'D', '=': 'E', 'd': 'F', 'f': 'G', 'a': 'H', 't': 'I'}
        def num(v):
            s = ''
            while v: s = D36[v % 36] + s; v //= 36
            return s
        ground = ''.join(SIGNS[c] + (num(k) if k > 1 else '') for c, k in out)
        ds, ss = np.arange(-self.W - CELL, self.W + CELL + 1, CELL), np.arange(-self.H - CELL, self.H + CELL + 1, CELL); dd, sm = np.meshgrid(ds, ss); i, j = (sm + self.N - 1 + dd) / 2, (sm + self.N - 1 - dd) / 2; Zf = gaussian_filter(self.Z, 0.8)
        # the grid is taken where there is ground; beyond the edge as at the edge
        sm2, dd2 = np.clip(sm, -self.H - RIM, self.H + RIM), np.clip(dd, -self.W - RIM, self.W + RIM); i, j = (sm2 + self.N - 1 + dd2) / 2, (sm2 + self.N - 1 - dd2) / 2; H = map_coordinates(Zf, [j, i], order=1, mode='nearest'); lo, hi = float(H.min()), float(H.max()); q = len(CODE); st = (hi - lo) / (q * q - 1) or 1; v = np.round((H - lo) / st).astype(int)
        data = {'W': self.W, 'H': self.H, 'of': GRID, 'grid': [len(ds), len(ss), CELL], 'low': round(lo, 2), 'step': round(st, 5), 'rivers': [{'of': r['of'], 'before': r1(r['before']), 'after': r1(r['after']), **({'line': r1(r['cut'])} if 'cut' in r else {})} for r in self.runs if r['before'] or r['after']], 'roads': [r1(l) for l in self.roads if len(l) > 1], 'plots': self.plots, 'huts': self.huts, 'sights': self.sights, 'ore': self.ore, 'herds': self.herds, 'villages': [[round(c, 1) for c in v['at']] for v in self.villages if v['huts']]}
        text = json.dumps(data, separators=(',', ':'))[:-1] + ",\"ground\":\"" + ground + "\",\"high\":" + json.dumps(''.join(CODE[a // q] + CODE[a % q] for a in v.ravel())) + '}'; stamp = 0
        for ch in text: stamp = (stamp * 31 + ord(ch)) & 0xffffffff
        bases = [f"  base{'2' if B['slot'] else ''}: [{B['at'][0]:g}, {B['at'][1]:g}{'' if B['half'] == 12 else ', ' + str(B['half'])}],\n" for B in self.bases]
        bases += [f"  foe{'2' if F['slot'] else ''}: [{F['at'][0]:g}, {F['at'][1]:g}],\n" for F in self.foes]
        return ''.join(bases) + '  far: ' + text[:-1] + f',"stamp":{stamp}' + '},\n'
    def write(self):
        path = f"{ROOT}/js/lands/{self.C['name']}.js"; t = open(path).read(); t = re.sub(r"^  (base|base2|foe|foe2|far): .*\n", '', t, flags=re.M); t = re.sub(r"^// base: .*\n", '', t, flags=re.M)
        t = t.replace('import { real }', '// base: open level ground outside the field of the battle. far: the country round it, made by `python3 tools/geo/bigland.py ' + self.C['name'] + '`. The field itself is not touched by it.\nimport { real }', 1)
        assert "\n  ground: '" in t; t = t.replace("\n  ground: '", '\n' + self.text() + "  ground: '", 1)
        with open(path + '.new', 'w') as f: f.write(t)
        os.replace(path + '.new', path); return path
    def look(self, out):
        w = 1100; h = round(w * self.H / self.W); col = {'.': (170, 178, 104), '^': (172, 156, 98), '#': (128, 112, 98), '~': (46, 104, 140), '=': (140, 176, 168), 'd': (214, 188, 130), 'f': (70, 108, 54), 'a': (206, 190, 96), 't': (206, 150, 118)}
        dd, ss = np.meshgrid(np.linspace(-self.W, self.W, w), np.linspace(-self.H, self.H, h)); x, y = (ss + dd) / 2 + self.N / 2, (ss - dd) / 2 + self.N / 2; I, J = np.clip(x.astype(int), 0, self.N - 1), np.clip(y.astype(int), 0, self.N - 1); Z = np.where(self.core, self.CZ, self.Z); P = np.array([[col[c] for c in row] for row in self.K], float)[J, I]
        from draw import shade
        zz = map_coordinates(gaussian_filter(Z, 0.7), [y - .5, x - .5], order=1, mode='nearest'); sh = shade(zz, self.per * math.sqrt(2) * 2 * self.W / w); im = Image.fromarray(np.clip(P * (0.35 + 0.65 * sh[..., None]), 0, 255).astype('uint8')); e = ImageDraw.Draw(im, 'RGBA'); m2 = self.N / 2 - O
        at = lambda p: (((p[0] - p[1]) / self.W + 1) * w / 2, ((p[0] + p[1] - 2 * m2) / self.H + 1) * h / 2)
        for l in self.roads: e.line([at(p) for p in l], fill=(120, 60, 20, 230), width=2)
        for l in self.C['roads']: e.line([at(p) for p in l], fill=(150, 40, 20, 230), width=2)
        c = [(s * self.C['W'], t * self.C['H']) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; e.line([((d / self.W + 1) * w / 2, ((s + 2 * self.mid - 2 * m2) / self.H + 1) * h / 2) for d, s in c], fill=(255, 255, 255, 190), width=2)
        for x_, y_, _ in self.huts: a, b = at((x_ + 0.0, y_ + 0.0)); e.rectangle([a - 4, b - 3, a + 4, b + 3], fill=(120, 40, 20))
        for name_, x_, y_ in self.sights:
            a, b = at((x_, y_)); e.rectangle([a - 2, b - 2, a + 2, b + 2], fill={'cow': '#fff', 'cow2': '#fff', 'cow3': '#fff', 'fishingboat': '#f80', 'pond': '#0ef', 'kund_sand': '#0ef', 'kund_basalt': '#0ef', 'holy': '#0f4', 'pavilion': '#f0f'}.get(name_, '#222'))
        for k, x_, y_, m in self.ore: a, b = at((x_, y_)); e.ellipse([a - 4, b - 4, a + 4, b + 4], fill={'stone': '#eee', 'iron': '#ffd000', 'berry': '#e03070'}[k])
        for B in self.bases + [{**F, 'half': 12} for F in self.foes]: e.line([at((B['at'][0] + u, B['at'][1] + v)) for u, v in [(a * B['half'], b * B['half']) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]], fill=(255, 40, 40), width=3)
        for b in self.C['battles'][:1]:
            for p, f in zip(b['starts'], ('#2060ff', '#ff3020')): a, c_ = at(p); e.ellipse([a - 6, c_ - 6, a + 6, c_ + 6], fill=f, outline='#fff')
        e.text((8, 6), f"{self.C['name']}: {2 * self.W * self.H} tiles", fill='#fff', font=font(16), stroke_width=2, stroke_fill='#000'); im.save(out)

def doc(B):
    """The part on the wide country in docs/places/<name>.md, written anew each time."""
    path = f"{ROOT}/docs/places/{B.C['name']}.md"
    if not os.path.exists(path): return
    t = open(path).read().split('\n## The wide country')[0].rstrip(); U, V = B.right.back(np.array([-B.W, B.W], float)), B.down.back(np.array([-B.H, B.H], float)); far = B.far; on = [r for r in B.runs if r['before'] or r['after']]; names = ' and '.join(sorted({(r['name'] or 'the river') for r in on})); km = lambda v: f'{v:.1f}' if v < 20 else f'{v:.0f}'
    lines = ['', '', '## The wide country', f"Since 26 December the field of the battle lies, unchanged, inside a {B.far.get('size', 'medium')} land of {2 * B.W * B.H:,} tiles, about {km(abs(U[1] - U[0]))} by {km(abs(V[1] - V[0]))} km at the scale of the field. Cut by `python3 tools/geo/bigland.py {B.C['name']}`; how it works: [bigland.md](bigland.md).",
        '- **Measured:** the heights, and from them the hills and where the ground is closed' + ('; the sea' if 'sea' in B.notes else '') + '. Heights are of today: dams, quarries and reservoirs of our time are in them.',
        '- **Guessed:** ' + (f"the course of {names} outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. " if on else '') + 'The roads outside the field: they take the easiest way to the edge.',
        '- **Ours:** woods, fields, wells, stone, gold, fruit, and the ' + (f"{sum(1 for v in B.villages if v['huts'])} small villages, which have no names because they are invented." if any(v['huts'] for v in B.villages) else 'tracks. There is no level room for a village.')]
    for k, b in enumerate(B.bases):
        side = f" for `{b['for']}`" if len(B.bases) > 1 else ''; lines.append(f"- **Room for a base{side}:** {2 * b['half'] + 1} by {2 * b['half'] + 1} tiles round {b['at'][0]:g}, {b['at'][1]:g}; {b['way']} tiles to walk from where the player begins, {b['foe']} from the enemy." + (f" {b['made']} of the {(2 * b['half'] + 1) ** 2} tiles were too steep and have been levelled." if b['made'] > 5 else '') )
    for F in B.foes: lines.append(f"- **Room for the enemy's camp{' for `' + F['for'] + '`' if len(B.foes) > 1 else ''}:** 25 by 25 tiles round {F['at'][0]:g}, {F['at'][1]:g}; {F['hall']} steps on foot from the player's hall, {F['start']} from where he begins.")
    if not B.bases: lines.append('- **No room for a base:** ' + ('the player begins on a place that no way joins to the country.' if B.cut else 'the battle is a last stand or a siege, and a village makes no sense in it.' if far.get('base') is False else 'there is no level ground of 17 by 17 tiles within 90 steps of the player that is not nearer to the enemy.'))
    if far.get('note'): lines.append('- ' + far['note'])
    with open(path, 'w') as f: f.write(t + '\n'.join(lines) + '\n')

def dense(l):
    out = []
    for a, b in zip(l, l[1:]):
        m = max(1, int(math.dist(a, b)))
        out += [(a[0] + (b[0] - a[0]) * t / m, a[1] + (b[1] - a[1]) * t / m) for t in range(m)]
    return out + [tuple(l[-1])]

def main(name):
    C = json.loads(subprocess.run(['node', f'{HERE}/core.mjs', name], capture_output=True, text=True, check=True).stdout); R = json.load(open(f'{HERE}/places/{name}.json')); R['name'] = name
    B = Big(R, C); B.make(); path = B.write(); doc(B); B.look(f'{CACHE}/big-{name}.png'); o = B.outer; share = lambda c: round(100 * float((B.K[o] == c).mean()))
    print(f"{name}: way {getattr(B, 'places', [])}"); print(f"{name}: seam {np.median(B.seam):.1f}/{B.seam.max():.0f} m; round the field # {share('#')} ^ {share('^')} f {share('f')} ~ {share('~')} %, villages {[v['huts'] for v in B.villages]}, bases {B.bases}, foes {B.foes}, {os.path.getsize(path) // 1024} KB; {'; '.join(B.notes)}", flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]: main(n)
