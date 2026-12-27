"""The real line of the hills as seen from a place, for the backgrounds of the stories: measured heights (tools/geo/heights.py), curve of the earth and bending of light counted.

    python3 tools/story_skyline.py 24.902 73.7006 45 60        from here, looking to bearing 45 degrees, 60 degrees wide
Without numbers: all VIEWS into tools/blender/story_skylines.json.
Prints for every half degree the height of the horizon in degrees above the eye, and the distance in km of the hill that makes it.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geo'))
import numpy as np
import heights as H


def line(lat, lon, bearing, wide, step=.5, eye=3., far=30.):
    zoom = [(12, .15, 6.), (10, 6., far)]; at = lambda z, la, lo: bilinear(z, la, lo); here = float(at(12, np.array([lat]), np.array([lon]))[0]) + eye; out = []
    for b in np.arange(bearing - wide / 2, bearing + wide / 2 + .01, step):
        best = (-9., 0.); r = math.radians(b)
        for z, a, e in zoom:
            km = np.arange(a, e, .04 if z == 12 else .15); la = lat + km * math.cos(r) / 111.2; lo = lon + km * math.sin(r) / (111.2 * math.cos(math.radians(lat))); h = at(z, la, lo) - (km * 1000) ** 2 / (2 * 6371000) * .87; el = np.degrees(np.arctan2(h - here, km * 1000)); k = int(el.argmax())
            if el[k] > best[0]: best = (float(el[k]), float(km[k]))
        out.append((round(float(b), 1), round(best[0], 2), round(best[1], 1)))
    return out


def bilinear(z, la, lo):
    n = 2 ** z * 256; X = (lo + 180) / 360 * n - .5; s = np.radians(la); Y = (1 - np.arcsinh(np.tan(s)) / math.pi) / 2 * n - .5; x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0
    def get(x, y):
        o = np.empty(len(x)); tx, ty = x // 256, y // 256
        for t in set(zip(tx.tolist(), ty.tolist())): m = (tx == t[0]) & (ty == t[1]); o[m] = H.tile(z, *t)[y[m] % 256, x[m] % 256]
        return o
    return (get(x0, y0) * (1 - fx) + get(x0 + 1, y0) * fx) * (1 - fy) + (get(x0, y0 + 1) * (1 - fx) + get(x0 + 1, y0 + 1) * fx) * fy


VIEWS = {      # the backgrounds in tools/blender/story_*.py: place, bearing, width
    'haldighati_1': (24.903, 73.7012, 35, 60),      # from the northern mouth of the pass to Khamnor and Molela
    'haldighati_2': (24.918, 73.718, 315, 60),      # from Rakt Talai over the Banas to the main chain; south-west (the pass) is on the left
    'haldighati_3': (24.903, 73.7012, 300, 60),     # from the mouth of the pass along the front of the hills
    'haldighati_4': (24.924, 73.7205, 195, 60),     # from Khamnor back to the hills of the pass
    'chittor_1': (24.889, 74.676, 270, 90),         # from the east over the camp to the long hill; Suraj Pol in the middle, north on the right
    'kumbhalgarh_1': (25.150, 73.606, 270, 70),     # from the lower ground in the east up to the ridge with the fort
    'kumbhalgarh_3': (25.152, 73.560, 95, 70),      # from the forest in the west, on the side of Marwar, back to the ridge
    'dewair_1': (25.3745, 73.7528, 10, 60),         # from the lower end of the valley up between its two walls
    'dewair_3': (25.4164, 73.8041, 225, 80),        # from Dewair on the upland back to the hills round the valley
    'gudapura_1': (26.4600, 74.6460, 228, 60),      # from Ajmer to the hill with the fort (Taragarh)
    'gudapura_2': (28.466, 77.035, 95, 80),         # from Gurugram east to the long low ridge of the Aravalli
    'mahoba_1': (25.2885, 79.8722, 230, 80),        # from the gap over Madan Sagar to Gokhar hill
    'hydaspes_2': (32.640, 73.430, 330, 70),        # from the south bank over the river to the last spur of the Salt Range
    'hydaspes_4': (32.600, 73.400, 330, 70),        # from the plain of Porus back to the river and the Salt Range
    'mahoba_4': (25.2895, 79.8755, 315, 70),        # from the wall on the ridge to the north-west
    'ranthambore_1': (25.905, 76.465, 60, 70),      # from the plain north-west of Jhain (Chhan) to the ridges beside the valley
    'ranthambore_3': (26.0300, 76.4700, 235, 70),   # from the lake to the rock of Ranthambore
    'ranthambore_4': (26.0232, 76.4565, 0, 80),     # from the north wall of the fort over the ridges
    'hinduvat_3': (26.0985, 76.5030, 325, 80),      # from the hillside by the pass (our choice) out over the camp
    'hinduvat_4': (26.1080, 76.4930, 190, 80),      # from the foot of the hills back to them
    'stone_2': (26.0230, 76.4570, 60, 80),          # from the wall over the lake in the north-east
    'lastgate_1': (26.0205, 76.4460, 60, 80),       # from the hill of Ran over the gorge to the rock
    'chittor_4': (24.897, 74.622, 95, 80),          # from the west, beyond the Gambhiri, at the winding road
}
if __name__ == '__main__':
    if len(sys.argv) > 4:
        for r in line(*(float(v) for v in sys.argv[1:5])): print(*r)
    else:      # all views into the file that the pictures read
        import json; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender', 'story_skylines.json')
        json.dump({k: dict(view=v, degrees=[r[1] for r in line(*v)]) for k, v in VIEWS.items()}, open(f, 'w')); print(f)
