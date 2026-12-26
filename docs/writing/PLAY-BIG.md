# Playing the big release: one open match, three battles, a defeat on purpose, the end pages

Version played: `a3cc37f` of `claude/wizardly-curie-rkbddg` (the copy was two commits later; those two change no part of the game). Only mouse and keyboard, by a slow hand: one order about every 3 seconds, and the game stood still while I thought. 1366x768 unless something else is said. The browser was muted and reported no error. No game file was changed. "In the code" means that I looked there afterwards for the reason. What stands in PLAY-NEW.md is not reported again.

**In short:** the new end pages, the Royal Hall and the Vidyapitha are beautiful and work. Kasahrada is an excellent battle. The two others mislead: Out of Panhala hides where to go, and First Tarain punishes whoever follows its own advice. No page of defeat says what to try next.

**The six to mend first:**
1. Out of Panhala: mark the road (B1).
2. Out of Panhala: the riders must stay away while they believe the trick (B2).
3. First Tarain: the advice about the archers is the wrong way round (B3), and whoever gives no order is blamed (B4).
4. One line "Next time:" on every page of defeat (C).
5. The open match: say when an army is lost, and warn before the end (A1, A2).
6. The button "Next battle" is too narrow (D1).

## A. One open match on Medium

Large land, Gram Age at the start, Magadha against Vajji. **Defeat at 32:23, first try.** Up to 28 minutes at normal speed. Then all 26 soldiers were sent to Vajji at fast speed while I traded at home, and they died before his gate. After that I did not defend any more, to see the page of defeat. So the last minutes say nothing about fairness, and **a victory in an open match on Medium was not seen**.

| Game time | What happened |
|---|---|
| 7:46 | Nagar Age |
| about 9:45 | Vidyapitha ready |
| 10:03 | First attack: Archery Yard and Barracks lost |
| about 14:45 | Second attack: both lost again |
| about 15:35 | Kila Age |
| 19:40, 24:25, 27:00 | Three attacks, all beaten off; the last with elephants and a stone thrower |
| 27:46 | My army marches to Vajji; at 29:46 nobody of it is left |
| 32:23 | The last villager dies: defeat |

### A1. A whole army dies and nobody says so
At 28:49 twenty soldiers stood before the enemy gate, at 29:46 none. News had only "Your people are under attack", the same words as for one lost scout. **Wish:** "Your army before Vajji is beaten, 3 of 24 are left", with the eye that shows the place.

### A2. The end comes without a warning
"Nobody is left to fight for you": the match ended with the last villager, while by the count of the end page a few buildings still stood and 1963 food lay in store. The rule itself is fair: in the code (`js/game.js:1413`, `deserted`) one goes on as long as a building stands that can train somebody one can pay for, so the hall must have been gone. But nothing said that the hall had fallen or that the last people were dying. **Wish:** "Your Royal Hall is lost" and "Only 3 of your people are left".

![The end of the open match](played/big-open-defeat.jpg)

### A3. The first attack comes before one knows that soldiers are needed
At 10:03 I had two spearmen. The warning "Your buildings are under attack" comes only when the first building is already hit. From the third attack on it was fair: 16 to 29 soldiers and one archer tower beat them off. All five attacks hit the same northern corner. **Wish:** on Medium, one line at about 7:00: "Vajji is training soldiers. Build a watchtower or a Barracks."

### A4. The attackers stand hidden behind the building they burn
At 10:57 the Barracks burned, and I saw only small health bars on its roof: not who, and not how many. **Wish:** show enemies through the building in their colour, as is already done for my own man behind the gate of the Royal Hall.

![Somebody burns the Barracks](played/big-hidden.jpg)

### A5. My soldiers looked on
Two spearmen stood a few steps from the burning Barracks for about a minute without moving; in the second attack four did. In the code they are meant to help (`js/game.js:1240` to `1248`). Perhaps they stood just too far away; that is a guess. When I sent them, they ran after the enemy across the whole land and died there. **Wish:** help from anywhere in the town, and turn back at its edge.

### A6. The Idle button takes one man at a time
That villagers stop is known (M2). New is how hard it is to mend: at 21:00, 22 of 38 were idle, later up to 28. Each press takes one man and moves the view (`js/main.js:119` to `125`). **Wish:** a second press, or Shift, takes all idle people.

### A7. Cut words at 1366x768
- The last button of the villager shows only "Dis" (Dismiss), from the Nagar Age on.
- The row of soldiers in training runs out of the panel of the Barracks.
- Elephant Yard: "Mahashilakantak" and "Elephant Arche".
- Vidyapitha: "The bow and the art of", "Healing and the care of ani", "Numbers and".

![Dismiss is cut](played/big-dismiss.jpg)

![Three headings of the Vidyapitha are cut](played/big-vidya.jpg)

### A8. Ruins come and go
At 15:22 the ruin of the Archery Yard lay there, at 15:24 there was only clean grass, at 15:32 it was back. In the code a ruin is drawn only while one of my people sees the place (`js/render.js:267`). **Wish:** a ruin once seen stays.

![The same place at 15:22 and at 15:24](played/big-ruin.jpg)

### A9. Smaller things
- Space with four scattered spearmen chosen shows an empty meadow, probably the middle between them. Better: go to one of them.
- What one cannot pay turns grey in the market. Grey gold then looks like stone.
- The mango tree is full of yellow fruit but gives wood; the groves beside it give food.
- The large portrait of a villager or spearman is a small picture made big, one sees the squares. Those of buildings are sharp.
- The question "Send away this one for good?" is kept in News.

### A10. The Royal Hall, the Vidyapitha
**Royal Hall: very good.** Beautiful in all three ages seen (Gram, Nagar, Kila; the Shahi Age was not reached). I clicked ten places in the Kila Age, among them the court floor, the gate, roofs and flag: all ten chose the hall. People walk into the court, one sat down there, nobody got stuck. A man behind the gate is drawn as a white outline. From far away he is easy to miss.

![A villager in the gate of the Royal Hall](played/big-hall-court.jpg)

**Vidyapitha: good.** Easy to find, 22 studies in five groups, with cost, time and what is still closed. Several run at once, and each one tells what it did when it is done ("Fields are harvested 15% faster from now on"). Ten of the 22 were done. I could check two effects: villagers had 40 health instead of 30, and studies took 38 seconds instead of 45. Only the building itself was ready without a word.

### A11. For the cause of the straight puddle edge (M8)
It showed again, at 21:00 as the corner of a **square** and in Out of Panhala several times. That fits what the code does: `js/puddles.js` keeps the land in pieces of 256 pixels and paints them one after another, about 2.5 milliseconds in each frame (`draw`). A piece that has no picture yet is filled with plain wet colour and no water (the line with `plain && w`), beside a finished piece full of puddles. So the edge is seen whenever the view jumps, longer on a slow machine. The cure need not touch the rain itself: let the water of a new piece come in softly over about a second, or paint one ring of pieces around the view ahead of time. I read this and did not try it out.

![21:00: puddles only above and left of the corner](played/big-puddles.jpg)

## B. The three battles

All on Medium at 1366x768, from the campaign map. So that the later battles were open, I set the earlier ones as won by hand.

| Battle | Tries | Result | Time of each try |
|---|---|---|---|
| First Tarain | 3 | lost, won, won | 3:45, 3:44, 3:56 |
| Kasahrada | 1 | won | 4:06 |
| Out of Panhala | 5 | four times lost, then won | 1:22, 3:31, about 3:35, 2:53, 1:56 |

A fourth First Tarain, lost on purpose, is in part C. Third Tarain and that one ran at 1920x1080.

### B1. Out of Panhala: the road is shown nowhere, and it is not where one looks
The goal says "Bring Shivaji Maharaj to the road in the west". So I sent the palanquin to the western edge of the small map. That is wrong twice:

- the road is **not at the edge** but well inside the map, about a sixth of the way in from the left;
- nothing marks it: no ring on the land, no dot on the small map, no word. "Still to go: 2.6 km" is measured in a straight line, so it shrinks also when one walks into a valley with no way out. In the third try the palanquin stood in such a valley at "1.6 km" for over a minute, and nothing said that there is no way on.

After three defeats I looked the place up in the code (`js/missions/shivaji_rain.js`, `EXIT`). Only with that did I win. **Wish:** a ring on the land and a dot on the small map, as Kasahrada does so well, and the distance measured along the way.

![The small map, enlarged. The yellow ring is mine: there is the road](played/big-panhala-map.jpg)

### B2. Out of Panhala: the riders go home at once, and their home lies on the way out
The hint says: "When their riders follow it, bring the Maharaj out by the other way." The riders catch Shiva Kashid after about 25 seconds. The page then says "They believe that they have caught the Maharaj", which sounds like a free road for two minutes. But in the code the riders ride straight back to their camp as soon as the palanquin is opened, and the camp stands beside the way to the road. In the fourth and fifth try all 20 riders were waiting there at 1:08. The trick bought nothing.

The victory was therefore a plain fight, 25 Mavalas and Bajiprabhu Deshpande against 20 riders in front of their own tent. It is not the escape that the story tells. **Wish:** while they believe it, the riders bring their prisoner to Siddi Jauhar and stay away from the road, and come back when the lie is found out.

![1:11, the riders are back at their camp and have stopped the palanquin](played/big-panhala-camp.jpg)

### B3. First Tarain: the advice given is the worst way to play it
At 0:07 the game says: "Keep spears and elephants in front, and the archers one step behind them: then their horse archers are shot at too." At 0:14: "Hold the line here." I did exactly that, with the button Hold (second try). The horse archers stood out of reach and shot the front row dead. By 1:36 the army had gone from 46 to 24: both elephants, all 12 spearmen and 5 of 6 swordsmen. My 12 archers stood one step behind, could not reach, and did nothing. **Not one Ghurid fell.**

In the third try I did the opposite and put the archers **in front of** the elephants, then Hold. By 0:50 eight Ghurids were down (22 to 14) and I had lost nobody.

**Wish:** either change the sentence ("Archers in front until their lancers charge, then behind the spears"), or let archers on Hold take the few steps they need to shoot back.

![1:20, second try: the front dies, the archers behind stand idle](played/big-tarain-hold.jpg)

![1:06, third try: the archers in front, nobody lost](played/big-tarain-archers.jpg)

### B4. First Tarain: who gives no order is blamed for going forward
In the first try I read the messages and gave no order for a minute and a half. My men ran after the horse archers by themselves. At 1:32 came "The line went forward too early! The other clans are not here yet, and the enemy comes from both sides", and a larger second line rode in as punishment. Forty seconds later 7 of 46 men stood. In the code (`js/missions/prithviraj.js`, `T.rush`) only the place of the men counts, not whether an order was given; `T.led` already knows that. **Wish:** punish only after an order. Before the first order, let the men stand where they are.

![1:33, first try: blamed, with no order given](played/big-tarain-early.jpg)

### B5. Out of Panhala: the palanquin stops and does not say so
As soon as two enemies come near, the bearers drop their order (`u.order = null`). When the enemies are beaten they do not go on. At the guard fire I waited 24 seconds with every enemy dead before I saw it. **Wish:** go on by themselves, or say "The bearers have stopped".

### B6. Out of Panhala: left alone for three seconds, and the battle is over
In the first two tries the palanquin was caught away from its men, and the battle was lost with all 21 Mavalas alive. Given the same order they do not stay together: in the code the palanquin walks 1.6 and a Mavala 2.8. The warning "The Maharaj is surrounded!" stood for one to three seconds, too short for a slow hand. What helps is selecting the army and pressing **Guard** on the palanquin: then they walk round it as they should. But no text says so. **Wish:** the escort guards it from the beginning, or the hint names Guard. Eight seconds instead of three on Medium would also help.

### B7. Out of Panhala: two equal palanquins
Both cards say only "Palanquin". Which one carries the Maharaj stands in the goal text ("from the northern gate"), but no gate is named on the land. **Wish:** the cards "Shivaji Maharaj" and "Shiva Kashid".

![The two palanquins at the beginning](played/big-panhala-two.jpg)

### B8. Smaller things in the battles
- **First Tarain, "Ride after him: new riders in 0:49":** Muhammad of Ghor leaves the screen, and nothing on the small map shows where he went. I guessed the north, and was right.
- **First Tarain, Govind Rai:** in the second try he "is struck in the face by a lance!" at 0:44, when no lancer had charged yet. The words come whenever he is beaten, also by arrows.
- **Kasahrada, "Men 29, least 5":** not understandable, and the army button showed 46 at that moment (it counts the two lords who have not joined yet). Better: "Your men: 29. With fewer than 5 you lose", as in Chakan.
- **Kasahrada:** the only battle of its campaign. After the victory there is no "Next battle" and no word that the campaign is won.

### B9. Is the goal clear, and has every promised enemy come?

| Battle | Goal clear? | Promised enemies |
|---|---|---|
| First Tarain | Yes. But at the start nothing shows from where the enemy comes | All came and fought: horse archers, one wing of lancers (1:26), a second line, the other wing (2:11), then Muhammad of Ghor himself. The "new riders" did not come, because I was quicker; that is as promised |
| Kasahrada | **Very clear**, the best of the three: rings and dots on the land, one step after the other | All came: the first riders 0:45, the main body with Muhammad of Ghor 1:45, the last column 2:46. But 22 of the 60 were still alive when he was wounded and the battle ended |
| Out of Panhala | What to do: yes. Where to: **no** (B1) | The guards and the riders came and fought. In the second try, after the lie was found out at 2:50, the riders hunted the palanquin as announced |

## C. A lost battle: does the page say why, and what to try?

I lost six times: five for real, and once on purpose (First Tarain, Prithviraj Chauhan sent alone against the horse archers, lost after 0:43).

**Why: yes, shortly.** The title names it: "Prithviraj Chauhan is badly wounded and carried away", "They have caught Shivaji Maharaj". During the battle the warnings before it were good too, in three steps.

**What to try: no, never.** After the title comes one sentence of story, then the history of 1191 or 1660, word for word as after a victory. The page of statistics has nothing either. Whoever lost Out of Panhala by B6 learns that Siddi Jauhar "treated him politely", but not that the men were too far away.

- **Wish:** one line, "Next time:", chosen by the cause that the battle already knows (`T.end`). For example: "Next time: press Guard and click the palanquin, so that the Mavalas walk round it." Or: "Next time: keep Prithviraj Chauhan behind the elephants."
- After a defeat the long history could wait behind its button.
- The red title touches the button "Stop the voice" when it is long (picture), at both sizes.

![The page after the defeat on purpose](played/big-defeat.jpg)

## D. Statistics and "Next battle"

**D1. The button "Next battle" is too narrow.** Its letters run over the frame on both pages, at 1366x768 and at 1920x1080. It is the most important button after a victory and the smallest of the five; the other four are twice as wide. The place is `#screen-end .letter .stack` in `css/end.css`.

![The five buttons after a victory](played/big-next.jpg)

**D2. The two rows of figures are not explained.** They show how strong each army was over time, but no heading says so. The figures grow from foot soldier to horseman to elephant, and that reads as "they had elephants". Bijapur and the Ghurids had none in these battles. Wish: a heading "Strength of the armies", and one figure that only grows and shrinks.

**D3. Out of Panhala counts two villagers.** "Villagers at most: 2" are the two palanquins.

![Statistics after Out of Panhala](played/big-statistics.jpg)

**Good:** the page is beautiful, nothing runs over at 1366x768 except D1, the numbers of lost and beaten men agree, and the wounded leader has a picture. "Next battle" goes straight to the page of the next battle on the map, with the level kept (First to Second Tarain, Out of Panhala to The Pass).

## E. What is good

- Kasahrada: clear at every step, three waves with a plan behind them, won at the first try.
- The warnings about a wounded leader come in good steps, with an eye that leads there.
- "Guard" works very well: 25 men walk in a ring round the palanquin.
- In the open match, the buttons Food, Wood, Stone and Building choose everybody of that work with one press. The market made the Kila Age possible without any gold mine.
- Vajji is a real opponent on Medium.

## F. Not done

- No victory in an open match on Medium, no Shahi Age, no Great Temple, no walls or watchtower of my own, and no gold mine was found.
- The large land only; one match.
- Out of Panhala was won only after I had looked up the place of the road in the code.
- The pages were looked at in 1366x768 and 1920x1080, not larger. No finger or phone.
- Sound was not heard.
