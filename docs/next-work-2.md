# Next work for the second account, part 2 (Age of India, repository nullemon/AoeLikex)

All your 25 lands, texts, pages and recordings are in the game's branch now, and every land passed its test. Excellent work. The owner's choices are noted: Khatoli by Lakheri, "LAA-sit", powder under its own roof at Colachel. Here is the next work. It still needs no strong computer: no Blender, no drawing.

## How to begin
1. Your own branch `claude/vigilant-bell-0fwbxz`. First: `git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`. (`sound-work/` and `writing/` are gone there on purpose.)
2. Read `HANDOFF.md` again (new: version marks, shelter in halls and towers, volume), `docs/campaigns.md` parts 1 and 7, `js/missions/kit.js`, and as finished examples `js/missions/shivaji_storm.js` (a siege), `js/missions/shivaji_pune.js` (night), `js/missions/uncle` in `js/missions/pulakeshin_early.js`, with their tests in `tools/tests/`.
3. Commit and push after every finished chapter. No pull request.

## Task A (most important): make the battles playable
You know these places and texts best, so build the missions yourself, one legend after the other:
1. **Hammira:** ranthambore, hinduvat, stone, lastgate
2. **Lachit:** itakhuli, earthwall, alaboi, saraighat (land and ford only; boats as scenery until we have moving boats)
3. **Durgavati:** bazbahadur, narrai, narrai2
4. **Rana Sanga:** khatoli, dholpur, gagron, bayana, khanwa
5. then Chand Bibi, Bajirao, Marthanda Varma

For every chapter:
- One file for each legend: `js/missions/<legend>.js`, the chapter exported under its id (`export const ranthambore = {...}`), with your land from `js/lands/<id>.js` and your final texts from `docs/writing/<legend>.json`.
- The town or fort as in your "To build" list, with the buildings that exist. **Only pictures that exist already.** For each hero take the nearest existing figure for now, and write in `docs/writing/figures-needed.md` how he or she really looked (clothing, weapon, horse or elephant, age, source), so that we can model them in Blender.
- New heroes go into `js/data.js` in ONE block of their own per legend, with a comment line at the beginning and the end, so that merging stays easy. The legend goes into `js/campaigns.js` as one block, hidden behind `?<legend>` in the address, in the same way as Shivaji behind `?shivaji`. It becomes public after our own test.
- The battle must be fun and clear: one idea of its own (it stands in `docs/campaigns.md`), 5 to 15 minutes, goals that can be understood at once, no reading during a fight.
- Fair on Easy, Standard and Hard. Write a small player program like `tools/tests/shivaji_play.mjs`: the good way must win on every level, doing nothing must lose, and the hard level must stay winnable. Give a table of the results.
- Saving and loading in the middle of the battle, computer and phone size, no errors in the browser.
- Lost in history (lastgate, narrai2, alaboi, khanwa): the player wins by holding out or by saving people, as your texts say, and the true story follows.

**Rules that never change:** trees keep their pictures; a tree goes only if it stands on the very spot of a new house or road. Rain and its sound are untouchable. Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds can never be harmed or eaten. No temple, mosque, church or tomb as a target. No cry names a god. No war of one faith against another. Nobody is simply the villain.

## Task B: the real places and texts of the next legends
In the same form as last time (recipe, land, place page with picture, texts, picture pages, Hindi), in this order:
**Rajendra Chola, Rajaraja Chola, Krishnadevaraya, Rudrama Devi, Narasimhavarman, Chandragupta Maurya, Skandagupta, Yashodharman, the Shield of the West, Hemu, Sambhaji, Tarabai, Hyder Ali and Tipu Sultan.**
Start from the outlines in `docs/campaigns.md` part 8. First look for mistakes in the outline, then write 3 to 5 chapters for each legend, from first battle to last.
Shivaji, Samudragupta, Prithviraj, Pratap and Pulakeshin are NOT yours: agents work on them here.

## Task C: the narrator for the picture pages of your 25 chapters
The same voice, `<id>_<page>.mp3`. **Do this last:** the owner wants every Indian name to sound right, and the names in `docs/pronunciation.md` are being checked at this moment. Merge our branch again before you begin.

## Do not touch
`css/`, `index.html`, `assets/` except recordings in `assets/voice/stories`, `js/audio.js`, `js/cries.js`, `js/render.js`, `js/weather.js`, `js/ui.js`, `js/ai.js`, `tools/blender/`. If a mission needs a new rule in `js/game.js`, solve it inside the mission file; if that is impossible, write down what you need.
Do not run `tools/stamp.py`; we do it when we take your work in.

## At the end
Bring `docs/writing/REPORT.md` up to date: what can be played, results of the test games, what is guessed, what the owner should look at. Push, and give the owner the branch name and a short list of what to look at first.
