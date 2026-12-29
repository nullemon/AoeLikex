# Four loose ends

## 1. The cloth layer on buttons, in the book of buildings and when choosing a place

**Done.** `clad` in `js/cloths.js` gives a building with its cloth as one picture. It is used by the pictures on the buttons (`icon` in `js/sprites.js`), the living picture in the book of buildings (`js/almanacstage.js`), the house under the pointer while one chooses a place, green or red, and rows of wall (`js/bits.js`), and the map builder (`js/mapmaker.js`). Each age has its own cloth there too. A button that was drawn before its cloth had arrived gets it as soon as it comes.

**Test.** `OTHER=<untouched copy> node tools/tests/cloths.cjs`: all well, 111 checks. Without layers 105 pictures (65 of buildings on the land, 40 of buttons, book and chosen places) are the same, point for point, as in the untouched copy. With layers the cloth hangs in all of them, and a building without a layer does not change. I looked at the pictures myself.

**Not done.** The map builder uses the same function but is not in the test. The houses of villages that belong to nobody show no cloth.

## 2. The test of memory

**Done.** `tools/tests/memory.cjs` runs again: all well, 11 checks, on the computer and with `PHONE=1` (a phone with 4 GB). It uses the new start screen; only its first check opens the older village screen (`?plain`).

| Old fault | Who was wrong | What was done |
|---|---|---|
| First screen: people missing | **The game**, on the older village screen (`?plain`) | `js/title.js` drew before the pictures of the people were there. It now waits for them, as a match does. |
| Open match, trained, back after a while, saved match, King Porus's battle, First Tarain: people missing (six faults) | The test | It counted every time the game had no new frame. The game now leaves a man his last picture for a moment when time is short, or lends him a stand-in. The test now counts only a man with no picture at all. A stand-in is a fault too. It also gave a recruit 3 seconds of training, which no recruit has; now he has enough time for his pictures to come. |
| Small in memory: more than 80 MB | The test | The limit was older than the rule that houses and animals stay in memory on purpose (`js/sprites.js`). Now each group has its own limit: houses 40, building sites 25, animals 75, people 25, others 4, all sheets together 140, frames 60 MB. Measured: 28, 18, 62, 16, 1, together 126. |

Proof: with the old `js/title.js` the new test finds the missing people of the village (12 times no picture); with the new one, none.

## 3. Sentences of the book of buildings without a second source

**Done, but for two.** For 14 of 16 a second source was found and opened; they stand in `docs/writing/ALMANAC.md`. Two sentences were wrong and are corrected there and in `js/history.js`: the war boat (six other boats, seven with his own) and the toradar (it has its name from the tora, the cord that fired the gun). `khandait` and `tower` stay marked: no second source could be opened. `tools/tests/almanac.mjs`: all well.

## 4. Wishes for the narrator, and the credits

**Done.** All spoken stories and truths were read, and the list is `docs/writing/NARRATOR-WISHES.md`, most important first. No spoken line was changed. The worst one the player hears today: the "young nephew" at Kanchi, for whom there is no source. Seven stories of legends that are still "Coming soon" say "You are Emperor Rajaraja Chola" and the like; mend them before those legends open. Four of their dates are broken ("from thirteen to the fifteenth of September").

The credits are a film with only the words "A game by Juke". I looked at its pictures: no mistake, nothing changed.

**For somebody else.** The game calls the general at Haldighati "Raja Man Singh of Amber" (`js/data.js`). He became Raja only in 1589; in 1576 he was Kunwar Man Singh ([Man Singh I](https://en.wikipedia.org/wiki/Man_Singh_I)). I left it, because the name stands in many places and is a matter of respect.
