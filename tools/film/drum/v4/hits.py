"""When does each drum hit start in the FINISHED film, measured from the first instant of its picture?     python3 tools/film/drum/v4/hits.py film.mp4
skin: the sharp noise of the stick on the skin, 500 to 6000 Hz: its steepest rise (1 ms steps, windows of 4 ms, 120 ms to both sides).
whole: the whole sound: the moment at which the 40 ms after it are louder than the 40 ms before it by the most (a tone of 50 Hz swings too slowly for shorter windows)."""
import subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2).mean(1).astype(float)
def find(z, f, win):
    U = np.arange(-.12, .12, .001); P = np.concatenate([[0], np.cumsum(z * z)]); E = lambda a, b: (P[int(b * SR)] - P[int(a * SR)]) / ((b - a) * SR) + 1e-9; d = [10 * np.log10(E(f / 24 + u, f / 24 + u + win) / E(f / 24 + u - win, f / 24 + u)) for u in U]; k = int(np.argmax(d)); return U[k] * 1000, d[k]
hi = sosfilt(butter(2, [500, 6000], 'band', fs=SR, output='sos'), x)
for n, f in (('first blow', 20), ('second blow, black', 42), ('first drum stroke', 126), ('war elephant', 678), ('his stroke = the blow', 870), ('third blow', 892), ('flag on the wall', 966), ('last drum stroke', 1002), ('the land', 1038), ('first letters', 1050), ('the name', 1110)):
    print('%-22s picture %4d  %6.3f s   skin %+4.0f ms (+%.0f dB)   whole %+4.0f ms (+%.0f dB)' % (n, f, f / 24, *find(hi, f, .004), *find(x, f, .040)))
