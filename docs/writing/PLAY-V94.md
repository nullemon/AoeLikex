# Played by hand: Version 94

How: Chromium at 1280x720, mouse and keys only, one order every few seconds of the game, the game's own speed "very fast". The game stood still while I looked at a picture and thought. To find small things in a picture quickly I was helped by a list of what is visible on the screen; nothing hidden was read, and no order was given in any other way. After a mend the match was saved, the page opened again, and the match continued.

## Results

| What | Level | Tries | Result | At |
|---|---|---|---|---|
| Open match, Chola against Satiyaputra, the Kaveri | Easy | 1 | won | 40:26 |
| Open match, the same two on the Kaveri | Medium | 1 | won | 35:39 |
| Dholpur (Maharana Sanga) | Medium | 1 | won, in the war for the camps | 53:03 |
| Gagron (Maharana Sanga) | Medium | 1 | won: the battle itself at 17:42, then the camps | 48:59 |
| Bayana (Maharana Sanga) | Medium | 1 | won: the battle itself at 22:27, then the camps | 49:56 |
| The Cousin, Gudapura (Prithviraj Chauhan) | Medium | 1 | won: the battle itself at 17:50, then the camps | 51:47 |
| The Last Gate, Ranthambore (Hammir Dev Chauhan) | Medium | 1 | won: the battle itself at 18:14, then the camps | 69:49 |
| The Road from Surat, Dindori (Shivaji Maharaj) | Medium | 1 | won: the battle itself at 26:20, then the camps | 48:50 |

## Open match on Easy: won at the first try

| Time | What happened |
|---|---|
| 7:20 | Nagar Age |
| 13:20 | Kila Age |
| 17:10 | "Soldiers of Satiyaputra are on the march to your town". They met my army on its way and never reached the town. |
| 22:10 | Shahi Age |
| 25:40 | My army stands before a village that is nobody's and does nothing (fault 1) |
| 27:50 | The hall of the enemy is down |
| 28:45, 32:55, 34:50 | A prince founds a new town, three times |
| 40:26 | Victory |

**Faults, the worst first**

1. **A village that is nobody's looks like the enemy's town. Mended.** After five minutes of marching through the dark I found huts of the first age with a blue and white flag. I sent 60 men there with Attack. They arrived, stood between the houses and did nothing. No name showed under the mouse. Now three soldiers who come to such a village are told once: "This village belongs to no kingdom. March on. Satiyaputra lies north-east of the Royal Hall." Under the resting mouse stands "A village house: nobody's enemy". Test `hamlet.mjs`. Picture: `played94/easy-hamlet.jpg`.
2. **The victory was promised and did not come. Mended.** "When they fall too, the match is won" was said three times, and three times a prince founded a new town. Before that came "Satiyaputra has fallen." and directly below "Satiyaputra does not give up!". Now it says "this town is beaten" as long as a new town may follow, the false "has fallen" is gone, and the goal at the left says where the new town lies. Test `prince.mjs`.
3. **Buttons cut when one or two people are in training. Mended.** "Ring bell" and "Gather point" lost their last letters, the words of the water engine ran out of their button, and a wide gap stood empty beside them. The row of those in training was pushed off the end by "Demolish". Picture: `played94/easy-cut-buttons.jpg`.
4. **New villagers stand at a grove that is used up. Mended.** The gathering point of the hall was on fruit. When it was eaten up, the new villagers stood there idle: once I found eleven idle people in the town. They now go to the next grove, or to other work near by. Test in `rally.mjs`.
5. **A rock that looks out over a roof could not be clicked. Mended.** I had built a house before the stone. Its upper edge was still to be seen, but a click there did nothing: the villagers walked there and stood. Now the visible edge is enough.
6. **The stone thrower was a speck on its button. Mended.** The view was already set for the great new picture, which is not there yet. The small machine is shown large again until then.
7. **"New people from the Royal Hall will gather here"** was also said when the flag stood on a grove, where they begin to work at once. It now says "New villagers will go to work here".

**Not mended**

- **The three new towns are the same thing three times.** They fall in one or two minutes each on Easy. What takes the time is the march. To me this was the dull part of the match: from 28:45 on nothing could go wrong any more. (`js/again.js`: on Easy the prince has 5 men, or a quarter of the player's.) One new town with twice the men would be better than three.
- **A villager who gets three building orders one after the other builds only the last.** The other two sites stand there untouched, and nothing says so. Shift makes a row, but a newcomer does not know that.
- **The goal at the left has no ground of its own.** When my army stood under it, the words lay over health bars and could hardly be read.
- **"At most 60 can go at once"** came at every press of Army, in a large fight every few seconds, and lay over the middle of the picture. **Mended:** once a minute at most. Test `toldmost.mjs`.
- Without a scout the way to the enemy is a guess. "North-east" was right, but I came past his town on the wrong side and found it only by the yellow ring on the small map.

**What is good:** the town grows beautiful with each age; the evening light in the houses; the word about the march of the enemy; "Lost: 1 Stone Thrower" with the eye that leads there; the reasons why a house cannot stand here; the market explains itself.

## Open match on Medium: won at the first try

| Time | What happened |
|---|---|
| 5:39, 10:19, 14:46 | Nagar, Kila and Shahi Age |
| 15:01 | "Soldiers of Satiyaputra are on the march to your town". My 26 men beside the Archery Yard beat them without an order. |
| 21:00 | March with 63 men along the way the enemy had come |
| 22:10 | At his walls. Walls, open gate and burning houses in the rain are the finest picture of the match. |
| 24:10 | The old town is gone, two minutes after the first blow |
| 24:10, 27:24, 31:17 | The three new towns |
| 35:39 | Victory. 77 of my 112 men fell, and 141 of his 144. |

It was quicker than on Easy because I knew the way now and lost no time at the village. The new towns of Medium fight better than those of Easy: at the last one I lost twenty men.

**Faults**

1. **"Send three villagers to the gold rocks north of the Royal Hall", and there is only black ground. Mended.** Nobody had ever been there. The eye beside the word showed a black picture, and my five men went to the wrong place and stood in the dark. Now it says: "There is gold north of the Royal Hall, where nobody of yours has been yet. Send three villagers there to look for the rocks." Test in `goldword.mjs`.
2. **The gathering point of the hall on a rice field did nothing. Mended.** Three new villagers stood on the field, idle, while another worked. Now the first works on the field, and the next ones take the next free field or other work near by. Test in `rally.mjs`.
3. **"Satiyaputra can fight no more. Its people ask for peace."** and twenty seconds later "Satiyaputra does not give up!". Three times. The word comes from `js/ai.js` (line 106), which is not mine: it should be kept back as long as `mayCome(g)` of `js/again.js` is true.
4. **"0 improvements" on the last page, and 8 of the enemy.** That is true: I never thought of them, and nothing in the whole match told me that a Vidyapitha makes the soldiers better. One word about it in the Kila Age would help a newcomer.

**What is good:** the last page is beautiful and says all that one wants to know.

## Dholpur on Medium: won at the first try, after the battle itself was lost

| Time | What happened |
|---|---|
| 2:52 | My own mistake: I clicked "The army is ready" and its question "Begin now?" twice while I looked for a villager behind it. The battle began 17 minutes early, with 39 men. |
| 3:40 to 4:45 | I attacked the first camp at once. Nobody of 39 came back. |
| 5:22 | All three generals march on the village |
| 7:04 | Maharana Sanga is badly wounded and carried home. The Royal Hall stands, so the battle goes on. |
| 8:20 | He stands before the hall again |
| 18:28 | My first attack on a camp fails, but its main house is down to 38 parts in a hundred |
| 28:48, 33:21, 46:43 | The three camps fall. At 36:00 all my houses for soldiers were burned, and I built four new ones. |
| 50:44 | The last army of the enemy pitches a camp |
| 53:03 | Victory |

**This was the best hour of all.** From "nobody of 39 is left" to the victory there was always a way to go on, and the village was in danger again and again.

**The new rule of the wounded leader reads well.** "Maharana Sanga is badly wounded and carried home. Nothing is lost while the Royal Hall stands: hold it, and the Maharana is back in 1:15." After it I knew what to do. The line at the left, "Lost only when the Royal Hall has fallen and Maharana Sanga is badly wounded", says the rest.

**Faults**

1. **New soldiers walked to the empty camp in the field while the village burned. Mended.** The gathering point that the battle sets for the army stayed there also in the long war. 41 men stood in the field, far away, and 13 villagers died at home. Now new soldiers stay beside their houses as soon as the long war begins. Test `longwar.mjs`.
2. **Villagers without work stood idle in the long war. Mended.** In a battle they found new work by themselves only while the village was built. Now also in the war for the camps, which lasts 45 minutes. Test `longwar.mjs`.
3. **"The Market changes one for the other", and there was no market. Mended.** The game counted a market of the country people, which nobody can use. Test `longwar.mjs`.
4. **"Your army before Delhi is beaten". Mended.** It was beaten at a camp near Dholpur. Now: "at the camp of the enemy".
5. **"3 villagers of the country have joined. They will work for the army."** They stood in a field and did nothing. Mended: "They wait there for work: the Idle button finds them."
6. **"The main camp: main house 82%, 1 men"**, "0 men". Mended: "1 man", "nobody left".
7. **"His camps are weaker now. This is the time to strike!"** came when no camp was left. Mended.
8. **The words of the improvements in the Barracks ran out of their button** as soon as three were in training. Mended. Test in `played94.cjs`.

**Not mended**

- The list at the left is very long while the battle goes on: eleven lines with "Then comes the war for their camps. It begins at once when Mian Makhan, Mian Farmuli, Mian Maruf and Mian Husain are badly wounded". It covers a quarter of the height and nobody reads it in the fight.
- Villagers sent to a place one step beside a tree stand there. The flag of the hall understands such a click, a right-click with villagers does not.

## Gagron on Medium: won at the first try

| Time | What happened |
|---|---|
| 10:42 | I begin ten minutes early with 52 soldiers. 85 people are the most, and nothing better was left to do. |
| 11:42 | His first line is broken: 28 of my men are gone |
| 13:05 to 15:20 | Three bodies of tired men come up the road, then the horsemen of Gujarat |
| 16:19 | "He stands alone. Get the men out of the ring!" |
| 17:42 | Maharana Sanga rides into the ring, the Sultan yields, the first battle is won |
| 20:24 to 24:35 | The three camps fall. "But the scouts see the second army of the enemy on its way." |
| 33:18, 43:29 | The second and the third army are beaten as well |
| 48:59 | The last camp falls: victory |

**The ring round the lonely Sultan is the finest idea I met.** Everybody steps back, one king rides to the other, both under their parasols. Picture: `played94/gagron-ring.jpg`.

**Faults**

1. **"Keep Sultan Mahmud safe" and, in the same list, "It begins at once when Sultan Mahmud Khalji is badly wounded". Mended.** One line forbids what the other seems to advise. Here the line now ends after "Then comes the war for their camps". Test `spares.mjs`.
2. **In the moment of the ring came: "Nearly all soldiers are on the way to the camp. Leave some men in the village."** They had only stepped back, as they were told. Mended: not while the king waits in the ring.
3. **The yellow frame on the small map cut through the names of places. Mended** in `js/render.js` (seen at Khatoli: "The b nner").

**Not mended**

- **The long war is too long after a good victory.** The battle is over after seven minutes, the most beautiful ones. Then 31 minutes follow with eight camps in four armies, always the same work: march, break, march home, train. The headline "Break the main house of every camp: 3 of 3" was twice followed by "3 of 5", "5 of 7". A buyer feels cheated there: the number should say from the start that more will come. Two armies would be enough for a player who won the first battle. Not changed: battles stay as they are unless the owner says so (`js/missions/goon.js`).

## Bayana on Medium: won at the first try, after the Royal Hall had fallen

| Time | What happened |
|---|---|
| 14:01 | I begin six minutes early with 60 soldiers |
| 14:15 | Dust on the road from Hindaun. 28 seconds later 7 of the 10 riders who may get in are in the fort. |
| 15:21 to 19:30 | Three troops of riders beaten on the roads. "Only the wind" came twice. |
| 21:10 | Abdul Aziz comes on the Agra road with two troops, and the soldiers of the fort come out. The best fight of all. |
| 22:27 | His standard is taken, the first battle is won |
| 26:36 | The near camp falls. I march on without waiting, and lose the whole army at the main camp. |
| 37:07 | The Royal Hall falls |
| 39:50, 40:59 | With 60 men I break two camps, then build a new hall |
| 49:56 | Victory |

**The dust is a fine idea.** Is it riders or the wind? One has to look, guess and go. Picture: `played94/bayana-agra-road.jpg`.

**The fall of the hall was not the end**, exactly as the rule says. "The enemy believes that the war is over, and most of his men go home. Use the time: build a new Royal Hall!" That saved me, and I felt it was fair.

**Faults**

1. **When the hall is gone, Home went to a house before the fort, far from my village. Mended.** In the worst minute I did not find my own village again. Now Home goes to the houses of the village. Test in `played94.cjs`.
2. **"At most 60 can go at once" at every press. Mended:** once a minute. Here it even said "the nearest 60 of 61".

**Not mended**

- **The road from Hindaun is unfair when it comes first.** The other roads are long; this one is so short that the riders are at the west gate about eleven seconds after they come out of the dust. The army stood in the middle, as the game had told me, and 7 of 10 were in before it had turned round. Three more, and the battle would have been lost after two minutes. Cause: `ROADS` and `NEWS` in `js/missions/sanga.js`; the order of the roads is drawn by lot. Not taking this road first would be enough.
- **The Royal Hall fell while my 60 soldiers stood beside the village and did nothing.** They stood about 15 steps away, where new men gather. The word "Your Royal Hall is under attack" came six times, and I was busy with the market. A newcomer expects that men standing beside the hall defend it. A question for the owner, because it changes the battles: should soldiers without an order help when the hall near them is struck?
- **The better one plays, the more camps one has to break.** A camp that falls before minute 48 of the game brings a new army with new camps; one that falls later does not. So the war ended at about 48 to 53 minutes in all three battles, however well I played. At Gagron I was quick and had to break eight camps in four armies; here I lost an army and a hall and needed only five camps. Nobody will understand that.
- "Royal" (among the buildings) opens a second row, and only there one finds "Royal Hall". When the hall has just fallen, the button for it should be in the first row.

## The Cousin (Gudapura) on Medium: won at the first try

| Time | What happened |
|---|---|
| 13:38 | I begin seven minutes early with 51 soldiers |
| 14:21 | The gate is down. Devabhata gathers his men before the hall. |
| 14:33 to 16:34 | Twice my foot soldiers go in alone and fall. The commanders do not move, because the king is far. |
| 17:42 | The king rides in the middle. Now the commanders come too, and Devabhata lays down his sword. |
| 24:18, 27:50 | The three camps fall. Meanwhile 10 villagers die at home. |
| 42:44 | My Royal Hall has 121 of 2480 left |
| 51:47 | Victory, after seven camps in three armies |

**The three commanders who look at the young king are a very good idea**, and one learns it by failing: "The men of General Skanda look round for the king, and stay where they are." The rain in the evening, with light in the windows, is beautiful. Picture: `played94/cousin-hall-burnt.jpg`.

**Faults**

1. **Nothing in the game says that villagers can mend a damaged hall. Mended.** Mine stood at 121 of 2480, black and burning, for five minutes. With 25 villagers it was whole again in ten seconds. Now, when it is quiet: "The Royal Hall is badly damaged. Villagers can mend it: choose some and send them to it." At most once in five minutes. Test `mendhall.mjs`.
2. **"Fight beside him to win his trust": beside whom, and whose trust? Mended:** "Where the king fights, the commander beside him trusts him more."

**Not mended**

- **Two halls stand side by side in the fort, both with a blue flag, and only one counts.** The first belongs to the families of Gudapura and cannot be struck; the second is the main house of a later camp, set down in the same fort. I searched for it for two minutes. A camp should not be pitched inside the fort that has just been won (`js/missions/goon.js`, the place of the camps).
- **Eleven pictures of people make the names too small to read:** "Minister Kadambavasa" and "Bhuvanaikamalla" at 1280x720. Shorter names under the pictures ("Kadambavasa") would help.
- 10 villagers died while the army broke the last camp. The bell that calls them into the hall is there, but nothing speaks of it in that moment.

## The Last Gate (Ranthambore) on Medium: won at the first try

| Time | What happened |
|---|---|
| 11:36 | The Sultan comes, on time. I have 66 soldiers behind the walls. |
| 12:32 | The ramp of sandbags reaches the rocks below the western tower |
| 13:13, 15:17, 17:04 | It burns three times, as soon as men stand on the wall above it |
| 13:27 | The gate is broken |
| 14:47 | "They come up out of the ground, inside the wall!" I had come too late with the oil. |
| 15:54 | "The grain is gone. Ratipala and Ranamalla have led their men out." |
| 18:07 | "Rain! The sandbags slide, and the lower camp stands in water." The first battle is won. |
| 33:18 | The near camp falls, with 30 of my 43 men |
| 33:30 to 62:00 | Half an hour without getting anywhere (see below) |
| 61:06 | "The enemy is running short of men and food. His camps are weaker now. This is the time to strike!" |
| 68:10 | The far camp falls |
| 69:49 | The main camp falls: victory |

**The best battle of all I played.** The ramp that grows, the grain that goes down, the tunnel, the two men nobody can trust, and at last the clouds in the south: something new every minute, and every line says what to do. The page at the end tells honestly that the fort fell in July 1301. Picture: `played94/lastgate-ramp.jpg`.

**Fault, mended**

1. **The question about the gathering point betrayed an enemy nobody had seen.** "No soldiers are chosen. New people would walk to the enemy" came at an empty spot in the dark of the forest. It now counts only enemies that are shown. Test in `played94.cjs`.

**Not mended**

- **Villagers sent to a tree close behind the wall walk out at the gate and round the whole fort, past the enemy.** The tree south of the hall is 10 steps away; the way there is ten times as long. About 40 of my villagers died on it in half an hour before I understood why. Inside the walls there is no wood at all. A line would help ("The way there leads out of the gate and round the fort"), or a few trees inside the walls. A question for the owner, because it changes the battle.
- **After the first victory comes the longest and emptiest part.** From 33 to 61 minutes the same thing happened every four minutes: 12 men came, I lost as many as I had trained. The help of the country (260 gold, 250 wood) keeps one alive, but does not bring one forward. The line at 61:06 was the way out; it could come ten minutes earlier.
- "They come to the village!" is said here too, though it is a fort.
- "Muhammad Shah" and "Ranamalla" are very small under their pictures.
- "10 of the king’s men stand too close to Ratipala and Ranamalla" stood in the box before the battle had begun, although I had sent nobody to them: new soldiers simply gather there.

## The Road from Surat (Dindori) on Medium: won at the first try

| Time | What happened |
|---|---|
| 17:36 | I begin three minutes early with 66 soldiers |
| 17:43 | "The train has stopped. It will not move without riders beside it." I send a third of my men to each part, and it moves. |
| 18:15 | "Young Ikhlas Khan is charging without waiting for his friends!" At 19:10 he is wounded. |
| 21:52 | All men at the end of the train have fallen. I send help at once, but at 22:50 eight loads are lost, and ten are the most that may be. Two that were already being led away I win back. |
| 24:58 | "Daud Khan is coming himself. Turn and meet him!" |
| 25:29 | "They are turning back. Their horses can do no more. Let them go!" |
| 26:20 | 22 loads are in the hills: the first battle is won |
| 28:47, 39:34, 48:50 | The three camps fall: victory |

**A very fine battle, and the clearest of all.** Three circles with their names go along with the three parts of the train: gold when men are there, red when nobody is. One sees at once where one is needed. The bridge between looking after the train and hitting back is exactly right. Winning back a stolen load ("The load is ours again. It goes back to the train.") is the best moment. The village before it is the most lively of all six: a hunter finds gold, a smith makes the training quicker, a trader comes with a bullock, three hungry young men want to join. Picture: `played94/surat-train.jpg`.

**Fault, mended**

1. **The same tent had two names:** "Royal Tent" in the panel, "Royal Hall" under the mouse. Now it is a Royal Tent in both places. Test in `played94.cjs`.

**Not mended**

- **Building sites were left alone for two minutes and nothing said so** (Stable and Archery Yard, from 7:50 to 10:00). It is the same as with one villager and three orders: he goes to the last one. The Idle button counts nobody, because he works. A line such as "The Stable is only begun, and nobody builds it" would have saved me two minutes. With the question for the owner below.
- **While the army is away, the west side of the village burns** (two stables and several houses). The town had 100 places for people before, 74 after. Nothing asks whether some men should stay at home, except one line ("Leave some men in the village") when they are already gone.
- The names "The front of the train", "The middle of the train" lie over each other on the small map, until the train is spread out.
- The last camp fell at 48:50. Fifty seconds earlier, and a second army would have come (see Bayana). Nobody can know that.

## Questions for the owner

1. Should soldiers without an order help when a house near them is struck? (Bayana)
2. Should a villager who gets three building orders, one after the other, build all three? Today he builds only the last. (Since then the game says it: after 45 seconds "The House is only begun, and nobody is building it. Send a villager to it.", `tools/tests/sites.mjs`.)
3. Should a quick player really have to beat more armies than a slow one? (camps that fall before minute 48 bring a new army)
4. Should there be some trees inside the walls of Ranthambore, or a line that says how long the way round the fort is?
