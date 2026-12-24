"""The music of the game, composed and played entirely by this file: no recordings, no samples.

    python3 tools/music/compose.py [piece ...]      writes assets/music/<piece>.mp3 (needs numpy and ffmpeg)

Instruments known in ancient India (sources in docs/eras.md): the bow-harp (vina of the early texts, shown on the coins of Samudragupta and
the reliefs of Bharhut and Sanchi), bamboo flute (venu), the clay-bodied hand drum (mridanga), the great war drum (dundubhi, bheri),
conch (shankha), long straight trumpet (turya, kahala) and small bronze cymbals (tala). No sitar, tabla or tanpura: they came much later.
Tuning: just intervals above one tonic for every piece, so that one can melt into the next. Scales are plain modes, not modern ragas.

Every piece is `loop` seconds long and then rings out for `tail` seconds; the game starts the next round at `loop`, over the tail, so there is
no seam. Lengths are written to assets/music/pieces.json.
"""
import json, os, subprocess, sys
import numpy as np

SR, SA = 32000, 146.83                 # samples a second; the tonic
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'music')
TAIL = 5.0
MODES = {'dawn': (1, 9/8, 5/4, 3/2, 5/3), 'plain': (1, 9/8, 6/5, 4/3, 3/2, 5/3, 9/5), 'dread': (1, 16/15, 6/5, 4/3, 3/2, 8/5, 9/5), 'war': (1, 6/5, 4/3, 3/2, 9/5)}


class Piece:
    def __init__(s, mode, beat, beats, seed=1, wet=.30):
        s.m, s.beat, s.loop, s.r, s.wet = MODES[mode], beat, beat * beats, np.random.default_rng(seed), wet
        s.n = int((s.loop + TAIL) * SR); s.dry, s.send = np.zeros((2, s.n)), np.zeros((2, s.n))

    def hz(s, d, base=SA): o, i = divmod(d, len(s.m)); return base * 2. ** o * s.m[i]

    def put(s, x, beat, vol=1., pan=0., wet=1., loose=.006):
        """Places a sound; loose: hands are never exactly on the beat."""
        i = max(0, int((beat * s.beat + s.r.normal(0, loose)) * SR)); x = x[:max(0, s.n - i)] * vol; a = (pan + 1) * np.pi / 4
        for c, g in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g; s.send[c, i:i + len(x)] += x * g * wet

    # ---- strings
    def pluck(s, f, dur=2.6, bright=1., slide=0., pos=.23):
        """Gut string over a skin-covered boat of wood: soft attack, quick loss of the high partials, warm middle. slide: comes from so many semitones away."""
        n = int(dur * SR); t = np.arange(n) / SR; w = f * 2 ** (slide / 12 * np.exp(-t * 16)); ph = 2 * np.pi * np.cumsum(w) / SR; x = np.zeros(n)
        for k in range(1, int(min(26, SR * .42 / f)) + 1):
            fk = k * f; body = 1 + 1.6 * np.exp(-((fk - 260) / 110) ** 2) + 1.1 * np.exp(-((fk - 620) / 170) ** 2)
            x += np.sin(np.pi * k * pos) / k ** (1.45 / bright) * body * np.sin(k * (1 + .00006 * k * k) * ph + k) * np.exp(-t * (1.1 + .16 * k + .035 * k * k) * (f / 220) ** .35)
        x *= 1 - np.exp(-t * 900); k = int(.012 * SR); x[:k] += s.r.normal(0, .12, k) * np.exp(-np.arange(k) / SR * 500)
        x[-800:] *= np.linspace(1, 0, 800); return x * .32

    # ---- wind
    def curve(s, notes, legato):
        """notes: (degree or None, beats, ornament). Pitch and breath of a whole phrase, one line without joints."""
        total = int(sum(b for _, b, *_ in notes) * s.beat * SR); f, a, i = np.zeros(total), np.zeros(total), 0; last = None
        for q in notes:
            d, b = q[0], q[1]; orn = q[2] if len(q) > 2 else ''; n = min(int(b * s.beat * SR), total - i); t = np.arange(n) / SR; L = n / SR
            if d is None: f[i:i + n] = last or SA * 2; last = None; i += n; continue
            g = s.hz(d); c = np.full(n, g); frm = last if last else g * 2 ** (-.9 / 12)
            c *= (frm / g) ** np.exp(-t / (.10 if orn == 'glide' else .035))
            if orn == 'shake': c *= 1 + (s.hz(d + 1) / g - 1) * .5 * (1 - np.cos(2 * np.pi * 6.2 * t)) * np.clip(1 - t / (.55 * L), 0, 1) ** .4      # touches the next note above
            if orn == 'turn': c *= np.where(t < .11, s.hz(d + 1) / g, np.where(t < .20, 1., np.where(t < .29, s.hz(d - 1) / g, 1.)))
            c *= 1 + .0075 * np.sin(2 * np.pi * (4.9 + .25 * np.sin(1.3 * t)) * t) * np.clip((t - .28) / .5, 0, 1)
            e = np.clip(t / .05, 0, 1) if last is None else 1 - .30 * np.exp(-t / .03); swell = .72 + .28 * np.sin(np.pi * np.clip(t / max(L, .01), 0, 1)) ; gone = legato * L
            f[i:i + n] = c; a[i:i + n] = e * swell * np.clip((L - t) / .09, 0, 1) ** (0 if legato >= 1 and q is not notes[-1] else 1); last = g; i += n
        k = np.ones(320) / 320; edge = np.pad(f, 160, mode='edge'); f = np.convolve(edge, k, 'same')[160:160 + total]; a = np.convolve(a, k, 'same'); return f, a

    def flute(s, notes, octave=1):
        f, a = s.curve(notes, 1); f = f * 2. ** octave; n = len(f); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n)
        for k, g in enumerate((1, .42, .20, .055, .03), 1): x += g * a ** (1 + .45 * k) * np.sin(k * ph + .7 * k)
        air = s.r.normal(0, 1, n); F = np.fft.rfft(air); h = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-(np.log2(np.maximum(h, 1) / 1700) / 1.1) ** 2); air = np.fft.irfft(F, n); air /= air.std() + 1e-9
        return (x * .30 + air * .016 * a ** .7 * (1 + .5 * np.sin(ph)))

    def horn(s, f, dur, bright=.5, rise=1.2, grit=.03, vib=.004):
        """Lips on a tube: the louder, the more overtones. Conch: bright .35; long trumpet: .8."""
        n = int(dur * SR); t = np.arange(n) / SR; a = np.clip(t / (rise * .22), 0, 1) ** 1.4 * np.clip((dur - t) / (.30 * min(dur, 1.6)), 0, 1) ** 1.2 * (.82 + .18 * np.sin(np.pi * t / dur)); w = f * 2 ** (-1.3 / 12 * np.exp(-t / .07)) * 2 ** (-.5 / 12 * np.clip(1 - (dur - t) / .25, 0, 1)) * (1 + vib * np.sin(2 * np.pi * 5.1 * t) * np.clip(t - .4, 0, 1))
        ph = 2 * np.pi * np.cumsum(w * (1 + grit * .06 * np.convolve(s.r.normal(0, 1, n), np.ones(500) / 22, 'same'))) / SR; x = np.zeros(n)
        for k in range(1, int(min(22, SR * .4 / f)) + 1): x += np.exp(-(k - 1) / (1.1 + 6 * bright * a)) * (1 + .8 * np.exp(-((k * f - 700) / 260) ** 2)) * np.sin(k * ph + .3 * k * k)
        return x * a * .20

    # ---- skins and bronze
    def skin(s, f, modes, bend=.0, slap=.2, tone=3000, dur=1.2):
        """modes: (ratio, loudness, seconds to fade). bend: how far the pitch drops after the blow."""
        n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + bend * np.exp(-t * 14))) / SR; x = sum(g * np.sin(r * ph + i) * np.exp(-t * 4.6 / q) for i, (r, g, q) in enumerate(modes))
        z = s.r.normal(0, 1, n) * np.exp(-t * tone / 24); x = x * (1 - np.exp(-t * 1400)) + slap * np.concatenate([z[:1], np.diff(z)]) * .6 + slap * z * .3; x[-600:] *= np.linspace(1, 0, 600); return x

    def hand(s, k):
        """Strokes of the mridanga: D low open, G low with the heel of the hand pushed in, N ringing rim, T closed slap, t light finger, X both hands."""
        lo, hi = SA / 2, SA
        if k == 'D': return s.skin(lo, ((1, 1, .75), (2, .35, .4), (3.1, .1, .2)), .12, .10) * .85
        if k == 'G': return s.skin(lo * 1.08, ((1, 1, .55), (1.9, .3, .3)), -.22, .10) * .85
        if k == 'N': return s.skin(hi, ((1, .12, .3), (2, .8, .55), (3, .55, .5), (4, .3, .35), (5, .15, .2)), .01, .22, dur=.8) * .52
        if k == 'T': return s.skin(hi * 1.3, ((1, .6, .09), (1.7, .5, .07), (2.6, .3, .05)), .05, .55, dur=.3) * .5
        if k == 't': return s.skin(hi * 1.6, ((1, .5, .06), (1.8, .3, .05)), .03, .40, dur=.2) * .28
        return s.hand('D') + np.pad(s.hand('N'), (0, int(.4 * SR)))

    def war(s, deep=1.): return s.skin(58 / deep, ((1, 1, 1.5), (1.59, .55, .8), (2.14, .32, .5), (2.65, .2, .35), (3.5, .12, .2)), .35, .30, 1500, 2.2) * .9
    def rim(s): return s.skin(230, ((1, .5, .10), (2.3, .5, .07), (3.9, .3, .05)), 0, .5, dur=.25) * .4
    def tala(s, open_=True):
        n = int((1.9 if open_ else .16) * SR); t = np.arange(n) / SR; q = 1. if open_ else .07
        x = sum(g * np.sin(2 * np.pi * f * t + i) * np.exp(-t / (q * d)) for i, (f, g, d) in enumerate(((2093, 1, .55), (2101, .8, .5), (3350, .6, .4), (5230, .5, .28), (5262, .4, .25), (7600, .3, .12)))); return x * .055 * (1 - np.exp(-t * 3000))

    # ---- whole parts
    def beats(s, pattern, start, end, vol=1., swell=0., step=.25, pan=-.1, thin=0.):
        """A round of strokes repeated from beat to beat; '.' rests. swell: louder towards the end."""
        p = pattern.replace(' ', ''); i = 0; b = start
        while b < end - 1e-6:
            c = p[i % len(p)]; acc = (1.18 if i % 16 == 0 else 1.05 if i % 4 == 0 else .82) * s.r.uniform(.86, 1.1) * vol * (1 + swell * (b - start) / (end - start))
            if c != '.' and not (thin and i % 4 and s.r.random() < thin): s.put(s.hand(c), b, acc * .5, pan + (.18 if c in 'NTt' else -.12), .55)
            i += 1; b += step

    def harp(s, text, start, vol=.5, pan=-.25, base=SA, dur=2.6, step=.5):
        """text: degrees with spaces; '.' rests; 3~ slides in; 0+4 together."""
        for i, w in enumerate(text.split()):
            if w == '.': continue
            for j, q in enumerate(w.rstrip('~').split('+')): s.put(s.pluck(s.hz(int(q), base), dur, slide=-2. if w.endswith('~') else 0), start + i * step + .035 * j, vol * s.r.uniform(.82, 1.08) * (1.1 if i % 4 == 0 else 1), pan)

    def drone(s, start, end, every=4, vol=.36, fifth=True):
        b = start; k = 0
        while b < end - 1e-6: s.put(s.pluck(SA / 2, 5, .8), b, vol, -.1); s.put(s.pluck(SA * (.75 if fifth and k % 2 == 0 else 1), 4, .75), b + every * .5, vol * .7, .15); b += every; k += 1

    def sing(s, notes, start, vol=.5, pan=.22, octave=1, wet=1.3): s.put(s.flute(notes, octave), start, vol, pan, wet, 0)

    def finish(s):
        n = int(2.6 * SR); t = np.arange(n) / SR; out = s.dry.copy(); N = 1 << int(np.ceil(np.log2(s.n + n)))
        for c in range(2):      # a stone hall
            ir = s.r.normal(0, 1, n) * np.exp(-t * 2.6); h = np.fft.rfft(ir); q = np.fft.rfftfreq(n, 1 / SR); h /= 1 + (q / 2300) ** 2; h *= q / (q + 160); ir = np.fft.irfft(h, n); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
            out[c] += s.wet * np.fft.irfft(np.fft.rfft(s.send[c], N) * np.fft.rfft(ir, N), N)[:s.n]
        k = int(TAIL * SR); out[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** .7; return out


# ------------------------------------------------------------------ the pieces
_ = None
# The tune of Magadha: heard whole at the title, in fragments at the start, in the minor mode in mid game, on the trumpets at the victory.
TUNE = [(0, 1.5), (1, .5), (2, 2, 'shake'), (3, 1), (2, .5), (1, .5), (0, 2), (_, .5), (1, .5), (2, 1), (3, 1), (4, 2, 'shake'), (3, 2, 'glide'), (_, 1)]                 # 16
REPLY = [(5, 1.5), (4, .5), (3, 1), (4, 1), (3, .5), (2, .5), (1, 1), (2, 1.5, 'turn'), (_, .5), (0, 1), (1, .5), (2, .5), (1, 1, 'shake'), (0, 3, 'glide'), (_, 1)]         # 15


def title():
    s = Piece('dawn', .92, 72, 3, .42); s.drone(0, 72, 4, .40)
    s.put(s.horn(SA * 1.5, 5.2, .34, 2.4), 1, .34, -.35, 2); s.put(s.horn(SA * 2, 5.6, .34, 2.6), 5.5, .30, .35, 2)      # conches greet the day
    s.harp('0 2 3 5 . 3 2 . 1 2 3~ . 2 1 0 .', 8, .46); s.sing(TUNE, 16, .50); s.harp('0+5 . 2 . 3 . 2 1 0 . 3 . 4 . 2 .', 16, .34, step=1)
    s.sing(REPLY, 32, .52); s.harp('5+0 . 3 . 4 . 2 . 2 . 0 . 1 . 0+3 .', 32, .34, step=1); s.beats('D...N...G.t.N.t.', 32, 64, .55, .3)
    s.harp('5 7 6 5 3 5 4~ 3 2 3 5 3 2 1 0 .', 48, .44, .1); s.sing([(3, 1), (5, 2, 'shake'), (4, 1), (3, 2, 'glide'), (_, 2), (2, 1), (3, 1), (1, 1), (0, 4, 'glide')], 56, .46)
    for b in range(32, 64, 4): s.put(s.tala(b % 8 == 0), b, .8, .4)
    s.put(s.horn(SA * 1.5, 4.8, .34, 2.4), 65, .24, .3, 2); return s


def start():
    s = Piece('dawn', .66, 96, 5, .30); s.drone(0, 96, 8, .30)
    s.beats('D..tN...G.t.N..t', 8, 92, .42, thin=.15)
    h = '0 2 3 . 2 3 5 . 3 2 1 2 0 . . .'; k = '3 5 6 5 3 . 2 3 1 2 3~ . 2 . 0 .'
    for b, x, p in ((0, h, -.25), (8, k, -.25), (16, h, -.25), (40, k, -.25), (48, h, -.25), (56, '5 . 3 5 6 5 3 2 3 . 1 2 0 . . .', -.1), (72, h, -.25), (80, k, -.25)): s.harp(x, b, .46, p)
    s.sing(TUNE[:8] + [(1, .5), (2, 2.5, 'turn'), (_, 1)], 24, .42); s.sing(REPLY, 64, .42)
    s.sing([(5, 1, 'shake'), (3, 1), (4, .5), (3, .5), (2, 1), (1, 1), (2, 1), (0, 2, 'glide')], 86, .34)
    for b in range(24, 88, 8): s.put(s.tala(), b, .5, .4)
    return s


def middle():
    s = Piece('plain', .60, 120, 8, .28); s.drone(0, 120, 8, .30); a = 'D.t.N.tT G.t.NtN.'; b_ = 'D..tN.D. G.tTN.tt'
    s.beats(a, 0, 56, .48, thin=.08); s.beats(b_, 56, 88, .54); s.beats(a, 88, 116, .48)
    A, B, C = '0 2 3 4 . 3 2 3 4 6 4~ . 3 2 1 0', '4 . 6 7 6 4 3 . 2 3 4 2 1 . 0 .', '7 6 4 6 . 4 3 4 2 . 3 1 2 0 . .'
    for b, x in ((0, A), (8, B), (24, A), (40, C), (48, B), (64, A), (72, C), (96, B), (104, A)): s.harp(x, b, .44, -.28)
    for b in range(56, 88, 4): s.harp('0 4 7 4 2 4 3 4', b, .20, .35, SA / 2 * 2)
    s.sing([(0, 1), (2, 1), (3, 2, 'shake'), (4, 1.5), (3, .5), (2, 1), (1, 1), (0, 2, 'glide'), (_, 1), (3, 1), (4, 1), (6, 2, 'shake'), (4, 1)], 16, .40)
    s.sing([(7, 2, 'shake'), (6, 1), (4, 1), (6, 1.5, 'turn'), (4, .5), (3, 1), (2, 1), (3, 2, 'glide'), (_, 1), (1, 1), (2, 1), (4, 1), (2, 1), (1, .5), (0, 2.5, 'glide')], 56, .42)
    s.sing([(4, 1), (3, 1), (2, 1), (3, 1, 'shake'), (1, 1), (2, 1), (0, 3, 'glide')], 88, .38)
    for b in range(0, 116, 4): s.put(s.tala(b % 16 == 0), b, .42, .4)
    return s


def tension():
    s = Piece('dread', .80, 64, 13, .40)
    for b in range(0, 64, 4): s.put(s.war(1.1), b, .40 + .10 * (b % 16 == 0), -.05, 1.2); s.put(s.war(1.2), b + .5, .24, .05, 1.2)
    for b in range(0, 64, 8): s.put(s.pluck(SA / 2, 6, .7), b, .42, -.2); s.put(s.pluck(SA / 2 * 16 / 15, 5, .7), b + 5, .26, .2)
    s.beats('t...t.t.....T.t.', 16, 62, .55, .5)
    for b, x in ((4, '7 . 8~ . 7 . . .'), (20, '4 . 5 . 4 3 . 1~ . 0 . .'), (36, '7 . 8~ . 7 . 5 . 4 . . .'), (52, '1 0 1 3~ . 1 0 .')): s.harp(x, b, .36, .1)
    s.sing([(4, 3, 'shake'), (5, 1.5, 'glide'), (4, 3.5)], 10, .30); s.sing([(1, 2, 'glide'), (0, 2), (3, 1.5, 'shake'), (1, 2.5, 'glide'), (0, 3)], 27, .30); s.sing([(7, 2, 'shake'), (8, 1, 'glide'), (7, 1), (5, 2), (4, 4, 'glide')], 43, .30)
    s.put(s.horn(SA, 4.5, .25, 3), 32, .16, -.5, 2.4); s.put(s.horn(SA * 16 / 15, 4.0, .25, 3), 56, .13, .5, 2.4); return s


def fight(beat, seed, calls, lift=0):
    s = Piece('war', beat, 112, seed, .24); g = 'X.tTN.tT D.D.NtTt'; h = 'D.DtNtTt G.tTX.TT'; n = 112
    for b in range(0, n, 2): s.put(s.war(), b, .62 if b % 8 == 0 else .40, -.1, .8); b % 4 == 2 and s.put(s.war(.86), b + .75, .40, .12, .8); b % 8 == 6 and s.put(s.war(.86), b + 1.5, .48, .12, .8)
    s.beats(g, 0, 32, .66); s.beats(h, 32, 64, .70); s.beats(g, 64, 96, .70); s.beats('N.TTN.TT NTNTNTNT', 96, 104, .74); s.beats('X.X.X.TT X.TTXTXT', 104, n, .78)
    for b in np.arange(0, n, 1.): s.put(s.rim(), b + .5, .34, .3, .4)
    for b in range(0, n, 4): s.put(s.tala(b % 16 == 0), b, .60, .42)
    riff = ('0 0 1 0 2 0 1 0', '3 2 3 1 2 1 0 .', '0 0 1 0 3 2 1 2', '5 4 3 4 2 1 0 .')
    for i, b in enumerate(range(0, n, 4)): s.harp(riff[i % 4], b, .40, -.3, SA / 2 if i % 8 < 4 else SA, 1.0)
    for b, d, L in calls: s.put(s.horn(s.hz(d), L * beat, .85, .5, .05), b, .34, -.35 if d % 2 else .35, 1.3)
    s.sing([(5 + lift, .5), (4 + lift, .5), (5 + lift, 1, 'shake'), (3 + lift, 1), (4 + lift, .5), (3 + lift, .5), (2 + lift, 1), (1 + lift, 1), (2 + lift, .5), (3 + lift, .5), (1 + lift, 1), (0 + lift, 3, 'glide'), (_, 1), (3 + lift, 1), (4 + lift, 1), (5 + lift, 2, 'shake'), (7 + lift, 1), (5 + lift, 1), (4 + lift, 1), (3 + lift, 1), (5 + lift, 4, 'shake')], 32, .36, octave=1)
    return s


def battle(): return fight(.47, 21, ((16, 0, 1.5), (18, 0, .8), (19, 3, 4.5), (64, 3, 1.5), (66, 3, .8), (67, 5, 5), (76, 3, 1), (77.5, 2, 1), (79, 0, 5), (96, 5, 7)))


def last():
    s = fight(.42, 34, ((0, 0, 3), (4, 3, 3), (8, 5, 6), (24, 3, 1), (25, 5, 1), (26, 3, 1), (27, 5, 5), (64, 5, 2), (66, 4, 1), (67, 3, 1), (68, 5, 6), (80, 3, 1.5), (82, 5, 1.5), (84, 6, 1.5), (86, 5, 6), (104, 5, 8)), 0)
    for b in (0, 32, 64, 96): s.put(s.horn(SA * 1.5, 3.4, .4, 1.2), b, .26, .5, 2.2)
    return s


def victory():
    s = Piece('dawn', .55, 40, 40, .40)
    for b, f in ((0, 1.5), (1, 2.)): s.put(s.horn(SA * f, 3.4, .4, 1.2), b, .34, -.3 if f < 2 else .3, 2)
    for d, b, L in ((0, 6, 1), (2, 7, 1), (3, 8, 2), (5, 10, 1.6), (3, 12, 1), (5, 13, 5)):      # the tune's first steps, on the long trumpets
        s.put(s.horn(s.hz(d), L * s.beat + .15, .8, .5, .04), b, .32, -.25, 1.4); s.put(s.horn(s.hz(d - 2), L * s.beat + .15, .7, .5, .04), b, .22, .3, 1.4)
    s.beats('X.TTN.TT D.tTNtNt', 6, 32, .75); s.sing([(5, 1), (4, .5), (3, .5), (4, 1), (2, 1), (3, 1.5, 'shake'), (1, .5), (2, 1), (0, 1), (1, 1), (2, 1), (3, 2, 'shake'), (5, 4, 'glide')], 18, .50); s.harp('0+5 2 3 5 . 3 2 1 2 3 5 6 5 . 3 .', 18, .44)
    for b in range(6, 32, 2): s.put(s.war(), b, .55, 0, 1); s.put(s.tala(b % 4 == 2), b, .8, .4)
    for k in range(8): s.put(s.war(), 32 + k * .125, .3 + .04 * k)
    s.put(s.war(), 33.5, .9); s.put(s.tala(), 33.5, 1.2, .3); s.harp('0+2+3+5', 33.5, .6, 0, dur=5); s.put(s.horn(SA * 2, 3.6, .5, 1), 33.5, .30, 0, 2); return s


def defeat():
    s = Piece('dread', 1.0, 30, 41, .50)
    for b in (0, 6, 12, 18, 24): s.put(s.war(1.25), b, .52, 0, 1.4); s.put(s.pluck(SA / 2, 6, .7), b, .42, -.15)
    s.sing([(4, 2, 'shake'), (3, 1, 'glide'), (2, 1), (1, 2, 'glide'), (0, 2)], 1, .44); s.sing([(3, 1), (2, 1, 'shake'), (1, 1), (2, .5), (1, .5), (0, 1), (-1, 1, 'glide'), (0, 4, 'glide')], 11, .44)
    s.harp('7 . 5~ . 4 . 3 . 1~ . 0 . . .', 21, .40, .15); return s


ALL = {'title': title, 'start': start, 'middle': middle, 'tension': tension, 'battle': battle, 'last': last, 'victory': victory, 'defeat': defeat}
LOUD = {'title': -19, 'start': -21, 'middle': -20.5, 'tension': -21, 'battle': -17, 'last': -16.5, 'victory': -16.5, 'defeat': -19}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, 'pieces.json'); info = json.load(open(p)) if os.path.exists(p) else {}
    for k in sys.argv[1:] or ALL:
        s = ALL[k](); x = s.finish(); x -= x.mean(1, keepdims=True); m = x[:, :int(s.loop * SR)]; x *= 10 ** (LOUD[k] / 20) / np.sqrt((m ** 2).mean()); hot = np.abs(x).max()
        x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .36 * np.tanh((np.abs(x) - .6) / .36)), x)      # rounds off the loudest strokes
        raw = (x.T * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, k + '.mp3')], input=raw, check=True)
        info[k] = {'loop': round(s.loop, 3)}; print(k, 'loop %.1f s' % s.loop, 'peak before rounding %.2f' % hot, os.path.getsize(os.path.join(OUT, k + '.mp3')) // 1024, 'kB')
    json.dump(info, open(p, 'w'), indent=1)
