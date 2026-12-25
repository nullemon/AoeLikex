# Next work for the second account, part 4: small, and you may stop after every job

Part 3 is merged. The nine texts are among the best we have: "The Hot Dish", "The Old Queen" and "The Guest Who Was a King" above all.

One job at a time, in this order, push after each. No agents, no long searches, no recordings, no lands, no test games. Do not run `tools/stamp.py`. Begin with `git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`.

## Job 1 (very small): the nine new chapters in the lists
Rudrama Devi, Rajaraja and Chandragupta: menu lines, English and Hindi, in `docs/writing/menu.json`; their names in `docs/pronunciation.md`. Same rules as before.

## Job 2 (small): who has to be modelled
Add the five newest legends (Krishnadevaraya, Rajendra, Rudrama Devi, Rajaraja, Chandragupta) to `docs/writing/figures-needed.md`, at most six figures each.

## Job 3 (small): read as a player
Take the short texts of all legends in `docs/writing/*.json` (only `goals`, `hint` and `messages`). Is there one that a player of twelve would not understand, or one that is longer than 110 letters? Correct it. Do not touch `story` and `truth`: many are already spoken.

## Job 4 (only if credit is left): one more legend, texts only
**Skandagupta** (outline in `docs/campaigns.md` part 8), `docs/writing/skandagupta.json`. Then **Yashodharman**, `docs/writing/yashodharman.json`. One legend, one push. Mark everything doubtful under `unsure`.

## Rules as before
Both sides are people, nobody is simply the villain. No war of one faith against another. No god or founder of a religion is shown, no cry names a god, no temple, mosque, church or tomb is a target. Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds are never harmed. What is not known is called not known.

## At the end
Push, and give the owner the branch name and two or three sentences about what is finished.
