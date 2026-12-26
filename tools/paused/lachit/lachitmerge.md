# CLOSED FOR NOW: six battles of Lachit Borphukan and Maharaja Marthanda Varma (state of 26 December, second agent)

The owner decided: the new campaigns become "Coming soon"; all strength goes into the game as it is. Nothing of this is in /home/user/AoeLikex and nothing was committed.
Everything below the line "OLDER NOTES" is from earlier commits; where it differs, this part counts. S = /tmp/claude-0/s/147468862314/scratchpad.

## The merge as saved
- `S/lachit.patch`: 46 text files, 622432 bytes, **md5 41d18e513b9f87b2aa3d1bd37d9a2a3c**.
- Base: shared HEAD **3415fb8** (3415fb859a356e58726733251f092252963f791a; it holds the interface e3862c6). Applied there with `git apply --cached --check` and `--index --check`: OK. Merge base with the builder's branch: 4dee542.
- In it: claude/build-lachit up to **870b981**, and on top of that only **8dbdd0b** (hero cards "badly wounded ... carried away"). Pictures and scripts of claude/figures-2 up to **5eb7711** (not b57dec9 and later: Tipu Sultan's scripts).
- NOT in it: **ae9cba9** (Itakhuli: a defeat names its cause) and **9534a7d** (Wall of Earth after first-time players): pushed, not yet won by mouse.
- `S/lachit-files/`: 180 new binaries in their repo paths, files.txt, mani.txt (113 keys), mani_entries.json; `spoken/`: varkala_truth spoken anew. `S/lachit-story/`: 78 webp = 39 ink drawings.
- `S/lachit.md5`: md5 of all these files (`cd S && md5sum -c lachit.md5`).
- My own changes on top of the builder's are in `S/lm/mine.py` and `S/lm/drawings.py`, never in the builder's branch.
- To make it again on a newer base: `S/lm/rebuild.sh` (B, ONLY and F near its top say which commits), then `S/lm/voices.sh` (lays recordings and drawings into the clone S/lachitmerge, for looking and testing only).

## To release it (in the shared tree)
1. `git apply --index --check S/lachit.patch && git apply --index S/lachit.patch`
2. `cp -rn S/lachit-files/assets S/lachit-files/docs .`
3. `python3 S/lachit_mani_put.py --check`, then without --check; `python3 S/mani.py $(cat S/lachit-files/mani.txt)`; `git add $(cat S/lachit-files/files.txt)`
4. `python3 S/lachit_voice_in.py`, then `python3 S/lachit_story_in.py` (from the root of the repository; never S/story_lachit_in.py or S/story_marthanda_in.py: old "You are" words)
5. Add the 12 recordings (assets/voice/stories/<id>_story.mp3, _truth.mp3), assets/story/voice/<id>_*.json, stories.json, the new files in assets/story and index.json. The other 11 recordings lie only in the shared working tree, not in S.
6. `python3 tools/manifest_check.py; node tools/tests/{texts,drawings,campaign}.mjs`; `python3 tools/stamp.py`; start all six in a browser; commit.
For "Coming soon" none of this is needed.

## Checked, and on which state
- On the saved patch: texts (1360 compared, 0 faults), drawings (24 legends, 662 drawings), people: exit 0. levels: exit 0 on the state just before (the difference is the new base and three lines of hero cards).
- On earlier states of the patch only: campaign, quiet, walls, siege, land for the six, manifest check: all well.
- Good plan on Standard: Alaboi 6 of 6 (e548d55); Wall of Earth 6 of 6 (7b467d1); Itakhuli 6 of 6 (66acbc7); Varkala 6 of 6, Colachel 6 of 6 (before 870b981). On 870b981: Kayamkulam 1 of 1, Colachel 1 of 1, no more: the runs were stopped. Kayamkulam before 870b981 lost 1 of 8 with strength 0.95, and won 8 of 8 with 0.88; the builder has since eased it another way (two drilled groups, weaker second line), so 0.88 was taken out again and 0.95 stands. Eight games on this are still owed.
- Doing nothing lost in every game run: all three levels, 2 seeds each, for Itakhuli, Wall of Earth, Varkala, Colachel; Kayamkulam all levels but hard seed 2; Alaboi easy 2, standard 1 (e548d55), hard not run. Not repeated on 870b981.
- Browser, 1920x1080: all six started without page errors on earlier states. The final browser round (S/lm/final.cjs) was stopped before it wrote anything.

## Changed at the end and NOT yet seen in the game
- Colachel: the rice store in the Dutch fort had the picture of the last age, which looks like a shrine, and it burns; now the plain store of the coast (style 2).
- js/render.js: spears and bales that lie about as scenery showed raw magenta cloth (Kayamkulam, Itakhuli, Colachel); now dyed turmeric.
- Wall of Earth: the bank is the earth rampart (style 10) in place of the bamboo fence (8), which fell apart into humps on a slanting line. Style 10 was looked at at the start, not broken or being built.
- The newest figures in the game: De Lannoy, Achyuta Variyar, the Raja of Kayamkulam, archer of the wall, guard with flintlock, sailor, fisherman, Maravar, Carnatic horseman, gun of Travancore; the walking pace of the guns and the powder cart (js/sprites.js PACE: ground of one round / 0.76 packing size).
- The later messages at Colachel (church, aim): the first ones after the fisherman's news were seen 7 seconds apart, the picture run ended before the rest.

## Open points
1. Take ae9cba9 and 9534a7d when they are won by mouse; mine.py edits lines of lachit_earthwall.js and stops with NOT FOUND if one has changed.
2. Stand-in figures left: `mughalhorse` (ghuridlancer; Wall of Earth, Alaboi), `mughalbow` (ghuridarcher; Alaboi). No portraits (busts) for: lachit, baghhazarika, firuzkhan, ramsingh, madanavati, mirnawab, marthanda, ramayyan, hackert, delannoy, achyutavariyar, kayamraja.
3. `achyuta` was twice in js/data.js of the builder's branch; the patch has `achyutavariyar` for the captain of Kollam. The branch itself is not mended.
4. dutchsailor and fisherman have no fall: both are set `fled` and are not struck.
5. Recordings: none is owed on this state (S/lachit-voice.json). varkala_truth was reworded ("The battle for the fort in this game is invented."; the number forty-two taken out, no citable source) and spoken anew, 52.21 s, words, loudness and ends checked. After ae9cba9 and 9534a7d run S/lm/voice_cmp.py again.
6. itakhuli_truth_1 still fits. The Sukreswar temple is not drawn.
7. Wide country (another agent): O in js/missions/kit.js becomes 100; the practice players now take O from kit.js. bigland_4.patch and lachit.patch both add to the end of docs/places/*.md: keep both parts.
8. A village opening fits the Wall of Earth best, also Varkala and Kayamkulam; partly Colachel; not Itakhuli or Alaboi.
9. Saraighat is not built; its truth still says bare "Ram Singh" and "The Borphukan".

---
# OLDER NOTES (first agent, up to f963b26)

# Handover: release of six battles from claude/build-lachit (Lachit Borphukan, Maharaja Marthanda Varma)

## Task (from the main session)
Prepare the release of itakhuli, earthwall, alaboi (Lachit Borphukan) and varkala, colachel, kayamkulam (Maharaja Marthanda Varma) from the builder's
branch claude/build-lachit into the shared branch claude/wizardly-curie-rkbddg. Saraighat is NOT built and stays out of the menu.
Hard rules: never commit, push, stage or change anything in /home/user/AoeLikex; never a bare git fetch/pull; own clone only; disk short
(keep above 5 GB); one test at a time through S/test.sh or S/short.sh; own server port above 10700; stop only own processes.
Owner's rules that govern it: no temple, mosque or church as a target; no oxen or cows near anything struck; no legend told as fallen or dead;
full titles (Lachit Borphukan, Raja Ram Singh, Maharaja Marthanda Varma); nobody "is" a legend (no "you" to the listener in story/truth);
no cross-like shapes drawn large; every legend an own figure; nothing with a model name in commits. S = /tmp/claude-0/s/147468862314/scratchpad.

## Which commit, and conflicts
Merged up to **f963b26** of claude/build-lachit (fetched by name from GitHub into my own repo). Merge base with the shared branch is 4dee542.
The merge was made without a checkout: `git merge-tree --write-tree 7863c79 f963b26` -> tree 76f5720. **No conflict of any kind**: the branch touches
none of the files the shared branch changed after 4dee542. The shared staged work (tall grass in js/game.js, js/render.js, js/save.js, and all later
staging) lies in other hunks; the patch applied on top of it with `git apply --cached --check` and `--index --check` every time, last at shared HEAD
f4b6320 (15:35 UTC). Nothing had to be mended by hand for the apply. The shared HEAD moved 7863c79 -> 96f1655 -> ba02916 -> f4b6320 while I worked.

## Delivered
- `S/lachit.patch` (43 text files, 534 KB): f963b26 against shared HEAD+index, WITHOUT index.html, assets/story/index.json, assets/sprites/manifest.json
  and binaries. No history, no model name (one line in docs/figures/NOTES.md named a branch `claude/figures-1`: reworded to "its own branch").
- `S/lachit-files/`: 117 new binary files in their repo paths (86 sprites + 2 flags + 28 docs/figures ... see files.txt), `files.txt`,
  `mani.txt` (84 keys group/key for `python3 S/mani.py $(cat S/lachit-files/mani.txt)`), `mani_entries.json` (the entries themselves).
  All 84 keys are NEW; none exists in the shared index or working manifest; no file of files.txt exists in the shared working tree.
- `S/lachit_mani_put.py [--check]`: run in /home/user/AoeLikex AFTER copying the pictures; writes the 84 entries into the WORKING manifest
  (mani.py takes entries from the working manifest, where they are not yet). Holds the flock of tools/blender/core.py, keeps the file's layout,
  refuses on any clash. NOT run by me (I may not change the shared tree).
- `S/lachit-held/`: buildings/monastery_sumatra (sprite, docs picture, entry) HELD BACK: a courtyard with a stupa-like mound, a religious building;
  not used by the six. claude/figures-2 at 7546ba8 has a remade one ("a plain paved court with a tank and a palm").
- `S/lachit_spoken.json`: final texts of the six chapters in the form of tipu_spoken.json.

## My own changes inside the patch (beyond f963b26)
1. js/missions/marthanda_kayamkulam.js `ending()`: with all three groups drilled the lost text is now "The men were drilled, and still the day was
   lost. Lose fewer under the walls of Kollam, and keep the three groups together in the open field." (also added to docs/writing/marthanda.json messages).
2. js/missions/marthanda_colachel.js: `say` wrapped to remember when something was last said (g.task.spoke); the church message waits 9.5 s after
   the fisherman's and for 5 quiet seconds (latest 19 s), the aim message the same after the church one. Not yet looked at in a browser.
3. Same file: six `gabions` sights before the two batteries (east 69.6,51.4 / 70.7,52.2 / 71.8,53.0; south 67.9,73.5 / 69.0,73.0 / 70.1,72.5), ground
   checked free. NOT yet seen in a browser picture.
4. js/missions/lachit_earthwall.js `keep`: strip without cattle at the bank widened from 4 to 9 tiles. Before, a cow stood at 86.5,41.5 where the
   attackers are struck (13 hits within 3 tiles, living cow 0.8 tiles from a struck man); after: nearest 8.1 tiles. Good plan still wins 3 of 3 (Standard).
5. docs/figures/NOTES.md: branch name removed (see above).

## Tests run on the tree HEAD+shared index (as of ba02916)+patch+files (S/lm/tests.log)
texts 1325 compared 0 faults (all lines of the six found in the code); campaign ok; quiet ok; siege ok; walls ok; people ok;
land.mjs for the six ok; manifest_check "every sheet is in git (1085)"; legend.mjs Standard good plan: earthwall 3/3, colachel 2/2, kayamkulam 2/2.
tools/tests/tallgrass.mjs was no longer in the shared index when it ran (MODULE_NOT_FOUND): not mine, not requested.
**NOT DONE: the browser starts at 1920x1080** (item 5 of the task). Was queued when the handover came. Command, one job, one browser at a time:
`S/test.sh timeout 560 S/lm/browse.sh S/lm/browse1.log itakhuli earthwall alaboi` then the same with `browse2.log varkala colachel kayamkulam`
(needs my server: `cd S/lachitmerge && python3 -m http.server 10763 --bind 127.0.0.1`; pictures go to S/lm/shots). Expect MISSING lines for voice
and for assets/start/* (untracked in the shared tree, not in my clone); anything else is a finding. Then for the gabions:
`PORT=10763 SHOTS=S/lm/shots LOOK=71,52 ZOOM=1 node tools/tests/legend_screens.cjs colachel f ring 60` (LOOK=69,74 for the south battery).

## Rule check (item 3): findings
- Church of Colachel: building `fisherchurch`, passive, raised with calm() (fled): game.js damage() returns for fled, cmdAttack turns into a walk; no
  hurt/fall pictures exist for it. Picture looked at: no cross. No temple, mosque or shrine is placed in any of the six (Varkala: a grove on the
  temple ground, nobody walks there). Flag of Kayamkulam plain; stockade, ditch, gate: no cross shapes.
- Cattle: static check S/lm/cattle.mjs and living-animal check S/lm/quiet6.mjs (ROOT=S/lachitmerge node ... <id> standard <mode> 1). Nearest struck
  thing to a cow/ox/buffalo in the good plan: itakhuli 8.5, earthwall 8.1 (after mend), alaboi 9.2, varkala 9.0, colachel 5.7, kayamkulam 9.9 tiles.
  Carts set by hand have no ox beside them except Varkala's at Edava village (51.1,84.6; nothing struck within 9 tiles). One seed, one plan only.
- Texts: no bare Ram Singh / Marthanda Varma / Lachit / Shivaji; no "you are"; no legend dead or fallen. "Keep Lachit Borphukan alive" (goal,
  itakhuli and alaboi) is the game-wide wording. Alaboi story has "you" inside the king's quoted message to Lachit Borphukan (not to the listener).
  Varkala truth: "The battle for the fort is ours." can be heard as "we won": the writer should reword ("... is invented for the game").
  Unbuilt saraighat truth in lachit.json still has bare "In April Ram Singh left." and "The Borphukan died a year later."
- **Maharaja Marthanda Varma has no figure of his own** (art: guardsman; face 'unit:marthanda' has no sheet). Own sheets exist only for lachit,
  baghhazarika, ramsingh, firuzkhan, potbearer, basketman, beldar, stockadegun, powderload (achyuta was there before). Stand-ins: marthanda,
  ramayyan, delannoy, hackert, kayamraja, madanavati, mirnawab, nair, nairarcher, maravar, dutch*, fisherman and the guns.
  figures-2 at 7546ba8 adds madanavati, mirnawab, fortgun, a remade powderhouse: not part of f963b26, not taken.

## Spoken texts (item 4): 11 of 12 must be recorded
Recordings of all 12 lie in the shared working tree (assets/voice/stories/*.mp3 modified, assets/story/voice/*.json untracked), but they are of OLD
texts: all six stories are still the "You are ..." versions. Compared with tools/voice/tell.py `sentences()`: only **colachel_truth** is up to date.
To record: all six `_story` (every or nearly every sentence), itakhuli_truth (5 of 12 sentences), earthwall_truth (2 of 9), alaboi_truth (4 of 11),
varkala_truth (3 of 9), kayamkulam_truth (4 of 9). Lists: S/lm/spoken_report.json. tell.py reads the texts from js/missions once the patch is in.
## Ink drawings
None of the six has a drawing in the shared working tree (assets/story) or an entry in assets/story/index.json. S/story holds png drawings for every
planned paragraph (itakhuli 3+3, earthwall 3+3, alaboi 3+4, varkala 4+3, colachel 3+4, kayamkulam 3+3). docs/writing/drawings.json: texts of colachel
and kayamkulam equal the final ones; the others differ in wording. Drawing in doubt: itakhuli_truth_1 (Firuz Khan gives up his sword: the text now
gives two accounts). New sentences without a place: itakhuli truth, Sukreswar temple (must not be drawn); varkala truth "The battle for the fort is
ours"; alaboi_truth_1 now opens with the broken first lines. The rest still fit (titles and tense only). drawings.json still says "Ram Singh"
without "Raja" in texts and "legend": "Marthanda Varma": not in my patch.

## Left for the interface agent (ui.js, input.js), not touched
Army button and box take the hero, De Lannoy and the powder cart along; a click above a tall building picks the building; selected basket
carriers of earthwall show villagers' build buttons; kit.js hero() "... is badly wounded. Out of the fight, quickly!"; other legends' cards
"If he falls..."; voice files 404 for all six until recorded; trench at Colachel is still a ring on grass (only the batteries got gabions).

## To release (main session, in /home/user/AoeLikex, in this order)
1. `git apply --index --check S/lachit.patch` then `git apply --index S/lachit.patch`
2. `cp -rn S/lachit-files/assets S/lachit-files/docs .`
3. `python3 S/lachit_mani_put.py --check` then without --check
4. `python3 S/mani.py $(cat S/lachit-files/mani.txt)`
5. `git add $(grep -v '^$' S/lachit-files/files.txt)`
6. `python3 tools/manifest_check.py && node tools/tests/texts.mjs && node tools/tests/campaign.mjs`
7. `python3 tools/stamp.py`, the browser starts above, then commit.

## Working folder, tools
S/lachitmerge: git repo with alternates to the shared objects, remote `gh`; its index = merged tree + shared index + my edits; art/ and tools/film
deleted there to save disk (747 MB). S/lm: scripts and logs. `S/lm/sync.sh` brings the clone up to the shared index and rebuilds the patch; its
last run FAILED (the shared index now changes assets/sprites/manifest.json, my clone's manifest differs): the patch on disk is the one of the last
good run and still applies. To rebuild after that: exclude the manifest from delta.patch in sync.sh. Server port 10763 (stopped at handover).
