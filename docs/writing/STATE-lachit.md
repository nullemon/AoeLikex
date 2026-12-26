# State of the battles of Lachit Borphukan and Maharaja Marthanda Varma

Written 26 December 2026, when the new campaigns were set to "Coming soon". Branch: `claude/build-lachit`. Everything is pushed; nothing lies elsewhere.

## What is built

| Battle | Mission file | Good plan on Standard (practice player) | Good plan on Hard | Slow mouse hand on Standard |
|---|---|---|---|---|
| Itakhuli | `js/missions/lachit_itakhuli.js` | 3 of 3 | 3 of 3 | won 1 of 3: lost 8:21, won 10:05, lost 7:41 |
| The Wall of Earth | `js/missions/lachit_earthwall.js` | 3 of 3 | 1 of 3 | won, 10:48, first try |
| Alaboi | `js/missions/lachit_alaboi.js` | 3 of 3 | 2 of 3 | won, 10:42 |
| Varkala | `js/missions/marthanda_varkala.js` | 3 of 3 | 2 of 3 | won twice, 8:11 and 8:10 (defeat sheets changed since, no rule) |
| Colachel | `js/missions/marthanda_colachel.js` | 3 of 3 | 2 of 3 | won, 9:40, first try |
| Kayamkulam | `js/missions/marthanda_kayamkulam.js` | 3 of 3 | 3 of 3 | won, 9:34, first try |

Doing nothing loses all six on Standard. These are small samples (mostly seeds 1 to 3, one mouse game each), so a number may move by a game or two.

"Slow mouse hand" is a script that plays through the real page with mouse and keys, one order every 2.5 seconds. It knows the plan of the battle. It is not a newcomer: people who had never seen these battles played older versions, and their report is `PLAYED-hand-chola.md` on `claude/laptop-reports`. No newcomer has played the versions as they are now.

**Not built:** Saraighat, the battle of boats. It waits for the boats. Its story, hint and texts are in `docs/writing/lachit.json`, its land in `js/lands` and `docs/places`.

Texts: `docs/writing/lachit.json`, `docs/writing/marthanda.json`. What is known, what is ours and all numbers: `docs/places/<id>.md`.

## Open points

1. **Itakhuli** is the least safe of the six for a slow hand. It won one game of three, with two guns wet by morning in each. The four dry guns broke the storm again and again; once too few men were left, once Lachit Borphukan was badly wounded. That keeps the rule "a win within three tries", but only just. If it is eased, begin with the night: the hand wets two guns in six and a half minutes, while the practice player, who wins, goes for all six before the morning.
2. **Wrong plans that win on Standard:** Alaboi "run" 3 of 3 (going home as soon as the gate opens); Kayamkulam "storm" 3 of 3; Varkala "careless" 7 of 12. The Wall of Earth: an army simply left behind the bank now holds it, which is wanted.
3. **Alaboi** says "first attack" everywhere, but the given text after the battle still says "first charge".
4. **Itakhuli:** a pot man struck by one blow of 48 or more would still fall before the rule saves him. Nobody in the battle strikes that hard today.
5. **Outside these files:** the label "Break it to get in" on every enemy gate (`js/ui.js`), also at Kollam, where the gate cannot be broken; no order "hold this place"; no place names on the small map; `assets/sprites/lachit.png` had no `?v=` mark, because `tools/stamp.py` was not run on this branch (`index.html` is not touched here).
6. **Old endings of four stories** ("Divide it well.", "Then go north.", "Think of the trenches", "Close the beach. Ask…") still stand in `docs/campaigns.md`, `docs/hindi-legends.md`, `docs/writing/drawings.json` and `docs/writing/REVIEW-new-battles.md`.

## To be recorded again

The JSON files hold the valid wording.
- Stories of Alaboi, Varkala, Colachel, Kayamkulam: the last sentences.
- Alaboi: hint and "lost".
- Saraighat: hint.
- If defeat sheets are spoken: the new lines, one for each cause, in all battles but Alaboi (messages in the JSON files).
- When last looked at, `assets/story/voice/` gave 404 for Alaboi's truth and for the stories and truths of Maharaja Marthanda Varma.

## How to go on

1. Merge the main branch into this one first: the lands are being made bigger there. The battle keeps its old coordinates; in these files no map edge or map size is written.
2. The owner changed the mouse: left button held drags the map, right button held draws the selection box. The scripts of the slow hand, `tools/tests/hand/<id>.cjs`, still use the old buttons: change `box` and the dragging in `lachit_lib.cjs` and `marthanda_lib.cjs` first. Run: `python3 -m http.server 8123` in the repository, then `SHOTS=<folder> PORT=8123 SEED=7 node tools/tests/hand/<id>.cjs` (Standard; about ten minutes a game; the last line and the last pictures tell the end). They were written in a hurry and are working tools, not clean ones. Every game so far used seed 7.
3. Run the tests: `node tools/tests/campaign.mjs`, `people.mjs`, `quiet.mjs`, `siege.mjs`, `texts.mjs`, `land.mjs <id>`; then `node tools/tests/legend.mjs <id> standard good 1 2 3` and `… standard idle 1`. The plans of the practice players are in `tools/tests/<legend>_<id>_play.mjs`.
4. Let people who have never seen the battles play them on Standard, and mend what they stumble over, before balancing anything.
5. Saraighat, when the boats sail.

## 26 December 2026: share A of the play by hand

Done. Report: `docs/writing/PLAY-A.md`; mends: `tools/jobs/mends/` (put `00_small_map.patch` in first); the slow hand: `tools/tests/hand/slow.cjs` (page) and `slow_sim.mjs` (fast copy). Open: many battles are shorter than 8 minutes and need one more stage each.

## 26 December 2026: second review (`REVIEW-new-battles-2.md`, `claude/vigilant-bell-0fwbxz`)

The branch holds the state of the game online again (merged from `claude/wizardly-curie-rkbddg`).

**Taken:** the corners of Colachel fell under the weight of their guns; both truth texts say what is invented (rice boats, marches, the open battle); De Lannoy's card (came over from the Dutch in 1741); "Its people belonged to Travancore"; what was done in Kayamkulam in May 1742, in one sentence, before the failed attack; all the messages in the two tables; Rijtel was wounded on 2 August and died soon afterwards; the note on the dress of the drilled guard; the bank of earth is called "Earth Bank". To be spoken again: `RERECORD.md`.

**Taken in another way:**
- "Invented" instead of "ours", so that no listener takes it for "our side".
- The mail boat: the Dutch blamed the fishermen for the wreck. That is what the letter shows, not that they did it.
- "Its people fled" was left out: neither the claims table of the review nor our notes show a source for it. The plundered temples of 1746 stand in the place file only, to keep the text short.
- The drilled men are "men" and not "Nairs" in the story, one message and two cards, because the book says that many were small farmers. The soldiers sent to the drill are still Nair swordsmen.

**Beyond the review:** Varkala's truth text now has the words of its checked recording (without the number forty-two, which has no source we can name). The admiral at Saraighat was "shot dead". The texts in `drawings.json` are the valid ones again (10 were old).

**Rule for people who died:** in a battle a named person is wounded and carried away; the truth text says plainly who died (Rijtel, Achyuta Variyar, the admiral at Saraighat, Lachit Borphukan) and names the doubt about Firuz Khan. Madanavati "was shot" stays: nobody knows whether she lived at all.

**Not taken:** "Keep ... alive" in the goals stays, because every battle of the game uses it; that is a decision for all of them together. Men who run after beaten riders: Colachel and Kayamkulam send the men back to their place already, the Wall of Earth holds them behind the bank; Itakhuli, Alaboi and Varkala do not. A rule for the whole game would be better than three more copies. `docs/hindi-legends.md` still has the old English and Hindi wording of these texts.
