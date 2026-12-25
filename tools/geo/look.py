# First look at a place: python3 tools/geo/look.py <lat> <lon> <width km> <height km> <out.png> [north]
# Hill-shaded heights with the valleys where water gathers (blue), and a grid of km and degrees.
import sys
from heights import Plan, grid
from draw import relief_picture, streams_of, frame_km
lat, lon, w, h = map(float, sys.argv[1:5]); out = sys.argv[5]; north = float(sys.argv[6]) if len(sys.argv) > 6 else 0
plan = Plan((lat, lon), north); step = max(w, h) * 1000 / 900
Z = grid(plan, w / 2, h / 2, step)
im = relief_picture(Z, step, streams_of(Z, step, w * h / 250))
frame_km(im, plan, w / 2, h / 2).save(out)
print(f'{out}: {Z.min():.0f} to {Z.max():.0f} m, one picture point is {step:.0f} m')
