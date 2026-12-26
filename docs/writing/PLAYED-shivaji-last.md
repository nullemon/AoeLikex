# Played: the last battles of Chhatrapati Shivaji Maharaj

Played on 26 December 2026, on Standard, on the version `4dee542`. **This job is not finished.** Ponda and Vellore were played. **The Last Ride was not played at all**, so the question whether it feels too short has no answer here.

How it was played: with mouse and keys only. The game stood still while I thought, so I had much more time than a real person. The list of won battles was filled in beforehand to open these chapters ("Next chapter" after a defeat comes from that and is not a fault).

**Important for Vellore:** I stopped the first try at 4:14 and read the code of the battle before the second try. I should have read it only after playing. So the win on try 2 is not a fair win: I already knew that the fort does not shoot at towers by night.

| Battle | Try | Result | Game time |
|---|---|---|---|
| Ponda | 1 | lost, "Too late" (`played/shl-ponda-too-late.jpg`) | 8:41 |
| Ponda | 2 | lost, "Too few" | 7:06 |
| Ponda | 3 | given up, all miners dead | 4:36 |
| Ponda | 4 | lost, "Too few" | 7:27 |
| Ponda | 5 | lost, "wounded and carried away" | 5:41 |
| Ponda | 6 | lost, "Too few" | 8:10 |
| Ponda | 7 | given up, all miners dead; used to try wrong things | about 7:55 |
| Ponda | 8 | **won** | 8:30 |
| Vellore | 1 | given up: no tower would stand, camp starving | 4:14 |
| Vellore | 2 | **won**, with knowledge from the code | about 8:35 |
| The Last Ride | - | **not played** | - |

I saw no page errors.

## Faults, worst first

1. **Vellore: a tower begun by day is shot to pieces before it stands. Stops play.** I put down four towers by day in try 1. Each was gone 2 to 5 seconds later, with 50 wood and 120 stone each. I saw no shot and no reason, only "Your buildings are under attack". By night they stand. Nothing tells this. In the code the fort fires at any building place on the hills, but only by day (`js/missions/shivaji_vellore.js`, the line with `T.theirs -= dt`). *Idea:* say it at the first loss: "They shoot at us by day. Build by night!" And give the goods back.
2. **Ponda: the axemen wall themselves in. Stops play.** When one group closes several places on the mountain road, it stands between two barriers. It cannot go home or on. All 14 were shot there. Picture: `played/shl-ponda-shut-in.jpg`. *Idea:* let our own men pass the barriers.
3. **Ponda: when the last miner is dead the battle is lost, but nobody says so. Stops play.** Nobody else can dig the ditch full. In try 1 I played on for three minutes for nothing. It is the same when the axemen are dead: no more wood. *Idea:* let mavalas dig, or end the battle with a clear message.
4. **Ponda: Chhatrapati Shivaji Maharaj runs to the wall by himself. Stops play.** He follows enemies without an order and stands in the arrows. Try 5 was lost by that. *Idea:* he should fight only what comes to him.
5. **Vellore: hunger comes before anything can be learned. Confusing.** The 220 grain are gone in about a minute and a half. 12 of the 18 villagers stand idle at the start, and nothing says that they must make rice fields at once. *Idea:* a first goal, "Make four more fields", and more grain at the start.
6. **Ponda: the miners die in seconds at the first sortie. Confusing.** 8 became 3. Nothing says that they must be guarded first. *Idea:* a warning before the gate opens.
7. **Ponda: the mountain road is told too late. Confusing.** The three places appear on the small map only at 1:45, but the work can and should start at once. The prices (barrier 30, bank 30, ditch 40 wood) are never told; the wood just vanishes. *Idea:* show places and prices from the start.
8. **Ponda: beating the sorties seems to change nothing. Confusing.** The fort always had 23 to 26 men at the climb, though 14 or more had been killed before. I did not check this in the code.
9. **Vellore: the men in the fort come back to life. Looks wrong.** When grain gets in, "Men in Vellore" jumps up, once from 1,330 to 1,600. *Idea:* call the bar "Strength of Vellore".
10. **Ponda: impossible clocks. Looks wrong.** "Bahlol Khan here in -1:-1" and "They cut through in -1:-1".
11. **Ponda: wrong messages. Confusing.** "They want to burn the ladders" when there are no ladders; those men then stand idle. "Send the axes to the mountain road" when two of three places are closed. "No wood for ladders! We put too much on the road." after five ladders were bought.
12. **Ponda: "Ladders forward!" comes late and unexplained. Confusing.** It shows only 15 to 20 seconds after men stand at the ditch. Only mavalas and archers climb. *Idea:* show it grey, with what is missing.
13. **Vellore: a second field given with Shift was left unbuilt. Small.** Villagers stood idle beside it.
14. **Vellore: cannon need about a minute and a half to two minutes from one hill to the other. Small.** Nothing tells that two guns should go to each hill at the start.

## What is good

- Ponda: the choice between wood for the road and wood for ladders is a real one, and the fort laying down its arms is a good end.
- Vellore: once the first guns fire, the plan is clear and the last minutes feel like a siege. The request for terms and the button work well (`played/shl-vellore-terms.jpg`, `played/shl-vellore-taken.jpg`).
- The story drawings, and the endings I saw at Ponda. They fit what happened, but give no advice.

## Wrong things on purpose (Ponda only)

| What I did | What happened |
|---|---|
| Army at the closed gate, 5:28 to 7:55 | Cannot break it; men stand there with small losses |
| Army at the wall before the ditch is full | 28 men became 2 |
| The hero close to the wall | "Chhatrapati Shivaji Maharaj is wounded and carried away" |

## Could a slow newcomer win?

- **Ponda on Standard: hardly.** I needed eight tries, with all the time I wanted to think.
- **Vellore on Standard: I think not without help**, because of faults 1 and 5. With one hint about the night it looks fair: in try 2 the camp had more than 500 grain at the end. This is a judgement, not a test.
- I did not play Easy, so I cannot say if it helps.

## Texts

- "Chhatrapati Shivaji Maharaj is wounded and carried away": good, follows the rule.
- Vellore, story: "the king rode on". Vellore, message: "The king has gone south." No full title (`js/missions/shivaji_vellore.js`, lines 24 and 44).
- Ponda, story: several times only "the Maharaj".
- Ponda, truth part: "Nearly everyone in the fort was killed". This is about the soldiers, not a legend.

## What I did not do or cannot say

- **The Last Ride: nothing played**, no judgement on its length, texts or faults.
- Easy was not played on any battle.
- Vellore: no wrong things on purpose, and I did not page through its ending on the screen.
- I did not look up the Ponda faults in the code. The reasons there are only what I saw.
- No date, number, name or place was checked against books.
- Sound was not judged.
