# Four loose ends

## 1. The cloth layer on buttons, in the book of buildings and when choosing a place

**Done.** `clad` in `js/cloths.js` gives a building with its cloth as one picture. It is used by the pictures on the buttons (`icon` in `js/sprites.js`), the living picture in the book of buildings (`js/almanacstage.js`), the house under the pointer while one chooses a place, green or red, and rows of wall (`js/bits.js`), and the map builder (`js/mapmaker.js`). Each age has its own cloth there too. A button that was drawn before its cloth had arrived gets it as soon as it comes.

**Test.** `OTHER=<untouched copy> node tools/tests/cloths.cjs`: all well, 111 checks. Without layers 105 pictures (65 of buildings on the land, 40 of buttons, book and chosen places) are the same, point for point, as in the untouched copy. With layers the cloth hangs in all of them, and a building without a layer does not change. I looked at the pictures myself.

**Not done.** The map builder uses the same function but is not in the test. The houses of villages that belong to nobody show no cloth.
