# TO MEND ONLINE: two battles are won by doing nothing. Three Kings on Easy 6 of 6 times (new with the update), Second Tarain on Easy 4 of 6 and on Medium 1 of 6. The good plans on Medium are well: each of the 17 battles is won at least 3 times out of 4. Tests: 12 of 16 pass; `quiet`, `levels` and `walls` fail on the game, `mended` only on its own time limit. Ponda on Hard: the plan `both` wins only 1 of 5. Still to come: every battle on Easy and Hard.

Tested: `claude/wizardly-curie-rkbddg` at `ad2d8c0`, the branch as it is, no patch. In the rules of the game this is the same as what is online (a3cc37f): only notes for the jobs came after it. 27 December 2026.

## a) The 17 battles, good plan, Medium, seeds 1 to 4

`panipat` was taken as `panipat_vanguard`, `kaushambi` as `threekings`, the battle on that land.

| Battle | Plan | Won | Usual time | Longest |
|---|---|---|---|---|
| tarain | hold | 0 of 4 | 4:47 | 5:23 |
| chittor | sally | 3 of 4 | 10:20 | 10:20 |
| jaitpur | choose | 3 of 4 | 4:00 | 4:03 |
| tarain | wings | 3 of 4 | 2:17 | 2:17 |
| udayagiri | road | 3 of 4 | 8:29 | 9:00 |
| bhopal | starve | 4 of 4 | 4:03 | 4:10 |
| chittor | hold | 4 of 4 | 10:20 | 10:20 |
| delhi | turn | 4 of 4 | 3:50 | 3:50 |
| dewair | crowd | 4 of 4 | 5:46 | 5:47 |
| dewair | fires | 4 of 4 | 5:51 | 5:51 |
| khanwa | wing | 4 of 4 | 1:34 | 1:51 |
| mahoba | plan | 4 of 4 | 7:59 | 8:22 |
| narrai | lead | 4 of 4 | 4:02 | 4:02 |
| panipat_vanguard | round | 4 of 4 | 4:17 | 4:17 |
| ponda | both | 4 of 4 | 8:37 | 8:58 |
| ponda | north | 4 of 4 | 9:06 | 9:07 |
| salher | lure | 4 of 4 | 6:59 | 7:14 |
| sinhagad | gate | 4 of 4 | 3:02 | 3:05 |
| tarain2 | hold | 4 of 4 | 7:49 | 8:01 |
| threekings | meet | 4 of 4 | 3:54 | 4:01 |
| umrani | sunset | 4 of 4 | 10:25 | 10:32 |
| umrani | truce | 4 of 4 | 9:55 | 9:57 |

- **The lost ones:** chittor `sally` seed 3 at 10:13 (both captains carried away); jaitpur seed 1 at 4:03 (the help came too late: father and son have met); udayagiri seed 3 at 8:29 (too much grain came in); tarain `wings` seed 4 at 2:09 (Prithviraj Chauhan badly wounded).
- tarain `hold` (the wings stand still) is one of the ways the test can play, not taken as a good plan. It lost every time in `whole` as well.
- **Better than in `whole` b)** (there six seeds): umrani `truce` 3 of 6, khanwa 4 of 6. In `big`, just before the last mends, khanwa was won only 1 time out of 3.
- **khanwa is now won after about a minute and a half** (1:34 usual). Whether that counts as fought fully is for `FOUGHT.md`; it was not looked at here.

## Won without one order

The 17 battles, no orders at all, Easy, Medium and Hard, seeds 1 and 2; for the two that were won, seeds 3 to 6 as well.

| Battle | Level | Won without orders | Before the update (`51945b0`), seeds 1 to 3 | How it ends |
|---|---|---|---|---|
| threekings | **Easy** | **6 of 6** | 0 of 3 | won at 5:24 to 6:23, once at 16:46 |
| threekings | Medium, Hard | 0 of 2 each | not played | lost |
| tarain2 | **Easy** | **4 of 6** (1, 2, 5, 6) | 1 of 3 | mostly by itself: the king's guard wounds Muhammad of Ghor, see below |
| tarain2 | **Medium** | **1 of 6** (2) | 0 of 3 | the same; in `whole` b) 0 of 6 |
| tarain2 | Hard | 0 of 2 | not played | lost |

All other 15 battles: 0 of 2 on every level, none without an end.
The rules of both battles (`js/missions/samudragupta.js`, `prithviraj_last.js`) are the same as in `whole`; the land of tarain has changed since then. The cause was not looked for.
**tarain2 is a matter of chance:** the enemy rides into the king's guard, and either Prithviraj Chauhan or Muhammad of Ghor is wounded first, usually between 7:30 and 8:30. Once the sun went down while the army still stood, which is a victory too (`EVENING`). The table is from runs that are saved and loaded at 3:20; without that, seeds 1 and 6 on Easy and seed 2 on Medium are lost, seeds 2 and 5 on Easy are still won.
**threekings on Easy** ends the way a real victory does ("Ganapati is beaten, and his army goes home"), only without the player.

## A small trap in the code, harmless today

`raise` in `js/missions/kit.js` hands positions that are no whole tile on to `canPlace`, and `map.idx(i, j)` then reads a tile far away in the country. Found by the thread "age-of-india-7a", checked here on the last patch before going online (`15_release.patch.gz`, same rules): on Medium, seed 1, it happens in hotdish (3 questions) and jaitpur (7), and all ten get the same answer as with whole tiles. But any later change of the country could move a building there by a tile. Rounding in `raise` would end it.

## b) The 16 tests

**Pass (12):** hall_court, vidya, improve, leaders, orders, panels, texts, tally, campaign, played, siege, herds.
**Fail (4).** Each was repeated by itself, while other battles ran beside it, and failed again in the same way. All four pass at `51945b0`, before the update.

| Test | What fails | Matters for players |
|---|---|---|
| `quiet` | "no animal stands on the foot of a building": 1193 of 109257 looks, allowed are 2 in a thousand; before the update 8 of 110792 | only to look at |
| `levels` | "nobody stands in a rock": ganges, mewar and kaveri, seeds 1 and 3 | hardly |
| `walls` | start 4 (land 188): the computer plans no town wall at all, "planned 0" | the computer is easier to storm there |
| `mended` | "salher: without one order it is lost": not over after 900 s | no, the test is too short |

- **quiet:** in the open match at the first hall, in both ages. The Royal Hall has a new court since then, so perhaps the animals still go by its old plot; that is a guess.
- **levels:** looked at for seed 3 on a smaller land: one spearman of the player starts on a tile that counts as closed. He walks off normally when he is sent.
- **walls:** starts 1 to 3 are well (hole closed after 3 s). The hole that was never closed in `whole` (start 1) is mended. The lands of this test are larger now (188, 219, 161, 188 instead of 128, 152, 100, 128), so the comparison with before is not on the same land. The cause was not looked for.
- **mended:** salher now gives the garrison longer. Without orders it is lost to hunger at 18:01, before the update at 15:00, and the test stops at 15:00. The game is well; the limit of 900 s in the test needs to be longer. Not changed here.

## c) Ponda and Kanchi on Hard, seeds 1 to 5

| Battle | Plan | Won | Usual time | Longest |
|---|---|---|---|---|
| ponda | both | **1 of 5** | 10:16 | 10:20 |
| ponda | north | 4 of 5 | 10:27 | 10:31 |
| kanchi | mercy | 5 of 5 | 3:54 | 4:19 |

All five losses at Ponda are "Too few": too few men left to climb a wall, between 10:10 and 10:24. So Ponda on Hard can be won, by the plan `north`; on Medium both plans win 4 of 4.
No error, and no battle without an end.
