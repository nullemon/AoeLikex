# Queue for the test station (job E)

Work from the top. An entry is done when its report is on `claude/laptop-reports` in `station/<name>.md`. New entries are added here at the end. The owner has decided: first the game as it is gets polished, the new campaigns come later.

Order from 19:05 UTC on 26 December: `wide-final`, `next`, `smooth-b1`, `intel-drawing`; `online-battles` only if nothing else is left. Lachit, Rudrama and Chola are paused: do not test them.

1. `online` (done): the branch as it is at the moment (no patch). All tests. This is the yardstick for the others.
2. `orders2`: tested in the cloud and going online; nothing to do here.
3. `online-battles`: the branch as it is. Every battle of all 16 campaigns on Easy, Standard and Hard, four seeds each: the good plan and no orders at all. Which battles are won by doing nothing, which are lost by the good plan, which take longer than 25 minutes.
4. `refilm` (DONE; the teaser takes the siege with the war elephants, `6_siege_a3`) (do this one between the tests, when the card has room; it is for the thread that filmed the teaser clips): on commit e3862c6 or later, same way of filming as before.
   - `6_siege_a` again: no animal of any kind within 45 tiles, no cannon (oxen draw them), the same near view of the struck wall, 6 seconds.
   - `7_rain_a` again: riders and war elephants cross the wet field from left to right in heavy rain, near view, no loose animals, 6 seconds.
   - If there is time: `5_elephants_b` and `4_battle_a` without the deer, buck and birds at the edge of the field.
   Smaller copies (20 Mbit) to `teaser/` on `claude/laptop-reports`, the originals stay in `film/shots`.
5. `wide-final` (**most important now**; ARCHIVE RENEWED 18:15 UTC: smooth_a is online already and no longer in it, `7-bigland_mend.patch` is new and mends what WIDE-laptop.md part 3 found; if you had begun with the older archive, begin again with this one, only the parts that depend on it): commit c37a2e7 or later plus the seven patches in `03_wide_final.tar.gz`, put on in the order of their numbers with `git apply` (clone with `core.autocrlf=false`; the archive is binary, so its line ends are safe). The lands in their final sizes: small 25,864, medium 35,216, large 47,808 tiles; open match 161 / 188 / 219.
   - a) `levels`, `quiet`, `campaign`, `played`, `regions`, `land` (all lands).
   - b) Every battle with a practice player, Standard, seeds 1 to 4: each good plan and no orders. Compare with your own report `online` and with WIDE-laptop.md. `hydaspes.mjs` and `kalinga.mjs` have fixed places: check whether they were mended, else say so.
   - c) Men who leave the old field during a battle (the worst were tarain2, pratapgad, bazbahadur, jaitpur, mahoba's villagers, sonpet).
   - d) Frame times on the graphics card as in SMOOTH-laptop.md: Panipat (large), Haldighati (medium), open match 188 and 219: old with smooth_a only, against all seven.
   - e) (NOT here: the thread "Git commit signing and push access" does this part, with the same archive, report `WIDE-laptop.md` part 4.) One picture of the whole land and one of the start view for every battle, in contact sheets of about 12 (small JPEG), so that a straight edge, a sharp hook of a river or an empty corner can be found.
   Report in pieces as they are done: `station/wide-final.md`.
6. `next` (takes the place of `mend4`; **the most important entry once `wide-final` a) to c) is done**; it may begin as soon as processors are free): the coming release exactly as it will go online. Commit cd9ecd6 or later (it holds the clearer panel and the army orders), then `git apply 04_mend4_2.patch`, then `gzip -d` and `git apply` `08_wide_joined.patch.gz` (the seven wide patches joined for this base; if only the version numbers in index.html clash: `git apply --exclude=index.html`, then in index.html data-size 100 -> 161, 128 -> 188, 152 -> 219; then `python3 tools/stamp.py`).
   - a) every test of entry 1 and also `orders`, `panels`, `mended`.
   - b) every battle, Standard, seeds 1 to 3: good plan and no orders, compared with `online` and `wide-final`. What was measured in `wide-final` with the same result need not be told again: only what is different.
   - c) 5 minutes in the browser: open match (large) and one large battle, with saving, loading and going on. No error in the console.
   Report `station/next.md`; first line: can it go online, yes or no, and what stands against it.
7. `smooth-b1` (15 minutes; for the thread that measured SMOOTH-laptop.md, right after `wide-final` d); it needs the graphics card alone): commit 4231790 or later, with and without `07_smooth_b1.patch` (js/render.js, js/ground.js, js/bits.js). The first zoom out as in part 1 of that report, and scrolling begun at once after loading, on the NVIDIA card. Wanted: how many frames over 50 ms, the longest, and the name of the function behind each one that is left over 50 ms. Also look at one hilly land (Haldighati) while it is painted for the first time: holes, seams, flashes? And whether hooves still raise dust in heavy rain once the ground is wet (they should not).
8. `intel-drawing` (10 minutes, same thread, nothing else running): `node tools/film/smooth_intel.cjs <address of the branch as it is> 3 4`, with CHROME=1 for the installed Chrome and ARGS for the arguments that choose the Intel card. The first line prints the card's name: it must say Intel. The page swaps one way of drawing at a time; the game's files are not changed. Put the whole print into the report.
   Reports `station/smooth-b1.md` and `station/intel-drawing.md`, the verdict in the first line.
9. `whole` (**takes the place of `next`: stop `next` where it is, keep what it has measured, and begin here**). Everything that goes online together now: commit 8854b56 or later, `04_mend4_2.patch`, `08_wide_joined.patch.gz` (unpack first), `09_wide_mend.patch`, `10_whole.patch` (md5 d6f0ee1c2db5e57805dbba06bf4d6387: the battle mends of three players, the rule of the main character, the pause by Enter, smooth-b1), then `python3 tools/stamp.py`. The straight seams of the lands are being mended by another thread and come in afterwards; they are no fault here.
   - a) every test of tools/tests with a verdict, also `leaders`, `orders`, `panels`, `mended`, `texts`, `vidya` if there; `land` for all lands with enough time.
   - b) every battle, Medium (Standard), seeds 1 to 6: good plan and no orders. Doing nothing must win nowhere. A good plan should win at least 5 of 6; list every battle below that, first those that lose most, with the reason of the loss (the main character badly wounded? time? a place lost?), and the length of the battle in minutes.
   - c) the good plan on Easy and Hard, seeds 1 to 3.
   - d) ten minutes in the browser: a large open match and two large battles, with Enter, saving, loading and going on, and one battle lost on purpose by the main character. Errors in the console, files not found, pictures of what looks wrong. (Some new figures still show stand-ins: their pictures come with the release.)
   Report `station/whole.md` in pieces, a) first; first line: can it go online, yes or no, and what stands against it.
10. `villages` (after `whole` b); c) and d) of `whole` may wait until this is done): the campaign battles begin with a village. Base as for `whole`, then `11_villages.patch` (md5 d22ac85092391d3dc74f3b068f9ca1fb), then `python3 tools/stamp.py`. For every battle with a village:
   - a) no orders at all, Easy, Medium and Hard, seeds 1 to 3: must be lost or go on without a victory, everywhere. Name every battle that is won.
   - b) the good plan, Medium, seeds 1 to 4, and Easy, seeds 1 and 2: wins, length in minutes, how many villagers and soldiers at 5 and 10 minutes. The list begins with the battles that lose most.
   - c) tests `leaders`, `campaign`, `quiet`, `texts`, `levels`, `played`.
   Known: umrani, diwani, raichur, vatapi, gagron, ranthambore_akbar, gogunda_amber, ahmednagar_murad, kondavidu, forestkings and palkhed are still being made easier.
   Report `station/villages.md`, a) first.
11. `intel-low` **WAIT, do not run it now: the patch has a fault, a new one comes under a new number.** (20 minutes, as soon as the picture list of "alien-purrfect-dragon" is through; it needs the graphics cards alone, so stop your node runs for that time and go on with them afterwards): commit 4e5652b or later with `07_smooth_b1.patch`, with and without `12_intel_low.patch` (md5 4129be0ffd7a79155ee7dd40e7aa0056).
   - a) Intel card: pictures a second standing, scrolling, zooming in and out, and with 60 against 40 men fighting; the longest frames in the second after a zoom ends.
   - b) NVIDIA card: the same, to see that it does no harm.
   - c) both cards: pictures at rest at zoom 0.5, 0.7, 1 and 1.15, after 5 seconds of standing still, compared point by point with and without the patch: share of points that differ by more than 8 of 255, and what one sees.
   - d) memory of the page and of the graphics process after three minutes of zooming, with and without.
   Report `station/intel-low.md`, verdict in the first line. (The entries of the thread "AoeLikex cross-browser compatibility" on this subject are done; it has another job now.)
12. `credits` (for the thread "alien-purrfect-dragon", which draws in Blender; test station: `intel-low` is put off, so tell it to begin as soon as its list g is through). The credits film in Full HD: list `tools/render/credits.txt`, 66 lines, 768 pictures (walk-0000 to walk-0575, steps-0000 to steps-0191), drawn as list g was, on the graphics card, results on claude/render-g in render-out/credits. Fetch claude/wizardly-curie-rkbddg by name first (tools/blender/credits.py).
   - The first two lines draw one picture of each part. Look at them: the walk must show the carved wall in lamplight with its small lamps, the steps the river stairs at dusk with the words "A game by Juke" cut into the stone, people, boat and floating lamps. Push these two at once. If something is missing or stands wrong, stop and write it in station/credits.md; if they are well, go on without waiting.
   - Write in station/credits.md how long one picture takes, and one line at the end.

**`13_big.patch.gz` (md5 c76e7dc9883b06719da21898859ef676): one patch in place of 04, 07, 08, 09 and 10**, for everybody who mends battles: the coming release as it stands (big lands, statistics page, Royal Hall, Vidyapitha, the battle mends of share A and C) on commit 4b49140 or later: `gzip -dc tools/jobs/queue/13_big.patch.gz | git apply`. Pictures are left out (new ones are missing in the browser, tests in node are not touched by that). Not in it: the villages (11), the map seams.

14. `big` (test station: **the most important entry now**. Stop `villages` after part a), its base is old and a newer patch comes; begin here at once; `intel-low` keeps its quiet time in between): the coming release. Commit f0589cb or later, then `gzip -dc tools/jobs/queue/13_big.patch.gz | git apply`, then `python3 tools/stamp.py`. Pictures of the new halls and figures are missing here; files not found under assets/ do not count.
   - a) every battle, Medium, seeds 1 to 3: good plan and no orders. Doing nothing must win nowhere. List first what loses more than in `whole` b), then what wins less than 2 of 3, with the reason.
   - b) the tests `hall_court`, `vidya`, `improve`, `leaders`, `orders`, `panels`, `texts`, `tally`, `campaign`, `quiet`, `played`, `levels`, `siege`, `walls`, `herds`, `mended`, each with enough time.
   - c) good plan on Easy and Hard, seed 1, every battle: no error, no battle that never ends. Ponda and Kanchi on Hard: seeds 1 to 5.
   Report `station/big.md` in pieces, a) first; first line: can it go online, yes or no, and what stands against it. The map seams and one more patch with battle mends come on top; only those battles will be tested again.

15. `release` (test station: straight after `big` a), before its b) and c)): the same as `big` with everything that was missing: the mended map seams and the last battle mends. Commit b5f8e69 or later, then only `15_release.patch.gz` (md5 f251a1a322bd69062a8e5467f12a731c; it takes the place of 13), then `python3 tools/stamp.py`.
   - a) khanwa, mahoba, narrai, tarain, chittor, salher, sinhagad, panipat, dewair, umrani, udayagiri, bhopal, kaushambi, delhi, ponda, tarain2, jaitpur: good plan Medium, seeds 1 to 4; no orders on Easy, Medium and Hard, seeds 1 and 2.
   - b) then `big` b) and c) on this base instead of the old one.
   Report `station/release.md`, verdict in the first line.

16. `three-browsers` (for the thread "AoeLikex cross-browser compatibility"; thank you for FOUGHT.md, all 15 are being mended): the coming release in Chrome, Edge and Firefox, by real mouse and keys, 1920x1080 and 1366x768. Base: commit b99b2c6 or later, then only `15_release.patch.gz`, then `python3 tools/stamp.py`. Some new pictures are missing (halls, figures, statistics page): files not found under assets/ do not count.
   - a) start screen, campaign map, one battle begun from the map, story skipped, Enter for pause, save, load, go on, lose on purpose, statistics page, "Next battle". In each browser.
   - b) an open match on the large land: 10 minutes of building; click villagers with loads into the court of the Royal Hall, build a second hall and a Vidyapitha and research there.
   - c) pictures a second in all three browsers while scrolling and with 60 against 60 men; memory after 10 minutes.
   Only one browser at a time, and never while a graphics measuring runs. Report `station/browsers.md`, worst first, verdict in the first line. Mend nothing.

**The big release is online (a3cc37f, 26 December, 22:08 UTC).** From now on every entry uses the main branch as it is, without 13 and 15: `big` is dropped, `release` a) and b) and `three-browsers` go on with the plain branch, pictures are all there. If something bad is found, push the report at once, so that it can be mended online.

**Every test browser is silent.** The owner hears the laptop. Chrome and Edge: `--mute-audio`; Firefox: preference `media.volume_scale` = `"0.0"`. The game's own volume stays as it is. Only a test of sound itself may be heard, and only after the owner was asked.

17. `arms` (for the thread "alien-purrfect-dragon", **before `credits`**): the last 21 story drawings with mended arms and hands, list `tools/render/arms.txt`, drawn as the 52 story drawings of list g were. The game waits for them. Two helper computers work on the same drawings from the other end: before each line look on claude/render-a and claude/render-b (fetch by name) whether render-out/story already has that drawing newer than 26 December, 21:00 UTC, and leave it out then; a drawing made twice does no harm. Results on claude/render-g in render-out/story, pushed four at a time. Then `credits`. Later the Mill and the Boat Yard come into this file as entries of their own (many small pictures): look here after `credits` and after every pause, and begin them without asking again.

18. `full-battles` (a new thread, "Full battles"): eight battles are made longer and fuller, by you, code and tests. The owner's rule: **all battles must be fought fully.** Every promised enemy really comes and fights before the victory; longer, not harder; no side door; doing nothing never wins; a slow hand wins Medium within three tries, a good player can win Hard.
   - Read first: docs/writing/FOUGHT.md (what is missing in each battle, and the smallest mend), docs/writing/PLAY-F.md and tools/jobs/mends/full_khatoli.patch on claude/figures-1 (how four battles were mended; the same way of working and measuring), tools/BUILDERS.md, tools/tests/played.mjs.
   - Order: `haldighati`, `dewair`, `sinhagad`, `pratapgad`, `purandar`, `umberkhind`, `delhi`, `sonpet`. Nobody else works on these eight. Do not touch other battles.
   - Base: the newest claude/wizardly-curie-rkbddg (fetch by name), own folder, no pictures needed. Change only files in js/missions and their tests. When a change of js/game.js seems needed, write it into the report instead.
   - Measure each: seeds 1 to 6 on Medium, 1 to 4 on Easy and Hard: good plan, slow hand, no orders; time of the victory, and whether every enemy came and fought. Up to 6 node processes below normal priority; the test station goes down to 6 while this runs.
   - History stays right (the texts of the battle are not changed except where a new event needs a line); named people are only wounded or carried away in the battle; cow, ox, dog and birds are never harmed; no holy place is a target; nobody "is" a legend; full respectful names.
   - Hand in each battle by itself, as soon as it is proved: `mends/full_<battle>.patch` and a line in `station/full.md` on claude/laptop-reports. Do not push to claude/wizardly-curie-rkbddg.

**Test station:** while `full-battles` runs, use at most 6 processes. `release` a) first, then b).
