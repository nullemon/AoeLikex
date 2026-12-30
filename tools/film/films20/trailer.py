"""The trailer, directed after docs/film-direction.md, about 68 seconds. What the player shall feel: "I want to lead that charge."

    python3 trailer.py WORK [shot ...]     makes the shots that are missing (or those named) in WORK/seg from WORK/rec (record4.sh)
    python3 trailer.py WORK join out.mp4   sound, film, WORK/sheet.jpg and WORK/look/cuts.jpg

Waves: an army comes; the horn; a village grows to a kingdom; silence before the charge; the storm of the battle; the wall falls and the player finds the gap; only rain, and an elephant steps through the breach; lanterns; three legends;
the fort. The game's music, untouched: the call of the signature "the horns", "ages", "battle", rain alone, and the whole signature."""
import os, sys, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); WORK = os.path.abspath(sys.argv[1]); os.environ.setdefault('AOI', R); os.environ['INTRO'] = R + '/assets/film/intro.mp4'; HORNS = os.environ.get('HORNS', WORK + '/signature_1.wav')  # tools/music/signature.py
sys.path.insert(0, H + '/../features'); sys.dont_write_bytecode = True
import cut as C
C.SEG, C.REC, C.W0 = WORK + '/seg', WORK + '/rec', WORK; os.makedirs(C.SEG, exist_ok=True); INTRO = os.environ['INTRO']; db = C.db; SR = 48000
CALL = 6.0; TOWN = CALL + 2.25; LINE = TOWN + 10.4; WAR = LINE + 4.5; Q = 1.875; RAIN = WAR + 12 * Q; HOME = RAIN + 6.0; INK = HOME + 4.5; TWO = INK + 2.0; END = TWO + 10.1       # Q: a bar of the battle music; TWO: the whole signature
# name, begins (s), kind, source, second (or first picture) in it, light, words (second in the shot)
C.LOOK['gloom'] = ("curves=r='0/0 0.25/0.17 0.6/0.56 1/1':g='0/0 0.25/0.18 0.6/0.55 1/0.98':b='0/0.01 0.25/0.21 0.6/0.57 1/0.95'", 1.04, .10, .45)  # the darkest hour of the film: rain, and only the burning wall gives light
C.CUT = [
 ('march',    0,             'rec',  'march',   .5, 'day',   []),
 ('horn',     CALL,          'film', 0,         735, 'film', []),
 ('village',  TOWN,          'rec',  'village', 0, 'day',   [('Raise a kingdom', 4.6, 9.6)]),
 ('charge',   LINE,          'rec',  'charge',  0, 'war',   [('Lead the charge', .5, 3.3)]),
 ('trunk',    WAR + 2 * Q,   'rec',  'trunk',   .6, 'war',   []),
 ('lances',   WAR + 3 * Q,   'rec',  'lances',  1.0, 'war',   []),
 ('match',    WAR + 4 * Q,   'rec',  'match',   .1, 'war',   []),
 ('great',    WAR + 6 * Q,   'rec',  'great',   .1, 'war',   []),
 ('hole',     WAR + 7 * Q,   'rec',  'hole',    .4, 'war',   []),
 ('gap',      WAR + 9 * Q,   'rec',  'gap',     .3, 'war',   []),
 ('storm',    RAIN,          'rec',  'storm',   0, 'gloom', []),
 ('night',    HOME,          'rec',  'lamps',   1,  'plain', [('69 battles, 16 legends', .5, 4.0)]),
 ('durgavati', INK,          'ink',  'narrai_story_2',      0, '', 'Rani Durgavati'),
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
C.make = make; word0 = C.word
def word(w, tag, size=88, y=C.H - 92):
    p = word0(w, tag, size, y)
    if tag == 'charge0': i = C.Image.open(p); j = C.Image.new('RGBA', i.size); j.paste(i, (430, 0)); j.save(p)  # over the free land, not over the elephants
    return p
C.word = word
# the sound the game itself made in each shot: how loud
PLAY = dict(march=-5, village=-10, charge=-5, trunk=-5, lances=-5, match=-4, great=0, hole=0, gap=-4, storm=-4, night=0)
def raw(name, a, d):
    p = f'{C.REC}/{name}.f32'
    if not os.path.exists(p): print('no sound', name); return np.zeros((10, 2), np.float32)
    x = np.fromfile(p, np.float32).reshape(-1, 2)[int(a * 44100):int((a + d) * 44100)]
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-i', '-', '-f', 'f32le', '-ar', str(SR), '-'], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def sound(path):
    N = round(END * SR); mix = np.zeros((N, 2), np.float32); A = R + '/assets/'
    def lay(x, t, g=0): i = round(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(g)
    E = C.edge; bed = lambda n, t, d, g, fi=.5, fo=.8, ss=0: lay(E(C.load(A + f'sound/{n}.mp3', ss, d), fi, fo), t, g); one = lambda n, t, g: lay(C.load(A + f'sound/{n}.mp3'), t, g)
    # the army: wind, and one hears the elephant before one sees much of it; far away the thunder of what is to come
    bed('wind_2', 0, 6.6, -9, .3, 1); one('elephant_rumble_2', 0, -3); one('elephant_trumpet_2', 1.5, -7); one('thunder_3', 3.0, -10)
    horns = C.load(HORNS); lay(E(horns[:round(3.9 * SR)].copy(), .005, 1.3), CALL, -1)
    # the kingdom: its bars fall on the cut before the battle
    bed('village_1', TOWN - .3, 8, -10, .6, 3); one('koel_1', TOWN + .5, -11); lay(E(C.load(A + 'music/ages.mp3', 0, LINE - TOWN - .8 + .5), .05, .7), TOWN + .8, -3)
    # silence: the wind, a snort, then nothing; the trumpet comes a breath before the charge
    bed('wind_1', LINE - .5, 4.2, -10, .5, 1.6); one('horse_snort_1', LINE + 1.0, -8); one('horse_snort_3', LINE + 2.1, -11); one('elephant_trumpet_1', WAR - .3, -3)
    w = C.load(A + 'music/battle.mp3', .86, RAIN - WAR + .4); w = E(w, .01, 1.5); lay(w, WAR, -3); one('horse_neigh_1', T['lances'] + .2, -9)
    for c, a, b in zip(C.CUT, C.at, C.at[1:]):
        if c[2] == 'rec' and c[0] in PLAY: n = c[0]; tail = 1.4 if n in ('night', 'storm') else 1.2 if n in ('great', 'hole') else .25; x = raw(c[3], c[4], (b - a) / 60 + tail); x *= np.interp(np.arange(len(x)) / SR, [0, 2.4, 3.2, 4.45, 4.55], [1, 1, .06, .06, 1])[:, None].astype(np.float32) if n == 'charge' else 1; lay(E(x, .6 if n in ('night', 'storm') else .03, 1.4 if n in ('night', 'storm') else tail), a / 60, PLAY[n])
    # rain alone; the elephant is heard before the picture; then the horns once more, whole
    bed('rain_hush_1', RAIN - 1.5, INK + 1.6 - RAIN + 1.5, -9, 1.5, 3.4); bed('rain_patter_1', RAIN - .6, INK + 1.0 - RAIN + .6, -12, 1.2, 3.0); one('elephant_rumble_1', RAIN - .5, -3); one('thunder_3', RAIN + 1.4, -7); one('frog_1', HOME + 2.0, -15)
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
