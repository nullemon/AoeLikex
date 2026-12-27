# The village battles on Hard, 27 December

Asked: bhopal (1 of 4) and udayagiri (0 of 4) are too hard for the good practice player. Is it the battle or the player?

**It is the player.** `tools/tests/village.mjs` called "the army is ready" after 280 seconds. On Hard the game gives 900 seconds of quiet and the way to the field. `tools/jobs/mends/hard_1.patch` lets him use the whole quiet time on Hard; Easy and Medium stay as they were. No battle was changed.

| Battle on Hard, `village.mjs`, version 29ea2905 | begins at 280 s | at 900 s | when the quiet ends by itself |
|---|---|---|---|
| bhopal, `starve` | 0 of 4 | 2 of 4 | 5 of 5 (927 s) |
| udayagiri, `road` | 1 of 3 | 4 of 4 | not run by `village.mjs`; 4 of 4 by the runners with one order round a second |

What this does not mend: whoever presses the button after five minutes loses bhopal on Hard. And bhopal is near the edge: 27 seconds earlier, two of four were lost (100 of our men fallen instead of 60). Why so little makes so much was not looked into.

A second try, more food for bhopal (share 0.95 and 18 villagers), also won 5 of 5 each, but so did the old plan: it was left out.

## All other village battles on Hard, one seed each

`village.mjs <battle> hard good 1` with hard_1.patch, without feel_17 to feel_20. One seed shows only where to look, not how often a battle is won.

Won, 57 of 61: ahmedabad_akbar, ahmednagar_murad, ahmednagar, bayana, bazbahadur, chakan, chittor, dewair, dholpur, dindori, diwani, forestkings, gagron, gogunda_amber, gogunda, gudapura, haldighati_amber, haldighati, hinduvat, hotdish, hydaspes, jaitpur, kalinga, kanchi, khanwa, khatoli, kolhapur, kondavidu, kumbhalgarh, lastgate, lasthunt, lastride, mahoba, mohi, narmada, narrai2, narrai, palkhed, panhala1673, panipat_vanguard, pataliputra, pavankhind, pratapgad, pune, purandar1665, purandar, raichur, ranthambore_akbar, ranthambore, salher, seleucus, sinhagad, tarain2, threekings, uncle, vatapi, vellore.

Lost:

| Battle | End | Fallen, ours / theirs | Other seeds |
|---|---|---|---|
| panhala | caught, 8.7 min | 42 / 82 | none run |
| ponda | few, 26.6 min | 84 / 47 | none run |
| stone | hall, 37.1 min | 129 / 810 | seed 2 won, seed 3 lost (hall, 35.1 min): 1 of 3 |
| umrani | broken, 27.4 min | 85 / 155 | none run |

These four are not looked into and not mended. Not run: delhi, sonpet, umberkhind, puri, tarain, kasahrada (others have them).
