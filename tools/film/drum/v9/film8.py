"""Trailer 8, the pictures.   python film8.py <work> one 60,300,... <prefix>  |  part <first> <last> <out.mp4>     (from the top folder; CUT=cut8o: the other openings)
<work>/v8/: the clips of helpers A, B and C (docs/trailers/drum/v8). All words, card, title and end come from film9.py."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); WK, ARG = sys.argv[1], sys.argv[2:]; sys.argv = ['film9', os.environ.get('CUT', 'cut8'), WK]; sys.path.insert(0, H_)
import film9 as N, numpy as np, cv2, subprocess
from film9 import C, F, T, pic, shake, zoom, card, letter, BL, f1, U, VV, W, H
for n, (c, f0) in T.CLIPS.items():
    p = f'{WK}/v8/{c}.mp4'
    if os.path.exists(p): C[n] = (p, f0, int(cv2.VideoCapture(p).get(7)) - f0, '')
old = N.frame
def ruler(x, n, i):      # the name of the ruler on the real army, in the lower third
    r, y, wd = T.RULER[n]; hit = np.exp(-i / 3.); d = f1(i, 1, 7); x = x * (1 - .62 * d * np.exp(-((VV - .80) / .17) ** 4))[..., None] * (1 + .35 * np.exp(-i / 1.6))
    x = letter(x, r, .755, wd * .80, f1(i, -1, 2), 1 + .05 * np.exp(-i / 2.2) + .001 * i, light=1.75 + 1.2 * hit, soft=30, dark=.9); return letter(x, y, .885, 290, f1(i, 2, 5), 1 + .001 * i, light=1.7, soft=22, dark=.9)
def frame(t):
    n, a, b = next(s for s in T.SEG if s[1] <= t < s[2]); i = t - a
    if n[:4] == 'hush' or n[:3] == 'end': return BL()
    if n[:5] == 'title' and len(n) == 6:      # the same title in every opening
        T.SEG.append(('title', a, b)); q = T.SEG[:]; T.SEG[:] = [('title', a, b)]; x = old(t); T.SEG[:] = q[:-1]; return x * (1 - f1(t, b - 6, b))
    if n == 'dates': return shake(card(BL(), t, a, b, (('years', .41, 1180, a), ('over2', .58, 1300, a + 30))), t, a + 30 * (i >= 30), 7, .2)
    if n == 'card4': return shake(card(BL(), t, a, b, (('n16p', .41, 860, a), ('n69h', .58, 1320, a + 24))), t, a + 24 * (i >= 24), 8, .2)
    if n in T.CLIPS:
        x = pic(n, i)
        if n in ('a1', 'p2a', 'p3a', 'p4a', 'p5a'): x = x * f1(i, -2, 20 if n == 'a1' else 8)
        if n == 'c2': x = x * (1 - f1(i, 45, 47))
        if n == 'c4': x = x * (1 - f1(i, 42, 53))
        if n in T.RULER: x = ruler(x, n, i)
        if n == 'b7': x = x * (1 - f1(i, 22, 35)) + F.LIN[np.full((1, 1, 3), (206, 184, 160), 'u1')] * f1(i, 22, 35)
        return shake(x, t, a, 7, .16) if n in ('b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'm5', 'm6', 'm8', 'c4') else x
    return old(t)
N.frame = frame
if __name__ == '__main__' and ARG:
    if ARG[0] == 'one':
        for t in map(int, ARG[1].split(',')): cv2.imwrite(f'{ARG[2]}{t:04d}.jpg', N.final(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    if ARG[0] == 'part':
        a, b, o = int(ARG[1]), int(ARG[2]), ARG[3]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-bf', '2', '-g', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', o], stdin=subprocess.PIPE)
        for t in range(a, b): p.stdin.write(N.final(t).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('part', a, b, flush=True)
