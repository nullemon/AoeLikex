# Playing the game as a newcomer

I played the game in a real browser, with mouse, keys and touch.
Branch: `claude/loi-check-play`, from `claude/festive-fermat-utoqjp`.

**In short:** the game holds together. All 69 battles start. I found no crash, no missing picture and no error in the console.
The worst fault was on a tablet: the campaign page ran off the screen, with half of Begin. It is mended.

## Faults mended

1. **Tablet, campaign page.** At 1024 x 768 the story, the flags and Begin were cut off at the right. Now all is inside. (`css/campmap.css`)
2. **Tablet, map of India.** Names lay over each other. The years are left out there; they stand on the page of each campaign.
3. **Tablet, Soldiers & Buildings.** The button Back stuck out of the frame. (`css/almanac.css`)
4. **Tablet, in a match.** The word about a button lay over the messages. It now stands at the right. (`css/leader.css`)
5. **Touch.** How to Play and some battle messages said "right click". With a finger they now say "tap". (`index.html`, `js/keys.js`, `js/ui.js`, `js/main.js`)
6. **Lesson, the task.** The task stood small under two buttons. Now it stands first and large. (`css/firststeps.css`)
7. **Lesson, the ring.** It could mark a villager hidden behind the mill. Now it marks villagers who have no work. (`js/missions/firststeps.js`)
8. **Lesson, the end.** The last page advises Easy, but Medium was chosen. Now Easy is chosen, unless the player had chosen a level before. (`js/firststeps.js`)
9. **Campaign page, 1280 x 720.** The arrow for reading on covered the words and the flags. (`css/campmap.css`)
10. **Escape in Your kingdom.** It jumped back into the running match. Now it goes back to the menu, as on all other pages. (`js/input.js`)
11. **Small words.** "Summer" and "Winter" in dates; a full stop; "They carried new stones" when nobody had died; a clearer line in Single Player.

Saved games are not touched by any of this.

Before and after, tablet:

![Campaign page on a tablet](check-play/tablet_campaign.jpg)

Before and after, lesson:

![The lesson](check-play/lesson.jpg)

Before and after, the arrow on the campaign page:

![The arrow](check-play/arrow.jpg)

## Faults still open (all small)

- When a figure's picture is not loaded yet, a brown man stands there for one to three seconds, even for a chariot. I saw it on a busy computer, with figures that came suddenly.
- On a phone the line about the Royal Hall is cut: "Attack 6 Armour 3 Ra".
- On a tablet, long names are wider than their button in Soldiers & Buildings (Mahashilakantaka, Rathamusala).
- On the small map, rings and marks cover some place names.
- One hint says "further", other texts say "farther".

## The walking figures

I looked at chariot, gun camel, pack ox, stone thrower, ox cart, other carts and riders.
All have eight directions. Sizes fit. Legs and wheels move with the ground. I saw no flicker.
Behind a house only a faint outline shows. In front they stand in front.
The stone thrower is as large as a house. That seems to be meant.

![Steps of six figures](check-play/figures.jpg)

## The first ten minutes: where a newcomer stops

- **"The army is ready"** reads like news, not like a button. A newcomer waits for something to happen.
- **Where is my army?** Many battles begin with a view of the village. The soldiers stand outside the picture.
- **Dark buttons.** A building that is not open yet is nearly black. One cannot see what it will be.
- **Three signs without words** (wheat, wood, gold) stand in the bar when nobody is chosen.

## Improvements, the most useful first

These are only ideas. Nothing of this is built.

| | Idea | Use | Effort |
|---|---|---|---|
| 1 | One line under "The army is ready": "Press when you want to fight" | high | small |
| 2 | At the start of a battle show the army for two seconds, then the village | high | medium |
| 3 | Closed buildings in grey, not black, so that the picture can be seen | medium | small |
| 4 | Larger goals and messages at 1280 x 720 (now 12.5 points) | medium | small |
| 5 | Words under the wheat, wood and gold buttons | medium | small |
| 6 | One name for the same thing: "Royal Hall" and "main house" | small | small |
| 7 | The story is told twice, on the map and on the next page. One could be shorter | small | medium |
| 8 | A neutral shadow instead of the brown man while a picture loads | small | small |

## What I tried

- All pages of the start screen; the pause menu except Full screen.
- The lesson by hand to its end, before my changes. Afterwards by hand only to the House.
- All 16 campaigns and all 69 battles, started by clicks at 1280 x 720, each watched for a few seconds at high speed. Map, goal, story and figures were there.
- Two battles for about 18 minutes of game time: The Hydaspes, and The Lake and the Seven. Both first fights were lost, and the war went on as it should.
- Saving, loading, deleting, leaving, going on, starting again.
- Building a map: painting, undo, check, keep, play.
- 1920 x 1080, 1280 x 720, tablet 1024 x 768 and phone 844 x 390, the last two with touch: main pages, one battle and its end.
- The project's own tests after my changes: the lesson played to its end at 1366 x 768 and by finger at 844 x 390, the campaign map at all sizes, campaigns, texts, saved games, next-time lines. All well. I did not run the other tests.

## What I did not check

- No battle was won by playing. I set the victory and defeat pages off by hand.
- Most battles I saw only at their beginning. I did not check if each goal can be reached.
- Sound, music and voices: I cannot hear them.
- The film at the start, and Full screen.
- A real phone or tablet. I used a browser that acts like one. Only Chromium, no Safari or Firefox.
- How smoothly it runs. This computer has no graphics card.
