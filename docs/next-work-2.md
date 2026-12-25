# Next work for the second account, part 2: small and light

Your 25 lands, texts, pages and recordings are in the game's branch now, and every land passed its test. Excellent work. The battles themselves (the heavy part) are built by the other account.

**This account has little credit left.** So: do the jobs in this order, one at a time, and push after each one. Stopping after any job is fine. No agents, no long searches, no test games, no recordings, no lands. Read only the files a job names.

## How to begin
On your branch `claude/vigilant-bell-0fwbxz`: `git fetch origin claude/wizardly-curie-rkbddg && git merge --no-edit FETCH_HEAD`. (`sound-work/` and `writing/` are gone on purpose.) Do not run `tools/stamp.py`.

## Job 1 (small, helps most): who has to be modelled
One new file, `docs/writing/figures-needed.md`, from what you already wrote in `docs/writing/*.json` and `docs/writing/pages/*.json`. One table for each of your 7 legends:
name | in which chapters | on foot, horse or elephant | clothing, headgear, weapon, age, in one or two sentences | source or "guessed" | which figure of the game could stand in for now (see the list `PERSON` in `js/cries.js`).
At most 8 figures for each legend, the most important first.

## Job 2 (small): short texts for the campaign menu
`docs/writing/menu.json`: for each of the 7 legends one sentence of at most 90 letters that makes people want to play, and for each of the 25 chapters one of at most 60 letters. Simple English, no dashes, true to the history. Add the Hindi for each.

## Job 3 (small): read your own Hindi once more
`docs/hindi-legends.md`, only the titles, goals and messages, not the long texts: does it sound like something a person would say, or like a word for word translation? Correct what is stiff. A soldier or a woman must speak in the right form.

## Job 4 (only if credit is left): one more legend, texts only
**Krishnadevaraya**, 4 chapters from first battle to last, as `docs/writing/krishnadevaraya.json` in the same form as your other legends. Start from the outline in `docs/campaigns.md` part 8. No land, no pages, no Hindi. If this goes well and credit is left: **Rajendra Chola** in the same way.

## Rules as before
Both sides are people, nobody is simply the villain. No war of one faith against another. No god or founder of a religion is shown, no cry names a god, no temple, mosque, church or tomb is a target. Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds are never harmed. What is not known is called not known.

## At the end
Push, and give the owner the branch name and two or three sentences about what is finished.
