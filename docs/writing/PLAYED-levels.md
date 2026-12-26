# Played: the open match on Hard and on Easy

Played on 26 December 2026, commit `4dee542` of `claude/wizardly-curie-rkbddg`, in Chromium at 1920×1080, with mouse and
keys only. No game code was called and no saved wins were used. All matches began in the Gram Age.

How to read the results: the game stood still between my turns, so I had more time to think than a person has. Many
orders went out through small helper scripts that press the same keys and buttons again and again (train, send the idle,
build the next house). That is as steady as a quick, practised player, and steadier than most. **The Easy match was
stopped at 28:35, before anybody had won.** The work had to end early.

| Match | Level | Try | Result | Game time |
| --- | --- | --- | --- | --- |
| Ahar against Nagda, Aravalli hills | Hard | 1 | Lost | 9:48 |
| Madra against Abhisara, the Punjab | Hard | 2 | **Won** | 22:31 |
| Kuntala against Assaka, the Tungabhadra | Easy | 1, slow newcomer | **Not finished.** Stopped at 28:35 | 28:35 |

**Page errors:** none were noted.

## Verdict on Hard

**Yes, a good player can win it.** I won on the second try, and at the end it was not close: 60 soldiers and 78 villagers
against nothing. But one win is not a measurement, and the map was another one than in the lost match.

**It turns between 7:00 and 8:30.** The first big attack comes at about 7:30. Whoever then has 20 soldiers at home lives.
Whoever has one or two is finished two minutes later.

- *Try 1:* at 7:19 I had 28 people and one soldier. My food had gone into villagers and the Nagar Age. The attack was
  there at 7:32. The barracks burned at 7:49, the hall lay in ruins at 9:03, and it was over at 9:48. My own mistakes
  helped: 19 idle villagers at 4:58, and villagers sent to fight at the end.
- *Try 2:* a barracks first, then soldiers all the time beside the villagers. I had 22 when the attack came at 7:34. It cost
  two houses and most of my spearmen, but it broke.
- After about 10:30 the attacks no longer hurt. I had more people than the computer and went to attack at 14:15.

## Does the computer get anything unfair?

**I saw nothing unfair, and the part of the code that I read gives it nothing for free.**

- `js/ai.js:1` says that it pays the same costs and needs the same time to build. The training and buying code that I read
  looks at its real stores (`js/ai.js:216-228`).
- What Hard changes is how well it plays (`js/ai.js:24`, against Easy in line 22): it thinks every 0.7 seconds (Easy 2.2),
  wants 30 villagers (Easy 14), first attacks from 430 seconds (Easy 810), with waves from 20 up to 36 (Easy 4 to 12).
  Horsemen hunt villagers from 480 seconds. Late in the match it may have 160 people (Easy 60).
- It answers the kinds of soldiers that its own people have come near (`js/ai.js:140-143`, `198-204`), not all that you have.
- In the lost match it had gathered 7690 goods against my 3870, and raised 64 people against my 35. In the match that I
  won it had 16217 against my 29206. That looks like good and bad play, not like gifts.
- **Not checked:** the code for gathering speed and for the goods at the start, and how it knows where your town is when
  it sets out for the first time.

## Steps on Hard, try 1 (lost)

| Time | People | Soldiers | Stores: food, wood, stone, gold | What happened |
| --- | --- | --- | --- | --- |
| 1:21 | 10 | 1 | 20, 190, 150, 0 | Barracks begun |
| 2:42 | 15 | 1 | 30, 360, 150, 0 | |
| 3:21 | 18 | 1 | 50, 440, 150, 0 | "Your people are under attack" at 2:53. I did not see by whom |
| 4:46 | 20 | 1 | 490, 390, 120, 0 | No room: houses came too late |
| 4:58 | 19 | 0 | 560, 390, 120, 0 | 19 idle: an order of mine went wrong |
| 6:42 | 26 | 1 | 420, 360, 120, 180 | Nagar Age ordered soon after |
| 7:32 | 27 | 0–1 | 200, 140, 20, 360 | The attack: chariots, horsemen, men on foot |
| 9:03 | 15 | 1 | 290, 30, 20, 360 | Hall in ruins |
| 9:48 | 0 | 0 | | Lost. The enemy entered the Nagar Age just then |

## Steps on Hard, try 2 (won)

| Time | People | Soldiers | Stores: food, wood, stone, gold | What happened |
| --- | --- | --- | --- | --- |
| 1:35 | 12 | 1 | 50, 130, 150, 0 | Barracks stands |
| 3:12 | 21 | 2 | 60, 230, 150, 0 | |
| 4:49 | 34 | 8 | 200, 210, 120, 20 | Archery Yard stands |
| 6:08 | 45 | 13 | 150, 0, 20, 140 | Nagar Age ordered |
| 7:36 | 56 | 22 | 123, 170, 100, 235 | First attack: two houses lost, my soldiers down to 13 |
| 9:49 | 61 | 19 | 63, 271, 330, 460 | Enemy in the Nagar Age at 9:34 |
| 10:31 | 68 | 22 | 83, 391, 280, 433 | Second attack, beaten beside my Archer Tower |
| 12:16 | 71 | 20 | | Kila Age ordered |
| 14:08 | 87 | 34 | 298, 666, 270, 728 | Third attack, beaten at once |
| 14:40 | 91 | 36 | 183, 756, 320, 748 | My army at their river |
| 15:11 | 86 | 27 | 378, 1066, 370, 808 | Enemy enters the Kila Age, in the middle of the fight |
| 17:05 | 100 | 30 | 188, 1476, 560, 798 | Their hall is down |
| 19:54 | 138 | 50 | 193, 3136, 546, 622 | Their main town is gone. I search for the rest |
| 22:31 | 150 | 60 | 1753, 5366, 666, 462 | Won: 132 enemies and 36 buildings against 74 people and 2 buildings |

## Steps on Easy (slow newcomer, about one decision every 9 seconds)

| Time | People | Soldiers | Stores: food, wood, stone, gold | What happened |
| --- | --- | --- | --- | --- |
| 1:00 | 7 | 1 | 150, 260, 150, 0 | 3 idle |
| 4:12 | 19 | 3 | 210, 190, 150, 0 | |
| 8:11 | 24 | 8 | 1070, 510, 150, 0 | No new villagers for minutes: see fault 2 |
| 12:14 | 30 | 14 | 1920, 680, 120, 110 | Still no attack |
| 14:05 | about 32 | about 16 | | First attack. Beaten, one house on fire |
| 16:07 | about 38 | about 20 | | Nagar Age. The enemy came to it at 17:05 |
| 18:12 | about 46 | about 25 | | Second attack, small |
| 20:12 | 51 | 28 | 1630, 910, 40, 855 | I send everybody, with a right click |
| 21:42 | 26 | 1 | 1670, 1100, 80, 1040 | All lost in the enemy town, to towers and war elephants |
| 22:50 | 29 | 4 | | Small attack. My town lives |
| 24:40 | about 45 | about 17 | | Enemy enters the Kila Age |
| 27:43 | 70 | 40 | 295, 560, 650, 1165 | I send everybody again |
| 28:35 | 60 | 29 | 255, 440, 740, 1255 | Fighting at their edge. **Stopped here** |

## The faults, worst first

**1. After the enemy town is gone, the last houses must be searched for in the dark. Confusing.**
On Hard their main town was in ruins at about 19:40. The match went on until 22:31. I sent my army round the whole land
in three groups until two buildings showed in the far west. No message said that something was left, or where.
*Idea:* when only a few buildings are left, show them on the small map.

**2. "Home" and the key H are not the same. Confusing.**
The note on the button says "Go to the Royal Hall (H)". The key also chooses the hall (`js/main.js:107`,
`js/input.js:400`), the button only moves the view (`js/ui.js:82`). My newcomer pressed Home and then looked for the
villager button. In my Easy match food rose to 1900 while few villagers were trained. (A person would see sooner than my script did that
nothing is chosen.) *Idea:* let the button choose the hall too.

**3. On Easy a house burned for twelve minutes, in the rain. Looks wrong, and confusing.**
It caught fire in the attack at 14:05 and still burned at 26:28. It never fell. Nobody told the newcomer that villagers
can repair it. The Water Engine is there for this, but it is a small picture in the hall.
Picture: `played/lev-easy-burning-house.jpg`. *Idea:* a message once: "A house is burning. Send a villager to repair it."

**4. On Hard nothing prepares you for 7:30. Confusing.**
The hint at the start speaks of houses and a barracks, not of soldiers. The first attack is big enough to end the match.
*Idea:* on Hard one line at the beginning: "They will come early. Keep soldiers at home."

**5. On Easy the first attack comes after 14 minutes. Small.**
That is kind to a newcomer, but these are 14 quiet minutes. No hint says what to do with 1900 food. The next age waited
from 12:14 until 15:06, because my first try to order it failed for the reason in fault 2.
*Idea:* one hint when the goods for the next age are there.

**6. "Your people are under attack" does not say where or by whom. Small.**
At 2:53 on Hard I saw no enemy and could not tell what it was. The space key goes to the last alarm, but only the Controls
page says so.

## What is really good

- On Hard the computer attacks early, comes back stronger, and builds up its town while you attack. It feels like a player.
- Its army stays believable. I never saw soldiers from nowhere.
- The message about used-up food or trees, with "the Idle button finds them", helped me many times.
- The table at the end shows clearly why one has lost. Pictures: `played/lev-hard-first-loss.jpg`, `played/lev-hard-win.jpg`.
- On Easy the enemy let me live after I had lost the whole army.

## Could a slow newcomer win on Easy?

**Probably, but I have not seen it.** He does not lose: at 28 minutes the town stood and he had more soldiers than at the
first try. His first attack fails, as it did with me, because 28 men without a plan run past towers into elephants.
The second one had only begun (`played/lev-easy-second-attack.jpg`). This is a guess, not a result.

## Texts

"Ahar has fallen" and "Abhisara has fallen" stand at the end. These are kingdoms, not legends, so I count no breach.
I saw no legend named in these matches.

## What I did not do or cannot say

- The Easy match has no end.
- Hard was won once in two tries, on two different maps. I did not try a third time, nor the start in a later age, nor a
  very early attack. A Stone wall was built in the match that I won, but too late to matter.
- I did not play Standard. I did not judge sound or real speed, because the computer was busy with other work.
- I did not measure the enemy's stores or people during play. The numbers come from the table at the end.
- The code was read only in part (see "Not checked" above). The numbers for Hard come from `js/ai.js`.
