# Eight village openings made winnable for a slow hand (26 December 2026)

Base: main line at 8a240f5, then the patches in the order of `tools/jobs/drafts/README.md`. One patch a battle: `tools/jobs/mends/village_<battle>.patch`. They fit together in any order.
**Slow** = `slowly` in `tools/tests/village_play.mjs`: one order every 4 to 5 seconds, village and army in turns. **Good** = the first good plan. Numbers: games won of games played, minutes in brackets.
Hard has its old figures in every battle; only at Gagron men who have stepped back stay back on Hard too. "Doing nothing" was played once on each level and loses everywhere.

| Battle | Slow, Medium: before | after | Slow, Easy: before | after | Good, Medium | Good, Hard | What was changed (Easy and Medium only) |
|---|---|---|---|---|---|---|---|
| Gagron | 0 of 3 | **4 of 4** (12) | 0 of 3 | **3 of 3** (15) | 6 of 6 (10) | 3 of 3 | see below |
| Ranthambore, Akbar | 0 of 3 | **4 of 4** (13) | 3 of 3 | 3 of 3 (14) | 6 of 6 (11) | 3 of 3 | the great heat comes after 7:00 (Easy 7:20) in place of 5:30 |
| Gogunda, Man Singh | 2 of 3 | **4 of 4** (12) | 3 of 3 | 3 of 3 (14) | 6 of 6 (12) | 3 of 3 | see below |
| Ahmednagar, Murad | 0 of 3 | **4 of 4** (12) | 2 of 3 | **3 of 3** (14) | 6 of 6 (11) | 2 of 3 | see below |
| Umrani | 1 of 3 | **3 of 4** (18) | 3 of 3 | 3 of 3 (21) | 6 of 6 (18) | **0 of 3** | see below |
| Diwani | 1 of 3 | **6 of 6** (15) | 3 of 3 | 3 of 3 (15) | 6 of 6 (14) | 1 of 3 | see below |
| Vatapi | 0 of 3 (good plan 1 of 3) | **3 of 4** (14) | 3 of 3 | 3 of 3 (16) | 6 of 6 (13) | **0 of 3** | see below |
| Raichur | 3 of 3 | 6 of 6 (13) | 3 of 3 | 3 of 3 (13) | 6 of 6 (11) | 1 of 2 | nothing: the slow hand did not lose it here, so there is no patch |

## Why they were lost, and the mend

- **Gagron.** When the Sultan stood alone the men were told to leave the ring, went, and walked back to him by themselves a moment later: he was struck down whatever the player did. Now whoever has once stepped back waits for the player's word, and the Sultan can bear it for about a minute. Striking on still kills him and loses. The village has 2 minutes more, because the battle was over in 8 minutes.
- **Gogunda.** Six carts came so close together (every 26 to 36 seconds) that a newcomer met two of them. Now a third more time lies between them, the army eats more slowly in the same measure, and the road is called out 14 seconds before (was 9). At the end the riders of Mewar fall on the end of the column and not on Man Singh, and 7 of 10 men on the road are enough (was 8).
- **Ahmednagar.** A storm lasted 24 seconds, too short to go in and be called back by a slow hand. Now 40 (Easy 42), fresh men come against it every 14 seconds (was 9), and **a message says 9 seconds before: "The men are growing tired. Call them back to the camp now."** The three kingdoms come 30 seconds later (Easy 55), the prince gives up with a quarter of his men left (was a third), and the village has a minute more.
- **Umrani.** The day at the water was won; the army broke up at Nesari, ten months later. There fewer riders come through the pass (three quarters; Easy 85 of 100), and a third more time lies between two bodies.
- **Diwani.** The wounded Sultan was cut down before a slow hand could call the men back, and men who had been called back went for him again by themselves. Now nobody strikes at him without the player's order, he can bear it for 42 seconds (Easy as before, he is carried away after 5), and he is carried away as soon as fewer than four men stand beside him. A lord who gets a letter calls in 6 men (was 18) and thinks about it for 16 seconds (was 12); the help that is sent is a little smaller. Whoever goes on striking still loses.
- **Vatapi.** The night was too short, and one man near a fire brought 26 more swordsmen and 7 archers. Now the night lasts 3:30 (Easy 3:50; was 2:30), the men at the fires see 7 tiles far (was 10), and when they wake the camp 10 swordsmen come with the archers (Easy 8; was 26).

## By real mouse

`VILLAGE=1` is new in `tools/tests/slow_hand.cjs`: soldiers and villagers are trained by clicking the building and its button, houses and yards are set on the ground, villagers are sent to work by a right click. One click in 1.5 seconds, so an order takes 3 to 5.

- **Gagron, Medium: 2 of 2 won**, 11:46 and 11:12. 47 and 52 people trained by click, 8 buildings each.
- **Gogunda, Medium: 3 of 3 won**, 12:04, 11:53 and 11:55. 50 to 52 people trained, 7 or 8 buildings. No fault of the page in any of the five.

## To know

- **Hard is not mended.** The good plan loses Umrani and Vatapi there in 3 of 3 games, and Diwani in 2 of 3. A small softening was tried at Umrani and Vatapi, did not help and was taken out again. This needs work of its own.
- **Some wrong plans win on Medium now:** at Umrani riding at the camp (2 of 3) and never using the voice of Hambirrao Mohite (3 of 3; one of 2 before), at Diwani going without riders on the roads (2 of 2; none of 2 before). `BAD` in the practice players still lists them.
- **Practice plans changed** (in the patches): at Gagron and Diwani all men step back to one place, as a player does with one click; before, each man got a place of his own, which a slow hand needs a dozen orders for.
- **Checks on the mended base:** campaign, texts (0 faults), quiet and siege are well. `played.mjs` has 9 faults, on the base without my patches as well (four at Haldighati, three at Purandar, two at Chittor): most likely that test does not wait until the village is over. I left it alone.
- Story, hint and truth are unchanged, nothing has to be recorded again. One new message and one new line of the goals, both at Ahmednagar.

# Second round, 27 December: fought fully, Hard, whole troops

Base: `claude/wizardly-curie-rkbddg` at 1359d288. One patch for each battle: `tools/jobs/mends/full_<battle>.patch`. Each applies alone, and all nine apply together. They stand in place of the older `village_*.patch`, which are online already. No patch for Raichur: another session has fought it fully meanwhile, and that version stays.

Won of played, village first. "Slow": one order in 4 to 5 seconds. "Mouse": real clicks in the browser, Medium, last version of each battle.

| Battle | Medium, slow | Hard, good plan | Idle | Mouse | Length with the village (Medium) |
|---|---|---|---|---|---|
| Umrani | 4 of 4 | 6 of 6 | 0 | 5 of 7 | 19 min |
| Ahmednagar | 3 of 4 | 4 of 4 | 0 | 4 of 5 | 13 |
| Gogunda, Man Singh | 4 of 4 | 4 of 4 | 0 | 6 of 6 | 14 |
| Gogunda, Maharana Pratap | 4 of 4 | 3 of 3 | 0 | 1 of 1 | 15 |
| Diwani | 6 of 6 | 4 of 6 | 0 | 2 of 2 | 15 |
| Vatapi | 4 of 4 | 4 of 4 | 0 | 2 of 2 | 15 |
| Gagron | 3 of 3 | 6 of 6 | 0 | 2 of 2 | 12 |
| Ranthambore | 4 of 4 | 4 of 4 | 0 | 2 of 2 | 15 |
| Ahmednagar, Murad | 4 of 4 | 5 of 6 | 0 | 2 of 2 | 14 |

- **Umrani.** Orders to whole troops are enough: whoever has been posted at a water guards all of its shore, drinks by turns and comes back (not on Hard). Two new plans prove it: `whole` (a third at each water, nothing more) 4 of 4, `chase` (everybody to the water called last) 3 of 3. Prataprao Gujar rides back by himself when he is hurt. At Nesari tired riders come back after each body that is beaten, if Hambirrao Mohite has called. Riding at the camp now loses always (his whole army is in the saddle behind the tents); keeping silent wins 1 of 6. By mouse one loss was the robot driving the whole army round the three waters without a look at the calls; the other was a real one, at the last body but one.
- **Gogunda, Maharana Pratap.** Whoever attacks the town has the whole army of Man Singh against him: 0 of 3 on Medium, 0 of 2 on Easy, 0 of 1 on Hard, and by mouse 0 of 1.
- **Gogunda, Man Singh.** Eight carts, victory only when the riders behind the column are beaten. For the slow hand: men who stand idle outside come home, a robbed store loses half of what it did, a cart brings more. All five wrong plans lose.
- **Ahmednagar.** Fewer in a storm and more time between two; the last hole closes only after the last storm.
- **Ahmednagar, Murad.** A storm that is spent now gives the fort courage: staying in the gap loses 3 of 3 (won before).
- **Gagron.** The horsemen of Gujarat come to the side of the Sultan as a third stage.
- **Fought fully?** The fight itself (without the village) is still under 8 minutes at Gagron (about 3, a surprise attack), and about 5 to 7 at Ahmednagar and in part of the games at Murad and Diwani.

Still open: at **Diwani** the plan without riders on the roads wins on Medium (3 of 3). Two ways of making it dearer were tried; both cost the good plan on Hard and did not stop it, so they were taken out. At **Ahmednagar** everybody in one crowd wins too (2 of 2). `played.mjs` has one fault, at Haldighati, on the base without these patches as well.

**A trap in the game itself, not mended:** the Army button (`selectArmy` in `js/main.js`) takes at most 60. With more than 60 soldiers a second press within a minute chooses only the rest, sometimes a single man, and the order that follows goes to him alone. A player who presses it again after ten seconds means everybody. Proposal: give the rest only within about 3 seconds of the first press.

# Third round, 27 December: Hard, measured on the newest state

Base: main branch at b035dfdf, where the nine battles of the second round are online. Good plan on Hard, won of played:

| Battle | Before | After | What was wrong |
|---|---|---|---|
| Diwani | 5 of 8 | **6 of 6** | Too few men were left for the last fight at Kovilkonda. Now more men come from the villages after each lord, a letter that gets through calls in 6 men (was 8) and takes away 24 seconds (was 28), and 5 swordsmen and 5 archers wait below the fort (was 8 and 8). Only Hard is changed. Patch `hard_diwani.patch` |
| Kings of the Forest | 11 of 12 | no patch | The two lost games were on an older state. A hardier Samrat was tried: it made the wrong plan `front` win 4 of 4 (1 of 2 before), so it was taken out. Medium slow 3 of 3, idle 0 of 2 (measured with that change, which touches Hard only) |
| Ahmednagar, Murad | 8 of 8 | no patch | |
| Umrani 5 of 6, Vatapi 5 of 6, Gagron 6 of 6, Ahmednagar 6 of 6, Gogunda of Man Singh 6 of 6 | | no patch | |

Diwani on Medium with a slow hand: 3 of 3; doing nothing on Hard: 0 of 2.

Gagron: the message said "ten riders", on Hard they are seven. Now "a few riders" (`words_gagron.patch`; the message is not in docs/writing).

# Fourth round, 27 December: Chakan, side doors, short fights

Patches cut at 22f188a7, proved all together on 668c9229 (Gagron and the last general tests: patches on 668c9229, games on 22f188a7). `slow` = slow hand on Medium. Won of played:

| Battle | Before | After | What changed |
|---|---|---|---|
| Chakan (`mouse_chakan`) | Easy, no orders **won 3 of 4**; Hard 4 of 8 | Easy, no orders 0 of 6; slow 8 of 8; Hard 7 of 8; by mouse 11 of 12 | More men in the gap on Easy after the mine. Men who stand idle before the wall come in; a warning before the horsemen ride, and fewer riders for a few who strayed |
| Ahmednagar | everybody in one crowd won (2 of 2) | crowd 0 of 3; slow 6 of 6; Hard 4 of 4; by mouse 3 of 3 | An eighth storm, and with a crowd in the hole the masons cannot work |
| Ahmednagar, Murad | fight about 5 minutes with the good plan | slow 5 of 6 and 3 of 3; Hard 6 of 6; staying in the gap 0 of 2; by mouse 2 of 2 | Abhang Khan and Shah Ali try to break through to the fort at night |
| Gagron | fight about 3 minutes | slow 6 of 6; Hard 6 of 6; kill, crowd, late 0 of 2 each; by mouse 3 of 3 | The rest of the army of Malwa comes up the road in three tired bodies |
| Sonpet | the capture of one man ended it | slow 5 of 5; Hard 4 of 4 | His riders shield Khan-i-Khanan Abdur Rahim until most are beaten |
| Palkhed | | slow 3 of 3; Hard 3 of 4 | Won only when the last party is beaten too |
| Bhopal | Hard 1 of 4 | Hard 6 of 6; slow 3 of 3; storm and charge lose | Fewer raiders on Hard; the Nizam does not fall while his camp has courage |
| Panipat, vanguard | Hard 1 of 4 | Hard 6 of 6; slow 3 of 3; front and rush lose | The arrow only after the guard is thinned; on Hard Hemu sets out 20 seconds later |
| Umberkhind | | slow 2 of 2; Hard 4 of 4 | No terms before the fourth turn |

Salher 4 of 5, Ponda 4 of 5, From the Edge 4 of 5, Panipat vanguard 4 of 5 with a slow hand (seeds 1 to 5) before any change: all over 2 of 3.

Doors that were closed already in the code: From the Edge, Kanchi, Bayana, Dholpur, Mohi, Jaitpur, Pavankhind, Sinhagad, Kings of the Forest.

**Still open**
- **Diwani** without riders on the roads still wins on Medium (3 of 3). A third way was tried (more letters read, the lords agree sooner): no effect, taken out. The fight itself is now about 8 minutes.
- **Chakan**, running out at the guns: 5 of 8 (2 of 6 before, on fewer seeds). It costs far more men now, but it is not closed. A stricter rule closed it to 3 of 8 and made the good plan by mouse lose half its games, so it was not kept.
- **Length of the fight without the village**: Gagron 4.7 to 7.6 minutes, Murad 5.6 (good plan) to 9; both still under 8 for a good hand. Ahmednagar about 8.
- One mouse run differs from the next with the same seed: below about 10 games such a number says little.
- `siege.mjs` has one fault on the main branch itself at 668c9229 ("four horsemen bring it down": the cart now beats them); the same without these patches, and it was well at 22f188a7.

# Fifth round, 27 December: Diwani on Medium, Salher's hunger

- **Diwani** (`side_diwani`, Medium only): the first quarrel lasts one minute longer, a letter that gets through then takes away 12 seconds (was 22), and the word about the white rings comes 10 seconds earlier. Slow hand 5 of 6, good 3 of 3, no orders 0 of 2, by mouse 4 of 6 (with the minute alone 2 of 3). The plan without riders on the roads still wins, as before.
- **Salher** (`mouse_salher`): a fault. When a whole body of the emperor's riders was beaten to the last man during the chase, it stayed "in the chase" for ever; the practice player rode on before nobody until the food was gone. Slow hand 6 of 8 before, 10 of 10 after, Hard 4 of 4, no orders 0 of 1, charge 0 of 2, foot 0 of 1, by mouse 3 of 3.

# Seventh round, 27 December: a village and the enemy's camp in 17 battles

`camp_<battle>.patch` in tools/jobs/mends, on top of the main branch at 867176b8; `camp_players.patch` teaches the practice players of Kumbhalgarh, The Last Hunt and The Ride to Gujarat to build. Each applies alone and all together.

- **New villages:** Kumbhalgarh (in the fort), The Last Hunt (the camp in the hills), The Ride to Gujarat (the first halt). The other fourteen had one.
- **Where the enemy lives:** Chittor the great camp east of the fort, with Padshah Akbar in it; Haldighati the camp at Molela; Gogunda and Ranthambore (Akbar) the hall inside the town or fort; Panipat south of Samrat Hemu's guns (beside them the captured guns shot the main house down in half a minute); Ahmadnagar (Murad) the camp of the Deccan armies, in the west.
- **Who has no figure yet**, so that only the main house ends it: Shahbaz Khan (Kumbhalgarh), the commander at Dewair, Sultan Jalaluddin Khalji (Ranthambore), Rao Surjan Hada (never beaten in the field), the Mirzas (Gujarat). At Ahmadnagar nobody's fall ends it: Sultana Chand Bibi is not to be hunted.
- **Two faults found and mended:** Hammir's three sieges took the enemy's new main house for their own hall, so a lost hall was never noticed and a game without orders went on for ever. And at Ranthambore a stone thrower could stand still for ever when its own men stood in the bend.
- **Measured** (early start, main branch, 2 seeds): slow hand 32 of 34. Full 20 minutes, good plan: 17 of 17. No orders: never won (one game each). Hard: at least one win in each; Dewair and Hinduvat 2 of 4 after the leaders were given more endurance there.
- **Weakest:** the slow hand at Ahmadnagar (Murad), 6 of 8, and at Panipat 3 of 5, with the camps where they stand now (some seeds twice).
- `tools/tests/storm_camp.mjs` builds for the full time and then goes only for the enemy's camp: 10 of 17 are won that way, often within a minute or two of the start. Seven are lost by it: Chittor, Gogunda, Hammir's first three, Haldighati (Man Singh) and Ranthambore (Akbar). One game each.

# Eighth round, 27 December: the camp calls for help, and life in the village

Two patches in tools/jobs/mends, on the main branch at 22b5e40f: first `camps17.patch`, then `village_life.patch`. They replace the seventeen `camp_` patches.

**The camp's defence** (js/missions/foecamp.js). It begins when the main house is struck and six soldiers are near. The guard goes out together; every second free soldier of the enemy turns back and takes no orders from the battle until the camp is safe (`heeds` in js/game.js), but the battle still counts him; four troops come back one after another, 40 seconds after the first blow and then every 55. The enemy gives up when all of these are beaten too.
- At first, soldiers passing near the camp were enough to set it off. Udayagiri (0 of 2) and Bhopal (1 of 2) suffered, because their stories lead past it. Now only blows count: both 4 of 4.
- Going only for the camp took 1.4 to 3.3 minutes with the turning back alone, and takes 4.5 to 5.5 minutes from setting out with the troops. With the final numbers, 10 battles, one game each: full army 8 won, small army (4 minutes of building) 7 won.
- **Still open:** the "small" army is not small. After 4 minutes 40 to 70 men stand there, so whoever begins that early can win the whole battle in about 9 minutes. That lies in how fast men are trained, not in the camp.

**Life in the village** (js/missions/village_life.js): trader, homeless villagers, two enemy riders, hunter, master smith, volunteers, lost grain cart. 2 to 5 events in a battle, usually 3 on Hard, 4 or 5 on Medium and Easy. `life: false` leaves them out. Not in Single Player.

**Measured** on 22b5e40f with both patches: the 17 battles and Khatoli, Salher, Puri, slow hand on Medium, 2 seeds: 40 of 40. No orders, 6 battles: never won. Hard with 15 minutes, good plan, 6 seeds: Narrai, Khatoli, Pataliputra, Gudapura 6 of 6 each.
Full 20 minutes on the state before, 10 battles, slow hand: 19 of 20 with the events; the loss was The Stone.

**Addition, on 33af1470.** Both patches cut anew. New in camps17: when nearly all soldiers march to the camp, one hint, once in a battle: "Nearly all soldiers are on the way to the camp. Leave some men in the village." Measured with both patches:
- the other 41 village battles, slow hand on Medium, 2 seeds: 82 of 82
- Easy, 10 battles, 1 seed: slow hand 10 of 10; full army that goes only for the camp 9 of 10, about 4 minutes from setting out. The one lost is the vanguard of Panipat, where the road is lost meanwhile.
- Medium, only for the camp, with the hint (the practice player does not follow it): Haldighati and The Stone won, Chittor and Ranthambore lost.
- Events at Seleucus, 4 games: no faults.

# Ninth round, 27 December: an early attack on the camp, and The Stone

`early_stone.patch`, on Version 75 (29ea2905). That version has camps17 as it was before the hint "Leave some men in the village", so the hint is in this patch too.

**Early attack.** Whoever strikes the camp in the first eight minutes finds the first of the four troops back at once instead of after 40 seconds. Army after 4 minutes of building, only for the camp, one game each: of eight battles 3 won. Seven of them were also played before with the same army and the same troops (all but Udayagiri): 7 won before, 3 now.

**The Stone.** The slow hand on Medium won 8 of 8 when it began early, but 7 of 10 after the full building time, because the sally failed. On Easy and Medium more lords and men now ride out with the king (1.6 instead of 1.25 on Medium, 1.3 on Easy), and both camps mourn 35 seconds longer. After that 11 of 12 with the full time; no orders 0 of 2. Hard is as it was.

**The 17 with the camp's defence**
- Easy, slow hand, 2 seeds: 34 of 34. Seleucus 1 of 1.
- Hard, good plan, short building time, 3 seeds: every battle won at least once; Chittor and Dewair 1 of 3, the vanguard of Panipat 2 of 3, all others 3 of 3. With 15 minutes, 6 seeds: Chittor 5 of 6, Dewair 6 of 6.
- Seleucus: slow hand on Medium 3 of 3, Hard 3 of 3.
- Easy at The Stone was played before the help above.

Played again on Version 75 with the patch: The Stone, slow hand, full time, 8 of 8 (no orders 0 of 1); early attack 3 of 8, as before; Chittor, Kumbhalgarh and Seleucus, slow hand, 1 of 1 each. The other numbers of this round come from the state before, 33ec1575 with camps17 and village_life.

**Ahmednagar, Prince Murad** (`murad.patch`, on Version 75, before or after early_stone): the slow hand won 2 of 4 on Medium; once peace was offered eight seconds after the armies of the three kingdoms had come. On Medium and Easy a storm now counts for more, the armies come 80 and 110 seconds later, fewer fresh men come into the gap, and the prince's men are sturdier. Medium, slow hand, 8 of 8; Easy 3 of 3; no orders 0 of 3; Hard unchanged, 3 of 3.

**The vanguard of Panipat** (`panipat.patch`, on Version 75): a wing that nobody met rode on 17 seconds after the warning, and was at the camp of Akbar 30 seconds later. Now it waits 47 seconds on Easy and 32 on Medium, and the ride takes a minute; Hard is as it was. New is a warning, with an eye to the road, when Samrat Hemu himself has come round the ravine. Going only for the enemy's camp: Easy 2 of 2 (before 0 of 1), Medium 0 of 2, because the practice player does not turn back. Slow hand: Medium 3 of 3, Easy 2 of 2; no orders 0 of 3; Hard, good plan, 2 of 3 as before.

**Chittor and Dewair on Hard** (`hard17.patch`, on Version 75; Easy and Medium as they were). Chittor: the nightly attacks on the gap grow more slowly. Dewair: Maharana Pratap and Prince Amar Singh stand 1.6 times as much. Good plan, short building time, 5 seeds: 4 of 5 each (before 1 of 3 each); no orders 0 of 1 each. With this all 17 won at least two of three games on Hard.

The four patches early_stone, murad, panipat and hard17 each fit Version 75 alone, and together.
