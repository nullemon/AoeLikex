# Check before the release: balance, speed, loading and memory (2 January 2027)

Branch `claude/loi-check-balance`, begun from `claude/festive-fermat-utoqjp`.

## In short

- **Balance:** Easy is easy, Hard is hard. Medium was too tough in long matches, for able players too. It is now a little softer; the same 19 matches show it: none worse, 9 better.
- **Campaign:** every battle can be won, none wins itself. Some last too long, Vellore above all. Battles hardly get harder inside a campaign.
- **Speed:** the three costliest places are mended. Late in a match our own code needs a third less time for a picture. Nothing looks different.
- **Loading:** 11 MB less before a match: 39 instead of 47 seconds on a slow line (10 Mbit/s).
- **Memory:** it does not grow without end. About 2.3 GB at most, late on the largest land. The unexplained part is mostly explained.
- **Nothing found that stops the release.** Not checked: a real graphics card, phones, other browsers.

## 1. Open matches: Easy, Medium, Hard

Played by practice players (`tools/tests/levels_play.mjs`, `army.mjs`), not by people. Newcomer: one order in three seconds. Ordinary: two in three seconds. Able: one a second. Each match was stopped at 90 minutes. Numbers are game minutes.

### Who wins

Four matches each (seeds 21 to 24), before my change:

| | Newcomer | Ordinary | Able |
|---|---|---|---|
| Easy | 4 of 4 won, 37 to 42 minutes | 4 of 4, 24 to 29 | 4 of 4, 22 to 30 |
| Medium | 3 of 4 won, 50 to 68 | 3 of 4, 50 to 66; one open | 4 of 4, 29 to 73 |
| Hard | 0 of 4, lost after 27 to 56 | 1 of 4 | 4 of 4, 32 to 39 |

- **Easy is easy.** Even the newcomer always wins.
- **The step to Medium is fair** for the newcomer: he wins most matches, but needs 10 to 25 minutes more.
- **The step to Hard is large but right** for newcomer and ordinary player.
- **One thing was wrong:** the able player often needed longer on Medium than on Hard, and a fifth match (seed 25) he lost on Medium. In long matches, above all on the largest land, Medium gathered more and more people.

### Medium made a little softer

`least` 54 to 48 and `each` 0.7 to 0.5 (`steady` in `js/rivals.js`). These two numbers alone do nothing for a slow player: below about 57 people the number `small` decides. So that one was lowered too: from 40 and 0.9 a minute to 36 and 0.6.

The same matches before and after:

| Player | Seed 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|
| Newcomer, before | won 56 | **lost 57** | won 68 | won 50 | won 53 | won 51 |
| Newcomer, after | **won 50** | **won 88** | **won 50** | won 50 | won 51 | won 50 |
| Ordinary, before | won 50 | **open 90** | won 63 | won 66 | open 90 | |
| Ordinary, after | won 50 | **won 66** | won 63 | won 66 | open 90 | |
| Able, before | won 29 | won 73 | won 34 | won 52 | **lost 65** | |
| Able, after | won 29 | **won 60** | won 34 | won 52 | **won 73** | |
| Never marches, before | open 90 | | lost 66 | **lost 66** | | |
| Never marches, after | open 90 | | lost 68 | **open 90** | | |

In 19 pairs none became worse; 9 became better, 7 of them clearly (bold). Short matches are equal to the minute. Easy, Hard and the campaign do not use these numbers.

**Is Medium too hard for a slow player?** No, not for one who marches. Whoever only builds and never marches still loses about half the time, after more than an hour. That is meant so.

**The match that stays open** (ordinary, seed 25) is a fault of the practice player, not of the game: from minute 50 he has 36,000 food and three soldiers and raises no more. The rival stays quiet then. A person would end it.

**Leaving the rule out altogether** (`steady` removed) was tried in 6 of the hardest matches: 1 won, 3 lost, 2 open. That is worse than with the softer rule, so the rule stays.

## 2. The campaign battles

A table of all 69 battles on Medium was made on 1 January (`docs/balance-2027.md`). It was not played again. New here: 28 battles on Hard with a practised player, and 14 battles with a slow hand on Easy and on Medium. One seed each.

| | Battles | Won | Lost | Undecided |
|---|---|---|---|---|
| Medium, practised (table of 1 January) | 69 | 56 by minute 60, the other 13 by minute 87 | 0 | 0 |
| Medium, nobody gives an order (the same table) | 69 | 0 | 22 | 47 at minute 60 |
| Hard, practised | 28 | 24, after 43 to 86 minutes | 0 | 4 at minute 90 |
| Medium, slow hand | 14 | 14, after 43 to 89 | 0 | 0 |
| Easy, slow hand | 14 | 14, after 45 to 89 | 0 | 0 |

- **Every battle can be won** on Medium, and all 28 that were played on Hard. The other 41 were not played on Hard.
- **No battle is won by itself.** 22 are lost by itself within an hour. That is right.
- **The four undecided ones on Hard** were played on, and all four were won: Chittor after 91 minutes, Pratapgad 100, the last hunt 101, Vellore 107. They are long, not stuck.

### Does it get harder inside a campaign?

**Hardly.** On Medium the rounds of all campaigns take 40 to 60 minutes, the first as well as the last. The reason is the war after the historic battle: it measures itself against the player's own army. So a campaign gets new tasks, but not harder ones. The levels Easy, Medium and Hard do make a difference: several battles took 10 to 40 minutes longer on Hard.

This is a question of taste, not a fault. Nothing was changed.

### The ones that stand out

- **Too long:** Vellore (89 minutes, on Easy too; 107 on Hard), Purandar 1665 (78 on Easy, 82 on Medium), Chakan (82 on Medium), the last hunt (81 on Medium), Diwani (86 on Hard, only 46 on Medium). The time goes before one main house with its towers, above all where the enemy has only three, strong camps. The owner's rule asks for at least 50 to 60 minutes; these go far beyond.
- **Gagron:** every practice player lost the first battle, on every level. That is no fault: the Sultan must be taken alive, and for that the soldiers must be led away and the Maharana sent alone. The practice player does not know this. The game gives the hint after a setback.
- **Pune:** the same for practised and slow hand on Medium; on Easy and Hard it was won.
- **The last hunt:** the practised player lost 3 to 4 halls. Whoever gives no order loses after 28 minutes, earlier than anywhere else. For a last battle that is fitting.
- **Too easy:** none was found.

No clear fault was found, so no battle was changed.

## 3. Speed

Measured with `tools/tests/speed.cjs` at 1920x1080 in the real game. The test machine has no graphics card, so the processor does the painting too: about 60 % of the time. A computer with a graphics card will show more pictures a second.

Before the changes:

| Where | Pictures a second | Longest pause | With a processor 4 times slower |
|---|---|---|---|
| a new match on the largest land | 34 | 59 ms | 2.6 to 3 in all of them, |
| the town at minute 50 | 18 to 20 | 108 ms | and the game keeps only |
| a fight, 120 more soldiers in view | 14 | 128 ms | about 0.3 of its time |
| the view travels over the land | 14 | 145 ms | |

The three costliest places of our own code were:

1. **The pieces of ground**, painted anew when the view travels. For every piece the program went through thousands of plants to find the few steps at the water. Now it keeps the list of steps.
2. **The rules of the game** (who is near whom, who stands on whom). In every step the program went through about 10,000 squares of the land, most of them empty. Now it goes only through those where somebody stands: 3.4 ms a step before, 2.6 to 3.0 after.
3. **Fog and little map.** Fog: 6.0 ms before, 2.8 after. The little map makes no new lists for every square any more.

After the changes:

| Where | Before | After |
|---|---|---|
| town at minute 50, our own code in a picture | 15.1 ms | 10.2 ms |
| town at minute 50, pictures a second | 17.6 | 20.9 |
| the same, processor 4 times slower, our own code | 127 ms | 112 ms |
| fight of 400 people, our own code in a picture, two runs each | 21.1 and 39.8 ms | 15.9 and 19.9 ms |
| fight, pictures a second | 15.4 and 9.0 | 16.6 and 14.6 |
| fight, longest pause | 164 and 346 ms | 165 and 234 ms |
| 200 foot soldiers close together, a picture (three runs each, middle) | 42 ms | 37 ms |

The runs of the fight differ much from each other, because the machine was not always equally free. Read them as "somewhat better", not as an exact gain.

Nothing looks different. The state of a whole match after the change is the same as before, number for number. So are fog, little map and ground, and 5,766 pictures of figures, point for point.

**Open:** with a processor 4 times slower and without a graphics card the game cannot be played on the largest land. Most of that time is painting, not our code.

## 4. Loading

Measured with `tools/tests/loading.cjs`, 1920x1080, with a server that packs the texts.

| | Size | Free line | 50 Mbit/s | 10 Mbit/s |
|---|---|---|---|---|
| until the start screen | 7 to 8 MB | 1.4 s | 3.3 s | about 10 s |
| start screen, second visit | from the store | 0.8 s | | |
| from "Start" to an open match, before | 57 MB | 9 s | 24 s | 47 s |
| from "Start" to an open match, after | 46 MB | | | 39 s |
| from "Start" to the battle at the Hydaspes, before | 96 MB | 20 s | 50 s at 20 Mbit/s | |
| the same, after | 86 MB | | 46 s at 20 Mbit/s | |

In that battle the story was skipped. Whoever watches it waits less: loading goes on meanwhile.

**Mended:** smoke, dust and marks on the ground (effects), and cows, goats, oxen, deer and peacocks now come after the match has begun. Until an animal's moving pictures are there, its herd waits or stands still. Nothing else may be missing at the start.

**Could come later too, not done:** houses of later ages (about 5 MB) and parts of the film on the start screen. Most of what a battle loads are the riders of its heroes (prince 4.7 MB, chariot 4.4, Porus 2.3): they are needed at once. Packing the pictures in another way without loss would save only about 8 %.

## 5. Memory

All processes of the browser together, match from minute 50 to 90 on the largest land (`longmemory.cjs`, begun from a saved match):

| Minute | 50 | 55 | 60 | 65 | 70 | 75 | 80 | 85 | 90 |
|---|---|---|---|---|---|---|---|---|---|
| MB | 1496 | 1786 | 1897 | 1973 | 2184 | 2199 | 2272 | 2289 | 2142 |

**It does not grow without end.** It rises while the view sees new land and new kinds of soldiers, stays near 2,290 and falls again. Our own objects stay at 46 to 54 MB. Minutes 0 to 50 were not run again in this way.

**Battles one after the other, in the same window:** ten battles used 1,650 MB after the first and 1,459 MB after the tenth. Of the old battles at most one is still held. So there is no leak. Our own objects grew from 34 to 56 MB over the ten; that is small, and was not followed further.

**The unexplained part** is now mostly explained. It is not lost memory, it is what the browser adds to pictures:
- finished pictures of ground and figures which Chromium does not list under "canvas": up to about 380 MB;
- rounding up of the size of each picture: about 20 to 25 %;
- for each canvas about 20 KB more, and a list of everything ever painted on it: about 0.1 MB for a piece of ground, and there are up to 850 pieces.

**Mended:** ground and figures are kept as finished pictures, without that list. After three battles the game then uses 1,547 MB, before 1,710 (two runs each, the same both times). In the long match the gain is seen only at the start of the measurement (1,496 against 1,619 MB at minute 50); later it is no longer clear.

**What is largest at minute 90:** pieces of ground 287 MB (at most 400 coarse ones are kept), sheets of soldiers in the store, sound 75 MB, figures in the colours of the realms 124 MB.

## What was checked after the changes

- Well: `memory` (11 of 11), `clicks`, `names`, `tallgrass`, `herds`, `wits`, `saves`, `older` (old saved games open), `boats`, `healing`, `stuck`, `inside`, `single`, `levels`; `tools/stamp.py --check`.
- `freedom` was stopped by me after 66 of 69 battles, all well until then, because it took a whole processor.
- All other tests are left to the other threads.
- `memory` can report a fault when the computer is very busy. Alone it is well.

## Improvements, the most useful first

1. **Shorten the longest rounds** (Vellore, Purandar 1665, Chakan): one tower fewer at the last main house, or let the enemy run short of men earlier there.
2. **Let an able player finish sooner on Medium.** He still needs 60 to 73 minutes on the largest land, on Hard only 34. Medium keeps more men at home (`guard`), Hard sends them out.
3. **Let campaigns rise a little:** for example the war of the last battle 10 to 15 % stronger than that of the first.
4. **A setting for weak computers** that paints less (smaller picture, fewer plants), because there the painting costs most.
5. **Load the houses of later ages later:** about 5 MB less before a match.
6. **Keep fewer pieces of ground ready** on computers with little memory: up to about 200 MB less, but then the view may wait a moment when it jumps.

## What was not checked

- No real graphics card, no phone, no tablet, no Firefox, no Safari. Only Chromium, with the processor doing the painting.
- No people played. All players are programs; they know no story tasks and make mistakes no person makes.
- Few seeds: 4 to 6 for a level, one for a battle. A single result can be chance.
- The slow line was simulated. A real line with long delays may be slower.
- Matches with several rivals, and the campaign on Hard with a slow hand, were not played.
- Memory was measured for 40 minutes from a saved match at minute 50, not for 90 minutes in one piece.

## Tools for next time

`tools/tests/loading.cjs` (loading), `tools/tests/speed.cjs` (speed), `tools/tests/tenbattles.cjs` (ten battles in one window). How to call them is written at the top of each.
