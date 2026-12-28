# Balance of open matches (part 9, point 2): HANDOVER, not finished

State of 28 December 2026. **No number of the game has been changed yet for this job.** Done so far: how to measure, and the first part of the table "before".

## The most important finding
**The measurements of part 8 were of a match nobody plays.** `levels_play.mjs` starts a match without rules, as only very old saves have it. Every match from the menu has rules: a people limit (200) and a character of the opponent, and on Medium it then takes the calm numbers in `js/rivals.js` (`CALM`, `HOW`), which replace most of `LEVELS.standard` in `js/ai.js`.
- So "the newcomer loses after 30 minutes on Medium" is true only for matches without rules.
- "The first attack comes at 400 seconds with 11 men" does not happen either: `soft.visits` stands above `firstAttack` and `wave`. In real matches the first visit comes between minute 8 and 15 with 3 to 9 men against a newcomer and 9 to 12 against a better player, depending on the character.
- The softening of part 8 (`richer`, `ramAt`, `careAt`, `steps`) was therefore fitted to the wrong match. In a real match `CALM` replaces `waveMax` and `waveLate` of `richer`; the rest still counts. Look at it again: is it needed at all?

## How to measure
`node tools/tests/balance.mjs <easy|standard|hard> <idle|newcomer|ordinary|able|good> <seed ...>` deals a match exactly as the menu does (land, kingdoms and character by chance, limit 200, middle size). `LOUD=1` a line every four minutes, `WAY=raider` a fixed character, `ONLINE=1` without the new things whose pictures are missing (not tried yet), `MINUTES=80`.
One match takes 15 to 60 seconds. Four at a time are right for four cores:

    for s in 1 2 3 4 5 6 7 8; do for k in newcomer idle ordinary able; do echo "$k $s"; done; done | xargs -P4 -L1 bash -c 'node tools/tests/balance.mjs standard $0 $1'

The kind `careful` named in the first lines of the test does not exist yet.

## Medium, before (first matches; 8 of each are needed)

| player | seed | land | character | result | minute | first march |
|---|---|---|---|---|---|---|
| newcomer | 1 | ganges | horse | won | 48.3 | 12 min, 7 men |
| newcomer | 2 | kaveri | even | won | 50.2 | 9 min, 6 men |
| newcomer | 3 | narmada | raider | won | 42.7 | 8 min, 3 men |
| idle | 1 | ganges | horse | lost | 18.1 | 12 min, 7 men |
| idle | 2 | kaveri | even | lost | 23.1 | 9 min, 6 men |
| idle | 3 | narmada | raider | lost | 25.3 | 8 min, 3 men |
| idle | 4 | odisha | builder | lost | 24.0 | 15 min, 9 men |
| ordinary | 1 | ganges | horse | won | 33.2 | 12 min, 10 men |
| ordinary | 2 | kaveri | even | won | 57.8 | 9 min, 9 men |
| able | 1 | ganges | horse | won | 27.9 | 12 min, 12 men |
| able | 2 | kaveri | even | won | 27.6 | 9 min, 11 men |

The new buildings and soldiers were in these matches (as with `?standins`).

What it seems to show, with too few matches to prove it:
- The newcomer already wins, at about minute 43 to 50; the wish is 50 to 60.
- Whoever does nothing loses, at minute 18 to 25. Good.
- The able player is far too quick, about minute 28, and the ordinary one is uneven (33 and 58).

So the attack need not become softer. **The opponent's town must hold out longer.**

## Is the newcomer player fair? Only begun
- It gives 8 to 12 orders a minute, keeps 17 villagers with almost none idle, and has 11 spearmen and 7 archers at minute 9 (one match, Odisha, watched to minute 9). So it is not asleep.
- It is slow where a real newcomer is slow: 1410 food lay unused at minute 9 because it was at its people limit (35 of 35).
- Still to look at: does it bring its army home and train spearmen when it is told that soldiers are on the march? Does it use the bell? Does it mend?

## Next steps
1. Finish "before": 8 matches for each player on Medium; then Easy and Hard, and Medium with `ONLINE=1`, because that is what is online today.
2. Finish the check of the newcomer player, and correct it first if it is unfair.
3. One change at a time, each with 8 matches for each player. First ideas, none tried: more men kept at home (`spare` 6), a second and third tower earlier (`towers` 1 for Medium, `towerAt`), walls before minute 18 (`walls` 1080), mending with more hands, soldiers at home gather at the hall before they fight.
4. These numbers stand in `js/rivals.js`, but the owner allows only `js/ai.js`, `js/levels.js` and the tests. They can be set for open matches in `js/levels.js` and applied in `js/ai.js` after `manner(...)`; or ask the owner for `js/rivals.js`.
5. Campaign battles must stay the same: `tools/tests/single_course.mjs` before and after. Then the old tests, the table before and after here, the stamp (`python3 tools/stamp.py`), push.
