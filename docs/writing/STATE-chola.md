# The Chola battles: where they stand (26 December 2026)

Branch `claude/build-chola`, with the main line (`claude/wizardly-curie-rkbddg`, 51945b0a) merged in. The two campaigns rest as "Coming soon"; nothing here is released.

## Played by the slow mouse hand
`tools/tests/slow_hand.cjs` (taken unchanged from `claude/build-rudrama`): real mouse events, 1.5 seconds of battle for each click, level Medium. It follows the plan of the practice player, so it proves that the pace is enough, not that a newcomer finds the plan.

| Battle | Result | Lost on the way there |
|---|---|---|
| kandalur | won 9:48 and 7:51 (seeds 2, 3) | seed 1 has no end: every ship was burnt and the emperor unhurt, but the script did not walk him home. Before the last mends lost at 2:05 and 3:15 |
| saktivarman | won 8:08 | |
| satyashraya | won 6:21, with only 13 men left on the field at the end (the others were over the river) | |
| maski | won 8:06 | |
| ganges | won 13:54 and 14:38 (seeds 1, 2) | before the mends lost at 9:46, by hunger |
| srivijaya | won 7:52 and 7:03 (seeds 1, 2) | |

Doing nothing loses in all six (practice player, Medium).

## Practice players, right plan, wins of 6
| Battle | Easy | Medium | Hard |
|---|---|---|---|
| kandalur | 6 | 6 | 4 |
| saktivarman | 6 | 6 | 4 |
| satyashraya | 6 | 6 | 2 |
| maski | 6 | 6 | 3 |
| ganges | 6 | 6 | 5 |
| srivijaya | 6 | 6 | 4 |

## Taken from the reviews
From `REVIEW-new-battles-2.md` and `PLAYED-hand-chola.md`:
- **Texts:** the two "has fallen" lines, the note on the inscription, "protect" in place of "keep alive", no order to the listener in any story, King Indraratha by name. See `RERECORD.md`.
- **A Jar of Water:** every group of riders is announced, and the last is called the last. The defeat sheet names what cost most men (forest, a king, riders, hunger) and says so if both grain carts are lost. The king with the elephants stands in a red ring on the small map. The warning comes when the general or the jar is near the fork, "wait for the jar" from second 8, the boy's news 3 seconds after the jar is full. Whoever is at the jar is named.
- **The same battle, grain:** on Easy and Medium the grain goes more slowly for each village that was paid (the message says so), and hunger hurts less.
- **The War Gate:** "leave twenty men at the ships" stands in the hint, the first message, the goal (with the number on guard, red below twelve) and the defeat sheet. Every band with torches is announced. The guard goes back to its place after a chase. Men who stand at the gate go along with it. The time the way back takes is said. The goal counts ten workers and says how many are free. 30 seconds more on Medium.
- **Boats on the Sand:** the ships no longer float in the same second: a beach left alone pushes out one after another. The goal shows when the next is afloat. A watch fire needs 12 seconds (was 6). How to burn a ship, and that arrows do not, is said on the way down. The defeat sheet names the beach most ships left from.
- **Two Roads:** the defeat "Vengi is lost" really meant that Prince Rajaraja Narendra was wounded. The sheet now says that, a warning comes before, and he falls back to his men.
- **Messages stay while the game is paused** (`js/ui.js`, one line in `toast`): this holds for the whole game.

## Not taken
- The column does not march at the pace of the carts by itself: waiting for the jar is the idea of the battle.
- Satyashraya: no further easing; the elephants already walk at the pace of the men.
- Saktivarman: the page that fell back to the first screen (4:02) was not seen again; the cause is not known.
- The new kind of start with villagers was not built: the owner put the campaign to rest first. It would fit maski and saktivarman best; kandalur, ganges and srivijaya are raids and marches, and satyashraya is a retreat.

## Open
- **kandalur:** the plan "everybody to one beach" wins on Medium 4 of 4 (allowed: the slow newcomer comes first). On Hard it wins 0 of 6.
- **ganges:** wrong plans still win at times on Medium: short road 2 of 6, long road both ways 1 of 6, grain taken by force 1 of 6.
- **maski:** Hard still depends much on small changes of strength; "forget the reserve" wins 2 of 6 on Medium.
- **satyashraya:** Hard is a little too hard, 2 of 6 (it was 3).
- **Pictures missing:** Emperor Rajaraja Chola, Emperor Rajendra Chola, the sailor, the grain cart, the palace of King Sangrama, a ship under sail.
- **figures-2** is here only as files; its makers' scripts still need a real merge.

## How to go on
`node tools/tests/chola.mjs <battle> <easy|standard|hard> <good|bad> <seeds>`; for the hand: `python3 tools/serve.py 8123 quiet`, then `SHOTS=<folder> SEED=1 node tools/tests/slow_hand.cjs rajendra_ganges_play.mjs ganges round`.
