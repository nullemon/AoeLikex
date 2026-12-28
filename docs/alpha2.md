# Second play test of Age of India

Version 88 (28 December), played with mouse and keyboard only in a hidden, silent window of 1366 x 768. Level Medium ("Standard") everywhere.

| Played | Result | Game time |
|---|---|---|
| Lesson "First steps" | done, 11 of 11 | about 6:30 |
| Open match, Ganges, against Kosala | **lost** | 46:32, to its end |
| Rani Durgavati, chapter 1 (Sultan Baz Bahadur) | **not decided** | stopped at 55:42 |
| Sultana Chand Bibi, chapter 1 (The Gap in the Wall) | **not decided** | stopped at 44:26 |
| Samrat Ashoka, chapter 1 (Kalinga) | **not decided** | stopped at 18:51 |

**Please keep in mind when reading**
- Only the open match was played to its end. The three campaign battles were stopped while they still went on.
- I am not a real newcomer. I have tested this game before.
- Up to three games ran side by side, and I looked at single pictures, not at a moving film. I react more slowly than a person. While I mended faults, the games went on without me. **Part of my defeats is my own fault**, and at Kalinga I left all villagers standing at the enemy's wall, where they were killed.
- The faults were found by playing. Only afterwards did I look into the code, to find causes and to mend.

## Faults, worst first

### 1. The war for the camps can hardly be won, and does not end. NOT mended: the owner should decide
- **Where:** Rani Durgavati 1, from 9:07 to 55:42. Sultana Chand Bibi 1, from 11:18 to 44:26.
- **What:** After a lost battle the war goes on for three camps. That is a good idea. But the main house of a camp hardly takes damage from men on foot. 37 men had cleared the main camp, and after one minute the main house stood at 95% (25:39 to 27:06). After 55 minutes it was at 30%, and I had broken 0 of 3. Elephants cannot be trained in this battle. In the fort I broke 1 of 3 camps.
- **Not only me:** the automatic test player (level Standard, 45 to 50 minutes a game) did not reach an end in any of 8 games: Rani Durgavati 1 two games, Kalinga two, The Gap in the Wall four (two of them on the version before my mends).
- **How to see it again:** lose the pass of Rani Durgavati, then attack the main camp with 35 men on foot.
- **How bad:** very bad. A normal player sits there for an hour, neither winning nor losing.
- **Best mend:** where a battle has no elephants or engines, the main house of a camp should take more damage from men on foot (three times as much, as a first try). Or: a camp counts as fallen when all its men are beaten and the player holds the place for a minute.

![27:06: the camp is empty, the house at 95%](alpha2/main-house.jpg)

### 2. Dead end: no villager, no food, and nobody says anything. MENDED
- **Where:** Kalinga, 11:43 to 17:02. It could happen in every battle with a village.
- **What:** All villagers were dead, 5 food was left, a villager costs 50. There were 680 wood and 680 gold, but nobody to build a Market. For five minutes nothing could be done, and there was no hint.
- **How to see it again:** use up all food, then lose all villagers before the battle is decided.
- **How bad:** very bad when it happens.
- **Mend:** the country people now bring 300 food, as they already did in the war for the camps. Checked in the same stuck game after loading it, and in eight battles. Nobody gets this help while a villager lives.

![12:38: nothing can be done](alpha2/no-villagers.jpg)
![After the mend: help comes](alpha2/help.jpg)

### 3. The Gap in the Wall: the masons never build. MENDED
- **Where:** Sultana Chand Bibi 1, 7:36: "The wall: 0 of 8 pieces".
- **What:** The goal says "Hold the gap while the masons build". There are no masons: the player's own villagers must be sent, and nobody says so. With no wall, the fort fell at 11:18.
- **How to see it again:** (before the mend) give the villagers other work and hold the gap.
- **How bad:** very bad. The battle could not be won by doing what it says.
- **Mend:** the six nearest villagers now go by themselves. If none is left, the game says so. Checked without any order: before 0 of 8 pieces, now 8 of 8 after about six minutes.

![7:36: 0 of 8 pieces](alpha2/masons.jpg)

### 4. A yard that trains nobody could be bought. MENDED
- **Where:** Rani Durgavati 1, 23:13. About 29 battles had this trap.
- **What:** The game advised "Elephants break buildings: take some along". I paid for an Elephant Yard. It trains nobody in this battle.
- **How to see it again:** (before the mend) build an Elephant Yard in that battle.
- **How bad:** bad. The dearest building, for nothing, on the game's own advice.
- **Mend:** such a yard is now barred ("Not in this battle"), and the advice comes only where elephants can be trained.

![An Elephant Yard without elephants](alpha2/elephant-yard.jpg)

### 5. Open match: hard for a newcomer on Medium. NOT mended: a question of balance
- **Where:** Ganges against Kosala.
- **What:** My three attacks with 22 to 24 men (11:46, 25:47, 32:21) each broke a few houses and were then beaten by horsemen. From about 33:00 a large army came, and 40 people became 1.
- **Also:** the line that says where Kosala lies disappears as soon as one enemy building has been seen. I searched in the dark from 8:00 to 14:00.
- **And:** from about 39:00 one villager and a burning hall were left. The match was lost, but went on for seven more minutes with nothing to do.
- **How bad:** middle. A more skilled player will manage; I also was away for part of it.
- **Best mend:** offer Easy for the first open match. Keep the line about the enemy until his main house has been seen. When hardly anybody is left, offer "Give up and see the result".

![46:32: the end page. It is clear, and the advice fits](alpha2/defeat.jpg)

### 6. Kalinga: 46 men are far too few, and the game says it late. NOT mended
- **Where:** Kalinga, 6:51 to 9:00.
- **What:** I began early with 46 soldiers, five of them elephants. Only at the river came "The city is stronger than this army". Two minutes later nearly all were dead.
- **How bad:** middle. The loss tells the true story of Kalinga well, but the warning should come before.
- **Best mend:** say it when the player presses "The army is ready", and give a number: "For this city about 70 soldiers and 8 elephants are needed."

![8:21: inside the wall](alpha2/kalinga.jpg)

### 7. Wells, ponds, haystacks and fields stood in the wrong place. MENDED
- **Where:** open match, 17:15: a stepped tank stood half in the ford.
- **What:** all of them were drawn shifted, by up to 44 tiles on large maps. 22 of 380 stood in water.
- **How bad:** middle. It looks careless.
- **Mend:** they stand where they were meant to. 0 of 380 in water. Saved games keep their old places, so nothing jumps.

![A tank in the ford](alpha2/well.jpg)

### 8. "Your army before Kosala is beaten", in a battle against Malwa. MENDED
- **Where:** Rani Durgavati 1, 18:57, and Sultana Chand Bibi 1, 28:45. It could happen in every campaign battle.
- **How bad:** middle. The wrong enemy in a history game.
- **Mend:** the message now takes the name from the battle.

![18:57: Kosala](alpha2/kosala.jpg)

### 9. The bar "fetching their weapons" stood still. MENDED
- **Where:** Rani Durgavati 1, 6:50.
- **What:** the panel showed a half-full bar for a village that the Rani had long left. I waited for it.
- **Mend:** the bar shows only the village where she stands.

![6:50](alpha2/weapons.jpg)

### 10. A lost goal stayed at the top of the list. MENDED
- **Where:** Sultana Chand Bibi 1, 11:42 and later: "Hold the gap while the masons build", long after the gap was lost.
- **Mend:** in the war for the camps only the goals of that war stand there.

![11:42](alpha2/leftover.jpg)

### 11. An error in the code when a camp falls. MENDED
- **Where:** Sultana Chand Bibi 1, 22:17. The player sees nothing of it, but the panel was not renewed for that moment.

### 12. Building buttons change their places. NOT mended
- **What:** the Boat Yard pushes the Barracks aside. "Stop", "Go inside" and "Dismiss" change places. "Demolish" sits right beside the training buttons. I pressed wrongly several times.
- **How bad:** middle to small. "Demolish" asks once more, which is good.
- **Best mend:** a fixed place for every button in all ages and lands. "Demolish" and "Dismiss" always in the last place.

### 13. The new Royal Hall. NOT mended
- **Where:** Rani Durgavati 1, 55:07. "Use the time: build a new Royal Hall!" It costs 200 stone, and I had 100. From the code, the country people bring what is missing, but I stopped before I could see it.
- **Best mend:** say in the same message that the people will bring what is missing.

![55:07](alpha2/new-hall.jpg)

### 14. Smaller things
| What | Where | State |
|---|---|---|
| The price ran out of the button "Blades 15% sharper" ([picture](alpha2/button.jpg)) | Barracks | **mended** |
| Words on the small map stood far from their rings ([picture](alpha2/small-map.jpg)) | Rani Durgavati 1 | **mended** |
| "Keep your army at home" stands beside the task to fetch the lost grain cart | Rani Durgavati 1, 2:29 | open |
| 20 minutes of waiting before each battle. The button to begin early works well | all three | open |
| The rings for listening are tiny gold dots, half hidden by the wall | Sultana Chand Bibi 1, 4:14 | open |
| "Gives you the leader alone" is clumsy | Sultana Chand Bibi 1 | open |
| The fort is very narrow: "Another building stands there", many times | Sultana Chand Bibi 1 | open |
| The food store stops at 999 and nobody says why | open match | open |
| The panel is large and empty when nobody is chosen | everywhere | open |
| Names on the campaign map stand very close together | campaign map | open |
| The message why a building cannot stand here is covered by a news line at the top | Rani Durgavati 1, 18:57 | open |
| The name of Samrat Ashoka on the field runs under the portrait in the corner | Kalinga, 4:28 | open |
| Rock showed as coarse blocks for a moment | Rani Durgavati 1, 2:53 | open, seen once |
| One Escape too many opens "Paused" | everywhere | open |

## What must stay as it is
- The lesson. It is short and clear, and I never wondered what to do.
- "The war is not lost": no sudden defeat in any battle. The rule in the panel says plainly what loses the game.
- The help when you are nearly beaten: young men, 400 food, the enemy who takes his time.
- Kalinga. "There are no rows of soldiers here, only streets and people", and the count of the dead on both sides.
- Messages such as "The trees here are cut down, 15 villagers wait".

## What I did not test
- **Sound:** I cannot hear. The games ran silent. Whether something is too loud or missing must be heard by a person.
- **Smoothness:** this computer has no graphics card.
- **The end of the three campaign battles**, their victory pages, and all their later chapters.
- The levels Easy and Hard, and touch screens.
- Whether battles that were in balance are now easier: the masons and the food help make two situations milder.

## The game's own tests after the mends
- Saved games, sights, texts, single matches, harbours and boats: no fault.
- Lands (`regions.mjs`): stopped by me after 110 seconds. Until then it named 8 places where the woods are uneven. The version before my mends names the same 8.
- The war for the camps (`goon.mjs`): all 8 parts, all well.
- Lands of the battles (`land.mjs`): all lands run. Five are named: Itakhuli, Kasahrada, Kayamkulam, Salher and Sinhagad. The version before my mends names the same five, so this is older; I left it.
- A saved game of Kalinga from before the last mends was opened with the mended version, and went on.

## Short list for the owner
1. **Please decide:** may men on foot break the main house of a camp faster? Today this war lasts for an hour without an end. This is the most important point.
2. **Please decide:** should the first open match be on Easy?
3. **Please decide:** should there be a "Give up" when hardly anybody is left?
4. **Please listen:** play ten minutes with sound and note what is too loud or missing.
5. **Mended, please look once:** the wall in "The Gap in the Wall" now grows. Wells no longer stand in the river. Help comes when nobody is left to work.
