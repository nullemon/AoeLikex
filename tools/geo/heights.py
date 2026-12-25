# Measured heights of any place: open "terrarium" tiles (SRTM and others), fetched once and kept outside the repository.
import io, math, os, time, urllib.request
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

S = '/tmp/claude-0/s/147468862314/scratchpad'
CACHE = os.environ.get('GEO_CACHE') or (S + '/geo' if os.path.isdir(S) else os.path.expanduser('~/.cache/geo-heights'))
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'
RAD = 6371008.8

def tile(z, x, y):
    path = f'{CACHE}/{z}/{x}/{y}.png'
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        for go in range(4):
            try:
                data = urllib.request.urlopen(urllib.request.Request(URL % (z, x, y), headers={'User-Agent': 'heights/1.0'}), timeout=40).read()
                Image.open(io.BytesIO(data)).verify(); break
            except Exception as e:
                if go == 3: raise
                time.sleep(2 + 3 * go)
        with open(path + f'.{os.getpid()}', 'wb') as f: f.write(data)
        os.replace(path + f'.{os.getpid()}', path); time.sleep(0.1)
    a = np.asarray(Image.open(path).convert('RGB'), float)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

def pixel(lat, lon, z):
    n = 256 * 2 ** z; r = np.radians(lat)
    return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(r)) / math.pi) / 2 * n

class Plan:
    """The real ground round a centre, turned as on the screen: u km to the right, v km down. north: where north points, degrees clockwise from the top of the screen."""
    # stretch: how many times wider the land is made from east to west, and from north to south
    def __init__(self, centre, north=0, stretch=(1, 1)):
        self.lat, self.lon = centre; self.a = math.radians(north)
        self.ky = RAD * math.pi / 180 / 1000; self.kx = self.ky * math.cos(math.radians(self.lat)); self.stretch = stretch; self.kx *= stretch[0]; self.ky *= stretch[1]
    def uv(self, lat, lon):
        e, n = (lon - self.lon) * self.kx, (lat - self.lat) * self.ky; c, s = math.cos(self.a), math.sin(self.a)
        return e * c + n * s, e * s - n * c
    def ll(self, u, v):
        c, s = math.cos(self.a), math.sin(self.a); e, n = u * c + v * s, u * s - v * c
        return self.lat + n / self.ky, self.lon + e / self.kx

def sample(plan, U, V, step):
    """Heights in metres at places given in km; step: metres between them, which decides how fine the tiles are."""
    lat, lon = plan.ll(U, V)
    fine = 156543.03 * math.cos(math.radians(plan.lat))
    z = max(8, min(13, int(math.ceil(math.log2(fine / max(step, 1))))))
    while True:
        px, py = pixel(lat, lon, z); x0, x1, y0, y1 = int(px.min() // 256), int(px.max() // 256), int(py.min() // 256), int(py.max() // 256)
        if (x1 - x0 + 1) * (y1 - y0 + 1) <= 100: break
        z -= 1
    big = np.vstack([np.hstack([tile(z, x, y) for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)])
    return map_coordinates(big, [py - y0 * 256 - 0.5, px - x0 * 256 - 0.5], order=1, mode='nearest')

def grid(plan, half_u, half_v, step):
    """Heights every `step` metres over -half..half km."""
    nu, nv = int(round(half_u * 2000 / step)) + 1, int(round(half_v * 2000 / step)) + 1
    U, V = np.meshgrid(np.linspace(-half_u, half_u, nu), np.linspace(-half_v, half_v, nv))
    return sample(plan, U, V, step)
