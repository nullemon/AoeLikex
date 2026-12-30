# Balance of open matches (part 9, point 2): done for Medium; Easy and Hard measured, not changed

State of 28 December 2026. Measured with practice players of the computer, two kingdoms, everything dealt as the menu deals it. They are not people: the figures show what changed, not how it feels.

## The most important finding
**The measurements of part 8 were of a match nobody plays.** `levels_play.mjs` starts a match without rules, as only very old saves have it. Every match from the menu has rules: a people limit (200) and a character of the opponent, and on Medium it then takes the calm numbers in `js/rivals.js` (`CALM`, `HOW`), which replace most of `LEVELS.standard` in `js/ai.js`.
- So "the newcomer loses after 30 minutes on Medium" is true only for matches without rules.
- "The first attack comes at 400 seconds with 11 men" does not happen either: `soft.visits` stands above `firstAttack` and `wave`. In real matches the first visit comes between minute 8 and 15 with 3 to 9 men against a newcomer and 9 to 12 against a better player, depending on the character.
- The softening of part 8 (`richer`, `ramAt`, `careAt`, `steps`) was therefore fitted to the wrong match. In a real match `CALM` replaces `waveMax` and `waveLate` of `richer`; the rest still counts. Look at it again: is it needed at all?

## How to measure
`node tools/tests/balance.mjs <easy|standard|hard> <idle|newcomer|ordinary|able|good> <seed ...>` deals a match exactly as the menu does (land, kingdoms and character by chance, limit 200, middle size). `LOUD=1` a line every four minutes, `WAY=raider` a fixed character, `ONLINE=1` without the new things whose pictures are missing (not tried yet), `MINUTES=80`.
One match takes 15 to 60 seconds. Four at a time are right for four cores:

    for s in 1 2 3 4 5 6 7 8; do for k in newcomer idle ordinary able; do echo "$k $s"; done; done | xargs -P4 -L1 bash -c 'node tools/tests/balance.mjs standard $0 $1'

The line also names `new towns`: when a prince founded another town after the rival's had fallen (js/again.js). The first of them is the minute in which the rival's own town fell.

## Is the newcomer player fair? It was not quite, now it is
Watched in the matches of seeds 1 and 5. It kept 17 villagers at work, trained spearmen and mended, but it sent every man away, never came home and never rang the bell. A careful beginner does what the messages say, so `heeds` was added (tools/tests/levels_play.mjs): five spearmen stay at home, an army on the road turns back when more come than stand at home, the bell rings when villagers are struck and too few are there. The art of keeping an army together on the road, which it had from the computer for nothing, was taken away. All newcomer figures below, before and after, are of this player.

## Why the able player won in 28 minutes
1. The rival's kingdom stopped at 60 people until minute 30, while the able player had 90 to 130.
2. Once its hall had fallen for the first time (about minute 15 to 17), it gave up for good: 8 people at most and nothing mended (`tired`). That also held for the towns founded by a prince: they sat on 900 to 1,400 of every good and trained nobody.
3. A character that waited for the soldiers he loves most (thrower, elephant) trained nobody for minutes if he could not pay for them, with nine men at home.
4. It marched out while the other army was on its way in.

## What was changed (all of it in open matches with rules, never in a battle)
| where | what | why |
|---|---|---|
| js/rivals.js, `guard` (Medium) | for each of the player's people above 50: 0.9 people, 0.55 villagers, 0.4 soldiers, 0.05 towers more; 0.5 men who must stay at home before a march | the town grows with a quick player; a slow one hardly notices |
| js/rivals.js, Medium `tire` | 2700 to 2280 seconds; and against up to 80 people instead of 70 | a slow player no longer runs against a town that raises its dead for ever (one newcomer match before was still open at minute 80) |
| js/ai.js `tired` | on Medium a fallen hall is built again against a player of 75 people or more, until `tire` | rebuilding |
| js/ai.js `update` | a prince's new town is a living town | see 2 |
| js/ai.js `rally` | men at home gather at the hall when five or more come, for ten seconds, or as long as they are clearly fewer | no more one after another |
| js/ai.js `goal`, `keep`, `train` | goes up an age once the player has; saves for ages and yards only with enough men at home; does not wait for a favourite soldier with an empty town; improvements from minute 8 against a large kingdom | see 3 |
| js/ai.js `spent` | without a hall, tired, and with fewer than four soldiers for a minute and a half, it asks for peace | no hunting for the last huts |

Tried and left out, four to six matches each, no better: walls from minute 10, more villagers (`moreHands`), 0.6 instead of 0.4 soldiers, twice the towers, waiting longer at the hall. The same seed differs by five to ten minutes after any small change, so smaller gains cannot be seen with these samples.

## Before and after
`won/lost/open`, the median minute of the end, every match, and the median minute in which the rival's first town fell (only matches in which a new one was founded).

For Hard, "after" is a trial with a guard on Hard too (above 60 people: 0.9, 0.4, 0.3, 0.05, stay 0.3). It was not proven to help and was taken out again: Hard plays as before.

| level | player | before | after |
|---|---|---|---|
| Medium | idle | 0/8/0, **21** (18 23 25 24 17 24 17 18) | 0/8/0, **21** (18 23 25 24 17 24 17 18) |
| Medium | newcomer | 7/0/1, **50** (50 50 48 54 52 80 50 46), town 40 (6 matches) | 8/0/0, **54** (56 55 49 54 54 58 52 50), town 41 (6 matches) |
| Medium | ordinary | 8/0/0, **38** (33 58 36 35 45 45 39 34), town 28 (8 matches) | 8/0/0, **53** (51 62 48 52 54 51 56 54), town 32 (3 matches) |
| Medium | able | 8/0/0, **29** (28 28 30 30 28 33 25 33), town 23 (2 matches) | 8/0/0, **38** (39 30 33 43 36 37 43 45), town 28 (8 matches) |
| Medium | good | 4/0/0, **24** (23 20 27 25), town 24 (1 matches) | 4/0/0, **25** (24 25 26 26) |
| Easy | idle | 0/4/0, **32** (35 33 32 32) | unchanged |
| Easy | newcomer | 4/0/0, **43** (41 49 39 45), town 32 (4 matches) | unchanged |
| Easy | good | 4/0/0, **24** (24 26 24 22), town 18 (4 matches) | unchanged |
| Hard | idle | 0/4/0, **10** (9 10 10 15) | 0/4/0, **10** (9 10 10 15) |
| Hard | newcomer | 0/4/0, **33** (32 29 33 55) | 1/3/0, **36** (29 31 49 40), town 38 (1 matches) |
| Hard | good | 4/0/0, **27** (27 27 24 29), town 23 (2 matches) | 4/0/0, **28** (33 30 26 27), town 24 (3 matches) |

In order of the seeds 1 to 8 (1 to 4). Four matches prove little; eight show a direction.

Nothing in Easy and Hard was changed (all changes hang on `guard`, which they have not); two matches on Easy played again ended in the same second as before (newcomer 40.6, good 23.7).

## Is the softening of part 8 needed?
Without `richer`, `ramAt`, `careAt` and with the old `steps`, the newcomer on Medium, 8 matches: 7/1/0, **53** (48 52 56 60 53 72 48 52), town 41 (6 matches) (won/lost/open). With it: 8 won, median 53.6. The one lost match may be chance. It is not proven to be needed, but it does no harm and helps the slow player if anything, so it stays.

## The battles
`single_course.mjs` for 60 seconds without orders: all 69 battles the same number before and after.

## What is not reached, and what is open
- The able player needs 38 minutes instead of 29, not 50. The good one (five orders in three seconds) still wins on Medium in about 25 and on Hard in about 27. So against a very quick player Medium hardly became longer, and Hard needs work of its own.
- In several matches of the good player no prince came (`new towns -`), though the rival fell long before minute 48. js/again.js founds none when it finds no place; the reason was not looked into.
- Hard: the newcomer lost four of four.
- Not measured: more than one opponent, other limits and sizes, later ages at the start, `ONLINE=1`. With several opponents each gets a smaller share of the guard (divided by the root of their number), but no match was played.
- The endless last attack (two equal computers after an hour, stores refilled): in `final` a wave never turns back (`hopeless`, `nerve` and `enough` are all shut off) and ten new men at a time follow it, so both sides feed the fight for ever. Not changed: calling it off after some minutes without a building razed and coming again with rams would be the way, but it touches how every long match ends and needs its own measurement.

## Version 95: two new towns instead of three
Three hand plays called the three new towns the dull part of a match. Now two at most, the first with half as many men more than before, the second with twice as many (`js/again.js`). The way to the new town is looked for through the player's own gates: a player who had walled in his town never got a new town at all, and won before minute 27. After ten minutes of the last fight (minute 70 on Medium) the enemy is spent, if the player still has 30 people, so that every match ends.

| level | player | matches (minute of the end) |
|---|---|---|
| Medium | newcomer | 6 won of 6: 50 54 51 52 52 55 |
| Medium | ordinary | 4 won of 4: 58 85 53 42 |
| Medium | good | 32 and 42 for seeds 2 and 4, before 26 and 35 |
| Easy | newcomer | 4 won of 4: 46 43 36 41 |
