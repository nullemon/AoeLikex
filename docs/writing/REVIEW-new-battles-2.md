# Review: the new battles, second look

26 December 2026. Nothing was merged and no builder’s file was changed.

- **Part 1:** the battles played by hand.
- **Part 2:** which earlier findings are still open.
- **Part 3:** Colachel and Kayamkulam, history and texts.

# Part 1. Played by hand

**How.** In the browser at 1920×1080, with the mouse only, on the middle level (“Medium”, on the Chola branch still “Standard”). At most one order every 2.5 seconds of the running game, at most three tries, stop at the first win. Versions: `claude/build-rudrama` at `584c20f`, `claude/build-chola` at `4da5fd4`. The code of a battle was read only after its tries, to find the real cause of a defeat; one exception is named in Fifteen Days.

**Be careful with the verdicts.** The game stood still while the players thought, so they had more time than a real person. Later chapters were opened by marking earlier ones as won. The machine has no graphics card. The voices were left out.

## At a glance

| Battle | Tries | Won at | Can a slow newcomer win? |
|---|---|---|---|
| The Lords Who Would Not | lost, won | 8:23 | yes, on try 2 or 3 |
| Fifteen Days | won (lesser victory) | 8:00 | with luck |
| The Old Queen | won | 8:20 | yes |
| A Night on the Bare Earth | won | 8:21 | yes |
| The Grain of the Empire | lost, won with 5 soldiers left | 7:45 | with luck |
| The Elephants of Toramana | lost, lost, won | 7:44 | with luck, hardly on try 1 |
| Three Friends and One Enemy | won | 7:54 | yes |
| A Jar of Water | lost, won with 2 men to spare | 6:56 | with luck |
| The War Gate | lost, won 27 seconds before the end | 7:56 | with luck |

Every battle was won within three tries, and none stopped with a program error. (The only page errors were missing files.)

## The worst faults of all nine

1. **The Elephants of Toramana:** nobody tells the plan (hide among the trees, lure the riders in), and nobody says that a taken elephant walks home only while three men stay beside it. Both early defeats came from this. The defeat sheet does not mention the trees.
2. **The Grain of the Empire:** the goal “Save four of six” is reached, and then the great storehouse, one of the four, burns and the battle is lost. No warning, no clock.
3. **The Lords Who Would Not:** the battle is lost while the Rani still shows 35% health, and the warning comes at 40%.
4. **The War Gate:** “Leave a guard here” is said once, at 0:03, and stands neither in the goal nor in the hint.
5. **A Jar of Water:** four groups of riders come from Bengal, one is announced. The defeat sheet names only the kings on the way.
6. **Fifteen Days:** “train soldiers” is refused, because 71 people live where there is room for 70. A broken gate stays open without a word.
7. **The Old Queen:** the victory text says “The camp was lost” even when it was held.

**The same fault in several battles:** men run after beaten riders by themselves and die one by one (The Elephants of Toramana, The War Gate, The Old Queen, Three Friends and One Enemy). A rule “men with a place to guard go back to it” would help everywhere. On the Chola branch, messages also run out while the game is paused.

**Texts to mend before recording or publishing:** “If he falls, all is lost” on the cards of Prince and Samrat Skandagupta (`js/data.js:1436`, `:1437`, `:1442`, `:1443` on `claude/build-rudrama`): better “If he is wounded, the battle is lost.” “King” is missing before Toramana and Mihirakula in goals and messages (list in part 2). “Keep Rani Rudrama Devi alive” is better as “Keep Rani Rudrama Devi safe”. “1 rebels” and “1 riders” need the singular.

**For the owner to decide:** the truth text of The Old Queen says plainly that the Rani had died and that historians think Amba-deva’s men killed her. It is what the stone and the historians say; is it to stay so plain?

## Rani Rudrama Devi

### The Lords Who Would Not (`orugallu`)
Medium. Try 1: lost at 3:46, "The Rani is led from the field". Try 2: won at 8:23, "The gate is open".
Slow newcomer: **yes**, on the second or third try. The first try is likely to be lost, because "Army" sends the Rani into the fight with everybody.

1. **The Rani was lost with 35% of her health still on the panel, right after a won fight.** (confusing) Try 1: 3 of 4 lords were won, the rebels at Prasaditya's door were beaten, 34 of our soldiers stood around her. The panel fell 48%, 44%, 41%, 38%, and "badly wounded, out of the fight, quickly!" came at 38%. The battle was over 4 seconds later. The panel says "Keep Rani Rudrama Devi alive (35%)"; nothing says that 35% is the end. So the warning leaves only 3% of her health, less than one order of a slow player (js/missions/kit.js:148 warns at 40%, js/missions/rudrama.js:84 ends it at 35%). *Idea:* warn at 60%, and let the bar run from 100% to 0% between full health and "led away".
2. **A hidden loss of health.** (confusing) When one enemy is within about one step of the Rani, she loses 10 to 18 health each second on top of the blows, for as long as he is there; from the second time on it starts at once (js/missions/rudrama.js:84). The message "every blade is for her" tells it only in part. *Idea:* start the extra loss only after the message has been read (5 seconds each time), and never when more than ten of her men are near.
3. **"Take back the gate of Warangal: 0 rebels", but nothing happens.** (confusing) In try 2 the panel said 0 rebels at 6:42, and again at 6:53, 7:40 and 7:56, but the win came only at 8:23. In between came five or so times "More men are running from the palace to the gate!". I thought I had missed something, and sent my men against the palace. Cause: seven groups come at fixed times for three minutes after the gate opens, and the win waits for the last one (rudrama.js:35 and 151-153). The panel counts only those who are there now (rudrama.js:162). *Idea:* add to the goal line: "groups still to come from the palace: 3".
4. **Blue soldiers and towers inside the city do not fight.** (looks wrong) About ten blue men stood in a block near the gate during the whole fight. We did not attack them and they did not attack us. They look like enemies. *Idea:* let them walk away, or lay down their arms with a message.
5. **The army button takes the Rani along.** (confusing) All defeats of this kind begin there: to keep her back I had to click "Army", then her small picture, then a safe place, after each march. The guards draw her back only when she has no order (rudrama.js:83). *Idea:* one sentence at the beginning: "The Rani rides with the army. Click her picture to leave her behind."
6. **The six rings on the small map have no names.** (small) The goal panel names six lords, but not where they live. I guessed that the nearest ring was the first lord. Clicking a name in the panel only folds the panel. *Idea:* a click on a lord's name shows his hall.
7. **"Home" led to the hall of the first lord, not to the own village,** at 0:22, while he was still deciding. (small) I built a house there by mistake with my next click. *Idea:* "Home" should go to the own village first.
8. **A lost lord comes with little notice.** (small) Mallikarjuna-nayaka went over to the rebels about half a minute after "A rider with gifts has left the city", although his clock still said more than 7 minutes. *Idea:* change his line at once to "a rider with gifts is on his way to him".
9. **Machaya-nayaka's clock stood still at 6:00** from the moment the fourth lord was won until the end. (small)

What the defeat sheet said: "Keep her behind the soldiers when the riders from the city come." The advice is right and it helped me win. But it was not the riders from the city: in try 1 it was the rebels at Prasaditya's door. It also does not say that 35% was the limit.

What was good: each lord wants something else and one learns it by riding there; the loyal village with two spare minutes to train men; the short messages of the lords ("counts the banners behind the Rani, and nods"); after a win of a lord his men join at once, so the army grows and one feels it.

Text rules: no breach seen that is certain. Doubtful: "Keep Rani Rudrama Devi alive" (goal) speaks of her death; elsewhere the game says "wounded" and "led from the field". "The Rani" without her full name stands in many messages and in the title "The Rani is led from the field" (rudrama.js:171). "1 rebels" is wrong English (rudrama.js:162).

Not seen: the endings "The lords have decided" and the one for an army that is too small; the halls of Mallikarjuna-nayaka and Machaya-nayaka.

### Fifteen Days (`warangal`)
Medium. Try 1: won at 8:00 with the lesser victory "The walls have held". (No second try: the first win ends the tries.) At 6:40 the city was 11 seconds from falling.
Slow newcomer: **with luck**. Holding out is possible only if all men, the horsemen too, are thrown at the broken gate at once. The better victory (chase King Mahadeva) is hardly within reach on the first try.
Honest note: while looking up the first battle I had already seen, by accident, a few lines of the list of attacks of this one. I did not plan with them.

1. **The advice "train soldiers" cannot be followed.** (confusing) At 0:15 the message says "train soldiers in the barracks, the range and the stable before the first attack", but the city starts with 71 people and room for 70. Every order is refused: "No room for more people. Build houses." A house gives room for only 5; when I ordered two, only the last one was built and the first site stayed empty (js/missions/rudrama.js:230 for the message). *Idea:* start with room for 85, or say in the same message: "Build houses first".
2. **After a gate breaks, the city has a hole for the rest of the battle.** (unfair) The eastern gate fell at 3:40. My men won there, but nothing told me that the place stayed open; from 6:10 on the next attack walked in, up to 29 men. I did not try to build a new gate there. The clock "the city falls in 0:40" runs down while one's men are still on the way round the ditch (rudrama.js:189 and 264). *Idea:* a message after the fight: "The eastern gate is broken. Keep men there, or put villagers to it."
3. **Repairing a gate by click is hard.** (confusing) A click on the roof of the burning western gate sent my villagers through the gate to the outside, where they stood idle. The second click, on the door itself, worked. *Idea:* the whole picture of a building should count, and a hammer should show under the mouse.
4. **Horsemen who once leave the walls are at half speed for ever, and nobody says so.** (confusing) The hint says "keep the horsemen fresh"; I did not know what makes them tired. The only place it is written is the text of a single horseman. The panel went on counting "Horsemen kept for the last day: 17" though mine had been beyond the ditch (rudrama.js:286; that mine were among the tired ones is my guess from the code). *Idea:* a message the first time one crosses the ditch, and "fresh: 5, tired: 12" in the panel.
5. **"They have filled the ditch in the south!" at 5:44, and then "More men with baskets of earth in the south!"** at 5:50. (looks wrong) They came although nothing was left to fill (rudrama.js:242-245 tests this only for the storm, not for the basket men). *Idea:* leave that group out when the ditch is full.
6. **The ditch was filled too fast to stop.** (unfair) The panel first showed it at 27% (5:10) while the fight at the western gate was just over; it was full 34 seconds later. An army sent at once from the western gate arrived as the last basket was emptied. A message for the beginning of the work did come, at the same time as the fight in the west (rudrama.js:189, 245, 259). *Idea:* fill at two thirds of the speed.
7. **"South", "west", "east" are not where the player thinks.** (confusing) The western gate is at the upper left of the picture, the "south" is at the bottom, but there is also a gate at the lower left. I needed the small map each time. *Idea:* say "at the upper left gate" or show an arrow.
8. **The panel in the chase goes backwards and keeps old lines.** (small) "2 of 33 struck down" became "1 of 33". "Between the walls 3 of 10" stayed in red to the end though nobody was there any more (rudrama.js:263 is no longer reckoned in the chase, 282 and 297).
9. **"Open the gates! All horsemen, after them!" comes when it is already lost** (rudrama.js:275). (small) With 4 horsemen left one cannot catch 33. The battle then ends by itself about 45 seconds after the fifteenth day. That is good, for one does not wait long. *Idea:* with fewer than 8 horsemen, say plainly: "The walls have held. That is enough."

What the end sheet said: "Fresh horsemen on the last day would have made him hurry." (rudrama.js:300) True: I had thrown 17 horsemen into the gate at 4:50 and 6:20. It does not say that without them the city would have fallen, nor that riders who had been outside were tired.

What was good: the message for each attack comes early enough to look there; the days pass quickly; the number of enemies between the walls with the clock is clear and exciting; the last minute was the best moment of the first two battles.

Text rules: no certain breach seen. Doubtful: "the city falls in 0:40" (a place, not a person); "he did not like to kill a woman" in the truth part is history and speaks of her death only as something that did not happen.

Not seen: the sheets "Between the walls" and "The Rani is led from the wall"; the better victory "King Mahadeva rides home"; the attack over the filled ditch on the south wall.

### The Old Queen (`chandupatla`)
Medium. Try 1: won at 8:20, "Evening". 34 soldiers still stood (at least 10 were needed), 22 men lost, 8 had run away.
Slow newcomer: **yes**, in the first or second try. I gave about ten orders in eight minutes. The only hard step is the road to Warangal.
Honest note: while looking up the second battle I had already seen, by accident, the comment about "soldiers who can see her" and the list of attacks of this one. I played by the story and the hint, but I was not quite as blind as a real newcomer.

1. **The victory text does not fit what happened.** (looks wrong) I held the camp to the last second, Amba-deva's horsemen were beaten, 34 men stood around the Rani. The sheet says: "It was evening. The camp was lost, but the Rani's grandson had the kingdom, and he had time." There is only this one text for every win (js/missions/rudrama.js:405). The player reads: all that holding was for nothing. *Idea:* a second text when 20 or more still stand, for example: "It was evening. The camp still stood, and the messenger was far away."
2. **The two tasks pull against each other, and nobody says what to do about it.** (confusing) The riders on the road stand just outside the Rani's ring. I sent all 8 horsemen: they struck down 5 of the 6 riders and then ran away, all that were left of them, before I could give two more orders (2:26 sent, 2:38 "The men on the road are running", 2:47 all gone). A pressed man holds only 14.5 seconds without her, and half of that when he is wounded (rudrama.js:315). The answer is to carry the Rani herself, or the general, a little to the north. The first message that says so ("The left side is giving way. Go there, and they will turn round.") came at 2:54, after the horsemen were gone, and it is about the other side. *Idea:* when the riders shut the road: "Carry the Rani a little to the north, then her men there will stand."
3. **"Bring the messenger to the road to Warangal" stands in the panel from the first second, but he will not go before 2:30.** (confusing) Until then one looks for him and does not find him among the small pictures. (rudrama.js:372 and 398) *Idea:* write "The letter is being written: 2:20" until then.
4. **The third line of the panel reads oddly.** (confusing) "No soldier near the Rani runs away: 64 stand (least 10), 0 have run". It is a rule and a number in one, and it turns red with 53 men standing. *Idea:* "Soldiers who stand: 53 (at least 10). Near the Rani nobody runs."
5. **The ring of the general is not explained.** (small) A second white ring goes with Mallikarjuna-nayaka. I found out only from the text of his picture. *Idea:* say it once: "Men near Mallikarjuna-nayaka do not run either."
6. **The general leaves his place by himself.** (small) At 6:17 he and a third of the men stood far to the right, out of sight of the Rani, because they had followed an enemy. It cost some men who ran. *Idea:* let men inside the ring go back into it when the fight is over.
7. **Riders for the messenger come out of nowhere** ("Riders from behind the village!", rudrama.js:375) when he is almost there. (small) With men on the road he got through at 3:15, so it was exciting, not unfair. After that, nearly five minutes are only waiting and holding.
8. **Attacks from the right and left have no words.** (small) Only "Your people are under attack". The front, the riders and Amba-deva himself are announced.

There was no defeat, so there is no defeat sheet to compare. From the code: "The camp is empty" and "The road is shut" name the true cause in both cases. One gap: if evening comes and the messenger is still in the camp, the sheet says he "did not get through", which is right.

What was good: the white ring around the Rani explains the whole battle at one look; "They have seen the Rani. They turn round and stand." is the best message of the three battles; the light fades towards evening; I saw nobody strike at her, and no text shows her as beaten.

Text rules: messages and goals are clean. For the owner to decide: the truth part says that she "had died", that Amba-deva's men "killed them", and "killing an old woman would have shamed him" (rudrama.js:329). It is history, outside title, goal and message, but it is the plainest telling of her death in the game. The general is "Mallikarjuna" without his title in one message ("Mallikarjuna asks the Rani once more to go", rudrama.js:322), and "the Rani" stands without her name in most messages and in both defeat texts. "1 riders hold it" is wrong English (rudrama.js:398).

Not seen: both defeats; what happens when the general is wounded; what happens when the messenger is caught.

## Samrat Skandagupta

### A Night on the Bare Earth (`bareearth`)
Medium. Try 1: **won at 8:21** ("Earth on the prince's clothes"), 79 enemies beaten, 29 of ours lost. No defeat, so no defeat sheet was seen.
Slow newcomer: **yes**. One order for each fire was enough. All eight fires and the elephants were done at 3:46, with 2:43 to spare. The prince was down to 43% of his health when he was pulled out; a player who overlooks that one message could lose him.

1. **Long empty wait.** (small) After the eighth fire at 3:46 there is nothing to do until first light at 6:29. A single message says that the men should rest; after it, 2½ minutes of dark, still land. A slower player waits less, so it is fair, but the quick one is punished. `js/missions/skandagupta.js:75` (message `rest`) and `DAWN` in the same file. *Idea:* when all eight fires are gathered and the army stands still in the dark, bring first light forward to about 45 seconds away, or offer a button "Rest until first light".
2. **The leader's part in it is not told.** (confusing) The enemy ran at 8:14 with about 50 of 93 men still there. The code says why: the camp gives up at 30% of its men, but already at 55% if its leader is dead (`js/missions/skandagupta.js:113`). The goal shows only "93 men". Beating the leader is the best plan and no text mentions him. *Idea:* at first light add "Their leader sits by the middle fire. Without him they will run."
3. **The prince fights in the front row if everybody is sent.** (small) The button Army takes him along. He fell from 100% to 47% in 40 seconds, and the warning came at 50%. There was time to save him. `js/missions/skandagupta.js:74`. *Idea:* say it once before the attack: "Keep the prince behind the shields."
4. **The enemy's false fire is marked too late.** (small) "Careful, that fire is not ours!" came when the army was almost on it, on the straight way from the elephants to the next fire. The fight there was light. `js/missions/skandagupta.js:92`. *Idea:* give the warning a little earlier (from 20 steps instead of 15).

Good: the marks on the small map show every fire; each fire tells how many are left; "First light is still far off. Let the men rest ..., well away from the camp" is exactly the help that is needed; the fight at sunrise looks fine.

Owner's text rules: "Prince of the Guptas. If he falls, all is lost." in the prince's panel uses "falls" for the legend (`js/data.js:1436`). "His father the emperor was dead or dying" (`js/missions/skandagupta.js:58`) is about the father, and gives him no name or title. Otherwise none.

Not seen: the enemy awake and in ranks, an attack in the dark, every defeat sheet.

### The Grain of the Empire (`granaries`)
Medium. Try 1: **lost at 7:20**, sheet "The grain is burning" (4 storehouses saved, then the great one burnt). Try 2: **won at 7:45**, "The riders go home hungry", but only just: 5 soldiers were left, 65 lost, and the great storehouse burnt again.
Slow newcomer: **with luck**. The part with the carts is kind. The last fight is hard, and a newcomer who has saved exactly four storehouses loses it at one stroke.

1. **Saving four is not enough, and nobody says so.** (stops play) The goal says "Save four of six storehouses". At 3:34 it was reached: "4 behind walls, 2 lost". But the great storehouse in the town counts as one of those four and can still burn. In both tries it burnt at 7:20, half a minute after the riders came in sight. With two already lost, that is the end at once. `js/missions/skandagupta.js:190` (counted from the start), `:248` (third loss ends the battle). *Idea:* when the carts are in, say "The great storehouse inside the walls can still burn. Guard it!", mark it on the small map, and tell the player that a fifth storehouse is a spare one.
2. **What the defeat sheet said, and the real cause.** It said: "Leave the riders alone and guard the grain." I had done exactly that: nobody followed the riders. The real cause was that 63 soldiers stood in the wrong part of the yard, not before the great storehouse, when 73 riders came through one opening; the archers were ridden down. *Idea:* another ending for the case when the great storehouse burns in the last attack: "The great storehouse burnt behind its own walls. Put the spearmen before it, and train more of them." (`js/missions/skandagupta.js:317`)
3. **Nobody says where the last attack aims or when it comes.** (confusing) From 3:34 to 6:50 there is no clock and no word, over three minutes. Then "They are coming to the storehouse, all of them at once." and 12 seconds later they are at the wall. Six storehouses have been in the talk until then, so "the storehouse" is not clear. In both tries they came through the north-eastern opening; no mark showed it. `js/missions/skandagupta.js:162`, times at `:282`. *Idea:* a clock in the goal ("They come in 2:10") and a red ring round the great storehouse from the moment the carts are in.
4. **"Archers on the wall!" cannot be obeyed.** (confusing) I found no way to put men on the wall. A right click sends archers into a tower, but only some fitted in and others stayed outside it. `js/missions/skandagupta.js:162`. *Idea:* "Archers into the towers! Spearmen into the opening!"
5. **The hint sends the money to the wrong men.** (confusing) "wait for them there with archers" made me train 16 archers in try 1. That used the wood (900) up, and later there was food but no wood. In try 2, with some 23 more spearmen instead, it was enough. Archers did little in the yard. *Idea:* add spearmen to the hint: "... with spearmen in the openings and archers behind them."
6. **The goal bar is red when the goal is reached.** (looks wrong) "4 behind walls, 2 lost" shows a full bar in red, as if it were a fault. `js/missions/skandagupta.js:304`. *Idea:* keep the bar gold and make only "2 lost" red.
7. **The north-western storehouse cannot really be saved.** (small) The riders are already there at 0:04. That is fair, but only one text hints at it. *Idea:* "The north-west is lost. Save the others."
8. **A rice field is selected when one clicks for nothing.** (small) To let go of a building I clicked on the land and often hit a field or a house.

Good: soldiers go along with their carts by themselves; the list of storehouses with loading bars is the best help in the battle; "Soldiers who stand by a full storehouse load its carts. Eight men are quickest." is clear and comes in time; the villagers and stores in the town are explained.

Owner's text rules: "Emperor of the Guptas. If he falls, all is lost." (`js/data.js:1442`, and again in `:1443`); the same for the prince (`js/data.js:1436`, `:1437`). The ending text says "Leave the riders alone and guard the grain" (an order to the player inside an ending; allowed only if advice counts as a hint).

Not seen: a cart robbed, lancers behind a false flight, Samrat Skandagupta wounded.

## King Yashodharman

### The Elephants of Toramana (`risthal`)
Medium. Try 1: **lost at 5:27**, "Too few are left" (3 elephants taken, 0 home). Try 2: **lost at 6:27**, "Too few are left" (3 of 4 home). Try 3: **won at 7:44**, "The elephants of Malwa" (39 lost, 18 left).
Slow newcomer: **with luck**, and hardly on the first try. Everything hangs on one trick (fight among the trees), and its best explanation came only in try 3.

1. **The trick with the trees is told too late and only to those who already do it.** (stops play) The hint says "Drive the riders away from the elephants first". So I marched to the riders over open land; 57 men lost to 18 riders at a time. "Their riders are fast. Stay among the trees!" comes when the arrows already fly. The really good message, "The riders will not come among the trees by themselves. Show them a few horsemen, and ride back.", comes only if ten men already stand in a grove after 0:50. With it the first troop was beaten for about 5 men. `js/missions/yashodharman.js:120`, hint in the same battle. *Idea:* put it into the hint: "Hide the army among the trees, lure the riders there with a few horsemen, then surround the elephants."
2. **The light circles on the small map are not explained.** (confusing) There are five: four groves and the cane field at home, all alike. I took a grove for the goal and the goal for a meadow. *Idea:* name them on the land ("Grove", "Home"), or give home its own colour.
3. **Nobody says that a taken elephant goes home by itself, but only with men beside it.** (stops play) In try 1 I took all three at 1:45 and then sent the army ahead to the camp, as the hint "lead them home" suggests. The elephants stood still for a minute and a half, without a word. They can be selected and get the soldiers' orders, but obey none. The first message is "The riders have taken an elephant back. Do not leave one alone on the road.", and that is too late. In fact idle men walk along by themselves, and three are enough (`js/missions/yashodharman.js:25`, `:111`, `:112`). *Idea:* when the first driver climbs down: "The elephant walks home by itself while three men stay beside it. Leave them where they are." And after 5 seconds alone: "The elephant has stopped. Send men to it."
4. **What the defeat sheet said, and whether it was the real cause.** "Toramana had kept his elephants, and King Prakashadharma had lost his army. Get the riders away first, and be patient." Half right. In try 2 the first half was wrong: three of his elephants stood in our cane field. The real causes: in try 1 I left the elephants alone and was caught between two parts of the column; in try 2 my own men ran after the riders over the open land, a few at a time. The word "trees" is missing. `js/missions/yashodharman.js:192`. *Idea:* "The riders cannot be caught in the open. Fight them among the trees, and call the men back when they run after them." Use another first sentence when elephants are already home.
5. **Our men run after the riders by themselves.** (unfair) Each time the army stood together in the open, it was spread over the whole picture 15 seconds later, and died in small groups. A slow newcomer cannot call them back fast enough. *Idea:* let men near a grove or an elephant stop after a few steps.
6. **The second part comes while the first elephants are still on the road.** (unfair) Always at 3:21; the road home needs about 80 to 100 seconds. In tries 2 and 3 the elephants were on their way then. *Idea:* wait for 30 seconds more, or until the first one is home.
7. **It is won with "3 of 4".** (looks wrong) The last elephants were taken but still on the road when Toramana rode away and the victory sheet came. The goal still said "Elephants home: 3 of 4". *Idea:* say "The road is free. The last ones will follow by themselves." (`js/missions/yashodharman.js:155` counts taken elephants, the goal counts those at home.)
8. **Thick dust hides the elephants.** (looks wrong) The dust of the column stays while it stands still, just where one must see who stands round the elephants. *Idea:* no dust while the column rests.
9. "Still with Toramana: 0" is red although it is good news. (small)

Good: the picture of the ring that closes, with its bar; elephants that cannot be harmed; the message "Show them a few horsemen, and ride back."

Owner's text rules: In goals and messages "Toramana" stands without his title ("Still with Toramana", "Leave Toramana for now", "Toramana is leaving", `js/missions/yashodharman.js:161`), while the story says "King Toramana". The button strip shows only "Prakashadharma". Otherwise none.

Not seen: frightened elephants, King Prakashadharma wounded, "Toramana keeps his elephants".

### Three Friends and One Enemy (`sondani`)
Medium. Try 1: **won at 7:54**, "Mihirakula bows" (77 enemies beaten, 38 lost, 42 left). No defeat, so no defeat sheet was seen.
Slow newcomer: **yes**. About ten orders were enough. All three wishes were kept at 1:11, all were ready at about 7:02, and more than five minutes were left before the rain.

1. **"The right" is not on the right of the picture.** (confusing) The enemy stands in the east, so the right of the line is at the bottom of the picture and the left at the top. No text says it. Only the ring on the small map and the message "King Yashodharman's own men are standing there" (0:28) help. *Idea:* "wants the right: the lower ring on the small map".
2. **The second wish has two halves, and the second half comes only when the first is done.** (small) I took my men away from the right; then came "The second ally will not leave the left open. Send some of the king's own men there" (`js/missions/yashodharman.js:264`). It is a good message, but it came as a surprise. *Idea:* say both at once: "Change places with the second ally: his men to the right, the king's own men to the left."
3. **Own men and allies look the same.** (confusing) All wear red and stand mixed near the tents. The button Army shows "80 soldiers" and counts them all, the allies too. One cannot see which men count as "the king's own men". *Idea:* another colour or a small flag for each ally, and own men only under the button Army.
4. **After "Now, together!" the wish of the first ally still looks urgent.** (confusing) The goal shows "Villages: 0 of 4 men, 1:44 left" in red during the whole last attack. In fact nobody goes home any more once the attack has begun (`js/missions/yashodharman.js:268` and `:269`). A careful player would send men back and lose time. *Idea:* change it to "First ally: he is attacking".
5. **The guard at the villages ran away after the riders.** (confusing) At the second ride round the south the goal fell from 6 men to 0 of 4 in five seconds, yet hardly a man was lost (63 to 62 soldiers). So the men had left the ring, most likely behind the riders (guess), and nobody said so; the only message was the general "Your people are under attack". The ring is small (`js/missions/yashodharman.js:262`). The warning "Riders are going round the south" came 14 seconds earlier, which is good. *Idea:* let the guard walk back into the ring by itself, or say: "The guard has left the villages. Send the men back."
6. **Long quiet waits.** (small) From 1:50 to 3:18 and from 4:20 to 5:11 there is nothing to do. The bars show the progress, so it is not unclear, only slow.
7. **King Mihirakula bows at 68%.** (looks wrong) The goal "Drive Mihirakula away (68%)" makes one expect to fight until 0%. In fact he gives up when only three of his camp guards are left and our men are near (`js/missions/yashodharman.js:300`), or at 30% (`js/data.js:397`). *Idea:* show the guards instead: "Mihirakula's guards: 9".
8. **The clock of the first ally may lie.** (read in the code only) The goal showed "0 of 4 men, 1:52 left". But when riders are among the villages and no guard is there, he goes home after about 20 seconds (`js/missions/yashodharman.js:207`, `:269`). *Idea:* show the shorter clock then.

Good: this is the clearest of the four battles. Each ally has his own line with a bar and a clock; every wish is told in words and marked with a ring that turns from red to white; the three allies attack by themselves.

Owner's text rules: "Mihirakula" stands without his title in goals, messages and the victory text ("Drive Mihirakula away", "Mihirakula is bowing his head", "Mihirakula had bowed before King Yashodharman", `js/missions/yashodharman.js:315`, `:298`, `:321`), but as "King Mihirakula" in the story and in one defeat text (`:324`). The defeat texts end with advice to the player ("Ask each of them what he wants, and do not forget it.", read in the code only). No text says that a legend has died.

Not seen: an ally going home, the rain, King Yashodharman wounded.

## Emperor Rajendra Chola

### A Jar of Water (`ganges`)
Level Standard. Try 1: lost at 6:12, sheet "Too few came back" (30 men left, 31 needed). Try 2: won at 6:56, sheet "One jar of water" (33 men left, so only two men to spare).
Slow newcomer: with luck. The way is easy to learn from one defeat, but the last part of the road home eats men without saying why.

1. **The later riders from Bengal come without a word.** Only the first of four groups is announced. The next ones come every 50 seconds. In try 2 the column lost ten men between 5:24 and 5:51, at the village at the fork, and the only message was "Your people are under attack". I could not tell who it was. From 5:24 to the end 17 of 50 men went. `js/missions/rajendra_ganges.js:97` (the message stands behind `T.chase === 1`; four groups: line 18). *Idea:* a short message for each group ("More riders from Bengal, from the north!"), and say how many are still to come or that it was the last.
2. **The first defeat sheet is only half the truth.** It said: "No king on the way had to be beaten: go round them." The fight with King Indraratha at the ford did cost 11 men. But the ambush in the forest before it cost 16 men and both grain carts, because the army had run ahead of the carts, and the last men fell to the riders from Bengal. `js/missions/rajendra_ganges.js:136`. *Idea:* count where the men were lost (forest, king, riders) and name the biggest; if both grain carts are gone, say "the army marched too fast for its carts".
3. **The warning about King Indraratha comes too late.** It waits for the jar to come near the fork, not for the army. In try 1 the army had bought grain, waited, and was already on the way to the ford when it came (1:24); 13 seconds later the fight began. `js/missions/rajendra_ganges.js:74`. The villagers' message just before ("They say where King Indraratha stands") only makes a short sign on the small map; I looked a little later and nothing was there. `:112`. *Idea:* give the warning when the general or the jar comes near the fork, and leave a lasting mark on the small map where the king stands.
4. **One click on "Army" and one far march is the natural first order, and it is punished at once.** The men are at the village in 12 seconds and the carts are alone in the forest. The message "Halt and wait for it!" came at 0:21, when the carts were already being robbed; at 0:24 the first grain cart was gone, at 0:27 the second. The first hint ("Do not march faster than they roll") is on the screen from the start, but nothing shows how slow they are. `js/missions/rajendra_ganges.js:84` (silent for the first 20 seconds), `:59`. *Idea:* let the message come from 8 seconds on, or let the whole column walk at the speed of the carts when the general is in the selection.
5. **The wrong enemy is named.** In try 1 at 5:17 riders from Bengal stood at the jar, near the Ganges, and the message said "Men of the forest are at the jar". `js/missions/rajendra_ganges.js:58`. *Idea:* "Enemies are at the jar", or name them by their kind.
6. **The boy's news comes after the choice.** "The king with the elephants has gone over to the forest road" comes 14 seconds after the jar is full. By then the army is marching home. In try 1 I had already gone the old road and had to turn round. `js/missions/rajendra_ganges.js:94`. *Idea:* give it 2 or 3 seconds after the jar is full. Also say that a small guard is left at the ford on the coast (line 91); I met it unwarned.
7. **Small: a message that says the opposite of the button.** "The villages have hidden their grain. Buy it, and they will tell you the way." stands next to a button "Take their grain (villages ahead will hide theirs)". A newcomer reads that the grain is hidden already. `js/missions/rajendra_ganges.js:65`. *Idea:* "The village has grain. Buy it, and they will tell you the way."

Good: the rings on the small map (villages, two places on the bank, the camp on the way home) made the goal clear all the time. The line "wait for it" in the goal panel is very useful. Once the army goes in short legs, the way out is calm and pleasant.

Text rules: no clear breach seen. Doubtful: "the king with the elephants" for King Indraratha without his name and title (`js/missions/rajendra_ganges.js:94`), and "Smoke from the emperor’s camp" without the full title (`:100`).

Not seen: hunger, taking the grain by force, the eastern place on the bank, a meeting with King Mahipala, the defeats "The jar is lost" and "General Araiyan Rajarajan is wounded", the forest road on the way home.

### The War Gate (`srivijaya`)
Level Standard. Try 1: lost at 4:41, sheet "Too few ships are left" (2 of 5 left, 3 needed). Try 2: won at 7:56, sheet "The gate is in the ship" (all 5 ships, 25 men left, 27 seconds before the end).
Slow newcomer: with luck. The first try will often be lost over the ships. After that the plan is clear, but the time is short: any longer stop with the gate would have lost it.

1. **"Leave a guard here" is said once, for nine seconds, in the first moments.** It comes at 0:03, under the hint, just when the newcomer clicks "Army" and marches off with everybody. I did so and lost by it. I did not see the message in try 1 at all: I had paused the game, and messages go on running out while the game stands still. The hint and the story do not speak of a guard. The goal says only "Keep the ships: 5 of 5, at least 3", which sounds like something for later. `js/missions/rajendra_sea.js:56`, `:27` (hint), `:125` (goal); the nine seconds: `js/main.js:221`, `js/ui.js:124`. *Idea:* write it in the goal: "Keep the ships: 5 of 5, at least 3; 0 men on guard", red while there are none. And stop the clock of the messages while the game is paused.
2. **The defeat sheet was right.** "Leave a strong guard on the bank before the others go to the palace" was the real cause and helped at once in try 2. "Strong" is vague: 22 men (14 with swords, 8 with spears) kept all five ships, but only about two or three of them were alive after the third or fourth attack. `js/missions/rajendra_sea.js:132`. *Idea:* say "about twenty men".
3. **The attacks on the ships are announced only once.** "Men with torches are running along the bank" comes for the first group. New groups come every 72 seconds, each a little stronger later, with only "Your buildings are under attack". `js/missions/rajendra_sea.js:111` (group size `:19`, time `:16`). In try 1 the message came at 2:55, the first ship burnt at 3:41, the next at 4:19 and 4:41. From the palace nobody can be back in time. *Idea:* a short message for each group.
4. **The gate stands still if the men walk at their own speed.** I sent the men ahead towards the ships as a newcomer would. They left the gate behind at once, and it stopped after four seconds. A right click on the gate brings the men to it, but they do not go on with it. So one must give a new short order every 10 to 12 seconds for about three minutes. With the short time left this is tiring. The words are clear, though ("It moves only while four soldiers walk beside it"). `js/missions/rajendra_sea.js:101`–`102`. *Idea:* let men who are sent to the gate with a right click walk beside it until they get another order.
5. **How much time is needed is not known until too late.** From the alarm there are 6:45. The guard, the work on the gate (2:20 with ten men or more) and the way back took me 6:17, with about 25 seconds wasted. Nothing says that the way back alone takes over three minutes. `js/missions/rajendra_sea.js:16`. *Idea:* when the gate lies on its rollers, say "The way to the ships takes about three minutes".
6. **"38 at work" is not true.** Only ten men count; the others could guard. The goal shows all who stand near. `js/missions/rajendra_sea.js:92`, `:123`. *Idea:* "10 at work (that is enough), 28 free to fight".
7. **The guard at the ships walks away.** They follow the beaten enemy along the bank into the harbour (seen at 3:37 and 4:31) and were lost there one by one. I tried once to call them back, but my click hit a tree and took it as the selection, so I cannot say if they would have stayed. `js/missions/rajendra_sea.js:114` (sends them out; nothing brings them back). *Idea:* let men who stood within the ring of the ships go back there after the fight.
8. **Small:** at 1:41 and 1:46 the warning "The red ring ahead is the ground of a monastery" came in the middle of the fight at the gate, though nobody was going there: the gate stands close to it. `js/missions/rajendra_sea.js:60`. *Idea:* a smaller distance for the warning.

Good: the three rings of the dark way are excellent. Both times I came to the palace unseen at the first go, in about 1:40. The countdown, the rings at the gate and at the ships, and the message about the blocked road are clear. The ending is honest and good.

Text rules: no clear breach seen. Doubtful: "Keep the Commander of the Fleet alive" (`js/missions/rajendra_sea.js:125`), where the other texts say "wounded"; *Idea:* "Protect the Commander of the Fleet". Also "the emperor sailed with his ships" without the full title (`:28`), but the full title stands a few lines above it.

Not seen: the alarm by a watch fire, by the harbour or by daylight, an armed palace with elephants, soldiers on the ground of the monastery, the river closed, and the defeats "The gate is theirs again", "Too few are left" and "The Commander of the Fleet is wounded".

---

# Part 2. Were the earlier findings taken?

Checked on 26 December 2026 by searching every criticised sentence of `REVIEW-new-battles.md` and `REVIEW-tipu.md` in `claude/build-rudrama` (`584c20f`), `claude/build-chola` (`4da5fd4`), `claude/build-lachit` (`e548d55`) and `docs/writing/tipu` on `claude/wizardly-curie-rkbddg` (`e682170`).

**Nearly everything was taken, and taken well.** Chandupatla stands on the right ground now, no ending of the new battles that the game shows tells a legend as fallen, and the hard sentences about Tipu Sultan have their other side beside them. Only the points below are still open.

## Tipu Sultan (`docs/writing/tipu/`)

| Where | It says now | What is wrong | Better |
|---|---|---|---|
| `tipu.json:281`, goal of Sathyamangalam | “Take four of his **six** guns before General Medows arrives” | He had eleven and lost six. The truth text of the same battle says so: the game contradicts itself | “Take four of his guns before General Medows arrives” |
| `tipu.json:227`, `won` of The River in Flood | “The river had not stopped him, and by morning the allied camp was empty.” | The truth text now says rightly that six weeks lay between. Here it is still one night | “The river had not stopped him. Six weeks later the allies’ camp stood empty one morning, and Savanur opened its gates.” |
| The same battle, truth | – | Nobody tells the player that the game joins the two nights | Add: “The game puts into one night what took six weeks.” |
| `tipu.json:427`, message of The Bound Hedge | “The western column has lost its way among the ravines.” | It lost its way in the dark, through a muddled order | “The western column has lost its way in the dark.” |
| `campaign.md:157`, also `doubts.md:25` and `:100` | Annagudi at 11.00 N, 79.40 E, “a guess” | The place was found | 11.035 N, 79.427 E (Anaikudi) |
| `campaign.md:20` and `:155`, `doubts.md:24` and `:121` | “16 to 18 February 1782” | `tipu.json` already has the 17th and 18th | “17 and 18 February 1782” |
| `pronunciation.md:84` | Annagudi: “UN-nuh-goo-dee” | The village is called Anaikudi today | AA-nai-koo-dee; ask a Tamil speaker |
| `pronunciation.md:116` | Cheyur: “CHAY-yoor” | Today’s Sevur | SAY-voor; ask a Tamil speaker |
| `figures.md:45` | Monsieur Lally, “an officer from Savoy” | Not found in any book | “a French officer” |
| `campaign.md:287` and `:306` | the drawbridge that he had raised | No old book tells it. The truth text left it out; the plan should too | cut |
| `campaign.md:44` | “take four of his six guns” | as above | “take four of his guns” |
| `bednore.json:29` (spare battle) | General Matthews “met it on open ground before the town and lost about 500 of his 1,600 men within minutes” | The books put the fight at the long outer lines of the town | “The Company’s men stood behind the long outer lines of the town. These were stormed, and they went back to the fort with heavy loss.” |

The two sentences of `tipu.json` that speak of guns are worth mending first: they are spoken.

## Rani Rudrama Devi, Samrat Skandagupta, King Yashodharman (`claude/build-rudrama`)

| Where | It says now | Better |
|---|---|---|
| `js/missions/yashodharman.js:315`, `yashodharman.json:149`, goal line | “Drive Mihirakula away (100%)” | Drive King Mihirakula away |
| `js/missions/yashodharman.js:177`, goal line | “Drive Toramana away” | Drive King Toramana away |
| `js/missions/yashodharman.js:82`, `:145`, `:155`, `:156`, `:161`, `:190`, `:192`, messages and endings | “Toramana” alone | King Toramana |
| `js/missions/yashodharman.js:298` and `:321` | “Mihirakula is bowing his head”, “Mihirakula bows” | King Mihirakula … |
| `js/missions/skandagupta.js:142`, `skandagupta.json:61` | “… and the prince had too few men.” | … and Prince Skandagupta had too few men. |
| `docs/places/orugallu.md:11` | “Janniga-deva, chief of the Kayasthas until 1272” | until about 1270. Line 39 of the same file has it right |
| `docs/campaigns.md:922` | “about 1268 to 1270” | “the 1260s”, as in the game |
| `docs/campaigns.md:923` | “Ambadeva”, “about seventy” | “Amba-deva”, “about eighty” (after the historian Sastry) |

## The Chola battles (`claude/build-chola`)

| Where | It says now | Better |
|---|---|---|
| `rajendra.json:44` | “The emperor has fallen” | Take it out. The game itself shows “Emperor Rajendra Chola is wounded”; the old line would be recorded by mistake |
| `rajendra.json:247` | “The commander has fallen” | The same |
| `rajaraja.json:234`, “unsure” | “the inscription names Rajendra as the leader” | “The inscription gives a row of titles. The first translator took them for Emperor Rajaraja Chola, others for Prince Rajendra Chola.” |

This branch is older than the others: it does not have the repair of the frozen picture (`a78c69a` on the main branch), nor the new mouse, nor `tools/serve.py`. It should be brought up to date before anybody judges it again.

## Lachit Borphukan and Varkala (`claude/build-lachit`)

All points of history and all endings are mended. One is left and is known to the builder: the bank of earth is still called “Palisade” in the game (`docs/places/earthwall.md:87`). This branch, too, does not have the repair of the frozen picture yet, and walls are hit in all these battles.

---

# Part 3. Colachel and Kayamkulam

Read on 26 December 2026 in `claude/build-lachit` at `e548d55`: story, hint, goals, messages, endings, truth, the cards in `js/data.js` and the two place files. Compared above all with Mark de Lannoy’s book of 1997, which the builder used too. It was searched, and its passages about both sieges were read again. **Neither battle was played by me.**

## The short answer

1. **Two corners of the fort did not fall “when their own guns fired”.** They fell under the **weight** of nine guns that had just been put on them. The story is spoken: mend it before recording.
2. **The open battle of Kayamkulam is invented, and the player is not told.** The place file says that “the chapter’s text” says so. It does not: only the list “unsure” does, and no player sees that.
3. **The card of De Lannoy says that he “was taken at Colachel”. The truth text says that he was not.**
4. **“Its people belonged to Travancore”** is the wrong word for people, and what was done to them is left out.
5. The player is never the person, nobody lies dead, the titles are right, and the church is treated with great care.

## Colachel (`colachel`)

| Claim | Verdict | What the book says |
|---|---|---|
| “two corners fell down when their own guns fired” (story) | **Wrong** | 18 April: “when nine pieces of artillery were put on them, they collapsed … under the weight of the artillery”. The place file has it right |
| A fort of earth, brick and palm trunks; no lock on the gate | Right | Three bastions of mud, one of brick; no lock to be had in April |
| Commander Rijtel with three hundred men | Right | 250 Europeans and 50 lascorins |
| The fishermen were asked, and at first nobody came | Right | They feared the king’s anger. Later the Dutch decided to hire 400 |
| The monsoon, and the big ships gone | Right | Captain Hackert sailed on 3 May with nearly all the rice and powder |
| Batteries on the beach, south and east | Right | Letter of 25 June |
| “A mail boat! The fishermen have tipped it over.” | **Better than the builder claims** | After 15 July the postal boat with the interpreter was “wrecked on the beach because of treason of the mukkuvas”, the fishermen. This is recorded, not legend |
| The siege cost Travancore thousands of men | Right as reported | Say “by a Dutch letter” |
| Rijtel died on 2 August | Right, nearly | Wounded on the 2nd, died shortly afterwards |
| On the 9th a shot hit the powder in the church; the food burnt | Right | Between four and five in the afternoon |
| On the 12th the Dutch signed; promised a free march, and made prisoners | Right | |
| De Lannoy had deserted at Kanyakumari on 2 August and called on the fort to give up | Right | |
| He died in 1777 | Right | 1 June 1777 |
| “India remembers the 10th” | Right | [Wikipedia](https://en.wikipedia.org/wiki/Eustachius_De_Lannoy) gives 10 August for the new calendar and 31 July for the old one. So Menon’s “31 July” in the place file is **the same tradition**, not another date |
| The Dutch march out towards Padmanabhapuram | **Ours, and not said** | They were shut in. What did happen: on 7 August about 400 Dutch soldiers came from Kanyakumari, broke through the lines near Cobolon and turned back |
| Boats with rice all through the siege | **Ours, and not said** | The headman of the boats refused to sail for any money |
| Left out | – | A German officer, Duijvenschot, and 22 other deserters helped the besiegers; smallpox was in the camp |

| Where | It says | Better |
|---|---|---|
| Story | “two corners fell down when their own guns fired” | two corners fell down under the weight of their own guns |
| Truth, one sentence to add | – | “The boats and the marches out of the gate are ours. The mail boat is not: the fishermen did let it run ashore.” |
| `js/data.js`, De Lannoy | “was taken at Colachel and stayed” | came over from the Dutch in 1741 and stayed |
| Message | “The church on the beach belongs to the fishermen.” | The church inside the fort belongs to the fishermen. (On the map, and on its own card, it stands inside the works) |
| Message | “Too many are through.” | Too many Dutch soldiers are through. |
| Message | “A few more on the road, and nothing stands between them and Padmanabhapuram.” | If a few more get through, the road to Padmanabhapuram is open. |
| Message | “Without guns the long roof stands for ever.” | Without guns nobody can hit the long roof. |
| Message | “The others hold the trench” | Good, keep |
| Hint | “ask the fishermen which roof covers the powder” | Good, keep |

**Places.** Colachel town on OpenStreetMap lies at 8.1753 N, 77.2519 E, inside the ground of the fort: good. That the fort’s exact spot is a guess is said openly.

**Holy ground.** The church cannot be aimed at, no way leads past it, and the place file tells honestly that the powder really lay in it and that the Dutch had shot at it. This is the best handling of a holy place in all the battles that I have read.

## Kayamkulam (`kayamkulam`)

| Claim | Verdict | What the book says |
|---|---|---|
| Achyuta Variyar held Kollam | Right | With 3,000 men, “valiantly” |
| The attack failed, and Travancore reportedly lost 6,000 men | Right | June and July 1742 |
| Peace in September 1742, with a promise of money | Right | 25 September: 60,000 Quilon panam and an elephant |
| De Lannoy drilled the guard | Right, with the doubt that “unsure” names | From the end of 1742, in three months. Before him Duijvenschot had drilled a thousand |
| In 1747 he brought guns; the lines fell on 10 October after half a year; Achyuta Variyar died | Right | |
| In 1753 the Dutch promised to help none of the Maharaja’s enemies | Right | Treaty of Mavelikara, 15 August 1753 |
| In 1750 he dedicated his kingdom to Padmanabha | Right | January 1750 |
| One great open battle against three lines | **Ours, and not said to the player** | A siege ended the war |
| The Raja watches and offers peace | **Ours, and not said** | He fled by night, twice. His name in the book is only that of his house, Desinganadu |
| “by force, bribes and prisons” | Right, but too short | In May 1742 all churches, temples and palaces in Kayamkulam were burnt and the trees cut down. In 1746 temples were plundered, and the people drove the Maharaja’s general back. The place file tells it; the player does not hear it |
| The drilled men are bare-chested Nairs (place file, list for the figures) | **Not so by the book** | The guard was “dressed and armed like Europeans”, later in **red uniforms**, and many were small farmers, not Nairs. Tell the figure artist |

| Where | It says | Better |
|---|---|---|
| Truth, to add near the start | – | “The open battle in the game is ours: the war ended with a siege.” |
| Truth, to add after “made peace …” | – | “In that war the Maharaja’s soldiers burnt temples, churches and palaces in Kayamkulam, and its people fled.” |
| `won` | “Now its people belonged to Travancore, and they had to be treated well.” | Now the Maharaja ruled its people too, and he owed them the same care as his own. |
| `lost`, the second one | “The men met the lines scattered, and too few stood together …” | The men were scattered when they met the lines, and too few stood together … |
| Message | “Stand twelve Nair swordsmen in the drill yard and leave them there.” | Put twelve Nair swordsmen in the drill yard and leave them there. |
| Message | “It stands in three lines before Krishnapuram and will not wait for ever.” | Kayamkulam’s army stands in three lines before Krishnapuram. It will soon march. |
| Message | “Nobody gets in today. The men are called back to save them.” | Nobody gets in today. The men are called back before more are hurt. |
| Heading | “The day is lost” | Good, keep |
| `docs/places/kayamkulam.md`, “Ours or guessed” | “The open battle is invented (as the chapter’s text says)” | True only after the truth text is mended |

**Places.** Krishnapuram palace is right to 10 m (OpenStreetMap 9.1503, 76.5088). The place file says clearly that 26 km are drawn on 13 tiles; the player is not told, and that is fine.

**Holy ground.** The temple of Krishnapuram and that of Oachira are named as no targets, not built, and no route passes there. Good.

## Could not be checked

- The Dutch papers themselves: I read what the book quotes.
- The course of the lines of Kollam, and the exact ground of the fort at Colachel.
- The local tale of the oars on the beach: I found no old source, and the text rightly calls it a tale.

## Sources

- Mark de Lannoy, *The Kulasekhara Perumals of Travancore* (1997), pages 86 to 104, 112 to 115, 121 to 125, 157 to 169: https://archive.org/details/2348448920908238
- V. Nagam Aiya, *Travancore State Manual* 1 (only searched): https://archive.org/details/travancorestate00aiyagoog
- https://en.wikipedia.org/wiki/Eustachius_De_Lannoy
- https://www.openstreetmap.org
- For part 2: the sources of `REVIEW-new-battles.md` and `REVIEW-tipu.md`; no new ones.
