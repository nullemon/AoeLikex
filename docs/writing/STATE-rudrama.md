# State of the seven battles (Rudrama Devi, Skandagupta, Yashodharman)

26 December 2026. Branch `claude/build-rudrama`, with the main branch (8029189) merged in. The second account's review (`REVIEW-new-battles-2.md`) is worked in: see "The review". The seven battles are accepted and rest as "Coming soon" until they are put online.

## Where things are

| Legend | Battles | Code | Texts | Practice player |
|---|---|---|---|---|
| Rani Rudrama Devi | `orugallu`, `warangal`, `chandupatla` | `js/missions/rudrama.js` | `docs/writing/rudrama.json` | `tools/tests/rudrama_play.mjs` |
| Samrat Skandagupta | `bareearth`, `granaries` | `js/missions/skandagupta.js` | `docs/writing/skandagupta.json` | `tools/tests/skandagupta_play.mjs` |
| Yashodharman | `risthal`, `sondani` | `js/missions/yashodharman.js` | `docs/writing/yashodharman.json` | `tools/tests/yashodharman_play.mjs` |

Lands are in `js/lands/<battle>.js`, their sources in `tools/geo/places/<battle>.json`, what is known and what is guessed in `docs/places/<battle>.md`.

All seven battles can be played from start to end. On 26 December the main branch did not yet contain this work: all of it is on this branch only. `2defaae` was reported as ready to merge; since then came:

- Warangal: garrison 65 / 62 / 50 (Easy / Standard / Hard), fields sow themselves, a message that there is no gold to mine, `WAIT.easy` 30.
- Bare Earth: `SWELL.standard` 1.06 (was 1.16).
- Orugallu: on Standard the guards also draw a hurt Rani (under 60%) back from a fighting march.
- `tools/tests/mouse_play.cjs`: aims only after the camera has come to rest.

## Village openings

- `warangal`, `orugallu`, `granaries` open with stores, villagers, fields and houses that train (`stockOf`, `rulesOf` from `js/levels.js`).
- `chandupatla`, `bareearth`, `risthal`, `sondani` stay without a village: their stories have no place for one.

## Numbers

Practice player, games won. Runs differ a little from time to time, so six games are a hint and no proof.

| Battle, good plan | Easy | Standard | Hard |
|---|---|---|---|
| `orugallu` halls | 2 of 2 | 6 of 6 | 5 of 6, then 2 of 3 |
| `warangal` walls | 2 of 2 | 6 of 6 | 2 of 3 |
| `chandupatla` queen | 2 of 2 | 6 of 6 | 3 of 3 |
| `bareearth` fires | 2 of 2 | 6 of 6 | 2 of 6 (before the mends, same seeds: 1 of 6) |
| `granaries` carts | 2 of 2 | 6 of 6 | 6 of 6 |
| `risthal` ambush | 3 of 3 | 12 of 12 | 4 of 6 |
| `sondani` friends | 2 of 2 | 6 of 6 | 4 of 6 (before: 5 of 6) |

Doing nothing loses in all seven on Easy and Standard (not played again on Hard).

By real mouse on Standard, one click in 1.5 seconds (`tools/tests/slow_hand.cjs`; its marches are clicked, training and field work are not):

| Battle | Won | Before |
|---|---|---|
| `orugallu` | 4 of 4 | 0 of 2 |
| `warangal` | 2 of 2 | 3 of 3 |
| `chandupatla` | 3 of 4 | 1 of 1 |
| `bareearth` | 2 of 2 | not played |
| `granaries` | 3 of 4 | 1 of 1, very narrow |
| `risthal` | 4 of 4 | not played |
| `sondani` | 2 of 2 | 5 of 6 |

The slow hand used to drop every order to the old Rani and to her messenger, because nobody may strike them. That is mended; earlier losses of `chandupatla` with it say nothing.

## The review

### Taken

- **All battles:** full titles and "King" before Toramana and Mihirakula; "safe" for "alive" in the goals; "If he is wounded, the battle is lost" on the cards; singulars. Men who stand at a place to guard go back to it after a chase (`keepPlaces` in `kit.js`: groves, elephants, the ring of the Rani, storehouses, villages and line). An order of the player always counts more.
- **The Elephants of Toramana:** hint, a message at 0:13 and both defeat texts tell the plan. The rule of the three men is told when the first driver climbs down, and "An elephant has stopped" after 5 seconds alone. The second part comes 30 seconds later. "The last elephants will follow by themselves." No dust while the column rests.
- **Found on the way:** since 7dd7a82 the line that frightens an elephant stood inside a comment, so arrows did nothing. It works again. A last handful of riders could also keep the drivers on their elephants for ever; now the last troop gives up sooner (not on Hard). On Standard the rear guard has 5 lancers (was 7) and King Toramana 6 (was 7).
- **The Grain of the Empire:** warning, bar and red ring for the great storehouse; a clock for the last attack; the opening they ride at is marked. When four are safe, the fire of the great storehouse no longer ends the battle at once: the Hunas must then be beaten in the town. It stood only 10 seconds after the first fire (900), now 3600 on Standard. The last host waits up to 70 seconds while carts are on the road (not on Hard). Own defeat text.
- **The Lords Who Would Not:** warning at 60%, led away at 15% (was 35%). No extra loss while more than ten of her men are near, else five seconds after the warning. The groups still to come stand in the goal. The envoy and the waiting lords have their own line. The Home button goes to her own village. The rebel lords who stood wounded and untouchable beside the gate ride away: they were part of the "blue men who do not fight".
- **Fifteen Days:** three more houses (room for 15 more), and the message says that new houses may be needed. A broken gate is announced. No basket men for a full ditch, which fills at two thirds of the speed. Fresh and tired horsemen are counted apart, with a message at the first tired one. Causeways are named by their place in the picture. The chase never counts backwards. "The walls have held. That is enough." with fewer than 8 horsemen.
- **The Old Queen:** two victory texts. The old one said "The camp was lost", which cannot be true in a win. The letter has a clock, the two rings are explained, attacks from left and right are told, and the shut road says what to do. Standard a little softer (`HEART` 16, `F3` 0.71).
- **A Night on the Bare Earth:** when all fires and the elephants are gathered, first light comes 75 seconds later. The leader by the middle fire is told, and "behind the shields" before the attack. The false fire is noticed from 20 steps.
- **Three Friends and One Enemy:** both halves of the second ally's wish at once, and which ring is the right. In the attack the lines of the allies say so. King Mihirakula's guards are counted instead of his health. The shorter clock is shown when the villages stand empty.

### Not taken, and why

- **The truth text of The Old Queen:** stays word for word; the owner has decided that the true story tells the truth. Our sources name no second view of how she died, so none is given: "How they died it does not say."
- **The plan `front` (the Rani rides in the first row) now wins at Orugallu.** That follows from the order "no extra loss while more than ten of her men are near". Everybody who reaches her still strikes at her. I think it is right: the Army button takes her along, and a newcomer should not lose for that. The plans `wall` and `idle` still lose.
- **Names on the rings, a click on a lord's name, colours for each ally, own men only under Army, a hammer under the mouse, clicks on a gate's roof, a field chosen by a click for nothing:** shared code of the page, not of these battles. The texts now say which ring is meant where it matters most.
- **A broken gate cannot be built again:** no change; the message says that it stays open.
- **Quiet minutes in Three Friends:** the reviewer calls them clear, only slow. A slow hand needs them.
- **Riders for the messenger who come from behind the village:** they are the surprise of that battle, and the reviewer calls it exciting.
- **Battle title "The Elephants of Toramana":** kept as a title; everywhere else he is King Toramana.

## Open points

1. `bareearth` on Hard is the weakest good plan (2 of 6).
2. `granaries` by slow hand: one of four games was lost at 4:56, when the third village storehouse burnt. Knob: `RAIDS.standard`.
3. The Rani as an old queen by slow hand: one of four games lost in the last half minute.
4. Figures without a sheet of their own (stand-ins): `prakashadharma`, `yashodharman`, `toramana`, `mihirakula`, `alliedking`, `hunarider`; also `hunaelephant` and `jarcart`, which are ordered. The palisade of Warangal's earth wall also stands in for a picture of its own.
5. To be recorded again: see `RERECORD.md`.
6. The big lands: battle code keeps the old coordinates. The three villages may move to the new `base`.
7. The laptop's report `PLAYED-hand-build-rudrama.md` had not appeared on `claude/laptop-reports`.

## How to go on

1. Merge the main branch into this one. If `assets/sprites/manifest.json` conflicts, keep the entries of both sides.
2. Few quick checks: `node tools/tests/campaign.mjs`, `texts.mjs`, `siege.mjs`, `quiet.mjs`, `skandagupta_carts.mjs`, and `land.mjs <battle>`.
3. One practice game: `node tools/tests/pulakeshin.mjs <battle> <easy|standard|hard> <plan> <seed>`; plan `idle` does nothing.
4. One game by mouse: start `python3 -m http.server 8123`, then `SEED=1 SPEED=1.5 SHOTS=<folder> node tools/tests/mouse_play.cjs <battle> <plan>`; for the other two legends add `ROBOT=skandagupta_play.mjs` or `ROBOT=yashodharman_play.mjs`. Three games side by side take 15 to 20 minutes.

What must stay: no cart and no ox can be struck, villagers of `granaries` are untouchable, Rani Rudrama Devi is never shown being killed, no text says "you" or "your" outside speech, and the texts in the code and in the JSON files are the same word for word.


## 27 December, second round

Nine battles proved again on the main branch at 1359d288 and handed in as `tools/jobs/mends/full_<battle>.patch`; numbers and what is still open: `docs/writing/PLAY-V.md`, "Second round". Open: Diwani without riders on the roads and the crowd at Ahmednagar still win on Medium; the Army button trap waits for a decision of the main session.

## 27 December, fourth round

Eight patches `tools/jobs/mends/side_<battle>.patch` and `mouse_chakan.patch`; numbers and what is still open (Diwani without watched roads, running out at Chakan, length at Gagron and Murad): `docs/writing/PLAY-V.md`, "Fourth round".

## 27 December, seventh round

Seventeen battles (Maharana Pratap, Hammir Dev Chauhan, Akbar) with a village and the enemy's camp: `tools/jobs/mends/camp_<battle>.patch`; `docs/writing/PLAY-V.md`, "Seventh round". Hard measured anew with the full 15 minutes to build (main branch at 867176b8, good plan, 6 seeds each): Narrai, Khatoli, Pataliputra and Gudapura 6 of 6 each; nothing to soften. Not measured: Pataliputra together with rest_pataliputra.

## 27 December, eighth round

`camps17.patch` and `village_life.patch` in tools/jobs/mends, in this order, on the main branch at 33af1470; `docs/writing/PLAY-V.md`, "Eighth round". Open: an army is large after four minutes already; mouse games by hand.

Then `early_stone.patch` on Version 75, which has the two already (PLAY-V.md, "Ninth round").

On Version 75: `early_stone`, `murad`, `panipat`, `hard17` (each alone or all together).
