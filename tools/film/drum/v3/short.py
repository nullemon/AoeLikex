"""The small cuts of version 3: 30 seconds, 15 seconds, and 30 seconds upright (9:16).   python short.py <work folder> 30|15|30v <out.mp4> <sound.wav>     or: <work folder> look:30v <jpg> picture ...
Every cut is hard and stands on a beat (12 pictures). Never two flags one after the other: names and the last stroke of the drum stand between them. The pictures come from clean.mp4 (picture.py) or from the scene itself; nothing is drawn new. Upright: the crop is chosen for each shot."""
import sys, cv2, numpy as np; from plan import *
import gold as GO, letters as LE, subprocess
# (first picture, last, source, its first picture, middle of the upright crop: 0..1 at the start, and at the end)
C30 = [(0, 72, 'clean', 108, .60, .60), (72, 144, 'clean', 318, .5, .5), (144, 192, 'E', 18, .56, .59), (192, 228, 'clean', 660, .60, .60), (228, 300, 'clean', 752, .70, .70), (300, 324, 'clean', 828, .58, .58), (324, 348, 'clean', 864, .60, .60), (348, 360, 'clean', 894, .60, .60), (360, 372, 'clean', 918, .60, .60),
 (372, 396, 'clean', 948, .30, .30), (396, 432, 'V', 0, .39, .39), (432, 468, 'L', 52, .5, .5), (468, 492, 'F', 12, .48, .44), (492, 528, 'clean', 1268, .5, .5), (528, 540, None, 0, .5, .5), (540, 564, 'Q', 0, .62, .62), (564, 624, 'T', 0, .38, .60), (624, 720, None, 0, .5, .5)]
C15 = [(0, 36, 'clean', 120, .4, .4), (36, 96, 'clean', 324, .5, .5), (96, 120, 'clean', 828, .5, .5), (120, 132, 'clean', 864, .5, .5), (132, 156, 'clean', 948, .5, .5), (156, 192, 'L', 52, .5, .5), (192, 276, 'T', 4, .5, .5), (276, 360, None, 0, .5, .5)]
# (first picture, last, lines, height of the capitals, place from above, moved to the right by pixels)
T30 = [(12, 66, ['TWO THOUSAND YEARS', 'OF HISTORY'], 78, .16, 160), (96, 144, ['KINGDOMS ROSE'], 128, .155, 0), (144, 192, ['EMPIRES WERE FORGED'], 92, .885, 0), (492, 540, ['16 LEGENDS', '69 BATTLES'], 130, .46, 0), (576, 624, ['NOW, HISTORY IS', 'YOURS TO COMMAND'], 100, .17, 0)]
T15 = [(42, 90, ['TWO THOUSAND YEARS', 'OF HISTORY'], 92, .17, 0), (216, 270, ['NOW, HISTORY IS', 'YOURS TO COMMAND'], 100, .17, 0)]
T30V = [(12, 66, ['TWO THOUSAND', 'YEARS', 'OF HISTORY'], 72, .47, 0), (96, 144, ['KINGDOMS', 'ROSE'], 104, .16, 0), (144, 192, ['EMPIRES', 'WERE FORGED'], 62, .066, 0), (492, 540, ['16 LEGENDS', '69 BATTLES'], 100, .46, 0), (576, 624, ['NOW, HISTORY', 'IS YOURS', 'TO COMMAND'], 78, .19, 0)]
PLAN = {'30': (C30, T30, 624, 720), '15': (C15, T15, 276, 360), '30v': (C30, T30V, 624, 720)}
def setup(kind):
    global W, H, UP
    UP = kind == '30v'; W, H = (1080, 1920) if UP else (1920, 1080)
    for m in (GO, LE): m.W, m.H = W, H
def narrow(l):      # upright: keep the letters out of the outer 12 % (the buttons of the phone apps) and out of the lowest 20 %
    if UP: a = l[..., 3] * (l[..., :3].max(-1) > .5); x = np.flatnonzero(a.max(0) > .5); y = np.flatnonzero(a.max(1) > .5); assert x[0] >= .12 * W and x[-1] <= .88 * W and y[-1] < .80 * H, ('letters outside', x[0] / W, x[-1] / W, y[-1] / H)
    return l
def gold(lines, **k):      # upright: smaller until the widest line fits
    while UP:
        try: return narrow(GO.gold(lines, **k))
        except (ValueError, AssertionError): lines = [(q, c - 2) for q, c in lines]; assert lines[0][1] > 40, lines
    return GO.gold(lines, **k)
def aside(l, dx):      # to the right, never over the edge
    if dx: assert np.flatnonzero((l[..., 3] * (l[..., :3].max(-1) > .5)).max(0) > .3)[-1] + dx < .96 * W; l = np.roll(l, dx, 1)
    return l
def logo2():      # the name as in the logo of the game, in two lines
    L = GO.Image.open(GO.LOGO).convert('RGBA'); w = int(W * .755); L = L.resize((w, round(L.height * w / L.width)), GO.Image.LANCZOS); N = GO.Image.new('RGBA', (W, H)); N.paste(L, ((W - w) // 2, round(H * .37 - L.height / 2))); n = np.asarray(N).astype('f4') / 255; return GO._dress(n[..., :3], n[..., 3], 2, 16, .8)
def title(t, n):      # n: pictures of the whole card
    ss = LE.ss; x = LE.once('ground', LE.ground) * (.35 + .65 * ss(t, 0, 26)); x = LE.dust(x.copy(), t + 20); z = 1.02 - .02 * (1 - np.exp(-t / 24.)); l = LE.push(LE.once('logo', lambda: narrow(logo2()) if UP else GO.logo(1560, .40, .8)), z); x = GO.over(x, l, ss(t, -3, 6))
    if UP: a = lambda: gold([('TWO MILLENNIA.', 58), ('YOUR COMMAND.', 58)], cy=.548, track=.08); b = lambda: gold([('A STRATEGY GAME', 50), ('BY KANG WAY GAMES', 50)], cy=.655, track=.08)
    else: a = lambda: GO.gold([('TWO MILLENNIA. YOUR COMMAND.', 59)], cy=.570, track=.10); b = lambda: GO.gold([('A STRATEGY GAME BY KANG WAY GAMES', 47)], cy=.70, track=.10)
    x = GO.over(x, LE.once('l1', a), ss(t, 6, 14)); x = GO.over(x, LE.once('l2', b), ss(t, 10, 18)); return np.round(x.astype('f4') * (1 - ss(t, n - 7, n - 1))).astype('u1')
def crop(x, c):      # 9:16 out of 16:9, a place between two pixels is allowed
    w = 1080 * 9 / 16; x0 = np.clip(c * 1920 - w / 2, 0, 1920 - w); k = w / W; return cv2.warpAffine(x, np.float32([[k, 0, x0 + k / 2 - .5], [0, k, k / 2 - .5]]), (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def source(work, n, p, k):
    if n is None: return (np.zeros((1080, 1920, 3), 'u1') for _ in range(k))
    f, s, _, fl = (work + '/clean.mp4', 0, 0, '') if n == 'clean' else SRC[n]; return read(f, s + p, k, fl)
def read(f, a, n, fl):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS,{fl}scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    for _ in range(n): b = p.stdout.read(1920 * 1080 * 3); assert len(b) == 1920 * 1080 * 3, (f, a, n); yield np.frombuffer(b, 'u1').reshape(1080, 1920, 3)
    p.stdout.close(); p.wait()
def frame(kind, t, x, c):
    _, texts, T0, end = PLAN[kind]; ss = LE.ss
    if t >= T0: return title(t - T0, end - T0)
    if UP: x = crop(x, c)
    if t < 8: x = np.round(x * ss(t, -2, 8)).astype('u1')
    for a, b, lines, cap, cy, dx in texts:
        if a <= t < b: x = GO.over(x, LE.push(LE.once(lines[0], lambda: aside(gold([(q, cap) for q in lines], cy=cy, lead=1.42), dx)), 1 + .00028 * (t - a)), ss(t, a - 1, a + 6) * (1 - ss(t, b - 7, b)))
    return x
def film(work, kind, only=None):
    for a, b, n, p, c0, c1 in PLAN[kind][0]:
        if only and not any(a <= t < b for t in only): continue
        for t, x in enumerate(source(work, n, p, b - a), a):
            if only is None or t in only: u = LE.ss(t, a, b - 1) if b - a > 1 else 0; yield t, frame(kind, t, x, c0 + (c1 - c0) * u)
if __name__ == '__main__':
    work, kind = sys.argv[1:3]
    if kind.startswith('look:'):
        kind = kind[5:]; setup(kind); r = [cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA)[:, :, ::-1] for _, x in film(work, kind, set(map(int, sys.argv[4:])))]; c = 5 if UP else 3; r += [r[0] * 0] * (-len(r) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(r[i:i + c]) for i in range(0, len(r), c)]), [1, 88]); sys.exit()
    setup(kind); out, wav = sys.argv[3:5]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', *LE.ENC, '-crf', os.environ.get('CRF', '23'), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for t, x in film(work, kind): p.stdin.write(x.tobytes())
    p.stdin.close(); p.wait(); print(t + 1, 'pictures')
