"""Puts recorded sounds and pieces of music into the game. Run again whenever a take is changed.

    python3 tools/sound/install.py <folder with effects/ and music/>

Effects go to assets/sound; js/takes.js then says of every take how loud it is (the loudest twentieth of a second, dB, weighted as the ear hears: A),
its highest peak (dB) and its length (s). js/audio.js works out from this how far each must be turned up or down, so files need no fixed loudness.
Music goes to assets/music; pieces.json gets the exact length of the round, the loudness (LUFS) and "whole": the end joins the beginning to the sample.
Loops are copied untouched: encoding them again would spoil the seam. Where the recordings come from: docs/sound-sources.md.
"""
import glob, json, os, re, shutil, subprocess, sys
import numpy as np
import conch, rain, tutari
from scipy.signal import bilinear, lfilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SR = 44100
# takes left out, after comparing their pictures (spectrograms) with the sounds made in code
DROP = {'egret': (1, 2, 3),    # one long even hiss, nearly the crow's: the two short croaks made in code are closer to the bird
        'kite': (1, 2, 3),     # calculated like ours, but flatter
        'buffalo': (2,),       # three calls joined with a step one can see
        'langur': (1,),        # climbs like a man playing a monkey
        'creak': (3,),         # the squeal of a door
        # two takes of each background are enough: they are the largest files. Left out: those with the hardest single knocks
        'wind': (1,), 'river': (2,), 'crickets': (3,), 'fire': (1,), 'night_forest': (1,), 'village': (3,), 'market': (3,)}
DROP |= {'rain': (1, 2, 3), 'thunder': (1, 2, 3)}  # not used as they are: tools/sound/rain.py makes softer ones of them
DROP |= {'alarm': (1, 2, 3)}  # drums and a low horn: lost in a battle. tools/sound/conch.py makes the call that is heard now, one take only
# single sounds that are changed (ffmpeg filters)
MEND = {# the hinge squeaked for 1.8 s: now the latch, a short deep groan of 0.6 s, and the thud
        'gate_open_2': 'asplit=3[a][b][c];[a]atrim=0:0.14,afade=t=out:st=0.09:d=0.05[a1];[b]atrim=0.25:0.66,asetpts=PTS-STARTPTS,asetrate=29106,aresample=44100,lowpass=1300,lowpass=1600,volume=-8dB,'
                       'afade=t=in:d=0.08,afade=t=out:st=0.38:d=0.24,adelay=90[b1];[c]atrim=start=2.10,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,lowpass=900,volume=6dB,adelay=600[c1];[a1][b1][c1]amix=inputs=3:normalize=0:duration=longest',
        'creak_1': 'atrim=0:1.72,afade=t=out:st=1.55:d=0.17',                                      # a clear whistle followed
        'elephantfall': 'highpass=f=38,lowshelf=f=60:g=-5,highshelf=f=170:g=8,alimiter=limit=0.8:level=0',  # small loudspeakers give nothing back below 150 Hz
        'elephant_rumble': 'highpass=f=36,volume=6dB,asoftclip=type=tanh:oversample=4,highshelf=f=110:g=11,alimiter=limit=0.7:level=0'}


# drum signals in which a stroke was cut in mid swing: the wave jumps from one sample to the next, and that ticks
STEPS = ('trained', 'age_', 'chapter_won')


def unstep(path, to):  # takes the jumps out: a tick of 1 ms above 5000 Hz with nothing around it shows where; what the wave jumped by is taken off after it and fades within some ms
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout); found = 0
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, n).astype(float)
    for c in range(n):
        y = x[:, c]
        for _ in range(3):  # a big one hides a small one beside it
            Y = np.fft.rfft(y); Y[np.fft.rfftfreq(len(y), 1 / SR) < 5000] = 0; h = np.fft.irfft(Y, len(y)); k = len(h) // 44; e = 10 * np.log10((h[:k * 44].reshape(k, 44) ** 2).mean(1) + 1e-12)
            hits = [i for i in range(12, k - 12) if e[i] > -64 and e[i] >= max(e[i - 1], e[i + 1]) and e[i] > max(e[i - 10:i - 2].max(), e[i + 3:i + 11].max()) + 13]
            for i in hits:
                a = i * 44 - 44; j = a + int(np.abs(y[a + 2:a + 134] - y[a:a + 132]).argmax()) + 1; before = y[j - 2] + (y[j - 2] - y[j - 8]) / 6 * 4; step = y[j + 2] - before
                m = min(1200, len(y) - j - 2); y[j + 2:j + 2 + m] -= step * np.exp(-np.arange(m) / 130) * np.linspace(1, 0, m); y[j - 2:j + 3] = np.linspace(y[j - 2], y[j + 2], 5); found += 1
            if not hits: break
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(n), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k' if n == 1 else '192k', '-map_metadata', '-1', to], input=x.astype('<f4').tobytes(), check=True); return found


def ear():  # the A curve
    f1, f2, f3, f4 = (2 * np.pi * f for f in (20.598997, 107.65265, 737.86223, 12194.217))
    den = np.polymul(np.polymul([1, 2 * f4, f4 ** 2], [1, 2 * f1, f1 ** 2]), np.polymul([1, f3], [1, f2]))
    return bilinear([f4 ** 2 * 10 ** (1.9997 / 20), 0, 0, 0, 0], den, SR)


def sound(path):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(float)


def measure(path):
    x = sound(path); y = lfilter(*ear(), x); n = SR // 20
    e = np.convolve(y * y, np.ones(n) / n)[::220].max()
    return [round(float(10 * np.log10(e + 1e-12)), 1), round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1), round(len(x) / SR, 2)]


def lufs(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1])


def effects(src):
    out = os.path.join(ROOT, 'assets', 'sound'); os.makedirs(out, exist_ok=True); table = {}
    for old in glob.glob(out + '/*.mp3'): os.remove(old)
    for f in sorted(glob.glob(src + '/effects/*.mp3')):
        take = os.path.basename(f)[:-4]; name, k = take.rsplit('_', 1)
        if int(k) in DROP.get(name, ()): continue
        all_ = table.setdefault(name, []); to = f'{out}/{name}_{len(all_) + 1}.mp3'; mend = MEND.get(take) or MEND.get(name)
        if mend: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-af', mend, '-ar', str(SR), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '96k', '-map_metadata', '-1', to], check=True)
        elif name.startswith(STEPS): unstep(f, to)
        else: shutil.copyfile(f, to)
        all_.append(measure(to))
    rain.make(src); conch.make(); tutari.make()
    for n in ('alarm', 'tutari', 'rain_hush', 'rain_patter', 'rain_drops', 'rain_gust', 'thunder', 'thunder_near'): table[n] = [measure(f) for f in sorted(glob.glob(f'{out}/{n}_[0-9].mp3'))]
    with open(os.path.join(ROOT, 'js', 'takes.js'), 'w') as o:
        o.write('// Written by tools/sound/install.py: the recorded takes in assets/sound/<name>_<1, 2, 3>.mp3. Of each: loudness (dB, as the ear hears), peak (dB), length (s).\nexport const TAKES = {\n')
        for n in table: o.write(f'  {n}: {json.dumps(table[n])},\n')
        o.write('};\n')
    print(sum(map(len, table.values())), 'takes of', len(table), 'sounds')


def music(src):
    out = os.path.join(ROOT, 'assets', 'music'); p = os.path.join(out, 'pieces.json'); info = json.load(open(p))
    for f in sorted(glob.glob(src + '/music/*.mp3')):
        k = os.path.basename(f)[:-4]; (unstep if k.startswith(STEPS) else shutil.copyfile)(f, f'{out}/{k}.mp3'); info[k] = {'loop': round(len(sound(f)) / SR, 3), 'whole': True}
    for k in info: info[k]['lufs'] = lufs(f'{out}/{k}.mp3')
    json.dump(info, open(p, 'w'), indent=1); print(len(info), 'pieces')


if __name__ == '__main__':
    effects(sys.argv[1]); music(sys.argv[1])
