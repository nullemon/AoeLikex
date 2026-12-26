"""Every sheet a manifest entry names must be a file git knows: python3 tools/manifest_check.py"""
import json, subprocess, sys, os
m = json.load(open('assets/sprites/manifest.json'))
names = set()
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('file', 'files', 'sheet', 'sheets'): names.update([v] if isinstance(v, str) else [x for x in v if isinstance(x, str)])
            walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(m)
known = set(subprocess.run(['git', 'ls-files', '--cached', 'assets/sprites'], capture_output=True, text=True).stdout.split())
bad = sorted(n for n in names if ('assets/sprites/' + os.path.basename(n)) not in known)
print('\n'.join(bad) if bad else 'every sheet is in git (%d)' % len(names)); sys.exit(1 if bad else 0)
