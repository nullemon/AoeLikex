NOT GOOD yet by hand: nothing crashed and nothing stopped the match, but the picture rate falls to about 30 a second in many places, and some words lead a player wrong. **Easy is done (20 minutes); Medium is still being played.**

Version 82 (`d2e830e9`), Single Player, mouse only, silent Chrome 1600 x 900 on the laptop's integrated graphics, the laptop otherwise quiet. The game stood still while I thought. Easy: Random (The Kaveri) against Pandya; Shahi Age at 17:06, first town of the rival razed at 17:32, stopped at 20:17 while razing his second.
"In 84": looked up in the code of Version 84 (`23102db5`), not played.

| | What | Where | In 84 |
|---|---|---|---|
| 1 | **Slow picture in many places.** Pictures a second, zoom of the start (1.22): over my hall 45 and 51, one screen north 33 and 30, at the river 30 and 30, one screen south 154 and 147. Zoomed in (1.65) all four have 204 to 230. Not the water: left out of the painting, the rate stays the same (30/30, 20/19, 35/37). `draw()` itself takes 6 to 7 of the 30 ms, so most goes in the graphics. **Cause not found.** ![](hand82/river.jpg) | render.js | not changed |
| 2 | **The game stood still for 3.6, 1.7 and 0.5 seconds** at 19:24 to 19:34, when I went to the rival's new town as my army reached it. **Seen once.** Six jumps after opening the save: 96 ms at most. Cause unknown. | | not known |
| 3 | **"Only one building is left: destroy it to win", and then it is not won.** A prince founds a new town of 10 buildings (the rule of 27 December, told clearly). But "to win" was promised, the count goes from the goal, and the goal does not name the new town. | game.js showLast, tidings.js goal | not changed |
| 4 | **The big holy banyan beside the hall.** The start says "right-click a fruit grove or a tree"; villagers sent to this tree walk there and stand idle without a word. ![](hand82/banyan.jpg) | input.js:94, flora.js:130 | not changed |
| 5 | **The stone thrower walks in front.** The army keeps to the pace of its slowest (0.9 against 2.3), and the thrower, who cannot defend himself, leads and arrives alone. ![](hand82/thrower.jpg) | game.js:381 | not changed |
| 6 | **A begun house is forgotten.** Two houses ordered one after the other: the first stood begun and empty for a minute and a half, no word. ![](hand82/house.jpg) | | not changed |
| 7 | **The look "Chunky 16-bit" jerks:** 33 pictures a second at a place where the other eight have 199 to 221; in a fight, zoomed out, about 18. | looks.js | not changed |
| 8 | **Messages are hard to read** over light roofs. ![](hand82/words.jpg) | css/game.css:89 | not changed |
| 9 | **Hint for the next age:** "First build a Barracks and one more building that trains soldiers" though the Barracks stands; it does not name Stable or Archery Range. | game.js:650, ui.js:533 | not changed |
| 10 | **Mango trees full of fruit give wood,** only orange groves give food; the name does not say so. ![](hand82/mango.jpg) | | not changed |
| 11 | "Nothing of the kind is near", with two groves on the same screen. | | not changed |
| 12 | Gather point on a rice field: further villagers stand there idle without a word (by hand the right message comes). | | not changed |
| 13 | A rice field being built looks like a house. ![](hand82/field.jpg) | | not changed |
| 14 | The rival's hall is blue but flies a big red flag like mine. ![](hand82/flag.jpg) | | not changed |
| 15 | When an age is ordered, Demolish slides to where Gather point was (it asks before tearing down). ![](hand82/hall1.jpg) ![](hand82/hall2.jpg) | | not changed |
| 16 | "Point at the map to set where new units gather" means a right click, and does not say so. | ui.js:543 | not changed |
| 17 | Pressing Army twice does not bring the view to the army. | | not changed |

**Good:** the level line in the menu, reasons at red building shapes, the tiles Food/Wood/Stone/Gold, the Idle button, the Market, all three changes of age without a jerk, News with the eye, saving and opening (it asks first), "Only 6 buildings left" with the places on the small map.

**Not tested:** the game's sounds (silent browser), other browsers, the NVIDIA card.
