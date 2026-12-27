# YES for the changed battles, as they are online now: all eight changed battles are won every time by the slow hand and by the good plan, and never without orders. None of them has to go back.

The other battles are being played once more on the same commit, because many mission files changed; that follows below when done.

## What is online now (0c51515): the eight changed battles, 27 December, 16:12 to 16:42

`claude/wizardly-curie-rkbddg` at `0c51515` as it is, without a patch. 88 games: slow hand and good plan on Medium, seeds 1 to 3; no orders on Medium, seeds 1 and 2, and on Easy, seeds 1 to 3. The queue asked for `stone`, `palkhed`, `chittor`, `threekings` and `tarain`; `udayagiri`, `salher` and `tarain2` were changed too.

| Battle | Plan (slow / good) | Slow hand | Good plan | No orders, Medium | No orders, Easy | Time won: slow | Time won: good | Time, no orders (Medium, Easy) |
|---|---|---|---|---|---|---|---|---|
| threekings | meet | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 10:24 | 10:54 | 11:19, 13:32 |
| palkhed | ring | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 12:07 | 12:00 | 8:04, 10:41 |
| tarain | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 9:27 | 9:13 | 9:31, 13:25 |
| tarain2 | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 14:10 | 14:13 | 13:39, 15:46 |
| chittor | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 11:27 | 11:27 | 11:27, 7:37 |
| salher | lure | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 14:39 | 14:02 | 17:16, 21:10 |
| stone | lead | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 15:00 | 14:08 | 16:26, 18:10 |
| udayagiri | buttons / road | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 3 | 16:50 | 15:46 | 10:09, 12:58 |

- `stone`: 6 of 6, before 0 of 6 (on the patch). `chittor`: slow hand 3 of 3, before 0 of 3. `udayagiri`: slow hand 3 of 3, before 0 of 3. `salher`: slow hand 3 of 3, before 2 of 3.
- `tarain2` on Easy without orders is now lost in all three games; on the patch it was won.
- Every game without orders ended as lost, the longest after 21:10 (`salher`, Easy); the limit was 30 minutes.
- No difference after saving and loading in any game.

Not tested here: these battles on Hard, and in a browser.

---

# Before: the patch on 850fd4b (out of date for the eight battles above)

Was NO because of `stone` and `chittor`; the release went online meanwhile (32beaad) with both changed. The changed battles are tested again on what is online, see below when done. On the patch: `stone` could not be won, `chittor` was much harder than its old form (slow hand 0 of 3, before 3 of 3), `tarain2` is won on Easy without one order. 41 of the 55 battles with a village are won every time, by the slow hand and by the good plan. All 14 battles without a village are won, no error.

Tested: `claude/wizardly-curie-rkbddg` at `850fd4b` with `20_villages2.patch.gz` (md5 of the unpacked patch f1a09fc2..., as in the queue), then `python3 tools/stamp.py`. The patch went on cleanly. 27 December 2026.
Played with the practice player and the slow hand of the game (`tools/tests/village_play.mjs`), saved and loaded once at 3:20. Tried against `tools/tests/village.mjs` in three games: the same result each time. No difference after saving and loading in any game.


The missing line of the last page (`end-why`) was put in by hand, as the queue says (5ab760c). The rules of the game did not change, so all games count.

## a) and b), all 55 battles with a village

495 games: slow hand and good plan on Medium, seeds 1 to 3; no orders on Medium, seeds 1 and 2; no orders on Easy, seed 1. Worst first.

| Battle | Plan (slow / good) | Slow hand | Good plan | No orders, Medium | No orders, Easy | Time won: slow | Time won: good |
|---|---|---|---|---|---|---|---|
| tarain2 | hold | 3 of 3 | 3 of 3 | 0 of 2 | 1 of 1 | 14:33 | 14:28 |
| stone | lead | 0 of 3 | 0 of 3 | 0 of 2 | 0 of 1 | - | - |
| chittor | hold | 0 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | - | 11:27 |
| udayagiri | road | 0 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | - | 14:52 |
| ahmednagar | gap | 1 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:19 | 9:42 |
| bazbahadur | tour | 1 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:57 | 12:38 |
| haldighati_amber | plain | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:04 | 10:48 |
| jaitpur | choose | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:08 | 10:04 |
| panipat_vanguard | round | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:58 | 10:43 |
| pataliputra | edge | 3 of 3 | 1 of 3 | 0 of 2 | 0 of 1 | 17:58 | 12:07 |
| ranthambore | sally | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:58 | 10:39 |
| salher | lure | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 16:09 | 13:14 |
| sonpet | gather | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:53 | 11:39 |
| uncle | feed | 2 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:37 | 12:24 |
| seleucus | show | 3 of 3 | 2 of 3 | 0 of 2 | 0 of 1 | 17:14 | 17:10 |
| ahmednagar_murad | strike | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:33 | 11:02 |
| bayana | roads | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:46 | 11:27 |
| bhopal | starve | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:05 | 10:40 |
| chakan | ears | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 14:06 | 14:06 |
| dewair | fires | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:55 | 11:41 |
| dholpur | quick | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 9:45 | 8:30 |
| diwani | posts | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:32 | 14:11 |
| forestkings | paths | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:19 | 10:43 |
| gagron | yield | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:05 | 10:06 |
| gogunda | roads | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 14:46 | 14:46 |
| gogunda_amber | guard | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:52 | 11:41 |
| gudapura | trust | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 8:57 | 12:07 |
| haldighati | field | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:25 | 12:08 |
| hinduvat | height | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 14:37 | 14:40 |
| hydaspes | smart | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 14:08 | 14:07 |
| kanchi | mercy | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:37 | 9:11 |
| kasahrada | river | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:17 | 10:14 |
| khanwa | wing | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 8:06 | 7:53 |
| khatoli | line | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:41 | 15:27 |
| kolhapur | wings | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:04 | 10:23 |
| kondavidu | buttons / door | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:43 | 13:51 |
| lastgate | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:05 | 13:18 |
| mahoba | plan | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:02 | 15:02 |
| mohi | wait | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:26 | 12:20 |
| narmada | watch | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:10 | 13:15 |
| narrai | lead | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:21 | 10:21 |
| narrai2 | night | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:23 | 10:33 |
| palkhed | ring | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:12 | 12:00 |
| ponda | both | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:55 | 15:08 |
| pratapgad | sides | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:58 | 11:00 |
| purandar | stones | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:30 | 10:16 |
| purandar1665 | once | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:10 | 15:10 |
| puri | ebb | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 9:53 | 9:27 |
| raichur | bait | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:05 | 10:14 |
| ranthambore_akbar | road | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:29 | 11:06 |
| tarain | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 9:37 | 9:20 |
| threekings | meet | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 10:08 | 10:02 |
| umberkhind | trap | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 12:43 | 12:52 |
| umrani | truce | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 18:14 | 18:41 |
| vatapi | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:52 | 13:37 |

The times count from the start of the game, the time in the village included. `chittor` begins as a fort, without villagers.

### Won without orders, or too long

- **`tarain2`, Easy, seed 1: won without one order** after 17:07.
- `hinduvat`, Easy, seed 1: no end after 40:00, stopped there; not won (wanted: lost within 30 minutes).
- `mahoba`, Easy, seed 1: lost, but only after 35:51 (wanted: lost within 30 minutes).
- `kolhapur`, Easy, seed 1: no end after 40:00, stopped there; not won (wanted: lost within 30 minutes).

### The Stone: cannot be won as it is

| What was tried (Medium) | Seeds | Result |
|---|---|---|
| good plan `lead` | 1, 2, 3 | lost at 13:45, 13:40, 19:15 |
| slow hand `lead` | 1, 2, 3 | lost at 15:29, 13:06, 13:18 |
| `lead`, but Hammir Dev Chauhan stays at the hall | 1, 2 | lost at 15:47, 13:34 |
| `chase`, `late`, `sally` | 1 each | lost at 20:00, 16:32, 8:16 |

- **How it goes** (good plan, seed 1): the mound falls (8:31), Nusrat Khan is hit (12:20), and the ride out to the camp of Ulugh Khan begins (12:42). A minute later Hammir Dev Chauhan is badly wounded. By then 169 of the own people have fallen, and the gate is broken.
- **Too few men are left for the ride out.** At 5 minutes there are 77 soldiers, at 10 minutes only 21 to 30 in five of the first six games, 71 in one.
- In its old form (`whole` b), the same plan won 6 of 6, after 3:36.
- With the king at the hall the battle still ends in defeat, so his riding along is not the only reason.

### The slow hand on the old form (`ad2d8c0`, online until now), Medium, seeds 1 to 3

| Battle | With the village (patch) | Old form |
|---|---|---|
| chittor | **0 of 3** | 3 of 3 |
| stone | **0 of 3** | 3 of 3 |
| udayagiri | 0 of 3 | 0 of 3 |
| ahmednagar | 1 of 3 | 2 of 3 |
| bazbahadur | 1 of 3 | 2 of 3 |
| pataliputra | 3 of 3 | 2 of 3 |

So `chittor` and `stone` became harder through this release. `udayagiri` was too hard for a slow hand before. For the other three a difference of one game says nothing.

### Every other lost game with a plan

| Battle | Player | Seed | Lost at | How the game says it |
|---|---|---|---|---|
| ahmednagar | slow hand | 1 | 11:44 | It is morning, and the gap is open |
| ahmednagar | slow hand | 3 | 10:27 | They are in the fort |
| bazbahadur | slow hand | 1 | 10:25 | Too many are lost |
| bazbahadur | slow hand | 2 | 12:51 | Too many are lost |
| chittor | slow hand | 1 | 10:33 | The fort is lost |
| chittor | slow hand | 2 | 9:23 | Both captains are wounded and carried away |
| chittor | slow hand | 3 | 10:09 | Both captains are wounded and carried away |
| haldighati_amber | slow hand | 1 | 12:56 | The army runs |
| jaitpur | slow hand | 1 | 14:47 | The rains are here |
| panipat_vanguard | slow hand | 3 | 11:01 | He is through |
| pataliputra | good plan | 1 | 13:06 | Nobody trusts him any more |
| pataliputra | good plan | 3 | 16:34 | Nobody trusts him any more |
| ranthambore | slow hand | 1 | 12:44 | Hammir Dev Chauhan is wounded and carried away |
| salher | slow hand | 2 | 24:17 | Each alone |
| seleucus | good plan | 2 | 13:44 | Nobody wants to talk |
| sonpet | slow hand | 1 | 11:40 | The field is lost |
| udayagiri | slow hand | 1 | 13:58 | No stonecutters are left |
| udayagiri | slow hand | 2 | 13:11 | No stonecutters are left |
| udayagiri | slow hand | 3 | 15:05 | No stonecutters are left |
| uncle | slow hand | 2 | 11:06 | Pulakeshin II is wounded and carried away |

- **udayagiri:** the slow hand loses all its stonecutters each time, while 57 to 65 soldiers still stand. The good plan wins 3 of 3.
- **pataliputra:** lost twice by the good plan because the villages no longer trust him ("Nobody trusts him any more"), while the slow hand wins 3 of 3 with the same plan. The cause was not looked for.

## c) The battles without a village, good plan, Medium, seed 1

Won, all 15 games of 14 battles, no error: ahmedabad_akbar, delhi, dindori, hotdish, kalinga (22:21, the longest), kumbhalgarh (both plans), lasthunt, lastride, panhala, panhala1673, pavankhind, pune, sinhagad, vellore.

## The last page in the browser

Hydaspes was lost on purpose in Chrome, 1920x1080, muted, by mouse: over the new map of India, through the village, "The army is ready", then the battle. The last page says what it was lost by and what to try ("King Porus stood alone too long. Keep him behind the elephants, and bring the army to the camp before the last attack."). Four warnings came before, "Play again" begins the battle anew, no error in the console. Not tested: the page after a victory, and the other battles that have such a sentence.
