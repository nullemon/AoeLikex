# VERDICT SO FAR: on screens of 1920x1080 the frames of all buttons and panels are torn to pieces in Firefox. It can be played, but it looks broken. Chrome: part a) without a fault at 1920x1080.

First piece, 27 December 2026. Edge, the size 1366x768, parts b) and c) are still being tested. Nothing was mended.

## 1. BAD, online now: Firefox tears the stone frames (`browsers.jpg`, left Chrome, right Firefox)

- **What is seen:** each button of the pause panel falls into six little boxes with the word lying across the seams. The panel has flowers in the middle of its rim and no rim on the right and below. The tiles of the soldiers, "Army", "Select", "News" and "Menu" lose their right and lower edges.
- **Where:** Firefox 162.0.2 as installed, on the plain branch at `ad2d8c0`, in a normal window with the graphics card, and also without a window.
- **When:** whenever the interface is enlarged. `fit()` in `js/main.js:166` sets `--ui` above 1 for windows from about 1575x886 on, and with large text. At 1920x1080 it is 1.25. With `--ui` 1 (1366x768 with normal text) the frames should be whole; that is worked out from the formula and not yet looked at.
- **Why:** `css/game.css:428` enlarges with `zoom`, and this Firefox cuts a `border-image` wrongly inside something with `zoom`. Shown twice: in the running game only the zoom of the pause panel was changed (1: whole; 1.1 and 1.25: torn), and a page with nothing but four framed boxes does the same (lowest row of the picture: 1 whole; 0.9, 1.25 and 1.5 torn).
- Not tested: other versions of Firefox.

## What was pressed so far

Playwright's mouse and keys: the browser takes them as real ones, but it is not the pointer of Windows. Fresh profiles, sound off, installed browsers, other programs were running (load of the processor up to 100%).

Chrome 159.0.8154.59, 1920x1080, all steps worked: start screen, map, campaign, Begin, story skipped, Enter for pause and to go on, save, open the saved game, defeat played out, statistics, "Next battle". This run was still on `9810885` with patch 15; it is being repeated on the published branch. "Next battle" is offered only after a victory; that victory was set by a script, not fought.
