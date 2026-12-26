# Samrat Ashoka: Kalinga, played by hand

26 December 2026, commit 4dee542 of `claude/wizardly-curie-rkbddg`. Chromium, 1920×1080, mouse and keys only. The game was paused between my commands, so I had more time to think than a real player. This report was cut short: see the last part.

**Verdict.** The battle can be won at once on Standard and by a slow newcomer on Easy. The texts are honest and full of sorrow. Two things must be mended: the picture can freeze while the battle goes on, and the ending shouts "Victory".

| Level | How | Result | Time |
|---|---|---|---|
| Standard, 1st try | built up, 8–9 elephants, then attacked | **Won** | 6:26 |
| Standard, 2nd | attacked at once with the 25 first soldiers | Lost, Samrat Ashoka carried away | 3:21 |
| Standard, 3rd (wrong on purpose) | same, sent by the small map, looking at the camp | Lost, picture frozen most of the time | 2:43 |
| Standard, 4th (wrong on purpose) | did nothing at all | neither won nor lost; I stopped | 9:40 |
| Easy, slow newcomer | 3 more elephants, a few foot soldiers, then attacked | **Won** | 4:44 |

**Page errors:** yes, one, thousands of times. See fault 1.

## The faults, worst first

**1. The picture freezes while the battle goes on. Stops play.** I sent the army to the town with the small map and kept looking at my camp. When the men began to hit the town wall, everything on the screen stood still: picture, clock, goal numbers. A click on the small map did not move the view. The battle went on unseen. In the third game it froze for 77 seconds, then for 56 seconds; Samrat Ashoka went from 82% to 47% to 2% while I could see nothing. It also happened in both games I won (8 and 22 seconds), before I knew of it. The later freeze can be made again: send the army by the small map and stay at home.
Error: `TypeError: undefined is not iterable`, `js/sprites.js:471`, from `wallEnd` (396), `tallness` (360), `js/bits.js:101` and 208, `js/main.js:197`.
Why (read in the code, not tested by a change): a wall piece gets its `look` only when it is first drawn (`js/render.js:588`). A piece never yet on screen has none, so `tallness` uses its id number instead, and `wallEnd` finds no picture for it. The error stops the frame before the drawing, and the same blow is tried again in every frame until that wall piece is gone. My guess: it can happen in every battle with walls of this kind.
Picture: `played/ash-1-frozen.jpg` (the clock stands at 1:39).
*Idea:* in `wallEnd`, use a safe picture when `look & 15` is not 1, 2, 4 or 8; and empty the list of events even when one fails.

**2. The ending shouts "Victory". Looks wrong.** After "The hall burns. 46 men lie dead. Samrat Ashoka had his sorrow carved into rock" comes a big golden **VICTORY** banner with garlands and "37 Enemies defeated". This breaks the sorrow the story has built with care. Picture: `played/ash-2-victory.jpg`.
*Idea:* for this battle only, a plain heading such as "Kalinga is taken", without garlands, and "The dead on both sides" in place of "Enemies defeated".

**3. The battle ends the moment the hall falls. Small.** There is no quiet look at the burning town. Picture: `played/ash-3-hall-burning.jpg`. *Idea:* a few silent seconds before the page.

**4. "North and east gates" cannot be found. Confusing.** The map is turned, and only a small needle shows north. I won both times through a gate near the camp, against the advice. *Idea:* say "the gates on the far side", or flash them on the small map.

**5. Elephants alone decide it. Small.** With 8–9 elephants the hall went from 97% to nothing in about 16 seconds. No other plan was needed.

**6. Nothing presses the player. Small.** Doing nothing, I saw only two raids on the camp (3:50 and 7:11). The standing army beat both. There is no hint that waiting leads nowhere.

**7. Villagers stand idle without a word** when the grove is crowded or used up. Small.

## The tone
Good: the goal panel counts "The dead on both sides". Inside the walls comes "There are no rows of soldiers here, only streets and people." The story gives the numbers of the 13th rock edict and says they are disputed. It says that he kept his army. The drawings are quiet and fitting. Only the banner and the count of "enemies" work against it.

## Texts against the owner's rules
No breach seen. The defeat title is "Samrat Ashoka is wounded and carried away". "Kalinga has fallen" speaks of the land, not of a legend. The label under his icon says only "Ashoka".

## Could a slow newcomer win it?
On Easy yes, in 4:44, with one decision about every ten seconds. On Standard probably, if he builds elephants first; not if he attacks at once. The freeze could cost him the battle.

## What I did not do or cannot say
- Not played on Hard. I never tried the north or east gates.
- I did not check any history against books. Dates and numbers are repeated from the game.
- The fault with the walls was not tried in other battles.
- The voice and the music were not judged.

## Checked afterwards in the code: the frozen picture

The cause is in `js/sprites.js`, `wallEnd` (line 395). A wall piece gets its look (`e.look`) only when it is first drawn (`js/render.js:588`). If it is hit before that, `js/bits.js:91` uses the piece's number (`e.id`) in place of the look. The table in `wallEnd` knows only 1, 2, 4 and 8, so it often finds nothing, and `site` then fails. **Any battle with such walls can freeze this way when walls are hit that were never on the screen.** The same lines are still there in the newer version `f986ea8`; I read them there and did not play it. Seen in play: Kalinga (3 of 5 games) and Ranthambore (one error).
