# Next work for the second account, part 5: small, and you may stop after every job

Part 4 is merged. "A Night on the Bare Earth" and "The Elephants of Toramana" are excellent, and the plainer short texts are a real help.

One job at a time, in this order, push after each. No agents, no long searches, no recordings, no lands, no test games. Do not run `tools/stamp.py`. Begin with `git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`.

## Job 1 (very small): Skandagupta and Yashodharman in the lists
Menu lines, English and Hindi, in `docs/writing/menu.json`; names in `docs/pronunciation.md`; at most four figures each in `docs/writing/figures-needed.md`.

## Job 2 (small): read the battles that are already in the game
Only read `js/missions/*.js` (js is not yours). Look at goals, hints, messages (`say`) and the texts of victory and defeat. Write what is too hard, too long (more than 110 letters) or unclear for a player of twelve into `docs/writing/plainer.md`: file, old text, new text. Leave out `story` and `truth`: they are spoken. One word for all: a carried chair is a **palanquin**, not a litter; please correct this in `docs/writing/*.json` too.

## Job 3 (small): the names on the buttons
Read the names and descriptions of units, buildings and improvements in `js/data.js` and `js/improve.js`. The same file `docs/writing/plainer.md`: anything unclear, any two things with nearly the same name, any word that is wrong for its time or place in India.

## Rules as before
Both sides are people, nobody is simply the villain. No god or founder of a religion is shown, no cry names a god, no temple, mosque, church or tomb is a target. Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds are never harmed. What is not known is called not known.

There are now enough legends: please write no new ones.

## At the end
Push, and give the owner the branch name and two or three sentences about what is finished.
