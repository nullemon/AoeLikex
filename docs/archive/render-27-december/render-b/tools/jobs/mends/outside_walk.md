# Everything outside the campaigns, walked by clicks and keys (outside_walk.patch)

Walked on 33ec157 (Version 74 on the page); the patch also applies to 29ea2905 (Version 75), where campaign_screens,
saves and mapmaker pass. Version marks not stamped. Headless Chromium, computer only.

## Mended
- Build a Map, "Ready land": Kaveri, Small or Large, always failed ("This map is damaged") and the builder stayed stuck
  behind the lamp. Fields of the wide country lie half a tile off; a map keeps whole tiles. (ownmap.js)
- Only old saved games: the first screen showed neither Continue nor Load Game, so nothing was said. Load Game now hangs,
  and the list says why none opens. (startmenu.js, ui.js)
- The newest save could not be read: the older good ones were no longer offered by Continue. (save.js)
- Tab went from an open menu, the builder's sheet or the end page to the buttons behind it. (pause.js)
- Escape on the Sound, Save or How to Play page of a match resumed the battle; now one step back. Escape shuts News first.
  (input.js)
- A window made very wide in a battle showed more land than the farthest zoom allows, until the wheel was turned. (render.js)
- tools/tests/campaign_screens.cjs rewritten for the boards and the campaign map (w, m, and a browser that keeps nothing).

## Walked, and well
- Builder: every tool, undo, check, make fair, keep, save as a file, open (four wrong files are refused in plain words),
  play on Easy, Medium, Hard. No start place, no way between the halls, no gold, hall in water: each said in plain words.
- Saving: all 5 places and 12 kept ones, save over, delete, open in a match and from the first screen.
- Volumes, music piece, sound, weather, text size, look, level: kept after leaving and in a new tab.
- Keys: Enter and P pause and go on; button letters leave W A S D free. Window 1366, 1920, 1000x600, 2560x1080,
  1280x720 in a match and a battle: nothing off the screen.

## Left
- Game speed and the starting age are not remembered (size, colour, level are). Not changed: your call.
- Tab on the campaign map and the first screen was walked, the look of the focus ring there not judged.
- Sounds were not heard (headless).
