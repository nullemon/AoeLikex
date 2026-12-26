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
