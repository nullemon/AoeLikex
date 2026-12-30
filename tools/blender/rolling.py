"""Boulders that roll down a slope (Purandar): three stones, each in eight turns, added below the sheet of the small moving things.

    python3 tools/blender/rolling.py <outdir>        renders, and puts them into assets/sprites/bits.png and bits.json as `boulder`
"""
from bits import *
from scenery import rock, paint_stone, shade

def boulders():
    def one(s, k):
        def f(par):
            q = joint(par); q.rotation_mode = 'AXIS_ANGLE'; q.rotation_axis_angle = (k * math.pi / 4, G.x * .9 + .3, G.y * .9 + .3, .15); r = (.185, .16, .205)[s]
            o = rock((r, r * .95, r * 1.0), (0, 0), lambda p, n: shade(paint_stone(p + Vector((0, 0, .6)), Vector((n.x, n.y, .1))), 1.02), 22, 1.3 * s, (0, 0)); m = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            for v in o.data.vertices: v.co -= m
            o.location = (0, 0, 0); o.parent = q
        return f
    batch('boulders', [('boulder', one(s, k)) for s in range(3) for k in range(8)], 48, 48, 8, shadow=False, colours=48, samples=24)

if __name__ == '__main__':
    boulders(); im = Image.open(os.path.join(OUT, 'boulders.batch.png')).convert('RGBA'); P = os.path.join(SPR, 'bits.png'); J = os.path.join(SPR, 'bits.json')
    d = json.load(open(J)); old = Image.open(P).convert('RGBA'); d.pop('boulder', None); H = max(y + h for l in d.values() for x, y, w, h, ax, ay in l) + 1
    a = Image.new('RGBA', (old.width, H + im.height)); a.paste(old.crop((0, 0, old.width, H)), (0, 0)); a.paste(im, (0, H))
    d['boulder'] = [[x, y + H, w, h, ax, ay] for n, x, y, w, h, ax, ay in json.load(open(os.path.join(OUT, 'boulders.batch.json')))]
    save_png(a, P); open(J, 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(v, separators=(',', ':'))) for n, v in d.items()) + '\n}\n'); print(a.size)
