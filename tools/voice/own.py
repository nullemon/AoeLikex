"""A recording by a human narrator becomes a file of the game.

    python3 tools/voice/own.py <recording.wav> [name]     name as in the reading script, for example haldighati_1; without it the file's own name counts
    ... --text "words that are spoken" --out <folder>     a trial: nothing in the game is touched

Cuts the silence at both ends, takes away rumble and a little steady hiss, evens loud and soft words slightly, levels to -18 LUFS with peaks below -1.5 dB, finds where
each sentence begins, and writes assets/voice/stories/<name>.mp3 with its entry in stories.json, marked "own". tell.py never speaks over such a recording.
It does not choose between repeated takes: cut slips out first. needs numpy, scipy, ffmpeg, node.
"""
import argparse, json, os, re, subprocess
import numpy as np
from scipy.signal import butter, lfilter, sosfilt
import tell as t

SR = t.SR


def read(path):
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
    if (np.abs(y) > .995).sum() > 20: print('WARNING: the recording is overdriven in places; record again a little further from the microphone')
    return y


def loud(y):  # in dB, 100 values a second
    n = len(y) // 240; return 20 * np.log10(np.sqrt((y[:n * 240].reshape(n, 240) ** 2).mean(1)) + 1e-7)


def clean(y):
    y = sosfilt(butter(2, 65, 'high', fs=SR, output='sos'), y); e = loud(y); floor = np.percentile(e, 5); voice = np.percentile(e, 90); print(f'voice {voice - floor:.0f} dB above the noise of the room')
    if voice - floor < 25: print('WARNING: much noise in the room; record again in a quieter place if you can')
    if -75 < floor and voice - floor < 55:  # steady hiss: down by 8 dB at most, so that the voice keeps its breath
        y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'afftdn=nr=8:nf={max(-80, min(-20, floor)):.0f}', '-f', 'f32le', '-'], input=y.astype('<f4').tobytes(), capture_output=True, check=True).stdout, '<f4').astype(float)
    e = loud(y); on = np.flatnonzero(e > max(np.percentile(e, 5) + 12, e.max() - 38)); y = y[max(0, on[0] * 240 - 960):on[-1] * 240 + 6000].copy()
    y = y / np.sqrt((y[np.abs(y) > np.abs(y).max() * .05] ** 2).mean()) * .1
    e = np.sqrt(np.maximum(1e-8, sosfilt(butter(1, 5, 'low', fs=SR, output='sos'), y * y))); g = np.clip((np.maximum(e, .03) / .09) ** -.2, .7, 1.25); y = y * lfilter([.002], [1, -.998], g, zi=[.998 * g[0]])[0]
    k = 480; y[:k] *= np.linspace(0, 1, k); y[-2400:] *= np.linspace(1, 0, 2400); return y


def begins(y, rows):
    """The sentences lie between the longest rests, each about as long as its words need."""
    e = loud(y); q = e < e.max() - 32; d = np.flatnonzero(np.diff(np.r_[0, q, 0])).reshape(-1, 2) / 100; end = len(y) / SR; d = d[(d[:, 1] - d[:, 0] > .12) & (d[:, 0] > .1) & (d[:, 1] < end - .1)]
    if len(d) < len(rows) - 1: raise SystemExit(f'only {len(d)} rests found for {len(rows)} sentences: leave a clear breath after each sentence')
    size = np.array([len(re.sub(r"[^a-z]", '', r.lower())) + 3 for r in rows], float); size = np.cumsum(size / size.sum())  # where the text says each sentence ends
    talk = np.cumsum(np.r_[0, d[:, 1] - d[:, 0]]); said = (d[:, 0] - talk[:-1]) / (end - talk[-1])  # the same, in time without the rests
    n, m = len(rows) - 1, len(d); best = np.full((n + 1, m + 1), 1e9); best[0] = 0; back = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        for j in range(i, m + 1):
            here = best[i - 1, j - 1] + (abs(said[j - 1] - size[i - 1]) * 12) ** 2 - 1.2 * min(1.2, d[j - 1, 1] - d[j - 1, 0]); best[i, j], back[i, j] = min((best[i, j - 1], 0), (here, 1))
    at, i, j = [], n, m
    while i:
        if back[i, j]: at.append(d[j - 1, 1]); i -= 1
        j -= 1
    return [0.0] + [round(float(a) - .03, 2) for a in reversed(at)]


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('wav'); p.add_argument('name', nargs='?'); p.add_argument('--text'); p.add_argument('--out'); a = p.parse_args()
    name = a.name or os.path.splitext(os.path.basename(a.wav))[0]; trial = a.text is not None or a.out
    if trial and not a.out: raise SystemExit('a trial needs --out <folder>')
    text = a.text if a.text is not None else t.texts().get(name)
    if not text: raise SystemExit(f'there is no text called {name}')
    rows = t.sentences(text); y = clean(read(a.wav)); at = begins(y, rows); y = t.level(y); words = sum(len(r.split()) for r in rows); pace = words / (len(y) / SR) * 60
    if not 95 < pace < 190: print(f'WARNING: {pace:.0f} words a minute is unusual: is it the right text, is a sentence missing or said twice?')
    out = a.out or t.OUT; os.makedirs(out, exist_ok=True); t.write(os.path.join(out, name + '.mp3'), y, '64k'); book = os.path.join(out, 'stories.json')
    B = json.load(open(book)) if os.path.exists(book) else {}; B[name] = {'s': round(len(y) / SR, 2), 'at': at, 'say': rows, 'key': 'own', 'own': True}
    json.dump(dict(sorted(B.items())), open(book, 'w'), ensure_ascii=False, indent=1)
    print(f'{name}: {len(y) / SR:.1f} s, {pace:.0f} words a minute, {t.loudness(y):.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dB'); [print(f'  {b:6.2f}  {r}') for b, r in zip(at, rows)]
