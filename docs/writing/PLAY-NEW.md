# Playing as a newcomer: start screen, campaign map, How to Play, one open match

Version played: `06012d6` of `claude/wizardly-curie-rkbddg`. Only mouse and keyboard, at 1920x1080 and at 1366x768. No game file was changed. A sentence beginning "In the code" says that I looked there afterwards to find the reason.

**In short:** the new start screen and the map are the most beautiful part of the game. Every board opens and closes, also when pressed quickly and in a wrong order, at both sizes, and the browser reported no error. What fails a newcomer is not the look but the leading by the hand.

**The open match on Easy** was won at the first try after 18:02 of game time. But the game never said how to win, villagers often stopped working without a word, and two houses were destroyed without a message (part D).

**The five to mend first:** 1. Say the goal (M1). 2. A short "Your first match" in How to Play (A1, C). 3. Tell when villagers stop and when a building is lost (M2, M3). 4. "Continue" on the page of a battle that was left (A2). 5. No battle lost in silence (A3).

## A. Faults, worst first

### A1. How to Play does not say how to play
It is a list of 21 lines of mouse and key orders. It never says what a match is about. See part C for what is missing, and a text to use.

![How to Play at 1366x768](played/new-howto.jpg)

### A2. After leaving a battle, the page one returns to offers only "Begin"
I began Three Kings on **Easy**, opened the menu and pressed "Main screen". The game went back to the page of Three Kings on the map. There:

- the only large button is **Begin**. Nothing says that a battle is waiting. "Continue" stands only on the start screen, two steps back;
- the level stands on **Medium** again, not on Easy;
- the voice begins to read the same story again by itself.

A newcomer presses Begin, starts from nothing, and on a harder level than they chose. Wish: on this page a "Continue, 1:10 played" above a smaller "Begin again", the last level kept, and no voice on coming back.

![The page after leaving a battle that was begun on Easy](played/new-return.jpg)

### A3. A battle left in its first minute is lost without a word
I continued Three Kings, left it, then began Baz Bahadur (Rani Durgavati), played almost a minute and left. The start screen still offered only Three Kings. Baz Bahadur was gone, and nothing had said so. In the code this is wanted (`js/save.js`, `storeAuto`: a match under 60 seconds does not push out an older one). The rule is sensible, the silence is not. Wish: say it in the pause menu under "Main screen": "This battle is younger than a minute and will not be kept", or simply keep it.

With no older battle, even one of 8 seconds is kept. So the same button sometimes keeps the battle and sometimes does not.

### A4. "Main screen" and "Start again" do not say what happens to the battle
The pause menu does not say that the game saves by itself. A newcomer does not dare to press "Main screen". Wish: "Save and leave".

### A5. Eight of the 24 legends do nothing when pressed
Samrat Skandagupta, King Yashodharman, Lachit Borphukan, Rani Rudrama Devi, Emperor Rajendra Chola, Emperor Rajaraja Chola, Tipu Sultan and Maharaja Marthanda Varma are marked "Coming soon". That is honest, but a click gives no sound, no movement and no word. Wish: a short line on the parchment, for example "The story of Lachit Borphukan is still being written."

### A6. The map does not tell a newcomer where to begin
There is no heading ("Choose a legend"), no year, no order and no "good for a first battle". King Porus stands at the top left, so many will begin there. His battle opens at night in the rain with 7 villagers, 37 soldiers and two enemies to watch: hard for a first time. The Single Player list does show the age and the number of battles. Wish: a heading, the years under each name, and a small mark at one or two easy beginnings.

![The map of all campaigns](played/new-map.jpg)

### A7. Later battles are faint rings without a name
The page of Chhatrapati Shivaji Maharaj says "17 battles", but shows one number and some faint dotted rings. Pointing at a ring or pressing it does nothing. Nothing says "Win this battle to open the next." Wish: that sentence once under the number of battles.

![One open battle, the others only faint rings](played/new-page1366.jpg)

### A8. The same campaigns stand in two places
"Single Player" shows Open match and, below it, the same 16 legends as "Campaigns", in a list of four pages. A newcomer asks which one is right and what the difference is. Wish: "Single Player" only for the open match, perhaps called "Open Match"; all legends on the map.

### A9. The story is told twice before each battle
The page tells the story in text and voice. After "Begin" the same story comes again, page by page, letter by letter. In that second telling "Back" and "Previous" stand side by side, and only trying shows that "Back" leaves. After "Back" the page has no voice button any more, so the story cannot be heard again there.

### A10. Name cut off below the picture at 1366x768
In The Hydaspes "Son of King Porus" needs three lines: the first lies over the picture, the last is cut at the edge of the screen.

![Bottom right: the third line is cut off](played/new-cut.jpg)

### A11. Moving with the Tab key leaves a yellow lump on the start screen
With Tab a thin line goes round the chosen board, and a small yellow clump hangs on its edge. It looks like a broken picture (in the code: `assets/ui/focus.webp` on boards of this shape). The line also cuts through the swords and touches the next board. Not to be seen with the mouse alone.

![Tab pressed once](played/new-yellow.jpg)

### A12. Small things
- **"Continue" does not always continue.** With two saved games it opens the list, and one more press is needed. Before that it goes straight into the battle.
- **1366x768:** on the battle page the words "Your colour" are gone. Only "Vermilion" stands before the flags.
- **Open match:** the three small pictures for the size of the land have no words. The four ages have no explanation, though they change the whole match.
- **Sound:** "Battle cries" is the only one that begins at "off". A newcomer takes this for a mistake. Ten sliders are many for a first visit.
- **Continue and Load Game:** for a moment the bar at the top shows 0 goods, 0 men and 0:00 before the battle appears. On a slow computer this can frighten.
- **Licences:** very small letters. It is a duty, not a wish, so that may stay.
- **"Look of the land"** stands at the end of How to Play, where nobody looks for it. It belongs in the open match or the settings.
- **Browser version only:** the browser's own Back button leaves the whole game without asking, also from the map.

## B. What was pressed, and what works

| What | 1920x1080 | 1366x768 |
|---|---|---|
| Single Player, Campaigns, How to Play, Sound, Licences: in and back, by button and by Esc | good | good |
| Seven boards in a wrong order, a tenth of a second apart | good: Sound stays open, Esc closes it | good: the same |
| Three quick clicks on Campaigns; three legends quickly one after another | good: the first legend opens, the rest is ignored | good: the same |
| All 24 legends pressed | 16 open, 8 silent | 16 open, 8 silent |
| Text on the page at the right: cut off or to scroll? | none | none |
| Easy, Medium, Hard: circle and sentence change | good | good |
| Begin a battle | good | good |
| Leave and come back | see A2 and A3 | the same as A2 |
| Continue from the start screen | good: right battle, right second, "Welcome back" | good |
| Save in place 1, then open it with Load Game | saved; not opened | good, right second |
| Map by keyboard: Tab, Enter, Esc | good | Tab on the start screen: see A11 |

Looked at with eight victories written into the browser by hand, not won in play: the numbers, the red way, the flags and the forts of Chhatrapati Shivaji Maharaj's campaign look very good, and the next battle is chosen by itself.

**Very good, please keep:** the palace window, the two shields, the map of India with one object for each legend, the movement into the province, the red circle round the level, the BEGIN plate, and "Welcome back. The game goes on where you left it."

## C. How to Play, read as a newcomer

**Not understood, or missing:**

1. The goal. How do I win? How do I lose?
2. The first five minutes. What do I do with my villagers? What is food, wood, stone and gold for?
3. Houses, and why training stops when there is no room.
4. What an age is and how to reach the next one.
5. Which soldier is good against which.
6. That the game saves by itself.
7. That left and right are other than in most games of this kind: here the **left** button held moves the land and the **right** button held draws the box. This is only listed as lines 2 and 3. It must stand on top, in one sentence.

**Too long or too early:** formations, drawing the front of a formation, guard, patrol, lie in wait, groups. These are 4 of 21 lines, among them the longest, and nobody needs them in a first match. Several keys share one line ("G T Z M: guard; patrol; lie in wait; march together or each at his speed"), so the reader must count. The list has no headings. At both sizes the end lies below the edge, and nothing shows that one can scroll.

**Wish:** two pages. The first, "Your first match", in about this form; the second, "All keys", with the headings Mouse, View, Army, Groups.

> **Goal.** Destroy all the enemy's buildings before the enemy destroys yours. Fields, walls and watchtowers do not count.
> **Left click** chooses. **Right click** gives the order: go, gather, build, attack.
> **1.** Click a villager, then right click a field, a tree or a rock. Nobody should stand idle.
> **2.** Click your Royal Hall and train more villagers. Build houses, or there is no room for them.
> **3.** Build a Barracks and train soldiers before the first attack.
> **4.** When you have enough goods, go on to the next age: better buildings, better soldiers.
> **5.** Draw a box with the right button held to choose your army, then right click the enemy.
> The game saves by itself. **Esc** pauses.

Also useful there, from the match: a left click on a tree, grove or rock shows what it is and how much is left; the mouse arrow changes over things that can be gathered or attacked; "Idle" finds villagers without work; when the groves are empty, build Rice Fields; blue marks on the small map are the enemy (the player's colour being vermilion).

## D. One open match on Easy, by a slow hand

Gram Age, middle land, 1920x1080, mouse and only the keys that How to Play names (Space, Escape), one order every 3 seconds. The game stood still during the thinking, so a real newcomer is slower.

**Victory at 18:02, first try.** The Nagar Age came at about 5:52, the Kila Age at 10:22. 54 people raised, 13 lost, 2 houses lost. Assaka lost 28 people and 28 buildings and never left the Gram Age.

### Every moment of not knowing what to do

| Game time | What I saw | What I did not know or misunderstood | How I found out | Idea |
|---|---|---|---|---|
| before the match | How to Play: a list of about 22 mouse and key lines | What is the game about? What do I do first? How do I win? Nothing about food, houses, soldiers or ages | Not at all on this page | Put five plain lines above the keys: gather, build houses, train soldiers, grow to the next age, destroy the rival's buildings |
| 0:01 | "Click a villager, then right-click a fruit grove or a tree. Build houses, then a Barracks. Your rival is Assaka." | A good first step. But it does not say that I must destroy Assaka, or how. The text for the match does not say that I am the red side either | The goal: only on the victory page. My colour: from the flags, and from the choice before Begin | End the line with: "Destroy all buildings of Assaka to win." (the exact rule: fault 1) |
| 0:16 | The first message was gone | I was still pointing at things to learn their names. I wanted to read the message again | I opened **News** later: it was not in the list | Keep the first message in News, or keep it on the screen until the first villager works |
| 0:10 | I pointed at the groves, rocks, sheep and huts | No name comes up when I point. What is food, stone or gold? | By chance, at 3:25 and later: a left click on a thing shows its name and how much is left ("Neem Tree, 100 wood left") | Show the name when the mouse rests on a thing. Say it in How to Play |
| 0:40 to 2:00 | A big yellow haystack beside the groves. I sent a villager to it. She walked | I thought: straw, so it is food. She stood idle behind it for over a minute | The red number on Idle did not go down. The Idle button showed her behind the haystack | Say "Nothing to gather here", or do not put a haystack beside the groves |
| 1:04 | I pressed Idle and at once clicked the hall | The view had jumped to the idle man. So my click hit bare ground, and I also sent him to the wrong place | I looked at the picture again | Move the view only if the man is outside the screen |
| 1:24 | I pressed Home to train villagers | Home only moves the view. The panel still showed the villager. How do I make people? | I clicked on the hall itself. The hall then says it well | Let the Home button also choose the hall, as the key H does |
| 2:00 | Idle: one person | I could not see her. One of the six villagers begins the match hidden behind a house | The Idle button, and her health bar over the roof | Start all villagers in open sight |
| 4:35 | "Your people are under attack" | Who, and by whom? It was my one scout in the north. The message was gone before I could click it | I looked in News, then chose the soldier and pressed Space | Say who: "Your spearman is under attack". Leave it longer |
| 5:00 | I pressed Army | The soldier was chosen, but the view did not move. Where is he? | Space (from How to Play) | Let a second press on Army move the view |
| 6:20 to 7:20 | Idle rises: 3, 5, 11, 7. No message | Why did they stop? A full second grove stood a few steps away. Others stood between trees with "Carrying 3 wood" | Not at all in the match. I sent them again, one after the other, by Idle and Home | Say why a man stops, and let him take the next grove by himself |
| 6:39 | I sent villagers "into the wood" by a right click between the palms. They only walked there | My click had hit the ground between the trees, or people who stood there | Later I saw it: the mouse arrow changes over a thing that can be gathered. No text tells this | Say in How to Play: "The hand means: here he will work" |
| 7:45 | The number on Army fell from 8 to 7 | Who died? (I guess the wounded scout on his way home.) | Not at all | A short line: "A spearman has fallen" |
| 9:39 | The groves were nearly empty | Where does food come from now? | The tip of the Rice Field button is very clear | Say it in the message at 14:01 too: "Build Rice Fields" |
| 12:22 | 15 order buttons for the army: Free, Together, Column, Wedge, Ring, Loose, Front and more | Which one do I need? "Wait" sounds like "stop", but it means an ambush. "Front" says nothing to me | The tips are good, but there are many. I used only Attack | Show Attack, Hold, Stop first; put the formations behind one button |
| 13:22 | The first enemy houses burned | How strong is he? Where is his hall? All around is black | I pressed Attack and clicked further along the blue marks on the small map | - |
| 14:36 | The Royal Hall of Assaka fell. **No message. The match went on** | Have I won? What is still missing? | Not told. I guessed: go to every blue mark | "The hall of Assaka is destroyed. Destroy the rest." |
| 15:31 to 16:06 | My room for people went from 65 to 56 to 47 | Why? I thought it was a fault in the count | I went home and saw ruins: two houses were gone. Only one message had come, at 15:09: "Your buildings are under attack" | "A house is lost", with the eye that shows the place |
| 17:12 | No blue mark but one, half in the dark | How many buildings are left? | I followed the marks. Luckily there were only two | Show "Buildings of Assaka left: 2" near the end |

### Faults in the match, worst first

#### M1. The goal is never told.
(confusing; the most important one) The list says "Build up and conquer", and no more. How to Play, the first message and the match itself do not say how to win. When the enemy hall falls, nothing is said, and the match goes on. The rule is only on the last page: "Every stronghold of Assaka is in ruins." First message: `js/main.js:84`. There is no message for a fallen hall: `js/main.js:223` only plays a sound.
The rule in the code: a side has lost when all its buildings are gone; fields, walls and watchtowers do not count (`js/game.js:1323` to `1332`).

Wish: say the goal in the first message, and give one line when the enemy hall falls.

![14:36: the enemy Royal Hall has just fallen, and no word appears](played/new-hall-gone.jpg)

#### M2. Villagers stop working without a word.
(confusing, costs much) At 7:00 up to 11 of 22 were idle, though groves and trees stood beside them. The only sign is the small red number on Idle. The good message "The food here is used up ... the Idle button finds them" came first at 14:01. I found this in the code: a villager who fails three times to reach his tree tries others close by, and after a few more failures simply loses his order, and nothing is said (`js/game.js:885` to `891`). That this was the reason in my match is a guess.

Wish: look further away before giving up, and then give the same message as at `js/main.js:239`.

#### M3. Houses are destroyed and nobody tells.
(confusing) Two houses fell while I was away. One general alarm came, for 5 seconds. I learned it from the number of people. `js/main.js:223`, `js/main.js:261`.

Wish: a line for each lost building of mine, kept in News.

#### M4. The first message is gone too soon, and News does not keep it.
(confusing) It stays 12 seconds. News at 4:57 had three lines, and the first two messages of the match were missing. `js/main.js:84`; News is emptied when a match is shown for the first time, `js/ui.js:249` (guess: this happens after the greeting).

Wish: keep it as the oldest line in News.

#### M5. The haystack looks like food.
(confusing) A right click on it is taken as "walk there". The villager then stands idle, half hidden. It is only decoration: `js/flora.js:100`.

Wish: a short word, "Only straw: nothing to gather".

![The villager stands behind the haystack, right of the orange groves](played/new-haystack.jpg)

#### M6. A plan of a house stays in the hand while the army is chosen.
(confusing) I had pressed House, and my click hit a spot that was not free. Then I pressed Army and Space. The army was chosen, but the panel had only "Build here" and "Cancel", and a red house hung over the battle: "Nobody has been there yet." All army orders were gone, and I had to press Escape first. This happened in the middle of the attack. `js/ui.js:357`, `js/input.js:224`.

Wish: put the plan away when somebody else is chosen.

![The army is chosen, but only "Build here" and "Cancel" are offered](played/new-house-in-hand.jpg)

#### M7. Home only moves the view, but the key H also chooses the hall.
(confusing) `js/ui.js:91` against `js/input.js:441`.

Wish: let both choose the hall.

#### M8. The wet ground ends in a straight line.
(looks wrong) At 16:46, in the rain, the puddles were cut off along one level line across the land. Below it the earth was dry. `js/puddles.js` paints the land in square pieces, one after the other (guess: the lower piece was not ready).

Wish: let a new piece come in slowly, or wait until its neighbours are ready.

![The puddles end in a straight line](played/new-puddles-cut.jpg)

#### M9. Health bars hang in the black.
(looks wrong, small) The bar of an enemy tower is seen over land that is still black, without the tower under it (13:21 and 13:43).
 
Wish: hide the bar where the top of the building is hidden.

#### M10. The last page counts the losses twice.
(small) "Units lost 13" and "People lost 13"; "Buildings destroyed 28" and "Buildings lost 28".
 
Wish: leave out the upper row, or use the same words.

#### M11. Easy may be too easy.
(small) Assaka never came with an army before I attacked (only an elephant came to my town afterwards, I think), and it stayed in the first age for 18 minutes. Its hall fell about 20 seconds after my order. This is good for a first match. But a newcomer does not learn to defend.

### Good in the match

- The first message names the right first step. My first villager was at work at 0:27.
- The tips over the buttons are clear and short, with prices and keys. "First build a Barracks and one more building that trains soldiers" told me exactly how to reach the next age.
- "Nagar Age needs 10 food more" is the best kind of message.
- Villagers who build go back to their old work by themselves.
- "Sheep: send a villager to bring food", with an eye that leads there.
- "No room for more people. Build houses."
- The town changes its look with each age. It is a real reward.
- Attack and a click on the small map work well together. The soldiers fight everything on the way by themselves.
- The last page is clear, and its table is nice to read.

## E. Not done

- The open match was played once, at 1920x1080 only. A defeat was not seen.
- No battle of a campaign was played to its end here; the 14 of last time are in PLAY-C2.md.
- Sound was not heard, only its buttons were tried.
- No finger or phone: mouse and keyboard only.

