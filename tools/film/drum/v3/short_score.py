"""The sound of the small cuts, arranged for their length, each with a real end.   python short_score.py <folder with the voice lines> 30|15 <out, without ending>      b = beat of half a second; film second = b / 2"""
import sys; from band import *
V, KIND, OUT = sys.argv[1:4]; L30 = KIND == '30'; z = Film(30 if L30 else 15, 31); s = z.s; lay, air = z.lay, z.air; say = lambda k, t: z.say(f'{V}/{k:02d}.wav', t)
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
HIT = lambda b, v, bell=.8: (z.stroke(b, v, bell), s.put(s.war(1.25), b, .9, .1, 1.4, 0))
def war(b, cuts, guns, blow, end):      # from the first stroke of the battle to the blow that opens the wall
    z.bed(b, blow + 1, SA / 4, .62, .05, .6); z.bed(b, blow + .5, SA / 2, .36, .2, .5); z.stroke(b, 1.5, 1.); s.put(s.war(1.3), b, 1., .1, 1.4, 0); z.ost(b + .25, blow - .25, RIDE, .85, 1.1); z.ost(b + 1, blow - .25, RIDE, .3, .6, 1); s.beats('X.tTN.tT D.D.NtTt', b, blow - .5, .76, .2); s.pound(b, blow - .5, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .68)
    for c in cuts: z.stroke(c, 1.05, .4)
    for g in guns: z.stroke(g, 1.2, .4); z.volley(g / 2, 30, .05, -4.5)
    z.roll(blow - 1.5, blow, .3, .9); z.stroke(blow, 1.9, 1.2); s.put(s.war(1.3), blow, 1.3, .1, 1.4, 0); s.put(z.nagara(1., 1.35), blow, 1., 0, 1.5, 0); s.blow([(0, 1.6)], blow, .46); s.blow([(4, 1.6)], blow, .30)
    for k, t in enumerate(np.arange(b / 2, guns[0] / 2 - .2, .36)): lay(f'new/gallop_{k % 4 + 1}', t, -11.5 - z.r.uniform(0, 2), [-.5, .4, 0][k % 3], z.r.uniform(.9, 1.1))
    lay('new/charge_1', b / 2, -11, -.2); lay('new/horse_neigh_1', b / 2 + .4, -21, .4); air('new/battle_1', b / 2 + .1, blow / 2, -27, .2, .4, .4); lay('elephant_rumble_2', (b + 2) / 2, -9, .1, 1.1); z.step(cuts[0] / 2 + .3, -6, .1)
    w = blow / 2; lay('collapse_1', w, -5, -.25, .8, True); lay('collapse_2', w + .25, -7, .3, .75, True); lay('new/collapse_1', w, -3, .1, .9, True); lay('new/cannon_1', w, -6, 0, .7); lay('elephant_rumble_1', w + .35, -10, 0, 1.); z.rush(b * 12, .5, .3, -20, -.5, .5, 120, 3000, 103)
def name(b, last):      # the last stroke and its answer
    z.stroke(b, 1.75, 1., 2.4); s.put(s.war(1.3), b, 1., .1, 1.8, 0); s.put(z.nagara(1., 1.35), b, .9, 0, 2., 0)
    for d, v in ((0, .34), (4, .24), (7, .18)): s.blow([(d, last - b - 1)], b, v)
    s.harp('0+4+7', b, .5, dur=5.); z.bed(b, last, SA / 4, .5, .1, 3.)
def triumph(a, b, tune):
    z.bed(a, b + .5, SA / 4, .68, .3, .8); z.bed(a, b + .5, SA / 2, .46, .3, .8); z.bed(a, b + .5, SA * .75, .24, .6, .8); s.blow(tune, a, .36); s.sing(tune, a, .42, .15); s.follow(tune, a, .38); s.beats('D..tN.t.G.t.N.tt', a, b - .25, .62, .1); s.pound(a, b - .25, ((0, .95, 1), (1, .4, 0), (2, .75, 1), (3, .5, 0), (3.5, .45, 0)), .62); z.ost(a + .5, b - .25, '0 . 0 2 0 . 3 2', .50, .66); z.roll(b - 2, b, .1, .55)
if L30:
    # the drummer
    z.bed(0, 16.5, SA / 4, .70, .5, 2); z.bed(0, 7, SA / 2, .34, .5, 1); z.far(0, 1.3); z.stroke(2, 1.1, .3); s.harp('0 . 4 . 7 .', 3, .24, dur=2.5); [s.put(s.war(1.2), b, v, .1, 1.2) for b, v in ((3, .22), (3.5, .18), (4, .36), (4.5, .32))]; z.roll(4.75, 6, .08, .40)
    air('wind_1', 0, 3.2, -37, -.3, .2, .6); lay('new/tread_1', 1., -22, .05, 1.1)
    # the city, the festive elephant: the tune of the drum
    T = [*TUNE[:6], (4, 1.6)]; z.stroke(6, 1.15, .7); z.bed(6, 16.5, SA / 2, .36, .5, 1.5); s.sing(T, 6, .46, .12); s.follow(T, 6, .44, busy=False); s.beats('D..tN...G.t.N.tt', 6, 12, .46, .2); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 .', 6, .24, dur=2.4); s.blow([(0, 3), (4, 3)], 6, .16)
    z.stroke(12, 1., .6); s.beats('D.tTN.tT D.D.NtTt', 12, 15.75, .56, .2); s.pound(12, 15.75, ((0, .8, 1), (1.5, .45, 0), (2, .6, 1), (3.5, .4, 0)), .50); z.ost(12, 15.75, '0 . 0 2 0 . 3 2', .25, .45)
    z.rush(72, .5, .6, -17, 0, 0, 180, 5200, 100); air('market_1', 3., 8.1, -31, 0., .3, .5); air('village_1', 3.1, 6.3, -36, .3, .4, .5, 3.); lay('dove_1', 3.8, -30, -.4); lay('parakeet_1', 5., -33, .5)
    for p in (150, 168, 186): z.step(p / 24, -11, .05); z.bells(p / 24 + .03, -29, .05)
    lay('elephant_rumble_1', 6.3, -14, .1)
    # the storm
    for v, d, q in ((.5, .34, 0), (.2, .3, .2)): s.put(s.horn(SA, 1.3, d, .6), 16.1 + q, v, -.1 + q, 1.7, 0)
    z.stroke(16, .9, .3); z.ost(16.25, 19, '0 0 0 1 0 0 2 1', .5, .9); z.stroke(18, 1.25, .7); z.bed(16, 25, SA / 4, .5, .5, 1.5); z.bed(16, 19.5, SA * 16 / 15 / 2, .12, .5, .8)
    for n, db, pan in (('rain_gust_1', -27, -.35), ('rain_patter_1', -31, .35)): air(n, 7.95, 9.9, db, pan, .1, .5, 3.)
    for k, t in enumerate(np.arange(8.05, 9.4, .62)): lay(f'new/gallop_{k % 4 + 1}', t, -19, -.4 + .2 * k, 1.05)
    lay('thunder_near_1', 9., -5, .25, 1., True); lay('thunder_near_2', 9., -8, -.1, .9, True)
    # the morning: almost nothing
    z.stroke(19, .6, .3); s.sing([(0, 1.), (2, .5), (4, 2.4, 'shake')], 19.3, .22, .12); z.far(21.5, .5); air('wind_2', 9.5, 12.5, -35, .3, .4, .3, 5.); z.tread(10., 11.8, -27, -25, .45)
    war(25, (27, 29, 30), (32, 34), 37, 40); s.blow(BIG[:8], 25, .38); s.follow(BIG[:8], 25, .34, busy=False)
    # one stroke: the flag on the wall. One stroke: the drum remembers. The last stroke, and a roll that grows. The land
    F, N, Q, L, X = 39, 41, 45, 47, 48; HIT(F, 1.45); z.bed(F, Q + 1, SA / 4, .5, .1, 1); z.bed(F, Q + 1, SA / 2, .28, .2, 1); s.blow([(0, 1.), (4, 1.)], F, .20); HIT(N, 1.25, .6); s.harp('0+4 . 7 . 4 . 7 .', N, .28, dur=3.); [s.put(s.war(1.15), b, .16, .1, 1.2) for b in (43, 43.5)]; z.roll(44, Q, .06, .24)
    HIT(Q, 1.5, 1.); z.bed(Q, L + .5, SA / 4, .55, .1, .5); z.roll(Q + .5, L, .05, .55); HIT(L, 1.5, 1.); triumph(L, 52, [(0, 1), (2, .5), (3, .5), (4, 1.5), (6, .5), (4, .5), (3, .5)]); HIT(X, 1.45)
    air('wind_2', 19.5, 20.6, -33, -.2, .1, .3, 8.); air('wind_2', 23.4, 26., -34, -.2, .3, .4, 8.); [lay('new/clothfall_1', t, db, -.3, .75) for t, db in ((19.53, -20), (20., -24), (23.55, -22), (24.1, -26))]
    name(52, 60)
    for k, t in ((0, .12), (1, 4.2), (2, 6.16), (4, 9.72), (8, 19.75), (11, 22.58), (12, 26.75)): say(k, t)
    M = [(0, 0), (11.9, 0), (12.3, -30), (12.47, -60), (12.5, 0), (18.95, 0), (19.3, -36), (19.46, -50), (19.48, 0), (30, 0)]; W = [(0, 0), (12., 0), (12.4, -16), (12.5, 0), (18.95, 0), (19.3, -12), (19.46, -22), (19.5, -4), (21, 0), (30, 0)]; F = [(0, 0), (.03, 1), (28.3, 1), (29.9, 0), (30, 0)]
else:
    z.bed(0, 8, SA / 4, .5, .3, .4); z.far(0, 1.2); z.stroke(1, 1.15, .4); z.roll(1.75, 3, .08, .40); air('wind_1', 0, 1.7, -37, -.3, .2, .4)
    T = [(0, 1), (2, .5), (4, 2, 'shake'), (3, .5), (2, .7)]; z.stroke(3, 1.15, .7); z.bed(3, 8, SA / 2, .36, .4, .4); s.sing(T, 3, .46, .12); s.follow(T, 3, .44, busy=False); s.beats('D..tN...G.t.N.tt', 3, 7.5, .48, .2); s.harp('0+4 . 7 . 4 . 7 .', 3, .24, dur=2.); s.blow([(0, 2), (4, 2)], 3, .16); z.roll(6, 8, .08, .6)
    z.rush(36, .4, .6, -17, 0, 0, 180, 5200, 100); air('market_1', 1.5, 4., -31, 0., .3, .3); lay('dove_1', 2.3, -30, -.4)
    war(8, (10,), (12,), 14, 16); s.blow(BIG[:5], 8, .38); s.follow(BIG[:5], 8, .34, busy=False)
    HIT(16, 1.45, .9); triumph(16, 23, [(0, 1), (2, .5), (3, .5), (4, 2), (6, 1), (4, 1), (2, .8)]); HIT(18, 1.45); air('wind_2', 8., 11.5, -34, -.2, .3, .4, 8.); name(23, 30)
    for k, t in ((0, .08), (11, 8.08), (12, 11.95)): say(k, t)
    M = [(0, 0), (7.3, 0), (7.75, -26), (7.97, -40), (8., 0), (15, 0)]; W = [(0, 0), (7.3, 0), (7.9, -14), (8.3, -4), (15, 0)]; F = [(0, 0), (.03, 1), (13.6, 1), (14.9, 0), (15, 0)]
z.mix(M, W, OUT, target=-15., fx_db=-1.5, voice_over=8.3, fade=F)
