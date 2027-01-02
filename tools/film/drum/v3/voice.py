"""The narrator of version 3: thirteen short lines, made by Kokoro-82M (Apache 2.0) through tools/voice/tell.py. A new mixed voice, no real person, no recording.
python voice.py <kokoro folder> <out folder>     -> NN.wav (48 kHz, one channel) and lines.json (words, sounds, length, where it is heard)"""
import json, os, re, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../voice'); import tell
VOICE = dict(tone='am_onyx+hm_psi+bm_lewis', way='hm_psi+bm_lewis+am_onyx*2', speed=.78, throat=.91, accent=1, land='gb')      # low chest, slow, the melody partly of an Indian speaker
LINES = [('For two thousand years...', .90), ('Kingdoms rose.', .82), ('Empires fell.', .82), ('Kings fought for glory.', .78), ('Armies marched for conquest.', .80), ('From the mountains of the north...', .82),
 ('To the shores of the south...', .84), ('Generations fought to shape the destiny of a civilization.', .86), ('Their battles became history.', .78), ('Their history became legend.', .76), ('Now...', .90), ('History is yours to command.', .76), ('Legends of India.', .82)]
def main(src, out):
    os.makedirs(out, exist_ok=True); T = tell.Teller(src, VOICE); book = []
    s0 = T.reader.sounds; T.reader.sounds = lambda t, a: re.sub(r'(?<![^ ])([ˈˌ]?)ɾ', r'\1ɹ', s0(t, a)).replace('ʈə ðə ʃ', 'tuː ðə ʃ')      # a weak "to" at the head of a line is heard as "do"; an r at the head of a word stays an English r: a tapped one is heard as d
    for k, (t, v) in enumerate(LINES):
        y = T.line(t, v); tail = np.zeros(int(.5 * tell.SR)); y = tell.finish(np.concatenate([y, tail]), VOICE['throat']); y = tell.level(y, -18, .7) if len(y) > tell.SR else y / np.abs(y).max() * .5
        e = np.sqrt(np.convolve(y * y, np.ones(480) / 480, 'same')); on = np.flatnonzero(e > e.max() * .03); a, b = on[0] / tell.SR, on[-1] / tell.SR
        y = resample_poly(y, 2, 1); wavfile.write(f'{out}/{k:02d}.wav', 48000, y.astype('f4'))
        words = [round(x / tell.SR / VOICE['throat'], 2) for _, x in T.words]
        book.append(dict(text=t, sounds=T.reader.sounds(t, 1), start=round(a, 2), end=round(b, 2), length=round(len(y) / 48000, 2), head=float(np.abs(y[:480]).max()), tail=float(np.abs(y[-2400:]).max()), words=words)); print(k, book[-1], flush=True)
    if T.reader.unknown: print('IN NO LIST:', T.reader.unknown)
    json.dump(book, open(out + '/lines.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main(*sys.argv[1:3])
