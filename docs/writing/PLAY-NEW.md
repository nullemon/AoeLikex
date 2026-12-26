# Playing as a newcomer: start screen, campaign map, How to Play, one open match

Version played: `06012d6` of `claude/wizardly-curie-rkbddg`. Only mouse and keyboard, at 1920x1080 and at 1366x768. No game file was changed. A sentence beginning "In the code" says that I looked there afterwards to find the reason.

**In short:** the new start screen and the map are the most beautiful part of the game. Every board opens and closes, also when pressed quickly and in a wrong order, at both sizes, and the browser reported no error. What fails a newcomer is not the look but the leading by the hand.

<!--MATCHSHORT-->

## A. Faults, worst first

### 1. How to Play does not say how to play
It is a list of 21 lines of mouse and key orders. It never says what a match is about. See part C for what is missing, and a text to use.

![How to Play at 1366x768](played/new-howto.jpg)

### 2. After leaving a battle, the page one returns to offers only "Begin"
I began Three Kings on **Easy**, opened the menu and pressed "Main screen". The game went back to the page of Three Kings on the map. There:

- the only large button is **Begin**. Nothing says that a battle is waiting. "Continue" stands only on the start screen, two steps back;
- the level stands on **Medium** again, not on Easy;
- the voice begins to read the same story again by itself.

A newcomer presses Begin, starts from nothing, and on a harder level than they chose. Wish: on this page a "Continue, 1:10 played" above a smaller "Begin again", the last level kept, and no voice on coming back.

![The page after leaving a battle that was begun on Easy](played/new-return.jpg)

### 3. A battle left in its first minute is lost without a word
I continued Three Kings, left it, then began Baz Bahadur (Rani Durgavati), played almost a minute and left. The start screen still offered only Three Kings. Baz Bahadur was gone, and nothing had said so. In the code this is wanted (`js/save.js`, `storeAuto`: a match under 60 seconds does not push out an older one). The rule is sensible, the silence is not. Wish: say it in the pause menu under "Main screen": "This battle is younger than a minute and will not be kept", or simply keep it.

With no older battle, even one of 8 seconds is kept. So the same button sometimes keeps the battle and sometimes does not.

### 4. "Main screen" and "Start again" do not say what happens to the battle
The pause menu does not say that the game saves by itself. A newcomer does not dare to press "Main screen". Wish: "Save and leave".

### 5. Eight of the 24 legends do nothing when pressed
Samrat Skandagupta, King Yashodharman, Lachit Borphukan, Rani Rudrama Devi, Emperor Rajendra Chola, Emperor Rajaraja Chola, Tipu Sultan and Maharaja Marthanda Varma are marked "Coming soon". That is honest, but a click gives no sound, no movement and no word. Wish: a short line on the parchment, for example "The story of Lachit Borphukan is still being written."

### 6. The map does not tell a newcomer where to begin
There is no heading ("Choose a legend"), no year, no order and no "good for a first battle". King Porus stands at the top left, so many will begin there. His battle opens at night in the rain with 7 villagers, 37 soldiers and two enemies to watch: hard for a first time. The Single Player list does show the age and the number of battles. Wish: a heading, the years under each name, and a small mark at one or two easy beginnings.

![The map of all campaigns](played/new-map.jpg)

### 7. Later battles are faint rings without a name
The page of Chhatrapati Shivaji Maharaj says "17 battles", but shows one number and some faint dotted rings. Pointing at a ring or pressing it does nothing. Nothing says "Win this battle to open the next." Wish: that sentence once under the number of battles.

![One open battle, the others only faint rings](played/new-page1366.jpg)

### 8. The same campaigns stand in two places
"Single Player" shows Open match and, below it, the same 16 legends as "Campaigns", in a list of four pages. A newcomer asks which one is right and what the difference is. Wish: "Single Player" only for the open match, perhaps called "Open Match"; all legends on the map.

### 9. The story is told twice before each battle
The page tells the story in text and voice. After "Begin" the same story comes again, page by page, letter by letter. In that second telling "Back" and "Previous" stand side by side, and only trying shows that "Back" leaves. After "Back" the page has no voice button any more, so the story cannot be heard again there.

### 10. Name cut off below the picture at 1366x768
In The Hydaspes "Son of King Porus" needs three lines: the first lies over the picture, the last is cut at the edge of the screen.

![Bottom right: the third line is cut off](played/new-cut.jpg)

### 11. Moving with the Tab key leaves a yellow lump on the start screen
With Tab a thin line goes round the chosen board, and a small yellow clump hangs on its edge. It looks like a broken picture (in the code: `assets/ui/focus.webp` on boards of this shape). The line also cuts through the swords and touches the next board. Not to be seen with the mouse alone.

![Tab pressed once](played/new-yellow.jpg)

### 12. Small things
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
| Leave and come back | see 2 and 3 | the same as 2 |
| Continue from the start screen | good: right battle, right second, "Welcome back" | good |
| Save in place 1, then open it with Load Game | saved; not opened | good, right second |
| Map by keyboard: Tab, Enter, Esc | good | Tab on the start screen: see 11 |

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

<!--MATCH-->
