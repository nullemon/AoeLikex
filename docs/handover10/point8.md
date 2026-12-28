# Point 8: five great machines in one battle

## What was measured

The sheets of the Stone Thrower (5) and the Mahashila (4) come from the branch `claude/laptop-reports`. They are complete, but there is no `NOTES.md` beside them; what is needed stands in their json files. They were used for the test only and are not in the game. The battle: three Stone Throwers and two Mahashilas, three of one side and two of the other, among fifty men on each side, all moving and shooting, 1280 by 720.

**Room.** The numbers of the list (155 and 115 MB) hold for a browser that unpacks a picture by itself. The game never does that: it keeps one byte a point, and both sides use the same sheets.

| | the browser by itself | in the game |
| --- | --- | --- |
| Stone Thrower | 155 MB | 38.9 MB |
| Mahashila | 115 MB | 28.7 MB |
| both, for any number of machines and both colours | 270 MB | 67.6 MB |
| all sheets of the match without machines | | 179 MB |
| all sheets with five machines, at most | | 247 MB |
| single frames, all men and machines together, at most | | 57 MB, as without machines (limit 56, looked at once a second) |

**Time.** "Before" is the untouched copy of the beginning.

| | before | after |
| --- | --- | --- |
| one picture, army alone, median and worst | 14 ms, 91 ms | 21 ms, 49 ms |
| one picture, five machines, median and worst | 14 ms, 57 ms | 12 ms, 52 ms |
| longest pause, army alone | 140 ms | 124 ms |
| longest pause when the first machine appears | 81 ms | 115 ms |
| longest pause when four more appear | 114 ms | 224 ms |
| longest pause in the battle | 131 ms | 129 ms |
| pictures in which the first machine was **not to be seen** (sheets 0.7 seconds on the way) | 28 | 0 |
| pictures in which the first Mahashila was not to be seen | 17 | 0 |
| unpacking five sheets with nothing else going on: longest pause, five runs before, four after | 180, 132, 139, 99, 64 ms | 60, 101, 37, 54 ms |
| one new frame of a Stone Thrower, median | 3 to 10 ms | 2 to 9 ms |

**What the numbers can tell and what not.** The browser here has no graphics card, and three other helpers used the same four cores. So the times jump by a factor of two from run to run, and the pauses of 80 to 220 ms come with the army alone too. In the battle no gain in time can be shown, and no loss either. What can be relied on: the room, the pictures in which a machine was missing, and that unpacking no longer happens on the thread that draws. How smooth it looks on a real laptop with a graphics card has to be tried there.

## What was changed

1. **Unpacking on a second thread** (`js/unfold.js`, called by `js/sheets.js`). It holds for all sheets, not only for machines. Where there is no second thread it is done as before, in small bits. `createImageBitmap` would not help: it would unpack to four bytes a point.
2. **Nobody is ever invisible.** Whoever appears before his sheets are there stands as in his portrait, in his own colour, until they have come (`meanwhile` in `js/sprites.js`). Those portraits are cut out beforehand for all who can be trained and for all who may come in the campaign. This was a true fault: it also held for soldiers who come as help in a battle.
3. **An enemy's machine that nobody sees takes no room** (`js/nearby.js`). Its sheets are fetched when it comes into sight, or when something of the player's is within 26 tiles, and let go three minutes after the last such moment.

That a machine's sheets are fetched when it is trained, and let go when nobody has one any more, was so already.

## Tests

- `node tools/tests/greatsheets.cjs` with the laptop's sheets (`SHEETS=<folder>`): all well. Without them it draws sheets of the same size itself (11 sheets, 332 MB by the browser, 83 MB in the game): all well.
- `node tools/tests/cloths.cjs` against the untouched copy: again the same 65 pictures, point for point.
- I looked at the pictures: the machine stands there at once in the player's colour, and all five are right in the battle.
- `tools/tests/memory.cjs` fails by itself, before and after alike: it presses a button that the new start screen hides. With `?plain` it runs and finds the same 8 faults in the untouched copy as here. It counts every request for a picture that is put off to the next frame as a missing man (the last picture is shown meanwhile), and its limit of 80 MB is from a time with fewer houses. I left it as it is.
- `drawings.mjs` and `bigsiege.mjs`: all well.

## Not done, not sure

- The player's own machines keep their sheets for as long as he has one, also when he does not look at them for minutes. Else they would stand still for half a second whenever the view jumps to them. It is 68 MB at most.
- For the moment until the sheets are there the machine looks in the direction of its portrait, which may not be its own.
- Boats have no such stand-in (`js/boatview.js` draws them in its own way).
- `PACE` in `js/sprites.js` names the Mahashila twice, 4.5 and later 5.5; the later one counts, the laptop says 4.5 for the new sheets. I left it: it has to be set when the new pictures go in.
