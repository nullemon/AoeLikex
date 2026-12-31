"""docs/moments/sound-before-after.mp4: every important sound before and after, one after the other, played through the game's own desk (replay.cjs).
    python3 sheet.py battle.json work.json out.mp4     needs the game on http://localhost:8123, node with playwright, numpy, scipy, pillow, ffmpeg. The two lists hold what a real battle and real work asked for."""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..'); SR = 44100; war, work = json.load(open(sys.argv[1]))['E'], json.load(open(sys.argv[2]))['E']; C = [0, 0, 1]
one = lambda n, gap, k: [[i * gap, n, C, 1, i] for i in range(k)]
def cut(E, a, s): return [[e[0] - a, *e[1:]] for e in E if a <= e[0] < a + s]
bows = lambda: [[r * 1.7 + .02 * i, 'shoot', [(i - 4) * .06, 0, 1], 1] for r in range(2) for i in range(9)]
steps = [[.1 + .62 * i, 'tread', C, 1, i % 5] for i in range(6)]; ride = [[.05 + 1.5 * i, 'gallop', C, 1, i] for i in range(3)]; walk = [[.05 + 1.7 * i, 'march', C, 1, i] for i in range(2)]
far = [[0, 'cannon', C, 1, 0], [3.2, 'cannon', [.95, .3, 1], 1, 1], [6.4, 'cannon', [1.7, .6, .8], 1, 2]]
I = [  # title, what is new about it, before, seconds, after, seconds
 ('Sword on sword', 'body under the steel, six takes', one('sword', .95, 3), 3, one('sword', .95, 6), 5.9), ('Spear', 'the shaft is heard', one('spear', .7, 3), 2.3, one('spear', .7, 5), 3.7), ('Shield', 'a heavy board', one('shield', .8, 3), 2.6, one('shield', .8, 5), 4.2),
 ('Blade cuts', 'dull and heavy', one('cut', .75, 3), 2.4, one('cut', .75, 5), 3.9), ('Stab', '', one('stab', .75, 3), 2.4, one('stab', .75, 5), 3.9), ('Bow', '', one('shoot', .75, 3), 2.4, one('shoot', .75, 6), 4.7), ('A row of bows together', 'one volley and its flight', bows(), 3.4, bows(), 3.6),
 ('Arrow strikes a man', '', one('arrowhit', .6, 3), 2, one('arrowhit', .6, 5), 3.2), ('Arrow in a shield', '', one('arrowshield', .7, 3), 2.3, one('arrowshield', .7, 5), 3.7), ('Matchlock', 'crack, push, echo', one('matchlock', 1.6, 2), 3.2, one('matchlock', 1.6, 4), 6.4), ('Great gun', 'it goes through the ground', one('cannon', 2.6, 2), 5.4, one('cannon', 2.6, 3), 8.4),
 ('Great gun, near and far', 'far: duller, softer, later', far, 9.2, far, 9.6), ('Ball strikes a wall', 'stones roll after it', one('ballstone', 1.9, 2), 3.8, one('ballstone', 1.9, 3), 6), ('Ram on a gate', '', one('ram', 1.2, 3), 3.6, one('ram', 1.2, 4), 5), ('A house falls', 'beams, weight, rubble', one('collapse', 3.2, 1), 3.2, one('collapse', 4.4, 2), 9),
 ('A tree falls', '', one('treefall', 3.4, 1), 3.4, one('treefall', 3.8, 1), 3.9), ('An elephant falls', '', one('elephantfall', 2.6, 1), 2.6, one('elephantfall', 3., 2), 6), ('An elephant walks', 'was silent', None, 1.2, steps, 4.6), ('Horses run', 'were silent but at the charge', None, 1.2, ride, 5), ('Many men walk', 'were silent', None, 1.2, walk, 4),
 ('Axe in wood', 'six takes', one('chop', .8, 3), 2.5, one('chop', .8, 6), 4.9), ('Pick on stone', '', one('pick', .85, 3), 2.6, one('pick', .85, 6), 5.2), ('Hammer', '', one('hammer', .65, 3), 2.1, one('hammer', .65, 5), 3.4), ('Hoe', '', one('hoe', .8, 3), 2.5, one('hoe', .8, 5), 4.1), ('Wood, stone, food, iron brought home', 'was silent', None, 1.2, [[i * 1.05, n, C, 1, 0] for i, n in enumerate(('bringwood', 'bringstone', 'bringfood', 'bringiron'))], 4.4),
 ('A gate opens', 'bolt, hinge, heavy wood', one('gate_open', 1.7, 1), 1.7, one('gate_open', 1.8, 2), 3.7), ('A gate closes', 'it falls shut', one('gate_close', 1.7, 1), 1.7, one('gate_close', 1.9, 2), 3.9), ('Coins', '', one('coins', 1.1, 2), 2.2, one('coins', 1.1, 3), 3.4), ('A soldier is ready', 'a spear on the ground, a small drum', one('trained', 1.5, 1), 1.5, one('trained', 1.6, 2), 3.3), ('A tent falls', '', one('clothfall', 1.8, 1), 1.8, one('clothfall', 2., 2), 4.2), ('Ten great guns together', 'the first in full, the others step back', [[.03 * i, 'cannon', [(i - 5) * .15, 0, 1], 1] for i in range(10)], 4.5, [[.03 * i, 'cannon', [(i - 5) * .15, 0, 1], 1] for i in range(10)], 4.8),
 ('A house is placed', '', one('place', .9, 2), 1.8, one('place', .9, 3), 2.8), ('A house is finished', 'the beam sits, and the strings are glad', one('built', 2.1, 1), 2.1, one('built', 2.3, 3), 7), ('A new age: drums under the tune', 'only the tune before', None, 1.2, [[0, 'ageup', None, 1, 0]], 4.9), ('A hero is wounded', 'a dull click before', [[0, 'error', None, 1]], 1, [[0, 'wounded', None, 1, 0]], 2.8), ('The battle is won', 'only the tune before', None, 1.2, [[0, 'triumph', None, 1, 0]], 4.8),
 ('First minutes: people at work', 'the same twelve seconds', cut(work, 3, 12), 12, cut(work, 3, 12), 12), ('Battle of 150 men', 'the same twenty seconds', cut(war, 3, 20), 20, cut(war, 3, 20), 20)]
t, E, seg = 3.5, {'old': [], 'new': []}, []
for title, note, a, na, b, nb in I:
    s = [title, note, t + .6]
    for k, L, n in (('old', a, na), ('new', b, nb)): t += .6; E[k] += [[round(t + e[0], 4), *e[1:]] for e in L or []]; s += [t, t + n + .25, L is not None]; t += n + .25
    t += .35; seg.append(s)
secs = t + 1.5; tmp = tempfile.mkdtemp(); X = {}
for k in E: json.dump(dict(secs=secs, E=sorted(E[k], key=lambda e: e[0])), open(f'{tmp}/{k}.json', 'w')); subprocess.run(['node', HERE + '/replay.cjs', f'{tmp}/{k}.json', f'{tmp}/{k}.f32', k], check=True); X[k] = np.fromfile(f'{tmp}/{k}.f32', '<f4').reshape(-1, 2)
y = np.zeros_like(X['old'])
for q in seg:  # every pair is turned up by one and the same step, so that the quiet ones can be judged too
    a, b = [slice(int(q[i] * SR), int(q[i + 1] * SR)) for i in (3, 6)]; m = max(np.abs(X['old'][a]).max(), np.abs(X['new'][b]).max(), 1e-4); g = min(10 ** (16 / 20), .72 / m); q.append(20 * np.log10(g))
    for k, i in (('old', a), ('new', b)): z = X[k][i] * g; n = 1500; z[-n:] *= np.linspace(1, 0, n)[:, None]; y[i] = z
y.astype('<f4').tofile(f'{tmp}/y.f32'); W, H, FPS = 1280, 720, 12
F = lambda s, b=False: ImageFont.truetype(next(p for p in ([os.environ.get('SHEET_FONT', '')] + ['/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf' % ('-Bold' if b else ''), '/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf' % ('Bold' if b else 'Regular'), '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else '')]) if p and os.path.exists(p)), s)
big, mid, low = F(58, 1), F(34, 1), F(26); RED, GOLD, INK, DIM = (176, 86, 62), (226, 172, 74), (240, 228, 206), (150, 136, 116); BOX = {'old': (70, 300, 610, 560), 'new': (670, 300, 1210, 560)}
def still(q, no):
    im = Image.new('RGB', (W, H), (27, 21, 17)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 8), fill=GOLD); d.text((70, 60), q[0], font=big if d.textlength(q[0], font=big) < 1130 else mid, fill=INK); d.text((70, 146), q[1], font=low, fill=GOLD); d.text((1210, 640), f'{no} of {len(seg)}', font=low, fill=DIM, anchor='ra'); d.text((70, 640), 'Legends of India: the sounds, before and after', font=low, fill=DIM)
    for k, i, word, col in (('old', 3, 'BEFORE', RED), ('new', 6, 'AFTER', GOLD)):
        x0, y0, x1, y1 = BOX[k]; d.text((x0, y0 - 58), word, font=mid, fill=col); d.rectangle((x0, y0, x1, y1), fill=(38, 30, 24)); m = (y0 + y1) / 2
        if not q[i + 2]: d.text(((x0 + x1) / 2, m), 'nothing was heard', font=low, fill=DIM, anchor='mm'); continue
        z = np.abs(y[int(q[i] * SR):int(q[i + 1] * SR)]).max(1); n = x1 - x0; z = np.array([v.max() for v in np.array_split(z, n)]) ** .6
        for j, v in enumerate(z): d.line((x0 + j, m - v * 125, x0 + j, m + v * 125), fill=col)
    return im
title = Image.new('RGB', (W, H), (27, 21, 17)); d = ImageDraw.Draw(title); d.rectangle((0, 0, W, 8), fill=GOLD); d.text((640, 290), 'The sounds of the game', font=big, fill=INK, anchor='mm'); d.text((640, 380), 'before and after, each pair at the same volume', font=low, fill=GOLD, anchor='mm')
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{tmp}/y.f32', '-c:v', 'libx264', '-crf', '24', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
S = [still(q, n + 1) for n, q in enumerate(seg)]; now = -1
for f in range(int(secs * FPS)):
    t = f / FPS
    while now + 1 < len(seg) and t >= seg[now + 1][2] - .6: now += 1
    im = title if now < 0 else S[now]
    if now >= 0:
        for k, i in (('old', 3), ('new', 6)):
            q = seg[now]
            if q[i] <= t < q[i + 1]: im = im.copy(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = BOX[k]; d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), outline=INK, width=4); x = x0 + (x1 - x0) * (t - q[i]) / (q[i + 1] - q[i]); d.line((x, y0, x, y1), fill=INK, width=3)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); os.makedirs('/tmp/sheet', exist_ok=True); S[0].save('/tmp/sheet/a.png'); S[17].save('/tmp/sheet/b.png'); S[-1].save('/tmp/sheet/c.png'); print('seconds', round(secs), 'steps', [round(q[-1]) for q in seg])
