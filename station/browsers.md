# VERDICT SO FAR: part a) can be played from beginning to end in Chrome, Edge and Firefox at both sizes. But at 1920x1080 Firefox tears the frames of all buttons and panels, and in all three the button "Next battle" is too small for its word.

Second piece, 27 December 2026. Parts b) and c) are still being tested. Nothing was mended.

## 1. BAD, online now: Firefox tears the stone frames (`browsers.jpg`, left Chrome, right Firefox)

- **What is seen:** each button of the pause panel falls into six little boxes with the word lying across the seams. The panel has flowers in the middle of its rim and no rim on the right and below. The tiles of the soldiers, "Army", "Select", "News" and "Menu" lose their right and lower edges.
- **Where:** Firefox 162.0.2 as installed, on the plain branch at `ad2d8c0`, in a normal window with the graphics card, and also without a window.
- **When:** whenever the interface is enlarged. `fit()` in `js/main.js:166` sets `--ui` above 1 for windows from about 1575x886 on, and with large text. At 1920x1080 it is 1.25. At 1366x768 with normal text it is 1, and there the frames are whole in Firefox too (looked at).
- **Why:** `css/game.css:428` enlarges with `zoom`, and this Firefox cuts a `border-image` wrongly inside something with `zoom`. Shown twice: in the running game only the zoom of the pause panel was changed (1: whole; 1.1 and 1.25: torn), and a page with nothing but four framed boxes does the same (lowest row of the picture: 1 whole; 0.9, 1.25 and 1.5 torn).
- Not tested: other versions of Firefox.

## 2. MIDDLING, all three browsers, both sizes: "Next battle" does not fit on its board (`browsers-end.jpg`)

- After a victory the word runs over both ends of its little board; the four other buttons are twice as wide. It is the button most needed there.
- **Why:** the old rule `#btn-next { flex: 1.6 !important; }` in `css/game.css:298` beats the new width in `css/end.css:38`.
- On the same page the title "Prithviraj Chauhan is badly wounded and carried away" touches the button "Stop the voice" (all three, both sizes).

## 3. MIDDLING, Firefox only: the old music plays on under the new

`NotSupportedError: AudioParam.setValueCurveAtTime: Can't add events during a curve event`, from `stop` in `js/music.js:112`, called by `begun`, `play`.

- **When:** a piece begins while the one before is still swelling (up to 4 seconds).
- **Tested** by asking the running game for calm, 1.5 seconds later for battle, then for calm again. Firefox: the change to battle fails, the first piece is **never told to stop**, and the next "calm" begins beside it. Chrome: every old piece is told to stop, no error.
- So by the code two pieces sound at once. Nobody has heard it: all browsers were mute. The error also came by itself in both Firefox walks.

## 4. MIDDLING: a load is not delivered when somebody stands where one clicks in the court

A villager with 10 wood is chosen and sent with the right button into the court of the Royal Hall. Both halls, six places of the court, Chrome 1920x1080:

| in the court, under the pointer | delivered |
|---|---|
| nobody | 12 of 12 |
| another villager | **0 of 12**: the carrier walks there and keeps the load |

By the code (`command` in `js/input.js`): the person is taken for the target, so the rule for the court of a hall is never asked. The court is where people walk in and out, so it will happen in play. In the ten minutes of building in Chrome 2 loads out of 10 stayed undelivered; that somebody stood there then is likely but was not recorded.

## 5. SMALL, all three: a saved game opens with another view

Saved with the view at (-528, 4822), zoom 0.989; opened at (-832, 4820), zoom 1.15, though the game says "The game goes on where you left it". In "The Cousin" the king then stands at the right edge. By the code (`js/main.js`, `R.centerOn(king...)`) the view goes to the first leader in the list, here a minister. Time, people and health were right.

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
