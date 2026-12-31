"""New pictures for a unit whose sheet is already in the game: only what is new or changed is rendered, in the palette of the sheet, and put beside the old ones.

    python3 tools/blender/moment_pics.py list <unit>                       which numbers the movements have
    python3 tools/blender/moment_pics.py <folder> <unit>:<dir> <numbers>   render some of them in one direction (0-7)
    python3 tools/blender/moment_pics.py <folder> pack <unit>              puts every rendered picture into the sheet; movements that are new are added at the end
    python3 tools/blender/moment_pics.py whole <unit>                      the numbers to render when something on him was changed for good and no old picture may stay
    WHOLE=1 python3 tools/blender/moment_pics.py <folder> pack <unit>      ... and the packing of them, in the colours of the old sheet; it stops if an old picture would be left
"""
import os, sys, json, glob
import numpy as np
GREAT = ('ram', 'stonethrower', 'mahashila', 'rathamusala')      # the great machines have their own renderer: python3 tools/blender/siege.py <folder> <unit>:<dir>:<numbers>
def add(kind):
    import moves_horse as mh, people as pe
    if kind in ('shivajirides', 'rustamzaman', 'fazlkhan'): mh.LEVEL[kind] = mh.LEVEL[{'shivajirides': 'rajput'}.get(kind, 'savar')]
    (kind in mh.LEVEL or pe.LIKE.get(kind) in mh.LEVEL) and kind != 'marathahorse' and mh.great(kind)      # the charge of the riders
    if kind in ('prithviraj', 'babur', 'bangash', 'dilerkhan', 'muhammadshah') and not any(a == 'wind' for a, *_ in mh.SETS[kind]): mh.SETS[kind] = [*mh.SETS[kind], ('wind', 4, mh.SETS[kind][0][2], None)]; mh.TIMES[kind] = {**mh.TIMES[kind], 'wind': .80}      # riders with a bow do not charge: they look after their arrow
    q = {}; n = 0
    for a, c, *_ in mh.SETS.get(kind, ()): q[a] = n; n += c
    if q.get('rush', 0) - q.get('lift', 0) == 4 and (kind not in mh.LEVEL or kind in ('shivajirides', 'rustamzaman', 'fazlkhan', 'alexander', 'ashoka', 'lodihorse')): mh.TWIN.setdefault(kind, {})[q['lift'] + 3] = q['rush'] + 3      # the heroes' sheets are full: the last picture before the gallop is that of the gallop
    import moves_line as ml; ml.add(kind)      # sword, spear and bow


def heroic(kind):
    """Is he one of heroes.py? His size is given there."""
    import re; return bool(re.search(rf"('{kind}': |\b{kind}=)\.[789]", open(os.path.join(HERE, 'heroes.py')).read()))


def model(folder, kind, d=0):
    """pixel_art.py, ready for this unit; whoever has a file of his own is made there."""
    sys.argv = ['x', folder, f'{kind}:{d}']
    if kind in ('khandait', 'longbowman', 'pattabaz'): import soldiers
    elif kind in ('mavala', 'shivajirides', 'rustamzaman', 'fazlkhan'): import maratha
    elif kind in ('babur', 'sanga', 'sangascars', 'ibrahimlodi', 'hasankhan', 'ajja', 'mahmudkhalji', 'lodihorse'): import mewar
    elif kind == 'javelin': import newfolk
    elif kind in ('axeman', 'robber'): import footheroes      # the robber: with the footheroes.py that knows robber.py
    elif heroic(kind): import heroes
    import pixel_art as pa
    if kind in BIG: pa.SIZE = BIG[kind]
    if 'heroes' in sys.modules and kind in heroes.PLUM: pa.unpink = heroes.keep_plum(pa.unpink)
    return pa


BIG = dict(alexander=.78, ashoka=.78, naiki=.82, prithviraj=.78)      # their sheets were not made smaller with the others


HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A = sys.argv[1:]; W, H = 2048, 4096; WHOLE = bool(os.environ.get('WHOLE'))


def write(path, kind, new):
    """Into the list of all pictures, everything else staying where it stands."""
    m = json.load(open(path)); m['units'][kind].update(new); json.dump(m, open(path + '.new', 'w'), indent=1); os.replace(path + '.new', path)


LISTED = ('elephant', 'warelephant', 'horseman', 'companion', 'ghuridlancer', 'savar', 'rajput', 'swordsman', 'spearman', 'archer', 'guardsman', 'cholaguard', 'phalangite', 'mavala', 'khandait', 'longbowman', 'pattabaz', 'axeman', 'javelin', 'robber')      # soldiers: they keep all
SPARE = (('lift', 0, 'walk', 0), ('wind', 3, 'guard', 0), ('lift', 1, 'walk', 1), ('wind', 2, 'guard', 1), ('wind', 0, 'guard', 0))


def whole(kind):
    """One number for every picture that is seen in more than one place."""
    pa = model('/tmp', kind); add(kind); man = json.load(open(os.path.join(pa.SPR, 'manifest.json')))['units'][kind]; fr = pa.frames_of(kind); n0 = len(man['frames']) // 8; twin = pa.TWIN.get(kind, {}); seen, out = {}, []
    for n in sorted(range(len(fr)), key=lambda n: n in twin):
        old = tuple(tuple(man['frames'][d * n0 + man['anims'][fr[n][0]][0] + fr[n][1]]) for d in range(8))
        if n in twin or old in seen: continue
        seen[old] = n; out.append(n)
    return out


def pack(folder, kind):
    from PIL import Image
    sys.argv = ['x', folder, kind]
    if kind in GREAT: sys.argv = ['siege.py', folder, kind + ':0']; import siege
    pa = sys.modules['pixel_art'] if kind in GREAT else model(folder, kind); add(kind)
    man = json.load(open(os.path.join(pa.SPR, 'manifest.json')))['units'][kind]; names = man.get('files') or [man['file']]; old = [Image.open(os.path.join(pa.SPR, n)).convert('RGBA') for n in names]
    was = sum(i.width * i.height for i in old); n0 = len(man['frames']) // 8; fr = pa.frames_of(kind); first, at = dict(man['anims']), n0      # what is in the game keeps its place; what is new comes behind it
    for a, c, *_ in pa.SETS[kind]:
        if a not in first: first[a] = [at, c]; at += c
        assert first[a][1] == c, (a, first[a], c)
    slot = lambda n: first[fr[n][0]][0] + fr[n][1]      # number among the unit's movements -> place in the sheet
    px = np.concatenate([np.array(i).reshape(-1, 4) for i in old]); px = px[px[:, 3] == 255][:, :3]; px = np.unique(px, axis=0).astype(np.float32); pal = px[~((np.minimum(px[:, 0], px[:, 2]) > 2.5 * px[:, 1]) & (abs(px[:, 0] - px[:, 2]) < 30))]
    down = lambda n: lie(n) or fr[n][:2] == ('die', 3)
    def light(n):      # as in assemble() of pixel_art.py: a horse that lies in the sun turns neither orange nor white
        calm = 0 if kind not in pa.BAY else {1: .62, 2: .75, 3: .88}.get(fr[n][1], .5) if fr[n][0] == 'die' else .5
        return lie(n) and (kind in pa.RIDERS and 'horse' or True), calm, (kind in pa.GREY and down(n)) * (.5 if kind == 'ashoka' else 1), kind in pa.DARK and down(n) and fr[n][:2] not in (('rot', 3), ('rot', 4))
    lie = lambda n: fr[n][0] == 'rot' or fr[n][0] == 'die' and fr[n][1] > 3; ax, ay = round(pa.SAX * pa.SIZE), round(pa.SAY * pa.SIZE); twin = {slot(a): slot(b) for a, b in pa.TWIN.get(kind, {}).items()}; pics, new = {}, {}
    from PIL import ImageFilter
    grow = lambda m, r: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(5))) / 255.
    def cut(v, d):      # as siege_cut.py: the shadow of a raised arm stays near the machine and near the shadow it has at rest
        x, y, w, h, a, b, *p = man['frames'][d * n0]; m = Image.new('L', (round(pa.SW * pa.SIZE), round(pa.SH * pa.SIZE))); m.paste(old[p[0] if p else 0].crop((x, y, x + w, y + h)).getchannel('A').point(lambda q: 255 * (q > 0)), (ax - a, ay - b))
        rest = np.array(m.resize((v.shape[1], v.shape[0]), 0)) > 0; v = v.copy(); v[..., 4] *= np.clip(np.maximum(grow(rest, 8), grow(v[..., 3] > .5, 10)) * 1.4 - .2, 0, 1); return v
    for d in range(8):
        z = np.load(os.path.join(folder, f'{kind}_{d}.npz'))
        for k in z.files:
            v = cut(z[k], d) if kind in GREAT else z[k]; v = pa.settle(pa.unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], *(light(int(k)) if WHOLE else (lie(int(k)), .5 * (kind in pa.BAY and kind not in GREAT), 0, 0))); im = pa.sprite(*v, pal); b = im.getchannel('A').getbbox(); new[d, slot(int(k))] = (im.crop(b), ax - b[0], ay - b[1])
            if b[0] == 0 or b[1] == 0 or b[2] == im.width or b[3] == im.height: print('CLIPPED', d, k, b)
    def shelves(together):      # so many directions at a time, highest first
        parts, x, y, row, pos, high = [[]], 0, 0, 0, {}, 0
        for d in range(0, 8, together):
            for q in sorted((q for q in pics if d <= q[0] < d + together), key=lambda q: -pics[q][0].height):
                w, h = pics[q][0].size
                if x + w > W: x, y, row = 0, y + row + 1, 0
                if y + h > H: parts.append([]); high += y; x = y = row = 0
                parts[-1].append(q); pos[q] = (x, y, len(parts) - 1); x += w + 1; row = max(row, h)
        return high + y + row, parts, pos
    give = [(first[x][0] + i, first[y][0] + j) for x, i, y, j in SPARE if x in first and x not in man['anims'] and i < first[x][1]] if kind not in LISTED else []      # a sheet may grow by one third: what a hero can do without, least needed first
    for q in [q for q in give if any((d, q[0]) not in new for d in range(8))]: twin[q[0]] = q[1]; give.remove(q); print('without', q[0] - n0, '(not rendered)')
    while True:
        pics.clear()
        key = {}
        for d in range(8):
            same = {}
            for f in range(at):
                old_ = tuple(man['frames'][d * n0 + f]) if f < n0 else None
                if WHOLE and not f: same.update({tuple(man['frames'][d * n0 + g]): (d, g) for g in reversed(range(n0)) if (d, g) in new})
                q = same.setdefault(old_, (d, f)) if old_ and (d, f) not in new else (d, f); key[d, f] = q      # one picture, though it is shown at several places
                if twin.get(f, f) != f and ((d, twin[f]) in new or f >= n0): q = key[d, f] = key.get((d, twin[f]), (d, twin[f]))
                if q in pics: continue
                assert q in new or not WHOLE, ('an old picture would stay', q, d, f)
                if q in new: pics[q] = new[q]
                else: assert f < n0, ('not rendered', d, f); x, y, w, h, a, b, *p = man['frames'][d * n0 + f]; pics[q] = (old[p[0] if p else 0].crop((x, y, x + w, y + h)), a, b)
        size, parts, pos = min((shelves(k) for k in (1, 2, 4, 8)), key=lambda s: s[0])
        if W * size <= was * 4 / 3 or not give: break
        f, g = give.pop(0); twin[f] = g; print('without', f - n0)
    files, area = [], 0
    for p, qs in enumerate(parts):
        im = Image.new('RGBA', (W, max(pos[q][1] + pics[q][0].height for q in qs))); [im.paste(pics[q][0], pos[q][:2]) for q in qs]; files.append(kind + (f'_{p + 1}' if p else '') + '.png'); pa.save_png(im, os.path.join(pa.SPR, files[-1])); area += im.width * im.height; print(files[-1], im.size)
    cells = [[*pos[key[d, f]][:2], *pics[key[d, f]][0].size, *pics[key[d, f]][1:], pos[key[d, f]][2]] for d in range(8) for f in range(at)]
    write(os.path.join(pa.SPR, 'manifest.json'), kind, dict({'top': max(pics[key[d, first['idle'][0]]][2] for d in range(8)) / pa.DENS + 4} if WHOLE else {}, file=files[0], files=files, frames=cells, anims=first, times=pa.TIMES[kind])); print(kind, 'points before and after', was, area, 'x%.2f' % (area / was))


if __name__ == '__main__':
    if A[0] == 'whole': print(','.join(map(str, whole(A[1]))))
    elif A[0] == 'list':
        pa = model('/tmp', A[1]); add(A[1]); n = 0
        for a, c, *_ in pa.SETS[A[1]]: print(a, n, c, [i for i in range(n, n + c) if i not in pa.TWIN.get(A[1], {})]); n += c
    elif A[1] == 'pack': pack(A[0], A[2])
    else:
        os.environ['FR'] = A[2]; os.makedirs(A[0], exist_ok=True); k, d = A[1].split(':'); pa = model(A[0], k, d); add(k); pa.render_dir(k, int(d)); os.path.exists(pa.TMP) and os.remove(pa.TMP); print('done', A[1])
