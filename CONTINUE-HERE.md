# CONTINUE HERE

**31 December 2026: THE OWNER REFUSED trailer-45s.mp4. Do not upload it. The new one is being made: docs/next-work-30-the-drum.md.**

**For the owner:** when this chat stops or the credits run out, open a new chat with this repository and write:

> Read CONTINUE-HERE.md on branch claude/wizardly-curie-rkbddg and go on exactly where it stopped.

**For the assistant:** this page is the newest state. Read it whole, then the "owner's rules" in `HANDOFF.md`, then `tools/BUILDERS.md`. `docs/continue/` holds the unfinished work and the small programs used for testing and publishing. Last written: 30 December 2026.

**31 December, 09:55 UTC: the thread "Heroes, film, and report" on the second account leads now. Read `docs/HANDOVER-LAPTOP.md` first: it is newer than everything below.**

## 1. Where things stand
- The opening film ends with "A Game by Kang Way" under the title: approved by the owner on 29 December, locked.
- Colours B (light turquoise water, fresher grass; `js/ground.js`, `js/groundfill.js`, `assets/ground/water.png`): chosen by the owner on 29 December, locked.
- Repository `nullemon/AoeLikex`, branch `claude/wizardly-curie-rkbddg`. Push only there. No pull request, no force-push.
- **Online: Version 124, 2 January 2027 (the owner's yes, 1 January 22:08 UTC):** the new opening film (new clouds and green at the city gate, the festive elephant, the sun flag in the storm, the war elephant with its new head; approved by the owner "amazing 10/10", seen once more by everybody); on phones the match panel no longer lies under the boards of the start screen (`css/start.css`); twenty-three more heroes on horses with true steps; elephants with one broad forehead in the small portraits. The rules of the battles are those of 123.
- **Before it: Version 123, 1 January 2027 (the owner's yes, 13:44 UTC):** nineteen heroes on horses trot and gallop with true steps, the last twelve on the day of the release; nobody on a horse carries a pennon any more (45 sheets cleaned with `tools/blender/unpennon.py`, docs/moments/noflags.md); grass on every battlefield; nine small faults of pages, panel and messages; eighteen heroes on elephants with true steps, seven more on horses; elephants growl and no longer trumpet (the reckoned trumpet was one bare gliding whistle; its files stay). Everything of 122 and 121; the guns of Purandar fall silent when the battle's own story has ended; nobody glides while the pictures of his steps load; a click takes the man whose body is under the pointer (`tools/tests/pick.cjs`); the rival's market and his archers on Hard.
- **Version 121, 1 January 2027 (377629ef, not published):** the new sounds, true steps for villagers, a livelier first minute; men on foot no longer slide (docs/moments/gait.jpg); new powder smoke for every gun, loose and torn by the wind (`tools/smoke.py`, `js/marks.js`, `js/moments.js`); enemies who gave up shoot no more; four outdated tests say today's rules.
- **Before it: Version 120 (3a0478d3, dcc6cbc8), 31 December 2026: 108 heroes and named riders have their three moments, Maharana Pratap and Hakim Khan Sur ride without the pennon (45 other riders still have one: docs/moments/noflags.md); 119 = c63de0b9: no flag post on any hero, chariot or boat; 118 = 9360d41d: big river boat without flags; 117 = b6dd5035: Prithviraj, Man Singh, Alha without flags; 116 = 60571dfb: boats without flag posts, softer soot on walls, scaffolds that stay through a new age. Great moments leave a mark on men, light and ground: `js/marks.js` (cannons, holes in walls, falling buildings), `js/charge.js` (elephant, horses, siege machines, sword, spear, bow), `js/moments.js` (fire, matchlock men, boats). The owner on 30 December: "all u think sure do whats best and dont mess game up".
- **30 December, the owner:** no white wake behind boats, no flag over or on heroes, no flag posts on boats and characters. Flags on buildings stay. The rain film pleases him but for the boat's wake. Drawn flags are gone with Version 112; those inside the pictures: `docs/next-work-21.md`.
- **Owner's rule (30 Dec): every film, trailer or sound that comes in is checked for faults first,** by `tools/film/check_film.py` and by looking at all its sheets; he gets it only with an honest list of what is wrong. Films come as a rough cut first and wait for his word (orders 22, 23, 24).
- Version 111 holds the great siege gun (`docs/writing/GREATGUN.md`) and axeman, robber, javelin thrower, pattabaz (`docs/writing/REST.md`), both made by the laptop. **Next (114): pictures without flag posts (order 21), the remaining heroes;** a new age and a finished building (helper here; clips to the owner first), the heroes (film shown, the owner said yes on 30 December; sheets of `claude/vigilant-bell-0fwbxz` and `claude/modest-sagan-l4ucci`), more boats that break.
- **In work:** the four new films on `claude/modest-sagan-l4ucci` (second thread of the second account, `docs/next-work-20-films.md`); the heroes (second account, `docs/next-work-14.md` part E; film to the owner before they go online), axemen, javelin throwers, robbers, pattabaz: a second laptop thread (`docs/next-work-19-laptop.md`); the first laptop thread: Windows program, more boats that break (`docs/next-work-18-laptop.md`). **Still open for the main account:** a new age, a finished building.
- **Colours of the soldiers stay as they are:** the owner compared three swordsmen on 30 December and chose today's (number 1). Locked; do not render them brighter.
- **Owner's rule, 30 December:** no dust or smoke under the feet of soldiers or animals that walk.
- Version 108: Nothing unfinished lies about; `docs/continue/tools/` keeps the scripts for testing and publishing.
- What Version 104 has:
  1. The Royal Hall, towers and forts reach everybody as far from their *walls* as they shoot (`wallward` in `js/game.js`). Before, six archers burnt down a hall unanswered.
  2. **No countdown** at the start of a battle or before the enemy's attacks. The button "The army is ready" stays; scouts say when he is near (`js/missions/village.js`, `goon.js`).
  3. **The enemy has a full village** (`js/missions/foevillage.js`): his people bring goods home, and mill, fields, houses, barracks, archery yard, stable, smithy, tower and market rise from them. Without workers or barracks he gets fewer new men.
  4. **Accessibility** (`js/access.js`), all off at first: captions, light when attacked, longer messages, read aloud, large letters, clear colours, less movement, Backspace stops the time, window edge does not move the map. Doors: battle menu, page Sound.
  5. "Kang Way Games" on the start screen, no credits page.
  6. The key `,` pressed twice goes to the army; the lamp waits until frames and faces are there; "There is no room for new people".

## 2. Next steps, in this order
1. The tests, before every release: `node tools/tests/<name>.mjs` for `foe_village hall_corner village_points worn_camp storm_camp goon camps_fall losing goes_on inside fort texts saves campaign shift_queue freedom`; in the browser `access clicks single_mouse newpages broken_play campaign_screens played94 press_again memory names first_steps` (`.cjs`). `freedom` has to be green in every battle.
2. Balance with the enemy's village: on Medium ten battles were all won by the slow hand (44 to 73 minutes, purandar1665 83: a little long). Hard is still to be tried: `SHARE=1 node tools/tests/slowhand.mjs <file> slow 1 hard <battles>`.
3. Every release: publish, check that the branch on GitHub has the same commit, tell the owner in plain words what is new.
4. No play reports from the laptop: the owner finds them a waste of time (29 December). Do not ask for them again; play by hand here instead.
5. Go on playing by hand like a hardcore gamer: 300 people at once, long sieges, saving in the middle of a fight. Mend what annoys.
6. "Teaser shots recording" (laptop thread) builds the Windows program from the newest version.

**Waiting for the owner:**  Steam sign-up and price; listening once on the iMac.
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


## 29 December, evening
- **Version 107 online (39acba66):** the owner: "All areas should be bright only ... Only it get darker when it rains." No cloud shadows over the land, no dimming when clouds only gather, a light veil (52 of 255 instead of 105) over known land out of sight. LOCKED: do not bring cloud shadows back.
- **Steam:** the owner wants to begin submitting. His part: partner.steamgames.com, 100 dollars, price, upload with his login. Ours: `tools/desktop/STEAM.md`, `docs/writing/steam-page.md`, new pictures (`tools/shop/shots.cjs`), trailer filmed again with the same cut and sound (`tools/film/teaser2`, then the join). The trailer needs his look before use.
- **THE NAME IS "Legends of India"** (owner, 29 December; no subtitle), in the plain gold carved letters: LOCKED. On the start screen two lines, "India" in the middle and narrower. Hidden ids `age-of-india-*` in the browser's store stay as they are, or old saves are lost; the Windows program moves the old folder. An older Android puzzle game (Elian Games, 2017) has the same name: the owner knows, a lawyer's check is advisable.
- **Bright land:** no cloud shadows, it only gets darker when it rains (Version 107): LOCKED.
- **Steam package** (29 December): pictures by `tools/shop/capsules.py`, screenshots by `tools/shop/shots.cjs`, text in `docs/writing/steam-page.md`; sent to the owner as Legends-of-India-Steam.zip.
- **Names searched on the web, 29 December:** nobody found with "Kang Way Games" or a game "Age of India". Close: THE AGE OF BHAARAT (a trademark filing for game software), and Microsoft, which opposed the mark "Rise of Empires". No legal check has been made.
