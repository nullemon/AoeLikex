"""The trailer of order 20 (docs/next-work-20-films.md, 4), about 66 seconds.

    python3 trailer.py WORK [shot ...]     makes the shots that are missing (or those named) in WORK/seg from WORK/rec (record4.sh)
    python3 trailer.py WORK join out.mp4   sound, film, WORK/sheet.jpg and WORK/look/cuts.jpg

Three pieces of the game's music, untouched: "ages" while the kingdom grows (its bars fall on 6.4, 9.6, 12.8 ... seconds), the first call of the signature "the horns" when the enemy comes, "battle" from the moment where in the
signature everybody enters, then rain alone, and at the end the whole signature: the third legend stands on its call, the fort on its entry, the name on its last great note."""
import os, sys, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); WORK = os.path.abspath(sys.argv[1]); os.environ.setdefault('AOI', R); os.environ['INTRO'] = R + '/assets/film/intro.mp4'; HORNS = os.environ.get('HORNS', WORK + '/signature_1.wav')  # tools/music/signature.py
sys.path.insert(0, H + '/../features'); sys.dont_write_bytecode = True
import cut as C
C.SEG, C.REC, C.W0 = WORK + '/seg', WORK + '/rec', WORK; os.makedirs(C.SEG, exist_ok=True); INTRO = os.environ['INTRO']; db = C.db; SR = 48000
CALL = 20.8; WAR = CALL + 4.75; Q = 1.875; RAIN = WAR + 12 * Q; TWO = RAIN + 8.0; END = TWO + 10.1       # TWO: the signature for the second time
# name, begins (s), kind, source, second (or first picture) in it, light, words
C.CUT = [
 ('village',  0,             'rec',  'village', 0, 'day',   [('Raise a kingdom', 8.0, 13.9)]),
 ('market',   14.4,          'rec',  'market',  .1, 'day',   []),
 ('gate',     18.4,          'film', 0,         205, 'film', []),
 ('horn',     CALL,          'film', 0,         735, 'film', []),
 ('host',     CALL + 2.25,   'rec',  'host',    .2, 'day',   []),
 ('tusks',    WAR,           'rec',  'tusks',   .5, 'war',   []),
 ('trunk',    WAR + 2 * Q,   'rec',  'trunk',   .6, 'war',   []),
 ('lances',   WAR + 3 * Q,   'rec',  'lances',  1.0, 'war',   []),
 ('hero',     WAR + 4 * Q,   'rec',  'hero',    1.35, 'war',   []),
 ('match',    WAR + 5 * Q,   'rec',  'match',   .2, 'war',   []),
 ('volley',   WAR + 6 * Q,   'rec',  'volley',  .4, 'war',   []),
 ('great',    WAR + 7 * Q,   'rec',  'great',   .1, 'war',   []),
 ('hole',     WAR + 8 * Q,   'rec',  'hole',    .4, 'war',   []),
 ('fire',     WAR + 10 * Q,  'rec',  'fire',    1.2, 'war',  []),
 ('night',    RAIN,          'rec',  'lamps',   1,  'plain', [('69 battles, 16 legends', 2.2, 5.6)]),
 ('durgavati', RAIN + 6.0,   'ink',  'narrai_story_2',      0, '', 'Rani Durgavati'),
 ('pratap',   TWO,           'ink',  'dewair_story_1',      0, '', 'Maharana Pratap'),
 ('shivaji',  TWO + 2.25,    'ink',  'shivaji_nr15_story_1', 0, '', 'Chhatrapati Shivaji Maharaj'),
 ('title',    TWO + 4.75,    'film', 0,         806, 'film', []),
]
C.at = [round(c[1] * 60) for c in C.CUT] + [round(END * 60)]; T = {c[0]: c[1] for c in C.CUT}; made = C.make
def make(c, n):
    name, _, kind, src, ss, look, words = c; out = f'{C.SEG}/{name}.mp4'
    if kind == 'film': C.ff('-i', INTRO, '-an', '-vf', f'trim=start_frame={ss},setpts=PTS-STARTPTS,fps=60,tpad=stop_mode=clone:stop=60,trim=end_frame={n}' + (f',fade=t=out:st={n / 60 - .6}:d=0.6' if name == 'title' else ''), '-frames:v', n, *C.X, out)
    elif kind == 'ink': subprocess.run([sys.executable, H + '/../teaser2/inkshot.py', C.SEG, name, src, str(n), '.7', '.5', words], check=True, env={**os.environ, 'AOI': R}); C.ff('-i', f'{C.SEG}/{name}.raw.mp4', '-frames:v', n, *C.X, out)
    else: made(c, n)
C.make = make
# the sound the game itself made in each shot: how loud
PLAY = dict(tusks=-6, trunk=-5, lances=-5, hero=-6, match=-4, volley=-4, great=0, hole=0, fire=-1, night=0, host=-9, village=-10, market=-14)
def raw(name, a, d):
    p = f'{C.REC}/{name}.f32'
    if not os.path.exists(p): print('no sound', name); return np.zeros((10, 2), np.float32)
    x = np.fromfile(p, np.float32).reshape(-1, 2)[int(a * 44100):int((a + d) * 44100)]
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-f', 'f32le', '-ar', str(SR), '-'], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def sound(path):
    N = round(END * SR); mix = np.zeros((N, 2), np.float32); A = R + '/assets/'
    def lay(x, t, g=0): i = round(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(g)
    E = C.edge; bed = lambda n, t, d, g, fi=.5, fo=.8, ss=0: lay(E(C.load(A + f'sound/{n}.mp3', ss, d), fi, fo), t, g); one = lambda n, t, g: lay(C.load(A + f'sound/{n}.mp3'), t, g)
    # the morning: birds, and the music grows out of it
    bed('village_1', 0, 9, -8, .3, 3); bed('wind_1', 0, 7, -14, .5, 2); one('koel_1', .7, -9); one('dove_1', 2.6, -13); one('koel_2', 4.1, -12)
    lay(E(C.load(A + 'music/ages.mp3', 0, CALL + .4), .05, .9), 0, -3)
    # the horn in the night; wind and drums of the host
    horns = C.load(HORNS); bed('wind_2', CALL - .3, 5.2, -10, .5, .5); lay(E(horns[:round(5.0 * SR)].copy(), .005, .28), CALL, -1)
    # the battle: everything at once, and it stops with the falling house
    w = C.load(A + 'music/battle.mp3', .86, RAIN - WAR + .2); w = E(w, .01, 1.9); lay(w, WAR, -3); one('elephant_trumpet_1', WAR + .15, -5); one('horse_neigh_1', T['lances'] + .2, -9)
    for c, a, b in zip(C.CUT, C.at, C.at[1:]):
        if c[2] == 'rec' and c[0] in PLAY: n = c[0]; tail = 1.2 if n in ('great', 'fire') else .25; lay(E(raw(c[3], c[4], (b - a) / 60 + tail), .8 if n == 'night' else .03, 1.6 if n == 'night' else tail), a / 60, PLAY[n])
    # rain alone, then the horns once more, whole
    bed('rain_hush_1', RAIN - 1.5, 10.5, -9, 1.5, 3.4); bed('rain_patter_1', RAIN - .6, 9.0, -12, 1.2, 3.0); one('thunder_2', RAIN + 1.2, -9); one('frog_1', RAIN + 4.4, -15)
    lay(horns, TWO, 0); mix.astype(np.float32).tofile(path)
def join(out):
    rawf, lst = WORK + '/sound.f32', WORK + '/cut.txt'; sound(rawf); open(lst, 'w').write(''.join(f"file '{C.SEG}/{c[0]}.mp4'\n" for c in C.CUT)); s = ['-f', 'concat', '-safe', 0, '-i', lst]; a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', rawf]
    lim = 'aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000'; g = 0
    for _ in range(3): g += -16 - float(subprocess.run(['ffmpeg', '-nostats', *map(str, a), '-af', f'volume={g:.2f}dB,{lim},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
    if out == 'sound': return C.ff(*a, '-af', f'volume={g:.2f}dB,{lim}', WORK + '/sound.wav')
    kb = min(10000, int(86e6 * 8 / END / 1000) - 200); v = ['-vf', 'fade=t=in:d=0.4', '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.2', '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{kb * 2}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', 120, '-passlogfile', WORK + '/pass']
    C.ff(*s, '-an', *v, '-pass', 1, '-f', 'null', '-'); C.ff(*s, *a, '-af', f'volume={g:.2f}dB,{lim}', *v, '-pass', 2, '-c:a', 'aac', '-b:a', '192k', '-t', END, '-movflags', '+faststart', out); print(out, os.path.getsize(out), 'gain', round(g, 1), 'length', END)
if __name__ == '__main__':
    a = sys.argv[2:]; print({k: round(q, 2) for k, q in T.items()}, 'end', END)
    if a[:1] == ['join']:
        join(a[1])
        if a[1] != 'sound': os.makedirs(WORK + '/look', exist_ok=True); C.CUT = [(*c[:6], c[6] if isinstance(c[6], list) else []) for c in C.CUT]; C.sheet(a[1])
    else: C.build(a)
