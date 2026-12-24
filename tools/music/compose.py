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
OUT = os.environ.get('MUSIC_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'music')
TAIL = 5.0
MODES = {'royal': (1, 16/15, 5/4, 4/3, 3/2, 8/5, 15/8), 'home': (1, 9/8, 5/4, 4/3, 3/2, 5/3, 9/5), 'dawn': (1, 9/8, 5/4, 3/2, 5/3), 'plain': (1, 9/8, 6/5, 4/3, 3/2, 5/3, 9/5), 'dread': (1, 16/15, 6/5, 4/3, 3/2, 8/5, 9/5), 'war': (1, 6/5, 4/3, 3/2, 9/5)}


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
            slow = {'glide': .10, 'meend': .30}.get(orn, .035); c *= (frm / g) ** (1 / (1 + np.exp((t - slow * 1.6) / (slow * .34))) if orn == 'meend' else np.exp(-t / slow))      # meend: the long slide
            if orn == 'sway': c *= 1 + (s.hz(d + 1) / g - 1) * .30 * (1 - np.cos(2 * np.pi * 2.6 * t)) * np.clip(t / .5, 0, 1) * np.clip((L - t) / .3, 0, 1)      # leans slowly towards the note above and back
            if orn == 'kan': c *= np.where(t < .075, s.hz(d + 1) / g, 1.)      # a grace note from above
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

    # ---- people singing without words
    def choir(s, f, dur, who='men', vowel='a', n_=5, rise=.5):
        """Several throats on one note, each a little off the others in pitch, time and waver. f may be a list: (Hz, seconds) sung in one breath."""
        line = f if isinstance(f, list) else [(f, dur)]; n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((2, n))
        form = {'a': ((700, 110, 1), (1150, 130, .55), (2600, 220, .16)), 'o': ((430, 90, 1), (820, 110, .40), (2500, 220, .07))}[vowel]; lift = 1.15 if who == 'women' else 1.
        path = np.concatenate([np.full(int(d * SR) + 1, h) for h, d in line] + [np.full(n, line[-1][0])])[:n]
        for v in range(n_):
            late = int(s.r.uniform(0, .07) * SR); g = np.log2(np.concatenate([np.full(late, path[0]), path])[:n]); k = int(.09 * SR); g = np.convolve(np.pad(g, (k // 2, k - k // 2), mode='edge'), np.ones(k) / k, 'same')[k // 2:k // 2 + n]
            w = 2. ** (g + s.r.normal(0, 5) / 1200 + (.0055 * np.sin(2 * np.pi * s.r.uniform(4.6, 5.8) * t + s.r.uniform(0, 6)) + .0035 * np.sin(2 * np.pi * s.r.uniform(.4, .9) * t + s.r.uniform(0, 6))) * np.clip(t / .6, .15, 1))
            ph = 2 * np.pi * np.cumsum(w) / SR + s.r.uniform(0, 6); x = np.zeros(n); top = float(path.max())
            for h in range(1, int(4200 / top) + 1):
                fk = h * path; e = sum(a * np.exp(-.5 * ((fk - c * lift) / b) ** 2) for c, b, a in form) + .10 / h + (.5 if h == 1 else 0); x += e / h ** .55 * np.sin(h * ph + h * h)
            pan = (v / max(1, n_ - 1) - .5) * 1.3; a = (pan + 1) * np.pi / 4; out[0] += x * np.cos(a); out[1] += x * np.sin(a)
        env = np.clip(t / rise, 0, 1) ** 1.3 * np.clip((dur - t) / .55, 0, 1) ** 1.2; return out * env * .34 / n_ ** .6

    def voices(s, x, beat, vol, wet=1.2):
        i = int(beat * s.beat * SR); m = min(x.shape[1], s.n - i); s.dry[:, i:i + m] += x[:, :m] * vol; s.send[:, i:i + m] += x[:, :m] * vol * wet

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
# The tune of the game, five notes to the octave so that it fits every mode. Heard whole at the title, again in the first minutes of a match and,
# on the trumpets, at the victory: a tune becomes dear by coming back.
TUNE = [(3, 1.5), (4, .5), (5, 2, 'shake'), (4, 1.5), (3, .5), (4, 2), (3, 1), (2, 1), (1, .5), (2, .5), (3, 1), (1, 3, 'glide'), (_, 1)]                                 # 16
REPLY = [(2, 1.5), (3, .5), (5, 2), (7, 1, 'turn'), (6, .5), (5, .5), (4, 2, 'shake'), (4, 1), (3, .5), (2, .5), (1, 2, 'shake'), (0, 3, 'glide'), (_, 1)]                   # 16


class Song(Piece):
    """One melody over one unmoving drone, as Indian music has it: no chords. The harp and the singers follow the same line, each in its own way."""
    drum = .72      # the drums carry the tune and never cover it: all skins in these pieces are held down by this much
    def hand(s, k): return Piece.hand(s, k) * s.drum
    def war(s, deep=1.): return Piece.war(s, deep) * s.drum
    def rim(s): return Piece.rim(s) * s.drum

    def follow(s, notes, at, vol=.36, pan=-.3, octave=0, busy=True):
        """The harp shadows the tune: slides into the notes and strikes the long ones again."""
        for q in notes:
            if q[0] is not None:
                f = s.hz(q[0]) * 2. ** octave; orn = q[2] if len(q) > 2 else ''; s.put(s.pluck(f, 3, 1.05, slide=-2. if orn in ('meend', 'glide') else 1.6 if orn in ('shake', 'kan') else 0), at, vol * s.r.uniform(.88, 1.08), pan)
                if busy and q[1] >= 1.5:
                    for k in np.arange(1, q[1] - .4, .5): s.put(s.pluck(f if k % 1 == 0 else f / 2, 1.8, .9), at + k, vol * .42, pan + .12)
            at += q[1]

    def sung(s, notes, at, vol=.4, who='women', vowel='a', octave=1, n_=5):
        line, b0 = [], at
        for q in [*notes, (None, 0)]:
            if q[0] is None:
                if line: L = sum(d for _, d in line); s.voices(s.choir(line, L + .25, who, vowel, n_, .28), b0, vol)
                line = []; at += q[1]; b0 = at
            else: line.append((s.hz(q[0]) * 2. ** octave, q[1] * s.beat)); at += q[1]

    def blow(s, notes, at, vol):
        """Long trumpets on the tune, a second pair an octave below."""
        for q in notes:
            if q[0] is not None: f = s.hz(q[0]); s.put(s.horn(f, q[1] * s.beat + .12, .75, .35, .03), at, vol, -.3, 1.4); s.put(s.horn(f / 2 if q[0] > 3 else f, q[1] * s.beat + .12, .6, .35, .03), at, vol * .6, .35, 1.4)
            at += q[1]

    def pound(s, start, end, blows, vol=.6, every=4):
        """The great drums: (beat within the round, loudness, deep or not)."""
        b = start
        while b < end - 1e-6:
            for at, v, d in blows:
                if b + at < end - 1e-6: s.put(s.war(1.12 if d else .84), b + at, vol * v, -.08 if d else .14, .9)
            b += every

    def thrice(s, notes, at, vol=.5):
        """The closing phrase three times running, the last note falling on the first beat."""
        for k in range(3): s.sing(notes, at, vol, .15); s.follow(notes, at, vol * .8, busy=False); s.put(s.hand('X'), at, .5); at += sum(q[1] for q in notes)
        return at


def ganga():        # daybreak on the river
    s = Song('dawn', .74, 136, 7, .44); s.drone(0, 132, 4, .38)
    s.put(s.horn(SA * 1.5, 4.8, .32, 2.3), .5, .20, -.5, 2.4); s.put(s.horn(SA * 2, 5.2, .30, 2.5), 5.5, .16, .5, 2.4)
    s.sing([(-2, 1), (0, 4, 'meend'), (_, 1), (0, .5), (1, .5), (2, 3, 'sway'), (1, 1, 'kan'), (0, 2.5, 'meend'), (_, 1.5)], 3, .42, .1); s.harp('0 2 3 5', 17, .3, dur=3.5, step=.25)
    s.follow(TUNE, 20, .46); s.sing(REPLY, 36, .50, .15); s.follow(REPLY, 36, .24); s.beats('D..tN...G.t.N..t', 36, 52, .42, .3)
    # flute asks, harp answers
    ask = [[(5, .5), (6, .5), (7, 2, 'sway'), (6, .5, 'kan'), (5, .5)], [(7, 1.5, 'shake'), (6, .5), (5, 1, 'meend'), (4, 1)], [(5, .5), (4, .5), (3, 1, 'kan'), (4, .5), (5, 1.5, 'meend')], [(4, 1, 'shake'), (3, .5), (2, .5), (3, 2, 'sway')]]
    back = ['5 6 7 6 5 6 5~ .', '7 6 5 6 5 4 5~ .', '5 4 3 4 5 4 3~ .', '4 3 2 3 2 1 3~ .']
    for i, (q, h) in enumerate(zip(ask, back)): s.sing(q, 52 + 8 * i, .48, .2); s.harp(h, 56 + 8 * i, .46, -.3)
    s.beats('D.t.N.t.G.t.NtN.', 52, 80, .46); s.beats('DtNtDtNtGtTNtTNT', 80, 84, .6, .3)
    for b in (52, 68): s.sung([(0, 7), (_, 1), (0, 7)], b, .22, 'women', 'o'); s.sung([(3, 7), (_, 1), (3, 7)], b, .14, 'women', 'o', 0)
    # everyone on the one tune
    for q, b in ((TUNE, 84), (REPLY, 100)): s.sing(q, b, .50, .2); s.follow(q, b, .34); s.sung(q, b, .34); s.sung(q, b, .32, 'men', 'a', 0)
    s.beats('X.tDN.tt G.tTN.TT', 84, 116, .60)
    for b in range(84, 116, 4): s.put(s.war(), b, .40 if b % 8 == 4 else .26, 0, 1.2); s.put(s.tala(b % 8 == 4), b, .7, .4)
    end = s.thrice([(3, .5), (4, .5), (3, .5), (2, .5), (1, .5), (0, 1.5, 'glide')], 116); s.put(s.war(), end, .6); s.put(s.tala(), end, .9, .3); s.put(s.hand('X'), end, .6); s.harp('0+5', end, .5, dur=5)
    s.sing([(0, 2), (_, 1), (2, 1), (1, .5), (0, 3.5, 'meend')], end, .40, .1); return s


def evening():      # home from the fields: a swaying six, in the scale with the soft third
    s = Song('plain', .47, 162, 11, .40)
    for b in range(0, 156, 6): s.put(s.pluck(SA / 2, 4.5, .8), b, .40, -.1); s.put(s.pluck(SA * .75, 3.5, .8), b + 3, .24, .1); s.put(s.pluck(SA, 3, .8), b + 5, .18, .2)
    A = [(4, 2, 'kan'), (3, 1), (2, 3, 'sway'), (1, 1), (2, 1), (3, 1), (4, 3, 'shake'), (6, 2, 'glide'), (4, 1), (3, 2, 'kan'), (4, 1), (2, 1), (3, 1), (1, 1), (0, 2.5, 'meend'), (_, .5)]
    B = [(4, 1), (6, 1), (7, 1), (7, 3, 'sway'), (8, 2, 'glide'), (7, 1), (6, 2, 'kan'), (4, 1), (5, 2, 'shake'), (4, 1), (3, 2, 'kan'), (4, 1), (2, 1), (1, 1), (2, 1), (0, 2.5, 'meend'), (_, .5)]
    s.sing([(4, 5, 'sway'), (3, 1), (2, 1), (0, 4, 'meend')], 1, .34, .3); s.follow(A, 12, .46, busy=False); s.sing(A, 36, .48, .15); s.follow(A, 36, .26)
    s.sung(B, 60, .46); s.follow(B, 60, .30); s.sing([(_, 21), (4, 1), (2, 1), (0, 1)], 60, .3)
    s.sing(A, 84, .46, .2); s.sung(A, 84, .30); s.follow(A, 84, .30); s.sung(B, 108, .44); s.sung(B, 108, .30, 'men', 'a', 0); s.sing(B, 108, .40, .25); s.follow(B, 108, .30)
    s.beats('D.tN.tG.tN.t'.replace('.', '.'), 36, 84, .46, 0, .5); s.beats('D.tNtNG.tNTN', 84, 132, .54, 0, .5)
    for b in range(36, 132, 12): s.put(s.tala(b >= 84), b, .5, .4)
    for k, v in enumerate((.42, .36, .30)): s.follow([(3, 1), (2, 1), (1, 1), (0, 3, 'meend')], 132 + 6 * k, v, busy=False)
    s.sung([(0, 8)], 148, .26, 'women', 'o'); s.sing([(4, 2, 'kan'), (2, 1), (0, 5, 'meend')], 150, .30, .2); return s


def court():        # the king rides out
    s = Song('home', .55, 112, 17, .34); s.drone(0, 108, 4, .30)
    A = [(0, 1), (0, .5), (1, .5), (2, 1), (4, 1), (5, 1.5, 'shake'), (4, .5), (2, 2), (3, 1, 'kan'), (2, .5), (1, .5), (2, 1), (4, 1), (1, 2, 'shake'), (0, 1.5), (_, .5)]
    B = [(7, 1.5), (6, .5), (5, 1), (4, 1), (6, 1.5, 'shake'), (5, .5), (4, 2, 'sway'), (3, .5), (4, .5), (5, 1), (4, .5), (3, .5), (2, 1), (1, 1, 'kan'), (2, .5), (1, .5), (0, 1.5, 'glide'), (_, .5)]

    s.put(s.horn(SA * 1.5, 3.6, .4, 1.4), 0, .30, -.4, 2); s.put(s.horn(SA * 2, 3.4, .4, 1.4), 3.5, .28, .4, 2)
    s.beats('D...D...D.T.DTTT', 4, 8, .7, .4); s.blow(A, 8, .26); s.follow(A, 8, .34); s.sing(B, 24, .50, .2); s.follow(B, 24, .38)
    s.sung(A, 40, .48, 'men', 'a', 0, 7); s.follow(A, 40, .34); s.sing(A, 40, .30, .3); s.blow(B, 56, .22); s.sing(B, 56, .42, .2); s.follow(B, 56, .34); s.sung(B, 56, .34, 'men', 'a', 0)
    end = s.thrice([(4, .5), (5, .5), (4, .5), (3, .5), (2, .5), (1, .5), (0, 1), (_, 0)], 72, .5) + 0; assert end == 84
    s.beats('X.tTN.tT D.D.NtTt', 8, 72, .60); s.beats('X.X.X.TT X.TTXTXT', 72, 84, .6); s.beats('X.tTN.tT D.DTNtTT', 84, 100, .66)
    s.blow(A, 84, .26); s.sing(A, 84, .44, .2); s.follow(A, 84, .34); s.sung(A, 84, .42, 'men', 'a', 0, 7); s.sung(A, 84, .30)
    for b in range(8, 100, 2): s.put(s.war(), b, .50 if b % 8 == 0 else .28, -.05, .9); s.put(s.tala(b % 8 == 0), b, .55, .4)
    s.put(s.war(), 100, .8); s.put(s.tala(), 100, 1, .3); s.put(s.horn(SA * 1.5, 3.6, .4, 1.4), 100, .28, .3, 2); s.harp('0+4+7', 100, .5, dur=5); s.sing([(4, 1), (2, 1, 'kan'), (1, 1), (0, 4, 'meend')], 102, .30); return s


def ages():         # out of the far past: men on three tones, as the oldest recitation moves, and slowly a world around them
    s = Song('plain', .80, 88, 23, .50); s.drone(0, 84, 4, .36)
    V = [(0, 1), (0, 1), (-1, 1), (0, 2), (1, 1.5), (0, 1.5), (_, 0), (0, 1), (0, .5), (0, .5), (-1, 1), (0, 1), (1, 1), (0, 2.5), (_, .5)]      # 16
    for b, v, n_ in ((4, .34, 4), (20, .40, 6), (52, .46, 7)): s.sung(V, b, v, 'men', 'o' if b < 52 else 'a', 0, n_)
    s.sung(V, 52, .26, 'women', 'a', 1)
    for b in range(0, 84, 8): s.put(s.war(1.2), b, .36, 0, 1.6); b >= 20 and s.put(s.war(1.1), b + 3.5, .18, .1, 1.6); b >= 36 and s.put(s.tala(), b, .6, .4, 1.5)
    s.put(s.horn(SA, 5.5, .32, 2.6), 0, .20, -.5, 2.4)
    s.harp('0 . . 4 . 2 . . 3 . 2 1 0 . . .', 12, .34, -.3, dur=3.4); s.harp('0 4 7 4 6 4 3 4 2 3 4 3 2 1 0 . 0 4 7 4 8 7 6 4 3 4 2 1 0 . . .', 20, .34, -.3, dur=3)
    s.sing([(4, 2, 'kan'), (6, 1), (7, 3, 'sway'), (8, .5), (7, .5), (6, 1, 'glide'), (4, 3, 'shake'), (_, 1), (3, 1), (4, 1), (6, 1, 'kan'), (4, 1), (3, 1), (2, 1, 'shake'), (1, 1), (0, 4, 'meend'), (_, 1)], 36, .46, .2); s.follow([(4, 2), (6, 1), (7, 5), (4, 4), (3, 1), (4, 1), (6, 1), (4, 1), (3, 1), (2, 1), (1, 1), (0, 4)], 36, .26, busy=True)
    s.sing([(7, 3, 'sway'), (8, 1, 'glide'), (9, 2, 'shake'), (8, 1), (7, 1, 'kan'), (6, 1), (4, 1), (6, 1.5, 'shake'), (4, .5), (3, 1), (4, 1), (2, 1), (1, 1), (0, 3, 'meend')], 52, .42, .25)
    s.beats('D...N..tG...N.t.', 28, 52, .42, .3); s.beats('D.t.N.tt G.tTN.t.', 52, 70, .54)
    s.sung([(0, 3), (-1, 1), (0, 4)], 72, .34, 'men', 'o', 0); s.harp('4 . 3 . 2 . 1 . 0', 73, .36, -.2, dur=4); s.sing([(4, 1, 'kan'), (2, 1), (0, 4, 'meend')], 77, .30, .3); return s


def banners():      # strong, the first: the host gathers under its banners. One bold tune, handed from harp to trumpets to everyone
    s = Song('plain', .48, 160, 31, .38); s.drum = .52; s.drone(0, 156, 8, .30)
    H = [(0, .75), (0, .25), (2, .5), (3, .5), (4, 1.5, 'shake'), (3, .5), (4, .5), (6, .5), (4, .5), (3, .5), (2, 1), (3, 1, 'kan'), (0, .75), (0, .25), (2, .5), (3, .5), (4, 1), (6, 1), (7, 2.5, 'shake'), (6, .5), (4, 1)]
    K = [(7, .75), (7, .25), (8, .5), (7, .5), (6, 1.5, 'shake'), (4, .5), (6, .5), (4, .5), (3, .5), (2, .5), (3, 1), (4, 1, 'kan'), (2, .75), (3, .25), (4, .5), (3, .5), (2, .5), (1, .5), (-1, 1), (0, 3.5, 'glide'), (_, .5)]
    C = [(4, 3, 'shake'), (6, 1), (7, 3, 'sway'), (8, 1), (9, 2, 'shake'), (8, 1), (7, 1), (6, 2), (7, 1.5), (_, .5), (9, 2.5, 'sway'), (8, .5), (7, 1), (8, 1.5), (7, .5), (6, 1), (4, 1), (6, 1), (4, 1), (3, 1), (2, 1), (4, 3.5, 'shake'), (_, .5)]
    beat = ((0, 1, 1), (.75, .55, 0), (1.5, .7, 1), (2.5, .85, 1), (3, .5, 0), (3.5, .6, 0)); step = ((0, 1, 1), (1.5, .55, 0), (2, .8, 1), (3.5, .55, 0))
    s.pound(0, 16, ((0, 1, 1), (2.5, .4, 0)), .40); s.harp('0 . . 4 . 3 . 2 0 . . 4 . 6 7 .', 0, .40, -.1, dur=3); s.put(s.horn(SA * 1.5, 3.4, .42, 1.2), 4, .26, -.4, 2); s.put(s.horn(SA * 2, 3.4, .42, 1.2), 10, .26, .4, 2)
    riff = '0 0 4 0 3 0 2 1'      # the harp's galloping ground, under almost everything
    for b in [*range(8, 64, 4), *range(104, 148, 4)]: s.harp(riff if b % 8 == 0 else '0 0 4 0 6 4 3 2', b, .40, .28, SA / 2, 1.2)
    for b in range(64, 96, 4): s.harp('0 4 7 4 0 4 6 4', b, .32, .28, SA / 2, 1.6)
    s.follow(H, 16, .52, busy=False); s.sing(H, 16, .36, .2); s.beats('D...N..tG...N.t.', 16, 32, .50)
    s.blow(H, 32, .27); s.sung(H, 32, .46, 'men', 'a', 0, 7); s.follow(H, 32, .30, busy=False); s.sing(K, 48, .50, .2); s.sung(K, 48, .44, 'men', 'a', 0, 7); s.follow(K, 48, .34, busy=False); s.blow(K[-9:], 56, .20)
    s.pound(32, 64, step, .46); s.beats('D.t.N.tt G.t.NtN.', 32, 64, .56)
    s.sung(C, 64, .50, 'women', 'a', 1, 6); s.sing(C, 64, .44, .25); s.sung([(0, 7.5), (_, .5), (-1, 7.5), (_, .5), (0, 7.5), (_, .5), (4, 7.5), (_, .5)], 64, .34, 'men', 'o', 0); s.pound(64, 96, ((0, 1, 1),), .34, 8); s.beats('D...N.t.G...N..t', 64, 96, .46)
    call = [(0, .5), (2, .5), (3, .5), (4, 2, 'shake'), (_, .5)]; s.blow(call, 96, .28); s.blow([(4, .5), (6, .5), (7, .5), (7, 2, 'shake'), (_, .5)], 100, .28)      # trumpets call, all drums answer
    for b in (98, 102): [s.put(s.war(1.1 if k % 2 else .86), b + k * .5, .34 + .08 * k, .1, .9) for k in range(4)]
    for q, b in ((H, 104), (K, 120)): s.blow(q, b, .28); s.sing(q, b, .50, .2); s.sung(q, b, .46, 'men', 'a', 0, 7); s.sung(q, b, .36, 'women', 'a', 1); s.follow(q, b, .32, busy=False)
    s.pound(104, 136, beat, .60); s.beats('D.tTN.tt G.tTN.TT', 104, 136, .60)
    fall = [(4, .5), (6, .5), (4, .5), (3, .5), (2, .5), (3, .5), (0, 1)]; end = s.thrice(fall, 136, .52)
    for k in range(3): s.blow(fall, 136 + 4 * k, .20 + .04 * k); s.sung(fall, 136 + 4 * k, .40, 'men', 'a', 0, 7); s.pound(136 + 4 * k, 140 + 4 * k, ((0, 1, 1), (.5, .6, 0), (1, .8, 1), (1.5, .6, 0), (2, .8, 1), (3, 1.1, 1)), .60)
    s.put(s.war(1.2), end, 1.); s.put(s.hand('X'), end, .7); s.put(s.tala(), end, 1.3, .3); s.blow([(0, 5)], end, .30); s.blow([(4, 5)], end, .20); s.harp('0+4+7', end, .5, dur=5); s.sung([(0, 5)], end, .5, 'men', 'a', 0, 7)
    for b in range(32, 136, 4): s.put(s.tala(b % 8 == 0), b, .45, .42)
    s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 4, 'meend')], end + 4, .34, .2); return s


def tuskers():      # strong, the second: the king's elephants. Heavy and slow, in the scale with the half steps, then twice as fast
    s = Song('royal', .60, 132, 37, .42); s.drum = .55; s.drone(0, 128, 4, .40)
    E = [(0, 2), (1, .5, 'kan'), (0, .5), (2, 1), (3, 1.5, 'shake'), (2, .5), (1, 1, 'sway'), (0, 1), (2, 1), (3, 1), (4, 2, 'sway'), (5, 1.5, 'shake'), (4, .5), (3, .5), (2, .5), (1, .5), (0, .5)]
    F = [(4, 2), (5, 1, 'sway'), (4, 1), (7, 2.5, 'meend'), (6, .5), (5, 1), (4, 1), (3, 1), (2, 1.5, 'shake'), (1, .5), (0, 3.5, 'meend'), (_, .5)]
    tread = ((0, 1.1, 1), (1, .35, 0), (2, .85, 1), (3, .35, 0), (3.5, .45, 0)); run = ((0, 1.1, 1), (1.5, .6, 0), (2, .85, 1), (3, .4, 0), (3.5, .5, 0))
    s.put(s.horn(SA * 1.5, 4.2, .42, 1.6), .5, .32, -.45, 2.2); s.put(s.horn(SA * 2, 4.4, .42, 1.6), 5, .30, .45, 2.2)
    s.pound(4, 24, ((0, 1, 1),), .55); s.pound(24, 40, ((0, 1, 1), (2, .7, 1)), .55); s.pound(40, 56, tread, .55); s.blow(E, 8, .28); s.sung(E, 8, .46, 'men', 'o', 0, 7); s.beats('D...N...G..tN...', 8, 24, .5)
    s.blow(E, 24, .24); s.sung(E, 24, .50, 'men', 'a', 0, 7); s.sing(E, 24, .50, .2); s.follow(E, 24, .36); s.beats('D..tN.tt G.tTN.t.', 24, 40, .58)
    s.sing(F, 40, .52, .2); s.sung(F, 40, .46, 'women', 'a', 1, 6); s.sung(F, 40, .40, 'men', 'a', 0); s.follow(F, 40, .34); s.blow([(0, 3.5), (_, .5), (3, 3.5), (_, .5), (4, 3.5), (_, .5), (0, 3.5)], 40, .20); s.beats('D.tDN.tt G.tTN.TT', 40, 56, .62)
    # the dust settles: one flute, one harp; then the drums come back from far off
    s.sing(F, 56, .50, .1); s.follow(F, 56, .32); s.pound(56, 68, ((0, .6, 1),), .4); [s.put(s.war(1.1 if k % 4 else .9), 68 + k * .25, .08 + .036 * k, .1, 1.) for k in range(0, 16, 2)]
    for q, b in ((E, 72), (F, 88)): s.blow(q, b, .28); s.sing(q, b, .50, .2); s.sung(q, b, .48, 'men', 'a', 0, 7); s.sung(q, b, .38, 'women', 'a', 1); s.follow(q, b, .34)
    s.pound(72, 104, run, .66); s.beats('D.tTN.tt G.tTN.TT', 72, 104, .60)
    fall = [(4, .5), (5, .5), (4, .5), (3, .5), (2, .5), (1, .5), (0, 1)]; end = s.thrice(fall, 104, .54)
    for k in range(3): s.blow(fall, 104 + 4 * k, .20 + .04 * k); s.sung(fall, 104 + 4 * k, .42, 'men', 'a', 0, 7); s.pound(104 + 4 * k, 108 + 4 * k, run, .52 + .05 * k)
    s.put(s.war(1.25), end, 1.1); s.put(s.hand('X'), end, .7); s.put(s.tala(), end, 1.3, .3); s.blow([(0, 5)], end, .32); s.blow([(4, 5)], end, .2); s.sung([(0, 5)], end, .5, 'men', 'a', 0, 7); s.put(s.horn(SA * 2, 5, .42, 1.6), end, .28, .4, 2.2)
    for b in [*range(8, 56, 4), *range(72, 116, 4)]: s.put(s.tala(b % 8 == 0), b, .6, .42)
    s.sing([(2, 1, 'kan'), (1, 1, 'sway'), (0, 5, 'meend')], end + 5, .32, .2); return s


def start():
    s = Piece('dawn', .66, 96, 5, .30); s.drone(0, 96, 8, .30)
    s.beats('D..tN...G.t.N..t', 8, 92, .42, thin=.15)
    h = '0 2 3 . 2 3 5 . 3 2 1 2 0 . . .'; k = '3 5 6 5 3 . 2 3 1 2 3~ . 2 . 0 .'
    for b, x, p in ((0, h, -.25), (8, k, -.25), (16, h, -.25), (40, k, -.25), (48, h, -.25), (56, '5 . 3 5 6 5 3 2 3 . 1 2 0 . . .', -.1), (72, h, -.25), (80, k, -.25)): s.harp(x, b, .46, p)
    s.sing(TUNE, 24, .42); s.sing(REPLY, 64, .42)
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
    for d, b, L in ((3, 6, 1.5), (4, 7.5, .5), (5, 8, 2), (4, 10, 1.5), (3, 11.5, .5), (5, 12, 5)):      # the tune's first steps, on the long trumpets
        s.put(s.horn(s.hz(d), L * s.beat + .15, .8, .5, .04), b, .32, -.25, 1.4); s.put(s.horn(s.hz(d - 2), L * s.beat + .15, .7, .5, .04), b, .22, .3, 1.4)
    s.beats('X.TTN.TT D.tTNtNt', 6, 32, .75); s.sing([*REPLY[:11], (3, 1), (5, 4, 'glide')], 17.5, .50); s.harp('0+5 2 3 5 . 3 2 1 2 3 5 6 5 . 3 .', 17.5, .44)
    for b in range(6, 32, 2): s.put(s.war(), b, .55, 0, 1); s.put(s.tala(b % 4 == 2), b, .8, .4)
    for k in range(8): s.put(s.war(), 32 + k * .125, .3 + .04 * k)
    s.put(s.war(), 33.5, .9); s.put(s.tala(), 33.5, 1.2, .3); s.harp('0+2+3+5', 33.5, .6, 0, dur=5); s.put(s.horn(SA * 2, 3.6, .5, 1), 33.5, .30, 0, 2); return s


def defeat():
    s = Piece('dread', 1.0, 30, 41, .50)
    for b in (0, 6, 12, 18, 24): s.put(s.war(1.25), b, .52, 0, 1.4); s.put(s.pluck(SA / 2, 6, .7), b, .42, -.15)
    s.sing([(4, 2, 'shake'), (3, 1, 'glide'), (2, 1), (1, 2, 'glide'), (0, 2)], 1, .44); s.sing([(3, 1), (2, 1, 'shake'), (1, 1), (2, .5), (1, .5), (0, 1), (-1, 1, 'glide'), (0, 4, 'glide')], 11, .44)
    s.harp('7 . 5~ . 4 . 3 . 1~ . 0 . . .', 21, .40, .15); return s


OPENINGS = {'banners': banners, 'ganga': ganga, 'tuskers': tuskers, 'evening': evening, 'court': court, 'ages': ages}      # the start screen takes the next one each time the game is opened
ALL = {**OPENINGS, 'start': start, 'middle': middle, 'tension': tension, 'battle': battle, 'last': last, 'victory': victory, 'defeat': defeat}
LOUD = {'banners': -18, 'tuskers': -18, 'start': -21, 'middle': -20.5, 'tension': -21, 'battle': -17, 'last': -16.5, 'victory': -16.5, 'defeat': -19}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, 'pieces.json'); info = json.load(open(p)) if os.path.exists(p) else {}
    for k in sys.argv[1:] or ALL:
        s = ALL[k](); x = s.finish(); x -= x.mean(1, keepdims=True); m = x[:, :int(s.loop * SR)]; x *= 10 ** (LOUD.get(k, -18.5) / 20) / np.sqrt((m ** 2).mean()); hot = np.abs(x).max()
        x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .36 * np.tanh((np.abs(x) - .6) / .36)), x)      # rounds off the loudest strokes
        raw = (x.T * 32767).astype('<i2').tobytes()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, k + '.mp3')], input=raw, check=True)
        info[k] = {**info.get(k, {}), 'loop': round(s.loop, 3)}; print(k, 'loop %.1f s' % s.loop, 'peak before rounding %.2f' % hot, os.path.getsize(os.path.join(OUT, k + '.mp3')) // 1024, 'kB')
    json.dump(info, open(p, 'w'), indent=1)
