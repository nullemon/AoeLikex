# Licences

For the makers of the game, not for the player: nothing of this is shown in the credits. Nothing in the game asks for a name any more, so it has no page for licences (27 December 2026). Whoever brings in something that asks for one must bring such a page back. Written on 24 December 2026 from what the repository uses.

## Inside the game (what a player receives)
| Part | Where it comes from | Terms |
|---|---|---|
| Program (`index.html`, `js`, `css`) | written for this game; no game engine and no library | ours |
| Pictures (`assets`) | modelled and rendered for this game by `tools/blender` | ours; Blender lays no claim to what is made with it |
| Lettering (`assets/fonts`, carved titles) | drawn for this game in `tools/blender/glyphs*.py` and `letters.py` | ours |
| Music and sounds | see `docs/sound-sources.md`: our own tunes; recordings listed as CC0 and one in the public domain (peafowl) | no credit required, may be sold, if the list is right. Checked on 25 December 2026 as far as possible from here: 12 were doubtful: the sounds with them were made anew on 28 December 2026. 38 more could not be checked: the 28 sounds with them were made anew on 29 December 2026 out of checked CC0 recordings and calculation, and none of the 38 is left in `assets/sound` |
| The conch of the attack alarm (`assets/sound/alarm_1.mp3`) | calculated from nothing by `tools/sound/conch.py` since 27 December 2026 (before that it rested on a recording under CC BY 2.5, which is no longer used) | ours |
| Voices (cries and stories) | spoken by the model Kokoro-82M, worked over by `tools/voice`; the model itself is not delivered | the model is under the Apache License 2.0, which asks nothing for what it speaks: no name, may be sold. Its page names CC BY recordings only for Japanese and French; no Japanese or French voice is used. The narrator (since 25 December 2026) is a blend of its voices am_onyx and am_michael, called `storyteller` in `tools/voice/tell.py` |
| Heights of real places (`js/lands`) and of the maps of the campaigns (`assets/map`) | Terrain Tiles, open data on AWS (Mapzen, Tilezen), cut and simplified by `tools/geo`; for India they rest on SRTM (NASA, USGS) and, for wide and sea parts, GMTED2010 and ETOPO1 | open; the source asks to be named: "SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey; ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration" (checked: docs/attribution.md of tilezen/joerd). They are works of the United States government and in the public domain: the name is a courtesy, not a condition. By the owner's wish (27 December 2026) it is kept here and not shown in the game |
| History | retold in our own words from the sources listed in `docs/eras.md`, `docs/campaigns.md`, `docs/flags.md` | facts are free. Wikipedia's text is under CC BY-SA 4.0: do not copy its sentences |

## Used to make it, not delivered with the game
| Tool | Licence |
|---|---|
| Blender as the Python module `bpy` | GPL 3 (binds the tool, not the pictures) |
| NumPy, SciPy, Shapely | BSD 3-clause |
| Pillow | MIT-CMU |
| fontTools, ONNX Runtime, kokoro-onnx | MIT |
| OpenEXR | BSD 3-clause |
| pyworld | MIT; it holds the WORLD vocoder, BSD 3-clause |
| FFmpeg | LGPL 2.1 or later, some builds GPL |
| Node.js | MIT |
| Playwright | Apache License 2.0 |

The licences of bpy, fontTools, NumPy, SciPy, Shapely, Pillow and ONNX Runtime were read from the installed packages, those of Kokoro and kokoro-onnx from the note in `tools/voice/shout.py`; the rest are named from general knowledge. Before the game is sold, open each project's page once.
