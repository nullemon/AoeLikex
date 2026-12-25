"""Do the times of the narrator fit his recordings?   python3 tools/tests/voice_times.py [folder of the mp3, folder of the lists]   (needs numpy, ffmpeg)
For every list in assets/story/voice: as many sentence starts as sentences, as many word starts as words, all in order, the length right, the sentences those of the text now in the game;
and in the finished mp3 every sentence start lies in silence, with its first sound 20 to 120 ms later."""
import glob, json, os, subprocess, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'voice'))
import tell
MP3, LISTS = (sys.argv[1:] + [os.path.join(ROOT, 'assets', 'voice', 'stories'), tell.LINES][len(sys.argv) - 1:])[:2]
T, bad, seen, gaps = tell.texts(), [], 0, []
for f in sorted(glob.glob(os.path.join(LISTS, '*.json'))):
    k = os.path.basename(f)[:-5]; J = json.load(open(f, encoding='utf8')); s, w, no = J['s'], J['w'], lambda why: bad.append(f'{k}: {why}'); seen += 1
    if k not in T: no('no such text in the game'); continue
    if J['t'] != tell.written(T[k]): no('the text has changed since the recording')
    if len(s) != len(J['t']) or s[0] != 0: no(f"{len(s)} starts, {len(J['t'])} sentences")
    if len(w) != len(' '.join(J['t']).split()): no(f"{len(w)} word starts, {len(' '.join(J['t']).split())} words")
    if s != sorted(s) or w != sorted(w) or w[-1] > J['d']: no('times out of order')
    n = 0
    for a, t, end in zip(s, J['t'], [*s[1:], J['d']]):  # the words of a sentence lie inside it
        c = len(t.split()); q = w[n:n + c]; n += c
        if q and (q[0] < a or q[-1] > end or q[0] > a + .2): no(f'words outside of their sentence at {a}')
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(MP3, k + '.mp3'), '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, '<f4')
    if abs(len(y) / 24000 - J['d']) > .15: no(f"length {len(y) / 24000:.2f}, list says {J['d']}")
    e = np.sqrt(np.convolve(y * y, np.ones(120) / 120, 'same')); lim = np.percentile(e, 95) * .06
    for a in s:
        i = int(a * 24000); on = np.flatnonzero(e[i:i + 7200] > lim); g = on[0] / 24 if len(on) else 999; gaps.append(g)
        if not (15 if a else 5) <= g <= 120: no(f'at {a} the first sound comes after {g:.0f} ms')
print('\n'.join(bad)); print(f'{seen} lists, {len(gaps)} sentence starts, first sound after {np.median(gaps):.0f} ms (middle), {min(gaps):.0f} to {max(gaps):.0f}' if gaps else 'no lists'); print('FAILED' if bad else 'ok'); sys.exit(bool(bad))
