# Check before the release: code, saved games, desktop, rights, texts

2 January 2027. Branch `claude/loi-check-release`, made from `claude/festive-fermat-utoqjp` (77580e8). Nothing was published, nothing was deleted, no version number was raised.

**In short:** the game is in good shape. Six real faults were found, proved and mended; two of them could cost saved games, one a map the player had drawn. Nothing found here stops the release by itself. Still to do before it: a try on a real Windows computer, the licences of 83 recordings, and a new Windows program, because the present one is older than this state.

## 1. What is okay
- **The desktop program (tried with the Linux build, hidden screen, real window manager).** It builds. It starts in full screen, the film plays, the menu comes. A battle starts, saves and goes on after a restart. F11 and Alt+Enter change between window and full screen, and the choice is remembered. Alt+F4 in a battle asks first. Quit ends the program in 0.3 seconds. F5, F12, Ctrl+R, Ctrl+W, Ctrl+P and Ctrl+plus do nothing. A second copy closes by itself. After a hard kill ten seconds after a save, the save is there.
- **No internet.** The program tried no connection at all (watched at the system calls). A request made on purpose was blocked. The browser version asks only its own address.
- **The Windows program builds here** and is a proper Windows file, 1,402 MB. It could not be started here.
- **No file is missing.** No address in the game leads to nothing; in a played start there was no 404.
- **No secret keys** in the repository's present files.
- **Saved games in a real browser:** store full: the game says so, and "Save and leave" does not leave. A save cut in half, a save of an older version, a save with an unknown soldier: no crash, the player is told, the old save stays.
- **The new folding of the soldier pictures** (`js/unfold.js`): 15,675 random pictures were folded and opened again, no wrong point.
- **Puddles after rain, drought and rain again:** they go and come back, no error.
- **The numbers on the shop page** for legends (16), battles (69), regions (8), land sizes (3) and kinds of rival (5) are right.

## 2. What was mended
| Fault | What the player saw | Mended in |
|---|---|---|
| The same match open in two windows | The forgotten window wrote its old state over the newer save when it was closed. An hour of play was gone without a word. | `js/save.js`. A window that only stood open writes nothing. If both were played, both are kept. |
| A save that cannot be opened, and a full store | The save was taken away first and put aside after that. Without room it was lost. | `js/save.js`. Without room it stays where it was. |
| An error inside a battle | The picture stood still for ever, without a word. | `js/main.js`. Picture and menu go on, the player is told once what to do. |
| Map Builder: painting gold or trees with the large brush | The brush ran past the limit. The map was "kept", but could never be opened again. | `js/mapmaker.js`, `js/ownmap.js`. The brush stops at the limit, and a map that could not be opened is never called kept. |
| A second match without loading the page anew ("Start again", a save opened) | Hints and the warning of the watchtower stayed silent for a long time; after a defeat "A Royal Hall is lost" came while the hall stood. | `js/tidings.js`, `js/main.js` |
| List of pictures for the battles out of date | Two kinds (`javelin`, `mahashila`) were not fetched beforehand. | `js/needs.js`, written by its own tool. |
| "Right click on him!" | Everywhere else it is "Right-click". | `js/missions/samudragupta_far.js` |

New tests: `node tools/tests/two_windows.mjs` (10 faults before, none now) and `node tools/tests/second_match.mjs`. The brush was tried with a real mouse in the browser: it stops at exactly 1,200. The watchtower was proved in the browser before the change and not tried again after it. Green after the changes: `saves`, `older`, `holes_saved`, `texts`, `campaign`, `losing`, `goes_on`, `broken`, `mapmaker`. `broken` was red before my changes as well: it did not know the counter `volley`, which is counted anew in every moment and need not be saved. The test was corrected, not the game.

## 3. What is open

### Rights
- **83 recordings from Freesound** are marked CC0 in our list, but nobody has seen that on the page of the recording itself. Flute, violin, oboe and drums of the music are among them. Freesound cannot be opened from here. Numbers: `docs/sound-sources.md`. **Open each page once before the sale.**
- **The list of tools** in `docs/licences.md` is partly from memory (it says so). Before the sale, look at each once. They are not in the game.
- **Who must be named:** Electron and Chromium; their licence files lie beside the program. The sources of the heights want to be named as a courtesy; they stand in `SOURCES.txt`. Nobody else, if the list above is right.
- **The name "Legends of India"** is also an older Android game. No legal check has been made.
- **The AI statement** for Steam is written. The owner must read it and confirm it.
- The tunes were never compared with existing tunes.

### History: doubtful places (nothing changed)
1. `js/data.js`, Hammir: "the last great Chauhan". Kanhadadeva of Jalor, of the same family, fell in 1311, ten years later ([source](https://en.wikipedia.org/wiki/Kanhadadeva)). Better: "the last Chauhan to rule there".
2. `assets/story/lasthunt.json` and `js/missions/pratap_sieges.js`: the painter Nasiruddin under Maharana Pratap. His dated work is from 1605, eight years after Pratap's death ([source](https://en.wikipedia.org/wiki/Nisardin)). Possible, not proved. The text is spoken: a change needs a new recording.
3. `assets/story/forestkings.json` and `js/missions/samudragupta_far.js`: "a hundred and thirty years later". The plate with the eighteen forest kingdoms is from about 528, some 180 years later ([source](https://en.wikipedia.org/wiki/Parivrajaka_dynasty)). "Later" would be safe.
4. One general, two spellings: "Aybak" (`kasahrada.json`, `naiki.js`) and "Aibak" (`tarain2.json`, `prithviraj_last.js`).
5. One family, two forms: "Chandel" (`before_bazbahadur.json`, `durgavati.js`) and "Chandela". Both are correct.
6. `js/campaigns.js`: "Summer 1576" and "Winter 1595–1596" with capitals; all others are small.

No wrong year, place, winner or death was found.

### Files that are sent but that nobody needs (nothing deleted)
| What | Size |
|---|---|
| Stories and voices of legends that are not in the game (28 names, among them `maski`, `sondani`, `srivijaya`, `pollilur`, `saraighat`). Anyone who looks into the folder sees what is planned. (`shivaji_nr1` to `nr18` look unused too, but are needed, only `nr17` seems not to be.) | 33 MB |
| `assets/sprites/cholasailor.png`, `assets/ui/parchment.webp` | 0.5 MB |
| Four pictures `haldighati_1920_*.png` in the top folder: not in the program, but on the web page if the whole folder is put there | 17 MB |
| Films twice (`.webm` and `.mp4`): the browser needs them, the program leaves `.webm` out | 39 MB |

The whole game is 1,117 MB, of it 723 MB pictures of soldiers and houses.

### Test switches
There is no debug menu. In the browser an address can hold `?all` (every battle open), `?seed`, `?land`, `?plain`, `?look`, `?fullboard`, `?still`, `?film`, `?sound`, and `window.app` is open in the console. In the desktop program a player cannot reach them: no address line, no developer tools. They do no harm and the tests need them.

### Smaller things, described only
- A save that is damaged is called "from an older version". That is not quite true, but nothing is lost.
- Suspected from reading, not proved: after a short network fault the music may stay away until the mood changes (`js/music.js`; not in the desktop program). On an iPhone the sound may stay off after a phone call (`js/audio.js`). A map named exactly `@ents@` would break its saves (`js/save.js`).
- Only one save that could not be opened is kept aside. A second one takes its place.
- Steam Cloud and achievements do not exist. The shop page does not promise them.

## 4. The list for release day
**Must be done**
1. Join this branch, raise the version number, run `tools/stamp.py`, build the Windows program anew. The one on the laptop is version 124 and lacks the true steps and these mended faults.
2. Go through `tools/desktop/TEST-ON-WINDOWS.md` on a real Windows computer: all ten steps.
3. Open the 83 Freesound pages.
4. Have the name checked. Read and confirm the AI statement.
5. Owner: sign up, pay, bank, tax, price. The fee must be paid early: between the payment and the release there is a waiting time. Valve's page speaks of 21 days according to a web search, other guides of 30.
6. The shop page must stand as "coming soon" for at least two weeks. Page and game are both looked at by Valve.
7. Install the game through Steam on a second computer and play five minutes.

**Should be done**
1. Decide about the two history sentences 1 and 3, and the spelling of Aybak.
2. Try a computer with 8 GB and a weak graphics card. The shop page names these as the minimum, and that is a guess.
3. Take the unused stories out of the program, if the owner agrees.
4. Play a battle of an hour in the Windows program.

**Can wait**
1. Steam Cloud, achievements, a Mac version, a signature for the program.
2. Smaller pictures, a smaller download.

## 5. What I did not check
- **Windows and Mac:** the icon, loudspeakers, a real graphics card, two screens, the Steam overlay, the warning "Windows protected your PC", closing when Windows shuts down. A Mac program does not exist.
- **Firefox and Safari** are not here. I only searched the code. Needed are Safari 16.4 or newer.
- I read `save.js`, `main.js`, `desktop.js`, the desktop program and everything that changed since `claude/wizardly-curie-rkbddg`. A helper read some twenty more (bars, mouse, orders, sound, story, map builder, news, boats). `game.js`, the files of the single battles and the drawing were **not** read line by line.
- History was checked mostly from knowledge, with three pages opened. Hindi texts, recordings against the text, and a few helper texts (`howto.js`, `tidings.js`, `nexttime.js`) were not read.
- Old versions of files in the history of the repository were not searched for secrets.
- Steam's own pages could not be opened from here.
- All tests, newcomer play, balance and speed belong to the other three threads.
