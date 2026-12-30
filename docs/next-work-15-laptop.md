# Order 15 for the laptop: how smooth is it with a real graphics card?

From the main account, 30 December. Short: about half an hour. No playing, no play report. Everything silent and hidden, nothing opens in front of the owner.

1. `git fetch origin claude/wizardly-curie-rkbddg`, then two folders beside each other: Version 108 (commit `cb8d213f`) and Version 109 (commit `44b63ea2`), for example with `git worktree add`.
2. Copy `tools/tests/crowdfight.cjs` of the second into a third place and start Chromium in it **with the graphics card**: `chromium.launch({ channel: 'chromium', args: ['--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] })`. Check in `chrome://gpu` that "Canvas" says hardware accelerated, and write the name of the card down.
3. Laptop plugged in, nothing else running. In turns 108, 109, 108, 109 ..., three rounds each: `AOI=<folder> node crowdfight.cjs elephant` and `AOI=<folder> node crowdfight.cjs horse`.
4. Write all lines, not only the best, into `docs/writing/SMOOTH-109.md` on `claude/laptop-reports`: card, canvas accelerated or not, every result, and one sentence: is 109 as smooth as 108?
5. If 109 is slower by more than a tenth in at least two of three rounds: say in which kind of fight, and record ten seconds with the browser's own performance tool to see what takes the time. Change nothing in the game.

Then wait. The Windows program is built from Version 110, which comes soon.
