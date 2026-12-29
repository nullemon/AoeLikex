# Playing the state before Version 94 by hand, on the laptop

Branch `claude/vigilant-bell-0fwbxz`, commit cc9896f. Nothing in the game was changed.

**How it was played.** Real mouse clicks and keys in a real Chrome window of its own (muted, beside the owner's
screen), 1920x1080, graphics card (RTX 4060). At least 4 seconds between two orders, so never more than 15 a minute.
Decisions only from what the picture and the messages show.
**One thing that is not like a person:** while I look at a picture and think, the page's clock is held. So I had more
time to think than a newcomer has, but not more orders. The times below are the game's own clock.

State of the list: 1 Medium **done** · 1 Easy **done** · 2 map builder **done** · 3 six battles: Kalinga **done**, Khatoli **done**, Purandar **done**, Ahmadnagar **done**, Umberkhind **done**, Raichur **done** (the last two are locked for a newcomer; opened with the test address `?all`) · 4 two hours in one window **done** (with gaps, see there) · 5 pages **done**

## What I would mend first (after the whole list)

1. **Easy, three foes: all three finish their Garden Palace within 20 seconds of each other, and the match is lost** (point 4, second match, 42 minutes in).
   I had 117 soldiers, the largest army of all four, and lost. The advice on the last page, "Send the whole army to the enemy's wonder at once", cannot work against three. `h_defeat.jpg`
2. **A lost part of a battle that one takes for a victory** (Raichur, match 9): something this big needs a message that stays until a button is pressed.
3. **The beaten enemy comes back three times** while the messages say "has fallen" (fault 1 below).
4. **An empty tent that cannot be destroyed** and swallows an army (Kalinga, fault 0 below).
5. **Placing mode swallows clicks** (fault 2 below). It happened in nearly every match, also in the long run.
6. **Rules shown too late:** "At least 14 must live" (Raichur) only when 16 are left; the peace offer (Umberkhind) for a few seconds only.
7. **Soldiers stand by while a house beside them burns or villagers die** (fault 5 below), and orders to a walled town lead round it (fault 4 below).
8. **Two lines printed over each other on the page of victory by palace** (point 4). Small, but everyone who wins that way sees it. `h_palacewin.jpg`

## The most important faults, in the order I met them

0. **Kalinga: an empty tent that cannot be destroyed, beside the real camps.** After the far camp had fallen (25:12) a whole
   Royal Tent with blue cloths stayed standing on its ground, "Royal Tent, Kalinga, 2000 / 2000". Mouse over it says "Royal Hall".
   The goal then says "Break the main house of every camp", so I led my army to it (35:54 to 42:50). Right click and Attack are taken, the elephants
   stand around it, and it stays at 2000: no word that it does not count. The archer tower beside it and the enemy's camp just north shot
   my army to pieces meanwhile: 24 men came, five were left at 38:27. It cost me about 25 minutes. Only the enlarged small map shows it pale instead of blue. The real camp to
   the north, attacked later with 7 elephants, burned down in about 40 seconds. Such a tent should fall with its camp, or not be
   clickable. Pictures `kal1_tent100.jpg`, `kal1_smallmap.jpg`.

1. **The beaten enemy comes back three times, and the messages say the opposite.** Match on Easy: the town of Vidarbha was
   burned to the last house at 21:24. Then, in the same moment: "Vidarbha has fallen." and "The old town has fallen, but
   Vidarbha does not give up! A prince has founded a new town in the south." The same at 24:39 and at 27:00, each time a whole
   town with hall, barracks and towers at once; the fourth stood on the spot where I had burned the second. In between
   "Its people ask for peace" (24:17, 26:06, 26:37) with nothing to accept it with, and "When they fall too, the match is won",
   which was not true three times. A newcomer on Easy must think that the match never ends. One new town would be a fine
   surprise; three are a punishment for playing well. If it must stay: the goal text should say how many are left, and
   "has fallen", "ask for peace" and "the match is won" should be silent until it is true.
   Pictures `m2_2124_new_town.jpg`, `m2_2520_news.jpg`, `m2_2823_fourth_town.jpg`.
2. **Placing mode swallows clicks.** If a building does not fit where I click, placing mode stays on (that is meant so
   that one can try beside it). But when I then go on to the barracks or the elephant yard and train soldiers, every
   click is taken as another try to build. Three times in one match: at 9:20 five swordsmen, at 12:15 (attack going
   on) the market, at 36:08 about twelve clicks: guards and elephants for the second army. A click on one of my own
   buildings, or on the place of a button in the panel, should end placing mode, or the message should shout.
   Picture `m1_3700_placing_swallows.jpg`.
   A fourth time, worse, on my own map (about 3:20): the first place for the archery yard was refused, I went on and clicked the
   Royal Hall to train villagers, and the archery yard was built behind the hall; the training clicks were lost.
3. **"Home" does not always choose the hall.** With nothing or with soldiers chosen it does. With **villagers** chosen it
   only moves the view, and the villagers stay chosen. The next click, meant for "Villager", is then "House". It cost me the first villagers in
   both matches (0:33 and 1:25), just when every newcomer does exactly this: send the villagers to work, then Home, then train.
   Picture `m2_home_keeps_villagers.jpg`.
4. **"Attack there" at a walled town goes the long way round.** I sent the army into Nagda over the small map
   (40:39, again 41:20). It walked past the shut gate and round the whole town by the west, in a long file, although it had
   nine elephants that break gates. Nine or ten soldiers died one after the other. Picture `m1_4319_detour.jpg`.
   At 29:37, with the wall already broken beside the gate, most of the army crossed the river and battered another
   wall on the far bank (`m1_2947_over_river.jpg`).
5. **Soldiers one screen away do not come to help.** In the attacks at 11:55 and 16:40 about ten villagers died each time
   while 16 soldiers stood in the south beside the barracks. A newcomer does not know that he must
   call them.
6. **The button "Together" shows what is so, not what a press does.** I wanted them to march together, pressed
   "Together", and had switched it off ("Own speed"). The text above the button says it rightly, but only after the press.
7. **"Gather point" and "Demolish" change places** between hall, barracks and elephant yard, also in one building when a
   study is finished. I pressed Demolish instead of Gather point. Good that it asks twice.
8. A right click into dense wood often meets the ground between the trees: the villagers walk there and stand
   idle. Ground right beside a tree could count as the tree.
9. Soldiers who gather before the barracks cover it: a click meant for the barracks chose a spearman, and the
   orders after it were lost.
10. "Rice Field" and "Cancel" stand on the same spot of the panel: pressing "Rice Field" a second time puts it away.
11. Small, harmless: pictures with an empty address (`<img data-pic="unit:elephant:0" src="">` and others) on the menu, the
    pages and the last page give load errors in the browser.

## Match 1: open match, Medium. WON at 60:36

Everything left as the start screen offers it: enemy Nagda, land medium, 200 people. We were Ahar.
669 orders in 60 minutes of play. Picture of the last page: `m1_victory.jpg`.

| | Ahar (I) | Nagda |
|---|---|---|
| soldiers in all / lost | 138 / 118 | 125 / 125 |
| villagers lost | 27 | 32 |
| studies | 3 | 20 |
| Kila Age | 16:53 | 22:44 |
| Shahi Age | never | 44:39 |

- **First attack:** warned at 11:31, seen by the watchtower at 11:55, first blow 11:58. Beaten off about 12:57. I did not
  manage to count the men (a small band, with horsemen). Cost: 9 villagers, 1 spearman, 1 archer, a storehouse and the watchtower.
  `m1_1239_attack.jpg`
- Second attack 16:08 warned, 16:40 there, about 10 villagers dead. Riders hunting villagers 20:47 (3 dead). Third
  22:36, small. Fourth about 40:30.
- My first assault at 28:00 with 30 men (and a few who came after) destroyed about seven buildings and died in the town
  (34:26). Nagda had rebuilt all of it by 41:18. The second went the long way round (fault 4). The third, 32 men with 20
  spearmen against the many horsemen and 8 elephants, with new men following, broke the town: hall down 57:24.

**Is Medium right for a newcomer?** Yes, I think: hard, never hopeless. The attacks are small and
announced. What makes it long is the assault, because the enemy builds everything up again.

**Where I did not know what to do:** when the gold near the hall was used up at 20:12, I found the next vein only by
chance. Many times 5 to 10 villagers stood idle because their place was used up.

**My own mistakes:** Chola soldiers bought instead of the study for blades; a double click took all villagers from the
fields to the gold; "Hold ground" pressed instead of a unit.

**What was good:**
- The messages. "Much gold is in store, and little food. The Market changes one for the other", "No soldiers are chosen,
  but the Barracks. New people would walk to the enemy and gather there. Right-click again if you want that", "Your
  army before Nagda is beaten, 2 of 12 are left. Gather a larger army before the next march", "The Royal Hall of Nagda is
  destroyed. Strike now, before its villagers build it again".
- The News list with times and the eye that leads there. The warning about half a minute before each attack.
- "5 are left" and the mark on the small map at the end: no searching for the last house.
- The market, which made an army out of too much wood.
- The change of the buildings from age to age, evening and rain, and the last page.

**Wrong words:** none found in this match.

## Match 2: open match, Easy. WON at 30:19

Everything else as offered. We were Avanti, against Vidarbha ("Raider"). 312 orders in 32 minutes. Last page: `m2_victory.jpg`.

| | Avanti (I) | Vidarbha |
|---|---|---|
| soldiers in all / lost | 46 / 32 | 41 / 34 |
| villagers lost | none | 25 |
| Nagar Age / Kila Age | about 7:50 / 13:28 | 17:01 / never |

- **First attack:** announced at 11:03 ("on the march to your town from the south-east") and **never came**: at 17:50, when I
  marched off, still nobody had arrived. Only at 28:11 some men fought one of my guards near my market. An announced attack that does not
  come teaches that the warnings mean nothing.
- I marched at 17:50 with 28 men (15 spearmen, 6 swordsmen, 5 guards, first elephants). Enemy hall down at 20:15, town burned at
  21:24. Without the new towns (fault 1) it would have been a very good first match of 21 minutes.
- **Is Easy right?** Yes, the enemy is weak and slow, and leaves time to learn. Only the end is wrong.
- **Good:** "Nobody has been there yet. Send somebody to look first", "No more food is near, and 7 villagers have gone to
  other work" (they did not stand idle), "Country people show where they stand: they are on the small map" with a number that
  counts down, the short text for the sheep, the overview button "Wood" that chooses all woodcutters.
- **My own mistakes:** fields ordered in the dark; far too many woodcutters (4000 wood at the end).

## Match 3: my own map from the map builder. It works, from the first brush to the match

Small, empty land, Ganges plain, by hand in about five minutes: a river from edge to edge with one ford, two starts, fruit, gold,
stone, woods. Named "Two Banks", kept, the whole page loaded anew, opened again from "My maps", Play, Medium.
Played to 10:49 (117 orders), then stopped as the list asks: neither won nor lost.
Pictures `mb_1_start` to `mb_9_enemy`.

- Everything I placed was in the match in its place. The ford carries soldiers, the enemy (Mulaka) had a real town with fields and
  towers on its bank at 10:49. The map stays kept after loading the page anew. No attack came in these ten minutes. Nagar Age at about 7:15.
- **Very good:** "Check" says what is missing with a "Show" button, and "Make it fair for me" adds it. The large brush, the
  short sentence for every thing ("Ford. Shallow water. People and animals can cross here"), the small picture of the map in the
  list, "This map has room for one other kingdom" on the start screen.
- **Faults:**
  1. "Now it is fair" was not true: it had complained that blue has much less wood, added fruit, stone and gold, but no
     wood. Pressed again, "Check" still complains. It should plant trees, or say "please plant wood yourself".
  2. "Keep" says nothing. Only the colour of its letters changes. One word, "The map is kept", would do.
  3. The list of trees is cut off at its right edge at 1920x1080 ("Date p", "Arec"); nothing shows that there is more.
  4. The two starts do not show on the small map while building (they do on the small picture in "My maps").

## Match 4: Kalinga, Samrat Ashoka, Medium. WON at the first try, at 67:21

573 orders. Pictures `kal1_*`. A newcomer can win it at the first try; the wrong tent (fault 0) made it 25 minutes longer than needed.

- 0:21 to 13:30 building up: 57 soldiers with 9 elephants. I began 6:51 early. Enemy hall down at 19:44, the three camps at
  21:49, 23:58 and 25:12, the two camps of the second army at 61:21 and 67:21.
- **First attack on my village:** announced at 23:58, "9 men of the enemy are leaving the far camp". They burned houses and the storehouse from about 24:45.
- **Faults:**
  1. **"The dead on both sides: 18" before the first blow** (13:36, `kal1_dead18.jpg`). I had sent away 18 villagers to make room for soldiers.
     They are counted as dead. In this battle, whose last page shows nothing but this number (415, `kal1_dead415.jpg`), it must be right.
  2. **The number of people.** The goal asks for "about 60 soldiers, about 8 elephants", the limit is 80, and an elephant takes 3 places. That
     leaves room for about four villagers. Nobody says so. I had 23 villagers when it said "You have 80 people, as many as there can be".
  3. "Send away these 15 people for good? Press again" and "Begin now, 6:51 early?" wait less than five seconds for the
     second press. Too short for slow hands; I needed three tries.
  4. **19 soldiers stand still while two or three archers burn the market and the houses in the same picture** (28:59,
     `kal1_idle_army.jpg`). The same as fault 5 above, but on one screen. The villagers' own houses should call the soldiers near them.
  5. The camps of the second army fill up again to 17 men without end and send 11 or 12 every three and a half minutes. When
     the fruit, the gold near the hall and the market are gone, a newcomer can only just keep up.
  6. "Idle" once led me to a villager in the middle of the enemy's town; the field I ordered then was laid there. (The villager may
     have been sent there by my own wrong click.)
- **What was good:** nearly everything else. The first texts say what to do, where the gates have few guards, how many
  soldiers are enough and how long there is time. "Samrat Ashoka does not go with the army, to stay out of danger". The streets, the
  market, the place before the hall one after the other. "The king of Kalinga is wounded, and his men lead his elephant away through the streets".
  "Lost only when ..." stands on the screen. "Food is running out, but your stores hold 1840 wood. Build a Market". And the last page.

## Match 5: Khatoli, Maharana Sanga, Medium. Lost at the first try (about 30:40), WON at the second, at 62:23

271 and 510 orders. Pictures `kha_*` (first try) and `kha2_*` (second). A newcomer can win it, but only after learning one thing:
**archer towers at the banner**. I had to find that out by losing; nothing in the text says it.

- **First try, lost.** I trained until 14:10 with one barracks and began with 63 soldiers. The first attack was seen at about 14:59, some 25
  horsemen with a second line behind; the others at 16:50, 19:30 and 22:50 (with the Sultan). Two soldiers were left at 23:56. The hall fell at 28:12 and
  the battle went on ("Your villagers can build a new one"); it was lost when the Maharana too was caught, at about 30:40. So the rule "lost only when the hall
  is gone and the leader has fallen" holds here.
- **Second try, won.** Two barracks, both studies, seven archer towers and a barracks beside the banner (`kha2_towers.jpg`), 60 soldiers, begun at 16:15.
  The first attack now cost about 12 men instead of 16 and later ones hardly any. Sultan beaten 26:41, prince taken 31:26, the three camps
  about 37:40, 39:00 and 42:40, the two camps of the second army at about 61:00 and 62:20. 216 of my 285 soldiers fell, 275 of theirs.
- **Faults:**
  1. **Wrong words** (26:56, `kha2_words.jpg`): "It begins at once when Sultan Ibrahim Lodi and Afghan Rider are badly wounded". The
     second name should be the Lodi prince.
  2. **The Maharana leaves the place I gave him** and fights in the front line by himself (second try 23:09). His fall is half of the defeat, so he should stay
     where he is put.
  3. **Two thirds of an army stand and look on** while the rest fight in the same picture (60:14, `kha2_watch.jpg`): after "Attack" on open ground the men
     who reach the spot stop there, though the enemy's tent and tower are in sight. The same as fault 5 above.
  4. **The battle is long after it is decided.** The Sultan is beaten at 26:41, and then come five camps, 36 minutes more. The second
     army's camps grew while I built up (16 and 19 men at 48:39, 27 and 23 at 58:33), so waiting makes it harder; nobody says so.
  5. While the army is away at the camps, small bands burn houses and the barracks at home. Three towers in the town ended that at once. A hint
     "Build an archer tower at home before you march" would help.
- **What was good:** "The Maharana is hit! His arm is lost, but he will not leave the field", and the men fight more fiercely after it: the best moment of
  all matches so far (`kha_arm.jpg`). "He will not be harmed" about the prince. "Fresh men of Mewar have come up". The defeat page
  with its "Next time". The last page says honestly where the old books disagree. The strength of both armies as small figures on the statistics page.
  The two camps of the second army fell in three and a half minutes to one army of 58: a good end.

## Match 6: Purandar, Shivaji Maharaj, Medium. WON at the first try, at 58:42

508 orders. Pictures `pur_*`. The best battle so far: it has an idea of its own (the stones), and it is explained so well that a newcomer can use it at once.

- 0:00 to 20:11 building up: 46 soldiers, four archer towers. I did not begin early.
- **First attack:** on the path at about 21:00; in the pictures I counted eight or nine men in front, and "a second line follows them" at 21:44. Beaten by the towers and the Mavale
  at about 23:10 without a single stone. Second attack: 31 men on the first bend at 24:16, all gone with one heap of stones (`pur_stones.jpg` is right after it).
  Third attack at about 26:30: 19 in the ring of the second bend, one man of mine lost by 26:47. The three tents burned at 28:47.
- Camps: near 29:50, main about 31:15, far about 32:45; second army 40:50 and 43:43; third army 50:30 and 58:42.
  135 of my 178 soldiers fell, 298 of theirs. Shivaji Maharaj came through unhurt.
- **Faults:**
  1. **An archer tower hides a heap of stones and takes every click on it** (`pur_hidden.jpg`). I had built one in front of the heap above the second bend. The text
     said "Nobody is beside the heap above the second bend: send a man there"; twice my right click sent the man into the tower instead. Only
     at the third try, with a click to the right of the tower, did he stand beside it. Building should be forbidden close to a heap, or the line of text should be a button that sends the nearest man.
  2. **The man beside the second heap was gone when the battle began,** and I do not know why; I had not knowingly sent him away. (Perhaps he stood in the way of my tower.)
  3. **The stones cannot be seen rolling.** I pressed with 31 men in the ring; in the picture taken about a second later they were gone and the bend was empty:
     no stone, no dust, no fallen. It is the great moment of the battle and should be shown. (At slow hands and with few pictures I may have missed a short one.)
  4. **A third army after "5 of 5".** At 43:43 "Break the main house of every camp: 5 of 5", and then "the third army of the enemy on its way". Khatoli
     had two. The counter should say from the beginning how many armies come, otherwise the end feels taken away. The last 15 minutes brought nothing new.
  5. **"0 men" in a camp that kills an army.** At the last camp the text said "main house 84%, 0 men", and my 24 soldiers melted to none between 52:39 and
     54:45. The arrows of the tent and of the tower beside it did it, as far as I could see. Say "0 men, but the archers in the tower shoot", or let soldiers take the tower first.
  6. **Soldiers behind the great tent cannot be seen** unless they are chosen; I thought most of my army was missing (52:39).
  7. **Placing swallows clicks, again** (fault 2 above): 33:21 to 34:12 twelve presses for soldiers went into a barracks that could not stand there, 50 seconds before the
     second army. With the ground refused, a click on a building should choose the building.
  8. **One building, three names:** the button says "Bazaar", the building site "Market", the finished house "Royal Bazaar". The text while placing says "Market (Royal Bazaar)".
  9. **Wrong words:** "Your army before Bijapur is beaten, 6 of 25 are left" (54:10). My army stood before a camp of Bijapur, not before the city.
  10. My village outside the walls (three fields, mill, bazaar, two houses) was burned at 22:11 to 22:24, 14 villagers were lost, while the texts spoke only of the bends.
      My own newcomer's mistake, but there is hardly room for a field inside the walls, and nobody says that the ground outside is not safe.
- **What was good:** the golden rings that turn red, "Stones on the first bend: 31 there" on the button, "Put one man beside each heap of stones". "Take in 3 volunteers for 100 food". "A hunter knows a
  grove full of fruit. He shows the place". "Horsemen! On the flat ground they are the masters. Back up the path!" The fort itself is beautiful. The last page
  says which parts are ours ("the stones, the three attacks and the burning camp are ours").

**Umberkhind and Raichur are locked.** In the list of battles they open only after the ones before them are won ("Win a battle to open the next"). While I looked for a proper way to open them I read
lines in `docs/campaigns.md` that explain the rules of Raichur; so I am no longer a true newcomer there, and any report of mine on Raichur must be read with that in mind.

## Match 7: Ahmadnagar ("The Gap in the Wall"), Sultana Chand Bibi, Medium. WON at the first try, at 54:52

464 orders. Pictures `ahm_*`. The most exciting night of all matches: listening for the mines, the wall flying up, the masons building until morning.

- 0:00 to 16:52 building up, begun 3:10 early with 58 soldiers and five archer towers. First mine empty at about 18:15, the second about 18:28, the third blew
  a hole into the wall about 18:45. The storming came in waves through the gap (seen at about 20:45, 21:30, 22:25, 23:20 and 24:10). Wall closed at 25:23.
- Camps: main about 28:45, near about 37:50, far about 39:30; second army about 46:00 and 54:52. 130 of my 183 soldiers fell, 267 of theirs.
- **Faults:**
  1. **One wrong right click, and the whole army is gone into the houses** (22:23, `ahm_inside.jpg`). In the full fort I wanted to pull the army back a few
     steps and hit an archer tower: "Army" fell from 64 to 6 within about ten seconds, 57 men had gone into the tower, the hall and the houses, in the middle of the
     storm. Nothing brings them all out together; I had to find and open every house one by one. "4 enemies are inside ... Fort lost in 29" followed at 24:26. Wanted: a tower takes
     its five and the others stay where they are; and one button "All come out".
  2. **After "Come out" the button "Demolish" jumps to the very same place.** Whoever presses twice, as slow hands do, presses "Demolish".
     I did not try whether it asks again. The two should never share a place.
  3. **"Fight behind the gap: the masons need room in it" cannot be done when the fort is full.** The wall stood at 3 of 6 from 20:22 to about 22:25,
     because my 60 men, sent behind the gap, spilled into it (`ahm_stuck.jpg`). My own house and tower had made the place narrow. The line
     should say how many men stand in the way ("9 men stand in the gap"), or show the place that must stay free.
  4. **I could build houses and towers onto the listening places** in the 20 minutes before (towers and houses stand in at least three of them). It did no harm in the end,
     but a listener sent to such a place went into the house instead of standing still. Better keep these places free.
  5. **Placing swallows clicks, again** (fault 2 above). For a wall the first right click only "starts over" and placing goes on; my next clicks for
     soldiers then turned into placing a house (33:58 to 35:00).
  6. **"Idle" leads to a villager outside the walls**, and the clicks meant for the fort then land in the river (9:34 to 10:51).
     "Another building stands there" is a clear answer, but I needed about eight tries to find free ground; showing the free places in green would help.
  7. **A button "Temple", dark, "Not in this battle"**, stands among the buildings (`ahm_temple.jpg`). At Purandar "Palace" stood in this place. As I know the owner's
     wish, nothing religious should be playable or offered; please check.
  8. **Drawing:** on the third page of the story the man kneeling at the hole has legs that stand up like an arch (`ahm_page3.jpg`).
  9. The bazaar has a fourth name here, "Stone Bazaar". The battle is called "Ahmadnagar" in the list I was given and "The Gap in the Wall" in the game.
  10. In the bazaar's place I had set a tower in front, and every click on the bazaar's middle then took the tower: 13 clicks lost without a word.
- **What was good:** everything between 16:52 and 25:23. "They are digging under the wall. Send men to the five places and let them listen." The red ring at the right
  place, "4 people or more: carry the powder out", "The second one too! But the third is lit. Everybody away from the wall!", nightfall, the hole, "The Sultana is standing
  in the gap. Those who had fled are coming back", "It is getting light. The wall is as high as a man!", and the morning (`ahm_gap.jpg`, `ahm_morning.jpg`).
  Matchlock men in a row are a joy to use. "Nearly all soldiers are on the way to the camp. Leave some men in the village" is the hint I had missed at Khatoli.
  The last page tells what is known and what is tradition.

## Match 8: Umberkhind, Shivaji Maharaj, Medium. WON at the first try, at 62:46

578 orders. Pictures `umb_*`. A newcomer sees this battle only after winning six others; I opened it with the project's own test address (`?all`), which changes nothing else.

- 0:00 to 13:47 building up, begun 6:16 early with 62 soldiers. Their army walked into the gorge past my hidden men; "Drums, now!" at about 14:35.
- **First attack:** at the barrier, about 14:38, riders first. My two hidden bands (about 13 men) were lost within half a minute because I split them as told:
  "5 men each" was far too few. With the whole army the barrier held, the pool was ours at about 16:25, the way back at 19:25. Rai Bagan asked for peace at about 20:15.
- Camps: 23:35, about 25:00, 45:13; second army about 52:40 and 62:46. 227 of my 280 soldiers fell, 173 of theirs.
- **Faults:**
  1. **The peace offer nearly passed me by.** I saw it with 13 seconds left and pressed with about 3. While I looked at my village there was only a changed
     line in the text on the left. The best moment of this battle needs a message in the middle, a sound, and more time. (What follows when it runs out I did not see.)
  2. **"5 men each" is misleading.** It is enough to hold a place where nobody attacks, but five men sent to the pool die there. Better: "hold it with 15 or more".
  3. **Fourteen men vanished on the way to "Way back"** (about 17:20 to 18:50). No message, and in the empty picture I saw nobody who had beaten them. "Your men on the way
     back are beaten" would have told me to send more.
  4. **Wrong words** (53:10, `umb_words.jpg`): "Your army before Mughals is beaten, nobody of 34 is left". It should be "before the camp of the Mughals".
     The same sentence was wrong at Purandar. It also came although the camp had fallen.
  5. **I could place an archer tower where no villager can go.** The barrier closes the gorge; the place was green, the 120 stone were gone, and only
     then: "A villager finds no way to the work". Another tower beside "Way back" was "destroyed" within seconds although nobody was to be seen (`umb_ghost.jpg`);
     the message does not say by whom.
  6. **Ordered onto the tent, soldiers do not defend themselves.** At 29:38 38 men beat on the tent of the main camp while 19 guards cut them down; one minute later
     12 were left, and that includes the men who fell at home. With "Attack" on the ground beside it the same thing went well later. Slow hands cannot repair this in time.
  7. **"The far camp" is the nearest one** to my village on the small map (`umb_farcamp.jpg`), and it was the first I reached.
  8. **A burned field burns for ever** (40:56 to about 55:30, `umb_burningfield.jpg`), with a villager standing at work in it. It is mended only when another villager
     gets the order with a right click. Nobody says so.
  9. After "Home" the hall was chosen, so my right click for the army only moved the hall's gathering flag; 17 men stayed four minutes in the
     burned camp (see fault 3 above, here the other way round).
- **What was good:** the idea. Letting them pass, the drums, the rain, "The way back is shut. Now they are in the trap", "A cart is ours. The drivers run into the
  forest, and nobody runs after them", and an ending with mercy: "Peace is made, and Kartalab Khan's army walks home". And when my army was gone: "8 young men of the country
  come to defend the village. The enemy believes that it is beaten, and takes his time." That is kind to a newcomer. The last page is honest about its sources.

## Match 9: Raichur, Emperor Krishnadevaraya, Medium. WON at the first try, at 55:27

464 orders. Pictures `rai_*`. Opened with `?all`. **Not a true newcomer here:** I had read some lines about the guns of this battle in `docs/campaigns.md`
beforehand, so I knew that one must draw the fire first. The game says the same itself.

- 0:00 to 13:55 building up. Begun 6:40 early with 71 soldiers (four elephants, three more on the way).
- 14:15 to 22:55 the guns. West guns taken 16:11, east guns 17:27. The rear guns fired into my men three times and were never taken.
- **First attack of the enemy** on me: about 20:40, "Their whole line is coming". Then men from over the river, from 1 to 21 in a minute.
- About 23:00 the first part ended, **lost** as I know now. Then three camps (31:45, 34:00, 37:57), two of a second army (45:50, 47:20), two of a third (54:00, 55:27).
- 149 of my 201 soldiers fell, 236 of theirs. With 11 to 23 elephants no camp held longer than about a minute and a half.
- **Faults:**
  1. **I lost the first part and did not notice; I took it for a victory.** The order was in the middle of the fight, I trained men at home for 36 seconds, and
     when I looked again the text said "Break the main house of every camp: 0 of 3". Only the very last page told me: "After a setback nobody gave up".
     If there was a message, it was gone before I came back. Something this big must stay until the player presses a button.
  2. **"Men left: 16. At least 14 must live" appeared only when I had 16 left** (`rai_sultan.jpg`). I had never seen that rule before. It should stand there from the beginning of the battle.
  3. **How many men make the guns fire is not said.** "Send a few men into one ring": three died at the trench, then four at the edge of the ring, seven men for nothing, and
     the guns stayed "loaded, 3 men in". Ten horsemen worked at once. "Send 8 or more" would do.
  4. **The way from the west guns to the east guns leads through the ring of the rear guns.** With one "Attack" order 21 men were inside it, the guns fired, 24 ran, all
     archers were lost. Men on an attack order also run after enemies into the next ring. The way should go round rings that are loaded.
  5. **"Running from the guns": orders seem to count for nothing meanwhile.** At 19:15 I ordered the attack; 35 seconds later nobody had come. Say "they do not listen yet".
  6. **A house burned down a few steps from my waiting army of 41, and nobody lifted a hand** (`rai_house.jpg`, about 29:30).
  7. **"5 of 5", then a third army with two more camps** (`rai_5of5.jpg`), as at Purandar. Say at the beginning how many armies come.
  8. At 45:01 to 45:26 about a dozen elephants stood round a tent while only a few struck it: 73% to 67% in 25 seconds.
  9. The village has only a small tent called "Camp" and no hall. The Royal Hall button glows, which helped me, but no word says why. "Home" went on
     choosing the little camp even when the hall was built.
  10. My elephants stood in front of the Elephant Yard and caught my clicks (`rai_elephants.jpg` shows how they pile up).
  - My own mistakes: "Wall" pressed by accident; twelve clicks on a bazaar that said clearly "0% built. No worker".
- **What was good:** the best battle of the six. The red rings, the line for each row of guns with its bar, "They will fire now: call everybody else back", "The guns are
  silent. They need time to load. Now!", and then the elephants among the guns (`rai_charge.jpg`). The trader who sells food for gold. The hunter who shows gold.
  The last page hides nothing, neither the dead nor the robbery. And the Medium level lets a newcomer lose the first half and still win.

### The six battles together

| battle | tries | result | time |
|---|---|---|---|
| Kalinga | 1 | won | 67:21 |
| Khatoli | 2 | lost, won | about 30:40, 62:23 |
| Purandar | 1 | won | 58:42 |
| Ahmadnagar | 1 | won | 54:52 |
| Umberkhind | 1 | won | 62:46 |
| Raichur | 1 | won | 55:27 |

"A newcomer wins within three tries" holds for all six at 15 orders a minute. I did not play a match of doing nothing, so "doing nothing never wins" is not tested by me.
All six take about an hour. The special idea of each battle lasts 5 to 10 minutes; after it comes the same war of tents every time, for 25 to 40 minutes.
That second half is where I grew tired. One army fewer on Medium would do these battles good.

## Point 4: two hours in one window, at "very fast"

One window, 14:24 to 16:22, 1920x1080, land Large, people 300, stores Rich, Shahi Age from the start, level Easy. A separate meter wrote one line a minute.
**Read this first, it was not one single unbroken match:**
- Matches end by themselves, so there were four, three of them started with "Play again".
- The button "Menu" on the last page **reloads the page**. That happened at 15:03 and at 16:22. So the longest unbroken life of one page was **79 minutes**, not 120.
- 15:36 to 15:49 the game stood on the last page, because my watch missed the victory. These minutes are left out of the table. For 15:03 to 15:08 the meter had no picture rate.
- To fill the yards quickly, a small script of mine did the routine clicks (trade, train, move the view), quicker than 15 a minute. So point 4 says nothing about how hard the game is for slow hands.
- All kinds of buildings stood at some time, but never all in one match: the palace only in the first, gate, mill and watchtower only in the third. **Walls I never got to stand.**

| minutes | people at the end | pictures per second, mean | slowest minute | longest single picture | tab memory (MB) | script memory at most (MB) |
|---|---|---|---|---|---|---|
| 0-10 | 121 | 154 | 101 | 217 ms | 1459-2199 | 100 |
| 10-20 | 82 (new match) | 160 | 72 | 696 ms (match starting) | 1272-1475 | 76 |
| 20-30 | 265 | 109 | 78 | 46 ms | 1421-1563 | 79 |
| 30-40 | 133 (lost) | 127 | 113 | 46 ms | 884-1502 (page reloaded) | 79 |
| 40-50 | 186 (new match) | 137 | 71 | 46 ms | 1146-1426 | 69 |
| 50-60 | 300 | 102 | 79 | 63 ms | 1356-1486 | 66 |
| 60-70 | 300 | 107 | 72 | 146 ms (battle) | 1388-1606 | 64 |
| 70-80 | 300 (only 2 minutes played) | 86 | 86 | 50 ms | 1320-1439 | 67 |
| 80-90 | 58 (new match) | 163 | 129 | 563 ms (match starting) | 1184-1336 | 81 |
| 90-100 | 300 | 112 | 88 | 96 ms | 1323-1674 | 83 |
| 100-110 | 294 | 70 | **47** | 271 ms | 1486-1695 | 79 |
| 110-120 | 249 | 68 | 50 | 125 ms | 1462-1676 | 78 |

- **No crash, no script error, no picture longer than 0.3 seconds during play.** Always smooth to the eye.
- **Memory does not run away.** It follows the size of the town and falls again. Chrome's own graphics process held 2 to 3 GB on top of the tab.
- **Rain costs the most.** Same town, 300 people: about 155 dry, 75 to 90 in rain.
- **The last 20 minutes were the slowest** (47 to 76), though the third match had as many people in rain and kept 72 or more. That may be the age of the page,
  or the 58 idle villagers and the fighting of that match. I cannot tell which; it deserves a look with one unbroken match.
- The graphics card was only about 30 per cent busy and no other program used it for drawing when I looked (16:11). So the limit is most likely the computing on the processor. A weaker laptop will feel it.

**The four matches**

| | foes | result | time | my largest army |
|---|---|---|---|---|
| 1 | 3 | won, by palace | 26:08 | 78 |
| 2 | 3 | **lost**, by their palaces | 49:30 | 117 |
| 3 | 1 | won | 65:22 | 171 |
| 4 | 1 | won (I did not see the last page; the game's own count of victories says so) | about 65 | 120 or more |

- **Faults:**
  1. Three palaces at once on Easy, see the top of this report.
  2. The page of victory by palace: the end of the sentence "... before a work that will outlast you both" lies on top of the line "Time 26:08 · Level Easy ..." (`h_palacewin.jpg`).
  3. One's own palace has no "Demolish" and the match ends 8 minutes later, whether one likes it or not. There is no "go on playing" after a victory. Who loves building loses the town in the best moment.
     A choice "without palace" among the match settings would solve this and fault 1.
  4. When trees or fruit near the hall are used up, 20 to 70 villagers stand idle at once, and the Idle button takes them one at a time. A way to choose all idle villagers is missing, or I did not find it.
  5. For the owner to decide: right click on the old banyan says "This old banyan is holy to the people: nobody fells it." If nothing religious is wanted in the game, "old and dear to the people" would do.
- **What was good:** a town of 300 is a splendid sight (`h_town.jpg`). The battles stay readable with a hundred men (`h_battle.jpg`, `h_march.jpg`). "Your soldiers hold the ground around the Garden Palace. The count has stopped." is a clear message.
  "Play again" keeps all settings. The trader rescues every shortage.

## Point 5: the pages in three sizes

Pictures: `p5_start_*` (start), `p5_sb_*` (soldiers), `p5_b_*` (buildings), `p5_st_*` (studies), each 1920, 2560 and 1366.
(To stay under 300 KB some are made smaller than they were seen.)

- The start screen is good in all three sizes.
- The lists are readable everywhere. At 1366x768 the names of the last row of soldiers (Shahi) are cut in half at
  the lower edge, and the last row of buildings is cut at 1920 and 1366. The list scrolls, but nothing shows that well.
- The picture of the siege yard: its roof is cut off by the frame.
