"""What hangs on which building (cloths.py). C: the helper; x to the right, y away from us; the faces towards us are -y (left) and +x (right). Measures in tiles."""
PLAN = {}
def plan(*names):
    def put(f):
        for n in names: PLAN[n] = f
        return f
    return put


@plan('house_a3')
def house_a3(C):      # a long cloth over the ridge, and one hung over the terrace
    C.runner((.12, .72), (.12, -.30), .56, hang=.34, end='swallow')
    C.runner((-.64, -.27), (-.64, -1.06), .46, hang=.42, end='straight', folds=4)
    C.runner((.58, .40), (1.05, .40), .46, hang=.26, end='swallow', lift=.05)


@plan('barracks_a3')
def barracks_a3(C):      # a row of broad bands over the lower roof, with long tails between the pillars
    for x in (-1.0, -.34, .34, 1.0): C.runner((x, .22), (x, -.42), .42, hang=.34, end='swallow', folds=4)
    for y in (.18, .92): C.runner((1.08, y), (1.62, y), .42, hang=.34, end='swallow', folds=4)


@plan('stable_a3')
def stable_a3(C):      # saddle-cloths on the roof
    for x in (-.78, .52): C.runner((x, .44), (x, -.22), .84, hang=.13, end='scallop', rim=.07)
    C.runner((1.06, .72), (1.62, .72), .84, hang=.24, end='scallop', rim=.07)


@plan('siegeyard_a4')
def siegeyard_a4(C):      # broad cloths over the parapet and the eave of the workshop, clear of the great beam
    C.runner((.86, 1.30), (.86, .2), 1.0, hang=.40, end='scallop', folds=8, rim=.07)
    C.runner((-1.24, 1.30), (-1.24, .2), .60, hang=.40, end='scallop', folds=5, rim=.07)
    C.runner((1.0, 1.16), (1.9, 1.16), .80, hang=.40, end='scallop', folds=6, rim=.07)


# ---- the other buildings, kind by kind. Y: cloths that fall towards the left face (-y), at the given x; X: towards the right face (+x), at the given y.
def Y(C, xs, y0, y1, w, hang=.3, end='swallow', **k):
    for x in xs: C.runner((x, y0), (x, y1), w, hang=hang, end=end, **k)
def X(C, ys, x0, x1, w, hang=.3, end='swallow', **k):
    for y in ys: C.runner((x0, y), (x1, y), w, hang=hang, end=end, **k)
def put(name, *how):
    def f(C):
        for h in how: h(C)
    PLAN[name] = f
y_ = lambda *a, **k: lambda C: Y(C, *a, **k)
x_ = lambda *a, **k: lambda C: X(C, *a, **k)
run_ = lambda *a, **k: lambda C: C.runner(*a, **k)
gar = lambda *a, **k: lambda C: C.garland(*a, **k)


def hall(n, d):      # town, and the Royal Hall whose house stands d further back
    p = lambda x, y, z: (x, y + d, z)
    if n == 1: return [y_([-.5, .5], .25 + d, -.80 + d, .44, .34), y_([-1.32, 1.32], -.97 + d, -1.36 + d, .46, .26), x_([-.45 + d, .25 + d, .95 + d], 1.78, 2.02, .50, .28)]
    if n == 2: return [y_([-.88, .88], .5 + d, -.36 + d, .50, .30), y_([-.86, .86], -.88 + d, -1.22 + d, .48, .26), x_([.06 + d, .62 + d], 1.66, 1.98, .44, .28)]
    if n == 3: return [y_([-.36, .42], .75 + d, .12 + d, .36, .30, folds=4), y_([-.92, .92], -.86 + d, -1.22 + d, .44, .24), x_([.10 + d, .74 + d], 1.42, 1.90, .46, .24, folds=5), gar(p(-1.36, -.98, 2.75), p(-.45, -1.06, 2.7), 8, .20), gar(p(.45, -1.06, 2.7), p(1.36, -.98, 2.75), 8, .20), gar(p(1.86, -.36, 2.75), p(1.86, 1.30, 2.75), 12, .20, .22)]
    return [y_([-.82, .82], -.90 + d, -1.32 + d, .38, .24, folds=4), x_([.08 + d, .72 + d], 1.42, 1.98, .46, .24, folds=5), y_([-.34, .34], .20 + d, -.24 + d, .36, .42, 'point', folds=3), x_([.38 + d, .86 + d], .52, 1.0, .34, .42, 'point', folds=3), gar(p(-1.36, -.98, 2.95), p(-.42, -1.06, 2.92), 8, .20), gar(p(.42, -1.06, 2.92), p(1.36, -.98, 2.95), 8, .20), gar(p(1.86, -.36, 2.95), p(1.86, 1.36, 2.95), 12, .20, .22)]
put('town_a4', *hall(4, 0)); put('town', *hall(1, 0)); put('town_a2', *hall(2, 0)); put('town_a3', *hall(3, 0))
put('sabha', *hall(1, 1), x_([-2.45, -1.55, -.65, .25], 2.5, 3.08, .56, .26), y_([-.95, 0, .95], -2.72, -3.08, .50, .30), x_([-1.7, -.7], -2.5, -1.95, .56, .14))
put('sabha_a2', *hall(2, 1), x_([-2.45, -1.55, -.65, .25], 2.5, 3.08, .56, .26), y_([-.75, .15, 1.05], -2.72, -3.08, .50, .26), x_([-1.7, -.7], -2.5, -1.95, .56, .14))
put('sabha_a3', *hall(3, 1), x_([-1.75, -1.0, -.25, .5], 2.55, 3.06, .50, .34), x_([-1.7, -.7], -2.5, -1.95, .56, .20))
put('sabha_a4', *hall(4, 1), x_([-1.75, -1.0, -.25, .5], 2.55, 3.06, .50, .40), x_([-1.7, -.7], -2.5, -1.95, .56, .24))

put('house', y_([-.40], -.04, -1.08, .56, .20), x_([.30], .30, 1.10, .46, .18))
put('house_a2', y_([-.38], .10, -.86, .60, .26), y_([.42], .10, -.86, .32, .26, folds=3))
put('house_a4', y_([-.64], -.28, -1.06, .44, .40), y_([-.60], .08, -.06, .42, .44), x_([.15, .70], .70, 1.05, .40, .50))
put('house2', run_((-.27, -.02), (.42, -.71), .40, hang=.18, end='swallow'), run_((-.30, -.04), (-.50, -.95), .30, hang=.16, end='swallow', folds=3))
put('house2_a2', y_([-.52], .32, -.34, .36, .18), y_([-.50], -.42, -.74, .36, .46))
put('house2_a3', y_([-.55, .50], -.62, -1.04, .52, .26), x_([-.38, .42], .70, 1.04, .56, .26), y_([-.02], -.06, -.52, .44, .14))
put('house2_a4', y_([.05], .34, -.12, .80, .22), x_([.55], .62, 1.04, .38, .60), x_([-.42], .80, 1.04, .30, .60))
put('house3', y_([-.12], .30, -.40, .66, .22), y_([-.78], .30, -.40, .28, .22, folds=3))
put('house3_a2', x_([.12], .05, 1.02, .70, .28))
put('house3_a3', x_([.08, .62], .58, 1.04, .50, .50), y_([-.02], -.28, -.78, .30, .30))
put('house3_a4', y_([.30], .34, -.10, .48, .36), x_([.25, .74], .62, .96, .38, .46))
put('storehouse', y_([-.12], .28, -.56, .52, .22), x_([.32], .35, 1.06, .44, .22))
put('storehouse_a2', y_([.40], .36, -.32, .52, .20), y_([-.42], .36, -.32, .52, .20))
put('storehouse_a3', y_([-.42, .42], .38, -.34, .46, .34))
put('storehouse_a4', y_([-.52, .50], .38, -.32, .44, .34), x_([.38], .80, 1.05, .40, .40))
put('mill', y_([.32], .50, -.10, .58, .16), x_([.50], .55, 1.06, .40, .20))
put('mill_a2', y_([.35], .76, -.10, .64, .14))
put('mill_a3', y_([.46], .52, -.02, .46, .18), x_([.48], .62, 1.05, .46, .26))
put('mill_a4', y_([.48], .38, -.06, .54, .24), x_([.52], .70, 1.06, .54, .40))
put('market', y_([.20], .95, .18, .50, .16)); put('market_a2', y_([1.02], .98, .20, .50, .16)); put('market_a4', y_([0], 1.05, .42, .56, .20), x_([1.32], 1.15, 1.54, .30, .40))
put('market_a3', x_([.80, 1.28], 1.15, 1.54, .40, .40), y_([.86], .72, .42, .46, .30))
put('barracks', y_([-.62, .30], .78, -.12, .52, .20)); put('barracks_a2', y_([-.82, 0, .82], .78, -.20, .50, .12))
put('barracks_a4', y_([-1.0, 1.0], .14, -.06, .56, .46), x_([.22], 1.36, 1.54, .34, .60), y_([0], .85, .28, .56, .18))
put('range', x_([-.45, .35], -1.0, -.40, .52, .16), y_([-1.0], -.55, -1.12, .50, .22)); put('range_a2', y_([-.68], .78, -.08, .54, .18), x_([.66], -.55, .56, .50, .20))
for a in ('_a3', '_a4'): put('range' + a, y_([-1.05, -.25], .42, -.08, .52, .28), x_([.62, 1.12], -.05, .34, .44, .28))
put('stable', y_([-.62, .58], .76, -.12, .54, .12), x_([.72], .95, 1.54, .54, .24)); put('stable_a2', y_([-.05, -1.12], .76, -.10, .42, .12), x_([.72], .95, 1.54, .56, .26))
put('stable_a4', y_([-.52, .50], .36, -.06, .52, .14), y_([0], .90, .40, .56, .16), x_([.16], 1.36, 1.54, .30, .60))
put('elephantpen', y_([-.62, .62], 1.0, .10, .66, .12), x_([.95], 1.0, 1.84, .66, .24)); put('elephantpen_a2', y_([-.70, .70], .52, -.14, .66, .14), y_([0], 1.02, .52, .70, .14), x_([1.05], 1.15, 1.92, .66, .26))
put('elephantpen_a3', y_([-.32, .56], .60, .14, .64, .14), x_([1.12], 1.25, 1.88, .66, .32)); put('elephantpen_a4', y_([-1.50, -.75, 0, .75, 1.50], .64, .42, .50, .34), x_([.78, 1.40], 1.80, 2.05, .50, .80))
put('vidya', y_([.62], 1.02, .16, .56, .12), x_([.82], .95, 1.54, .52, .22)); put('vidya_a2', y_([.22, .98], .98, .38, .50, .14), x_([-.10], -1.28, -.68, .54, .14))
put('vidya_a3', x_([.80, 1.28], 1.15, 1.54, .40, .44), y_([.86], .72, .42, .46, .34), x_([-.95, -.25], -1.15, -.68, .54, .30)); put('vidya_a4', y_([0], 1.05, .42, .60, .20), x_([-.22], -1.15, -.70, .52, .26), x_([1.32], 1.15, 1.54, .30, .44), y_([.76], .55, .20, .32, .28))
put('dock', y_([-1.0], 1.26, .44, .62, .16), x_([1.25], -.62, .06, .52, .20)); put('dock_a2', y_([-1.42, -.52], 1.28, .44, .54, .18)); put('dock_a3', y_([-1.45, -.62], 1.28, .68, .50, .20)); put('dock_a4', y_([-1.30], 1.28, .66, .66, .24))
def gate(way, L):
    for op in ('', '_open'):
        for a, how in L.items(): put('gate_%s%s%s' % (way, op, a), *how)
for way in 'xy':
    q = (lambda us, v0, v1, *a, **k: y_(us, v0, v1, *a, **k)) if way == 'x' else (lambda us, v0, v1, *a, **k: x_([-u for u in us], -v0, -v1, *a, **k))
    gate(way, {'': [q([-.62, .62], 0, -.62, .54, .18)], '_a2': [q([-.72, .72], 0, -.60, .46, .24)], '_a3': [q([-.52, .52], 0, -.60, .48, .30)], '_a4': [q([-.52, .52], -.24, -.52, .50, .40, folds=5)]})
for a in ('_a2', '_a3', '_a4'): put('smithy' + a, y_([.08, .92], .34, -.10, .42, .18), x_([.36, .98], 1.02, 1.55, .42, .24))
for a in ('_a3', '_a4'): put('arogya' + a, y_([.92], 1.0, .42, .52, .14), x_([-.62], -1.0, -.42, .52, .14), y_([-1.0], -1.0, -1.56, .46, .20), x_([1.0], 1.0, 1.56, .46, .20))
ban = lambda *a, **k: lambda C: C.banner(*a, **k)
for a in ('', '_a2', '_a3', '_a4'): put('lookout' + a, ban((0, -.42, 2.74), 'y', .42, .85, out=.07), ban((.42, 0, 2.74), 'x', .42, .85, out=.07))
for a in ('', '_a2', '_a3'): put('siegeyard' + a, y_([.98], .78, .18, .86, .26, 'scallop', folds=7), y_([-1.22], .92, .18, .60, .26, 'scallop', folds=5), x_([1.06], 1.32, 2.14, .72, .30, 'scallop', folds=6))
# the dock turned over: l: x and -y changed; u: mirrored; r: both
for a, xs, y0, y1, w, h in (('', [-1.0], 1.26, .44, .62, .16), ('_a2', [-1.42, -.52], 1.28, .44, .54, .18), ('_a3', [-1.45, -.62], 1.28, .68, .50, .20), ('_a4', [-1.30], 1.28, .66, .66, .24)):
    PLAN['dock%s_l' % a] = lambda C, a=a, xs=xs, y0=y0, y1=y1, w=w, h=h: X(C, [-x for x in xs], -y0, -y1, w, h)
    PLAN['dock%s_u' % a] = lambda C, a=a, xs=xs, y0=y0, y1=y1, w=w, h=h: Y(C, [-x for x in xs], y0, y1, w, h)
    PLAN['dock%s_r' % a] = lambda C, a=a, xs=xs, y0=y0, y1=y1, w=w, h=h: X(C, xs, -y0, -y1, w, h)
put('sarai', y_([-.22], -1.20, -1.58, .56, .14), y_([.70], .86, .28, .50, .14), x_([.62], 1.12, 1.52, .44, .34))
gate('x', {'_a5': [ban((x, -.58, 2.34), 'y', .46, 1.20, out=.06) for x in (-1.24, 1.72)]})
gate('y', {'_a5': [ban((.58, y, 2.34), 'x', .46, 1.20, out=.06) for y in (-1.72, 1.24)]})
