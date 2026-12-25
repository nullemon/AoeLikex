# Next work for the second account, part 6: build whole legends (bigger, but step by step)

First finish `docs/next-work-5.md`. This list is for the credit that is left after it. **Push after every finished chapter**, so that nothing is lost if the credit ends, and stop whenever you like between two chapters.

Your texts, lands and picture pages are done. What is missing is the battles. You know these places best, because you made them.

**New rule from the owner, 25 December: respect in every name.** Never a bare name: "Rani Durgavati", "Peshwa Bajirao", "Maharaja Chhatrasal", "Rani" / "the Peshwa" afterwards; goal lines too. Please also correct it in the texts you have written already (docs/writing).

## What to build, in this order
1. **Rani Durgavati** (3 chapters): `bazbahadur`, `narrai`, `narrai2`
2. **Bajirao** (4 chapters): `palkhed`, `jaitpur`, `delhi`, `bhopal`

Rana Sanga is being built by us at this moment. Lachit and Marthanda Varma need boats, which do not exist yet. Please leave those three alone.

## Before you start
`git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`, then read:
- `HANDOFF.md`: "The owner's rules", "SPACE", "Real places", "Tests"
- `js/missions/hammir.js` and `tools/tests/hammir_play.mjs`: the best example of how a finished legend looks (four chapters, one idea of its own in each, a practice player)
- your own `docs/writing/durgavati.json`, `docs/places/*.md`, `js/lands/*.js`

## How a chapter is made
1. `js/missions/durgavati.js` (one file for the legend), one exported object for each chapter, built on your land in `js/lands/<id>.js`. Story, hint, goals, messages and truth are taken word for word from your json file.
2. **One idea of its own for each battle**, taken from what really happened, that the player understands in one sentence (as "hit Nusrat Khan with a stone" or "burn the ramp"). For Narrai: hold the narrow valley. For the second day: the big guns arrive, and the river behind you rises. For Palkhed: take away the water, and do not fight the guns.
3. People who have no picture yet wear one that exists (`art: 'rajput'` and so on). `docs/writing/figures-needed.md` says which. No new pictures from you.
4. New leaders: one block of lines in `js/data.js` with a comment line above it, nothing else changed there. One line for the legend in `js/campaigns.js`, placed by time. Voices: `js/cries.js` only if a leader needs an entry.
5. `tools/tests/durgavati_play.mjs`: a practice player for each chapter (the good way, the wrong ways, doing nothing).

## When a chapter is good
- The good way wins at least 3 of 4 on Standard, 2 of 3 on Hard, always on Easy. Doing nothing always loses. The wrong ways lose most times.
- It lasts 4 to 10 minutes.
- 80 soldiers are seen one by one: in the camp, in the town, before the gate. Look at your own screenshots, computer size and phone size, and be hard on yourself.
- Saved in the middle and loaded again, it goes on the same.
- `node tools/tests/campaign.mjs` and `node tools/tests/land.mjs <id>` are well, and the browser shows no error.

## Never
- Trees: no picture, mix or place is changed. Rain and the conch stay. No existing battle, no engine file (`js/game.js`, `js/map.js`, `js/ai.js`, `js/ui.js`, `js/render.js`, `js/main.js`) is touched. If the engine cannot do something, write it down in the report and find another way.
- Queen Durgavati's end: it is told in the truth text, never shown. Elephants may be wounded and driven off; oxen, cows, horses that stand free, dogs and birds are never harmed.
- Both sides are people, nobody is simply the villain. No god is shown, no cry names a god, no temple or tomb is a target.
- No Blender, no recordings, no sub-agents. Do not run `tools/stamp.py`.

## At the end of every chapter
Push. In `docs/writing/REPORT.md`: results of the test games (won of played, for each level), what is invented, what you are not happy with. Then give the owner the branch name and two or three sentences.
