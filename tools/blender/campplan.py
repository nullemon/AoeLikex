"""What stands on the map of the campaigns (js/campmap.js) and where. Longitude and latitude from tools/geo/places/<battle>.json and docs/places; all else in points of a 1920 x 1080 screen.

    python3 tools/blender/campplan.py        writes js/campplaces.js from this list

LEGENDS  id: (longitude, latitude of the place, where the object stands: points on the sheet, side of the name, b: below)            the whole map
SOON     the same for the legends still to come, with the name as it is read
VIEWS    one closer sheet: which battles, and what is written on it. A long life has two.
"""
import math, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
W, H = 1920, 1080
WHOLE = ((82., 20.45), 38.5, 1.12)                                     # middle of the whole map, points to a degree of latitude, and how much wider than true it is drawn, as old maps are: India fills the sheet from top to bottom

LEGENDS = dict(
    porus=(73.318, 32.592, (540, 120), 'l'), prithviraj=(76.925, 29.764, (652, 205), 'l'), sanga=(77.521, 27.035, (800, 346), 'r'), hammir=(76.458, 26.020, (650, 304), 'l'), pratap=(73.708, 24.911, (533, 380), 'l'),
    naiki=(72.885, 24.600, (612, 470), 'l'), shivaji=(73.440, 18.230, (545, 655), 'l'), pulakeshin=(75.683, 15.919, (600, 765), 'l'), bajirao=(74.928, 19.892, (748, 580), 'r'), chandbibi=(74.754, 19.096, (762, 680), 'r'),
    krishnadevaraya=(76.460, 15.330, (802, 794), 'r'), akbar=(78.020, 27.180, (892, 222), 'r'), samudragupta=(81.378, 25.353, (998, 410), 'r'), chandragupta=(85.140, 25.600, (1152, 282), 'r'), durgavati=(79.988, 23.042, (932, 500), 'r'), ashoka=(85.849, 20.212, (1190, 592), 'r'))
SOON = dict(
    skandagupta=('Samrat Skandagupta', 70.460, 21.520, (438, 548), 'l'), yashodharman=('King Yashodharman', 75.090, 24.040, (762, 440), 'b'), lachit=('Lachit Borphukan', 91.714, 26.188, (1432, 364), 'r'), rudrama=('Rani Rudrama Devi', 79.600, 17.970, (966, 648), 'r'),
    rajendra=('Emperor Rajendra Chola', 79.450, 11.210, (932, 884), 'r'), rajaraja=('Emperor Rajaraja Chola', 79.140, 10.790, (866, 985), 'r'), tipu=('Tipu Sultan', 76.680, 12.420, (660, 880), 'l'), marthanda=('Maharaja Marthanda Varma', 77.254, 8.180, (690, 984), 'l'))

B = lambda n: json.load(open(os.path.join(ROOT, 'tools/geo/places', n + '.json')))['centre'][::-1]
SAME = dict(tarain2='tarain', threekings='kaushambi', forestkings='khoh', puri='rajapuri', panipat_vanguard='panipat1556', ranthambore_akbar='ranthambore', ahmedabad_akbar='ahmedabad1573', haldighati_amber='haldighati', gogunda_amber='gogunda', ahmednagar_murad='ahmednagar')

# views: name of the picture, battles in their order, and the names on the sheet
#   fort: battles for a fort or a town, drawn as one; the others are fields, drawn as a standard.
VIEWS = [
    dict(id='porus', of='porus', fights='hydaspes', cap=230, names=[('Hydaspes', 72.62, 32.05, 'r'), ('Akesines', 73.95, 32.15, 'r'), ('Salt Range', 72.35, 32.72, 'h'), ('Taxila', 72.82, 33.75, 't')]),
    dict(id='chandragupta1', of='chandragupta', fights='hotdish pataliputra', cap=420, fort='pataliputra', names=[('Ganga', 85.75, 25.52, 'r'), ('Son', 84.55, 25.40, 'r'), ('Pataliputra', 85.14, 25.61, 't'), ('Rajagriha', 85.42, 25.02, 't')]),
    dict(id='chandragupta2', of='chandragupta', fights='pataliputra seleucus', new='seleucus', fort='pataliputra', names=[('Ganga', 80.6, 26.0, 'r'), ('Yamuna', 77.9, 26.9, 'r'), ('Indus', 71.2, 31.4, 'r'), ('Himalaya', 80.4, 30.6, 'h'), ('Vindhya', 79.0, 23.8, 'h'), ('Mathura', 77.68, 27.50, 't'), ('Taxila', 72.82, 33.75, 't')]),
    dict(id='ashoka', of='ashoka', fights='kalinga', cap=230, names=[('Mahanadi', 84.7, 20.55, 'r'), ('Chilika', 85.35, 19.65, 'r'), ('Tosali', 85.84, 20.20, 't'), ('Samapa', 84.83, 19.53, 't')]),
    dict(id='samudragupta', of='samudragupta', fights='threekings forestkings kanchi', fort='kanchi', names=[('Pataliputra', 85.14, 25.61, 't'), ('Ganga', 83.4, 25.75, 'r'), ('Narmada', 77.3, 22.6, 'r'), ('Godavari', 78.6, 19.1, 'r'), ('Krishna', 77.6, 16.5, 'r'), ('Vindhya', 78.6, 24.0, 'h')]),
    dict(id='pulakeshin', of='pulakeshin', fights='uncle puri narmada vatapi', fort='puri vatapi', names=[('Narmada', 77.4, 22.75, 'r'), ('Tapti', 75.0, 21.35, 'r'), ('Godavari', 76.4, 19.4, 'r'), ('Krishna', 76.4, 16.35, 'r'), ('Sahyadri', 74.05, 17.3, 'h'), ('Kanchi', 79.70, 12.84, 't')]),
    dict(id='naiki', of='naiki', fights='kasahrada', cap=230, names=[('Banas', 72.25, 24.05, 'r'), ('Abu', 72.72, 24.72, 'h'), ('Aravalli', 73.55, 25.0, 'h'), ('Anahilapataka', 72.12, 23.85, 't'), ('Chandravati', 72.76, 24.43, 't')]),
    dict(id='prithviraj', of='prithviraj', fights='gudapura mahoba tarain tarain2', fort='gudapura mahoba', names=[('Yamuna', 77.5, 27.95, 'r'), ('Ganga', 79.3, 27.45, 'r'), ('Chambal', 77.4, 26.35, 'r'), ('Betwa', 78.9, 25.5, 'r'), ('Ajmer', 74.64, 26.45, 't'), ('Delhi', 77.19, 28.60, 't'), ('Aravalli', 75.6, 27.4, 'h')]),
    dict(id='hammir', of='hammir', fights='ranthambore hinduvat stone lastgate', cap=1000, fort='ranthambore stone lastgate', names=[('Banas', 76.45, 26.20, 'r'), ('Chambal', 76.75, 25.78, 'r'), ('Ranthambore', 76.455, 26.02, 't')]),
    dict(id='krishnadevaraya', of='krishnadevaraya', fights='diwani udayagiri kondavidu raichur', fort='udayagiri kondavidu raichur', names=[('Hampi', 76.46, 15.33, 't'), ('Krishna', 78.9, 16.35, 'r'), ('Tungabhadra', 77.3, 15.75, 'r'), ('Penner', 78.6, 14.7, 'r'), ('Eastern Hills', 78.75, 15.3, 'h')]),
    dict(id='sanga', of='sanga', fights='khatoli dholpur gagron bayana khanwa', fort='bayana gagron', names=[('Chittor', 74.65, 24.88, 't'), ('Chambal', 76.85, 26.05, 'r'), ('Banas', 75.4, 25.95, 'r'), ('Yamuna', 78.1, 27.25, 'r'), ('Agra', 78.02, 27.18, 't'), ('Aravalli', 74.6, 26.3, 'h')]),
    dict(id='durgavati', of='durgavati', fights='bazbahadur narrai narrai2', cap=620, names=[('Narmada', 79.75, 23.02, 'r'), ('Garha', 79.90, 23.15, 't'), ('Singorgarh', 79.62, 23.60, 't')]),
    dict(id='pratap', of='pratap', fights='chittor haldighati gogunda mohi kumbhalgarh dewair lasthunt', fort='chittor gogunda kumbhalgarh', names=[('Banas', 74.15, 25.02, 'r'), ('Berach', 74.28, 24.80, 'r'), ('Aravalli', 73.42, 24.98, 'h'), ('Udaipur', 73.69, 24.58, 't')]),
    dict(id='shivaji1', of='shivaji', fights='purandar pratapgad kolhapur panhala pavankhind chakan umberkhind pune purandar1665 sinhagad', fort='purandar panhala chakan pune purandar1665 sinhagad', names=[('Raigad', 73.44, 18.23, 't'), ('Bhima', 74.35, 18.45, 'r'), ('Krishna', 74.25, 17.35, 'r'), ('Sahyadri', 73.72, 17.45, 'h'), ('Rajapur', 73.52, 16.66, 't')]),
    dict(id='shivaji2', of='shivaji', fights='sinhagad dindori salher panhala1673 umrani ponda vellore lastride', new='dindori', fort='sinhagad salher panhala1673 ponda vellore', names=[('Raigad', 73.44, 18.23, 't'), ('Surat', 72.83, 21.17, 't'), ('Godavari', 75.6, 19.45, 'r'), ('Krishna', 76.6, 16.3, 'r'), ('Kaveri', 77.8, 12.0, 'r'), ('Sahyadri', 74.6, 15.0, 'h'), ('Jinji', 79.41, 12.25, 't')]),
    dict(id='bajirao', of='bajirao', fights='palkhed jaitpur delhi bhopal', fort='jaitpur', names=[('Pune', 73.86, 18.52, 't'), ('Narmada', 77.5, 22.65, 'r'), ('Yamuna', 78.0, 26.95, 'r'), ('Ganga', 80.0, 27.05, 'r'), ('Godavari', 76.4, 19.25, 'r'), ('Vindhya', 76.3, 22.6, 'h'), ('Aravalli', 74.4, 26.0, 'h')]),
    dict(id='chandbibi', of='chandbibi', fights='ahmednagar sonpet', cap=440, fort='ahmednagar', names=[('Godavari', 75.5, 19.35, 'r'), ('Bhima', 74.5, 18.45, 'r'), ('Paithan', 75.38, 19.48, 't')]),
    dict(id='akbar', of='akbar', fights='panipat_vanguard ranthambore_akbar ahmedabad_akbar haldighati_amber gogunda_amber ahmednagar_murad', fort='ranthambore_akbar ahmednagar_murad', names=[('Agra', 78.02, 27.18, 't'), ('Yamuna', 79.2, 26.35, 'r'), ('Narmada', 76.8, 22.3, 'r'), ('Godavari', 76.4, 19.2, 'r'), ('Aravalli', 74.6, 26.4, 'h'), ('Vindhya', 77.4, 23.1, 'h')]),
]
ROOM = (190, 205, 1130, 935)                                           # the part of a closer sheet that neither the title nor the panel covers


def name(i):
    """The legend's name as js/campaigns.js has it, or as it stands in SOON."""
    return SOON[i][0] if i in SOON else re.search(r"id: '%s', legend: '([^']+)'" % i, open(os.path.join(ROOT, 'js/campaigns.js')).read())[1]


def at(b): return B(SAME.get(b, b))


def place(mid, deg, *q): stretch, lon, lat = (1., *q)[-3:]; return (W / 2 + (lon - mid[0]) * math.cos(math.radians(mid[1])) * deg * stretch, H / 2 - (lat - mid[1]) * deg)


def bow(p, q, side):
    """Four points of the way from one battle to the next: a slight bow, as a pen would lead it. js/campmap.js `drawWay` has the same."""
    dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy) + 1e-9; b = side * min(38, .13 * l); nx, ny = -dy / l * b, dx / l * b; return [tuple(p), (p[0] + dx * .3 + nx * .85, p[1] + dy * .3 + ny * .85), (p[0] + dx * .7 + nx * .9, p[1] + dy * .7 + ny * .9), tuple(q)]


def strip(p, q, side):
    """The piece of the sheet that holds this way: left, top, right, bottom."""
    w = bow(p, q, side); return math.floor(min(a for a, _ in w)) - 14, math.floor(min(b for _, b in w)) - 14, math.ceil(max(a for a, _ in w)) + 14, math.ceil(max(b for _, b in w)) + 14


def frame(v):
    """Middle and scale of a closer sheet: its battles fill the free part."""
    if 'mid' in v: return v['mid'], v['deg']
    q = [at(b) for b in v['fights'].split()]; x0, x1, y0, y1 = min(a for a, _ in q), max(a for a, _ in q), min(b for _, b in q), max(b for _, b in q); c = math.cos(math.radians((y0 + y1) / 2)); l, t, r, b = ROOM
    deg = min((r - l) / max(1e-6, (x1 - x0) * c), (b - t) / max(1e-6, y1 - y0), v.get('cap', 820)); mx, my = (l + r) / 2, (t + b) / 2; lat = (y0 + y1) / 2 + (my - H / 2) / deg; lon = (x0 + x1) / 2 + (W / 2 - mx) / deg / math.cos(math.radians(lat)); return (round(lon, 4), round(lat, 4)), round(deg, 2)


def titles(): return {m[1]: (int(i), m[2]) for c in re.findall(r"chapters: \[(.*?)\n *\] ", open(os.path.join(ROOT, 'js/campaigns.js')).read(), re.S) for i, m in enumerate(re.finditer(r"id: '(\w+)', title: '([^']+)'", c))}


def write_beside(v, pts):
    """Side of the words of every battle, so that no two lie on each other; battles on one and the same spot stand below one another at one mark."""
    T = titles(); names = v['fights'].split(); out = []; boxes = []; marks = [(x - 24, y - 40, x + 24, y + 14) for x, y in pts]; over = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    trail = []
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        w_ = bow(p, q, 1 if i % 2 == 0 else -1); trail += [(a[0] + (c[0] - a[0]) * t / 12, a[1] + (c[1] - a[1]) * t / 12) for a, c in zip(w_, w_[1:]) for t in range(12)]
    for i, (b, (x, y)) in enumerate(zip(names, pts)):
        twin = next((k for k, q in enumerate(pts[:i]) if math.hypot(q[0] - x, q[1] - y) < 30 and not out[k].get('under')), None); wide = (len(T[b][1]) + 3) * 10.6; e = {}
        def box(side, dx=0, dy=0): return dict(r=(x + 26 + dx, y - 17 + dy, x + 26 + wide + dx, y + 9 + dy), l=(x - 28 - wide + dx, y - 17 + dy, x - 28 + dx, y + 9 + dy), b=(x - wide / 2 + dx, y + 14 + dy, x + wide / 2 + dx, y + 40 + dy), t=(x - wide / 2 + dx, y - 68 + dy, x + wide / 2 + dx, y - 42 + dy))[side]
        cost = lambda q: sum(over(q, o) for o in boxes) * 3 + sum(over(q, o) for k, o in enumerate(marks) if k != i) * 2 + sum(q[0] - 6 < a < q[2] + 6 and q[1] - 3 < c < q[3] + 3 for a, c in trail) * 260 + max(0, q[2] - 1290) * 60 + max(0, 70 - q[0]) * 60 + max(0, q[3] - 1010) * 40 + (4000 if q[0] < 520 and q[1] < 170 else 0)
        if twin is not None: e['under'] = 1; e['side'] = out[twin]['side']; tries = [(e['side'], 0, dy) for dy in (28, -28, 56, 84, -56)]
        else: tries = [(s_, 0, 0) for s_ in 'rlbt'] + [(s_, 0, dy) for s_ in 'rl' for dy in (-18, 18, -28, 28)] + [(s_, dx, dy) for s_ in 'tb' for dx in (-34, 34, -58, 58) for dy in (0, 8)]
        s_, dx, dy = min(tries, key=lambda t: cost(box(*t)) + 12 * tries.index(t)); e['side'] = s_
        if dx or dy: e['off'] = [dx, dy]
        boxes.append(box(s_, dx, dy)); out.append(e); c = cost(box(s_, dx, dy)) - 3 * over(boxes[-1], boxes[-1])
        if c > 60: print('   words lie on something:', v['id'], b, round(c))
    return out, boxes


def write():
    k = lambda p: [round(p[0], 1), round(p[1], 1)]; legends = {}
    for i, (a, b, s, side) in LEGENDS.items(): legends[i] = dict(at=k(place(*WHOLE, a, b)), seal=s, side=side)
    for i, (n, a, b, s, side) in SOON.items(): legends[i] = dict(at=k(place(*WHOLE, a, b)), seal=s, side=side, soon=n)
    views = []
    for v in VIEWS:
        mid, deg = frame(v); new = v.get('new'); f = v.get('fort', '').split(); o = []; seen = new is None
        beside = write_beside(v, [place(mid, deg, *at(b)) for b in v['fights'].split()])[0]
        pts = [place(mid, deg, *at(b)) for b in v['fights'].split()]; strips = [None] + [strip(p, q, 1 if i % 2 == 0 else -1) if math.hypot(q[0] - p[0], q[1] - p[1]) >= 34 else None for i, (p, q) in enumerate(zip(pts, pts[1:]))]
        for b, how, way in zip(v['fights'].split(), beside, strips):
            seen = seen or b == new; e = dict(id=b, at=k(place(mid, deg, *at(b)))); e.update(how)
            if way: e['way'] = way
            if b in f: e['fort'] = 1
            if not seen: e['past'] = 1                                 # told on the sheet before; here only where the way comes from
            o.append(e)
        c = place(*WHOLE, *mid); views.append(dict(id=v['id'], of=v['of'], zoom=round(deg / WHOLE[1], 3), mid=k(c), fights=o))
    out = '// Written by tools/blender/campplan.py; change it there. Places on the map of the campaigns, in points of a sheet of 1920 x 1080.\n// legends: at: where the story lies; seal: where the legend\'s object stands, side: of the name; soon: still to come. views: the closer sheets; mid: their middle on the whole map; zoom: how much closer.\n'
    out += 'export const LEGENDS = ' + json.dumps(legends, separators=(',', ':')).replace('},"', '},\n  "') + ';\nexport const VIEWS = ' + json.dumps(views, separators=(',', ':')).replace('},{"id":"', '},\n  {"id":"') + ';\n'
    open(os.path.join(ROOT, 'js/campplaces.js'), 'w').write(out)


if __name__ == '__main__':
    write()
    for v in VIEWS: print(v['id'], *frame(v), [(b, *[round(q) for q in place(*frame(v), *at(b))]) for b in v['fights'].split()])
