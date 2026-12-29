# Played by hand: Version 94

How: Chromium at 1280x720, mouse and keys only, one order every few seconds of the game, the game's own speed "very fast". The game stood still while I looked at a picture and thought. To find small things in a picture quickly I was helped by a list of what is visible on the screen; nothing hidden was read, and no order was given in any other way. After a mend the match was saved, the page opened again, and the match continued.

## Results

| What | Level | Tries | Result | At |
|---|---|---|---|---|
| Open match, Chola against Satiyaputra, the Kaveri | Easy | 1 | won | 40:26 |

## Open match on Easy: won at the first try

| Time | What happened |
|---|---|
| 7:20 | Nagar Age |
| 13:20 | Kila Age |
| 17:10 | "Soldiers of Satiyaputra are on the march to your town". They met my army on its way and never reached the town. |
| 22:10 | Shahi Age |
| 25:40 | My army stands before a village that is nobody's and does nothing (fault 1) |
| 27:50 | The hall of the enemy is down |
| 28:45, 32:55, 34:50 | A prince founds a new town, three times |
| 40:26 | Victory |

**Faults, the worst first**

1. **A village that is nobody's looks like the enemy's town. Mended.** After five minutes of marching through the dark I found huts of the first age with a blue and white flag. I sent 60 men there with Attack. They arrived, stood between the houses and did nothing. No name showed under the mouse. Now three soldiers who come to such a village are told once: "This village belongs to no kingdom. March on. Satiyaputra lies north-east of the Royal Hall." Under the resting mouse stands "A village house: nobody's enemy". Test `hamlet.mjs`. Picture: `played94/easy-hamlet.jpg`.
2. **The victory was promised and did not come. Mended.** "When they fall too, the match is won" was said three times, and three times a prince founded a new town. Before that came "Satiyaputra has fallen." and directly below "Satiyaputra does not give up!". Now it says "this town is beaten" as long as a new town may follow, the false "has fallen" is gone, and the goal at the left says where the new town lies. Test `prince.mjs`.
3. **Buttons cut when one or two people are in training. Mended.** "Ring bell" and "Gather point" lost their last letters, the words of the water engine ran out of their button, and a wide gap stood empty beside them. The row of those in training was pushed off the end by "Demolish". Picture: `played94/easy-cut-buttons.jpg`.
4. **New villagers stand at a grove that is used up. Mended.** The gathering point of the hall was on fruit. When it was eaten up, the new villagers stood there idle: once I found eleven idle people in the town. They now go to the next grove, or to other work near by. Test in `rally.mjs`.
5. **A rock that looks out over a roof could not be clicked. Mended.** I had built a house before the stone. Its upper edge was still to be seen, but a click there did nothing: the villagers walked there and stood. Now the visible edge is enough.
6. **The stone thrower was a speck on its button. Mended.** The view was already set for the great new picture, which is not there yet. The small machine is shown large again until then.
7. **"New people from the Royal Hall will gather here"** was also said when the flag stood on a grove, where they begin to work at once. It now says "New villagers will go to work here".

**Not mended**

- **The three new towns are the same thing three times.** They fall in one or two minutes each on Easy. What takes the time is the march. To me this was the dull part of the match: from 28:45 on nothing could go wrong any more. (`js/again.js`: on Easy the prince has 5 men, or a quarter of the player's.) One new town with twice the men would be better than three.
- **A villager who gets three building orders one after the other builds only the last.** The other two sites stand there untouched, and nothing says so. Shift makes a row, but a newcomer does not know that.
- **The goal at the left has no ground of its own.** When my army stood under it, the words lay over health bars and could hardly be read.
- **"At most 60 can go at once"** comes at every press of Army, in a large fight every few seconds, and lies over the middle of the picture.
- Without a scout the way to the enemy is a guess. "North-east" was right, but I came past his town on the wrong side and found it only by the yellow ring on the small map.

**What is good:** the town grows beautiful with each age; the evening light in the houses; the word about the march of the enemy; "Lost: 1 Stone Thrower" with the eye that leads there; the reasons why a house cannot stand here; the market explains itself.
