#!/usr/bin/env python3
"""Writes js/trees.js from what is in the manifest: every tree picture of trees.py and palms.py that is installed. A kind is listed only when all
its pictures are there, because js/grove.js leaves the old pictures of a kind as soon as one new name of it is listed.
    python3 tools/trees_list.py                          (or, for a trial: another manifest and another file to write)"""
import json, os, re, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = json.load(open(sys.argv[1] if len(sys.argv) > 2 else R + '/assets/sprites/manifest.json')); N = []
for f in ('trees', 'palms'):
    p = R + '/tools/blender/' + f + '.py'
    if os.path.exists(p): T = open(p).read(); N += [n for n in re.findall(r"'([a-z]+_\d)': K\(|^def ([a-z]+_\d)\(", T, re.M) for n in n if n and n not in N]
KIND = dict(datepalm='date', bananas='banana', hollowtree='hollow', climber='vines', fallentree='fallen', ferns='fern', bush='undergrowth')
WHERE = dict(sal='inside', teak='inside hill', banyan='square road village', peepal='square village', mango='grove village', neem='village road', tamarind='road village', jackfruit='village grove', jamun='river grove', kadamba='river pond', arjuna='river', shisham='edge river', semal='edge inside', palash='edge dry', amaltas='edge road', ashoka='village square', babul='dry field', khejri='dry field', ber='dry edge', bamboo='edge village river', banana='village pond', palmyra='field pond coast', coconut='coast pond village', date='dry field pond', areca='grove coast', deodar='hill', chir='hill', vines='inside', hollow='inside', fallen='inside', deadtree='edge dry', sapling='inside', fern='inside', undergrowth='inside', tallgrass='edge')
SIZE = dict(sal_3='young', teak_3='young', banyan_2='mid', peepal_3='young', mango_3='young', neem_3='young', babul_3='young', ashoka_2='young')
RARE = ('bamboo_3', 'mango_2')      # bamboo in flower, dry and golden: once in a lifetime
LOW = ('fern', 'undergrowth', 'tallgrass', 'sapling'); MID = ('mango', 'jackfruit', 'palash', 'ashoka', 'babul', 'khejri', 'amaltas', 'shisham', 'date', 'banana', 'ber')
kind = lambda n: KIND.get(n.split('_')[0], n.split('_')[0]); lacking = {kind(n) for n in N if n not in M['nodes']}; out = []
def cut(n):
    """Where the picture is best cut in two, crown above and foot with shadow below: [row, left, right of the crown, left, right of the foot]. Half of the frame is empty, and the empty half costs time as well."""
    f = os.path.join(os.path.dirname(sys.argv[1]) if len(sys.argv) > 2 else R + '/assets/sprites', M['nodes'][n]['file']); a = np.array(Image.open(f).convert('RGBA'))[..., 3] > 0; h, w = a.shape; best = (.92 * w * h, None)
    def span(b): x = np.where(b.any(0))[0]; return (max(0, int(x[0]) - 1), min(w, int(x[-1]) + 2)) if len(x) else (0, 1)
    for y in range(8, h - 8, 2):
        (p, q), (r, s) = span(a[:y + 2]), span(a[y - 2:]); c = (q - p) * y + (s - r) * (h - y)
        if c < best[0]: best = c, [y, p, q, r, s]
    return best[1]
for n in sorted(N):
    k = kind(n)
    if k in lacking: continue
    size = SIZE.get(n) or ('low' if k in LOW else 'log' if k == 'fallen' else 'dead' if k == 'deadtree' else 'mid' if k in MID else 'tall'); block = 0 if k in LOW or k == 'fallen' else 1
    out.append("  %s: { kind: '%s', size: '%s', where: [%s], block: %d%s%s%s }," % (n, k, size, ', '.join("'%s'" % w for w in WHERE.get(k, 'edge').split()), block, ', left: 1' if block and sum(map(ord, n)) % 2 else '', ', rare: 1' if n in RARE else '', ', cut: %s' % c_ if (c_ := cut(n)) else ''))
p = R + '/js/trees.js'; s = open(p).read(); a = s.index('export const TREES = {'); b = s.index('\n}', a); open(sys.argv[2] if len(sys.argv) > 2 else p, 'w').write(s[:a] + 'export const TREES = {' + ''.join('\n' + q for q in out) + s[b:])
print(len(out), 'listed; waiting for the rest of:', ', '.join(sorted(lacking)))
