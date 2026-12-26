# Jobs for the laptop

Work in progress, not part of the game. Common rules for every job:

- Make an own folder beside the other clones, clone or copy the repository there, branch `claude/wizardly-curie-rkbddg`. Put the patches on with `git apply` in the order named. Never commit the patched game anywhere.
- Reports go to `claude/laptop-reports` only (fetch it first, put your commit on top, no force). Nothing else is pushed.
- Leave the picture list of "alien-purrfect-dragon" alone: it has the graphics card first. Leave at least 12 GB of memory free. Stop only programs you started.
- Agents, if you use any: Opus. Install nothing.
- Say what was measured and what was not. A wrong or missing number is worse than "not measured".

## A. Smoothness on a real graphics card (needs the NVIDIA card and Chrome)

Three copies of the game, each on its own port: `old` (the branch as it is), `smooth` (with `smooth_a.patch`), `wide` (with `smooth_a.patch`, then `wide_1`, `wide_1b`, `wide_2`, `wide_3`, `wide_4`).

1. `old` against `smooth`, 1920x1080, a town of about 60 buildings in the Kila Age, the same seed: standing still, scrolling with the arrow keys and at the edge, the FIRST wheel zoom out after loading, zooming in and out, 60 men walking and fighting. Take turns (old, smooth, old, smooth, old, smooth), one at a time, and write the load beside each. Middle frame, slowest 5 and 1 in 100, frames over 50 ms.
2. Pictures of both at the same place and three zooms must be the same, apart from things that move. Say where they differ.
3. `smooth` against `wide` in the battle Panipat: The Vanguard: the same measures, and the memory used after scrolling over the whole land.
4. A profile of 10 seconds of scrolling in `smooth`: the 15 functions that take the most time, with file, line and share. This is the most useful part: it says what to mend next. The same with the Intel graphics (it gave only 3 to 4 pictures a second): is it the drawing of large pictures, reading back, or our own code?

Report: `SMOOTH-laptop.md`. Push after each of the four parts.

## B. Every battle on the really big lands (needs many processor cores)

One copy with `wide_1`, `wide_1b`, `wide_2`, `wide_3`, `wide_4` (not `smooth_a`), beside an unpatched copy.

1. For every battle of every campaign (`js/campaigns.js`): the land is about 40,000 tiles, the old field lies unchanged in its middle. Compare with the unpatched copy: the same men, houses and trees on the field, moved by 58 tiles.
2. The practice players in `tools/tests/*_play.mjs`, driven by the matching tests, Standard, three seeds: the good plan must win about as often as on the unpatched copy, and giving no orders must lose. List every battle that differs.
3. Nobody stands or walks where he should not: soldiers of either side leaving the field without an order, an army going round a pass or fort, a goal that can no longer be reached, people shut in.
4. Then the pictures: `node tools/jobs/bigpic.cjs http://localhost:<port> <battle> <file.png> whole` gives a picture of the whole land. One for each of the lands, as JPEG of 1900 px width, quality 85, in `lands/` with a sheet of all of them. Look at each: straight seams between the old field and the new country, rivers that end in nothing, roads into rock or water, empty or repeating country, more than one kind of ground meeting in a line. List what looks wrong, worst first.

Report: `WIDE-laptop.md`. Push after each part, use at most 10 processes at once.

## C. The teaser clips

The 16 finished clips in `film/shots` are too large to send. Make a copy of each at 1920x1080, 60 a second, H.264 with the graphics card's encoder, 20 Mbit a second, no sound, faststart (about 15 MB each), look at one picture of each for blocks in rain and grass, and push them with the contact sheet and README to `claude/laptop-reports` under `teaser/`. Then film again, the same way, only what the owner or the teaser's maker asks for.

## D. Second look at the new battles (for the second account, in the cloud)

Work on your branch `claude/vigilant-bell-0fwbxz` only; fetch every other branch by its name and only read it. Use Opus, also for every helper. No narrator or voice work, no pictures, no change to the game: this is a review. Read HANDOFF.md first (the owner's lasting rules) and `tools/BUILDERS.md`.

The new battles, not online yet:

| Branch | Campaigns | Texts |
|---|---|---|
| `claude/build-lachit` | Lachit Borphukan, Maharaja Marthanda Varma | docs/writing/lachit.json and the others there |
| `claude/build-rudrama` | Rani Rudrama Devi, Samrat Skandagupta, Yashodharman | docs/writing |
| `claude/build-chola` | Emperor Rajaraja Chola, Emperor Rajendra Chola | docs/writing |
| `claude/wizardly-curie-rkbddg` | Tipu Sultan (texts only) | docs/writing/tipu |

Your own reviews of 26 December (`REVIEW-new-battles.md`, `REVIEW-tipu.md`) stand: do not do them again.

1. **Play, first and most important.** Serve each branch with `python3 tools/serve.py` and play in the browser as a slow newcomer with the mouse only, Standard, one order every 2.5 seconds. In this order: the battles of Rani Rudrama Devi, Samrat Skandagupta and Yashodharman (nobody has played them by hand yet), then the Chola battles A Jar of Water (`ganges`) and The War Gate (`srivijaya`). Three tries each at most. What was not clear, what came too late, what was unfair, what the defeat sheet said and whether that was the real cause. Leave out the battles of Lachit Borphukan and Maharaja Marthanda Varma: they were played and are being mended. The lands will still become larger, so say nothing about the size.
2. **Were your findings taken?** Go through the points of your two reviews against the newest state of the three branches and of docs/writing/tipu: list only what is still open, with file and line and the better wording.
3. **Not read yet:** the battles Colachel and Kayamkulam (`claude/build-lachit`): history and texts, in the way of your earlier reviews.

Report in `docs/writing/REVIEW-new-battles-2.md` on your own branch, worst first. Push after each campaign, Rani Rudrama Devi's first, so that mending can begin at once.
