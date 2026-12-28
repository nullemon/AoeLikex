#!/usr/bin/env python3
"""Puts the start screen together from the pictures of tools/blender/pavilion.py for js/startview.js:   python3 tools/pack_start.py <folder with the pictures> [<out, default assets/start>]

What moves (river, boat, lamps) covers a small part of the picture. So the page gets one still picture and one short film that holds only the moving parts, side by side, each already
laid over what stands behind it and under what stands before it. One film means one clock: boat and water can never drift apart. Written for the wide and for the upright screen:
  <view>.webp        the whole picture, still                     <view>_small.webp   the same for small screens
  <view>.webm .mp4   the moving parts, a round of 80 seconds      <view>_sky.webp     where birds can be seen (white), from the alpha of the pavilion
  start.json         where each part belongs
Wanted in the folder: far, near (or their tiles, see tools/render/stitch.py), river-NNNN, lamps-NNNN, diya-NNNN, glide-NNNN with glide.json, and, if the army marches, march-NNNN; for the upright view each name ends in _tall. A view whose pictures are not
complete is left out and said so. The boxes are those of the render list; Blender cuts them off to whole pixels.
"""
import sys, os, json, glob, subprocess
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'assets', 'start'); FPS = 24
BOX = {'': dict(river=(.13, .52, .28, .58), lamps=(.752, .85, .64, .75), diya=(.285, .36, .18, .32), march=(.285, .86, .30, .515)), '_tall': dict(river=(.13, .66, .485, .565), lamps=(.665, .87, .74, .85), diya=(.04, .155, .235, .34), march=(.13, .89, .46, .59))}
SIZE = {'': (1920, 1080), '_tall': (1080, 1920)}; NAME = {'': 'wide', '_tall': 'tall'}; GAP = 8      # GAP: room between the parts in the film, so that no colour runs over
pix = lambda im: np.asarray(im).astype(np.float32)


def files(n): return sorted(glob.glob(os.path.join(D, n + '-[0-9][0-9][0-9][0-9].png')))


def place(b, W, H):
    """x, y, width, height in pixels from the top left of what BOX=x0,x1,y0,y1 (from below) renders."""
    x0, x1, y0, y1 = int(b[0] * W + 1e-6), int(b[1] * W + 1e-6), int(b[2] * H + 1e-6), int(b[3] * H + 1e-6); return x0, H - y1, x1 - x0, y1 - y0


def over(under, top, k=None):
    a = top[..., 3:] / 255 if k is None else k; return under * (1 - a) + top[..., :3] * a


def soft(h, w, n=9):
    """1 inside, 0 at the edge: a window laid on with this has no border."""
    r = lambda m: np.clip(np.minimum(np.arange(m) + .5, m - np.arange(m) - .5) / n, 0, 1); q = np.minimum(r(h)[:, None], r(w)[None]); return (q * q * (3 - 2 * q))[..., None].astype(np.float32)


def fits(g, F, x, y):
    """Blender cuts a window off to whole pixels, now and then one further than glide.json says; then the houses behind the boat would jump. So: the place, at most one pixel away, where the window fits the still picture best."""
    h, w = g.shape[:2]; e = {}
    for a, b in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        q = F[y + b:y + b + h, x + a:x + a + w]
        if q.shape == g.shape: e[x + a, y + b] = float(np.minimum(np.abs(q - g), 12).mean())
    return min(e, key=e.get) if e else (x, y)


def view(t):
    W, H = SIZE[t]; far, near = (os.path.join(D, n + t + '.png') for n in ('far', 'near')); n = NAME[t]
    gone = [os.path.basename(f) for f in (far, near) if not os.path.exists(f)]; river = files('river' + t); rounds = {k: files(k + t) for k in ('lamps', 'diya')}; boat = files('glide' + t); army = {int(f[-8:-4]): f for f in files('march' + t)}
    if gone or not river: print(n, 'left out, missing:', *(gone or ['river' + t])); return None
    F, N = Image.open(far).convert('RGB'), Image.open(near).convert('RGBA'); still = Image.fromarray(np.clip(over(pix(F), pix(N)) + .5, 0, 255).astype(np.uint8))
    if army:                                               # the still picture shows the first moment of the march, or the army would jump when the film begins
        X, Y, w, h = place(BOX[t]['march'], *still.size); g = pix(Image.open(army.get(0) or army[min(army)]).convert('RGB').resize((w, h), Image.LANCZOS)); e = soft(h, w, 12); q = pix(F); q[Y:Y + h, X:X + w] = q[Y:Y + h, X:X + w] * (1 - e) + g * e; F = Image.fromarray(np.clip(q + .5, 0, 255).astype(np.uint8)); still = Image.fromarray(np.clip(over(pix(F), pix(N)) + .5, 0, 255).astype(np.uint8))
    still.save(os.path.join(OUT, n + '.webp'), quality=86, method=6); s = still.resize((still.width // 2, still.height // 2), Image.LANCZOS); s.save(os.path.join(OUT, n + '_small.webp'), quality=84, method=6)
    a = N.getchannel('A').resize((W // 2, H // 2), Image.LANCZOS); m = Image.new('RGBA', a.size, (255, 255, 255, 0)); m.putalpha(a.point(lambda v: 255 - v)); m.save(os.path.join(OUT, n + '_sky.webp'), quality=60, alpha_quality=80, method=6)
    F, N = pix(F.resize((W, H), Image.LANCZOS)), pix(N.resize((W, H), Image.LANCZOS)); rx, ry, rw, rh = place(BOX[t]['river'], W, H); x0, y0, x1, y1 = rx, ry, rx + rw, ry + rh; at = pw = None
    if boat:
        g = json.load(open(os.path.join(D, 'glide%s.json' % t))); at, (pw, ph) = g['at'], g['size']; assert tuple(g['picture']) == (W, H) and g['fps'] == FPS, g['picture']; boat = {int(f[-8:-4]): f for f in boat}; seen = [at[k] for k in boat]
        x0, y0, x1, y1 = min(x0, min(p[0] for p in seen)), min(y0, min(p[1] for p in seen)), max(x1, max(p[0] for p in seen) + pw), max(y1, max(p[1] for p in seen) + ph)
        holes = [k for k in range(len(at)) if 0 <= at[k][0] <= W - pw and k not in boat]; holes and print(n, 'boat: missing', len(holes), 'from', holes[0], 'to', holes[-1])
    if army:
        X, Y, w, h = place(BOX[t]['march'], W, H); x0, y0, x1, y1 = min(x0, X), min(y0, Y), max(x1, X + w), max(y1, Y + h); at and len(army) < len(at) and print(n, 'army: only', len(army), 'of', len(at), 'pictures; the others stand in for the rest')
    x0, y0 = max(0, x0) // 2 * 2, max(0, y0) // 2 * 2; x1, y1 = min(W, x1 + x1 % 2), min(H, y1 + y1 % 2); parts = [('river', x0, y0, x1 - x0, y1 - y0)]; u, v = 0, y1 - y0 + GAP; put = [(0, 0)]; fw = x1 - x0; fh = y1 - y0
    for k in ('lamps', 'diya'):
        if rounds[k]: p = place(BOX[t][k], W, H); parts.append((k, *p)); put.append((u, v)); u += p[2] + p[2] % 2 + GAP; fw = max(fw, u); fh = max(fh, v + p[3])
    fw += fw % 2; fh += fh % 2; count = len(at) if at else len(river); assert count % len(river) == 0, (count, len(river)); [print(n, k, 'has', len(q), 'of', len(river)) for k, q in rounds.items() if len(q) != len(river)]
    x, y, w, h = parts[0][1:]; near_ = N[y:y + h, x:x + w]; base = F[y:y + h, x:x + w]; edge = soft(rh, rw); film = [f for k in ('webm', 'mp4') for f in [os.path.join(OUT, n + '.' + k)]]
    raw = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (fw, fh), '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    # Usual settings save on quiet water: it stands for some pictures, then jumps. These keep the small ripples going evenly; the mp4 does it best, so the page asks for it first. Only one key picture (-g): each further one makes the still houses twitch.
    pipe = [subprocess.Popen(raw + q + [f], stdin=subprocess.PIPE) for q, f in ((['-c:v', 'libvpx-vp9', '-crf', '18', '-b:v', '0', '-lag-in-frames', '0', '-row-mt', '1', '-cpu-used', '2', '-g', '9999'], film[0]), (['-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-bf', '0', '-x264-params', 'mbtree=0:deadzone-inter=6:deadzone-intra=6:ipratio=1.1', '-g', '9999', '-movflags', '+faststart'], film[1]))]
    keep = [pix(Image.open(f).convert('RGB')) for f in river]; small = {}
    for k in ('lamps', 'diya'):
        if rounds[k]: _, a, b, c, d = next(p for p in parts if p[0] == k); small[k] = [over(F[b:b + d, a:a + c], pix(Image.open(f).convert('RGBA'))) for f in rounds[k]]
    moved = 0
    ONLY = [int(v) for v in os.environ.get('ONLY', '0-%d' % (count - 1)).split('-')]; count = ONLY[1] - ONLY[0] + 1      # ONLY=1248-1439: a film of these pictures alone, to show
    for k in range(ONLY[0], ONLY[1] + 1):
        q = base.copy(); r = keep[k % len(river)]; yy, xx = ry - y, rx - x; q[yy:yy + rh, xx:xx + rw] = q[yy:yy + rh, xx:xx + rw] * (1 - edge) + r * edge
        if at and k in boat:
            g = pix(Image.open(boat[k]).convert('RGB')); e = soft(*g.shape[:2]); a, b = fits(g, F, *at[k]); moved += (a, b) != tuple(at[k]); a -= x; b -= y; q[b:b + g.shape[0], a:a + g.shape[1]] = q[b:b + g.shape[0], a:a + g.shape[1]] * (1 - e) + g * e
        if army: g = pix(Image.open(army.get(k) or army.get(k % 1920) or army[min(army, key=lambda m: abs(m - k))]).convert('RGB')); e = soft(*g.shape[:2]); a, b = X - x, Y - y; q[b:b + g.shape[0], a:a + g.shape[1]] = q[b:b + g.shape[0], a:a + g.shape[1]] * (1 - e) + g * e
        out = np.zeros((fh, fw, 3), np.float32); out[:h, :w] = over(q, near_)
        for (name, _, _, c, d), (a, b) in zip(parts[1:], put[1:]): out[b:b + d, a:a + c] = small[name][k % len(small[name])]
        z = np.clip(out + .5, 0, 255).astype(np.uint8).tobytes(); [p.stdin.write(z) for p in pipe]
    for p in pipe:
        p.stdin.close()
        if p.wait(): sys.exit('ffmpeg failed')
    moved and print(n, 'boat:', moved, 'windows laid one pixel aside')
    print(n, 'film %dx%d' % (fw, fh), count / FPS, 's', *('%s %d kB' % (os.path.basename(f), os.path.getsize(f) // 1024) for f in sorted(glob.glob(os.path.join(OUT, n + '*')))))
    return dict(size=[still.width, still.height], film=[fw, fh], seconds=count / FPS, parts=[dict(name=p[0], cut=[*q, p[3], p[4]], at=[round(p[1] / W, 5), round(p[2] / H, 5), round(p[3] / W, 5), round(p[4] / H, 5)]) for p, q in zip(parts, put)])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); subprocess.run([sys.executable, os.path.join(HERE, 'tools', 'render', 'stitch.py'), D], check=True); f = os.path.join(OUT, 'start.json'); got = {NAME[t]: q for t in BOX for q in [view(t)] if q}; json.dump(got, open(f, 'w'), separators=(',', ':')); print('start.json', *got)
