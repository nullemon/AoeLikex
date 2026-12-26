#!/usr/bin/env python3
"""Puts the film of the credits together from the pictures of tools/blender/credits.py:   python3 tools/pack_credits.py <folder with walk-NNNN.png and steps-NNNN.png> [<out, default assets/film/credits>]

The walk along the carved wall (24 s, the last two all but at rest) melts into the water stairs with the only words, which stay for 12 s on their round of 8 s without a seam. Music: assets/music/credits.mp3 from its
beginning. It breathes at 23 s and at 35 s: the stairs are there when its second phrase begins (24.0 s), and the film ends with that phrase (36.0 s). Written as <out>.mp4 and <out>.webm; js/intro.js plays them (app.credits.play) and melts the last picture into the start screen.
FROM=20.5 TO=34.5   only this stretch, for a look
"""
import sys, os, subprocess
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'assets', 'film', 'credits'); FPS = 24
WALK, ROUND, STAY, MELT = 576, 192, 288, 42      # pictures of the walk, of the round of the stairs, how long the stairs stay, how long the one melts into the other
ALL = WALK + STAY; at = lambda n, d: int(round(float(os.environ.get(n, d)) * FPS)); a, b = at('FROM', 0), min(ALL, at('TO', ALL / FPS))
walk = lambda k: os.path.join(D, 'walk-%04d.png' % min(k, WALK - 1)); steps = lambda k: os.path.join(D, 'steps-%04d.png' % (k % ROUND))


def picture(k):
    """The stairs begin to show while the walk already rests: the melting is over when the walk's time is."""
    u = min(1., max(0., (k - (WALK - MELT)) / MELT)); u = u * u * (3 - 2 * u); get = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    p = get(steps(k - WALK + MELT)) if u >= 1 else get(walk(k)) if u <= 0 else get(walk(k)) * (1 - u) + get(steps(k - WALK + MELT)) * u; return p * min(1., (k + 1) / 20)      # out of the dark at the very beginning


need = {walk(k) for k in range(a, min(b, WALK))} | {steps(k - WALK + MELT) for k in range(max(a, WALK - MELT + 1), b)}; gone = sorted(os.path.basename(f) for f in need if not os.path.exists(f))
if gone: sys.exit('%d pictures are missing: %s ... %s' % (len(gone), gone[0], gone[-1]))
w, h = Image.open(walk(a)).size; long = (b - a) / FPS; out = 1.2 if b == ALL else min(3.5, long / 3); sound = ['-ss', str(a / FPS), '-t', str(long), '-i', os.path.join(HERE, 'assets', 'music', 'credits.mp3')]; os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
raw = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-r', str(FPS), '-i', '-', *sound, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-af', 'afade=t=in:d=0.3,afade=t=out:st=%.2f:d=%.2f' % (long - out, out), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
pipe = [subprocess.Popen(raw + q + [OUT + e], stdin=subprocess.PIPE) for e, q in (('.mp4', ['-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart']), ('.webm', ['-c:v', 'libvpx-vp9', '-crf', '33', '-b:v', '0', '-row-mt', '1', '-cpu-used', '3', '-c:a', 'libopus', '-b:a', '128k']))]
for k in range(a, b): z = np.clip(picture(k) + .5, 0, 255).astype(np.uint8).tobytes(); [p.stdin.write(z) for p in pipe]
for p in pipe:
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg failed')
print('credits', long, 's', *('%s %d kB' % (e, os.path.getsize(OUT + e) // 1024) for e in ('.mp4', '.webm')))
