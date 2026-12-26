# Playing the big release: three battles, one defeat on purpose, the end pages

(The open match, part A, is added as soon as it is over.)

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
In the first two tries the palanquin walked ahead of its men (it is faster than them) past a guard post, and the battle was lost with all 21 Mavalas alive. The warning "The Maharaj is surrounded!" stood for one to three seconds, too short for a slow hand. What helps is selecting the army and pressing **Guard** on the palanquin: then they walk round it as they should. But no text says so. **Wish:** the escort guards it from the beginning, or the hint names Guard. Eight seconds instead of three on Medium would also help.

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
