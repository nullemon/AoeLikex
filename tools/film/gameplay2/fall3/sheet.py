"""A sheet of the drawn pictures on grass, to look at.  FALL3=folder python sheet.py out.jpg [scale] [columns] [pictures]"""
import numpy as np, sys, os, glob; from PIL import Image, ImageDraw
D = os.environ['FALL3']; F = sorted(glob.glob(D + '/f*.npz')); k = float(sys.argv[2]) if len(sys.argv) > 2 else .5; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
if len(sys.argv) > 4: F = [D + '/f%03d.npz' % int(q) for q in sys.argv[4].split(',')]
T = []
for f in F:
    z = np.load(f); a = np.full((*z['s'].shape, 3), (140, 110, 70), np.float32); a[z['sh'] > 0] *= .58; a[z['s']] = z['rgb'][z['s']]; im = Image.fromarray(a.astype(np.uint8)).crop((150, 90, 1110, 800)); im = im.resize((round(im.width * k), round(im.height * k)), 1); ImageDraw.Draw(im).text((5, 5), f[-7:-4] + '  %.2f s' % (int(f[-7:-4]) / 60), fill='white'); T.append(im)
w, h = T[0].size; o = Image.new('RGB', (w * n, h * -(-len(T) // n)))
for i, t in enumerate(T): o.paste(t, (i % n * w, i // n * h))
o.save(sys.argv[1], quality=90)
