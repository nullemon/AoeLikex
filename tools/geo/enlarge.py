# Gives a real place more tiles: python3 tools/geo/enlarge.py <name ...>
# The same piece of country, cut at [78, 90] instead of [60, 70]. Places written as tiles ("36, 20") move with it, walls stay on whole tiles, and the tile numbers in docs/places/<name>.md
# are written anew. Run it once for a land; then cut it with land.py and test it. A mission that is already built on the land needs its own numbers moved by hand.
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NEW = [78, 90]; O = 29
sys.path.insert(0, os.path.join(ROOT, 'tools/geo'))
def main(name):
    from land import Land
    path = f'{ROOT}/tools/geo/places/{name}.json'; R = json.load(open(path)); old = R.get('size', [60, 70])
    if old == NEW: return print(name, 'is large already')
    f = (NEW[0] / old[0] + NEW[1] / old[1]) / 2; a, b = sum(old) / 2 - O, sum(NEW) / 2 - O; before = Land(json.loads(json.dumps(R)))
    big = lambda v: (v - a) * f + b
    wall = [tuple(map(float, p.split(','))) for p in R.get('plan', {}).get('wall', []) if isinstance(p, str)]; lines = [sorted({p[k] for p in wall}) for k in (0, 1)]
    def move(v, k, whole=False): # what lies beside a wall keeps its distance from it
        near = min(lines[k], key=lambda w: abs(w - v), default=None)
        return round(big(near)) + v - near if near is not None and abs(near - v) <= 2.7 and not whole else (round(big(v)) if whole else big(v))
    def tiles(p, whole=False):
        m = re.fullmatch(r'\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*', p) if isinstance(p, str) else None
        return ', '.join(f'{round(move(float(v), k, whole), 1):g}' for k, v in enumerate(m.groups())) if m else p
    def walk(o, key='', whole=False):
        if isinstance(o, dict): return {k: walk(v, k, whole or k == 'plan') for k, v in o.items()}
        if isinstance(o, list):
            if len(o) == 3 and isinstance(o[0], str) and all(isinstance(v, (int, float)) for v in o[1:]): return [o[0], *[round(v * f, 1) for v in o[1:]]]
            return [walk(v, key, whole) for v in o]
        return tiles(o, whole) if isinstance(o, str) else o
    R = walk(R); R['size'] = NEW; R['pocket'] = round(R.get('pocket', 250) * f * f)
    for kind in ('open', 'shut', 'lake', 'town', 'forest', 'field', 'river', 'road'):
        for o in R.get(kind, []):
            for k in ('r', 'width', 'fordwide', 'clear'):
                if k in o and not (kind == 'shut' and k == 'width'): o[k] = round(o[k] * (f if kind != 'road' else 1.15), 1)
    json.dump(R, open(path, 'w'), indent=1, ensure_ascii=False); after = Land(R)
    doc = f'{ROOT}/docs/places/{name}.md'
    if not os.path.exists(doc): return print(name, 'has no page in docs/places')
    old_text = os.environ.get('DOC_BEFORE'); text = open(f'{old_text}/{name}.md' if old_text else doc).read()
    open(doc, 'w').write(renumber(text, before.marks, after.marks, f, big)); print(name, 'enlarged by', round(f, 3))
N = r'-?\d{1,3}(?:\.\d)?'; EDGE = r'(?<![\d.,/=–-])'; END = r'(?![\d.]*\d|, ?\d{3}\b| *(?:km|m|metres|per cent|years|tiles|January|February|March|April|May|June|July|August|September|October|November|December)\b)'
def renumber(text, old, new, f, big): # the tile numbers in the page of a place
    num = lambda t: f'{round(big(float(t)), 1):g}' if '.' in t else str(round(big(float(t)))); out = []
    show = lambda p, like: ', '.join(f'{v:.1f}'.replace('.0', '') if '.' in like else str(round(v)) for v in p)
    span = re.compile(EDGE + f'({N}) to ({N}), ({N})(?: to ({N}))?' + END); pair = re.compile(EDGE + f'({N}), ({N})' + END); tight = re.compile(EDGE + r'(-?\d{1,2}),(-?\d{1,2})(?!\.?\d|,\d)')
    def turn(line):
        done = []; keep = lambda t: done.append(t) or f'\x01{chr(0xE000 + len(done) - 1)}\x01'
        line = re.sub(r'\b(?:pages?|pp?\.|chapters?|volumes?|verses?|sections?) [\d ,;to–-]*\d', lambda m: keep(m[0]), line)
        line = re.sub(rf'\b([xy]) ({N})(?: to ({N}))?(?![\d.]*\d)', lambda m: keep(f'{m[1]} {num(m[2])}' + (f' to {num(m[3])}' if m[3] else '')), line)
        line = re.sub(EDGE + f'({N}), ({N}) to ({N}), ({N})' + END, lambda m: keep(f'{num(m[1])}, {num(m[2])} to {num(m[3])}, {num(m[4])}'), line)
        line = span.sub(lambda m: keep(f'{num(m[1])} to {num(m[2])}, {num(m[3])}' + (f' to {num(m[4])}' if m[4] else '')), line)
        line = pair.sub(lambda m: keep(f'{num(m[1])}, {num(m[2])}'), line); line = tight.sub(lambda m: keep(f'{num(m[1])},{num(m[2])}'), line)
        return re.sub('\x01(.)\x01', lambda m: done[ord(m[1]) - 0xE000], line)
    for line in text.split('\n'):
        links = []; line = re.sub(r'\]\([^)]*\)', lambda m: links.append(m[0]) or f'\x00{len(links) - 1}\x00', line); cells = line.split('|'); mark = cells[1].strip() if len(cells) > 2 else ''
        if mark in old:
            for i, c in enumerate(cells):
                m = re.fullmatch(f'({N}), ({N})', c.strip())
                if m and max(abs(float(m[k + 1]) - old[mark][k]) for k in (0, 1)) < 1.2: cells[i] = f' {show(new[mark], c)} '
                elif i > 1: cells[i] = turn(c)
            line = '|'.join(cells)
        else: line = turn(line)
        line = re.sub(r'((?:[Oo]ne tile is|[Aa] tile is|[Aa] tile ≈)(?: about)? ?)(\d+)( m)', lambda m: f'{m[1]}{round(int(m[2]) / f)}{m[3]}', line)
        line = re.sub(r'\b(radius |within )(\d+)(?= tiles|[,;. )|]|$)', lambda m: f'{m[1]}{round(int(m[2]) * f)}', line)
        out.append(re.sub('\x00(\\d+)\x00', lambda m: links[int(m[1])], line.replace('2 tiles wide, stone steps', '4 tiles wide, stone steps')))
    return '\n'.join(out)
for n in sys.argv[1:]: main(n)
