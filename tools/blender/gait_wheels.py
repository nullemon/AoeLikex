"""Checks for figures with wheels, oxen and camels, beside gait_riders.py (run from tools/blender with the Python that has bpy).

    python3 gait_wheels.py <outdir> match:<kind>      does the model still give the picture in the game? Pictures drawn by pixel_art.py/heroes.py with FR=... in <outdir> beside those of the sheet: <outdir>/match_<kind>.png
    python3 gait_wheels.py <folder> show:<kind>       from the sheets in the game: <folder>/<kind>.png and <kind>.gif, the old walk on the left and the new steps on the right. The ground goes by at the true speed, so a foot or wheel that slides is seen to slide
"""
import sys, os
if len(sys.argv) != 3: sys.exit(__doc__)
OUTDIR = os.path.abspath(sys.argv[1]); JOB, KIND = sys.argv[2].split(':'); sys.argv[2] = KIND + ':0'
import json, glob, importlib
import numpy as np
from PIL import Image
MAP = (112, 128, 72)


def sheets(kind):
    from core import SPR
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['units'][kind]; return m, [Image.open(os.path.join(SPR, f)).convert('RGBA') for f in m.get('files') or [m['file']]]


def game(m, I, d, f):
    """picture f of direction d as the game has it, and where its foot is"""
    q = m['frames'][d * (len(m['frames']) // 8) + f]; return I[q[6] if len(q) > 6 else 0].crop((q[0], q[1], q[0] + q[2], q[1] + q[3])), q[4], q[5]


def match():
    HOME = importlib.import_module(os.environ.get("HOME_", "pixel_art")); import pixel_art as X; X.SIZE, room = {'supplycart': (.78, (330, 280, 158, 176)), 'jinjicart': (.76, (330, 290, 160, 198))}.get(KIND, (X.SIZE, None)); X.SW, X.SH, X.SAX, X.SAY = X.fit(*room) if room else (X.SW, X.SH, X.SAX, X.SAY)      # these two set their room only when they draw
    m, I = sheets(KIND); pal = X.kept(KIND); un = HOME.keep_plum(X.unpink) if KIND in getattr(HOME, 'PLUM', ()) else X.unpink; ax, ay = round(X.SAX * X.SIZE), round(X.SAY * X.SIZE); rows = []
    for p in sorted(glob.glob(os.path.join(OUTDIR, KIND + '_[0-7].npz'))):
        d = int(p[-5]); z = np.load(p)
        for f in sorted(map(int, z.files)):
            v = z[str(f)]; a = X.sprite(*X.settle(un(v[..., :3]), v[..., 3] > .5, v[..., 4], False, .5 if KIND in X.BAY else 0), pal); g, gx, gy = game(m, I, d, f); b = Image.new('RGBA', a.size); b.paste(g, (ax - gx, ay - gy)); A, B = np.array(a).astype(int), np.array(b).astype(int); on = (A[..., 3] == 255) | (B[..., 3] == 255); both = (A[..., 3] == 255) & (B[..., 3] == 255)
            out = (on & ~both).sum() / on.sum() * 100; far = np.abs(A - B)[both][:, :3].mean(); print('%s dir %d picture %d: outline differs in %.1f %% of the points, colour by %.1f of 255' % (KIND, d, f, out, far)); rows.append((b, a))
    w, h = rows[0][0].size; n = min(len(rows), 6); S = Image.new('RGB', (n * w, 2 * h * -(-len(rows) // n)), MAP)
    for k, (b, a) in enumerate(rows): [S.paste(im, (k % n * w, (k // n * 2 + j) * h), im) for j, im in enumerate((b, a))]
    S.save(os.path.join(OUTDIR, 'match_%s.png' % KIND))


def coat(im):
    """the owner's colour, here a plain blue, in place of the dye"""
    a = np.array(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; t = (abs(r - b) < 14) & (r > 1.5 * g + 20); L = r / 255; a[t, 0] = (36 * L + .5 * g)[t]; a[t, 1] = (84 * L + .5 * g)[t]; a[t, 2] = (196 * L + .3 * g)[t]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# what the two new movements are, tiles a second at which they are shown, and how many of the 8 old pictures went to a tile (PACE in js/sprites.js)
SPEED = dict(jalnaload=('walk', .36, '', 0, 10.5), camelgun=('walk', 1.2, 'pace', 2.2, 10.5), caravan=('walk', 1.0, 'trot', 1.7, 9.8), supplycart=('walk', 1.0, '', 0, 9.8), jinjicart=('walk', .9, 'light trot', 1.6, 9.8), stonethrower=('pushed', .8, '', 0, 4.5), packload=('walk', 1.0, 'trot', 1.5, 10.5), trader=('walk', 1.0, 'trot', 1.7, 9), hunter=('walk', 1.1, 'run', 2.1, 6.6))
def show(SECONDS=3.2, FPS=25, UP=2):
    from PIL import ImageDraw, ImageFont
    a, va, b, vb, old8 = SPEED.get(KIND, ('trot', 1.67, 'gallop', 3.35, 4.5)); M_ = sheets(KIND)[0]; ROWS = {g: (t, max(1, round(v * SECONDS * M_['pace'][g] / M_['anims'][g][1]))) for g, t, v in (('march', a, va), ('run', b, vb)) if t}
    m, I = sheets(KIND); font = lambda n: ImageFont.load_default(n); A = m['anims']; old_, per = A['walk'][1], 8 / old8
    def cell(anim, d, at, tiles_, w, h, x0, y0, up):
        """one picture of the film: tiles_ of ground have gone by, at: how far through the round"""
        sx, sy = {7: (90.51, 0), 3: (-90.51, 0), 0: (64, 32), 1: (0, 45.25), 2: (-64, 32), 4: (-64, -32), 5: (0, -45.25), 6: (64, -32)}[d]; im = Image.new('RGB', (w, h), MAP); D = ImageDraw.Draw(im); rng = np.random.default_rng(4); P = LOOP
        for gx, gy, tone, r in zip(rng.random(70) * P * 90.51, rng.random(70) * h, rng.random(70), rng.integers(1, 4, 70)):      # tufts and pebbles
            x, y = (gx - tiles_ * sx) % (P * 90.51) - 20, (gy - tiles_ * sy) % h; D.rectangle((x, y, x + 2 * r, y + r), fill=(92, 110, 56) if tone < .6 else (150, 148, 112))
        s, n = A[anim]; g, ax, ay = game(m, I, d, s + int(at * n + 1e-6) % n); g = coat(g); im.paste(g, (x0 - ax, y0 - ay), g); return im.resize((w * up, h * up), 0)
    global LOOP; W, H = (330, 214) if KIND != 'stonethrower' else (330, 300); names = ('OLD (one walk for every speed)', 'NEW'); LOOP = 6.
    def board(make, up, head, rows):
        S = Image.new('RGB', (2 * W * up + 6, len(rows) * (H * up + 6) + head), (24, 26, 20)); D = ImageDraw.Draw(S)
        for c in (0, 1): D.text((c * (W * up + 6) + 8, 6), names[c], fill=(240, 232, 200), font=font(head - 14))
        for r, row in enumerate(rows):
            for c in (0, 1): S.paste(make(row, c), (c * (W * up + 6), head + r * (H * up + 6))); D.text((c * (W * up + 6) + 8, head + r * (H * up + 6) + 4), row[1], fill=(240, 240, 220), font=font(head - 18))
        return S
    still = lambda row, c: cell(('walk', row[0])[c], row[2], .0 + row[3], 0, W, H, *row[4], 3)
    board(still, 3, 44, [(g, '%s, %s' % (ROWS[g][0], where), d, at, xy) for d, where, xy in ((7, 'to the right', (160, H - 30)), (0, 'towards us', (150, H - 68))) for g, at in (('march', 0.), ('run', .26)) if g in ROWS]).save(os.path.join(OUTDIR, KIND + '.png'))
    W, H = (272, 164) if KIND != 'stonethrower' else (330, 300); film = []; n = round(SECONDS * FPS)
    for i in range(n):
        u = i / n
        def make(row, c):
            g, _, d, rounds = row; way = rounds * A[g][1] / m['pace'][g]; global LOOP; LOOP = way; return cell(('walk', g)[c], d, u * (rounds if c else round(way / per)), u * way, W, H, 130, H - 26, UP)
        film.append(board(make, UP, 34, [(g, '%s, %.1f tiles a second' % (t, k * A[g][1] / m['pace'][g] / SECONDS), 7, k) for g, (t, k) in ROWS.items()]))
    pal = film[7].quantize(64, dither=0); film = [f.quantize(palette=pal, dither=0) for f in film]; p = os.path.join(OUTDIR, KIND + '.gif'); film[0].save(p, save_all=True, append_images=film[1:], duration=1000 // FPS, loop=0, optimize=False); import subprocess; q = p + '.small.gif'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-filter_complex', 'split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', q], check=True); os.replace(q, p); print(p, film[0].size, n, 'pictures', os.path.getsize(p) // 1024, 'KB')


{'match': match, 'show': show}[JOB]()
