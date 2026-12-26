# Queue for the test station (job E)

Work from the top. An entry is done when its report is on `claude/laptop-reports` in `station/<name>.md`. New entries are added here at the end. The owner has decided: first the game as it is gets polished, the new campaigns come later.

1. `online`: the branch as it is at the moment (no patch). All tests. This is the yardstick for the others.
2. `orders2`: `01_ui15.patch`, then `02_orders2.patch` on commit e3862c6. All tests, and `node tools/tests/people.mjs` three times.
3. `online-battles`: the branch as it is. Every battle of all 16 campaigns on Easy, Standard and Hard, four seeds each: the good plan and no orders at all. Which battles are won by doing nothing, which are lost by the good plan, which take longer than 25 minutes.
4. `refilm` (do this one between the tests, when the card has room; it is for the thread that filmed the teaser clips): on commit e3862c6 or later, same way of filming as before.
   - `6_siege_a` again: no animal of any kind within 45 tiles, no cannon (oxen draw them), the same near view of the struck wall, 6 seconds.
   - `7_rain_a` again: riders and war elephants cross the wet field from left to right in heavy rain, near view, no loose animals, 6 seconds.
   - If there is time: `5_elephants_b` and `4_battle_a` without the deer, buck and birds at the edge of the field.
   Smaller copies (20 Mbit) to `teaser/` on `claude/laptop-reports`, the originals stay in `film/shots`.
