# Closed, overtaken by `release`: `whole` itself never went online, the newer release did, see `station/release.md`. Here a), b) and d) are done. c) (Easy and Hard) was not run on this base, `release` c) does it on the newer one. Found: doing nothing wins no battle on Medium, and the browser part passed. Against it stood five battles where the good plan wins less than 5 of 6 (umrani, chittor, khanwa, palkhed, tarain), the computer's town wall (`walls`) and the test `herds`.

Tested: `claude/wizardly-curie-rkbddg` at `51945b0` with `04_mend4_2.patch`, `08_wide_joined.patch.gz`, `09_wide_mend.patch`, `10_whole.patch` (md5 d6f0ee1c…, as in the queue), then `python3 tools/stamp.py`. All four went on cleanly. 27 December 2026.
For comparison: **base** = the same commit without patches; **next** = 0d0174e with 04, 08 and 09, without 10.

## a) The tests

50 runs, up to 10 side by side, below normal priority, 10 minutes. **45 passed, 5 failed** (four different tests). Each failing test was run again, on `whole` and on the unpatched copy; the two lands were run again on base and next only.

| Test | What fails | Again | Without patches | Since |
|---|---|---|---|---|
| `walls` | start 1 (land 188): the computer does not close the hole in its town wall within 180 s | fails always (3 of 3) | passes | 04, 08 or 09: fails in the same way on next |
| `herds` | "no herds in" hydaspes, kalinga, tarain | fails always | passes | the wide lands, see below |
| `land` | itakhuli: only 619 of 13532 free tiles hang together; kayamkulam: 120 tiles shut in | same on next | passes | 04, 08 or 09 |
| `drawings` | the text `truth` of tipu / tungabhadra is not that of `docs/writing/tipu/tipu.json` | fails always | **failed before too** | not the patches |

- **`walls`**: start 4 (also land 188) needs 175 s, only just inside the limit. Without patches the four starts need 0 to 6 s, but there they are played on smaller lands (100 to 152), so the two are not the same ground. The cause was not looked for. It concerns the computer's town in an open match.
- **`herds`**: 26 to 30 deer and sheep per battle, none of them on the old field: all stand in the new country around it, put there by `herds()` in `js/bigland.js`. So the test and the new country contradict each other. Either the test should ask only for the old field, or the animals should stay out of battles. Nothing was changed.
- **`land`**: both lands belong to paused campaigns that are not in the menu. **All other lands pass.** Note that `09_wide_mend.patch` changes only this test (it accepts two places apart at panhala1673, makes an exception for saraighat and skips `regions_wide`), so for those lands "passes" means by the changed rule.
- **Better than before**: `seeds` passes for all battles, 20 starts each. In what is online (3415fb8) the cistern at Salher and a trench at Raichur were missing in 8 of 20 starts.
- **Passed among others**: `leaders`, `orders`, `panels`, `mended`, `texts`. `vidya` is not in this copy.
- `open_match` by itself uses land 100, so it was also run on the new sizes 161, 188 and 219 (start 3, 15 minutes of play): no fault.

Not run in a): the players' tests battle by battle. Every battle is played in b), on Medium.

## b) Every battle on Medium, seeds 1 to 6

450 runs of the node tests, 10 side by side, 37 minutes. **Without orders no battle is won, 0 of 6 everywhere.** No battle runs without an end. The longest is Kalinga, 23 minutes.

### Good plan below 5 of 6

| Battle | Plan | Won | Without patches | Lost at | Reason |
|---|---|---|---|---|---|
| umrani | truce | 3 of 6 | 5 of 6 | 9:12 to 9:18 | "The army breaks up" (seeds 2, 3, 6) |
| chittor | sally | 4 of 6 | 5 of 6 | 9:49, 10:20 | both captains are wounded and carried away (3, 4) |
| khanwa | wing | 4 of 6 | 5 of 6 | 6:12 twice | time: Maharana Sanga was carried off, then the army falls apart before the guns are silent (1, 3) |
| palkhed | ring | 4 of 6 | 5 of 6 | 5:09, 5:10 | too few men left (1, 5) |
| tarain | wings | 4 of 6 | 5 of 6 | 1:53, 1:55 | Prithviraj Chauhan is badly wounded (4, 5) |

- "Without patches" is `51945b0` alone, the same seeds, on the old narrow lands. All five are one or two wins better there. Only these five were compared, and they were picked because they had gone badly here, so this is a hint that they became harder, not a proof.
- umrani and chittor have a second plan that does better: `sunset` 6 of 6, `hold` 5 of 6.
- tarain `hold` (the wings stand still) wins 0 of 6. It is one of four ways the test can play, not taken as a good plan here.

### Exactly 5 of 6, one loss each

| Battle | Plan | Lost at | Reason |
|---|---|---|---|
| ahmednagar_murad | strike | 3:55 | the army is spent |
| bhopal | starve | 3:56 | too few men left |
| chittor | hold | 7:43 | both captains carried away |
| delhi | turn | 4:08 | too few men left |
| jaitpur | choose | 4:03 | the help came too late: father and son have met |
| kasahrada | late | 5:19 | Rani Naiki Devi and the child were led out of the battle |
| kondavidu | door | 8:29 | the door is shut again: too few went in |
| raichur | bait | 6:13 | too few men left |
| udayagiri | road | 8:29 | too much grain came in |
| umberkhind | trap | 4:08 | Shivaji Maharaj is wounded and carried away |

All others: 6 of 6.

### Two small differences after saving and loading

- **salher** (seeds 5, 6): saved at 100 s, one camp of the enemy is not yet seen before and seen after loading (looked at closely for seed 5). Likely because sight is not worked out on every tick, but is on loading; harmless then. Also on next (04, 08, 09), not without patches.
- **palkhed** (seed 5): after loading, one more tree counts as cleared (`cleared` in `js/save.js`). **There before the patches too.** The cause was not looked for.

### All battles, worst first

Times are the usual (middle) time in minutes; "longest" is over all runs of the battle.

| Battle | Good plan | Won with it | Won without orders | Time, good plan | Time, no orders | Longest |
|---|---|---|---|---|---|---|
| tarain | hold | 0 of 6 | 0 of 6 | 4:43 | 4:27 | 5:00 |
| umrani | truce | 3 of 6 | 0 of 6 | 9:43 | 3:08 | 9:44 |
| chittor | sally | 4 of 6 | 0 of 6 | 10:20 | 7:17 | 10:20 |
| khanwa | wing | 4 of 6 | 0 of 6 | 1:56 | 6:12 | 6:12 |
| palkhed | ring | 4 of 6 | 0 of 6 | 5:27 | 1:23 | 5:27 |
| tarain | wings | 4 of 6 | 0 of 6 | 2:29 | 4:27 | 5:00 |
| ahmednagar_murad | strike | 5 of 6 | 0 of 6 | 4:03 | 2:13 | 4:13 |
| bhopal | starve | 5 of 6 | 0 of 6 | 4:03 | 4:14 | 4:14 |
| chittor | hold | 5 of 6 | 0 of 6 | 10:20 | 7:17 | 10:20 |
| delhi | turn | 5 of 6 | 0 of 6 | 4:10 | 6:51 | 6:51 |
| jaitpur | choose | 5 of 6 | 0 of 6 | 4:00 | 2:45 | 4:22 |
| kasahrada | late | 5 of 6 | 0 of 6 | 4:54 | 4:57 | 5:19 |
| kondavidu | door | 5 of 6 | 0 of 6 | 7:34 | 3:31 | 8:29 |
| raichur | bait | 5 of 6 | 0 of 6 | 4:44 | 3:17 | 6:13 |
| udayagiri | road | 5 of 6 | 0 of 6 | 8:29 | 3:45 | 9:00 |
| umberkhind | trap | 5 of 6 | 0 of 6 | 2:36 | 11:09 | 11:40 |
| ahmedabad_akbar | sweep | 6 of 6 | 0 of 6 | 4:01 | 2:27 | 4:02 |
| ahmednagar | gap | 6 of 6 | 0 of 6 | 3:42 | 3:34 | 4:53 |
| bayana | roads | 6 of 6 | 0 of 6 | 5:04 | 2:03 | 5:07 |
| bazbahadur | tour | 6 of 6 | 0 of 6 | 6:01 | 3:27 | 6:07 |
| chakan | ears | 6 of 6 | 0 of 6 | 8:00 | 5:53 | 8:00 |
| dewair | crowd | 6 of 6 | 0 of 6 | 5:47 | 10:01 | 10:01 |
| dewair | fires | 6 of 6 | 0 of 6 | 5:51 | 10:01 | 10:01 |
| dholpur | quick | 6 of 6 | 0 of 6 | 1:47 | 3:37 | 3:47 |
| dindori | three | 6 of 6 | 0 of 6 | 8:27 | 2:12 | 8:50 |
| diwani | posts | 6 of 6 | 0 of 6 | 7:50 | 3:44 | 8:29 |
| forestkings | paths | 6 of 6 | 0 of 6 | 4:04 | 2:12 | 4:05 |
| gagron | yield | 6 of 6 | 0 of 6 | 1:28 | 7:30 | 22:38 |
| gogunda | roads | 6 of 6 | 0 of 6 | 8:33 | 6:43 | 8:33 |
| gogunda_amber | guard | 6 of 6 | 0 of 6 | 4:16 | 3:12 | 4:21 |
| gudapura | trust | 6 of 6 | 0 of 6 | 7:01 | 14:31 | 15:55 |
| haldighati | field | 6 of 6 | 0 of 6 | 5:55 | 5:55 | 8:38 |
| haldighati | pass | 6 of 6 | 0 of 6 | 4:00 | 5:55 | 8:38 |
| haldighati_amber | plain | 6 of 6 | 0 of 6 | 4:29 | 4:36 | 4:54 |
| hinduvat | height | 6 of 6 | 0 of 6 | 3:56 | 6:01 | 6:08 |
| hotdish | three | 6 of 6 | 0 of 6 | 4:54 | 2:29 | 4:59 |
| hydaspes | smart | 6 of 6 | 0 of 6 | 11:16 | 11:30 | 11:37 |
| kalinga | smart | 6 of 6 | 0 of 6 | 22:48 | 17:00 | 23:09 |
| kanchi | mercy | 6 of 6 | 0 of 6 | 3:37 | 6:40 | 6:40 |
| kasahrada | river | 6 of 6 | 0 of 6 | 4:04 | 4:57 | 5:05 |
| khatoli | line | 6 of 6 | 0 of 6 | 3:33 | 4:26 | 4:43 |
| kolhapur | wings | 6 of 6 | 0 of 6 | 3:49 | 1:34 | 4:04 |
| kondavidu | buttons | 6 of 6 | 0 of 6 | 7:01 | 3:31 | 7:13 |
| kumbhalgarh | soon | 6 of 6 | 0 of 6 | 6:47 | 10:54 | 11:47 |
| kumbhalgarh | wait | 6 of 6 | 0 of 6 | 8:32 | 10:54 | 11:47 |
| lastgate | hold | 6 of 6 | 0 of 6 | 7:15 | 4:57 | 7:15 |
| lasthunt | move | 6 of 6 | 0 of 6 | 7:03 | 4:41 | 8:09 |
| lastride | lure | 6 of 6 | 0 of 6 | 6:47 | 4:26 | 7:06 |
| mahoba | plan | 6 of 6 | 0 of 6 | 8:22 | 20:09 | 20:23 |
| mohi | wait | 6 of 6 | 0 of 6 | 6:22 | 12:33 | 12:34 |
| narmada | watch | 6 of 6 | 0 of 6 | 6:49 | 7:02 | 8:22 |
| narrai | lead | 6 of 6 | 0 of 6 | 3:59 | 4:42 | 6:01 |
| narrai2 | heels | 6 of 6 | 0 of 6 | 4:03 | 4:06 | 5:40 |
| narrai2 | night | 6 of 6 | 0 of 6 | 3:34 | 4:06 | 5:40 |
| panhala | two | 6 of 6 | 0 of 6 | 2:02 | 9:00 | 9:00 |
| panhala1673 | sound | 6 of 6 | 0 of 6 | 5:19 | 12:00 | 12:00 |
| panipat_vanguard | round | 6 of 6 | 0 of 6 | 4:17 | 5:30 | 5:43 |
| pataliputra | edge | 6 of 6 | 0 of 6 | 12:55 | 4:56 | 15:26 |
| pavankhind | turns | 6 of 6 | 0 of 6 | 5:07 | 4:19 | 5:07 |
| ponda | both | 6 of 6 | 0 of 6 | 9:58 | 5:09 | 10:02 |
| ponda | north | 6 of 6 | 0 of 6 | 10:04 | 5:09 | 10:08 |
| pratapgad | sides | 6 of 6 | 0 of 6 | 3:20 | 5:04 | 5:06 |
| pune | quiet | 6 of 6 | 0 of 6 | 3:12 | 7:00 | 7:00 |
| purandar | stones | 6 of 6 | 0 of 6 | 4:01 | 3:10 | 4:14 |
| purandar1665 | once | 6 of 6 | 0 of 6 | 9:00 | 7:23 | 9:00 |
| puri | ebb | 6 of 6 | 0 of 6 | 3:15 | 6:35 | 6:35 |
| ranthambore | sally | 6 of 6 | 0 of 6 | 4:34 | 4:21 | 4:42 |
| ranthambore_akbar | road | 6 of 6 | 0 of 6 | 4:51 | 4:09 | 7:01 |
| salher | lure | 6 of 6 | 0 of 6 | 7:21 | 15:01 | 15:01 |
| seleucus | show | 6 of 6 | 0 of 6 | 10:36 | 3:08 | 10:38 |
| sinhagad | gate | 6 of 6 | 0 of 6 | 2:59 | 10:00 | 10:00 |
| sonpet | gather | 6 of 6 | 0 of 6 | 5:09 | 5:01 | 5:15 |
| stone | lead | 6 of 6 | 0 of 6 | 3:36 | 6:23 | 6:59 |
| tarain2 | hold | 6 of 6 | 0 of 6 | 8:01 | 7:19 | 8:17 |
| threekings | meet | 6 of 6 | 0 of 6 | 4:01 | 4:22 | 5:26 |
| umrani | sunset | 6 of 6 | 0 of 6 | 10:17 | 3:08 | 10:20 |
| uncle | feed | 6 of 6 | 0 of 6 | 6:10 | 6:51 | 7:30 |
| vatapi | hold | 6 of 6 | 0 of 6 | 6:30 | 5:18 | 8:20 |
| vellore | two | 6 of 6 | 0 of 6 | 7:30 | 15:01 | 15:01 |

## d) In the browser

Chrome without a window, 1920x1080, real mouse and key events, while the node tests ran beside it. **Passed. No error in the console in any run, no file missing** except `favicon.ico`, which Chrome asks for by itself.

| Run | Played | Enter halts, Enter goes on | Save, play on, open, go on | Pictures a second |
|---|---|---|---|---|
| Open match, land 219 | 210 s | yes | yes, the same game | 87 |
| Panipat: The Vanguard | 212 s | yes | yes, the same game | **35** |
| Khanwa | 210 s | yes | yes, the same game | 83 |
| Haldighati, lost on purpose | 56 s | not tried | not tried | not measured |

- **Open match**: a villager is chosen and sent to work, a house is placed, by mouse.
- **Haldighati**: Maharana Pratap was sent into the enemy by mouse. The plate showed his strength falling, both warnings came ("is wounded", "is badly wounded"), then the battle was lost. The story comes first, then the page "Maharana Pratap is badly wounded and carried away. The battle is lost." "Again" begins the battle at once.
- **Khanwa**: Maharana Sanga was carried off and the battle went on with Ajja of the Jhalas, whose plate took the place of his.
- **Panipat runs slower** than the others, about 35 pictures a second, while the computer was busy with other tests. **Not clearly the patches**: played in turn, it gave 37 and 40 without them, 37 and 36 with them.
- To be fair to the game: three steps failed at first because of mistakes in my own test (the box to choose the army began on the task panel at Panipat and Khanwa; the story before the last page at Haldighati was not waited for). They were corrected and repeated, and passed.

Not tested: sound, other browsers, a phone, Enter while something is typed.
