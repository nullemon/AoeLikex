# Played by hand: Rani Durgavati

Played on 26 December 2026 with `claude/wizardly-curie-rkbddg` at commit `4dee542`, on Standard: Chromium at 1920×1080,
the mouse and the keys only, no game code called. Between my orders the game was paused, so I had more time to think than a
real player. I opened the second chapter by writing "won" into the saved list of my own test browser.

| Battle | Try | Result | Game time |
| --- | --- | --- | --- |
| Baz Bahadur | 1 | lost, "Too many are lost", **with 90 soldiers alive** (a fault, see 1) | 6:08 |
| Baz Bahadur | 2 | **won**, 128 of 147 alive | 6:06 |
| Narrai | 1 | lost, "The Rani must leave the field" | 0:48 |
| Narrai | 2 | **won**, 36 left | 3:56 |
| The Second Day | | **not played**, the work was stopped before it | |

No page errors in these two.

## The faults, the worst first

**1. Baz Bahadur: help arrives, and in the same moment the battle is lost. Stops play.**
In the third attack I had about 58 of 115 men, just more than half. Then 32 new men came to close the pass. The panel jumped
to "More than half must live: 58 of 147", and I had lost, while the army button showed 90. 90 of 147 is more than half.
Picture: `played/dur-baz-lost-with-90-men.jpg`.
I then read the code: in `js/missions/durgavati.js`, `judge`, the new men are added to `T.all` at once ("Close it behind
them!"), but `own` was counted before they came. For one moment they count as lost. In my second try the panel showed
the same for a moment: "99 of 147", then "131 of 147".
*Idea: count `own` again after the new men are put on the field.*

**2. Baz Bahadur: one button decides, and nobody speaks of it. Confusing.**
The message says "Stay hidden among the trees", but by themselves the men run down to the enemy. In try 1 the third attack
cost about 40 men in 20 seconds. In try 2 I pressed "they hold their ground" for all, and the same attack was beaten
in 14 seconds with one man lost before the help came. Picture: `played/dur-baz-hold-ground.jpg`.
Men who come later from a village do not hold: the button must be pressed again.
*Idea: name the button in the hint, or let the men in the pass hold by themselves.*

**3. Narrai: "Wait until all of them follow" kills the Rani. Stops play.**
I waited, as the panel said, near the riders. In about 15 seconds she went from 100% to 14%, with a warning at about 40%.
I won when I went back a few steps each time the number grew (12, 36). Picture: `played/dur-narrai-rani-surrounded.jpg`.
*Idea: "Step back slowly, but stay in sight", and a mark for how far she can be seen.*

**4. Baz Bahadur: "Now is the time to visit another village" when all four are visited. Confusing.**
It came after the second attack, with "Villages visited: 4 of 4" on the panel. After it there are two minutes in which
nothing happens at all (3:38 to 5:40). *Idea: another line, and a shorter wait when all villages are done.*

**5. Narrai: the hint can come too late. Small.**
In try 2 the riders followed at 0:09, and at 0:12 the message said "They do not trust the gorge. Ride towards them".

**6. Small things.** An enemy rider stood stuck behind a red tree at the mouth of Narrai and nobody fought him
(`played/dur-narrai-mouth.jpg`, left of the elephants). The first page of every ending is empty on its left half. The button
"Remove the selected units" stands beside the orders. On the Rani it does nothing, which is right, but it says nothing either.

**What is really good.** The villages: the Rani comes, and the whole village runs to the road. The men who go home if she does
not come. At Narrai the trap itself, with men out of the woods on all sides, and the chase to the mouth. The Rani's
wounds heal when she rests. The true parts say plainly what is known and what was invented.

## Doing the wrong things on purpose

| I did | What happened |
| --- | --- |
| Baz Bahadur: the Rani rides away from the pass | Warned at 1:37, men go home, lost at 1:47. Right and well told |
| Narrai: only waiting | Nothing at all happens for six minutes, then lost at 6:00, "The cannon are here". Right, but a long empty wait |

## Could a slow newcomer win it?

- **Baz Bahadur:** only if he finds the hold button or has many men left. Fault 1 can take a won battle away from him.
- **Narrai:** the trap needs quick, small steps in the first half minute. Likely two or three tries. After that it is easy.

## Texts against the rules

| Where | Text | Rule |
| --- | --- | --- |
| Baz Bahadur, story | "Ride to them, and bring them to the pass in time." | speaks to the listener |
| Narrai, story | "Use this day." | speaks to the listener |
| Several places | "the Rani", "The Rani must leave the field", "Durgavati" in the unit list | not the full title |

"Arjun Das has fallen there" (Narrai) is about another man. No text that I saw says that Rani Durgavati has fallen.

## What I did not do or cannot say

**The Second Day was not played.** I have not seen how it speaks of her death. Easy and Hard were not played.
I checked no history: dates, numbers and names are not verified here. I could not hear the voices.

## Checked afterwards in the code: Baz Bahadur lost with 90 men alive

`js/missions/durgavati.js`: line 81 counts the living men, line 85 brings the helpers and adds them to the total (`T.all++`), and line 104 works out the losses from the old count. So for one moment every helper counts as dead, and line 109 can end the battle. Counting the living again after line 85 should mend it. The same lines are still there in the newer version `f986ea8`.
