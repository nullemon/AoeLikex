# Figures: notes for the builders (second figure session: Lachit Borphukan, Maharaja Marthanda Varma)

One line per finished figure: what its entry in `js/data.js` and the rest need. The figure artist changes no `js/` file.
A unit shows its own figure as soon as `assets/sprites/manifest.json` has an entry under its key; the `art` stand-in in `js/data.js` may stay (it still gives the pace of the walk, see PACE).
After a merge run `python3 tools/stamp.py` (the figure branch does not run it, so that `index.html` stays untouched here).
Heroes glow by the game itself (`js/glow.js`: every unit with `hero: true`, gold for the player, copper for the enemy): nothing of it is in the sheets, and nothing is needed but `hero: true`.
Busts for the bottom of the screen are not made here.
The other figure session writes its own `docs/figures/NOTES.md` on `claude/figures-1`: when both are merged the two files must be joined (this one has only the two campaigns below).

Make one again: `python3 tools/blender/footheroes.py <out> <key>:<0..7>` (riders: `heroes.py`; guns and the powder cart: `guns2.py`) for each direction, then `... <out> sheet:<key>`, then `python3 tools/figure_sheet.py <key>`.
Dress, sources, known and guessed: `tools/blender/assam.py` and `tools/blender/kerala.py` (their first lines).

**Sources.** Wikipedia was asked gently, one page at a time. It answered for "Hengdang", "Lachit Borphukan", "Ram Singh I", "Nair", "Marthanda Varma", "Ramayyan Dalawa" and "Battle of Alaboi", and refused (too many requests) before and after; it was not asked in another way. No picture from Wikimedia Commons was opened. Everything else about dress comes from what the story drawings of the two legends already say (`tools/blender/story_lachit.py`, `story_marthanda.py`) and from `docs/campaigns.md`.

## Field works (`tools/blender/works2.py`): bamboo fence, palm stockade with its gate, open ditch with stakes

Pictures are in the manifest; no `js/` file was changed. Proofs: `docs/figures/wall_a8.png`, `wall_a9.png`, `ditch_x.png`.

| What | Manifest keys | How the game takes it |
|---|---|---|
| Bamboo fence on an earth bank (Saraighat) | `wall_a8`, `wall_end_a8`; hurts and falls `wall_a8` | a wall with `e.style = 8` (as 5 is basalt and 7 the felled trees: `looks()` in `js/sprites.js`) |
| Stockade of palm trunks (Travancore) | `wall_a9`, `wall_end_a9`; hurts and falls `wall_a9` | a wall with `e.style = 9` |
| Its gate | `gate_x_a9`, `gate_x_open_a9`, `gate_y_a9`, `gate_y_open_a9`; hurts and falls `gate_x_a9`, `gate_y_a9` | a `gate_x` / `gate_y` with `e.style = 9` |
| Open ditch with bamboo stakes, two tiles | `ditch_x`, `ditch_y` with hurts and falls | a building type `ditch_x` / `ditch_y` (or `sight`/art `'ditch_x'`). **Not** `trench_x`: that key is the covered trench of Chittor and was left alone |

Still to do in `js/` (by the builder):
- `js/wallshade.js` line 7: the tables `HIGH`, `THICK`, `GATE` have no entry for 8 and 9, so these walls and the gate throw no shadow yet. Fitting values: `HIGH 8: 1.3, 9: 1.3`, `THICK 8: 0.2, 9: 0.15`, `GATE 9: 2.2`.
- `js/data.js` line 1263: `names` of `wall` / `gate_x` for 8 and 9, if the panel shall say "Bamboo Fence", "Palm Stockade", "Stockade Gate".
- `js/render.js` line 701: `/^(bags|trench)/` keeps embers off a ruin; add `ditch`, or the trodden ditch smoulders.
- A gate in a wall of style 8 has no picture of its own: `looks('gate_x', 8)` falls to the basalt gate (`_a5`). Give such a gate `style = 1` (the bamboo gate) or 9.
- No building stages (`rises`), no moss (`grows`, `wilds`), no wet sheet (`soak.py`): a piece under construction grows out of the ground as other walls without stages do.
- The ditch joins only in a straight row (`ditch_x` along one side of the map, `ditch_y` along the other); there is no corner piece. The enemy side is -Y for `ditch_x` and +X for `ditch_y` (the two sides nearest the eye); the spoil lies behind.
