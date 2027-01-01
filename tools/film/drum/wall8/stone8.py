"""The face of the old stones of scene 8 (the owner's wish of 1 January 2027: "the stones look too plain"): strokes of the chisel, layers of the sandstone, hairline cracks, holes eaten by rain, flakes that came off, chipped edges, lichen.
Counted in the stone's own coordinates (rest), so that all of it stays on the stone when it falls. wear(...) returns the new colour and the height to add (metres)."""
import math
def wear(n, base, r, w, br, ed, c):
    S = lambda a, b: n.f('SUBTRACT', a, b); M_ = lambda a, b: n.f('MULTIPLY', a, b); A = lambda a, b: n.f('ADD', a, b); inv = lambda a: S(1., a)
    rnd = n.node('TexWhiteNoise', noise_dimensions='3D', Vector=n.v('SCALE', c, 91.), out=1); q = n.node('SeparateXYZ', rnd).node.outputs; old = inv(br); inner = n.map(ed, .05, .55, 1., 0.)
    x = n.node('SeparateXYZ', r).node.outputs; ang = A(.45, M_(q[0], 2.1)); cs, sn = n.f('COSINE', ang), n.f('SINE', ang); u = A(M_(x[1], cs), M_(x[2], sn)); v = S(M_(x[2], cs), M_(x[1], sn))
    # the chisel: short strokes side by side, another slant on every stone; some stones are worn nearly smooth
    sway = n.noise(r, 2.2, 3, .6); st = n.noise(n.node('CombineXYZ', A(M_(u, 30.), M_(sway, .7)), M_(v, 15.), x[0]), 1., 3, .62); cut = M_(n.map(st, .36, .60), M_(inner, n.map(q[1], .10, .55, .25, 1.))); pale = n.map(n.node('SeparateXYZ', c).node.outputs[0], .22, .42, .45, 1.); cut = M_(M_(cut, pale), n.map(n.noise(r, 3.1, 4, .62), .40, .60, .10, 1.))
    # layers of the sandstone, a little slanting, bent
    lay = n.noise(n.node('CombineXYZ', M_(x[1], .5), A(M_(x[2], 8.), A(M_(x[1], M_(S(q[2], .5), 4.)), M_(sway, 3.4))), M_(x[0], .5)), 1., 4, .62)
    # hairline cracks, only on some stones
    bent = n.v('ADD', r, n.v('SCALE', n.noise(r, 3.2, 5, .68, out=1), .34)); e1 = n.node('TexVoronoi', feature='DISTANCE_TO_EDGE', Vector=bent, Scale=1.25); crack = M_(n.map(e1, .0, .0075, 1., 0.), n.map(n.noise(r, .9, 3, .6), .585, .65)); halo = M_(n.map(e1, .0, .05, 1., 0.), n.map(n.noise(r, .9, 3, .6), .585, .65))
    # holes that rain and salt have eaten, in nests
    pv = n.node('TexVoronoi', Vector=n.v('ADD', r, n.v('SCALE', n.noise(r, 9., 3, .6, out=1), .07)), Scale=15.); nest = n.map(n.noise(r, 1.25, 4, .62), .57, .70); hole = M_(n.map(pv, .12, .36, 1., 0.), nest)
    # flakes that came off: a step with a sharp rim, lighter inside
    fl = A(n.noise(r, 1.9, 6, .60), M_(ed, .10)); flake = n.map(fl, .640, .660); rim = M_(n.map(fl, .623, .646), n.map(fl, .646, .678, 1., 0.))
    chip = M_(ed, n.map(n.noise(r, 7.5, 5, .66), .50, .60))
    # lichen: round grey and ochre spots of many sizes, where the stone stays dry
    lv = n.node('TexVoronoi', Vector=n.v('ADD', r, n.v('SCALE', n.noise(r, 14., 4, .66, out=1), .09)), Scale=7.5); lc = n.node('SeparateXYZ', n.node('TexVoronoi', Vector=n.v('ADD', r, n.v('SCALE', n.noise(r, 14., 4, .66, out=1), .09)), Scale=7.5, out=1)).node.outputs; lich = M_(M_(n.f('LESS_THAN', lv, M_(lc[0], .46)), n.map(n.noise(w, .95, 4, .6), .50, .64)), n.map(n.noise(r, 32., 3, .7), .30, .52, .25, 1.))
    k = base; k = n.mix(M_(n.map(lay, .50, .66), M_(old, .34)), k, n.mix(.55, k, '#7d4f31')); k = n.mix(M_(n.map(lay, .34, .46, 1., 0.), M_(old, .28)), k, n.mix(.6, k, '#d2b283'))
    k = n.mix(M_(cut, M_(old, .44)), k, n.mix(.55, k, '#3e2c1d')); k = n.mix(M_(flake, M_(old, .45)), k, n.mix(n.map(n.noise(r, 11., 4, .6), .35, .65), '#b08a5d', '#8f6a45')); k = n.mix(M_(rim, M_(old, .10)), k, '#3a2919')
    k = n.mix(M_(chip, M_(old, .55)), k, '#c3a274'); k = n.mix(M_(halo, M_(old, .30)), k, '#4a3523'); k = n.mix(M_(crack, M_(old, .55)), k, '#2a1d12'); k = n.mix(M_(hole, M_(old, .62)), k, '#2e2116')
    k = n.mix(M_(lich, M_(old, .62)), k, n.mix(n.f('GREATER_THAN', lc[1], .72), '#a9a68c', '#a9803a'))
    h = A(A(M_(cut, -.0165), M_(S(lay, .5), .010)), A(A(M_(crack, -.016), M_(hole, -.017)), A(A(M_(flake, -.020), M_(chip, -.012)), M_(lich, .0015)))); return k, M_(h, old)
