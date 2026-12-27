# VERDICT: the game can be played from beginning to end in Chrome, Edge and Firefox. Two things are bad: at 1920x1080 Firefox tears the frames of all buttons and panels, and on the Intel graphics a large town runs at only 8 to 20 pictures a second. On the NVIDIA card Chrome and Edge are smooth (59 to 77). All these numbers were measured ON BATTERY; on mains they may be higher.

Complete, 27 December 2026. Nothing was mended.

## 1. BAD, online now: Firefox tears the stone frames (`browsers.jpg`, left Chrome, right Firefox)

- **What is seen:** each button of the pause panel falls into six little boxes with the word lying across the seams. The panel has flowers in the middle of its rim and no rim on the right and below. The tiles of the soldiers, "Army", "Select", "News" and "Menu" lose their right and lower edges.
- **Where:** Firefox 162.0.2 as installed, on the plain branch at `ad2d8c0`, in a normal window with the graphics card, and also without a window.
- **When:** whenever the interface is enlarged. `fit()` in `js/main.js:166` sets `--ui` above 1 for windows from about 1575x886 on, and with large text. At 1920x1080 it is 1.25. At 1366x768 with normal text it is 1, and there the frames are whole in Firefox too (looked at).
- **Why:** `css/game.css:428` enlarges with `zoom`, and this Firefox cuts a `border-image` wrongly inside something with `zoom`. Shown twice: in the running game only the zoom of the pause panel was changed (1: whole; 1.1 and 1.25: torn), and a page with nothing but four framed boxes does the same (lowest row of the picture: 1 whole; 0.9, 1.25 and 1.5 torn).
- Not tested: other versions of Firefox.

## 2. BAD, not new: a large town is slow on the Intel graphics

The slowness is known from `intel-drawing.md`, which names the smoothing of the pictures as the cause in Chrome. New here: Firefox took the Intel graphics by itself (the NVIDIA card stayed asleep), so whoever plays in Firefox on a laptop like this gets it. Numbers in part c), measured on battery.

## 3. MIDDLING, all three browsers, both sizes: "Next battle" does not fit on its board (`browsers-end.jpg`)

- After a victory the word runs over both ends of its little board; the four other buttons are twice as wide. It is the button most needed there.
- **Why:** the old rule `#btn-next { flex: 1.6 !important; }` in `css/game.css:298` beats the new width in `css/end.css:38`.
- On the same page the title "Prithviraj Chauhan is badly wounded and carried away" touches the button "Stop the voice" (all three, both sizes).

## 4. MIDDLING, Firefox only: the old music plays on under the new

`NotSupportedError: AudioParam.setValueCurveAtTime: Can't add events during a curve event`, from `stop` in `js/music.js:112`, called by `begun`, `play`.

- **When:** a piece begins while the one before is still swelling (up to 4 seconds).
- **Tested** by asking the running game for calm, 1.5 seconds later for battle, then for calm again. Firefox: the change to battle fails, the first piece is **never told to stop**, and the next "calm" begins beside it. Chrome: every old piece is told to stop, no error.
- So by the code two pieces sound at once. Nobody has heard it: all browsers were mute. The error also came by itself in both Firefox walks.

## 5. MIDDLING: a load is not delivered when somebody stands where one clicks in the court

A villager with 10 wood is chosen and sent with the right button into the court of the Royal Hall. Both halls, six places of the court, 1920x1080. Chrome, Edge and Firefox each gave exactly this:

| in the court, under the pointer | delivered |
|---|---|
| nobody | 12 of 12 |
| another villager | **0 of 12**: the carrier walks there and keeps the load |

By the code (`command` in `js/input.js`): the person is taken for the target, so the rule for the court of a hall is never asked. The court is where people walk in and out, so it will happen in play. In the ten minutes of building in Chrome 2 loads out of 12 stayed undelivered; that somebody stood there then is likely but was not recorded.

## 6. SMALL, all three: a saved game opens with another view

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

**Measured on battery.** The laptop lost mains power at 07:28:30 (Windows log, Kernel-Power 105) and I noticed it only afterwards. Processor and graphics may run slower on battery, so take the numbers as a lower limit until they are measured again on mains. The rows were all taken on battery, but how evenly it slows the two graphics cards is not known.

Saved matches on the large land, normal speed, all three browsers in a window, one at a time, 07:47 to 07:59. The other sessions on the laptop had paused, the processor stood at 15 to 28% before the start. The screen allows 240 a second. Town: 71 buildings, 56 people of one's own. Two rounds each, given as round 1 / round 2 (the second Firefox run at 1920 is given as well).

| 1920x1080 | graphics | town, standing | town, scrolling | 60 against 60 |
|---|---|---|---|---|
| Chrome | NVIDIA | 77 / 75 | 69 / 67 | 122 / 124 |
| Edge | NVIDIA | 67 / 73 | 59 / 59 | 121 / 120 |
| Firefox, first run | Intel | 22 / 19 | **13 / 13** | 74 / 112 |
| Firefox, second run | Intel | 21 / 22 | **20 / 18** | 106 / 106 |
| Chrome, for comparison | Intel | 10 / 8 | **9 / 9** | 89 / 86 |

| 1366x768 | graphics | town, standing | town, scrolling | 60 against 60 |
|---|---|---|---|---|
| Chrome | NVIDIA | 94 / 92 | 87 / 93 | 150 / 153 |
| Edge | NVIDIA | 99 / 92 | 77 / 84 | 149 / 149 |
| Firefox | Intel | 27 / 30 | 23 / 23 | 131 / 125 |

- **The rows of the two cards must not be compared as browsers.** On the same Intel graphics Firefox is faster than Chrome in the town.
- Slowest 5% of the pictures while scrolling at 1920x1080: Chrome 21 ms and more, Edge 25, Firefox 88 to 117, Chrome on Intel 171 to 183.
- Chrome and Edge were told by a switch which card to take. Which one a browser takes by itself when a player opens the game was seen only for Firefox.
- The view was moved by the script on a fixed path, not by the mouse. The armies were set up by a script; in the picture the battle is in full view. 56 to 61 soldiers a side were alive in all readings.
- Not measured: Firefox on the NVIDIA card, Edge on the Intel graphics.

## Memory after 10 minutes

All processes of the browser together, own memory (private), in GB of 1024 MB:

| | after 1.5 minutes | after about 10 minutes |
|---|---|---|
| Chrome | 2.3 | 2.5 |
| Edge | 2.2 | 2.5 |
| Firefox | 3.1 | 3.4 |

It grows by 0.1 to 0.4 GB while the town is built. The memory of the scripts alone: Chrome 188 MB after 2 minutes and 198 after 10, Edge 195 and 210; Firefox gives no such number. Firefox ran in a window, the other two without one, so its number holds a little more than the game.
