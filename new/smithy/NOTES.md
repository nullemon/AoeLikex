# Weapon Smithy: a first drawing, made before the laptop took over the drawing (28 December)

`look.jpg` shows it at the size of the game: in each row barracks, **smithy**, archery yard, stable; Nagar, Kila and Shahi Age.

- **Made by** `tools/blender/smithy.py` (run it like `vidya.py`: `python3 tools/blender/smithy.py <outdir> smithy_a2`). Size 3x3. It stands from the Nagar Age, so there is no picture for the Gram Age.
- **What is there:** the finished building in three ages, only a quick picture with 10 samples (`SAMPLES=10`). For the game, draw it again with the usual 24.
- **What is missing:** everything else. Growing, damaged, falling, ruin, moss, wet, evening light, button picture. `rise.py`, `hurt.py`, `ruin.py`, `soak.py` do not know the name yet; add it where `vidya` stands in them.
- **What could be better:** the striker with the long hammer stands behind the coat of mail and is hardly seen. Move the coat (`mailcoat` in `court()`) or him.
- **The smiths** are never harmed: in the pictures of fire and of the fall they are not there (`PEOPLE` in `vidya.py`).
- **Place of the feet:** `ax`, `ay` in the three json files, `pixel` 2 as in the other buildings.
- **History:** `docs/buildings/smithy.md`.

It is not in the manifest and not in `assets/sprites`: the game does not show it.
