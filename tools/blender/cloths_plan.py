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


@plan('town_a4')
def town_a4(C):      # the richest: long banners over the cornice between the pillars, cloths on the upper gallery, garlands from tower to tower
    for x in (-.82, .82): C.runner((x, -.90), (x, -1.32), .36, hang=.80, end='swallow', folds=4)
    for y in (.0, .42, .84): C.runner((1.42, y), (1.98, y), .36, hang=.80, end='swallow', folds=4)
    for x in (-.34, .34): C.runner((x, .20), (x, -.24), .36, hang=.42, end='point', folds=3)
    for y in (.38, .86): C.runner((.52, y), (1.0, y), .34, hang=.42, end='point', folds=3)
    C.garland((-1.36, -.98, 2.95), (-.42, -1.06, 2.92), 8, .20); C.garland((.42, -1.06, 2.92), (1.36, -.98, 2.95), 8, .20); C.garland((1.86, -.36, 2.95), (1.86, 1.36, 2.95), 12, .20, .22)