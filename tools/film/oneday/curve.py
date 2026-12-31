"""python3 curve.py sound.wav sound_music.wav sound_land.wav out.jpg : loudness of the whole, the music and the land over time, with the cuts; and the spectrum."""
import json, os, subprocess, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
cut = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cut.json'))); fig, (a, b) = plt.subplots(2, 1, figsize=(16, 9), sharex=True); n = 5512
for p, c, l in zip(sys.argv[1:4], ('#222', '#b5651d', '#2a7f9e'), ('whole', 'music', 'land')): x = rd(p); a.plot(np.arange(len(x) // n) * n / 22050, [20 * np.log10(np.sqrt((x[i * n:(i + 1) * n] ** 2).mean()) + 1e-6) for i in range(len(x) // n)], color=c, label=l)
a.set_ylim(-60, -8); a.legend(); a.grid(alpha=.3); a.set_ylabel('dB'); t = 0
for q in cut['shots']: a.axvline(t, color='#999', lw=.7); a.text(t + .1, -11, q[0]); t += q[1] - cut['cross']
x = rd(sys.argv[1]); b.specgram(x, 2048, 22050, noverlap=1024, vmin=-130, vmax=-40); b.set_ylim(0, 9000); plt.tight_layout(); plt.savefig(sys.argv[4], dpi=70)
