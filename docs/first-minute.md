# The first minute of the game

31 December 2026. Judged like a stranger who has never heard of the game, from walks through the running game with a fresh browser (1280 x 720, nothing saved, the page served from the same computer: over the internet loading takes longer).
Pictures: `first-minute/film-against-drum.jpg` (upper six The Drum, lower six the opening film), `first-minute/match-before.jpg`, `first-minute/first-minute-now.jpg`.
Marks are 1 to 10. **Sound was measured and its order checked, not heard**: those marks are the least certain. In the test browser the film began with its sound; most players' browsers begin it silent, with the line "Click for sound. Any key to skip" (js/intro.js). That state was read in the code, not seen.

## The timeline

| Time | What one sees | Picture | Sound | Pace | A stranger thinks |
|---|---|---|---|---|---|
| 0:00 to 0:01 | dark page, then the film | 6 | 5 | 8 | nothing to dislike |
| film 0:00 to 0:03 | gate with the golden elephant opens | 8 | 6 | 8 | **leans forward** |
| film 0:03 to 0:07.5 | street, rooftops, palace | 5 | 7 | 5 | an empty model town, nobody lives here |
| film 0:07.5 to 0:11 | state elephant in the arch | 7 | 6 | 5 | pretty, but nothing happens. **First reach for the skip key** |
| film 0:11 to 0:17 | torch riders in the storm, lightning | 8 | 7 | 7 | leans forward again |
| film 0:17 to 0:21 | riders in the dust | 8 | 7 | 7 | strong |
| film 0:21 to 0:25 | war elephant from the side | 7 | 7 | 5 | a second quiet elephant |
| film 0:25 to 0:29 | the flag alone | 5 | 7 | 4 | **second reach for the skip key** |
| film 0:29 to 0:30.3 | black for 1.6 s, then the conch | 7 | 8 | 7 | a breath that works |
| film 0:30 to 0:39 | conch blower, fort of lights, name | 9 | 9 | 9 | **this stays in the head** |
| + 0 to 5 s | start screen: pavilion, river, army | 9 | 8 | 8 | wants to look longer |
| Single Player | about 30 things to press; the lesson was a small slip at the bottom left | 6 | 7 | 4 | "where do I begin?" |
| loading, about 3 s | the lamp on the old map | 8 | 8 | 7 | calm; short enough |
| match, first 18 s, before today | a fine hall, and **nobody moves at all** | 7 | 6 | **2** | "is it running?" The weakest moment of the whole minute |
| same, now | the view settles, the people go to work after 1.4 s | 8 | 6 | 6 | a living village |

**Together, before today:** picture 7, sound 7, pace 6. The film ends at its best and the match began at its worst.
**In the head remain:** the gate, the riders in the rain, the conch above the fort of lights, the pavilion. Of the match itself: nothing yet.

## Done today (small commits, no version raised)

1. **A living first picture** (`js/alive.js`): in a new open match the villagers go to work by themselves if the player gives no order (two to the fruit, one to the trees), and the view settles from 16 % nearer. Any order of the player goes first. Not in battles, First Steps or saved games. Off: `?still` in the address or `window.ALIVE = false`. **It changes play a little:** whoever hesitates loses no time.
2. **The newcomer's way in**: "Play your first steps" is now a large red button at the top of the Single Player board instead of a small one at the bottom.
3. **Film to start screen**: the start music is fetched while the film runs, as soon as the browser allows sound, so it need not be loaded when the film ends.
4. **Teal coats**: with the new walk, blue spearmen turned teal while walking (`js/sprites.js`). Mended.

**Second round, the same evening:**

5. **First Steps begins with a deed**: choose a villager, send him to the fruit, and only then look round the land.
6. **Something happens in the first 40 seconds** of an open match, never an attack and never the same as the last time: a trader's two carts pass, a rider brings word where the nearest unseen gold lies (it is true), or deer run off beside the hall (`first-minute/events.jpg`). For the eye only: the rules, saves and the computer player know nothing of it.
7. **Larger first words**: goal and first step stand larger for the first 40 seconds (computer screens only).
8. **One stroke of the great drum** when the lamp goes out, also before battles and First Steps, not in a saved game. By calculation, the drum of the trailer (`tools/sound/beginning.py`). Its loudness is calculated, **nobody has heard it yet**.
9. **The simple Single Player board is the normal one** (the owner: "Simple is good but with option to view more settings"): a large button with carved arrows, "More choices", opens every setting, "Fewer choices" closes them; the game remembers which was used last; what was chosen stays, and one line says what it is (`first-minute/board-final.jpg`). `?fullboard` shows all settings at once. The goal of a match stays open for 40 seconds, or until somebody is chosen.

`?still` switches off 1, 6, 7 and 8 together.

Not touched: the film, voices, tune, conch, symbols, faces, the look of the start screen, the lamp.

## The ten best changes

| | Change | Why | Work |
|---|---|---|---|
| 1 | People at work in the first picture | the deadest moment | **done** |
| 2 | First Steps first for newcomers | nobody should meet 30 buttons first | **done** |
| 3 | The new cut of the film (below) | 8 seconds of doubt in 39 | days of drawing, half a day of cutting |
| 4 | First Steps begins with a deed: choose a villager, send him to the fruit; "look round the land" comes third | the first order should be answered by a person, not by a moving map | **done** |
| 5 | An event in the first 40 seconds of an open match: a trader passes, a rider brings news, deer run | a question the player wants answered | **done** |
| 6 | Single Player in two steps: Begin, Easy / Medium / Hard; everything else under "More" | choice before knowledge tires | **done, with a large button to all settings** |
| 7 | One line under the lamp about the land that is coming | three seconds that could tell something | 1 hour; the lamp is approved: **left as it is** |
| 8 | Larger words at the start of a match: goal and first step stand small in two corners | the eye is on the hall and misses both | **done** |
| 9 | A single drum stroke of our own when the lamp goes out | the match has no beginning one can hear | **done**, needs an ear |
| 10 | The film's middle a little louder: seconds 8 to 21 measure about -21 dB, the ending -9 dB | the middle falls away from the ending | only together with a new cut |

## The opening film against The Drum

| Shot | Against the new drawings |
|---|---|
| Gate | holds its place: metal, reliefs, light |
| **Street and palace** | **falls behind most.** Clean model houses, no people, no wear. The new fort and town show rock, trees, weather |
| **State elephant** | **falls behind.** Skin and wall are smooth; the new commander's elephant has folds, painted brow, cloth with weight |
| Storm at the fort | holds its place, the only night action we have |
| Riders | good, but grey and without ground; the new charge has grass, sun and one rider one follows |
| **War elephant from the side** | **falls behind.** Even light, row of flat figures behind; the new scene 4 tells the same with a gesture |
| Flag | good cloth, but says nothing alone |
| Conch, fort, name | untouched and still the best |

## Proposal: a new cut, 34 seconds instead of 39

It opens with the great drum and ends on the approved ending, unchanged from the black before the conch.

| | Time | Shot | From |
|---|---|---|---|
| 1 | 0:00 to 0:03 | Dark. The skin of the one great drum, a hand, **one stroke**, the dust jumps | new, with the models of The Drum, scene 1 |
| 2 | 0:03 to 0:06 | On the stroke the gate opens; light falls through | film, as it is |
| 3 | 0:06 to 0:09 | What lies behind: not a street but the great fort in the morning, birds, smoke of the hearths | new, fort of The Drum |
| 4 | 0:09 to 0:14 | Torch riders in the storm, lightning on the second stroke | film, one second shorter |
| 5 | 0:14 to 0:17 | The commander on the elephant lowers his arm; the trunk goes up | new, as scene 4 |
| 6 | 0:17 to 0:22 | The charge beside the young rider: grass, spears, three elephants | new, as scene 5 |
| 7 | 0:22 to 0:23.7 | The torn flag against the sun, cut on its strongest wave | film, half as long |
| 8 | 0:23.7 to 0:34 | Black, conch, fort of lights, **Legends of India, A Game by Kang Way** | film, untouched |

- Three strokes of one drum hold it together: drum, storm, arm.
- Out: street, state elephant, war elephant from the side, the old riders.
- **To settle first:** The Drum may show no picture of the opening film (`next-work-30-the-drum.md`). If the film now takes scenes of The Drum, the two lose their difference. So shots 1, 3, 5 and 6 should be other moments of the same models, not the same pictures.
- The opening film and its music are locked: this cut needs the owner's yes before anything is drawn or mixed.
