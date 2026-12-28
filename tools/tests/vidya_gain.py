"""What the studies of the Vidyapitha bring to the computer that uses them. For each seed three matches of computer against computer on Standard:
nobody may build it, only A, only B. A side is then compared with itself in the match where nobody studies.

    python3 tools/tests/vidya_gain.py [seconds] [seed ...]      (RUN="sh queue.sh": a command to put before every node call; STEP=300: every match in pieces of 300 seconds)
"""
import json, os, subprocess, sys
T = sys.argv[1] if len(sys.argv) > 1 else '1300'; seeds = sys.argv[2:] or ['3', '5', '8', '11']; run = os.environ.get('RUN', '').split(); STEP = os.environ.get('STEP', '0'); here = os.path.dirname(os.path.abspath(__file__))
def one(seed, who):
    f = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'vidya_gain_%s_%s_%d.json' % (seed, who, os.getpid())) if STEP != '0' else ''
    miss = 0
    for turn in range(90):
        out = subprocess.run(run + ['node', os.path.join(here, 'vidya.mjs'), 'gain', seed, T, who, STEP, f], capture_output=True, text=True).stdout.strip().split('\n')[-1]
        r = json.loads(out) if out.startswith('{') else None
        if not r: miss += 1      # cut off: the piece is played once more from where the match was laid aside
        if (r and 'more' not in r) or miss > 2: break
    if f and os.path.exists(f): os.remove(f)
    return r if r and 'sides' in r else None
print('seed side  studies  goods without -> with      soldiers raised   killed      lost(=killed by the other)   people')
tot = []
for seed in seeds:
    none, a, b = one(seed, 'none'), one(seed, 'A'), one(seed, 'B')
    for me, r in ((0, a), (1, b)):
        if not none or not r: print(seed, 'AB'[me], 'no result (the match was cut off)'); continue
        w, o, w0, o0 = r['sides'][me], r['sides'][1 - me], none['sides'][me], none['sides'][1 - me]
        g = 100 * (w['got'] / w0['got'] - 1); tot.append((g, w['killed'] - w0['killed'], o['killed'] - o0['killed'], w['raised'] - w0['raised'], len(w['known'])))
        print('%4s  %s    %2d      %6d -> %6d (%+5.1f%%)   %3d -> %3d      %3d -> %3d   %3d -> %3d                   %3d -> %3d   %s' % (seed, 'AB'[me], len(w['known']), w0['got'], w['got'], g, w0['raised'], w['raised'], w0['killed'], w['killed'], o0['killed'], o['killed'], w0['pop'], w['pop'], ('ended: ' + json.dumps(r['over'])) if r['over'] else ''))
if tot:
    n = len(tot); print('mean of %d: goods %+.1f%%, killed %+.1f, lost %+.1f, raised %+.1f, studies %.1f' % (n, sum(t[0] for t in tot) / n, sum(t[1] for t in tot) / n, sum(t[2] for t in tot) / n, sum(t[3] for t in tot) / n, sum(t[4] for t in tot) / n))
