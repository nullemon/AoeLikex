# Played by hand: Peshwa Bajirao

26 December 2026, version 4dee542, level Standard. Played in Chromium at 1920×1080 with mouse and keys only. To open the later battles I marked the earlier ones as won. The game stood still while I thought, so I had more time than a real player.

This report was cut short: credits ran out. "The Ring Around the Ring" was begun but not finished.

## Results

| Battle | Result | Tries and game time |
|---|---|---|
| Palkhed | **Won on the third full start**, 6:08 | Lost 1:47; one start broken off at about 0:17 by my own mistake; one start ended by a browser crash at 1:47 (the machine was short of memory; not counted, not a game fault); then won |
| Before Delhi | **Won on try 4**, 5:13 | Lost 1:50, 5:09 and 2:20; then won. One more short run was only a test |
| Bhopal | **Won on try 5**, 4:40 | Lost 3:30, 3:17, 3:57 and 4:57. The win was **not a clean run**: I saved try 4 at 2:36 and opened that save again |
| The Ring Around the Ring | **Not finished** | Stopped at about 1:00. The gate was free and 1 of 4 roads was held |

Page errors: none seen.

## The faults, worst first

1. **Palkhed is lost in 25 seconds if nobody gives an order. (stops play)** The enemy is on the men after about 8 seconds. Without an order 23 of 27 were lost and it was over at 0:25. A newcomer is still reading the goal. *Idea:* start the Nizam further away.
2. **Before Delhi: the last ring does nothing, and the game does not say why. (confusing)** Peshwa Bajirao stood in it for about 40 seconds. The code wants at least 8 men, or 60 of every 100, near him (`js/missions/bajirao.js:326`). The goal only says to bring him to the south. Picture `played/baj-1.jpg`. *Idea:* show "Men with him: 3 of 20".
3. **Before Delhi: "Break through them or ride round them" is bad advice. (confusing)** I sent 45 men by a plain right click. They did not strike back while riding, and fewer than 8 were left after about 25 seconds. *Idea:* say that Q makes men fight on the way.
4. **Bhopal: a few seconds near the guns costs the battle. (confusing)** Men run after beaten riders into the guns by themselves. Once I left them there about 4 seconds too long, and about 15 were lost. Picture `played/baj-2.jpg`. *Idea:* men in the ring should not chase to the guns.
5. **Men stand idle beside a fight. (looks wrong)** Seen at Delhi and Bhopal. At Delhi 51 men watched while Peshwa Bajirao was cut down, after "Let Holkar and Shinde charge!" Nobody charges without an own order. Picture `played/baj-3.jpg`.
6. **Palkhed: guns catch up again without a word. (confusing)** The counter went from 2 of 4 back to 0 of 4. The code only speaks when the number rises (`bajirao.js:60`). The words "Some of his guns have stayed behind" can then stand beside "0 of 4".
7. **Palkhed: about 38 new men appear without a word** when a gun is still with the Nizam. Only the message for "no guns left" names Shinde and Holkar (`bajirao.js:65-67`). (confusing)
8. **Bhopal: "He is out in 47 steps" is not explained**, and the men left in camp are easy to forget. I forgot 15 for a whole try. (confusing)
9. **Wrong advice after a defeat. (small)** Delhi says "Stay outside the gate" though nobody had been near it. Palkhed idle says "Ride further next time, and turn later".
10. **"the road to Nowgong is held."** begins with a small letter (The Ring Around the Ring). (small)
11. The young riders "in scarlet and gold" at Delhi are blue. (looks wrong)

## What is really good

The false flight and the sign at Delhi, the lure at Palkhed, and the slow ring round the guns at Bhopal (`played/baj-4.jpg`). Each battle has its own idea. Saving and opening again worked.

## Doing the wrong things on purpose

| What | What happened |
|---|---|
| Palkhed, no order | Lost 0:25, "Too few are left" |
| Bhopal, no order | Lost 3:35, "Bhopal has food for months"; 35 men lost |
| Delhi, whole army among the guns | 51 men down to 37 in 50 seconds; I stopped it there |

## Could a slow newcomer win it? (my judgement)

- **Palkhed:** hardly on Standard. The first ten seconds decide it.
- **Before Delhi:** not on the first tries. The end is unclear.
- **Bhopal:** hardly. I needed five tries and a saved game, with time to think.
- **The Ring Around the Ring:** cannot say.

## Texts against the three rules

- No title, goal or message that I saw calls Peshwa Bajirao fallen or dead. His loss reads "The Peshwa must leave the field".
- Short form instead of the full title: "The Peshwa must leave the field", "Delhi has seen the Peshwa", "The Peshwa. If he must flee, all is lost."
- The history part of Bhopal says "The Peshwa died on 28 April 1740", and "the letters that **we** read do not".

## What I did not do or cannot say

- I did not finish The Ring Around the Ring, and did not try Easy or Hard.
- I did not send Peshwa Bajirao alone into the enemy on purpose, and did not leave Delhi without orders.
- I did not check any date, number or name against books.
- I did not judge the voice or sounds.
- Lines of code were read after playing, and only for faults 2, 6 and 7.
