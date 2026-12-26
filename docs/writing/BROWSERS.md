# Browsers: the game in Chromium, Firefox, WebKit and on two phones

A test for the owner. **Nothing in the game was changed.**

- Game: branch `claude/wizardly-curie-rkbddg`, commit `f17c58e`, served from port 8104. Tested on 26 and 27 December 2026 with Playwright 1.66.1 on Windows 11 (Core Ultra 9 185H, Intel Arc and NVIDIA RTX 4060 Laptop).
- Browsers: Chromium 161, Firefox 162.0.1 and WebKit 27.2 at 1920 x 1080. Phones: Chromium **pretending** to be an iPhone 17 and a Galaxy A55, upright and sideways. No real phone and no real Safari was used.
- In each: start screen, Controls, volume and the other settings, the story before Chittor, an open match, a house, a barracks, a spearman, scrolling and zooming, one minute of Chittor (the first battle of Maharana Pratap). Clicks and taps were made as a player makes them.
- **The computer was very busy** with other work during nearly all runs (about 90% of the processors). Loading times and frame times below are therefore worse than a player would see. What is listed as a fault does not depend on that, unless it says so.

## What to mend first

| | Fault | Where |
|---|---|---|
| 1 | **Firefox: "Main screen" leads to a page that never loads** | Firefox, every time |
| 2 | **`play.bat` can fail to load the game**: Python's small server refuses connections | seen in Chromium on Windows |
| 3 | An arrow that hits a wall stops the drawing for that frame, with an error | all browsers |
| 4 | Touch: "Attack-move" loses the army when one's own man or wall is under the finger | phones |
| 5 | The story page on an upright phone: letters of 10 px, buttons 19 px high | phones |
| 6 | Controls on the first screen opens with its top row cut off | 1920 x 1080, all three browsers |
| 7 | Smaller layout faults and small touch targets | phones |

### 1. Firefox: the game never loads after "Main screen"
Leave a match with Menu, Main screen (or reload the page once the game has loaded): the button stays on "Loading" for ever, without pictures and without a village.

`TypeError: can't access property "buildings", this.man is null` (`sprites.js:378`, from `ui.js:250`, `chapters.js:89`, `main.js:435`)

Firefox keeps the state of buttons over a reload. "Begin" was enabled, so it comes back enabled. `finish()` in `js/chapters.js:89` takes an enabled "Begin" to mean that the artwork is there, asks for the pictures, and the error ends `main.js` before `sprites.load()` is reached. Measured: on the first visit the button is disabled while loading, after the reload it is enabled, and the page was still stuck after 150 seconds. A new tab loads normally. Chromium and WebKit are not affected.

Possible cure: `autocomplete="off"` on `#btn-start` in `index.html`, or ask for `app.sprites.man` instead of the button.

![Firefox after Main screen](browsers/firefox-stuck-after-main-screen.jpg)

### 2. `play.bat` and `python -m http.server`
Served by `python -m http.server`, as `play.bat` and the README do it, the game failed to load in **all 5 of 5** tries: `net::ERR_CONNECTION_REFUSED` for 7 to 53 files, other ones each time. With a server that keeps its connections open it loaded 3 times of 3, straight afterwards on the same busy computer.

The game asks for about 680 files at the start. Python's server opens a new connection for each, and lets only 5 wait. On an idle computer it may well keep up; that was not tested. One refused script or picture list is enough to stop the start. The page then says "The artwork could not be loaded (Failed to fetch). Reload the page to try again.", or, when a script is missing, only "Loading".

Possible cure: a small server script with a longer queue (`request_queue_size`) and HTTP/1.1, and a second try for a file that fails.

![Refused connections](browsers/python-server-refused.jpg)

### 3. An arrow at a wall
`TypeError: undefined is not iterable` at `Sprites.site` (`sprites.js:471`), from `wallEnd` (396), `building` (386), `tallness` (360), `Bits.spot` (`bits.js:101`). Seen 7 times in one minute of Chittor (Android, sideways). It breaks off the drawing of that frame; the battle goes on.

`tallness()` uses `e.look ?? e.id`. A wall has no `look`, so its **id** is taken for the number of its picture. `wallEnd()` knows only the ends 1, 2, 4 and 8, and finds nothing for the others. Counted with the game's own rules: this is so for **166 of the 222 walls** of Chittor. It needs the picture of the wall ends to be loaded, so it does not show in every run.

### 4. Touch: attack-move
Army, Attack-move, then a tap on the land: works on open ground. If one of one's own men, a building or a wall is under the finger, that one is selected instead, the 41 chosen are let go, and nobody marches. In Chittor, full of walls and men, this happened in all four phone runs, and at 3 of 5 places tried by hand.

With the mouse it is right: `input.js:215` leaves out one's own people after Q. For touch, `up()` goes straight to `tap()`, which looks for one's own first and does not ask for `amove`.

![Attack-move lost the army](browsers/iphone-sideways-attack-move-lost-army.jpg)

### 5. The story page on phones
The whole table with the sheet is made smaller to fit, so everything on it becomes small. Upright, more than half of the screen stays black.

| | Letters | Words on the buttons | Buttons |
|---|---|---|---|
| iPhone upright | 9.9 px | 8.9 px | 85 x 19 |
| iPhone sideways | 11.2 px | 10.1 px | 96 x 21 |
| Android upright | 11.8 px | 10.6 px | 101 x 22 |
| Android sideways | above 12 px | above 12 px | 131 x 29 |
| Computer, 1920 x 1080 | 30 px | | 256 x 56 |

A finger needs about 44 px. The buttons did answer to exact taps in the test. A tap beside them goes on to the next sentence, so a near miss is not harmless.

![Story on an upright iPhone](browsers/iphone-upright-story.jpg)

### 6. Controls on the first screen
At 1920 x 1080 the sheet needs 485 px and has 438. On opening, the focus is set on "Back" (`title.js:20`), the sheet scrolls down to it, and "Look of the land" with its two arrows is cut off at the top. No scroll bar shows that there is more above. Phones have the shorter list and are not affected.

![Controls cut off](browsers/controls-sheet-cut-off.jpg)

### 7. Smaller things

**Layout**
- iPhone upright, start screen: "Samrat Chandragupta Maurya" needs three lines, and its first and last line stand over the edge of the plate. "Samrat Samudragupta" only just fits. ([picture](browsers/iphone-upright-legend-names.jpg))
- iPhone sideways: the button of the soldier in training (press to cancel) reaches 5 px below the screen. ([picture](browsers/iphone-sideways-training-cut-off.jpg))
- Sideways phones: the last building button in sight lies half under the small map. It can be reached by swiping the row.
- Firefox, start screen, seen once: no picture beside Samrat Ashoka. The cause was not found; it may only have been late.

**Touch targets under 44 px** (all of them worked with exact taps)

| Control | Size |
|---|---|
| Menu in a match | 56 x 30 upright, 70 x 30 sideways |
| Goods at the top (tap for an explanation) | 68 to 86 x 30 |
| Plus and minus for the volume, 20 of them | 33 x 33 |
| Colours | iPhone 38 x 36 upright, **26 x 34** sideways; Android 48 x 42 and 34 x 34 |
| Size of the land | height 34 to 40 |
| Easy, Standard, Hard | iPhone: height 40 upright, 32 sideways |
| Controls, Licences | height 34 and 37 |
| Groups of soldiers, soldier in training | 42 x 42 |

**Small letters:** 11.5 px under Idle, Army, Select and Home on all phones, and in the second lines of the legends on the upright iPhone.

**Words for the mouse on a phone:** "Click to cancel" and "With Shift: leave them out" are in the labels for screen readers.

## Missing files and other messages
- `favicon.ico` is the only missing file (404), in every Chromium run. The page names no icon.
- No other file was missing and no picture was broken, once the server answered.
- Firefox notes that the font "Gill Sans" is blocked (its protection against tracking). The game's own letters are used; nothing is wrong on the screen.
- Chromium on phones notes that sound may begin only after a touch. That is normal, and the sound does begin.

## What worked

| | Chromium | Firefox | WebKit | iPhone up / side | Android up / side |
|---|---|---|---|---|---|
| Start screen, settings | yes | yes | yes | yes / yes | yes / yes |
| Story page, Next, Previous, Back, Skip | yes | yes | yes, see below | yes / yes | yes / yes |
| Narration | yes | yes | **not testable** | yes / yes | yes / yes |
| House | yes | yes | yes | yes / yes | yes / yes |
| Barracks and a spearman | yes | yes | yes, second try | yes / yes | yes / yes |
| Scroll, zoom, small map | yes | yes | yes | yes / yes | yes / yes |
| Back to the main screen, Continue | yes | **no (1)** | yes | yes / yes | yes / yes |
| A minute of Chittor | yes | yes | yes, second try | attack-move (4) / same | 45 s / yes, both with (4) |

- **WebKit and sound:** Playwright's WebKit for Windows has no Web Audio at all, so the narration could not be tried. This says nothing about Safari. Without sound the story turns its pages by itself, as intended.
- **WebKit and speed:** this build draws without the graphics card and ran at about 2 frames per second, and the game's clock falls behind at that speed. In the first try the barracks was not finished in the time given; in the second, with more time, all of it worked.
- Room for the land: 77% to 88% of the height of the screen wherever it was measured.
- "Battle cries: off" in the volume sheet is the owner's choice and not a fault.

<!-- FRAMES -->
## Frame times while scrolling a large town
The town was built by the game's own computer player: 60 buildings and 30 people in Kila Age, 3001 things on the map. The view ran over it for 10 seconds at a time. One run at a time, 27 December, 00:36 to 00:48. A frame of 16.7 ms is 60 per second, 33 ms is 30.

**Chromium, 1920 x 1080, NVIDIA RTX 4060 Laptop** (two runs, all processors together at 73% to 80%, much of it other work)

| | Frames per second | Middle frame | Slowest 5% over | Slowest 1% over | The game's own work, middle |
|---|---|---|---|---|---|
| Standing still | 45, 47 | 17 ms | 38 to 50 ms | 54 to 63 ms | 13 to 14 ms |
| Scrolling, first pass | 26, 29 | 33 to 38 ms | 88 to 113 ms | 133 to 167 ms | 33 to 35 ms |
| Scrolling, second pass | 26, 28 | 38 to 42 ms | 67 to 75 ms | 129 to 150 ms | 38 to 40 ms |
| Scrolling, zoomed right out | 37, 39 | 25 ms | 38 ms | 104 to 108 ms | 21 to 22 ms |

**The others**

| | Load | Standing still | Scrolling | Middle frame, scrolling |
|---|---|---|---|---|
| Chromium as Android phone, sideways, NVIDIA | 64% to 78% | 74 per second | 53 and 71 | 8 ms |
| Chromium 1920 x 1080, Intel Arc | 60% to 75% | 4 | 3 | 296 to 300 ms |
| Firefox 1920 x 1080 | 91% | 4 | 1 | 1100 to 1200 ms |
| WebKit 1920 x 1080, no graphics card | 91% | 2 | 0.5 | 2300 ms |

What this says:
- With the NVIDIA card, scrolling a large town at 1920 x 1080 ran at **about half of 60 frames per second**. Nearly the whole frame is the game's own work in JavaScript and drawing calls, so the time goes on the processor's side, and a faster card alone would help little.
- The second pass over the same land is no quicker than the first, so it is not only the first painting of the ground that costs time.
- **The computer was never idle.** These are lower limits; on a free computer the numbers will be better, by how much is not known. The same test at 91% load gave 9 per second instead of 26 to 29.
- The rows for Intel, Firefox and WebKit are **not** fit to judge the game by. Other programs were drawing at the same time, Firefox and WebKit were measured only at 91%, and all browsers ran without a window. Playwright's Firefox may not use the graphics card for this at all; that was not checked. The Intel card and Firefox deserve a second test on a free computer, because many players have just that.
- The phone row is a small screen on a strong computer, not the speed of a phone. With the processor slowed four times on the busy computer the battle ran at about 1 frame per second, which is no fair picture of a phone either.
<!-- /FRAMES -->

## Pictures
All in `docs/writing/browsers/`: for each set-up the start screen, a match and the battle, named `<set-up>-<step>.jpg`.
