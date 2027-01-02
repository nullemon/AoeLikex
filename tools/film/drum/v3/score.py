"""The sound of version 3, 81.5 seconds.   python score.py <folder with the voice lines> <out, without ending>      b = beat of half a second = 12 pictures; film second = b / 2"""
import sys; from band import *; from plan import *
V, OUT = sys.argv[1:3]; z = Film(END / 24); s = z.s; P = lambda p: p / 24.; Bt = lambda p: p / 12.
say = lambda k, t, g=0.: z.say(f'{V}/{k:02d}.wav', t, g)
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
# --- 1  the awakening: black, one drum a valley away, the wind; then the drummer himself
z.bed(0, 24, SA / 4, .42, 3, 3); z.bed(6, 20, SA / 2, .16, 3, 3); z.far(1, 1.7); z.far(5, 1.1); z.far(8, 1.2)
z.stroke(Bt(132), 1.0, .25); [s.put(s.war(1.2), b, .10 + .03 * (b - 12), .1, 1.2) for b in (13, 14, 14.5)]; z.stroke(Bt(180.7), 1.05, .2)
# --- 2  kingdoms: the gate waits, opens, the city lies in the light; the tune of the drum, whole
z.bed(17, 45, SA / 4, .55, 2, 3); z.bed(19, 43, SA / 2, .34, 2, 3); z.bed(26, 42, SA * .75, .12, 2, 3); s.harp('0 . 4 . 7 . 4 7', 17, .24, dur=3.); z.roll(17.5, 20, .05, .30); z.stroke(20, 1.0, .5)
z.roll(21.5, 24, .06, .34); z.stroke(24, .8, .3); s.sing(TUNE, 24, .46, .12); s.follow(TUNE, 24, .44, busy=False); s.beats('D...N...G...N.t.', 20, 27, .36, .4); s.beats('D..tN...G.t.N.tt', 27, 33.75, .46, .2); z.stroke(27, 1.1, .8); s.blow([(0, 4), (4, 3)], 27, .15); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 .', 27, .24, dur=2.6)
# --- 3  the festive elephant: heavier, fuller
z.stroke(34, .9, .7); s.beats('D.tTN.tT D.D.NtTt', 34, 39.5, .56, .2); s.pound(34, 40, ((0, .8, 1), (1.5, .45, 0), (2, .6, 1), (3.5, .4, 0)), .50); s.blow([(4, 2), (3, 1), (2, 1), (0, 2)], 34, .19); z.ost(34, 39, '0 . 0 2 0 . 3 2', .22, .42); z.stroke(38, .7, .3)
# --- 4  the threat: the conch is heard while the day still goes; then it is seen
def conch(b, v, d): s.put(s.horn(SA, d, .34, .55), b, v, -.1, 1.7, 0); s.put(s.horn(SA * .9985, d - .2, .30, .8), b + .2, v * .4, .3, 2., 0)
conch(40.4, .26, 1.6); z.stroke(41, .6); conch(43, .58, 2.6); z.bed(40, 62, SA / 4, .55, 1.5, 2.5); z.bed(41, 62, SA * 16 / 15 / 2, .10, 3, 2); s.harp('0 . 1 . 0 . 4 . 3 1', 44.5, .22, dur=3.); z.stroke(48, .7, .4); conch(48.6, .30, 2.); z.roll(47, 51, .06, .55); z.stroke(50.5, .9, .3)
z.ost(50.5, 60.25, '0 0 0 1 0 0 2 1', .34, .95); s.pound(51, 60, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .56); z.stroke(54, .7); z.stroke(57, 1.25, .8); s.blow([(0, 1.9), (1, 1.6)], 57, .28)
# --- 5  before the storm: everything leaves, one after the other
z.stroke(Bt(724), .7, .3); z.bed(60, 67, SA / 4, .48, 1, 2.2); z.bed(60.5, 66, SA / 2, .26, 1, 2.2); s.sing([(0, 1.5), (2, .5), (4, 2.6, 'shake'), (3, .7), (2, .7)], 60.6, .24, .12); s.harp('0 . 4 . 7 . . . 0 .', 61, .16, dur=3.); z.far(63.3, .55); z.far(65.3, .35)
# --- 6  war: one stroke, and everything
Wa = 69; z.bed(Wa, 101, SA / 4, .62, .05, .6); z.bed(Wa, 99, SA / 2, .36, .2, .6); z.stroke(Wa, 1.5, 1.); s.put(s.war(1.3), Wa, 1., .1, 1.4, 0)
z.ost(Wa + .25, 80, RIDE, .80, 1.05); z.ost(70, 80, RIDE, .30, .5, 1); s.beats('X.tTN.tT D.D.NtTt', Wa, 80, .76, .2); s.pound(Wa, 79.75, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .68); s.blow(BIG, Wa, .38); s.follow(BIG, Wa, .34, busy=False)
for b, v in ((72, 1.1), (74.5, 1.05), (76.5, 1.1), (78, 1.15)): z.stroke(b, v, .4)      # the cuts
z.roll(78, 80, .25, .7); z.stroke(80, 1.25, .4); z.ost(80.75, 91, '0 . 0 2 0 . 3 2', .95, 1.1); s.pound(81, 90.75, ((0, .9, 1), (1, .6, 0), (1.5, .6, 1), (2, .9, 1), (3, .7, 0), (3.5, .5, 0)), .72); s.blow([(0, 2.6), (1, 2.6)], 81, .28); z.stroke(83, .9, .3); z.stroke(84, 1.25, .4); s.blow([(3, 1.5), (4, 2.5)], 86.5, .30); s.beats('D.D.NtTt', 86, 91, .62, .3); z.stroke(89, 1., .4); z.roll(89, 91, .2, .6)
z.stroke(91, 1.3, .6); z.ost(91.25, 98, '0 0 1 0 0 0 2 1', .55, 1.1); z.ost(94, 98, '0 0 1 0 0 0 2 1', .3, .6, 1)
# --- 7  the wall: three blows, then nothing (after it the beat starts anew, with the flag)
w = [Bt(p) for p in STROKE['wall']]; z.stroke(w[0], 1.15, .3); z.stroke(w[1], 1.3, .4); z.roll(w[1] + .25, w[2], .3, .9); s.blow([(0, 1.8), (1, 2.0)], w[0], .30)
z.stroke(w[2], 1.9, 1.2); s.put(s.war(1.3), w[2], 1.3, .1, 1.4, 0); s.put(z.nagara(1.0, 1.35), w[2], 1., 0, 1.5, 0); s.blow([(0, 2.2)], w[2], .46); s.blow([(4, 2.2)], w[2], .30)
# --- 8  one stroke, and the flag stands on the wall; then the drum remembers: one stroke for each name
F, N, Q, L, X = (Bt(p) for p in (STROKE['flag'], N0, STROKE['last'], STROKE['land'], STROKE['sky'])); HIT = lambda b, v, bell=.8: (z.stroke(b, v, bell), s.put(s.war(1.25), b, .9, .1, 1.4, 0))
HIT(F, 1.45); z.bed(F, N + 1, SA / 4, .5, .1, 1.5); z.bed(F, N + 1, SA / 2, .30, .2, 1.5); z.bed(F, N + 1, SA * .75, .14, .3, 1.5); s.blow([(0, 1.3), (4, 1.6)], F, .22); z.roll(N - 1, N, .08, .24)
z.bed(N - .5, Q + 1, SA / 4, .34, 2, 2, .62); z.bed(N + 7, Q + 1, SA / 2, .18, 3, 2, .42); z.bed(N + 13, Q + 1, SA * .75, .05, 3, 2, .17)
for k in range(8):
    b = N + k * NL / 12; HIT(b, 1.2 if k == 0 else 1. + .03 * k, .6)
    if k: [s.put(s.war(1.15), b - 1 + h, .10 + .03 * k, .1, 1.2) for h in (0, .5)]
    s.harp(('0+4 . 7 . 4 .', '0+3 . 7 . 3 .', '2+4 . 7 . 6 .', '0+4 . 7 . 4 .')[k % 4], b, .20 + .012 * k, dur=3.2)
s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 2), (3, 1), (2, 1), (0, 3, 'glide')], N + .5, .24, .2); z.ost(N + 12, Q, '0 . 0 0 2 . 3 2', .10, .55); s.blow([(0, 3), (2, 3), (3, 3), (4, 3)], N + 12, .13); z.roll(Q - 2, Q, .08, .36)
# --- 9  the last stroke of the drum, a soft roll that grows, and then the land: the whole band, the tune of the drum as large as it can be
HIT(Q, 1.5, 1.); z.bed(Q, L + .5, SA / 4, .55, .1, .6); s.harp('0+4 . 7 . 4 .', Q, .24, dur=2.5); z.roll(Q + .5, L, .05, .58)
E_ = L + 14.6; z.bed(L, E_, SA / 4, .68, .2, 2.); z.bed(L, E_, SA / 2, .46, .3, 2.); z.bed(L, E_ - .5, SA * .75, .24, .6, 2.); z.bed(L + 2, E_ - .5, SA, .15, 1.5, 2.)
HIT(L, 1.5, 1.1); SW = [*BIG[:8], (3, 1), (4, 1.5), (3, .5), (2, .5), (0, 2.8)]; s.blow(SW, L, .36); s.blow([(4, 4), (4, 4), (4, 3.5)], L, .16); s.sing(SW, L, .42, .15); s.follow(SW, L, .38)
s.beats('D..tN.t.G.t.N.tt', L, L + 12.75, .62, .1); s.pound(L, L + 12.75, ((0, .95, 1), (1, .4, 0), (2, .75, 1), (3, .5, 0), (3.5, .45, 0)), .62); z.ost(L + .5, L + 12.5, '0 . 0 2 0 . 3 2', .50, .62)
HIT(X, 1.5, 1.); z.stroke(L + 8, 1., .6); z.stroke(L + 12, .9, .6)
# --- 10  the name: one last stroke, and its long answer
b = Bt(STROKE['title']); z.stroke(b, 1.75, 1., 2.6); s.put(s.war(1.3), b, 1., .1, 1.8, 0); s.put(z.nagara(1.0, 1.35), b, .9, 0, 2., 0)
for d, v, l in ((0, .34, 10), (4, .24, 9), (7, .18, 8)): s.blow([(d, l)], b, v)
s.harp('0+4+7', b, .5, dur=6.); z.bed(b, 163.5, SA / 4, .5, .1, 4.); z.stroke(b + 8, .45, .2, 2.4); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 3.4, 'meend')], b + 7.5, .34, .1); s.harp('0 . 4 . 7', b + 8, .26, dur=4.)
# ================= the world
lay, air = z.lay, z.air
air('wind_1', 0, 9., -37, -.3, 1.2, 2.5); air('crickets_1', 2.6, 8.4, -58, .5, 1.5, 1.); air('fire_1', 3.4, 8.3, -50, .3, 1., 1.)
for p in (132, 180.7): lay('new/tread_1', P(p), -22, .05, 1.1)
z.rush(206, .55, .9, -15, 0, 0, 180, 5200, 100)
air('fire_2', 7.9, 11., -40, -.5, .8, 1.); lay('new/gate_close_1', P(236), -13, 0, .7, True); lay('gate_open_1', P(238), -10, 0., .62); lay('gate_open_2', P(244), -12, .1, .5); lay('new/gate_open_2', P(250), -14, -.2, .6); lay('creak_2', P(240), -19, .25, .62); lay('new/creak_1', P(252), -21, -.25, .6)
for k in range(13): lay('coins_2', 9.95 + k * .13, -36 - .4 * k, -.5 if k % 2 else .5, .42)      # the chains of the gate
air('market_1', 10.6, 18.2, -31, 0., 1.4, 1.6); air('village_1', 11.2, 20., -36, .3, 1.4, 1.6, 3.)
for t, n, db, pan in ((11.4, 'dove_1', -30, -.4), (12.4, 'parakeet_1', -33, .5), (13.2, 'dove_2', -30, .3), (14.9, 'parakeet_2', -34, -.5), (16.2, 'dove_3', -31, .1)): lay(n, t, db, pan)
for k in range(9): lay('new/clothfall_2', 11.2 + .09 * k, -33, -.1 + .03 * k, 1.9)      # the birds rise from the street
z.rush(408, .8, .8, -16, -.7, .7, 120, 3000, 101)
for p in (422, 440, 460, 482): z.step(P(p), -11, .05); z.bells(P(p) + .03, -29, .05)
lay('elephant_rumble_1', 17.5, -13, .1); lay('elephant_rumble_3', 19.0, -15, 0.)
air('crickets_1', 20.2, 25.8, -52, .4, 1.5, 1.); air('fire_1', 20.7, 26., -38, .35, .8, .8, 4.)
for k in range(12): lay('fire_2' if 0 else 'new/clothfall_1', 24. + k * .13, -38, -.6 + .1 * k, 1.5)      # lamp after lamp
z.rush(611, .5, .6, -14, -.9, .9, 110, 2200, 102)
for n, db, pan in (('rain_gust_1', -27, -.35), ('rain_patter_1', -31, .35), ('rain_hush_1', -32, 0)): air(n, 25.2, 30.7, db, pan, .4, .9, 3.)
air('wind_2', 25.2, 31., -33, .2, .5, 1.)
for k, t in enumerate(np.arange(25.4, 29.6, .62)): lay(f'new/gallop_{k % 4 + 1}', t, -19 - 1.0 * k, -.55 + .1 * k, 1.05)
lay('thunder_near_1', P(684), -5, .25, 1., True); lay('thunder_near_2', P(684), -8, -.1, .9, True); lay('thunder_2', P(700), -13, -.3); lay('new/horse_neigh_2', 28.0, -24, -.3)
# the morning
air('wind_2', 29.8, 35., -34, .3, 1., .25, 5.); air('wind_1', 30.5, 34.5, -40, -.4, 1., .3, 7.); lay('horse_snort_1', 31.9, -23, .6); z.tread(30.6, 32.3, -27, -25, .45)
for t in (30.9, 31.8, 32.7, 33.3): lay('new/clothfall_3', t, -32, -.5 + .3 * (t - 31), .8)      # flags
for t in (31.3, 32.2, 33.0): lay('new/shield_2', t, -36, -.4, .7)
# the charge
for k, t in enumerate(np.arange(34.5, 38.9, .36)): lay(f'new/gallop_{k % 4 + 1}', t, -11.5 - z.r.uniform(0, 2), [-.5, .4, 0][k % 3], z.r.uniform(.9, 1.1)); 
lay('new/charge_1', 34.5, -11, -.2); lay('charge_1', 36.9, -12, .3); lay('new/horse_neigh_1', 34.9, -21, .4); lay('new/horse_neigh_3', 37.5, -22, -.4)
air('new/battle_1', 34.6, 48.9, -27, .2, .6, .6); air('new/battle_2', 38., 48.9, -28, -.4, 1., .6, 4., 2500)
for k in range(26): t = 34.8 + .33 * k + z.r.uniform(-.1, .1); lay(['new/shield_1', 'new/shield_2', 'shield_1', 'new/sword_1'][k % 4], t, -27 - z.r.uniform(0, 5) if k % 4 < 3 else -33, z.r.uniform(-.8, .8), z.r.uniform(.8, 1.05))
for p in (876, 888, 926, 934): z.step(P(p), -6, .1)
lay('elephant_rumble_2', P(866), -9, .1, 1.1); z.bells(P(876), -30); z.bells(P(926), -30)
z.volley(P(960), 34, .05, -4.5); z.volley(P(1009), 34, .05, -4)
z.rush(996, .6, .7, -19, .7, -.5, 90, 1200, 106)
for k, t in enumerate(np.arange(43., 44.6, .22)): lay(f'new/march_{k % 4 + 1}', t, -19 + 2 * k * .6, -.4 + .1 * k, 1.25)      # they run at us
lay('new/charge_3', 42.9, -15, 0., 1.05)
for p, db, rate in zip(STROKE['wall'], (-9, -7, -2), (.8, .75, .62)): lay('ballstone_1', P(p), db, -.1, rate); lay('new/ballstone_1', P(p), db - 2, .15, rate); lay('ballstone_2', P(p) + .03, db - 3, .2, rate)
lay('elephant_rumble_1', P(1140), -10, 0, 1.)
w3 = P(1176); lay('collapse_1', w3, -5, -.25, .8, True); lay('collapse_2', w3 + .25, -7, .3, .75, True); lay('new/collapse_1', w3, -3, .1, .9, True); lay('new/cannon_1', w3, -6, 0, .7)
# in the silence: a few stones, and one foot
for k in range(6): lay('new/ballearth_2', 50.1 + .17 * k + z.r.uniform(0, .08), -19 - k, z.r.uniform(-.6, .6), 1.5)
z.step(P(1112 + 104), 2, .05)
air('wind_1', 50.2, 66., -43, .3, 1.5, 2., 9.)
# the flag on the wall; the army on the plain
air('wind_2', 51.3, 53., -33, -.2, .1, .5, 8.); [lay('new/clothfall_1', x, db, -.3, .75) for x, db in ((51.36, -20), (51.8, -24), (52.25, -25), (66.38, -22), (66.9, -26), (67.5, -29), (68.2, -32))]
air('wind_2', 66.2, 73.7, -34, -.2, .3, 2., 8.); z.tread(66.6, 72.4, -22, -25, .5)
# ================= the narrator
for k, t in enumerate((1.15, 13.85, 19.0, 23.5, 30.45, 51.45, 54.4, 57.4, 62.1, 65.03, 68.75, 70.25, 76.05)): say(k, t)
# ================= the two silences, the small one before the name
music = [(0, -14), (1.5, 0), (33.1, 0), (33.55, -42), (34.42, -60), (34.47, 0), (49.25, 0), (50.0, -42), (51.28, -60), (51.31, 0), (66.27, 0), (66.31, 2.5), (72.7, 2.5), (73.7, -45), (74.28, -70), (74.31, 0), (90, 0)]
world = [(0, -20), (1., 0), (33.1, 0), (33.6, -17), (34.42, -27), (34.47, 0), (49.55, 0), (50.0, -14), (50.35, -24), (51.28, -27), (51.34, -4), (53, 0), (72.7, 0), (73.7, -40), (90, -40)]
z.mix(music, world, OUT, target=-15., fx_db=-1.5, voice_over=8.3, fade=[(0, 0), (.05, 1), (79.5, 1), (81.3, .0), (82, 0)])
