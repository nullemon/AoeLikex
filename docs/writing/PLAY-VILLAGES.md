# The battles that begin with a village, played by hand

Played on the update that is not online yet (patch 20 on the newest version). Medium, mouse and keyboard only, a slow hand: one order takes two to three seconds. Screen 1366 x 768. Up to three tries for each battle. The Stone was left out.

This report grows after each battle. Points of PLAY-NEW.md and PLAY-BIG.md are not repeated.

## Results so far

| Battle | Result | Tries | Minutes | Village first: is it clear? | Time |
|---|---|---|---|---|---|
| Khatoli | won | 2 | 17:12 lost, 16:31 won | yes, at once | right |
| The Guests | won | 1 | 16:28 | yes, at once | right |
| Umrani, The Lake and the Seven | won, but not fairly (V1) | 2 | 7:49 lost, 18:28 won | yes, at once | right |

## The worst points first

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
