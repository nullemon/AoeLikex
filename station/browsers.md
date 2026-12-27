# VERDICT: the game can be played from beginning to end in Chrome, Edge and Firefox, and the faults 1 and 3 to 6 are gone in Version 74 (`33ec157`). Left: the large town scrolls at only 26 (Chrome) and 38 to 47 (Firefox) pictures a second on the Intel graphics (NVIDIA: 115 to 172), and in Firefox the screen stays black for 5 to 9 seconds after "Next battle".

27 December 2026. I mended nothing. Parts a) and b) and the faults below were seen in `ad2d8c0` in the morning; part c) was measured again on mains in `867176b` in the evening.

## Looked at again: entry 23 `firefox2`, Version 74 (`33ec157`), 27 December, 22:25 to 22:41

Firefox 162 in a window, 1920x1080, mouse and keys of the test program, on mains; Chrome 159 as a control. The browsers were **mute**: the owner asked for that, so the music was read from the game, not heard. No speed was measured. Only 1920x1080, Edge not.

| | Firefox | Chrome |
|---|---|---|
| 1) frames of the bar, the pause, the saves | whole, also with Text: large | not compared one by one |
| 1) frames of the Vidyapitha | whole, also with Text: large (`browsers-firefox2.jpg`) | not compared one by one |
| 2) a box drawn with the mouse | 3 of 3 with the corners at the pointer; Text: large 3 of 3 | 3 of 3 |
| 2) small map: middle of the view after a click | 0 to 3 points from the pointer, 5 of 5; Text: large 5 of 5 | 0 to 2 points, 5 of 5 |
| 2) hints over the buttons | 11 of 11 over their button and inside the window; Text: large 9 of 9 | 11 of 11 |
| 3) calm, 1.5 s later battle, calm, battle | each old piece told to stop, no error | the same |
| 4) "Next battle" | fits, as wide as the other four | fits |
| fault 5, load into the court, somebody stands there | 12 of 12 delivered (before: 0 of 12) | 12 of 12 |
| fault 6, a saved game opens | with the view and zoom it was saved with | the same |

The Vidyapitha was put up, the town opened and the victory set by script. Part c) was not repeated: its numbers from `867176b` on mains already contain the mends for Firefox (32825ed).

**New, MIDDLING: black after "Next battle".** After the press the screen was black for 5 to 9 seconds in Firefox (still black at 5.1, seen at 8.9) and 1.3 to 3.4 in Chrome; the map with its battles stood there after 10.6 and 4.6 seconds. Nothing shows that something is loading. Timed once in each, with other programs running, and taking the pictures slows Firefox itself, so the times are rough. In an earlier run Firefox was black after 3.5 seconds as well.

**New, SMALL, Firefox and Chrome:** with Text: large two headings on the board of the Vidyapitha are cut off: "Healing, care of animals" loses its last letter, "Numbers, stars" shows only "Numbers, s".

## 1. BAD in `ad2d8c0`, mended since: Firefox tears the stone frames (`browsers.jpg`, left Chrome, right Firefox)

- **What is seen:** each button of the pause panel falls into six little boxes with the word lying across the seams. The panel has flowers in the middle of its rim and no rim on the right and below. The tiles of the soldiers, "Army", "Select", "News" and "Menu" lose their right and lower edges.
- **Where:** Firefox 162.0.2 as installed, on the plain branch at `ad2d8c0`, in a normal window with the graphics card, and also without a window.
- **When:** whenever the interface is enlarged. `fit()` in `js/main.js:166` sets `--ui` above 1 for windows from about 1575x886 on, and with large text. At 1920x1080 it is 1.25. At 1366x768 with normal text it is 1, and there the frames are whole in Firefox too (looked at).
- **Why:** `css/game.css:428` enlarges with `zoom`, and this Firefox cuts a `border-image` wrongly inside something with `zoom`. Shown twice: in the running game only the zoom of the pause panel was changed (1: whole; 1.1 and 1.25: torn), and a page with nothing but four framed boxes does the same (lowest row of the picture: 1 whole; 0.9, 1.25 and 1.5 torn).
- Not tested: other versions of Firefox.

## 2. BAD, better than it was: a large town is slow on the Intel graphics

The slowness is known from `intel-drawing.md`. New here: Firefox took the Intel graphics by itself (the NVIDIA card stayed asleep), so whoever plays in Firefox on a laptop like this gets it. In `867176b` on mains scrolling still runs at only 26 pictures a second in Chrome and 38 to 47 in Firefox. Numbers in part c).

## 3. MENDED since, was MIDDLING, all three browsers, both sizes: "Next battle" does not fit on its board (`browsers-end.jpg`)

- After a victory the word runs over both ends of its little board; the four other buttons are twice as wide. It is the button most needed there.
- **Why:** the old rule `#btn-next { flex: 1.6 !important; }` in `css/game.css:298` beats the new width in `css/end.css:38`.
- On the same page the title "Prithviraj Chauhan is badly wounded and carried away" touches the button "Stop the voice" (all three, both sizes).

## 4. MENDED since, was MIDDLING, Firefox only: the old music plays on under the new

`NotSupportedError: AudioParam.setValueCurveAtTime: Can't add events during a curve event`, from `stop` in `js/music.js:112`, called by `begun`, `play`.

- **When:** a piece begins while the one before is still swelling (up to 4 seconds).
- **Tested** by asking the running game for calm, 1.5 seconds later for battle, then for calm again. Firefox: the change to battle fails, the first piece is **never told to stop**, and the next "calm" begins beside it. Chrome: every old piece is told to stop, no error.
- So by the code two pieces sound at once. Nobody has heard it: all browsers were mute. The error also came by itself in both Firefox walks.

## 5. MENDED since, was MIDDLING: a load is not delivered when somebody stands where one clicks in the court

A villager with 10 wood is chosen and sent with the right button into the court of the Royal Hall. Both halls, six places of the court, 1920x1080. Chrome, Edge and Firefox each gave exactly this:

| in the court, under the pointer | delivered |
|---|---|
| nobody | 12 of 12 |
| another villager | **0 of 12**: the carrier walks there and keeps the load |

By the code (`command` in `js/input.js`): the person is taken for the target, so the rule for the court of a hall is never asked. The court is where people walk in and out, so it will happen in play. In the ten minutes of building in Chrome 2 loads out of 12 stayed undelivered; that somebody stood there then is likely but was not recorded.

## 6. MENDED since, was SMALL, all three: a saved game opens with another view

Saved with the view at (-528, 4822), zoom 0.989; opened at (-832, 4820), zoom 1.15, though the game says "The game goes on where you left it". In "The Cousin" the king then stands at the right edge. By the code (`js/main.js`, `R.centerOn(king...)`) the view goes to the first leader in the list, here a minister. Time, people and health were right.

## 7. SMALL: the start screen comes later in Firefox

From loading the page to the moment the boards can be used, three times each, 1920x1080, files from this laptop, other programs running: Chrome 2.5 to 3.5 seconds, Edge 2.5 to 3.0, Firefox 3.3 to 6.5. Once Firefox was still black after about 3.5 seconds. It was measured under load, so this is only a hint.

## Part a): what was pressed

Plain branch at `ad2d8c0`, 27 December 2026, about 06:20 to 06:36. Installed browsers: Chrome 159.0.8154.59, Edge 159.0.4402.55, Firefox 162.0.2, each with a fresh profile and mute. Firefox in a window, Chrome and Edge without one. The mouse and the keys are Playwright's: the browser takes them as real ones, but it is not the pointer of Windows.

| | Firefox 1920 | Firefox 1366 | Chrome 1920 | Chrome 1366 | Edge 1920 | Edge 1366 |
|---|---|---|---|---|---|---|
| start screen, map, campaign, Begin, skip the story | yes | yes | yes | yes | yes | yes |
| from "Skip" to the battle, seconds | 6.6 | 5.9 | 4.9 | 4.3 | 4.9 | 4.3 |
| Enter halts, Enter goes on | yes | yes | yes | yes | yes | yes |
| save, open; seconds to open | 3.5 | 2.8 | 3.6 | 2.6 | 3.6 | 2.8 |
| defeat, story, statistics | yes | yes | yes | yes | yes | yes |
| "Next battle" leads to Mahoba on the map | yes | yes | yes | yes | yes | yes |
| from "Next battle" to the marks on the map, seconds | 6.4 | 6.0 | 3.6 | 2.5 | 2.4 | 2.6 |
| missing files | 0 | 0 | 0 | 0 | 0 | 0 |

- The defeat was played out: the king was sent to the gate again and again until he was carried away.
- **"Next battle" is offered only after a victory, and that victory was set by a script, not fought.**
- The times are only a rough guide: other programs were running, with the processor at up to 100%.

## Part b): building on the large land

Open match, Easy, first age, the widest land, normal speed, 1920x1080, mouse and keys only. Each match had another land, and Firefox ran slower, so the numbers do not compare the browsers.

| | Chrome | Edge | Firefox |
|---|---|---|---|
| played | 10 minutes | 10 minutes, and 4 more in a new match | 10 minutes |
| second Royal Hall built | yes | yes | yes |
| Vidyapitha built, Village Physician, Water Clock and Signal Drums finished | yes | yes (in the 4 minutes) | yes |
| at the end of the 10 minutes | 30 people, 12 houses, market | 27 people, 12 houses, market | 28 people, 12 houses, market |
| saved at the end | yes | yes | yes |
| errors, missing files | none | none | none |

- **Run again:** in the first Edge match the Vidyapitha stood behind palms and my script clicked the palms; in the first Firefox match the script sent people into the hall by mistake. Both were faults of the script.
- A click on the right end of the court of an empty-handed villager (seen under the roof of the right wing) sends them into the hall, not into the court. By the code that is meant so.
- Chrome and Edge give a hint, no fault: `court.js` reads pictures back often and could ask for `willReadFrequently`.

## Part c): pictures a second

**On mains, commit `867176b`,** 18:20 to 18:36, each browser in a window without sound, one at a time, the other sessions had paused. The screen allows 240 a second. Large town (`ctown-11.txt`): 71 buildings, 56 people of one's own. Two rounds each, given as round 1 / round 2. The zoom was the same before and after every reading.

| 1920x1080 | graphics | town, standing | town, scrolling | 60 against 60 |
|---|---|---|---|---|
| Chrome | NVIDIA | 90 / 112 | 115 / 147 | 164 / 176 |
| Chrome, `?draw=old` | NVIDIA | 114 / 125 | 142 / 159 | 171 / 171 |
| Edge | NVIDIA | 127 / 132 | 159 / 170 | 171 / 186 |
| Edge, `?draw=old` | NVIDIA | 115 / 137 | 153 / 172 | 179 / 198 |
| Chrome | Intel | 82 / 73 | **26 / 26** | 93 / 98 |
| Firefox, first run | Intel | 37 / 40 | **47 / 39** | 103 / 104 |
| Firefox, second run | Intel | 39 / 40 | **43 / 41** | 107 / 115 |
| Firefox, `?draw=old` | Intel | 36 / 40 | **41 / 38** | 115 / 109 |

| 1366x768 | graphics | town, standing | town, scrolling | 60 against 60 |
|---|---|---|---|---|
| Chrome | NVIDIA | 129 / 179 | 172 / 184 | 198 / 205 |
| Edge | NVIDIA | 150 / 207 | 180 / 200 | 196 / 202 |
| Firefox | Intel | 61 / 60 | 34 / 34 | 80 / 81 |

- **The rows of the two graphics cards must not be compared as browsers.**
- **`?draw=old` or not:** no clear difference in Edge and Firefox. In Chrome the plain rows are lower in the town, but they were the very first of the evening and the two rounds of one row differ by as much. One run each does not settle it.
- Slowest 5% of the pictures while scrolling at 1920x1080: Chrome and Edge on NVIDIA 9 to 17 ms and more, Firefox 42 to 50, Chrome on Intel 62 to 75.
- **By the way:** on the start screen Firefox gave only 19 to 21 pictures a second in all four runs, Chrome on Intel 94, Chrome and Edge on NVIDIA 154 to 192. Read once per run, for 2 seconds, about 8 seconds after loading.
- Chrome and Edge were told by a switch which card to take. Which one they take by themselves was not looked at.
- The view was moved by the script on a fixed path, not by the mouse. The armies were set up by a script.
- Not measured: Firefox on the NVIDIA card, Edge on Intel, Chrome on Intel with `?draw=old`.

### The morning's numbers: on battery, `ad2d8c0`

The laptop had lost mains power at 07:28:30, which I learned only afterwards. Commit and power both changed, so the gain cannot be put down to one of them. Scrolling the town at 1920x1080 then: Chrome 69 / 67 and Edge 59 / 59 on NVIDIA; Firefox 13 / 13 and 20 / 18, Chrome 9 / 9 on Intel. 60 against 60: 122 / 124, 121 / 120, 74 / 112 and 106 / 106, 89 / 86.

## Memory after 10 minutes

All processes of the browser together, own memory (private), in GB of 1024 MB:

| | after 1.5 minutes | after about 10 minutes |
|---|---|---|
| Chrome | 2.3 | 2.5 |
| Edge | 2.2 | 2.5 |
| Firefox | 3.1 | 3.4 |

It grows by 0.1 to 0.4 GB while the town is built. The memory of the scripts alone: Chrome 188 MB after 2 minutes and 198 after 10, Edge 195 and 210; Firefox gives no such number. Firefox ran in a window, the other two without one, so its number holds a little more than the game.
