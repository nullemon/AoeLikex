"""The narrator of version 6: the 'elder' of version 4 (a mix of Kokoro voices, nobody's own).  python say.py <kokoro folder> <out folder>"""
import os, sys, json, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../voice')
from tell import Teller, level, SR as VR
NARR = dict(tone='am_onyx*2+bm_lewis*2+hm_psi', way='bm_lewis*2+hm_psi+am_onyx', speed=.86, throat=.87, accent=1, land='gb')
SAY = [('They said these walls would stand forever.', .93), ('For two thousand years,', .95), ('Empires rose in gold.', .92), ('Then came the invaders.', .88), ('Steel alone will not win the field.', .90), ('Outthink every rival.', .92), ('Command every battlefield.', .92), ('When the drum calls,', .90), ('Answer it.', .88), ('Legends of India.', .84)]
if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True); tel = Teller(sys.argv[1], NARR); B = []
    for k, (w, v) in enumerate(SAY):
        tel.v['speed'] = v; y, _, _ = tel.tell(w); y = resample_poly(level(y, -18), 48000 // VR, 1); on = np.flatnonzero(np.abs(y) > .02); a, b = on[0] / 48000, on[-1] / 48000
        q = np.sqrt(np.convolve(y * y, np.ones(960) / 960, 'same')) > .02; d = np.diff(q.astype(int)); hole = max([0] + [(v - u) / 48000 for u, v in zip(np.flatnonzero(d == -1), np.flatnonzero(d == 1)[1:])]); assert hole < .4, ('a hole in the line', w, hole)      # a wrong long pause inside a line
        wavfile.write(f'{sys.argv[2]}/{k:02d}.wav', 48000, y.astype('f4')); B.append(dict(text=w, start=a, end=b, sounds=tel.reader.sounds(w, 1))); print(k, w, round(b - a, 2), B[-1]['sounds'], flush=True)
    print('in no list:', tel.reader.unknown); json.dump(B, open(sys.argv[2] + '/lines.json', 'w'), ensure_ascii=False, indent=1)
