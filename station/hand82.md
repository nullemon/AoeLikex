NOT GOOD yet by hand: nothing crashed and nothing stopped a match, but the picture often runs at only 13 to 50 a second, and one cause is found (row 1). Easy and Medium are both played, 20 minutes each.

Version 82 (`d2e830e9`), Single Player, mouse only, silent Chrome 1600 x 900 on the laptop's Intel graphics, the laptop otherwise quiet. The game stood still while I thought. **"In 84"** means: looked up in the code of Version 84 (`23102db5`), not played, unless it says so.

- Easy, The Kaveri against Pandya: first town of the rival razed at 17:32, stopped at 20:17 while razing his second.
- Medium, the Ganges plain against Vatsa: first attack lost at 13:44 (3 of 31 men left), his counter-attack beaten off, second attack going well at 20:01.

| | What | Where | In 84 |
|---|---|---|---|
| 1 | **Slow picture: the game tries only once whether to keep pictures ready at the size of the screen, and keeps that verdict for the whole visit.** Same place, switched by hand on Medium: off 11 and 13 pictures a second, on 36 and 33. In the Easy match the verdict was "off" for good. On Medium the view fell to 13; after leaving and continuing (verdict now "on") it had 34, and home 102 instead of 45 to 60. Wish: try again later when it is slow. ![](hand82/north.jpg) | render.js `judge()` | not changed |
| 2 | **Black land that nobody has seen is slow too:** 40 a second, and 32 with the switch "on"; 241 when nothing is drawn. Leaving out the fog or the ground sheet changes nothing. **Cause found later, with Version 85: the foam along the banks** (`v85_speed.md`), drawn also under the black where a river lies unseen. My earlier "leaving out the water changes nothing" was misleading: I had left out only the surface, not the foam. | water.js `drawShore` | not changed, nor in 85 |
| 3 | **Long stops.** Continue from the menu: 10.6 and 11.0 seconds without a new picture (two of two). In the match 3.6, 1.7 and 0.5 seconds on Easy at 19:24, and 2.4 on Medium at 8:20, each when jumping to another place. I could not bring the stops in the match back in nine further jumps; the one on Medium came right after my own measuring. Cause unknown. "Save and leave" took 25 seconds once, 3 seconds the next time. | | not known |
| 4 | **"Only one building is left: destroy it to win", and then it is not won.** A prince founds a new town of 10 buildings (the rule of 27 December, told clearly). But "to win" was promised, the count goes from the goal, and the goal does not name the new town. | game.js `showLast`, tidings.js `goal` | not changed |
| 5 | **A formation pressed on the march stops the march.** Army sent home, then "Line": they form up where they stand, across the river. The tip says "They keep it on the march". The goal is kept only if they already march in a formation. ![](hand82/line.jpg) | orders.js:538 | not changed |
| 6 | **The stone thrower goes ahead alone** (Easy and Medium). On Medium he walked on into the town while all others fought a screen away. ![](hand82/thrower-medium.jpg) | game.js:381 | not changed |
| 7 | **The big holy banyan beside the hall.** The start says "right-click a fruit grove or a tree"; villagers sent to this tree stand idle without a word. ![](hand82/banyan.jpg) | input.js:94, flora.js:130 | not changed |
| 8 | **A begun house is forgotten** when its builder gets another order: empty for a minute and a half (Easy) and half a minute (Medium), no word. ![](hand82/house.jpg) | | not changed |
| 9 | **"Send somebody to look around: the Old Son runs to the north-west of here".** Nobody can know that this is a river. ![](hand82/oldson.jpg) | main.js | not changed |
| 10 | **The look "Chunky 16-bit" jerks:** 33 a second where the other eight have 198 to 221. | looks.js | not changed |
| 11 | **Messages are hard to read** over light roofs. ![](hand82/words.jpg) | css/game.css:89 | not changed |
| 12 | **Hint for the next age:** "First build a Barracks and one more building that trains soldiers" though the Barracks stands; it does not name Stable or Archery. | game.js:650, ui.js:533 | not changed |
| 13 | **Menu: the line about the level is cut in half** from the second match on, when the box "New to the game?" is gone. ![](hand82/menu.jpg) | css/single.css | **mended** (seen in the browser) |
| 14 | **Gather point set just beside a grove:** new villagers stand there idle. | game.js `cmdRally` | **mended** in the code |
| 15 | Gather point on a rice field: further villagers stand there idle without a word. | | not changed |
| 16 | Mango trees full of fruit give wood, only orange groves give food; the name does not say so. ![](hand82/mango.jpg) | | not changed |
| 17 | "Nothing of the kind is near", with two groves on the same screen. | | not changed |
| 18 | A rice field being built looks like a house. ![](hand82/field.jpg) | | not changed |
| 19 | The rival's hall is blue but flies a big red flag like mine. ![](hand82/flag.jpg) | | not changed |
| 20 | When an age is ordered, Demolish slides to where Gather point was (it asks before tearing down). ![](hand82/hall1.jpg) ![](hand82/hall2.jpg) | | not changed |
| 21 | "Point at the map to set where new units gather" means a right click, and does not say so. | ui.js:543 | not changed |
| 22 | Two names for one thing: button "Market", then "Click the ground for the Stone Bazaar". | | not changed |
| 23 | Pressing Army twice does not bring the view to the army. | | not changed |

**Good:** warnings on Medium come at the right time and say what to do ("Vatsa is training soldiers", "on the march to your town from the north"); the word after a lost battle; "The gold here is dug out ... The Market sells gold"; the Market itself; reasons at red building shapes; the tiles Food/Wood/Stone/Gold and Idle; all changes of age without a jerk; News; opening asks first; rain at dusk with lit windows. In line and with two elephants the same attack went far better than as a crowd.

**Not tested:** sound (silent browser), other browsers, the NVIDIA card, a match played to its end.
