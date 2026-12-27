# The village battles on Hard, 27 December

Asked: bhopal (1 of 4) and udayagiri (0 of 4) are too hard for the good practice player. Is it the battle or the player?

**It is the player.** `tools/tests/village.mjs` called "the army is ready" after 280 seconds. On Hard the game gives 900 seconds of quiet and the way to the field. `tools/jobs/mends/hard_1.patch` lets him use the whole quiet time on Hard; Easy and Medium stay as they were. No battle was changed.

| Battle on Hard, `village.mjs`, version 29ea2905 | begins at 280 s | at 900 s | when the quiet ends by itself |
|---|---|---|---|
| bhopal, `starve` | 0 of 4 | 2 of 4 | 5 of 5 (927 s) |
| udayagiri, `road` | 1 of 3 | 4 of 4 | not run by `village.mjs`; 4 of 4 by the runners with one order round a second |

What this does not mend: whoever presses the button after five minutes loses bhopal on Hard. And bhopal is near the edge: 27 seconds earlier, two of four were lost (100 of our men fallen instead of 60). Why so little makes so much was not looked into.

A second try, more food for bhopal (share 0.95 and 18 villagers), also won 5 of 5 each, but so did the old plan: it was left out.
