# Handover: the campaign of Tipu Sultan (seven battles). State of 26 December 2026, after the stop
Texts mended on 26 December after the second review (docs/writing/tipu now holds the newest campaign, doubts, figures, pronunciation; these files are no longer in the patches). See docs/writing/tipu/RERECORD.md.
Owner's decision: the new campaigns are "Coming soon"; these battles come later. Nothing runs any more. Nothing was committed or pushed in the repo.
The older state (15:30 UTC) is in /tmp/claude-0/s/147468862314/scratchpad/handover/tipu_1530.md.

## Saved (md5 of all: /tmp/claude-0/s/147468862314/scratchpad/tipu.md5)
- /tmp/claude-0/s/147468862314/scratchpad/tipu_1_pollilur.patch, tipu_2_annagudi, tipu_3_mangalore, tipu_4_tungabhadra, tipu_5_sathyamangalam, tipu_6_arakere, tipu_7_boundhedge.patch: in this order.
  Checked at the stop: all seven go one after another onto the repo's HEAD c4c5804, and give the files of the working copy. Patch 1 also carries the kit, units, engine hooks, tests, docs.
- /tmp/claude-0/s/147468862314/scratchpad/tipu_all.patch: the same work as one patch, against 575dfbe.
- /tmp/claude-0/s/147468862314/scratchpad/tipu_village_draft.patch: a DRAFT of village openings for six battles (needs /tmp/claude-0/s/147468862314/scratchpad/village1.patch; made against f4b6320; unit key there is still `kushun`, now `kushunfoot`). NOT in the seven patches. Its places are chosen by hand; take land.base instead.
- /tmp/claude-0/s/147468862314/scratchpad/tipu_tools.tgz: the mouse player and patch builder (also in /tmp/claude-0/s/147468862314/scratchpad/tw).
- Working copy /tmp/claude-0/s/147468862314/scratchpad/tipub, branch main2, commit 82f5a5d; tag hbase = repo 575dfbe; branch villagedraft = the draft.

## Rules that hold
The battle can always be won; the true story comes afterwards. Doing nothing never wins. No text says "you/your"; nobody "is" a legend; wounded, never "fallen". Oxen are never shown at a gun.
story and truth are recorded: word for word as they are (docs/writing/tipu.json). No temple, mosque or church as a target.

## Files (in the working copy /tmp/claude-0/s/147468862314/scratchpad/tipub, private git, tag `base`)
js/missions/tipu.js (Pollilur + re-exports), tipu_<id>.js (the six others), tipu_kit.js (square, column, rockets, mercy, called…),
js/lands/<id>.js from tools/geo/places/<id>.json, docs/places/<id>.md and .jpg (the .jpg is the plan from tools/geo/land.py, not a
picture of the game), docs/writing/tipu.json, docs/writing/tipu/{campaign,figures,doubts}.md (figures.md ends with the exact
stand-in table; campaign.md has "What changed while it was built"), tools/tests/tipu.mjs + tipu_play.mjs.
Helpers in /tmp/claude-0/s/147468862314/scratchpad/tw: batch.sh, patches.sh (rebuilds and checks the whole chain, about 70 s, deletes
its own copy at the end; it archives HEAD WITHOUT assets), gamejs.py, inject.py (fills story/hint/truth/won/lost from the JSON into
the mission files; run after every change of the JSON), texts_<n>.py, look.cjs and play1.cjs (mouse sessions), shots/.

## Test commands (from tipub; one after another)
  node tools/tests/tipu.mjs <battle> <easy|standard|hard> <mode> <seeds…>      (TRACE=60 prints the state every 60 s)
  ../tw/batch.sh <battle> <level> <mode> <seeds…>                               (one line per run; use nohup + poll)
  modes: pollilur shake | charge rockets idle; annagudi wear | charge nomercy idle; mangalore siege | nohuts onecamp idle;
  tungabhadra night | rush late idle; sathyamangalam hedge | charge rockets idle; arakere retire | stand run idle;
  boundhedge river | outer flee idle.   Then: node tools/tests/campaign.mjs; node tools/tests/texts.mjs; node tools/tests/land.mjs <id>
  Mouse look: start `python3 -m http.server 10371 --bind 127.0.0.1` in tipub, then
  ../test.sh timeout 400 node tw/look.cjs <id> '<chapter title>' <prefix> 230     (pictures in tw/shots)


## Done since 15:30
- HEAD's level rules (forceOf of js/levels.js) instead of own numbers. Hard is now 1.2 times the foe; Hard was not played again with it.
- Pollilur has an end: Sir Hector Munro comes at 13:00 / 12:00 / 11:00 (Easy / Standard / Hard), warning 2:30 before. The wrong plan "charge" now loses on Easy (seeds 1 and 2).
- Annagudi "charge" loses on Standard. Tungabhadra takes 8:59 (FERRY 21, WAKE 330, DAY 750).
- Horsemen nobody has sent no longer ride into a closed square by themselves, Tipu Sultan included (tipu_kit.js, square()).
- Arakere: messengers keep to the road and pass the marked crossing (before, they passed 14 tiles away in the dark); horsemen posted there come back to it by themselves.
- Bound Hedge: no cattle in the camp; the panel says "its guns see / its guns are blind". Mangalore: thatched huts.
- Keys of the figure thread: `kushun` is now `kushunfoot`; new unit `tipuyoung` (Pollilur and Annagudi), `tipu` in the other five.
- Wide lands: O always comes from js/missions/kit.js. Three battles (Pollilur, Arakere, Bound Hedge) were won by the practice player on the unfinished wide-land code with O = 87. It will be 100 in the end.

## Results on Standard (H = by mouse on the real page with a slow hand: 1.5 s per click, a script plays; P = practice player, 1 run)
| Battle | P good plan | P doing nothing | H |
|---|---|---|---|
| Pollilur | won 6:31 | lost | won 6:34 at try 3 (one stopped by a script fault and carried on to a loss: Tipu Sultan rode in alone, since mended) |
| Annagudi | won 7:10 | lost (Easy) | won 9:08 at try 3 (try 1 lost by a script fault, try 2 stopped at the white cloth); all horsemen lost, a near thing |
| Mangalore | won 7:45 | lost (Easy, Hard) | won 7:45 at try 3; who sends the foot at the outwork first loses 18 of 24 |
| Tungabhadra | won 8:59 | lost (Easy) | NOT PLAYED; script tw/tu.js is written, never run |
| Sathyamangalam | won 7:53 (before the horsemen rule) | lost | NOT FINISHED: at 5:10 no gun taken, 4:20 left |
| Arakere | won 7:59 | lost | won 8:01 at try 4, after two mends |
| Bound Hedge | won 10:00 | lost (Easy) | NOT FINISHED: at 6:34 both river forts held |
Practice player of Easy and Hard with good plans: not run again after the changes.

## Open, in this order
1. Merge the seven patches; then /tmp/claude-0/s/147468862314/scratchpad/bigland_new.patch (another thread makes it; it did not exist at the stop). Old saves are refused then.
2. Run again on the final state: campaign, texts, land (7), levels, quiet, siege. They were all well on 26 December BEFORE the new keys, the rule for Tipu Sultan's own horse and the two Arakere mends.
3. Village openings from land.base with the village kit. Tungabhadra gets none: a night crossing unseen. Clocks grow with the way to march. Text of the village kit says "your people": mend there.
4. Finish the mouse play of Sathyamangalam, Bound Hedge, Tungabhadra.
5. Long goal panels: Annagudi (8 lines), Arakere (6 long lines).
6. Arakere: the foot loses 11 of 20 on the ridge in the first two minutes if nobody orders it.
7. A headless practice player gives orders by number and so finds men a player cannot see: always play by mouse too.

## Pictures that belong to it (none drawn by me; the battles run with stand-ins)
People: rocketman (with the rocket in flight), tipuyoung, tipu, kushunfoot, mysorehorse, sepoy, redcoat, haidarali, lally, lallyman; then baillie, braithwaite, campbell, floyd, haripant, harkara (a rider with a letter).
`cornwallis` is on the figure thread's list, but no battle shows him yet: there is no unit of that key.
Guns, without oxen: mysoregun, frenchgun, companygun, alliedgun. `powdercart` is a unit; its stand-in is a hay cart.
Things without a hook in the code yet (stand-in in brackets): rocketstore (camp tent), rainhut (thatched house), basketboat and raft, redoubt and battery (tower), boundhedge and fieldhedge (trees).
The flag `mysore` exists. The pictures must be opened and compared with docs/writing/tipu/figures.md first.

## Mouse player
In tipub: `python3 -m http.server 10371 --bind 127.0.0.1`; in tw: `node hand.cjs 10371 1280 720`; then `./bg.sh name "$(cat lib.js ar3.js)"` and `./poll.sh name`. The selection box is drawn with the right button. Stop both by pid.
