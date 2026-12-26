# Not decided yet: parts a) and d) are done, the battles b) and c) are still running. So far nothing breaks a battle of the present game, and the browser part passed. One new fault in the open match (`walls`) and one contradiction (`herds`) should be looked at before it goes online.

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

Not run in a): the players' tests battle by battle. Every battle is played in b) and c).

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
- **Panipat runs slower** than the others: 35 pictures a second, and 34 in a second, shorter run. The computer was busy with other tests, and it was not compared with the game without patches, so this is no proof of a fault.
- To be fair to the game: three steps failed at first because of mistakes in my own test (the box to choose the army began on the task panel at Panipat and Khanwa; the story before the last page at Haldighati was not waited for). They were corrected and repeated, and passed.

Not tested: sound, other browsers, a phone, Enter while something is typed.
