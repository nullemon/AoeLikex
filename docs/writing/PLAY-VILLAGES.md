# The battles that begin with a village, played by hand

Khatoli, The Guests and Umrani were played with patch 20 on the newest version. By then the update was online, so everything from Diwani on was played on the newest online version (32825ed3) without the patch. The files of the points V1 to V11 were the same in it, so those points still stood. Medium, mouse and keyboard only, a slow hand: one order takes two to three seconds. Screen 1366 x 768. Up to three tries for each battle. The Stone was left out.

The report is complete: six battles and one open match. Points of PLAY-NEW.md and PLAY-BIG.md are not repeated.

## Results so far

| Battle | Result | Tries | Minutes | Village first: is it clear? | Time |
|---|---|---|---|---|---|
| Khatoli | won | 2 | 17:12 lost, 16:31 won | yes, at once | right |
| The Guests | won | 1 | 16:28 | yes, at once | right |
| Umrani, The Lake and the Seven | won, but not fairly (V1) | 2 | 7:49 lost, 18:28 won | yes, at once | right |
| Diwani, The First Year | won | 3 | 8:09 lost, 11:14 lost, 15:07 won | yes, at once | right |
| Mahoba | won, but first counted as lost (V12) | 2 | 12:39 lost, 18:14 "never set out", from the saved game 19:02 won | yes, at once | right |
| The Kings of the Forest | won | 2 | 13:46 lost, 12:14 won | yes, at once | right |
| Open match, Kalinga against Utkala, all settings as offered, Medium | **won** | 1 | 33:56 | - | right |

## The worst points first

(The numbers stay as they were, so that they can be named. The order is the worst first.)

### V12. Mahoba: the battle is won, and then lost, because "the army never set out"
This is the worst one, and it is new in this version. My army had marched from the village to the lake, taken a village, beaten Udal twice, driven back the band from the gate, and beaten Alha. At 18:08 the message said "The field is won!". Six seconds later the page said: "**The army never set out.** The army waited until all of Mahoba knew where it lay. Then it went home without a battle."
Before that, at 15:45, in the middle of the fight against Alha, came the warning "The army has not moved, and the scouts of Mahoba have counted every man." I thought it was a mistake and did not follow it.
**Why:** `prithviraj_early.js`, lines 294 and 295. `led(g)` in `kit.js` only remembers an order if it is *asked* while a soldier is carrying the order out. Here it is asked for the first time after 570 seconds of the battle. All orders before that are forgotten. Whoever brings the army to the lake and lets it drink and fight there, as the battle asks, gives no order for minutes, and loses.
**Better:** ask `led(g)` in every step from the beginning, for example as the first line of the step. The same words stand in `sanga.js` (line 89, asked only from the fourth attack on) and in `shivaji_salher.js` (line 97, asked only after 240 seconds). There too a player who gave the orders early is taken for one who gave none. For these two I have only read it, not seen it.

![Left: the field is won. Right: six seconds later](played/vil-mahoba-never.jpg)

![The warning, in the middle of the last fight](played/vil-mahoba-warning.jpg)

### V13. Diwani: three lords count as beaten in one second, without a fight
If one attacks while the lords are "on their guard", every camp sends its men to help. That is a good rule. But in the same second those lords are counted as beaten: "Malik Ahmad is going home with those who are left", and the same for the others. The panel jumped to "Lords beaten: 3 of 5" at 6:57, and each time "Men from the villages" came to join me. The men who were sent do not go home. In my first try 123 men stood at Golconda, and I lost. In my third try it happened again with one lord (24 men sent, beaten one second later), and it helped me to win.
**Why:** in `krishnadevaraya.js` a camp is beaten when three men or fewer are in it (line 104). Line 101 has just sent 9 of 10 away.
**Better:** a lord whose men are on the way to another camp is not beaten. Count his men there too, or wait until they have fallen.

![The News: every camp sends help, and in the next line its lord is going home](played/vil-diwani-three-lords.jpg)

### V1. Umrani: Bahlol Khan is announced, and in the same moment the battle is won
At the end of the second part, at Nesari, the message says "Bahlol Khan himself is in the pass!". In that same second the page of victory opened. He and his whole last body, the largest of the five, never fought. I had 15 soldiers left and would very likely have lost.
**Why:** in `shivaji_umrani.js`, `pass()`, the enemies are counted at the top (`foes`), before the new body is put on the field. The line at the end wins the battle if the last body has been sent and five or fewer of the *counted* enemies are left. So it happens to everyone who has beaten the fourth body in time.
**Better:** count anew before that line, or do not look at it until some seconds after the last body has come.

![Left: one body still to come. Right: the message has just come, and it is the page of victory](played/vil-umrani-khan.jpg)

### V2. "Army" chooses four men instead of sixty
With more than 60 soldiers, the button "Army" takes the nearest 60. If it is pressed again within a minute, it takes only the rest. This happens even when orders were given in between, or another person was chosen. So "Army" at the worst moment gave me "4 of 64", "15 of 61", "8 of 68" and "1 of 68 soldiers are chosen". My order to attack went to those few, and the sixty stood still. This cost me much of the last fight in the first try at Khatoli. Every battle with a village now brings more than 60 soldiers, so it will happen to everyone.
**Better:** once an order has been given, or something else was chosen, "Army" begins again with the nearest 60. Only two presses directly after each other should give "the others".

![Four archers are chosen, the line stands still](played/vil-army-four.jpg)

### V3. Khatoli: the last riders are announced and never fight
In my won try the message "His last riders come round both wings!" came at 14:54. At 14:58 the Sultan's banner turned back, and everybody fled. In four seconds those riders cannot have crossed the field. (I was looking at another place then, so this is worked out from the times and the rules.) The rule in `sanga.js`: the Sultan can be driven off when less than 30 of 100 men of the fourth army are left. The twelve last riders alone are just under that. In my lost try they had time to come.
**Better:** the Sultan can only be driven off when the last riders have come to blows, or half a minute after the message.

![Seconds between the message and the end](played/vil-khatoli-last-riders.jpg)

### V4. Khatoli: the fresh men stay behind in the camp
Before attacks 2, 3 and 4 the message says "Fresh men of Mewar have come up behind the banner." They do not stand behind the banner. They stand among the tents of the camp, out of the picture, and do nothing. When the Sultan himself came, more than ten horsemen stood in the camp while the line fought for its life. They only moved when I gave them an order.
**Better:** let them ride up to the line by themselves, or let the message blink on the small map and say "in the camp".

![Horsemen waiting in the camp during the last attack](played/vil-khatoli-reserve.jpg)

### V5. The Guests: the last fight against Ulugh Khan is a riddle, and the victory an accident
When my army reached the camp, Ulugh Khan rode out alone. The panel said only "Beat the men before his tents". My soldiers crowded round him instead, but he cannot fall below a certain health while more than eight of his men stand. Nothing says so. So 47 soldiers hit one man who could not be beaten, and 40 seconds later 13 were left. At the end he rode on to the pass, and there Muhammad Shah, who had stayed behind, drove him off almost alone.
**Better:** as long as he cannot be beaten, let him stay among his tents, or say it: "Ulugh Khan will not give way while his men stand. Beat them first." The small map should show where they are.

![The crowd round Ulugh Khan, and 40 seconds later](played/vil-guests-khan.jpg)

### V6. "The army is ready" begins the battle with one click, and cannot be taken back
I had a building in the hand and wanted to place it at the top left. The click fell on the button. The battle began at once, more than four minutes too early. Nothing asked me, and nothing brings the time back. This was in Umrani, and I lost that try. The button stands in the same place in every battle with a village, over ground on which one builds.
**Better:** while a building is in the hand, the button should not take clicks. And as long as more than a minute is left it could ask once: "Begin now? The enemy comes in 4:12."

![Left: before the click. Right: the battle has begun](played/vil-ready-button.jpg)

### V7. Khatoli and The Guests have no line that says why the battle was lost
The new line under the story on the page of defeat is there for few battles only. After my defeat at Khatoli the page said that the Maharana was carried from the field. It did not say that my army had been beaten a minute before, and not what to do better.
**Better, for Khatoli:** "The line broke when the Sultan himself came. Next time keep the Maharana behind it, and bring up the fresh men who wait in the camp."
**Better, for The Guests:** one line for each leader, and one if too many went down the hill too early.

![The page of defeat at Khatoli](played/vil-khatoli-defeat.jpg)

### V8. The Guests: town and army are far apart, and nobody says so
The village lies far to the east of the pass. Three villagers join near the army and stand there idle. A newcomer does not know which of the two places is meant for building. I built the barracks near the pass, with one of these three. That was the best thing to do, but nothing hints at it.
**Better:** when the three join, say "Three villagers have joined at the pass. They can build a barracks here."

![Left: the village. Right: the pass](played/vil-guests-far.jpg)

### V9. Khatoli: the end speaks of a leg he did not lose
In my won try the Maharana was wounded once. The panel said "He has lost an arm". The page of victory says that he had paid "with an arm and a leg". It is true in history, but it does not fit the battle just played.
**Better:** "The Maharana had paid dearly for this day, and he still sat upright."

### V10. Umrani: ten months later the village has no people, and the work was for nothing
Between the two parts all people leave the field. At Nesari my town of 19 villagers stood there with its fields and nobody in it. 1870 wood and 860 food were left over, and nothing says that they do not count any more. The rules also take over only 22 of the riders one has left. I came to the evening with more than 40.
**Better:** one sentence when Nesari begins: "Ten months have passed. Only the army is here now." And let all riders who are left count, or say how many come.

![The town at Nesari, without people](played/vil-nesari-village.jpg)

### V11. Umrani: the rule about the three waters comes too late
The first try was lost because my whole army stood at the lake, and the enemy drank at the two pools. That there are three waters, and that one has to watch all of them, is not said while there is time to prepare. The message "They are riding for the west pool!" comes when it is nearly too late.
**Better:** in the first minutes: "There are three waters: the lake and two pools. Put riders at each." In the second try I did that, and it became a good battle.

### V14. Diwani: the alarm rings, and nobody comes
While one builds, the panel counts down "The Sultans' army comes in ...". At zero: "The Sultans' army is here. Every man to his place!" But nobody comes, and that is right, because in this battle the player goes to them. The next line says "On their guard, wait 0:59". So the first message is wrong, and a newcomer stands ready at the village and waits.
**Better:** this battle needs words of its own, as Mahoba has them ("The army breaks camp in ..."). For example: "The army is ready in 4:51", and at zero: "The army is ready. Now go to the lords, one after the other."

![The alarm, and nobody there](played/vil-diwani-false-alarm.jpg)

### V17. The Kings of the Forest: "The sacks are empty", with 2280 food in the store
In this battle the army lives on "Grain for 3:55", and when it is gone the battle is lost. At the same time the village goes on farming, and the bar at the top showed 2280 food. In my first try all four kings had joined, 79 soldiers stood before the great king, 44 of his men were left, and then: "The sacks are empty. An army cannot eat leaves." With the two numbers in one picture nobody understands that.
**Better:** either the village helps: "500 food sent after the army: one more minute of grain", with a button. That would give the village a use for the whole battle, and I would like it best. Or one clear sentence when the march begins: "The village is too far away. The army has only the grain on its carts."
**Also:** the line that says why the battle was lost always gives the same advice: "Each king who joins brings grain: march to the nearest ring." (Read in the code.) It is the wrong advice for somebody who had already won all four. For four kings better: "All four kings had joined, but the way was too long. Next time wait with the army at the first ring before the march begins."

![2280 food at the top, grain for 14 seconds at the left](played/vil-kings-grain.jpg)

### V18. Open match: "Idle" finds the villagers only one at a time
When a grove or a quarry is used up, all its people stop at once. At 13:48 the message said that 13 villagers had stopped work, and at 14:07 the button showed 15. Each press chooses one of them, and the next press the next. With a slow hand I needed until 19:15 to get them all back to work: five minutes in which up to a third of my people stood still. I helped myself by drawing a box around them, but they often stand among the houses, and then one catches working people too.
**Better:** a second press, or a double click, on "Idle" chooses all who wait near the first one. "Army" already works like that, for 60 at a time.

![15 villagers wait. The button chooses one](played/vil-open-idle.jpg)

### V19. Open match: the end comes earlier than the panel says
The panel says "Destroy all buildings of Utkala" to the last second. The match ended while two stores of Utkala still stood untouched, because the last of its people had fallen. The rule is good, nobody wants to hunt for an empty barn. The page explains it too: "Nobody is left to fight for Utkala." But the panel should name it, for example: "Destroy all buildings of Utkala, or leave nobody to fight for it."
**Small:** on the same page Utkala has trained 113 soldiers and lost 114. For Kalinga it says 104 trained, but the kinds in the row below make 105.

![33:49, seven seconds before the victory: two stores of Utkala still stand](played/vil-open-last.jpg)

### V15. Mahoba: villagers count as soldiers
The panel says "Men left: 74. At least 5 must stay", but the army has 50. The other 24 are villagers and others who never march. So the number says nothing about the danger. For the way home it says "At least 23 must stay", and 19 of the 58 are villagers in the village.
**Better:** count only those who march.

### V16. Mahoba: the first defeat does not say what was wrong
In my first try the army stood on the south shore of the lake, close to the town. There it ran into Alha's men and into the town by itself, far too early. So Alha came before the men had drunk, and before Bhuvanaikamalla's promised elephants were there. The page said only that Prithviraj Chauhan was badly wounded and carried away.
**Better:** at the lake: "Stay on the north shore. Too near the wall, all Mahoba comes out." And on the page: "Next time let the men drink in peace on the north shore, and wait for the elephants."

## Battle by battle

### Khatoli
- **Is it clear that one builds first?** Yes. The first message, the panel and the clock all say it. The story before the battle does not speak of it, but that did no harm.
- **Time:** about seven minutes. I was busy the whole time, began with 35 soldiers and had 62 to 65 when the enemy came, and never waited.
- **Every promised enemy?** Attacks 1, 2 and 3 came with all their lines and fought. The Sultan came with his elephants, and so did "more riders and swordsmen". The last riders did not (V3).
- **Tries:** two. The first was lost at 17:12, when the Sultan's own attack broke my line; the second was won at 16:31. The difference: when the Sultan came I had 79 soldiers instead of 63, and the Maharana, whom I had kept behind the line, was at 100% instead of 48%. Medium is fair here.
- **After the defeat:** the page tells what happened, not why (V7).

### The Guests
- **Is it clear?** Yes, and the first message also tells the plan: stay on the height, go down only at the end.
- **Time:** about six and a half minutes. Enough, but the long way between town and pass eats some of it (V8).
- **Every promised enemy?** Yes. Three attacks, each with its second line, came up and fought. Ulugh Khan's last guard came out and fought hard. The fresh riders come only if one is too slow.
- **Tries:** one, won at 16:28, but with two soldiers left, and more by luck than by a plan (V5).
- **After a defeat:** not seen, since I won. There is no line for it (V7).

### Umrani, The Lake and the Seven
- **Is it clear?** Yes. The message even names the building this battle needs, "Build a stable".
- **Time:** seven and a half minutes. Enough. I came to 25 + 25 riders and never waited long.
- **Every promised enemy?** In the first part yes. In the second part four bodies of five; Bahlol Khan himself never fought (V1).
- **Tries:** two. The first was lost at 7:49. I had begun it by a wrong click more than four minutes early (V6), and all my riders stood at one water. The second was won at 18:28.
- **After the defeat:** "They have reached the water. Bahlol Khan's horses had drunk." That is clear. What to do better is not said (V7): "Next time leave riders at all three waters."
- The question in the evening, let him go or let him fight, is good. That Shivaji Maharaj's letter follows makes it better still.

### Diwani, The First Year
- **Is it clear?** Yes: gather, build, train. The white rings on the small map and the words "Attack while the lords quarrel" are good too. Only the alarm is wrong (V14).
- **Time:** a little over six minutes. Right. I was busy the whole time, and began with 70 to 74 soldiers. Later, the pauses of about a minute between the camps are just long enough to train new men.
- **Every promised enemy?** The five lords are there, but see V13. One of them always packs and goes home without a word, and also counts as beaten; the message says so, and it is a nice touch. The Sultan rode out, and the last men at Kovilkonda fought, with fresh men from the gate.
- **Tries:** three. First, 8:09: I attacked while they were on guard. Second, 11:14: my fight against Bijapur took so long that the lords agreed. Third, won at 15:07, because I did what the page of defeat had said: horsemen stood on the roads and stopped both letters. After that Golconda was beaten in 18 seconds, with hardly a man lost. **This is the best advice in all these battles, and it works.**
- **After a defeat:** the page always has a line "Next time". After the first defeat it spoke of rest and letters. The true reason was that I had attacked while they were on guard; that would be worth a line.

### Mahoba
- **Is it clear?** Yes, and it has words of its own: "The army breaks camp in 6:13".
- **Time:** a little over six minutes. Enough: 44 to 50 soldiers. Later one waits about four and a half minutes at the lake. That is not too long, because the band from the gate and Udal come in between.
- **Every promised enemy?** In the second try yes: Udal, the elephants of the friend, the small band, Udal from the north, Alha's foot soldiers, Alha himself. All came and fought. In the first try the friend never came (V16).
- **Tries:** first lost at 12:39 (V16). In the second the field was won at 18:08, and the battle was called lost at 18:14 (V12). I had saved the game at 18:08. From there I gave the order to go home at once, and won at 19:02 with 29 men home. The way home is short and a little empty: the riders of Mahoba come 13 seconds before the end and reach nobody.

### The Kings of the Forest
- **Is it clear?** Yes, and the first message also tells the plan: "Take the back path and go straight for the king. Spare his men, for they will soon be with us." The rings and the names on the small map lead well. This is the clearest of the six battles, and for me the most beautiful one.
- **Time:** six and a half minutes. Right. 48 soldiers both times. Food was short, wood was left over. The bushes at the lower edge of the village look like trees, but cannot be cut; my villagers walked there and stood idle.
- **Every promised enemy?** Yes. All four kings had their men, the great king had 53, and at the end "the last men of the valley" really came down from the hills and fought.
- **Tries:** two. The first was lost at 13:46 for want of grain (V17). In the second I sent the army to the first ring *before* the march began, and went from king to king without a rest. That saved almost three minutes: 12:14, with 1:36 of grain left. It is allowed, and it is a fine thing to find out, but only somebody who has lost once will find it.
- **After the defeat:** the page says that the sacks are empty. That is clear. The advice is only right for somebody with few kings (V17).

## The open match
"The coast of Kalinga, 400 BCE", Kalinga against Utkala, all settings as the game offers them, Medium. **Won at the first try, after 33:56.**

![The page of victory](played/vil-open-victory.jpg)

**How it went**

| Time | |
|---|---|
| 6:35 | Nagar Age reached |
| 10:10 | first attack of Utkala, small. Ten soldiers beat it off, one villager fell |
| 14:23 and 15:41 | two more attacks. My 18 soldiers became 13, the tower burned |
| 14:32 | Kila Age reached. Utkala followed at 16:51 |
| 19:44 | the big attack, with chariots, elephants and archers. The tower in the north-east fell, about twenty soldiers too. It was close |
| 24:13 | Utkala reached the Shahi Age. I never did |
| 24:42 | the last attack was stopped before my houses |
| 26:05 | I went out myself with 55 soldiers, four of them elephants, and more came after |
| 28:55 | inside the town, round the open end of the wall |
| 31:14 | the Royal Hall of Utkala fell |
| 32:05 | "Only 6 buildings of Utkala are left" |
| 33:56 | victory |

**How it was won.** 35 villagers, 104 soldiers in all, 77 of them lost. Food was always short and wood was always left over. Selling wood in the Market and buying food with it was what made the second army possible. Nine elephants did the work in the enemy's town; only one of them fell.

**What is good and should stay**
- The attacks grow step by step. Each one could just be beaten off, and none came out of nowhere.
- "Only 6 buildings of Utkala are left: destroy them to win", with blue squares on the dark map. That took away the long search at the end.
- "The Royal Hall of Utkala is destroyed. Destroy the other buildings too: only then is the match won." It came at the right moment.
- "The food here is used up... 10 villagers wait... Build Rice Fields" says what happened and what to do.
- "No soldiers are chosen, but the Barracks. New people would walk to the enemy and gather there. Right click again if you want that." This saved me from a real mistake.
- 34 minutes, and I never had to wait for anything.

**What a slow hand notices**
- The idle villagers (V18). This was the only thing that really cost me something.
- For the first 26 minutes I did not know where Utkala was. Its men always came from the north, that was the only sign. For Medium one line after the first attack would help: "The scouts followed them: they came from the north."
