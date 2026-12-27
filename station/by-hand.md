# By hand (queue entry 25, `by-hand`)

**Game:** `claude/wizardly-curie-rkbddg` at **a65a7d3** (27 December), as it is. The big lands are in it (QUEUE.md line 186: do not apply the large patches again). Its pause menu reads "Version 70, 27 December", not the "Version 65" that line 186 names: the branch had moved on.
- **`inside.patch`** from `claude/build-lachit` was applied with `git apply --3way`. It applied with one conflict in `js/missions/kit.js`: the patch adds `export const outside = ...`, and the branch already has exactly that line. The branch's version was kept, so `inside.patch` adds nothing there. Nothing else was changed.
- **Tests:** `tools/tests/inside.mjs` "all right"; `tools/tests/campaign.mjs` "all well".

**How it was played.**
- **Browser:** one headless (hidden), muted Chrome at a time, 1280 x 720, held to two logical processors (20 and 21).
- **Hands only:** mouse and keys through the browser's input, nothing else. Nothing of the game was called or changed. The tool reads only the picture and the clock on the screen.
- **Speed:** normal; the game's speed button was not used. The clock runs while the player thinks, as for a real player, so reactions are slower than a quick hand's.
- **Players:** each game was played by its own player, who had not seen the game's files. Levels: Medium for the battles, Easy for the open match.
- **Pictures:** one at least every 30 game seconds. The small copies are in `station/by-hand/`.

Sections are added after each battle. The worst things stand first in each.

## 1. Khatoli (Maharana Sanga), Medium

**Lost** at game minute 34:47: "Maharana Sanga is badly wounded and carried away". About 55 to 60 real minutes, 4 of them loading.

**Steps.**
- **Village:** barracks at 0:30, houses at 0:57 and 1:24, training from 1:47, stable at 7:43.
- **Scout:** none at the start, so the player trained one, about 10:30; Auto pressed at 11:36.
- **Enemy:** the enemy's base was found at 10:44. The army was sent at 12:52, and the enemy's main house fell at 14:07.
- **King in and out:** into a house at 4:22, out at 4:33.
- **The loss:** attacks 2 to 4 burnt the village. The Sultan's army destroyed the player's army by about 24:30.

**Complaints, worst first.**
1. **The end shows "Maharana Sanga won" before "Defeat".**
   - After the loss the game goes straight to the story page: "What happened at Khatoli: Maharana Sanga won. After about five hours ... the army of Delhi fled". Only after it comes the Defeat sheet.
   - That page is the historical account, but nothing says so. A player reads it as his own result, then is told the opposite.
   - Pictures: `khatoli_0138.jpg` (checked by me), then `khatoli_0141.jpg`.
2. **The Maharana cannot be kept safe, and the game contradicts itself about him.**
   - He marches with the Army group into the melee at the enemy's hall (14:01, `khatoli_0073.jpg`). Later the game says "Maharana Sanga does not go with the army, to stay out of danger", while he stands alone at the old camp and is chased (16:41, `khatoli_0084.jpg`).
   - Hiding him costs morale: "The men look round for the Maharana and do not see him". The warning "Nobody sees the Maharana" stays while he is safe in the hall.
   - The Royal Hall he hid in (2,480 health) fell in about a minute and threw him out among the enemy (18:50, `khatoli_0091.jpg`).
   - A house that looks like any other answers "This house belongs to the story of the battle. Nobody goes in here" (22:37, `khatoli_0106.jpg`).
   - A right click on his own camp tent did nothing visible.
3. **About 4 real minutes of loading with nothing moving but a lamp on a map, no progress shown** (`khatoli_0016.jpg` is the first page after it). The player thought the game had hung.
4. **The last enemy camp is not on the small map.** From 14:22 the goal says "(3 still there)", but the blue tents in the east never show on the small map; the player found them only by clicking about, at 29:56.
5. **Soldiers stand on an enemy tent and do not hit it.** About 20 spearmen and swordsmen were sent at a blue tent at 32:28. At 34:46 they still stood on it, the tent was unharmed, and the goal still said "3 still there" (`khatoli_0137.jpg`).
6. **Most of the army stands while a few fight.** After the enemy's hall fell, enemy riders cut into one corner and the block stood still (14:22 to 14:47); a right click on the enemy moved only some.
7. **"Army" pressed again does not take the others:** with 63 soldiers it chose "60 of 63" again, not the 3 left (12:52 to 13:11).
8. **Gathering points send new people far away.**
   - The hall's new villagers walked to a distant hamlet and stood there (7:09).
   - The barracks' gathering point led to the east edge, the same for a rebuilt barracks (8:09, 28:11).
   - Setting it gives a puzzling text: "No soldiers are chosen, but the Barracks. New people would walk to the enemy and gather there. Right click again if you want that." (22:24, `khatoli_0105.jpg`)
9. **"Come out" turns into "Demolish" on the same place** right after it is pressed (4:33, 19:42), so a double click tears the house down.
10. **Tab** ("next place that trains") cycles through many camp tents that train nothing, and does not reach the stable (9:37 to 9:47).
11. **The scout.**
    - There is none at the start.
    - About 20 seconds after Auto it said "The scout has seen the whole land and is back", while the small map was still mostly dark (11:57).
    - It was dead by 15:20.
12. **Texts.**
    - "Keep the army at home: the battle begins as soon as it attacks", while the enemy's base waits to be attacked.
    - "They are coming from the east" while their base was north (13:48).
    - "Select every Maharana Sanga" for one leader.
    - "Patti" in the spearman's tooltip is unexplained.
    - The chapter's text is cut at the right edge on the campaign map, and the Begin button jumps down when the narration starts.
13. **About 7 minutes with nothing to do** (25:00 to 32:00): the army was gone, and the Sultan's army stood beside the Maharana without attacking.
14. **Small things.**
    - Burnt halls vanish within seconds instead of leaving ruins.
    - The Maharana's picture in the list was blank at the start.
    - He changes between elephant and horse.

**What went well.**
- The art (menu, campaign map, village, camps, story drawings).
- Tooltips name each key and say what beats what.
- The goals box is live ("Attack 1 of 4", "Your men are furious: 52").
- The News log with its eye buttons; the Idle button.
- Clear building ghosts.
- The defeat sheet's "Next time" advice and the statistics.
- Pause really stops the clock.

![](by-hand/khatoli_0138.jpg) ![](by-hand/khatoli_0141.jpg)
![](by-hand/khatoli_0084.jpg) ![](by-hand/khatoli_0106.jpg)
![](by-hand/khatoli_0137.jpg) ![](by-hand/khatoli_0016.jpg)

## 2. Chittor (Maharana Pratap, chapter 1), Medium, try 1

**Lost** at game minute 17:00: "The fort is lost". About 45 real minutes, 6 of them loading.

**Haldighati waits.** Haldighati (chapter 2) opens only after Chittor is won. Opening it by editing the saved progress would not be a player's hands, so it is played only if Chittor is won by hand. A second try at Chittor follows in the same browser profile.

**Steps.**
- **Village (0:12 to 10:00):** fruit and stone, about 11 villagers, 2 rice fields; swordsmen and matchlock men; a stable at 8:42, a scout and 2 Rajputs.
- **Scout:** Auto at 11:15, and again at 13:59; dead by 14:28.
- **King in and out:** Rao Jaimal went into a building at 7:37 and came out at 7:57.
- **Enemy:** the camp was found at 12:26 just east of the fort, and attacked at 13:59. Its main house fell by 14:50, with "1 still there".
- **Night 1:** 15:33.
- **End:** defeat at 17:00.

**Complaints, worst first.**
1. **The masons cannot be found, and the night is over in a minute.**
   - At nightfall the goal says "The masons wait: send them to a gap", and the hint "Night falls. Send the masons to a gap in the wall".
   - The unit panel has no masons: villagers, archers, the two captains, scout, swordsmen, matchlock men, Rajputs (`chittor_0060.jpg`, checked by me).
   - The night showed "Morning in 0:47" at 15:33, so the wall stayed open: 3 pieces, then 5.
   - The defeat sheet's advice blames exactly this: "Send the masons to a gap as soon as night falls."
2. **The real goals stay hidden through the 14 minutes of building.**
   - Until about 14:28 the box shows only "Gather, build and train soldiers". The hint about masons and five nights flashed once at the start.
   - Then everything comes at once: nights, trenches, the open wall, "Keep a captain safe" (`chittor_0057.jpg`).
   - The player had spent the quiet time on rice fields and a stable, not on the wall.
3. **The loss comes without warning.** At 16:32 there were 49 people; at 17:00, 14 (`chittor_0064.jpg`), and the Defeat sheet came while orders were being given (`chittor_0065.jpg`). Nothing said that the heart of the fort was being lost, and there was no countdown. Lost in all: 41 soldiers and 18 villagers.
4. **Attacking the enemy's camp feels like a trap.**
   - The camp, about 2 km east of the fort, had no guards; its main house burnt by 14:50.
   - Then the goal "nobody of their camp is left (1 still there)" could not be met: the last one was not found.
   - Meanwhile Imperial horsemen came through the wall and burnt houses. Nothing warned that leaving the fort was a bad idea.
5. **Villagers stand at the wall for 9 minutes.** Sent to trees seen behind the inner wall, they walked to the wall and stood there from 2:41 to 11:36, with no "cannot reach" (`chittor_0050.jpg`); the idle count rose to 17. New villagers also stayed idle by the hall although a gathering point was set on the fruit grove.
6. **One villager stuck at the pond** (4:15 to 4:41): Idle chose the same man again and again; he moved only when given a building to build.
7. **"Demolish" slides under "Come out"** right after it is pressed (7:57, `chittor_0040.jpg`). The same was found at Khatoli.
8. **The scout.**
   - On Auto he was dead within about 3 minutes, noticed only from "Scout 0" in the panel.
   - "Army" also chooses the scout, which takes him off Auto.
   - The Auto tooltip has two different texts ("looks for dark country. Press: he stops" and "keeps away from arrows, and comes home"); "Press: he stops" is unclear.
9. **"Go inside" goes into the nearest building, whatever it is.** A captain meant for a house went into an Archer Tower; the player cannot choose.
10. **Menus and texts.**
    - Clicking the word "Campaigns" only lights it up; only the shield above it works.
    - On the map of legends "Rani Naiki Devi" sits on Maharana Pratap's helmet, and the names crowd together (`menu_0006.jpg`).
    - The battle's story is cut at the right edge ("Akbar ha", "a ve", `chittor_0006.jpg`).
    - The first click on Begin opens the story and Begin then moves down.
    - The build bar is cut at the right ("St", "Dist").
    - The army's order buttons and "Come out" first showed as empty black squares.
    - Locked battles are only faint dotted circles without names. Only a click tells that one is Haldighati and that it is closed ("Haldighati, 18 June 1576. Win battle 1 to open it.", `menu_0009.jpg`).
11. **Loading is long and silent:** about 5 real minutes with a lamp on a map, then a second lamp after the story's Skip.
12. **The camera zooms out very little:** the widest view shows only part of the fort, so the attacks were hard to follow.
13. **The land south of the fort is large and empty:** grass and a few trees (12:08).

**What went well.**
- The menus, the intro, the map of legends, the story book, and the fort, camp and night light.
- Clear building panels; tooltips give cost and key.
- "Go inside" and "Come out" work, with a clear message ("is inside, and gets well there").
- The captains' health bars at the top right.
- Clear alerts ("The enemy has broken a hole into the wall").
- The statistics and the "Next time" advice.

![](by-hand/chittor_0060.jpg) ![](by-hand/chittor_0057.jpg)
![](by-hand/chittor_0064.jpg) ![](by-hand/chittor_0050.jpg)
![](by-hand/chittor_0006.jpg) ![](by-hand/menu_0009.jpg)

## 3. Palkhed (Peshwa Bajirao, chapter 1), Medium

**Lost** at game minute 14:49: "The Nizam has found water". No soldier died on either side. About 29 real minutes, 4.5 of them loading.

**Steps.**
- **Village (0:55 to 10:00):** 5 villagers, barracks (1:49), stable (2:38), archery yard (5:24), 3 houses; about 16 Maratha horsemen.
- **Scout:** trained at 4:05, Auto at 5:09.
- **King in and out:** the Peshwa went into a house at 6:33 and came out at 7:37.
- **Enemy:** the camp was found at 10:23. "The army is ready" was pressed at 10:54 and took effect at 12:16. The goal is to lure the Nizam, not to storm the camp, so there was no attack.
- **End:** the Nizam marched at 13:16, and the Peshwa rode towards him from 14:07, too late.

**Complaints, worst first.**
1. **The chase is lost in about 90 seconds, and its counter appears only in the last picture.**
   - 13:16: "Nizam Asaf Jah has seen the Peshwa's banner, and his army is on the road", while the Peshwa still stands in his own village far away (`palkhed_0053.jpg`).
   - 13:35: "He does not see the banner" appears.
   - 13:48: "The Nizam has had enough of this chase. He turns to the river!" (`palkhed_0055.jpg`, checked by me).
   - 14:49: a new line, "Nizam to the river: 0 steps", and the game ends in the same picture (`palkhed_0058.jpg`, checked by me).
   - No count runs down that a player could react to. The hint says the Nizam sets out "when Peshwa Bajirao rides, or in about a minute", so a player who looks round for that minute has already lost.
   - The tool's slow hand (13 to 20 game seconds per order) made this worse, but the Nizam set out before the Peshwa had moved at all.
2. **There is no "Palkhed" and no "wide ring" to be seen.**
   - The goal is "Lead Nizam Asaf Jah to Palkhed", and the hint says to "ride before it, inside the wide ring".
   - No place is marked or named Palkhed, neither on the land nor on the small map.
   - The small map shows a faint white ellipse and once a red circle, both unexplained. Looking at the ellipse showed only fields (`palkhed_0051.jpg`).
   - The player cannot tell where to ride or how near is near enough.
3. **The defeat begins with the history of a victory**, as at Khatoli: the story book types "On 6 March he signed a peace…", and only after Skip comes "Defeat" (`palkhed_0060.jpg`). The player believed for 30 seconds that he had won.
4. **"Begin now, … early?" re-arms silently.**
   - After "The army is ready" the button asks "Begin now, 9:52 early?" (`palkhed_0046.jpg`).
   - A click about 15 game seconds later did nothing, and three more single clicks did nothing; only two clicks within one second worked.
   - A player who reads the question before answering thinks the button is broken. About 1.5 game minutes were lost here.
5. **"Come out" turns into "Demolish" on the same place** (7:37, `palkhed_0035.jpg`). This is the third battle where it happens.
6. **The Peshwa and the army are hard to handle.**
   - The note "Peshwa Bajirao does not go with the army… Click the picture of Peshwa Bajirao" comes only after the order is given, costing time in the chase.
   - Clicking his picture while he was in a house chose the house.
   - The army of 34 to 40 horsemen started outside the village, off screen, with nothing pointing to it.
7. **The scout's news is out of order:** "The scout has seen the whole land and is back" at 5:28, then "The scouts have found their camp" at 10:22.
8. **Smaller things.**
   - Prithviraj's and Hammir Dev's names overlap on the map of legends, which first shows only names on black for a few seconds.
   - The chapter's text is cut at the right edge ("Pune,", "H…").
   - Loading was about 4.5 minutes of a lamp, once broken by a story page. The battle then ran 38 seconds before it could be seen.
   - "The army is ready" has no tooltip.
   - The building time never says why more soldiers would matter.
   - The small icon by "Palkhed" folds the goals box away.

**What went well.**
- The handsome, readable village and clear tooltips ("Another building stands there").
- Quick building with a clear red and green ghost.
- "Go inside" (the house shows "Inside 1/5").
- The scout's Auto ran without help.
- The News log; the fair "Next time" advice and the statistics.
- The enemy camp looks good.

![](by-hand/palkhed_0055.jpg) ![](by-hand/palkhed_0058.jpg)
![](by-hand/palkhed_0053.jpg) ![](by-hand/palkhed_0051.jpg)
![](by-hand/palkhed_0046.jpg) ![](by-hand/palkhed_0060.jpg)


---

## 4. Gudapura (Prithviraj Chauhan, chapter 1), Medium

**Won** at game minute 25:46. The real time was not measured; loading took about 5 to 6 real minutes.

**Steps.**
- **Village:** stable at 4:43, archery yard at 8:09, barracks at about 8:48, elephant yard at 12:27; houses, rice fields, and a bazaar at 19:42 to buy food.
- **Scout:** Auto at 6:45. He came back at 9:22 having found nothing; pressed again, he found the camp at 10:22.
- **King in and out:** into the Royal Hall at 11:11, out at 11:18.
- **Enemy:** "Begin now" at 14:13. The attack on the camp began at about 15:41, and its main hall fell at about 16:57.
- **The fort:** found by chance at 18:28. The elephants broke the Granite Gate between 23:51 and 24:27. Devabhata was beaten, and the battle was won at 25:46.

**Complaints, worst first.**
1. **"Waits for the king" appears only when the fighting starts, and it cost most of the army.**
   - After "Begin now" the goals suddenly say that three commanders wait for the king.
   - The army and the king went to the enemy's camp. Then: "The men of General Skanda look round for the king, and stay where they are. Bring him to them first." The same came for Bhuvanaikamalla (15:41, `gudapura_0094.jpg`, checked by me).
   - So part of the army stood while the rest fought. General Skanda was dead within about 2 minutes, and the army fell from 53 to 14 (`gudapura_0098.jpg`).
   - Nothing shows where each commander is or which soldiers are "his men". The bars under the commanders' lines have no label.
2. **Units cannot be found on the map.**
   - Clicking or double-clicking a commander's or the scout's picture does not move the view to him; only the king's own picture at the top right does. Space jumps to the Royal Hall.
   - The eye button on "Minister Kadambavasa is under attack" did not move the view either.
   - The red circle on the small map was the only clue, and it sometimes showed another place.
   - Bhuvanaikamalla was never found; his bar stayed red to the end.
3. **The goals box covers about a quarter of the battlefield.** From 14:13 it is nine lines tall and hides soldiers, tents and fighting (`gudapura_0085.jpg`). An elephant yard was placed partly under it.
4. **The scout's Auto says something untrue:** "The scout has seen the whole land and is back" at 9:22, before he had found the camp (`gudapura_0056.jpg`). The same text was seen at Khatoli and Palkhed. There is no scout at the start; he comes only from a stable.
5. **The broken gate is not ticked off, and the army walked away from it.**
   - A hint said Nagarjuna "rides out by the north gate". The order to go into the fort then made the army and elephants march off along the wall, towards another gate.
   - The elephants needed an order of their own to hit the gate.
   - When the gate fell (24:27), "Break a gate of Gudapura with the elephants" was not marked done, and was then simply replaced by "Beat Devabhata before the hall" (`gudapura_0145.jpg`, checked by me: the line still stands at 24:27 with the gate in pieces).
6. **Clicks land on the wrong thing.**
   - A group's picture clicked while a building is chosen hits the building's panel.
   - The king's picture at the top right covers land where buildings go, and a click meant to place a bazaar hit it.
   - "Ring bell" appears under the pointer right after "Come out" in the Royal Hall, so a double click empties the village (`gudapura_0068.jpg`). This is the same kind of trap as "Come out" and "Demolish".
   - Escape does not clear a selection.
7. **Texts.**
   - "Select every Prithviraj Chauhan / every Minister Kadambavasa. With Shift: leave them out" on a single hero's picture.
   - "The army is ready" has no tooltip.
   - People stop at 85 ("as many as there can be") with no warning before more houses are built.
   - One building has three names: "Bazaar" in the panel, "Stone Bazaar" when placing, "Market" on the land. Another: "Archery" against "Archery Yard".
   - The order bar is cut at the right ("Dis…", "St…").
   - The chapter's text runs past the right edge.
   - Prithviraj's and Hammir Dev's names overlap on the map of legends.
8. **Food ran out with no warning:** it stopped at 210 to 260 while wood piled up to 2,800. Only the bazaar helped.
9. **Story pages turn before the text has finished typing** ("…looked at the young king mo"). The page about Devabhata in the ending was missed.
10. **On the land.**
    - Dotted lines of gold dots loop round the base and the fields, unexplained.
    - A villager stood hidden in a dense palm forest, seen only by his ring.
    - The small map shows hardly anything until the scout finds the camp.
11. **The statistics look odd for a win:** soldiers beaten 48 by the player against 63 by the enemy, and the enemy's "Buildings raised" reads "0, 4 lost" (`gudapura_0155.jpg`).

**What went well.**
- The art: rain, burning tents and gates, the walled fort (`gudapura_0126.jpg`).
- The ending story and the "What happened about 1180" sheet.
- Short, helpful hints ("Nobody can build on water", "No room for more people. Build houses.").
- Clear "Go inside" and "Come out".
- The bazaar as a rescue.
- The countdown ("Nagarjuna Chauhan comes in 19:32") and the choice "Begin now, 6:21 early?".
- Live goal lines ("Minister Kadambavasa follows the king anywhere", "(10 still there)").

![](by-hand/gudapura_0094.jpg) ![](by-hand/gudapura_0098.jpg)
![](by-hand/gudapura_0085.jpg) ![](by-hand/gudapura_0145.jpg)
![](by-hand/gudapura_0056.jpg) ![](by-hand/gudapura_0126.jpg)

## 5. Chittor (Maharana Pratap, chapter 1), Medium, try 2

**Won** at game minute 30:30: "Five nights held", both captains unhurt. About 55 real minutes, 8.5 of them loading.

The player was told only what the first try had shown on the screen: the late goals, the masons, the danger of leaving the fort. They used the game's own pause four or five times, at nightfall and to read How to Play.

**Steps.**
- **Village:** from 0:19, matchlock men from 7:06, bazaar trades at 8:19 and 14:05, a storehouse outside the east gate at 11:00, houses and an archer tower from 18:05.
- **Scout:** trained at 7:28, Auto at 11:39; it reported "done" at 12:03.
- **King in and out:** Rao Jaimal into a house at 13:20, out at 13:37.
- **Enemy:** the game reported the camp at 10:04, but it was not attacked, on purpose this time, to keep the fort.
- **Nights:** 21:20, 23:40, 25:39, 27:33 and 29:39. Villagers mended the wall on night 4.

**Complaints, worst first.**
1. **Nothing says that the masons are the villagers.**
   - "The masons wait: send them to a gap" (night 1, 21:46, `chittor2_0147.jpg`, checked by me): there is no mason in the unit list, the Royal Hall, the build list, How to Play or any tooltip.
   - Found by chance on night 4: villagers sent to a piece of wall started mending, the red line went, and "Open in the wall" fell from 26 to 7 (`chittor2_0169.jpg`).
   - On night 5 villagers walked to a gap and stood idle there; the line stayed red, with 16 gaps (`chittor2_0179.jpg`).
2. **Nights and days are far too short for what they ask:** about 50 to 60 seconds each. Night 1 showed "Morning in 0:26" just after dusk.
3. **The victory text does not match the game.** It says "Five nights, and every morning the wall stood again ... had closed every gap that the miners opened" (`chittor2_0186.jpg`, checked by me). Yet 16 pieces were open on the last night, and "Nobody mended the wall in the night" came on day 4. Lasting five nights wins, so the masons' task feels pointless.
4. **Villagers outside the wall die without a warning.**
   - The enemy's gun and blue soldiers had stood peacefully beside the woodcutters for minutes.
   - When the countdown ended (20:20) people fell from 86 to 64, and villagers from 29 to 6–9.
   - No "villagers under attack" came, and the unit list is hidden while a building is chosen, so they could not be called back.
5. **"Come out" becomes "Demolish" under the pointer** (13:37 and 25:39, `chittor2_0159.jpg`, "Tear it down? Press again."). This is the fourth battle with it; here the "Press again" check saved the house once.
   - "Go inside" sent a captain into the nearest archer tower, which was then set on fire.
6. **An order to a gap sends the army out of the fort:** the soldiers spread outside the wall, and Rao Patta ended beside the enemy's trench and gun at 64% (22:39 to 23:46, `chittor2_0153.jpg`). There is no clear way to "stand in the gaps".
7. **The unit list and pictures are hard to use.**
   - A picture clicked while a building is chosen gives "No soldiers are chosen, but the Barracks…".
   - A double click on Idle also moves the view, so the next right click hit the Royal Hall and put the villagers inside.
8. **The build menu and the army's orders are cut behind the small map:** the 4th column ("St…", "Dis…", "Go i…") is hidden (`chittor2_0085.jpg`). Some order buttons first showed as blank tiles.
9. **The scout's Auto ends at once:** "has seen the whole land" about 20 seconds after Auto. The camp had already been "found by the scouts" at 10:04 without any scouting.
10. **The real goals stay hidden for 20 minutes:** until 20:20 only "Gather, build and train soldiers" (`chittor2_0144.jpg`). The one clue is in the News at 0:00: "Train men from the stores of the fort… by night let the masons close them". "Stores of the fort" means nothing the player could find.
11. **A stale tooltip** ("Matchlock Man, 20 seconds. Click to cancel.") stayed over the stable's panel from 15:12 to 15:41.
12. **Smaller things.**
    - The chapter's text is cut at the right edge, and the names on the map of legends overlap.
    - Building near the hall is very tight: three tries gave "Something stands in the way" or "Trees stand in the way".
    - On the northern way, gates stand alone in open woods without a wall.
    - "The army is ready" looks like a status line, but starts the war early ("Begin now, 18:41 early?").
13. **Loading took about 8.5 real minutes** with only the lamp, and a story page broke in.

**What went well.**
- The fort reads well: towers, gates, trenches crawling towards the wall.
- The alerts are clear and honest ("Smoke at the end of the eastern trench: gunpowder! Get your men away from the wall there!").
- The bazaar: 390 gold became 1,325.
- The goals box counts clearly ("Night 4 of 5", "Morning in 0:51", the captains' health).
- Captains heal in a house (46% to 100%).
- The pause menu; rich end pages and statistics.

![](by-hand/chittor2_0147.jpg) ![](by-hand/chittor2_0186.jpg)
![](by-hand/chittor2_0169.jpg) ![](by-hand/chittor2_0179.jpg)
![](by-hand/chittor2_0153.jpg) ![](by-hand/chittor2_0085.jpg)

## 6. Haldighati (Maharana Pratap, chapter 2), Medium

**Lost** at game minute 23:29: "Maharana Pratap is badly wounded and carried away". About 57 real minutes, 12 of them loading. It was played in the same browser profile, after Chittor's second try had opened it.

The first attempt, in a fresh browser, found the battle locked ("Haldighati, 18 June 1576. Win battle 1 to open it.", `menu_0009.jpg`). Its menu complaints are in sections 2 and 5.

**Steps.**
- **Village (0:10 to 9:30):** villagers on wood, 4 or 5 houses, a barracks (7:00), an archery yard (7:50); spearmen, swordsmen, Bhil archers.
- **Scout Auto:** not possible: there is no scout in this battle and no Auto button.
- **King in and out:** Pratap into a house at 9:59 ("Go inside"), out at about 11:00.
- **Enemy:** the game reported the camp "found by the scouts" at 10:19. The army was sent at the camp at 12:33, and the main battle began at about 12:58.
- **End:** 2 of 3 enemy groups were broken, but the army was destroyed. The village burnt between 15:00 and 21:15, and Pratap alone was caught at 22:57.

**Complaints, worst first.**
1. **Marching on the camp starts the battle early, and nothing says so.**
   - At 3:59 the top bar read "Raja Man Singh comes in 16:30"; the goal said only "Gather, build and train soldiers / Soldiers: 22" (`haldighati_0213.jpg`).
   - The army set out at 12:33, with "comes in 7:55" still running.
   - At 12:59 the countdown was gone, and the goals read "Break their front: 0 of 3 groups / Keep Maharana Pratap safe" (`haldighati_0244.jpg`, checked by me). By then Raja Ramshah and all 3 horsemen were already dead.
   - The player never saw the fight begin.
2. **The one button that saves the battle is never shown.**
   - The defeat sheet says: "Next time: Press 'Give the Jhala chief the umbrella' before Maharana Pratap is in danger. If the day cannot be won, lead him home through the pass." (`haldighati_0283.jpg`, checked by me)
   - Neither the umbrella nor the pass was named in any goal or hint before.
   - With the army chosen, the right end of the order bar is cut under the small map ("Dis…", blank tiles, `haldighati_0213.jpg`), so the button may be hidden there.
   - The advice to "lead him home through the pass" also comes only after the loss.
3. **The village is flattened while nothing can be done** (15:00 to 21:15).
   - The barracks fell at about 15:20.
   - The Royal Hall went from 2,480 to 897 health in about 15 seconds and fell; Pratap had just been taken out of it (`haldighati_0254.jpg`, `haldighati_0259.jpg`).
   - A new barracks built far west at 18:00 burnt by 20:30, with its whole queue.
   - The statistics: the Mughals 131 soldiers, 71 at most at once, against the player's 31. On Medium this felt hopeless, not hard.
4. **"The scouts have found their camp" with no scouts** (10:19, `haldighati_0236.jpg`). The queue's "scout with Auto" cannot be done in this battle.
5. **The view and the small map.**
   - Idle jumps the view to a far villager, so right clicks given in the same breath land on the wrong thing.
   - The small map shows little and seemed to shift, so clicks on it led elsewhere.
   - Clicking a portrait never moves the view; only Space centres on Pratap, found by chance.
6. **The unit list vanishes while a building is chosen.** Clicks meant for Pratap's picture hit build buttons while he was being cut down. A second Escape opens the pause menu.
7. **The resources bar, Idle and Home vanish when no villager is left**, without a word why (`haldighati_0273.jpg`).
8. **Story pages turn before the text is typed** ("The Bhil arch", `haldighati_0199.jpg`). The text types at about 40 letters in 8 seconds. The end's first page showed only "On the eighteenth of June 1576, t", and the defeat page's left picture was empty.
9. **Loading took about 12 real minutes** of the lamp, and a story page broke in after about 8.5.
10. **Building places are hard to find** in the bushy land west of the town ("Something stands in the way" three times, "Trees stand in the way").
11. **Small texts and oddities.**
    - "Campaign 1, chapter 2" on the page against "2 Haldighati" on the map.
    - "Go inside" took Pratap to a house far away in the town.
    - The tooltip "Point at the map to set where new units gather" sits mid-screen whenever a building is chosen.
    - "Select every Horseman. With Shift: leave them out" (`haldighati_0213.jpg`).
12. **The statistics look doubtful:** "Villagers at most 22", where the player counted 17 at most.

**What went well.**
- The rich village and art: burning ruins, the river with the fallen.
- Quick building with clear costs.
- Helpful messages: "Maharana Pratap does not go with the army, to stay out of danger", "wounded and steps back. Send soldiers to help!", "3 villagers of the country have joined".
- The News log; the defeat advice and statistics, if late.

![](by-hand/haldighati_0244.jpg) ![](by-hand/haldighati_0283.jpg)
![](by-hand/haldighati_0213.jpg) ![](by-hand/haldighati_0254.jpg)
![](by-hand/haldighati_0236.jpg) ![](by-hand/haldighati_0273.jpg)

## 7. Single Player, Easy

**Won** at game minute 70:05: "Malla has fallen", "Every stronghold of Malla is in ruins". About 128 real minutes.

**Settings.** Left as they came: random kingdom, 1 other kingdom, random opponent, random character, random land (it was "The Ganges plain"), start age Gram, land Medium, People 200, Stores Normal. Easy was lit (`single_0004.jpg`). The player was Magadha, against Malla ("Even-handed").

**Steps.**
- **Village:** villagers from 0:57, first house 3:50, rice fields 6:26, stable 7:29, barracks 9:22.
- **Ages:** Nagar reached about 12:11, Kila begun 14:58, Shahi reached 28:13.
- **Siege and elephants:** siege yard 24:32, elephant yards 37:52 and 42:00.
- **Scout:** trained 10:26, Auto (R) at 12:21; killed about 16:58.
- **Enemy:** Malla was found about 16:33. It was attacked at 17:50 (lost), at 30:00 (lost), and at 48:59 with 10 war elephants. Its Royal Hall fell about 51:38, and the rest between 54:00 and 63:04.
- **King in and out:** not possible: no leader appears in the unit list. 20 soldiers went into the Royal Hall at 25:42 and out at 26:16.

**Complaints, worst first.**
1. **The "gentle rival" on Easy destroyed two armies.**
   - 17:50 to 18:28: a chariot and archers took the army from 17 to 4.
   - 31:09 to 31:42: an army of 36 (spearmen, swordsmen, guards, chola, 2 rams, catapults) died in about 30 seconds to watchtowers and soldiers (`single_0074.jpg`).
   - Then an armoured enemy elephant raided the base and burnt the stable.
   - Only massed war elephants (19 trained) turned it. The tool's slow hand made this worse.
2. **A sudden win timer, then a palace that cannot be hurt.**
   - At 49:34 "Garden Palace of Malla – Malla wins in 7:47" appeared without a warning (`single_0108.jpg`, checked by me).
   - The units stood round it and would not attack it, neither by right click nor by Attack. Its health stayed 7600 / 7600, and its card says only "Keep enemies away from it long enough to win" (`single_0121.jpg`, checked by me).
   - "Stopped at 5:41: your soldiers hold the ground" is clear. But nothing says the palace cannot fall, or that the win comes from the other buildings.
   - Elephants were drawn standing on the palace.
3. **The end is hide and seek.**
   - From 57:00 to 70:00 the count went 4, 3, 4, 5, 3, 2, 3, 1, as enemy villagers rebuilt somewhere new: a Royal Hall in the north at 62:28, a house, a storehouse.
   - It took about 13 game minutes of searching the dark small map, whose blue marks are hard to see.
   - The first hint saying where to look ("one more building stands south-west of the hall") came at 69:34 (`single_0162.jpg`).
4. **The land was black at the start:** the clock ran from 0:00 to 0:57 with only the top bar and the goal on black (`single_0008.jpg`); the land showed only after Home was pressed. The small map stayed almost black until the scout went out at about 12 minutes.
5. **Scrolling and the view jump.**
   - The same arrow press moves the view a little one time and far the next, once into black fog off the map.
   - Idle moves the view, so planned building clicks landed elsewhere.
   - Two placements failed silently, and one gave "Another building stands there".
6. **Idle villagers.**
   - Idle was often 5 to 12.
   - Fields run out quickly, and villagers do not move to new fields by themselves.
   - "The food here is used up… villagers wait" kept coming after new fields were placed.
   - Builders who finished one field stood beside the next foundation they had been ordered to build.
7. **Queues and menus.**
   - The barracks queue took only 4 to 6 clicks, and its boxes are partly hidden under the small map.
   - Food piled up to over 10,000 with nothing to spend it on.
   - The build menu runs off the right edge ("W…", "G…", "Roya…"); Wall, Royal Hall, Gate, Temple, Go inside and Stop show only after a wheel scroll over the bar.
8. **Texts.**
   - On the setup screen the Easy text runs over the line above, and Begin is cut at the bottom (`single_0004.jpg`).
   - A spearman showed "64 / 63 health".
   - "Archery" and "Archers", "Elephants" and "Elephant Yard" stand side by side unexplained.
   - "Mahashilakantaka" and "Rathamusala" are explained only on hover.
   - The order buttons showed as empty squares for a while.
9. **A right click on the own Royal Hall put the whole army inside** ("Inside 20/20"), with no message. The player meant to send them to a fire.

**What went well.**
- Loading took only about 1 minute.
- The village changes with each age (Gram thatch, Nagar tiles, Kila stone, Shahi white domes) (`single_0065.jpg`).
- The clear goal box and the timer's stop and go messages.
- Tooltips give cost, role and key.
- Right click on the small map sends units.
- The scout's Auto worked.
- Attack alerts with the red circle on the small map.
- The victory sheet with the army-strength line (`single_0164.jpg`).

![](by-hand/single_0108.jpg) ![](by-hand/single_0121.jpg)
![](by-hand/single_0074.jpg) ![](by-hand/single_0008.jpg)
![](by-hand/single_0162.jpg) ![](by-hand/single_0065.jpg)

## Across the seven games

Won 3 of 7: Gudapura; Chittor on the second try; Single Player. Lost: Khatoli, Chittor's first try, Palkhed, Haldighati.

**Faults that came back in game after game, worst first.**
1. **The deciding thing is told too late.**
   - Masons (Chittor), the umbrella and the pass (Haldighati), commanders who wait for the king (Gudapura), the chase counter (Palkhed), the palace timer (Single Player).
   - Each time, the goal or the defeat's advice names it only when it can no longer be used.
   - The real goals stay behind "Gather, build and train soldiers" until the building time ends (5 of 6 battles).
2. **"Come out" turns into "Demolish" under the pointer:** in all five battles. At Gudapura "Ring bell" does the same.
3. **The defeat begins with the victory of history** ("Maharana Sanga won", "he signed a peace"): Khatoli and Palkhed.
4. **The scout says "seen the whole land" within seconds, or before finding anything:** 5 of 6 battles. Haldighati says "the scouts have found their camp" with no scout at all.
5. **Units and the last enemies cannot be found.** Pictures do not move the view, eye buttons do not either, and the last enemy camp or building is not shown: Khatoli, Chittor, Gudapura, Single Player.
6. **Right edges are cut:** the chapter text on the campaign page, the build bar, the order bar under the small map (all games). Names overlap on the map of legends.
7. **Loading takes 4 to 12 real minutes of a lamp without progress** in every battle (Single Player: 1 minute).
8. **The leader is hard to keep safe:** "does not go with the army" contradicts what happens, and houses and halls fall in seconds (Khatoli, Gudapura, Haldighati).

**What the tool could not show.** Every order cost 10 to 20 game seconds, sometimes more, so the players reacted slower than a person. Losses in fast fights (Palkhed's chase, Haldighati's front, the armies in Single Player) are partly the tool's. The complaints about texts, hidden goals, buttons and the land are not.

**Not done.** Single Player has no leader, and Haldighati has no scout, so "king in a house" and "scout with Auto" could not be done there.

# By hand, Version 75, as somebody who sees it for the first time (queue entry 30)

**Game:** `29ea290` (Version 75) as it is. **By:** Teaser shots recording (the station), one player, 27 December.

**How.** The real page in a hidden, silent Chrome of 1600 x 900, played with the mouse (now and then Escape). Commands of the game were only read, never called. I look at a picture, think, then click; the game stood still while I thought. After the first minute the battles ran at "very fast". So nothing here says whether a battle can be won, and "too quick" weighs less than it sounds. The processor was fully loaded by other tests, so nothing here measures smoothness.

| Played | Level | End |
|---|---|---|
| First Steps | - | done, all 11 tasks, 4:13 |
| Rani Durgavati, Sultan Baz Bahadur | Medium | lost, 6:45 |
| Maharana Pratap, Dewair | Medium | army gone at 6:25, given up at 7:31 |
| Chhatrapati Shivaji Maharaj, Purandar | Medium | lost, 10:01 |
| Single Player, all "Random" (Avanti against Chedi) | Medium | **won, 29:21** |

Checked in the code of **Version 76** (`6e9edd8`), not played: which of these are mended already. It stands with each.

## The ten worst

**1. The Army button takes the Rani away from her men, and that loses the battle.** (Durgavati)
"Army" leaves her out "to stay out of danger" (first picture). But without her at the pass the men lose heart and go home: 67 became 41 in 19 seconds (second picture), and who goes home counts as lost. There is one line, "The men at the pass look round for the Rani", while everything else happens too. The advice at the end speaks only of the high ground, not of her. The map says "Good to begin with" beside this chapter. *Version 76: still so; only a Rani inside a building no longer counts as away.* Idea: in this battle let "Army" take her along, or name her in the task: "The Rani must stand at the pass".

![](by-hand/new_durgavati_1.jpg) ![](by-hand/new_durgavati_2.jpg)

**2. The buttons for the stones cannot be seen at the moment they are needed.** (Purandar)
20 soldiers stand on the second bend, its ring is red, and there is no button (picture). Whenever a number in the list changes, the buttons are built anew and fade in from nothing: `animation: come .3s steps(4) both` in `css/game.css:99`. While the enemy marched through the bend, 26 of 32 looks found them not fully visible, 15 of these found nothing at all (at "very fast"; at normal speed numbers change less often). *Version 76: still so.* Idea: play the animation only when the button is new, not at every number.

![](by-hand/new_purandar_1.jpg)

**3. The whole army is gone, and the game says nothing.** (Dewair)
30 men fell in about 70 game seconds. No message came, and nothing said that one can train new ones. A minute later the task still read "Send riders to its beacon first", while that beacon was burning, with 1010 food in store (picture). In Single Player the same moment is excellent: "Your army before Chedi is beaten, nobody of 16 is left. Gather a larger army before the next march". The reason: that whole part (`army` in `js/tidings.js`, line 83: `if (g.mission || …) return`) is switched off in battles. So are its other hints: nobody gathers stone or gold, much wood and little food, your soldiers strike a building and do not fight back. *Version 76: still so.* Idea: let the beaten army, at least, be told in battles too.

![](by-hand/new_dewair_1.jpg)

**4. Food runs out, and nobody calls.** (Single Player)
At 10:38 the last grove was empty. It stood only in the News: "No more food is near. 6 villagers have gone to other work: stone and wood" (first picture). The words "Rice Fields give more food" are left out when 600 or more are in store at that moment; I had 630. Two minutes later I had 149 and nobody was bringing food. The first message came at about 16:00, and it names the Market, not the fields (second picture). *Version 76: with less than 600 the player is now called, but with 600 or more it is still only the News, without the fields.* Idea: call when nobody brings food and the store falls below 300.

![](by-hand/new_single_1.jpg) ![](by-hand/new_single_2.jpg)

**5. First Steps: "the tree in the ring" is not on the screen.**
The task speaks of a ring that one does not see (first picture). "Show me where" would help, but it is at the very bottom, below "End the lesson". When one gets there, the ring is half hidden in a thicket (second picture). The ring for the march later is half hidden, too.

![](by-hand/new_steps_1.jpg) ![](by-hand/new_steps_2.jpg)

**6. The valley is awake before one has understood how it works.** (Dewair)
Riders must stand at the beacon first. I had put them there; then "Army", the obvious button for the attack, took them away again (first picture). After the first post a messenger rides off: "Catch him!" Eight game seconds later the second post was awake (second picture), and within a minute the whole valley. Idea: riders at a beacon stay there when "Army" is pressed.

![](by-hand/new_dewair_2.jpg) ![](by-hand/new_dewair_3.jpg)

**7. The first hint does nothing for four minutes.** (Durgavati)
"Visit the villages with the Rani's elephant to gather men" stands there from the beginning (first picture). She stood in the village from 0:30 to 4:50 and nothing happened. It counts only after "The army is ready" is pressed (second picture). Nothing says so.

![](by-hand/new_durgavati_3.jpg) ![](by-hand/new_durgavati_4.jpg)

**8. Too much at once, and the buttons move away under the hand.** (Purandar)
When the battle begins, about 13 lines and 2 buttons appear together (first picture). "One heap has nobody beside it" does not say which one. The buttons slide down or up with every line that comes or goes: 23 pixels between the second picture and my click were enough to roll the wrong heap down an empty path. It asks nothing even with "0 there", and there is only one heap for each bend.

![](by-hand/new_purandar_2.jpg) ![](by-hand/new_purandar_3.jpg)

**9. The hunt for the last houses.** (Single Player)
The match was decided at 21:05, when the hall of Chedi fell; it ended at 29:21. Chedi went on building, even a whole new hall (first picture). The number went from 1 up to 3 and down to 2 (second picture). The rings on the small map and the count help much, but eight minutes of it are dull. *Version 76 has a rule for it: a kingdom without a hall and with 8 people or fewer asks for peace. Not played by hand.*

![](by-hand/new_single_3.jpg) ![](by-hand/new_single_4.jpg)

**10. After the bell nobody says that the danger is over.** (Single Player)
The bell is strong: 16 villagers in the hall, all attackers dead. But then they sit there, no goods come in (from 11:06 to 11:35 not one), Idle shows 0, and only the button "Come out" shines, and only if one chooses the hall (picture). Idea: "The enemy is gone. Let the villagers come out", with the button.

![](by-hand/new_single_5.jpg)

## Smaller things

**Everywhere**
- The title page does not say where a beginner starts. "First Steps" is only at the bottom of "How to Play".
- After buying an improvement, the buttons beside it change places. Where "On foot 15% tougher" was, "Gather point" is now.
- "Point at the map to set where new units gather" sounds like an order; it comes just from choosing the hall. A flag set a little beside a grove leaves new villagers idle beside the fruit.
- "Demolish" stands beside the soldiers one trains. Three spearmen have 16 order buttons; a villager in the first age has 22, ten of them grey.
- "Keep Shivaji Maharaj safe (101%)" after buying Quilted Coats (`js/missions/kit.js`, `health`: rounded up). *Version 76: still so.*
- Names of places shine through messages and the task list ("Pass", in Durgavati's battle).
- The task list covers buildings just put up at the left edge (Dewair).

**First Steps:** about 45 seconds of waiting for wood; "Show me where" drops the building one has just chosen; "Choose a villager first" does not say what for; the hall's circle of reach lies beside the golden ring and looks like it.

**Durgavati:** the picture below left chooses the Rani but does not show her, the one at the top right does. Villagers who join "will work for the army" but stand idle to the end. The same story is told on the map page and again on the story page. The history came before the word "Defeat" (*mended in Version 76*). "At most 60" of 66 go at once (*better in Version 76: the next press takes the others*).

**Dewair:** Bhamashah goes into the fight with "Army" and is wounded, while the two leaders are spared. "Leaves the cart" is said when the cart is gone.

**Purandar:** "a white ring marks its bend", but the ring is golden. New men stay beside the barracks while the Maharaj fights at the gate; 1550 food lay unused at the end.

**Single Player:** in the box at the top the line "Medium: The usual start, and a rival who grows as you do" is cut through the middle by the tile "Random land" (picture). New soldiers come out one at a time straight in front of the attackers: "nobody of 6 is left". Seven stone workers build a field, one farms it, the others go for wood and none back to the stone. The last page says Chedi raised 28 buildings and lost 45 (*mended in Version 76: building sites no longer count*).

![](by-hand/new_single_6.jpg)

**Once, not again:** the page stood still for 95 seconds around the press on "The army is ready" in Dewair. Measured again in a page of its own, the longest pause was 0.3 seconds. The laptop was fully loaded.

## What is good and should stay

- **Single Player tells one what to do better than any battle:** where the enemy lives, when he trains, when he comes, why a march failed, "Strike now, before its villagers build it again", how many houses are left. The next age says what is missing for it. I lost 16 men, understood why, and won. It is the pattern for the battles.
- Reasons for every place where one cannot build ("Nobody has been there yet. Send somebody to look first").
- The News with times and an eye that leads there. The small table "Food 5, Wood 16" when nothing is chosen.
- The market: prices, and that each sale makes it cheaper, understood at once.
- The stones of Purandar, when they do roll: 17 men swept away, the best moment of all five games.
- "Begin now, 17:07 early?", the bars for the beacon and for the weapons, the wounded leader with "Go inside".
- Purandar's end says at once why: "Too few men were left to close it".

**Not done:** normal speed for the battles, other window sizes, a touch screen, sound.
