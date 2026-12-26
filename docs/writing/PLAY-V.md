# Eight village openings made winnable for a slow hand (26 December 2026)

Base: main line at 8a240f5, then the patches in the order of `tools/jobs/drafts/README.md`. One patch a battle: `tools/jobs/mends/village_<battle>.patch`. They fit together in any order.
**Slow** = `slowly` in `tools/tests/village_play.mjs`: one order every 4 to 5 seconds, village and army in turns. **Good** = the first good plan. Numbers: games won of games played, minutes in brackets.
Hard has its old figures in every battle. "Doing nothing" was played once on each level and loses everywhere.

| Battle | Slow, Medium: before | after | Slow, Easy: before | after | Good, Medium | Good, Hard | What was changed (Easy and Medium only) |
|---|---|---|---|---|---|---|---|
| Gagron | 0 of 3 | **4 of 4** (12) | 0 of 3 | **3 of 3** (15) | 6 of 6 (10) | 3 of 3 | see below |
| Ranthambore, Akbar | 0 of 3 | **4 of 4** (13) | 3 of 3 | 3 of 3 (14) | 6 of 6 (11) | 3 of 3 | the great heat comes after 7:00 (Easy 7:20) in place of 5:30 |
| Gogunda, Man Singh | 2 of 3 | **4 of 4** (12) | 3 of 3 | 3 of 3 (14) | 6 of 6 (12) | 3 of 3 | see below |
| Ahmednagar, Murad | 0 of 3 | **4 of 4** (12) | 2 of 3 | **3 of 3** (14) | 6 of 6 (11) | 2 of 3 | see below |

## Why they were lost, and the mend

- **Gagron.** When the Sultan stood alone the men were told to leave the ring, went, and walked back to him by themselves a moment later: he was struck down whatever the player did. Now whoever has once stepped back waits for the player's word, and the Sultan can bear it for about a minute. Striking on still kills him and loses. The village has 2 minutes more, because the battle was over in 8 minutes.
- **Gogunda.** Six carts came so close together (every 26 to 36 seconds) that a newcomer met two of them. Now a third more time lies between them, the army eats more slowly in the same measure, and the road is called out 14 seconds before (was 9). At the end the riders of Mewar fall on the end of the column and not on Man Singh, and 7 of 10 men on the road are enough (was 8).
- **Ahmednagar.** A storm lasted 24 seconds, too short to go in and be called back by a slow hand. Now 40 (Easy 42), fresh men come against it every 14 seconds (was 9), and **a message says 9 seconds before: "The men are growing tired. Call them back to the camp now."** The three kingdoms come 30 seconds later (Easy 55), the prince gives up with a quarter of his men left (was a third), and the village has a minute more.
