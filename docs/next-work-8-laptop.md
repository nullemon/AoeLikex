# Part 8, the drawing jobs for the laptop (29 December 2026)

Read first: `docs/next-work-8.md`, "The owner's rules" in `HANDOFF.md`, `tools/BUILDERS.md`. Copy nothing from Age of Empires. No gods, temples or sacred signs. Cows and oxen are never harmed.

## Thread "City market": buildings, in this order
1. Weapon Smithy (`smithy`, 3x3 tiles, ages 2 to 4): open forge under a tiled roof, anvil, bellows, water trough, racks with blades and shields.
2. House of Healing (`arogya`, 3x3, ages 3 and 4): a quiet house round a small herb garden, beds under a veranda, mortars, drying herbs.
3. Bamboo fence (`fence`, 1x1 pieces that join like the wall, with a small gate; one look for all ages).
4. Rest house (`sarai`, 3x3, one look): walled yard with rooms round it, a well, bales, a place for carts.

Made as the siege yard is: `tools/blender/bld_military.py`, `age2.py`, `age3.py`, `age4.py`, `core.py`; same camera, light and scale. Each must be known by its shape alone.

## Thread "City houses": people and carts, in this order
1. Javelin thrower (`javelin`): light man, a bundle of javelins, small cane shield.
2. Vaidya (`vaidya`): a physician with a cloth bag of herbs, no weapon. Not a religious figure.
3. Battering ram (`ram`) under a roof of hides, pushed by men; no animals.
4. Caravan cart (`caravan`): two oxen, bales and jars; also the pair unhitched and running off, as our carts have it.

Made as our other figures are: `tools/blender/soldiers.py`, `moves_foot.py`, `people.py`, `packox.py`, `stonethrower.py`; same directions, pictures for each movement, scale, light, player's colour.

## For both
- FIRST only one picture for each: `new/<name>/look.jpg` on branch `claude/laptop-reports`, the new thing beside three old ones at the size of the game. The first account looks and answers in `docs/answers-new.md`. Go on to the next model meanwhile. Movements and states (growing, damaged, falling, ruin, wet, evening light, button picture) only after its yes there.
- The graphics card belongs to the full film of the city gate until `openings/6_full.mp4` is pushed. Until then model and make small tests on the processor.
- Push only to `claude/laptop-reports`. Delete nothing of the owner's.
