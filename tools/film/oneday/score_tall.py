# The upright cut of half a minute: the same instruments, the same arc, shorter. Read by score.py (its names are used here).
if PART == 'music':
    drone(.4, at('s02', 1.5), 3.6, .30); harp('0 . 2 . 3 . 5', .9, .28, .5)
    w = at('s02', 1.2); s.sing([(3, .5), (4, .5), (5, 2.5, 'sway'), (4, .5), (3, .5), (2, 1.5, 'meend')], sec(w), .34, .2); drone(w, at('s11'), 2.4, .30)
    v = at('s03'); harp('0 2 3 5 3 2 3 5 7 5', v, .28, .3); s.beats('D..tN...G.t.N..t', sec(v + .6), sec(at('s06')), .32, .3)
    m = at('s06'); s.sing(C.TUNE[:8], sec(m), .42, .2); s.follow(C.TUNE[:8], sec(m), .36); s.beats('X.tDN.tt G.tTN.TT', sec(m), sec(at('s07', .6)), .48); s.beats('D...N...G...N...', sec(at('s07', .6)), sec(at('s11', .2)), .34)
    for k in range(6): s.put(s.tala(k % 2 == 0), sec(m + 1.2 * k), .40, .4)
    harp('0 . 3 . 5 . 3 . 2 . 0', at('s07', .4), .27, .3, dur=4); harp('0 . . 3 . . 2 . 0', at('s11', .6), .24, .45, dur=5); s.sing([(3, 1.5, 'sway'), (2, .5), (1, 1, 'shake'), (0, 2, 'meend')], sec(at('s11', .9)), .24, .1)
    d = at('s12', .1); drone(d, at('s13', .6), 3.6, .28)
    for k, q in enumerate((3, 5, 2, 7, 5, 8)): s.put(s.pluck(s.hz(q), 4, .9), sec(d + .3 + k * .5), .25, (-1) ** k * .4, 1.4)
else:
    E = END
    bed('crickets_1', -37, [(0, 0), (.8, 1), (g('s02', 2), .3), (g('s03'), .05), (g('s12'), .1), (g('s13'), 1), (E, 1)]); bed('river_1', -37, [(0, 0), (.8, 1), (g('s03'), .9), (g('s03', .8), .1), (g('s07'), .3), (g('s07', .6), 1), (g('s11'), .4), (g('s11', .8), 0), (g('s13'), .3), (g('s13', 1), .9), (E, .9)])
    bed('night_forest_1', -39, [(0, .4), (g('s02', 2), 0), (g('s12', 2), 0), (g('s13', 1), .9), (E, .9)]); bed('village_1', -36, [(g('s03'), 0), (g('s03', .6), 1), (g('s06'), .4), (g('s06', 3), 0), (g('s12'), 0), (g('s12', 1), .5), (g('s13', .4), 0)]); bed('market_1', -29, [(g('s06', -.3), 0), (g('s06', .6), 1), (g('s06', 3.2), 1), (g('s07', .6), 0)])
    r0, r1 = g('s11', -.4), g('s12', .7)
    bed('rain_hush_1', -30, [(r0, 0), (r0 + 1, 1), (g('s11', 3), 1), (r1, 0)]); bed('rain_patter_1', -25, [(r0, 0), (r0 + 1, .85), (g('s11', 3), .8), (r1, 0)]); bed('rain_drops_1', -26, [(r0, 0), (r0 + 1.2, 1), (g('s12'), .9), (g('s12', 3), .3), (g('s13', 1), 0)]); fine(-39, [(r0, 0), (r0 + 1, 1), (g('s11', 3), .9), (r1, 0)])
    for k in range(3): hit(oar(), .6 + 1.16 * k, -29, -.2, 2600)
    call_('koel_1', 1.6, -31, .5, 3500); call_('bulbul_1', g('s02', .6), -28, .6); hit(oar(), g('s02', 1.9), -25, 0); [hit(wings(), g('s02', 1.7) + k * .105, -31 - k * .5, .4 - k * .04) for k in range(18)]
    call_('cock_2', g('s03', .2), -27, -.4); call_('hen_1', g('s03', 1.5), -31, .2); [hit(bell(1100), g('s03', v), -33, .25) for v in (.9, 1.25, 2.4)]
    call_('coins_1', g('s06', 1), -29, .1); call_('parakeet_2', g('s06', 2), -30, .4); call_('elephant_rumble_1', g('s07', .5), -25, 0)
    for k in range(7): call_('new/tread_%d' % (k % 5 + 1), g('s07', .1 + .5 * k), -31, 0); hit(bell(760, 1.4), g('s07', .3 + k), -30, 0) if k < 4 else None
    hit(spray(1.8), g('s07', .5), -28, -.3)
    for v, a in ((g('s11', 1.2), -33), (g('s12', .8), -30), (g('s12', 2.2), -31), (g('s13', .9), -29), (g('s13', 2.6), -32)): call_('frog_%d' % rng.integers(1, 4), v, a, rng.uniform(-.6, .6))
    for k in range(2): hit(oar(), g('s13', .5 + 1.2 * k), -32, .2, 2400)
