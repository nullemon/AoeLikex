# Check before the release: balance, speed, loading and memory (2 January 2027)

Branch `claude/loi-check-balance`, begun from `claude/festive-fermat-utoqjp`.

*Still being written: matches and battles are running (lines with @@ are filled in last).*

## 1. Open matches: Easy, Medium, Hard

Played by practice players (`tools/tests/levels_play.mjs`, `army.mjs`), not by people. Newcomer: one order in three seconds. Ordinary: two in three seconds. Able: one a second. Each match was stopped at 90 minutes. Numbers are game minutes.

@@MATCHES@@

## 2. The campaign battles

@@BATTLES@@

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

@@REST@@
