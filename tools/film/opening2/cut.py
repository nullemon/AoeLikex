"""Joins the new cut of the opening film.   python3 cut.py out.mp4 frames_folder [width crf]
frames_folder holds st1, st3, st5, st6 (pictures of shot1.py, shot3.py, shot5.py, shot6.py; file number = picture + 1000). A missing picture is replaced by the nearest one that is there, so a first look is possible at any time.
The present film (assets/film/intro.mp4) is only read; from its picture OLD to its end everything stays as it is, picture and sound."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); FILM = ROOT + '/assets/film/intro.mp4'; OLD = 689; F = 24
#       name        from             first picture, how many
CUT = [('drum',     'st1',           12, 72),
       ('gate',     'film',          10, 60),
       ('fort',     'st3',           0, 84),
       ('storm',    'film',          292, 120),
       ('arm',      'st5',           336, 72),
       ('charge',   'st6',           408, 120),
       ('flag',     'film',          649, 40),
       ('ending',   'film',          OLD, 937 - OLD)]
MELT = 10      # pictures in which the open gate melts into the land behind it
at, _n = {}, 0
for q in CUT: at[q[0]] = _n / F; _n += q[3]
TIMES = dict(old=at['ending'], flash=at['storm'] + (366 - 292) / F); L = lambda n, t, db, **k: ((n, t, db), k)
SOUNDS = [L('greatdrum_1', 1.5, -9), L('wind_1', 0, -27, d=6., down=1.5), L('gate_open_1', at['gate'] + .15, -13), L('wind_2', at['fort'], -25, d=4, up=.6, down=.8), L('parakeet_1', at['fort'] + .5, -22, pan=.5), L('crow_1', at['fort'] + 1.7, -27, pan=-.5), L('dove_1', at['fort'] + .2, -24, pan=-.3),
          L('rain_patter_1', at['storm'], -21, d=5.05, up=.15, down=.35), L('rain_gust_1', at['storm'], -22, d=5.05, up=.3, down=.4, pan=.3), L('charge_1', at['storm'] + .3, -17, d=4.6, up=.3, down=.5), L('thunder_near_1', TIMES['flash'] + .04, -7), L('thunder_2', TIMES['flash'] + .8, -14, pan=-.4),
          L('horse_snort_1', at['arm'] + .5, -21, pan=.5), L('elephant_trumpet_1', at['arm'] + 2.35, -10, pan=.2), L('charge_1', at['charge'], -13, d=5.1, up=.1, down=.5), L('charge_2', at['charge'] + .05, -15, d=5., up=.1, down=.6, pan=-.4), L('horse_neigh_1', at['charge'] + 1.3, -17, pan=-.4), L('wind_1', at['flag'], -19, d=2.0, up=.2, down=.6)]
if __name__ == '__main__':
    import numpy as np
    from PIL import Image
    out, d = sys.argv[1:3]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; H = W * 9 // 16; crf = sys.argv[4] if len(sys.argv) > 4 else '17'; subprocess.run([sys.executable, HERE + '/score.py', out + '.wav'], check=True)
    pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', FILM, '-vf', f'scale={W}:{H}:flags=lanczos,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); want = {i for _, s, a, n in CUT if s == 'film' for i in range(a, a + n + (MELT if a == 10 else 0))}; film = {}; k = 0      # kept as small files in memory: only what the cut needs
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-i', out + '.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    def old(i):
        global k
        while k <= i:
            b = pipe.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            if k in want: film[k] = b
            k += 1
        return np.frombuffer(film.pop(i), np.uint8).reshape(H, W, 3)
    seen = {}; missing = {}
    def new(s, i):
        have = sorted(int(f[:4]) - 1000 for f in os.listdir(os.path.join(d, s)) if f.endswith('.png') and 'part' not in f); j = min(have, key=lambda q: abs(q - i)); missing[s] = missing.get(s, 0) + (j != i)
        if seen.get('k') != (s, j): a = Image.open(os.path.join(d, s, '%04d.png' % (j + 1000))).convert('RGB'); seen.update(k=(s, j), a=np.asarray(a if a.size == (W, H) else a.resize((W, H), Image.LANCZOS)))
        return seen['a']
    for q, (name, s, a, n) in enumerate(CUT):
        for i in range(n):
            x = old(a + i) if s == 'film' else new(s, a + i)
            if name == 'gate' and i >= n - MELT: u = (i - n + MELT + 1) / (MELT + 1); u = u * u * (3 - 2 * u); x = (x * (1 - u) + new('st3', 0).astype(float) * u).round().astype(np.uint8)
            if name == 'drum' and i < 10: x = (x * (i / 10.)).astype(np.uint8)
            enc.stdin.write(x.tobytes())
    enc.stdin.close(); enc.wait(); pipe.terminate(); print('length', _n / F, 'pictures still missing', missing)
