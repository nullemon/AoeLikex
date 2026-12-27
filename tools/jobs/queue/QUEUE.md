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
   - 27 December, 01:25 UTC: the laptop lost its power in the middle. The six helper computers now draw the same list from its END (results on claude/render-a to render-f, render-out/credits). When you go on: from the FRONT, and before each job look on those six branches (fetch by name) which pictures are there already and leave them out.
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

19. `speed` (test station; replaces the old entry of the same name and entry 11; about 75 minutes; needs both graphics cards ALONE and the laptop ON MAINS POWER; write down that it was on mains). Question: is the game faster with smooth_all on the Intel graphics, does it do no harm on NVIDIA, and does anything look worse?
   - Two copies of the plain branch: **before** = the commit just before "smooth_all" went in, **after** = the commit with it (git log names both; write both numbers in the report). Nothing else may differ between them. Serve each on its own port, stamped as ever. Browsers muted. No other work on the laptop while pictures are counted; processor under 25% before each run.
   - Third way, without a third copy: **after** opened with `&draw=old` in the address. That turns off only the pictures kept ready and the single picture while zooming; the ground in the second thread, the gait of the men and the smaller outline sheets stay on. Use it to find out which half helps or harms.
   - a) PICTURES A SECOND. 1920x1080, normal window, normal speed of the game. Runs in the order before, after, after, before, and one of `after&draw=old`, for each of: Chrome on Intel, Chrome on NVIDIA, Firefox on the card it takes by itself (name it), and Firefox on the other card if Windows lets you choose. Do NOT use --disable-frame-rate-limit or --disable-gpu-vsync on Intel: with them the numbers were useless last time. Read the name of the card from WebGL (WEBGL_debug_renderer_info) and write it down, do not trust the switch.
     Scenes: (1) the large town of `browsers.md` part c (71 buildings, 56 people), the same saved match for both copies; if it no longer opens, build one town by script and use it for all; (2) a battle of 200, tools/film/battle_scene2.js filled up to 100 men a side.
     In each scene 15 seconds each of: standing; scrolling on a fixed path; zooming with the wheel, in and out without a pause; zooming with a rest of 2 seconds after each three steps. Leave out the first 5 seconds after loading.
     Give for each: pictures a second, slowest 5%, longest frame, and the longest frame in the first second AFTER a zoom ends (that is where the new way makes its pictures anew).
     Chrome on Intel and on NVIDIA once more in heavy rain (app.weather.forced = [0.95, 0.8, 1, 0]), town only, standing and zooming.
   - b) CLICKS: 20 right clicks with a chosen group in the battle, before and after, time from the click to the first picture that shows the mark. Middle and longest.
   - c) MEMORY of the page and of the graphics process after 3 minutes of zooming and scrolling in the town, before and after.
   - d) ONE LOOK FOR FAULTS on **after**, Intel and NVIDIA, with your own eyes, at zoom 0.5, 0.7, 1, 1.15 and 2, beside **before** where something seems odd:
     - men behind trees and houses: is the outline whole (elephant, horseman), and enemies behind one's own houses too; a large ship behind trees or a tower: is its outline cut off anywhere;
     - men walking in and out of the court of the Royal Hall: always the right man, never a stale or doubled one;
     - rain, puddles, wet roofs and trees in the wind: exactly as before, also while zooming (the look of the rain is final);
     - plants on hills (Haldighati): the front ones cover the back ones; the hills right after the start and while zooming out for the first time: no holes, no half-painted squares that stay;
     - zooming: no flash, no jump when it stops, no black edge, bricks calm; a building being placed, the box of a choice, health bars and the names over rings stay in their place while zooming;
     - men who walk, turn, stop and fight: no sliding, no freezing; 100 men charging;
     - errors on the page, in Chrome and Firefox. In Firefox also: is js/groundfill.js loaded as a worker, or does the ground fall back to the main thread? Either is allowed, but say which.
   Report `station/speed.md`, first line: how much faster or slower **after** is in the town on the Intel graphics, and whether anything looks worse. Give all rounds, not only the mean. If NVIDIA is more than 5% slower in any row, say so in the second line.
   - The numbers: before = 1359d28, after = e7a045e.
20. `villages2` (test station: **now, before everything else**; let `release` b) and c) rest until it is done, up to 10 processes, "Full battles" keeps its 6): the next release. Newest claude/wizardly-curie-rkbddg and `gzip -dc tools/jobs/queue/20_villages2.patch.gz | git apply` (md5 of the unpacked patch f1a09fc21a49813dce2f03c3056a353e), then `python3 tools/stamp.py`. Then one line by hand, it is missing in the patch and without it every match stops with an error at its end page: in index.html, directly after the line with id="end-text", put `<p class="lede" id="end-why" hidden></p>`. Nothing else on it; entry 11 is out. In it: battles that begin with a village, Khatoli, The Guests and The Stone fought fully, The Kings of the Forest, The Second Day, Kasahrada and From the Edge mended, soldiers without an order stay nearer, the defeat page says why.
   **27 December, 23:50 UTC: the village release is ONLINE (32beaad8).** From now on test the branch as it is, without 20_villages2.patch.gz. The Stone is back in its old form with more men, Palkhed has more men, Chittor has its village, Three Kings is fought fully, First Tarain has new advice. What is already measured counts, only `stone`, `palkhed`, `chittor`, `threekings`, `tarain` again; then the battles that are still missing.
   - a) every battle that begins with a village, and khatoli, hinduvat, stone, forestkings, narrai2, kasahrada, raichur: Medium, slow hand seeds 1 to 3, good plan seeds 1 to 3, no orders seeds 1 and 2 (the practice player works the village by itself, tools/tests/village_play.mjs). First: umrani, diwani, vatapi, gagron, raichur, hinduvat, stone, mahoba.
   - b) no orders on Easy, seed 1, the same battles; a battle without an order must end as lost within 30 minutes.
   - c) all other battles once: good plan, Medium, seed 1; no error.
   Report `station/villages2.md` in pieces, the first piece as soon as the eight battles named first are done. First line: can it go online, yes or no, and which battle should go back to its old form.

21. `rain` (a new thread, "Rain film", now; "alien-purrfect-dragon" goes on with its drawings; needs the NVIDIA card's Chrome and about 25 GB of disk): the rain film, from the game itself. Two parts with a stop between them. It films picture by picture with the clock held, so it does not matter how slow it is; other work may go on beside it, except measuring of speed.
   - Base: the newest claude/wizardly-curie-rkbddg, own folder, all pictures of the game needed (assets). If tools/film/rain.cjs is not there: `it is on the branch` (md5 65bb71e5d0ecbbb5cfe8df787ca5ebe9; three new files, nothing else). Change nothing else: rain, puddles, land and sounds stay exactly as in the game. If something looks wrong in the game itself, write it down, do not mend it.
   - Needs: node 18 or newer, ffmpeg in the PATH (or FFMPEG=full path), playwright-core or playwright, the installed Chrome (CHROME=full path if it is not found). Use what is already on the laptop from the tests; node finds a playwright in another folder with NODE_PATH. The script serves the game to itself; no server is needed.
   - Commands are written for Git Bash, from the top folder of the game. In PowerShell set the words before `node` first: `$env:LOOK='1'; node tools/film/rain.cjs film/rain`, and remove them afterwards: `Remove-Item Env:LOOK`.
   - film/rain is never committed to claude/wizardly-curie-rkbddg.

   PART 1: stills and time. Then stop.
   a) `LOOK=1 node tools/film/rain.cjs film/rain`
      Nine stills in 3840x2160 in film/rain/look: wide_.5, drops_.5, pud1_.5, pud2_.5, pud3_.5, pud4_.95, heavy_.5, clear_.5, clear_.95 (shot 3, the puddle, is pud1 to pud4; shot 5 is clear).
   b) `PREP=5 FROM=0 TO=.2 node tools/film/rain.cjs film/rain heavy`
      Twelve pictures. Note the "s a picture" that it prints after 10. Then delete film/rain/heavy_part.mkv and film/rain/shots.txt.
   c) Look at every still in full size. Wanted:
      - the Royal Hall with its open court; no house in water, on a well, a tree or another house; no one standing on a roof
      - no interface, no pointer, nobody fighting, no animal hurt
      - wide: dry, clouds come. drops: first rain. pud1, pud2, pud3: the same place, never moved, the puddles larger each time
      - pud4_.95: nearer; wet ground, rings of the drops and the feet of the basket carriers can be seen. Nobody has seen this one yet.
      - clear_.95: clearly brighter than clear_.5 and heavy: sun, warm light on wet roofs, puddles shining. Nobody has seen this one yet either.
      People may stand elsewhere in the film than in the stills: a still jumps to its moment.
   d) Push to claude/laptop-reports: station/rain/*.jpg (the stills as they are) and station/rain.md: first line "stills ready" or what is wrong; the commit; the time per picture; free disk; the graphics card that Chrome used, if you can tell.
   STOP. Do not film until "rain: go" stands in this queue. If an answer changes the script, do part 1 again only for the shots named, e.g. `LOOK=1 node tools/film/rain.cjs film/rain pud4 clear`.

   **rain: go** (27 December, the nine stills are approved). Get the newest branch first: tools/film/rain_scene.js has two small changes: the puddle shot ends less close (2.2 instead of 2.8), and the last shot begins a little earlier, with more cloud, so that one sees it grow lighter. Film with the NVIDIA card as in part 1. Look at the end of pud4 and at clear when they are done; new stills are not needed. The splash rings on dry ground, the bare fields and the tree that is felled stay as they are: it is the game. If the felled tree is seen to jump, write it down.

   PART 2: only after "rain: go".
   a) `node tools/film/rain.cjs film/rain`
      Eight shots, 69 seconds, 4140 pictures (time = 4140 x the time per picture, and a few minutes a shot before it starts). About 12 GB without loss, estimated from ten pictures. It may be stopped at any time (Ctrl+C) and started again with the same line: finished shots stay, a broken-off shot begins anew. One line for every finished shot comes into film/rain/shots.txt. Every shot has its .mkv (lossless picture) and .f32 (sound).
   b) Look at each shot as soon as it is done, played, not only in stills: nothing jumps, the rain runs evenly, no one walks through a house, pud4 is still for two seconds and then comes nearer softly. A shot that must be done anew: delete its .mkv and .f32, start the same line again.
   c) `MB=90 node tools/film/rain_cut.cjs film/rain` (PowerShell: `$env:MB="90"` first)
      Joins the shots with soft dissolves, about 58 seconds, sound at -20 LUFS, the title "Age of India" at the end, and checks that every file decodes. Makes rain-4k.mp4 (at most 60 Mbit a second, so up to about 440 MB), rain.mp4 (1920x1080, 60 a second, up to 90 MB), rain-small.mp4 (1280x720, up to about 22 MB), rain-sheet.jpg. After a shot was filmed anew: `AGAIN=1 node tools/film/rain_cut.cjs film/rain`.
   d) Measure and write down: `ffmpeg -hide_banner -nostats -i film/rain/rain-4k.mp4 -vn -af ebur128=peak=true -f null -` (wanted: about -20 LUFS, true peak under -3 dB). If you can hear it: no click, no shock in the thunder, the voices soft. If nobody has listened, say so.
   e) Deliver:
      - to claude/laptop-reports, folder station/rain: rain.mp4, rain-small.mp4, rain-sheet.jpg, shots.txt, and the result in station/rain.md. Each must be under 95 MB.
      - rain-4k.mp4 is NOT pushed anywhere: it stays on the laptop.
      - rain-4k.mp4 and the eight lossless shots stay on the laptop until the owner says they may go. Write the full path into station/rain.md: the owner can open the 4K film there at once.

22. `single` (test station, after 20): Single Player, the new open match with a chosen opponent. Newest claude/wizardly-curie-rkbddg as it is (without 20), then unpack and apply in this order: 22_1_sp1.patch.gz (0b72dc86...), 22_2_sp2.patch.gz (b6b67abe...), 22_3_ai_wall.patch.gz (16676daa...); if index.html clashes, use --exclude=index.html and put its few lines in by hand; then `python3 tools/stamp.py`. First points 1, 3 and 4, push `station/single.md`, then the rest.

   Run `bash tools/tests/single_station.sh <jobs at once> > station-single.txt`. It does, and prints one line for each match:

   1. `quick`: lists, dice, limits, saving. Every line must begin with `ok`.
   2. `lands`: places for three and four kingdoms on all eight lands, three sizes, two ages. Lines with `BAD` go into the report.
   3. `play`: the slow newcomer against each of the five characters, Easy and Medium, four lands, seeds 1 to 3. WANTED: on Medium at least one win in the three seeds of every character and land; on Easy at least two in three. The time of the first blow must not be before 7 minutes on Medium.
   4. `idle`: nobody gives an order. WANTED: never `won`, on any level.
   5. `ordinary`: the ordinary player on Medium and Hard. WANTED: wins most on Medium, some on Hard.
   6. `grow`: how many people the computer raises, limits 100, 200, 300 (80 minutes of play). WANTED: on Hard at least 90 of 100 of the limit, on Medium about 85.
   7. `many`: three and four kingdoms, each alone, two teams, all against the player. WANTED: `blows at friends 0`; the newcomer on Medium wins at least one of three `all` and `teams`. (`against` is meant to be hard; only say how it goes.)
   8. `speed`: time of one step with 300 people a side, alone on a quiet machine. Middle and 95 of 100.
   9. `same`: `single_course.mjs` and `single_open.mjs` on the tree with and without the three patches (set `BASE=<folder without them>`): both files must be the same, line by line.

   Report `station/single.md`: the verdict in the first line, then a table character by level (won / lost / open, minutes), then everything that is not as wanted, with land and seed. Say what was not run.


   Known before you start (short checks, crowded machine): on a3cc37f the newcomer won all of 5 matches on Medium (five characters, seed 1) between minute 19 and 57, and before that 7 of 7 on the older base. The question for the series is whether Medium has become TOO easy: if the newcomer wins more than 9 of 10, or the ordinary player always before minute 20, say so with the numbers; the settings are `CALM` and `follow` in `js/rivals.js`.
   Against two opponents at once, each alone, he had beaten one after 28 minutes and not the second after 60. Say how often such matches stay open.
   Walls: `node tools/tests/walls.mjs 1 2 3 4 5 6 7 8 9 10 11 12`: wanted `all well`, holes closed within 60 s.

23. `firefox2` ("AoeLikex cross-browser compatibility", on mains power only): the mends for Firefox are online since 32825ed. In the installed Firefox, with a window, sound allowed but quiet: 1) 1920x1080: frames of the bar, the pause, the saves and the Vidyapitha are whole, also with Text: large; 2) a box drawn with the mouse, the small map and the hints over the buttons sit where the pointer is; 3) calm, 1.5 s later battle, then calm again: only one piece sounds; 4) end page of a battle: "Next battle" fits. Then part c) of `browsers` once more on mains: pictures a second in the large town, NVIDIA and Intel. Write it into station/browsers.md.

24. `camps` (for the thread "Age of India rain clip filming", which is free; 27 December, renewed 09:50 UTC): the battles on their new, much bigger lands (52,896 tiles, Chittor 60,912). New clone of `claude/wizardly-curie-rkbddg` (`core.autocrlf=false`), commit 429ffea or later (the enemy's camps and the scouts are in it, `foe_base.patch` is no longer needed). Then from the branch `claude/render-a`, folder `tools/jobs/mends`: `git apply large_grid.patch`, then `large_1.patch` to `large_8.patch` in this order. Read docs/campaign-start.md first.
   - Every battle that has a village (`village:` in js/missions/*.js, without the eight campaigns marked as coming soon): `node tools/tests/village.mjs <battle> standard slow 1 2 3 4`, then `... easy slow 1 2`, `... hard good 1 2 3 4`, `... standard idle 1 2` (doing nothing must never win). As many at once as there are free threads, less two, 20 minutes at most for each run.
   - Report `station/camps.md` on `claude/laptop-reports` in pieces, every 20 minutes, the worst first: battles that crash (with the message), that are won by doing nothing, that the slow hand loses on Medium in 2 or more of 4, that take longer than 40 minutes, that are won in less than 4 minutes after the battle has begun. One line for each battle: won of played, minutes, how it ended (`end`), and the milliseconds of the slowest and the usual step if the test shows them.
   - Mend nothing: the battles are being worked on in the cloud. Give way to the test station when it asks for quiet.

25. `by-hand` (for the thread "Git commit signing and push access"; begin when the test station has finished its measurement; it may run beside `camps`, one browser at a time, silent and hidden, two processor threads at most): the game with the big lands as in entry 24 (429ffea or later, large_grid and large_1 to large_8), plus `git apply --3way inside.patch` from `claude/build-lachit`, folder `tools/jobs/mends`. Play by MOUSE and keys only, never by calling the game's own functions, like a person who plays such games now and then: Khatoli, Haldighati, Palkhed, Gudapura, Chittor and one Single Player match on Easy, each to its end, Medium for the battles. Build the village, use the scout with Auto, find the enemy's camp, attack it, send the king into a house and out again.
   Look at a picture every half minute of the game. Write down what a player would complain about: ways that are too long, not knowing where to go, time in which nothing happens, people who stand or walk in silly ways, texts that are unclear, things that look wrong on the big lands (roads that end, rivers with corners, empty land). Report `station/by-hand.md` with small pictures, worst first, after each battle. Mend nothing.
26. `smooth-big` (for the test station, "Teaser shots recording for AoeLikex", alone on the laptop, on mains, AFTER `camps` and `by-hand`): the same tree as in 25 against the online version. Chittor, Panipat and an open match of the largest size: calm view, the land moved by the edge, zoom in and out, a box round 60 men, an order to 60 men across the land, a battle of 200; NVIDIA and Intel, 1920x1080. For each: usual picture, slowest 1 in 100, worst. If `smooth_1.patch` or later ones are on `claude/figures-2` by then, the same with them. Report `station/smooth-big.md`.

**Order for the laptop (main thread, 27 December, 10:05 UTC):** 26 `smooth-big` FIRST, from about 18:55 laptop time, alone on the laptop, with large_1 to large_9 and without waiting for `smooth_1.patch`. In it please also compare the two ways of drawing on both cards for the big lands (as it is, and `?draw=old`), and for the zoom tell the longest single picture. Then `camps`, then `by-hand` beside it. Thank you for speed.md: the finding about NVIDIA is being worked on now.

**For `smooth-big` (27 December, 10:20 UTC):** the drawing was changed after speed.md and is online as 21aa84a ("Version 63" in the pause menu). Please measure on this version (plus the large patches), both cards, three ways: plain, `?draw=old`, `?draw=kept`. Wanted: NVIDIA plain as fast as `draw=old`; Intel plain as fast as `draw=kept`; no single picture over 300 ms while zooming. Note `app.renderer.ready` and `app.renderer.weak` at the end of each run.

**The big lands are ONLINE (27 December, 11:00 UTC, "Version 65" in the pause menu).** For `smooth-big`, `camps` and `by-hand` take the newest state of the branch as it is: the large patches are in it, do not apply them again.
