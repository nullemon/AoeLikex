# For sessions that build battles on their own computer

Read first: `HANDOFF.md` ("The owner's rules", "Campaigns", "Real places", "SPACE", "Tests"), `docs/campaigns.md` (1 Rules, 2 How sure we are, and your legend), the texts of your legend in `docs/writing/<legend>.json`, and two finished battles as examples: `js/missions/shivaji_umrani.js` with `docs/places/umrani.md` and `tools/geo/places/umrani.json`, and `js/missions/krishnadevaraya.js` with `docs/places/diwani.md`.

## What a finished battle is
1. **The real place.** Land measured with `tools/geo/land.py` from a recipe in `tools/geo/places/<id>.json` (many recipes and lands of unbuilt battles exist already: look in `tools/geo/places` and `js/lands`). `docs/places/<id>.md` says what is measured, what is known and what is ours, with sources. Maps are large, towns properly sized and not crowded.
2. **An idea of play of its own.** Not "beat all enemies" again. One or two clear tasks, understood within the first minute; 8 to 11 minutes at normal speed; 60 to 80 soldiers for the player at most.
3. **Texts.** Story, hint, goals, won, lost, truth word for word from the JSON. The owner's rule of 26 December: the player is NEVER the person. No "You are Lachit Borphukan", no "your father". Stories are told about the person, in the past, with the full title. The player leads the men: short commands and "your men" are fine. A writer is changing the JSONs right now; until then use the present story and take the new one when the main session tells you. Write your own messages in this way from the start and add them to the JSON under `messages`.
4. **Units.** Named figures and machines get their own unit entry in `js/data.js` with an `art` stand-in that exists; list for the figure artist who they are, on foot or mounted, dress as far as known.
5. **Practice players** in `tools/tests/<legend>_play.mjs`: the good plan wins about 5 of 6 on Standard, 3 to 4 of 6 on Hard, nearly always on Easy; doing nothing loses; the obvious wrong plan loses most times. Report the real numbers, also the bad ones.
5a. **The opening.** A battle starts with a village, not with a big army (`docs/campaign-start.md`): give it `village: { ... }` and wrap its practice player with `withVillage` (`tools/tests/village_play.mjs`). Only a flight, a raid or a rearguard goes without; there the men must not stand on the winning spot at the start. Doing nothing never wins: `node tools/tests/village.mjs <id> all idle 1 2`.
6. **Tests:** `node tools/tests/campaign.mjs`, `land.mjs <id>`, `siege.mjs`, `quiet.mjs` without a fault; in the browser at 1920x1080 no page errors. Look at your own screenshots with a hard eye: heaps of men, empty land, things that hang in the air, words that do not fit.

## Rules that are never broken
- No temple, mosque, church or monastery is ever a target or damaged. No gods, no sacred signs, no cry that names a god. No beheading, no burning of women, no harm to unarmed people.
- Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds are never harmed or selected. Pipal, banyan and khejri are never cut down.
- Nobody is simply the villain. Full respectful titles for all.
- Every picture is modelled in Blender. No code-drawn things: where a thing is missing, use the nearest existing picture and tell us what is needed.
- No words on the screen as speech. Our own names and art only. No model names or private data in commits; no user or project details in requests to outside sites; a site that refuses is not asked in another way.
- History: Wikipedia first, then others; what is ours is said openly in `truth` and in the place file.

## How to work
- Work and push ONLY on your own branch, small commits, one per finished battle (plus one when a battle can first be played). Never touch `index.html`, `assets/`, `js/startview.js`, `css/`, other legends' missions. Never open a pull request, never force-push. The main session merges, records, draws and publishes.
- In shared files (`js/data.js`, `js/campaigns.js`, `js/missions/kit.js`, `tools/tests/*`) add lines, do not reorder. Rules of the game (`js/game.js`, `js/render.js`) stay as they are; if you need a change, make it as small as possible and name it in your report.
- When a battle is finished: push, then send the main session (your parent) a short message with `send_message`: battle ids, branch and commit, numbers of the practice players, figures needed, what is guessed, what is not tested. Then go on with the next one.

## The player always reaches the goal (owner, 26 December 2026)
"Say we are fighting a battle and we are still gonna lose… in the game, while we are fighting, we will still win. We will achieve our goal. But afterward, in the story, when they tell this is what actually happened, we can reveal that, because nobody likes losing."
So: in a battle that history lost, the game gives the player a goal that CAN be reached and that is true to the day (hold until dark, bring the army off, save the guns, cover the retreat, break one wing, get the ruler away) and reaching it is a WIN on screen. The "what really happened" text afterwards tells plainly that the battle or the war was lost. No battle may have "you lose whatever you do" as its best ending, and no won-screen may claim a victory that history did not have: it names the goal reached.

## The battle is a game; the truth comes afterwards (owner, 26 December 2026)
"It is just a game… just because there were 80 guns in real, that does not mean in game we are gonna use 80 guns. We might also train 150 soldiers with guns in the game." Numbers, army sizes, what is trained or researched in a battle are free for good play. Do not bend a battle to match history's numbers, and do not worry that a goal is kinder than the day was. What must be true: the place, the people, the weapons of the time, and the "what really happened" text after each battle, which tells the real numbers and the real outcome.

## Named people: in the battle and in the true story (owner, 26 December 2026)
- **During a battle** (goals, messages, cards, defeat sheet) nobody with a name is killed: they are wounded, badly wounded, saved or carried away. If the main character is badly wounded, the battle is lost.
- **In the true story afterwards** the truth is told: whoever died in history is told as having died, plainly and with respect. Where historians differ, say what most think and what others think. Never invent a second opinion.

## Every battle grows out of a village (owner, 27 December 2026)
- It starts with a village: hall, mill, 6 to 7 villagers near food, wood, stone and gold. A countdown stands at the top until the enemy comes. A battle lasts 15 to 40 minutes, on land of 52,000 tiles or more. The ways between are not empty.
- The enemy has a camp with a main house, stores and workers, and lives from them. The battle is won by its own goal, by the enemy's leader, or by taking the camp: then the enemy gives up. Taking the camp is a real fight.
- Doing nothing never wins. A slow newcomer wins Standard within three tries; a good player wins on every level. Every battle ends.
- Right click on an own house: go inside, the leader too. When a house falls, everybody comes out alive.
- Rain never at the start. Trees and lakes stand still. No dust from cut trees. Everything smooth on a plain laptop comes before every new thing.
- Soldiers come from the house that fits them, no house for one legend; ages open houses, soldiers and studies one after the other (elephants from Kila); every button shows its price. A campaign battle keeps the soldiers it had.
- Left button chooses and draws the box, right button gives orders. The land moves at the edge of the screen, with the arrow keys, the small map, or the right button held.
- The conch of the alarm is calculated (`tools/sound/conch.py`) and stays as it is. There is no page of licences in the game; where the land comes from stands in `docs/licences.md`.
- `<p id="version">` in `index.html` is counted up at every release.
