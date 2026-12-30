"""The gameplay film of order 20 (docs/next-work-20-films.md, 3): the pieces of play.cjs, one after the other, with soft dissolves where time is left out.

    python3 gameplay.py <folder with the pieces> <out.mp4> [sound]

Under every piece lies the sound the game itself made in it; below it, quietly, the game's own music, one piece after the other with the ages. No words; at the end the last seconds of the opening film with the name."""
import os, re, subprocess, sys, numpy as np
D, OUT = sys.argv[1:3]; ONLY = (sys.argv + [''])[3]; R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); SR, X = 48000, .7
# piece, from, seconds
SHOTS = [('begin', 0, 13.5), ('work', 0, 11), ('order', 0, 7), ('nagar', 0, 7.5), ('train', 0, 9), ('form', 0, 14), ('raid', 0, 14), ('shahi', 0, 8), ('guns', 0, 7.5), ('siege', 0, 17), ('storm', 0, 13), ('fall', 0, 15), ('NAME', 790 / 24, 5.5)]
MUSIC = [('gram_2', 0, 'begin', 'nagar', -13), ('nagar_1', 0, 'nagar', 'raid', -13), ('battle_1', 0, 'raid', 'shahi', -13), ('shahi_1', 0, 'shahi', 'siege', -13), ('last', 0, 'siege', 'NAME', -14)]
db = lambda g: 10 ** (g / 20)
def ff(*a, **k): return subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], check=True, capture_output=True, **k)
def load(p, raw=False, ss=0, t=None): return np.frombuffer(ff(*(['-f', 'f32le', '-ar', '44100', '-ac', '2'] if raw else []), '-i', p, '-ss', ss, *(['-t', t] if t else []), '-f', 'f32le', '-ac', 2, '-ar', SR, '-').stdout, np.float32).reshape(-1, 2).copy()
at, t = {}, 0.
for n, s, l in SHOTS: at[n] = t; t += l - X
END = t + X
def fade(x, a, b):
    na, nb = round(a * SR), round(b * SR); x[:na] *= np.sin(np.linspace(0, np.pi / 2, na))[:len(x), None]; x[-nb:] *= np.cos(np.linspace(0, np.pi / 2, nb))[-len(x):, None]; return x
def sound():
    mix = np.zeros((round(END * SR), 2), np.float32)
    def lay(x, t, g): i = round(t * SR); x = x[:max(0, len(mix) - i)]; mix[i:i + len(x)] += x * db(g)
    for k, (n, s, l) in enumerate(SHOTS):
        x = load(f'{R}/assets/film/intro.mp4', False, s, l) if n == 'NAME' else load(f'{D}/{n}.f32', True, s, l); lay(fade(x, X if k else .6, X if n != 'NAME' else .8), at[n], -2 if n == 'NAME' else 0)
    for m, s, a, b, g in MUSIC: lay(fade(load(f'{R}/assets/music/{m}.mp3', False, s, at[b] - at[a] + 1.6), 1.6, 1.8), at[a], g)
    p = D + '/mix.f32'; mix.tofile(p); a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', p]; g = 0; lim = lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000'
    for _ in range(3): g += -17 - float(ff('-nostats', *a, '-af', lim(g) + ',ebur128', '-f', 'null', '-').stderr.decode().rsplit('I:', 1)[1].split('LUFS')[0])
    ff(*a, '-af', lim(g), '-c:a', 'pcm_s24le', D + '/sound.wav'); print('gain %.1f' % g, re.sub(r'\s+', ' ', ff('-nostats', '-i', D + '/sound.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode().rsplit('Summary:', 1)[1]))
def picture():
    from join import soft, final
    n = soft([(['-i', f'{R}/assets/film/intro.mp4' if n == 'NAME' else f'{D}/{n}.mp4'], s, l, '') for n, s, l in SHOTS], X, D + '/joined.mkv', D + '/parts'); assert abs(n - END) < .05, (n, END)
    final(D + '/joined.mkv', D + '/sound.wav', OUT, END, f'fade=t=in:d=0.6,fade=t=out:st={END - .7:.2f}:d=0.7', D)
print('length', round(END, 1), {k: round(q, 1) for k, q in at.items()})
if __name__ == '__main__': sound(); ONLY == 'sound' or picture()
