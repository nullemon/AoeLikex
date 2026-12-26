# Fourteen battles played by hand on the new wide lands

26 December 2026. No game file was changed, nothing was mended here: this is only a report.

**How.** Base: `claude/wizardly-curie-rkbddg` at `146226a`, then `04_mend4_2.patch`, then `08_wide_joined.patch.gz` (the seven wide patches joined for this newer base, as `QUEUE.md` says). In the browser at 1920×1080, level Medium, mouse only, at most one order every 2.5 seconds, at most three tries, stop at the first win. The code of a battle was read only after its tries.

**Be careful with the verdicts.** The game stood still while the players thought, so a real person has it harder. Later chapters were opened by marking earlier ones as won. No graphics card, no voices.

**Doing nothing** was measured apart: the game was run by computer without any order, level Medium, three runs with different luck for each battle, 14 for The Second Day.

## At a glance, worst first

| Battle | Tries | Slow newcomer | 1. Told in two minutes? | 2. All by mouse? | 3. Does doing nothing lose? | 4. Named person dying? |
|---|---|---|---|---|---|---|
| The Second Day (*) | lost 2:17, 2:56, 2:58 | with luck, at best | yes, but not how a cannon is taken | yes | **No: won in 4 of 14 runs** | **yes, history text** |
| The Kings of the Forest | lost 2:12, 3:48, 1:39 | no | half | yes, but hitting the king is luck | yes, 2:12 | no |
| Narrai (*) | lost 2:06, 4:12, 4:13 | with luck, at best | yes, but not how the sign is given | almost: some men are stuck in trees | yes, 3:49 to 6:00 | no (Arjun Das is wounded) |
| From the Edge (*) | lost 11:01, won 12:11 | with luck | yes | yes, with a snag | yes, about 4:55 | no |
| Five Hundred Elephants | lost 4:20, won 10:12 | with luck | partly | yes, with a trap | yes, about 3:00 | no |
| The Hydaspes | broken off 8:50, won 11:30 | with luck | mostly | yes, with traps | yes, about 11:25 | **yes, history text** |
| Kasahrada (*) | won 2:45 | yes, but it ends too soon | yes | yes | yes, about 4:55 | **yes, history text** |
| Sonpet | won 5:04 | probably | yes for the day, half for the night | yes, but the cannon are deaf at night | yes, 3:26 to 5:01 | **yes, history text** |
| Kalinga | won 8:31 | yes, after one building battle | half | yes | yes, but slowly: 16:23 to 21:15 | no |
| The Gap in the Wall | won 4:39 | yes | yes, very well | yes, except Prince Murad | yes, about 3:30 | no |
| Three Kings | won 4:23 | yes | yes | yes | yes, 3:35 to 4:21 | no |
| The Hot Dish | won 9:30 | yes | nearly | yes | yes, about 2:30 | no |
| Kanchi | won 4:15 | yes | yes | yes | yes, 6:40 | no |
| Baz Bahadur | won 5:00 | yes | yes | yes | yes, about 3:25 | no |

(*) Already being mended by others.

## The worst faults of all

1. **The Second Day can be won without giving one order**, in 4 of 14 runs. By hand it was lost three times. Also, no text says how a cannon is taken: three men with swords or spears beside it, and no enemy near.
2. **The Kings of the Forest was never won.** “Go for him, not for them” cannot be followed, because the men strike back at the king’s warriors by themselves, and at half of them lost the king is lost too. The grain lasts only 2:12. The white ring at the back path of the King of the Spring lies so near the great king that standing on it wakes him.
3. **Narrai was never won.** Of the helpers from the wood, 7 to 11 stand locked between trees and cannot be moved. The last attack comes with 34 fresh men, one minute before evening.
4. **From the Edge hides its last goal.** The panel shows nine lines and drops the rest (`js/ui.js:294`). “Beat Bhaddasala in the field” is the tenth. Nobody says to which village he goes.
5. **Five Hundred Elephants:** a selection box that begins on a message does nothing, and the next order goes to the wrong men. The three crossings have names in the panel and none on the land or the small map.
6. **The Hydaspes:** the last attack lands at the camp without warning, while the army stands at the other fords. King Porus fell from 100% to 29% in 23 seconds.
7. **Kasahrada is over before it has begun:** won at 2:45, in the second in which the last enemy column appears. The screen said that the way was closed “too early”, and just that won it.
8. **Three Kings: a black hole in the new land.** Across the river, south-east of the city, a large part of the old field stays black, with a straight edge (`js/missions/pratap_land.js:29`). Everything round it is open.
9. **The Gap in the Wall:** Prince Murad gives up at 40% health and then stands at the gap like a statue to the end. He cannot be attacked.
10. **Kanchi:** the river in the south-east ends in the sand, as if cut off. And whoever does not press a button within 25 seconds keeps the king as a prisoner, which is the bad choice.

## The same fault in several battles

- **“Army” takes only 60 men** and says so for about a second (`js/main.js:128`; seen in Baz Bahadur and Narrai). The rest stay behind and the player does not notice.
- **Men run after the enemy by themselves** and are lost, or leave their post: The Second Day, Narrai, The Gap in the Wall.
- **The defeat sheet hides the real cause** in The Kings of the Forest, Narrai and The Second Day, and tells half of it in From the Edge and Five Hundred Elephants.
- **A right click with a building chosen sets the gather point without asking**, even at the enemy’s gate: new villagers walked there, two were lost (Kalinga, The Hydaspes). It happens because the pictures of the troops vanish while a building or a single man is chosen, and the click meant for them goes nowhere.
- **Rings without names:** Baz Bahadur, Five Hundred Elephants, Sonpet, The Hot Dish. A name beside the ring would help everywhere.

## The new wide lands

The walks are short enough (mostly 10 to 25 seconds) and the small maps stay readable. Nobody got lost. Three places look wrong: the black part in Three Kings, the cut river in Kanchi, and in Kasahrada the steep rocks, which are black blocks with square corners on the small map. The far country was mostly not visited.

**Memory.** While The Hydaspes was played, the computer stopped the browser twice because its memory was full. Up to three games ran at the same time, so this is no proof of a fault. But the two processes that were stopped held about 2.1 and 1.8 GB. That is worth measuring on one game alone, above all for the mobile version.

## Named persons who die

No story, goal, message, title or ending of a battle played tells or shows a named person dying. Four **history texts** do, and they also stand on the end sheet:

- The Second Day (`js/missions/durgavati.js:381`): Rani Durgavati “died by her own dagger rather than be captured. Two months later her son fell at Chauragarh”.
- Sonpet (`js/missions/chandbibi.js:221`): “An officer called it treason, and she was killed” (Sultana Chand Bibi).
- Kasahrada (`js/missions/naiki.js:120`): “Mularaja died soon afterwards, still young”, the child king.
- The Hydaspes (`js/missions/porus.js:123`): “His son was among the dead”, the son of King Porus. In the battle itself the prince is only wounded and carried back (`:105`).

All four are history as the books tell it. The owner decided on 26 December 2026 that the like text of The Old Queen (Rani Rudrama Devi) stays as it is. Whether that also holds for these four is for the owner to say.

Without a name: the husband of Rani Durgavati “was dead”, the father of Samrat Samudragupta “was dead” and in Kasahrada “The king of Gujarat was dead” (all in stories).


# Battle by battle, worst first

### The Second Day (`narrai2`)
Try 1 (night attack): lost at 2:17 (The gorge is lost), one cannon of three taken. Try 2 (night attack): lost at 2:56 (The gorge is lost), two of three. Try 3 (morning battle): lost at 2:58 (The gorge is lost), one of three. Slow newcomer: with luck, at best.
1. Yes. The story and the panel with two big buttons make the choice very clear. After that a message says what to do ("Take each of them in the dark, and be gone before the riders come" or "Let them come to us: near the cannon it is death"). Missing: how a cannon is taken. At least three men with swords or spears must stand beside it, and no enemy may be near. Archers do not count. No text says this.
2. Yes, with one weak point: men who stand close to a cannon do not take it by themselves. You must right click on the cannon. In the crowd, or behind a tree in the dark, it is hard to hit. The two choice buttons, the Rani, the prince and the army all work with the mouse.
3. **No.** Without a single order the battle was won in 4 of 14 runs, after about two and a half minutes; the others were lost between 3:59 and 5:40. After 40 seconds the game chooses the morning battle by itself. In the run that was followed, the men then ran after the beaten enemy by themselves for up to 40 steps, reached the cannon, and that counted as silencing them. *Idea:* men without an order go back to their place after 10 steps, or a cannon needs a click.
4. **Yes, in the history text.** It says of the Rani: "She refused, and died by her own dagger rather than be captured. Two months later her son fell at Chauragarh, where the women chose to die in the fire, the jauhar." (js/missions/durgavati.js:381). These sentences are read aloud page by page after every defeat, and stand on the end sheet too. The pictures on these pages show nobody dying. In the battle all is well: "The prince is wounded. Bring him to safety." The ending says that the Rani "was led wounded from the field on her elephant". One message says "near the cannon it is death" (no person). *This needs a decision of the owner.*

Faults, worst first:
1. Unfair: by night the riders always catch the men on foot. The message says "Away now, before their riders come!", but 12 riders start only 5 seconds after a cannon is taken, or 22 seconds after the first blow, and they are much quicker than foot soldiers. In both tries they reached us, and each time the fight cost 11 to 20 men. Nobody comes to replace them. Standing and fighting costs less than running away, but the text tells you to run. js/missions/durgavati.js, `judge`, `T.alarm`. *Idea:* let the riders search and lose the trail when the Rani is in the wood, or let them start later.
2. Unfair: the second cannon has 10 guards and the third 12. The first has 8. The player's army only gets smaller. After try 2 I think a slow player wins the night only when he loses almost nobody at the first cannon (this is a guess). *Idea:* some village men join after each cannon.
3. Confusing: only men with swords or spears can silence a cannon, and nobody says so. In try 3 I had about 60 men beside the first cannon. It still took over a minute, because of enemies near it and because the men ran on to the next fight. *Idea:* a line in the panel, such as "Three swordsmen beside the cannon, and no enemy near".
4. Unfair: by day, as soon as one cannon is silent, 12 new enemies are placed beside the others within 6 seconds (js/missions/durgavati.js, `T.fresh`). The warning "New men come running to the other cannon. Back, out of the gorge!" came when my men were already half way. 16 were lost in 9 seconds. *Idea:* warn before the first cannon is silent, or let the new men walk in from far away.
5. Confusing: by day the battle is also won when Asaf Khan is driven off (`A && A.fled` in `judge`). He came to us on his elephant, but no goal or message says that this wins. *Idea:* a line in the panel.
6. Confusing: the defeat sheet is the same for all three tries: "The gorge belonged to the cannon, and Rani Durgavati was led wounded from the field on her elephant." The real cause was each time that fewer than five men were left. The Rani was at 87 to 100 percent. In try 2 two of the three cannon lay in the ditch. *Idea:* a text for "too few men are left", and one for the night.
7. Small: the panel's small line "Men 38, least 5" is hard to understand. *Idea:* "At least 5 men must be left".
8. Small: when the choice is made, the messages come in the wrong order: "Then we go now" appears first, and then "The council is silent. Everybody is looking at the Rani."

Good: the best idea of the three chapters. The choice is real, and the two battles are quite different. The night with the torches, the camp fires and the moving lights looks beautiful. The messages in the day battle ("Follow at their heels: between their own men the cannon are silent!") are clear and help at the right moment. The small map is readable, and the ways are short. The land looked right.
Not seen: a win, the third cannon, the third attack by day, the cannon moving into the valley, the land far outside.

### The Kings of the Forest (`forestkings`)
Try 1: lost at 2:12 ("The sacks are empty"). Try 2: lost at 3:48 ("The sacks are empty"), with 2 of 4 kings won. Try 3: lost at 1:39 ("Samrat Samudragupta is wounded and carried away"). Medium. Slow newcomer: no.
1. Half. The hint says "Take the back path and go straight for the king. Spare his men, for they will soon be with us". A mark flashes at the first back path, the small map shows a white ring at each path, and the grain clock runs. Missing: that empty grain is defeat at once, how to know the king among his men, and that nobody needs all four kings (only the King of the Long Valley must be beaten).
2. Yes for choosing, marching and attacking. But hitting the king with the mouse is luck. He is as small as his own archers, he walks into the crowd, and only a small blue flag marks him. A right click that misses him by a few points is taken as "march here", and the army walks away from the fight. Of about ten clicks on kings, about half missed. Choosing two kinds of soldiers together needs the key Shift; with the mouse alone only the held box does it.
3. Yes: lost without an order in three of three runs (2:12).
4. No. Beaten kings bow and join, or go away. The text "Too many of his men are dead" is about unnamed men (`js/missions/samudragupta_far.js:71`). The defeat title says "wounded and carried away" (`:96`). The unit cards say "If wounded, he yields" (`js/data.js:399`, `:405`).

Faults, worst first:
1. **Unfair, nearly stops play.** The order "go for him, not for them" cannot really be followed. My men hit back at the warriors by themselves. With 33 to 46 men in the fight, half of his men are down before the king is wounded, even when most of my men are on him. This lost me 4 of 6 kings, one of them with the king already below half. More men on my side make it worse. In try 3 my first click on the king was right, and the king was still lost (`js/missions/samudragupta_far.js:71`, half the men, no grace). *Idea:* while an order on the king stands, let my men not strike others; or count only those cut down after a warning; or ask for a third of the men instead of half.
2. **Unfair.** The white ring at the back path of the King of the Spring lies so near to the men of the King of the Long Valley that the army wakes him by standing on it. In try 2 it went well, in try 3 the same order called the drums at 1:06, before one king was won. That was the real cause of the third defeat. The ring is at 57.5, 82, the front of the great king's men about 12 steps away, he wakes at 9 steps, and an army of 35 men is wider than that (`js/missions/samudragupta_far.js:18`, `:22`, `:72`). *Idea:* move this ring to the north-east, or let the great king wake only when his own village is entered.
3. **Unfair.** The grain is short for the wide walks. It lasts 2:12, and each king won brings 48 seconds (`:25`). The walk to the next valley took me 12, 18 and 35 seconds, and the fight 15 to 20. One lost king costs the battle, because the time is gone and nothing came in. The first warning comes at 40 seconds, when it is too late for a new valley. *Idea:* a lost king could still leave some grain behind in his village; start with 3:00 on Medium.
4. **Confusing.** The goal line reads "Wound the King of the Southern Wood (100%), spare his men: 17, least 9". "Least 9" is not good English and I did not understand it before the first loss. It means: if fewer than 9 of his men live, he is lost. *Idea:* "17 of his men live, 9 must live".
5. **Confusing.** The goals say "Win the forest kings: 0 of 4" and "Then beat the King of the Long Valley". A newcomer thinks that all four are needed, and gives up in his heart after the first loss. In the code the great king alone decides (`:66`). *Idea:* "Win as many forest kings as you can".
6. **Confusing.** "The sacks are empty" tells the story but gives no advice. It was the true end of tries 1 and 2, but the real cause was the kings lost before. *Idea:* one line of advice on the closing page: "Each king who joins brings grain. Click on the man with the flag".
7. **Confusing.** The ring and the village are not the king. I stood on the ring of the King of the Elephants for about 20 seconds; nobody saw us and nothing said "go on into the village".
8. **Small.** Under the picture of the won kings the name "King of the Forest" stands in three lines over his face, and all four have the same name there.
What the defeat sheet said: grain, grain, and the Samrat wounded. The first two hide the real cause (kings lost), the third hides the ring that lies too near.

Good: The idea is one of the best in the game: wound the king and his men change sides on the spot. When it worked ("The King of the Spring bows, and 7 men come over to us. His people know the healing plants") it was a joy. Forest, villages and hills look lovely, and nobody got lost. No straight edges seen. The small map is readable, all villages and rings are on it.
Not seen: a victory, the fight with all kings together, the northern country, a king won in the end by a fight without his men.

### Narrai (`narrai`)
Try 1: lost at 2:06 (Rani Durgavati must leave the field). Try 2: lost at 4:12 (Rani Durgavati must leave the field), 11 seconds before evening. Try 3: lost at 4:13 (The mouth of the gorge is lost), about 5 seconds before evening. Slow newcomer: with luck, at best.
1. Yes, for the first part. After 12 seconds a message says: lead the Rani towards them until they see her, then step back slowly and stay in their sight. The panel repeats it and counts the riders. Missing: how the sign is given (you must ride into the ring of golden dots; nobody says so), and that your own men must stay back until then.
2. Almost. The Rani, the army and the buttons all work with the mouse. But some of the helpers who come out of the wood west of the gorge mouth can never be moved (fault 1).
3. Yes: lost without an order in three of three runs (3:49 to 6:00).
4. No named person is told as dead. "Arjun Das is wounded there and carried away" (js/missions/durgavati.js:167) is right. The story says "She answered that it is better to die with honour than to live in shame" (js/missions/durgavati.js:146). The history text says "About 300 Mughal soldiers died" (js/missions/durgavati.js:235). The title for a beaten Rani is "Rani Durgavati must leave the field", and no fallen Rani was shown on the ending screen.

Faults, worst first:
1. Unfair: 7 to 11 of the helpers stand locked between trees and never get out. I saw them in all three tries, at the same places. I chose them alone and sent them to the open ground: they did not take one step. They still count as men in the panel, so the player thinks he is stronger than he is. js/missions/durgavati.js:140, `WOODS` (the place 61, 67, and in try 1 also a group beside the western tent; I think that is 76, 82). Trees are not cleared there (`setup`, `clear`). *Idea:* clear the trees around the four hiding places and one path out of each.
2. Unfair: the end is too hard for the men who are left. "They come once more, with everybody they can find" brings 34 fresh enemies about one minute before evening (js/missions/durgavati.js:137, `RUSH`). In try 3 I had 47 men, the Rani was safe, all stood in the narrow place, and it was still lost. Almost all my foot soldiers had been lost earlier, and only ten archers come as help. *Idea:* a smaller last attack, or ten spearmen as well as the ten archers.
3. Unfair: the player's own spearmen and elephants run out to fight as soon as the riders come after the Rani, long before the sign. In try 1 this cost most of the spearmen and the battle. Pulling the army back and pressing "Hold" first helped a lot, but no text gives this tip. *Idea:* let the men hold their ground until the sign.
4. Confusing: "Give the sign at the end of the village" has no button and no explanation. *Idea:* "Ride the Rani into the ring at the end of the village: that is the sign."
5. Confusing: the defeat sheet does not name the real cause. All three times it said "The horsemen held the valley, and now the cannon were coming too. The way out was closed." In try 1 the real cause was that my men had started too early and ten archers were stuck. In try 2 the Rani stood in the front line. In try 3 my men in the mouth were beaten; there the title was right. js/missions/durgavati.js, `ending` of `narrai`. *Idea:* one sentence for each kind of defeat, with a tip.
6. Confusing: "Army" takes only 60 men; the message for it is short. The rest stay behind (js/main.js:128).
7. Small: the button "Hold" can be on for some men and off for others. When I pressed it for the two elephants, they ran forward instead. *Idea:* the first press should always mean hold.

Good: the idea is lovely. Riders who follow only while they see the elephant make a tense and new game. The first part is well told and short. The wide land did no harm: everything happens in one small area, and the small map and the rings show where to go. The land looked right wherever I was.
Not seen: a win, the arrival of the cannon, the outer land in the west and the two rivers from near.

### From the Edge (`pataliputra`)
Try 1: lost at 11:01 ("Chandragupta Maurya is wounded and carried away"), with all six villages held. Try 2: won at 12:11 ("The palace is open").
Slow newcomer: with luck. The villages can be learned. The last three minutes are the problem: the most important goal is not on the screen.
(This battle is being mended by others; this is what I saw in the present state.)

1. Yes. The hint, the goal "Take the next village", six red rings on the small map and a first village at the lower edge of the first picture leave no doubt. After the first village it says "Leave ten men here". Missing: how to pick ten men out of a crowd, and that a cart is taken by walking up to it.
2. Yes, with a snag. Villages, carts, the palace and the troop buttons all work with the mouse. The box takes the "men of the village" along too, so they leave the village they should hold. Seen: "Pond: 25 of ours, 6 of its men" became "3 of ours, 2 of its men" after one box. Also, with only one man chosen the troop buttons give way to his portrait. A click where "Longbowman" had been did nothing.
3. Yes: lost without an order in three of three runs (about 4:55).
4. No named person dies. "Bhaddasala is wounded and is led from the field." (message, js/missions/chandragupta.js, `judge` of `pataliputra`). "Chandragupta Maurya is wounded and carried away" (title of the defeat). The only word of death is in the history text, about nobody by name: "counts the dead in numbers that no field could hold".

Faults, worst first:
1. **Unfair: the last goal is cut off.** Six villages fill the goal panel: three lines at the top and one for each village, nine in all. The panel shows nine lines and drops the rest (js/ui.js:294, `all.slice(0, 9)`). The tenth line is the one that matters: "He must come out soon" and then "Beat Bhaddasala in the field". I never saw either. With all six villages I stood there with no order at all. *Idea:* put this line first, and join quiet villages into one line.
2. **Unfair: nobody says where Bhaddasala goes.** "Bhaddasala is coming out with all that he has." marks only the city gate. The code sends him to the held village nearest to his post, mostly the village by the Son. In try 1 Chandragupta Maurya stood there with 12 men, because that was the last village he had taken. The small attacks before all named their village; the great one does not. *Idea:* "Bhaddasala is coming out with all that he has. He is going to the village by the Son. Keep Chandragupta Maurya away."
3. **Confusing: two ways to lose are not on the screen.** Five lost villages end the battle, and after 250 seconds without a new village the whole army comes out. Both are written in `risks` of `pataliputra`, but the computer shows only risks marked `more` (js/ui.js:294), and these are not. *Idea:* mark them `more`.
4. **Confusing: the box empties the villages.** See answer 2. *Idea:* let the box pass over the men of a village when soldiers are in it too.
5. **Confusing: "Army" also takes every guard.** A newcomer who presses "Army" and then the next village leaves all others empty. This happened to me with the ford village at 2:33 ("Ford: 0 of ours"). *Idea:* a button that takes everybody except the guards.
6. **Small: the loss of a village seems to come from nothing.** The Ganges village was lost to two men while 100 of ours stood elsewhere. That is the rule of the game, but the message says only "The village is lost again", not which one. *Idea:* name the village.
What the defeat sheet said: "keep him behind his soldiers when Bhaddasala comes out." True, but only half the cause. The real cause is faults 1 and 2: nothing told me that the fight had begun for the hero's own village.

Good: a fine idea, and one feels it working: carts turn round, bread falls, soldiers leave the city by night, five new men come to the camp. The names and numbers of each village in the panel are very helpful. All walks are short (10 to 25 seconds), nobody got lost in the wide land, no ugly edges seen, the small map is clear.
Not seen: the two other defeats, Easy and Hard, waiting for more than 250 seconds.

### Five Hundred Elephants (`seleucus`)
Try 1: lost at 4:20 ("Samrat Chandragupta Maurya is wounded and carried away"). Try 2: won at 10:12 ("A treaty on the Indus"), one soldier lost, bitterness 0%.
Slow newcomer: with luck. Whoever spreads the elephants over all three crossings in the first minute has nearly won. Whoever waits for the first warning has about half a minute and may fail.

1. Partly. The story and the hint say it well: hold three crossings, frighten him, do not destroy him. The panel counts every crossing. Missing: which ring is "Upper", "Middle" or "Lower" (the small map shows three white rings without names), and how much strength a crossing will need. The number comes only when his men are on the way. At 0:26 the screen even says "Show them the elephants. All of them", and marks one crossing only.
2. Yes, all of it: box, troop buttons, small map, the tent. One trap, see fault 1.
3. Yes: lost without an order in three of three runs (about 3:00).
4. No named person dies. "Samrat Chandragupta Maurya is wounded and steps back from the fight." (message, js/missions/kit.js:162). "Samrat Chandragupta Maurya is wounded and carried away" (title of the defeat, js/missions/chandragupta.js:383). Death of nobody by name: "Too many have died. Another fight like this, and nobody will want to talk." (message, js/missions/chandragupta.js:318). "Dead on both sides: …" stands in `risks` (line 376); I did not see it on the computer. The history text names no death.

Faults, worst first:
1. **Unfair: a box that begins on a message does nothing.** Messages with an eye can be clicked (js/ui.js:126, `.toast.go` in css/game.css:66), so they swallow the mouse. The same is true of the goal panel. The old choice stays, and the next right click sends the wrong men, without a word. This began my defeat: I wanted the Samrat and two elephants, and the swordsmen walked away instead. The messages lie at the top middle, where the elephants stand in the first picture. *Idea:* let a held button pass through messages, and let only a short click count for them.
2. **Confusing: the crossings have no names on the ground or on the small map.** The panel and all warnings use the names. I learned them by sending men and watching the numbers. *Idea:* write the name at each ring, or let a click on the goal line show the crossing.
3. **Confusing: "Show them the elephants. All of them, and slowly."** (js/missions/chandragupta.js:314). The marker is on one crossing. Whoever obeys leaves two crossings empty. He later needs all three. *Idea:* "Show them the elephants, some at every crossing."
4. **Unfair, but mild: after a trick there is no time to walk.** At about 7:12 both columns turned to the middle crossing. At 7:28 they came over. My men from the upper crossing needed until 7:36. The baggage warning says that they will turn, but not where. The Samrat was wounded in those few seconds. *Idea:* a few seconds more, or a hint from the ferrymen which bank they look at.
5. **Small: the need for two elephants comes late.** "Upper: needs 2 elephants" appears only when men are there but too few elephants. *Idea:* say it once in the hint.
6. **Small: long quiet times.** From 4:46 to 5:45 and from 5:53 to 7:02 I had nothing to do, because all was right already.
What the defeat sheet said: "keep him behind the elephants." Only half the cause. The real cause was the first crossing: 8 seen, 16 needed. They came over, the bitterness rose to 94%, and then they hunted the Samrat, who stood with few men behind the middle crossing. *Idea:* add "and send elephants to every crossing before his men are there", as the other defeat sheet already does.

Good: the best idea of the three. One wins by standing there, not by fighting, and the panel ("seen 19, need 22") makes it clear and exciting. The baggage hint is clever and true. The last try is announced 45 seconds before. The tent and the treaty are a fine end. Walks are short (10 to 20 seconds), nobody gets lost, the river and the fords look right, the small map is clear.
Not seen: the defeats by bitterness and by a lost crossing, too many men at the tent, Easy and Hard.

### The Hydaspes (`hydaspes`)
Try 1: broken off at about 8:50, neither won nor lost (the test browser was stopped by the computer because memory ran out: see the end of “The new wide lands” above). It stood well: three crossings beaten, King Porus at 100%. (A new start broke off the same way after 50 seconds.) Try 2: won at 11:30 ("King Porus still stands"), King Porus at 16%. Medium. Slow newcomer: with luck. No defeat, but the last attack nearly took King Porus.
1. Mostly. The hint: "Hold the camp and leave some elephants at the ford. Craterus crosses as soon as they are gone." At 0:04: "The king's son watches the upper ford with the chariots". The goals show King Porus, the Royal Hall and "Next crossing in 1:34". Missing: which ford is "the ford" (the elephants already stand near it, at the camp), where the upper ford is, and that the first crossing comes there, so that the prince needs help at once. The eye sign that shows the place comes at 1:02, only half a minute before the horsemen land.
2. Yes. Foot, archers, elephants, chariots, King Porus, houses, fields and training all worked with the mouse. See faults 2, 4 and 5 for the traps.
3. Yes: lost without an order in three of three runs (about 11:25).
4. Yes, once, in the history text after the battle: "His son was among the dead" (`js/missions/porus.js:123`). He is the "Son of King Porus" of the battle; his name is not known. In the battle itself it says "The prince is wounded beside his chariot, and his men carry him back" (`:105`). So the two texts do not say the same. Alexander: "Alexander is wounded! His Companions close around him and pull him back to the ford" (`:88`). Defeat title: "King Porus is wounded and carried away" (`:126`, read in the code, not seen). Story after the battle: "many of Alexander's men died there" (no names). Cards of King Porus and his son: nobody dies.

Faults, worst first:
1. **Unfair.** The last attack lands right in front of the camp, where King Porus stands, while all four crossings before it came at the other two fords and the army is drawn up there. The words come only when the men are already ashore. King Porus went from 100% to 29% in 23 seconds, down to 16% at the end; two elephants beside him were lost. A slow newcomer loses here after 11 minutes. *Idea:* one line at about 10:00: "Craterus is putting his boats in the water in front of the camp. Bring the army home" (`js/missions/porus.js:25`).
2. **Confusing.** The pictures of the troops go away when a building or one single man is chosen. Three times I pressed where "Horseman" or "Villager" had been, nothing happened, and my right click then went to the wrong ones: once it set the gather point of the Royal Hall far off in the dark and new villagers walked there, once a villager went alone and six stood idle for 30 seconds. *Idea:* keep the row of troops always in sight, or a short sound and "Nobody chosen".
3. **Confusing.** The prince at the upper ford has only two chariots. In try 1 I looked at the camp first, and he was wounded 17 seconds after the landing. In try 2 I sent the foot and archers to him in the first seconds, and the first two crossings cost me three men. Everything depends on that, and nothing says it early. *Idea:* change the line at 0:04 to "… He has few men. Send him spearmen and archers" (`:31`).
4. **Confusing.** The box around the elephants also takes King Porus, because he stands in the middle of them. I sent him to the upper ford by mistake. The message says nothing about it. *Idea:* put King Porus a few steps behind his elephants (`:52`).
5. **Confusing.** A house that is still being built can hide behind finished houses. I could not hit it again with the right click, and it was not built for two minutes. The message "No room for more people. Build houses" came again and again. *Idea:* unfinished buildings could be hit first.
6. **Confusing.** Several villagers sent to one ready field: one works, the others stand idle, and no word says why. Only the red number at Idle shows it.
7. **Small.** The army is full at 60 people from about minute 5 ("You have 60 people, as many as there can be"), and an elephant already paid for waits at "0:00". From then on food and wood pile up without use.
8. **Small.** Alexander is wounded and carried back at every crossing, four times in all, always with the same words. By the third time it feels funny. *Idea:* two or three different lines (`:88`).
9. **Small.** The small number on a troop picture changes its meaning: with nothing chosen it counts all, with some chosen only those. I thought that I had lost three elephants.
What the defeat sheet said: not seen, there was no defeat.

Good: The night storm that slowly clears into day is beautiful, and the river, the wet ground and the elephants look right. The clock to the next crossing gives a clear rhythm. Each crossing has its own men and place. The messages when King Porus is hurt come early enough to save him. The end is warm: "one king to another".
Not seen: Craterus crossing early (I always left elephants at the camp), both defeats, the far bank, the headland and most of the wide land (dark all the time). The parts I saw had no straight edges or empty corners. The way from the camp to the upper ford takes about 25 to 30 seconds on foot, which is fine.

### Kasahrada (`kasahrada`)
Try 1: won at 2:45 ("He turns back"). 40 enemies beaten, 30 of ours lost. No second try, because the first was won.
Slow newcomer: yes, I think. I gave only five orders: two for the Rani, one for the army, the Rani back to the camp, and one click on "Close the narrow way".
(This battle is being mended by others; this is what I saw in the present state.)

1. Yes. The hint, the goals with both lords' names and the clock "They will be here in 0:42" tell what to do. Both lords had seen the child after 16 seconds. Missing: where each lord stands (nothing marks them; I guessed from two red spots on the small map), and what "Close the narrow way" will bring.
2. Yes. Troop buttons, small map and the button in the goal panel all work with the mouse.
3. Yes: lost without an order in three of three runs (about 4:55).
4. Yes, one named person, in the history text only: "Mularaja died soon afterwards, still young, and what became of her nobody has written down." (js/missions/naiki.js:120). He is the child king on the elephant. The story also says "The king of Gujarat was dead" (story, js/missions/naiki.js:38), a king without a name. In the battle nobody named dies: "Muhammad of Ghor was wounded, and his men carried him north." (ending, line 123).

Faults, worst first:
1. **Looks wrong, and spoils the idea: the battle ends before it has begun.** It is won at 2:45, the very second in which the last enemy column appears. The code waits only for that column (js/missions/naiki.js:99), and Muhammad of Ghor had already been at 0% for about ten seconds. The thirst, the river and the trap hardly mattered: the thirst bar was not even half full when I closed the way. *Idea:* do not let him be beaten before all his men are through, or keep him further behind.
2. **Confusing: the wrong moment to close is the winning one.** The hint says to close the way when all are through (3:15 in the code, line 23). I was losing (47 men down to 21) and closed it at 2:19. The screen said "Dharavarsha closes the way too early", and then I won within half a minute. The 19 fresh men of Abu come out close to Muhammad of Ghor. *Idea:* let the early closing cost something that can be felt, or bring them out further north.
3. **Confusing: the screen says one thing and does another.** At 2:25: "His guard leads Muhammad of Ghor out of the fight. Beat more of his men first." Ten seconds later he was at 0%, with no order from me. For the last ten seconds the goal read "Wound Muhammad of Ghor (0%)" and nothing happened. *Idea:* end it there, or say "He is wounded. Beat his last column."
4. **Looks wrong: two black blocks on the small map.** The steep rocks left and right of the narrow way are dark patches with straight edges and square corners. They look like holes in the picture. *Idea:* draw them softer, in the brown of the hills.
5. **Small: nothing says that the first fight will cost so much.** In the main attack I lost 22 men in 20 seconds. The panel says "Men 21, least 5", but gives no advice, such as going back to the river. *Idea:* one sentence at half strength: "Now would be the time for the lord of Abu."
6. **Small: the troop buttons get crowded.** With Dharavarsha there are eleven buttons, and the names of the Rani and of Kelhana of Nadol run over the edge.
What the defeat sheet said: there was no defeat.

Good: a very fine beginning. Riding to the lords with the child is easy, quick and touching, and both answers are lovely. The question at the end, "Is it over?", is the best line of the four battles. All walks are short, nobody gets lost, the river that ends in dry ground is clear to see.
Not seen: the enemy drinking, his last column, all three defeats, closing at the right time, Easy and Hard.

### Sonpet (`sonpet`)
Try 1: won at 5:04 (The army is gathered). 29 of my men were lost. Slow newcomer: yes, probably, if he keeps Suhail Khan near his men at night.
1. Yes for the day: the hint and the panel "Hold until sunset" are clear, and the messages say from where the enemy comes. The night comes at 2:04, just after the first two minutes. Its rules are only half explained (faults 2 and 3).
2. Yes, everything can be chosen and ordered with the mouse, also over the small map. But the cannon do not obey at night (fault 4).
3. Yes: lost without an order in three of three runs (3:26 to 5:01).
4. **Yes, in the history text.** It says: "In 1600 Sultana Chand Bibi wanted to give up the fort in return for the safety of its people. An officer called it treason, and she was killed." (js/missions/chandbibi.js:221). She is the person of this legend. The text stands on the end sheet, also after a victory, and is read aloud. *This needs a decision of the owner.* All other places are clean: the beaten Suhail Khan is "wounded and carried away" (js/missions/chandbibi.js:222), Rahim only withdraws.

Faults, worst first:
1. Confusing: in the dark the unseen enemy is very strong against Suhail Khan alone. The panel says "Ride Suhail Khan to them". I did so, and more than a dozen riders followed him. He fell from 100 to 27 percent. Only my army, to which he fled, saved him. No text says that he should take riders with him. *Idea:* a message such as "Do not ride alone: take horsemen with you".
2. Confusing: the rings. The panel speaks of a "torch place (small ring)". Large rings are troops in the dark, but they can be yours or the enemy's. The only word for this is "Drums in the dark. Theirs or ours?", which comes at 2:24 and does not say that the rings are the drums. On the wide land the large and the small rings look nearly the same, and on the small map they are the same white marks. *Idea:* a small torch picture on the torch places, and the words "Each large ring is a drum. It may be the enemy's."
3. Confusing: Suhail Khan's first place is itself a torch place. Who stays there with his men is soon shot at by cannon: "They are aiming at the light. Away from the torch!" I lost a cannon and a few men there. The text does not say which torch, or how long one may stay (it is 16 seconds). *Idea:* warn a few seconds before the first shot; mark the torch clearly in red.
4. Confusing: by night the cannon take no order. I sent them to a torch place, the order seemed to be accepted, but nothing happened, and no word explained it. js/missions/chandbibi.js:192 (`if (u.gun) { u.order = null; … }`). *Idea:* say "The guns stay where they are until the morning".
5. Confusing: I gathered all my men round Suhail Khan before sunset. At sunset they all ran away in all directions, except five and the cannon. That is the story, but it feels like a punishment. *Idea:* a message shortly before sunset, such as "When it is dark, nobody will hear your orders any more".
6. Small: the victory text tells a won morning, and the history text on the next page says "In the morning Rahim beat him with a much smaller force". A newcomer may think that one of them is wrong. *Idea:* begin with "In truth it went otherwise".
7. Small: from the code only: the defeat text always says "Suhail Khan was wounded, and his people carried him from the field", also when the time was up or fewer than three men were left. In the morning a time of four minutes runs ("Time 3:58"), and no text says what happens at its end. *Idea:* a text for each cause.

No defeat, so no defeat sheet was seen.
Good: a chapter in three parts, day, night and morning, and each plays differently. The night with one rider in a circle of light, the camp fires and the drums is full of mood. Gathering the troops is a new and good task. The ways are short, the small map is readable, and the wide land did not make me lost.
Not seen: a defeat, a torch place used on purpose, the carts with the robbers seen close, the last ten men (lost in the dark), the outer land.

### Kalinga (`kalinga`)
Try 1: won at 8:31 ("Kalinga is taken"). Medium. 61 dead on both sides. Slow newcomer: yes, if he has played one building battle before; a first-time player with luck.
1. Half. The hint says "Cross the river, break a gate and bring down the Royal Hall. The north and east gates have fewer guards", and a message says that Kalinga lies across the river, at the upper right. Missing: nothing says that he should first gather, train and make elephants; that the men of Kalinga will attack the camp; that losing the camp's own Royal Hall is defeat too. All the land is black and there is no mark for the city or a gate.
2. Yes. Villagers, buildings, training, the gather point, elephants, gates and walls all worked with the mouse. Two traps: with a building selected, a right click anywhere sets the gather point without asking; and choosing one villager in a grove or a wood is luck, the box with the held right button is needed.
3. Yes: lost without an order in three of three runs (but slowly: 16:23 to 21:15).
4. No named person dies. The King of Kalinga (no name) is "wounded, and his men lead his elephant away" (`js/missions/ashoka.js:106`; text not seen, read in the code). The defeat title is "Samrat Ashoka is wounded and carried away" (`:128`), not seen. Dead people without names are told: goal "The dead on both sides: 0" (`:120`), ending "61 men lay dead" (`:127`), history text "100,000 killed, and many more who died afterwards" (`:125`). That is the meaning of this battle and it fits. The unit card says "If he is carried from the field, the war is lost" (`js/data.js:187`).

Faults, worst first:
1. **Confusing.** I wanted to send the horsemen to look at the city. The Royal Hall was still selected, so the pictures of the troops were not there, and my right click on the small map set the gather point of the Royal Hall at the enemy's gate. New villagers walked there and two were killed. Only the small line "Gathering point set" told it. *Idea:* a gather point far outside the seen land could ask first, or villagers could never go to one that is in the dark.
2. **Confusing.** The battle does not say what to do first. A newcomer who follows the hint and marches at once meets the guards at the near gates with 27 men, three of them war elephants. I guess that this is too few. (I built for 7 minutes; the quick way I did not try.) *Idea:* a second line in the hint: "First let the villagers gather, and train elephants for the gates".
3. **Unfair, small.** While my army was away, a second sally killed 7 of 16 villagers in about 25 seconds and set fire to the archery range. The message came in time, but the army was already at the wall. *Idea:* say early once: "Leave some men at the camp".
4. **Confusing.** The end came quickly and by surprise. From the first gate to the Royal Hall it took one minute, and the hall burned down in about 20 seconds under seven elephants. The text "The north and east gates have fewer guards" was not needed: the gate next to the camp fell in 30 seconds.
5. **Small.** The button Idle moves the view to the idle man. If one gives the next order from the old picture in his head, it goes to the wrong place.
6. **Small.** In the Royal Hall the button Demolish lies directly beside Villager. It asks "Tear it down? Press again", so nothing bad happened.
7. **Small.** A rice field may not touch the dark by even a corner; I needed three tries. The message is clear ("Nobody has been there yet. Send somebody to look first").
What the defeat sheet said: not seen, there was no defeat.

Good: The words are strong and quiet: the count of the dead stands in the goal panel, and inside the walls comes "There are no rows of soldiers here, only streets and people". The camp looks beautiful, the fields grow, and elephants breaking the wall feel right.
Not seen: the river and its fords in full, most of the wide land (black all the time), the other seven gates, the King of Kalinga, both defeats. So I cannot judge the edges of this land.

### The Gap in the Wall (`ahmednagar`)
Try 1: won at 4:39 (The wall stands). 38 of my people were lost. Slow newcomer: yes.
1. Yes, very well. The panel says "Listen: let somebody stand still in a ring", counts the mines, and shows when the fuse is lit. Messages lead step by step: listen, carry the powder out, away from the wall, bring the Sultana to the gap, fight behind the gap. Missing: nothing says that the villagers are the masons, and that they start to build by themselves.
2. Yes. Every group is chosen by its small picture and sent with a right click. One thing cannot be done: Prince Murad, standing in the way outside the gap, cannot be attacked (fault 1). The masons cannot be told to build a piece of the wall by hand; they do it alone.
3. Yes: lost without an order in three of three runs (about 3:30).
4. No named person is told as dying, neither in the story, goals, messages, endings nor history text. The title for a beaten Sultana is "Sultana Chand Bibi is wounded and carried away". That is right. Prince Murad rides back and is not killed.

Faults, worst first:
1. Looks wrong and confusing: Prince Murad is hit until he has 280 of 700 health. Then he stops at the gap and stands there like a statue until the end of the battle, three minutes long. Nobody can attack him, he does nothing, and he does not ride home. My swordsmen, whom I sent at him, went on into the next wave outside the wall, and all eight were lost. Cause: he counts as "fled" at 40 percent (`flees: 0.4`, js/data.js:1238), but the battle never sends him away; in js/missions/chandbibi.js, `judge`, the lines for `u.camp` know no "fled". *Idea:* when he has fled, lead him back to his tents and take him off the land there.
2. Confusing: the soldiers run through the gap after the beaten enemy and stay outside, although the panel says "Fight behind the gap". I had to call them back after almost every wave, and some were lost outside. Once the Sultana was outside too, although the button "Hold" was lit for her. *Idea:* let everybody who stands in the court hold the ground by himself.
3. Confusing: the message "Make room for the masons" does not say who is in the way. The next piece is built only when at most one person is near the hole, and the masons count too (`crowd` in `judge`). From about 1:40 to 2:40 no piece was built, although I had called the soldiers back at 1:57. My masons stood in the hole then (I think that was the cause, together with the next wave). *Idea:* do not count the masons, or mark the next piece with a ring.
4. Small: the picture and name "Sultana Chand Bibi" need three lines and the last word is cut in the small army picture. *Idea:* smaller letters for long names.

No defeat, so no defeat sheet was seen.
Good: one of the best chapters. The five rings, the listening and the two mines are easy to understand and quite new. The explosion, the falling night, the lamps, the growing wall and the morning look very fine. The Sultana matters, because the men look at her. The way is short; the wide land outside does not disturb.
Not seen: the defeat texts, a third mine that is missed, the west side of the fort, the outer land.

### Three Kings (`threekings`)
Try 1: won at 4:23 ("Three roads, three victories"). Medium. 46 men lost, 91 enemies beaten. Slow newcomer: yes.
1. Yes. The hint says "Beat each king on his road before they join". The goal panel counts down to each king. A red ring lies on the field where they want to meet. A mark flashes on the small map when a king comes. Missing: the city can be lost (14 seconds in enemy hands), and no goal says so before it happens.
2. Yes. The button Army, the button Attack with a right click on the land or on the small map, and the picture of the Samrat all worked. Army leaves the 12 men of the city watch at home by itself, and that is good. I needed no gate, no building and no training.
3. Yes: lost without an order in three of three runs (3:35 to 4:21).
4. No legend is told or shown as dying. The three kings turn and ride home when beaten ("Achyuta is beaten, and his army goes home"). The defeat title in the code is "Samrat Samudragupta is wounded and carried away" (`js/missions/samudragupta.js:119`); I did not see it on the screen. One dead person without a name: "Now his father was dead" in the story (`js/missions/samudragupta.js:35`). No such words on the unit cards.

Faults, worst first:
1. **Looks wrong.** A large pure black hole lies on the other bank of the river, south-east of the city. It has a straight right edge. On the small map it is a dark block next to the city. The wide land round it is open from the start, but the part of the old field across the river is not. Cause: `js/missions/pratap_land.js:29` opens the new country and the ground near the open plain only; the far bank is neither (called at `js/missions/samudragupta.js:55`). *Idea:* also open every tile of the old field when the map is wide.
2. **Confusing.** The city watch cannot hold a gate alone. The riders of Nagasena broke the western gate and were inside 25 seconds after the warning. Ganapati's riders came through the same hole in 9 seconds. The hint says "Leave some men in the city", but not how many, and not that the 12 there are too few. *Idea:* the warning could say "The watch cannot hold them long. Send some men back".
3. **Confusing.** "They hold the city: 0:12" came with no word on what happens at zero. It means defeat (`js/missions/samudragupta.js:102`). *Idea:* "The city is lost in 0:12".
4. **Unfair, small.** The button Army takes the Samrat with it, and he rides ahead into the fight. In the third fight he went from 100% to 41% in about 15 seconds. When I sent him back towards the city he met the enemy riders who came out of it, and he sank to 25%. The two warnings ("is wounded", "is badly wounded. Out of the fight, quickly!") came in time. *Idea:* let him ride behind the foot soldiers when the whole army is ordered.
5. **Small.** Waiting in the city after the second fight is about 45 seconds with nothing to do.
6. **Looks wrong, small.** Inside the city the army made straight rows that ran behind the palace and other roofs. The rings under the men shone through the roof.
What the defeat sheet said: not seen, there was no defeat.

Good: The best start of a battle I know here: a clear ring, clear clocks, clear marks. The new wide land is a real place, with villages on both banks, and the walks are short enough (10 to 15 seconds). Nobody got lost.
Not seen: the enemies' joint march on the city, both defeats, the eastern gate in use.

### The Hot Dish (`hotdish`)
Try 1: won at 9:30 ("Away, and alive"), 30 of 72 men lost. No second try was needed.
Slow newcomer: yes. There is one clear beat (hide, then run) and every hunt gives a new chance.

1. Yes, nearly. The hint says to go back to the hills by three roads. The small map shows three rows of white rings from the city to the hills. At 0:24 the goal says "Go to the first woods. Each hides 28 men", and from 1:02 a clock says how long to hide and how long to run. Missing: for the first 24 seconds no goal names the woods, and nothing says which ring is a wood and which is "the hills".
2. Yes. Boxes with the right button, orders on the ground and on the small map, and the troop buttons all worked. Chanakya has no button of his own. He walks with Chandragupta Maurya, or he can be taken with a box.
3. Yes: lost without an order in three of three runs (about 2:30).
4. No. Nobody named dies in the story, goals, messages, endings or history text. The defeat with the hero is called "Chandragupta Maurya is wounded and carried away" (js/missions/chandragupta.js, `ending` of `hotdish`). The search for dead, died, killed, fallen and so on found nothing in the texts or on the cards of Chandragupta Maurya and Chanakya.

Faults, worst first:
1. **Confusing: the clock jumps back up.** At 2:50 it said "Chariots hunt, half of them: stay hidden 77 s". It counted down to about 64, then at 3:04 it said "all of them: stay hidden 77 s" again. The same happened at 5:23 and 7:44. The two troops ride out 14 seconds apart and the goal shows the later of the two (js/missions/chandragupta.js, `tasks` of `hotdish`, the variable `wait`). *Idea:* while the second troop still drinks, already count to the end of ITS hunt (about 92 s).
2. **Confusing: a wood that is too full costs men, and it is not said which wood is too full.** I sent 32 men to the western wood, which hides 28. The goal said only "4 open". I took it for men who were still walking, and the chariots took them. *Idea:* write "West: 32 men, 4 too many for the wood" when they stand still.
3. **Confusing: trackers take men who only wait.** At 1:22 "Trackers! They are looking into the wood on the western road" came, and I lost 7 men in that wood without being told what to do. The code says "there you must fight", the screen does not. The eastern archers shot the next trackers by themselves. *Idea:* add "Fight them, but stay among the trees" to the message.
4. **Small: the goal line repeats itself.** "Then run, 46 s. The next wood: 30 s" breaks after "30" and leaves an "s" alone on a line. *Idea:* "Then run: 46 s. You need 30."
5. **Small: Chanakya's trouble solves itself.** At 4:01 "Chanakya has fallen behind. Somebody fetch him!" and "He is on the horse, behind the rider" stood on the screen together, because Chandragupta Maurya was beside him. *Idea:* let him lag only when no rider is near.
No defeat, so there is no defeat sheet to compare.

Good: the best teaching of my four battles. Clear clock, clear rings on the small map, and the woman with the hot dish comes at the right place. The runs are short (8 to 30 seconds), so the wide land is not boring. No straight edges or empty corners seen; the small map stays easy to read.
Not seen: the three defeats, the capture of Chanakya, Easy and Hard. I missed one run (6:41) by my own slowness and it cost one minute and a few men, not the battle.

### Kanchi (`kanchi`)
Try 1: won at 4:15 ("Four kings go home"), with all three kings set free. Medium. 41 men lost, 72 enemies beaten, 2:24 left before the rains. Slow newcomer: yes. (I must say: while looking for the cause of a defeat in the battle before this one, I saw four comment lines about this battle. They told that setting kings free is the good way. I think I would have chosen it anyway, because the hint points there.)
1. Yes. "Take the three kings alive, one after another", then a message tells where each king camps, and a mark flashes at the first one. The goal panel names all three. Missing: what happens when the rains come (it is defeat), and a mark for the second and third camp.
2. Yes. Everything went with the button Army, the button Attack and right clicks on the small map or the field. The two buttons in the goal panel ("Set King Ugrasena free", "Keep him and his treasure") work with one click. The rice carts drive by themselves.
3. Yes: lost without an order in three of three runs (6:40).
4. No. All kings are "taken alive" and ride home. Vishnugopa "gets down and gives the Samrat his sword". The defeat title in the code is "Samrat Samudragupta is wounded and carried away" (`js/missions/samudragupta_far.js:194`), not seen. No such words in the texts or on the cards.

Faults, worst first:
1. **Unfair for slow players.** If nobody presses a button in 25 seconds, the king is kept as a prisoner (`js/missions/samudragupta_far.js:153`). That is the bad choice: his people attack again and again, and Vishnugopa stays behind his walls. The panel counts down, but it does not say what happens at zero. (From the code, not played.) *Idea:* let the time end in "set free", or say "otherwise he is kept".
2. **Looks wrong.** The river in the south-east simply ends in the sand, with a round end, as if cut off. It is plain on the small map too, near the right edge. *Idea:* lead the river on to the edge of the land.
3. **Confusing.** When the gate of Kanchi opens, no mark shows where Vishnugopa goes, only the gate flashes. I looked into the city and found it empty; he had gone out by the north gate, out of my sight. For about 35 seconds I did not know where the enemy was. *Idea:* a ring on the field before the north gate.
4. **Confusing.** The thirty-second help from the friends is good, but the six spearmen each walk alone through the open land to the old camp, past the enemy. Together with the army order they ran into Vishnugopa's men in small groups, and I lost about 16 spearmen in 20 seconds. *Idea:* let them wait at the camp until the player calls them.
5. **Small.** The goal still says "Take Ugrasena of Palakka alive" while he is already taken and the decision is open.
6. **Small.** When the cart came, its picture in the row of troops was an empty box for some seconds.
7. **Small, text rule.** Messages and endings say "the Samrat" alone, without the name, and "Vishnugopa" without "Prince" (`:142`, `:176`).
What the defeat sheet said: not seen, there was no defeat.

Good: A very good battle. Three clear fights, a real choice each time, and a moving answer ("A man like that I will meet in the open"). The walks between the camps take 15 to 25 seconds and are not boring, because a message or a cart comes on the way. The time is generous.
Not seen: keeping a king, the walls and the gate of the city, the rains, both defeats.

### Baz Bahadur (`bazbahadur`)
Try 1: won at 5:00 (The pass is held). 31 of 147 men were lost. Slow newcomer: yes.
1. Yes. The hint says to visit the villages with the Rani's elephant and then wait in the pass. The panel counts the time to the attack and the villages. The small map has a ring round each village. At the first village a message says to stay for a moment. Missing: nothing on the land or in the texts says "this ring here is the pass".
2. Yes. The Rani is chosen by her small picture, and a right click on the small map sends her to a village. The villagers walk to the pass alone. Nothing else is needed.
3. Yes: lost without an order in three of three runs (about 3:25).
4. No named person dies. The story says of the Rani's husband, without his name: "Her husband was dead" (js/missions/durgavati.js:37). The history text says "Most of the prisoners, Ferishta says, were killed" (js/missions/durgavati.js:127). Sultan Baz Bahadur "turns his horse" and escapes. The card of the Rani has no such word.

Faults, worst first:
1. Confusing: the pass is not named on the land. The camp ring is the pass, but it looks the same as the village rings on the small map. I had to guess it. js/missions/durgavati.js, `rings` of `bazbahadur`. *Idea:* give the pass its own mark, or write "in the pass, beside the tents".
2. Confusing: with more than 60 men, the button "Army" chooses only 60 ("60 of 102 soldiers. Press again for the next"). The message is gone after about a second. A newcomer then orders only part of the army and does not see it. After this the small pictures count only the chosen men (Spearman 13), while "Army" still says 102. js/main.js:128. *Idea:* keep the message for five seconds, or choose everybody.
3. Small: in the first attack only the front row fought. About 60 men stood behind them, near the tents, and did nothing. They hold their ground by rule (js/missions/durgavati.js, `judge`), but the player is not told. *Idea:* let men who stand within a few steps of a fight join it.
4. Small: "Keep Rani Durgavati safe" does not say that her men are strong only while she stands with them. The game says it only when it already goes wrong. *Idea:* one more line in the first message.

No defeat, so no defeat sheet was seen.
Good: a clear and pleasant first chapter. The time is just enough for three villages before the first attack and for the far one before the second. The ways are short enough not to be boring. The end, when men close the pass behind the enemy, is a nice surprise. The land looked right, nobody got lost, and the small map is easy to read.
Not seen: the outer land behind the ridges, the defeat texts, what happens when the Rani is beaten.
