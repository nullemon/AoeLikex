# CONTINUE HERE

**For the owner:** when this chat stops or the credits run out, open a new chat with this repository and write:

> Read CONTINUE-HERE.md on branch claude/wizardly-curie-rkbddg and go on exactly where it stopped.

**For the assistant:** this page is the newest state. Read it whole, then the "owner's rules" in `HANDOFF.md`, then `tools/BUILDERS.md`. `docs/continue/` holds the unfinished work and the small programs used for testing and publishing. Last written: 29 December 2026.

## 1. Where things stand
- Repository `nullemon/AoeLikex`, branch `claude/wizardly-curie-rkbddg`. Push only there. No pull request, no force-push.
- **Online: Version 103** (commit 4b247843; later commits only add papers).
- **In work: Version 104, not online.** All its changes to the program are in `docs/continue/v104.patch`. To have them: `git apply --exclude=index.html docs/continue/v104.patch` on this branch, then set the version line in `index.html` (search `id="version"`) to "Version 104", then `python3 tools/stamp.py` (it writes the marks `?v=` of all files).
- What Version 104 has:
  1. The Royal Hall, towers and forts reach everybody as far from their *walls* as they shoot (`wallward` in `js/game.js`). Before, six archers burnt down a hall unanswered.
  2. **No countdown** at the start of a battle or before the enemy's attacks. The button "The army is ready" stays; scouts say when he is near (`js/missions/village.js`, `goon.js`).
  3. **The enemy has a full village** (`js/missions/foevillage.js`): his people bring goods home, and mill, fields, houses, barracks, archery yard, stable, smithy, tower and market rise from them. Without workers or barracks he gets fewer new men.
  4. **Accessibility** (`js/access.js`), all off at first: captions, light when attacked, longer messages, read aloud, large letters, clear colours, less movement, Backspace stops the time, window edge does not move the map. Doors: battle menu, page Sound.
  5. "Kang Way Games" on the start screen, no credits page (after the release delete assets/film/credits*).
  6. The key `,` pressed twice goes to the army; the lamp waits until frames and faces are there; "There is no room for new people".
- Still to do before it goes online: see 2.

## 2. Next steps, in this order
1. Finish the checks of Version 104: `node tools/tests/<name>.mjs` for `foe_village hall_corner village_points worn_camp storm_camp goon camps_fall losing goes_on inside fort texts saves campaign shift_queue`, and `freedom 1/6 … 6/6`; in the browser `access.cjs clicks.cjs single_mouse.cjs newpages.cjs broken_play.cjs campaign_screens.cjs played94.cjs press_again.cjs memory.cjs names.cjs first_steps.cjs`. Known and accepted misses of `freedom`: forestkings archer, purandar1665 siege guns, narrai2 cannon, ranthambore_akbar archer.
2. Balance with the enemy's village: the slow hand on Medium (`SHARE=1 node tools/tests/slowhand.mjs <file> slow 1 standard <battles>`) for khanwa pratapgad bhopal raichur hydaspes haldighati salher kanchi purandar1665 gogunda. All should be victories, 40 to 75 minutes long. Then some on Hard.
3. Publish Version 104, check that the branch on GitHub has the same commit, tell the owner in plain words what is new.
4. Take in what the laptop threads write (branch `claude/laptop-reports`, `docs/writing/PLAY-V103-*.md`) and mend it. The job they work on: `docs/next-work-12-play.md`.
5. Go on playing by hand like a hardcore gamer: 300 people at once, long sieges, saving in the middle of a fight. Mend what annoys.
6. "Teaser shots recording" (laptop thread) builds the Windows program from the newest version.
7. Forest kings: the archer who has no room (freedom test) was promised to the owner.

**Waiting for the owner:** his yes to the line "A Game by Kang Way" under the title at the end of the opening film (letters: `python3 tools/blender/letters.py <dir> gameby`, 400 points wide, top at 247 of 1080); Steam sign-up and price; listening once on the iMac; typing "look for new jobs" in the laptop threads.
**Later, only when he says so:** the eight "Coming soon" legends, phone, new weapons, achievements and cloud saves, cheat codes.

## 3. The owner's rules, newest first
- 29 December: no countdown; the enemy gets everything the player gets (village, workers, wood, building); a battle lasts at least 30 to 40 minutes, most 50 to 60; villagers wait after building (there may be more to build); no words on the screen for speech, except in the accessibility options.
- Think as a gamer: mend what players hate without being asked. Decide alone. Ask only before deleting something of the owner's or changing a look he has approved.
- **Approved and locked:** the 98 symbols, the 101 soldier faces, the layout of the bars, all voices and sounds, the narrator, the conch alarm, the signature tune "the horns", the ink-and-saffron story drawings, the trees, the view of the start screen, the first teaser.
- Little text: small buttons without words, no names on them; words stand on the left and go away.
- Defeat only when the main house has fallen and the leader is down (or a battle clearly says otherwise). Never lose without a fight, never win by doing nothing. Whoever has one or two villagers left can begin again.
- Every battle starts with a village and has an enemy village; maps have at least 52,000 tiles. Easy, Medium, Hard; all can be won. No "Very hard".
- Heroes go wherever they are sent and fight until their health is zero. Right click attacks exactly that enemy. A box selects everybody. Shift + right click queues orders.
- Rain never at the start, 7 to 15 minutes, about 22% darker; houses show warm lantern light, no flames. Trees stand still, cutting makes no dust.
- Respect: full titles always (Maharana Pratap, Chhatrapati Shivaji Maharaj, before 6 June 1674 Shivaji Maharaj, Samrat Ashoka, Raja Man Singh, Padshah Akbar …). Nobody "is" a legend; stories in the third person and past tense, never "you". In battle named people are only wounded; the true story afterwards tells deaths plainly, with sources and differing opinions. Nobody is simply the villain.
- Cow, ox, buffalo, peacock, langur, blackbuck, dog and wild birds are never harmed. No gods on flags or in cries, no religious figure playable or drawn, no temple, mosque or church as a target, no cross-like or hooked shapes. Never the word "ram" on the screen ("Horned Sheep", "Wall Breaker").
- Everything is made in Blender in our own style; no ready-made fonts, no boxes drawn by code, ornament only on the great frames. No camera shake, nothing flickers. The studio and site are "Kang Way Games"; "Kang Way Games" stands in gold on the hanging of the start screen; there is no credits page any more ("Juke" is gone). Sharp, old-style sprites. Original names and art only.
- Single player, computer first. No public web page, no uploads to file hosts. The owner's own voice recording never leaves his machine or goes into the repository.
- Talk to the owner in short, plain sentences; name laptop threads by their titles; show pictures; say honestly what is not tested.

## 4. How the work is done
- Play it here: `python3 -m http.server 8123`, open `http://localhost:8123`.
- `docs/continue/tools/`: the scripts of the last session. They carry its folder in the first line (`S=…`): set it to a folder of your own. `mk83.sh` makes the patch from a work copy, `cand.sh` a finished candidate on a port, `rel.sh` the commit and the push, `t97e.sh` and `n100b.sh` the browser and the plain tests, `hand.cjs` and `do.sh` play by mouse and take pictures, `fetchl.sh` gets the laptop's pictures.
- New pictures and sounds go into `assets/` and are committed first; everything else goes through the patch.
- The laptop threads cannot be written to from a cloud chat. They read jobs from `docs/next-work-*.md` when the owner types "look for new jobs". Threads: "City houses", "City market", "Night of lamps", "Teaser shots recording", "Age of India rain clip filming".
- Test hands-on in the browser before saying that something works. A property and a function of `Game` must not share a name: saved games write properties (this nearly went wrong with `eye`).
- Older papers: `HANDOFF.md` (long history and all rules), `docs/campaign-start.md`, `docs/levels.md`, `docs/laptop-play.md`.
