# Not decided yet: part a) is done, the battles b) and c) and the browser d) are still running. Nothing in a) breaks a battle of the present game; one new fault in the open match (`walls`) and one contradiction (`herds`) should be looked at before it goes online.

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
