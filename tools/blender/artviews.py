"""Cuts the separate views out of a unit turnaround sheet (art/source/Units)."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def foreground(rgb, tol=26):
    a = rgb.astype(np.int16)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(edge, axis=0)
    near = np.abs(a - bg).max(axis=2) < tol
    lab, _ = ndi.label(near)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    fg = ~np.isin(lab, border[border > 0])
    fg = ndi.binary_opening(fg, iterations=2)
    lab, n = ndi.label(fg)
    if n:
        sizes = ndi.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, [k + 1 for k, s in enumerate(sizes) if s > 400])
    holes = ndi.binary_fill_holes(fg) & ~fg  # close small gaps in the art, keep real openings (bow and string, spear and leg)
    lab, n = ndi.label(holes)
    if n:
        sizes = ndi.sum(holes, lab, range(1, n + 1))
        fg |= np.isin(lab, [k + 1 for k, s in enumerate(sizes) if s < 1200])
    # enclosed backdrop that is slightly shaded (between a spear and the body, inside a bow) is not part of the figure
    shade = (np.abs(a - bg).max(axis=2) < 50) & (a.max(axis=2) - a.min(axis=2) < 22) & fg
    lab, n = ndi.label(shade)
    if n:
        sizes = ndi.sum(shade, lab, range(1, n + 1))
        fg &= ~np.isin(lab, [k + 1 for k, s in enumerate(sizes) if s > 1500])
    return fg


def views(path, boxes=None):
    """Returns [(rgb crop, mask crop)] left to right, top row first. boxes: optional fractions (x0, y0, x1, y1)."""
    rgb = np.array(Image.open(path).convert('RGB'))
    H, W = rgb.shape[:2]
    if boxes is None:
        cols = foreground(rgb).any(axis=0)
        runs, start = [], None
        for x in range(W + 1):
            on = x < W and cols[x]
            if on and start is None:
                start = x
            if not on and start is not None:
                if runs and start - runs[-1][1] < 12:
                    runs[-1][1] = x
                else:
                    runs.append([start, x])
                start = None
        boxes = [(a / W, 0, b / W, 1) for a, b in runs if b - a > 30]
    out = []
    for x0, y0, x1, y1 in boxes:
        sub = rgb[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
        m = foreground(sub)
        lab, n = ndi.label(m)
        if n > 1:  # keep the biggest piece and anything close to it
            sizes = ndi.sum(m, lab, range(1, n + 1))
            m = np.isin(lab, [k + 1 for k, s in enumerate(sizes) if s > sizes.max() * 0.02])
        ys, xs = np.where(m)
        out.append((sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    return out
