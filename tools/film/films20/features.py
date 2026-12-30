"""The features film of order 20 (docs/next-work-20-films.md, 2): one feature a shot, on the bars of the game's own piece "tuskers" (a beat is 0.6 s = 36 pictures, a bar 4 beats).

    python3 features.py WORK [shot ...]     makes the shots that are missing (or those named) in WORK/seg from WORK/rec (record.sh)
    python3 features.py WORK join out.mp4   sound, film, WORK/sheet.jpg and WORK/cuts.jpg

The making of a shot, its light and its letters are those of tools/film/features/cut.py."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); WORK = os.path.abspath(sys.argv[1]); os.environ.setdefault('AOI', R); os.environ['INTRO'] = R + '/assets/film/intro.mp4'
sys.path.insert(0, H + '/../features'); sys.dont_write_bytecode = True
import cut as C
C.SEG, C.REC, C.W0 = WORK + '/seg', WORK + '/rec', WORK; C.INTRO = os.environ['INTRO']; os.makedirs(C.SEG, exist_ok=True); B = 36; TITLE = 790
# name, first beat, kind, source, second in it, grade, words [(text, from, to)]
C.CUT = [
 ('tusks',    0, 'rec', 'tusks',  .35, 'day',   [('War elephants', .5, 4.3)]),
 ('ages',     8, 'rec', 'ages',    0,  'day',   [('Four ages', .4, 6.7)]),
 ('map',     20, 'rec', 'map',     0,  'plain', [('69 battles, 16 legends', .3, 2.1)]),
 ('host',    32, 'rec', 'host',    0,  'day',   [('Great armies', .4, 4.3)]),
 ('hero',    40, 'rec', 'hero',   .2,  'day',   [('Heroes lead the charge', .4, 4.3)]),
 ('breach',  48, 'rec', 'breach', .25, 'day',   [('Cannon that break walls', .4, 4.3)]),
 ('fire',    56, 'rec', 'fire',   .2,  'day',   [('Fire, rain and ruins', .5, 6.6)]),
 ('boats',   68, 'rec', 'boats',  .4,  'day',   [('Boats', .4, 4.3)]),
 ('foes',    76, 'rec', 'foes',   .2,  'day',   [('The enemy builds too', .4, 4.3)]),
 ('peacock', 84, 'rec', 'peacock', .9, 'shade', [('A land that lives', .3, 9)]),
 ('grass',   88, 'rec', 'grass',  .8,  'day',   [('A land that lives', -1, 2.1)]),
 ('ring',    92, 'rec', 'ring',   .2,  'day',   [('A line becomes a ring', .4, 4.3)]),
 ('truth1', 100, 'rec', 'truth1',  0,  'plain', []),
 ('truth2', 102, 'rec', 'truth2',  0,  'plain', [('Then hear the true story', .4, 5.6)]),
 ('maker',  112, 'rec', 'maker',  .1,  'plain', [('Draw your own maps', .3, 4.3)]),
 ('levels', 120, 'rec', 'levels', .1,  'plain', [('Easy, Medium, Hard', .3, 4.3)]),
 ('title',  128, 'film', 0,      TITLE, 'film', []),
]
END = 136; C.B, C.END = B, END; C.at = [c[1] * B for c in C.CUT] + [END * B]
T = {c[0]: c[1] * .6 for c in C.CUT}; SR = 48000; db = C.db
PLAY = dict(tusks=-7, ages=-9, host=-10, hero=-6, breach=-4, fire=-5, boats=-7, foes=-9, peacock=-9, grass=-9, ring=-12)       # the sound the game itself made in the shot
def sound(path):
    N = END * B * SR // 60; mix = np.zeros((N, 2), np.float32); tt = np.arange(N) / SR; A = R + '/assets/'
    def lay(x, t, g=0): i = int(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(g)
    m = C.load(A + 'music/tuskers.mp3', .045)[:N]; duck = np.interp(tt, [0, T['truth1'], T['truth1'] + .6, T['maker'] - .3, T['maker'] + .5, 99], [0, 0, -9, -9, 0, 0]); lay(m * db(duck)[:, None][:len(m)].astype(np.float32), 0)
    import subprocess
    for c, a, b in zip(C.CUT, C.at, C.at[1:]):
        p = f'{C.REC}/{c[3]}.f32'
        if c[2] == 'rec' and c[0] in PLAY and os.path.exists(p):
            x = np.fromfile(p, np.float32).reshape(-1, 2)[int(c[4] * 44100):int((c[4] + (b - a) / 60 + .3) * 44100)]; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-f', 'f32le', '-ar', str(SR), '-'], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); lay(C.edge(x, .06, .3), a / 60, PLAY[c[0]])
    one = lambda n, t, g, d=None: lay(C.edge(C.load(A + f'sound/{n}.mp3', 0, d), .004, .2), t, g)
    one('elephant_trumpet_1', 1.9, -9); one('peacock_1', T['peacock'] + .5, -9); [one('click_1', T['map'] + t, -10) for t in (2.25, 5.75)]; [one('click_1', T['levels'] - .1 + t, -10) for t in (1.25, 2.35, 3.45)]
    x = C.load(A + 'voice/stories/hydaspes_truth.mp3', C.VOICE[0] - .03, C.VOICE[1] - C.VOICE[0] + .1); lay(C.edge(x, .02, .06), T['truth2'] + .13, 4.5)
    k = int(1.1 * SR); mix[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mix.astype(np.float32).tofile(path)
def join(out):
    import subprocess
    raw, lst = WORK + '/sound.f32', WORK + '/cut.txt'; sound(raw); open(lst, 'w').write(''.join(f"file '{C.SEG}/{c[0]}.mp4'\n" for c in C.CUT)); s = ['-f', 'concat', '-safe', 0, '-i', lst]; a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', raw]; L = END * B / 60
    lim = 'aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000'; g = 0
    for _ in range(3): g += -16 - float(subprocess.run(['ffmpeg', '-nostats', *map(str, a), '-af', f'volume={g:.2f}dB,{lim},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
    kb = min(8000, int(86e6 * 8 / L / 1000) - 200); v = ['-c:v', 'libx264', '-profile:v', 'high', '-level', '4.2', '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{kb * 2}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', 120, '-passlogfile', WORK + '/pass']
    C.ff(*s, '-an', *v, '-pass', 1, '-t', L, '-f', 'null', '-'); C.ff(*s, *a, '-af', f'volume={g:.2f}dB,{lim}', *v, '-pass', 2, '-c:a', 'aac', '-b:a', '192k', '-t', L, '-movflags', '+faststart', out); print(out, os.path.getsize(out), 'gain', round(g, 1), 'length', L)
def look(out):
    os.makedirs(WORK + '/look', exist_ok=True); C.sheet(out)
if __name__ == '__main__':
    a = sys.argv[2:]
    if a[:1] == ['join']: join(a[1]); look(a[1])
    elif a == ['sound']: sound(WORK + '/sound.f32')
    else:
        C.build(a)
