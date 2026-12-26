# Played by hand: claude/build-chola (and what was played of claude/build-lachit)

Played 26 to 27 December 2026 on the laptop: a visible Chrome on the NVIDIA RTX 4060 (WebGL renderer confirmed), window 1280x720, Standard, **mouse only** (box select, right click, buttons; the game's clock was held while each picture was looked at). Each battle was played by a separate player who had never seen it and was not allowed to read the game's files: they knew only what the screen told them. Pace was enforced by the tool: at most one order every 2.5 s, 2 s of reaction after every look, fast clock (up to 20x) only while nothing needed deciding, stopping itself at every notice, attack, loss, enemy in view. Three tries at most; a win ends it.

**Stopped early at the owner's word** (the maps are being made bigger; everything is to be played again then). So: Chola 1 of 6 battles complete, 3 cut off in their second try, 2 not started; Lachit branch 3 of 6 complete, 3 cut off; Rudrama not started. No game file was changed; no package was installed.

Times are **game time** (the machine was shared with a heavy balance job, so real minutes are only a side note). Pictures named below are in `hand-shots/<session>/` on this branch.

## Results

### claude/build-chola (port 8102)
| Battle | Result | Tries (game minute it ended) | State when stopped |
|---|---|---|---|
| kandalur, Boats on the Sand | **lost all three** | 3:47, 3:51, 3:49 | complete |
| saktivarman, The Guest Who Was a King | try 1 cut off | t1: page fell back to the first screen at about 4:02 (prince at 9%, see fault C4) | try 2 at 1:26 (13 killed, 2 lost) |
| satyashraya, The River Behind Him | try 1 **lost** | t1: 4:17 "Too few are left" | try 2 at 2:06 (14 killed, 4 lost) |
| maski, Two Roads | try 1 **lost** | t1: 1:57 "Vengi is lost" | try 2 at 4:35, Vengi taken at 2:48 (55 killed, 26 lost) |
| ganges, A Jar of Water | not started | | |
| srivijaya, The War Gate | not started | | |

Chapters after the first of a campaign were opened by marking the earlier ones as won in the browser's storage, so that battles could run side by side.

### claude/build-lachit (port 8101)
| Battle | Result | Tries (game minute it ended) |
|---|---|---|
| alaboi | **won on try 2** | t1 6:44 defeat "Too few came home"; t2 8:02 victory (52 home, 38 needed) |
| colachel | **won on try 3** | t1 9:55 and t2 8:11 "The guns are lost"; t3 8:46 "The fort gives up" |
| earthwall | **lost all three** | 6:22 "The horsemen are through"; 9:12 "Too few are left"; 9:03 "The bank is broken" |
| kayamkulam | try 1 **lost**, rest cut off | t1 10:36 "Too few are left"; try 2 was at the wall test when stopped |
| itakhuli | cut off | try 1 under way (night, pots on the guns) when stopped |
| varkala | not reached | still loading when stopped |

## Faults, worst first

### Faults that cross battles (both branches)
**X1. The game's own advice leads into the next defeat.** Earthwall: defeat sheet 2 says "Keep them behind it, and let the arrows do the work"; try 3 did exactly that (no attack order at all) and lost in 35 s to a different rule, whereupon sheet 3 said "Put the archers where they attack, and the spears behind the weakest piece." Alaboi: "turn back before the second charge" was followed and the gate was still shut. Colachel: "Close the beach first, then look for the right roof" when beach and roof were already done and the real cause was the guns leaving their batteries. Kandalur: "come earlier and go to the boats first" when the men stood by the boats at 1:35. Maski: "Move the reserve sooner" when the reserve was already at Vengi (picture `chola-maski/t1_spare_at_vengi`).

**X2. Soldiers leave their place on their own and die.** Kayamkulam (guards chased a sortie to the walls, all horsemen dead in 12 s, 5:18), Colachel (foot chase every sortie to the land gate, under the fort's guns, every try), Earthwall try 3 (men "behind the bank" lost 1, 2, 9, 14 with no order), Alaboi (half the army idle while the other half was cut down 20 s away), Satyashraya ("Spears! Do not send the elephants in alone": an elephant ran ahead even under attack-move). No player found a "hold your ground" order: the four order buttons are pictures only, and the one tooltip read says "Stop what they are doing (X)", a key a mouse player does not have.

**X3. Places named in goals and notices are not marked.** "Sima gate" (the gate itself is labelled "Stockade Gate"), "the batteries", "the drill yard", "the dunes", "the stream", "the fisherman in the village", "the long roof", "home"/"the bank" (Alaboi), "the weakest piece of the bank", "Pieces to mend: 5" (where?), the watchman (Kandalur). Players found them by luck or by clicking about the small map, often too late.

**X4. Rings and zones are faint dotted lines at the edge of sight.** Kandalur's watch-fire circles, Earthwall's gap rings, Alaboi's digging rings, Kayamkulam's wall zone: each was found only after zooming out, usually after the first mistake.

**X5. Picking one kind of soldier by mouse is slow and error-prone.** The kind pictures move from the middle panel to the far-left panel once anything is selected, and order buttons take their old places, so a second click lands on an order (Kandalur, 0:18 and 1:20). Carriers and soldiers stand mixed in the same colours (Earthwall). The only reliable way: Army, then the small picture, then Army again: 2 to 3 orders, 7 s at a slow hand's pace. In 4-minute battles (Kandalur, Maski) this alone decides it.

**X6. The view opens away from the player's army.** Alaboi (Lachit alone, 63 men off screen), Colachel (inside the Dutch fort), and the opening hint is shown only at 0:00: Kandalur try 1 missed it because the battle began while the page was still loading.

**X7. The first screen hangs on "Loading" for ever if one picture fails, with no message.** With the first test server (Python's, which refused some connections under load) three battles never got past "Loading" (empty bar, no legend list, broken picture boxes) and others needed several reloads; once "The artwork could not be loaded (Failed to fetch)" appeared. The server fault was ours, but the game gives a player no sign whether to wait or reload. (The missing picture on Earthwall's Standard button was the same server fault, not the game.)

### claude/build-chola, battle by battle

**C1. Kandalur: the ships launch all at once at about 3:45 to 3:51 whatever the player does, and no deadline is shown.** All three tries: "At sea 0 of 5" at 3:47, defeat at 3:49 (try 3, shots 0072 and 0073). I think it is tied to "First light in 4:00", but nothing says so; "Ships being pushed: N" has no bar and no time. Pictures: `chola-kandalur/t1_four_at_sea`, `t3_end`.

**C2. Kandalur: the key hint comes after the moment it was needed.** "The crews sleep while it is dark. Bring your men before every beach, and strike at all three together." first showed at 1:59, together with "A watch fire is burning... Every crew on the beach is awake!": already lost. From "The men at a watch fire have seen your men. Strike them down before it burns" (1:54) to the fire burning (1:59): 5 game seconds (`chola-kandalur/t1_watchfire_burned`).

**C3. Maski: "Vengi is lost" while winning there, with time still on the clock.** Try 1, 1:57: the defenders had fallen from 49 to 19, the box still said "they come out in 2:52", the 24 spare troops were at Vengi and the fight around the town was going well (`chola-maski/t1_just_before_defeat_winning`, 1:52), and five seconds later: "Vengi is lost. One of the two roads was lost, and the other was no use without it. Move the reserve sooner." (`t1_end_defeat_sheet`). The player did not know which rule had been broken (I think the river side, left with few men, lost something, but the screen said nothing about the river before the sheet). In try 2 Vengi was taken at 2:48 (`t2_vengi_done`).

**C4. Saktivarman: the page went back to the first screen in the middle of a battle.** Try 1 at about 4:02, with the prince at 9% and riders after him (`chola-saktivarman/t1_riders_warning`, `t1_prince_rides_at_enemy` at 3:50, `t1_page_reloaded_midbattle`). No end sheet. The player's log shows no click on Menu or Main screen in the two minutes before it. The game's own update check refuses to reload while a match is on, so the cause is not found; it may have been the browser reloading the tab under memory pressure (the machine was loaded). Worth a look: a player loses the battle without a word.

**C5. Kandalur: unclear who can burn a ship, and it is slow.** One warship took a group 20 to 30 s; the archers never set one alight (try 2 they stood by the huts and were wiped out, 15 to 0 by 2:34). Tooltip: "High and dry. Set it on fire before it floats." Nothing says whether archers burn ships, or that a right click burns.

**C6. Satyashraya: the army bleeds below the line with no clear cause.** Try 1: "Your men: 38, and 31 must come home" at 4:09 (`chola-satyashraya/t1_bleeding_38_left`), "Elephants alone among the spears: 1", defeat 4:17 "Too few are left. Elephants and foot soldiers must go against the spears together." (`t1_end`). 31 lost for 22 killed. The player had used attack-move and still saw an elephant run ahead alone.

**C7. Kandalur: small things.** "First light in 3:36": defeat or waking crews? "Warships on the left, fishing boats on the right. Look closely!": the warships on all three beaches look alike; fishing boats only after scrolling. The three upper ovals on the small map are the fires, the lower the beaches: not explained. End sheet "Buildings destroyed 4" while the box said 5 ships burnt. The emperor follows the army and drifted alone into a fight (66% at 3:07).

### claude/build-lachit, battle by battle (from the battles played before the stop)

**L1. Colachel: "aim the guns there" makes a newcomer march the guns out of the batteries and lose them.** Opening hint: "Close the beach, ask the fishermen which roof covers the powder, and aim the guns there." Right click on the roof with the guns chosen: they leave the batteries and roll to the fort. Lost tries 1 and 2 (try 1 at 6:04, "0 guns are firing", defeat 9:55; try 2 at 4:53, guns at the land gate by 5:51, `lachit-colachel/t2_guns_walked_to_the_gate`). The guns aim by themselves ("The guns in the batteries are aiming at the long roof. Keep them firing."); nothing warns against the order. Also: "N guns are firing" does not say why a gun is silent (try 3, 4:16, "0 guns are firing" with all four alive and barely moved).

**L2. Earthwall: the second attack cannot be held by what the screen teaches.** After the first attack "They return in 0:54 / Pieces to mend: 5": the 30 carriers "go home" and must be found again; in try 2 all of them mended 2 of 5 pieces in time. Army sent at the enemy went out in front of the bank and died (try 2, 49 lost by 9:12, `lachit-earthwall/t2_army_out_in_front_of_bank`); army kept behind with no order lost the bank in 35 s (try 3, 8:11 to 8:48, `t3_river_bank_broken`). Which piece is "the weakest" is not shown. The opening timer leaves no margin: with all three letters and all carriers working from 0:22, the last gap closed with 12 s (try 2) and 30 s (try 3) to spare. More than 12 carriers at a gap do nothing and nothing says so; a double click took all 30 carriers across the whole map. The attacked gap changed between tries (river, then north).

**L3. Alaboi: the goal says "bring the men home", the gate is shut, and nothing says so until you are there.** 3:42, 17 s before the riders, all 63 marched to the gate; 4:02 "The gate stays shut until the king's battle has been fought." (`lachit-alaboi/t1_gate_shut_surprise`). "The king's battle", "charge", "body", "line": four names for the waves; the gate opened at about 7:50 without warning; the win came while standing still (7:53 "27 of 38" home without an order, `t2_gate_opens_27_home`), and a second way to win ("Or drive the horsemen from the plain") appeared only then. Trenches did little visible ("stuck at the trenches!" and 12 s later the riders were among the men). More diggers did not dig faster. "Again" resets the zoom.

**L4. Kayamkulam: the drill needs all 36 swordsmen, and the hint says the opposite.** "Drill the men with De Lannoy: 3 groups" = 3 x 12 = every swordsman, but "The others keep Kollam's men away from the yard and the batteries" makes a player use swordsmen as guards; by 6:53 only 6 were left and the third group was impossible. The three guns stand apart near the enemy gate and were wrecked (2:27 to 2:57) before the player knew he had them. The wall test "6 men" cost 5 of 11 archers in seconds. The open battle starts on a timer (6:46, "marches on the camp in 2:18") whether the drill is done or not; the second line destroyed the army 27 to 12 in 12 s (10:22 to 10:34). The gate's own label says "Break it to get in", which invites the attack the story says must fail.

**L5. Colachel: the Maharaja's card says "If he is wounded, the battle is lost."** He was wounded twice (96%) and nothing was lost. Wrong word, or it means "falls".

**L6. Unstamped picture.** `assets/sprites/lachit.png` is loaded without its `?v=` mark (it is missing from `window.MARK` in `index.html`): `tools/stamp.py` was not run after it was added, so players may keep an old copy.

## What went well
- The goals box is the best part of every battle: live counts, timers and bars ("next body in 0:17", "Ships in the water", "1 of 3 groups ready, this one in 1:57") told the players the state at each look.
- Notices are plain and timely, and red rings on the small map show where an attack is.
- Box select, right click, double click for a kind, Army, both clicks on the small map: all worked first time.
- Where a battle's idea was understood, it worked and felt right: holding the first attack from behind the bank (Earthwall try 3), one tight body regathered after each charge (Alaboi try 2), guns left in their batteries with the foot pulled back after each sortie (Colachel try 3), going through the dark between the watch fires (Kandalur tries 2 and 3).
- End sheets name a cause in one line and the history text after a battle is well liked.

## Notes on the method, and what may have bent the results
- Mouse only, slow hand: every order costs 2.5 s and every look 2 s of game time. In the 4-minute battles (Kandalur, Maski) this weighs heavily; a keyboard player with groups and waypoints would be faster. That is the test asked for, but it should be kept in mind when tuning.
- Each try after the first was played by the same player with what the earlier try taught (no longer a first sight).
- Two faults were ours and are fixed: the first test server refused connections under load (now a small Node static server, `serve.mjs`), and the tool once kept the clock held after "Again" (Kayamkulam tries 2 and 3 had to be restarted). Neither touched the game.
- Some pictures are 1280x630 instead of 720 (the browser window lost height during the run); the bottom of the panel is cut there.
- Real time per finished battle, for the record: Kandalur about 61 min, Alaboi 20, Colachel 82, Earthwall 60 (three tries each where played), on a machine shared with the balance job.
- Session logs, all pictures and the per-battle reports stay on the laptop in `play/driver/sessions/`.
