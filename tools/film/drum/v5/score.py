"""The sound of version 5, 79 seconds.   python score.py <folder with the voice lines> <out, without ending>      b = beat of half a second = 12 pictures; film second = b / 2
Built from the score of version 3: same instruments, same tune, new order. Everything is calculated; the noises are the free recordings of the game."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../v3', HERE + '/..']; from band import *
V, OUT = sys.argv[1:3]; END = 1896; z = Film(END / 24); s = z.s; P = lambda p: p / 24.; lay, air = z.lay, z.air
say = lambda k, t, g=0.: z.say(f'{V}/{k:02d}.wav', t, g)
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
def hit(b, v=1., f=.30):      # a word on the black: one great stroke, the horns under it, and air after it
    z.stroke(b, v, .7, 2.); s.put(s.war(1.2), b, .7 * v, .1, 1.5, 0); s.blow([(0, 2.4)], b, f); s.blow([(4, 2.0)], b, f * .5)
# --- 1  sand on the drum; far strokes; then the drummer in the night
z.bed(0, 19, SA / 4, .46, 2, 2); z.bed(4, 18, SA / 2, .18, 3, 2); z.stroke(0, .85, .4, 2.4); z.far(3, 1.4); z.far(4, 1.2); z.stroke(6, .55, .2, 2.); z.far(8, 1.5); z.roll(8, 9.6, .04, .22)
z.stroke(14, 1.05, .25); [s.put(s.war(1.2), b, .10 + .05 * (b - 15), .1, 1.2) for b in (15, 16, 16.5, 17)]; z.roll(16.5, 18, .05, .45); hit(18, 1.25)
# --- 2  kingdoms: the gate, the city in the light; the tune of the drum
z.bed(20.5, 52, SA / 4, .55, 1, 3); z.bed(21, 50, SA / 2, .34, 1.5, 3); z.bed(29, 49, SA * .75, .12, 2, 3); s.harp('0 . 4 . 7', 20.5, .24, dur=3.); z.roll(20.5, 23, .05, .30); z.stroke(23, 1.05, .5)
z.roll(25, 27, .06, .34); z.stroke(27, .8, .3); s.sing(TUNE, 27, .46, .12); s.follow(TUNE, 27, .44, busy=False); s.beats('D...N...G...N.t.', 23, 30, .36, .4); s.beats('D..tN...G.t.N.tt', 30, 37, .46, .2); z.stroke(30, 1.1, .8); s.blow([(0, 4), (4, 3)], 30, .15); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 .', 30, .24, dur=2.6)
z.stroke(37, .9, .7); s.beats('D.tTN.tT D.D.NtTt', 37, 42.5, .56, .2); s.pound(37, 43, ((0, .8, 1), (1.5, .45, 0), (2, .6, 1), (3.5, .4, 0)), .50); s.blow([(4, 2), (3, 1), (2, 1), (0, 2)], 37, .19); z.ost(37, 42, '0 . 0 2 0 . 3 2', .22, .42); z.stroke(41, .7, .3)
# --- 3  the conch is heard while the day still goes; then it is seen
def conch(b, v, d): s.put(s.horn(SA, d, .34, .55), b, v, -.1, 1.7, 0); s.put(s.horn(SA * .9985, d - .2, .30, .8), b + .2, v * .4, .3, 2., 0)
conch(43.4, .26, 1.6); z.stroke(44, .6); conch(46, .58, 2.6); z.bed(43, 69, SA / 4, .55, 1.5, 2.5); z.bed(44, 69, SA * 16 / 15 / 2, .10, 3, 2); s.harp('0 . 1 . 0 . 4', 47.5, .22, dur=3.); z.stroke(50, .7, .4); z.roll(50.5, 53, .06, .6); hit(53, 1.3)
# --- 4  the storm
z.ost(56, 67.25, '0 0 0 1 0 0 2 1', .40, .95); s.pound(56, 67, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .56); z.stroke(56, 1.0, .4); z.stroke(59, .8); z.stroke(62, 1.3, .8); s.blow([(0, 1.9), (1, 1.6)], 62, .28); z.stroke(65, .7, .3)
# --- 5  morning: everything leaves but one voice; the word; the silence before the charge
z.bed(65.5, 73, SA / 4, .48, 1, 2.); z.bed(66, 72, SA / 2, .26, 1, 2.); s.sing([(0, 1.5), (2, .5), (4, 2.6, 'shake'), (3, .7), (2, .7)], 66.2, .24, .12); z.far(70, .6); z.roll(71.5, 74, .05, .5); hit(74, 1.2)
# --- 6  war: one stroke, and everything
Wa = 77; z.bed(Wa, 103, SA / 4, .62, .05, .6); z.bed(Wa, 102, SA / 2, .36, .2, .6); z.stroke(Wa, 1.5, 1.); s.put(s.war(1.3), Wa, 1., .1, 1.4, 0)
z.ost(Wa + .25, 88, RIDE, .80, 1.05); z.ost(78, 88, RIDE, .30, .5, 1); s.beats('X.tTN.tT D.D.NtTt', Wa, 88, .76, .2); s.pound(Wa, 87.75, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .68); s.blow(BIG, Wa, .38); s.follow(BIG, Wa, .34, busy=False)
for b, v in ((80, 1.1), (82.5, 1.05), (84.5, 1.1), (86, 1.15)): z.stroke(b, v, .4)      # the cuts
z.roll(86, 88, .25, .7); z.stroke(88, 1.25, .4); z.ost(88.75, 97, '0 . 0 2 0 . 3 2', .95, 1.1); s.pound(89, 96.75, ((0, .9, 1), (1, .6, 0), (1.5, .6, 1), (2, .9, 1), (3, .7, 0), (3.5, .5, 0)), .72); s.blow([(0, 2.6), (1, 2.6)], 89, .28); z.stroke(91, .9, .3); z.stroke(92, 1.25, .4); s.blow([(3, 1.3), (4, 1.3)], 94.2, .30); s.beats('D.D.NtTt', 93, 97, .62, .3); z.roll(95, 97, .2, .6)
# --- 7  the drum in the sun and the wall: three blows, then nothing
z.stroke(97, 1.1, .5); z.roll(97.25, 99, .2, .8); z.stroke(99, 1.45, .6); s.blow([(0, 1.6), (1, .0 + .5)], 99, .30); w = 1210 / 12
z.stroke(w, 1.9, 1.2); s.put(s.war(1.3), w, 1.3, .1, 1.4, 0); s.put(z.nagara(1.0, 1.35), w, 1., 0, 1.5, 0); s.blow([(0, 2.2)], w, .46); s.blow([(4, 2.2)], w, .30)
# --- 8  the drum remembers: one stroke for each name
NB = (107, 111, 115, 119, 122, 125); z.bed(107, 131, SA / 4, .36, 1, 2, .66); z.bed(112, 131, SA / 2, .18, 3, 2, .46); z.bed(118, 131, SA * .75, .05, 3, 2, .22)
for k, b in enumerate(NB):
    z.stroke(b, .95 + .07 * k, .30 + .05 * k, 2.); s.put(s.war(1.2), b, .35 + .09 * k, .1, 1.5, 0)
    if k: [s.put(s.war(1.15), b - 1 + h, .12 + .04 * k, .1, 1.2) for h in (0, .5)]
    s.harp(('0+4 . 7 . 4 .', '0+3 . 7 . 3 .', '2+4 . 7 . 6 .')[k % 3], b + .5, .22 + .014 * k, dur=3.2)
s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 2), (3, 1), (2, 1), (0, 3, 'glide')], 108.5, .26, .2); z.ost(117, 128, '0 . 0 0 2 . 3 2', .10, .70); s.blow([(0, 3), (2, 3), (3, 3), (4, 1)], 118, .15); z.roll(125.5, 128, .08, .6)
# --- 9  the flag and the army on the plain: the whole band, the tune as large as it can be
z.bed(128, 139, SA / 4, .68, .5, 1.); z.bed(128, 139, SA / 2, .46, .5, 1.); z.bed(128, 139, SA * .75, .24, 1, 1.); z.stroke(128, 1.2, .9); z.stroke(131, 1.3, 1.1)
SW = [*BIG, (6, 1), (4, 1), (3, .5), (2, .5), (0, 3.)]; SW_ = []; q = 0.
for n in SW:
    if q + n[1] > 9.6: break
    SW_.append(n); q += n[1]
s.blow(SW_, 128, .36); s.blow([(4, 3), (4, 3), (4, 3)], 128.5, .15); s.sing(SW_, 128, .42, .15); s.follow(SW_, 128, .38); s.beats('D..tN.t.G.t.N.tt', 128, 137, .62, .1); s.pound(128, 137, ((0, .95, 1), (1, .4, 0), (2, .75, 1), (3, .5, 0), (3.5, .45, 0)), .62); z.ost(129, 137, '0 . 0 2 0 . 3 2', .50, .66); z.stroke(134, 1., .6); z.roll(135.5, 137.4, .1, .6)
# --- 10  the name: one stroke, and its long answer; then the last card on a quieter one
b = 138; z.stroke(b, 1.75, 1., 2.6); s.put(s.war(1.3), b, 1., .1, 1.8, 0); s.put(z.nagara(1.0, 1.35), b, .9, 0, 2., 0)
for d, v, l in ((0, .34, 9), (4, .24, 8), (7, .18, 7)): s.blow([(d, l)], b, v)
s.harp('0+4+7', b, .5, dur=6.); z.bed(b, 157, SA / 4, .5, .1, 3.); hit(148, 1.0, .22); z.stroke(150, .6, .3, 2.2); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 3.4, 'meend')], 148.5, .36, .1); s.harp('0 . 4 . 7', 149, .26, dur=4.)
# ================= the world.  d = this film minus version 3, in seconds
air('wind_1', 0, 10.4, -37, -.3, 1.2, .5); lay('new/clothfall_2', .05, -24, 0, .6); lay('new/ballearth_2', .1, -24, -.2, .6)
for k in range(5): lay('new/clothfall_3', .5 + .8 * k, -31, -.4 + .2 * k, .7)      # sand that falls back on the skin
air('crickets_1', 5., 9.1, -54, .5, 1.2, .2); lay('new/tread_1', P(168), -22, .05, 1.1)
d = 1.5; air('fire_2', 10.6, 12.5, -40, -.5, .6, 1.); lay('new/gate_close_1', P(272), -13, 0, .7, True); lay('gate_open_1', P(274), -10, 0., .62); lay('gate_open_2', P(280), -12, .1, .5); lay('new/gate_open_2', P(286), -14, -.2, .6); lay('creak_2', P(276), -19, .25, .62); lay('new/creak_1', P(288), -21, -.25, .6)
for k in range(13): lay('coins_2', 11.45 + k * .13, -36 - .4 * k, -.5 if k % 2 else .5, .42)      # the chains of the gate
air('market_1', 12.1, 19.7, -31, 0., 1.4, 1.6); air('village_1', 12.7, 21.5, -36, .3, 1.4, 1.6, 3.)
for t, n, db, pan in ((11.4, 'dove_1', -30, -.4), (12.4, 'parakeet_1', -33, .5), (13.2, 'dove_2', -30, .3), (14.9, 'parakeet_2', -34, -.5), (16.2, 'dove_3', -31, .1)): lay(n, t + d, db, pan)
for k in range(9): lay('new/clothfall_2', 12.7 + .09 * k, -33, -.1 + .03 * k, 1.9)
z.rush(444, .8, .8, -16, -.7, .7, 120, 3000, 101)
for p in (458, 476, 496, 518): z.step(P(p), -11, .05); z.bells(P(p) + .03, -29, .05)
lay('elephant_rumble_1', 19., -13, .1); lay('elephant_rumble_3', 20.5, -15, 0.); air('crickets_1', 21.7, 26.4, -52, .4, 1.5, .2); air('fire_1', 22.2, 26.4, -38, .35, .8, .2, 4.)
for n, db, pan in (('rain_gust_1', -27, -.35), ('rain_patter_1', -31, .35), ('rain_hush_1', -32, 0)): air(n, 28., 33.2, db, pan, .05, .9, 3.)
air('wind_2', 26.5, 33.5, -33, .2, .5, 1.)
for k, t in enumerate(np.arange(28.05, 32.1, .62)): lay(f'new/gallop_{k % 4 + 1}', t, -19 - 1.0 * k, -.55 + .1 * k, 1.05)
lay('thunder_near_1', P(744), -5, .25, 1., True); lay('thunder_near_2', P(744), -8, -.1, .9, True); lay('thunder_2', P(760), -13, -.3); lay('new/horse_neigh_2', 30.5, -24, -.3)
d = 2.5; air('wind_2', 32.3, 37., -34, .3, 1., .25, 5.); air('wind_1', 33., 37., -40, -.4, 1., .3, 7.); lay('horse_snort_1', 31.9 + d, -23, .6); z.tread(33.1, 34.8, -27, -25, .45)
for t in (30.9, 31.8, 32.7): lay('new/clothfall_3', t + d, -32, -.5 + .3 * (t - 31), .8)
for t in (31.3, 32.2, 33.0): lay('new/shield_2', t + d, -36, -.4, .7)
d = 4.; 
for k, t in enumerate(np.arange(34.5, 38.9, .36)): lay(f'new/gallop_{k % 4 + 1}', t + d, -11.5 - z.r.uniform(0, 2), [-.5, .4, 0][k % 3], z.r.uniform(.9, 1.1))
lay('new/charge_1', 34.5 + d, -11, -.2); lay('charge_1', 36.9 + d, -12, .3); lay('new/horse_neigh_1', 34.9 + d, -21, .4); lay('new/horse_neigh_3', 37.5 + d, -22, -.4)
air('new/battle_1', 38.6, 50.3, -27, .2, .6, .3); air('new/battle_2', 42., 50.3, -28, -.4, 1., .3, 4., 2500)
for k in range(26): t = 38.8 + .33 * k + z.r.uniform(-.1, .1); lay(['new/shield_1', 'new/shield_2', 'shield_1', 'new/sword_1'][k % 4], t, -27 - z.r.uniform(0, 5) if k % 4 < 3 else -33, z.r.uniform(-.8, .8), z.r.uniform(.8, 1.05))
for p in (972, 984, 1022, 1030): z.step(P(p), -6, .1)
lay('elephant_rumble_2', P(962), -9, .1, 1.1); z.bells(P(972), -30); z.bells(P(1022), -30); z.volley(P(1056), 34, .05, -4.5); z.volley(P(1105), 34, .05, -4); z.rush(1092, .6, .7, -19, .7, -.5, 90, 1200, 106)
for k, t in enumerate(np.arange(47., 48.5, .22)): lay(f'new/march_{k % 4 + 1}', t, -19 + 1.2 * k, -.4 + .1 * k, 1.25)
lay('new/charge_3', 46.9, -15, 0., 1.05)
for p, db, rate in zip((1188, 1210), (-8, -2), (.75, .62)): lay('ballstone_1', P(p), db, -.1, rate); lay('new/ballstone_1', P(p), db - 2, .15, rate); lay('ballstone_2', P(p) + .03, db - 3, .2, rate)
lay('elephant_rumble_1', P(1180), -10, 0, 1.); w3 = P(1210); lay('collapse_1', w3, -5, -.25, .8, True); lay('collapse_2', w3 + .25, -7, .3, .75, True); lay('new/collapse_1', w3, -3, .1, .9, True); lay('new/cannon_1', w3, -6, 0, .7); z.step(P(1244), 0, .05)
for k in range(6): lay('new/ballearth_2', 51.6 + .2 * k + z.r.uniform(0, .08), -19 - k, z.r.uniform(-.6, .6), 1.5)
air('wind_1', 51.8, 66., -43, .3, 1.5, 2., 9.)
d = -1.; air('wind_2', 63.8, 72.2, -34, -.2, .4, 1.5, 8.); [lay('new/clothfall_1', t + d, -23 - 3 * k, -.3, .75) for k, t in enumerate((65.05, 65.6, 66.3, 67.1, 68.))]; z.tread(65.2, 71., -21, -25, .5); air('wind_1', 72., 78.6, -44, .2, 1., 1.5, 9.)
# ================= the narrator
for k, t in enumerate((5.55, 14.6, 24.05, 32.9, 35.0, 64.05, 66.45, 69.9)): say(k, t)
# ================= silence after the broken wall, a small one before the name
music = [(0, -3), (.05, 0), (51.7, 0), (52.5, -34), (53.42, -60), (53.47, 0), (68.7, 0), (68.97, -30), (68.99, 0), (90, 0)]
world = [(0, 0), (51.9, 0), (52.6, -12), (53.42, -26), (53.5, -6), (55, 0), (68.6, 0), (68.9, -18), (69.1, -6), (73., -8), (90, -8)]
z.mix(music, world, OUT, target=-15., fx_db=-1.5, voice_over=8.5, fade=[(0, 0), (.02, 1), (76.6, 1), (78.9, .0), (80, 0)])
