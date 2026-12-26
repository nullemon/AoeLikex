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
