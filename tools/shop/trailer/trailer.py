"""The soundtrack of the Steam trailer. python3 trailer.py  (needs tmp/score.f32 from tools/film/teaser2/score.py, new/ from clean_sounds.py)
Music, narrator and single effects: the lines of cut.py `sound()`, unchanged but for market_1 and charge_1 (from new/). In place of the recorded game sound: the hand-laid table SHOTS.
The layer of each shot is set so that everything that is not music is as loud there as it was in the old film (rest.py measured that)."""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import tier, clean_sounds as K
from rest import rest
A = '/home/user/AoeLikex/assets/'; OLD = '../show/age-of-india-teaser-2.mp4'; OUT = 'age-of-india-steam-trailer.mp4'; SR = 48000; END = 141; N = END * SR // 2
db = lambda x: 10 ** (x / 20); R = np.random.default_rng(5); USED = {}
NEW = set(f[:-4] for f in os.listdir('new') if f.endswith('.mp3')); BAD = {n for n, v in tier.ROW.items() for t, r, w in v if set(r) & tier.D}
def path(f):
    if f in NEW: return f'new/{f}.mp3'
    assert f.rsplit('_', 1)[0] not in BAD, f; return A + f'sound/{f}.mp3'
def load(p, ss=0, t=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def edge(x, a=.03, b=.05): na, nb = int(a * SR), int(b * SR); x[:na] *= np.linspace(0, 1, na)[:, None]; x[-nb:] *= np.linspace(1, 0, nb)[:, None]; return x
def note(f, t, what): USED.setdefault(f, []).append((t, what))
music = np.zeros((N, 2)); talk = np.zeros((N, 2)); single = np.zeros((N, 2)); tt = np.arange(N) / SR
def lay(to, x, t, g=0): i = int(t * SR); x = x[:max(0, N - i)]; to[i:i + len(x)] += x * db(g)
m = np.fromfile('tmp/score.f32', np.float32).reshape(-1, 2)[:N]; duck = np.interp(tt, [0, 28.3, 28.6, 32.4, 32.9, 99], [0, 0, -5, -5, 0, 0]); lay(music, m * db(duck)[:, None], 0)
def say(story, k, t, g, more=0.):
    s = json.load(open(A + f'story/voice/{story}.json')); e = (s['s'] + [s['d']])[k + 1]; lay(talk, edge(load(A + f'voice/stories/{story}.mp3', max(0, s['s'][k] - .04), e - s['s'][k] - .04 + more), .02, .06), t, g); note(f'voice/stories/{story}', t, f'narrator, sentence {k}')
say('pavankhind_story', 7, 28.4, 3.5); say('pavankhind_story', 8, 37.25, 4.5); say('narrai_story', 4, 60.0, 4.5)
def snd(f, a, d, t, g, fi=.4, fo=.5): lay(single, edge(load(path(f), a, d), fi, fo), t, g); note(f, t, 'single')
snd('river_1', 0, 7.2, 0, -10, .8, 1.); snd('village_1', 0, 5, 4, -14, .6, 1.); snd('market_1', 0, 3, 16.8, -14); snd('alarm_1', 0, 4, 26., 1, .005, .4); snd('wind_1', 0, 12, 27.6, -13, .8, .4); snd('wind_2', 0, 2.1, 36.95, -6, .1, .05)
snd('horse_neigh_1', 0, 2, 33.1, -13, .01); snd('charge_1', 0, 3, 38.9, -7, .01); snd('elephant_trumpet_2', 0, 2.5, 42.9, -9, .01)
snd('rain_hush_1', 0, 8.1, 47., -14, .05, .1); snd('thunder_near_1', 0, 5, 48.1, -7, .02, 1.); snd('thunder_2', 0, 4, 50.6, -9, .02, 1.)
# ---- the layer. (sound, second of the film, dB, place -1 left .. 1 right, how far: low pass in Hz)
def march(secs, n, rate, soft):  # many feet, nearly in step: computed
    K.R[0] = np.random.default_rng(int(secs * 100) + n); y = K.Z(secs * K.SR); t = 0
    while t < secs:
        for j in range(n): u = t + K.R[0].normal(0, .045) + .02; 0 < u < secs - .1 and K.put(y, K.bank(K.thump(K.U(110, 190), 80, .09, .018)) * .5 + K.bank(K.grains(.09 * K.SR, K.when(14, 0, .08, .15, 3), 500, 5000)) * .5, u, K.U(-9, 0))
        t += rate
    return K.lp(y, soft)
SHOTS = {
 'dawn': (4, 7, -40, [('koel_1', 4.35, -4, -.5, 7000), ('cow_2', 4.9, -6, .4, 2500), ('dove_2', 5.5, -2, .3, 5000), ('hen_1', 5.95, -6, .1, 4000), ('goat_1', 6.35, -9, -.3, 3500)]),
 'ages': (7, 17, -38.5, [('hen_2', 7.3, -6, .2, 4000), ('chop_1', 7.9, -3, -.2, 5000), ('chop_2', 8.35, -3, -.2, 5000), ('chop_3', 8.8, -2, -.2, 5000), ('built_1', 9.35, -3, .3, 5000), ('pick_1', 10.1, -8, -.4, 6000), ('chop_1', 10.55, -4, .4, 5000), ('pick_2', 10.95, -8, -.4, 6000), ('built_2', 11.4, -2, -.1, 5000), ('pick_3', 12.05, -8, .3, 6000), ('chop_2', 12.4, -4, -.4, 5000), ('pick_1', 12.85, -7, .3, 6000), ('built_3', 13.3, -2, .3, 5000), ('chop_3', 14.05, -4, 0, 5000), ('pick_2', 14.45, -7, -.3, 6000), ('pick_3', 14.95, -7, .4, 6000), ('built_1', 15.35, -3, -.2, 5000), ('parakeet_1', 15.9, -8, .5, 7000)]),
 'market': (17, 19, -38.5, [('coins_1', 17.25, 0, .2, 9000), ('hen_3', 17.8, -5, -.5, 4000), ('coins_3', 18.2, -1, -.2, 9000), ('goat_3', 18.1, -9, .5, 3500)]),
 'fields': (19, 21, -38.5, [('hoe_1', 19.12, -2, -.2, 7000), ('hoe_2', 19.5, -4, .2, 6000), ('hoe_3', 19.95, -2, -.05, 7000), ('hoe_1', 20.35, -5, .35, 6000), ('cow_3', 19.35, 2, .5, 3000), ('parakeet_2', 20.1, -7, -.6, 7000)]),
 'city': (23, 26, -41, [('market_2', 23, 3, 0, 2500, 3.), ('dove_1', 23.5, -4, -.4, 5000), ('peacock_1', 24.35, -6, .5, 5000), ('crow_1', 25.2, -9, -.6, 5000)]),
 'beacon': (26, 28, -40, [('fire_1', 26.9, 4, -.2, 2500, 1.1)]),
 'host': (28, 32, -36, [('MARCH', 28, 0, 0, 2500, 4., 7, .52), ('elephant_rumble_1', 28.8, -6, .4, 3000), ('horse_snort_1', 30.6, -11, -.5, 4000), ('elephant_rumble_2', 30.9, -9, -.3, 3000)]),
 'ranks': (32, 33, -36, [('MARCH', 32, 0, 0, 3500, 1., 6, .5), ('horse_snort_2', 32.35, -7, .5, 6000)]),
 'form': (35, 37, -40, [('MARCH', 35, 0, 0, 5000, 2., 8, .5), ('horse_snort_3', 35.5, -6, -.5, 6000), ('elephant_rumble_3', 35.2, -8, .4, 3000)]),
 'stand': (37, 39, -42, [('horse_snort_2', 37.1, -4, .5, 5000), ('horse_snort_1', 38.5, -4, -.5, 5000)]),
 'charge': (39, 41, -28, [('charge_2', 39.05, 0, -.5, 7000), ('charge_3', 39.1, 0, .5, 7000), ('MARCH', 39, 1, 0, 5000, 2., 14, .27), ('elephant_rumble_3', 39.6, -5, .2, 4000)]),
 'horse': (41, 42, -30.5, [('sword_1', 41.05, -3, -.1, 12000), ('shield_1', 41.17, -4, .2, 9000), ('charge_3', 41, -8, .1, 5000), ('spear_1', 41.34, -6, .3, 12000), ('sword_3', 41.52, -4, -.3, 12000), ('horse_neigh_1', 41.3, -4, -.2, 9000, .7), ('stab_1', 41.63, -3, .1, 9000), ('shield_2', 41.76, -5, -.3, 9000)]),
 'clash': (42, 43, -32, [('sword_2', 42.03, -3, -.3, 12000), ('shield_3', 42.16, -4, .15, 9000), ('spear_2', 42.3, -6, .4, 12000), ('sword_1', 42.45, -4, .2, 12000), ('stab_2', 42.55, -3, -.1, 9000), ('arrowhit_1', 42.68, -3, .4, 9000), ('sword_3', 42.74, -4, -.35, 12000), ('shield_1', 42.86, -5, .1, 9000)]),
 'tusks': (43, 44, -30.5, [('tusk_1', 43.08, 0, .1, 9000), ('sword_2', 43.25, -7, -.4, 9000), ('elephant_rumble_3', 43.1, -4, .1, 5000), ('tusk_3', 43.42, 0, .2, 9000), ('shield_2', 43.55, -5, -.2, 9000), ('stab_3', 43.63, -4, 0, 9000), ('tusk_2', 43.7, 0, -.1, 9000)]),
 'siege': (44, 47, -32.5, [('fire_1', 44, 1, .2, 2500, 3.), ('ram_1', 44.25, 2, 0, 9000), ('shoot_1', 44.5, -7, -.5, 9000), ('arrowwall_1', 44.8, -9, .2, 9000), ('ram_2', 45.1, 2, .1, 9000), ('shoot_2', 45.4, -7, -.6, 9000), ('elephant_trumpet_1', 45.35, -8, -.2, 5000), ('arrowshield_2', 45.7, -9, .3, 9000), ('ram_3', 45.95, 3, 0, 9000), ('arrowwall_3', 46.3, -9, -.1, 9000), ('shoot_3', 46.3, -8, -.4, 9000), ('elephant_rumble_2', 45.6, -4, .3, 4000), ('ram_1', 46.62, 1, .1, 9000)]),
 'night': (49, 53, -31, [('rain_drops_1', 49, 0, 0, 9000, 4.), ('charge_2', 49.05, 0, -.4, 3500), ('sword_1', 49.6, -7, .1, 7000), ('shield_2', 49.95, -7, .3, 6000), ('sword_3', 50.3, -8, -.2, 7000), ('charge_3', 50.4, -2, .5, 3500), ('spear_3', 50.75, -9, .2, 7000), ('shoot_1', 51., -8, .5, 7000), ('sword_2', 51.2, -7, 0, 7000), ('arrowground_1', 51.4, -8, -.3, 7000), ('stab_1', 51.6, -6, .1, 6000), ('sword_1', 51.95, -7, .3, 7000), ('shield_3', 52.2, -6, -.1, 6000), ('horse_snort_3', 52.1, -8, -.5, 5000), ('sword_3', 52.6, -6, .2, 8000), ('arrowshield_1', 52.8, -9, -.2, 7000)]),
 'nightnear': (53, 55, -30, [('rain_drops_1', 53, 0, 0, 9000, 2.), ('sword_2', 53.04, -4, -.2, 11000), ('shield_1', 53.2, -4, .2, 9000), ('stab_3', 53.38, -3, .4, 9000), ('sword_1', 53.55, -5, .3, 11000), ('shoot_2', 53.6, -7, .6, 9000), ('spear_1', 53.78, -6, -.3, 11000), ('arrowhit_2', 53.9, -3, -.2, 9000), ('horse_neigh_1', 53.7, -9, -.6, 5000, .9), ('sword_3', 54.05, -4, .05, 11000), ('horsefall_2', 53.75, -3, -.5, 8000), ('shield_2', 54.28, -4, .35, 9000), ('stab_2', 54.45, -3, -.1, 9000), ('sword_2', 54.6, -5, .2, 11000), ('arrowground_3', 54.7, -6, .5, 9000)])}
def layer(name):
    a, b, target, ev = SHOTS[name]; n = int((b - a) * SR); y = np.zeros((n, 2))
    for f, t, g, pan, far, *o in ev:
        if f == 'MARCH': x = march(*o, far); x = np.interp(np.arange(int(len(x) * SR / K.SR)) * K.SR / SR, np.arange(len(x)), x); x = x / np.sqrt((x ** 2).mean()) * db(-24); note('(computed feet)', t, name)
        else:
            x = load(path(f), 0, o[0] if o else None).mean(1); note(f, t, name); q = K.meas(np.interp(np.arange(0, len(x), SR / K.SR), np.arange(len(x)), x))[0]; x = x * db(-20 - q)  # all takes equally loud first, then g
            k = int(.05 * SR); x[-k:] *= np.linspace(1, 0, k); k = int(.25 * SR) if f[:4] in ('fire', 'rain') else 48; x[:k] *= np.linspace(0, 1, k)
        x = sosfilt(butter(1, far, 'low', fs=SR, output='sos'), x); th = (pan * .7 + 1) * np.pi / 4; i = int((t - a) * SR); x = x[:n - i]; y[i:i + len(x)] += np.outer(x, [np.cos(th), np.sin(th)]) * 1.41 * db(g)
    h = R.standard_normal((int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / SR / .11)[:, None]; h = sosfilt(butter(1, [200, 3500], 'band', fs=SR, output='sos'), h, axis=0); h /= np.sqrt((h ** 2).sum(0)); wet = np.stack([fftconvolve(y[:, c], h[:, c])[:n] for c in (0, 1)], 1); y = y + wet * db(-11); return edge(y, .03, .05)
pw = lambda x: (x ** 2).mean(); LV = {}; game = np.zeros((N, 2))
raw, was = rest('tmp/oldmix.f32', 143, False)
for n, (a, b, target, ev) in SHOTS.items():
    y = layer(n); s = slice(int(a * SR), int(b * SR)); want = 10 ** ((target + .6) / 10); have = pw(single[s]) if n not in ('host', 'ranks', 'stand', 'beacon') else 0; add = max(want - have, want * .4); y *= np.sqrt(add / pw(y)); game[s] += y; LV[n] = (target, round(10 * np.log10(add), 1), round(10 * np.log10(have + 1e-9), 1))
mix = music + talk + single + game
i0, i1, i2 = int(65.2 * SR), int(65.6 * SR), int(66 * SR); mix[i0:i1] *= np.linspace(1, 0, i1 - i0)[:, None]; mix[i1:i2 - 40] = 0
k = int(.8 * SR); mix[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mix.astype('<f4').tofile('tmp/mix.f32'); (single + game).astype('<f4').tofile('tmp/fx.f32')
a = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'tmp/mix.f32']; lim = 'alimiter=limit=0.80:attack=3:release=80:level=false'; g = 0
for _ in range(3): g += -16 - float(subprocess.run(['ffmpeg', '-nostats', *a, '-af', f'volume={g:.2f}dB,{lim},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
print('gain', round(g, 2)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OLD, *a, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', f'volume={g:.2f}dB,{lim}', '-c:a', 'aac', '-b:a', '256k', '-t', '70.5', '-map_metadata', '-1', '-movflags', '+faststart', OUT], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', '48000', 'tmp/newmix.f32'], check=True)
_, now = rest('tmp/newmix.f32', 143, False)
for n in was: print(f'{n:10s} all {was[n][0]:6.1f} -> {now[n][0]:6.1f}   not music {was[n][2]:6.1f} -> {now[n][2]:6.1f}   music {was[n][1]:6.1f} -> {now[n][1]:6.1f}', LV.get(n, ''))
json.dump({f: v for f, v in USED.items()}, open('tmp/used.json', 'w'))

U = lambda i: 'CC0 seen on its own page' if i in tier.A else 'CC0 seen for the same person or series' if i in tier.B else '**nothing found, neither for nor against**' if i in tier.C else 'DOUBTFUL'
info = json.load(open('new/takes.json')); unk = {}; ids_all = set(); L = []
def row(f): return [i for i in next(r for t, r, w in tier.ROW[f.rsplit('_', 1)[0]] if not f.startswith('thunder_') or f.startswith('thunder_near') or r)]
for f in sorted(USED):
    when = ', '.join(f'{t:g} ({w})' for t, w in USED[f])
    if f[0] == '(': L.append(f'| {f} | {when} | computed in `trailer.py` (`march`), no recording |'); continue
    if f.startswith('voices/') or f.startswith('voice/'): L.append(f'| `assets/{f}.mp3` | {when} | the narrator, a computed voice (Kokoro-82M, Apache 2.0, docs/licences.md); no recording |'); continue
    if f in NEW: u = [x for x in info[f]['used'] if x != 'voices']; ids = sorted({i for x in u for i in row(x)}, key=int); src = '**new**, `clean_sounds.py`: computed' + (' voices of the game' if 'voices' in info[f]['used'] else '') + (', with ' + ', '.join(u) if u else ''); p = f'steamsound/new/{f}.mp3'
    else: ids = sorted(set(row(f)), key=int); src = '' if ids else 'computed, no recording' if f.rsplit('_', 1)[0] != 'peacock' else 'Pavo cristatus (call).ogg, public domain (Wikimedia Commons)'; p = f'assets/sound/{f}.mp3'
    assert not set(ids) & tier.D and set(ids) <= tier.A | tier.B | tier.C, f
    ids_all |= set(ids); [unk.setdefault(i, []).append(f) for i in ids if i in tier.C]
    L.append(f'| `{p}` | {when} | {src}{": " if src and ids else ""}{", ".join(i + ("" if i in tier.A else "*" if i in tier.B else " (?)") for i in ids)} |')
D = sorted(tier.D, key=int)
open('trailer_sounds.md', 'w').write(f"""# Every sound in age-of-india-steam-trailer.mp4
Written by `trailer.py` while it mixes, so this list is the mix. The numbers are ALL recordings that docs/sound-sources.md names for that sound (it does not say which take holds which).
Plain number: CC0 seen on the recording's own page. *: CC0 seen for other recordings of the same person or series. (?): nothing found, neither for nor against.

**Music:** `tools/film/teaser2/score.py`, computed by `tools/music/compose.py` (that file opens no recording). **Picture:** copied unchanged; the clips of the opening film are used without their sound.

**Proof:** the {len(D)} doubtful recordings are {', '.join(D)}. The {len(ids_all)} recordings in this film are {', '.join(sorted(ids_all, key=int))}. Common to both lists: {len(ids_all & tier.D)}. `trailer.py` stops if a file of a doubtful sound is asked for or a doubtful number turns up. The recorded sound of the game (`rec/*.f32`) and the sound of the old film are not in it; of the old film only its loudness per shot was measured.

**Still open:** {len(unk)} recordings of which nothing was found (not doubtful, but not confirmed): {'; '.join(i + ' in ' + ', '.join(v) for i, v in sorted(unk.items(), key=lambda q: int(q[0])))}.

| File | At second (shot) | What is in it |
|---|---|---|
""" + '\n'.join(L) + '\n')
