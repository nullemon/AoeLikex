# Played: one open match and four battles

Played on 26 December 2026 with `claude/wizardly-curie-rkbddg` at commit `a387cd9`, in Chromium at 1920×1080, with
the mouse and the keys only. No game code was called. Five commits came to that branch while I played (now `1a66678`).
I did not play them, but I read their texts, and where a fault is already mended there I say so.

| Played | Level | Result |
| --- | --- | --- |
| Open match, Kalinga against Utkala | Standard | Lost at 28:39. I played it until 26:02 and then left it alone |
| Purandar, Shivaji Maharaj | Standard | Lost at 4:02, then won at 8:13 |
| Chittor, Maharana Pratap | Easy | Won at 10:20. Needed first, because Haldighati is closed until then |
| Haldighati, Maharana Pratap | Easy | Won at 6:00 |
| The Hydaspes, King Porus (my choice) | Standard | Lost at 11:17, in the last attack |

**Page errors: none.** The browser gave no error, no warning and no missing file in any of the games. I made three
errors on purpose at the end, to be sure that my listening worked: all three were caught.

How bad: **stops play** · **confusing** · **looks wrong** · **small**.
The pictures are in [`played/`](played/). They are made smaller to save space.

## The five that matter most

1. Haldighati: Man Singh stands in the middle of your army and nobody can hit him, for about three minutes (H1).
2. Purandar: the tents cannot be attacked by an order, and nothing says how to burn them (P1).
3. Purandar: you must roll the stones when a bend is full, but you cannot see anybody on the bends (P2).
4. Open match: soldiers stand still while houses burn close beside them (O1).
5. Open match: villagers stop working without a word when a grove or a field is used up (O2).

## Start screen and all battles

**S1. "You are …" is still in the stories. Confusing (your rule).**
I read the cards before each battle. I expected stories told about the person. Purandar, Pratapgad, Haldighati and The
Hydaspes said "You are Shivaji Maharaj", "You are Maharana Pratap of Mewar", "You are King Porus of the Pauravas".
Pictures: `start-haldighati-you.jpg`, `start-porus-you.jpg`.
*In `1a66678` the stories of Shivaji Maharaj and Maharana Pratap are mended. King Porus still has it. So do Padshah
Akbar, Peshwa Bajirao, Chandragupta Maurya, Rani Durgavati, Emperor Krishnadevaraya, Rani Naiki Devi, Pulakeshin II and
Samrat Samudragupta, and many cards in `js/data.js` ("You lead your people. If you fall, all is lost.").*

**S2. "King Porus has fallen". Confusing (your rule).**
I lost the battle. I expected "wounded". The title says "King Porus has fallen", and just below, the true part says that
he lived and kept his kingdom. Still so in `js/missions/porus.js:129`. Picture: `hydaspes-end.jpg`.

**S3. The small portraits are coarse pixels. Looks wrong.**
Villagers, soldiers and the heroes in the bottom panel look like an old pixel game, beside very fine buildings and
borders. The heroes suffer most. Picture: `open-pixel-portraits.jpg`; the hero buttons in `hydaspes-start.jpg`.
*The new branch speaks of seven new figures; I have not seen them.*

**S4. Titles are missing on the small labels. Small (your rule).**
When you point at the heroes the names are "Pratap", "Maharaj", "Porus", "Sur", "Tomar", "Chief". At The Hydaspes there
are two labels, "King Porus" and "Porus", for the king and his son, so I did not know who was who.

**S5. The Controls page opens a little scrolled down. Small.**
I pressed Controls. The first lines, with the choice of the look of the land, are cut off. Picture: `start-controls.jpg`.

**S6. "Campaign 1, chapter 1" for everybody. Small.**
Both Shivaji Maharaj and Maharana Pratap are "Campaign 1". A newcomer looks for campaign 2.
Picture: `start-haldighati-closed.jpg`.

**S7. "Next chapter" keeps the old level and does not say so. Small.**
I won Chittor on Easy and pressed "Next chapter". Haldighati began on Easy. The card shows no level.

**S8. Haldighati is closed at first. Small.**
The button says so clearly ("Closed. First win chapter 1"). But Chittor takes ten hard minutes, and Haldighati is the
battle that people will look for. Picture: `start-haldighati-closed.jpg`.

**S9. A page turned quickly looks half empty. Small.**
The text comes at once, the drawing slowly, line by line. For a moment you see feet without a body or stones in the air.
Picture: `chittor-ending.jpg`.

## Open match

**O1. Soldiers do not help when the town burns. Confusing, nearly stops play.**
At 19:44 and at 23:24 the rival came with an elephant, a chariot and swordsmen. My soldiers stood beside the Royal Hall,
two or three houses away. I expected them to run to the fight. They stood still until I gave an order. By then houses,
fields and the Archer Tower were burning. Pictures: `open-raid-2-soldiers-stand.jpg`, `open-raid-3-soldiers-stand.jpg`.

**O2. Villagers stop working without a word. Confusing.**
When a grove or a rice field is used up, the villagers stand idle and the field is simply gone. Only the small red number
on "Idle" grows. I found 18 idle at 9:58, and 15 at 16:18. One new villager also stood at a full grove with 7 food in the
hands. I expected a message, or that they look for the next field. Pictures: `open-idle-18.jpg`, `open-idle-15.jpg`.

**O3. Shift skips the building. Confusing.**
I placed a house, then held Shift and right-clicked on palms, so that the villager builds first and cuts wood after. The
villager went straight to the palms, and the house was never begun. Seen twice, at about 3:00 and at 22:42. Once, at
22:06, a Storehouse ordered the same way was built, but others may have helped. Shift and left-click for many houses in a
row works well. Picture: `open-shift-skipped.jpg`.

**O4. "Carrying 10 iron". Confusing, easy to mend.**
I pointed at a villager who works at the Gold Rock. Everywhere else the game says gold; here it says iron. Also seen with
King Porus ("Carrying 8 iron"). Still so in `js/ui.js:413`, which shows the inner name.
Picture: `open-carrying-iron.jpg`.

**O5. The bell button moves. Confusing.**
In the Royal Hall the bell stands at another place while an age is being reached, and the flag stands where the bell was.
In a raid I pressed the flag by mistake. I expected each button to keep its place. Picture, first normal and then
while an age is being reached: `open-bell-moves.jpg`.

**O6. The Gold Rock does not look like gold. Looks wrong.**
It is dark rock with orange veins. I took it for stone or coal at first. Picture: `open-gold-rock.jpg`.

**O7. Ground that you can see, but nobody has been there. Confusing.**
I placed a house on the dim edge of the land. I could see grass there. The game said "Nobody has been there yet. Send
somebody to look first". It happened five times. Dimmer ground, or a red shape in time, would help.
Picture: `open-dim-ground.jpg`.

**O8. "Something stands in the way" on free ground. Confusing.**
I could not see what stood there. Pictures: `open-in-the-way.jpg`, `open-dark-ground.jpg` (most of the first screen is
black, so the first houses are hard to place).

**O9. A rice field being made looks like a house being built. Looks wrong.**
It has a gate and logs. Picture: `open-rice-field-site.jpg`.

**O10. Villagers stay idle after the bell. Small.**
The game says "Everybody comes out and goes back to work", but the idle number went from 13 to 18.
Picture of the bell itself: `open-bell.jpg`.

**O11. "Utkala has entered the age of the Kila Age." Small.**
The words are doubled. "Utkala has entered the Kila Age." Still so in `js/main.js:226`.

**O12. The Kila Age button always asks for buildings that stand already. Small.**
It says "First build a Barracks and one more building that trains soldiers", though both stood.

**O13. The key H does nothing while you place a building. Small.**

**O14. In the first age the button of the next age is grey, and I saw no reason at first. Small.**
Later I found it by pointing at the button.

The fight with the rival: at 21:04 I sent 13 soldiers. They found Utkala's town and all died at the Archer Tower and the
chariots (`open-attack.jpg`). The rival was one age ahead at the end, and had gathered about
twice as much (`open-end.jpg`). For a newcomer,
Standard is hard. Some of that is my own slow play.

**Good:** the town changes beautifully with each age (`open-kila-age.jpg`). The bell works very well: the villagers hide
and the Royal Hall beats off the raid. People carry water to the fires. Repair is easy. The help at each button is clear.

## Purandar

**P1. The tents cannot be attacked by an order. Stops play.**
The goal is "Burn the camp". I right-clicked on the tents and used attack-move. The sword showed, but the tents kept
950 of 950 for about three minutes. They burn only when the men walk close beside them. I found that by luck. Nothing in
the game says it. Expected: the men go and burn it, or a message "Lead your men in between the tents".
Pictures: `purandar-tents-ignored.jpg`, `purandar-tent-picture.jpg`.

**P2. You cannot see the enemy on the bends. Nearly stops play.**
The order is to roll the stones "when the bend is full". I watched the path in every attack and never saw anybody on a
bend. In the first game I rolled two heaps over an empty path. I won the second game by counting: stones about 17 and
28 seconds after the message. Nothing on the hill shows which heap is the first, second or third.
Pictures: `purandar-path-strip.jpg` (one picture after the other), `purandar-first-stones.jpg`.

**P3. The stone buttons jump. Confusing.**
The goal box grows and shrinks, so the buttons move up and down, and I missed one in the fight. In the last attack a heap
was left but its button was gone. Pictures: `purandar-buttons-3.jpg`, `purandar-buttons-1.jpg`.

**P4. Men on "hold your ground" let gunners shoot them. Confusing.**
A single gunner a few steps away shot them one by one. Picture: `purandar-gunners.jpg`.

**P5. The same order stands twice, one box above the other. Small.** Picture: `purandar-order-twice.jpg`.

**P6. "Men 38, least 4" is hard to understand. Small.** Better: "Men 38. Keep at least 4."

**P7. The picture of the tent in the panel is another tent. Small.**
It is blue and white striped; the one on the ground is plain. Picture: `purandar-tent-picture.jpg`.

**P8. "Buildings destroyed 0" after three tents were burnt. Small.** Picture: `purandar-win.jpg`.

**P9. The ending says "Chhatrapati" for the year 1648. Small.** Mended in `1a66678`. Picture: `purandar-loss.jpg`.

**P10. Shivaji Maharaj runs alone into the fight. Small.** I had to call him back again and again.

## Chittor

**C1. The swordsmen run out of the fort by themselves and die. Confusing.**
On the first two days they went out through the gate in daylight, and 41 men became 20. I expected them to stay behind the
wall. Picture: `chittor-swordsmen-outside.jpg`.

**C2. Two orders against each other. Confusing.**
Within seconds the game says to get into the gap and to get away from the wall. The warning spoke of the northern trench.
My men stood behind the wall at the eastern one, and 9 of 11 died in about 15 seconds. The best way was to keep
everybody in the middle of the fort. That is almost the opposite of "hold the gaps".
Pictures: `chittor-warning.jpg`, `chittor-blast.jpg`.

**C3. "Day 6" after the win. Small.**
There are only five nights, but the goal box behind the victory says "Day 6: hold the gaps. Night in 1:11".
Picture: `chittor-win-day-6.jpg`.

**Good:** the masons mend by themselves, and new men come each morning. The ending is honest and full of respect.

## Haldighati

**H1. Man Singh cannot be hit, and the game does not say so. Nearly stops play.**
The goal is "Drive Man Singh from the field". My whole army stood round his elephant from 2:24 on. I right-clicked him; the
sword showed. I used attack-move. Nobody struck, and he did nothing either: 529 of 900 the whole time. Fresh riders came once in between, at
about 3:20. At 4:42 the
order again did not even move my men. He becomes a real enemy only at 5:16 ("Now Man Singh himself comes forward"), and
"Thin out his army first" comes after that. At 0:53 a message says that he will come again, but the goal does not.
Expected: a goal like "Man Singh is resting in his camp. Next attack in 1:20", and no sword over him.
Pictures: `haldighati-man-singh-1.jpg` (2:36), `haldighati-man-singh-529.jpg` (2:51), `haldighati-man-singh-2.jpg` (3:15),
`haldighati-man-singh-3.jpg` (4:22), `haldighati-guard.jpg` (5:29).

**H2. The new way out comes without a sign on the land. Confusing.**
At 3:55: "bring Maharana Pratap back through the pass behind you", "88 steps". I saw no mark on the small map for where
the pass is. Picture: `haldighati-man-singh-3.jpg`.

**H3. The umbrella button. Not sure.**
At 5:50 I clicked "Give the Jhala chief the umbrella". The button stayed, and nothing seemed to happen. The battle ended
ten seconds later, and in the hurry my click may have missed. Please try it once. Picture: `haldighati-guard-beaten.jpg`.

**H4. "Break their wings" and "Break their front". Small.**
The order uses one word and the goal box another for the same three groups. Still so. Picture: `haldighati-start.jpg`.

**Good:** the first charge is exciting, the messages tell the story well, and the ending says honestly that most historians
do not see a victory. Picture: `haldighati-end.jpg`.

## The Hydaspes

**K1. Where is the ford? Confusing.**
"Leave some elephants at the ford. Craterus crosses as soon as they are gone." No ford is shown on the land or on the small
map. I never knew if my elephants stood right. Picture: `hydaspes-start.jpg`.

**K2. No word on how long the battle is. Confusing.**
"Next crossing in …" comes again and again. That the last one is the last I learned only at 10:42, when it began. Better:
"Crossing 3 of 5".

**K3. The prince dies before you know that he is there. Confusing.**
He stands far away with a few chariots. "The prince and his chariots are nearest" came at about 1:37; at 1:56 he was dead.
Picture: `hydaspes-prince.jpg`.

**K4. Very dark for the first eight minutes. Looks wrong.**
It is a night of storm, but men and enemies are hard to see. Picture: `hydaspes-dark.jpg`.

**K5. The last attack comes straight to the Hall, and King Porus falls in 35 seconds. Confusing.**
He went from 100% to 0 while "Pull him out of the fight!" was shown for the first time at 33%. I moved too late; that part
is my fault. Picture: `hydaspes-last-attack.jpg`.

**K6. People "57/50" from the start. Small.**
In red, and you cannot train anybody until men die. Nothing explains it. Picture: `hydaspes-start.jpg`.

**K7. The Elephant Yard hides King Porus. Small.** It stands so close to the Hall that he vanishes behind it.

**Good:** "Alexander is wounded! His Companions close around him" is just the right way to say it.

## Looked like a fault, but is none

- The button "Remove the selected units" lies where the hero's or soldiers' button was a moment before. I feared that a
  double click would send them away. It does not, and a single click asks first: "Send away these 2 people for good? Press
  again."
- "All legends" does work. I had clicked twice.

## What I did not do or cannot say

- I did not beat the rival in the open match. I reached the people limit (125, later 128 with the Kila Age), but never
  filled it: the most people alive were 57.
- Haldighati was played on Easy only, and won in one try.
- I did not listen: no sound was checked. Nor did I check how fast it runs, because this computer has no graphics card.
- For part of the time several games ran side by side. A person who plays one game would have lost fewer men.
- I read the words of the page with a small helper, besides looking at the pictures. A few times, after playing, I
  looked into the files to say where a word stands.
- Only 1920×1080, only English, no phone, no saved games.
- The commits after `a387cd9` were not played.

---

# Second part: four other battles and an open match on Easy

Played on 26 December 2026 with `claude/wizardly-curie-rkbddg` at commit `630249f`, in the same way: Chromium at
1920×1080, the mouse and the keys only, no game code called. The numbers here begin with 2, so that they do not mix with
the first part. The pictures are `played/second-….jpg`.

**One thing I had to do outside the game:** Tarain (chapter 3), Khanwa (chapter 5) and Sinhagad (chapter 10) are closed
until the earlier chapters are won. I wrote "won" into the saved list of my own test browser to open them. No file of
the game was changed. Panipat was open by itself.

| Played | Level | Result |
| --- | --- | --- |
| First Tarain, Prithviraj Chauhan | Standard | Lost 4 times: 1:19 (on purpose), 1:40, 1:34, 4:03 |
| First Tarain again | Easy | Lost at 2:32 |
| Khanwa, Maharana Sanga | Standard | Lost at 1:19 (on purpose) and at 4:11 (left alone) |
| Sinhagad, Tanaji Malusare | Standard | Won at 4:47, then lost at 3:07 (on purpose) |
| Panipat: The Vanguard, Ali Quli Khan | Standard | Lost at 2:55, twice |
| Second Tarain (extra) | Standard | Lost at 6:22 (on purpose) |
| Open match, Chola against Chera | Easy | Nagar Age at about 10:30, 100 people at 17:05. Stopped at 23:50, not finished |

**Page errors: none.** I made one on purpose at the end: it was caught.

## The six that matter most

1. "Prithviraj Chauhan has fallen": still the title, and about 20 more titles in the files say the same of a legend (2.1).
2. Tarain: the king fights alone while his soldiers stand still a few steps away (2.2).
3. Tarain: whoever follows the hint "Stay here" is shot down (2.3).
4. Panipat: the battle is lost at 2:55 with 56 of 59 men alive. The goals never say how (2.4).
5. Khanwa: Ajja takes the Maharana's place in the middle of the enemy, and 15 seconds later all is over (2.5).
6. Sinhagad: there is no rope and nobody climbs (2.6).

## The faults, the worst first

**2.1. A legend "has fallen". Breaks your rule.**
I lost First Tarain five times. I expected "wounded and carried away". Each time the title is "Prithviraj Chauhan has
fallen", first on the story page and then on the ending. In the Sinhagad goals it says "Tanaji Malusare has fallen". The
whole list is below. Picture: `second-tarain-fallen.jpg`.

**2.2. First Tarain: the king dies alone. Stops play.**
On Easy I selected the whole army and sent it against Muhammad of Ghor with the attack button and one click on the small
map. I expected them to fight together. About a dozen horsemen and archers walked to the clicked place and stopped
between the houses there. The king and Govind Rai fought alone against 5 riders, half a screen away. The king went from
88% to nothing in about 20 seconds. The warning came at 28%, and he was at 4% about seven seconds later. Picture:
`second-tarain-king-alone.jpg`.
*Idea: soldiers who have arrived help when a hero is hit close by; warn at 50%.*

**2.3. First Tarain: the advice loses the battle. Stops play.**
The hint at 0:09 says "There they are! Stay here with spears and elephants". Nobody can be seen yet. If you do nothing,
the spears and the elephants run forward by themselves. If you press the button to stand, they do stand, and the
riders shoot them from further away than they can reach. By 1:24 fourteen men and both elephants were dead and the
Ghurids still had 22. My archers behind them did not shoot back. Picture: `second-tarain-line-stands.jpg`.

**2.4. Panipat: lost without a reason that you can see. Stops play.**
The goals say: beat two wings, Ali Quli Khan must live, at least 18 men. I had 56 men and he was at 100%. At 2:48 a line
said "Nobody stands before Ramya any more. He rides for the camp of the Padshah!", and at 2:55 it was over: "He is
through". On the second try the same: the warning at 2:49, the end at 2:55, although my men were fighting. Nothing says
where Ramya is, where the camp is, or that he must be stopped. Picture: `second-panipat-he-is-through.jpg`.
*Idea: a goal line "Ramya must not get past", a mark on the small map, and half a minute to answer.*

**2.5. Khanwa: no time after the Maharana is hit. Stops play.**
I rode at the guns with him, on purpose. "Maharana Sanga is carried to the rear and lives. Ajja of the Jhalas wears his
signs, and the army fights on" is just right. But Ajja stands where the Maharana stood, among the enemies. He was dead
15 seconds later and the battle was over at 1:19, with 82 of 83 soldiers left. I could do nothing.
*Idea: let Ajja begin behind the line, or protect him for the first 30 seconds.*

**2.6. Sinhagad: no rope, no climbing. Looks wrong.**
This is the scene that everybody knows. The texts tell it well ("The rope holds. Next man, up!"). On the picture nothing
hangs on the rock. A man vanishes below and stands above. Picture: `second-sinhagad-no-rope.jpg`.

**2.7. Open match: archers stand while houses burn (the same as O1). Stops play.**
At about 14:05 a raid came. One house was pulled down and two burned for over a minute. Twelve archers stood a few steps
away and did nothing until I ordered them. "Your buildings are under attack" does not say where. Picture:
`second-open-houses-burn.jpg`.

**2.8. Open match: people stand on a field that is not built, and nobody says so. Confusing.**
I put down two rice fields and sent new villagers there with the gathering point. I expected them to build. On each site
12 villagers stood idle: about 6 minutes on one, and the other was still unfinished after 13 minutes. The site shows no bar.
Only a click on it says "0% built. No worker.", with villagers standing in it. When I selected a villager and clicked
the site itself, it was built in about 25 seconds. Picture: `second-open-field-crowd.jpg`.
*Idea: whoever arrives at a building site by the gathering point builds; an empty site shows a sign.*

**2.9. Open match: villagers stop without a word (the same as O2). Confusing.**
A grove was empty at 6:37 and 16 people stood idle. Later it was up to 42. Only a small red number tells it. Picture:
`second-open-16-idle.jpg`.

**2.10. Panipat: I did not find the guns. Confusing.**
"Take his guns first", you have 1:17, and nothing shows where they are. My men came to a village with blue flags and
stood between the houses. In two tries I took 0 of 4.

**2.11. The unit cards still say "You". Breaks your rule.**
Seen: "You, the Chauhan king. Stay alive to win.", "You, king of the Chauhans, with your bow." In `js/data.js` I count
21 texts that begin with "You, …", at lines 175, 187, 188, 217, 218, 272, 278, 297, 315, 316, 400, 401, 425, 426, 432, 433,
499, 500, 560, 561 and 686. Line 656 has "You lead your people. If you fall, all is lost."

**2.12. Sinhagad: an order that nobody hears. Confusing.**
I sent 30 men with a right click on a house of the enemy near the gate. They did not move for 35 seconds and no line said
why.

**2.13. Sinhagad: a goal that is not true. Confusing.**
"Enemies in the fort: 5. They give up at 21". They did not give up, they fought until Uday Bhan was down.

**2.14. Sinhagad: two buttons, one name. Small.**
Both brothers' buttons say only "Malusare" when you hold the mouse on them. Tanaji Malusare and Suryaji Malusare have
different work to do. Picture: `second-sinhagad-two-malusare.jpg`.

**2.15. Start screen: the chapter is counted in two ways. Small.**
The list counts Shivaji Maharaj's battles from 1 to 14, the story box says "Campaign 3, chapter 10". The story text also
comes about a second after the box.

**2.16. Smaller things**
- "Chera has entered **the age of the Nagar Age**". It should say "Chera has entered the Nagar Age".
- The site of a rice field looks like the site of a house: a wooden gate and logs.
- A house placed among trees can hardly be seen. Only its bar shows.
- During the two minutes in which the new age is prepared you cannot train villagers. They wait in the line behind it.
- Food is always short and wood piles up (5,000 at the end). The market helps, but the price of wood falls from 76 to 32
  after selling 14 times.
- Sinhagad after "Again": the goals of the old battle show for a moment. A piece of wall ends free in the open.
- Khanwa: "Point at the map to set where new units gather", but in this battle no new units can be made.

## Doing the wrong things on purpose

| What I did | What happened |
| --- | --- |
| Sent 26 villagers to attack a house of the enemy | They went and fought it. The tower beside it killed about 21 of them. No warning, only "Your people are under attack" |
| Looked for carriers and carts to send into battle | In these four battles there are none that can be ordered. The carts are only scenery |
| Clicked haystack, field, well, cow, peacock, hens, flag, hay cart and the people in the villages | Nothing, and no word, in every battle. The hay carts look most like something to use |
| Clicked the camp tent at Khanwa | It can be selected and offers to pack up. I did not see what for |
| Pressed "Send away" on a hero | It asks first: "Send away this one for good? Press again." Good |
| Rode straight at the guns with the Maharana | Hit at once, see 2.5 |
| Attacked at Sinhagad before the gate was open | Tanaji Malusare was down in half a minute, and the battle was lost at 3:07 |

## Every text that says "has fallen" or "dead"

**Seen while playing**

| Where | Text | About |
| --- | --- | --- |
| First Tarain, title | "Prithviraj Chauhan has fallen" | **legend** |
| Sinhagad, goals | "Tanaji Malusare has fallen" | **legend** |
| Sinhagad, victory | "Here both brothers live. In truth Tanaji Malusare died that night." | **legend**, true history. You decide |
| Sinhagad, message and goals | "Uday Bhan has fallen, sword in hand. His men have nobody to lead them now." | the opponent |
| True parts: Sinhagad, Khanwa, Panipat, Second Tarain | how Tanaji Malusare, Maharana Sanga, Samrat Hemu and Prithviraj Chauhan died | history |

**Seen, and good:** "The army falls apart. The Maharana was carried from the field" (Khanwa) · "Tanaji Malusare is
down. His men look back at the ropes" and "Too few" (Sinhagad) · "The line is broken" (Second Tarain, when too few men
are left) · "He is through" (Panipat) · "Govind Rai is struck in the face by a lance! His driver turns the elephant away."

**Not played, only read in `js/missions/` at `630249f`.** Titles that say it of a legend:

| Text | File and line |
| --- | --- |
| "Prithviraj Chauhan has fallen" | `prithviraj.js` 126 · `prithviraj_early.js` 167, 331 · `prithviraj_last.js` 164 |
| "The Maharana has fallen" (Maharana Sanga) | `sanga.js` 103, 192, 283, 381. Line 283 also says "a dead Maharana leaves Mewar without a head" |
| "Hammir Dev Chauhan has fallen" | `hammir.js` 140, 387, 523 |
| "Pulakeshin II has fallen" | `pulakeshin.js` 111, 242 · `pulakeshin_early.js` 109 · `pulakeshin_puri.js` 100 |
| "Samrat Samudragupta has fallen" | `samudragupta.js` 119 · `samudragupta_far.js` 96, 194 |
| "Chandragupta Maurya has fallen", "The Samrat has fallen" | `chandragupta.js` 142, 261 · 373 |
| "Samrat Ashoka has fallen" | `ashoka.js` 129 |
| "King Porus has fallen" | `porus.js` 129 |
| "The Emperor has fallen" (Krishnadevaraya) | `krishnadevaraya.js` 155 |
| "Sultana Chand Bibi has fallen" | `chandbibi.js` 125 |
| "Both brothers have fallen", goals "… has fallen" | `shivaji_sinha.js` 131, 125 |
| "Bajiprabhu Deshpande has fallen" | `shivaji_rain.js` 161 |
| "Firangoji Narsala has fallen" | `shivaji_rain.js` 252 |
| "Kondaji Farzand has fallen" | `shivaji_sixty.js` 127 |
| "Both captains have fallen" (Jaimal Rathore and Patta Chundawat) | `pratap_sieges.js` 144, 152 |
| "Murarbaji Deshpande has fallen" and "… is dead" | `shivaji_storm.js` 100, 117 · 123 |
| "He does not know yet that Tanaji Malusare is dead." | `shivaji_sinha.js` 130 |

Two of these texts also speak as if the player were the person: "You won a throne and lost it" (`pulakeshin_puri.js` 100)
and "You had ruled for only a few months" (`krishnadevaraya.js` 155).

The same words about others (opponents, companions, places): `hammir.js` 140, 244, 387, 523 · `pratap.js` 112, 135, 309 ·
`akbar.js` 716 · `chandbibi.js` 222 · `durgavati.js` 160 · `porus.js` 107 · `shivaji_salher.js` 55 · `shivaji_sixty.js`
103, 119 · `bajirao.js` 241 · `ashoka.js` 128 · `krishnadevaraya.js` 153 · `main.js` 251 (a kingdom, in the open match).
I searched for "has/have fallen", "is dead", "died" and "killed". A text with quite different words can be missing here.

## Scrolling and zooming

**Do houses and walls shift against the ground? No.** At Sinhagad I took many pictures while scrolling and measured gate,
wall, house, path, grass and rock. Over 416 and 720 points of way they moved exactly alike, 0.0 points apart. While
zooming (four sizes) the wall, the gate and a house were at most about 1 point off, which the eye does not see.

**Is it smooth?** My computer has no graphics card, so everything is far slower than at home. Only compare the numbers
with each other. Time for one picture, in thousandths of a second, with nothing else running:

| | standing still, middle | scrolling, middle | zooming, middle | worst |
| --- | --- | --- | --- | --- |
| Sinhagad | 64 | 81 | 69 | 434 |
| Open match, large town, 54 people | 149 | 136 | 145 | 390 |

- **The large town is more than twice as slow, even when you touch nothing.** Scrolling makes it no worse there. The town
  itself costs the time, not the movement. With 111 people it was 144, but other games ran beside it.
- **The worst stutters are in the zoom**, above all at the first steps in and the last steps out.
- **The zoom jumps.** Each step of the wheel makes the picture about 16% larger at once, with no gliding. That feels
  rougher than the scrolling.

## The open match on Easy, step by step

Chola against Chera, on the Kaveri.

| Time | Step |
| --- | --- |
| 0:13 | First orders given |
| 0:52 | Three houses and a storehouse placed |
| 1:27 | 10 people |
| 1:34 | Storehouse built |
| about 2:40 | First rice field built |
| 4:33 | 20 people |
| 6:31 | 30 people, Barracks built |
| 7:50 | Archery Yard built |
| 8:02 | Everything paid for: the Nagar Age button can be pressed |
| about 8:20 | Nagar Age ordered (400 food, 300 wood, 100 stone, 100 gold) |
| **about 10:30** | **Nagar Age reached** |
| 11:31 | 50 people |
| 14:06 | 75 people, a raid |
| **17:05** | **100 people.** Chera enters the Nagar Age. Picture: `second-open-100-people.jpg` |
| 18:12 | 112 people, the most I had |

It can be done without knowing the game. On Easy one raid came in the first 17 minutes. What held me up was food,
and the people who stood idle.

## Mended since the first part

- The gold rock has yellow veins and can be told from stone.
- When something is missing the game says what: "Villager needs 30 food more", "Trees stand in the way", "Nobody has been
  there yet. Send somebody to look first", "One villager works each farm. Build more farms for the others."
- The stories before the battles that I played are told about the person, in the past, with the title.
- For 1670 the game says "Shivaji Maharaj", as you decided.

## What I did not do or cannot say

- **I did not win Tarain, Khanwa or Panipat, so I did not see their victory endings.** At Khanwa and Panipat I mostly
  played to lose. At Tarain I tried to win four times and could not.
- For most of the time two to four games ran side by side, and between my orders some seconds passed. A person who plays
  one game loses fewer men and is faster.
- No sound, no phone, no other screen size, only English. How it runs with a graphics card I cannot say.
- I read the words of the page with a small helper, besides looking at the pictures.

# Third part: Udayagiri, Kondavidu and Raichur, and a look at the UI

Played on 26 December 2026 with `claude/wizardly-curie-rkbddg` at commit `3a52d84`, in the same way: Chromium at
1920×1080, the mouse and the keys only, no game code called. The numbers here begin with 3. The pictures are
`played/third-….jpg`.

**One thing I had to do outside the game:** the chapters are closed until the earlier ones are won. I wrote "won" into
the saved list of my own test browser to open them. No file of the game was changed. Because of this the button
"Next chapter" also shows after a defeat in my pictures. That is my doing and not a fault.

| Played | Level | Result |
| --- | --- | --- |
| Udayagiri, "The Road Up the Rock" | Standard | Lost 3:49, lost 7:32, **won 8:05**. On purpose: lost 2:15, lost 3:32 |
| Kondavidu, "The Eastern Gate" | Standard | Lost 4:41, lost about 5:16 |
| Kondavidu | Easy | Lost 3:47, lost 9:35 (riders at the door, on purpose), **won 7:02** |
| Raichur | Standard | Lost 7:06, **won 5:02**. On purpose: lost 1:20, lost 3:14 |

**Page errors: none.** All three battles can be won, and all three are different from each other and from the rest.
Raichur is the best of them. I did not win Kondavidu on Standard.

## The six that matter most

1. "The Emperor has fallen": the title in all three battles (3.1).
2. Raichur: the "archers on the wall" stand on the ground behind it, and the marksmen stand still and do not shoot (3.2).
3. Raichur: the opposite of the advice works as well, and in half the time (3.3).
4. Kondavidu: the camp is lost with 43 soldiers alive and 2 enemies left (3.4).
5. Kondavidu: a chest waits "on the western road" while it stands in the middle of the camp (3.5).
6. Udayagiri: the enemy's grain comes from places that are nowhere shown or explained (3.6).

## The faults, the worst first

**3.1. A legend "has fallen". Breaks your rule.**
I sent the Emperor alone into the fight at Udayagiri and at Raichur. I expected "wounded and carried away". Both times
the title is "The Emperor has fallen". Kondavidu has the same title in its file. The warning before it is good:
"Emperor Krishnadevaraya is badly wounded. Out of the fight, quickly!" Pictures: `third-udayagiri-emperor-fallen.jpg`,
`third-raichur-emperor-fallen.jpg`.
*Idea: "The Emperor is wounded", and "His men carried him from the field."*

**3.2. Raichur: the archers on the wall cannot be found. Stops play.**
The panel says "Archers on the wall: 22 of 22", and the message says that the long guns reach them. I looked, and the
wall was empty. I sent the marksmen to within some 200 points of the gate. There they stood from 4:21 to 4:57 and did
not fire at the fort once. No word says why. They are too far away to see anybody, and the riders from the gate cut them
down, 10 to 2. Closer up the archers appear: they stand **on the ground in the yard, behind the wall**. They also look
like my own archers, with the same yellow and green clothes. Only the turban is blue. Pictures: `third-raichur-marksmen.jpg`,
`third-raichur-archers-in-the-yard.jpg`.
It worked when I first put the whole army in a row before the gate and then the marksmen among them.
*Idea: archers on the wall itself, in the enemy's colour, seen from the start of this part; a ring that shows how far
the long guns reach; and a line "The marksmen cannot see the wall from here. Closer!"*

**3.3. Raichur: the advice does not matter. Confusing.**
The hint says "Do not send all the men into the first shots of the guns". I played it both ways:

| | All guns taken at | Soldiers left of 75 |
| --- | --- | --- |
| With the advice: a few into each ring, then the charge | 3:26 | 47 |
| Against it: one click, the whole army and the Emperor straight in | **1:36** | 46 |

One volley makes 10 to 19 men run and kills about 3, and the others take the guns while they are empty. Picture:
`third-raichur-whole-army.jpg`. *Idea: the more men in the ring, the more the volley must hit.*

**3.4. Kondavidu: the camp is lost far too quickly. Stops play.**
On Easy I had all four chests at 3:29. A few enemies walked past my men to the tents. "They are among the tents!"
appeared, and about 18 seconds later the battle was over, with 43 soldiers of mine alive and 2 enemies left. The line
has no clock. In the file it is 20 seconds in all, and the first 6 pass before the message. Picture:
`third-kondavidu-camp-lost.jpg`.
*Idea: show the seconds ("The camp is lost in 0:20"), and give more of them.*

**3.5. Kondavidu: the chest that does not come. Stops play.**
A chest moves only with soldiers beside it. Once it stood in my own camp, by the cart, a few steps from Timmarasu, and
the panel went on saying "A chest is on the western road". I lost about 50 seconds. And there is no chest to be seen:
it is a man walking. Picture: `third-kondavidu-chest.jpg` (the man in the dotted ring).
*Idea: a real chest on a cart or an ox; inside the camp it walks to Timmarasu by itself.*

**3.6. Udayagiri: where does the grain come from? Stops play.**
The text speaks of the "northern slope", the panel of "Gully" and "Ridge". On the ground nothing carries these names,
and the carriers have no mark on the small map. North is on the right here, which only the small compass tells. In the
first battle the first grain was in the fort 28 seconds after the warning (1:13 to 1:41), before my horsemen could get
there, and at 3:49 I had lost: the food went from 73% to 100% within seconds. I won when I found the place just outside
the fort where both paths meet, and left the army there.
*Idea: two marks on the small map while carriers are on the way, and the camera button on the message.*

**3.7. Texts after a defeat that do not fit. Confusing.**

| Where | It says | What had happened |
| --- | --- | --- |
| Raichur, I only waited | "The guns had time to load again" | The guns never fired. Picture: `third-raichur-wrong-reason.jpg` |
| Raichur, lost at the wall | "Draw the fire of the guns with a few men, not with the whole army" | I had done that. My men were shot from the fort |
| Kondavidu, "The army goes home" | "no pay had come" | 2 chests had come, the second time 3 |
| Kondavidu, few left inside the fort | "Do not send the men against the wall" | They had gone in by the eastern gate |
| Udayagiri | "No stonecutters are left" | The panel still showed 5 |
| Udayagiri, too few men | "Let the wounded rest in the camp" | The battle never says that the camp heals |

**3.8. Raichur: the guns do not say how many men they want. Confusing.**
"Send a few men into one ring." I sent 5. The panel said "loaded, 5 men in", and nothing happened. They fought there for
35 seconds, until one was left. With 14 inside the guns fired, and only then could the enemy's three guns be seen at all.
"A few" should be a number: "5 men in, 12 needed". Picture: `third-raichur-guns-wait.jpg`.

**3.9. Kondavidu: the secret gate is no secret. Looks wrong.**
Timmarasu pays four chests to learn of an eastern gate. The gate and the fort can be seen on the open map from the first
second. Beside the gate the wall simply ends, and there is a wide gap with only one ruined piece in it, so a door is
hardly needed. When the gate opens, the whole gatehouse vanishes. Pictures: `third-kondavidu-gate-and-gap.jpg`,
`third-kondavidu-gate-gone.jpg`. *Idea: close the wall, keep the gate dark until the old man has spoken, and open its
two wings.*

**3.10. Raichur: an order through the closed gate is forgotten. Confusing.**
I told the whole army to go to the yard behind the gate. Nobody moved, nobody spoke, and they stood under the arrows for
30 seconds. A click on the gate itself works. *Idea: the nearest place they can reach, or "The gate is shut".*

**3.11. Kondavidu: 20 men wait beside the door, "0 of 8". Confusing.**
My swordsmen stood about two hundred points from the gate, and the ring is nearly invisible in the dark. *Idea: a brighter ring by night.*

**3.12. Small things.**
- Raichur: "**Twenty** Portuguese with long guns" and the panel says "Marksmen: **10**".
- Raichur: "loaded, **1 men** in". "Bijapur's line: 1 men". Udayagiri: "1 guards".
- Raichur: the guns that you took disappear soon after.
- Raichur: my men run after the enemy into the next ring by themselves.
- Udayagiri: 7 stonecutters are gone, and the ending says "1 units lost". Also "1 units" itself.
- Udayagiri, last second: the panel says "Beat the men at the gate", and the message says that nobody lifts a sword.

**What is really good.** Raichur: the volley, the men who run and come back, the clock of the empty guns, the charge
(`third-raichur-charge.jpg`), and "They are running into the river. Enough! Let them go." Kondavidu: the night, the noise
at the ditch, "Hooves on the stones! They have heard it", and that every mistake before the door gives the prince more guards.
Udayagiri: the stones that hit if no shields are there, the road that grows rock by rock (`third-udayagiri-rock-5.jpg`),
and "The road is wide enough for an elephant now". The true parts at the end are honest about the dead and the robbery.

## Doing the wrong things on purpose

| I did | What happened |
| --- | --- |
| Udayagiri: stonecutters without shields | Lost at 2:15. Right, and the hint had warned |
| Udayagiri: the Emperor alone on the grain path | He beat 21 guards, then lost at 3:32, see 3.1 |
| Kondavidu: the Emperor alone against the western wall | "The attack has failed again. Bring the wounded back." He is unharmed. Good |
| Kondavidu: 4 horsemen along to the door | Heard at once, the door is barred for 50 seconds. That clock stands still while anybody is near, and nobody says so |
| Kondavidu: only 9 at the ditch | 12 guards in the hall instead of 8, for this and for the horsemen before, and the fight there was lost |
| Raichur: the whole army into the guns | It works well, see 3.3 |
| Raichur: the Emperor alone into the guns | Lost at 1:20, see 3.1 |
| Raichur: only waiting | At 2:09 their whole line comes, and at 3:14 it is lost. Right, and there is a clock for it |
| Raichur: at the gate without marksmen | Lost at 7:06. Right, but the text is wrong, see 3.7 |

## Every text that says "has fallen" or "dead" in these three

| Where | Text | About |
| --- | --- | --- |
| Udayagiri, Kondavidu, Raichur, title | "The Emperor has fallen" | **legend** (Kondavidu only read, in `krishnadevaraya.json`) |
| Kondavidu, true part | Prince Virabhadra "died at Vijayanagara" | the opponent, history |
| Raichur, true part | "More than sixteen thousand of his men died" | history |

## Scrolling and zooming

**Do houses and walls shift against the ground? No.** At Raichur I scrolled in three small steps, 234 points in all.
Gate, tower, wall, path and grass moved exactly alike. I did not measure the zoom again.

**Is it smooth?** No graphics card here, so compare only the numbers with each other. Thousandths of a second for one
picture. Another battle was open but paused.

| | standing still, middle | scrolling, middle | zooming, middle | worst |
| --- | --- | --- | --- | --- |
| Raichur | 79 | 71 | 53 | 230 |
| Kondavidu | 68 | 92 | 55 | 220 |

About the same as Sinhagad in the second part. While scrolling, single pictures take up to three times as long.

## The UI: what to make better, the most useful first

The carved stone look is good and Indian, and at phone size (844×390) the screens rearrange themselves well. These are
the points where I was held up or where it looks cheap.

1. **A picture for each goal on the map.** Messages speak of the gully, the western road, the wall or the door, and I had
   to search. Every message with a place should have a button "Show me", and the small map a blinking mark with a sign
   (sack, chest, gun, door).
2. **The goal panel can be folded by accident.** One click beside the button folds it, and shields, sacks and stonecutters
   are gone. In their place stands the Emperor's health. It cost me about a minute and a half. Give it a small arrow, and let only the
   arrow fold it. Picture: `third-udayagiri-panel-folded.jpg`.
3. **The troop buttons jump.** When the last spearman is gone, the swordsmen move to his place. In the fight I pressed
   the wrong one. Keep every kind in its place and make an empty one dark.
4. **The troop buttons look alike.** Spear, sword and bow are three small brown men. Show the weapon large. Also a small
   bar for the health of each kind.
5. **Half of the bottom bar is only decoration.** The procession is beautiful, but the buttons are 60 points wide beside
   950 points of frieze. Larger buttons, and names under them, would use the place. Picture: `third-ui-bottom-bar.jpg`.
6. **The letters are small.** At 1920×1080 the goals have 14 points and the numbers on the buttons 13. Someone two metres
   from a television (Steam) cannot read that. A setting "Text: normal, large" would help.
7. **"Controls" opens at its end.** On the start screen the first line, "Look of the land", is cut off at the top, and Escape
   does not close the page. It is also a long table of words. Drawings of a mouse and of keys would be quicker. And "Look of
   the land" is a setting that nobody looks for there. Picture: `third-ui-controls.jpg`.
8. **The dark behind "Paused", "Victory" and "Defeat" is a pattern of small dots.** It looks like an old printer and
   flickers on the picture. A plain soft shade would look better. Picture: `third-ui-pause-pattern.jpg`.
9. **The start screen cuts the story off** after eight lines, although half the screen beside it is free. The four chapters
   all have the same portrait. A small picture of each battle would tell them apart. Names have two sizes, "4. Raichur" large and
   "2. The Road Up the Rock" small. Picture: `third-ui-start.jpg`.
10. **"Emperor Krishnadevaraya / All legends"** is a way back but looks like one more chapter. An arrow to the left would say it.
11. **The flags are easy to hit by mistake.** They stand close above "Easy", have no name, and I had chosen blue without
    knowing it. A line "Your colour" would do. In the battles of history one may ask if they are needed at all.
12. **Messages cover each other's time.** At the start of Raichur the first two, "Do not send all the men…" and "Trenches in
    the fields…", came within 3 seconds, and "Your people are under attack" comes all the time in between. A small list of the last
    five messages would let you read them again.
13. **Enemies and own men need a clearer difference.** At Raichur both sides wear yellow, see 3.2. A coloured ring under the feet
    of the enemy while the mouse is over him would help.
14. **At the door, at the guns and at the gate** the rings are thin dots that vanish in the grass. A broader ring in the
    colour of the goal would be seen.

Everything new in this list would have to be made in Blender like the rest.

## What I did not do or cannot say

- I did not win Kondavidu on Standard, and I did not play Hard. I did not see "The wall has held" at Raichur or "The door
  is shut again" at Kondavidu. These I only read in the files.
- I did not listen to the voice, the music or the sounds.
- The phone size I only looked at, in one battle and on the start screen. I did not play with fingers.
