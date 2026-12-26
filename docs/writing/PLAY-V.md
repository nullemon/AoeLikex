# Eight village openings made winnable for a slow hand (26 December 2026)

Base: main line at 8a240f5, then the patches in the order of `tools/jobs/drafts/README.md`. One patch a battle: `tools/jobs/mends/village_<battle>.patch`. They fit together in any order.
**Slow** = `slowly` in `tools/tests/village_play.mjs`: one order every 4 to 5 seconds, village and army in turns. **Good** = the first good plan. Numbers: games won of games played, minutes in brackets.
Hard has its old figures in every battle; only at Gagron men who have stepped back stay back on Hard too. "Doing nothing" was played once on each level and loses everywhere.

| Battle | Slow, Medium: before | after | Slow, Easy: before | after | Good, Medium | Good, Hard | What was changed (Easy and Medium only) |
|---|---|---|---|---|---|---|---|
| Gagron | 0 of 3 | **4 of 4** (12) | 0 of 3 | **3 of 3** (15) | 6 of 6 (10) | 3 of 3 | see below |
| Ranthambore, Akbar | 0 of 3 | **4 of 4** (13) | 3 of 3 | 3 of 3 (14) | 6 of 6 (11) | 3 of 3 | the great heat comes after 7:00 (Easy 7:20) in place of 5:30 |
| Gogunda, Man Singh | 2 of 3 | **4 of 4** (12) | 3 of 3 | 3 of 3 (14) | 6 of 6 (12) | 3 of 3 | see below |
| Ahmednagar, Murad | 0 of 3 | **4 of 4** (12) | 2 of 3 | **3 of 3** (14) | 6 of 6 (11) | 2 of 3 | see below |
| Umrani | 1 of 3 | **3 of 4** (18) | 3 of 3 | 3 of 3 (21) | 6 of 6 (18) | **0 of 3** | see below |
| Diwani | 1 of 3 | **6 of 6** (15) | 3 of 3 | 3 of 3 (15) | 6 of 6 (14) | 1 of 3 | see below |
| Vatapi | 0 of 3 (good plan 1 of 3) | **3 of 4** (14) | 3 of 3 | 3 of 3 (16) | 6 of 6 (13) | **0 of 3** | see below |
| Raichur | 3 of 3 | 6 of 6 (13) | 3 of 3 | 3 of 3 (13) | 6 of 6 (11) | 1 of 2 | nothing: the slow hand did not lose it here, so there is no patch |

## Why they were lost, and the mend

- **Gagron.** When the Sultan stood alone the men were told to leave the ring, went, and walked back to him by themselves a moment later: he was struck down whatever the player did. Now whoever has once stepped back waits for the player's word, and the Sultan can bear it for about a minute. Striking on still kills him and loses. The village has 2 minutes more, because the battle was over in 8 minutes.
- **Gogunda.** Six carts came so close together (every 26 to 36 seconds) that a newcomer met two of them. Now a third more time lies between them, the army eats more slowly in the same measure, and the road is called out 14 seconds before (was 9). At the end the riders of Mewar fall on the end of the column and not on Man Singh, and 7 of 10 men on the road are enough (was 8).
- **Ahmednagar.** A storm lasted 24 seconds, too short to go in and be called back by a slow hand. Now 40 (Easy 42), fresh men come against it every 14 seconds (was 9), and **a message says 9 seconds before: "The men are growing tired. Call them back to the camp now."** The three kingdoms come 30 seconds later (Easy 55), the prince gives up with a quarter of his men left (was a third), and the village has a minute more.
- **Umrani.** The day at the water was won; the army broke up at Nesari, ten months later. There fewer riders come through the pass (three quarters; Easy 85 of 100), and a third more time lies between two bodies.
- **Diwani.** The wounded Sultan was cut down before a slow hand could call the men back, and men who had been called back went for him again by themselves. Now nobody strikes at him without the player's order, he can bear it for 42 seconds (Easy as before, he is carried away after 5), and he is carried away as soon as fewer than four men stand beside him. A lord who gets a letter calls in 6 men (was 18) and thinks about it for 16 seconds (was 12); the help that is sent is a little smaller. Whoever goes on striking still loses.
- **Vatapi.** The night was too short, and one man near a fire brought 26 more swordsmen and 7 archers. Now the night lasts 3:30 (Easy 3:50; was 2:30), the men at the fires see 7 tiles far (was 10), and when they wake the camp 10 swordsmen come with the archers (Easy 8; was 26).

## By real mouse

`VILLAGE=1` is new in `tools/tests/slow_hand.cjs`: soldiers and villagers are trained by clicking the building and its button, houses and yards are set on the ground, villagers are sent to work by a right click. One click in 1.5 seconds, so an order takes 3 to 5.

- **Gagron, Medium: 2 of 2 won**, 11:46 and 11:12. 47 and 52 people trained by click, 8 buildings each.
- **Gogunda, Medium: 3 of 3 won**, 12:04, 11:53 and 11:55. 50 to 52 people trained, 7 or 8 buildings. No fault of the page in any of the five.

## To know

- **Hard is not mended.** The good plan loses Umrani and Vatapi there in 3 of 3 games, and Diwani in 2 of 3. A small softening was tried at Umrani and Vatapi, did not help and was taken out again. This needs work of its own.
- **Some wrong plans win on Medium now:** at Umrani riding at the camp (2 of 3) and never using the voice of Hambirrao Mohite (3 of 3; one of 2 before), at Diwani going without riders on the roads (2 of 2; none of 2 before). `BAD` in the practice players still lists them.
- **Practice plans changed** (in the patches): at Gagron and Diwani all men step back to one place, as a player does with one click; before, each man got a place of his own, which a slow hand needs a dozen orders for.
- **Checks on the mended base:** campaign, texts (0 faults), quiet and siege are well. `played.mjs` has 9 faults, on the base without my patches as well (four at Haldighati, three at Purandar, two at Chittor): most likely that test does not wait until the village is over. I left it alone.
- Story, hint and truth are unchanged, nothing has to be recorded again. One new message and one new line of the goals, both at Ahmednagar.
