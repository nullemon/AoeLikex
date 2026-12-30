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
def sound():
    for k, (n, l) in enumerate(SHOTS): lay(load(f'{D}/{n}.f32', True)[:round(l * SR)], at[n], 0, 0, X if k else 2.5, X if k < len(SHOTS) - 1 else 4)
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
GAIN = dict(wind=-13, river=-11, smith=-32, cart=-28, birds=-13, frog=-19, cricket=-12, thunder=-10)
def name():
    """The name as the opening film shows it: the carved gold letters, the line below, a soft shadow."""
    im = Image.new('RGBA', (1920, 1080)); T = Image.open(f'{R}/assets/ui/title.png').convert('RGBA'); T = T.crop(T.getbbox()); G = Image.open(f'{R}/docs/continue/pictures/gameby.png').convert('RGBA'); G = G.crop(G.getbbox())
    T = T.resize((1240, round(T.height * 1240 / T.width)), Image.LANCZOS); G = G.resize((400, round(G.height * 400 / G.width)), Image.LANCZOS); y = 400; im.alpha_composite(T, ((1920 - T.width) // 2, y)); im.alpha_composite(G, (760, y + T.height + 34))
    a = im.getchannel('A'); q = lambda r, k: np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(r)), float) / 255 * k, 0, 1); d = 1 - (1 - .72 * q(80, 2.4)) * (1 - .8 * np.roll(q(4, 1.6), (4, 2), (0, 1))); s = Image.fromarray((np.dstack([np.full_like(d, 26 / 255), np.full_like(d, 14 / 255), np.full_like(d, 6 / 255), d]) * 255).astype(np.uint8), 'RGBA'); s.alpha_composite(im); s.save(D + '/title.png')
WARM = dict(evening=1, grass=.9, well=.9, boat=.7, drops=.25, clear=.7, name=1)      # evening light, and again when the rain is over
def picture():
    v, last, n = '', None, len(SHOTS)
    for k, (s, l) in enumerate(SHOTS):
        w = WARM.get(s, 0); g = f"colorbalance=rs={.02 * w:.3f}:bs={-.02 * w:.3f}:rm={.05 * w:.3f}:gm={.012 * w:.3f}:bm={-.045 * w:.3f}:rh={.05 * w:.3f}:gh={.015 * w:.3f}:bh={-.05 * w:.3f}," if w else ''
        v += f"[{k}:v]trim=duration={l},setpts=PTS-STARTPTS,{g}fps=60,settb=1/60,format=yuv420p[p{k}];"
        if k: v += f"[{last}][p{k}]xfade=transition=fade:duration={X}:offset={at[s]:.3f}[x{k}];"
        last = f'x{k}' if k else 'p0'
    v += f"[{last}]fade=t=in:d=1.8[b];[{n}:v]format=rgba,fade=t=in:st={END - 5.4:.2f}:d=1.4:alpha=1[w];[b][w]overlay=0:0:format=auto:shortest=1,fade=t=out:st={END - 1.2:.2f}:d=1.2,format=yuv420p[o]"
    src = sum((['-i', f'{D}/{s}.mkv'] for s, _ in SHOTS), []) + ['-loop', 1, '-framerate', 60, '-t', END, '-i', D + '/title.png']; col = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']; mid = D + '/joined.mkv'
    ff(*src, '-filter_complex', v, '-map', '[o]', '-t', END, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 11, *col, mid); rate = min(9000, int(86e6 * 8 / END / 1000) - 200)
    for p in (1, 2): ff('-i', mid, *(['-i', D + '/sound.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ar', 48000] if p == 2 else ['-an']), '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', f'{rate}k', '-maxrate', f'{rate * 2}k', '-bufsize', f'{rate * 3}k', '-g', 120, '-pix_fmt', 'yuv420p', *col, '-pass', p, '-passlogfile', D + '/pass', '-t', END, *(['-movflags', '+faststart', OUT] if p == 2 else ['-f', 'null', '-']))
    print(OUT, os.path.getsize(OUT) / 1e6, 'MB', rate, 'kbit')
print('length', END, {k: round(q, 1) for k, q in at.items()})
if __name__ == '__main__':
    name()
    if ONLY == 'look': sys.exit()
    sound(); ONLY == 'sound' or picture()
