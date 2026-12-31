# Order 23: the rain film, so good that people let it run for hours

From the main account, 30 December, 20:15 UTC. The owner: *"It's not ASMR. It should be something so good that you can just play it on YouTube on a loop and people will just like to listen to the sound. Add a little bit of subtle music from our end. Should be really good with rain, thunder, everything. It's just really dull what you did."* The pictures may largely stay. **The sound is made new from nothing, and it comes first.**

## Why it is dull (measured)
- It is almost mono: the sides are 12 to 20 dB below the middle. The rain comes out of one point instead of falling all round.
- It is muffled: above 6 kHz almost nothing (−27 to −33 dB), above 12 kHz nothing. But the fine bright patter near the ear is exactly what people love in it.
- It hardly changes: 0.9 to 1.6 dB of movement. Real rain breathes: gusts, drops from the roof, a heavier minute, a lighter one.
- The reason: it was put together from the small game files (mono, 64 kbit). **Do not use these as the bed.** Synthesise anew in stereo, 48 kHz, 24 bit, with our own tools (`tools/sound/rain.py` as a beginning, numpy/scipy). No recordings of unclear licence. The game's own sounds are not changed.

## The sound: eight layers
1. **Far rain:** a wide soft hush on both sides, no hiss, slowly breathing over 20 to 60 seconds.
2. **Rain on leaves:** thousands of single small drops, each with its own pitch, strength, place (left to right) and distance. Not noise: drops.
3. **Rain on a clay-tiled roof overhead:** duller, warmer, with the room below it. One sits dry under the eaves; that feeling is the heart of the film.
4. **Drops from the eaves into a clay pot and a puddle, very near:** separate, round, each different, now left, now right, about one or two a second, irregular. This is the ASMR layer: clear up to 14 kHz, never sharp.
5. **Water running** in a gutter, small, off to one side; it swells after a heavy minute.
6. **Thunder:** far, deep, long (8 to 15 s), rolling from one side to the other, with 3 to 5 separate rolls in each; every 60 to 150 s, never two alike, never a crack that frightens or wakes anybody. Below 200 Hz soft and warm.
7. **Life, very sparing:** frogs answering from two sides, crickets when the rain thins, a cow bell far away, wood on a fire crackling near, a gust in the palms. Never at even distances.
8. **Music, only a breath of it:** our own, played slowly by our instruments (bansuri low, a plucked string with long tones, tanpura hardly to be heard): a phrase of 10 to 20 s, then at least 30 to 60 s of only rain. An evening raga for the rains (Megh or Desh, look the notes up), 45 to 55 beats, no drum. 12 to 15 dB under the rain, with a long room. It must never ask for attention.

**Space:** each layer has its place; make small differences of time (up to 0.6 ms) and brightness between the ears, so that it stands round the head in headphones; mono must still work. One common soft room.

**Measured before it is shown:** sides 3 to 8 dB below the middle; band 6 to 12 kHz not under −20 dB and 12 to 18 kHz not under −30 dB of the whole; movement of 2.5 to 5 dB over a minute; −23 LUFS, peak under −3 dB; no repetition that can be found by correlation within ten minutes; first and last ten seconds join without a seam. Compare the spectrum with what is written about real rain, not with the old film.

## What comes out of it
1. **First: `docs/trailers/rain-sound.mp3`**, three minutes, 320 kbit, stereo: the best three minutes (under the eaves, one heavier wave, two thunders, one phrase of music). **Push it and stop.** The owner listens with headphones and says yes or what to change. No picture before that.
2. Then **the film to be let run**: 10 minutes, a perfect loop, evening into rain into night with lanterns, 6 to 8 long still or almost still shots (60 to 90 s each, slow soft joins over 3 s), no words but the name very small in the first 5 s. The best places: under the shelter with the rain before it; the lamp in the doorway with a puddle; wet roofs and smoke from a hearth; the river with the boat (from the newest version); the elephant stable in the rain; the well with lanterns. Something small always moves (a flame, rings on the water, smoke, a man going home). Keep it under 95 MB, or in two parts.
3. And **the short one for Steam**, 60 to 90 seconds, out of the same material: `docs/trailers/rain.mp4`.

You cannot hear. So measure honestly, look at the picture of the spectrum beside every version, and write what you are unsure of.

## Decided on 30 December, 20:25 UTC (the owner left it to the main account)
The three minutes are checked: wide, bright, no holes, no seam. Go on with them, **ten minutes, a perfect loop**, with these changes:
1. **More music, still quiet:** a phrase about every two minutes, five in all, each different (flute; plucked string alone; flute answered by the string; one long low tone with the tanpura; at the end the first again, shorter). 11 to 12 dB under the rain, always at least 45 seconds of only rain between.
2. **Thunder begins softly:** at 1:39 it rises by 13 dB within one second. Each thunder rises over 2 to 4 seconds, rolls, and dies over 6 to 10. Four to six in ten minutes, one of them much farther away.
3. **Three waves of rain** in the ten minutes, each different in length and strength; between them once almost only drops from the eaves.
4. **Frogs and cow bell:** farther away and softer by 4 dB, each call a little different; if in doubt leave the bell out.
5. The drops in the clay pot: at most one in three with a tone; otherwise it sounds like an instrument.
Then the picture: the ten-minute film (`docs/trailers/rain-long.mp4`, under 95 MB, else in two parts) and a short one of 75 seconds for Steam (`docs/trailers/rain.mp4`). Pictures from the newest version online. **The trailer's rough cut comes first**, then this. `tools/film/check_film.py` before every push.

## rain.mp4 of 22:32 UTC checked by the main thread (30 December)
Good: the sound's measures (no gap, no jump, -22.9 LUFS), the warm windows, the bazaar, soft changes, the boat without a flag. **Before the ten minutes are filmed (or filmed again), these four, in the film only, never in the game:**
1. **The rain can hardly be seen.** Two to three times as many streaks, longer, and brighter where they pass a lit window or a dark tree; rings on the river and in every puddle, close together in the strong waves; drops springing up on roofs and paving. Whoever turns the sound off must still see at once that it rains.
2. **The river shines light blue at dusk.** Darken it and take out colour (about half), with the warm light of the houses lying on it.
3. **Nearer.** The owner today about another film: "zoomed out in random places, like you can't actually see character". The first shot (0:00 to 0:12) and the last (1:02 to 1:15) at least one and a half times nearer; begin with the bazaar or the lantern house, not with the wide river.
4. No archer with a drawn bow on the tower at 0:25: it is a peaceful evening. Take the guards out or choose a frame without them.
Then rain.mp4 once more, check, push; then rain-long.mp4 the same way.

## The version of 00:20 UTC, checked by the main thread: beautiful, two things are left
Loudness, stillness, lamps, people and the soft changes are right. Not yet right: (1) **the rain itself** is hardly seen at full size: about twice as many streaks, a little longer and lighter, near ones larger than far ones, and rings on puddles and river; (2) **the river** still shines turquoise as on a fine day: a good deal darker and greyer, with the lamps' warm light on it near the houses. Only in the film, not in the game. Then the 10-minute film from the same settings, and all is done here.
