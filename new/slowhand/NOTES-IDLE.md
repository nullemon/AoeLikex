# Not one order: all 69 battles

Version 94 as it is online (`68f91b45` of `claude/wizardly-curie-rkbddg`), Medium, seed 1, one game each, at most two hours of the game. All lines: `idle.txt`.

**None won. 56 lost, 13 still open after two hours, no crash.** The losses came between minute 25.2 (The Last Hunt) and 108.9 (Three Kings).

I let the 13 open ones run on to four hours: 5 are lost then, 8 are still open, none is won.

| Battle | Hall lost within two hours | After four hours |
| --- | --- | --- |
| 56 Vellore | yes | lost at 147.4 |
| 45 The Pass | no | still open |
| 44 Out of Panhala | no | still open |
| 43 Kolhapur | no | lost at 181.5 |
| 33 The Second Day | yes | lost at 183.9 |
| 32 Narrai | yes | still open |
| 31 Sultan Baz Bahadur | yes | still open |
| 21 The Last Gate | yes | still open |
| 20 The Stone | yes | still open |
| 19 The Guests | no | still open |
| 17 Second Tarain | yes | lost at 218.8 |
| 15 Mahoba | no | still open |
| 14 The Cousin | yes | lost at 165.0 |

**Why they do not end.** The enemy tires by the clock, also when nobody has ever attacked him (`worn` in `js/missions/goon.js`, from about 40 minutes after the first battle, down to 0.3). His attacks shrink from 8 to 10 men to 3, every six minutes. A round is lost only when the hall has fallen AND the leader lies badly wounded. The leader with a few men stands against three again and again, or steps back into the hall and gets well. In some rounds young men of the country come to help as well (The Guests 6 times, The Pass 4 times in four hours).

**If it should be changed** (only an idea, not tried): let the enemy tire only when at least one camp has fallen or the player has given orders lately. For somebody who really plays, nothing would change then.

The tiring should not simply be taken away: with the slow hand, Sixty Men was won only after the enemy had tired and given up his camps (`NOTES.md`).
