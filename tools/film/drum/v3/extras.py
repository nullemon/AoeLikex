"""The other files beside version 3.   python extras.py srt <voice folder> <out.srt> | subtitled <work> <srt> <out.mp4> <wav> | clean <work> <out.mp4> <wav> | stems <prefix of score.py> <folder> | wide <work> <out.jpg>"""
import sys, re, json, os, subprocess, cv2, numpy as np; from plan import *; import letters as LE
from PIL import Image, ImageDraw, ImageFont
START = (1.15, 13.85, 19.0, 23.5, 30.45, 51.45, 54.4, 57.4, 62.1, 65.03, 68.75, 70.25, 76.05)      # as in score.py
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def srt(voice, out):
    L = json.load(open(voice + '/lines.json')); f = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000)); o = ''
    for k, (l, t) in enumerate(zip(L, START)):
        a = round((t + .04) * 24) / 24; b = t + l['end'] + .4
        if k == 2: a = 19.5; b = 21.      # not before the gold words at the foot of the picture are gone
        b = min(max(b, a + 1.2), START[k + 1] if k + 1 < len(L) else 99); b = int(b * 24) / 24; o += f'{k + 1}\n{f(a)} --> {f(b)}\n{l["text"]}\n\n'
    open(out, 'w', encoding='utf8').write(o)
def line(text):
    im = Image.new('L', (LE.W, LE.H)); ImageDraw.Draw(im).text((LE.W / 2, LE.H * .945), text, 255, ImageFont.truetype(FONT, 46), anchor='ms'); a = np.asarray(im).astype('f4') / 255; e = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((7, 7))), (0, 0), 1.2), 0, 1); s = np.clip(cv2.GaussianBlur(e, (0, 0), 9) * 1.2, 0, 1) * .7; q = 1 - (1 - e * .9) * (1 - s)
    A = 1 - (1 - q) * (1 - a); return np.dstack([(.96 * a / np.maximum(A, 1e-4)).astype('f4')] * 3 + [A.astype('f4')])
def subtitled(work, file, out, wav):
    sec = lambda q: sum(float(x.replace(',', '.')) * m for x, m in zip(q.split(':'), (3600, 60, 1))); S_ = [(round(sec(a) * 24), round(sec(b) * 24), t) for a, b, t in re.findall(r'(\S+) --> (\S+)\n(.+)', open(file, encoding='utf8').read())]; old = LE.frame
    def frame(t, x):
        x = old(t, x)
        for a, b, q in S_:
            if a <= t < b: x = LE.GO.over(x, LE.once('s' + q, lambda: line(q)), min(1, (t - a + 1) / 3, (b - t) / 3))
        return x
    LE.frame = frame; write(work, frame, out, wav)
def write(work, frame, out, wav):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', *LE.ENC, '-crf', os.environ.get('CRF', '24'), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for t, x in enumerate(LE.read(work + '/clean.mp4')): p.stdin.write(frame(t, x).tobytes())
    p.stdin.close(); p.wait(); print(t + 1, 'pictures')
def stems(prefix, folder):
    for q in ('music', 'effects', 'voice'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{prefix}_{q}.wav', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', f'{folder}/version-3-{q}.m4a'], check=True)
def wide(work, out):      # 2.39:1, only a test: (picture, middle of the strip from above 0..1)
    r = []
    for t, c in ((250, .5), (345, .40), (450, .44), (684, .44), (780, .55), (840, .46), (868, .44), (962, .56), (1205, .52), (1262, .46), (1300, .46), (1560, .46), (1660, .40), (1870, .53)):
        x = LE.frame(t, next(LE.read(work + '/clean.mp4', t, 1))); h = 804; y = int(np.clip(c * 1080 - h / 2, 0, 1080 - h)); q = cv2.resize(x[y:y + h], (960, 402), interpolation=cv2.INTER_AREA)[:, :, ::-1]; r.append(cv2.copyMakeBorder(q, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=(70, 70, 70)))
    cv2.imwrite(out, np.vstack([np.hstack(r[i:i + 2]) for i in range(0, len(r), 2)]), [1, 88])
if __name__ == '__main__':
    c, *a = sys.argv[1:]
    if c == 'clean': write(a[0], lambda t, x: x, *a[1:])
    else: dict(srt=srt, subtitled=subtitled, stems=stems, wide=wide)[c](*a)
