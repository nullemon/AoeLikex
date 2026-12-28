"""look.py <name>: the new thing beside old ones, feet on one ground, every pixel as in the game's sprite files; under it all of it at half size, as on an ordinary screen."""
import json, sys, os
sys.path.insert(0, '../work/bld'); from sheet_old import col
from PIL import Image, ImageDraw
OLD = json.load(open('assets/sprites/manifest.json', encoding='utf8')); B = OLD['buildings']; OUT = '../work/bld/out/'; G = (98, 128, 58, 255)
def new(n): e = json.load(open(OUT + n + '.json'))['entry']; return col(Image.open(OUT + n + '.png')), e['ax'], e['ay'], e.get('frames')
def old(n): e = B[n]; return col(Image.open('../work/bld/' + n + '.png')), e['ax'], e['ay'], e.get('frames')
def man():
    for g in OLD.values():
        if isinstance(g, dict) and 'anims' in (g.get('swordsman') or {}): f = g['swordsman']['frames'][0]; return col(Image.open('assets/sprites/swordsman.png')).crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), f[4], f[5]
def put(S, t, x, y): S.alpha_composite(t[0], (int(x - t[1]), int(y - t[2])))
def frame(t, m): f = t[3][m]; return t[0].crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), f[4], f[5]
def finish(S, name, words):
    D = ImageDraw.Draw(S); [D.text(p, w, fill='white') for p, w in words]; h = S.resize((S.width // 2, S.height // 2), Image.LANCZOS); T = Image.new('RGBA', (S.width, S.height + h.height + 20), G); T.paste(S, (0, 0)); T.paste(h, (S.width // 4, S.height + 20)); ImageDraw.Draw(T).text((6, S.height + 6), 'the same at half size', fill='white'); T.convert('RGB').save('../work/bld/look/%s.jpg' % name, quality=93); print(name, T.size)
def rows(name, R):
    w, h = 620, 490; S = Image.new('RGBA', (w * max(map(len, R)), h * len(R)), G); words = []; m = man()
    for j, r in enumerate(R):
        for i, n in enumerate(r): isnew = os.path.exists(OUT + n + '.json'); t = (new if isnew else old)(n); x, y = i * w + 250, j * h + 365; put(S, t, x, y); put(S, m, x - 150, y + 100); words.append(((i * w + 8, j * h + 8), ('NEW  ' if isnew else 'old  ') + n))
    finish(S, name, words)
def fence():
    k = 64; S = Image.new('RGBA', (1500, 900), G); F, Wl = new('fence'), old('wall'); at = lambda i, j: (700 + (i - j) * k, 150 + (i + j) * k // 2); draw = []
    Y = {(i, j) for i in range(8) for j in range(7) if i in (0, 7) or j in (0, 6)}; gx, gy = {(2, 6), (3, 6), (4, 6)}, {(7, 2), (7, 3), (7, 4)}; W_ = {(i, 9) for i in range(1, 7)} | {(10, j) for j in range(0, 5)}
    for T, t, holes in ((Y, F, gx | gy), (W_, Wl, set())):
        for i, j in T - holes: m = ((i - 1, j) in T) + 2 * ((i + 1, j) in T) + 4 * ((i, j - 1) in T) + 8 * ((i, j + 1) in T); draw.append((i + j, frame(t, m), at(i, j)))
    draw += [(9, new('fencegate_x'), at(3, 6)), (10, new('fencegate_y_open'), at(7, 3)), (6.4, old('house'), at(2.6, 2.6)), (8.6, man(), at(5.2, 3.4)), (10.5, man(), at(8, 3)), (10.4, man(), at(3.2, 7.2))]
    for _, t, p in sorted(draw, key=lambda d: d[0]): put(S, t, *p)
    finish(S, 'fence', [((8, 8), 'NEW  fence, fencegate_x (shut), fencegate_y_open      old  wall (age 1), house, swordsman')])
if __name__ == '__main__':
    n = sys.argv[1]
    if n == 'fence': fence()
    else: rows(n, {'smithy': [['smithy_a2', 'smithy_a3', 'smithy_a4'], ['siegeyard_a2', 'barracks_a3', 'stable_a4']], 'arogya': [['arogya_a3', 'arogya_a4'], ['market_a3', 'vidya_a4', 'house_a3']], 'sarai': [['sarai', 'storehouse_a2'], ['market', 'siegeyard_a2']]}[n])
