# Version 95 (`ab4cacc2`): slow hand

Medium, seed 1. All lines: `v95.txt`.

**The six battles asked for: all won, 48.9 to 59.7 minutes, no hall lost.** The older minutes are from the other account's table.

| Battle | Before | Version 95 |
| --- | --- | --- |
| Khatoli | 65.9 | 59.7 |
| Dholpur | 53.3 | 56.9 |
| Gagron | 54.4 | 52.4 |
| Bayana | 53.0 | 50.1 |
| Khanwa | 54.2 | 48.9 |
| Kalinga | 48.4 | 57.7 |

**Not asked, but looked at: the six rounds that took over 75 minutes** (before: `7c80510b`).

| Battle | Before | Version 95 |
| --- | --- | --- |
| Sixty Men | 91.0 | 65.9 |
| Purandar Again | 85.9 | **no end after 120, no camp broken** |
| Gogunda | 85.4 | 81.4 |
| The Last Hunt | 82.4 | 63.1 |
| Salher | 81.5 | 51.6 |
| Chakan | 80.9 | 62.7 |

**Purandar Again (`purandar1665`).** With seed 2 it is won in 81.2 minutes, with seed 3 in 57.7. So it is not always stuck. With seed 1 it is (`measured-purandar-v95.txt`):

- From minute 60 on the village has 15 to 17 soldiers, 1 to 6 villagers and hardly any food. The next camp has mostly 3 guards.
- The practice player marches only with twice the guard and 12 more, so with 18. He has 16 and waits for ever. A person would probably go: the scouts even say so at minute 81.9.
- He cannot train the missing two: food stays under 50. Three or four men of the enemy come every six minutes, and the villagers stay few.
- What may also matter for people: between minute 47.4 and 106.6 the people of the country brought no food, only wood, though food had run out. 410 stone lay unused, and the hint was to sell stone in the Market, or to build one first.
- **Why no food came:** `js/missions/goon.js`, line 132: with villagers in the village, food is brought only when `strong(g) < 14`; wood (next line) when `strong(g) < 20`. With 15 to 17 soldiers, no food and few villagers, a village gets wood but nothing to train a villager with. The same figure, 20, for both would close the gap. Only an idea, not tried.

**Not one order, the 13 rounds that stayed open before:** Vellore is lost now (118.0), the other 12 are still open after two hours. None won. The answer says that is fine.
