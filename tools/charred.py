"""assets/sprites/charred.png: four burnt holes in a row, laid on roof or wall under every fire: black in the middle, frayed at the rim, with
glowing pixels where the fire eats on. The second row is the near edge of the same holes: it is drawn over the foot of the flames, so that
they come out of the hole instead of standing on it. 2 pixels per map pixel, no soft edges."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
W, H, r = 92, 52, np.random.default_rng(5); out = np.zeros((H * 2, W * 4, 4), np.uint8)
for k in range(4):
    n = sum(nd.zoom(r.random((H // s + 3, W // s + 3)), s, order=3)[:H, :W] * a for s, a in ((16, .5), (7, .3), (3, .2))); y, x = np.mgrid[:H, :W]
    d = np.hypot((x - W / 2) / (W * .47), (y - H * .5) / (H * .47)) + (n - .5) * .85; g = r.random((H, W)); a = out[:H, k * W:(k + 1) * W]; b = out[H:, k * W:(k + 1) * W]
    on = (d < .78) | ((d < 1.02) & (g < (1.02 - d) / .24)); shade = np.clip(10 + 26 * n + 20 * (g > .82), 0, 70)
    a[on] = np.stack([shade * 1.0, shade * .72, shade * .55, np.where(d < .66, 235, 150)], -1)[on].astype(np.uint8)
    hole = d < .50; rim = nd.binary_dilation(hole, iterations=2) & ~hole; glow = (rim & (g < .6)) | ((d < .75) & ~hole & (g < .035)); hot = glow & (r.random((H, W)) < .4)
    a[glow] = (206, 66, 14, 255); a[hot] = (255, 164, 48, 255)
    near = on & ~hole & (y > H * .5 + 2 + 3 * (n - .5) * 4) & (np.abs(x - W / 2) < W * .40); b[near] = a[near]; b[near, 3] = 255 * (d[near] < .84)
Image.fromarray(out).save('assets/sprites/charred.png', optimize=True); print(out.shape)
