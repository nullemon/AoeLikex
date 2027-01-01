"""Gives everybody on the market square (s06.js) a way of his own: clear of houses, goods, those who stand or sit, the cow and each other, near to where he went before.
    python3 market_ways.py       reads out/walk/s06.json (node film.cjs s06 --walk), writes the line `const ways = ...` into s06.js"""
import json, math, os, random, re
H = math.sqrt(.5); here = os.path.dirname(os.path.abspath(__file__)); q = json.load(open(here + '/out/walk/s06.json')); cx, cy = q['C']; shut = {(a, b) for a, b, _ in q['geo']}; random.seed(6)
MOVE = {545: (-3.8, 2.6), 555: (-2.5, 4.2), 548: (-1.1, -4.2), 557: (.1, -2.6)}; still = [MOVE.get(i, (l, w)) for i, l, w in q['still']] if q['still'][5][1] < -7 else [(l, w) for _, l, w in q['still']]
things = [(l, w, r) for n, l, w, r in q['things'] if not (n.startswith('wares') and ((l, w) in ((-6.6, 0), (5, 0))))] + [(-3.2, 3.4, .4), (-.6, -3.4, .4)]; cow = (-4.6, 4.6); tall = here + '/out/walk/s06_tall.json'; both = q.get('town', []) + (json.load(open(tall)).get('town', []) if os.path.exists(tall) else []); town = sorted({(round(l, 1), round(w, 1)) for tr in both for _, l, w in tr if -7.6 < l < 8.2 and -5.8 < w < 5.8})
def free(l, w, m=.2):
    x, y = cx + (l + w) * H, cy + (w - l) * H
    return all((math.floor(x + a), math.floor(y + b)) not in shut for a in (-m, 0, m) for b in (-m, 0, m))
def clear(l, w): return -7 < l < 7.6 and -5.2 < w < 5.2 and free(l, w) and all(math.hypot(l - a, w - b) > r + .16 for a, b, r in things) and all(math.hypot(l - a, w - b) > .5 for a, b in still) and all(abs(l - a) + abs(w - b) > .9 or math.hypot(l - a, w - b) > .46 for a, b in town) and math.hypot(l - cow[0], w - cow[1]) > .8
def smooth(P):
    if len(P) > 2:
        for _ in range(2):
            o = [P[0]]
            for a, b in zip(P, P[1:]): o += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
            P = o + [P[-1]]
    D = [0]
    for a, b in zip(P, P[1:]): D.append(D[-1] + math.dist(a, b))
    return P, D
def at(P, D, d):
    k = 1
    while k < len(P) - 1 and D[k] < d: k += 1
    u = max(0, min(1, (d - D[k - 1]) / ((D[k] - D[k - 1]) or 1))); return P[k - 1][0] + (P[k][0] - P[k - 1][0]) * u, P[k - 1][1] + (P[k][1] - P[k - 1][1]) * u
old = [[[4, -5], [0, -1.6], [-4, 2.6], [-7.4, 6.2]], [[-3.6, -2.6], [-1, -4.2], [2, -3.2], [2.8, -0.6], [0.4, 1.9], [-2.8, 1], [-3.6, -2.4]], [[-6.6, 6.6], [-3.4, 3], [0.6, 2.4], [2.8, -1.4], [3.2, -5]], [[-0.6, -9], [-1, -5], [1, -3.2], [2.8, 0], [0, 3], [-5, 5]], [[-3, 7], [-3, 3.4], [-1.8, 0.9], [-1.8, -3.2], [0, -4.8]]]
T = [k * .1 - 1 for k in range(87)]; placed, ways, n = [], [], 0; DUE = []
for L in old:
    P, D = smooth([tuple(p) for p in L]); d = 1.
    while d < 22: DUE.append((n, at(P, D, d + 5 * (.62 + n % 4 * .05)), D[-1] > d + 5)); d += 2.4; n += 1
res = {}
for n, home, goes in DUE:
    v = .62 + n % 4 * .05; best, cost = None, 1e9
    for t in range(26000):
        s = 0.6 + t / 26000 * 7; a = (home[0] + random.gauss(0, s), home[1] + random.gauss(0, s))
        if not clear(*a): continue
        ang = random.uniform(0, 6.283); long = random.uniform(2.6, 5.9); turn = random.gauss(0, .5); m = (a[0] + math.cos(ang) * long * .5, a[1] + math.sin(ang) * long * .5); b = (m[0] + math.cos(ang + turn) * long * .5, m[1] + math.sin(ang + turn) * long * .5)
        c = math.dist(a, home) + (5.9 - long) * .9 + abs(turn) * .5
        if c >= cost or not clear(*m) or not clear(*b): continue
        P, D = smooth([a, m, b]); Q = [at(P, D, max(0, v * (x + 1))) for x in T]
        if not all(clear(*p) for p in Q[::3]): continue
        if any(math.dist(p, r) < .42 for o in placed for p, r in zip(Q[::2], o[::2])): continue
        best, cost = ([a, m, b], Q), c
    if not best: print('NO WAY FOR', n); res[n] = [[9, 9]] * 3; continue
    placed.append(best[1]); res[n] = [[round(c, 2) for c in p] for p in best[0]]
print(len(res), 'of', len(DUE), 'mean length', sum(math.dist(r[0], r[2]) for r in res.values()) / len(res))
s = open(here + '/s06.js').read(); line = '  const ways = ' + json.dumps([res[k] for k in range(len(DUE))], separators=(',', ':')) + '; // everybody a way of his own, clear of houses, goods and each other (market_ways.py)\n'
s = re.sub(r'  const ways = .*\n', line, s) if '  const ways = ' in s else s[:s.index('  const lanes')] + line + s[s.index('  let n = 0'):]
a = s.find('  let n = 0'); b = s.index('\n', a)
s = s[:a] + "  for (const [n, way] of ways.entries()) K.walk(n % 3 ? 'villager' : 'villagerw', way, 0.62 + (n % 4) * 0.05, { cloth: 10 + (n * 5) % 6, from: -1, calm: true, ...(n % 4 === 1 ? { load: 'food' } : n % 4 === 3 ? { pot: true } : {}) });" + s[b:] if 'let n = 0' in s else s
for x, y in (("['wares3', -5, 3.6]", "['wares3', -1.6, 7]"), ("['wares1', 6.6, 3.6]", "['wares1', 1, 0.2]"), ('[-5.6, 2.8, 1, 15, 3]', '[-2.2, 6.2, 1, 15, 3]'), ('[-4.3, 4.4, 4, 13', '[-0.9, 7.8, 4, 13'), ('[6.1, 2.8, 1, 10, 3]', '[0.5, -0.6, 1, 10, 3]'), ('[7.2, 4.2, 4, 11', '[1.7, 1, 4, 11')): s = s.replace(x, y)
open(here + '/s06.js', 'w').write(s)
