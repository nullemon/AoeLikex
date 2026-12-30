"""Joins the shots of rain.cjs (SCENE=quiet_scene.js) into the quiet rain film (docs/next-work-20-films.md, 1).

    python3 tools/film/quiet_cut.py <folder with the shots> <out.mp4> [sound|look]

Slow dissolves only. Under every shot lies its own sound as the game played it; a few of the game's other sounds are laid beside it, only made softer, never changed: the smith, the cart, the well, frogs, birds, far thunder.
No music, no voice. The name stands over the last four seconds. Loudness about -20 LUFS, no peak over -3 dB."""
import os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
D, OUT = sys.argv[1:3]; ONLY = (sys.argv + [''])[3]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SR, X = 48000, 1.5
SHOTS = [('evening', 13), ('grass', 11), ('well', 11), ('boat', 13), ('drops', 11), ('puddle', 12), ('street', 12), ('buffalo', 11), ('roofs', 11), ('storm', 13), ('shelter', 11), ('easing', 11), ('clear', 14), ('name', 13)]
at, t = {}, 0.
for n, l in SHOTS: at[n] = t; t += l - X
END = t + X; db = lambda g: 10 ** (g / 20); ff = lambda *a, **k: subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], check=True, capture_output=True, **k)
def load(p, raw=False): return np.frombuffer(ff(*(['-f', 'f32le', '-ar', '44100', '-ac', '2'] if raw else []), '-i', p, '-f', 'f32le', '-ac', 2, '-ar', SR, '-').stdout, np.float32).reshape(-1, 2).astype(np.float64)
def pan(x, p): a = (p + 1) * np.pi / 4; return x * np.array([np.cos(a), np.sin(a)]) * 1.414 if p else x
mix = np.zeros((round(END * SR), 2)); say = []
def lay(x, t, g, p=0, fi=0., fo=0.):
    x = pan(x.copy(), p); i = round(t * SR); x = x[:max(0, len(mix) - i)]
    if fi: n = min(len(x), round(fi * SR)); x[:n] *= np.sin(np.linspace(0, np.pi / 2, n))[:, None]
    if fo: n = min(len(x), round(fo * SR)); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]
    mix[i:i + len(x)] += x * db(g)
def long(name, t0, t1, g, fi, fo, p=0):   # a bed that lasts longer than its take: the rounds overlap by three seconds, so that no seam is heard
    x = load(f'{R}/assets/sound/{name}.mp3'); n = round((t1 - t0) * SR); o = 3 * SR; y = np.zeros((n + len(x), 2)); i = 0; w = np.sin(np.linspace(0, np.pi / 2, o))[:, None]
    while i < n: q = x.copy(); (i > 0) and q.__setitem__(slice(0, o), q[:o] * w); q[-o:] *= w[::-1]; y[i:i + len(q)] += q; i += len(q) - o
    lay(y[:n], t0, g, p, fi, fo)
def apart():
    """Every shot was played from its own beginning, so the same takes (village, rain, wind) lie under each of them at the same place: heard one after the other that is a loop. What was already heard in the shots
    before is found (least squares, half a second at a time) and taken out, so that of each shot only its own events are left; village, river, wind and rain are laid once, unbroken, under the whole film (sound)."""
    S = {n: load(f'{D}/{n}.f32', True) for n, _ in SHOTS}; h = SR // 2; w = np.hanning(2 * h)[:, None]; w0 = w.copy(); w0[:h] = 1; out = {}; names = list(S)
    for k, n in enumerate(names):
        x = S[n]; y = x.copy()
        for i in range(0, len(x) - 2 * h + 1, h):
            Q = [S[q][i:i + 2 * h].ravel() for j, q in enumerate(names) if j != k and (j < k or k < 2) and len(S[q]) >= i + 2 * h and (S[q][i:i + 2 * h] ** 2).mean() > 1e-9]
            if not Q: continue
            Q = np.stack(Q, 1); c = np.linalg.solve(Q.T @ Q + 1e-4 * np.trace(Q.T @ Q) / Q.shape[1] * np.eye(Q.shape[1]), Q.T @ x[i:i + 2 * h].ravel()); y[i:i + 2 * h] -= (Q @ c).reshape(-1, 2) * (w0 if i == 0 else w)
        f = lambda q: 10 * np.log10((q ** 2).mean() + 1e-12); print(f'{n:8} whole {f(x):.0f} dB, its own events {f(y):.0f}'); out[n] = y
    return out
def sound():
    S = apart(); long('village_1', 0, at['drops'] + 9, GAIN['village'], 3, 9); long('village_2', at['easing'], END, GAIN['village'], 9, 4)
    long('rain_drops_1', at['drops'] + .5, at['street'] + 4, GAIN['rain'] - 2, 5, 9); long('rain_patter_1', at['puddle'] - 2, at['clear'] - 3, GAIN['rain'], 12, 10, -.25); long('rain_hush_1', at['street'], at['easing'] + 6, GAIN['rain'] - 1, 14, 12, .25); long('rain_drops_1', at['easing'] - 2, at['clear'] + 5, GAIN['rain'] - 3, 5, 8)
    for k, (n, l) in enumerate(SHOTS): lay(S[n][:round(l * SR)], at[n], 0, 0, X if k else 2.5, X if k < len(SHOTS) - 1 else 4)
    one = {}
    def put(name, t, g, p=0): x = one.get(name); x = one[name] = load(f'{R}/assets/sound/{name}.mp3') if x is None else x; lay(x, t, g, p, .004, .05)
    r = np.random.default_rng(5); G = GAIN
    long('wind_1', 0, at['drops'] + 6, G['wind'], 3, 6); long('wind_2', at['clear'] - 2, END, G['wind'] - 3, 5, 5)
    long('river_1', at['boat'] - 2, at['puddle'] + 1, G['river'], 3, 3); long('river_2', at['buffalo'] - 1, at['roofs'] + 1.5, G['river'] - 2, 2.5, 2.5); long('river_1', at['name'], END, G['river'] - 3, 4, 5)
    t = at['well'] + .6                                   # the smith, a little way off: three or four blows and a rest
    for k in range(4):
        for j in range(3 + k % 2): put(f'hammer_{1 + (j + k) % 3}', t, G['smith'] - r.uniform(0, 3), .45); t += r.uniform(.62, .74)
        t += r.uniform(1.0, 1.5)
    for t in (at['grass'] + 3.1, at['grass'] + 6.9): put('creak_1', t, G['cart'], -.35)          # the cart
    for t in (at['well'] + 4.6, at['well'] + 8.0): put('creak_2', t, G['cart'] - 5, .15)           # the windlass of the well
    lay(load(f'{R}/assets/sound/river_2.mp3')[:round(2.6 * SR)], at['well'] + 6.3, G['river'] + 7, .15, .5, 1.6)   # water is poured
    for n, t, g, p in (('koel_1', 3.2, 0, .5), ('dove_1', 7.4, -3, -.5), ('koel_2', 14.6, -4, .55), ('bulbul_1', 18.7, -3, -.3), ('dove_1', 27.5, -5, -.5), ('koel_1', at['clear'] + 4.4, -5, .55), ('bulbul_1', at['clear'] + 7.9, -3, -.45), ('dove_1', at['clear'] + 10.6, -4, .2), ('koel_2', at['name'] + 2.6, -4, -.5), ('bulbul_1', at['name'] + 6.0, -4, .4)): put(n, t, G['birds'] + g, p)
    for a, b in ((at['puddle'] + 4, at['roofs'] + 2), (at['shelter'] + 2, at['clear'] + 6)):          # frogs, now left, now right, never at one beat
        t = a
        while t < b:
            p = r.uniform(-.7, .7); s = r.uniform(-6, 0)
            for j in range(r.integers(2, 5)): put(f'frog_{r.integers(1, 4)}', t, G['frog'] + s, p); t += r.uniform(.62, .95)
            t += r.uniform(1.6, 4.2)
    long('crickets_1', at['street'], at['clear'] + 3, G['cricket'], 8, 9)
    for n, t, g, p in (('thunder_2', at['drops'] + 2.0, -9, -.4), ('thunder_1', at['street'] + 6.0, -5, .4), ('thunder_2', at['storm'] + 5.2, -1, -.2), ('thunder_1', at['shelter'] + 5.5, -8, .5)): lay(load(f'{R}/assets/sound/{n}.mp3'), t, G['thunder'] + g, p, .5, 2.5)
    mix[:] -= mix.mean(0); w = D + '/mix.f32'; mix.astype(np.float32).tofile(w); a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', w]; g = 0.
    lufs = lambda f: float(ff('-nostats', *a, '-af', f + ',ebur128=peak=true', '-f', 'null', '-').stderr.decode().rsplit('I:', 1)[1].split('LUFS')[0])
    chain = lambda g: f'volume={g:.2f}dB,alimiter=limit=0.63:attack=8:release=200:level=false'
    for _ in range(3): g += -20 - lufs(chain(g))
    ff(*a, '-af', chain(g), '-c:a', 'pcm_s24le', D + '/sound.wav'); e = ff('-nostats', '-i', D + '/sound.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode().rsplit('Summary:', 1)[1]; print('gain %.1f' % g, re.sub(r'\s+', ' ', e))
# how loud each lies beside the sound of the shots (dB on the take)
GAIN = dict(village=0, rain=-4, wind=-6, river=-3, smith=-25, cart=-19, birds=-8, frog=-12, cricket=-7, thunder=-6)
def name():
    """The name as the opening film shows it: the carved gold letters, the line below, a soft shadow."""
    im = Image.new('RGBA', (1920, 1080)); T = Image.open(f'{R}/assets/ui/title.png').convert('RGBA'); T = T.crop(T.getbbox()); G = Image.open(f'{R}/docs/continue/pictures/gameby.png').convert('RGBA'); G = G.crop(G.getbbox())
    T = T.resize((1240, round(T.height * 1240 / T.width)), Image.LANCZOS); G = G.resize((400, round(G.height * 400 / G.width)), Image.LANCZOS); y = 400; im.alpha_composite(T, ((1920 - T.width) // 2, y)); im.alpha_composite(G, (760, y + T.height + 34))
    a = im.getchannel('A'); q = lambda r, k: np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(r)), float) / 255 * k, 0, 1); d = 1 - (1 - .72 * q(80, 2.4)) * (1 - .8 * np.roll(q(4, 1.6), (4, 2), (0, 1))); s = Image.fromarray((np.dstack([np.full_like(d, 26 / 255), np.full_like(d, 14 / 255), np.full_like(d, 6 / 255), d]) * 255).astype(np.uint8), 'RGBA'); s.alpha_composite(im); s.save(D + '/title.png')
WARM = dict(evening=1, grass=.9, well=.9, boat=.7, drops=.25, clear=.7, name=1)      # evening light, and again when the rain is over
def picture():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'films20')); from join import soft, final
    def warm(s):  # the warmer light as a table of colours: the same as the filter colorbalance, ten times quicker
        w = WARM.get(s, 0); f = f'{D}/warm_{s}.cube'
        if not w: return ''
        q = np.frombuffer(ff('-f', 'lavfi', '-i', 'haldclutsrc=6', '-vf', f"format=gbrp,colorbalance=rs={.02 * w:.3f}:bs={-.02 * w:.3f}:rm={.05 * w:.3f}:gm={.012 * w:.3f}:bm={-.045 * w:.3f}:rh={.05 * w:.3f}:gh={.015 * w:.3f}:bh={-.05 * w:.3f},format=rgb24", '-frames:v', 1, '-f', 'rawvideo', '-').stdout, np.uint8).reshape(-1, 3) / 255
        open(f, 'w').write('LUT_3D_SIZE 36\n' + '\n'.join('%.5f %.5f %.5f' % tuple(c) for c in q) + '\n'); return f'format=gbrp,lut3d={f}'
    n = soft([(['-i', f'{D}/{s}.mkv'], 0, l, warm(s)) for s, l in SHOTS], X, D + '/plain.mkv', D + '/parts'); assert abs(n - END) < .03, (n, END)
    mid = D + '/joined.mkv'; t0 = END - 6
    ff('-ss', f'{t0:.4f}', '-i', D + '/plain.mkv', '-loop', 1, '-framerate', 60, '-t', 6, '-i', D + '/title.png', '-filter_complex', '[1:v]format=rgba,fade=t=in:st=.6:d=1.4:alpha=1[w];[0:v]setpts=PTS-STARTPTS[b];[b][w]overlay=0:0:format=auto:shortest=1,fade=t=out:st=4.8:d=1.2,format=yuv420p[o]', '-map', '[o]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 11, D + '/end.mkv')
    ff('-i', D + '/plain.mkv', '-i', D + '/end.mkv', '-filter_complex', f'[0:v]trim=end={t0:.4f},fade=t=in:d=1.8,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[o]', '-map', '[o]', '-r', 60, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 11, mid)
    final(mid, D + '/sound.wav', OUT, END, 'null', D, size=86e6)
print('length', END, {k: round(q, 1) for k, q in at.items()})
if __name__ == '__main__':
    name()
    if ONLY == 'look': sys.exit()
    sound(); ONLY == 'sound' or picture()
