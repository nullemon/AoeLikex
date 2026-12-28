"""The signature of the game: five notes, one for each syllable of "Age of In-di-a", to be known with the eyes shut.

    python3 tools/music/signature.py OUTDIR [1 2 3]      writes signature_1..3.wav and .mp3

The call: a low Sa held, its fifth, then a leap to the third above the octave and two steps down home over the flat second. The leap makes it
remembered, the flat second makes it Indian. Written for this game, played by the instruments of compose.py alone: no recording, no sample.
It is not the conch of the attack alarm (a leap of one octave, one player): here the conch only holds one low note.
The owner chose number 1, the horns, on 28 December 2026 ("is good"): do not change it. Its last great note falls at 6.5 s; there the title appears.

  1  the horns     a conch, rolling war drums, the call on the long trumpets, then everybody
  2  the drums     a rhythm of three and three and two that comes back, the call falls on its last round
  3  the voice     one singer alone in a great hall, then drums, horns and all the voices
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose as C
C.SR = SR = 44100; SA = C.SA; _ = None

CALL = [(0, 1.5), (4, .5), (9, 1.), (8, .5), (7, 4.)]      # Age . of In . di a ......


class Sign(C.Song):
    drum = 1.
    def section(s, f, dur, at, vol, bright=.8, n=5, wide=.7):
        """A row of long trumpets: each a little off in pitch and time, which is what makes many out of one."""
        for k in range(n): s.put(s.horn(f * 2 ** (s.r.normal(0, 4.5) / 1200), dur, bright, .30, .03, .003), at + abs(s.r.normal(0, .012)), vol / n ** .55, wide * (k / max(1, n - 1) * 2 - 1), 1.3, .004)

    def horns(s, notes, at, vol, low=True, n=5):
        for d, b, *q in notes:
            if d is not None:
                f, L = s.hz(d), b * s.beat + .10; s.section(f, L, at, vol, .8, n)
                if low: s.section(f / 2, L, at, vol * .75, .62, 3, .4)
            at += b

    def hit(s, at, v=1.):
        s.put(s.war(1.35), at, .55 * v, -.06, .9, 0); s.put(s.war(.9), at, .34 * v, .12, .9, .004); s.put(s.hand('X'), at, .45 * v, 0, .7, .004)

    def roll(s, a, b, v0, v1, step=.125):
        n = int(round((b - a) / step))
        for k in range(n): u = k / n; s.put(s.war(.84 if k % 2 else 1.02), a + k * step, .55 * (v0 + (v1 - v0) * u ** 1.6) * (1.12 if k % 4 == 0 else .9), .22 if k % 2 else -.22, .8, .004)

    def all_(s, at, vol=1.):      # everybody on the call
        s.horns(CALL, at, .78 * vol, n=7); s.sung(CALL, at, 1.05 * vol, 'men', 'a', 0, 9); s.sung(CALL, at, .75 * vol, 'women', 'a', 1, 6); s.follow(CALL, at, .55 * vol, busy=False)
        for b in (0, 1.5, 2, 3, 3.5): s.hit(at + b, (.8 if b < 3 else 1.) * vol)
        end = at + 3.5; s.put(s.tala(), end, 1.7 * vol, .3); s.put(s.tala(), end, 1.2 * vol, -.35); s.section(s.hz(7) * 1.5, 4 * s.beat, end, .28 * vol, .7, 3); s.section(SA / 2, 4 * s.beat, end, .42 * vol, .8, 4)
        return end


def horns():
    s = Sign('royal', .50, 17, 7, .42)
    s.hit(0, .55); s.put(s.horn(SA, 2.5, .34, 1.6, .05), .1, .40, -.1, 2.); s.put(s.pluck(SA / 2, 5, .8), 0, .6); s.roll(1.5, 4.5, .06, .55)
    s.horns(CALL[:4] + [(7, 1.6)], 4.5, .42); [s.hit(4.5 + b, .55) for b in (0, 2, 3.5)]; s.roll(8.5, 9.5, .22, .75)
    end = s.all_(9.5); s.harp('9 8 7', end + 2, .34, .3, dur=4, step=.5); return s


def drums():
    s = Sign('royal', .42, 19, 11, .34); beat = ((0, 1), (.75, .62), (1.5, .8), (2, .3), (2.25, .3), (2.5, .42), (3, .95), (3.5, .55))      # 3 + 3 + 2, and an answer
    for r, v in enumerate((.42, .62, .85)):
        for b, a in beat: s.put(s.war(1.22 if a > .7 else .82), 4 * r + b, .62 * v * a, -.12 if a > .7 else .2, .8, .004)
        s.beats('X.tT.tN.t.N.X.TT', 4 * r, 4 * r + 4, .55 + .3 * r)
        for b in (1.5, 3.5): s.put(s.rim(), 4 * r + b, .5 * v, .4, .7)
    s.put(s.horn(SA, 1.4, .8, .3, .03), 4, .30, -.3, 1.4); s.section(SA, 1.2, 8, .30, .8, 4); s.roll(11, 12, .35, .8)
    s.all_(12); return s


def voice():
    s = Sign('royal', .52, 18, 23, .55); s.put(s.pluck(SA / 2, 6, .8), 0, .6); s.put(s.pluck(SA * .75, 5, .7), 1., .34, .2); s.put(s.pluck(SA / 2, 6, .8), 4, .55)
    line = [(0, 1.5), (4, .5), (9, 1.4), (8, .6), (7, 2.2)]; h, at = [], .5
    path = [(s.hz(d) , b * s.beat) for d, b in line]; L = sum(b for _, b in path); s.voices(s.choir(path, L + .5, 'men', 'a', 1, .25), at, .42, 1.6); s.voices(s.choir(path, L + .5, 'men', 'a', 2, .3), at, .10, 2.4)
    s.put(s.war(1.35), 4.6, .35, 0, 1.4); s.roll(6.2, 8.5, .05, .75); end = s.all_(8.5); s.voices(s.choir([(s.hz(9), .5), (s.hz(8), .35), (s.hz(7), 2.)], 2.9, 'men', 'a', 1, .2), end + 2.6, .5, 1.8); return s


def save(s, name, out, lufs=-15.):
    x = s.finish(); x -= x.mean(1, keepdims=True); n = int((s.loop + 1.8) * SR); x = x[:, :n]; k = int(1.6 * SR); x[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    x /= np.abs(x).max(); x *= 1.55; x = np.where(np.abs(x) > .55, np.sign(x) * (.55 + .40 * np.tanh((np.abs(x) - .55) / .40)), x) * .84      # rounds off the loudest strokes
    raw = (x.T * 32767).astype('<i2').tobytes(); p = os.path.join(out, name)
    for tail in (['-c:a', 'pcm_s16le', p + '.wav'], ['-c:a', 'libmp3lame', '-b:a', '192k', p + '.mp3']): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', *tail], input=raw, check=True)
    print(name, 'seconds %.1f' % (n / SR), 'peak %.2f' % np.abs(x).max(), 'rms %.3f' % np.sqrt((x ** 2).mean()))


if __name__ == '__main__':
    for k in sys.argv[2:] or '123': save({'1': horns, '2': drums, '3': voice}[k](), 'signature_' + k, sys.argv[1])
