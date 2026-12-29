# Handover: played by hand (Version 94)

Everything is in `docs/writing/PLAY-V94.md`, with nine small pictures in `docs/writing/played94/`. Played in the real browser at 1280x720, with mouse and keys only, orders only through the page, time at "very fast".

## What was played, and how it ended

| What | Level | Tries | Result |
|---|---|---|---|
| Open match | Easy | 1 | won at 40:26 |
| Open match | Medium | 1 | won at 35:39 |
| Dholpur (Maharana Sanga) | Medium | 1 | won at 53:03, after the first battle was lost |
| Gagron (Maharana Sanga) | Medium | 1 | won at 48:59 |
| Bayana (Maharana Sanga) | Medium | 1 | won at 49:56, after the hall had fallen |
| The Cousin, Gudapura (Prithviraj Chauhan) | Medium | 1 | won at 51:47 |
| The Last Gate, Ranthambore (Hammir Dev Chauhan) | Medium | 1 | won at 69:49 |
| The Road from Surat, Dindori (Shivaji Maharaj) | Medium | 1 | won at 48:50 |

All were played to the end. Nothing was lost, so there was no second try.

## Mended, each with a test

| What | Where | Test |
|---|---|---|
| Buttons of the Royal Hall cut off while villagers are in training, and the other faults of the open matches (see the report) | `js/ui.js`, `js/input.js` and others | `played94.cjs` |
| Names on the small map lay under the yellow frame | `js/render.js` | seen in the browser only |
| The box forbade to hurt a king and asked for it in the same list (Gagron) | `js/missions/foecamp.js`, `sanga.js` | `spares.mjs` |
| "At most 60 can go at once" every few seconds; now once a minute at most | `js/input.js`, `js/main.js` | `toldmost.mjs` |
| Without a hall, the Home button went to a house far away | `js/main.js` | `played94.cjs` |
| Nobody said that villagers can mend a burning hall | `js/tidings.js` | `mendhall.mjs` |
| "Fight beside him to win his trust": beside whom? | `js/missions/prithviraj_early.js` | words only |
| The question about the gathering point betrayed an enemy nobody had seen | `js/input.js` | `played94.cjs` |
| The tent of the enemy was "Royal Hall" under the mouse and "Royal Tent" in the panel | `js/tidings.js` | `played94.cjs` |
| The short road from Hindaun could be the first at Bayana; now it comes later | `js/missions/sanga.js` | `afield.mjs` |
| Camps of the war stood right beside the old hall of a fort that was just won (Kanchi, Mahoba, Gudapura, Bayana, Vellore, Bhopal, Delhi) | `js/missions/foecamp.js`, `goon.js` | `afield.mjs` |

## Not mended

- The four questions for the owner at the end of the report.
- The enemy of the open match founds a new town three times after his fall, and says that he "asks for peace" when he does not (`js/ai.js`, `js/rivals.js`: not touched).
- "Royal Hall" is hidden in the second row, behind "Royal". Names under eleven pictures are too small. The list of aims is long.
- On the drawn map of Maharana Sanga, "Chittor" is cut off at the left edge of the paper (part of the drawing: not touched).

## Not played

- Hard. The phone. Other battles than these six. Nobody who does nothing was tried here (other tests do that).
- I know the game better than a newcomer after so many hours. A real newcomer will be slower, and will miss more of the lines.
