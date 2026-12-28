# The open points of the three play reports

Every line of `PLAY-VILLAGES.md`, `PLAY-BIG.md` and `alpha/REPORT.md` was checked on the game of 28 December 2026, and the open lines of `docs/alpha2.md` too.

- **mended**: it was mended before this check. **mended now**: mended in this round (point 8 of `docs/next-work-9.md`).
- **still wrong**: it is so in the present game. **not wanted**: left as it is, with the reason.
- "Read" means that the rule was read in the code, not played. "Test" names the test. New rules: `tools/tests/open_points.mjs` and `open_points.cjs`.
- **not checked**: nobody looked at it in this round, so it may still be wrong.

## 1. PLAY-VILLAGES.md

| Point | State | How it was checked |
|---|---|---|
| V1 Umrani: Bahlol Khan announced, and won at once | mended | read |
| V2 "Army" chooses four men of sixty | mended | `press_again.cjs` |
| V3 Khatoli: the last riders never fight | mended | `village_points.mjs` |
| V4 Khatoli: fresh men stay in the camp | mended | `village_points.mjs` |
| V5 The Guests: the last fight is a riddle | mended | `village_points.mjs` |
| V6 "The army is ready" begins with one click | mended, it asks once more | `press_again.cjs` |
| V7 no "Next time" for Khatoli and The Guests | mended | `nexttime.mjs`, `village_points.mjs` |
| V8 The Guests: town and army far apart | mended, the first message says so | read |
| V9 Khatoli: a leg he did not lose there | mended | read |
| V10 Umrani: the village is empty ten months later | mended, the message says that only the army is here | read |
| V11 Umrani: the three waters named too late | mended | `village_points.mjs` |
| V12 Mahoba: won, then "never set out" | mended | read |
| V13 Diwani: three lords beaten in one second | mended | read |
| V14 Diwani: alarm, and nobody comes | mended | `village_points.mjs` |
| V15 Mahoba: villagers count as soldiers | mended | read |
| V16 Mahoba: the defeat does not say what was wrong | mended | `nexttime.mjs` |
| V17 The Kings of the Forest: the sacks are empty | mended | `village_points.mjs` |
| V18 "Idle" finds one villager at a time | mended | `press_again.cjs` |
| V19 the end comes earlier than the panel says | mended, the goal says "or leave nobody to fight" | read |
| Forest: bushes that look like trees and cannot be cut | not wanted here | belongs to the forests, not looked at |
| Mahoba: the way home is short and empty | not wanted | it would change the battle |
| Open match: nobody says where the enemy lives | mended | read |

## 2. PLAY-BIG.md

| Point | State | How it was checked |
|---|---|---|
| A1 an army dies and nobody says so | mended | read |
| A2 the end without a warning | mended | read |
| A3 the first attack comes too early to know | mended, a warning before it | read |
| A4 attackers hidden behind the burning house | mended, their outline is drawn | read |
| A5 soldiers look on | mended | tried: two spearmen 6 to 18 tiles away went to help each time |
| A6 "Idle" takes one man | mended, as V18 | `press_again.cjs` |
| A7 cut words at 1366x768 | mended (the row at 1280 mended now) | screenshot at 1366x768 and 1280x720, `open_points.cjs` |
| A8 ruins come and go | mended, once seen a ruin stays | read |
| A9 Space shows an empty meadow | mended | read |
| A9 grey gold in the market looks like stone | mended now, gold stays yellow | screenshot |
| A9 the mango tree gives wood | not wanted here | belongs to the trees, which were not to be touched |
| A9 coarse large portraits | not wanted here | pictures are made in another piece of work |
| A9 "Send away for good?" kept in News | mended | read |
| A10 the Vidyapitha is ready without a word | mended now: the first building of a kind says that it is ready and what it is for | `open_points.mjs` |
| A11 straight edge of the puddles | still wrong | read: the cause named in the report is still there. The ground was not to be touched |
| B1 Out of Panhala: the road is not shown | mended | read |
| B2 Out of Panhala: the riders go home at once | mended | read |
| B3 First Tarain: wrong advice about archers | mended | read |
| B4 First Tarain: blamed without an order | mended | read |
| B5 the palanquin stops and says nothing | mended | read |
| B6 lost after three seconds | mended, the escort guards from the beginning and there are eight seconds | read |
| B7 two equal palanquins | mended | read |
| B8 Tarain: where the Sultan went; Govind Rai's wound | mended | read |
| B8 Kasahrada: "Men 29, least 5" | mended | read: "Men left: 29. At least 5 must live" |
| B8 Kasahrada: no word that the campaign is won | not checked | |
| C "Next time" after every defeat | mended | `nexttime.mjs`, 69 battles |
| D1 "Next battle" too narrow | mended | read: it is as wide as the others |
| D2 the rows of figures are not explained | mended; now also no elephants or horses for a side that had none | `open_points.mjs` |
| D3 palanquins counted as villagers | mended | read |

## 3. alpha/REPORT.md

| Point | State | How it was checked |
|---|---|---|
| Hydaspes: full village, nothing to do | mended, a message says so | read |
| Hydaspes: the fords are in the dark | mended now, the fords are known from the beginning | `open_points.mjs` |
| Hydaspes: the camp fills up while one fights for it | still wrong in part | the main house can now be broken by men on foot; the men who come home still count. Not changed, because it would change the battle |
| Hydaspes: King Alexander wounded three times | mended, nothing is promised for it any more | `open_points.mjs` |
| Names under the panel, the messages, the leaders | mended now for leaders, news and hints; the whole breadth of the name counts | screenshot, `open_points.mjs` |
| Haldighati: advice about a button that never came | mended now, the advice follows what happened | `open_points.mjs` |
| Haldighati: "a short rest" that is none | mended | read |
| Haldighati: Maharana Pratap alone in the pass | mended | read |
| Haldighati: much wood, no food, no word | mended now | `open_points.mjs` |
| Open match: gold behind trees | mended | tried: 9 matches in 3 lands, no tree before the 4 nearest gold rocks |
| "Your army is beaten" with ten elephants there | mended | read |
| The last buildings are a hunt | mended, a rival who has clearly lost gives up | read |
| The advice on elephants comes one army late | not checked | |
| "Something stands in the way" | mended, it names the thing | read |
| "Home" lets go of the chosen villagers | mended now: they stay chosen, and a second click at once chooses the hall | `open_points.cjs` |
| Building buttons change places | mended now on a computer: one place and one letter in every age, land and battle. A phone keeps its order | screenshots, `open_points.mjs`, `open_points.cjs` |
| Barracks: words of the improvements cut | mended | screenshot at 1366x768, `open_points.cjs` |
| Pratapgad: "Camp" cannot be struck | mended | read |
| Pratapgad: where are the five bands? | mended, they have rings | read |
| Pratapgad: no room for a Barracks | not checked | |
| Pratapgad: the elephants "are ours!" | mended now, the words say that they rest until the battle is over | read |
| Coarse portrait on the last page | not wanted here | as A9 |
| "What happened" wider than its button | not checked | |
| Pratapgad: a panel of eleven lines | not checked | |
| First Tarain: Govind Rai is shot alone | mended, he stands inside the line | read |
| First Tarain: the punishment without a warning | mended | read |
| First Tarain: Prithviraj Chauhan alone | mended, he steps back, and the warning comes at 60% | read |
| First Tarain: the Sultan rides round the village | not checked | |
| "Select every Prithviraj Chauhan" | mended | read |
| "to choose that one alone" | mended | read: the words are gone |
| Seven elephants for the Ghurids | mended now, as D2 | `open_points.mjs` |
| Raichur: defeat out of nowhere | mended now, the panel says how many must live | `open_points.mjs` |
| Raichur: the advice was just tried | mended now | `open_points.mjs` |
| Raichur: how much help is still to come? | mended now, the panel counts it and the last is called the last | `open_points.mjs` |
| Raichur: the way to the guns is too long | not wanted | the clock is there; a sign would play the battle for the player |
| Raichur: the rear guns lie in the dark | not checked | |
| Raichur: "Came through unhurt" | mended now, "Wounded, and well again" | read |
| Raichur: "riding forward" while he rides home | mended now | read |
| Raichur: "It is going too well" | mended now, it says what to do | read |
| Raichur: tiny name on the small picture | not checked | |
| About 20 minutes of waiting | not wanted | the owner's rule; the button begins earlier |

## 4. docs/alpha2.md, what was open there

| Point | State | How it was checked |
|---|---|---|
| 5 Medium is hard; 6 Kalinga: 46 men are too few | not wanted here | balance, for the owner. Kalinga now says that the city is stronger and asks for 60 men on Medium |
| 12 buttons change places | mended now, as above; "Stop" and "Dismiss" of the villager stay too | screenshots |
| 12 "Demolish" beside the training buttons | still wrong | it asks once more; its place was not changed |
| 13 the new Royal Hall costs more than one has | mended, the people bring what is missing | read |
| Food stops at 999 | mended | `open_points.mjs`: 990 grew to 1720 |
| The reason "cannot stand here" is covered by news | mended now, it moves below the message | screenshot, `open_points.mjs` |
| The name of Samrat Ashoka under the portrait | mended now, as the other names | screenshot in another battle |
| "Gives you the leader alone" | mended | read: the words are gone |
| "Keep your army at home" beside the grain cart | not checked | |
| Listening rings are tiny; the narrow fort | not checked | |
| Large empty panel; names on the campaign map | not checked | |
| Rock as coarse blocks, seen once | not seen again | |
| One Escape too many opens "Paused" | not wanted | Escape closes one thing after the other, and only then opens the menu, as in other games |

## 5. Not finished in this round

- The lines marked "not checked" above still have to be looked at.
- `tools/tests/end_button.cjs` reports that no last page comes after "Let them go home" (Umberkhind). It did so before this round too.
- `tools/tests/mended.mjs` has two faults that were there before this round: the end of Kalinga, and Palkhed without an order. The whole of it was not compared on the new version.
