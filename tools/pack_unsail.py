"""Takes the three painted sails out of the wide picture of the start screen, now that real boats go there (tools/pack_boats.py). Nothing else is touched: the picture and the film stay the files they are.
Over them goes a small sheet, clear but for three spots of open water (wide_water.webp, "over" in start.json), and over that the same spots moving (wide_ripple.webp).
  python3 tools/pack_unsail.py <folder with the present wide.* and start.json> <far.png: the view without sails, 2560x1440> <folder with river-0000..0191.png, 1920 wide> <out>"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ND
OLD, FAR, RIVER, OUT = sys.argv[1:5]; RX, RY = 249, 454                 # where the river pictures lie in the picture at 1920
SPOTS = [((446, 759, 480, 862), (14, 8, 14, 16), -40), ((706, 789, 742, 887), (18, 6, 4, 4), -48), ((990, 846, 1026, 895), (12, 6, 14, 4), 0)]     # at 2560: left, top, right, bottom of a sail with its reflection; how far the water runs out on each side; and from how far aside in the same rows the water comes (0: it is open there)
plan = json.load(open(os.path.join(OLD, 'start.json'))); w = plan['wide']; W, H = w['size']; FW, FH = w['film']; cx, cy, cw, ch = w['parts'][0]['cut']; ax, ay = round(w['parts'][0]['at'][0] * 1920), round(w['parts'][0]['at'][1] * 1080)

def spot(box, run, s, x0, y0, h, wd):
    """How much of the new water shows, for a picture at scale s of 2560 whose corner is at x0, y0: 1 on the sail, gone where it has run out."""
    yy, xx = np.mgrid[0:h, 0:wd]; X, Y = (xx + x0 + .5) / s, (yy + y0 + .5) / s; l, t, r, b = box; d = np.hypot(np.maximum(np.maximum((l - X) / run[0], (X - r) / run[2]), 0), np.maximum(np.maximum((t - Y) / run[1], (Y - b) / run[3]), 0)); m = np.clip(1 - d, 0, 1); return (m * m * (3 - 2 * m))[..., None]

def tone(old, new, m, s):
    """What the new water lacks in light and colour beside the old, taken from a rim around the spot (without leaves and flags) and carried inwards."""
    rim = ND.binary_dilation(m[..., 0] > 0, iterations=max(3, round(9 * s))) & (m[..., 0] < .02) & (old[..., 1] < old[..., 0] - 3) & (new[..., 1] < new[..., 0] - 3) & (np.abs(old - new).max(-1) < 40); g = lambda a: ND.gaussian_filter(a, 7 * s); n = g(rim.astype(np.float64)) + 1e-9
    wide = lambda a: ND.gaussian_filter(a, 22 * s); n2 = wide(rim.astype(np.float64)) + 1e-12; f = np.clip(n / .05, 0, 1)
    return np.stack([f * g((old - new)[..., c] * rim) / n + (1 - f) * wide((old - new)[..., c] * rim) / n2 for c in range(3)], -1)

rgb = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(np.float64)
aside = lambda a, dx: np.roll(a, -round(dx), axis=1)
# the still sheet
A, B = rgb(os.path.join(OLD, 'wide.webp')), ND.gaussian_filter(rgb(FAR), (1., 1.6, 0)); x0, y0, x1, y1 = 436, 748, 1040, 908; out = np.zeros((y1 - y0, x1 - x0, 4))
for box, run, dx in SPOTS:
    m = spot(box, run, 1, 0, 0, H, W); q = aside(B, dx); q = q + tone(A, q, m, 1); k = m[y0:y1, x0:x1]; near = ND.binary_dilation(k[..., 0] > 0, iterations=10)[..., None]; out[..., :3] = np.where(near, q[y0:y1, x0:x1], out[..., :3]); out[..., 3:] = np.maximum(out[..., 3:], k * 255)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'wide_water.webp'), quality=92, method=6, exact=True)
# the same water moving: a row of small pictures, the three spots side by side; the page melts one into the next and cuts them once with the soft edge of the sheet above
s, FPS = .75, 12; rv = np.array([rgb(os.path.join(RIVER, 'river-%04d.png' % k)) for k in range(0, 192, 24 // FPS)], np.float32); n = len(rv)
F = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(OLD, 'wide.mp4'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, FH, FW, 3)
R = F[:, cy:cy + ch, cx:cx + cw].mean(0); N = np.repeat(R[None], n, 0).astype(np.float32); ox, oy = RX - ax, RY - ay; h, wd = rv.shape[1:3]; h = min(h, ch - oy); wd = min(wd, cw - ox); N[:, oy:oy + h, ox:ox + wd] = rv[:, :h, :wd]; N = ND.gaussian_filter(N, (0, .7, 1.1, 0)); mean = N.mean(0); cells = []; parts = []; u = 0
for box, run, dx in SPOTS:
    m = spot(box, run, s, ax, ay, ch, cw); l, r = (np.nonzero(m[..., 0].max(0))[0][[0, -1]] + (0, 1)); t, b = (np.nonzero(m[..., 0].max(1))[0][[0, -1]] + (0, 1)); l -= 8; r += 8; t -= 8; b += 8; e = round(dx * s); d = tone(R, aside(mean, dx * s), m, s)[t:b, l:r]
    cells.append(N[:, t:b, l + e:r + e] + d); parts.append({'cut': [u, 0, int(r - l), int(b - t)], 'at': [int(l + ax), int(t + ay)]}); u += int(r - l) + 2
cell = [u, max(c.shape[1] for c in cells)]; cols = 12; sheet = np.zeros((cell[1] * -(-n // cols), u * cols, 3))
for c, q in zip(cells, parts):
    for k in range(n): x, y = k % cols * u + q['cut'][0], k // cols * cell[1]; sheet[y:y + c.shape[1], x:x + c.shape[2]] = c[k]
Image.fromarray(sheet.round().clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, 'wide_ripple.webp'), quality=88, method=6)
w['over'] = {'file': 'wide_water.webp', 'at': [x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H], 'moves': {'file': 'wide_ripple.webp', 'cell': cell, 'cols': cols, 'n': n, 'fps': FPS, 'parts': parts, 'picture': [1920, 1080]}}
w['parts'][0]['ends'] = [round(500 / cw, 4), round(554 / cw, 4)]      # the film's picture of the river ends at column 557 with a hard line through the town; nothing moves beyond
json.dump(plan, open(os.path.join(OUT, 'start.json'), 'w'), separators=(',', ':')); print(w['over']); [print(f, os.path.getsize(os.path.join(OUT, f)), 'bytes') for f in ('wide_water.webp', 'wide_ripple.webp')]
