# Pictures and shapes of the ground: hill shading, streams, ridges, a frame with km and north.
import math, heapq
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, uniform_filter

def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        try: return ImageFont.truetype(p, n)
        except OSError: pass
    return ImageFont.load_default(n)

RAMP = [(0, (118, 146, 92)), (.12, (150, 168, 104)), (.3, (196, 190, 130)), (.5, (196, 164, 108)), (.7, (166, 126, 86)), (.88, (140, 108, 88)), (1, (226, 220, 212))]
def tint(Z, lo=None, hi=None):
    lo = np.percentile(Z, 1) if lo is None else lo; hi = np.percentile(Z, 99.5) if hi is None else hi
    t = np.clip((Z - lo) / max(hi - lo, 1), 0, 1); k = [a for a, _ in RAMP]
    return np.stack([np.interp(t, k, [c[n] for _, c in RAMP]) for n in range(3)], -1)
def shade(Z, step, times=2.2):
    gy, gx = np.gradient(Z * times / step); n = np.sqrt(gx * gx + gy * gy + 1)
    return np.clip((gx * 0.55 + gy * 0.55 + 0.63) / n / 0.63, 0.25, 1.6) # light from the upper left

def flow(Z):
    """Water runs down: how many cells drain through each one (hollows are filled first), and to which cell each one drains."""
    h, w = Z.shape; to = np.full(h * w, -1, int); order = []; seen = np.zeros((h, w), bool); q = []
    for y in range(h):
        for x in (range(w) if y in (0, h - 1) else (0, w - 1)): seen[y, x] = True; heapq.heappush(q, (Z[y, x], y, x))
    while q:
        z, y, x = heapq.heappop(q); order.append(y * w + x)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                a, b = y + dy, x + dx
                if 0 <= a < h and 0 <= b < w and not seen[a, b]:
                    seen[a, b] = True; to[a * w + b] = y * w + x; heapq.heappush(q, (max(Z[a, b], z + 1e-4), a, b))
    acc = np.ones(h * w)
    for k in reversed(order):
        if to[k] >= 0: acc[to[k]] += acc[k]
    return acc.reshape(h, w), to

def streams_of(Z, step, km2):
    """The catchment in square km where it is larger than km2, else 0. Worked out on a coarser grid."""
    q = max(1, int(round(max(Z.shape) / 420))); C = gaussian_filter(Z, q * 0.7)[::q, ::q]; a = flow(C)[0] * (step * q / 1000) ** 2
    a[a < km2] = 0; return np.kron(a, np.ones((q, q)))[:Z.shape[0], :Z.shape[1]]

def lie(Z, step, metres):
    """Above 0: higher than the ground around (ridge), below 0: lower (valley floor)."""
    return Z - uniform_filter(Z, max(3, int(metres / step) | 1))

def relief_picture(Z, step, water=None):
    a = tint(Z) * shade(Z, step)[..., None]
    if water is not None: a[water > 0] = (52, 104, 170)
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

def arrow(d, x, y, north, size=34):
    a = math.radians(north); s, c = math.sin(a), math.cos(a); p = lambda u, v: (x + u * c + v * s, y + u * s - v * c)
    d.polygon([p(0, size), p(-size * .38, -size * .6), p(0, -size * .25), p(size * .38, -size * .6)], fill='#111', outline='#fff'); d.text(p(0, size + 14), 'N', fill='#111', font=font(20), anchor='mm', stroke_width=3, stroke_fill='#fff')

def nice(v):
    k = 10 ** math.floor(math.log10(v)); return next(m * k for m in (1, 2, 5, 10) if m * k >= v * 0.999)

def frame_km(im, plan, hu, hv, pad=70):
    w, h = im.size; out = Image.new('RGB', (w + pad + 14, h + 64), '#f4efe2'); out.paste(im, (pad, 14)); d = ImageDraw.Draw(out, 'RGBA'); f = font(12); step = nice(hu / 5)
    X, Y = lambda u: pad + (u + hu) / (2 * hu) * w, lambda v: 14 + (v + hv) / (2 * hv) * h
    for n in range(int(-hu // step), int(hu // step) + 2):
        u = n * step
        if abs(u) <= hu: d.line([X(u), 14, X(u), 14 + h], fill=(20, 20, 20, 130 if n == 0 else 60)); d.text((X(u), h + 20), f'{u:g} km\n{plan.ll(u, 0)[1]:.4f}E', fill='#222', font=f, anchor='ma', align='center')
    for n in range(int(-hv // step), int(hv // step) + 2):
        v = n * step
        if abs(v) <= hv: d.line([pad, Y(v), pad + w, Y(v)], fill=(20, 20, 20, 130 if n == 0 else 60)); d.text((pad - 4, Y(v)), f'{v:g} km\n{plan.ll(0, v)[0]:.4f}N', fill='#222', font=f, anchor='rm', align='right')
    arrow(d, pad + w - 46, 74, math.degrees(plan.a)); return out
