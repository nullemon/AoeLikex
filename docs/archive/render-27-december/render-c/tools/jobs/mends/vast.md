# Practice matches on the large lands (base 429ffea line with large_grid + large_1..8 from claude/render-a)

Standard, slow hand, seeds 1 2 3; then no orders, seed 1. LIMIT=2700 (45 min).

- tarain2: wins 3/3 (14 min); idle: defeat. No mend.
- ranthambore: wins 3/3 (11 min); idle: defeat. No mend.
- hinduvat: wins 3/3 (14 min); idle: defeat. No mend.
- stone: wins 3/3 (15 min); idle never ended (the lost hall was not noticed: the enemy camp's main house counted as yours). Mended: vast_stone.patch; idle now defeat at 28 min, slow still 3/3.
- lastgate: wins 3/3 (12 min); idle: defeat. No mend (its hall test has the same missing owner check, not changed).
- diwani: wins 3/3 (15 min); idle: defeat. No mend.
- udayagiri: wins 3/3 (17 min); idle: defeat. No mend.
- kondavidu: wins 3/3 (14 min); idle: defeat. No mend.
- raichur: wins 3/3 (13 min); idle: defeat. No mend.
- khatoli: wins 3/3 (16 min); idle: defeat. No mend.
- dholpur: wins 3/3 (14 min); idle: defeat. No mend.
- gagron: wins 3/3 (12 min); idle: defeat. No mend.
- bayana: wins 2/3 (seed 1 lost at 10 min); idle: defeat. No mend.
- khanwa: wins 3/3 (15 min); idle: defeat. No mend.

# Second round, with large_9 too: `hard good 1 2 3` and `easy slow 1 2`

Wanted: hard won at least 2 of 3, easy always.

- tarain2, hinduvat, stone, lastgate, diwani, udayagiri, kondavidu, raichur, khatoli, gagron, bayana, khanwa: hard 3/3, easy 2/2. No mend.
- ranthambore: easy 2/2; hard 2/3 but one match never ended: on hard the village layer's extra men copied the third stone thrower, and the copy stood in the path and barred it. Mended (vast_ranthambore.patch): every hard match ends, 2/3 won; easy 2/2, standard 3/3, idle defeat.
- dholpur: easy 2/2; hard 1/3 (longer marches; 2/3 on the small land). Mended (vast_dholpur.patch): 38 instead of 34 fresh men after a broken camp on hard: hard 3/3 (6 of 6 seeds), standard and easy still all won, idle defeat.
- Owner check for a lost hall in ranthambore and lastgate: vast_owner.patch. No other place in js/missions counts a hall that ends a battle without its owner.
