# Queue for the test station (job E)

Work from the top. An entry is done when its report is on `claude/laptop-reports` in `station/<name>.md`. New entries are added here at the end. The owner has decided: first the game as it is gets polished, the new campaigns come later.

Order from 18:00 UTC on 26 December: `wide-final`, `mend4`, `online-battles`, `refilm`. Lachit, Rudrama and Chola are paused: do not test them.

1. `online` (done): the branch as it is at the moment (no patch). All tests. This is the yardstick for the others.
2. `orders2`: WAIT. The patches had a fault and were taken out; new ones come. Skip this entry until the word WAIT is gone.
3. `online-battles`: the branch as it is. Every battle of all 16 campaigns on Easy, Standard and Hard, four seeds each: the good plan and no orders at all. Which battles are won by doing nothing, which are lost by the good plan, which take longer than 25 minutes.
4. `refilm` (do this one between the tests, when the card has room; it is for the thread that filmed the teaser clips): on commit e3862c6 or later, same way of filming as before.
   - `6_siege_a` again: no animal of any kind within 45 tiles, no cannon (oxen draw them), the same near view of the struck wall, 6 seconds.
   - `7_rain_a` again: riders and war elephants cross the wet field from left to right in heavy rain, near view, no loose animals, 6 seconds.
   - If there is time: `5_elephants_b` and `4_battle_a` without the deer, buck and birds at the edge of the field.
   Smaller copies (20 Mbit) to `teaser/` on `claude/laptop-reports`, the originals stay in `film/shots`.
5. `wide-final` (**most important now**; ARCHIVE RENEWED 18:15 UTC: smooth_a is online already and no longer in it, `7-bigland_mend.patch` is new and mends what WIDE-laptop.md part 3 found; if you had begun with the older archive, begin again with this one, only the parts that depend on it): commit c37a2e7 or later plus the seven patches in `03_wide_final.tar.gz`, put on in the order of their numbers with `git apply` (clone with `core.autocrlf=false`; the archive is binary, so its line ends are safe). The lands in their final sizes: small 25,864, medium 35,216, large 47,808 tiles; open match 161 / 188 / 219.
   - a) `levels`, `quiet`, `campaign`, `played`, `regions`, `land` (all lands).
   - b) Every battle with a practice player, Standard, seeds 1 to 4: each good plan and no orders. Compare with your own report `online` and with WIDE-laptop.md. `hydaspes.mjs` and `kalinga.mjs` have fixed places: check whether they were mended, else say so.
   - c) Men who leave the old field during a battle (the worst were tarain2, pratapgad, bazbahadur, jaitpur, mahoba's villagers, sonpet).
   - d) Frame times on the graphics card as in SMOOTH-laptop.md: Panipat (large), Haldighati (medium), open match 188 and 219: old with smooth_a only, against all seven.
   - e) (NOT here: the thread "Git commit signing and push access" does this part, with the same archive, report `WIDE-laptop.md` part 4.) One picture of the whole land and one of the start view for every battle, in contact sheets of about 12 (small JPEG), so that a straight edge, a sharp hook of a river or an empty corner can be found.
   Report in pieces as they are done: `station/wide-final.md`.
6. `mend4` (after a) and b) of `wide-final`): commit 954b7c0 or later plus `04_mend4_2.patch` alone. All tests of entry 1, above all `campaign`, `played`, `quiet`, `mended` and the new `panels`; then every battle that has a leader who can be wounded: good plan and no orders on Standard, seeds 1 to 3, compared with your report `online`. Report `station/mend4.md`, the verdict in the first line.
